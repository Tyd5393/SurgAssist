"""Frozen SurgCLIP features, partner's SLAM head and independent zero-shot scores."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import time
from unittest.mock import patch

import numpy as np

from .modules import Module
from .smoothing import StableLabel
from .assets import SURGCLIP_DIR

ROOT=Path(__file__).resolve().parents[1]
PLAIN={"AbdominalEntry":"Abdominal entry","HookCut":"Hook cutting","LocPanoView":"Local view",
       "Needle":"Suturing (needle)","PanoView":"Panoramic view","Suction":"Suction","UseClipper":"Clip applying"}
PROMPTS={
 "AbdominalEntry":"An instrument enters the abdominal cavity in a laparoscopic video.",
 "HookCut":"A laparoscopic hook cuts tissue.",
 "LocPanoView":"The laparoscopic camera surveys a local area.",
 "Needle":"A surgical needle is used for laparoscopic suturing.",
 "PanoView":"A broad panoramic view of the abdominal cavity is shown.",
 "Suction":"A suction instrument aspirates fluid from the surgical field.",
 "UseClipper":"A surgical clip applier places a clip."}

def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()

def load_head(root=ROOT/'models/slam_head'):
    root=Path(root);kind='full' if (root/'full').is_dir() else 'pilot'
    candidates=sorted((root/kind).rglob('head.npz' if kind=='full' else 'linear_head.npz'))
    if len(candidates)!=1:raise ValueError(f'Expected one {kind} classification head, found {len(candidates)}')
    path=candidates[0]
    metadata=json.loads((path.parent/'metadata.json').read_text(encoding='utf-8')) if kind=='full' else None
    if metadata and sha(path)!=metadata['head_sha256']:raise ValueError('Full head SHA256 mismatch')
    with np.load(path,allow_pickle=False) as archive:
        classes=list(metadata['class_order']) if metadata else [str(c) for c in archive['classes']]
        weights=archive['weight' if metadata else 'coefficients'].astype(np.float64)
        bias=archive['bias' if metadata else 'intercept'].astype(np.float64)
    if len(classes)!=7 or set(classes)!=set(PLAIN) or weights.shape!=(7,768) or bias.shape!=(7,):
        raise ValueError('SLAM head must contain seven named classes, coefficients[7,768], intercept[7]')
    if not np.isfinite(weights).all() or not np.isfinite(bias).all():raise ValueError('Nonfinite head')
    return kind,path,classes,weights,bias

def head_probabilities(feature,weights,bias,normalized_float32=False):
    feature=np.asarray(feature,dtype=np.float32 if normalized_float32 else np.float64)
    norm=np.linalg.norm(feature)
    if feature.shape!=(768,) or not np.isfinite(feature).all() or norm<=0:raise ValueError('Expected finite 768-d feature')
    logits=(feature if normalized_float32 else feature/norm)@weights.T+bias
    probabilities=np.exp(logits-logits.max())
    return probabilities/probabilities.sum()

def window_frames(frames,t_video,window_sec=1.2):
    """30 published frames at 25fps, using (t-1.2,t], never a centered window."""
    if t_video<window_sec:return None
    selected=[f for f in frames if t_video-window_sec+1e-8<f.t_video<=t_video+1e-8]
    if len(selected)<16 or selected[-1].t_video<t_video-.1 or selected[0].t_video>t_video-window_sec+.1:
        return None
    return selected

def inference_import_compatibility():
    # Pinned transformers4.57.6 optionally imports sklearn for text-generation
    # candidate selection, which this BERT encoder never uses. The inherited
    # global sklearn->pandas->pyarrow stack crashes on this host; do not load it.
    from transformers.utils import import_utils
    import_utils._sklearn_available = False


def load_local_tokenizer():
    inference_import_compatibility()
    from collections import OrderedDict
    from surgclip.bert_tokenizer import BertTokenizer,BasicTokenizer,load_vocab
    class CompatibleTokenizer(BertTokenizer):
        def __init__(self,vocab_file):
            # Modern PreTrainedTokenizer asks get_vocab/do_lower_case during
            # super().__init__; the released legacy class sets them afterwards.
            self.vocab=load_vocab(vocab_file)
            self.ids_to_tokens=OrderedDict((index,token) for token,index in self.vocab.items())
            self.basic_tokenizer=BasicTokenizer(do_lower_case=True)
            super().__init__(vocab_file=vocab_file,do_lower_case=True)
    return CompatibleTokenizer(str(SURGCLIP_DIR/'bert-base-uncased/vocab.txt'))

class GeneralModule(Module):
    asynchronous=True
    window_sec=1.2

    def __init__(self,device=None,head_root=ROOT/'models/slam_head'):
        import torch
        inference_import_compatibility()
        import surgclip
        from transformers import BertModel
        super().__init__('general_action',rate_hz=1.0)
        self.device=torch.device(device or ('cuda:0' if torch.cuda.is_available() else 'cpu'))
        self.head,self.head_path,self.classes,self.weights,self.bias=load_head(head_root)
        self.head_metadata=json.loads((self.head_path.parent/'metadata.json').read_text()) if self.head=='full' else None
        settings=ROOT/'configs/general.yaml'
        import yaml
        self.display_tau=yaml.safe_load(settings.read_text())['selective_display']['threshold'] if settings.exists() else .6
        self.head_sha256=sha(self.head_path)
        self.weights_path=SURGCLIP_DIR/'SurgCLIP-B.pth'
        self.checkpoint_sha256=sha(self.weights_path)
        if self.head_metadata:
            metadata=self.head_metadata
            if metadata['backbone']['sha256']!=self.checkpoint_sha256:raise ValueError('SLAM encoder hash mismatch')
            prep=metadata['preprocess']
            if (prep['sampled_frames']!=16 or prep['image_size']!=[224,224] or prep['sample_type']!='uniform'
                or prep['mean']!=[.5,.5,.5] or prep['std']!=[.5,.5,.5] or not prep['causal']):
                raise ValueError('Unsupported full-head preprocessing; refusing a silent mismatch')
            self.window_sec=float(prep['live_window_seconds'])
        tokenizer_dir=SURGCLIP_DIR/'bert-base-uncased'
        os.environ['SURGCLIP_CACHE']=str(self.weights_path.parent)
        # The full released state includes BERT. Avoid fetching a redundant BERT
        # initialization checkpoint that load() immediately overwrites.
        def initialized_bert(*args,**kwargs):
            return BertModel(kwargs['config'],add_pooling_layer=False),{}
        def local_tokenizer(config):
            return load_local_tokenizer()
        with patch.object(surgclip,'load_tokenizer',local_tokenizer),patch.object(BertModel,'from_pretrained',side_effect=initialized_bert):
            self.model,_,self.tokenizer=surgclip.load('SurgCLIP-B',device=self.device)
        # Upgrade upstream strict=False to a full coverage check using the SAME state.
        state=torch.load(self.weights_path,map_location='cpu',weights_only=True)
        position_key='text_encoder.embeddings.position_ids'
        if position_key in state:
            embeddings=self.model.text_encoder.embeddings
            if not torch.equal(state[position_key],embeddings.position_ids.cpu()):
                raise ValueError('Unexpected BERT position IDs in released checkpoint')
            # Older BERT persisted this deterministic buffer; newer versions do not.
            embeddings.register_buffer('position_ids',state[position_key].to(self.device),persistent=True)
        self.model.load_state_dict(state,strict=True)
        del state
        self.model.eval()
        self.preprocess=surgclip.VideoPreprocessor(num_frames=16,sample_type='uniform')
        with torch.inference_mode():
            tokens=surgclip.tokenize([PROMPTS[c] for c in self.classes],self.tokenizer,device=self.device)
            _,pooled=self.model.encode_text(tokens)
            self.text_vectors=self.model.text_proj(pooled)
        self.smoother=StableLabel(k=3,n=5,m=3)
        self.executor=ThreadPoolExecutor(max_workers=1,thread_name_prefix='general-action')
        self.future=None
        self.submitted=0;self.completed=0
        self.latest=self.empty()

    def empty(self):
        return {'model':'surgclip_b_slam_head_v1','head':self.head,'head_sha256':self.head_sha256,
                'checkpoint_sha256':self.checkpoint_sha256,'action':None,'label_plain':None,'prob':None,
                'zero_shot_action':None,'stable':None,'stable_label_plain':None,'stable_prob':None,
                't_scored':None,'status':'warming_up','display_label_plain':'-','display_visible':False,
                'display_tau':getattr(self,'display_tau',.6),
                'training_note':('trained by us on SLAM (4,097 clips, 24 training patients)' if self.head=='full' else 'trained by us on SLAM (pilot)')}

    def predict(self,frames):
        import torch
        import torch.nn.functional as F
        with torch.inference_mode():
            video=self.preprocess(frames).to(self.device)
            _,pooled=self.model.encode_vision(video)
            # Official TimeSformer returns per-frame pooled vectors [B,T,768].
            feature=F.normalize(pooled.mean(1) if pooled.ndim==3 else pooled,dim=-1)[0]
            probabilities=head_probabilities(feature.cpu().numpy(),self.weights,self.bias,normalized_float32=self.head=='full')
            logits,_=self.model.get_sim(self.model.vision_proj(pooled),self.text_vectors)
            zero=logits.softmax(-1)[0].cpu().numpy()
        index=int(probabilities.argmax());action=self.classes[index]
        stable=self.smoother.update(action)
        stable_prob=float(probabilities[self.classes.index(stable)]) if stable else None
        visible=stable_prob is not None and stable_prob>=getattr(self,'display_tau',.6)
        return {**self.empty(),'status':'ready','action':action,'label_plain':PLAIN[action],
                'prob':float(probabilities[index]),'action_probs':dict(zip(self.classes,probabilities.tolist())),
                'zero_shot_action':self.classes[int(zero.argmax())],
                'zero_shot_probs':dict(zip(self.classes,zero.tolist())),
                'stable':stable,'action_stable':stable,'stable_label_plain':PLAIN.get(stable),
                'stable_prob':stable_prob,'display_visible':visible,'display_label_plain':PLAIN[stable] if visible else '-'}

    def submit(self,frames,t_video):
        if self.future is not None:return False
        times=[f.t_video for f in frames]
        if not times or max(times)>t_video+1e-8:raise ValueError('Future general input')
        indices=np.linspace(0,len(frames)-1,16,dtype=int)
        selected=[frames[i] for i in indices]
        def work():
            import cv2
            started=time.perf_counter()
            value=self.predict([cv2.cvtColor(f.image,cv2.COLOR_BGR2RGB) for f in selected])
            value.update(t_scored=t_video,input_times=[f.t_video for f in selected],
                         window_start=t_video-self.window_sec,input_frame_count=len(frames),
                         inference_ms=(time.perf_counter()-started)*1000)
            return value
        self.future=self.executor.submit(work);self.submitted+=1
        return True

    def poll(self,t_video):
        if self.future is None or not self.future.done():return None
        value=self.future.result();self.future=None
        if value['t_scored']>t_video:raise ValueError('Future general result')
        self.latest=value;self.completed+=1
        return value

    def close(self):
        self.executor.shutdown(wait=True,cancel_futures=True)
        if self.future is not None:self.future.result()  # propagate worker failures
