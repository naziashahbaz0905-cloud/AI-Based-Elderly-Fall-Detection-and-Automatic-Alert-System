from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.models import FallEvent, SystemLog


def create_fall_event(
    db: Session,
    confidence_score: float,
    screenshot_path: str | None,
    alert_sent: bool,
    notes: str | None = None,
) -> FallEvent:
    event = FallEvent(
        confidence_score=confidence_score,
        screenshot_path=screenshot_path,
        alert_sent=alert_sent,
        notes=notes,
    )
    db.add(event)
    db.flush()
    db.refresh(event)
    return event


def create_system_log(db: Session, event_type: str, message: str) -> SystemLog:
    log = SystemLog(event_type=event_type, message=message)
    db.add(log)
    db.flush()
    db.refresh(log)
    return log


def list_fall_events(
    db: Session,
    limit: int = 50,
    offset: int = 0,
    start: datetime | None = None,
    end: datetime | None = None,
    alert_sent: bool | None = None,
) -> list[FallEvent]:
    stmt = select(FallEvent)

    if start:
        stmt = stmt.where(FallEvent.timestamp >= start)
    if end:
        stmt = stmt.where(FallEvent.timestamp <= end)
    if alert_sent is not None:
        stmt = stmt.where(FallEvent.alert_sent == alert_sent)

    stmt = stmt.order_by(FallEvent.timestamp.desc()).offset(offset).limit(limit)
    return list(db.scalars(stmt).all())


def get_stats(db: Session) -> dict:
    total_falls = db.scalar(select(func.count(FallEvent.id))) or 0
    alerts_sent = db.scalar(select(func.count(FallEvent.id)).where(FallEvent.alert_sent.is_(True))) or 0
    avg_confidence = db.scalar(select(func.avg(FallEvent.confidence_score))) or 0.0

    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    falls_today = db.scalar(select(func.count(FallEvent.id)).where(FallEvent.timestamp >= today_start)) or 0

    last_fall_time = db.scalar(select(FallEvent.timestamp).order_by(FallEvent.timestamp.desc()).limit(1))
    system_logs = db.scalar(select(func.count(SystemLog.id))) or 0

    return {
        'total_falls': int(total_falls),
        'alerts_sent': int(alerts_sent),
        'avg_confidence': float(avg_confidence),
        'falls_today': int(falls_today),
        'last_fall_time': last_fall_time,
        'system_logs': int(system_logs),
    }


def list_recent_logs(db: Session, limit: int = 100) -> list[SystemLog]:
    stmt = select(SystemLog).order_by(SystemLog.timestamp.desc()).limit(limit)
    return list(db.scalars(stmt).all())
