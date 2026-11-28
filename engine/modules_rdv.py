"""Single-frame Rendezvous inference; RGB PIL preprocessing matches the teammate."""

from pathlib import Path
import time

import numpy as np

from .modules import Module
from .rdv_runtime import DEFAULT_RUNTIME, INSTRUMENTS, load_model, preprocessing, triplet_labels


class RendezvousModule(Module):
    def __init__(self, rate_hz: float = 2, runtime: str | Path = DEFAULT_RUNTIME,
                 device: str | None = None) -> None:
        super().__init__("specialist", rate_hz, window=1)
        import torch

        self.device = torch.device(device or ("cuda:0" if torch.cuda.is_available() else "cpu"))
        self.model, self.checkpoint_sha256 = load_model(runtime)
        self.model.to(self.device)
        self.preprocess = preprocessing()
        self.labels = triplet_labels()
        from .boxes import CamBoxes
        self.boxer = CamBoxes()

    def predict(self, frames: list[np.ndarray]) -> dict:
        import torch
        from PIL import Image
        begin = time.perf_counter()

        if len(frames) != 1 or frames[0].dtype != np.uint8 or frames[0].ndim != 3 or frames[0].shape[2] != 3:
            raise ValueError("Rendezvous requires one uint8 RGB image")
        with torch.inference_mode():
            batch = self.preprocess(Image.fromarray(frames[0]).convert("RGB")).unsqueeze(0).to(self.device)
            instrument, _, _, triplet = self.model(batch)
            scores, tools = triplet.sigmoid(), instrument[1].sigmoid()
            if (scores.shape != (1, 100) or tools.shape != (1, 6)
                    or not torch.isfinite(scores).all() or not torch.isfinite(tools).all()):
                raise ValueError("nonfinite or unexpected Rendezvous outputs")
            top_scores, top_ids = scores[0].topk(5)
            tool_scores = dict(zip(INSTRUMENTS, tools[0].tolist()))
            box_start = time.perf_counter()
            boxes, presence = self.boxer.update(instrument[0][0].detach().cpu().numpy(), tool_scores, frames[0].shape)
            box_end = time.perf_counter()
            triplets = []
            for class_id, score in zip(top_ids.tolist(), top_scores.tolist()):
                instrument_name, verb, target = self.labels[class_id]
                triplets.append({"class_id": class_id, "instrument": instrument_name,
                                 "verb": verb, "target": target, "score": score})
            self.last_timings_ms = {"rdv_network_preprocess": (box_start-begin)*1000,
                                    "boxes": (box_end-box_start)*1000}
            return {
                "triplets_top": triplets,
                "instrument_scores": tool_scores,
                "instrument_presence_stable": presence,
                "boxes": boxes,
                "model": "rendezvous_cholect50_challenge",
                "checkpoint_sha256": self.checkpoint_sha256,
            }
