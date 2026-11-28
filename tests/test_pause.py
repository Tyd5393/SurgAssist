import json
import threading
from urllib.error import HTTPError
from urllib.request import urlopen

import cv2
import numpy as np
import pytest

from engine.parse import observation_for
from engine.pause import CVS_NOTE, DISCLAIMER, make_pause_card
from engine.pause_server import make_server
from engine.rdv_runtime import triplet_labels
from engine.rules import REVIEW_TEXT, ReviewRule


def row(t, class_id, score=0.9, flags=None):
    instrument, verb, target = triplet_labels()[class_id]
    item = {"class_id": class_id, "instrument": instrument, "verb": verb, "target": target}
    return {"t_video": t, "specialist": {"active": True, "triplet_stable": item,
                                         "triplets_top": [{**item, "score": score}]},
            "parse": {"observation": observation_for((instrument, verb, target))}, "flags": flags or []}


@pytest.fixture
def run(tmp_path):
    directory = tmp_path / "test_pause"
    directory.mkdir()
    video = cv2.VideoWriter(str(directory / "video.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 2, (32, 24))
    assert video.isOpened()
    for index in range(122):
        video.write(np.full((24, 32, 3), index % 255, np.uint8))
    video.release()
    rows = [row(9, 60), row(10, 7), row(12, 79, flags=[{"type": "review", "text": REVIEW_TEXT, "rule": "clip_review_v1"}]),
            row(16, 79), row(20, 7)]
    (directory / "live.jsonl").write_text("".join(json.dumps(item) + "\n" for item in rows))
    return directory


def test_no_future_lines_can_change_pause_card(run):
    before = make_pause_card(run, 20, window_sec=10)
    with (run / "live.jsonl").open("a") as stream:
        stream.write(json.dumps(row(21, 98, 1.0, [{"text": "FUTURE", "type": "review"}])) + "\n")
        stream.write(json.dumps(row(30, 60, 1.0)) + "\n")
    after = make_pause_card(run, 20, window_sec=10)
    assert before == after
    assert [item["end"] - item["start"] for item in after["timeline"]] == [2, 8]
    assert all(10 <= item["start"] <= item["end"] <= 20 for item in after["timeline"])
    assert all(t <= 20 for t in after["evidence_frames"])
    assert len(after["evidence_frames"]) == len(after["evidence_frame_files"]) == 3
    assert all(cv2.imread(str(run / name)) is not None for name in after["evidence_frame_files"])
    assert "FUTURE" not in json.dumps(after)


def test_missing_cvs_is_null_and_explained(run):
    card = make_pause_card(run, 20)
    assert card["cvs"] is None and CVS_NOTE in card["explanation"]
    assert "at 12.0 s" in card["explanation"].lower()
    assert card["disclaimer"] == DISCLAIMER
    assert card["flags"][0]["t"] == 12
    assert (run / "pause_20.json").exists()


def test_flag_procedure_stability_and_cooldown():
    rule = ReviewRule()
    clipper = row(10, 79)["specialist"]
    assert rule.update(clipper, "other", 0) == []
    assert rule.update({"triplet_stable": None}, "cholecystectomy", 1) == []
    assert rule.update(clipper, "cholecystectomy", 10)[0]["rule"] == "clip_review_v1"
    assert rule.update(clipper, "cholecystectomy", 39.999) == []
    assert rule.update(clipper, "cholecystectomy", 40)[0]["text"] == REVIEW_TEXT
    assert rule.update({**clipper, "active": False}, "cholecystectomy", 70) == []
    with pytest.raises(ValueError, match="monotonic"):
        rule.update(clipper, "cholecystectomy", 60)


def test_pause_ignores_an_incomplete_appending_line(run):
    with (run / "live.jsonl").open("a") as stream:
        stream.write('{"t_video":')
    assert make_pause_card(run, 20)["t_video"] == 20


@pytest.mark.parametrize("t", [-1, float("nan"), float("inf")])
def test_pause_invalid_time(run, t):
    with pytest.raises(ValueError):
        make_pause_card(run, t)


def test_http_health_pause_and_bad_inputs(run):
    server = make_server(run, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with urlopen(base + "/health", timeout=5) as response:
            assert json.load(response) == {"ok": True}
        with urlopen(base + "/pause?t=20", timeout=5) as response:
            assert json.load(response)["t_video"] == 20
        for path in ("/pause", "/pause?t=nan", "/pause?t=bad"):
            with pytest.raises(HTTPError) as error:
                urlopen(base + path, timeout=5)
            assert error.value.code == 400
        with pytest.raises(HTTPError) as error:
            urlopen(base + "/missing", timeout=5)
        assert error.value.code == 404
    finally:
        server.shutdown()
        server.server_close()
        thread.join(5)
