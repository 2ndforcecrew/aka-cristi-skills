"""Static audit: every non-interactive subprocess spawn in tools/ must
pass an explicit stdin= argument.

Background: `codex exec` reads stdin for additional input. A child that
inherits an open pipe stalls before emitting any event — the root cause
of the attempt 1 / attempt 2 / L4 stalls (2026-12-01), where the
identical full four-role prompt completed in 53 s with stdin=/dev/null
(layer-L4-stdin-20261201.json) and stalled to its 600 s timeout with
inherited stdin.

Invariant enforced here:
- Every subprocess.Popen / run / call / check_output / check_call in
  tools/*.py passes stdin= (usually subprocess.DEVNULL).
- The single exception is tools/update.py::run, which launches the
  interactive setup wizard (`python -m tools.full_setup --interactive`)
  that reads the user's answers from the terminal; closing its stdin
  would break the login/authorization flow it drives. That call site
  is allowlisted by (file, enclosing function) and must stay the only
  one.
"""

import ast
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TOOLS = REPO / "tools"

SPAWN_ATTRS = {"Popen", "run", "call", "check_output", "check_call"}

# (file, enclosing function) allowed to spawn without an explicit stdin=.
ALLOWLIST = {("update.py", "run")}


def _spawn_calls(path):
    """Yield (enclosing_function, node) for subprocess spawn calls."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    stack = []

    def visit(node):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            stack.append(node.name)
            for child in ast.iter_child_nodes(node):
                visit(child)
            stack.pop()
            return
        if isinstance(node, ast.Call):
            func = node.func
            if (isinstance(func, ast.Attribute)
                    and isinstance(func.value, ast.Name)
                    and func.value.id == "subprocess"
                    and func.attr in SPAWN_ATTRS):
                yield stack[-1] if stack else "<module>", node
        for child in ast.iter_child_nodes(node):
            visit(child)

    yield from visit(tree)


class TestSubprocessStdinAudit(unittest.TestCase):
    def test_every_spawn_passes_explicit_stdin(self):
        offenders = []
        for path in sorted(TOOLS.glob("*.py")):
            for func_name, node in _spawn_calls(path):
                has_stdin = any(
                    kw.arg == "stdin" for kw in node.keywords)
                if has_stdin:
                    continue
                if (path.name, func_name) in ALLOWLIST:
                    continue
                offenders.append(
                    f"{path.name}:{node.lineno} in {func_name}()")
        self.assertEqual(
            offenders, [],
            "subprocess spawn without explicit stdin= (add stdin="
            "subprocess.DEVNULL, or allowlist a genuinely interactive "
            "call site): " + "; ".join(offenders))

    def test_allowlist_is_exactly_the_interactive_wizard(self):
        self.assertEqual(ALLOWLIST, {("update.py", "run")})


if __name__ == "__main__":
    unittest.main()
