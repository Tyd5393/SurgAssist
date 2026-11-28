"""Exact Challenge runtime shared by the label exporter, benchmark and module."""

import hashlib
import csv
import importlib.util
from pathlib import Path
import sys
from unittest.mock import patch
from .assets import ROOT,RDV_RUNTIME,RDV_WEIGHTS

# Names and ordering from the teammate's unmodified run_rendezvous.py.
INSTRUMENTS = "grasper bipolar hook scissors clipper irrigator".split()
VERBS = "grasp retract dissect coagulate clip cut aspirate irrigate pack null_verb".split()
TARGETS = (
    "gallbladder cystic_plate cystic_duct cystic_artery cystic_pedicle blood_vessel "
    "fluid abdominal_wall_cavity liver adhesion omentum peritoneum gut specimen_bag null_target"
).split()
DEFAULT_RUNTIME = RDV_RUNTIME


def triplet_labels(path: str | Path | None = None) -> dict[int, tuple[str, str, str]]:
    """Load the task-2 bank export, avoiding ivtmetrics and its native dependencies."""
    path = Path(path) if path is not None else ROOT / "teaching/rdv_triplet_labels_100.csv"
    with path.open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    mapping = {int(row["class_id"]): (row["instrument"], row["verb"], row["target"]) for row in rows}
    if set(mapping) != set(range(100)):
        raise ValueError("label CSV must contain exactly IDs 0..99")
    if len(rows) != 100 or any(i not in INSTRUMENTS or v not in VERBS or t not in TARGETS for i, v, t in mapping.values()):
        raise ValueError("label CSV contains duplicate IDs or unknown names")
    return mapping


def preprocessing():
    from torchvision import transforms

    return transforms.Compose([
        transforms.Resize((256, 448)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])


def load_model(runtime: str | Path = DEFAULT_RUNTIME):
    """Load the full state strictly on CPU; never download an ImageNet backbone."""
    import torch

    runtime = Path(runtime).resolve()
    for folder in reversed(("packages", "support", "video_tools", "model")):
        directory = str(runtime / folder)
        if directory not in sys.path:
            sys.path.insert(0, directory)
    spec = importlib.util.spec_from_file_location(
        "surgassist_rdv_network", runtime / "model" / "network.py"
    )
    network = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(network)
    torch.set_num_threads(4)
    resnet18 = network.basemodels.resnet18
    with patch.object(network.basemodels, "resnet18", side_effect=lambda **kw: resnet18(weights=None)):
        model = network.Rendezvous()
    checkpoint = RDV_WEIGHTS if runtime==DEFAULT_RUNTIME.resolve() else runtime / "model" / "cholect50_challenge.pth"
    with checkpoint.open("rb") as stream:
        checkpoint_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
    state = torch.load(checkpoint, map_location="cpu", weights_only=True)
    model.load_state_dict(state, strict=True)
    return model.eval(), checkpoint_sha256
