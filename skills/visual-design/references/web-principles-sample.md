# Web principles — sampled sources (2026-12-01)

First inspected sample for the web design research library. Each entry records
source, inspection date, observed behavior, transferable principle,
implementation hypothesis, and licensing/evidence limits. Principles only —
no copied layouts, assets, or code.

Method: all five sources are public pages fetched as text on 2026-12-01.
No paywall bypassed, no assets or code copied, no large-scale crawl.
This file is a sample, not a complete index — extend incrementally,
one inspected source at a time.

## 1. land-book.com — https://land-book.com

- Inspected: 2026-12-01 (text fetch)
- Observed: gallery of recent landing pages, portfolios, ecommerce sites and
  templates. Entries carry a type tag (Landing Page / Portfolio / Ecommerce /
  Template) and a vote count; the front page mixes SaaS landing pages with
  studio portfolios and ecommerce templates.
- Transferable principle: type-tag + vote-count browsing — let visitors filter
  by deliverable type first, then rank by community signal. Landing
  composition should be judged per type, not against one universal template.
- Implementation hypothesis: a reference index with (type, votes, date) fields
  supports "show me landing pages like X" queries better than a flat list.
- Evidence status: homepage text only; individual entry pages not opened;
  no visual claims made. No assets copied.

## 2. godly.website — https://godly.website

- Inspected: 2026-12-01 (text fetch)
- Observed: text fetch returned almost no content — only the tagline
  ("The best design inspiration on the Internet") and slide counts.
  The gallery is JS-rendered.
- Transferable principle: none extracted. A gallery that needs JS to render
  cannot be sampled by text fetch; record the gap instead of inventing
  observations.
- Evidence status: LIMITED. Do not cite godly.website for specific principles
  until it is inspected in a real browser.

## 3. 60fps.design — https://60fps.design

- Inspected: 2026-12-01 (text fetch)
- Observed: ~2,150 short iOS app animation clips, each named by app +
  interaction (Airbnb gift-card split intro, Plasma onboarding value-prop
  swipe, DOOD illustration swipe, Runmo distance-wheel fill, Revolut
  card-ready animation, Apple Health longevity intro). Filterable by category
  (Watch, 3D, AI, Apple, Assistant).
- Transferable principle: name every motion by trigger → change → payoff
  ("card split on gift reveal" is a reusable pattern). Motion references are
  most useful when indexed by interaction type, not by app.
- Implementation hypothesis: build a motion pattern index keyed by trigger
  (tap, swipe, scroll, state change) with duration/easing notes; verify each
  in a running build, never infer timing from a still or a title.
- Evidence status: homepage text only; clip timings are not observable from
  text — timing claims require watching the clips.

## 4. 21st.dev — https://21st.dev

- Inspected: 2026-12-01 (text fetch)
- Observed: 12,000+ React + Tailwind components in shadcn registry format.
  Copy-prompt or CLI install lands the source in the user's repo. Free tier
  allows browsing plus 2 prompt copies/installs per day and 5 Design Bug Bot
  reviews; paid from $6/month billed yearly. Components arrive as source the
  user owns and edits.
- Transferable principle: component-as-source, not component-as-black-box.
  Reusable UI should land as editable source in the project, themed to the
  brief, never as a locked kit. Check each component's license before reuse.
- Implementation hypothesis: when a brief needs a common pattern (hero,
  pricing, testimonial), prefer a source-available component adapted to the
  brief's tokens over writing from scratch; record source + adaptation in
  the design decision record.
- Evidence status: homepage text only; individual component licenses not
  checked. No code copied.

## 5. awwwards.com — https://www.awwwards.com

- Inspected: 2026-12-01 (text fetch)
- Observed: Site of the Day for Nov 30, 2026 (Chande Bootcamp 2026, score
  7.57/10); nominees list; themed collections (e.g. NonProfit Websites,
  Trippy Sites); creator directory with awards counts; blog posts on trends
  (gradients, parallax scrolling).
- Transferable principle: separate awards/novelty from usability. A Site of
  the Day score is a jury signal, not a usability verdict. Use collections
  to study one idea at a time (e.g. parallax) rather than copying a winning
  site whole.
- Implementation hypothesis: when studying a trend (parallax, gradients),
  pull the trend's dedicated collection and compare 3+ examples for what
  survives on mobile and reduced motion.
- Evidence status: homepage text only; scores and trend claims are the site's
  own, not independently verified. No assets copied.

## Link re-check (2026-12-01, homepage-rewrite task)

Reachability re-checked with `curl` from this VM on 2026-12-01. Results are
what this VM observed, not a claim about the sites in general:

| Source | Result |
| --- | --- |
| https://land-book.com | HTTP 403 on HEAD and on GET with a browser User-Agent (likely bot protection on the site's side). Reachability NOT confirmed from this VM — NOT_RUN, do not cite as verified reachable. The 2026-12-01 text-fetch observation above stands as the PR #88 author's record. |
| https://godly.website | HTTP 301 → https://recent.design/?ref=godly, final HTTP 200. Reachable via redirect; note the redirect target is recent.design. |
| https://60fps.design | HTTP 200. Reachable. |
| https://21st.dev | HTTP 200. Reachable. |
| https://www.awwwards.com | HTTP 200. Reachable. |
