# SurgAssist task 1 report — mirror follow-up

Current pipeline state: **downloading**. Updated Unix wall time: 1795833668.5930545.

Mirror: [mohaddesehkz/cholec80 on Kaggle](https://www.kaggle.com/datasets/mohaddesehkz/cholec80).
Its 14 raw split files total 74,916,858,781 bytes. All 324 member names, sizes and
CRC metadata match the original archive. Only the selected members' ranges are
requested. The entire archive and entire split files are never downloaded.
The uploader's parts are requested with `raw=true` to avoid an additional ZIP wrapper.

Six original phase/tool annotation files were downloaded and CRC-verified.
Complete MP4s are listed below only after extraction and CRC validation.
No partial file is passed to the engine. `debug_brightness` remains the only module.

Two Hugging Face repositories named cholec80 contained code only. Other Kaggle
matches contained frames/features rather than the requested original MP4s.
OpenXLab's dataset page remained blank in this browser session. The selected
Kaggle mirror was verified through its public file API and exact ZIP metadata.

`scripts/05_cholec80_kaggle.py` performs bounded verified range reads, prefetches
the current selected member with 16 workers, and persists verified compressed
blocks under `data/cholec80_mirror/.range_cache`. Completed futures retain no
block data, keeping RAM bounded. Interrupted extraction can reuse those blocks.
`scripts/06_complete_cholec80.py` retries failed transfers, copies verified files,
starts the 120-second Cholec80 run once video09 is ready, and updates this report.
The earlier duplicate original-site download processes were stopped; their partial
files and logs were preserved. Windows curl/direct/proxy transfer probes and TLS
errors are retained under results. An intermediate test warning during cleanup of
an invalid manifest was fixed; the final tests below have no warnings.

Final engine + mirror test output:

```text
........................                                                 [100%]
24 passed in 2.11s
```

| Completed canonical file | Bytes | SHA-256 |
|---|---:|---|
| `data/cholec80/phase_annotations/video03-phase.txt` | 4,276,356 | `97c10011721ce0123a828a3c372ae9230eeee0b54e357943d66143205b444b17` |
| `data/cholec80/tool_annotations/video03-tool.txt` | 118,009 | `6dc7e3f631534062c96863bd94021bc87614b73b756eaf64ab0c06bb3bc34672` |
| `data/cholec80/phase_annotations/video07-phase.txt` | 3,141,306 | `c96042c04984bcf7447d6c4de2fd8348f3f6c8e775671c46e08ade219b77a3e3` |
| `data/cholec80/tool_annotations/video07-tool.txt` | 91,318 | `3783b730acd3b07d72dbacbfb1f2c5dbeb55a945e2ce80851ab3868de44bfb80` |
| `data/cholec80/phase_annotations/video09-phase.txt` | 1,865,430 | `b91197d58e4ce8bd8a5fe39890fcf30af3955b2a5e485c5c41d47be3b7d2bf4f` |
| `data/cholec80/tool_annotations/video09-tool.txt` | 53,661 | `79211206df7480e4dbfcb7588b2b56816016ef2261e4747c90efee4167499b2d` |

Pipeline details, attempts and failures:

```json
{
  "state": "downloading",
  "started_wall": 1795791005.6486144,
  "attempts": [
    {
      "attempt": 1,
      "pid": 46716,
      "log": "results\\cholec80_mirror_attempt_01.txt",
      "exit_code": 1
    },
    {
      "attempt": 2,
      "pid": 49324,
      "log": "results\\cholec80_mirror_attempt_02.txt",
      "exit_code": 1
    },
    {
      "attempt": 3,
      "pid": 26400,
      "log": "results\\cholec80_mirror_attempt_03.txt",
      "exit_code": 1
    },
    {
      "attempt": 4,
      "pid": 49196,
      "log": "results\\cholec80_mirror_attempt_04.txt",
      "exit_code": 1
    },
    {
      "attempt": 5,
      "pid": 45856,
      "log": "results\\cholec80_mirror_attempt_05.txt",
      "exit_code": 1
    },
    {
      "attempt": 6,
      "pid": 5860,
      "log": "results\\cholec80_mirror_attempt_06.txt",
      "exit_code": 1
    },
    {
      "attempt": 7,
      "pid": 49260,
      "log": "results\\cholec80_mirror_attempt_07.txt",
      "exit_code": 1
    },
    {
      "attempt": 8,
      "pid": 40308,
      "log": "results\\cholec80_mirror_attempt_08.txt",
      "exit_code": 1
    },
    {
      "attempt": 9,
      "pid": 24620,
      "log": "results\\cholec80_mirror_attempt_09.txt",
      "exit_code": 1
    },
    {
      "attempt": 10,
      "pid": 25324,
      "log": "results\\cholec80_mirror_attempt_10.txt",
      "exit_code": 1
    },
    {
      "attempt": 11,
      "pid": 34388,
      "log": "results\\cholec80_mirror_attempt_11.txt"
    }
  ],
  "files": [
    {
      "path": "data/cholec80/phase_annotations/video03-phase.txt",
      "bytes": 4276356,
      "sha256": "97c10011721ce0123a828a3c372ae9230eeee0b54e357943d66143205b444b17",
      "zip_crc_verified": true
    },
    {
      "path": "data/cholec80/tool_annotations/video03-tool.txt",
      "bytes": 118009,
      "sha256": "6dc7e3f631534062c96863bd94021bc87614b73b756eaf64ab0c06bb3bc34672",
      "zip_crc_verified": true
    },
    {
      "path": "data/cholec80/phase_annotations/video07-phase.txt",
      "bytes": 3141306,
      "sha256": "c96042c04984bcf7447d6c4de2fd8348f3f6c8e775671c46e08ade219b77a3e3",
      "zip_crc_verified": true
    },
    {
      "path": "data/cholec80/tool_annotations/video07-tool.txt",
      "bytes": 91318,
      "sha256": "3783b730acd3b07d72dbacbfb1f2c5dbeb55a945e2ce80851ab3868de44bfb80",
      "zip_crc_verified": true
    },
    {
      "path": "data/cholec80/phase_annotations/video09-phase.txt",
      "bytes": 1865430,
      "sha256": "b91197d58e4ce8bd8a5fe39890fcf30af3955b2a5e485c5c41d47be3b7d2bf4f",
      "zip_crc_verified": true
    },
    {
      "path": "data/cholec80/tool_annotations/video09-tool.txt",
      "bytes": 53661,
      "sha256": "79211206df7480e4dbfcb7588b2b56816016ef2261e4747c90efee4167499b2d",
      "zip_crc_verified": true
    }
  ],
  "failures": [
    "Mirror attempt 1 exited 1; see results\\cholec80_mirror_attempt_01.txt",
    "Mirror attempt 2 exited 1; see results\\cholec80_mirror_attempt_02.txt",
    "Mirror attempt 3 exited 1; see results\\cholec80_mirror_attempt_03.txt",
    "Mirror attempt 4 exited 1; see results\\cholec80_mirror_attempt_04.txt",
    "Mirror attempt 5 exited 1; see results\\cholec80_mirror_attempt_05.txt",
    "Mirror attempt 6 exited 1; see results\\cholec80_mirror_attempt_06.txt",
    "Mirror attempt 7 exited 1; see results\\cholec80_mirror_attempt_07.txt",
    "Mirror attempt 8 exited 1; see results\\cholec80_mirror_attempt_08.txt",
    "Mirror attempt 9 exited 1; see results\\cholec80_mirror_attempt_09.txt",
    "Mirror attempt 10 exited 1; see results\\cholec80_mirror_attempt_10.txt"
  ],
  "analysis_run": "task1_cholec80",
  "updated_wall": 1795833668.5930545,
  "cached_range_bytes": 1077185437
}
```

The following is the historical initial delivery, including its fallback-only run and failures. The mirror follow-up above supersedes its download status.

<!-- ORIGINAL_TASK1_REPORT -->

# SurgAssist task 1 report

Written: 2026-11-27T06:13:24.465454-08:00 (America/Los_Angeles, PST). Repository: `C:\Users\22091\Desktop\surgassist_v6\surgassist`.

**Status:** Setup, engine implementation, automated tests, and the 120-second real-speed fallback run are complete. **The three Cholec80 video downloads and their phase/tool annotations are NOT complete. The requested 120-second run on a downloaded Cholec80 video has NOT been performed.** The user asked to prioritize the other work while downloads were slow. This report records the fallback run and a timestamped download snapshot; incomplete downloads must not be treated as usable videos.

## A. Environment and disk space

- Python: **3.13.0**, meeting Python 3.10+.
- Platform actually tested: `Windows-11-10.0.26300-SP0`.
- Interpreter used: `C:\Users\22091\Desktop\surgassist_v6\surgassist\.venv\Scripts\python.exe`.
- `py -3.13` worked. Bare `python` resolved to the Microsoft Store alias and failed; the repository-local venv interpreter was used instead.
- First observed C: free space: **412,100,386,816 bytes** (383.80 GiB).
- Saved pre-download disk measurement: total 994,469,810,176; used 582,408,937,472; free **412,060,872,704 bytes** (383.76 GiB).
- At report generation: free **411,890,716,672 bytes** (383.60 GiB). Background downloads can change this value.

The first isolated-venv installation stalled while downloading a newer OpenCV wheel and was terminated. The venv was reconfigured with `--system-site-packages`, allowing it to read the already-installed OpenCV and NumPy without changing those global packages. The following installation then succeeded; pytest and its missing dependencies were installed inside `.venv`. Subsequent pip cache/temp and pytest temp paths were set inside this repository.

```powershell
py -3.13 -m venv --system-site-packages .venv
.\.venv\Scripts\python.exe -m pip install opencv-python numpy pytest
```

Installed/resolved versions: `opencv-python 4.13.0.92`, `numpy 2.3.2`, `pytest 9.2.0`. Full installation output: [pip_install_output.txt](pip_install_output.txt); detailed pip log: [pip_install.log](pip_install.log).

## B. Cholec80 source, split check, and download status

The Cholec80 **here** link on the [official CAMMA datasets page](https://camma.unistra.fr/datasets/) points to:

[https://s3.unistra.fr/camma_public/datasets/cholec80/cholec80.zip](https://s3.unistra.fr/camma_public/datasets/cholec80/cholec80.zip)

The byte-range probe returned HTTP 206 and `Content-Range: bytes 0-1048575/74916858781`. Archive size: **74,916,858,781 bytes**, approximately 74.92 decimal GB / 69.77 GiB. **The entire archive was never downloaded.** The index contains 324 members. The complete successful listing is saved in [cholec80_zip_index.txt](cholec80_zip_index.txt); the exact-size TSV is [zip_index.tsv](../data/cholec80/zip_index.tsv).

Listing command (the interpreter path replaces the unavailable bare `python` alias):

```powershell
$env:SSL_CERT_FILE = 'C:/Users/22091/AppData/Local/Programs/Python/Python313/Lib/site-packages/pip/_vendor/certifi/cacert.pem'
.\.venv\Scripts\python.exe scripts/03_remote_zip.py --url "https://s3.unistra.fr/camma_public/datasets/cholec80/cholec80.zip" --list --out data/cholec80
```

The first request failed certificate-chain verification. Pointing Python to the existing pip-vendored CA bundle allowed verified HTTPS requests; certificate verification was never disabled. Several TLS EOF failures also occurred before a successful listing. A Windows curl probe timed out. Range support was positively confirmed, so the task's specific “server ignores Range” stop condition did not occur.

Chosen Cholec80 IDs: **03, 07, 09**. The [official CholecT50 split documentation](https://github.com/CAMMA-public/cholect50/blob/master/docs/README-Splits.md) states that video IDs are consistent across the CAMMA datasets. I checked all train/validation/test IDs in the [official overlap repository](https://github.com/CAMMA-public/camma_dataset_overlaps), specifically its [CholecT50_splits.json](https://raw.githubusercontent.com/CAMMA-public/camma_dataset_overlaps/main/resources/CholecT50_splits.json). None of 03, 07, or 09 occurs in any of the 50 IDs. This is a disjointness check against CholecT50, not a claim that these are the standard Cholec80 benchmark test split.

CholecT50 IDs within the Cholec80 01–80 range: `[1, 2, 4, 5, 6, 8, 10, 12, 13, 14, 15, 18, 22, 23, 25, 26, 27, 29, 31, 32, 35, 36, 40, 42, 43, 47, 48, 49, 50, 51, 52, 56, 57, 60, 62, 65, 66, 68, 70, 73, 74, 75, 78, 79, 80]`. A normalized snapshot and the check are saved in [cholec80_selection.json](cholec80_selection.json). The web tool successfully read the primary resource; a later direct local refetch failed with WinError 10061, which is recorded in that snapshot.

Extraction was attempted for each chosen ID with this command (substitute 03, 07, or 09):

```powershell
.\.venv\Scripts\python.exe -u scripts/03_remote_zip.py --url "https://s3.unistra.fr/camma_public/datasets/cholec80/cholec80.zip" --extract --any-type --pattern "*video09*" --out data/cholec80 --block-mb 8
```

The downloader was hardened before use: every request validates HTTP 206 and the exact Content-Range **before reading any response body**; reads are bounded; ignored ranges fail closed; temporary network errors have bounded retries; extracted members use `.part` until EOF/CRC verification; member paths must remain inside the requested destination. `--block-mb` controls a bounded block/cache size. These changes do not add a full-archive fallback.

Required members, sizes from the real archive index, and status at the validation snapshot:

| Archive member | Expected bytes | Status |
|---|---:|---|
| `videos/video03.mp4` | 4,089,518,148 | Missing |
| `phase_annotations/video03-phase.txt` | 4,276,356 | Missing |
| `tool_annotations/video03-tool.txt` | 118,009 | Missing |
| `videos/video07.mp4` | 2,144,408,642 | Incomplete .part: 8,388,608 bytes available; no completed MP4 |
| `phase_annotations/video07-phase.txt` | 3,141,306 | Missing |
| `tool_annotations/video07-tool.txt` | 91,318 | Missing |
| `videos/video09.mp4` | 1,078,321,451 | Incomplete .part: 16,777,216 bytes available; no completed MP4 |
| `phase_annotations/video09-phase.txt` | 1,865,430 | Missing |
| `tool_annotations/video09-tool.txt` | 53,661 | Missing |

The three target videos alone total 7,312,248,241 bytes. The broad patterns also match timestamp files. Successfully completed files at the snapshot are listed below; timestamps are additional metadata and **do not replace phase/tool annotations**.

| Completed local file | Bytes | SHA-256 |
|---|---:|---|
| `data/cholec80/videos/video07-timestamp.txt` | 3,822,046 | `9e76fbc0afde538d54a170f8b87748bfcbafb6bccee75e49937b6eea124c728f` |
| `data/cholec80/videos/video09-timestamp.txt` | 2,281,846 | `95ad81f001be791ae28d1bd645054473d8ce0386c4f1c16a63050d97073df625` |
| `data/cholec80/zip_index.tsv` | 12,394 | `64847fd478d80f05246d6ce195f308dd25058c35d02319c1444c3fa21d53721e` |

Video03 extraction exited with a TLS EOF error. Video07 and video09 extraction processes were still running/retrying at report generation; their partial files were **not** used in the engine run. Logs: [03](cholec80_extract03.txt), [07](cholec80_extract07.txt), [09](cholec80_extract09.txt). Partial byte counts are a snapshot and can increase while those processes run. The current script starts a member afresh when rerun; it does not resume an existing `.part`.

Background process snapshot (venv launcher/child pairs can represent one logical download):

```json
[
  {
    "ProcessId": 41200,
    "ParentProcessId": 31004,
    "CommandLine": "\"C:\\Users\\22091\\Desktop\\surgassist_v6\\surgassist\\.venv\\Scripts\\python.exe\" -u scripts/03_remote_zip.py --url https://s3.unistra.fr/camma_public/datasets/cholec80/cholec80.zip --extract --any-type --pattern *video09* --out data/cholec80 --block-mb 8"
  },
  {
    "ProcessId": 3352,
    "ParentProcessId": 41200,
    "CommandLine": "\"C:\\Users\\22091\\Desktop\\surgassist_v6\\surgassist\\.venv\\Scripts\\python.exe\" -u scripts/03_remote_zip.py --url https://s3.unistra.fr/camma_public/datasets/cholec80/cholec80.zip --extract --any-type --pattern *video09* --out data/cholec80 --block-mb 8"
  },
  {
    "ProcessId": 11344,
    "ParentProcessId": 36676,
    "CommandLine": "\"C:\\Users\\22091\\Desktop\\surgassist_v6\\surgassist\\.venv\\Scripts\\python.exe\" -u scripts/03_remote_zip.py --url https://s3.unistra.fr/camma_public/datasets/cholec80/cholec80.zip --extract --any-type --pattern *video07* --out data/cholec80 --block-mb 8"
  },
  {
    "ProcessId": 49024,
    "ParentProcessId": 11344,
    "CommandLine": "\"C:\\Users\\22091\\Desktop\\surgassist_v6\\surgassist\\.venv\\Scripts\\python.exe\" -u scripts/03_remote_zip.py --url https://s3.unistra.fr/camma_public/datasets/cholec80/cholec80.zip --extract --any-type --pattern *video07* --out data/cholec80 --block-mb 8"
  }
]
```

## C. Implemented files and behavior

The specified documents were read before implementation: `docs/interfaces.md` sections 1–2, `tasks/1_STONE_live_engine.md` S3 and download table, and `scripts/03_remote_zip.py`. Initial reads at the supplied outer folder failed because the actual repository is nested under `surgassist/`; this was resolved before editing.

| Created file | Bytes |
|---|---:|
| `engine/__init__.py` | 74 |
| `engine/sources.py` | 5,337 |
| `engine/modules.py` | 1,110 |
| `engine/smoothing.py` | 1,134 |
| `engine/run_live.py` | 6,396 |
| `engine/README.md` | 1,913 |
| `tests/test_engine.py` | 9,473 |

- `VideoSource` captures on a dedicated thread, supports file/camera/RTSP-or-HTTP stream modes, timestamps arrivals with `time.time()`, and consumes a single newest-frame slot. Every overwritten unread frame increments `dropped`. File publication is paced with the file's reported FPS and a monotonic clock. Decoded future frames are not published early.
- `Module` defines `name`, `rate_hz`, `window`, and `predict(frames)`. The bounded history contains arrived analysis samples, oldest first, converted to RGB. A module waits for enough real past frames; no padding with future frames. Skipped/not-ready module outputs are `null`.
- `DebugBrightness` is the only installed runnable module. Its name is `debug_brightness`; it returns mean RGB channel intensity and `is_ai: false`. No surgical/AI result fields are synthesized. The interface documentation explicitly excludes every `debug_*` field from AI displays.
- `StableLabel(k=3,n=5,m=3)` needs k top-label votes in the most recent n steps; m consecutive misses end the stable label. A replacement can acquire stability when the old label expires. Only current/past updates are inspected.
- The CLI samples the newest frame on analysis ticks, schedules modules independently, appends and flushes JSONL immediately, atomically replaces `latest.jpg`, and writes an honest summary, including on runtime failure. Existing run logs are protected from accidental overwrite. Missed ticks are skipped without catch-up bursts.

Additional changed/created support files: `docs/interfaces.md` (documented diagnostic and summary fields), `scripts/03_remote_zip.py` (safe range reads and retries), `scripts/check_live_run.py` (independent 30-second/end observer), and `.gitignore` (local venv/cache/temp exclusions). Source changes and generated artifacts are under the supplied workspace. The fallback source was read from Downloads and copied into the repository; the original was not modified.

The implementation uses Python standard library, OpenCV and NumPy only. Pytest is for tests. Actual execution was on Windows; Linux was not execution-tested in this Windows session. Camera and stream forwarding/mode behavior were tested with mocked capture backends, not physical hardware or a live remote feed. For variable-frame-rate files, pacing uses OpenCV's reported nominal FPS.

## D. Tests and 120-second live verification

The final test command was:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_engine.py -q
```

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` prevented unrelated globally installed pytest plugins from being loaded. Test temporary files were directed into the repository's `.tmp` directory. **Full final pytest output:**

```text
..................                                                       [100%]
18 passed in 2.09s
```

The 18 test cases cover smoothing votes/window expiry/consecutive misses, one-slot replacement/drop accounting, threaded real-speed publication without future frames, causal module windows and rate limits, growing/flushed JSONL and required keys, EOF, invalid arguments, run preservation, error summaries, camera/stream forwarding, and rejection of ignored/malformed HTTP ranges before reading archive data. `python -m compileall -q engine tests scripts/03_remote_zip.py scripts/check_live_run.py` also exited successfully.

The requested Cholec80-specific playback could not be performed because no complete Cholec80 MP4 was available. Following the user's instruction to prioritize the other work, a real existing Downloads MP4 was copied to `data/fallback/existing_tutorial.mp4` and used instead. This is a tutorial recording, **not surgical data**. It was neither generated nor presented as Cholec80. Original source metadata:

```json
{
  "path": "C:\\Users\\22091\\Downloads\\\u4e2d\u5b87\u89c6\u89c9AI\u5de5\u5177\uff08\u8f6f\u4ef6\u7248\uff09\\\u8f6f\u4ef6\u7248\u6559\u7a0b.mp4",
  "bytes": 28075692,
  "opened": true,
  "fps": 30.00003158563022,
  "frames": 9498.0,
  "duration": 316.5996666666667,
  "copied_to": "data\\fallback\\existing_tutorial.mp4"
}
```

Actual CLI equivalent, run for 120 seconds at 2 Hz:

```powershell
.\.venv\Scripts\python.exe -m engine.run_live --source file --path data/fallback/existing_tutorial.mp4 --rate 2 --run-id task1 --max-seconds 120
```

The observer launched that CLI and independently counted lines during playback. Full timing observations are in [task1_live_observations.json](task1_live_observations.json).

| Observation | Seconds after CLI launch | JSONL lines |
|---|---:|---:|
| about_30_seconds | 30.056017 | 60 |
| end | 120.403821 | 240 |

The subprocess exited with code 0. Its loop ran 120.000278 seconds, produced 240 steps, and achieved 1.999995 Hz. Median arrival-to-output latency was 28.378 ms and P95 was 35.775 ms. Drops were 3359; these are intentionally replaced source frames when sampling approximately 30 FPS input at 2 Hz, not a count of lost analysis results.

All 240 JSON lines were parsed and checked for the required keys, correct mode, strictly increasing video times, consistent nonnegative latency arithmetic, debug-only results, and real-time progression. The video timestamp span was 119.466541 seconds versus 119.465943 seconds of arrival wall time. Median and P95 were independently recomputed from the log and matched the summary. `latest.jpg` was successfully decoded with OpenCV. Detailed checks: [task1_validation.json](task1_validation.json).

Exact contents of `runs/task1/summary.json`:

```json
{
  "run_id": "task1",
  "video_id": "existing_tutorial",
  "mode": "live_recorded",
  "steps": 240,
  "median_latency_ms": 28.377771377563477,
  "p95_latency_ms": 35.774827003479004,
  "dropped_frames": 3359,
  "actual_analysis_rate_hz": 1.9999953633441259,
  "elapsed_seconds": 120.00027819999741,
  "requested_rate_hz": 2.0,
  "source_fps": 30.00003158563022,
  "error": null
}
```

First three lines of `runs/task1/live.jsonl`, verbatim:

```jsonl
{"run_id": "task1", "video_id": "existing_tutorial", "t_video": 0.0, "t_wall_in": 1795788533.4104855, "t_wall_out": 1795788533.4183965, "latency_ms": 7.910966873168945, "mode": "live_recorded", "debug_brightness": {"mean_brightness": 167.96341592626635, "is_ai": false}}
{"run_id": "task1", "video_id": "existing_tutorial", "t_video": 0.4666661753351583, "t_wall_in": 1795788533.8756132, "t_wall_out": 1795788533.9040658, "latency_ms": 28.452634811401367, "mode": "live_recorded", "debug_brightness": {"mean_brightness": 167.98844464869282, "is_ai": false}}
{"run_id": "task1", "video_id": "existing_tutorial", "t_video": 0.9666656489085422, "t_wall_in": 1795788534.3778253, "t_wall_out": 1795788534.4038994, "latency_ms": 26.07417106628418, "mode": "live_recorded", "debug_brightness": {"mean_brightness": 167.9895361008987, "is_ai": false}}
```

`t_wall_out` is sampled immediately before append/flush, after prediction and JPEG writing; latency therefore includes sampling wait and these operations, but excludes the final JSON serialization/write overhead. This convention is documented in `docs/interfaces.md`.

## E. Failures, limitations, and outstanding work

1. **Outstanding:** Finish all three Cholec80 MP4s and all six phase/tool files, verify successful extraction/CRC, then perform the 120-second Cholec80 run under a new run ID (existing `task1` evidence is protected). Current successful 120-second evidence is fallback-only.
2. Default Python alias, initial isolated dependency download, certificate-chain validation, repeated TLS EOF errors and Windows curl timeout all occurred as described above. Primary download errors and successful index attempts are retained in `results/cholec80_zip_index_initial_error.txt`, `cholec80_zip_index_retry.txt`, `cholec80_zip_index_attempt3_error.txt`, and the extraction logs. A canonical-host probe returned HTTP 404; an HTTP probe closed without a response; a verified direct-address 1 MiB probe worked but did not solve slow/interrupted transfers. There was no HTTP-200/full-archive fallback.
3. The first engine test run failed one module-rate test: the first invocation after window warm-up was followed too soon by another scheduled invocation. Scheduling was corrected to use analysis ticks and a full module period after warm-up. The initial output is preserved in full below.
4. The added range-guard tests initially exposed a `None` header handling error in the simulated response. Header normalization was corrected; the final 18-case suite passed. That intermediate output is also preserved below.
5. Printing a fallback inventory containing Chinese filenames initially raised a Windows console `UnicodeEncodeError` after the inventory JSON had already been saved. Later commands used `PYTHONUTF8=1`; the saved inventory and copied source were valid. Direct local GitHub split retrieval failed with WinError 10061; the official JSON had already been read successfully through the web tool and is preserved as a normalized snapshot.
6. No Linux execution, real camera, live RTSP/HTTP feed, surgical model accuracy, or Cholec80 performance claim is made. Only the debug module exists. No future video frames were supplied to modules. Pause evaluation, model integrations and other S4–S6 features were outside this task's requested core.

Full first engine-test failure output (before the scheduling fix):

```text
........F.....                                                           [100%]
================================== FAILURES ===================================
_________________ test_live_jsonl_grows_and_has_required_keys _________________

tmp_path = WindowsPath('C:/Users/22091/Desktop/surgassist_v6/surgassist/.tmp/pytest-of-22091/pytest-0/test_live_jsonl_grows_and_has_0')

    def test_live_jsonl_grows_and_has_required_keys(tmp_path):
        path = make_video(tmp_path / "input.mp4", fps=20, count=30)
        probe = WindowProbe()
        source = VideoSource("file", path=str(path))
        observations, errors = [], []
        output = tmp_path / "runs" / "test" / "live.jsonl"
    
        def observer():
            while not finished.wait(0.1):
                if output.exists():
                    observations.append(len(output.read_text().splitlines()))
    
        finished = threading.Event()
        watcher = threading.Thread(target=observer)
        watcher.start()
        try:
            summary = run_live(source, "test", rate=8, max_seconds=1.2,
                               modules=[DebugBrightness(8), probe], runs_dir=tmp_path / "runs")
        finally:
            finished.set()
            watcher.join()
        rows = [json.loads(line) for line in output.read_text().splitlines()]
        assert len(rows) >= 7
        assert any(0 < count < len(rows) for count in observations)
        assert rows[0]["debug_window_probe"] is None  # no padding with future frames
        for row in rows:
            assert RESERVED <= row.keys()
            assert row["run_id"] == "test"
            assert row["video_id"] == "input"
            assert row["mode"] == "live_recorded"
            assert row["t_wall_in"] <= row["t_wall_out"]
            assert row["latency_ms"] == pytest.approx(
                1000 * (row["t_wall_out"] - row["t_wall_in"])
            )
            assert row["t_video"] <= row["t_wall_out"] - rows[0]["t_wall_in"] + 0.05
            assert row["debug_brightness"]["is_ai"] is False
            assert not {"general", "specialist", "parse", "flags"}.intersection(row)
        assert all(a["t_video"] < b["t_video"] for a, b in zip(rows, rows[1:]))
        assert 1 <= len(probe.calls) <= 3
>       assert all(b[0] - a[0] >= 0.38 for a, b in zip(probe.calls, probe.calls[1:]))
E       assert False
E        +  where False = all(<generator object test_live_jsonl_grows_and_has_required_keys.<locals>.<genexpr> at 0x000001C0F385F060>)

tests\test_engine.py:144: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_engine.py::test_live_jsonl_grows_and_has_required_keys - as...
1 failed, 13 passed in 3.01s
```

Full intermediate range-guard failure output (before header normalization):

```text
................F.                                                       [100%]
================================== FAILURES ===================================
________ test_remote_zip_never_reads_ignored_or_incorrect_range[None] _________

monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x000001DD7E7B28D0>
bad_header = None

    @pytest.mark.parametrize("bad_header", [None, "bytes 1-2/100"])
    def test_remote_zip_never_reads_ignored_or_incorrect_range(monkeypatch, bad_header):
        spec = importlib.util.spec_from_file_location(
            "remote_zip", Path(__file__).parents[1] / "scripts" / "03_remote_zip.py"
        )
        remote_zip = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(remote_zip)
        reads = []
    
        class Response:
            def __init__(self, initial):
                self.status = 206 if initial or bad_header else 200
                self.headers = {"Content-Range": "bytes 0-0/100" if initial else bad_header}
    
            def __enter__(self):
                return self
    
            def __exit__(self, *args):
                return False
    
            def geturl(self):
                return "https://example.invalid/large.zip"
    
            def read(self, count):
                reads.append(count)
                return b"x"
    
        requests = []
    
        def urlopen(request, timeout):
            initial = not requests
            requests.append(request)
            return Response(initial)
    
        monkeypatch.setattr(remote_zip.urllib.request, "urlopen", urlopen)
        remote = remote_zip.HttpRangeFile("https://example.invalid/large.zip")
        with pytest.raises(RuntimeError, match="ignored/changed Range"):
>           remote.readinto(bytearray(10))

tests\test_engine.py:257: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
scripts\03_remote_zip.py:125: in readinto
    chunk = self._block(i)[off: off + (n - got)]
            ^^^^^^^^^^^^^^
scripts\03_remote_zip.py:111: in _block
    data, _, _ = range_read(self.url, start, end, self.size)
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
scripts\03_remote_zip.py:48: in range_read
    match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", content_range)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

pattern = 'bytes (\\d+)-(\\d+)/(\\d+)', string = None, flags = 0

    def fullmatch(pattern, string, flags=0):
        """Try to apply the pattern to all of the string, returning
        a Match object, or None if no match was found."""
>       return _compile(pattern, flags).fullmatch(string)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       TypeError: expected string or bytes-like object, got 'NoneType'

..\..\..\AppData\Local\Programs\Python\Python313\Lib\re\__init__.py:172: TypeError
=========================== short test summary info ===========================
FAILED tests/test_engine.py::test_remote_zip_never_reads_ignored_or_incorrect_range[None]
1 failed, 17 passed in 2.15s
```
