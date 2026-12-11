import os
from pathlib import Path
from typing import List, Dict

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="Elijah AI", version="1.0.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    history: List[Dict[str, str]] = Field(default_factory=list)

@app.get("/")
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")

@app.get("/health")
def health():
    return {"ok": True, "app": "Elijah AI"}

@app.get("/api/status")
def status():
    return {"app": "Elijah AI", "ai_configured": bool(os.getenv("GEMINI_API_KEY"))}

@app.post("/api/chat")
def chat(payload: ChatRequest):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="AI is not configured yet. Add GEMINI_API_KEY in Render Environment settings."
        )
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        contents = []
        # Keep only a short, recent conversation context.
        for item in payload.history[-12:]:
            role = item.get("role")
            text = item.get("text", "")
            if role in ("user", "model") and isinstance(text, str) and text:
                contents.append(types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=text[:8000])]
                ))
        contents.append(types.Content(
            role="user",
            parts=[types.Part.from_text(text=payload.message)]
        ))
        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction="You are Elijah AI, a helpful, accurate and age-appropriate assistant. Explain clearly. Do not claim to have performed actions you have not performed."
            )
        )
        answer = response.text or "I couldn't generate a text response. Please try again."
        return {"reply": answer, "model": model}
    except HTTPException:
        raise
    except Exception as exc:
        # Avoid returning credentials or internal stack traces to the browser.
        print("Gemini request failed:", type(exc).__name__, str(exc))
        raise HTTPException(status_code=502, detail="The AI provider request failed. Check your Render logs and API key configuration.")

