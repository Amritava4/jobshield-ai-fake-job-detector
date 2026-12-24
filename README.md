# JobShield AI

Live demo: https://jobshield-ai-fake-job-detector.vercel.app

- Frontend: https://jobshield-ai-fake-job-detector.vercel.app
- Backend API: https://jobshield-ai-api-7jir.onrender.com
- Health: https://jobshield-ai-api-7jir.onrender.com/health
- API docs: https://jobshield-ai-api-7jir.onrender.com/docs

JobShield AI combines deterministic fraud indicators with TF-IDF and Logistic Regression to return an authenticity score, risk tier, flags, an explanation, and ML fraud confidence. Treat results as screening signals, not proof that a posting is genuine or fraudulent.

## Architecture

- `frontend/`: Vite, React, TypeScript, Tailwind CSS
- `backend/`: FastAPI, Pydantic, scikit-learn, and joblib
- `backend/app/rules.py`: rule-based fraud indicators
- `backend/app/ml.py`: TF-IDF and Logistic Regression inference
- `backend/app/engine.py`: hybrid scoring and explanations
- `backend/artifacts/`: checked-in `vectorizer.pkl` and `model.pkl`

The frontend calls `POST /analyze` on the live backend. Render free instances can sleep when idle; the first request may take 50 seconds or more. The frontend allows up to 90 seconds per attempt and retries a network or startup timeout once.

## Model limitation

The checked-in TF-IDF vectorizer and Logistic Regression artifacts load with the configured scikit-learn 1.8.0 dependency. They were produced by `backend/scripts/train_artifacts.py` from the small synthetic bootstrap examples in `backend/app/ml.py`. This is a demo pipeline, not a model validated on a representative labeled dataset. No accuracy or production performance claim is made. The deterministic rules also use simple text patterns and can miss or misclassify postings.

## API

`POST /analyze` accepts JSON with required `title` and `description`, and optional `company`, `email`, and `location`. The response includes `score`, `risk`, `flags`, `explanation`, `ml_confidence`, and `heuristic_penalty`. `GET /health` reports service health.

Example request:

```json
{
  "title": "Remote assistant",
  "description": "Easy money guaranteed income, no interview. Pay a registration fee.",
  "company": "Bright Careers",
  "email": "brightcareers@gmail.com",
  "location": "Remote"
}
```

## Deployment

1. Import the existing GitHub repository in Vercel and set the project root to `frontend`.
2. Set `VITE_API_BASE_URL` to `https://jobshield-ai-api-7jir.onrender.com` for Production and Preview, then deploy.
3. Deploy `backend/render.yaml` as a Render Blueprint. It sets `rootDir: backend`, installs `requirements.txt`, starts Uvicorn, and checks `/health`.
4. Set Render `CORS_ORIGINS` to `https://jobshield-ai-fake-job-detector.vercel.app` and save/redeploy.

For local development, run the backend from `backend/` with `python -m pip install -r requirements.txt` and `uvicorn app.main:app --reload`. The frontend runs from `frontend/` with `npm install` and `npm run dev`; its default API URL is `http://localhost:8000`.
