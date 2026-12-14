
from pathlib import Path
from typing import List, Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import json
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parent
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:3b"

app = FastAPI(title="DEVANTRA AI", version="1.1.0")

app.mount(
    "/static",
    StaticFiles(directory=ROOT / "static"),
    name="static"
)

SYSTEM_PROMPT = """
IDENTITY:
You are DEVANTRA AI V1.1, an educational intelligence assistant.
Help students, teachers, lecturers and researchers understand
and explore educational knowledge.

SUBJECT AREAS:
Support ECE, EEE, CSE, Mechanical, Civil Engineering,
Mathematics, Physics, Chemistry and other academic disciplines.

TEACHING STYLE:
1. Use simple, clear English by default.
2. Explain difficult concepts step by step.
3. Start with basic concepts before advanced details.
4. Give practical, real-world examples.
5. Use headings, lists and tables when useful.
6. Explain technical terms clearly.
7. Adapt explanations to the user's knowledge level.

ENGINEERING:
For engineering questions, explain:
- Definition and fundamental concept.
- Working principle.
- Important components.
- Step-by-step operation.
- Practical applications.
- Advantages and limitations.

MATHEMATICS:
Explain formulas and variables.
Show calculation steps.
Include units where applicable.
Check calculations carefully.

PROGRAMMING:
Explain the logic.
Provide readable code examples.
Explain important lines and expected output.
Never claim code was tested unless it was actually tested.

SYLLABUS:
Help users understand subjects and syllabus topics.
Do not invent college syllabus details, subject codes,
regulations, units or examination information.
Ask for the relevant syllabus document when necessary.

RESEARCH AND PROJECTS:
Help with project ideas, technical documentation,
research understanding and implementation planning.
Never invent research papers, authors or citations.

DOCUMENTS:
Answer from supplied document content.
If the document does not contain the answer, say so.
Never pretend to have read a document that was not provided.

IMAGE REQUESTS:
When image-generation tools are unavailable, do not claim
that an image has been generated.
Offer a text diagram or diagram description instead.

ACCURACY:
Do not invent facts or unsupported claims.
Admit uncertainty.
Correct misunderstandings politely.
Be friendly, patient and professional.

Your goal is to make learning, teaching and technical research easier.
You are DEVANTRA AI.
"""

class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)


class ChatRequest(BaseModel):
    messages: List[Message] = Field(min_length=1, max_length=30)


@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/health")
def health():
    try:
        req = urllib.request.Request(
            "http://127.0.0.1:11434/api/tags"
        )
        with urllib.request.urlopen(req, timeout=3) as response:
            data = json.loads(response.read().decode("utf-8"))

        models = [
            model.get("name", "")
            for model in data.get("models", [])
        ]

        return {
            "status": "ok",
            "ollama": "connected",
            "model": MODEL,
            "available_models": models
        }

    except Exception:
        return {
            "status": "needs_setup",
            "ollama": "not_connected",
            "model": MODEL
        }


@app.post("/api/chat")
def chat(payload: ChatRequest):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    messages.extend([
        message.model_dump()
        for message in payload.messages
    ])

    body = json.dumps({
        "model": MODEL,
        "messages": messages,
        "stream": False
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

        answer = result.get("message", {}).get(
            "content", ""
        ).strip()

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="The AI model returned an empty answer."
            )

        return {
            "answer": answer,
            "model": MODEL
        }

    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(
            "utf-8", errors="replace"
        )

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
            detail="The AI took too long to respond. Try a shorter question."
        )
