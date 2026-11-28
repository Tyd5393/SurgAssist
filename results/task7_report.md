# Task 7 report — Endoscapes CVS validation and updated live review

Completed A–F before reading or starting Task6. The released SwinCVS checkpoint was evaluated with two preprocessing variants on VAL; preprocessing and per-criterion operating cutoffs were frozen before one held-out TEST pass. Updated replay, real-speed GPU demos, full overlays and the builder delivery are complete.

**CVS outputs are a teaching/review aid, not a clinical safety decision.** VAL-fitted cutoffs do not establish clinical validity or probability calibration.

Tests: **79 passed, 1 warning in 5.51s**. Final verification: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_verification.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_verification.json>).

## A. Extracted data, official splits and label rule

Retained archive: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/endoscapes/endoscapes.zip](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/endoscapes/endoscapes.zip>); 6,285,499,749 bytes, SHA256 `0574b11a82779a1a0a783e2083627b1140de096e8b7172903e35afb583d75862` (Task5 verified all160,001 ZIP member CRCs). Extracted COPY root: `C:\Users\22091\Desktop\surgassist_v6\surgassist\data\endoscapes\extracted\endoscapes`. No original ZIP or earlier output was deleted.

Layout: `train/`, `val/`, `test/` contain 1Hz JPEGs and `annotation_ds_coco.json` (CVS label frames), `annotation_coco_vid.json` (temporal metadata), `annotation_coco.json` (detection/segmentation). Auxiliary `all/`, `12_5/`, `25/`, `train_seg/`, `val_seg/`, `test_seg/` and split lists are also extracted. [Official Endoscapes description](https://github.com/CAMMA-public/Endoscapes).

The ZIP includes **99,646 internal symbolic links**. They were resolved inside the dataset and materialized as ordinary file copies, including the train_seg directory alias (10,383 copied files), avoiding Windows symlink privileges. Existing files on extraction retry were size/CRC-checked. Outside-root targets/cycles are refused. Extraction evidence: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_extraction.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_extraction.json>).

`images[].ds` is the mean of three annotators, ordered C1 two structures, C2 hepatocystic triangle cleared, C3 cystic plate. We follow `third_party/swincvs/scripts/f_dataset.py:get_dataframe`, which uses Python `round(ds[i])`. Actual means are only0,1/3,2/3,1, with no exact0.5 ties, so this is equivalent here to binarizing at≥0.5.

| Split | Official video IDs | 1Hz JPEGs | Labeled frames | C1 positives | C2 positives | C3 positives | Joint positives | Scored/eligible windows |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| train | 1–120 | 36694 | 6960 | 1088 | 780 | 1245 | 369 | 6960 |
| val | 121–161 | 12372 | 2331 | 381 | 291 | 389 | 170 | 2330 |
| test | 162–201 | 9747 | 1799 | 423 | 302 | 501 | 136 | 1799 |

Train was counted but not scored/retrained. VAL has2,330 eligible frames: one initial negative lacks four real past frames and is excluded without padding; its positive counts are unchanged. TEST includes all1,799 labeled frames and all listed positives. Every scored input is same-video, numerically ordered, five actual frames spaced exactly25 source frames (1s), ending on the labeled image.

Two source-loader issues were audited and uniformly corrected before any scoring. The old `all/annotation_coco.json` inventory has58,585 entries and omits228 TEST context JPEGs present in the official split folder; using it creates36 non-1Hz windows. The source helper also sorts frame numbers as strings, producing28 TRAIN and36 VAL windows containing future frames. We use full official split JPEG inventories and numeric order to satisfy the causal requirement. This is a necessary, disclosed deviation from a literal buggy loader. The helper's `range(N-5)` final-window omission is retained and excludes no labeled last frames in this dataset.

Initial audit (retained): [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_data_manifest.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_data_manifest.json>). Frozen actual protocol/counts: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_data_manifest_full.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_data_manifest_full.json>), [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequence_policy_full.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequence_policy_full.json>). No model outcome or TEST prediction selected this protocol.

The checkpoint was trained on the TRAIN split, and the upstream `SwinCVS.py` validation loop saves weights when validation mAP improves (lines198–201 at the recorded source commit). Its frozen backbone is Endoscapes-pretrained. Therefore VAL already influenced released-checkpoint epoch selection; our subsequent preprocessing/threshold fit reuses it and is not fully independent. TEST is the held-out evaluation. [Official SwinCVS source](https://github.com/franeknowak/SwinCVS).

## B. Same checkpoint, two VAL preprocessing variants

Source commit: `c6b3940da2cbb3d3e9222dd8f96f29d18372e643`. Checkpoint: `SwinCVS_frozen_ENDP_sd5_bestMAP.pt`,440,801,978 bytes, SHA256 `970a63a60dde533c7632659e19c426a69bf87aca6b3ff507861fff5daad8ad52`; strict loading on the existing RTX4060 CUDA environment. No training or checkpoint change in Task7.

- **live**: standalone inference Resize(384,683), CenterCrop384, RGB ImageNet mean/std, then per-image min-max.
- **training**: upstream CenterCrop480, Resize(384,384), then its reversed mean/std `[.406,.456,.485]` / `[.225,.224,.229]`, followed by per-image min-max. The reversal is literally in `get_endoscapes_mean_std`, despite PIL RGB input; it is not a hand-tuned color correction. An AST-loaded execution of the actual upstream transform was tensor-equality tested.

Each variant scored the same2,330 VAL windows once. FP32 backbone batches encode independent images; each fresh LSTM window uses only its five past/current embeddings. Three VAL-only spot checks compare the cached computation against the full official five-frame forward. TEST gets no such extra spot-check inference.

| VAL variant | C1 AP | C2 AP | C3 AP | mAP | Cached/full max abs difference |
|---|---:|---:|---:|---:|---:|
| live | 0.58369 | 0.63712 | 0.55165 | 0.59082 | 1.97e-05 |
| training | 0.58167 | 0.63739 | 0.54529 | 0.58812 | 1.28e-05 |

Selected **live**, because it has higher VAL mAP (ties would retain live). This choice was frozen before opening the single TEST scoring stage. The same variant is now used by `engine/modules_cvs.py` for live inference.

Selected VAL predictions: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val.csv>). Both variant predictions: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val_live.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val_live.csv>), [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val_training.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val_training.csv>).

## C. VAL-only operating cutoffs

For each criterion, maximize balanced accuracy=(sensitivity+specificity)/2 over unique VAL probabilities plus0/1. Ties choose the candidate closest to0.5, then the higher cutoff. This objective was fixed before TEST. AP uses grouped-score ties and standard non-interpolated PR integration; known-case metric tests pass.

| Criterion | VAL AP | Chosen cutoff | VAL balanced accuracy | VAL precision | VAL recall |
|---|---:|---:|---:|---:|---:|
| C1 | 0.58369 | 0.0909372941 | 0.84725 | 0.48476 | 0.87664 |
| C2 | 0.63712 | 0.0208051261 | 0.84005 | 0.39593 | 0.86942 |
| C3 | 0.55165 | 0.0422635451 | 0.77303 | 0.40132 | 0.77892 |

VAL joint all-three precision **0.28599**, recall **0.87647** (TP149,FP372,FN21,TN1788). These are performance on the reused selection split, not an independent safety estimate.

Frozen settings: [C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/cvs.yaml>), status `validated on Endoscapes val, task 7`; old0.5 values remain in a comment and full backup [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_cvs_config_before.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_cvs_config_before.yaml>). Selection: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_validation_choice.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_validation_choice.json>); full VAL candidate curves: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_val_threshold_curves.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_val_threshold_curves.json>).

## D. Held-out TEST once, frozen choices

| Criterion | TEST AP | TEST balanced accuracy | Precision at frozen cutoff | Recall at frozen cutoff |
|---|---:|---:|---:|---:|
| C1 | 0.67251 | 0.77098 | 0.49337 | 0.79196 |
| C2 | 0.61888 | 0.77294 | 0.37021 | 0.83113 |
| C3 | 0.66393 | 0.75056 | 0.50185 | 0.81238 |

**TEST mAP 65.177%**, mean balanced accuracy **76.483%**. Joint all-three precision **0.24008**, recall **0.84559** (TP115,FP364,FN21,TN1299). All1,799 eligible labeled TEST frames were scored in **one invocation** after the config hash was frozen. No TEST choice or repeat model pass.

Published Frozen SwinCVS result is **67.45% mAP /70.25% balanced accuracy**, averaged over five seeds, with validation-mAP epoch selection. [SwinCVS paper](https://link.springer.com/article/10.1007/s11548-025-03354-9).
Our single released checkpoint differs from that mean by **-2.273 percentage points in mAP**. We do **not** reproduce the full five-seed experiment or claim exact numerical replication. We report the measured single-checkpoint result and differences transparently; our causal loader fixes and VAL-optimized cutoffs also differ from a literal original pipeline. For an additional fixed historical operating point, balanced accuracy at0.5 on the same single TEST predictions is **68.170%**. This secondary0.5 point was declared before TEST; it did not select or change anything. The upstream README also warns that earlier `avg_bal_acc` code represented mean recall; ours explicitly computes true balanced accuracy.

The operating-point tradeoff is substantial: on these same TEST predictions, historical 0.5 cutoffs yield joint precision 61.19% and recall 30.15%; the VAL-balanced-accuracy cutoffs yield precision 24.01% and recall 84.56%. Maximizing each criterion's balanced accuracy does not optimize joint precision. Low joint precision rules out interpreting an all-met output as a reliable clinical clearance.

Predictions: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_test.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_test.csv>); metrics: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_test_metrics.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_test_metrics.json>); single-use marker: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_test_invocation.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_test_invocation.json>). TEST remains unused for threshold/preprocessing selection.

## E. Historical-score replay and newly scored real-speed demos

First, no-inference threshold-only replay applied new cutoffs to retained v2 probabilities. Those scores were generated by the old live transform. If the selected variant changes, this replay is a counterfactual cutoff check and must not be treated as the newly scored pipeline. Joint confirmation still requires all three at a single scoring step, with a60s evidence window; independent criterion maxima never confirm CVS.

| Case | First GT clipper s | Old0.5 all-met steps | Threshold-only replay all-met steps | New live all-met steps | Replay confirmed in prior60s | New live confirmed in prior60s |
|---|---:|---:|---:|---:|---|---|
| 09 | 68 | 0 | 22 | 22 | True | True |
| 07 | 66 | 0 | 51 | 49 | True | True |

Case09: all-met scoring steps before first GT clipper: old0, threshold-only replay3, new live3.
Replay v3 flags: 67.96s info; 121.76s info; 179.16s info; 209.16s info.
New live v3 flags: 67.96s info; 121.76s info; 179.16s info; 209.16s info.

Case07: all-met scoring steps before first GT clipper: old0, threshold-only replay12, new live14.
Replay v3 flags: 66.56s info; 96.56s info; 126.56s info; 156.60s info; 204.76s info.
New live v3 flags: 66.56s info; 96.56s info; 126.56s info; 156.56s info; 204.80s info.

Full replay messages/evidence: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_replay_results.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_replay_results.json>); actual live audit: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_results.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_results.json>). Every actual live flag matches an independent causal rule replay. First GT clipper is a1Hz tool-presence label, not a clinically adjudicated closure event. The demo has no expert CVS labels; model all-met outputs here do not establish surgical safety.

| Run | Steps | Actual Hz | E2E median ms | E2E P95 ms | Source-buffer drops |
|---|---:|---:|---:|---:|---:|
| demo_case09_v3 | 1322 | 4.857 | 95.105 | 189.037 | 5478 |
| demo_case07_v3 | 1766 | 4.903 | 93.874 | 182.964 | 7234 |

| Run | Module/component | Calls | Median ms | P95 ms |
|---|---|---:|---:|---:|
| demo_case09_v3 | specialist | 1322 | 23.951 | 34.890 |
| demo_case09_v3 | rdv_network_preprocess | 1322 | 21.064 | 31.309 |
| demo_case09_v3 | boxes | 1322 | 2.287 | 5.055 |
| demo_case09_v3 | detector | 1322 | 8.255 | 13.388 |
| demo_case09_v3 | parse_rules | 1322 | 0.065 | 0.103 |
| demo_case09_v3 | overlay_jpeg | 1322 | 22.623 | 29.944 |
| demo_case09_v3 | cvs | 268 | 87.426 | 179.660 |
| demo_case07_v3 | specialist | 1766 | 23.514 | 34.654 |
| demo_case07_v3 | rdv_network_preprocess | 1766 | 21.209 | 31.487 |
| demo_case07_v3 | boxes | 1766 | 2.020 | 4.476 |
| demo_case07_v3 | detector | 1766 | 7.816 | 13.756 |
| demo_case07_v3 | parse_rules | 1766 | 0.065 | 0.105 |
| demo_case07_v3 | overlay_jpeg | 1766 | 22.351 | 30.043 |
| demo_case07_v3 | cvs | 357 | 78.730 | 162.673 |

RDV+detector+CVS+parse/rules ran sequential full-length GPU demos at real speed. Source drops include deliberate25-to5Hz sampling. End-to-end includes input age and overlay/JPEG generation, before JSON append; UI top-bar timing precedes drawing. `specialist` includes its listed RDV/attention subcomponents, so overlapping components should not be added twice. Warm-up included. Both full overlays are1920×1080 H264 at25fps, with6,800/9,000 source frames and no future prediction rows.

Preview: **[C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v3.jpg>)**, at clip 67.96s. I opened and inspected it; cutoff ticks, bars, marker legend, detector tags and the NOW/LIKELY GOAL text fit. No review banner is active in this selected frame. Inspection record: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_preview_inspection.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_preview_inspection.json>). Latency: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task7_all_modules.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task7_all_modules.json>).

## F. Delivery, limitations and complete artifact paths

Desktop **[C:/Users/22091/Desktop/for_builder_v4.zip](<C:/Users/22091/Desktop/for_builder_v4.zip>)**, **204,268,156 bytes**,27 files; SHA256 `f4cf38d7dbb26789522b4c408fa0edd7bd5687e4b2676de9756d885ba0e9c728`. ZIP CRC, every manifest hash and the copied portable pause API passed. Overlay included: **False**; estimated payload with overlay is479,104,745 bytes. When omitted under the400MB exception, README states that both full local exports remain available.

The delivery contains demo_case09_v3 JSONL/summary/latest images/pause card/evidence, existing H264 source video copied without another encode, current config/interfaces, README, CVS validation summary and portable pause code. Its source path is relocated inside the copied config; originals and prior packages are unchanged. No weights/full-case/webcam videos are bundled.

Important paths:

- Case09 full overlay: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/overlay.mp4>).
- Case07 full overlay: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/overlay.mp4>).
- Both summaries: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/summary.json>), [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/summary.json>).
- Current thresholds/preprocessing: [C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/cvs.yaml>).
- VAL/TEST predictions: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val.csv>), [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_test.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_test.csv>).
- Data/label/sequence manifest: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_data_manifest_full.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_data_manifest_full.json>).
- Builder staging: `C:\Users\22091\Desktop\surgassist_v6\surgassist\results\task7_packages\builder`.
- Frozen Task7 source/config reference before Task6 edits: `C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot`.
- Retained original videos: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4>), [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4>).
- Case03 original workers remain user-paused; no Cholec80 supervisor was altered.

Failures and shortcuts (all disclosed):

1. Initial extraction refused archive symlinks. The first retry handled file links but failed on the directory alias target without a trailing slash. The final retry safely materialized internal file/directory copies, verified existing files, and completed. Both original failure logs remain. ZIP retained.
2. An exploratory read requested nonexistent scripts/f_train.py; the actual implementation is f_training.py/SwinCVS.py. Source checkpoint selection was checked there.
3. Literal source string ordering can use future frames, and its all-catalog misses228 TEST context files. Both were corrected uniformly before any model score using official split JPEGs, numeric sorting and exact1s windows. The initial audit is preserved. One initial negative VAL label lacks four past frames and is excluded without padding. No TEST labels were excluded by the corrected protocol.
4. Training preprocessing includes the upstream mean/std reversal. Both variants are literal declared implementations, not tuned channel settings. VAL chose the variant; only that frozen variant scored TEST.
5. Batched independent frozen-image embeddings and fresh-window LSTM reuse improve offline throughput. Three VAL-only spot checks verify equivalence to full forward; no extra TEST model checks. This is FP32 inference, not retraining or a new checkpoint.
6. VAL already selected the author's checkpoint epoch, then our variant/cutoffs. It is optimistic selection data, not an independent validation cohort. TEST is once-scored and was not used to adjust any setting. A fixed0.5 secondary metric uses the same predictions and was declared before TEST.
7. The paper reports five-seed means; our one released checkpoint and causal loader corrections do not reproduce that experiment exactly. Differences are reported numerically, without substituting published results for ours.
8. Historical threshold-only replay retains old preprocessing and is not the same as new live scoring if the transform changes. All-met is model evidence, not clinical CVS confirmation; Cholec80 demos lack expert CVS ground truth.
9. Weak CAM boxes remain comparative attention; the detector still has Task5 recall limitations. Task7 did not retune detector thresholds or the presence trigger on demo videos.
10. Overlay may be excluded from the Desktop ZIP under the explicit400MB exception. Full videos remain in the run folders. The specifically requested Desktop ZIP is the authorized exception to the general outside-repo restriction.
11. Upstream Torch meshgrid and installed anyio deprecation warnings are retained in raw logs; no native crash occurred in completed runs. Existing CUDA packages were reused.

CVS outputs remain a teaching/review aid, not a clinical safety decision. Task6 was not read or started before this report.

### Complete path index

Every extracted data file, score/feature cache, diagnostic, run output, changed code/config/test and delivery artifact is listed in CSV/JSON. Python/venv/test-temp caches and unchanged prior outputs are excluded. Important paths are above; remaining non-dataset artifacts are linked below.

- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_artifact_paths.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_artifact_paths.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_artifact_paths.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_artifact_paths.json>)

- [C:/Users/22091/Desktop/for_builder_v4.zip](<C:/Users/22091/Desktop/for_builder_v4.zip>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/docs/interfaces.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/docs/interfaces.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_cvs.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_cvs.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/overlay.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/overlay.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/notes.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/notes.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task7_all_modules.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task7_all_modules.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v3_source.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v3_source.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_after_validation_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_after_validation_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_analyze_live_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_analyze_live_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_artifact_paths.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_artifact_paths.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_artifact_paths.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_artifact_paths.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_builder_package.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_builder_package.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_cvs_config_before.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_cvs_config_before.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_data_manifest.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_data_manifest.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_data_manifest_full.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_data_manifest_full.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_extraction.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_extraction.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_extraction_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_extraction_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_extraction_retry2_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_extraction_retry2_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_extraction_retry_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_extraction_retry_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_features_test_live.npz](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_features_test_live.npz>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_features_val_live.npz](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_features_val_live.npz>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_features_val_training.npz](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_features_val_training.npz>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_final_pytest_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_final_pytest_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_final_pytest_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_final_pytest_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_finalize_artifacts_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_finalize_artifacts_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_case07_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_case07_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_case07_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_case07_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_case09_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_case09_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_case09_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_case09_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_results.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_live_results.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_old_score_replay_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_old_score_replay_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_old_score_replay_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_old_score_replay_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_package_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_package_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/configs/boxes.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/configs/boxes.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/configs/detector.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/configs/detector.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/configs/parse.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/configs/parse.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/cvs_validation_summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/cvs_validation_summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/docs/interfaces.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/docs/interfaces.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/engine/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/engine/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/engine/parse.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/engine/parse.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/engine/pause_server.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/engine/pause_server.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/engine/rdv_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/engine/rdv_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/MANIFEST.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/MANIFEST.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/README.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/README.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/pause_67.96.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/pause_67.96.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/pause_67.96_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/pause_67.96_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/pause_67.96_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/pause_67.96_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/pause_67.96_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/pause_67.96_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/runs/demo_case09_v3/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/teaching/goal_table_checked.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/teaching/goal_table_checked.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/teaching/rdv_triplet_labels_100.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/teaching/rdv_triplet_labels_100.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/video.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/builder/video.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/configs/boxes.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/configs/boxes.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/configs/detector.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/configs/detector.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/configs/parse.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/configs/parse.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/engine/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/engine/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/engine/parse.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/engine/parse.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/engine/pause_server.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/engine/pause_server.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/engine/rdv_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/engine/rdv_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/pause_80.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/pause_80.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/pause_80_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/pause_80_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/pause_80_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/pause_80_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/pause_80_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/pause_80_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/runs/demo_case09_v3/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/teaching/goal_table_checked.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/teaching/goal_table_checked.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/teaching/rdv_triplet_labels_100.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_packages/portable_check/teaching/rdv_triplet_labels_100.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_prepare_full_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_prepare_full_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_prepare_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_prepare_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_preview_inspection.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_preview_inspection.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_pytest_initial.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_pytest_initial.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_render_case07_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_render_case07_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_render_case09_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_render_case09_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_replay_results.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_replay_results.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_report.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_report.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runs_media_complete.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runs_media_complete.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/configs/boxes.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/configs/boxes.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/configs/detector.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/configs/detector.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/configs/parse.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/configs/parse.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/configs/rules.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/configs/rules.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/docs/interfaces.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/docs/interfaces.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/boxes.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/boxes.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/det_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/det_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/modules.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/modules.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/modules_cvs.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/modules_cvs.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/modules_det.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/modules_det.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/modules_rdv.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/modules_rdv.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/overlay.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/overlay.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/parse.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/parse.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/pause_server.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/pause_server.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/rdv_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/rdv_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/rules.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/rules.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/run_live.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/run_live.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/smoothing.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/smoothing.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/sources.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/engine/sources.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/README.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/README.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/SOURCE_MANIFEST.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/SOURCE_MANIFEST.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/teaching/goal_table_checked.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/teaching/goal_table_checked.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/teaching/rdv_triplet_labels_100.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot/teaching/rdv_triplet_labels_100.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_score_progress.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_score_progress.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_test.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_test.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_test_live.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_test_live.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val_live.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val_live.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val_training.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scores_val_training.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scoring_test_live.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scoring_test_live.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scoring_val_live.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scoring_val_live.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scoring_val_training.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_scoring_val_training.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequence_policy.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequence_policy.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequence_policy_full.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequence_policy_full.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_test.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_test.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_test_full.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_test_full.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_train.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_train.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_train_full.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_train_full.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_val.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_val.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_val_full.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_sequences_val_full.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_single_test_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_single_test_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_single_test_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_single_test_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_smoke_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_smoke_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_smoke_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_smoke_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_test_invocation.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_test_invocation.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_test_metrics.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_test_metrics.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_threshold_replay_case07.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_threshold_replay_case07.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_threshold_replay_case09.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_threshold_replay_case09.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_val_score_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_val_score_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_val_threshold_curves.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_val_threshold_curves.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_validation_choice.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_validation_choice.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_verification.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_verification.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_verify_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_verify_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/overlay.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/pause_66.56.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/pause_66.56.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/pause_66.56_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/pause_66.56_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/pause_66.56_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/pause_66.56_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/pause_66.56_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/pause_66.56_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v3/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/overlay.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/pause_67.96.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/pause_67.96.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/pause_67.96_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/pause_67.96_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/pause_67.96_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/pause_67.96_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/pause_67.96_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/pause_67.96_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v3/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task7_smoke/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task7_smoke/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task7_smoke/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task7_smoke/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task7_smoke/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task7_smoke/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task7_smoke/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task7_smoke/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task7_smoke/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task7_smoke/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_after_validation.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_after_validation.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_analyze_live.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_analyze_live.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_extract.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_extract.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_finalize_artifacts.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_finalize_artifacts.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_metrics.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_metrics.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_package.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_package.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_prepare.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_prepare.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_prepare_full.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_prepare_full.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_replay.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_replay.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_score.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_score.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_verify.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_verify.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_write_report.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task7_write_report.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/task_plan.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/task_plan.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_cvs_validation.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_cvs_validation.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/weights/SwinCVS_frozen_ENDP_sd5_bestMAP.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/weights/SwinCVS_frozen_ENDP_sd5_bestMAP.pt>)
