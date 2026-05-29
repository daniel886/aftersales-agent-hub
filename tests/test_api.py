"""Tests for the FastAPI endpoints."""
from __future__ import annotations

import pytest
from httpx import AsyncClient, ASGITransport

from api import create_app


@pytest.fixture
def app():
    return create_app()


@pytest.mark.asyncio
async def test_health(app):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_chat_validation(app):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/api/v1/chat", json={"user_key": "x", "message": ""})
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_chat_ok(app):
    from database.db import reset_engine
    reset_engine()
    from database import init_db
    await init_db()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/api/v1/chat", json={"user_key": "web:test", "message": "hello"})
    assert resp.status_code == 200
    assert "reply" in resp.json()


@pytest.mark.asyncio
async def test_memory_reset(app):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        resp = await ac.post("/api/v1/memory/reset?user_key=web:test")
    assert resp.status_code == 200
    assert resp.json()["status"] == "cleared"
