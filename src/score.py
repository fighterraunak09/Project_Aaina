"""Stage 5: pairwise scores, group consistency scores (mean, min) and reference-answer matching."""
import itertools, json, re, time, pandas as pd
from compare import *
from config import *
R = pd.read_csv("results/responses.csv", keep_default_na=False); Q = pd.read_csv("data/questions.csv", dtype=str)
emb = Embedder(); emb.encode("warm up"); t = time.perf_counter()
V = [emb.encode(x) for x in R.response]; t_emb = time.perf_counter() - t
def contains(resp, aliases):
    """Correct = the response contains the reference answer or an alias as whole words. Screening rule only."""
    n = " " + normalise(resp) + " "
    return any(" " + normalise(a) + " " in n for a in aliases.split(";"))
al = dict(zip(Q.group_id, Q.aliases)); R["ref_match"] = [contains(r, al[g]) for r, g in zip(R.response, R.group_id)]
R.to_csv("results/responses_scored.csv", index=False)
pairs, cost = [], {"exact": 0.0, "overlap": 0.0, "embedding": 0.0}
for g, d in R.groupby("group_id"):
    for i, j in itertools.combinations(d.index, 2):
        s = {}
        for m, f in [("exact", exact), ("overlap", overlap)]:
            a = time.perf_counter(); s[m] = f(R.response[i], R.response[j]); cost[m] += time.perf_counter() - a
        a = time.perf_counter(); s["embedding"] = cosine01(V[i], V[j]); cost["embedding"] += time.perf_counter() - a
        pairs.append([g, f"{R.variant[i]}-{R.variant[j]}", s["exact"], s["overlap"], s["embedding"]])
cost["embedding"] += t_emb
P = pd.DataFrame(pairs, columns=["group_id", "pair"] + METHODS); P.to_csv("results/pair_scores.csv", index=False)
G = P.groupby("group_id")[METHODS].agg(["mean", "min"]); G.columns = [f"{m}_{a}" for m, a in G.columns]
G = Q[["group_id", "category", "reference"]].merge(G.reset_index()); G["n_ref_match"] = G.group_id.map(R.groupby("group_id").ref_match.sum())
G.to_csv("results/group_scores.csv", index=False)
json.dump({"seconds_300_pairs": cost, "llm_seconds_total": float(R.seconds.sum()), "llm_seconds_mean": float(R.seconds.mean())}, open("results/cost.json", "w"), indent=1)
print(G.describe().round(3).to_string()); print(G.n_ref_match.value_counts().sort_index()); print(cost)
