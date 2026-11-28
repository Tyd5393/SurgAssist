"""Our trained YOLO detector, causal class presence and same-class box EMA."""
import hashlib
from pathlib import Path

import numpy as np
import yaml

from .det_runtime import CONFIG,WEIGHTS,local_yolo
from .modules import Module
from .smoothing import StableLabel

CLASSES=["grasper","bipolar","hook","scissors","clipper","irrigator","specimen_bag"]


def iou(a,b):
    left,top=max(a[0],b[0]),max(a[1],b[1])
    right,bottom=min(a[2],b[2]),min(a[3],b[3])
    area=max(0,right-left)*max(0,bottom-top)
    return area/max(1e-12,(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-area)


class DetectorState:
    def __init__(self,confidence,alpha=.5,k=3,n=5,m=3):
        if not 0<=confidence<=1 or not 0<alpha<=1:
            raise ValueError("invalid detector confidence/EMA")
        self.confidence,self.alpha=confidence,alpha
        self.presence={name:StableLabel(k,n,m) for name in CLASSES}
        self.previous={}

    def update(self,detections,frame_shape):
        height,width=frame_shape[:2]
        groups={name:[] for name in CLASSES}
        for item in detections:
            name=item["instrument"]
            if name not in groups:
                raise ValueError("unknown detector class")
            score=float(item["score"])
            coordinates=np.asarray(item["box_xyxy"],dtype=float)
            if not np.isfinite(score) or not 0<=score<=1 or coordinates.shape!=(4,) or not np.isfinite(coordinates).all():
                raise ValueError("invalid detector output")
            if score<self.confidence:
                continue
            coordinates[[0,2]]=np.clip(coordinates[[0,2]],0,width)
            coordinates[[1,3]]=np.clip(coordinates[[1,3]],0,height)
            if coordinates[2]<=coordinates[0] or coordinates[3]<=coordinates[1]:
                continue
            groups[name].append({"instrument":name,"score":score,"box_xyxy":coordinates.tolist(),"method":"surgassist_yolo"})
        boxes,presence=[],{}
        for name in CLASSES:
            current=sorted(groups[name],key=lambda value:-value["score"])
            present=self.presence[name].update(name if current else None) is not None
            presence[name]={"present":present,"score":max((v["score"] for v in current),default=0.0)}
            if not present or not current:
                self.previous.pop(name,None)
                continue
            previous=self.previous.get(name,[])
            # Greedy maximum-IoU association within a class, with no fitted gating threshold.
            # Current detections remain separate; no prediction or propagation through absence.
            available=set(range(len(previous)))
            smoothed=[]
            for item in current:
                coords=np.asarray(item["box_xyxy"],dtype=float)
                if available:
                    index=max(available,key=lambda index:iou(coords,previous[index]))
                    available.remove(index)
                    coords=self.alpha*coords+(1-self.alpha)*previous[index]
                smoothed.append(coords.copy())
                xyxy=np.rint(coords).astype(int)
                if xyxy[2]>xyxy[0] and xyxy[3]>xyxy[1]:
                    boxes.append({**item,"box_xyxy":xyxy.tolist()})
            self.previous[name]=smoothed
        return boxes,presence


class DetectorModule(Module):
    def __init__(self,rate_hz=5,device="cuda:0",config=CONFIG,weights=WEIGHTS):
        super().__init__("detector",rate_hz,window=1)
        self.settings=yaml.safe_load(Path(config).read_text())
        self.device=device
        with Path(weights).open("rb") as stream:
            self.checkpoint_sha256=hashlib.file_digest(stream,"sha256").hexdigest()
        if self.checkpoint_sha256!=self.settings["weights_sha256"]:
            raise ValueError("detector checkpoint differs from frozen validation choice")
        self.model=local_yolo()(str(weights))
        normalized=[str(self.model.names[i]).lower().replace("specimenbag","specimen_bag") for i in range(7)]
        if normalized!=CLASSES:
            raise ValueError("detector class order is not the frozen seven-class order")
        self.state=DetectorState(self.settings["confidence"],self.settings["ema_alpha"],
                                 self.settings["presence_k"],self.settings["presence_n"],self.settings["presence_m"])

    def predict(self,frames):
        if len(frames)!=1 or frames[0].dtype!=np.uint8 or frames[0].ndim!=3 or frames[0].shape[2]!=3:
            raise ValueError("detector requires one uint8 RGB image")
        image=frames[0]
        # Engine API is RGB; Ultralytics' ndarray source API expects BGR.
        result=self.model.predict(source=image[:,:,::-1].copy(),imgsz=self.settings["imgsz"],
                                  conf=self.settings["confidence"],iou=self.settings["nms_iou"],device=str(self.device),
                                  verbose=False,save=False,stream=False)[0]
        raw=[]
        if result.boxes is not None:
            for coords,score,class_id in zip(result.boxes.xyxy.cpu().tolist(),result.boxes.conf.cpu().tolist(),result.boxes.cls.cpu().tolist()):
                raw.append({"instrument":CLASSES[int(class_id)],"score":float(score),"box_xyxy":coords,"method":"surgassist_yolo"})
        boxes,presence=self.state.update(raw,image.shape)
        return {"boxes":boxes,"boxes_raw":raw,"instrument_presence_stable":presence,
                "model":"surgassist_yolov8s_m2cai16","checkpoint_sha256":self.checkpoint_sha256,
                "confidence_threshold":self.settings["confidence"],"nms_iou":self.settings["nms_iou"]}
