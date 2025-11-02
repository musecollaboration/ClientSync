"""
Test configuration and fixtures.
"""
import asyncio
import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.models.base import Base
from app.db.database import get_db

# Test database URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# Test engine
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    poolclass=StaticPool,
    connect_args={"check_same_thread": False},
    echo=True,
)

TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False
)


@pytest_asyncio.fixture
async def db_session():
    """Create test database session."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
def client(db_session):
    """Create test client with database override."""
    def override_get_db():
        return db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_client_data():
    """Sample client data for testing."""
    return {
        "external_id": "TEST-CLIENT-001",
        "name": "Test Client Corp",
        "email": "test@client.com",
        "phone": "+1234567890",
        "company": "Test Company",
        "source": "crm"
    }


@pytest.fixture
def sample_contract_data():
    """Sample contract data for testing."""
    return {
        "client_id": 1,
        "contract_number": "CNT-TEST-001",
        "title": "Test Contract",
        "description": "Test contract description",
        "amount": "100000.00",
        "currency": "RUB",
        "start_date": "2024-01-01",
        "end_date": "2024-12-31",
        "status": "active",
        "custom_fields": [
            {
                "key": "priority",
                "value": "high",
                "field_type": "string",
                "description": "Priority level"
            },
            {
                "key": "manager",
                "value": "John Doe",
                "field_type": "string"
            }
        ]
    }
