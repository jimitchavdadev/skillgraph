"""Neo4j Cypher repository for prerequisite DAG operations."""

from typing import Protocol
from neo4j import RoutingControl
from app.core.neo4j_client import Neo4jClient
from app.models.skill import Skill
from app.schemas.skill import PrerequisiteEdgeResponse


class GraphStoreProtocol(Protocol):
    async def upsert_skill(self, skill: Skill) -> None: ...
    async def delete_skill(self, skill_id: str) -> None: ...
    async def add_edge(
        self, source_id: str, target_id: str, required_level: int, rationale: str
    ) -> PrerequisiteEdgeResponse: ...
    async def remove_edge(self, source_id: str, target_id: str) -> bool: ...
    async def list_edges(self) -> list[PrerequisiteEdgeResponse]: ...


class Neo4jGraphRepository:
    """Executes parameterized Cypher queries against Neo4j."""

    def __init__(self, client: Neo4jClient) -> None:
        self._client = client

    async def upsert_skill(self, skill: Skill) -> None:
        driver = self._client.driver
        if not driver:
            return
        await driver.execute_query(
            """
            MERGE (s:Skill {id: $id})
            SET s.slug = $slug,
                s.name = $name,
                s.category = $category,
                s.domain = $domain,
                s.difficulty_level = $difficulty_level
            """,
            id=skill.id,
            slug=skill.slug,
            name=skill.name,
            category=skill.category,
            domain=skill.domain,
            difficulty_level=skill.difficulty_level,
            database_=self._client.database,
        )

    async def delete_skill(self, skill_id: str) -> None:
        driver = self._client.driver
        if not driver:
            return
        await driver.execute_query(
            "MATCH (s:Skill {id: $id}) DETACH DELETE s",
            id=skill_id,
            database_=self._client.database,
        )

    async def add_edge(
        self, source_id: str, target_id: str, required_level: int, rationale: str
    ) -> PrerequisiteEdgeResponse:
        if source_id == target_id:
            raise ValueError("A skill cannot be a prerequisite of itself.")
        driver = self._client.driver
        if not driver:
            raise RuntimeError("Neo4j driver is not connected.")

        records, _, _ = await driver.execute_query(
            """
            MATCH (t:Skill {id: $target_id}), (s:Skill {id: $source_id})
            OPTIONAL MATCH path = (t)-[:PREREQUISITE_OF*1..25]->(s)
            RETURN count(path) > 0 AS would_cycle
            """,
            source_id=source_id,
            target_id=target_id,
            database_=self._client.database,
            routing_=RoutingControl.READ,
        )
        if records and records[0]["would_cycle"]:
            raise ValueError("Prerequisite edge would introduce a cycle in the DAG.")

        await driver.execute_query(
            """
            MATCH (s:Skill {id: $source_id}), (t:Skill {id: $target_id})
            MERGE (s)-[r:PREREQUISITE_OF]->(t)
            SET r.required_level = $required_level, r.rationale = $rationale
            """,
            source_id=source_id,
            target_id=target_id,
            required_level=required_level,
            rationale=rationale,
            database_=self._client.database,
        )
        return PrerequisiteEdgeResponse(
            source_skill_id=source_id,
            target_skill_id=target_id,
            required_level=required_level,
            rationale=rationale,
        )

    async def remove_edge(self, source_id: str, target_id: str) -> bool:
        driver = self._client.driver
        if not driver:
            return False
        records, _, _ = await driver.execute_query(
            """
            MATCH (s:Skill {id: $source_id})-[r:PREREQUISITE_OF]->(t:Skill {id: $target_id})
            DELETE r
            RETURN count(r) AS deleted_count
            """,
            source_id=source_id,
            target_id=target_id,
            database_=self._client.database,
        )
        return bool(records and records[0]["deleted_count"] > 0)

    async def list_edges(self) -> list[PrerequisiteEdgeResponse]:
        driver = self._client.driver
        if not driver:
            return []
        records, _, _ = await driver.execute_query(
            """
            MATCH (s:Skill)-[r:PREREQUISITE_OF]->(t:Skill)
            RETURN s.id AS source_id, t.id AS target_id,
                   coalesce(r.required_level, 3) AS required_level,
                   coalesce(r.rationale, 'Foundational dependency') AS rationale
            ORDER BY s.name, t.name
            """,
            database_=self._client.database,
            routing_=RoutingControl.READ,
        )
        return [
            PrerequisiteEdgeResponse(
                source_skill_id=r["source_id"],
                target_skill_id=r["target_id"],
                required_level=int(r["required_level"]),
                rationale=str(r["rationale"]),
            )
            for r in records
        ]
