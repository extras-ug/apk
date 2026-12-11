# Elijah AI — Render + GitHub

A simple web chat powered by FastAPI and Google's Gemini API.

## Upload
Upload the contents of this folder to the **root** of the GitHub repository connected to your Render service. Keep `render.yaml` at the repository root, not inside `.github/workflows/`.

## Render settings
Use a **Python 3** Web Service (not Docker):
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`

If the existing Render service was created with Docker runtime, create a new Python Web Service or change/recreate it with Python runtime.

## Configure Gemini
1. Create a Gemini API key in Google AI Studio.
2. In Render, open the service → Environment.
3. Add `GEMINI_API_KEY` as a secret environment variable and paste the key as its value.
4. Save changes and redeploy.
5. Optional: add `GEMINI_MODEL` with value `gemini-2.5-flash`.

Never put the API key in GitHub or in frontend JavaScript.

## Endpoints
- `/` — chat webpage
- `/health` — health check
- `/api/status` — reports whether an API key is configured (does not reveal it)
- `POST /api/chat` — sends a message and recent conversation context to Gemini

Example request:
```json
{"message":"Explain what an API is","history":[]}
```

The app sends recent conversation context with each request. It does not store chats in a database, and does not train a model. Provider usage and limits apply.
