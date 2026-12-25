"""Draws the seeded random sample of groups for review and writes a blank labelling sheet."""
import pandas as pd
from config import *
R = pd.read_csv("results/responses.csv", keep_default_na=False); Q = pd.read_csv("data/questions.csv", dtype=str)
S = Q.sample(SAMPLE_SIZE, random_state=SEED).sort_values("group_id")[["group_id", "category", "q0_original", "reference"]]
for v in range(3): S[f"answer_{v}"] = S.group_id.map(R[R.variant == v].set_index("group_id").response)
S.to_csv("results/review_sample.csv", index=False); print(len(S))
