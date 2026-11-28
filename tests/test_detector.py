import numpy as np
import pytest
import hashlib
from types import SimpleNamespace
import yaml

from engine.modules_det import DetectorState
from engine.rules import ReviewRuleV3


def detection(x=2,score=.9,tool="clipper"):
    return {"instrument":tool,"score":score,"box_xyxy":[x,3,x+3,7]}


def test_detector_three_votes_no_box_below_validation_confidence():
    state=DetectorState(.6)
    assert not state.update([detection(score=.59)],(10,10,3))[0]
    assert not state.update([detection()],(10,10,3))[0]
    assert not state.update([detection()],(10,10,3))[0]
    boxes,presence=state.update([detection()],(10,10,3))
    assert boxes[0]["method"]=="surgassist_yolo" and presence["clipper"]["present"]


def test_detector_box_ema_and_absence_clear_only_past():
    state=DetectorState(.5,k=1,n=1,m=1)
    first=state.update([detection(2)],(12,12,3))[0]
    second=state.update([detection(6)],(12,12,3))[0]
    assert first[0]["box_xyxy"]==[2,3,5,7]
    assert second[0]["box_xyxy"]==[4,3,7,7]
    assert not state.update([],(12,12,3))[0]
    assert state.update([detection(6)],(12,12,3))[0][0]["box_xyxy"]==[6,3,9,7]


def test_two_same_class_objects_remain_separate_when_score_order_switches():
    state=DetectorState(.5,k=1,n=1,m=1)
    state.update([detection(1,.9,"grasper"),detection(7,.8,"grasper")],(12,12,3))
    boxes,_=state.update([detection(7,.95,"grasper"),detection(1,.8,"grasper")],(12,12,3))
    assert sorted(b["box_xyxy"] for b in boxes)==[[1,3,4,7],[7,3,10,7]]


def test_v3_presence_triggers_even_when_top_triplet_is_grasper():
    rule=ReviewRuleV3()
    specialist={"active":True,"triplet_stable":{"instrument":"grasper"},"clipper_fused":False,
                "cvs":{"c1":.1,"c2":.2,"c3":.3,"t_scored":4}}
    assert not rule.update(specialist,"cholecystectomy",4)
    flags=rule.update({**specialist,"clipper_fused":True},"cholecystectomy",5)
    assert flags[0]["rule"]=="clip_review_v3" and flags[0]["type"]=="review"
    assert not rule.update({**specialist,"clipper_fused":True},"cholecystectomy",34)
    assert rule.update({**specialist,"clipper_fused":True},"cholecystectomy",35)


def test_v3_missing_cvs_fallback_and_same_step_confirmation_required():
    rule=ReviewRuleV3(cooldown_sec=0)
    specialist={"active":True,"clipper_fused":True}
    flag=rule.update(specialist,"cholecystectomy",0)[0]
    assert flag["fallback_rule"]=="clip_review_v1" and flag["rule"]=="clip_review_v3"
    for t,values in enumerate(([.9,.1,.1],[.1,.9,.1],[.1,.1,.9]),1):
        cvs={"t_scored":t,**dict(zip(("c1","c2","c3"),values))}
        flag=rule.update({**specialist,"cvs":cvs},"cholecystectomy",t)[0]
        assert flag["type"]=="review"
    flag=rule.update({**specialist,"cvs":{"t_scored":4,"c1":.9,"c2":.9,"c3":.9}},"cholecystectomy",4)[0]
    assert flag["type"]=="info"


def test_detector_module_rgb_boundary_and_frozen_checkpoint(tmp_path,monkeypatch):
    import engine.modules_det as module
    weights=tmp_path/"test.pt";weights.write_bytes(b"synthetic test fixture")
    config=tmp_path/"detector.yaml"
    config.write_text(yaml.safe_dump({"weights_sha256":hashlib.sha256(weights.read_bytes()).hexdigest(),
                                    "confidence":.6,"nms_iou":.7,"imgsz":640,"ema_alpha":.5,
                                    "presence_k":3,"presence_n":5,"presence_m":3}))
    class Values:
        def __init__(self,value):self.value=value
        def cpu(self):return self
        def tolist(self):return self.value
    class FakeYOLO:
        names=dict(enumerate(["Grasper","Bipolar","Hook","Scissors","Clipper","Irrigator","SpecimenBag"]))
        def __init__(self,path):assert str(weights)==path
        def predict(self,source,**kwargs):
            assert source[0,0].tolist()==[10,20,30]
            assert kwargs["conf"]==.6 and kwargs["iou"]==.7
            return [SimpleNamespace(boxes=SimpleNamespace(xyxy=Values([[1,1,5,6]]),conf=Values([.9]),cls=Values([4])))]
    monkeypatch.setattr(module,"local_yolo",lambda:FakeYOLO)
    detector=module.DetectorModule(config=config,weights=weights,device="cpu")
    pixels=np.full((8,8,3),[30,20,10],dtype=np.uint8)
    for _ in range(3):result=detector.predict([pixels])
    assert result["boxes"][0]["instrument"]=="clipper"
    weights.write_bytes(b"different weights")
    with pytest.raises(ValueError,match="checkpoint differs"):
        module.DetectorModule(config=config,weights=weights,device="cpu")


def test_overlay_maxima_history_is_past_only_and_expires():
    from engine.overlay import OverlayRenderer
    renderer=OverlayRenderer()
    def row(t,values):
        return {"t_video":t,"specialist":{"cvs":{"t_scored":t,**dict(zip(("c1","c2","c3"),values))}}}
    renderer.update(row(4,[.9,.2,.3]))
    renderer.update(row(64,[.1,.1,.1]))
    assert len(renderer.cvs_history)==2
    renderer.update(row(64.01,[.1,.1,.1]))
    assert max(v["c1"] for _,v in renderer.cvs_history)==.1
