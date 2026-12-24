"""Train and evaluate the JobShield TF-IDF / logistic-regression model.

The EMSCAD CSV is intentionally not checked into this repository. Download the
public archive and pass its DataSet.csv path with --dataset.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

sys.path.append(str(Path(__file__).resolve().parents[1]))
from app.ml import ARTIFACT_DIR, MODEL_PATH, VECTORIZER_PATH  # noqa: E402


DATASET_URL = (
    "https://raw.githubusercontent.com/DATALEAD-AFRICA/Employment-Scam/"
    "c1860039132873487eb27c27f43095d96d2dcb16/"
    "Employment%20Scam%20Aegean%20Dataset.zip"
)
FEATURE_COLUMNS = ("title", "description", "requirements", "benefits", "location")
LABEL_COLUMN = "fraudulent"
RANDOM_STATE = 2026
FRAUD_THRESHOLD = 0.5


def build_text_frame(dataset_path: Path) -> pd.DataFrame:
    source = pd.read_csv(dataset_path).fillna("")
    missing = set((*FEATURE_COLUMNS, LABEL_COLUMN)) - set(source.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(sorted(missing))}")

    labels = (
        source[LABEL_COLUMN]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin({"t", "true", "1", "yes"})
        .astype(int)
    )
    text = (
        source.loc[:, list(FEATURE_COLUMNS)]
        .astype(str)
        .agg(" ".join, axis=1)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
    rows = pd.DataFrame({"text": text, "label": labels})

    # Avoid letting identical postings cross the split, and reject ambiguous
    # exact-text duplicates instead of choosing one label arbitrarily.
    conflicting_text = rows.groupby("text")["label"].nunique()
    conflicting_text = conflicting_text[conflicting_text > 1].index
    rows = rows.loc[~rows["text"].isin(conflicting_text)].drop_duplicates("text")
    return rows.reset_index(drop=True)


def make_vectorizer() -> TfidfVectorizer:
    return TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=2,
        max_features=200_000,
        sublinear_tf=True,
        strip_accents="unicode",
        stop_words="english",
    )


def make_model() -> LogisticRegression:
    return LogisticRegression(
        max_iter=2_000,
        class_weight="balanced",
        C=2,
        solver="liblinear",
        random_state=RANDOM_STATE,
    )


def evaluate_holdout(rows: pd.DataFrame) -> dict[str, object]:
    train_validation, test = train_test_split(
        rows,
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=rows["label"],
    )
    train, _validation = train_test_split(
        train_validation,
        test_size=0.25,
        random_state=RANDOM_STATE,
        stratify=train_validation["label"],
    )

    vectorizer = make_vectorizer()
    train_matrix = vectorizer.fit_transform(train["text"])
    test_matrix = vectorizer.transform(test["text"])
    model = make_model().fit(train_matrix, train["label"])
    fraud_index = list(model.classes_).index(1)
    probabilities = model.predict_proba(test_matrix)[:, fraud_index]
    predictions = probabilities >= FRAUD_THRESHOLD
    matrix = confusion_matrix(test["label"], predictions, labels=[0, 1])
    return {
        "split": "60% train / 20% validation / 20% test, stratified, seed 2026",
        "threshold": FRAUD_THRESHOLD,
        "test_rows": int(len(test)),
        "test_fraud_rows": int(test["label"].sum()),
        "accuracy": float(accuracy_score(test["label"], predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(test["label"], predictions)),
        "fraud_precision": float(precision_score(test["label"], predictions, zero_division=0)),
        "fraud_recall": float(recall_score(test["label"], predictions, zero_division=0)),
        "fraud_f1": float(f1_score(test["label"], predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(test["label"], probabilities)),
        "confusion_matrix_tn_fp_fn_tp": matrix.ravel().tolist(),
    }


def write_full_data_artifacts(rows: pd.DataFrame, metrics: dict[str, object]) -> None:
    vectorizer = make_vectorizer()
    matrix = vectorizer.fit_transform(rows["text"])
    model = make_model().fit(matrix, rows["label"])

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(vectorizer, VECTORIZER_PATH, compress=3)
    joblib.dump(model, MODEL_PATH, compress=3)
    metadata = {
        "model": "TF-IDF word unigrams/bigrams + balanced Logistic Regression",
        "dataset": "Employment Scam Aegean Dataset (EMSCAD)",
        "dataset_url": DATASET_URL,
        "source_rows": 17_880,
        "deduplicated_rows": int(len(rows)),
        "deduplicated_legitimate_rows": int((rows["label"] == 0).sum()),
        "deduplicated_fraud_rows": int((rows["label"] == 1).sum()),
        "input_columns": list(FEATURE_COLUMNS),
        "decision_threshold": FRAUD_THRESHOLD,
        "evaluation": metrics,
    }
    (ARTIFACT_DIR / "model_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(metadata, indent=2))
    print(f"Wrote {VECTORIZER_PATH} ({VECTORIZER_PATH.stat().st_size:,} bytes)")
    print(f"Wrote {MODEL_PATH} ({MODEL_PATH.stat().st_size:,} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True, help="Path to EMSCAD DataSet.csv")
    args = parser.parse_args()
    rows = build_text_frame(args.dataset)
    metrics = evaluate_holdout(rows)
    write_full_data_artifacts(rows, metrics)


if __name__ == "__main__":
    main()
