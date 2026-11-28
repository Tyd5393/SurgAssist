"""Official frozen SwinCVS, causal five-frame inputs and per-image feature reuse."""

import hashlib
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import yaml

from .modules import Module
from .assets import CVS_SOURCE,CVS_WEIGHTS

ROOT = Path(__file__).resolve().parents[1]
REPO = CVS_SOURCE
WEIGHTS = CVS_WEIGHTS


def namespace(value):
    return SimpleNamespace(**{k: namespace(v) for k, v in value.items()}) if isinstance(value, dict) else value


def load_source(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def cvs_preprocess(image, variant="live"):
    from torchvision import transforms
    import torch
    if variant=="live":
        spatial=[transforms.Resize((384,683)),transforms.CenterCrop(384)]
        mean,std=[.485,.456,.406],[.229,.224,.225]
    elif variant=="training":
        spatial=[transforms.CenterCrop(480),transforms.Resize((384,384))]
        # Official f_dataset.get_endoscapes_mean_std reverses the lists, even for PIL RGB.
        mean,std=[.406,.456,.485],[.225,.224,.229]
    else:
        raise ValueError("unknown CVS preprocessing variant")
    transform=transforms.Compose([*spatial,transforms.ToTensor(),
        transforms.Normalize(mean=torch.tensor(mean),std=torch.tensor(std))])
    tensor = transform(image)
    denominator = tensor.max() - tensor.min()
    if denominator <= 0:
        raise ValueError("SwinCVS per-image min-max normalization is undefined for a constant transformed image")
    return (tensor - tensor.min()) / denominator


class SwinCVSModule(Module):
    sequence_offsets_sec = (-4.0, -3.0, -2.0, -1.0, 0.0)
    max_sampling_lag_sec = 0.3

    def __init__(self, rate_hz: float | None = None, device: str | None = None) -> None:
        import torch
        settings = yaml.safe_load((ROOT / "configs/cvs.yaml").read_text())
        super().__init__("cvs", rate_hz or settings["rate_hz"], window=5)
        self.thresholds = settings["thresholds"]
        self.possible_thresholds=settings.get('possible_thresholds',self.thresholds)
        self.threshold_status=settings["validation_status"]
        self.preprocess_variant=settings.get("preprocessing","live")
        self.device = torch.device(device or ("cuda:0" if torch.cuda.is_available() else "cpu"))
        config = yaml.safe_load((REPO / "config/infer.yaml").read_text())
        config["MODEL"].update(E2E=False, INFERENCE=True)
        cfg = namespace(config)
        backbone_type = load_source("surgassist_swinv2", REPO / "scripts/m_swinv2.py").SwinTransformerV2
        model_type = load_source("surgassist_swincvs", REPO / "scripts/m_swincvs.py").SwinCVSModel
        b = cfg.BACKBONE
        s = b.SWINV2
        # Same arguments as official f_build.build_inference_model; no training/data imports.
        backbone = backbone_type(img_size=384, patch_size=s.PATCH_SIZE, in_chans=s.IN_CHANS,
                                 num_classes=b.NUM_CLASSES, embed_dim=s.EMBED_DIM, depths=s.DEPTHS,
                                 num_heads=s.NUM_HEADS, window_size=s.WINDOW_SIZE, mlp_ratio=s.MLP_RATIO,
                                 qkv_bias=s.QKV_BIAS, drop_rate=b.DROP_RATE, drop_path_rate=b.DROP_PATH_RATE,
                                 ape=s.APE, patch_norm=s.PATCH_NORM, use_checkpoint=b.USE_CHECKPOINT,
                                 pretrained_window_sizes=s.PRETRAINED_WINDOW_SIZES)
        backbone.head = torch.nn.Identity()
        self.model = model_type(backbone, cfg)
        state = torch.load(WEIGHTS, map_location="cpu", weights_only=True)
        self.model.load_state_dict(state, strict=True)
        self.model.eval().to(self.device)
        with WEIGHTS.open("rb") as stream:
            self.checkpoint_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
        self.feature_cache = {}
        self.input_times = None

    def predict(self, frames: list[np.ndarray]) -> dict:
        import torch
        from PIL import Image
        if len(frames) != 5:
            raise ValueError("SwinCVS requires five real past/current frames")
        times = self.input_times
        with torch.inference_mode():
            features = []
            cache = {}
            for index, frame in enumerate(frames):
                key = float(times[index]) if times is not None else None
                feature = self.feature_cache.get(key) if key is not None else None
                if feature is None:
                    tensor = cvs_preprocess(Image.fromarray(frame).convert("RGB"),self.preprocess_variant).unsqueeze(0).to(self.device)
                    feature = self.model.swinv2_model.forward_features(tensor)
                features.append(feature)
                if key is not None:
                    cache[key] = feature
            self.feature_cache = cache
            sequence = torch.cat(features, dim=0).unsqueeze(0)
            output, _ = self.model.lstm(sequence)
            probs = self.model.fc_lstm(output[:, -1, :]).sigmoid()[0]
            if probs.shape != (3,) or not torch.isfinite(probs).all():
                raise ValueError("SwinCVS returned invalid criterion probabilities")
            values = dict(zip(("c1", "c2", "c3"), probs.tolist()))
        return {**values, "all_met": all(values[k] >= self.thresholds[k] for k in values),
                "thresholds": self.thresholds,"possible_thresholds":self.possible_thresholds,
                "possible_all_met":all(values[k]>=self.possible_thresholds[k] for k in values),
                "threshold_status": self.threshold_status,"preprocessing":self.preprocess_variant,
                "model": "swincvs_frozen", "checkpoint_sha256": self.checkpoint_sha256,
                "input_times": list(times) if times is not None else None}
