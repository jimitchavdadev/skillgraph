"""Neo4j async driver lifecycle and health verification."""

import logging
from neo4j import AsyncDriver, AsyncGraphDatabase
from app.core.config import Settings

logger = logging.getLogger(__name__)


class Neo4jClient:
    """Manages a singleton Neo4j AsyncDriver for graph operations."""

    def __init__(self, settings: Settings) -> None:
        self._uri = settings.neo4j_uri
        self._auth = (settings.neo4j_username, settings.neo4j_password)
        self._database = settings.neo4j_database
        self._driver: AsyncDriver | None = None

    @property
    def database(self) -> str:
        return self._database

    @property
    def driver(self) -> AsyncDriver | None:
        return self._driver

    async def connect(self) -> None:
        if self._driver is not None:
            return
        self._driver = AsyncGraphDatabase.driver(
            self._uri,
            auth=self._auth,
            max_connection_pool_size=25,
            connection_acquisition_timeout=10.0,
        )
        await self._driver.verify_connectivity()
        await self.ensure_constraints()
        logger.info("Connected to Neo4j at %s", self._uri)

    async def ensure_constraints(self) -> None:
        if not self._driver:
            return
        await self._driver.execute_query(
            "CREATE CONSTRAINT skill_id_unique IF NOT EXISTS "
            "FOR (s:Skill) REQUIRE s.id IS UNIQUE",
            database_=self._database,
        )

    async def ping(self) -> bool:
        if not self._driver:
            return False
        try:
            await self._driver.verify_connectivity()
            return True
        except Exception as exc:
            logger.warning("Neo4j ping failed: %s", exc)
            return False

    async def close(self) -> None:
        if self._driver is not None:
            await self._driver.close()
            self._driver = None
