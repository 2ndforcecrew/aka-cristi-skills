# Host capability matrix — 2026-12-01

**Overall status: BLOCKED for real cross-host invocation acceptance.** This matrix distinguishes repository adapter code, files installed on a user machine, host discovery/loading, real invocation, completed output, and native subagent support. A file on disk or a passing CI test is not proof that a host loaded or used a Skill.

This matrix is synchronized with [HOST_RUNTIME_V04.md](HOST_RUNTIME_V04.md), [FOUR_AGENT_RUNTIME_ACCEPTANCE.md](FOUR_AGENT_RUNTIME_ACCEPTANCE.md), and [AGENT_ACTIVATION_VERIFICATION.md](AGENT_ACTIVATION_VERIFICATION.md).

## Current host evidence

| Host | Adapter / integration status | User-host files | Loaded | Invoked | Completed | Native subagents | Current result / boundary |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Codex** | Native custom-agent TOML definitions and real four-role verifier exist in the repository | NOT_VERIFIED on the current user machine | NOT_RUN | Prior cloud attempt FAILED before a root thread ID; no current user-host invocation | NOT_RUN | NOT_VERIFIED for the current host | **BLOCKED** — requires an authenticated local Codex session, current CLI/OS capture and a fresh attributable parent/child rollout report |
| **WorkBuddy / CodeBuddy CLI** | Experimental headless CLI adapter; this is CodeBuddy CLI, not proof of WorkBuddy desktop-native orchestration | NOT_VERIFIED | NOT_RUN | NOT_RUN | NOT_RUN | NOT_VERIFIED | **BLOCKED** — requires a real authorized CLI session; do not generalize CLI support to the WorkBuddy desktop app |
| **Claude Code** | Experimental headless CLI runner plus a project-scoped `.claude/skills/` file adapter | NOT_VERIFIED | NOT_RUN | NOT_RUN | NOT_RUN | NOT_VERIFIED | **NOT_RUN** — requires a real Claude Code project session and attributable Skill discovery/read/invocation evidence |
| **Gemini CLI** | Experimental headless CLI adapter | NOT_VERIFIED | NOT_RUN | NOT_RUN | NOT_RUN | NOT_VERIFIED | **NOT_RUN** — requires a real Gemini CLI session and attributable session/result evidence |
| **OpenCode** | Experimental headless CLI adapter | NOT_VERIFIED | NOT_RUN | NOT_RUN | NOT_RUN | NOT_VERIFIED | **NOT_RUN** — requires a real OpenCode session and attributable session/result evidence |
| **Hermes Agent** | Experimental CLI adapter behind an explicit host-permission gate | NOT_VERIFIED | NOT_RUN | NOT_RUN | NOT_RUN | NOT_VERIFIED | **BLOCKED** — no live test; elevated tool permissions must not be enabled in a private/production workspace as a shortcut |
| **ChatGPT** | No local Agent Skills host adapter; copying files does not install a ChatGPT app | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | **UNSUPPORTED** as a local Skill host unless a real supported integration is implemented |

### Evidence interpretation

- `FILES_VERIFIED`: the expected files and hashes were checked on the named host and installation scope.
- `LOADED`: the host itself provides attributable evidence that it discovered/loaded the Skill or role.
- `INVOKED`: a real host event/turn shows the selected Skill or role was invoked.
- `COMPLETED`: the same attributable host session returned a successful, nonempty result.
- `NATIVE_SUBAGENT_PASS`: distinct native child-agent/session evidence is linked to the correct parent and role. Independent sequential CLI sessions do **not** satisfy this.
- `PASS` is never inferred from file presence, role names in prose, synthetic JSON fixtures, unit tests, CI, or an adapter's own status message.

The repository records one earlier Codex cloud attempt with `codex-cli 0.167.0-alpha.4`: the CLI exited 1 without an observed root thread ID or completed turn. All four roles remained NOT_VERIFIED. This is a failed/inconclusive historical attempt, not a live PASS for a current user machine. See [FOUR_AGENT_EVIDENCE_V03.md](FOUR_AGENT_EVIDENCE_V03.md).

## Adapter lifecycle contract

`tools.host_adapters.HostAdapter(host, project=None)` exposes:

1. `inspect()` — checks CLI availability and, if found, runs only `--version` with a five-second timeout. It does not inspect login or spend inference quota.
2. `preview(source)` — read-only installation plan. Claude requires an explicit existing project.
3. `install(source, apply=False)` — preview by default; `--apply` writes only managed files, preserves unmanaged/edited content and records backups.
4. `verify(name)` — checks installed file integrity and returns separate `installed`, `loaded`, `invoked`, `completed_verified` fields. Only installation integrity can be verified by this filesystem step.
5. `live_activation()` — intentionally returns NOT_RUN unless a real authorized host session supplies attributable evidence.
6. `uninstall(name, apply=False)` — previews by default; guarded removal refuses to overwrite or discard local edits.

The V0.4 runtime adapters in `tools.host_runtime.py` and `tools.chef_runtime_dispatch.py` can run bounded headless CLI sessions when explicitly authorized. Their reports distinguish a host session from native parent/child agents. They set native subagent status to NOT_VERIFIED; a successful independent CLI session is not a four-agent orchestration PASS.

WorkBuddy and Hermes are denied by default for permissioned headless actions. Do not add host-permission flags to bypass a permission boundary. Any `--allow-live` or quota-consuming invocation requires separate user authorization; this document does not grant that authorization.

## Real Codex four-role acceptance

Use an authorized local Codex machine with a supported, authenticated CLI and the four role TOMLs installed. Follow [FOUR_AGENT_RUNTIME_ACCEPTANCE.md](FOUR_AGENT_RUNTIME_ACCEPTANCE.md):

```powershell
codex login status
python -m tools.verify_four_agents --timeout 600 --out four-agent-report.json
```

The verifier only returns PASS when the root turn completes and all four exact named roles have attributable spawn calls, child rollout threads and completed replies. INCONCLUSIVE, FAIL, NOT_RUN and BLOCKED must remain distinct. The verifier creates a temporary synthetic project and does not modify an existing repository.

## Isolated Claude project walkthrough

Use a fresh disposable project directory. These commands do not install a host or call a model:

```sh
mkdir claude-adapter-test
python -m tools.host_adapters claude inspect --project ./claude-adapter-test
python -m tools.host_adapters claude preview ./skills/verified-change-loop --project ./claude-adapter-test
python -m tools.host_adapters claude install ./skills/verified-change-loop --project ./claude-adapter-test --apply
python -m tools.host_adapters claude verify verified-change-loop --project ./claude-adapter-test
python -m tools.host_adapters claude live-activation --project ./claude-adapter-test
python -m tools.host_adapters claude uninstall verified-change-loop --project ./claude-adapter-test --apply
```

The activation command intentionally exits 2 / NOT_RUN unless a real Claude Code session is separately observed. An authorized independent reviewer must confirm discovery, invoke the Skill against a unique read-only fixture and retain attributable sanitized host event logs. Record CLI version, OS, project scope, Skill commit/hash, actual result and missing evidence. A host's prose assertion that it used a Skill is insufficient.

## Acceptance still required

- Real Codex parent/child role correlation and completed replies for all four named roles on a current authorized host.
- Real WorkBuddy desktop and CodeBuddy CLI evidence kept separate; do not treat one as proof of the other.
- Real Claude, Gemini and OpenCode discovery/loading/invocation/completion evidence on authorized hosts.
- Hermes safety and native-subagent support independently reviewed before enabling elevated permissions or advertising support.
- OS/version-specific evidence before expanding the support matrix.
- A genuine supported ChatGPT integration before describing ChatGPT as a local Skills host.

The existing CI tests use isolated directories and synthetic traces. They validate installer/runtime machinery only. They do not log in to user hosts, invoke paid models, prove live loading, or establish native subagent behavior.
