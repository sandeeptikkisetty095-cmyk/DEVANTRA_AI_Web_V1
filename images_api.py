"""DEVANTRA AI concept images (Gemini image model), cached on disk.

  POST /api/images/generate  {topic, style}  ->  {image: "data:image/png;base64,...", cached, model}

These are ILLUSTRATIONS, not circuit schematics. Exact circuits come from static/circuits.js.
Add to app.py with:  python patch_images.py
"""
import os, re, json, time, base64, hashlib, tempfile, urllib.request, urllib.error
from collections import defaultdict, deque
from pathlib import Path
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/images")
_hits = defaultdict(deque)

STYLES = {
    "illustration": "a clean flat-vector educational illustration that explains the idea visually",
    "diagram": "a simple labelled concept diagram (blocks, arrows, short labels) that explains the idea",
    "photo": "a realistic clear photograph-style image of the physical component or setup",
}


class ImageRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=200)
    style: str = "illustration"


def _dir():
    d = os.getenv("DEVANTRA_IMAGE_DIR")
    for base in (d, str(Path(__file__).parent / "generated_images"), str(Path(tempfile.gettempdir()) / "devantra_images")):
        if not base:
            continue
        try:
            Path(base).mkdir(parents=True, exist_ok=True)
            return Path(base)
        except Exception:
            continue
    return None


def _limit(request: Request):
    per_hour = int(os.getenv("IMAGES_PER_HOUR", "10"))
    ip = request.client.host if request.client else "x"
    now = time.time()
    q = _hits[ip]
    while q and q[0] < now - 3600:
        q.popleft()
    if len(q) >= per_hour:
        raise HTTPException(429, f"You can make {per_hour} new images per hour. Images already made are free to reopen.")
    q.append(now)


def _prompt(topic, style):
    return (
        f"Create {STYLES[style]} for engineering students about: {topic}. "
        "White background, calm blue and teal colours, uncluttered, large clear shapes. "
        "Use very little text, and only correct standard terms. "
        "Do NOT draw detailed electronic circuit schematics or pin-level wiring, and do not invent numbers or formulas. "
        "No logos, no watermarks, no people's faces."
    )


def _call(prompt):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise HTTPException(503, "Image generation needs the Gemini key (GEMINI_API_KEY).")
    model = os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-lite-image")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["IMAGE"]},
    }).encode()
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            res = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise HTTPException(502, f"Image model error {e.code}. Image generation may not be enabled for your Gemini plan.")
    except Exception:
        raise HTTPException(504, "The image took too long. Please try again.")
    for c in res.get("candidates", [])[:1]:
        for p in c.get("content", {}).get("parts", []):
            d = p.get("inlineData") or p.get("inline_data")
            if d and d.get("data"):
                return base64.b64decode(d["data"]), d.get("mimeType") or d.get("mime_type") or "image/png", model
    raise HTTPException(502, "The model returned no image for this topic. Try different words.")


@router.post("/generate")
def generate(payload: ImageRequest, request: Request):
    if payload.style not in STYLES:
        raise HTTPException(400, "Unknown image style.")
    topic = re.sub(r"\s+", " ", payload.topic).strip()
    key = hashlib.sha256(f"{topic.lower()}|{payload.style}".encode()).hexdigest()[:24]
    d = _dir()
    if d:
        for f in d.glob(key + ".*"):
            mime = "image/jpeg" if f.suffix == ".jpg" else "image/png"
            return {"image": f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode(), "cached": True, "model": "cache"}
    _limit(request)
    data, mime, model = _call(_prompt(topic, payload.style))
    if d:
        try:
            (d / (key + (".jpg" if "jpeg" in mime else ".png"))).write_bytes(data)
        except Exception:
            pass
    return {"image": f"data:{mime};base64," + base64.b64encode(data).decode(), "cached": False, "model": model}
