"""Frame-indexed phase/alert audit and previews for the fixed submission runs."""
import argparse
import bisect
from collections import Counter
import csv
import json
from pathlib import Path
import sys
import cv2
import numpy as np
import yaml

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engine.pause import read_records,source_video,make_pause_card
from engine.overlay import OverlayRenderer
from engine.safety import SafetyController,PHASES,export_messages

GT_NAMES={'Preparation':PHASES[0],'CalotTriangleDissection':PHASES[1],'ClippingCutting':PHASES[2],
          'GallbladderDissection':PHASES[3],'GallbladderPackaging':PHASES[4],
          'CleaningCoagulation':PHASES[5],'GallbladderRetraction':PHASES[6]}

def phase_metrics(rows,item):
    path=ROOT/f'data/cholec80_case{item["case"]:02}/phase_annotations/video{item["case"]:02}-phase.txt'
    truth={}
    for line in path.read_text().splitlines()[1:]:
        frame,label=line.split();truth[int(frame)]=GT_NAMES[label]
    times=[r['t_video'] for r in rows];matrix=np.zeros((7,7),dtype=int)
    for frame in range(item['frames']):
        index=bisect.bisect_right(times,frame/item['fps']+1e-9)-1
        predicted=rows[index]['phase']['name'] if index>=0 else PHASES[0]
        actual=truth[item['source_start_frame']+frame]
        matrix[PHASES.index(actual),PHASES.index(predicted)]+=1
    support=matrix.sum(1);diagonal=np.diag(matrix)
    return {'frames':int(matrix.sum()),'accuracy':float(diagonal.sum()/matrix.sum()),'class_order':list(PHASES),
            'per_phase_recall':{name:float(tp/n) if n else None for name,tp,n in zip(PHASES,diagonal,support)},
            'support':support.tolist(),'confusion_matrix':matrix.tolist(),'source_file':str(path),
            'alignment':'all source frames; hold latest row t_video<=frame time; initial Preparation, no unseen prehistory'},truth

def save_preview(directory,rows,chosen,out):
    capture=cv2.VideoCapture(str(source_video(directory)));fps=capture.get(cv2.CAP_PROP_FPS);count=capture.get(cv2.CAP_PROP_FRAME_COUNT)
    frame_index=round(chosen['t_video']*fps);capture.set(cv2.CAP_PROP_POS_FRAMES,frame_index)
    ok,frame=capture.read();capture.release();assert ok
    renderer=OverlayRenderer(run_dir=directory)
    for row in rows:
        if row['t_video']>chosen['t_video']:break
        renderer.update(row)
    image=renderer.render(frame,chosen,chosen['t_video'],count/fps)
    assert cv2.imwrite(str(out),image,[cv2.IMWRITE_JPEG_QUALITY,95])
    out.with_suffix('.source.json').write_text(json.dumps({'run':directory.name,'t_video':chosen['t_video'],'frame_index':frame_index,'row':chosen},indent=2)+'\n')

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,default=ROOT/'results/task8_live_results.json');args=parser.parse_args()
    cfg=yaml.safe_load((ROOT/'configs/cvs.yaml').read_text());items=json.loads((ROOT/'data/demo_clips/segments.json').read_text())['segments']
    jobs=[(9,'demo_case09_v5'),(7,'demo_case07_v5'),(9,'demo_case09_live_v5')];audits=[];all_messages=[];cvs_preview=False
    for case,name in jobs:
        item=next(i for i in items if i['case']==case);directory=ROOT/'runs'/name
        rows=read_records(directory);summary=json.loads((directory/'summary.json').read_text());assert summary['error'] is None
        controller=SafetyController(cfg['thresholds'],cfg['possible_thresholds'],summary['display_mode'])
        gen={};cvs={};flags=[]
        for row in rows:
            t=row['t_video'];value=row['general']
            assert value['head']=='full' and value['display_tau']==.6
            if value['t_scored'] is not None:
                assert max(value['input_times'])<=value['t_scored']<=t
                assert value['display_visible']==(value['stable_prob'] is not None and value['stable_prob']>=.6)
                gen[value['t_scored']]=value
            cv=row['specialist'].get('cvs')
            if cv:
                assert max(cv['input_times'])<=cv['t_scored']<=t
                assert cv['thresholds']==cfg['thresholds']
                assert cv['all_met']==all(cv[k]>=cfg['thresholds'][k] for k in cfg['thresholds'])
                cvs[cv['t_scored']]=cv
            replay=controller.update(row['specialist'],'cholecystectomy',t)
            assert replay['phase']==row['phase'] and replay['cvs_checklist']==row['cvs_checklist'] and replay['safety']==row['safety']
            assert [(f['level'],f['text'],f['trigger']) for f in replay['flags']]==[(f['level'],f['text'],f['trigger']) for f in row['flags']]
            for flag in row['flags']:
                assert all(second<=t for second in flag.get('evidence_times',[]))
                flags.append({'t_video':t,**flag})
                all_messages.append({'message_type':flag['level'],'message':flag['text'],'trigger':flag['trigger'],
                                     'mode':row['display_mode'],'guideline_source':flag['guideline_source']})
        phases,truth=phase_metrics(rows,item)
        first_gt=next(r['t_video'] for r in item['tool_ground_truth_1hz'] if r['tools']['Clipper'])
        for flag in flags:
            flag['ground_truth_phase']=truth[item['source_start_frame']+min(item['frames']-1,round(flag['t_video']*item['fps']))]
            flag['minus_first_gt_clipper_seconds']=flag['t_video']-first_gt
        for document in summary['cvs_documentation']:
            source_index=round(document['t_scored']*25)
            capture=cv2.VideoCapture(str(source_video(directory)));capture.set(cv2.CAP_PROP_POS_FRAMES,source_index)
            ok,frame=capture.read();capture.release();assert ok
            assert cv2.imencode('.jpg',frame)[1].tobytes()==(directory/document['file']).read_bytes()
        audit={'case':case,'run_id':name,'mode':summary['display_mode'],'summary':summary,'phase':phases,
               'first_gt_clipper_second':first_gt,'first_gt_clipping_phase_second':next((r['start_sec']-item['source_offset_sec'] for r in item['source_phase_ranges'] if r['phase']=='ClippingCutting'),None),
               'alerts':flags,'alert_counts':dict(Counter(f['level'] for f in flags)),
               'cvs_confirm_steps':[t for t,v in cvs.items() if v['all_met']],
               'general_raw_action_distribution':dict(Counter(v['action'] for v in gen.values())),
               'general_stable_action_distribution':dict(Counter(v['stable'] or 'unstable' for v in gen.values())),
               'general_results':len(gen),'general_display_visible_results':sum(v['display_visible'] for v in gen.values()),
               'general_display_coverage':sum(v['display_visible'] for v in gen.values())/len(gen) if gen else None,
               'causal_and_independent_rule_replay':'passed'}
        audits.append(audit)
        if name in {'demo_case09_v5','demo_case09_live_v5'}:
            candidates=[r for r in rows if any(f['level']=='ANTICIPATORY' for f in r['flags']) and r['flags'][0]['level']=='ANTICIPATORY']
            assert candidates,'No actual anticipatory-only preview candidate'
            suffix='teaching' if summary['display_mode']=='teaching' else 'live'
            save_preview(directory,rows,candidates[0],ROOT/f'results/overlay_preview_v5_{suffix}.jpg')
        if not cvs_preview:
            candidates=[r for r in rows if (r['specialist'].get('cvs') or {}).get('all_met')]
            if candidates:
                save_preview(directory,rows,candidates[0],ROOT/'results/overlay_preview_v5_cvs.jpg');cvs_preview=True
        if summary['display_mode']=='teaching':make_pause_card(directory,80)
    (ROOT/'results/overlay_preview_v5_cvs_status.json').write_text(json.dumps({'available':cvs_preview,
        'reason':'actual joint confirm step found' if cvs_preview else 'No joint CVS confirm step in the three final demo runs; no image fabricated'},indent=2)+'\n')
    export_messages(ROOT/'results/safety_messages_for_review.csv')
    path=ROOT/'results/safety_messages_for_review.csv'
    with path.open(encoding='utf-8-sig',newline='') as stream:messages=list(csv.DictReader(stream))
    seen={tuple(r.values()) for r in messages}
    for row in all_messages:
        if tuple(row.values()) not in seen:messages.append(row);seen.add(tuple(row.values()))
    with path.open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=['message_type','message','trigger','mode','guideline_source']);writer.writeheader();writer.writerows(messages)
    args.out.write_text(json.dumps({'runs':audits,'clinical_validation':False,'phase_rules_tuned_on_these_segments':False,
       'alignment_caveat':'frame-indexed log outputs, not exact browser availability time; E2E latency separately measured'},indent=2)+'\n')
    print(json.dumps([{'run':r['run_id'],'phase_accuracy':r['phase']['accuracy'],'alerts':r['alert_counts'],
                      'cvs_steps':len(r['cvs_confirm_steps']),'general_coverage':r['general_display_coverage']} for r in audits],indent=2),flush=True)

if __name__=='__main__':main()
