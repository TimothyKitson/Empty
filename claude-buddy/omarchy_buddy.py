import os
import runpy
import sys

here = os.path.dirname(os.path.abspath(__file__))
cfg = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
os.environ.setdefault("BUDDY_LABEL", "Omarchy Buddy")
os.environ.setdefault("BUDDY_APP_ID", "omarchy-buddy")
os.environ.setdefault("BUDDY_DIR", os.path.join(cfg, "omarchy-buddy"))
os.environ.setdefault("BUDDY_LINUX_APP", "1")
os.environ.setdefault("BUDDY_LAUNCH", os.path.join(os.path.expanduser("~/.local/bin"), "omarchy-buddy"))
os.environ.setdefault("CBUDDY_DIR", os.path.join(os.path.expanduser("~"), "Documents", "cBuddy"))
if not os.environ.get("WAYLAND_DISPLAY") and not os.environ.get("DISPLAY"):
    sys.stderr.write("Omarchy Buddy needs a graphical session.\n")
    sys.exit(1)
sys.path.insert(0, here)
if os.environ.get("WAYLAND_DISPLAY"):
    import buddy_wl
    if not buddy_wl.available():
        msg = "Omarchy Buddy needs GTK 3, PyGObject and gtk-layer-shell. Run the install script again to add them."
        sys.stderr.write(msg + "\n")
        try:
            import subprocess
            subprocess.Popen(["notify-send", "Omarchy Buddy", msg])
        except Exception:
            pass
        sys.exit(1)
runpy.run_path(os.path.join(here, "claude_buddy_dad.pyw"), run_name="__main__")
