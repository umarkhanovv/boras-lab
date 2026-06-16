"""Test fixtures for the BORAS Lab backend.

Provides an async HTTP client, a temporary test database session and a Redis
client stub.  Fixtures are simple – they do not spin up Docker services; instead
they rely on the same settings mechanism but point at a separate test DB URL.
"""

from __future__ import annotations

import os
import asyncio
from typing import AsyncGenerator

import pytest
import httpx
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_engine_from_config, create_async_engine
from sqlalchemy.orm import sessionmaker

import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app.core.config import Settings, get_settings
from app.main import create_app

# ---------------------------------------------------------------------------
# Override settings for the test environment – use a separate DB name.
# ---------------------------------------------------------------------------
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://boras:password@localhost:5432/boras_test_db",
)

@pytest.fixture(scope="session")
def anyio_backend() -> str:
    return "asyncio"

# ---------------------------------------------------------------------------
# Async engine for the test database.
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session")
def test_engine() -> AsyncEngine:
    return create_async_engine(TEST_DATABASE_URL, future=True, echo=False)

# ---------------------------------------------------------------------------
# Session factory bound to the test engine.
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session")
def async_session_factory(test_engine: AsyncEngine) -> sessionmaker:
    return sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

# ---------------------------------------------------------------------------
# Apply migrations before any tests run.
# ---------------------------------------------------------------------------
@pytest.fixture(scope="session", autouse=True)
def run_migrations(test_engine: AsyncEngine) -> None:
    """Run Alembic migrations if the script directory exists.
    In the test environment the migration scripts may be absent; in that case we skip.
    """
    from alembic import command
    from alembic.config import Config
    import os

    alembic_cfg = Config(os.path.abspath("../alembic.ini"))
    script_dir = os.path.abspath("../alembic")
    if os.path.isdir(script_dir):
        alembic_cfg.set_main_option("script_location", script_dir)
        alembic_cfg.set_main_option("sqlalchemy.url", TEST_DATABASE_URL)
        command.upgrade(alembic_cfg, "head")
    else:
        # No migrations to apply
        pass

# ---------------------------------------------------------------------------
# Provide a FastAPI test client that uses the test DB session.
# ---------------------------------------------------------------------------
@pytest.fixture
async def async_client(async_session_factory) -> AsyncGenerator[httpx.AsyncClient, None]:
    # Override the get_db dependency to use the test session.
    async def get_test_db() -> AsyncGenerator[AsyncSession, None]:
        async with async_session_factory() as session:
            yield session

    app = create_app()
    app.dependency_overrides["app.core.database.get_db"] = get_test_db
    async with httpx.AsyncClient(app=app, base_url="http://testserver") as client:
        yield client
