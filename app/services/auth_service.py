"""
Auth service — business logic for authentication workflows.

Handles registration, login, token refresh, password changes, and logout.
"""

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    blacklist_token,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.db.models.user import User, UserRole
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, PasswordChange, Token
from app.schemas.user import UserCreate


class AuthService:
    """Authentication business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.repo = UserRepository(db)

    async def register(self, data: UserCreate) -> User:
        """
        Register a new user.

        Raises 409 if the email is already taken.
        """
        existing = await self.repo.get_by_email(data.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists",
            )

        user = User(
            name=data.name,
            email=data.email,
            password_hash=hash_password(data.password),
            phone=data.phone,
            college=data.college,
            branch=data.branch,
            year=data.year,
            role=UserRole.Student,
        )

        return await self.repo.create(user)

    async def login(self, data: LoginRequest) -> Token:
        """
        Authenticate a user and return access + refresh tokens.

        Raises 401 on invalid credentials.
        """
        user = await self.repo.get_by_email(data.email)
        if not user or not verify_password(data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated",
            )

        access_token = create_access_token({"sub": str(user.id)})
        refresh_token = create_refresh_token({"sub": str(user.id)})

        return Token(access_token=access_token, refresh_token=refresh_token)

    async def refresh(self, refresh_token: str) -> Token:
        """
        Generate a new access token from a valid refresh token.

        Raises 401 if the refresh token is invalid or expired.
        """
        payload = decode_token(refresh_token)
        if payload is None or payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token",
            )

        sub_claim = payload.get("sub")
        if sub_claim is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token payload",
            )
        try:
            user_id = int(sub_claim)
        except (ValueError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token payload",
            )

        user = await self.repo.get_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        new_access = create_access_token({"sub": str(user.id)})
        new_refresh = create_refresh_token({"sub": str(user.id)})

        # Blacklist the old refresh token
        blacklist_token(refresh_token)

        return Token(access_token=new_access, refresh_token=new_refresh)

    async def change_password(self, user: User, data: PasswordChange) -> None:
        """
        Change the current user's password.

        Raises 400 if the current password is incorrect.
        """
        if not verify_password(data.current_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect",
            )

        new_hash = hash_password(data.new_password)
        await self.repo.update_password(user.id, new_hash)

    @staticmethod
    def logout(token: str) -> None:
        """Blacklist the current access token."""
        blacklist_token(token)
