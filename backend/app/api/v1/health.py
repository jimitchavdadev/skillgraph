"""Health and readiness endpoints verifying PostgreSQL and Neo4j."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Verify database and Neo4j connectivity."""
    pg_ok = False
    try:
        await db.execute(text("SELECT 1"))
        pg_ok = True
    except Exception:
        pg_ok = False

    neo4j_client = getattr(request.app.state, "neo4j", None)
    neo4j_ok = await neo4j_client.ping() if neo4j_client else False
    status_label = "healthy" if (pg_ok and neo4j_ok) else "degraded"
    return {
        "status": status_label,
        "postgres": "up" if pg_ok else "down",
        "neo4j": "up" if neo4j_ok else "down",
    }
