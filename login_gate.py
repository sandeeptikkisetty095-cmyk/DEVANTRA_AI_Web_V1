"""DEVANTRA site lock: adds /static/gate.js at the top of every HTML page.
gate.js shows the sign-in screen until the visitor signs in (Google, or a 6-digit code by email/phone).
Add to app.py with:  python patch_login.py
"""
import re
from fastapi import Request
from fastapi.responses import Response

TAG = '<script src="/static/gate.js"></script>'
OPEN_PAGES = ("/privacy", "/faculty-register",)          # pages anyone may read without signing in


async def gate_middleware(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path.rstrip("/") or "/"
    if (request.method != "GET" or path in OPEN_PAGES
            or "text/html" not in response.headers.get("content-type", "")):
        return response
    body = b"".join([chunk async for chunk in response.body_iterator])
    html = body.decode("utf-8", "replace")
    if "/static/gate.js" not in html:
        if re.search(r"<head[^>]*>", html, re.I):
            html = re.sub(r"(<head[^>]*>)", lambda m: m.group(1) + "\n" + TAG, html, count=1, flags=re.I)
        else:
            html = TAG + html
    headers = {k: v for k, v in response.headers.items()
               if k.lower() not in ("content-length", "etag", "last-modified", "content-type")}
    return Response(content=html, status_code=response.status_code, headers=headers, media_type="text/html")


def install(app):
    app.middleware("http")(gate_middleware)

