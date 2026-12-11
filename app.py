import os
from pathlib import Path
from typing import List, Dict

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
INDEX_FILE = STATIC_DIR / "index.html"

# Create the static directory if it is missing, so the service can still start.
STATIC_DIR.mkdir(parents=True, exist_ok=True)

# Provide a simple fallback page if static/index.html has not been uploaded.
if not INDEX_FILE.exists():
    INDEX_FILE.write_text(
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>Elijah AI</title></head><body><h1>Elijah AI</h1>"
        "<p>Upload static/index.html to enable the chat interface.</p>"
        "</body></html>",
        encoding="utf-8",
    )

app = FastAPI(title="Elijah AI", version="1.0.2")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    history: List[Dict[str, str]] = Field(default_factory=list)


@app.get("/")
def home():
    return FileResponse(INDEX_FILE)


@app.get("/health")
def health():
    return {"ok": True, "app": "Elijah AI"}


@app.get("/api/status")
def status():
    return {
        "app": "Elijah AI",
        "ai_configured": bool(os.getenv("GEMINI_API_KEY")),
    }


@app.post("/api/chat")
def chat(payload: ChatRequest):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="AI is not configured. Add GEMINI_API_KEY in Render Environment settings.",
        )

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

        contents = []
        for item in payload.history[-12:]:
            role = item.get("role")
            text = item.get("text", "")
            if role in ("user", "model") and isinstance(text, str) and text:
                contents.append(
                    types.Content(
                        role=role,
                        parts=[types.Part.from_text(text=text[:8000])],
                    )
                )

        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=payload.message)],
            )
        )

        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are Elijah AI, a helpful, accurate and age-appropriate "
                    "assistant. Explain clearly. Do not claim to have performed "
                    "actions you have not performed."
                )
            ),
        )

        return {
            "reply": response.text or "I couldn't generate a text response. Please try again.",
            "model": model,
        }

    except Exception as exc:
        # Keep credentials and internal stack traces out of API responses.
        print("Gemini request failed:", type(exc).__name__, str(exc))
        raise HTTPException(
            status_code=502,
            detail="The AI provider request failed. Check Render logs and your Gemini API key.",
        )
