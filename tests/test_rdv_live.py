"""Integration contracts use a mocked model; no checkpoint is needed by pytest."""

import importlib
import json

import numpy as np
import pytest

from engine.modules import Module
from engine.sources import Frame

live = importlib.import_module("engine.run_live")


class MockRendezvous(Module):
    def __init__(self, rate_hz=2):
        super().__init__("specialist", rate_hz, window=1)
        self.frames = []

    def predict(self, frames):
        self.frames.extend(frames)
        return {"triplets_top": [{"class_id": 7, "instrument": "grasper", "verb": "grasp",
                                   "target": "gallbladder", "score": 0.5}],
                "instrument_scores": {"grasper": 0.6}, "model": "mock_rendezvous",
                "checkpoint_sha256": "test-only"}


class OneFrameSource:
    mode, path, fps, dropped = "file", "clip.mp4", 25, 0

    def __init__(self):
        self.done = False
        self.started = self.stopped = False

    def start(self):
        self.started = True

    def read_newest(self, timeout=0):
        if self.done:
            return None
        import time

        self.done = True
        return Frame(np.full((4, 4, 3), [10, 20, 30], dtype=np.uint8), 0.0, time.time())

    def stop(self):
        self.stopped = True


def test_cli_modules_provenance_and_specialist(tmp_path, monkeypatch, capsys):
    rdv = importlib.import_module("engine.modules_rdv")
    instances = []

    def make_model(rate_hz):
        result = MockRendezvous(rate_hz)
        instances.append(result)
        return result

    monkeypatch.setattr(rdv, "RendezvousModule", make_model)
    source = OneFrameSource()
    monkeypatch.setattr(live, "VideoSource", lambda *a, **kw: source)
    monkeypatch.chdir(tmp_path)
    live.main(["--source", "file", "--path", "clip.mp4", "--rate", "100",
               "--run-id", "mock", "--modules", "debug_brightness,rendezvous",
               "--source-video", "cholec80_video13", "--source-offset-sec", "330"])
    rows = [json.loads(line) for line in (tmp_path / "runs/mock/live.jsonl").read_text().splitlines()]
    assert len(rows) == len(instances) == 1
    row = rows[0]
    assert row["t_video"] == 0  # provenance must not shift player time
    assert row["source_video"] == "cholec80_video13"
    assert row["source_offset_sec"] == 330
    assert row["general"] is None
    assert row["parse"]["observation"] is None  # first frame has not stabilized
    assert row["flags"] == []
    assert row["specialist"]["active"] is True
    assert row["specialist"]["model"] == "mock_rendezvous"
    assert row["specialist"]["cvs"] is None
    assert "rendezvous" not in row
    assert row["debug_brightness"]["is_ai"] is False
    assert instances[0].frames[0][0, 0].tolist() == [30, 20, 10]  # BGR -> RGB
    assert source.started and source.stopped
    summary = json.loads(capsys.readouterr().out)
    assert summary["source_offset_sec"] == 330


def test_cli_default_is_still_debug_only(tmp_path, monkeypatch):
    monkeypatch.setattr(live, "VideoSource", lambda *a, **kw: OneFrameSource())
    monkeypatch.chdir(tmp_path)
    live.main(["--source", "file", "--path", "clip.mp4", "--rate", "100", "--run-id", "default"])
    row = json.loads((tmp_path / "runs/default/live.jsonl").read_text())
    assert row["debug_brightness"]["is_ai"] is False
    assert not {"specialist", "general", "source_video", "source_offset_sec"}.intersection(row)


@pytest.mark.parametrize("selection", ["", "unknown", "rendezvous,unknown", "rendezvous,rendezvous", "debug_brightness,"])
def test_invalid_module_selection_does_not_load_model(selection, monkeypatch):
    rdv = importlib.import_module("engine.modules_rdv")
    monkeypatch.setattr(rdv, "RendezvousModule", lambda **kw: pytest.fail("must validate before loading"))
    with pytest.raises(ValueError, match="unique names"):
        live.build_modules(selection, 2)


@pytest.mark.parametrize("offset", [-1, float("nan"), float("inf")])
def test_invalid_source_offset_fails_before_capture(tmp_path, offset):
    source = OneFrameSource()
    with pytest.raises(ValueError, match="source_offset_sec"):
        live.run_live(source, "bad", runs_dir=tmp_path, source_offset_sec=offset)
    assert not source.started


def test_reserved_provenance_cannot_be_overwritten_by_module(tmp_path):
    module = MockRendezvous()
    module.name = "source_video"
    with pytest.raises(ValueError, match="module names"):
        live.run_live(OneFrameSource(), "bad", runs_dir=tmp_path, modules=[module])


def test_rdv_predict_uses_pil_rgb_and_real_bank_with_mock_model(monkeypatch):
    import torch
    from PIL import Image

    rdv = importlib.import_module("engine.modules_rdv")
    seen = []

    class MockNetwork(torch.nn.Module):
        def forward(self, batch):
            assert torch.is_inference_mode_enabled()
            assert batch.shape == (1, 3, 256, 448)
            scores = torch.zeros((1, 100))
            scores[0, 79] = 5
            return (torch.ones((1, 6, 8, 14)), torch.zeros((1, 6))), None, None, scores

    def preprocess(image):
        assert isinstance(image, Image.Image) and image.mode == "RGB"
        seen.append(np.asarray(image)[0, 0].tolist())
        return torch.zeros((3, 256, 448))

    monkeypatch.setattr(rdv, "load_model", lambda runtime: (MockNetwork().eval(), "mock-checkpoint-sha"))
    monkeypatch.setattr(rdv, "preprocessing", lambda: preprocess)
    module = rdv.RendezvousModule(device="cpu")
    frame = np.full((8, 8, 3), [30, 20, 10], dtype=np.uint8)
    result = module.predict([frame])
    assert seen == [[30, 20, 10]]
    assert len(result["triplets_top"]) == 5
    assert set(result["instrument_scores"]) == {"grasper", "bipolar", "hook", "scissors", "clipper", "irrigator"}
    top = result["triplets_top"][0]
    assert (top["class_id"], top["instrument"], top["verb"], top["target"]) == (79, "clipper", "clip", "cystic_duct")
    assert result["checkpoint_sha256"] == "mock-checkpoint-sha"
    with pytest.raises(ValueError, match="one uint8 RGB"):
        module.predict([frame, frame])


def test_fused_detector_fields_replace_boxes_and_trigger_without_top_triplet(tmp_path):
    class PresenceRdv(MockRendezvous):
        def predict(self,frames):
            result=super().predict(frames)
            result.update(instrument_presence_stable={"clipper":{"present":True,"score":.9}},
                          boxes=[{"instrument":"clipper","score":.9,"box_xyxy":[0,0,2,2],"method":"rdv_cam_weak"}])
            return result
    class Detection(Module):
        def __init__(self):super().__init__("detector",100,window=1)
        def predict(self,frames):
            return {"boxes":[{"instrument":"clipper","score":.8,"box_xyxy":[1,1,3,3],"method":"surgassist_yolo"}],
                    "instrument_presence_stable":{"clipper":{"present":True,"score":.8}},
                    "boxes_raw":[],"model":"mock_detector","checkpoint_sha256":"fixture"}
    live.run_live(OneFrameSource(),"fused",rate=100,runs_dir=tmp_path,
                  modules=[PresenceRdv(100),Detection()],overlay=False)
    row=json.loads((tmp_path/"fused/live.jsonl").read_text())
    specialist=row["specialist"]
    assert specialist["triplet_stable"] is None  # no stable top triplet on the first sample
    assert specialist["clipper_fused"] is True
    assert specialist["boxes"][0]["method"]=="surgassist_yolo"
    assert specialist["boxes_attention"][0]["method"]=="rdv_cam_weak"
    assert specialist["detector"]["model"]=="mock_detector"
    assert row["flags"][0]["rule"]=="safety_task8"
    assert row["flags"][0]["level"]=="ANTICIPATORY"
    assert "CVS not yet seen" in row["flags"][0]["text"]
    assert row["flags"][0]["evidence"]["cvs_seen_last_60s"] is False
    assert "detector" not in row
