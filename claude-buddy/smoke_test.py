import faulthandler
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
import time
import traceback

faulthandler.dump_traceback_later(1200, exit=True)
T0 = time.time()

os.environ["CBUDDY_DIR"] = tempfile.mkdtemp()

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
name = sys.argv[1] if len(sys.argv) > 1 else "claude_buddy.pyw"
dad = "dad" in name
loader = importlib.machinery.SourceFileLoader("buddy_app", os.path.join(here, name))
spec = importlib.util.spec_from_loader("buddy_app", loader)
cb = importlib.util.module_from_spec(spec)
loader.exec_module(cb)

errors = []
if dad:
    cb.JIGGLE_IDLE = 1e9
b = cb.Buddy()
b.helper.on = False


def report(*exc):
    errors.append("".join(traceback.format_exception(*exc)))


b.root.report_callback_exception = report
FREE = cb.FREE
DT = 0.05
seen = set()
phases = set()
fails = []


def free():
    return b.state in FREE


def note():
    seen.add(b.state)
    if b.state == "play":
        kinds.add(b.kw.get("kind"))
    if dad and b.away_home():
        areas.add(b.area)
    if b.state == "breakfast":
        phases.add(b.kw.get("ph"))


real_update = b.update


def watched_update(dt):
    note()
    real_update(dt)
    note()


b.update = watched_update


def pump():
    import _tkinter
    t = time.perf_counter()
    for _ in range(400):
        if not b.root.tk.dooneevent(_tkinter.DONT_WAIT) or time.perf_counter() - t > 0.5:
            break


def step():
    while not b.inbox.empty():
        b.menu_cmd(b.inbox.get_nowait())
    b.update(DT)
    b.build()
    b.render()
    pump()
    note()


def run(steps):
    for kind, arg, *rest in steps:
        print("%7.1fs %s %s" % (time.time() - T0, kind, rest[-1] if rest else getattr(arg, "__name__", arg)), flush=True)
        if kind == "do":
            b.menu_cmd(arg)
            step()
        elif kind == "call":
            arg()
            step()
        elif kind == "sleep":
            for _ in range(int(arg / DT)):
                step()
        elif kind == "wait":
            limit = rest[0]
            n = 0
            while not arg():
                step()
                n += 1
                if n * DT > limit:
                    fails.append("timed out waiting (%s) in state %s ph %s" % (rest[1] if len(rest) > 1 else "?", b.state, b.kw.get("ph")))
                    break


def delete_note():
    b.note_at = lambda: b.notes[0] if b.notes else None
    b.on_note_double(None)


areas = set()
kinds = set()
EX = [n for _, n in cb.EX_MENU] + ["stretch", "scratch", "tap"]


def kick_ball():
    h = b.ex_hit
    if h:
        b.on_press(type("E", (), {"x": h[1], "y": h[2], "x_root": h[1], "y_root": h[2]})())


race_info = {}


def drive_race():
    r = b.kw.get("race")
    if r is None:
        fails.append("race did not start")
        return
    race_info["on_desktop"] = r.host["cv"] is b.cv
    E = lambda k: type("E", (), {"keysym": k})()
    r.host["poll"] = None
    r.polling = False
    r.unfocused = False
    r.auto = True
    r.kdown(E("t"))
    r.kup(E("t"))
    race_info["endless"] = r.target is None
    r.kdown(E("t"))
    r.kup(E("t"))
    race_info["one_more"] = r.target == 2
    r.target = 3
    n = 0
    while r.phase != "done" and n < 12000:
        r.update(1 / 30)
        n += 1
        if n % 20 == 0:
            r.draw()
            step()
    race_info["finished"] = r.phase == "done" and r.player.laps == 3
    race_info["solo"] = r.solo == bool(getattr(b, "EX_DAD", False)) and len(r.cars) == (1 if r.solo else 2)
    print("%7.1fs race done after %d updates" % (time.time() - T0, n), flush=True)
    for _ in range(40):
        r.update(1 / 30)
    r.draw()
    step()
    old = r.track
    r.kdown(E("r"))
    r.kup(E("r"))
    t_end = time.time() + 90
    while time.time() < t_end:
        step()
        r.update(1 / 30)
        if r.loaded():
            break
    race_info["new_track"] = r.track is not old and r.phase == "count"
    print("%7.1fs new track %s %s %s" % (time.time() - T0, r.track is not old, r.phase, r.loaded()), flush=True)
    for _ in range(10):
        step()
    r.kdown(E("escape"))
    race_info["closed"] = not r.alive()


def race_ready():
    return b.state == "play" and b.kw.get("kind") == "race" and b.kw.get("ph") == "race"


def ex_plan():
    out = []
    for n in EX:
        out.append(("do", "ex:" + n))
        if n == "ball":
            out.append(("sleep", 1.0))
            out.append(("call", kick_ball))
        if n == "race":
            out.append(("wait", race_ready, 60, "race unrolled"))
            out.append(("call", drive_race))
        out.append(("wait", free, 90, "play " + n))
    return out


def fake_second_monitor():
    W, H, mx, my = b.W, b.H, b.mx, b.my
    cb.dadsys.monitor_rect_at = lambda x, y: (mx + W, my, mx + 2 * W, my + H) if x >= mx + W else (mx, my, mx + W, my + H)
    b.cursor = lambda: (1.5 * W, 0.5 * H)


def start_jiggle():
    fake_second_monitor()
    b.set_state("jiggle")


def start_come():
    fake_second_monitor()
    b.menu_cmd("come")


def force_wake():
    if b.state == "sleep":
        b.nap_for = 0.5


if dad:
    plan = [
        ("wait", free, 40, "enter"),
        ("do", "breakfast"),
        ("wait", free, 400, "breakfast"),
        ("do", "bed"),
        ("wait", lambda: b.state == "sleep" and b.kw.get("in_bed"), 120, "nap"),
        ("call", force_wake),
        ("wait", free, 600, "wake and breakfast"),
        ("do", "couch"),
        ("wait", lambda: b.state == "watch", 120, "couch"),
        ("call", lambda: setattr(b, "couch_until", 0.0)),
        ("wait", free, 120, "couch away"),
        ("do", "juggle"),
        ("wait", free, 60, "juggle"),
        ("do", "read"),
        ("call", lambda: b.kw.__setitem__("len", 9.0)),
        ("wait", free, 60, "read"),
        ("do", "fetch"),
        ("wait", free, 90, "fetch"),
        ("call", delete_note),
        ("wait", free, 20, "sad"),
        ("do", "drink"),
        ("wait", free, 90, "drink"),
        ("do", "audiofix"),
        ("wait", free, 90, "audiofix"),
        ("do", "pc_off"),
        ("sleep", 2.0),
        ("call", b.on_cancel),
        ("wait", free, 30, "pc_off cancel"),        ("call", start_jiggle),
        ("wait", lambda: b.state == "idle" and not b.away_home(), 90, "jiggle"),
        ("call", start_come),
        ("wait", lambda: b.state == "idle" and not b.away_home(), 90, "come and go home"),
    ] + ex_plan()
else:
    plan = [
        ("wait", free, 40, "enter"),
        ("do", "dance"),
        ("sleep", 3.0),
        ("do", "drink"),
        ("sleep", 2.0),
        ("do", "come"),
        ("sleep", 2.0),
        ("do", "pc_off"),
        ("sleep", 2.5),
        ("call", b.on_cancel),
        ("sleep", 2.5),
        ("do", "pc_restart"),
        ("sleep", 1.5),
        ("call", b.on_cancel),
        ("sleep", 1.5),
        ("do", "bed"),
        ("sleep", 3.0),
        ("do", "wave"),
        ("sleep", 3.0),
    ] + ex_plan()

try:
    run(plan)
except Exception:
    errors.append(traceback.format_exc())


def mem_mb():
    if cb.WIN:
        import ctypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", ctypes.c_uint32), ("PageFaultCount", ctypes.c_uint32)] + [(n, ctypes.c_size_t) for n in ("Peak", "WorkingSet", "QPeak", "QPaged", "QNPeak", "QNPaged", "PagefileUsage", "PeakPagefileUsage")]

        pmc = PMC()
        pmc.cb = ctypes.sizeof(PMC)
        ctypes.windll.kernel32.GetCurrentProcess.restype = ctypes.c_void_p
        ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]
        ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb)
        return pmc.Peak / 1048576.0
    try:
        with open("/proc/self/status") as f:
            for line in f:
                if line.startswith("VmHWM:"):
                    return int(line.split()[1]) / 1024.0
    except OSError:
        pass
    return 0.0


checks = []
for f in fails:
    checks.append((f, False))
checks.append(("tray icon started", b.tray is not None or not cb.WIN))
if os.environ.get("BUDDY_REQUIRE_WL"):
    checks.append(("wayland overlay", bool(getattr(cb, "WL", False)) and b.cv.find_all() is not None))
for n in EX:
    checks.append(("play " + n, n in kinds))
checks.append(("play props cleared", not b.ex_w))
checks.append(("race packed up", b.ex_race is None and not b.cv.find_withtag("race") and not [i for i in b.cv.find_all() if any(t.startswith("race") for t in b.cv.gettags(i))]))
for key in ("on_desktop", "endless", "one_more", "finished", "solo", "new_track", "closed"):
    checks.append(("race " + key, bool(race_info.get(key))))
art = cb.buddy_extras.ART
checks.append(("art saved", {i["kind"] for i in art.items()} >= {"paint", "clay", "origami"}))
checks.append(("md written", os.path.exists(art.md_path(cb.APP_LABEL))))
checks.append(("md restores", art.restore(cb.APP_LABEL).get("autostart") == b.store.get("autostart")))
b.menu_cmd("collection")
pump()
checks.append(("collection opens", b.ex_coll is not None and b.ex_coll.alive()))
for kind in ("paint", "clay", "origami"):
    b.ex_coll.show(kind)
    its = [i for i in art.items() if i["kind"] == kind]
    if its:
        b.ex_coll.open(its[0])
    pump()
b.ex_coll.close()
checks.append(("pc_off ran", "pc_off" in seen and "pc_off_cancel" in seen))
if dad:
    for st in ("breakfast", "nap_go", "nap_wake", "bed_away", "watch", "juggle", "read", "sad", "drink_sip", "audiofix"):
        checks.append(("state " + st, st in seen))
    for ph in ("push", "egg", "bacon", "flip", "plate", "eat", "scrub", "gone"):
        checks.append(("breakfast " + ph, ph in phases))
    checks.append(("crossed to other monitor", any(r[2] > b.W for r in areas)))
    checks.append(("back home", not b.away_home() and 0 <= b.x <= b.W))
    for st in ("jiggle", "go_home", "come"):
        checks.append(("state " + st, st in seen))
    b.jig_at, b.jig_base = cb.time.time() - 10.0, 300.0
    checks.append(("idle survives own nudge", b.real_idle(10.0) > 300.0))
    checks.append(("idle resets on real input", b.real_idle(1.0) == 1.0))
    checks.append(("props cleared", b.stove is None and b.plate is None and b.tub is None))
    checks.append(("bed hidden", not b.bed_out))
    b.sys.snap = dict(b.sys.snap, meeting=True)
    b.update_quiet()
    checks.append(("quiet blocks chatter", not b.say("test", prio=0) and not b.say("test", prio=1)))
    b.sys.snap = dict(b.sys.snap, meeting=False)
    b.update_quiet()
    b.quiet = False
    b.speech = "Hello there, this is a long line to say."
    b.spoke = True
    b.sp_t = 0.1
    b.sp_talk = 3.0
    b.mic.last_talk = __import__("time").time()
    b.update_quiet()
    checks.append(("stops mid sentence", b.speech is None and b.shh is not None))
    checks.append(("talk gap", b.loud_at <= b.t))
else:
    checks.append(("restart ran", "pc_restart" in seen))
mb = mem_mb()
print("peak memory MB: %.1f" % mb)
checks.append(("memory under 300 MB", mb < 300))
if cb.WIN:
    import winreg
    key = getattr(cb, "AUTOSTART_NAME", "ClaudeBuddy")
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, cb.RUN_KEY) as k:
            val = winreg.QueryValueEx(k, key)[0]
        checks.append(("autostart set", "--startup" in val))
    except OSError as e:
        print("autostart read failed:", e)
        checks.append(("autostart set", False))
    cb.set_autostart(False)
b.alive = False
try:
    b.sys.alive = False
    b.mic.alive = False
except AttributeError:
    pass
b.helper.close()
b.stop_tray()
try:
    b.root.destroy()
except Exception:
    pass
print("states:", sorted(seen))
for n, ok in checks:
    print(("PASS " if ok else "FAIL ") + n)
for e in errors:
    print("::error::" + e.replace("\n", "%0A"))
sys.exit(1 if errors or not all(ok for _, ok in checks) else 0)
