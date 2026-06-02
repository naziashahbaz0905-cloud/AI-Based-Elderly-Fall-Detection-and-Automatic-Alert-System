from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from app.utils.config import get_settings
from app.utils.helpers import ensure_directory


def configure_logging() -> None:
    settings = get_settings()
    log_dir = settings.resolved_logs_dir
    ensure_directory(log_dir)

    logger = logging.getLogger()
    if logger.handlers:
        return

    logger.setLevel(logging.DEBUG if settings.debug else logging.INFO)

    formatter = logging.Formatter(
        fmt='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        log_dir / 'app.log',
        maxBytes=2_000_000,
        backupCount=5,
        encoding='utf-8',
    )
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
