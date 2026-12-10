import math
import random
import time

ROAD = "#4b4e57"
ROAD_EDGE = "#f4f1ea"
GRASS = "#5ea84b"
GRASS2 = "#529a41"
GRASS3 = "#6cb757"
SKID = "#2f3137"
OUT = "#26211f"
ACC = "#d97757"
LAPS = 3
SUB = 1.0 / 240.0


def clamp(v, a, b):
    return a if v < a else b if v > b else v


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


try:
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    HQ = True
except Exception:
    HQ = False

TZ = 0.62
ANG = 96
CACHE = {}
LIGHT = (-0.42, -0.5, 0.76)
VIEW = (0.0, 0.53, 0.85)


def to_photo(im, master):
    import base64
    import io
    import tkinter as tk
    buf = io.BytesIO()
    im.save(buf, "PNG", compress_level=1)
    ph = tk.PhotoImage(master=master, data=base64.b64encode(buf.getvalue()).decode("ascii"))
    ph._pil = im
    return ph


def norm(v):
    d = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) or 1.0
    return (v[0] / d, v[1] / d, v[2] / d)


LIGHT = norm(LIGHT)
VIEW = norm(VIEW)
HALF = norm((LIGHT[0] + VIEW[0], LIGHT[1] + VIEW[1], LIGHT[2] + VIEW[2]))


def rgb(col):
    return (int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16))


def lit(col, n, mat):
    r, g, b = rgb(col)
    if mat == "glow":
        return (r, g, b, 255)
    d = max(0.0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2])
    amb = 0.52 if mat != "glass" else 0.6
    f = amb + 0.62 * d
    sp = 0.0
    if mat in ("paint", "glass", "chrome"):
        h = max(0.0, n[0] * HALF[0] + n[1] * HALF[1] + n[2] * HALF[2])
        sp = h ** (26 if mat == "paint" else 40) * (0.32 if mat == "paint" else 0.6)
    if mat == "rubber":
        f = 0.55 + 0.3 * d
    out = []
    for c in (r, g, b):
        v = c * f + 255 * sp
        out.append(max(0, min(255, int(v))))
    return (out[0], out[1], out[2], 255)


def p_box(F, cx, cy, cz, hx, hy, hz, col, mat, skip=()):
    v = [(cx + sx * hx, cy + sy * hy, cz + sz * hz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    quads = {"x-": (0, 1, 3, 2), "x+": (4, 6, 7, 5), "y-": (0, 2, 6, 4), "y+": (1, 5, 7, 3), "z-": (0, 4, 5, 1), "z+": (2, 3, 7, 6)}
    for key, q in quads.items():
        if key in skip:
            continue
        F.append(([v[i] for i in q], col, mat, (cx, cy, cz), 0.0))


def car_faces(color, who, steer):
    F = []
    st = [(-1.0, 0.42, 0.27, 0.11), (-0.95, 0.47, 0.31, 0.08), (-0.78, 0.5, 0.33, 0.06), (-0.5, 0.5, 0.33, 0.06), (-0.15, 0.46, 0.31, 0.06), (0.2, 0.47, 0.3, 0.06), (0.5, 0.5, 0.28, 0.06), (0.75, 0.47, 0.23, 0.07), (0.92, 0.4, 0.18, 0.08), (1.0, 0.3, 0.14, 0.1)]
    prof = [(0.0, 0.0), (0.6, -0.004), (0.86, -0.025), (0.98, -0.07), (1.0, -0.14), (1.0, None), (0.9, "b")]
    rings = []
    for x, hw, tp, bt in st:
        half = []
        for f, dz in prof:
            if dz is None:
                z = bt + 0.04
            elif dz == "b":
                z = bt
            else:
                z = tp + dz
            half.append((x, hw * f, z))
        ring = half[1:][::-1]
        ring = [(p[0], -p[1], p[2]) for p in half[1:]][::-1] + [half[0]] + half[1:]
        rings.append(ring)
    C = (0.0, 0.0, 0.17)
    m = len(rings[0])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for j in range(m):
            q = [a[j], b[j], b[(j + 1) % m], a[(j + 1) % m]]
            F.append((q, color, "paint", C, 0.0))
    F.append((rings[0][::-1], color, "paint", C, 0.0))
    F.append((rings[-1], color, "paint", C, 0.0))
    dark = "#24201f"
    stripe = "#ffffff" if who != "buddy" else "#fff3e6"
    F.append(([(0.98, -0.07, 0.165), (0.98, 0.07, 0.165), (0.3, 0.075, 0.296), (0.3, -0.075, 0.296)], stripe, "paint", None, 0.03))
    F.append(([(-0.62, -0.075, 0.326), (-0.62, 0.075, 0.326), (-0.98, 0.07, 0.288), (-0.98, -0.07, 0.288)], stripe, "paint", None, 0.03))
    F.append(([(0.1, -0.3, 0.312), (0.1, 0.3, 0.312), (-0.48, 0.32, 0.333), (-0.48, -0.32, 0.333)], "#3b3437", "flat", None, 0.02))
    F.append(([(-0.3, -0.2, 0.336), (-0.3, 0.2, 0.336), (-0.46, 0.2, 0.336), (-0.46, -0.2, 0.336)], "#7a2f26" if who == "buddy" else "#24345c", "flat", None, 0.025))
    F.append(([(0.24, -0.34, 0.305), (0.24, 0.34, 0.305), (0.15, 0.3, 0.45), (0.15, -0.3, 0.45)], "#bfe6fa", "glass", (0.0, 0.0, 0.2), 0.05))
    for sy in (-1, 1):
        F.append(([(0.9, sy * 0.18, 0.19), (0.9, sy * 0.36, 0.185), (0.8, sy * 0.4, 0.215), (0.78, sy * 0.2, 0.225)], "#fff6cf", "glow", None, 0.03))
        F.append(([(-1.003, sy * 0.2, 0.25), (-1.003, sy * 0.38, 0.25), (-1.003, sy * 0.38, 0.2), (-1.003, sy * 0.2, 0.2)], "#b3261e", "glow", None, 0.03))
    p_box(F, -0.93, 0.0, 0.47, 0.09, 0.5, 0.022, color, "paint")
    for sy in (-1, 1):
        p_box(F, -0.93, sy * 0.5, 0.42, 0.1, 0.015, 0.07, dark, "flat")
        p_box(F, -0.88, sy * 0.25, 0.39, 0.025, 0.02, 0.07, dark, "flat")
    p_box(F, -0.6, 0.0, 0.42, 0.03, 0.22, 0.1, dark, "chrome", skip=("z-",))
    for wx in (0.6, -0.6):
        for sy in (-1, 1):
            cy = sy * 0.47
            a = steer if wx > 0 else 0.0
            wf = []
            p_box(wf, 0.0, 0.0, 0.11, 0.17, 0.085, 0.11, "#1d1d20", "rubber")
            wf.append(([(0.1, sy * 0.0851, 0.05), (0.1, sy * 0.0851, 0.17), (-0.1, sy * 0.0851, 0.17), (-0.1, sy * 0.0851, 0.05)], "#c9ccd3", "chrome", None, 0.02))
            ca, sa = math.cos(a), math.sin(a)
            for pts, col, mat, cen, bias in wf:
                rp = [(wx + px * ca - py * sa, cy + px * sa + py * ca, pz) for px, py, pz in pts]
                rc = None if cen is None else (wx, cy, 0.11)
                if cen is None:
                    nn = (-sa * sy, ca * sy, 0.0)
                    F.append((rp, col, mat, ("n", nn), bias))
                else:
                    F.append((rp, col, mat, rc, bias))
    return F


def head_spec(who):
    if who == "buddy":
        return ((-0.2, 0.0, 0.52), 0.2, "#f0e8dc", "#d97757")
    return ((-0.2, 0.0, 0.52), 0.19, "#f2c94c", "#26211f")


def project(p, h, S, cx, cy):
    c, s = math.cos(h), math.sin(h)
    x = p[0] * c - p[1] * s
    y = p[0] * s + p[1] * c
    return (cx + x * S, cy + (y - p[2] * TZ) * S), (x, y, p[2])


def rot(v, h):
    c, s = math.cos(h), math.sin(h)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2])


def render_car(faces, who, h, S, ss=4):
    S2 = S * ss
    D = int(S * 2.9) + 10
    D2 = D * ss
    cx = cy = D2 / 2
    cy += 0.12 * S2
    img = Image.new("RGBA", (D2, D2), (0, 0, 0, 0))
    sh = Image.new("L", (D2, D2), 0)
    sd = ImageDraw.Draw(sh)
    fp = [(1.0, -0.42), (1.0, 0.42), (-1.02, 0.5), (-1.02, -0.5)]
    off = (0.16 * S2, 0.2 * S2)
    pts = []
    for a, b in fp:
        q, _ = project((a, b, 0.0), h, S2, cx, cy)
        pts.append((q[0] + off[0], q[1] + off[1]))
    sd.polygon(pts, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(0.12 * S2))
    shadow = Image.new("RGBA", (D2, D2), (14, 30, 10, 0))
    shadow.putalpha(sh)
    body = Image.new("RGBA", (D2, D2), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    items = []
    for pts3, col, mat, cen, bias in faces:
        w3 = [rot(p, h) for p in pts3]
        if isinstance(cen, tuple) and len(cen) == 2 and cen[0] == "n":
            n = rot(cen[1], h)
        else:
            a, b, c = w3[0], w3[1], w3[2]
            u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
            v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
            n = norm((u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]))
            if cen is None:
                if n[2] < 0 and abs(n[2]) > 0.5:
                    n = (-n[0], -n[1], -n[2])
                elif abs(n[2]) <= 0.5:
                    m = sum(p[0] for p in w3) / len(w3), sum(p[1] for p in w3) / len(w3)
                    if n[0] * m[0] + n[1] * m[1] < 0:
                        n = (-n[0], -n[1], -n[2])
            else:
                rc = rot(cen, h)
                m = [sum(p[i] for p in w3) / len(w3) for i in range(3)]
                if (m[0] - rc[0]) * n[0] + (m[1] - rc[1]) * n[1] + (m[2] - rc[2]) * n[2] < 0:
                    n = (-n[0], -n[1], -n[2])
        if n[0] * VIEW[0] + n[1] * VIEW[1] + n[2] * VIEW[2] <= 0.0:
            continue
        depth = sum(p[1] * TZ + p[2] for p in w3) / len(w3) + bias
        scr = [(cx + p[0] * S2, cy + (p[1] - p[2] * TZ) * S2) for p in w3]
        items.append((depth, "poly", scr, lit(col, n, mat)))
    hc, hr, hcol, acc = head_spec(who)
    w = rot(hc, h)
    items.append((w[1] * TZ + w[2] - 0.05, "head", (cx + w[0] * S2, cy + (w[1] - w[2] * TZ) * S2, hr * S2), (hcol, acc)))
    items.sort(key=lambda t: t[0])
    for depth, kind, data, col in items:
        if kind == "poly":
            bd.polygon(data, fill=col)
        else:
            x, y, r = data
            base = rgb(col[0])
            for i in range(7):
                f = i / 6
                rr = r * (1 - 0.55 * f)
                ox, oy = LIGHT[0] * r * 0.45 * f, LIGHT[1] * r * 0.45 * f
                k = 0.62 + 0.5 * f
                cc = tuple(min(255, int(c * k + 40 * f * f)) for c in base) + (255,)
                bd.ellipse((x + ox - rr, y + oy - rr, x + ox + rr, y + oy + rr), fill=cc)
            if who == "buddy":
                sp = []
                for i in range(10):
                    a = -math.pi / 2 + i * math.pi / 5
                    rr = r * (0.55 if i % 2 == 0 else 0.24)
                    sp.append((x + rr * math.cos(a), y - r * 0.12 + rr * math.sin(a) * 0.85))
                bd.polygon(sp, fill=rgb(col[1]) + (255,))
            else:
                fx, fy, _ = rot((1.0, 0.0, 0.0), h)
                vis = []
                for a in (-0.9, -0.45, 0.0, 0.45, 0.9):
                    dx = math.cos(a) * fx - math.sin(a) * fy
                    dy = math.cos(a) * fy + math.sin(a) * fx
                    vis.append((x + dx * r * 0.92, y + dy * r * 0.92 - r * 0.05))
                for a in (0.9, 0.45, 0.0, -0.45, -0.9):
                    dx = math.cos(a) * fx - math.sin(a) * fy
                    dy = math.cos(a) * fy + math.sin(a) * fx
                    vis.append((x + dx * r * 0.45, y + dy * r * 0.45 - r * 0.05))
                bd.polygon(vis, fill=(38, 33, 31, 255))
    alpha = body.getchannel("A")
    ring = alpha.filter(ImageFilter.MaxFilter(2 * (ss // 2) + 3 if ss > 2 else 3))
    outline = Image.new("RGBA", (D2, D2), rgb(OUT) + (0,))
    outline.putalpha(ring)
    img = Image.alpha_composite(img, shadow)
    img = Image.alpha_composite(img, outline)
    img = Image.alpha_composite(img, body)
    img = img.resize((D, D), Image.LANCZOS)
    return img, (D / 2, D / 2 + 0.12 * S)


def soft(r, col, a, hard=0.0):
    D = int(r * 2 + 4)
    m = Image.new("L", (D * 2, D * 2), 0)
    ImageDraw.Draw(m).ellipse((4, 4, D * 2 - 4, D * 2 - 4), fill=int(255 * a))
    m = m.filter(ImageFilter.GaussianBlur(max(0.5, D * 2 * (0.18 - 0.14 * hard))))
    im = Image.new("RGBA", (D * 2, D * 2), rgb(col) + (0,))
    im.putalpha(m)
    return im.resize((D, D), Image.LANCZOS)


def noise(w, h, sigma, blur):
    n = Image.effect_noise((w, h), sigma)
    if blur:
        n = n.filter(ImageFilter.GaussianBlur(blur))
    return n


def tex(w, h, c1, c2, sigma, blur, scale=1):
    n = noise(max(1, w // scale), max(1, h // scale), sigma, blur)
    if scale > 1:
        n = n.resize((w, h), Image.BILINEAR)
    a = Image.new("RGB", (w, h), c1)
    b = Image.new("RGB", (w, h), c2)
    return Image.composite(b, a, n)


def offset_line(tr, idxs, dist, ss):
    out = []
    for i in idxs:
        p, t = tr.pts[i], tr.tang[i]
        s = 1 if tr.curv[i] > 0 else -1
        nx, ny = -t[1] * -s, t[0] * -s
        out.append(((p[0] + nx * dist) * ss, (p[1] + ny * dist) * ss))
    return out


def corner_runs(tr, thr):
    N = tr.N
    on = [abs(c) > thr for c in tr.curv]
    if all(on):
        return [list(range(N))]
    start = on.index(False)
    runs, cur = [], []
    for j in range(N):
        i = (start + j) % N
        if on[i]:
            cur.append(i)
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return runs


def blend(img, col, mask):
    layer = Image.new("RGB", img.size, col)
    return Image.composite(layer, img, mask)


def thick(d, pts, width, fill, closed=True):
    r = width / 2.0
    n = len(pts)
    segs = n if closed else n - 1
    for i in range(segs):
        a, b = pts[i], pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        nx, ny = -dy / L * r, dx / L * r
        d.polygon([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], fill=fill)
    for i in range(0 if closed else 0, n):
        p = pts[i]
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=fill)


def n_ok(side, t):
    return (t[0] * side) < -0.5


def render_bg(tr, W, H, top, rng, k, starts):
    ss = 2
    w2, h2 = W * ss, H * ss
    hw = tr.width / 2
    pts = [(p[0] * ss, p[1] * ss) for p in tr.pts]
    loop = pts
    big = noise(max(1, w2 // 24), max(1, h2 // 24), 70, 1).resize((w2, h2), Image.BICUBIC)
    img = Image.composite(Image.new("RGB", (w2, h2), (106, 176, 78)), Image.new("RGB", (w2, h2), (78, 148, 60)), big)
    grain = noise(W, H, 40, 0).resize((w2, h2), Image.BILINEAR)
    img = Image.composite(Image.new("RGB", (w2, h2), (122, 186, 90)), img, grain.point(lambda v: max(0, v - 150) * 2))
    img = Image.composite(Image.new("RGB", (w2, h2), (64, 128, 50)), img, grain.point(lambda v: max(0, 110 - v) * 2))
    stripes = Image.new("L", (w2, h2), 0)
    sd = ImageDraw.Draw(stripes)
    sw = 46 * ss * k
    x = -h2
    i = 0
    while x < w2 + h2:
        if i % 2 == 0:
            sd.polygon([(x, 0), (x + sw, 0), (x + sw - h2 * 0.5, h2), (x - h2 * 0.5, h2)], fill=26)
        x += sw
        i += 1
    img = blend(img, (140, 200, 105), stripes)
    used = Image.new("L", (w2, h2), 0)
    ud = ImageDraw.Draw(used)
    sand_m = Image.new("L", (w2, h2), 0)
    sm = ImageDraw.Draw(sand_m)
    tires = []
    for run in corner_runs(tr, 1.0 / (tr.width * 2.2)):
        if len(run) < 8:
            continue
        ext = [(run[0] - j) % tr.N for j in range(6, 0, -1)] + run + [(run[-1] + j) % tr.N for j in range(1, 7)]
        line = offset_line(tr, ext, hw + tr.width * 0.4, ss)
        thick(sm, line, int(tr.width * 0.8 * ss), 255, False)
        thick(ud, line, int(tr.width * 0.8 * ss + 22 * ss), 255, False)
        for q in (line[0], line[-1]):
            r = tr.width * 0.4 * ss
            sm.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=255)
            ud.ellipse((q[0] - r - 8 * ss, q[1] - r - 8 * ss, q[0] + r + 8 * ss, q[1] + r + 8 * ss), fill=255)
        tl = offset_line(tr, ext, hw + tr.width * 0.86, ss)
        tires.extend(tl)
    wide = Image.new("L", (w2, h2), 0)
    thick(ImageDraw.Draw(wide), loop, int((tr.width + 8 * k) * ss), 255)
    sand_m = ImageChops.subtract(sand_m, wide)
    sand_m = sand_m.filter(ImageFilter.GaussianBlur(1.2 * ss))
    sand = tex(w2, h2, (226, 202, 150), (196, 170, 120), 80, 0, 2)
    img = Image.composite(sand, img, sand_m)
    ao = Image.new("L", (w2, h2), 0)
    thick(ImageDraw.Draw(ao), loop, int((tr.width + 16 * k) * ss), 120)
    ao = ao.filter(ImageFilter.GaussianBlur(5 * ss))
    img = blend(img, (36, 60, 30), ao)
    edge = Image.new("L", (w2, h2), 0)
    thick(ImageDraw.Draw(edge), loop, int((tr.width + 5 * k) * ss), 255)
    img = blend(img, (232, 230, 222), edge)
    inner = Image.new("L", (w2, h2), 0)
    thick(ImageDraw.Draw(inner), loop, int((tr.width - 3 * k) * ss), 255)
    asph = tex(w2, h2, (72, 75, 84), (92, 95, 104), 70, 0, 2)
    asph_big = noise(max(1, w2 // 30), max(1, h2 // 30), 50, 1).resize((w2, h2), Image.BICUBIC)
    asph = Image.composite(Image.new("RGB", (w2, h2), (60, 63, 71)), asph, asph_big.point(lambda v: max(0, v - 140)))
    img = Image.composite(asph, img, inner)
    rub = Image.new("L", (w2, h2), 0)
    thick(ImageDraw.Draw(rub), loop, int(tr.width * 0.42 * ss), 70)
    rub = rub.filter(ImageFilter.GaussianBlur(4 * ss))
    rub = ImageChops.multiply(rub, inner)
    img = blend(img, (44, 46, 52), rub)
    d = ImageDraw.Draw(img)
    for run in corner_runs(tr, 1.0 / (tr.width * 3.2)):
        if len(run) < 4:
            continue
        for side in (1, -1):
            for j in range(len(run) - 1):
                i0, i1 = run[j], run[j + 1]
                p0, p1 = tr.pts[i0], tr.pts[i1]
                t0, t1 = tr.tang[i0], tr.tang[i1]
                n0, n1 = (-t0[1] * side, t0[0] * side), (-t1[1] * side, t1[0] * side)
                a, b = hw - 2.5 * k, hw + 5 * k
                q = [(p0[0] + n0[0] * a, p0[1] + n0[1] * a), (p1[0] + n1[0] * a, p1[1] + n1[1] * a), (p1[0] + n1[0] * b, p1[1] + n1[1] * b), (p0[0] + n0[0] * b, p0[1] + n0[1] * b)]
                col = (214, 52, 44) if (j // 2) % 2 else (246, 244, 238)
                d.polygon([(x * ss, y * ss) for x, y in q], fill=col)
    p, t = tr.pts[0], tr.tang[0]
    nx, ny = -t[1], t[0]
    sq = tr.width / 8
    for row in range(2):
        for j in range(8):
            o = -hw + j * sq
            f = row * sq
            cx, cy = p[0] + nx * o + t[0] * f, p[1] + ny * o + t[1] * f
            q = [(cx, cy), (cx + nx * sq, cy + ny * sq), (cx + nx * sq + t[0] * sq, cy + ny * sq + t[1] * sq), (cx + t[0] * sq, cy + t[1] * sq)]
            d.polygon([(x * ss, y * ss) for x, y in q], fill=(250, 250, 250) if (row + j) % 2 else (26, 26, 30))
    for sx, sy, h in starts:
        ch, sh_ = math.cos(h), math.sin(h)
        L, Wd = 24 * k, 13 * k

        def G(a, b):
            return ((sx + a * ch - b * sh_) * ss, (sy + a * sh_ + b * ch) * ss)
        d.line([G(L * 0.5, -Wd), G(-L, -Wd), G(-L, Wd), G(L * 0.5, Wd)], fill=(240, 240, 235), width=int(2 * k * ss))
    for q in tires:
        x, y = q[0] / ss, q[1] / ss
        if not (4 < x < W - 4 and top + 4 < y < H - 4) or tr.nearest(x, y)[1] < hw + tr.width * 0.7:
            continue
        r = 3.4 * k * ss
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=(30, 30, 34))
        d.ellipse((q[0] - r * 0.45, q[1] - r * 0.45, q[0] + r * 0.45, q[1] + r * 0.45), fill=(70, 70, 76))
    thick(ud, loop, int((tr.width + 40 * k) * ss), 255)
    ud.rectangle((0, 0, w2, (top + 6) * ss), fill=255)
    stand = None
    for cand in range(0, tr.N, max(1, tr.N // 40)):
        if abs(tr.curv[cand]) > 0.002:
            continue
        ok = True
        for j in range(-14, 15):
            if abs(tr.curv[(cand + j) % tr.N]) > 0.003:
                ok = False
                break
        if not ok:
            continue
        for side in (1, -1):
            p, t = tr.pts[cand], tr.tang[cand]
            nx, ny = -t[1] * side, t[0] * side
            dist = hw + 30 * k
            if n_ok(side, t) is False:
                continue
            L, D = 80 * k, 44 * k
            corners = [(p[0] + t[0] * a + nx * (dist + b), p[1] + t[1] * a + ny * (dist + b)) for a in (-L, L) for b in (0, D)]
            if all(14 < x < W - 14 and top + 30 < y < H - 10 and used.getpixel((int(x * ss), int(y * ss))) == 0 for x, y in corners):
                stand = (p, t, (nx, ny), dist, L, D)
                break
        if stand:
            break
    trees = []
    for _ in range(900):
        if len(trees) > 46:
            break
        x, y = rng.uniform(16, W - 16), rng.uniform(top + 20, H - 6)
        r = rng.uniform(12, 22) * k
        okp = True
        for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r * 2)):
            X, Y = int((x + dx) * ss), int((y + dy) * ss)
            if not (0 <= X < w2 and 0 <= Y < h2) or used.getpixel((X, Y)):
                okp = False
                break
        if not okp:
            continue
        if stand:
            p, t, n, dist, L, D = stand
            rx, ry = x - p[0], y - p[1]
            a = rx * t[0] + ry * t[1]
            b = rx * n[0] + ry * n[1]
            if -L - r - 10 < a < L + r + 10 and dist - r - 10 < b < dist + D + r + 40:
                continue
        if any((x - tx) ** 2 + (y - ty) ** 2 < (r + tr_) ** 2 * 0.8 for tx, ty, tr_, _ in trees):
            continue
        trees.append((x, y, r, rng.random()))
    shadow = Image.new("L", (w2, h2), 0)
    shd = ImageDraw.Draw(shadow)
    for x, y, r, kind in trees:
        X, Y, R = x * ss, y * ss, r * ss
        shd.ellipse((X - R * 0.7 + R * 0.55, Y - R * 0.45 + R * 0.3, X + R * 1.05 + R * 0.55, Y + R * 0.55 + R * 0.3), fill=130)
    if stand:
        p, t, n, dist, L, D = stand
        q = [(p[0] + t[0] * a + n[0] * (dist + b), p[1] + t[1] * a + n[1] * (dist + b)) for a, b in ((-L, 0), (L, 0), (L, D), (-L, D))]
        shd.polygon([((x + 10 * k) * ss, (y + 12 * k) * ss) for x, y in q], fill=120)
    shadow = shadow.filter(ImageFilter.GaussianBlur(4 * ss))
    img = blend(img, (20, 44, 18), shadow)
    d = ImageDraw.Draw(img)
    if stand:
        p, t, n, dist, L, D = stand
        rows = 6
        hstep = 7 * k
        order = sorted(range(rows), key=lambda r_: p[1] + n[1] * (dist + r_ * D / rows))
        cols_ = [(224, 83, 61), (61, 143, 224), (242, 201, 76), (56, 168, 90), (250, 250, 250), (217, 119, 87), (150, 90, 200), (40, 40, 46)]
        for r_ in order:
            b0, b1 = dist + r_ * D / rows, dist + (r_ + 1) * D / rows
            z = (r_ + 1) * hstep

            def S_(a, b, zz):
                x = p[0] + t[0] * a + n[0] * b
                y = p[1] + t[1] * a + n[1] * b
                return (x * ss, (y - zz * TZ) * ss)
            front = [S_(-L, b0, z - hstep), S_(L, b0, z - hstep), S_(L, b0, z), S_(-L, b0, z)]
            d.polygon([S_(-L, b0, 0), S_(L, b0, 0), S_(L, b0, z - hstep), S_(-L, b0, z - hstep)], fill=(98, 102, 114))
            d.polygon(front, fill=(120, 124, 136))
            topq = [S_(-L, b0, z), S_(L, b0, z), S_(L, b1, z), S_(-L, b1, z)]
            d.polygon(topq, fill=(172, 176, 188))
            steps = int(2 * L / (5.2 * k))
            for j in range(steps):
                a = -L + (j + 0.5) * 2 * L / steps
                if rng.random() < 0.85:
                    c = rng.choice(cols_)
                    hx, hy = S_(a, (b0 + b1) / 2, z + 3.2 * k)
                    rr = 2.1 * k * ss
                    bx, by = S_(a, (b0 + b1) / 2, z + 0.6 * k)
                    d.ellipse((bx - rr * 1.1, by - rr * 1.2, bx + rr * 1.1, by + rr * 0.6), fill=c)
                    d.ellipse((hx - rr * 0.75, hy - rr * 0.75, hx + rr * 0.75, hy + rr * 0.75), fill=rng.choice(((240, 200, 160), (200, 150, 110), (140, 95, 60), (250, 220, 190))))
        zr = rows * hstep + 18 * k

        def S2_(a, b, zz):
            x = p[0] + t[0] * a + n[0] * b
            y = p[1] + t[1] * a + n[1] * b
            return (x * ss, (y - zz * TZ) * ss)
        for a in (-L + 3 * k, L - 3 * k):
            d.line([S2_(a, dist + D, 0), S2_(a, dist + D, zr)], fill=(60, 60, 66), width=int(3 * k * ss))
        roof = [S2_(-L - 4 * k, dist + D * 0.62, zr), S2_(L + 4 * k, dist + D * 0.62, zr), S2_(L + 4 * k, dist + D + 4 * k, zr), S2_(-L - 4 * k, dist + D + 4 * k, zr)]
        d.polygon(roof, fill=(217, 119, 87), outline=OUT, width=int(1.5 * ss))
        d.line([roof[0], roof[1]], fill=(240, 160, 130), width=int(2 * ss))
    for x, y, r, kind in sorted(trees, key=lambda q: q[1]):
        X, Y, R = x * ss, y * ss, r * ss
        d.rectangle((X - R * 0.12, Y - R * 0.6, X + R * 0.12, Y + R * 0.1), fill=(96, 66, 42))
        if kind < 0.3:
            for j, f in enumerate((1.0, 0.78, 0.55)):
                cy = Y - R * (0.4 + j * 0.55)
                w = R * f
                tri = [(X, cy - R * 0.9), (X + w, cy + R * 0.25), (X - w, cy + R * 0.25)]
                d.polygon([(a, b) for a, b in tri], fill=(28, 36, 30))
                tri = [(X, cy - R * 0.9 + 2 * ss), (X + w - 2 * ss, cy + R * 0.25 - 1.5 * ss), (X - w + 2 * ss, cy + R * 0.25 - 1.5 * ss)]
                d.polygon(tri, fill=(42, 112, 66))
                d.polygon([(X, cy - R * 0.9 + 2 * ss), (X - w + 2 * ss, cy + R * 0.25 - 1.5 * ss), (X - w * 0.2, cy + R * 0.1)], fill=(66, 146, 88))
        else:
            cy = Y - R * 1.05
            base = (52, 128, 58) if kind < 0.7 else (70, 140, 50)
            blobs = [(-0.45, 0.15, 0.62), (0.42, 0.18, 0.6), (0.0, -0.25, 0.72), (0.0, 0.25, 0.65)]
            for bx, by, br in blobs:
                rr = R * br + 2 * ss
                d.ellipse((X + bx * R - rr, cy + by * R - rr, X + bx * R + rr, cy + by * R + rr), fill=(28, 36, 30))
            for bx, by, br in blobs:
                rr = R * br
                d.ellipse((X + bx * R - rr, cy + by * R - rr, X + bx * R + rr, cy + by * R + rr), fill=tuple(int(c * 0.85) for c in base))
            for bx, by, br in blobs:
                rr = R * br * 0.72
                ox, oy = -R * br * 0.2, -R * br * 0.22
                d.ellipse((X + bx * R + ox - rr, cy + by * R + oy - rr, X + bx * R + ox + rr, cy + by * R + oy + rr), fill=base)
            for bx, by, br in blobs[:3]:
                rr = R * br * 0.34
                ox, oy = -R * br * 0.36, -R * br * 0.4
                d.ellipse((X + bx * R + ox - rr, cy + by * R + oy - rr, X + bx * R + ox + rr, cy + by * R + oy + rr), fill=tuple(min(255, int(c * 1.3 + 20)) for c in base))
    for _ in range(160):
        x, y = rng.uniform(8, W - 8), rng.uniform(top + 8, H - 8)
        if used.getpixel((int(x * ss), int(y * ss))):
            continue
        r = rng.uniform(1.2, 2.2) * k * ss
        c = rng.choice(((250, 250, 250), (246, 214, 80), (230, 120, 160), (180, 140, 230)))
        d.ellipse((x * ss - r, y * ss - r, x * ss + r, y * ss + r), fill=c)
    vig = Image.new("L", (w2 // 8, h2 // 8), 0)
    vd = ImageDraw.Draw(vig)
    vw, vh = vig.size
    for i in range(20):
        f = i / 20
        vd.rectangle((f * vw * 0.12, f * vh * 0.12, vw - f * vw * 0.12, vh - f * vh * 0.12), outline=int(70 * (1 - f) ** 2))
    vig = vig.filter(ImageFilter.GaussianBlur(3)).resize((w2, h2), Image.BICUBIC)
    img = blend(img, (10, 20, 10), vig)
    return img.resize((W, H), Image.LANCZOS)


def gantry(state, k=1.0):
    ss = 3
    w, h = int(260 * k), int(92 * k)
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((10 * ss, 14 * ss, w * ss - 4 * ss, h * ss - 2 * ss), 18 * ss, fill=140)
    sh = sh.filter(ImageFilter.GaussianBlur(5 * ss))
    sl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sl.putalpha(sh)
    im = Image.alpha_composite(im, sl)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 * ss, 4 * ss, w * ss - 10 * ss, h * ss - 12 * ss), 16 * ss, fill=(31, 27, 25, 255), outline=(0, 0, 0, 255), width=3 * ss)
    d.rounded_rectangle((8 * ss, 8 * ss, w * ss - 14 * ss, 22 * ss), 8 * ss, fill=(52, 46, 43, 255))
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i in range(3):
        cx = (4 + (w - 14) * (i + 0.5) / 3) * ss
        cy = (h - 8) / 2 * ss
        r = 26 * k * ss
        if state == 4:
            col = (56, 214, 90)
        elif i < state:
            col = (255, 59, 47)
        else:
            col = None
        if col:
            gd.ellipse((cx - r * 1.5, cy - r * 1.5, cx + r * 1.5, cy + r * 1.5), fill=col + (110,))
        d.ellipse((cx - r - 3 * ss, cy - r - 3 * ss, cx + r + 3 * ss, cy + r + 3 * ss), fill=(10, 9, 9, 255))
        base = col or (58, 51, 48)
        for j in range(6):
            f = j / 5
            rr = r * (1 - 0.6 * f)
            ox, oy = -r * 0.25 * f, -r * 0.3 * f
            c = tuple(min(255, int(v * (0.7 + 0.45 * f) + (90 * f * f if col else 20 * f))) for v in base) + (255,)
            d.ellipse((cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr), fill=c)
    glow = glow.filter(ImageFilter.GaussianBlur(9 * ss))
    im = Image.alpha_composite(glow, im)
    return im.resize((w, h), Image.LANCZOS)


def panel(w, h):
    ss = 2
    im = Image.new("RGBA", ((w + 40) * ss, (h + 40) * ss), (0, 0, 0, 0))
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((24 * ss, 28 * ss, (w + 24) * ss, (h + 28) * ss), 22 * ss, fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(9 * ss))
    sl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sl.putalpha(sh)
    im = Image.alpha_composite(im, sl)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20 * ss, 20 * ss, (w + 20) * ss, (h + 20) * ss), 20 * ss, fill=(43, 37, 34, 246), outline=rgb(ACC) + (255,), width=4 * ss)
    d.rounded_rectangle((28 * ss, 28 * ss, (w + 12) * ss, 92 * ss), 14 * ss, fill=(56, 49, 45, 255))
    return im.resize((w + 40, h + 40), Image.LANCZOS)


def blob(C, R, rng, want):
    cells = {(rng.randrange(1, C - 1), rng.randrange(1, R - 1))}
    tries = 0
    while len(cells) < want and tries < 4000:
        tries += 1
        cx, cy = rng.choice(list(cells))
        dx, dy = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
        c = (cx + dx, cy + dy)
        if c in cells or not (0 <= c[0] < C and 0 <= c[1] < R):
            continue
        cells.add(c)
        if not solid(cells, C, R):
            cells.discard(c)
    return cells


def solid(cells, C, R):
    for x in range(-1, C):
        for y in range(-1, R):
            a, b, c, d = (x, y) in cells, (x + 1, y) in cells, (x, y + 1) in cells, (x + 1, y + 1) in cells
            if (a and d and not b and not c) or (b and c and not a and not d):
                return False
    seen = {(-1, -1)}
    stack = [(-1, -1)]
    while stack:
        x, y = stack.pop()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if -1 <= n[0] <= C and -1 <= n[1] <= R and n not in cells and n not in seen:
                seen.add(n)
                stack.append(n)
    return len(seen) + len(cells) == (C + 2) * (R + 2)


def outline(cells):
    nxt = {}
    for x, y in cells:
        for e, n in ((((x, y), (x + 1, y)), (x, y - 1)), (((x + 1, y), (x + 1, y + 1)), (x + 1, y)), (((x + 1, y + 1), (x, y + 1)), (x, y + 1)), (((x, y + 1), (x, y)), (x - 1, y))):
            if n not in cells:
                nxt[e[0]] = e[1]
    start = min(nxt)
    loop = [start]
    p = nxt[start]
    while p != start and len(loop) < 10000:
        loop.append(p)
        p = nxt[p]
    out = []
    n = len(loop)
    for i in range(n):
        a, b, c = loop[i - 1], loop[i], loop[(i + 1) % n]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) != 0:
            out.append(b)
    return out


class Track:
    def __init__(self, W, H, top, rng):
        self.width = clamp(min(W, H - top) * 0.085, 42.0, 76.0)
        for tries in range(60):
            if self.build(W, H, top, rng, True):
                return
        self.build(W, H, top, rng, None)

    def build(self, W, H, top, rng, wild):
        m = self.width * 0.9 + 16
        x0, x1, y0, y1 = m, W - m, top + m, H - m
        if wild is None:
            corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            rads = [min(x1 - x0, y1 - y0) * 0.3] * 4
            warp = (0.0, 1, 0, 1, 0)
        else:
            C = rng.randint(5, 7)
            R = rng.randint(4, 5)
            cw, ch = (x1 - x0) / C, (y1 - y0) / R
            if min(cw, ch) < self.width * 2.3:
                C, R = max(3, int((x1 - x0) / (self.width * 2.3))), max(3, int((y1 - y0) / (self.width * 2.3)))
                cw, ch = (x1 - x0) / C, (y1 - y0) / R
            cells = blob(C, R, rng, int(C * R * rng.uniform(0.5, 0.72)))
            xs = [c[0] for c in cells]
            ys = [c[1] for c in cells]
            if max(xs) - min(xs) < C - 2 or max(ys) - min(ys) < R - 2:
                return False
            ol = outline(cells)
            if len(ol) < 8:
                return False
            cw, ch = (x1 - x0) / (max(xs) - min(xs) + 1), (y1 - y0) / (max(ys) - min(ys) + 1)
            corners = [(x0 + (p[0] - min(xs)) * cw, y0 + (p[1] - min(ys)) * ch) for p in ol]
            warp = (rng.uniform(0.0, 0.16) * min(cw, ch), rng.uniform(0.6, 1.4), rng.uniform(0, 6.3), rng.uniform(0.6, 1.4), rng.uniform(0, 6.3))
            n = len(corners)
            rads = []
            for i in range(n):
                a, b, c = corners[i - 1], corners[i], corners[(i + 1) % n]
                lim = min(math.hypot(b[0] - a[0], b[1] - a[1]), math.hypot(c[0] - b[0], c[1] - b[1])) / 2
                rads.append(lim * rng.choice((1.0, 1.0, 0.8, 0.65)))
            rads = [min(rads[i], min(rads[i - 1], rads[(i + 1) % n]) * 2.2) for i in range(n)]
        n = len(corners)
        dense = []
        for i in range(n):
            a, b, c = corners[i - 1], corners[i], corners[(i + 1) % n]
            r = rads[i]
            d1 = (b[0] - a[0], b[1] - a[1])
            l1 = math.hypot(*d1)
            d2 = (c[0] - b[0], c[1] - b[1])
            l2 = math.hypot(*d2)
            u1 = (d1[0] / l1, d1[1] / l1)
            u2 = (d2[0] / l2, d2[1] / l2)
            p1 = (b[0] - u1[0] * r, b[1] - u1[1] * r)
            p2 = (b[0] + u2[0] * r, b[1] + u2[1] * r)
            for j in range(16):
                t = j / 16
                q = (1 - t) * (1 - t), 2 * t * (1 - t), t * t
                dense.append((q[0] * p1[0] + q[1] * b[0] + q[2] * p2[0], q[0] * p1[1] + q[1] * b[1] + q[2] * p2[1]))
            dense.append(p2)
        dd = []
        for p in dense:
            if not dd or math.hypot(p[0] - dd[-1][0], p[1] - dd[-1][1]) > 0.5:
                dd.append(p)
        A, f1, p1, f2, p2 = warp
        dense = [(x + A * math.sin((y - y0) / (y1 - y0) * 6.283 * f1 + p1), y + A * math.sin((x - x0) / (x1 - x0) * 6.283 * f2 + p2)) for x, y in dd]
        seg = []
        total = 0.0
        for i in range(len(dense)):
            a, b = dense[i], dense[(i + 1) % len(dense)]
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            seg.append(d)
            total += d
        step = 6.0
        N = max(60, int(total / step))
        pts = []
        i, acc = 0, 0.0
        for k in range(N):
            want = total * k / N
            while acc + seg[i] < want:
                acc += seg[i]
                i = (i + 1) % len(dense)
            a, b = dense[i], dense[(i + 1) % len(dense)]
            u = (want - acc) / (seg[i] or 1.0)
            pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
        if any(p[0] < m * 0.7 or p[0] > W - m * 0.7 or p[1] < top + m * 0.7 or p[1] > H - m * 0.7 for p in pts):
            return False
        gap = int(self.width * 3.6 / (total / N)) + 2
        need = self.width * 1.25
        for a in range(0, N, 2):
            for b in range(a + gap, N - gap + a if a < gap else N, 3):
                if b >= N:
                    break
                if abs(pts[a][0] - pts[b][0]) < need and math.hypot(pts[a][0] - pts[b][0], pts[a][1] - pts[b][1]) < need:
                    return False
        self.N = N
        self.total = total
        self.step = total / N
        tang = []
        for k in range(N):
            a, b = pts[k - 1], pts[(k + 1) % N]
            d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
            tang.append(((b[0] - a[0]) / d, (b[1] - a[1]) / d))
        curv = []
        for k in range(N):
            t0, t1 = tang[k - 1], tang[(k + 1) % N]
            cross = t0[0] * t1[1] - t0[1] * t1[0]
            curv.append(cross / (2 * self.step))
        if wild is not None and max(abs(c) for c in curv) > 1.0 / (self.width * 0.62):
            return False
        w = 8
        best, bi = 9e9, 0
        for k in range(N):
            s = sum(abs(curv[(k + j) % N]) for j in range(-w * 3, w))
            if s < best:
                best, bi = s, k
        self.pts = pts[bi:] + pts[:bi]
        self.tang = tang[bi:] + tang[:bi]
        self.curv = curv[bi:] + curv[:bi]
        return True

    def nearest(self, x, y, hint=None):
        N = self.N
        pts = self.pts
        if hint is None:
            rng_ = range(N)
        else:
            rng_ = ((hint + d) % N for d in range(-30, 31))
        best, bi = 9e18, 0
        for i in rng_:
            p = pts[i]
            d = (p[0] - x) ** 2 + (p[1] - y) ** 2
            if d < best:
                best, bi = d, i
        return bi, math.sqrt(best)

    def ahead(self, i, d):
        return (i + int(d / self.step)) % self.N


class Car:
    def __init__(self, name, color, x, y, h, k):
        self.name = name
        self.color = color
        self.x, self.y, self.h = x, y, h
        self.vx = self.vy = 0.0
        self.w = 0.0
        self.steer = 0.0
        self.drift = False
        self.k = k
        self.idx = 0
        self.half = False
        self.laps = 0
        self.lap_t0 = 0.0
        self.times = []
        self.done_at = None
        self.inp = (0, 0, 0.0, 0)
        self.surf = 0
        self.dist = 0.0
        self.bump = 0.0
        self.roll = 0.0
        self.pitch = 0.0
        self.marks = [None, None]
        self.braking = False
        self.puff = 0.0
        self.vl = 0.0
        self.vt = 0.0
        self.skill = 1.0
        self.ai_hb = 0.0
        self.wob = random.uniform(0, 6.3)

    def speed(self):
        return math.hypot(self.vx, self.vy)

    def prog(self, N):
        return self.laps * N + self.idx

    def local(self, lx, ly):
        c, s = math.cos(self.h), math.sin(self.h)
        return self.x + lx * c - ly * s, self.y + lx * s + ly * c


class OffsetCanvas:
    def __init__(self, cv, ox, oy, tag):
        self.cv = cv
        self.ox = ox
        self.oy = oy
        self.tag = tag
        self.lid = cv.create_rectangle(-9, -9, -8, -8, fill="", outline="", tags=(tag,))

    def off(self, pts):
        if len(pts) == 1 and isinstance(pts[0], (list, tuple)):
            pts = pts[0]
        return [v + (self.ox if i % 2 == 0 else self.oy) for i, v in enumerate(pts)]

    def make(self, kind, pts, kw):
        tags = kw.pop("tags", ())
        if isinstance(tags, str):
            tags = (tags,)
        it = getattr(self.cv, "create_" + kind)(*self.off(pts), tags=tuple(tags) + (self.tag,), **kw)
        self.cv.tag_lower(it, self.lid)
        return it

    def create_line(self, *p, **kw):
        return self.make("line", p, kw)

    def create_polygon(self, *p, **kw):
        return self.make("polygon", p, kw)

    def create_oval(self, *p, **kw):
        return self.make("oval", p, kw)

    def create_rectangle(self, *p, **kw):
        return self.make("rectangle", p, kw)

    def create_text(self, *p, **kw):
        return self.make("text", p, kw)

    def create_image(self, *p, **kw):
        return self.make("image", p, kw)

    def coords(self, it, *p):
        return self.cv.coords(it, *self.off(p))

    def itemconfigure(self, it, **kw):
        return self.cv.itemconfigure(it, **kw)

    def tag_raise(self, it, above=None):
        if above is None:
            self.cv.tag_lower(it, self.lid)
        else:
            self.cv.tag_raise(it, above)

    def tag_lower(self, it, below=None):
        if below is None:
            self.cv.tag_lower(it)
        else:
            self.cv.tag_lower(it, below)

    def delete(self, what):
        if what == "all":
            self.cv.delete(self.tag)
            self.lid = self.cv.create_rectangle(-9, -9, -8, -8, fill="", outline="", tags=(self.tag,))
        else:
            self.cv.delete(what)

    def destroy(self):
        self.cv.delete(self.tag)


class Race:
    def __init__(self, root, label="Buddy", on_event=None, host=None, auto=False, manual=False, solo=False):
        self.label = label
        self.solo = solo
        self.on_event = on_event
        self.auto = auto
        self.manual = manual
        self.keys = set()
        self.held = set()
        self.polling = False
        self.unfocused = False
        self.closed = False
        self.result = None
        self.win = root
        self.host = host
        self.hold = False
        self.W = int(host["w"])
        self.H = int(host["h"])
        self.top = 52
        self.hq = HQ
        self.spr = {}
        self.faces = {}
        self.ready = []
        self.fxims = None
        self.worker = None
        self.gen = 0
        self.prep = None
        self.items = {}
        self.cars = []
        self.parts = []
        self.confetti = []
        self.t = 0.0
        self.done_t = 0.0
        self.tag = "race%d" % id(self)
        self.cv = OffsetCanvas(host["cv"], host["x"], host["y"], self.tag)
        self.cover = None
        self.reveal = 1.0
        self.phase = "load"
        self.after = None
        self.last = time.perf_counter()
        self.new_race()
        if not manual and host is None:
            self.after = root.after(16, self.loop)

    def emit(self, ev):
        if self.on_event:
            try:
                self.on_event(ev)
            except Exception:
                pass

    def alive(self):
        return not self.closed

    def loaded(self):
        return self.phase != "load"

    def close(self):
        if self.closed:
            return
        self.closed = True
        self.keys.clear()
        if self.after:
            try:
                self.win.after_cancel(self.after)
            except Exception:
                pass
            self.after = None
        self.emit("closed")

    def destroy(self):
        self.close()
        try:
            self.cv.destroy()
        except Exception:
            pass

    def set_reveal(self, f):
        self.reveal = clamp(f, 0.0, 1.0)
        cv = self.cv
        x = self.W * self.reveal
        key = self.host.get("key", "#ff00fe")
        if self.cover is None:
            self.cover = cv.create_rectangle(x, -2, self.W + 2, self.H + 2, fill=key, outline=key)
        cv.coords(self.cover, x, -2, self.W + 2, self.H + 2)
        cv.itemconfigure(self.cover, state="normal" if self.reveal < 1.0 else "hidden")
        cv.tag_raise(self.cover)

    def press(self, k):
        if self.closed:
            return
        if k == "t" and self.phase in ("count", "race"):
            self.toggle_inf()
        elif k == "r" and self.phase in ("count", "race", "done"):
            self.new_race()
        elif k == "escape":
            self.close()
        elif k == "return" and self.phase == "done":
            self.new_race()

    def kdown(self, e):
        if self.polling:
            return "break"
        k = (getattr(e, "keysym", "") or "").lower()
        if k not in self.keys:
            self.keys.add(k)
            self.press(k)
        return "break"

    def kup(self, e):
        if self.polling:
            return "break"
        self.keys.discard((getattr(e, "keysym", "") or "").lower())
        return "break"

    def poll_keys(self):
        poll = self.host.get("poll")
        if not poll:
            return
        try:
            now = poll()
        except Exception:
            now = None
        if now is None:
            self.polling = False
            return
        self.polling = True
        self.unfocused = now is False
        if now is False:
            now = set()
        for k in now - self.held:
            if k in ("t", "r", "escape", "return"):
                self.press(k)
        self.held = set(now)
        self.keys = set(now)

    def toggle_inf(self):
        if self.target is None:
            self.target = max(self.player.laps, self.buddy.laps if self.buddy.done_at is None else 0) + 2
            self.banner("Finish this lap, then one more!", 2.2)
            self.emit("last")
        else:
            self.target = None
            self.banner("Endless laps! Press T to finish", 2.2)
            self.emit("endless")

    def solo_cars(self):
        b = self.buddy
        st = self.starts
        b.x = (st[0][0] + st[1][0]) / 2
        b.y = (st[0][1] + st[1][1]) / 2
        self.player = b
        self.cars = [b]

    def set_solo(self):
        self.solo = True
        if self.phase == "load" or self.player is self.buddy:
            return
        it = self.items.pop(id(self.player), None) or {}
        for v in it.values():
            for i in (v if isinstance(v, list) else [v]):
                if isinstance(i, int):
                    self.cv.delete(i)
        self.solo_cars()
        self.cv.itemconfigure(self.hud["help"], text=self.help_text())

    def help_text(self):
        return "%s's solo run" % self.label if self.solo else "WASD / arrows  Space drift  T laps  R new track"

    def banner(self, text, life):
        self.msg = (text, self.t, life)

    def slots(self, tr, k):
        i0 = (tr.N - int(30 * k / tr.step) - 1) % tr.N
        p = tr.pts[i0]
        t = tr.tang[i0]
        nx, ny = -t[1], t[0]
        h = math.atan2(t[1], t[0])
        off = tr.width * 0.24
        return i0, h, [(p[0] + nx * off, p[1] + ny * off, h), (p[0] - nx * off, p[1] - ny * off, h)]

    def new_race(self):
        self.gen += 1
        g = self.gen
        self.phase = "load"
        self.prep = None
        rng = random.Random()
        W, H, top, hq = self.W, self.H, self.top, self.hq

        def work():
            try:
                tr = Track(W, H, top, rng)
                k = tr.width / 62.0
                i0, h, st = self.slots(tr, k)
                bg = None
                if hq:
                    try:
                        bg = render_bg(tr, W, H, top, rng, k, st)
                    except Exception:
                        bg = None
                self.prep = (g, rng, tr, bg)
            except Exception:
                self.prep = (g, None, None, None)
        if self.manual:
            work()
            self.finish_load()
        else:
            import threading
            threading.Thread(target=work, daemon=True).start()

    def finish_load(self):
        g, rng, tr, bg = self.prep
        self.prep = None
        if g != self.gen or self.closed:
            return
        if tr is None:
            rng = random.Random()
            tr = Track(self.W, self.H, self.top, rng)
        cv = self.cv
        cv.delete("all")
        self.cover = None
        self.rng = rng
        self.track = tr
        self.k = tr.width / 62.0
        self.t = 0.0
        self.go_t = 3.2
        self.phase = "count"
        self.target = LAPS
        self.msg = None
        self.parts = []
        self.skids = []
        self.confetti = []
        self.result = None
        self.res_buddy = None
        self.lead = None
        i0, h, st = self.slots(tr, self.k)
        self.player = Car("You", "#3d7be0", st[0][0], st[0][1], h, self.k)
        self.buddy = Car(self.label, ACC, st[1][0], st[1][1], h, self.k)
        self.starts = st
        self.buddy.skill = self.rng.uniform(0.9, 0.96)
        for c in (self.player, self.buddy):
            c.idx = i0
        self.cars = [self.player, self.buddy]
        if self.solo:
            self.solo_cars()
        self.bg_img = bg
        self.draw_static()
        self.make_dynamic()
        if self.reveal < 1.0:
            self.set_reveal(self.reveal)
        self.emit("new")

    def draw_static(self):
        if self.hq and self.bg_img is not None:
            try:
                bg = self.bg_img
                self.bg_img = None
                self.bg_photo = to_photo(bg, self.win)
                cv = self.cv
                cv.create_image(0, 0, image=self.bg_photo, anchor="nw")
                cv.create_rectangle(0, 0, self.W, self.top, fill="#2b2522", outline="")
                cv.create_line(0, self.top, self.W, self.top, fill=ACC, width=3)
                cv.create_rectangle(0, 0, self.W, self.H, fill="", outline="#2b2522", width=4)
                self.marker = cv.create_rectangle(-10, -10, -9, -9, fill="", outline="")
                return
            except Exception:
                self.hq = False
        self.draw_static_vec()

    def draw_static_vec(self):
        cv = self.cv
        tr = self.track
        W, H, top = self.W, self.H, self.top
        rng = self.rng
        k = self.k
        cv.create_rectangle(0, 0, W, H, fill=GRASS, outline="")
        for _ in range(int(W * H / 1400)):
            x, y = rng.uniform(0, W), rng.uniform(top, H)
            r = rng.uniform(2, 7)
            cv.create_oval(x - r, y - r * 0.6, x + r, y + r * 0.6, fill=rng.choice((GRASS2, GRASS3)), outline="")
        for i in range(0, 16):
            y = top + (H - top) * i / 16
            if i % 2:
                cv.create_rectangle(0, y, W, y + (H - top) / 16, fill="#63ad50", outline="", stipple="gray25")
        flat = [c for p in tr.pts + tr.pts[:2] for c in p]
        cv.create_line(*flat, width=tr.width + 14 * k, fill="#3f8a34", capstyle="round", joinstyle="round")
        cv.create_line(*flat, width=tr.width + 8 * k, fill=ROAD_EDGE, capstyle="round", joinstyle="round")
        cv.create_line(*flat, width=tr.width, fill=ROAD, capstyle="round", joinstyle="round")
        hw = tr.width / 2
        N = tr.N
        run = 0
        for i in range(N):
            c = tr.curv[i]
            if abs(c) > 0.006:
                run += 1
                side = 1 if c < 0 else -1
                t0, t1 = tr.tang[i], tr.tang[(i + 1) % N]
                p0, p1 = tr.pts[i], tr.pts[(i + 1) % N]
                n0, n1 = (-t0[1] * side, t0[0] * side), (-t1[1] * side, t1[0] * side)
                a, b = hw - 1, hw + 7 * k
                quad = [p0[0] + n0[0] * a, p0[1] + n0[1] * a, p1[0] + n1[0] * a, p1[1] + n1[1] * a, p1[0] + n1[0] * b, p1[1] + n1[1] * b, p0[0] + n0[0] * b, p0[1] + n0[1] * b]
                cv.create_polygon(*quad, fill="#e0453a" if (i // 2) % 2 else "#ffffff", outline="")
            else:
                run = 0
        for i in range(0, N, 1):
            if (i // 3) % 2 == 0 and i > 8:
                p0, p1 = tr.pts[i], tr.pts[(i + 1) % N]
                cv.create_line(p0[0], p0[1], p1[0], p1[1], fill="#d9d6cf", width=max(1, int(2 * k)))
        p, t = tr.pts[0], tr.tang[0]
        nx, ny = -t[1], t[0]
        sq = tr.width / 8
        for row in range(2):
            for j in range(8):
                o = -hw + j * sq
                f = row * sq * 0.9
                cx, cy = p[0] + nx * o + t[0] * f, p[1] + ny * o + t[1] * f
                pts = [cx, cy, cx + nx * sq, cy + ny * sq, cx + nx * sq + t[0] * sq * 0.9, cy + ny * sq + t[1] * sq * 0.9, cx + t[0] * sq * 0.9, cy + t[1] * sq * 0.9]
                cv.create_polygon(*pts, fill="#ffffff" if (row + j) % 2 else "#1d1d1f", outline="")
        for s in (1, -1):
            gx = p[0] + t[0] * 5 * 6 + nx * s * tr.width * 0.24
            gy = p[1] + t[1] * 5 * 6 + ny * s * tr.width * 0.24
            L, Wd = 22 * k, 13 * k
            c = [(-L, -Wd), (L * 0.2, -Wd), (L * 0.2, Wd), (-L, Wd)]
            h = math.atan2(t[1], t[0])
            ch, sh = math.cos(h), math.sin(h)
            cv.create_line(*[v for a, b in c for v in (gx + a * ch - b * sh, gy + a * sh + b * ch)], fill="#ffffff", width=max(1, int(1.5 * k)))
        for side in (1, -1):
            d = hw + 34 * k
            gx, gy = p[0] + nx * d * side, p[1] + ny * d * side
            if top + 30 < gy < H - 30 and 40 < gx < W - 40 and tr.nearest(gx, gy)[1] > hw + 28 * k:
                h = math.atan2(t[1], t[0])
                ch, sh = math.cos(h), math.sin(h)
                L, D = 70 * k, 16 * k

                def P(a, b):
                    return (gx + a * ch - b * sh, gy + a * sh + b * ch)
                body = [P(-L, -D), P(L, -D), P(L, D), P(-L, D)]
                cv.create_polygon(*[v for q in body for v in q], fill="#8b8f99", outline=OUT, width=2)
                for r in range(3):
                    for j in range(14):
                        q = P(-L + 8 * k + j * 10 * k, -D + 6 * k + r * 10 * k)
                        cr = 2.6 * k
                        cv.create_oval(q[0] - cr, q[1] - cr, q[0] + cr, q[1] + cr, fill=rng.choice(("#e0533d", "#3d8fe0", "#f2c94c", "#38a85a", "#ffffff", ACC)), outline="")
                break
        trees = 0
        for _ in range(400):
            if trees > 34:
                break
            x, y = rng.uniform(20, W - 20), rng.uniform(top + 20, H - 20)
            if tr.nearest(x, y)[1] < hw + 34 * k:
                continue
            r = rng.uniform(11, 20) * k
            cv.create_oval(x - r + 5 * k, y - r * 0.55 + r * 0.7, x + r + 5 * k, y + r * 0.55 + r * 0.7, fill="#3d7a31", outline="")
            cv.create_oval(x - r, y - r, x + r, y + r, fill=rng.choice(("#2f7d3a", "#3a8f41", "#2a6f35")), outline=OUT, width=2)
            cv.create_oval(x - r * 0.55, y - r * 0.7, x + r * 0.15, y - r * 0.05, fill="#58ad58", outline="")
            trees += 1
        cv.create_rectangle(0, 0, W, top, fill="#2b2522", outline="")
        cv.create_line(0, top, W, top, fill=ACC, width=3)
        self.marker = cv.create_rectangle(-10, -10, -9, -9, fill="", outline="")

    def car_items(self, car):
        cv = self.cv
        it = {}
        it["shadow"] = cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#1f3a1a", outline="", stipple="gray50")
        it["wheels"] = [cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#1b1b1d", outline="") for _ in range(4)]
        it["body"] = cv.create_polygon(0, 0, 0, 0, 0, 0, fill=car.color, outline=OUT, width=2, joinstyle="round")
        it["stripe"] = cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#ffffff", outline="")
        it["glass"] = cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#9fd3f0", outline=OUT, width=1)
        it["rear"] = cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#6aa8cc", outline=OUT, width=1)
        it["lights"] = [cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#fff6c4", outline="") for _ in range(2)]
        it["brake"] = [cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#7a1a14", outline="") for _ in range(2)]
        it["head"] = cv.create_oval(0, 0, 0, 0, fill="#f0e8dc" if car is self.buddy else "#f2c94c", outline=OUT, width=1)
        it["star"] = cv.create_polygon(0, 0, 0, 0, 0, 0, fill=ACC if car is self.buddy else "#26211f", outline="")
        it["tag"] = cv.create_text(0, 0, text=car.name, fill="white", font=("Segoe UI", max(8, int(8 * self.k)), "bold"))
        return it

    def who(self, car):
        return "buddy" if car is self.buddy else "player"

    def sprite_key(self, car):
        ai = int(round(car.h / (2 * math.pi) * ANG)) % ANG
        si = 0 if car.steer < -0.12 else 2 if car.steer > 0.12 else 1
        return (self.who(car), ai, si)

    def build_sprite(self, key):
        ck = key + (round(self.k, 3),)
        got = CACHE.get(ck)
        if got is not None:
            return got
        got = self.build_sprite_raw(key)
        CACHE[ck] = got
        return got

    def build_sprite_raw(self, key):
        who, ai, si = key
        fk = (who, si)
        if fk not in self.faces:
            self.faces[fk] = car_faces("#3d7be0" if who == "player" else ACC, who, (si - 1) * 0.42)
        return render_car(self.faces[fk], who, ai * 2 * math.pi / ANG, 21 * self.k)

    def sprite(self, key):
        got = self.spr.get(key)
        if got is None:
            im, o = self.build_sprite(key)
            got = (to_photo(im, self.win), o[0], o[1])
            self.spr[key] = got
        return got

    def warm(self):
        import threading
        if self.worker is not None:
            return
        keys = [(w, a, si) for si in (1, 0, 2) for a in range(ANG) for w in ("player", "buddy")]
        keys = [q for q in keys if q not in self.spr]

        def run():
            for q in keys:
                if self.closed:
                    return
                try:
                    fresh = q + (round(self.k, 3),) not in CACHE
                    im, o = self.build_sprite(q)
                except Exception:
                    return
                self.ready.append((q, im, o))
                if fresh:
                    time.sleep(0.004)
        self.worker = threading.Thread(target=run, daemon=True)
        self.worker.start()

    def take_ready(self, n, budget=0.004):
        t0 = time.perf_counter()
        for _ in range(n):
            if not self.ready or time.perf_counter() - t0 > budget:
                return
            q, im, o = self.ready.pop(0)
            if q not in self.spr:
                self.spr[q] = (to_photo(im, self.win), o[0], o[1])

    def make_fx(self):
        if self.fxims is not None:
            return
        k = self.k
        m = self.win
        fx = {"smoke": [], "dirt": [], "spark": [], "glow": None}
        for r in (3, 4, 5.5, 7, 9, 11.5, 14, 17, 21, 26):
            fx["smoke"].append([(r, to_photo(soft(r * k, "#f2efe9", a), m)) for a in (0.7, 0.5, 0.32, 0.16)])
        for r in (2, 3, 4.5, 6, 8):
            fx["dirt"].append([(r, to_photo(soft(r * k, "#8a6a43", a, 0.5), m)) for a in (0.8, 0.5, 0.25)])
        for r in (1.5, 2.5, 3.5):
            fx["spark"].append([(r, to_photo(soft(r * k, "#ffd25e", a, 1.0), m)) for a in (1.0, 0.6)])
        fx["glow"] = to_photo(soft(3.2 * k, "#ff4a3a", 0.85, 0.5), m)
        fx["gantry"] = [to_photo(gantry(i, 1.0), m) for i in range(5)]
        fx["panel"] = to_photo(panel(500, 220), m)
        self.fxims = fx

    def make_dynamic(self):
        if self.hq:
            try:
                self.make_fx()
                return self.make_dynamic_hq()
            except Exception:
                self.hq = False
                self.cv.delete("all")
                self.draw_static_vec()
        self.make_dynamic_vec()

    def make_dynamic_hq(self):
        cv = self.cv
        fx = self.fxims
        self.items = {}
        for c in self.cars:
            it = {}
            it["glows"] = [cv.create_image(-50, -50, image=fx["glow"], state="hidden") for _ in range(2)]
            it["img"] = cv.create_image(-100, -100, anchor="nw")
            it["tag_sh"] = cv.create_text(0, 0, text=c.name, fill="#1d1a18", font=("Segoe UI", max(8, int(8 * self.k)), "bold"))
            it["tag"] = cv.create_text(0, 0, text=c.name, fill="white", font=("Segoe UI", max(8, int(8 * self.k)), "bold"))
            it["cur"] = None
            self.items[id(c)] = it
        self.pool = [cv.create_image(-50, -50, state="hidden") for _ in range(90)]
        self.cpool = [cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#ffffff", outline="", state="hidden") for _ in range(70)]
        self.make_hud()
        cx, cy = self.W / 2, self.top + (self.H - self.top) * 0.36
        self.gantry = cv.create_image(cx, cy, image=fx["gantry"][0])
        self.cd_panel = None
        self.cd_lights = []
        self.big = cv.create_text(cx, cy + 92, text="", fill="white", font=("Segoe UI", 44, "bold"))
        self.big_sh = cv.create_text(cx + 3, cy + 95, text="", fill=OUT, font=("Segoe UI", 44, "bold"))
        cv.tag_raise(self.big)
        self.ban = cv.create_text(cx, self.top + 40, text="", fill="white", font=("Segoe UI", 20, "bold"))
        self.ban_sh = cv.create_text(cx + 2, self.top + 42, text="", fill=OUT, font=("Segoe UI", 20, "bold"))
        cv.tag_raise(self.ban)
        self.res = []
        self.warm()

    def make_hud(self):
        cv = self.cv
        f = ("Segoe UI", 13, "bold")
        self.hud = {
            "lap": cv.create_text(20, self.top / 2, text="", fill="white", font=f, anchor="w"),
            "pos": cv.create_text(170, self.top / 2, text="", fill=ACC, font=("Segoe UI", 18, "bold"), anchor="w"),
            "time": cv.create_text(260, self.top / 2, text="", fill="white", font=f, anchor="w"),
            "best": cv.create_text(430, self.top / 2, text="", fill="#cfc6bb", font=("Segoe UI", 11), anchor="w"),
            "spd": cv.create_text(self.W - 20, self.top / 2, text="", fill="white", font=("Segoe UI", 16, "bold"), anchor="e"),
            "help": cv.create_text(self.W - 150, self.top / 2, text=self.help_text(), fill="#9d948a", font=("Segoe UI", 9), anchor="e"),
        }

    def make_dynamic_vec(self):
        cv = self.cv
        self.items = {id(c): self.car_items(c) for c in self.cars}
        self.pool = [cv.create_oval(0, 0, 0, 0, fill="#ece8e0", outline="", stipple="gray50", state="hidden") for _ in range(90)]
        self.cpool = [cv.create_polygon(0, 0, 0, 0, 0, 0, fill="#ffffff", outline="", state="hidden") for _ in range(70)]
        self.make_hud()
        self.gantry = None
        cx, cy = self.W / 2, self.top + (self.H - self.top) * 0.42
        self.cd_panel = cv.create_rectangle(cx - 120, cy - 44, cx + 120, cy + 44, fill="#1f1b19", outline="#000000", width=3)
        self.cd_lights = [cv.create_oval(cx - 100 + i * 70, cy - 30, cx - 40 + i * 70, cy + 30, fill="#3a3330", outline="#000000", width=2) for i in range(3)]
        self.big = cv.create_text(cx, cy + 90, text="", fill="white", font=("Segoe UI", 44, "bold"))
        self.big_sh = cv.create_text(cx + 3, cy + 93, text="", fill=OUT, font=("Segoe UI", 44, "bold"))
        cv.tag_raise(self.big)
        self.ban = cv.create_text(cx, self.top + 40, text="", fill="white", font=("Segoe UI", 20, "bold"))
        self.ban_sh = cv.create_text(cx + 2, self.top + 42, text="", fill=OUT, font=("Segoe UI", 20, "bold"))
        cv.tag_raise(self.ban)
        self.res = []

    def player_input(self):
        if self.auto or self.solo:
            return self.ai_input(self.player)
        K = self.keys
        thr = 1 if ("w" in K or "up" in K) else 0
        brk = 1 if ("s" in K or "down" in K) else 0
        st = (1 if ("d" in K or "right" in K) else 0) - (1 if ("a" in K or "left" in K) else 0)
        hb = 1 if "space" in K else 0
        return thr, brk, float(st), hb

    def ai_input(self, car, cool=False):
        tr = self.track
        v = car.speed()
        k = self.k
        skill = car.skill
        if car is self.buddy and not self.auto and not self.solo:
            gap = (self.buddy.prog(tr.N) - self.player.prog(tr.N)) / tr.N
            skill *= 0.92 if gap > 0.25 else 1.05 if gap < -0.2 else 1.0
        look = tr.ahead(car.idx, 34 * k + v * 0.32)
        tx, ty = tr.pts[look]
        t = tr.tang[look]
        wob = math.sin(self.t * 0.7 + car.wob) * tr.width * 0.12
        tx += -t[1] * wob
        ty += t[0] * wob
        ang = wrap(math.atan2(ty - car.y, tx - car.x) - car.h)
        st = clamp(ang * 2.6 - car.w * 0.12, -1.0, 1.0)
        span = int((60 * k + v * 0.9) / tr.step)
        cmax = max(abs(tr.curv[(car.idx + j) % tr.N]) for j in range(4, max(6, span)))
        vt = math.sqrt(820 * k * 0.92 / max(cmax, 1e-4)) * skill
        vt = min(vt, 430 * k * skill)
        if cool:
            vt = min(vt, 150 * k)
        thr = 1 if v < vt else 0
        brk = 1 if v > vt + 50 * k else 0
        hb = 0
        dt = getattr(self, "dt", 1 / 60)
        car.ai_hb = max(0.0, car.ai_hb - dt)
        if not cool and cmax > 0.02 and v > 210 * k and car.ai_hb <= 0 and self.rng.random() < 5 * dt:
            car.ai_hb = 0.9
        if car.ai_hb > 0.75:
            hb = 1
        if self.phase == "count":
            return 0, 0, 0.0, 0
        return thr, brk, st, hb

    def physics(self, car, dt):
        thr, brk, st_in, hb = car.inp
        k = self.k
        c, s = math.cos(car.h), math.sin(car.h)
        vl = car.vx * c + car.vy * s
        vt = -car.vx * s + car.vy * c
        speed = math.hypot(vl, vt)
        grass = car.surf == 2
        grip = 820 * k * (0.5 if grass else 0.9 if car.surf == 1 else 1.0)
        vmax = (190 if grass else 430) * k
        max_ang = 0.6 / (1 + abs(vl) / (230 * k))
        car.steer += clamp(st_in * max_ang - car.steer, -5 * dt, 5 * dt)
        a = 0.0
        if thr and vl > -10 * k:
            a += 560 * k * max(0.0, 1 - max(0.0, vl) / vmax) ** 0.55
        if brk:
            if vl > 15 * k:
                a -= 980 * k
            elif vl > -130 * k:
                a -= 320 * k
        if not thr and not brk:
            a -= math.copysign(min(abs(vl) / dt, 90 * k), vl)
        if hb and abs(vl) > 1:
            a -= math.copysign(min(abs(vl) / dt, 380 * k), vl)
        a -= 0.0006 / k * vl * abs(vl)
        if grass:
            a -= 1.6 * vl
        nv = vl + a * dt
        if brk and vl > 15 * k and nv < 0:
            nv = 0.0
        vl = nv
        g = grip * (0.62 if car.drift else 1.0)
        if hb and abs(vl) > 40 * k:
            g *= 0.35
        need = abs(vt) / dt
        if need > grip * 1.02 and speed > 90 * k:
            car.drift = True
        if hb and abs(vl) > 90 * k and abs(car.steer) > 0.05:
            car.drift = True
        vt -= math.copysign(min(abs(vt), g * dt), vt)
        if car.drift and abs(vt) < 16 * k and not hb:
            car.drift = False
        wb = 21 * k
        wg = vl * math.tan(car.steer) / wb
        sf = min(1.0, speed / (150 * k))
        if car.drift:
            beta = math.atan2(vt, abs(vl) + 1.0)
            cap = grip * 1.6 / max(abs(vl), 40 * k)
            wt = clamp(wg, -cap, cap) * 0.75 + st_in * 1.25 * sf + beta * 2.6 * (1.0 if vl >= 0 else -1.0)
            if thr:
                wt += beta * 0.9
            rate = 5.0
        else:
            cap = grip * 1.45 / max(abs(vl), 40 * k)
            wt = clamp(wg, -cap, cap)
            rate = 14.0
        if hb:
            wt += st_in * 1.7 * sf
        car.w += (wt - car.w) * min(1.0, rate * dt)
        car.h += car.w * dt
        car.vx = vl * c - vt * s
        car.vy = vl * s + vt * c
        car.x += car.vx * dt
        car.y += car.vy * dt
        car.vl, car.vt = vl, vt
        r = 22 * k
        if car.x < r:
            self.wall(car, 1, 0, r - car.x)
        elif car.x > self.W - r:
            self.wall(car, -1, 0, car.x - (self.W - r))
        if car.y < self.top + r:
            self.wall(car, 0, 1, self.top + r - car.y)
        elif car.y > self.H - r:
            self.wall(car, 0, -1, car.y - (self.H - r))
        car.braking = bool(brk and vl > 15 * k) or bool(hb)
        car.roll += (clamp(-car.w * vl / (2400 * k), -1, 1) - car.roll) * min(1.0, 8 * dt)
        car.pitch += (clamp(-a / (1600 * k), -1, 1) - car.pitch) * min(1.0, 8 * dt)

    def wall(self, car, nx, ny, pen):
        car.x += nx * pen
        car.y += ny * pen
        vn = car.vx * nx + car.vy * ny
        if vn < 0:
            hit = -vn
            car.vx -= 1.3 * vn * nx
            car.vy -= 1.3 * vn * ny
            car.vx *= 0.8
            car.vy *= 0.8
            car.w += (self.rng.uniform(-1, 1)) * hit / (120 * self.k)
            if hit > 80 * self.k:
                car.bump = 1.0
                self.sparks(car.x - nx * 12 * self.k, car.y - ny * 12 * self.k, 8)

    def collide(self):
        a, b = self.player, self.buddy
        if a is b:
            return
        dx, dy = b.x - a.x, b.y - a.y
        d = math.hypot(dx, dy)
        R = 25 * self.k
        if d < R and d > 1e-3:
            nx, ny = dx / d, dy / d
            pen = (R - d) / 2
            a.x -= nx * pen
            a.y -= ny * pen
            b.x += nx * pen
            b.y += ny * pen
            rv = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny
            if rv < 0:
                j = -(1.4) * rv / 2
                a.vx -= j * nx
                a.vy -= j * ny
                b.vx += j * nx
                b.vy += j * ny
                tx, ty = -ny, nx
                rt = (b.vx - a.vx) * tx + (b.vy - a.vy) * ty
                a.w += rt / (300 * self.k)
                b.w -= rt / (300 * self.k)
                if -rv > 60 * self.k:
                    a.bump = b.bump = 1.0
                    self.sparks((a.x + b.x) / 2, (a.y + b.y) / 2, 10)
                    self.emit("bump")

    def sparks(self, x, y, n):
        for _ in range(n):
            a = self.rng.uniform(0, 2 * math.pi)
            v = self.rng.uniform(60, 200) * self.k
            self.parts.append(["spark", x, y, math.cos(a) * v, math.sin(a) * v, 0.0, self.rng.uniform(0.2, 0.4), 2.0])

    def smoke(self, x, y, vx, vy, r, life):
        if len(self.parts) < 85:
            self.parts.append(["smoke", x, y, vx, vy, 0.0, life, r])

    def lap_logic(self, car):
        tr = self.track
        N = tr.N
        prev = car.idx
        car.idx, car.dist = tr.nearest(car.x, car.y, car.idx)
        if car.dist > tr.width * 2.2:
            car.idx, car.dist = tr.nearest(car.x, car.y)
        hw = tr.width / 2
        car.surf = 0 if car.dist < hw else 1 if car.dist < hw + 7 * self.k else 2
        if 0.35 * N < car.idx < 0.65 * N:
            car.half = True
        if prev > 0.75 * N and car.idx < 0.25 * N and car.half and car.done_at is None and self.phase in ("race", "done"):
            car.half = False
            car.laps += 1
            lt = self.t - car.lap_t0
            car.times.append(lt)
            car.lap_t0 = self.t
            if car is self.player:
                if self.target is not None and car.laps == self.target - 1:
                    self.banner("Final lap!", 1.6)
                    self.emit("final")
            if self.target is not None and car.laps >= self.target:
                car.done_at = self.t
                self.finish(car)
        elif prev < 0.25 * N and car.idx > 0.75 * N:
            car.half = False

    def finish(self, car):
        other = self.buddy if car is self.player else self.player
        if self.result is None:
            self.result = "player" if car is self.player else "buddy"
            self.emit("solo" if self.solo else "win" if car is self.player else "lose")
        if car is self.player:
            self.phase = "done"
            self.done_t = self.t
            self.show_results(other)
            for _ in range(70):
                self.confetti.append([self.rng.uniform(0, self.W), self.rng.uniform(-200, self.top), self.rng.uniform(-30, 30), self.rng.uniform(80, 200), self.rng.uniform(0, 6.3), self.rng.choice(("#e0533d", "#3d8fe0", "#f2c94c", "#38a85a", "#ffffff", ACC))])
        else:
            if self.res and self.res_buddy is not None:
                b = self.buddy
                self.cv.itemconfigure(self.res_buddy, text="%s  %s   best lap %s" % (self.label, self.fmt(b.done_at), self.fmt(min(b.times) if b.times else None)))
            elif self.result == "buddy":
                self.banner("%s finished first!" % self.label, 2.4)

    def fmt(self, t):
        if t is None:
            return "--"
        return "%d:%05.2f" % (int(t // 60), t % 60)

    def show_results(self, other):
        cv = self.cv
        win = self.result == "player"
        cx, cy = self.W / 2, self.top + (self.H - self.top) / 2
        p = self.player
        b = self.buddy
        if self.solo:
            lines = [
                ("%s's run" % self.label, 30, ACC),
                ("Total  %s   best lap %s" % (self.fmt(sum(p.times)), self.fmt(min(p.times) if p.times else None)), 13, "white"),
                ("Laps  " + "   ".join(self.fmt(t) for t in p.times), 13, "white"),
                ("Packing up soon", 11, "#cfc6bb"),
            ]
        else:
            lines = [
                ("You win!" if win else "%s wins!" % self.label, 30, ACC if win else "#f2c94c"),
                ("Your time  %s   best lap %s" % (self.fmt(p.done_at), self.fmt(min(p.times) if p.times else None)), 13, "white"),
                ("%s  %s   best lap %s" % (self.label, self.fmt(b.done_at) if b.done_at is not None else "still racing", self.fmt(min(b.times) if b.times else None)), 13, "white"),
                ("R or Enter for a new track      Esc to pack up", 11, "#cfc6bb"),
            ]
        if self.hq:
            self.res.append(cv.create_image(cx, cy + 10, image=self.fxims["panel"]))
        else:
            self.res.append(cv.create_rectangle(cx - 250, cy - 110, cx + 250, cy + 110, fill="#2b2522", outline=ACC, width=4))
        y = cy - 70
        self.res_buddy = None
        for i, (text, size, col) in enumerate(lines):
            it = cv.create_text(cx, y, text=text, fill=col, font=("Segoe UI", size, "bold"))
            self.res.append(it)
            if i == 2 and not self.solo:
                self.res_buddy = it
            y += 48 if size > 20 else 38

    def update(self, dt):
        if self.closed:
            return
        self.poll_keys()
        if self.closed:
            return
        if self.phase == "load":
            if self.prep is not None:
                self.finish_load()
            return
        if self.hold and self.phase == "count":
            self.t = 0.0
            return
        self.t += dt
        self.dt = dt
        if self.phase == "count":
            if self.t >= self.go_t:
                self.phase = "race"
                for c in self.cars:
                    c.lap_t0 = self.t
                self.emit("go")
        race_on = self.phase == "race" or (self.phase == "done")
        for car in self.cars:
            if not race_on:
                car.inp = (0, 0, 0.0, 0)
            elif car.done_at is not None:
                car.inp = self.ai_input(car, True)
            elif car is self.player:
                car.inp = self.player_input()
            else:
                car.inp = self.ai_input(car)
        if self.phase == "count":
            for car in self.cars:
                car.vx = car.vy = car.w = 0.0
        n = max(1, int(round(dt / SUB)))
        for _ in range(n):
            for car in self.cars:
                self.physics(car, dt / n)
            self.collide()
        for car in self.cars:
            self.lap_logic(car)
            self.fx_car(car, dt)
        if self.phase == "race":
            lead = self.player if self.player.prog(self.track.N) >= self.buddy.prog(self.track.N) else self.buddy
            if self.lead is not None and lead is not self.lead:
                self.emit("pass" if lead is self.player else "passed")
            self.lead = lead
        keep = []
        for f in self.parts:
            f[5] += dt
            f[1] += f[3] * dt
            f[2] += f[4] * dt
            f[3] *= math.exp(-2.5 * dt)
            f[4] *= math.exp(-2.5 * dt)
            if f[5] < f[6]:
                keep.append(f)
        self.parts = keep
        for c in self.confetti:
            c[0] += c[2] * dt + math.sin(self.t * 3 + c[4]) * 20 * dt
            c[1] += c[3] * dt
            c[4] += dt * 5
        self.confetti = [c for c in self.confetti if c[1] < self.H + 20]
        for c in self.cars:
            c.bump = max(0.0, c.bump - dt * 3)

    def fx_car(self, car, dt):
        k = self.k
        sliding = car.drift or (car.braking and abs(car.vl) > 120 * k) or (car.inp[3] and car.speed() > 40 * k)
        rear = [car.local(-10 * k, -7 * k), car.local(-10 * k, 7 * k)]
        if sliding and car.surf < 2:
            for i in (0, 1):
                m = car.marks[i]
                p = rear[i]
                if m is not None and math.hypot(p[0] - m[0], p[1] - m[1]) > 3:
                    it = self.cv.create_line(m[0], m[1], p[0], p[1], fill=SKID, width=max(2, int(3 * k)), capstyle="round")
                    self.cv.tag_lower(it, self.marker)
                    self.skids.append(it)
                    car.marks[i] = p
                elif m is None:
                    car.marks[i] = p
            if len(self.skids) > 900:
                for it in self.skids[:100]:
                    self.cv.delete(it)
                self.skids = self.skids[100:]
            car.puff -= dt
            if car.puff <= 0 and abs(car.vt) > 40 * k:
                car.puff = 0.035
                p = rear[self.rng.randrange(2)]
                self.smoke(p[0], p[1], -car.vx * 0.15 + self.rng.uniform(-20, 20), -car.vy * 0.15 + self.rng.uniform(-20, 20), 5 * k, 0.9)
        else:
            car.marks = [None, None]
        if car.surf == 2 and car.speed() > 60 * k:
            car.puff -= dt
            if car.puff <= 0:
                car.puff = 0.06
                p = rear[self.rng.randrange(2)]
                self.parts.append(["dirt", p[0], p[1], -car.vx * 0.2 + self.rng.uniform(-30, 30), -car.vy * 0.2 + self.rng.uniform(-30, 30), 0.0, 0.5, 3 * k])
        if car.inp[0] and car.speed() < 140 * k and self.phase in ("race", "count") and self.rng.random() < dt * 10:
            p = car.local(-17 * k, 4 * k)
            self.smoke(p[0], p[1], -math.cos(car.h) * 30, -math.sin(car.h) * 30, 3 * k, 0.5)

    def draw_car_hq(self, car):
        it = self.items[id(car)]
        cv = self.cv
        k = self.k
        key = self.sprite_key(car)
        if key not in self.spr:
            alt = (key[0], key[1], 1)
            if alt in self.spr and self.t < self.go_t:
                key = alt
        photo, ox, oy = self.sprite(key)
        if it["cur"] != key:
            cv.itemconfigure(it["img"], image=photo)
            it["cur"] = key
        j = car.bump * 2.2 * k
        dx = math.sin(self.t * 47) * j + car.roll * 1.2 * k * -math.sin(car.h)
        dy = math.cos(self.t * 41) * j + car.roll * 1.2 * k * math.cos(car.h) + car.pitch * 0.8 * k
        cv.coords(it["img"], car.x - ox + dx, car.y - oy + dy)
        S = 21 * k
        for i, sy in enumerate((-0.29, 0.29)):
            g = it["glows"][i]
            if car.braking:
                w = rot((-1.0, sy, 0.22), car.h)
                cv.coords(g, car.x + w[0] * S + dx, car.y + (w[1] - w[2] * TZ) * S + dy)
                cv.itemconfigure(g, state="normal")
            else:
                cv.itemconfigure(g, state="hidden")
        show = self.t < self.go_t + 3.0 or self.phase == "done"
        st = "normal" if show else "hidden"
        cv.itemconfigure(it["tag"], state=st)
        cv.itemconfigure(it["tag_sh"], state=st)
        cv.coords(it["tag"], car.x, car.y - 30 * k)
        cv.coords(it["tag_sh"], car.x + 1, car.y - 29 * k)

    def draw_car(self, car):
        if self.hq:
            return self.draw_car_hq(car)
        it = self.items[id(car)]
        cv = self.cv
        k = self.k
        L, Wd = 17 * k, 8.5 * k
        bump = 1.0 + 0.12 * car.bump * math.sin(self.t * 40)
        ro = car.roll * 2.2 * k
        po = car.pitch * 1.6 * k

        def P(lx, ly, dx=0.0, dy=0.0):
            return car.local(lx * bump + dx, ly * bump + dy)

        def poly(item, pts, dx=0.0, dy=0.0):
            cv.coords(item, *[v for a, b in pts for v in P(a, b, dx, dy)])
        body = [(L, -Wd * 0.55), (L * 0.92, -Wd * 0.92), (L * 0.4, -Wd), (-L * 0.85, -Wd), (-L, -Wd * 0.8), (-L, Wd * 0.8), (-L * 0.85, Wd), (L * 0.4, Wd), (L * 0.92, Wd * 0.92), (L, Wd * 0.55)]
        sx, sy = 3 * k, 4 * k
        cv.coords(it["shadow"], *[v for a, b in body for v in (P(a, b)[0] + sx, P(a, b)[1] + sy)])
        wl, ww = 4.2 * k, 2.2 * k
        for i, (wx, wy) in enumerate(((L * 0.58, -Wd * 0.95), (L * 0.58, Wd * 0.95), (-L * 0.6, -Wd * 0.95), (-L * 0.6, Wd * 0.95))):
            ang = car.steer if i < 2 else 0.0
            ca, sa = math.cos(ang), math.sin(ang)
            pts = [(wx + a * ca - b * sa, wy + a * sa + b * ca) for a, b in ((-wl, -ww), (wl, -ww), (wl, ww), (-wl, ww))]
            poly(it["wheels"][i], pts)
        poly(it["body"], body, po, ro)
        poly(it["stripe"], [(L * 0.98, -1.4 * k), (L * 0.98, 1.4 * k), (-L * 0.98, 1.4 * k), (-L * 0.98, -1.4 * k)], po, ro)
        poly(it["glass"], [(L * 0.42, -Wd * 0.72), (L * 0.58, -Wd * 0.5), (L * 0.58, Wd * 0.5), (L * 0.42, Wd * 0.72), (L * 0.12, Wd * 0.7), (L * 0.12, -Wd * 0.7)], po, ro)
        poly(it["rear"], [(-L * 0.55, -Wd * 0.68), (-L * 0.42, -Wd * 0.7), (-L * 0.42, Wd * 0.7), (-L * 0.55, Wd * 0.68), (-L * 0.7, Wd * 0.55), (-L * 0.7, -Wd * 0.55)], po, ro)
        for i, sgn in enumerate((-1, 1)):
            poly(it["lights"][i], [(L * 0.98, sgn * Wd * 0.75), (L * 0.98, sgn * Wd * 0.4), (L * 0.88, sgn * Wd * 0.4), (L * 0.88, sgn * Wd * 0.8)], po, ro)
            poly(it["brake"][i], [(-L * 0.99, sgn * Wd * 0.8), (-L * 0.99, sgn * Wd * 0.38), (-L * 0.9, sgn * Wd * 0.38), (-L * 0.9, sgn * Wd * 0.8)], po, ro)
            cv.itemconfigure(it["brake"][i], fill="#ff3b2f" if car.braking else "#7a1a14")
        hx, hy = P(-L * 0.12, 0, po * 1.6, ro * 1.6)
        r = 4.6 * k
        cv.coords(it["head"], hx - r, hy - r, hx + r, hy + r)
        if car is self.buddy:
            sp = []
            for i in range(10):
                a = self.t * 2 + i * math.pi / 5
                rr = (3.4 if i % 2 == 0 else 1.6) * k
                sp += [hx + rr * math.cos(a), hy - r * 0.2 + rr * math.sin(a)]
            cv.coords(it["star"], *sp)
        else:
            vis = [P(-L * 0.12 + a, b, po * 1.6, ro * 1.6) for a, b in ((r * 0.95, -r * 0.6), (r * 0.95, r * 0.6), (r * 0.35, r * 0.75), (r * 0.35, -r * 0.75))]
            cv.coords(it["star"], *[v for q in vis for v in q])
        tx, ty = car.x, car.y - 22 * k
        cv.coords(it["tag"], tx, ty)

    def draw(self):
        if self.closed or self.phase == "load":
            return
        cv = self.cv
        if self.hq:
            self.take_ready(3)
        for car in self.cars:
            self.draw_car(car)
        front = self.player if self.player.y > self.buddy.y else self.buddy
        order = [c for c in self.cars if c is not front] + [front]
        for c in order:
            it = self.items[id(c)]
            for key in (("img", "glows") if self.hq else it.keys()):
                v = it[key]
                for i in (v if isinstance(v, list) else [v]):
                    cv.tag_raise(i)
        if self.hq:
            for c in order:
                cv.tag_raise(self.items[id(c)]["tag_sh"])
                cv.tag_raise(self.items[id(c)]["tag"])
            self.draw_parts_hq()
        for i, item in enumerate(self.pool):
            if self.hq:
                break
            if i < len(self.parts):
                f = self.parts[i]
                u = f[5] / f[6]
                if f[0] == "smoke":
                    r = f[7] * (1 + 2.2 * u)
                    cv.itemconfigure(item, state="normal", fill="#efebe4", stipple="gray50" if u < 0.5 else "gray25")
                elif f[0] == "dirt":
                    r = f[7] * (1 + u)
                    cv.itemconfigure(item, state="normal", fill="#8a6a43", stipple="gray50")
                else:
                    r = f[7] * (1 - u) + 0.5
                    cv.itemconfigure(item, state="normal", fill="#ffd25e", stipple="")
                cv.coords(item, f[1] - r, f[2] - r, f[1] + r, f[2] + r)
                cv.tag_raise(item)
            else:
                cv.itemconfigure(item, state="hidden")
        for i, item in enumerate(self.cpool):
            if i < len(self.confetti):
                c = self.confetti[i]
                a = c[4]
                s = 5
                pts = [c[0] + s * math.cos(a), c[1] + s * 0.4 * math.sin(a), c[0] - s * 0.4 * math.sin(a), c[1] + s * math.cos(a), c[0] - s * math.cos(a), c[1] - s * 0.4 * math.sin(a)]
                cv.coords(item, *pts)
                cv.itemconfigure(item, state="normal", fill=c[5])
                cv.tag_raise(item)
            else:
                cv.itemconfigure(item, state="hidden")
        p = self.player
        tgt = "∞" if self.target is None else str(self.target)
        cur = min(p.laps + 1, self.target) if self.target is not None else p.laps + 1
        cv.itemconfigure(self.hud["lap"], text="LAP %d/%s" % (cur, tgt))
        ahead = p.prog(self.track.N) >= self.buddy.prog(self.track.N) if self.result is None else self.result == "player"
        if self.solo:
            cv.itemconfigure(self.hud["pos"], text="SOLO", fill=ACC)
        else:
            cv.itemconfigure(self.hud["pos"], text="1st" if ahead else "2nd", fill=ACC if ahead else "#cfc6bb")
        lt = 0.0 if self.phase == "count" else (self.t - p.lap_t0 if self.phase == "race" else (p.times[-1] if p.times else 0.0))
        cv.itemconfigure(self.hud["time"], text="LAP TIME %s" % self.fmt(lt))
        cv.itemconfigure(self.hud["best"], text="BEST %s" % self.fmt(min(p.times) if p.times else None))
        cv.itemconfigure(self.hud["spd"], text="%d km/h" % int(p.speed() / self.k / 7.0 * 3.6 * 1.6))
        cd = self.t
        if self.hq:
            show = (self.phase == "count" or cd < self.go_t + 0.9) and not self.hold
            if show:
                n = min(3, int(cd / 0.8))
                st = 4 if cd >= self.go_t else n
                cv.itemconfigure(self.gantry, image=self.fxims["gantry"][st], state="normal")
                txt = "GO!" if cd >= self.go_t else (str(3 - n) if n < 3 else "Ready...")
                pop = 1.0 + 0.25 * max(0.0, 1 - ((cd if cd < self.go_t else cd - self.go_t) % 0.8) / 0.25)
                size = int(44 * pop)
                for it_ in (self.big, self.big_sh):
                    cv.itemconfigure(it_, text=txt, state="normal", font=("Segoe UI", size, "bold"))
                cv.itemconfigure(self.big, fill="#38d65a" if cd >= self.go_t else "white")
                for it_ in (self.gantry, self.big_sh, self.big):
                    cv.tag_raise(it_)
            else:
                for it_ in (self.gantry, self.big, self.big_sh):
                    cv.itemconfigure(it_, state="hidden")
        elif (self.phase == "count" or cd < self.go_t + 0.9) and not self.hold:
            n = int(cd / 0.8)
            for i, it in enumerate(self.cd_lights):
                on = i < n
                col = "#3a3330"
                if cd >= self.go_t:
                    col = "#38d65a"
                elif on:
                    col = "#ff3b2f"
                cv.itemconfigure(it, fill=col, state="normal")
            cv.itemconfigure(self.cd_panel, state="normal")
            if cd >= self.go_t:
                txt = "GO!"
            elif n < 3:
                txt = str(3 - n)
            else:
                txt = "Ready..."
            cv.itemconfigure(self.big, text=txt, state="normal")
            cv.itemconfigure(self.big_sh, text=txt, state="normal")
            for it in [self.cd_panel] + self.cd_lights + [self.big_sh, self.big]:
                cv.tag_raise(it)
        else:
            for it in [self.cd_panel, self.big, self.big_sh] + self.cd_lights:
                cv.itemconfigure(it, state="hidden")
        if self.unfocused and self.phase in ("count", "race"):
            self.msg = ("Click the track to take the wheel", self.t, 0.2)
        if self.msg and self.t - self.msg[1] < self.msg[2]:
            cv.itemconfigure(self.ban, text=self.msg[0], state="normal")
            cv.itemconfigure(self.ban_sh, text=self.msg[0], state="normal")
            cv.tag_raise(self.ban_sh)
            cv.tag_raise(self.ban)
        else:
            cv.itemconfigure(self.ban, state="hidden")
            cv.itemconfigure(self.ban_sh, state="hidden")
        for it in self.res:
            cv.tag_raise(it)
        if self.cover is not None and self.reveal < 1.0:
            cv.tag_raise(self.cover)

    def draw_parts_hq(self):
        cv = self.cv
        fx = self.fxims
        for i, item in enumerate(self.pool):
            if i < len(self.parts):
                f = self.parts[i]
                u = f[5] / f[6]
                k = self.k
                if f[0] == "smoke":
                    r = f[7] * (1 + 2.4 * u) / k
                    bank, al = fx["smoke"], min(3, int(u * 4.2))
                elif f[0] == "dirt":
                    r = f[7] * (1 + 1.2 * u) / k
                    bank, al = fx["dirt"], min(2, int(u * 3.2))
                else:
                    r = f[7] * (1 - 0.5 * u)
                    bank, al = fx["spark"], 0 if u < 0.5 else 1
                row = min(bank, key=lambda b: abs(b[0][0] - r))
                cv.itemconfigure(item, image=row[al][1], state="normal")
                cv.coords(item, f[1], f[2])
                cv.tag_raise(item)
            else:
                cv.itemconfigure(item, state="hidden")

    def tick(self):
        if self.closed:
            return
        now = time.perf_counter()
        dt = clamp(now - self.last, 0.001, 0.05)
        self.last = now
        self.update(dt)
        self.draw()

    def loop(self):
        if self.closed:
            return
        try:
            self.tick()
        finally:
            if not self.closed:
                self.after = self.win.after(15, self.loop)
