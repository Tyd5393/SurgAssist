import ast
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from engine.metrics import ap,counts,evaluate,choose_thresholds


def test_average_precision_ties_and_reversed_ranking():
    assert ap([0,1,1,0],[.4,.6,.6,.8])==pytest.approx(2/3)
    assert ap([0,1],[.9,.1])==pytest.approx(.5)
    assert ap([0,1],[.1,.9])==1


def test_threshold_selection_uses_validation_bacc_and_frozen_test_threshold():
    y=np.array([[0,0,0],[1,1,1],[1,1,1],[0,0,0]])
    p=np.array([[.4,.4,.4],[.6,.6,.6],[.6,.6,.6],[.8,.8,.8]])
    thresholds,_=choose_thresholds(y,p)
    assert thresholds=={"c1":.6,"c2":.6,"c3":.6}
    result=evaluate(y,p,thresholds)
    assert result["mean_balanced_accuracy"]==pytest.approx(.75)
    assert result["all_three_met"]["precision"]==pytest.approx(2/3)
    # Re-evaluation reports the frozen point rather than searching the test predictions.
    frozen=evaluate([[1,1,1],[0,0,0]],np.array([[.2,.2,.2],[.3,.3,.3]]),thresholds)
    assert frozen["all_three_met"]["recall"]==0
    assert thresholds=={"c1":.6,"c2":.6,"c3":.6}


def test_training_preprocess_matches_actual_upstream_functions():
    import torch
    from torchvision import transforms
    import yaml
    from engine.modules_cvs import REPO,cvs_preprocess,namespace
    source=REPO/"scripts/f_dataset.py"
    tree=ast.parse(source.read_text())
    funcs=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in {"get_transform_sequence","get_endoscapes_mean_std"}]
    context={"torch":torch,"transforms":transforms}
    exec(compile(ast.Module(body=funcs,type_ignores=[]),str(source),"exec"),context)
    cfg=namespace(yaml.safe_load((REPO/"config/SwinCVS_frozen_config.yaml").read_text()))
    image=Image.fromarray(np.random.default_rng(42).integers(0,256,(480,854,3),dtype=np.uint8))
    reference=context["get_transform_sequence"](cfg)(image)
    reference=(reference-reference.min())/(reference.max()-reference.min())
    assert torch.equal(reference,cvs_preprocess(image,"training"))
    assert not torch.equal(reference,cvs_preprocess(image,"live"))
