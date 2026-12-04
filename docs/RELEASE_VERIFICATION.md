# 可验证候选包（Issue #9）

本页说明 CHEF 候选包的打包、验签与使用方式。工作分支的发布状态和证据见 [发布交接](CODEX-RELEASE-HANDOFF.md)。

## 信任与产物

`tools.release_package` 只打包指定的 40 位 Git commit 中已提交的普通文件，不读取未提交内容、Git 内部文件或用户家目录。固定文件顺序、1980 ZIP 时间戳、Unix 模式与 ZIP_STORED 字节格式，使相同提交与版本的输出可重复。清单记录版本、源提交、SHA-256、Python 要求与目标平台；平台字段表示源码工具的目标范围，不表示真实用户验收通过。

打包时仅忽略上游 `vendor/addy-agent-skills/.opencode/skills` 中目标为 `../skills/` 的已提交符号链接。CHEF 从实际的 `vendor/addy-agent-skills/skills/` 目录读取技能，该目录完整保留。发现其他符号链接或该链接的目标变化时，打包失败。

公开仓库使用 GitHub 提供的免费 OIDC/Sigstore 来源证明。`.github/workflows/release-candidate.yml` 生成源码 ZIP 和清单，`.github/workflows/windows-gui-candidate.yml` 生成 Windows 候选产物。使用对应工作流明确允许的可信分支和已审查的完整提交。源码与 Windows 候选流程均限产出与验证，正式发布另有完整验收门槛。代码审查、安全检查、干净设备和独立验收均应保留各自的证据。 [GitHub 产物证明文档](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations)

在 `fix/chef-resume-diagnostics` 上预先生成候选包时，两项工作流都使用手动运行，并以 `expected_commit` 指定已独立审查的完整提交。提交必须与所选分支的运行提交及实际 checkout 一致。运行结果在验证对应文件的来源证明后提供候选产物。

## 打包与核验

从已经审查的 checkout 运行；不要先执行 ZIP 内的 verifier 来验证该 ZIP 自己。

```sh
python -m tools.release_package --commit <40位已审查提交> --version 0.3.0-rc.1 --out ./candidate
python -m tools.verify_release ./candidate/aka-cristi-skills-0.3.0-rc.1.zip --expected-commit <40位已审查提交> --expected-sha256 <已核实的64位SHA256> --source-ref refs/heads/main --bundle ./candidate/provenance.sigstore.json --extract-to ./verified-source
```

核验需要官方 GitHub CLI **2.102.0+**。`gh attestation verify` 必须同时验证仓库 `2ndforcecrew/aka-cristi-skills`、完整工作流 `.github/workflows/release-candidate.yml`、signer digest、source digest 及精确 source ref。工具检查 `gh` 的退出状态与非空 JSON 验证结果，并再次核对 archive digest；不复制原始签名输出或凭据到报告。包被篡改、旧提交、缺失/错误签名、未知输出格式、旧版/缺失 `gh`、工具超时都会关闭安装路径。

验证工作分支候选时，`--source-ref` 必须使用工作流允许且独立核对过的完整引用名。

SHA-256 与提交 pin 必须来自独立审查决定或已经验证的候选信息。工作流也对清单生成 attestation。省略 `--bundle` 时由官方 `gh` 查询该制品的 attestation。

Python 3.11+。ZIP 文件上限为 34 MiB，解包内容上限为 32 MiB 与 2,000 个条目。解包拒绝路径穿越、符号链接、重复与大小写冲突名称、Windows 保留名或非法路径，并仅创建新目录。先验证完整 ZIP，再解包同一 SHA-256 字节快照；失败不替换原始目录。macOS 和 Linux 解包仅从 ZIP 恢复文件所有者的执行权限，供启动器使用。

## Windows 引导

现有 `install.ps1` 保留。提供经审查的本地 `-SourceDirectory` 明确表示信任本地源码，不称为签名发布。原先从 `main` 下载 ZIP 后直接运行 Python 的默认路径现在 **BLOCKED**，直到有通过验签的候选。

```powershell
# 现有本地源码预览；无文件修改
.\install.ps1 -SourceDirectory .

# 使用经审查的 install.ps1 + 同目录 tools/verify_release.py
# 所有 pin 都应替换成已核实值；不要直接复制占位符运行
.\install.ps1 -ArchivePath C:\Downloads\aka-cristi-skills-0.3.0-rc.1.zip -ExpectedCommit <COMMIT> -ExpectedSha256 <SHA256> -ProvenanceBundle C:\Downloads\provenance.sigstore.json
```

验签通过后才执行解包源码与配置预览；`-Apply` 仍独立授权写入。缺少 Python 时，archive 路径要求先独立安装 Python。经审查的本地 source 路径保留明确授权的 winget Python 安装，不使用 hash bypass。未经校验的 Codex 网络安装脚本执行已经禁用，即使存在 `-InstallDependencies` 也会提示独立安装后重试。

隔离测试可同时指定 `-CodexHome <临时目录> -SkillsRoot <临时目录>`。不指定 `-SkillsRoot` 才使用当前用户 `.agents/skills`；`-CodexHome` 本身从不代表 Skills 目录也被隔离。

## 从已核验的完整包安装

1. 核验 ZIP 后解包。Windows 打开 `Install-CHEF.cmd`。macOS 在 Finder 打开 `Install CHEF.command`。Linux 从解包目录打开 `Install CHEF Linux.desktop`，按桌面环境的安全提示处理。如果系统没有 `/usr/bin/python3`，或桌面环境不支持从该目录运行启动项，可以在终端运行 `./install-chef.sh`。
2. 查看安装提示后选择是否同意。终端中使用 `./install-chef.sh --preview` 或 `Install-CHEF.cmd --preview` 可直接预览。启用安装前请使用 Python 3.11 或更新版本以及系统信任的包管理器。
3. 等待 `FILES_VERIFIED` 并保存安装报告中的 `journal` 路径。登录状态和真实角色激活有各自的验证结果。

发布清单与说明须披露 Windows Authenticode、macOS Developer ID 签名及 Apple 公证的实际状态。这些平台服务可选。安装时保留系统已有的 PowerShell 执行策略、SmartScreen、Gatekeeper 和其他保护。设备策略阻止启动时，该安装路径为 **BLOCKED**，只能采用现有策略允许的安装方式或联系管理员。Linux 缺少 Codex CLI 时，按输出提供的官方途径安装该前置依赖，再重试。安装器只在已经具备相应权限时调用支持的系统包管理器。

## 安全更新和卸载

`python -m tools.update_manager check` 查询正式版本信息。安装器或配置更新需要审查确认的正式版本、完整提交和 SHA-256。初次配置更新链时，使用当前版本及其独立核验的来源证明，并追加 `--apply --seed-baseline`。下列命令预览更新到较新版本。核对结果后，可使用 `--apply --activate`。原安装器的文件和启动检查均通过时，才允许选择新版本。之后启动新版本失败时，安装器会再次验证旧版本再切回。

```sh
python -m tools.update_manager installer --download VERSION --expected-commit COMMIT --expected-sha256 SHA256 --bundle BUNDLE --versions-root INSTALLERS
```

下载仅接受指定仓库的版本 URL 和官方 GitHub 资源主机的一次 HTTPS 跳转。TLS 修复、瞬时重试和跳转共用三次请求预算。ZIP 的摘要和完整来源证明均通过后才进入解包和安装流程。

用安装时的收据预览配置卸载，再按需追加 `--apply`。命令恢复收据中的安装前配置。如果当前受管文件和收据不符，请检查本地修改。如果多次安装改变了配置，请按最新到最早的顺序选择对应收据。收据和恢复日志保存在本地。

```sh
python -m tools.installer_lifecycle uninstall --journal JOURNAL
python -m tools.installer_lifecycle remove-runtime RUNTIME_NAME
```

选择可选 Python 环境后，追加 `--apply` 会删除该环境及其中的包。环境名称位于安装报告的 `runtime_python` 路径内，格式为 `runtime-...`。

## 测试与仍待验证

`tests/test_release.py` 验证真实 Git 快照、重复构建、候选摘要、路径边界和解包权限。`tests/test_release_bootstrap.py` 测试脚本契约和 POSIX 启动器。Windows CI 另做 PowerShell 解析、CMD 启动和隔离预览。外部 `gh` 合约测试使用替身，真实签名结果请查阅发布证据。

仍需验证真实候选的来源证明、各平台现有安全策略下的安装体验和三平台干净设备验收。 [发布交接](CODEX-RELEASE-HANDOFF.md)

## 官方依据（2026-11-15 核对）

- [GitHub CLI attestation verify 手册](https://cli.github.com/manual/gh_attestation_verify)
- [GitHub 官方 actions/attest](https://github.com/actions/attest)
- [GitHub CLI 工作流身份前缀匹配安全公告：2.102.0 修复](https://github.com/cli/cli/security/advisories/GHSA-wjmr-j3rp-mh2g)

本工具要求修复后的 `gh`，避免旧版把其他同前缀工作流误认为指定的签名者。独立 pin 的 source 与 signer digest 同时约束源提交及签名工作流提交。
