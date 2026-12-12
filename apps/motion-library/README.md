# AKA.CRISTI Motion Library

Independent static motion library and research directory.

## Current evidence (2026.12.13)
- **21 original motion prototypes**, authored for this library:
  - 01–15: the original fifteen, fully upgraded on 2026.12.13 into layered
    scenes with spring/inertia physics and pointer/drag interaction
    (kinetic type, scroll reveal scrub, inertia marquee, orbital loader,
    physics equalizer, glass perspective card, SVG route draw, spotlight,
    text scramble terminal, mosaic stagger, ribbon text drift, magnetic
    typography, liquid reveal, scroll velocity field, page transition).
  - 16–21: six new components inspired by the *forms* found on Scrolltide
    Components, Scrolltide Shaders and CTA Gallery — 3D coverflow carousel,
    inertia drag carousel, vertical stack carousel, WebGL shader hero
    background, magnetic CTA, dot globe. All are original implementations;
    no third-party or paid source code is copied.
- 47 registered reference sources in `sources.js`.
- All 47 sources are currently `NOT_RUN`; no external case is represented as field-inspected.
- Observed cases: 0. Verified reusable components: **0** (the 21 prototypes are
  awaiting cristi's acceptance and are not counted as reusable yet).
- Accessibility: all text ≥ 16px, `prefers-reduced-motion` static fallbacks,
  keyboard-operable carousels (arrow keys + buttons), touch drag alternatives.

## Run locally
Open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server 8000 --directory apps/motion-library
```

No build step or package install is required.

## Files
- `index.html` — page structure, filters (incl. carousel), changelog timeline
- `styles.css` — responsive editorial design and prototype scene styles
- `app.js` — demo registry 01–10 + 15, filtering/search, detail modal, counts
- `premium.js` — demos 11–14 + 16–21 and the shared interaction engine
  (`window.initMotionDemos(scope)`, re-run safely after every re-render)
- `sources.js` — source directory snapshot (47 entries)

## Evidence policy
Public availability does not grant permission to reuse third-party code, layouts, media, fonts or brand assets. The demo snippets are original learning prototypes. They have not yet passed full cross-browser, mobile, accessibility or performance acceptance.

## Deployment
Published with GitHub Pages from the repository's `main` branch by `.github/workflows/motion-library-pages.yml`.

After the workflow succeeds, the site is available at:
`https://2ndforcecrew.github.io/aka-cristi-skills/`

The workflow publishes the contents of `apps/motion-library/` as the Pages site root.
