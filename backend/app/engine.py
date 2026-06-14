from .ml import predict_fraud_probability
from .rules import evaluate_rules
from .schemas import JobAnalysisRequest, JobAnalysisResponse, RiskLevel


def analyze_job(payload: JobAnalysisRequest) -> JobAnalysisResponse:
    text = build_analysis_text(payload)
    heuristic_result = evaluate_rules(payload)
    fraud_probability = predict_fraud_probability(text)
    ml_penalty = round(fraud_probability * 55)
    total_penalty = min(100, heuristic_result.penalty + ml_penalty)
    score = max(0, 100 - total_penalty)
    risk = classify_risk(score, heuristic_result.flags, fraud_probability)
    explanation = build_explanation(score, risk, heuristic_result.flags, fraud_probability)

    return JobAnalysisResponse(
        score=score,
        risk=risk,
        flags=heuristic_result.flags,
        explanation=explanation,
        ml_confidence=round(fraud_probability * 100, 2),
        heuristic_penalty=heuristic_result.penalty,
    )


def build_analysis_text(payload: JobAnalysisRequest) -> str:
    return " ".join(
        value
        for value in (payload.title, payload.description, payload.company, payload.email, payload.location)
        if value
    )


def classify_risk(score: int, flags: list[str], fraud_probability: float) -> RiskLevel:
    if score < 45 or len(flags) >= 3 or fraud_probability >= 0.72:
        return RiskLevel.HIGH
    if score < 75 or flags or fraud_probability >= 0.42:
        return RiskLevel.MEDIUM
    return RiskLevel.LOW


def build_explanation(score: int, risk: RiskLevel, flags: list[str], fraud_probability: float) -> str:
    if risk is RiskLevel.HIGH:
        base = "The posting exhibits multiple characteristics commonly found in fraudulent listings"
    elif risk is RiskLevel.MEDIUM:
        base = "The posting contains signals that deserve additional verification before applying"
    else:
        base = "The posting looks comparatively credible based on the available text and contact signals"

    signal = f"with an authenticity score of {score} and an ML fraud confidence of {fraud_probability * 100:.1f}%."
    if flags:
        return f"{base}, including {', '.join(flags[:3]).lower()}, {signal}"
    return f"{base}, {signal}"
