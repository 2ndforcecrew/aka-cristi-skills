---
name: character-film-studio
description: Maintains consistent character identity across portraits, expression sheets, turnarounds, fashion editorials, cinematic stills and multi-scene image sets. Use when the user requests character design, reference sheets, face or body consistency, identity locking, makeup and hair continuity, costume changes or cinematic character photography.
---

# Character & Film Studio

## Overview

Build a reusable character bible and shot plan that separates identity invariants from deliberate creative variations. The reference images and user-approved profile are the source of truth; prose prompts must not silently redesign the character.

CHEF owns the brief, prompt structure, consistency checks and archive. MUSE is the preferred image-execution agent when available; otherwise use the available image-generation tool. A generated image is not a substitute for the structured profile or source references.

## When to Use

Use for recurring fictional characters, character cards, model sheets, front/side/back turnarounds, expression atlases, outfit changes, editorial photography, cinematic scenes and multi-image campaigns.

Use user-provided reference images only as the approved identity anchors. Do not infer sensitive personal attributes from appearance. If age or real-person status is unclear and materially affects the request, clarify before generation.

## Process

1. **Collect canonical references.** Record each reference ID and its role: face close-up, full body, side, back, expression or costume. Resolve conflicts before generating.
2. **Create the character profile.** Record face shape, eyes, nose, lips, skin tone, age appearance, hair, makeup, body proportions, wardrobe and signature accessories.
3. **Lock identity.** Treat face shape, facial features, skin tone, age appearance and body proportions as invariants unless the user explicitly changes the profile.
4. **Lock body structure.** Preserve the source body's real proportions; do not beautify, slim, enlarge or reshape. If the user specifies a ratio such as upper 3 : lower 7 for a particular character, encode that exact ratio as a hard constraint for that character only.
5. **Lock styling.** Preserve hairstyle, hairline, makeup, wardrobe and signature accessories. Change only the elements the user explicitly asks to change.
6. **Separate allowed variations.** Pose, expression, camera, lighting, background and environment may vary when requested. They must not alter identity or body structure.
7. **Plan the shot set.** Define shot IDs, pose, camera, framing, environment, lighting and continuity notes before writing individual prompts.
8. **Write a controlled prompt.** State the reference hierarchy, locked attributes, requested changes and explicit negative constraints. Do not rely on "same person" alone.
9. **Generate and compare.** Use MUSE or the available image tool. Compare face, body, hair, makeup and costume against the profile; reject identity drift rather than rationalizing it.
10. **Archive the result.** Save the profile version, source-reference IDs, final prompts, selected outputs and review notes together. Keep a clear distinction between approved canon and experimental variants.

## Common Rationalizations

| Rationalization | Correction |
|---|---|
| "The prompt says same character, so the face will stay the same." | Identity needs explicit reference hierarchy and locked anchors; text alone is not a reliable identity lock. |
| "A little beautification is harmless." | It changes the canonical character. Preserve the reference body and face unless the user explicitly requests a redesign. |
| "Changing clothes requires changing the body or face." | Costume, pose and environment are independent from identity. Change only the requested layer. |
| "The generated sheet looks close enough." | Compare face shape, facial features, body proportions, hair and makeup separately. Reject visible drift. |
| "A ratio from one character can be reused for every character." | A body ratio is character-specific. Apply a 3:7 or other ratio only when the approved profile specifies it. |

## Red Flags

- Missing or conflicting canonical references.
- Face shape, eyes, nose, lips, skin tone or age appearance drift.
- Body beautification, slimming, reshaping or proportion changes without approval.
- Makeup, hairline, hairstyle or signature accessories changing silently.
- A requested outfit change also changes identity.
- A reference photo is treated as optional inspiration rather than the source of truth.
- Experimental variants are mixed into the canonical character archive.
- A model sheet uses inconsistent camera, scale or pose without labeling the variation.

## Verification

- [ ] Every reference has an ID, role and priority.
- [ ] Identity lock is enabled and required facial anchors are explicit.
- [ ] Body proportions are locked to the approved reference or specified ratio.
- [ ] Hair, makeup, wardrobe and signature accessories have explicit lock states.
- [ ] Allowed variations do not conflict with forbidden identity changes.
- [ ] Every shot has a defined pose, camera and environment.
- [ ] Negative constraints prohibit unrequested face/body beautification and styling drift.
- [ ] Generated outputs are reviewed against the canonical profile before approval.
- [ ] Profile, prompt, reference IDs and selected output are archived together.
