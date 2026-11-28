"""Approximate causal instrument localization from RDV CAMs, not a trained detector."""

import math
from pathlib import Path

import cv2
import numpy as np
import yaml

from .rdv_runtime import INSTRUMENTS
from .smoothing import StableLabel


class CamBoxes:
    def __init__(self, config: str | Path | None = None, **overrides) -> None:
        path = Path(config or Path(__file__).resolve().parents[1] / "configs/boxes.yaml")
        settings = yaml.safe_load(path.read_text())
        settings.update(overrides)
        self.threshold, self.fraction, self.alpha = (float(settings[k]) for k in ("presence_threshold", "cam_fraction", "ema_alpha"))
        if not (0 <= self.threshold <= 1 and 0 < self.fraction <= 1 and 0 < self.alpha <= 1):
            raise ValueError("invalid CAM box configuration")
        self.presence = {name: StableLabel(settings["presence_k"], settings["presence_n"], settings["presence_m"]) for name in INSTRUMENTS}
        self.previous = {}

    def update(self, cams: np.ndarray, scores: dict[str, float], frame_shape: tuple[int, ...]) -> tuple[list[dict], dict]:
        cams = np.asarray(cams)
        if cams.ndim != 3 or cams.shape[0] != 6 or not np.isfinite(cams).all():
            raise ValueError("CAMs must be finite [6,height,width]")
        height, width = frame_shape[:2]
        boxes, stable_scores = [], {}
        for index, instrument in enumerate(INSTRUMENTS):
            score = float(scores[instrument])
            if not math.isfinite(score) or not 0 <= score <= 1:
                raise ValueError("instrument score must be finite in [0,1]")
            stable = self.presence[instrument].update(instrument if score >= self.threshold else None) is not None
            stable_scores[instrument] = {"present": stable, "score": score}
            if not stable or score < self.threshold:
                self.previous.pop(instrument, None)
                continue
            heatmap = cv2.resize(cams[index].astype(np.float32), (width, height), interpolation=cv2.INTER_LINEAR)
            peak = float(heatmap.max())
            if peak <= 0:
                self.previous.pop(instrument, None)
                continue
            mask = (heatmap >= self.fraction * peak).astype(np.uint8)
            count, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
            if count <= 1:
                self.previous.pop(instrument, None)
                continue
            x, y, w, h, _ = stats[1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))]
            box = np.array([x, y, x + w, y + h], dtype=float)
            if instrument in self.previous:
                box = self.alpha * box + (1 - self.alpha) * self.previous[instrument]
            self.previous[instrument] = box
            box = np.rint(box).astype(int)
            box[[0, 2]] = np.clip(box[[0, 2]], 0, width)
            box[[1, 3]] = np.clip(box[[1, 3]], 0, height)
            boxes.append({"instrument": instrument, "score": score, "box_xyxy": box.tolist(), "method": "rdv_cam_weak"})
        return boxes, stable_scores
