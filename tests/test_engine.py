import json
import importlib.util
from pathlib import Path
import threading
import time

import cv2
import numpy as np
import pytest

from engine.modules import DebugBrightness, Module
from engine.run_live import RESERVED, run_live
from engine.smoothing import StableLabel
from engine.sources import Frame, VideoSource


def make_video(path, fps=20, count=30):
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (64, 48))
    assert writer.isOpened(), "test environment has no mp4v encoder"
    for i in range(count):
        writer.write(np.full((48, 64, 3), i * 6 % 255, dtype=np.uint8))
    writer.release()
    return path


def test_smoothing_votes_and_consecutive_misses():
    smoother = StableLabel()
    assert [smoother.update(x) for x in ["A", "B", "A", "C", "A"]] == [
        None, None, None, None, "A"
    ]
    assert smoother.update("B") == "A"
    assert smoother.update("A") == "A"  # a hit resets the miss counter
    assert smoother.update(None) == "A"
    assert smoother.update(None) == "A"
    assert smoother.update(None) is None


def test_smoothing_window_expiry_and_replacement():
    smoother = StableLabel()
    for top in ["A", "B", "C", "D", "E", "A", "B", "A"]:
        assert smoother.update(top) is None  # older A has left the window
    assert smoother.update("A") == "A"
    assert smoother.update("B") == "A"
    assert smoother.update("B") == "A"
    assert smoother.update("B") == "B"  # three misses and three B votes


def test_smoothing_does_not_resurrect_stale_label():
    smoother = StableLabel(k=2, n=5, m=2)
    assert smoother.update("A") is None
    assert smoother.update("A") == "A"
    assert smoother.update(None) == "A"
    assert smoother.update(None) is None
    assert smoother.update("B") is None


@pytest.mark.parametrize("values", [(0, 5, 3), (6, 5, 3), (3, 5, 0)])
def test_invalid_smoothing(values):
    with pytest.raises(ValueError):
        StableLabel(*values)


def test_one_slot_replaces_unread_frames():
    source = VideoSource("camera")
    pixels = np.zeros((2, 2, 3), dtype=np.uint8)
    for i in range(10):
        source._publish(Frame(pixels, float(i), time.time()))
    assert source.dropped == 9
    assert source.read_newest().t_video == 9
    assert source.read_newest() is None
    source._publish(Frame(pixels, 10, time.time()))
    assert source.dropped == 9  # consuming a frame is not a drop


def test_file_thread_real_speed_and_no_future_frame(tmp_path):
    path = make_video(tmp_path / "paced.mp4", fps=10, count=10)
    before = time.monotonic()
    source = VideoSource("file", path=str(path)).start()
    try:
        assert source._thread.ident != threading.get_ident()
        first = source.read_newest(timeout=1)
        assert first is not None and first.t_video == 0
        time.sleep(0.36)
        newest = source.read_newest()
        assert newest is not None and newest.t_video >= 0.2
        assert newest.t_video <= time.monotonic() - before + 0.02
        assert source.dropped >= 1
        assert newest.t_wall_in <= time.time()
    finally:
        source.stop()
    assert not source._thread.is_alive()


class WindowProbe(Module):
    def __init__(self):
        super().__init__("debug_window_probe", rate_hz=2, window=3)
        self.calls = []

    def predict(self, frames):
        means = [float(frame.mean()) for frame in frames]
        self.calls.append((time.monotonic(), means))
        assert len(frames) == 3
        assert means == sorted(means)  # generated clip increases with time
        return {"means": means, "is_ai": False}


def test_live_jsonl_grows_and_has_required_keys(tmp_path):
    path = make_video(tmp_path / "input.mp4", fps=20, count=30)
    probe = WindowProbe()
    source = VideoSource("file", path=str(path))
    observations = []
    output = tmp_path / "runs" / "test" / "live.jsonl"

    def observer():
        while not finished.wait(0.1):
            if output.exists():
                observations.append(len(output.read_text().splitlines()))

    finished = threading.Event()
    watcher = threading.Thread(target=observer)
    watcher.start()
    try:
        summary = run_live(source, "test", rate=8, max_seconds=1.2,
                           modules=[DebugBrightness(8), probe], runs_dir=tmp_path / "runs")
    finally:
        finished.set()
        watcher.join()
    rows = [json.loads(line) for line in output.read_text().splitlines()]
    assert len(rows) >= 7
    assert any(0 < count < len(rows) for count in observations)
    assert rows[0]["debug_window_probe"] is None  # no padding with future frames
    for row in rows:
        assert RESERVED <= row.keys()
        assert row["run_id"] == "test"
        assert row["video_id"] == "input"
        assert row["mode"] == "live_recorded"
        assert row["t_wall_in"] <= row["t_wall_out"]
        assert row["latency_ms"] == pytest.approx(
            1000 * (row["t_wall_out"] - row["t_wall_in"])
        )
        assert row["t_video"] <= row["t_wall_out"] - rows[0]["t_wall_in"] + 0.05
        assert row["debug_brightness"]["is_ai"] is False
        assert not {"general", "specialist", "parse", "flags"}.intersection(row)
    assert all(a["t_video"] < b["t_video"] for a, b in zip(rows, rows[1:]))
    assert 1 <= len(probe.calls) <= 3
    assert all(b[0] - a[0] >= 0.38 for a, b in zip(probe.calls, probe.calls[1:]))
    assert summary["steps"] == len(rows)
    assert summary["elapsed_seconds"] == pytest.approx(1.2, abs=0.25)
    assert summary["dropped_frames"] > 0
    assert 0 <= summary["median_latency_ms"] <= summary["p95_latency_ms"] < 1000
    assert cv2.imread(str(output.parent / "latest.jpg")) is not None
    assert json.loads((output.parent / "summary.json").read_text()) == summary


def test_eof_and_existing_run_protection(tmp_path):
    path = make_video(tmp_path / "short.mp4", fps=20, count=4)
    summary = run_live(VideoSource("file", path=str(path)), "eof", rate=20, runs_dir=tmp_path)
    assert 0 < summary["steps"] <= 4
    assert summary["elapsed_seconds"] < 1
    with pytest.raises(FileExistsError):
        run_live(VideoSource("file", path=str(path)), "eof", runs_dir=tmp_path)


def test_failed_open_writes_honest_summary(tmp_path):
    with pytest.raises(RuntimeError, match="cannot open"):
        run_live(VideoSource("file", path=str(tmp_path / "missing.mp4")),
                 "bad", runs_dir=tmp_path)
    summary = json.loads((tmp_path / "bad" / "summary.json").read_text())
    assert summary["steps"] == 0
    assert summary["median_latency_ms"] is None
    assert "cannot open" in summary["error"]


@pytest.mark.parametrize("run_id,rate", [("../escape", 2), ("valid", 0), ("valid", float("nan"))])
def test_invalid_run_arguments(tmp_path, run_id, rate):
    with pytest.raises(ValueError):
        run_live(VideoSource("camera"), run_id, rate=rate, runs_dir=tmp_path)


@pytest.mark.parametrize("mode", ["camera", "stream"])
def test_capture_backend_forwarding_and_live_mode(tmp_path, monkeypatch, mode):
    calls = []

    class Capture:
        def __init__(self, *args):
            calls.append(args)

        def isOpened(self):
            return True

        def get(self, prop):
            return 0

        def read(self):
            return True, np.zeros((8, 8, 3), dtype=np.uint8)

        def release(self):
            pass

    monkeypatch.setattr(cv2, "VideoCapture", Capture)
    source = VideoSource(mode, index=4, url="rtsp://example.invalid/test")
    original_publish = source._publish

    def publish_once(frame):
        original_publish(frame)
        source._stop.set()

    monkeypatch.setattr(source, "_publish", publish_once)
    summary = run_live(source, mode, rate=20, max_seconds=0.2, runs_dir=tmp_path)
    row = json.loads((tmp_path / mode / "live.jsonl").read_text().splitlines()[0])
    assert summary["mode"] == row["mode"] == "live_camera"
    assert row["t_video"] >= 0
    if mode == "camera":
        assert calls == [(4,)]
    else:
        assert calls[0][0] == "rtsp://example.invalid/test"
        assert calls[0][1] == cv2.CAP_FFMPEG


