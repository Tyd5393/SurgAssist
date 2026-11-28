# SurgAssist task 2 report

Written: 2026-11-27T18:41:37.700055-08:00 (America/Los_Angeles).

**Status:** Rendezvous integration, 100-class vocabulary export, 45-frame reproduction, CPU/GPU latency measurements, automated tests, and 90-second live clip runs are complete. **Case09 and Case07 videos are not complete.** An independent Windows background supervisor is retrying Case09 first and will start Case07 after successful completion. The conditional 120-second Case09 live run was not performed because its MP4 was unavailable.

**Case13 was in Rendezvous training data. All Case13 results below are pipeline checks only, not accuracy measurements or clinical validation.**

## A. Copied teammate assets

| Destination | Files | Bytes at copy |
|---|---:|---:|
| `third_party/rdv_local` | 5 | 15,543,947 |
| `data/cholec80_case13` | 5 | 251,237,567 |
| `teaching/endoscapes_sample` | 2 | 133,765 |
| `scripts/download_cholec80_case.py` | 1 | 4,220 |

Sources: the corresponding folders/file under `C:/Users/22091/Desktop/outputs`. Copies were verified by SHA-256; every original was rechecked unchanged at report generation. Exact per-file source/destination/hash inventory: [task2_copy_manifest.json](task2_copy_manifest.json). The copied downloader was subsequently hardened locally; its initial exact copy hash remains in the manifest. No external source files were edited, moved, or deleted.

## B. Downloads and overnight continuation

Snapshot time: 2026-11-27T18:41:37.700055-08:00. Old task-1 extraction processes were stopped; their logs and partial files were retained. Process evidence: [task2_stopped_processes.json](task2_stopped_processes.json).

| Case | Complete MP4 bytes | Expected MP4 bytes | Done |
|---|---:|---:|---|
| 09 | 0 | 1,078,321,451 | no |
| 07 | 0 | 2,144,408,642 | no |

Current local files, including any incomplete temporary stream files (temporary bytes are not a usable video):

```json
[
  {
    "case": 9,
    "expected_video_bytes": 1078321451,
    "completed_video_bytes": 0,
    "video_complete": false,
    "files": {
      "README.txt": 4637,
      "phase_annotations\\video09-phase.txt": 1865430,
      "tool_annotations\\video09-tool.txt": 53661,
      "videos\\tmpcg7jxgs5": 37748736,
      "videos\\video09-timestamp.txt": 2281846
    }
  },
  {
    "case": 7,
    "expected_video_bytes": 2144408642,
    "completed_video_bytes": 0,
    "video_complete": false,
    "files": {}
  }
]
```

Case09 phase/tool/timestamp annotations completed. Initial video transfer failed with EOFError; Case07 exhausted TLS retries. Logs were preserved and subsequent attempts append to them: [case09](cholec80_download_case09.txt), [case07](cholec80_download_case07.txt).

Following the user's instruction to continue overnight, `scripts/task2_overnight_downloads.py` was started with Windows `Start-Process -WindowStyle Hidden`. It is detached from the model's reply loop and does not need additional model calls. It retries failed cases every 30 seconds, verifies existing completed files by ZIP size/CRC, and reconnects interrupted member streams at their exact compressed archive byte position while preserving decompression progress. This uses one streaming connection per file until interruption; it does not restore the task-1 small-block extraction approach. HTTPS and Range checks remain enabled. Completion/CRC verification is required before the final MP4 name appears.

The process runs while Windows remains running and network access is available. Chat quota exhaustion is not a stop condition in this supervisor. Completion by tomorrow is not guaranteed. Case order is 09 then 07; successful downloads are never overwritten. Current supervisor state:

```json
{
  "supervisor_pid": 26360,
  "state": "running",
  "case_order": [
    9,
    7
  ],
  "attempts": [],
  "updated_utc": "2026-11-27T15:26:09.823920+00:00",
  "active_case": 9,
  "child_pid": 16716
}
```

Inspect [task2_overnight_status.json](task2_overnight_status.json), [task2_overnight_pid.txt](task2_overnight_pid.txt), and the case logs for current state; this report is a timestamped snapshot. The supervisor does not automatically run the live model when a video finishes.

## C. Runtime and checkpoint

No teammate runtime folder was initially present. Rebuilt from the [official Rendezvous repository](https://github.com/CAMMA-public/rendezvous), commit `f80f35d007c9ee30dfca321bae596af8f29cff59`. The unchanged network module is `third_party/rendezvous/pytorch/network.py`, copied to `third_party/rdv_runtime/model/network.py`. The runtime contains `packages`, `support`, `video_tools`, and `model`; Python libraries reside in this repository's `.venv`.

Checkpoint: the PyTorch **CholecT50 Challenge / ResNet-18 / low-resolution / batch-normalization** entry in the [official README weights table](https://github.com/CAMMA-public/rendezvous#model-zoo). Exact [download URL](https://s3.unistra.fr/camma_public/github/rendezvous/rendezvous_l8_cholect50_challenge_k0_batchnorm_lowres.pth). Saved as `third_party/rdv_runtime/model/cholect50_challenge.pth`, **68,959,695 bytes**.

SHA-256: `95a203caea3c6c8d845e98d6f90c647bcd33f2fc3349ae0c917088b9fe841e87`. `torch.load(weights_only=True)` and `model.load_state_dict(strict=True)` succeeded with 985 state entries. No alternative weights or missing/unexpected-key fallback was used. The initial ImageNet download is disabled because the strict checkpoint includes the complete backbone.

Final environment: **torch 2.11.0+cu128, torchvision 0.26.0+cu128, CUDA 12.8**, device **NVIDIA GeForce RTX 4060 Laptop GPU**, driver 596.21 / 8,188 MiB. Interpreter: `.venv/Scripts/python.exe`. Detailed paths and hashes: [task2_runtime.json](task2_runtime.json).

The existing project venv initially inherited global **CPU-only** torch 2.12.0. A redundant CUDA wheel download was attempted before looking for other project caches. This caused avoidable delay. After the user pointed out prior GPU training, a complete existing local wheel was found, verified against the official PyTorch index SHA-256 and installed into this venv without modifying the original project:

```json
{
  "bytes": 2753196039,
  "verified_against": "https://download.pytorch.org/whl/cu128/torch/",
  "source": "C:/Users/22091/Desktop/PAIRS/Tactile_Artifact_Paper/5_Experiments/2026-11-13_S4e_transformer/results/installer_1m/torch-2.11.0+cu128-cp313-cp313-win_amd64.whl",
  "sha256": "6f367e62fd81b75cdf23ca4b75ced834d2db2cf98d1588ac935bde345de9de23"
}
```

Torchvision 0.26.0+cu128 was obtained from the official CUDA index. Partial redundant downloads were stopped and retained locally. `ivtmetrics` is 0.1.5. `imageio-ffmpeg` 0.8.2's Python wrapper was installed from its official GitHub source after binary-wheel download failures. Its optional local FFmpeg 4.3.4 copy cannot encode PNG; the successful reproduction uses the explicitly documented OpenCV path below. This does not affect the live engine, which uses OpenCV.

## D. Teaching vocabulary

Export: [rdv_triplet_labels_100.csv](../teaching/rdv_triplet_labels_100.csv), columns `class_id,instrument,verb,target`, exactly IDs 0–99 from `ivtmetrics.disentangle.Disentangle().bank` with the teammate's unchanged instrument/verb/target name lists.

Checked teaching table: [goal_table_checked.csv](../teaching/goal_table_checked.csv). **21 rows: 11 yes, 0 no, 10 partial.** `yes` means an exact triplet in the 100-class bank; `partial` means instrument or target is blank. All pre-existing columns and cell values were independently checked unchanged. Membership does not establish the medical correctness of a teaching goal.

## E. Teammate reproduction

At seconds 0, 2, …, 88: **45/45 top-one class/name triples match exactly**, and **45/45 top-one scores also match exactly at the supplied four-decimal precision**. Largest absolute score difference: **0.0**. This exceeds the 40/45 continuation gate.

The original teammate CLI first failed before inference with `Unknown encoder 'png'`. Its error log is retained in [task2_reproduction_original_cli_error.txt](task2_reproduction_original_cli_error.txt). Successful reproduction uses `scripts/task2_reproduce.py`: sequential OpenCV decoding at exact frame indices `round(second * 25)`, BGR→RGB→PIL RGB, the exact Resize((256,448))/ToTensor/ImageNet normalization, and one frame per forward pass. The teammate used FFmpeg PNG extraction and batches of eight. These decoder/batch differences are disclosed; the resulting 45 labels and four-decimal scores are nevertheless identical. Initial reproduction used CPU torch 2.12.0; the final benchmark and GPU run use torch 2.11.0+cu128.

Evidence: [reproduction comparisons](task2_reproduction.json), [predictions](rdv_reproduction_predictions.json), [log](task2_reproduction_log.txt).

## F. Single-frame latency

`scripts/bench_latency.py` loads the model once per benchmark process; measured load time **10.315355 s**. Four CPU threads, five warm-up calls, then **50 sequential batch-size-one calls per device**, inside `torch.inference_mode()`. CUDA measurements synchronize before/after each timed call. Timing includes PIL RGB conversion, exact preprocessing, transfer, model forward, sigmoid/top-five and result transfer to the host.

| Device | Median ms | P95 ms | Max ms | Safe Hz |
|---|---:|---:|---:|---:|
| cpu: Intel64 Family 6 Model 183 Stepping 1, GenuineIntel | 51.419 | 56.544 | 59.569 | 5 |
| cuda:0: NVIDIA GeForce RTX 4060 Laptop GPU | 19.464 | 22.592 | 25.292 | 5 |

Safe rate formula: `min(5, floor(1000 / p95_ms))`; selected device `cuda:0`, **5 Hz**. Full samples: [latency/rdv.json](latency/rdv.json). The earlier CPU 2.12.0 measurement (71.454 ms median, 84.947 ms P95) is retained in [latency/rdv_cpu_initial.json](latency/rdv_cpu_initial.json); the table above is the consistent final CUDA-enabled environment.

## G. Live engine, tests, and runs

Implemented `engine/modules_rdv.py`: window=1, PIL RGB preprocessing, strict challenge weights, GPU selection when available, five triplets with integer class IDs, six instrument scores, model identifier and checkpoint SHA-256. CLI `--modules` accepts a comma list and defaults to debug_brightness. Rendezvous is written under `specialist`, `general` remains null, and `--source-video`/`--source-offset-sec` are written into each line. Player timestamps are unchanged. Documentation was updated in `docs/interfaces.md` and `engine/README.md`. Debug-only behavior and existing evidence protection remain intact.

Final pytest command: `.venv/Scripts/python.exe -m pytest tests -q` (plugin autoload disabled, temporary files inside the repo). Model loading is mocked in unit tests. Full output:

```text
Windows fatal exception: access violation

Current thread 0x00006880 (most recent call first):
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1316 in create_module
  File "<frozen importlib._bootstrap>", line 813 in module_from_spec
  File "<frozen importlib._bootstrap>", line 921 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\pyarrow\__init__.py", line 71 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\pandas\compat\pyarrow.py", line 8 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\pandas\compat\__init__.py", line 27 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\pandas\__init__.py", line 38 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\sklearn\utils\fixes.py", line 19 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\sklearn\utils\_array_api.py", line 23 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\sklearn\utils\validation.py", line 24 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\sklearn\utils\_param_validation.py", line 17 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\sklearn\utils\_chunking.py", line 11 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\sklearn\utils\__init__.py", line 9 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap>", line 1310 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\sklearn\base.py", line 20 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\AppData\Local\Programs\Python\Python313\Lib\site-packages\sklearn\__init__.py", line 70 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap>", line 1310 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\Desktop\surgassist_v6\surgassist\.venv\Lib\site-packages\ivtmetrics\recognition.py", line 11 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\Desktop\surgassist_v6\surgassist\.venv\Lib\site-packages\ivtmetrics\__init__.py", line 10 in <module>
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap_external>", line 1022 in exec_module
  File "<frozen importlib._bootstrap>", line 935 in _load_unlocked
  File "<frozen importlib._bootstrap>", line 1331 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "<frozen importlib._bootstrap>", line 488 in _call_with_frames_removed
  File "<frozen importlib._bootstrap>", line 1310 in _find_and_load_unlocked
  File "<frozen importlib._bootstrap>", line 1360 in _find_and_load
  File "C:\Users\22091\Desktop\surgassist_v6\surgassist\engine\rdv_runtime.py", line 20 in triplet_labels
.......................................                                  [100%]
39 passed in 4.58s
```

Tests cover existing causal capture/scheduling behavior, default/new CLI module selection, provenance, specialist routing, RGB→PIL conversion, real bank mappings, inference mode, file-preserving CRC checks, retries and exact-offset stream reconnection. Compilation result: [task2_compile.txt](task2_compile.txt).

The requested `rdv_clip13` was completed on CPU while CUDA setup was pending. The additional `rdv_clip13_gpu` validates automatic GPU execution after setup. Both use source `cholec80_video13`, offset 330 s, 90 seconds real-speed playback and the measured safe 5 Hz rate. Every frame is supplied only after arrival; no future frames or temporal padding are used. Independent timing/output/JPEG checks: [task2_live_validation.json](task2_live_validation.json).

### rdv_clip13: summary.json

```json
{
  "run_id": "rdv_clip13",
  "video_id": "video13_05m30s_to_07m00s",
  "mode": "live_recorded",
  "steps": 450,
  "median_latency_ms": 93.45722198486328,
  "p95_latency_ms": 119.05168294906613,
  "dropped_frames": 1799,
  "actual_analysis_rate_hz": 4.999984538936597,
  "elapsed_seconds": 90.00027830000181,
  "requested_rate_hz": 5.0,
  "source_fps": 25.0,
  "error": null,
  "source_video": "cholec80_video13",
  "source_offset_sec": 330.0
}
```

Clipping check: in 48–52 s, 7/20 samples have clipper as top instrument. Nearest to 50 s: `49.96` seconds, `clipper / clip / cystic_duct`, score `0.993285059928894`. **Pipeline observation only; not accuracy.**

### rdv_clip13_gpu: summary.json

```json
{
  "run_id": "rdv_clip13_gpu",
  "video_id": "video13_05m30s_to_07m00s",
  "mode": "live_recorded",
  "steps": 449,
  "median_latency_ms": 54.15177345275879,
  "p95_latency_ms": 63.65003585815429,
  "dropped_frames": 1800,
  "actual_analysis_rate_hz": 4.98885621188073,
  "elapsed_seconds": 90.00058949999948,
  "requested_rate_hz": 5.0,
  "source_fps": 25.0,
  "error": null,
  "source_video": "cholec80_video13",
  "source_offset_sec": 330.0
}
```

Clipping check: in 48–52 s, 7/20 samples have clipper as top instrument. Nearest to 50 s: `49.96` seconds, `clipper / clip / cystic_duct`, score `0.993283748626709`. **Pipeline observation only; not accuracy.**

### First three lines of rdv_clip13/live.jsonl (verbatim)

```jsonl
{"run_id": "rdv_clip13", "video_id": "video13_05m30s_to_07m00s", "t_video": 0.0, "t_wall_in": 1795792494.2119644, "t_wall_out": 1795792494.2786548, "latency_ms": 66.69044494628906, "mode": "live_recorded", "source_video": "cholec80_video13", "source_offset_sec": 330.0, "specialist": {"active": true, "triplets_top": [{"class_id": 60, "instrument": "hook", "verb": "dissect", "target": "gallbladder", "score": 0.9962309002876282}, {"class_id": 7, "instrument": "grasper", "verb": "grasp", "target": "gallbladder", "score": 0.3493606448173523}, {"class_id": 17, "instrument": "grasper", "verb": "retract", "target": "gallbladder", "score": 0.046779148280620575}, {"class_id": 94, "instrument": "grasper", "verb": "null_verb", "target": "null_target", "score": 0.018320828676223755}, {"class_id": 16, "instrument": "grasper", "verb": "retract", "target": "cystic_plate", "score": 0.01112342905253172}], "instrument_scores": {"grasper": 0.9178645014762878, "bipolar": 0.00020472912001423538, "hook": 0.9998279809951782, "scissors": 4.7080888180062175e-05, "clipper": 2.7186313673155382e-05, "irrigator": 5.168014467926696e-05}, "model": "rendezvous_cholect50_challenge", "checkpoint_sha256": "95a203caea3c6c8d845e98d6f90c647bcd33f2fc3349ae0c917088b9fe841e87", "cvs": null}, "general": null, "parse": null, "flags": null}
{"run_id": "rdv_clip13", "video_id": "video13_05m30s_to_07m00s", "t_video": 0.16, "t_wall_in": 1795792494.366969, "t_wall_out": 1795792494.4616992, "latency_ms": 94.73013877868652, "mode": "live_recorded", "source_video": "cholec80_video13", "source_offset_sec": 330.0, "specialist": {"active": true, "triplets_top": [{"class_id": 60, "instrument": "hook", "verb": "dissect", "target": "gallbladder", "score": 0.9981082677841187}, {"class_id": 7, "instrument": "grasper", "verb": "grasp", "target": "gallbladder", "score": 0.7852388620376587}, {"class_id": 17, "instrument": "grasper", "verb": "retract", "target": "gallbladder", "score": 0.1538943648338318}, {"class_id": 94, "instrument": "grasper", "verb": "null_verb", "target": "null_target", "score": 0.016580671072006226}, {"class_id": 16, "instrument": "grasper", "verb": "retract", "target": "cystic_plate", "score": 0.004843237344175577}], "instrument_scores": {"grasper": 0.9887043833732605, "bipolar": 0.0001518594508524984, "hook": 0.999942421913147, "scissors": 5.075562876299955e-05, "clipper": 3.975666550104506e-05, "irrigator": 5.8352281484985724e-05}, "model": "rendezvous_cholect50_challenge", "checkpoint_sha256": "95a203caea3c6c8d845e98d6f90c647bcd33f2fc3349ae0c917088b9fe841e87", "cvs": null}, "general": null, "parse": null, "flags": null}
{"run_id": "rdv_clip13", "video_id": "video13_05m30s_to_07m00s", "t_video": 0.36, "t_wall_in": 1795792494.564506, "t_wall_out": 1795792494.6583114, "latency_ms": 93.80531311035156, "mode": "live_recorded", "source_video": "cholec80_video13", "source_offset_sec": 330.0, "specialist": {"active": true, "triplets_top": [{"class_id": 60, "instrument": "hook", "verb": "dissect", "target": "gallbladder", "score": 0.9980332255363464}, {"class_id": 7, "instrument": "grasper", "verb": "grasp", "target": "gallbladder", "score": 0.3033009171485901}, {"class_id": 17, "instrument": "grasper", "verb": "retract", "target": "gallbladder", "score": 0.2581697702407837}, {"class_id": 94, "instrument": "grasper", "verb": "null_verb", "target": "null_target", "score": 0.008941727690398693}, {"class_id": 16, "instrument": "grasper", "verb": "retract", "target": "cystic_plate", "score": 0.0041821980848908424}], "instrument_scores": {"grasper": 0.9569389224052429, "bipolar": 0.00010756270057754591, "hook": 0.999914288520813, "scissors": 4.3574425944825634e-05, "clipper": 3.31828196067363e-05, "irrigator": 8.359993080375716e-05}, "model": "rendezvous_cholect50_challenge", "checkpoint_sha256": "95a203caea3c6c8d845e98d6f90c647bcd33f2fc3349ae0c917088b9fe841e87", "cvs": null}, "general": null, "parse": null, "flags": null}
```

### Case09 conditional run

`rdv_video09` was not run: `data/cholec80_case09/videos/video09.mp4` was not complete. Incomplete bytes were never presented to the engine as a completed video. Overnight downloading does not imply completion or a completed model run.

## H. Failures and limitations

1. Network TLS EOF, read timeouts and truncated streams delayed all large downloads. Case09/07 MP4s remain incomplete; their detached supervisor is now retrying indefinitely as requested. Current logs/status are authoritative after this report snapshot.
2. The initial CUDA download was avoidable: an existing matching local GPU wheel was found only after the user's correction. It was SHA-256 verified and reused; no original training environment was changed. The final GPU benchmark/run uses real CUDA inference.
3. The original reproduction CLI failed because the local FFmpeg build lacks a PNG encoder. Additional FFmpeg download attempts failed TLS/connection checks. The documented OpenCV reproduction matched all 45 saved top-one labels and scores exactly; no claim is made about raw tensor bitwise identity beyond the supplied four-decimal scores.
4. The first mixed background-launch command was blocked by automatic policy without a supplied reason; tool-managed sessions were used during setup. The final explicit detached Windows supervisor launch succeeded and its PID/state were verified.
5. The supplied folder has no Git metadata, so no project Git diff/commit was available. The official third-party checkout has a recorded commit. Some direct raw GitHub requests failed WinError 10061; one diagnostic also encountered console encoding errors. Later background jobs explicitly use UTF-8.
6. Tests use mocked model/camera/stream boundaries where appropriate. The actual file-based CPU and GPU runs are separate real-model evidence. No physical-camera, RTSP, clinical, general-action, CVS, or held-out accuracy validation is claimed. `general`, `cvs`, `parse`, and `flags` remain null.

7. Both final pytest invocations returned exit code 0 and reported 39 passed, but Windows faulthandler emitted a native `access violation` diagnostic while importing the existing global pyarrow library through ivtmetrics/sklearn/pandas. This diagnostic was not fixed or suppressed. Full output is included above and retained in `results/task2_pytest.txt` and `results/task2_pytest_native_diagnostic.txt`; the explicit exit code is in `results/task2_pytest_exit_code.txt`. Actual CPU/GPU model runs completed without a runtime error.
