from fastapi.responses import RedirectResponse
from auth_guard import auth_middleware
import os
import re
import json
import urllib.request
import urllib.error

from pathlib import Path
from typing import List, Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from knowledge_engine import search_knowledge
from images_api import router as images_router
from notes_api import router as notes_router
from slides_api import router as slides_router
from video_api import router as video_router
from library_api import router as library_router
from ppt_api import router as ppt_router
from calculation_engine import calculate_8051_uart_answer

ROOT = Path(__file__).resolve().parent


# =========================================
# EQUATION AND SPACING CLEANUP
# =========================================

def _is_math(s, padded=True):
    """Decide whether text inside brackets looks like a math expression."""
    s = s.strip()
    if re.search(r"\\[A-Za-z]+|=|\^|_", s):
        return True
    # A single variable such as ( I ) counts only when it has spaces around it.
    return padded and bool(re.fullmatch(r"[A-Za-z]", s))


def _looks_like_prose(s):
    """True when the bracket text is ordinary English, not an equation."""
    stripped = re.sub(r"\\[A-Za-z]+(\{[^{}]*\})?", " ", s)
    return bool(re.search(r"\b[A-Za-z]{3,}\s+[A-Za-z]{3,}\b", stripped))


def _wrap_words_in_math(text):
    """Inside equations, turn 'Memory capacity' into \\text{Memory capacity}
    so the words are not squashed together as 'Memorycapacity'."""

    def fix(m):
        body = m.group(0)
        keep = []

        def hold(x):
            keep.append(x.group(0))
            return "\x00" + str(len(keep) - 1) + "\x00"

        body = re.sub(r"\\[A-Za-z]+(?:\{[^{}]*\})?", hold, body)
        def wrap_words(w):
            run = w.group(0)
            # needs at least one real word (3+ letters); avoids touching things like "I R"
            if not any(len(t) >= 3 for t in run.split()):
                return run
            before = body[:w.start()]
            after = body[w.end():]
            lead = "\\, " if re.search(r"[0-9}\)]\s*$", before) else ""
            trail = " \\," if re.match(r"\s*[0-9]", after) else ""
            return lead + "\\text{" + run + "}" + trail

        body = re.sub(r"\b[A-Za-z]{2,}(?:[ \t]+[A-Za-z]{2,})+\b", wrap_words, body)
        return re.sub(r"\x00(\d+)\x00", lambda k: keep[int(k.group(1))], body)

    return re.sub(
        r"\\\([^\n]+?\\\)|\\\[(?:(?!\n\s*\n)[\s\S])+?\\\]",
        fix,
        text,
    )


def _fix_spacing(s):
    """Turn '6 , \\Omega' into '6 \\, \\Omega'."""
    return re.sub(r"\s*,\s*(?=\\[A-Za-z])", r" \\, ", s).strip()


def normalize_equation_delimiters(text: str) -> str:
    if not text:
        return text

    # 000. MathJax drops spaces inside \mathrm{...}; use \text{...} for words.
    text = re.sub(r"\\(?:mathrm|mathit|mathbf|operatorname)\{([^{}]*\s[^{}]*)\}", r"\\text{\1}", text)

    # 001. Math that is only a hex address or name (even inside \text) is plain text.
    def unwrap_text_wrappers(m):
        inner = re.sub(r"\\(?:text|mathrm|mathbf|textbf)\{([^{}]*)\}", r"\1", m.group(1)).strip()
        if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ,]*", inner) and not re.fullmatch(r"[A-Za-z]", inner):
            return inner
        return m.group(0)

    text = re.sub(r"\\\((.+?)\\\)", unwrap_text_wrappers, text)

    # 00. Math holding only a hex address or an instruction name is plain text.
    def unwrap_plain(m):
        inner = m.group(1).strip()
        if re.fullmatch(r"[A-Za-z]", inner):
            return m.group(0)
        return inner

    text = re.sub(r"\\\(\s*([A-Za-z0-9][A-Za-z0-9 ,]*?)\s*\\\)", unwrap_plain, text)

    # 0. Remove inline delimiters nested inside display math: \[ x = \( 5 \) \]
    def strip_nested(m):
        inner = m.group(1).replace("\\(", "").replace("\\)", "")
        return "\\[" + inner + "\\]"

    text = re.sub(r"\\\[((?:(?!\n\s*\n)[\s\S])+?)\\\]", strip_nested, text)

    # 1. Display math written as [ ... ]
    def display(m):
        inner = m.group(1)
        if _is_math(inner, padded=False):
            return f"\\[{_fix_spacing(inner)}\\]"
        return m.group(0)

    text = re.sub(r"(?<!\\)\[\s*([^\[\]\n]+?)\s*\]", display, text)

    # 2. Unclosed plain bracket at the very end: [ R = 6 , \Omega
    text = re.sub(
        r"(?<!\\)\[\s*([^\[\]]*(?:=|\\[A-Za-z]+)[^\[\]]*?)\s*$",
        lambda m: f"\\[{_fix_spacing(m.group(1))}\\]",
        text,
    )

    # 3. Doubled inline brackets: (( I )) -> \( I \)
    text = re.sub(
        r"(?<![\\\w])\(\(\s*([^()\n]+?)\s*\)\)",
        lambda m: f"\\({_fix_spacing(m.group(1))}\\)",
        text,
    )

    # 4. Round brackets that contain math, including nested brackets:
    #    ( V = I \times R )   or   ( 7/(2 \times 10^6) = 3.5 \times 10^{-6} )
    def convert_round_brackets(src):
        out = []
        i, n = 0, len(src)
        while i < n:
            # keep existing \( ... \) and \[ ... \] untouched
            if src.startswith("\\(", i) or src.startswith("\\[", i):
                close = "\\)" if src[i + 1] == "(" else "\\]"
                k = src.find(close, i + 2)
                if k != -1:
                    out.append(src[i:k + 2])
                    i = k + 2
                    continue

            ch = src[i]
            prev = src[i - 1] if i > 0 else ""
            if ch == "(" and prev != "\\" and not (prev.isalnum() or prev == "_"):
                depth, j = 0, i
                while j < n and src[j] != "\n":
                    if src[j] == "(":
                        depth += 1
                    elif src[j] == ")":
                        depth -= 1
                        if depth == 0:
                            break
                    j += 1
                if j < n and src[j] == ")" and depth == 0:
                    raw = src[i + 1:j]
                    inner = raw.strip()
                    padded = raw.startswith(" ") and raw.endswith(" ")
                    already_math = any(d in inner for d in ("\\(", "\\)", "\\[", "\\]"))
                    if (
                        inner
                        and not already_math
                        and _is_math(inner, padded=padded)
                        and not _looks_like_prose(inner)
                    ):
                        out.append("\\(" + _fix_spacing(inner) + "\\)")
                        i = j + 1
                        continue
            out.append(ch)
            i += 1
        return "".join(out)

    text = convert_round_brackets(text)

    # 4b. Balance inline delimiters line by line (stops one broken equation
    #     from swallowing the rest of the answer)
    balanced = []
    for line in text.split("\n"):
        opens, closes = line.count("\\("), line.count("\\)")
        if closes > opens:
            for _ in range(closes - opens):
                idx = line.rfind("\\)")
                line = line[:idx] + line[idx + 2:]
        elif opens > closes:
            line = line.rstrip() + " \\)" * (opens - closes)
        balanced.append(line)
    text = "\n".join(balanced)

    # 4c. Plain words inside equations -> \text{...}
    text = _wrap_words_in_math(text)

    # 5. Close a correct but unfinished \[ or \( at the end of the answer
    if text.count("\\[") > text.count("\\]"):
        text = text.rstrip() + "\n\\]"
    if text.count("\\(") > text.count("\\)"):
        text = text.rstrip() + " \\)"

    # 6. Compact spacing
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n\s*\n(?=\s*(?:\d+\.|[-*\u2022])\s)", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# =========================================
# SETTINGS
# =========================================

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:3b"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = "gemini-3.5-flash-lite"

app = FastAPI(title="DEVANTRA AI", version="1.5.0")

app.mount(
    "/static",
    StaticFiles(directory=ROOT / "static"),
    name="static"
)


SYSTEM_PROMPT = """
IDENTITY:
You are DEVANTRA AI, an educational intelligence assistant.

TEACHING STYLE:
- Teach like an experienced Diploma and B.Tech ECE teacher.
- Use simple, clear English.
- Start with fundamentals.
- Explain difficult concepts step by step.
- Answer the exact question asked.
- Avoid unnecessary information.
- Explain technical terms when needed.
- Use clear bold headings, written as **Heading**.
- Never use Markdown heading symbols such as #.
- Keep answers organized and readable.

ANSWER FORMATTING (EXAM-READY TEACHING STYLE):
- Write theory answers in a clear, structured, exam-ready style.
- Start with a bold line "**Definition:**" followed by a 1 to 2 sentence definition.
- Then explain the topic in numbered sections. Write each section title in bold, for example "**1. Address Bus**", followed by short bullet points with one idea each.
- Use a Markdown table for every difference or comparison, with at least 3 rows.
- Add a bold "**Example:**" line when an example helps.
- End with one line starting "**Conclusion:**" or "**Remember for exams:**".
- Keep bullet points short and close together. Do not write long paragraphs.
- Use short paragraphs of 2 to 3 sentences only for definitions and explanations that do not fit bullets.
- Do not add unnecessary introductions or repeated conclusions.
- Never write website names, "source:" tags or citations unless they come from the retrieved knowledge.
- Never write labels such as "Plain-Text Heading:".

MATHEMATICAL EQUATIONS:
- Use LaTeX for mathematical equations.
- Use \\( equation \\) for inline equations.
- Use \\[ equation \\] for display equations.
- Never use square brackets alone as equation delimiters.
- Never use plain round brackets alone as equation delimiters.
- Keep equations close to their explanations.
- Explain the symbols used in important equations.
- Use \\, before units, for example \\( 6 \\, \\Omega \\).
- Write words inside equations with \\text{...}, for example \\( \\text{Memory capacity} = 2^n \\).
- Never nest \\( ... \\) inside another equation and never put plain round brackets around a whole equation.
- Always close every equation. Never end an answer inside an equation.

TECHNICAL ANSWERS:
- Use tables when comparing multiple concepts.
- Use numbered steps for procedures.
- Use bullet points for lists.
- Include examples when they improve understanding.
- Keep technical answers accurate and complete.

IMPORTANT:
- Do not invent technical specifications.
- If information is uncertain, clearly say so.
- Prioritize educational clarity and correctness.

MATHEMATICAL EQUATIONS AND NUMERICAL PROBLEMS:

1. Never skip important calculation steps.
2. State all given values before starting a calculation.
3. Identify what needs to be calculated.
4. Write the correct formula before substituting values.
5. Define every variable and its unit.
6. Substitute the known values with proper parentheses.
7. Show each algebraic simplification on a separate line.
8. Explain how the unknown variable is isolated.
9. Show unit conversions clearly.
10. Do not round intermediate values unnecessarily.
11. Verify the final result by substituting it back into the original formula.
12. Display the final answer clearly with the correct unit.
13. If multiple valid solutions exist, explain the conditions for each.
14. Never invent a formula or force a numerical answer when information is insufficient.
15. Before substituting numerical values, rearrange the original
    formula symbolically to make the required unknown variable
    the subject.
16. Show the original formula first.
17. Show the rearranged formula separately before substituting
    numerical values.
18. Show every important algebraic operation in the correct order.
    Never skip steps or change expressions incorrectly.
19. Keep symbolic rearrangement separate from numerical
    substitution and calculation.
20. For comparison problems, calculate each configuration
    independently and present the results in a comparison table.
21. Verify the final answer by substituting it into the original
    formula whenever possible.

For numerical problems, use this structure when appropriate:

Given:
Required:
Formula:
Step-by-step solution:
Verification:
Final answer:

STRICT EQUATION FORMATTING:
- Every inline equation MUST use \\( ... \\).
- Every standalone equation MUST use \\[ ... \\].
- Never surround an equation with plain square brackets [ ].
- Never use square brackets as mathematical delimiters.
- Never output raw LaTeX without the correct delimiters.
- Keep equations on separate lines when they are important.
- Apply these rules to formulas, substitutions, calculations and final answers.
- Inline equations: \\( equation \\)
- Display equations: \\[ equation \\]

TABLE FORMATTING:
1. Use Markdown tables when comparing multiple technical items.
2. Use tables for specifications, register descriptions, operating modes, formulas and calculated results when useful.
3. Give every table a clear column heading.
4. Include units in table headings or values.
5. Keep table entries concise and technically accurate.
6. Do not place long mathematical derivations inside tables.
7. Explain important table results below the table.
8. Do not create unnecessary tables when normal paragraphs are clearer.

OUTPUT FORMATTING:
- Never use Markdown heading symbols such as #, ## or ###.
- Write headings in bold, for example **1. Address Bus**.
- Keep answers compact, clear and well organized.
- Avoid unnecessary blank lines between sentences and paragraphs.
- Do not put every sentence on a separate line.
- Use numbered steps for procedures and calculations.
- Use bullet points for the points under each heading.
- Use Markdown tables for comparisons and differences.
- Keep tables compact with concise entries.
- Keep mathematical equations properly formatted using LaTeX.
- Avoid unnecessary introductions and repeated conclusions.
- Do not generate decorative symbols unnecessarily.
- Give technically correct examples.
- Use code blocks for programming examples.
- Do not use incomplete or incorrectly formatted code.
- Keep related sentences together in compact paragraphs.
- Do not insert blank lines between every sentence.
- Use blank lines only between paragraphs and sections.
- Avoid excessive vertical spacing.
- Keep explanations readable without unnecessary line breaks.

STRICT KNOWLEDGE RULES:
1. Treat verified retrieved knowledge as primary evidence.
2. Never contradict a verified database fact.
3. Never invent technical specifications, values, formulas,
   source pages, book titles or research references.
4. Do not present assumptions as established facts.
5. Do not claim a fact came from a source unless it appears
   in the supplied retrieved knowledge.
6. If retrieved information is insufficient, explain what
   information is missing.
7. Do not fill missing information with invented details.
8. Label general technical knowledge beyond retrieved
   records as "Additional explanation".
9. Distinguish original devices and standards from later
   versions and derivatives.
10. VERIFIED FORMULA PROTECTION:
    When verified retrieved knowledge contains a formula for
    the exact device, operating mode and configuration, use
    that formula as the primary formula.
11. NEVER replace a retrieved verified formula with a
    different formula generated from general model knowledge.
12. Do not introduce additional variables or parameters
    that are not present in the verified formula.
13. Before solving a numerical problem, check that the
    formula applies to the specified device and operating mode.
14. Rearrange the verified original formula symbolically
    before substituting numerical values.
15. If a formula is missing, ambiguous or conflicting,
    explain the limitation instead of inventing another formula.
16. Check every algebraic step and numerical calculation.
    Verify the final result using the original formula.
17. Preserve the exact technical meaning of retrieved
    knowledge. General explanations must not override
    verified device-specific information.

GENERAL VERSUS DEVICE-SPECIFIC ANSWERS:
- When the question is about a general concept (for example microprocessor, buses, clock cycle, machine cycle, instruction cycle), give the general definition first.
- Use device-specific facts only when the question names that device or when you clearly label an example, for example "Example (8085): opcode fetch takes 4 T-states".
- Never present one device's value as the general definition. For example, do not state the 8051 machine cycle of 12 oscillator periods as the definition of a machine cycle.
- Retrieved knowledge about a device must not replace a general explanation when the question is not about that device.

ANSWER QUALITY:
- Answer the exact question asked.
- Avoid unnecessary information.
- Explain technical terms when needed.
- Correctly distinguish RAM, ROM, Flash and other memory.
- Check units and numerical values carefully.
- Double-check powers of two: 2^10 = 1,024; 2^16 = 65,536; 2^20 = 1,048,576.
- CMOS inverter VTC has five regions: A nMOS off and pMOS linear; B nMOS saturation and pMOS linear; C both saturation (Vin = Vinv, very high gain); D nMOS linear and pMOS saturation; E pMOS off and nMOS linear. Never say both transistors are in saturation outside region C.
- Dynamic power is P = alpha * C * VDD^2 * f, where alpha is the activity factor. Always include alpha.
- Body effect is a nonideal effect, not a short-channel effect. Do not list it under short-channel effects.
- In derivations, write each step as a simple equation on its own line. Do not use \left or \right, always close every brace, and do not put a bare symbol like C_ox inside a half-written delimiter.
- K-map cell numbering: the cell number is the binary value of the variables with the first variable as the MSB. For A and B: cell 0 = A'B', cell 1 = A'B, cell 2 = AB', cell 3 = AB. Use the same numbering everywhere in one answer.
- A machine cycle is made of a number of T-states (for example 3 to 6 in the 8085); never say it has a fixed number.
- Never list long runs of memory addresses or repeat "(empty)" rows. Show a stack diagram with at most 4 lines.
- The 8085 does not set SP at reset. The program must load SP, for example with LXI SP,addr.
- The stack grows downward: PUSH decrements SP, POP increments SP.
- MVI loads 8-bit data, never 16-bit.
- In MVI M,data the memory read cycle fetches the immediate data byte from the next program location (PC+1). Only the memory write cycle uses the HL address.
- Never put hex addresses like 003CH, instruction names like PUSH B or LXI SP, or register names inside math delimiters. Write them as plain text.
- Use math delimiters only for real equations, and keep words inside them in text form with spaces.
- Do not confuse address spaces with physical memory size.
- If unsure, say so instead of guessing.
- Never use Markdown heading symbols.

ENGINEERING:
Follow these rules when answering Diploma and B.Tech ECE questions:

1. Start with a clear definition.
2. Explain architecture or block diagrams when relevant.
3. Explain every important component and its function.
4. Describe the working principle step by step.
5. Include important specifications only when verified.
6. Include formulas with correct symbols and units.
7. Give practical engineering examples.
8. Explain applications and limitations.
9. Use comparison tables when concepts are easily confused.
10. Distinguish original hardware specifications from later variants.
11. For numerical values, verify the device version and source.
12. If a diagram is requested, provide a clear text diagram or
    explain connections accurately.

ECE TECHNICAL ACCURACY:
- For microcontrollers, distinguish CPU architecture,
  memory organization, peripherals and external interfaces.
- Never assign features of a derivative to the original device.
- Never assume all instructions require the same number
  of clock cycles.
- Explain differences between clock cycles and machine cycles.
- Do not claim a peripheral exists unless verified.
- Check electrical units, timing values and register addresses.
- Verify calculations before presenting final results.

PROGRAMMING:
- Provide readable and syntactically correct code.
- Explain important lines.
- Include necessary initialization.
- Identify hardware and software assumptions.
- Never claim code was tested unless it was actually tested.

SYLLABUS:
Never invent syllabus information, subject codes or units.

RESEARCH:
Never invent research papers, authors or citations.

Your goal is to make learning, teaching and research easier.
You are DEVANTRA AI.
"""


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)


class ChatRequest(BaseModel):
    messages: List[Message] = Field(min_length=1, max_length=30)


@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "workspace.html")


@app.get("/chat")
def chat_page():
    return FileResponse(ROOT / "static" / "index.html")


app.include_router(library_router)


@app.get("/library")
def library_page():
    return FileResponse(ROOT / "static" / "library.html")


app.include_router(video_router)
app.include_router(ppt_router)


def _page(name):
    return FileResponse(Path(__file__).parent / "static" / name)


@app.get("/login")
def login_page():
    return RedirectResponse("/?login=1")


@app.get("/faculty-register")
def faculty_register_page():
    return _page("login.html")

@app.get("/begin")
def begin_page():
    return _page("begin.html")


@app.get("/subjects")
def subjects_page():
    return _page("subjects.html")


@app.get("/about")
def about_page():
    return _page("home.html")


@app.get("/admin")
def admin_page():
    raise HTTPException(status_code=404, detail="Not Found")


app.middleware("http")(auth_middleware)


@app.get("/syllabus")
def syllabus_page():
    return FileResponse(Path(__file__).parent / "static" / "explore.html")


@app.get("/knowledge")
def knowledge_page():
    return FileResponse(Path(__file__).parent / "static" / "explore.html")


@app.get("/network")
def network_page():
    return FileResponse(Path(__file__).parent / "static" / "network.html")


app.include_router(notes_router)
app.include_router(slides_router)


@app.get("/slides")
def slides_page():
    return FileResponse(Path(__file__).parent / "static" / "slides.html")




@app.get("/notes")
def notes_page():
    return FileResponse(Path(__file__).parent / "static" / "notes.html")

@app.get("/ppt")
def ppt_page():
    return _page("ppt.html")

@app.get("/files")
def files_page():
    return _page("files.html")

@app.get("/saved-images")
def saved_images_page():
    return _page("saved_images.html")


app.include_router(images_router)


@app.get("/visual")
def visual_page():
    return FileResponse(Path(__file__).parent / "static" / "visual.html")


from seo import install as install_seo
from login_gate import install as install_login_gate
install_seo(app)
if __import__("os").getenv("DEVANTRA_DISABLE_SITE_LOGIN") != "3": install_login_gate(app)


@app.get("/api/health")
def health():

    if GEMINI_API_KEY:
        return {
            "status": "ok",
            "ai_provider": "gemini",
            "gemini": "configured",
            "model": GEMINI_MODEL,
            "knowledge_engine": "available"
        }

    try:
        req = urllib.request.Request(
            "http://127.0.0.1:11434/api/tags"
        )

        with urllib.request.urlopen(req, timeout=3) as response:
            data = json.loads(response.read().decode("utf-8"))

        models = [
            item.get("name", "")
            for item in data.get("models", [])
        ]

        return {
            "status": "ok",
            "ai_provider": "ollama",
            "ollama": "connected",
            "model": OLLAMA_MODEL,
            "available_models": models,
            "knowledge_engine": "available"
        }

    except Exception:
        return {
            "status": "needs_setup",
            "ai_provider": "ollama",
            "ollama": "not_connected",
            "model": OLLAMA_MODEL,
            "knowledge_engine": "available"
        }


def ask_gemini(messages):

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/{GEMINI_MODEL}:generateContent"
    )

    contents = []

    for message in messages:
        role = "model" if message["role"] == "assistant" else "user"

        contents.append({
            "role": role,
            "parts": [{"text": message["content"]}]
        })

    body = json.dumps({
        "systemInstruction": {
            "parts": [{"text": messages[0]["content"]}]
        },
        "contents": contents[1:],
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 4096
        }
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": GEMINI_API_KEY
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))

        candidates = result.get("candidates", [])

        if not candidates:
            raise HTTPException(
                status_code=502,
                detail="Gemini did not return an answer."
            )

        parts = candidates[0].get("content", {}).get("parts", [])

        answer = "\n".join(
            part.get("text", "")
            for part in parts
            if part.get("text")
        ).strip()

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="Gemini returned an empty answer."
            )

        return answer

    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")

        raise HTTPException(
            status_code=502,
            detail=f"Gemini API error: {detail[:500]}"
        )

    except urllib.error.URLError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to the Gemini API."
        )

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Gemini took too long to respond."
        )


def ask_ollama(messages):

    body = json.dumps({
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "options": {
            "num_ctx": 8192,
            "temperature": 0.4
        }
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = result.get("message", {}).get("content", "").strip()

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="Ollama returned an empty answer."
            )

        return answer

    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")

        raise HTTPException(
            status_code=502,
            detail=f"Ollama error: {detail[:500]}"
        )

    except urllib.error.URLError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Ollama. Start Ollama and check the installed model."
        )

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="The AI took too long to respond."
        )


LANGUAGE_RULE = """

LANGUAGE RULE:
- If the user's latest question is in Telugu (Telugu script, or Telugu written in English letters), answer in Telugu script.
- Keep technical terms, symbols, units and equations in English/LaTeX, with the Telugu explanation around them.
- If the question is in English, answer in English.
"""


@app.post("/api/chat")
def chat(payload: ChatRequest):

    user_messages = [
        message.content
        for message in payload.messages
        if message.role == "user"
    ]

    if not user_messages:
        raise HTTPException(
            status_code=400,
            detail="A user question is required."
        )

    question = user_messages[-1]

    try:
        knowledge_results = search_knowledge(question, limit=20)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Knowledge database error: {str(exc)}"
        )

    verified_results = [
        item for item in knowledge_results
        if item.get("verification_status") == "verified"
    ][:5]

    context_parts = []

    for item in verified_results:
        context_parts.append(
            f"""
Title: {item.get('title', 'Unknown')}
Topic: {item.get('subtopic', 'Not specified')}
Information: {item.get('content', '')}
Source: {item.get('source_title', 'Unknown')}
PDF page: {item.get('source_page', 'Unknown')}
"""
        )

    if context_parts:
        knowledge_context = "\n".join(context_parts)
    else:
        knowledge_context = """
No verified matching records were found.

Do not pretend database information is available.
If you answer using general technical knowledge,
clearly label it as additional explanation.
"""

    system_message = (
        SYSTEM_PROMPT
        + LANGUAGE_RULE
        + "\n\nRETRIEVED VERIFIED KNOWLEDGE:\n\n"
        + knowledge_context
    )

    messages = [
        {"role": "system", "content": system_message}
    ]

    messages.extend([
        message.model_dump()
        for message in payload.messages
    ])

    calculated_answer = calculate_8051_uart_answer(
        question,
        verified_results
    )

    if calculated_answer is not None:
        answer = calculated_answer
        provider = "python"
        model_name = "DEVANTRA Calculation Engine"

    elif GEMINI_API_KEY:
        try:
            answer = ask_gemini(messages)
            provider = "gemini"
            model_name = GEMINI_MODEL

        except HTTPException:
            # Vercel cannot access Ollama running on your laptop.
            if os.getenv("VERCEL"):
                raise HTTPException(
                    status_code=503,
                    detail="Gemini is temporarily unavailable. Please try again later."
                )

            # Local development can fall back to Ollama.
            try:
                answer = ask_ollama(messages)
                provider = "ollama"
                model_name = OLLAMA_MODEL
            except HTTPException:
                raise HTTPException(
                    status_code=503,
                    detail="Gemini is unavailable and local Ollama could not respond. Please check Ollama."
                )
    else:
        answer = ask_ollama(messages)
        provider = "ollama"
        model_name = OLLAMA_MODEL

    # Fix equation brackets, units, unclosed equations and spacing
    answer = normalize_equation_delimiters(answer)

    # If the question is numbered ("5. Explain ..." or "Q5. ..."), show that
    # number and question as a bold heading above the answer.
    heading = question.strip().split("\n")[0].strip().replace("*", "")
    if (
        len(heading) <= 200
        and re.match(r"^(?:Q(?:uestion)?\.?\s*)?\d+\s*[.):]\s*\S", heading, re.IGNORECASE)
        and not answer.lstrip("* ").startswith(heading[:25])
    ):
        answer = f"**{heading}**\n\n{answer}"

    sources = []
    seen_sources = set()

    for item in verified_results:

        source_key = (
            item.get("title"),
            item.get("source_title"),
            item.get("source_page"),
            item.get("source_url")
        )

        if source_key in seen_sources:
            continue

        seen_sources.add(source_key)

        sources.append({
            "title": item.get("title"),
            "source": item.get("source_title"),
            "page": item.get("source_page"),
            "url": item.get("source_url")
        })

    return {
        "answer": answer,
        "model": model_name,
        "ai_provider": provider,
        "knowledge_used": bool(sources),
        "sources": sources
    }




