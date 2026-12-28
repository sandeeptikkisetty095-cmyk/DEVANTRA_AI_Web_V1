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
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR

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
    theme: Literal["Modern Academic", "Dark Tech", "Infographic", "Engineering Blueprint"] = "Modern Academic"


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


def _theme_palette(theme):
    themes = {
        "Modern Academic": {
            "background": (248, 250, 252),
            "bar": (15, 43, 75),
            "title": (15, 43, 75),
            "accent": (13, 148, 136),
            "footer": (100, 116, 139),
            "text": (51, 65, 85),
            "card": (255, 255, 255)
        },
        "Dark Tech": {
            "background": (11, 18, 32),
            "bar": (34, 211, 238),
            "title": (241, 245, 249),
            "accent": (34, 211, 238),
            "footer": (148, 163, 184),
            "text": (226, 232, 240),
            "card": (30, 41, 59)
        },
        "Infographic": {
            "background": (255, 251, 235),
            "bar": (124, 58, 237),
            "title": (55, 48, 163),
            "accent": (234, 88, 12),
            "footer": (120, 113, 108),
            "text": (68, 64, 60),
            "card": (255, 255, 255)
        },
        "Engineering Blueprint": {
            "background": (12, 42, 74),
            "bar": (56, 189, 248),
            "title": (224, 242, 254),
            "accent": (125, 211, 252),
            "footer": (186, 230, 253),
            "text": (219, 234, 254),
            "card": (17, 58, 94)
        }
    }
    return themes.get(theme, themes["Modern Academic"])


def _new_slide(prs, title, number, theme="Modern Academic"):
    palette = _theme_palette(theme)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(
        *palette["background"]
    )

    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        prs.slide_width, Inches(0.16)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGBColor(*palette["bar"])
    bar.line.fill.background()

    _add_text(
        slide, title, 0.65, 0.55, 12.0, 0.8,
        27, palette["title"], True
    )

    _add_text(
        slide,
        f"DEVANTRA PPT STUDIO  |  Faculty review required  |  {number}",
        0.65, 7.05, 12.0, 0.25,
        9, palette["footer"]
    )

    return slide

def _build_presentation(data, request, sources):
    def add_card(*args, **kwargs):
        palette = _theme_palette(request.theme)
        kwargs["theme"] = request.theme
        kwargs["accent"] = palette["accent"]
        return _add_card(*args, **kwargs)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    def text_value(value, limit=900):
        if value is None:
            return ""
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        return str(value).strip()[:limit]

    def list_value(value):
        if isinstance(value, list):
            return [text_value(item, 350) for item in value if item is not None]
        if isinstance(value, dict):
            return [f"{key}: {text_value(item, 250)}" for key, item in value.items()]
        if value:
            return [text_value(value, 500)]
        return []

    # Theme-aware professional title slide
    palette = _theme_palette(request.theme)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(*palette["background"])

    # Theme accent strip
    side_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        Inches(0.20), prs.slide_height
    )
    side_bar.fill.solid()
    side_bar.fill.fore_color.rgb = RGBColor(*palette["accent"])
    side_bar.line.fill.background()

    top_bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0.20), Inches(0),
        prs.slide_width - Inches(0.20), Inches(0.14)
    )
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = RGBColor(*palette["bar"])
    top_bar.line.fill.background()

    _add_text(
        slide, "DEVANTRA PPT STUDIO",
        0.95, 1.0, 11.0, 0.45,
        17, palette["accent"], True
    )

    _add_text(
        slide, text_value(data.get("title") or request.topic, 150),
        0.95, 2.0, 11.2, 1.5,
        36, palette["title"], True
    )

    _add_text(
        slide, text_value(data.get("subtitle") or request.subject, 250),
        1.0, 3.75, 10.8, 0.8,
        19, palette["text"]
    )

    # Presentation information card
    info_card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.95), Inches(5.05),
        Inches(8.2), Inches(0.75)
    )
    info_card.fill.solid()
    info_card.fill.fore_color.rgb = RGBColor(*palette["card"])
    info_card.line.color.rgb = RGBColor(*palette["accent"])

    _add_text(
        slide, f"{request.level}  |  {request.subject}",
        1.15, 5.22, 7.8, 0.35,
        14, palette["title"], True
    )

    _add_text(
        slide,
        "AI-generated teaching material | Faculty review required",
        0.95, 6.8, 11.0, 0.3,
        10, palette["footer"]
    )
    content_slides = data.get("slides", [])

    for index, item in enumerate(content_slides, start=2):
        if not isinstance(item, dict):
            item = {
                "title": "Topic explanation",
                "layout": "concept",
                "explanation": text_value(item),
                "bullets": []
            }

        title = text_value(item.get("title") or "Topic", 120)
        layout = text_value(item.get("layout") or "concept", 40).lower()
        explanation = text_value(item.get("explanation"), 1100)
        bullets = list_value(item.get("bullets"))[:7]
        steps = list_value(item.get("steps"))[:7]
        components = item.get("components", [])
        equation = item.get("equation")
        example = item.get("example")
        diagram = item.get("diagram")

        if not isinstance(components, list):
            components = []
        components = [
            component for component in components
            if isinstance(component, dict)
        ][:4]

        if not isinstance(equation, dict):
            equation = None
        if not isinstance(example, dict):
            example = None
        if not isinstance(diagram, dict):
            diagram = None

        slide = _new_slide(prs, title, index, request.theme)

        # Editable diagram slides
        diagram_type = text_value(
            diagram.get("type", "") if diagram else "", 30
        ).lower()

        if diagram and diagram_type == "block":
            rendered = _add_block_diagram(slide, diagram, request.theme)

            if rendered:
                if explanation:
                    _add_text(
                        slide, explanation,
                        0.9, 2.05, 11.5, 0.45,
                        11, (51, 65, 85)
                    )
                if bullets:
                    _add_bullet_list(
                        slide, bullets[:3],
                        0.9, 6.05, 11.5, 0.7, 11
                    )
                continue

        if diagram and diagram_type == "circuit":
            template = text_value(diagram.get("template", ""), 40).lower()

            if template in ("voltage_divider", "rc_low_pass"):
                rendered = _add_circuit_diagram(slide, diagram, request.theme)

                if rendered:
                    if explanation:
                        _add_text(
                            slide, explanation,
                            0.9, 1.95, 11.5, 0.4,
                            11, (51, 65, 85)
                        )
                    continue

        # Worked numerical or practical example
        if layout == "worked_example" and example:
            problem = text_value(
                example.get("problem") or explanation, 800
            )
            solution_steps = list_value(
                example.get("steps") or steps
            )[:6]
            answer = text_value(example.get("answer"), 500)

            add_card(
                slide, "PROBLEM / GIVEN DATA",
                problem or "Study the problem and identify the known values.",
                0.85, 1.5, 11.6, 0.95
            )

            _add_text(
                slide, "SOLUTION STEPS",
                0.95, 2.75, 7.0, 0.35,
                13, (13, 148, 136), True
            )
            _add_bullet_list(
                slide, solution_steps or bullets,
                0.9, 3.15, 7.2, 3.15, 14
            )

            add_card(
                slide, "FINAL ANSWER",
                answer or "Verify the result using the stated assumptions.",
                8.35, 2.9, 3.85, 1.55
            )

            if equation:
                add_card(
                    slide, "FORMULA USED",
                    text_value(equation.get("formula"), 250),
                    8.35, 4.75, 3.85, 1.2,
                    accent=(15, 43, 75)
                )

            continue

        # Equation and formula explanation slides
        if layout == "equation" and equation:
            formula = text_value(equation.get("formula"), 300)
            meaning = text_value(equation.get("meaning"), 500)
            variables = list_value(equation.get("variables"))

            add_card(
                slide, "CONCEPT",
                explanation or "Understand the relationship represented by this equation.",
                0.85, 1.5, 11.6, 1.0
            )

            _add_text(
                slide, formula,
                0.95, 2.75, 11.4, 0.8,
                27, (15, 43, 75), True
            )

            add_card(
                slide, "WHAT THE EQUATION MEANS",
                meaning or "This equation describes the relationship between its variables.",
                0.9, 3.8, 5.45, 1.5
            )

            add_card(
                slide, "VARIABLES",
                "\n".join(variables) or "Refer to the equation above.",
                6.6, 3.8, 5.7, 1.5
            )

            if bullets:
                _add_bullet_list(
                    slide, bullets[:3],
                    0.95, 5.55, 11.3, 1.15, 12
                )

            continue

        # Comparison slides
        if layout == "comparison" and len(bullets) >= 2:
            midpoint = (len(bullets) + 1) // 2

            add_card(
                slide, "FIRST METHOD / CONCEPT",
                "\n".join(bullets[:midpoint]),
                0.9, 1.75, 5.5, 3.9
            )

            add_card(
                slide, "SECOND METHOD / CONCEPT",
                "\n".join(bullets[midpoint:]),
                6.85, 1.75, 5.5, 3.9
            )

            if explanation:
                _add_text(
                    slide, explanation,
                    1.0, 5.95, 11.2, 0.8,
                    13, (51, 65, 85)
                )

            continue

        # General concept, working principle and summary slides
        heading = "KEY IDEA" if layout != "summary" else "LECTURE SUMMARY"

        add_card(
            slide, heading,
            explanation or "Key information about " + title + ".",
            0.85, 1.5, 11.6, 1.2
        )

        if components:
            _add_text(
                slide, "IMPORTANT POINTS",
                0.95, 2.95, 5.4, 0.3,
                12, (13, 148, 136), True
            )

            _add_bullet_list(
                slide, bullets or steps,
                0.9, 3.3, 5.45, 2.8, 13
            )

            _add_text(
                slide, "COMPONENTS AND THEIR FUNCTIONS",
                6.75, 2.95, 5.5, 0.3,
                12, (13, 148, 136), True
            )

            for component_index, component in enumerate(components):
                name = text_value(component.get("name") or "Component", 80)
                function = text_value(component.get("function"), 220)

                add_card(
                    slide, name, function,
                    6.75, 3.3 + component_index * 0.78,
                    5.5, 0.7,
                    accent=(15, 43, 75)
                )

        elif steps:
            _add_text(
                slide, "HOW IT WORKS",
                0.95, 2.95, 5.4, 0.3,
                12, (13, 148, 136), True
            )
            _add_bullet_list(
                slide, steps,
                0.9, 3.3, 5.45, 2.8, 13
            )

            _add_text(
                slide, "IMPORTANT POINTS",
                6.75, 2.95, 5.4, 0.3,
                12, (13, 148, 136), True
            )
            _add_bullet_list(
                slide, bullets,
                6.7, 3.3, 5.55, 2.8, 13
            )

        else:
            _add_bullet_list(
                slide, bullets or steps,
                0.95, 3.1, 11.4, 2.9, 15
            )

        if equation:
            formula = text_value(equation.get("formula"), 280)
            if formula:
                _add_text(
                    slide, "KEY FORMULA: " + formula,
                    0.95, 6.35, 11.3, 0.4,
                    13, (15, 43, 75), True
                )

    # Verified references and faculty review slide
    slide = _new_slide(
        prs, "References and faculty review", len(prs.slides) + 1
    )

    if sources:
        y = 1.6
        for source in sources[:8]:
            reference = (
                f"{source.get('source_title') or 'Verified knowledge source'}"
                f" — {source.get('title') or 'Topic'}"
                f" — Page {source.get('source_page') or 'Not specified'}"
            )
            _add_text(
                slide, "•  " + reference,
                0.9, y, 11.5, 0.55, 13, (51, 65, 85)
            )
            y += 0.58
    else:
        _add_text(
            slide,
            "No matching verified knowledge records were found in the DEVANTRA database.",
            0.9, 1.8, 11.5, 0.8, 16, (51, 65, 85)
        )

    _add_text(
        slide,
        "Please verify technical details, equations, examples, diagrams and syllabus alignment before classroom use.",
        0.9, 5.5, 11.5, 0.9, 15, (15, 43, 75), True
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
You are DEVANTRA AI, an expert engineering educator and presentation designer.

Create a professional, technically accurate classroom presentation.

SUBJECT: {payload.subject}
TOPIC: {payload.topic}
ACADEMIC LEVEL: {payload.level}
DETAIL LEVEL: {payload.detail}
REQUIRED CONTENT SLIDES: {payload.slide_count - 2}

VERIFIED KNOWLEDGE:
{json.dumps(source_context, ensure_ascii=False)}

RETURN ONLY VALID JSON. No Markdown fences or commentary.

The top-level JSON must contain:
- title: presentation title
- subtitle: short academic description
- slides: array of content slide objects

Return exactly {payload.slide_count - 2} content slides.

Every slide object must contain these fields:
- title: string
- layout: one of concept, block_diagram, circuit, worked_example, equation, comparison, summary
- explanation: detailed but clear explanation
- bullets: array of 2 to 4 important points
- components: array of objects containing name and function
- steps: array of ordered working steps
- equation: object containing formula, meaning and variables, or null
- example: object containing problem, steps and answer, or null
- diagram: object containing diagram instructions, or null

TEACHING REQUIREMENTS:
1. Explain what the concept or component is.
2. Explain why it is needed and where it is used.
3. Explain how it works, step by step.
4. Explain important components and their individual functions.
5. Include relevant examples and applications.
6. Include correct equations, define every variable and explain their meaning.
7. Include at least one useful worked example when the topic supports numerical or practical problems.
8. Use an appropriate slide layout for each subject.
9. Avoid overcrowding slides. Divide complex explanations across slides.
10. Use clear academic English appropriate to {payload.level}.
11. Detailed mode should contain substantially more explanation than Brief mode.

DIAGRAM REQUIREMENTS:
1. Use block_diagram layout for system architecture and signal-flow explanations.
2. A block diagram object must have type "block", a blocks array and a caption.
3. Each block must contain label and detail.
4. Use no more than five blocks in one diagram.
5. Use circuit layout only when a supported circuit template is genuinely relevant.
6. Supported circuit templates are exactly "voltage_divider" and "rc_low_pass".
7. A circuit diagram object must have type "circuit", template and caption.
8. Do not invent arbitrary circuit connections or unsupported circuit symbols.
9. If no supported circuit template is suitable, use a block diagram or set diagram to null.
10. Never claim that a diagram represents a circuit that it does not actually represent.

LAYOUT GUIDANCE:
- concept: introduce and explain an important concept.
- block_diagram: explain a system using its blocks and signal flow.
- circuit: explain a supported electrical circuit.
- worked_example: present a problem, solution steps and answer.
- equation: explain a formula, its variables and its application.
- comparison: compare related concepts or methods.
- summary: consolidate the important learning points.

SOURCE AND ACCURACY RULES:
1. Use verified DEVANTRA knowledge records as the primary source where relevant.
2. General engineering knowledge may supplement missing information.
3. Never invent textbook references, page numbers, specifications or experimental results.
4. Never fabricate formulas or numerical answers.
5. Distinguish assumptions from established facts.
6. Do not create a references list in content slides. The application adds verified references separately.
7. Prioritize technical correctness over decorative content.

Return the JSON with all required slide fields. Use empty arrays or null for fields that are not relevant.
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


def _add_card(
    slide, heading, body, x, y, w, h,
    accent=None, theme="Modern Academic"
):
    palette = _theme_palette(theme)

    if accent is None:
        accent = palette["accent"]

    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(*palette["card"])
    shape.line.color.rgb = RGBColor(*palette["accent"])
    shape.line.width = Pt(0.8)

    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.18)
    frame.margin_right = Inches(0.18)
    frame.margin_top = Inches(0.12)
    frame.margin_bottom = Inches(0.10)

    title = frame.paragraphs[0]
    title.text = str(heading)[:100]
    title.font.name = "Aptos Display"
    title.font.size = Pt(15)
    title.font.bold = True
    title.font.color.rgb = RGBColor(*accent)
    title.space_after = Pt(8)

    if body:
        paragraph = frame.add_paragraph()
        paragraph.text = str(body)[:700]
        paragraph.font.name = "Aptos"
        paragraph.font.size = Pt(12)
        paragraph.font.color.rgb = RGBColor(*palette["text"])
        paragraph.space_after = Pt(4)

    return shape

def _add_bullet_list(slide, items, x, y, w, h, size=15):
    textbox = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    frame = textbox.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.08)
    frame.margin_right = Inches(0.08)
    frame.margin_top = Inches(0.04)
    frame.margin_bottom = Inches(0.04)

    for index, item in enumerate(items[:7]):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = "•  " + str(item)[:350]
        paragraph.font.name = "Aptos"
        paragraph.font.size = Pt(size)
        paragraph.font.color.rgb = RGBColor(51, 65, 85)
        paragraph.space_after = Pt(10)

    return textbox


def _add_block_diagram(slide, diagram, theme="Modern Academic"):
    if not isinstance(diagram, dict):
        return False

    palette = _theme_palette(theme)
    raw_blocks = diagram.get("blocks", [])

    if not isinstance(raw_blocks, list):
        return False

    blocks = []

    for item in raw_blocks[:5]:
        if isinstance(item, dict):
            label = str(item.get("label", "Block"))[:55]
            detail = str(item.get("detail", ""))[:150]
        else:
            label = str(item)[:55]
            detail = ""

        if label.strip():
            blocks.append((label, detail))

    if not blocks:
        return False

    count = len(blocks)
    arrow_space = 0.58
    total_width = min(11.75, count * 2.5 + (count - 1) * arrow_space)
    box_width = (total_width - (count - 1) * arrow_space) / count
    start_x = (13.333 - total_width) / 2
    box_y = 2.65
    box_height = 2.0

    _add_text(
        slide, "SYSTEM BLOCK DIAGRAM",
        0.8, 1.65, 11.7, 0.35,
        12, palette["accent"], True
    )

    for index, (label, detail) in enumerate(blocks):
        x = start_x + index * (box_width + arrow_space)

        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x), Inches(box_y),
            Inches(box_width), Inches(box_height)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(*palette["card"])
        shape.line.color.rgb = RGBColor(*palette["accent"])
        shape.line.width = Pt(1.8)

        frame = shape.text_frame
        frame.clear()
        frame.word_wrap = True
        frame.margin_left = Inches(0.10)
        frame.margin_right = Inches(0.10)
        frame.margin_top = Inches(0.20)
        frame.margin_bottom = Inches(0.10)

        heading = frame.paragraphs[0]
        heading.text = label
        heading.font.name = "Aptos Display"
        heading.font.size = Pt(13 if count <= 4 else 11)
        heading.font.bold = True
        heading.font.color.rgb = RGBColor(*palette["title"])
        heading.alignment = PP_ALIGN.CENTER

        if detail:
            paragraph = frame.add_paragraph()
            paragraph.text = detail
            paragraph.font.name = "Aptos"
            paragraph.font.size = Pt(10)
            paragraph.font.color.rgb = RGBColor(*palette["text"])
            paragraph.alignment = PP_ALIGN.CENTER
            paragraph.space_before = Pt(8)

        if index < count - 1:
            arrow_x = x + box_width + 0.07
            arrow = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                Inches(arrow_x), Inches(3.42),
                Inches(0.43), Inches(0.30)
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = RGBColor(*palette["accent"])
            arrow.line.fill.background()

    caption = str(diagram.get("caption", ""))[:300]
    if caption:
        _add_text(
            slide, caption,
            1.0, 5.15, 11.3, 0.9,
            14, palette["text"]
        )

    return True

def _circuit_wire(slide, x1, y1, x2, y2, color):
    wire = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT,
        Inches(x1), Inches(y1),
        Inches(x2), Inches(y2)
    )
    wire.line.color.rgb = RGBColor(*color)
    wire.line.width = Pt(1.8)
    return wire


def _circuit_resistor(slide, x, y, w, h, label, palette):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(*palette["card"])
    shape.line.color.rgb = RGBColor(*palette["accent"])
    shape.line.width = Pt(2)

    _add_text(
        slide, label,
        x - 0.1, y - 0.42, w + 0.2, 0.3,
        12, palette["title"], True
    )
    return shape


def _add_circuit_diagram(
    slide, diagram, theme="Modern Academic"
):
    if not isinstance(diagram, dict):
        return False

    palette = _theme_palette(theme)
    wire_color = palette["text"]
    accent = palette["accent"]
    title_color = palette["title"]

    template = str(
        diagram.get("template", "")
    ).lower().strip()

    _add_text(
        slide, "CIRCUIT SCHEMATIC",
        0.8, 1.55, 11.7, 0.35,
        12, accent, True
    )

    if template == "voltage_divider":
        x = 6.0
        middle = 3.85

        _circuit_wire(slide, x, 2.25, x, 2.65, wire_color)
        _circuit_resistor(
            slide, x - 0.38, 2.65, 0.76, 0.75, "R1", palette
        )
        _circuit_wire(slide, x, 3.40, x, middle, wire_color)

        node = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(x - 0.06), Inches(middle - 0.06),
            Inches(0.12), Inches(0.12)
        )
        node.fill.solid()
        node.fill.fore_color.rgb = RGBColor(*accent)
        node.line.fill.background()

        _circuit_wire(
            slide, x, middle, x + 1.5, middle, wire_color
        )
        _add_text(
            slide, "Vout",
            x + 1.55, middle - 0.18, 1.0, 0.35,
            14, accent, True
        )

        _circuit_wire(slide, x, middle, x, 4.20, wire_color)
        _circuit_resistor(
            slide, x - 0.38, 4.20, 0.76, 0.75, "R2", palette
        )
        _circuit_wire(slide, x, 4.95, x, 5.30, wire_color)

        _circuit_wire(
            slide, x - 0.45, 5.30, x + 0.45, 5.30, wire_color
        )
        _circuit_wire(
            slide, x - 0.30, 5.40, x + 0.30, 5.40, wire_color
        )
        _circuit_wire(
            slide, x - 0.14, 5.50, x + 0.14, 5.50, wire_color
        )

        _add_text(
            slide, "VCC",
            x - 0.45, 1.85, 0.9, 0.3,
            13, title_color, True
        )
        _add_text(
            slide, "GND",
            x - 0.45, 5.55, 0.9, 0.3,
            11, palette["footer"]
        )

    elif template == "rc_low_pass":
        y = 3.65
        resistor_left = 3.6
        resistor_right = 5.2
        capacitor_x = 7.5

        _add_text(
            slide, "Vin",
            0.85, y - 0.2, 0.8, 0.35,
            14, title_color, True
        )

        _circuit_wire(
            slide, 1.65, y, resistor_left, y, wire_color
        )

        _circuit_resistor(
            slide, resistor_left, y - 0.24,
            1.6, 0.48, "R", palette
        )

        _circuit_wire(
            slide, resistor_right, y, 8.9, y, wire_color
        )

        node = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(capacitor_x - 0.06), Inches(y - 0.06),
            Inches(0.12), Inches(0.12)
        )
        node.fill.solid()
        node.fill.fore_color.rgb = RGBColor(*accent)
        node.line.fill.background()

        _circuit_wire(
            slide, capacitor_x, y, capacitor_x, 4.35, wire_color
        )
        _circuit_wire(
            slide, capacitor_x - 0.35, 4.35,
            capacitor_x + 0.35, 4.35, accent
        )
        _circuit_wire(
            slide, capacitor_x - 0.35, 4.55,
            capacitor_x + 0.35, 4.55, accent
        )
        _circuit_wire(
            slide, capacitor_x, 4.55, capacitor_x, 5.20, wire_color
        )

        _circuit_wire(
            slide, capacitor_x - 0.45, 5.20,
            capacitor_x + 0.45, 5.20, wire_color
        )
        _circuit_wire(
            slide, capacitor_x - 0.30, 5.30,
            capacitor_x + 0.30, 5.30, wire_color
        )
        _circuit_wire(
            slide, capacitor_x - 0.14, 5.40,
            capacitor_x + 0.14, 5.40, wire_color
        )

        _add_text(
            slide, "C",
            capacitor_x + 0.45, 4.27, 0.5, 0.3,
            13, title_color, True
        )
        _add_text(
            slide, "Vout",
            9.0, y - 0.2, 1.0, 0.35,
            14, accent, True
        )
        _add_text(
            slide, "GND",
            capacitor_x - 0.45, 5.48, 0.9, 0.3,
            11, palette["footer"]
        )

    else:
        return False

    caption = str(diagram.get("caption", ""))[:250]
    if caption:
        _add_text(
            slide, caption,
            1.0, 6.0, 11.3, 0.55,
            12, palette["text"]
        )

    return True
@router.post("/api/ppt/outline")
def generate_ppt_outline(payload: PPTRequest):
    knowledge = search_knowledge(payload.topic, limit=15)

    verified = [
        item for item in knowledge
        if str(item.get("verification_status", "")).lower() == "verified"
    ][:8]

    source_context = [
        {
            "title": item.get("title"),
            "content": str(item.get("content", ""))[:1500],
            "source_title": item.get("source_title"),
            "source_page": item.get("source_page")
        }
        for item in verified
    ]

    expected = payload.slide_count - 2

    prompt = f"""
You are DEVANTRA AI, an expert engineering educator.

Create a professional classroom presentation outline.

SUBJECT: {payload.subject}
TOPIC: {payload.topic}
ACADEMIC LEVEL: {payload.level}
DETAIL LEVEL: {payload.detail}
NUMBER OF CONTENT SLIDES: {expected}

VERIFIED DEVANTRA KNOWLEDGE:
{json.dumps(source_context, ensure_ascii=False)}

Return ONLY valid JSON with:
- title: presentation title
- subtitle: academic description
- slides: array containing exactly {expected} objects.

Each slide object must contain:
- title: concise slide heading
- purpose: what the slide teaches
- key_points: array of 2 to 4 important points
- layout: one of concept, block_diagram, circuit, worked_example, equation, comparison, summary

TEACHING RULES:
1. Organize slides in a logical teaching sequence.
2. Start with fundamentals and progress toward applications.
3. Include relevant ECE examples and equations.
4. Include a worked example when technically appropriate.
5. Avoid repeating the same information.
6. Use clear academic English suitable for {payload.level}.
7. Do not invent textbook references or page numbers.
8. Keep every slide focused on one teaching objective.

Return exactly {expected} content slides.
"""

    data = _gemini_generate(prompt)

    if not isinstance(data, dict) or not isinstance(data.get("slides"), list):
        raise HTTPException(
            status_code=502,
            detail="Gemini returned an invalid presentation outline."
        )

    if len(data["slides"]) != expected:
        raise HTTPException(
            status_code=502,
            detail="The requested outline could not be generated. Please try again."
        )

    return {
        "title": str(data.get("title", payload.topic)),
        "subtitle": str(data.get("subtitle", "")),
        "slides": data["slides"],
        "sources": [
            {
                "title": item.get("source_title"),
                "topic": item.get("title"),
                "page": item.get("source_page")
            }
            for item in verified
        ]
    }

