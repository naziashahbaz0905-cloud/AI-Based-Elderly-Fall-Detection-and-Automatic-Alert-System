from __future__ import annotations

from dataclasses import dataclass
from math import atan2, degrees, hypot

from app.pose.pose_estimator import PoseFrame
from app.utils.config import get_settings
from app.utils.constants import (
    LEFT_HIP,
    LEFT_SHOULDER,
    NOSE,
    RIGHT_HIP,
    RIGHT_SHOULDER,
)


@dataclass(slots=True)
class DetectionResult:
    is_fall: bool
    confidence_score: float
    posture: str
    body_angle: float
    motion_velocity: float
    head_drop_velocity: float
    cooldown_remaining: float
    horizontal_condition: bool
    head_drop_condition: bool
    sudden_transition_condition: bool
    inactivity_condition: bool
    confidence_condition: bool


class FallDetector:
    def __init__(self) -> None:
        self.settings = get_settings()

        self._prev_timestamp: float | None = None
        self._prev_head_y: float | None = None
        self._prev_center: tuple[float, float] | None = None
        self._prev_angle: float | None = None

        self._suspected_since: float | None = None
        self._max_suspected_confidence: float = 0.0
        self._last_fall_time: float | None = None

    def process(self, pose: PoseFrame, timestamp: float) -> DetectionResult:
        required = [NOSE, LEFT_SHOULDER, RIGHT_SHOULDER, LEFT_HIP, RIGHT_HIP]
        if not pose.person_visible or not all(idx in pose.landmarks for idx in required):
            self._reset_motion_cache(timestamp)
            return DetectionResult(
                is_fall=False,
                confidence_score=0.0,
                posture='no_person',
                body_angle=0.0,
                motion_velocity=0.0,
                head_drop_velocity=0.0,
                cooldown_remaining=self.cooldown_remaining(timestamp),
                horizontal_condition=False,
                head_drop_condition=False,
                sudden_transition_condition=False,
                inactivity_condition=False,
                confidence_condition=False,
            )

        nose = pose.landmarks[NOSE]
        left_shoulder = pose.landmarks[LEFT_SHOULDER]
        right_shoulder = pose.landmarks[RIGHT_SHOULDER]
        left_hip = pose.landmarks[LEFT_HIP]
        right_hip = pose.landmarks[RIGHT_HIP]

        shoulder_mid = ((left_shoulder.x + right_shoulder.x) / 2.0, (left_shoulder.y + right_shoulder.y) / 2.0)
        hip_mid = ((left_hip.x + right_hip.x) / 2.0, (left_hip.y + right_hip.y) / 2.0)
        center = ((shoulder_mid[0] + hip_mid[0]) / 2.0, (shoulder_mid[1] + hip_mid[1]) / 2.0)

        dx = shoulder_mid[0] - hip_mid[0]
        dy = shoulder_mid[1] - hip_mid[1]
        body_angle = degrees(atan2(abs(dx), abs(dy) + 1e-6))

        posture = self._classify_posture(body_angle)

        dt = 0.0
        motion_velocity = 0.0
        head_drop_velocity = 0.0
        angle_change_velocity = 0.0

        if self._prev_timestamp is not None:
            dt = max(timestamp - self._prev_timestamp, 1e-6)

        if self._prev_center and dt > 0:
            motion_velocity = hypot(center[0] - self._prev_center[0], center[1] - self._prev_center[1]) / dt

        if self._prev_head_y is not None and dt > 0:
            head_drop_velocity = (nose.y - self._prev_head_y) / dt

        if self._prev_angle is not None and dt > 0:
            angle_change_velocity = (body_angle - self._prev_angle) / dt

        sudden_transition = bool(
            self._prev_angle is not None
            and self._prev_angle < self.settings.angle_upright_threshold
            and body_angle >= self.settings.angle_horizontal_threshold
            and angle_change_velocity > 25.0
        )

        horizontal_condition = body_angle >= self.settings.angle_horizontal_threshold
        head_drop_condition = head_drop_velocity >= self.settings.head_drop_velocity_threshold
        inactivity_condition = motion_velocity <= self.settings.motion_velocity_threshold

        confidence = self._confidence_score(
            body_angle=body_angle,
            head_drop_velocity=head_drop_velocity,
            motion_velocity=motion_velocity,
            sudden_transition=sudden_transition,
        )

        in_cooldown = self.cooldown_remaining(timestamp) > 0
        is_fall = False

        if in_cooldown:
            self._reset_suspected()
        else:
            if self._suspected_since is None:
                if horizontal_condition and (head_drop_condition or sudden_transition):
                    self._suspected_since = timestamp
                    self._max_suspected_confidence = confidence
            else:
                if horizontal_condition:
                    self._max_suspected_confidence = max(self._max_suspected_confidence, confidence)
                    suspected_duration = timestamp - self._suspected_since

                    if (
                        suspected_duration >= self.settings.inactivity_seconds
                        and inactivity_condition
                        and self._max_suspected_confidence >= self.settings.min_fall_confidence
                    ):
                        is_fall = True
                    elif (
                        suspected_duration
                        > self.settings.inactivity_seconds + self.settings.fall_confirmation_window
                    ):
                        self._reset_suspected()
                else:
                    self._reset_suspected()

        if is_fall:
            self._last_fall_time = timestamp
            self._reset_suspected()

        self._prev_timestamp = timestamp
        self._prev_center = center
        self._prev_head_y = nose.y
        self._prev_angle = body_angle

        return DetectionResult(
            is_fall=is_fall,
            confidence_score=confidence,
            posture=posture,
            body_angle=body_angle,
            motion_velocity=motion_velocity,
            head_drop_velocity=head_drop_velocity,
            cooldown_remaining=self.cooldown_remaining(timestamp),
            horizontal_condition=horizontal_condition,
            head_drop_condition=head_drop_condition,
            sudden_transition_condition=sudden_transition,
            inactivity_condition=inactivity_condition,
            confidence_condition=confidence >= self.settings.min_fall_confidence,
        )

    def cooldown_remaining(self, timestamp: float) -> float:
        if self._last_fall_time is None:
            return 0.0
        elapsed = timestamp - self._last_fall_time
        return max(0.0, float(self.settings.cooldown_seconds) - elapsed)

    def _classify_posture(self, angle: float) -> str:
        if angle < self.settings.angle_upright_threshold:
            return 'upright'
        if angle < self.settings.angle_horizontal_threshold:
            return 'transition'
        return 'horizontal'

    def _confidence_score(
        self,
        body_angle: float,
        head_drop_velocity: float,
        motion_velocity: float,
        sudden_transition: bool,
    ) -> float:
        horizontal_score = self._clamp(
            (body_angle - self.settings.angle_horizontal_threshold)
            / max(1.0, (90.0 - self.settings.angle_horizontal_threshold))
        )
        head_drop_score = self._clamp(head_drop_velocity / max(1e-6, self.settings.head_drop_velocity_threshold * 2.0))
        stillness_score = self._clamp(
            1.0 - (motion_velocity / max(1e-6, self.settings.motion_velocity_threshold * 2.0))
        )
        transition_score = 1.0 if sudden_transition else 0.25

        confidence = (
            0.4 * horizontal_score
            + 0.25 * head_drop_score
            + 0.2 * transition_score
            + 0.15 * stillness_score
        )
        return round(self._clamp(confidence), 3)

    @staticmethod
    def _clamp(value: float, minimum: float = 0.0, maximum: float = 1.0) -> float:
        return max(minimum, min(maximum, value))

    def _reset_motion_cache(self, timestamp: float) -> None:
        self._prev_timestamp = timestamp
        self._prev_center = None
        self._prev_head_y = None
        self._prev_angle = None
        self._reset_suspected()

    def _reset_suspected(self) -> None:
        self._suspected_since = None
        self._max_suspected_confidence = 0.0
