"""AKA.CRISTI Visual Design Engine: safe source registry and public HTML metadata inspector."""
from __future__ import annotations
import argparse, hashlib, html, ipaddress, json, re, socket, sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REGISTRY = ROOT / "skills/visual-design/references/sources/registry.json"
CASE_DIR = ROOT / "skills/visual-design/references/cases"
MAX_HTML_BYTES = 2 * 1024 * 1024
USER_AGENT = "AKA-Cristi-VisualResearchBot/0.1"
LICENSES = {"unknown", "mit", "apache-2.0", "cc-by", "cc0", "proprietary", "other"}
RIGHTS = {"unknown", "allowed", "prohibited"}

def utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def normalize_url(value):
    parsed = urlsplit(value.strip())
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
        raise ValueError("URL must use HTTP(S) and include a hostname")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not accepted")
    host = parsed.hostname.lower().rstrip(".")
    netloc = host + (f":{parsed.port}" if parsed.port else "")
    return urlunsplit((parsed.scheme.lower(), netloc, parsed.path or "/", parsed.query, ""))

def assert_public_host(host):
    try:
        addresses = [ipaddress.ip_address(host)]
    except ValueError:
        if host in {"localhost", "localhost.localdomain"} or "." not in host:
            raise ValueError("Local or single-label hosts are not allowed")
        try:
            addresses = [ipaddress.ip_address(row[4][0]) for row in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)]
        except OSError as exc:
            raise ValueError(f"Could not resolve public host: {exc}") from exc
    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("URL resolves to a non-public, private, or reserved address")

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.description, self.headings = [], "", []
        self.stylesheets, self.scripts = [], []
        self.in_title, self.heading_level, self.heading_text = False, None, []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        tag = tag.lower()
        if tag == "title": self.in_title = True
        if tag in {"h1", "h2", "h3"}:
            self.heading_level, self.heading_text = tag, []
        if tag == "meta" and attrs.get("name", "").lower() in {"description", "og:description"}:
            self.description = attrs.get("content", "")[:500]
        if tag == "link" and "stylesheet" in attrs.get("rel", "").lower() and attrs.get("href"):
            self.stylesheets.append(attrs["href"][:500])
        if tag == "script" and attrs.get("src"):
            self.scripts.append(attrs["src"][:500])
    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag == "title": self.in_title = False
        if self.heading_level == tag:
            text = " ".join("".join(self.heading_text).split())
            if text: self.headings.append({"level": tag, "text": text[:240]})
            self.heading_level, self.heading_text = None, []
    def handle_data(self, data):
        if self.in_title: self.title.append(data)
        if self.heading_level: self.heading_text.append(data)
    def result(self):
        return {"title": " ".join("".join(self.title).split())[:240],
                "description": self.description, "headings": self.headings[:40],
                "stylesheets": self.stylesheets[:40], "scripts": self.scripts[:40]}

def inspect_public_page(url):
    normalized = normalize_url(url)
    parsed = urlsplit(normalized)
    assert_public_host(parsed.hostname or "")
    request = Request(normalized, headers={"User-Agent": USER_AGENT, "Accept": "text/html"})
    opener = build_opener(ProxyHandler({}), NoRedirect())
    try:
        with opener.open(request, timeout=12) as response:
            content_type = response.headers.get_content_type()
            if content_type not in {"text/html", "application/xhtml+xml"}:
                raise ValueError(f"Expected HTML, received {content_type}")
            raw = response.read(MAX_HTML_BYTES + 1)
            charset = response.headers.get_content_charset() or "utf-8"
    except HTTPError as exc:
        if 300 <= exc.code < 400:
            raise ValueError("Redirect not followed for safety; register the final public URL") from exc
        raise ValueError(f"HTTP request failed: {exc.code}") from exc
    except URLError as exc:
        raise ValueError(f"Could not fetch page: {exc.reason}") from exc
    if len(raw) > MAX_HTML_BYTES:
        raise ValueError(f"HTML exceeds {MAX_HTML_BYTES}-byte inspection limit")
    source = raw.decode(charset, errors="replace")
    parser = PageParser()
    parser.feed(source)
    result = parser.result()
    haystack = "\n".join(result["scripts"] + result["stylesheets"]) + "\n" + source[:500000]
    signals = {
        "GSAP": r"\bgsap\b|ScrollTrigger", "Three.js": r"three(?:\.min)?\.js|THREE\.",
        "Lenis": r"\blenis\b", "Framer Motion": r"framer-motion",
        "Locomotive Scroll": r"locomotive-scroll", "WebGL": r"WebGLRenderingContext|webgl2?",
        "Lottie": r"\blottie\b|bodymovin"
    }
    result["technology_signals"] = [
        {"name": name, "evidence": "heuristic match in public HTML or asset URL; verify manually"}
        for name, pattern in signals.items() if re.search(pattern, haystack, re.I)
    ]
    result.update({"inspected_at": utc_now(),
                   "inspection_method": "bounded public HTML metadata only; no assets or source code downloaded",
                   "html_sha256": hashlib.sha256(raw).hexdigest()})
    return result

class SourceRegistry:
    def __init__(self, path):
        self.path = Path(path)
        self.data = {"schema_version": "1.0.0", "sources": []}
        if self.path.exists(): self.data = json.loads(self.path.read_text(encoding="utf-8"))
        if not isinstance(self.data, dict) or not isinstance(self.data.get("sources"), list):
            raise ValueError("Registry must contain a sources array")
    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    def add(self, url, *, title="", category="website", creator="", license_status="unknown",
            code_reuse="unknown", asset_reuse="unknown", notes="", inspect=False):
        normalized = normalize_url(url)
        if any(row.get("url") == normalized for row in self.data["sources"]):
            raise ValueError("Source URL already exists")
        if license_status not in LICENSES: raise ValueError("Invalid license_status")
        if code_reuse not in RIGHTS or asset_reuse not in RIGHTS: raise ValueError("Invalid reuse permission")
        parsed = urlsplit(normalized)
        item = {"id": hashlib.sha256(normalized.encode()).hexdigest()[:12], "url": normalized,
                "domain": parsed.hostname, "title": title.strip() or parsed.hostname,
                "source_type": "website", "category": category.strip() or "website",
                "creator": creator.strip(), "license_status": license_status,
                "code_reuse": code_reuse, "asset_reuse": asset_reuse,
                "collection_method": "manual URL registration", "collected_at": utc_now(),
                "notes": notes.strip(),
                "policy": "reference-only" if code_reuse != "allowed" or asset_reuse != "allowed" else "reuse-permission-recorded"}
        if inspect:
            item["inspection"] = inspect_public_page(normalized)
            if not title.strip() and item["inspection"].get("title"): item["title"] = item["inspection"]["title"]
        self.data["sources"].append(item)
        self.save()
        return item
    def get(self, source_id):
        for row in self.data["sources"]:
            if row.get("id") == source_id: return row
        raise ValueError(f"Unknown source id: {source_id}")
    def validate(self):
        errors, ids, urls = [], set(), set()
        for i, row in enumerate(self.data["sources"]):
            if not isinstance(row, dict):
                errors.append(f"sources[{i}] must be an object"); continue
            for field in ("id", "url", "domain", "license_status", "code_reuse", "asset_reuse", "collected_at"):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    errors.append(f"sources[{i}].{field} is required")
            if row.get("id") in ids: errors.append(f"duplicate source id: {row.get('id')}")
            if row.get("url") in urls: errors.append(f"duplicate source URL: {row.get('url')}")
            ids.add(row.get("id")); urls.add(row.get("url"))
            if row.get("license_status") not in LICENSES: errors.append(f"sources[{i}].license_status invalid")
            if row.get("code_reuse") not in RIGHTS or row.get("asset_reuse") not in RIGHTS:
                errors.append(f"sources[{i}] reuse permission invalid")
        return errors
    def create_case_draft(self, source_id, case_dir=CASE_DIR, index_path=None):
        row = self.get(source_id)
        slug = re.sub(r"[^a-z0-9]+", "-", (row.get("title") or row["domain"]).lower()).strip("-")[:48] or source_id
        path = Path(case_dir) / f"external-{slug}-{source_id[:6]}.md"
        if path.exists(): raise ValueError(f"Case draft already exists: {path}")
        inspection = row.get("inspection", {})
        headings = "\n".join(f"- {h['level']}: {h['text']}" for h in inspection.get("headings", [])) or "- NOT_INSPECTED"
        tech = "\n".join(f"- {t['name']} — {t['evidence']}" for t in inspection.get("technology_signals", [])) or "- NOT_DETECTED"
        content = f"""---
source_id: {row['id']}
source_url: {row['url']}
license_status: {row['license_status']}
code_reuse: {row['code_reuse']}
asset_reuse: {row['asset_reuse']}
evidence_status: REFERENCE_ONLY
---

# {row.get('title') or row['domain']}

## Provenance
- Creator: {row.get('creator') or 'UNKNOWN'}
- Collected: {row['collected_at']}
- Category: {row.get('category', 'website')}
- Permission policy: {row.get('policy', 'reference-only')}
- Notes: {row.get('notes') or 'None'}

## Observed page structure
{headings}

## Technology signals (unverified hints)
{tech}

## Visual analysis — review required
- Composition:
- Typography:
- Palette:
- Grid and spacing:
- Imagery and materials:
- Motion and interaction:
- Responsive behavior:
- Accessibility:
- Performance:

## Transferable principles
- TO_BE_ANALYZED

## Avoid copying
- Do not copy distinctive layout, text, branding, or third-party assets.
- Implement transferable principles independently unless explicit reuse rights are recorded.

## Evidence limitations
- This draft is not a field-validated implementation.
- Technology signals are heuristic hints, not proof of the production stack.
- No source assets or page code were downloaded.
"""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        if index_path and Path(index_path).exists():
            index_path = Path(index_path)
            index = index_path.read_text(encoding="utf-8")
            line = f"- [{row.get('title') or row['domain']}]({path.name}): External reference; evidence status REFERENCE_ONLY."
            if line not in index: index_path.write_text(index.rstrip() + "\n" + line + "\n", encoding="utf-8")
        return path

def main(argv=None):
    parser = argparse.ArgumentParser(description="AKA.CRISTI Visual Design Engine MVP")
    parser.add_argument("--registry", default=str(DEFAULT_REGISTRY))
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="register a public reference URL")
    add.add_argument("url"); add.add_argument("--title", default=""); add.add_argument("--category", default="website")
    add.add_argument("--creator", default=""); add.add_argument("--license-status", choices=sorted(LICENSES), default="unknown")
    add.add_argument("--code-reuse", choices=sorted(RIGHTS), default="unknown")
    add.add_argument("--asset-reuse", choices=sorted(RIGHTS), default="unknown")
    add.add_argument("--notes", default=""); add.add_argument("--inspect", action="store_true")
    inspect = sub.add_parser("inspect", help="inspect a registered source"); inspect.add_argument("source_id")
    draft = sub.add_parser("new-case", help="create a case-analysis draft"); draft.add_argument("source_id")
    sub.add_parser("list", help="list registered sources"); sub.add_parser("validate", help="validate registry")
    args = parser.parse_args(argv)
    try:
        registry = SourceRegistry(args.registry)
        if args.command == "add":
            row = registry.add(args.url, title=args.title, category=args.category, creator=args.creator,
                license_status=args.license_status, code_reuse=args.code_reuse, asset_reuse=args.asset_reuse,
                notes=args.notes, inspect=args.inspect)
            print(json.dumps({"status": "ADDED", "source": row}, ensure_ascii=False, indent=2))
        elif args.command == "inspect":
            row = registry.get(args.source_id); row["inspection"] = inspect_public_page(row["url"])
            if row["title"] == row["domain"] and row["inspection"].get("title"): row["title"] = row["inspection"]["title"]
            registry.save(); print(json.dumps({"status": "INSPECTED", "source_id": row["id"], "inspection": row["inspection"]}, ensure_ascii=False, indent=2))
        elif args.command == "new-case":
            path = registry.create_case_draft(args.source_id, index_path=CASE_DIR / "INDEX.md")
            print(f"CREATED: {path}")
        elif args.command == "list":
            for row in registry.data["sources"]:
                print(f"{row['id']}  {row['title']}  [{row['license_status']}; code={row['code_reuse']}; assets={row['asset_reuse']}]  {row['url']}")
            print(f"TOTAL: {len(registry.data['sources'])}")
        elif args.command == "validate":
            errors = registry.validate()
            if errors:
                print("\n".join(f"FAIL: {e}" for e in errors)); return 1
            print(f"PASS: {len(registry.data['sources'])} source records; permissions and unique IDs valid")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr); return 2

if __name__ == "__main__":
    raise SystemExit(main())
