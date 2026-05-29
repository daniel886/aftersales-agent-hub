"""Shared pytest fixtures for DB/path isolation."""
from __future__ import annotations

import os
import uuid
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def _isolated_paths(monkeypatch, tmp_path):
    """Every test gets its own DB, Chroma, and log paths under /tmp."""
    base = Path(f"/tmp/aftersales-test-{uuid.uuid4().hex}")
    base.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{base}/hub.db")
    monkeypatch.setenv("CHROMA_PERSIST_DIR", str(base / "chroma"))
    monkeypatch.setenv("LOG_DIR", str(base / "logs"))
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-fake")
    # Force settings reload
    from config.settings import Settings
    fresh = Settings()
    monkeypatch.setattr("config.settings", fresh)
    monkeypatch.setattr("config.settings.DATABASE_URL", fresh.DATABASE_URL)
    yield
