"""
Test configuration and fixtures.

Uses an in-memory SQLite async database for fast, isolated tests.
Provides reusable fixtures for the async client and test users.
"""

from datetime import date, time

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password, _blacklisted_tokens
from app.db.database import Base, get_db
from app.db.models.user import User, UserRole
from app.db.models.event import Event
from app.main import app

# ── Test database (in-memory SQLite) ─────────────────────────────
# StaticPool ensures all sessions share the same underlying connection,
# which is required for in-memory SQLite databases.
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
test_session_factory = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def override_get_db():
    """Override the get_db dependency with the test session."""
    async with test_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# Override the database dependency
app.dependency_overrides[get_db] = override_get_db


# ── Fixtures ─────────────────────────────────────────────────────
@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """Create all tables before each test and drop them after."""
    # Clear the token blacklist between tests so logout state doesn't leak
    _blacklisted_tokens.clear()

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    """Async HTTP client for testing API endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def db_session():
    """Provide a raw async database session for test setup."""
    async with test_session_factory() as session:
        yield session


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession):
    """Create and return a test Student user."""
    user = User(
        name="Test User",
        email="test@example.com",
        password_hash=hash_password("Test@1234"),
        phone="+1234567890",
        college="Test College",
        branch="Computer Science",
        year=3,
        role=UserRole.Student,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_admin(db_session: AsyncSession):
    """Create and return a test Admin user."""
    user = User(
        name="Admin User",
        email="admin@example.com",
        password_hash=hash_password("Admin@1234"),
        role=UserRole.Admin,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_organizer(db_session: AsyncSession):
    """Create and return a test Organizer user."""
    user = User(
        name="Organizer User",
        email="organizer@example.com",
        password_hash=hash_password("Organizer@1234"),
        role=UserRole.Organizer,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_event(db_session: AsyncSession, test_admin: User):
    """Create and return a test event."""
    event = Event(
        title="Test Hackathon",
        description="A test hackathon event",
        venue="Main Auditorium",
        date=date(2027, 1, 15),
        time=time(10, 0),
        capacity=100,
        created_by=test_admin.id,
    )
    db_session.add(event)
    await db_session.commit()
    await db_session.refresh(event)
    return event


async def get_auth_token(client: AsyncClient, email: str, password: str) -> str:
    """Helper to login and return the access token."""
    response = await client.post("/auth/login", json={
        "email": email,
        "password": password,
    })
    assert response.status_code == 200
    return response.json()["access_token"]


async def get_auth_headers(client: AsyncClient, email: str, password: str) -> dict:
    """Helper to get authorization headers for a user."""
    token = await get_auth_token(client, email, password)
    return {"Authorization": f"Bearer {token}"}
