import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import settings
from app.core.security import get_current_user
from app.db.database import Base
from app.db.deps import get_db
from app.main import app

test_engine = create_async_engine(settings.TEST_DATABASE_URL, echo=False)
TestingSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False)


class MockUser:
    """
    Fake user to mock authorization
    """

    id = 1
    username = "test_admin"
    email = "admin@admin.test"


async def override_current_user():
    """
    Return fake user to override current one
    """
    return MockUser()


@pytest.fixture(autouse=True)
async def prepare_database():
    """
    Create and clear tables for each test
    """
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


@pytest.fixture
async def db_session():
    """
    Receive database session in tests
    """
    async with TestingSessionLocal() as session:
        yield session


@pytest.fixture
async def client(db_session):
    """
    Override all dependencies
    """
    app.state.db_factory = TestingSessionLocal
    app.dependency_overrides[get_db] = lambda: db_session
    app.dependency_overrides[get_current_user] = override_current_user
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac
    app.dependency_overrides.clear()
