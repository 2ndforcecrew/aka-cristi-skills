# Motion Design Reference Taxonomy

Status: curated discovery index; individual sources are not all field-inspected.
Policy: reference-only by default. Public visibility is not permission to copy source code, artwork, media, fonts or distinctive branded compositions.

## Purpose

Use this taxonomy when the user asks for animated websites, scroll effects, cinematic transitions, interactive 3D, micro-interactions, animated typography, loading states or motion systems. Select references by effect and implementation need, not by popularity alone.

## Reference galleries and real-site examples

- [Awwwards Animation](https://www.awwwards.com/websites/animation/) — award-winning interactive and scroll-driven websites; useful for high-level art direction. Award-winning spectacle is not automatically suitable for product UX.
- [Recent Design](https://recent.design/) — contemporary website, motion and launch-video discovery.
- [What the Frontend](https://www.whatthefrontend.com/) — effects broken down into text/typography, scroll, cursor, 3D/WebGL, hover, loading, atmosphere and media.
- [Creative Coding Lab](https://www.akshaypachouri.com/lab/) — live, categorized CSS, GSAP, SVG, WebGL, Three.js, shader, scroll, hover, cursor and page-transition demos.
- [Codrops](https://tympanus.net/codrops/) — implementation-led creative coding demos and tutorials.
- [60fps Design](https://60fps.design/) — motion and interaction inspiration.
- [School of Motion](https://www.schoolofmotion.com/) — motion principles and curated animated-site references.
- [Lusion](https://www.lusion.co/), [Active Theory](https://activetheory.net/), [Resn](https://www.resn.co.nz/), [Bruno Simon](https://www.bruno-simon.com/) and [Dogstudio](https://www.dogstudio.co/) — studio work for immersive 3D, interactive storytelling and motion-led portfolios.

## Product and interface motion

- [Mobbin](https://www.mobbin.com/) — shipped product screens, flows and interaction patterns; access may be limited or paid.
- [Dropbox Brand Motion](https://brand.dropbox.com/) — example of a written motion system and brand principles.
- [Rive Community](https://rive.app/community/) — stateful interactive animation files.
- [LottieFiles](https://lottiefiles.com/) — animation assets and examples; inspect the individual file license before commercial use.

## Motion graphics and kinetic typography

- [Motionographer](https://motionographer.com/) — studios, motion design work, interviews and creative direction.
- [Stash](https://www.stashmedia.tv/) — professional animation, VFX and motion archive; much content may require subscription.
- [Art of the Title](https://www.artofthetitle.com/) — title sequences, kinetic typography and cinematic pacing.

## Implementation and authoring references

- [GSAP Showcase](https://gsap.com/showcase/) — timelines, ScrollTrigger and advanced choreography.
- [Motion](https://motion.dev/) — React and JavaScript animation patterns.
- [Anime.js](https://animejs.com/) — DOM, SVG and JavaScript object animation.
- [Theatre.js](https://theatrejs.com/) — visual sequencing and keyframe control for interactive scenes.
- [Lenis](https://lenis.darkroom.engineering/) and [Locomotive](https://locomotive.ca/) — smooth-scroll patterns; preserve native scroll semantics and accessibility.
- [Spline](https://spline.design/) and [Unicorn Studio](https://unicorn.studio/) — interactive 3D and WebGL authoring.
- [Three.js Examples](https://threejs.org/examples/) and [Shadertoy](https://www.shadertoy.com/) — 3D, shader and procedural visual experiments.
- [Animista](https://animista.net/) — configurable CSS keyframe patterns.
- [Easings.net](https://easings.net/) — easing curves and visual previews.
- [Scroll-driven Animations](https://scroll-driven-animations.style/) — CSS scroll() and view() timelines.
- [View Transitions](https://view-transitions.chrome.dev/) — browser transition patterns.
- [CodePen](https://codepen.io/) — community experiments; inspect each author's license and source attribution.
- [21st.dev](https://21st.dev/), [Aceternity UI](https://ui.aceternity.com/) and [Magic UI](https://magicui.design/) — animated interface components; inspect per-component license and dependencies.

## Effect taxonomy for case creation

1. **Entrance and reveal:** fade, mask reveal, clip-path, stagger, split text, image reveal.
2. **Scroll-driven:** scroll reveal, pinned sections, scrubbed timelines, parallax, horizontal scroll, sticky storytelling.
3. **Typography:** kinetic type, character/word splitting, text morph, scramble/decode, variable-font motion, marquee.
4. **Navigation and transitions:** menu choreography, route/page transition, shared-element transition, curtain/wipe, modal and overlay.
5. **Pointer and gesture:** cursor-follow, magnetic elements, hover image preview, drag, tilt, pointer-reactive shaders.
6. **3D and immersive:** WebGL scenes, product turntable, camera path, physics, particles, shader displacement, depth/parallax.
7. **Micro-interaction:** button feedback, toggles, form states, notifications, progress, counters, loading and empty states.
8. **SVG and illustration:** path draw, morph, masks, filters, animated icon and diagram.
9. **Media-led:** video scrub, image sequence, canvas playback, audio-reactive visuals.
10. **System motion:** easing, duration, stagger, spring, reduced-motion alternative, interruption and state continuity.

## Required case record

Every case must record:
- source URL, capture date, source attribution and inspection status;
- exact effect being studied and where it occurs;
- trigger (load, scroll, hover, click, drag, route, state or time);
- sequence, duration, delay/stagger, easing and spatial properties when observable;
- viewport/device observations and responsive behavior;
- inferred implementation technology clearly labeled as inferred unless verified;
- original implementation plan and an independently authored demo;
- performance and accessibility notes, including prefers-reduced-motion behavior;
- license status and whether code/assets are permitted for reuse.

Do not invent precise timing from a static screenshot. Mark unobserved properties UNKNOWN and request/perform a live capture where possible.

## Implementation and acceptance rules

- Prefer transform and opacity for frequent animation; profile layout/paint-heavy effects before shipping.
- Respect prefers-reduced-motion and provide a useful non-motion experience.
- Avoid scroll hijacking, forced smooth scrolling, autoplay audio and motion that blocks reading or navigation.
- Keep interaction keyboard-accessible and ensure hover-only information has a touch/focus equivalent.
- Test mobile, tablet and desktop; check low-powered devices and loading behavior for WebGL/video.
- A visual reference is not a reusable component. A component is promoted only after code, build, browser behavior and responsive/accessibility checks pass.
- Never copy a reference site's distinctive composition, copy, media, brand identity or proprietary source code. Recreate the general interaction principle with original design and assets.


## Scrolltide as a motion research source (inspected 2026-12-12)

- Official library: https://www.scrolltide.co/
- Public AI Studio Skill: https://github.com/scrolltide/ai-studio-skill
- Transferable categories documented from the public source: scroll-scrubbed frame films, layered parallax stages, self-drawing SVG paths, vertical-controlled horizontal reels, pointer-deformed WebGL objects, oversized type/media composition, ambient video heroes, floating glass controls, WebGL mesh gradients, staggered reveals and kinetic type.
- See [Scrolltide motion study](scrolltide-motion-study.md) for evidence, independent build plans, licence boundaries and verification requirements.
- Do not copy library builds, downloaded assets, distinctive page compositions or prompts. The source repository distinguishes MIT skill documentation/patterns from separately copyrighted library builds/assets.
