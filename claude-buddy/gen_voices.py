#!/usr/bin/env python3
import os, sys, hashlib, json
from pathlib import Path

try:
    import numpy as np
    from scipy.io import wavfile
    from kokoro import generate
    VOICE_GEN_AVAILABLE = True
except ImportError as e:
    print(f"Warning: {e}. Voice files may not generate. Install with: pip install kokoro-onnx scipy numpy")
    VOICE_GEN_AVAILABLE = False
    generate = None

here = Path(__file__).parent
voice_dir = here / "voice"
voice_dir.mkdir(exist_ok=True)

LINES = {
    "morning": ["Good morning! Did you sleep okay?", "Morning! Okay, coffee first, then we take over the world."],
    "afternoon": ["Hey! Mind if I hang out down here for a bit?", "Afternoon! What are we working on?"],
    "toy_out": ["Ooh, a toy!", "Is that for me?"],
    "game_get": ["Oh, you're playing a game? Can I watch?", "Let me grab the couch, this looks good!"],
}

manifest = {}

for text in [t for lines in LINES.values() for t in lines]:
    fname = f"v_{hashlib.md5(text.encode()).hexdigest()[:8]}.wav"
    fpath = voice_dir / fname
    if fpath.exists():
        manifest[text] = fname
        continue
    if not VOICE_GEN_AVAILABLE:
        print(f"-- {text[:30]}: voice generation unavailable")
        continue
    try:
        samples, sr = generate(text, voice="af_heart", speed=1.0)
        samples = np.clip(samples * 32767, -32768, 32767).astype(np.int16)
        wavfile.write(str(fpath), sr, samples)
        manifest[text] = fname
        print(f"✓ {fname}")
    except Exception as e:
        print(f"✗ {text[:30]}: {e}")

with open(voice_dir / "manifest.json", "w") as f:
    json.dump(manifest, f)
print(f"Generated {len(manifest)} voices")
