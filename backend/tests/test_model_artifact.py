import json

from app.ml import ARTIFACT_DIR, load_pipeline, predict_fraud_probability


def test_checked_in_artifacts_are_trained_on_emscad():
    metadata = json.loads((ARTIFACT_DIR / "model_metadata.json").read_text(encoding="utf-8"))

    assert metadata["dataset"] == "Employment Scam Aegean Dataset (EMSCAD)"
    assert metadata["evaluation"]["accuracy"] > 0.90
    vectorizer, model = load_pipeline()
    assert vectorizer.vocabulary_
    assert set(model.classes_) == {0, 1}


def test_trained_model_gives_scam_text_more_fraud_probability():
    legitimate = predict_fraud_probability(
        "Backend engineer building FastAPI APIs, PostgreSQL models, automated tests, and code review."
    )
    fraudulent = predict_fraud_probability(
        "Work from home easy money guaranteed income. No interview. Pay a registration fee by WhatsApp."
    )

    assert fraudulent > legitimate
