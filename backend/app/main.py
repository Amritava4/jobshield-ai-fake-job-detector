from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .engine import analyze_job
from .schemas import JobAnalysisRequest, JobAnalysisResponse


app = FastAPI(title="JobShield AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://jobshield-ai.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=JobAnalysisResponse)
async def analyze(payload: JobAnalysisRequest) -> JobAnalysisResponse:
    return analyze_job(payload)
