"""Loguru logger initialisation."""
from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger as _logger

from .settings import settings

_initialised = False


def setup_logger():
    global _initialised
    if _initialised:
        return _logger
    log_dir = Path(settings.LOG_DIR)
    log_dir.mkdir(parents=True, exist_ok=True)
    _logger.remove()
    fmt = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "{message}"
    )
    _logger.add(sys.stderr, level="INFO", format=fmt)
    _logger.add(log_dir / "app.log", level="INFO", rotation="10 MB", retention=5)
    _logger.info(
        "Logger initialized | level=INFO | file={}", log_dir / "app.log"
    )
    _initialised = True
    return _logger


logger = setup_logger()
