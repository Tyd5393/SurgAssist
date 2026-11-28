import numpy as np

from engine.boxes import CamBoxes
from engine.rdv_runtime import INSTRUMENTS


def scores(value):
    return {tool: value if tool == "clipper" else 0.0 for tool in INSTRUMENTS}


def cam(x=2):
    result = np.zeros((6, 10, 10), dtype=np.float32)
    result[4, 3:7, x:x+3] = 1
    result[4, 0, 0] = 1  # largest connected region must win
    return result


def boxer():
    return CamBoxes(presence_k=1, presence_n=1, presence_m=1)


def test_synthetic_cam_largest_region_original_coordinates():
    boxes, presence = boxer().update(cam(), scores(.9), (10,10,3))
    assert boxes == [{"instrument":"clipper","score":.9,"box_xyxy":[2,3,5,7],"method":"rdv_cam_weak"}]
    assert presence["clipper"]["present"]


def test_below_threshold_or_nonpositive_cam_has_no_box():
    b=boxer()
    assert not b.update(cam(),scores(.49),(10,10,3))[0]
    assert not b.update(-np.ones((6,10,10)),scores(.9),(10,10,3))[0]


def test_ema_uses_only_past_and_resets_after_absence():
    b=boxer()
    first=b.update(cam(2),scores(.9),(10,10,3))[0]
    second=b.update(cam(6),scores(.9),(10,10,3))[0]
    assert first[0]["box_xyxy"] == [2,3,5,7]
    assert second[0]["box_xyxy"] == [4,3,7,7]
    assert not b.update(cam(6),scores(.1),(10,10,3))[0]
    assert b.update(cam(6),scores(.9),(10,10,3))[0][0]["box_xyxy"] == [6,3,9,7]


def test_presence_requires_three_past_votes():
    b=CamBoxes()
    assert not b.update(cam(),scores(.9),(10,10,3))[0]
    assert not b.update(cam(),scores(.9),(10,10,3))[0]
    assert b.update(cam(),scores(.9),(10,10,3))[0]
