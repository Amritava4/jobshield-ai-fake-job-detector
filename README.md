# JobShield AI

Live demo: https://jobshield-ai-fake-job-detector.vercel.app

- Frontend: https://jobshield-ai-fake-job-detector.vercel.app
- Backend API: https://jobshield-ai-api-7jir.onrender.com
- Health: https://jobshield-ai-api-7jir.onrender.com/health
- API docs: https://jobshield-ai-api-7jir.onrender.com/docs

JobShield AI screens job postings with deterministic fraud indicators and a TF-IDF plus Logistic Regression classifier. It returns an authenticity score, risk tier, warning flags, explanation, and estimated ML fraud probability. Treat these as review signals, not proof that a job is genuine or fraudulent.

## Architecture

- `frontend/`: Vite, React, TypeScript, and Tailwind CSS, deployed on Vercel.
- `backend/`: FastAPI and scikit-learn, deployed on Render.
- `backend/app/rules.py`: deterministic checks for payment requests, suspicious contact methods, personal email domains, and related wording.
- `backend/app/ml.py`: loads the trained TF-IDF and Logistic Regression artifacts. Startup inference fails clearly if the artifacts are missing; there is no synthetic-model fallback.
- `backend/app/engine.py`: combines the model estimate with the rule results.
- `backend/artifacts/`: the production vectorizer, classifier, and training/evaluation metadata.

Paste the full job description into the description field, including requirements and benefits when available. Those are the text fields represented in training. The company email and contact checks remain rule-based.

## Model and benchmark

The old synthetic bootstrap model has been replaced with a model trained on the Employment Scam Aegean Dataset (EMSCAD), a public set of 17,880 real job ads from 2012–2014. It contains 17,014 legitimate and 866 fraudulent postings. The source archive is available from [DATALEAD-AFRICA/Employment-Scam](https://github.com/DATALEAD-AFRICA/Employment-Scam).

For evaluation, exact duplicate text records were removed before splitting. The held-out split used 60% training, 20% validation, and 20% test, stratified by label, with seed `2026`. The model used title, description, requirements, benefits, and location text, a word unigram/bigram TF-IDF vectorizer, and balanced Logistic Regression. At the fixed 0.5 probability threshold, the test set measured:

| Metric | Held-out test result |
| --- | ---: |
| Accuracy | 98.35% |
| Balanced accuracy | 90.65% |
| Fraud precision | 83.13% |
| Fraud recall | 82.14% |
| Fraud F1 | 82.63% |
| ROC AUC | 97.21% |

The test confusion matrix was 3,312 true negatives, 28 false positives, 30 false negatives, and 138 true positives. These are offline results on this dataset and split, not a promise of current real-world performance. The high accuracy must be read alongside the fraud precision and recall because the source dataset is strongly imbalanced.

Known limitations:

- EMSCAD is historical (2012–2014), and scam tactics and hiring channels change. The benchmark is not a validation on current listings.
- The dataset has relatively few fraud examples. A random split can still be easier than a time-based or source-separated evaluation; near-duplicate records may remain after exact-text deduplication.
- The UI accepts one description field. For the closest match to training, paste the full posting, not only a short summary.
- `ml_confidence` is the classifier's 0–100 fraud score. Because training uses class-balanced weights and no probability calibration, it is not a calibrated real-world probability; use it as a relative model signal.
- The displayed authenticity score also includes heuristic penalties, so its value is not the same metric as the held-out classifier accuracy.
- Always independently verify the employer, domain, and any request for money or personal information.

## Local development

Run the backend from `backend/`:

```bash
python -m pip install -r requirements.txt
pytest
uvicorn app.main:app --reload
```

Run the frontend from `frontend/`:

```bash
npm install
npm run dev
```

The frontend uses `http://localhost:8000` by default. Set `VITE_API_BASE_URL` to change the API origin.

## Retraining

Download and extract `DataSet.csv` from the [EMSCAD source archive](https://github.com/DATALEAD-AFRICA/Employment-Scam). Keep the dataset outside the repository, then run from `backend/`:

```bash
python scripts/train_artifacts.py --dataset /path/to/DataSet.csv
```

The script reproduces the deduplication and held-out evaluation, then trains the final artifacts on all unambiguous deduplicated records. It writes `vectorizer.pkl`, `model.pkl`, and `model_metadata.json` under `backend/artifacts/`. The dataset itself is not included in this repository.

## Deployment

The existing public services are the URLs at the top of this page.

- Vercel serves the `frontend/` project. `VITE_API_BASE_URL` is set to `https://jobshield-ai-api-7jir.onrender.com`.
- Render uses `backend/render.yaml`, installs `backend/requirements.txt`, starts Uvicorn, and checks `/health`.
- Render's free service can sleep while idle. The first request may take a minute to wake; the frontend has a longer timeout and one retry.
- Render `CORS_ORIGINS` includes `https://jobshield-ai-fake-job-detector.vercel.app`.

The analysis API is `POST /analyze`; health is `GET /health`.
