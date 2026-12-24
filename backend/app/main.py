import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .engine import analyze_job
from .schemas import JobAnalysisRequest, JobAnalysisResponse


app = FastAPI(title="JobShield AI", version="1.0.0")

configured_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]
allow_origins = list(dict.fromkeys(["http://localhost:5173", *configured_origins]))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=JobAnalysisResponse)
async def analyze(payload: JobAnalysisRequest) -> JobAnalysisResponse:
    return analyze_job(payload)
