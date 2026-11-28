"""Literal triplet observations and table-sourced goal hypotheses."""

import csv
from functools import lru_cache
import math
from pathlib import Path

from .rdv_runtime import triplet_labels

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {"grasper": "Grasper", "bipolar": "Bipolar instrument", "hook": "Hook",
         "scissors": "Scissors", "clipper": "Clip applier", "irrigator": "Irrigator"}
VERB_PHRASES = {"grasp": "grasping", "retract": "retracting", "dissect": "dissecting",
                "coagulate": "coagulating", "clip": "clipping", "cut": "cutting",
                "aspirate": "aspirating", "irrigate": "irrigating", "pack": "packing"}


@lru_cache(maxsize=1)
def confidence_thresholds() -> tuple[float, float]:
    # Only this small scalar configuration is needed; no YAML dependency is required.
    values = {}
    for line in (ROOT / "configs/parse.yaml").read_text().splitlines():
        key, separator, value = line.partition(":")
        if separator and key.strip() in {"high", "medium"}:
            values[key.strip()] = float(value.split("#", 1)[0])
    high, medium = values["high"], values["medium"]
    if not 0 <= medium <= high <= 1:
        raise ValueError("invalid confidence thresholds")
    return high, medium


def load_goal_table(path: str | Path | None = None) -> list[dict]:
    with Path(path or ROOT / "teaching/goal_table_checked.csv").open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def observation_for(triplet: tuple[str, str, str]) -> str:
    instrument, verb, target = triplet
    tool = TOOLS[instrument]
    auxiliary = "are" if instrument == "scissors" else "is"
    if verb == "null_verb":
        return f"{tool} {auxiliary} idle."
    if target == "null_target":
        return f"{tool} {auxiliary} {VERB_PHRASES[verb]}; target is unspecified."
    return f"{tool} {auxiliary} {VERB_PHRASES[verb]} the {target.replace('_', ' ')}."


def build_parse(specialist: dict | None, general: dict | None, goal_table: list[dict]) -> dict:
    """Use only an explicitly stabilized bank class; never substitute a raw top-one."""
    result = {"observation": None, "likely_goal": None, "confidence": "low"}
    if not specialist or not specialist.get("active", True):
        return result
    top = specialist.get("triplets_top") or []
    if top:
        score = float(top[0]["score"])
        if not math.isfinite(score) or not 0 <= score <= 1:
            raise ValueError("top-one score must be finite in [0,1]")
        high, medium = confidence_thresholds()
        result["confidence"] = "high" if score >= high else "medium" if score >= medium else "low"
    stable = specialist.get("triplet_stable")
    if stable is None:
        return result
    labels = cached_labels()
    class_id = int(stable["class_id"])
    if class_id not in labels:
        raise ValueError("stable class is outside the 100-class CSV")
    key = labels[class_id]
    result["observation"] = observation_for(key)
    for row in goal_table:
        if row.get("in_rdv_vocab") == "yes" and tuple(row.get(k, "") for k in ("instrument", "verb", "target")) == key:
            result["likely_goal"] = row.get("likely_goal") or None
            break  # deterministic first-row policy for duplicated label triples
    return result


@lru_cache(maxsize=1)
def cached_labels() -> dict[int, tuple[str, str, str]]:
    return triplet_labels()
