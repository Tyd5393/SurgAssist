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

def test_phase_forward_order_and_redissection_only():
    p=PhaseTracker()
    assert p.update(sp('hook','dissect','cystic_duct'),1)['name']==PHASES[1]
    assert p.update(sp(),2)['since']==1
    assert p.update(sp(fused=True),3)['name']==PHASES[2]
    assert p.update(sp('hook','dissect','gallbladder_neck'),4)['name']==PHASES[1]
    p.update(sp('clipper','clip','cystic_duct'),5)
    assert p.update(sp('hook','dissect','gallbladder'),6)['name']==PHASES[3]
    assert p.update(sp('hook','dissect','cystic_duct'),7)['name']==PHASES[3]
    assert p.update(sp(instrument_presence_detector={'specimen_bag':{'present':True}}),8)['name']==PHASES[4]
    assert p.update(sp('irrigator','aspirate','liver'),9)['name']==PHASES[5]
    assert p.update(sp('grasper','retract','gallbladder'),10)['name']==PHASES[6]

def test_hysteresis_joint_confirmation_and_next_text():
    s=SafetyController(CONFIRM,POSSIBLE)
    v=s.update(sp('hook','dissect','cystic_duct',cvs=score(0)), 'cholecystectomy',0)
    assert all(r['state']=='Not seen' for r in v['cvs_checklist'])
    assert v['documentation_request']['t_scored']==0
    v=s.update(sp(), 'cholecystectomy',1.99)
    assert all(r['state']=='Not seen' for r in v['cvs_checklist'])
    v=s.update(sp(),'cholecystectomy',2)
    assert all(r['state']=='Seen' for r in v['cvs_checklist'])
    assert 'requires CVS (3 of 3 seen)' in v['next_step']['text']
    v=s.update(sp(fused=True),'cholecystectomy',3)
    assert [f['level'] for f in v['flags']]==['OK']
    v=s.update(sp(),'cholecystectomy',61)
    assert not v['safety']['cvs_seen_last_60s']
    with pytest.raises(ValueError,match='Future'):s.update(sp(cvs=score(70)),'cholecystectomy',62)

def test_independent_maxima_cannot_confirm():
    s=SafetyController(CONFIRM,POSSIBLE)
    for t,values in enumerate(((.8,0,0),(0,.8,0),(0,0,.8))):
        v=s.update(sp(cvs=score(t,*values)),'cholecystectomy',t)
        assert not v['safety']['cvs_seen_last_60s']
    v=s.update(sp(fused=True),'cholecystectomy',5)
    assert v['flags'][0]['level']=='ANTICIPATORY'
    assert 'together in one view' in v['flags'][0]['text']

@pytest.mark.parametrize('mode',['live','teaching'])
def test_alert_triggers_cooldowns_structure_history_and_modes(mode):
    s=SafetyController(CONFIRM,POSSIBLE,mode)
    v=s.update(sp(fused=True),'cholecystectomy',0)
    assert v['flags'][0]['level']=='ANTICIPATORY' and v['flags'][0]['display_mode']==mode
    s.update(sp(),'cholecystectomy',1)
    assert not s.update(sp(fused=True),'cholecystectomy',10)['flags']
    s.update(sp(),'cholecystectomy',11)
    assert s.update(sp(fused=True),'cholecystectomy',30)['flags'][0]['level']=='ANTICIPATORY'
    v=s.update(sp('scissors','cut','cystic_duct'),'cholecystectomy',31)
    assert [f['level'] for f in v['flags']]==['SEQUENCE','CRITICAL']
    s.update(sp('clipper','clip','cystic_duct'),'cholecystectomy',32)
    v=s.update(sp('scissors','cut','cystic_duct'),'cholecystectomy',62)
    assert all(f['level']!='SEQUENCE' for f in v['flags'])
    v=s.update(sp('scissors','cut','cystic_artery'),'cholecystectomy',63)
    assert any(f['level']=='SEQUENCE' for f in v['flags'])
    assert all(f['guideline_source'].startswith('https://www.sages.org') for f in v['flags'])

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
