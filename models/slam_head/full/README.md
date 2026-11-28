# SLAM action classifier

`head.npz` contains the classification head selected on the validation set. `metadata.json` records the class order, checkpoint SHA-256, preprocessing, prompts for the zero-shot baseline, and measured median clip feature extraction time. The feature extractor uses the existing SurgCLIP-B checkpoint.

The head takes the 768-dimensional, normalized, pooled output of `encode_vision`, before `vision_proj`. With a three-dimensional pooled tensor, average over its temporal dimension and L2-normalize in float32. See `metadata.json` for frame preprocessing. For streaming, use a trailing 1.2-second window of available video, such as 30 frames at 25 fps, and sample uniformly in chronological order. Wait for the initial window to fill. The reported runtime covers clip feature extraction on SCNet.

```python
from predict import classify, load_head

model = load_head("/path/to/slam_head_export")
labels, logits = classify(normalized_embeddings, model)
```

`logits` has one column per class in `metadata.json`. The report accompanying the export lists the evaluated cohorts, sample counts, and per-class results.

The 4,097 released MP4s contain 30 or 31 frames each. Encoded rates are 25 fps for 2,746 clips, 50 fps for 290, and 125 fps for 1,061. Offline training samples the whole decoded frame sequence. Treat the 1.2-second live window as the initial integration setting and validate it using streaming video.
