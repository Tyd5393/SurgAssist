import importlib.util
import json
from pathlib import Path
import hashlib
import numpy as np
import pytest
from engine.modules_general import load_head,head_probabilities,PLAIN
from engine import download
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('download_weights',ROOT/'scripts/download_weights.py')
weights=importlib.util.module_from_spec(spec);spec.loader.exec_module(weights)

def test_cache_copy_checks_both_existing_and_source_bytes(tmp_path):
    cache=tmp_path/'cache';cache.mkdir();(cache/'model').write_bytes(b'known release')
    asset={'path':'model','sha256':hashlib.sha256(b'known release').hexdigest()}
    root=tmp_path/'output'
    assert weights.install_asset(asset,root,cache)=='verified_cache_copy'
    assert weights.install_asset(asset,root,cache)=='verified_existing'
    (root/'model').write_bytes(b'corrupt')
    with pytest.raises(ValueError,match='Existing asset checksum'):weights.install_asset(asset,root,cache)
    assert (root/'model').read_bytes()==b'corrupt'
    with pytest.raises(ValueError,match='Cache checksum'):weights.install_asset({**asset,'sha256':'0'*64},tmp_path/'new',cache)

def test_download_rejects_full_response_before_read(monkeypatch,tmp_path):
    reads=[]
    class Response:
        status=200;headers={}
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def read(self,n):reads.append(n);return b'x'
    monkeypatch.setattr(download,'urlopen',lambda *args,**kw:Response())
    with pytest.raises(RuntimeError,match='bounded range probe'):
        download.fetch('https://example.invalid/weight',tmp_path/'weight',1,8,'0'*64)
    assert not reads and not (tmp_path/'weight').exists()

def test_full_head_metadata_hash_order_and_float32_formula(tmp_path):
    full=tmp_path/'full';full.mkdir();rng=np.random.default_rng(8)
    w=rng.normal(size=(7,768));b=rng.normal(size=7);p=full/'head.npz';np.savez(p,weight=w,bias=b)
    classes=list(PLAIN);meta={'head_sha256':weights.sha256(p),'class_order':classes}
    (full/'metadata.json').write_text(json.dumps(meta))
    kind,path,order,actualw,actualb=load_head(tmp_path)
    assert kind=='full' and order==classes
    x=rng.normal(size=768).astype(np.float32);x/=np.linalg.norm(x)
    logits=x@w.T+b;expected=np.exp(logits-logits.max());expected/=expected.sum()
    assert np.array_equal(head_probabilities(x,actualw,actualb,True),expected)
    meta['head_sha256']='0'*64;(full/'metadata.json').write_text(json.dumps(meta))
    with pytest.raises(ValueError,match='SHA256'):load_head(tmp_path)
