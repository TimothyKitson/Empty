import base64
import io
import json
import math
import os
import re
import socket
import sys
import time

try:
    import gi
    gi.require_version("Gtk", "3.0")
    gi.require_version("Gdk", "3.0")
    gi.require_version("GtkLayerShell", "0.1")
    gi.require_version("Pango", "1.0")
    gi.require_version("PangoCairo", "1.0")
    from gi.repository import Gdk, GLib, Gtk, GtkLayerShell, Pango, PangoCairo
    import cairo
    OK = True
except Exception:
    OK = False

KEY = "#ff00fe"
STIP = {"gray12": 0.15, "gray25": 0.3, "gray50": 0.5, "gray75": 0.75, "": 1.0}
FAMILY = {
    "segoe ui": ("Sans", None),
    "segoe ui light": ("Sans", "light"),
    "segoe ui semibold": ("Sans", "semibold"),
    "segoe ui emoji": ("Noto Color Emoji, Sans", None),
    "segoe print": ("Comic Neue, Comic Sans MS, Patrick Hand, cursive, Sans", None),
    "segoe script": ("Comic Neue, cursive, Sans", None),
    "consolas": ("Monospace", None),
}
TOKEN = re.compile(r"\{(?:[^{}]|\{[^{}]*\})*\}|\S+")
SEQ = {
    "<ButtonPress-1>": "p1", "<Button-1>": "p1", "<1>": "p1",
    "<ButtonPress-3>": "p3", "<Button-3>": "p3", "<3>": "p3",
    "<ButtonPress-2>": "p2", "<Button-2>": "p2",
    "<Double-Button-1>": "d1", "<Double-ButtonPress-1>": "d1", "<Double-1>": "d1",
    "<B1-Motion>": "m1", "<Motion>": "mv",
    "<ButtonRelease-1>": "r1", "<ButtonRelease-3>": "r3",
    "<KeyPress>": "kd", "<Key>": "kd", "<KeyRelease>": "ku",
    "<MouseWheel>": "wh", "<Enter>": "en", "<Leave>": "lv",
}


def available():
    if not OK or sys.platform == "win32":
        return False
    if not os.environ.get("WAYLAND_DISPLAY"):
        return False
    try:
        return Gtk.init_check(sys.argv)[0] and GtkLayerShell.is_supported()
    except Exception:
        return False


def hypr_socket():
    sig = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE")
    if not sig:
        return None
    for base in (os.path.join(os.environ.get("XDG_RUNTIME_DIR", ""), "hypr"), "/tmp/hypr"):
        p = os.path.join(base, sig, ".socket.sock")
        if os.path.exists(p):
            return p
    return None


def hypr(cmd, timeout=0.25):
    p = hypr_socket()
    if not p:
        return None
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect(p)
        s.sendall(cmd.encode())
        out = b""
        while True:
            b = s.recv(65536)
            if not b:
                break
            out += b
        s.close()
        return out.decode("utf-8", "ignore")
    except Exception:
        return None


def hypr_json(cmd):
    r = hypr("j/" + cmd)
    if not r:
        return None
    try:
        return json.loads(r)
    except Exception:
        return None


BUILTIN = ("eDP", "LVDS", "DSI")


def is_builtin(m):
    return str(m.get("name", "")).startswith(BUILTIN)


def live_monitors(mons):
    return [m for m in mons or [] if not m.get("disabled") and m.get("dpmsStatus", True)]


def want_monitor(mons):
    mons = live_monitors(mons)
    if not mons:
        return None
    name = os.environ.get("BUDDY_MONITOR")
    for pick in ([m for m in mons if name and m.get("name") == name], [m for m in mons if is_builtin(m)], [m for m in mons if m.get("focused")], mons):
        if pick:
            return pick[0]
    return None


def flat(args):
    out = []
    for a in args:
        if isinstance(a, (list, tuple)):
            out.extend(flat(a))
        else:
            out.append(float(a))
    return out


def unbrace(s):
    if len(s) >= 2 and s[0] == "{" and s[-1] == "}":
        return s[1:-1]
    return s


def tcl_list(s):
    if isinstance(s, (list, tuple)):
        return [str(x) for x in s]
    return [unbrace(t) for t in TOKEN.findall(str(s))]


def tk_bezier(pts, closed, out):
    n = len(pts) // 2
    P = [(pts[2 * i], pts[2 * i + 1]) for i in range(n)]
    if closed:
        if P[0] != P[-1]:
            P.append(P[0])
        n = len(P)
        a, b, c = P[-2], P[0], P[1]
        c0 = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        out.append(("M", c0))
        if not (a == b or b == c):
            out.append(("C", (0.167 * a[0] + 0.833 * b[0], 0.167 * a[1] + 0.833 * b[1]), (0.833 * b[0] + 0.167 * c[0], 0.833 * b[1] + 0.167 * c[1]), ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)))
        else:
            out.append(("L", ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)))
    else:
        out.append(("M", P[0]))
    for i in range(2, n):
        a, b, c = P[i - 2], P[i - 1], P[i]
        if i == 2 and not closed:
            c1 = (0.333 * a[0] + 0.667 * b[0], 0.333 * a[1] + 0.667 * b[1])
        else:
            c1 = (0.167 * a[0] + 0.833 * b[0], 0.167 * a[1] + 0.833 * b[1])
        if i == n - 1 and not closed:
            c2 = (0.667 * b[0] + 0.333 * c[0], 0.667 * b[1] + 0.333 * c[1])
            e = c
        else:
            c2 = (0.833 * b[0] + 0.167 * c[0], 0.833 * b[1] + 0.167 * c[1])
            e = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
        if a == b or b == c:
            out.append(("L", e))
        else:
            out.append(("C", c1, c2, e))
    return out


class Ev:
    def __init__(self, **kw):
        self.x = self.y = self.x_root = self.y_root = 0
        self.num = 0
        self.keysym = ""
        self.char = ""
        self.keycode = 0
        self.state = 0
        self.delta = 0
        self.widget = None
        self.time = 0
        self.__dict__.update(kw)


class Item:
    __slots__ = ("id", "kind", "c", "o", "tags", "bb", "lay", "surf")

    def __init__(self, iid, kind, c, o, tags):
        self.id = iid
        self.kind = kind
        self.c = c
        self.o = o
        self.tags = tags
        self.bb = None
        self.lay = None
        self.surf = None


LIVE = []


class Overlay:
    def __init__(self, root, app=None, namespace="omarchy-buddy", layer="top", monitor=None, veil=False):
        self.root = root
        self.app = app
        self.veil = veil
        self.alpha = 1.0
        self.cv = None
        self.rgb_cache = {}
        self.font_cache = {}
        self.dirty = []
        self.region_key = None
        self.menu = None
        self.last_gtk = None
        self.ptr = None
        self.kb = "none"
        self.closed = False
        self.mon_name = None
        w = Gtk.Window()
        self.win = w
        GtkLayerShell.init_for_window(w)
        GtkLayerShell.set_namespace(w, namespace)
        GtkLayerShell.set_layer(w, GtkLayerShell.Layer.OVERLAY if layer == "overlay" else GtkLayerShell.Layer.TOP)
        for e in (GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT, GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.BOTTOM):
            GtkLayerShell.set_anchor(w, e, True)
        GtkLayerShell.set_exclusive_zone(w, -1)
        self.set_kb("none")
        mon = monitor if monitor is not None else self.pick_monitor()
        self.mon = mon
        if mon is not None:
            GtkLayerShell.set_monitor(w, mon)
        w.set_app_paintable(True)
        vis = w.get_screen().get_rgba_visual()
        if vis is not None:
            w.set_visual(vis)
        w.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK | Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.KEY_PRESS_MASK | Gdk.EventMask.KEY_RELEASE_MASK | Gdk.EventMask.SCROLL_MASK | Gdk.EventMask.SMOOTH_SCROLL_MASK)
        w.connect("draw", self.on_draw)
        w.connect("button-press-event", self.on_button)
        w.connect("button-release-event", self.on_button)
        w.connect("motion-notify-event", self.on_motion)
        w.connect("key-press-event", self.on_key)
        w.connect("key-release-event", self.on_key)
        w.connect("scroll-event", self.on_scroll)
        w.connect("delete-event", lambda *a: True)
        w.show_all()
        self.empty_input()
        t0 = time.time()
        while time.time() - t0 < 3.0:
            self.pump(50)
            if w.get_allocated_width() > 1 and w.get_mapped():
                break
            time.sleep(0.01)
        self.W = max(320, w.get_allocated_width())
        self.H = max(240, w.get_allocated_height())
        self.ox = self.oy = 0
        try:
            m = w.get_display().get_monitor_at_window(w.get_window())
            if self.mon is None:
                self.mon = m
            gm = m.get_geometry()
            self.ox, self.oy = gm.x, gm.y
        except Exception:
            pass
        LIVE.append(self)
        if not veil:
            self.tick_pump()
            self.root.after(4000, self.watch_monitors)

    def pick_monitor(self):
        self.mon_name = None
        try:
            disp = Gdk.Display.get_default()
            m = want_monitor(hypr_json("monitors"))
            if m:
                fx, fy = m.get("x", 0), m.get("y", 0)
                for i in range(disp.get_n_monitors()):
                    g = disp.get_monitor(i).get_geometry()
                    if abs(g.x - fx) < 2 and abs(g.y - fy) < 2:
                        self.mon_name = m.get("name")
                        return disp.get_monitor(i)
            return disp.get_primary_monitor()
        except Exception:
            return None

    def watch_monitors(self):
        if self.closed:
            return
        try:
            mons = live_monitors(hypr_json("monitors"))
            if mons and self.mon_name:
                names = {m.get("name") for m in mons}
                w = want_monitor(mons)
                gone = self.mon_name not in names
                better = w is not None and w.get("name") != self.mon_name and (is_builtin(w) or w.get("name") == os.environ.get("BUDDY_MONITOR"))
                busy = getattr(self.app, "ex_race", None) is not None or self.menu is not None
                if gone or (better and not busy):
                    self.moves = getattr(self, "moves", 0) + 1
                    if self.moves >= 2:
                        return self.restart()
                else:
                    self.moves = 0
        except Exception:
            pass
        self.root.after(2500, self.watch_monitors)

    def restart(self):
        try:
            save = getattr(self.app, "on_restart", None)
            if save:
                save()
        except Exception:
            pass
        self.close()
        try:
            self.root.destroy()
        except Exception:
            pass
        args = [sys.executable, os.path.abspath(sys.argv[0])] + sys.argv[1:]
        os.execv(sys.executable, args)

    def set_kb(self, mode):
        self.kb = mode
        m = {"none": GtkLayerShell.KeyboardMode.NONE, "demand": GtkLayerShell.KeyboardMode.ON_DEMAND, "exclusive": GtkLayerShell.KeyboardMode.EXCLUSIVE}[mode]
        try:
            GtkLayerShell.set_keyboard_mode(self.win, m)
        except Exception:
            try:
                GtkLayerShell.set_keyboard_interactivity(self.win, mode != "none")
            except Exception:
                pass

    def pump(self, n=200):
        ctx = GLib.MainContext.default()
        i = 0
        while i < n and ctx.pending():
            ctx.iteration(False)
            i += 1

    def tick_pump(self):
        if self.closed:
            return
        try:
            now = time.time()
            for o in list(LIVE):
                o.flush()
                o.check_input(now)
            self.pump()
        finally:
            if not self.closed:
                self.root.after(6, self.tick_pump)

    def close(self):
        self.closed = True
        if self in LIVE:
            LIVE.remove(self)
        try:
            self.win.destroy()
            self.pump()
        except Exception:
            pass

    def rgb(self, c):
        if c is None:
            return None
        c = str(c)
        if c == "" or c == "{}":
            return None
        v = self.rgb_cache.get(c)
        if v is None:
            try:
                r, g, b = self.root.winfo_rgb(c)
                v = (r / 65535.0, g / 65535.0, b / 65535.0)
            except Exception:
                rg = Gdk.RGBA()
                v = (rg.red, rg.green, rg.blue) if rg.parse(c) else (0.0, 0.0, 0.0)
            self.rgb_cache[c] = v
        return v

    def font(self, spec):
        key = spec if isinstance(spec, str) else tuple(spec) if spec else None
        fd = self.font_cache.get(key)
        if fd is not None:
            return fd
        if spec is None or spec == "":
            parts = ["Segoe UI", "9"]
        elif isinstance(spec, (list, tuple)):
            parts = [str(p) for p in spec]
        else:
            parts = tcl_list(spec)
            if len(parts) == 1 and " " in parts[0] and not parts[0][-1].isdigit():
                parts = [parts[0]]
        fam = parts[0] if parts else "Segoe UI"
        size = 9.0
        styles = []
        for p in parts[1:]:
            try:
                size = float(p)
            except ValueError:
                styles.extend(p.lower().split())
        name, weight = FAMILY.get(fam.lower(), (fam, None))
        fd = Pango.FontDescription()
        fd.set_family(name)
        if size < 0:
            fd.set_absolute_size(-size * Pango.SCALE)
        else:
            fd.set_size(int(size * Pango.SCALE))
        if "bold" in styles:
            fd.set_weight(Pango.Weight.BOLD)
        elif weight == "light":
            fd.set_weight(Pango.Weight.LIGHT)
        elif weight == "semibold":
            fd.set_weight(Pango.Weight.SEMIBOLD)
        if "italic" in styles:
            fd.set_style(Pango.Style.ITALIC)
        self.font_cache[key] = fd
        return fd

    def mark(self, bb):
        if bb is not None:
            self.dirty.append(bb)

    def flush(self):
        cv = self.cv
        if cv is None or not self.dirty:
            return
        now = time.time()
        rects = self.dirty
        self.dirty = []
        reg = cairo.Region()
        for b in rects:
            ax, ay, bx, by = int(math.floor(b[0])) - 2, int(math.floor(b[1])) - 2, int(math.ceil(b[2])) + 2, int(math.ceil(b[3])) + 2
            if bx <= ax or by <= ay:
                continue
            reg.union(cairo.RectangleInt(ax, ay, bx - ax, by - ay))
        gw = self.win.get_window()
        if gw is not None:
            gw.invalidate_region(reg, False)
        self.input_due = True
        self.check_input(now)

    def check_input(self, now):
        if getattr(self, "input_due", False) and now - getattr(self, "input_t", 0.0) > 0.08:
            self.input_t = now
            self.input_due = False
            self.update_input()

    def empty_input(self):
        try:
            self.win.input_shape_combine_region(cairo.Region())
        except Exception:
            pass

    def update_input(self):
        cv = self.cv
        if cv is None or self.veil:
            return
        rects = []
        for it in cv.order:
            if it.o.get("state") == "hidden":
                continue
            if "noinput" in it.tags:
                continue
            k = it.kind
            if k in ("polygon", "oval", "rectangle", "arc"):
                f = it.o.get("fill", "black" if k == "polygon" else "")
                ol = it.o.get("outline", "" if k == "polygon" else "black")
                if f in ("", None) and ol in ("", None):
                    continue
                if str(f).lower() == KEY:
                    continue
            bb = cv.bbox_of(it)
            if bb is None:
                continue
            rects.append((int(bb[0]) >> 3, int(bb[1]) >> 3, (int(bb[2]) + 8) >> 3, (int(bb[3]) + 8) >> 3))
        rects = sorted(set(rects))
        key = tuple(rects)
        if key == self.region_key:
            return
        self.region_key = key
        reg = cairo.Region()
        for a, b, c, d in rects:
            reg.union(cairo.RectangleInt(a * 8, b * 8, (c - a) * 8, (d - b) * 8))
        try:
            self.win.input_shape_combine_region(reg)
        except Exception:
            pass

    def on_draw(self, w, cr):
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.set_source_rgba(0, 0, 0, 0)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        cv = self.cv
        if cv is None:
            return False
        if self.veil:
            if self.alpha <= 0.001:
                return False
            cr.push_group()
            cr.set_source_rgb(0, 0, 0)
            cr.paint()
            self.draw_items(cr, cv)
            cr.pop_group_to_source()
            cr.paint_with_alpha(self.alpha)
            return False
        self.draw_items(cr, cv)
        return False

    def set_alpha(self, a):
        a = max(0.0, min(1.0, float(a)))
        if abs(a - self.alpha) > 0.002:
            self.alpha = a
            self.dirty.append((0, 0, self.W, self.H))

    def draw_items(self, cr, cv):
        cr.set_line_width(1.0)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cx1, cy1, cx2, cy2 = cr.clip_extents()
        for it in cv.order:
            if it.o.get("state") == "hidden":
                continue
            bb = cv.bbox_of(it)
            if bb is None or bb[2] < cx1 or bb[0] > cx2 or bb[3] < cy1 or bb[1] > cy2:
                continue
            face = it.o.get("_face")
            if face is not None:
                c = it.c
                cr.move_to(c[0], c[1])
                for i in range(2, len(c) - 1, 2):
                    cr.line_to(c[i], c[i + 1])
                cr.close_path()
                cr.set_source_rgb(*face)
                cr.fill_preserve()
                cr.stroke()
                continue
            try:
                cv.paint(cr, it)
            except Exception:
                pass

    def ev(self, g, **kw):
        x, y = g.x, g.y
        return Ev(x=x, y=y, x_root=x + self.ox, y_root=y + self.oy, widget=self.cv, state=int(getattr(g, "state", 0)), time=int(getattr(g, "time", 0)), **kw)

    def on_button(self, w, g):
        self.last_gtk = g
        self.ptr = (g.x, g.y)
        cv = self.cv
        if cv is None:
            return True
        n = g.button
        t = g.type
        e = self.ev(g, num=n)
        if t == Gdk.EventType.BUTTON_PRESS:
            cv.dispatch("p%d" % n, e, True)
        elif t == Gdk.EventType._2BUTTON_PRESS:
            cv.dispatch("d%d" % n, e, True)
        elif t == Gdk.EventType.BUTTON_RELEASE:
            cv.dispatch("r%d" % n, e, False)
        return True

    def on_motion(self, w, g):
        self.ptr = (g.x, g.y)
        cv = self.cv
        if cv is None:
            return True
        e = self.ev(g)
        if g.state & Gdk.ModifierType.BUTTON1_MASK:
            cv.dispatch("m1", e, False)
        cv.dispatch("mv", e, False)
        return True

    def on_key(self, w, g):
        cv = self.cv
        if cv is None:
            return True
        name = Gdk.keyval_name(g.keyval) or ""
        ch = chr(Gdk.keyval_to_unicode(g.keyval)) if Gdk.keyval_to_unicode(g.keyval) else ""
        e = Ev(keysym=name, char=ch, keycode=g.hardware_keycode, widget=cv, state=int(g.state))
        cv.dispatch("kd" if g.type == Gdk.EventType.KEY_PRESS else "ku", e, False)
        return True

    def on_scroll(self, w, g):
        cv = self.cv
        if cv is None:
            return True
        d = 0
        if g.direction == Gdk.ScrollDirection.UP:
            d = 120
        elif g.direction == Gdk.ScrollDirection.DOWN:
            d = -120
        elif g.direction == Gdk.ScrollDirection.SMOOTH:
            ok, dx, dy = g.get_scroll_deltas()
            d = int(-dy * 120)
        if d:
            cv.dispatch("wh", self.ev(g, delta=d), False)
        return True

    def cursor(self):
        r = hypr("cursorpos")
        if r and "," in r:
            try:
                a, b = r.split(",")[:2]
                return float(a) - self.ox, float(b) - self.oy
            except Exception:
                pass
        if self.ptr:
            return self.ptr
        return (self.W / 2, self.H / 2)

    def warp(self, x, y):
        hypr("dispatch movecursor %d %d" % (int(x + self.ox), int(y + self.oy)))

    def popup(self, tkmenu, on_close=None):
        m = self.build_menu(tkmenu)
        self.menu = m
        prev = self.kb
        self.set_kb("demand")

        def done(*a):
            if self.kb == "demand":
                self.set_kb(prev)
            if on_close:
                self.root.after(1, on_close)

        m.connect("deactivate", done)
        m.attach_to_widget(self.win, None)
        m.show_all()
        try:
            if self.last_gtk is not None:
                m.popup_at_pointer(self.last_gtk)
            else:
                m.popup_at_pointer(None)
        except Exception:
            m.popup(None, None, None, None, 3, Gtk.get_current_event_time())

    def build_menu(self, tm):
        m = Gtk.Menu()
        try:
            end = tm.index("end")
        except Exception:
            end = None
        if end is None:
            return m
        group = {}
        hover = False
        try:
            hover = bool(tm.bind("<<MenuSelect>>"))
        except Exception:
            pass
        for i in range(end + 1):
            try:
                t = tm.type(i)
            except Exception:
                continue
            if t == "tearoff":
                continue
            if t == "separator":
                m.append(Gtk.SeparatorMenuItem())
                continue
            label = str(tm.entrycget(i, "label"))
            state = str(tm.entrycget(i, "state"))
            if t == "cascade":
                it = Gtk.MenuItem.new_with_label(label)
                try:
                    sub = tm.nametowidget(str(tm.entrycget(i, "menu")))
                    it.set_submenu(self.build_menu(sub))
                except Exception:
                    pass
            elif t == "checkbutton":
                it = Gtk.CheckMenuItem.new_with_label(label)
                try:
                    var = str(tm.entrycget(i, "variable"))
                    on = str(tm.entrycget(i, "onvalue"))
                    it.set_active(str(tm.getvar(var)) == on or str(tm.getvar(var)) in ("1", "True", "true") and on in ("1", "True", "true"))
                except Exception:
                    pass
                it.connect("activate", self.invoker(tm, i))
            elif t == "radiobutton":
                var = str(tm.entrycget(i, "variable"))
                prevr = group.get(var)
                it = Gtk.RadioMenuItem.new_with_label_from_widget(prevr, label)
                group[var] = it
                try:
                    it.set_active(str(tm.getvar(var)) == str(tm.entrycget(i, "value")))
                except Exception:
                    pass
                it.connect("activate", self.invoker(tm, i, radio=True))
            else:
                it = Gtk.MenuItem.new_with_label(label)
                it.connect("activate", self.invoker(tm, i))
            if state == "disabled":
                it.set_sensitive(False)
            if hover:
                it.connect("select", self.hoverer(tm, i))
            m.append(it)
        return m

    def invoker(self, tm, i, radio=False):
        def run(item):
            if radio and not item.get_active():
                return
            if getattr(item, "_syncing", False):
                return
            self.root.after(1, lambda: tm.invoke(i))
        return run

    def hoverer(self, tm, i):
        def run(item):
            try:
                tm.activate(i)
                tm.event_generate("<<MenuSelect>>")
            except Exception:
                pass
        return run


class Veil:
    def __init__(self, root, main):
        self.ov = Overlay(root, None, "omarchy-buddy-veil", "overlay", main.mon if main else None, True)
        self.ov.alpha = 0.0
        self.ov.empty_input()
        self.cv = Canvas(self.ov, "black")

    def attributes(self, *a):
        if len(a) >= 2 and a[0] == "-alpha":
            self.ov.set_alpha(a[1])
        return ""

    def lift(self):
        pass

    def destroy(self):
        self.ov.close()

    def winfo_exists(self):
        return 0 if self.ov.closed else 1


class Canvas:
    def __init__(self, overlay, bg=KEY):
        self.ov = overlay
        overlay.cv = self
        self.root = overlay.root
        self.tk = overlay.root.tk
        self.bg = bg
        self.items = {}
        self.order = []
        self.seq = 0
        self.binds = {}
        self.tbinds = {}
        self.grab = None
        self.opt_cache = {}
        self.img_cache = {}
        self.W = overlay.W
        self.H = overlay.H

    def __str__(self):
        return ".buddywl"

    def winfo_width(self):
        return self.W

    def winfo_height(self):
        return self.H

    def winfo_rootx(self):
        return self.ov.ox

    def winfo_rooty(self):
        return self.ov.oy

    def winfo_exists(self):
        return 1

    def cget(self, k):
        if k in ("bg", "background"):
            return self.bg
        if k == "width":
            return self.W
        if k == "height":
            return self.H
        return ""

    def config(self, **kw):
        pass

    configure = config

    def pack(self, *a, **kw):
        pass

    def update_idletasks(self):
        self.ov.flush()
        self.ov.pump()

    def update(self):
        self.update_idletasks()

    def focus_set(self):
        pass

    def focus_force(self):
        pass

    def xview_moveto(self, *a):
        pass

    def yview_moveto(self, *a):
        pass

    def canvasx(self, x, *a):
        return x

    def canvasy(self, y, *a):
        return y

    def after(self, ms, fn=None, *a):
        return self.root.after(ms, fn, *a)

    def after_cancel(self, i):
        return self.root.after_cancel(i)

    def destroy(self):
        self.delete("all")

    def norm_opts(self, kw):
        o = {}
        for k, v in kw.items():
            if k.endswith("_"):
                k = k[:-1]
            if k == "tags":
                continue
            o[k] = v
        return o

    def norm_tags(self, t):
        if t is None:
            return ()
        if isinstance(t, (list, tuple)):
            return tuple(str(x) for x in t)
        return tuple(tcl_list(t))

    def new(self, kind, coords, kw):
        self.seq += 1
        it = Item(self.seq, kind, coords, self.norm_opts(kw), self.norm_tags(kw.get("tags")))
        self.items[it.id] = it
        self.order.append(it)
        self.ov.mark(self.bbox_of(it))
        return it.id

    def create_polygon(self, *a, **kw):
        return self.new("polygon", flat(a), kw)

    def create_line(self, *a, **kw):
        return self.new("line", flat(a), kw)

    def create_oval(self, *a, **kw):
        return self.new("oval", flat(a), kw)

    def create_rectangle(self, *a, **kw):
        return self.new("rectangle", flat(a), kw)

    def create_arc(self, *a, **kw):
        return self.new("arc", flat(a), kw)

    def create_text(self, *a, **kw):
        return self.new("text", flat(a), kw)

    def create_image(self, *a, **kw):
        return self.new("image", flat(a), kw)

    def create_window(self, *a, **kw):
        return self.new("rectangle", flat(a) * 2, {"fill": "", "outline": ""})

    def ids(self, t):
        if t is None:
            return []
        if isinstance(t, int):
            it = self.items.get(t)
            return [it] if it else []
        t = str(t)
        if t.isdigit():
            it = self.items.get(int(t))
            return [it] if it else []
        if t == "all":
            return list(self.order)
        if t == "current":
            return []
        return [it for it in self.order if t in it.tags]

    def find_withtag(self, t):
        return tuple(it.id for it in self.ids(t))

    def find_all(self):
        return tuple(it.id for it in self.order)

    def gettags(self, t):
        its = self.ids(t)
        return its[0].tags if its else ()

    def type(self, t):
        its = self.ids(t)
        return its[0].kind if its else None

    def addtag_withtag(self, new, t):
        for it in self.ids(t):
            if new not in it.tags:
                it.tags = it.tags + (new,)

    def dtag(self, t, rm=None):
        rm = t if rm is None else rm
        for it in self.ids(t):
            it.tags = tuple(x for x in it.tags if x != rm)

    def touch(self, it):
        self.ov.mark(self.bbox_of(it))
        it.bb = None
        it.lay = None if it.kind == "text" else it.lay

    def delete(self, *ts):
        if not ts:
            return
        kill = set()
        for t in ts:
            if t == "all":
                kill = set(self.items)
                break
            for name in (t.split() if isinstance(t, str) and " " in t else [t]):
                for it in self.ids(name):
                    kill.add(it.id)
        if not kill:
            return
        for i in kill:
            it = self.items.pop(i, None)
            if it is not None:
                self.ov.mark(self.bbox_of(it))
        self.order = [it for it in self.order if it.id not in kill]
        if self.grab is not None and self.grab.id in kill:
            self.grab = None

    def coords(self, t, *a):
        its = self.ids(t)
        if not its:
            return []
        if not a:
            return list(its[0].c)
        c = flat(a)
        for it in its:
            self.touch(it)
            it.c = list(c)
            self.ov.mark(self.bbox_of(it))
        return None

    def move(self, t, dx, dy):
        dx, dy = float(dx), float(dy)
        for it in self.ids(t):
            self.touch(it)
            it.c = [v + (dx if i % 2 == 0 else dy) for i, v in enumerate(it.c)]
            self.ov.mark(self.bbox_of(it))

    def itemconfigure(self, t, cnf=None, **kw):
        if cnf:
            kw.update(cnf)
        its = self.ids(t)
        if not kw:
            return {k: ("", "", "", "", v) for k, v in (its[0].o.items() if its else [])}
        tags = kw.pop("tags", None)
        o = self.norm_opts(kw)
        for it in its:
            self.touch(it)
            it.o.update(o)
            if tags is not None:
                it.tags = self.norm_tags(tags)
            if "text" in o or "font" in o or "width" in o:
                it.lay = None
            if "image" in o:
                it.surf = None
            self.ov.mark(self.bbox_of(it))

    itemconfig = itemconfigure

    def itemcget(self, t, k):
        its = self.ids(t)
        if not its:
            return ""
        return its[0].o.get(k, "")

    def restack(self, moving, anchor, above):
        if not moving:
            return
        mid = set(id(it) for it in moving)
        rest = [it for it in self.order if id(it) not in mid]
        if anchor is None:
            self.order = rest + moving if above else moving + rest
        else:
            idx = [i for i, it in enumerate(rest) if it is anchor]
            if not idx:
                self.order = rest + moving if above else moving + rest
            else:
                j = idx[0] + 1 if above else idx[0]
                self.order = rest[:j] + moving + rest[j:]
        for it in moving:
            self.ov.mark(self.bbox_of(it))

    def anchor_of(self, t, top):
        its = self.ids(t)
        if not its:
            return None
        return its[-1] if top else its[0]

    def tag_raise(self, t, above=None):
        moving = self.ids(t)
        a = None if above is None else self.anchor_of(above, True)
        if above is not None and a is None:
            return
        self.restack(moving, a, True)

    def tag_lower(self, t, below=None):
        moving = self.ids(t)
        b = None if below is None else self.anchor_of(below, False)
        if below is not None and b is None:
            return
        self.restack(moving, b, False)

    lift = tag_raise
    lower = tag_lower

    def bbox(self, *ts):
        x1 = y1 = 1e18
        x2 = y2 = -1e18
        hit = False
        for t in ts:
            for it in self.ids(t):
                b = self.bbox_of(it, True)
                if b is None:
                    continue
                hit = True
                x1, y1, x2, y2 = min(x1, b[0]), min(y1, b[1]), max(x2, b[2]), max(y2, b[3])
        if not hit:
            return None
        return (int(math.floor(x1)), int(math.floor(y1)), int(math.ceil(x2)), int(math.ceil(y2)))

    def opt_w(self, it):
        try:
            return float(it.o.get("width", 1) or 0)
        except ValueError:
            return 1.0

    def layout(self, it):
        if it.lay is not None:
            return it.lay
        ctx = PangoCairo.FontMap.get_default().create_context()
        lay = Pango.Layout.new(ctx)
        lay.set_font_description(self.ov.font(it.o.get("font")))
        lay.set_text(str(it.o.get("text", "")), -1)
        w = it.o.get("width")
        try:
            w = float(w) if w not in (None, "") else 0.0
        except ValueError:
            w = 0.0
        if w > 0:
            lay.set_width(int(w * Pango.SCALE))
            lay.set_wrap(Pango.WrapMode.WORD_CHAR)
        j = str(it.o.get("justify", "left"))
        lay.set_alignment({"center": Pango.Alignment.CENTER, "right": Pango.Alignment.RIGHT}.get(j, Pango.Alignment.LEFT))
        ink, log = lay.get_pixel_extents()
        tw, th = log.width, log.height
        if w > 0:
            tw = max(tw, 0)
        it.lay = (lay, tw, th, log.x)
        return it.lay

    def anchor_xy(self, x, y, w, h, a):
        a = str(a or "center")
        if a == "center":
            return x - w / 2, y - h / 2
        dx = 0 if "w" in a else -w if "e" in a else -w / 2
        dy = 0 if a.startswith("n") else -h if a.startswith("s") else -h / 2
        return x + dx, y + dy

    def surface(self, it):
        if it.surf is not None:
            return it.surf
        img = it.o.get("image")
        if img in (None, ""):
            return None
        name = str(img)
        s = self.img_cache.get(name)
        if s is None:
            s = to_surface(img, self.root)
            if s is None:
                return None
            if len(self.img_cache) > 4000:
                self.img_cache.clear()
            self.img_cache[name] = s
        it.surf = s
        return s

    def bbox_of(self, it, tight=False):
        if not tight and it.bb is not None:
            return it.bb
        c = it.c
        k = it.kind
        b = None
        if k == "text":
            if len(c) < 2:
                return None
            lay, tw, th, lx = self.layout(it)
            x, y = self.anchor_xy(c[0], c[1], tw, th, it.o.get("anchor"))
            b = (x, y, x + tw, y + th)
        elif k == "image":
            s = self.surface(it)
            if s is None or len(c) < 2:
                return None
            w, h = s.get_width(), s.get_height()
            x, y = self.anchor_xy(c[0], c[1], w, h, it.o.get("anchor"))
            b = (x, y, x + w, y + h)
        else:
            if len(c) < 2:
                return None
            xs = c[0::2]
            ys = c[1::2]
            w = self.opt_w(it)
            p = w / 2 + 1 if not tight else (w / 2 if k in ("line", "polygon") else 0)
            if k == "line" and str(it.o.get("capstyle", "butt")) != "butt":
                p += w / 2
            if k == "line" and it.o.get("arrow") not in (None, "", "none"):
                p += 8
            b = (min(xs) - p, min(ys) - p, max(xs) + p, max(ys) + p)
        if not tight:
            it.bb = b
        return b

    def alpha(self, it):
        s = it.o.get("stipple")
        if not s:
            return 1.0
        return STIP.get(str(s), 0.5)

    def set_col(self, cr, col, a):
        if str(col).lower() == KEY:
            cr.set_operator(cairo.OPERATOR_CLEAR)
            cr.set_source_rgba(0, 0, 0, 0)
            return
        r, g, b = self.ov.rgb(col)
        cr.set_source_rgba(r, g, b, a)

    def path_pts(self, cr, it, closed):
        c = it.c
        if len(c) < 4:
            return False
        smooth = it.o.get("smooth")
        sm = smooth not in (None, "", 0, "0", False, "false", "False")
        if sm and len(c) >= 6:
            if not closed and c[0] == c[-2] and c[1] == c[-1]:
                cmds = tk_bezier(c, True, [])
            else:
                cmds = tk_bezier(c, closed, [])
            for cm in cmds:
                if cm[0] == "M":
                    cr.move_to(*cm[1])
                elif cm[0] == "L":
                    cr.line_to(*cm[1])
                else:
                    cr.curve_to(cm[1][0], cm[1][1], cm[2][0], cm[2][1], cm[3][0], cm[3][1])
            if closed:
                cr.close_path()
            return True
        cr.move_to(c[0], c[1])
        for i in range(2, len(c) - 1, 2):
            cr.line_to(c[i], c[i + 1])
        if closed:
            cr.close_path()
        return True

    def stroke_style(self, cr, it, line):
        w = self.opt_w(it)
        cr.set_line_width(max(0.5, w))
        js = str(it.o.get("joinstyle", "round" if line else "round"))
        cr.set_line_join({"miter": cairo.LINE_JOIN_MITER, "bevel": cairo.LINE_JOIN_BEVEL}.get(js, cairo.LINE_JOIN_ROUND))
        cs = str(it.o.get("capstyle", "butt"))
        cr.set_line_cap({"round": cairo.LINE_CAP_ROUND, "projecting": cairo.LINE_CAP_SQUARE}.get(cs, cairo.LINE_CAP_BUTT))
        d = it.o.get("dash")
        if d not in (None, "", ()):
            try:
                ds = [float(x) for x in (d if isinstance(d, (list, tuple)) else tcl_list(d))]
                cr.set_dash([x * max(1.0, w) / 2 for x in ds])
            except Exception:
                pass

    def paint(self, cr, it):
        k = it.kind
        a = self.alpha(it)
        cr.save()
        try:
            if k == "polygon":
                fill = it.o.get("fill", "black")
                ol = it.o.get("outline", "")
                if not self.path_pts(cr, it, True):
                    return
                if fill not in ("", None):
                    self.set_col(cr, fill, a)
                    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
                    if ol not in ("", None) and self.opt_w(it) > 0:
                        cr.fill_preserve()
                    else:
                        cr.fill()
                    cr.set_operator(cairo.OPERATOR_OVER)
                if ol not in ("", None) and self.opt_w(it) > 0:
                    self.stroke_style(cr, it, False)
                    self.set_col(cr, ol, a)
                    cr.stroke()
            elif k == "line":
                fill = it.o.get("fill", "black")
                if fill in ("", None):
                    return
                if not self.path_pts(cr, it, False):
                    return
                self.stroke_style(cr, it, True)
                self.set_col(cr, fill, a)
                cr.stroke()
                arrow = it.o.get("arrow")
                if arrow not in (None, "", "none"):
                    self.arrows(cr, it, str(arrow))
            elif k in ("oval", "rectangle", "arc"):
                c = it.c
                if len(c) < 4:
                    return
                x1, y1, x2, y2 = min(c[0], c[2]), min(c[1], c[3]), max(c[0], c[2]), max(c[1], c[3])
                fill = it.o.get("fill", "")
                ol = it.o.get("outline", "black")
                w = self.opt_w(it)
                if k == "rectangle":
                    if ol not in ("", None) and w > 0:
                        cr.rectangle(x1 + w / 2, y1 + w / 2, max(0.0, x2 - x1 - w), max(0.0, y2 - y1 - w))
                    else:
                        cr.rectangle(x1, y1, x2 - x1, y2 - y1)
                elif k == "oval":
                    self.ellipse(cr, x1, y1, x2, y2, w if ol not in ("", None) else 0)
                else:
                    if not self.arc_path(cr, it, x1, y1, x2, y2):
                        return
                if fill not in ("", None) and not (k == "arc" and str(it.o.get("style", "pieslice")) == "arc"):
                    self.set_col(cr, fill, a)
                    cr.fill_preserve()
                    cr.set_operator(cairo.OPERATOR_OVER)
                if ol not in ("", None) and w > 0:
                    self.stroke_style(cr, it, False)
                    cr.set_line_join(cairo.LINE_JOIN_MITER)
                    self.set_col(cr, ol, a)
                    cr.stroke()
                cr.new_path()
            elif k == "text":
                if len(it.c) < 2:
                    return
                lay, tw, th, lx = self.layout(it)
                x, y = self.anchor_xy(it.c[0], it.c[1], tw, th, it.o.get("anchor"))
                self.set_col(cr, it.o.get("fill", "black") or "black", a)
                cr.move_to(x - lx, y)
                PangoCairo.update_layout(cr, lay)
                PangoCairo.show_layout(cr, lay)
            elif k == "image":
                s = self.surface(it)
                if s is None:
                    return
                x, y = self.anchor_xy(it.c[0], it.c[1], s.get_width(), s.get_height(), it.o.get("anchor"))
                cr.set_source_surface(s, round(x), round(y))
                if a < 1.0:
                    cr.paint_with_alpha(a)
                else:
                    cr.paint()
        finally:
            cr.restore()

    def ellipse(self, cr, x1, y1, x2, y2, w):
        rx = max(0.01, (x2 - x1 - w) / 2)
        ry = max(0.01, (y2 - y1 - w) / 2)
        cr.save()
        cr.translate((x1 + x2) / 2, (y1 + y2) / 2)
        cr.scale(rx, ry)
        cr.arc(0, 0, 1, 0, 2 * math.pi)
        cr.restore()

    def arc_path(self, cr, it, x1, y1, x2, y2):
        try:
            st = float(it.o.get("start", 0))
            ex = float(it.o.get("extent", 90))
        except ValueError:
            return False
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        rx, ry = max(0.01, (x2 - x1) / 2), max(0.01, (y2 - y1) / 2)
        style = str(it.o.get("style", "pieslice"))
        a0 = -math.radians(st)
        a1 = -math.radians(st + ex)
        cr.save()
        cr.translate(cx, cy)
        cr.scale(rx, ry)
        if style == "pieslice":
            cr.move_to(0, 0)
        if ex >= 0:
            cr.arc_negative(0, 0, 1, a0, a1)
        else:
            cr.arc(0, 0, 1, a0, a1)
        if style in ("pieslice", "chord"):
            cr.close_path()
        cr.restore()
        return True

    def arrows(self, cr, it, which):
        c = it.c
        w = self.opt_w(it)
        L = 8 + w * 1.5
        ends = []
        if which in ("last", "both") and len(c) >= 4:
            ends.append((c[-4], c[-3], c[-2], c[-1]))
        if which in ("first", "both") and len(c) >= 4:
            ends.append((c[2], c[3], c[0], c[1]))
        for ax, ay, bx, by in ends:
            ang = math.atan2(by - ay, bx - ax)
            cr.move_to(bx, by)
            cr.line_to(bx - L * math.cos(ang - 0.4), by - L * math.sin(ang - 0.4))
            cr.line_to(bx - L * math.cos(ang + 0.4), by - L * math.sin(ang + 0.4))
            cr.close_path()
            cr.fill()

    def hit(self, it, x, y):
        b = self.bbox_of(it)
        if b is None or x < b[0] or x > b[2] or y < b[1] or y > b[3]:
            return False
        k = it.kind
        c = it.c
        if k == "polygon" and len(c) >= 6:
            if it.o.get("fill", "black") in ("", None) or str(it.o.get("fill")).lower() == KEY:
                return False
            inside = False
            n = len(c) // 2
            j = n - 1
            for i in range(n):
                xi, yi, xj, yj = c[2 * i], c[2 * i + 1], c[2 * j], c[2 * j + 1]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
                    inside = not inside
                j = i
            if inside:
                return True
            return self.near_line(c + c[:2], x, y, self.opt_w(it) / 2 + 1) if it.o.get("outline") not in (None, "") else False
        if k == "line":
            return self.near_line(c, x, y, self.opt_w(it) / 2 + 2)
        if k == "oval" and len(c) >= 4:
            if it.o.get("fill", "") in ("", None) or str(it.o.get("fill")).lower() == KEY:
                return False
            cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
            rx, ry = abs(c[2] - c[0]) / 2 + 1, abs(c[3] - c[1]) / 2 + 1
            return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0
        if k in ("rectangle", "arc"):
            f = it.o.get("fill", "")
            if f in ("", None) or str(f).lower() == KEY:
                return False
        return True

    def near_line(self, c, x, y, r):
        for i in range(0, len(c) - 3, 2):
            ax, ay, bx, by = c[i], c[i + 1], c[i + 2], c[i + 3]
            dx, dy = bx - ax, by - ay
            L = dx * dx + dy * dy
            t = 0.0 if L == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L))
            px, py = ax + t * dx, ay + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                return True
        return False

    def top_at(self, x, y):
        for it in reversed(self.order):
            if it.o.get("state") == "hidden":
                continue
            if self.hit(it, x, y):
                return it
        return None

    def bind(self, seq, fn=None, add=None):
        k = SEQ.get(seq)
        if k is None:
            return ""
        if fn is None:
            return "1" if self.binds.get(k) else ""
        if add:
            self.binds.setdefault(k, []).append(fn)
        else:
            self.binds[k] = [fn]
        if k == "kd":
            self.ov.set_kb("exclusive")
        return str(id(fn))

    def unbind(self, seq, funcid=None):
        k = SEQ.get(seq)
        if k is None:
            return
        self.binds.pop(k, None)
        if k == "kd":
            self.ov.set_kb("none")

    def tag_bind(self, tag, seq, fn=None, add=None):
        k = SEQ.get(seq)
        if k is None:
            return ""
        d = self.tbinds.setdefault(str(tag), {})
        if fn is None:
            return "1" if d.get(k) else ""
        if add:
            d.setdefault(k, []).append(fn)
        else:
            d[k] = [fn]
        return str(id(fn))

    def tag_unbind(self, tag, seq, funcid=None):
        k = SEQ.get(seq)
        d = self.tbinds.get(str(tag))
        if d and k:
            d.pop(k, None)

    def call(self, fns, e):
        for fn in list(fns or ()):
            try:
                if fn(e) == "break":
                    return "break"
            except Exception:
                try:
                    self.root.report_callback_exception(*sys.exc_info())
                except Exception:
                    pass
        return None

    def dispatch(self, k, e, press):
        cur = None
        if press:
            cur = self.top_at(e.x, e.y)
            self.grab = cur
        elif k in ("m1", "r1"):
            cur = self.grab
        if cur is not None and cur.id in self.items:
            if k == "d1":
                done = False
                for t in cur.tags:
                    fns = self.tbinds.get(t, {}).get("d1")
                    if fns:
                        done = True
                        self.call(fns, e)
                if not done:
                    for t in cur.tags:
                        self.call(self.tbinds.get(t, {}).get("p1"), e)
            else:
                for t in ("all",) + tuple(cur.tags) + (str(cur.id),):
                    fns = self.tbinds.get(t, {}).get(k)
                    if fns:
                        self.call(fns, e)
        self.call(self.binds.get(k), e)
        if k == "r1":
            self.grab = None

    def run_batch(self, batch):
        for line in batch:
            if isinstance(line, tuple):
                self.run_tuple(line)
            else:
                for sub in str(line).split("\n"):
                    if sub.strip():
                        self.run_line(sub)

    def parse_opts(self, toks):
        o = {}
        i = 0
        while i + 1 < len(toks):
            k = toks[i]
            if k.startswith("-"):
                o[k[1:]] = unbrace(toks[i + 1])
            i += 2
        return o

    def extra(self, s):
        o = self.opt_cache.get(s)
        if o is None:
            o = self.parse_opts(TOKEN.findall(s))
            self.opt_cache[s] = o
        return o

    def run_tuple(self, t):
        kind, pts, fill, outline, tag, width, extra = t
        o = {"fill": fill or "", "outline": outline or ""}
        if kind == "polygon" and fill and fill == outline and not width and not extra and str(fill).lower() != KEY:
            o["_face"] = self.ov.rgb(fill)
        if width:
            o["width"] = width
        if extra:
            o.update(self.extra(extra))
        self.seq += 1
        it = Item(self.seq, kind, pts, o, (tag,) if " " not in tag else tuple(tag.split()))
        self.items[it.id] = it
        self.order.append(it)
        self.ov.mark(self.bbox_of(it))

    def run_line(self, line):
        toks = TOKEN.findall(line)
        if len(toks) < 2:
            return
        op = toks[1]
        if op == "delete":
            self.delete(*[unbrace(t) for t in toks[2:]])
            return
        if op in ("raise", "lower"):
            fn = self.tag_raise if op == "raise" else self.tag_lower
            fn(unbrace(toks[2]), *(unbrace(t) for t in toks[3:4]))
            return
        if op == "create" and len(toks) >= 3:
            kind = toks[2]
            j = 3
            pts = []
            while j < len(toks):
                t = toks[j]
                if t.startswith("-") and len(t) > 1 and not (t[1].isdigit() or t[1] == "."):
                    break
                if t.startswith("{"):
                    pts.extend(float(v) for v in unbrace(t).split())
                else:
                    pts.append(float(t))
                j += 1
            o = self.parse_opts(toks[j:])
            tags = o.pop("tags", "")
            self.seq += 1
            it = Item(self.seq, kind, pts, o, tuple(tags.split()) if tags else ())
            self.items[it.id] = it
            self.order.append(it)
            self.ov.mark(self.bbox_of(it))
            return
        if op == "coords":
            self.coords(unbrace(toks[2]), *[float(v) for t in toks[3:] for v in unbrace(t).split()])
            return
        if op in ("itemconfigure", "itemconfig"):
            self.itemconfigure(unbrace(toks[2]), **self.parse_opts(toks[3:]))
            return
        if op == "move":
            self.move(unbrace(toks[2]), float(toks[3]), float(toks[4]))


def pil_surface(im):
    from PIL import Image
    im = im.convert("RGBA")
    w, h = im.size
    r, g, b, a = im.convert("RGBa").split()
    data = Image.merge("RGBA", (b, g, r, a)).tobytes()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    stride = s.get_stride()
    buf = s.get_data()
    if stride == w * 4:
        buf[:] = data
    else:
        for y in range(h):
            buf[y * stride:y * stride + w * 4] = data[y * w * 4:(y + 1) * w * 4]
    s.mark_dirty()
    return s


def to_surface(img, root):
    pil = getattr(img, "_pil", None)
    try:
        if pil is not None:
            return pil_surface(pil)
        from PIL import Image
        data = root.tk.call(str(img), "data", "-format", "png")
        if isinstance(data, str):
            raw = base64.b64decode(data)
        else:
            raw = bytes(data)
        return pil_surface(Image.open(io.BytesIO(raw)))
    except Exception:
        return None
