"""Stage 4: three pairwise comparison methods, each returning a score in [0, 1]."""
import re, unicodedata
from collections import Counter
import numpy as np
from config import EMB_DIR
def normalise(s):
    s = unicodedata.normalize("NFKC", s).lower().replace("'s", "")
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s)                               # 3,600 -> 3600
    s = re.sub(r"(?<=\d)\.0+(?!\d)", "", s)                               # 100.0 -> 100
    s = re.sub(r"(?<=\d)\.(?=\d)", "DOT", s)                              # keep decimals: 7.49 is not 7
    return " ".join(re.sub(r"[^\w\s]", " ", s).split()).replace("DOT", ".")
def exact(a, b): return float(normalise(a) == normalise(b))
def overlap(a, b):
    """Token-level F1 (multiset overlap) on normalised text."""
    x, y = normalise(a).split(), normalise(b).split()
    if not x or not y: return float(x == y)
    c = sum((Counter(x) & Counter(y)).values())
    return 2 * c / (len(x) + len(y))
class Embedder:
    def __init__(self):
        import onnxruntime as ort; from tokenizers import Tokenizer
        self.t = Tokenizer.from_file(EMB_DIR + "/tokenizer.json"); self.t.no_padding(); self.t.enable_truncation(256)
        self.s = ort.InferenceSession(EMB_DIR + "/model.onnx", providers=["CPUExecutionProvider"])
    def encode(self, text):
        ids = np.array([self.t.encode(text).ids], np.int64); m = np.ones_like(ids)
        h = self.s.run(None, {"input_ids": ids, "attention_mask": m, "token_type_ids": np.zeros_like(ids)})[0][0]
        v = h.mean(0)                                                     # mean pooling over tokens
        return v / np.linalg.norm(v)
def cosine01(u, v): return float(np.clip(u @ v, 0, 1))                    # negative cosine is clipped to 0
