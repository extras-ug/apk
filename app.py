from fastapi import FastAPI

app = FastAPI(title="My Python API", version="1.0.0")


@app.get("/")
def home():
    return {
        "status": "running",
        "message": "Your Python application is running on Render!"
    }


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/calculate")
def calculate(a: float = 100, b: float = 200):
    return {"a": a, "b": b, "sum": a + b}
