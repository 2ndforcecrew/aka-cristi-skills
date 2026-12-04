# Upstream import — full vendored tree (PR #66 follow-up)

Source: https://github.com/addyosmani/agent-skills
Pinned revision: `e997ac5b9a74eab332d5e9793bb38a38c8cfdd74`
Upstream release: 0.6.18. Original MIT license retained in `LICENSE` (byte-identical).

## Import scope (final, verified by directory count)

Upstream tree: **280 entries** (279 files + 1 symlink). Imported into
`vendor/addy-agent-skills/`: **273 files + 1 symlink**; **6 files excluded**
(see below). PR #66 as opened brought in 52 entries (51 upstream files +
this file); the follow-up added 223 entries (222 files + 1 symlink) and
excluded 6. With this file, the vendor tree holds 274 files + 1 symlink.

| Category | Count |
| --- | --- |
| Skills — 26 `SKILL.md` entrypoints + 25 nested references/scripts/examples/frameworks | 51 files |
| Personas (`agents/`) | 5 files |
| Shared checklists (`references/`) | 7 files |
| Docs (`docs/`, incl. per-host setup) | 17 files |
| Evals (`evals/`: README, 26 cases, fixtures, plugin, skill-impact.md) | 124 files |
| Scripts (`scripts/` + `lib/`) | 21 files |
| Hooks (`hooks/`) | 9 files |
| Commands, 3 formats (`commands/` 10 `.toml` + `.claude/commands/` 10 `.md` + `.gemini/commands/` 10 `.toml`) | 30 files |
| `.claude/rules/skills-contributing.md` | 1 file |
| Manifests (`.claude-plugin/` 2 + `.codex-plugin/` 1 + `.agents/plugins/` 1 + root `plugin.json` 1) | 5 files |
| Root meta (`LICENSE`, `README.md`, `CONTRIBUTING.md`) | 3 files |
| Symlink (`.opencode/skills` → `../skills/`, git mode 120000) | 1 symlink |
| **Upstream total** | **273 files + 1 symlink** |

The symlink is recreated verbatim; the installer never copies or rebuilds
symlinks.

## Byte verification

- Full-tree `diff -r` upstream vs vendor: **0 content differences**
  (WP4, 2026-11-26). The only `Only in` entries are the 6 excluded files
  on the upstream side, `.git` on the upstream side, and this file on the
  vendor side.
- Per-file `cmp` on import (WP1a/WP1b): 156/156 + 66/66, 0 differences.
- The vendor evals anchor the 34 `SKILL.md` files by sha256 in
  `docs/skill-index.json` (`tools/generate_skill_index.py --check`).

## Local security patches (Command 02, 2026-12-02, Issue #100)

Exception to the byte-identical rule above, ordered by cristi's
MUSE 執行命令 02 (root-cause fix for the 2 REAL findings in the 5
priority skills). The pinned versions are exactly the ones this repo
already verified and documented in `docs/host-adaptation.md`
§已知限制 (2026-11-29, `registry.npmjs.org/<pkg>/latest`); re-verified
against the npm registry on 2026-12-02 (all 5 exist, HTTP 200).

| File | Before (upstream) | After (this repo) |
| --- | --- | --- |
| `skills/browser-testing-with-devtools/SKILL.md:35` | `npx -y chrome-devtools-mcp@latest` | `npx -y chrome-devtools-mcp@1.14.0` |
| `skills/shipping-and-launch/references/shared/performance-checklist.md:195` | `npx lighthouse http://localhost:3000 …` | `npx lighthouse@13.6.0 http://localhost:3000 …` |
| `skills/shipping-and-launch/references/shared/performance-checklist.md:198` | `npx webpack-bundle-analyzer stats.json` | `npx webpack-bundle-analyzer@5.4.3 stats.json` |
| `skills/shipping-and-launch/references/shared/performance-checklist.md:200` | `npx vite-bundle-visualizer` | `npx vite-bundle-visualizer@1.2.1` |
| `skills/shipping-and-launch/references/shared/performance-checklist.md:203` | `npx bundlesize` | `npx bundlesize@0.18.2` |

Consequences: a future full-tree `diff -r` upstream vs vendor must
expect exactly these 2 files to differ (5 changed lines total); any
other difference is still a drift signal. `docs/skill-index.json` was
regenerated (`generate_skill_index.py --check` passes); of its hashes,
only the `browser-testing-with-devtools` vendor SKILL.md hash changed
(the `visual-design` native hash changed too, from its one-line doc
note in the same commit). If upstream
later pins the same versions, drop these patches and restore
byte-identical state. The remaining unpinned `npx` instances
elsewhere in vendor/ stay documentation-only per WP4 (out of scope
for Command 02) — WP4 counted 55 items in 22 files; this round fixed
5 commands in 2 files; the remainder was not re-counted on the WP4
basis (a fresh grep finds 58 `npx`-without-`@` lines in 28 files, a
different counting unit) — see `docs/host-adaptation.md` §已知限制.

### Local security patches — follow-up (Command 02 continued, 2026-12-02, Issue #100)

Exception to the byte-identical rule above, same format as Command 02.
Fixes the 17 REAL unpinned-`npx` findings outside the 5 priority skills
(RP1 re-scan 2026-12-02: 19 RP1 total, 18 out of scope, 17 REAL + 1 FP;
see `~/workspace/aka-skills-review/command02-followup/rp1-enumeration.md`),
plus 3 same-class calls the scanner missed (marked ★ below, fixed
opportunistically and counted separately). All 9 pinned versions were
re-verified against the npm registry on 2026-12-02 (each
`registry.npmjs.org/<pkg>/<version>` HTTP 200):

- `typescript@5.9.3` — latest stable 5.x (published 2025-09-30); `latest`
  is 7.0.2 (2026-07-08), a new major, not pinned. `tsc` uses the
  `--package=` form because `npx typescript@5.9.3` fails ("could not
  determine executable to run": the package ships two bins, `tsc` and
  `tsserver`); verified live: `npx --package=typescript@5.9.3 tsc
  --version` prints `Version 5.9.3`.
- `prisma@7.10.1` — latest stable 7.x (published 2026-10-15); the
  `latest` tag is `8.0.0-rc.36`, a pre-release, not pinned.
- `playwright@1.65.2` (published 2026-12-01), `vercel@68.2.0` (published
  2026-12-01), `webpack-bundle-analyzer@5.4.3` (published 2026-11-15),
  `vite-bundle-visualizer@1.2.1` (published 2024-05-12),
  `bundlesize@0.18.2` (published 2024-03-15), `lighthouse@13.6.0`
  (published 2026-10-27) — all four bundle-analysis versions match the
  Command 02 pins in the shipping-and-launch copy.
- `@lhci/cli@0.16.1` (published 2026-11-11) — pinned in the existing
  `--package=` form; verified live: `npx --package=@lhci/cli@0.16.1
  lhci --version` prints `0.16.1`.

| File | Before (upstream) | After (this repo) |
| --- | --- | --- |
| `skills/ci-cd-and-automation/SKILL.md:88` | `npx tsc --noEmit` | `npx --package=typescript@5.9.3 tsc --noEmit` |
| `skills/ci-cd-and-automation/SKILL.md:128` | `npx prisma migrate deploy` | `npx prisma@7.10.1 migrate deploy` |
| `skills/ci-cd-and-automation/SKILL.md:152` | `npx playwright install --with-deps chromium` | `npx playwright@1.65.2 install --with-deps chromium` |
| `skills/ci-cd-and-automation/SKILL.md:156` | `npx playwright test` | `npx playwright@1.65.2 test` |
| `skills/ci-cd-and-automation/SKILL.md:207` | `npx vercel --token=…` | `npx vercel@68.2.0 --token=…` |
| `skills/ci-cd-and-automation/SKILL.md:273` | `npx vercel rollback "$VERSION" --token "$VERCEL_TOKEN" --yes` | `npx vercel@68.2.0 rollback "$VERSION" --token "$VERCEL_TOKEN" --yes` |
| `skills/ci-cd-and-automation/SKILL.md:353` | `npx tsc --noEmit` | `npx --package=typescript@5.9.3 tsc --noEmit` |
| `skills/code-review-and-quality/references/shared/performance-checklist.md:195` ★ | `npx lighthouse http://localhost:3000 …` | `npx lighthouse@13.6.0 http://localhost:3000 …` |
| `skills/code-review-and-quality/references/shared/performance-checklist.md:198` | `npx webpack-bundle-analyzer stats.json` | `npx webpack-bundle-analyzer@5.4.3 stats.json` |
| `skills/code-review-and-quality/references/shared/performance-checklist.md:200` | `npx vite-bundle-visualizer` | `npx vite-bundle-visualizer@1.2.1` |
| `skills/code-review-and-quality/references/shared/performance-checklist.md:203` | `npx bundlesize` | `npx bundlesize@0.18.2` |
| `skills/performance-optimization/references/shared/performance-checklist.md:195` ★ | `npx lighthouse http://localhost:3000 …` | `npx lighthouse@13.6.0 http://localhost:3000 …` |
| `skills/performance-optimization/references/shared/performance-checklist.md:198` | `npx webpack-bundle-analyzer stats.json` | `npx webpack-bundle-analyzer@5.4.3 stats.json` |
| `skills/performance-optimization/references/shared/performance-checklist.md:200` | `npx vite-bundle-visualizer` | `npx vite-bundle-visualizer@1.2.1` |
| `skills/performance-optimization/references/shared/performance-checklist.md:203` | `npx bundlesize` | `npx bundlesize@0.18.2` |
| `skills/performance-optimization/SKILL.md:206` | `npx bundlesize --config bundlesize.config.json` | `npx bundlesize@0.18.2 --config bundlesize.config.json` |
| `skills/performance-optimization/SKILL.md:209` ★ | `npx --package=@lhci/cli lhci autorun` | `npx --package=@lhci/cli@0.16.1 lhci autorun` |
| `skills/context-engineering/SKILL.md:55` | `npx tsc --noEmit` | `npx --package=typescript@5.9.3 tsc --noEmit` |
| `skills/git-workflow-and-versioning/SKILL.md:229` | `npx tsc --noEmit` | `npx --package=typescript@5.9.3 tsc --noEmit` |
| `skills/incremental-implementation/SKILL.md:206` | `npx tsc --noEmit` | `npx --package=typescript@5.9.3 tsc --noEmit` |

★ Scanner-missed same-class calls fixed opportunistically (not part of
the 18-count): lighthouse in both checklist copies (:195) and the
`--package=@lhci/cli` call in `performance-optimization/SKILL.md:209`.

Cumulative consequences: a future full-tree `diff -r` upstream vs vendor
must now expect exactly **9 files to differ (25 changed lines total)** —
the 2 Command 02 files plus these 7; any other difference is still a
drift signal. The two `performance-checklist.md` copies were byte-identical
before this change and remain byte-identical after it (same 4-line patch
applied to each); their md5 now matches the repaired shipping-and-launch
copy. `docs/skill-index.json` was regenerated
(`generate_skill_index.py --check` passes). If upstream later pins the
same versions, drop these patches and restore byte-identical state.
Not changed (FP, left as-is): `skills/deprecation-and-migration/SKILL.md:91`
(`npx migrate-check` — fictional example, package is an npm security
placeholder with no executable code) and
`skills/browser-testing-with-devtools/SKILL.md:41` (scanner misread;
`:35` already pins `chrome-devtools-mcp@1.14.0`).

## Excluded files (6)

| File | Reason (one line) |
| --- | --- |
| `AGENTS.md` | Upstream header states it is "not meant to be copied into other projects"; it configures agents working on the upstream repo itself. |
| `CLAUDE.md` | Repo-specific: "configures agents working on the addyosmani/agent-skills repository itself, not other projects. Don't copy it into another project". |
| `.gitattributes` | `* text=auto eol=lf` would change this repo's line-ending rules; `linguist-generated` marks are upstream metadata. |
| `.gitignore` | Entries point at upstream paths (`.claude/` caches, `evals/results/`); this repo has its own `.gitignore`. |
| `.github/workflows/test-plugin-install.yml` | Upstream CI workflow (Node 24 + validate-skills); never copied into this repo. |
| `.github/ISSUE_TEMPLATE/skill-gap.yml` | Generic template, but its dropdown lists the upstream 26 skills; rewriting it for this repo needs a separate decision. |

## Scan review (full tree)

skillspector 2.12.0, `--no-llm`, full vendor tree (WP4, 2026-11-26):
**235 findings** (HIGH 47, MEDIUM 186, LOW 2), score **100 CRITICAL,
DO_NOT_INSTALL**, max severity HIGH. Coverage 87.2% (239/274 fully
inspected, 35 partial, 0 uninspected) — 235 is a lower bound.

Triage (every finding concluded, 0 inconclusive) — see
`~/workspace/aka-skills-review/pr66-wp4-report.md` §2 and
`pr66-scan-full.json`:

- **180 false positives**: defensive documentation (SSRF guide teaching
  how to block `169.254.169.254`, Secrets chapter teaching not to commit
  `.env`, "Ignore previous instructions" as an **Ignore:**-list
  counter-example, `git reset --hard` in a recovery guide, `DELETE
  /api/tasks/:id` in a REST example table), test code, doc examples, and
  expected behaviour (hooks' `rm` only deletes their own cache directory;
  `doubt-driven-development`'s `codex exec --sandbox read-only` is
  gated by user authorization).
- **55 real issues, all one class**: unpinned-version `npx` calls
  (`npx lighthouse`, `npx -p chrome-devtools-mcp`, `npx skills add`,
  `npx tsc`, …) in 22 files (48 `.md` + 6 `.toml` + 1 `.js`). Low risk:
  there is no automatic execution path in this repo (the installer never
  runs `npx`; the one `.js` hit is a documentation mention). The vendor
  files must stay byte-identical, so the fix is documentation: pin the
  version when you run these commands yourself — see
  `docs/host-adaptation.md` §已知限制.

## Dedup, routing, install (Hybrid Agent System)

- **Installable: 33 skills** (8 native + 25 vendored). Vendored
  `interview-me` is **reference-only, never installed** — the native
  `interview-me` wins (the two descriptions are nearly verbatim; the
  native one carries this repo's format standard and evals routing).
  See `docs/dedup-decisions.md` for the per-pair rulings on all 34
  capabilities.
- **Routing**: CHEF routes by the table in
  `skills/chef-orchestrator/SKILL.md` §Routing. No new router persona
  (upstream AGENTS.md argues against one); `using-agent-skills` is only
  referenced as a discovery flowchart.
- **Progressive loading**: `docs/skill-index.json`, generated from
  frontmatter by `tools/generate_skill_index.py` (deterministic,
  `--check` verified). Index first; load only the 1–2 matching full
  texts; never load all 26 vendored texts at once (WP4 measured one task
  at 2 files / 737 lines vs 7,552 lines for all 26 full texts).
- **Unified installer**: `aka-skills install` / `quick_install` /
  `full_setup` / `universal_chef` install all 33 skills the same way
  (isolated drills: 33 skills on disk, 0 symlinks, installed
  `interview-me` verified native bytes, idempotent re-run; re-verified
  2026-11-29). Root
  `plugin.json` is ours (`aka-cristi-skills`, v0.1.0); the upstream
  `plugin.json` (`agent-skills`) stays in vendor/ as reference.
- **Not installed, not wired**: hooks (default off — `simplify-ignore.sh`
  rewrites files in-session, `session-start.sh` injects a full SKILL.md
  into every session and warns hosts with native routing not to use it),
  upstream Node validators (reference only, not in CI, not a runtime
  dependency), `vendor/agents/` personas (see `docs/host-adaptation.md`
  for why installing them as live subagents is not an option).
- **Evals**: native evals 8/8 skills + 18/18 routing; vendor evals
  26/26 frontmatter + 26/26 routing (`evals/run_vendor_evals.py`,
  `evals/vendor-routing-cases.json`). Vendored SKILL.md files are exempt
  from this repo's literal section-title gate — only 1 of 26 carries a
  literal `## Process` (measured in WP2); their titles are never edited.
- **Tests**: 521 tests (490 passed, 31 skipped, 0 failed) on main
  `375268e`, verified 2026-11-29 (`python3 -m unittest discover -s tests`).

## Honest status

- PR #66 is merged (97e4a25, 2026-11-26); the vendored skills are
  imported and the installer, routing and evals are verified at file
  level (WP4 isolated drills); **no live host has loaded or called the
  vendored skills** — all 7 hosts are NOT_RUN for loading/calling.
- The six release gates remain **BLOCKED**. Version stays **0.1.0**
  (no bump, no tag, no Release). Do not advertise a complete upstream
  mirror as activated, and do not bypass release gates.
