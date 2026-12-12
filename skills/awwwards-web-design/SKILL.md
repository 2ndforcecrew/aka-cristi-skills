---
name: awwwards-web-design
description: Design Awwwards-style web pages from a case library of 24 recent Site of the Day winners (2026-09 to 2026-11): pick direction from patterns, not from a single plugin. Use when the user wants a site to feel "cool", sends an Awwwards reference, or asks for Awwwards-style web design.
---

# Awwwards Web Design

## Overview

Turn a web brief into an Awwwards-level, memorable site by picking direction from a case library of 24 recent Site of the Day winners (2026-09 to 2026-11) instead of copying one plugin or one reference layout. The skill distils the winners into a ten-pattern library — color systems, giant type, grid collage, numbered-archive feel, loading-as-brand, strong metaphor, scroll narrative, 3D/physics, playful entry, restraint — and pairs each pattern with the cases that prove it. V0.1 is implemented but NOT FIELD-VALIDATED — real acceptance requires at least three varied web briefs, side-by-side comparison with and without this skill, reproducible evidence, and an independent reviewer.

## When to Use

- The brief's success criterion is memorability or award-level craft: the user says "cool", "Awwwards-level", or sends an Awwwards reference site.
- The deliverable is a website, landing page, campaign microsite or portfolio where a loud, distinctive direction is wanted.
- Do NOT use when the brief wants the restrained editorial default (→ `visual-design`), when the work is engineering implementation only (→ `frontend-ui-engineering`), or when the deliverable is not web (poster, brand, packaging → `visual-design`).

## Process

**Pipeline: Brief → Cases → Direction → Motion → Build → Verify**

1. **Brief**: capture deliverable, audience, primary device and viewport, performance budget, and success criteria. Ask only for essential missing details.
2. **Cases**: pick 2–3 same-type cases from `references/cases/INDEX.md` and read them in full. Record which patterns each case supports and which it contradicts.
3. **Direction**: fix 2–3 color tokens, two type scales (giant display + small labels), and one strong metaphor. Write a short Design Decision Record: goal → evidence → choice → trade-off.
4. **Motion**: choose only effects from the Motion implementation recipes below; each effect must serve the narrative. Do not invent a new effect on the spot.
5. **Build**: translate the hierarchy into components with tokens, states and keyboard paths. Mobile-first: design and verify at 390px first, then scale up through 768 / 1024 / 1440.
6. **Verify**: run the hard-check matrix (see Verification) with measured values; repair BLOCKERs within a bounded loop (maximum two automatic revision passes). Human review decides subjective finals.

## Pattern library

Every pattern names the cases that prove it. Pick at most three patterns per brief; a pattern without a cited case is a guess, not a direction.

### 1. Color system: fix tokens before effects

- **Three-color high contrast**: fluorescent green / ink black / off-white — the whole identity rides on contrast (Chande Bootcamp); orange-red / pale pink / off-white + black (Two26 Studio); single purple #9047FF (Emotion Agency).
- **Single-color anchor**: deep navy #1F2A44 (White Desert); deep green #005453 + pale mint #C6ECEB (Polpharma Biologics).
- **Brand color as token**: team purple #4F2BAB + gold #D4A24A (Justin Jefferson); muted wine + grey + black + off-white + pale blue (MECHA).
- Rule: fix 2–3 tokens in the design draft first; motion and components reuse the tokens. Never invent a new color per screen.

### 2. Giant type: the size is the visual

- All-caps, ultra-bold, heavily condensed display type filling half the screen; small labels for contrast (Chande Bootcamp).
- Giant type + scroll scaling as the opening (Delta Cafés); a giant-type manifesto as the design itself (Emotion Agency).
- One word per image (White Desert); high-contrast serif all-caps PP Eiko (A24).
- For Chinese copy: giant Chinese display type + small labels, line-height 1.6–1.8, full-width punctuation (see `visual-design` Chinese typography rules).

### 3. Grid collage / full-bleed: commit to one side

- Full-bleed, no rounded corners, no whitespace: Swiss-poster collage, first screen split into color blocks + photo columns (Chande Bootcamp).
- The opposite: minimal grid + generous whitespace — restraint itself is the style (Signal-A Studio); black ground + white bars + extreme whitespace (Jesper Landberg).
- Pick one side and hold it. Never half-collage, half-whitespace.

### 4. Numbered-archive feel: give content an ID

- Every participant numbered (01–06, 17–19), yearbook/archive feel (Chande Bootcamp).
- Chapter-numbered narrative (Delta Cafés); an Index menu jumping to every entry (A24).
- Rule: number long content first, then group it — the numbers are the navigation.

### 5. Loading as brand: the loader is the first impression

- Full-screen dark loader, big number "52%" + fluorescent-green progress bar rising in sync (Chande Bootcamp).
- Preloader element (Grail); gravity loading (Agrumea Farm); draw a 0 to unlock entry (Why Zero).
- Rule: number + progress bar in sync; no fake delays, no spinners; add a timeout fallback — never trap the user.

### 6. Strong metaphor first: one idea unifies the site

- A portfolio as a print shop: twin printing presses + lanyard badges + typed letters + lab (Carter Ogunsola).
- Films as 3D discs, browsing like flipping through a record crate (A24); scientific rules as a design system (Polpharma Biologics).
- A contact entry as a CRT-monitor-head assistant (L.I.S.A.); self-mocking name + medical-imaging 3D body (Unbelievably Crap).
- Rule: state the metaphor in one sentence before laying anything out. If no metaphor emerges, do not pile on effects.

### 7. Scroll narrative: scrolling is the story's progress

- Data insights revealed section by section as you scroll (Where Opportunity Takes Root); chapter scroll + line progress (Delta Cafés).
- Immersive scroll narrative for a brand story (Why Zero); story timeline (Huxley Saga).
- Rule: split content into sections first, one visual device per section; scroll progress = narrative progress (scrub-bound, see Motion recipes).

### 8. 3D / physics as the lead: 3D is a tool, not decoration

- A 3D tape roll as the product lead (Sweet Tape); 3D home viewing: orbit, peel, highlight units (Belgrade Arbor).
- Scroll-driven 3D (Grail); Matter.js physics hover and gravity loading (Agrumea Farm); WebGL shaders + physics + drag carousel (Carter Ogunsola).
- Restriction: 3D is restricted by default in this skill's direction — use it only when the brief explicitly asks for it. Ask "what is this 3D saying?" — if there is no answer, use 2D + parallax.

### 9. Playful / interactive entry: let the user act first

- Draw a 0 to unlock (Why Zero); product discovery as a game (The Tie-break); a conversational assistant as the contact entry (L.I.S.A.); drag to browse discs (A24).
- Rule: open with one low-barrier interaction (draw, drag, tap). Participation is the memory hook; the interaction must lead into content, never to a dead end.

### 10. Restraint is also cool

- Minimal grid + custom cursor + hover-scrambled text — two micro-effects are enough (Signal-A Studio).
- Seamless transitions done to perfection — one selling point earning 7.73 (Jesper Landberg).
- Rule: loud and restrained are a choice, not a blend. If restraint is chosen, make transitions, cursor and whitespace precise — do not add flourishes halfway.

## Motion implementation recipes

Short recipes distilled from the local web-motion skill's Awwwards motion section. Full runnable demos live in that host-local skill, not bundled here — this repo skill states the mechanism so an implementer can build it with the standard stack.

**Stack**: GSAP 3.12.5 + ScrollTrigger for animation (scrub binds scroll progress, pin holds narrative sections, timelines choreograph entrances); Lenis 1.1.14 for smooth scrolling (`new Lenis({ lerp: 0.1 })`, drive via the GSAP ticker, `lagSmoothing(0)`); Three.js / Matter.js only when justified; Nuxt / Next.js for content sites, single HTML file for static demos. Production CDN: `https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js`, `…/gsap@3.12.5/dist/ScrollTrigger.min.js`, `https://cdn.jsdelivr.net/npm/lenis@1.1.14/dist/lenis.min.js`.

| Effect | When | Mechanism (one line) |
| --- | --- | --- |
| Pixel mosaic reveal | Event / portfolio hero, needs an instant "wow" | Grid of cells over the hero image; GSAP stagger along the diagonal shrinks cells to reveal; progress bar bound to the cycle. Green-first, then image — never a plain fade-in. |
| Scroll-scrub text fill | Manifesto, brand claim, data narrative | Split the statement into word spans; ScrollTrigger `scrub: true` maps scroll 0→1 to per-word color fill; scrolling back rewinds. |
| Fullscreen name-wall menu | Event / community / portfolio navigation, needs ceremony | Fixed overlay revealed by clip-path; JS-generated wall of small names with glitch character swaps; close reverses. The menu is a page design, not a drawer. |
| Horizontal scroll gallery | Portfolio, case wall, timeline | ScrollTrigger `pin: true` holds the section while vertical scroll translates the track horizontally; inner image parallax for depth. |
| Preloader counter | Any heavy hero; loading is brand | Big number 0→100 synced with a progress bar, then the layer wipes away; hard timeout fallback — never trap the user. |
| Marquee | Name walls, slogans, partner logos, footer | Duplicated content, GSAP `xPercent` loop, pause on hover; two lanes may run opposite directions at different speeds. |

**Reduced motion is non-negotiable**: every effect degrades to static or native scroll under `prefers-reduced-motion`. No effect ships without its fallback.

## Technology stack

Evidence levels stay honest — never present an inference as a verified fact.

- Shared pattern (5-site survey + cross-checks against this library): GSAP + ScrollTrigger is the animation-layer standard; Lenis is the smooth-scroll standard; Three.js / WebGL for hero 3D, physics and shader transitions; Matter.js for physics interaction; Nuxt / Next.js as frameworks.
- **Stated in Awwwards' own description**: Agrumea Farm (Three.js, Nuxt, GSAP, Lenis).
- **Element tags**: Why Zero (WebGL, Three.js, GSAP, Shader), L.I.S.A. (WebGL, 3D), La boite à slides (threejs, gsap), Grail (webgl, 3d).
- **Second-hand sources**: A24 (GSAP, Three.js, Barba.js, plus custom shaders, Lenis), Belgrade Arbor (Next.js, GSAP, Three.js).
- **Unverified**: most other cases — Awwwards' text scrape does not expose the Technologies & Tools column, so stacks can only be inferred from element tags and second-hand sources. Mark inferred stacks "unverified" in any proposal.
- Selection guidance: content sites use Nuxt / Next.js; static demos need only a single HTML file; production uses GSAP 3.12.5 + ScrollTrigger and Lenis 1.1.14 via CDN (links above).

## Direction: restrained default vs loud

- **Default is restrained editorial**: light, information-dense, derive color tokens and type from the brief's own brand — never impose a fixed house palette on another brand. Motion does reveals, parallax and ink-wipe transitions only.
- **Loud Awwwards style** (high-contrast three-color systems, giant type, pixel mosaic, scrub fill) applies only when the brief explicitly asks for "cool" / award-level craft, or supplies an Awwwards reference.
- **Restrictions apply unless the brief explicitly lifts them**: no bounce, spin, overshoot, glow, or 3D. For reference: Two26's footer bounce and the Three.js / WebGL 3D scenes in Carter Ogunsola, Agrumea Farm, Grail and Why Zero are all restricted under the default direction.
- `prefers-reduced-motion` is an iron rule: all motion degrades to static or fade.

## Anti-patterns

- **Motion for its own sake**: effects with no narrative function, filling the page. Fix metaphor and narrative first, then pick effects.
- **Copying one plugin**: lifting a single effect from one site while the rest of the page has no color system or type scale. Fix tokens first, then effects.
- **Copying a palette without its system**: taking Chande's fluorescent green without its grid, numbering and loader — the color hangs alone on the page.
- **Ignoring reduced motion**: heavy motion with no fallback path, trapping users at the opening (the opposite: A24 skips its opening hold under reduced motion).
- **Assuming serious topics cannot be cool**: Polpharma Biologics (pharma) and Belgrade Arbor (real estate) both won SOTD — serious subjects win on concept and system, not by pulling back.
- **3D as the default**: adding Three.js with no 3D need. Ask "what is this 3D saying?" first — no answer means 2D + parallax.

## Role split

| Skill | Owns |
| --- | --- |
| This skill | Awwwards-style direction, pattern library, case library |
| `visual-design` | General visual direction, web sub-pipeline, hard-check matrix, aesthetic critique |
| `frontend-ui-engineering` | Engineering implementation of the chosen direction |
| `accessibility-engineering` | Accessibility audit of the running build |
| `skill-evaluation-gate` | Reviewing this skill itself before changes ship |

## External component and inspiration reference sources

For component-level effects (carousels, shader heroes, CTA interactions,
hover states), call the curated reference sources in
`visual-design` → "External component and inspiration reference sources"
(Scrolltide Components / Shaders, CTA Gallery, hoverstat.es, landing.love,
designdetails.io, awwwards.com, loadmo.re, motionin.design). Same rules:
study the real effect, reimplement originally, never bulk-copy paid prompts
or code into this repository. Offline fallback is the local component index
in `apps/motion-library/`. Website typography floor is 16px for every text
role (cristi, 2026-12-12), superseding any older 14px rule.

## Case library maintenance

- New cases go in `references/cases/YYYY-MM-DD-<slug>.md` with the same fields as existing cases (site name, live-site URL, Awwwards URL, SOTD date, score, type, design highlights, motion / tech stack, reusable patterns, sources), plus one line in `INDEX.md` in reverse date order.
- Only Awwwards Site of the Day entries (`awwwards.com/sites/<slug>`); do not mix in awards from other platforms. Dates and scores follow the Awwwards page wording only.
- Add a batch each quarter; keep the library under 30 cases — fewer, verified cases beat a large unverified list.
- Evidence levels per case file: **verified** (Awwwards page actually opened), **second-hand** (agency announcement, designer post, award analysis — cite the source URL), **unverified** (not retrievable from the Awwwards page or second-hand sources — never fabricate, mark it and move on).

## Common Rationalizations

| Rationalization | Rebuttal |
| --- | --- |
| "The reference site is the design; I'll copy its layout." | Extract principles; never copy a distinctive layout or copyrighted imagery. A reference is inspiration, and the pattern library exists precisely so direction comes from many cases, not one. |
| "One cool effect is enough; the rest can be plain." | Awwwards winners win on systems — tokens, type scale, metaphor — with effects on top. One effect on a plain page reads as a demo, not a design. |
| "3D always wins awards, so add Three.js." | 3D is restricted by default. Half the library's winners use no 3D at all; the ones that do use it as the lead, not as decoration. |
| "The pattern library is just inspiration; I can freestyle." | Patterns are the skill's contract: pick at most three, cite the cases, write the DDR. Freestyle without evidence is how a brief drifts into generic AI-looking output. |
| "Reduced motion can wait until the end." | Reduced motion is a hard gate in Verification, not polish. An effect without a fallback fails the skill, however good it looks. |
| "The client is B2B, so keep it quiet." | Polpharma Biologics and Belgrade Arbor won SOTD as pharma and real estate. Serious topics win on concept and system, not by pulling back. |

## Red Flags

- A web brief with no cases consulted and no Design Decision Record — direction untraceable.
- A reference layout copied instead of principles extracted.
- 3D / WebGL added without the brief asking for it.
- Motion shipped with no reduced-motion fallback.
- A hard-check matrix missing, FAILED checks buried in prose, or NOT_RUN checks reported as verified.
- Loud and restrained mixed halfway — half collage, half whitespace, no committed side.

## Verification

**Hard checks (pass / fail / not-run):** cases consulted with IDs recorded; DDR written; color tokens fixed before effects; motion only from the recipes section; responsive overflow; text contrast (WCAG AA target where applicable); keyboard navigation; focus visibility; image alt text; reduced-motion behavior; build / lint / typecheck if relevant; no broken media or links; no copied proprietary assets. **Web thresholds (measure, do not eyeball):** LCP < 2.5s; CLS < 0.1; tap targets ≥ 44px; layouts verified at breakpoints 360 / 768 / 1024 / 1440, mobile-first from 390px; Chinese body line-height 1.6–1.8. A threshold check without a recorded measurement method is NOT_RUN.

**Aesthetic critique (1–5 each, with reasons):** hierarchy, coherence, editorial rhythm, originality, brand fit, composition, imagery and craft. These are editorial judgments, not automated guarantees. Never average them into a claim of objectively correct beauty.

**Evidence contract:** each gate records status, method, evidence reference, and limitation. Separate VERIFIED, FAILED, NOT_RUN, and SUBJECTIVE_REVIEW. Do not turn unavailable tools into a passing score.

A passing local skill validation proves file structure only. Real acceptance requires at least three varied web briefs, side-by-side comparison with and without this skill, reproducible evidence, and an independent reviewer. Until then, report V0.1 as implemented but NOT FIELD-VALIDATED.

## Provenance

Adapted 2026-12-01 from the local skill `local-awwwards-web-design` v1.0.0, built from 24 Awwwards Site of the Day winners (2026-09 to 2026-11); dates and scores verified against `awwwards.com` pages, second-hand sources cited where used. Case files copied verbatim as evidence. Motion recipes distilled from the local web-motion skill's Awwwards motion section; its runnable demos are host-local and not bundled in this repository. Known limits, marked per case file: 14 cases' live-site URLs unverified, most tech stacks inferred, most palettes unverified.
