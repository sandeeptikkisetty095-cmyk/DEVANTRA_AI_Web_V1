"""DEVANTRA AI notes generator.

  POST /api/notes/generate   {topic, subject?, kind, level}  ->  {markdown, used_library, model}

Uses the verified Subject Library (when it has matching records) and Gemini.
Add to app.py with:  python patch_notes.py
"""
import os, time, json, urllib.request, urllib.error
from collections import defaultdict, deque
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/notes")

KINDS = {
    "notes": "Concise study notes: definition, key ideas, important formulas, one solved example, common mistakes.",
    "detailed": "Detailed chapter notes: introduction, theory step by step with derivations, labelled sections, two solved numericals, applications, summary.",
    "revision": "A one-page revision sheet: bullet points only, all formulas, a quick comparison table, last-minute exam tips.",
    "worksheet": "A practice worksheet: 5 short questions, 3 numericals and 2 descriptive questions, then a separate ANSWER KEY with worked solutions.",
    "viva": "Viva / interview preparation: 15 likely questions each with a short, correct answer.",
}

RULES = (
    "You are DEVANTRA AI, helping an Indian engineering teacher prepare teaching material. "
    "Write clear, correct, exam-ready Markdown for the requested document. Use '#' for the title, '##' for sections. "
    "Write equations as \\( ... \\) inline and \\[ ... \\] for display; never use dollar signs. "
    "Use tables only where they help (comparisons). Keep paragraphs compact. "
    "If VERIFIED LIBRARY EXTRACTS are supplied, treat them as the primary source and follow them. "
    "Anything you add beyond them must be standard textbook knowledge; if you are unsure of a value, say so instead of guessing. "
    "Never invent textbook names, page numbers, chapter numbers or citations. "
    "Do not include images, links or HTML. End with a short line: 'Check against your prescribed textbook before use.'"
)

_hits = defaultdict(deque)


class NotesRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=300)
    subject: str = Field(default="", max_length=120)
    kind: str = "notes"
    level: str = "B.Tech"


def _limit(request: Request):
    per_hour = int(os.getenv("NOTES_PER_HOUR", "20"))
    ip = request.client.host if request.client else "x"
    now = time.time()
    q = _hits[ip]
    while q and q[0] < now - 3600:
        q.popleft()
    if len(q) >= per_hour:
        raise HTTPException(429, f"You can generate {per_hour} documents per hour. Please try again later.")
    q.append(now)


def _library(topic, subject):
    """Verified records from the library, as plain text. Never raises."""
    try:
        from knowledge_engine import search_knowledge
        results = search_knowledge((subject + " " + topic).strip(), limit=6)
    except Exception:
        return ""
    parts = []
    for r in results or []:
        d = r if isinstance(r, dict) else getattr(r, "__dict__", {})
        if str(d.get("verification_status", "verified")).lower() != "verified":
            continue
        body = str(d.get("content") or d.get("answer") or d.get("text") or "").strip()
        if not body:
            continue
        title = str(d.get("title") or d.get("topic") or "").strip()
        parts.append((title + "\n" if title else "") + body[:1800])
    return "\n\n---\n\n".join(parts[:5])


def _gemini(system, user):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise HTTPException(503, "The notes generator needs the Gemini key (GEMINI_API_KEY).")
    model = os.getenv("GEMINI_NOTES_MODEL") or os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = json.dumps({
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {"temperature": 0.3, "maxOutputTokens": 8192},
    }).encode()
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            res = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise HTTPException(502, f"Gemini error {e.code}. Check the model name and key.")
    except Exception:
        raise HTTPException(504, "The notes took too long to generate. Please try again.")
    cands = res.get("candidates", [])
    text = "\n".join(p.get("text", "") for c in cands[:1]
                     for p in c.get("content", {}).get("parts", []) if p.get("text")).strip()
    if not text:
        raise HTTPException(502, "Gemini did not return any text. Try rewording the topic.")
    return text, model


@router.post("/generate")
def generate(payload: NotesRequest, request: Request):
    if payload.kind not in KINDS:
        raise HTTPException(400, "Unknown document type.")
    _limit(request)
    extracts = _library(payload.topic, payload.subject)
    user = (
        f"Document type: {KINDS[payload.kind]}\n"
        f"Level: {payload.level} engineering (ECE).\n"
        f"Subject: {payload.subject or 'not specified'}\n"
        f"Topic: {payload.topic}\n"
    )
    if extracts:
        user += "\nVERIFIED LIBRARY EXTRACTS:\n" + extracts + "\n"
    text, model = _gemini(RULES, user)
    return {"markdown": text, "used_library": bool(extracts), "model": model}

