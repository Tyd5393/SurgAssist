"""All-clip, real-speed other-procedure demonstration with explicitly delayed results."""
import argparse
import bisect
import json
from pathlib import Path
import time
import cv2
import numpy as np
from PIL import Image,ImageDraw

from .media import VideoWriter
from .modules_general import GeneralModule,PLAIN
from .overlay import OverlayRenderer,past_row_index
from .sources import VideoSource

ROOT=Path(__file__).resolve().parents[1]

class OtherRenderer:
    def __init__(self):self.ui=OverlayRenderer();self.base=None;self.last_time=None
    def render(self,frame,row,t):
        cache_key=(row['t_video'],(row.get('current_clip') or {}).get('release_path'))
        if self.base is None or cache_key!=self.last_time:
            self.last_time=cache_key;image=Image.new('RGB',(1920,1080),'#0B111B');d=ImageDraw.Draw(image)
            text=self.ui.text;wrapped=self.ui.wrapped
            text(d,(28,22),'SurgAssist | Beyond gallbladder surgery',32,bold=True)
            text(d,(1330,30),'Held-out patients | teaching evaluation',22,'#96A7BC')
            d.rounded_rectangle((1328,110,1896,1035),radius=20,fill='#141F2E')
            current=row.get('current_clip') or {};done=row.get('completed_clip')
            text(d,(1358,138),'CURRENT SOURCE',18,'#96A7BC',True)
            wrapped(d,(1358,175),'Patient '+current.get('patient','—')+' | '+current.get('procedure','Title / transition'),500,25,max_lines=3)
            text(d,(1358,290),'CURRENT TRUE LABEL',17,'#96A7BC',True)
            text(d,(1358,326),PLAIN.get(current.get('label'),'—'),27)
            d.line((1358,389,1864,389),fill='#2B394B')
            text(d,(1358,410),'LAST COMPLETED CLIP',18,'#96A7BC',True)
            if done:
                text(d,(1358,444),f"Patient {done['patient']} | input ended {done['t_scored']:.2f}s",16,'#96A7BC')
                text(d,(1358,492),'OUR TRAINED HEAD',16,'#96A7BC',True)
                color='#64D5AE' if done['correct'] else '#FF8E96'
                wrapped(d,(1358,522),PLAIN[done['predicted']],500,29,color,max_lines=2,bold=True)
                text(d,(1358,585),'TRUE: '+PLAIN[done['true_label']],23)
                text(d,(1358,635),'ZERO-SHOT: '+PLAIN[done['zero_shot_action']],22,'#96A7BC')
                text(d,(1358,680),'Match' if done['correct'] else 'Mismatch',22,color,True)
                text(d,(1358,720),f"Raw head confidence {done['prob']:.1%}",18,'#96A7BC')
            else:wrapped(d,(1358,468),'Waiting for a complete past clip and its result…',500,24,max_lines=3)
            text(d,(1358,795),'SELECTIVE STABLE DISPLAY',16,'#96A7BC',True)
            general=row.get('general') or {}
            text(d,(1358,827),general.get('display_label_plain','-'),25)
            wrapped(d,(1358,887),'The evaluation card shows raw predictions, including errors. It is separate from selective display.',500,17,'#96A7BC',max_lines=4)
            text(d,(28,863),'Every requested test-patient clip, in file order. No clip selection.',23)
            text(d,(28,903),'A completed-clip result uses only that already-arrived clip; its ID and end time are shown.',20,'#96A7BC')
            text(d,(28,965),f"Completed clips: {row.get('completed_count',0)} / {row['total_clips']}",22,'#96A7BC')
            text(d,(28,1032),'Research prototype - not for clinical decisions',18,'#96A7BC')
            self.base=cv2.cvtColor(np.asarray(image),cv2.COLOR_RGB2BGR)
        result=self.base.copy();h,w=frame.shape[:2];scale=min(1280/w,720/h);nw,nh=round(w*scale),round(h*scale)
        x,y=24+(1280-nw)//2,110+(720-nh)//2
        result[y:y+nh,x:x+nw]=cv2.resize(frame,(nw,nh))
        cv2.putText(result,f'{t:06.2f}s',(1080,70),cv2.FONT_HERSHEY_SIMPLEX,.8,(220,220,220),2,cv2.LINE_AA)
        return result

def classification_metrics(results,key='predicted'):
    classes=list(PLAIN);matrix=np.zeros((7,7),dtype=int)
    for r in results:matrix[classes.index(r['true_label']),classes.index(r[key])]+=1
    support=matrix.sum(1);tp=np.diag(matrix);den=matrix.sum(0)+support
    f1=np.divide(2*tp,den,out=np.zeros(7,dtype=float),where=den>0)
    return {'n':len(results),'accuracy':float(tp.sum()/len(results)),
            'macro_f1_present_classes':float(f1[support>0].mean()),'macro_f1_all_seven':float(f1.mean()),
            'classes_present':[c for c,n in zip(classes,support) if n>0],
            'class_order':classes,'support':support.tolist(),'confusion_matrix':matrix.tolist()}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--manifest',type=Path,default=ROOT/'data/demo_clips/other_procedures.json')
    parser.add_argument('--run-id',default='other_procedures_v5');args=parser.parse_args()
    import torch
    torch.set_num_threads(4);cv2.setNumThreads(2)
    manifest=json.loads(args.manifest.read_text());clips=manifest['clips'];spans=manifest['spans']
    directory=ROOT/'runs'/args.run_id;directory.mkdir(parents=True,exist_ok=True)
    if (directory/'live.jsonl').exists():raise FileExistsError(directory/'live.jsonl')
    module=GeneralModule();source=VideoSource('file',path=manifest['video']);source.retain_history_sec=3.
    config={'run_id':args.run_id,'video_path':manifest['video'],'display_mode':'teaching','modules':['general_action'],
            'input_window':'exact30 published frames ending each clip; about0.83Hz','head':module.head}
    (directory/'run_config.json').write_text(json.dumps(config,indent=2)+'\n')
    results=[];pending=0;job=None;last_done=None;rows=[];renderer=OtherRenderer();started=time.monotonic();error=None
    span_starts=[span['start_frame']/25 for span in spans]
    try:
        source.start();started=time.monotonic();tick=started
        with (directory/'live.jsonl').open('x',encoding='utf-8',buffering=1) as stream:
            while True:
                delay=tick-time.monotonic()
                if delay>0:time.sleep(delay)
                frame=source.read_newest(timeout=.1)
                if frame is None:
                    if source.done:break
                    tick+=.2;continue
                completed=module.poll(frame.t_video)
                if completed is not None:
                    assert job is not None and completed['t_scored']==job['t_endpoint']
                    assert min(completed['input_times'])>=job['start_frame']/25-1e-8
                    last_done={'patient':job['patient'],'clip':job['release_path'],'true_label':job['label'],
                        'predicted':completed['action'],'prob':completed['prob'],'zero_shot_action':completed['zero_shot_action'],
                        't_scored':completed['t_scored'],'first_emitted_at':frame.t_video,
                        'input_times':completed['input_times'],'inference_ms':completed['inference_ms'],
                        'correct':completed['action']==job['label'],'selective_visible':completed['display_visible']}
                    results.append(last_done);job=None
                if pending<len(clips) and clips[pending]['t_endpoint']<=frame.t_video and module.future is None:
                    clip=clips[pending];end=clip['t_endpoint'];begin=clip['start_frame']/25
                    inputs=[f for f in source.past_frames(end) if f.t_video>=begin-1e-8]
                    assert len(inputs)==30,(len(inputs),clip['release_path'])
                    assert module.submit(inputs,end)
                    job=clip;pending+=1
                current=spans[bisect.bisect_right(span_starts,frame.t_video)-1]
                record={'run_id':args.run_id,'t_video':frame.t_video,'mode':'live_recorded','display_mode':'teaching',
                        'general':module.latest,'current_clip':current if current['kind']=='clip' else None,
                        'completed_clip':last_done,'completed_count':len(results),'total_clips':len(clips)}
                pixels=renderer.render(frame.image,record,frame.t_video)
                cv2.imwrite(str(directory/'latest_overlay.jpg'),pixels)
                record['latency_ms']=(time.time()-frame.t_wall_in)*1000
                stream.write(json.dumps(record,allow_nan=False)+'\n');rows.append(record)
                tick+=.2
                if tick<time.monotonic():tick=time.monotonic()+.2
        assert len(results)==len(clips),(len(results),len(clips))
    except Exception as exc:
        error=f'{type(exc).__name__}: {exc}';raise
    finally:
        source.stop();module.close()
        summary={'run_id':args.run_id,'elapsed_seconds':time.monotonic()-started,'error':error,'clips_expected':len(clips),
                 'clips_completed':len(results),'head':module.head,'head_sha256':module.head_sha256,
                 'steps':len(rows),'completed_clip_rate_hz':len(results)/max(.001,time.monotonic()-started),
                 'latency_median_ms':float(np.median([r['latency_ms'] for r in rows])) if rows else None}
        (directory/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    evaluation={'scope':'all requested test-patient clips, first30 frames exactly as shown; no selection',
                'prediction_display':'raw completed-clip prediction shown next to that completed clip true label, explicitly identified by clip ID/input end time; never future-frame predictions',
                'head':classification_metrics(results),'zero_shot':classification_metrics(results,'zero_shot_action'),
                'selective_visible_clips':sum(r['selective_visible'] for r in results),'clips':results,'live_summary':summary}
    (ROOT/'results/task8_other_results.json').write_text(json.dumps(evaluation,indent=2)+'\n')
    times=[r['t_video'] for r in rows];capture=cv2.VideoCapture(manifest['video']);index=0;renderer=OtherRenderer()
    with VideoWriter(directory/'overlay.mp4',(1920,1080),25) as writer:
        while True:
            ok,frame=capture.read()
            if not ok:break
            t=index/25;j=past_row_index(times,t)
            row=rows[max(0,j)] if j>=0 else {'t_video':0,'total_clips':len(clips),'general':{},'current_clip':None}
            span=spans[bisect.bisect_right(span_starts,t)-1]
            row={**row,'current_clip':span if span['kind']=='clip' else None}
            writer.write(renderer.render(frame,row,t));index+=1
            if index%1000==0:print(f'Other overlay {index}/{manifest["frames"]}',flush=True)
    capture.release();assert index==manifest['frames']
    cv2.imwrite(str(ROOT/'results/overlay_preview_other.jpg'),cv2.imread(str(directory/'latest_overlay.jpg')))
    (ROOT/'results/task8_other_complete.json').write_text(json.dumps({'complete':True,'run':args.run_id,'frames':index})+'\n')
    print(json.dumps({k:v for k,v in evaluation.items() if k!='clips'},indent=2),flush=True)

if __name__=='__main__':main()
