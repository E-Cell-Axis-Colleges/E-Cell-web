"""
FastAPI authentication dependencies.

Provides reusable Depends() callables for:
- Extracting and validating the current user from a JWT bearer token
- Role-based access control via `require_role(...)`
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_token
from app.db.database import get_db
from app.db.models.user import User
from app.repositories.user_repository import UserRepository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Decode the bearer token and return the corresponding User.

    Raises 401 if the token is invalid, expired, blacklisted,
    or the user no longer exists.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_token(token)
    if payload is None:
        raise credentials_exception

    # Only access tokens are valid here (not refresh tokens)
    if payload.get("type") != "access":
        raise credentials_exception

    sub_claim = payload.get("sub")
    if sub_claim is None:
        raise credentials_exception

    try:
        user_id = int(sub_claim)
    except (ValueError, TypeError):
        raise credentials_exception

    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)
    if user is None:
        raise credentials_exception

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Ensure the current user's account is active."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user account",
        )
    return current_user


def require_role(*allowed_roles: str):
    """
    Factory that returns a dependency enforcing role-based access.

    Usage:
        @router.post("/events", dependencies=[Depends(require_role("Admin", "Organizer"))])
    """

    async def _role_checker(
        current_user: User = Depends(get_current_active_user),
    ) -> User:
        if current_user.role.value not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role(s): {', '.join(allowed_roles)}",
            )
        return current_user

    return _role_checker
