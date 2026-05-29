"""Main entry point — start the HTTP API (optionally Discord bot in background)."""
from __future__ import annotations

import asyncio
import sys
import threading
from pathlib import Path

import uvicorn

# Ensure project root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import settings, logger


def _maybe_start_discord():
    """Start Discord bot in a daemon thread if token is set."""
    if settings.DISCORD_TOKEN:
        from bots import run_discord_bot
        t = threading.Thread(target=run_discord_bot, daemon=True)
        t.start()
        logger.info("Discord bot thread started")


async def _main():
    logger.info(
        "Booting Aftersales Agent Hub | discord={}",
        bool(settings.DISCORD_TOKEN),
    )
    _maybe_start_discord()

    from api import create_app
    app = create_app()
    config = uvicorn.Config(
        app, host=settings.API_HOST, port=settings.API_PORT, log_level="info"
    )
    server = uvicorn.Server(config)
    await server.serve()


if __name__ == "__main__":
    asyncio.run(_main())
