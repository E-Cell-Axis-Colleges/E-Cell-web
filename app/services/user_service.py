"""
User service — business logic for user profile management.
"""

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserUpdate


class UserService:
    """User profile business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.repo = UserRepository(db)

    async def get_profile(self, user_id: int) -> User:
        """Fetch a user profile by ID. Raises 404 if not found."""
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return user

    async def update_profile(self, user_id: int, data: UserUpdate) -> User:
        """Update the current user's profile fields."""
        user = await self.repo.update(user_id, data.model_dump(exclude_unset=True))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return user

    async def delete_user(self, user_id: int) -> None:
        """Delete a user account. Raises 404 if not found."""
        deleted = await self.repo.delete(user_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

    async def list_users(self, skip: int = 0, limit: int = 20) -> tuple[list[User], int]:
        """Return paginated list of all users (admin use)."""
        return await self.repo.list_all(skip=skip, limit=limit)
