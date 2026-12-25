"""Draws all report figures from the saved result files."""
import json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import logging; logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({"font.family": ["Liberation Serif", "Times New Roman", "DejaVu Serif"], "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
B, O, GR, INK = "#2a5fa8", "#c8641b", "#8a8f98", "#222222"; F = "results/figures/"
m = json.load(open("results/metrics.json")); M = pd.read_csv("results/evaluation_groups.csv")
def save(n): plt.savefig(F + n, dpi=200, bbox_inches="tight", facecolor="white"); plt.close()
# pipeline
fig, ax = plt.subplots(figsize=(6.2, 6.3)); ax.axis("off"); ax.set_xlim(-.2, 10.2); ax.set_ylim(.4, 13.2)
def box(x, y, w, t, s, c="#eef3fa"):
    ax.add_patch(FancyBboxPatch((x, y), w, 1.35, boxstyle="round,pad=0.02,rounding_size=0.12", fc=c, ec=INK, lw=1))
    ax.text(x + w/2, y + .9, t, ha="center", va="center", weight="bold", fontsize=11); ax.text(x + w/2, y + .4, s, ha="center", va="center", fontsize=9.5)
arr = lambda a, b: ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1))
box(2, 11.6, 6, "1. Question dataset", "100 factual questions with reference answers"); box(2, 9.5, 6, "2. Question paraphrases", "3 phrasings per question = 300 prompts")
box(2, 7.4, 6, "3. LLM response generation", "SmolLM2-135M-Instruct, greedy decoding"); box(0, 5.1, 3, "4a. Exact match", "normalised text"); box(3.5, 5.1, 3, "4b. Text overlap", "token-level F1"); box(7, 5.1, 3, "4c. Embedding", "MiniLM + cosine")
box(2, 2.8, 6, "5. Consistency scoring", "mean and minimum over 3 response pairs"); box(2, .6, 6, "6. Results and reporting", "flags against review labels, error analysis", "#fbf3e3")
arr((5, 11.55), (5, 10.9)); arr((5, 9.45), (5, 8.8))
for x in (1.5, 5, 8.5): arr((5, 7.35), (x, 6.5)); arr((x, 5.05), (5, 4.2))
arr((5, 2.75), (5, 2.0)); save("pipeline.png")
# scores by label
fig, axs = plt.subplots(1, 2, figsize=(7, 3.3), sharey=True); rng = np.random.default_rng(0); order = [l for l in "EDNC" if (M.label == l).any()]
for ax, c, t in zip(axs, ["overlap_mean", "embedding_mean"], ["Text overlap (mean)", "Embedding similarity (mean)"]):
    for i, l in enumerate(order):
        v = M[M.label == l][c]; ax.scatter(i + rng.uniform(-.16, .16, len(v)), v, s=20, color=O if l in "CN" else B, alpha=.75, lw=0); ax.hlines(v.mean(), i - .28, i + .28, color=INK, lw=1.6)
    ax.axhline(m["methods"][c]["threshold"], color=GR, ls="--", lw=1); ax.text(-.45, m["methods"][c]["threshold"] - .015, "threshold", ha="left", va="top", fontsize=9, color="#555")
    names = {"E": "Equivalent", "D": "Detail", "N": "Non-\nanswer", "C": "Contra-\ndiction"}; ax.set_xticks(range(len(order)), [names[l] for l in order]); ax.set_title(t, fontsize=11, weight="bold"); ax.set_ylim(0.2, 1.02)
axs[0].set_ylabel("Group consistency score"); plt.tight_layout(); save("scores_by_label.png")
# methods
K = [("exact_mean", "Exact match"), ("overlap_mean", "Text overlap"), ("embedding_mean", "Embedding")]
fig, axs = plt.subplots(1, 2, figsize=(7, 2.9))
f = [m["flag_all"]["f1"]] + [m["methods"][k]["f1"] for k, _ in K]; b = axs[0].bar(["Flag all\n(reference)"] + [n.replace(" ", "\n") for _, n in K], f, color=[GR, B, B, B], width=.6); axs[0].bar_label(b, fmt="%.3f", padding=2); axs[0].set_ylim(0, 1); axs[0].set_title("F1-score of inconsistency flags", fontsize=11, weight="bold")
a = [m["methods"][k]["auc"] for k, _ in K]; ci = np.array([m["methods"][k]["auc_ci"] for k, _ in K]).T; axs[1].errorbar(range(3), a, yerr=[a - ci[0], ci[1] - a], fmt="o", color=B, capsize=4); axs[1].axhline(.5, color=GR, ls="--", lw=1); axs[1].text(2.45, .51, "chance", ha="right", fontsize=9, color="#555")
for i, v in enumerate(a): axs[1].text(i + .08, v, f"{v:.3f}", va="center")
axs[1].set_xticks(range(3), [n for _, n in K]); axs[1].set_xlim(-.4, 2.5); axs[1].set_ylim(.4, 1); axs[1].set_title("ROC AUC with 95% interval", fontsize=11, weight="bold"); plt.tight_layout(); save("methods.png")
# confusion matrices
fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.9))
for ax, k, t in zip(axs, ["overlap_mean", "embedding_mean"], ["Text overlap", "Embedding similarity"]):
    d = m["methods"][k]; A = np.array([[d["tn"], d["fp"]], [d["fn"], d["tp"]]]); ax.imshow(A, cmap="Blues", vmin=0, vmax=30)
    for i in range(2):
        for j in range(2): ax.text(j, i, A[i, j], ha="center", va="center", fontsize=15, color="white" if A[i, j] > 16 else INK)
    ax.set_xticks([0, 1], ["Not flagged", "Flagged"]); ax.set_yticks([0, 1], ["Consistent", "Inconsistent"]); ax.set_title(t, fontsize=11, weight="bold"); ax.spines[:].set_visible(False); ax.tick_params(length=0)
axs[0].set_ylabel("Review label"); plt.tight_layout(); save("confusion.png")
# category
C = pd.DataFrame(m["category"]).T.sort_values("embedding"); fig, ax = plt.subplots(figsize=(6.6, 3.6)); y = np.arange(len(C))
ax.hlines(y, C.overlap, C.embedding, color="#d5d9df", lw=2, zorder=0); ax.scatter(C.overlap, y, color=O, s=36, label="Text overlap"); ax.scatter(C.embedding, y, color=B, s=36, label="Embedding similarity"); ax.set_yticks(y, C.index); ax.set_xlim(.3, 1); ax.set_xlabel("Average group consistency score"); ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, 1.14), ncol=2); save("category.png")
