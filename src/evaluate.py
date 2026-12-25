"""Stage 6: compares automatic flags with review labels. A flag means 'potentially inconsistent'."""
import json, sys, numpy as np, pandas as pd
from sklearn.metrics import precision_recall_fscore_support as prf, roc_auc_score
from config import *
G = pd.read_csv("results/group_scores.csv"); R = pd.read_csv("results/responses_scored.csv", keep_default_na=False)
P = pd.read_csv("results/pair_scores.csv"); L = pd.read_csv("data/labels.csv", dtype=str, keep_default_na=False)
L["label"] = L.final_label.str.strip().str.upper().where(L.final_label.str.strip() != "", L.draft_label)
_now = R.pivot(index="group_id", columns="variant", values="response")
stale = [r.group_id for r in L.itertuples() if [r.answer_0, r.answer_1, r.answer_2] != list(_now.loc[r.group_id])]
if stale: print(f"WARNING: {len(stale)} labelled groups have different answers in results/responses_scored.csv; re-check their labels: {stale}", file=sys.stderr)
M = L[["group_id", "label", "q0_original"]].merge(G); M = M[M.label != "A"].reset_index(drop=True)
y = M.label.isin(["C", "N"]).to_numpy()
def best_threshold(s, y):
    """Threshold with the highest F1 for 'score < threshold'. Ties: the lowest threshold (fewest flags)."""
    u = np.unique(s); c = np.r_[(u[:-1] + u[1:]) / 2, u[-1] + 1e-9]
    f = [prf(y, s < t, average="binary", zero_division=0)[2] for t in c]
    return float(c[int(np.argmax(np.round(f, 9)))])
def loo_flags(s, y):
    n = len(y); k = np.arange(n)
    return np.array([s[i] < best_threshold(s[k != i], y[k != i]) for i in range(n)])
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return [float(c - h), float(c + h)]
def metrics(y, f):
    p, r, f1, _ = prf(y, f, average="binary", zero_division=0)
    return dict(tp=int((y & f).sum()), fp=int((~y & f).sum()), fn=int((y & ~f).sum()), tn=int((~y & ~f).sum()),
                precision=float(p), recall=float(r), f1=float(f1), accuracy=float((y == f).mean()))
out, flags = {"n_labelled": len(M), "n_final": int((L.final_label.str.strip() != "").sum()), "stale_label_groups": len(stale),
              "label_source": L.final_label_source.value_counts().to_dict() if "final_label_source" in L else {}, "label_counts": M.label.value_counts().to_dict(),
              "inconsistent": int(y.sum()), "inconsistent_ci": wilson(int(y.sum()), len(y)),
              "contradiction": int((M.label == "C").sum()), "contradiction_ci": wilson(int((M.label == "C").sum()), len(y))}, {}
out["flag_all"] = metrics(y, np.ones(len(y), bool)); out["methods"] = {}
rng = np.random.default_rng(SEED)
for m in METHODS:
    for a in ["mean", "min"]:
        s = M[f"{m}_{a}"].to_numpy(); f = loo_flags(s, y); flags[f"{m}_{a}"] = f; b = []
        while len(b) < 2000:
            i = rng.integers(0, len(y), len(y))
            if 0 < y[i].sum() < len(y): b.append(roc_auc_score(y[i], -s[i]))
        t = best_threshold(s, y); k = M.label != "N"
        out["methods"][f"{m}_{a}"] = {**metrics(y, f), "auc": float(roc_auc_score(y, -s)), "auc_ci": [float(v) for v in np.percentile(b, [2.5, 97.5])],
            "threshold": t, "flagged_all_groups": int((G[f"{m}_{a}"] < t).sum()), "auc_without_N": float(roc_auc_score(y[k], -s[k]))}
# paired bootstrap of the AUC difference, embedding minus overlap
d, rng2 = [], np.random.default_rng(SEED); e, o = -M.embedding_mean.to_numpy(), -M.overlap_mean.to_numpy()
while len(d) < 2000:
    i = rng2.integers(0, len(y), len(y))
    if 0 < y[i].sum() < len(y): d.append(roc_auc_score(y[i], e[i]) - roc_auc_score(y[i], o[i]))
out["auc_difference"] = {"value": float(roc_auc_score(y, e) - roc_auc_score(y, o)), "ci": [float(v) for v in np.percentile(d, [2.5, 97.5])]}
for m, f in flags.items(): M["flag_" + m] = f
M["inconsistent"] = y; M.to_csv("results/evaluation_groups.csv", index=False)
out["groups_all_identical_text"] = int((G.exact_min == 1).sum()); out["pairs_identical_text"] = int((P.exact == 1).sum())
out["pair_type"] = P.groupby("pair")[METHODS].mean().to_dict("index")
out["score_summary"] = {f"{m}_{a}": {k: float(v) for k, v in G[f"{m}_{a}"].describe().items()} for m in METHODS for a in ["mean", "min"]}
out["category"] = G.groupby("category").agg(overlap=("overlap_mean", "mean"), embedding=("embedding_mean", "mean"), ref=("n_ref_match", "sum")).to_dict("index")
out["ref_match_by_variant"] = R.groupby("variant").ref_match.sum().astype(int).to_dict(); out["ref_match_total"] = int(R.ref_match.sum())
out["groups_by_ref_matches"] = {int(k): int(v) for k, v in G.n_ref_match.value_counts().sort_index().items()}
M["cond"] = np.where(y, "inconsistent", "consistent"); out["consistency_vs_ref"] = pd.crosstab(M.cond, M.n_ref_match).to_dict("index")
out["label_means"] = M.groupby("label")[["overlap_mean", "embedding_mean"]].mean().to_dict("index")
out["truncated"] = int((R.finish_reason == "length").sum()); out["cost"] = json.load(open("results/cost.json"))
json.dump(out, open("results/metrics.json", "w"), indent=1); print(json.dumps(out, indent=1))
