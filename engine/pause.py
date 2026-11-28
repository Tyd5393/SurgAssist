"""Causal pause cards and JPG evidence from arrived prediction records."""

from collections import defaultdict
import json
import math
from pathlib import Path

import cv2

from .parse import observation_for

DISCLAIMER = "Research prototype. Not for clinical decisions."
CVS_NOTE = "Safety-view (CVS) check not enabled yet"


def read_records(run_dir: str | Path) -> list[dict]:
    records = []
    with (Path(run_dir) / "live.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                if line.endswith("\n"):
                    raise
                # A currently-appending final line is not a completed observation.
    if any(b["t_video"] <= a["t_video"] for a, b in zip(records, records[1:])):
        raise ValueError("run timestamps must be strictly increasing")
    return records


def source_video(run_dir: Path) -> Path | None:
    local = run_dir / "video.mp4"
    if local.is_file():
        return local
    config = run_dir / "run_config.json"
    if config.is_file():
        name = json.loads(config.read_text(encoding="utf-8")).get("video_path")
        if name and Path(name).is_file():
            return Path(name)
    return None


def save_frame(video: Path, second: float, output: Path, frame_index: int | None = None) -> float:
    """Decode the exact index, rounding down by default so evidence is never future."""
    capture = cv2.VideoCapture(str(video))
    try:
        fps = capture.get(cv2.CAP_PROP_FPS)
        if not capture.isOpened() or not math.isfinite(fps) or fps <= 0:
            raise ValueError("source video cannot be opened or has invalid FPS")
        index = math.floor(second * fps + 1e-7) if frame_index is None else frame_index
        if index < 0 or index / fps > second + 1e-8:
            raise ValueError("evidence frame would be after the requested time")
        if not capture.set(cv2.CAP_PROP_POS_FRAMES, index):
            raise ValueError(f"cannot seek frame {index}")
        ok, pixels = capture.read()
        if not ok:
            raise ValueError(f"cannot decode frame at {second}s")
        if round(capture.get(cv2.CAP_PROP_POS_FRAMES)) - 1 != index:
            raise ValueError("decoder did not return the requested frame index")
        if not cv2.imwrite(str(output), pixels):
            raise OSError(f"cannot write {output}")
        return index / fps
    finally:
        capture.release()


def stable_action(row: dict) -> tuple[int, str] | None:
    specialist = row.get("specialist") or {}
    stable = specialist.get("triplet_stable")
    if not specialist.get("active", True) or not stable:
        return None
    text = (row.get("parse") or {}).get("observation") or observation_for(
        tuple(stable[k] for k in ("instrument", "verb", "target")))
    return int(stable["class_id"]), text


def make_pause_card(run_dir: str | Path, t: float, window_sec: float = 30) -> dict:
    if not math.isfinite(t) or t < 0 or not math.isfinite(window_sec) or window_sec <= 0:
        raise ValueError("pause time must be nonnegative and window positive, both finite")
    directory = Path(run_dir)
    # Future records are removed before state aggregation, scoring or evidence selection.
    rows = [row for row in read_records(directory) if row["t_video"] <= t]
    if rows and rows[-1].get('display_mode')=='live':
        raise ValueError('Pause-and-review is available in teaching mode only')
    start = max(0.0, t - window_sec)
    before = [row for row in rows if row["t_video"] <= start]
    selected = before[-1:] + [row for row in rows if row["t_video"] > start]
    timeline = []
    for index, row in enumerate(selected):
        action = stable_action(row)
        left = max(start, row["t_video"])
        right = min(t, selected[index + 1]["t_video"] if index + 1 < len(selected) else t)
        if action is None or right <= left:
            continue
        class_id, text = action
        if timeline and timeline[-1]["class_id"] == class_id and abs(timeline[-1]["end"] - left) < 1e-7:
            timeline[-1]["end"] = right
        else:
            timeline.append({"start": left, "end": right, "action": text, "class_id": class_id})
    durations = defaultdict(float)
    for item in timeline:
        durations[item["action"]] += item["end"] - item["start"]
    summary = (f"Last {t - start:g} s: " + "; ".join(f"{action} ({seconds:.1f} s)" for action, seconds in durations.items())
               if durations else f"Last {t - start:g} s: no stable action available.")
    within = [row for row in rows if start <= row["t_video"] <= t]
    flags = [{**flag, "t": row["t_video"]} for row in within for flag in (row.get("flags") or [])]
    candidates = [row for row in within if stable_action(row) is not None]

    def rank(row):
        top = (row.get("specialist") or {}).get("triplets_top") or []
        return bool(row.get("flags")), float(top[0]["score"]) if top else 0, row["t_video"]

    ranked = sorted(candidates, key=rank, reverse=True)
    best = []
    for row in ranked:
        if all(abs(row["t_video"] - other["t_video"]) >= 1 for other in best):
            best.append(row)
        if len(best) == 3:
            break
    if len(best) < min(3, len(ranked)):
        for row in ranked:
            if row not in best:
                best.append(row)
            if len(best) == 3:
                break
    best.sort(key=lambda row: row["t_video"])
    video = source_video(directory)
    token = f"{t:.6f}".rstrip("0").rstrip(".")
    evidence_times, evidence_files, extraction_errors = [], [], []
    if video is not None:
        for index, row in enumerate(best, 1):
            name = f"pause_{token}_evidence_{index}.jpg"
            try:
                actual = save_frame(video, row["t_video"], directory / name)
                evidence_times.append(actual)
                evidence_files.append(name)
            except (ValueError, OSError) as exc:
                extraction_errors.append(str(exc))
    elif best:
        extraction_errors.append("Source video is unavailable; evidence images were not generated.")
    citations = [f"At {row['t_video']:.1f} s, {stable_action(row)[1]}" for row in best]
    cvs = (rows[-1].get("specialist") or {}).get("cvs") if rows else None
    if cvs is not None and cvs.get("t_scored", float("inf")) > t:
        cvs = None
    threshold_phrase=("Endoscapes validation thresholds (teaching/review only)"
                      if cvs and str(cvs.get("threshold_status","")).startswith("validated on Endoscapes val") else "provisional thresholds")
    cvs_note = ("CVS at " + f"{cvs['t_scored']:.1f} s: " + ", ".join(f"{k.upper()} {cvs[k]:.3f}" for k in ("c1", "c2", "c3"))
                + (f"; all criteria above {threshold_phrase}." if cvs["all_met"] else f"; not all criteria above {threshold_phrase}.")
                if cvs else CVS_NOTE + ".")
    explanation = " ".join(citations + [cvs_note])
    if flags:
        explanation += " Review prompts at " + ", ".join(f"{flag['t']:.1f} s" for flag in flags) + "."
    if extraction_errors:
        explanation += " " + " ".join(extraction_errors)
    card = {"run_id": directory.name, "t_video": t, "window_sec": window_sec,
            "summary": summary, "timeline": timeline, "cvs": cvs, "flags": flags,
            "explanation": explanation, "evidence_frames": evidence_times,
            "evidence_frame_files": evidence_files, "disclaimer": DISCLAIMER}
    if rows and 'display_mode' in rows[-1]:
        last=rows[-1]
        from .safety import GUIDELINE
        card['guideline']=GUIDELINE
        if last.get('safety'):
            card['explanation']=' '.join(citations+[last['safety']['status_text'],GUIDELINE])
            card['safety_summary']=last['safety'].get('suppressed_triggers',[])
        card.update(display_mode=last['display_mode'],phase=last.get('phase'),next_step=last.get('next_step'),
                    safety=last.get('safety'),cvs_checklist=last.get('cvs_checklist'),general=last.get('general'))
    temporary = directory / f"pause_{token}.tmp"
    temporary.write_text(json.dumps(card, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(directory / f"pause_{token}.json")
    return card
