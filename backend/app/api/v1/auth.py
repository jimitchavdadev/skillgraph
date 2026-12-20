"""Authentication and learner directory endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(
    payload: RegisterRequest, db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    return await AuthService(UserRepository(db)).register(payload)


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest, db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    return await AuthService(UserRepository(db)).login(payload)


@router.get("/me", response_model=UserResponse)
async def me(user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(user)


@router.get("/learners", response_model=list[UserResponse])
async def list_learners(
    _: User = Depends(require_roles("assessor", "admin")),
    db: AsyncSession = Depends(get_db),
) -> list[UserResponse]:
    learners = await UserRepository(db).list_learners()
    return [UserResponse.model_validate(u) for u in learners]
