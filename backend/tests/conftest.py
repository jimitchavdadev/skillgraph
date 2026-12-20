"""Pytest fixtures for isolated async SQLite + in-memory DAG graph testing."""

from collections import defaultdict
from httpx import ASGITransport, AsyncClient
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.core.database import Base, get_db
from app.main import create_app
from app.models.skill import Skill
from app.schemas.skill import PrerequisiteEdgeResponse
from app.services.seed_service import seed_demo_data


class InMemoryGraphRepo:
    """Deterministic DAG store implementing GraphStoreProtocol for isolated tests."""

    def __init__(self) -> None:
        self.nodes: dict[str, dict] = {}
        self.edges: dict[tuple[str, str], PrerequisiteEdgeResponse] = {}

    async def upsert_skill(self, skill: Skill) -> None:
        self.nodes[skill.id] = {"id": skill.id, "slug": skill.slug, "name": skill.name}

    async def delete_skill(self, skill_id: str) -> None:
        self.nodes.pop(skill_id, None)
        for key in [k for k in self.edges if k[0] == skill_id or k[1] == skill_id]:
            self.edges.pop(key, None)

    async def add_edge(
        self, source_id: str, target_id: str, required_level: int, rationale: str
    ) -> PrerequisiteEdgeResponse:
        if source_id == target_id:
            raise ValueError("A skill cannot be a prerequisite of itself.")
        adj: dict[str, list[str]] = defaultdict(list)
        for s, t in self.edges:
            adj[s].append(t)
        stack = [target_id]
        visited: set[str] = set()
        while stack:
            cur = stack.pop()
            if cur == source_id:
                raise ValueError("Prerequisite edge would introduce a cycle in the DAG.")
            if cur not in visited:
                visited.add(cur)
                stack.extend(adj[cur])
        edge = PrerequisiteEdgeResponse(
            source_skill_id=source_id,
            target_skill_id=target_id,
            required_level=required_level,
            rationale=rationale,
        )
        self.edges[(source_id, target_id)] = edge
        return edge

    async def remove_edge(self, source_id: str, target_id: str) -> bool:
        return self.edges.pop((source_id, target_id), None) is not None

    async def list_edges(self) -> list[PrerequisiteEdgeResponse]:
        return list(self.edges.values())


@pytest_asyncio.fixture
async def test_app():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        bind=engine, class_=AsyncSession, expire_on_commit=False
    )
    graph_repo = InMemoryGraphRepo()

    async with session_factory() as session:
        await seed_demo_data(session, graph_repo)

    app = create_app()
    app.state.graph_repo_override = graph_repo

    async def _override_get_db():
        async with session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = _override_get_db
    yield app
    await engine.dispose()


@pytest_asyncio.fixture
async def client(test_app):
    async with AsyncClient(
        transport=ASGITransport(app=test_app), base_url="http://test"
    ) as ac:
        yield ac
