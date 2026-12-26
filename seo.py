"""SEO for DEVANTRA AI: meta tags, canonical links, social cards, robots.txt, sitemap.xml, favicon.

Install with:  python patch_seo.py     (adds two lines to app.py)
Set SITE_URL (for example https://devantra-ai-web-v1.vercel.app) so links are always correct;
if it is not set, the address is read from each request.
"""
import os, re, json
from pathlib import Path
from fastapi import Request
from fastapi.responses import Response, PlainTextResponse, FileResponse

STATIC = Path(__file__).parent / "static"
NAME = "DEVANTRA AI"

# path -> (title, description, indexable, file used for lastmod)
PAGES = {
    "/": ("DEVANTRA AI | AI workspace for engineering faculty",
          "DEVANTRA AI helps engineering faculty make complex topics clear: a verified subject library, an AI learning assistant, notes and PDF generator, exact circuit diagrams and a teacher community.",
          True, "workspace.html"),
    "/about": ("About DEVANTRA AI | One world, unlimited knowledge",
               "What DEVANTRA AI is and who it is for: a workspace where engineering teachers learn, prepare notes and help each other.",
               True, "home.html"),
    "/library": ("Subject Library for ECE | DEVANTRA AI",
                 "Browse verified electronics and communication engineering topics subject by subject, each checked against standard reference books.",
                 True, "library.html"),
    "/syllabus": ("Syllabus Explorer | DEVANTRA AI",
                  "Search ECE subjects and topics, see what each subject covers and open the verified explanation.",
                  True, "explore.html"),
    "/knowledge": ("Complete Knowledge map | DEVANTRA AI",
                   "See every verified ECE topic in one map and track what you have studied.",
                   True, "explore.html"),
    "/privacy": ("Privacy | DEVANTRA AI", "How DEVANTRA AI handles your data.", True, "privacy.html"),
    # signed-in tools: not for search results
    "/chat": ("AI learning assistant | DEVANTRA AI", "", False, None),
    "/network": ("Teacher community | DEVANTRA AI", "", False, None),
    "/notes": ("Notes and PDF generator | DEVANTRA AI", "", False, None),
    "/slides": ("Slides and presentations | DEVANTRA AI", "", False, None),
    "/visual": ("Visual learning studio | DEVANTRA AI", "", False, None),
    "/admin": ("Admin | DEVANTRA AI", "", False, None),
    "/login": ("Sign in | DEVANTRA AI", "", False, None),
    "/begin": ("Start | DEVANTRA AI", "", False, None),
}


def site(request: Request) -> str:
    s = os.getenv("SITE_URL", "").strip().rstrip("/")
    if s:
        return s
    proto = request.headers.get("x-forwarded-proto", request.url.scheme)
    host = request.headers.get("x-forwarded-host") or request.headers.get("host") or request.url.netloc
    return f"{proto}://{host}"


def _esc(s):
    return (s or "").replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def _tags(request, path, meta, html):
    title, desc, index, _ = meta
    base = site(request)
    url = base + ("" if path == "/" else path) + ("/" if path == "/" else "")
    out = []
    if not re.search(r'rel=["\']icon["\']', html):
        out.append('<link rel="icon" type="image/svg+xml" href="/favicon.svg">')
    if not re.search(r'name=["\']theme-color["\']', html):
        out.append('<meta name="theme-color" content="#1c4e75">')
    if not index:
        if not re.search(r'name=["\']robots["\']', html):
            out.append('<meta name="robots" content="noindex,nofollow">')
        return "\n".join(out)
    if desc and not re.search(r'name=["\']description["\']', html):
        out.append(f'<meta name="description" content="{_esc(desc)}">')
    out.append(f'<link rel="canonical" href="{url}">')
    img = base + "/static/og-image.png"
    for k, v in (("og:type", "website"), ("og:site_name", NAME), ("og:title", title), ("og:description", desc), ("og:url", url), ("og:image", img),
                 ("og:image:width", "1200"), ("og:image:height", "630"), ("og:locale", "en_IN")):
        if v:
            out.append(f'<meta property="{k}" content="{_esc(v)}">')
    for k, v in (("twitter:card", "summary_large_image"), ("twitter:title", title), ("twitter:description", desc), ("twitter:image", img)):
        if v:
            out.append(f'<meta name="twitter:{k.split(":")[1]}" content="{_esc(v)}">')
    if path == "/":
        data = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebSite", "name": NAME, "url": base + "/", "description": desc, "inLanguage": "en-IN"},
            {"@type": "Organization", "name": NAME, "url": base + "/", "logo": base + "/favicon.svg"}]}
        out.append('<script type="application/ld+json">' + json.dumps(data).replace("</", "<\\/") + "</script>")
    return "\n".join(out)


async def seo_middleware(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path.rstrip("/") or "/"
    meta = PAGES.get(path)
    if request.method != "GET" or not meta or "text/html" not in response.headers.get("content-type", ""):
        return response
    body = b"".join([chunk async for chunk in response.body_iterator])
    html = body.decode("utf-8", "replace")
    if meta[2] and meta[0]:
        html = re.sub(r"<title>.*?</title>", "<title>" + _esc(meta[0]) + "</title>", html, count=1, flags=re.S)
    html = html.replace("</head>", _tags(request, path, meta, html) + "\n</head>", 1)
    headers = {k: v for k, v in response.headers.items() if k.lower() not in ("content-length", "etag", "last-modified", "content-type")}
    return Response(content=html, status_code=response.status_code, headers=headers, media_type="text/html")


def install(app):
    app.middleware("http")(seo_middleware)

    @app.get("/robots.txt", include_in_schema=False)
    def robots(request: Request):
        lines = ["User-agent: *", "Allow: /"]
        lines += [f"Disallow: {p}" for p, m in PAGES.items() if not m[2]] + ["Disallow: /api/"]
        lines += ["", f"Sitemap: {site(request)}/sitemap.xml", ""]
        return PlainTextResponse("\n".join(lines))

    @app.get("/sitemap.xml", include_in_schema=False)
    def sitemap(request: Request):
        base, rows = site(request), []
        for p, m in PAGES.items():
            if not m[2]:
                continue
            loc = base + ("/" if p == "/" else p)
            lm = ""
            f = STATIC / m[3] if m[3] else None
            if f and f.exists():
                import datetime
                lm = "<lastmod>" + datetime.datetime.fromtimestamp(f.stat().st_mtime, datetime.timezone.utc).strftime("%Y-%m-%d") + "</lastmod>"
            rows.append(f"<url><loc>{loc}</loc>{lm}</url>")
        xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(rows) + "</urlset>"
        return Response(xml, media_type="application/xml")

    @app.get("/favicon.svg", include_in_schema=False)
    @app.get("/favicon.ico", include_in_schema=False)
    def favicon():
        return FileResponse(STATIC / "favicon.svg", media_type="image/svg+xml")

    @app.get("/privacy", include_in_schema=False)
    def privacy():
        return FileResponse(STATIC / "privacy.html")
