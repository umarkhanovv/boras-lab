"""User repository – low‑level DB operations.

All functions accept an ``AsyncSession`` instance and perform a single query or
mutation.  Higher‑level business logic lives in the service layer.
"""

from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import select, update, exists
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import Base
from ..models import User


async def get_by_id(db: AsyncSession, user_id: uuid.UUID) -> Optional[User]:
    """Return a ``User`` instance by primary key or ``None``.
    """
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_by_email(db: AsyncSession, email: str) -> Optional[User]:
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def exists_by_email(db: AsyncSession, email: str) -> bool:
    result = await db.execute(select(exists().where(User.email == email)))
    return result.scalar()


async def create(db: AsyncSession, *, email: str, password_hash: str, role: str) -> User:
    """Insert a new user row and return the ORM instance.

    The function ``flush``es the session so the generated UUID is available
    immediately.  Caller must ``commit`` the transaction.
    """
    user = User(
        email=email,
        password_hash=password_hash,
        role=role,
    )
    db.add(user)
    await db.flush()  # populate PK
    return user


async def update(db: AsyncSession, user_id: uuid.UUID, **kwargs) -> User:
    """Update fields on a user and return the refreshed instance.
    """
    await db.execute(update(User).where(User.id == user_id).values(**kwargs))
    await db.refresh(await get_by_id(db, user_id))
    return await get_by_id(db, user_id)  # type: ignore
