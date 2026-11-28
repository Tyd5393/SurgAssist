"""Module inputs are arrived RGB frames, oldest first."""

from abc import ABC, abstractmethod
import math

import numpy as np


class Module(ABC):
    def __init__(self, name: str, rate_hz: float, window: int = 1) -> None:
        if not name or not math.isfinite(rate_hz) or rate_hz <= 0:
            raise ValueError("module needs a name and positive finite rate_hz")
        if not isinstance(window, int) or window < 1:
            raise ValueError("window must be a positive integer")
        self.name, self.rate_hz, self.window = name, rate_hz, window

    @abstractmethod
    def predict(self, frames: list[np.ndarray]) -> dict:
        """Return a JSON-serializable result using only these past/current frames."""
        raise NotImplementedError


class DebugBrightness(Module):
    """Pixel diagnostic only; never a surgical/AI prediction."""

    def __init__(self, rate_hz: float = 2) -> None:
        super().__init__("debug_brightness", rate_hz, window=1)

    def predict(self, frames: list[np.ndarray]) -> dict:
        return {"mean_brightness": float(np.mean(frames[-1])), "is_ai": False}
