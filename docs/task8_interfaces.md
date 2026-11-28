# Submission runtime additions

`--mode teaching|live` defaults to teaching for files and live for camera/stream.
The existing `mode` JSON field remains capture provenance (live_recorded or
live_camera). `display_mode` selects the interface; both retain full logged
probabilities for reproducibility. Live masks model numbers and disables pause
review. Teaching includes scores, the rationale/guideline card and past evidence.
Neither mode pauses the source in response to an alert.

The full SLAM export is verified against metadata.json, including encoder hash.
Features preserve temporal mean and float32 L2 normalization; the full head
consumes float32 x directly, exactly as supplied predict.py. The pilot retains
its original format. With no supplied validation predictions or local validation
clips, selective display uses the predeclared0.6 threshold. All raw seven-class
probabilities remain logged; display visibility is not evaluation selection.

Task8 CVS confirm uses a single common cutoff chosen on existing VAL predictions
by joint F0.5. The old Task7 per-criterion cutoffs are possible/display-only.
`specialist.cvs.all_met` and every safety alert use confirm. Individual best
criterion values in a past60s window never establish joint confirmation.
The checklist uses standard criterion wording and Seen/Not clear yet/Not seen,
with2s persistence before a displayed state changes. Raw joint confirmation can
document a scoring step immediately; display hysteresis cannot manufacture a
confirm step. Confirmation is model evidence, not a clinical clearance.

`phase` contains name/since/method from fixed causal rules. Stages progress in
standard order, except Calot triangle dissection<->Clipping and cutting for
re-dissection. The starting phase is Preparation with no unseen prehistory.
An initial mid-case segment may therefore be misclassified. `next_step` is a
standard-order rule suggestion, not a learned forecast.

`flags` adds level ANTICIPATORY/CRITICAL/SEQUENCE/OK, trigger, reason, guideline
paraphrase/source, display_mode, evidence and duration_sec6. Cooldown30s is per
type. ANTICIPATORY/OK use fused-presence entry or transition to clipping phase;
CRITICAL and SEQUENCE inspect stable action/structure. Sequence history records
only an earlier recognized clip on the same structure in this run. A missed
recognition or truncated clip history can produce a false sequence warning.
Long banner text scrolls as one large line within the6s clipped banner area.

Each new simultaneous confirm step saves its actual source image as
`cvs_documentation_mm-ss.jpg`, referenced in summary.cvs_documentation. Teaching
alerts save up to three already-arrived evidence frames. No future source frame
is requested. The teaching pause card adds phase/next_step/general/checklist and
safety state from the latest record at/before the pause time.

Guideline wording is a paraphrase of SAGES/multi-society2020 expert opinion:
https://www.sages.org/publications/guidelines/safe-cholecystectomy-multi-society-practice-guideline/

This is a research prototype for teaching/review, not validated clinical care.
