"""
User repository — async CRUD operations for the User model.

All database access for users is encapsulated here, keeping
services and routes free of raw SQL / ORM queries.
"""

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.user import User, UserRole


class UserRepository:
    """Data-access layer for User entities."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, user_id: int) -> User | None:
        """Fetch a user by primary key."""
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        """Fetch a user by email address."""
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def create(self, user: User) -> User:
        """Insert a new user and return it with the generated ID."""
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def update(self, user_id: int, data: dict) -> User | None:
        """Update specific fields on an existing user."""
        # Filter out None values so only explicitly set fields are updated
        update_data = {k: v for k, v in data.items() if v is not None}
        if not update_data:
            return await self.get_by_id(user_id)

        await self.db.execute(
            update(User).where(User.id == user_id).values(**update_data)
        )
        await self.db.flush()
        return await self.get_by_id(user_id)

    async def delete(self, user_id: int) -> bool:
        """Delete a user by ID. Returns True if a row was deleted."""
        result = await self.db.execute(delete(User).where(User.id == user_id))
        await self.db.flush()
        return result.rowcount > 0

    async def list_all(
        self,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[User], int]:
        """Return a paginated list of users and total count."""
        count_result = await self.db.execute(select(func.count(User.id)))
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(User).order_by(User.created_at.desc()).offset(skip).limit(limit)
        )
        users = list(result.scalars().all())
        return users, total

    async def count(self) -> int:
        """Return total number of users."""
        result = await self.db.execute(select(func.count(User.id)))
        return result.scalar_one()

    async def update_password(self, user_id: int, password_hash: str) -> None:
        """Update a user's password hash."""
        await self.db.execute(
            update(User).where(User.id == user_id).values(password_hash=password_hash)
        )
        await self.db.flush()

    async def update_role(self, user_id: int, role: UserRole) -> User | None:
        """Update a user's role."""
        await self.db.execute(
            update(User).where(User.id == user_id).values(role=role)
        )
        await self.db.flush()
        return await self.get_by_id(user_id)
