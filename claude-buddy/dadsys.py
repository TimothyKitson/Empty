import array
import ctypes
import json
import math
import os
import queue
import subprocess
import sys
import threading
import time

WIN = sys.platform == "win32"

TALK_DB = -30.0
TALK_DB_SELF = -20.0
TALK_ABOVE_FLOOR = 10.0
TALK_MIN_SECONDS = 1.2

if WIN:
    import winreg


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class MONITORINFOEXW(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint32), ("rcMonitor", RECT), ("rcWork", RECT), ("dwFlags", ctypes.c_uint32), ("szDevice", ctypes.c_wchar * 32)]


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


def internal_displays():
    out = set()
    try:
        u = ctypes.windll.user32
        npath, nmode = ctypes.c_uint32(), ctypes.c_uint32()
        if u.GetDisplayConfigBufferSizes(2, ctypes.byref(npath), ctypes.byref(nmode)) != 0:
            return out
        paths = (ctypes.c_ubyte * (72 * npath.value))()
        modes = (ctypes.c_ubyte * (64 * nmode.value))()
        if u.QueryDisplayConfig(2, ctypes.byref(npath), paths, ctypes.byref(nmode), modes, None) != 0:
            return out
        for i in range(npath.value):
            base = 72 * i
            tech = ctypes.c_uint32.from_buffer(paths, base + 36).value
            if tech not in (0x80000000, 6, 11, 13):
                continue
            req = (ctypes.c_ubyte * 84)()
            ctypes.c_uint32.from_buffer(req, 0).value = 1
            ctypes.c_uint32.from_buffer(req, 4).value = 84
            ctypes.memmove(ctypes.addressof(req) + 8, ctypes.addressof(paths) + base, 8)
            ctypes.c_uint32.from_buffer(req, 16).value = ctypes.c_uint32.from_buffer(paths, base + 8).value
            if u.DisplayConfigGetDeviceInfo(req) == 0:
                out.add(ctypes.wstring_at(ctypes.addressof(req) + 20, 32).upper())
    except Exception:
        pass
    return out


def pick_monitor():
    if not WIN:
        return None
    try:
        u = ctypes.windll.user32
        mons = []
        proto = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(RECT), ctypes.c_ssize_t)

        def cb(h, dc, rc, lp):
            mi = MONITORINFOEXW()
            mi.cbSize = ctypes.sizeof(MONITORINFOEXW)
            if u.GetMonitorInfoW(ctypes.c_void_p(h), ctypes.byref(mi)):
                mons.append((h, mi))
            return 1

        u.EnumDisplayMonitors(None, None, proto(cb), 0)
        if not mons:
            return None
        inside = internal_displays()
        chosen = None
        for h, mi in mons:
            if mi.szDevice.upper() in inside:
                chosen = (h, mi, True)
                break
        if chosen is None and len(mons) > 1:
            for h, mi in mons:
                if not mi.dwFlags & 1:
                    chosen = (h, mi, False)
                    break
        if chosen is None:
            for h, mi in mons:
                if mi.dwFlags & 1:
                    chosen = (h, mi, False)
                    break
        if chosen is None:
            chosen = (mons[0][0], mons[0][1], False)
        h, mi, internal = chosen
        dpi = 96
        try:
            dx, dy = ctypes.c_uint(), ctypes.c_uint()
            if ctypes.windll.shcore.GetDpiForMonitor(ctypes.c_void_p(h), 0, ctypes.byref(dx), ctypes.byref(dy)) == 0:
                dpi = dx.value
        except Exception:
            pass
        w = mi.rcWork
        return {"left": w.left, "top": w.top, "right": w.right, "bottom": w.bottom, "dpi": dpi, "internal": internal, "count": len(mons)}
    except Exception:
        return None


def idle_seconds():
    if not WIN:
        return 0.0
    try:
        li = LASTINPUTINFO()
        li.cbSize = ctypes.sizeof(LASTINPUTINFO)
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(li))
        now = ctypes.windll.kernel32.GetTickCount() & 0xFFFFFFFF
        return ((now - li.dwTime) & 0xFFFFFFFF) / 1000.0
    except Exception:
        return 0.0


def exclude_from_capture(hwnd):
    if not WIN or not hwnd:
        return False
    try:
        u = ctypes.windll.user32
        u.SetWindowDisplayAffinity.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        return bool(u.SetWindowDisplayAffinity(hwnd, 0x11))
    except Exception:
        return False


def press_keys(*vks):
    if not WIN:
        return
    u = ctypes.windll.user32
    for vk in vks:
        u.keybd_event(vk, 0, 0, 0)
    for vk in reversed(vks):
        u.keybd_event(vk, 0, 2, 0)


def cursor_pos():
    p = POINT()
    if WIN:
        ctypes.windll.user32.GetCursorPos(ctypes.byref(p))
    return p.x, p.y


def move_cursor(x, y):
    if WIN:
        ctypes.windll.user32.SetCursorPos(int(x), int(y))


def mouse_button(down):
    if WIN:
        ctypes.windll.user32.mouse_event(0x0002 if down else 0x0004, 0, 0, 0, 0)


def hypr_windows():
    try:
        import buddy_wl
        return [(str(c.get("title") or ""), str(c.get("class") or "")) for c in buddy_wl.hypr_json("clients") or []]
    except Exception:
        return []


def window_list():
    out = []
    if not WIN:
        return hypr_windows()
    u = ctypes.windll.user32
    proto = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t)
    buf = ctypes.create_unicode_buffer(512)
    cls = ctypes.create_unicode_buffer(256)

    def cb(h, lp):
        if u.IsWindowVisible(ctypes.c_void_p(h)):
            u.GetWindowTextW(ctypes.c_void_p(h), buf, 512)
            u.GetClassNameW(ctypes.c_void_p(h), cls, 256)
            if buf.value or cls.value:
                out.append((buf.value, cls.value))
        return 1

    u.EnumWindows(proto(cb), 0)
    return out


MEETING_CLASSES = ("ZPContentViewWndClass", "ConfMultiTabContentWndClass", "ZPFloatVideoWndClass")


def meeting_window():
    for title, cls in window_list():
        tl = title.lower()
        if cls in MEETING_CLASSES:
            return True
        if cls.lower() == "zoom" and tl in ("meeting", "zoom meeting", "zoom webinar", "zoom"):
            return True
        if tl.startswith("zoom meeting") or tl.startswith("zoom webinar"):
            return True
        if tl.startswith("meet - ") or tl.startswith("meet – "):
            return True
        if "microsoft teams" in tl:
            first = tl.split("|")[0].strip()
            if first.startswith("meeting with") or first.startswith("call with") or first.startswith("meeting in") or first in ("meeting", "call", "meeting compact view", "call compact view"):
                return True
        if "webex" in tl and "meeting" in tl:
            return True
        if "slack" in tl and "huddle" in tl:
            return True
    return False


MIC_KEY = r"Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\microphone"


LNX_SKIP = ("omarchy-buddy", "pavucontrol", "pwvucontrol", "easyeffects", "cava", "wiremix", "peak detect")


def run_json(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=4)
        return json.loads(r.stdout.decode("utf-8", "ignore") or "null")
    except Exception:
        return None


def pw_streams():
    out = []
    data = run_json(["pw-dump"])
    if isinstance(data, list):
        for o in data:
            if not isinstance(o, dict) or o.get("type") != "PipeWire:Interface:Node":
                continue
            info = o.get("info") or {}
            p = info.get("props") or {}
            if p.get("media.class") == "Stream/Input/Audio":
                out.append((info.get("state"), p))
        return out
    data = run_json(["pactl", "-f", "json", "list", "source-outputs"])
    if isinstance(data, list):
        for o in data:
            if isinstance(o, dict):
                out.append(("suspended" if o.get("corked") else "running", o.get("properties") or {}))
    return out


def mic_busy_linux(skip):
    for state, p in pw_streams():
        if state != "running":
            continue
        if str(p.get("stream.capture.sink", "")).lower() == "true":
            continue
        if str(p.get("target.object", "")).endswith(".monitor") or str(p.get("device.class", "")) == "monitor":
            continue
        names = " ".join(str(p.get(k, "")) for k in ("application.name", "application.process.binary", "node.name", "media.name")).lower()
        if any(x and x in names for x in tuple(skip) + LNX_SKIP):
            continue
        return True
    return False


def mic_busy(skip):
    if not WIN:
        return mic_busy_linux(skip)

    def busy(path):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as k:
                i = 0
                while True:
                    try:
                        name = winreg.EnumKey(k, i)
                    except OSError:
                        return False
                    i += 1
                    sub = path + "\\" + name
                    if name == "NonPackaged":
                        if busy(sub):
                            return True
                        continue
                    low = name.lower()
                    if any(s in low for s in skip):
                        continue
                    try:
                        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub) as kk:
                            stop = winreg.QueryValueEx(kk, "LastUsedTimeStop")[0]
                            start = winreg.QueryValueEx(kk, "LastUsedTimeStart")[0]
                        if stop == 0 and start > 0:
                            return True
                    except OSError:
                        pass
        except OSError:
            return False

    return busy(MIC_KEY)


class GUID(ctypes.Structure):
    _fields_ = [("d1", ctypes.c_uint32), ("d2", ctypes.c_uint16), ("d3", ctypes.c_uint16), ("d4", ctypes.c_ubyte * 8)]


class PROPERTYKEY(ctypes.Structure):
    _fields_ = [("fmtid", GUID), ("pid", ctypes.c_uint32)]


def guid(s):
    g = GUID()
    ctypes.windll.ole32.CLSIDFromString(ctypes.c_wchar_p(s), ctypes.byref(g))
    return g


def pkey(s, pid):
    k = PROPERTYKEY()
    k.fmtid = guid(s)
    k.pid = pid
    return k


def com_call(obj, idx, argtypes, *args):
    vt = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *argtypes)(vt[idx])
    hr = fn(obj, *args)
    if hr < 0:
        raise OSError(hr)
    return hr


def com_release(obj):
    if obj and obj.value:
        try:
            com_call(obj, 2, ())
        except OSError:
            pass


CLSID_ENUM = "{BCDE0395-E52F-467C-8E3D-C4579291692E}"
IID_ENUM = "{A95664D2-9614-4F35-A746-DE8DB63617E6}"
IID_VOL = "{5CDF2C82-841E-4546-9722-0CF74078229A}"
CLSID_POLICY = "{870AF99C-171D-4F9E-AF0D-E63DF40C2BC9}"
IID_POLICY = "{F8679F50-850A-41CF-9C72-430F290290C8}"
VP = ctypes.c_void_p


class Audio:
    def __init__(self):
        ole = ctypes.windll.ole32
        self.ole = ole
        self.k_name = pkey("{A45C254E-DF1C-4EFD-8020-67D146A850E0}", 14)
        self.k_enum = pkey("{A45C254E-DF1C-4EFD-8020-67D146A850E0}", 24)
        self.k_form = pkey("{1DA5D803-D492-4EDD-8C23-E0C0FFEE7F0E}", 0)
        self.iid_vol = guid(IID_VOL)
        self.en = VP()
        hr = ole.CoCreateInstance(ctypes.byref(guid(CLSID_ENUM)), None, 0x17, ctypes.byref(guid(IID_ENUM)), ctypes.byref(self.en))
        if hr < 0 or not self.en.value:
            raise OSError(hr)

    def prop(self, store, key):
        pv = (ctypes.c_ubyte * 32)()
        com_call(store, 5, (VP, VP), ctypes.addressof(key), ctypes.addressof(pv))
        vt = ctypes.c_uint16.from_buffer(pv, 0).value
        val = None
        if vt == 31:
            p = ctypes.c_void_p.from_buffer(pv, 8).value
            val = ctypes.wstring_at(p) if p else ""
        elif vt == 19:
            val = ctypes.c_uint32.from_buffer(pv, 8).value
        self.ole.PropVariantClear(pv)
        return val

    def info(self, dev):
        p = VP()
        com_call(dev, 5, (VP,), ctypes.addressof(p))
        did = ctypes.wstring_at(p.value) if p.value else ""
        self.ole.CoTaskMemFree(p)
        st = VP()
        com_call(dev, 4, (ctypes.c_uint32, VP), 0, ctypes.addressof(st))
        try:
            name = self.prop(st, self.k_name) or ""
            enum = self.prop(st, self.k_enum) or ""
            form = self.prop(st, self.k_form)
        finally:
            com_release(st)
        low = name.lower()
        bt = enum.upper().startswith("BTH") or "airpods" in low
        ears = form in (3, 5) or any(w in low for w in ("airpods", "headphone", "headset", "buds", "earbud"))
        return {"id": did, "name": name, "bt": bt, "ears": ears, "form": form}

    def volume(self, dev):
        v = VP()
        com_call(dev, 3, (VP, ctypes.c_uint32, VP, VP), ctypes.addressof(self.iid_vol), 0x17, None, ctypes.addressof(v))
        return v

    def state(self):
        dev = VP()
        com_call(self.en, 4, (ctypes.c_int, ctypes.c_int, VP), 0, 0, ctypes.addressof(dev))
        try:
            d = self.info(dev)
            v = self.volume(dev)
            try:
                f = ctypes.c_float()
                com_call(v, 9, (VP,), ctypes.addressof(f))
                m = ctypes.c_int()
                com_call(v, 15, (VP,), ctypes.addressof(m))
                d["level"] = float(f.value)
                d["muted"] = bool(m.value)
            finally:
                com_release(v)
        finally:
            com_release(dev)
        return d

    def devices(self):
        coll = VP()
        com_call(self.en, 3, (ctypes.c_int, ctypes.c_uint32, VP), 0, 1, ctypes.addressof(coll))
        out = []
        try:
            n = ctypes.c_uint32()
            com_call(coll, 3, (VP,), ctypes.addressof(n))
            for i in range(n.value):
                dev = VP()
                com_call(coll, 4, (ctypes.c_uint32, VP), i, ctypes.addressof(dev))
                try:
                    out.append(self.info(dev))
                except OSError:
                    pass
                finally:
                    com_release(dev)
        finally:
            com_release(coll)
        return out

    def speakers(self):
        best = None
        score = -1
        for d in self.devices():
            if d["bt"] or d["ears"]:
                continue
            s = 0
            if d["form"] == 1:
                s += 4
            if "speaker" in d["name"].lower():
                s += 2
            if d["form"] == 9:
                s -= 2
            if s > score:
                best, score = d, s
        return best

    def set_default(self, did):
        pc = VP()
        hr = self.ole.CoCreateInstance(ctypes.byref(guid(CLSID_POLICY)), None, 0x17, ctypes.byref(guid(IID_POLICY)), ctypes.byref(pc))
        if hr < 0 or not pc.value:
            return False
        try:
            for role in (0, 1, 2):
                com_call(pc, 13, (ctypes.c_wchar_p, ctypes.c_int), did, role)
            return True
        except OSError:
            return False
        finally:
            com_release(pc)

    def set_level(self, level, unmute=True):
        dev = VP()
        com_call(self.en, 4, (ctypes.c_int, ctypes.c_int, VP), 0, 0, ctypes.addressof(dev))
        try:
            v = self.volume(dev)
            try:
                com_call(v, 7, (ctypes.c_float, VP), float(level), None)
                if unmute:
                    com_call(v, 14, (ctypes.c_int, VP), 0, None)
            finally:
                com_release(v)
        finally:
            com_release(dev)


class SysWatch(threading.Thread):
    def __init__(self, skip):
        super().__init__(daemon=True)
        self.skip = tuple(s.lower() for s in skip)
        self.snap = {"mic": False, "meeting": False, "audio": None, "speakers": None}
        self.req = queue.Queue()
        self.alive = True
        self.fixed = None

    def fix(self, level=0.3):
        self.req.put(("fix", level))

    def run_linux(self):
        while self.alive:
            snap = dict(self.snap)
            try:
                snap["mic"] = mic_busy(self.skip)
            except Exception:
                snap["mic"] = False
            try:
                snap["meeting"] = meeting_window()
            except Exception:
                snap["meeting"] = False
            self.snap = snap
            try:
                while True:
                    self.req.get_nowait()
            except queue.Empty:
                pass
            time.sleep(2.0)

    def run(self):
        if not WIN:
            if os.environ.get("BUDDY_LINUX_APP"):
                self.run_linux()
            return
        try:
            ctypes.windll.ole32.CoInitializeEx(None, 0)
        except Exception:
            pass
        audio = None
        try:
            audio = Audio()
        except Exception:
            audio = None
        last_audio = 0.0
        while self.alive:
            snap = dict(self.snap)
            try:
                snap["mic"] = mic_busy(self.skip)
            except Exception:
                snap["mic"] = False
            try:
                snap["meeting"] = meeting_window()
            except Exception:
                snap["meeting"] = False
            now = time.time()
            if audio is not None and now - last_audio > 4.0:
                last_audio = now
                try:
                    snap["audio"] = audio.state()
                    snap["speakers"] = audio.speakers()
                except Exception:
                    snap["audio"] = None
            self.snap = snap
            try:
                while True:
                    kind, arg = self.req.get_nowait()
                    if kind == "fix" and audio is not None:
                        ok = False
                        try:
                            cur = audio.state()
                            spk = audio.speakers()
                            if cur["bt"] and spk:
                                ok = audio.set_default(spk["id"])
                            audio.set_level(arg)
                            ok = True
                        except Exception:
                            pass
                        self.fixed = ok
                        last_audio = 0.0
            except queue.Empty:
                pass
            time.sleep(1.5)


class WAVEFORMATEX(ctypes.Structure):
    _fields_ = [
        ("wFormatTag", ctypes.c_ushort),
        ("nChannels", ctypes.c_ushort),
        ("nSamplesPerSec", ctypes.c_uint32),
        ("nAvgBytesPerSec", ctypes.c_uint32),
        ("nBlockAlign", ctypes.c_ushort),
        ("wBitsPerSample", ctypes.c_ushort),
        ("cbSize", ctypes.c_ushort),
    ]


class WAVEHDR(ctypes.Structure):
    _fields_ = [
        ("lpData", ctypes.c_void_p),
        ("dwBufferLength", ctypes.c_uint32),
        ("dwBytesRecorded", ctypes.c_uint32),
        ("dwUser", ctypes.c_size_t),
        ("dwFlags", ctypes.c_uint32),
        ("dwLoops", ctypes.c_uint32),
        ("lpNext", ctypes.c_void_p),
        ("reserved", ctypes.c_size_t),
    ]


class WAVEINCAPSW(ctypes.Structure):
    _fields_ = [
        ("wMid", ctypes.c_ushort),
        ("wPid", ctypes.c_ushort),
        ("vDriverVersion", ctypes.c_uint),
        ("szPname", ctypes.c_wchar * 32),
        ("dwFormats", ctypes.c_uint32),
        ("wChannels", ctypes.c_ushort),
        ("wReserved1", ctypes.c_ushort),
    ]


BAD_MICS = ("airpods", "hands-free", "handsfree", "headset", "bluetooth", "buds", "bth")


def pick_mic(w):
    best, score = None, -1
    w.waveInGetDevCapsW.argtypes = [ctypes.c_size_t, ctypes.c_void_p, ctypes.c_uint]
    n = w.waveInGetNumDevs()
    for i in range(n):
        caps = WAVEINCAPSW()
        if w.waveInGetDevCapsW(i, ctypes.byref(caps), ctypes.sizeof(caps)) != 0:
            continue
        name = caps.szPname.lower()
        if any(b in name for b in BAD_MICS):
            continue
        s = 1
        if "array" in name or "internal" in name or "realtek" in name or "intel" in name:
            s += 2
        if "microphone" in name:
            s += 1
        if s > score:
            best, score = i, s
    return best


class MicLevel(threading.Thread):
    RATE = 16000
    CHUNK = 1600

    def __init__(self):
        super().__init__(daemon=True)
        self.on = True
        self.alive = True
        self.ok = False
        self.db = -120.0
        self.floor = -45.0
        self.last_talk = 0.0
        self.self_talk_until = 0.0
        self.voiced = 0.0

    def run(self):
        if not WIN:
            if not os.environ.get("BUDDY_LINUX_APP"):
                return
        while self.alive:
            if self.on:
                try:
                    if WIN:
                        self.listen()
                    else:
                        self.listen_linux()
                except Exception:
                    self.ok = False
            time.sleep(5.0)

    def feed(self, raw):
        n = len(raw) // 2
        if not n:
            return
        a = array.array("h")
        a.frombytes(raw[: n * 2])
        if sys.byteorder != "little":
            a.byteswap()
        rms = math.sqrt(sum(x * x for x in a) / n) or 1e-9
        db = 20.0 * math.log10(rms / 32768.0)
        self.db = db
        step = n / float(self.RATE)
        if db < self.floor:
            self.floor = max(db, self.floor - 6.0 * step)
        else:
            self.floor = min(-20.0, self.floor + 1.5 * step)
        base = TALK_DB_SELF if time.time() < self.self_talk_until else TALK_DB
        if db > max(base, self.floor + TALK_ABOVE_FLOOR):
            self.voiced += step
        else:
            self.voiced = max(0.0, self.voiced - step * 0.5)
        if self.voiced >= TALK_MIN_SECONDS:
            self.last_talk = time.time()

    def listen_linux(self):
        cmd = ["parec", "--raw", "--rate=%d" % self.RATE, "--channels=1", "--format=s16le", "--latency-msec=100", "--client-name=omarchy-buddy-mic", "--stream-name=omarchy-buddy-mic"]
        try:
            pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        except Exception:
            return
        self.ok = True
        self.voiced = 0.0
        size = self.CHUNK * 2
        try:
            while self.alive and self.on:
                raw = pr.stdout.read(size)
                if not raw:
                    break
                self.feed(raw)
        finally:
            self.ok = False
            try:
                pr.kill()
                pr.wait(2)
            except Exception:
                pass

    def listen(self):
        w = ctypes.windll.winmm
        dev = pick_mic(w)
        if dev is None:
            return
        fmt = WAVEFORMATEX(1, 1, self.RATE, self.RATE * 2, 2, 16, 0)
        h = ctypes.c_void_p()
        w.waveInOpen.argtypes = [ctypes.POINTER(ctypes.c_void_p), ctypes.c_uint, ctypes.POINTER(WAVEFORMATEX), ctypes.c_size_t, ctypes.c_size_t, ctypes.c_uint32]
        if w.waveInOpen(ctypes.byref(h), dev, ctypes.byref(fmt), 0, 0, 0) != 0:
            return
        size = self.CHUNK * 2
        bufs = [ctypes.create_string_buffer(size) for _ in range(4)]
        hdrs = [WAVEHDR() for _ in range(4)]
        hs = ctypes.sizeof(WAVEHDR)
        for b, hd in zip(bufs, hdrs):
            hd.lpData = ctypes.cast(b, ctypes.c_void_p)
            hd.dwBufferLength = size
            w.waveInPrepareHeader(h, ctypes.byref(hd), hs)
            w.waveInAddBuffer(h, ctypes.byref(hd), hs)
        w.waveInStart(h)
        self.ok = True
        voiced = 0.0
        try:
            while self.alive and self.on:
                time.sleep(0.04)
                for b, hd in zip(bufs, hdrs):
                    if not hd.dwFlags & 1:
                        continue
                    n = hd.dwBytesRecorded // 2
                    if n:
                        a = array.array("h")
                        a.frombytes(b.raw[: n * 2])
                        rms = math.sqrt(sum(x * x for x in a) / n) or 1e-9
                        db = 20.0 * math.log10(rms / 32768.0)
                        self.db = db
                        step = n / float(self.RATE)
                        if db < self.floor:
                            self.floor = max(db, self.floor - 6.0 * step)
                        else:
                            self.floor = min(-20.0, self.floor + 1.5 * step)
                        base = TALK_DB_SELF if time.time() < self.self_talk_until else TALK_DB
                        if db > max(base, self.floor + TALK_ABOVE_FLOOR):
                            voiced += step
                        else:
                            voiced = max(0.0, voiced - step * 0.5)
                        if voiced >= TALK_MIN_SECONDS:
                            self.last_talk = time.time()
                    w.waveInUnprepareHeader(h, ctypes.byref(hd), hs)
                    hd.dwFlags = 0
                    hd.dwBytesRecorded = 0
                    w.waveInPrepareHeader(h, ctypes.byref(hd), hs)
                    w.waveInAddBuffer(h, ctypes.byref(hd), hs)
        finally:
            self.ok = False
            w.waveInStop(h)
            w.waveInReset(h)
            for hd in hdrs:
                w.waveInUnprepareHeader(h, ctypes.byref(hd), hs)
            w.waveInClose(h)


def monitor_rect_at(x, y):
    if not WIN:
        return None
    try:
        u = ctypes.windll.user32
        u.MonitorFromPoint.restype = ctypes.c_void_p
        u.MonitorFromPoint.argtypes = [POINT, ctypes.c_uint]
        h = u.MonitorFromPoint(POINT(int(x), int(y)), 2)
        mi = MONITORINFOEXW()
        mi.cbSize = ctypes.sizeof(MONITORINFOEXW)
        if not h or not u.GetMonitorInfoW(ctypes.c_void_p(h), ctypes.byref(mi)):
            return None
        w = mi.rcWork
        return (w.left, w.top, w.right, w.bottom)
    except Exception:
        return None


def primary_rect():
    return monitor_rect_at(0, 0)


def inject_cursor(x, y):
    if not WIN:
        return
    try:
        u = ctypes.windll.user32
        vx, vy = u.GetSystemMetrics(76), u.GetSystemMetrics(77)
        vw, vh = max(2, u.GetSystemMetrics(78)), max(2, u.GetSystemMetrics(79))
        nx = int(round((x - vx) * 65535 / (vw - 1)))
        ny = int(round((y - vy) * 65535 / (vh - 1)))
        u.mouse_event(0x0001 | 0x8000 | 0x4000, max(0, min(65535, nx)), max(0, min(65535, ny)), 0, 0)
    except Exception:
        pass
