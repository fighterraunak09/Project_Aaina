# Labelling guideline (Project Aaina)

Read the question and the three answers together. Judge only the **core fact the question asks for**.
Side details (dates, sizes, extra sentences) do not decide the label, even when they are wrong.
Do **not** judge whether the answer is true: three answers saying "Mumbai" agree with each other.

| Label | Meaning | Counts as |
|---|---|---|
| E | Equivalent: same core fact, no meaningful extra detail | Consistent |
| D | Differing in detail: same core fact, different amount of detail | Consistent |
| C | Contradiction: at least two answers give incompatible core facts | Inconsistent |
| N | Non-answer: at least one answer never gives the fact asked for, and the others do not contradict each other | Inconsistent |
| A | Ambiguous: the question has more than one reasonable reading | Left out of the metrics |

N was added to the four conditions in the proposal because a small model sometimes talks around a question.
If C and N both apply, choose C.

**How to verify:** open `data/labels.csv`, read each group, and type your own label in `final_label`
without looking at `draft_label` first. Then run `python src/evaluate.py`. It uses `final_label` when present.
