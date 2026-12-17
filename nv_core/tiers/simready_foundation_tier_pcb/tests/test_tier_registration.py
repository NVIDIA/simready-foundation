# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Discovery and registration checks for the PCB tier.

Guards the tier's two discovery surfaces (``simready.tier`` and
``usd_validation_nvidia`` entry points) and the invariant the SimReady loader
depends on: every requirement code the PCB capability contracts reference has a registered
implementation-or-declaration, since one unregistered code makes the loader
skip the entire contract.

Requires an installed ``simready-foundation-tier-pcb`` wheel (with generated
requirements) plus ``usd-validation-nvidia`` and ``pxr``.
"""

from __future__ import annotations

import json
import tomllib
from importlib.metadata import entry_points
from pathlib import Path

import pytest
import usd_validation_nvidia
import simready.foundation.tier_pcb.requirements

# The capability contracts, keyed by (family, contract version), with the codes each carries.
# None has a runtime test, so under Foundations 2 every one is a CAP contract, not a FET.
#
# 1.0.0: the capabilities are cut by entity - component package, board, assembly - so each can be
# validated on its own. 0.1.0: the original cut, six capabilities with site occupancy under one
# code (BG.012). Old contracts stay published next to the new ones and are never edited.
CONTRACTS = {
    ("CAP211_PcbComponentIdentity", "0.1.0"): {"CI.001", "CI.002", "CI.003", "CI.004", "CI.005", "CI.006", "UO.008"},
    ("CAP212_PcbComponentGeometry", "0.1.0"): {"CG.001", "CG.002", "CG.003", "CG.005", "CG.006", "CG.007", "CG.008"},
    ("CAP213_PcbBoardGeometry", "0.1.0"): {
        "BG.001", "BG.002", "BG.003", "BG.005", "BG.007", "BG.008", "BG.010", "BG.012"},
    ("CAP214_PcbUsdCore", "0.1.0"): {"UO.001", "UO.003", "UO.006", "UO.009", "UO.010", "UO.014"},
    ("CAP215_PcbAoiAppearance", "0.1.0"): {"CG.009", "CG.010", "CG.011", "CG.012", "UO.011", "UO.017"},
    ("CAP216_PcbDeliveryPackage", "0.1.0"): {"UO.012", "UO.013", "UO.015", "UO.016"},
    ("CAP211_PcbComponentIdentity", "1.0.0"): {"CI.002", "CI.003", "CI.004", "CI.005", "CI.006", "CI.008"},
    ("CAP212_PcbComponentGeometry", "1.0.0"): {"CG.002", "CG.003", "CG.005", "CG.006", "CG.007", "CG.008"},
    ("CAP213_PcbBoardGeometry", "1.0.0"): {
        "BG.001", "BG.002", "BG.005", "BG.007", "BG.008", "BG.010", "BG.015", "UO.001", "UO.003", "UO.014"},
    ("CAP214_PcbUsdCore", "1.0.0"): {"UO.006", "UO.009", "UO.010"},
    ("CAP215_PcbAoiAppearance", "1.0.0"): {"CG.009", "CG.010", "CG.011", "CG.012", "UO.011", "UO.017"},
    ("CAP216_PcbDeliveryPackage", "1.0.0"): {"UO.012", "UO.013", "UO.015", "UO.016"},
    ("CAP217_PcbAssembly", "1.0.0"): {"CI.001", "CG.001", "UO.008", "BG.003", "BG.016", "BG.017"},
}
FAMILIES = sorted({family for family, _ in CONTRACTS})
# Family -> the Foundations 1 feature ID it maps to in catalog-map.json.
LEGACY_IDS = {family: f"FET_{family[3:6]}_STANDARD" for family in FAMILIES}
FAMILY_VERSIONS = {family: {v for f, v in CONTRACTS if f == family} for family in FAMILIES}
# Which families each profile selects; every family is selected at the profile's own version.
_OLD = [f for f in FAMILIES if f[3:6] != "217"]
PROFILE_FAMILIES = {
    ("PCB-Assembly", "0.1.0"): _OLD,
    ("PCB-Board", "0.1.0"): [f for f in _OLD if f[3:6] in ("213", "214", "215", "216")],
    ("PCB-Assembly", "1.0.0"): FAMILIES,
    ("PCB-Board", "1.0.0"): [f for f in FAMILIES if f[3:6] in ("213", "214", "215", "216")],
    ("PCB-Component", "1.0.0"): [f for f in FAMILIES if f[3:6] in ("211", "212", "214", "215", "216")],
}
PROFILES = {key: dict.fromkeys(families, key[1]) for key, families in PROFILE_FAMILIES.items()}
# PCB-Assembly composes every family of its version, so its codes are the version's executable set.
EXECUTABLE_CODES = {"0.1.0": 38, "1.0.0": 41}


def _contract_id(family: str, version: str) -> str:
    """``("CAP212_PcbComponentGeometry", "1.0.0")`` -> ``CAP212_PcbComponentGeometry.1-0-0``."""
    return f"{family}.{version.replace('.', '-')}"


def _bare(code: str) -> str:
    """``com.nvidia.simready.BG.015`` -> ``BG.015``."""
    return ".".join(code.rsplit(".", 2)[-2:])


def test_tier_entry_point_resolves():
    eps = [ep for ep in entry_points(group="simready.tier") if ep.name == "tier_pcb"]
    assert eps, "tier_pcb missing from the simready.tier entry-point group"
    tier = eps[0].load()
    assert tier.rules_package == "simready.foundation.tier_pcb.rules_and_reqs"
    assert tier.rules_and_requirements_path.is_dir()
    # The validate loader reads these with getattr and skips a tier that omits them.
    assert tier.capability_contracts_path.is_dir()
    assert tier.profile_contracts_path.is_dir()
    # Every PCB contract is a capability, so there is no features directory to ship;
    # the loaders treat a missing directory and an empty one alike.
    assert tier.feature_contracts_path.name == "features"
    assert not list(tier.feature_contracts_path.glob("*.json"))


def test_plugin_registers_rules_without_conflict():
    eps = [
        ep
        for ep in entry_points(group="usd_validation_nvidia")
        if ep.name == "simready-validate-tier-pcb"
    ]
    assert eps, "tier plugin missing from the usd_validation_nvidia entry-point group"
    # Importing the rules_and_reqs hub fires every @register_rule /
    # @register_requirements decorator; a duplicate registration raises.
    eps[0].load()().on_startup()


def _load_contracts() -> dict[tuple[str, str], dict]:
    """Every capability contract in the tier, keyed by (family, version)."""
    import simready.foundation.tier_pcb as tier_pcb

    contracts_dir = Path(tier_pcb.tier.capability_contracts_path)
    out = {}
    for family, versions in FAMILY_VERSIONS.items():
        for version in versions:
            path = contracts_dir / f"{_contract_id(family, version)}.json"
            assert path.is_file(), f"missing contract {path.name}"
            out[(family, version)] = json.loads(path.read_text(encoding="utf-8"))
    extra = {p.name for p in contracts_dir.glob("*.json")} - {f"{_contract_id(f, v)}.json" for f, v in out}
    assert not extra, f"unlisted capability contracts: {sorted(extra)}"
    return out


def test_contracts_carry_their_codes_at_every_version():
    for (family, version), contract in _load_contracts().items():
        assert contract["id"] == _contract_id(family, version)
        # The dotted ID is the sole identity; a separate version field is Foundations 1.
        assert "version" not in contract
        assert contract["legacy_identity"] == {"id": LEGACY_IDS[family], "version": version}
        codes = contract["requirements"]
        assert codes and len(codes) == len(set(codes)), f"{family} {version}: empty or duplicated codes"
        assert set(codes) == CONTRACTS[(family, version)], f"{family} {version} carries {sorted(codes)}"


def test_catalog_map_lists_every_contract():
    import simready.foundation.tier_pcb as tier_pcb

    catalog = json.loads(
        (Path(tier_pcb.tier.capability_contracts_path).parent / "catalog-map.json").read_text(encoding="utf-8")
    )
    mapped = {
        (item["legacy_id"], item["legacy_version"]): (item["kind"], item["id"]) for item in catalog["contracts"]
    }
    assert mapped == {
        (LEGACY_IDS[family], version): ("capability", _contract_id(family, version))
        for family, versions in FAMILY_VERSIONS.items()
        for version in versions
    }
    assert all(item["runtime_tests"] == [] for item in catalog["contracts"])


@pytest.mark.parametrize("profile_version", sorted(EXECUTABLE_CODES))
def test_assembly_contracts_partition_the_executable_requirements(profile_version):
    contracts = _load_contracts()
    seen: dict[str, str] = {}
    for family in PROFILE_FAMILIES[("PCB-Assembly", profile_version)]:
        for code in contracts[(family, profile_version)]["requirements"]:
            assert code not in seen, f"{code} is in both {seen[code]} and {family}"
            seen[code] = family
    assert len(seen) == EXECUTABLE_CODES[profile_version]


def test_every_contract_code_has_a_registered_checker():
    import simready.foundation.tier_pcb as tier_pcb

    tier_pcb.SimReadyPlugin().on_startup()
    registry = usd_validation_nvidia.RequirementsRegistry()
    # Registered codes are reverse-domain qualified (com.nvidia.simready.BG.015);
    # contract JSONs reference the bare code (BG.015). Compare on the bare suffix.
    by_code = {_bare(req.code): req for req in registry.requirements}
    for (family, version), contract in _load_contracts().items():
        for code in contract["requirements"]:
            # One unregistered code makes the loader skip the whole contract.
            assert code in by_code, f"{family} {version}: {code} is not registered"
            assert registry.get_validator(by_code[code]) is not None, f"no checker for {code}"


def test_profiles_select_existing_contract_versions():
    import simready.foundation.tier_pcb as tier_pcb

    contracts = _load_contracts()
    profiles_dir = Path(tier_pcb.tier.profile_contracts_path)
    found: dict[tuple[str, str], dict[str, str]] = {}
    for toml_file in profiles_dir.glob("*.toml"):
        with toml_file.open("rb") as fh:
            data = tomllib.load(fh)
        for profile_id, versions in data.items():
            for version, body in versions.items():
                assert body["features"] == [], f"{profile_id} {version}: PCB has no runtime-tested features"
                refs = {}
                for entry in body["capabilities"]:
                    assert set(entry) == {"selector"}, f"{profile_id} {version}: unexpected selector keys {entry}"
                    family, token = entry["selector"].rsplit(".", 1)
                    contract_version = token.replace("-", ".")
                    assert (family, contract_version) in contracts, (
                        f"{profile_id} {version}: {entry['selector']} has no contract")
                    assert family not in refs, f"{profile_id} {version}: {family} selected twice"
                    refs[family] = contract_version
                found[(profile_id, version)] = refs
    assert found == PROFILES


def test_profiles_resolve_through_the_foundations2_catalog():
    """The complete installed catalog resolves each profile to exactly its selected contracts."""
    from simready.foundation.contracts import (
        load_capability_definitions,
        load_feature_definitions,
        load_profile_definitions,
        resolve_profile,
    )

    tiers = [entry_point.load() for entry_point in entry_points(group="simready.tier")]
    features = load_feature_definitions([tier.feature_contracts_path for tier in tiers])
    capabilities = load_capability_definitions([tier.capability_contracts_path for tier in tiers])
    definitions = load_profile_definitions([tier.profile_contracts_path for tier in tiers])
    resolved = {}
    for key, profile in definitions.items():
        if profile.name in ("PCB-Assembly", "PCB-Board", "PCB-Component"):
            result = resolve_profile(profile, features, capabilities)
            assert not result.features
            assert not any(item.optional for item in result.capabilities)
            resolved[key] = {item.id for item in result.capabilities}
    assert resolved == {
        key: {_contract_id(family, version) for family, version in pins.items()} for key, pins in PROFILES.items()
    }
