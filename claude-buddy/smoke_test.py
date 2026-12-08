import importlib.machinery
import importlib.util
import os
import sys
import time
import traceback

here = os.path.dirname(os.path.abspath(__file__))
loader = importlib.machinery.SourceFileLoader("claude_buddy", os.path.join(here, "claude_buddy.pyw"))
spec = importlib.util.spec_from_loader("claude_buddy", loader)
cb = importlib.util.module_from_spec(spec)
loader.exec_module(cb)

errors = []
b = cb.Buddy()
b.helper.on = False


def report(*exc):
    errors.append("".join(traceback.format_exception(*exc)))


b.root.report_callback_exception = report
plan = [
    (3.0, lambda: b.menu_cmd("dance")),
    (6.0, lambda: b.menu_cmd("drink")),
    (8.0, lambda: b.menu_cmd("come")),
    (10.0, lambda: b.menu_cmd("pc_off")),
    (12.5, lambda: b.on_cancel()),
    (15.0, lambda: b.menu_cmd("pc_restart")),
    (16.5, lambda: b.on_cancel()),
    (18.0, lambda: b.menu_cmd("bed")),
    (21.0, lambda: b.menu_cmd("wave")),
]
t0 = time.perf_counter()
seen = set()


tray_seen = []


def drive():
    now = time.perf_counter() - t0
    seen.add(b.state)
    if b.tray is not None and getattr(b.tray, "visible", False):
        tray_seen.append(now)
    while plan and plan[0][0] <= now:
        plan.pop(0)[1]()
    if now > 24:
        b.alive = False
        b.root.after(300, b.root.destroy)
        return
    b.root.after(50, drive)


b.root.after(50, drive)
b.run()

checks = []
checks.append(("tray icon started", bool(tray_seen) or not cb.WIN))
checks.append(("pc_off ran", "pc_off" in seen and "pc_off_cancel" in seen))
checks.append(("restart ran", "pc_restart" in seen))
if cb.WIN:
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, cb.RUN_KEY) as k:
            val = winreg.QueryValueEx(k, "ClaudeBuddy")[0]
        checks.append(("autostart set", "--startup" in val))
    except OSError as e:
        print("autostart read failed:", e)
        checks.append(("autostart set", False))
    cb.set_autostart(False)
print("states:", sorted(seen))
for name, ok in checks:
    print(("PASS " if ok else "FAIL ") + name)
for e in errors:
    print("::error::" + e.replace("\n", "%0A"))
sys.exit(1 if errors or not all(ok for _, ok in checks) else 0)
