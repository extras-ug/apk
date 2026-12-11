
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
        # Do not expose API keys or internal credentials in error messages.
        raise HTTPException(
            status_code=502,
            detail=f"Gemini request failed: {type(exc).__name__}: {str(exc)[:500]}",
        ) from exc


@app.get("/")
async def home():
    return {
        "service": "Elijah AI API",
        "status": "running",
        "message": "API is online. Open /docs to view available endpoints.",
    }


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/generate")
async def generate(request: GenerateRequest):
    answer = generate_with_gemini(request.prompt, request.model)
    return {"success": True, "response": answer}


@app.post("/chat")
async def chat(request: ChatRequest):
    answer = generate_with_gemini(request.message, request.model)
    return {"success": True, "response": answer}


# Static files are optional. The API still starts if the folder is absent.
# If your project has a frontend, put its files in a folder named "static".
if os.path.isdir("static"):
    from fastapi.staticfiles import StaticFiles
    app.mount("/static", StaticFiles(directory="static"), name="static")
