# Task8 — final features and submission package

Generated 2026-11-28T14:23:45.548392+00:00 (UTC). Requested Part0.1–0.6 was completed before packaging A–G. No retraining or new Endoscapes TEST neural inference occurred. All prior Task1–7 reports were read; original outputs are preserved through explicit archive moves.

## Main deliveries

| Delivery | Absolute path | Verified detail |
|---|---|---|
| English report | C:\Users\22091\Desktop\surgassist_v6\surgassist\results\task8_report.md | This document; delivered alongside the source snapshot |
| Slide numbers | C:\Users\22091\Desktop\surgassist_v6\surgassist\results\final_numbers.md | 35 sourced headline rows with caveats |
| Committed source ZIP | C:\Users\22091\Desktop\surgassist_source.zip | 21,301,420 bytes;154 committed files; all ZIP CRCs passed |
| Before/after reel | C:/Users/22091/Desktop/surgassist_before_after.mp4 | 90.0s;1920x1080;25fps;65,857,003bytes |
| Highlights | C:/Users/22091/Desktop/surgassist_demo_highlights.mp4 | 150.0s;1920x1080;25fps;138,937,080bytes |
| Fresh-install directory | C:\Users\22091\Desktop\surgassist_fresh_test | Independent venv, verified external weights, copied clip and smoke outputs |
| Every Task8 artifact path | C:\Users\22091\Desktop\surgassist_v6\surgassist\results\task8_artifacts.csv | CSV inventory, including current run outputs, downloaded clips, archives and logs |

Local first commit: `c59b8b6f907fd0b1996ed07b77c5b1052ad21c1d`. No push. Source ZIP SHA256: `0951898be80e8e8234d6a81d7b8b6a78a72c8e315c05bd2f34847b0461ccb874`. The ZIP exactly matches `git ls-tree` for this commit, and contains no patient images/videos, datasets, external checkpoints, venv, runs or archives. Only our22,501,098-byte detector and small SLAM heads ship. The report, archive identity manifest and final verification were generated after `git archive` and intentionally delivered alongside the committed source; see [task8_submission.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task8_submission.json>). A newly reappeared untracked webapp/, scripts/mock_app.py and future prompt09 were preserved outside this Task8 source snapshot. Final source audit excluded the concurrent mock API from the index (working file retained), amended only our own unpushed first commit and preserved the earlier ZIP under archive/task8_pre_final_source.zip.

## Part0.1 — full head and selective display

Full head `7f88f9bb778582300b695dc11870eb2322838b1604df61a93542110c1bae5c37` matches metadata and the later complete per-row VAL handoff. Class order and7x768 weights/7bias are checked. Partner formula parity maximum difference=0.0; actual strict GPU model check passed. Same trailing1.2s/30frames at25fps ->16 uniform RGB224 bicubic frames, mean/std0.5, temporal-mean pooled768d FP32 L2 features. Full-head logits consume that FP32 normalized vector directly; the earlier pilot double-renormalized in float64. Pilot support is retained. Sources: [task8_full_head.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task8_full_head.json>), models/slam_head/full/metadata.json, engine/modules_general.py.

Initial Part0 inspection used the requested missing-VAL fallback tau0.60. During packaging the additional validation/ handoff was discovered; all369 saved VAL predictions/5patients were audited and the head digest verified. On the supplied candidate grid, maximize coverage subject to shown accuracy>=92%: tau remains0.60, showing254/369 clips (68.83%),235 correct (92.52%). No TEST/demo selection or inference rerun. Stability remains a separate additional live gate, raw predictions/probabilities remain logged. Source: [task8_slam_selective_validation.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task8_slam_selective_validation.json>). The required training caption is present;4097 means TOTAL clips,3198train/24patients,369VAL/5,530TEST/5.

Partner full/test metrics are attributed, not claimed as a new local test pass. metrics.json contains unexplained frozen_sha256580028... whereas export metadata/head/VAL handoff consistently match7f88.... The local277-clip results below were independently measured on the actual displayed inputs. No original partner feature-parity tensor assets were supplied; the handoff describes four CPU rechecks but their original validation videos were not downloaded here.

## Part0.2 — CVS joint operating points

| Split/point | Threshold | TP/FP/FN/TN | Precision | Recall |
|---|---|---|---|---|
| val_confirm | 0.44 common | 46/16/124/2144 | 0.741935 | 0.270588 |
| test_task7_possible | Task7 per-criterion possible | 115/364/21/1299 | 0.240084 | 0.845588 |
| test_confirm | 0.44 common | 47/34/89/1629 | 0.580247 | 0.345588 |

Confirm maximizes joint VAL F0.5 over0.05..0.95 step0.01 (ties: precision then higher cutoff), using majority labels of3raters. VALF0.5=0.550239. Possible remains C1=0.0909372940659523/C2=0.020805126056075096/C3=0.04226354509592056, DISPLAY ONLY. All safety uses joint common confirm. TEST numbers reread the one saved Task7 prediction pass; no new TEST inference/choice. False confirmations remain and recall decreases substantially. Task7 author-checkpoint/validation reuse limits independence. Sources: results/task8_cvs_operating_points.json, configs/cvs.yaml, results/task7_single_test_execution.json.

## Part0.3 — understanding and safety

engine/safety.py implements forward-only standard phases except Calot<->Clipping re-dissection, past-only phase/next-step text, three standard-worded checklist rows,60s per-criterion evidence and2s display hysteresis. Independent per-criterion maxima cannot jointly confirm CVS; only a simultaneous scoring step can request the actual documentation JPEG. ANTICIPATORY/CRITICAL/SEQUENCE/OK have30s per-type cooldowns and6s non-pausing banners. Teaching adds scores, reasons, SAGES paraphrases and past evidence; live hides scores/cards and rejects pause requests. Configured file default is teaching, camera default live.

Positive documentation, separate-maxima rejection, future-input rejection, phase order, re-dissection, next-step text, all alert types/cooldowns and both modes are covered by tests/test_safety.py. No actual final run reached joint confirm, so conditional overlay_preview_v5_cvs.jpg and real-run documentation JPEGs are absent rather than fabricated. Full templates and actual messages: C:\Users\22091\Desktop\surgassist_v6\surgassist\results\safety_messages_for_review.csv. Medical-student wording review remains external/outstanding. Guideline source: [SAGES2020 multi-society guideline](https://www.sages.org/publications/guidelines/safe-cholecystectomy-multi-society-practice-guideline/); momentary pause before clipping/dividing ductal/arterial structures and alternative/bail-out when CVS/anatomy remain uncertain are expert-opinion teaching paraphrases, not automated instructions.

## Part0.4 — all requested other-procedure clips

Downloaded ONLY192.rar and376.rar from the requested SLAM Figshare file IDs51426560/51426515, plus small official metadata/label CSVs. Published MD5 and saved SHA256 passed. Existing Windows tar3.8.9 safely extracted the archives; no7-Zip installation. Patient192=hernia repair,376=gastric stromal tumor resection are partner-disjoint TEST patients. Procedure mapping is inferred from exact published Table3 count vectors, not direct patient metadata;32/34 map and2remain unknown in the full partner cohort.

All277 clips (202+75), first30frames each at25fps, in file order grouped by patient, with title/end cards:8460frames/338.4s. All277 real-speed jobs completed. Actual head accuracy=0.765343, macro-F1 over6present classes=0.487635; zero-shot=0.563177/0.282333. Seven-class F1 including absent HookCut=0.417973/0.241999. Needle183/277; two patients only. Local re-encoded display inputs differ from the partner cached-feature cohort, so exact partner score parity is not claimed. All raw errors remain visible next to TRUE; selective stable display is separate. Completed-result clip ID/end time is shown separately from current footage/label, preventing future or mismatched attribution. Source: results/task8_other_results.json, data/demo_clips/other_procedures.json, runs/other_procedures_v5/.

## Part0.5 — final live runs and inspection

| Run | Real-speed Hz | Median/P95 ms | Phase frame accuracy | Joint confirmations |
|---|---|---|---|---|
| demo_case09_v5 | 4.948561 | 100.975/175.037 | 0.357353 | 0 |
| demo_case07_v5 | 4.950021 | 102.077/175.429 | 0.180111 | 0 |
| demo_case09_live_v5 | 4.897131 | 99.677/175.192 | 0.356618 | 0 |

Actual all-module logs: source-clock playback, no playback slow-down. Latency includes arrival through final overlay JPEG, warm-up included; async general is the last completed window and has separately logged input time. Readability-only full-video rerenders used the SAME logs after moving original renders to archive/task8_layout_v1; no model/rule rerun and no revised latency claim. Three complete full H264 overlays retained. Actual teaching/live/other previews and reel/highlight frames were visually inspected; header/banner overlap, wrapping and checkmark glyph were corrected. Evidence: results/task8_preview_inspection.json, task8_highlight_inspection.json, task8_layout_render_complete.json.

| Run | ANTICIPATORY times(s) | CRITICAL times(s) | GT first clipper / clipping phase(s) | General display coverage |
|---|---|---|---|---|
| demo_case09_v5 | 67.76, 121.96, 179.16 | 131.36, 180.16, 222.96 | 68.0 / 60.0 | 0.365314 |
| demo_case07_v5 | 66.56, 108.96, 155.16, 204.76 | 67.16, 97.16, 127.16, 157.16, 187.16, 232.76 | 66.0 / 60.0 | 0.487465 |
| demo_case09_live_v5 | 67.96, 121.76, 179.16 | 131.36, 180.16, 222.96 | 68.0 / 60.0 | 0.365314 |

No SEQUENCE or OK event occurred in these actual runs; their behavior is contract-tested with controlled model outputs, not presented as observed clinical events. Complete action distributions, all alert evidence and confusion matrices are in results/task8_live_results.json.

| Run/phase | Frame recall | GT support |
|---|---|---|
| demo_case09_v5 / Preparation | absent | 0 |
| demo_case09_v5 / Calot triangle dissection | 0.000000 | 1500 |
| demo_case09_v5 / Clipping and cutting | 0.369231 | 4550 |
| demo_case09_v5 / Gallbladder dissection | 1.000000 | 750 |
| demo_case09_v5 / Packaging | absent | 0 |
| demo_case09_v5 / Cleaning/coagulation | absent | 0 |
| demo_case09_v5 / Retraction | absent | 0 |
| demo_case07_v5 / Preparation | absent | 0 |
| demo_case07_v5 / Calot triangle dissection | 0.900667 | 1500 |
| demo_case07_v5 / Clipping and cutting | 0.012969 | 7325 |
| demo_case07_v5 / Gallbladder dissection | 1.000000 | 175 |
| demo_case07_v5 / Packaging | absent | 0 |
| demo_case07_v5 / Cleaning/coagulation | absent | 0 |
| demo_case07_v5 / Retraction | absent | 0 |
| demo_case09_live_v5 / Preparation | absent | 0 |
| demo_case09_live_v5 / Calot triangle dissection | 0.000000 | 1500 |
| demo_case09_live_v5 / Clipping and cutting | 0.368132 | 4550 |
| demo_case09_live_v5 / Gallbladder dissection | 1.000000 | 750 |
| demo_case09_live_v5 / Packaging | absent | 0 |
| demo_case09_live_v5 / Cleaning/coagulation | absent | 0 |
| demo_case09_live_v5 / Retraction | absent | 0 |

Phase accuracy is weak: mid-case start begins Preparation with no unseen prehistory, and recognition mistakes trigger coarse forward rules. Results were not used to tune rules. Latest-past log/frame alignment is used, distinct from exact browser availability; end-to-end latency is separately measured. Current presence/fusion metrics are from saved v5 logs only in results/task8_presence_results.json; fusion removes observed FP seconds but costs recall.

## Part0.6 — before/after reel

Desktop90s reel uses actual logged outputs. Case13 seconds50–80 are a new90s RDV+detector diagnostic (training-seen); the raw RDV clipper evidence is sometimes secondary, not top1. Fusion retains temporal lag/misses; no universal correction claim. Case09 review comparison uses stored customV2/V3 runs (first131.36s/67.96s), not a literal untouched-model default. CVS panels compare the same saved Task7 probabilities at old custom cutoffs vs0.44 confirm. Other-procedure panels use first actual completed predictions and TRUE without accuracy selection. Under the requested “Off-the-shelf” headings, these custom-baseline caveats are explicitly displayed. No future row was used. Source/time/rate manifest: results/task8_before_after.json. First attempt started before any completed other clip and failed; partial output/log preserved under archive/task8_reel_attempt1, then retried from actual first completion3.76s.

| Reel part | Manifest source | Input interval / speed |
|---|---|---|
| 1. Instrument specificity and its trade-offs | switch | {"start": 50.0, "end": 80.0, "speed": 2.0, "seconds": 15.0, "output_start_sec": 2.0, "output_end_sec": 17.0, "title_card_seconds": 2, "method": "past-row replay; no new inference"} |
| 2. Review timing: earlier RDV rule vs fused presence | case09 | {"start": 60.0, "end": 135.0, "speed": 3.0, "seconds": 25.0, "output_start_sec": 19.0, "output_end_sec": 44.0, "title_card_seconds": 2, "method": "past-row replay; no new inference"} |
| 3. CVS operating point: precision / recall trade-off | case09 | {"start": 61.0, "end": 77.0, "speed": 1.0, "seconds": 16.0, "output_start_sec": 46.0, "output_end_sec": 62.0, "title_card_seconds": 2, "method": "past-row replay; no new inference"} |
| 4. Other procedures: zero-shot vs trained head | other | {"start": 3.76, "end": 29.759999999999998, "speed": 1.0, "seconds": 26.0, "output_start_sec": 64.0, "output_end_sec": 90.0, "title_card_seconds": 2, "method": "past-row replay; no new inference"} |

## A — clean layout and preservation

213 archival move records are in results/task8_cleanup_moves.json; large asset moves are separately in task8_asset_moves.json. No project artifact was deleted. Task-specific scripts are under archive/task8_legacy/scripts, scratch logs under archive/logs, old source clones under archive/task8_legacy/third_party, obsolete plan/app/schema/task directories under archive/task8_legacy. Historical reports retain original path spellings; relocation manifests resolve them. New future-task/user files were left alone. Licensed minimal model runtime sources now live under engine/vendor; externally downloaded weights under data/weights; FFmpeg under data/tools. Own detector/head files remain in models. Text teaching tables and a small saved label-parity fixture ship; patient quiz images stay local and are excluded from source.

Retired acquisition-only test files and original legacy test bodies were archived with their programs; current application tests retain preprocessing, causality, parser, detector, pause, CVS, general and safety contracts. The failed legacy alert-identifier test was updated to the intended Task8 contract while retaining its fusion and box assertions. There was no removal of a failing model behavior.

## B–D — dependencies, weights, command and documentation

requirements.txt pins engine dependencies from the working venv; requirements-dev.txt adds pytest. README gives the separate official CUDA torch/torchvision installation line. requirements-lock-fresh.txt additionally captures the exact installed closure after successful isolation. Necessary legacy SurgCLIP source is installed editable from the bundled relative package, with transformer compatibility and strict state coverage adapters in engine/modules_general.py. The released position_ids warning is followed by verification of that deterministic buffer and a full strict load; meshgrid warning is upstream/deprecation only. Neither produced the old unrelated native metrics-stack crash.

| Expected path | Official URL | SHA256 | Scope |
|---|---|---|---|
| C:\Users\22091\Desktop\surgassist_v6\surgassist\data\weights\rendezvous\cholect50_challenge.pth | https://s3.unistra.fr/camma_public/github/rendezvous/rendezvous_l8_cholect50_challenge_k0_batchnorm_lowres.pth | 95a203caea3c6c8d845e98d6f90c647bcd33f2fc3349ae0c917088b9fe841e87 | external inference asset |
| C:\Users\22091\Desktop\surgassist_v6\surgassist\data\weights\swincvs\SwinCVS_frozen_ENDP_sd5_bestMAP.pt | https://huggingface.co/supremekhadka/SwinCVS/resolve/main/SwinCVS_frozen_ENDP_sd5_bestMAP.pt | 970a63a60dde533c7632659e19c426a69bf87aca6b3ff507861fff5daad8ad52 | external inference asset |
| C:\Users\22091\Desktop\surgassist_v6\surgassist\data\weights\surgclip\SurgCLIP-B.pth | https://huggingface.co/aleperez24/SurgCLIP/resolve/main/surgclip_beta.pth | a6d33c4550f5876bd5494bc1fc7513b0fec9b61a4c82faf3fa9722845008bcf6 | external inference asset |
| C:\Users\22091\Desktop\surgassist_v6\surgassist\data\weights\surgclip\bert-base-uncased\vocab.txt | https://huggingface.co/bert-base-uncased/resolve/main/vocab.txt | 07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3 | external inference asset |
| C:\Users\22091\Desktop\surgassist_v6\surgassist\data\weights\surgclip\bert-base-uncased\tokenizer_config.json | https://huggingface.co/bert-base-uncased/resolve/main/tokenizer_config.json | a025160ef0431f1a392f6f050c1310f4c5d9fb6f275932dbccba73c4d214bf10 | external inference asset |
| C:\Users\22091\Desktop\surgassist_v6\surgassist\data\weights\surgclip\bert-base-uncased\tokenizer.json | https://huggingface.co/bert-base-uncased/resolve/main/tokenizer.json | ce64fce797c24f68df90b40a3f74f579b336a493db14bd583fd520ea0d8c9a98 | external inference asset |
| C:\Users\22091\Desktop\surgassist_v6\surgassist\data\weights\detector_base\yolov8s.pt | https://huggingface.co/Ultralytics/YOLOv8/resolve/main/yolov8s.pt | 268e5bb54c640c96c3510224833bc2eeacab4135c6deb41502156e39986b562d | optional training base |

| Shipped model | SHA256 |
|---|---|
| C:\Users\22091\Desktop\surgassist_v6\surgassist\models\detector\surgassist_yolo.pt | cc047ac8b18b8db2a3390e35b3789b42c84db3f45b83fba11ea6b18ac9f47a60 |
| C:\Users\22091\Desktop\surgassist_v6\surgassist\models\slam_head\full\head.npz | 7f88f9bb778582300b695dc11870eb2322838b1604df61a93542110c1bae5c37 |
| C:\Users\22091\Desktop\surgassist_v6\surgassist\models\slam_head\pilot\linear_head.npz | 18f8491032684c9274149e46cdecf996e7ae883d4b8f2024c52c2ab0a41dd8be |

One command: scripts/run_demo.ps1 (forwards args) or python -m engine.demo --video PATH / --camera N. All modules, show default, local server and output URL; --max-seconds/--no-show support fresh verification. Default prepared09clip only when present. Source contains no patient footage. Full overlay rendering has an optional H264/FFmpeg path and OpenCV fallback. README describes architecture/ownership, sourced results, scopes, training overlap and failure modes. docs/THIRD_PARTY_NOTICES.md checks all requested datasets/models plus tokenizer: CAMMA dataset and RDV/SwinCVS code CC BY-NC-SA4.0; SLAM Figshare CC BY4.0; Ultralytics AGPL3.0; Microsoft Swin MIT. SurgCLIP package MIT metadata is distinguished from datasetCCBYNCSA and a checkpoint page without explicit terms. Stanford added-location annotations have no explicit license found, recorded rather than guessed. Endoscapes PhysioNet distribution has different restricted terms from the CAMMA direct release used here. Original license/header copies retained. Raw GitHub local transfer failed, then official GitHub contents API retrieved license texts; all attempts recorded in docs/license_source_checks.json.

## E — isolated fresh installation and verification

Fresh root: `C:\Users\22091\Desktop\surgassist_fresh_test`. Created ordinary venv, include-system-site-packages=false. Major imported packages resolve inside this venv; editable SurgCLIP resolves to its own copied source. Previously downloaded official CUDA wheels were SHA-checked and installed, and six external assets were copied from verified local cache with hashes checked before/after. This avoids re-downloading gigabytes; it is explicitly not a new network weight-transfer test. Remaining dependency installation used pip normally. Total installation+verification elapsed=1024.992s (17.08min).

| Step | Return code | Seconds | Current log path |
|---|---|---|---|
| venv | 0 | 2.765 | C:\Users\22091\Desktop\surgassist_v6\surgassist\archive\logs\task8_fresh_venv_log.txt |
| cuda | 0 | 212.377 | C:\Users\22091\Desktop\surgassist_v6\surgassist\archive\logs\task8_fresh_cuda_log.txt |
| requirements | 0 | 686.076 | C:\Users\22091\Desktop\surgassist_v6\surgassist\archive\logs\task8_fresh_requirements_log.txt |
| weights | 0 | 2.322 | C:\Users\22091\Desktop\surgassist_v6\surgassist\archive\logs\task8_fresh_weights_log.txt |
| isolation | 0 | 6.058 | C:\Users\22091\Desktop\surgassist_v6\surgassist\archive\logs\task8_fresh_isolation_log.txt |
| pytest | 1 | 12.681 | C:\Users\22091\Desktop\surgassist_v6\surgassist\archive\logs\task8_fresh_pytest_log.txt |
| pytest_failed_contract_only | 0 | 0.464 | C:\Users\22091\Desktop\surgassist_v6\surgassist\archive\logs\task8_fresh_pytest_failed_only_log.txt |
| 20s_demo | 0 | 30.113 | C:\Users\22091\Desktop\surgassist_v6\surgassist\archive\logs\task8_fresh_demo_log.txt |

One FULL pytest invocation:87passed/1failed in11.54s. The one failure asserted legacy clip_review_v3/fallback identifiers despite the requested replacement safety_task8/ANTICIPATORY. Updated the assertion to check the new alert, missing-CVS evidence and existing fusion/box behavior; ONLY that test reran:1passed in0.12s. No full-suite repeat. Failure/continuation logs preserved. Fresh20s headless all-module run succeeded, actual rate4.749925Hz, median95.033ms; error=null. HTTP health and teaching pause?t=5 both succeeded during playback. Original full/test installation had no dependency failure. Sources: results/task8_fresh_install.json and task8_fresh_verification.json. The independent fresh venv remains available.

## F — submission footage and source archive

| Highlight title | Absolute source overlay | Start(s) | Duration(s) | Title(s) |
|---|---|---|---|---|
| 1. Live instruments and actions | C:\Users\22091\Desktop\surgassist_v6\surgassist\runs\demo_case09_v5\overlay.mp4 | 0 | 30 | 2 |
| 2. Clip review prompt | C:\Users\22091\Desktop\surgassist_v6\surgassist\runs\demo_case09_v5\overlay.mp4 | 57.760000000000005 | 28 | 2 |
| 3. Safety view (CVS) | C:\Users\22091\Desktop\surgassist_v6\surgassist\runs\demo_case09_v5\overlay.mp4 | 55.0 | 25 | 2 |
| 4. General action | C:\Users\22091\Desktop\surgassist_v6\surgassist\runs\demo_case09_v5\overlay.mp4 | 4.0 | 25 | 2 |
| 5. Beyond gallbladder surgery | C:\Users\22091\Desktop\surgassist_v6\surgassist\runs\other_procedures_v5\overlay.mp4 | 3.76 | 20 | 2 |
| 6. Live OR mode | C:\Users\22091\Desktop\surgassist_v6\surgassist\runs\demo_case09_live_v5\overlay.mp4 | 63 | 10 | 2 |

Highlight selection uses event/display timing, never correctness. Part2 includes10s before first review. Part3 includes the real59.16s checklist change, not joint CVS confirmation. Part4 starts around the first actual general display. Part5 includes raw mismatches. Part6 masks model scores/cards. H264,1080p,25fps,3750frames/150s. Reel2250frames/90s. Both last frames decoded; actual samples were looked at. SHA256s and source times: results/task8_highlights.json, task8_before_after.json, task8_final_verification.json. The committed source ZIP identity/size/count is given in Main deliveries above; generated with git archive and ZIP-CRC checked. No push was performed.

## G — artifact locations, remaining limits and shortcuts

Full artifact paths are in C:\Users\22091\Desktop\surgassist_v6\surgassist\results\task8_artifacts.csv. Key folders/files below are current absolute locations. The report/CSV are standalone post-archive handoffs, not silently added to the committed ZIP. Source-only packaging and cache reuse are explicit. Conditional CVS-seen media is absent because the event never occurred. Phase quality, low CVS recall, fused misses, limited patients and unexplained older partner digest remain substantive limitations; no clinical safety claim.

| Artifact group | Absolute location |
|---|---|
| README and citations | C:\Users\22091\Desktop\surgassist_v6\surgassist\README.md ; C:\Users\22091\Desktop\surgassist_v6\surgassist\docs\THIRD_PARTY_NOTICES.md |
| All numerical headlines | C:\Users\22091\Desktop\surgassist_v6\surgassist\results\final_numbers.md |
| Safety message review | C:\Users\22091\Desktop\surgassist_v6\surgassist\results\safety_messages_for_review.csv |
| Teaching preview | C:\Users\22091\Desktop\surgassist_v6\surgassist\results\overlay_preview_v5_teaching.jpg |
| Live preview | C:\Users\22091\Desktop\surgassist_v6\surgassist\results\overlay_preview_v5_live.jpg |
| Other-procedure preview | C:\Users\22091\Desktop\surgassist_v6\surgassist\results\overlay_preview_other.jpg |
| Final runs with overlays/logs/summaries | C:\Users\22091\Desktop\surgassist_v6\surgassist\runs\demo_case09_v5 ; C:\Users\22091\Desktop\surgassist_v6\surgassist\runs\demo_case07_v5 ; C:\Users\22091\Desktop\surgassist_v6\surgassist\runs\demo_case09_live_v5 |
| Other-procedure run | C:\Users\22091\Desktop\surgassist_v6\surgassist\runs\other_procedures_v5 |
| Full/pilot head | C:\Users\22091\Desktop\surgassist_v6\surgassist\models\slam_head\full ; C:\Users\22091\Desktop\surgassist_v6\surgassist\models\slam_head\pilot |
| Own detector | C:\Users\22091\Desktop\surgassist_v6\surgassist\models\detector\surgassist_yolo.pt |
| External weights/tokenizer | C:\Users\22091\Desktop\surgassist_v6\surgassist\data\weights |
| Downloaded SLAM archives | C:\Users\22091\Desktop\surgassist_v6\surgassist\data\slam\rar\192.rar ; C:\Users\22091\Desktop\surgassist_v6\surgassist\data\slam\rar\376.rar |
| Extracted requested source clips | C:\Users\22091\Desktop\surgassist_v6\surgassist\data\slam\extracted |
| Prepared other-procedure video/manifest | C:\Users\22091\Desktop\surgassist_v6\surgassist\data\demo_clips\other_procedures.mp4 ; C:\Users\22091\Desktop\surgassist_v6\surgassist\data\demo_clips\other_procedures.json |
| Preserved scratch/helpers/logs | C:\Users\22091\Desktop\surgassist_v6\surgassist\archive\task8_legacy\scripts ; C:\Users\22091\Desktop\surgassist_v6\surgassist\archive\logs |
| Packaging identity / final checks | C:\Users\22091\Desktop\surgassist_v6\surgassist\results\task8_submission.json ; C:\Users\22091\Desktop\surgassist_v6\surgassist\results\task8_final_verification.json |

| Original Cholec80 video | Absolute location | Bytes |
|---|---|---|
| 07 | C:\Users\22091\Desktop\surgassist_v6\surgassist\data\cholec80_case07\videos\video07.mp4 | 2144408642 |
| 09 | C:\Users\22091\Desktop\surgassist_v6\surgassist\data\cholec80_case09\videos\video09.mp4 | 1078321451 |
| 13 | C:\Users\22091\Desktop\surgassist_v6\surgassist\data\cholec80_case13\videos\video13.mp4 | 249698363 |

Case03 remains USER-PAUSED, not completed: partial `C:\Users\22091\Desktop\surgassist_v6\surgassist\data\cholec80_case03\videos\tmp4shxqqs9`,1,375,731,712bytes; final video03.mp4 absent. Both original worker identities match the saved pause record and remain stopped. No resumption/download was performed. The three complete original videos07/09/13 remain at the paths above. This is distinct from the two new SLAM patient archives, which are complete.
