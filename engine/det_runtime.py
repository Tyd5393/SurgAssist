"""Local detector paths and cache configuration; no model/data uploads."""
import os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
WEIGHTS=ROOT/"models/detector/surgassist_yolo.pt"
CONFIG=ROOT/"configs/detector.yaml"


def configure_environment():
    for key,relative in {"YOLO_CONFIG_DIR":".cache/ultralytics","MPLCONFIGDIR":".cache/matplotlib",
                         "TEMP":".tmp","TMP":".tmp"}.items():
        path=ROOT/relative
        path.mkdir(parents=True,exist_ok=True)
        os.environ[key]=str(path)
    os.environ["YOLO_OFFLINE"]="true"
    os.environ["YOLO_AUTOINSTALL"]="false"
    os.environ["WANDB_MODE"]="disabled"
    os.environ["COMET_MODE"]="DISABLED"


def local_yolo():
    configure_environment()
    from ultralytics import YOLO,settings
    updates={"datasets_dir":str(ROOT/"data"),"weights_dir":str(ROOT/"models/detector/pretrained"),
             "runs_dir":str(ROOT/"runs"),"sync":False,"wandb":False,"clearml":False,"comet":False,
             "dvc":False,"hub":False,"mlflow":False,"neptune":False,"raytune":False,"tensorboard":False}
    settings.update({k:v for k,v in updates.items() if k in settings})
    return YOLO
