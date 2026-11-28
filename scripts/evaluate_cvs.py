"""VAL-only joint CVS F0.5 selection; re-read fixed TEST predictions, no model inference."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
import yaml

ROOT=Path(__file__).resolve().parents[1]
KEYS=('c1','c2','c3')

def joint_metrics(y,p,thresholds):
    truth=np.asarray(y,dtype=bool).all(1)
    prediction=(np.asarray(p)>=np.asarray([thresholds[k] for k in KEYS])).all(1)
    tp=int(np.sum(truth&prediction));fp=int(np.sum(~truth&prediction))
    fn=int(np.sum(truth&~prediction));tn=int(np.sum(~truth&~prediction))
    return {'n':len(y),'tp':tp,'fp':fp,'fn':fn,'tn':tn,'precision':tp/(tp+fp) if tp+fp else 0.,
            'recall':tp/(tp+fn) if tp+fn else 0.,'f0_5':1.25*tp/(1.25*tp+.25*fn+fp) if tp+fp+fn else 0.}

def read_scores(path):
    with Path(path).open(encoding='utf-8-sig') as stream:rows=list(csv.DictReader(stream))
    y=np.array([[int(r['y_'+k]) for k in KEYS] for r in rows])
    p=np.array([[float(r['p_'+k]) for k in KEYS] for r in rows])
    return y,p

def select_confirm(y,p):
    # Declared before reading TEST: tie -> precision, then higher common cutoff.
    candidates=[{'threshold':i/100,**joint_metrics(y,p,{k:i/100 for k in KEYS})} for i in range(5,96)]
    return max(candidates,key=lambda m:(m['f0_5'],m['precision'],m['threshold'])),candidates

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--val',type=Path,default=ROOT/'results/task7_scores_val.csv')
    parser.add_argument('--test',type=Path,default=ROOT/'results/task7_scores_test.csv')
    parser.add_argument('--out',type=Path,default=ROOT/'results/task8_cvs_operating_points.json')
    parser.add_argument('--write-config',action='store_true');args=parser.parse_args()
    old=json.loads((ROOT/'results/task7_validation_choice.json').read_text())['thresholds']
    y,p=read_scores(args.val);best,curves=select_confirm(y,p)
    confirm={k:best['threshold'] for k in KEYS}
    result={'selection':'VAL joint all-three F0.5; common threshold0.05..0.95 step0.01; tie precision then higher cutoff',
            'labels':'majority of three expert raters; joint positive only when all three majority labels are positive',
            'confirm_threshold':best['threshold'],'possible_thresholds':old,'val_confirm':best,
            'val_possible':joint_metrics(y,p,old),'val_candidates':curves,
            'test_note':'re-reads Task7 predictions already scored once; no TEST inference or selection',
            'guideline':'https://www.sages.org/publications/guidelines/safe-cholecystectomy-multi-society-practice-guideline/',
            'scores_sha256':{str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in (args.val,args.test)}}
    # The selected threshold above is fixed before loading the saved TEST table.
    yt,pt=read_scores(args.test)
    result['test_confirm']=joint_metrics(yt,pt,confirm)
    result['test_task7_possible']=joint_metrics(yt,pt,old)
    if args.write_config:
        path=ROOT/'configs/cvs.yaml';cfg=yaml.safe_load(path.read_text())
        cfg['possible_thresholds']=old;cfg['thresholds']=confirm
        cfg['confirm_operating_point']={'threshold':best['threshold'],'objective':'joint VAL F0.5','source':'results/task8_cvs_operating_points.json'}
        cfg['validation_status']='validated on Endoscapes val, task 8 confirm'
        cfg['criterion_names']={'c1':'Only two structures enter the gallbladder','c2':'Hepatocystic triangle cleared','c3':'Lower gallbladder off the liver bed (cystic plate)'}
        path.write_text('# Task7 per-criterion thresholds retained as possible_thresholds, DISPLAY ONLY.\n'+yaml.safe_dump(cfg,sort_keys=False))
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='val_candidates'},indent=2))

if __name__=='__main__':main()
