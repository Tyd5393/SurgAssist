"""Binary AP and balanced accuracy with explicit ties and no test-set optimization."""
import numpy as np


def counts(y,pred):
    y=np.asarray(y,dtype=bool);pred=np.asarray(pred,dtype=bool)
    tp=int(np.sum(y&pred));fp=int(np.sum(~y&pred));fn=int(np.sum(y&~pred));tn=int(np.sum(~y&~pred))
    recall=tp/(tp+fn) if tp+fn else 0.0
    specificity=tn/(tn+fp) if tn+fp else 0.0
    return {"tp":tp,"fp":fp,"fn":fn,"tn":tn,"precision":tp/(tp+fp) if tp+fp else 0.0,
            "recall":recall,"specificity":specificity,"balanced_accuracy":(recall+specificity)/2}


def ap(y,p):
    y=np.asarray(y,dtype=int);p=np.asarray(p,dtype=float)
    order=np.argsort(-p,kind="stable");ordered=y[order];scores=p[order]
    ends=np.r_[np.flatnonzero(np.diff(scores)),len(scores)-1]
    tp=np.cumsum(ordered)[ends];precision=tp/(ends+1)
    recall=tp/max(1,int(y.sum()))
    return float(np.sum(np.diff(np.r_[0,recall])*precision))


def evaluate(y,p,thresholds):
    y=np.asarray(y);p=np.asarray(p)
    result={}
    for i,key in enumerate(("c1","c2","c3")):
        result[key]={"ap":ap(y[:,i],p[:,i]),**counts(y[:,i],p[:,i]>=thresholds[key]),"threshold":float(thresholds[key])}
    return {"n":len(y),"criteria":result,"map":float(np.mean([v["ap"] for v in result.values()])),
            "mean_balanced_accuracy":float(np.mean([v["balanced_accuracy"] for v in result.values()])),
            "all_three_met":counts(y.all(1),(p>=np.array([thresholds[k] for k in ("c1","c2","c3")])).all(1))}


def choose_thresholds(y,p):
    selected={};curves={}
    for i,key in enumerate(("c1","c2","c3")):
        candidates=np.unique(np.r_[0.0,p[:,i],1.0])
        values=[{"threshold":float(t),**counts(y[:,i],p[:,i]>=t)} for t in candidates]
        best=max(values,key=lambda v:(v["balanced_accuracy"],-abs(v["threshold"]-.5),v["threshold"]))
        selected[key]=best["threshold"];curves[key]=values
    return selected,curves
