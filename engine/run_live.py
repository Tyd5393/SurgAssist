"""Run with: python -m engine.run_live --source file --path VIDEO.mp4 --rate 2."""

import argparse
from collections import deque
import json
import math
from pathlib import Path
import re
import time

import cv2
import numpy as np

from .modules import DebugBrightness, Module
from .sources import VideoSource
from .smoothing import StableLabel


RESERVED = {"run_id", "video_id", "t_video", "t_wall_in", "t_wall_out", "latency_ms", "mode"}


def causal_sequence(history, t_video, offsets, max_lag=0.3):
    """Select the latest arrived sample at/before each requested time; no padding."""
    selected = []
    for offset in offsets:
        target = t_video + offset
        eligible = [(t, image) for t, image in history if t <= target + 1e-9]
        if not eligible or target - eligible[-1][0] > max_lag + 1e-9:
            return None
        selected.append(eligible[-1])
    return selected


def publish_preview(temporary, destination):
    """Skip one preview update if a Windows reader is holding the old image."""
    try:
        temporary.replace(destination)
    except PermissionError as exc:
        if getattr(exc, 'winerror', None) not in {5, 32, 33} or not destination.is_file():
            raise


def run_live(source: VideoSource, run_id: str, rate: float = 2,
             max_seconds: float | None = None, modules: list[Module] | None = None,
             runs_dir: str | Path = "runs", source_video: str | None = None,
             source_offset_sec: float | None = None, procedure: str = "cholecystectomy",
             show: bool = False, overlay: bool = True, display_mode: str | None = None, stop_file: str | Path | None = None) -> dict:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", run_id):
        raise ValueError("run_id must be a simple name, without path separators")
    if not math.isfinite(rate) or rate <= 0:
        raise ValueError("rate must be positive and finite")
    if max_seconds is not None and (not math.isfinite(max_seconds) or max_seconds <= 0):
        raise ValueError("max_seconds must be positive and finite")
    if source_video is not None and not source_video.strip():
        raise ValueError("source_video cannot be blank")
    if source_offset_sec is not None and (not math.isfinite(source_offset_sec) or source_offset_sec < 0):
        raise ValueError("source_offset_sec must be nonnegative and finite")
    provenance = {}
    if source_video is not None:
        provenance["source_video"] = source_video
    if source_offset_sec is not None:
        provenance["source_offset_sec"] = source_offset_sec
    modules = [DebugBrightness(rate)] if modules is None else modules
    names = [module.name for module in modules]
    if len(set(names)) != len(names) or (RESERVED | {
        "source_video", "source_offset_sec", "procedure", "general", "parse", "flags", "phase", "next_step", "safety", "cvs_checklist", "display_mode"
    }).intersection(names):
        raise ValueError("module names must be unique and cannot replace required keys")
    output_dir = Path(runs_dir) / run_id
    output_dir.mkdir(parents=True, exist_ok=True)
    # Refuse to mix runs or overwrite existing evidence.
    history = deque(maxlen=max((module.window for module in modules), default=1))
    timed_history = deque()
    last_cvs = None
    timing_samples = {}
    due: dict[str, float] = {}
    latencies: list[float] = []
    video_id = Path(source.path).stem if source.mode == "file" else (
        f"camera_{source.index}" if source.mode == "camera" else "stream"
    )
    mode = "live_recorded" if source.mode == "file" else "live_camera"
    display_mode=display_mode or ('teaching' if source.mode=='file' else 'live')
    if display_mode not in {'live','teaching'}:raise ValueError('mode must be live or teaching')
    error: str | None = None
    if not procedure.strip():
        raise ValueError("procedure cannot be blank")
    specialist_enabled = "specialist" in names
    general_enabled = "general_action" in names
    if general_enabled:
        source.retain_history_sec = 2.5
    model_device = next((str(getattr(m, "device", "mock")) for m in modules if m.name == "specialist"), None)
    if specialist_enabled:
        from .parse import build_parse, load_goal_table
        from .rdv_runtime import triplet_labels
        from .safety import SafetyController
        import yaml

        labels, goals = triplet_labels(), load_goal_table()
        cvs_module = next((m for m in modules if m.name == "cvs"), None)
        stabilizer = StableLabel(k=3, n=5, m=3)
        cvs_settings=yaml.safe_load((Path(__file__).resolve().parents[1]/'configs/cvs.yaml').read_text())
        safety=SafetyController(getattr(cvs_module,'thresholds',cvs_settings['thresholds']),
                                getattr(cvs_module,'possible_thresholds',cvs_settings.get('possible_thresholds',cvs_settings['thresholds'])),display_mode)
        if overlay:
            from .overlay import OverlayRenderer
            renderer = OverlayRenderer(run_dir=output_dir)
    started = time.monotonic()
    with (output_dir / "live.jsonl").open("x", encoding="utf-8", buffering=1) as log:
        try:
            source.start()
            config = {"run_id": run_id, "video_path": str(Path(source.path).resolve()) if source.mode == "file" else (str(source.record_path) if getattr(source,"record_path",None) else None),
                      "source_fps": source.fps, "rate_hz": rate, "procedure": procedure,
                      "modules": names, "model_device": model_device,"display_mode":display_mode, **provenance}
            (output_dir / "run_config.json").write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
            started = time.monotonic()
            due = {name: started for name in names}
            tick = started
            deadline = started + max_seconds if max_seconds is not None else float("inf")
            while time.monotonic() < deadline and not (stop_file and Path(stop_file).exists()):
                delay = min(tick, deadline) - time.monotonic()
                if delay > 0:
                    time.sleep(delay)
                if time.monotonic() >= deadline:
                    break
                frame = source.read_newest(timeout=min(0.1, max(0.0, deadline - time.monotonic())))
                if frame is None:
                    if source.done:
                        break
                    # Initial capture can take longer than one sampling period.
                    tick += 1 / rate
                    continue
                rgb = cv2.cvtColor(frame.image, cv2.COLOR_BGR2RGB)
                history.append(rgb)
                timed_history.append((frame.t_video, rgb))
                while timed_history and timed_history[0][0] < frame.t_video - 5:
                    timed_history.popleft()
                outputs: dict = {}
                timings = {}
                for module in modules:
                    outputs[module.name] = None
                    if getattr(module,"asynchronous",False):
                        from .modules_general import window_frames
                        completed=module.poll(frame.t_video)
                        if completed is not None:
                            timings['general']=completed['inference_ms']
                            timings['general_result_age']=1000*(frame.t_video-completed['t_scored'])
                        if tick+1e-9>=due[module.name]:
                            selected=window_frames(source.past_frames(frame.t_video),frame.t_video,module.window_sec)
                            if selected is not None and module.submit(selected,frame.t_video):
                                due[module.name]=tick+1/module.rate_hz
                        outputs[module.name]=module.latest
                        continue
                    if len(history) >= module.window and tick + 1e-9 >= due[module.name]:
                        inputs = list(history)[-module.window:]
                        if hasattr(module, "sequence_offsets_sec"):
                            selected = causal_sequence(timed_history, frame.t_video, module.sequence_offsets_sec,
                                                       module.max_sampling_lag_sec)
                            if selected is None:
                                continue
                            module.input_times = [t for t, _ in selected]
                            inputs = [image for _, image in selected]
                        begin = time.perf_counter()
                        outputs[module.name] = module.predict(inputs)
                        timings[module.name] = (time.perf_counter() - begin) * 1000
                        timings.update(getattr(module, "last_timings_ms", {}))
                        if module.name == "cvs":
                            outputs[module.name]["t_scored"] = frame.t_video
                            last_cvs = outputs[module.name]
                        if module.name == "specialist":
                            outputs[module.name] = {"active": True, **outputs[module.name]}
                        due[module.name] = tick + 1 / module.rate_hz
                outputs.pop("cvs", None)
                detector=outputs.pop("detector",None)
                if general_enabled:
                    outputs['general']=outputs.pop('general_action')
                if general_enabled or specialist_enabled:outputs['display_mode']=display_mode
                if specialist_enabled:
                    begin = time.perf_counter()
                    specialist = outputs.get("specialist")
                    raw_top = (specialist or {}).get("triplets_top") or []
                    stable_id = stabilizer.update(str(raw_top[0]["class_id"]) if raw_top and procedure == "cholecystectomy" else None)
                    if specialist is not None:
                        if procedure != "cholecystectomy":
                            specialist = outputs["specialist"] = {"active": False}
                        else:
                            stable = None
                            if stable_id is not None:
                                class_id = int(stable_id)
                                instrument, verb, target = labels[class_id]
                                stable = {"class_id": class_id, "instrument": instrument, "verb": verb, "target": target}
                            specialist["triplet_stable"] = stable
                            specialist["cvs"] = last_cvs
                            if "detector" in names:
                                specialist["boxes_attention"]=specialist.get("boxes",[])
                                specialist["boxes"]=(detector or {}).get("boxes",[])
                                specialist["instrument_presence_detector"]=(detector or {}).get("instrument_presence_stable")
                                specialist["detector"]={key:value for key,value in (detector or {}).items()
                                                        if key not in {"boxes","instrument_presence_stable"}}
                                rdv_present=(specialist.get("instrument_presence_stable") or {}).get("clipper",{}).get("present",False)
                                det_present=((detector or {}).get("instrument_presence_stable") or {}).get("clipper",{}).get("present",False)
                                specialist["clipper_fused"]=bool(rdv_present and det_present)
                    state=safety.update(specialist,procedure,frame.t_video)
                    documentation=state.pop('documentation_request')
                    if documentation:
                        if abs(documentation['t_scored']-frame.t_video)>1e-7:raise ValueError('Documentation must use actual CVS scoring frame')
                        target=output_dir/documentation['file']
                        if target.exists():raise FileExistsError(target)
                        if not cv2.imwrite(str(target),frame.image):raise OSError('Failed to document CVS frame')
                        safety.documentation.append(documentation)
                    if state['flags'] and display_mode=='teaching':
                        selected=causal_sequence(timed_history,frame.t_video,(-2.,-1.,0.),max_lag=.3)
                        selected=selected or [(frame.t_video,rgb)]
                        evidence_files=[];evidence_times=[]
                        for index,(second,pixels) in enumerate(selected,1):
                            name=f'alert_{frame.t_video:.3f}_evidence_{index}.jpg'
                            if not cv2.imwrite(str(output_dir/name),cv2.cvtColor(pixels,cv2.COLOR_RGB2BGR)):raise OSError('Failed to write alert evidence')
                            evidence_files.append(name);evidence_times.append(second)
                        for alert in state['flags']:
                            alert['evidence_frame_files']=evidence_files;alert['evidence_times']=evidence_times
                    outputs.update(general=outputs.get('general'), parse=build_parse(specialist, outputs.get('general'), goals),
                                   **state,procedure={"selected": procedure, "suggested": None, "suggested_score": None})
                    if specialist is not None and specialist.get("active",False):
                        specialist["cvs_max_last_60s"]={key:max(values[key] for _,values in safety.history)
                                                        for key in safety.confirm} if safety.history else None
                        specialist["cvs_simultaneous_confirmed_last_60s"]=any(
                            all(values[key]>=safety.confirm[key] for key in safety.confirm) for _,values in safety.history)
                    timings["parse_rules"] = (time.perf_counter() - begin) * 1000
                # Replace the JPEG atomically so readers never see a partial image.
                temporary_jpg = output_dir / "latest.tmp.jpg"
                if not cv2.imwrite(str(temporary_jpg), frame.image):
                    raise OSError("failed to write latest frame JPEG")
                publish_preview(temporary_jpg, output_dir / "latest.jpg")
                if specialist_enabled and overlay:
                    begin = time.perf_counter()
                    preview_row = {"t_video": frame.t_video, "latency_ms": (time.time() - frame.t_wall_in) * 1000, **outputs}
                    pixels = renderer.render(frame.image, preview_row, frame.t_video,
                                             duration=getattr(source, "duration", None))
                    temp_overlay = output_dir / "latest_overlay.tmp.jpg"
                    if not cv2.imwrite(str(temp_overlay), pixels, [cv2.IMWRITE_JPEG_QUALITY, 90]):
                        raise OSError("failed to write overlay JPEG")
                    publish_preview(temp_overlay, output_dir / "latest_overlay.jpg")
                    if show:
                        cv2.imshow("SurgAssist - live analysis", pixels)
                        if cv2.waitKey(1) & 0xFF == 27:
                            break
                    timings["overlay_jpeg"] = (time.perf_counter() - begin) * 1000
                t_wall_out = time.time()
                latency_ms = (t_wall_out - frame.t_wall_in) * 1000
                record = {
                    "run_id": run_id, "video_id": video_id,
                    "t_video": frame.t_video, "t_wall_in": frame.t_wall_in,
                    "t_wall_out": t_wall_out, "latency_ms": latency_ms,
                    "mode": mode, **provenance, **outputs,
                }
                if specialist_enabled or general_enabled:
                    record["timings_ms"] = timings
                for name, value in timings.items():
                    timing_samples.setdefault(name, []).append(value)
                log.write(json.dumps(record, allow_nan=False) + "\n")
                log.flush()
                latencies.append(latency_ms)
                tick += 1 / rate
                # Skip missed deadlines; do not run catch-up bursts.
                finished = time.monotonic()
                if tick < finished:
                    tick += (math.floor((finished - tick) * rate) + 1) / rate
        except BaseException as exc:
            error = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            elapsed = time.monotonic() - started
            try:
                source.stop()
            except Exception as exc:
                error = error or f"{type(exc).__name__}: {exc}"
                raise
            finally:
                shutdown_error=None
                for module in modules:
                    if hasattr(module,'close'):
                        try:
                            module.close()
                        except Exception as exc:
                            error=error or f'{type(exc).__name__}: {exc}'
                            shutdown_error=exc
                summary = {
                    "run_id": run_id, "video_id": video_id, "mode": mode,
                    "steps": len(latencies),
                    "median_latency_ms": float(np.median(latencies)) if latencies else None,
                    "p95_latency_ms": float(np.percentile(latencies, 95)) if latencies else None,
                    "dropped_frames": source.dropped,
                    "actual_analysis_rate_hz": len(latencies) / elapsed if elapsed > 0 else 0,
                    "elapsed_seconds": elapsed, "requested_rate_hz": rate,
                    "source_fps": source.fps, "error": error, **provenance,
                }
                if specialist_enabled or general_enabled:
                    summary.update(procedure=procedure, model_device=model_device)
                    summary['display_mode']=display_mode
                    if specialist_enabled:
                        safety.finish()
                        summary.update(cvs_documentation=safety.documentation,phase_transitions=safety.phase.events,
                                       safety_alerts=safety.alert_log,safety_suppressed_triggers=safety.suppressed)
                    summary["module_latency_ms"] = {name: {"count": len(values), "median": float(np.median(values)),
                                                            "p95": float(np.percentile(values, 95)), "max": max(values)}
                                                    for name, values in timing_samples.items()}
                    if general_enabled:
                        general_module=next(m for m in modules if m.name=='general_action')
                        summary['general_head']=general_module.head
                        summary['general_head_sha256']=general_module.head_sha256
                        summary['general_submitted']=general_module.submitted
                        summary['general_results_emitted']=general_module.completed
                if show:
                    cv2.destroyAllWindows()
                (output_dir / "summary.json").write_text(
                    json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8"
                )
                if shutdown_error is not None:
                    raise shutdown_error
    return summary


def build_modules(selection: str, rate: float) -> list[Module]:
    aliases={"rdv":"rendezvous","det":"detector","general":"general_action"}
    names = [aliases.get(name.strip(),name.strip()) for name in selection.split(",")]
    if len(set(names)) != len(names) or any(name not in {"debug_brightness", "rendezvous", "cvs", "detector", "general_action"} for name in names):
        raise ValueError("--modules must contain unique names: debug_brightness, rendezvous, det, cvs, general")
    if "cvs" in names and "rendezvous" not in names:
        raise ValueError("cvs requires rendezvous so its result can be nested under specialist")
    if "detector" in names and "rendezvous" not in names:
        raise ValueError("detector requires rendezvous for fused presence")
    if "rendezvous" in names or "general_action" in names:
        import torch
        torch.set_num_threads(4)
    modules = []
    for name in names:
        if name == "debug_brightness":
            modules.append(DebugBrightness(rate))
        elif name == "rendezvous":
            from .modules_rdv import RendezvousModule

            modules.append(RendezvousModule(rate_hz=rate))
        elif name=="cvs":
            from .modules_cvs import SwinCVSModule
            modules.append(SwinCVSModule())
        elif name=='general_action':
            from .modules_general import GeneralModule
            modules.append(GeneralModule())
        else:
            from .modules_det import DetectorModule
            modules.append(DetectorModule(rate_hz=rate))
    return modules


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="file, camera, camera:N, or stream")
    parser.add_argument("--path", help="video file path")
    parser.add_argument("--index", type=int, default=0, help="camera/capture-card index")
    parser.add_argument("--url", help="RTSP/HTTP stream URL")
    parser.add_argument("--rate", type=float, default=2)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--max-seconds", type=float)
    parser.add_argument("--modules", default="debug_brightness", help="comma list: debug_brightness,rendezvous")
    parser.add_argument("--source-video", help="original full video identifier (provenance only)")
    parser.add_argument("--source-offset-sec", type=float, help="clip offset in original video; leaves t_video unchanged")
    parser.add_argument("--procedure", default="cholecystectomy")
    parser.add_argument("--show", action="store_true", help="show the live smart-camera view; Escape exits")
    parser.add_argument('--mode',choices=['live','teaching'],help='default teaching for file; live for camera/stream')
    parser.add_argument("--no-overlay", action="store_true", help="disable rendering for isolated diagnostics")
    parser.add_argument("--record-path",type=Path,help="optional local camera/stream recording")
    parser.add_argument("--stop-file",type=Path,help="graceful local stop request file")
    args = parser.parse_args(argv)
    if args.source.startswith("camera:"):
        args.index = int(args.source.split(":", 1)[1])
        args.source = "camera"
    try:
        modules = build_modules(args.modules, args.rate)
    except ValueError as exc:
        parser.error(str(exc))
    source = VideoSource(args.source, path=args.path, index=args.index, url=args.url)
    source.record_path=args.record_path
    print(json.dumps(run_live(source, args.run_id, args.rate, args.max_seconds, modules=modules,
                              source_video=args.source_video, source_offset_sec=args.source_offset_sec,
                              procedure=args.procedure, show=args.show, overlay=not args.no_overlay,display_mode=args.mode,stop_file=args.stop_file), indent=2))


if __name__ == "__main__":
    main()
