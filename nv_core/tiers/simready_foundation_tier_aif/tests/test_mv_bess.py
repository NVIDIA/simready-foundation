# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""MV BESS class registration, sample data and full-profile regressions."""
import csv
import json
import math
from pathlib import Path
import shutil

from pxr import Sdf, Usd
import pytest
import simready.validate as sv
from usd_validation_nvidia import IssueSeverity, ProfileRegistry

from _harness import assert_no_failures, assert_rule_fires
from simready.foundation.tier_aif.rules_and_reqs.aif import equipment_classes


REPO = Path(__file__).resolve().parents[4]
SAMPLE = REPO / "sample_content/aif/Synthetic_MVBESS"
ASSET = SAMPLE / "asset/Synthetic_MVBESS.usda"
CSV = REPO / "standards/equipment-classes/aif-v0.3/mv-bess.csv"
CAP = "CAP207_MVBESS.0-3-0"
CP = "simready:connectionPoint:"


@pytest.fixture(scope="module", autouse=True)
def registry():
    sv.initialize(rules_and_requirements_paths=[], features_paths=[], profiles_paths=[])
    yield
    sv.destroy()


@pytest.fixture
def relocated(tmp_path):
    return shutil.copytree(ASSET.parent, tmp_path / "asset") / ASSET.name


def test_review_csv_agrees_with_packaged_schema_and_composed_sample():
    with CSV.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    definitions = {row["USD Attribute Namespace"]: row for row in rows}
    assert len(rows) == len(definitions) == 14
    assert definitions == equipment_classes.BESS_DEFINITIONS
    assert equipment_classes.normalize_03("MVBESS") == "mv-bess"
    assert equipment_classes.normalize("MVBESS") is None
    stage = Usd.Stage.Open(str(ASSET))
    root = stage.GetDefaultPrim()
    assert root.GetAttribute("aif:core:assetClass").Get() == "MVBESS"
    values = json.loads((SAMPLE / "source.json").read_text(encoding="utf-8"))["attributes"]
    assert set(definitions) == set(values) == {
        attr.GetName() for attr in root.GetAttributes() if attr.GetName().startswith("aif:spec:")
    }
    for name, row in definitions.items():
        assert row["Default Value"] == ""
        assert row["Needed (Required / Optional)"] == "Required"
        attr = root.GetAttribute(name)
        assert attr.GetTypeName() == Sdf.ValueTypeNames.Find(row["Attribute Type"])
        unit = row["SI Unit Values"]
        assert attr.GetCustomDataByKey("units") == (unit or None)
        assert name.endswith("_" + unit) if unit else "_" not in name
        assert attr.Get() == pytest.approx(values[name])


def test_sample_electrical_boundaries():
    stage = Usd.Stage.Open(str(ASSET))
    root = stage.GetDefaultPrim()
    ports = root.GetChild("ConnectionPoints").GetChildren()
    assert len(ports) == 1
    terminal = ports[0]
    assert terminal.GetAttribute(CP + "direction").Get() == "bidirectional"
    assert terminal.GetAttribute(CP + "electrical:nominalVoltage").Get() == 13_800
    assert terminal.GetAttribute(CP + "electrical:frequency").Get() == 60
    assert root.GetAttribute("aif:spec:electricalFrequency_Hz").Get() == pytest.approx(59.8)
    converter = json.loads((SAMPLE / "source.json").read_text(encoding="utf-8"))["converter"]
    current = root.GetAttribute("aif:spec:electricalCurrent_A").Get()
    assert current == converter["ratedLineCurrent_A"] == 4000
    rating = root.GetAttribute("aif:spec:apparentPower_VA").Get()
    assert rating == pytest.approx(math.sqrt(3) * converter["ratedLineVoltage_V"] * current, rel=1e-4)
    p = root.GetAttribute("aif:spec:activePower_W").Get()
    q = root.GetAttribute("aif:spec:reactivePower_var").Get()
    assert (p, q) == (5_040_000, -100_000)
    assert math.hypot(p, q) <= rating


def test_profile_owns_bess_requirements():
    profiles = ProfileRegistry()
    specific = profiles.find("MV-BESS", "0.3.0")
    shared = profiles.find("AIF-Entity", "0.3.0")
    capability = next(item for item in specific.capabilities if item.id == CAP)
    codes = {"com.nvidia.simready.AM.012", "com.nvidia.simready.EL.007"}
    assert {requirement.code for requirement in capability.requirements} == codes
    assert codes <= specific.mandatory_requirements
    assert codes.isdisjoint(shared.mandatory_requirements)


@pytest.mark.parametrize("profile", ["AIF-Entity", "MV-BESS"])
def test_relocated_sample_passes_profile(relocated, profile):
    result = sv.validate_asset(sv.AssetValidationConfig(
        asset_path=str(relocated), profile_id=profile, profile_version="0.3.0",
    ))
    assert result is not None and result.features_summary
    assert sv.features_summary_passed(result.features_summary), result.features_summary
    assert not [issue for issue in result.issues if issue.severity in (IssueSeverity.ERROR, IssueSeverity.FAILURE)]


@pytest.mark.parametrize(("name", "invalid"), [
    ("storage:socLimits", (.9, .1)),
    ("storage:chargeEfficiency", 1.1),
    ("storage:dischargeEfficiency", 0),
    ("storage:ratedEnergy_J", -1),
    ("shortTimeOvercurrentRatio", .9),
    ("shortTimeOvercurrentDuration_s", 0),
])
def test_bess_rejects_invalid_envelope(relocated, name, invalid):
    stage = Usd.Stage.Open(str(relocated))
    assert stage.GetDefaultPrim().GetAttribute("aif:spec:" + name).Set(invalid)
    stage.GetRootLayer().Save()
    assert_rule_fires(relocated, "AM.012")


def test_signed_active_and_reactive_power_can_reverse(relocated):
    stage = Usd.Stage.Open(str(relocated))
    root = stage.GetDefaultPrim()
    assert root.GetAttribute("aif:spec:activePower_W").Set(-5_040_000)
    assert root.GetAttribute("aif:spec:reactivePower_var").Set(100_000)
    stage.GetRootLayer().Save()
    assert_no_failures(relocated, ["AM.008", "AM.012"])


@pytest.mark.parametrize("mutation", ["missing", "wrong_type", "wrong_unit", "nonfinite"])
def test_bess_schema_checks_required_metadata(relocated, mutation):
    stage = Usd.Stage.Open(str(relocated.parent / "layers/Synthetic_MVBESS_Properties.usda"))
    root = stage.GetDefaultPrim()
    name = "aif:spec:activePower_W"
    if mutation == "wrong_unit":
        root.GetAttribute(name).SetCustomDataByKey("units", "kW")
    elif mutation == "nonfinite":
        assert root.GetAttribute(name).Set(float("nan"))
    else:
        assert root.RemoveProperty(name)
        if mutation == "wrong_type":
            root.CreateAttribute(name, Sdf.ValueTypeNames.String).Set("5040000")
    stage.GetRootLayer().Save()
    assert_rule_fires(relocated, "AM.008")


def test_dimensionless_attribute_rejects_unit_one(relocated):
    layer = relocated.parent / "layers/Synthetic_MVBESS_Properties.usda"
    stage = Usd.Stage.Open(str(layer))
    attr = stage.GetDefaultPrim().GetAttribute("aif:spec:shortTimeOvercurrentRatio")
    attr.SetCustomDataByKey("units", "1")
    stage.GetRootLayer().Save()
    assert_rule_fires(relocated, "AM.008")


def test_bess_profile_rejects_one_way_terminal(relocated):
    stage = Usd.Stage.Open(str(relocated))
    terminal, = stage.GetDefaultPrim().GetChild("ConnectionPoints").GetChildren()
    assert terminal.GetAttribute(CP + "direction").Set("input")
    stage.GetRootLayer().Save()
    assert_rule_fires(relocated, "EL.007")


def test_bess_profile_rejects_ups_class_override(relocated):
    stage = Usd.Stage.Open(str(relocated))
    assert stage.GetDefaultPrim().GetAttribute("aif:core:assetClass").Set("UPS")
    stage.GetRootLayer().Save()
    assert_rule_fires(relocated, "AM.012")
