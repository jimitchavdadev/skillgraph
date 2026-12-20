"""Authentication and user registration business logic."""

from fastapi import HTTPException, status
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse


class AuthService:
    def __init__(self, user_repo: UserRepository) -> None:
        self._users = user_repo

    async def register(self, payload: RegisterRequest) -> TokenResponse:
        existing = await self._users.get_by_email(payload.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )
        user = User(
            email=payload.email.lower(),
            full_name=payload.full_name.strip(),
            hashed_password=hash_password(payload.password),
            role=payload.role,
            title=payload.title.strip(),
        )
        created = await self._users.create(user)
        token = create_access_token(created.id, created.role, created.email)
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(created),
        )

    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await self._users.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated.",
            )
        token = create_access_token(user.id, user.role, user.email)
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(user),
        )
