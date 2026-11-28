from concurrent.futures import ThreadPoolExecutor
import json
import time
import numpy as np
import pytest
from engine.modules_general import GeneralModule,PLAIN,head_probabilities,load_head,window_frames
from engine.sources import Frame,VideoSource
from engine.run_live import run_live

def test_head_order_and_normalization(tmp_path):
    path=tmp_path/'pilot';path.mkdir();classes=list(reversed(PLAIN))
    weights=np.zeros((7,768));weights[:,0]=np.arange(7)
    np.savez(path/'linear_head.npz',classes=classes,coefficients=weights,intercept=np.zeros(7))
    kind,_,order,w,b=load_head(tmp_path)
    assert kind=='pilot' and order==classes
    feature=np.zeros(768);feature[0]=9
    actual=head_probabilities(feature,w,b)
    expected=np.exp(np.arange(7)-6);expected/=expected.sum()
    np.testing.assert_allclose(actual,expected)
    assert order[actual.argmax()]=='AbdominalEntry'
    with pytest.raises(ValueError):head_probabilities(np.zeros(768),w,b)
    (tmp_path/'full').mkdir()
    with pytest.raises(ValueError,match='full'):load_head(tmp_path)

def test_source_window_full_rate_and_causal():
    source=VideoSource('camera');source.retain_history_sec=2.5
    pixels=np.zeros((2,2,3),dtype=np.uint8)
    for i in range(40):source._publish(Frame(pixels,i/25,time.time()))
    frames=window_frames(source.past_frames(1.2),1.2)
    assert len(frames)==30 and frames[0].t_video==.04 and frames[-1].t_video==1.2
    assert window_frames(source.past_frames(.8),.8) is None
    assert window_frames(source.past_frames(1.2)[-6:],1.2) is None

class FakeGeneral(GeneralModule):
    def __init__(self):
        from engine.modules import Module
        Module.__init__(self,'general_action',1.0)
        self.head='pilot';self.head_sha256='fake';self.checkpoint_sha256='fake'
        self.executor=ThreadPoolExecutor(max_workers=1)
        self.future=None;self.submitted=0;self.completed=0;self.latest=self.empty()
    def predict(self,frames):
        time.sleep(.04);assert len(frames)==16
        return {**self.empty(),'status':'ready','action':'UseClipper','label_plain':'Clip applying',
                'prob':.8,'zero_shot_action':'HookCut','stable':'UseClipper',
                'stable_label_plain':'Clip applying','stable_prob':.8}

def test_async_completion_and_bounded_queue():
    module=FakeGeneral();frames=[Frame(np.zeros((2,2,3),dtype=np.uint8),i/25,time.time()) for i in range(1,31)]
    try:
        assert module.submit(frames,1.2) and not module.submit(frames,1.2)
        assert module.latest['action'] is None
        module.future.result(timeout=2);value=module.poll(1.4)
        assert len(value['input_times'])==16 and max(value['input_times'])<=value['t_scored']==1.2
        assert module.poll(1.6) is None and module.completed==1
        with pytest.raises(ValueError,match='Future'):module.submit(frames,1.0)
    finally:module.close()

def test_worker_failure_propagates():
    module=FakeGeneral();module.future=module.executor.submit(lambda:1/0)
    with pytest.raises(ZeroDivisionError):module.future.result()
    with pytest.raises(ZeroDivisionError):module.poll(5)
    with pytest.raises(ZeroDivisionError):module.close()

def test_live_general_provenance_and_causality(tmp_path):
    from test_engine import make_video
    video=make_video(tmp_path/'clip.mp4',fps=25,count=60);module=FakeGeneral()
    summary=run_live(VideoSource('file',path=str(video)),'general_test',rate=10,modules=[module],
                     runs_dir=tmp_path,max_seconds=2.2,overlay=False)
    rows=[json.loads(line) for line in (tmp_path/'general_test/live.jsonl').read_text().splitlines()]
    assert all(row['general']['head']=='pilot' for row in rows)
    ready=[row for row in rows if row['general']['t_scored'] is not None];assert ready
    assert all(max(row['general']['input_times'])<=row['general']['t_scored']<=row['t_video'] for row in ready)
    assert summary['general_results_emitted']>=1 and summary['module_latency_ms']['general']['count']>=1

def test_official_uniform_preprocessing():
    from PIL import Image
    import surgclip
    preprocess=surgclip.VideoPreprocessor(num_frames=16,sample_type='uniform')
    frames=[Image.fromarray(np.full((32,48,3),i*8,dtype=np.uint8)) for i in range(30)]
    actual=preprocess(frames);assert actual.shape==(1,16,3,224,224)
    indices=np.linspace(0,29,16,dtype=int);expected=np.array([i*8/255*2-1 for i in indices])
    np.testing.assert_allclose(actual.mean((2,3,4)).numpy()[0],expected,atol=1e-6)

def test_predict_temporal_pooling_and_independent_zero_shot():
    import torch
    from engine.smoothing import StableLabel
    module=FakeGeneral()
    class Model:
        def encode_vision(self,video):
            pooled=torch.zeros(1,16,768)
            pooled[:,:8,0]=3;pooled[:,8:,1]=1
            return None,pooled
        def vision_proj(self,pooled):return pooled[:,:,:2]
        def get_sim(self,vision,text,temp=1.0):
            assert vision.shape==(1,16,2)
            assert temp==1.0
            return torch.arange(7,dtype=torch.float32).unsqueeze(0),None
        temp=.07
    module.device='cpu';module.model=Model();module.text_vectors=None
    module.preprocess=lambda frames:torch.zeros(1,16,3,2,2)
    module.classes=list(PLAIN);module.weights=np.zeros((7,768));module.weights[0,0]=1
    module.bias=np.zeros(7);module.smoother=StableLabel(3,5,3)
    try:
        value=GeneralModule.predict(module,[])
        logits=np.zeros(7);logits[0]=3/np.sqrt(10)
        expected=np.exp(logits);expected/=expected.sum()
        np.testing.assert_allclose(list(value['action_probs'].values()),expected,atol=1e-8)
        assert value['action']=='AbdominalEntry' and value['zero_shot_action']=='UseClipper'
        assert value['stable'] is None
        GeneralModule.predict(module,[]);value=GeneralModule.predict(module,[])
        assert value['stable']=='AbdominalEntry' and value['stable_prob']==value['action_probs']['AbdominalEntry']
    finally:module.close()

def test_shutdown_worker_error_still_writes_summary(tmp_path):
    from test_engine import make_video
    video=make_video(tmp_path/'bad.mp4',fps=25,count=50);module=FakeGeneral()
    def fail(frames):
        time.sleep(.2)
        raise RuntimeError('worker witness failure')
    module.predict=fail
    with pytest.raises(RuntimeError,match='worker witness failure'):
        run_live(VideoSource('file',path=str(video)),'bad_worker',rate=10,modules=[module],
                 runs_dir=tmp_path,max_seconds=1.35,overlay=False)
    summary=json.loads((tmp_path/'bad_worker/summary.json').read_text())
    assert summary['error']=='RuntimeError: worker witness failure'

def test_legacy_tokenizer_adapter_preserves_official_cls_only_sequence():
    from transformers import BertTokenizer
    from engine.modules_general import ROOT,PROMPTS,load_local_tokenizer,SURGCLIP_DIR
    legacy=load_local_tokenizer()
    reference=BertTokenizer(vocab_file=str(SURGCLIP_DIR/'bert-base-uncased/vocab.txt'),do_lower_case=True)
    assert len(legacy)==len(reference)==30522
    prompts=list(PROMPTS.values())
    actual=legacy(prompts,padding='max_length',max_length=77,truncation=True)['input_ids']
    for prompt,ids in zip(prompts,actual):
        # Official SurgCLIP intentionally uses CLS + words, WITHOUT final SEP.
        words=reference.encode(prompt,add_special_tokens=False)
        expected=[reference.cls_token_id]+words
        expected+=[reference.pad_token_id]*(77-len(expected))
        assert ids==expected and reference.sep_token_id not in ids
