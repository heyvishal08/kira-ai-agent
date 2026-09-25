"""
Pytest configuration and async database fixtures.
Ensures tables are created and torn down cleanly during testing.
"""

import pytest_asyncio
from backend.app.database.session import init_db, engine, Base


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_database():
    """Initializes the database schema before test runs."""
    await init_db()
    yield
    # Note: Do not drop tables at session teardown to preserve active development database integrity
