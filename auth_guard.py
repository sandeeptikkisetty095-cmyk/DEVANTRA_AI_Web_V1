"""DEVANTRA: makes the server refuse questions from anyone who is not an approved, logged-in faculty member.
Switched on by the environment variable DEVANTRA_REQUIRE_LOGIN=1 (plus SUPABASE_URL and SUPABASE_ANON_KEY)."""
import os, time, json, asyncio, urllib.request
from fastapi import Request
from fastapi.responses import JSONResponse

PROTECTED = ("/api/chat", "/api/video/", "/api/notes/", "/api/images/", "/api/slides/", "/api/ppt/", "/api/library/")
_cache = {}
DEFAULT_URL = "https://skbzmhgdiiucrjdvbgiw.supabase.co"


def _enabled():
    return os.getenv("DEVANTRA_REQUIRE_LOGIN", "") == "1"


def _check(token, url, key):
    if _cache.get(token, 0) > time.time():
        return True
    h = {"apikey": key, "Authorization": "Bearer " + token}
    try:
        u = json.load(urllib.request.urlopen(urllib.request.Request(url + "/auth/v1/user", headers=h), timeout=8))
        p = json.load(urllib.request.urlopen(urllib.request.Request(
            f"{url}/rest/v1/profiles?id=eq.{u['id']}&select=status", headers=h), timeout=8))
    except Exception:
        return False
    ok = bool(p) and p[0].get("status") == "approved"
    if ok:
        _cache[token] = time.time() + 60
    return ok


async def auth_middleware(request: Request, call_next):
    protected = (
        request.method != "OPTIONS"
        and request.url.path.startswith(PROTECTED)
    )
    enabled = _enabled()

    if enabled and protected:
        url = os.getenv("SUPABASE_URL", DEFAULT_URL)
        key = os.getenv("SUPABASE_ANON_KEY", "")
        auth = request.headers.get("authorization", "")
        tok = auth[7:] if auth.lower().startswith("bearer ") else ""

        if not (tok and key and await asyncio.to_thread(_check, tok, url, key)):
            response = JSONResponse(
                {"detail": "Sign in with an approved faculty account to ask questions."},
                status_code=401
            )
            response.headers["X-DEVANTRA-AUTH-GUARD"] = "executed"
            response.headers["X-DEVANTRA-AUTH-ENABLED"] = "1"
            response.headers["X-DEVANTRA-AUTH-RESULT"] = "blocked"
            return response

    response = await call_next(request)

    if protected:
        response.headers["X-DEVANTRA-AUTH-GUARD"] = "executed"
        response.headers["X-DEVANTRA-AUTH-ENABLED"] = "1" if enabled else "0"
        response.headers["X-DEVANTRA-AUTH-RESULT"] = "allowed" if enabled else "disabled"

    return response
