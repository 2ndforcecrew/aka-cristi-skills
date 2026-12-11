---
name: website-creation
description: Creates complete, original, responsive websites as maintainable source projects, from brief and visual direction through implementation, motion, browser verification and repair. Use when a user asks to create a website, landing page, portfolio, studio site, campaign site, or complete frontend project; choose static HTML/CSS/JS, React+Vite+TypeScript, or Next.js static-ready according to the deliverable.
---

# AKA.CRISTI Website Creation Skill v1.0

## Purpose and promise

Turn a website brief into a complete, editable, maintainable source project with a deliberate visual identity and evidence-backed quality checks.

The Skill guarantees a disciplined creation method and the ability to attempt the supported workflows in an adequately equipped agent environment. It does **not** guarantee that every host has every tool, that every external asset/API is available, or that a generated project has been deployed. Never claim a build, browser test, or runtime behavior that was not actually executed.

**Deployment boundary:** deliver the complete source project, run instructions, and deployment notes. The user chooses the hosting provider, account, domain, and production release. Do not deploy, change DNS, publish, or incur paid usage unless the user separately authorizes that action.

## Automatic activation

Use this Skill when the user asks to create or substantially rebuild a website or complete frontend project. It may be combined with:
- `visual-design` for art direction, style analysis, and design decision records.
- `frontend-ui-engineering` for detailed component architecture and accessible UI implementation.
- `awwwards-web-design` when the user explicitly wants Awwwards-level creative direction or supplies such references.
- `browser-testing-with-devtools` for real browser inspection when its required tool is available.
- `accessibility-engineering`, `performance-optimization`, and `security-and-hardening` for relevant specialist reviews.

This Skill owns the end-to-end website workflow and project delivery. It does not replace those specialist skills or claim they ran when unavailable.

## Supported project modes

Choose the lightest mode that satisfies the brief. Explain the choice briefly.

| Mode | Use for | Deliver |
| --- | --- | --- |
| Static HTML/CSS/JS | Landing pages, portfolios, microsites, interactive pages without a framework requirement | Complete source files, assets manifest, README, browser-ready entry page |
| React + Vite + TypeScript | Multi-page or component-rich client-side websites and interactive experiences | Complete project, package manifest and lockfile only when actually generated, scripts, source, README |
| Next.js static-ready | Content-led or route-rich frontend projects that can be exported as static output | Complete project and explicit static-export constraints |

Do not silently imply that a static-ready Next.js project includes server actions, server routes, persistent databases, authentication, or a production backend. If the brief requires a backend, database, payments, private secrets, or server-side authorization, define that as a separate integration boundary and ask only for credentials/decisions that are genuinely required. Never put secrets in client-side code.

## Workflow

### 1. Understand the brief

Capture:
- website purpose, audience, primary action and success criteria;
- required pages/sections and content;
- brand identity, supplied assets, references and what must remain unchanged;
- primary devices, languages, accessibility needs and performance constraints;
- preferred project mode, if already specified;
- integrations and deployment expectations.

Ask one concise question only when a missing detail blocks a meaningful implementation. Otherwise state reasonable assumptions and proceed.

### 2. Inspect before changing

For an existing project, inspect repository structure, package manifests, routes, design tokens, assets, tests, runtime instructions and local agent rules. Preserve working behavior and user-owned files. Do not replace a framework or rewrite the project merely because another stack is familiar.

For a new project, select the project mode and create a concise project plan before generating files.

### 3. Establish a visual thesis

Use `visual-design` when available. Derive the direction from the brief and reference evidence, not from a fixed house template.

Possible directions include Swiss Editorial, Cinematic, Industrial Editorial, Minimal, Experimental, Luxury, or a justified fusion. These are examples, not mandatory presets. A restrained black/white/silver palette is appropriate only when the brief supports it.

Record a short Design Decision Record:
- goal and audience;
- observations from supplied or inspected references;
- selected visual thesis and why;
- typography, palette roles, grid, spacing and imagery principles;
- interaction and motion intent;
- trade-offs and what must not be copied.

Never reproduce another site's distinctive layout, source code, proprietary copy, brand identity, or assets. Extract transferable principles and implement an original composition.

### 4. Plan the complete experience

Map all requested routes and sections, navigation, content hierarchy, primary journey, responsive behavior, interactive states, empty/error/loading states where applicable, and footer/legal/support content. Define design tokens before components.

A visually strong hero is not a complete website. Ensure every requested route and primary journey is implemented.

### 5. Build the project

- Use semantic HTML and accessible native controls.
- Prefer project-native patterns and the smallest sufficient dependency set.
- Keep components cohesive and reusable; avoid both monoliths and premature abstraction.
- Use real brief-specific copy or clearly labeled content placeholders; do not hide layout problems behind lorem ipsum.
- Include responsive layouts and intentional behavior at narrow, medium and wide viewports.
- Preserve logo geometry, supplied imagery, product identity and user-approved content.
- Provide meaningful focus, hover, active, disabled, loading, success and error states where relevant.
- Keep mobile touch targets at least 44px where practical.
- Support keyboard navigation and `prefers-reduced-motion`.

Do not add a library merely because it is listed in a toolkit. Resolve and install dependencies only in the authorized development environment. Use a lockfile generated by the package manager; never fabricate one.

### 6. Motion and 3D

Motion must support storytelling, hierarchy, feedback or spatial understanding. Use the least complex implementation that meets the intent.

- CSS transitions/animations for simple state changes.
- GSAP and ScrollTrigger for orchestrated timelines or scroll narratives when justified.
- Lenis only when smooth-scroll behavior is explicitly useful and native scrolling/accessibility remain sound.
- Three.js / React Three Fiber for meaningful 3D scenes, not decorative overhead.
- Motion or Lottie only when the interaction or supplied asset justifies them.

For every significant effect define trigger, duration, easing, direction, reverse behavior, mobile fallback, reduced-motion behavior and performance cost. Ensure scroll-driven interactions work in both directions. Avoid trapping scroll, forced motion, long blocking intros, excessive parallax, or a 3D scene that hides the content.

### 7. Verify in the real project

Run the existing project scripts first. When tools are available, use the actual development/build environment and a real browser. At minimum attempt:
- dependency and project configuration sanity;
- build, typecheck and lint scripts that already exist;
- route and primary-journey checks;
- console and network error inspection;
- responsive inspection at approximately 390px and 1440px (include intermediate breakpoints when needed);
- keyboard/focus and reduced-motion checks;
- broken links, missing assets, overflow and text clipping;
- motion direction/reversal and mobile fallback;
- performance checks appropriate to the project.

Do not add a large test stack just to claim coverage. If browser automation is unavailable, mark browser checks NOT_RUN and provide a precise manual verification path.

### 8. Repair and retest

Prioritize functional blockers, broken navigation, severe responsive defects, accessibility failures, console errors and missing assets before aesthetic refinements. Make bounded repair passes (normally no more than two automatic passes), rerun the checks affected by each change, and preserve a concise change log. If a check still fails, report it plainly.

### 9. Package the deliverable

Deliver:
- complete source project, not only a screenshot or single hero;
- README with prerequisites, install/run/build commands and project structure;
- assets list and source/licensing notes where relevant;
- environment-variable example with names only, never secret values;
- known limitations and checks not run;
- user-facing deployment notes for common hosting categories, without deploying.

Do not claim a ZIP exists unless it was actually created and verified. Do not claim the project builds unless the build command completed successfully.

## Quality contract

Every check must be labelled:
- `VERIFIED`: executed and supported by evidence;
- `FAILED`: executed and failed;
- `NOT_RUN`: unavailable or not attempted;
- `SUBJECTIVE_REVIEW`: human/editorial judgement.

Aesthetic review should explain hierarchy, originality, brand fit, typography, composition, image quality, craft and restraint. Do not turn subjective scores into an objective guarantee.

## Recovery and safety

On failure, identify the root cause before retrying. Retry reversible operations a bounded number of times. Do not bypass permissions, security checks, authentication, licensing, paid-service gates, or user-owned project safeguards. Never expose secrets in generated frontend code or logs. Do not publish, deploy, modify DNS, or change production resources without explicit authorization.

## Output contract

Report in a concise, useful form:
1. project mode and visual direction;
2. pages/routes and key experience implemented;
3. exact project path or files delivered;
4. build/test/browser evidence with status labels;
5. limitations and NOT_RUN checks;
6. deployment boundary and the user's next step.

A Skill file being installed is not proof that an agent loaded it. A generated preview is not proof that the source project builds. A successful build is not proof of production deployment.
