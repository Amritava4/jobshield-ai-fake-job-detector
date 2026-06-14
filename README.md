# JobShield AI

JobShield AI is a decoupled fake job posting detector with a React frontend and a FastAPI analysis service. It returns an authenticity score, risk tier, triggered fraud signals, a natural-language explanation, and raw ML fraud confidence.

## Architecture

- `frontend`: Vite, React, TypeScript, Tailwind CSS, Lucide React
- `backend`: FastAPI, Pydantic, scikit-learn, joblib
- `backend/app/engine.py`: hybrid scoring and explainability layer
- `backend/app/rules.py`: deterministic fraud indicators
- `backend/app/ml.py`: TF-IDF and Logistic Regression inference

## API Contract

`POST /analyze`

```json
{
  "title": "Remote assistant",
  "description": "Easy money guaranteed income no interview...",
  "company": "Bright Careers",
  "email": "brightcareers@gmail.com",
  "location": "Remote"
}
```

```json
{
  "score": 32,
  "risk": "HIGH",
  "flags": ["Public email domain detected", "Guaranteed income phrase detected"],
  "explanation": "The posting exhibits multiple characteristics commonly found in fraudulent listings...",
  "ml_confidence": 84.25,
  "heuristic_penalty": 64
}
```

## Local Backend

```bash
cd backend
python -m pip install -r requirements.txt
python scripts/train_artifacts.py
uvicorn app.main:app --reload
```

## Local Frontend

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_BASE_URL` in Vercel to your Render API URL.

## Deployment

- Backend deploys to Render using `backend/render.yaml`
- Frontend deploys to Vercel from `frontend`
- Configure Render CORS origin in `backend/app/main.py` after choosing the final Vercel domain
