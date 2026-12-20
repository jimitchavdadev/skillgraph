# API and Integrations — SkillGraph: Skills Intelligence Platform (E01)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. API Architecture
JSON-over-HTTP REST API serving the frontend application and automated test clients.

## 2. Detected Endpoints
- `GET /gap-analysis/{role_id}`
- `GET /role-fit`
- `GET /learning-path/{role_id}`
- `POST /learning-plans/{role_id}`
- `GET /learning-plans`
- `POST /learning-plans/{plan_id}/toggle/{skill_id}`
- `POST /register`
- `POST /login`
- `GET /me`
- `GET /learners`
- `POST /{evidence_id}/review`
- `POST /prerequisites`
- `DELETE /prerequisites`
- `GET /health`
- `PATCH /{skill_id}`
- `DELETE /{skill_id}`

## 3. Validation & Error Responses
- Malformed JSON or missing required parameters return `400 Bad Request` or `422 Unprocessable Entity`.
- Missing resources return `404 Not Found`.
