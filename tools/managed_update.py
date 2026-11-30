"""Verified-release configuration update, without executing downloaded code.

The existing installer performs the transaction. Release pins must come from
an independent review decision. This updates managed Codex configuration only,
not the running Python installer or other hosts.
"""
import argparse
import ast
import json
from pathlib import Path
import re
import tempfile

from tools import install_transaction as txn, quick_install, verify_release


def source_version(source):
    path = txn._safe(Path(source) / "aka_skills" / "__init__.py")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    values = [node.value.value for node in tree.body
              if isinstance(node, ast.Assign)
              and any(isinstance(t, ast.Name) and t.id == "__version__" for t in node.targets)
              and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)]
    if len(values) != 1 or not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", values[0]):
        raise txn.TransactionError("Unsupported release version")
    return values[0]


def update(archive, commit, digest, home, skills, *, apply=False, bundle=None, expected_version=None):
    home, skills = txn._safe(home), txn._safe(skills)
    if not apply and txn.pending(home):
        return {"status": "RECOVERY_REQUIRED"}
    provenance = verify_release.verify_archive(archive, commit, digest, bundle=bundle)
    if provenance.get("status") != "PASS":
        raise ValueError("Unverified release")
    with tempfile.TemporaryDirectory(prefix="chef-release-") as tmp:
        source = verify_release.extract_archive(archive, commit, Path(tmp).resolve() / "source", digest)
        version = source_version(source)
        if expected_version is not None and version != expected_version:
            raise ValueError("Verified release version does not match the reviewed version")
        identity = txn.check_release(home, skills, {"version": version,
                                     "source_commit": commit, "sha256": digest})
        if apply and txn.pending(home):
            recovered = txn.recover_pending(home, skills, consent=True)
            if recovered["status"] not in ("RECOVERED_ROLLED_BACK", "NO_PENDING_TRANSACTION"):
                return recovered
        plan = txn.preview(source, home, skills, names=quick_install.SKILLS)
        report = {"status": "PREVIEW", "version": version, "source_commit": commit,
                  "sha256": digest, "provenance": provenance["status"],
                  "activation": "NOT_RUN", "scope": "CODEX_CONFIGURATION_ONLY"}
        if not apply:
            return report
        result = txn.install(plan, consent=True, release=identity)
        report.update(result)
        return report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--expected-commit", required=True)
    p.add_argument("--expected-sha256", required=True)
    p.add_argument("--bundle", type=Path)
    p.add_argument("--codex-home", type=Path, required=True)
    p.add_argument("--skills-root", type=Path, required=True)
    p.add_argument("--apply", action="store_true")
    a = p.parse_args(argv)
    try:
        result = update(a.archive, a.expected_commit, a.expected_sha256,
                        a.codex_home, a.skills_root, apply=a.apply, bundle=a.bundle)
    except (OSError, ValueError, SyntaxError, KeyError):
        result = {"status": "BLOCKED", "activation": "NOT_RUN"}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("PREVIEW", "FILES_VERIFIED") else 1


if __name__ == "__main__":
    raise SystemExit(main())
