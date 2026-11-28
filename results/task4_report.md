# Task 4 report — live overlay and provisional CVS review

Completed parts A–G, including two real-speed GPU video runs, a real camera run, causal overlays, measured tool-presence scores, and the builder delivery. CVS probability thresholds remain unvalidated. These are two annotated demo segments, not a clinical validation or a complete benchmark.

Repository: `C:/Users/22091/Desktop/surgassist_v6/surgassist`. Final verification: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_verification.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_verification.json>). Tests: **68 passed, 1 warning in 4.80 s**.

## A. Segment selection and provenance

Selection used official phase annotations only, before inspecting model outputs. Originals were preserved. Copies were re-encoded with OpenCV at 25 fps; manifest includes source paths, SHA256, phase ranges and all seven 1 Hz tool annotations.

| Case | Source Calot dissection | Source clipping/cutting | Selected source interval | Duration / frames |
|---|---|---|---|---|
| 09 | 99–1068 s | 1068–1250 s | 1008–1280 s | 272 s / 6800 |
| 07 | 55–584 s | 584–877 s | 524–884 s | 360 s / 9000 |

Case 07 hits the 360 s cap: it ends at 884 s, 7 s after clipping ends, rather than the requested 30 s post-roll. Case 09 has the full 60 s pre-roll and 30 s post-roll. All clip/overlay first, middle and last frames decoded successfully; output frame counts and FPS were checked.

Manifest: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/segments.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/segments.json>).

Both case IDs are absent from CholecT50, so they are unseen by the selected RDV checkpoint. The official overlap analysis also reports no overlap between Cholec80 train videos (including 07/09) and Endoscapes splits. This scopes the claim to the documented surgical training data; it is not evidence of broad generalization. [CAMMA dataset overlaps](https://github.com/CAMMA-public/camma_dataset_overlaps).

## B. Causal instrument boxes

Added six-tool stable presence (3 of 5 votes, expire after 3 misses), threshold 0.5, CAM upsampling, 0.5-of-peak threshold, largest connected region, and past-only EMA alpha 0.5. Empty/nonpositive maps produce no box; a current score below 0.5 drops its box and EMA. Coordinates are half-open original-frame pixels. Each live row includes `specialist.boxes` and `instrument_presence_stable`. These are approximate locations from model attention, not a trained detector; no localization IoU was measured. Synthetic region, absence, EMA reset and causal-presence tests pass.

## C. SwinCVS source, weights and validation status

Official source: [franeknowak/SwinCVS](https://github.com/franeknowak/SwinCVS), commit `c6b3940da2cbb3d3e9222dd8f96f29d18372e643`. Local source: `C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs`.

Released frozen checkpoint URL: [SwinCVS_frozen_ENDP_sd5_bestMAP.pt](https://huggingface.co/supremekhadka/SwinCVS/resolve/main/SwinCVS_frozen_ENDP_sd5_bestMAP.pt). This is the frozen download explicitly listed by the upstream README and download implementation. Size: **440,801,978 bytes**. SHA256: `970a63a60dde533c7632659e19c426a69bf87aca6b3ff507861fff5daad8ad52`.

Local checkpoint: [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/weights/SwinCVS_frozen_ENDP_sd5_bestMAP.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/weights/SwinCVS_frozen_ENDP_sd5_bestMAP.pt>). Strict loading succeeded on `cuda:0`. The first bounded-range download failed on two TLS-disconnected ranges; cached bytes were preserved and a retry completed inside the 30-minute condition. CVS-AdaptNet fallback was not required.

Input is the current frame plus four past analysis samples approximately 1 s apart, oldest first. At each target the latest already-arrived sample is chosen, with at most0.3 s lag; missing history leaves CVS null. No future frames or warm-up padding. The official code labels the last image of five-frame sequences; Endoscapes images are at 1 fps. The LSTM starts afresh per window. [SwinCVS paper](https://link.springer.com/article/10.1007/s11548-025-03354-9), [Endoscapes dataset](https://github.com/CAMMA-public/Endoscapes).

Preprocessing follows the released **standalone inference** config/code: RGB PIL, Resize384×683, CenterCrop384, ToTensor, ImageNet normalization, then per-image min-max normalization. The repository's original training transform instead center-crops480 then resizes384×384; that upstream inference/training difference is disclosed, not silently changed after seeing these results.

Frozen image features are reused only when the exact sampled timestamp matches. Cached and official full five-frame forward probabilities on five actual video frames differed by at most **2.33e-10**, with identical repeat-cache results. Evidence: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_cvs_probe.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_cvs_probe.json>).

Endoscapes numbering is preserved: C1 two structures, C2 hepatocystic triangle cleared, C3 cystic plate. `specialist.cvs` contains lowercase probabilities, `all_met`, `t_scored`, actual `input_times`, model/hash and thresholds. Scores are held between1 Hz updates with their original timestamp. All thresholds are0.5, marked provisional, not validated.

**CVS thresholds not validated by us; published numbers only**.

Full Endoscapes was not present locally. The single teaching sample is a test image and was not used for calibration. Official archive probe: 6,285,499,749 bytes, 1,048,576 bytes transferred in 5.25 s; observed 0.200 MB/s predicts 524.7 minutes, beyond45 minutes. No full dataset download, validation AP, threshold fitting or test run was performed. Availability evidence: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_endoscapes_availability.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_endoscapes_availability.json>).

Published hold-out results averaged over five seeds: SwinCVS Frozen mAP 67.45% and balanced accuracy 70.25%; SwinCVS E2E mAP 64.59%; SV2LSTG mAP 64.68%. These are the authors' numbers, not measurements of this laptop or checkpoint. [Paper, Results](https://link.springer.com/article/10.1007/s11548-025-03354-9).

## D. Review rule and pause cards

Preserved v1 and made v2 the cholecystectomy default. Stable top-triplet instrument=clipper checks the past60 s for a single CVS scoring step where all three criteria exceed thresholds. Independent criterion maxima are evidence summaries only. It emits the specified review text or the specified confirmation info line, with 30 s cooldown. With no usable CVS history it uses v1 text. Tests cover false joint confirmation, expiration, future scores, fallback and cooldown. Wording remains provisional pending student review.

Pause cards now include the last causal CVS object and its scoring time, replace the disabled explanation when available, and retain past-only evidence. Each demo run has a real pause card and three JPGs. The portable copied pause API was tested over HTTP without importing Torch, pandas, pyarrow, sklearn or ivtmetrics.

Measured trigger limitation: Case 09: first GT clipper presence68.00 s, first stable top-triplet clipper131.36 s (63.36 s later); Case 07: first GT clipper presence66.00 s, first stable top-triplet clipper67.16 s (1.16 s later). In Case 09 another tool dominates the top triplet during earlier clipper presence, so this rule does not reliably mark the first clipper appearance. No thresholds or trigger definitions were adjusted after seeing this.

## E. Live/offline smart-camera view

Built a 1920×1080 dark Segoe UI layout with fixed tool colors, thin boxes/translucent rounded tags, observation/confidence, table-derived goal, three CVS bars and threshold ticks, green/amber confirmation, a 5 s review banner, and a past stable-action timeline. Missing CVS shows unavailable, never invented zeros. `latest_overlay.jpg` is atomically updated each specialist step; `--show` opens the same view.

Offline rendering holds the last row at/before each source frame, without future predictions. Both complete exports are H264/25 fps using the already-installed local FFmpeg Media Foundation encoder; no software was installed for camera or encoding. The builder's source copy is also H264 for browser compatibility. The PartA originals remain MPEG4-Part2 copies.

Preview: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview.jpg>), at clip **131.36 s**, original **1139.36 s**. It is an actual box+goal+CVS row, not a fabricated illustration. I opened and inspected the image for overlap, clipped text and readability. Provenance: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_source.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_source.json>).

The live top-bar latency is sampled just before drawing; final JSON latency includes drawing and JPEG writing. Offline top-bar time/latency is held from the current analysis row between steps. JSON remains the authoritative final latency measurement.

## F. Real-speed GPU runs and measured results

Environment: NVIDIA GeForce RTX 4060 Laptop GPU; Torch 2.11.0+cu128, torchvision 0.26.0+cu128, CUDA runtime 12.8, Python 3.13.0. Reused the working CUDA environment; installed only missing local `timm==1.0.14` and `yacs==0.1.6`. Camera and video measurements ran sequentially; offline encodes started only after both video runs finished.

| Run | Duration(s) | Steps | Actual Hz | E2E median(ms) | E2E P95(ms) | Source-buffer drops |
|---|---:|---:|---:|---:|---:|---:|
| demo_case09_v1 | 272.200 | 1343 | 4.934 | 83.725 | 174.836 | 5457 |
| demo_case07_v1 | 360.200 | 1782 | 4.947 | 83.388 | 178.338 | 7218 |

End-to-end includes source-frame age, RDV/boxes, due CVS, parse/rules, raw JPEG and overlay JPEG. Source-buffer drops include intentional25-to-5 Hz frame selection as well as overload; they must not be interpreted as all missed analysis deadlines. Warm-up is included. No catch-up bursts.

| Run | Module/component | Calls | Median(ms) | P95(ms) |
|---|---|---:|---:|---:|
| demo_case09_v1 | specialist | 1343 | 22.185 | 32.336 |
| demo_case09_v1 | rdv_network_preprocess | 1343 | 19.769 | 29.596 |
| demo_case09_v1 | boxes | 1343 | 1.849 | 3.646 |
| demo_case09_v1 | parse_rules | 1343 | 0.029 | 0.050 |
| demo_case09_v1 | overlay_jpeg | 1343 | 21.713 | 29.471 |
| demo_case09_v1 | cvs | 268 | 83.218 | 167.708 |
| demo_case07_v1 | specialist | 1782 | 21.901 | 33.311 |
| demo_case07_v1 | rdv_network_preprocess | 1782 | 20.086 | 31.032 |
| demo_case07_v1 | boxes | 1782 | 1.636 | 3.397 |
| demo_case07_v1 | parse_rules | 1782 | 0.029 | 0.052 |
| demo_case07_v1 | overlay_jpeg | 1782 | 21.233 | 29.156 |
| demo_case07_v1 | cvs | 356 | 86.787 | 147.611 |

`specialist` includes RDV preprocessing/network and boxes; its listed subcomponents overlap that total and should not be added twice. Timings are synchronized wall time per call (GPU outputs are read back). Parse and rules are measured jointly because they are small CPU operations.

Machine-readable latency: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/all_modules.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/all_modules.json>).

### Unseen-video instrument presence (fixed thresholds, no tuning)

At each official 1 Hz tool label, use the latest prediction at/before that time. Score stabilized six-tool booleans; include warm-up, and treat a missing past prediction as absent. Zero denominators produce 0. SpecimenBag is excluded because RDV has no corresponding instrument class. These are presence metrics, not triplet accuracy or box localization metrics.

| Case | Instrument | Precision | Recall | F1 | Positive seconds / all seconds |
|---|---|---:|---:|---:|---:|
| 09 | grasper | 0.9082 | 0.9792 | 0.9424 | 192 / 272 |
| 09 | bipolar | 0.0000 | 0.0000 | 0.0000 | 0 / 272 |
| 09 | hook | 0.9857 | 0.9200 | 0.9517 | 75 / 272 |
| 09 | scissors | 1.0000 | 0.3704 | 0.5405 | 27 / 272 |
| 09 | clipper | 1.0000 | 0.9444 | 0.9714 | 72 / 272 |
| 09 | irrigator | 0.0000 | 0.0000 | 0.0000 | 0 / 272 |
| 09 | **Macro F1, all six** | — | — | **0.5677** | absent classes included as 0 |
| 07 | grasper | 0.5161 | 0.8807 | 0.6508 | 109 / 360 |
| 07 | bipolar | 0.9643 | 0.9643 | 0.9643 | 28 / 360 |
| 07 | hook | 0.7647 | 0.9630 | 0.8525 | 54 / 360 |
| 07 | scissors | 0.8824 | 0.6818 | 0.7692 | 44 / 360 |
| 07 | clipper | 0.9877 | 0.7921 | 0.8791 | 101 / 360 |
| 07 | irrigator | 0.0000 | 0.0000 | 0.0000 | 0 / 360 |
| 07 | **Macro F1, all six** | — | — | **0.6860** | absent classes included as 0 |

Secondary macro-F1 over only tools with positive ground-truth support: Case 09 0.8515; Case 07 0.8232. Neither aggregation was used to change thresholds.

| Case | Unique CVS steps | Actual CVS Hz after warm-up | All-met steps (entire segment) | All-met before first GT clipper | All-met before first stable top clipper |
|---|---:|---:|---:|---|---|
| 09 | 268 | 1.000 | 0 | 0/64 before 68.00 s | 0/128 before 131.36 s |
| 07 | 356 | 1.000 | 0 | 0/62 before 66.00 s | 0/63 before 67.16 s |

The first reference clip is defined by the first 1 Hz GT Clipper-presence label, not an adjudicated duct-closure event. The separate model column uses first stable top-triplet clipper. CVS all-met frequency is a model output frequency, not expert agreement or evidence of surgical safety.

Full counts, confusion matrices, review flags and causal audit: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_unseen_metrics.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_unseen_metrics.json>).

Camera: actual `--source camera:0 --max-seconds 10` hardware capture succeeded: **42 steps in 10.000 s**, 4.200 Hz, median 67.986 ms/P95 348.779 ms, error=null. No camera software installed. This proves the camera-device code path, not a separately attached capture card's hardware. Summary: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/summary.json>).

## G. Builder package and all artifact paths

New delivery: **[C:/Users/22091/Desktop/for_builder_v2.zip](<C:/Users/22091/Desktop/for_builder_v2.zip>)**. Size **473,709,556 bytes**, **27 files**, SHA256 `9c9eb8b8b7b39e07503e4d397654ed6354615f1e08ce7c94e140b6a84dd3558c`. ZIP CRC test passed. Staging: `C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder`.

Includes Case 09 live JSONL, summary/config, full overlay, latest overlay/raw frame, pause card/evidence, H264 video.mp4, interfaces, README, manifest, small portable pause API, label/goal tables and configs. Copied run_config is relocated to package-relative video.mp4 with original source path retained. No weights, webcam captures or original full-length patient videos are in the builder ZIP.

### Preserved Task3 packages and full-video locations

- Previous builder ZIP: [C:/Users/22091/Desktop/for_builder.zip](<C:/Users/22091/Desktop/for_builder.zip>) (unchanged).
- Previous medical-student ZIP: [C:/Users/22091/Desktop/for_medstudent.zip](<C:/Users/22091/Desktop/for_medstudent.zip>) (unchanged).
- Complete Case 09: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4>).
- Complete Case 07: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4>).
- Case 03: **USER-PAUSED, incomplete**. Temporary bytes: **1,375,731,712**, at [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case03/videos/tmp4shxqqs9](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case03/videos/tmp4shxqqs9>). Planned final path `C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case03/videos/video03.mp4` does not exist and is not playable. Both worker identities remain suspended; no supervisor was restarted or stopped by Task4. Resume only on the user's explicit instruction.

### Failures, shortcuts and limitations (not hidden)

1. Initial SwinCVS transfer failed on two TLS-disconnected ranges after retries. Preserved cached parts and resumed successfully; both logs are retained.
2. Initial unscoped pytest collected upstream SwinCVS tests whose scripts.f_environment import is not this repository's package layout. Added pytest.ini testpaths=tests to define the project suite. The original failure log is retained. Final project tests pass; upstream training/test dependencies were not installed or exercised.
3. Full Endoscapes download is outside the 45-minute condition at observed throughput. No CVS calibration/AP/test benchmark was claimed. The teaching test image was not used to pick thresholds.
4. Downloaded only the released frozen SwinCVS checkpoint explicitly supported by upstream, rather than all ImageNet/E2E archives. Existing GPU stack was reused. No fallback model was necessary.
5. Followed upstream standalone inference preprocessing despite its documented difference from training preprocessing. Cache equivalence verifies computation, not model accuracy or calibration.
6. Case 07's360 s cap truncates post-roll to 7 s. Both clips and overlays are silent re-encoded copies; originals are unchanged. The builder video receives an extra H264 encode for browser compatibility.
7. Existing FFmpeg lacks lavfi: the first synthetic H264 probe failed with Unknown input format: lavfi. A one-second encode from the real clip then succeeded. No new encoder software was installed.
8. Torch prints the upstream meshgrid future-argument warning; pytest prints an installed anyio deprecation warning. Neither is a native crash; all production jobs exited0. Raw logs retained.
9. Boxes are weak CAM attention, not a trained detector. Thresholds/EMA/presence settings are fixed provisional defaults, not fitted to these videos. Presence F1 includes unsupported-in-segment classes as 0 under the declared primary macro policy.
10. Review depends on stable top-triplet instrument. A raw/presence clipper can coexist with a higher-ranked grasper without triggering yet. Flags are review hypotheses; no injury prediction or clinical safety validation is claimed.
11. At5 Hz, 1 Hz CVS steps can increase latency and skip deadlines; achieved rates and drops are reported rather than relabeled as exact5 Hz. Camera achieved about 4.2 Hz. No attempt was made to optimize by reading future frames.
12. Live top-bar latency precedes rendering, while final JSON includes it. Offline UI holds analysis-row time between steps. The authoritative measurement definitions are stated above.
13. General-action/SCNet is not implemented by this task; general remains null. Null goals are kept unless an exact checked goal-table label exists.
14. PartG explicitly requests a Desktop ZIP, interpreted as the specific exception to the prompt's general outside-repo restriction. No other new outputs were written outside the repo; earlier ZIPs and download jobs were preserved.

15. Two exploratory file reads targeted nonexistent root requirements.txt and tests/test_modules_rdv.py. The actual upstream requirements and tests/test_rdv_live.py were then read; no source or evidence was lost. Initial Git URL rewrites were bypassed with an explicit HTTPS port443 clone. These setup details do not change the recorded official source commit.

16. The first post-run causality audit used an exact nonnegative floating-point subtraction and stopped on rounding-sized negative lag. Case 09's minimum subtraction result was-3.55e-15 s, not a future frame. The audit was corrected to a 1e-8 s numerical tolerance, while preserving the 0.3 s maximum lag; the corrected audit passed. Original failure log retained. Production runs and predictions were not changed or rerun.

### Reproduction commands

```powershell
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -m engine.run_live --source file --path data/demo_clips/case09_clipping.mp4 --rate 5 --modules rdv,cvs --run-id NEW_UNIQUE_RUN --source-video cholec80_video09 --source-offset-sec 1008 --show
.venv/Scripts/python.exe -m engine.overlay --run NEW_UNIQUE_RUN --out runs/NEW_UNIQUE_RUN/overlay.mp4
.venv/Scripts/python.exe -m engine.run_live --source camera:0 --max-seconds 10 --rate 5 --modules rdv,cvs --run-id NEW_CAMERA_RUN --show
```

Use new run IDs; existing live.jsonl/output videos are deliberately not overwritten.

### Complete Task4 artifact index

Every deliverable, evidence file, run output, changed code/config/test and staging file is listed below using absolute paths. Virtual-environment caches and unchanged upstream repository internals are excluded; the exact source commit and main implementation paths are above. The incomplete Case 03 destination is stated separately.

- [C:/Users/22091/Desktop/for_builder_v2.zip](<C:/Users/22091/Desktop/for_builder_v2.zip>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/boxes.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/boxes.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/rules.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/configs/rules.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case07_clipping.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case07_clipping.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case09_clipping.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case09_clipping.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/segments.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/segments.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/docs/interfaces.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/docs/interfaces.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/boxes.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/boxes.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_cvs.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_cvs.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_rdv.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_rdv.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/overlay.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/overlay.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/README.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/README.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/rules.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/rules.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/run_live.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/run_live.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/sources.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/sources.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/notes.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/notes.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/pytest.ini](<C:/Users/22091/Desktop/surgassist_v6/surgassist/pytest.ini>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/all_modules.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/all_modules.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_source.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_source.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task3_case03_pause.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task3_case03_pause.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task3_completed_07_09.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task3_completed_07_09.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_artifact_paths.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_artifact_paths.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_artifact_paths.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_artifact_paths.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_builder_package.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_builder_package.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_camera_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_camera_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_camera_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_camera_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_case07_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_case07_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_case07_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_case07_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_case09_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_case09_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_case09_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_case09_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_cvs_probe.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_cvs_probe.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_cvs_probe_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_cvs_probe_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_endoscapes_availability.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_endoscapes_availability.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_endoscapes_probe_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_endoscapes_probe_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_environment.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_environment.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_finalize_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_finalize_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_finish_media_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_finish_media_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_finish_media_retry_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_finish_media_retry_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_h264_probe.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_h264_probe.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_jobs_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_jobs_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_package_encode.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_package_encode.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_package_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_package_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/configs/boxes.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/configs/boxes.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/configs/parse.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/configs/parse.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/data/demo_clips/segments.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/data/demo_clips/segments.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/docs/interfaces.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/docs/interfaces.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/engine/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/engine/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/engine/parse.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/engine/parse.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/engine/pause_server.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/engine/pause_server.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/engine/rdv_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/engine/rdv_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/MANIFEST.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/MANIFEST.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/README.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/README.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/overlay.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/pause_131.36.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/pause_131.36.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/pause_131.36_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/pause_131.36_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/pause_131.36_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/pause_131.36_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/pause_131.36_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/pause_131.36_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/runs/demo_case09_v1/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/teaching/goal_table_checked.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/teaching/goal_table_checked.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/teaching/rdv_triplet_labels_100.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/teaching/rdv_triplet_labels_100.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/video.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/builder/video.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/configs/boxes.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/configs/boxes.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/configs/parse.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/configs/parse.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/engine/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/engine/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/engine/parse.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/engine/parse.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/engine/pause_server.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/engine/pause_server.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/engine/rdv_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/engine/rdv_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/pause_80.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/pause_80.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/pause_80_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/pause_80_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/pause_80_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/pause_80_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/pause_80_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/pause_80_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/runs/demo_case09_v1/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/teaching/goal_table_checked.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/teaching/goal_table_checked.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/teaching/rdv_triplet_labels_100.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_packages/portable_check/teaching/rdv_triplet_labels_100.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_pip_cvs.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_pip_cvs.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_preview_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_preview_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_pytest_final.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_pytest_final.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_pytest_initial.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_pytest_initial.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_pytest_iteration2.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_pytest_iteration2.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_render_demo_case07_v1.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_render_demo_case07_v1.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_render_demo_case09_v1.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_render_demo_case09_v1.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_report.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_report.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_report_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_report_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_segments_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_segments_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_setup_failures.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_setup_failures.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_smoke_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_smoke_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_swincvs_download.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_swincvs_download.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_swincvs_download_retry.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_swincvs_download_retry.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_unseen_metrics.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_unseen_metrics.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_verification.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_verification.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_verify_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task4_verify_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/overlay.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/pause_67.16.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/pause_67.16.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/pause_67.16_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/pause_67.16_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/pause_67.16_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/pause_67.16_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/pause_67.16_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/pause_67.16_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v1/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/overlay.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/pause_131.36.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/pause_131.36.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/pause_131.36_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/pause_131.36_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/pause_131.36_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/pause_131.36_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/pause_131.36_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/pause_131.36_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v1/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_camera/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_smoke/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_smoke/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_smoke/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_smoke/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_smoke/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_smoke/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_smoke/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_smoke/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_smoke/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task4_smoke/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_analyze.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_analyze.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_endoscapes_probe.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_endoscapes_probe.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_finalize.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_finalize.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_finish_media.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_finish_media.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_package.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_package.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_preview.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_preview.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_probe_cvs.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_probe_cvs.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_run_demos.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_run_demos.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_segments.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_segments.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_verify.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_verify.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_write_report.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task4_write_report.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/task_plan.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/task_plan.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_boxes.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_boxes.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_rdv_live.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_rdv_live.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_task4.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_task4.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/rdv_runtime/model/cholect50_challenge.pth](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/rdv_runtime/model/cholect50_challenge.pth>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/config/infer.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/config/infer.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/readme.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/readme.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/scripts/f_environment.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/scripts/f_environment.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/scripts/m_swincvs.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/scripts/m_swincvs.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/scripts/m_swinv2.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/scripts/m_swinv2.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/weights/SwinCVS_frozen_ENDP_sd5_bestMAP.pt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/weights/SwinCVS_frozen_ENDP_sd5_bestMAP.pt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/weights/SwinCVS_frozen_ENDP_sd5_bestMAP.pt.source.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/swincvs/weights/SwinCVS_frozen_ENDP_sd5_bestMAP.pt.source.json>)
