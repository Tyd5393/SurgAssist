import numpy as np
import pytest

from engine.run_live import causal_sequence
from engine.rules import ReviewRuleV2, REVIEW_TEXT
from engine.overlay import OverlayRenderer, past_row_index
from engine.pause import make_pause_card
import json


def specialist(t, values=None, clipper=False):
    return {"active":True,"triplet_stable":{"instrument":"clipper"} if clipper else None,
            "cvs": {"t_scored":t, "all_met":all(v>=.5 for v in values), **dict(zip(("c1","c2","c3"),values))} if values else None}


def test_independent_maxima_cannot_confirm_and_cooldown():
    rule=ReviewRuleV2()
    rule.update(specialist(0,[.9,.1,.1]),"cholecystectomy",0)
    rule.update(specialist(1,[.1,.9,.1]),"cholecystectomy",1)
    flags=rule.update(specialist(2,[.1,.1,.9],True),"cholecystectomy",2)
    assert flags[0]["type"] == "review"
    assert flags[0]["evidence"]["cvs_max_last_60s"] == {"c1":.9,"c2":.9,"c3":.9}
    assert not rule.update(specialist(3,[.9,.9,.9],True),"cholecystectomy",3)
    assert rule.update(specialist(32,[.1,.1,.1],True),"cholecystectomy",32)[0]["type"] == "info"


def test_confirmed_cvs_expires_and_missing_falls_back():
    rule=ReviewRuleV2(cooldown_sec=0)
    rule.update(specialist(0,[.9,.9,.9]),"cholecystectomy",0)
    assert rule.update(specialist(60,[.1,.1,.1],True),"cholecystectomy",60)[0]["type"] == "info"
    assert rule.update(specialist(61,[.1,.1,.1],True),"cholecystectomy",61)[0]["type"] == "review"
    flags=rule.update(specialist(122,None,True),"cholecystectomy",122)
    assert flags[0]["rule"] == "clip_review_v1" and flags[0]["text"] == REVIEW_TEXT


def test_future_cvs_cannot_confirm_or_trigger_v2():
    flag=ReviewRuleV2().update(specialist(11,[.9,.9,.9],True),"cholecystectomy",10)[0]
    assert flag["rule"] == "clip_review_v1"


def test_causal_spacing_no_padding_and_gap_rejection():
    history=[(t,np.zeros((1,1,3))) for t in [0,.8,1.8,2.8,3.8,4.1,5.1]]
    chosen=causal_sequence(history,4.1,(-4,-3,-2,-1,0))
    assert [t for t,_ in chosen] == [0,.8,1.8,2.8,4.1]
    assert causal_sequence(history,3,(-4,-3,-2,-1,0)) is None
    assert causal_sequence(history,5.1,(-4,-3,-2,-1,0),.1) is None


def test_overlay_holds_last_past_row_and_rejects_future():
    assert [past_row_index([.2,.6,1.1],t) for t in [0,.2,.5,.6,2]] == [-1,0,0,1,2]
    renderer=OverlayRenderer()
    with pytest.raises(ValueError,match="future"):
        renderer.render(np.zeros((100,100,3),np.uint8),{"t_video":2},1)
    pixels=renderer.render(np.zeros((100,100,3),np.uint8),{"t_video":1},1,5)
    assert pixels.shape==(1080,1920,3)


def test_pause_uses_last_cvs_preserves_scoring_time_and_ignores_future(tmp_path):
    rows=[{"t_video":t,"specialist":specialist(t,[.1,.2,.3]),"flags":[]} for t in (4,5,6)]
    (tmp_path/"live.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    card=make_pause_card(tmp_path,5.5)
    assert card["cvs"]["t_scored"]==5 and card["cvs"]["c2"]==.2
    assert "CVS at 5.0 s" in card["explanation"]
    assert "not enabled yet" not in card["explanation"]
