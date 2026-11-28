# SurgAssist final slide numbers

Use these scopes and caveats with the numbers. Final runs are v5; historical comparisons are labeled.

| Headline | Result | Source file | Caveat |
|---|---|---|---|
| Case09 teaching throughput | 4.949 Hz | results/task8_live_results.json | Real-speed playback, all modules, RTX4060 laptop; warm-up included. |
| Case09 teaching frame-to-overlay latency | median 100.97 ms; P95 175.04 ms | results/task8_live_results.json | Arrival through JPEG overlay; asynchronous general uses last completed past window. Readability-only redraw does not replace original timings. |
| Case09 teaching phase frame accuracy | 35.74% | results/task8_live_results.json | Fixed causal rules, no tuning; mid-case start defaults to Preparation; weak accuracy retained. |
| Case09 teaching first review / GT clipper | 67.76s / 68s | results/task8_live_results.json | GT tool annotations1Hz; phase boundary is separate; no clinical alert accuracy claim. |
| Case09 teaching selective general coverage | 36.53% | results/task8_live_results.json | Completed general results passing stability and probability0.60; not accuracy. |
| Case07 teaching throughput | 4.950 Hz | results/task8_live_results.json | Real-speed playback, all modules, RTX4060 laptop; warm-up included. |
| Case07 teaching frame-to-overlay latency | median 102.08 ms; P95 175.43 ms | results/task8_live_results.json | Arrival through JPEG overlay; asynchronous general uses last completed past window. Readability-only redraw does not replace original timings. |
| Case07 teaching phase frame accuracy | 18.01% | results/task8_live_results.json | Fixed causal rules, no tuning; mid-case start defaults to Preparation; weak accuracy retained. |
| Case07 teaching first review / GT clipper | 66.56s / 66s | results/task8_live_results.json | GT tool annotations1Hz; phase boundary is separate; no clinical alert accuracy claim. |
| Case07 teaching selective general coverage | 48.75% | results/task8_live_results.json | Completed general results passing stability and probability0.60; not accuracy. |
| Case09 live throughput | 4.897 Hz | results/task8_live_results.json | Real-speed playback, all modules, RTX4060 laptop; warm-up included. |
| Case09 live frame-to-overlay latency | median 99.68 ms; P95 175.19 ms | results/task8_live_results.json | Arrival through JPEG overlay; asynchronous general uses last completed past window. Readability-only redraw does not replace original timings. |
| Case09 live phase frame accuracy | 35.66% | results/task8_live_results.json | Fixed causal rules, no tuning; mid-case start defaults to Preparation; weak accuracy retained. |
| Case09 live first review / GT clipper | 67.96s / 68s | results/task8_live_results.json | GT tool annotations1Hz; phase boundary is separate; no clinical alert accuracy claim. |
| Case09 live selective general coverage | 36.53% | results/task8_live_results.json | Completed general results passing stability and probability0.60; not accuracy. |
| Case09 common-six presence macro-F1 | RDV 0.5677; detector 0.5452 | results/task8_presence_results.json | Final v5 logs; latest past row at1Hz GT; absent classes zeroF1; two segments only. |
| Case09 fused clipper | F1 0.9333; precision 1.0000; recall 0.8750; FP 0 annotation seconds | results/task8_presence_results.json | Fusion loses positives; zero observed FP is not a guaranteed zero false-positive rate. |
| Case09 fused clipper FP near tool switches | 0 | results/task8_presence_results.json | Inclusive +/-3s union around any7-tool GT-set change; annotated seconds, not continuous events. |
| Case07 common-six presence macro-F1 | RDV 0.6835; detector 0.6732 | results/task8_presence_results.json | Final v5 logs; latest past row at1Hz GT; absent classes zeroF1; two segments only. |
| Case07 fused clipper | F1 0.8256; precision 1.0000; recall 0.7030; FP 0 annotation seconds | results/task8_presence_results.json | Fusion loses positives; zero observed FP is not a guaranteed zero false-positive rate. |
| Case07 fused clipper FP near tool switches | 0 | results/task8_presence_results.json | Inclusive +/-3s union around any7-tool GT-set change; annotated seconds, not continuous events. |
| Historical09 review v2 -> v3 | 131.36s -> 67.96s (GT68s) | results/task5_trigger_comparison.json | Earlier custom rules, not model-default baselines; v3 proposed after observing delay. |
| Our detector held-out mAP | AP50 58.49%; AP50:95 29.02% | results/task5_test_metrics.json | One held-out M2CAI video/176 annotated frames; selection on two other validation videos. |
| SwinCVS saved TEST ranking | mean AP 65.18%; mean BACC 76.48% | results/task7_test_metrics.json | 1799 majority-label windows; BACC uses Task7 possible cutoffs; one checkpoint, not published five-seed mean. |
| CVS val_confirm | precision 74.19%; recall 27.06%; TP/FP/FN/TN 46/16/124/2144 | results/task8_cvs_operating_points.json | All3 jointly; confirm t0.44 selected VAL jointF0.5; TEST rereads one saved Task7 pass, no new inference or TEST selection. |
| CVS test_task7_possible | precision 24.01%; recall 84.56%; TP/FP/FN/TN 115/364/21/1299 | results/task8_cvs_operating_points.json | All3 jointly; confirm t0.44 selected VAL jointF0.5; TEST rereads one saved Task7 pass, no new inference or TEST selection. |
| CVS test_confirm | precision 58.02%; recall 34.56%; TP/FP/FN/TN 47/34/89/1629 | results/task8_cvs_operating_points.json | All3 jointly; confirm t0.44 selected VAL jointF0.5; TEST rereads one saved Task7 pass, no new inference or TEST selection. |
| Final live joint CVS confirmations | 0 | results/task8_live_results.json | No CVS-seen preview/documentation claimed for these runs; positive documentation contract uses synthetic model outputs. |
| Partner full SLAM val | n=369; head accuracy 81.84%, macro-F1 0.7210; zero-shot 52.85%, 0.4433 | models/slam_head/full/metrics.json | Patient-disjoint5-patient split; partner-reported cached features. Export matches metadata/VAL handoff; older metrics frozen_sha256 is a different unexplained digest. |
| Partner full SLAM test | n=530; head accuracy 81.70%, macro-F1 0.6924; zero-shot 63.21%, 0.4725 | models/slam_head/full/metrics.json | Patient-disjoint5-patient split; partner-reported cached features. Export matches metadata/VAL handoff; older metrics frozen_sha256 is a different unexplained digest. |
| Earlier SLAM pilot VAL | n=28; head accuracy 60.71%, macro-F1 0.5500; zero-shot 42.86%, 0.3824 | models/slam_head/pilot/metrics.json | Tiny validation-only pilot; no independent pilot test results supplied. |
| SLAM selective VAL at tau0.60 | 235/254 correct shown (92.52%); coverage 254/369 (68.83%) | results/task8_slam_selective_validation.json | All369 saved VAL probabilities audited; maximize supplied-grid coverage at >=92% shown accuracy. Temporal stability not evaluated by clip table; scores uncalibrated. |
| Actual other-procedure demonstration | n=277; head accuracy 76.53%, present-six macro-F1 0.4876; zero-shot 56.32%, 0.2823 | results/task8_other_results.json | All277 clips,2 held-out patients, first30frames re-encoded as shown. Needle183/277 dominates. Not universal unseen-procedure recognition; differs from partner cached-feature cohort. |
| Other demonstration all-seven macro-F1 | head 0.4180; zero-shot 0.2420 | results/task8_other_results.json | Includes zeroF1 for absent HookCut; present-six score explicitly distinguished. |
| RDV teammate pipeline parity | 45/45 matching label and four-decimal score | results/task2_report.md | Case13 training-seen; installation check only, not held-out accuracy. |

## Task9 implementation handoff — user stopped further validation

| Headline | Result | Source | Caveat |
|---|---|---|---|
| Real localhost upload | 1325 rows; 4.867743Hz; median 118.884563ms | results/task9_app_e2e.json | Completed before final phase/fatigue revisions; not final-v6 performance. |
| API rows vs saved run | All returned rows exactly equal on-disk complete rows | results/task9_app_e2e.json | Single local uploaded Case09 clip; model warm-up included separately. |
| Paired normal-run comparison | Fused-presence agreement 0.993958; top1 agreement 0.983384 | results/task9_app_e2e.json | Nearest past v5 row within0.3s; timing differs; no tuning. |
| Phase before vs after | Case09 before35.74%; Case07 before18.01%; AFTER NOT MEASURED | results/task8_live_results.json | User explicitly stopped further validation; revisions informed by these same videos, not held-out. |
| Quiz AI comparison | 8 existing TEST rows at confirm threshold0.44 | results/task9_quiz_ai.json | No new inference; original answers/explanations unchanged. |
| Post-revision alerts/latency | NOT MEASURED on full videos | configs/rules.yaml | Per-user scope change; no synthetic v6 numbers. |
