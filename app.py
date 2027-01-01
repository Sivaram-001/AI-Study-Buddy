"""
AI Study Buddy
- Webcam-based eye-closure monitoring with MediaPipe Face Mesh
- Study-session countdown
- Optional spoken reminders
Press Q to quit.
"""

from __future__ import annotations

import argparse
import math
import threading
import time
from datetime import datetime

import cv2
import mediapipe as mp
import numpy as np

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None


LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]


def eye_aspect_ratio(landmarks: list[tuple[int, int]], indices: list[int]) -> float:
    """Calculate the eye aspect ratio from six eye landmark points."""
    p1, p2, p3, p4, p5, p6 = (np.asarray(landmarks[i], dtype=float) for i in indices)
    vertical_1 = np.linalg.norm(p2 - p6)
    vertical_2 = np.linalg.norm(p3 - p5)
    horizontal = np.linalg.norm(p1 - p4)
    if horizontal == 0:
        return 0.0
    return (vertical_1 + vertical_2) / (2.0 * horizontal)


class VoiceAlert:
    """Speak alerts on a background thread so the camera loop stays responsive."""

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled and pyttsx3 is not None
        self.messages: list[str] = []
        self.lock = threading.Lock()
        self.worker = None
        if self.enabled:
            self.worker = threading.Thread(target=self._run, daemon=True)
            self.worker.start()

    def say(self, message: str) -> None:
        if self.enabled:
            with self.lock:
                self.messages.append(message)

    def _run(self) -> None:
        engine = pyttsx3.init()
        engine.setProperty("rate", 170)
        while True:
            message = None
            with self.lock:
                if self.messages:
                    message = self.messages.pop(0)
            if message:
                engine.say(message)
                engine.runAndWait()
            else:
                time.sleep(0.1)


def format_time(seconds: float) -> str:
    remaining = max(0, int(seconds))
    return f"{remaining // 60:02d}:{remaining % 60:02d}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Webcam-assisted study timer and eye monitor")
    parser.add_argument("--minutes", type=int, default=25, help="Study session length (default: 25)")
    parser.add_argument("--camera", type=int, default=0, help="Webcam device index (default: 0)")
    parser.add_argument("--no-voice", action="store_true", help="Disable spoken alerts")
    args = parser.parse_args()

    if args.minutes <= 0:
        parser.error("--minutes must be greater than zero")

    camera = cv2.VideoCapture(args.camera)
    if not camera.isOpened():
        raise RuntimeError("Could not open the webcam. Check camera permissions and device index.")

    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
    )

    voice = VoiceAlert(enabled=not args.no_voice)
    session_seconds = args.minutes * 60
    started_at = time.monotonic()
    closed_since = None
    last_alert_at = 0.0
    eye_closed_threshold = 0.21
    closed_duration_threshold = 2.0
    alert_cooldown = 10.0
    alert_message = "You seem sleepy. Take a short break and refocus."

    print("AI Study Buddy started. Press Q in the camera window to quit.")
    print(f"Study session: {args.minutes} minutes")

    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                print("Could not read a frame from the webcam.")
                break

            frame = cv2.flip(frame, 1)
            height, width = frame.shape[:2]
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = face_mesh.process(rgb)

            elapsed = time.monotonic() - started_at
            remaining = max(0.0, session_seconds - elapsed)
            now = time.monotonic()
            status = "Face not detected"

            if result.multi_face_landmarks:
                face = result.multi_face_landmarks[0]
                points = [
                    (int(lm.x * width), int(lm.y * height))
                    for lm in face.landmark
                ]
                left_ear = eye_aspect_ratio(points, LEFT_EYE)
                right_ear = eye_aspect_ratio(points, RIGHT_EYE)
                ear = (left_ear + right_ear) / 2.0

                for index in LEFT_EYE + RIGHT_EYE:
                    cv2.circle(frame, points[index], 2, (0, 220, 255), -1)

                if ear < eye_closed_threshold:
                    if closed_since is None:
                        closed_since = now
                    closed_for = now - closed_since
                    status = f"Eyes closed: {closed_for:.1f}s"
                    if closed_for >= closed_duration_threshold and now - last_alert_at >= alert_cooldown:
                        voice.say(alert_message)
                        last_alert_at = now
                else:
                    closed_since = None
                    status = "Focused"

                cv2.putText(
                    frame, f"Eye ratio: {ear:.2f}", (20, 105),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2
                )

            timer_color = (0, 200, 0) if remaining > 0 else (0, 0, 255)
            cv2.putText(
                frame, f"Study time left: {format_time(remaining)}", (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, timer_color, 2
            )
            cv2.putText(
                frame, f"Status: {status}", (20, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2
            )

            if remaining <= 0:
                cv2.putText(
                    frame, "SESSION COMPLETE - WELL DONE!", (20, height - 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 220, 0), 2
                )
                if elapsed < session_seconds + 1:
                    voice.say("Your study session is complete. Well done!")

            cv2.imshow("AI Study Buddy - Press Q to exit", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        face_mesh.close()
        cv2.destroyAllWindows()
        print(f"Session ended at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    main()
