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
    if VECTORIZER_PATH.exists() and MODEL_PATH.exists():
        return joblib.load(VECTORIZER_PATH), joblib.load(MODEL_PATH)
    return build_bootstrap_pipeline()


def predict_fraud_probability(text: str) -> float:
    vectorizer, model = load_pipeline()
    matrix = vectorizer.transform([text])
    fraud_index = list(model.classes_).index(1)
    return float(model.predict_proba(matrix)[0][fraud_index])


def build_bootstrap_pipeline() -> tuple[TfidfVectorizer, LogisticRegression]:
    safe_samples = [
        "Senior frontend engineer building React dashboards with health insurance and structured interview process",
        "Backend Python developer FastAPI PostgreSQL Kubernetes official company email and technical assessment",
        "Data analyst role SQL Tableau stakeholder reporting transparent salary range remote hybrid schedule",
        "Product designer portfolio review cross functional team interviews benefits equity established company",
        "Machine learning engineer model monitoring data pipelines MLOps cloud deployment responsible AI",
        "Customer success manager SaaS onboarding product adoption renewal forecasting account planning",
        "Operations associate inventory vendor coordination full time role background check required",
        "Finance intern accounting reconciliation Excel reporting supervised internship program",
    ]
    fraud_samples = [
        "Easy money work from home guaranteed income no interview whatsapp text hiring now",
        "Pay registration fee deposit fee for direct joining quick cash daily payout",
        "Part time job earn from home send bank account details no experience needed",
        "Telegram interview processing fee required guaranteed weekly salary",
        "No interview direct joining security deposit refundable urgent vacancy",
        "Whatsapp message for online job fast cash unlimited income from home",
        "Send passport and bank details to personal gmail address for immediate selection",
        "Guaranteed income easy money processing fee before offer letter",
    ]
    corpus = safe_samples + fraud_samples
    labels = [0] * len(safe_samples) + [1] * len(fraud_samples)
    vectorizer = TfidfVectorizer(max_features=5000, stop_words="english")
    matrix = vectorizer.fit_transform(corpus)
    model = LogisticRegression(max_iter=1000, class_weight="balanced")
    model.fit(matrix, labels)
    return vectorizer, model
