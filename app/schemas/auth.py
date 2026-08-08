"""
Auth schemas — tokens, login, password change.
"""

from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    """JWT token pair returned after login / refresh."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Decoded token data."""
    sub: int | None = None
    type: str | None = None


class LoginRequest(BaseModel):
    """Credentials for login."""
    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    """Refresh token for generating a new access token."""
    refresh_token: str


class PasswordChange(BaseModel):
    """Current + new password for password change."""
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=128)
