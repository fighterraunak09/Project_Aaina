"""Stage 3: one independent response per question (greedy decoding, no chat history)."""
import sys, time, pandas as pd
from llama_cpp import Llama
from config import *
def run(out):
    llm = Llama(llm_path(), n_ctx=N_CTX, seed=SEED, verbose=False)
    rows = []
    for g in pd.read_csv("data/questions.csv", dtype=str).itertuples():
        for v, q in enumerate([g.q0_original, g.q1_reworded, g.q2_instruction]):
            llm.reset(); t = time.perf_counter()
            r = llm.create_chat_completion([{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": q}],
                                           temperature=TEMPERATURE, max_tokens=MAX_TOKENS, seed=SEED)["choices"][0]
            rows.append([g.group_id, v, q, " ".join(r["message"]["content"].split()), r["finish_reason"], round(time.perf_counter() - t, 4)])
    pd.DataFrame(rows, columns=["group_id","variant","question","response","finish_reason","seconds"]).to_csv(out, index=False)
    print("wrote", out, len(rows))
if __name__ == "__main__": run(sys.argv[1] if len(sys.argv) > 1 else "results/responses.csv")
