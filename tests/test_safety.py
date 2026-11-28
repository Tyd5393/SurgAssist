import json
from pathlib import Path
import numpy as np
import pytest
from engine.safety import PHASES,PhaseTracker,SafetyController,export_messages

CONFIRM={k:.44 for k in ('c1','c2','c3')}
POSSIBLE={k:.05 for k in CONFIRM}
def sp(instrument=None,verb=None,target=None,fused=False,cvs=None,**extra):
    return {'active':True,'clipper_fused':fused,'cvs':cvs,
            'triplet_stable':{'instrument':instrument,'verb':verb,'target':target} if instrument else None,**extra}
def score(t,c1=.8,c2=.8,c3=.8):return dict(t_scored=t,c1=c1,c2=c2,c3=c3)

def test_phase_two_second_entry_and_thirty_second_hold():
    p=PhaseTracker();assert p.update(sp('hook','dissect','cystic_duct'),0)['name']==PHASES[1]
    assert p.update(sp(fused=True),1)['name']==PHASES[1]
    assert p.update(sp(fused=True),2.99)['name']==PHASES[1]
    assert p.update(sp(fused=True),3)['name']==PHASES[2]
    assert p.update(sp('hook','dissect','gallbladder'),4)['name']==PHASES[2]
    assert p.update(sp('hook','dissect','gallbladder'),32.99)['name']==PHASES[2]
    assert p.update(sp('hook','dissect','gallbladder'),33)['name']==PHASES[3]
    assert p.update(sp('hook','dissect','cystic_duct'),34)['name']==PHASES[3]
    assert p.update(sp(instrument_presence_detector={'specimen_bag':{'present':True}}),35)['name']==PHASES[4]
    assert p.update(sp('irrigator','aspirate','liver'),36)['name']==PHASES[5]
    assert p.update(sp('grasper','retract','gallbladder'),37)['name']=='Gallbladder retraction (removal)'


def test_phase_cut_remains_clipping_then_off_bed_dissection():
    p=PhaseTracker();p.update(sp(fused=True),0);p.update(sp(fused=True),2)
    assert p.update(sp('scissors','cut','cystic_duct'),3)['name']==PHASES[2]
    assert p.update(sp('hook','retract','gallbladder'),4)['name']==PHASES[2]
    assert p.update(sp('hook','dissect','gallbladder'),5)['name']==PHASES[3]


def test_hysteresis_order_joint_and_exact_next_step():
    from engine.safety import DEMONSTRATED,NOT_DEMONSTRATED,GUIDELINE
    s=SafetyController(CONFIRM,POSSIBLE)
    v=s.update(sp('hook','dissect','cystic_duct',cvs=score(0,.8,.1,.1)),'cholecystectomy',0)
    assert [r['criterion'] for r in v['cvs_checklist']]==['c1','c2','c3']
    assert all(r['state']==NOT_DEMONSTRATED for r in v['cvs_checklist'])
    assert 'CVS not yet fully demonstrated (AI detected 1/3). Verify all three before clipping' in v['next_step']['text']
    v=s.update(sp(),'cholecystectomy',2);assert v['cvs_checklist'][0]['state']==DEMONSTRATED
    with pytest.raises(ValueError,match='Future'):s.update(sp(cvs=score(10)),'cholecystectomy',3)


def test_independent_maxima_cannot_confirm_and_no_demonstrated_actions_listed():
    s=SafetyController(CONFIRM,POSSIBLE)
    for t,values in enumerate(((.8,0,0),(0,.8,0),(0,0,.8))):
        v=s.update(sp(cvs=score(t,*values)),'cholecystectomy',t);assert not v['safety']['cvs_seen_last_60s']
    s.update(sp(fused=True),'cholecystectomy',3);v=s.update(sp(fused=True),'cholecystectomy',6)
    assert v['flags'][0]['level']=='ANTICIPATORY' and v['flags'][0]['actions']==[]
    assert 'not sufficiently' not in v['flags'][0]['text']  # exact reviewed anticipatory text


@pytest.mark.parametrize('mode',['live','teaching'])
def test_causal_merge_and_case_limits_with_suppressed_summary(mode):
    s=SafetyController(CONFIRM,POSSIBLE,mode)
    assert not s.update(sp(fused=True),'cholecystectomy',0)['flags']
    assert not s.update(sp('clipper','clip','cystic_duct',fused=True),'cholecystectomy',.6)['flags']
    assert not s.update(sp(),'cholecystectomy',2.99)['flags']
    v=s.update(sp(),'cholecystectomy',3);assert [x['level'] for x in v['flags']]==['CRITICAL']
    assert v['flags'][0]['trigger_time']==.6 and v['flags'][0]['t_video']==3
    s.update(sp(),'cholecystectomy',10);s.update(sp(fused=True),'cholecystectomy',11)
    s.update(sp('clipper','clip','cystic_artery'),'cholecystectomy',35)
    assert len(s.alert_log)==1 and len(s.suppressed)>=3
    assert ('suppressed_triggers' in v['safety'])==(mode=='teaching')
    assert all(x['t_video']<=s.last_t for x in s.suppressed)


def test_sequence_neutral_text_cooldown_and_positive_ok():
    from engine.safety import TEXTS
    s=SafetyController(CONFIRM,POSSIBLE,settings={'alerts':{'merge_window_sec':0}})
    v=s.update(sp('scissors','cut','cystic_duct'),'cholecystectomy',0)
    assert any(f['level']=='SEQUENCE' and f['text']==TEXTS['SEQUENCE'] for f in v['flags'])
    s.update(sp(),'cholecystectomy',1);assert not any(f['level']=='SEQUENCE' for f in s.update(sp('scissors','cut','cystic_duct'),'cholecystectomy',10)['flags'])
    s.update(sp('clipper','clip','cystic_duct'),'cholecystectomy',11)
    assert not any(f['level']=='SEQUENCE' for f in s.update(sp('scissors','cut','cystic_duct'),'cholecystectomy',40)['flags'])
    ok=SafetyController(CONFIRM,POSSIBLE,settings={'alerts':{'merge_window_sec':0}})
    ok.update(sp(cvs=score(0)),'cholecystectomy',0)
    v=ok.update(sp(fused=True),'cholecystectomy',1)
    assert v['flags'][0]['text']=='CVS criteria appear demonstrated at 00:00 - verify the view directly. Proceed at surgeon judgment.'


def test_other_procedure_does_not_emit_gallbladder_rules(tmp_path):
    s=SafetyController(CONFIRM,POSSIBLE)
    value=s.update(sp(fused=True),'other',0)
    assert value['phase'] is None and value['flags']==[]
    path=tmp_path/'messages.csv';export_messages(path)
    text=path.read_text(encoding='utf-8-sig');assert 'ANTICIPATORY' in text and 'teaching' in text and 'live' in text

def test_documentation_uses_actual_current_source_frame(tmp_path):
    from test_engine import make_video
    from engine.modules import Module
    from engine.run_live import run_live
    from engine.sources import VideoSource
    class Specialist(Module):
        def __init__(self):super().__init__('specialist',5)
        def predict(self,frames):return {'triplets_top':[{'class_id':79,'score':.8}]}
    class CVS(Module):
        def __init__(self):
            super().__init__('cvs',1);self.thresholds=CONFIRM;self.possible_thresholds=POSSIBLE
        def predict(self,frames):return {**score(0),'all_met':True,'thresholds':CONFIRM}
    path=make_video(tmp_path/'clip.mp4',fps=25,count=10)
    summary=run_live(VideoSource('file',path=str(path)),'doc',5,modules=[Specialist(),CVS()],runs_dir=tmp_path,overlay=False)
    assert summary['cvs_documentation']
    doc=summary['cvs_documentation'][0]
    assert (tmp_path/'doc'/doc['file']).is_file()
    rows=[json.loads(line) for line in (tmp_path/'doc/live.jsonl').read_text().splitlines()]
    assert doc['t_scored']==rows[0]['t_video']

def test_live_render_masks_model_numbers_and_keeps_checklist():
    from engine.overlay import OverlayRenderer
    s=SafetyController(CONFIRM,POSSIBLE,'live');state=s.update(sp(),'cholecystectomy',0)
    state.pop('documentation_request')
    row={'t_video':0,'display_mode':'live','latency_ms':123,'general':{'display_label_plain':'-','display_visible':False},**state}
    renderer=OverlayRenderer();calls=[];original=renderer.text
    def record(draw,xy,value,*args,**kwargs):calls.append(str(value));return original(draw,xy,value,*args,**kwargs)
    renderer.text=record
    pixels=renderer.render(np.zeros((48,64,3),dtype=np.uint8),row,0,10)
    assert pixels.shape==(1080,1920,3)
    assert 'LIVE' in calls and not any('123 ms' in x or 'confirm 0.44' in x for x in calls)
    assert any('CVS' in x for x in calls)


def test_pending_prompt_refreshes_criteria_before_emission():
    s=SafetyController(CONFIRM,POSSIBLE)
    s.update(sp(fused=True),'cholecystectomy',0)
    s.update(sp(fused=True,cvs=score(2,.8,0,0)),'cholecystectomy',2)
    row=s.update(sp(fused=True),'cholecystectomy',3)
    assert len(row['flags'][0]['actions'])==2
    assert all('only two structures' not in a for a in row['flags'][0]['actions'])
    assert row['flags'][0]['evidence']['cvs_max_last_60s']['c1']==.8
