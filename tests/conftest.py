import pytest

from demo_bot import db


@pytest.fixture
async def session():
    engine = db.make_engine("sqlite+aiosqlite:///:memory:")
    await db.init_db(engine)
    session_factory = db.make_session_factory(engine)
    async with session_factory() as session:
        yield session
    await engine.dispose()
