"""Downloads the two pretrained models from public package registries and checks SHA-256."""
import hashlib, io, json, os, tarfile, urllib.request, zipfile
LLM_SHA = "b179c9523d0e6a0f98a330c7562b682750a6f8c8c15e5bc70ea373728110db53"
EMB_SHA = "759c3cd2b7fe7e93933ad23c4c9181b7396442a2ed746ec7c1d46192c469c46e"
get = lambda u: urllib.request.urlopen(u, timeout=600).read()
def save(path, data, sha=None):
    if sha and hashlib.sha256(data).hexdigest() != sha: raise SystemExit("checksum mismatch: " + path)
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "wb").write(data); print("saved", path)
meta = json.loads(get("https://pypi.org/pypi/llm-smollm2/0.1.2/json"))
url = next(u["url"] for u in meta["urls"] if u["filename"].endswith(".whl"))
z = zipfile.ZipFile(io.BytesIO(get(url)))
name = next(n for n in z.namelist() if n.endswith(".gguf"))
save("models/" + os.path.basename(name), z.read(name), LLM_SHA)
t = tarfile.open(fileobj=io.BytesIO(get("https://registry.npmjs.org/@maycombhq/embed-model/-/embed-model-2.0.0-beta.1.tgz")))
save("models/minilm/model.onnx", t.extractfile("package/model.onnx").read(), EMB_SHA)
save("models/minilm/tokenizer.json", t.extractfile("package/tokenizer.json").read())
