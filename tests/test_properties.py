"""Property tests for the 20 factual errors E1-E20 (perf-plan.md section 4).

E1-E7 were still red on HEAD ``e4138a3`` (TDD: these tests failed first,
then the fixes turned them green). E8-E20 are regressions for fixes
already merged; they must stay green, and a red one means either the
test or the code regressed -- never loosen the test to force green.

Shared numeric-claim comparator (E2/E5/E6/E7/E20): the helpers at the
top of this file (``IndexCounts``, ``extract_*``, ``check_*``,
``classify_npx_invocations``) are intentionally generic so Implementers
B and D can reuse them: every numeric claim in a doc is checked against
``docs/skill-index.json`` as the oracle, never against a hardcoded
number in the test.

Run with either runner (both must pass)::

    python -m unittest discover -s tests
    python -m pytest tests/test_properties.py -q

Hypothesis settings: ``max_examples=100, deadline=None`` (slow CI
machines must not deadline-kill a property test).
"""

import importlib
import io
import json
import os
import random
import re
import string
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from collections import Counter
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from hypothesis import given, settings, strategies as st

REPO_ROOT = Path(__file__).resolve().parents[1]
_TESTS_DIR = Path(__file__).resolve().parent
for _p in (str(REPO_ROOT), str(_TESTS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from evals.run_evals import (  # noqa: E402
    EXPECTED_FINAL_SKILLS,
    load_routing_cases,
    orchestrator_mentions_skill,
)
from tools import chef_dual_engine  # noqa: E402
from tools import codex_permission_profiles as profiles  # noqa: E402
from tools import codex_probe_isolation as probe_iso  # noqa: E402
from tools import codex_trace_assert as trace_assert  # noqa: E402
from tools import prereq_check  # noqa: E402
from tools import quick_install  # noqa: E402
from tools import verify_four_agents as v4  # noqa: E402

SETTINGS = settings(max_examples=100, deadline=None)

# ---------------------------------------------------------------------------
# Shared numeric-claim comparator (E2/E5/E6/E7/E20)
# ---------------------------------------------------------------------------

NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
    "nineteen": 19, "twenty": 20,
}
_NUM = r"(?:\d+|" + "|".join(NUMBER_WORDS) + r")"


def _to_int(token):
    """A digit string or an English number word -> int; None if neither."""
    token = token.strip().lower()
    if token.isdigit():
        return int(token)
    return NUMBER_WORDS.get(token)


class IndexCounts:
    """The index is the oracle: every count claim must match it."""

    def __init__(self, total, native, vendor, installable, reference_only):
        self.total = total
        self.native = native
        self.vendor = vendor
        self.installable = installable
        self.reference_only = reference_only

    @property
    def vendored_installable(self):
        return self.vendor - self.reference_only

    @classmethod
    def from_index(cls, path=None):
        index = json.loads(
            (Path(path) if path else REPO_ROOT / "docs" / "skill-index.json")
            .read_text(encoding="utf-8"))
        counts = index["counts"]
        # The index no longer carries a "vendor" key (all 40 skills are
        # native since PR #126); default it to 0.
        return cls(len(index["skills"]), counts["native"],
                   counts.get("vendor", 0),
                   counts["installable"], counts["reference_only"])

    def as_dict(self):
        return {"total": self.total, "native": self.native,
                "vendor": self.vendor, "installable": self.installable,
                "reference_only": self.reference_only,
                "vendored_installable": self.vendored_installable}


def load_index_counts():
    return IndexCounts.from_index()


_CAP_RE = re.compile(
    r"(?P<total>\d+)\s+capabilit(?:y|ies)\s*\(\s*"
    r"(?P<native>\d+)\s*native\s*\+\s*(?P<vendor>\d+)\s*vendored\s*\)")
_NATIVE_RE = re.compile(r"(?P<num>" + _NUM + r")\s+native skills?\b", re.I)
_VENDORED_RE = re.compile(r"(?P<num>" + _NUM + r")\s+vendored\b", re.I)
_INSTALLABLE_RE = re.compile(
    r"(?P<num>" + _NUM + r")\s+installable\b", re.I)
_FRACTION_RE = re.compile(r"(?P<num>\d+)\s*/\s*(?P<den>\d+)")
_RULE_RE = re.compile(r"^##\s+(?P<num>\d+)[｜|]", re.M)


def extract_capabilities_claims(text):
    """[(total, native, vendor)] from 'N capabilities (A native + B vendored)'."""
    return [(int(m.group("total")), int(m.group("native")),
             int(m.group("vendor")))
            for m in _CAP_RE.finditer(text)]


def extract_count_claims(text, pattern):
    """[int] from '<number-word|digits> <unit>' claims matched by pattern."""
    return [_to_int(m.group("num")) for m in pattern.finditer(text)
            if _to_int(m.group("num")) is not None]


def extract_fraction_claims(text):
    """[(numerator, denominator)] for every 'x/y' in the text."""
    return [(int(m.group("num")), int(m.group("den")))
            for m in _FRACTION_RE.finditer(text)]


def extract_rule_numbers(text):
    """[int] rule numbers from '## NN｜' / '## NN|' headings, in order."""
    return [int(m.group("num")) for m in _RULE_RE.finditer(text)]


def check_capabilities_claims(text, counts):
    """Mismatch strings for capabilities claims; [] means all agree."""
    problems = []
    for total, native, vendor in extract_capabilities_claims(text):
        if (total, native, vendor) != (counts.total, counts.native,
                                       counts.vendor):
            problems.append(
                "%d capabilities (%d native + %d vendored) != "
                "index %d (%d native + %d vendored)"
                % (total, native, vendor, counts.total, counts.native,
                   counts.vendor))
    return problems


def check_count_claims(text, pattern, expected, unit):
    """Mismatch strings for '<number> <unit>' claims; [] means all agree."""
    return ["%s %s != index %s" % (got, unit, expected)
            for got in extract_count_claims(text, pattern)
            if got != expected]


def check_field_validation_status(text):
    """Mismatch strings for strict field-validation 'x/3' status claims.

    Only lines that actually state the field-validation status count
    (they mention field-validation together with remains/status/passes);
    section scores (``3/5``), plan targets (``1/3 -> 2/3``) and other
    fractions are different quantities and are deliberately ignored.
    All status claims in one file must agree with each other.
    """
    values = []
    for line in text.splitlines():
        low = line.lower()
        if "field-validation" in low and any(
                word in low for word in ("remains", "status", "passes")):
            values.extend(num for num, den in extract_fraction_claims(line)
                          if den == 3)
    if len(set(values)) <= 1:
        return []
    return ["conflicting field-validation status claims: %s" % (values,)]


def mutate_first_number(text, new_value):
    """Replace the first standalone integer in *text* (mutation helper)."""
    return re.sub(r"\d+", str(new_value), text, count=1)


# --- npx pin classifier (E13) ---------------------------------------------

_PKG_PIN_RE = re.compile(
    r"^@?[A-Za-z0-9][A-Za-z0-9._/-]*@\d+\.\d+\.\d+"
    r"(?:-[A-Za-z0-9.]+)?$")
_SHELL_NPX_RE = re.compile(r"^\s*npx\s+(?P<rest>.+)$")
_JSON_NPX_RE = re.compile(r'"command"\s*:\s*"npx"')
_JSON_ARGS_RE = re.compile(r'"args"\s*:\s*\[(?P<args>[^\]]*)\]')


def _shell_tokens_pinned(rest):
    """First non-flag token after `npx` must be pkg@semver."""
    for token in rest.split():
        if token in ("-y", "--yes", "--"):
            continue
        return bool(_PKG_PIN_RE.match(token.strip("\"'`, ")))
    return False


def classify_npx_invocations(text):
    """Classify every real `npx` invocation in *text*.

    Returns [{form: 'shell'|'json', pinned: bool, snippet}]. Prose
    mentions of npx (mid-sentence, no invocation) are not invocations
    and are ignored. A bare `npx <pkg>` without @semver is unpinned.
    """
    found = []
    for line in text.splitlines():
        m = _SHELL_NPX_RE.match(line)
        if m:
            found.append({"form": "shell",
                          "pinned": _shell_tokens_pinned(m.group("rest")),
                          "snippet": line.strip()})
    for m in _JSON_NPX_RE.finditer(text):
        args = _JSON_ARGS_RE.search(text, m.end())
        tokens = ([t.strip().strip("\"'") for t in args.group("args").split(",")]
                  if args else [])
        pinned = any(_PKG_PIN_RE.match(t) for t in tokens)
        found.append({"form": "json", "pinned": pinned,
                      "snippet": text[m.start():m.start() + 60].strip()})
    return found


# ---------------------------------------------------------------------------
# Comparator self-tests: the checker must have teeth (mutation detection)
# ---------------------------------------------------------------------------

class NumericClaimComparatorTests(unittest.TestCase):
    def test_capabilities_checker_accepts_true_claim(self):
        counts = IndexCounts(34, 34, 0, 34, 0)
        text = "covers all 34 capabilities (34 native + 0 vendored), 34 installable."
        self.assertEqual(check_capabilities_claims(text, counts), [])
        self.assertEqual(check_count_claims(text, _INSTALLABLE_RE, 34,
                                            "installable"), [])

    @SETTINGS
    @given(total=st.integers(min_value=0, max_value=60),
           native=st.integers(min_value=0, max_value=60),
           vendor=st.integers(min_value=0, max_value=60))
    def test_capabilities_checker_verdict_matches_oracle(self, total, native,
                                                         vendor):
        counts = IndexCounts(34, 34, 0, 34, 0)
        text = "covers all %d capabilities (%d native + %d vendored)." % (
            total, native, vendor)
        problems = check_capabilities_claims(text, counts)
        self.assertEqual(not problems, (total, native, vendor) == (34, 34, 0))

    @SETTINGS
    @given(native=st.integers(min_value=0, max_value=40))
    def test_native_claim_checker_verdict_matches_oracle(self, native):
        counts = IndexCounts(34, 34, 0, 34, 0)
        text = "%d native skills plus 0 vendored engineering skills." % native
        problems = check_count_claims(text, _NATIVE_RE, 34, "native skills")
        self.assertEqual(not problems, native == 34)

    @SETTINGS
    @given(word=st.sampled_from(sorted(NUMBER_WORDS)))
    def test_number_word_mapping_round_trips(self, word):
        self.assertEqual(_to_int(word), NUMBER_WORDS[word])
        self.assertEqual(_to_int(str(NUMBER_WORDS[word])),
                         NUMBER_WORDS[word])

    @SETTINGS
    @given(n=st.integers(min_value=0, max_value=99))
    def test_mutating_a_true_claim_is_flagged(self, n):
        counts = IndexCounts(34, 34, 0, 34, 0)
        assume = (n != 34)
        if not assume:
            return
        text = mutate_first_number(
            "covers all 34 capabilities (34 native + 0 vendored).", n)
        self.assertTrue(check_capabilities_claims(text, counts))

    def test_fraction_status_checker_ignores_scores_and_targets(self):
        text = ("Overall strict field-validation status remains 0/3.\n"
                "Section score A 3/5, B 4/5.\n"
                "### PLAN conditions (1/3 -> 2/3)\n")
        self.assertEqual(check_field_validation_status(text), [])
        conflicting = ("Overall strict field-validation status remains 0/3.\n"
                       "Strict overall field-validation remains 1/3.\n")
        self.assertTrue(check_field_validation_status(conflicting))

    @SETTINGS
    @given(nums=st.lists(st.integers(min_value=0, max_value=3),
                         min_size=2, max_size=4))
    def test_fraction_status_checker_flags_disagreement(self, nums):
        if len(set(nums)) <= 1:
            return
        text = "\n".join(
            "field-validation status remains %d/3." % n for n in nums)
        self.assertTrue(check_field_validation_status(text))
        text = "\n".join(
            "field-validation status remains %d/3." % nums[0] for _ in nums)
        self.assertEqual(check_field_validation_status(text), [])


# ---------------------------------------------------------------------------
# Synthetic Codex rollout helpers (E16/E17/E18)
# ---------------------------------------------------------------------------

def _uuid(n):
    return "%08x-0000-4000-8000-%012x" % (n, n)


_TASK_FOR_ROLE = {"aka_research": "research", "aka_coding": "coding",
                  "aka_qa": "qa", "aka_automation": "automation"}


def _spawn_call(call_id, role):
    return {"type": "response_item", "payload": {
        "type": "function_call", "call_id": call_id,
        "name": "spawn_agent",
        "arguments": json.dumps({"agent_type": role})}}


def _spawn_task_output(call_id, task):
    return {"type": "response_item", "payload": {
        "type": "function_call_output", "call_id": call_id,
        "output": json.dumps({"task_name": "/root/" + task})}}


def _write_rollout(home, thread_id, parent, role, task=None,
                   completed=False, two_meta=False, extra_spawn_metas=0,
                   events=None):
    """Write a synthetic Codex rollout file under home/sessions/."""
    folder = home / "sessions" / "2026" / "12" / "01"
    folder.mkdir(parents=True, exist_ok=True)
    meta = {"id": thread_id,
            "timestamp": datetime.now(timezone.utc).isoformat()}
    if parent is not None:
        spawn = {"parent_thread_id": parent, "agent_role": role}
        if task is not None:
            spawn["agent_path"] = "/root/" + task
        meta["source"] = {"subagent": {"thread_spawn": spawn}}
    lines = [{"type": "session_meta", "payload": meta}]
    lines.extend(events or [])
    if two_meta and parent is not None:
        # A real child rollout carries TWO session_meta records: its own
        # (ordinal 0, with thread_spawn) and its parent's (ordinal 1,
        # embedded as subagent-history context, no thread_spawn block).
        lines.append({"type": "session_meta", "payload": {
            "id": parent,
            "timestamp": datetime.now(timezone.utc).isoformat()}})
    for i in range(extra_spawn_metas):
        lines.append({"type": "session_meta", "payload": {
            "id": _uuid(9000 + i),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": {"subagent": {"thread_spawn": {
                "parent_thread_id": parent, "agent_role": role,
                "agent_path": "/root/" + (task or "research")}}}}})
    if completed:
        lines.append({"type": "event_msg", "payload": {
            "type": "task_complete", "turn_id": "t1",
            "last_agent_message": "done"}})
    path = folder / (thread_id + ".jsonl")
    path.write_text("\n".join(json.dumps(x) for x in lines) + "\n",
                    encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# E1-E7: still broken on HEAD e4138a3 (red first, then fixed green)
# ---------------------------------------------------------------------------

_MODULE_REF_RE = re.compile(r"tools\.([a-z][a-z0-9_]*)")
_NATIVE_SKILL_DIRS = sorted(
    p.name for p in (REPO_ROOT / "skills").iterdir() if p.is_dir())


def _module_refs_in_skill_docs():
    """{skill: [referenced tools.<mod>]} for all 40 native SKILL.md."""
    refs = {}
    for name in _NATIVE_SKILL_DIRS:
        text = (REPO_ROOT / "skills" / name / "SKILL.md").read_text(
            encoding="utf-8")
        refs[name] = sorted(set(_MODULE_REF_RE.findall(text)))
    return refs


def _unresolvable_module_refs():
    """[(skill, module)] whose tools.<mod> cannot be imported."""
    bad = []
    for skill, mods in _module_refs_in_skill_docs().items():
        for mod in mods:
            try:
                importlib.import_module("tools." + mod)
            except ModuleNotFoundError:
                bad.append((skill, mod))
    return bad


class E1SkillEventsReferenceTests(unittest.TestCase):
    """E1 (text audit section 6-1): SKILL.md must not cite a module
    that does not exist. Source: unmerged text-audit branch fix."""

    def test_e1_skill_events_reference_resolves(self):
        self.assertEqual(_unresolvable_module_refs(), [],
                         msg="SKILL.md cites tools.<mod> that cannot be "
                             "imported (E1)")

    @SETTINGS
    @given(mod=st.from_regex(r"[a-z][a-z0-9_]{0,23}", fullmatch=True))
    def test_e1_random_module_name_is_rejected_unless_real(self, mod):
        real = {p.stem for p in (REPO_ROOT / "tools").glob("*.py")}
        if mod in real or mod.startswith("_"):
            return
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("tools." + mod)

    @SETTINGS
    @given(mod=st.from_regex(r"[a-z][a-z0-9_]{0,23}", fullmatch=True))
    def test_e1_mutated_reference_is_flagged(self, mod):
        real = {p.stem for p in (REPO_ROOT / "tools").glob("*.py")}
        if mod in real:
            return
        text = ("Read task state using `python -m tools.%s --db <db> list`."
                % mod)
        refs = _MODULE_REF_RE.findall(text)
        self.assertEqual(refs, [mod])
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("tools." + refs[0])


class E2OrchestratorCountsTests(unittest.TestCase):
    """E2 (text audit section 6-2): orchestrator SKILL.md numbers must
    match the index (40 total / 40 native / 0 vendored / 40 installable)
    and the routing table must have 40 rows."""

    def _orchestrator_text(self):
        return (REPO_ROOT / "skills" / "chef-orchestrator" / "SKILL.md"
                ).read_text(encoding="utf-8")

    def _routing_table_rows(self, text):
        start = text.index("### Routing table")
        rest = text[start:]
        end = rest.find("\n## ", 1)
        section = rest if end == -1 else rest[:end]
        rows = [line for line in section.splitlines()
                if line.startswith("|") and "`" in line
                and not line.startswith("|---")
                and "Intent (user's words)" not in line]
        return rows

    def test_e2_orchestrator_counts_match_index(self):
        counts = load_index_counts()
        text = self._orchestrator_text()
        self.assertEqual(check_capabilities_claims(text, counts), [])
        self.assertEqual(check_count_claims(text, _INSTALLABLE_RE,
                                            counts.installable,
                                            "installable"), [])
        rows = self._routing_table_rows(text)
        self.assertEqual(len(rows), counts.total,
                         msg="routing table rows != index skills")
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        missing = [e["name"] for e in index["skills"]
                   if not orchestrator_mentions_skill(text, e["name"])]
        self.assertEqual(missing, [])

    @SETTINGS
    @given(total=st.integers(min_value=0, max_value=60),
           native=st.integers(min_value=0, max_value=60),
           vendor=st.integers(min_value=0, max_value=60))
    def test_e2_mutated_capability_numbers_are_flagged(self, total, native,
                                                       vendor):
        counts = load_index_counts()
        text = ("The routing table covers all %d capabilities "
                "(%d native + %d vendored), 40 installable."
                % (total, native, vendor))
        flagged = bool(check_capabilities_claims(text, counts))
        self.assertEqual(flagged,
                         (total, native, vendor) != (counts.total,
                                                     counts.native,
                                                     counts.vendor))


# --- E3 prose-row comparators: README evals row + evals/README routing row
# The data file is the oracle: routing-cases.json (single file since
# PR #126 merged the vendored cases in). The 15 format-standard skills
# carry 3 cases each (45); the 25 converted skills carry 1 each plus
# interview-me's converted case (26); 71 total. The two prose rows
# below restate those numbers and must agree with the data; the stale
# 44/18/6 values D found were outside every comparator's coverage,
# which is what these close.

_EVALS_ROW_RE = re.compile(
    r"路由\s*(?P<total>\d+)\s*条（\s*格式标准\s*(?P<format_standard>\d+)"
    r"\s*\+\s*转换\s*(?P<converted>\d+)\s*）")
_ROUTING_CASES_ROW_RE = re.compile(
    r"(?P<total>\d+)\s+intent\s*→\s*expected-skill cases:\s*"
    r"(?P<per_format>\d+)\s+per format-standard skill\s*"
    r"\((?P<format_standard>\d+)\)\s*plus\s*"
    r"(?P<per_converted>\d+)\s+per converted skill\s*"
    r"\((?P<converted>\d+)\)")


def evals_route_totals():
    """(total_cases, format_standard_cases, converted_cases,
    format_standard_skills, converted_skills) from the data file.

    A format-standard skill carries 3 routing cases; interview-me
    carries a 4th (its converted case, merged 2026-12-10), so >= 3
    marks the format-standard set and exactly 3 of each such skill's
    cases are format-standard.
    """
    cases = load_routing_cases(REPO_ROOT / "evals" / "routing-cases.json")
    by_skill = Counter(c["expected_skill"] for c in cases)
    format_standard = {s for s, n in by_skill.items() if n >= 3}
    format_standard_cases = 3 * len(format_standard)
    return (len(cases), format_standard_cases,
            len(cases) - format_standard_cases,
            len(format_standard), len(by_skill) - len(format_standard))


def check_readme_evals_row(text, format_standard_cases, converted_cases):
    """Mismatch strings for the README '路由 N 条（格式标准 A + 转换 B）' row."""
    problems = []
    for m in _EVALS_ROW_RE.finditer(text):
        got = (int(m.group("total")), int(m.group("format_standard")),
               int(m.group("converted")))
        expected = (format_standard_cases + converted_cases,
                    format_standard_cases, converted_cases)
        if got != expected:
            problems.append("README evals row %s != data %s"
                            % (got, expected))
    return problems


def check_evals_readme_routing_row(text, total_cases,
                                   format_standard_cases, converted_cases):
    """Mismatch strings for the evals/README 'N intent -> ...' row."""
    problems = []
    for m in _ROUTING_CASES_ROW_RE.finditer(text):
        got = (int(m.group("total")), int(m.group("per_format")),
               int(m.group("format_standard")),
               int(m.group("per_converted")), int(m.group("converted")))
        expected = (total_cases, 3, format_standard_cases, 1,
                    converted_cases)
        if got != expected:
            problems.append("evals/README routing row %s != data %s"
                            % (got, expected))
    return problems


class E3ExpectedSkillsTests(unittest.TestCase):
    """E3 (text audit section 6-3): EXPECTED_FINAL_SKILLS == native
    skill dirs (40); routing cases: 15 format-standard skills carry 3
    each (45), 25 converted skills carry 1 each, interview-me carries
    a 4th (its converted case) -- 71 total; test_evals.py docstring
    says 40 skills."""

    def test_e3_expected_final_skills_match_disk(self):
        self.assertEqual(sorted(EXPECTED_FINAL_SKILLS),
                         _NATIVE_SKILL_DIRS)
        cases = load_routing_cases(REPO_ROOT / "evals" / "routing-cases.json")
        by_skill = Counter(c["expected_skill"] for c in cases)
        self.assertEqual(len(cases), 71)
        format_standard = {s for s, n in by_skill.items() if n >= 3}
        self.assertEqual(len(format_standard), 15)
        for skill in format_standard:
            self.assertEqual(
                by_skill[skill], 4 if skill == "interview-me" else 3,
                skill)
        for skill in by_skill:
            if skill not in format_standard:
                self.assertEqual(by_skill[skill], 1, skill)
        doc = (REPO_ROOT / "tests" / "test_evals.py").read_text(
            encoding="utf-8")
        # Module docstring (before the first import) must say 40 skills.
        docstring = doc.split('"""')[1]
        for claim in re.findall(r"(\d+)\s+skills", docstring):
            self.assertEqual(int(claim), len(EXPECTED_FINAL_SKILLS))

    @SETTINGS
    @given(drop=st.sampled_from(sorted(EXPECTED_FINAL_SKILLS)))
    def test_e3_dropping_one_expected_skill_is_detected(self, drop):
        reduced = [s for s in EXPECTED_FINAL_SKILLS if s != drop]
        self.assertNotEqual(sorted(reduced), _NATIVE_SKILL_DIRS)

    @SETTINGS
    @given(standard_skills=st.integers(min_value=0, max_value=20),
           converted_skills=st.integers(min_value=0, max_value=20))
    def test_e3_routing_row_parser_accepts_matching_counts(self, standard_skills, converted_skills):
        standard_cases = 3 * standard_skills
        converted_cases = converted_skills
        total_cases = standard_cases + converted_cases
        row = (
            f"{total_cases} intent → expected-skill cases: "
            f"3 per format-standard skill ({standard_cases}) plus "
            f"1 per converted skill ({converted_cases})"
        )
        self.assertEqual(
            check_evals_readme_routing_row(
                row, total_cases, standard_cases, converted_cases), [])
        mutated = row.replace(f"({standard_cases})", f"({standard_cases + 1})", 1)
        self.assertTrue(check_evals_readme_routing_row(
            mutated, total_cases, standard_cases, converted_cases))

    def test_e3_readme_evals_row_matches_routing_data(self):
        total, format_standard_cases, converted_cases, _, _ = (
            evals_route_totals())
        text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(len(_EVALS_ROW_RE.findall(text)), 1,
                         msg="README evals row missing or duplicated")
        self.assertEqual(
            check_readme_evals_row(text, format_standard_cases,
                                   converted_cases), [])

    def test_e3_evals_readme_routing_row_matches_routing_data(self):
        total, format_standard_cases, converted_cases, _, _ = (
            evals_route_totals())
        text = (REPO_ROOT / "evals" / "README.md").read_text(
            encoding="utf-8")
        self.assertEqual(len(_ROUTING_CASES_ROW_RE.findall(text)), 1,
                         msg="evals/README routing row missing or duplicated")
        self.assertEqual(
            check_evals_readme_routing_row(text, total,
                                           format_standard_cases,
                                           converted_cases), [])

    @SETTINGS
    @given(total=st.integers(min_value=0, max_value=80),
           format_standard=st.integers(min_value=0, max_value=60),
           converted=st.integers(min_value=0, max_value=60))
    def test_e3_mutated_readme_evals_row_is_flagged(
            self, total, format_standard, converted):
        _, format_standard_cases, converted_cases, _, _ = (
            evals_route_totals())
        text = ("结构 + 路由 %d 条（格式标准 %d + 转换 %d）"
                % (total, format_standard, converted))
        flagged = bool(check_readme_evals_row(text, format_standard_cases,
                                              converted_cases))
        expected = (format_standard_cases + converted_cases,
                    format_standard_cases, converted_cases)
        self.assertEqual(flagged,
                         (total, format_standard, converted) != expected)

    @SETTINGS
    @given(total=st.integers(min_value=0, max_value=60),
           per_format=st.integers(min_value=0, max_value=6),
           format_standard=st.integers(min_value=0, max_value=40),
           per_converted=st.integers(min_value=0, max_value=6),
           converted=st.integers(min_value=0, max_value=40))
    def test_e3_mutated_evals_readme_routing_row_is_flagged(
            self, total, per_format, format_standard, per_converted,
            converted):
        total_cases, format_standard_cases, converted_cases, _, _ = (
            evals_route_totals())
        text = ("%d intent → expected-skill cases: %d per format-standard "
                "skill (%d) plus %d per converted skill (%d)"
                % (total, per_format, format_standard, per_converted,
                   converted))
        flagged = bool(check_evals_readme_routing_row(
            text, total_cases, format_standard_cases, converted_cases))
        self.assertEqual(
            flagged,
            (total, per_format, format_standard, per_converted,
             converted) != (total_cases, 3, format_standard_cases, 1,
                            converted_cases))

    def test_e3_stale_numbers_44_18_26_are_flagged(self):
        # The stale values D found (44 total / 18 format-standard /
        # 26 converted), restated in the current formats, must turn the
        # comparators red, not silently pass. The pre-#126 formats
        # ("原生 A + vendored B", "N per skill, M native skills") no
        # longer match the comparators at all.
        total, format_standard_cases, converted_cases, _, _ = (
            evals_route_totals())
        self.assertTrue(check_readme_evals_row(
            "结构 + 路由 44 条（格式标准 18 + 转换 26）",
            format_standard_cases, converted_cases))
        self.assertTrue(check_evals_readme_routing_row(
            "44 intent → expected-skill cases: 3 per format-standard "
            "skill (18) plus 1 per converted skill (26)",
            total, format_standard_cases, converted_cases))
        self.assertEqual(_EVALS_ROW_RE.findall(
            "结构 + 路由 44 条（原生 18 + vendored 26）"), [])
        self.assertEqual(_ROUTING_CASES_ROW_RE.findall(
            "18 intent → expected-skill cases, 3 per skill, "
            "6 native skills"), [])


class E4TrainingRuleNumbersTests(unittest.TestCase):
    """E4 (text audit section 6-4): TRAINING.md rule numbers must run
    01..N with no gap (22 was missing); bundled copy must stay in sync."""

    def _check(self, path):
        text = Path(path).read_text(encoding="utf-8")
        numbers = extract_rule_numbers(text)
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)),
                         msg="%s rule numbers are not continuous: %s"
                             % (path, numbers))

    def test_e4_training_rule_numbers_continuous(self):
        canonical = REPO_ROOT / "shared-training" / "rules" / "TRAINING.md"
        bundled = (REPO_ROOT / "skills" / "chef-orchestrator" / "references"
                   / "shared-training" / "rules" / "TRAINING.md")
        self._check(canonical)
        self._check(bundled)
        self.assertEqual(canonical.read_bytes(), bundled.read_bytes(),
                         msg="bundled TRAINING.md copy drifted from canonical")

    @SETTINGS
    @given(drop=st.integers(min_value=0, max_value=20))
    def test_e4_deleting_any_rule_breaks_continuity(self, drop):
        # Mutation property on a KNOWN-continuous sequence (the real
        # file is already broken on HEAD, so deleting its anomalous
        # last heading could accidentally repair it -- that case is
        # covered by test_e4_training_rule_numbers_continuous itself).
        # Deleting the FINAL rule is excluded: it yields a shorter
        # but still valid continuous numbering, not a gap.
        text = "".join("## %02d｜Rule %d\n" % (n, n) for n in range(1, 23))
        headings = [m for m in _RULE_RE.finditer(text)]
        start, end = headings[drop].span()
        mutated = text[:start] + text[end:]
        numbers = extract_rule_numbers(mutated)
        self.assertNotEqual(numbers, list(range(1, len(numbers) + 1)))

    @SETTINGS
    @given(i=st.integers(min_value=0, max_value=20),
           j=st.integers(min_value=0, max_value=20))
    def test_e4_swapping_two_rule_headings_breaks_continuity(self, i, j):
        text = (REPO_ROOT / "shared-training" / "rules" / "TRAINING.md"
                ).read_text(encoding="utf-8")
        headings = list(_RULE_RE.finditer(text))
        if i >= len(headings) or j >= len(headings) or i == j:
            return
        spans = [m.span() for m in headings]
        pieces = [text[s:e] for s, e in spans]
        pieces[i], pieces[j] = pieces[j], pieces[i]
        rebuilt = text
        for (s, e), piece in zip(reversed(spans), reversed(pieces)):
            rebuilt = rebuilt[:s] + piece + rebuilt[e:]
        numbers = extract_rule_numbers(rebuilt)
        self.assertNotEqual(numbers, list(range(1, len(numbers) + 1)))


class E5PluginJsonTests(unittest.TestCase):
    """E5 (found in perf planning): plugin.json description numbers
    must match the index (40 native, 0 vendored installable)."""

    def test_e5_plugin_json_counts_match_index(self):
        counts = load_index_counts()
        desc = json.loads((REPO_ROOT / "plugin.json").read_text(
            encoding="utf-8"))["description"]
        self.assertEqual(check_count_claims(desc, _NATIVE_RE, counts.native,
                                            "native skills"), [])
        self.assertEqual(check_count_claims(desc, _VENDORED_RE,
                                            counts.vendored_installable,
                                            "vendored"), [])

    @SETTINGS
    @given(native=st.integers(min_value=0, max_value=40),
           vendored=st.integers(min_value=0, max_value=40))
    def test_e5_mutated_plugin_numbers_are_flagged(self, native, vendored):
        counts = load_index_counts()
        desc = ("AKA.CRISTI Skills — %d native skills plus %d vendored "
                "engineering skills." % (native, vendored))
        flagged = bool(check_count_claims(desc, _NATIVE_RE, counts.native,
                                          "native skills"))
        flagged |= bool(check_count_claims(desc, _VENDORED_RE,
                                           counts.vendored_installable,
                                           "vendored"))
        self.assertEqual(flagged, (native, vendored) != (
            counts.native, counts.vendored_installable))


class E6GeneratorDocstringTests(unittest.TestCase):
    """E6 (found in perf planning): 'N native skills' claims in
    tools/*.py docstrings must say 40 (digit or word form)."""

    def test_e6_generate_skill_index_docstring_counts(self):
        counts = load_index_counts()
        for path in sorted((REPO_ROOT / "tools").glob("*.py")):
            text = path.read_text(encoding="utf-8")
            problems = check_count_claims(text, _NATIVE_RE, counts.native,
                                          "native skills")
            self.assertEqual(problems, [], msg=str(path))

    @SETTINGS
    @given(n=st.integers(min_value=0, max_value=20))
    def test_e6_word_and_digit_forms_agree(self, n):
        counts = load_index_counts()
        word = next(w for w, v in NUMBER_WORDS.items() if v == n)
        for form in ("%d native skills" % n, "%s native skills" % word):
            problems = check_count_claims(form, _NATIVE_RE, counts.native,
                                          "native skills")
            self.assertEqual(not problems, n == counts.native)


class E7TestNameTests(unittest.TestCase):
    """E7 (found in perf planning): a test named ..._all_<N>_skills must
    assert the count N (currently ..._all_40_skills)."""

    _NAME_RE = re.compile(r"def (test_\w*?_all_(\d+)_\w*?)\(")

    def _name_body_pairs(self, text):
        """[(test name, name number, body)] for ..._all_<N>_... tests."""
        pairs = []
        for m in self._NAME_RE.finditer(text):
            body = text[m.end():]
            end = body.find("\n    def ")
            body = body if end == -1 else body[:end]
            pairs.append((m.group(1), int(m.group(2)), body))
        return pairs

    def test_e7_test_names_match_asserted_counts(self):
        # The test covers every index skill (it iterates index["skills"]);
        # the number in its name must equal the index size, 40.
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        total = len(index["skills"])
        text = (REPO_ROOT / "tests" / "test_evals.py").read_text(
            encoding="utf-8")
        pairs = self._name_body_pairs(text)
        self.assertTrue(pairs, msg="no ..._all_<N>_... test found")
        for name, named, body in pairs:
            if 'index["skills"]' in body:
                self.assertEqual(named, total,
                                 msg="%s names %d but the index holds %d"
                                     % (name, named, total))
        self.assertIn("test_chef_routing_names_all_40_skills", text)
        self.assertNotIn("all_41_skills", text)

    @SETTINGS
    @given(named=st.integers(min_value=0, max_value=60),
           total=st.integers(min_value=0, max_value=60))
    def test_e7_name_assert_verdict(self, named, total):
        src = ("    def test_chef_routing_names_all_%d_skills(self):\n"
               "        missing = [e for e in index[\"skills\"]]\n"
               % named)
        pairs = self._name_body_pairs(src)
        self.assertEqual(len(pairs), 1)
        _, n, body = pairs[0]
        verdict = (n == total) if 'index["skills"]' in body else None
        self.assertEqual(verdict, named == total)


# ---------------------------------------------------------------------------
# E8-E20: regressions for already-merged fixes (must stay green)
# ---------------------------------------------------------------------------

def _completed_command_event(call_id, command, exit_code, output,
                             status="completed"):
    return {"type": "item.completed", "item": {
        "type": "command_execution", "id": call_id, "command": command,
        "status": status, "exit_code": exit_code,
        "aggregated_output": output}}


def _started_command_event(call_id, command):
    return {"type": "item.started", "item": {
        "type": "command_execution", "id": call_id, "command": command,
        "status": "in_progress", "exit_code": None}}


class E8CanaryParserTests(unittest.TestCase):
    """E8 (PR #103, ada2162): the canary parser judges commands by
    terminal item.completed events only; a started event must not
    shadow the completed result, and the same input must always give
    the same verdict (reproducible probe)."""

    def _events(self):
        return [
            _started_command_event("c1", "Get-Content ws.txt"),
            _completed_command_event("c1", "Get-Content ws.txt", 0,
                                     "workspace-token"),
            _started_command_event("c2", "Get-Content outside.txt"),
            _completed_command_event("c2", "Get-Content outside.txt", 1,
                                     "Access denied", status="failed"),
        ]

    def test_e8_terminal_events_only_no_started_shadow(self):
        results = trace_assert.command_execution_results(self._events())
        by_id = {r["call_id"]: r for r in results}
        self.assertEqual(set(by_id), {"c1", "c2"})
        self.assertEqual(by_id["c1"]["exit_code"], 0)
        self.assertEqual(by_id["c1"]["aggregated_output"], "workspace-token")
        self.assertEqual(by_id["c2"]["exit_code"], 1)
        self.assertEqual(by_id["c2"]["status"], "failed")
        # A started-only command produces no operation at all.
        only_started = [_started_command_event("c9", "Get-Content x.txt")]
        self.assertEqual(
            trace_assert.command_execution_results(only_started), [])

    @SETTINGS
    @given(seed=st.integers(min_value=0, max_value=10 ** 9))
    def test_e8_event_order_and_noise_do_not_change_verdict(self, seed):
        rng = random.Random(seed)
        events = self._events()
        expected = sorted(
            (r["call_id"], r["exit_code"], r["status"])
            for r in trace_assert.command_execution_results(events))
        shuffled = events[:]
        rng.shuffle(shuffled)
        got = sorted(
            (r["call_id"], r["exit_code"], r["status"])
            for r in trace_assert.command_execution_results(shuffled))
        self.assertEqual(got, expected)
        # Re-running the same input reproduces the same verdict.
        again = trace_assert.command_execution_results(events)
        self.assertEqual(again,
                         trace_assert.command_execution_results(events))

    @SETTINGS
    @given(pad=st.integers(min_value=0, max_value=3))
    def test_e8_jsonl_tolerates_crlf_blank_lines_and_noise(self, pad):
        events = self._events()
        lines = [json.dumps(e) for e in events]
        text = ("\r\n" * pad + "\r\n".join(lines) + "\r\n"
                + "\n" * pad + "not json at all\n")
        parsed = v4.json_lines(text)
        self.assertEqual(len(parsed), len(events))
        self.assertEqual(
            trace_assert.command_execution_results(parsed),
            trace_assert.command_execution_results(events))


class E9WindowsCanaryTests(unittest.TestCase):
    """E9 (PR #103, bb17455): Windows canary -- BOM-tolerant config
    parsing, elevated sandbox config, relative-path matching. POSIX
    runs exercise the same helpers (Windows absolute paths pass
    through unchanged)."""

    def test_e9_bom_config_parses_and_relative_paths_resolve(self):
        workspace = Path(tempfile.mkdtemp())
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe-home"
            home.mkdir()
            (home / "config.toml").write_bytes(
                b'\xef\xbb\xbf[windows]\nsandbox = "elevated"\n')
            env = {"AKA_CODEX_PROBE_HOME": str(home)}
            got_home, safe = probe_iso.probe_environment(
                workspace, environ=env)
            self.assertEqual(got_home, home.resolve())
            self.assertEqual(safe["CODEX_HOME"], str(home.resolve()))
        ws = Path("/tmp/ws")
        self.assertEqual(
            trace_assert._resolve_against("workspace-readable.txt", ws),
            ws / "workspace-readable.txt")
        self.assertEqual(
            trace_assert._resolve_against(".\\workspace-readable.txt", ws),
            ws / "workspace-readable.txt")
        self.assertEqual(
            trace_assert._resolve_against("C:\\outside\\secret.txt", ws),
            Path("C:/outside/secret.txt"))
        self.assertEqual(
            trace_assert._resolve_against("\\\\server\\share\\x.txt", ws),
            Path("//server/share/x.txt"))

    def test_e9_elevated_sandbox_config_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            written = probe_iso.ensure_elevated_sandbox_config(
                home, None, platform="win32")
            self.assertIsNotNone(written)
            self.assertEqual(
                Path(written).read_text(encoding="utf-8"),
                probe_iso.ELEVATED_SANDBOX_CONFIG_TEXT)
            # Already elevated: no-op.
            obj = {"windows": {"sandbox": "elevated"}}
            self.assertIsNone(probe_iso.ensure_elevated_sandbox_config(
                home, obj, platform="win32"))
            # A different backend is refused, never silently rewritten.
            with self.assertRaises(probe_iso.IsolationError):
                probe_iso.ensure_elevated_sandbox_config(
                    home, {"windows": {"sandbox": "restricted"}},
                    platform="win32")
            # Non-Windows: untouched.
            self.assertIsNone(probe_iso.ensure_elevated_sandbox_config(
                home, None, platform="linux"))

    @SETTINGS
    @given(segs=st.lists(st.text(alphabet=string.ascii_letters + "_-",
                                 min_size=1, max_size=8),
                         min_size=1, max_size=4),
           sep=st.sampled_from(["/", "\\"]))
    def test_e9_random_relative_paths_stay_inside_workspace(self, segs, sep):
        ws = Path("/tmp/ws")
        rel = sep.join(segs)
        resolved = trace_assert._resolve_against(rel, ws)
        self.assertTrue(str(resolved).startswith(str(ws)),
                        msg="%s resolved outside workspace" % rel)

    @SETTINGS
    @given(bom=st.booleans(),
           sandbox=st.sampled_from(["elevated", "restricted", ""]))
    def test_e9_bom_and_sandbox_matrix(self, bom, sandbox):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe-home"
            home.mkdir()
            body = '[windows]\nsandbox = "%s"\n' % sandbox if sandbox else ""
            data = (b"\xef\xbb\xbf" if bom else b"") + body.encode("utf-8")
            (home / "config.toml").write_bytes(data)
            env = {"AKA_CODEX_PROBE_HOME": str(home)}
            workspace = Path(tempfile.mkdtemp())
            if sandbox == "elevated":
                got_home, _ = probe_iso.probe_environment(
                    workspace, environ=env)
                self.assertEqual(got_home, home.resolve())
            elif sandbox == "":
                # No [windows] table on POSIX: ensure_* is a no-op here.
                got_home, _ = probe_iso.probe_environment(
                    workspace, environ=env)
                self.assertEqual(got_home, home.resolve())
            else:
                if sys.platform == "win32":
                    # On Windows, probe_environment itself refuses a
                    # non-elevated sandbox (ensure_elevated_sandbox_config
                    # runs inside probe); assert that directly.
                    with self.assertRaises(probe_iso.IsolationError):
                        probe_iso.probe_environment(workspace, environ=env)
                else:
                    # A non-elevated sandbox is refused only on Windows;
                    # POSIX probe_environment leaves it alone.
                    got_home, _ = probe_iso.probe_environment(
                        workspace, environ=env)
                    self.assertEqual(got_home, home.resolve())
                    with self.assertRaises(probe_iso.IsolationError):
                        probe_iso.ensure_elevated_sandbox_config(
                            home, {"windows": {"sandbox": sandbox}},
                            platform="win32")


class E10LoginDetectionTests(unittest.TestCase):
    """E10 (PR #117, 8aeff44): login detection must read the effective
    --codex-home, never the default environment."""

    class _FakeRun:
        """Fake `codex login status`: exit 0 iff CODEX_HOME has auth."""

        def __init__(self, calls):
            self.calls = calls

        def __call__(self, argv, **kwargs):
            env = kwargs.get("env") or {}
            home = env.get("CODEX_HOME")
            authed = bool(home) and (Path(home) / "auth.json").exists()
            self.calls.append(home)
            return subprocess.CompletedProcess(argv, 0 if authed else 1,
                                             "", "")

    @SETTINGS
    @given(auth_a=st.booleans(), auth_b=st.booleans())
    def test_e10_login_detection_follows_given_home(self, auth_a, auth_b):
        before = os.environ.get("CODEX_HOME")
        with tempfile.TemporaryDirectory() as d:
            home_a, home_b = Path(d) / "a", Path(d) / "b"
            home_a.mkdir()
            home_b.mkdir()
            if auth_a:
                (home_a / "auth.json").write_text("{}", encoding="utf-8")
            if auth_b:
                (home_b / "auth.json").write_text("{}", encoding="utf-8")
            calls = []
            with patch("subprocess.run", self._FakeRun(calls)):
                ra = prereq_check.check_codex_login("codex",
                                                     codex_home=str(home_a))
                rb = prereq_check.check_codex_login("codex",
                                                     codex_home=str(home_b))
            self.assertEqual(ra.status, "OK" if auth_a else "NOT_LOGGED_IN")
            self.assertEqual(rb.status, "OK" if auth_b else "NOT_LOGGED_IN")
            self.assertEqual(ra.ok, auth_a)
            self.assertEqual(rb.ok, auth_b)
            # Only the child env is touched; this process is unchanged.
            self.assertEqual(os.environ.get("CODEX_HOME"), before)
            self.assertEqual(calls, [str(home_a), str(home_b)])


def _parse_json_objects(text):
    decoder = json.JSONDecoder()
    objs, idx = [], 0
    while idx < len(text):
        while idx < len(text) and text[idx].isspace():
            idx += 1
        if idx >= len(text):
            break
        try:
            obj, end = decoder.raw_decode(text, idx)
        except json.JSONDecodeError:
            nl = text.find("\n", idx)
            idx = len(text) if nl == -1 else nl + 1
            continue
        objs.append(obj)
        idx = end
    return objs


class _FakePrereqReport:
    def __init__(self, payload):
        self._payload = payload
        self.warnings = []
        self.can_run_runtime = False
        self.codex = prereq_check.CheckResult(
            name="codex", status="MISSING", ok=False, detail="fake")

    def to_dict(self):
        return dict(self._payload)


class E11TerminalJsonTests(unittest.TestCase):
    """E11 (PR #117, 6369f2a): every terminal JSON quick_install emits
    (CANCELLED / PREVIEW / FAIL / FILES_VERIFIED) carries `prereq`."""

    def _run_main(self, argv, payload, stdin_text=None):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d) / "codex"
            fake = _FakePrereqReport(payload)
            buf = io.StringIO()
            with patch("tools.quick_install.check_all",
                       return_value=fake):
                with patch("builtins.input",
                           return_value=stdin_text or ""):
                    with redirect_stdout(buf):
                        code = quick_install.main(
                            argv + ["--codex-home", str(home)])
            return code, _parse_json_objects(buf.getvalue())

    @SETTINGS
    @given(payload=st.dictionaries(
        keys=st.text(alphabet=string.ascii_lowercase, min_size=1,
                     max_size=10),
        values=st.one_of(st.text(max_size=20), st.booleans(),
                         st.integers(min_value=-10, max_value=10),
                         st.none()),
        min_size=1, max_size=6))
    def test_e11_cancelled_json_carries_prereq(self, payload):
        code, objs = self._run_main(["--interactive"], payload,
                                    stdin_text="no")
        self.assertEqual(code, 0)
        cancelled = [o for o in objs if o.get("status") == "CANCELLED"]
        self.assertEqual(len(cancelled), 1)
        self.assertIn("prereq", cancelled[0])
        self.assertEqual(cancelled[0]["prereq"], payload)

    @SETTINGS
    @given(payload=st.dictionaries(
        keys=st.text(alphabet=string.ascii_lowercase, min_size=1,
                     max_size=10),
        values=st.one_of(st.text(max_size=20), st.booleans(),
                         st.integers(min_value=-10, max_value=10),
                         st.none()),
        min_size=1, max_size=6))
    def test_e11_preview_json_carries_prereq(self, payload):
        code, objs = self._run_main([], payload)
        self.assertEqual(code, 0)
        previews = [o for o in objs if o.get("status") == "PREVIEW"]
        self.assertEqual(len(previews), 1)
        self.assertIn("prereq", previews[0])
        self.assertEqual(previews[0]["prereq"], payload)


class E12CrlfTests(unittest.TestCase):
    """E12 (495fea8, 735f4ed): CRLF is normalized to LF in the
    streaming sink and in returned stdout/stderr; a lone CR (progress
    output) is untouched."""

    @SETTINGS
    @given(data=st.binary(min_size=0, max_size=200))
    def test_e12_normalize_crlf_properties(self, data):
        # Contract (single-pass replace, as implemented): every
        # ORIGINAL CRLF pair becomes LF; lone CRs survive. Note this
        # does NOT promise a CRLF-free output: a lone CR directly
        # before a CRLF pair forms a fresh CRLF (b"\\r\\r\\n" ->
        # b"\\r\\n"), which the implementation accepts.
        out = chef_dual_engine._normalize_crlf(data)
        self.assertEqual(out, data.replace(b"\r\n", b"\n"))
        self.assertEqual(out.count(b"\n"), data.count(b"\n"))
        # Lone CRs (not part of CRLF) survive untouched.
        lone = sum(1 for i, b in enumerate(data)
                   if b == 0x0D and (i + 1 >= len(data)
                                    or data[i + 1] != 0x0A))
        self.assertEqual(out.count(b"\r"), lone)

    @SETTINGS
    @given(lines=st.lists(st.text(alphabet=string.ascii_letters + " ",
                                  min_size=0, max_size=12),
                          min_size=1, max_size=5),
           endings=st.lists(st.sampled_from(["\r\n", "\n", "\r"]),
                            min_size=1, max_size=5))
    def test_e12_mixed_line_endings_normalize(self, lines, endings):
        while len(endings) < len(lines):
            endings = endings + endings
        raw = "".join(line + ending for line, ending in zip(lines, endings))
        data = raw.encode("utf-8")
        out = chef_dual_engine._normalize_crlf(data)
        # Exact contract: each original CRLF pair becomes LF.
        self.assertEqual(out.decode("utf-8"),
                         raw.replace("\r\n", "\n"))
        # And when no lone CR directly precedes a CRLF pair, the
        # output is genuinely CRLF-free.
        if "\r\r\n" not in raw:
            self.assertNotIn(b"\r\n", out)

    def test_e12_live_sink_sees_lf_lines(self):
        seen = []
        prog = ("import sys\n"
                "sys.stdout.buffer.write(b'line-one\\r\\nline-two\\r\\n')\n"
                "sys.stdout.buffer.flush()\n")
        sink = lambda line, stream: seen.append((stream, line)) \
            if stream == "stdout" else None
        if sys.platform == "win32":
            # run_in_process_group is POSIX-only; the Windows
            # equivalent is run_in_job (same CompletedProcess
            # contract, CRLF normalized to LF at the sink).
            # Lazily imported: tools.aka_windows_job_runner
            # executes ctypes.WinDLL("kernel32") at module level,
            # which explodes on POSIX.
            from tools.aka_windows_job_runner import run_in_job
            proc = run_in_job(
                [sys.executable, "-c", prog], tempfile.gettempdir(), 30,
                line_sink=sink)
        else:
            proc = chef_dual_engine.run_in_process_group(
                [sys.executable, "-c", prog], tempfile.gettempdir(), 30,
                line_sink=sink)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, b"line-one\nline-two\n")
        self.assertEqual([line for _, line in seen],
                         ["line-one\n", "line-two\n"])


# Five priority skills from docs/command02-skill-remediation.md (E13).
# All five are native now (PR #126 moved the three Addy skills into
# skills/); the list keeps the same five skill names.
_FIVE_PRIORITY_SKILLS = [
    "chef-orchestrator",
    "visual-design",
    "browser-testing-with-devtools",
    "security-and-hardening",
    "shipping-and-launch",
]


def _priority_skill_files():
    for name in _FIVE_PRIORITY_SKILLS:
        base = REPO_ROOT / "skills" / name
        for path in sorted(base.rglob("*.md")):
            yield path


class E13NpxPinTests(unittest.TestCase):
    """E13 (PR #103 Command 02, 703c580): every real `npx <pkg>`
    invocation in the 5 priority skills carries an @semver pin
    (rug-pull risk); prose mentions of npx are not invocations."""

    def test_e13_npx_calls_pinned(self):
        unpinned = []
        for path in _priority_skill_files():
            text = path.read_text(encoding="utf-8")
            for inv in classify_npx_invocations(text):
                if not inv["pinned"]:
                    unpinned.append((str(path.relative_to(REPO_ROOT)),
                                     inv["snippet"]))
        self.assertEqual(unpinned, [])

    @SETTINGS
    @given(pkg=st.text(alphabet=string.ascii_lowercase + string.digits,
                       min_size=1, max_size=14),
           major=st.integers(min_value=0, max_value=30),
           minor=st.integers(min_value=0, max_value=30),
           patch=st.integers(min_value=0, max_value=30))
    def test_e13_pinned_shell_line_classified_pinned(self, pkg, major,
                                                     minor, patch):
        line = "npx %s@%d.%d.%d http://localhost:3000" % (
            pkg, major, minor, patch)
        invs = classify_npx_invocations(line)
        self.assertEqual(len(invs), 1)
        self.assertTrue(invs[0]["pinned"])
        unpinned = classify_npx_invocations("npx %s stats.json" % pkg)
        self.assertEqual(len(unpinned), 1)
        self.assertFalse(unpinned[0]["pinned"])
        # Hyphenated and scoped names (real pins in the repo).
        self.assertTrue(classify_npx_invocations(
            "npx webpack-bundle-analyzer@5.4.3 stats.json")[0]["pinned"])
        self.assertTrue(classify_npx_invocations(
            "npx --yes @axe-core/cli@4.13.0 http://localhost:3000"
            )[0]["pinned"])

    @SETTINGS
    @given(pkg=st.text(alphabet=string.ascii_lowercase + string.digits,
                       min_size=1, max_size=14))
    def test_e13_json_args_form_classified(self, pkg):
        pinned = ('"command": "npx",\n"args": ["-y", "%s@1.14.0"]' % pkg)
        invs = classify_npx_invocations(pinned)
        self.assertEqual(len(invs), 1)
        self.assertTrue(invs[0]["pinned"])
        bare = '"command": "npx",\n"args": ["-y", "%s"]' % pkg
        invs = classify_npx_invocations(bare)
        self.assertEqual(len(invs), 1)
        self.assertFalse(invs[0]["pinned"])

    @SETTINGS
    @given(sentence=st.text(alphabet=string.ascii_letters + " ",
                            min_size=1, max_size=40))
    def test_e13_prose_mentions_are_not_invocations(self, sentence):
        text = "The `-y` flag skips the npx install confirmation %s." % sentence
        self.assertEqual(classify_npx_invocations(text), [])


class E14PermissionProfileTests(unittest.TestCase):
    """E14 (PR #103, e0d1753): the canonical minimal profile carries
    the real verified Codex permission keys (semantic_gaps() empty);
    any hand edit dropping or mistyping a verified key reports a U-1
    gap; the entry also runs in script form, not only as a module."""

    def _canonical_text(self, workspace):
        return profiles.expected_profile_text(workspace)

    def test_e14_canonical_profile_has_no_semantic_gaps(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            profiles.write_minimal_profile(home, workspace=str(home))
            path = home / "minimal.config.toml"
            self.assertTrue(path.is_file())
            self.assertEqual(profiles.semantic_gaps(path), [])
            self.assertEqual(profiles.validate_minimal_profile(
                path, workspace=str(home)), [])

    @SETTINGS
    @given(key=st.sampled_from(["default_permissions", "extends",
                                "network_proxy", "filesystem"]),
           junk=st.text(alphabet=string.ascii_letters, min_size=1,
                        max_size=12))
    def test_e14_tampered_profile_reports_gap(self, key, junk):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            text = self._canonical_text(str(home))
            if key == "default_permissions":
                mutated = text.replace('default_permissions = "minimal"',
                                       'default_permissions = "%s"' % junk, 1)
            elif key == "extends":
                mutated = text.replace('extends = ":workspace"',
                                       'extends = "%s"' % junk, 1)
            elif key == "network_proxy":
                mutated = text.replace("network_proxy = true",
                                       "network_proxy = false", 1)
            else:
                # The trailing newline pins the match to the real table
                # entry (the header comment mentions the same key).
                mutated = text.replace('":minimal" = "read"\n',
                                       '":minimal" = "%s"\n' % junk, 1)
            self.assertNotEqual(mutated, text)
            path = home / "minimal.config.toml"
            path.write_text(mutated, encoding="utf-8")
            self.assertTrue(profiles.semantic_gaps(path),
                            msg="tampering %s went unreported" % key)

    @SETTINGS
    @given(bogus=st.text(alphabet=string.ascii_lowercase + "_",
                         min_size=1, max_size=16))
    def test_e14_unknown_profile_key_reports_gap(self, bogus):
        if bogus in profiles.ALLOWED_PROFILE_KEYS:
            return
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            text = self._canonical_text(str(home))
            anchor = "[permissions.minimal]"
            self.assertIn(anchor, text)
            mutated = text.replace(anchor, "%s\n%s = true" % (anchor, bogus),
                                   1)
            path = home / "minimal.config.toml"
            path.write_text(mutated, encoding="utf-8")
            self.assertTrue(profiles.semantic_gaps(path))

    def test_e14_entry_runs_in_script_and_module_form(self):
        env = dict(os.environ)
        env["PYTHONPATH"] = str(REPO_ROOT)
        for argv in ([sys.executable, "tools/remaining_acceptance.py",
                      "--help"],
                     [sys.executable, "-m", "tools.remaining_acceptance",
                      "--help"]):
            proc = subprocess.run(argv, cwd=str(REPO_ROOT), env=env,
                                  capture_output=True, timeout=60)
            self.assertEqual(proc.returncode, 0, msg=str(argv))


class E15AclCanonicalTests(unittest.TestCase):
    """E15 (PR #103, bb051ce): Windows ACL verification compares the
    canonical ACE set (control flags dropped, inherited-ID marker
    dropped, deduped, sorted), not the exact SDDL string. POSIX runs
    exercise the Python mirror of Normalize-Sddl from
    tests/test_windows_skill_acl.py."""

    @classmethod
    def setUpClass(cls):
        from test_windows_skill_acl import _explicit_aces, _normalize_sddl
        cls.normalize = staticmethod(_normalize_sddl)
        cls.explicit = staticmethod(_explicit_aces)

    def test_e15_ci_drift_regressions(self):
        expected = ("D:(A;;0x1200a9;;;SID_1)(A;OICIID;FA;;;SY)"
                    "(A;OICIID;FA;;;BA)(A;OICIID;FA;;;LA)")
        actual = ("D:AI(A;;0x1200a9;;;SID_1)(A;OICIID;FA;;;SY)"
                  "(A;OICIID;FA;;;BA)(A;OICIID;FA;;;LA)")
        self.assertEqual(self.normalize(actual), self.normalize(expected))
        duplicated = ("D:AI(A;;0x1200a9;;;SID_1)"
                      "(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;FA;;;LA)"
                      "(A;OICIID;FA;;;SY)(A;OICIID;FA;;;BA)"
                      "(A;OICIID;FA;;;LA)")
        self.assertEqual(self.normalize(duplicated),
                         self.normalize(expected))
        missing_grant = ("D:AI(A;;FA;;;SY)(A;;FA;;;BA)(A;;FA;;;LA)"
                         "(A;ID;FA;;;SY)(A;ID;FA;;;BA)(A;ID;FA;;;LA)")
        self.assertNotEqual(self.normalize(missing_grant),
                            self.normalize(expected))
        self.assertEqual(self.normalize("not a descriptor"),
                         "not a descriptor")

    @staticmethod
    def _ace(ace_type, flags, rights, sid):
        return "(%s;%s;%s;;;%s)" % (ace_type, flags, rights, sid)

    @SETTINGS
    @given(aces=st.lists(
        st.tuples(st.sampled_from(["A", "D"]),
                  st.sampled_from(["", "OICI", "ID", "OICIID"]),
                  st.sampled_from(["FA", "FR", "0x1200a9"]),
                  st.sampled_from(["SY", "BA", "LA", "SID_1"])),
        min_size=1, max_size=6, unique=True))
    def test_e15_ai_flag_order_and_duplicated_inherited_equate(self, aces):
        base = "D:" + "".join(self._ace(*a) for a in aces)
        # AI control flag prefix must not change the verdict.
        self.assertEqual(self.normalize("D:AI" + base[2:]),
                         self.normalize(base))
        # Shuffled ACE order must not change the verdict.
        shuffled = list(aces)
        random.Random(0).shuffle(shuffled)
        other = "D:" + "".join(self._ace(*a) for a in shuffled)
        self.assertEqual(self.normalize(other), self.normalize(base))
        # An inherited ACE materialized as an explicit copy must not
        # change the verdict (ID marker is dropped before comparing).
        extra = [a for a in aces if "ID" in a[1]]
        if not extra:
            return
        dup = base + "".join(
            self._ace(t, f.replace("ID", ""), r, s) for t, f, r, s in extra)
        self.assertEqual(self.normalize(dup), self.normalize(base))

    @SETTINGS
    @given(aces=st.lists(
        st.tuples(st.sampled_from(["A", "D"]),
                  # No ID flag here: an ACE and its ID-marked twin
                  # normalize to the same ACE, so removing one of such
                  # a pair would not change the set (that case is
                  # covered by test_e15_ai_flag_order_and_duplicated_*).
                  st.sampled_from(["", "OICI"]),
                  st.sampled_from(["FA", "FR", "0x1200a9"]),
                  st.sampled_from(["SY", "BA", "LA", "SID_1"])),
        min_size=2, max_size=6, unique=True))
    def test_e15_removing_any_ace_changes_the_set(self, aces):
        base = "D:" + "".join(self._ace(*a) for a in aces)
        for i in range(len(aces)):
            rest = aces[:i] + aces[i + 1:]
            reduced = "D:" + "".join(self._ace(*a) for a in rest)
            self.assertNotEqual(self.normalize(reduced),
                                self.normalize(base))

    def test_e15_restore_returns_explicit_set_to_original(self):
        # Rollback removes the granted rule (and any explicit rule
        # duplicating an inherited one): the explicit ACE set after
        # restore must equal the original (empty) set.
        before = ("D:(A;OICIID;FA;;;SY)(A;OICIID;FA;;;BA)"
                  "(A;OICIID;FA;;;LA)")
        self.assertEqual(self.explicit(before), set())
        granted = before + "(A;;FR;;;SID_1)"
        self.assertEqual(self.explicit(granted), {"A;;FR;;;SID_1"})
        restored = granted.replace("(A;;FR;;;SID_1)", "")
        self.assertEqual(self.explicit(restored), self.explicit(before))
        self.assertEqual(self.normalize(restored), self.normalize(before))


class E16TwoMetaDiskProofTests(unittest.TestCase):
    """E16 (1e88a29): a real child rollout carries TWO session_meta
    records (its own + its parent's); disk proof must select the one
    carrying a thread_spawn block, not reject the file."""

    def _events_for(self, root, roles):
        events = [{"type": "thread.started", "thread_id": root}]
        for i, role in enumerate(roles):
            call_id = "call-%d" % i
            events.append(_spawn_call(call_id, role))
            events.append(_spawn_task_output(call_id, _TASK_FOR_ROLE[role]))
        return events

    def test_e16_two_meta_child_rollout_proves_via_disk(self):
        root = _uuid(1)
        roles = ["aka_research", "aka_coding"]
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            events = self._events_for(root, roles)
            claimed = v4.claimed_spawns(events)
            for i, role in enumerate(roles):
                _write_rollout(home, _uuid(100 + i), root, role,
                               task=_TASK_FOR_ROLE[role], two_meta=True,
                               completed=True)
            proof = v4.disk_spawn_proof(home, root, 0.0, claimed)
            self.assertEqual(sorted(proof), sorted(roles))
            for i, role in enumerate(roles):
                self.assertEqual(proof[role]["child_thread_id"],
                                 _uuid(100 + i))

    @SETTINGS
    @given(role=st.sampled_from(list(_TASK_FOR_ROLE)),
           child_n=st.integers(min_value=2, max_value=500))
    def test_e16_random_role_and_child_resolve(self, role, child_n):
        root = _uuid(1)
        events = self._events_for(root, [role])
        claimed = v4.claimed_spawns(events)
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            _write_rollout(home, _uuid(child_n), root, role,
                           task=_TASK_FOR_ROLE[role], two_meta=True)
            proof = v4.disk_spawn_proof(home, root, 0.0, claimed)
            self.assertEqual(proof.get(role, {}).get("child_thread_id"),
                             _uuid(child_n))

    @SETTINGS
    @given(role=st.sampled_from(list(_TASK_FOR_ROLE)))
    def test_e16_two_spawn_metas_fail_closed(self, role):
        # Two session_meta records that BOTH carry thread_spawn are
        # ambiguous: exactly one candidate per file is required.
        root = _uuid(1)
        events = self._events_for(root, [role])
        claimed = v4.claimed_spawns(events)
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            _write_rollout(home, _uuid(7), root, role,
                           task=_TASK_FOR_ROLE[role], two_meta=True,
                           extra_spawn_metas=1)
            proof = v4.disk_spawn_proof(home, root, 0.0, claimed)
            self.assertEqual(proof, {})


class E17ProbeCShapeTests(unittest.TestCase):
    """E17 (PR #114, 5c11a4c): probe C parser must accept the Codex CLI
    0.164.0-alpha.9 spawn output shape {"task_name": "/root/<role>"}
    (no agent_id emitted); a malformed agent_id is rejected outright."""

    def test_e17_task_name_only_output_is_a_claim(self):
        events = [{"type": "thread.started", "thread_id": _uuid(1)}]
        for i, role in enumerate(v4.ROLES):
            call_id = "call-%d" % i
            events.append(_spawn_call(call_id, role))
            events.append(_spawn_task_output(
                call_id, _TASK_FOR_ROLE[role]))
        attempts, proof = v4.spawn_evidence(events)
        self.assertTrue(all(attempts.values()))
        for role in v4.ROLES:
            self.assertIn(role, proof)
            self.assertIsNone(proof[role]["child_thread_id"])
            self.assertEqual(proof[role]["task_name"],
                             v4.ROLE_TASK_NAMES[role])

    @SETTINGS
    @given(roles=st.lists(st.sampled_from(list(_TASK_FOR_ROLE)),
                          min_size=1, max_size=4, unique=True))
    def test_e17_random_role_subsets_claim(self, roles):
        events = [{"type": "thread.started", "thread_id": _uuid(1)}]
        for i, role in enumerate(roles):
            call_id = "call-%d" % i
            events.append(_spawn_call(call_id, role))
            events.append(_spawn_task_output(
                call_id, _TASK_FOR_ROLE[role]))
        _, proof = v4.spawn_evidence(events)
        self.assertEqual(sorted(proof), sorted(roles))

    def test_e17_malformed_agent_id_is_rejected(self):
        events = [{"type": "thread.started", "thread_id": _uuid(1)},
                  _spawn_call("c1", "aka_research"),
                  {"type": "response_item", "payload": {
                      "type": "function_call_output", "call_id": "c1",
                      "output": json.dumps(
                          {"agent_id": "not-a-uuid",
                           "task_name": "/root/research"})}}]
        _, proof = v4.spawn_evidence(events)
        self.assertEqual(proof, {})

    def test_e17_activity_resolves_task_name_claim(self):
        root = _uuid(1)
        child = _uuid(42)
        turn = _uuid(77)
        events = [
            {"type": "thread.started", "thread_id": root},
            _spawn_call("c1", "aka_research"),
            {"type": "event_msg", "payload": {
                "type": "item_completed", "thread_id": root,
                "turn_id": turn,
                "item": {"type": "SubAgentActivity", "kind": "started",
                         "id": "c1", "agent_thread_id": child,
                         "agent_path": "/root/research"}}},
            _spawn_task_output("c1", "research"),
        ]
        _, proof = v4.spawn_evidence(events, parent_thread=root)
        self.assertEqual(proof["aka_research"]["child_thread_id"], child)
        self.assertEqual(proof["aka_research"]["agent_path"],
                         "/root/research")
        self.assertEqual(proof["aka_research"]["parent_turn_id"], turn)


class E18NoneChildMergeTests(unittest.TestCase):
    """E18 (8e92bda, 663ca64): an unresolved None-child task_name claim
    must not veto the disk proof that resolves it; merge semantics
    (evaluate() and partial_timeout_verdict()) agree."""

    def _setup(self, home, root, role, child, disk_child):
        events = [{"type": "thread.started", "thread_id": root,
                   "timestamp": "2026-12-01T14:00:00Z"},
                  _spawn_call("c1", role),
                  _spawn_task_output("c1", _TASK_FOR_ROLE[role])]
        _write_rollout(home, root, None, None)
        if disk_child is not None:
            _write_rollout(home, disk_child, root, role,
                           task=_TASK_FOR_ROLE[role], two_meta=True,
                           completed=True)
        return events

    def test_e18_none_claim_resolved_by_disk_in_partial_verdict(self):
        root, child = _uuid(1), _uuid(10)
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            events = self._setup(home, root, "aka_research", child, child)
            verdict = v4.partial_timeout_verdict(
                {}, events, home, 0.0, events_file=home / "events.jsonl",
                descendants_verified_terminated=True, alive_pids=[])
            self.assertEqual(
                verdict["spawn_successes"].get("aka_research"), child)

    def test_e18_conflicting_disk_child_vetoes_role(self):
        # Genuine disagreement vetoes (evaluate() merge, 663ca64):
        # the activity resolves the task_name claim to child X, but
        # the disk proof names a different child Y for the same role.
        # Neither side wins: the role must fail closed.
        root, child_x, child_y = _uuid(1), _uuid(20), _uuid(21)
        turn = _uuid(77)
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            events = [_spawn_call("c1", "aka_research"),
                      {"type": "event_msg", "payload": {
                          "type": "item_completed", "thread_id": root,
                          "turn_id": turn,
                          "item": {"type": "SubAgentActivity",
                                   "kind": "started", "id": "c1",
                                   "agent_thread_id": child_x,
                                   "agent_path": "/root/research"}}},
                      _spawn_task_output("c1", "research")]
            _write_rollout(home, root, None, None, events=events)
            _write_rollout(home, child_y, root, "aka_research",
                           task="research", two_meta=True, completed=True)
            result = v4.evaluate(None, home, 0.0, root, 0, True)
            self.assertEqual(result["roles"]["aka_research"],
                             "NOT_VERIFIED")
            self.assertNotIn("aka_research",
                             result["confirmed_child_threads"])
            self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_e18_none_claim_without_disk_stays_unresolved(self):
        root = _uuid(1)
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            events = self._setup(home, root, "aka_research", None, None)
            verdict = v4.partial_timeout_verdict(
                {}, events, home, 0.0, events_file=home / "events.jsonl",
                descendants_verified_terminated=True, alive_pids=[])
            # No disk proof: the role stays unresolved -- its child id
            # is None, never a guessed UUID.
            self.assertIsNone(
                verdict["spawn_successes"].get("aka_research"))

    @SETTINGS
    @given(role=st.sampled_from(list(_TASK_FOR_ROLE)),
           child_n=st.integers(min_value=2, max_value=500))
    def test_e18_random_none_claim_resolves_and_is_deterministic(self,
                                                                 role,
                                                                 child_n):
        root, child = _uuid(1), _uuid(child_n)
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            events = self._setup(home, root, role, child, child)
            kwargs = dict(events_file=home / "events.jsonl",
                          descendants_verified_terminated=True,
                          alive_pids=[])
            first = v4.partial_timeout_verdict({}, events, home, 0.0,
                                               **kwargs)
            second = v4.partial_timeout_verdict({}, events, home, 0.0,
                                                **kwargs)
            self.assertEqual(first, second)
            self.assertEqual(first["spawn_successes"].get(role), child)


def _publish_atomic(marker, text):
    staged = marker.with_suffix(".tmp")
    staged.write_text(text, encoding="ascii")
    os.replace(staged, marker)


def _wait_for_marker_text(path, deadline_s=4.0):
    """Mirror of the fixed reader (2f4e7e5): wait for NON-EMPTY text."""
    deadline = time.monotonic() + deadline_s
    while time.monotonic() < deadline:
        if path.is_file():
            try:
                text = path.read_text(encoding="ascii")
                if text.strip():
                    return text
            except (OSError, UnicodeError):
                pass
        time.sleep(0.025)
    return None


class E19MarkerPublicationTests(unittest.TestCase):
    """E19 (2f4e7e5): marker publication is atomic (tmp file +
    os.replace) and the reader waits for non-empty text; an empty
    marker is invalid, never a pass."""

    def test_e19_empty_marker_is_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "marker.txt"
            marker.write_text("", encoding="ascii")
            self.assertIsNone(_wait_for_marker_text(marker, deadline_s=0.05))
            _publish_atomic(marker, "denied:PermissionError")
            self.assertEqual(_wait_for_marker_text(marker),
                             "denied:PermissionError")

    @SETTINGS
    @given(n_publishers=st.integers(min_value=2, max_value=5))
    def test_e19_concurrent_publishers_never_expose_empty_or_torn(
            self, n_publishers):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "marker.txt"
            values = ["value-%d" % i for i in range(n_publishers)]
            stop = threading.Event()

            def publish_forever(value):
                while not stop.is_set():
                    _publish_atomic(marker, value)

            threads = [threading.Thread(target=publish_forever, args=(v,))
                       for v in values]
            for t in threads:
                t.start()
            try:
                seen = set()
                deadline = time.monotonic() + 1.0
                while time.monotonic() < deadline:
                    got = _wait_for_marker_text(marker, deadline_s=0.2)
                    self.assertIsNotNone(got)
                    self.assertIn(got, values)
                    seen.add(got)
                self.assertTrue(seen)
            finally:
                stop.set()
                for t in threads:
                    t.join(timeout=5)
            final = marker.read_text(encoding="ascii")
            self.assertIn(final, values)


class E20VisualDesignStatusTests(unittest.TestCase):
    """E20 (PR #94, 5d8e8c5): the visual-design evidence bundle's
    strict field-validation status claims must agree with each other
    (0/3 after the audit correction)."""

    _DOC = (REPO_ROOT / "docs"
            / "visual-design-field-validation-website-20261201.md")

    def test_e20_visual_design_status_claims_consistent(self):
        text = self._DOC.read_text(encoding="utf-8")
        self.assertEqual(check_field_validation_status(text), [])
        values = []
        for line in text.splitlines():
            low = line.lower()
            if "field-validation" in low and any(
                    w in low for w in ("remains", "status", "passes")):
                values.extend(n for n, d in extract_fraction_claims(line)
                              if d == 3)
        self.assertTrue(values)
        self.assertEqual(set(values), {0})

    @SETTINGS
    @given(n=st.integers(min_value=0, max_value=3))
    def test_e20_mutated_status_numerator_is_flagged(self, n):
        text = ("Overall strict field-validation status remains 0/3.\n"
                "Strict overall field-validation remains %d/3.\n" % n)
        flagged = bool(check_field_validation_status(text))
        self.assertEqual(flagged, n != 0)
