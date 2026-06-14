from app.engine import analyze_job
from app.schemas import JobAnalysisRequest


def test_high_risk_posting_triggers_explainable_flags():
    response = analyze_job(
        JobAnalysisRequest(
            title="Remote assistant",
            description="Easy money guaranteed income no interview. Text on whatsapp and pay registration fee.",
            company="Bright Careers",
            email="brightcareers@gmail.com",
        )
    )

    assert response.risk == "HIGH"
    assert response.score < 45
    assert "Public email domain detected" in response.flags
    assert response.ml_confidence > 50


def test_low_risk_posting_stays_clean():
    response = analyze_job(
        JobAnalysisRequest(
            title="Backend Engineer",
            description="Build FastAPI services, PostgreSQL data models, and CI workflows through structured technical interviews.",
            company="Northstar Labs",
            email="talent@northstarlabs.com",
        )
    )

    assert response.risk in {"LOW", "MEDIUM"}
    assert response.score >= 60
    assert response.flags == []
