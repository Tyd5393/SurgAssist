# SurgAssist YOLOv8s detector

COCO-pretrained YOLOv8s fine-tuned on7 video-disjoint surgical training patients.
VAL v05,v06; TEST v07 (M2CAI IDs). Seed42,640px,55epochs early stop,best40.
Ultralytics8.4.220. SHA256cc047ac8b18b8db2a3390e35b3789b42c84db3f45b83fba11ea6b18ac9f47a60.
VAL confidence0.3683683683683684, NMS IoU0.5.
Single held-out test: mAP500.5849, mAP50-950.2902.
Known weakness: low held-out clipper recall, Case13 positive-control miss, fused
presence lowers recall. Not clinically validated. Full provenance/metrics:
results/task5_report.md (repository-relative)
Source: https://ai.stanford.edu/~syyeung/tooldetection.html
Library: https://github.com/ultralytics/ultralytics (retain upstream licensing).
