"""Causal teaching/review state. Model evidence is not a clinical clearance."""
from collections import deque
import csv
import math
from pathlib import Path

GUIDELINE_URL='https://www.sages.org/publications/guidelines/safe-cholecystectomy-multi-society-practice-guideline/'
GUIDELINE='SAGES 2020 (expert opinion, paraphrase): briefly pause to verify CVS before clipping or dividing ductal or arterial structures.'
BAILOUT='If CVS remains unachievable and anatomy uncertain, consider an alternative strategy or bail-out with surgeon judgment.'
PHASES=('Preparation','Calot triangle dissection','Clipping and cutting','Gallbladder dissection','Packaging','Cleaning/coagulation','Retraction')
CRITERIA=(('c2','Hepatocystic triangle cleared','Clear the hepatocystic triangle'),
          ('c3','Lower gallbladder off the liver bed (cystic plate)','Free the lower gallbladder from the liver bed'),
          ('c1','Only two structures enter the gallbladder','Confirm only two structures enter the gallbladder'))
PRIORITY={'OK':0,'ANTICIPATORY':1,'CRITICAL':2,'SEQUENCE':3}

def clock_text(t):
    return f'{int(t)//60:02d}:{int(t)%60:02d}'

class PhaseTracker:
    """Fixed signal rules, no use of phase annotations or future predictions."""
    def __init__(self):
        self.index=0;self.since=0.;self.clipping_observed=False;self.events=[]

    def update(self,sp,t):
        stable=(sp or {}).get('triplet_stable') or {}
        instrument,verb,target=(stable.get(k) for k in ('instrument','verb','target'))
        fused=bool((sp or {}).get('clipper_fused'))
        clip=instrument=='clipper' and verb=='clip' and target in {'cystic_duct','cystic_artery'}
        if clip:self.clipping_observed=True
        detector=(sp or {}).get('instrument_presence_detector') or {}
        bag=instrument=='specimen_bag' or (detector.get('specimen_bag') or {}).get('present',False)
        calot=instrument in {'hook','grasper','bipolar'} and target in {
            'cystic_duct','cystic_artery','hepatocystic_triangle','calot_triangle','gallbladder_neck','cystic_pedicle'}
        cutting=instrument=='scissors' and verb=='cut' and target in {'cystic_duct','cystic_artery'}
        candidate=None
        if self.index>=5 and instrument in {'grasper','specimen_bag'} and verb in {'retract','pull'}:
            candidate=6
        elif self.index>=4 and (instrument=='irrigator' or (instrument=='bipolar' and verb=='coagulate' and target=='liver')):
            candidate=5
        elif bag:candidate=4
        elif fused or cutting or clip:candidate=2
        elif calot:candidate=1
        elif self.clipping_observed and instrument in {'hook','grasper'} and target in {'gallbladder','liver','cystic_plate'}:
            candidate=3
        if candidate is not None and candidate!=self.index and (candidate>self.index or {candidate,self.index}=={1,2}):
            self.index=candidate;self.since=t
            self.events.append({'name':PHASES[self.index],'since':t})
        return {'name':PHASES[self.index],'since':self.since,'method':'fixed causal signal rules'}

class SafetyController:
    def __init__(self,confirm_thresholds,possible_thresholds,mode='teaching',cooldown_sec=30):
        if mode not in {'live','teaching'}:raise ValueError('Safety mode must be live or teaching')
        self.confirm=dict(confirm_thresholds);self.possible=dict(possible_thresholds)
        if any(self.possible[k]>self.confirm[k] for k in self.confirm):raise ValueError('Possible cutoff exceeds confirm')
        self.mode=mode;self.cooldown=cooldown_sec;self.history=deque();self.last_scored=-1.
        self.last_t=-1.;self.phase=PhaseTracker();self.previous_fused=False
        self.screen={k:'Not seen' for k in self.confirm};self.pending={}
        self.last_alert={};self.clipped={};self.alert_log=[];self.documentation=[]

    def _emit(self,kind,text,trigger,t,reason,evidence):
        if kind in self.last_alert and t-self.last_alert[kind]<self.cooldown:return None
        self.last_alert[kind]=t
        value={'type':'info' if kind=='OK' else 'review','level':kind,
               'rule':'safety_task8','text':text,'trigger':trigger,'display_mode':self.mode,
               'reason':reason,'guideline':GUIDELINE,'bailout_guidance':BAILOUT,
               'guideline_source':GUIDELINE_URL,'evidence':evidence,'duration_sec':6}
        value['t_video']=t
        self.alert_log.append(value);return value

    def update(self,sp,procedure,t):
        if not math.isfinite(t) or t<self.last_t:raise ValueError('Safety timestamps must be monotonic and finite')
        self.last_t=t
        if procedure!='cholecystectomy' or not (sp or {}).get('active',True):
            return {'phase':None,'next_step':None,'cvs_checklist':None,'safety':None,'flags':[],'documentation_request':None}
        cvs=(sp or {}).get('cvs');documentation=None
        if cvs:
            scored=float(cvs.get('t_scored',float('inf')))
            values={k:float(cvs[k]) for k in self.confirm}
            if scored>t+1e-8:raise ValueError('Future CVS evidence')
            if self.last_scored<scored<=t+1e-8 and all(math.isfinite(v) and 0<=v<=1 for v in values.values()):
                self.history.append((scored,values));self.last_scored=scored
                if all(values[k]>=self.confirm[k] for k in self.confirm):
                    documentation={'t_scored':scored,'file':f'cvs_documentation_{clock_text(scored).replace(":","-")}.jpg'}
        while self.history and self.history[0][0]<t-60:self.history.popleft()
        maxima={k:max((v[k] for _,v in self.history),default=0.) for k in self.confirm}
        joint=[second for second,v in self.history if all(v[k]>=self.confirm[k] for k in self.confirm)]
        seen=bool(joint);seen_at=joint[-1] if joint else None
        checklist=[]
        for key,label,action in CRITERIA:
            desired='Seen' if maxima[key]>=self.confirm[key] else 'Not clear yet' if maxima[key]>=self.possible[key] else 'Not seen'
            if desired==self.screen[key]:self.pending.pop(key,None)
            elif self.pending.get(key,(None,None))[0]!=desired:self.pending[key]=(desired,t)
            elif t-self.pending[key][1]>=2-1e-8:
                self.screen[key]=desired;self.pending.pop(key,None)
            checklist.append({'criterion':key,'label':label,'state':self.screen[key],
                'raw_state':desired,'best_last_60s':maxima[key],'confirm_threshold':self.confirm[key],
                'possible_threshold':self.possible[key],'missing_action':action})
        before=self.phase.index;phase=self.phase.update(sp,t)
        next_index=min(self.phase.index+1,len(PHASES)-1)
        next_text='Next: '+PHASES[next_index] if self.phase.index<len(PHASES)-1 else 'Next: completion and review'
        if self.phase.index==1:
            count=sum(maxima[k]>=self.confirm[k] for k in self.confirm)
            next_text='Next: clip cystic duct and artery - requires CVS'+(f' ({count} of 3 seen)' if self.mode=='teaching' else '')
        fused=bool((sp or {}).get('clipper_fused'))
        onset=(fused and not self.previous_fused) or (before!=self.phase.index and self.phase.index==2)
        self.previous_fused=fused
        stable=(sp or {}).get('triplet_stable') or {}
        instrument,verb,target=(stable.get(k) for k in ('instrument','verb','target'))
        clip=instrument=='clipper' and verb=='clip' and target in {'cystic_duct','cystic_artery'}
        cut=instrument=='scissors' and verb=='cut' and target in {'cystic_duct','cystic_artery'}
        evidence={'cvs_seen_last_60s':seen,'cvs_seen_at':seen_at,'cvs_max_last_60s':maxima,
                  'confirm_thresholds':self.confirm,'triplet_stable':stable,'clipper_fused':fused,
                  'evidence_times':[second for second,_ in list(self.history)[-3:]]}
        flags=[]
        def emit(kind,text,trigger,reason):
            value=self._emit(kind,text,trigger,t,reason,evidence)
            if value:flags.append(value)
        # Missing actions use raw maxima, not the delayed display state. If all
        # separate maxima pass but no joint step did, explicitly request joint verification.
        missing=[action for key,_,action in CRITERIA if maxima[key]<self.confirm[key]]
        if not missing:missing=['Verify all three criteria together in one view']
        if onset and not seen:
            emit('ANTICIPATORY','Clip applier in view - CVS not yet seen. Before clipping: '+' / '.join(missing),
                 'fused clipper entry or transition to Clipping and cutting',reason='No simultaneous all-three confirm step in the preceding window')
        if (clip or cut) and not seen:
            emit('CRITICAL','Clipping/cutting without CVS seen - consider a time-out (SAGES)',
                 'stable clipper-clip or scissors-cut on cystic duct/artery',reason='Recognized ductal/arterial action lacks recent joint CVS model evidence')
        if cut and target not in self.clipped:
            emit('SEQUENCE','Cutting before clipping on '+target.replace('_',' '),
                 'stable scissors-cut without earlier same-structure clipper-clip',reason='No preceding recognized clip on this structure; missed recognition is possible')
        if onset and seen:
            emit('OK','CVS seen at '+clock_text(seen_at)+' - proceed per surgeon judgment',
                 'clipping starts with recent simultaneous CVS model evidence',reason='All three confirm cutoffs were met at one past scoring step')
        if clip:self.clipped.setdefault(target,t)
        flags.sort(key=lambda f:PRIORITY[f['level']],reverse=True)
        state={'cvs_seen_last_60s':seen,'cvs_seen_at':seen_at,
               'status_text':'CVS seen at '+clock_text(seen_at) if seen else 'CVS not yet seen jointly',
               'checklist_hysteresis_sec':2,'clinical_decision':False}
        return {'phase':phase,'next_step':{'text':next_text,'method':'standard-order rule, not a trained predictor'},
                'cvs_checklist':checklist,'safety':state,'flags':flags,'documentation_request':documentation}

def export_messages(path):
    rows=[]
    for mode in ('live','teaching'):
        for kind,text,trigger in (
            ('ANTICIPATORY','Clip applier in view - CVS not yet seen. Before clipping: <missing criteria actions>',
             'fused presence enters, or phase changes to Clipping and cutting, without joint CVS in prior window'),
            ('CRITICAL','Clipping/cutting without CVS seen - consider a time-out (SAGES)','stable clipper-clip/scissors-cut on cystic duct/artery without recent joint CVS'),
            ('SEQUENCE','Cutting before clipping on <structure>','scissors-cut and no earlier same-structure clipper-clip'),
            ('OK','CVS seen at <mm:ss> - proceed per surgeon judgment','clipping onset with recent joint CVS')):
            rows.append({'message_type':kind,'message':text,'trigger':trigger,'mode':mode,'guideline_source':GUIDELINE_URL})
        for _,_,action in CRITERIA:
            rows.append({'message_type':'MISSING_CRITERION_ACTION','message':action,'trigger':'criterion below confirm cutoff',
                         'mode':mode,'guideline_source':GUIDELINE_URL})
        for text in (GUIDELINE,BAILOUT):
            rows.append({'message_type':'TEACHING_CONTEXT','message':text,'trigger':'teaching side card','mode':mode,'guideline_source':GUIDELINE_URL})
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8-sig') as stream:
        writer=csv.DictWriter(stream,fieldnames=['message_type','message','trigger','mode','guideline_source'])
        writer.writeheader();writer.writerows(rows)
