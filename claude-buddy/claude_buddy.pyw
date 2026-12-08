import base64
import ctypes
import math
import queue
import random
import re
import subprocess
import sys
import threading
import time
import tkinter as tk

WIN = sys.platform == "win32"
KEY = "#ff00fe"
BG = KEY if WIN else "#3a6ea5"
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
FREE = ("idle", "walk", "look")
POKE_CHASE = ("idle", "walk", "look", "wave", "dance", "dizzy", "to_bed", "chase")
CALM = ("idle", "look", "watch", "dizzy")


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


def bucket(r1, r2, hgt, seg):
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
        cols.append(POP_RED if j % 2 == 0 else POP_WHITE)
        fs.append((1, t0, t1))
        cols.append(KERNEL2)
        fs.append((0, b1, b0))
        cols.append(POP_RED)
    return Mesh(vs, fs, POP_RED, (0.0, hgt / 2, 0.0), cols)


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
    band = round((0.7 + 0.32 * clamp(i, 0.0, 1.0)) / 0.05) * 0.05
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
    "morning": ["Good morning! I'll be down here if you need me.", "Morning! Coffee first, then chaos?"],
    "afternoon": ["Hey! Mind if I hang out on your screen for a bit?", "Afternoon! What are we working on?"],
    "evening": ["Evening! Long day?", "Hey there. I'll keep you company tonight."],
    "night": ["It's pretty late. Want some company?", "Night owl, huh? Same. Well, I don't really sleep."],
    "idle": [
        "Just stretching my legs. Well, my feet.",
        "Your desktop is cozy.",
        "I'm not up to anything. Promise.",
        "I'm made of a few hundred triangles. Don't tell anyone.",
        "Don't mind me.",
        "Thinking about tokens again.",
        "I wonder what's in all these folders.",
        "This beats living in a terminal.",
        "You know you can pick me up, right?",
        "Click my bed if you want me to nap.",
        "I could get used to this.",
        "Hmm. What should I do next?",
        "Is it weird that I like it here?",
        "I'd help with that, but I'm busy walking.",
    ],
    "look": ["Whatcha doing?", "Ooh, what's that?", "I'm watching. Supportively.", "Looks good from here."],
    "chase": ["Ooh, a cursor!", "Hold still!", "I'm borrowing that.", "Come here, little arrow!"],
    "poke_chase": ["Ooh, you want to play? Here I come!", "You poked me. Now I want your mouse.", "Tag! Wait, I'm it. Get back here!", "That's my cue!"],
    "wake_chase": ["Huh? Oh, it's you! Gimme that mouse!", "I'm up! And I want your cursor.", "Who woke me up? Get over here!"],
    "grab": ["Mine now. Five seconds, no take-backs.", "Let's go this way instead.", "Trust me, it's better over here.", "Just a little detour."],
    "release": ["Okay, you can have it back.", "There. Much better spot.", "Fine, fine. Back to work.", "That was fun. For me."],
    "escape": ["You're too fast for me.", "Okay, you win this time.", "I'll get it next time."],
    "held": ["Whoa, hey!", "Put me down!", "I didn't know I could fly!", "Gentle, I'm low-poly!"],
    "thrown": ["Wheee!", "Aaaah!", "Not again!"],
    "wall": ["Ow!", "Oof.", "Wall. Found it."],
    "dizzy": ["Everything's spinning.", "I'm okay. I think.", "Ten out of ten. Please don't do that again.", "Which way is up?"],
    "drop": ["Thanks for the lift.", "Nice view up there.", "Back on solid ground."],
    "fetch": ["Hang on, I'll be right back.", "Wait here. I've got something for you.", "Be right back!"],
    "deliver": ["Brought you a note!", "Special delivery.", "Here, I wrote you something."],
    "wave": ["Hi!", "Hey you.", "Just saying hi.", "Hello again!"],
    "dance": ["Dance break!", "I've got moves.", "Nobody's watching, right?"],
    "bed": ["Gonna rest my eyes for a sec.", "Just a tiny nap.", "Bedtime. Wake me up if you need anything."],
    "bed_long": ["Five minute nap? Don't mind if I do.", "Okay, okay. Nap time."],
    "wake": ["I'm up! I'm up.", "I wasn't sleeping. I was thinking.", "That was a good nap."],
    "shh": ["Shh, I'm watching!", "Not now, it's getting good.", "Shh!"],
    "shorts": ["Five minutes of Shorts? Okay, that's enough.", "Shorts again? I'm stepping in."],
    "shorts_done": ["Closed it. You're welcome.", "There. Go do something cool instead."],
    "shorts_miss": ["Huh, you already left. Good call."],
    "couch_get": ["Ooh, a video? Hang on, let me get the couch.", "Movie time! Be right back with the couch."],
    "watch_start": ["Perfect. Popcorn's ready.", "Okay, I'm comfy. Let's watch."],
    "watch": ["Ooh, good part.", "Mm, popcorn.", "Wait, what just happened?", "I'd watch this again.", "This is my favorite part. Probably."],
    "brk_popcorn": ["Out of popcorn. Getting more, don't pause it!", "Popcorn refill, be right back."],
    "brk_bathroom": ["Bathroom break! Be right back.", "Gotta go to the bathroom. Don't let anything happen."],
    "brk_drink": ["Grabbing a drink. Want anything?", "Getting a drink, be right back."],
    "back_popcorn": ["Got more popcorn!", "Refilled. What did I miss?"],
    "back_bathroom": ["I'm back! What did I miss?", "Okay, I'm back."],
    "back_drink": ["Got my drink. Okay, where were we?", "Back with a drink!"],
    "couch_done": ["That was a good one!", "Good video. Okay, the couch goes back."],
    "couch_gone": ["Back to the void it goes.", "Couch stored. Somewhere."],
    "poke": ["Hey!", "That tickles.", "Yes?", "Boop."],
    "note_gone": ["Hey, I made that!", "Fair enough.", "I'll write you another one."],
    "note_stolen": ["Hey, I was delivering that!", "Okay, you take it from here."],
    "break": ["You've been at it a while. Maybe take a quick break?", "Stretch time! I'll wait."],
    "bye": ["Bye! See you later.", "Okay, I'll go. Have a good one!"],
    "calm_on": ["Fine, I'll leave your mouse alone.", "Okay, no more mouse stealing. Probably."],
    "calm_off": ["Your mouse is fair game again.", "Oh, it's on now."],
    "voice_on": ["Can you hear me now?", "Testing, testing."],
}

NOTES = [
    "Drink some water. I'd do it too, but, you know.",
    "Reminder: you're doing better than you think.",
    "Hi. That's the whole note.",
    "Take a break. The bugs will still be there when you get back.",
    "This note is load-bearing. Do not remove.",
    "Saved your work? Just checking.",
    "Stretch your back. Yes, right now.",
    "I believe in you. Statistically speaking.",
    "Remember to blink. I'm doing it right now.",
    "Today's forecast: 100% chance of me.",
    "If it works on the first try, be suspicious.",
    "You can pick me up and throw me. I'm not mad about it.",
    "Have you eaten today?",
    "Small steps still count.",
    "Fun fact: I can't actually honk.",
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
  }
}
if ($s -ne $null) { while ($s.State -eq 'Speaking') { Start-Sleep -Milliseconds 100 } }
"""


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


def dpi_aware():
    if not WIN:
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


class Helper:
    def __init__(self):
        self.on = True
        self.p = None
        self.q = queue.Queue()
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
        return self.on and self.p is not None

    def send(self, text):
        if self.p is None:
            return
        try:
            self.p.stdin.write(text.encode("ascii", "ignore").replace(b"\n", b" ").replace(b"\r", b" ") + b"\n")
            self.p.stdin.flush()
        except Exception:
            self.p = None

    def say(self, text):
        if self.on:
            self.send("S" + text)

    def hush(self):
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


class Buddy:
    def __init__(self):
        dpi_aware()
        self.root = root = tk.Tk()
        root.title("Claude Buddy")
        root.overrideredirect(True)
        if WIN:
            self.W, self.H = root.winfo_screenwidth(), root.winfo_screenheight() - 1
        else:
            self.W, self.H = 1280, 800
        root.geometry("%dx%d+0+0" % (self.W, self.H))
        root.configure(bg=BG)
        if WIN:
            root.attributes("-transparentcolor", KEY)
        root.attributes("-topmost", True)
        self.sc = max(1.0, root.winfo_fpixels("1i") / 96.0)
        self.S = 84 * self.sc
        self.ow = max(2, int(round(3.2 * self.sc)))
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
                self.u = u
                root.update_idletasks()
                self.hwnd = u.GetParent(root.winfo_id())
            except Exception:
                self.u = None

        self.m_body = ellipsoid(BODY_R[0], BODY_R[1], BODY_R[2], 14, 9, IVORY, TAPER)
        self.m_arm = ellipsoid(0.085, 0.16, 0.085, 7, 5, IVORY, 0.0, (0.0, -0.15, 0.0))
        self.m_foot = ellipsoid(0.13, 0.075, 0.18, 7, 4, CLAY, 0.0, (0.0, 0.075, 0.05))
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
        ]
        self.m_bucket = bucket(0.11, 0.15, 0.3, 10)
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
        self.bed = (self.W - 1.25 * self.S, self.H - 0.8 * self.S)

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
        self.steal = True
        self.last_steal = 15.0
        self.last_note = 0.0
        self.last_nap = 60.0
        self.next_chat = 40.0
        self.next_break = 3600.0
        self.top_t = 0.0
        self.esc = 0.0
        self.last_line = {}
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
        self.ask_t = 0.0
        self.ask_hwnd = None
        self.ask_title = ""
        self.poll_t = 2.0
        self.alive = True
        self.state = "enter"
        self.st = 0.0
        self.kw = {}

        cv = self.cv
        self.draw_bed()
        cv.tag_bind("char", "<ButtonPress-1>", self.on_press)
        cv.tag_bind("char", "<ButtonPress-3>", self.on_menu)
        cv.tag_bind("bed", "<ButtonPress-1>", self.on_bed)
        cv.tag_bind("note", "<ButtonPress-1>", self.on_note_press)
        cv.tag_bind("note", "<Double-Button-1>", self.on_note_double)
        cv.bind("<B1-Motion>", self.on_motion)
        cv.bind("<ButtonRelease-1>", self.on_release)
        if not WIN:
            root.bind("<Escape>", lambda e: self.quit())

        self.v_voice = tk.BooleanVar(value=True)
        self.v_steal = tk.BooleanVar(value=True)
        m = tk.Menu(root, tearoff=0)
        m.add_command(label="Say something", command=lambda: self.say(self.line("idle")))
        m.add_command(label="Wave", command=lambda: self.cmd("wave"))
        m.add_command(label="Dance", command=lambda: self.cmd("dance"))
        m.add_command(label="Bring me a note", command=lambda: self.cmd("fetch"))
        m.add_command(label="Take a nap", command=lambda: self.cmd("to_bed"))
        m.add_separator()
        m.add_checkbutton(label="Talk out loud", variable=self.v_voice, command=self.toggle_voice)
        m.add_checkbutton(label="Mess with my mouse", variable=self.v_steal, command=self.toggle_steal)
        m.add_separator()
        m.add_command(label="Clear notes", command=self.clear_notes)
        m.add_command(label="Quit", command=self.quit)
        self.menu = m

        self.set_state("enter")
        self.last = time.perf_counter()
        root.after(50, self.tick)

    def cursor(self):
        if self.u:
            p = POINT()
            self.u.GetCursorPos(ctypes.byref(p))
            return p.x, p.y
        return self.root.winfo_pointerxy()

    def set_cursor(self, x, y):
        if self.u:
            self.u.SetCursorPos(int(x), int(y))
        else:
            self.root.event_generate("<Motion>", warp=True, x=int(x), y=int(y))

    def lock_cursor(self, x, y):
        x, y = int(x), int(y)
        if self.u:
            try:
                r = RECT(x, y, x + 1, y + 1)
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

    def keep_on_top(self):
        if self.u and self.hwnd:
            try:
                self.u.SetWindowPos(self.hwnd, ctypes.c_void_p(-1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
            except Exception:
                pass

    def line(self, cat):
        opts = LINES[cat]
        last = self.last_line.get(cat)
        pick = random.choice([o for o in opts if o != last] or opts)
        self.last_line[cat] = pick
        return pick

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

    def say(self, text, voice=True):
        self.speech = text
        self.sp_t = 0.0
        talk = voice and self.helper.live
        self.sp_talk = len(text) / (14.0 if talk else 40.0)
        self.sp_end = max(len(text) / 40.0, self.sp_talk) + 1.8 + len(text) * 0.02
        if talk:
            self.helper.say(text)

    def rand_point(self):
        bx, by = self.bed
        for _ in range(10):
            x, y = random.uniform(0.08, 0.92) * self.W, random.uniform(0.3, 0.93) * self.H
            if math.hypot(x - bx, (y - by) * 1.6) > 1.6 * self.S:
                break
        return x, y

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
        if name not in ("sleep", "watch", "couch_climb"):
            self.floor = 0.0
        fn = getattr(self, "on_" + name, None)
        if fn:
            fn()

    def cmd(self, name):
        if self.state not in POKE_CHASE + ("sleep",) or not self.visible():
            return
        self.end_activity()
        self.set_state(name)

    def end_activity(self):
        self.carry = None
        self.grabbing = False

    def pick(self):
        opts = [("walk", 40), ("look", 8), ("chat", 8), ("wave", 4), ("dance", 4)]
        if self.t - self.last_nap > 150:
            opts.append(("to_bed", 5))
        if len(self.notes) < 5 and self.t - self.last_note > 70:
            opts.append(("fetch", 7))
        if self.steal and self.t - self.last_steal > 45:
            opts.append(("chase", 10))
        r = random.uniform(0, sum(w for _, w in opts))
        choice = opts[-1][0]
        for name, w in opts:
            r -= w
            if r <= 0:
                choice = name
                break
        if choice == "chat":
            self.say(self.line("idle"))
            self.set_state("idle")
        else:
            self.set_state(choice)

    def on_enter(self):
        self.x = -0.9 * self.S
        self.y = self.H * 0.75
        self.tx = self.W * 0.28

    def st_enter(self, dt):
        if self.walk_to(self.tx, self.y, 1.1, dt, free=True):
            self.set_state("wave", line=self.greeting())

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

    def on_look(self):
        if random.random() < 0.5:
            self.say(self.line("look"))

    def st_look(self, dt):
        cx, cy = self.cursor()
        self.face(cx - self.x, cy - self.y)
        if self.st > 2.6:
            self.set_state("idle")

    def on_wave(self):
        self.yaw_t = 0.0
        self.say(self.kw.get("line") or self.line("wave"))

    def st_wave(self, dt):
        self.yaw_t = 0.0
        if self.st > 2.8:
            self.set_state("idle")

    def on_dance(self):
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
        self.say(self.kw.get("line") or self.line("bed"))

    def st_to_bed(self, dt):
        bx, by = self.bed
        if self.walk_to(bx, by, 1.4, dt, free=True):
            self.set_state("sleep", dur=self.nap_for)

    def on_sleep(self):
        self.floor = BED_FLOOR
        self.vh = 2.4
        self.yaw_t = 0.25
        self.nap_for = self.kw.get("dur", 20.0)

    def st_sleep(self, dt):
        self.yaw_t = 0.25
        if self.st > self.nap_for:
            self.wake(False)

    def wake(self, chase):
        self.floor = 0.0
        self.vh = 2.6
        if chase and self.steal:
            self.say(self.line("wake_chase"))
            self.set_state("chase", delay=0.6, poked=True)
        else:
            self.say(self.line("wake"))
            self.set_state("walk")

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
        if self.walk_to(self.tx, self.ty, 1.5, dt, back=True):
            self.drag_target()
        if self.st >= 5.0 or not self.steal:
            self.grabbing = False
            self.unlock_cursor()
            self.last_steal = self.t
            self.say(self.line("release"))
            self.set_state("idle")

    def on_fetch(self):
        self.last_note = self.t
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
        n = Note(self, self.next_note())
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

    def x_button(self):
        if self.u and self.yt_hwnd:
            try:
                r = RECT()
                if self.u.GetWindowRect(self.yt_hwnd, ctypes.byref(r)):
                    return min(r.right, self.W) - 26 * self.sc, max(6, r.top + 16 * self.sc)
            except Exception:
                pass
        return self.W - 26 * self.sc, 16 * self.sc

    def close_tab(self):
        if not self.u or not self.yt_hwnd:
            return False
        try:
            fg = self.u.GetForegroundWindow()
            if fg and fg == self.yt_hwnd and "YouTube" in self.win_text(fg):
                for vk, fl in ((0x11, 0), (0x57, 0), (0x57, 2), (0x11, 2)):
                    self.u.keybd_event(vk, 0, fl, 0)
                return True
        except Exception:
            pass
        return False

    def on_shorts_go(self):
        self.say(self.line("shorts"))
        self.xb = self.x_button()

    def st_shorts_go(self, dt):
        tx = clamp(self.xb[0] - 0.42 * self.S, 0.55 * self.S, self.W - 0.55 * self.S)
        if self.walk_to(tx, 1.5 * self.S, 2.4, dt) or self.st > 10:
            self.set_state("shorts_hit")

    def st_shorts_hit(self, dt):
        self.yaw_t = 0.0
        k = self.kw
        if not k.get("jumped") and self.st > 0.35:
            k["jumped"] = True
            self.vh = 3.8
        if k.get("jumped") and not k.get("hit") and self.vh <= 0.3:
            k["hit"] = True
            ok = self.close_tab()
            self.shorts_time = 0.0
            self.yt_mode = None
            self.say(self.line("shorts_done" if ok else "shorts_miss"))
        if k.get("hit") and self.h == 0 and self.vh == 0 and self.st > 1.2:
            self.set_state("idle")

    def couch_spot(self):
        return self.W * 0.5, self.H - 0.35 * self.S

    def on_couch_out(self):
        self.say(self.line("couch_get"))
        self.tx, self.ty = -1.0 * self.S, self.couch_spot()[1]

    def st_couch_out(self, dt):
        if self.walk_to(self.tx, self.ty, 1.9, dt, free=True):
            self.set_state("couch_wait")

    def st_couch_wait(self, dt):
        if self.st > 0.9:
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
            if self.walk_to(cx + 1.45 * self.S, cy, 1.4, dt, free=True):
                k["hop"] = True
                self.floor = SEAT_FLOOR
                self.vh = 3.4
            return
        if self.walk_to(cx + 0.38 * self.S, cy, 2.0, dt, free=True) and self.h == self.floor and self.vh == 0:
            self.popcorn = True
            self.set_state("watch", back=k.get("back"))

    def on_watch(self):
        self.floor = SEAT_FLOOR
        self.next_comment = self.t + random.uniform(60, 120)
        back = self.kw.get("back")
        if back:
            self.say(self.line("back_" + back))
        else:
            self.say(self.line("watch_start"))

    def st_watch(self, dt):
        self.yaw_t = wrap(math.pi + 0.4)
        self.watch_time += dt
        if not self.video_on:
            self.set_state("couch_away")
            return
        if self.watch_time >= self.break_at:
            self.break_at += 600.0
            self.set_state("break_out")
            return
        if self.t > self.next_comment:
            self.next_comment = self.t + random.uniform(90, 200)
            self.say(self.line("watch"), voice=False)

    def on_break_out(self):
        self.break_kind = random.choice(["popcorn", "bathroom", "drink"])
        self.say(self.line("brk_" + self.break_kind))
        self.vh = 2.6
        self.tx, self.ty = self.W + 1.0 * self.S, self.couch[1]

    def st_break_out(self, dt):
        if self.walk_to(self.tx, self.ty, 1.5, dt, free=True):
            self.set_state("break_wait")

    def st_break_wait(self, dt):
        if not self.video_on:
            self.set_state("couch_away")
        elif self.st > (6.0 if self.break_kind == "bathroom" else 4.0):
            self.set_state("couch_climb", back=self.break_kind)

    def on_couch_away(self):
        self.say(self.line("couch_done"))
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
            self.say(self.line("couch_gone"))
            self.set_state("idle")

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
        if self.steal:
            self.say(self.line("poke_chase"))
            self.set_state("chase", delay=0.5, poked=True)
        else:
            self.say(self.line("poke"))
            self.set_state("idle")
            self.yaw_t = 0.0

    def on_press(self, e):
        if self.state in ("leave", "thrown", "grab", "shorts_hit"):
            return
        self.press = (e.x, e.y)

    def on_motion(self, e):
        if self.note_drag:
            n, ox, oy = self.note_drag
            n.move_to(e.x - ox, e.y - oy)
            return
        if self.press and self.state != "held":
            if math.hypot(e.x - self.press[0], e.y - self.press[1]) > 6 * self.sc:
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
        self.note_drag = (n, e.x - n.x, e.y - n.y)
        self.cv.tag_raise(n.tag)

    def on_note_double(self, e):
        n = self.note_at()
        if n is None:
            return
        self.note_drag = None
        if n is self.carry:
            self.carry = None
        n.destroy()
        self.notes.remove(n)
        if random.random() < 0.4 and self.state in FREE:
            self.say(self.line("note_gone"))

    def on_menu(self, e):
        try:
            self.menu.tk_popup(e.x_root, e.y_root)
        finally:
            self.menu.grab_release()

    def toggle_voice(self):
        self.helper.on = self.v_voice.get()
        if self.helper.on:
            self.say(self.line("voice_on"))
        else:
            self.helper.hush()

    def toggle_steal(self):
        self.steal = self.v_steal.get()
        if not self.steal:
            self.grabbing = False
            self.unlock_cursor()
        self.say(self.line("calm_off" if self.steal else "calm_on"))

    def clear_notes(self):
        for n in self.notes:
            n.destroy()
        self.notes = []
        self.carry = None
        self.note_drag = None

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
        if WIN:
            self.poll_t -= dt
            if self.poll_t <= 0:
                self.poll_t = 3.0
                self.poll_screen()
        shorts_now = self.yt_mode == "shorts" and self.t - self.yt_seen < 5
        if shorts_now:
            self.shorts_time += dt
            self.shorts_last = self.t
        elif self.t - self.shorts_last > 120:
            self.shorts_time = 0.0
        video_now = self.yt_mode == "video" and self.t - self.yt_seen < 20
        if video_now:
            if self.video_since is None:
                self.video_since = self.t
        else:
            self.video_since = None
        self.video_on = video_now and self.t - self.video_since > 6
        if self.state in FREE:
            if shorts_now and self.shorts_time > 300:
                self.end_activity()
                self.set_state("shorts_go")
            elif self.video_on:
                self.end_activity()
                self.set_state("couch_climb" if self.couch else "couch_out")
            elif self.couch is not None:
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
                self.esc += dt
                if self.esc > 1.0:
                    self.quit()
            else:
                self.esc = 0.0
        self.youtube(dt)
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
                self.z_t = 1.1
                self.zs.append([self.top[0] + 0.2 * self.S, self.top[1] + 0.1 * self.S, 0.0])
        for z in self.zs:
            z[2] += dt
            z[1] -= 24 * self.sc * dt
            z[0] += math.sin(z[2] * 3) * 12 * self.sc * dt + 8 * self.sc * dt
        self.zs = [z for z in self.zs if z[2] < 2.4]
        target = 1.0 if self.state == "dance" else 0.0
        self.disco += clamp(target - self.disco, -dt * 1.6, dt * 1.6)
        if self.t > self.next_chat:
            self.next_chat = self.t + random.uniform(35, 80)
            if not self.speech and self.state in FREE:
                self.say(self.line("idle"))
        if self.t > self.next_break:
            self.next_break += 3600
            if self.state in FREE:
                self.say(self.line("break"))
        self.top_t -= dt
        if self.top_t <= 0:
            self.top_t = 2.0
            self.keep_on_top()

    def build(self):
        t = self.t
        st = self.state
        br = math.sin(t * (1.3 if st == "sleep" else 2.4))
        bob = 0.0
        lean = 0.0
        roll = 0.0
        sx = 1 - 0.012 * br
        sy = 1 + (0.04 if st == "sleep" else 0.022) * br
        side = 0.2 + 0.03 * br
        arms = [[side, 0.0], [side, 0.0]]
        feet = [[0.0, 0.0], [0.0, 0.0]]
        spin = t * 0.6
        pulse = 1.0
        kernel = False
        chew = False
        if self.moving:
            spd = self.mspeed
            amp = min(1.0, spd)
            run = clamp((spd - 1.4) / 1.4, 0.0, 1.0)
            s = math.sin(self.phase)
            c = math.cos(self.phase)
            stride = (0.1 + 0.06 * run) * amp
            lift = (0.06 + 0.05 * run) * amp
            feet[0] = [lift * max(0.0, c), stride * s]
            feet[1] = [lift * max(0.0, -c), -stride * s]
            bob = 0.035 * abs(c) * amp
            roll = 0.07 * s * amp
            arms[0][1] = 0.5 * s * amp
            arms[1][1] = -0.5 * s * amp
            lean = (0.06 + 0.2 * run) if self.moving > 0 else -0.05
        if st == "chase":
            w = 0.1 * math.sin(t * 14)
            arms = [[0.15, -1.35 + w], [0.15, -1.35 - w]]
        elif st == "grab" and self.grabbing:
            arms[1] = [0.1, -1.6]
            arms[0] = [0.4 + 0.12 * math.sin(t * 8), 0.2]
        elif st in ("fetch_back", "couch_in") or (st == "couch_away" and self.kw.get("pushing")):
            arms = [[0.12, -1.4], [0.12, -1.4]]
        elif st in ("wave", "leave"):
            arms[1] = [2.75 + 0.4 * math.sin(t * 11), -0.2]
        elif st == "shorts_hit":
            arms[1] = [2.95 + 0.1 * math.sin(t * 20), -0.1]
            arms[0] = [0.6, 0.0]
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
        elif st == "sleep":
            sit = min(1.0, self.st * 1.5)
            bob = -0.08 * sit
            feet = [[0.0, 0.18 * sit], [0.0, 0.18 * sit]]
            lean = -0.25 * sit
            arms = [[0.35, -0.25 * sit], [0.35, -0.25 * sit]]
            spin = t * 0.2
        elif st == "watch":
            bob = -0.05
            feet = [[0.03, 0.17], [0.03, 0.17]]
            lean = -0.08
            p = (self.st % 4.5) / 4.5
            if p < 0.2:
                k = p / 0.2
                arms[1] = [0.2 + 1.0 * k, 0.25 * k]
            elif p < 0.42:
                k = (p - 0.2) / 0.22
                arms[1] = [1.2 - 1.05 * k, 0.25 - 1.95 * k]
                kernel = True
            elif p < 0.7:
                arms[1] = [0.15, -1.7]
                chew = True
            else:
                k = (p - 0.7) / 0.3
                arms[1] = [0.15 + 0.05 * k, -1.7 * (1 - k)]
            if chew:
                bob += 0.012 * abs(math.sin(t * 14))
        talking = self.speech is not None and self.sp_t < self.sp_talk
        if talking:
            k = abs(math.sin(t * 10))
            pulse = 1 + 0.06 * k
            bob += 0.012 * k
        sy *= 1 - 0.22 * self.squash
        sx *= 1 + 0.16 * self.squash

        root = CAM * T(0.0, self.h, 0.0) * R(rot_y(self.yaw))
        frame = root * T(0.0, PIV + bob, 0.0) * R(rot_z(roll)) * R(rot_x(lean))
        body = frame * R(scl(sx, sy, sx)) * T(0.0, BY - PIV, 0.0)
        top = frame * T(0.0, (BY - PIV + BODY_R[1]) * sy - 0.03, 0.0)
        spark = top * T(0.0, 0.27, 0.0) * R(rot_x(-0.3)) * R(rot_z(spin)) * R(scl(pulse, pulse, pulse))
        sh_y = (BY + 0.02 - PIV) * sy
        arm_xf = []
        for i, sg in enumerate((-1, 1)):
            arm_xf.append(frame * T(sg * 0.44 * sx, sh_y, 0.0) * R(rot_z(sg * arms[i][0])) * R(rot_x(arms[i][1])))
        foot_xf = []
        for i, sg in enumerate((-1, 1)):
            foot_xf.append(root * T(sg * 0.19, feet[i][0], feet[i][1]) * R(rot_y(sg * 0.12)))

        U = []
        U.append(([(self.m_body, body, 0)], body(self.m_body.center)[2], True))
        for i in range(2):
            U.append(([(self.m_arm, arm_xf[i], 0)], arm_xf[i](self.m_arm.center)[2] + 0.2, False))
            U.append(([(self.m_foot, foot_xf[i], 0)], foot_xf[i](self.m_foot.center)[2], False))
        U.append(([(self.m_stalk, top, 0)], top(self.m_stalk.center)[2] + 0.02, False))
        U.append(([(r, spark, 0) for r in self.m_rays] + [(self.m_hub, spark, 1)], spark((0.0, 0.0, 0.0))[2] + 0.05, False))
        if kernel:
            kx = arm_xf[1] * T(0.0, -0.33, 0.0)
            U.append(([(self.m_kernel, kx, 0)], kx((0.0, 0.0, 0.0))[2] + 0.25, False))
        S = self.S
        ox, oy = self.x, self.y
        if self.couch is not None:
            cx, cy = self.couch
            croot = CAM * T((cx - ox) / S, 0.0, (cy - oy) / (S * SP)) * R(rot_y(math.pi))
            for mesh in self.m_couch:
                U.append(([(mesh, croot, 0)], croot(mesh.center)[2], False))
            if self.popcorn:
                bx = croot * T(0.5, 0.45, 0.0)
                U.append(([(self.m_bucket, bx, 0)] + [(m, bx, 1) for m in self.m_kernels], bx((0.0, 0.15, 0.0))[2], False))
        U.sort(key=lambda u: u[1])
        self.units = U
        self.decal_xf = body

        hp = arm_xf[1]((0.0, -0.31, 0.0))
        self.hand = (ox + hp[0] * S, oy - hp[1] * S)
        tp = spark((0.0, 0.22, 0.0))
        self.top = (ox + tp[0] * S, oy - tp[1] * S)

        self.stars = []
        if st == "dizzy":
            for k in range(3):
                a = t * 3.2 + k * 2 * math.pi / 3
                p = frame((0.34 * math.cos(a), (BY - PIV + BODY_R[1]) * sy + 0.08, 0.34 * math.sin(a)))
                self.stars.append((ox + p[0] * S, oy - p[1] * S))

        if st == "sleep":
            self.eyes = "closed"
        elif st in ("wave", "dance", "leave"):
            self.eyes = "happy"
        elif st == "dizzy":
            self.eyes = "x"
        elif self.blink_t > 0:
            self.eyes = "closed"
        else:
            self.eyes = "open"
        if st in ("held", "thrown") or (st == "chase" and self.st < 0.6):
            self.mouth_shape = "o"
        elif talking or chew:
            self.mouth_shape = "open"
            self.mouth = 0.3 + 0.7 * abs(math.sin(t * 13))
        else:
            self.mouth_shape = "smile"

    def decal_list(self):
        out = []
        for a in self.a_blush:
            out.append((a, ell(0, 0, 0.055, 0.028), BLUSH))
        for a in self.a_eyes:
            if self.eyes == "open":
                out.append((a, ell(0, 0, 0.048, 0.074), INK))
                out.append((a, ell(-0.014, 0.026, 0.017, 0.021, 8), WHITE))
            elif self.eyes == "closed":
                out.append((a, arc_shape(0.05, 0.018, 0.011), INK))
            elif self.eyes == "happy":
                out.append((a, arc_shape(0.05, 0.026, 0.012, up=True), INK))
            else:
                out.append((a, bar(0.785, 0.045, 0.011), INK))
                out.append((a, bar(-0.785, 0.045, 0.011), INK))
        a = self.a_mouth
        if self.mouth_shape == "o":
            out.append((a, ell(0, -0.01, 0.032, 0.04), MOUTH))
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
        return out

    def bpoly(self, pts, fill, outline, tag, width=0, extra=""):
        s = "%s create polygon %s -fill %s -outline %s -tags %s" % (self.cvw, " ".join(["%.1f" % c for c in pts]), fill, outline or "{}", tag)
        if width:
            s += " -width %d" % width
        if extra:
            s += " " + extra
        self.batch.append(s)

    def boval(self, x1, y1, x2, y2, fill, outline, tag, extra=""):
        s = "%s create oval %.1f %.1f %.1f %.1f -fill %s -outline %s -tags %s" % (self.cvw, x1, y1, x2, y2, fill, outline or "{}", tag)
        if extra:
            s += " " + extra
        self.batch.append(s)

    def flush(self):
        if self.batch:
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
        units = [([(self.m_cushion, CAM, 0), (self.m_rim, CAM, 1)], 0.0, False), ([(self.m_pillow, CAM, 0)], 1.0, False)]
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
        if self.disco > 0.5:
            self.draw_spots()
        self.draw_units(self.units, ox, oy, "char", self.draw_decals)
        for sx, sy in self.stars:
            self.draw_star(sx, sy)
        for z in self.zs:
            s = (7 + z[2] * 5) * self.sc
            pts = [c for u, v in Z_SHAPE for c in (z[0] + u * s, z[1] + v * s)]
            self.bpoly(pts, "white", OUT, "fx", max(1, int(1.5 * self.sc)))
        if self.disco > 0.001:
            self.draw_disco()
        self.flush()
        self.draw_bubble()

    def draw_decals(self):
        xf = self.decal_xf
        S = self.S
        ox, oy = self.x, self.y
        for (p, n, t1, t2), shape, color in self.decal_list():
            nv = m_v(xf.m, n)
            if nv[2] / (math.sqrt(dot(nv, nv)) or 1.0) < 0.2:
                continue
            pts = []
            for u, v in shape:
                q = xf((p[0] + t1[0] * u + t2[0] * v + n[0] * 0.012, p[1] + t1[1] * u + t2[1] * v + n[1] * 0.012, p[2] + t1[2] * u + t2[2] * v + n[2] * 0.012))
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

    def draw_bubble(self):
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
        bx = clamp(hx - bw / 2, 6, self.W - bw - 6)
        if hy - gap - bh > 4:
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
        if st in ("fetch_wait", "couch_wait", "break_wait") and not self.speech:
            return 250
        if st == "sleep" and self.h == self.floor and self.vh == 0:
            return 150
        if st in CALM and not self.moving and self.h == self.floor and self.vh == 0 and self.disco <= 0:
            return 80
        if st in ("walk", "to_bed", "enter", "fetch", "fetch_back", "couch_out", "couch_in", "couch_climb", "couch_away", "break_out"):
            return 40
        return 33

    def tick(self):
        if not self.alive:
            return
        start = time.perf_counter()
        dt = min(0.25, start - self.last)
        self.last = start
        try:
            self.update(dt)
            if not self.alive:
                self.unlock_cursor()
                self.helper.close()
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
                self.root.after(max(1, int(self.frame_ms() - spent)), self.tick)

    def run(self):
        try:
            self.root.mainloop()
        finally:
            self.unlock_cursor()
            self.helper.close()


if __name__ == "__main__":
    Buddy().run()
