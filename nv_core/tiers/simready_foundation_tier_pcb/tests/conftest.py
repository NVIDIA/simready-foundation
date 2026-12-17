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
"""
Session-wide pytest bootstrap for the PCB tier's tests.

The validators import ``simready.foundation.tier_pcb.requirements``, which is not
committed: ``_tooling/build_hook.py`` generates it from the requirement markdown.
An installed wheel carries it. An editable install generates it into the checkout
only once, and any later wheel build removes it again, so it is regenerated here
for this tier and for tier_core, which supplies the Foundations 2 contract loader.
"""
import sys
from pathlib import Path

_TIERS_ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(_TIERS_ROOT / "_tooling"))
from checkout_requirements import ensure_checkout_requirements  # noqa: E402

for _tier in ("simready_foundation_tier_core", "simready_foundation_tier_pcb"):
    ensure_checkout_requirements(_TIERS_ROOT / _tier)
