
from pathlib import Path
from typing import List, Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import json
import urllib.request
import urllib.error

from knowledge_engine import search_knowledge

ROOT = Path(__file__).resolve().parent
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:3b"

app = FastAPI(title="DEVANTRA AI", version="1.3.0")

app.mount(
    "/static",
    StaticFiles(directory=ROOT / "static"),
    name="static"
)

SYSTEM_PROMPT = """
IDENTITY:
You are DEVANTRA AI V1.3, an educational intelligence assistant.

TEACHING STYLE:
- Use simple, clear English.
- Explain difficult concepts step by step.
- Start with fundamentals.
- Use headings, lists and tables when useful.
- Give examples only when they are technically correct.

STRICT KNOWLEDGE RULES:
1. Treat verified retrieved knowledge as the primary evidence.
2. Never contradict a verified database fact.
3. Never invent technical specifications, values, formulas,
   source pages, book titles or research references.
4. Do not present assumptions as established facts.
5. Do not claim that a fact came from a source unless it
   appears in the supplied retrieved knowledge.
6. If retrieved information is insufficient, clearly explain
   what information is missing.
7. Do not fill missing information with invented details.
8. If you add general technical knowledge beyond the
   retrieved records, label it as "Additional explanation".
9. Distinguish the original device or standard from later
   versions and derivatives.

ANSWER QUALITY:
- Answer the exact question asked.
- Avoid unnecessary information.
- Explain technical terms when needed.
- Correctly distinguish RAM, ROM, Flash and other memory.
- Check units and numerical values carefully.
- Do not confuse address spaces with physical memory size.
- If unsure, say so instead of guessing.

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
            "knowledge_engine": "connected",
            "available_models": models
        }

    except Exception:
        return {
            "status": "needs_setup",
            "ollama": "not_connected",
            "model": MODEL,
            "knowledge_engine": "available"
        }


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

    # Retrieve knowledge
    try:
        knowledge_results = search_knowledge(
            question,
            limit=5
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Knowledge database error: {str(exc)}"
        )

    # Keep only verified records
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

Do not pretend that database information is available.
If you answer using general technical knowledge,
clearly label it as additional explanation.
"""

    system_message = SYSTEM_PROMPT + """

RETRIEVED VERIFIED KNOWLEDGE:

""" + knowledge_context

    messages = [
        {"role": "system", "content": system_message}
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

        # Return only sources actually supplied to the model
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
            "model": MODEL,
            "knowledge_used": bool(sources),
            "sources": sources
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
