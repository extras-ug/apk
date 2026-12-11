# Elijah AI — Render deployment

Upload the CONTENTS of this ZIP to the root of the GitHub repository connected to Render. Keep the `static` folder and `index.html` inside it.

Expected repository layout:
- app.py
- requirements.txt
- render.yaml
- static/index.html

Render Python Web Service:
- Build: `pip install -r requirements.txt`
- Start: `uvicorn app:app --host 0.0.0.0 --port $PORT`

Add `GEMINI_API_KEY` in Render → service → Environment. Optional `GEMINI_MODEL=gemini-2.5-flash`.

The app includes `/`, `/health`, `/api/status`, `/api/chat`, and FastAPI docs at `/docs`.
