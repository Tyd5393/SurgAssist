"""Load the exported head and classify normalized SurgCLIP-B embeddings."""

import hashlib
import json
from pathlib import Path

import numpy as np


def load_head(directory):
    directory = Path(directory)
    metadata = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
    weights = directory / "head.npz"
    if hashlib.sha256(weights.read_bytes()).hexdigest() != metadata["head_sha256"]:
        raise ValueError("head.npz failed SHA-256 verification")
    with np.load(weights, allow_pickle=False) as saved:
        head = dict(saved)
    return metadata, head


def classify(embeddings, model):
    """Return one class label per embedding and logits in metadata class order."""
    metadata, head = model
    x = np.atleast_2d(np.asarray(embeddings, dtype=np.float32))
    if x.ndim != 2 or x.shape[1] != metadata["preprocess"]["embedding_size"] or not np.isfinite(x).all():
        raise ValueError("Expected one or more finite 768-dimensional embeddings")
    if "hidden_weight" in head:
        x = np.maximum(x @ head["hidden_weight"].T + head["hidden_bias"], 0)
    scores = x @ head["weight"].T + head["bias"]
    classes = np.asarray(metadata["class_order"])
    return classes[scores.argmax(axis=1)], scores
