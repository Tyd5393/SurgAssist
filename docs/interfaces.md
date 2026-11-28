# Shared formats (v2, live system)

Everything the four of us exchange is a plain file in one of these formats. If you need a new
field, add it here first and tell Stone.

Task 2 Rendezvous extension: `--modules rendezvous` populates `specialist`
with `active: true`, `triplets_top` (five entries, each with the integer
`class_id`, instrument, verb, target and sigmoid score), `instrument_scores`
(six named tools), `model: rendezvous_cholect50_challenge`, and
`checkpoint_sha256`. Task 2 leaves `cvs`, `general`, `parse`, and `flags` null;
the task-3 additions below supersede this for new runs.
`--modules` accepts a comma list and defaults to `debug_brightness`, preserving
the original debug-only output. `--source-video` and `--source-offset-sec`, when
supplied, are copied into every result line and the run summary. They are
provenance only: `t_video` always stays relative to the played file.

Task 3: `--modules rdv` is an alias for `rendezvous`. `--procedure`
defaults to `cholecystectomy`. New specialist runs add `procedure.selected`
(suggested fields remain null) and `specialist.triplet_stable`, either null or
the canonical CSV class ID/instrument/verb/target after StableLabel(3,5,3).
`parse.observation` is null until stability; `likely_goal` is verbatim from the
first exact matching `yes` row of goal_table_checked.csv, otherwise null.
Duplicate teaching rows use the first matching row deterministically.
Confidence high>=0.6/medium>=0.35/else low uses the current raw top-one score;
these provisional thresholds are in configs/parse.yaml, not test-set tuned.
`flags` is a list (possibly empty); clip_review_v1 uses stable clipper,
cholecystectomy only, and a 30-second video-time cooldown. Its wording is
provisional; it does not infer CVS values or a safety violation. Other selected
procedures produce specialist.active=false. `general` and `cvs` remain null.

`run_config.json` records source video path, FPS, rate, procedure, selected
modules and actual model device. For portable playback the run's `video.mp4`
takes precedence over that source path. `summary.json` additionally records
the procedure and model device. The pause timeline holds each observed stable
state until the next arrived record or requested pause time, including a known
state just before the window boundary. Null stable states create gaps; their
durations are never assigned to an action. Evidence times use decoded frame
timestamps <= the request and corresponding source record; JPG filenames are
in the additional `evidence_frame_files` list. CVS is null, and the explanation
explicitly states that its check is not enabled. Incomplete final JSONL lines
are ignored while a live writer is appending.

## 1. Live results stream: `runs/<run_id>/live.jsonl`

Engine v0 diagnostic extension: `debug_brightness` contains `mean_brightness`
(mean of RGB channel values, 0–255) and `is_ai: false`. All `debug_*` fields are
diagnostics and must be excluded from AI-result displays. The debug-only engine
does not populate `general`, `specialist`, `parse`, or `flags`. Each module is
written under its own name; a `null` value means it was not due or lacked enough
past samples on that step. Module windows contain only arrived analysis samples,
oldest first, converted to RGB; they are not windows of every source frame.
`t_wall_out` is sampled immediately before appending/flushing the JSON line, after
module execution and JPEG writing. `summary.json` reports `steps`,
`median_latency_ms`, `p95_latency_ms`, `dropped_frames`,
`actual_analysis_rate_hz` (steps / elapsed analysis-loop seconds), source FPS,
elapsed seconds, requested rate and any runtime error. Drops count only unread
frames replaced in the source's one-slot buffer. Stable labels require k votes
in the last n steps and expire after m consecutive misses; a replacement is
acquired only after the old label expires. Reusing a run ID with an existing
`live.jsonl` is rejected to preserve evidence.

The live engine appends one line per analysis step (2 to 5 lines per second). The web page reads it
while it grows. Review mode reads the finished file.

```json
{
  "run_id": "2026-11-27T1300_case13",
  "video_id": "cholec80_13_clip",
  "t_video": 50.0,
  "t_wall_in": 1764273600.120,
  "t_wall_out": 1764273600.310,
  "latency_ms": 190,
  "mode": "live_recorded",
  "procedure": {"selected": "cholecystectomy", "suggested": "cholecystectomy", "suggested_score": 0.71},
  "general": {
    "model": "surgclip_b_slam_head_v1",
    "action_probs": {"Abdominal Entry": 0.01, "Use Clip": 0.81, "Hook Cut": 0.05, "Suturing": 0.01,
                     "Panoramic View": 0.04, "Local Panoramic View": 0.05, "Suction": 0.03},
    "action": "Use Clip",
    "action_stable": "Use Clip"
  },
  "specialist": {
    "active": true,
    "triplets_top": [{"instrument": "clipper", "verb": "clip", "target": "cystic_duct", "score": 0.77}],
    "boxes": [{"instrument": "clipper", "score": 0.93, "box_xyxy": [110, 90, 210, 180], "method": "rdv_cam_weak"}],
    "cvs": {"model": "swincvs_frozen", "c1": 0.31, "c2": 0.55, "c3": 0.20, "all_met": false, "t_scored": 49.2}
  },
  "parse": {
    "observation": "Clip applier is clipping the cystic duct.",
    "likely_goal": "Securing the duct before it is divided.",
    "confidence": "high"
  },
  "flags": [{"type": "review", "text": "Clipping recognized while safety-view evidence is low.", "rule": "cvs_before_clip_v1"}]
}
```

Rules:
- **Timestamps:** `t_video` = seconds from the start of **the file being played** in the web player. If that file is a clip cut from a longer video, also write `source_video` and `source_offset_sec` (e.g. the 90-second clip starts at 330 s of Cholec80 video 13, so its 00:50 = 06:20 in the original). The web page only uses `t_video`.
- Fields a module doesn't produce yet are written as `null` (never a guess); the web page shows "Not enabled". `latency_ms` = time from the frame arriving to its result being written.
- `mode` is one of `live_recorded` (a file played at real speed), `live_camera` (webcam, capture card or stream), `offline` (fastest possible, not real time). The UI shows it.
- `action` = raw top class this step. `action_stable` = after smoothing over past steps only.
- `specialist.active` is false for non-gallbladder procedures; then `triplets_top` and `cvs` are omitted.
- `observation` and `likely_goal` are always separate strings: the first is what the models saw, the second is an inference.

## 2. Pause evaluation card: `runs/<run_id>/pause_<t>.json`

Written when the user presses "Pause and evaluate" at time `t`. Uses only frames up to `t`.

```json
{
  "run_id": "...", "t_video": 312.0, "window_sec": 30,
  "summary": "Last 30 s: Hook Cut (18 s), Use Clip (6 s).",
  "timeline": [{"start": 282.0, "end": 300.0, "action": "Hook Cut"}, {"start": 306.0, "end": 312.0, "action": "Use Clip"}],
  "cvs": {"c1": 0.31, "c2": 0.55, "c3": 0.20, "t_scored": 297.0, "all_met": false},
  "flags": [{"type": "review", "text": "...", "t": 306.0}],
  "explanation": "The clip applier appeared at 306 s. The safety-view scores in the previous 30 s stayed below threshold for C1 and C3, so review is suggested.",
  "evidence_frames": [297.0, 306.0, 310.0],
  "disclaimer": "Research prototype. Not for clinical decisions."
}
```

## 3. Teaching data (med student → builder)

- `teaching/goal_table.csv`: `instrument,verb,target,general_action,likely_goal,review_prompt`
- `teaching/cvs_quiz.json`: list of `{"image": "...", "question": "...", "answers": {"C1": 1, "C2": 0, "C3": 1}, "explanation": "..."}`
- `teaching/comments.jsonl` (written by the web page): `{"video_id", "t_video", "author", "text", "created"}`
- `teaching/review_sheet.csv`: `run_id,t_video,model_output,verdict(correct|wrong|unsure),reason`

## 4. Training outputs (compute partner → Stone)

```
models/general_action/
  head.pt            trained head weights
  config.json        base model name, input frames, frame rate, class list, preprocessing
  predict.py         predict(frames: list of RGB numpy arrays, oldest first) -> {class: prob}
  MODEL_CARD.md      data, split, metrics, known failures
results/general_action/<run_id>/metrics.json
```
`predict()` must only use the frames it is given, which are the most recent ones (causal).

## 5. Results for slides: `results/RESULTS.md`

Every number on a slide comes from this file. Each row: metric, value, split, number of patients or videos, run id.

## 6. Task 4 live overlay extensions

`specialist.boxes` is an array of `{instrument, score, box_xyxy, method}`.
Coordinates are original input-image pixels, half-open `[x1,y1,x2,y2]`.
Method `rdv_cam_weak` means **approximate location from the model's attention map, not a trained detector**.
Fixed defaults: presence score 0.5, 3 of 5 causal votes, expiration after 3 misses,
CAM fraction 0.5, largest connected component, past-only EMA alpha 0.5.
An absent/negative CAM yields no box. A current score below 0.5 also removes its
box and EMA, even while the presence vote is waiting to expire. The additive
`instrument_presence_stable` contains `{present,score}` for each of six tools;
`present` is the stabilized boolean, while `score` is the current sigmoid score.

`specialist.cvs` is null during warm-up/unavailability, otherwise it contains
lowercase `c1,c2,c3`, `all_met`, `t_scored`, `thresholds`, `threshold_status`,
`input_times`, model and checkpoint hash. Endoscapes numbering: C1 two structures
entering the gallbladder, C2 hepatocystic triangle cleared, C3 cystic plate.
All three probabilities must exceed their thresholds **in one scoring step**;
independent maxima never establish confirmation. Defaults are 0.5 and
`provisional, not validated`. No threshold was fitted on Case07/09 or a test set.
SwinCVS runs at 1 Hz using current plus four approximately 1-second-spaced past
analysis samples (latest sample at/before each target, maximum lag 0.3 s); no
future frames, duplicated warm-up padding, or hidden recurrent state across windows.
Between CVS steps the previous object is held, preserving its original `t_scored`.
The pause card includes the last available causal object, with explanatory text.

`clip_review_v2` is the default for cholecystectomy. A stable top triplet with
instrument `clipper` checks simultaneous CVS confirmation in the last 60 s,
with a 30 s trigger cooldown. `evidence.cvs_max_last_60s` is descriptive only.
The v2 flag is `review` when no same-step confirmation exists, or `info` when it
does. Without usable CVS history it falls back to the preserved v1 review text.
Wording remains provisional pending medical-student review.

`latest_overlay.jpg` is atomically replaced every specialist analysis step;
the web page may display it, or draw the same boxes/bars from `live.jsonl`.
`--show` opens the OpenCV view. `--source camera:0` accepts the camera/capture-card
path. Offline `python -m engine.overlay --run RUN --out OUTPUT.mp4` renders
1920x1080 at source FPS, choosing only the newest row with `t_video <= frame time`
and holding it between analyses. Review banners last 5 s. Timelines show only
arrived stable actions; no phase/tool ground truth feeds the renderer or inference.
Overlay video time and displayed latency are from the held current analysis row.
The live displayed latency is measured before overlay generation; final JSON
`latency_ms` includes overlay/JPEG generation and input-frame age. JSON
`timings_ms` and summary `module_latency_ms` include RDV (with boxes), its separate
network/preprocess and box sub-times, CVS, parse/rules, and overlay/JPEG.
Dropped frames count unread 25-fps source frames deliberately replaced while
sampling around 5 Hz, plus any overload; they are not all missed analysis deadlines.
The debug-only pipeline remains unchanged and produces no AI overlay.

## 7. Task 5 trained detector and fused-presence review

Enable `--modules rdv,det,cvs` (RDV/detector5Hz, CVS1Hz). With `det` enabled,
`specialist.boxes` contains **trained detector** boxes with
`method: "surgassist_yolo"`; `specialist.boxes_attention` preserves the weak CAM
boxes. Each detector box is in original image pixels and has instrument,score,
box_xyxy,method. Multiple objects of the same class remain distinct. Association
uses greedy maximum IoU against prior same-class boxes (no tuned gating cutoff),
with past-only EMA alpha0.5. No boxes are predicted through absence. Coordinates
are rounded only for serialization/display.

`specialist.detector` records model/checkpoint hash, validation-selected
confidence/NMS settings and unsmoothed `boxes_raw` above that confidence.
`instrument_presence_detector` stores `{present,score}` for each of seven tools:
grasper,bipolar,hook,scissors,clipper,irrigator,specimen_bag. Presence uses the
required3-of-5 causal analysis-step votes and expires after3 misses; score is
the maximum current detection confidence (0 if no current box), even if the
stable boolean is still waiting to expire. `instrument_presence_stable` retains
the separate six-tool RDV state.

`specialist.clipper_fused` = RDV stable clipper present AND detector stable
clipper present. `clip_review_v3` uses this presence, regardless of which
instrument has the highest triplet. v1/v2 classes remain available; RDV-only
selection retains v2. The v3 unavailable-CVS fallback keeps v1 wording, records
`fallback_rule: clip_review_v1`, and still requires fused presence. All trigger
types have30s cooldown and the same past60s simultaneous-CVS logic.

The shift from top-triplet to fused presence was proposed AFTER seeing Task4's
Case09 delay; it is an engineering revision, not a prospectively untouched
evaluation. Detector confidence/NMS are selected only on video-disjoint M2CAI
validation;07/09/13 are fixed diagnostic checks, never threshold-tuning data.

`specialist.cvs_max_last_60s` is the per-criterion maximum in the rule's causal
window, or null when no usable scores exist. Blue markers show these maxima
with legend `| best in last 60 s`. Independent maxima are **not joint CVS
confirmation**: the rule still requires all three thresholds in one scoring
step. `cvs_simultaneous_confirmed_last_60s` separately states that joint condition.
The live/offline caption identifies the SurgAssist detector trained on
m2cai16-tool-locations. CVS probabilities/thresholds retain Task4's unvalidated
status; Task5 downloads Endoscapes but does not extract or calibrate it.

## 8. Task 7 CVS threshold validation (supersedes historical Task4/5 defaults)

Current CVS operating thresholds and preprocessing are read from `configs/cvs.yaml`.
After Task7 validation they carry `validation_status: validated on Endoscapes val, task 7`.
Each live `specialist.cvs` object includes its actual `thresholds`, `threshold_status`
and `preprocessing` (`live` or `training`). Consumers must use the values in that
record, rather than assuming0.5; historical logs retain their historical settings.
The renderer draws per-criterion ticks and shows VAL cutoffs after validation.

Task7 compares the original standalone transform and original training transform
on Endoscapes VAL only, then freezes the higher-mAP variant and independent
per-criterion maximum-balanced-accuracy cutoffs before the single TEST pass.
The released checkpoint already used VAL for best-epoch selection; that split
is not fully independent. The independent result is the once-scored TEST set.
The training transform includes upstream's reversed normalization mean/std,
in addition to CenterCrop480 then Resize384; both variants use per-image min-max.

Sequence timestamps are numerical, same-video, five past/current images exactly1s
apart, no warm-up padding. Full official split JPEG lists fix missing context in
the older `all` catalog. The source helper's final-window omission is retained;
it excludes no labeled last frames. See Task7 data/sequence audit for counts.

Threshold-only replay of retained v2 logs changes no probabilities and performs
no inference. Those probabilities still use the old live transform; if the
selected transform changes, the replay is a counterfactual threshold check,
not equivalent to newly scored v3 live runs. Independent historical maxima
still do not prove simultaneous three-criterion confirmation.

CVS outputs and review flags are a teaching/review aid, not a clinical safety
decision. VAL-fitted operating thresholds do not establish clinical validity
or probability calibration.

## 9. Task 6: live general action layer

Task 7 was completed first. `--modules rdv,det,cvs,general` adds the frozen
official SurgCLIP-B encoder with the supplied SLAM linear head. Source and
asset hashes are recorded in results/task6_setup.json and the Task6 report.
Use full/linear_head.npz if that directory exists, otherwise pilot; missing or
incompatible full exports fail explicitly. Head selection is frozen per run.

`general` is an object on every line when enabled, including warm-up:

```json
{"action":"UseClipper","label_plain":"Clip applying","prob":0.4,
 "zero_shot_action":"HookCut","stable":"UseClipper","head":"pilot",
 "t_scored":12.0,"stable_label_plain":"Clip applying","stable_prob":0.4}
```

This is a schema example, not measured data. Actions use the NPZ class order
and canonical class identifiers. `action_probs` and `zero_shot_probs` each
contain all seven probabilities. `action`, `label_plain`, `prob` describe raw
top-one; `stable` (also `action_stable`) is a canonical class or null after
StableLabel(k=3,n=5,m=3). The overlay shows `stable_label_plain` and its CURRENT
`stable_prob`, so a held label is never paired with another class's confidence.
No vote is added when the same completed result is reused on multiple rows.
Warm-up values and t_scored are null, with head/hash provenance still present.

For each approximately 1Hz submission, a capture-side full-rate history supplies
frames in (t_scored-1.2,t_scored]. At 25fps this is 30 frames. At least16 real
frames and a complete window are required. Select16 using NumPy's integer
linspace, exactly as official VideoPreprocessor uniform sampling. Use official
RGB bicubic224x224 and mean/std0.5; never use its centered path-loading mode.
`input_times`, `input_frame_count`, `window_start` expose the causal input.
The current source publishes frames at their real time, even if decoded early.

TimeSformer returns pooled features [B,T,768]; temporal mean then L2 normalize
to768 dimensions for softmax(x @ coefficients.T + intercept). Zero-shot uses
the unnormalized per-frame pooled vectors through vision_proj and get_sim with
the seven fixed task prompts and projected text vectors, using get_sim's
default temperature1.0 exactly as the task's partner API call (the model handles
normalization/temporal similarity averaging). No head training or demo tuning.

A single background worker performs general inference; at most one job is in
flight. Specialist ticks poll completed results, retaining the previous result
until another completes. Thus t_scored is the INPUT endpoint, not completion
time; general is delayed and can differ from current specialist evidence.
`timings_ms.general` records worker wall time and `general_result_age` records
the age on first emission, both only once per newly completed result. These
overlap the specialist path and must not be summed into its latency. Worker
exceptions propagate. Summary records submitted/emitted counts; a final job
may finish during shutdown without any later row to emit it.

The sidebar block between LIKELY GOAL and CVS reads GENERAL ACTION / any
laparoscopic procedure, with the stable label, score, pilot/full note and score
timestamp. This is action recognition across the supplied vocabulary, not
proof of performance on every procedure. Cholec80 directional agreement is
model consistency, not accuracy. Missing partner parity/other-procedure clips
must be reported as unavailable, never replaced by fabricated validation.
