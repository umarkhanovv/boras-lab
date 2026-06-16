"""Alembic environment configuration.

This file sets up async migration support, loads the ``Base`` metadata from the
project's SQLAlchemy models, and reads the database URL from the pydantic‑
settings configuration (instead of a hard‑coded value).
"""

from __future__ import annotations

import asyncio
import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlalchemy.ext.asyncio import AsyncEngine

# ---------------------------------------------------------------------------
# Load the Alembic configuration and set up logging.
# ---------------------------------------------------------------------------
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ---------------------------------------------------------------------------
# Import the project's settings to obtain the DB URL.
# ---------------------------------------------------------------------------
# Ensure the backend package is importable when Alembic runs.
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.config import get_settings
from app.models import *  # noqa: F401,F403 – import all model modules
from app.core.database import Base

# ---------------------------------------------------------------------------
# Retrieve the database URL from settings – this replaces the ``sqlalchemy.url``
# entry in alembic.ini.
# ---------------------------------------------------------------------------
settings = get_settings()
target_metadata = Base.metadata
from app.models import *  # noqa: F401,F403 – import all model modules to ensure they're registered with the metadata
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# ---------------------------------------------------------------------------
# Async engine creation helpers.
# ---------------------------------------------------------------------------
def run_migrations_offline() -> None:
    """Run migrations in "offline" mode.

    This configures the context with just a URL and does not require an active
    DB connection.  It is primarily useful for generating SQL scripts.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection) -> None:
    """Run migrations against an existing connection.

    ``connection`` is an ``AsyncConnection`` obtained from the async engine.
    """
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in "online" mode using an async engine.
    """
    # Create an async engine from the URL in the config.
    connectable = AsyncEngine(
        engine_from_config(
            config.get_section(config.config_ini_section, {}),
            prefix="sqlalchemy.",
            poolclass=pool.NullPool,
            future=True,
        )
    )

    async def run() -> None:
        async with connectable.connect() as connection:
            await connection.run_sync(do_run_migrations)

    asyncio.run(run())

# ---------------------------------------------------------------------------
# Determine which mode to run in.
# ---------------------------------------------------------------------------
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
