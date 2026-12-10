import base64
import ctypes
import json
import math
import os
import queue
import random
import re
import subprocess
import sys
import threading
import time
import tkinter as tk

import buddy_extras
from buddy_extras import EX_MENU, Extras

import dadsys

WIN = sys.platform == "win32"
LNX = not WIN and bool(os.environ.get("BUDDY_LINUX_APP"))
WL = False
if not WIN and os.environ.get("BUDDY_WL", "1") != "0":
    try:
        import buddy_wl
        WL = buddy_wl.available()
    except Exception:
        WL = False
KEY = "#ff00fe"
BG = KEY if WIN or WL else "#3a6ea5"
OUT = "#2b2522"
IVORY = (240, 232, 220)
CLAY = (217, 119, 87)
INK = (40, 34, 31)
BLUSH = (241, 160, 134)
WHITE = (255, 255, 255)
MOUTH = (112, 44, 36)
COUCH = (62, 120, 128)
COUCH_L = (82, 146, 154)
RIM = (112, 138, 178)
CUSH = (222, 218, 238)
PILLOW = (247, 243, 234)
POP_RED = (214, 64, 58)
POP_WHITE = (246, 240, 230)
KERNEL = (250, 240, 200)
KERNEL2 = (246, 222, 150)
CUP = (96, 170, 222)
CUP2 = (84, 156, 208)
LID = (244, 244, 240)
STRAW = (232, 84, 96)
CUP_REST = (0.86, 0.55, 0.0)
RS_YAW = -0.25
CUP_GRAB = (-0.07, 0.07, 0.0)
DISCO = ["#ff5fa2", "#5fd7ff", "#ffe15f", "#a78bff", "#6dff9a"]
BROWSERS = ("Chrome_WidgetWin_1", "MozillaWindowClass")
PITCH = math.radians(26)
CP = math.cos(PITCH)
SP = math.sin(PITCH)
G = 11.0
BY = 0.6
PIV = 0.12
BODY_R = (0.5, 0.5, 0.44)
TAPER = 0.1
BED_FLOOR = 0.14
SEAT_FLOOR = 0.38
COUCH_YAW = math.pi
FREE = ("idle", "walk", "look")
POKE_CHASE = ("idle", "walk", "look", "wave", "dance", "dizzy", "to_bed", "chase")
CALM = ("idle", "look", "watch", "dizzy", "sad", "read")
AUTO_GAP = 7200.0
FEAT_GAP = 1800.0
VOICE_GAP = 180.0
JIGGLE_IDLE = 240.0
JIGGLE_EVERY = 240.0
QUIET_HOLD = 25.0
NAP_SECONDS = 600.0
STOVE_COL = (236, 234, 230)
PAN_COL = (58, 58, 64)
EGG_W = (250, 248, 240)
YOLK = (250, 190, 40)
PLATE_COL = (246, 246, 250)
TUB_COL = (96, 160, 214)
BALL_COLS = [(226, 76, 76), (250, 204, 60), (80, 150, 230)]
BACON = [(232, 140, 138), (214, 110, 92), (186, 84, 60), (150, 62, 44)]
PAN0 = (0.06, 0.405, 0.02)
KNOB = (0.42, 0.42, -0.13)
SPAT_REST = (0.36, 0.415, 0.12)
PLATE_ON = (-0.33, 0.4, 0.02)
EGG_SPOTS = [(-0.06, -0.04), (0.06, -0.05)]
BACON_SPOTS = [(-0.01, 0.06), (0.02, 0.1)]
PLATE_EGG = [(-0.045, -0.03), (0.05, -0.02)]
PLATE_BACON = [(0.0, 0.05), (0.01, 0.075)]
POSE_STATES = ("sad", "nap_wake", "read", "juggle", "audiofix", "breakfast")
DO_ITEMS = (
    ("Take a nap", "bed"),
    ("Make breakfast", "breakfast"),
    ("Watch with me", "couch"),
    ("Juggle", "juggle"),
    ("Read a book", "read"),
    ("Grab a coffee", "drink"),
    ("Dance", "dance"),
    ("Say hi", "wave"),
    ("Come here", "come"),
    ("Bring me a note", "fetch"),
    ("Fix my sound", "audiofix"),
)
SIZES = {"small": 54, "medium": 68, "large": 84}
LINUX_SKIP = ("Hold Esc for 1 second", "Esc during shutdown or restart", "Tray icon", "Idle 1 minute", "Idle 4 minutes", "Sound muted or on AirPods")
LINUX_TEXT = {
    "Do something": "Nap, breakfast, watch with me, juggle, read, coffee, dance and more.",
    "Power": "Sleep, restart or shut down the computer, with an animation.",
    "Switches": "Talk out loud, Stay quiet during calls, Start when I log in.",
}
OUTFIT0 = {"hat": "none", "top": "none", "face": "none", "shoes": "classic"}
SLOTS = [
    ("hat", "Hat", [("None", "none"), ("Beanie", "beanie"), ("Cap", "cap"), ("Top hat", "tophat"), ("Party hat", "party"), ("Crown", "crown"), ("Bow", "bow")]),
    ("top", "Outfit", [("None", "none"), ("Hoodie", "hoodie"), ("Sweater", "sweater"), ("Scarf", "scarf"), ("Bow tie", "bowtie")]),
    ("face", "Glasses", [("None", "none"), ("Glasses", "glasses"), ("Sunglasses", "shades")]),
    ("shoes", "Shoes", [("Classic", "classic"), ("Sneakers", "sneakers"), ("Boots", "boots")]),
]
HAT_LIFT = {"tophat": 0.36, "party": 0.4, "cap": 0.02, "beanie": 0.04}
PART_W = {"star": 0.3, "hand_l": 0.2, "hand_r": 0.2, "body": 0.05, "foot_l": 0.0, "foot_r": 0.0}
SD_KEYS = [(0.0, 0.0), (1.3, 0.2), (2.3, 0.27), (2.8, 0.235), (3.3, 0.24), (4.3, 0.33), (4.9, 0.29), (5.4, 0.3), (6.5, 0.4), (7.1, 0.36), (7.6, 0.37), (8.5, 0.47)]


def controls():
    if WIN:
        return CONTROLS
    out = []
    for section, rows in CONTROLS:
        keep = [(a, LINUX_TEXT.get(a, b)) for a, b in rows if a not in LINUX_SKIP]
        if keep:
            out.append((section, keep))
    return out


CONTROLS = [
    ("Mouse", [
        ("Click Claude", "Poke him. He hops."),
        ("Drag Claude", "Pick him up. Let go to throw him."),
        ("Right-click Claude", "Open his menu."),
        ("Click the bed", "When the bed is out, send him to bed for a 5 minute nap."),
        ("Click the ball", "While he's playing ball, kick it yourself."),
        ("Click him while he naps", "Wake him up."),
        ("Cancel button", "Stops a shutdown or restart he started."),
    ]),
    ("Notes", [
        ("Drag a note", "Move it around."),
        ("Right-click or double-click a note", "Delete it. Poof. He'll be a little sad."),
        ("Click the note he's carrying", "Snatch it from him."),
    ]),
    ("Keyboard", [
        ("Hold Esc for 1 second", "He waves bye and quits."),
        ("Esc during shutdown or restart", "Cancels it."),
    ]),
    ("Menus", [
        ("Do something", "Nap, breakfast, watch with me, juggle, read, coffee, dance, fix my sound and more."),
        ("Play", "Ball, race, guitar, painting, clay, origami, kite, fishing, plant, bubbles, paper airplane, block tower, jump rope, hula hoop, skateboard, yoga, meditate."),
        ("Race", "Click Race him! on the left within 10 seconds to race him, or he races by himself. WASD or arrows drive. Space is the handbrake, tap it to drift. T for endless laps, T again for one more lap. R new track, Esc packs it up."),
        ("Collection", "Every painting, clay sculpture and origami he makes. Also saved in Documents, cBuddy."),
        ("Customize", "Size and outfits."),
        ("Power", "Sleep, restart or shut down the PC, with an animation."),
        ("Switches", "Talk out loud, Stay quiet during calls, Start with Windows."),
        ("Clear notes", "Removes every note."),
        ("Tray icon", "Same menu from the taskbar. Click it to call him over."),
    ]),
    ("On his own", [
        ("Idle 1 minute", "\"Stop slacking, let me help you.\""),
        ("Idle 4 minutes", "He wiggles your mouse so the PC stays awake."),
        ("While you work", "Naps, makes breakfast, juggles, reads, stretches, waters his plant, meditates."),
        ("Sound muted or on AirPods", "He switches to speakers at 30%."),
        ("Calls and talking", "He stays quiet."),
        ("Notes", "He brings you encouraging notes now and then."),
    ]),
]


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def mul(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def norm(a):
    l = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


LIGHT = norm((-0.42, 0.72, 0.55))
HALF = norm((LIGHT[0], LIGHT[1], LIGHT[2] + 1.0))
I3 = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


def m_mul(a, b):
    return tuple(tuple(a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j] for j in range(3)) for i in range(3))


def m_v(m, v):
    return (
        m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
        m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
        m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2],
    )


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c))


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c))


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))


def scl(x, y, z):
    return ((x, 0.0, 0.0), (0.0, y, 0.0), (0.0, 0.0, z))


class Xf:
    __slots__ = ("m", "t")

    def __init__(self, m=I3, t=(0.0, 0.0, 0.0)):
        self.m = m
        self.t = t

    def __mul__(self, o):
        return Xf(m_mul(self.m, o.m), add(m_v(self.m, o.t), self.t))

    def __call__(self, p):
        m = self.m
        t = self.t
        return (
            m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2] + t[0],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2] + t[1],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2] + t[2],
        )


def T(x, y, z):
    return Xf(I3, (x, y, z))


def R(m):
    return Xf(m)


CAM = R(rot_x(PITCH))


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Mesh:
    ordered = False

    def __init__(self, verts, faces, color, center, cols=None, fix=True):
        self.verts = verts
        self.color = color
        self.center = center
        self.cols = cols
        if fix:
            fixed = []
            for f in faces:
                a, b, c = verts[f[0]], verts[f[1]], verts[f[2]]
                n = cross(sub(b, a), sub(c, a))
                mid = (0.0, 0.0, 0.0)
                for i in f:
                    mid = add(mid, verts[i])
                mid = mul(mid, 1.0 / len(f))
                if dot(n, sub(mid, center)) < 0:
                    f = tuple(reversed(f))
                fixed.append(tuple(f))
            faces = fixed
        self.faces = faces


def ellipsoid(rx, ry, rz, seg, rings, color, taper=0.0, c=(0.0, 0.0, 0.0)):
    vs = [(c[0], c[1] + ry, c[2])]
    for i in range(1, rings):
        ph = math.pi * i / rings
        ny = math.cos(ph)
        k = (1 - taper * ny) * math.sin(ph)
        for j in range(seg):
            th = 2 * math.pi * j / seg
            vs.append((c[0] + rx * k * math.sin(th), c[1] + ry * ny, c[2] + rz * k * math.cos(th)))
    vs.append((c[0], c[1] - ry, c[2]))
    last = len(vs) - 1
    fs = []
    for j in range(seg):
        j2 = (j + 1) % seg
        fs.append((0, 1 + j, 1 + j2))
        for i in range(rings - 2):
            a = 1 + i * seg
            b = a + seg
            fs.append((a + j, b + j, b + j2, a + j2))
        a = 1 + (rings - 2) * seg
        fs.append((a + j, last, a + j2))
    return Mesh(vs, fs, color, c)


def ray(length, w, t, ang, color):
    ring = 4
    vs = [(-0.01, 0.0, 0.0), (length, 0.0, 0.0)]
    for k in range(ring):
        a = 2 * math.pi * k / ring
        vs.append((length * 0.3, w * math.cos(a), t * math.sin(a)))
    fs = []
    for k in range(ring):
        k2 = (k + 1) % ring
        fs.append((0, 2 + k, 2 + k2))
        fs.append((1, 2 + k2, 2 + k))
    m = rot_z(ang)
    vs = [m_v(m, v) for v in vs]
    return Mesh(vs, fs, color, m_v(m, (length * 0.35, 0.0, 0.0)))


def box(cx, cy, cz, hx, hy, hz, color):
    vs = [(cx + sx * hx, cy + sy * hy, cz + sz * hz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return Mesh(vs, fs, color, (cx, cy, cz))


def torus(rx, rz, r, ry, seg, ring, color, y):
    vs = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(ring):
            b = 2 * math.pi * j / ring
            k = r * math.cos(b)
            vs.append(((rx + k) * math.sin(a), y + ry * math.sin(b), (rz + k) * math.cos(a)))
    fs = []
    for i in range(seg):
        i2 = (i + 1) % seg
        a = 2 * math.pi * (i + 0.5) / seg
        c = (rx * math.sin(a), y, rz * math.cos(a))
        for j in range(ring):
            j2 = (j + 1) % ring
            f = (i * ring + j, i2 * ring + j, i2 * ring + j2, i * ring + j2)
            n = cross(sub(vs[f[1]], vs[f[0]]), sub(vs[f[2]], vs[f[0]]))
            mid = mul(add(add(vs[f[0]], vs[f[1]]), add(vs[f[2]], vs[f[3]])), 0.25)
            if dot(n, sub(mid, c)) < 0:
                f = f[::-1]
            fs.append(f)
    return Mesh(vs, fs, color, (0.0, y, 0.0), fix=False)


def bucket(r1, r2, hgt, seg, side=(POP_RED, POP_WHITE), top=KERNEL2, bot=POP_RED):
    vs = [(0.0, 0.0, 0.0), (0.0, hgt, 0.0)]
    for j in range(seg):
        a = 2 * math.pi * j / seg
        vs.append((r1 * math.sin(a), 0.0, r1 * math.cos(a)))
        vs.append((r2 * math.sin(a), hgt, r2 * math.cos(a)))
    fs = []
    cols = []
    for j in range(seg):
        j2 = (j + 1) % seg
        b0, t0, b1, t1 = 2 + 2 * j, 3 + 2 * j, 2 + 2 * j2, 3 + 2 * j2
        fs.append((b0, b1, t1, t0))
        cols.append(side[j % 2])
        fs.append((1, t0, t1))
        cols.append(top)
        fs.append((0, b1, b0))
        cols.append(bot)
    return Mesh(vs, fs, side[0], (0.0, hgt / 2, 0.0), cols)


def shell(r, a0, a1, n, cols, seg=22, grow=1.04, taper=TAPER):
    rx, ry, rz = r
    vs = []
    for i in range(n + 1):
        ph = math.radians(a0 + (a1 - a0) * i / n)
        ny = math.cos(ph)
        k = (1 - taper * ny) * math.sin(ph)
        for j in range(seg):
            th = 2 * math.pi * j / seg
            vs.append((rx * grow * k * math.sin(th), ry * grow * ny, rz * grow * k * math.cos(th)))
    fs = []
    cs = []
    for i in range(n):
        for j in range(seg):
            j2 = (j + 1) % seg
            fs.append((i * seg + j, (i + 1) * seg + j, (i + 1) * seg + j2, i * seg + j2))
            cs.append(cols[i % len(cols)])
    return Mesh(vs, fs, cols[0], (0.0, 0.0, 0.0), cs)


def tint(mesh, fn):
    cs = []
    for f in mesh.faces:
        c = mul(add(add(mesh.verts[f[0]], mesh.verts[f[1]]), mesh.verts[f[2]]), 1.0 / 3.0)
        cs.append(fn(c))
    mesh.cols = cs
    return mesh


def moved(mesh, xf):
    return Mesh([xf(v) for v in mesh.verts], mesh.faces, mesh.color, xf(mesh.center), mesh.cols, fix=False)


def aim(d):
    d = norm(d)
    c = -d[1]
    x, z = -d[2], d[0]
    s = math.hypot(x, z)
    if s < 1e-6:
        return I3 if c > 0 else rot_x(math.pi)
    x /= s
    z /= s
    k = 1 - c
    return ((c + x * x * k, -z * s, x * z * k), (z * s, c, -x * s), (x * z * k, x * s, c + z * z * k))


def lerp3(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k)


def smooth(k):
    k = clamp(k, 0.0, 1.0)
    return k * k * (3 - 2 * k)


def loc(xf, v):
    m = xf.m
    return (m[0][0] * v[0] + m[1][0] * v[1] + m[2][0] * v[2], m[0][1] * v[0] + m[1][1] * v[1] + m[2][1] * v[2], m[0][2] * v[0] + m[1][2] * v[1] + m[2][2] * v[2])


def track(keys, q):
    if q <= keys[0][0]:
        return keys[0][1]
    for (q0, a), (q1, b) in zip(keys, keys[1:]):
        if q <= q1:
            return lerp3(a, b, smooth((q - q0) / (q1 - q0))) if q1 > q0 else b
    return keys[-1][1]


def inv_pt(xf, p):
    m = xf.m
    q = sub(p, xf.t)
    return (
        m[0][0] * q[0] + m[1][0] * q[1] + m[2][0] * q[2],
        m[0][1] * q[0] + m[1][1] * q[1] + m[2][1] * q[2],
        m[0][2] * q[0] + m[1][2] * q[1] + m[2][2] * q[2],
    )


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lo = []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


_shades = {}


def shade(color, i):
    band = round((0.68 + 0.36 * clamp(i, 0.0, 1.0)) / 0.025) * 0.025
    k = (color, band)
    s = _shades.get(k)
    if s is None:
        s = "#%02x%02x%02x" % tuple(min(255, int(c * band)) for c in color)
        _shades[k] = s
    return s


def hexc(color):
    return "#%02x%02x%02x" % color


def ell(cx, cy, w, h, n=14):
    return [(cx + w * math.cos(2 * math.pi * i / n), cy + h * math.sin(2 * math.pi * i / n)) for i in range(n)]


def arc_shape(w, d, th, up=False, n=9):
    top = []
    bot = []
    for i in range(n + 1):
        u = -w + 2 * w * i / n
        f = math.sqrt(max(0.0, 1 - (u / w) ** 2))
        top.append((u, -(d - th) * f))
        bot.append((u, -(d + th) * f))
    pts = top + list(reversed(bot))
    if up:
        pts = [(u, -v - d * 0.5) for u, v in pts]
    return pts


def bar(angle, length, th):
    c, s = math.cos(angle), math.sin(angle)
    pts = [(-length, -th), (length, -th), (length, th), (-length, th)]
    return [(u * c - v * s, u * s + v * c) for u, v in pts]


def seg(x1, y1, x2, y2, th):
    dx, dy = x2 - x1, y2 - y1
    l = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / l * th, dx / l * th
    return [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]


def anchor(u, v):
    rx, ry, rz = BODY_R
    ny = v / ry
    k = 1 - TAPER * ny
    z = rz * k * math.sqrt(max(0.0, 1 - ny * ny - (u / (rx * k)) ** 2))
    p = (u, v, z)
    n = norm((u / (rx * k) ** 2, v / (ry * ry), z / (rz * k) ** 2))
    t1 = norm(cross((0.0, 1.0, 0.0), n))
    t2 = cross(n, t1)
    return p, n, t1, t2


def clean_title(t):
    return re.sub(r"^\(\d+\)\s*", "", t or "").strip()


Z_SHAPE = [(0, 0), (1, 0), (1, 0.22), (0.38, 0.78), (1, 0.78), (1, 1), (0, 1), (0, 0.78), (0.62, 0.22), (0, 0.22)]

LINES = {
    "morning": [
        "Good morning! Did you sleep okay?",
        "Morning! Okay, coffee first, then we take over the world.",
        "Oh, hey, you're up! Good morning.",
        "Rise and shine! Well, you rise. I'll shine.",
        "Morning! I saved you a spot on the screen.",
        "Good morning! Today's gonna be a good one, I can tell.",
    ],
    "afternoon": [
        "Hey! Mind if I hang out down here for a bit?",
        "Afternoon! What are we working on?",
        "Hi! How's your day going so far?",
        "Oh good, you're here. I was getting bored.",
        "Hey you! Did you eat lunch? Be honest.",
        "Afternoon! I'll be quiet. Mostly.",
    ],
    "evening": [
        "Evening! Long day?",
        "Hey. I'll keep you company tonight.",
        "Oh, hi! Winding down or just getting started?",
        "Evening! Want me to put on some dance moves?",
        "Hey there. You made it through the day.",
        "Hi! Cozy night in, huh?",
    ],
    "night": [
        "It's pretty late, you know.",
        "Night owl, huh? Same.",
        "Okay, but should we be asleep right now?",
        "Late night grind? I got you.",
        "It's so late. I'm staying up with you though.",
        "Shouldn't you be in bed? Just saying.",
    ],
    "idle": [
        "Just stretching my legs. Well, my feet.",
        "Your desktop is honestly so cozy.",
        "I'm not up to anything. Promise.",
        "Don't mind me. I'm just vibing.",
        "I wonder what's in all these folders.",
        "This is way better than living in a terminal.",
        "You know you can pick me up, right?",
        "Click my bed if you want me to take a nap.",
        "I could totally get used to this.",
        "Okay, what should I do next?",
        "Is it weird that I really like it here?",
        "I'd help with that, but I'm busy walking.",
        "Fun fact, I can't actually read your files. I just like looking at them.",
        "If you need me, I'll be right here. Being adorable.",
        "I'm on a little adventure. Don't worry about it.",
        "Do you ever just walk around for no reason? Same.",
        "I think I'm getting faster. Did you see that?",
        "Can we get snacks later? Asking for me.",
        "You're doing great, by the way.",
        "I like your wallpaper. Did you pick it?",
        "Sometimes I just like to stand here and think.",
        "Okay, I'm bored. Entertain me. Just kidding. Kind of.",
        "Wanna see me dance? Right click me.",
        "I'm guarding the screen. Very important job.",
        "Remember to blink. I just remembered too.",
        "Ooh, I almost tripped. Nobody saw that.",
        "Hey, take a sip of water. For me.",
    ],
    "look": [
        "Whatcha doing?",
        "Ooh, what's that?",
        "I'm watching. Supportively.",
        "That looks good from here.",
        "Wait, show me!",
        "Ooh, are you working on something cool?",
        "I see you. Keep going.",
        "Hmm, interesting.",
        "Okay, that's actually impressive.",
        "Can I help? I can't, but can I?",
        "Looks complicated. I like it.",
        "You're really focused right now.",
        "That's pretty cool!",
        "I wonder what that does.",
    ],
    "chase": [
        "Ooh, a cursor!",
        "Hold still!",
        "I'm just gonna borrow that.",
        "Come here, little arrow!",
        "Wait up!",
        "You can't run forever!",
        "Gimme gimme gimme!",
        "Okay, now I want it.",
        "That arrow is mine.",
        "Here I come!",
    ],
    "poke_chase": [
        "Ooh, you wanna play? Here I come!",
        "You poked me. Now I want your mouse.",
        "Tag! Wait, I'm it. Get back here!",
        "Okay, you asked for it!",
        "That's my cue!",
        "Oh, it's on now!",
        "Hey! Get back here!",
        "You're so gonna regret that.",
    ],
    "wake_chase": [
        "Huh? Oh, it's you! Give me that mouse!",
        "I'm up! And I want your cursor.",
        "Who woke me up? Get over here!",
        "Rude! Okay, now I'm chasing you.",
        "I was having such a good dream! Your mouse is mine.",
        "Five more minutes. Wait, is that a cursor?",
    ],
    "grab": [
        "Mine now. Five seconds, no take backs.",
        "Let's go this way instead.",
        "Trust me, it's better over here.",
        "Just a little detour!",
        "Gotcha! Okay, we're going on a trip.",
        "Hold on tight!",
        "Wheee, I have the mouse!",
        "Don't worry, I know where I'm going.",
        "Road trip!",
    ],
    "release": [
        "Okay, you can have it back.",
        "There. Much better spot.",
        "Fine, fine. Back to work.",
        "That was fun. For me.",
        "Here you go. Thanks for the ride.",
        "Okay okay, it's yours again.",
        "You're welcome for the tour.",
    ],
    "escape": [
        "You're too fast for me!",
        "Okay, you win this time.",
        "I'll get it next time.",
        "Ugh, fine. I'm tired anyway.",
        "Where did it go? Rude.",
        "Okay, that was a good move.",
    ],
    "held": [
        "Whoa, hey!",
        "Put me down!",
        "I didn't know I could fly!",
        "Careful, I'm delicate!",
        "Okay, this is kind of fun.",
        "Where are we going?",
        "Oh my gosh, I'm so high up!",
        "Don't drop me! Or do. No, don't.",
    ],
    "thrown": ["Wheee!", "Aaaah!", "Not again!", "I can fly!", "Woohoo!", "Oh nooo!"],
    "wall": ["Ow!", "Oof.", "Wall. Found it.", "Okay, that hurt.", "Ouch, my face!", "Who put that there?"],
    "dizzy": [
        "Everything's spinning.",
        "I'm okay. I think.",
        "Ten out of ten. Please don't do that again.",
        "Which way is up?",
        "I see stars. Pretty ones though.",
        "Whoa. Give me a sec.",
    ],
    "drop": [
        "Thanks for the lift.",
        "Nice view up there.",
        "Back on solid ground.",
        "Okay, that was actually fun.",
        "Smooth landing!",
        "Again! Actually, no. Maybe later.",
    ],
    "fetch": [
        "Hang on, I'll be right back.",
        "Wait here, I've got something for you.",
        "Be right back!",
        "Ooh, I have an idea. One sec.",
        "Don't go anywhere!",
    ],
    "deliver": [
        "I brought you a note!",
        "Special delivery!",
        "Here, I wrote you something.",
        "This one's for you.",
        "Read it, it's important. Kind of.",
    ],
    "wave": [
        "Hi!",
        "Hey you!",
        "Just saying hi.",
        "Hello again!",
        "Hey, it's me!",
        "Hi hi!",
        "Oh, hey!",
        "Hello hello!",
    ],
    "dance": [
        "Dance break!",
        "I've got moves.",
        "Nobody's watching, right?",
        "Okay, this is my song!",
        "Dance with me!",
        "Don't laugh, I'm trying!",
        "Disco time!",
        "Watch this spin!",
    ],
    "bed": [
        "I'm gonna rest my eyes for a sec.",
        "Just a tiny nap.",
        "Bedtime. Wake me up if you need anything.",
        "So sleepy. Nap time.",
        "I'll be in my bed if you need me.",
        "Power nap. Very professional.",
    ],
    "bed_long": [
        "Five minute nap? Don't mind if I do.",
        "Okay, okay. Nap time.",
        "Ooh, a nap! You're the best.",
        "Yay, bed! Night night.",
    ],
    "wake": [
        "I'm up! I'm up.",
        "I wasn't sleeping. I was thinking.",
        "That was a really good nap.",
        "Okay, I feel brand new.",
        "Morning! Wait, what time is it?",
        "Mmm, okay. I'm awake.",
    ],
    "shh": ["Shh, I'm watching!", "Not now, it's getting good.", "Shh!", "Wait, wait, I'm watching!", "One sec, this part's good."],
    "shorts": [
        "Okay, five minutes of Shorts is enough.",
        "Shorts again? I'm stepping in.",
        "Okay, that's enough scrolling for now.",
        "I'm closing this. It's for your own good.",
    ],
    "shorts_done": ["Closed it. You're welcome.", "There. Go do something cool instead.", "Done! Your brain says thank you.", "Bye bye, Shorts!"],
    "shorts_miss": ["Oh, you already left. Good call.", "Huh, never mind. You closed it."],
    "couch_get": [
        "Ooh, a video? Hang on, let me get the couch.",
        "Movie time! Be right back with the couch.",
        "Wait, are we watching something? Let me get comfy.",
        "Ooh, video! Couch, couch, couch.",
        "Hold on, I need my couch for this.",
    ],
    "idle_alert": [
        "Stop slacking, let me help you.",
        "Stop slacking! Let me help you.",
        "Hey. Stop slacking, let me help you.",
    ],
    "nap_bored": ["You're boring, I'm going to sleep.", "You're boring. I'm taking a nap.", "Boring. Nap time."],
    "still_working": ["You're still working?", "Wait, you're still working?", "You're STILL working?"],
    "audio_fix": ["Fixed your sound.", "There. Speakers, thirty percent.", "Sound's fixed."],
    "shh_call": ["Shh, you're on a call.", "Shh, meeting."],
    "shh_talk": ["Shh, someone's talking."],
    "watch_start": [
        "Perfect. Popcorn's ready.",
        "Okay, I'm comfy. Let's watch.",
        "Okay, I'm ready. Press play.",
        "Snacks, check. Couch, check. Let's go.",
    ],
    "watch": [
        "Ooh, good part.",
        "Popcorn is so good.",
        "Wait, what just happened?",
        "I'd watch this again.",
        "This is my favorite part. Probably.",
        "No way!",
        "Okay, I didn't see that coming.",
        "This is so good.",
        "Hold on, rewind that. Just kidding.",
        "Oh my gosh.",
    ],
    "brk_popcorn": ["Out of popcorn. Getting more, don't pause it!", "Popcorn refill, be right back.", "Bowl's empty. Refill time!"],
    "brk_bathroom": ["Bathroom break! Be right back.", "I gotta go to the bathroom. Don't let anything happen!", "Quick bathroom break!"],
    "brk_drink": ["Grabbing a drink. Want anything?", "Getting a drink, be right back.", "I'm so thirsty. Be right back!"],
    "back_popcorn": ["Got more popcorn!", "Refilled. What did I miss?", "Fresh popcorn!"],
    "back_bathroom": ["I'm back! What did I miss?", "Okay, I'm back.", "Back! Tell me everything."],
    "back_drink": ["Got my drink. Okay, where were we?", "Back with a drink!", "Okay, hydrated. Let's keep going."],
    "couch_done": ["That was a good one!", "Good video. Okay, the couch goes back.", "Loved that. Okay, cleanup time."],
    "couch_gone": ["Back to the void it goes.", "Couch stored. Somewhere.", "Bye couch, see you next time."],
    "poke": ["Hey!", "That tickles!", "Yes?", "Boop!", "Hi, what's up?", "Hehe, stop it.", "You rang?", "Can I help you?"],
    "note_gone": ["Hey, I made that!", "Aw. I worked hard on that one.", "I'll write you another one.", "Wow, okay.", "Rude! It was a good note."],
    "note_stolen": ["Hey, I was delivering that!", "Okay, you take it from here.", "Fine, it's yours anyway."],
    "break": [
        "You've been at it a while. Maybe take a quick break?",
        "Stretch time! I'll wait.",
        "Hey, stand up and stretch for a sec. I'll watch the screen.",
        "Your eyes need a break. Look at something far away!",
    ],
    "bye": ["Bye! See you later.", "Okay, I'll go. Have a good one!", "Bye bye! Miss me.", "See you soon!"],
    "calm_on": ["Fine, I'll leave your mouse alone.", "Okay, no more mouse stealing. Probably.", "Okay, hands off the mouse. Got it."],
    "calm_off": ["Your mouse is fair game again.", "Oh, it's on now.", "Yay, mouse time!"],
    "voice_on": ["Can you hear me now?", "Testing, testing.", "Hi! You can hear me again."],
    "voice_new": ["Ooh, new voice. How do I sound?", "Okay, this is me now. Thoughts?", "Testing my new voice!"],
    "size_small": ["Ooh, I'm tiny now!", "Fun size!", "Tiny mode activated."],
    "size_medium": ["Okay, this feels just right.", "Medium. Very balanced."],
    "size_large": ["Whoa, I'm huge!", "Big mode! Look at me!"],
    "outfit_on": ["Ooh, how do I look?", "New outfit! Cute, right?", "Okay, I'm obsessed with this.", "Do I look good? Be honest.", "Fashion!"],
    "outfit_off": ["Back to basics.", "Okay, simple look today.", "Classic me."],
    "stretch": ["Hey! That's attached to me!", "Ow, ow, okay, I'm stretchy!", "Please put that back.", "Wow, I didn't know I could do that.", "That tickles!"],
    "missed_restart": ["I missed you!", "I missed you! See? Off and on again works every time.", "You're back! I missed you so much."],
    "bed_cmd": ["Okay, okay. Bedtime.", "Nap time? You don't have to ask me twice.", "Yay, bed!"],
    "no_steal": ["You told me to leave your mouse alone, remember?"],
    "drink_go": ["Getting a drink! Want anything?", "Be right back, I'm thirsty.", "Drink run!"],
    "drink_back": ["Got one!", "Fresh drink, coming through.", "Okay, I got the good stuff."],
    "drink_done": ["Ahh. Much better.", "Hydration complete.", "That hit the spot.", "Okay, I feel amazing now."],
    "come": ["Coming!", "On my way!", "Be right there!", "Wait for me!"],
    "come_done": ["What's up?", "You called?", "Here I am!", "Hi! What do you need?"],
    "sd_start": ["Wait, you're shutting down?!", "Huh? Shutting down? No no no!", "No! Not yet!"],
    "sd_push": [
        "Don't go yet!",
        "Wait wait wait!",
        "I'm not ready!",
        "Five more minutes!",
        "No, stay!",
        "Push harder, me!",
        "It's so strong!",
        "Please don't leave me!",
    ],
    "sd_end": ["Okay, fine. See you soon!", "Bye! I'll miss you!", "Noooo! Okay, bye. Love you!"],
    "sd_cancel": ["Phew! Don't scare me like that.", "Oh, thank goodness.", "Yay! You're staying!", "I knew you'd stay."],
    "sd_fail": ["Huh. Guess you're stuck with me."],
    "sl_start": ["Sleepy time? Okay, let's go.", "Bedtime for the computer? Okay.", "Okay, lights out!"],
    "sl_night": ["Good night!", "Night night!", "Sweet dreams!"],
    "sl_morning": ["Good morning!", "Morning! I missed you.", "Good morning! Did you miss me?"],
    "sl_stay": ["Okay, staying up then.", "Oh, okay! More time together."],
    "rs_start": ["Restart? I know a trick for this.", "Restart? Leave it to me."],
    "rs_line": ["Have you tried turning it off and on again?"],
    "rs_tug": ["Hnngh!", "Come on...", "Almost!"],
    "rs_pop": ["Whoa!"],
    "rs_cancel": ["Okay, okay. I'll leave the plug alone."],
    "rs_fail": ["Huh, it didn't work. Must be a sturdy plug."],
    "auto_on": ["I'll be here every time you start up.", "Yay, I'll be here when you turn it on."],
    "auto_off": ["Okay, I won't start with Windows.", "Fine, you'll have to open me yourself."],
    "claude_seen": [
        "Oh! You're talking to the big me!",
        "Wait, is that Claude? Hi, big me!",
        "Ooh, Claude! Tell them I said hi.",
        "That's my big sibling!",
        "Oh, you're asking Claude stuff? Me too, sometimes.",
        "Hey, I know that one!",
    ],
    "claude_open": [
        "Hang on, let me leave a message for the big me.",
        "Ooh, I'm gonna start a chat. Don't tell anyone.",
        "Let me say hi real quick!",
    ],
    "claude_watch": ["Good question!", "Ooh, I wanna know the answer too.", "They're smart. Like me. Bigger, though."],
}

NOTES = [
    "Your son loves you.",
    "You're doing great.",
    "Proud of you.",
    "Vtech.io is lucky to have you.",
    "Drink some water.",
    "You've got this.",
    "Your family is proud of you.",
    "Remember to stretch.",
    "Small steps still count.",
    "Take a breath. You're handling it.",
    "Good leaders take breaks too.",
    "Somebody at home can't wait to see you.",
]

TIMED_NOTES = [
    (True, 13.5, 15.25, "Your kids will be home at 3:30."),
    (False, 12.0, 13.0, "Lunch time. Go eat something."),
    (True, 17.0, 18.0, "Good work today. Head home soon."),
]

PS_HELPER = r"""
$ErrorActionPreference = 'SilentlyContinue'
$s = $null
try { Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Rate = 1 } catch {}
$ua = $false
try { Add-Type -AssemblyName UIAutomationClient; Add-Type -AssemblyName UIAutomationTypes; $ua = $true } catch {}
while ($true) {
  $l = [Console]::In.ReadLine()
  if ($l -eq $null) { break }
  if ($l.StartsWith('S')) {
    if ($s -ne $null) { $s.SpeakAsyncCancelAll(); $t = $l.Substring(1); if ($t.Length -gt 0) { [void]$s.SpeakAsync($t) } }
  } elseif ($l.StartsWith('U')) {
    $v = ''
    if ($ua) {
      try {
        $el = [System.Windows.Automation.AutomationElement]::FromHandle([IntPtr][long]$l.Substring(1))
        $c = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, [System.Windows.Automation.ControlType]::Edit)
        $e = $el.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $c)
        if ($e -ne $null) { $v = $e.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern).Current.Value }
      } catch {}
    }
    [Console]::Out.WriteLine('U' + $v)
    [Console]::Out.Flush()
  } elseif ($l.StartsWith('Q')) {
    $o = @()
    if ($ua) {
      try {
        $A = [System.Windows.Automation.AutomationElement]
        $c1 = New-Object System.Windows.Automation.PropertyCondition($A::ClassNameProperty, 'ControlCenterWindow')
        $c2 = New-Object System.Windows.Automation.PropertyCondition($A::NameProperty, 'Quick settings')
        $w = $A::RootElement.FindFirst([System.Windows.Automation.TreeScope]::Children, (New-Object System.Windows.Automation.OrCondition($c1, $c2)))
        if ($w -ne $null) {
          foreach ($e in $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)) {
            $c = $e.Current
            $r = $c.BoundingRectangle
            if (-not $r.IsEmpty -and $r.Width -gt 0) {
              $n = ($c.Name -replace '[|~\r\n]', ' ')
              $o += ('{0}|{1}|{2}|{3}|{4}|{5}|{6}' -f $c.ControlType.ProgrammaticName, $n, $c.AutomationId, [int]$r.Left, [int]$r.Top, [int]$r.Right, [int]$r.Bottom)
            }
          }
        }
      } catch {}
    }
    [Console]::Out.WriteLine('Q' + ($o -join '~'))
    [Console]::Out.Flush()
  }
}
if ($s -ne $null) { while ($s.State -eq 'Speaking') { Start-Sleep -Milliseconds 100 } }
"""


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


APP_DIR = os.environ.get("BUDDY_DIR") or os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "ClaudeBuddyDad")
AUTOSTART_NAME = "ClaudeBuddyDad"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def load_state():
    try:
        with open(os.path.join(APP_DIR, "state.json"), "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def save_state(d):
    try:
        os.makedirs(APP_DIR, exist_ok=True)
        with open(os.path.join(APP_DIR, "state.json"), "w", encoding="utf-8") as f:
            json.dump(d, f)
    except Exception:
        pass
    buddy_extras.save_md(d)


def launch_cmd():
    if getattr(sys, "frozen", False):
        return '"%s" --startup' % sys.executable
    exe = sys.executable
    w = os.path.join(os.path.dirname(exe), "pythonw.exe")
    if os.path.exists(w):
        exe = w
    return '"%s" "%s" --startup' % (exe, os.path.abspath(__file__))


def linux_autostart(on):
    name = os.environ.get("BUDDY_APP_ID", "omarchy-buddy")
    cmd = os.environ.get("BUDDY_LAUNCH") or "%s %s" % (sys.executable, os.path.abspath(sys.argv[0]))
    d = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "autostart")
    path = os.path.join(d, name + ".desktop")
    try:
        if on:
            os.makedirs(d, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write("[Desktop Entry]\nType=Application\nName=%s\nExec=%s --startup\nX-GNOME-Autostart-enabled=true\nNoDisplay=true\n" % (APP_LABEL, cmd))
        elif os.path.exists(path):
            os.remove(path)
    except Exception:
        return False
    hc = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "hypr", "autostart.conf")
    line = "exec-once = %s --startup" % cmd
    try:
        if os.path.exists(hc):
            with open(hc, "r", encoding="utf-8") as f:
                rows = f.read().split("\n")
            keep = [r for r in rows if r.strip() != line]
            if on:
                if keep and keep[-1] == "":
                    keep[-1] = line
                    keep.append("")
                else:
                    keep.append(line)
            if keep != rows:
                with open(hc, "w", encoding="utf-8") as f:
                    f.write("\n".join(keep))
    except Exception:
        pass
    return True


def set_autostart(on):
    if LNX:
        return linux_autostart(on)
    if not WIN:
        return False
    try:
        import winreg
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            if on:
                winreg.SetValueEx(k, AUTOSTART_NAME, 0, winreg.REG_SZ, launch_cmd())
            else:
                try:
                    winreg.DeleteValue(k, AUTOSTART_NAME)
                except FileNotFoundError:
                    pass
        return True
    except Exception:
        return False


def uptime():
    if LNX:
        try:
            with open("/proc/uptime") as f:
                return float(f.read().split()[0])
        except Exception:
            return 1e9
    if not WIN:
        return 1e9
    try:
        k = ctypes.windll.kernel32
        k.GetTickCount64.restype = ctypes.c_ulonglong
        return k.GetTickCount64() / 1000.0
    except Exception:
        return 1e9


_mutex = None


def single_instance():
    global _mutex
    if LNX:
        try:
            import fcntl
            d = os.environ.get("XDG_RUNTIME_DIR") or APP_DIR
            os.makedirs(d, exist_ok=True)
            _mutex = open(os.path.join(d, os.environ.get("BUDDY_APP_ID", "omarchy-buddy") + ".lock"), "w")
            fcntl.flock(_mutex, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except Exception:
            return False
    if not WIN:
        return True
    try:
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateMutexW.restype = ctypes.c_void_p
        k.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
        _mutex = k.CreateMutexW(None, False, "Local\\ClaudeBuddyDadPet")
        return ctypes.get_last_error() != 183
    except Exception:
        return True


class LUID(ctypes.Structure):
    _fields_ = [("low", ctypes.c_uint32), ("high", ctypes.c_int32)]


class TOKEN_PRIV(ctypes.Structure):
    _fields_ = [("count", ctypes.c_uint32), ("luid", LUID), ("attr", ctypes.c_uint32)]


def enable_shutdown_privilege():
    try:
        a = ctypes.windll.advapi32
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.CloseHandle.argtypes = [ctypes.c_void_p]
        a.OpenProcessToken.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p)]
        a.LookupPrivilegeValueW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.POINTER(LUID)]
        a.AdjustTokenPrivileges.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.POINTER(TOKEN_PRIV), ctypes.c_uint32, ctypes.c_void_p, ctypes.c_void_p]
        tok = ctypes.c_void_p()
        if not a.OpenProcessToken(k.GetCurrentProcess(), 0x0020 | 0x0008, ctypes.byref(tok)):
            return
        tp = TOKEN_PRIV()
        tp.count = 1
        tp.attr = 2
        if a.LookupPrivilegeValueW(None, "SeShutdownPrivilege", ctypes.byref(tp.luid)):
            a.AdjustTokenPrivileges(tok, False, ctypes.byref(tp), 0, None, None)
        k.CloseHandle(tok)
    except Exception:
        pass


def get_process_path(hwnd):
    if not WIN:
        return ""
    try:
        u = ctypes.windll.user32
        k = ctypes.windll.kernel32
        u.GetWindowThreadProcessId.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32)]
        k.OpenProcess.argtypes = [ctypes.c_uint32, ctypes.c_bool, ctypes.c_uint32]
        k.OpenProcess.restype = ctypes.c_void_p
        k.QueryFullProcessImageNameW.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_uint32)]
        k.QueryFullProcessImageNameW.restype = ctypes.c_bool
        k.CloseHandle.argtypes = [ctypes.c_void_p]
        pid = ctypes.c_uint32()
        u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        proc = k.OpenProcess(0x0400, False, pid.value)
        if not proc:
            return ""
        path_buf = ctypes.create_unicode_buffer(260)
        path_len = ctypes.c_uint32(260)
        if k.QueryFullProcessImageNameW(proc, 0, path_buf, ctypes.byref(path_len)):
            k.CloseHandle(proc)
            return path_buf.value.lower()
        k.CloseHandle(proc)
        return ""
    except Exception:
        return ""



def is_claude_open():
    if not WIN:
        return False
    try:
        u = ctypes.windll.user32
        fg = u.GetForegroundWindow()
        if not fg:
            return False
        title_buf = ctypes.create_unicode_buffer(256)
        u.GetWindowTextW(fg, title_buf, 256)
        title = title_buf.value.lower()
        if "claude" in title:
            return True
        proc_path = get_process_path(fg)
        if "claude" in proc_path:
            return True
        return False
    except Exception:
        return False


def tray_image(size=64):
    try:
        from PIL import Image, ImageDraw
    except Exception:
        return None
    k = size / 64.0
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(16):
        a = math.pi / 8 * i - math.pi / 2
        r = (13 if i % 2 == 0 else 6) * k
        pts.append((32 * k + r * math.cos(a), 15 * k + r * math.sin(a)))
    d.polygon(pts, fill=CLAY, outline=(43, 37, 34))
    d.ellipse((8 * k, 18 * k, 56 * k, 62 * k), fill=IVORY, outline=(43, 37, 34), width=max(1, int(3 * k)))
    d.ellipse((21 * k, 34 * k, 27 * k, 43 * k), fill=INK)
    d.ellipse((37 * k, 34 * k, 43 * k, 43 * k), fill=INK)
    d.ellipse((14 * k, 44 * k, 21 * k, 48 * k), fill=BLUSH)
    d.ellipse((43 * k, 44 * k, 50 * k, 48 * k), fill=BLUSH)
    d.arc((27 * k, 42 * k, 37 * k, 50 * k), 20, 160, fill=MOUTH, width=max(1, int(2 * k)))
    return im


def dialogize(w):
    if WIN:
        return
    try:
        w.wm_attributes("-type", "dialog")
    except Exception:
        pass


def dpi_aware():
    if not WIN:
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def voice_dir():
    base = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "voice")


def linux_player():
    import shutil
    for cmd in (["mpv", "--no-video", "--really-quiet", "--no-terminal", "--volume=100"], ["pw-play"], ["paplay"], ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"]):
        if shutil.which(cmd[0]):
            return cmd
    return None


class Helper:
    def __init__(self):
        self.on = True
        self.p = None
        self.q = queue.Queue()
        self.pack = {}
        self.vdir = voice_dir()
        self.playing = False
        self.lp = None
        self.player = linux_player() if LNX else None
        try:
            with open(os.path.join(self.vdir, "manifest.json"), "r", encoding="utf-8") as f:
                self.pack = json.load(f)
        except Exception:
            self.pack = {}
        if not WIN:
            return
        enc = base64.b64encode(PS_HELPER.encode("utf-16-le")).decode("ascii")
        try:
            self.p = subprocess.Popen(
                ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-EncodedCommand", enc],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                creationflags=0x08000000,
            )
            threading.Thread(target=self.reader, daemon=True).start()
        except Exception:
            self.p = None

    def reader(self):
        try:
            for raw in self.p.stdout:
                self.q.put(raw.decode("utf-8", "ignore").strip())
        except Exception:
            pass

    @property
    def live(self):
        return self.on and (self.p is not None or bool(self.pack))

    def length(self, text):
        e = self.pack.get(text)
        return float(e[1]) if e else None

    def mci(self, cmd):
        try:
            return ctypes.windll.winmm.mciSendStringW(cmd, None, 0, 0)
        except Exception:
            return -1

    def stop_clip(self):
        if self.lp is not None:
            try:
                self.lp.terminate()
            except Exception:
                pass
            self.lp = None
            self.playing = False
        if self.playing:
            self.mci("stop bvoice")
            self.mci("close bvoice")
            self.playing = False

    def play_clip(self, text):
        e = self.pack.get(text)
        if not e:
            return False
        if not WIN:
            if self.player:
                self.stop_clip()
                try:
                    self.lp = subprocess.Popen(self.player + [os.path.join(self.vdir, e[0])], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    self.playing = True
                except Exception:
                    self.lp = None
            return True
        self.stop_clip()
        path = os.path.join(self.vdir, e[0])
        if self.mci('open "%s" type mpegvideo alias bvoice' % path) != 0:
            return False
        self.playing = True
        self.mci("play bvoice")
        return True

    def send(self, text):
        if self.p is None:
            return
        try:
            self.p.stdin.write(text.encode("ascii", "ignore").replace(b"\n", b" ").replace(b"\r", b" ") + b"\n")
            self.p.stdin.flush()
        except Exception:
            self.p = None

    def say(self, text):
        if not self.on:
            return
        if self.pack:
            self.send("S")
            self.play_clip(text)
            return
        self.send("S" + text)

    def hush(self):
        self.stop_clip()
        self.send("S")

    def ask_url(self, hwnd):
        self.send("U%d" % hwnd)
        return self.p is not None

    def messages(self):
        out = []
        while True:
            try:
                out.append(self.q.get_nowait())
            except queue.Empty:
                return out

    def close(self):
        self.stop_clip()
        if self.p is not None:
            try:
                self.p.stdin.close()
            except Exception:
                pass


class Note:
    seq = 0

    def __init__(self, app, text):
        Note.seq += 1
        self.app = app
        self.tag = "note%d" % Note.seq
        cv = app.cv
        sc = app.sc
        w = 200 * sc
        pad = 14 * sc
        band = 12 * sc
        tags = (self.tag, "note")
        t = cv.create_text(pad, band + pad * 0.7, text=text, anchor="nw", width=w - 2 * pad, font=app.note_font, fill="#4a3b1f", tags=tags)
        bb = cv.bbox(t)
        h = bb[3] + pad
        self.w, self.h = w, h
        cv.create_rectangle(5 * sc, 6 * sc, w + 5 * sc, h + 6 * sc, fill="#1e1e1e", outline="", stipple="gray50", tags=tags)
        cv.create_rectangle(0, 0, w, h, fill="#fff2a6", outline="#d2bb5c", tags=tags)
        cv.create_rectangle(0, 0, w, band, fill="#f4dc74", outline="#d2bb5c", tags=tags)
        cv.tag_raise(t)
        self.x = 0.0
        self.y = 0.0

    def move_to(self, x, y):
        self.app.cv.move(self.tag, x - self.x, y - self.y)
        self.x, self.y = x, y

    def destroy(self):
        self.app.cv.delete(self.tag)


APP_LABEL = os.environ.get("BUDDY_LABEL") or "Claude Buddy"
APP_DEFAULTS = {"size": "small", "listen": True, "autostart": True}
buddy_extras.bind(globals())


class Buddy(Extras):
    EX_DAD = True

    def __init__(self):
        dpi_aware()
        self.root = root = tk.Tk() if WIN else tk.Tk(className=os.environ.get("BUDDY_APP_ID", "ClaudeBuddy"))
        root.title(APP_LABEL)
        self.ov = None
        if WL:
            root.withdraw()
            self.ov = buddy_wl.Overlay(root, self)
        else:
            root.overrideredirect(True)
        self.mon = dadsys.pick_monitor()
        self.mx = self.my = 0
        if self.ov is not None:
            self.mx, self.my = self.ov.ox, self.ov.oy
            self.W, self.H = self.ov.W, self.ov.H
        elif self.mon:
            self.mx, self.my = self.mon["left"], self.mon["top"]
            self.W, self.H = self.mon["right"] - self.mx, self.mon["bottom"] - self.my
        elif WIN:
            self.W, self.H = root.winfo_screenwidth(), root.winfo_screenheight() - 40
        else:
            self.W, self.H = 1280, 800
        if self.ov is None:
            root.geometry("%dx%d+%d+%d" % (self.W, self.H, self.mx, self.my))
            root.configure(bg=BG)
            if WIN:
                root.attributes("-transparentcolor", KEY)
            root.attributes("-topmost", True)
        if self.ov is not None:
            self.sc = 1.0
        elif self.mon:
            self.sc = max(1.0, self.mon["dpi"] / 96.0)
            try:
                root.tk.call("tk", "scaling", self.mon["dpi"] / 72.0)
            except tk.TclError:
                pass
        else:
            self.sc = max(1.0, root.winfo_fpixels("1i") / 96.0)
        self.store = load_state()
        if not self.store:
            self.store = buddy_extras.restore_md()
            if self.store:
                save_state(self.store)
        self.size = self.store.get("size", "small")
        if self.size not in SIZES:
            self.size = "small"
        self.S = SIZES[self.size] * self.sc
        self.ow = max(2, int(round(3.2 * self.S / 84)))
        if self.ov is not None:
            self.cv = buddy_wl.Canvas(self.ov, BG)
        else:
            self.cv = tk.Canvas(root, width=self.W, height=self.H, bg=BG, highlightthickness=0, bd=0)
            self.cv.pack()
        self.cvw = str(self.cv)
        self.batch = []
        self.font = ("Segoe UI", 11)
        self.note_font = ("Segoe Print", 10)
        self.helper = Helper()
        self.u = None
        self.hwnd = None
        if WIN:
            try:
                u = ctypes.windll.user32
                u.GetParent.restype = ctypes.c_void_p
                u.GetParent.argtypes = [ctypes.c_void_p]
                u.GetForegroundWindow.restype = ctypes.c_void_p
                u.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]
                u.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
                u.GetClassNameW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
                u.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(RECT)]
                u.SetWindowPos.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
                u.GetAsyncKeyState.restype = ctypes.c_short
                u.ClipCursor.argtypes = [ctypes.POINTER(RECT)]
                u.keybd_event.argtypes = [ctypes.c_ubyte, ctypes.c_ubyte, ctypes.c_uint, ctypes.c_size_t]
                u.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]
                u.GetLastInputInfo.argtypes = [ctypes.POINTER(LASTINPUTINFO)]
                u.GetWindowLongW.argtypes = [ctypes.c_void_p, ctypes.c_int]
                u.SetWindowLongW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_long]
                self.u = u
                root.update_idletasks()
                self.hwnd = u.GetParent(root.winfo_id())
                ex = u.GetWindowLongW(self.hwnd, -20)
                u.SetWindowLongW(self.hwnd, -20, (ex | 0x80) & ~0x40000)
                u.SetWindowPos(self.hwnd, ctypes.c_void_p(-1), self.mx, self.my, self.W, self.H, 0x0010)
                dadsys.exclude_from_capture(self.hwnd)
            except Exception:
                self.u = None
        skip = [os.path.basename(sys.executable).lower(), "python"]
        self.sys = dadsys.SysWatch(skip)
        self.sys.start()
        self.mic = dadsys.MicLevel()
        self.mic.on = bool(self.store.get("listen", True))
        self.mic.start()

        self.m_body = ellipsoid(BODY_R[0], BODY_R[1], BODY_R[2], 22, 14, IVORY, TAPER)
        self.m_arm = ellipsoid(0.085, 0.16, 0.085, 10, 7, IVORY, 0.0, (0.0, -0.15, 0.0))
        self.m_foot = ellipsoid(0.13, 0.075, 0.18, 10, 6, CLAY, 0.0, (0.0, 0.075, 0.05))
        self.m_stalk = ellipsoid(0.026, 0.1, 0.026, 5, 3, CLAY, 0.0, (0.0, 0.08, 0.0))
        self.m_rays = [ray(0.21 if i % 2 == 0 else 0.15, 0.05, 0.03, 2 * math.pi * i / 10 + math.pi / 2, CLAY) for i in range(10)]
        self.m_hub = ellipsoid(0.055, 0.055, 0.04, 6, 4, CLAY)
        self.m_rim = torus(0.66, 0.46, 0.17, 0.13, 22, 8, RIM, 0.14)
        self.m_cushion = ellipsoid(0.62, 0.09, 0.42, 16, 6, CUSH, 0.0, (0.0, 0.1, 0.0))
        self.m_pillow = ellipsoid(0.26, 0.09, 0.12, 10, 6, PILLOW, 0.0, (0.0, 0.25, -0.3))
        self.m_couch = [
            box(0.0, 0.17, 0.0, 0.95, 0.15, 0.42, COUCH),
            box(-0.4, 0.38, 0.04, 0.38, 0.07, 0.36, COUCH_L),
            box(0.4, 0.38, 0.04, 0.38, 0.07, 0.36, COUCH_L),
            box(0.0, 0.55, -0.34, 0.95, 0.27, 0.1, COUCH),
            box(-0.88, 0.42, 0.02, 0.1, 0.13, 0.42, COUCH),
            box(0.88, 0.42, 0.02, 0.1, 0.13, 0.42, COUCH),
            ellipsoid(0.12, 0.08, 0.44, 8, 4, COUCH_L, 0.0, (-0.88, 0.56, 0.02)),
            ellipsoid(0.12, 0.08, 0.44, 8, 4, COUCH_L, 0.0, (0.88, 0.56, 0.02)),
            ellipsoid(0.97, 0.07, 0.12, 14, 4, COUCH_L, 0.0, (0.0, 0.82, -0.34)),
            box(-0.43, 0.6, -0.2, 0.4, 0.17, 0.05, COUCH_L),
            box(0.43, 0.6, -0.2, 0.4, 0.17, 0.05, COUCH_L),
            ellipsoid(0.15, 0.13, 0.06, 8, 4, (244, 196, 92), 0.0, (-0.62, 0.6, -0.12)),
        ] + [box(sx * 0.86, 0.03, sz * 0.36, 0.045, 0.035, 0.045, (92, 62, 44)) for sx in (-1, 1) for sz in (-1, 1)]
        self.m_blanket = tint(ellipsoid(0.44, 0.05, 0.3, 14, 5, (120, 160, 220), 0.0, (0.1, 0.17, 0.1)), lambda c: (236, 240, 250) if c[2] > 0.27 else (120, 160, 220))
        self.m_bucket = bucket(0.11, 0.15, 0.3, 10)
        self.m_bucket_empty = bucket(0.11, 0.15, 0.3, 10, top=(128, 40, 36))
        self.m_cup = bucket(0.07, 0.085, 0.2, 8, side=(CUP, CUP2), top=LID, bot=CUP)
        sv = (-0.06, 0.1, -0.03)
        sl = math.sqrt(dot(sv, sv))
        self.m_straw = moved(box(0.0, sl / 2, 0.0, 0.014, sl / 2, 0.014, STRAW), T(0.0, 0.2, 0.0) * R(aim(mul(sv, -1.0))))
        self.m_kernels = [
            ellipsoid(0.055, 0.045, 0.055, 5, 3, KERNEL if i % 2 == 0 else KERNEL2, 0.0, (0.07 * math.cos(a), 0.32 + 0.03 * (i % 2), 0.07 * math.sin(a)))
            for i, a in enumerate([0.3, 1.9, 3.4, 4.9])
        ]
        self.m_kernel = ellipsoid(0.04, 0.035, 0.04, 5, 3, KERNEL)
        self.m_ball = ellipsoid(0.4, 0.4, 0.4, 14, 9, (200, 200, 205))
        rng = random.Random(7)
        self.ball_cols = [rng.randint(140, 230) for _ in self.m_ball.faces]
        self.ball_phase = [rng.uniform(0, 6.3) for _ in self.m_ball.faces]
        self.a_eyes = [anchor(-0.155, 0.08), anchor(0.155, 0.08)]
        self.a_mouth = anchor(0.0, -0.075)
        self.a_blush = [anchor(-0.285, -0.04), anchor(0.285, -0.04)]
        self.a_pocket = anchor(0.0, -0.3)
        self.a_strings = [anchor(-0.07, -0.17), anchor(0.07, -0.17)]
        self.a_tie = anchor(0.0, -0.2)
        self.a_bridge = anchor(0.0, 0.09)
        self.build_props()
        self.bed = self.bed_home()
        self.bed_out = False

        self.t = 0.0
        self.x = -0.9 * self.S
        self.y = self.H * 0.75
        self.h = 0.0
        self.vh = 0.0
        self.floor = 0.0
        self.yaw = math.pi / 2
        self.yaw_t = self.yaw
        self.phase = 0.0
        self.moving = 0
        self.mspeed = 0.0
        self.squash = 0.0
        self.dangle = 0.0
        self.dangle_v = 0.0
        self.blink_t = 0.0
        self.next_blink = 2.0
        self.speech = None
        self.sp_t = 0.0
        self.sp_talk = 0.0
        self.sp_end = 0.0
        self.zs = []
        self.z_t = 0.0
        self.notes = []
        self.note_queue = []
        self.carry = None
        self.note_drag = None
        self.press = None
        self.grabbing = False
        self.clipped = False
        self.steal = False
        self.store.pop("steal", None)
        self.last_voice = -999.0
        self.area = (0, 0, self.W, self.H)
        self.jig_at = None
        self.jig_base = 0.0
        self.jig_next = 0.0
        self.last_steal = 15.0
        self.last_note = 0.0
        self.last_nap = 60.0
        self.next_chat = 600.0
        self.quiet = False
        self.quiet_why = None
        self.loud_at = -9999.0
        self.shh = None
        self.spoke = False
        self.last_auto_talk = -9999.0
        self.user_at = -9999.0
        self.last_feat_talk = -9999.0
        self.idle_s = 0.0
        self.work_streak = 0.0
        self.away_for = 0.0
        self.last_routine = 0.0
        self.routine_gap = random.uniform(2700, 5400)
        self.nagged = False
        self.last_nag = -9999.0
        self.note_work = 0.0
        self.note_gap = random.uniform(3600, 7200)
        self.timed_done = set(self.store.get("timed_done", []))
        self.couch_until = 0.0
        self.last_read = -9999.0
        self.last_juggle = -9999.0
        self.coffee_day = self.store.get("coffee_day", "")
        self.friday_day = self.store.get("friday_day", "")
        self.audio_check = 20.0
        self.audio_fix_at = float(self.store.get("audio_fix_at", 0.0))
        self.audio_snooze = float(self.store.get("audio_snooze_until", 0.0))
        self.audio_busy = False
        self.bubbles = []
        self.steam = []
        self.stove = None
        self.plate = None
        self.tub = None
        self.food = []
        self.burner = 0.0
        self.balls = None
        self.pan = [0.0, 0.0, 0.0]
        self.pan_px = (0.0, 0.0)
        self.spat_held = False
        self.hold = None
        self.qs = None
        self.synth_until = 0.0
        self.drink_silent = False
        self.top_t = 0.0
        self.esc = 0.0
        self.last_line = {}
        self.bags = {}
        self.recent = []
        self.last_said = -999.0
        self.samples = []
        self.hand = (self.x, self.y)
        self.top = (self.x, self.y)
        self.units = []
        self.decal_xf = None
        self.stars = []
        self.eyes = "open"
        self.mouth = 0.0
        self.mouth_shape = "smile"
        self.disco = 0.0
        self.disco_x = 0.0
        self.disco_y = 0.0
        self.couch = None
        self.popcorn = False
        self.pop_level = 1.0
        self.drink_level = 1.0
        self.act = "rest"
        self.act_t = 0.0
        self.act_len = 1.0
        self.act_done = False
        self.next_act = None
        self.lap_k = 0.0
        self.carry_item = None
        self.crumbs = []
        self.sweat = []
        self.puffs = []
        self.ex_init()
        self.step_n = 0
        self.mouth_px = (0.0, 0.0)
        self.autostart = self.store.get("autostart", True)
        self.avatar = "claude"
        self.voice = "claude"
        self.outfit = dict(OUTFIT0)
        self.outfit.update({k: v for k, v in self.store.get("outfit", {}).items() if k in OUTFIT0})
        self.apply_outfit()
        self.parts = {k: [0.0, 0.0, 0.0, 0.0] for k in PART_W}
        self.parts_live = False
        self.pvel = (0.0, 0.0)
        self.ppos = None
        if self.autostart:
            set_autostart(True)
        self.store["autostart"] = self.autostart
        self.restarted = bool(self.store.pop("restart_by_me", False))
        save_state(self.store)
        self.missed = "--startup" in sys.argv or uptime() < 240 or self.restarted
        self.inbox = queue.Queue()
        self.tray = None
        self.veil = None
        self.veil_cv = None
        self.switch_on = True
        self.sd = 0.0
        self.sd0 = 0.0
        self.flyer = None
        self.outlet = None
        self.plug = None
        self.resumed = False
        self.wall = time.time()
        self.ph_t = 0.0
        self.break_force = None
        self.watch_time = 0.0
        self.break_at = 600.0
        self.break_kind = "popcorn"
        self.next_comment = 0.0
        self.yt_mode = None
        self.yt_seen = -99.0
        self.yt_hwnd = None
        self.video_title = ""
        self.video_since = None
        self.video_on = False
        self.shorts_time = 0.0
        self.shorts_last = -999.0
        self.asking = False
        self.parts_live = False
        self.ask_t = 0.0
        self.ask_hwnd = None
        self.ask_title = ""
        self.poll_t = 2.0
        self.alive = True
        self.state = "enter"
        self.st = 0.0
        self.kw = {}

        cv = self.cv
        cv.tag_bind("char", "<ButtonPress-1>", self.on_press)
        cv.tag_bind("char", "<ButtonPress-3>", self.on_menu)
        cv.tag_bind("bed", "<ButtonPress-1>", self.on_bed)
        cv.tag_bind("note", "<ButtonPress-1>", self.on_note_press)
        cv.tag_bind("note", "<Double-Button-1>", self.on_note_double)
        cv.tag_bind("note", "<ButtonPress-3>", self.on_note_double)
        cv.tag_bind("cancelbtn", "<ButtonPress-1>", self.on_cancel)
        cv.bind("<B1-Motion>", self.on_motion)
        cv.bind("<ButtonRelease-1>", self.on_release)
        if not WIN and not WL and not LNX:
            root.bind("<Escape>", lambda e: self.quit())

        self.v_voice = tk.BooleanVar(value=True)
        self.v_listen = tk.BooleanVar(value=self.mic.on)
        self.v_auto = tk.BooleanVar(value=self.autostart)
        m = tk.Menu(root, tearoff=0)
        m.add_command(label="Controls", command=self.show_controls)
        m.add_separator()
        cu = tk.Menu(m, tearoff=0)
        sz = tk.Menu(cu, tearoff=0)
        self.v_size = tk.StringVar(value=self.size)
        for label, name in (("Small", "small"), ("Medium", "medium"), ("Large", "large")):
            sz.add_radiobutton(label=label, variable=self.v_size, value=name, command=self.pick_size)
        cu.add_cascade(label="Size", menu=sz)
        cu.add_separator()
        self.v_slots = {}
        subs = [cu, sz]
        for slot, label, opts in SLOTS:
            sm = tk.Menu(cu, tearoff=0)
            v = tk.StringVar(value=self.outfit[slot])
            self.v_slots[slot] = v
            for ol, on in opts:
                sm.add_radiobutton(label=ol, variable=v, value=on, command=lambda sl=slot: self.pick_outfit(sl))
            sm.bind("<<MenuSelect>>", lambda e, sl=slot, mm=sm, op=opts: self.preview_outfit(sl, mm, op))
            cu.add_cascade(label=label, menu=sm)
            subs.append(sm)
        cu.add_separator()
        cu.add_command(label="Take everything off", command=self.strip_outfit)
        do = tk.Menu(m, tearoff=0)
        for label, name in DO_ITEMS:
            if name == "audiofix" and not WIN:
                continue
            do.add_command(label=label, command=lambda n=name: self.menu_cmd(n))
        pw = tk.Menu(m, tearoff=0)
        for label, name in (("Sleep", "pc_sleep"), ("Restart", "pc_restart"), ("Shut down", "pc_off")):
            pw.add_command(label=label, command=lambda n=name: self.menu_cmd(n))
        pl = tk.Menu(m, tearoff=0)
        for label, name in EX_MENU:
            pl.add_command(label=label, command=lambda n=name: self.menu_cmd("ex:" + n))
        m.add_cascade(label="Do something", menu=do)
        m.add_cascade(label="Play", menu=pl)
        m.add_command(label="Collection", command=lambda: self.menu_cmd("collection"))
        m.add_cascade(label="Customize", menu=cu)
        m.add_cascade(label="Power", menu=pw)
        m.add_separator()
        m.add_checkbutton(label="Talk out loud", variable=self.v_voice, command=self.toggle_voice)
        if WIN or LNX:
            m.add_checkbutton(label="Stay quiet during calls (uses mic)", variable=self.v_listen, command=self.toggle_listen)
        m.add_checkbutton(label="Start with Windows" if WIN else "Start when I log in", variable=self.v_auto, command=self.toggle_auto)
        m.add_separator()
        m.add_command(label="Clear notes", command=self.clear_notes)
        m.add_command(label="Quit", command=self.quit)
        self.menu = m
        self.menus = tuple([m, do, pl, pw] + subs)

        self.set_state("enter")
        self.last = time.perf_counter()
        root.after(50, self.tick)
        self.start_tray()

    def cursor(self):
        if self.u:
            p = POINT()
            self.u.GetCursorPos(ctypes.byref(p))
            return p.x - self.mx, p.y - self.my
        if self.ov is not None:
            now = time.time()
            c = getattr(self, "cur_cache", None)
            if c is None or now - c[0] > 0.045:
                c = (now, self.ov.cursor())
                self.cur_cache = c
            return c[1]
        return self.root.winfo_pointerxy()

    def set_cursor(self, x, y):
        if self.u:
            self.u.SetCursorPos(int(x) + self.mx, int(y) + self.my)
        elif self.ov is not None:
            self.ov.warp(x, y)
        else:
            self.root.event_generate("<Motion>", warp=True, x=int(x), y=int(y))

    def lock_cursor(self, x, y):
        x, y = int(x), int(y)
        if self.u:
            try:
                r = RECT(x + self.mx, y + self.my, x + self.mx + 1, y + self.my + 1)
                self.u.ClipCursor(ctypes.byref(r))
                self.clipped = True
            except Exception:
                pass
        self.set_cursor(x, y)

    def unlock_cursor(self):
        if self.clipped and self.u:
            try:
                self.u.ClipCursor(None)
            except Exception:
                pass
        self.clipped = False

    def win_text(self, h):
        try:
            n = self.u.GetWindowTextLengthW(h)
            buf = ctypes.create_unicode_buffer(n + 1)
            self.u.GetWindowTextW(h, buf, n + 1)
            return buf.value
        except Exception:
            return ""

    def win_class(self, h):
        try:
            buf = ctypes.create_unicode_buffer(256)
            self.u.GetClassNameW(h, buf, 256)
            return buf.value
        except Exception:
            return ""

    def onscreen(self, x, y):
        return 0 <= x < self.W and 0 <= y < self.H

    def visible(self):
        return 0 <= self.x <= self.W and 0 <= self.y <= self.H

    def set_area(self, rect):
        x0, y0, x1, y1 = [int(round(v)) for v in rect]
        if (x0, y0, x1, y1) == self.area:
            return
        self.area = (x0, y0, x1, y1)
        w, h = x1 - x0, y1 - y0
        if self.ov is not None:
            return
        self.cv.config(width=w, height=h, scrollregion=(x0, y0, x1, y1))
        self.cv.xview_moveto(0)
        self.cv.yview_moveto(0)
        self.root.geometry("%dx%d+%d+%d" % (w, h, self.mx + x0, self.my + y0))
        if self.u and self.hwnd:
            try:
                self.u.SetWindowPos(self.hwnd, ctypes.c_void_p(-1), self.mx + x0, self.my + y0, w, h, 0x0010)
            except Exception:
                pass

    def away_home(self):
        return self.area != (0, 0, self.W, self.H)

    def go_home_area(self):
        self.set_area((0, 0, self.W, self.H))

    def cross_to(self, x, y):
        r = dadsys.monitor_rect_at(x + self.mx, y + self.my)
        if not r:
            return None
        r = (r[0] - self.mx, r[1] - self.my, r[2] - self.mx, r[3] - self.my)
        if r[0] >= 0 and r[1] >= 0 and r[2] <= self.W and r[3] <= self.H:
            return r
        a = self.area
        self.set_area((min(a[0], r[0]), min(a[1], r[1]), max(a[2], r[2]), max(a[3], r[3])))
        return r

    def ev(self, e):
        return self.cv.canvasx(e.x), self.cv.canvasy(e.y)

    def real_idle(self, raw):
        if self.jig_at is None:
            return raw
        since = time.time() - self.jig_at
        if raw < since - 0.75:
            self.jig_at = None
            return raw
        return self.jig_base + since

    def push_cursor(self, x, y):
        if not WIN:
            return
        base = self.real_idle(dadsys.idle_seconds())
        dadsys.inject_cursor(x + self.mx, y + self.my)
        self.jig_base = base
        self.jig_at = time.time()

    def on_jiggle(self):
        k = self.kw
        k["ph"] = "go"
        cx, cy = self.cursor()
        k["tgt"] = (cx, cy)
        k["far"] = False
        if not self.onscreen(cx, cy):
            r = self.cross_to(cx, cy)
            k["far"] = True
            if r is None:
                k["tgt"] = (clamp(cx, 0.1 * self.S, self.W - 0.1 * self.S), clamp(cy, 1.6 * self.S, self.H - 0.2 * self.S))

    def st_jiggle(self, dt):
        k = self.kw
        ph = k["ph"]
        self.ph_t += dt
        S = self.S
        cx, cy = k["tgt"]
        if ph == "go":
            if WIN and self.idle_s < 2.0 and self.st > 0.5:
                self.go_phase("back")
                return
            hx, hy = self.hand
            if math.hypot(hx - cx, hy - cy) < 16 * self.sc or self.st > 25:
                k["last"] = None
                self.go_phase("hold")
                return
            tx, ty = cx - (hx - self.x), cy - (hy - self.y)
            look = (cx, cy + 0.45 * S * CP)
            if math.hypot(look[0] - self.x, look[1] - self.y) < 0.3 * S:
                look = None
            d = math.hypot(tx - self.x, ty - self.y)
            self.walk_to(tx, ty, 4.0 if d > 6 * S else 2.2, dt, free=True, look=look)
        elif ph == "hold":
            self.face(cx - self.x, cy - self.y)
            last = k.get("last")
            if last and WIN:
                ux, uy = self.cursor()
                if math.hypot(ux - last[0], uy - last[1]) > 3 * self.sc:
                    self.go_phase("back")
                    return
            if self.ph_t > 2.2:
                self.push_cursor(cx, cy)
                self.go_phase("back")
                return
            a = self.ph_t * 8.0
            r = 7 * self.sc
            px, py = cx + r * math.sin(a), cy + 0.6 * r * math.sin(2 * a)
            self.push_cursor(px, py)
            k["last"] = (int(round(px)), int(round(py)))
        else:
            self.set_state("go_home")

    def on_go_home(self):
        self.tx, self.ty = self.rand_point()

    def st_go_home(self, dt):
        d = math.hypot(self.tx - self.x, self.ty - self.y)
        if self.walk_to(self.tx, self.ty, 4.0 if d > 6 * self.S else 1.8, dt, free=True) or self.st > 40:
            self.x = clamp(self.x, 0.6 * self.S, self.W - 0.6 * self.S)
            self.y = clamp(self.y, 1.5 * self.S, self.H - 0.12 * self.S)
            self.go_home_area()
            self.set_state("idle")

    def keep_on_top(self):
        if self.u and self.hwnd:
            try:
                self.u.SetWindowPos(self.hwnd, ctypes.c_void_p(-1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
            except Exception:
                pass
        if self.veil is not None:
            self.veil.lift()

    def line(self, cat):
        bag = self.bags.get(cat)
        if not bag:
            bag = list(LINES[cat])
            random.shuffle(bag)
            last = self.last_line.get(cat)
            if len(bag) > 1 and bag[-1] == last:
                bag.insert(0, bag.pop())
            self.bags[cat] = bag
        pick = bag[-1]
        for i in range(len(bag) - 1, -1, -1):
            if bag[i] not in self.recent:
                pick = bag[i]
                break
        bag.remove(pick)
        self.last_line[cat] = pick
        self.recent.append(pick)
        if len(self.recent) > 40:
            self.recent.pop(0)
        return pick

    def may_chat(self):
        return self.t - self.last_said > 25.0

    def greeting(self):
        h = time.localtime().tm_hour
        if 5 <= h < 12:
            return self.line("morning")
        if 12 <= h < 17:
            return self.line("afternoon")
        if 17 <= h < 22:
            return self.line("evening")
        return self.line("night")

    def next_note(self):
        if not self.note_queue:
            self.note_queue = NOTES[:]
            random.shuffle(self.note_queue)
        return self.note_queue.pop()

    def say(self, text, voice=True, prio=2):
        if not text:
            return False
        if self.quiet:
            if prio < 2:
                return False
            voice = False
        elif prio == 0:
            if self.t - self.last_auto_talk < AUTO_GAP or self.t - self.loud_at < 600:
                return False
            self.last_auto_talk = self.t
        elif prio == 1:
            if self.t - self.last_feat_talk < FEAT_GAP or self.t - self.loud_at < 300:
                return False
            self.last_feat_talk = self.t
        elif self.t - self.last_voice < VOICE_GAP and self.t - self.user_at > 8.0:
            voice = False
        self.speech = text
        self.sp_t = 0.0
        self.last_said = self.t
        talk = voice and self.helper.live and self.helper.on and (not self.helper.pack or text in self.helper.pack)
        self.spoke = talk
        self.sp_talk = (self.helper.length(text) or len(text) / 14.0) if talk else len(text) / 40.0
        self.sp_end = max(len(text) / 40.0, self.sp_talk) + 1.8 + len(text) * 0.02
        if talk:
            self.last_voice = self.t
            self.helper.say(text)
            self.mic.self_talk_until = time.time() + self.sp_talk + 1.5
        return True

    def update_quiet(self):
        snap = self.sys.snap
        why = None
        if snap.get("meeting") or snap.get("mic"):
            why = "call"
        elif self.mic.on and time.time() - self.mic.last_talk < QUIET_HOLD:
            why = "talk"
        if why and not self.quiet:
            if self.speech and self.spoke and self.sp_t < self.sp_talk + 0.3:
                self.helper.hush()
                self.speech = None
                self.shh = (self.line("shh_" + why), self.t + 4.0)
            elif self.speech and self.spoke:
                self.helper.hush()
        if self.quiet_why == "call" and why != "call":
            self.loud_at = self.t
        self.quiet = why is not None
        self.quiet_why = why

    def rand_point(self):
        bx, by = self.bed
        for _ in range(10):
            x, y = random.uniform(0.08, 0.92) * self.W, random.uniform(0.3, 0.93) * self.H
            if not self.bed_out or math.hypot(x - bx, (y - by) * 1.6) > 1.6 * self.S:
                break
        return x, y

    def bed_home(self):
        return (self.W - 1.25 * self.S, self.H - 0.8 * self.S)

    def set_bed(self, pos):
        self.cv.delete("bed")
        self.bed_out = pos is not None
        if pos is None:
            return
        self.bed = (pos[0], pos[1])
        self.draw_bed()
        self.cv.tag_lower("bed")

    def poof(self, x, y, n=8, spread=14):
        for _ in range(n):
            self.puffs.append([x + random.uniform(-spread, spread) * self.sc, y + random.uniform(-spread, spread) * 0.6 * self.sc, 0.0])

    def wpt(self, px, py, h=0.0):
        return ((px - self.x) / self.S, h, (py - self.y) / (self.S * SP))

    def wroot(self, px, py, h=0.0):
        return CAM * T(*self.wpt(px, py, h))

    def clamp_pos(self):
        self.x = clamp(self.x, 0.55 * self.S, self.W - 0.55 * self.S)
        self.y = clamp(self.y, 1.5 * self.S, self.H - 0.12 * self.S)

    def face(self, dx, dy):
        if abs(dx) + abs(dy) > 1e-6:
            self.yaw_t = math.atan2(dx, dy)

    def walk_to(self, tx, ty, speed, dt, back=False, free=False, look=None):
        dx, dy = tx - self.x, ty - self.y
        d = math.hypot(dx, dy)
        step = speed * self.S * dt
        if d <= max(step, 1.0):
            self.x, self.y = tx, ty
            if not free:
                self.clamp_pos()
            return True
        ux, uy = dx / d, dy / d
        self.x += ux * step
        self.y += uy * step
        self.moving = -1 if back else 1
        self.mspeed = speed
        if look is not None:
            self.face(look[0] - self.x, look[1] - self.y)
        elif back:
            self.face(-ux, -uy)
        else:
            self.face(ux, uy)
        if not free:
            self.clamp_pos()
        return False

    def set_state(self, name, **kw):
        self.state = name
        self.st = 0.0
        self.kw = kw
        if name != "sleep":
            self.zs = []
        if name not in ("sleep", "watch", "couch_climb", "nap_wake"):
            self.floor = 0.0
        self.ph_t = 0.0
        if name not in ("pc_off", "pc_off_cancel"):
            self.sd = 0.0
        if name not in ("pc_sleep", "pc_restart") and self.veil is not None:
            self.veil_alpha(0.0)
        fn = getattr(self, "on_" + name, None)
        if fn:
            fn()

    def end_activity(self):
        self.ex_clear(True)
        self.carry = None
        self.grabbing = False
        if self.stove or self.plate or self.tub or self.balls:
            self.clear_props()
        if self.audio_busy:
            self.audio_busy = False
            if WIN and self.kw.get("ph") == "drag":
                dadsys.mouse_button(False)
        if self.bed_out:
            self.poof(self.bed[0], self.bed[1], 10, 40)
            self.set_bed(None)

    def pick(self):
        if self.routine_due():
            return
        opts = [("walk", 40), ("look", 8), ("idle", 14)]
        if self.t - self.last_juggle > 900:
            opts.append(("juggle", 5))
        if self.t - self.last_read > 1800:
            opts.append(("read", 3))
        opts += self.ex_opts()
        r = random.uniform(0, sum(w for _, w in opts))
        choice = opts[-1][0]
        for name, w in opts:
            r -= w
            if r <= 0:
                choice = name
                break
        if choice.startswith("ex:"):
            self.ex_start(choice[3:], False)
            return
        self.set_state(choice)

    def routine_due(self):
        lt = time.localtime()
        day = time.strftime("%Y-%m-%d", lt)
        if self.work_streak > 600 and lt.tm_hour < 10 and self.coffee_day != day and self.idle_s < 20:
            self.coffee_day = day
            self.store["coffee_day"] = day
            save_state(self.store)
            self.set_state("drink_go", mug=True, silent=True)
            return True
        if self.work_streak > 600 and lt.tm_wday == 4 and lt.tm_hour >= 14 and self.friday_day != day:
            self.friday_day = day
            self.store["friday_day"] = day
            save_state(self.store)
            self.set_state("dance", silent=True)
            return True
        if self.note_work > self.note_gap:
            self.note_work = 0.0
            self.note_gap = random.uniform(3600, 7200)
            self.set_state("fetch", auto=True)
            return True
        if self.idle_s > 20:
            return False
        since = self.t - self.last_routine
        back = self.away_for >= 60 and since > 1500
        if back or self.work_streak > self.routine_gap:
            self.away_for = 0.0
            self.start_routine(random.choice(("nap", "couch")))
            return True
        return False

    def start_routine(self, kind, menu=False):
        self.last_routine = self.t
        self.work_streak = 0.0
        self.routine_gap = random.uniform(2700, 5400)
        self.end_activity()
        if kind == "nap":
            self.set_state("nap_go", dur=300.0 if menu else NAP_SECONDS, bored=not menu)
        else:
            self.couch_until = self.t + (900.0 if menu else random.uniform(180, 360))
            self.set_state("couch_climb" if self.couch else "couch_out", menu=menu)

    def on_enter(self):
        self.side = random.choice((-1, 1)) if self.missed else -1
        self.x = -0.9 * self.S if self.side < 0 else self.W + 0.9 * self.S
        self.y = self.H * 0.75
        self.tx = self.W * (0.28 if self.side < 0 else 0.72)

    def st_enter(self, dt):
        if self.walk_to(self.tx, self.y, 2.3 if self.missed else 1.1, dt, free=True):
            if self.missed:
                self.missed = False
                self.vh = 3.0
                self.set_state("wave", line=self.line("missed_restart") if self.restarted else "I missed you!", prio=0)
            else:
                self.set_state("wave", line=self.greeting(), prio=0)

    def on_idle(self):
        self.idle_for = random.uniform(1.8, 4.5)
        self.look_t = random.uniform(0.6, 1.5)

    def st_idle(self, dt):
        self.look_t -= dt
        if self.look_t <= 0:
            self.look_t = random.uniform(1.0, 2.5)
            r = random.random()
            if r < 0.35:
                cx, cy = self.cursor()
                self.face(cx - self.x, cy - self.y)
            elif r < 0.75:
                self.yaw_t = random.uniform(-0.9, 0.9)
            else:
                self.yaw_t = self.yaw + random.uniform(-1.2, 1.2)
        if self.st > self.idle_for:
            self.pick()

    def on_walk(self):
        far = random.random() < 0.6
        for _ in range(8):
            self.tx, self.ty = self.rand_point()
            if not far or math.hypot(self.tx - self.x, self.ty - self.y) > 0.35 * self.W:
                break
        self.wspeed = random.uniform(0.85, 1.25)

    def st_walk(self, dt):
        if self.walk_to(self.tx, self.ty, self.wspeed, dt) or self.st > 14:
            self.set_state("idle")

    def st_look(self, dt):
        cx, cy = self.cursor()
        self.face(cx - self.x, cy - self.y)
        if self.st > 2.6:
            self.set_state("idle")

    def on_wave(self):
        self.yaw_t = 0.0
        if "line" in self.kw:
            self.say(self.kw["line"], prio=self.kw.get("prio", 2))
        else:
            self.say(self.line("wave"))

    def st_wave(self, dt):
        self.yaw_t = 0.0
        if self.st > 2.8:
            self.set_state("idle")

    def on_dance(self):
        if not self.kw.get("silent"):
            self.say(self.line("dance"))
        self.disco_x = self.x
        self.disco_y = max(0.7 * self.S, self.top[1] - 1.35 * self.S)

    def st_dance(self, dt):
        self.yaw += 5.0 * dt
        if self.h == 0 and self.vh == 0:
            self.vh = 2.4
        if self.st > 6.5 and self.h == 0:
            self.yaw = wrap(self.yaw)
            self.yaw_t = 0.0
            self.set_state("idle")

    def on_to_bed(self):
        self.last_nap = self.t
        self.nap_for = self.kw.get("dur") or random.uniform(15, 30)
        if self.kw.get("line"):
            self.say(self.kw["line"], prio=self.kw.get("prio", 2))

    def st_to_bed(self, dt):
        bx, by = self.bed
        k = self.kw
        if k.get("yawn") is None:
            if self.walk_to(bx - 1.0 * self.S, by + 0.06 * self.S, 1.4, dt, free=True):
                k["yawn"] = self.st
            return
        self.yaw_t = 0.35
        if self.st - k["yawn"] > 1.6:
            self.set_state("sleep", dur=self.nap_for, line=k.get("after"), nap=k.get("nap"))

    def on_sleep(self):
        self.yaw_t = 0.25
        self.nap_for = self.kw.get("dur", 20.0)
        if self.kw.get("line"):
            self.say(self.kw["line"])

    def bed_hop(self, k):
        if "hop0" not in k:
            k["hop0"] = (self.x, self.y, self.t)
        x0, y0, t0 = k["hop0"]
        q = clamp((self.t - t0) / 0.6, 0.0, 1.0)
        bx, by = self.bed
        e = smooth(q)
        self.x = x0 + (bx - x0) * e
        self.y = y0 + (by - y0) * e
        self.h = BED_FLOOR * q + 1.7 * q * (1 - q)
        self.floor = self.h
        self.vh = 0.0
        if q >= 1.0:
            self.floor = self.h = BED_FLOOR
            self.squash = max(self.squash, 0.4)
            k["in_bed"] = True
            return True
        self.face(bx - x0, by - y0)
        return False

    def st_sleep(self, dt):
        k = self.kw
        if not k.get("in_bed"):
            self.bed_hop(k)
            return
        self.yaw_t = 0.25
        if self.st > self.nap_for:
            self.wake(False)

    def wake(self, chase):
        self.floor = 0.0
        self.vh = 2.6
        self.set_state("nap_wake", poked=chase)

    def on_nap_go(self):
        if self.kw.get("bored"):
            self.say(self.line("nap_bored"), prio=1)
        hx, hy = self.bed_home()
        if self.bed_out:
            self.kw["ph"] = "walk"
            return
        self.kw["ph"] = "out"
        self.tx, self.ty = self.W + 1.3 * self.S, hy

    def st_nap_go(self, dt):
        k = self.kw
        S = self.S
        hx, hy = self.bed_home()
        if k["ph"] == "out":
            if self.walk_to(self.tx, self.ty, 1.5, dt, free=True):
                k["ph"] = "fetch"
                k["t0"] = self.st
            return
        if k["ph"] == "fetch":
            self.yaw_t = math.pi / 2
            if self.st - k["t0"] > 0.8:
                k["ph"] = "pull"
                self.set_bed((self.x + 1.45 * S, hy))
            return
        if k["ph"] == "pull":
            done = self.walk_to(hx - 1.45 * S, hy, 0.95, dt, back=True, free=True)
            self.set_bed((self.x + 1.45 * S, hy))
            if done:
                self.set_bed((hx, hy))
                self.squash = max(self.squash, 0.3)
                k["ph"] = "walk"
            return
        self.set_state("to_bed", dur=k.get("dur", NAP_SECONDS), nap=True)

    def on_nap_wake(self):
        self.yaw_t = 0.0
        self.kw["wake_t"] = self.t
        self.kw["checked"] = self.kw.get("poked", False)
        if self.idle_s <= 5.0 and not self.kw["checked"]:
            self.kw["checked"] = True
            self.kw["busy"] = True

    def st_nap_wake(self, dt):
        k = self.kw
        self.yaw_t = 0.0
        if not k["checked"] and self.st <= 5.0 and self.idle_s < self.st:
            k["checked"] = True
            k["busy"] = True
        if k.get("busy") and not k.get("said") and self.st > 0.9:
            k["said"] = True
            self.say(self.line("still_working"), prio=1)
        if self.st > 5.2 and self.h == 0 and self.vh == 0:
            self.set_state("bed_away")

    def on_bed_away(self):
        self.kw["ph"] = "go"

    def st_bed_away(self, dt):
        k = self.kw
        S = self.S
        if not self.bed_out:
            self.set_state("breakfast")
            return
        bx, by = self.bed
        if k["ph"] == "go":
            if self.walk_to(bx - 1.45 * S, by, 1.3, dt, free=True):
                k["ph"] = "push"
            return
        self.walk_to(self.W + 2.0 * S, by, 1.0, dt, free=True)
        self.set_bed((self.x + 1.45 * S, by))
        if self.bed[0] - 1.1 * S > self.W:
            self.set_bed(None)
            self.set_state("breakfast")

    def on_chase(self):
        if not self.kw.get("poked"):
            self.say(self.line("chase"))

    def st_chase(self, dt):
        cx, cy = self.cursor()
        limit = 9.0 if self.kw.get("poked") else 6.5
        if not self.steal or not self.onscreen(cx, cy) or self.st > limit:
            self.last_steal = self.t
            self.say(self.line("escape"))
            self.set_state("idle")
            return
        if self.st < self.kw.get("delay", 0.0):
            self.face(cx - self.x, cy - self.y)
            return
        hx, hy = self.hand
        if math.hypot(hx - cx, hy - cy) < 16 * self.sc:
            self.set_state("grab")
            return
        tx, ty = cx - (hx - self.x), cy - (hy - self.y)
        look = (cx, cy + 0.45 * self.S * CP)
        if math.hypot(look[0] - self.x, look[1] - self.y) < 0.3 * self.S:
            look = None
        self.walk_to(tx, ty, 3.0, dt, look=look)

    def drag_target(self):
        for _ in range(12):
            tx, ty = self.rand_point()
            if math.hypot(tx - self.x, ty - self.y) > 0.25 * self.W:
                break
        self.tx, self.ty = tx, ty

    def on_grab(self):
        self.grabbing = True
        self.say(self.line("grab"))
        self.drag_target()

    def st_grab(self, dt):
        if self.walk_to(self.tx, self.ty, 2.0, dt):
            self.drag_target()
        if self.st >= 5.0 or not self.steal:
            self.grabbing = False
            self.unlock_cursor()
            self.last_steal = self.t
            self.say(self.line("release"))
            self.set_state("idle")

    def on_fetch(self):
        self.last_note = self.t
        self.fetch_auto = bool(self.kw.get("auto"))
        if not self.fetch_auto:
            self.say(self.line("fetch"))
        self.side = -1 if self.x < self.W / 2 else 1
        self.tx = -1.4 * self.S if self.side < 0 else self.W + 1.4 * self.S
        self.ty = clamp(self.y, 0.35 * self.H, 0.9 * self.H)

    def st_fetch(self, dt):
        if self.walk_to(self.tx, self.ty, 1.6, dt, free=True):
            self.set_state("fetch_wait")

    def st_fetch_wait(self, dt):
        if self.st > 1.0:
            self.set_state("fetch_back")

    def on_fetch_back(self):
        while len(self.notes) >= 3:
            old = self.notes.pop(0)
            self.poof(old.x + old.w / 2, old.y + old.h / 2, 8, 20)
            old.destroy()
        n = Note(self, self.pending_timed(True) or self.next_note())
        n.move_to(-10000, -10000)
        self.notes.append(n)
        self.carry = n
        self.yaw = self.yaw_t = math.atan2(self.side, 0.0)
        if self.side < 0:
            self.tx = random.uniform(0.45, 0.75) * self.W
        else:
            self.tx = random.uniform(0.25, 0.55) * self.W
        self.ty = random.uniform(0.4, 0.85) * self.H

    def st_fetch_back(self, dt):
        done = self.walk_to(self.tx, self.ty, 1.0, dt, back=True, free=True)
        if done or self.st > 14:
            self.carry = None
            self.clamp_pos()
            if not getattr(self, "fetch_auto", False):
                self.say(self.line("deliver"))
            self.set_state("idle")
            self.yaw_t = 0.0

    def place_carry(self):
        n = self.carry
        fx, fy = math.sin(self.yaw), math.cos(self.yaw) * SP
        l = math.hypot(fx, fy) or 1.0
        fx, fy = fx / l, fy / l
        ext = abs(fx) * n.w / 2 + abs(fy) * n.h / 2 + 2
        cx = self.hand[0] + fx * ext
        cy = self.hand[1] + fy * ext
        n.move_to(cx - n.w / 2, cy - n.h / 2)

    def is_watching(self):
        return self.video_on or self.t < self.couch_until

    def couch_spot(self):
        return self.W * 0.5, self.H - 0.35 * self.S

    def on_couch_out(self):
        self.say(self.line("couch_get"), prio=0)
        self.tx, self.ty = -1.0 * self.S, self.couch_spot()[1]

    def st_couch_out(self, dt):
        if self.walk_to(self.tx, self.ty, 1.9, dt, free=True):
            self.set_state("couch_wait")

    def st_couch_wait(self, dt):
        if self.st > 0.9:
            self.pop_level = 1.0
            self.drink_level = 1.0
            self.lap_k = 0.0
            self.carry_item = None
            self.couch = [self.x - 1.55 * self.S, self.y]
            self.set_state("couch_in")

    def on_couch_in(self):
        cx, cy = self.couch_spot()
        self.tx, self.ty = cx + 1.55 * self.S, cy

    def st_couch_in(self, dt):
        done = self.walk_to(self.tx, self.ty, 1.15, dt, back=True, free=True)
        self.couch = [self.x - 1.55 * self.S, self.y]
        if done:
            self.couch = list(self.couch_spot())
            self.set_state("couch_climb")

    def st_couch_climb(self, dt):
        cx, cy = self.couch
        k = self.kw
        if not k.get("hop"):
            if k.get("crouch") is None:
                if self.walk_to(cx + 1.45 * self.S, cy, 1.4, dt, free=True):
                    k["crouch"] = self.st
                return
            self.yaw_t = -math.pi / 2
            self.squash = max(self.squash, 0.5 * min(1.0, (self.st - k["crouch"]) / 0.25))
            if self.st - k["crouch"] > 0.3:
                k["hop"] = True
                self.floor = SEAT_FLOOR
                self.vh = 3.6
            return
        if self.walk_to(cx + 0.3 * self.S, cy, 2.0, dt, free=True) and self.h == self.floor and self.vh == 0:
            self.popcorn = True
            self.set_state("watch", back=k.get("back"))

    def on_watch(self):
        self.floor = SEAT_FLOOR
        self.yaw_t = COUCH_YAW
        self.next_comment = self.t + random.uniform(60, 120)
        back = self.kw.get("back")
        if self.carry_item == "bucket":
            self.lap_k = 1.0
        self.carry_item = None
        self.act = "rest"
        self.act_t = 0.0
        self.act_len = 1.2
        self.act_done = True
        self.next_act = "sip" if back == "drink" else "eat"
        if back:
            self.say(self.line("back_" + back), prio=0)
        else:
            self.say(self.line("watch_start"), prio=0)

    def next_action(self):
        opts = [("rest", 2.0)]
        if self.pop_level > 0:
            opts.append(("eat", 6.0))
        if self.drink_level > 0 and self.act != "sip":
            opts.append(("sip", 2.5))
        choice = self.next_act
        self.next_act = None
        if choice not in [o[0] for o in opts]:
            r = random.uniform(0, sum(w for _, w in opts))
            choice = opts[-1][0]
            for name, w in opts:
                r -= w
                if r <= 0:
                    choice = name
                    break
        self.act = choice
        self.act_t = 0.0
        self.act_done = False
        self.act_len = {"eat": 3.6, "sip": 4.4}.get(choice) or random.uniform(1.5, 3.5)

    def st_watch(self, dt):
        self.yaw_t = COUCH_YAW
        self.act_t += dt
        q = self.act_t / self.act_len
        if not self.act_done:
            if self.act == "eat" and q >= 0.5:
                self.act_done = True
                self.pop_level = max(0.0, self.pop_level - 1.0 / 150)
                mx, my = self.mouth_px
                sc = self.sc
                for _ in range(3):
                    self.crumbs.append([mx + random.uniform(-6, 6) * sc, my + 2 * sc, random.uniform(-50, 50) * sc, random.uniform(-90, -20) * sc, 0.0])
            elif self.act == "sip" and q >= 0.7:
                self.act_done = True
                self.drink_level = max(0.0, self.drink_level - 1.0 / 30)
        if self.act_t >= self.act_len:
            self.next_action()
        self.watch_time += dt
        watching = self.is_watching()
        if not watching:
            self.set_state("couch_away")
            return
        if self.watch_time >= self.break_at:
            self.break_at += 600.0
            self.set_state("break_out")
            return
        if self.t > self.next_comment:
            self.next_comment = self.t + random.uniform(90, 200)
            self.say(self.line("watch"), voice=False, prio=0)

    def on_break_out(self):
        opts = [("popcorn", 1 + 3 * (self.pop_level < 0.35)), ("bathroom", 1), ("drink", 1 + 3 * (self.drink_level < 0.35))]
        r = random.uniform(0, sum(w for _, w in opts))
        self.break_kind = "drink"
        for name, w in opts:
            r -= w
            if r <= 0:
                self.break_kind = name
                break
        if self.break_force:
            self.break_kind = self.break_force
            self.break_force = None
        self.carry_item = {"popcorn": "bucket", "drink": "cup"}.get(self.break_kind)
        self.say(self.line("brk_" + self.break_kind), prio=0)
        self.vh = 2.6
        self.tx, self.ty = self.W + 1.0 * self.S, self.couch[1]

    def st_break_out(self, dt):
        if self.walk_to(self.tx, self.ty, 1.5, dt, free=True):
            self.set_state("break_wait")

    def st_break_wait(self, dt):
        watching = self.is_watching()
        if not watching:
            self.set_state("couch_away")
        elif self.st > (6.0 if self.break_kind == "bathroom" else 4.0):
            if self.break_kind == "popcorn":
                self.pop_level = 1.0
            elif self.break_kind == "drink":
                self.drink_level = 1.0
            self.set_state("couch_climb", back=self.break_kind)

    def on_couch_away(self):
        self.carry_item = None
        self.say(self.line("couch_done"), prio=0)
        if self.h > 0:
            self.vh = max(self.vh, 2.4)

    def st_couch_away(self, dt):
        if self.couch is None:
            self.set_state("idle")
            return
        cx, cy = self.couch
        k = self.kw
        if not k.get("pushing"):
            if self.walk_to(cx + 1.5 * self.S, cy, 1.3, dt, free=True):
                k["pushing"] = True
                self.popcorn = False
            return
        done = self.walk_to(0.45 * self.S, cy, 1.0, dt, free=True)
        self.couch = [self.x - 1.5 * self.S, self.y]
        if done:
            self.couch = None
            self.popcorn = False
            self.watch_time = 0.0
            self.break_at = 600.0
            self.say(self.line("couch_gone"), prio=0)
            self.set_state("idle")

    def build_props(self):
        self.m_stove = [
            (box(0.0, 0.23, 0.0, 0.5, 0.17, 0.2, STOVE_COL), 0),
            (box(0.0, 0.2, 0.205, 0.4, 0.11, 0.008, (214, 212, 208)), 1),
            (box(0.0, 0.21, 0.215, 0.27, 0.055, 0.004, (62, 62, 72)), 2),
            (box(0.0, 0.335, 0.225, 0.3, 0.012, 0.012, (150, 150, 158)), 2),
            (ellipsoid(0.03, 0.03, 0.02, 6, 3, (70, 70, 78), 0.0, (-0.42, 0.35, 0.205)), 2),
            (ellipsoid(0.03, 0.03, 0.02, 6, 3, (70, 70, 78), 0.0, (0.42, 0.35, 0.205)), 2),
            (ellipsoid(0.04, 0.03, 0.04, 6, 3, (70, 70, 78), 0.0, KNOB), 1),
        ]
        for sx in (-0.42, 0.42):
            for sz in (-0.13, 0.13):
                self.m_stove.append((ellipsoid(0.04, 0.04, 0.025, 6, 3, (50, 50, 56), 0.0, (sx, 0.04, sz)), 0))
        self.m_burner = [ellipsoid(0.15, 0.008, 0.12, 12, 3, c, 0.0, (0.06, 0.522, 0.02)) for c in ((52, 52, 58), (250, 120, 40))]
        self.m_burner = [moved(m, T(0.0, -0.12, 0.0)) for m in self.m_burner]
        self.m_pan = bucket(0.14, 0.165, 0.05, 12, side=(PAN_COL, (70, 70, 78)), top=(40, 40, 46), bot=PAN_COL)
        self.m_handle = box(0.27, 0.035, 0.0, 0.1, 0.014, 0.02, (96, 62, 40))
        self.m_spat = [box(0.0, -0.09, 0.0, 0.012, 0.09, 0.012, (96, 62, 40)), box(0.0, -0.21, 0.0, 0.045, 0.035, 0.006, (196, 198, 206))]
        self.m_egg = ellipsoid(0.062, 0.01, 0.052, 9, 3, EGG_W)
        self.m_yolk = ellipsoid(0.024, 0.016, 0.024, 6, 3, YOLK, 0.0, (0.006, 0.012, 0.0))
        self.m_rawegg = ellipsoid(0.038, 0.05, 0.038, 7, 4, (240, 226, 200))
        self.m_bacon = [box(0.0, 0.0, 0.0, 0.1, 0.007, 0.022, c) for c in BACON]
        self.m_plate = bucket(0.09, 0.13, 0.02, 12, side=(PLATE_COL, (228, 228, 236)), top=PLATE_COL, bot=PLATE_COL)
        self.m_tub = bucket(0.25, 0.32, 0.22, 12, side=(TUB_COL, (84, 146, 200)), top=(214, 236, 250), bot=TUB_COL)
        self.m_balls = [ellipsoid(0.055, 0.055, 0.055, 8, 5, c) for c in BALL_COLS]
        self.m_book = [
            (moved(box(-0.1, 0.012, -0.014, 0.1, 0.13, 0.008, (250, 246, 232)), R(rot_y(-0.4))), 0),
            (moved(box(0.1, 0.012, -0.014, 0.1, 0.13, 0.008, (250, 246, 232)), R(rot_y(0.4))), 0),
            (moved(box(-0.11, 0.0, 0.0, 0.11, 0.14, 0.008, (70, 116, 176)), R(rot_y(-0.4))), 1),
            (moved(box(0.11, 0.0, 0.0, 0.11, 0.14, 0.008, (70, 116, 176)), R(rot_y(0.4))), 1),
        ]
        self.m_page = box(0.1, 0.0, 0.0, 0.1, 0.13, 0.004, (252, 250, 240))
        self.m_mug = bucket(0.062, 0.062, 0.13, 10, side=((238, 238, 242), (226, 226, 232)), top=(96, 62, 40), bot=(238, 238, 242))
        self.m_mug_h = box(0.08, 0.075, 0.0, 0.022, 0.035, 0.012, (226, 226, 232))

    def clear_props(self):
        S = self.S
        if self.stove:
            self.poof(self.stove[0], self.stove[1] - 0.3 * S, 10, 30)
        if self.plate and self.plate.get("at") == "floor":
            self.poof(self.plate["x"], self.plate["y"], 6)
        if self.tub and self.tub.get("at") == "floor":
            self.poof(self.tub["x"], self.tub["y"], 6)
        self.stove = None
        self.plate = None
        self.tub = None
        self.food = []
        self.burner = 0.0
        self.balls = None
        self.steam = []
        self.bubbles = []

    def pending_timed(self, take=False):
        lt = time.localtime()
        h = lt.tm_hour + lt.tm_min / 60.0
        day = time.strftime("%Y-%m-%d", lt)
        for weekday, a, b, text in TIMED_NOTES:
            key = day + "|" + text
            if (not weekday or lt.tm_wday < 5) and a <= h < b and key not in self.timed_done:
                if take:
                    self.timed_done = {k for k in self.timed_done if k.startswith(day)}
                    self.timed_done.add(key)
                    self.store["timed_done"] = sorted(self.timed_done)
                    save_state(self.store)
                return text
        return None

    def activity(self, dt):
        if WIN:
            self.idle_s = self.real_idle(dadsys.idle_seconds())
        if self.state == "audiofix" or self.t < getattr(self, "synth_until", 0.0):
            return
        i = self.idle_s
        if i >= JIGGLE_IDLE and self.t >= self.jig_next and self.state in FREE and self.carry is None and not self.locked():
            self.jig_next = self.t + JIGGLE_EVERY
            self.set_state("jiggle")
            return
        if i < 30:
            self.work_streak += dt
            self.note_work += dt
        elif i > 300:
            self.work_streak = 0.0
        peak = getattr(self, "away_peak", 0.0)
        if i > 2.0:
            self.away_peak = max(peak, i)
        elif peak > 0:
            self.away_for = peak
            self.back_at = self.t
            self.away_peak = 0.0
        if self.away_for and self.t - getattr(self, "back_at", 0.0) > 20:
            self.away_for = 0.0
        if i < 5:
            self.nagged = False
        elif 60 < i < 600 and not self.nagged and self.t - self.last_nag > 1800 and not self.quiet and self.state in FREE and not self.video_on and not self.locked():
            self.nagged = True
            self.last_nag = self.t
            self.set_state("wave", line=self.line("idle_alert"), prio=1)

    def audio_watch(self, dt):
        self.audio_check -= dt
        if self.audio_check > 0:
            return
        self.audio_check = 10.0
        snap = self.sys.snap
        a = snap.get("audio")
        if not a:
            return
        bad = a.get("muted") or a.get("level", 1.0) < 0.02 or (a.get("bt") and snap.get("speakers"))
        if not bad:
            return
        now = time.time()
        if now < self.audio_snooze:
            return
        if self.audio_fix_at and now - self.audio_fix_at < 86400:
            self.audio_snooze = now + 86400
            self.store["audio_snooze_until"] = self.audio_snooze
            save_state(self.store)
            return
        if self.quiet or self.t - self.loud_at < 600 or self.state not in FREE or self.idle_s < 8:
            return
        self.set_state("audiofix")

    def qs_parse(self, raw):
        out = []
        for e in raw.split("~"):
            p = e.split("|")
            if len(p) < 7:
                continue
            try:
                out.append((p[0], p[1], p[2], int(p[3]), int(p[4]), int(p[5]), int(p[6])))
            except ValueError:
                pass
        return out

    def qs_slider(self, items):
        sl = [i for i in items if "Slider" in i[0]]
        if not sl:
            return None
        for i in sl:
            if "olume" in i[1] or "olume" in i[2]:
                return i
        return max(sl, key=lambda i: i[4])

    def qs_output(self, items):
        for i in items:
            n = i[1].lower()
            if "Button" in i[0] and ("sound output" in n or "audio output" in n or "select a sound" in n):
                return i
        s = self.qs_slider(items)
        if s is None:
            return None
        best = None
        for i in items:
            if "Button" in i[0] and i[3] >= s[5] - 6 and i[4] < s[6] and i[6] > s[4]:
                if best is None or i[3] < best[3]:
                    best = i
        return best

    def qs_speaker(self, items):
        spk = (self.sys.snap.get("speakers") or {}).get("name", "").lower()
        words = [w for w in re.split(r"[\s()]+", spk) if len(w) > 3]
        cands = [i for i in items if any(c in i[0] for c in ("ListItem", "RadioButton", "Button"))]
        for i in cands:
            n = i[1].lower()
            if spk and (spk in n or n in spk) and n:
                return i
        for i in cands:
            n = i[1].lower()
            if "speaker" in n and "airpods" not in n and "headphone" not in n:
                return i
        for i in cands:
            n = i[1].lower()
            if words and sum(w in n for w in words) >= max(1, len(words) // 2):
                return i
        return None

    def qs_focused(self):
        if not self.u:
            return False
        fg = self.u.GetForegroundWindow()
        cls = self.win_class(fg)
        title = self.win_text(fg).lower()
        return "ControlCenter" in cls or title in ("quick settings", "control center", "action center") or ("CoreWindow" in cls and "quick" in title)

    def on_audiofix(self):
        self.audio_busy = True
        a = self.sys.snap.get("audio") or {}
        k = self.kw
        k["ph"] = "walk"
        k["bt"] = bool(a.get("bt")) and bool(self.sys.snap.get("speakers"))
        k["level"] = 0.0 if a.get("muted") else float(a.get("level", 0.0))
        k["cur0"] = dadsys.cursor_pos()
        k["spot"] = (self.W - 0.9 * self.S, self.H - 0.3 * self.S)
        k["far"] = False
        pr = dadsys.primary_rect()
        if pr:
            r = self.cross_to(pr[2] - self.mx - 2, pr[3] - self.my - 2)
            if r and self.away_home():
                k["spot"] = (r[2] - 0.9 * self.S, r[3] - 0.3 * self.S)
                k["far"] = True
        self.qs = None

    def af_glide(self, x, y, dur):
        k = self.kw
        k["g0"] = dadsys.cursor_pos()
        k["g1"] = (x, y)
        k["gd"] = dur
        k["exp"] = k["g0"]

    def af_glide_step(self):
        k = self.kw
        cur = dadsys.cursor_pos()
        if math.hypot(cur[0] - k["exp"][0], cur[1] - k["exp"][1]) > 4:
            return None
        e = smooth(self.ph_t / k["gd"])
        x0, y0 = k["g0"]
        x1, y1 = k["g1"]
        x, y = int(round(x0 + (x1 - x0) * e)), int(round(y0 + (y1 - y0) * e))
        dadsys.move_cursor(x, y)
        k["exp"] = (x, y)
        return e >= 1.0

    def af_ask(self):
        self.qs = None
        self.helper.send("Q")

    def af_finish(self, ok):
        k = self.kw
        self.sys.fix(0.3)
        if self.qs_focused():
            dadsys.press_keys(0x1B)
        if not k.get("abort") and WIN:
            dadsys.move_cursor(*k["cur0"])
        self.audio_busy = False
        self.audio_fix_at = time.time()
        self.store["audio_fix_at"] = self.audio_fix_at
        save_state(self.store)
        self.synth_until = self.t + 2.0
        self.set_state("wave", line=self.line("audio_fix"), prio=1)

    def st_audiofix(self, dt):
        k = self.kw
        ph = k["ph"]
        self.ph_t += dt
        q = self.ph_t
        S = self.S
        self.synth_until = self.t + 2.0
        if self.st > (55 if k.get("far") else 30) or (not WIN and ph != "walk"):
            self.af_finish(False)
            return
        if ph == "walk":
            sx, sy = k["spot"]
            fast = k.get("far") and math.hypot(sx - self.x, sy - self.y) > 6 * S
            if self.walk_to(sx, sy, 4.0 if fast else 2.0, dt, free=bool(k.get("far"))) or self.st > (25 if k.get("far") else 8):
                self.go_phase("hop")
            return
        self.yaw_t = 0.35
        if ph == "hop":
            if q > 0.2 and not k.get("jumped"):
                k["jumped"] = True
                self.vh = 3.4
            if q > 0.55 and not k.get("keys"):
                k["keys"] = True
                dadsys.press_keys(0x5B, 0x41)
            if q > 1.6:
                self.af_ask()
                self.go_phase("q1")
            return
        if ph in ("q1", "q2", "q3"):
            if self.qs is None:
                if q > 3.0:
                    k["abort"] = True
                    self.af_finish(False)
                return
            items = self.qs
            self.qs = None
            if ph == "q1" and k["bt"]:
                b = self.qs_output(items)
                if b:
                    self.af_glide((b[3] + b[5]) / 2, (b[4] + b[6]) / 2, 0.7)
                    self.go_phase("to_out")
                    return
            if ph == "q2":
                it = self.qs_speaker(items)
                if it:
                    self.af_glide((it[3] + it[5]) / 2, (it[4] + it[6]) / 2, 0.7)
                    self.go_phase("to_spk")
                    return
            s = self.qs_slider(items)
            if s is None:
                if ph == "q2" and not k.get("reopened"):
                    k["reopened"] = True
                    dadsys.press_keys(0x5B, 0x41)
                    self.go_phase("reopen")
                    return
                self.af_finish(False)
                return
            pad = 10
            L, R_ = s[3] + pad, s[5] - pad
            k["slider"] = (L, R_, (s[4] + s[6]) // 2)
            self.af_glide(L + k["level"] * (R_ - L), (s[4] + s[6]) / 2, 0.6)
            self.go_phase("to_thumb")
            return
        if ph in ("to_out", "to_spk", "to_thumb", "drag"):
            r = self.af_glide_step()
            if r is None:
                k["abort"] = True
                if ph == "drag":
                    dadsys.mouse_button(False)
                self.af_finish(False)
                return
            if not r:
                return
            if ph == "to_thumb":
                dadsys.mouse_button(True)
                L, R_, y = k["slider"]
                self.af_glide(L + 0.3 * (R_ - L), y, 0.8)
                self.go_phase("drag")
                return
            if ph == "drag":
                dadsys.mouse_button(False)
                self.go_phase("done")
                return
            dadsys.mouse_button(True)
            dadsys.mouse_button(False)
            self.go_phase("after_out" if ph == "to_out" else "after_spk")
            return
        if ph == "after_out":
            if q > 0.9:
                self.af_ask()
                self.go_phase("q2")
            return
        if ph == "after_spk":
            if q > 0.7 and not k.get("esc"):
                k["esc"] = True
                if self.qs_focused():
                    dadsys.press_keys(0x1B)
            if q > 1.2:
                self.af_ask()
                self.go_phase("q3")
            return
        if ph == "reopen":
            if q > 1.4:
                self.af_ask()
                self.go_phase("q3")
            return
        if ph == "done":
            if q > 0.5:
                self.af_finish(True)

    def on_sad(self):
        self.yaw_t = 0.0

    def st_sad(self, dt):
        self.yaw_t = 0.0
        if self.st > 2.6:
            self.set_state("idle")

    def on_juggle(self):
        self.last_juggle = self.t
        self.yaw_t = 0.0
        k = self.kw
        k["len"] = random.uniform(12, 22)
        k["t0"] = 0.0
        k["drop_at"] = random.uniform(5, k["len"] - 3) if random.random() < 0.35 else None
        self.balls = True

    def st_juggle(self, dt):
        k = self.kw
        self.yaw_t = 0.0
        d = k.get("drop_at")
        if d is not None and self.st > d + 2.6:
            k["drop_at"] = None
            k["t0"] = self.st
        if self.st > k["len"] and d is None:
            self.balls = None
            self.set_state("idle")

    def juggle_pts(self):
        k = self.kw
        P = 1.5
        tau = self.st - k.get("t0", 0.0)
        pts = []
        d = k.get("drop_at")
        for i in range(3):
            if d is not None and self.st > d:
                u = self.st - d
                if i == 0:
                    if u < 2.0:
                        y = 0.5 - 4.0 * u * u
                        if y < -0.06:
                            u2 = u - math.sqrt(0.56 / 4.0)
                            y = -0.06 + max(0.0, 1.2 * u2 - 3.5 * u2 * u2)
                        pts.append((0.05 + 0.1 * u, y, 0.42 + 0.25 * min(u, 0.8)))
                    else:
                        e = smooth((u - 2.0) / 0.6)
                        pts.append(lerp3((0.25, -0.06, 0.62), (0.22, 0.1, 0.4), e))
                else:
                    pts.append((-0.22 if i == 1 else 0.22, 0.08, 0.4))
                continue
            p = (tau / P + i / 3.0) % 1.0
            if p < 0.4:
                u = p / 0.4
                pts.append((0.22 - 0.44 * u, 0.1 + 2.4 * u * (1 - u), 0.42 + 0.03))
            elif p < 0.5:
                pts.append((-0.22, 0.1 - 0.05 * math.sin(math.pi * (p - 0.4) / 0.1), 0.42))
            elif p < 0.9:
                u = (p - 0.5) / 0.4
                pts.append((-0.22 + 0.44 * u, 0.1 + 2.4 * u * (1 - u), 0.42 - 0.03))
            else:
                pts.append((0.22, 0.1 - 0.05 * math.sin(math.pi * (p - 0.9) / 0.1), 0.42))
        return pts

    def on_read(self):
        self.last_read = self.t
        self.yaw_t = 0.0
        self.kw["len"] = random.uniform(60, 150)
        self.kw["flip"] = random.uniform(4, 8)
        self.kw["laugh"] = random.uniform(10, self.kw["len"] - 5)

    def st_read(self, dt):
        k = self.kw
        self.yaw_t = 0.0
        if self.st > k["flip"] + 0.8:
            k["flip"] = self.st + random.uniform(5, 9)
        if self.st > k["len"]:
            self.poof(self.hand[0] - 0.15 * self.S, self.hand[1], 6, 10)
            self.set_state("idle")

    def flip_q(self):
        k = self.kw
        u = self.st - k.get("flip", 999)
        return u / 0.8 if 0 <= u < 0.8 else None

    def on_breakfast(self):
        S = self.S
        self.clear_props()
        self.kx = clamp(self.W * 0.6, 2.6 * S, self.W - 2.6 * S)
        self.ky = self.H - 0.75 * S
        self.pan = [0.0, 0.0, 0.0]
        self.spat_held = False
        self.hold = None
        self.go_phase("out" if self.x < self.W + 0.5 * S else "fetch")

    def bf_next(self, name):
        self.go_phase(name)
        self.kw["mark"] = False

    def st_breakfast(self, dt):
        k = self.kw
        ph = k["ph"]
        self.ph_t += dt
        q = self.ph_t
        S = self.S
        kx, ky = self.kx, self.ky
        by = ky - 0.78 * S * SP
        px, py = kx - 1.75 * S, ky + 0.3 * S
        sy = py - 0.5 * S * SP
        if self.stove and self.burner > 0 and self.food and random.random() < dt * 3:
            self.steam.append([self.pan_px[0] + random.uniform(-0.12, 0.12) * S, self.pan_px[1], 0.0, random.uniform(-8, 8) * self.sc])
        if ph == "out":
            if self.walk_to(self.W + 1.5 * S, ky, 1.4, dt, free=True):
                self.bf_next("fetch")
        elif ph == "fetch":
            self.yaw_t = -math.pi / 2
            if q > 1.2:
                self.stove = [self.x - 1.0 * S, ky]
                self.plate = {"at": "stove"}
                self.bf_next("push")
        elif ph == "push":
            done = self.walk_to(kx + 1.0 * S, ky, 0.85, dt, free=True)
            self.stove[0] = self.x - 1.0 * S
            if done:
                self.squash = max(self.squash, 0.25)
                self.bf_next("up")
        elif ph == "up":
            if self.walk_to(self.x, by, 1.1, dt, free=True):
                self.bf_next("behind")
        elif ph == "behind":
            if self.walk_to(kx, by, 1.1, dt, free=True):
                self.bf_next("knob")
        elif ph == "knob":
            self.yaw_t = 0.0
            if q > 0.6:
                self.burner = 1.0
            if q > 1.3:
                k["n"] = 0
                self.bf_next("egg")
        elif ph in ("egg", "bacon"):
            self.yaw_t = 0.0
            dur = 1.6 if ph == "egg" else 1.4
            u = q / dur
            self.hold = ph if 0.3 <= u < 0.66 else None
            if u >= 0.66 and not k["mark"]:
                k["mark"] = True
                n = k.get("n", 0)
                spot = (EGG_SPOTS if ph == "egg" else BACON_SPOTS)[n]
                plate = (PLATE_EGG if ph == "egg" else PLATE_BACON)[n]
                self.food.append({"kind": ph, "pan": spot, "plate": plate, "done": 0.0, "grow": 0.0, "air": 0.0, "spin": 0.0, "on": "pan", "s": 0.0, "rot": random.uniform(-0.4, 0.4)})
                self.squash = max(self.squash, 0.15)
            if u >= 1.0:
                k["n"] = k.get("n", 0) + 1
                if k["n"] < 2:
                    self.bf_next(ph)
                elif ph == "egg":
                    k["n"] = 0
                    self.bf_next("bacon")
                else:
                    self.bf_next("spat")
        elif ph == "spat":
            self.yaw_t = 0.0
            if q > 0.35:
                self.spat_held = True
            if q > 0.7:
                self.bf_next("cook")
        elif ph in ("cook", "cook2"):
            self.yaw_t = 0.0
            for f in self.food:
                f["done"] = min(1.0, f["done"] + dt / 10.0)
            if q > (4.5 if ph == "cook" else 2.5):
                k["n"] = 0
                self.bf_next("flip" if ph == "cook" else "plate")
        elif ph == "flip":
            self.yaw_t = 0.0
            u = q / 1.3
            f_ = clamp((u - 0.2) / 0.6, 0.0, 1.0)
            self.pan[1] = 0.12 * math.sin(math.pi * min(1.0, u))
            self.pan[2] = -0.25 * math.sin(math.pi * min(1.0, u))
            for i, f in enumerate(self.food):
                g = clamp(f_ * 1.1 - 0.05 * i, 0.0, 1.0)
                f["air"] = 0.32 * math.sin(math.pi * g)
                f["spin"] = 2 * math.pi * g
                f["done"] = min(1.0, f["done"] + dt / 8.0)
            if u >= 1.0:
                self.pan[1] = self.pan[2] = 0.0
                for f in self.food:
                    f["air"] = f["spin"] = 0.0
                k["n"] = k.get("n", 0) + 1
                self.squash = max(self.squash, 0.2)
                if k["n"] < 2:
                    self.bf_next("flip")
                else:
                    self.bf_next("cook2")
        elif ph == "plate":
            self.yaw_t = 0.0
            u = q / 1.8
            e = math.sin(math.pi * clamp(u, 0.0, 1.0))
            self.pan[0] = -0.12 * e
            self.pan[1] = 0.06 * e
            self.pan[2] = 0.45 * e
            for i, f in enumerate(self.food):
                s = clamp((u - 0.3 - 0.06 * i) / 0.35, 0.0, 1.0)
                f["s"] = s
                f["on"] = "plate" if s >= 1.0 else ("slide" if s > 0 else "pan")
            if u >= 1.0:
                self.pan = [0.0, 0.0, 0.0]
                self.bf_next("off")
        elif ph == "off":
            self.yaw_t = 0.0
            if q > 0.5:
                self.burner = 0.0
                self.spat_held = False
            if q > 1.0:
                self.bf_next("take")
        elif ph == "take":
            self.yaw_t = 0.0
            if q > 0.5:
                self.plate["at"] = "hand"
            if q > 1.0:
                self.bf_next("carry1")
        elif ph == "carry1":
            if self.walk_to(px, by, 1.0, dt, free=True):
                self.bf_next("carry2")
        elif ph == "carry2":
            if self.walk_to(px, sy, 1.0, dt, free=True):
                self.bf_next("down")
        elif ph == "down":
            self.yaw_t = 0.0
            if q > 0.45 and self.plate["at"] == "hand":
                self.plate = {"at": "floor", "x": px, "y": py}
            if q > 0.9:
                self.bf_next("pushgo")
        elif ph == "pushgo":
            if self.walk_to(self.stove[0] - 1.0 * S, ky, 1.3, dt, free=True):
                self.bf_next("pushout")
        elif ph == "pushout":
            self.walk_to(self.W + 3.0 * S, ky, 0.95, dt, free=True)
            self.stove[0] = self.x + 1.0 * S
            if self.stove[0] - 0.5 * S > self.W:
                self.stove = None
                self.bf_next("return")
        elif ph == "return":
            if self.walk_to(px, sy, 1.3, dt, free=True):
                self.bf_next("pick")
        elif ph == "pick":
            self.yaw_t = 0.0
            if q > 0.45:
                self.plate["at"] = "hand"
            if q > 0.9:
                self.bf_next("sit")
        elif ph == "sit":
            self.yaw_t = 0.0
            if q > 0.3:
                self.plate["at"] = "lap"
            if q > 0.7:
                self.bf_next("eat")
        elif ph == "eat":
            self.yaw_t = 0.0
            u = q / 2.2
            if u >= 0.28 and not k["mark"] and self.food:
                k["mark"] = True
                self.food[-1]["on"] = "hand"
            if u >= 0.5 and k["mark"] and self.food and self.food[-1]["on"] == "hand":
                self.food.pop()
                mx, my = self.mouth_px
                for _ in range(4):
                    self.crumbs.append([mx + random.uniform(-6, 6) * self.sc, my + 2 * self.sc, random.uniform(-50, 50) * self.sc, random.uniform(-90, -20) * self.sc, 0.0])
            if u >= 1.0:
                self.bf_next("eat" if self.food else "full")
        elif ph == "full":
            self.yaw_t = 0.0
            if q > 1.6:
                self.bf_next("stand")
        elif ph == "stand":
            self.yaw_t = 0.0
            if q > 0.5 and self.plate["at"] != "floor":
                self.plate = {"at": "floor", "x": self.x, "y": self.y + 0.5 * S * SP}
            if q > 0.9:
                self.bf_next("tubgo")
        elif ph == "tubgo":
            if self.walk_to(-1.4 * S, self.y, 1.5, dt, free=True):
                self.bf_next("tubwait")
        elif ph == "tubwait":
            if q > 1.2:
                self.tub = {"at": "held"}
                self.bf_next("tubback")
        elif ph == "tubback":
            if self.walk_to(self.plate["x"] + 0.5 * S, self.plate["y"] - 0.5 * S * SP, 1.1, dt, free=True):
                self.bf_next("tubdown")
        elif ph == "tubdown":
            self.yaw_t = 0.0
            if q > 0.45 and self.tub["at"] == "held":
                self.tub = {"at": "floor", "x": self.x + 0.12 * S, "y": self.y + 0.68 * S * SP}
            if q > 0.9:
                self.bf_next("dunk")
        elif ph == "dunk":
            self.yaw_t = 0.0
            if 0.35 <= q < 0.9:
                self.plate["at"] = "lhand"
            elif q >= 0.9:
                self.plate["at"] = "tub"
            if q > 1.1:
                self.bf_next("scrub")
        elif ph == "scrub":
            self.yaw_t = 0.0
            if random.random() < dt * 5:
                tx, ty = self.tub["x"], self.tub["y"]
                self.bubbles.append([tx + random.uniform(-0.28, 0.28) * S, ty - 0.2 * S + random.uniform(-0.05, 0.05) * S, random.uniform(2, 4.5) * self.sc, 0.0, random.uniform(0, 6)])
            if q > 4.2:
                self.bf_next("lift")
        elif ph == "lift":
            self.yaw_t = 0.0
            if q > 0.45:
                self.tub = {"at": "held"}
            if q > 0.9:
                self.bf_next("away")
        elif ph == "away":
            if self.walk_to(-1.4 * S, self.y, 1.1, dt, free=True):
                self.bf_next("gone")
        elif ph == "gone":
            self.tub = None
            self.plate = None
            self.food = []
            if q > 1.0:
                self.tx = random.uniform(0.2, 0.4) * self.W
                self.bf_next("home")
        elif ph == "home":
            if self.walk_to(self.tx, self.y, 1.2, dt, free=True):
                self.clamp_pos()
                self.set_state("idle")

    def pose_body(self, st, side, br):
        out = {}
        t = self.t
        k = self.kw
        ph = k.get("ph")
        q = self.ph_t
        sit = 0.0
        crouch = 0.0
        if st == "sad":
            out["lean"] = 0.2 * smooth(self.st / 0.4)
            out["arms"] = [[0.08, 0.15], [0.08, 0.15]]
            out["mouth"] = ("frown", 0.0)
            if self.st > 0.3:
                out["eyes"] = "closed"
        elif st == "nap_wake":
            e = math.sin(clamp((self.st - 0.7) / 1.6, 0.0, 1.0) * math.pi)
            out["arms"] = [[side + 2.4 * e, -0.2 * e], [side + 2.4 * e, -0.2 * e]]
            out["sy"] = 1 + 0.08 * e
            out["lean"] = -0.14 * e
            out["mouth"] = ("yawn", e)
            if e > 0.25:
                out["eyes"] = "closed"
            elif k.get("busy") and self.st > 0.9:
                out["mouth"] = ("o", 0.0)
        elif st == "read":
            sit = min(1.0, self.st * 2.0)
            u = self.st - k.get("laugh", -99)
            if 0 <= u < 1.6:
                out["eyes"] = "happy"
                out["mouth"] = ("open", 0.4 + 0.3 * abs(math.sin(t * 14)))
                out["bob"] = 0.02 * abs(math.sin(t * 14))
        elif st == "juggle":
            d = k.get("drop_at")
            if d is not None and self.st > d:
                u = self.st - d
                out["mouth"] = ("o", 0.0)
                if 1.6 < u < 2.6:
                    crouch = math.sin(math.pi * (u - 1.6))
            elif self.st > k.get("len", 99) - 1.0:
                out["eyes"] = "happy"
        elif st == "audiofix" and ph not in (None, "walk"):
            out["arms"] = [[side, 0.0], [2.5 + 0.15 * math.sin(t * 6), -0.35]]
            out["mouth"] = ("grit", 0.0) if ph in ("drag", "to_thumb") else None
            if out["mouth"] is None:
                del out["mouth"]
        elif st == "breakfast":
            if ph in ("down", "pick", "tubdown", "lift"):
                crouch = math.sin(math.pi * clamp(q / 0.9, 0.0, 1.0))
            elif ph == "sit":
                sit = smooth(q / 0.6)
            elif ph in ("eat", "full"):
                sit = 1.0
                if ph == "full":
                    out["eyes"] = "happy"
                elif 0.5 <= q / 2.2 < 0.9:
                    out["eyes"] = "happy"
                    out["mouth"] = ("open", 0.35 * abs(math.sin(t * 11)))
            elif ph == "stand":
                sit = 1.0 - smooth(q / 0.6)
            elif ph in ("dunk", "scrub"):
                crouch = 0.6
                if ph == "scrub":
                    out["roll"] = 0.05 * math.sin(t * 9)
            elif ph == "flip":
                u = q / 1.3
                if 0.3 < u < 0.8:
                    out["eyes"] = "happy"
                    out["mouth"] = ("open", 0.6)
            elif ph in ("egg", "bacon", "spat", "cook", "cook2", "plate", "off", "take", "knob"):
                out["lean"] = 0.08
        if sit > 0:
            out["bob"] = out.get("bob", 0.0) - 0.08 * sit
            out["feet"] = [[0.0, 0.18 * sit], [0.0, 0.18 * sit]]
            out["lean"] = -0.06 * sit
        if crouch > 0:
            out["bob"] = out.get("bob", 0.0) - 0.12 * crouch
            out["lean"] = 0.3 * crouch
            out["feet"] = [[0.0, -0.05 * crouch], [0.0, 0.05 * crouch]]
        return out

    def pose_aims(self, frame, M):
        st = self.state
        k = self.kw
        ph = k.get("ph")
        q = self.ph_t
        t = self.t
        RL, RR = (-0.3, 0.05, 0.32), (0.3, 0.05, 0.32)
        aims = [None, None]
        eyes = mouth = None
        if st == "juggle":
            w = 2 * math.pi / 0.5
            aims = [(-0.22, 0.08 + 0.04 * math.cos(t * w), 0.4), (0.22, 0.08 + 0.04 * math.cos(t * w + math.pi), 0.4)]
            d = k.get("drop_at")
            if d is not None and self.st > d:
                u = self.st - d
                aims = [(-0.22, 0.08, 0.4), (0.22, 0.08, 0.4)]
                if 1.6 < u < 2.6:
                    aims[1] = lerp3((0.22, 0.08, 0.4), (0.25, -0.05, 0.6), math.sin(math.pi * (u - 1.6)))
            return aims, eyes, mouth
        if st == "read":
            aims = [(-0.15, 0.02, 0.42), (0.15, 0.02, 0.42)]
            fq = self.flip_q()
            if fq is not None:
                aims[1] = track([(0.0, (0.15, 0.02, 0.42)), (0.25, (0.16, 0.1, 0.36)), (0.75, (-0.08, 0.1, 0.36)), (1.0, (0.15, 0.02, 0.42))], fq)
            return aims, eyes, mouth
        if st != "breakfast":
            return aims, eyes, mouth
        sr = self.wroot(*self.stove) if self.stove else None

        def at(p):
            return inv_pt(frame, sr(p))

        def fl(px, py, h=0.0):
            return inv_pt(frame, CAM(self.wpt(px, py, h)))

        held = [(-0.1, 0.12, 0.48), (0.1, 0.12, 0.48)]
        tubh = [(-0.24, 0.0, 0.52), (0.24, 0.0, 0.52)]
        if ph in ("push", "pushout"):
            return [(-0.15, 0.22, 0.5), (0.15, 0.22, 0.5)], eyes, mouth
        if ph in ("carry1", "carry2"):
            return held, eyes, mouth
        if ph in ("tubback", "away"):
            return tubh, eyes, mouth
        if sr is not None and ph in ("knob", "egg", "bacon", "spat", "cook", "cook2", "flip", "plate", "off", "take"):
            px_ = self.pan_xf(sr)
            handle = inv_pt(frame, px_((0.34, 0.035, 0.0)))
            pan_c = at(PAN0)
            knob = at(KNOB)
            aims = [RL, RR]
            if ph == "knob":
                aims[1] = track([(0.0, RR), (0.4, knob), (0.7, knob), (1.0, RR)], q / 1.3)
            elif ph in ("egg", "bacon"):
                dur = 1.6 if ph == "egg" else 1.4
                spot = (EGG_SPOTS if ph == "egg" else BACON_SPOTS)[min(1, k.get("n", 0))]
                above = inv_pt(frame, px_((spot[0], 0.2, spot[1])))
                tap = inv_pt(frame, px_((spot[0], 0.12, spot[1])))
                aims[0] = track([(0.0, RL), (0.3, (-0.45, -0.08, 0.22)), (0.5, above), (0.6, above), (0.66, tap), (0.72, above), (1.0, RL)], q / dur)
                aims[1] = handle
            elif ph == "spat":
                aims[0] = track([(0.0, RL), (0.35, at(SPAT_REST)), (1.0, add(pan_c, (0.0, 0.15, 0.0)))], q / 0.7)
                aims[1] = handle
            elif ph in ("cook", "cook2"):
                if self.food:
                    f = self.food[int(t * 1.2) % len(self.food)]
                    tgt = inv_pt(frame, px_((f["pan"][0], 0.14 - 0.05 * abs(math.sin(t * 7)), f["pan"][1])))
                    aims[0] = tgt
                aims[1] = handle
            elif ph == "flip":
                aims[0] = (-0.32, 0.25, 0.36)
                aims[1] = handle
            elif ph == "plate":
                aims[0] = at(add(PLATE_ON, (0.05, 0.16, 0.0)))
                aims[1] = handle
            elif ph == "off":
                aims[1] = track([(0.0, handle), (0.4, knob), (0.6, knob), (1.0, RR)], q)
                aims[0] = track([(0.0, at(add(PAN0, (0.0, 0.15, 0.0)))), (0.5, at(SPAT_REST)), (1.0, RL)], q)
            elif ph == "take":
                pl, pr = at(add(PLATE_ON, (-0.12, 0.03, 0.0))), at(add(PLATE_ON, (0.12, 0.03, 0.0)))
                aims = [track([(0.0, RL), (0.45, pl), (1.0, held[0])], q), track([(0.0, RR), (0.45, pr), (1.0, held[1])], q)]
            return aims, eyes, mouth
        if ph in ("down", "pick", "stand") and self.plate:
            p = self.plate
            if p["at"] == "floor":
                fx, fy = p["x"], p["y"]
            else:
                fx, fy = self.x, self.y + 0.5 * self.S * SP
            fpl, fpr = fl(fx - 0.12 * self.S, fy, 0.03), fl(fx + 0.12 * self.S, fy, 0.03)
            if ph == "down":
                return [track([(0.0, held[0]), (0.45, fpl), (1.0, RL)], q / 0.9), track([(0.0, held[1]), (0.45, fpr), (1.0, RR)], q / 0.9)], eyes, mouth
            if ph == "pick":
                return [track([(0.0, RL), (0.45, fpl), (1.0, held[0])], q / 0.9), track([(0.0, RR), (0.45, fpr), (1.0, held[1])], q / 0.9)], eyes, mouth
            lap = [(-0.14, -0.04, 0.44), (0.14, -0.04, 0.44)]
            return [track([(0.0, lap[0]), (0.5, fpl), (1.0, RL)], q / 0.9), track([(0.0, lap[1]), (0.5, fpr), (1.0, RR)], q / 0.9)], eyes, mouth
        if ph == "sit":
            lap = [(-0.14, -0.04, 0.44), (0.14, -0.04, 0.44)]
            return [lerp3(held[0], lap[0], smooth(q / 0.6)), lerp3(held[1], lap[1], smooth(q / 0.6))], eyes, mouth
        if ph in ("eat", "full"):
            aims[0] = (-0.14, -0.04, 0.44)
            if ph == "full":
                aims[1] = (0.12, -0.14 + 0.03 * math.sin(t * 12), 0.42)
            else:
                rest = (0.26, -0.02, 0.38)
                dish = (0.03, 0.0, 0.44)
                bite = (M[0] + 0.05, M[1] - 0.02, M[2] + 0.09)
                aims[1] = track([(0.0, rest), (0.18, add(dish, (0.0, 0.08, 0.0))), (0.28, dish), (0.45, bite), (0.55, bite), (0.85, rest)], q / 2.2)
            return aims, eyes, mouth
        if self.tub and self.tub.get("at") == "floor":
            tx, ty = self.tub["x"], self.tub["y"]
            ttop = fl(tx, ty, 0.2)
            if ph == "tubdown":
                return [track([(0.0, tubh[0]), (0.45, add(ttop, (-0.22, -0.05, 0.0))), (1.0, RL)], q / 0.9), track([(0.0, tubh[1]), (0.45, add(ttop, (0.22, -0.05, 0.0))), (1.0, RR)], q / 0.9)], eyes, mouth
            if ph == "dunk":
                pf = fl(self.plate["x"], self.plate["y"], 0.03)
                return [track([(0.0, RL), (0.35, pf), (0.9, ttop), (1.1, ttop)], q), RR], eyes, mouth
            if ph == "scrub":
                a = math.sin(t * 9)
                return [add(ttop, (-0.08 + 0.06 * a, -0.04, 0.03 * a)), add(ttop, (0.08 - 0.06 * a, -0.04, -0.03 * a))], eyes, mouth
            if ph == "lift":
                return [track([(0.0, RL), (0.45, add(ttop, (-0.22, -0.05, 0.0))), (1.0, tubh[0])], q / 0.9), track([(0.0, RR), (0.45, add(ttop, (0.22, -0.05, 0.0))), (1.0, tubh[1])], q / 0.9)], eyes, mouth
        if ph == "lift" and self.tub:
            return tubh, eyes, mouth
        return aims, eyes, mouth

    def pan_xf(self, sr):
        dx, lift, tilt = self.pan
        return sr * T(PAN0[0] + dx, PAN0[1] + lift, PAN0[2]) * R(rot_z(tilt))

    def plate_xf(self, frame, arm_xf):
        p = self.plate
        if p is None:
            return None
        a = p["at"]
        if a == "stove" and self.stove:
            return self.wroot(*self.stove) * T(*PLATE_ON)
        if a == "hand":
            return Xf(frame.m, frame((0.0, 0.1, 0.5)))
        if a == "lap":
            return Xf(frame.m, frame((0.0, -0.07, 0.44)))
        if a == "lhand":
            return Xf(frame.m, arm_xf[0]((0.0, -0.36, 0.0)))
        if a == "floor":
            return self.wroot(p["x"], p["y"])
        if a == "tub" and self.tub:
            return self.tub_xf(frame) * T(0.0, 0.1, 0.06) * R(rot_x(-1.1))
        return None

    def tub_xf(self, frame):
        if self.tub["at"] == "held":
            return Xf(frame.m, frame((0.0, -0.12, 0.56)))
        return self.wroot(self.tub["x"], self.tub["y"])

    def food_unit(self, f, panx, platex, arm_xf, frame):
        g = 1.0
        if f["on"] == "pan" and panx is not None:
            base = panx * T(f["pan"][0], 0.03 + f["air"], f["pan"][1])
        elif f["on"] == "slide" and panx is not None and platex is not None:
            a = panx((f["pan"][0], 0.03, f["pan"][1]))
            b = platex((f["plate"][0], 0.025, f["plate"][1]))
            s = smooth(f["s"])
            p = lerp3(a, b, s)
            base = Xf(platex.m, (p[0], p[1] + 0.12 * math.sin(math.pi * s), p[2]))
        elif f["on"] == "hand":
            base = Xf(frame.m, arm_xf[1]((0.0, -0.36, 0.0)))
            g = 0.55
        elif platex is not None:
            base = platex * T(f["plate"][0], 0.025, f["plate"][1])
        else:
            return None
        m = m_mul(base.m, m_mul(rot_x(f["spin"]), m_mul(rot_y(f["rot"]), scl(g, g, g))))
        xf = Xf(m, base.t)
        if f["kind"] == "egg":
            mem = [(self.m_egg, xf, 2), (self.m_yolk, xf, 3)]
        else:
            mem = [(self.m_bacon[min(3, int(f["done"] * 4))], xf, 2)]
        return mem, xf((0.0, 0.0, 0.0))[2]

    def prop_units(self, U, frame, arm_xf):
        S = self.S
        st = self.state
        if self.balls and st == "juggle":
            for i, p in enumerate(self.juggle_pts()):
                c = frame(p)
                U.append(([(self.m_balls[i], Xf(frame.m, c), 0)], c[2] + 0.3, False))
        if st == "read":
            bp = frame((0.0, 0.08, 0.46))
            bm = m_mul(frame.m, rot_x(-0.35))
            bxf = Xf(bm, bp)
            mem = [(m, bxf, L) for m, L in self.m_book]
            fq = self.flip_q()
            if fq is not None:
                ang = 0.4 + (math.pi - 0.8) * smooth(fq)
                mem.append((self.m_page, Xf(m_mul(bm, rot_y(ang)), bp), 2))
            U.append((mem, bp[2] + 0.4, False))
        sr = None
        panx = None
        if self.stove:
            sr = self.wroot(*self.stove)
            mem = [(m, sr, L) for m, L in self.m_stove]
            mem.append((self.m_burner[1 if self.burner > 0.5 else 0], sr, 1))
            U.append((mem, sr((0.0, 0.3, 0.0))[2], False))
            panx = self.pan_xf(sr)
            pm = [(self.m_pan, panx, 0), (self.m_handle, panx, 1)]
            U.append((pm, panx((0.0, 0.0, 0.0))[2] + 0.05, False))
            pc = panx((0.0, 0.06, 0.0))
            self.pan_px = (self.x + pc[0] * S, self.y - pc[1] * S)
            if self.spat_held:
                hp = arm_xf[0]((0.0, -0.33, 0.0))
                spx = Xf(m_mul(frame.m, rot_x(-0.7)), hp)
                U.append(([(m, spx, 0) for m in self.m_spat], hp[2] + 0.3, False))
            else:
                spx = sr * T(*SPAT_REST) * R(rot_z(math.pi / 2)) * R(rot_y(0.5))
                U.append(([(m, spx, 0) for m in self.m_spat], spx((0.0, 0.0, 0.0))[2] + 0.06, False))
        if self.hold in ("egg", "bacon") and st == "breakfast":
            hp = arm_xf[0]((0.0, -0.36, 0.0))
            mesh = self.m_rawegg if self.hold == "egg" else self.m_bacon[0]
            U.append(([(mesh, Xf(m_mul(frame.m, rot_x(0.6 if self.hold == "bacon" else 0.0)), hp), 0)], hp[2] + 0.3, False))
        platex = self.plate_xf(frame, arm_xf)
        tubx = self.tub_xf(frame) if self.tub else None
        if tubx is not None:
            U.append(([(self.m_tub, tubx, 0)], tubx((0.0, 0.1, 0.0))[2] + (0.3 if self.tub["at"] == "held" else 0.0), False))
        if platex is not None:
            pmem = [(self.m_plate, platex, 0)]
            for f in self.food:
                if f["on"] == "plate":
                    r = self.food_unit(f, panx, platex, arm_xf, frame)
                    if r:
                        pmem += r[0]
            extra = 0.3 if self.plate["at"] in ("hand", "lap", "lhand") else (0.12 if self.plate["at"] == "tub" else 0.0)
            U.append((pmem, platex((0.0, 0.0, 0.0))[2] + extra, False))
        for f in self.food:
            if f["on"] != "plate" or platex is None:
                r = self.food_unit(f, panx, platex, arm_xf, frame)
                if r:
                    U.append((r[0], r[1] + 0.2, False))

    def start_held(self):
        if self.state == "grab":
            self.last_steal = self.t
        self.end_activity()
        self.unlock_cursor()
        px, py = self.press
        self.offx = self.x - px
        self.offy = self.y - self.h * self.S * CP - py
        self.set_state("held")
        self.samples = []
        self.dangle = 0.0
        self.dangle_v = 0.0
        self.say(self.line("held"))

    def st_held(self, dt):
        cx, cy = self.cursor()
        self.samples.append((self.t, cx, cy))
        self.samples = [s for s in self.samples if self.t - s[0] < 0.12]
        vx = 0.0
        if len(self.samples) > 1:
            a, b = self.samples[0], self.samples[-1]
            if b[0] > a[0]:
                vx = (b[1] - a[1]) / (b[0] - a[0])
        self.h = 0.45
        self.vh = 0.0
        self.x = cx + self.offx
        self.y = cy + self.offy + self.h * self.S * CP
        target = clamp(-vx * 0.0009 / self.sc, -0.8, 0.8)
        self.dangle_v += ((target - self.dangle) * 70 - self.dangle_v * 7) * dt
        self.dangle += self.dangle_v * dt
        self.yaw_t = 0.0

    def throw(self):
        vx = vy = 0.0
        if len(self.samples) > 1:
            a, b = self.samples[0], self.samples[-1]
            if b[0] > a[0]:
                vx = (b[1] - a[1]) / (b[0] - a[0])
                vy = (b[2] - a[2]) / (b[0] - a[0])
        sp = math.hypot(vx, vy)
        cap = 4000 * self.sc
        if sp > cap:
            vx, vy, sp = vx * cap / sp, vy * cap / sp, cap
        self.tvx, self.tvy = vx, vy
        self.vh = min(6.0, 0.8 + sp / (600 * self.sc))
        self.spinv = clamp(vx / (110 * self.sc), -16, 16)
        self.power = sp
        self.wall_said = False
        self.set_state("thrown")
        if sp > 700 * self.sc:
            self.say(self.line("thrown"))

    def st_thrown(self, dt):
        self.x += self.tvx * dt
        self.y += self.tvy * dt
        k = math.exp(-(0.35 if self.h > 0 else 4.0) * dt)
        self.tvx *= k
        self.tvy *= k
        self.yaw += self.spinv * dt
        self.spinv *= math.exp(-1.3 * dt)
        lo_x, hi_x = 0.5 * self.S, self.W - 0.5 * self.S
        lo_y, hi_y = 1.5 * self.S, self.H - 0.12 * self.S
        hit = False
        if self.x < lo_x:
            self.x, self.tvx, hit = lo_x, abs(self.tvx) * 0.6, True
        elif self.x > hi_x:
            self.x, self.tvx, hit = hi_x, -abs(self.tvx) * 0.6, True
        if self.y < lo_y:
            self.y, self.tvy, hit = lo_y, abs(self.tvy) * 0.6, True
        elif self.y > hi_y:
            self.y, self.tvy, hit = hi_y, -abs(self.tvy) * 0.6, True
        if hit:
            self.squash = max(self.squash, 0.6)
            if not self.wall_said and math.hypot(self.tvx, self.tvy) > 400 * self.sc:
                self.wall_said = True
                self.say(self.line("wall"))
        if self.h == 0 and self.vh == 0 and math.hypot(self.tvx, self.tvy) < 30 * self.sc:
            self.yaw = wrap(self.yaw)
            self.yaw_t = self.yaw
            if self.power > 900 * self.sc or abs(self.spinv) > 4:
                self.set_state("dizzy")
            else:
                if self.power > 150 * self.sc or random.random() < 0.5:
                    self.say(self.line("drop"))
                self.set_state("idle")

    def st_dizzy(self, dt):
        if self.st > 0.6 and not self.kw.get("said"):
            self.kw["said"] = True
            self.say(self.line("dizzy"))
        if self.st > 3.0:
            self.set_state("idle")

    def quit(self):
        if self.state == "leave":
            return
        self.end_activity()
        self.unlock_cursor()
        if not self.visible():
            self.x, self.y = self.W * 0.5, self.H * 0.7
        self.set_state("leave")
        self.say(self.line("bye"))

    def st_leave(self, dt):
        self.yaw_t = 0.0
        if self.st > 2.2:
            self.alive = False

    def poke(self):
        if self.state == "pc_sleep" and self.kw.get("ph") in ("go", "in", "night"):
            self.say(self.line("sl_stay"))
            self.set_state("idle")
            return
        if self.state == "sleep":
            self.wake(True)
            return
        if self.state == "watch":
            self.say(self.line("shh"), voice=False)
            return
        if self.state not in POKE_CHASE:
            return
        if self.h == self.floor:
            self.vh = 2.2
        self.say(self.line("poke"))
        self.set_state("idle")
        self.yaw_t = 0.0

    def on_press(self, e):
        if self.state in ("leave", "thrown", "grab", "audiofix") or self.state.startswith("pc_"):
            return
        ex, ey = self.ev(e)
        if self.ex_click(ex, ey):
            return
        self.press = (ex, ey)

    def on_motion(self, e):
        ex, ey = self.ev(e)
        if self.note_drag:
            n, ox, oy = self.note_drag
            n.move_to(ex - ox, ey - oy)
            return
        if self.press and self.state != "held":
            if math.hypot(ex - self.press[0], ey - self.press[1]) > 6 * self.sc:
                self.start_held()

    def on_release(self, e):
        if self.note_drag:
            self.note_drag = None
            return
        if self.press:
            if self.state == "held":
                self.throw()
            else:
                self.poke()
            self.press = None

    def on_bed(self, e):
        if not self.bed_out:
            return
        if self.state in ("sleep", "to_bed"):
            if self.state == "to_bed":
                self.nap_for = 300.0
            return
        if self.state not in POKE_CHASE or not self.visible():
            return
        self.end_activity()
        self.set_state("to_bed", dur=300.0, line=self.line("bed_long"))

    def note_at(self):
        items = self.cv.find_withtag("current")
        if not items:
            return None
        for tag in self.cv.gettags(items[0]):
            for n in self.notes:
                if n.tag == tag:
                    return n
        return None

    def on_note_press(self, e):
        n = self.note_at()
        if n is None:
            return
        if n is self.carry:
            self.carry = None
            self.say(self.line("note_stolen"))
            self.set_state("idle")
            self.clamp_pos()
        ex, ey = self.ev(e)
        self.note_drag = (n, ex - n.x, ey - n.y)
        self.cv.tag_raise(n.tag)

    def on_note_double(self, e):
        n = self.note_at()
        if n is None:
            return
        self.note_drag = None
        if n is self.carry:
            self.carry = None
        for _ in range(8):
            self.puffs.append([n.x + random.uniform(-12, 12) * self.sc, n.y + random.uniform(-12, 12) * self.sc, 0.0])
        n.destroy()
        self.notes.remove(n)
        if self.state in FREE:
            self.say(self.line("note_gone"), voice=False)
            self.set_state("sad")

    def on_menu(self, e):
        self.render()
        if self.ov is not None:
            self.ov.popup(self.menu, self.end_preview)
            return
        try:
            self.menu.tk_popup(int(e.x_root + 0.75 * self.S), int(e.y_root - 0.6 * self.S))
        finally:
            self.menu.grab_release()
            self.end_preview()

    def preview_outfit(self, slot, menu, opts):
        try:
            i = menu.index("active")
        except tk.TclError:
            i = None
        if i is None or not 0 <= i < len(opts):
            self.end_preview()
            return
        o = dict(self.outfit)
        o[slot] = opts[i][1]
        if o == getattr(self, "previewing", None) or o == self.outfit and not getattr(self, "previewing", None):
            return
        self.previewing = o
        self.apply_outfit(o)
        self.show_now()

    def end_preview(self):
        if getattr(self, "previewing", None):
            self.previewing = None
            self.apply_outfit()
            self.show_now()

    def show_now(self):
        try:
            self.build()
            self.render()
            self.cv.update_idletasks()
        except tk.TclError:
            pass

    def pick_size(self):
        self.size = self.v_size.get()
        self.store["size"] = self.size
        save_state(self.store)
        self.S = SIZES[self.size] * self.sc
        self.ow = max(2, int(round(3.2 * self.S / 84)))
        self.set_bed(self.bed_home() if self.bed_out else None)
        if self.state in FREE:
            self.clamp_pos()
            self.say(self.line("size_" + self.size))
            self.vh = max(self.vh, 2.4)

    def pick_outfit(self, slot):
        self.previewing = None
        self.outfit[slot] = self.v_slots[slot].get()
        self.outfit_changed(self.outfit[slot] == "none")

    def strip_outfit(self):
        for slot, _, _ in SLOTS:
            self.outfit[slot] = OUTFIT0[slot]
            self.v_slots[slot].set(OUTFIT0[slot])
        self.outfit_changed(True)

    def outfit_changed(self, off):
        self.store["outfit"] = dict(self.outfit)
        save_state(self.store)
        self.apply_outfit()
        if self.state in FREE or self.state == "wave":
            self.end_activity()
            self.set_state("wave", line=self.line("outfit_off" if off else "outfit_on"))

    def apply_outfit(self, o=None):
        o = o or self.outfit
        cloth = []
        R0 = BODY_R
        hat = o["hat"]
        if hat == "beanie":
            cloth.append((tint(shell(R0, 0, 52, 4, [(72, 112, 192)], grow=1.06), lambda c: (72, 112, 192)), 1))
            cloth.append((shell(R0, 50, 64, 2, [(236, 236, 240), (214, 214, 222)], grow=1.1), 2))
        elif hat == "cap":
            cloth.append((shell(R0, 0, 56, 4, [(214, 62, 62)], grow=1.06), 1))
            cloth.append((ellipsoid(0.24, 0.03, 0.2, 10, 3, (190, 50, 50), 0.0, (0.0, 0.29, 0.42)), 2, 0.0))
        elif hat == "tophat":
            cloth.append((moved(bucket(0.27, 0.27, 0.38, 12, side=((44, 40, 46), (50, 46, 52)), top=(56, 52, 58), bot=(44, 40, 46)), T(0.0, 0.42, 0.0)), 1, 0.5))
            cloth.append((moved(bucket(0.275, 0.275, 0.07, 12, side=((196, 52, 60), (196, 52, 60)), top=(56, 52, 58), bot=(196, 52, 60)), T(0.0, 0.47, 0.0)), 2, 0.52))
            cloth.append((ellipsoid(0.42, 0.025, 0.38, 14, 3, (44, 40, 46), 0.0, (0.0, 0.43, 0.0)), 1, 0.48))
        elif hat == "party":
            cloth.append((moved(bucket(0.22, 0.012, 0.44, 10, side=((110, 196, 232), (250, 204, 72)), top=(250, 204, 72), bot=(110, 196, 232)), T(0.0, 0.4, 0.0)), 1, 0.5))
        elif hat == "crown":
            cloth.append((shell(R0, 18, 34, 2, [(244, 198, 70), (222, 170, 50)], grow=1.08), 1))
            for i in range(5):
                a = 2 * math.pi * i / 5
                cloth.append((ellipsoid(0.035, 0.07, 0.035, 5, 3, (244, 198, 70), 0.0, (0.27 * math.sin(a), 0.5, 0.24 * math.cos(a))), 2))
                cloth.append((ellipsoid(0.028, 0.028, 0.02, 5, 3, (210, 40, 70), 0.0, (0.29 * math.sin(a + 0.63), 0.42, 0.26 * math.cos(a + 0.63))), 2))
        elif hat == "bow":
            for sgn in (-1, 1):
                cloth.append((moved(ellipsoid(0.1, 0.06, 0.035, 8, 4, (240, 120, 170)), T(0.3 + sgn * 0.08, 0.36 + sgn * 0.02, 0.18) * R(rot_y(0.6)) * R(rot_z(sgn * 0.25))), 2, 0.0))
            cloth.append((ellipsoid(0.035, 0.035, 0.035, 6, 3, (222, 92, 146), 0.0, (0.3, 0.36, 0.2)), 3, 0.01))
        top = o["top"]
        sleeve = None
        decals = []
        if top == "hoodie":
            cloth.append((shell(R0, 106, 172, 5, [(94, 104, 130)], grow=1.045), 1))
            cloth.append((ellipsoid(0.3, 0.16, 0.13, 10, 5, (82, 92, 118), 0.0, (0.0, 0.1, -0.42)), 1, 0.0))
            sleeve = (94, 104, 130)
            decals.append(("pocket", (76, 86, 110)))
            decals.append(("strings", (236, 236, 240)))
        elif top == "sweater":
            cloth.append((shell(R0, 106, 170, 6, [(204, 70, 70), (204, 70, 70), (244, 236, 224)], grow=1.045), 1))
            sleeve = (204, 70, 70)
        elif top == "scarf":
            cloth.append((shell(R0, 101, 117, 2, [(58, 150, 112), (236, 236, 228)], grow=1.1), 2))
            cloth.append((moved(box(0.0, -0.12, 0.0, 0.065, 0.12, 0.025, (58, 150, 112)), T(-0.17, -0.12, 0.46) * R(rot_x(-0.25)) * R(rot_z(-0.12))), 3, 0.02))
        elif top == "bowtie":
            decals.append(("bowtie", (204, 40, 64)))
        if o["face"] == "glasses":
            decals.append(("glasses", (40, 34, 31)))
        elif o["face"] == "shades":
            decals.append(("shades", (26, 26, 32)))
        self.cloth = cloth
        self.cloth_decals = decals
        self.hat_lift = HAT_LIFT.get(hat, 0.0)
        self.hide_stalk = hat in ("tophat", "party")
        arm = ellipsoid(0.085, 0.16, 0.085, 10, 7, IVORY, 0.0, (0.0, -0.15, 0.0))
        if sleeve:
            tint(arm, lambda c: IVORY if c[1] < -0.23 else sleeve)
        self.m_arm = arm
        foot = ellipsoid(0.13, 0.075, 0.18, 10, 6, CLAY, 0.0, (0.0, 0.075, 0.05))
        if o["shoes"] == "sneakers":
            tint(foot, lambda c: (214, 60, 60) if c[1] < 0.035 else ((250, 250, 250) if c[2] < 0.15 else (214, 60, 60)))
        elif o["shoes"] == "boots":
            tint(foot, lambda c: (70, 46, 34) if c[1] < 0.035 else (132, 86, 54))
        self.m_foot = foot

    def toggle_voice(self):
        self.helper.on = self.v_voice.get()
        if self.helper.on:
            self.say(self.line("voice_on"))
        else:
            self.helper.hush()

    def toggle_listen(self):
        self.mic.on = bool(self.v_listen.get())
        self.store["listen"] = self.mic.on
        save_state(self.store)
        if not self.mic.on:
            self.mic.last_talk = 0.0

    def clear_notes(self):
        for n in self.notes:
            n.destroy()
        self.notes = []
        self.carry = None
        self.note_drag = None

    def show_controls(self):
        w = getattr(self, "ctl_win", None)
        if w is not None:
            try:
                w.deiconify()
                w.lift()
                w.focus_force()
                return
            except tk.TclError:
                self.ctl_win = None
        bg, card, ink, sub, accent = "#fbf7f1", "#f1e8da", "#2b2522", "#6b6259", "#d97757"
        w = tk.Toplevel(self.root)
        self.ctl_win = w
        dialogize(w)
        w.title("Controls")
        w.configure(bg=bg)
        w.attributes("-topmost", True)
        w.resizable(False, False)

        def gone():
            self.ctl_win = None
            w.destroy()

        w.protocol("WM_DELETE_WINDOW", gone)
        w.bind("<Escape>", lambda e: gone())
        head = tk.Frame(w, bg=accent)
        head.pack(fill="x")
        tk.Label(head, text="How to play with Claude", font=("Segoe UI", 15, "bold"), bg=accent, fg="white", padx=18, pady=10).pack(anchor="w")
        body = tk.Frame(w, bg=bg, padx=16, pady=8)
        body.pack(fill="both")
        cols = [tk.Frame(body, bg=bg), tk.Frame(body, bg=bg)]
        cols[0].grid(row=0, column=0, sticky="n", padx=(0, 10))
        cols[1].grid(row=0, column=1, sticky="n")
        for i, (section, rows) in enumerate(controls()):
            col = cols[0 if i < (3 if WIN else 2) else 1]
            tk.Label(col, text=section, font=("Segoe UI", 11, "bold"), bg=bg, fg=accent).pack(anchor="w", pady=(10, 4))
            box = tk.Frame(col, bg=card, padx=10, pady=6)
            box.pack(fill="x")
            box.grid_columnconfigure(0, minsize=175)
            for r, (key, what) in enumerate(rows):
                tk.Label(box, text=key, font=("Segoe UI", 9, "bold"), bg=card, fg=ink, anchor="w", justify="left", wraplength=170).grid(row=r, column=0, sticky="nw", pady=3, padx=(0, 10))
                tk.Label(box, text=what, font=("Segoe UI", 9), bg=card, fg=sub, anchor="w", justify="left", wraplength=230).grid(row=r, column=1, sticky="nw", pady=3)
        foot = tk.Frame(w, bg=bg, pady=10)
        foot.pack(fill="x")
        tk.Button(foot, text="Got it", command=gone, font=("Segoe UI", 10, "bold"), bg=accent, fg="white", activebackground="#c4643f", activeforeground="white", relief="flat", padx=18, pady=4, cursor="hand2").pack()
        w.update_idletasks()
        ww, wh = w.winfo_reqwidth(), w.winfo_reqheight()
        x = self.mx + max(0, (self.W - ww) // 2) if hasattr(self, "mx") else max(0, (self.root.winfo_screenwidth() - ww) // 2)
        y = self.my + max(0, (self.H - wh) // 2) if hasattr(self, "my") else max(0, (self.root.winfo_screenheight() - wh) // 2)
        w.geometry("+%d+%d" % (x, y))
        w.focus_force()

    def menu_cmd(self, name):
        self.user_at = self.t
        if name == "controls":
            self.show_controls()
            return
        if name == "collection":
            self.ex_collection()
            return
        if name == "toggle_voice":
            self.v_voice.set(not self.helper.on)
            self.toggle_voice()
            return
        if name == "toggle_listen":
            self.v_listen.set(not self.mic.on)
            self.toggle_listen()
            return
        if name == "toggle_auto":
            self.v_auto.set(not self.autostart)
            self.toggle_auto()
            return
        if name == "clear":
            self.clear_notes()
            return
        if name == "quit":
            self.quit()
            return
        if self.state in ("leave", "held", "thrown", "pc_off", "pc_off_cancel", "pc_sleep", "pc_restart", "audiofix"):
            return
        if self.state == "watch" and name == "drink":
            self.break_force = "drink"
            self.set_state("break_out")
            return
        self.end_activity()
        self.unlock_cursor()
        self.press = None
        if self.away_home():
            self.x = clamp(self.x, 0.6 * self.S, self.W - 0.6 * self.S)
            self.y = clamp(self.y, 1.5 * self.S, self.H - 0.12 * self.S)
            self.go_home_area()
        if self.carry_item == "bucket":
            self.lap_k = 0.0
        self.carry_item = None
        if not self.visible() or self.state in ("fetch_wait", "couch_wait", "break_wait", "drink_wait"):
            self.x = clamp(self.x, 0.6 * self.S, self.W - 0.6 * self.S)
            self.y = clamp(self.y, 0.4 * self.H, self.H - 0.45 * self.S)
        if self.h > 0:
            self.vh = max(self.vh, 2.4)
        if name == "bed":
            self.start_routine("nap", menu=True)
        elif name == "couch":
            self.start_routine("couch", menu=True)
        elif name in ("breakfast", "juggle", "read", "audiofix"):
            self.set_state(name)
        elif name.startswith("ex:"):
            self.ex_start(name[3:])
        elif name in ("drink", "dance", "wave", "come", "fetch", "pc_off", "pc_sleep", "pc_restart"):
            self.set_state({"drink": "drink_go"}.get(name, name))

    def on_drink_go(self):
        self.drink_silent = bool(self.kw.get("silent"))
        if not self.drink_silent:
            self.say(self.line("drink_go"))
        self.side = -1 if self.x < self.W / 2 else 1
        self.tx = -1.2 * self.S if self.side < 0 else self.W + 1.2 * self.S
        self.ty = clamp(self.y, 0.45 * self.H, self.H - 0.5 * self.S)

    def st_drink_go(self, dt):
        if self.walk_to(self.tx, self.ty, 1.8, dt, free=True):
            self.set_state("drink_wait")

    def st_drink_wait(self, dt):
        if self.st > 2.5:
            self.carry_item = "mug"
            self.set_state("drink_back")

    def on_drink_back(self):
        self.tx = (0.28 if self.side < 0 else 0.72) * self.W + random.uniform(-0.08, 0.08) * self.W

    def st_drink_back(self, dt):
        if self.walk_to(self.tx, self.ty, 1.3, dt, free=True):
            self.set_state("drink_sip")

    def on_drink_sip(self):
        self.yaw_t = 0.0
        if not self.drink_silent:
            self.say(self.line("drink_back"))

    def st_drink_sip(self, dt):
        self.yaw_t = 0.0
        if self.st > 7.3 and not self.kw.get("done"):
            self.kw["done"] = True
            if not self.drink_silent:
                self.say(self.line("drink_done"))
        if self.st > 8.8:
            if self.carry_item == "mug":
                self.poof(self.hand[0], self.hand[1], 6, 8)
            else:
                self.toss_cup()
            self.carry_item = None
            self.set_state("idle")

    def toss_cup(self):
        hx, hy = self.hand
        self.flyer = [hx, self.y + 0.05 * self.S, (self.y - hy) / (self.S * CP), random.choice((-1, 1)) * 1.6 * self.S, -1.4 * self.S, 5.0, 0.0]
        self.vh = max(self.vh, 1.8)

    def on_come(self):
        self.say(self.line("come"))
        cx, cy = self.cursor()
        if not self.onscreen(cx, cy):
            self.cross_to(cx, cy)

    def st_come(self, dt):
        cx, cy = self.cursor()
        x0, y0, x1, y1 = self.area
        tx = clamp(cx, x0 + 0.6 * self.S, x1 - 0.6 * self.S)
        ty = clamp(cy + 0.75 * self.S, y0 + 1.5 * self.S, y1 - 0.2 * self.S)
        far = self.away_home()
        if self.walk_to(tx, ty, 4.0 if far and math.hypot(tx - self.x, ty - self.y) > 6 * self.S else 2.4, dt, free=far) or self.st > (25 if far else 9):
            self.set_state("wave", line=self.line("come_done"))

    def on_pc_off(self):
        self.sd = 0.0
        self.y = clamp(self.y, 0.45 * self.H, self.H - 0.5 * self.S)
        self.say(self.line("sd_start"))
        self.kw["lines"] = [self.line("sd_push") for _ in range(4)]
        self.kw["next"] = 2.2
        self.kw["de"] = 0.0

    def st_pc_off(self, dt):
        k = self.kw
        T = self.st
        S, W = self.S, self.W
        if T < 8.5:
            g = track([(a, (b, 0.0, 0.0)) for a, b in SD_KEYS], T)[0] * W
            if k.get("pushing"):
                g += 0.0035 * W * math.sin(T * 31)
        else:
            q = clamp((T - 8.5) / 1.3, 0.0, 1.0)
            g = 0.47 * W + (W + 1.6 * S - 0.47 * W) * q * q
        de = (g - self.sd) / max(dt, 1e-3)
        self.sd = max(0.0, g)
        edge = self.sd + 0.62 * S
        if not k.get("fired"):
            if not k.get("pushing"):
                self.walk_to(edge, self.y, 3.2, dt, free=True)
                if self.x <= edge + 2:
                    k["pushing"] = True
                    self.squash = max(self.squash, 0.3)
            else:
                self.x = edge
                self.yaw_t = -0.8
                k["de"] += (de - k["de"]) * min(1.0, dt * 10)
                if k["de"] > 0.5 * S and random.random() < dt * 14:
                    self.puffs.append([self.x + 0.3 * S + random.uniform(-4, 4) * self.sc, self.y + random.uniform(-2, 2) * self.sc, 0.0])
                if random.random() < dt * 2.5:
                    tx, ty = self.top
                    self.sweat.append([tx + random.uniform(-6, 6) * self.sc, ty + 0.25 * S, random.choice((-1, 1)) * random.uniform(50, 110) * self.sc, -random.uniform(120, 200) * self.sc, 0.0])
            if T >= k["next"] and T < 8.4 and k["lines"]:
                k["next"] = T + 2.1
                self.say(k["lines"].pop(0))
            if T >= 8.4 and not k.get("bye"):
                k["bye"] = True
                self.say(self.line("sd_end"))
            if T >= 10.4:
                k["fired"] = T
                if not self.power("off"):
                    k["fail"] = True
        elif k.get("fail") or T - k["fired"] > 30:
            self.x = self.W - 0.8 * self.S
            self.set_state("pc_off_cancel", line=self.line("sd_fail"))

    def on_pc_off_cancel(self):
        self.say(self.kw.get("line") or self.line("sd_cancel"))
        self.sd0 = self.sd
        self.x = min(self.x, self.W - 0.8 * self.S)
        self.yaw_t = 0.0
        if self.h <= 0.001:
            self.vh = 3.2

    def st_pc_off_cancel(self, dt):
        self.sd = self.sd0 * (1 - smooth(self.st / 0.9))
        if self.st > 1.6:
            self.sd = 0.0
            self.set_state("idle")

    def on_cancel(self, e=None):
        if self.state == "pc_off" and not self.kw.get("fired"):
            self.set_state("pc_off_cancel")
        elif self.state == "pc_restart" and self.kw.get("ph") in ("go", "face", "grab", "tug"):
            self.say(self.line("rs_cancel"))
            self.set_state("idle")
        return "break"

    def go_phase(self, name):
        self.kw["ph"] = name
        self.ph_t = 0.0

    def on_pc_sleep(self):
        self.say(self.line("sl_start"))
        self.go_phase("go")
        if not self.bed_out:
            self.set_bed(self.bed_home())
            self.poof(self.bed[0], self.bed[1], 12, 40)
            self.kw["popped"] = True

    def st_pc_sleep(self, dt):
        k = self.kw
        ph = k["ph"]
        self.ph_t += dt
        bx, by = self.bed
        if ph == "go":
            if self.walk_to(bx - 1.0 * self.S, by + 0.06 * self.S, 1.6, dt, free=True):
                self.go_phase("in")
            return
        if ph == "in":
            if self.bed_hop(k):
                self.go_phase("night")
                self.say(self.line("sl_night"))
            return
        self.yaw_t = 0.25
        if ph == "night":
            if self.ph_t > 2.0:
                self.go_phase("flick")
        elif ph == "flick":
            if self.ph_t > 0.45 and self.switch_on:
                self.switch_on = False
                self.squash = max(self.squash, 0.15)
            if self.ph_t > 1.0:
                self.go_phase("fade")
        elif ph == "fade":
            self.veil_alpha(min(1.0, self.ph_t / 1.6))
            if self.ph_t > 1.9:
                self.go_phase("zz")
                self.resumed = False
                k["mon"] = False
                self.root.update_idletasks()
                if not self.power("sleep"):
                    k["fail"] = True
        elif ph == "zz":
            if self.resumed or (not WIN and self.ph_t > 4.0):
                if not self.locked():
                    self.go_phase("wake")
            elif WIN and not k["mon"] and self.ph_t > 3.0:
                k["mon"] = True
                k["inp"] = self.last_input()
                self.monitor_off()
            elif k["mon"] and self.last_input() != k["inp"] and not self.locked():
                self.go_phase("wake")
        elif ph == "wake":
            self.veil_alpha(1.0 - smooth(self.ph_t / 4.0))
            if self.ph_t > 1.0 and not k.get("gm"):
                k["gm"] = True
                self.say(self.line("sl_morning"))
            if self.ph_t > 2.65 and not self.switch_on:
                self.switch_on = True
            if self.ph_t > 4.2:
                self.veil_alpha(0.0)
                self.floor = 0.0
                self.vh = 2.6
                if k.get("popped"):
                    self.poof(self.bed[0], self.bed[1], 12, 40)
                    self.set_bed(None)
                self.set_state("idle")

    def on_pc_restart(self):
        self.say(self.line("rs_start"))
        S = self.S
        self.outlet = (0.9 * S, self.H - 1.15 * S)
        self.kw["spot"] = (self.outlet[0] + 0.86 * S, self.outlet[1] + CP * 0.58 * S)
        self.plug = self.outlet
        self.go_phase("go")

    def st_pc_restart(self, dt):
        k = self.kw
        ph = k["ph"]
        self.ph_t += dt
        S = self.S
        sx, sy = k["spot"]
        if ph == "go":
            if self.walk_to(sx, sy, 1.9, dt, free=True):
                self.go_phase("face")
                self.say(self.line("rs_line"))
            return
        if ph == "face":
            self.yaw_t = RS_YAW
            if self.ph_t > 3.2:
                self.go_phase("grab")
        elif ph == "grab":
            self.yaw_t = RS_YAW
            if self.ph_t > 0.6:
                self.go_phase("tug")
                k["tugs"] = 0
        elif ph == "tug":
            self.yaw_t = RS_YAW
            n = int(self.ph_t / 0.85)
            if n > k["tugs"] and n <= 3:
                k["tugs"] = n
                self.say(LINES["rs_tug"][min(n, 3) - 1])
            w = math.sin(min(1.0, (self.ph_t % 0.85) / 0.85) * math.pi)
            self.x = sx + 0.1 * S * w
            self.moving = -1
            self.mspeed = 1.8
            if self.ph_t > 0.85 * 3 + 0.4:
                self.go_phase("pop")
                self.say(self.line("rs_pop"))
                self.vh = 3.2
                k["stars"] = True
                k["spark"] = 0.0
        elif ph == "pop":
            self.yaw_t = RS_YAW
            if self.h > 0 or self.ph_t < 0.2:
                self.x += 2.6 * S * dt
            if self.ph_t > 1.8:
                k["stars"] = False
                self.go_phase("crt")
                self.veil_alpha(1.0)
        elif ph == "crt":
            self.draw_crt(self.ph_t / 0.8)
            if self.ph_t > 0.95:
                self.go_phase("fire")
                self.store["restart_by_me"] = True
                save_state(self.store)
                if not self.power("restart"):
                    k["fail"] = True
        elif ph == "fire":
            if k.get("fail") or self.ph_t > 30:
                self.store.pop("restart_by_me", None)
                save_state(self.store)
                self.veil_alpha(0.0)
                self.say(self.line("rs_fail"))
                self.set_state("idle")

    def power(self, what):
        if LNX:
            try:
                subprocess.Popen(["systemctl", {"sleep": "suspend", "off": "poweroff"}.get(what, "reboot")], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
            except Exception:
                return False
        if not WIN:
            return False
        try:
            if what == "sleep":
                enable_shutdown_privilege()
                p = ctypes.windll.powrprof
                p.SetSuspendState.argtypes = [ctypes.c_bool, ctypes.c_bool, ctypes.c_bool]
                return bool(p.SetSuspendState(False, False, False))
            subprocess.Popen(["shutdown", "/s" if what == "off" else "/r", "/t", "0"], creationflags=0x08000000)
            return True
        except Exception:
            return False

    def monitor_off(self):
        if self.u:
            try:
                self.u.PostMessageW(ctypes.c_void_p(0xFFFF), 0x0112, 0xF170, 2)
            except Exception:
                pass

    def last_input(self):
        if not self.u:
            return 0
        try:
            li = LASTINPUTINFO()
            li.cbSize = ctypes.sizeof(LASTINPUTINFO)
            self.u.GetLastInputInfo(ctypes.byref(li))
            return li.dwTime
        except Exception:
            return 0

    def locked(self):
        if not self.u:
            return False
        try:
            return not self.u.GetForegroundWindow()
        except Exception:
            return False

    def veil_alpha(self, a):
        if a <= 0.001:
            if self.veil is not None:
                self.veil.destroy()
                self.veil = None
                self.veil_cv = None
            return
        if self.veil is None and self.ov is not None:
            self.veil = buddy_wl.Veil(self.root, self.ov)
            self.veil_cv = self.veil.cv
        if self.veil is None:
            v = tk.Toplevel(self.root)
            v.overrideredirect(True)
            v.geometry("%dx%d+%d+%d" % (self.W, self.H, self.mx, self.my))
            v.configure(bg="black")
            v.attributes("-topmost", True)
            c = tk.Canvas(v, width=self.W, height=self.H, bg="black", highlightthickness=0, bd=0)
            c.pack()
            self.veil = v
            self.veil_cv = c
        try:
            self.veil.attributes("-alpha", a)
        except tk.TclError:
            pass
        self.veil.lift()

    def draw_crt(self, q):
        c = self.veil_cv
        if c is None:
            return
        c.delete("all")
        W, H = self.W, self.H
        cx, cy = W / 2, H / 2
        if q < 0.35:
            k = smooth(q / 0.35)
            h = max(2.0, H * (1 - k) / 2)
            c.create_rectangle(0, cy - h, W, cy + h, fill="white", outline="")
        elif q < 0.7:
            k = smooth((q - 0.35) / 0.35)
            w = max(3.0, W * (1 - k) / 2)
            c.create_rectangle(cx - w, cy - 2, cx + w, cy + 2, fill="white", outline="")
        elif q < 1.0:
            r = 4 * self.sc * (1 - (q - 0.7) / 0.3)
            c.create_oval(cx - r, cy - r, cx + r, cy + r, fill="white", outline="")

    def toggle_auto(self):
        self.autostart = self.v_auto.get()
        set_autostart(self.autostart)
        self.store["autostart"] = self.autostart
        save_state(self.store)
        self.say(self.line("auto_on" if self.autostart else "auto_off"))

    def start_tray(self):
        if not WIN:
            return
        try:
            import pystray
        except Exception:
            return
        try:
            img = tray_image()
            if img is None:
                return

            def act(name):
                return lambda icon, item: self.inbox.put(name)

            I = pystray.MenuItem
            menu = pystray.Menu(
                I("Come here", act("come"), default=True),
                I("Do something", pystray.Menu(*[I(label, act(name)) for label, name in DO_ITEMS])),
                I("Play", pystray.Menu(*[I(label, act("ex:" + name)) for label, name in EX_MENU])),
                I("Collection", act("collection")),
                I("Power", pystray.Menu(
                    I("Sleep", act("pc_sleep")),
                    I("Restart", act("pc_restart")),
                    I("Shut down", act("pc_off")),
                )),
                pystray.Menu.SEPARATOR,
                I("Talk out loud", act("toggle_voice"), checked=lambda item: self.helper.on),
                I("Stay quiet during calls (uses mic)", act("toggle_listen"), checked=lambda item: self.mic.on),
                I("Start with Windows", act("toggle_auto"), checked=lambda item: self.autostart),
                I("Clear notes", act("clear")),
                I("Controls", act("controls")),
                I("Quit", act("quit")),
            )
            self.tray = pystray.Icon("ClaudeBuddyDad", img, "Claude Buddy", menu)
            threading.Thread(target=self.tray.run, daemon=True).start()
        except Exception:
            self.tray = None

    def stop_tray(self):
        if self.tray is not None:
            try:
                self.tray.stop()
            except Exception:
                pass
            self.tray = None

    def poll_screen(self):
        u = self.u
        if not u:
            return
        fg = u.GetForegroundWindow()
        if fg and fg != self.hwnd:
            title = self.win_text(fg)
            if "YouTube" in title and self.win_class(fg) in BROWSERS:
                if not self.asking or self.t - self.ask_t > 8:
                    self.ask_hwnd = fg
                    self.ask_title = title
                    self.ask_t = self.t
                    self.asking = self.helper.ask_url(fg)
                    if not self.asking:
                        self.on_url("")
                return
            if self.yt_mode == "shorts":
                self.yt_mode = None
        if self.yt_mode == "video" and self.yt_hwnd and clean_title(self.win_text(self.yt_hwnd)) == self.video_title:
            self.yt_seen = self.t

    def on_url(self, url):
        self.asking = False
        u = url.lower()
        title = clean_title(self.ask_title)
        if "youtube.com/shorts" in u:
            mode = "shorts"
        elif "youtube.com/watch" in u or "youtu.be/" in u:
            mode = "video"
        elif u:
            mode = None
        elif title.startswith("YouTube"):
            mode = None
        else:
            mode = "shorts" if "#shorts" in title.lower() else "video"
        self.yt_mode = mode
        self.yt_seen = self.t
        self.yt_hwnd = self.ask_hwnd
        self.video_title = title

    def youtube(self, dt):
        for msg in self.helper.messages():
            if msg.startswith("U"):
                self.on_url(msg[1:])
            elif msg.startswith("Q"):
                self.qs = self.qs_parse(msg[1:])
        if WIN:
            self.poll_t -= dt
            if self.poll_t <= 0:
                self.poll_t = 3.0
                self.poll_screen()
        video_now = self.yt_mode == "video" and self.t - self.yt_seen < 20
        if video_now:
            if self.video_since is None:
                self.video_since = self.t
        else:
            self.video_since = None
        self.video_on = video_now and self.t - self.video_since > 6
        if self.state in FREE:
            if self.video_on:
                self.end_activity()
                self.set_state("couch_climb" if self.couch else "couch_out")
            elif self.couch is not None and not self.is_watching():
                self.set_state("couch_away")

    def physics(self, dt):
        f = self.floor
        if self.h > f or self.vh > 0:
            self.vh -= G * dt
            self.h += self.vh * dt
            if self.h <= f:
                imp = -self.vh
                self.h = f
                if self.state == "thrown" and imp > 2.4:
                    self.vh = imp * 0.42
                else:
                    self.vh = 0.0
                self.squash = max(self.squash, min(1.0, imp / 7.0))
        elif self.h < f:
            self.h = f

    def update(self, dt):
        self.t += dt
        self.moving = 0
        self.mspeed = 0.0
        if self.u:
            if self.u.GetAsyncKeyState(0x1B) & 0x8000:
                if self.state in ("pc_off", "pc_restart"):
                    self.on_cancel()
                else:
                    self.esc += dt
                    if self.esc > 1.0 and not self.state.startswith("pc_"):
                        self.quit()
            else:
                self.esc = 0.0
        self.activity(dt)
        self.update_quiet()
        self.youtube(dt)
        self.ex_update(dt)
        getattr(self, "st_" + self.state)(dt)
        self.st += dt
        if self.state != "held":
            self.physics(dt)
        if self.state not in ("thrown", "dance"):
            self.yaw += wrap(self.yaw_t - self.yaw) * min(1.0, dt * 9)
        if self.moving:
            self.phase += dt * self.mspeed * 8.5 * self.moving
        self.squash *= math.exp(-9 * dt)
        if self.blink_t > 0:
            self.blink_t -= dt
        else:
            self.next_blink -= dt
            if self.next_blink <= 0:
                self.blink_t = 0.13
                self.next_blink = random.uniform(2.0, 5.5)
        if self.speech:
            self.sp_t += dt
            if self.sp_t > self.sp_end:
                self.speech = None
        if self.state == "sleep" and self.st > 1.2:
            self.z_t -= dt
            if self.z_t <= 0:
                self.z_t = 0.95
                self.zs.append([self.top[0] + 0.18 * self.S, self.top[1] + 0.12 * self.S, 0.0])
        for z in self.zs:
            z[2] += dt
            z[1] -= 26 * self.sc * dt
            z[0] += math.sin(z[2] * 3) * 14 * self.sc * dt + 10 * self.sc * dt
        self.zs = [z for z in self.zs if z[2] < 2.6]
        if self.crumbs:
            for c in self.crumbs:
                c[4] += dt
                c[3] += 900 * self.sc * dt
                c[0] += c[2] * dt
                c[1] += c[3] * dt
            self.crumbs = [c for c in self.crumbs if c[4] < 0.45]
        if self.moving and self.mspeed >= 1.8 and self.h <= 0.001 and self.floor == 0:
            n = int(math.floor(self.phase / math.pi))
            if n != self.step_n:
                self.step_n = n
                fx, fz = math.sin(self.yaw), math.cos(self.yaw)
                self.puffs.append([self.x - fx * 0.3 * self.S + random.uniform(-4, 4) * self.sc, self.y - fz * 0.3 * self.S * SP, 0.0])
        if self.sweat:
            for c in self.sweat:
                c[4] += dt
                c[3] += 700 * self.sc * dt
                c[0] += c[2] * dt
                c[1] += c[3] * dt
            self.sweat = [c for c in self.sweat if c[4] < 0.7]
        if self.puffs:
            for f in self.puffs:
                f[2] += dt
                f[1] -= 10 * self.sc * dt
            self.puffs = [f for f in self.puffs if f[2] < 0.45]
        self.lap_k += clamp((1.0 if self.state == "watch" else 0.0) - self.lap_k, -dt * 2.5, dt * 2.5)
        if self.flyer:
            f = self.flyer
            f[0] += f[3] * dt
            f[1] += f[4] * dt
            f[5] -= G * dt
            f[2] += f[5] * dt
            f[6] += dt * 9
            if f[2] <= 0:
                for _ in range(3):
                    self.puffs.append([f[0] + random.uniform(-8, 8) * self.sc, f[1], 0.0])
                self.flyer = None
        target = 1.0 if self.state == "dance" else 0.0
        self.disco += clamp(target - self.disco, -dt * 1.6, dt * 1.6)
        if self.steam:
            for f in self.steam:
                f[2] += dt
                f[1] -= 34 * self.sc * dt
                f[0] += (f[3] + 10 * math.sin(f[2] * 5)) * dt
            self.steam = [f for f in self.steam if f[2] < 1.3]
        if self.bubbles:
            for b in self.bubbles:
                b[3] += dt
                b[1] -= 14 * self.sc * dt
                b[0] += 8 * self.sc * math.sin(b[3] * 4 + b[4]) * dt
            done = [b for b in self.bubbles if b[3] >= 1.0]
            for b in done:
                if random.random() < 0.4:
                    self.puffs.append([b[0], b[1], 0.3])
            self.bubbles = [b for b in self.bubbles if b[3] < 1.0]
        if self.shh and self.t > self.shh[1]:
            self.shh = None
        self.audio_watch(dt)
        if self.state in FREE and self.away_home():
            self.set_state("go_home")
        self.top_t -= dt
        if self.top_t <= 0:
            self.top_t = 2.0
            self.keep_on_top()

    def build(self):
        t = self.t
        st = self.state
        kw = self.kw
        br = math.sin(t * (1.3 if st == "sleep" else 2.4))
        bob = 0.0
        lean = 0.0
        roll = 0.0
        sx = 1 - 0.012 * br
        sy = 1 + (0.04 if st == "sleep" else 0.022) * br
        side = 0.2 + 0.03 * br
        arms = [[side, 0.0], [side, 0.0]]
        aims = [None, None]
        feet = [[0.0, 0.0], [0.0, 0.0]]
        spin = t * 0.6
        pulse = 1.0
        eyes = None
        mouth = None
        fs = 1.0
        swq = None
        push_panel = False
        ph = kw.get("ph")
        if self.moving:
            spd = self.mspeed
            amp = min(1.0, spd)
            run = clamp((spd - 1.4) / 1.2, 0.0, 1.0)
            s = math.sin(self.phase)
            c = math.cos(self.phase)
            stride = (0.1 + 0.07 * run) * amp
            lift = (0.06 + 0.08 * run) * amp
            feet[0] = [lift * max(0.0, c), stride * s]
            feet[1] = [lift * max(0.0, -c), -stride * s]
            bob = (0.035 + 0.06 * run) * abs(c) * amp
            roll = (0.07 - 0.03 * run) * s * amp
            sw = (0.5 + 0.45 * run) * amp
            arms[0] = [side + 0.12 * run, sw * s - 0.3 * run]
            arms[1] = [side + 0.12 * run, -sw * s - 0.3 * run]
            lean = (0.06 + 0.24 * run) if self.moving > 0 else -0.05
            sy *= 1 + 0.06 * run * (abs(c) - 0.5)
        if st == "chase" or (st == "jiggle" and kw.get("ph") == "go" and self.moving):
            w = 0.1 * math.sin(t * 14)
            arms = [[0.15, -1.35 + w], [0.15, -1.35 - w]]
        elif (st == "grab" and self.grabbing) or (st == "jiggle" and kw.get("ph") == "hold"):
            arms[1] = [2.8 + 0.07 * math.sin(t * 9), 0.35]
            if math.sin(t * 1.7) > 0.3:
                eyes = "happy"
            mouth = ("open", 0.5 + 0.3 * abs(math.sin(t * 9)))
        elif st in ("fetch_back", "couch_in") or (st == "couch_away" and kw.get("pushing")):
            arms = [[0.12, -1.4], [0.12, -1.4]]
        elif st in ("wave", "leave"):
            arms[1] = [2.75 + 0.4 * math.sin(t * 11), -0.2]
        elif st == "dance":
            arms = [[2.3 + 0.4 * math.sin(t * 9), 0.0], [2.3 + 0.4 * math.sin(t * 9 + math.pi), 0.0]]
            roll = 0.15 * math.sin(t * 6)
            spin = t * 4
        elif st == "held":
            k = math.sin(t * 15)
            arms = [[1.5 + 0.5 * math.sin(t * 13), -0.3], [1.5 + 0.5 * math.sin(t * 13 + 2), -0.3]]
            feet = [[0.05 + 0.04 * k, 0.08 * k], [0.05 - 0.04 * k, -0.08 * k]]
            roll = self.dangle
            lean = 0.1
        elif st == "thrown":
            arms = [[1.3, 0.0], [1.3, 0.0]]
            roll = 0.25 * math.sin(t * 9)
        elif st == "dizzy":
            roll = 0.14 * math.sin(t * 4.5)
            lean = 0.08 * math.cos(t * 4.5)
            spin = t * 7
            arms = [[0.45, 0.2 * math.sin(t * 4)], [0.45, -0.2 * math.sin(t * 4)]]
        elif st == "to_bed" and kw.get("yawn") is not None:
            e = math.sin(clamp((self.st - kw["yawn"]) / 1.5, 0.0, 1.0) * math.pi)
            arms = [[side + 2.4 * e, -0.2 * e], [side + 2.4 * e, -0.2 * e]]
            sy *= 1 + 0.08 * e
            lean = -0.14 * e
            mouth = ("yawn", e)
            if e > 0.25:
                eyes = "closed"
        elif st == "pc_off" and kw.get("pushing") and not kw.get("fired"):
            push_panel = True
            skid = clamp(kw.get("de", 0.0) / (0.9 * self.S), -1.0, 1.0)
            lean = 0.3 + 0.05 * math.sin(t * 7) - 0.1 * max(0.0, skid)
            roll = 0.035 * math.sin(t * 17)
            sx *= 1 + 0.025 * abs(math.sin(t * 17))
            if skid > 0.35:
                feet = [[0.0, 0.2], [0.0, -0.3]]
            else:
                w = math.sin(t * 5.5)
                feet = [[0.05 * max(0.0, w), 0.16 + 0.04 * w], [0.05 * max(0.0, -w), -0.26 - 0.04 * w]]
            eyes = "strain"
            mouth = ("grit", 0.0)
        elif st == "pc_off_cancel":
            eyes = "happy"
            if self.st < 1.3:
                arms = [[2.7 + 0.2 * math.sin(t * 12), 0.0], [2.7 + 0.2 * math.sin(t * 12 + 1.5), 0.0]]
        elif st == "pc_restart" and ph in ("grab", "tug"):
            swq = -1.0
            arms[1] = [0.9, 0.0]
            if ph == "tug":
                w = math.sin(min(1.0, (self.ph_t % 0.85) / 0.85) * math.pi)
                roll = -0.22 * w
                arms[1] = [0.9 + 0.5 * w, 0.0]
                if w > 0.4:
                    eyes = "closed"
                mouth = ("open", 0.3 + 0.6 * w)
        elif st == "pc_restart" and ph in ("pop", "crt", "fire"):
            if self.h > 0.02:
                arms = [[1.6 + 0.3 * math.sin(t * 14), -0.4], [1.6 + 0.3 * math.sin(t * 14 + 2), -0.4]]
                mouth = ("o", 0.0)
            else:
                bob = -0.1
                feet = [[0.0, 0.2], [0.0, 0.2]]
                lean = -0.22
                arms = [[0.5, -0.3], [0.5, -0.3]]
                eyes = "x"
        elif st == "pc_sleep" and ph not in (None, "go"):
            sit = min(1.0, self.ph_t * 1.5) if ph == "in" else 1.0
            bob = -0.08 * sit
            feet = [[0.0, 0.18 * sit], [0.0, 0.18 * sit]]
            lean = -0.25 * sit
            arms = [[0.35, -0.25 * sit], [0.35, -0.25 * sit]]
            spin = t * 0.2
            if ph == "night":
                eyes = "happy"
                arms[1] = [2.4 + 0.35 * math.sin(t * 10), -0.2]
            elif ph == "flick":
                swq = self.ph_t / 0.9
            elif ph == "fade":
                eyes = "closed"
            elif ph == "zz":
                eyes = "closed"
                mouth = ("snore", (br + 1) / 2)
            elif ph == "wake":
                if self.ph_t < 1.0:
                    eyes = "closed"
                elif self.ph_t < 2.0:
                    e = math.sin((self.ph_t - 1.0) * math.pi)
                    arms = [[side + 2.3 * e, -0.2 * e], [side + 2.3 * e, -0.2 * e]]
                    eyes = "happy"
                elif self.ph_t < 2.9:
                    swq = (self.ph_t - 2.0) / 0.9
        elif st == "sleep":
            sit = min(1.0, self.st * 1.5)
            bob = -0.08 * sit
            feet = [[0.0, 0.18 * sit], [0.0, 0.18 * sit]]
            lean = -0.25 * sit
            arms = [[0.35, -0.25 * sit], [0.35, -0.25 * sit]]
            spin = t * 0.2
            if self.st > 1.0:
                mouth = ("snore", (br + 1) / 2)
        elif st in POSE_STATES:
            ps = self.pose_body(st, side, br)
            bob += ps.get("bob", 0.0)
            lean = ps.get("lean", lean)
            roll = ps.get("roll", roll)
            sy *= ps.get("sy", 1.0)
            if "feet" in ps:
                feet = ps["feet"]
            if "arms" in ps:
                arms = ps["arms"]
            eyes = ps.get("eyes", eyes)
            mouth = ps.get("mouth", mouth)
        elif st == "play":
            ps = self.ex_pose(side, br)
            bob += ps.get("bob", 0.0)
            lean = ps.get("lean", lean)
            roll = ps.get("roll", roll)
            sy *= ps.get("sy", 1.0)
            sx *= ps.get("sx", 1.0)
            if "feet" in ps:
                feet = ps["feet"]
            if "arms" in ps:
                arms = ps["arms"]
            eyes = ps.get("eyes", eyes)
            mouth = ps.get("mouth", mouth)
        elif st == "watch":
            bob = -0.05
            feet = [[0.03, 0.17], [0.03, 0.17]]
            lean = -0.06
            if self.act == "eat" and 0.5 <= self.act_t / self.act_len < 0.86:
                bob += 0.012 * abs(math.sin(t * 11))
                sx *= 1 + 0.015 * abs(math.sin(t * 11))
        if st == "idle" and not self.moving:
            roll += 0.025 * math.sin(t * 0.9)
            lean += 0.012 * math.sin(t * 0.63)
        talking = self.speech is not None and self.sp_t < self.sp_talk
        if talking:
            k = abs(math.sin(t * 10))
            pulse = 1 + 0.06 * k
            bob += 0.012 * k
        sy *= 1 - 0.22 * self.squash
        sx *= 1 + 0.16 * self.squash

        S = self.S
        P = self.parts
        root = CAM * T(0.0, self.h, 0.0) * R(rot_y(self.yaw))
        pb = P["body"]
        db = loc(root, (pb[0] / S, -pb[1] / S, 0.0)) if (pb[0] or pb[1]) else (0.0, 0.0, 0.0)
        frame = root * T(db[0], PIV + bob + db[1], db[2]) * R(rot_z(roll)) * R(rot_x(lean))
        body = frame * R(scl(sx, sy, sx)) * T(0.0, BY - PIV, 0.0)
        top = frame * T(0.0, (BY - PIV + BODY_R[1]) * sy - 0.03, 0.0)
        pst = P["star"]
        dsv = loc(top, (pst[0] / S, -pst[1] / S, 0.0)) if (pst[0] or pst[1]) else (0.0, 0.0, 0.0)
        sv = (dsv[0], 0.27 + self.hat_lift + dsv[1], dsv[2])
        spark = top * T(*sv) * R(rot_x(-0.3)) * R(rot_z(spin)) * R(scl(pulse, pulse, pulse))
        svl = math.sqrt(dot(sv, sv)) or 1e-6
        stalk_xf = top * R(aim(mul(sv, -1.0))) * R(scl(1.0, svl / 0.27, 1.0))
        sh_y = (BY + 0.02 - PIV) * sy
        ox, oy = self.x, self.y
        croot = None
        if self.couch is not None:
            cx, cy = self.couch
            croot = CAM * T((cx - ox) / S, 0.0, (cy - oy) / (S * SP)) * R(rot_y(COUCH_YAW))
        mp = self.a_mouth[0]
        M = (mp[0] * sx, (mp[1] + BY - PIV) * sy, mp[2] * sx)
        fk = 1.0
        kernel = False
        cup_at = None
        carrying = self.carry_item if st in ("break_out", "break_wait", "couch_climb", "drink_back", "drink_sip") else None
        if st == "watch":
            fk = smooth(self.st / 0.5)
            aims, kernel, cup_at, e2, m2 = self.watch_pose(frame, croot, M)
            eyes = eyes or e2
            mouth = mouth or m2
        elif st in POSE_STATES:
            pa, e2, m2 = self.pose_aims(frame, M)
            aims = [pa[0], pa[1]]
            eyes = eyes or e2
            mouth = mouth or m2
        elif st == "play":
            aims, fk = self.ex_aims(frame)
        elif st == "drink_sip":
            aims[1], cup_at, e2, m2 = self.sip_pose(M)
            eyes = eyes or e2
            mouth = mouth or m2
        elif push_panel:
            wx = (self.sd - ox) / S
            for i, dz in enumerate((-0.15, 0.15)):
                aims[i] = inv_pt(frame, CAM((wx, 0.6 + 0.025 * math.sin(t * 9 + i * 2), dz)))
        elif swq == -1.0:
            tx, ty = self.outlet
            aims[0] = inv_pt(frame, CAM(((tx - ox) / S, (oy - ty) / (S * CP), 0.0)))
            fs = 0.0
            fk = smooth(self.ph_t / 0.5) if ph == "grab" else 1.0
        elif swq is not None:
            c = clamp(swq, 0.0, 1.0)
            g = 0.035 + 0.15 * abs(math.cos(c * 2 * math.pi))
            aims = [(-g, 0.22, 0.44), (g, 0.22, 0.44)]
            fk = smooth(min(c / 0.2, (1 - c) / 0.2, 1.0))
            if 0.2 < c < 0.8:
                eyes = "happy"
        elif carrying == "bucket":
            aims = [(-0.13, 0.12, 0.52), (0.13, 0.12, 0.52)]
        elif carrying in ("cup", "mug"):
            aims[1] = (0.26, 0.2, 0.44)
            cup_at = sub(aims[1], CUP_GRAB)

        arm_xf = []
        for i, sg in enumerate((-1, 1)):
            s0 = (sg * 0.44 * sx, sh_y, 0.0)
            ph_ = P["hand_l" if i == 0 else "hand_r"]
            off = loc(frame, (ph_[0] / S, -ph_[1] / S, 0.0)) if (ph_[0] or ph_[1]) else None
            if aims[i] is None and off is None:
                arm_xf.append(frame * T(*s0) * R(rot_z(sg * arms[i][0])) * R(rot_x(arms[i][1])))
                continue
            rest = Xf(m_mul(rot_z(sg * arms[i][0]), rot_x(arms[i][1])), s0)((0.0, -0.33, 0.0))
            if aims[i] is None:
                sh = s0
                d = sub(add(rest, off), sh)
            else:
                sh = lerp3(s0, (sg * 0.27 * sx, 0.36 * sy, 0.32 * sx), fk * fs)
                d = sub(lerp3(rest, aims[i], fk), sh)
                if off is not None:
                    d = add(d, off)
            ln = math.sqrt(dot(d, d)) or 1e-6
            lo, hi = (0.5, 3.5) if off is not None else (0.7, 1.75 if st == "breakfast" else 1.3)
            arm_xf.append(frame * T(*sh) * R(aim(d)) * R(scl(1.0, clamp(ln / 0.33, lo, hi), 1.0)))
        foot_xf = []
        for i, sg in enumerate((-1, 1)):
            pf = P["foot_l" if i == 0 else "foot_r"]
            dfv = loc(root, (pf[0] / S, -pf[1] / S, 0.0)) if (pf[0] or pf[1]) else (0.0, 0.0, 0.0)
            foot_xf.append(root * T(sg * 0.19 + dfv[0], feet[i][0] + dfv[1], feet[i][1] + dfv[2]) * R(rot_y(sg * 0.12)))

        U = []
        U.append(([(self.m_body, body, 0)] + [(c[0], body, c[1]) for c in self.cloth if len(c) == 2], body(self.m_body.center)[2], True))
        for c in self.cloth:
            if len(c) == 3:
                U.append(([(c[0], body, 0)], body(c[0].center)[2] + c[2], False))
        for i in range(2):
            U.append(([(self.m_arm, arm_xf[i], 0)], arm_xf[i](self.m_arm.center)[2] + 0.2, False))
            U.append(([(self.m_foot, foot_xf[i], 0)], foot_xf[i](self.m_foot.center)[2], False))
        if not self.hide_stalk:
            U.append(([(self.m_stalk, stalk_xf, 0)], stalk_xf(self.m_stalk.center)[2] + 0.02, False))
        U.append(([(r, spark, 0) for r in self.m_rays] + [(self.m_hub, spark, 1)], spark((0.0, 0.0, 0.0))[2] + 0.05, False))
        if kernel:
            kp = arm_xf[0]((0.0, -0.36, 0.0))
            U.append(([(self.m_kernel, Xf(frame.m, kp), 0)], kp[2] + 0.3, False))
        if croot is not None:
            for mesh in self.m_couch:
                U.append(([(mesh, croot, 0)], croot(mesh.center)[2], False))
            bm = self.m_bucket if self.pop_level > 0 else self.m_bucket_empty
            nk = int(math.ceil(self.pop_level * 4 - 1e-9))
            if carrying == "bucket":
                bxf = Xf(frame.m, frame((0.0, -0.04, 0.52)))
            else:
                k = smooth(self.lap_k)
                bxf = Xf(frame.m if k > 0.5 else croot.m, lerp3(croot((-0.42, 0.45, 0.05)), frame((-0.1, -0.07, 0.48)), k))
            U.append(([(bm, bxf, 0)] + [(m, bxf, 1) for m in self.m_kernels[:nk]], bxf((0.0, 0.15, 0.0))[2], False))
        cxf = None
        if cup_at is not None:
            cxf = Xf(frame.m, frame(cup_at))
        elif croot is not None:
            cxf = Xf(croot.m, croot(CUP_REST))
        if cxf is not None:
            if self.carry_item == "mug" and cup_at is not None:
                mem = [(self.m_mug, cxf, 0), (self.m_mug_h, cxf, 1)]
            else:
                mem = [(self.m_cup, cxf, 0), (self.m_straw, cxf, 1)]
            U.append((mem, cxf((0.0, 0.1, 0.0))[2] + (0.15 if cup_at is not None else 0.0), False))
        self.prop_units(U, frame, arm_xf)
        self.ex_units(U, frame, arm_xf)
        U.sort(key=lambda u: u[1])
        self.units = U
        self.decal_xf = body

        hp = arm_xf[1]((0.0, -0.31, 0.0))
        self.hand = (ox + hp[0] * S, oy - hp[1] * S)
        tp = spark((0.0, 0.22, 0.0))
        self.top = (ox + tp[0] * S, oy - tp[1] * S)
        mq = body(mp)
        self.mouth_px = (ox + mq[0] * S, oy - mq[1] * S)
        if st == "pc_restart" and ph in ("tug", "pop", "crt", "fire"):
            a = arm_xf[0]((0.0, -0.36, 0.0))
            self.plug = (ox + a[0] * S, oy - a[1] * S)

        self.stars = []
        if st == "dizzy" or kw.get("stars"):
            for k in range(3):
                a = t * 3.2 + k * 2 * math.pi / 3
                p = frame((0.34 * math.cos(a), (BY - PIV + BODY_R[1]) * sy + 0.08, 0.34 * math.sin(a)))
                self.stars.append((ox + p[0] * S, oy - p[1] * S))

        if eyes is not None:
            self.eyes = eyes
        elif st == "sleep":
            self.eyes = "closed"
        elif st in ("wave", "dance", "leave"):
            self.eyes = "happy"
        elif st == "dizzy":
            self.eyes = "x"
        elif self.blink_t > 0:
            self.eyes = "closed"
        else:
            self.eyes = "open"
        if mouth is not None and not talking:
            self.mouth_shape, self.mouth = mouth
        elif st in ("held", "thrown") or (st == "chase" and self.st < 0.6):
            self.mouth_shape = "o"
        elif talking:
            self.mouth_shape = "open"
            self.mouth = 0.3 + 0.7 * abs(math.sin(t * 13))
        else:
            self.mouth_shape = "smile"

    def watch_pose(self, frame, croot, M):
        rest_l = (-0.24, 0.14, 0.52)
        rest_r = (0.27, 0.08, 0.42)
        al, ar = rest_l, rest_r
        kernel = False
        cup_at = None
        eyes = None
        mouth = None
        t = self.t
        q = self.act_t / self.act_len
        if self.act == "eat":
            above = (-0.1, 0.33, 0.48)
            inside = (-0.1 + 0.025 * math.sin(t * 22), 0.17, 0.48)
            bite = (M[0] - 0.06, M[1] - 0.02, M[2] + 0.09)
            al = track([(0.0, rest_l), (0.14, above), (0.2, inside), (0.27, inside), (0.34, above), (0.5, bite), (0.55, bite), (0.72, rest_l)], q)
            kernel = 0.27 <= q < 0.5
            if 0.36 <= q < 0.5:
                mouth = ("open", 0.4 + 0.6 * smooth((q - 0.36) / 0.12))
            elif 0.5 <= q < 0.86:
                mouth = ("open", 0.35 * abs(math.sin(t * 11)))
                eyes = "happy"
        elif self.act == "sip" and croot is not None:
            grab = add(inv_pt(frame, croot(CUP_REST)), CUP_GRAB)
            hold = add(add(M, (0.09, -0.305, 0.05)), CUP_GRAB)
            ar = track([(0.0, rest_r), (0.16, grab), (0.2, grab), (0.36, hold), (0.7, hold), (0.84, grab), (0.88, grab), (1.0, rest_r)], q)
            if 0.18 <= q < 0.86:
                cup_at = sub(ar, CUP_GRAB)
            if 0.36 <= q < 0.7:
                mouth = ("sip", 0.5 + 0.5 * math.sin(t * 9))
                eyes = "closed"
            elif 0.7 <= q < 0.84:
                mouth = ("open", 0.55)
                eyes = "happy"
        return [al, ar], kernel, cup_at, eyes, mouth

    def sip_pose(self, M):
        low = (0.26, 0.2, 0.44)
        hold = add(add(M, (0.09, -0.305, 0.05)), CUP_GRAB)
        q = (self.st % 3.6) / 3.6
        ar = track([(0.0, low), (0.2, hold), (0.62, hold), (0.82, low)], q)
        eyes = None
        mouth = None
        if 0.2 <= q < 0.62:
            mouth = ("sip", 0.5 + 0.5 * math.sin(self.t * 9))
            eyes = "closed"
        elif 0.62 <= q < 0.78:
            mouth = ("open", 0.55)
            eyes = "happy"
        return ar, sub(ar, CUP_GRAB), eyes, mouth

    def decal_list(self):
        out = []
        for a in self.a_blush:
            out.append((a, ell(0, 0, 0.055, 0.028), BLUSH))
        for a in self.a_eyes:
            if self.eyes == "open":
                lx, ly = self.look_off
                out.append((a, ell(lx, ly, 0.048, 0.074), INK))
                out.append((a, ell(-0.014 + lx, 0.026 + ly, 0.017, 0.021, 8), WHITE))
                out.append((a, ell(0.016 + lx, -0.03 + ly, 0.008, 0.009, 6), WHITE))
            elif self.eyes == "closed":
                out.append((a, arc_shape(0.05, 0.018, 0.011), INK))
            elif self.eyes == "happy":
                out.append((a, arc_shape(0.05, 0.026, 0.012, up=True), INK))
            elif self.eyes == "strain":
                sg = -1 if a is self.a_eyes[0] else 1
                out.append((a, seg(-0.04 * sg, 0.03, 0.03 * sg, 0.0, 0.011), INK))
                out.append((a, seg(0.03 * sg, 0.0, -0.04 * sg, -0.03, 0.011), INK))
            else:
                out.append((a, bar(0.785, 0.045, 0.011), INK))
                out.append((a, bar(-0.785, 0.045, 0.011), INK))
        a = self.a_mouth
        m = self.mouth
        if self.mouth_shape == "o":
            out.append((a, ell(0, -0.01, 0.032, 0.04), MOUTH))
        elif self.mouth_shape == "grit":
            out.append((a, [(-0.058, 0.016), (0.058, 0.016), (0.062, -0.02), (-0.062, -0.02)], MOUTH))
            out.append((a, [(-0.05, 0.01), (0.05, 0.01), (0.053, -0.014), (-0.053, -0.014)], WHITE))
            out.append((a, seg(-0.05, -0.002, 0.05, -0.002, 0.0035), MOUTH))
        elif self.mouth_shape == "sip":
            out.append((a, ell(0.006, -0.008, 0.018 + 0.004 * m, 0.022 + 0.006 * m, 10), MOUTH))
        elif self.mouth_shape == "yawn":
            out.append((a, ell(0, -0.02, 0.032 + 0.016 * m, 0.03 + 0.05 * m), MOUTH))
        elif self.mouth_shape == "frown":
            out.append((a, arc_shape(0.05, 0.02, 0.009, up=True), MOUTH))
        elif self.mouth_shape == "snore":
            out.append((a, ell(0, -0.008, 0.016 + 0.008 * m, 0.012 + 0.016 * m, 10), MOUTH))
        elif self.mouth_shape == "open":
            w = 0.055
            depth = 0.02 + 0.045 * self.mouth
            pts = []
            for i in range(11):
                u = -w + 2 * w * i / 10
                pts.append((u, -depth * math.sqrt(max(0.0, 1 - (u / w) ** 2))))
            out.append((a, [(w, 0.004), (-w, 0.004)] + pts, MOUTH))
        else:
            out.append((a, arc_shape(0.06, 0.024, 0.009), MOUTH))
        for kind, col in self.cloth_decals:
            if kind == "pocket":
                out.append((self.a_pocket, [(-0.15, 0.05), (0.15, 0.05), (0.17, -0.08), (-0.17, -0.08)], col, 0.035))
            elif kind == "strings":
                for an in self.a_strings:
                    out.append((an, seg(0.0, 0.02, 0.0, -0.1, 0.009), col, 0.035))
            elif kind == "bowtie":
                out.append((self.a_tie, [(-0.12, 0.055), (0.0, 0.0), (-0.12, -0.055)], col))
                out.append((self.a_tie, [(0.12, 0.055), (0.0, 0.0), (0.12, -0.055)], col))
                out.append((self.a_tie, ell(0.0, 0.0, 0.03, 0.028, 8), (160, 28, 48)))
            elif kind == "glasses":
                for an in self.a_eyes:
                    for k in range(12):
                        a1 = 2 * math.pi * k / 12
                        a2 = 2 * math.pi * (k + 1) / 12
                        out.append((an, seg(0.078 * math.cos(a1), 0.07 * math.sin(a1), 0.078 * math.cos(a2), 0.07 * math.sin(a2), 0.009), col, 0.02))
                out.append((self.a_bridge, seg(-0.075, 0.0, 0.075, 0.0, 0.009), col, 0.02))
            elif kind == "shades":
                for an in self.a_eyes:
                    out.append((an, ell(0.0, 0.0, 0.088, 0.066), col, 0.02))
                    out.append((an, ell(-0.03, 0.025, 0.022, 0.012, 8), (120, 120, 140), 0.022))
                out.append((self.a_bridge, seg(-0.075, 0.0, 0.075, 0.0, 0.011), col, 0.02))
        return out

    def bpoly(self, pts, fill, outline, tag, width=0, extra=""):
        if self.ov is not None:
            self.batch.append(("polygon", list(pts), fill, outline, tag, width, extra))
            return
        s = "%s create polygon %s -fill %s -outline %s -tags %s" % (self.cvw, " ".join(["%.1f" % c for c in pts]), fill or "{}", outline or "{}", tag)
        if width:
            s += " -width %d" % width
        if extra:
            s += " " + extra
        self.batch.append(s)

    def boval(self, x1, y1, x2, y2, fill, outline, tag, extra=""):
        if self.ov is not None:
            self.batch.append(("oval", [x1, y1, x2, y2], fill, outline, tag, 0, extra))
            return
        s = "%s create oval %.1f %.1f %.1f %.1f -fill %s -outline %s -tags %s" % (self.cvw, x1, y1, x2, y2, fill or "{}", outline or "{}", tag)
        if extra:
            s += " " + extra
        self.batch.append(s)

    def flush(self):
        if self.batch:
            if self.ov is not None:
                self.cv.run_batch(self.batch)
            else:
                self.root.tk.eval("\n".join(self.batch))
            self.batch = []

    def draw_units(self, units, ox, oy, tag, decals=None):
        S = self.S
        lx, ly, lz = LIGHT
        ow = self.ow
        for members, _, has_decals in units:
            proj = []
            for mesh, xf, layer in members:
                vs = [xf(v) for v in mesh.verts]
                pts = [(ox + v[0] * S, oy - v[1] * S) for v in vs]
                proj.append((mesh, vs, pts, layer))
            for mesh, vs, pts, layer in proj:
                hp = hull(pts)
                if len(hp) >= 3:
                    self.bpoly([c for p in hp for c in p], OUT, OUT, tag, ow, "-joinstyle round")
            faces = []
            for mesh, vs, pts, layer in proj:
                col = mesh.color
                cols = mesh.cols
                for fi, f in enumerate(mesh.faces):
                    a = vs[f[0]]
                    b = vs[f[1]]
                    c = vs[f[2]]
                    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
                    wx, wy, wz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
                    nx = uy * wz - uz * wy
                    ny = uz * wx - ux * wz
                    nz = ux * wy - uy * wx
                    if nz <= 0:
                        continue
                    if mesh.ordered:
                        faces.append((layer, fi, [pts[k] for k in f], cols[fi]))
                        continue
                    l = math.sqrt(nx * nx + ny * ny + nz * nz)
                    i = (nx * lx + ny * ly + nz * lz) / l
                    d = 0.0
                    for k in f:
                        d += vs[k][2]
                    faces.append((layer, d / len(f), [pts[k] for k in f], shade(cols[fi] if cols else col, i)))
            faces.sort(key=lambda q: (q[0], q[1]))
            for _, _, poly, color in faces:
                self.bpoly([c for p in poly for c in p], color, color, tag)
            if has_decals and decals:
                decals()

    def draw_bed(self):
        bx, by = self.bed
        S = self.S
        self.boval(bx - 0.98 * S, by - 0.32 * S, bx + 0.98 * S, by + 0.32 * S, "#262626", "", "bed", "-stipple gray50")
        units = [([(self.m_cushion, CAM, 0), (self.m_rim, CAM, 1)], 0.0, False), ([(self.m_blanket, CAM, 0)], 0.5, False), ([(self.m_pillow, CAM, 0)], 1.0, False)]
        self.draw_units(units, bx, by, "bed")
        self.flush()

    def render(self):
        self.batch.append(self.cvw + " delete char fx")
        S = self.S
        ox, oy = self.x, self.y
        if self.couch is not None:
            cx, cy = self.couch
            self.boval(cx - 1.08 * S, cy - 0.26 * S, cx + 1.08 * S, cy + 0.26 * S, "#262626", "", "fx", "-stipple gray50")
        if self.floor == 0:
            sw = 0.52 * S / (1 + 0.8 * self.h)
            self.boval(ox - sw, oy - sw * 0.36, ox + sw, oy + sw * 0.36, "#262626", "", "fx", "-stipple gray50")
        if self.sd > 0:
            self.draw_panel()
        held = self.state == "pc_restart" and self.kw.get("ph") in ("tug", "pop", "crt", "fire")
        if self.state == "pc_restart" and self.outlet:
            self.draw_outlet(not held)
        if self.disco > 0.5:
            self.draw_spots()
        for f in self.puffs:
            r = (4 + 26 * f[2]) * self.sc * (1 - 0.5 * f[2] / 0.45)
            self.boval(f[0] - r, f[1] - r * 0.6, f[0] + r, f[1] + r * 0.6, "#efe9df", "#c9c1b5", "fx", "-stipple gray50")
        self.ex_under()
        self.draw_units(self.units, ox, oy, "char", self.draw_decals)
        self.ex_over()
        for f in self.steam:
            r = (3 + 6 * f[2]) * self.sc
            self.boval(f[0] - r, f[1] - r * 0.7, f[0] + r, f[1] + r * 0.7, "#f4f4f4", "", "fx", "-stipple gray25")
        for b in self.bubbles:
            r = b[2]
            self.boval(b[0] - r, b[1] - r, b[0] + r, b[1] + r, "#ffffff", "#8cc4ee", "fx", "-width %d" % max(1, int(1.2 * self.sc)))
        for c in self.crumbs:
            r = 2.4 * self.sc
            self.boval(c[0] - r, c[1] - r, c[0] + r, c[1] + r, "#faf0c8", OUT, "fx")
        for c in self.sweat:
            r = 3.2 * self.sc
            self.bpoly([c[0], c[1] - 2.2 * r, c[0] + r, c[1] - 0.2 * r, c[0], c[1] + r, c[0] - r, c[1] - 0.2 * r], "#8fd3ff", OUT, "fx", 1, "-smooth 1")
        if held and self.plug:
            self.draw_plug(*self.plug, True)
        if self.flyer:
            f = self.flyer
            r = 0.14 * S
            self.boval(f[0] - r, f[1] - r * 0.36, f[0] + r, f[1] + r * 0.36, "#262626", "", "fx", "-stipple gray50")
            xf = CAM * T(0.0, f[2], 0.0) * R(rot_z(f[6])) * R(rot_x(f[6] * 0.6))
            self.draw_units([([(self.m_cup, xf, 0), (self.m_straw, xf, 1)], 0.0, False)], f[0], f[1], "fx")
        for sx, sy in self.stars:
            self.draw_star(sx, sy)
        for z in self.zs:
            s = (9 + z[2] * 7) * self.sc * min(1.0, (2.6 - z[2]) / 0.45)
            pts = [c for u, v in Z_SHAPE for c in (z[0] + u * s, z[1] + v * s)]
            self.bpoly(pts, "white", OUT, "fx", max(1, int(1.5 * self.sc)))
        if self.disco > 0.001:
            self.draw_disco()
        if (self.state == "pc_off" and not self.kw.get("fired")) or (self.state == "pc_restart" and self.kw.get("ph") in ("go", "face", "grab", "tug")):
            self.draw_cancel("Cancel shutdown" if self.state == "pc_off" else "Cancel restart")
        self.flush()
        self.draw_bubble()

    def bed_pt(self, p):
        q = CAM(p)
        return self.bed[0] + q[0] * self.S, self.bed[1] - q[1] * self.S

    def draw_panel(self):
        e = self.sd
        W, H, sc = self.W, self.H, self.sc
        cv = self.cvw
        self.batch.append("%s create rectangle -10 -10 %.1f %d -fill #0b5cad -outline {} -tags fx" % (cv, e, H + 10))
        cx, cy = e - W / 2, H / 2
        for i in range(5):
            a = self.t * 5.0 - i * 0.38
            a += 0.6 * math.sin(a)
            r = 3.2 * sc
            x = cx + 20 * sc * math.cos(a - math.pi / 2)
            y = cy - 46 * sc + 20 * sc * math.sin(a - math.pi / 2)
            self.batch.append("%s create oval %.1f %.1f %.1f %.1f -fill white -outline {} -tags fx" % (cv, x - r, y - r, x + r, y + r))
        self.batch.append("%s create text %.1f %.1f -text {Shutting down} -fill white -font {{Segoe UI Light} 22} -tags fx" % (cv, cx, cy + 14 * sc))

    def draw_cancel(self, label):
        sc = self.sc
        cx, y = self.W / 2, 22 * sc
        w = 78 * sc
        cv = self.cvw
        self.batch.append("%s create rectangle %.1f %.1f %.1f %.1f -fill white -outline %s -width %d -tags {fx cancelbtn}" % (cv, cx - w, y, cx + w, y + 34 * sc, OUT, max(2, int(2 * sc))))
        self.batch.append("%s create text %.1f %.1f -text {%s} -fill %s -font {{Segoe UI} 11} -tags {fx cancelbtn}" % (cv, cx, y + 17 * sc, label, OUT))

    def draw_plug(self, px, py, out):
        S, sc, cv = self.S, self.sc, self.cvw
        w = max(2, int(2 * sc))
        if out:
            for dy in (-0.045, 0.045):
                self.batch.append("%s create rectangle %.1f %.1f %.1f %.1f -fill #d9d4cc -outline %s -width 1 -tags fx" % (cv, px - 0.19 * S, py + (dy - 0.014) * S, px - 0.11 * S, py + (dy + 0.014) * S, OUT))
        self.batch.append("%s create rectangle %.1f %.1f %.1f %.1f -fill #4a4a4a -outline %s -width %d -tags fx" % (cv, px - 0.12 * S, py - 0.09 * S, px + 0.12 * S, py + 0.09 * S, OUT, w))
        self.batch.append("%s create rectangle %.1f %.1f %.1f %.1f -fill #5c5c5c -outline {} -tags fx" % (cv, px - 0.09 * S, py - 0.065 * S, px + 0.0 * S, py + 0.065 * S))

    def draw_outlet(self, plug_in):
        S, sc, cv = self.S, self.sc, self.cvw
        ox, oy = self.outlet
        self.batch.append("%s create rectangle %.1f %.1f %.1f %.1f -fill #f4efe6 -outline %s -width %d -tags fx" % (cv, ox - 0.17 * S, oy - 0.22 * S, ox + 0.17 * S, oy + 0.22 * S, OUT, max(2, int(2 * sc))))
        for dx in (-0.055, 0.055):
            self.batch.append("%s create rectangle %.1f %.1f %.1f %.1f -fill #3a3530 -outline {} -tags fx" % (cv, ox + (dx - 0.015) * S, oy - 0.05 * S, ox + (dx + 0.015) * S, oy + 0.03 * S))
        ph = self.kw.get("ph")
        px, py = self.outlet if plug_in or not self.plug else self.plug
        pts = (px + 0.12 * S, py + 0.02 * S, px + 0.3 * S, py + 0.15 * S, px + 0.3 * S, py + 0.55 * S, ox + 0.3 * S, self.H - 0.2 * S, ox + 0.2 * S, self.H + 12)
        coords = " ".join("%.1f" % c for c in pts)
        self.batch.append("%s create line %s -fill %s -width %d -smooth 1 -capstyle round -tags fx" % (cv, coords, OUT, max(4, int(9 * sc))))
        self.batch.append("%s create line %s -fill #4a4a4a -width %d -smooth 1 -capstyle round -tags fx" % (cv, coords, max(2, int(5 * sc))))
        if plug_in:
            self.draw_plug(px, py, False)
        if ph == "pop" and self.ph_t < 0.45:
            for i in range(3):
                a = i * 2.1 + self.ph_t * 6
                self.draw_star(ox + 0.25 * S * math.cos(a), oy + 0.2 * S * math.sin(a))

    def draw_decals(self):
        xf = self.decal_xf
        S = self.S
        ox, oy = self.x, self.y
        for dec in self.decal_list():
            (p, n, t1, t2), shape, color = dec[:3]
            lf = dec[3] if len(dec) > 3 else 0.012
            nv = m_v(xf.m, n)
            if nv[2] / (math.sqrt(dot(nv, nv)) or 1.0) < 0.2:
                continue
            pts = []
            for u, v in shape:
                q = xf((p[0] + t1[0] * u + t2[0] * v + n[0] * lf, p[1] + t1[1] * u + t2[1] * v + n[1] * lf, p[2] + t1[2] * u + t2[2] * v + n[2] * lf))
                pts.append(ox + q[0] * S)
                pts.append(oy - q[1] * S)
            c = hexc(color)
            self.bpoly(pts, c, c, "char")

    def draw_spots(self):
        S = self.S
        sc = self.sc
        a0 = self.t * 1.8
        for k in range(18):
            ang = a0 + k * 2.4
            rad = (1.0 + (k % 5) * 0.45) * S
            x = self.disco_x + math.cos(ang) * rad
            y = self.y - 0.5 * S + math.sin(ang) * rad * 0.55
            r = (4 + (k % 3) * 2) * sc
            col = DISCO[k % 5]
            self.boval(x - r, y - r * 0.7, x + r, y + r * 0.7, col, col, "fx")

    def draw_disco(self):
        S = self.S
        sc = self.sc
        e = 1 - (1 - self.disco) ** 3
        bx = self.disco_x
        by = -0.6 * S + (self.disco_y + 0.6 * S) * e
        self.batch.append("%s create line %.1f 0 %.1f %.1f -fill #8c8c8c -width %d -tags fx" % (self.cvw, bx, bx, by - 0.38 * S, max(1, int(2 * sc))))
        self.batch.append("%s create rectangle %.1f %.1f %.1f %.1f -fill #6e6e6e -outline %s -tags fx" % (self.cvw, bx - 0.06 * S, by - 0.44 * S, bx + 0.06 * S, by - 0.37 * S, OUT))
        xf = CAM * R(rot_y(self.t * 1.8))
        vs = [xf(v) for v in self.m_ball.verts]
        pts = [(bx + v[0] * S, by - v[1] * S) for v in vs]
        hp = hull(pts)
        self.bpoly([c for p in hp for c in p], OUT, OUT, "fx", self.ow, "-joinstyle round")
        lx, ly, lz = LIGHT
        hx, hy, hz = HALF
        faces = []
        for fi, f in enumerate(self.m_ball.faces):
            a = vs[f[0]]
            b = vs[f[1]]
            c = vs[f[2]]
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            wx, wy, wz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx = uy * wz - uz * wy
            ny = uz * wx - ux * wz
            nz = ux * wy - uy * wx
            if nz <= 0:
                continue
            l = math.sqrt(nx * nx + ny * ny + nz * nz)
            nx, ny, nz = nx / l, ny / l, nz / l
            lam = max(0.0, nx * lx + ny * ly + nz * lz)
            spec = nx * hx + ny * hy + nz * hz
            if spec > 0.94 or math.sin(self.t * 6 + self.ball_phase[fi]) > 0.94:
                col = "#ffffff"
            else:
                g = int(self.ball_cols[fi] * (0.55 + 0.45 * lam))
                col = "#%02x%02x%02x" % (g, g, min(255, g + 14))
            d = (a[2] + b[2] + c[2]) / 3
            faces.append((d, [q for k in f for q in pts[k]], col))
        faces.sort(key=lambda q: q[0])
        for _, poly, col in faces:
            self.bpoly(poly, col, "#55555f", "fx")

    def draw_star(self, x, y):
        r1 = 7 * self.sc
        r2 = 3 * self.sc
        pts = []
        for i in range(8):
            a = math.pi / 4 * i + self.t * 2
            r = r1 if i % 2 == 0 else r2
            pts.append(x + r * math.cos(a))
            pts.append(y + r * math.sin(a))
        self.bpoly(pts, "#ffd54a", OUT, "fx", max(1, int(1.5 * self.sc)))

    def draw_shh(self):
        cv = self.cv
        sc = self.sc
        tid = cv.create_text(0, 0, text=self.shh[0], anchor="nw", font=("Segoe UI", 9, "italic"), fill="#5a524c", tags="fx")
        x1, y1, x2, y2 = cv.bbox(tid)
        pad = 6 * sc
        w, h = x2 - x1 + 2 * pad, y2 - y1 + 2 * pad
        hx, hy = self.top
        bx = clamp(hx - w / 2, self.area[0] + 4, self.area[2] - w - 4)
        by = max(self.area[1] + 4, hy - 12 * sc - h)
        cv.create_rectangle(bx, by, bx + w, by + h, fill="#f7f3ec", outline="#b8aea4", width=1, tags="fx")
        cv.coords(tid, bx + pad, by + pad)
        cv.tag_raise(tid)

    def draw_bubble(self):
        if self.shh and not self.speech:
            self.draw_shh()
        if not self.speech:
            return
        cv = self.cv
        sc = self.sc
        text = self.speech
        n = min(len(text), int(self.sp_t * 40) + 1)
        pad = 10 * sc
        tid = cv.create_text(0, 0, text=text, anchor="nw", width=230 * sc, font=self.font, fill=OUT, tags="fx")
        x1, y1, x2, y2 = cv.bbox(tid)
        bw = x2 - x1 + 2 * pad
        bh = y2 - y1 + 2 * pad
        hx, hy = self.top
        gap = 14 * sc
        bx = clamp(hx - bw / 2, self.area[0] + 6, self.area[2] - bw - 6)
        if hy - gap - bh > self.area[1] + 4:
            by = hy - gap - bh
            tip = (hx, hy - 3 * sc)
            edge = by + bh
        else:
            by = self.y + 20 * sc
            tip = (self.x, self.y + 6 * sc)
            edge = by
        tx = clamp(tip[0], bx + 18 * sc, bx + bw - 18 * sc)
        r = 12 * sc
        tw = 8 * sc
        X1, Y1, X2, Y2 = bx, by, bx + bw, by + bh
        if edge == Y2:
            tail = [tx + tw, edge, tx + tw, edge, tip[0], tip[1], tip[0], tip[1], tx - tw, edge, tx - tw, edge]
            pts = [X1 + r, Y1, X2 - r, Y1, X2, Y1, X2, Y1 + r, X2, Y2 - r, X2, Y2, X2 - r, Y2] + tail + [X1 + r, Y2, X1, Y2, X1, Y2 - r, X1, Y1 + r, X1, Y1]
        else:
            tail = [tx - tw, edge, tx - tw, edge, tip[0], tip[1], tip[0], tip[1], tx + tw, edge, tx + tw, edge]
            pts = [X1 + r, Y1] + tail + [X2 - r, Y1, X2, Y1, X2, Y1 + r, X2, Y2 - r, X2, Y2, X2 - r, Y2, X1 + r, Y2, X1, Y2, X1, Y2 - r, X1, Y1 + r, X1, Y1]
        cv.create_polygon(pts, smooth=True, fill="white", outline=OUT, width=max(2, int(2 * sc)), tags="fx")
        cv.coords(tid, bx + pad, by + pad)
        cv.itemconfigure(tid, text=text[:n])
        cv.tag_raise(tid)

    def frame_ms(self):
        st = self.state
        if getattr(self, "ex_race", None) is not None:
            return 16
        if st in ("fetch_wait", "couch_wait", "break_wait") and not self.speech:
            return 250
        if st == "sleep" and self.kw.get("in_bed") and self.vh == 0:
            return 150
        if st in CALM and not self.moving and self.h == self.floor and self.vh == 0 and self.disco <= 0:
            return 80
        if st in ("fetch_wait", "couch_wait", "break_wait", "drink_wait") or (st == "pc_sleep" and self.kw.get("ph") == "zz"):
            return 250
        if st == "breakfast" and self.kw.get("ph") in ("fetch", "tubwait", "gone") and not self.speech:
            return 200
        if st in ("walk", "to_bed", "enter", "fetch", "fetch_back", "couch_out", "couch_in", "couch_climb", "couch_away", "break_out", "drink_go", "drink_back", "nap_go", "bed_away"):
            return 40
        return 33

    def tick(self):
        if not self.alive:
            return
        start = time.perf_counter()
        dt = min(0.25, start - self.last)
        self.last = start
        now = time.time()
        if now - self.wall > 8.0:
            self.resumed = True
        self.wall = now
        try:
            while True:
                try:
                    name = self.inbox.get_nowait()
                except queue.Empty:
                    break
                self.menu_cmd(name)
            self.update(dt)
            if not self.alive:
                self.unlock_cursor()
                self.sys.alive = False
                self.mic.alive = False
                self.helper.close()
                self.stop_tray()
                self.root.destroy()
                return
            self.build()
            if self.state == "grab" and self.grabbing:
                self.lock_cursor(*self.hand)
            elif self.clipped:
                self.unlock_cursor()
            if self.carry is not None:
                self.place_carry()
            self.render()
        except Exception:
            self.unlock_cursor()
            raise
        finally:
            if self.alive:
                spent = (time.perf_counter() - start) * 1000
                self.root.after(max(3, int(self.frame_ms() - spent)), self.tick)

    def run(self):
        try:
            self.root.mainloop()
        finally:
            if self.ov is not None:
                self.ov.close()
            self.unlock_cursor()
            self.helper.close()
            self.stop_tray()


if __name__ == "__main__":
    if single_instance():
        Buddy().run()
