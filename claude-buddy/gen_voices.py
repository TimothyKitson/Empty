import argparse
import ast
import hashlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = ["claude_buddy.pyw", "claude_buddy_dad.pyw", "buddy_extras.py"]
TABLES = {"LINES", "EX_LINES", "EX_LINES_DAD"}


def strings(node):
    out = []
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        out.append(node.value)
    elif isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        for e in node.elts:
            out += strings(e)
    elif isinstance(node, ast.Dict):
        for e in node.values:
            out += strings(e)
    elif isinstance(node, ast.IfExp):
        out += strings(node.body) + strings(node.orelse)
    return out


def collect():
    texts = set()
    for name in SOURCES:
        path = os.path.join(HERE, name)
        if not os.path.exists(path):
            continue
        tree = ast.parse(open(path, encoding="utf-8").read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in TABLES for t in node.targets):
                texts.update(strings(node.value))
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("say", "set_state"):
                if node.func.attr == "say" and node.args:
                    texts.update(strings(node.args[0]))
                for kw in node.keywords:
                    if kw.arg == "line":
                        texts.update(strings(kw.value))
    return sorted(t for t in texts if t.strip() and any(c.isalpha() for c in t))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--voices", required=True)
    ap.add_argument("--voice", default="am_michael")
    ap.add_argument("--speed", type=float, default=1.05)
    ap.add_argument("--out", default=os.path.join(HERE, "voice"))
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()

    import lameenc
    import numpy as np
    from kokoro_onnx import Kokoro

    os.makedirs(a.out, exist_ok=True)
    texts = collect()
    print("lines:", len(texts))
    cache_path = os.path.join(a.out, "lengths.json")
    try:
        lengths = json.load(open(cache_path, encoding="utf-8"))
    except Exception:
        lengths = {}
    tts = Kokoro(a.model, a.voices)

    def fname(t):
        return "v_%s.mp3" % hashlib.md5((a.voice + "|" + t).encode("utf-8")).hexdigest()[:12]

    def make(t):
        fn = fname(t)
        path = os.path.join(a.out, fn)
        if os.path.exists(path) and fn in lengths:
            return t, fn, lengths[fn]
        samples, sr = tts.create(t, voice=a.voice, speed=a.speed, lang="en-us")
        pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype(np.int16)
        enc = lameenc.Encoder()
        enc.set_bit_rate(48)
        enc.set_in_sample_rate(sr)
        enc.set_channels(1)
        enc.set_quality(2)
        data = enc.encode(pcm.tobytes()) + enc.flush()
        with open(path, "wb") as f:
            f.write(data)
        return t, fn, round(len(samples) / float(sr), 3)

    manifest = {}
    done = 0
    with ThreadPoolExecutor(max_workers=max(1, a.jobs // 2)) as ex:
        for t, fn, dur in ex.map(make, texts):
            manifest[t] = [fn, dur]
            lengths[fn] = dur
            done += 1
            if done % 50 == 0:
                print(done, "/", len(texts), flush=True)
    keep = {v[0] for v in manifest.values()}
    for f in os.listdir(a.out):
        if f.endswith(".mp3") and f not in keep:
            os.remove(os.path.join(a.out, f))
    json.dump({k: v for k, v in lengths.items() if k in keep}, open(cache_path, "w", encoding="utf-8"))
    json.dump(manifest, open(os.path.join(a.out, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("voice files:", len(manifest))


if __name__ == "__main__":
    sys.exit(main())
