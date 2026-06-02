from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]
load_dotenv(ROOT_DIR / '.env')


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    app_name: str = 'AI-Based Elderly Fall Detection and Automatic Alert System'
    environment: str = Field(default='development', alias='ENVIRONMENT')
    debug: bool = Field(default=False, alias='DEBUG')

    host: str = Field(default='0.0.0.0', alias='HOST')
    port: int = Field(default=8000, alias='PORT')
    frontend_origin: str = Field(default='http://localhost:5173', alias='FRONTEND_ORIGIN')

    camera_index: int = Field(default=0, alias='CAMERA_INDEX')
    frame_width: int = Field(default=640, alias='FRAME_WIDTH')
    frame_height: int = Field(default=480, alias='FRAME_HEIGHT')
    frame_fps: int = Field(default=20, alias='FRAME_FPS')
    jpeg_quality: int = Field(default=80, alias='JPEG_QUALITY')

    database_url: str = Field(default='sqlite:///./elderly_fall_detection.db', alias='DATABASE_URL')

    screenshot_dir: str = Field(default='screenshots', alias='SCREENSHOT_DIR')
    logs_dir: str = Field(default='logs', alias='LOGS_DIR')

    alert_message_prefix: str = Field(default='Emergency Alert! Possible fall detected.', alias='ALERT_MESSAGE_PREFIX')

    smtp_host: str = Field(default='', alias='SMTP_HOST')
    smtp_port: int = Field(default=587, alias='SMTP_PORT')
    smtp_user: str = Field(default='', alias='SMTP_USER')
    smtp_password: str = Field(default='', alias='SMTP_PASSWORD')
    smtp_use_tls: bool = Field(default=True, alias='SMTP_USE_TLS')
    smtp_use_ssl: bool = Field(default=False, alias='SMTP_USE_SSL')
    email_sender: str = Field(default='', alias='EMAIL_SENDER')
    email_recipients: str = Field(default='', alias='EMAIL_RECIPIENTS')
    email_subject_prefix: str = Field(default='Fall Alert', alias='EMAIL_SUBJECT_PREFIX')

    angle_horizontal_threshold: float = Field(default=60.0, alias='ANGLE_HORIZONTAL_THRESHOLD')
    angle_upright_threshold: float = Field(default=35.0, alias='ANGLE_UPRIGHT_THRESHOLD')
    head_drop_velocity_threshold: float = Field(default=0.22, alias='HEAD_DROP_VELOCITY_THRESHOLD')
    motion_velocity_threshold: float = Field(default=0.03, alias='MOTION_VELOCITY_THRESHOLD')
    inactivity_seconds: float = Field(default=2.5, alias='INACTIVITY_SECONDS')
    fall_confirmation_window: float = Field(default=1.8, alias='FALL_CONFIRMATION_WINDOW')
    cooldown_seconds: int = Field(default=20, alias='COOLDOWN_SECONDS')
    min_fall_confidence: float = Field(default=0.55, alias='MIN_FALL_CONFIDENCE')

    enable_sound_alarm: bool = Field(default=True, alias='ENABLE_SOUND_ALARM')

    @property
    def root_dir(self) -> Path:
        return ROOT_DIR

    @property
    def resolved_screenshot_dir(self) -> Path:
        path = Path(self.screenshot_dir)
        if not path.is_absolute():
            path = self.root_dir / path
        return path

    @property
    def resolved_logs_dir(self) -> Path:
        path = Path(self.logs_dir)
        if not path.is_absolute():
            path = self.root_dir / path
        return path

    @property
    def sqlite_file(self) -> Path | None:
        if not self.database_url.startswith('sqlite:///'):
            return None
        db_path = self.database_url.replace('sqlite:///', '', 1)
        path = Path(db_path)
        if not path.is_absolute():
            path = Path(os.getcwd()) / path
        return path


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
