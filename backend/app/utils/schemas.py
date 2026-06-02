from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class HealthResponse(BaseModel):
    status: Literal['ok']
    timestamp: datetime
    uptime_seconds: float
    camera_active: bool


class FallEventRead(BaseModel):
    id: int
    timestamp: datetime
    confidence_score: float
    screenshot_path: str | None
    alert_sent: bool
    notes: str | None

    model_config = ConfigDict(from_attributes=True)


class SystemLogRead(BaseModel):
    id: int
    event_type: str
    message: str
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


class StatsResponse(BaseModel):
    total_falls: int
    alerts_sent: int
    avg_confidence: float
    falls_today: int
    last_fall_time: datetime | None
    system_logs: int


class AlertPayload(BaseModel):
    type: str = Field(default='fall_alert')
    event_id: int
    confidence_score: float
    timestamp: datetime
    message: str
    screenshot_url: str | None


class LiveStatusPayload(BaseModel):
    camera_active: bool
    person_visible: bool
    posture: str
    body_angle: float
    confidence_score: float
    motion_velocity: float
    head_drop_velocity: float
    cooldown_remaining: float
    last_frame_time: datetime | None
