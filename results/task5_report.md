# Task 5 report — trained instrument detector and fused-presence review

Completed A–F. A custom seven-class YOLOv8s detector is trained and integrated, both real-speed demonstrations and full overlays are complete, and the builder package is verified. The v3 trigger addresses the measured Case 09 delay. Detection accuracy is mixed: fusion removes one observed switch-window false-positive second but reduces clipper recall; the Case 13 positive control is misclassified. No threshold was changed after these checks.

Tests: **76 passed, 1 warning in 4.43 s**. Final artifact verification: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_verification.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_verification.json>). This is a research prototype, not a clinical safety validation.

## A. Endoscapes download started first and completed in the background

Official source: [Endoscapes archive](https://s3.unistra.fr/camma_public/datasets/endoscapes/endoscapes.zip). Started before detector data/setup work, in a separate long-running process. It completed normally while the other work proceeded: **6,285,499,749/6,285,499,749 bytes (100%)**, in 81.65 minutes. Mean session transfer rate: 1.291 MB/s. All **160,001 ZIP members passed CRC** and total size was verified. The archive was **not extracted**.

Archive: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/endoscapes/endoscapes.zip](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/endoscapes/endoscapes.zip>). SHA256: `0574b11a82779a1a0a783e2083627b1140de096e8b7172903e35afb583d75862`. No separately published SHA256 was found in the official download instructions; this is our computed digest, not an external expected value. The multipart ETag was recorded for source identity and was not treated as a whole-file checksum.

Progress log (every 5 minutes while active): [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/endoscapes_download_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/endoscapes_download_log.txt>). Status (every 10 seconds while active): [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/endoscapes/endoscapes.zip.status.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/endoscapes/endoscapes.zip.status.json>). Durable range parts: `C:/Users/22091/Desktop/surgassist_v6/surgassist/data/endoscapes/endoscapes.zip.parts`. Parts were retained, consistent with the no-deletion instruction. No background worker remains necessary after verified completion.

Check or resume from the repository root:

```powershell
Get-Content data/endoscapes/endoscapes.zip.status.json
Get-Content results/endoscapes_download_log.txt -Tail 2
.venv/Scripts/python.exe -u scripts/resumable_archive.py https://s3.unistra.fr/camma_public/datasets/endoscapes/endoscapes.zip data/endoscapes/endoscapes.zip --workers 6 --block-mb 4 --log results/endoscapes_download_log.txt --log-interval 300
```

The same command resumes preserved ranges if interrupted, rejects a duplicate active downloader, and returns the existing completed status now. Source URL/size/ETag/block size are checked before reusing parts. Repeated TLS disconnects were retried; the completed download recorded363 transient errors. Cholec80 supervisors were not restarted, stopped or reconfigured. Case 03 remains user-paused.

## B. Detector data, source discrepancy and video-disjoint split

Dataset: [Stanford, Jin et al. 2018](https://ai.stanford.edu/~syyeung/resources/m2cai16-tool-locations.zip), [authors' project page](https://ai.stanford.edu/~syyeung/tooldetection.html). Archive size **145,290,123 bytes**, SHA256 `8e2354f7946752c4259e4d2fc37699b3a15d5c88cab339fcec0a7dad9777f648`; ZIP CRC passed. Format: PASCAL VOC2007 XML with image dimensions, class names and bounding coordinates.

The currently served official ZIP contains **2,811 original annotated frames and 3,929 boxes**, whereas the project page/README describes2,532 frames/3,141 annotations. We used the actual archive and did not invent exclusions to match the published totals. It also contains **2,248 flipped JPEGs without matching XML**; these were excluded from training, retained in the original archive. The original frame-wise ImageSets were preserved as evidence but replaced by a video split.

VOC coordinates were converted from one-based inclusive to zero-based half-open, then clipped to image bounds. **23 source boundary defects** were corrected by this global deterministic preprocessing; no object was dropped. The first strict bounds check failed on v01_007125.xml (ymax335 versus height334); the retry preserved byte-identical originals. All corrections and record paths: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_data_manifest.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_data_manifest.json>) and [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/m2cai16_tool_locations/yolo/records.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/m2cai16_tool_locations/yolo/records.json>).

Split was frozen before training: seed42,7/2/1 videos, first seeded permutation having all seven annotation classes in every split (attempt4). This annotation-only coverage constraint used no model outcomes. Every frame of a video stays in a single split.

| Split | M2CAI video IDs | Images | Grasper | Bipolar | Hook | Scissors | Clipper | Irrigator | SpecimenBag |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| train | v01, v02, v03, v04, v08, v09, v10 | 2016 | 941 | 265 | 226 | 329 | 344 | 329 | 313 |
| val | v05, v06 | 619 | 431 | 143 | 69 | 37 | 34 | 122 | 133 |
| test | v07 | 176 | 50 | 42 | 13 | 22 | 22 | 34 | 30 |

Frozen split/YAML: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/m2cai16_tool_locations/yolo/split.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/m2cai16_tool_locations/yolo/split.json>), [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/m2cai16_tool_locations/yolo/dataset.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/m2cai16_tool_locations/yolo/dataset.yaml>).

Overlap: the authors' dataset uses M2CAI tool videos1–10; the [official CAMMA overlap table](https://github.com/CAMMA-public/camma_dataset_overlaps) maps these to Cholec80 **67–76**, so there is no documented overlap with Cholec80 **07,09,13**. M2CAI test v07 in our split is Cholec80 video73, not demo Case 07. Case 13 remains training-seen for RDV; its check is diagnostic. Other M2CAI patients overlap Cholec80/RDV datasets, so we do not claim universal dataset independence. Machine-readable mapping: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_overlap.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_overlap.json>).

## C. Trained component, validation choice and one held-out test

Installed **ultralytics8.4.220** in the repo venv and retained Torch 2.11.0+cu128 / torchvision 0.26.0+cu128. The existing CUDA runtime was reused. Added detector dependencies include polars2.2.0 and ultralytics-thop2.2.5. Environment versions: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_installed_versions.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_installed_versions.json>). Seeded actual GPU forward/backward witness: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_gpu_witness.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_gpu_witness.json>).

This is COCO transfer learning of YOLOv8s with our seven surgical classes, not training from scratch or a new architecture. Official pretrained source: [Ultralytics YOLOv8s](https://huggingface.co/Ultralytics/YOLOv8/resolve/main/yolov8s.pt),22,573,363 bytes, SHA256 `268e5bb54c640c96c3510224833bc2eeacab4135c6deb41502156e39986b562d`.

Training: RTX4060 Laptop, image size640, batch8, fixed seed42, deterministic mode, AdamW lr0=0.001,60-epoch budget, patience15. FP32 was selected in advance to avoid the library AMP probe downloading an unrelated model. No memory fallback or YOLOv8n was needed. Early stopping ended at **55 epochs**, after **39.56 minutes**. Best checkpoint corresponds to the highest validation mAP 50–95, at **epoch40** in results.csv (0.45482). No test result selected the epoch.

Validation-only operating selection: NMS IoU candidates0.5/0.6/0.7; for each, maximize seven-class macro box-F1 over the confidence curve. Chosen **confidence0.368368368, NMS IoU0.5**, validation macro box-F10.8221, mAP 500.8546, mAP 50–950.4500. The required3-of-5 presence and EMA0.5 settings were inherited from the task, not fitted on the demo cases. Training hyperparameters were prespecified; only validation selected checkpoint and operating point. All candidates: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_validation_choice.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_validation_choice.json>).

Frozen weights: **[C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/surgassist_yolo.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/surgassist_yolo.pt>)**; **22,501,098 bytes**, SHA256 `cc047ac8b18b8db2a3390e35b3789b42c84db3f45b83fba11ea6b18ac9f47a60`. Config: [C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/detector.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/detector.yaml>). Curves: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/results.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/results.png>); full epoch history: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/results.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/results.csv>).

Held-out M2CAI v07: **one test invocation**,176 images/213 boxes. **mAP 50=0.5849; mAP 50–95=0.2902**. AP is integrated using confidence0.001; operating precision/recall below are read from the confidence curves at the frozen validation confidence. We deliberately do not use the test-max-F1 precision/recall printed by the library. [Ultralytics validation documentation](https://docs.ultralytics.com/modes/val/).

| Class | AP50 | AP50–95 | Precision at VAL confidence | Recall at VAL confidence |
|---|---:|---:|---:|---:|
| Grasper | 0.7812 | 0.4331 | 0.5555 | 0.8249 |
| Bipolar | 0.3824 | 0.1509 | 1.0000 | 0.2780 |
| Hook | 0.7514 | 0.3585 | 0.7117 | 0.6923 |
| Scissors | 0.4984 | 0.2062 | 0.6372 | 0.3636 |
| Clipper | 0.6341 | 0.3189 | 0.6693 | 0.2273 |
| Irrigator | 0.3576 | 0.1636 | 0.4918 | 0.3419 |
| SpecimenBag | 0.6893 | 0.4005 | 0.7307 | 0.5333 |

Full test record: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_metrics.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_metrics.json>); single-use invocation marker: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_invocation.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_invocation.json>). The gap from validation and low test clipper recall limit confidence in held-out-patient generalization. One test patient is a small evaluation; no thresholds were adjusted after seeing it.

## D. Fixed diagnostic checks: specificity improves at a recall cost

### Five original Case 13 frames

Each detector input is the exact original clip frame round(t×25), corresponding to source time330+t. Detector outputs below are raw boxes above the already frozen confidence, not stabilization over five nonconsecutive moments. RDV was also run on those exact frames; earlier Task3 past-row values remain in JSON as separate context.

| Clip second | Cholec80 GT present tools | Detector classes/confidences | RDV top triplet/score | RDV clipper instrument score | Highest clipper triplet/rank |
|---:|---|---|---|---:|---|
| 52 | Grasper | none above threshold | grasper/grasp/gallbladder 0.9855 | 0.9885 | 0.9137 / rank2 |
| 58 | Grasper | none above threshold | grasper/grasp/gallbladder 0.9939 | 0.9920 | 0.9285 / rank2 |
| 62 | Clipper | bipolar 0.8035 | clipper/clip/cystic_duct 0.9685 | 0.9970 | 0.9685 / rank1 |
| 76 | Grasper | none above threshold | grasper/grasp/gallbladder 0.9968 | 0.9873 | 0.9737 / rank2 |
| 78 | Grasper | none above threshold | grasper/grasp/gallbladder 0.9965 | 0.9768 | 0.8442 / rank2 |

The four student-flagged negative frames52/58/76/78 do reproduce high RDV **clipper instrument/secondary-triplet scores**, while RDV top1 is grasper. The detector reports no clipper in those four frames, but also misses the annotated grasper. Crucially, the positive control62 s is a real clipper that the detector calls bipolar0.8035. Thus the raw clipper gate rejects the four negative examples but also rejects this true positive. This is not a demonstration that the whole switching problem is solved, nor a temporally stabilized Case 13 fusion experiment. No retraining or threshold adjustment followed these observations.

Five annotated JPEGs: `C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13`. Full comparisons and exact-frame scores: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13.json>).

### Presence comparison on Case 09/07

Detector replay used the exact Task4 analysis timestamps and original source-frame indices, with single-frame inference and causal3-of-5 stabilization. At each official 1 Hz GT label, both methods use only the latest row at/before it. Fusion is Task4 RDV stable clipper AND replayed detector stable clipper; this controls timing differences. It is distinct from the fresh live runs below. Zero denominators are0. Each cell is **precision / recall / F1**. Fusion is defined only for clipper; it is not a seven-class detector.

| Case | Tool | RDV stable | Detector stable | Fused clipper |
|---|---|---|---|---|
| 09 | grasper | 0.908/0.979/0.942 | 0.963/0.536/0.689 | — |
| 09 | bipolar | 0.000/0.000/0.000 | 0.000/0.000/0.000 | — |
| 09 | hook | 0.986/0.920/0.952 | 0.903/0.867/0.884 | — |
| 09 | scissors | 1.000/0.370/0.541 | 0.900/0.667/0.766 | — |
| 09 | clipper | 1.000/0.944/0.971 | 0.970/0.903/0.935 | 1.000/0.875/0.933 |
| 09 | irrigator | 0.000/0.000/0.000 | 0.000/0.000/0.000 | — |
| 09 | specimen_bag | — | 0.000/0.000/0.000 | — |
| 07 | grasper | 0.516/0.881/0.651 | 0.824/0.642/0.722 | — |
| 07 | bipolar | 0.964/0.964/0.964 | 1.000/0.750/0.857 | — |
| 07 | hook | 0.765/0.963/0.852 | 1.000/0.963/0.981 | — |
| 07 | scissors | 0.882/0.682/0.769 | 0.960/0.545/0.696 | — |
| 07 | clipper | 0.988/0.792/0.879 | 1.000/0.733/0.846 | 1.000/0.703/0.826 |
| 07 | irrigator | 0.000/0.000/0.000 | 0.000/0.000/0.000 | — |
| 07 | specimen_bag | — | 0.000/0.000/0.000 | — |

Common-six macro-F1 (including unsupported-in-segment classes as 0): Case 09: RDV0.5677, detector0.5458; Case 07: RDV0.6860, detector0.6835. Detector presence is not better overall on these two clips.

| Case | Method | All clipper FP seconds | FP seconds within ±3 s of a GT instrument switch |
|---|---|---:|---:|
| 09 | rdv | 0 | 0 |
| 09 | detector | 2 | 0 |
| 09 | fused | 0 | 0 |
| 07 | rdv | 1 | 1 |
| 07 | detector | 0 | 0 |
| 07 | fused | 0 | 0 |

A switch means any change in the seven-tool GT set between consecutive1 Hz annotations. Windows are inclusive±3 s, merged as a union; segment-start is not counted as a switch. Counts are false-positive annotation seconds, not box counts. Case 07's single RDV switch-window false positive at 216 s is removed by fusion. Case 09 has no RDV clipper false positives to remove; the detector adds two outside the switch windows, and fusion rejects them. Fusion lowers clipper recall (Case 09:0.944→0.875; Case 07:0.792→0.703), so the specificity benefit has a real sensitivity cost.

Full counts/switch seconds/replay provenance: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_presence_comparison.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_presence_comparison.json>).

## E. Live integration, trigger timing, preview and latency

`engine/modules_det.py` runs the frozen model on each analyzed RGB frame (converted to BGR for the Ultralytics ndarray API). `specialist.boxes` now holds SurgAssist detector boxes, while `boxes_attention` preserves RDV CAMs. Same-class detections remain separate, associated to prior boxes by greedy maximum IoU without a fitted gating cutoff, and smoothed with past-only EMA0.5. Missing current detections do not propagate boxes. Presence, raw boxes, model hash and frozen operating settings are additive JSON fields.

v1/v2 remain available. With detector enabled, v3 uses fused stable clipper **presence**, irrespective of the top triplet; same60 s simultaneous CVS evidence, wording and 30 s cooldown. This design revision was explicitly decided **after observing Task4's Case 09 delay**, so it is an informed engineering change, not a pristine prospective rule evaluation. Thresholds were not tuned on these clips. Independent blue maximum markers show each criterion's best value in the past60 s; they do not establish joint CVS, which still requires all three above threshold in one scoring step.

| Case | First GT clipper second | Task4 v2 trigger | v2 replay on fresh run | Live v3 trigger | v3 minus first GT |
|---|---:|---:|---:|---:|---:|
| 09 | 68.00 | 131.36 | 131.36 | 67.96 | -0.04 |
| 07 | 66.00 | 67.16 | 67.16 | 66.56 | +0.56 |

Case 09 v3 is63.40 s earlier than v2. The0.04 s lead over the 1 Hz GT time is within annotation/sample granularity; it is not proof of anticipation. NOW/goal can still describe a grasper while coexisting clipper presence triggers a review. Every actual v3 flag was reproduced by past-only replay, and fusion booleans were independently checked against both presence streams.

Actual preview: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v2.jpg>), at clip67.96 s, with detector clipper/grasper boxes, a table goal, CVS bars and blue maxima markers. I opened and visually inspected it: labels, caption, bars and review banner are readable without overlap. Provenance: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v2_source.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v2_source.json>).

Both complete real-speed GPU runs used RDV+detector+CVS+parse+rules. Full1920×1080 H264 overlays preserve25 fps and select only prediction rows at/before the source frame, holding the last row between analyses. Runs were sequential; offline exports followed measured live runs.

| Run | Steps | Actual Hz | E2E median ms | E2E P95 ms | Source-buffer drops |
|---|---:|---:|---:|---:|---:|
| demo_case09_v2 | 1341 | 4.927 | 88.741 | 174.474 | 5459 |
| demo_case07_v2 | 1750 | 4.858 | 88.976 | 180.263 | 7250 |

| Run | Component | Calls | Median ms | P95 ms |
|---|---|---:|---:|---:|
| demo_case09_v2 | specialist | 1341 | 22.746 | 31.989 |
| demo_case09_v2 | rdv_network_preprocess | 1341 | 20.065 | 28.665 |
| demo_case09_v2 | boxes | 1341 | 1.909 | 4.145 |
| demo_case09_v2 | detector | 1341 | 7.486 | 12.746 |
| demo_case09_v2 | parse_rules | 1341 | 0.071 | 0.110 |
| demo_case09_v2 | overlay_jpeg | 1341 | 19.314 | 26.450 |
| demo_case09_v2 | cvs | 268 | 77.232 | 150.158 |
| demo_case07_v2 | specialist | 1750 | 22.316 | 30.491 |
| demo_case07_v2 | rdv_network_preprocess | 1750 | 20.209 | 28.102 |
| demo_case07_v2 | boxes | 1750 | 1.811 | 3.725 |
| demo_case07_v2 | detector | 1750 | 7.355 | 12.016 |
| demo_case07_v2 | parse_rules | 1750 | 0.072 | 0.108 |
| demo_case07_v2 | overlay_jpeg | 1750 | 19.181 | 25.648 |
| demo_case07_v2 | cvs | 356 | 79.492 | 213.369 |

`specialist` includes RDV network/preprocessing and attention boxes; subcomponents overlap that total. Detector time includes YOLO preprocessing/inference/postprocessing and causal box/presence state. End-to-end includes input-frame age and overlay/JPEG writing, sampled before JSON append. Drops include deliberately skipped25 fps source frames while analyzing about 5 Hz, not just missed analysis deadlines. Warm-up is included. UI top-bar latency is sampled before drawing; final JSON is authoritative. CVS thresholds remain provisional/unvalidated; completed Endoscapes was not extracted or used for calibration.

Latency: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task5_all_modules.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task5_all_modules.json>). Trigger audit: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_trigger_comparison.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_trigger_comparison.json>).

## F. Delivery, failures and all artifact paths

Desktop delivery: **[C:/Users/22091/Desktop/for_builder_v3.zip](<C:/Users/22091/Desktop/for_builder_v3.zip>)**, **204,267,566 bytes**,26 files. SHA256 `fa0bae3eaf0b3535f1a8ed71786da64d52b27df50dfce24d3e9f420f0d527445`; ZIP CRC and every staged manifest hash passed. Overlay included: **False**. The full payload with overlay would be478,718,279 bytes, so overlay.mp4 was omitted under the task's400 MB exception; README says so. Both full overlays remain in their run directories.

The package contains demo_case09_v2 JSONL/summary/latest images/pause evidence, browser-compatible video.mp4, updated interfaces/configs, README, manifest and a small portable pause API. Existing H264 source video was copied from the verified v2 staging instead of encoding again. The package's source path was relocated; its original absolute path is retained. Portable pause operation was checked on a separate copy without importing Torch, Ultralytics or the old metrics stack, so verification does not alter delivered files.

### Important locations

- Trained weights: [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/surgassist_yolo.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/surgassist_yolo.pt>).
- Detector config: [C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/detector.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/detector.yaml>).
- Training curves: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/results.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/results.png>).
- Case 09 complete overlay: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/overlay.mp4>).
- Case 07 complete overlay: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/overlay.mp4>).
- Case 09 run summary: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/summary.json>).
- Case 07 run summary: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/summary.json>).
- Preview: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v2.jpg>).
- Endoscapes complete archive: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/endoscapes/endoscapes.zip](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/endoscapes/endoscapes.zip>).
- Detector source archive: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/m2cai16_tool_locations/m2cai16-tool-locations.zip](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/m2cai16_tool_locations/m2cai16-tool-locations.zip>).
- Builder staging: `C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder`.
- Previous builder v2: [C:/Users/22091/Desktop/for_builder_v2.zip](<C:/Users/22091/Desktop/for_builder_v2.zip>) (preserved).
- Previous medical-student package: [C:/Users/22091/Desktop/for_medstudent.zip](<C:/Users/22091/Desktop/for_medstudent.zip>) (preserved).
- Complete Cholec80 Case 09: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4>).
- Complete Cholec80 Case 07: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4>).
- Case 03 stays user-paused: `C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case03/videos/tmp4shxqqs9`; planned video03.mp4 remains incomplete/absent. Original worker identities remain suspended.

### Every failure or shortcut

1. Hidden PowerShell Start-Process was rejected by automatic policy review with reason 'blocked by policy'. A normal approved long-running exec process was used instead. It completed the archive independently; no bypass or Cholec80 process change was needed.
2. Endoscapes and model downloads encountered TLS UNEXPECTED_EOF_WHILE_READING. Durable parts were preserved and retried. The first pretrained-model download exhausted retries on one range; a cached retry succeeded. All original logs remain.
3. Official detector archive counts differ from published counts. We report actual2811 frames/3929boxes and excluded unannotated flips. The initial converter stopped on out-of-bounds source annotations;23 boundary corrections were logged with originals preserved and no dropped objects.
4. Initial GPU witness used pretrained parameters with requires_grad disabled, so it found no differentiable output. Explicitly enabling training gradients fixed the witness; actual training ran normally. No CUDA reinstall or fallback architecture was needed.
5. FP32 rather than AMP was a prespecified local-runtime choice to avoid downloading an unrelated AMP-probe model. Training ended by early stopping at 55/60epochs; best validation epoch40 was used. No additional tuning search after the test or demo checks.
6. Only one held-out patient (176 frames) was tested; test mAP and clipper recall are substantially below validation. Confidence/NMS were chosen on validation only. Reported test operating recall uses the frozen validation confidence, not the library's test-max-F1 operating point.
7. The four Case 13 false-clipper examples are instrument/secondary-triplet false positives, while the dominant triplet is grasper. Detector suppression there accompanies missed graspers;62 s true clipper is called bipolar. These checks do not establish a complete fix. An extra exact-frame RDV pass corrected the initial comparison's use of the just-earlier Task3 row; the initial JSON is preserved separately.
8. Fused AND improves observed specificity but lowers clipper recall/F1 on both demo segments. We retained the requested rule and did not change thresholds to hide that tradeoff. The move from top-triplet to presence was informed by Task4's failure, explicitly disclosed.
9.3-of-5 presence and EMA0.5 are task-inherited settings, not newly validated operating choices. Same-class tracking is causal greedy association, not a trained identity tracker. Blue CVS maxima are descriptive; no independent-maxima safety confirmation.
10. Existing CVS0.5 thresholds remain unvalidated. Full Endoscapes is ready, but Task5 explicitly leaves it unextracted; published CVS numbers were not recast as our measurements.
11. Full overlay was omitted from the ZIP to keep it below 400 MB, as permitted. Local full exports are provided. Prior packages, runs and original videos were preserved. Desktop v3 ZIP is the explicitly requested exception to the general outside-repo rule.
12. The first pytest calls used their default temporary workspace; later checks use repo-local basetemp. Model/data/config/cache outputs are repo-local, with the requested Desktop ZIP outside. The installed anyio deprecation warning and upstream Swin meshgrid warning remain in logs; no native access violation or job failure occurred in the completed live pipeline.
13. Environment checks were performed directly rather than delegated because the user asked to work through the parts myself; seeded GPU forward/backward plus actual training epochs are recorded. No claim of an independent agent-follows-doc audit is made.

14. Final plan/notes edit attempts initially failed context matching; apply_patch made no changes on those rejected attempts. The update was corrected with exact complete-line context. No experiment artifacts were affected.

### Reproduction (new output IDs only)

```powershell
.venv/Scripts/python.exe -m pytest -q --basetemp .tmp/NEW_TEST_TMP
.venv/Scripts/python.exe -m engine.run_live --source file --path data/demo_clips/case09_clipping.mp4 --modules rdv,det,cvs --rate 5 --run-id NEW_RUN --source-video cholec80_video09 --source-offset-sec 1008 --show
.venv/Scripts/python.exe -m engine.overlay --run NEW_RUN --out runs/NEW_RUN/overlay.mp4
```

Do not rerun the single-use held-out test stage or overwrite completed run IDs. Training, data, validation choice, test, paired diagnostic and live-run execution records are retained.

### Complete path index

The CSV/JSON index includes every individual dataset image/XML/YOLO label, retained range part, training checkpoint/curve, diagnostic, run output, source/config/test change and delivery file. Temporary test fixtures and Python/venv caches are excluded. Important paths are above; non-dataset artifacts are linked below.

- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_artifact_paths.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_artifact_paths.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_artifact_paths.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_artifact_paths.json>)

- [C:/Users/22091/Desktop/for_builder_v3.zip](<C:/Users/22091/Desktop/for_builder_v3.zip>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.aris/compute/local.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.aris/compute/local.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.aris/compute/task5_env_spec.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.aris/compute/task5_env_spec.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/detector.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/detector.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/task5_torch_constraints.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/task5_torch_constraints.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/docs/interfaces.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/docs/interfaces.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/det_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/det_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_det.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_det.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/overlay.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/overlay.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/rules.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/rules.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/run_live.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/run_live.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/MODEL_CARD.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/MODEL_CARD.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/pretrained/yolov8s.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/pretrained/yolov8s.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/pretrained/yolov8s.pt.source.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/pretrained/yolov8s.pt.source.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/surgassist_yolo.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/detector/surgassist_yolo.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/notes.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/notes.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/endoscapes_download_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/endoscapes_download_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task5_all_modules.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task5_all_modules.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v2_source.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v2_source.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_actual_tests_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_actual_tests_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_actual_tests_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_actual_tests_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_after_training_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_after_training_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_analyze_live_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_analyze_live_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_artifact_paths.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_artifact_paths.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_artifact_paths.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_artifact_paths.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_builder_package.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_builder_package.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_case07_detector_replay.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_case07_detector_replay.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_case09_detector_replay.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_case09_detector_replay.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_compare_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_compare_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_compare_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_compare_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_data_manifest.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_data_manifest.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_gpu_witness.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_gpu_witness.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_gpu_witness_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_gpu_witness_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_gpu_witness_retry_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_gpu_witness_retry_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_installed_versions.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_installed_versions.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_live_case07_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_live_case07_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_live_case07_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_live_case07_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_live_case09_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_live_case09_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_live_case09_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_live_case09_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_m2cai_download_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_m2cai_download_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_overlap.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_overlap.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_package_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_package_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/configs/boxes.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/configs/boxes.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/configs/detector.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/configs/detector.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/configs/parse.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/configs/parse.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/docs/interfaces.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/docs/interfaces.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/engine/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/engine/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/engine/parse.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/engine/parse.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/engine/pause_server.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/engine/pause_server.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/engine/rdv_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/engine/rdv_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/MANIFEST.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/MANIFEST.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/README.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/README.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/pause_67.96.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/pause_67.96.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/pause_67.96_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/pause_67.96_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/pause_67.96_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/pause_67.96_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/pause_67.96_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/pause_67.96_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/runs/demo_case09_v2/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/teaching/goal_table_checked.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/teaching/goal_table_checked.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/teaching/rdv_triplet_labels_100.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/teaching/rdv_triplet_labels_100.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/video.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/builder/video.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/configs/boxes.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/configs/boxes.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/configs/detector.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/configs/detector.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/configs/parse.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/configs/parse.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/engine/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/engine/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/engine/parse.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/engine/parse.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/engine/pause_server.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/engine/pause_server.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/engine/rdv_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/engine/rdv_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/pause_80.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/pause_80.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/pause_80_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/pause_80_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/pause_80_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/pause_80_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/pause_80_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/pause_80_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/runs/demo_case09_v2/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/teaching/goal_table_checked.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/teaching/goal_table_checked.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/teaching/rdv_triplet_labels_100.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_packages/portable_check/teaching/rdv_triplet_labels_100.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_prepare_data_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_prepare_data_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_prepare_data_retry_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_prepare_data_retry_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_presence_comparison.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_presence_comparison.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_pretrained_download.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_pretrained_download.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_pretrained_download_retry.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_pretrained_download_retry.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_pytest_initial.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_pytest_initial.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_pytest_iteration2.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_pytest_iteration2.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_pytest_iteration3.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_pytest_iteration3.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_render_case07_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_render_case07_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_render_case09_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_render_case09_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_report.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_report.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_report_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_report_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_select_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_select_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_select_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_select_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_setup_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_setup_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_smoke_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_smoke_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_smoke_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_smoke_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13/clip13_52s_detector.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13/clip13_52s_detector.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13/clip13_58s_detector.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13/clip13_58s_detector.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13/clip13_62s_detector.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13/clip13_62s_detector.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13/clip13_76s_detector.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13/clip13_76s_detector.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13/clip13_78s_detector.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13/clip13_78s_detector.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13_before_exact_rdv.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_switch13_before_exact_rdv.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_invocation.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_invocation.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_metrics.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_test_metrics.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_training_complete.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_training_complete.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_training_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_training_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_training_plan.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_training_plan.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_trigger_comparison.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_trigger_comparison.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_validation_choice.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_validation_choice.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_verification.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_verification.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_verify_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task5_verify_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/overlay.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/pause_66.56.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/pause_66.56.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/pause_66.56_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/pause_66.56_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/pause_66.56_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/pause_66.56_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/pause_66.56_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/pause_66.56_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v2/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/overlay.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/pause_67.96.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/pause_67.96.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/pause_67.96_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/pause_67.96_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/pause_67.96_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/pause_67.96_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/pause_67.96_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/pause_67.96_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v2/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/BoxF1_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/BoxF1_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/BoxP_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/BoxP_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/BoxPR_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/BoxPR_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/BoxR_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/BoxR_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/confusion_matrix.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/confusion_matrix.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/confusion_matrix_normalized.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/confusion_matrix_normalized.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch0_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch0_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch0_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch0_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch1_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch1_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch1_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch1_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch2_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch2_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch2_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_test_once/val_batch2_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/BoxF1_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/BoxF1_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/BoxP_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/BoxP_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/BoxPR_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/BoxPR_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/BoxR_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/BoxR_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/confusion_matrix.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/confusion_matrix.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/confusion_matrix_normalized.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/confusion_matrix_normalized.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch0_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch0_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch0_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch0_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch1_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch1_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch1_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch1_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch2_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch2_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch2_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.5/val_batch2_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/BoxF1_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/BoxF1_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/BoxP_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/BoxP_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/BoxPR_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/BoxPR_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/BoxR_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/BoxR_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/confusion_matrix.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/confusion_matrix.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/confusion_matrix_normalized.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/confusion_matrix_normalized.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch0_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch0_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch0_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch0_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch1_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch1_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch1_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch1_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch2_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch2_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch2_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.6/val_batch2_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/BoxF1_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/BoxF1_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/BoxP_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/BoxP_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/BoxPR_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/BoxPR_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/BoxR_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/BoxR_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/confusion_matrix.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/confusion_matrix.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/confusion_matrix_normalized.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/confusion_matrix_normalized.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch0_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch0_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch0_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch0_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch1_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch1_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch1_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch1_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch2_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch2_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch2_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_val_nms_0.7/val_batch2_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/args.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/args.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/BoxF1_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/BoxF1_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/BoxP_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/BoxP_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/BoxPR_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/BoxPR_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/BoxR_curve.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/BoxR_curve.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/confusion_matrix.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/confusion_matrix.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/confusion_matrix_normalized.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/confusion_matrix_normalized.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/results.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/results.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/results.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/results.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch0.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch0.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch12600.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch12600.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch12601.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch12601.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch12602.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch12602.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/train_batch2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch0_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch0_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch0_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch0_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch1_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch1_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch1_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch1_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch2_labels.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch2_labels.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch2_pred.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/val_batch2_pred.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/best.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/best.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch0.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch0.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch10.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch10.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch20.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch20.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch30.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch30.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch40.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch40.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch50.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/epoch50.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/last.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/detector/task5_yolov8s_v1/weights/last.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task5_smoke/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task5_smoke/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task5_smoke/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task5_smoke/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task5_smoke/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task5_smoke/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task5_smoke/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task5_smoke/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task5_smoke/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task5_smoke/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/resumable_archive.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/resumable_archive.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_after_training.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_after_training.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_analyze_live.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_analyze_live.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_compare.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_compare.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_gpu_witness.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_gpu_witness.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_package.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_package.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_prepare_data.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_prepare_data.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_setup.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_setup.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_train.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_train.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_verify.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_verify.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_write_report.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task5_write_report.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/task_plan.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/task_plan.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_detector.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_detector.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_rdv_live.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_rdv_live.py>)
