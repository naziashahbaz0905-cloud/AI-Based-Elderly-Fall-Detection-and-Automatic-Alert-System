from __future__ import annotations

import logging
from contextlib import contextmanager
from collections.abc import Generator

from app.database.base import Base, SessionLocal, engine
from app.utils.config import get_settings
from app.utils.helpers import ensure_directory

logger = logging.getLogger(__name__)


def init_db() -> None:
    settings = get_settings()
    if settings.sqlite_file:
        ensure_directory(settings.sqlite_file.parent)
    Base.metadata.create_all(bind=engine)
    logger.info('Database initialized successfully.')


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def db_session_scope() -> Generator:
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
