# SLAM full-data pilot

Patient split: seed-0 patient-level 24/5/5 (draw 3).
Official file splits overlap by patient: {'train_val': 34, 'train_test': 34, 'val_test': 34}.
train: 3198 clips from 24 patients; val: 369 clips from 5 patients; test: 530 clips from 5 patients.

The backbone was frozen. Selection used validation Macro-F1 only.

- {'kind': 'logistic_regression', 'C': 0.01, 'val_macro_f1': 0.635957790786508}
- {'kind': 'logistic_regression', 'C': 0.1, 'val_macro_f1': 0.7191795314490815}
- {'kind': 'logistic_regression', 'C': 1.0, 'val_macro_f1': 0.7209886275057242}
- {'kind': 'logistic_regression', 'C': 10.0, 'val_macro_f1': 0.6823281447275736}
- {'kind': 'mlp', 'best_epoch': 12, 'epochs_attempted': 24, 'dropout': 0.3, 'patience': 12, 'seed': 0, 'learning_rate': 0.001, 'batch_size': 128, 'val_macro_f1': 0.6787859792560386}

Frozen head: {'kind': 'logistic_regression', 'C': 1.0, 'val_macro_f1': 0.7209886275057242}.
GPU median for decode + feature extraction: 0.782 s/clip.
Train accuracy: head 0.946, zero-shot 0.454.

## Validation and locked test

- **val** (369 clips, 5 patients). Head accuracy 0.818, F1 0.721. Zero-shot accuracy 0.528, F1 0.443. Paired 95% patient-bootstrap interval for the F1 difference: [0.142, 0.356].

  Recall (zero-shot → head): AbdominalEntry 0.200 → 0.829 (n=35), HookCut 0.941 → 0.985 (n=68), LocPanoView 0.184 → 0.316 (n=38), Needle 0.885 → 0.538 (n=26), PanoView 0.000 → 0.500 (n=18), Suction 0.574 → 0.896 (n=115), UseClipper 0.406 → 0.986 (n=69).

- **test** (530 clips, 5 patients). Head accuracy 0.817, F1 0.692. Zero-shot accuracy 0.632, F1 0.472. Paired 95% patient-bootstrap interval for the F1 difference: [0.16, 0.321].

  Recall (zero-shot → head): AbdominalEntry 0.522 → 0.913 (n=23), HookCut 0.673 → 0.963 (n=107), LocPanoView 0.093 → 0.167 (n=54), Needle 0.913 → 0.929 (n=183), PanoView 0.067 → 0.333 (n=30), Suction 0.717 → 0.850 (n=60), UseClipper 0.466 → 0.945 (n=73).

## Procedure cohorts

32/34 patients matched the published Table 3 using an exact, unique seven-class count vector. Unknown IDs: ['956', '978'].
Source: https://pmc.ncbi.nlm.nih.gov/articles/PMC12103523/#Tab3.
The cholecystectomy cohort includes combined cholecystectomy with appendectomy. Thoracic VATS and unknown procedures are tracked separately. Each subgroup Macro-F1 averages the classes present in that subgroup. The combined validation and test numbers are descriptive. Procedure subgroup scores evaluate new patients and do not establish generalization to every unseen procedure.

- cholecystectomy / val: 232 clips from 3 patients, 6 classes, head accuracy 0.892, Macro-F1 0.734, zero-shot Macro-F1 0.532. Procedures: Cholecystectomy.
- cholecystectomy / test: 253 clips from 3 patients, 6 classes, head accuracy 0.885, Macro-F1 0.646, zero-shot Macro-F1 0.380. Procedures: Cholecystectomy.
- cholecystectomy / val+test: 485 clips from 6 patients, 7 classes, head accuracy 0.889, Macro-F1 0.658, zero-shot Macro-F1 0.450. Procedures: Cholecystectomy.
- other_laparoscopic / val: 137 clips from 2 patients, 5 classes, head accuracy 0.693, Macro-F1 0.703, zero-shot Macro-F1 0.335. Procedures: Appendectomy.
- other_laparoscopic / test: 277 clips from 2 patients, 6 classes, head accuracy 0.755, Macro-F1 0.478, zero-shot Macro-F1 0.334. Procedures: Abdominal Wall Hernia Repair, Resection of Gastric Stromal Tumor.
- other_laparoscopic / val+test: 414 clips from 4 patients, 7 classes, head accuracy 0.734, Macro-F1 0.580, zero-shot Macro-F1 0.374. Procedures: Abdominal Wall Hernia Repair, Appendectomy, Resection of Gastric Stromal Tumor.

Confusion matrices, support and all recalls are in metrics.json. The intervals use five held-out patients per split and should be interpreted with the sample sizes.

See slam_head_export/README.md for the causal live inference interface.
