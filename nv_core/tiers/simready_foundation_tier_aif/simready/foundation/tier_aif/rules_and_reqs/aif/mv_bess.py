# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Integrated medium-voltage BESS equipment ratings and AC connection."""
import math

from pxr import Sdf
import usd_validation_nvidia

import simready.foundation.tier_aif.requirements as cap
from . import _stage, equipment_classes
from .connection_points.validation import _find_connection_points_scope, _iter_connection_points


def is_bess(value):
    return isinstance(value, str) and equipment_classes.normalize_03(value) == "mv-bess"


def has_class(stage):
    return _stage.has_typed_attribute(stage, "aif:core:assetClass", Sdf.ValueTypeNames.String, is_bess)


def validate_template(stage):
    if not has_class(stage):
        yield "Set aif:core:assetClass to MVBESS on the Properties layer and the composed default prim."
        return
    props = _stage.properties_prim_spec(stage)
    root = stage.GetDefaultPrim()
    for name, row in equipment_classes.BESS_DEFINITIONS.items():
        usd_type = Sdf.ValueTypeNames.Find(row["Attribute Type"])
        authored = props.attributes.get(name)
        attr = root.GetAttribute(name)
        if not authored or authored.typeName != usd_type or authored.default is None:
            yield f"{name}: author a {usd_type} default on the Properties layer."
            continue
        if not attr or attr.GetTypeName() != usd_type or attr.Get() is None:
            yield f"{name}: expected a composed {usd_type} default."
            continue
        value = attr.Get()
        components = value if usd_type == Sdf.ValueTypeNames.Float2 else (value,)
        if not all(math.isfinite(component) for component in components):
            yield f"{name}: values must be finite."
        unit = row["SI Unit Values"]
        authored_unit = attr.GetCustomDataByKey("units")
        if not unit and authored_unit not in (None, ""):
            yield f"{name}: omit units for this dimensionless value."
        elif unit and authored_unit != unit:
            yield f"{name}: customData units must be {unit!r}."


@usd_validation_nvidia.register_rule("AIF-MVBESS")
@usd_validation_nvidia.register_requirements(cap.MetadataRequirements.AM_012, override=True)
class BESSOperatingEnvelopeChecker(usd_validation_nvidia.BaseRuleChecker):
    def CheckStage(self, stage):
        requirement = cap.MetadataRequirements.AM_012
        if not has_class(stage):
            self._AddFailedCheck(requirement=requirement, message="The MV-BESS profile requires MVBESS.", at=stage)
            return
        prim = stage.GetDefaultPrim()
        for name, row in equipment_classes.BESS_DEFINITIONS.items():
            attr = prim.GetAttribute(name)
            if not attr or attr.GetTypeName() != Sdf.ValueTypeNames.Find(row["Attribute Type"]):
                continue  # AM.008 owns presence and typing.
            value = attr.Get()
            if value is None:
                continue
            suffix = name.removeprefix("aif:spec:")
            if suffix == "storage:socLimits":
                valid = 0 <= value[0] < value[1] <= 1
                reason = "require 0 ≤ lower < upper ≤ 1"
            elif suffix in {"storage:chargeEfficiency", "storage:dischargeEfficiency"}:
                valid = 0 < value <= 1
                reason = "must be greater than zero and at most one"
            elif suffix == "shortTimeOvercurrentRatio":
                valid = value >= 1
                reason = "must be at least one"
            elif suffix in {"apparentPower_VA", "electricalCurrent_A"}:
                valid = value >= 0
                reason = "must be nonnegative"
            elif suffix in {"activePower_W", "reactivePower_var"}:
                continue  # Signed terminal exchange.
            else:
                valid = value > 0
                reason = "must be positive"
            if not valid:
                self._AddFailedCheck(requirement=requirement, message=f"{name}: {reason}.", at=attr)


@usd_validation_nvidia.register_rule("AIF-MVBESS")
@usd_validation_nvidia.register_requirements(cap.ElectricalRequirements.EL_007, override=True)
class BESSACTerminalChecker(usd_validation_nvidia.BaseRuleChecker):
    def CheckStage(self, stage):
        if not has_class(stage):
            return  # AM.012 checks dedicated profile eligibility.
        scope = _find_connection_points_scope(stage)
        for point in _iter_connection_points(scope) if scope else ():
            def field(name):
                return point.GetAttribute("simready:connectionPoint:" + name).Get()

            if (field("domain") == "electrical" and field("system") == "power"
                    and field("direction") == "bidirectional" and field("electrical:frequency") in (50, 60)
                    and field("electrical:connectorType") not in (None, "dry_contact")):
                return
        self._AddFailedCheck(
            requirement=cap.ElectricalRequirements.EL_007,
            message="The BESS needs a bidirectional AC power connection point at a 50 or 60 Hz site frequency.",
            at=stage,
        )
