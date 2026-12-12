# Scrolltide motion study — transferable techniques, original implementation only

**Source inspected:** 2026-12-12  
**Primary site:** https://www.scrolltide.co/  
**Open-source skill:** https://github.com/scrolltide/ai-studio-skill  
**Creator:** Scrolltide  
**Evidence:** Official homepage, free-build index, public README, house-style notes and pattern guides inspected. Individual paid library demos are not all inspected.  
**Policy:** Research and technique study only. Do not copy or redistribute Scrolltide templates, page compositions, prompts, media, assets or proprietary library builds.

## 1. Source scope and licence boundary

The official website organizes a creative library into templates, interactive components, GPU shaders, page sections and UI screens. Its live homepage currently advertises 189 templates, 150 components, 177 shaders, 31 sections and 23 UI screens. These counts can change.

The public `scrolltide/ai-studio-skill` repository describes nine free showcase builds and documents motion patterns. Its licence separates:
- Skill instructions, house-style notes, patterns and scripts: MIT.
- Library builds and downloaded assets: Scrolltide copyright; redistribution as templates, prompts, themes, kits or another library is prohibited.

AKA.CRISTI will not import the nine builds or their assets. This file records interaction principles and our own implementation requirements, not copied source.

## 2. Effect inventory

| Pattern | Source example / observed behavior | Transferable principle | AKA.CRISTI original implementation |
|---|---|---|---|
| Scroll-scrubbed frame film | NAÏADE: a continuous product/camera shot advances with scroll; product information appears at intentional holds. | Scroll becomes a deterministic timeline, not merely a fade-in trigger. | Create a new subject and fresh frame sequence; map normalized scroll progress to frame index; use responsive landscape/portrait sets, progressive loading and canvas rendering. |
| Layered parallax stage | SELENE: transparent scene layers separate and rise at different rates to create an earthrise/depth reveal. | Shared registration plus different depth velocities creates spatial staging without a full 3D scene. | Create original layered artwork; preserve a shared crop; drive each layer from one progress value; design intentional title/foreground occlusion. |
| Self-drawing SVG route | SELENE: a route draws in ordered legs, with a moving marker, step copy and changing distance readout. | Path progress, marker position, narrative step and metric synchronize to one timeline. | Draw a new route/diagram with SVG pathLength; animate dash offset and marker position; use original data and accessible static labels. |
| Horizontal reel controlled by vertical scroll | SELENE: a pinned section moves stills horizontally; the focused card gains prominence. | One axis controls another while a focus line creates reading order. | Build a semantic ordered list; calculate travel from measured content width; highlight the nearest card; preserve touch/keyboard access and native horizontal fallback. |
| Pointer-deformed WebGL object | Otis: a character face can be grabbed and stretched, then returns with a wobble. | Pointer position drives bounded deformation; spring recovery creates elasticity. | Use a new original mesh/character and implement deformation with pointer capture, limits, spring return and touch alternative. |
| Oversized type + media composition | Visor: large typography frames a media object, with supporting cards arranged at opposing angles. | Typography becomes part of spatial composition rather than a caption. | Create a different typographic grid, new media and independent card geometry; preserve legibility and mobile reflow. |
| Ambient cinematic video hero | Aurora, Monsoon, Glacier and Fluxora: looping video, deliberate copy placement and restrained text entrance. | Video supplies atmosphere; copy stays anchored to a calm region and enters after media is ready. | Use licensed/user-provided video; add poster, muted/inline behavior, readiness fade, compression budget and static/reduced-motion alternative. |
| Glass dock / floating control layer | Glacier: compact glass-like navigation/control surface over a poster-like hero. | A floating control surface provides navigation without competing with the hero. | Build a distinct dock with contrast, focus states, keyboard behavior and touch sizing; do not copy its exact shape/layout. |
| WebGL mesh-gradient footer | Drop a Line: GPU-generated mesh gradient animates a contact/footer region. | Keep shader motion bounded so it enriches content without overwhelming it. | Write an original shader or use a permitted library; pause off-screen, provide a still fallback and respect reduced motion. |
| Scroll reveals and kinetic type | Public pattern docs cover staggered reveals, fitted wordmarks, tracking/blur resolution, live readouts and nav blending over changing backgrounds. | Coordinated type/reveal moves support the main scroll moment. | Build original split-type, mask, tracking and readout components; all visible text remains at least 14 CSS px under AKA.CRISTI's rule. |

## 3. Adoption priority

**Build first:** layered parallax, self-drawing SVG route, horizontal reel, kinetic typography and mask reveal. These offer strong visual results without requiring a large proprietary asset library.

**Use when the brief justifies it:** scroll-scrubbed frame film, ambient video hero, pointer-deformed WebGL and GPU shaders. These need more asset production, performance work and device testing.

**Supporting motion:** floating docks, progress readouts, focus cards, staggered reveals and page transitions. They should support navigation and hierarchy, not become decoration without purpose.

## 4. Implementation rules

- Name the page's single primary “scroll moment” in one sentence before coding. Do not stack several heavy pinned scenes in one viewport.
- Use one normalized progress source per pinned stage; derive layer, path, title and readout states from it. Avoid competing scroll listeners.
- Prefer requestAnimationFrame scheduling and passive scroll observation; batch DOM reads before writes. Use IntersectionObserver to activate content and pause expensive media/shaders off-screen.
- Frame films: create responsive frame sets, load coarse-to-fine, draw the nearest available frame and cap decoded memory. Do not assume a video element scrubs smoothly under rapid seeks.
- Parallax: align layers to the same artboard/crop and ensure transparent margins cover their travel.
- SVG paths: use normalized path progress and synchronize marker, step text and data readout.
- Horizontal reels: calculate travel from measured content, preserve semantic list order and provide touch/keyboard alternatives.
- WebGL: cap device pixel ratio, handle context loss, stop rendering off-screen and provide a static fallback.
- Video: include a poster, muted/playsinline behavior, wait for a playable frame before revealing it and respect data-saving/reduced-motion preferences.
- Every motion needs prefers-reduced-motion behavior. Avoid scroll hijacking, forced wheel interception and motion that blocks access to content.
- Follow the AKA.CRISTI text floor: every visible text element is at least 14 CSS px; body copy should normally be 16px or larger.
- Keep new art, copy, layouts, geometry, code and media independently authored. Check exact licences before any exceptional third-party reuse.

## 5. Verification checklist

For every original prototype record:
- [ ] Source reference and capture date.
- [ ] Trigger and exact motion sequence observed.
- [ ] Desktop 1440px and mobile 390px behavior.
- [ ] Scroll checkpoints at 0%, 25%, 50%, 75% and 100%.
- [ ] No horizontal overflow, broken media, console errors or failed requests.
- [ ] Reduced-motion pass and static fallback.
- [ ] Keyboard/focus/touch operation where interactive.
- [ ] Performance notes: frame loading, GPU load, memory and off-screen pause.
- [ ] Original source/assets independently created or licensed.
- [ ] Status remains NOT_RUN until browser evidence exists.

## 6. Sources and evidence limits

- Official library: https://www.scrolltide.co/
- Free-build overview: https://www.scrolltide.co/free
- Public skill repository: https://github.com/scrolltide/ai-studio-skill
- Public README, house-style and pattern guides were inspected.
- The repository's MIT grant applies to skill instructions, house-style notes, patterns and scripts, not separately copyrighted library builds/assets. This study intentionally records principles and independent implementation plans instead of importing those files.
- Library counts and pricing are time-sensitive. Individual live demos beyond the documented free sample remain candidates for later inspection.

## Change log

- 2026-12-12: First inspected study. Replaced the earlier reference-only placeholder with an evidence-backed motion taxonomy and independent implementation plan.
