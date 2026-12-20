"""FastAPI application entry point with lifespan DB/Neo4j initialization."""

from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import AsyncSessionLocal, Base, engine
from app.core.logging import configure_logging
from app.core.neo4j_client import Neo4jClient
from app.repositories.graph_repo import Neo4jGraphRepository
from app.services.seed_service import seed_demo_data

configure_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    neo4j_client = Neo4jClient(settings)
    app.state.neo4j = neo4j_client

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    try:
        await neo4j_client.connect()
    except Exception as exc:
        logger.warning("Neo4j connection skipped during startup: %s", exc)

    if settings.auto_seed_demo and neo4j_client.driver is not None:
        async with AsyncSessionLocal() as session:
            await seed_demo_data(session, Neo4jGraphRepository(neo4j_client))

    yield
    await neo4j_client.close()
    await engine.dispose()


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title="SkillGraph API",
        version="1.0.0",
        description="Skills Intelligence Platform with Neo4j prerequisite DAG and Pandas/scikit-learn gap analysis.",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(api_router)
    return application


app = create_app()
