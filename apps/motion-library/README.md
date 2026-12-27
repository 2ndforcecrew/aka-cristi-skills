# AKA.CRISTI Motion Library

An independent static research archive for original motion prototypes, interaction experiments, and reference sources.

## Current registry snapshot

Counts below are derived from the JavaScript registry files in this directory, not from the highest demo ID or the historical changelog:

- **106 registered interactive prototypes** across `app.js`, `premium.js`, and four dated harvest batches.
- **47 research sources** in `sources.js`: 43 are marked `NOT_RUN` and 4 are marked `LIMITED`.
- **0 verified reusable components**. All prototypes remain examples pending independent acceptance; an interactive preview is not proof of production readiness.
- Demo IDs are intentionally non-contiguous. The UI count is the number of registered entries, not the highest ID.

The page recalculates the prototype and source totals from the loaded registries at runtime. Its HTML fallback count is kept aligned with the current registry snapshot.

## What is included

- Original CSS, JavaScript, canvas, SVG and WebGL-style interaction studies.
- Scroll, typography, hover, loop, depth, navigation, loading and carousel categories.
- Search, category filters, pagination, detail views and sample previews.
- A source directory for implementation research, art direction and product interaction references.

## Run locally

Open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server 8000 --directory apps/motion-library
```

No build step or package installation is required.

## Files

- `index.html` — page structure, filters, pagination, source directory and changelog.
- `styles.css` — responsive visual system and original prototype styles.
- `app.js` — core demo registry, filtering, search, pagination and detail views.
- `premium.js` — additional premium prototypes and shared interaction engine.
- `harvest-20261216.js` / `.css` — dated prototype batch.
- `harvest-20261219.js` / `.css` — dated prototype batch.
- `harvest-20261222.js` / `.css` — dated prototype batch.
- `harvest-20261225.js` / `.css` — dated prototype batch.
- `sources.js` — 47-entry reference-source register.

## Verification and reuse policy

- A prototype preview proves only that the page has a registered example; it does not prove cross-browser, mobile, keyboard, screen-reader, performance or production acceptance.
- Source records marked `NOT_RUN` or `LIMITED` are not represented as fully inspected cases.
- Public availability does not grant permission to reuse third-party code, layouts, media, fonts or brand assets. References are for learning and independent implementation only.
- Reduced-motion behavior, touch alternatives, keyboard operation and responsive behavior must be checked against each individual prototype before it is promoted to a reusable component.
- Promote a component only after recording the tested browsers/devices, interaction evidence, accessibility findings, performance results and any licensing/provenance constraints.

## Deployment

Published with GitHub Pages from the repository's `main` branch by `.github/workflows/motion-library-pages.yml`.

After the workflow succeeds, the site is available at:

`https://2ndforcecrew.github.io/aka-cristi-skills/`

The workflow publishes the contents of `apps/motion-library/` as the Pages site root.
