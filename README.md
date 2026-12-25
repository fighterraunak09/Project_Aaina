# Project Aaina: Evaluating LLM Answer Consistency

Measures how much an LLM's answers change when the same factual question is rephrased.

## Run
```
pip install -r requirements.txt
python src/build_dataset.py   # data/questions.csv (100 groups x 3 phrasings)
python src/setup_models.py    # downloads both models (about 190 MB) and checks SHA-256
python src/generate.py        # results/responses.csv (about 2 minutes on 2 CPU cores)
python src/score.py           # pair, group and reference-match scores
python src/make_sheet.py      # seeded random sample of 50 groups
python src/make_labels.py     # data/labels.csv with draft labels (never overwrites final labels)
python src/evaluate.py        # results/metrics.json
python src/figures.py         # results/figures/
```
The saved results are included, so to check them without downloading models run only the last two commands.
`make_labels.py` stops with "final labels present" when `final_label` is filled in; this is expected.
Tested with Python 3.12 on macOS (Apple silicon); exact versions are in `requirements-lock.txt`.

Run the commands from this folder. All settings are in `src/config.py`.
On Windows, `llama-cpp-python` may need the Microsoft C++ Build Tools; Google Colab works without extra setup.

## Labels
`draft_label` in `data/labels.csv` is an AI-assisted first pass. A person must check each row and fill in
`final_label` (see `docs/LABELLING_GUIDELINE.md`). `evaluate.py` uses the final label when there is one.

**Current status:** the `final_label` values were filled in by an AI assistant that had already seen the draft
labels. They are not human-verified; see the `final_label_source` column. Replace them after a human check.

## Current results
Preliminary: based on 50 sampled groups with AI-assigned labels that have not been checked by a person.

- 27 of 50 groups are labelled inconsistent (95% interval 0.40 to 0.67): 20 contradictions and 7 non-answers.
- 195 of 300 responses contain the reference answer.
- 67 of 300 responses were cut off at the 48-token limit.

| Method (mean over 3 pairs) | Precision | Recall | F1 | ROC AUC (95% interval) |
|---|---|---|---|---|
| Flag every group (baseline) | 0.540 | 1.000 | 0.701 | - |
| Exact match | 0.531 | 0.963 | 0.684 | 0.525 (0.46 to 0.60) |
| Text overlap | 0.611 | 0.815 | 0.698 | 0.741 (0.59 to 0.87) |
| Embedding similarity | 0.765 | 0.963 | 0.852 | 0.895 (0.80 to 0.97) |

Precision, recall and F1 use leave-one-out thresholds. All values are in `results/metrics.json`.

## Limitations
- One small model (135M parameters) and 50 labelled groups, so the intervals are wide.
- The labels come from an AI assistant and still need a human check.
- Answers repeat exactly on the same computer (`results/responses_repeat.csv`) but can differ on another one.
  If they do, `evaluate.py` prints a warning listing the groups whose labels need re-checking.

## Trial run
`results/trial_run_responses.csv` and `results/trial_run_metrics.json` come from an earlier run on a Linux machine.
They are kept for comparison (Section 9.7 of the report) and are not used by the scripts.

## Models
- SmolLM2-135M-Instruct, Q4_1 GGUF (Apache-2.0), from the `llm-smollm2` package on PyPI
- all-MiniLM-L6-v2, fp32 ONNX (Apache-2.0), from the `@maycombhq/embed-model` package on npm
