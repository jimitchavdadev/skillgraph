"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed runtime settings for SkillGraph API."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "SkillGraph"
    app_env: str = "development"
    secret_key: str = "dev-secret-change-in-production-32bytes"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 120

    database_url: str = (
        "postgresql+asyncpg://skillgraph:skillgraph_dev_pass@localhost:5411/skillgraph"
    )
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_username: str = "neo4j"
    neo4j_password: str = "skillgraph_neo4j_pass"
    neo4j_database: str = "neo4j"

    cors_origins: str = "http://localhost:3101,http://127.0.0.1:3101"
    auto_seed_demo: bool = True
    rate_limit_per_minute: int = 120

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
