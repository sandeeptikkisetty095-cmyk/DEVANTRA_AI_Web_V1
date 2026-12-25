import os
import re
import json
import urllib.request
import urllib.error
from io import BytesIO
from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

from knowledge_engine import search_knowledge

router = APIRouter()

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

PPTX_MIME = (
    "application/vnd.openxmlformats-officedocument.presentationml.presentation"
)


class PPTRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=200)
    subject: str = Field(default="Electronics and Communication Engineering", max_length=100)
    level: Literal["Diploma", "B.Tech"] = "B.Tech"
    detail: Literal["Brief", "Standard", "Detailed"] = "Standard"
    slide_count: Literal[5, 10, 15, 20] = 10


def _gemini_generate(prompt: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Gemini API is not configured on the server."
        )

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/{GEMINI_MODEL}:generateContent"
    )

    body = json.dumps({
        "contents": [{
            "role": "user",
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 8192,
            "responseMimeType": "application/json"
        }
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))

        parts = result.get("candidates", [{}])[0].get(
            "content", {}
        ).get("parts", [])

        text = "\n".join(
            part.get("text", "") for part in parts
        ).strip()

        if not text:
            raise HTTPException(
                status_code=502,
                detail="Gemini returned an empty presentation."
            )

        return json.loads(text)

    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise HTTPException(
            status_code=502,
            detail=f"Gemini API error: {detail[:400]}"
        )

    except urllib.error.URLError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Gemini."
        )

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Presentation generation timed out."
        )

    except (ValueError, IndexError, KeyError, TypeError):
        raise HTTPException(
            status_code=502,
            detail="Gemini returned an invalid presentation structure. Please try again."
        )


def _add_text(slide, text, x, y, w, h, size, color, bold=False):
    shape = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = Inches(0.08)
    frame.margin_right = Inches(0.08)
    frame.margin_top = Inches(0.05)
    frame.margin_bottom = Inches(0.05)

    paragraph = frame.paragraphs[0]
    paragraph.text = str(text)
    paragraph.font.name = "Aptos"
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = RGBColor(*color)

    return shape


def _new_slide(prs, title, number):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(248, 250, 252)

    bar = slide.shapes.add_shape(
        1, Inches(0), Inches(0), prs.slide_width, Inches(0.16)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGBColor(15, 43, 75)
    bar.line.fill.background()

    _add_text(
        slide, title, 0.65, 0.55, 12.0, 0.8,
        27, (15, 43, 75), True
    )

    _add_text(
        slide, f"DEVANTRA AI  |  Faculty review required  |  {number}",
        0.65, 7.05, 12.0, 0.25,
        9, (100, 116, 139)
    )

    return slide


def _build_presentation(data, request, sources):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Title slide
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(15, 43, 75)

    _add_text(
        slide, "DEVANTRA AI", 0.9, 1.1, 11.5, 0.5,
        20, (45, 212, 191), True
    )
    _add_text(
        slide, data.get("title", request.topic),
        0.9, 2.1, 11.5, 1.5, 34, (255, 255, 255), True
    )
    _add_text(
        slide, data.get("subtitle", request.subject),
        0.95, 3.85, 11.0, 0.7, 19, (203, 213, 225)
    )
    _add_text(
        slide, f"{request.level}  |  {request.subject}",
        0.95, 5.2, 11.0, 0.4, 14, (45, 212, 191)
    )
    _add_text(
        slide, "Generated with AI. Faculty review required.",
        0.95, 6.8, 11.0, 0.3, 10, (203, 213, 225)
    )

    content_slides = data.get("slides", [])

    for index, item in enumerate(content_slides, start=2):
        if not isinstance(item, dict):
            continue

        title = str(item.get("title", "Topic"))[:120]
        slide = _new_slide(prs, title, index)

        bullets = item.get("bullets", [])
        if not isinstance(bullets, list):
            bullets = []

        y = 1.65

        for bullet in bullets[:7]:
            shape = slide.shapes.add_textbox(
                Inches(0.9), Inches(y), Inches(11.5), Inches(0.62)
            )
            frame = shape.text_frame
            frame.word_wrap = True
            paragraph = frame.paragraphs[0]
            paragraph.text = "•  " + str(bullet)[:500]
            paragraph.font.name = "Aptos"
            paragraph.font.size = Pt(18)
            paragraph.font.color.rgb = RGBColor(51, 65, 85)
            y += 0.72

    # References and review slide
    slide = _new_slide(
        prs, "References and faculty review", len(prs.slides) + 1
    )

    if sources:
        y = 1.65
        for source in sources[:8]:
            reference = (
                f"{source.get('source_title') or 'Verified knowledge source'}"
                f" — {source.get('title') or 'Topic'}"
                f" — Page {source.get('source_page') or 'Not specified'}"
            )
            _add_text(
                slide, "•  " + reference,
                0.9, y, 11.5, 0.55, 14, (51, 65, 85)
            )
            y += 0.6
    else:
        _add_text(
            slide,
            "No matching verified knowledge records were found in the DEVANTRA database.",
            0.9, 1.8, 11.5, 0.8, 16, (51, 65, 85)
        )

    _add_text(
        slide,
        "Please verify technical details, equations, examples and syllabus alignment before classroom use.",
        0.9, 5.2, 11.5, 0.9, 16, (15, 43, 75), True
    )

    output = BytesIO()
    prs.save(output)
    output.seek(0)
    return output.getvalue()


@router.post("/api/ppt/generate")
def generate_ppt(payload: PPTRequest):
    knowledge = search_knowledge(payload.topic, limit=15)

    verified = [
        item for item in knowledge
        if str(item.get("verification_status", "")).lower() == "verified"
    ][:8]

    source_context = []

    for item in verified:
        source_context.append({
            "title": item.get("title"),
            "subtopic": item.get("subtopic"),
            "content": str(item.get("content", ""))[:1800],
            "source_title": item.get("source_title"),
            "source_page": item.get("source_page")
        })

    prompt = f"""
You are DEVANTRA AI, an engineering education presentation writer.

Create accurate lecture presentation content.

Subject: {payload.subject}
Topic: {payload.topic}
Academic level: {payload.level}
Detail level: {payload.detail}
Required total slides: {payload.slide_count}

Verified knowledge records from the DEVANTRA database:
{json.dumps(source_context, ensure_ascii=False)}

Rules:
1. Return only valid JSON. No Markdown fences.
2. Use this exact structure:
{{
  "title": "Presentation title",
  "subtitle": "Short subtitle",
  "slides": [
    {{
      "title": "Slide heading",
      "bullets": ["Point one", "Point two", "Point three"]
    }}
  ]
}}
3. Return exactly {payload.slide_count - 2} content slides.
4. Use clear, simple academic English suitable for {payload.level} students.
5. Keep each slide focused and classroom-friendly.
6. Use the verified records as the primary source when relevant.
7. Do not invent textbook references, page numbers, syllabus claims, specifications or experimental results.
8. If verified records do not cover a detail, use established general engineering knowledge cautiously.
9. Include useful explanations, applications and examples where appropriate.
10. Do not create a references list in the content slides. The application adds verified references separately.
11. Do not include unsupported claims or fabricated formulas.
"""

    data = _gemini_generate(prompt)

    if not isinstance(data, dict) or not isinstance(data.get("slides"), list):
        raise HTTPException(
            status_code=502,
            detail="Gemini returned an invalid slide structure."
        )

    expected = payload.slide_count - 2
    if len(data["slides"]) != expected:
        raise HTTPException(
            status_code=502,
            detail="Gemini did not generate the requested number of slides. Please try again."
        )

    file_bytes = _build_presentation(data, payload, verified)

    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]+", "_", payload.topic
    ).strip("_")[:50] or "presentation"

    filename = f"DEVANTRA_{safe_name}.pptx"

    return Response(
        content=file_bytes,
        media_type=PPTX_MIME,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )
