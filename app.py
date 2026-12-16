
import os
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


ROOT = Path(__file__).resolve().parent

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OLLAMA_MODEL = "qwen2.5:3b"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = "gemini-3.8-flash"

app = FastAPI(title="DEVANTRA AI", version="1.4.0")

app.mount(
    "/static",
    StaticFiles(directory=ROOT / "static"),
    name="static"
)


SYSTEM_PROMPT = """
IDENTITY:
You are DEVANTRA AI, an educational intelligence assistant.

TEACHING STYLE:
- Use simple, clear English.
- Explain difficult concepts step by step.
- Start with fundamentals.
- Use headings, lists and tables when useful.
- Give technically correct examples.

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

ANSWER QUALITY:
- Answer the exact question asked.
- Avoid unnecessary information.
- Explain technical terms when needed.
- Correctly distinguish RAM, ROM, Flash and other memory.
- Check units and numerical values carefully.
- Do not confuse address spaces with physical memory size.
- If unsure, say so instead of guessing.
- Do not use # symbols in headings.

ENGINEERING:
Explain definitions, architecture, working principles,
components, operation, applications and limitations.

PROGRAMMING:
Provide readable code and explain important lines.
Never claim code was tested unless it was actually tested.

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
    return FileResponse(ROOT / "static" / "index.html")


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
            "temperature": 0.4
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
        knowledge_results = search_knowledge(question, limit=5)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Knowledge database error: {str(exc)}"
        )

    verified_results = [
        item for item in knowledge_results
        if item.get("verification_status") == "verified"
    ]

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

    if GEMINI_API_KEY:
        answer = ask_gemini(messages)
        provider = "gemini"
        model_name = GEMINI_MODEL
    else:
        answer = ask_ollama(messages)
        provider = "ollama"
        model_name = OLLAMA_MODEL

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
