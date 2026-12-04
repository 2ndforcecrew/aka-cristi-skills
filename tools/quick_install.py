"""Unified Codex install entry; read-only by default, --apply writes local files.

Installs 34 Skills: 9 native skills from ``skills/`` plus 25 vendored skills
from ``vendor/addy-agent-skills/skills/`` (Addy Osmani agent-skills, MIT,
vendored by PR #66). The vendored ``interview-me`` is reference-only
(native ``interview-me`` wins per docs/dedup-decisions.md) and is never
installed. Hooks (``vendor/.../hooks/*.sh``) are never installed or wired
by this installer. Upstream Node validator scripts are reference-only and
are not a runtime dependency of this installer.
"""
import argparse
import json
import os
import shlex
import sys
from pathlib import Path

from tools import chef_global_rules, codex_subagents, skill_installer
from tools.prereq_check import check_all, check_python, format_guidance

# Native skills shipped in skills/ (alphabetical).
NATIVE_SKILLS = (
    "awwwards-web-design",
    "chef-control-center",
    "chef-orchestrator",
    "dual-engine-routing",
    "feature-journey-map",
    "interview-me",
    "skill-evaluation-gate",
    "verified-change-loop",
    "visual-design",
)
# Vendored skills shipped in vendor/addy-agent-skills/skills/ (alphabetical).
# Must stay in sync with the installable set in docs/skill-index.json
# (see tests/test_quick_install.py::test_skills_match_skill_index).
# Vendored interview-me is intentionally absent: reference-only, the
# native interview-me wins (docs/dedup-decisions.md).
VENDOR_SKILLS = (
    "accessibility-engineering",
    "api-and-interface-design",
    "browser-testing-with-devtools",
    "ci-cd-and-automation",
    "code-review-and-quality",
    "code-simplification",
    "constraint-driven-development",
    "context-engineering",
    "debugging-and-error-recovery",
    "deprecation-and-migration",
    "documentation-and-adrs",
    "doubt-driven-development",
    "frontend-ui-engineering",
    "git-workflow-and-versioning",
    "idea-refine",
    "incremental-implementation",
    "observability-and-instrumentation",
    "performance-optimization",
    "planning-and-task-breakdown",
    "security-and-hardening",
    "shipping-and-launch",
    "source-driven-development",
    "spec-driven-development",
    "test-driven-development",
    "using-agent-skills",
)
SKILLS = NATIVE_SKILLS + VENDOR_SKILLS
VENDOR_DIRNAME = "addy-agent-skills"
ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "AGENTS.global.md"


def skill_source(name):
    """Return the source directory of an installable skill by name.

    Native skills live in ``<ROOT>/skills/<name>``; vendored skills in
    ``<ROOT>/vendor/addy-agent-skills/skills/<name>``. Reads the current
    module-global ROOT at call time so repo.bind_tools_to_root rebinding
    (installed-wheel layout) is honoured. Raises ValueError for names
    that are not installable (including vendored interview-me).
    """
    if name in NATIVE_SKILLS:
        return ROOT / "skills" / name
    if name in VENDOR_SKILLS:
        return ROOT / "vendor" / VENDOR_DIRNAME / "skills" / name
    raise ValueError(f"skill is not installable: {name}")


def execute(*, apply=False, codex_home=None, skills_root=None):
    """安装前预检全部目标；已有冲突则不写任何文件。"""
    # Canonicalize caller-supplied sandbox locations before the installer's
    # symlink guard sees them: on macOS, temp dirs live under /var (a
    # symlink to /private/var), so every macOS temp path would otherwise be
    # refused as a "symlink path". The guard itself is untouched and still
    # refuses a symlinked target when called directly (see
    # tests/test_filesystem_security.py).
    if codex_home is not None:
        codex_home = Path(codex_home).resolve()
    if skills_root is not None:
        skills_root = Path(skills_root).resolve()
    target = "directory" if skills_root is not None else "codex"
    plans = {
        "global_rules": chef_global_rules.plan("install", TEMPLATE, codex_home),
        "agents": [codex_subagents.plan(role, codex_home) for role in codex_subagents.ROLE_NAMES],
        "skills": [
            skill_installer.inspect(skill_source(skill), target, skills_root)
            for skill in SKILLS
        ],
    }
    if plans["global_rules"]["state"] == "conflict_modified":
        raise ValueError("AGENTS.md 受管理区块有冲突，已停止，未修改文件")
    if any(x["action"] not in ("INSTALL", "UPGRADE", "ALREADY_INSTALLED") for x in plans["agents"]):
        raise ValueError("Codex Agent 文件冲突，已停止，未修改文件")
    if any(x["action"] not in ("install", "upgrade", "already_installed") for x in plans["skills"]):
        raise ValueError("Skill 文件冲突，已停止，未修改文件")
    if not apply:
        return {"status": "PREVIEW", "applied": False, "plan": plans}
    # 保留各现有安装器的备份与冲突拒绝逻辑，不运行真实 Agent。
    chef_global_rules.apply("install", TEMPLATE, codex_home, confirmed=True)
    for role in codex_subagents.ROLE_NAMES:
        codex_subagents.install(role, codex_home, apply=True)
    for skill in SKILLS:
        skill_installer.install(skill_source(skill), target, skills_root, apply=True)
    rules = chef_global_rules.apply("verify", TEMPLATE, codex_home)
    agents = [codex_subagents.verify(role, codex_home) for role in codex_subagents.ROLE_NAMES]
    skills = [skill_installer.verify(skill, target, skills_root) for skill in SKILLS]
    passed = (
        rules["state"] == "PASS"
        and all(a["integrity"] == "PASS" for a in agents)
        and all(s["integrity"] == "PASS" for s in skills)
    )
    return {
        "status": "FILES_VERIFIED" if passed else "FAIL",
        "applied": True,
        "rules": rules["state"],
        "roles": {a["role"]: a["integrity"] for a in agents},
        "skills": {s["name"]: s["integrity"] for s in skills},
        "agent_activation": "NOT_RUN",
    }


def run_runtime_verification(*, codex_home=None, skills_root=None, timeout=900,
                             codex_bin="codex"):
    """调 tools.verify_runtime_install.run（探针编排器，implementer A 的文件）。

    入口签名按计划 §3.1：run(*, codex_home, skills_root, codex_bin="codex",
    timeout=900, skill_probe="verified-change-loop")。编排器模块未就绪或
    执行异常时不抛错，返回 NOT_RUN（验证未能运行，不是安装失败）。
    codex_bin 可为可执行名或显式路径；编排器解析时会优先选同目录带
    codex-code-mode-host 的完整包布局 codex（裸拷贝找不到 host，探针
    无法执行 shell 命令）。
    """
    try:
        from tools.verify_runtime_install import run as run_verification
    except ImportError as exc:
        return {"status": "NOT_RUN",
                "reason": f"运行时验证模块未就绪：{exc}",
                "invoked": False}
    try:
        result = run_verification(codex_home=codex_home, skills_root=skills_root,
                                  codex_bin=codex_bin, timeout=timeout)
    except Exception as exc:  # 验证本身异常不摧毁已完成的安装结果
        return {"status": "NOT_RUN",
                "reason": f"运行时验证执行异常：{type(exc).__name__}：{exc}",
                "invoked": False}
    if not isinstance(result, dict) or result.get("status") not in ("PASS", "FAIL", "NOT_RUN"):
        return {"status": "NOT_RUN",
                "reason": "运行时验证返回了无法识别的结果",
                "invoked": False}
    return result


def _shell_word(value):
    """Quote one argv word for a copy-paste shell command."""
    if os.name == "nt":
        return value if " " not in value else f'"{value}"'
    return shlex.quote(value)


def _verify_command(*, codex_home, skills_root, codex_bin, timeout):
    """Rebuild the standalone verify command for the same install.

    Only flags the user actually passed are included; omitted flags fall
    back to the same defaults the install used (CODEX_HOME or ~/.codex,
    ~/.agents/skills, bare codex).
    """
    parts = ["python3", "-m", "tools.verify_runtime_install"]
    if codex_home is not None:
        parts += ["--codex-home", _shell_word(str(codex_home))]
    if skills_root is not None:
        parts += ["--skills-root", _shell_word(str(skills_root))]
    if codex_bin is not None:
        parts += ["--codex-bin", _shell_word(str(codex_bin))]
    parts += ["--timeout", str(timeout)]
    return " ".join(parts)


def _prereq_skip_block(report, *, codex_home, skills_root, codex_bin, timeout):
    """Human-readable prereq-skip guidance, printed before the JSON.

    探针注定 NOT_RUN（Codex 未装/未登录）时根本不调验证：文件已装好并
    通过完整性校验，缺的只是运行时证明。给安装/登录指引 + 单独重跑
    验证的命令，不要重装。
    """
    command = _verify_command(codex_home=codex_home, skills_root=skills_root,
                              codex_bin=codex_bin, timeout=timeout)
    lines = [
        "文件已装好并通过完整性校验，但前置条件不满足，已跳过运行时验证：",
        format_guidance(report),
        "文件保留在原处，不要重装。按上面指引装好 Codex 并登录后，单独跑验证：",
        command,
    ]
    return "\n".join(line for line in lines if line)


def _human_verdict_block(runtime, *, codex_home, skills_root, codex_bin, timeout):
    """Human-readable FAIL/NOT_RUN guidance, printed before the JSON.

    Files are installed and integrity-checked; only the runtime proof is
    missing, so the guidance always says: rerun verification alone,
    do NOT reinstall. The JSON result below stays machine-readable.
    """
    command = _verify_command(codex_home=codex_home, skills_root=skills_root,
                              codex_bin=codex_bin, timeout=timeout)
    status = runtime.get("status")
    if status == "FAIL":
        statuses = runtime.get("probe_statuses") or {}
        probes = runtime.get("probes") or {}
        failed = [name for name, state in statuses.items() if state == "FAIL"]
        details = "; ".join(
            f"{name}: {probes.get(name, {}).get('reason', probes.get(name, {}).get('status', 'FAIL'))}"
            for name in failed) if failed else str(runtime.get("reason", ""))
        lines = [
            "文件已装好并通过完整性校验，但运行时验证失败"
            + (f"：{details}。" if details else "。"),
            "文件保留在原处，不要重装。单独重跑验证：",
            command,
        ]
    else:
        reason = runtime.get("reason", "")
        lines = [
            "文件已装好并通过完整性校验，但运行时验证未能运行"
            + (f"：{reason}。" if reason else "。"),
            "请先确认 Codex 已安装并登录，再单独跑验证命令，不要重装：",
            command,
        ]
    return "\n".join(lines)


def _ensure_utf8_output():
    """Windows 控制台默认非 UTF-8（如 cp1252）时，中文 print 会抛
    UnicodeEncodeError（交互取消提示，PR #114 曾因此红 Windows CI）。
    当前编码能写中文就保持原样（中文 Windows 控制台 cp936 不动，
    显示仍是可读中文）；写不了才切到 UTF-8 并用 replace 容错。
    输出仍是中文，绝不把提示改成英文。切不动的流（StringIO、
    已关闭等）保持原样。
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            encoding = stream.encoding
        except (AttributeError, ValueError):
            continue
        if not encoding:
            continue
        try:
            "安装".encode(encoding, errors="strict")
        except (LookupError, UnicodeEncodeError):
            # 当前编码写不了中文（如 Windows cp1252），切到 UTF-8。
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (AttributeError, ValueError, OSError):
                pass


def main(argv=None):
    _ensure_utf8_output()
    p = argparse.ArgumentParser(description="AKA.CRISTI CHEF 一键本地安装（默认预览）："
        "34 个 Skills（9 原生 + 25 vendored），不装 hooks")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="明确同意安装到当前用户")
    mode.add_argument("--interactive", action="store_true", help="先预览所有变更，再询问是否安装")
    p.add_argument("--codex-home", type=Path, help="可选：独立 Codex 测试目录")
    p.add_argument("--skills-root", type=Path, help="可选：独立 Skills 测试目录")
    p.add_argument("--codex-bin", default=None,
                   help="Codex CLI：可执行名或显式路径（默认 codex）。"
                        "指向完整包布局的 codex（如 npm 安装的 bin/codex，"
                        "同目录含 codex-code-mode-host）时探针才能执行 shell 命令；"
                        "裸拷贝的 codex 找不到 host。")
    p.add_argument("--no-verify-runtime", action="store_true",
                   help="跳过安装后运行时验证；仅用于 CI 或不想消耗模型额度的场景；"
                        "跳过时结果里 runtime_verification.status == 'NOT_RUN'")
    p.add_argument("--skip-prereq-check", action="store_true",
                   help="跳过 Git/Codex/登录前置检测，直接跑运行时验证（探针仍会"
                        "返回 NOT_RUN）；不跳过 Python >= 3.11 的硬性要求")
    p.add_argument("--runtime-timeout", type=int, default=900,
                   help="三支运行时探针的总超时秒数（默认 900；全局规则约 150s、"
                        "skill 发现约 150s、四角色约 600s）")
    p.add_argument("--windows-acl", choices=("preview", "apply", "rollback"),
                   help="repair verified Skills read permissions; separate from installation")
    p.add_argument("--acl-skill", action="append", choices=SKILLS,
                   help="explicit Skill to inspect/repair; repeat for additional Skills")
    p.add_argument("--acl-journal", type=Path, help="new journal for apply, original for rollback")
    args = p.parse_args(argv)
    if not 10 <= args.runtime_timeout <= 900:
        p.error("--runtime-timeout must be 10..900")
    if args.windows_acl:
        if args.interactive or args.codex_home or not args.skills_root:
            p.error("ACL mode requires --skills-root and no interactive or codex-home option")
        if args.windows_acl != "preview" and (not args.apply or not args.acl_skill or not args.acl_journal):
            p.error("ACL apply/rollback requires --apply, explicit --acl-skill and --acl-journal")
        if args.windows_acl == "preview" and (args.apply or args.acl_journal):
            p.error("ACL preview is read-only and does not use a journal")
        from tools import windows_skill_acl
        try:
            result = windows_skill_acl.execute(
                args.skills_root, args.acl_skill or SKILLS,
                mode=args.windows_acl, journal=args.acl_journal)
        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            result = {"status": "ACL_BLOCKED", "reason": type(exc).__name__,
                      "activation": "NOT_RUN", "effective_sandbox_read": "NOT_RUN"}
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 0 if result["status"] in ("PREVIEW", "ACL_VERIFIED", "ACL_ROLLED_BACK") else 1
    if args.acl_skill or args.acl_journal:
        p.error("ACL options require --windows-acl")
    # 前置条件检测：解析参数后、任何 execute() 调用前。--windows-acl 分支
    # 在检测之前直接返回，ACL 模式不跑前置检测。
    # Python < 3.11 是硬失败（安装器自身运行要求，--skip-prereq-check
    # 也不能绕过）；预览模式同样硬失败。
    python_check = check_python()
    if not python_check.ok:
        print(f"前置条件不满足：{python_check.detail}。{python_check.guidance}",
              file=sys.stderr, flush=True)
        print(json.dumps({
            "status": "PREREQ_FAILED",
            "runtime_verification": {"status": "NOT_RUN",
                                     "reason": "Python < 3.11"},
            "runtime_status": "NOT_RUN",
            "prereq": {"python": python_check.to_dict(),
                       "git": None, "codex": None, "login": None,
                       "can_run_runtime": False, "hard_fail": True,
                       "warnings": []},
        }, indent=2, ensure_ascii=True))
        return 2
    prereq = None
    prereq_dict = None
    if not args.skip_prereq_check:
        # 只查一次并保存结果：安装只需数秒，登录状态不会在此期间变化，
        # 验证前不再重查。登录查的是安装实际生效的 home（--codex-home），
        # 不是默认环境，否则隔离安装会误报可运行、探针随即 NOT_RUN。
        prereq = check_all(args.codex_bin or "codex",
                           codex_home=args.codex_home)
        prereq_dict = prereq.to_dict()
        # 警告以纯文本行打印在 JSON 之前（测试的 _parse_json_objects
        # 会跳过纯文本行）。
        for warning in prereq.warnings:
            print(f"提示：{warning}", flush=True)
    try:
        if args.interactive:
            preview = execute(codex_home=args.codex_home, skills_root=args.skills_root)
            print(json.dumps(preview, indent=2, ensure_ascii=True))
            print(
                "安装完成后将自动运行运行时验证（真实调用 Codex 模型，会消耗少量额度，"
                "约需 2–15 分钟）。输入 INSTALL 表示同意安装并验证；其他输入取消。",
                flush=True,
            )
            try:
                consent = input("Confirm installation [type INSTALL]: ").strip()
            except (EOFError, KeyboardInterrupt):
                consent = ""
            if consent != "INSTALL":
                cancelled = {
                    "status": "CANCELLED", "applied": False,
                    "prereq": prereq_dict,
                    "runtime_verification": {"status": "NOT_RUN", "reason": "交互取消，未安装"},
                    "runtime_status": "NOT_RUN",
                }
                print(json.dumps(cancelled, indent=2, ensure_ascii=True))
                return 0
            result = execute(apply=True, codex_home=args.codex_home, skills_root=args.skills_root)
        else:
            result = execute(apply=args.apply, codex_home=args.codex_home,
                             skills_root=args.skills_root)
        if result["status"] in ("PREVIEW", "CANCELLED"):
            # 预览模式：没装东西，验证无意义。
            result["runtime_verification"] = {"status": "NOT_RUN", "reason": "预览模式，未安装"}
            result["runtime_status"] = "NOT_RUN"
            result["prereq"] = prereq_dict
            print(json.dumps(result, indent=2, ensure_ascii=True))
            return 0
        if result["status"] == "FAIL":
            # 安装失败：验证根本没跑。
            result["runtime_verification"] = {"status": "NOT_RUN", "reason": "安装失败，运行时验证未运行"}
            result["runtime_status"] = "NOT_RUN"
            result["prereq"] = prereq_dict
            print(json.dumps(result, indent=2, ensure_ascii=True))
            return 1
        # FILES_VERIFIED：默认自动跑验证（execute() 本身不调验证）。
        if args.no_verify_runtime:
            result["runtime_verification"] = {
                "status": "NOT_RUN",
                "reason": "用户显式跳过运行时验证（--no-verify-runtime），未调用模型",
            }
            result["runtime_status"] = "NOT_RUN"
            result["prereq"] = prereq_dict
            print(json.dumps(result, indent=2, ensure_ascii=True))
            return 0
        # 前置检测判定探针注定 NOT_RUN（Codex 未装/未登录）时不调用验证，
        # 不白白消耗模型调用与时间。--skip-prereq-check 时直接调验证。
        if prereq is not None and not prereq.can_run_runtime:
            if prereq.codex.status == "MISSING":
                cause = "未找到 Codex CLI"
            elif prereq.codex.status == "UNKNOWN":
                cause = "Codex 状态不明"
            else:
                cause = "Codex 未登录"
            result["runtime_verification"] = {
                "status": "NOT_RUN",
                "invoked": False,
                "reason": f"前置检测：{cause}，已跳过运行时验证",
                "prereq_skipped": True,
            }
            result["runtime_status"] = "NOT_RUN"
            result["prereq"] = prereq_dict
            print(_prereq_skip_block(prereq, codex_home=args.codex_home,
                                     skills_root=args.skills_root,
                                     codex_bin=args.codex_bin,
                                     timeout=args.runtime_timeout), flush=True)
            print(json.dumps(result, indent=2, ensure_ascii=True))
            # 沿用现有 NOT_RUN=2 的契约，不误报为 PASS。
            return 2
        # --codex-bin 未显式给出时不透传该参数：run_runtime_verification
        # 的默认值就是 "codex"，保持默认调用形态不变（现有测试按此断言）。
        verify_kwargs = {"codex_home": args.codex_home,
                         "skills_root": args.skills_root,
                         "timeout": args.runtime_timeout}
        if args.codex_bin is not None:
            verify_kwargs["codex_bin"] = args.codex_bin
        runtime = run_runtime_verification(**verify_kwargs)
        result["runtime_verification"] = runtime
        result["runtime_status"] = runtime["status"]
        result["prereq"] = prereq_dict
        if runtime["status"] in ("FAIL", "NOT_RUN"):
            # Human-readable guidance first (the test harness skips plain
            # text lines when parsing the JSON below); the JSON stays the
            # machine-readable result.
            print(_human_verdict_block(runtime, codex_home=args.codex_home,
                                       skills_root=args.skills_root,
                                       codex_bin=args.codex_bin,
                                       timeout=args.runtime_timeout), flush=True)
        print(json.dumps(result, indent=2, ensure_ascii=True))
        if runtime["status"] == "PASS":
            return 0
        if runtime["status"] == "FAIL":
            # 验证 FAIL 不改写 status：文件已装好并通过完整性校验。
            return 1
        return 2
    except (OSError, ValueError, UnicodeError, KeyError) as exc:
        print(json.dumps({"status": "FAIL", "error_type": type(exc).__name__,
                          "message": "安装中止，请检查配置与文件冲突；不会强制覆盖。",
                          "runtime_verification": {"status": "NOT_RUN",
                                                   "reason": "安装失败，运行时验证未运行"},
                          "runtime_status": "NOT_RUN",
                          "prereq": prereq_dict},
                         ensure_ascii=True))
        return 1


if __name__ == "__main__":
    sys.exit(main())
