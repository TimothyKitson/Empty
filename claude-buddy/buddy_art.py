import datetime
import json
import math
import os
import random
import struct
import sys
import zlib

WIN = sys.platform == "win32"
PW, PH = 640, 480
SKIP_KEYS = {"restart_by_me", "coffee_day", "friday_day", "timed_done", "audio_fix_at", "audio_snooze_until"}
KINDS = (("paint", "Paintings"), ("clay", "Clay"), ("origami", "Origami"))
MAX_SHOW = 60


def docs_dir():
    if WIN:
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(260)
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:
                return buf.value
        except Exception:
            pass
    d = os.path.join(os.path.expanduser("~"), "Documents")
    return d if os.path.isdir(d) else os.path.expanduser("~")


def home():
    d = os.environ.get("CBUDDY_DIR") or os.path.join(docs_dir(), "cBuddy")
    try:
        os.makedirs(d, exist_ok=True)
        for _, sub in KINDS:
            os.makedirs(os.path.join(d, sub), exist_ok=True)
    except Exception:
        pass
    return d


def sub_dir(kind):
    return os.path.join(home(), dict(KINDS)[kind])


def safe_name(title):
    s = "".join(c for c in title if c.isalnum() or c in " -_").strip() or "Untitled"
    return s[:60]


def unique_path(folder, title, ext):
    base = safe_name(title)
    p = os.path.join(folder, base + ext)
    n = 2
    while os.path.exists(p):
        p = os.path.join(folder, "%s %d%s" % (base, n, ext))
        n += 1
    return p


def write_png(path, w, h, rgb):
    raw = bytearray()
    row = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * row:(y + 1) * row]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(png)
    os.replace(tmp, path)


def mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def ci(c):
    return tuple(max(0, min(255, int(round(v)))) for v in c)


def hexc(c):
    return "#%02x%02x%02x" % ci(c)


def jit(rng, c, a):
    return tuple(v + rng.uniform(-a, a) for v in c)


THEMES = {
    "morning": dict(sky=((96, 150, 214), (248, 222, 178)), sun=(255, 244, 205), far=(142, 152, 190), mid=(84, 100, 136), snow=(248, 248, 255), tree=(28, 66, 50), tree2=(62, 112, 70), land=(64, 104, 52), land2=(38, 70, 40), lake=((156, 186, 214), (52, 84, 124)), cloud=(255, 252, 246), mist=(236, 238, 245)),
    "sunset": dict(sky=((58, 48, 108), (255, 152, 92)), sun=(255, 224, 128), far=(132, 86, 126), mid=(74, 52, 88), snow=(255, 214, 196), tree=(24, 30, 38), tree2=(70, 60, 60), land=(48, 52, 38), land2=(30, 32, 28), lake=((214, 126, 110), (46, 38, 70)), cloud=(255, 186, 150), mist=(250, 190, 160)),
    "winter": dict(sky=((134, 168, 210), (236, 242, 252)), sun=(255, 252, 236), far=(166, 180, 206), mid=(102, 118, 150), snow=(255, 255, 255), tree=(30, 62, 64), tree2=(220, 232, 240), land=(234, 240, 248), land2=(190, 204, 222), lake=((176, 196, 222), (86, 108, 142)), cloud=(255, 255, 255), mist=(245, 248, 252)),
    "autumn": dict(sky=((110, 164, 218), (250, 226, 186)), sun=(255, 240, 200), far=(150, 138, 168), mid=(96, 88, 116), snow=(250, 246, 250), tree=(40, 70, 48), tree2=(230, 130, 50), land=(116, 104, 52), land2=(76, 64, 36), lake=((160, 184, 208), (60, 80, 110)), cloud=(255, 250, 240), mist=(244, 236, 226)),
    "night": dict(sky=((14, 18, 48), (64, 76, 128)), sun=(246, 244, 222), far=(46, 52, 90), mid=(26, 30, 58), snow=(186, 196, 228), tree=(10, 18, 26), tree2=(36, 50, 60), land=(20, 30, 34), land2=(12, 18, 22), lake=((50, 62, 104), (10, 14, 34)), cloud=(92, 100, 140), mist=(90, 100, 140)),
}
TITLES = {
    "morning": ["Misty Mountain Morning", "Quiet Lake Sunrise", "Happy Little Valley", "Morning by the Water", "Cabin Morning"],
    "sunset": ["Sunset Over the Ridge", "Golden Hour Lake", "Evening Glow", "Peach Sky Reflections", "Last Light"],
    "winter": ["Winter Stillness", "Snowy Peaks", "Frosty Lake", "Quiet Winter Cabin", "First Snow"],
    "autumn": ["Autumn Lake", "Fall Colors", "October Valley", "Golden Woods", "Maple Shore"],
    "night": ["Moonlit Lake", "Starry Ridge", "Midnight Mountains", "Night Reflections", "Silver Moon"],
}


def ell(cx, cy, rx, ry, n=18):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def ridge(rng, x0, x1, base, peaks, rough):
    pts = [(x0, base - 0.02)]
    xs = [x0] + [p[0] for p in peaks] + [x1]
    ys = [base - 0.02] + [p[1] for p in peaks] + [base - 0.01]
    for i in range(len(xs) - 1):
        a, b = (xs[i], ys[i]), (xs[i + 1], ys[i + 1])
        seg = [a, b]
        for _ in range(4):
            nxt = [seg[0]]
            for j in range(len(seg) - 1):
                p, q = seg[j], seg[j + 1]
                m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + rng.uniform(-rough, rough) * abs(q[0] - p[0]))
                nxt += [m, q]
            seg = nxt
        pts += seg[1:]
    return pts


def evergreen(rng, x, base, h, w, col, hi, snow=None):
    shapes = []
    tiers = max(5, int(h * 40))
    left, right = [], []
    for i in range(tiers + 1):
        u = i / tiers
        y = base - h + h * u
        r = w * (0.08 + 0.92 * u) * (0.55 if i % 2 else 1.0) * rng.uniform(0.85, 1.15)
        left.append((x - r, y))
        right.append((x + r, y))
    trunk = [(x - w * 0.09, base - h * 0.08), (x + w * 0.09, base - h * 0.08), (x + w * 0.1, base + h * 0.02), (x - w * 0.1, base + h * 0.02)]
    shapes.append(("poly", trunk, (70, 48, 36)))
    shapes.append(("poly", [(x, base - h - h * 0.03)] + right + list(reversed(left)), col))
    for i in range(2, tiers + 1, 2):
        u = i / tiers
        y = base - h + h * u
        r = w * u * rng.uniform(0.7, 0.95)
        shapes.append(("poly", [(x + r * 0.15, y - h * 0.07), (x + r, y), (x + r * 0.3, y + h * 0.015)], hi))
        if snow:
            shapes.append(("poly", [(x - r * 0.9, y - h * 0.005), (x - r * 0.2, y - h * 0.06), (x - r * 0.05, y - h * 0.02)], snow))
    return shapes


def leafy(rng, x, base, h, w, cols):
    shapes = [("poly", [(x - w * 0.07, base - h * 0.45), (x + w * 0.07, base - h * 0.45), (x + w * 0.09, base), (x - w * 0.09, base)], (80, 54, 38))]
    for i in range(7):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0.0, 0.32)
        cx, cy = x + math.cos(a) * w * r, base - h * 0.62 + math.sin(a) * h * r * 0.7
        shapes.append(("poly", ell(cx, cy, w * rng.uniform(0.3, 0.45), h * rng.uniform(0.2, 0.3), 12), jit(rng, rng.choice(cols), 14)))
    return shapes


def make_painting(seed=None, theme=None):
    rng = random.Random(seed)
    theme = theme or rng.choice(list(THEMES))
    P = THEMES[theme]
    title = rng.choice(TITLES[theme])
    hz = rng.uniform(0.56, 0.64)
    G = []

    def add(g, kind, pts, col, alpha=1.0, easel=True):
        G.append({"g": g, "k": kind, "p": pts, "c": col, "a": alpha, "e": easel})

    add(0, "grad", (0.0, 0.0, 1.0, hz + 0.02), P["sky"])
    for _ in range(140):
        y = rng.uniform(0.0, hz)
        x = rng.uniform(-0.05, 1.0)
        c = jit(rng, mix(P["sky"][0], P["sky"][1], y / hz), 9)
        ln = rng.uniform(0.05, 0.16)
        add(0, "poly", [(x, y), (x + ln, y - 0.002), (x + ln, y + 0.006), (x, y + 0.008)], c, 1.0, False)
    sx, sy = rng.uniform(0.2, 0.8), rng.uniform(0.12, hz * 0.55)
    if theme == "night":
        for _ in range(60):
            x, y = rng.uniform(0, 1), rng.uniform(0, hz * 0.8)
            r = rng.uniform(0.002, 0.005)
            add(1, "poly", ell(x, y, r, r * 1.33, 6), (240, 240, 255), 1.0, False)
        for i in range(5):
            r = 0.16 - 0.02 * i
            add(1, "poly", ell(sx, sy, r, r * 1.33, 28), P["sun"], 0.05, False)
        add(1, "poly", ell(sx, sy, 0.05, 0.066, 18), P["sun"])
        add(1, "poly", ell(sx + 0.018, sy - 0.012, 0.042, 0.056, 16), P["sky"][0], 0.9)
    elif theme != "winter" or rng.random() < 0.5:
        for i in range(6):
            r = 0.24 - 0.03 * i
            add(1, "poly", ell(sx, sy, r, r * 1.33, 28), P["sun"], 0.08, False)
        add(1, "poly", ell(sx, sy, 0.055, 0.073, 18), P["sun"])
    for _ in range(rng.randint(2, 4)):
        cx, cy = rng.uniform(0.05, 0.95), rng.uniform(0.06, hz * 0.6)
        w = rng.uniform(0.12, 0.24)
        shade_c = mix(P["cloud"], P["sky"][0], 0.35)
        for i in range(6):
            ox = rng.uniform(-w, w) * 0.6
            add(2, "poly", ell(cx + ox, cy + 0.012, w * rng.uniform(0.25, 0.4), w * 0.22, 14), shade_c)
        for i in range(7):
            ox = rng.uniform(-w, w) * 0.6
            add(2, "poly", ell(cx + ox, cy - rng.uniform(0.0, 0.02), w * rng.uniform(0.22, 0.38), w * rng.uniform(0.18, 0.28), 14), jit(rng, P["cloud"], 6))
    n = rng.randint(2, 3)
    peaks = sorted((rng.uniform(0.08, 0.92), rng.uniform(hz - 0.36, hz - 0.2)) for _ in range(n))
    far = ridge(rng, -0.02, 1.02, hz, peaks, 0.35)
    far_poly = far + [(1.02, hz + 0.01), (-0.02, hz + 0.01)]
    add(3, "poly", far_poly, P["far"])
    mtn_snow = []
    for px, py in peaks:
        d = hz - py
        try:
            pi = far.index((px, py))
        except ValueError:
            continue
        cut = py + d * rng.uniform(0.3, 0.4)
        lo = pi
        while lo > 0 and far[lo - 1][1] < cut and far[lo - 1][0] > px - d * 0.7:
            lo -= 1
        hi = pi
        while hi < len(far) - 1 and far[hi + 1][1] < cut and far[hi + 1][0] < px + d * 0.7:
            hi += 1
        top = far[lo:hi + 1]
        if len(top) < 3:
            continue
        x0, x1 = top[0][0], top[-1][0]
        half = max(1e-3, max(px - x0, x1 - px))
        bot = []
        for i, (x, y) in enumerate(reversed(top)):
            taper = 1 - abs(x - px) / half
            bot.append((x, min(cut + d * 0.05, y + d * taper * (rng.uniform(0.16, 0.3) if i % 2 else rng.uniform(0.04, 0.1)))))
        snow = top + bot
        mtn_snow.append(snow)
        add(4, "poly", snow, P["snow"])
        right = far[pi:hi + 1]
        if len(right) >= 2:
            sh = right[:]
            for i in range(5):
                u = (i + 1) / 6
                sh.append((right[-1][0] + (px - right[-1][0]) * u + rng.uniform(-0.01, 0.01) - d * 0.06 * (i % 2), right[-1][1] + (py - right[-1][1]) * u + d * 0.04))
            add(4, "poly", sh, mix(P["snow"], P["far"], 0.45))
    m2 = sorted((rng.uniform(-0.1, 1.1), rng.uniform(hz - 0.17, hz - 0.08)) for _ in range(rng.randint(2, 4)))
    mid = ridge(rng, -0.05, 1.05, hz + 0.01, m2, 0.45)
    mid_poly = mid + [(1.05, hz + 0.02), (-0.05, hz + 0.02)]
    add(5, "poly", mid_poly, P["mid"])
    for px, py in m2:
        d = hz - py
        if 0.0 < px < 1.0:
            add(5, "poly", [(px, py), (px - d * 0.5, py + d * 0.7), (px - d * 0.2, py + d * 0.55), (px - d * 0.08, py + d * 0.8)], mix(P["mid"], P["snow"], 0.35))
    add(6, "mist", (hz - 0.07, hz + 0.01), P["mist"], 0.55, False)
    add(7, "grad", (0.0, hz, 1.0, 1.0), P["lake"])
    flip = lambda pts, k=0.55: [(x, hz + (hz - y) * k) for x, y in pts]
    add(7, "poly", flip(far_poly), mix(P["far"], P["lake"][0], 0.5))
    for s in mtn_snow:
        add(7, "poly", flip(s), mix(P["snow"], P["lake"][0], 0.55))
    add(7, "poly", flip(mid_poly, 0.6), mix(P["mid"], P["lake"][1], 0.4))
    line = [(-0.02, hz + 0.01)]
    x = -0.02
    while x < 1.02:
        x += rng.uniform(0.008, 0.018)
        line.append((x, hz - rng.uniform(0.012, 0.045)))
        x += rng.uniform(0.006, 0.012)
        line.append((x, hz - rng.uniform(0.0, 0.01)))
    tl = line + [(1.02, hz + 0.012), (-0.02, hz + 0.012)]
    add(8, "poly", tl, mix(P["tree"], P["mid"], 0.3))
    add(8, "poly", flip(tl, 0.8), mix(mix(P["tree"], P["mid"], 0.3), P["lake"][1], 0.35))
    for _ in range(26):
        y = rng.uniform(hz + 0.03, 0.95)
        x = rng.uniform(0.0, 0.95)
        ln = rng.uniform(0.04, 0.2) * (0.4 + (y - hz))
        c = mix(P["lake"][0], (255, 255, 255), 0.45)
        add(9, "poly", [(x, y), (x + ln, y), (x + ln, y + 0.0035), (x, y + 0.0035)], c)
    for _ in range(90):
        y = rng.uniform(hz + 0.02, 1.0)
        x = rng.uniform(-0.05, 1.0)
        c = jit(rng, mix(P["lake"][0], P["lake"][1], (y - hz) / (1 - hz)), 8)
        ln = rng.uniform(0.05, 0.18)
        add(7, "poly", [(x, y), (x + ln, y), (x + ln, y + 0.005), (x, y + 0.005)], c, 1.0, False)
    lw, rw = rng.uniform(0.25, 0.45), rng.uniform(0.25, 0.45)
    lh = hz + rng.uniform(0.08, 0.16)
    rh = hz + rng.uniform(0.08, 0.16)
    left = [(-0.02, lh)]
    for i in range(1, 9):
        u = i / 8
        left.append((lw * u, lh + (1.02 - lh) * u ** 2.2 + rng.uniform(-0.008, 0.008)))
    left += [(lw + 0.15, 1.02), (-0.02, 1.02)]
    right = [(1.02, rh)]
    for i in range(1, 9):
        u = i / 8
        right.append((1 - rw * u, rh + (1.02 - rh) * u ** 2.2 + rng.uniform(-0.008, 0.008)))
    right += [(1 - rw - 0.15, 1.02), (1.02, 1.02)]
    add(10, "poly", left, P["land"])
    add(10, "poly", right, P["land"])
    add(10, "poly", [(-0.02, 0.9), (lw * 0.5, 0.93), (lw + 0.15, 1.02), (-0.02, 1.02)], P["land2"])
    add(10, "poly", [(1.02, 0.9), (1 - rw * 0.5, 0.93), (1 - rw - 0.15, 1.02), (1.02, 1.02)], P["land2"])
    for _ in range(70):
        side = rng.random() < 0.5
        u = rng.uniform(0.0, 1.0)
        x = (lw * u) if side else (1 - rw * u)
        y0 = (lh if side else rh) + (1.02 - (lh if side else rh)) * u ** 2.2
        y = rng.uniform(y0 + 0.01, 1.0)
        c = jit(rng, mix(P["land"], P["tree2"], rng.uniform(0, 0.4)), 12)
        add(10, "poly", [(x, y), (x + 0.02, y - 0.012), (x + 0.035, y + 0.002)], c, 1.0, False)
    if rng.random() < 0.45:
        side = rng.random() < 0.5
        cx = rng.uniform(0.07, lw * 0.6) if side else 1 - rng.uniform(0.07, rw * 0.6)
        u = abs(cx - (0 if side else 1)) / (lw if side else rw)
        cy = (lh if side else rh) + (1.02 - (lh if side else rh)) * u ** 2.2 + 0.035
        w, h = 0.06, 0.045
        wall = (128, 84, 56) if theme != "night" else (60, 44, 40)
        add(11, "poly", [(cx - w, cy), (cx + w, cy), (cx + w, cy - h), (cx - w, cy - h)], wall)
        add(11, "poly", [(cx + w, cy), (cx + w * 1.6, cy - 0.01), (cx + w * 1.6, cy - h - 0.005), (cx + w, cy - h)], mix(wall, (0, 0, 0), 0.3))
        add(11, "poly", [(cx - w * 1.15, cy - h), (cx + w * 1.15, cy - h), (cx + w * 0.4, cy - h - 0.045), (cx - w * 0.55, cy - h - 0.045)], (90, 60, 50) if theme != "winter" else (250, 252, 255))
        add(11, "poly", [(cx - 0.012, cy), (cx + 0.012, cy), (cx + 0.012, cy - 0.028), (cx - 0.012, cy - 0.028)], (50, 34, 26))
        add(11, "poly", [(cx + 0.025, cy - 0.025), (cx + 0.045, cy - 0.025), (cx + 0.045, cy - 0.038), (cx + 0.025, cy - 0.038)], (255, 214, 120) if theme in ("night", "sunset") else (190, 210, 230))
    snow = P["snow"] if theme == "winter" else None
    trees = []
    for side in (0, 1):
        for _ in range(rng.randint(2, 4)):
            u = rng.uniform(0.0, 0.9)
            x = lw * u if side == 0 else 1 - rw * u
            yb = (lh if side == 0 else rh) + (1.02 - (lh if side == 0 else rh)) * u ** 2.2 + rng.uniform(0.02, 0.1)
            h = rng.uniform(0.3, 0.55) * (0.6 + 0.4 * (yb - hz) / (1 - hz))
            trees.append((yb, x, h))
    for yb, x, h in sorted(trees):
        if theme == "autumn" and rng.random() < 0.5:
            for s in leafy(rng, x, yb, h * 0.75, h * 0.35, [(230, 130, 50), (214, 80, 44), (240, 190, 70)]):
                add(12, *s)
        else:
            for s in evergreen(rng, x, yb, h, h * 0.16, jit(rng, P["tree"], 6), mix(P["tree"], P["tree2"] if theme != "winter" else (90, 130, 110), 0.55), snow):
                add(12, *s)
    for _ in range(rng.randint(5, 9)):
        side = rng.random() < 0.5
        x = rng.uniform(0.0, lw * 0.9) if side else 1 - rng.uniform(0.0, rw * 0.9)
        y = rng.uniform(0.86, 0.99)
        r = rng.uniform(0.03, 0.06)
        add(13, "poly", ell(x, y, r, r * 0.75, 12), P["land2"] if theme != "winter" else (60, 90, 80))
        add(13, "poly", ell(x + r * 0.25, y - r * 0.25, r * 0.55, r * 0.4, 10), mix(P["land"], P["tree2"], 0.5) if theme != "winter" else (240, 246, 252))
    return {"title": title, "theme": theme, "shapes": G, "hz": hz}


def raster(pic, w=PW, h=PH):
    img = bytearray(w * h * 3)
    for s in pic["shapes"]:
        k = s["k"]
        if k == "grad":
            x0, y0, x1, y1 = s["p"]
            top, bot = s["c"]
            ya, yb = int(y0 * h), min(h, int(y1 * h) + 1)
            for y in range(ya, yb):
                t = (y - ya) / max(1, yb - ya - 1)
                c = bytes(ci(mix(top, bot, t)))
                img[y * w * 3:(y + 1) * w * 3] = c * w
        elif k == "mist":
            y0, y1 = s["p"]
            col = s["c"]
            ya, yb = int(y0 * h), int(y1 * h)
            for y in range(ya, yb):
                t = (y - ya) / max(1, yb - ya)
                a = s["a"] * math.sin(math.pi * t) ** 0.7
                row = y * w * 3
                for i in range(row, row + w * 3, 3):
                    img[i] = int(img[i] + (col[0] - img[i]) * a)
                    img[i + 1] = int(img[i + 1] + (col[1] - img[i + 1]) * a)
                    img[i + 2] = int(img[i + 2] + (col[2] - img[i + 2]) * a)
        else:
            fill_poly(img, w, h, [(x * w, y * h) for x, y in s["p"]], ci(s["c"]), s["a"])
    rng = random.Random(len(pic["shapes"]))
    for y in range(0, h, 2):
        row = y * w * 3
        for _ in range(w // 24):
            i = row + rng.randrange(w) * 3
            d = rng.randint(-10, 10)
            for j in range(i, min(i + 3 * rng.randint(2, 6), row + w * 3)):
                img[j] = max(0, min(255, img[j] + d))
    return img


def fill_poly(img, w, h, pts, col, a):
    n = len(pts)
    if n < 3:
        return
    ys = [p[1] for p in pts]
    ya, yb = max(0, int(min(ys))), min(h - 1, int(max(ys)) + 1)
    cb = bytes(col)
    for y in range(ya, yb + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        row = y * w * 3
        for j in range(0, len(xs) - 1, 2):
            a0 = max(0, int(xs[j] + 0.5))
            a1 = min(w, int(xs[j + 1] + 0.5))
            if a1 <= a0:
                continue
            if a >= 0.999:
                img[row + a0 * 3:row + a1 * 3] = cb * (a1 - a0)
            else:
                for i in range(row + a0 * 3, row + a1 * 3, 3):
                    img[i] = int(img[i] + (col[0] - img[i]) * a)
                    img[i + 1] = int(img[i + 1] + (col[1] - img[i + 1]) * a)
                    img[i + 2] = int(img[i + 2] + (col[2] - img[i + 2]) * a)


def easel_faces(pic):
    out = []
    for s in pic["shapes"]:
        if not s["e"]:
            continue
        if s["k"] == "grad":
            x0, y0, x1, y1 = s["p"]
            top, bot = s["c"]
            n = 7
            for i in range(n):
                a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
                out.append((s["g"], [(x0, a), (x1, a), (x1, b + 0.004), (x0, b + 0.004)], hexc(mix(top, bot, (i + 0.5) / n))))
        elif s["k"] == "poly":
            out.append((s["g"], s["p"], hexc(s["c"])))
    return out


def save_painting(pic):
    folder = sub_dir("paint")
    path = unique_path(folder, pic["title"], ".png")
    write_png(path, PW, PH, raster(pic))
    return path


def orient(verts, faces, center):
    out = []
    for f in faces:
        a, b, c = verts[f[0]], verts[f[1]], verts[f[2]]
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        m = [sum(verts[i][k] for i in f) / len(f) for k in range(3)]
        if sum(n[k] * (m[k] - center[k]) for k in range(3)) < 0:
            f = tuple(reversed(f))
        out.append(tuple(f))
    return out


class Part:
    def __init__(self, verts, faces, color, center, two=False):
        self.verts = verts
        self.color = color
        self.center = center
        self.faces = list(faces) if two else orient(verts, faces, center)
        if two:
            self.faces += [tuple(reversed(f)) for f in faces]


def p_sphere(rng, c, r, color, seg=8, rings=5, lump=0.06, squash=None, rot=0.0):
    rx, ry, rz = r if isinstance(r, tuple) else (r, r, r)
    vs = [(c[0], c[1] + ry * (1 + rng.uniform(-lump, lump)), c[2])]
    for i in range(1, rings):
        ph = math.pi * i / rings
        for j in range(seg):
            th = 2 * math.pi * j / seg + rot
            k = 1 + rng.uniform(-lump, lump)
            vs.append((c[0] + rx * k * math.sin(ph) * math.sin(th), c[1] + ry * k * math.cos(ph), c[2] + rz * k * math.sin(ph) * math.cos(th)))
    vs.append((c[0], c[1] - ry * (1 + rng.uniform(-lump, lump)), c[2]))
    last = len(vs) - 1
    fs = []
    for j in range(seg):
        j2 = (j + 1) % seg
        fs.append((0, 1 + j, 1 + j2))
        for i in range(rings - 2):
            a = 1 + i * seg
            fs.append((a + j, a + seg + j, a + seg + j2, a + j2))
        fs.append((last, 1 + (rings - 2) * seg + j2, 1 + (rings - 2) * seg + j))
    return Part(vs, fs, color, c)


def p_lathe(rng, c, prof, color, seg=8, lump=0.04):
    vs = []
    for r, y in prof:
        for j in range(seg):
            th = 2 * math.pi * j / seg
            k = r * (1 + rng.uniform(-lump, lump))
            vs.append((c[0] + k * math.sin(th), c[1] + y, c[2] + k * math.cos(th)))
    fs = []
    for i in range(len(prof) - 1):
        for j in range(seg):
            j2 = (j + 1) % seg
            a, b = i * seg, (i + 1) * seg
            fs.append((a + j, a + j2, b + j2, b + j))
    vs.append((c[0], c[1] + prof[0][1], c[2]))
    vs.append((c[0], c[1] + prof[-1][1], c[2]))
    b0, b1 = len(vs) - 2, len(vs) - 1
    top = (len(prof) - 1) * seg
    for j in range(seg):
        j2 = (j + 1) % seg
        fs.append((b0, j2, j))
        fs.append((b1, top + j, top + j2))
    my = sum(y for _, y in prof) / len(prof)
    return Part(vs, fs, color, (c[0], c[1] + my, c[2]))


def p_cone(rng, base, tip, r, color, seg=6):
    bx, by, bz = base
    d = (tip[0] - bx, tip[1] - by, tip[2] - bz)
    ln = math.sqrt(sum(v * v for v in d)) or 1e-6
    d = tuple(v / ln for v in d)
    up = (0.0, 1.0, 0.0) if abs(d[1]) < 0.9 else (1.0, 0.0, 0.0)
    u = (d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2], d[0] * up[1] - d[1] * up[0])
    ul = math.sqrt(sum(v * v for v in u))
    u = tuple(v / ul for v in u)
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
    vs = []
    for j in range(seg):
        th = 2 * math.pi * j / seg
        k = r * (1 + rng.uniform(-0.05, 0.05))
        vs.append(tuple(base[i] + k * (math.cos(th) * u[i] + math.sin(th) * v[i]) for i in range(3)))
    vs.append(tuple(tip))
    vs.append(tuple(base))
    t, b = seg, seg + 1
    fs = [(j, (j + 1) % seg, t) for j in range(seg)] + [(b, (j + 1) % seg, j) for j in range(seg)]
    return Part(vs, fs, color, tuple(base[i] + (tip[i] - base[i]) * 0.3 for i in range(3)))


def p_box(c, h, color):
    x, y, z = c
    a, b, d = h
    vs = [(x + sx * a, y + sy * b, z + sz * d) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return Part(vs, fs, color, c)


def p_flat(tris, color):
    vs = []
    fs = []
    for t in tris:
        fs.append(tuple(range(len(vs), len(vs) + len(t))))
        vs += [tuple(p) for p in t]
    return Part(vs, fs, color, (0.0, 0.0, 0.0), two=True)


CLAY = {
    "white": (238, 236, 228), "black": (46, 44, 50), "orange": (236, 128, 52), "red": (206, 62, 54), "cream": (240, 226, 196),
    "green": (86, 156, 82), "dkgreen": (58, 116, 62), "yellow": (246, 204, 62), "brown": (140, 92, 58), "terra": (196, 104, 66),
    "pink": (240, 140, 170), "blue": (84, 140, 214), "grey": (150, 150, 160), "claude": (217, 119, 87), "purple": (150, 110, 200),
}


def eyes(rng, y, z, x, r=0.035):
    return [p_sphere(rng, (-x, y, z), r, CLAY["black"], 5, 3, 0.0), p_sphere(rng, (x, y, z), r, CLAY["black"], 5, 3, 0.0)]


def clay_model(kind, rng):
    C = CLAY
    P = []
    if kind == "snowman":
        P += [p_sphere(rng, (0, 0.2, 0), 0.22, C["white"]), p_sphere(rng, (0, 0.52, 0), 0.16, C["white"]), p_sphere(rng, (0, 0.76, 0), 0.12, C["white"])]
        P += eyes(rng, 0.8, 0.1, 0.045, 0.02)
        P.append(p_cone(rng, (0, 0.76, 0.1), (0, 0.74, 0.25), 0.025, C["orange"]))
        P += [p_sphere(rng, (0, 0.55, 0.15), 0.02, C["black"], 5, 3, 0.0), p_sphere(rng, (0, 0.47, 0.155), 0.02, C["black"], 5, 3, 0.0)]
        P.append(p_lathe(rng, (0, 0.85, 0), [(0.14, 0.0), (0.14, 0.02), (0.085, 0.02), (0.085, 0.15), (0.0, 0.15)], C["black"], 8, 0.0))
        P.append(p_lathe(rng, (0, 0.62, 0), [(0.13, 0.0), (0.135, 0.04), (0.0, 0.04)], C["red"], 8, 0.05))
    elif kind == "mushroom":
        P.append(p_lathe(rng, (0, 0, 0), [(0.12, 0.0), (0.1, 0.15), (0.09, 0.35), (0.0, 0.36)], C["cream"], 8))
        P.append(p_lathe(rng, (0, 0.32, 0), [(0.36, 0.0), (0.34, 0.1), (0.26, 0.22), (0.12, 0.3), (0.0, 0.32)], C["red"], 10, 0.05))
        for i in range(6):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(0.12, 0.26)
            y = 0.32 + 0.3 * (1 - (r / 0.36) ** 2)
            P.append(p_sphere(rng, (r * math.sin(a), y, r * math.cos(a)), (0.04, 0.02, 0.04), C["white"], 6, 3, 0.0))
        P += eyes(rng, 0.22, 0.1, 0.035, 0.018)
    elif kind == "cat":
        col = rng.choice([C["orange"], C["grey"], C["black"], C["cream"]])
        P.append(p_sphere(rng, (0, 0.22, 0), (0.2, 0.22, 0.18), col))
        P.append(p_sphere(rng, (0, 0.55, 0.03), 0.16, col))
        P.append(p_cone(rng, (-0.09, 0.66, 0.02), (-0.12, 0.8, 0.0), 0.05, col, 5))
        P.append(p_cone(rng, (0.09, 0.66, 0.02), (0.12, 0.8, 0.0), 0.05, col, 5))
        P += eyes(rng, 0.58, 0.16, 0.05, 0.022)
        P.append(p_sphere(rng, (0, 0.52, 0.18), 0.018, C["pink"], 5, 3, 0.0))
        for i in range(5):
            u = i / 4
            P.append(p_sphere(rng, (0.18 + 0.08 * math.sin(u * 2.5), 0.06 + 0.32 * u, -0.14), 0.045, col, 6, 4))
        P += [p_sphere(rng, (-0.08, 0.03, 0.13), (0.06, 0.04, 0.07), col, 6, 3), p_sphere(rng, (0.08, 0.03, 0.13), (0.06, 0.04, 0.07), col, 6, 3)]
    elif kind == "duck":
        P.append(p_sphere(rng, (0, 0.2, 0), (0.26, 0.18, 0.2), C["yellow"]))
        P.append(p_sphere(rng, (0, 0.48, 0.1), 0.14, C["yellow"]))
        P.append(p_sphere(rng, (0, 0.45, 0.25), (0.07, 0.025, 0.08), C["orange"], 6, 3))
        P += eyes(rng, 0.52, 0.2, 0.06, 0.022)
        P.append(p_cone(rng, (0, 0.26, -0.15), (0, 0.38, -0.3), 0.07, C["yellow"], 6))
        P += [p_sphere(rng, (-0.21, 0.24, 0), (0.05, 0.1, 0.14), C["yellow"], 6, 3), p_sphere(rng, (0.21, 0.24, 0), (0.05, 0.1, 0.14), C["yellow"], 6, 3)]
    elif kind == "cactus":
        P.append(p_lathe(rng, (0, 0, 0), [(0.16, 0.0), (0.2, 0.2), (0.22, 0.22), (0.0, 0.22)], C["terra"], 10, 0.02))
        P.append(p_lathe(rng, (0, 0.2, 0), [(0.1, 0.0), (0.11, 0.25), (0.1, 0.48), (0.06, 0.56), (0.0, 0.58)], C["green"], 8))
        P.append(p_lathe(rng, (-0.18, 0.42, 0), [(0.05, 0.0), (0.055, 0.15), (0.0, 0.2)], C["green"], 6))
        P.append(p_sphere(rng, (-0.13, 0.42, 0), (0.07, 0.04, 0.05), C["green"], 6, 3))
        P.append(p_lathe(rng, (0.17, 0.5, 0), [(0.045, 0.0), (0.05, 0.12), (0.0, 0.16)], C["green"], 6))
        P.append(p_sphere(rng, (0.12, 0.5, 0), (0.06, 0.035, 0.045), C["green"], 6, 3))
        P.append(p_sphere(rng, (0, 0.8, 0), (0.06, 0.04, 0.06), C["pink"], 6, 3))
    elif kind == "penguin":
        P.append(p_sphere(rng, (0, 0.33, 0), (0.2, 0.33, 0.18), C["black"]))
        P.append(p_sphere(rng, (0, 0.3, 0.06), (0.15, 0.26, 0.14), C["white"]))
        P += eyes(rng, 0.5, 0.15, 0.06, 0.02)
        P.append(p_cone(rng, (0, 0.45, 0.16), (0, 0.42, 0.27), 0.035, C["orange"], 5))
        P += [p_sphere(rng, (-0.08, 0.02, 0.1), (0.06, 0.02, 0.08), C["orange"], 6, 3), p_sphere(rng, (0.08, 0.02, 0.1), (0.06, 0.02, 0.08), C["orange"], 6, 3)]
        P += [p_sphere(rng, (-0.2, 0.3, 0), (0.04, 0.16, 0.08), C["black"], 6, 3), p_sphere(rng, (0.2, 0.3, 0), (0.04, 0.16, 0.08), C["black"], 6, 3)]
    elif kind == "vase":
        cols = rng.sample([C["blue"], C["terra"], C["cream"], C["purple"], C["green"]], 2)
        prof = [(0.14, 0.0), (0.24, 0.15), (0.26, 0.3), (0.18, 0.5), (0.1, 0.62), (0.13, 0.72), (0.11, 0.72)]
        P.append(p_lathe(rng, (0, 0, 0), prof, cols[0], 12, 0.025))
        P.append(p_lathe(rng, (0, 0.24, 0), [(0.262, 0.0), (0.268, 0.06), (0.262, 0.12)], cols[1], 12, 0.0))
        for i in range(3):
            P.append(p_sphere(rng, (0.04 * (i - 1), 0.8 + 0.05 * i, 0), (0.05, 0.05, 0.05), C["pink"] if i != 1 else C["yellow"], 6, 3))
    elif kind == "turtle":
        P.append(p_lathe(rng, (0, 0.06, 0), [(0.3, 0.0), (0.28, 0.1), (0.2, 0.2), (0.0, 0.25)], C["dkgreen"], 8, 0.03))
        P.append(p_sphere(rng, (0, 0.06, 0), (0.29, 0.05, 0.29), C["green"], 10, 3))
        P.append(p_sphere(rng, (0, 0.14, 0.36), 0.1, C["green"]))
        P += eyes(rng, 0.17, 0.44, 0.045, 0.018)
        for sx in (-1, 1):
            for sz in (-1, 1):
                P.append(p_sphere(rng, (sx * 0.22, 0.04, sz * 0.2), (0.07, 0.05, 0.07), C["green"], 6, 3))
    else:
        iv = (240, 232, 220)
        P.append(p_sphere(rng, (0, 0.34, 0), (0.25, 0.26, 0.22), iv, 12, 7, 0.03))
        P += [p_sphere(rng, (-0.26, 0.3, 0.02), (0.06, 0.11, 0.06), iv, 6, 4), p_sphere(rng, (0.26, 0.3, 0.02), (0.06, 0.11, 0.06), iv, 6, 4)]
        P += [p_sphere(rng, (-0.1, 0.05, 0.05), (0.08, 0.05, 0.1), C["claude"], 6, 3), p_sphere(rng, (0.1, 0.05, 0.05), (0.08, 0.05, 0.1), C["claude"], 6, 3)]
        P += eyes(rng, 0.4, 0.2, 0.07, 0.028)
        P.append(p_sphere(rng, (0, 0.32, 0.21), (0.04, 0.018, 0.02), (120, 60, 60), 6, 3, 0.0))
        P.append(p_cone(rng, (0, 0.58, 0), (0, 0.68, 0), 0.02, C["claude"], 5))
        for i in range(10):
            a = 2 * math.pi * i / 10
            r = 0.13 if i % 2 == 0 else 0.09
            P.append(p_cone(rng, (0, 0.7, 0), (r * math.cos(a), 0.7 + r * math.sin(a), 0), 0.025, C["claude"], 4))
    return P


CLAY_KINDS = {"snowman": "Snowman", "mushroom": "Mushroom", "cat": "Cat", "duck": "Duck", "cactus": "Cactus", "penguin": "Penguin", "vase": "Flower Vase", "turtle": "Turtle", "me": "Mini Me"}
PAPERS = [(226, 70, 70), (70, 130, 220), (246, 200, 60), (240, 130, 170), (90, 170, 100), (250, 248, 240), (160, 110, 210), (240, 140, 60)]


def origami_model(kind, col):
    tris = []
    if kind == "crane":
        B0, B1, BL, BR = (0, 0.12, 0), (0, 0.34, 0), (0, 0.18, 0.1), (0, 0.18, -0.1)
        F, K = (-0.14, 0.2, 0), (0.14, 0.2, 0)
        tris += [(B0, BL, F), (B0, F, BR), (B0, K, BL), (B0, BR, K), (B1, F, BL), (B1, BR, F), (B1, BL, K), (B1, K, BR)]
        tris += [(F, (-0.4, 0.55, 0.0), (-0.1, 0.26, 0.015)), ((-0.4, 0.55, 0.0), (-0.48, 0.5, 0.0), (-0.38, 0.5, 0.0))]
        tris += [(K, (0.44, 0.52, 0.0), (0.1, 0.26, 0.015))]
        tris += [((-0.08, 0.3, 0.02), (0.1, 0.3, 0.02), (0.06, 0.62, 0.42)), ((-0.08, 0.3, -0.02), (0.1, 0.3, -0.02), (0.06, 0.62, -0.42))]
        tris += [((-0.08, 0.3, 0.02), (0.06, 0.62, 0.42), (-0.02, 0.48, 0.2)), ((-0.08, 0.3, -0.02), (0.06, 0.62, -0.42), (-0.02, 0.48, -0.2))]
    elif kind == "boat":
        a, b = 0.42, 0.14
        L, R = (-a, 0.22, 0), (a, 0.22, 0)
        f0, f1, k0, k1 = (-a * 0.6, 0.0, b), (a * 0.6, 0.0, b), (-a * 0.6, 0.0, -b), (a * 0.6, 0.0, -b)
        tris += [(L, f0, f1), (L, f1, R), (L, k1, k0), (L, R, k1), (f0, k0, k1), (f0, k1, f1), (L, k0, f0), (R, f1, k1)]
        top = (0, 0.62, 0)
        tris += [((-a * 0.55, 0.2, 0.02), (a * 0.55, 0.2, 0.02), top), ((-a * 0.55, 0.2, -0.02), (a * 0.55, 0.2, -0.02), top)]
    elif kind == "fox":
        b0, b1, b2, b3 = (-0.18, 0.0, 0.12), (0.18, 0.0, 0.12), (0.0, 0.0, -0.16), (0.0, 0.42, 0.02)
        tris += [(b0, b1, b3), (b1, b2, b3), (b2, b0, b3), (b0, b2, b1)]
        h0, h1, nose = (-0.15, 0.5, 0.06), (0.15, 0.5, 0.06), (0.0, 0.36, 0.26)
        back = (0.0, 0.56, -0.04)
        tris += [(h0, nose, h1), (h0, back, nose), (h1, nose, back), (h0, h1, back)]
        tris += [(h0, (-0.04, 0.53, 0.04), (-0.13, 0.72, 0.0)), (h1, (0.13, 0.72, 0.0), (0.04, 0.53, 0.04))]
        tris += [((0.1, 0.02, -0.1), (0.16, 0.08, -0.14), (0.42, 0.22, -0.18)), ((0.16, 0.08, -0.14), (0.38, 0.32, -0.16), (0.42, 0.22, -0.18))]
    elif kind == "star":
        for i in range(5):
            a0 = math.pi / 2 + 2 * math.pi * i / 5
            a1 = a0 + math.pi / 5
            a2 = a0 - math.pi / 5
            tip = (0.45 * math.cos(a0), 0.45 + 0.45 * math.sin(a0), 0)
            in1 = (0.18 * math.cos(a1), 0.45 + 0.18 * math.sin(a1), 0)
            in2 = (0.18 * math.cos(a2), 0.45 + 0.18 * math.sin(a2), 0)
            for z in (0.1, -0.1):
                c = (0, 0.45, z)
                tris += [(tip, in1, c), (in2, tip, c)]
    elif kind == "heart":
        pts = []
        for i in range(16):
            a = 2 * math.pi * i / 16
            x = 16 * math.sin(a) ** 3
            y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            pts.append((x * 0.025, 0.42 + y * 0.025, 0))
        for z in (0.08, -0.08):
            c = (0, 0.4, z)
            for i in range(16):
                tris.append((pts[i], pts[(i + 1) % 16], c))
    elif kind == "butterfly":
        for sx in (-1, 1):
            tris += [((0, 0.36, 0), (0, 0.66, 0), (sx * 0.4, 0.78, 0.16)), ((0, 0.36, 0), (sx * 0.4, 0.78, 0.16), (sx * 0.36, 0.42, 0.14))]
            tris += [((0, 0.14, 0), (0, 0.36, 0), (sx * 0.3, 0.3, 0.12)), ((0, 0.14, 0), (sx * 0.3, 0.3, 0.12), (sx * 0.22, 0.06, 0.1))]
        tris += [((-0.03, 0.12, 0.02), (0.03, 0.12, 0.02), (0, 0.7, 0.03)), ((0, 0.66, 0.02), (-0.08, 0.82, 0.04), (-0.07, 0.83, 0.04)), ((0, 0.66, 0.02), (0.07, 0.83, 0.04), (0.08, 0.82, 0.04))]
    else:
        n, l, r, t, k = (0.0, 0.3, 0.5), (-0.38, 0.32, -0.25), (0.38, 0.32, -0.25), (0.0, 0.34, -0.3), (0.0, 0.18, -0.25)
        tris += [(n, l, t), (n, t, r), (n, k, l), (n, r, k)]
    return [p_flat(tris, col)]


ORI_KINDS = {"crane": "Paper Crane", "boat": "Paper Boat", "fox": "Paper Fox", "star": "Paper Star", "heart": "Paper Heart", "butterfly": "Paper Butterfly", "plane": "Paper Plane"}


def flatten(parts):
    vs, fs = [], []
    for p in parts:
        o = len(vs)
        vs += p.verts
        fs += [(tuple(i + o for i in f), p.color) for f in p.faces]
    return vs, fs


VIEWER = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>%TITLE%</title>
<style>html,body{margin:0;height:100%;background:#fbf7f1;font-family:Segoe UI,Arial,sans-serif;color:#2b2522;overflow:hidden}
#t{position:absolute;top:18px;left:0;right:0;text-align:center;font-size:26px;font-weight:600}
#s{position:absolute;bottom:16px;left:0;right:0;text-align:center;color:#6b6259;font-size:14px}
canvas{display:block;width:100%;height:100%;cursor:grab}</style></head>
<body><div id="t">%TITLE%</div><canvas id="c"></canvas><div id="s">%SUB% &middot; drag to spin, scroll to zoom</div>
<script>
var M=%DATA%;var c=document.getElementById('c'),g=c.getContext('2d');var yaw=0.6,pitch=0.35,zoom=1,drag=null,auto=true;
function rs(){c.width=innerWidth*devicePixelRatio;c.height=innerHeight*devicePixelRatio;}addEventListener('resize',rs);rs();
c.onmousedown=function(e){drag=[e.clientX,e.clientY];auto=false;c.style.cursor='grabbing'};
onmouseup=function(){drag=null;c.style.cursor='grab'};
onmousemove=function(e){if(!drag)return;yaw+=(e.clientX-drag[0])*0.01;pitch=Math.max(-1.4,Math.min(1.4,pitch+(e.clientY-drag[1])*0.01));drag=[e.clientX,e.clientY]};
c.onwheel=function(e){zoom=Math.max(0.4,Math.min(3,zoom*(e.deltaY<0?1.1:0.9)));e.preventDefault()};
var L=[-0.42,0.72,0.55],ll=Math.hypot(L[0],L[1],L[2]);L=L.map(function(v){return v/ll});
function frame(){if(auto)yaw+=0.008;var W=c.width,H=c.height,S=Math.min(W,H)*0.62*zoom;g.clearRect(0,0,W,H);
var cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
var P=M.v.map(function(v){var x=v[0]*cy+v[2]*sy,z=-v[0]*sy+v[2]*cy,y=v[1]-0.4;var y2=y*cp-z*sp,z2=y*sp+z*cp;return[x,y2,z2]});
var F=[];M.f.forEach(function(f){var a=P[f[0]],b=P[f[1]],d=P[f[2]];var u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],w=[d[0]-a[0],d[1]-a[1],d[2]-a[2]];
var n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];if(n[2]<=0)return;var l=Math.hypot(n[0],n[1],n[2])||1;
var i=(n[0]*L[0]+n[1]*L[1]+n[2]*L[2])/l;var k=0.62+0.42*Math.max(0,Math.min(1,i));var z=0;for(var j=0;j<f.length-1;j++)z+=P[f[j]][2];
F.push([z/(f.length-1),f,k])});F.sort(function(p,q){return p[0]-q[0]});
F.forEach(function(q){var f=q[1],col=M.c[f[f.length-1]];g.beginPath();for(var j=0;j<f.length-1;j++){var p=P[f[j]];var X=W/2+p[0]*S,Y=H*0.56-p[1]*S;if(j)g.lineTo(X,Y);else g.moveTo(X,Y)}g.closePath();
var s='rgb('+Math.min(255,col[0]*q[2]|0)+','+Math.min(255,col[1]*q[2]|0)+','+Math.min(255,col[2]*q[2]|0)+')';g.fillStyle=s;g.strokeStyle=s;g.lineWidth=1;g.fill();g.stroke()});
requestAnimationFrame(frame)}frame();
</script></body></html>
"""


def model_data(parts):
    vs, fs = flatten(parts)
    cols = []
    out = []
    for f, c in fs:
        c = ci(c)
        if c not in cols:
            cols.append(c)
        out.append(list(f) + [cols.index(c)])
    return {"v": [[round(x, 4) for x in v] for v in vs], "f": out, "c": [list(c) for c in cols]}


def save_model(kind, title, parts, who):
    folder = sub_dir(kind)
    path = unique_path(folder, title, ".obj")
    base = os.path.splitext(path)[0]
    name = os.path.basename(base)
    data = model_data(parts)
    with open(base + ".mtl", "w", encoding="utf-8") as f:
        for i, c in enumerate(data["c"]):
            f.write("newmtl c%d\nKd %.4f %.4f %.4f\n\n" % (i, c[0] / 255, c[1] / 255, c[2] / 255))
    with open(path, "w", encoding="utf-8") as f:
        f.write("# %s by %s\nmtllib %s.mtl\n" % (title, who, name))
        for v in data["v"]:
            f.write("v %.4f %.4f %.4f\n" % tuple(v))
        cur = None
        for fc in data["f"]:
            if fc[-1] != cur:
                cur = fc[-1]
                f.write("usemtl c%d\n" % cur)
            f.write("f " + " ".join(str(i + 1) for i in fc[:-1]) + "\n")
    sub = "Made by %s on %s" % (who, datetime.date.today().strftime("%B %d, %Y").replace(" 0", " "))
    html = VIEWER.replace("%TITLE%", title).replace("%SUB%", sub).replace("%DATA%", json.dumps(data, separators=(",", ":")))
    with open(base + ".html", "w", encoding="utf-8") as f:
        f.write(html)
    return path


def load_obj(path):
    cols = {}
    try:
        mtl = os.path.splitext(path)[0] + ".mtl"
        cur = None
        with open(mtl, "r", encoding="utf-8") as f:
            for ln in f:
                p = ln.split()
                if p and p[0] == "newmtl":
                    cur = p[1]
                elif p and p[0] == "Kd" and cur:
                    cols[cur] = tuple(int(float(v) * 255) for v in p[1:4])
    except Exception:
        pass
    vs, fs = [], []
    col = (200, 200, 200)
    with open(path, "r", encoding="utf-8") as f:
        for ln in f:
            p = ln.split()
            if not p:
                continue
            if p[0] == "v":
                vs.append(tuple(float(v) for v in p[1:4]))
            elif p[0] == "usemtl":
                col = cols.get(p[1], col)
            elif p[0] == "f":
                fs.append((tuple(int(v.split("/")[0]) - 1 for v in p[1:]), col))
    return vs, fs


def items():
    out = []
    root = home()
    for kind, sub in KINDS:
        d = os.path.join(root, sub)
        ext = ".png" if kind == "paint" else ".obj"
        try:
            names = [n for n in os.listdir(d) if n.lower().endswith(ext)]
        except Exception:
            names = []
        for n in names:
            p = os.path.join(d, n)
            try:
                t = os.path.getmtime(p)
            except Exception:
                t = 0
            out.append({"kind": kind, "title": os.path.splitext(n)[0], "path": p, "time": t})
    out.sort(key=lambda i: -i["time"])
    return out


def describe(label, store, defaults, outfit0, slot_names):
    lines = ["# %s" % label, "", "Everything about %s that's different from a fresh install. If you reinstall him, he reads this file and comes back the same." % label, ""]
    lines.append("Last saved: %s" % datetime.datetime.now().strftime("%B %d, %Y at %I:%M %p").replace(" 0", " "))
    lines += ["", "## Changes from default", ""]
    ch = []
    outfit = store.get("outfit") or {}
    for slot, val in outfit.items():
        if outfit0.get(slot) != val:
            nm, opts = slot_names.get(slot, (slot.title(), {}))
            ch.append("- %s: %s" % (nm, opts.get(val, str(val).replace("_", " ").title())))
    for k, v in store.items():
        if k in SKIP_KEYS or k == "outfit" or k.startswith("outfit_"):
            continue
        if k in defaults and defaults[k] == v:
            continue
        nice = {"size": "Size", "steal": "Mouse stealing", "autostart": "Start with Windows", "listen": "Stay quiet during calls", "avatar": "Avatar"}.get(k, k.replace("_", " ").title())
        if isinstance(v, bool):
            v = "On" if v else "Off"
        elif isinstance(v, str):
            v = v.replace("_", " ").capitalize()
        ch.append("- %s: %s" % (nice, v))
    lines += ch or ["- Nothing yet. Still factory fresh."]
    lines += ["", "## Collection", ""]
    its = items()
    if its:
        for kind, sub in KINDS:
            mine = [i for i in its if i["kind"] == kind]
            if mine:
                lines.append("### %s (%d)" % (sub, len(mine)))
                for i in mine:
                    d = datetime.datetime.fromtimestamp(i["time"]).strftime("%b %d, %Y").replace(" 0", " ")
                    p = i["path"] if kind == "paint" else os.path.splitext(i["path"])[0] + ".html"
                    rel = os.path.relpath(p, home()).replace("\\", "/")
                    lines.append("- %s, %s ([file](%s))" % (i["title"], d, rel.replace(" ", "%20")))
                lines.append("")
    else:
        lines += ["- Nothing made yet. Give him some time.", ""]
    keep = {k: v for k, v in store.items() if k not in SKIP_KEYS}
    lines += ["## Backup data", "", "%s reads this block to restore himself. Leave it as is." % label, "", "```json", json.dumps(keep, indent=2, sort_keys=True), "```", ""]
    return "\n".join(lines)


def md_path(label):
    return os.path.join(home(), label + ".md")


def backup(label, store, defaults, outfit0, slot_names):
    try:
        with open(md_path(label), "w", encoding="utf-8") as f:
            f.write(describe(label, store, defaults, outfit0, slot_names))
    except Exception:
        pass


def restore(label):
    try:
        with open(md_path(label), "r", encoding="utf-8") as f:
            text = f.read()
        i = text.rindex("```json")
        j = text.index("```", i + 7)
        d = json.loads(text[i + 7:j])
        return {k: v for k, v in d.items() if k not in SKIP_KEYS} if isinstance(d, dict) else {}
    except Exception:
        return {}


def open_path(p):
    try:
        if WIN:
            os.startfile(p)
        elif sys.platform == "darwin":
            import subprocess
            subprocess.Popen(["open", p])
        else:
            import subprocess
            subprocess.Popen(["xdg-open", p])
    except Exception:
        pass


def draw_model(cv, vs, fs, cx, cy, size, yaw, pitch=0.35, outline=True):
    cyw, syw, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    L = (-0.42, 0.72, 0.55)
    ln = math.sqrt(sum(v * v for v in L))
    L = tuple(v / ln for v in L)
    P = []
    for x, y, z in vs:
        x2 = x * cyw + z * syw
        z2 = -x * syw + z * cyw
        y -= 0.4
        P.append((x2, y * cp - z2 * sp, y * sp + z2 * cp))
    F = []
    for f, col in fs:
        a, b, c = P[f[0]], P[f[1]], P[f[2]]
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        w = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        if n[2] <= 0:
            continue
        l = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1
        i = (n[0] * L[0] + n[1] * L[1] + n[2] * L[2]) / l
        k = 0.62 + 0.42 * max(0.0, min(1.0, i))
        F.append((sum(P[j][2] for j in f) / len(f), f, hexc(tuple(v * k for v in col))))
    F.sort(key=lambda q: q[0])
    if outline:
        for _, f, c in F:
            cv.create_polygon([v for j in f for v in (cx + P[j][0] * size, cy - P[j][1] * size)], fill="#2b2522", outline="#2b2522", width=4, joinstyle="round", tags="m")
    for _, f, c in F:
        cv.create_polygon([v for j in f for v in (cx + P[j][0] * size, cy - P[j][1] * size)], fill=c, outline=c, tags="m")


class Collection:
    BG, CARD, INK, SUB, ACC = "#fbf7f1", "#f1e8da", "#2b2522", "#6b6259", "#d97757"

    def __init__(self, root, label, x=None, y=None):
        import tkinter as tk
        self.tk = tk
        self.label = label
        self.imgs = []
        self.cache = {}
        self.spin = None
        self.view = None
        self.tab = "paint"
        self.subs = []
        w = tk.Toplevel(root)
        self.w = w
        if not WIN:
            try:
                w.wm_attributes("-type", "dialog")
            except Exception:
                pass
        w.title("%s's Collection" % label)
        w.configure(bg=self.BG)
        w.attributes("-topmost", True)
        w.geometry("860x700" + ("+%d+%d" % (x, y) if x is not None else ""))
        w.minsize(560, 420)
        w.bind("<Escape>", lambda e: self.back() if self.view else self.close())
        w.protocol("WM_DELETE_WINDOW", self.close)
        head = tk.Frame(w, bg=self.ACC)
        head.pack(fill="x")
        tk.Label(head, text="%s's Collection" % label, font=("Segoe UI", 15, "bold"), bg=self.ACC, fg="white", padx=18, pady=10).pack(side="left")
        tk.Button(head, text="Open folder", command=lambda: open_path(home()), font=("Segoe UI", 9, "bold"), bg="white", fg=self.ACC, relief="flat", padx=10, cursor="hand2").pack(side="right", padx=14)
        bar = tk.Frame(w, bg=self.BG, pady=8, padx=14)
        bar.pack(fill="x")
        self.tabs = {}
        for kind, name in KINDS:
            b = tk.Label(bar, text=name, font=("Segoe UI", 10, "bold"), padx=14, pady=5, cursor="hand2")
            b.pack(side="left", padx=(0, 6))
            b.bind("<Button-1>", lambda e, k=kind: self.show(k))
            self.tabs[kind] = b
        self.count = tk.Label(bar, text="", font=("Segoe UI", 9), bg=self.BG, fg=self.SUB)
        self.count.pack(side="right")
        body = tk.Frame(w, bg=self.BG)
        body.pack(fill="both", expand=True)
        self.cv = tk.Canvas(body, bg=self.BG, highlightthickness=0)
        sb = tk.Scrollbar(body, orient="vertical", command=self.cv.yview)
        self.cv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.cv.pack(side="left", fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.layout())
        w.bind("<MouseWheel>", lambda e: self.cv.yview_scroll(-1 if e.delta > 0 else 1, "units") if not self.view else None)
        self.show("paint")
        w.focus_force()

    def clear(self):
        self.cv.delete("all")
        for s in self.subs:
            try:
                s.destroy()
            except Exception:
                pass
        self.subs = []

    def alive(self):
        try:
            return bool(self.w.winfo_exists())
        except Exception:
            return False

    def close(self):
        self.stop()
        try:
            self.w.destroy()
        except Exception:
            pass

    def stop(self):
        if self.spin:
            try:
                self.w.after_cancel(self.spin)
            except Exception:
                pass
            self.spin = None

    def show(self, kind):
        self.tab = kind
        self.view = None
        self.stop()
        for k, b in self.tabs.items():
            b.configure(bg=self.ACC if k == kind else self.CARD, fg="white" if k == kind else self.INK)
        self.layout()

    def thumb(self, it, w, h):
        key = (it["path"], w, h)
        if key in self.cache:
            return self.cache[key]
        img = None
        try:
            full = self.tk.PhotoImage(file=it["path"])
            k = max(1, int(math.ceil(max(full.width() / w, full.height() / h))))
            img = full.subsample(k, k) if k > 1 else full
        except Exception:
            img = None
        self.cache[key] = img
        return img

    def model(self, it):
        key = ("m", it["path"])
        if key not in self.cache:
            try:
                self.cache[key] = load_obj(it["path"])
            except Exception:
                self.cache[key] = None
        return self.cache[key]

    def layout(self):
        if self.view:
            return
        cv = self.cv
        self.clear()
        its = [i for i in items() if i["kind"] == self.tab]
        name = dict(KINDS)[self.tab].lower()
        self.count.configure(text="%d %s" % (len(its), name if len(its) != 1 else name.rstrip("s")))
        more = len(its) - MAX_SHOW
        its = its[:MAX_SHOW]
        W = max(400, cv.winfo_width())
        cw, ch, pad = 220, 210, 16
        cols = max(1, (W - pad) // (cw + pad))
        x0 = (W - cols * (cw + pad) + pad) // 2
        if not its:
            msg = {"paint": "No paintings yet. Right-click him, Play, Paint a picture.", "clay": "No clay yet. Right-click him, Play, Clay sculpture.", "origami": "No origami yet. Right-click him, Play, Origami."}[self.tab]
            cv.create_text(W // 2, 120, text=msg, font=("Segoe UI", 11), fill=self.SUB, width=W - 60)
            cv.configure(scrollregion=(0, 0, W, 300))
            return
        for n, it in enumerate(its):
            r, c = divmod(n, cols)
            x, y = x0 + c * (cw + pad), pad + r * (ch + pad)
            tag = "card%d" % n
            cv.create_rectangle(x, y, x + cw, y + ch, fill=self.CARD, outline="", tags=(tag,))
            if it["kind"] == "paint":
                img = self.thumb(it, cw - 20, ch - 50)
                if img:
                    cv.create_rectangle(x + cw // 2 - img.width() // 2 - 5, y + 10, x + cw // 2 + img.width() // 2 + 5, y + 20 + img.height(), fill="#8a5a3c", outline="", tags=(tag,))
                    cv.create_image(x + cw // 2, y + 15, image=img, anchor="n", tags=(tag,))
            else:
                m = self.model(it)
                if m:
                    cv.create_rectangle(x + 8, y + 8, x + cw - 8, y + ch - 42, fill="#fffdf8", outline="", tags=(tag,))
                    sub = self.tk.Canvas(cv, width=cw - 16, height=ch - 50, bg="#fffdf8", highlightthickness=0, cursor="hand2")
                    self.subs.append(sub)
                    draw_model(sub, m[0], m[1], (cw - 16) / 2, (ch - 50) * 0.62, 118, 0.6)
                    cv.create_window(x + 8, y + 8, window=sub, anchor="nw", tags=(tag,))
                    sub.bind("<Button-1>", lambda e, i=it: self.open(i))
            cv.create_text(x + 12, y + ch - 28, text=it["title"], anchor="w", font=("Segoe UI", 10, "bold"), fill=self.INK, width=cw - 20, tags=(tag,))
            d = datetime.datetime.fromtimestamp(it["time"]).strftime("%b %d, %Y").replace(" 0", " ")
            cv.create_text(x + 12, y + ch - 12, text=d, anchor="w", font=("Segoe UI", 8), fill=self.SUB, tags=(tag,))
            cv.tag_bind(tag, "<Button-1>", lambda e, i=it: self.open(i))
        rows = (len(its) + cols - 1) // cols
        bottom = pad + rows * (ch + pad)
        if more > 0:
            t = cv.create_text(W // 2, bottom + 14, text="Showing the newest %d. Open the folder to see all %d." % (MAX_SHOW, MAX_SHOW + more), font=("Segoe UI", 9, "bold"), fill=self.ACC)
            cv.tag_bind(t, "<Button-1>", lambda e: open_path(sub_dir(self.tab)))
            bottom += 40
        cv.configure(scrollregion=(0, 0, W, bottom))

    def open(self, it):
        self.view = it
        self.stop()
        cv = self.cv
        self.clear()
        cv.yview_moveto(0)
        W, H = max(400, cv.winfo_width()), max(300, cv.winfo_height())
        cv.configure(scrollregion=(0, 0, W, H))
        btn = cv.create_text(20, 18, text="< Back", anchor="w", font=("Segoe UI", 10, "bold"), fill=self.ACC)
        cv.tag_bind(btn, "<Button-1>", lambda e: self.back())
        opn = cv.create_text(W - 20, 18, text="Open file", anchor="e", font=("Segoe UI", 10, "bold"), fill=self.ACC)
        target = it["path"] if it["kind"] == "paint" else os.path.splitext(it["path"])[0] + ".html"
        cv.tag_bind(opn, "<Button-1>", lambda e: open_path(target))
        cv.create_text(W // 2, 18, text=it["title"], font=("Segoe UI", 13, "bold"), fill=self.INK)
        if it["kind"] == "paint":
            img = self.thumb(it, W - 60, H - 70)
            if img:
                cy = 40 + (H - 50 - img.height()) // 2
                cv.create_rectangle(W // 2 - img.width() // 2 - 10, cy - 10, W // 2 + img.width() // 2 + 10, cy + img.height() + 10, fill="#8a5a3c", outline="#5e3c28", width=3)
                cv.create_image(W // 2, cy, image=img, anchor="n")
            return
        m = self.model(it)
        if not m:
            return
        st = {"yaw": 0.6, "pitch": 0.35, "drag": None, "auto": True}

        def frame():
            if not self.alive() or self.view is not it:
                return
            if st["auto"]:
                st["yaw"] += 0.03
            cv.delete("m")
            draw_model(cv, m[0], m[1], W / 2, H * 0.6, min(W, H) * 0.62, st["yaw"], st["pitch"])
            cv.create_text(W // 2, H - 14, text="Drag to spin", font=("Segoe UI", 9), fill=self.SUB, tags="m")
            self.spin = self.w.after(33, frame)

        def down(e):
            st["drag"] = (e.x, e.y)
            st["auto"] = False

        def move(e):
            if st["drag"]:
                st["yaw"] += (e.x - st["drag"][0]) * 0.012
                st["pitch"] = max(-1.3, min(1.3, st["pitch"] + (e.y - st["drag"][1]) * 0.012))
                st["drag"] = (e.x, e.y)

        cv.bind("<ButtonPress-1>", down)
        cv.bind("<B1-Motion>", move)
        cv.bind("<ButtonRelease-1>", lambda e: st.__setitem__("drag", None))
        frame()

    def back(self):
        self.stop()
        self.cv.unbind("<ButtonPress-1>")
        self.cv.unbind("<B1-Motion>")
        self.cv.unbind("<ButtonRelease-1>")
        self.view = None
        self.layout()
