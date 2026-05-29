"""FastAPI app factory with lifespan."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from config import logger
from database import init_db
from scheduler import start as sched_start, shutdown as sched_shutdown


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=== Aftersales Agent Hub starting ===")
    await init_db()
    sched_start()
    yield
    sched_shutdown()
    logger.info("=== Aftersales Agent Hub shutting down ===")


def create_app() -> FastAPI:
    app = FastAPI(
        title="Aftersales Agent Hub",
        version="0.1.0",
        lifespan=lifespan,
    )
    from .routes import router
    app.include_router(router, prefix="/api/v1")
    return app
