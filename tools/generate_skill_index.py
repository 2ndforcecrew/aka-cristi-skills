#!/usr/bin/env python3
"""Generate the skill index (docs/skill-index.json).

Reads the frontmatter of every SKILL.md under skills/ (all 40 skills
are native) and writes one lightweight entry per skill: name, source,
installable verdict, one-sentence description, trigger keywords,
routing phase, and the sha256 of the SKILL.md (integrity anchor — the
evals compare the recorded hash against the working tree so an
accidental edit to a SKILL.md is caught).

Deterministic: entries are sorted by name, JSON keys are sorted,
output ends with a single newline. Re-running produces a
byte-identical file. Default generation also refreshes the index and
dedup decision copies bundled under CHEF's references/ directory so
installed Skills do not depend on the repository layout. Use --check
to verify all default outputs are fresh (CI guard); exit 1 on any
difference. An explicit --output only reads/writes that output.

Stdlib only, no network. Every skill is installable. The phase
taxonomy mirrors the discovery flowchart in
skills/using-agent-skills/SKILL.md, with the fifteen format-standard
skills slotted into their phases.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")

# Routing phase per skill (key: "native/<name>").
# Phases follow the using-agent-skills discovery flowchart; the nine
# format-standard skills slot into the phase where they fire. Every
# collected skill MUST have an entry here: collect_skills() raises on
# a missing key (fail loud, never a silent empty phase — a new skill
# without a phase must be classified before the index can be
# generated).
PHASES = {
    "native/chef-orchestrator": "Orchestrate",
    "native/dual-engine-routing": "Orchestrate",
    "native/interview-me": "Define",
    "native/feature-journey-map": "Plan",
    "native/verified-change-loop": "Verify",
    "native/chef-control-center": "Verify",
    "native/industry-research-engine": "Plan",
    "native/business-automation-engine": "Build",
    "native/character-film-studio": "Build",
    "native/skill-evaluation-gate": "Review",
    "native/visual-design": "Build",
    "native/awwwards-web-design": "Build",
    "native/accessibility-engineering": "Review",
    "native/api-and-interface-design": "Build",
    "native/browser-testing-with-devtools": "Verify",
    "native/ci-cd-and-automation": "Ship",
    "native/code-review-and-quality": "Review",
    "native/code-simplification": "Review",
    "native/constraint-driven-development": "Define",
    "native/context-engineering": "Build",
    "native/debugging-and-error-recovery": "Verify",
    "native/deprecation-and-migration": "Ship",
    "native/documentation-and-adrs": "Ship",
    "native/doubt-driven-development": "Build",
    "native/frontend-ui-engineering": "Build",
    "native/gsap-animation-engineering": "Build",
    "native/st-web-design": "Build",
    "native/git-workflow-and-versioning": "Ship",
    "native/idea-refine": "Define",
    "native/incremental-implementation": "Build",
    "native/observability-and-instrumentation": "Ship",
    "native/performance-optimization": "Review",
    "native/planning-and-task-breakdown": "Plan",
    "native/security-and-hardening": "Review",
    "native/shipping-and-launch": "Ship",
    "native/source-driven-development": "Build",
    "native/spec-driven-development": "Define",
    "native/test-driven-development": "Verify",
    "native/using-agent-skills": "Meta",
    "native/premium-commercial-web-design": "Build",
}

# Short routing notes, only where the default trigger text is not
# enough to disambiguate. Keys are "native/<name>".
ROUTE_NOTES = {
    "native/using-agent-skills": "meta — discovery flowchart reference, not a task skill",
    "native/doubt-driven-development": (
        "cross-model second opinion only with explicit user "
        "authorization per invocation; read-only sandbox"
    ),
    "native/constraint-driven-development": (
        "interview needs a live user; non-interactive contexts apply the floor only"
    ),
    "native/visual-design": (
        "design direction and style judgement; engineering UI implementation "
        "goes to frontend-ui-engineering"
    ),
    "native/awwwards-web-design": (
        "Awwwards-style web direction from the case library; general web "
        "direction goes to visual-design"
    ),
    "native/frontend-ui-engineering": (
        "engineering UI implementation; design direction goes to visual-design"
    ),
    "native/character-film-studio": (
        "character continuity; canonical references, identity and body locks, "
        "styling invariants, controlled shot variations and visual review"
    ),
    "native/business-automation-engine": (
        "business process automation; idempotent writes, least-privilege scopes, "
        "approval gates, bounded retries, compensation and auditability"
    ),
    "native/industry-research-engine": (
        "industry and market research; claim-level sources, independent corroboration, "
        "geography/date scope, confidence and decision-ready analysis"
    ),
    "native/st-web-design": (
        "unified website workflow; coordinates visual direction, optional Awwwards and GSAP, "
        "frontend implementation, quality gates, and browser verification"
    ),
    "native/premium-commercial-web-design": (
        "premium commercial site orchestration; art direction, authentic media, "
        "purposeful motion, responsive engineering and browser QA"
    ),
    "native/gsap-animation-engineering": (
        "GSAP motion implementation; use CSS for simple state transitions"
    ),
    "native/test-driven-development": (
        "new logic or behaviour goes TDD first; a reported defect or CI "
        "failure goes to verified-change-loop"
    ),
    "native/verified-change-loop": (
        "reported defect, CI failure, or change needing independent "
        "verification; new logic goes to test-driven-development"
    ),
    "native/code-review-and-quality": (
        "reviews code diffs; reviewing a Skill goes to skill-evaluation-gate"
    ),
    "native/skill-evaluation-gate": (
        "reviews candidate Skills; reviewing code goes to code-review-and-quality"
    ),
    "native/planning-and-task-breakdown": (
        "spec goes to ordered tasks; mapping a real user journey goes to "
        "feature-journey-map"
    ),
    "native/feature-journey-map": (
        "map a real user journey after planning; decomposing a spec goes to "
        "planning-and-task-breakdown"
    ),
}


def parse_frontmatter(text):
    """Parse the leading --- block into a dict; None when absent."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    out = {}
    for line in match.group(1).splitlines():
        key_match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if key_match:
            out[key_match.group(1)] = key_match.group(2).strip()
    return out


def first_sentence(text):
    """First sentence of a description (the one-line summary)."""
    text = " ".join(text.split())
    parts = re.split(r"\.\s+", text, maxsplit=1)
    sentence = parts[0].strip()
    if not sentence.endswith("."):
        sentence += "."
    return sentence


def trigger_text(description, limit=300):
    """The 'Use when ...' portion of a description, capped at a word
    boundary so the index stays light."""
    match = re.search(r"use when\b", description, re.IGNORECASE)
    if not match:
        return ""
    triggers = description[match.start():].strip()
    triggers = " ".join(triggers.split())
    if len(triggers) <= limit:
        return triggers
    cut = triggers[:limit].rsplit(" ", 1)[0]
    return cut + " …"


def collect_skills(repo_root):
    """Read every native SKILL.md under skills/; return entry dicts."""
    entries = []
    skills_dir = repo_root / "skills"
    for skill_dir in sorted(skills_dir.iterdir()):
        path = skill_dir / "SKILL.md"
        if not skill_dir.is_dir() or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        frontmatter = parse_frontmatter(text)
        if frontmatter is None:
            raise ValueError(f"{path}: missing frontmatter")
        name = frontmatter.get("name", "")
        description = frontmatter.get("description", "")
        if not NAME_RE.match(name or ""):
            raise ValueError(f"{path}: bad frontmatter name {name!r}")
        if name != skill_dir.name:
            raise ValueError(
                f"{path}: frontmatter name {name!r} != directory {skill_dir.name!r}"
            )
        if not description.strip():
            raise ValueError(f"{path}: empty frontmatter description")
        key = f"native/{name}"
        phase = PHASES.get(key)
        if phase is None:
            raise ValueError(
                f"{path}: no routing phase for {key!r} — add it to PHASES"
            )
        entries.append(
            {
                "name": name,
                "source": "native",
                "installable": True,
                "phase": phase,
                "description": first_sentence(description),
                "triggers": trigger_text(description),
                "route_note": ROUTE_NOTES.get(key, ""),
                "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            }
        )
    entries.sort(key=lambda e: e["name"])
    return entries


def build_index(repo_root):
    """Build the full index document."""
    entries = collect_skills(repo_root)
    return {
        "generated_by": "tools/generate_skill_index.py",
        "generated_from": {
            "native": "skills/",
        },
        "counts": {
            "native": len(entries),
            "installable": len(entries),
            "reference_only": 0,
        },
        "skills": entries,
    }


def render(index):
    """Deterministic JSON rendering (sorted keys, 2-space indent)."""
    return json.dumps(index, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate docs/skill-index.json from SKILL.md frontmatter."
    )
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parents[1]),
        help="Repo root (default: parent of tools/).",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output path (default: <root>/docs/skill-index.json).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 1 when the on-disk index differs from the generated one.",
    )
    args = parser.parse_args(argv)
    root = Path(args.root)
    output = Path(args.output) if args.output else root / "docs" / "skill-index.json"
    index = build_index(root)
    text = render(index)
    outputs = {output: text}
    if args.output is None:
        bundled = root / "skills" / "chef-orchestrator" / "references"
        outputs[bundled / "skill-index.json"] = text
        outputs[bundled / "dedup-decisions.md"] = (
            root / "docs" / "dedup-decisions.md"
        ).read_text(encoding="utf-8")
    if args.check:
        stale = [
            path for path, expected in outputs.items()
            if not path.is_file() or path.read_text(encoding="utf-8") != expected
        ]
        if stale:
            for path in stale:
                print(f"index/reference out of date: {path} (run without --check to regenerate)")
            return 1
        print(f"index fresh: {output} ({index['counts']['installable']} installable, "
              f"{index['counts']['reference_only']} reference-only)")
        return 0
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
    print(f"wrote {output} ({len(index['skills'])} skills, "
          f"{index['counts']['installable']} installable, "
          f"{index['counts']['reference_only']} reference-only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
