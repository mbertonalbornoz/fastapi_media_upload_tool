import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from fastapi_users.db import SQLAlchemyUserDatabase

from app import db as db_module


def test_create_db_and_tables_calls_metadata_create_all(monkeypatch):
    captured = {}

    class FakeConn:
        async def run_sync(self, fn):
            captured["fn"] = fn

    class FakeBeginContext:
        async def __aenter__(self):
            return FakeConn()

        async def __aexit__(self, exc_type, exc, tb):
            return False

    fake_engine = SimpleNamespace(begin=lambda: FakeBeginContext())
    monkeypatch.setattr(db_module, "engine", fake_engine)

    asyncio.run(db_module.create_db_and_tables())

    assert callable(captured["fn"])


def test_get_async_session_yields_session(monkeypatch):
    fake_session = object()

    class FakeSessionContext:
        async def __aenter__(self):
            return fake_session

        async def __aexit__(self, exc_type, exc, tb):
            return False

    monkeypatch.setattr(db_module, "async_session_maker", lambda: FakeSessionContext())

    async def _run():
        gen = db_module.get_async_session()
        yielded = await anext(gen)
        await gen.aclose()
        return yielded

    yielded = asyncio.run(_run())
    assert yielded is fake_session


def test_get_user_db_returns_sqlalchemy_user_database():
    fake_session = AsyncMock()

    async def _run():
        gen = db_module.get_user_db(fake_session)
        user_db = await anext(gen)
        await gen.aclose()
        return user_db

    user_db = asyncio.run(_run())

    assert isinstance(user_db, SQLAlchemyUserDatabase)


