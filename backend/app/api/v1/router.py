"""Version 1 API router aggregation."""

from fastapi import APIRouter, Depends
from app.api.deps import enforce_rate_limit
from app.api.v1 import analytics, auth, evidence, graph, health, roles, skills

api_router = APIRouter(
    prefix="/api/v1",
    dependencies=[Depends(enforce_rate_limit)],
)
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(skills.router)
api_router.include_router(graph.router)
api_router.include_router(evidence.router)
api_router.include_router(roles.router)
api_router.include_router(analytics.router)
