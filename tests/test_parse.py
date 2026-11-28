import json
from pathlib import Path
import subprocess
import sys

import pytest

from engine.parse import build_parse, load_goal_table
from engine.rdv_runtime import triplet_labels
from engine.smoothing import StableLabel

ROOT = Path(__file__).parents[1]


def specialist(class_id=79, score=0.8, stable=True):
    i, v, t = triplet_labels()[class_id]
    item = {"class_id": class_id, "instrument": i, "verb": v, "target": t, "score": score}
    return {"active": True, "triplets_top": [item], "triplet_stable": item if stable else None}


def test_csv_names_match_every_task2_saved_candidate():
    labels = triplet_labels()
    original = json.loads((ROOT / "tests/fixtures/rdv_reproduction_predictions.json").read_text())
    assert len(labels) == 100 and set(labels) == set(range(100))
    for frame in original["frames"]:
        for item in frame["triplet_candidates"]:
            assert labels[item["class_id"]] == tuple(item[key] for key in ("instrument", "verb", "target"))


def test_engine_label_path_never_imports_optional_metrics_stack():
    code = """
import sys, importlib.abc
class Block(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in {'ivtmetrics','sklearn','pandas','pyarrow'}:
            raise AssertionError('forbidden live import: ' + fullname)
sys.meta_path.insert(0, Block())
from engine.rdv_runtime import triplet_labels
from engine.modules_rdv import RendezvousModule
from engine.parse import build_parse, load_goal_table
assert len(triplet_labels()) == 100
assert build_parse(None, None, load_goal_table())['observation'] is None
print('no metrics-stack imports')
"""
    result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_observation_and_exact_table_goal():
    result = build_parse(specialist(), None, load_goal_table())
    assert result == {"observation": "Clip applier is clipping the cystic duct.",
                      "likely_goal": "Secure the cystic duct before division", "confidence": "high"}


def test_unstable_top_one_is_not_a_stable_observation():
    assert build_parse(specialist(stable=False), None, load_goal_table())["observation"] is None
    smoother = StableLabel(3, 5, 3)
    assert [smoother.update("79") for _ in range(3)] == [None, None, "79"]
    assert [smoother.update("7") for _ in range(3)] == ["79", "79", "7"]


def test_partial_goals_are_not_used_and_duplicates_choose_first():
    rows = load_goal_table()
    assert build_parse(specialist(60), None, rows)["likely_goal"] is None
    assert build_parse(specialist(17), None, rows)["likely_goal"] == "Expose the hepatocystic triangle"
    partial = [{"instrument": "clipper", "verb": "clip", "target": "cystic_duct",
                "likely_goal": "not allowed", "in_rdv_vocab": "partial"}]
    assert build_parse(specialist(), None, partial)["likely_goal"] is None


def test_idle_uses_null_labels_without_guessing_target():
    result = build_parse(specialist(98), None, load_goal_table())
    assert result["observation"] == "Clip applier is idle."
    assert result["likely_goal"] is None


@pytest.mark.parametrize("score,expected", [(0.6, "high"), (0.59999, "medium"), (0.35, "medium"), (0.34999, "low")])
def test_provisional_confidence_boundaries(score, expected):
    assert build_parse(specialist(score=score), None, [])["confidence"] == expected


def test_csv_names_are_authoritative_not_supplied_strings():
    state = specialist()
    state["triplet_stable"]["target"] = "made_up"
    assert build_parse(state, None, [])["observation"] == "Clip applier is clipping the cystic duct."
    state["active"] = False
    assert build_parse(state, None, [])["observation"] is None
