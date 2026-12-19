---
name: gsap-animation-engineering
description: Plans, implements, and verifies high-craft web motion with GSAP. Use when creating or refining website animations, kinetic typography, scroll-driven storytelling, pinned or horizontal sections, image reveals, timelines, SVG morphing, FLIP transitions, draggable interactions, or when a web project needs GSAP-based motion rather than generic CSS fades.
---

# GSAP Animation Engineering

## Overview

Create intentional, production-grade motion that strengthens hierarchy, storytelling, feedback, and spatial continuity. GSAP is an implementation engine, not an art direction. Do not add motion merely to make a page look busy. Every animation must have a visual purpose, a clear trigger, a duration/easing rationale, a responsive behavior, and a cleanup path.

The target is crafted commercial work: precise timing, coherent choreography, natural continuity, responsive behavior, accessibility, and verified browser performance. Avoid generic AI motion (the same fade-up on every section, arbitrary parallax, excessive cursor effects, or decorative motion that competes with content).

## When to Use

Use this skill when:
- The user asks for GSAP, GreenSock, ScrollTrigger, SplitText, Flip, MorphSVG, MotionPath, Observer, Draggable, or GSAP timelines.
- A website needs kinetic typography, scroll choreography, pinned scenes, horizontal storytelling, image/mask reveals, complex sequencing, or coordinated transitions.
- Existing motion feels generic, inconsistent, janky, inaccessible, or difficult to maintain.
- An existing website or design reference demonstrates motion that needs to be analyzed and implemented.

Do not force GSAP into a simple interaction that CSS can handle more clearly. Use CSS transitions/keyframes for small state changes (hover color, simple disclosure, basic loading indicator). Use GSAP when sequencing, orchestration, scroll control, dynamic values, SVG, or runtime coordination justify it.

Coordinate with:
- `visual-design` for art direction, hierarchy, typography, imagery, and visual critique.
- `awwwards-web-design` when the brief explicitly seeks award-level, expressive web direction.
- `frontend-ui-engineering` for component architecture, responsive implementation, and accessibility.
- `performance-optimization` for measured performance work.
- `browser-testing-with-devtools` for real-browser inspection and evidence.

## Process

### 1. Inspect before installing

1. Inspect the repository, package manager, framework, existing animation libraries, route architecture, and current component conventions.
2. Check whether GSAP is already installed and whether a shared GSAP setup exists. Reuse it; do not duplicate imports, plugin registration, or ticker integrations.
3. Identify whether the target is React, Vue, Svelte, vanilla JS, Webflow, or another environment. Follow the official framework-specific setup.
4. Do not replace an existing animation system wholesale without evidence and user approval.
5. Keep dependencies minimal. Do not install Lenis, Three.js, a cursor library, or other motion packages unless the brief needs them.

### 2. Define the motion direction

Before coding, produce a compact motion plan:

| Field | Required decision |
| --- | --- |
| Narrative purpose | What should the motion communicate or clarify? |
| Focal element | What should the viewer notice first? |
| Trigger | Load, viewport entry, scroll progress, click, drag, hover, or state change? |
| Choreography | Sequence, overlap, stagger, scrub, pin, or transition? |
| Timing | Duration / delay / stagger and why they fit the content |
| Easing | A named easing curve or physical behavior; avoid arbitrary defaults |
| Responsive | What changes or is disabled on small screens? |
| Accessibility | Reduced-motion alternative and keyboard behavior |
| Cleanup | How are animations, listeners, observers, and inline styles reverted? |
| Verification | Which browsers, viewports, interactions, and performance signals will be checked? |

Choose a small motion vocabulary for the page. Reuse a coherent timing and easing system instead of inventing a new animation language for every section.

### 3. Install and import correctly

For modern npm-based projects, install from the public npm package:

```bash
npm install gsap
```

GSAP 3.13+ and current releases provide the plugins through npm; do not configure the retired private `npm.greensock.com` registry. Do not pin an old version copied from an outdated example. Use the project's lockfile and package manager.

Import only the plugins actually used and register them:

```js
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";

gsap.registerPlugin(ScrollTrigger, SplitText);
```

For React, use the official `@gsap/react` integration when appropriate:

```bash
npm install @gsap/react
```

```jsx
import { useRef } from "react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useGSAP } from "@gsap/react";

gsap.registerPlugin(ScrollTrigger, useGSAP);

function Feature() {
  const root = useRef(null);

  useGSAP(() => {
    gsap.from(".feature-title", {
      y: 48,
      autoAlpha: 0,
      duration: 0.9,
      ease: "power3.out"
    });
  }, { scope: root });

  return <section ref={root}><h2 className="feature-title">Feature</h2></section>;
}
```

For vanilla HTML, use script tags from a reputable CDN or self-host the required files. Load GSAP core before plugins. Avoid mixing CDN globals and npm module imports in the same page.

Official installation: https://gsap.com/docs/v3/Installation/

### 4. Implement with maintainable GSAP patterns

#### Core tween and timeline

Use `gsap.to()`, `gsap.from()`, or `gsap.fromTo()` for focused transitions. Use timelines for related choreography.

```js
const intro = gsap.timeline({ defaults: { ease: "power3.out" } });

intro
  .from(".eyebrow", { y: 16, autoAlpha: 0, duration: 0.45 })
  .from(".headline-line", {
    yPercent: 110,
    duration: 0.85,
    stagger: 0.09,
    ease: "power4.out"
  }, "-=0.12")
  .from(".hero-media", {
    clipPath: "inset(12% 8% 12% 8%)",
    scale: 1.06,
    duration: 1.1
  }, "-=0.48");
```

Use labels for meaningful sequence milestones. Prefer timeline-relative positions over scattered arbitrary delays. Avoid animating layout properties continuously when transform/opacity can achieve the same effect.

#### ScrollTrigger

Use ScrollTrigger for scroll-linked progress, reveal triggers, pinning, and horizontal narrative sequences. Register it explicitly.

```js
gsap.from(".story-image", {
  y: 72,
  autoAlpha: 0,
  duration: 1,
  ease: "power3.out",
  scrollTrigger: {
    trigger: ".story-section",
    start: "top 78%",
    toggleActions: "play none none reverse"
  }
});
```

Use `scrub: true` or a numeric scrub only when motion should track scroll progress. Use `pin: true` only when holding the scene materially improves the story. Set explicit start/end positions and test the actual scroll distance. Avoid pinning many nested sections or creating long, exhausting scroll traps.

For horizontal sections, calculate travel from actual content width and viewport width; do not hardcode a desktop-only pixel distance. Provide a natural stacked or overflow-safe mobile alternative.

Official docs: https://gsap.com/docs/v3/Plugins/ScrollTrigger/

#### SplitText and kinetic typography

Use SplitText only when character/word/line-level animation contributes to the design. Preserve semantic text and accessibility. Ensure the text remains readable if JavaScript fails; do not leave the heading hidden by default. Revert split DOM on cleanup and when fonts/layout change. Avoid character-by-character animation for long paragraphs.

Official docs: https://gsap.com/docs/v3/Plugins/SplitText/

#### Flip

Use Flip for real layout-state transitions (for example, a card moving from a grid into a detail view). Capture state before changing layout, then animate the difference. Keep DOM identity and focus behavior stable; do not use Flip to conceal confusing navigation.

Official docs: https://gsap.com/docs/v3/Plugins/Flip/

#### SVG and path animation

Use MorphSVG for compatible SVG shape morphing and MotionPath for movement along a path. Confirm the source geometry is suitable and keep viewBox/scaling responsive. Provide a static fallback if SVG animation is unsupported or reduced motion is requested.

Official docs:
- https://gsap.com/docs/v3/Plugins/MorphSVGPlugin/
- https://gsap.com/docs/v3/Plugins/MotionPathPlugin/

#### Observer and Draggable

Use Observer to normalize wheel/touch/pointer intent only when native scrolling or controls are insufficient. Use Draggable for explicit drag interactions. Provide keyboard-accessible alternatives, visible focus, touch behavior, boundaries, and a non-drag path to the same outcome. Do not hijack all wheel or touch input.

Official docs:
- https://gsap.com/docs/v3/Plugins/Observer/
- https://gsap.com/docs/v3/Plugins/Draggable/

### 5. React and lifecycle safety

- In React, prefer `useGSAP()` from `@gsap/react` or a correctly scoped `gsap.context()` with cleanup.
- Scope selectors to the component root. Avoid global selectors that can animate another route or component instance.
- Revert contexts on unmount and when dependencies change. Do not leave stale ScrollTriggers after navigation.
- Avoid creating animations during render.
- Do not use `setTimeout` as a substitute for sequencing; use timelines or callbacks.
- Avoid duplicate ScrollTrigger creation during React Strict Mode.
- For route transitions, coordinate enter/exit animations with the router lifecycle and ensure interrupted transitions can recover.

Vanilla pattern:

```js
const ctx = gsap.context(() => {
  gsap.from(".item", {
    y: 32,
    autoAlpha: 0,
    stagger: 0.08,
    scrollTrigger: {
      trigger: ".list",
      start: "top 80%"
    }
  });
}, rootElement);

// When the component/section is removed:
ctx.revert();
```

### 6. Responsive motion and accessibility

- Use `gsap.matchMedia()` for breakpoint-specific animation setups; return/revert animations cleanly when a query stops matching.
- Do not assume desktop pinning, hover, or large parallax will work on touch devices.
- Respect `prefers-reduced-motion: reduce`. Replace large travel, scrub, looping, and parallax with immediate state changes or restrained opacity changes; do not merely shorten every animation.
- Never hide essential content until an animation completes. The page must remain understandable with JavaScript disabled or animation initialization delayed.
- Do not animate flashing/high-frequency effects that can create discomfort.
- Keep keyboard focus independent from visual movement. Focus must not be lost, obscured, or trapped by animated containers.
- For auto-playing loops, provide pause/stop controls when required and avoid motion that distracts from reading.

Example reduced-motion setup:

```js
const mm = gsap.matchMedia();

mm.add(
  {
    reduceMotion: "(prefers-reduced-motion: reduce)",
    desktop: "(min-width: 768px)"
  },
  (context) => {
    const { reduceMotion, desktop } = context.conditions;

    if (reduceMotion) {
      gsap.set(".reveal", { clearProps: "all" });
      return;
    }

    if (desktop) {
      gsap.from(".reveal", {
        y: 48,
        autoAlpha: 0,
        stagger: 0.1,
        scrollTrigger: {
          trigger: ".reveal-group",
          start: "top 80%"
        }
      });
    }
  }
);

// On teardown:
mm.revert();
```

Adapt the selectors and setup to the project. Do not copy the example blindly.

### 7. Performance rules

- Prefer transform and opacity; avoid repeatedly animating width, height, top, left, margins, or expensive filters.
- Use `will-change` sparingly and only near the animation window; remove it afterward.
- Animate fewer, more meaningful elements. Avoid hundreds of independent tweens when a single timeline or batch can do the job.
- Use `ScrollTrigger.batch()` for repeated viewport reveals where it simplifies the implementation.
- Avoid permanent `requestAnimationFrame` loops if GSAP's ticker or event-driven updates are sufficient.
- Avoid layout reads/writes interleaved inside per-frame callbacks.
- Do not add Lenis or another smooth-scroll layer by default. If a smooth-scroll library is justified, integrate its ticker/ScrollTrigger update exactly once and verify native anchor, keyboard, touch, and reduced-motion behavior.
- For image reveals, reserve image dimensions to prevent layout shift; animate a wrapper/clip rather than distorting the image itself.
- Avoid expensive full-screen blur, giant shadows, and WebGL as decorative defaults.
- Measure before optimizing. Record real device/browser observations rather than claiming a performance improvement from code inspection alone.

### 8. Visual quality bar

Before implementation, decide what the viewer should feel or understand. Examples:
- Editorial confidence: restrained movement, deliberate pauses, precise type reveals.
- Product clarity: transitions that explain state and spatial relationships.
- Immersive narrative: scroll progress maps to chapter progress, with purposeful pinning.
- Portfolio impact: one strong hero sequence, then varied but coherent section choreography.

Quality rules:
- Do not apply the same fade-up to every section.
- Use varied motion primitives only when content roles differ: reveal, mask, parallax, scale, stagger, path, pin, drag, or layout transition.
- Keep motion hierarchy aligned with visual hierarchy; secondary labels should not outshine the main subject.
- Avoid excessive bounce, overshoot, elastic easing, random motion, and constant movement unless the concept calls for it.
- Use real photography/video/product imagery when the design calls for it. GSAP animates the asset; it does not replace it with abstract SVG icons or placeholder shapes.
- Make the first viewport intentional. Do not delay the user's access to navigation or primary content with an unnecessary preloader.
- Use motion to connect states and scenes, not to hide weak layout, weak typography, or missing content.

### 9. Verification and delivery

Verify in a real browser, not only by reading the code.

Minimum acceptance matrix:
- [ ] No console errors or GSAP target warnings.
- [ ] Every animation starts from a visible, recoverable state.
- [ ] ScrollTrigger start/end positions are correct at top, middle, and bottom of the page.
- [ ] No pin spacing gaps, jumps, stuck scroll, or horizontal overflow.
- [ ] Animations clean up after route changes, component unmount, and repeated mount/unmount.
- [ ] Reduced-motion mode leaves all content visible and usable.
- [ ] Keyboard navigation and focus remain usable during and after animation.
- [ ] Touch/mobile behavior has a deliberate alternative to hover, pinning, and drag.
- [ ] Layout is checked at 390px, 768px, 1024px, and 1440px (or the project's required viewports).
- [ ] Images/fonts loading late do not leave ScrollTrigger measurements stale; refresh after meaningful layout changes when needed.
- [ ] No avoidable layout shift or obvious frame drops during the primary motion sequence.
- [ ] Production build, typecheck, lint, and relevant tests pass where the project provides them.

Capture screenshots or short recordings for key states when the task asks for visual evidence. A static screenshot cannot prove timing; use a recording or browser interaction for motion acceptance. Report what was actually tested, what failed, and what remains NOT_RUN. Never claim a browser test or performance result without evidence.

## Reference documentation

Use current official documentation when API details are uncertain or have changed:
- Installation: https://gsap.com/docs/v3/Installation/
- Core: https://gsap.com/docs/v3/GSAP/
- Timeline: https://gsap.com/docs/v3/GSAP/Timeline/
- Plugins overview: https://gsap.com/docs/v3/Plugins/
- ScrollTrigger: https://gsap.com/docs/v3/Plugins/ScrollTrigger/
- SplitText: https://gsap.com/docs/v3/Plugins/SplitText/
- Flip: https://gsap.com/docs/v3/Plugins/Flip/
- React: https://gsap.com/resources/React/
- MatchMedia: https://gsap.com/docs/v3/GSAP/gsap.matchMedia()/

## Non-negotiable rules

1. Inspect the existing project before choosing an implementation or installing dependencies.
2. Never overwrite an existing motion system or unrelated files without a reason.
3. Never make motion a substitute for design quality, real assets, or clear content hierarchy.
4. Every animation must have responsive, reduced-motion, and cleanup behavior.
5. Register plugins explicitly in module/bundler projects.
6. Verify in a real browser and report evidence honestly.
7. Prefer a few excellent, meaningful sequences over a page full of generic effects.


## Common Rationalizations

| Rationalization | Rebuttal |
| --- | --- |
| "A fade-up on every section is good enough." | Motion must follow content hierarchy and narrative purpose; repeated generic reveals are not a motion system. |
| "It works on desktop, so the animation is finished." | Responsive behavior, touch input, reduced motion, focus, cleanup, and real-browser behavior are part of the implementation. |
| "The code looks correct, so the timing is verified." | Timing and scroll behavior require runtime observation; code inspection cannot prove motion quality. |
| "Install another animation library to make it smoother." | Measure the actual issue first. Additional libraries increase integration and maintenance cost. |

## Red Flags

- Essential content is hidden until JavaScript or an animation completes.
- ScrollTrigger pins create stuck scrolling, jumps, large blank gaps, or mobile overflow.
- React route changes leave duplicate timelines, listeners, or ScrollTriggers behind.
- Reduced-motion preferences are ignored or only shorten an otherwise intense animation.
- A drag, hover, or wheel interaction has no keyboard/touch alternative.
- Motion is claimed to be tested without a real-browser observation or recording.

## Verification

- [ ] Plugin imports and registrations match the project's installed GSAP version.
- [ ] Timelines and ScrollTriggers behave correctly at the start, middle, and end of the page.
- [ ] Reduced-motion mode leaves all content visible and usable.
- [ ] Responsive and touch behavior is verified at the required viewports.
- [ ] Component unmount and route changes clean up animations and listeners.
- [ ] Browser console is free of GSAP warnings and runtime errors.
- [ ] Build, typecheck, lint, and relevant tests pass where provided.
- [ ] Motion timing is verified with an actual browser interaction or recording; unrun checks are marked NOT_RUN.
