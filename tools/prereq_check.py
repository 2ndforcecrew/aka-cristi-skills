"""前置条件检测：quick_install 安装前只读检查 Python/Git/Codex/登录状态。

纯 stdlib、只读、不联网、不调用模型、不读任何凭证文件。检测结果只决定
安装器是否跳过「运行时验证」（探针注定 NOT_RUN 时不白白消耗模型调用
与时间）；Python < 3.11 是硬失败（安装器自身运行要求），其余一律只警告
或跳过验证，绝不阻止文件安装。

与 tools/verify_runtime_install.py 的关系：resolve_codex_bin() 与登录判
定规则与该模块的探针 B 一致（同命令、同 15s 超时、只看退出码），但本地
重实现、不 import 探针模块——verify_runtime_install 反向 import
quick_install.SKILLS，import 它会循环依赖。
"""
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field

MIN_PYTHON = (3, 11)
GIT_VERSION_TIMEOUT = 5
CODEX_VERSION_TIMEOUT = 5
CODEX_LOGIN_TIMEOUT = 15


@dataclass
class CheckResult:
    """单项检测结果。status: OK | MISSING | NOT_LOGGED_IN | UNKNOWN | WARN | FAIL。"""
    name: str
    status: str
    ok: bool
    detail: str
    path: str | None = None
    version: str | None = None
    guidance: str = ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "status": self.status,
            "ok": self.ok,
            "detail": self.detail,
            "path": self.path,
            "version": self.version,
            "guidance": self.guidance,
        }


@dataclass
class PrereqReport:
    """一次 check_all() 的完整结果。"""
    python: CheckResult
    git: CheckResult
    codex: CheckResult
    login: CheckResult
    can_run_runtime: bool = False
    hard_fail: bool = False
    warnings: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "python": self.python.to_dict(),
            "git": self.git.to_dict(),
            "codex": self.codex.to_dict(),
            "login": self.login.to_dict(),
            "can_run_runtime": self.can_run_runtime,
            "hard_fail": self.hard_fail,
            "warnings": list(self.warnings),
        }


def check_python(min_version=MIN_PYTHON, version=None):
    """检查当前 Python 版本。version 仅供测试注入；默认用 sys.version_info。"""
    current = version if version is not None else tuple(sys.version_info[:3])
    required = ".".join(str(v) for v in min_version)
    found = ".".join(str(v) for v in current)
    if current[:2] >= min_version:
        return CheckResult(
            name="python", status="OK", ok=True,
            detail=f"Python {found}（要求 >= {required}）",
            version=found)
    return CheckResult(
        name="python", status="FAIL", ok=False,
        detail=f"Python {found} 低于最低要求 {required}",
        version=found,
        guidance=platform_guidance(sys.platform, "python"))


def check_git(timeout=GIT_VERSION_TIMEOUT):
    """Git 只用于 clone（安装时已过），缺失仅警告、不阻止安装。"""
    git = shutil.which("git")
    if git is None:
        return CheckResult(
            name="git", status="WARN", ok=True,
            detail="未在 PATH 找到 git（安装本身不需要 Git，仅作提示）",
            guidance=platform_guidance(sys.platform, "git"))
    try:
        proc = subprocess.run([git, "--version"], capture_output=True, text=True,
                              timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return CheckResult(
            name="git", status="WARN", ok=True,
            detail="git --version 执行失败（安装本身不需要 Git，仅作提示）",
            path=git,
            guidance=platform_guidance(sys.platform, "git"))
    version = (proc.stdout or "").strip()
    return CheckResult(
        name="git", status="OK", ok=True,
        detail=version or "git 可用",
        path=git, version=version or None)


def _has_packaged_host(exe):
    """True when a codex-code-mode-host sits next to the codex binary."""
    return (exe.parent / "codex-code-mode-host").is_file()


def resolve_codex_bin(codex_bin="codex"):
    """解析要用的 codex 可执行文件。

    与 tools/verify_runtime_install.resolve_codex_bin() 同规则、本地重实现
    （避免循环 import）：显式路径原样返回；裸名扫 PATH，优先选同目录含
    codex-code-mode-host 的候选；找不到返回 None。
    """
    import os
    from pathlib import Path

    if os.sep in codex_bin or (os.altsep and os.altsep in codex_bin):
        return codex_bin
    candidates = []
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        if not directory:
            continue
        candidate = Path(directory) / codex_bin
        if candidate.is_file() and os.access(candidate, os.X_OK):
            candidates.append(candidate)
    if not candidates:
        return None
    for candidate in candidates:
        if _has_packaged_host(candidate):
            return str(candidate)
    return str(candidates[0])


def check_codex(codex_bin="codex", timeout=CODEX_VERSION_TIMEOUT):
    """检查 Codex CLI 是否可用。找不到为 MISSING。"""
    resolved = resolve_codex_bin(codex_bin)
    if resolved is None:
        return CheckResult(
            name="codex", status="MISSING", ok=False,
            detail="未在 PATH 找到 codex（也未给出显式路径）",
            guidance=platform_guidance(sys.platform, "codex"))
    try:
        proc = subprocess.run([resolved, "--version"], capture_output=True,
                              text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return CheckResult(
            name="codex", status="UNKNOWN", ok=False,
            detail=f"codex --version 执行失败：{resolved}",
            path=resolved,
            guidance=platform_guidance(sys.platform, "codex"))
    version = (proc.stdout or "").strip()
    return CheckResult(
        name="codex", status="OK", ok=True,
        detail=version or "codex 可用",
        path=resolved, version=version or None)


def check_codex_login(codex_bin, timeout=CODEX_LOGIN_TIMEOUT, codex_home=None):
    """检查 Codex 登录状态。

    与探针 B 同命令、同 15s 超时：[exe, "login", "status"]，stdin=DEVNULL，
    只看退出码、不解析 stdout。0=OK，非 0=NOT_LOGGED_IN，OSError/超时=UNKNOWN。
    不读 ~/.codex/auth.json 或任何凭证。

    codex_home 给出时（即安装实际生效的 home，如 --codex-home 隔离目录），
    以 CODEX_HOME=<codex_home> 的环境跑子进程——只改子进程环境，不改本进
    程环境变量。默认 None 即查默认环境。探针同样在隔离 home 下判定登录，
    不传 codex_home 会误报已登录（默认环境已登录、隔离目录无 auth）。
    """
    kwargs = dict(stdin=subprocess.DEVNULL, capture_output=True,
                  text=True, timeout=timeout)
    if codex_home is not None:
        kwargs["env"] = {**os.environ, "CODEX_HOME": str(codex_home)}
    try:
        proc = subprocess.run([codex_bin, "login", "status"], **kwargs)
    except (OSError, subprocess.TimeoutExpired):
        return CheckResult(
            name="codex_login", status="UNKNOWN", ok=False,
            detail="codex login status 执行失败或超时，无法判定登录状态",
            path=codex_bin,
            guidance=platform_guidance(sys.platform, "login"))
    if proc.returncode == 0:
        return CheckResult(
            name="codex_login", status="OK", ok=True,
            detail="Codex 已登录（codex login status 退出码 0）",
            path=codex_bin)
    return CheckResult(
        name="codex_login", status="NOT_LOGGED_IN", ok=False,
        detail="Codex 未登录（codex login status 退出码非 0）",
        path=codex_bin,
        guidance=platform_guidance(sys.platform, "login"))


def check_all(codex_bin="codex", codex_home=None):
    """一次跑完四项检测。

    codex_home 透传给登录检测：查的是安装实际生效的 home 下的登录状态，
    不是默认环境的（见 check_codex_login）。None 即默认环境。

    can_run_runtime = codex OK 且 login OK；登录状态 UNKNOWN 时
    can_run_runtime=True，让探针自己判定，不误跳过。hard_fail 仅当
    Python < 3.11（安装器自身运行要求）。
    """
    python = check_python()
    git = check_git()
    codex = check_codex(codex_bin)
    if codex.status == "OK":
        login = check_codex_login(codex.path, codex_home=codex_home)
    elif codex.status == "UNKNOWN":
        login = CheckResult(
            name="codex_login", status="UNKNOWN", ok=False,
            detail="Codex 可执行文件状态不明，未检查登录",
            path=codex.path,
            guidance=platform_guidance(sys.platform, "login"))
    else:  # MISSING：登录无从查起
        login = CheckResult(
            name="codex_login", status="MISSING", ok=False,
            detail="Codex 未安装，无法检查登录状态",
            guidance=platform_guidance(sys.platform, "login"))
    warnings = []
    if git.status == "WARN":
        warnings.append(git.detail)
    if login.status == "UNKNOWN":
        warnings.append(login.detail)
    can_run = codex.status == "OK" and login.status in ("OK", "UNKNOWN")
    return PrereqReport(
        python=python, git=git, codex=codex, login=login,
        can_run_runtime=can_run,
        hard_fail=not python.ok,
        warnings=warnings,
    )


def platform_guidance(platform=sys.platform, topic=None):
    """按平台返回安装/登录指引文案（只用公开标准命令，不执行任何命令）。

    topic: "python" | "git" | "codex" | "login" | None（None 返回全部）。
    winget install OpenAI.Codex 在公开资料中说法冲突（有来源称其装的
    是桌面端而非 CLI），不作为主推命令；如需提及须标注“未核实”。
    """
    login = (
        "登录 Codex：运行 codex login（浏览器 OAuth）；无浏览器/远程环境用 "
        "codex login --device-auth；自查：codex login status（退出码 0 即已登录）。"
    )
    if platform == "darwin":
        guides = {
            "python": ("安装 Python >= 3.11：brew install python@3.11（或 python.org "
                       "安装包）；自查：python3 --version。"),
            "git": "安装 Git：xcode-select --install，或 brew install git。",
            "codex": ("安装 Codex CLI（官方首选）：curl -fsSL "
                      "https://chatgpt.com/codex/install.sh | sh；备选："
                      "brew install --cask codex，或 npm install -g @openai/codex"
                      "（需 Node.js）。"),
            "login": login,
        }
    elif platform == "win32":
        guides = {
            "python": ("安装 Python >= 3.11（PowerShell）："
                       "winget install Python.Python.3.11（或 python.org 安装包）；"
                       "自查：python3 --version。"),
            "git": "安装 Git（PowerShell）：winget install Git.Git。",
            "codex": ("安装 Codex CLI（官方首选，PowerShell）：powershell "
                      "-ExecutionPolicy ByPass -c \"irm "
                      "https://chatgpt.com/codex/install.ps1 | iex\"；备选："
                      "npm install -g @openai/codex（需 Node.js）。"),
            "login": login,
        }
    else:  # linux 及其他：Debian/Ubuntu 为例，包名随发行版调整
        guides = {
            "python": ("安装 Python >= 3.11（Debian/Ubuntu）：sudo apt update && "
                       "sudo apt install -y python3.11；自查：python3 --version。"
                       "包名随发行版而异，请按发行版调整。"),
            "git": ("安装 Git（Debian/Ubuntu）：sudo apt install -y git。"
                    "包名随发行版而异，请按发行版调整。"),
            "codex": ("安装 Codex CLI：curl -fsSL "
                      "https://chatgpt.com/codex/install.sh | sh；备选："
                      "npm install -g @openai/codex（需 Node.js）。"),
            "login": login,
        }
    if topic is None:
        return "\n".join(guides[key] for key in ("python", "git", "codex", "login"))
    return guides.get(topic, "")


def format_guidance(report):
    """把一份 PrereqReport 渲染成人类可读文案（只返回字符串，不打印）。"""
    lines = []
    if report.hard_fail:
        lines.append("前置条件不满足："
                     f"{report.python.detail}。{report.python.guidance}")
    if report.codex.status == "MISSING":
        lines.append(f"未找到 Codex CLI：{report.codex.detail}。"
                     f"{report.codex.guidance}")
    elif report.codex.status == "UNKNOWN":
        lines.append(f"Codex 状态不明：{report.codex.detail}。"
                     f"{report.codex.guidance}")
    if report.login.status == "NOT_LOGGED_IN":
        lines.append(f"Codex 未登录：{report.login.detail}。"
                     f"{report.login.guidance}")
    elif report.login.status == "UNKNOWN":
        lines.append(f"登录状态不明：{report.login.detail}。"
                     f"{report.login.guidance}")
    if report.git.status == "WARN":
        lines.append(f"提示：{report.git.detail}。{report.git.guidance}")
    return "\n".join(lines)
