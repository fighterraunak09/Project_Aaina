"""All experiment settings in one place."""
import glob, os
SEED = 42
SYSTEM_PROMPT = "Answer the question with a short factual answer."
MAX_TOKENS, TEMPERATURE, N_CTX = 48, 0.0, 1024
LLM_NAME = "SmolLM2-135M-Instruct (Q4_1 GGUF)"
EMB_NAME = "all-MiniLM-L6-v2 (ONNX, fp32)"
METHODS = ["exact", "overlap", "embedding"]
SAMPLE_SIZE = 50
def llm_path():
    p = os.environ.get("AAINA_GGUF") or next(iter(glob.glob("models/*.gguf")), None)
    if not p: raise SystemExit("LLM not found: run python src/setup_models.py")
    return p
EMB_DIR = "models/minilm"
