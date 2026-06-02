from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import cv2
import mediapipe as mp
import numpy as np

from app.utils.constants import TRACKED_LANDMARKS


@dataclass(slots=True)
class LandmarkPoint:
    x: float
    y: float
    z: float
    visibility: float


@dataclass(slots=True)
class PoseFrame:
    landmarks: dict[int, LandmarkPoint]
    person_visible: bool


class PoseEstimator:
    def __init__(self, min_detection_confidence: float = 0.5, min_tracking_confidence: float = 0.5) -> None:
        # MediaPipe package layout can differ across versions/platform wheels.
        mp_solutions = None
        if hasattr(mp, 'solutions'):
            mp_solutions = mp.solutions
        else:
            try:
                import mediapipe.solutions as mp_solutions  # type: ignore[no-redef]
            except Exception:
                try:
                    from mediapipe.python import solutions as mp_solutions  # type: ignore[no-redef]
                except Exception as exc:
                    raise RuntimeError(
                        'MediaPipe Pose import failed. Please install official mediapipe package.'
                    ) from exc

        self._mp_pose = mp_solutions.pose
        self._pose = self._mp_pose.Pose(
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
            model_complexity=1,
        )
        self._drawer = mp_solutions.drawing_utils
        self._drawer_styles = mp_solutions.drawing_styles

    def process(self, frame: np.ndarray) -> tuple[np.ndarray, PoseFrame]:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._pose.process(rgb_frame)

        annotated_frame = frame.copy()
        landmarks: dict[int, LandmarkPoint] = {}

        if results.pose_landmarks:
            for idx, lm in enumerate(results.pose_landmarks.landmark):
                if idx in TRACKED_LANDMARKS:
                    landmarks[idx] = LandmarkPoint(
                        x=lm.x,
                        y=lm.y,
                        z=lm.z,
                        visibility=lm.visibility,
                    )

            self._drawer.draw_landmarks(
                image=annotated_frame,
                landmark_list=results.pose_landmarks,
                connections=self._mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=self._drawer_styles.get_default_pose_landmarks_style(),
            )

        person_visible = bool(landmarks)
        return annotated_frame, PoseFrame(landmarks=landmarks, person_visible=person_visible)

    def close(self) -> None:
        self._pose.close()
