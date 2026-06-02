from __future__ import annotations

import logging
import threading
import time
from datetime import datetime, timezone

import cv2

from app.alerts.email_service import EmailAlertService
from app.api.websocket_manager import WebSocketManager
from app.database import crud
from app.database.session import db_session_scope
from app.detection.fall_detector import DetectionResult, FallDetector
from app.pose.pose_estimator import PoseEstimator
from app.utils.config import get_settings
from app.utils.helpers import ensure_directory, slug_timestamp

logger = logging.getLogger(__name__)


class VideoProcessingService:
    def __init__(self, ws_manager: WebSocketManager) -> None:
        self.settings = get_settings()
        self.ws_manager = ws_manager

        self.pose_estimator = PoseEstimator()
        self.fall_detector = FallDetector()
        self.alert_service = EmailAlertService()

        self._capture: cv2.VideoCapture | None = None
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()

        self._frame_lock = threading.Lock()
        self._latest_frame_jpeg: bytes | None = None
        self._latest_frame_time: datetime | None = None

        self._status_lock = threading.Lock()
        self._status: dict[str, object] = {
            'camera_active': False,
            'person_visible': False,
            'posture': 'unknown',
            'body_angle': 0.0,
            'confidence_score': 0.0,
            'motion_velocity': 0.0,
            'head_drop_velocity': 0.0,
            'cooldown_remaining': 0.0,
            'last_frame_time': None,
        }

        self._last_status_push = 0.0
        self._screenshot_dir = ensure_directory(self.settings.resolved_screenshot_dir)

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, name='video-processing-thread', daemon=True)
        self._thread.start()
        logger.info('Video processing service started.')

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=3)

        if self._capture is not None:
            self._capture.release()
            self._capture = None

        self.pose_estimator.close()
        logger.info('Video processing service stopped.')

    def get_latest_frame(self) -> bytes | None:
        with self._frame_lock:
            return self._latest_frame_jpeg

    def get_status_snapshot(self) -> dict[str, object]:
        with self._status_lock:
            return dict(self._status)

    @property
    def camera_active(self) -> bool:
        status = self.get_status_snapshot()
        return bool(status['camera_active'])

    def _run(self) -> None:
        self._capture = cv2.VideoCapture(self.settings.camera_index)
        self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.settings.frame_width)
        self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.settings.frame_height)
        self._capture.set(cv2.CAP_PROP_FPS, self.settings.frame_fps)

        if not self._capture.isOpened():
            self._update_status(camera_active=False)
            self._save_system_log('camera_error', 'Webcam unavailable. Check device permissions or camera index.')
            logger.error('Could not open webcam at index %s.', self.settings.camera_index)
            return

        self._update_status(camera_active=True)
        self._save_system_log('camera_started', 'Webcam stream started successfully.')

        while not self._stop_event.is_set():
            ok, frame = self._capture.read()
            if not ok:
                time.sleep(0.05)
                continue

            timestamp = time.time()
            annotated_frame, pose_frame = self.pose_estimator.process(frame)
            detection_result = self.fall_detector.process(pose_frame, timestamp)

            self._draw_overlay(annotated_frame, detection_result)

            if detection_result.is_fall:
                self._handle_fall_event(annotated_frame, detection_result)

            frame_time = datetime.now(timezone.utc)
            encoded = self._encode_frame(annotated_frame)
            if encoded:
                with self._frame_lock:
                    self._latest_frame_jpeg = encoded
                    self._latest_frame_time = frame_time

            self._update_status(
                camera_active=True,
                person_visible=pose_frame.person_visible,
                posture=detection_result.posture,
                body_angle=round(detection_result.body_angle, 2),
                confidence_score=detection_result.confidence_score,
                motion_velocity=round(detection_result.motion_velocity, 4),
                head_drop_velocity=round(detection_result.head_drop_velocity, 4),
                cooldown_remaining=round(detection_result.cooldown_remaining, 2),
                last_frame_time=frame_time,
            )

            if timestamp - self._last_status_push > 0.5:
                status_payload = self.get_status_snapshot()
                last_frame = status_payload.get('last_frame_time')
                if isinstance(last_frame, datetime):
                    status_payload['last_frame_time'] = last_frame.isoformat()
                self.ws_manager.push_status_from_thread(status_payload)
                self._last_status_push = timestamp

        self._update_status(camera_active=False)

    def _encode_frame(self, frame) -> bytes | None:
        try:
            success, buffer = cv2.imencode(
                '.jpg',
                frame,
                [int(cv2.IMWRITE_JPEG_QUALITY), self.settings.jpeg_quality],
            )
            if not success:
                return None
            return buffer.tobytes()
        except Exception as exc:
            logger.exception('Failed to encode frame: %s', exc)
            return None

    def _handle_fall_event(self, frame, result: DetectionResult) -> None:
        screenshot_file = self._screenshot_dir / f'fall_{slug_timestamp()}.jpg'
        screenshot_rel_path = f'screenshots/{screenshot_file.name}'

        cv2.imwrite(str(screenshot_file), frame)

        alert_sent = self.alert_service.send_fall_alert(
            confidence=result.confidence_score,
            screenshot_path=screenshot_file,
        )

        notes = (
            f"posture={result.posture}, angle={result.body_angle:.2f}, motion={result.motion_velocity:.4f}, "
            f"head_drop={result.head_drop_velocity:.4f}"
        )

        with db_session_scope() as db:
            event = crud.create_fall_event(
                db=db,
                confidence_score=result.confidence_score,
                screenshot_path=screenshot_rel_path,
                alert_sent=alert_sent,
                notes=notes,
            )
            crud.create_system_log(
                db=db,
                event_type='fall_detected',
                message=(
                    f'Fall event #{event.id} | confidence={result.confidence_score:.2f} '
                    f'| email_sent={alert_sent}'
                ),
            )

        payload = {
            'type': 'fall_alert',
            'event_id': event.id,
            'confidence_score': result.confidence_score,
            'timestamp': event.timestamp.isoformat(),
            'message': 'Possible fall detected. Emergency alert triggered.',
            'screenshot_url': f"/{screenshot_rel_path}",
        }
        self.ws_manager.push_alert_from_thread(payload)

    def _save_system_log(self, event_type: str, message: str) -> None:
        try:
            with db_session_scope() as db:
                crud.create_system_log(db=db, event_type=event_type, message=message)
        except Exception as exc:
            logger.exception('Failed to write system log (%s): %s', event_type, exc)

    def _draw_overlay(self, frame, result: DetectionResult) -> None:
        color = (0, 200, 0)
        if result.posture == 'horizontal':
            color = (0, 165, 255)
        if result.is_fall:
            color = (0, 0, 255)

        cv2.putText(frame, f'Posture: {result.posture}', (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        cv2.putText(frame, f'Angle: {result.body_angle:.1f}', (10, 52), cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2)
        cv2.putText(frame, f'Confidence: {result.confidence_score:.2f}', (10, 79), cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2)
        cv2.putText(
            frame,
            f'Motion: {result.motion_velocity:.4f} | HeadDrop: {result.head_drop_velocity:.4f}',
            (10, 132),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (220, 220, 220),
            2,
        )

        debug_items = [
            ('Horizontal', result.horizontal_condition),
            ('HeadDrop', result.head_drop_condition),
            ('Transition', result.sudden_transition_condition),
            ('Inactivity', result.inactivity_condition),
            ('Confidence', result.confidence_condition),
        ]

        y = 158
        for label, state in debug_items:
            state_text = 'PASS' if state else 'FAIL'
            state_color = (60, 210, 60) if state else (40, 120, 255)
            cv2.putText(
                frame,
                f'{label}: {state_text}',
                (10, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                state_color,
                2,
            )
            y += 24

        if result.cooldown_remaining > 0:
            cv2.putText(
                frame,
                f'Cooldown: {result.cooldown_remaining:.1f}s',
                (10, y + 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 0),
                2,
            )

        if result.is_fall:
            cv2.rectangle(frame, (5, 5), (self.settings.frame_width - 5, self.settings.frame_height - 5), (0, 0, 255), 3)
            cv2.putText(frame, 'FALL DETECTED', (10, self.settings.frame_height - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 3)

    def _update_status(self, **updates: object) -> None:
        with self._status_lock:
            self._status.update(updates)
