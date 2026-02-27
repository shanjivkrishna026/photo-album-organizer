"""Dependency injection and common dependencies"""
from sqlalchemy.ext.asyncio import AsyncSession

# Placeholder for db - will be set by main.py
_async_session = None


def set_async_session(session_maker):
    """Set the async session maker"""
    global _async_session
    _async_session = session_maker


async def get_db() -> AsyncSession:
    """Dependency to get database session"""
    if _async_session is None:
        raise RuntimeError("Database session not initialized")
    async with _async_session() as session:
        yield session
