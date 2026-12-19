---
name: st-web-design
description: Coordinates the complete ST Web Design workflow for high-quality commercial websites. Use when creating, redesigning, evaluating, or significantly improving a website, landing page, portfolio, campaign site, or interactive web experience; automatically route visual direction, Awwwards-level concepts when requested, GSAP motion, frontend implementation, accessibility, performance, and real-browser QA in the correct sequence.
---

# ST Web Design

## Overview

ST Web Design is the unified entry point for website creation and improvement in AKA.CRISTI Skills. It coordinates specialist Skills; it does not replace them and does not duplicate their detailed implementation instructions.

The objective is not merely a functioning page. Deliver a distinctive, content-led, commercially credible website with excellent visual hierarchy, authentic imagery, purposeful motion, responsive behavior, robust engineering, accessibility, and independently verified browser results.

## When to Use

Activate ST Web Design when the user asks to:
- Create, build, redesign, refresh, upgrade, or professionally improve a website.
- Create a landing page, portfolio, campaign microsite, product site, brand site, or interactive web experience.
- Improve a website's visual quality, motion design, storytelling, responsive behavior, or overall craft.
- Reproduce the *principles* of a supplied website reference in a distinct original design.
- Diagnose why a website looks generic, unfinished, static, or visually weak.

Do not activate for isolated backend/API work, a single non-visual code fix, or a request that only needs a small CSS state change. Route those to the relevant engineering Skill.

## Process

ST Web Design owns sequence, handoffs, shared decisions, and final acceptance. Load specialist Skills progressively and only when their work is needed. Do not load every specialist file at once.

### Standard sequence

1. **Brief and inspect**
   - Capture the website's purpose, audience, brand, content, primary user journey, target devices, viewport, existing assets, constraints, and acceptance criteria.
   - Inspect the existing repository, framework, design system, routes, components, installed dependencies, and current working-tree changes before editing.
   - Preserve existing content, brand geometry, working behavior, and unrelated files.
   - Ask only for essential missing information; otherwise state evidence-based assumptions and proceed.

2. **Visual direction — `visual-design`**
   - Load `visual-design` for the design brief, reference perception, art direction, layout, typography, palette, imagery, and design decision record.
   - Establish a clear design thesis, content hierarchy, grid, typography system, color roles, spacing, image direction, and component/state inventory.
   - Use real, relevant photography, video, product imagery, or supplied assets when the content calls for them. Do not substitute generic icons, decorative SVGs, gradients, or placeholder blocks for meaningful imagery.
   - Keep the direction coherent. Do not mix unrelated visual styles or add effects to compensate for weak composition.

3. **Expressive direction — `awwwards-web-design` when justified**
   - Load `awwwards-web-design` only when the user requests Awwwards-level craft, a bold/experimental experience, or provides an expressive web reference.
   - Select evidence-backed patterns and define one memorable visual metaphor or narrative device.
   - Do not force loud award-style treatment onto a restrained editorial or corporate brief. In that case, keep the direction led by `visual-design`.

4. **Motion design — `gsap-animation-engineering` when justified**
   - Load `gsap-animation-engineering` when the design calls for choreographed timelines, kinetic typography, scroll-linked storytelling, pinning, horizontal narratives, image/mask reveals, SVG/path motion, FLIP transitions, or coordinated interactions.
   - Create a motion plan before implementation: purpose, focal element, trigger, choreography, duration, easing, responsive behavior, reduced-motion alternative, cleanup, and verification.
   - Use CSS for simple hover/focus/state transitions. Do not force GSAP into every interaction.
   - Motion must reinforce the content and hierarchy. Avoid repetitive fade-ups, arbitrary parallax, unnecessary smooth-scroll hijacking, and motion without narrative purpose.

5. **Implementation — `frontend-ui-engineering`**
   - Load `frontend-ui-engineering` for component architecture, design-system implementation, responsive layouts, state, and production-quality UI.
   - Implement the agreed design and motion decisions in the project's existing stack. Inspect before installing dependencies; do not replace the framework or animation system without a reason.
   - Keep semantic HTML, component boundaries, real content, and robust loading/error/empty states.
   - Build mobile-first and adapt the composition deliberately at the project's breakpoints.

6. **Cross-cutting quality gates**
   - Load `accessibility-engineering` when the site includes meaningful user journeys, custom interactions, forms, navigation, dialogs, or when an accessibility review is needed.
   - Load `performance-optimization` when measurements identify a bottleneck or when the experience includes heavy animation, media, 3D, or expensive rendering.
   - Do not add these as ceremonial steps; apply their checks to the actual implementation.

7. **Real-browser verification — `browser-testing-with-devtools`**
   - Load `browser-testing-with-devtools` for runtime inspection whenever the browser tool is available.
   - Exercise the primary user journey and real interactions. Inspect console errors, network failures, layout overflow, animation behavior, focus, responsive states, and media loading.
   - Check at 390px and 1440px at minimum; include 768px and 1024px where the layout changes materially.
   - For motion, use a recording or interactive observation to verify timing; a static screenshot cannot prove animation quality.
   - If the browser integration is unavailable, mark browser verification NOT_RUN and provide the exact missing evidence. Never claim visual/runtime QA from code inspection alone.

8. **Review and delivery**
   - Use `code-review-and-quality` for substantive code changes and `skill-evaluation-gate` only when reviewing a Skill artifact.
   - Repair defects based on observed evidence, then rerun the failing scenario and regression checks.
   - Deliver the actual working site or code change, changed paths, test/build results, browser evidence, known limitations, and deployment state. Clearly distinguish COMPLETED, VERIFIED, and NOT_RUN.
   - Never present a mockup, plan, or screenshot as a completed functional website.

## Specialist routing matrix

| Need | Skill | Required output |
| --- | --- | --- |
| General visual direction, brand, typography, imagery, layout | `visual-design` | Design decision record and visual system |
| Expressive/Awwwards direction | `awwwards-web-design` | Evidence-backed concept and motion direction |
| Complex motion and GSAP | `gsap-animation-engineering` | Motion plan, implementation, reduced-motion and cleanup |
| UI architecture and production implementation | `frontend-ui-engineering` | Responsive, accessible components |
| Accessibility review | `accessibility-engineering` | Findings and remediations |
| Measured performance issues | `performance-optimization` | Measurements and targeted improvements |
| Runtime visual and interaction QA | `browser-testing-with-devtools` | Browser evidence and repaired issues |
| Substantive code review | `code-review-and-quality` | Review findings and disposition |

## Handoff format

Each specialist handoff must include:
- **Goal:** the exact outcome this specialist owns.
- **Inputs:** approved brief, design decisions, assets, prior outputs, and constraints.
- **Scope:** allowed files/components and explicit exclusions.
- **Dependencies:** outputs that must be accepted before work starts.
- **Deliverable:** concrete artifact, implementation, or test evidence.
- **Acceptance:** observable checks and thresholds.
- **Status:** PLANNED, IN_PROGRESS, COMPLETED, VERIFIED, BLOCKED, or NOT_RUN.

Keep one shared source of truth for design tokens, breakpoints, component states, and motion decisions. A later specialist may challenge a decision with evidence, but must not silently contradict it.

## Quality floor

A website is not ready merely because it compiles.

- **Design:** distinctive hierarchy; coherent typography, grid, spacing and color; authentic content and relevant imagery; no generic template shortcuts.
- **Motion:** intentional choreography; consistent timing/easing; reduced-motion support; responsive behavior; cleanup; no scroll traps or jank.
- **Engineering:** semantic components; maintainable architecture; no console errors; no broken links or missing assets; robust loading and error states.
- **Responsive:** no horizontal overflow or clipped content; usable navigation and controls on touch devices.
- **Accessibility:** keyboard operation, visible focus, meaningful labels, contrast, and reduced-motion support.
- **Performance:** reserve media dimensions; avoid unnecessary main-thread work; measure before claiming improvements.
- **Verification:** real-browser interaction and screenshots/recordings where tools permit; build, typecheck, lint and tests where the project provides them.

## Scope and safety

- The user owns brand direction, major creative decisions, deployment destination, paid services, credentials, and irreversible actions.
- Follow project-specific AGENTS.md and existing repository conventions. Rules are additive; never replace existing instructions.
- Do not deploy, purchase, publish, or change production data without the required authorization.
- Do not invent tool availability, worker delegation, test results, screenshots, or deployment success.
- If a specialist Skill or tool is unavailable, perform only the work supported by current capabilities and mark the missing portion explicitly.

## Relationship to other Skills

ST Web Design is the website workflow entry point. Specialist Skills remain authoritative for their domains. CHEF Orchestrator remains responsible for broader multi-domain tasks and agent/tool coordination; it should route website work to ST Web Design rather than duplicating this entire workflow.


## Common Rationalizations

| Rationalization | Rebuttal |
| --- | --- |
| "Just ask the frontend skill to make it look good." | Visual direction and engineering implementation are separate responsibilities; the workflow must establish design decisions before building. |
| "Use every animation plugin to make the site impressive." | Choose motion from the content and narrative. GSAP and Awwwards direction are conditional specialists, not mandatory decoration. |
| "The page compiles, so it is done." | A website needs real content, responsive behavior, accessible interactions, and runtime browser verification. |
| "A screenshot proves the animation works." | A still image cannot prove timing, scroll behavior, cleanup, or interaction; inspect the running experience. |

## Red Flags

- The workflow skips repository inspection and overwrites existing project conventions.
- Design, motion, and engineering specialists silently contradict the shared visual or motion decisions.
- Generic icons, placeholder blocks, or gradients replace meaningful photography or product imagery.
- Every section uses the same reveal animation without a narrative reason.
- The mobile layout is only a compressed desktop layout or contains horizontal overflow.
- A mockup, plan, or static screenshot is presented as a completed functional website.
- Browser tests, screenshots, deployment, or specialist delegation are claimed without evidence.

## Verification

- [ ] The brief, design direction, component/state inventory, and responsive plan are recorded.
- [ ] The implementation follows the agreed design decisions and uses real content/assets where appropriate.
- [ ] Motion is purposeful, responsive, reduced-motion aware, and cleaned up correctly.
- [ ] Keyboard operation, focus visibility, labels, and contrast are checked.
- [ ] The primary user journey works in a real browser at desktop and mobile viewports.
- [ ] Console errors, failed assets, broken links, and horizontal overflow are checked.
- [ ] Build, typecheck, lint, and project tests pass where available.
- [ ] Delivery distinguishes COMPLETED, VERIFIED, and NOT_RUN, with evidence for each claim.

## Rules
- All web text minimum 16px.
- Before building a page, call practical components from the motion asset library, deduplicate.
- Vite only patched versions (6.4.6+/7.3.8+/8.1.7+), dev server never --host.
