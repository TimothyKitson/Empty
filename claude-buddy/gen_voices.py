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


BITRATES = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320]
RATES = [44100, 48000, 32000]


def mp3_length(data):
    i = 0
    if data[:3] == b"ID3":
        i = 10 + ((data[6] & 127) << 21 | (data[7] & 127) << 14 | (data[8] & 127) << 7 | (data[9] & 127))
    frames = 0
    rate = 44100
    while i + 4 <= len(data):
        if data[i] != 0xFF or data[i + 1] & 0xE0 != 0xE0:
            i += 1
            continue
        br = (data[i + 2] >> 4) & 15
        sr = (data[i + 2] >> 2) & 3
        if br in (0, 15) or sr == 3 or (data[i + 1] >> 3) & 3 != 3:
            i += 1
            continue
        rate = RATES[sr]
        size = 144000 * BITRATES[br] // rate + ((data[i + 2] >> 1) & 1)
        frames += 1
        i += size
    return round(frames * 1152.0 / rate, 3)


def eleven(a, texts):
    import urllib.request
    os.makedirs(a.out, exist_ok=True)
    key = os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")

    def fname(t):
        return "e_%s.mp3" % hashlib.md5((a.voice_id + "|" + a.model_id + "|" + t).encode("utf-8")).hexdigest()[:12]

    def make(t):
        fn = fname(t)
        path = os.path.join(a.out, fn)
        if not os.path.exists(path):
            body = json.dumps({"text": t, "model_id": a.model_id, "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.2, "use_speaker_boost": True}}).encode("utf-8")
            url = "https://api.elevenlabs.io/v1/text-to-speech/%s?output_format=mp3_44100_64" % a.voice_id
            for attempt in range(6):
                try:
                    req = urllib.request.Request(url, data=body, headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
                    data = urllib.request.urlopen(req, timeout=60).read()
                    break
                except Exception as e:
                    if attempt == 5:
                        raise
                    print("retry", t[:30], e, flush=True)
                    import time
                    time.sleep(2 + attempt * 3)
            with open(path, "wb") as f:
                f.write(data)
        return t, fn, mp3_length(open(path, "rb").read())

    manifest = {}
    done = 0
    with ThreadPoolExecutor(max_workers=a.jobs) as ex:
        for t, fn, dur in ex.map(make, texts):
            manifest[t] = [fn, dur]
            done += 1
            if done % 50 == 0:
                print(done, "/", len(texts), flush=True)
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", default="kokoro", choices=("kokoro", "elevenlabs"))
    ap.add_argument("--voice-id", default="VcxG3gS9LOeusVhjV6fs")
    ap.add_argument("--model-id", default="eleven_multilingual_v2")
    ap.add_argument("--model")
    ap.add_argument("--voices")
    ap.add_argument("--voice", default="am_michael")
    ap.add_argument("--speed", type=float, default=1.05)
    ap.add_argument("--out", default=os.path.join(HERE, "voice"))
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()
    if a.engine == "elevenlabs":
        texts = collect()
        print("lines:", len(texts), "chars:", sum(len(t) for t in texts))
        manifest = eleven(a, texts)
        keep = {v[0] for v in manifest.values()}
        for f in os.listdir(a.out):
            if f.endswith(".mp3") and f not in keep:
                os.remove(os.path.join(a.out, f))
        lp = os.path.join(a.out, "lengths.json")
        if os.path.exists(lp):
            os.remove(lp)
        json.dump(manifest, open(os.path.join(a.out, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
        print("voice files:", len(manifest))
        return 0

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
