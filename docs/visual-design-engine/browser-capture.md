# Visual Design Engine — browser capture

This stage turns a public website URL into repeatable, browser-rendered evidence.

## Install once
```powershell
py -3 -m pip install playwright
py -3 -m playwright install chromium
```

## Capture a website
```powershell
py -3 -m tools.visual_design_capture https://example.com --output artifacts/example
```

The command saves:
- `mobile.png` — 390px viewport
- `tablet.png` — 768px viewport
- `desktop.png` — 1440px viewport
- `report.json` — title, page dimensions, heading hierarchy, font signals, image loading/alt coverage, interaction element counts, console page errors and capture provenance
- `README.md` — evidence status and review notes

Use the resulting screenshots and JSON as inputs to Visual Design Skill analysis. This is a capture stage, not yet an AI visual interpretation or source-code extractor. It deliberately does not download third-party source files for reuse. Unknown permissions remain reference-only.

The browser blocks requests to non-public hosts and uses a fresh Chromium context with reduced motion enabled. Websites may still refuse automation, require login, or depend on interactions that need a later scripted journey.
