# Task 6 report — live general action layer

Task 7 was completed and its English report/path index verified before Task 6 was read. Task 6 parts A–E are complete: the official frozen SurgCLIP-B encoder, supplied pilot SLAM head and seven fixed zero-shot prompts now run alongside RDV, our detector and Task7 CVS. No head was retrained and neither demo selected a parameter.

Validation: **88 passed, 1 warning in 11.50s**; [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_verification.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_verification.json>). The unavailable full-export parity clips and other-procedure samples are explicitly recorded below.

## A. Official source, model assets and supplied head

Official [SurgLaVi repository](https://github.com/aperezr20/SurgLaVi), commit **37342198ec67ab87833a0c7add96072d06684a9d**, installed editable from [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/pyproject.toml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/pyproject.toml>). All 47 source/archive files were obtained from the official commit archive after Git transport problems. Archive: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/surglavi.zip](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/surglavi.zip>); 30,303,312 bytes, SHA256 `ba7216b36f11b9b29f508173ddb05ce398e9a007b08a645001086684243c7e55`. Exact archive URL: [https://codeload.github.com/aperezr20/SurgLaVi/zip/37342198ec67ab87833a0c7add96072d06684a9d](https://codeload.github.com/aperezr20/SurgLaVi/zip/37342198ec67ab87833a0c7add96072d06684a9d).

The [official model instructions](https://github.com/aperezr20/SurgLaVi/blob/37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/MODEL.md) and package download registry identify SurgCLIP-B as the SurgCLIP-beta checkpoint. No SurgLaVi video dataset was downloaded.

| Asset | Exact source | Bytes | SHA256 |
|---|---|---:|---|
| SurgCLIP-B | [Official weight URL](https://huggingface.co/aleperez24/SurgCLIP/resolve/main/surgclip_beta.pth) | 922,408,512 | `a6d33c4550f5876bd5494bc1fc7513b0fec9b61a4c82faf3fa9722845008bcf6` |
| vocab.txt | [Official tokenizer URL](https://huggingface.co/bert-base-uncased/resolve/main/vocab.txt) | 231,508 | `07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3` |
| tokenizer_config.json | [Official tokenizer URL](https://huggingface.co/bert-base-uncased/resolve/main/tokenizer_config.json) | 48 | `a025160ef0431f1a392f6f050c1310f4c5d9fb6f275932dbccba73c4d214bf10` |
| tokenizer.json | [Official tokenizer URL](https://huggingface.co/bert-base-uncased/resolve/main/tokenizer.json) | 466,062 | `ce64fce797c24f68df90b40a3f74f579b336a493db14bd583fd520ea0d8c9a98` |
| Supplied linear_head.npz | [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/slam_head/pilot/linear_head.npz](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/slam_head/pilot/linear_head.npz>) | 41,952 | `18f8491032684c9274149e46cdecf996e7ae883d4b8f2024c52c2ab0a41dd8be` |
| Supplied metrics.json | [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/slam_head/pilot/metrics.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/slam_head/pilot/metrics.json>) | 2,514 | `4e3de4ca176fe5956316b55a5a5aef0aaaff57f39a59581c785f380a31d8483b` |

Weights: [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/SurgCLIP-B.pth](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/SurgCLIP-B.pth>). Tokenizer folder: `C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/bert-base-uncased`. Download parts/logs remain in the artifact index. Existing CUDA was reused: `{'surgclip': '0.1.0', 'einops': '0.8.2', 'torch': '2.11.0+cu128', 'torchvision': '0.26.0+cu128', 'transformers': '4.57.6', 'timm': '1.0.14', 'numpy': '2.3.2'}`.

Head used: **pilot**, SHA256 `18f8491032684c9274149e46cdecf996e7ae883d4b8f2024c52c2ab0a41dd8be`. Only `models/slam_head/pilot/linear_head.npz` and `metrics.json` were supplied. The NPZ contains coefficients[7,768], intercept[7], and classes in this exact order: `['AbdominalEntry', 'HookCut', 'LocPanoView', 'Needle', 'PanoView', 'Suction', 'UseClipper']`. Full directory present: **False**. Every enabled live line, including warm-up, declares head and hashes.

The supplied metrics.json describes a small patient-disjoint pilot: 140 clips overall per task context; 28 validation clips from 5 patients are documented in the file. Its reported linear-head accuracy is 60.71%, macro-F1 0.55, versus zero-shot 42.86%/0.3824. These are the partner’s pilot results, not a fresh evaluation here or an estimate of demo accuracy. The export does not include a full training/split manifest to independently verify all provenance.

**Partner parity unavailable.** No partner feature vectors/parity clips were present, so cosine≥0.99 has not been established. Our internal real-GPU witness verifies strict checkpoint coverage, vocabulary 30522, pooled tensor [1, 16, 768], normalized feature [768], L2 norm 1.00000000, and independent head-formula difference 0. This is an implementation check, not partner parity. Evidence: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe.json>).

The official load function normally fetches a separate base-BERT initialization and then overwrites it with the released SurgCLIP state. We used the same surgclip.load("SurgCLIP-B") with local exact vocabulary and a temporary BERT constructor adapter, avoiding that redundant model download; then strict-loaded the entire released state. Its old deterministic position_ids buffer was verified equal to modern BERT’s [0..511] and registered persistent before the strict check. No randomly initialized parameter is left uncovered. Source files were not modified.

## B. Causal general module and JSON interface

Implementation: [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_general.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_general.py>), capture history [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/sources.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/sources.py>), scheduling [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/run_live.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/run_live.py>); schema: [C:/Users/22091/Desktop/surgassist_v6/surgassist/docs/interfaces.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/docs/interfaces.md>), section 9.

At approximately 1Hz, take published full-rate frames in (t−1.2,t], giving 30 actual frames at 25fps. Choose 16 with integer NumPy linspace, oldest first, matching VideoPreprocessor(num_frames=16,sample_type="uniform"). RGB bicubic resize224×224 and mean/std0.5 use the official preprocessing. Wait for a complete window; at least16 real frames are required. No centered disk loader or future frame is used.

The official TimeSformer returns pooled vision [B,T,768]. Temporal mean yields 768 dimensions; L2 normalize it and compute softmax(x @ coefficients.T + intercept) in the file’s class order. The task provides normalized768-d features but no partner extraction code or parity assets: temporal mean is the explicit reduction used here, not an independently verified partner implementation.

For zero-shot, encode the seven exact task prompts once, text-project them, then use model.get_sim(model.vision_proj(pooled), text_vectors), softmax over the seven classes. This preserves the default temperature1.0 in the partner API call specified by the task, rather than the learned-temperature model.forward convenience API. Native per-frame similarity averaging is retained. No learned-head score or demo result changes the prompts.

| Canonical class | Plain label | Exact fixed prompt |
|---|---|---|
| AbdominalEntry | Abdominal entry | An instrument enters the abdominal cavity in a laparoscopic video. |
| HookCut | Hook cutting | A laparoscopic hook cuts tissue. |
| LocPanoView | Local view | The laparoscopic camera surveys a local area. |
| Needle | Suturing (needle) | A surgical needle is used for laparoscopic suturing. |
| PanoView | Panoramic view | A broad panoramic view of the abdominal cavity is shown. |
| Suction | Suction | A suction instrument aspirates fluid from the surgical field. |
| UseClipper | Clip applying | A surgical clip applier places a clip. |

`general` includes action, label_plain, prob, all seven action_probs, zero_shot_action/probs, stable, stable_label_plain/stable_prob, head, t_scored, input_times, input_frame_count, window_start, inference_ms and hashes. StableLabel(3,5,3) receives one vote per completed inference, not per5Hz held row. Raw top-one and held stable-class probability remain separate. Warm-up values are null with head provenance.

A single worker runs general inference without synchronously blocking each specialist tick. Only one job can be in flight; there is no accumulating queue. Completed results appear at the next tick, and old completed results remain visible while a new one runs. t_scored is the input endpoint; result age is reported separately. GPU contention can still affect specialist latency. Worker errors propagate, including shutdown errors.

## C. Overlay and inspected preview

A compact GENERAL ACTION / any laparoscopic procedure block now sits between LIKELY GOAL and SAFETY VIEW. It shows stable plain label, that class’s current probability, "trained by us on SLAM (pilot/full)" and score time. Unstable state reads Stabilizing. The sidebar retains detector tags and all three CVS bars/cutoffs/history markers. Older runs without general retain the Task7 layout.

Actual inspected image: **[C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v4.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v4.jpg>)**, clip time 69.96s. Inspection: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_preview_inspection.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_preview_inspection.json>). An illustrative actual row was selected with stable general label, goal, CVS and clipper detection, preferring a general Clip applying label if available. This display selection is not an accuracy estimate; all seconds enter the consistency analysis. No synthetic inference values were inserted.

## D. Real-speed GPU runs and consistency checks

| Run | Steps | Specialist analysis Hz | E2E median ms | E2E P95 ms | General results emitted | General submitted |
|---|---:|---:|---:|---:|---:|---:|
| demo_case09_v4 | 1349 | 4.956 | 101.542 | 177.095 | 271 | 271 |
| demo_case07_v4 | 1770 | 4.914 | 99.759 | 175.526 | 359 | 359 |

| Run | Component | Calls | Median ms | P95 ms | Maximum ms |
|---|---|---:|---:|---:|---:|
| demo_case09_v4 | specialist | 1349 | 24.941 | 73.095 | 257.151 |
| demo_case09_v4 | rdv_network_preprocess | 1349 | 21.923 | 69.230 | 256.823 |
| demo_case09_v4 | boxes | 1349 | 2.214 | 5.223 | 9.112 |
| demo_case09_v4 | detector | 1349 | 8.016 | 14.436 | 174.231 |
| demo_case09_v4 | parse_rules | 1349 | 0.070 | 0.109 | 0.691 |
| demo_case09_v4 | overlay_jpeg | 1349 | 24.248 | 32.281 | 40.441 |
| demo_case09_v4 | general | 271 | 207.355 | 223.518 | 258.291 |
| demo_case09_v4 | general_result_age | 271 | 200.000 | 240.000 | 240.000 |
| demo_case09_v4 | cvs | 268 | 73.428 | 83.126 | 400.757 |
| demo_case07_v4 | specialist | 1770 | 24.273 | 70.971 | 489.671 |
| demo_case07_v4 | rdv_network_preprocess | 1770 | 21.884 | 68.503 | 488.965 |
| demo_case07_v4 | boxes | 1770 | 1.995 | 4.160 | 10.865 |
| demo_case07_v4 | detector | 1770 | 7.829 | 13.659 | 201.404 |
| demo_case07_v4 | parse_rules | 1770 | 0.070 | 0.110 | 0.395 |
| demo_case07_v4 | overlay_jpeg | 1770 | 24.270 | 32.013 | 38.830 |
| demo_case07_v4 | general | 359 | 206.330 | 221.556 | 268.994 |
| demo_case07_v4 | general_result_age | 359 | 200.000 | 200.000 | 240.000 |
| demo_case07_v4 | cvs | 356 | 73.714 | 146.637 | 418.438 |

Both cases ran sequentially at real playback speed with rdv,det,cvs,general, followed by full-frame H264 exports. General worker wall time overlaps specialist work and must not be added to its E2E latency. general_result_age is input-endpoint to first output-row age. E2E includes capture age, inference, overlay and JPEG before JSON append; warm-up is included. Source drops include intentional25-to5Hz sampling. A final submitted job can finish during shutdown without a later row to emit it.

Per-module/whole-run data: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task6_all_modules.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task6_all_modules.json>). Independent causal input, stable-vote, probability and review-rule checks: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_results.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_results.json>).

For consistency, sample integer source-video seconds with the latest logged row whose t_video≤second, starting at the first completed general result stored in a row. Unstable general counts as no stable Clip applying; coverage is reported. This uses source-frame timestamps, not the older general t_scored endpoint. A row is written after its input timestamp by its E2E latency, so these are frame-indexed logged-output fractions, not exact browser publication-time fractions. Define G=stable general UseClipper and F=fused RDV AND detector clipper presence. Neither is ground truth.

| Case | Evaluated seconds | Stable-label seconds | F seconds | G seconds | Both | P(G given F) | P(F given G) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 09 | 270 | 266 | 64 | 169 | 59 | 92.19% | 34.91% |
| 07 | 358 | 347 | 71 | 241 | 68 | 95.77% | 28.22% |

Raw-head top-one sensitivity check, without changing any parameters:

- Case09: raw general Clip applying seconds 164; joint 60; P(raw G given F) 93.75%; P(F given raw G) 36.59%.
- Case07: raw general Clip applying seconds 233; joint 70; P(raw G given F) 98.59%; P(F given raw G) 30.04%.

Every second’s selected row and booleans: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_agreement_seconds.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_agreement_seconds.json>). These are **consistency measures between two models, not accuracy**, and not evidence of surgical safety. The supplied pilot head is small and the models use different windows/delays and training data.

**Other-procedure demo evidence unavailable:** no full-export sample clips or patient/procedure annotations were supplied. Therefore there is no predicted-vs-true non-cholecystectomy table and no claim that these runs demonstrate other procedures. The module can process those inputs when supplied; no unrelated videos were downloaded as substitutes.

## E. Delivery, limitations and all artifact paths

Builder package: **[C:/Users/22091/Desktop/for_builder_v5.zip](<C:/Users/22091/Desktop/for_builder_v5.zip>)**, **204,483,529 bytes**, 29 files, SHA256 `8f67eb0d196edd5bed91e481d15b803ef73c8c50448c8f5aa1bf3e51ef4961a9`. ZIP CRC and all manifest hashes passed. Overlay included: **False** (400MB exception). Staging: `C:\Users\22091\Desktop\surgassist_v6\surgassist\results\task6_packages\builder`.

The v5 package keeps the earlier data-package layout: Case09 v4 JSONL, summaries/latest images/pause/evidence, existing H264 source video, current interface/config, portable pause code, README and hashes. General setup/live summary and held-out CVS metrics are included. Full model weights are not bundled. Original and prior packages/runs remain intact.

- Case09 full H264 overlay: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/overlay.mp4>).
- Case07 full H264 overlay: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/overlay.mp4>).
- Run data: [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/live.jsonl>), [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/live.jsonl>).
- Weights: [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/SurgCLIP-B.pth](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/SurgCLIP-B.pth>); supplied head: [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/slam_head/pilot/linear_head.npz](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/slam_head/pilot/linear_head.npz>).
- Full source provenance/setup: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_setup.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_setup.json>), [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/SOURCE_PROVENANCE.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/SOURCE_PROVENANCE.json>).
- Task7 report/snapshot: [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_report.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_report.md>), `C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task7_runtime_snapshot`.
- Retained original videos: Case09 [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4>); Case07 [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4>); Case13 [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case13/videos/video13.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case13/videos/video13.mp4>).
- Retained clip sources: [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case09_clipping.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case09_clipping.mp4>), [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case07_clipping.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case07_clipping.mp4>).
- Case03 remains user-paused; its original process identities and stopped state were verified. No download supervisor was reconfigured.

Failures and shortcuts:

1. Global Git URL rewriting changed the first HTTPS clone into SSH and stalled. Only our clone child was stopped. A direct HTTPS schannel attempt failed its handshake; an OpenSSL HTTPS attempt received no pack bytes and was stopped. We obtained and CRC-checked the complete official fixed-commit archive instead. Global Git configuration was not changed.
2. Transient SSL EOF errors occurred during small dependency/weight downloads. The first weight pass exhausted retries on four4MB ranges and exited with905,631,296 bytes preserved. The same downloader resumed only missing ranges; original and retry logs remain. A speculative initial Hugging Face API probe failed TLS and yielded no model data; the actual model URL was then taken from official source.
3. Inherited Transformers5.12.0 could not import the legacy tokenizer’s private character helpers. Project-local Transformers4.57.6 and huggingface-hub0.36.2 shadow the inherited packages; einops0.8.2 and editable SurgCLIP0.1.0 were installed. Global packages and existing torch/CUDA were preserved.
4. The first GPU probe exposed the legacy tokenizer setting vocab only after the modern superclass queried it. A local subclass preinitializes the same vocabulary/basic tokenizer before calling the unmodified source constructor. The source intentionally omits a final SEP for single prompts; an initial standard-BERT equivalence test failed on that distinction, and the corrected test verifies the source CLS-only contract plus identical WordPiece IDs. No standard-BERT SEP was substituted.
5. A second strict-load probe rejected the checkpoint’s deterministic position_ids buffer because modern BERT marks it nonpersistent. We verified it exactly equals the runtime [0..511] buffer, registered it persistent and strict-loaded the complete state. All probe failure logs remain; the recovered probe passed. A separate base-BERT initialization download was avoided through a temporary constructor adapter; this changes setup I/O, not loaded parameters.
5. The official pooled tensor is temporal, despite a simplified 768-d description in its docs. We explicitly average time then normalize for the head. Without partner parity clips/features, parity≥0.99 cannot be claimed.
6. Full head, partner parity clips and annotated other-procedure samples were absent. We used the supplied pilot and recorded the unavailable checks, with no replacement training or accuracy claim.
7. General inference is delayed/asynchronous. Consistency uses emitted-time causal state; it is not an accuracy evaluation or time-aligned ground-truth event detector. Stable-label confidence is the held class’s current probability, not the raw winner’s.
8. Full overlays may be omitted from the Desktop ZIP under the explicit400MB exception and are retained locally. The specifically requested Desktop ZIP is the narrow exception to the prompt’s outside-repo rule.
9. Exploratory reads of nonexistent test/script/config filenames failed harmlessly. One combined patch used an incorrect documentation heading and was atomically rejected; the file changes were reapplied against actual context. No source data was deleted.
10. Initial probe/smoke used model.forward’s learned temperature for zero-shot. Before either full run, source review corrected this to the task’s explicit get_sim default-temperature API. Head features/probabilities and zero-shot argmax are unaffected; only zero-shot probability scaling changes. The original probe/smoke logs are retained; a final GPU witness and88-test pass verify the final API.
11. The first report-writing command could not import engine because its script did not add the project root to sys.path. That report-only import path was fixed; no model run was repeated.
12. Installed anyio and upstream Torch/timm warnings remain in logs. Task7 thresholds and once-only TEST marker remain unchanged. Its joint TEST precision24.01%/recall84.56% is a material limitation: all-met is a teaching/review output, not clinical clearance.

**Research prototype. General, CVS and review outputs are teaching/review aids, not clinical safety decisions.**

### Complete artifact index

- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_artifact_paths.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_artifact_paths.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_artifact_paths.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_artifact_paths.json>)

- [C:/Users/22091/Desktop/for_builder_v5.zip](<C:/Users/22091/Desktop/for_builder_v5.zip>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00000.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00000.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00001.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00001.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00002.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00002.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00003.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00003.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00004.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00004.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00005.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00005.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00006.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00006.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00007.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00007.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00008.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00008.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00009.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00009.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00010.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00010.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00011.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00011.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00012.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00012.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00013.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00013.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00014.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00014.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00015.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00015.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00016.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00016.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00017.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00017.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00018.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00018.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00019.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00019.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00020.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00020.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00021.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00021.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00022.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00022.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00023.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00023.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00024.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00024.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00025.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00025.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00026.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00026.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00027.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00027.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00028.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00028.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00029.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00029.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00030.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00030.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00031.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00031.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00032.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00032.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00033.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00033.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00034.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00034.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00035.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00035.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00036.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00036.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00037.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00037.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00038.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00038.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00039.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00039.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00040.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00040.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00041.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00041.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00042.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00042.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00043.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00043.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00044.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00044.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00045.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00045.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00046.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00046.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00047.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00047.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00048.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00048.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00049.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00049.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00050.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00050.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00051.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00051.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00052.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00052.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00053.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00053.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00054.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00054.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00055.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00055.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00056.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00056.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00057.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00057.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00058.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00058.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00059.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00059.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00060.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00060.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00061.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00061.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00062.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00062.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00063.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00063.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00064.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00064.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00065.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00065.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00066.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00066.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00067.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00067.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00068.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00068.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00069.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00069.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00070.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00070.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00071.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00071.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00072.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00072.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00073.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00073.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00074.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00074.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00075.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00075.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00076.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00076.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00077.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00077.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00078.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00078.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00079.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00079.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00080.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00080.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00081.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00081.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00082.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00082.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00083.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00083.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00084.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00084.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00085.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00085.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00086.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00086.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00087.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00087.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00088.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00088.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00089.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00089.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00090.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00090.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00091.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00091.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00092.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00092.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00093.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00093.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00094.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00094.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00095.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00095.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00096.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00096.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00097.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00097.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00098.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00098.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00099.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00099.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00100.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00100.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00101.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00101.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00102.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00102.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00103.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00103.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00104.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00104.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00105.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00105.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00106.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00106.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00107.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00107.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00108.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00108.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00109.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00109.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00110.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00110.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00111.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00111.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00112.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00112.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00113.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00113.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00114.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00114.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00115.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00115.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00116.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00116.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00117.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00117.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00118.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00118.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00119.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00119.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00120.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00120.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00121.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00121.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00122.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00122.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00123.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00123.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00124.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00124.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00125.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00125.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00126.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00126.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00127.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00127.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00128.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00128.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00129.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00129.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00130.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00130.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00131.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00131.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00132.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00132.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00133.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00133.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00134.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00134.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00135.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00135.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00136.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00136.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00137.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00137.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00138.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00138.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00139.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00139.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00140.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00140.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00141.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00141.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00142.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00142.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00143.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00143.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00144.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00144.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00145.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00145.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00146.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00146.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00147.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00147.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00148.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00148.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00149.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00149.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00150.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00150.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00151.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00151.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00152.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00152.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00153.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00153.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00154.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00154.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00155.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00155.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00156.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00156.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00157.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00157.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00158.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00158.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00159.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00159.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00160.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00160.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00161.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00161.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00162.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00162.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00163.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00163.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00164.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00164.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00165.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00165.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00166.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00166.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00167.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00167.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00168.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00168.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00169.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00169.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00170.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00170.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00171.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00171.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00172.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00172.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00173.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00173.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00174.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00174.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00175.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00175.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00176.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00176.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00177.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00177.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00178.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00178.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00179.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00179.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00180.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00180.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00181.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00181.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00182.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00182.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00183.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00183.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00184.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00184.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00185.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00185.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00186.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00186.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00187.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00187.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00188.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00188.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00189.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00189.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00190.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00190.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00191.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00191.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00192.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00192.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00193.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00193.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00194.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00194.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00195.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00195.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00196.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00196.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00197.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00197.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00198.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00198.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00199.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00199.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00200.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00200.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00201.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00201.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00202.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00202.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00203.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00203.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00204.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00204.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00205.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00205.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00206.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00206.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00207.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00207.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00208.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00208.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00209.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00209.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00210.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00210.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00211.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00211.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00212.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00212.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00213.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00213.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00214.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00214.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00215.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00215.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00216.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00216.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00217.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00217.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00218.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00218.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00219.part](<C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/task2_fetch/SurgCLIP-B.pth/00219.part>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case07/videos/video07.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case09/videos/video09.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case13/videos/video13.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/cholec80_case13/videos/video13.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case07_clipping.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case07_clipping.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case09_clipping.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/data/demo_clips/case09_clipping.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/docs/interfaces.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/docs/interfaces.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_general.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/modules_general.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/overlay.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/overlay.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/run_live.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/run_live.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/sources.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/engine/sources.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/slam_head/pilot/linear_head.npz](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/slam_head/pilot/linear_head.npz>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/slam_head/pilot/metrics.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/slam_head/pilot/metrics.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/bert-base-uncased/tokenizer.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/bert-base-uncased/tokenizer.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/bert-base-uncased/tokenizer_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/bert-base-uncased/tokenizer_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/bert-base-uncased/vocab.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/bert-base-uncased/vocab.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/SurgCLIP-B.pth](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/SurgCLIP-B.pth>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/SurgCLIP-B.pth.source.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/models/surgclip/SurgCLIP-B.pth.source.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/notes.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/notes.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task6_all_modules.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/latency/task6_all_modules.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v4.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v4.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v4_source.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/overlay_preview_v4_source.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_after_weights_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_after_weights_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_agreement_seconds.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_agreement_seconds.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_analyze_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_analyze_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_api_final_pytest_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_api_final_pytest_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_artifact_paths.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_artifact_paths.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_artifact_paths.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_artifact_paths.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_builder_package.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_builder_package.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_final_pytest_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_final_pytest_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_final_pytest_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_final_pytest_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_finalize_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_finalize_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_frozen_runtime.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_frozen_runtime.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_before_zeroshot_api.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_before_zeroshot_api.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_final_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_final_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_retry1_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_retry1_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_retry2_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_gpu_probe_retry2_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_initial_pytest_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_initial_pytest_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_case07_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_case07_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_case07_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_case07_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_case09_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_case09_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_case09_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_case09_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_results.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_live_results.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_media_complete.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_media_complete.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_package_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_package_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/configs/boxes.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/configs/boxes.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/configs/detector.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/configs/detector.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/configs/parse.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/configs/parse.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/cvs_test_metrics.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/cvs_test_metrics.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/docs/interfaces.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/docs/interfaces.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/engine/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/engine/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/engine/parse.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/engine/parse.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/engine/pause_server.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/engine/pause_server.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/engine/rdv_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/engine/rdv_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/general_live_summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/general_live_summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/general_setup_summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/general_setup_summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/MANIFEST.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/MANIFEST.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/README.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/README.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/pause_80.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/pause_80.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/pause_80_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/pause_80_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/pause_80_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/pause_80_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/pause_80_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/pause_80_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/runs/demo_case09_v4/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/teaching/goal_table_checked.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/teaching/goal_table_checked.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/teaching/rdv_triplet_labels_100.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/teaching/rdv_triplet_labels_100.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/video.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/builder/video.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/configs/boxes.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/configs/boxes.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/configs/cvs.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/configs/cvs.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/configs/detector.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/configs/detector.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/configs/parse.yaml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/configs/parse.yaml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/engine/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/engine/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/engine/parse.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/engine/parse.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/engine/pause.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/engine/pause.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/engine/pause_server.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/engine/pause_server.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/engine/rdv_runtime.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/engine/rdv_runtime.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/pause_80.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/pause_80.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/pause_80_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/pause_80_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/pause_80_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/pause_80_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/pause_80_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/pause_80_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/runs/demo_case09_v4/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/teaching/goal_table_checked.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/teaching/goal_table_checked.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/teaching/rdv_triplet_labels_100.csv](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_packages/portable_check/teaching/rdv_triplet_labels_100.csv>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_pooling_pytest_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_pooling_pytest_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_preview_inspection.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_preview_inspection.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_probe_feature.npz](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_probe_feature.npz>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_render_case07_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_render_case07_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_render_case09_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_render_case09_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_report.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_report.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_report_write_failure.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_report_write_failure.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_resume_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_resume_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_setup.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_setup.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_setup_final_execution.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_setup_final_execution.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_setup_final_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_setup_final_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_setup_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_setup_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_smoke_approved.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_smoke_approved.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_smoke_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_smoke_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/commit.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/commit.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/evaluation/dataset/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/evaluation/dataset/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/MODEL.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/MODEL.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/pyproject.toml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/pyproject.toml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/surgclip/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/surgclip/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/surgclip/models/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/surgclip/models/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/surgclip/models/timesformer/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/inspect/SurgLaVi-37342198ec67ab87833a0c7add96072d06684a9d/src/surgclip/surgclip/models/timesformer/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/surglavi.zip](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_source_download/surglavi.zip>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_transformers_compat_install_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_transformers_compat_install_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_verification.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_verification.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_verify_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_verify_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_weights_download_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_weights_download_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_weights_download_retry1_log.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/results/task6_weights_download_retry1_log.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/overlay.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/pause_80.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/pause_80.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/pause_80_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/pause_80_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/pause_80_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/pause_80_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/pause_80_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/pause_80_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case07_v4/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/overlay.encoder.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/overlay.encoder.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/overlay.mp4](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/overlay.mp4>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/overlay.render.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/overlay.render.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/pause_80.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/pause_80.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/pause_80_evidence_1.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/pause_80_evidence_1.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/pause_80_evidence_2.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/pause_80_evidence_2.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/pause_80_evidence_3.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/pause_80_evidence_3.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/demo_case09_v4/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task6_smoke/latest.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task6_smoke/latest.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task6_smoke/latest_overlay.jpg](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task6_smoke/latest_overlay.jpg>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task6_smoke/live.jsonl](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task6_smoke/live.jsonl>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task6_smoke/run_config.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task6_smoke/run_config.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task6_smoke/summary.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/runs/task6_smoke/summary.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_after_weights.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_after_weights.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_analyze.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_analyze.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_finalize.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_finalize.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_package.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_package.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_probe.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_probe.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_resume.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_resume.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_setup.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_setup.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_verify.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_verify.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_write_report.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/scripts/task6_write_report.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/task_plan.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/task_plan.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_general.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/tests/test_general.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/.gitignore](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/.gitignore>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/animation.gif](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/animation.gif>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/db_scheme.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/db_scheme.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/googlef96b726557abc874.html](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/googlef96b726557abc874.html>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/linear_probing.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/linear_probing.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/overview.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/overview.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/pipeline.png](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/assets/pipeline.png>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/README.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/README.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/requirements.txt](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/requirements.txt>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/SOURCE_PROVENANCE.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/SOURCE_PROVENANCE.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/cc_explore_utils.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/cc_explore_utils.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/dataloader.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/dataloader.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/configs/data.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/configs/data.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/configs/test.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/configs/test.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/dataset/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/dataset/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/dataset/utils.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/dataset/utils.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/dataset/workflow_dataset.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/dataset/workflow_dataset.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/EVALUATION.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/EVALUATION.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/evaluate.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/evaluate.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/shared_utils.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/shared_utils.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/tool_evaluation.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/tool_evaluation.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/triplet_evaluation.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/triplet_evaluation.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/workflow_evaluation.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/workflow_evaluation.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/workflow_utils.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/tasks/workflow_utils.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/utils/basic_utils.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/utils/basic_utils.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/utils/config.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/utils/config.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/utils/config_utils.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/utils/config_utils.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/utils/easydict.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/utils/easydict.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/utils/logger.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/evaluation/utils/logger.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/frame_extraction.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/frame_extraction.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/MODEL.md](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/MODEL.md>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/pyproject.toml](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/pyproject.toml>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/bert_tokenizer.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/bert_tokenizer.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/config.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/config.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/configs/config_bert.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/configs/config_bert.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/configs/config_vit.json](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/configs/config_vit.json>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/download.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/download.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/model.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/model.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/models/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/models/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/models/timesformer/__init__.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/models/timesformer/__init__.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/models/timesformer/timesformer.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/models/timesformer/timesformer.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/models/timesformer/vit_utils.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/models/timesformer/vit_utils.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/tokenizer.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/tokenizer.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/transforms.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surgclip/surgclip/transforms.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surglavi_explorer.ipynb](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/surglavi_explorer.ipynb>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/video_downloader.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/video_downloader.py>)
- [C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/you2dl.py](<C:/Users/22091/Desktop/surgassist_v6/surgassist/third_party/surglavi/src/you2dl.py>)
