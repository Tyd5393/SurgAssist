"""Train on train videos, select only on validation; test entrypoint is single-use."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
import sys
import time

import numpy as np
import torch
import yaml

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine.det_runtime import local_yolo

DATA=ROOT/"data/m2cai16_tool_locations/yolo/dataset.yaml"
RUN=ROOT/"runs/detector/task5_yolov8s_v1"
OUTPUT=ROOT/"models/detector"


def checksum(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def train():
    if (RUN/"args.yaml").exists():
        raise FileExistsError("Training run already exists; preserve it rather than silently incrementing the run name")
    YOLO=local_yolo()
    torch.set_num_threads(4)
    args={"data":str(DATA),"epochs":60,"patience":15,"imgsz":640,"batch":8,"device":0,
          "workers":2,"seed":42,"deterministic":True,"optimizer":"AdamW","lr0":.001,"lrf":.01,
          "cache":False,"amp":False,"plots":True,"val":True,"save":True,"save_period":10,
          "project":str(ROOT/"runs/detector"),"name":RUN.name,"exist_ok":False}
    # FP32 avoids Ultralytics' AMP probe downloading a different model. Memory fallback is
    # decided only if an actual OOM occurs; no demo/test outcome controls training.
    plan={"arguments":args,"pretrained":str(OUTPUT/"pretrained/yolov8s.pt"),
          "pretrained_sha256":checksum(OUTPUT/"pretrained/yolov8s.pt"),
          "ultralytics":importlib.metadata.version("ultralytics"),"torch":torch.__version__,
          "gpu":torch.cuda.get_device_name(0),"test_evaluation_during_training":False,
          "precision_reason":"FP32 avoids downloading an unrelated model for AMP check; safe batch based on actual GPU memory",
          "hyperparameter_policy":"task-mandated architecture/size/epoch budget; prespecified seed/default-style settings, best epoch and operating thresholds chosen only on validation"}
    (ROOT/"results/task5_training_plan.json").write_text(json.dumps(plan,indent=2)+"\n")
    started=time.monotonic()
    model=YOLO(plan["pretrained"])
    try:
        model.train(**args)
    except Exception as exc:
        (ROOT/"results/task5_training_failure.json").write_text(json.dumps({"error":f"{type(exc).__name__}: {exc}",
                "elapsed_sec":time.monotonic()-started,"run":str(RUN)},indent=2)+"\n")
        raise
    result={"elapsed_sec":time.monotonic()-started,"best":str(RUN/"weights/best.pt"),
            "best_sha256":checksum(RUN/"weights/best.pt"),"curves":str(RUN/"results.png"),"run":str(RUN)}
    (ROOT/"results/task5_training_complete.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2),flush=True)


def metrics_dict(metrics,confidence=None):
    box=metrics.box
    indices=[int(v) for v in box.ap_class_index]
    per_class={}
    for row,class_id in enumerate(indices):
        values={"ap50":float(box.ap50[row]),"ap50_95":float(box.ap[row])}
        if confidence is not None:
            values["precision_at_validation_confidence"]=float(np.interp(confidence,box.px,box.p_curve[row]))
            values["recall_at_validation_confidence"]=float(np.interp(confidence,box.px,box.r_curve[row]))
        per_class[str(class_id)]={"name":metrics.names[class_id],**values}
    return {"map50":float(box.map50),"map50_95":float(box.map),"per_class":per_class,
            "reported_precision_recall_policy":"read confidence curves at frozen validation-selected operating point; do not use test-max-F1 summary"}


def select():
    YOLO=local_yolo()
    torch.set_num_threads(4)
    best=RUN/"weights/best.pt"
    model=YOLO(str(best))
    choices=[]
    for iou in (.5,.6,.7):
        metrics=model.val(data=str(DATA),split="val",imgsz=640,batch=8,device=0,workers=0,
                          conf=.001,iou=iou,plots=True,save_json=False,
                          project=str(ROOT/"runs/detector"),name=f"task5_val_nms_{iou:.1f}",exist_ok=False)
        curve=metrics.box.f1_curve.mean(0)
        index=int(np.argmax(curve))
        confidence=float(metrics.box.px[index])
        choices.append({"nms_iou":iou,"confidence":confidence,"validation_macro_box_f1":float(curve[index]),
                        "metrics":metrics_dict(metrics,confidence)})
    chosen=max(choices,key=lambda v:(v["validation_macro_box_f1"],v["metrics"]["map50_95"],v["confidence"]))
    OUTPUT.mkdir(parents=True,exist_ok=True)
    target=OUTPUT/"surgassist_yolo.pt"
    if target.exists():
        raise FileExistsError("preserving already-frozen detector weights")
    shutil.copy2(best,target)
    config={"model":"yolov8s","weights":str(target),"weights_sha256":checksum(target),
            "confidence":chosen["confidence"],"nms_iou":chosen["nms_iou"],"imgsz":640,
            "presence_k":3,"presence_n":5,"presence_m":3,"ema_alpha":.5,
            "selection_split":"m2cai16-tool-locations video-disjoint validation videos only",
            "selection_objective":"maximum macro box-F1 over confidence curve and NMS grid0.5/0.6/0.7",
            "inherited_settings":"3of5 causal votes and EMA0.5 required by Task5, not refit on07/09/13",
            "classes":["grasper","bipolar","hook","scissors","clipper","irrigator","specimen_bag"]}
    (ROOT/"configs/detector.yaml").write_text(yaml.safe_dump(config,sort_keys=False))
    selection={"chosen":chosen,"candidates":choices,"weights":str(target),"weights_sha256":config["weights_sha256"],
               "threshold_frozen_before_case_checks":True,"test_used_for_selection":False}
    with (RUN/"results.csv").open(newline="") as stream:
        import csv
        rows=list(csv.DictReader(stream))
    metric_key=next(key for key in rows[0] if "mAP50-95" in key)
    epoch_key=next(key for key in rows[0] if key.strip()=="epoch")
    best_row=max(rows,key=lambda row:float(row[metric_key]))
    selection.update(best_epoch_by_validation_map50_95=int(float(best_row[epoch_key])),
                     epochs_completed=len(rows),best_epoch_validation_map50_95=float(best_row[metric_key]))
    (ROOT/"results/task5_validation_choice.json").write_text(json.dumps(selection,indent=2)+"\n")
    print(json.dumps(selection,indent=2),flush=True)


def test():
    claim=ROOT/"results/task5_test_invocation.json"
    with claim.open("x") as stream:
        stream.write(json.dumps({"started_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
                                 "policy":"single held-out test invocation after frozen validation selection"},indent=2)+"\n")
    YOLO=local_yolo()
    torch.set_num_threads(4)
    config=yaml.safe_load((ROOT/"configs/detector.yaml").read_text())
    assert checksum(OUTPUT/"surgassist_yolo.pt")==config["weights_sha256"]
    model=YOLO(str(OUTPUT/"surgassist_yolo.pt"))
    metrics=model.val(data=str(DATA),split="test",imgsz=640,batch=8,device=0,workers=0,
                      conf=.001,iou=config["nms_iou"],plots=True,save_json=False,
                      project=str(ROOT/"runs/detector"),name="task5_test_once",exist_ok=False)
    result={**metrics_dict(metrics,config["confidence"]),"confidence":config["confidence"],"nms_iou":config["nms_iou"],
            "weights_sha256":config["weights_sha256"],"invocations":1,
            "test_videos":json.loads((ROOT/"results/task5_data_manifest.json").read_text())["videos"]["test"]}
    (ROOT/"results/task5_test_metrics.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=["train","select","test"])
    args=parser.parse_args()
    {"train":train,"select":select,"test":test}[args.stage]()
