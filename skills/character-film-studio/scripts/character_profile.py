#!/usr/bin/env python3
"""Validate a character identity and shot-continuity profile.

This checks profile structure only; it does not inspect images or generate media.
"""
import argparse
import json
import math
import re
from pathlib import Path

MAX_BYTES = 1024 * 1024
PROFILE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
REFERENCE_ROLES = {"face", "full_body", "side", "back", "expression", "costume"}
ALLOWED_VARIATIONS = {"pose", "expression", "camera", "lighting", "background", "environment", "wardrobe"}
IDENTITY_FORBIDDEN = {
    "face_shape", "facial_features", "skin_tone", "age_appearance",
    "body_proportions", "hair_style", "makeup", "signature_accessories",
}
CONFLICTING_VARIATIONS = {
    "identity", "face", "face_shape", "facial_features", "skin_tone",
    "age", "age_appearance", "body", "body_proportions", "hair",
    "hair_style", "makeup", "signature_accessories",
}


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _positive_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0


def validate_profile(profile):
    errors = []
    warnings = []
    if not isinstance(profile, dict):
        return {"status": "BLOCKED", "errors": ["profile must be a JSON object"], "warnings": [], "summary": {}}

    if profile.get("schema_version") != 1:
        errors.append("schema_version: expected 1")
    profile_id = profile.get("profile_id")
    if not _nonempty(profile_id) or not PROFILE_ID_RE.fullmatch(profile_id.strip() if isinstance(profile_id, str) else ""):
        errors.append("profile_id: required stable identifier")
    if profile.get("identity_lock") is not True:
        errors.append("identity_lock: must be true")

    references = profile.get("references")
    if not isinstance(references, list) or not references:
        errors.append("references: at least one canonical reference is required")
        references = []
    reference_ids = set()
    for index, reference in enumerate(references):
        label = f"references[{index}]"
        if not isinstance(reference, dict):
            errors.append(f"{label}: expected object")
            continue
        reference_id = reference.get("id")
        if not _nonempty(reference_id):
            errors.append(f"{label}.id: required non-empty string")
        elif reference_id in reference_ids:
            errors.append(f"{label}.id: duplicate reference ID")
        else:
            reference_ids.add(reference_id)
        role = reference.get("role")
        if not isinstance(role, str) or role not in REFERENCE_ROLES:
            errors.append(f"{label}.role: unsupported reference role")
        if not _nonempty(reference.get("source")):
            errors.append(f"{label}.source: record where the reference came from")

    anchors = profile.get("identity_anchors")
    required_anchors = ("face_shape", "eyes", "nose", "lips", "skin_tone", "age_appearance")
    if not isinstance(anchors, dict):
        errors.append("identity_anchors: required object")
        anchors = {}
    for key in required_anchors:
        if not _nonempty(anchors.get(key)):
            errors.append(f"identity_anchors.{key}: required preservation anchor")

    body = profile.get("body_proportions")
    if not isinstance(body, dict):
        errors.append("body_proportions: required object")
        body = {}
    if body.get("lock_to_reference") is not True:
        errors.append("body_proportions.lock_to_reference: must be true")
    if body.get("beautify") is not False:
        errors.append("body_proportions.beautify: must be false")
    if body.get("alter_body") is not False:
        errors.append("body_proportions.alter_body: must be false")
    ratio = body.get("ratio")
    if ratio is not None:
        if not isinstance(ratio, dict) or not _positive_number(ratio.get("upper")) or not _positive_number(ratio.get("lower")):
            errors.append("body_proportions.ratio: provide positive upper and lower values or null")

    for section in ("hair", "makeup", "accessories"):
        item = profile.get(section)
        if not isinstance(item, dict):
            errors.append(f"{section}: required object")
            continue
        if item.get("lock_to_reference") is not True:
            errors.append(f"{section}.lock_to_reference: must be true")
        if not _nonempty(item.get("description")):
            errors.append(f"{section}.description: required continuity description")

    wardrobe = profile.get("wardrobe")
    if not isinstance(wardrobe, dict):
        errors.append("wardrobe: required object")
        wardrobe = {}
    if wardrobe.get("lock_to_reference") is not True:
        errors.append("wardrobe.lock_to_reference: must remain true")
    allow_outfit_changes = wardrobe.get("allow_outfit_changes")
    if not isinstance(allow_outfit_changes, bool):
        errors.append("wardrobe.allow_outfit_changes: expected boolean")
        allow_outfit_changes = False
    outfit_change_approved = wardrobe.get("outfit_change_approved")
    if not isinstance(outfit_change_approved, bool):
        errors.append("wardrobe.outfit_change_approved: expected boolean")
        outfit_change_approved = False
    if allow_outfit_changes and not outfit_change_approved:
        errors.append("wardrobe.outfit_change_approved: outfit changes require explicit user approval")

    allowed = profile.get("allowed_variations")
    if not isinstance(allowed, list) or any(not _nonempty(item) for item in allowed):
        errors.append("allowed_variations: expected an array of variation names")
        allowed = []
    for item in allowed:
        if item not in ALLOWED_VARIATIONS:
            errors.append(f"allowed_variations: unsupported variation {item}")
        if item in CONFLICTING_VARIATIONS:
            errors.append(f"allowed_variations: {item} conflicts with identity lock")
        if item == "wardrobe" and not (allow_outfit_changes and outfit_change_approved):
            errors.append("allowed_variations: wardrobe requires explicit outfit-change approval")

    forbidden = profile.get("forbidden_changes")
    if not isinstance(forbidden, list) or any(not _nonempty(item) for item in forbidden):
        errors.append("forbidden_changes: expected an array of identity invariants")
        forbidden = []
    missing_forbidden = sorted(IDENTITY_FORBIDDEN - set(forbidden))
    if missing_forbidden:
        errors.append("forbidden_changes: missing identity invariants: " + ", ".join(missing_forbidden))

    shots = profile.get("shots")
    if not isinstance(shots, list) or not shots:
        errors.append("shots: at least one shot definition is required")
        shots = []
    shot_ids = set()
    for index, shot in enumerate(shots):
        label = f"shots[{index}]"
        if not isinstance(shot, dict):
            errors.append(f"{label}: expected object")
            continue
        shot_id = shot.get("id")
        if not _nonempty(shot_id):
            errors.append(f"{label}.id: required non-empty string")
        elif shot_id in shot_ids:
            errors.append(f"{label}.id: duplicate shot ID")
        else:
            shot_ids.add(shot_id)
        for key in ("pose", "camera", "environment"):
            if not _nonempty(shot.get(key)):
                errors.append(f"{label}.{key}: required non-empty string")
        wardrobe_change = shot.get("wardrobe_change", False)
        if not isinstance(wardrobe_change, bool):
            errors.append(f"{label}.wardrobe_change: expected boolean")
        elif wardrobe_change and not (allow_outfit_changes and outfit_change_approved):
            errors.append(f"{label}.wardrobe_change: not approved by the profile")

    constraints = profile.get("prompt_constraints")
    if not isinstance(constraints, list) or len(constraints) < 3 or any(not _nonempty(item) for item in constraints):
        errors.append("prompt_constraints: at least three explicit non-empty constraints are required")

    if errors:
        warnings.append("Fix all blockers and compare generated outputs with the canonical references before approval.")
    status = "BLOCKED" if errors else ("REVIEW_REQUIRED" if warnings else "READY_FOR_HUMAN_REVIEW")
    return {
        "status": status,
        "profile_id": profile_id,
        "summary": {
            "reference_count": len(reference_ids),
            "shot_count": len([shot for shot in shots if isinstance(shot, dict)]),
            "identity_lock": profile.get("identity_lock") is True,
            "body_lock": body.get("lock_to_reference") is True,
            "outfit_changes_approved": allow_outfit_changes and outfit_change_approved,
        },
        "errors": errors,
        "warnings": warnings,
        "limitations": [
            "The validator does not inspect reference image pixels or compare generated outputs.",
            "A valid profile is not proof that a generated image preserves identity.",
            "Human visual review against canonical references is required before approving a result.",
        ],
    }


def load_profile(path):
    source = Path(path)
    if source.is_symlink() or not source.is_file():
        raise ValueError("input must be an existing regular file, not a symlink")
    if source.stat().st_size > MAX_BYTES:
        raise ValueError("input exceeds 1 MiB")
    return json.loads(source.read_text(encoding="utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate a character identity and shot-continuity profile")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="check identity locks, references, proportions and shot variations")
    validate.add_argument("input")
    validate.add_argument("--output", help="write a new JSON report; existing files are never overwritten")
    args = parser.parse_args(argv)
    try:
        report = validate_profile(load_profile(args.input))
        rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            destination = Path(args.output)
            if destination.exists() or destination.is_symlink():
                raise ValueError("output already exists; choose a new report path")
            with destination.open("x", encoding="utf-8") as handle:
                handle.write(rendered)
        print(rendered, end="")
        return 2 if report["status"] == "BLOCKED" else 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
