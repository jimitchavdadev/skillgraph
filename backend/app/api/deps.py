"""FastAPI dependency providers for auth, DB, Neo4j graph, and rate limiting."""

from typing import Annotated
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import get_settings
from app.core.database import get_db
from app.core.rate_limit import SlidingWindowLimiter
from app.core.security import decode_access_token
from app.models.user import User
from app.repositories.graph_repo import GraphStoreProtocol, Neo4jGraphRepository
from app.repositories.user_repo import UserRepository

bearer_scheme = HTTPBearer(auto_error=False)
_limiter = SlidingWindowLimiter(max_requests=get_settings().rate_limit_per_minute)


def enforce_rate_limit(request: Request) -> None:
    """Apply sliding-window rate limit per client IP."""
    _limiter.check(request)


def get_graph_repo(request: Request) -> GraphStoreProtocol:
    """Return the graph repository attached to app state."""
    override = getattr(request.app.state, "graph_repo_override", None)
    if override is not None:
        return override
    return Neo4jGraphRepository(request.app.state.neo4j)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Resolve authenticated User from Bearer JWT token."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials required.",
        )
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = str(payload.get("sub", ""))
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        ) from exc

    user = await UserRepository(db).get_by_id(user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive.",
        )
    return user


async def get_optional_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User | None:
    """Resolve optional User when token is provided."""
    if credentials is None:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = str(payload.get("sub", ""))
        return await UserRepository(db).get_by_id(user_id)
    except jwt.PyJWTError:
        return None


def require_roles(*allowed_roles: str):
    """Dependency factory enforcing RBAC role membership."""

    async def _guard(user: Annotated[User, Depends(get_current_user)]) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of roles: {', '.join(allowed_roles)}.",
            )
        return user

    return _guard
