import math
import random

NAMES = (
    "Mesh", "ellipsoid", "box", "bucket", "tint", "moved", "aim", "Xf", "T", "R", "rot_x", "rot_y", "rot_z", "scl",
    "CAM", "SP", "CP", "PITCH", "G", "OUT", "clamp", "lerp3", "smooth", "inv_pt", "m_mul", "hexc", "sub", "add",
    "mul", "dot", "norm",
)

Mesh = ellipsoid = box = bucket = tint = moved = aim = Xf = T = R = rot_x = rot_y = rot_z = scl = CAM = SP = CP = PITCH = G = OUT = clamp = lerp3 = smooth = inv_pt = m_mul = hexc = sub = add = mul = dot = norm = None

EX_LINES = {
    "ball_start": ["Ball time!", "Heads up!", "Watch this kick!"],
    "ball_kick": ["Kick!", "Goal!", "Boing!", "Got it!"],
    "ball_end": ["Okay, I'm tired.", "Best game ever.", "I win. I was the only player."],
    "ball_hey": ["Hey, nice pass!", "Ooh, you want to play?", "My turn!"],
    "guitar_start": ["This one's for you.", "Okay, I know three chords.", "Ahem. A little music."],
    "guitar_end": ["Thank you, thank you!", "Nailed it.", "Encore? No? Okay."],
    "paint_start": ["Time for some art.", "Hold on, I feel inspired.", "Let me paint something."],
    "paint_end": ["A masterpiece.", "I'll call it Untitled Number Seven.", "Put this one in a museum."],
    "plant_start": ["Gotta water my little plant.", "Grow, buddy, grow!", "Plant time."],
    "plant_end": ["Look, it bloomed!", "Smells so nice.", "Isn't it pretty?"],
    "bubbles": ["Bubbles!", "Ooh, look at that one.", "So many bubbles."],
    "yoga": ["Stretch break.", "Breathe in. Breathe out.", "Little yoga moment."],
    "yoga_end": ["Namaste.", "Ahh, much better."],
    "meditate": ["Finding my inner peace.", "Ommm.", "Shh, I'm being calm."],
    "med_end": ["So relaxed now.", "Okay, I'm back."],
    "rope": ["Jump rope time!", "One, two, three, four!", "Don't trip, don't trip."],
    "rope_end": ["Whew! Cardio.", "New record!"],
    "plane": ["Paper airplane!", "Fly, little plane!", "Watch it go!"],
    "plane_end": ["Perfect landing!", "Did you see that?", "Captain Buddy, reporting."],
    "blocks_start": ["Let's build a tower.", "Tallest tower ever. Watch."],
    "blocks_fall": ["Nooo!", "Timber!", "It was perfect..."],
    "hula": ["Hula time!", "Check out these moves."],
    "hula_end": ["Ta-da!", "Still got it."],
    "skate": ["Skateboard!", "Radical!", "Watch this trick!"],
    "skate_end": ["Stuck the landing.", "Tony who?"],
    "scratch": ["Hmm.", "Now what was I doing?"],
    "stretch": ["Big stretch.", "Ahh, that's better."],
    "tap": ["Doo doo doo.", "La la la."],
}

EX_LINES_DAD = {
    "ball_start": ["Quick game of catch."],
    "ball_end": ["Good game."],
    "ball_hey": ["Nice pass."],
    "guitar_start": ["A little music."],
    "guitar_end": ["Thank you."],
    "paint_start": ["Quick painting."],
    "paint_end": ["Not bad."],
    "plant_start": ["Watering the plant."],
    "plant_end": ["Look at that."],
    "bubbles": ["Bubbles."],
    "yoga": ["Stretch break."],
    "yoga_end": ["Much better."],
    "meditate": ["Taking a breath."],
    "med_end": ["Okay, back to it."],
    "rope": ["Quick cardio."],
    "plane": ["Paper airplane."],
    "plane_end": ["Nice landing."],
    "blocks_start": ["Let's build."],
    "blocks_fall": ["Oops."],
    "hula": ["Hula time."],
    "skate": ["Watch this."],
}

EX_MENU = (
    ("Play ball", "ball"),
    ("Play guitar", "guitar"),
    ("Paint a picture", "paint"),
    ("Water the plant", "plant"),
    ("Blow bubbles", "bubbles"),
    ("Paper airplane", "plane"),
    ("Build a tower", "blocks"),
    ("Jump rope", "rope"),
    ("Hula hoop", "hula"),
    ("Skateboard", "skate"),
    ("Yoga", "yoga"),
    ("Meditate", "meditate"),
)

AUTO_BUDDY = (("ball", 3), ("guitar", 3), ("paint", 2), ("plant", 2), ("bubbles", 3), ("plane", 3), ("blocks", 2), ("rope", 2), ("hula", 2), ("skate", 2), ("yoga", 1), ("meditate", 1))
AUTO_DAD = (("plant", 3), ("yoga", 2), ("meditate", 3), ("paint", 1), ("guitar", 1), ("blocks", 1), ("plane", 1))
FIDGETS = (("stretch", 3), ("scratch", 3), ("tap", 3))

WOOD = (186, 128, 78)
WOOD2 = (142, 94, 58)
PAPER = (250, 248, 240)
DARK = (60, 50, 46)
LEAF = (96, 170, 88)
LEAF2 = (70, 140, 70)
TERRA = (196, 104, 66)
TERRA2 = (172, 88, 56)
SOIL = (92, 64, 44)
CAN = (84, 170, 178)
CAN2 = (60, 136, 146)
GUIT = (214, 140, 70)
PETAL = (255, 128, 160)
SUN = (255, 210, 70)
MAT = (150, 110, 200)
DECK = (236, 96, 72)
GRIP = (58, 60, 72)
WHEEL = (250, 240, 210)
PAINTS = [(80, 150, 230), (255, 210, 70), (100, 190, 110), (230, 80, 70), (255, 140, 180), (60, 50, 46), (240, 140, 60), (170, 110, 210)]
BLOCKS = [(230, 80, 70), (250, 200, 60), (80, 150, 230), (100, 190, 110), (240, 140, 60), (170, 110, 210)]
NOTE_COLS = ["#e0533d", "#3d8fe0", "#38a85a", "#c94fd1", "#e09a2d"]
BUB_COLS = ["#8cc4ee", "#b49cf0", "#f0a6d0", "#8ee0c6", "#f2d38a"]

PICS = {
    "landscape": [
        (-0.17, 0.9, 0, 0.065), (-0.06, 0.91, 0, 0.065), (0.04, 0.9, 0, 0.065), (0.14, 0.86, 1, 0.055),
        (-0.15, 0.63, 2, 0.075), (0.0, 0.61, 2, 0.085), (0.15, 0.63, 2, 0.075), (-0.05, 0.7, 3, 0.03), (0.08, 0.69, 4, 0.03),
    ],
    "smiley": [
        (0.0, 0.76, 1, 0.15), (-0.05, 0.8, 5, 0.022), (0.05, 0.8, 5, 0.022),
        (-0.06, 0.715, 5, 0.016), (-0.03, 0.695, 5, 0.016), (0.0, 0.69, 5, 0.016), (0.03, 0.695, 5, 0.016), (0.06, 0.715, 5, 0.016),
    ],
}


def bind(ns):
    g = globals()
    for n in NAMES:
        if n in ns:
            g[n] = ns[n]


def heart_pic():
    pts = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((x * 0.011, 0.75 + y * 0.011, 3 if i % 2 == 0 else 4, 0.04))
    pts.append((0.0, 0.76, 3, 0.07))
    return pts


def abstract_pic():
    return [(random.uniform(-0.18, 0.18), random.uniform(0.62, 0.9), random.randrange(len(PAINTS)), random.uniform(0.03, 0.07)) for _ in range(9)]


def bar3(p0, p1, w, color, d=None):
    v = sub(p1, p0)
    ln = math.sqrt(dot(v, v)) or 1e-6
    return moved(box(0.0, -ln / 2, 0.0, w, ln / 2, d or w, color), T(*p0) * R(aim(v)))


def stripes(mesh, cols, cap=None):
    n = len(cols)

    def fn(c):
        if cap is not None and abs(c[1]) > 0.8 * cap[0]:
            return cap[1]
        a = (math.atan2(c[0], c[2]) + math.pi) / (2 * math.pi)
        return cols[int(a * n) % n]
    return tint(mesh, fn)


def plane_mesh():
    vs = [(0.0, 0.0, 0.2), (-0.15, 0.012, -0.1), (0.15, 0.012, -0.1), (0.0, -0.045, -0.09), (0.0, 0.02, -0.1)]
    fs = [(0, 1, 4), (0, 4, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2), (1, 2, 4)]
    return Mesh(vs, fs, PAPER, (0.0, 0.0, 0.0))


class Extras:
    EX_DAD = False

    def ex_init(self):
        self.ex_fx = []
        self.ex_ps = {}
        self.ex_w = {}
        self.ex_last = -9999.0
        self.ex_fid = -9999.0
        self.ex_said = {}
        self.ex_lines = []
        self.ex_hit = None
        self.ex_anchor = None
        self.ex_ring = None
        self.ex_spout = None
        self.ex_G = T(0.04, 0.24, 0.5) * R(rot_z(-0.35))
        self.look_off = (0.0, 0.0)
        self.look_tgt = (0.0, 0.0)
        self.look_next = 0.0
        M = {}
        M["ball"] = stripes(ellipsoid(0.16, 0.16, 0.16, 12, 7, PAPER), [(230, 80, 70), PAPER, (250, 200, 60), PAPER, (80, 150, 230), PAPER], (0.16, (250, 250, 250)))
        M["guitar"] = [
            (ellipsoid(0.15, 0.13, 0.05, 10, 5, GUIT, 0.0, (0.05, 0.0, 0.0)), 0),
            (ellipsoid(0.11, 0.1, 0.05, 10, 5, GUIT, 0.0, (-0.12, 0.0, 0.0)), 0),
            (ellipsoid(0.045, 0.045, 0.01, 8, 3, DARK, 0.0, (-0.04, 0.0, 0.048)), 1),
            (box(0.1, 0.0, 0.05, 0.014, 0.055, 0.008, DARK), 1),
            (box(-0.34, 0.0, 0.012, 0.16, 0.022, 0.014, WOOD2), 0),
            (box(-0.54, 0.0, 0.012, 0.045, 0.032, 0.018, DARK), 0),
        ]
        M["easel"] = [
            bar3((-0.2, 0.0, 0.1), (-0.07, 1.02, 0.02), 0.018, WOOD),
            bar3((0.2, 0.0, 0.1), (0.07, 1.02, 0.02), 0.018, WOOD),
            bar3((0.0, 0.0, -0.32), (0.0, 0.98, -0.02), 0.018, WOOD2),
            box(0.0, 0.53, 0.09, 0.28, 0.012, 0.05, WOOD2),
        ]
        M["canvas"] = box(0.0, 0.76, 0.06, 0.25, 0.21, 0.014, PAPER)
        M["frame"] = box(0.0, 0.76, 0.052, 0.27, 0.23, 0.01, WOOD)
        M["blobs"] = {}
        M["brush"] = box(0.0, 0.07, 0.0, 0.011, 0.08, 0.011, WOOD)
        M["tips"] = [ellipsoid(0.018, 0.03, 0.018, 5, 3, c, 0.0, (0.0, 0.16, 0.0)) for c in PAINTS]
        M["palette"] = [(ellipsoid(0.12, 0.014, 0.09, 10, 4, WOOD), 0)] + [
            (ellipsoid(0.024, 0.01, 0.024, 5, 3, PAINTS[i], 0.0, (0.07 * math.cos(a), 0.014, 0.05 * math.sin(a))), 1)
            for i, a in enumerate((0.3, 1.3, 2.3, 3.6, 4.7))
        ]
        M["pot"] = [(bucket(0.085, 0.12, 0.15, 10, side=(TERRA, TERRA2), top=SOIL, bot=TERRA2), 0)]
        M["stem"] = box(0.0, 0.09, 0.0, 0.012, 0.09, 0.012, LEAF2)
        M["leaves"] = [
            moved(ellipsoid(0.065, 0.018, 0.03, 6, 3, LEAF), T(0.06, 0.07, 0.0) * R(rot_z(0.35))),
            moved(ellipsoid(0.065, 0.018, 0.03, 6, 3, LEAF), T(-0.06, 0.11, 0.0) * R(rot_z(-0.35))),
        ]
        M["bud"] = ellipsoid(0.03, 0.045, 0.03, 6, 4, LEAF2)
        M["petals"] = [moved(ellipsoid(0.03, 0.05, 0.012, 6, 3, PETAL, 0.0, (0.0, 0.055, -0.004)), R(rot_z(2 * math.pi * i / 6))) for i in range(6)]
        M["center"] = ellipsoid(0.035, 0.035, 0.02, 7, 4, SUN)
        M["can"] = [
            (ellipsoid(0.1, 0.085, 0.075, 9, 5, CAN), 0),
            (ellipsoid(0.05, 0.02, 0.04, 6, 3, CAN2, 0.0, (-0.01, 0.085, 0.0)), 1),
            (bar3((0.07, 0.0, 0.0), (0.22, 0.1, 0.0), 0.016, CAN2), 0),
            (ellipsoid(0.03, 0.03, 0.03, 6, 3, CAN2, 0.0, (0.23, 0.105, 0.0)), 0),
            (bar3((-0.08, 0.07, 0.0), (0.03, 0.12, 0.0), 0.014, CAN2), 0),
        ]
        M["wand"] = bar3((0.0, 0.0, 0.0), (0.0, 0.2, 0.0), 0.01, (120, 200, 230))
        M["mat"] = box(0.0, 0.008, 0.0, 0.62, 0.008, 0.28, MAT)
        M["sheet"] = box(0.0, 0.0, 0.0, 0.1, 0.004, 0.13, PAPER)
        M["plane"] = plane_mesh()
        M["blocks"] = [box(0.0, 0.0, 0.0, 0.08, 0.08, 0.08, c) for c in BLOCKS]
        M["board"] = [
            (box(0.0, 0.07, 0.0, 0.5, 0.018, 0.13, DECK), 0),
            (box(0.0, 0.09, 0.0, 0.47, 0.004, 0.11, GRIP), 1),
            (ellipsoid(0.06, 0.018, 0.13, 8, 3, DECK, 0.0, (0.5, 0.072, 0.0)), 0),
            (ellipsoid(0.06, 0.018, 0.13, 8, 3, DECK, 0.0, (-0.5, 0.072, 0.0)), 0),
            (box(0.33, 0.045, 0.0, 0.025, 0.014, 0.1, (170, 170, 176)), 0),
            (box(-0.33, 0.045, 0.0, 0.025, 0.014, 0.1, (170, 170, 176)), 0),
        ] + [(ellipsoid(0.036, 0.036, 0.03, 6, 3, WHEEL, 0.0, (sx * 0.33, 0.034, sz * 0.1)), 0) for sx in (-1, 1) for sz in (-1, 1)]
        self.exm = M

    def ex_blob(self, ci, r):
        key = (ci, round(r, 3))
        m = self.exm["blobs"].get(key)
        if m is None:
            m = ellipsoid(r, r, 0.008, 8, 3, PAINTS[ci])
            self.exm["blobs"][key] = m
        return m

    def ex_line(self, cat):
        tab = EX_LINES_DAD if self.EX_DAD else EX_LINES
        opts = tab.get(cat)
        if not opts:
            return None
        last = self.ex_said.get(cat)
        pick = random.choice([o for o in opts if o != last] or opts)
        self.ex_said[cat] = pick
        return pick

    def ex_say(self, cat, chance=1.0, voice=True):
        if random.random() > chance:
            return
        text = self.ex_line(cat)
        if not text:
            return
        user = self.state == "play" and self.kw.get("user")
        if self.EX_DAD:
            self.say(text, voice, 2 if user else 0)
        elif user or self.may_chat():
            self.say(text, voice)

    def ex_opts(self):
        out = []
        if self.EX_DAD and getattr(self, "quiet", False):
            return out
        fid = 300.0 if self.EX_DAD else 40.0
        big = 1500.0 if self.EX_DAD else 90.0
        if self.t - self.ex_fid > fid:
            out += [("ex:" + k, w) for k, w in FIDGETS]
        if self.t - self.ex_last > big:
            out += [("ex:" + k, w) for k, w in (AUTO_DAD if self.EX_DAD else AUTO_BUDDY)]
        return out

    def ex_start(self, kind, user=True):
        self.ex_clear(False)
        if kind in ("stretch", "scratch", "tap"):
            self.ex_fid = self.t
        else:
            self.ex_last = self.t
        self.set_state("play", kind=kind, user=user)

    def on_play(self):
        self.ph_t = 0.0
        self.kw["ph"] = None
        self.yaw_t = 0.0
        getattr(self, "xo_" + self.kw["kind"])()

    def st_play(self, dt):
        self.ph_t += dt
        getattr(self, "xs_" + self.kw["kind"])(dt)

    def ex_done(self, cat=None):
        if cat:
            self.ex_say(cat)
        self.ex_clear(True)
        if self.kw.get("kind") in ("stretch", "scratch", "tap"):
            self.ex_fid = self.t
        else:
            self.ex_last = self.t
        self.set_state("idle")

    def ex_clear(self, poof=True):
        if poof:
            for name, w in self.ex_w.items():
                if isinstance(w, dict) and "x" in w:
                    self.ex_poof(w["x"], w["y"] - 0.2 * self.S, 8, 26)
                    for b in w.get("free") or []:
                        self.ex_poof(b["x"], b["y"] - 0.1 * self.S, 3, 10)
        self.ex_w = {}
        self.ex_lines = []
        self.ex_hit = None
        self.ex_ring = None
        self.ex_spout = None
        self.ex_anchor = None

    def ex_poof(self, x, y, n=8, spread=14):
        for _ in range(n):
            self.puffs.append([x + random.uniform(-spread, spread) * self.sc, y + random.uniform(-spread, spread) * 0.6 * self.sc, 0.0])

    def ex_bounds(self):
        S = self.S
        return 0.6 * S, 1.5 * S, self.W - 0.6 * S, self.H - 0.15 * S

    def ex_wx(self, px, py, h=0.0):
        return CAM * T((px - self.x) / self.S, h, (py - self.y) / (self.S * SP))

    def ex_scr(self, p):
        return self.x + p[0] * self.S, self.y - p[1] * self.S

    def ex_side(self, room=1.5):
        return 1 if self.x < self.W - room * self.S else -1

    def ex_look(self, dt):
        if self.t >= self.look_next:
            self.look_next = self.t + 0.1
            tgt = (0.0, 0.0)
            if abs((self.yaw + math.pi) % (2 * math.pi) - math.pi) < 0.7:
                try:
                    cx, cy = self.cursor()
                    S = self.S
                    tgt = (clamp((cx - self.x) / (5.0 * S), -1.0, 1.0) * 0.014, clamp((self.y - 1.1 * S - cy) / (5.0 * S), -1.0, 1.0) * 0.012)
                except Exception:
                    pass
            self.look_tgt = tgt
        k = min(1.0, dt * 8.0)
        lx, ly = self.look_off
        self.look_off = (lx + (self.look_tgt[0] - lx) * k, ly + (self.look_tgt[1] - ly) * k)

    def ex_update(self, dt):
        self.ex_look(dt)
        if self.state != "play" and (self.ex_w or self.ex_lines):
            self.ex_clear(True)
        if not self.ex_fx:
            return
        sc = self.sc
        keep = []
        for f in self.ex_fx:
            f[5] += dt
            k = f[0]
            if k == "note" or k == "heart":
                f[1] += (f[3] + math.sin(f[5] * 4 + f[7]) * 14 * sc) * dt
                f[2] += f[4] * dt
            elif k == "drop":
                f[4] += 900 * sc * dt
                f[1] += f[3] * dt
                f[2] += f[4] * dt
                if f[2] >= f[8]:
                    f[5] = f[6]
            elif k == "bub":
                f[1] += (f[3] + math.sin(f[5] * 2.2 + f[7]) * 10 * sc) * dt
                f[2] += f[4] * dt
                f[3] *= math.exp(-0.8 * dt)
                if f[5] >= f[6]:
                    keep.append(["pop", f[1], f[2], 0.0, 0.0, 0.0, 0.25, 0.0, f[8]])
            elif k in ("q", "spark"):
                f[2] += f[4] * dt
            if f[5] < f[6]:
                keep.append(f)
        self.ex_fx = keep[-160:]

    def ex_add(self, kind, x, y, vx=0.0, vy=0.0, life=1.5, a=None, b=None):
        self.ex_fx.append([kind, x, y, vx, vy, 0.0, life, random.uniform(0, 6.3) if a is None else a, b])

    def ex_pose(self, side, br):
        o = {}
        fn = getattr(self, "xp_" + self.kw.get("kind", ""), None)
        if fn:
            fn(o, side, br)
        self.ex_ps = o
        return o

    def ex_aims(self, frame):
        o = self.ex_ps
        aims = list(o.get("aims") or [None, None])
        for i in range(2):
            if callable(aims[i]):
                aims[i] = aims[i](frame)
        return aims, o.get("fk", 1.0)

    def ex_units(self, U, frame, arm_xf):
        self.ex_hit = None
        self.ex_lines = []
        if self.state != "play":
            return
        fn = getattr(self, "xu_" + self.kw.get("kind", ""), None)
        if fn:
            fn(U, frame, arm_xf)

    def ex_hand(self, arm_xf, i, d=0.36):
        return arm_xf[i]((0.0, -d, 0.0))

    def ex_click(self, x, y):
        h = self.ex_hit
        if not h or self.state != "play":
            return False
        kind, hx, hy, r = h
        if math.hypot(x - hx, y - hy) > r:
            return False
        if kind == "ball":
            b = self.ex_w.get("ball")
            if not b:
                return False
            dx, dy = b["x"] - x, (b["y"] - y) / SP
            d = math.hypot(dx, dy) or 1.0
            v = random.uniform(1.8, 2.6) * self.S
            b["vx"] = dx / d * v
            b["vy"] = dy / d * v * SP
            b["vh"] = random.uniform(2.5, 4.0)
            self.ex_say("ball_hey", 0.6, False)
            k = self.kw
            k["n"] = max(k.get("n", 4), k.get("kicks", 0) + 2)
            k["dir"] = self.ex_ball_dir(b)
            self.go_phase("chase")
            return True
        return False

    def ex_under(self):
        if self.state != "play" and not self.ex_fx:
            return
        S = self.S
        sc = self.sc
        for f in self.ex_fx:
            if f[0] == "ring":
                u = f[5] / f[6]
                r = (0.35 + 0.9 * u) * S
                w = max(1, int((3.0 - 2.4 * u) * sc))
                self.boval(f[1] - r, f[2] - r * 0.36, f[1] + r, f[2] + r * 0.36, "", f[8], "fx", "-width %d" % w)
        if self.state != "play":
            return
        mat = self.ex_w.get("mat")
        if mat:
            xf = self.ex_wx(mat["x"], mat["y"])
            self.draw_units([([(self.exm["mat"], xf, 0)], 0.0, False)], self.x, self.y, "fx")
        for name in ("ball", "plane", "board"):
            w = self.ex_w.get(name)
            if w and "h" in w:
                r = (0.17 if name == "ball" else 0.2 if name == "plane" else 0.38) * S / (1 + 0.6 * w["h"])
                self.boval(w["x"] - r, w["y"] - r * 0.33, w["x"] + r, w["y"] + r * 0.33, "#262626", "", "fx", "-stipple gray50")
        tw = self.ex_w.get("tower")
        if tw:
            for b in tw.get("free") or []:
                r = 0.12 * S
                self.boval(b["x"] - r, b["y"] - r * 0.33, b["x"] + r, b["y"] + r * 0.33, "#262626", "", "fx", "-stipple gray50")
        for pts, front, col, w in self.ex_lines:
            if not front:
                self.ex_poly(pts, col, w)

    def ex_poly(self, pts, col, w):
        if len(pts) < 2:
            return
        coords = " ".join("%.1f %.1f" % p for p in pts)
        cv = self.cvw
        self.batch.append("%s create line %s -fill %s -width %d -capstyle round -joinstyle round -tags fx" % (cv, coords, OUT, w + max(2, int(2 * self.sc))))
        self.batch.append("%s create line %s -fill %s -width %d -capstyle round -joinstyle round -tags fx" % (cv, coords, col, w))

    def ex_over(self):
        if self.state == "play":
            for pts, front, col, w in self.ex_lines:
                if front:
                    self.ex_poly(pts, col, w)
            if self.ex_ring:
                x, y, r = self.ex_ring
                self.boval(x - r, y - r, x + r, y + r, "#e8f6ff", "", "fx", "-stipple gray25")
                self.boval(x - r, y - r, x + r, y + r, "", "#3aa0d8", "fx", "-width %d" % max(2, int(2 * self.sc)))
        if not self.ex_fx:
            return
        sc = self.sc
        cv = self.cvw
        for f in self.ex_fx:
            k = f[0]
            x, y = f[1], f[2]
            fade = 1.0 - max(0.0, (f[5] - f[6] + 0.4) / 0.4)
            if k == "note":
                s = 7 * sc * (0.6 + 0.4 * fade)
                col = f[8]
                w = max(1, int(2 * sc))
                self.boval(x - s * 0.6, y - s * 0.42, x + s * 0.6, y + s * 0.42, col, OUT, "fx", "-width 1")
                self.batch.append("%s create line %.1f %.1f %.1f %.1f %.1f %.1f -fill %s -width %d -tags fx" % (cv, x + s * 0.5, y, x + s * 0.5, y - s * 2.2, x + s * 1.3, y - s * 1.5, OUT, w))
            elif k == "drop":
                r = 2.6 * sc
                self.bpoly([x, y - 2.2 * r, x + r, y - 0.2 * r, x, y + r, x - r, y - 0.2 * r], "#8fd3ff", OUT, "fx", 1, "-smooth 1")
            elif k == "bub":
                r = f[8] * (0.4 + 0.6 * min(1.0, f[5] / 0.3))
                col = BUB_COLS[int(f[7] * 10) % len(BUB_COLS)]
                self.boval(x - r, y - r, x + r, y + r, "", col, "fx", "-width %d" % max(1, int(1.6 * sc)))
                q = r * 0.32
                self.boval(x - r * 0.55 - q, y - r * 0.55 - q, x - r * 0.55 + q, y - r * 0.55 + q, "white", "", "fx")
            elif k == "pop":
                r = f[8] * (0.8 + 1.2 * f[5] / f[6])
                for i in range(6):
                    a = i * math.pi / 3
                    self.batch.append("%s create line %.1f %.1f %.1f %.1f -fill #8cc4ee -width %d -tags fx" % (cv, x + r * 0.6 * math.cos(a), y + r * 0.6 * math.sin(a), x + r * math.cos(a), y + r * math.sin(a), max(1, int(1.5 * sc))))
            elif k == "heart":
                s = 7 * sc * (0.5 + 0.5 * fade)
                self.bpoly([x, y + s, x - s * 1.1, y - s * 0.1, x - s * 0.6, y - s * 0.9, x, y - s * 0.35, x + s * 0.6, y - s * 0.9, x + s * 1.1, y - s * 0.1], "#ff6b8a", OUT, "fx", 1, "-smooth 1")
            elif k == "q":
                self.batch.append("%s create text %.1f %.1f -text ? -fill %s -font {{Segoe UI} %d bold} -tags fx" % (cv, x, y, OUT, max(8, int(16 * sc))))
            elif k == "spark":
                self.draw_star(x, y)

    def xo_ball(self):
        S = self.S
        sd = self.ex_side()
        x0, y0, x1, y1 = self.ex_bounds()
        b = {"x": clamp(self.x + sd * 0.8 * S, x0, x1), "y": clamp(self.y + 0.1 * S, y0, y1), "h": 0.9, "vx": 0.0, "vy": 0.0, "vh": 0.0, "rx": 0.0, "hd": 0.0}
        self.ex_w["ball"] = b
        self.ex_poof(b["x"], b["y"] - 1.0 * S * CP, 8, 18)
        k = self.kw
        k["n"] = random.randint(2, 3) if self.EX_DAD else random.randint(4, 7)
        k["kicks"] = 0
        k["dir"] = self.ex_ball_dir(b)
        self.ex_say("ball_start")
        self.go_phase("chase")

    def ex_ball_dir(self, b):
        x0, y0, x1, y1 = self.ex_bounds()
        for _ in range(8):
            tx, ty = random.uniform(x0, x1), random.uniform(y0, y1)
            if math.hypot(tx - b["x"], ty - b["y"]) > 0.25 * self.W:
                break
        dx, dz = tx - b["x"], (ty - b["y"]) / SP
        d = math.hypot(dx, dz) or 1.0
        return dx / d, dz / d

    def ex_ball_phys(self, b, dt):
        S = self.S
        b["vh"] -= G * dt
        b["h"] += b["vh"] * dt
        if b["h"] <= 0.0:
            b["h"] = 0.0
            b["vh"] = -b["vh"] * 0.55 if b["vh"] < -1.2 else 0.0
            f = math.exp(-1.3 * dt)
            b["vx"] *= f
            b["vy"] *= f
        b["x"] += b["vx"] * dt
        b["y"] += b["vy"] * dt
        x0, y0, x1, y1 = self.ex_bounds()
        if b["x"] < x0:
            b["x"], b["vx"] = x0, abs(b["vx"]) * 0.7
        elif b["x"] > x1:
            b["x"], b["vx"] = x1, -abs(b["vx"]) * 0.7
        if b["y"] < y0:
            b["y"], b["vy"] = y0, abs(b["vy"]) * 0.7
        elif b["y"] > y1:
            b["y"], b["vy"] = y1, -abs(b["vy"]) * 0.7
        sp = math.hypot(b["vx"], b["vy"] / SP) / S
        if sp > 0.05:
            b["hd"] = math.atan2(b["vx"], b["vy"] / SP)
        b["rx"] += sp * dt / 0.16

    def xs_ball(self, dt):
        k = self.kw
        b = self.ex_w.get("ball")
        if not b:
            self.ex_done()
            return
        S = self.S
        self.ex_ball_phys(b, dt)
        ph = k["ph"]
        if ph == "chase":
            dx, dz = k["dir"]
            x0, y0, x1, y1 = self.ex_bounds()
            ax = clamp(b["x"] - dx * 0.45 * S, x0, x1)
            ay = clamp(b["y"] - dz * 0.45 * S * SP, y0, y1)
            sp = math.hypot(b["vx"], b["vy"]) / S
            if self.walk_to(ax, ay, 2.1 if sp < 0.6 else 2.5, dt, look=(b["x"], b["y"])):
                self.face(b["x"] - self.x, b["y"] - self.y)
                if b["h"] < 0.25 and sp < 0.9:
                    self.go_phase("kick")
            if self.ph_t > 9:
                self.go_phase("cheer")
        elif ph == "kick":
            self.face(b["x"] - self.x, b["y"] - self.y)
            if self.ph_t >= 0.22 and not k.get("hit"):
                k["hit"] = True
                if math.hypot(b["x"] - self.x, (b["y"] - self.y) / SP) < 0.95 * S:
                    dx, dz = k["dir"]
                    v = random.uniform(1.6, 2.6) * S * (0.7 if self.EX_DAD else 1.0)
                    b["vx"] = dx * v
                    b["vy"] = dz * v * SP
                    b["vh"] = random.uniform(1.2, 3.6)
                    k["kicks"] += 1
                    self.squash = max(self.squash, 0.25)
                    self.ex_poof(b["x"], b["y"], 3, 8)
                    if not self.EX_DAD:
                        self.ex_say("ball_kick", 0.35, False)
            if self.ph_t >= 0.5:
                k["hit"] = False
                if k["kicks"] >= k["n"]:
                    self.go_phase("cheer")
                else:
                    k["dir"] = self.ex_ball_dir(b)
                    self.go_phase("chase")
        elif ph == "cheer":
            self.yaw_t = 0.0
            if self.ph_t > 1.6:
                self.ex_done("ball_end")

    def xp_ball(self, o, side, br):
        ph = self.kw.get("ph")
        q = self.ph_t
        t = self.t
        if ph == "kick":
            s = math.sin(math.pi * clamp(q / 0.5, 0.0, 1.0))
            o["feet"] = [[0.0, -0.04 * s], [0.12 * s, 0.34 * s - 0.04]]
            o["lean"] = -0.14 * s
            o["arms"] = [[0.2 + 1.0 * s, 0.3 * s], [0.2 + 1.0 * s, -0.3 * s]]
            o["mouth"] = ("open", 0.4 * s)
        elif ph == "cheer":
            j = 0.06 * abs(math.sin(t * 8))
            o["bob"] = j
            o["feet"] = [[j, 0.0], [j, 0.0]]
            o["arms"] = [[2.6 + 0.3 * math.sin(t * 12), 0.0], [2.6 + 0.3 * math.sin(t * 12 + 2), 0.0]]
            o["eyes"] = "happy"
            o["mouth"] = ("open", 0.5)

    def xu_ball(self, U, frame, arm_xf):
        b = self.ex_w.get("ball")
        if not b:
            return
        xf = self.ex_wx(b["x"], b["y"], b["h"] + 0.16) * R(rot_y(b["hd"])) * R(rot_x(b["rx"]))
        U.append(([(self.exm["ball"], xf, 0)], xf((0.0, 0.0, 0.0))[2], False))
        sx, sy = self.ex_scr(xf((0.0, 0.0, 0.0)))
        self.ex_hit = ("ball", sx, sy, 0.3 * self.S)

    def xo_guitar(self):
        self.kw["len"] = random.uniform(10, 15)
        self.kw["nt"] = 0.0
        self.ex_poof(self.x, self.y - 0.3 * self.S, 6, 16)
        self.ex_say("guitar_start")

    def xs_guitar(self, dt):
        k = self.kw
        self.yaw_t = 0.0
        if 0.8 < self.st < k["len"] - 1.0 and self.ex_anchor:
            k["nt"] -= dt
            if k["nt"] <= 0:
                k["nt"] = random.uniform(0.35, 0.6)
                x, y = self.ex_anchor
                self.ex_add("note", x, y, random.uniform(-25, 25) * self.sc, -random.uniform(45, 70) * self.sc, random.uniform(1.4, 2.0), b=random.choice(NOTE_COLS))
        if self.st > k["len"]:
            self.ex_done("guitar_end")

    def xp_guitar(self, o, side, br):
        t = self.t
        st = self.st
        sit = smooth(st * 2.0)
        o["bob"] = -0.08 * sit + 0.015 * abs(math.sin(t * 2 * math.pi))
        o["feet"] = [[0.0, 0.18 * sit], [0.0, 0.18 * sit]]
        o["lean"] = -0.06 * sit
        o["roll"] = 0.06 * math.sin(t * math.pi)
        end = st > self.kw.get("len", 99) - 1.0
        if end or math.sin(t * 1.3) > 0.5:
            o["eyes"] = "happy"
        if not self.EX_DAD:
            o["mouth"] = ("open", 0.15 + 0.15 * abs(math.sin(t * 6)))
        G_ = self.ex_G
        fret = -0.3 - 0.08 * (int(t / 0.9) % 3)
        strum = math.sin(t * 2 * math.pi * 2) if not end else 0.0
        o["aims"] = [G_((fret, 0.0, 0.05)), G_((0.03, 0.03 + 0.06 * strum, 0.09))]
        o["fk"] = smooth(st / 0.5)

    def xu_guitar(self, U, frame, arm_xf):
        gx = frame * self.ex_G
        U.append(([(m, gx, L) for m, L in self.exm["guitar"]], gx((0.0, 0.0, 0.0))[2], False))
        self.ex_anchor = self.ex_scr(gx((-0.04, 0.12, 0.05)))

    def xo_paint(self):
        S = self.S
        sd = self.ex_side(1.6)
        e = {"x": self.x + sd * 0.58 * S, "y": self.y - 0.12 * S, "yaw": -sd * 0.7, "blobs": []}
        self.ex_w["easel"] = e
        self.ex_poof(e["x"], e["y"] - 0.6 * S, 10, 22)
        k = self.kw
        k["sd"] = sd
        pick = random.choice(("landscape", "smiley", "heart", "abstract"))
        k["plan"] = heart_pic() if pick == "heart" else abstract_pic() if pick == "abstract" else list(PICS[pick])
        k["i"] = 0
        self.ex_say("paint_start")
        self.go_phase("look")

    def xs_paint(self, dt):
        k = self.kw
        e = self.ex_w.get("easel")
        if not e:
            self.ex_done()
            return
        ph = k["ph"]
        if ph in ("look", "dab"):
            self.face(e["x"] - self.x, e["y"] - self.y)
        if ph == "look" and self.ph_t > 0.9:
            self.go_phase("dab")
        elif ph == "dab":
            if self.ph_t >= 0.4 and not k.get("put"):
                k["put"] = True
                u, v, ci, r = k["plan"][k["i"]]
                e["blobs"].append((u, v, ci, r, self.t))
            if self.ph_t >= 0.75:
                k["put"] = False
                k["i"] += 1
                if k["i"] >= len(k["plan"]):
                    k["bx"] = self.x - k["sd"] * 0.3 * self.S
                    k["by"] = self.y + 0.12 * self.S
                    self.go_phase("back")
                else:
                    self.go_phase("dab")
        elif ph == "back":
            if self.walk_to(k["bx"], k["by"], 0.7, dt, back=True) or self.ph_t > 2.0:
                self.face(e["x"] - self.x, e["y"] - self.y)
                self.ex_say("paint_end")
                self.go_phase("admire")
        elif ph == "admire":
            self.face(e["x"] - self.x, (e["y"] - self.y) + 0.5 * self.S)
            if self.ph_t > 2.4:
                self.ex_done()

    def ex_easel_xf(self, e):
        return self.ex_wx(e["x"], e["y"]) * R(rot_y(e["yaw"]))

    def xp_paint(self, o, side, br):
        k = self.kw
        ph = k.get("ph")
        q = self.ph_t
        e = self.ex_w.get("easel")
        hi = 1 if k.get("sd", 1) > 0 else 0
        sg = 1 if hi == 0 else -1
        aims = [None, None]
        if ph == "look":
            aims[hi] = (-sg * 0.1, 0.42, 0.46)
            o["roll"] = 0.06
            aims[1 - hi] = (sg * 0.34, 0.2, 0.3)
        elif ph == "dab" and e:
            u, v, ci, r = k["plan"][min(k["i"], len(k["plan"]) - 1)]
            dab = math.sin(math.pi * clamp((q - 0.2) / 0.45, 0.0, 1.0))
            wob = 0.015 * math.sin(self.t * 20) * dab
            ex = self.ex_easel_xf(e)
            p = ex((u + wob, v + wob, 0.1 + 0.16 * (1 - dab)))
            aims[hi] = lambda fr, p=p: inv_pt(fr, p)
            aims[1 - hi] = (sg * 0.34, 0.2, 0.3)
            o["lean"] = 0.08 * dab
        elif ph == "admire":
            aims = [(-0.05, 0.3, 0.46), (0.05, 0.3, 0.46)]
            o["eyes"] = "happy"
            o["bob"] = 0.02 * abs(math.sin(self.t * 6))
        elif ph == "back":
            aims[1 - hi] = (sg * 0.34, 0.2, 0.3)
        o["aims"] = aims
        o["fk"] = smooth(q / 0.3) if ph == "look" else 1.0

    def xu_paint(self, U, frame, arm_xf):
        k = self.kw
        e = self.ex_w.get("easel")
        if not e:
            return
        M = self.exm
        ex = self.ex_easel_xf(e)
        mem = [(m, ex, 0) for m in M["easel"]] + [(M["frame"], ex, 0), (M["canvas"], ex, 1)]
        for u, v, ci, r, born in e["blobs"]:
            g = smooth((self.t - born) / 0.3)
            if g > 0.05:
                mem.append((self.ex_blob(ci, r), ex * T(u, v, 0.078) * R(scl(g, g, 1.0)), 2))
        U.append((mem, ex((0.0, 0.5, 0.0))[2], False))
        ph = k.get("ph")
        hi = 1 if k.get("sd", 1) > 0 else 0
        if ph in ("look", "dab", "back"):
            hp = self.ex_hand(arm_xf, hi)
            bx = Xf(m_mul(frame.m, rot_x(0.9)), hp)
            i = k["plan"][min(k["i"], len(k["plan"]) - 1)][2]
            U.append(([(M["brush"], bx, 0), (M["tips"][i], bx, 1)], hp[2] + 0.3, False))
            pp = self.ex_hand(arm_xf, 1 - hi)
            px = Xf(m_mul(frame.m, rot_x(-0.5)), pp)
            U.append(([(m, px, L) for m, L in M["palette"]], pp[2] + 0.3, False))

    def xo_plant(self):
        S = self.S
        sd = self.ex_side(1.4)
        x0, y0, x1, y1 = self.ex_bounds()
        pot = {"x": self.x + sd * 0.55 * S, "y": clamp(self.y + 0.06 * S, y0, y1), "g": 0.15, "bloom": 0.0}
        self.ex_w["pot"] = pot
        self.ex_poof(pot["x"], pot["y"] - 0.1 * S, 8, 16)
        self.kw["dt"] = 0.0
        self.ex_say("plant_start")
        self.go_phase("can")

    def xs_plant(self, dt):
        k = self.kw
        pot = self.ex_w.get("pot")
        if not pot:
            self.ex_done()
            return
        ph = k["ph"]
        q = self.ph_t
        S = self.S
        if ph != "happy":
            self.face(pot["x"] - self.x, pot["y"] - self.y)
        if ph == "can":
            if not k.get("can"):
                k["can"] = True
                self.ex_poof(self.x, self.y - 0.6 * S, 4, 10)
            if q > 0.7:
                self.go_phase("water")
        elif ph == "water":
            if q > 0.6 and self.ex_spout:
                pot["g"] = min(1.0, pot["g"] + dt * 0.3)
                k["dt"] -= dt
                if k["dt"] <= 0:
                    k["dt"] = 0.05
                    x, y = self.ex_spout
                    self.ex_add("drop", x + random.uniform(-3, 3) * self.sc, y, random.uniform(-15, 15) * self.sc, 20 * self.sc, 2.0, b=pot["y"] - 0.13 * S * CP)
            if q > 3.6:
                k["can"] = False
                self.ex_poof(self.x, self.y - 0.6 * S, 4, 10)
                self.go_phase("bloom")
        elif ph == "bloom":
            pot["g"] = 1.0
            pot["bloom"] = smooth(q / 0.9)
            if q < 0.9 and random.random() < dt * 6:
                fx, fy = self.ex_scr(self.ex_wx(pot["x"], pot["y"], 0.32)((0.0, 0.0, 0.0)))
                self.ex_add("spark", fx + random.uniform(-20, 20) * self.sc, fy + random.uniform(-14, 10) * self.sc, 0.0, -20 * self.sc, 0.6)
            if q > 1.3:
                self.ex_say("plant_end")
                self.go_phase("sniff")
        elif ph == "sniff":
            if random.random() < dt * 3:
                self.ex_add("heart", self.top[0] + random.uniform(-10, 10) * self.sc, self.top[1] + 0.2 * S, random.uniform(-10, 10) * self.sc, -40 * self.sc, 1.4)
            if q > 2.0:
                self.go_phase("happy")
        elif ph == "happy":
            self.yaw_t = 0.0
            if q > 1.3:
                self.ex_done()

    def xp_plant(self, o, side, br):
        k = self.kw
        ph = k.get("ph")
        q = self.ph_t
        pot = self.ex_w.get("pot")
        t = self.t
        if ph in ("can", "water") and pot:
            top = self.ex_wx(pot["x"], pot["y"], 0.62)((0.0, 0.0, 0.0))
            tilt = 0.9 * smooth((q - 0.1) / 0.5) if ph == "water" else 0.0
            k["tilt"] = tilt

            def hand(fr, p=top, ph=ph, q=q):
                a = inv_pt(fr, p)
                a = (a[0], a[1], a[2] - 0.24)
                if ph == "can":
                    return lerp3((0.36, 0.1, 0.2), a, smooth(q / 0.6))
                return a
            o["aims"] = [(-0.38, 0.1, 0.18), hand]
            if ph == "water" and q > 0.6:
                o["eyes"] = "happy"
        elif ph == "bloom":
            o["aims"] = [(-0.06, 0.32, 0.45), (0.06, 0.32, 0.45)]
            o["eyes"] = "happy"
            o["mouth"] = ("o", 0.0)
        elif ph == "sniff":
            e = smooth(q / 0.5) * (1 - smooth((q - 1.6) / 0.4))
            o["lean"] = 0.28 * e
            o["bob"] = -0.05 * e
            o["eyes"] = "closed"
            o["aims"] = [(-0.06, 0.3, 0.44), (0.06, 0.3, 0.44)]
        elif ph == "happy":
            o["arms"] = [[2.5 + 0.25 * math.sin(t * 11), 0.0], [2.5 + 0.25 * math.sin(t * 11 + 2), 0.0]]
            o["eyes"] = "happy"
            o["bob"] = 0.04 * abs(math.sin(t * 8))

    def xu_plant(self, U, frame, arm_xf):
        k = self.kw
        pot = self.ex_w.get("pot")
        if not pot:
            return
        M = self.exm
        px = self.ex_wx(pot["x"], pot["y"])
        g = pot["g"]
        sx = px * T(0.0, 0.14, 0.0) * R(scl(1.0, g, 1.0))
        mem = [(m, px, L) for m, L in M["pot"]] + [(M["stem"], sx, 1)]
        lx = px * T(0.0, 0.14, 0.0) * R(scl(g, g, g))
        mem += [(m, lx, 1) for m in M["leaves"]]
        b = pot["bloom"]
        hx = px * T(0.0, 0.14 + 0.18 * g, 0.0) * R(rot_x(-PITCH - 0.15))
        if b < 0.98:
            s = max(0.3, g) * (1.0 - b)
            mem.append((M["bud"], hx * R(scl(s, s, s)), 2))
        if b > 0.02:
            fx = hx * R(rot_z(0.4 * math.sin(self.t * 1.5))) * R(scl(b, b, b))
            mem += [(m, fx, 2) for m in M["petals"]] + [(M["center"], fx, 3)]
        U.append((mem, px((0.0, 0.1, 0.0))[2], False))
        if k.get("can"):
            hp = self.ex_hand(arm_xf, 1, 0.33)
            cm = m_mul(frame.m, m_mul(rot_x(k.get("tilt", 0.0)), rot_y(-math.pi / 2)))
            cx = Xf(cm, hp) * T(0.0, -0.1, 0.0)
            U.append(([(m, cx, L) for m, L in M["can"]], hp[2] + 0.3, False))
            self.ex_spout = self.ex_scr(cx((0.25, 0.1, 0.0)))
        else:
            self.ex_spout = None

    def xo_bubbles(self):
        self.kw["n"] = 0
        self.kw["bt"] = 0.0
        self.ex_say("bubbles")
        self.go_phase("dip")

    def xs_bubbles(self, dt):
        k = self.kw
        ph = k["ph"]
        q = self.ph_t
        self.yaw_t = 0.25 * math.sin(self.t * 0.8)
        if ph == "dip" and q > 0.7:
            self.go_phase("up")
        elif ph == "up" and q > 0.45:
            self.go_phase("blow")
        elif ph == "blow":
            k["bt"] -= dt
            if k["bt"] <= 0 and self.ex_ring:
                k["bt"] = 0.08
                x, y, r = self.ex_ring
                sc = self.sc
                self.ex_add("bub", x, y, random.uniform(-90, 90) * sc, -random.uniform(25, 70) * sc, random.uniform(2.2, 4.5), b=random.uniform(4, 11) * sc)
            if q > 1.5:
                k["n"] += 1
                self.go_phase("dip" if k["n"] < 3 else "watch")
        elif ph == "watch" and q > 2.6:
            self.ex_done()

    def xp_bubbles(self, o, side, br):
        ph = self.kw.get("ph")
        q = self.ph_t
        if ph == "dip":
            o["aims"] = [None, lerp3((0.14, 0.5, 0.5), (0.3, 0.02, 0.36), smooth(q / 0.4))]
        elif ph == "up":
            o["aims"] = [None, lerp3((0.3, 0.02, 0.36), (0.14, 0.5, 0.5), smooth(q / 0.4))]
        elif ph == "blow":
            o["aims"] = [None, (0.14, 0.5, 0.5)]
            o["mouth"] = ("o", 0.0)
            o["sy"] = 1.0 + 0.03 * math.sin(self.t * 12)
        elif ph == "watch":
            o["eyes"] = "happy"
            o["lean"] = -0.12
            c = clamp((q - 0.8) / 1.2, 0.0, 1.0)
            if 0.0 < c < 1.0:
                g = 0.035 + 0.15 * abs(math.cos(c * 4 * math.pi))
                o["aims"] = [(-g, 0.4, 0.44), (g, 0.4, 0.44)]

    def xu_bubbles(self, U, frame, arm_xf):
        if self.kw.get("ph") == "watch":
            self.ex_ring = None
            return
        hp = self.ex_hand(arm_xf, 1, 0.33)
        wx = Xf(m_mul(frame.m, rot_x(0.5)), hp)
        U.append(([(self.exm["wand"], wx, 0)], hp[2] + 0.3, False))
        rx, ry = self.ex_scr(wx((0.0, 0.26, 0.0)))
        self.ex_ring = (rx, ry, 0.07 * self.S)

    def ex_mat_on(self):
        self.ex_w["mat"] = {"x": self.x, "y": self.y + 0.02 * self.S}
        self.ex_poof(self.x, self.y, 8, 26)

    def xo_yoga(self):
        self.ex_mat_on()
        rest = ["bendL", "bendR", "tree", "fold", "warrior"]
        random.shuffle(rest)
        self.kw["seq"] = ["reach"] + rest[:3] + ["namaste"]
        self.ex_say("yoga")

    def xs_yoga(self, dt):
        self.yaw_t = 0.0
        if self.st > 2.6 * len(self.kw["seq"]):
            self.ex_done("yoga_end")

    def ex_yoga_pose(self, name, side):
        p = {"arms": [[side, 0.0], [side, 0.0]], "roll": 0.0, "lean": 0.0, "feet": [[0.0, 0.0], [0.0, 0.0]], "bob": 0.0, "sy": 1.0}
        if name == "reach":
            p["arms"] = [[2.9, 0.0], [2.9, 0.0]]
            p["sy"] = 1.06
        elif name == "bendL":
            p["arms"] = [[2.9, 0.0], [2.9, 0.0]]
            p["roll"] = 0.3
        elif name == "bendR":
            p["arms"] = [[2.9, 0.0], [2.9, 0.0]]
            p["roll"] = -0.3
        elif name == "tree":
            p["arms"] = [[2.95, 0.0], [2.95, 0.0]]
            p["feet"] = [[0.0, 0.0], [0.24, -0.02]]
            p["roll"] = 0.04
        elif name == "fold":
            p["arms"] = [[0.3, -0.9], [0.3, -0.9]]
            p["lean"] = 0.45
            p["bob"] = -0.05
        elif name == "warrior":
            p["arms"] = [[1.57, 0.0], [1.57, 0.0]]
            p["feet"] = [[0.0, -0.2], [0.0, 0.2]]
            p["bob"] = -0.07
        return p

    def xp_yoga(self, o, side, br):
        seq = self.kw.get("seq", ["reach"])
        i = min(int(self.st / 2.6), len(seq) - 1)
        q = self.st - i * 2.6
        a = self.ex_yoga_pose(seq[i - 1] if i > 0 else "none", side)
        b = self.ex_yoga_pose(seq[i], side)
        w = smooth(q / 0.7)
        for key in ("roll", "lean", "bob", "sy"):
            o[key] = a[key] + (b[key] - a[key]) * w
        o["arms"] = [[a["arms"][j][n] + (b["arms"][j][n] - a["arms"][j][n]) * w for n in range(2)] for j in range(2)]
        o["feet"] = [[a["feet"][j][n] + (b["feet"][j][n] - a["feet"][j][n]) * w for n in range(2)] for j in range(2)]
        o["sy"] *= 1.0 + 0.025 * math.sin(self.t * 1.6)
        if seq[i] == "tree":
            o["roll"] += 0.03 * math.sin(self.t * 2.3)
        o["eyes"] = "closed"
        if seq[i] == "namaste":
            o["aims"] = [(-0.025, 0.36, 0.42), (0.025, 0.36, 0.42)]
            o["fk"] = w
            o["eyes"] = "happy" if q > 1.2 else "closed"

    def xo_meditate(self):
        self.ex_mat_on()
        self.kw["len"] = random.uniform(10, 14)
        self.kw["rt"] = 0.6
        self.ex_say("meditate")

    def xs_meditate(self, dt):
        k = self.kw
        self.yaw_t = 0.0
        k["rt"] -= dt
        if k["rt"] <= 0 and self.st < k["len"] - 1.5:
            k["rt"] = 1.4
            self.ex_add("ring", self.x, self.y, 0.0, 0.0, 2.4, b=random.choice(("#c9a8ff", "#ffd27a", "#9fd8ff")))
        if random.random() < dt * 1.2 and self.st < k["len"] - 1.5:
            self.ex_add("spark", self.x + random.uniform(-0.7, 0.7) * self.S, self.y - random.uniform(0.6, 1.4) * self.S, 0.0, -18 * self.sc, 0.8)
        if self.st > k["len"]:
            self.ex_done("med_end")

    def xp_meditate(self, o, side, br):
        st = self.st
        ln = self.kw.get("len", 12)
        sit = smooth(st * 1.5)
        up = smooth((st - 0.8) / 1.5) * (1 - smooth((st - ln + 1.5) / 1.2))
        fl = up * (0.14 + 0.03 * math.sin(self.t * 1.7))
        o["bob"] = -0.08 * sit + fl
        o["feet"] = [[fl, 0.15 * sit], [fl, 0.15 * sit]]
        o["lean"] = -0.04 * sit
        o["sy"] = 1.0 + 0.03 * math.sin(self.t * 1.2)
        o["aims"] = [(-0.33, 0.0, 0.3), (0.33, 0.0, 0.3)]
        o["fk"] = sit
        o["eyes"] = "closed" if st < ln - 0.8 else "happy"

    def xo_rope(self):
        self.kw["len"] = random.uniform(7, 10)
        self.kw["P"] = 0.62
        self.kw["hops"] = 0
        self.ex_poof(self.x, self.y - 0.5 * self.S, 5, 20)
        self.ex_say("rope")

    def ex_rope_th(self):
        return 2 * math.pi * self.st / self.kw.get("P", 0.62)

    def xs_rope(self, dt):
        k = self.kw
        self.yaw_t = 0.0
        n = int(self.st / k["P"] + 0.5)
        if n != k["hops"]:
            k["hops"] = n
            if n > 0:
                self.ex_poof(self.x, self.y, 2, 14)
        if self.st > k["len"] and (self.st / k["P"]) % 1.0 < 0.08:
            self.ex_done("rope_end")

    def xp_rope(self, o, side, br):
        th = self.ex_rope_th()
        j = 0.15 * max(0.0, -math.cos(th)) ** 1.3
        o["bob"] = j
        o["feet"] = [[j, 0.0], [j, 0.0]]
        o["sy"] = 1.0 + 0.05 * j / 0.15 - 0.04 * max(0.0, math.cos(th)) ** 6
        o["aims"] = [(-0.44, 0.16 + 0.05 * math.cos(th), 0.14 + 0.05 * math.sin(th)), (0.44, 0.16 + 0.05 * math.cos(th), 0.14 + 0.05 * math.sin(th))]
        o["eyes"] = "happy" if math.sin(self.t * 0.9) > 0.3 else None
        o["mouth"] = ("open", 0.3)
        if o["eyes"] is None:
            del o["eyes"]

    def xu_rope(self, U, frame, arm_xf):
        th = self.ex_rope_th()
        a = self.ex_hand(arm_xf, 0, 0.33)
        b = self.ex_hand(arm_xf, 1, 0.33)
        fa = inv_pt(frame, a)
        fb = inv_pt(frame, b)
        r = 0.8
        yc = 0.5
        pts = []
        for i in range(17):
            s = i / 16.0
            bl = math.sin(math.pi * s) ** 0.6
            base = lerp3(fa, fb, s)
            p = (base[0], base[1] * (1 - bl) + (yc + r * math.cos(th)) * bl, base[2] * (1 - bl) + r * math.sin(th) * bl)
            pts.append(self.ex_scr(frame(p)))
        self.ex_lines.append((pts, math.sin(th) > 0, "#e0533d", max(2, int(2.5 * self.sc))))
        for p in (a, b):
            hx = Xf(frame.m, p)
            U.append(([(self.exm["brush"], hx * T(0.0, -0.07, 0.0), 0)], p[2] + 0.3, False))

    def xo_plane(self):
        self.kw["dir"] = 1 if self.x < self.W / 2 else -1
        self.ex_say("plane")
        self.go_phase("fold")

    def xs_plane(self, dt):
        k = self.kw
        ph = k["ph"]
        q = self.ph_t
        S = self.S
        if ph in ("fold", "aim", "throw"):
            self.face(k["dir"] * 0.4, 1.0)
        if ph == "fold" and q > 2.0:
            self.go_phase("aim")
        elif ph == "aim" and q > 0.6:
            self.go_phase("throw")
        elif ph == "throw" and q > 0.25:
            hx, hy = self.hand
            p = {"x": hx, "y": self.y + 0.05 * S, "h": 0.95, "vx": k["dir"] * random.uniform(1.6, 2.0) * S, "vy": random.uniform(-0.25, 0.25) * S, "vh": 0.9, "bank": 0.0, "ft": 0.0}
            self.ex_w["plane"] = p
            self.go_phase("watch")
        elif ph == "watch":
            p = self.ex_w.get("plane")
            if not p:
                self.ex_done()
                return
            self.ex_plane_phys(p, dt)
            self.face(p["x"] - self.x, p["y"] - self.y + 0.4 * S)
            if (p["h"] <= 0.0 and abs(p["vx"]) < 0.08 * S) or q > 7.0:
                self.ex_say("plane_end")
                self.go_phase("cheer")
        elif ph == "cheer":
            p = self.ex_w.get("plane")
            if p:
                self.ex_plane_phys(p, dt)
            self.yaw_t = 0.0
            if q > 1.5:
                self.ex_done()

    def ex_plane_phys(self, p, dt):
        S = self.S
        p["ft"] += dt
        x0, y0, x1, y1 = self.ex_bounds()
        if p["h"] > 0.0:
            p["vh"] += (-1.5 + 1.2 * math.sin(p["ft"] * 3.0)) * dt
            p["h"] = max(0.0, p["h"] + p["vh"] * dt)
            if (p["x"] < x0 and p["vx"] < 0) or (p["x"] > x1 and p["vx"] > 0):
                p["vx"] *= -1
                p["bank"] = 0.8
            if p["h"] <= 0.0:
                self.ex_poof(p["x"], p["y"], 3, 10)
        else:
            f = math.exp(-3.0 * dt)
            p["vx"] *= f
            p["vy"] *= f
        p["bank"] *= math.exp(-2.0 * dt)
        p["x"] = clamp(p["x"] + p["vx"] * dt, x0 - 0.4 * S, x1 + 0.4 * S)
        p["y"] = clamp(p["y"] + p["vy"] * dt, y0, y1)

    def xp_plane(self, o, side, br):
        ph = self.kw.get("ph")
        q = self.ph_t
        t = self.t
        if ph == "fold":
            w = 0.025 * math.sin(t * 10)
            o["aims"] = [(-0.08 + w, 0.3, 0.46), (0.08 - w, 0.3, 0.46)]
            o["lean"] = 0.08
            o["fk"] = smooth(q / 0.3)
        elif ph == "aim":
            k = smooth(q / 0.5)
            o["aims"] = [lerp3((-0.08, 0.3, 0.46), (-0.3, 0.5, 0.45), k), lerp3((0.08, 0.3, 0.46), (0.32, 0.74, -0.02), k)]
            o["lean"] = -0.1 * k
        elif ph == "throw":
            k = smooth(q / 0.22)
            o["aims"] = [(-0.3, 0.3, 0.3), lerp3((0.32, 0.74, -0.02), (0.15, 0.52, 0.6), k)]
            o["lean"] = -0.1 + 0.25 * k
        elif ph == "watch":
            o["aims"] = [None, (0.12, 0.86, 0.36)]
        elif ph == "cheer":
            j = 0.06 * abs(math.sin(t * 8))
            o["bob"] = j
            o["feet"] = [[j, 0.0], [j, 0.0]]
            o["arms"] = [[2.6 + 0.3 * math.sin(t * 12), 0.0], [2.6 + 0.3 * math.sin(t * 12 + 2), 0.0]]
            o["eyes"] = "happy"
            o["mouth"] = ("open", 0.5)

    def xu_plane(self, U, frame, arm_xf):
        ph = self.kw.get("ph")
        q = self.ph_t
        M = self.exm
        if ph == "fold":
            mid = lerp3(self.ex_hand(arm_xf, 0, 0.33), self.ex_hand(arm_xf, 1, 0.33), 0.5)
            mx = Xf(m_mul(frame.m, rot_x(-0.4)), mid)
            if q < 1.0:
                s = 1.0 - 0.4 * smooth(q)
                U.append(([(M["sheet"], mx * R(scl(s, 1.0, 1.0)), 0)], mid[2] + 0.3, False))
            else:
                U.append(([(M["plane"], mx * R(scl(0.8, 0.8, 0.8)), 0)], mid[2] + 0.3, False))
        elif ph in ("aim", "throw"):
            hp = self.ex_hand(arm_xf, 1, 0.33)
            U.append(([(M["plane"], Xf(m_mul(frame.m, rot_x(-0.3)), hp) * R(scl(0.8, 0.8, 0.8)), 0)], hp[2] + 0.3, False))
        p = self.ex_w.get("plane")
        if p:
            hd = math.atan2(p["vx"], p["vy"] / SP) if abs(p["vx"]) + abs(p["vy"]) > 1 else (math.pi / 2 if p["vx"] >= 0 else -math.pi / 2)
            pitch = -clamp(p["vh"] * 0.35, -0.5, 0.5) if p["h"] > 0 else 0.0
            xf = self.ex_wx(p["x"], p["y"], p["h"] + 0.05) * R(rot_y(hd)) * R(rot_z(p["bank"] + 0.15 * math.sin(p["ft"] * 4))) * R(rot_x(pitch)) * R(scl(1.5, 1.5, 1.5))
            U.append(([(M["plane"], xf, 0)], xf((0.0, 0.0, 0.0))[2], False))

    def xo_blocks(self):
        S = self.S
        sd = self.ex_side(1.4)
        x0, y0, x1, y1 = self.ex_bounds()
        tw = {"x": self.x + sd * 0.55 * S, "y": clamp(self.y + 0.12 * S, y0, y1), "n": 0, "ang": 0.0, "free": None}
        cols = list(range(len(BLOCKS)))
        random.shuffle(cols)
        tw["cols"] = cols
        self.ex_w["tower"] = tw
        self.kw["N"] = random.randint(4, 5) if self.EX_DAD else random.randint(5, 6)
        self.ex_say("blocks_start")
        self.go_phase("get")

    def ex_top(self, tw, i):
        return self.ex_wx(tw["x"], tw["y"]) * R(rot_z(tw["ang"])) * T(0.0, 0.08 + 0.16 * i, 0.0)

    def xs_blocks(self, dt):
        k = self.kw
        tw = self.ex_w.get("tower")
        if not tw:
            self.ex_done()
            return
        ph = k["ph"]
        q = self.ph_t
        S = self.S
        if ph in ("get", "place", "wobble"):
            self.face(tw["x"] - self.x, tw["y"] - self.y + 0.3 * S)
        if ph == "get":
            if not k.get("held"):
                k["held"] = True
                self.ex_poof(self.x, self.y - 0.55 * S, 3, 8)
            if q > 0.45:
                self.go_phase("place")
        elif ph == "place" and q > 0.7:
            k["held"] = False
            tw["n"] += 1
            self.squash = max(self.squash, 0.1)
            self.go_phase("get" if tw["n"] < k["N"] else "wobble")
        elif ph == "wobble":
            tw["ang"] = 0.1 * math.sin(self.t * 9) * smooth(q / 1.6) + 0.3 * smooth((q - 1.6) / 0.4) * k.get("fd", 1)
            if "fd" not in k:
                k["fd"] = random.choice((-1, 1))
            if q > 2.0:
                free = []
                for i in range(tw["n"]):
                    h = 0.08 + 0.16 * i
                    free.append({"x": tw["x"] - math.sin(tw["ang"]) * h * S, "y": tw["y"], "h": math.cos(tw["ang"]) * h - 0.08,
                                 "vx": -k["fd"] * (0.4 + 0.35 * i) * S * random.uniform(0.7, 1.3), "vy": random.uniform(-0.3, 0.3) * S,
                                 "vh": random.uniform(0.2, 1.2), "rz": tw["ang"], "ry": 0.0, "wz": random.uniform(-9, 9), "wy": random.uniform(-6, 6), "c": tw["cols"][i % len(BLOCKS)]})
                tw["free"] = free
                self.ex_say("blocks_fall")
                self.go_phase("fall")
        elif ph in ("fall", "laugh"):
            x0, y0, x1, y1 = self.ex_bounds()
            for b in tw["free"]:
                b["vh"] -= G * dt
                b["h"] += b["vh"] * dt
                if b["h"] <= 0.0:
                    b["h"] = 0.0
                    b["vh"] = -b["vh"] * 0.35 if b["vh"] < -1.0 else 0.0
                    f = math.exp(-5.0 * dt)
                    b["vx"] *= f
                    b["vy"] *= f
                    b["wz"] *= f
                    b["wy"] *= f
                    if abs(b["wz"]) < 1.5:
                        b["rz"] += (round(b["rz"] / (math.pi / 2)) * math.pi / 2 - b["rz"]) * min(1.0, dt * 8)
                        b["wz"] = 0.0
                b["x"] = clamp(b["x"] + b["vx"] * dt, x0 - 0.3 * S, x1 + 0.3 * S)
                b["y"] = clamp(b["y"] + b["vy"] * dt, y0, y1)
                b["rz"] += b["wz"] * dt
                b["ry"] += b["wy"] * dt
            if ph == "fall" and q > 1.6:
                self.go_phase("laugh")
            elif ph == "laugh" and q > 1.8:
                self.ex_done()

    def xp_blocks(self, o, side, br):
        k = self.kw
        ph = k.get("ph")
        q = self.ph_t
        tw = self.ex_w.get("tower")
        front = [(-0.1, 0.24, 0.46), (0.1, 0.24, 0.46)]
        if ph == "get":
            o["aims"] = front
            o["fk"] = smooth(q / 0.3)
        elif ph == "place" and tw:
            p = self.ex_top(tw, tw["n"])((0.0, 0.04, 0.0))
            kk = smooth(q / 0.55)

            def mk(i):
                def f(fr):
                    a = inv_pt(fr, p)
                    return lerp3(front[i], (a[0] + (-0.1 if i == 0 else 0.1), a[1], a[2] - 0.02), kk)
                return f
            o["aims"] = [mk(0), mk(1)]
            o["lean"] = 0.1 * kk
        elif ph == "wobble":
            o["lean"] = -0.12
            o["mouth"] = ("o", 0.0)
            o["arms"] = [[0.9 + 0.1 * math.sin(self.t * 9), 0.0], [0.9 - 0.1 * math.sin(self.t * 9), 0.0]]
        elif ph == "fall":
            o["arms"] = [[2.6, -0.2], [2.6, -0.2]]
            o["mouth"] = ("o", 0.0)
            o["lean"] = -0.15
        elif ph == "laugh":
            o["eyes"] = "happy"
            o["mouth"] = ("open", 0.4 + 0.3 * abs(math.sin(self.t * 14)))
            o["bob"] = 0.02 * abs(math.sin(self.t * 14))

    def xu_blocks(self, U, frame, arm_xf):
        k = self.kw
        tw = self.ex_w.get("tower")
        if not tw:
            return
        M = self.exm
        cols = tw["cols"]
        if tw["free"] is None:
            for i in range(tw["n"]):
                xf = self.ex_top(tw, i)
                U.append(([(M["blocks"][cols[i % len(cols)]], xf, 0)], xf((0.0, 0.0, 0.0))[2] + 0.001 * i, False))
        else:
            for b in tw["free"]:
                xf = self.ex_wx(b["x"], b["y"], b["h"] + 0.08) * R(rot_y(b["ry"])) * R(rot_z(b["rz"]))
                U.append(([(M["blocks"][b["c"]], xf, 0)], xf((0.0, 0.0, 0.0))[2], False))
        if k.get("held") and k.get("ph") in ("get", "place"):
            mid = lerp3(self.ex_hand(arm_xf, 0, 0.33), self.ex_hand(arm_xf, 1, 0.33), 0.5)
            xf = Xf(frame.m, mid)
            U.append(([(M["blocks"][cols[tw["n"] % len(cols)]], xf, 0)], mid[2] + 0.15, False))

    def xo_hula(self):
        self.kw["len"] = random.uniform(7, 10)
        self.ex_poof(self.x, self.y - 0.45 * self.S, 8, 30)
        self.ex_say("hula")

    def xs_hula(self, dt):
        self.yaw_t = 0.0
        if self.st > self.kw["len"]:
            self.ex_done("hula_end")

    def xp_hula(self, o, side, br):
        st = self.st
        ln = self.kw.get("len", 9)
        if st > ln - 1.0:
            o["arms"] = [[2.7, 0.0], [2.7, 0.0]]
            o["eyes"] = "happy"
            o["mouth"] = ("open", 0.5)
            return
        f = st * 10
        o["roll"] = 0.07 * math.cos(f)
        o["lean"] = 0.06 * math.sin(f)
        o["sx"] = 1.0 + 0.03 * math.sin(2 * f)
        o["arms"] = [[1.35 + 0.15 * math.sin(f), 0.2], [1.35 - 0.15 * math.sin(f), 0.2]]
        o["feet"] = [[0.0, 0.03 * math.sin(f)], [0.0, -0.03 * math.sin(f)]]
        o["eyes"] = "happy"
        o["mouth"] = ("open", 0.25)

    def xu_hula(self, U, frame, arm_xf):
        st = self.st
        ln = self.kw.get("len", 9)
        f = st * 10
        drop = smooth((st - ln + 1.0) / 0.4)
        c = (0.1 * math.cos(f) * (1 - drop), 0.3 - 0.38 * drop, 0.1 * math.sin(f) * (1 - drop))
        front = []
        back = []
        for i in range(25):
            a = 2 * math.pi * i / 24
            p = (c[0] + 0.66 * math.cos(a), c[1] + 0.05 * math.sin(a - f) * (1 - drop), c[2] + 0.6 * math.sin(a))
            s = self.ex_scr(frame(p))
            (front if math.sin(a) >= 0 else back).append((a, s))
        w = max(3, int(4 * self.sc))
        fr = [s for a, s in sorted(front)]
        bk = [s for a, s in sorted(back, key=lambda z: z[0])]
        self.ex_lines.append((bk, False, "#ff5fa2", w))
        self.ex_lines.append((fr, True, "#ff5fa2", w))

    def xo_skate(self):
        k = self.kw
        k["dir"] = 1 if self.x < self.W / 2 else -1
        x0, y0, x1, y1 = self.ex_bounds()
        k["x0"] = self.x
        k["tx"] = clamp(self.x + k["dir"] * random.uniform(0.35, 0.55) * self.W, x0, x1)
        k["v"] = 0.0
        k["pt"] = 0.0
        self.ex_w["board"] = {"x": self.x, "y": self.y, "h": 0.0, "flip": 0.0}
        self.ex_poof(self.x, self.y, 8, 26)
        self.ex_say("skate")
        self.vh = max(self.vh, 2.6)
        self.go_phase("hop")

    def xs_skate(self, dt):
        k = self.kw
        bd = self.ex_w.get("board")
        if not bd:
            self.ex_done()
            return
        S = self.S
        ph = k["ph"]
        q = self.ph_t
        self.yaw_t = 0.0
        x0, y0, x1, y1 = self.ex_bounds()
        if ph == "hop":
            if q > 0.5 and self.h <= 0.001:
                self.go_phase("ride")
        elif ph in ("ride", "stop"):
            if ph == "ride":
                k["v"] = min(1.8, k["v"] + dt * 1.6)
            else:
                k["v"] = max(0.0, k["v"] - dt * 2.6)
            self.x = clamp(self.x + k["dir"] * k["v"] * S * dt, x0, x1)
            half = abs(self.x - k["x0"]) > 0.5 * abs(k["tx"] - k["x0"])
            if ph == "ride" and half and not k.get("ollie"):
                k["ollie"] = True
                k["air"] = 0.0
                self.vh = 3.4
            if k.get("air") is not None:
                k["air"] += dt
                bd["flip"] = 2 * math.pi * smooth(k["air"] / 0.55)
                if k["air"] > 0.3 and self.h <= 0.001:
                    k["air"] = None
                    bd["flip"] = 0.0
                    self.ex_poof(self.x, self.y, 4, 16)
            k["pt"] -= dt
            if k["pt"] <= 0 and self.h <= 0.001 and k["v"] > 0.5:
                k["pt"] = 0.18
                self.puffs.append([self.x - k["dir"] * 0.4 * S, self.y + random.uniform(-3, 3) * self.sc, 0.0])
            if ph == "ride" and (k["dir"] * (self.x - k["tx"]) >= 0 or self.x in (x0, x1)):
                self.go_phase("stop")
            elif ph == "stop" and k["v"] <= 0.0:
                self.vh = max(self.vh, 2.2)
                self.go_phase("off")
        elif ph == "off":
            if q > 0.2 and "gone" not in k:
                k["gone"] = True
                bd["x"] = self.x + k["dir"] * 0.5 * S
            if q > 0.6:
                self.ex_done("skate_end")
        if ph != "off":
            bd["x"] = self.x
            bd["y"] = self.y
            bd["h"] = self.h

    def xp_skate(self, o, side, br):
        k = self.kw
        ph = k.get("ph")
        t = self.t
        if ph == "off":
            return
        on = 0.075
        o["feet"] = [[on, 0.0], [on, 0.0]]
        o["arms"] = [[1.15 + 0.2 * math.sin(t * 3), 0.2], [1.15 - 0.2 * math.sin(t * 3), 0.2]]
        o["roll"] = -k.get("dir", 1) * 0.06 * min(1.0, k.get("v", 0.0)) + 0.03 * math.sin(t * 4)
        if ph == "ride" and self.ph_t < 1.0:
            back = 0 if k.get("dir", 1) > 0 else 1
            s = math.sin(self.ph_t * 7)
            o["feet"][back] = [max(0.0, on * s), -0.25 * abs(s)]
        if k.get("air") is not None:
            o["bob"] = -0.03
            o["eyes"] = "happy"
            o["mouth"] = ("open", 0.6)
            o["arms"] = [[2.2, 0.0], [2.2, 0.0]]
        elif ph == "ride" and not k.get("ollie"):
            near = abs(self.x - k.get("x0", self.x)) / (0.5 * abs(k.get("tx", 1) - k.get("x0", 0)) + 1e-6)
            if near > 0.75:
                o["bob"] = -0.06 * smooth((near - 0.75) / 0.25)

    def xu_skate(self, U, frame, arm_xf):
        bd = self.ex_w.get("board")
        if not bd:
            return
        xf = self.ex_wx(bd["x"], bd["y"], bd["h"]) * T(0.0, 0.06, 0.0) * R(rot_x(bd["flip"])) * T(0.0, -0.06, 0.0)
        U.append(([(m, xf, L) for m, L in self.exm["board"]], xf((0.0, 0.0, 0.0))[2] - 0.12, False))

    def xo_tap(self):
        self.kw["len"] = random.uniform(3.0, 4.5)
        self.kw["nt"] = 0.3
        self.ex_say("tap", 0.4)

    def xs_tap(self, dt):
        k = self.kw
        self.yaw_t = 0.0
        k["nt"] -= dt
        if k["nt"] <= 0:
            k["nt"] = 0.7
            mx, my = getattr(self, "mouth_px", None) or (self.top[0], self.top[1] + 0.5 * self.S)
            self.ex_add("note", mx + 0.15 * self.S, my, 20 * self.sc, -40 * self.sc, 1.3, b=random.choice(NOTE_COLS))
        if self.st > k["len"]:
            self.ex_done()

    def xp_tap(self, o, side, br):
        t = self.t
        o["feet"] = [[0.0, 0.0], [0.05 * max(0.0, math.sin(t * 11)), 0.1]]
        o["roll"] = 0.05 * math.sin(t * 5.5)
        o["mouth"] = ("o", 0.0)
        o["arms"] = [[side + 0.15 * math.sin(t * 5.5), 0.0], [side - 0.15 * math.sin(t * 5.5), 0.0]]

    def xo_scratch(self):
        self.ex_say("scratch", 0.3)

    def xs_scratch(self, dt):
        self.yaw_t = 0.0
        if self.st > 0.5 and not self.kw.get("q"):
            self.kw["q"] = True
            self.ex_add("q", self.top[0] + 0.25 * self.S, self.top[1], 0.0, -14 * self.sc, 1.6)
        if self.st > 2.6:
            self.ex_done()

    def xp_scratch(self, o, side, br):
        k = smooth(self.st / 0.4) * (1 - smooth((self.st - 2.2) / 0.4))
        o["aims"] = [None, (0.2 + 0.025 * math.sin(self.t * 22), 0.96, 0.14)]
        o["fk"] = k
        o["roll"] = -0.1 * k
        o["mouth"] = ("o", 0.0)

    def xo_stretch(self):
        self.ex_say("stretch", 0.3)

    def xs_stretch(self, dt):
        self.yaw_t = 0.0
        if self.st > 2.8:
            self.ex_done()

    def xp_stretch(self, o, side, br):
        e = math.sin(math.pi * clamp(self.st / 2.4, 0.0, 1.0))
        o["arms"] = [[side + 2.5 * e, -0.2 * e], [side + 2.5 * e, -0.2 * e]]
        o["sy"] = 1.0 + 0.1 * e
        o["lean"] = -0.12 * e
        o["mouth"] = ("yawn", e)
        if e > 0.3:
            o["eyes"] = "closed"
