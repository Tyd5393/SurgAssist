"""Provisional task-3 review prompt; no safety-view or injury inference."""

import math
from collections import deque

REVIEW_TEXT = "Clipping recognized. Safety-view evidence is not available in this version; suggest reviewing."


class ReviewRule:
    def __init__(self, cooldown_sec: float = 30) -> None:
        if not math.isfinite(cooldown_sec) or cooldown_sec < 0:
            raise ValueError("cooldown must be finite and nonnegative")
        self.cooldown_sec = cooldown_sec
        self.last_trigger: float | None = None
        self.last_time: float | None = None

    def update(self, specialist: dict | None, procedure: str | None, t_video: float) -> list[dict]:
        if not math.isfinite(t_video) or t_video < 0 or (self.last_time is not None and t_video < self.last_time):
            raise ValueError("rule timestamps must be finite, nonnegative and monotonic")
        self.last_time = t_video
        stable = specialist.get("triplet_stable") if specialist and specialist.get("active", True) else None
        if procedure != "cholecystectomy" or not stable or stable.get("instrument") != "clipper":
            return []
        if self.last_trigger is not None and t_video - self.last_trigger < self.cooldown_sec:
            return []
        self.last_trigger = t_video
        return [{"type": "review", "text": REVIEW_TEXT, "rule": "clip_review_v1"}]


class ReviewRuleV2(ReviewRule):
    """Simultaneous CVS evidence only; independent per-criterion maxima never confirm CVS."""

    def __init__(self, cooldown_sec: float = 30, window_sec: float = 60, thresholds: dict | None = None) -> None:
        super().__init__(cooldown_sec)
        self.window_sec = window_sec
        self.thresholds = thresholds or {"c1": 0.5, "c2": 0.5, "c3": 0.5}
        self.history = deque()
        self.last_scored = -1.0

    def update(self, specialist: dict | None, procedure: str | None, t_video: float) -> list[dict]:
        if not math.isfinite(t_video) or t_video < 0 or (self.last_time is not None and t_video < self.last_time):
            raise ValueError("rule timestamps must be finite, nonnegative and monotonic")
        self.last_time = t_video
        cvs = (specialist or {}).get("cvs")
        if cvs and all(k in cvs for k in self.thresholds):
            scored = float(cvs.get("t_scored", t_video))
            values = {k: float(cvs[k]) for k in self.thresholds}
            if (self.last_scored < scored <= t_video and all(math.isfinite(v) and 0 <= v <= 1 for v in values.values())):
                self.history.append((scored, values))
                self.last_scored = scored
        while self.history and self.history[0][0] < t_video - self.window_sec:
            self.history.popleft()
        stable = (specialist or {}).get("triplet_stable")
        if procedure != "cholecystectomy" or not (specialist or {}).get("active", True) or not stable or stable["instrument"] != "clipper":
            return []
        if self.last_trigger is not None and t_video - self.last_trigger < self.cooldown_sec:
            return []
        self.last_trigger = t_video
        if not self.history:
            return [{"type": "review", "rule": "clip_review_v1", "text": REVIEW_TEXT}]
        maxima = {key: max(values[key] for _, values in self.history) for key in self.thresholds}
        confirmed = [(second, values) for second, values in self.history
                     if all(values[key] >= self.thresholds[key] for key in self.thresholds)]
        evidence = {"cvs_max_last_60s": maxima, "simultaneous_all_met": bool(confirmed),
                    "window_sec": self.window_sec, "thresholds": self.thresholds}
        if confirmed:
            evidence["confirmed_at"] = confirmed[-1][0]
            return [{"type": "info", "rule": "clip_review_v2", "text": "Safety view (CVS) was confirmed before clipping.", "evidence": evidence}]
        return [{"type": "review", "rule": "clip_review_v2",
                 "text": "Clipping started while the safety view (CVS) was not confirmed in the last 60 s. Suggest reviewing.",
                 "evidence": evidence}]


class ReviewRuleV3(ReviewRuleV2):
    """Task5 changes only the trigger: AND of two causal stable clipper presences."""

    def update(self,specialist,procedure,t_video):
        adapted=dict(specialist or {})
        adapted["triplet_stable"]={"instrument":"clipper"} if adapted.get("clipper_fused") else None
        flags=super().update(adapted,procedure,t_video)
        for flag in flags:
            if flag["rule"]=="clip_review_v1":
                flag["fallback_rule"]="clip_review_v1"
            flag["rule"]="clip_review_v3"
            flag["trigger"]="rdv_and_detector_stable_clipper_presence"
        return flags
