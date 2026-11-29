# SurgAssist

SurgAssist provides live laparoscopic video understanding for teaching and review: instrument boxes, instrument–action–target descriptions, likely goals, general actions, a CVS evidence checklist, clip review prompts and a pause-and-review API. **Research prototype; not for clinical decisions.** General action uses a fixed seven-class vocabulary; coverage of arbitrary procedures is a research aim.

## 中文工作台

SurgAssist 是腹腔镜手术视频带教与复盘原型。上传本机视频后，带教老师可以按关键操作定位原片，查看模型留存的候选画面并保存人工点评。实时采集入口可连接本机设备，采集卡和摄像头的硬件验收待完成。

完成下方环境和权重安装后，在仓库根目录启动网页。

```powershell
.\.venv\Scripts\python.exe -m engine.app --open-browser
```

默认地址为 `http://127.0.0.1:8766`。在页面中选“本机视频”，上传有权使用的片段并选术式。新视频启动真实推理。只有本机保存了匹配视频的既有结果时，才能复用分析回放。

| 资料 | 仓库位置 |
|---|---|
| 网页、推理与点评 | [网页](webapp/index.html) · [本机服务](engine/app.py) · [人工复核记录](engine/review.py) |
| 训练与模型 | [训练产物](models) · [训练脚本](scripts/task5_train.py) · [数据准备](scripts/task5_prepare_data.py) · [权重来源](configs/weights.json) |
| 复现与测试 | [验证结果](results/final_numbers.md) · [任务 8](results/task8_report.md) · [任务 9](results/task9_report.md) · [测试](tests) |
| 演示与路演 | [中文操作指南](docs/演示操作指南.md) · [10 页路演 PPT](results/presentation/SurgAssist_中山大学_MedicineAI黑客松.pptx) · [新封面预览](results/presentation/SurgAssist_封面生图预览.png) |

GitHub 版包含运行代码、自训检测器、SLAM 分类头、验证摘要和大会材料。原始数据、三段完整演示视频、上传缓存及运行记录保存在本机，第三方模型按配置另行下载。数据来源和各组件的使用条款见 [第三方声明](docs/THIRD_PARTY_NOTICES.md)。

## Install and run

Tested on Windows, Python 3.13 and an NVIDIA RTX 4060 laptop GPU. Exact versions: `results/task8_setup_versions.json`. The all-module entry point currently requires CUDA for the detector. PyTorch wheels include the CUDA runtime; a separate toolkit installation is unnecessary for inference.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.11.0+cu128 torchvision==0.26.0+cu128 --index-url https://download.pytorch.org/whl/cu128
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/download_weights.py
.\scripts\run_demo.ps1 --video C:\path\to\video.mp4
# Equivalent Python entry point (shows overlay by default):
.\.venv\Scripts\python.exe -m engine.demo --video C:\path\to\video.mp4
# Camera/capture card defaults to live mode:
.\scripts\run_demo.ps1 --camera 0
# Headless smoke run:
.\.venv\Scripts\python.exe -m engine.demo --video C:\path\to\video.mp4 --max-seconds 20 --no-show --run-id smoke
```

Without input arguments the default is `data/demo_clips/case09_clipping.mp4`, if locally present. No patient footage is shipped. `--mode teaching|live` overrides the file/camera defaults. Each run writes `runs/<id>/live.jsonl`, `summary.json`, `latest_overlay.jpg` and provenance.

The demo starts a localhost pause API and prints its URL. In teaching mode, after the corresponding video time has elapsed, `http://127.0.0.1:8765/pause?t=10` returns a JSON review card and saved evidence paths; `/health` checks availability. The API closes with the run. Use `--port N` if occupied. Live mode hides scores/cards and rejects pause requests. Alerts never pause playback. For completed runs:

```powershell
.\.venv\Scripts\python.exe -m engine.pause_server --run YOUR_RUN_ID
.\.venv\Scripts\python.exe scripts/render_overlay.py --run YOUR_RUN_ID --out runs/YOUR_RUN_ID/overlay.mp4
```

The source ships our small detector and full/pilot SLAM heads, plus required upstream runtime code. External checkpoints/tokenizer are downloaded from official URLs and SHA256-checked using `configs/weights.json`. Wrong-hash existing files fail clearly and are preserved; move them before retrying. `--include-base` adds the optional YOLO training base, unnecessary for inference. `--cache-root PATH` is an explicit verified local-copy option. Optional H264 export uses a compatible local `data/tools/ffmpeg.exe`; otherwise export falls back to OpenCV mp4v. No FFmpeg binary is shipped.

## Architecture and ownership

Capture follows the source clock through a bounded latest-frame buffer. Analysis samples arrived frames rather than slowing playback; drops include deliberate sampling. Every temporal input ends at or before the logged video time. General action is asynchronous and identifies its last completed window; frame latency does not imply a new general result every step.

| Layer | Built on | Added by us |
|---|---|---|
| Specialist | Rendezvous released checkpoint | Exact reproduction, causal votes, readable parsing, goal lookup |
| Localization | Ultralytics YOLOv8s / COCO initialization | Our M2CAI fine-tune, class votes, box EMA, clipper AND fusion |
| Safety | Frozen SwinCVS / Endoscapes | Causal sampling/cache, VAL operating points, joint confirmation, hysteresis, documentation and alerts |
| General | Frozen SurgCLIP-beta video/text encoder | Partner-trained SLAM head, full/pilot loader, digest/order checks, stability and selective display |
| Application | PyTorch, OpenCV, Pillow, standard HTTP | Scheduling, two modes, overlays, phase/next rules, pause evidence and evaluation |

Configured targets: RDV/detector 5 Hz, CVS 1 Hz using five past 1 Hz frames, general 1 Hz using a trailing 1.2-second window sampled to 16 frames. These are targets, not guaranteed rates. Sources: `engine/run_live.py`, `engine/modules_cvs.py`, `engine/modules_general.py`, `configs/cvs.yaml`, `configs/general.yaml`.

Phase/next-step uses fixed rules, not a trained temporal model. Checklist evidence is retained for 60 seconds with 2-second state hysteresis. Joint CVS requires all three above 0.44 at the **same scoring step**; three historical maxima cannot confirm it. Task7 possible cutoffs are display-only. Four alert types use 30-second per-type cooldowns and a 6-second banner. Sources: `engine/safety.py`, `results/task8_cvs_operating_points.json`. Teaching text paraphrases [SAGES 2020 guidance](https://www.sages.org/publications/guidelines/safe-cholecystectomy-multi-society-practice-guideline/) with its expert-opinion scope; models do not establish safety.

The required caption says “trained by us on SLAM (4,097 clips, 24 training patients)”. More precisely, 4,097 is the total; training uses 3,198 clips/24 patients, VAL 369/5 and TEST 530/5. Partner patient-disjoint splits replace overlapping public CSV splits. Sources: `models/slam_head/full/report.md`, `split_audit.json`.

## Measured results

The complete sourced slide table, including precision/recall and caveats, is [results/final_numbers.md](results/final_numbers.md).

| Measurement | Result | Saved source |
|---|---|---|
| Case09/07 teaching throughput | 4.949 / 4.950 Hz | `results/task8_live_results.json` |
| Same runs median frame-to-overlay latency | 100.97 / 102.08 ms | `results/task8_live_results.json` |
| Same runs phase accuracy | 35.74% / 18.01% | `results/task8_live_results.json` |
| Case09 presence macro-F1, common six tools | RDV 0.5677 / detector 0.5452 | `results/task8_presence_results.json` |
| Case07 presence macro-F1, common six tools | RDV 0.6835 / detector 0.6732 | `results/task8_presence_results.json` |
| Fused clipper FP annotated seconds | 0 on both; recall loss remains | `results/task8_presence_results.json` |
| First review Case09/07 | 67.76 / 66.56 s; GT clipper 68 / 66 s | `results/task8_live_results.json` |
| Detector held-out AP50 / AP50:95 | 58.49% / 29.02% | `results/task5_test_metrics.json` |
| CVS TEST mean AP / mean BACC | 65.18% / 76.48% at Task7 possible cutoffs | `results/task7_test_metrics.json` |
| CVS confirm VAL precision / recall | 74.19% / 27.06% | `results/task8_cvs_operating_points.json` |
| CVS TEST old possible -> confirm precision | 24.01% -> 58.02%; recall 84.56% -> 34.56% | `results/task8_cvs_operating_points.json` |
| Partner full SLAM TEST accuracy / macro-F1 | 81.70% / 0.6924; zero-shot 63.21% / 0.4725 | `models/slam_head/full/metrics.json` |
| Selective VAL at tau0.60 | 254/369 shown; 235/254 correct (92.52%) | `results/task8_slam_selective_validation.json` |
| Actual other-procedure demo | All277 clips: head accuracy76.53%, present-six F1 0.4876; zero-shot56.32%, 0.2823 | `results/task8_other_results.json` |

Latency includes warm-up/JPEG overlay, with asynchronous general output. Presence holds the latest past row at 1 Hz GT; absent classes score zero F1. Zero observed FP on two segments is not a guaranteed false-positive rate. Detector test covers one video/176 annotated frames; see the full table for scope.

## Limitations and integrity

Case13 was in Rendezvous training: parity/diagnostics only. Task4 audited Case07/09 as absent from the released RDV training set. Our M2CAI data map to Cholec80 IDs67–76, excluding demo07/09/13; M2CAI test v07 means Cholec80 video73. Sources: `results/task4_report.md`, `results/task5_report.md`. General pretraining overlap remains uncertain.

CVS is validated on Endoscapes only, with majority labels from three raters. Task7 selected the variant/cutoffs on VAL and scored TEST once. Task8 selects confirm on saved VAL scores then rereads saved TEST predictions, without new inference or TEST selection. The released author checkpoint was itself VAL-selected, so VAL reuse is a limitation. Confirm recall is low and false confirmations remain possible. None of the final v5 runs jointly confirmed CVS; no CVS-seen preview was fabricated. Individual green items do not mean joint CVS.

The full head matches metadata and the later VAL handoff digest. Older partner metrics.json has a different unexplained frozen_sha256; full-test numbers are attributed, not an independent local reproduction. The local demo independently evaluates exactly the first30 re-encoded frames shown from all277 requested clips. It has only two patients, Needle183/277 dominates and HookCut is absent. It does not establish universal unseen-procedure generalization. Sources: `results/task8_other_results.json`, `models/slam_head/full/report.md`.

Tau0.60 initially used the requested missing-VAL fallback. During packaging, the complete validation handoff was discovered and audited: the unchanged threshold maximizes supplied-grid coverage at >=92% shown accuracy, using VAL only. Stability is additional live gating, not measured in the independent-clip table. Softmax scores are uncalibrated. Full-head features are FP32 normalized and consumed directly; the pilot additionally renormalized in float64. Sources: `results/task8_slam_selective_validation.json`, `results/task8_full_head.json`.

Phase accuracy is poor and reported directly: mid-case initialization starts at Preparation, recognition errors cause premature forward transitions, and next-step text follows standard phase order. No tuning on07/09. Fusion loses positives. Descriptions do not establish true anatomy, intent or safety. Medical review of `results/safety_messages_for_review.csv` remains outstanding.

## Evaluation, layout and licenses

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/evaluate_cvs.py --help
.\.venv\Scripts\python.exe scripts/evaluate_live.py --help
.\.venv\Scripts\python.exe scripts/evaluate_presence.py --help
```

Evaluation requires separately obtained logs/annotations and the prepared segment manifest. Patient data/labels are not bundled. Tests use synthetic inputs and a saved label-parity fixture; tokenizer tests require the downloader's verified assets. Fresh-install commands, timing and cache reuse are in `results/task8_fresh_install.json` and the Task8 report.

For detector training reproduction, obtain the Stanford M2CAI archive listed in [the notices](docs/THIRD_PARTY_NOTICES.md) and place it at `data/m2cai16_tool_locations/m2cai16-tool-locations.zip`. Run `scripts/download_weights.py --include-base` to fetch the checked initializer at `data/weights/detector_base/yolov8s.pt`. The historical trainer reads that initializer from `models/detector/pretrained/yolov8s.pt`.

```powershell
.\.venv\Scripts\python.exe scripts/task5_prepare_data.py
.\.venv\Scripts\python.exe scripts/task5_train.py train
```

The archived training program also provides `select` and `test` stages. To reproduce selection, use a separate checkout and move aside its bundled detector before `select`. The script writes the trained detector and its configuration. See the [detector model card](models/detector/MODEL_CARD.md) and [Task5 report](results/task5_report.md) for the original splits, selection and test records.

`engine/`, `configs/`, `docs/`, `teaching/`, `tests/`, user-facing `scripts/` and small `models/` form the source. Datasets, videos, external weights, runs, archives and caches are excluded. Scratch files are preserved under `archive/`; relocations are recorded in `results/task8_cleanup_moves.json` and `task8_asset_moves.json`. Historical acquisition/training programs remain archived locally.

[Licenses and citations](docs/THIRD_PARTY_NOTICES.md) covers all requested datasets/models and distinguishes missing, differing or checkpoint-specific terms. No blanket relicense or additional upstream rights is claimed.

## Fresh-install evidence

A new venv without system-site-packages successfully installed the pinned engine requirements. Previously downloaded official CUDA wheels and SHA-verified model caches were reused; this tests isolated installation and runtime, not new external-weight transfer. One full pytest invocation produced87 passes and one stale legacy alert-identifier assertion; after updating that contract for Task8, only that failed case was rerun and passed. The20-second all-module headless demo completed at4.750Hz with median95.03ms frame-to-overlay latency; health and teaching pause endpoints succeeded. Total installation plus verification elapsed1025.0s. Sources: `results/task8_fresh_install.json`, `results/task8_fresh_verification.json`; exact installed dependency closure: `requirements-lock-fresh.txt`.

## Task9: Earlier Chinese web application snapshot

The Task9 snapshot had three tabs and used port 8765. The current web workstation is described above and uses port 8766. Both versions launch local analysis for a new upload, process one job at a time, and keep uploaded videos and results under `runs/`. Model initialization can take several seconds.

The quiz is credited to our medical student. Original answers/explanations are unchanged, with an adjacent original_task9 JSON backup. Chinese presentation translates their meaning; the JSON retains the exact original English. AI comparison uses the existing single TEST prediction CSV by image name, at0.44; no new TEST inference. Partner display evidence: tau0.60 shows254/369 VAL clips (68.8%),235/254 correct among shown (92.5%); source models/slam_head/full/validation/slam_val_thresholds.json.

Current phases are rule-based estimates checked against Cholec80 phase labels on two videos in Task8. The Task9 revisions were made AFTER seeing07/09 phase/alert results, so this is not held-out phase evaluation. Enter clipping after2s fused presence; retain it until a detected duct cut is followed by off-bed dissection, or30s without clipper/scissors plus off-bed dissection. Unrecognized neck/duct context can still delay Calot recognition. Phase labels explicitly say estimated; the final phase is Gallbladder retraction (removal).

ANTICIPATORY and CRITICAL have configurable per-case limits;3s pending windows merge nearby triggers causally, retaining the highest level. This deliberately delays emission and never uses future frames. Missing criteria refresh at emission; current joint CVS evidence can cancel a pending insufficient-evidence alert. SEQUENCE remains a recognition prompt, not a violation. Teaching safety summaries list suppressed candidate onsets and30s recurring candidates, with times/reasons; live hides that detail. Fatigue-policy agreement from the medical student remains pending, while the exact supplied clinical wording is implemented. configs/rules.yaml controls these settings.

At the user's explicit request, further validation, v6 full runs, fresh-app rechecks and screen recording were stopped. Task8 performance/media above are historical; no post-revision accuracy or latency is claimed. The already completed Task9 app upload produced1325rows at4.867743Hz and118.884563ms median delay, before the final rule revisions; source results/task9_app_e2e.json. Existing app tests and rule checks are recorded in the Task9 report, with failures/shortcuts. See docs/RECORDING_GUIDE_ZH.md for user-led recording instructions.
