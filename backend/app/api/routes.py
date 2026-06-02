from __future__ import annotations

import csv
import io
import time
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, WebSocket
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.orm import Session
from starlette.websockets import WebSocketDisconnect

from app.database import crud
from app.database.session import db_session_scope, get_db
from app.utils.schemas import FallEventRead, HealthResponse, StatsResponse, SystemLogRead

router = APIRouter()


@router.get('/health', response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    service = request.app.state.video_service
    started_at = request.app.state.started_at
    uptime = max(0.0, time.time() - started_at)
    return HealthResponse(
        status='ok',
        timestamp=datetime.now(timezone.utc),
        uptime_seconds=uptime,
        camera_active=service.camera_active,
    )


@router.get('/events', response_model=list[FallEventRead])
def list_events(
    db: Annotated[Session, Depends(get_db)],
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    start: datetime | None = Query(default=None),
    end: datetime | None = Query(default=None),
    alert_sent: bool | None = Query(default=None),
) -> list[FallEventRead]:
    events = crud.list_fall_events(db, limit=limit, offset=offset, start=start, end=end, alert_sent=alert_sent)
    return [FallEventRead.model_validate(event) for event in events]


@router.get('/logs', response_model=list[SystemLogRead])
def list_logs(
    db: Annotated[Session, Depends(get_db)],
    limit: int = Query(default=100, ge=1, le=1000),
) -> list[SystemLogRead]:
    logs = crud.list_recent_logs(db, limit=limit)
    return [SystemLogRead.model_validate(item) for item in logs]


@router.get('/stats', response_model=StatsResponse)
def stats(db: Annotated[Session, Depends(get_db)]) -> StatsResponse:
    values = crud.get_stats(db)
    return StatsResponse(**values)


@router.get('/status')
def status(request: Request) -> dict:
    service = request.app.state.video_service
    snapshot = service.get_status_snapshot()
    if snapshot.get('last_frame_time'):
        snapshot['last_frame_time'] = snapshot['last_frame_time'].isoformat()
    return snapshot


def _mjpeg_stream(request: Request):
    service = request.app.state.video_service
    frame_delay = 1.0 / max(5, request.app.state.settings.frame_fps)

    while True:
        frame = service.get_latest_frame()
        if frame is not None:
            yield (
                b'--frame\r\n'
                b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n'
            )
        time.sleep(frame_delay)


@router.get('/stream')
def stream(request: Request) -> StreamingResponse:
    return StreamingResponse(
        _mjpeg_stream(request),
        media_type='multipart/x-mixed-replace; boundary=frame',
    )


@router.get('/events/export')
def export_events_csv(
    db: Annotated[Session, Depends(get_db)],
    start: datetime | None = Query(default=None),
    end: datetime | None = Query(default=None),
    alert_sent: bool | None = Query(default=None),
) -> Response:
    events = crud.list_fall_events(db, limit=20000, offset=0, start=start, end=end, alert_sent=alert_sent)

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(['id', 'timestamp', 'confidence_score', 'screenshot_path', 'alert_sent', 'notes'])

    for event in events:
        writer.writerow(
            [
                event.id,
                event.timestamp.isoformat() if event.timestamp else '',
                f'{event.confidence_score:.3f}',
                event.screenshot_path or '',
                event.alert_sent,
                event.notes or '',
            ]
        )

    output = buffer.getvalue()
    return Response(
        content=output,
        media_type='text/csv',
        headers={'Content-Disposition': 'attachment; filename=fall_events.csv'},
    )


@router.post('/test-alert')
def test_alert(request: Request) -> dict:
    service = request.app.state.video_service
    success = service.alert_service.send_test_alert()

    with db_session_scope() as db:
        crud.create_system_log(
            db,
            event_type='test_alert',
            message='Manual email test alert requested via API.',
        )

    if not success:
        raise HTTPException(status_code=500, detail='Email test alert failed. Check SMTP credentials.')

    return {'success': True, 'message': 'Email test alert sent successfully.'}


@router.websocket('/ws/alerts')
async def alerts_websocket(websocket: WebSocket) -> None:
    manager = websocket.app.state.ws_manager
    await manager.connect_alert(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_alert(websocket)
    except Exception:
        manager.disconnect_alert(websocket)


@router.websocket('/ws/live-status')
async def status_websocket(websocket: WebSocket) -> None:
    manager = websocket.app.state.ws_manager
    await manager.connect_status(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_status(websocket)
    except Exception:
        manager.disconnect_status(websocket)
