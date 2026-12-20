# Deployment Guide — SkillGraph

```bash
cp .env.example .env
# Set a strong SECRET_KEY and production database credentials
docker compose up -d --build
```

Both `backend/Dockerfile` and `frontend/Dockerfile` use multi-stage builds with non-root `app` users and healthchecks.
