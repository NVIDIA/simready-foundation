# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Offline review fixtures for the proposed maturity sidecar. Requires hydrated Git LFS assets."""

import hashlib
import json
import shutil
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, ValidationError
from simready.foundation.tier_core.rules_and_reqs.packaging.packaging_core import validation as core

HERE = Path(__file__).resolve().parent
SYNTHETIC = HERE.parents[1] / "nv_core/tiers/simready_foundation_tier_aif/tests/fixtures/synthetic"
EQUIPMENT = ("Synthetic_CDU", "Synthetic_ComputeRack")
ROOTS = [f"{name}/asset/{name}.usda" for name in EQUIPMENT]
MATURITY = "com.nvidia.simready.maturity.json"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def digest(data):
    return {"sha256": hashlib.sha256(data).hexdigest()}


def inventory(package):
    items = []
    for path in sorted(package.rglob("*")):
        relative = path.relative_to(package).as_posix()
        if path.is_file() and not core._should_skip_content(relative):
            data = path.read_bytes()
            assert not data.startswith(b"version https://git-lfs.github.com/spec/v1"), "Run git lfs pull"
            items.append({"relative_path": relative, "size": len(data), "hash": digest(data)})
    return {"format_version": "1.0", "items": items}


def build_revision(parent, identity, document, with_bom=False):
    package = parent / identity
    metadata = package / core.METADATA_DIR
    metadata.mkdir(parents=True)
    for name in EQUIPMENT:
        shutil.copytree(SYNTHETIC / name, package / name)
    write_json(metadata / core.ROOT_USDS_FILENAME, {"format_version": "1.0", "entries": ROOTS})
    if document is not None:
        write_json(metadata / MATURITY, document)
    bom = inventory(package)
    if with_bom:
        write_json(metadata / core.BOM_FILENAME, bom)
    manifest = {
        "format_version": "1.0",
        "package_id": identity,
        "license": "CC-BY-4.0",
        "content_hash": digest(core._content_hash_buffer_from_bom(bom)),
        "metadata": [{"name": p.name, "hash": digest(p.read_bytes())} for p in sorted(metadata.iterdir())],
    }
    manifest["package_hash"] = digest(core._package_hash_buffer(manifest))
    write_json(package / core.PACKAGE_DEFINITION_FILENAME, manifest)
    return package


def inspect_revision(package):
    """Read the two fixture sidecars without opening USD or consulting a catalog."""
    manifest = read_json(package / core.PACKAGE_DEFINITION_FILENAME)
    entries = manifest.get("metadata", [])
    registered = {e["name"]: e["hash"] for e in entries}
    metadata = package / core.METADATA_DIR
    if len(registered) != len(entries):
        raise ValueError("duplicate metadata registration")
    has_claim = MATURITY in registered or (metadata / MATURITY).exists()
    if has_claim or "package_hash" in manifest:
        buffer = core._package_hash_buffer(manifest)
        declared_hash = manifest.get("package_hash", {}).get("sha256")
        if buffer is None or declared_hash != hashlib.sha256(buffer).hexdigest():
            raise ValueError("package hash mismatch")
    if not has_claim:
        return None
    for name in (core.ROOT_USDS_FILENAME, MATURITY):
        path = metadata / name
        if not path.is_file() or registered.get(name, {}).get("sha256") != hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError(f"missing or mismatched registration for {name}")

    document = read_json(metadata / MATURITY)
    Draft202012Validator(read_json(HERE / "schema.json")).validate(document)
    targets = [claim["asset"] for claim in document["claims"]]
    roots = read_json(metadata / core.ROOT_USDS_FILENAME)["entries"]
    if len(roots) != len(set(roots)):
        raise ValueError("duplicate declared root")
    if not set(targets).issubset(roots) or len(targets) != len(set(targets)):
        raise ValueError("each claim must target a distinct declared asset")
    for target in targets:
        path = (package / target).resolve()
        if not path.is_relative_to(package.resolve()) or not path.is_file():
            raise ValueError("declared asset missing from package")
    return document


def test_schema():
    Draft202012Validator.check_schema(read_json(HERE / "schema.json"))


@pytest.mark.parametrize("with_bom", [True, False], ids=["with-bom", "no-bom"])
def test_republish_and_read_by_identity(tmp_path, with_bom):
    original = read_json(HERE / "example.json")
    original["publisher_note"] = {"revision": 7}
    original["claims"][0]["source_record"] = "synthetic:123"
    first = build_revision(tmp_path, "org.example.maturity.v1", original, with_bom)
    updated = inspect_revision(first)
    updated["claims"][0]["maturity"] = "validated"
    second = build_revision(tmp_path, "org.example.maturity.v2", updated, with_bom)

    a, b = [read_json(p / core.PACKAGE_DEFINITION_FILENAME) for p in (first, second)]
    assert a["package_id"] != b["package_id"]
    assert a["content_hash"] == b["content_hash"] == digest(core._content_hash_buffer_from_bom(inventory(second)))
    assert (core.BOM_FILENAME in {entry["name"] for entry in b["metadata"]}) is with_bom
    if with_bom:
        assert read_json(second / core.METADATA_DIR / core.BOM_FILENAME) == inventory(second)
    assert a["package_hash"] != b["package_hash"]
    assert all((second / root).is_file() for root in ROOTS)
    assert inspect_revision(tmp_path / a["package_id"]) == original
    assert inspect_revision(tmp_path / b["package_id"]) == updated
    assert updated["publisher_note"] == original["publisher_note"]
    assert updated["claims"][0]["source_record"] == original["claims"][0]["source_record"]


@pytest.mark.parametrize("invalid", ["duplicate", "unknown"])
def test_targeting(tmp_path, invalid):
    document = read_json(HERE / "example.json")
    claims = document["claims"]
    if invalid == "duplicate":
        claims.append({"asset": claims[0]["asset"], "maturity": "released"})
    else:
        claims[0]["asset"] = "unknown.usda"
    with pytest.raises(ValueError, match="distinct declared asset"):
        inspect_revision(build_revision(tmp_path, "org.example.bad", document))


@pytest.mark.parametrize("state", ["estimated", "preliminary", "validated", "released"])
def test_standard_states(tmp_path, state):
    document = read_json(HERE / "example.json")
    document["claims"][0]["maturity"] = state
    package = build_revision(tmp_path, "org.example.standard", document)
    assert inspect_revision(package) == document
    assert catalog_view(package, ROOTS[0]) == ("org.example.standard", "recognized", "nvidia", state)


@pytest.mark.parametrize("value", [42, "pilot", "nvidia:preliminary", "nvidia:unlisted", "acme:", "acme:pilot:final"])
def test_malformed_claim(tmp_path, value):
    document = read_json(HERE / "example.json")
    document["claims"][0]["maturity"] = value
    with pytest.raises(ValidationError):
        inspect_revision(build_revision(tmp_path, "org.example.invalid", document))


def catalog_view(package, root):
    """Example offline display policy for a catalog that recognizes only NVIDIA's vocabulary."""
    document = inspect_revision(package)
    identity = read_json(package / core.PACKAGE_DEFINITION_FILENAME)["package_id"]
    claims = document["claims"] if document else []
    claim = next((entry for entry in claims if entry["asset"] == root), None)
    if claim is None:
        return identity, "missing", None, None
    value = claim["maturity"]
    if ":" not in value:
        return identity, "recognized", "nvidia", value
    vocabulary, state = value.split(":")
    return identity, "unsupported vocabulary", vocabulary, state


@pytest.mark.parametrize("with_bom", [True, False], ids=["with-bom", "no-bom"])
@pytest.mark.parametrize("has_claim", [True, False], ids=["single-claim", "no-sidecar"])
def test_maturity_is_optional_per_asset(tmp_path, with_bom, has_claim):
    document = read_json(HERE / "example.json") if has_claim else None
    package = build_revision(tmp_path, "org.example.released", document, with_bom)
    assert (package / core.METADATA_DIR / MATURITY).exists() is has_claim
    assert catalog_view(package, ROOTS[1]) == ("org.example.released", "missing", None, None)
    if has_claim:
        assert catalog_view(package, ROOTS[0]) == ("org.example.released", "recognized", "nvidia", "preliminary")
    else:
        assert catalog_view(package, ROOTS[0]) == ("org.example.released", "missing", None, None)


@pytest.mark.parametrize("field", ["asset", "maturity"])
def test_authored_claim_requires_both_fields(tmp_path, field):
    document = read_json(HERE / "example.json")
    del document["claims"][0][field]
    with pytest.raises(ValidationError):
        inspect_revision(build_revision(tmp_path, "org.example.incomplete", document))


def test_unknown_vocabulary(tmp_path):
    document = read_json(HERE / "example.json")
    document["claims"][0]["maturity"] = "acme:pilot"
    document["claims"].append({"asset": ROOTS[1], "maturity": "estimated"})
    external = build_revision(tmp_path, "org.example.external", document)
    assert catalog_view(external, ROOTS[0]) == ("org.example.external", "unsupported vocabulary", "acme", "pilot")
    assert catalog_view(external, ROOTS[1]) == ("org.example.external", "recognized", "nvidia", "estimated")


def test_minimal_no_bom_keeps_conformance_separate():
    package = HERE.parents[1] / "sample_content/packaging/simple_packages/apple_a01_nobom"
    evidence = package / core.METADATA_DIR / "com.nvidia.simready.conformance.Package-NoBOM@1.0.0.json"
    original = evidence.read_bytes()
    assert json.loads(original)["profile"] == "Package-NoBOM"
    assert inspect_revision(package) is None
    assert evidence.read_bytes() == original


def test_removal_cannot_hide_a_registered_claim(tmp_path):
    package = build_revision(tmp_path, "org.example.removed", read_json(HERE / "example.json"))
    path = package / core.PACKAGE_DEFINITION_FILENAME
    manifest = read_json(path)
    manifest["metadata"] = [entry for entry in manifest["metadata"] if entry["name"] != MATURITY]
    write_json(path, manifest)
    (package / core.METADATA_DIR / MATURITY).unlink()
    with pytest.raises(ValueError, match="package hash mismatch"):
        inspect_revision(package)


@pytest.mark.parametrize("damage", ["sidecar", "registration", "duplicate_registration", "package_hash", "absent_root"])
def test_integrity(tmp_path, damage):
    document = read_json(HERE / "example.json")
    package = build_revision(tmp_path, "org.example.integrity", document)
    manifest_path = package / core.PACKAGE_DEFINITION_FILENAME
    if damage == "absent_root":
        (package / ROOTS[0]).unlink()
    elif damage == "sidecar":
        document["claims"][0]["maturity"] = "released"
        write_json(package / core.METADATA_DIR / MATURITY, document)
    else:
        manifest = read_json(manifest_path)
        if damage == "package_hash":
            manifest["package_hash"] = {"sha256": "0" * 64}
        else:
            entries = manifest["metadata"]
            if damage == "registration":
                manifest["metadata"] = [e for e in entries if e["name"] != MATURITY]
            else:
                entries.append(next(e for e in entries if e["name"] == MATURITY))
            manifest["package_hash"] = digest(core._package_hash_buffer(manifest))
        write_json(manifest_path, manifest)
    with pytest.raises(ValueError, match="registration|package hash mismatch|declared asset missing"):
        inspect_revision(package)
