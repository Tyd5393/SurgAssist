"""Read existing live logs against segment tool labels; never run or tune models."""
import argparse,bisect,json
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from engine.pause import read_records
from engine.modules_det import CLASSES
from engine.rdv_runtime import INSTRUMENTS
GT=dict(zip(CLASSES,['Grasper','Bipolar','Hook','Scissors','Clipper','Irrigator','SpecimenBag']))
def prf(p,a):
    tp=sum(x and y for x,y in zip(p,a));fp=sum(x and not y for x,y in zip(p,a));fn=sum(not x and y for x,y in zip(p,a))
    return {'tp':tp,'fp':fp,'fn':fn,'support':sum(a),'precision':tp/(tp+fp) if tp+fp else 0,'recall':tp/(tp+fn) if tp+fn else 0,'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--suffix',default='v5');parser.add_argument('--output',type=Path,default=ROOT/'results/task8_presence_results.json');args=parser.parse_args()
    videos=[]
    for item in json.loads((ROOT/'data/demo_clips/segments.json').read_text())['segments']:
        run=ROOT/f'runs/demo_case{item["case"]:02}_{args.suffix}';rows=read_records(run);times=[r['t_video'] for r in rows]
        labels=item['tool_ground_truth_1hz'];seconds=[v['t_video'] for v in labels]
        selected=[rows[i]['specialist'] if (i:=bisect.bisect_right(times,t+1e-9)-1)>=0 else {} for t in seconds]
        methods={'rdv':{},'detector':{},'fused':{}};clipseries={}
        for name in CLASSES:
            actual=[bool(v['tools'][GT[name]]) for v in labels]
            rdv=[bool(s.get('instrument_presence_stable',{}).get(name,{}).get('present')) for s in selected]
            det=[bool(s.get('instrument_presence_detector',{}).get(name,{}).get('present')) for s in selected]
            if name in INSTRUMENTS:methods['rdv'][name]=prf(rdv,actual)
            methods['detector'][name]=prf(det,actual)
            if name=='clipper':
                fused=[bool(s.get('clipper_fused')) for s in selected];methods['fused'][name]=prf(fused,actual)
                clipseries={'rdv':rdv,'detector':det,'fused':fused};cliptruth=actual
        switches=[v['t_video'] for before,v in zip(labels,labels[1:]) if before['tools']!=v['tools']]
        fp={m:{'all_seconds':[t for t,p,y in zip(seconds,series,cliptruth) if p and not y],
               'near_switch_seconds':[t for t,p,y in zip(seconds,series,cliptruth) if p and not y and any(abs(t-s)<=3 for s in switches)]} for m,series in clipseries.items()}
        videos.append({'case':item['case'],'run':str(run),'n_annotation_seconds':len(labels),'methods':methods,
          'macro_f1_common_six':{m:float(np.mean([v['f1'] for k,v in tools.items() if k in INSTRUMENTS])) for m,tools in methods.items() if m!='fused'},
          'macro_f1_supported':{m:float(np.mean([v['f1'] for k,v in tools.items() if k in INSTRUMENTS and v['support']>0])) for m,tools in methods.items() if m!='fused'},
          'clipper_false_positives':fp})
    result={'videos':videos,'sampling':'Latest completed row at or before each 1Hz GT annotation; six-class macro uses zero for absent classes. No neural inference/no tuning.','near_switch':'Union of inclusive +/-3 seconds around any change in full seven-tool GT set, segment-start excluded.','caveat':'Two short unseen segments, not an independent benchmark; RDV-trained identities excluded according to Task4 audit.'}
    args.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps([{k:v[k] for k in ('case','macro_f1_common_six','clipper_false_positives')} for v in videos],indent=2))
if __name__=='__main__':main()
