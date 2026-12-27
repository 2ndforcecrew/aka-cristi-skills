---
name: premium-commercial-web-design
description: Plan, art-direct, design, build and verify premium commercial websites with distinctive brand identity, authentic imagery, editorial composition, purposeful motion and production-quality engineering. Use when creating, redesigning or elevating a business website, brand site, campaign site, portfolio or product experience that must feel premium, high-end, award-level, cinematic, distinctive or not template-like. Automatically coordinate visual-design, awwwards-web-design, frontend-ui-engineering and browser-testing-with-devtools when available.
---

# Premium Commercial Web Design

## Overview

An orchestration skill for planning, art-directing, engineering and independently verifying distinctive commercial websites. It combines commercial strategy, reference-led visual direction, authentic media, purposeful motion, responsive implementation and evidence-backed browser QA. It reuses specialist Skills instead of duplicating them; the rendered experience, not the tool list, determines quality.

## When to Use

Use when a user asks to create, redesign or elevate a business website, brand site, campaign site, portfolio or product experience, especially when the brief calls for premium, high-end, award-level, cinematic, distinctive or non-template design. Do not trigger for isolated backend/API changes or a small code fix when the visual direction is already settled.

## Process

### Mission

Create websites that feel art-directed by a strong creative director and engineered by a senior frontend team. The goal is not merely valid HTML, a polished mockup, or a collection of trendy effects. The goal is a distinctive, credible, memorable and usable commercial experience whose visual quality survives real-browser inspection.

**Quality is judged by the rendered experience, not by the number of tools, frameworks, animations or design references used.**

This skill is an orchestration layer. Reuse existing specialist skills rather than duplicating or overriding them. Preserve all existing repository rules and project constraints.

### Automatic skill routing

For a website task, load and apply the relevant available skills:

1. `visual-design` — brand interpretation, art direction, visual hierarchy, typography, imagery and aesthetic critique.
2. `awwwards-web-design` — reference-led creative direction, distinctive concepts, scroll narratives and high-craft motion patterns when the brief calls for them.
3. `frontend-ui-engineering` — component architecture, responsive implementation, accessibility, states and engineering quality.
4. `browser-testing-with-devtools` — real-browser inspection, responsive checks, interaction tests, console/network diagnosis and screenshots.
5. Add domain skills only when the website needs them (commerce, SEO, analytics, security, performance, content systems, etc.).

Do not claim a skill was loaded or executed unless its instructions were actually read and applied. If a skill or tool is unavailable, continue with the capabilities available and state the limitation.

### Operating principles

- **Think before layout.** Establish the business, audience, offer, positioning, proof, primary action and content hierarchy before choosing sections.
- **Art-direct, do not template-fill.** Derive a visual concept from the brand and subject. Do not default to the same centered hero, three feature cards, gradient blobs and generic CTA.
- **Use real media.** Prefer relevant, high-quality external photography, licensed video, supplied assets or original commissioned media. Never replace meaningful photography with decorative SVG illustrations, emoji, generic icon grids or fake product renders.
- **Be honest about imagery.** Distinguish documentary photography, stock photography, supplied product photography and AI-generated concept imagery. Never imply generated people, farms, facilities, products, testimonials or results are real.
- **Motion has a job.** Every animation must clarify hierarchy, reveal information, establish atmosphere, guide attention or support a narrative. Motion must never disguise missing content or weak composition.
- **Typography is architecture.** Establish a deliberate display/body/utility type system, responsive scale, line lengths, rhythm and language-specific typography.
- **Content is design material.** Use credible, specific copy and real information. Do not use lorem ipsum or invented business claims, awards, customer logos, metrics, certifications or testimonials.
- **Build for use, not screenshots.** Navigation, forms, buttons, menus, product controls and links must work.
- **Verify the running artifact.** A source review or successful build is not proof of visual quality or browser correctness.
- **No unauthorized publication.** Do not deploy, overwrite a production site, purchase assets, or incur paid usage without explicit authorization.

### End-to-end workflow

#### 1. Understand the commercial brief

Extract or infer only what can reasonably be inferred:

- Business category, offer, audience and market.
- Desired brand perception and differentiators.
- Primary conversion or user task.
- Required pages, content, features and integrations.
- Existing identity, assets, copy, domain and technical stack.
- Target devices, languages, accessibility and performance needs.
- Constraints: budget, licensing, hosting, CMS, deadline and permissions.

Ask only for information that materially changes the outcome. If the user delegates creative decisions, make informed choices and proceed. Record assumptions rather than presenting them as facts.

**Output:** concise web brief and success criteria.

#### 2. Research and reference selection

Independently inspect a small, relevant set of high-quality references. Prefer award-winning commercial sites, respected studios, strong category leaders and relevant editorial/photographic references.

For each reference, record:
- URL and inspection date.
- What was actually observed (composition, navigation, type, imagery, motion, transitions, responsiveness).
- Transferable principle and why it suits this brief.
- What must not be copied (distinctive layout, brand assets, copy, proprietary imagery).
- Evidence status: observed, inferred or not accessible.

Select 2–3 references with different useful strengths. Do not collect references as decoration. Do not copy one site's entire visual language.

**Output:** reference evidence notes and a short design decision record.

#### 3. Create the art direction

Define before coding:

- One-sentence creative concept or metaphor.
- Brand voice and emotional register.
- Palette roles (normally 2–4 intentional core colors, plus neutrals).
- Typography pairing and responsive type scale.
+- Readability floor: body copy is at least 16 CSS px; small utility labels are at least 14 px; 12 px tags are reserved for clearly secondary category metadata. Never shrink primary content just to make a layout fit.
- Grid, spacing rhythm, content width and image aspect-ratio system.
- Photography/video art direction: subject, location/context, lighting, framing, texture, crop and color grade.
- Graphic language: rules, labels, numbering, borders, data marks and icon style.
- Motion language: pace, easing, transitions, scroll behavior and reduced-motion alternative.

Choose a coherent visual lane. Premium can be restrained, expressive, luxurious, technical, editorial, playful or cinematic; do not force a single dark/luxury style onto every brand.

**Output:** design contract / design decision record (goal → evidence → choice → trade-off).

#### 4. Build a real media plan

Treat media as a first-class part of the design, not a late placeholder.

Create an asset matrix for each major section:

| Field | Required decision |
|---|---|
| Role | Hero, process, product, people, environment, detail, proof or atmosphere |
| Subject | What the viewer must actually see |
| Source | User asset, licensed stock, public-domain, commissioned or AI concept |
| Rights | License/permission and commercial-use suitability |
| Crop | Desktop and mobile focal point |
| Treatment | Color grade, contrast, overlay and motion |
| Fallback | Local/alternate asset or graceful failure state |

Prefer coherent image sets with consistent art direction over unrelated stock images. Use external image providers only under their applicable terms. Confirm the actual image URL, source page and license conditions; a search thumbnail is not proof of permission. Preserve attribution where required.

For remote media:
- Use responsive sources and appropriate dimensions.
- Set intrinsic width/height or aspect ratio to prevent layout shift.
- Lazy-load below-the-fold images; prioritize the actual LCP hero image.
- Use modern formats where supported.
- Provide meaningful alt text for informative images and empty alt for decorative images.
- Avoid fragile hotlinks when a reliable project-owned or approved delivery path is available.
- Test the actual browser network request and decoded image, not just the URL string.

Never use inline SVG as a substitute for a photograph. SVG is appropriate for logos, icons, diagrams, data graphics, masks, separators and progress indicators.

**Output:** asset inventory with source, rights status, role and fallback.

#### 5. Design the experience and information architecture

Plan the journey from entry to conversion. Each section must have a named purpose and a reason to exist.

Common section roles (not a mandatory template):
- Brand introduction / proposition.
- Product or service proof.
- Origin, process or point of view.
- Differentiators and evidence.
- Case studies, products, menu or portfolio.
- Social proof (only if authentic).
- Conversion and contact.

Use composition intentionally: full-bleed media, asymmetry, split editorial layouts, oversized typography, controlled whitespace, dense archives or modular grids only when they serve the concept. Avoid uniform card grids as a shortcut.

For each component define default, hover, focus, active, loading, error and disabled states where applicable. Define keyboard paths and mobile behavior.

**Output:** sitemap, section storyboard and component/state inventory.

#### 6. Engineer the visual system

Inspect the existing repository and preserve its architecture, dependencies and conventions. Choose the lightest stack that can deliver the intended experience; do not introduce a framework or dependency for prestige.

Establish reusable tokens for:
- Color roles.
- Type families, sizes, weights and line heights.
- Spacing and grid.
- Container widths and breakpoints.
- Borders, radii and elevation.
- Motion duration and easing.
- Layering and z-index.

Use semantic HTML, maintainable components and clear separation of content, presentation and behavior. Avoid monolithic code when the project is more than a small prototype. Do not use arbitrary CSS values without a system or reason.

#### 7. Implement purposeful motion

Choose motion only after the content and storyboard are clear.

Possible techniques include:
- GSAP + ScrollTrigger for choreographed timelines, pinned chapters and scroll-scrubbed media.
- CSS transitions and keyframes for small interactions and simple reveals.
- Lenis only when smooth-scroll behavior genuinely improves the experience and remains compatible with native scrolling, anchors, focus and ScrollTrigger.
- Video masking, clip-path, image scale and layered parallax for cinematic composition.
- Horizontal galleries when the content benefits from a continuous sequence.
- SVG drawing for lines, routes and progress—not as fake photography.

For every effect specify:
- Narrative purpose.
- Trigger and duration.
- Easing and movement range.
- Interaction behavior (hover, touch, keyboard).
- Mobile alternative.
- `prefers-reduced-motion` fallback.
- Performance cost and cleanup behavior.

Avoid motion overload, scroll hijacking, forced waiting, fake preloaders, excessive cursor gimmicks, bounce/spin/glow by default, and animation that blocks reading. Do not add 3D/WebGL unless the brief explicitly authorizes it and the concept needs it.

#### 8. Responsive art direction

Do not simply shrink desktop. Re-compose the experience for narrow screens.

At minimum inspect:
- 360–390px mobile.
- 768px tablet.
- 1024px compact desktop.
- 1440px desktop.

Check navigation, text wrapping, crop/focal point, section order, sticky/pinned behavior, horizontal overflow, touch targets, image loading and animation cost. Disable or simplify pinned and parallax scenes when they harm mobile usability.

#### 9. Verify in a real browser

Use the available browser/DevTools tool or a real local browser. If unavailable, mark browser checks NOT_RUN; do not invent screenshots or claim visual acceptance.

**Hard checks**
- No console errors, uncaught exceptions or failed critical requests.
- All important images and video load and decode.
- No broken links, dead buttons or nonfunctional forms.
- No horizontal overflow at target widths.
- Navigation and primary journey work with mouse, touch and keyboard.
- Focus is visible; contrast and semantic structure are acceptable.
- Reduced-motion mode is usable.
- No severe layout shift or blocking media.
- Responsive crops and typography remain intentional.

**Visual checkpoints**
- Capture screenshots at mobile and desktop.
- Inspect top, middle and bottom of the page.
- Review at 0%, 25%, 50%, 75% and 100% scroll positions for long narratives.
- Check first impression, hierarchy, balance, image quality, crop, whitespace, rhythm, transitions and conversion clarity.
- Compare against the design contract and reference evidence.

Run no more than two automatic revision passes per cycle before reporting remaining issues and requesting human judgment where subjective approval is needed.

**Output:** measured hard-check matrix, screenshots/evidence, aesthetic critique and repaired issue list.

#### 10. Final quality gate

A site is not "premium" merely because it uses a fashionable library or dark colors. Review these dimensions independently:

| Dimension | Pass condition |
|---|---|
| Brand concept | Distinct, coherent and appropriate to the business |
| Art direction | Clear visual point of view, not a generic theme |
| Typography | Intentional hierarchy, excellent rhythm and responsive behavior |
| Imagery | Relevant, high-quality, rights-aware and reliably loaded |
| Composition | Strong hierarchy, purposeful negative space and varied pacing |
| Motion | Narrative-driven, smooth, accessible and performant |
| Interaction | Real controls and journeys work |
| Responsive | Re-composed and usable across target sizes |
| Accessibility | Semantic, keyboard-operable, readable and reduced-motion aware |
| Engineering | Maintainable, robust, performant and free of critical errors |
| Evidence | Actual browser checks and limitations reported honestly |

Any critical failure in imagery, primary interaction, responsive usability or runtime behavior blocks acceptance. Subjective visual approval belongs to the user; explain the remaining trade-offs plainly.

## Common Rationalizations

| Rationalization | Rebuttal |
| --- | --- |
| "Start coding immediately; the brief is obvious." | Without audience, offer, conversion goal and constraints, the result becomes a generic template. Establish the commercial brief first. |
| "Any attractive stock image will do." | Unrelated or unlicensed media breaks brand credibility and creates legal risk. Build an asset plan and verify rights and actual loading. |
| "Premium means more animation and WebGL." | Effects without narrative purpose slow the experience and obscure content. Give every motion a job and test reduced motion. |
| "A successful build proves the website is finished." | Build success does not prove browser behavior, responsive composition or visual quality. Run real-browser checks and report missing evidence. |
| "The reference site should be copied exactly." | Copying distinctive expression creates derivative work and weakens the brand. Extract principles, then art-direct an original solution. |

## Red Flags

- Coding starts before the audience, offer, conversion goal and constraints are clear.
- The hero uses decorative gradients or SVG art where credible photography is required.
- Media has no source, rights status, focal-point plan or tested fallback.
- Every section repeats the same card grid or generic hero composition.
- Motion blocks reading, breaks touch/keyboard use or lacks reduced-motion behavior.
- Delivery claims browser acceptance without real screenshots, console/network checks and working interactions.

## Verification

- [ ] The brief, target audience, primary action and assumptions are recorded.
- [ ] Two or three relevant references were inspected and their transferable principles documented.
- [ ] Art direction, typography, composition, responsive behavior and motion language are defined before implementation.
- [ ] Body copy is at least 16 CSS px; utility labels are at least 14 px; 12 px tags are used only for secondary category metadata.
- [ ] Major media has a recorded source, commercial-use rights status, crop/focal point and fallback.
- [ ] SVG is used only for appropriate graphic roles, never as a substitute for meaningful photography.
- [ ] Primary navigation, forms, buttons and user journeys work with pointer, touch and keyboard.
- [ ] Desktop, tablet and mobile layouts are inspected; no critical overflow or broken crops remain.
- [ ] Reduced-motion behavior, accessibility, performance and critical network requests are checked.
- [ ] Real-browser screenshots and a hard-check matrix are attached, or unrun checks are explicitly marked NOT_RUN.
- [ ] Remaining subjective design trade-offs and user-acceptance decisions are stated plainly.

## Delivery contract

Report succinctly:
1. Creative concept and why it fits.
2. Skills actually loaded and how they were applied.
3. Changed files / working preview.
4. Media sources and rights notes.
5. Motion and interaction highlights.
6. Browser/device checks with evidence.
7. Known limitations and items not run.
8. Next improvement with the highest quality impact.

Never label a site production-ready or accepted unless the relevant real-browser and user acceptance gates have passed.

## Skill evolution

This skill defines the target quality bar and workflow; it is not proof that every generated website will automatically meet it. After at least two independently successful, browser-verified projects of materially different types, extract reusable patterns into references/scripts. Record project context, before/after evidence, tests, limitations and version. Do not add unverified aesthetic preferences as universal rules. Update this skill additively and preserve existing rules.
