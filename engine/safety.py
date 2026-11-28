"""Causal rule estimates and reviewed teaching prompts; never surgical clearance."""
from collections import deque
import csv
import math
from pathlib import Path
import yaml

ROOT=Path(__file__).resolve().parents[1]
GUIDELINE_URL='https://www.sages.org/publications/guidelines/safe-cholecystectomy-multi-society-practice-guideline/'
GUIDELINE='SAGES/multi-society 2020 (expert opinion): a momentary pause to confirm CVS before clipping or transecting ductal structures is suggested as best practice. If CVS cannot be achieved and anatomy remains uncertain, consider an alternative or bail-out approach based on surgeon judgment.'
BAILOUT=GUIDELINE.split(' If ',1)[1];BAILOUT='If '+BAILOUT
PHASES=('Preparation','Calot triangle dissection','Clipping and cutting','Gallbladder dissection','Packaging','Cleaning/coagulation','Gallbladder retraction (removal)')
CRITERIA=(('c1','Only two structures enter the gallbladder','Confirm only two structures enter the gallbladder (cystic duct and cystic artery)'),
          ('c2','Hepatocystic triangle cleared','Clear the hepatocystic triangle'),
          ('c3','Lower gallbladder off the liver bed (cystic plate)','Separate the lower third of the gallbladder from the liver bed to expose the cystic plate'))
DEMONSTRATED='Demonstrated';UNCLEAR='Unclear in current view';NOT_DEMONSTRATED='Not demonstrated in current view'
TITLES={'ANTICIPATORY':'Clip applier detected - insufficient CVS evidence','CRITICAL':'Clipping/cutting detected - consider a momentary pause','SEQUENCE':'Cut detected - prior clip not detected','OK':'CVS criteria appear demonstrated - verify directly'}
TEXTS={'ANTICIPATORY':'The AI has not detected sufficient CVS evidence in recent frames. Before clipping, verify any criteria not yet demonstrated:',
       'CRITICAL':'CVS evidence has not been sufficiently detected in recent frames - consider a momentary pause to verify CVS (SAGES).',
       'SEQUENCE':'Cut detected; a prior clip on this structure was not detected - review the sequence.'}
PRIORITY={'OK':0,'ANTICIPATORY':1,'CRITICAL':2,'SEQUENCE':3}
def clock_text(t):return f'{int(t)//60:02d}:{int(t)%60:02d}'

class PhaseTracker:
    """Task9 revision after seeing07/09 errors; no held-out phase evaluation."""
    def __init__(self,clip_hold_sec=2,no_tools_sec=30):
        self.index=0;self.since=0.;self.events=[];self.fused_since=None
        self.last_tools=None;self.cut_duct=False;self.clip_hold_sec=clip_hold_sec;self.no_tools_sec=no_tools_sec
    def update(self,sp,t):
        sp=sp or {};stable=sp.get('triplet_stable') or {}
        instrument,verb,target=(stable.get(k) for k in ('instrument','verb','target'))
        fused=bool(sp.get('clipper_fused'))
        if fused and self.fused_since is None:self.fused_since=t
        if not fused:self.fused_since=None
        detector=sp.get('instrument_presence_detector') or {};rdv=sp.get('instrument_presence_stable') or {}
        tools=fused or instrument in {'clipper','scissors'} or any((bank.get(k) or {}).get('present',False) for bank in (detector,rdv) for k in ('clipper','scissors'))
        if tools:self.last_tools=t
        cut=instrument=='scissors' and verb=='cut' and target=='cystic_duct'
        if cut:self.cut_duct=True
        calot=instrument in {'hook','grasper','bipolar'} and verb not in {None,'null_verb'} and target in {'cystic_duct','cystic_artery','hepatocystic_triangle','calot_triangle','gallbladder_neck','cystic_pedicle'}
        off_bed=instrument in {'hook','grasper'} and verb=='dissect' and target in {'gallbladder','liver','cystic_plate'}
        held=self.fused_since is not None and t-self.fused_since>=self.clip_hold_sec-1e-8
        candidate=None
        if self.index==2:
            # A cut remains part of this phase; advance on subsequent off-bed dissection.
            absent=self.last_tools is not None and t-self.last_tools>=self.no_tools_sec-1e-8
            if off_bed and (self.cut_duct or absent):candidate=3
        elif self.index>=5 and instrument in {'grasper','specimen_bag'} and verb in {'retract','pull'}:candidate=6
        elif self.index>=4 and (instrument=='irrigator' or (instrument=='bipolar' and verb=='coagulate' and target=='liver')):candidate=5
        elif instrument=='specimen_bag' or (detector.get('specimen_bag') or {}).get('present',False):candidate=4
        elif held and self.index<2:candidate=2
        elif calot and self.index<2:candidate=1
        if candidate is not None and candidate>self.index:
            self.index=candidate;self.since=t;self.events.append({'name':PHASES[self.index],'since':t})
        return {'name':PHASES[self.index],'since':self.since,'method':'Task9 fixed causal estimates; revised after07/09 review','estimated':True}

class SafetyController:
    def __init__(self,confirm_thresholds,possible_thresholds,mode='teaching',cooldown_sec=None,settings=None):
        if mode not in {'live','teaching'}:raise ValueError('Safety mode must be live or teaching')
        cfg=settings if settings is not None else yaml.safe_load((ROOT/'configs/rules.yaml').read_text(encoding='utf-8-sig'))
        self.settings=cfg.get('alerts',{});phase_cfg=cfg.get('phase',{})
        self.phase=PhaseTracker(phase_cfg.get('clip_presence_hold_sec',2),phase_cfg.get('no_clipper_scissors_sec',30))
        self.confirm=dict(confirm_thresholds);self.possible=dict(possible_thresholds)
        if any(self.possible[k]>self.confirm[k] for k in self.confirm):raise ValueError('Possible cutoff exceeds confirm')
        self.mode=mode;self.cooldown=self.settings.get('sequence_cooldown_sec',30) if cooldown_sec is None else cooldown_sec
        self.history=deque();self.last_scored=-1.;self.last_t=-1.;self.previous_fused=False
        self.screen={k:NOT_DEMONSTRATED for k in self.confirm};self.pending={};self.last_alert={}
        self.clipped={};self.alert_log=[];self.documentation=[];self.suppressed=[];self.pending_alert=None
        self.used={};self.last_candidate={};self.previous_action=None;self.any_commit=False
    def suppress(self,event,reason,t):
        self.suppressed.append({'t_video':event['trigger_time'],'suppressed_at':t,'level':event['level'],
            'title':event['title'],'text':event['text'],'actions':event['actions'],'reason':reason})
    def flush(self,t,evidence=None,actions=None):
        if self.pending_alert is not None and t-self.pending_alert['window_start']>=self.settings.get('merge_window_sec',3)-1e-8:
            event=self.pending_alert;self.pending_alert=None
            if evidence is not None:
                if evidence['cvs_seen_last_60s'] and event['level'] in {'ANTICIPATORY','CRITICAL'}:
                    self.suppress(event,'joint CVS evidence became available before emission',t);return
                event['trigger_evidence']=event['evidence'];event['evidence']=evidence
                if event['level']=='ANTICIPATORY':event['actions']=list(actions or [])
            event['t_video']=t;event['merge_delay_sec']=t-event['trigger_time'];self.last_alert[event['level']]=t
            self.alert_log.append(event);return event
    def candidate(self,kind,t,evidence,actions,trigger):
        text=TEXTS.get(kind) if kind!='OK' else 'CVS criteria appear demonstrated at '+clock_text(evidence['cvs_seen_at'])+' - verify the view directly. Proceed at surgeon judgment.'
        event={'type':'info' if kind=='OK' else 'review','level':kind,'title':TITLES[kind],
            'rule':'safety_task9','text':text,'actions':list(actions) if kind=='ANTICIPATORY' else [],
            'trigger':trigger,'trigger_time':t,'window_start':t,'display_mode':self.mode,
            'reason':'Recent joint CVS model evidence is insufficient' if kind in {'ANTICIPATORY','CRITICAL'} else 'Recognition sequence / evidence review; missed detections are possible',
            'guideline':GUIDELINE,'bailout_guidance':BAILOUT,'guideline_source':GUIDELINE_URL,
            'evidence':evidence,'duration_sec':self.settings.get('banner_duration_sec',6)}
        if kind=='ANTICIPATORY' and self.any_commit:
            self.suppress(event,'clip/cut already detected; anticipatory prompt is pre-commit only',t);return
        maximum=self.settings.get(kind.lower()+'_max_per_case',1) if kind!='SEQUENCE' else None
        if maximum is not None and self.used.get(kind,0)>=maximum:
            self.suppress(event,'case-level alert limit',t);return
        if kind=='SEQUENCE' and t-self.last_alert.get(kind,-math.inf)<self.cooldown:
            self.suppress(event,'sequence cooldown',t);return
        self.used[kind]=self.used.get(kind,0)+1
        if self.pending_alert is None:self.pending_alert=event
        elif PRIORITY[kind]>PRIORITY[self.pending_alert['level']]:
            old=self.pending_alert;event['window_start']=old['window_start'];self.pending_alert=event
            self.suppress(old,'merged within3s; retained higher-level '+kind,t)
        else:self.suppress(event,'merged within3s; retained higher/equal-level '+self.pending_alert['level'],t)
    def finish(self):
        if self.pending_alert is not None:
            self.suppress(self.pending_alert,'run ended before causal merge window elapsed',self.last_t);self.pending_alert=None
    def update(self,sp,procedure,t):
        if not math.isfinite(t) or t<self.last_t:raise ValueError('Safety timestamps must be monotonic and finite')
        self.last_t=t
        if procedure!='cholecystectomy' or not (sp or {}).get('active',True):
            return {'phase':None,'next_step':None,'cvs_checklist':None,'safety':None,'flags':[],'documentation_request':None}
        cvs=(sp or {}).get('cvs');documentation=None
        if cvs:
            scored=float(cvs.get('t_scored',math.inf));values={k:float(cvs[k]) for k in self.confirm}
            if scored>t+1e-8:raise ValueError('Future CVS evidence')
            if self.last_scored<scored<=t+1e-8 and all(math.isfinite(v) and 0<=v<=1 for v in values.values()):
                self.history.append((scored,values));self.last_scored=scored
                if all(values[k]>=self.confirm[k] for k in self.confirm):documentation={'t_scored':scored,'file':f'cvs_documentation_{clock_text(scored).replace(":","-")}.jpg'}
        while self.history and self.history[0][0]<t-60:self.history.popleft()
        maxima={k:max((v[k] for _,v in self.history),default=0.) for k in self.confirm}
        joint=[second for second,v in self.history if all(v[k]>=self.confirm[k] for k in self.confirm)]
        seen=bool(joint);seen_at=joint[-1] if joint else None;count=sum(maxima[k]>=self.confirm[k] for k in self.confirm)
        checklist=[]
        for key,label,action in CRITERIA:
            desired=DEMONSTRATED if maxima[key]>=self.confirm[key] else UNCLEAR if maxima[key]>=self.possible[key] else NOT_DEMONSTRATED
            if desired==self.screen[key]:self.pending.pop(key,None)
            elif self.pending.get(key,(None,None))[0]!=desired:self.pending[key]=(desired,t)
            elif t-self.pending[key][1]>=2-1e-8:self.screen[key]=desired;self.pending.pop(key,None)
            checklist.append({'criterion':key,'label':label,'state':self.screen[key],'raw_state':desired,'best_last_60s':maxima[key],'confirm_threshold':self.confirm[key],'possible_threshold':self.possible[key],'missing_action':action})
        phase=self.phase.update(sp,t);next_index=min(self.phase.index+1,len(PHASES)-1)
        next_text='Next: '+PHASES[next_index] if self.phase.index<len(PHASES)-1 else 'Next: completion and review'
        if self.phase.index==1:next_text=f'Next: clip cystic duct and artery - CVS not yet fully demonstrated (AI detected {count}/3). Verify all three before clipping; the AI is a teaching prompt, not clearance.'
        fused=bool((sp or {}).get('clipper_fused'));onset=fused and not self.previous_fused;self.previous_fused=fused
        stable=(sp or {}).get('triplet_stable') or {};instrument,verb,target=(stable.get(k) for k in ('instrument','verb','target'))
        clip=instrument=='clipper' and verb=='clip' and target in {'cystic_duct','cystic_artery'}
        cut=instrument=='scissors' and verb=='cut' and target in {'cystic_duct','cystic_artery'}
        evidence={'cvs_seen_last_60s':seen,'cvs_seen_at':seen_at,'cvs_max_last_60s':maxima,'confirm_thresholds':self.confirm,'thresholds':self.confirm,'triplet_stable':stable,'clipper_fused':fused,'evidence_times':[second for second,_ in list(self.history)[-3:]]}
        missing=[action for key,_,action in CRITERIA if maxima[key]<self.confirm[key]]
        flags=[];ready=self.flush(t,evidence,missing)
        if ready:flags.append(ready)
        if onset and not seen:
            self.candidate('ANTICIPATORY',t,evidence,missing,'fused clip applier entry')
        identity=(instrument,verb,target) if clip or cut else None
        repeat=t-self.last_candidate.get('commit',-math.inf)>=self.settings.get('suppressed_repeat_interval_sec',30)
        if (clip or cut) and not seen and (identity!=self.previous_action or repeat):
            self.candidate('CRITICAL',t,evidence,[], 'first detected clip/cut without sufficient joint CVS evidence');self.last_candidate['commit']=t
        if cut and target not in self.clipped and (identity!=self.previous_action or t-self.last_candidate.get('sequence',-math.inf)>=self.cooldown):
            self.candidate('SEQUENCE',t,evidence,[],'cut detected; earlier same-structure clip not detected');self.last_candidate['sequence']=t
        if onset and seen:self.candidate('OK',t,evidence,[],'clip applier entry with recent joint CVS evidence')
        if clip:self.clipped.setdefault(target,t)
        if clip or cut:self.any_commit=True
        self.previous_action=identity
        ready=self.flush(t,evidence,missing)
        if ready:flags.append(ready)
        state={'cvs_seen_last_60s':seen,'cvs_seen_at':seen_at,'status_text':'CVS criteria appear demonstrated at '+clock_text(seen_at)+' - verify directly' if seen else f'CVS not fully demonstrated (AI detected {count}/3) - all three required before clipping','checklist_hysteresis_sec':2,'clinical_decision':False,'pending_alert':{'level':self.pending_alert['level'],'trigger_time':self.pending_alert['trigger_time']} if self.pending_alert else None,'suppressed_trigger_count':len(self.suppressed)}
        if self.mode=='teaching':state['suppressed_triggers']=list(self.suppressed)
        return {'phase':phase,'next_step':{'text':next_text,'method':'standard-order rule estimate, not a trained predictor'},'cvs_checklist':checklist,'safety':state,'flags':flags,'documentation_request':documentation}

def export_messages(path):
    rows=[]
    for mode in ('live','teaching'):
        for kind in ('ANTICIPATORY','CRITICAL','SEQUENCE','OK'):
            rows.append({'message_type':kind+'_TITLE','message':TITLES[kind],'trigger':'see configs/rules.yaml case limits / causal merge','mode':mode,'guideline_source':GUIDELINE_URL})
            text=TEXTS.get(kind,'CVS criteria appear demonstrated at <mm:ss> - verify the view directly. Proceed at surgeon judgment.')
            rows.append({'message_type':kind,'message':text,'trigger':'past model evidence only; not clinical clearance','mode':mode,'guideline_source':GUIDELINE_URL})
        for _,_,action in CRITERIA:rows.append({'message_type':'MISSING_CRITERION_ACTION','message':action,'trigger':'only criterion not demonstrated','mode':mode,'guideline_source':GUIDELINE_URL})
        rows.append({'message_type':'TEACHING_CONTEXT','message':GUIDELINE,'trigger':'teaching guideline card','mode':mode,'guideline_source':GUIDELINE_URL})
    for text in (DEMONSTRATED,UNCLEAR,NOT_DEMONSTRATED,
                 'CVS not fully demonstrated (AI detected X/3) - all three required before clipping',
                 'CVS criteria appear demonstrated at mm:ss - verify directly',
                 'Next: clip cystic duct and artery - CVS not yet fully demonstrated (AI detected X/3). Verify all three before clipping; the AI is a teaching prompt, not clearance.'):
        rows.append({'message_type':'CHECKLIST_OR_NEXT_STEP','message':text,'trigger':'past model evidence only','mode':'both','guideline_source':GUIDELINE_URL})
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8-sig') as stream:
        writer=csv.DictWriter(stream,fieldnames=['message_type','message','trigger','mode','guideline_source']);writer.writeheader();writer.writerows(rows)
