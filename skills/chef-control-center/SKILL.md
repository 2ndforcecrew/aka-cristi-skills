---
name: chef-control-center
description: Track actual Agent work using portable task events, summarize progress, failures, retries and verification evidence, and require explicit approval for consequential actions. Use when a user asks which Agent is working, what step it reached, why it failed, how long it took, whether it was tested, or requests retry/approval tracking.
---

# CHEF Control Center — Portable Agent Skill

## Overview

Track real Agent work — not claimed work — using portable, append-only task events. Summarize progress, failures, retries and verification evidence from the event journal, and require explicit approval before any consequential action. The journal is plain SQLite plus a small offline Python CLI, so it works on any host with no daemon, cloud account, or extra Agent connected.

## When to Use

A user asks which Agent is working, what step it reached, why it failed, how long it took, whether it was tested, or requests retry/approval tracking.

## Process

1. Discover host capabilities and existing task logs. Do not assume Codex, a running daemon, cloud account or another Agent is connected.
2. Record the real task/role/status transition with the bundled Python CLI if local execution is authorized and available; otherwise produce a structured handoff for the host's own logging system.
3. Read task state using `python skills/chef-control-center/scripts/events.py --db <private-db> list` from the repository checkout, or the installed Skill's `scripts/events.py` directly.
4. Report actual task IDs, actor names, stage, timestamps, elapsed time and evidence references. Never invent active workers or tests.
5. On failure, diagnose and propose a bounded retry. Do not trigger retries solely because a task is BLOCKED. A retry requires a supported runtime, matching source revision, remaining attempts and explicit authorization for its effects.
6. For paid calls, publication, external sharing, credential changes, destructive operations or production changes, request user approval before execution; store decision metadata only, not secrets.
7. Mark file installation, Agent loading, actual execution and independent QA as distinct verification states.

## Event protocol

See `references/event-schema.md`. Events must be append-only, timestamped, actor-attributed and use real evidence references; evidence content stays in its original protected location.

## Local CLI

```bash
python scripts/events.py --db /private/chef-events.sqlite3 record --task TASK-001 --actor coding --status STARTED --stage implementation
python scripts/events.py --db /private/chef-events.sqlite3 list
python scripts/events.py --db /private/chef-events.sqlite3 timeline --task TASK-001
```

Use a private database outside source control. This CLI does not spawn Agents, grant approvals, or execute retries.

## Security

- No remote access, automatic model spending, private-log publication or self-approval.
- If tools are missing, state NOT_RUN and offer a portable manual event record.
- Never treat a copied SKILL.md as proof the host activated it.
- Preserve existing files and respect higher-priority host instructions.

## Common Rationalizations

| Rationalization | Rebuttal |
| --- | --- |
| "The Skill is installed, so the work is being tracked." | A copied SKILL.md is not a running journal. Only events in the database count — file installation, Agent loading, actual execution and independent QA are distinct states. |
| "The worker said it finished, so it is verified." | A status string is a claim, not evidence. Verification needs the event's evidence reference inspected directly. |
| "The task is BLOCKED, so retry it." | BLOCKED is a diagnosis, not a trigger. A retry needs a supported runtime, matching source revision, remaining attempts and explicit authorization. |
| "The journal is empty, so nothing happened." | An empty journal may mean no events were recorded, not that no work happened. Say NOT_RUN and check the host's own logs before concluding. |

## Red Flags

- A progress report with task IDs, actors, or timestamps that have no matching journal event.
- A retry triggered only because a task is BLOCKED, with no runtime, revision, attempts, or authorization recorded.
- Verification claimed from a worker's status string instead of an inspected evidence reference.
- Sensitive content (secrets, private logs) copied into an event note or a report.
- A consequential action (paid call, publish, destructive change) executed without a stored approval decision.

## Verification

After applying chef-control-center, a report is VERIFIED only when every check below holds.

- [ ] Every reported task ID, actor, stage and timestamp matches an event in the journal; nothing is reported from memory or assumption.
- [ ] Each reported outcome cites its evidence reference, and the referenced evidence was inspected directly.
- [ ] Retries, if any, record runtime, source revision, remaining attempts and explicit authorization.
- [ ] Consequential actions record an explicit approval decision; none ran on implied consent.
- [ ] File installation, Agent loading, actual execution and independent QA are reported as separate states, never conflated.
- [ ] No secrets or private log content appear in events or reports.
