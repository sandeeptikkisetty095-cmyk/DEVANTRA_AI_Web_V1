"""DEVANTRA AI slide studio backend.

  POST /api/slides/outline  {topic, subject?, level, count, detail}  -> {deck, used_library, model}
  POST /api/slides/build    {deck, theme}                           -> .pptx file

The browser is the editor. 'outline' asks Gemini for the slide text; 'build' turns the deck
the teacher edited (text, theme colours, pictures) into a real PowerPoint file.
Needs: python-pptx (already in requirements.txt). Add to app.py with:  python patch_slides.py
"""
import os, re, io, json, time, base64, urllib.request, urllib.error
from collections import defaultdict, deque
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/slides")

PPTX_MIME = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
MAX_SLIDES = 30
MAX_IMAGE_BYTES = 2_500_000
HEX = re.compile(r"^[0-9a-fA-F]{6}$")

_outline_hits = defaultdict(deque)
_build_hits = defaultdict(deque)


def _limit(store, request: Request, per_hour: int, what: str):
    ip = request.client.host if request.client else "x"
    now = time.time()
    q = store[ip]
    while q and q[0] < now - 3600:
        q.popleft()
    if len(q) >= per_hour:
        raise HTTPException(429, f"You can {what} {per_hour} times per hour. Please try again later.")
    q.append(now)


# --------------------------------------------------------------------------- outline
class OutlineRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=300)
    subject: str = Field(default="", max_length=120)
    level: str = Field(default="B.Tech", max_length=20)
    count: int = Field(default=10, ge=4, le=20)
    detail: str = Field(default="Standard", max_length=20)


RULES = (
    "You are DEVANTRA AI, helping an Indian engineering teacher prepare a lecture presentation. "
    "Return ONLY valid JSON, no Markdown fences, in exactly this shape: "
    '{"title": "...", "subtitle": "...", "slides": [{"title": "...", "bullets": ["...", "..."], "notes": "..."}]}. '
    "Each slide has a short heading (max 8 words), 3 to 5 bullets of at most 18 words each, and 'notes' = 2 to 4 sentences "
    "the teacher can say aloud. Plain text only: no Markdown, no HTML, no LaTeX; write formulas in plain text such as "
    "V = I x R or f_c = 1/(2 pi R C). Order the slides as a lesson: why it matters, definition, working or theory, "
    "key formulas, a worked example, applications, summary. "
    "If VERIFIED LIBRARY EXTRACTS are given, follow them first. Never invent textbook names, page numbers or citations. "
    "If unsure of a value, leave it out."
)


def _library(topic, subject):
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
        if body:
            title = str(d.get("title") or d.get("topic") or "").strip()
            parts.append((title + "\n" if title else "") + body[:1500])
    return "\n\n---\n\n".join(parts[:5])


def _gemini_json(system, user):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise HTTPException(503, "The slide maker needs the Gemini key (GEMINI_API_KEY).")
    model = os.getenv("GEMINI_NOTES_MODEL") or os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = json.dumps({
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {"temperature": 0.35, "maxOutputTokens": 8192, "responseMimeType": "application/json"},
    }).encode()
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            res = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise HTTPException(502, f"Gemini error {e.code}. Check the model name and key.")
    except Exception:
        raise HTTPException(504, "The slides took too long to generate. Please try again.")
    text = "\n".join(p.get("text", "") for c in res.get("candidates", [])[:1]
                     for p in c.get("content", {}).get("parts", []) if p.get("text")).strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text).strip()
    if not text:
        raise HTTPException(502, "Gemini did not return any slides. Try rewording the topic.")
    try:
        return json.loads(text), model
    except ValueError:
        raise HTTPException(502, "Gemini returned slides in a wrong format. Please try again.")


def _clean_text(v, n):
    return re.sub(r"\s+", " ", str(v or "")).strip()[:n]


def _clean_deck(data, topic):
    if not isinstance(data, dict) or not isinstance(data.get("slides"), list):
        raise HTTPException(502, "Gemini returned slides in a wrong format. Please try again.")
    slides = []
    for s in data["slides"][:MAX_SLIDES]:
        if not isinstance(s, dict):
            continue
        bullets = s.get("bullets") if isinstance(s.get("bullets"), list) else []
        bullets = [_clean_text(b, 240) for b in bullets if _clean_text(b, 240)][:8]
        title = _clean_text(s.get("title"), 120)
        if not title and not bullets:
            continue
        slides.append({"title": title or "Slide", "bullets": bullets, "notes": _clean_text(s.get("notes"), 1200),
                       "layout": "bullets", "image": None})
    if not slides:
        raise HTTPException(502, "Gemini did not return any usable slides. Please try again.")
    return {"title": _clean_text(data.get("title"), 140) or topic[:140],
            "subtitle": _clean_text(data.get("subtitle"), 200), "slides": slides}


@router.post("/outline")
def outline(payload: OutlineRequest, request: Request):
    _limit(_outline_hits, request, int(os.getenv("SLIDES_PER_HOUR", "15")), "generate a presentation")
    extracts = _library(payload.topic, payload.subject)
    content = max(3, payload.count - 1)  # one slide is the title slide
    user = (f"Topic: {payload.topic}\nSubject: {payload.subject or 'not specified'}\n"
            f"Level: {payload.level} engineering (ECE).\nDetail: {payload.detail}\n"
            f"Make exactly {content} content slides (the title slide is added separately).\n")
    if extracts:
        user += "\nVERIFIED LIBRARY EXTRACTS:\n" + extracts + "\n"
    data, model = _gemini_json(RULES, user)
    return {"deck": _clean_deck(data, payload.topic), "used_library": bool(extracts), "model": model}


# --------------------------------------------------------------------------- build
class ThemeIn(BaseModel):
    bg: str = "F8FAFC"          # content slide background
    ink: str = "1F2937"         # body text
    head: str = "1C4E75"        # slide heading
    accent: str = "2FA0C6"      # bar, bullets
    muted: str = "6B7280"       # footer
    titleBg: str = "061826"     # title slide background
    titleInk: str = "FFFFFF"    # title slide text
    titleSub: str = "BDE5FF"


class SlideIn(BaseModel):
    title: str = Field(default="", max_length=200)
    bullets: List[str] = Field(default_factory=list, max_length=12)
    notes: str = Field(default="", max_length=2000)
    layout: str = "bullets"
    image: Optional[str] = Field(default=None, max_length=4_000_000)  # data URL (png/jpeg)


class DeckIn(BaseModel):
    title: str = Field(default="Presentation", max_length=200)
    subtitle: str = Field(default="", max_length=300)
    author: str = Field(default="", max_length=120)
    slides: List[SlideIn] = Field(default_factory=list, max_length=MAX_SLIDES)


class BuildRequest(BaseModel):
    deck: DeckIn
    theme: ThemeIn = ThemeIn()


def _rgb(h, fallback):
    from pptx.dml.color import RGBColor
    h = (h or "").lstrip("#")
    return RGBColor.from_string((h if HEX.match(h) else fallback).upper())


def _decode_image(data_url):
    if not data_url:
        return None
    m = re.match(r"^data:image/(png|jpeg|jpg);base64,(.+)$", data_url, re.S)
    if not m:
        return None
    try:
        raw = base64.b64decode(m.group(2), validate=False)
    except Exception:
        return None
    if len(raw) > MAX_IMAGE_BYTES:
        return None
    return io.BytesIO(raw)


def _text(slide, text, x, y, w, h, size, color, bold=False, align=None, font="Calibri"):
    from pptx.util import Inches, Pt
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    p = tf.paragraphs[0]
    p.text = text
    if align:
        p.alignment = align
    f = p.font
    f.name, f.size, f.bold, f.color.rgb = font, Pt(size), bold, color
    return box


def _bullets(slide, items, x, y, w, h, color, accent, size):
    """One text box, real bullet points (so the teacher can keep editing in PowerPoint)."""
    from pptx.util import Inches, Pt
    from pptx.oxml.ns import qn
    from lxml import etree
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, t in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = t
        p.space_after = Pt(size * 0.6)
        f = p.font
        f.name, f.size, f.color.rgb = "Calibri", Pt(size), color
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(0.34))))
        pPr.set("indent", str(-int(Inches(0.34))))
        for tag in ("a:buClr", "a:buChar"):
            for old in pPr.findall(qn(tag)):
                pPr.remove(old)
        buClr = etree.SubElement(pPr, qn("a:buClr"))
        etree.SubElement(buClr, qn("a:srgbClr")).set("val", str(accent))
        etree.SubElement(pPr, qn("a:buChar")).set("char", "\u2022")
    return box


def _fit_size(items, width_in):
    """Largest font size at which the bullets fit the box (about 4.9 inches tall)."""
    for size in (30, 28, 26, 24, 22, 20, 18, 16, 14):
        per_line = max(12, int(width_in * 72 / (size * 0.5)))  # average character is about half an em wide
        lines = sum(max(1, -(-len(t) // per_line)) for t in items)
        height = lines * size * 1.2 / 72 + len(items) * size * 0.55 / 72
        if height <= 4.9:
            return size
    return 13


def _picture(slide, stream, x, y, max_w, max_h):
    from pptx.util import Inches
    stream.seek(0)
    pic = slide.shapes.add_picture(stream, Inches(x), Inches(y), width=Inches(max_w))
    if pic.height > Inches(max_h):
        ratio = Inches(max_h) / pic.height
        pic.height = Inches(max_h)
        pic.width = int(pic.width * ratio)
    pic.left = Inches(x) + int((Inches(max_w) - pic.width) / 2)
    pic.top = Inches(y) + int((Inches(max_h) - pic.height) / 2)
    return pic


def _build(req: BuildRequest) -> bytes:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.enum.text import PP_ALIGN
    from pptx.enum.shapes import MSO_SHAPE

    t = req.theme
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    accent = _rgb(t.accent, "2FA0C6")
    accent_hex = str(accent)

    # ----- title slide
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = _rgb(t.titleBg, "061826")
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(2.0), Inches(1.1), Inches(0.09))
    bar.fill.solid(); bar.fill.fore_color.rgb = accent; bar.line.fill.background()
    _text(s, "DEVANTRA AI", 0.85, 1.35, 8, 0.5, 16, accent, True)
    title = req.deck.title or "Presentation"
    tsize = 44 if len(title) <= 70 else 34
    t_lines = min(3, -(-len(title) // int(11.5 * 72 / (tsize * 0.52))))
    _text(s, title, 0.85, 2.3, 11.5, 0.2 + t_lines * tsize * 1.2 / 72, tsize, _rgb(t.titleInk, "FFFFFF"), True)
    if req.deck.subtitle:
        _text(s, req.deck.subtitle, 0.9, 2.55 + t_lines * tsize * 1.2 / 72, 11, 0.9, 20, _rgb(t.titleSub, "BDE5FF"))
    if req.deck.author:
        _text(s, req.deck.author, 0.9, 6.35, 11, 0.5, 15, _rgb(t.titleSub, "BDE5FF"))
    _notes(s, "")

    # ----- content slides
    for n, sl in enumerate(req.deck.slides, start=2):
        s = prs.slides.add_slide(blank)
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = _rgb(t.bg, "F8FAFC")
        top = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.14))
        top.fill.solid(); top.fill.fore_color.rgb = accent; top.line.fill.background()
        _text(s, sl.title or "Slide", 0.7, 0.45, 12, 1.0, 30, _rgb(t.head, "1C4E75"), True)
        ul = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.42), Inches(0.9), Inches(0.06))
        ul.fill.solid(); ul.fill.fore_color.rgb = accent; ul.line.fill.background()

        img = _decode_image(sl.image)
        items = [b.strip() for b in sl.bullets if b and b.strip()][:10]
        full = img is not None and (sl.layout == "image" or not items)
        split = img is not None and not full
        if full:
            _picture(s, img, 1.2, 1.7, 10.9, 4.9)
        elif split:
            body_w = 6.6
            if items:
                _bullets(s, items, 0.7, 1.75, body_w, 5.0, _rgb(t.ink, "1F2937"), accent_hex, _fit_size(items, body_w))
            card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.6), Inches(1.75), Inches(5.0), Inches(4.7))
            card.fill.solid(); card.fill.fore_color.rgb = _rgb("FFFFFF", "FFFFFF")
            card.line.color.rgb = _rgb("D5DCE4", "D5DCE4"); card.adjustments[0] = 0.04
            _picture(s, img, 7.75, 1.9, 4.7, 4.4)
        elif items:
            _bullets(s, items, 0.7, 1.75, 11.9, 5.0, _rgb(t.ink, "1F2937"), accent_hex, _fit_size(items, 11.9))

        _text(s, f"DEVANTRA AI   |   {n}", 0.7, 7.02, 8, 0.3, 10, _rgb(t.muted, "6B7280"))
        _notes(s, sl.notes)

    out = io.BytesIO()
    prs.save(out)
    return out.getvalue()


def _notes(slide, text):
    if text:
        slide.notes_slide.notes_text_frame.text = text


@router.post("/build")
def build(payload: BuildRequest, request: Request):
    _limit(_build_hits, request, int(os.getenv("SLIDES_BUILD_PER_HOUR", "60")), "download a presentation")
    if not payload.deck.slides:
        raise HTTPException(400, "Add at least one slide first.")
    try:
        data = _build(payload)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(500, "Could not build the PowerPoint file. Please try again.")
    name = re.sub(r"[^A-Za-z0-9_-]+", "_", payload.deck.title).strip("_")[:50] or "presentation"
    return Response(content=data, media_type=PPTX_MIME,
                    headers={"Content-Disposition": f'attachment; filename="DEVANTRA_{name}.pptx"'})
