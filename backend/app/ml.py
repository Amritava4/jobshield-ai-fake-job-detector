from functools import lru_cache
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


ARTIFACT_DIR = Path(__file__).resolve().parent.parent / "artifacts"
VECTORIZER_PATH = ARTIFACT_DIR / "vectorizer.pkl"
MODEL_PATH = ARTIFACT_DIR / "model.pkl"


@lru_cache(maxsize=1)
def load_pipeline() -> tuple[TfidfVectorizer, LogisticRegression]:
    missing = [path.name for path in (VECTORIZER_PATH, MODEL_PATH) if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            f"Required trained model artifact(s) missing: {', '.join(missing)}. "
            "Run backend/scripts/train_artifacts.py before starting the API."
        )

    vectorizer = joblib.load(VECTORIZER_PATH)
    model = joblib.load(MODEL_PATH)
    if 1 not in list(model.classes_):
        raise ValueError("The trained classifier does not contain the fraud label (1).")
    return vectorizer, model


def predict_fraud_probability(text: str) -> float:
    vectorizer, model = load_pipeline()
    matrix = vectorizer.transform([text])
    fraud_index = list(model.classes_).index(1)
    return float(model.predict_proba(matrix)[0][fraud_index])
