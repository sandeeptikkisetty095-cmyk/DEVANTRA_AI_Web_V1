"""DEVANTRA video Q&A: answer questions about a public YouTube video using Gemini."""
import os, re, json, urllib.request, urllib.error
from typing import List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/video")

YT = re.compile(
    r"https?://(?:www\.|m\.)?(?:youtube\.com/(?:watch\?[^\s]*v=|shorts/|live/)|youtu\.be/)[\w-]{11}[^\s]*",
    re.I)

RULES = (
    "You are DEVANTRA AI helping an engineering teacher with a video they shared. "
    "Answer ONLY from what the video shows and says. Start the answer with "
    "'From the video:'. Mention approximate timestamps (mm:ss) when useful. "
    "If the video does not cover the question, say so clearly; you may then add a short "
    "section headed 'Additional explanation (not from the video)'. "
    "Write equations as \\( ... \\) inline and \\[ ... \\] for display. Keep paragraphs compact."
)


class Msg(BaseModel):
    role: str
    content: str


class VideoRequest(BaseModel):
    messages: List[Msg]


def find_url(messages):
    for m in reversed(messages):
        if m.role == "user":
            hit = YT.search(m.content)
            if hit:
                return hit.group(0).rstrip(").,;")
    return None


def call_gemini(video_url, messages):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise HTTPException(503, "Video questions need the Gemini key (GEMINI_API_KEY).")
    model = os.getenv("GEMINI_VIDEO_MODEL", "gemini-3.5-flash-lite")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    contents = []
    attached = False
    for m in messages:
        role = "model" if m.role == "assistant" else "user"
        text = YT.sub("", m.content).strip() or "Summarise this video."
        parts = [{"text": text}]
        if role == "user" and not attached:
            parts.insert(0, {"fileData": {"fileUri": video_url}})
            attached = True
        contents.append({"role": role, "parts": parts})
    body = json.dumps({
        "systemInstruction": {"parts": [{"text": RULES}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.3, "maxOutputTokens": 4096},
    }).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=170) as r:
            res = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="ignore")[:300]
        if e.code in (400, 403):
            raise HTTPException(422, "Gemini could not open this video. It must be a public YouTube "
                                     "video (not private or unlisted). " + detail)
        raise HTTPException(502, f"Gemini error {e.code}")
    except Exception:
        raise HTTPException(504, "The video took too long to process. Try a shorter video.")
    cands = res.get("candidates", [])
    text = "\n".join(p.get("text", "") for c in cands[:1]
                     for p in c.get("content", {}).get("parts", []) if p.get("text")).strip()
    if not text:
        raise HTTPException(502, "Gemini did not return an answer for this video.")
    return text


@router.post("/ask")
def ask(payload: VideoRequest):
    url = find_url(payload.messages)
    if not url:
        raise HTTPException(400, "No public YouTube link found in the conversation.")
    return {"answer": call_gemini(url, payload.messages), "provider": "gemini-video", "video": url}
