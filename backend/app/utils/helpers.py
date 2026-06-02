from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


def format_local_timestamp(dt: datetime | None = None) -> str:
    timestamp = dt or utc_now()
    return timestamp.astimezone().strftime('%Y-%m-%d %I:%M:%S %p')


def slug_timestamp(dt: datetime | None = None) -> str:
    timestamp = dt or utc_now()
    return timestamp.strftime('%Y%m%d_%H%M%S_%f')
