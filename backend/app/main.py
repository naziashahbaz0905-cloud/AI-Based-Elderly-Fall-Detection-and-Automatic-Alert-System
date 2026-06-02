from __future__ import annotations

import asyncio
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.api.websocket_manager import WebSocketManager
from app.camera.stream_processor import VideoProcessingService
from app.database.session import init_db
from app.utils.config import get_settings
from app.utils.helpers import ensure_directory
from app.utils.logger import configure_logging

configure_logging()
settings = get_settings()


@asynccontextmanager
async def lifespan(application: FastAPI):
    init_db()

    ws_manager = WebSocketManager()
    ws_manager.bind_loop(asyncio.get_running_loop())

    video_service = VideoProcessingService(ws_manager=ws_manager)
    video_service.start()

    application.state.settings = settings
    application.state.ws_manager = ws_manager
    application.state.video_service = video_service
    application.state.started_at = time.time()

    try:
        yield
    finally:
        video_service.stop()


app = FastAPI(
    title=settings.app_name,
    version='1.0.0',
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

screenshot_dir = ensure_directory(settings.resolved_screenshot_dir)
app.mount('/screenshots', StaticFiles(directory=screenshot_dir), name='screenshots')

app.include_router(router)


@app.get('/')
def root() -> dict:
    return {
        'message': settings.app_name,
        'docs': '/docs',
        'health': '/health',
    }
