#!/usr/bin/env python3
"""Validate the structure and citation discipline of an industry research brief.

This tool performs no network requests and does not prove that a source or claim is true.
"""
import argparse
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES = 2 * 1024 * 1024
SOURCE_TYPES = {"primary", "government", "academic", "trade", "news", "company", "other"}
CLAIM_TYPES = {"fact", "estimate", "forecast", "assumption", "recommendation"}
CLAIM_STATUSES = {"supported", "partial", "unsupported", "unverified"}
MATERIALITY = {"high", "medium", "low"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")


def _date(value, field, errors, *, required=False):
    if value in (None, "") and not required:
        return None
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        errors.append(f"{field}: expected ISO date YYYY-MM-DD")
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        errors.append(f"{field}: expected ISO date YYYY-MM-DD")
        return None


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate_brief(brief):
    errors = []
    warnings = []
    if not isinstance(brief, dict):
        return {"status": "BLOCKED", "errors": ["brief must be a JSON object"], "warnings": [], "summary": {}}

    required_text = ("research_id", "topic", "industry", "geography", "decision_context")
    for key in required_text:
        if not _nonempty(brief.get(key)):
            errors.append(f"{key}: required non-empty string")
    if _nonempty(brief.get("research_id")) and not ID_RE.fullmatch(brief["research_id"].strip()):
        errors.append("research_id: use 1..80 letters, digits, dot, underscore or hyphen")
    if brief.get("schema_version") != 1:
        errors.append("schema_version: expected 1")

    as_of = _date(brief.get("as_of"), "as_of", errors, required=True)
    if as_of and as_of > date.today():
        errors.append("as_of: cannot be in the future")

    raw_sources = brief.get("sources")
    if not isinstance(raw_sources, list) or not raw_sources:
        errors.append("sources: expected a non-empty array")
        raw_sources = []
    if len(raw_sources) > 500:
        errors.append("sources: maximum 500 entries")
    source_by_id = {}
    source_groups = {}
    source_type_counts = Counter()
    for index, source in enumerate(raw_sources):
        label = f"sources[{index}]"
        if not isinstance(source, dict):
            errors.append(f"{label}: expected object")
            continue
        source_id = source.get("id")
        if not _nonempty(source_id) or not ID_RE.fullmatch(source_id.strip() if isinstance(source_id, str) else ""):
            errors.append(f"{label}.id: required stable identifier")
            continue
        source_id = source_id.strip()
        if source_id in source_by_id:
            errors.append(f"{label}.id: duplicate source ID {source_id}")
        else:
            source_by_id[source_id] = source
        for key in ("title", "publisher", "independence_group"):
            if not _nonempty(source.get(key)):
                errors.append(f"{label}.{key}: required non-empty string")
        url = source.get("url")
        if not _nonempty(url):
            errors.append(f"{label}.url: required HTTPS URL")
        else:
            try:
                parsed = urlsplit(url.strip())
                if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
                    errors.append(f"{label}.url: must be an HTTPS URL without embedded credentials")
                else:
                    _ = parsed.port  # Accessing port validates its syntax and range.
            except ValueError:
                errors.append(f"{label}.url: malformed URL")
        source_type = source.get("source_type")
        if not isinstance(source_type, str) or source_type not in SOURCE_TYPES:
            errors.append(f"{label}.source_type: unsupported source type")
        else:
            source_type_counts[source_type] += 1
        group = source.get("independence_group")
        if _nonempty(group):
            source_groups[source_id] = group.strip().casefold()
        published = _date(source.get("published_at"), f"{label}.published_at", errors)
        accessed = _date(source.get("accessed_at"), f"{label}.accessed_at", errors, required=True)
        if published and accessed and published > accessed:
            errors.append(f"{label}.published_at: cannot be later than accessed_at")
        if accessed and as_of and accessed > as_of:
            errors.append(f"{label}.accessed_at: cannot be later than research as_of date")
        if published is None:
            warnings.append(f"{label}: publication date unavailable; freshness cannot be assessed")

    raw_claims = brief.get("claims")
    if not isinstance(raw_claims, list) or not raw_claims:
        errors.append("claims: expected a non-empty array")
        raw_claims = []
    if len(raw_claims) > 1000:
        errors.append("claims: maximum 1000 entries")
    claim_ids = set()
    claim_status_counts = Counter()
    claim_reviews = []
    for index, claim in enumerate(raw_claims):
        label = f"claims[{index}]"
        if not isinstance(claim, dict):
            errors.append(f"{label}: expected object")
            continue
        claim_id = claim.get("id")
        if not _nonempty(claim_id) or not ID_RE.fullmatch(claim_id.strip() if isinstance(claim_id, str) else ""):
            errors.append(f"{label}.id: required stable identifier")
        elif claim_id.strip() in claim_ids:
            errors.append(f"{label}.id: duplicate claim ID {claim_id}")
        else:
            claim_ids.add(claim_id.strip())
        if not _nonempty(claim.get("text")):
            errors.append(f"{label}.text: required non-empty claim")
        claim_type = claim.get("claim_type")
        if not isinstance(claim_type, str) or claim_type not in CLAIM_TYPES:
            errors.append(f"{label}.claim_type: unsupported claim type")
        status = claim.get("status")
        if not isinstance(status, str) or status not in CLAIM_STATUSES:
            errors.append(f"{label}.status: unsupported evidence status")
            status = "INVALID"
        else:
            claim_status_counts[status] += 1
        materiality = claim.get("materiality")
        if not isinstance(materiality, str) or materiality not in MATERIALITY:
            errors.append(f"{label}.materiality: expected high, medium or low")
            materiality = "INVALID"
        confidence = claim.get("confidence")
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            errors.append(f"{label}.confidence: expected number from 0 to 1")
            confidence = None
        source_ids = claim.get("source_ids")
        if not isinstance(source_ids, list) or any(not isinstance(x, str) for x in source_ids):
            errors.append(f"{label}.source_ids: expected array of source IDs")
            source_ids = []
        if len(source_ids) != len(set(source_ids)):
            errors.append(f"{label}.source_ids: duplicate source reference")
        unknown = [sid for sid in source_ids if sid not in source_by_id]
        if unknown:
            errors.append(f"{label}.source_ids: unknown IDs {', '.join(unknown)}")
        valid_ids = [sid for sid in source_ids if sid in source_groups]
        groups = sorted({source_groups[sid] for sid in valid_ids})
        if status in {"supported", "partial"} and not valid_ids:
            errors.append(f"{label}: {status} claim requires at least one valid source")
        if status == "supported" and materiality == "high" and len(groups) < 2:
            errors.append(f"{label}: high-materiality supported claim requires two independent source groups")
        elif status == "supported" and len(groups) < 2:
            warnings.append(f"{label}: supported claim has fewer than two independent source groups")
        if status in {"unsupported", "unverified"}:
            warnings.append(f"{label}: claim remains {status}; do not present it as established fact")
        claim_reviews.append({
            "id": claim.get("id"),
            "status": status if status in CLAIM_STATUSES else "INVALID",
            "materiality": materiality if materiality in MATERIALITY else "INVALID",
            "confidence": confidence,
            "source_count": len(valid_ids),
            "independent_source_groups": len(groups),
        })

    status = "BLOCKED" if errors else ("REVIEW_REQUIRED" if warnings else "READY_FOR_HUMAN_REVIEW")
    return {
        "status": status,
        "research_id": brief.get("research_id"),
        "as_of": brief.get("as_of"),
        "summary": {
            "source_count": len(source_by_id),
            "independent_source_groups": len(set(source_groups.values())),
            "source_type_counts": dict(sorted(source_type_counts.items())),
            "claim_count": len(claim_reviews),
            "claim_status_counts": dict(sorted(claim_status_counts.items())),
            "high_materiality_claims": sum(1 for c in claim_reviews if c["materiality"] == "high"),
        },
        "claims": claim_reviews,
        "errors": errors,
        "warnings": warnings,
        "limitations": [
            "No network request was made; URL reachability and source authenticity are not verified.",
            "Citation presence and source-group labels do not prove claim truth or genuine independence.",
            "READY_FOR_HUMAN_REVIEW is not a factual verification or publication approval.",
        ],
    }


def load_brief(path):
    source = Path(path)
    if source.is_symlink() or not source.is_file():
        raise ValueError("input must be an existing regular file, not a symlink")
    if source.stat().st_size > MAX_BYTES:
        raise ValueError("input exceeds 2 MiB")
    return json.loads(source.read_text(encoding="utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate an AKA.CRISTI industry research evidence package")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="check structure, source provenance and claim citations")
    validate.add_argument("input")
    validate.add_argument("--output", help="write a new JSON report file; existing files are never overwritten")
    args = parser.parse_args(argv)
    try:
        report = validate_brief(load_brief(args.input))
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
