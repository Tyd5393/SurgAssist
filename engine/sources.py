"""Threaded video capture with a single unread frame slot."""

from dataclasses import dataclass
from collections import deque
import math
from pathlib import Path
import threading
import time

import cv2
import numpy as np


@dataclass(frozen=True)
class Frame:
    image: np.ndarray  # OpenCV BGR pixels
    t_video: float
    t_wall_in: float


class VideoSource:
    """Publish files at their reported FPS; camera/stream frames on arrival.

    read_newest consumes the slot. Replacing an unread frame increments dropped.
    File frames may be decoded early, but are never published before their time.
    """

    def __init__(self, mode: str, path: str | None = None, index: int = 0,
                 url: str | None = None) -> None:
        if mode not in {"file", "camera", "stream"}:
            raise ValueError("source must be file, camera or stream")
        if mode == "file" and not path:
            raise ValueError("file source requires path")
        if mode == "stream" and not url:
            raise ValueError("stream source requires URL")
        self.mode, self.path, self.index, self.url = mode, path, index, url
        self.fps: float | None = None
        self.duration: float | None = None
        self._slot: Frame | None = None
        self._dropped = 0
        self._condition = threading.Condition()
        self._stop = threading.Event()
        self._ready = threading.Event()
        self._done = False
        self._error: Exception | None = None
        self._thread: threading.Thread | None = None
        self._history = deque()
        self.retain_history_sec = 0.0
        self.record_path = None

    @property
    def dropped(self) -> int:
        with self._condition:
            return self._dropped

    @property
    def done(self) -> bool:
        with self._condition:
            return self._done and self._slot is None

    def start(self) -> "VideoSource":
        if self._thread is not None:
            raise RuntimeError("VideoSource can only be started once")
        self._thread = threading.Thread(target=self._capture, name="video-source", daemon=True)
        self._thread.start()
        if not self._ready.wait(20):
            self._stop.set()
            raise TimeoutError("video source did not open within 20 seconds")
        if self._error:
            self.stop()
            raise RuntimeError(f"video source failed: {self._error}") from self._error
        return self

    def _publish(self, frame: Frame) -> None:
        with self._condition:
            if self.retain_history_sec:
                self._history.append(frame)
                while self._history and self._history[0].t_video < frame.t_video-self.retain_history_sec:
                    self._history.popleft()
            if self._slot is not None:
                self._dropped += 1
            self._slot = frame
            self._condition.notify_all()

    def past_frames(self, t_video: float) -> list[Frame]:
        with self._condition:
            return [frame for frame in self._history if frame.t_video <= t_video+1e-8]

    def read_newest(self, timeout: float = 0) -> Frame | None:
        with self._condition:
            self._condition.wait_for(
                lambda: self._slot is not None or self._done, timeout=timeout
            )
            frame, self._slot = self._slot, None
            if frame is None and self._error:
                raise RuntimeError(f"video source failed: {self._error}") from self._error
            return frame

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=12)
            if self._thread.is_alive():
                raise TimeoutError("capture backend did not stop within 12 seconds")

    def _capture(self) -> None:
        cap = None
        recorder = None
        recorded = 0
        previous = None
        try:
            target = self.index if self.mode == "camera" else (
                self.path if self.mode == "file" else self.url
            )
            if self.mode == "stream":
                cap = cv2.VideoCapture(target, cv2.CAP_FFMPEG, [
                    cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 10000,
                    cv2.CAP_PROP_READ_TIMEOUT_MSEC, 5000,
                ])
            else:
                cap = cv2.VideoCapture(target)
            if not cap.isOpened():
                raise OSError(f"cannot open {self.mode} source: {target}")
            fps = float(cap.get(cv2.CAP_PROP_FPS))
            if self.mode == "file" and (not math.isfinite(fps) or fps <= 0):
                raise ValueError("file has no valid FPS; real-speed playback is unavailable")
            self.fps = fps if math.isfinite(fps) and fps > 0 else None
            if self.mode == "file":
                self.duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / self.fps
            origin = time.monotonic()
            frame_index = 0
            self._ready.set()
            while not self._stop.is_set():
                ok, pixels = cap.read()
                if not ok:
                    if self.mode != "file":
                        raise OSError("camera/stream stopped returning frames")
                    break
                if self.mode == "file":
                    t_video = frame_index / self.fps
                    if self._stop.wait(max(0.0, origin + t_video - time.monotonic())):
                        break
                else:
                    t_video = time.monotonic() - origin
                if self.record_path and self.mode != 'file':
                    if recorder is None:
                        target_path=Path(self.record_path);target_path.parent.mkdir(parents=True,exist_ok=True)
                        if target_path.exists():raise FileExistsError(target_path)
                        record_fps=self.fps or 25.0
                        recorder=cv2.VideoWriter(str(target_path),cv2.VideoWriter_fourcc(*'mp4v'),record_fps,(pixels.shape[1],pixels.shape[0]))
                        if not recorder.isOpened():raise OSError('Could not open local camera recording')
                    wanted=int(t_video*record_fps)
                    while recorded<wanted:
                        recorder.write(previous if previous is not None else pixels);recorded+=1
                    if recorded==wanted:
                        recorder.write(pixels);recorded+=1
                    previous=pixels
                self._publish(Frame(pixels, t_video, time.time()))
                frame_index += 1
            # Keep the last file frame on screen for its full frame period.
            if self.mode == "file" and self.fps and frame_index:
                self._stop.wait(max(0.0, origin + frame_index / self.fps - time.monotonic()))
        except Exception as exc:
            self._error = exc
        finally:
            if recorder is not None:recorder.release()
            if cap is not None:
                cap.release()
            with self._condition:
                self._done = True
                self._condition.notify_all()
            self._ready.set()
