"""Capture responsive visual evidence from a public website using Playwright.

Install: pip install playwright && playwright install chromium
Run: python -m tools.visual_design_capture https://example.com --output artifacts/example
"""
from __future__ import annotations
import argparse, asyncio, ipaddress, json, socket
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

VIEWPORTS = {"mobile": {"width": 390, "height": 844}, "tablet": {"width": 768, "height": 1024}, "desktop": {"width": 1440, "height": 1000}}

def public_url(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Only credential-free public HTTP(S) URLs are allowed")
    host = parsed.hostname
    try:
        addresses = [ipaddress.ip_address(host)]
    except ValueError:
        if host == "localhost" or "." not in host:
            raise ValueError("Local hosts are not allowed")
        addresses = [ipaddress.ip_address(row[4][0]) for row in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)]
    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("Private, local, or reserved hosts are not allowed")
    return url

def validate_capture_report(report: dict) -> list[str]:
    errors = []
    if not isinstance(report, dict): return ["Report must be an object"]
    for key in ("requested_url", "final_url", "captured_at", "viewports", "page_facts"):
        if key not in report: errors.append(f"Missing report field: {key}")
    for name in VIEWPORTS:
        row = report.get("viewports", {}).get(name)
        if not isinstance(row, dict) or not row.get("screenshot"):
            errors.append(f"Missing screenshot record: {name}")
    return errors

async def capture(url: str, output: Path, *, full_page: bool = True) -> dict:
    try:
        from playwright.async_api import async_playwright
    except ImportError as exc:
        raise RuntimeError("Playwright is not installed. Run: pip install playwright && playwright install chromium") from exc
    url = public_url(url)
    output.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context(ignore_https_errors=False, reduced_motion="reduce")
        async def guard(route):
            try:
                public_url(route.request.url)
                await route.continue_()
            except Exception:
                await route.abort()
        await context.route("**/*", guard)
        page = await context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)[:500]))
        response = await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        await page.wait_for_timeout(1200)
        facts = await page.evaluate("""() => {
          const css = (el, prop) => getComputedStyle(el).getPropertyValue(prop);
          const headings = [...document.querySelectorAll('h1,h2,h3')].slice(0,80).map(e => ({tag:e.tagName,text:(e.innerText||'').trim().slice(0,220),fontSize:css(e,'font-size'),fontFamily:css(e,'font-family'),weight:css(e,'font-weight')}));
          const images = [...document.images].slice(0,120).map(e => ({src:e.currentSrc||e.src,alt:e.alt||'',width:e.naturalWidth,height:e.naturalHeight,loaded:e.complete&&e.naturalWidth>0}));
          const root = document.documentElement;
          return {
            title:document.title,description:document.querySelector('meta[name="description"]')?.content||'',
            language:document.documentElement.lang||'',viewport:document.querySelector('meta[name="viewport"]')?.content||'',
            dimensions:{width:root.scrollWidth,height:root.scrollHeight,viewportWidth:innerWidth,viewportHeight:innerHeight},
            headings,images,links:document.links.length,buttons:document.querySelectorAll('button,[role="button"]').length,
            inputs:document.querySelectorAll('input,select,textarea').length,canvases:document.querySelectorAll('canvas').length,
            videos:document.querySelectorAll('video').length,iframes:document.querySelectorAll('iframe').length,
            missingImageAlt:document.querySelectorAll('img:not([alt]),img[alt=""]').length,
            fontFamilies:[...new Set(headings.map(h=>h.fontFamily))].slice(0,12),
            bodyBackground:css(document.body,'background-color'),bodyColor:css(document.body,'color'),
            motionPreference:matchMedia('(prefers-reduced-motion: reduce)').matches?'reduce':'no-preference'
          };
        }""")
        view_records = {}
        for name, size in VIEWPORTS.items():
            await page.set_viewport_size(size)
            await page.wait_for_timeout(250)
            path = output / f"{name}.png"
            await page.screenshot(path=str(path), full_page=full_page, animations="disabled", timeout=45000)
            view_records[name] = {"width":size["width"],"height":size["height"],"screenshot":path.name}
        report = {
            "schema_version":"1.0.0","requested_url":url,"final_url":page.url,
            "http_status":response.status if response else None,
            "captured_at":datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "viewports":view_records,"page_facts":facts,"console_page_errors":errors,
            "evidence_status":"CAPTURED_NOT_AI_ANALYZED",
            "limitations":["This is browser-observed evidence, not proof of the site's source stack.","Screenshots and metadata are for analysis; third-party assets are not licensed for reuse.","Interactive states beyond initial page load are not automatically exercised."]
        }
        await browser.close()
    failures = validate_capture_report(report)
    if failures: raise RuntimeError("; ".join(failures))
    (output / "report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (output / "README.md").write_text(
        "# Visual capture\n\n- Requested: "+url+"\n- Final: "+report["final_url"]+
        "\n- Status: "+str(report["http_status"])+"\n- Evidence: CAPTURED_NOT_AI_ANALYZED\n\n"+
        "Open mobile.png, tablet.png and desktop.png. Review report.json before deriving design principles.\n",
        encoding="utf-8")
    return report

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--output",type=Path,default=Path("artifacts/visual-capture"))
    parser.add_argument("--viewport-only",action="store_true",help="Capture viewport screenshots instead of full-page screenshots")
    args=parser.parse_args(argv)
    try:
        report=asyncio.run(capture(args.url,args.output,full_page=not args.viewport_only))
        print(json.dumps({"status":"CAPTURED","output":str(args.output),"final_url":report["final_url"],"screenshots":[v["screenshot"] for v in report["viewports"].values()]},ensure_ascii=False,indent=2))
        return 0
    except (ValueError,RuntimeError,OSError) as exc:
        parser.exit(2,f"CAPTURE_FAILED: {exc}\n")

if __name__=="__main__":
    raise SystemExit(main())
