# Python API for GitHub + Render

A small FastAPI starter that you can upload to a GitHub repository and deploy on Render.

## Files

- `app.py` — Python API.
- `requirements.txt` — Python packages Render installs.
- `render.yaml` — Render deployment configuration.

## Upload to GitHub

1. Create or open a GitHub repository.
2. Choose **Add file → Upload files**.
3. Upload the three files in this folder (not the ZIP itself, unless you want to keep it as an archive).
4. Commit the files to your repository's default branch.

## Deploy on Render

1. Sign in at https://render.com/ using GitHub.
2. Choose **New → Blueprint** if you want Render to read `render.yaml`, or **New → Web Service** and select the repository.
3. If creating a Web Service manually, use:
   - Runtime: Python
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
4. Deploy.

After deployment, open your Render service URL:
- `/` — status message
- `/health` — health check
- `/calculate?a=10&b=20` — example calculation

## Notes

The free plan and availability are subject to Render's current limits. This starter runs a lightweight API; it does not include or train an AI model.
