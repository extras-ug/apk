import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

try:
    from google import genai
except ImportError:
    genai = None


# ASGI application target: app:app
app = FastAPI(
    title="Elijah AI API",
    version="1.0.0",
    description="Gemini-powered AI backend",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=20000)
    model: Optional[str] = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=20000)
    model: Optional[str] = None


def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Gemini API key is not configured. Set GEMINI_API_KEY in Render.",
        )
    if genai is None:
        raise HTTPException(
            status_code=500,
            detail="The google-genai package is not installed. Check requirements.txt.",
        )
    return genai.Client(api_key=api_key)


def generate_with_gemini(prompt: str, requested_model: Optional[str] = None) -> str:
    client = get_gemini_client()
    model_name = requested_model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    try:
        result = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        answer = getattr(result, "text", None)
        if not answer:
            raise HTTPException(
                status_code=502,
                detail="Gemini returned an empty response.",
            )
        return answer
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Gemini request failed: {type(exc).__name__}: {str(exc)[:400]}",
        ) from exc


@app.get("/")
async def home():
    return {
        "service": "Elijah AI API",
        "status": "running",
        "message": "API is online. Visit /docs for API documentation.",
    }


@app.head("/")
async def head_root():
    # Respond to hosting-platform HEAD checks.
    return {}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/generate")
async def generate(request: GenerateRequest):
    return {
        "success": True,
        "response": generate_with_gemini(request.prompt, request.model),
    }


@app.post("/chat")
async def chat(request: ChatRequest):
    return {
        "success": True,
        "response": generate_with_gemini(request.message, request.model),
    }
