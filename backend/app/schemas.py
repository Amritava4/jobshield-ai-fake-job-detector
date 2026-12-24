from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RiskLevel(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class JobAnalysisRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=180)
    description: str = Field(
        ...,
        min_length=20,
        max_length=12000,
        description="Paste the complete job posting, including requirements and benefits when available.",
    )
    company: str | None = Field(default=None, max_length=180)
    email: str | None = Field(default=None, max_length=254)
    location: str | None = Field(default=None, max_length=180)

    @field_validator("title", "description", "company", "email", "location", mode="before")
    @classmethod
    def clean_text(cls, value: str | None) -> str | None:
        if value is None:
            return value
        cleaned = " ".join(str(value).strip().split())
        return cleaned or None


class JobAnalysisResponse(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    score: int = Field(..., ge=0, le=100)
    risk: RiskLevel
    flags: list[str]
    explanation: str
    ml_confidence: float = Field(..., ge=0, le=100)
    heuristic_penalty: int = Field(..., ge=0, le=100)
