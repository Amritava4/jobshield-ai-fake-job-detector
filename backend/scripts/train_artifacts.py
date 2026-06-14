from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))
import joblib

from app.ml import ARTIFACT_DIR, MODEL_PATH, VECTORIZER_PATH, build_bootstrap_pipeline


def main() -> None:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    vectorizer, model = build_bootstrap_pipeline()
    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump(model, MODEL_PATH)
    print(f"Wrote {VECTORIZER_PATH}")
    print(f"Wrote {MODEL_PATH}")


if __name__ == "__main__":
    main()
