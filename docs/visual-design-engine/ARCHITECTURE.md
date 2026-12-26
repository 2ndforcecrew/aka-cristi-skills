# Visual Design Engine — MVP architecture

**Status:** Engine utilities and CI contracts integrated into `main`; real-project field validation remains pending  
**Owner:** AKA.CRISTI  
**Scope:** additive extension of skills/visual-design; existing case/style corpus and evidence gates remain intact.

## Product boundary

The Visual Design Skill remains the agent-facing design method. The Engine adds deterministic utilities that make the knowledge base maintainable and evidence-aware.

### MVP capabilities

1. **Source registry** — records URL, creator, category, collection time, license status, code-reuse permission, asset-reuse permission, notes, and inspection evidence.
2. **Safe public-page inspection** — fetches a bounded HTML document, extracts title/description/headings and linked CSS/JS URLs, and records heuristic technology signals. It does not download assets or clone site code.
3. **Case draft generation** — turns a registered source into a traceable analysis template with provenance and permission boundaries.
4. **Validation** — checks unique source IDs/URLs and required permission fields.
5. **CLI** — add, inspect, new-case, list, and validate.

## Data model

The registry at skills/visual-design/references/sources/registry.json is the source of truth. Each source retains canonical URL/domain, title, creator, category, collection timestamp, license status, separate code/asset reuse permissions, collection method, and evidence limitations.

Unknown permissions default to reference-only. Public visibility is not permission to copy code, layout, branding, text, images, fonts, video, or other assets.

## Collection safety

- Only HTTP(S) URLs are accepted.
- Credentials, local/single-label hosts, private/reserved IPs and non-public DNS resolutions are rejected.
- Redirects are not followed automatically; register the final public URL explicitly.
- HTML response size is capped at 2 MiB and request timeout at 12 seconds.
- No page scripts are executed and no CSS, JS, image, font, video, or other assets are downloaded.
- Technology detection is heuristic and explicitly marked as unverified.
- No automatic publication or external account access is performed.

## Next increments

- **M1 (this branch):** source registry, metadata inspector, case draft generator, CLI and offline tests.
- **M2:** optional Playwright screenshot capture with viewport metadata, reduced-motion mode, and screenshot provenance.
- **M3:** AI analysis adapter that converts observations/screenshots into case/style drafts, preserving source-vs-inference labels.
- **M4:** retrieval/indexing and style-to-component recipes, with license-aware filtering.
- **M5:** end-to-end build harness and visual QA against real running projects.

## Acceptance

- Offline tests cover URL normalization, parsing, duplicate handling, permission defaults, case provenance and SSRF rejection.
- No test claims that a site was visually inspected or that a design was field-validated.
- Existing Skill contract and evidence-ledger gates remain unchanged.
