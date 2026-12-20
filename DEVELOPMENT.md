# Development Guide — SkillGraph

## Backend

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/uvicorn app.main:app --reload --port 8101
```

## Frontend

```bash
cd frontend
npm install
npm run dev
```
