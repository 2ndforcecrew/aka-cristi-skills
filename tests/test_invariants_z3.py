"""Z3 proofs for the small decidable invariants (perf-plan.md §5.2-5.3).

Scope is deliberately narrow: only invariants whose statement is a
small integer/boolean constraint are proved here -- I12 (integer-set
continuity), I2/I10/I11 (count equations), I20 (finite boolean
decision table + the Python version gate). SHA256 (I4/I5) is outside
every SMT solver's decidable range and is covered by mutation testing
in tests/test_invariants.py instead; I19's fault space and I22's
phase semantics have no formal definition to prove against (see the
status table in tests/test_invariants.py).

Proof style: each test states the invariant as a z3 formula over
values extracted from the real repo files, then proves it by showing
its NEGATION is unsatisfiable (``solver.check(Not(claim)) == unsat``).
A bare ``sat`` on the positive claim would only show the numbers are
self-consistent, not that they are forced -- the unsat-of-negation
form is what makes these proofs rather than re-assertions. Every
proof also has a mutation arm: the same claim with one value changed
must come back satisfiable-as-a-violation (i.e. the proof has teeth).

Run with either runner::

    python -m unittest discover -s tests
    python -m pytest tests/test_invariants_z3.py -q

Requires z3-solver==5.5.0 (requirements-dev.txt; CI installs it in the
fast-gate and test jobs -- see .github/workflows/tests.yml).
"""

import json
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import z3

REPO_ROOT = Path(__file__).resolve().parents[1]
_TESTS_DIR = Path(__file__).resolve().parent
for _p in (str(REPO_ROOT), str(_TESTS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# Reuse Implementer C's numeric-claim comparator (tests/test_properties.py
# module docstring: the helpers are intentionally generic for reuse).
from test_properties import (  # noqa: E402
    extract_count_claims,
    extract_rule_numbers,
    load_index_counts,
    _INSTALLABLE_RE,
    _NATIVE_RE,
    _VENDORED_RE,
)
from tools import prereq_check  # noqa: E402


def _prove_unsat(formula, msg):
    """Assert *formula* is unsatisfiable (i.e. its negation is proved)."""
    solver = z3.Solver()
    solver.add(formula)
    result = solver.check()
    assert result == z3.unsat, "%s: expected unsat, got %s" % (msg, result)


def _int_set(values):
    """A z3 integer set holding exactly *values*."""
    result = z3.EmptySet(z3.IntSort())
    for value in values:
        result = z3.SetAdd(result, z3.IntVal(value))
    return result


def _range_set(n):
    return _int_set(range(1, n + 1))


# --- README (I10) count-claim extractors (Chinese forms) -----------------
# C's comparator covers the English "<N> native skills" forms; the
# README states the same counts in Chinese, so these live here.
# NOTE: README.md:328 ("路由 53 条（原生 27 + vendored 26）") is
# deliberately NOT extracted here -- it states the same routing
# total the extractors below already cover from the README counts
# table/prose (27 native + 26 vendored), so it is a second statement
# of one claim, not a separate claim. (It used to read 44/18+26 and
# was fixed by f2db28b; see tests/test_invariants.py I14 note.)
_README_TABLE_RE = re.compile(
    r"\*\*(?P<total>\d+)\*\*\s*\|\s*\*\*(?P<installable>\d+)\*\*"
    r"（(?P<native>\d+) 原生 \+ (?P<vendored>\d+) vendored）")
_README_PROSE_RE = re.compile(
    r"(?P<native>\d+) 个原生 skill \+ (?P<vendored>\d+) 个 vendored skill")
_README_INSTALLABLE_RE = re.compile(
    r"(?P<installable>\d+) 个可安装 Skills"
    r"（(?P<native>\d+) 原生 \+ (?P<vendored>\d+) vendored）")


class I12RuleNumbersZ3Tests(unittest.TestCase):
    """I12 (perf-plan.md §5.2): TRAINING rule numbers run 01..N with no
    gap. Counterexample E4 (missing 22) was fixed by commit f2db28b;
    this is the Z3 proof that the fixed numbering is exactly the
    continuous range -- a single deleted rule can no longer hide."""

    def _numbers(self, path):
        text = Path(path).read_text(encoding="utf-8")
        numbers = extract_rule_numbers(text)
        self.assertTrue(numbers, msg="%s has no rule headings" % path)
        return numbers

    def test_i12_rule_numbers_are_exactly_1_to_n(self):
        canonical = REPO_ROOT / "shared-training" / "rules" / "TRAINING.md"
        bundled = (REPO_ROOT / "skills" / "chef-orchestrator" / "references"
                   / "shared-training" / "rules" / "TRAINING.md")
        for path in (canonical, bundled):
            numbers = self._numbers(path)
            n = len(numbers)
            # Ground check: the extracted list is the continuous range.
            self.assertEqual(numbers, list(range(1, n + 1)))
            # Z3 proof: the extracted set EQUALS {1..n}; its negation
            # is unsatisfiable, so no number is missing or extra.
            _prove_unsat(
                z3.Not(_int_set(numbers) == _range_set(n)),
                "%s rule set != {1..%d}" % (path, n))

    def test_i12_any_single_gap_breaks_the_range(self):
        """Theorem (symbolic, not tied to the file): removing any one
        element from {1..N} yields a set that is NOT {1..N}."""
        numbers = self._numbers(REPO_ROOT / "shared-training"
                                / "rules" / "TRAINING.md")
        n = len(numbers)
        full = _range_set(n)
        missing = z3.Int("missing")
        gapped = z3.SetDifference(
            full, z3.SetAdd(z3.EmptySet(z3.IntSort()), missing))
        solver = z3.Solver()
        solver.add(1 <= missing, missing <= n)
        solver.add(gapped == full)
        self.assertEqual(solver.check(), z3.unsat,
                         msg="a gapped {1..%d} set proved equal to full" % n)
        # And the concrete E4 shape (22 missing from 01..23) is caught:
        e4 = _int_set([i for i in range(1, 24) if i != 22])
        _prove_unsat(e4 == _range_set(23),
                     "E4 shape (01..23 minus 22) proved equal to {1..23}")


class I2CountsEquationZ3Tests(unittest.TestCase):
    """I2 (perf-plan.md §5.2): index counts satisfy
    installable == native + vendor - reference_only and
    total == native + vendor."""

    def test_i2_counts_equation_proved(self):
        counts = load_index_counts()
        total = z3.IntVal(counts.total)
        native = z3.IntVal(counts.native)
        vendor = z3.IntVal(counts.vendor)
        installable = z3.IntVal(counts.installable)
        ref = z3.IntVal(counts.reference_only)
        vendored_installable = z3.IntVal(counts.vendored_installable)
        _prove_unsat(
            z3.Not(z3.And(installable == native + vendor - ref,
                          total == native + vendor,
                          vendored_installable == vendor - ref)),
            "index counts violate the count equations")

    def test_i2_mutated_count_breaks_the_equation(self):
        """Teeth: the proof distinguishes the true counts from a
        one-off mutation (installable 34 -> 33)."""
        counts = load_index_counts()
        native = z3.IntVal(counts.native)
        vendor = z3.IntVal(counts.vendor)
        ref = z3.IntVal(counts.reference_only)
        mutated = z3.IntVal(counts.installable - 1)
        # The mutated tuple does NOT satisfy the equation.
        _prove_unsat(z3.And(mutated == native + vendor - ref),
                     "installable-1 still satisfied the equation")


class I10I11CountsZ3Tests(unittest.TestCase):
    """I10/I11 (perf-plan.md §5.2): README and plugin.json count claims
    equal the index. I11's counterexample E5 ("8 native + 25 vendored"
    vs 9 native) was fixed by commit f2db28b; these are the Z3 proofs
    that the fixed claims are forced, not merely present."""

    def test_i10_readme_counts_proved(self):
        counts = load_index_counts()
        text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        table = [(int(m.group("total")), int(m.group("installable")),
                  int(m.group("native")), int(m.group("vendored")))
                 for m in _README_TABLE_RE.finditer(text)]
        prose = [(int(m.group("native")), int(m.group("vendored")))
                 for m in _README_PROSE_RE.finditer(text)]
        installable = [(int(m.group("installable")),
                        int(m.group("native")), int(m.group("vendored")))
                       for m in _README_INSTALLABLE_RE.finditer(text)]
        # Teeth: each form must actually occur, or the proof is vacuous.
        self.assertTrue(table, msg="README table count claim not found")
        self.assertTrue(prose, msg="README prose count claim not found")
        self.assertTrue(installable,
                        msg="README installable count claim not found")
        for total, inst, native, vendor in table:
            _prove_unsat(
                z3.Not(z3.And(z3.IntVal(total) == counts.total,
                              z3.IntVal(inst) == counts.installable,
                              z3.IntVal(native) == counts.native,
                              z3.IntVal(vendor)
                              == counts.vendored_installable)),
                "README table claim %s != index" % ((total, inst, native,
                                                      vendor),))
        for native, vendor in prose:
            _prove_unsat(
                z3.Not(z3.And(z3.IntVal(native) == counts.native,
                              z3.IntVal(vendor)
                              == counts.vendored_installable)),
                "README prose claim (%d, %d) != index" % (native, vendor))
        for inst, native, vendor in installable:
            _prove_unsat(
                z3.Not(z3.And(z3.IntVal(inst) == counts.installable,
                              z3.IntVal(native) == counts.native,
                              z3.IntVal(vendor)
                              == counts.vendored_installable)),
                "README installable claim (%d, %d, %d) != index"
                % (inst, native, vendor))

    def test_i11_plugin_json_counts_proved(self):
        counts = load_index_counts()
        desc = json.loads((REPO_ROOT / "plugin.json").read_text(
            encoding="utf-8"))["description"]
        native_claims = extract_count_claims(desc, _NATIVE_RE)
        vendored_claims = extract_count_claims(desc, _VENDORED_RE)
        self.assertTrue(native_claims, msg="plugin.json native claim missing")
        self.assertTrue(vendored_claims,
                        msg="plugin.json vendored claim missing")
        for claimed in native_claims:
            _prove_unsat(
                z3.Not(z3.IntVal(claimed) == counts.native),
                "plugin.json native claim %d != index %d"
                % (claimed, counts.native))
        for claimed in vendored_claims:
            _prove_unsat(
                z3.Not(z3.IntVal(claimed) == counts.vendored_installable),
                "plugin.json vendored claim %d != index %d"
                % (claimed, counts.vendored_installable))
        # Teeth: the E5 shape (8 native) is refuted by the same proof.
        _prove_unsat(z3.IntVal(8) == counts.native,
                     "E5 shape (8 native) still satisfied the index")


class I20PrereqDecisionTableZ3Tests(unittest.TestCase):
    """I20 (perf-plan.md §5.2): the prereq decision table.

    The table is finite, so Z3 can prove it complete: every boolean
    combination is classified exactly once, and the forbidden
    combinations (can_run without codex, hard_fail with a good Python)
    are unsatisfiable. The mock test below then proves the CODE
    follows the table for every reachable combination."""

    # can_run_runtime = codex OK and login in (OK, UNKNOWN);
    # hard_fail = Python < 3.11. git only adds warnings.
    def _expected(self, python_ok, codex_status, login_status, git_warn):
        can_run = (codex_status == "OK"
                   and login_status in ("OK", "UNKNOWN"))
        return {"hard_fail": not python_ok,
                "can_run_runtime": can_run,
                "warnings": (1 if git_warn else 0)
                            + (1 if login_status == "UNKNOWN" else 0)}

    def test_i20_forbidden_combinations_are_unsatisfiable(self):
        python_ok, codex_ok = z3.Bools("python_ok codex_ok")
        login_ok, login_unknown = z3.Bools("login_ok login_unknown")
        can_run = z3.And(codex_ok, z3.Or(login_ok, login_unknown))
        hard_fail = z3.Not(python_ok)
        # No world runs the runtime without a usable codex.
        _prove_unsat(z3.And(can_run, z3.Not(codex_ok)),
                     "can_run without codex_ok is satisfiable")
        # No world runs the runtime with login neither OK nor UNKNOWN.
        _prove_unsat(z3.And(can_run, z3.Not(login_ok),
                            z3.Not(login_unknown)),
                     "can_run with undecided login is satisfiable")
        # hard_fail and a good Python never coexist, and vice versa.
        _prove_unsat(z3.And(hard_fail, python_ok),
                     "hard_fail with python_ok is satisfiable")
        _prove_unsat(z3.And(z3.Not(hard_fail), z3.Not(python_ok)),
                     "no hard_fail with bad Python is satisfiable")

    def test_i20_decision_table_is_complete(self):
        """All 16 boolean assignments classify exactly once."""
        python_ok, codex_ok = z3.Bools("python_ok codex_ok")
        login_ok, login_unknown = z3.Bools("login_ok login_unknown")
        variables = [python_ok, codex_ok, login_ok, login_unknown]
        solver = z3.Solver()
        seen = set()
        while solver.check() == z3.sat:
            model = solver.model()
            # model_completion=True: unconstrained booleans otherwise
            # evaluate to themselves and the blocking clause below
            # collapses to False (the loop would stop after 1 model).
            row = tuple(bool(z3.is_true(model.eval(
                v, model_completion=True))) for v in variables)
            seen.add(row)
            solver.add(z3.Or([v != model.eval(v, model_completion=True)
                              for v in variables]))
        self.assertEqual(len(seen), 16,
                         msg="decision table has %d rows, not 16" % len(seen))
        # Every row maps to exactly one (hard_fail, can_run) pair.
        pairs = {(not row[0], row[1] and (row[2] or row[3]))
                 for row in seen}
        self.assertEqual(len(pairs), 4)

    def _fake_report(self, python_ok, codex_status, login_status, git_warn):
        python = prereq_check.CheckResult(
            name="python", status="OK" if python_ok else "FAIL",
            ok=python_ok, detail="fake")
        git = prereq_check.CheckResult(
            name="git", status="WARN" if git_warn else "OK",
            ok=True, detail="fake git")
        codex = prereq_check.CheckResult(
            name="codex", status=codex_status, ok=codex_status == "OK",
            detail="fake", path="/fake/codex" if codex_status == "OK"
            else None)
        login = prereq_check.CheckResult(
            name="codex_login", status=login_status,
            ok=login_status == "OK", detail="fake")
        return python, git, codex, login

    def test_i20_check_all_follows_the_table_for_every_reachable_combo(self):
        """check_all() under mocks, for all 20 reachable combinations
        (python x codex-status x login-when-checked x git-warn)."""
        combos = []
        for python_ok in (True, False):
            for codex_status in ("OK", "MISSING", "UNKNOWN"):
                logins = ("OK", "NOT_LOGGED_IN", "UNKNOWN") \
                    if codex_status == "OK" else (
                        ("MISSING",) if codex_status == "MISSING"
                        else ("UNKNOWN",))
                for login_status in logins:
                    for git_warn in (False, True):
                        combos.append((python_ok, codex_status,
                                       login_status, git_warn))
        self.assertEqual(len(combos), 20)
        for python_ok, codex_status, login_status, git_warn in combos:
            with self.subTest(python_ok=python_ok, codex=codex_status,
                              login=login_status, git_warn=git_warn):
                python, git, codex, login = self._fake_report(
                    python_ok, codex_status, login_status, git_warn)
                with patch.object(prereq_check, "check_python",
                                  return_value=python), \
                     patch.object(prereq_check, "check_git",
                                  return_value=git), \
                     patch.object(prereq_check, "check_codex",
                                  return_value=codex), \
                     patch.object(prereq_check, "check_codex_login",
                                  return_value=login):
                    report = prereq_check.check_all()
                expected = self._expected(python_ok, codex_status,
                                          login_status, git_warn)
                self.assertEqual(report.hard_fail, expected["hard_fail"])
                self.assertEqual(report.can_run_runtime,
                                 expected["can_run_runtime"])
                self.assertEqual(len(report.warnings),
                                 expected["warnings"])

    def test_i20_python_version_gate_boundary(self):
        """The (3, 11) gate: Z3 proves the boundary formula, and the
        real check_python() agrees on a full small grid."""
        major, minor = z3.Ints("major minor")
        ok = z3.Or(major > 3, z3.And(major == 3, minor >= 11))
        # (3, 10) cannot pass; (3, 11) cannot fail; (2, 99) cannot
        # pass; (4, 0) cannot fail.
        _prove_unsat(z3.And(major == 3, minor == 10, ok),
                     "(3, 10) passed the gate")
        _prove_unsat(z3.And(major == 3, minor == 11, z3.Not(ok)),
                     "(3, 11) failed the gate")
        _prove_unsat(z3.And(major == 2, minor == 99, ok),
                     "(2, 99) passed the gate")
        _prove_unsat(z3.And(major == 4, minor == 0, z3.Not(ok)),
                     "(4, 0) failed the gate")
        for m in range(2, 5):
            for n in range(0, 16):
                with self.subTest(version=(m, n)):
                    result = prereq_check.check_python(version=(m, n, 0))
                    self.assertEqual(result.ok, (m, n) >= (3, 11))
                    self.assertEqual(result.status,
                                     "OK" if (m, n) >= (3, 11) else "FAIL")


if __name__ == "__main__":
    unittest.main()
