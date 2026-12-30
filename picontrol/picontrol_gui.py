import json
import math
import queue
import re
import struct
import subprocess
import tempfile
import threading
import time
import tkinter as tk
import tkinter.font as tkfont
import urllib.request
import wave
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None
try:
    import RPi.GPIO as GPIO
    GPIO_OK = True
except ImportError:
    GPIO = None
    GPIO_OK = False
try:
    import raven_core
except Exception:
    raven_core = None
try:
    import wetter
except Exception:
    wetter = None
try:
    from . import update_manager
except Exception:
    try:
        import update_manager
    except Exception:
        update_manager = None

BASE = Path(__file__).resolve().parent
VERSION_FILE = BASE / "VERSION"


def read_version():
    
    for path in (VERSION_FILE, BASE / "picontrol" / "VERSION"):
        try:
            value = path.read_text(encoding="utf-8").strip()
            if value:
                return value
        except OSError:
            continue
    return "unbekannt"


VERSION = read_version()
GITHUB_REPO = "FabioFasel/PiControl-01"
LANGUAGE_OPTIONS = (("de", "Deutsch"), ("en", "English"), ("fr", "Français"), ("it", "Italiano"))
IMPORTANT_UPDATE_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/picontrol/IMPORTANT_UPDATE"
GITHUB_RELEASES_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases?per_page=50"


def mouse_connected():
    """Return True only when Linux exposes a physical mouse handler."""
    try:
        devices = Path("/proc/bus/input/devices").read_text(encoding="utf-8", errors="ignore")
        for block in devices.split("\n\n"):
            if re.search(r"Handlers=.*\bmouse[0-9]+\b", block):
                name = re.search(r'^N: Name="([^"]+)"', block, re.MULTILINE)
                if name and not re.search(r"touch.?screen|virtual", name.group(1), re.IGNORECASE):
                    return True
    except OSError:
        pass
    return False


def important_update_target():
    """Return the exact mandatory version announced in IMPORTANT_UPDATE, or an empty string."""
    request = urllib.request.Request(IMPORTANT_UPDATE_URL, headers={"User-Agent": "PiControl-GUI"})
    with urllib.request.urlopen(request, timeout=10) as response:
        target = response.read(256).decode("utf-8", errors="ignore").strip()
    target = target[1:] if target.lower().startswith("v") else target
    if not target or parse_version(target) <= parse_version(VERSION):
        return ""
    return target

LOGO = BASE / "pi_control_logo.png"
SETTINGS = BASE / "settings.json"
CARD, MIXER = "sndrpigooglevoi", "PCM"
VOL_A, VOL_B, BRI_A, BRI_B, SW3, MIC_LED = 17, 27, 24, 23, 5, 26
VOL_STEP, BRI_STEP = 2, 5
SPLASH_SEC = 2.6
ANIM_MS = 28                     
ALARM_WAV = Path(tempfile.gettempdir()) / "picontrol_alarm.wav"
CLOCK_TABS = ("Uhr", "Stoppuhr", "Timer", "Wecker")
WD = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")
SETTINGS_TABS = ("Profil", "WLAN", "System")
STANDBY_OPTS = (1, 2, 5, 10, 30)                                 
WINS = ("entry_win", "name_win", "pw_win", "kb_win")             


BG, RAIL, PANEL, CARD2, LINE = "#0f0e14", "#171520", "#1e1c29", "#2b2938", "#3a3748"
TEXT, DIM, ACCENT, ACCENT_D, AMBER = "#f5f2f7", "#9d99ab", "#2b8cff", "#1558b0", "#ffb547"
DEFAULT_NAME = "Fabio"          
HINTS = ("Sag „Raven“ und stell mir eine Frage", "Mit dem Drehknopf änderst du die Lautstärke",
         "Frag mich doch mal nach dem Wetter", "Tippe auf „RavenAI“, um mit mir zu schreiben")
LABELS = ("Uhr", "Regler", "RavenAI", "Optionen", "Aus")


def mix(c1, c2, f):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))


def ease_out(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


class FadeCanvas(tk.Canvas):
    """Canvas, der Farben beim Zeichnen Richtung fade_to mischt (Ersatz fuer Transparenz)."""
    fade, fade_to = 1.0, PANEL

    def _create(self, itemType, args, kw):
        if self.fade < 0.999:
            for k in ("fill", "outline"):
                c = kw.get(k)
                if c == "white":
                    c = "#ffffff"
                if isinstance(c, str) and len(c) == 7 and c[0] == "#":
                    kw[k] = mix(c, self.fade_to, 1 - self.fade)
        return super()._create(itemType, args, kw)


PAGES = ("clock", "sliders", "chat", "gear", "power")
TITLES = ("Uhr", "Regler", "RavenAI", "Einstellungen", "Herunterfahren")
DAYS = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")
MONTHS = ("Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember")


def run(cmd, timeout=4):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout
    except Exception:
        return ""


def get_volume():
    m = re.search(r"\[(\d+)%\]", run(["amixer", "-c", CARD, "sget", MIXER]))
    return int(m.group(1)) if m else None


def ensure_mixer():
    if get_volume() is None:  
        run(["aplay", "-D", "softvol", "-t", "raw", "-f", "S16_LE", "-r", "48000",
             "-c", "2", "--duration=1", "/dev/zero"], 6)
    return get_volume()


def get_brightness():
    try:
        return round(int(run(["brightnessctl", "get"])) * 100 / int(run(["brightnessctl", "max"])))
    except Exception:
        return None


def net_state():
    """'lan', 'wifi' oder 'none' (aus /sys/class/net, ohne Zusatzprogramme)."""
    wifi = lan = False
    try:
        for d in Path("/sys/class/net").iterdir():
            if d.name == "lo":
                continue
            try:
                if (d / "operstate").read_text().strip() != "up":
                    continue
            except OSError:
                continue
            if (d / "wireless").exists() or d.name.startswith("wl"):
                wifi = True
            elif d.name.startswith(("eth", "en")):
                lan = True
    except OSError:
        pass
    return "lan" if lan else "wifi" if wifi else "none"


def sp_dur(sec):
    """'1 Stunde 5 Minuten und 3 Sekunden' (fuer gesprochene Antworten)."""
    if sec < 1:
        return "weniger als eine Sekunde"
    sec = int(round(sec))
    h, m, s = sec // 3600, sec // 60 % 60, sec % 60
    parts = []
    if h:
        parts.append(f"{h} Stunde" + ("n" if h != 1 else ""))
    if m:
        parts.append(f"{m} Minute" + ("n" if m != 1 else ""))
    if s or not parts:
        parts.append(f"{s} Sekunde" + ("n" if s != 1 else ""))
    return " ".join(parts[:-1]) + " und " + parts[-1] if len(parts) > 1 else parts[0]


def sp_clock(h, m):
    return f"{h} Uhr" + (f" {m}" if m else "")


def sp_days(d):
    names = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")
    if all(d):
        return "jeden Tag"
    if all(d[:5]) and not d[5] and not d[6]:
        return "von Montag bis Freitag"
    if not any(d[:5]) and d[5] and d[6]:
        return "am Wochenende"
    sel = [names[i] for i in range(7) if d[i]]
    return "jeweils am " + (", ".join(sel[:-1]) + " und " + sel[-1] if len(sel) > 1 else sel[0])


def nm_run(args, timeout=25):
    """nmcli ausfuehren (erst direkt, dann per 'sudo -n'). Gibt (returncode, stdout, stderr)."""
    p = None
    for pre in ([], ["sudo", "-n"]):
        try:
            p = subprocess.run(pre + ["nmcli"] + args, capture_output=True, text=True, timeout=timeout)
        except FileNotFoundError:
            return 127, "", "nmcli nicht gefunden"
        except subprocess.TimeoutExpired:
            return 124, "", "timeout"
        err = (p.stderr or "").lower()
        if p.returncode != 0 and not pre and any(k in err for k in ("not authorized", "insufficient privileges", "permission")):
            continue
        break
    return p.returncode, p.stdout or "", p.stderr or ""


def nm_error(err):
    e = (err or "").strip()
    low = e.lower()
    if "nicht gefunden" in low:
        return "nmcli ist nicht installiert"
    if any(k in low for k in ("sudo", "not authorized", "insufficient privileges", "permission")):
        return "Keine Berechtigung für WLAN-Änderungen"
    if "secrets" in low or "(7)" in low:
        return "Passwort falsch?"
    if "no network with ssid" in low or "not found" in low:
        return "Netzwerk nicht erreichbar"
    if "timeout" in low or "timed out" in low:
        return "Zeitüberschreitung"
    if "no wi-fi device" in low or "no wifi device" in low:
        return "Kein WLAN-Adapter gefunden"
    return (e.replace("Error: ", "").splitlines() or ["Verbindung fehlgeschlagen"])[0][:70]


def nm_split(line):
    """Zerlegt eine 'nmcli -t'-Zeile an unmaskierten Doppelpunkten."""
    return [p.replace("\\:", ":").replace("\\\\", "\\") for p in re.split(r"(?<!\\):", line)]


def parse_version(v):
    text = str(v).strip().lower()
    nums = re.findall(r"\d+", text)
    core = tuple(int(n) for n in nums[:3])
    core += (0,) * (3 - len(core))
    match = re.search(r"(dev|alpha|beta|rc)(?:[\s._-]*([0-9]+))?", text)
    if match:
        rank = {"dev": 0, "alpha": 1, "beta": 2, "rc": 3}[match.group(1)]
        return core + (0, rank, int(match.group(2) or 0))
    return core + (1, 0, 0)


def check_github_update(channel="stable", required_tag=None):
    """Return the newest allowed release, or the exact maintainer-required tag."""
    channel = "beta" if channel == "beta" else "stable"
    req = urllib.request.Request(
        GITHUB_RELEASES_URL,
        headers={
            "User-Agent": "PiControl-GUI",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            releases = json.loads(resp.read().decode("utf-8"))
        if not isinstance(releases, list):
            raise RuntimeError("GitHub hat eine ungültige Release-Liste geliefert.")

        if required_tag:
            requested = str(required_tag).strip()
            if requested.lower().startswith("v"):
                requested = requested[1:]
            selected = next(
                (item for item in releases
                 if isinstance(item, dict)
                 and str(item.get("tag_name") or "").strip().lower().lstrip("v") == requested.lower()),
                None,
            )
            if not selected or selected.get("draft"):
                return False, "", "", f"Das wichtige Update {requested} wurde auf GitHub nicht gefunden.", ""
            tag = str(selected.get("tag_name") or "").strip()
            version = tag[1:] if tag.lower().startswith("v") else tag
            is_prerelease = bool(selected.get("prerelease"))
            is_alpha_or_beta = bool(re.search(r"-(alpha|beta)(?:[.-][0-9]+)?$", version, re.IGNORECASE))
            if is_prerelease and not is_alpha_or_beta:
                return False, "", "", "Das markierte Vorab-Update ist weder Alpha noch Beta.", ""
            if is_prerelease and channel != "beta":
                return False, "", "", "Alpha- und Beta-Updates sind in den Einstellungen deaktiviert.", ""
            if not is_prerelease and is_alpha_or_beta:
                return False, "", "", "Die markierte Vorab-Version ist nicht als Vorab-Release gekennzeichnet.", ""
            if parse_version(version) > parse_version(VERSION):
                label = "Wichtiges Test-Update" if is_prerelease else "Wichtiges Update"
                return True, version, selected.get("html_url", ""), f"{label}: {version}", tag
            return True, version, selected.get("html_url", ""), "Du bist auf dem neuesten Stand.", tag

        candidates = []
        for release in releases:
            if not isinstance(release, dict) or release.get("draft"):
                continue
            is_prerelease = bool(release.get("prerelease"))
            tag = str(release.get("tag_name") or "").strip()
            if not tag:
                continue
            version = tag[1:] if tag.lower().startswith("v") else tag
            is_alpha_or_beta = bool(re.search(r"-(alpha|beta)(?:[.-][0-9]+)?$", version, re.IGNORECASE))
            if channel == "stable" and is_prerelease:
                continue
            if channel == "beta" and is_prerelease and not is_alpha_or_beta:
                continue
            candidates.append((parse_version(version), version, tag, release.get("html_url", "")))

        if not candidates:
            if channel == "beta":
                return True, "", "", "Noch keine Alpha-/Beta-Version veröffentlicht.", ""
            return False, "", "", "GitHub hat noch keine stabile Version veröffentlicht.", ""

        _, latest, tag, release_url = max(candidates, key=lambda item: item[0])
        if parse_version(latest) > parse_version(VERSION):
            label = "Testversion" if channel == "beta" and re.search(r"-(alpha|beta)", latest, re.IGNORECASE) else "Update"
            return True, latest, release_url, f"{label} verfügbar: {latest}", tag
        return True, latest, release_url, "Du bist auf dem neuesten Stand.", tag
    except Exception as exc:
        return False, "", "", f"Update-Prüfung fehlgeschlagen: {str(exc)[:100]}", ""

def _iw_scan_fallback():
    """Zusatz-Scan ueber iw, falls nmcli nicht alle Netzwerke listet."""
    out = {}
    dev_out = run(["iw", "dev"], 6)
    ifaces = re.findall(r"Interface\s+(\S+)", dev_out)
    for iface in ifaces:
        raw = run(["iw", "dev", iface, "scan"], 15)
        cur_ssid = ""
        cur_sig = None
        cur_sec = False
        for line in raw.splitlines():
            s = line.strip()
            if s.startswith("BSS "):
                if cur_ssid:
                    sig_pct = max(0, min(100, int((cur_sig + 95) * 100 / 65))) if cur_sig is not None else 40
                    prev = out.get(cur_ssid)
                    if prev is None or sig_pct > prev["sig"]:
                        out[cur_ssid] = {"ssid": cur_ssid, "sig": sig_pct, "use": False, "secure": cur_sec, "saved": False}
                cur_ssid, cur_sig, cur_sec = "", None, False
            elif s.startswith("SSID:"):
                cur_ssid = s[5:].strip()
            elif s.startswith("signal:"):
                m = re.search(r"(-?\d+(?:\.\d+)?)\s*dBm", s)
                if m:
                    cur_sig = float(m.group(1))
            elif any(k in s for k in ("RSN:", "WPA:", "WEP")):
                cur_sec = True
        if cur_ssid:
            sig_pct = max(0, min(100, int((cur_sig + 95) * 100 / 65))) if cur_sig is not None else 40
            prev = out.get(cur_ssid)
            if prev is None or sig_pct > prev["sig"]:
                out[cur_ssid] = {"ssid": cur_ssid, "sig": sig_pct, "use": False, "secure": cur_sec, "saved": False}
    return out


def list_wifi():
    """Sichtbare WLANs (staerkste zuerst, verbundenes oben) als Liste von Dicts."""
    nm_run(["dev", "wifi", "rescan"], 12)
    cols = ["-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "dev", "wifi", "list"]
    rc, out, err = nm_run(cols + ["--rescan", "yes"], 35)
    if rc != 0:
        rc, out, err = nm_run(cols + ["--rescan", "no"], 15)
        if rc != 0:
            raise RuntimeError(err)
    saved = set()
    rc2, out2, _ = nm_run(["-t", "-f", "NAME,TYPE", "con", "show"], 10)
    if rc2 == 0:
        for line in out2.splitlines():
            f = nm_split(line)
            if len(f) >= 2 and ("wireless" in f[1] or "wifi" in f[1]):
                saved.add(f[0])
    best = {}
    for line in out.splitlines():
        f = nm_split(line)
        if len(f) < 4 or not f[1].strip():
            continue
        try:
            sig = int(f[2])
        except ValueError:
            sig = 0
        n = {"ssid": f[1], "sig": sig, "use": f[0].strip() == "*", "secure": f[3].strip() not in ("", "--"),
             "saved": f[1] in saved}
        old = best.get(f[1])
        if old is None or n["use"] or (not old["use"] and sig > old["sig"]):
            best[f[1]] = n
    
    for ssid, extra in _iw_scan_fallback().items():
        if ssid not in best:
            extra["saved"] = ssid in saved
            best[ssid] = extra
        else:
            best[ssid]["saved"] = ssid in saved
    return sorted(best.values(), key=lambda n: (not n["use"], -n["sig"]))


def wifi_connect_job(ssid, pw, saved, q):
    try:
        if pw is None:
            args = ["-w", "30", "con", "up", "id", ssid] if saved else ["-w", "30", "dev", "wifi", "connect", ssid]
        else:
            nm_run(["con", "delete", "id", ssid], 10)           
            args = ["-w", "30", "dev", "wifi", "connect", ssid, "password", pw]
        rc, out, err = nm_run(args, 45)
        q.put(("wifi_done", (ssid, rc == 0, nm_error(err or out) if rc else "")))
    except Exception as exc:
        q.put(("wifi_done", (ssid, False, nm_error(str(exc)))))


class App:
    def __init__(self, root):
        self.root = root
        root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}+0+0")
        root.attributes("-fullscreen", True)
        for ms in (300, 1200, 3000):             
            root.after(ms, lambda: root.attributes("-fullscreen", True))
        root.configure(bg=BG, cursor="none")
        root.bind("<Control-q>", lambda e: "break" if self.update_info.get("overlay") else self.quit())
        self.cv = FadeCanvas(root, bg=BG, highlightthickness=0, cursor="none")
        self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Button-1>", self.on_click)
        self.cv.bind("<B1-Motion>", self.on_drag_motion)
        self.cv.bind("<ButtonRelease-1>", self.on_release)
        root.bind_all("<Button-1>", self.touch, add="+")               
        root.bind_all("<Key>", self.touch, add="+")
        self.cv.bind("<Button-4>", lambda e: self.wheel(1, e))
        self.cv.bind("<Button-5>", lambda e: self.wheel(-1, e))
        self.cv.bind("<MouseWheel>", lambda e: self.wheel(1 if e.delta > 0 else -1, e))

        self.q = queue.Queue()
        self.mouse_present = None
        self.cursor_check_at = 0.0
        self.important_check_at = time.time() + 8
        self.important_check_running = False
        self.user_name, self.editing_name = self.load_name(), False
        self.cmds, self.lock, self.ev = {}, threading.Lock(), threading.Event()
        self.running = True
        threading.Thread(target=self.worker, daemon=True).start()

        self.pin_ok = {"vol": False, "bri": False, "sw3": False, "mic": False}
        self.errors = []
        self.init_gpio()
        vol, bri = ensure_mixer(), get_brightness()
        self.audio_ok, self.volume = vol is not None, vol if vol is not None else 0
        self.brightness = bri if bri is not None else 80
        self.muted = False
        self.checks = [
            ("GPIO-Bibliothek", GPIO_OK), ("Drehregler Lautstärke", self.pin_ok["vol"]),
            ("Drehregler Helligkeit", self.pin_ok["bri"]), ("Taster SW3 (GPIO 5)", self.pin_ok["sw3"]),
            ("Mikrofon / LED (GPIO 26)", self.pin_ok["mic"]), ("Audio-Regler", self.audio_ok),
            ("Display-Helligkeit", bri is not None)]

        self.page, self.kb_visible, self.shift = 0, False, False
        self.drag, self.confirm_until = None, 0.0
        self.chat_off, self.chat_T, self.scroll_ref, self.wrap_cache = 0.0, -1.0, None, {}
        self.gear_off, self.gear_max_off, self.gear_drag_ref = 0.0, 0.0, None
        self.gear_touch_start, self.gear_touch_moved = None, False
        self.phase, self.t0, self.size_drawn, self.dirty = "splash", None, None, True
        self.w = self.h = 0
        self.u = 1.0
        self.img_full = self.img_mark = self.img_splash = None
        self.hits, self.sliders, self.last_sec = [], [], -1
        self.osd_text, self.osd_until, self.osd_last = "", 0, ""
        
        self.av, self.dt, self.now = {}, 0.03, time.time()
        self.last_draw, self.prev_anim, self.need_frames = 0.0, False, False
        self.page_t0, self.main_t0, self.mode_key, self.mode_t0 = -9.0, 0.0, "0", -9.0
        self.scroll_to_end, self.hold, self.kb_letters = False, None, []
        self.hint_idx, self.hint_prev, self.hint_t0, self.hint_seen = None, None, -9.0, 0.0
        
        self.clock_tab = 0
        self.sw_run, self.sw_t0, self.sw_acc, self.sw_laps = False, 0.0, 0.0, []
        self.tm_set, self.tm_total, self.tm_state, self.tm_end, self.tm_left = 300, 300, "idle", 0.0, 0.0
        self.alarms, self.alarm_dirty, self.alarm_last = self.load_alarms(), False, {}
        self.alarm_sel = 0 if self.alarms else None
        self.ring, self.ring_ev, self.snooze_until = None, None, 0.0
        self.battery, self.net, self.net_t, self.tbox_text = None, "none", 0.0, "00:00"   
        self.edit_field, self.location = "name", self.load_location()
        st = self.read_settings()
        self.speak_on = bool(st.get("vorlesen", True))
        self.voice_language = st.get("assistant_language", "en")
        if self.voice_language not in dict(LANGUAGE_OPTIONS):
            self.voice_language = "en"
        if st.get("assistant_language") != self.voice_language:
            self.write_settings(assistant_language=self.voice_language)
        self.update_channel = st.get("update_channel", "stable")
        if self.update_channel not in ("stable", "beta"):
            self.update_channel = "stable"
            self.write_settings(update_channel=self.update_channel)
        self.standby_on = bool(st.get("standby_on", True))
        self.standby_min = st.get("standby_min") if st.get("standby_min") in STANDBY_OPTS else 5
        self.sleeping, self.last_input = False, time.time()
        self.stab, self.pw_mode, self.wifi_sel, self.pw_show = 0, False, "", False
        self.wifi = {"nets": [], "cur": "", "busy": "", "msg": "", "scan": False, "t": 0.0}
        self.update_info = {"busy": False, "latest": "", "msg": "No update check has run yet.",
                            "avail": False, "overlay": False, "progress": 0}
        self.sub_modes = {}
        self.side_open, self.mode_menu, self.hdr = False, False, (0, 0, 0)
        self.entry = tk.Entry(root, bg=CARD2, fg=TEXT, insertbackground=ACCENT, relief="flat",
                              highlightthickness=0, bd=0)
        self.entry.bind("<Return>", lambda e: self.send_chat())
        self.name_entry = tk.Entry(root, bg=PANEL, fg=TEXT, insertbackground=ACCENT, relief="flat",
                                   highlightthickness=0, bd=0)
        self.name_entry.bind("<Return>", lambda e: self.save_name())
        self.pw_entry = tk.Entry(root, bg=PANEL, fg=TEXT, insertbackground=ACCENT, relief="flat",
                                 highlightthickness=0, bd=0, show="•")
        self.pw_entry.bind("<Return>", lambda e: self.wifi_submit())
        self.active, self.name_win, self.pw_win = self.entry, None, None
        self.entry_win = self.kb_win = self.kb = self.shift_btn = None
        if GPIO_OK:
            self.watch()
        self.prev_rs = "idle"
        self.raven = raven_core.Raven() if raven_core else None
        if self.raven:
            self.raven.user_name = self.user_name
            self.raven.language = self.voice_language
            self.raven.location = self.location
            if self.read_settings().get("mode") in raven_core.MODES:
                self.raven.mode = self.read_settings()["mode"]
            self.raven.command_hook = self.raven_command          
            self.raven.start()
        self.update_cursor()
        self.tick()

    def update_cursor(self):
        present = mouse_connected()
        self.mouse_present = present
        cursor = "arrow" if present else "none"
        # Apply the cursor to every existing widget, including hidden Entry/Toplevel
        # widgets. Otherwise Tk can briefly show its default pointer over child widgets.
        try:
            self.root.option_add("*cursor", cursor)
            pending = [self.root]
            while pending:
                widget = pending.pop()
                try:
                    widget.configure(cursor=cursor)
                except (tk.TclError, TypeError):
                    pass
                try:
                    pending.extend(widget.winfo_children())
                except tk.TclError:
                    pass
        except tk.TclError:
            pass
        self.cursor_check_at = time.time() + 2.5

    def check_important_update_async(self):
        if self.important_check_running or self.update_info.get("busy") or self.update_info.get("overlay"):
            return
        self.important_check_running = True
        def job():
            try:
                target = important_update_target()
                self.q.put(("important_update_check", target))
            except Exception:
                self.q.put(("important_update_check", False))
        threading.Thread(target=job, daemon=True, name="PiControlImportantUpdateCheck").start()

    def init_gpio(self):
        if not GPIO_OK:
            return
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)

        def setup(key, pins, out=False):
            try:
                for p in pins:
                    if out:
                        GPIO.setup(p, GPIO.OUT, initial=GPIO.HIGH)
                    else:
                        GPIO.setup(p, GPIO.IN, pull_up_down=GPIO.PUD_UP)
                self.pin_ok[key] = True
            except Exception as exc:
                self.errors.append(f"{key}: {exc}")

        setup("vol", (VOL_A, VOL_B))
        setup("bri", (BRI_A, BRI_B))
        setup("sw3", (SW3,))
        setup("mic", (MIC_LED,), out=True)

    def rot(self, kind, pin_b):
        self.q.put((kind, 1 if GPIO.input(pin_b) else -1))

    def watch(self):
        """Drehregler und SW3 per Interrupt (fast keine CPU); Abfrage nur als Notloesung."""
        ok, slow = self.pin_ok, []
        for key, a, b in (("vol", VOL_A, VOL_B), ("bri", BRI_A, BRI_B)):
            if ok[key]:
                try:
                    GPIO.add_event_detect(a, GPIO.FALLING, bouncetime=3,
                                          callback=lambda ch, k=key, pb=b: self.rot(k, pb))
                except Exception:
                    slow.append((key, a, b))
        if ok["sw3"]:
            try:
                GPIO.add_event_detect(SW3, GPIO.FALLING, bouncetime=300,
                                      callback=lambda ch: self.q.put(("mute", 0)))
            except Exception:
                slow.append(("mute", SW3, None))
        if slow:
            threading.Thread(target=self.poll_slow, args=(slow,), daemon=True).start()

    def poll_slow(self, items):
        last = {k: GPIO.input(a) for k, a, b in items}
        t_press = 0.0
        while self.running:
            for k, a, b in items:
                s = GPIO.input(a)
                if s != last[k] and s == 0:
                    if k != "mute":
                        self.q.put((k, 1 if GPIO.input(b) else -1))
                    elif time.time() - t_press > 0.3:
                        t_press = time.time()
                        self.q.put(("mute", 0))
                last[k] = s
            time.sleep(0.005)

    def worker(self):
        while True:
            self.ev.wait()
            self.ev.clear()
            with self.lock:
                todo = list(self.cmds.values())
                self.cmds.clear()
            for cmd in todo:
                run(cmd)

    def push(self, kind, cmd):
        with self.lock:
            self.cmds[kind] = cmd
        self.ev.set()

    
    def toast(self, text):
        text = self.tr(text)
        self.osd_text, self.osd_last, self.osd_until, self.dirty = text, text, time.time() + 1.6, True

    def apply_volume(self, v):
        self.volume = max(0, min(100, v))
        self.push("vol", ["amixer", "-q", "-c", CARD, "sset", MIXER, f"{self.volume}%"])
        self.toast(f"Lautstärke  {self.volume}%")

    def apply_brightness(self, v):
        self.brightness = max(10, min(100, v))
        self.push("bri", ["brightnessctl", "-q", "set", f"{self.brightness}%"])
        self.toast(f"Helligkeit  {self.brightness}%")

    def set_level(self, key, pct):
        if key == "vol":
            self.apply_volume(int(round(pct / VOL_STEP)) * VOL_STEP)
        else:
            self.apply_brightness(int(round(pct / 5)) * 5)

    def handle(self, ev):
        kind, d = ev
        if self.update_info.get("overlay") and kind not in (
                "update_result", "update_progress", "update_finished", "update_failed", "update_installed"):
            return
        if kind == "vol":
            self.wake()
            self.apply_volume(self.volume + d * VOL_STEP)
        elif kind == "bri":
            self.wake()
            self.apply_brightness(self.brightness + d * BRI_STEP)
        elif kind == "mute":
            self.wake()
            self.toggle_mute()
        elif kind == "toast":
            self.toast(d)
        elif kind == "loc_ok":
            self.set_location(*d)
        elif kind == "cmd":                               
            act, box = d
            try:
                box.put(self.do_command(act))
            except Exception:
                box.put("Das hat leider nicht geklappt.")
        elif kind == "wifi_nets":
            self.wifi.update(nets=d, scan=False, cur=next((n["ssid"] for n in d if n["use"]), ""))
        elif kind == "wifi_err":
            self.wifi.update(scan=False, msg=d)
        elif kind == "wifi_done":
            ssid, ok, msg = d
            self.wifi.update(busy="", msg="" if ok else msg)
            if ok:
                self.toast(f"WLAN verbunden: {ssid}")
            self.net_t = 0.0
            self.wifi_scan()
        elif kind == "important_update_check":
            self.important_check_running = False
            if d:
                self.important_check_at = time.time() + 300
                if not self.update_info.get("busy") and not self.update_info.get("overlay"):
                    self.toast("Wichtiges Update wird automatisch installiert …")
                    is_test = bool(re.search(r"-(alpha|beta)(?:[.-][0-9]+)?$", str(d), re.IGNORECASE))
                    self.check_updates(channel="beta" if is_test else "stable", required_tag=str(d))
            else:
                self.important_check_at = time.time() + 60
        elif kind == "update_result":
            ok, latest, _url, msg, tag = d
            avail = ok and bool(latest) and parse_version(latest) > parse_version(VERSION)
            self.update_info.update(busy=False, latest=latest, msg=msg, avail=avail, target_tag=tag)
            if not avail:
                self.update_info["overlay"] = False
                try:
                    self.root.grab_release()
                except tk.TclError:
                    pass
        elif kind == "update_progress":
            message, percent = d
            self.update_info.update(busy=True, msg=message, progress=percent, overlay=True)
        elif kind == "update_finished":
            self.update_info.update(busy=False, overlay=False, progress=100, msg=d, error="")
            try:
                self.root.grab_release()
            except tk.TclError:
                pass
            self.toast(d)
        elif kind == "update_installed":
            self.update_info.update(busy=False, overlay=False, progress=100,
                                    msg=f"Update installiert. Sicherung: {Path(d).name}", error="")
            try:
                self.root.grab_release()
            except tk.TclError:
                pass
            
            self.cleanup()
            self.root.after(350, self.root.destroy)
        elif kind == "update_failed":
            self.update_info.update(busy=False, overlay=True, error=str(d), msg="Update fehlgeschlagen")
            try:
                self.root.grab_set()
            except tk.TclError:
                pass
        self.dirty = True

    def toggle_mute(self):
        
        self.muted = not self.muted
        if self.raven:
            self.raven.muted = self.muted
        if GPIO_OK and self.pin_ok["mic"]:
            GPIO.output(MIC_LED, GPIO.LOW if self.muted else GPIO.HIGH)
        self.toast("Mikrofon stumm" if self.muted else "Mikrofon aktiv")
        self.dirty = True

    def goto(self, i):
        if self.editing_name:
            self.stop_edit()
        self.wifi_cancel_pw()
        self.mode_menu = False
        if i != self.page:
            self.page_t0 = time.time()
        self.page, self.dirty = i, True
        self.confirm_until = 0.0
        if i == 2:
            self.chat_T, self.scroll_to_end = -1.0, False     
        if i != 2:
            self.root.focus_set()

    def busy(self):
        return bool(self.raven) and self.raven.state in ("listening", "thinking", "speaking")

    def stop_ai(self):
        if self.raven:
            self.raven.cancel()
        self.dirty = True

    def send_chat(self):
        if self.busy():                       
            return
        text = self.entry.get().strip()
        if not text:
            return
        if not self.raven:
            self.toast("RavenAI ist nicht verfügbar")
        elif self.raven.submit(text):
            self.entry.delete(0, "end")
            self.scroll_to_end = True                 
        else:
            self.toast("RavenAI ist beschäftigt")
        self.dirty = True

    def enter_key(self):
        if self.pw_mode:
            self.wifi_submit()
        elif self.editing_name:
            self.save_name()
        else:
            self.send_chat()

    def load_name(self):
        try:
            return (json.loads(SETTINGS.read_text(encoding="utf-8")).get("name") or DEFAULT_NAME)[:20]
        except Exception:
            return DEFAULT_NAME

    def read_settings(self):
        try:
            data = json.loads(SETTINGS.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def write_settings(self, **extra):
        """Schreibt settings.json, ohne fremde Schluessel zu verlieren."""
        data = self.read_settings()
        data.pop("saver", None)
        data.update(extra)
        try:
            SETTINGS.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            return True
        except Exception:
            return False

    def load_alarms(self):
        out = []
        try:
            for a in self.read_settings().get("alarms", [])[:3]:
                days = [bool(x) for x in a.get("days", [])][:7]
                out.append({"h": int(a["h"]) % 24, "m": int(a["m"]) % 60, "on": bool(a.get("on", True)),
                            "days": days + [False] * (7 - len(days))})
        except Exception:
            pass
        return out

    def save_alarms(self):
        self.alarm_dirty = False
        self.write_settings(alarms=self.alarms)

    def load_location(self):
        ort = str(self.read_settings().get("ort") or "").strip()[:40]
        return ort or (wetter.WOHNORT if wetter else "Wünnewil")

    def start_edit(self, field="name"):
        self.edit_field, self.editing_name, self.active, self.dirty = field, True, self.name_entry, True
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, self.user_name if field == "name" else self.location)
        self.root.after(80, self.name_entry.focus_set)

    def stop_edit(self):
        self.editing_name, self.active, self.dirty = False, self.entry, True
        self.root.focus_set()

    def save_name(self):
        if self.edit_field == "loc":
            self.save_location()
            return
        name = self.name_entry.get().strip()[:20]
        if name:
            self.user_name = name
            if self.raven:
                self.raven.user_name = name
            if self.write_settings(name=name):
                self.toast(f"Gespeichert: {name}")
            else:
                self.toast("Name konnte nicht gespeichert werden")
        self.stop_edit()

    def save_location(self):
        ort = self.name_entry.get().strip()[:40]
        if ort and ort != self.location:
            self.toast("Ort wird gesucht …")
            threading.Thread(target=self.check_location, args=(ort,), daemon=True).start()
        self.stop_edit()

    def check_location(self, ort):
        """Prueft den Ort per Geocoding (Thread) und meldet das Ergebnis ans GUI."""
        try:
            import wetter as w
            name, land = w.parse_ort(ort)
            st = w.standort_suchen(name, land)
            self.q.put(("loc_ok", (ort, f"Wetter-Standort: {st['name']}")))
        except ValueError:
            self.q.put(("toast", "Ort nicht gefunden"))
        except Exception:
            self.q.put(("loc_ok", (ort, "Ort gespeichert (offline, ungeprüft)")))

    def set_location(self, ort, msg):
        self.location = ort
        self.write_settings(ort=ort)
        if self.raven:
            self.raven.location = ort
            self.raven.weather_cache = (0.0, "")          
        self.toast(msg)

    def type_key(self, ch):
        if self.shift:
            ch, self.shift = (ch if ch == "ß" else ch.upper()), False
            self.refresh_keys()
        self.active.insert("end", ch)
        self.active.focus_set()

    def backspace(self):
        n = len(self.active.get())
        if n:
            self.active.delete(n - 1)

    def toggle_shift(self):
        self.shift = not self.shift
        self.refresh_keys()

    def refresh_keys(self):
        """Tastenbeschriftung passend zum Shift-Zustand (Grossbuchstaben anzeigen)."""
        for b, ch in self.kb_letters:
            b.config(text=ch.upper() if self.shift and ch != "ß" else ch)
        if self.shift_btn:
            self.shift_btn.config(bg=ACCENT if self.shift else CARD2)

    def toggle_kb(self):
        self.kb_visible, self.dirty = not self.kb_visible, True

    def cleanup(self):
        self.running = False
        if self.ring_ev:
            self.ring_ev.set()
        if self.raven:
            self.raven.stop()
        if GPIO_OK:
            try:
                if self.pin_ok["mic"]:
                    GPIO.output(MIC_LED, GPIO.HIGH)  
                GPIO.cleanup([VOL_A, VOL_B, BRI_A, BRI_B, SW3])
            except Exception:
                pass

    def quit(self):
        self.cleanup()
        self.root.destroy()

    def shutdown(self):
        if time.time() > self.confirm_until:      
            self.confirm_until, self.dirty = time.time() + 4, True
            return
        self.toast("Fährt herunter …")
        self.cleanup()
        if subprocess.run(["systemctl", "poweroff"]).returncode != 0:
            subprocess.run(["sudo", "shutdown", "-h", "now"])

    def touch(self, *_):
        self.last_input = time.time()

    def wake(self):
        if self.sleeping:
            self.sleeping, self.dirty = False, True
        self.touch()

    def on_click(self, e):
        self.touch()
        if self.page == 3 and self.phase == "main" and not self.update_info.get("overlay"):
            x1, y1, x2, y2 = getattr(self, "gear_view", (0, 0, 0, 0))
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                # Wait until release before invoking a button. A touchscreen swipe
                # inside the settings viewport must scroll, not activate the card.
                self.gear_touch_start = (e.x, e.y, self.gear_off)
                self.gear_touch_moved = False
                return
        self._dispatch_click(e)

    def _dispatch_click(self, e):
        if self.update_info.get("overlay"):
            if self.update_info.get("error"):
                for x1, y1, x2, y2, fn in self.hits:
                    if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                        fn(e)
                        return
            return
        if self.sleeping:
            self.wake()
            return
        for x1, y1, x2, y2, fn in self.hits:
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                fn(e)
                return
        for x1, y1, x2, y2, fn in self.sliders:
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                self.drag = fn
                fn(e)
                return

    def on_drag_motion(self, e):
        if self.gear_touch_start is not None:
            start_x, start_y, start_off = self.gear_touch_start
            threshold = max(8 * self.u, 8)
            if not self.gear_touch_moved and abs(e.y - start_y) >= threshold:
                self.gear_touch_moved = True
            if self.gear_touch_moved:
                self.gear_off = max(0.0, min(self.gear_max_off, start_off + start_y - e.y))
                self.dirty = True
            return
        if self.drag:
            self.drag(e)

    
    def tick(self):
        if self.cv.winfo_width() < 100:
            self.root.after(50, self.tick)
            return
        now = time.time()
        if self.t0 is None:
            self.t0 = now
        try:
            while True:
                self.handle(self.q.get_nowait())
        except queue.Empty:
            pass
        if self.phase == "splash" and now - self.t0 >= SPLASH_SEC:
            self.phase, self.dirty, self.main_t0 = "main", True, now
        if self.osd_text and now > self.osd_until:
            self.osd_text, self.dirty = "", True
        self.check_timers(now)
        if now >= self.cursor_check_at:
            self.update_cursor()
        if now >= self.important_check_at:
            self.check_important_update_async()
        if now - self.net_t > 5:
            self.net_t, ns = now, net_state()
            if ns != self.net:
                self.net, self.dirty = ns, True
        if self.hold and now >= self.hold[1]:             
            self.hold[0]()
            self.hold[1], self.hold[2], self.dirty = now + (0.11 if self.hold[2] < 8 else 0.06), self.hold[2] + 1, True
        if (self.phase == "main" and self.page == 0 and self.clock_tab == 0
                and self.hint_index(now) != self.hint_idx):
            self.dirty = True
        rs = self.raven.state if self.raven else "idle"
        if self.raven:
            self.raven.muted = self.muted or bool(self.ring)   
            self.raven.speak_enabled = self.speak_on           
        if rs in ("listening", "thinking", "speaking"):        
            self.touch()
            if self.sleeping:
                self.wake()
        if (self.standby_on and not self.sleeping and self.phase == "main" and not self.ring and rs == "idle"
                and now - self.last_input > self.standby_min * 60):
            self.sleeping, self.dirty = True, True
        if self.page == 3 and self.stab == 1 and not self.pw_mode and not self.sleeping and now - self.wifi["t"] > 25:
            self.wifi_scan()
        anim = rs in ("listening", "thinking", "speaking")
        if anim or rs != self.prev_rs:
            self.dirty = True
        self.prev_rs = rs
        if self.confirm_until and now > self.confirm_until:
            self.confirm_until, self.dirty = 0.0, True
        if self.phase == "splash" or self.dirty or int(now) != self.last_sec:
            self.last_sec = int(now)
            self.redraw(now)
            if self.need_frames:                          
                self.dirty = True
        voice = anim and self.raven.source == "voice"
        asleep = self.sleeping and self.av.get("sleep", 0.0) > 0.999
        if self.need_frames or self.phase == "splash":
            delay = ANIM_MS
        elif asleep:
            delay = 250
        else:
            delay = 66 if voice else (100 if anim else 50)
        self.root.after(delay, self.tick)

    def redraw(self, now):
        self.dirty = False
        self.dt = max(0.001, min(0.08, now - self.last_draw)) if self.prev_anim else 0.03   
        self.last_draw, self.now, self.need_frames = now, now, False
        self.cv.fade = 1.0
        w, h = self.cv.winfo_width(), self.cv.winfo_height()
        if (w, h) != self.size_drawn:
            self.w, self.h, self.size_drawn = w, h, (w, h)
            self.u = max(0.7, min(w, h) / 720)
            self.load_image()
            self.entry.config(font=self.f(20, False))
            self.name_entry.config(font=self.f(24, False))
            self.pw_entry.config(font=self.f(24, False))
            px = max(9, int(21 * self.u))
            self.cfont = tkfont.Font(root=self.root, family="DejaVu Sans", size=-px)
            self.cfont_t, self.wrap_cache = ("DejaVu Sans", -px), {}
            self.draw_bg()
        self.cv.delete("dyn")
        self.hits, self.sliders = [], []
        if self.phase == "splash":
            self.hide_win("entry_win")
            self.hide_win("kb_win")
            self.draw_splash(now)
        else:
            self.draw_main()
        if self.update_info.get("overlay"):
            self.draw_update_overlay()
        self.prev_anim = self.need_frames

    
    def f(self, n, bold=True, mono=False):
        fam = "DejaVu Sans Mono" if mono else "DejaVu Sans"
        return (fam, -max(9, int(n * self.u)), "bold" if bold else "normal")

    def tr(self, text):
        # Fixed interface copy is centralized in i18n.py for fast language switching.
        # Translation entries are loaded from the installed picontrol/i18n.py module.
        # Catalog changes are included in the matching pre-release archive.
        # English is also the default for Raven speech recognition and voice output.
        # Profile and weather settings use the same language catalog as every other page.
        # Keep Raven's fallback language aligned with the GUI default.
        # Network and updater status messages are translated through the same catalog.
        try:
            from i18n import translate
        except ImportError:
            try:
                from .i18n import translate
            except ImportError:
                return str(text)
        return translate(text, self.voice_language)

    def format_date(self, dt):
        """Render the calendar date in the currently selected interface language."""
        day = self.tr(DAYS[dt.weekday()])
        month = self.tr(MONTHS[dt.month - 1])
        if self.voice_language == "en":
            return f"{day}, {month} {dt.day}, {dt.year}"
        if self.voice_language in ("fr", "it"):
            return f"{day} {dt.day} {month} {dt.year}"
        return f"{day}, {dt.day}. {month} {dt.year}"

    def txt(self, x, y, text, color, size, bold=True, anchor="center", mono=False):
        text = self.tr(text)
        self.cv.create_text(x, y, text=text, fill=color, font=self.f(size, bold, mono),
                            anchor=anchor, tags="dyn")

    def rrect(self, x1, y1, x2, y2, r, **kw):
        r = max(1, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
               x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.cv.create_polygon(pts, smooth=True, tags="dyn", **kw)

    def load_image(self):
        self.img_full = self.img_mark = self.img_splash = None
        if not LOGO.is_file():
            return
        
        if Image and ImageTk:
            try:
                source = Image.open(LOGO).convert("RGBA")
                splash = source.copy()
                splash.thumbnail((max(1, int(self.w * 0.90)), max(1, int(self.h * 0.58))),
                                 Image.LANCZOS)
                self.img_splash = ImageTk.PhotoImage(splash)
                mark = source.crop((int(source.width * 0.31), int(source.height * 0.159),
                                    int(source.width * 0.688), int(source.height * 0.475))).convert("RGB")
                mark = Image.composite(mark, Image.new("RGB", mark.size, RAIL),
                                       mark.convert("L").point(lambda v: min(255, v * 3)))
                mw = int(max(84, min(self.w, self.h) * 0.16) * 0.72)
                self.img_mark = ImageTk.PhotoImage(mark.resize(
                    (max(1, mw), max(1, int(mw * mark.height / mark.width))), Image.LANCZOS))
                return
            except Exception:
                self.img_mark = self.img_splash = None
        try:
            raw = tk.PhotoImage(file=str(LOGO))
            max_w, max_h = max(1, int(self.w * 0.90)), max(1, int(self.h * 0.58))
            factor = max(1, math.ceil(raw.width() / max_w), math.ceil(raw.height() / max_h))
            self.img_full = raw
            self.img_splash = raw.subsample(factor, factor)
        except Exception:
            self.img_full = self.img_splash = None

    def show_win(self, attr, widget, x, y, w, h):
        item = getattr(self, attr)
        if item is None:
            setattr(self, attr, self.cv.create_window(x, y, window=widget, anchor="nw", width=w, height=h))
        else:
            self.cv.coords(item, x, y)
            self.cv.itemconfigure(item, width=w, height=h, state="normal")

    def hide_win(self, attr):
        item = getattr(self, attr)
        if item is not None:
            self.cv.itemconfigure(item, state="hidden")

    def on_release(self, e):
        if self.gear_touch_start is not None:
            moved = self.gear_touch_moved
            self.gear_touch_start, self.gear_touch_moved = None, False
            if not moved:
                self._dispatch_click(e)
        self.drag = self.scroll_ref = self.gear_drag_ref = self.hold = None
        if self.alarm_dirty:
            self.save_alarms()

    def wheel(self, d, e=None):
        if self.update_info.get("overlay") or self.phase != "main":
            return
        if self.page == 2:
            self.scroll_to_end = False
            self.chat_off, self.dirty = max(0.0, self.chat_off + d * 70 * self.u), True
        elif self.page == 3 and self.gear_max_off > 0:
            if e is not None:
                x1, y1, x2, y2 = getattr(self, "gear_view", (0, 0, self.w, self.h))
                if not (x1 <= e.x <= x2 and y1 <= e.y <= y2):
                    return
            self.gear_off = max(0.0, min(self.gear_max_off, self.gear_off - d * 56 * self.u))
            self.dirty = True

    def ask_quick(self, text):
        if self.raven and self.raven.submit(text):
            self.scroll_to_end, self.dirty = True, True
        else:
            self.toast("RavenAI ist gerade nicht bereit")

    def draw_bg(self):
        cv, W, H = self.cv, self.w, self.h
        cv.delete("bg")
        n = 32
        for k in range(n):
            cv.create_rectangle(0, H * k / n, W, H * (k + 1) / n + 1, outline="", tags="bg",
                                fill=mix("#141a26", "#0b0a10", k / (n - 1)))
        cv.tag_lower("bg")

    def icon(self, name, cx, cy, s, col, bg):
        cv, w = self.cv, max(3, int(s * 0.16))

        def line(*pts):
            cv.create_line(*pts, fill=col, width=w, capstyle="round", joinstyle="round", tags="dyn")

        def arc(x1, y1, x2, y2, st, ex):
            cv.create_arc(x1, y1, x2, y2, start=st, extent=ex, style="arc", outline=col, width=w, tags="dyn")

        if name == "clock":
            cv.create_oval(cx - s, cy - s, cx + s, cy + s, outline=col, width=w, tags="dyn")
            line(cx, cy, cx, cy - s * 0.6)
            line(cx, cy, cx + s * 0.45, cy + s * 0.25)
        elif name == "sliders":
            for yy, xx in ((-0.6, -0.3), (0.0, 0.4), (0.6, -0.1)):
                line(cx - s, cy + yy * s, cx + s, cy + yy * s)
                kx, ky, r = cx + xx * s, cy + yy * s, s * 0.24
                cv.create_oval(kx - r, ky - r, kx + r, ky + r, fill=bg, outline=col, width=w, tags="dyn")
        elif name == "chat":
            self.rrect(cx - s, cy - s * 0.8, cx + s, cy + s * 0.45, s * 0.35, fill="", outline=col, width=w)
            line(cx - s * 0.5, cy + s * 0.45, cx - s * 0.6, cy + s * 0.95, cx - s * 0.1, cy + s * 0.45)
            for k in (-0.4, 0, 0.4):
                cv.create_oval(cx + k * s - 2, cy - s * 0.2 - 2, cx + k * s + 2, cy - s * 0.2 + 2,
                               fill=col, outline=col, tags="dyn")
        elif name == "gear":
            for k in range(8):
                a = math.pi * k / 4
                line(cx + math.cos(a) * s * 0.75, cy + math.sin(a) * s * 0.75,
                     cx + math.cos(a) * s * 1.05, cy + math.sin(a) * s * 1.05)
            cv.create_oval(cx - s * 0.72, cy - s * 0.72, cx + s * 0.72, cy + s * 0.72, outline=col, width=w, tags="dyn")
            cv.create_oval(cx - s * 0.3, cy - s * 0.3, cx + s * 0.3, cy + s * 0.3, outline=col, width=w, tags="dyn")
        elif name == "speaker":
            cv.create_polygon(cx - s, cy - s * 0.35, cx - s * 0.4, cy - s * 0.35, cx + s * 0.15, cy - s * 0.8,
                              cx + s * 0.15, cy + s * 0.8, cx - s * 0.4, cy + s * 0.35, cx - s, cy + s * 0.35,
                              fill=col, outline=col, tags="dyn")
            arc(cx - s * 0.3, cy - s * 0.55, cx + s * 0.7, cy + s * 0.55, -50, 100)
            arc(cx - s * 0.3, cy - s * 0.95, cx + s * 1.15, cy + s * 0.95, -50, 100)
        elif name == "sun":
            r = s * 0.42
            cv.create_oval(cx - r, cy - r, cx + r, cy + r, fill=col, outline=col, tags="dyn")
            for k in range(8):
                a = math.pi * k / 4
                line(cx + math.cos(a) * s * 0.7, cy + math.sin(a) * s * 0.7,
                     cx + math.cos(a) * s * 1.0, cy + math.sin(a) * s * 1.0)
        elif name == "mic":
            cv.create_line(cx, cy - s * 0.55, cx, cy + s * 0.05, width=s * 0.7, capstyle="round", fill=col, tags="dyn")
            arc(cx - s * 0.7, cy - s * 0.45, cx + s * 0.7, cy + s * 0.55, 180, 180)
            line(cx, cy + s * 0.55, cx, cy + s * 0.95)
        elif name == "user":
            cv.create_oval(cx - s * 0.4, cy - s * 0.95, cx + s * 0.4, cy - s * 0.15, outline=col, width=w, tags="dyn")
            arc(cx - s * 0.95, cy + s * 0.1, cx + s * 0.95, cy + s * 1.9, 0, 180)
        elif name in ("wifi", "nonet"):
            by = cy + s * 0.75
            for k in (0.55, 1.0, 1.45):
                arc(cx - s * k, by - s * k, cx + s * k, by + s * k, 45, 90)
            cv.create_oval(cx - w * 0.8, by - w * 0.8, cx + w * 0.8, by + w * 0.8, fill=col, outline=col, tags="dyn")
            if name == "nonet":
                cv.create_line(cx - s * 1.0, cy - s * 0.9, cx + s * 1.0, cy + s * 0.9, fill=ACCENT, width=w,
                               capstyle="round", tags="dyn")
        elif name == "lan":
            bw = s * 0.45
            self.rrect(cx - bw, cy - s, cx + bw, cy - s * 0.3, 2, fill="", outline=col, width=w)
            line(cx, cy - s * 0.3, cx, cy + s * 0.15)
            line(cx - s * 0.8, cy + s * 0.15, cx + s * 0.8, cy + s * 0.15)
            for sx in (-0.8, 0.8):
                line(cx + sx * s, cy + s * 0.15, cx + sx * s, cy + s * 0.3)
                self.rrect(cx + sx * s - bw * 0.8, cy + s * 0.3, cx + sx * s + bw * 0.8, cy + s, 2, fill="", outline=col, width=w)
        elif name == "pin":
            r = s * 0.5
            cv.create_oval(cx - r, cy - s * 0.95, cx + r, cy + s * 0.05, outline=col, width=w, tags="dyn")
            line(cx - r * 0.85, cy - s * 0.2, cx, cy + s * 1.0, cx + r * 0.85, cy - s * 0.2)
        else:  
            arc(cx - s * 0.9, cy - s * 0.9, cx + s * 0.9, cy + s * 0.9, 115, 310)
            line(cx, cy - s * 1.0, cx, cy - s * 0.1)

    def nav_icon(self, name, cx, cy, s, col):
        cv = self.cv
        width = max(2, int(s * 0.10))

        def line(*points):
            cv.create_line(*points, fill=col, width=width, capstyle="round",
                           joinstyle="round", tags="dyn")

        if name == "clock":
            cv.create_oval(cx - s * 0.78, cy - s * 0.78, cx + s * 0.78, cy + s * 0.78,
                           outline=col, width=width, tags="dyn")
            line(cx, cy, cx, cy - s * 0.43)
            line(cx, cy, cx + s * 0.34, cy + s * 0.20)
        elif name == "sliders":
            for i, offset in enumerate((-0.5, 0, 0.5)):
                xx = cx + offset * s
                line(xx, cy - s * 0.72, xx, cy + s * 0.72)
                ky = cy + (-0.22 if i == 0 else 0.28 if i == 1 else -0.05) * s
                r = s * 0.15
                cv.create_oval(xx - r, ky - r, xx + r, ky + r,
                               fill=RAIL, outline=col, width=width, tags="dyn")
        elif name == "gear":
            cv.create_oval(cx - s * 0.58, cy - s * 0.58, cx + s * 0.58, cy + s * 0.58,
                           outline=col, width=width, tags="dyn")
            cv.create_oval(cx - s * 0.20, cy - s * 0.20, cx + s * 0.20, cy + s * 0.20,
                           outline=col, width=width, tags="dyn")
            for i in range(8):
                angle = math.pi * i / 4
                line(cx + math.cos(angle) * s * 0.68, cy + math.sin(angle) * s * 0.68,
                     cx + math.cos(angle) * s * 0.94, cy + math.sin(angle) * s * 0.94)
        elif name == "chat":
            self.rrect(cx - s * 0.78, cy - s * 0.58, cx + s * 0.78, cy + s * 0.46,
                       s * 0.22, fill="", outline=col, width=width)
            line(cx - s * 0.38, cy + s * 0.44, cx - s * 0.52, cy + s * 0.78,
                 cx - s * 0.06, cy + s * 0.46)
            for offset in (-0.32, 0, 0.32):
                r = s * 0.05
                px = cx + offset * s
                cv.create_oval(px - r, cy - r, px + r, cy + r,
                               fill=col, outline=col, tags="dyn")
        elif name == "power":
            radius = s * 0.76
            points = []
            for step in range(49):
                angle = math.radians(315 + step * 270 / 48)
                points.extend((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
            cv.create_line(*points, fill=col, width=width, capstyle="round",
                           joinstyle="round", tags="dyn")
            line(cx, cy - s * 1.02, cx, cy + s * 0.02)

    def chip(self, x1, y, w, text, icon, color, fn=None):
        u, h = self.u, 54 * self.u
        self.rrect(x1, y - h / 2, x1 + w, y + h / 2, h / 2, fill=CARD2, outline=LINE, width=1)
        self.icon(icon, x1 + 34 * u, y, 11 * u, color, CARD2)
        self.txt(x1 + 62 * u, y, text, TEXT, 20, False, "w")
        if fn:
            self.hits.append((x1, y - h / 2, x1 + w, y + h / 2, fn))

    
    def draw_splash(self, now):
        W, H, u = self.w, self.h, self.u
        p = min(1.0, (now - self.t0) / SPLASH_SEC)
        if self.img_splash:
            
            self.cv.create_image(W / 2, H * 0.31, image=self.img_splash, tags="dyn")
        else:
            self.txt(W / 2, H * 0.27, "PiControl 01", TEXT, 48, True)
        n = len(self.checks)
        for i, (name, ok) in enumerate(self.checks[:min(n, int(p * (n + 1)))]):
            y = H * 0.68 + i * 24 * u
            self.txt(W / 2 - 190 * u, y, self.tr(name), TEXT, 16, False, "w")
            self.txt(W / 2 + 190 * u, y, "OK" if ok else "FEHLT", TEXT if ok else AMBER, 16, True, "e")
        x1, x2, y = W * 0.25, W * 0.75, H * 0.93
        self.rrect(x1, y, x2, y + 8 * u, 4 * u, fill=CARD2)
        if p > 0.02:
            self.rrect(x1, y, x1 + (x2 - x1) * p, y + 8 * u, 4 * u, fill=ACCENT)

    def ease(self, key, target, rate=14.0, init=None):
        """Weicher Wert, der dem Ziel zustrebt (unabhaengig von der Bildrate)."""
        v = self.av.get(key, target if init is None else init)
        d = target - v
        if abs(d) < 0.004:
            v = target
        else:
            v += d * (1 - math.exp(-rate * self.dt))
            self.need_frames = True
        self.av[key] = v
        return v

    @contextmanager
    def anim_scope(self, e, rise=12.0, to=PANEL):
        """Alles, was im Block gezeichnet wird, blendet ein (e: 0..1) und gleitet dabei um 'rise' Pixel."""
        cv = self.cv
        if e >= 0.999:
            yield
            return
        self.need_frames = True
        old, old_to = cv.fade, cv.fade_to
        mark = cv.create_line(0, 0, 0, 0, tags="dyn")
        cv.fade, cv.fade_to = old * max(0.0, e), to
        try:
            yield
        finally:
            cv.fade, cv.fade_to = old, old_to
            end = cv.create_line(0, 0, 0, 0, tags="dyn")
            dy = (1 - e) * rise * self.u
            if abs(dy) > 0.5:
                for i in range(mark + 1, end):
                    cv.move(i, 0, dy)

    def draw_taskbar(self, x1, y1, x2, bh):
        u, ym = self.u, y1 + bh / 2
        self.rrect(x1, y1, x2, y1 + bh, bh / 2, fill=RAIL, outline=LINE, width=1)
        self.txt(x1 + 28 * u, ym, datetime.now().strftime("%H:%M"), TEXT, 22, True, "w")
        active = self.tm_state != "idle"
        if active:
            self.tbox_text = self.fmt_hms(self.tm_remaining())
        at = self.ease("tbox", 1.0 if active else 0.0, 14.0, 0.0)
        if at > 0.02:                                     
            tx, run, text = x1 + 28 * u + 82 * u, self.tm_state == "run", self.tbox_text
            bw, bxh = (50 + len(text) * 13) * u, bh - 14 * u
            fill, fg = (ACCENT, "white") if run else (AMBER, BG)
            with self.anim_scope(at, 8, RAIL):
                self.rrect(tx, ym - bxh / 2, tx + bw, ym + bxh / 2, bxh / 2, fill=fill, outline="")
                self.icon("clock", tx + 22 * u, ym, 7 * u, fg, fill)
                self.txt(tx + 40 * u, ym, text, fg, 17, True, "w", True)
            if active:
                self.hits.append((tx, ym - bxh / 2, tx + bw, ym + bxh / 2,
                                  lambda e: (self.goto(0), self.set_tab(2))))
        nx = x2 - 40 * u                                  
        self.icon({"lan": "lan", "wifi": "wifi"}.get(self.net, "nonet"), nx, ym, 11 * u,
                  TEXT if self.net != "none" else DIM, RAIL)
        bx2, bwid, bht = nx - 36 * u, 40 * u, 20 * u
        bx1, by1 = bx2 - bwid, ym - bht / 2
        self.rrect(bx1, by1, bx2, by1 + bht, 5 * u, fill="", outline=DIM if self.battery is None else TEXT, width=2)
        self.rrect(bx2 + 2 * u, ym - 5 * u, bx2 + 6 * u, ym + 5 * u, 2 * u, fill=DIM)
        if self.battery is None:                          
            self.txt(bx1 - 10 * u, ym, "--%", DIM, 16, False, "e")
        else:
            pct = max(0, min(100, self.battery))
            col = ACCENT if pct < 20 else TEXT
            if pct > 3:
                self.rrect(bx1 + 3 * u, by1 + 3 * u, bx1 + 3 * u + (bwid - 6 * u) * pct / 100, by1 + bht - 3 * u,
                           3 * u, fill=col)
            self.txt(bx1 - 10 * u, ym, f"{pct}%", col, 16, False, "e")

    def draw_saver_clock(self, a):
        if a < 0.01:
            return
        cv, W, H, dt = self.cv, self.w, self.h, datetime.now()
        cv.fade, cv.fade_to = a, BG
        size = max(24, int(min(W * 0.29, H * 0.58)))
        if not hasattr(self, "saver_main_font"):
            self.saver_main_font = tkfont.Font(root=self.root, family="DejaVu Sans Mono", size=-size, weight="bold")
        else:
            self.saver_main_font.configure(size=-size)
        cv.create_text(W / 2, H / 2, text=dt.strftime("%H:%M"), anchor="center",
                       fill=TEXT, tags="dyn", font=self.saver_main_font)

    
    def draw_main(self):
        W, H, u, cv, now = self.w, self.h, self.u, self.cv, self.now
        intro = ease_out((now - self.main_t0) / 0.6)
        sp = self.ease("sleep", 1.0 if self.sleeping else 0.0, 7.0, 0.0)    
        if sp > 0.001:
            if self.sleeping:
                for attr in WINS:
                    self.hide_win(attr)
            if sp >= 0.5:
                self.draw_saver_clock((sp - 0.5) * 2)
                return
            intro = min(intro, 1 - sp * 2)
        if intro < 1:                                     
            cv.fade, cv.fade_to, self.need_frames = intro, BG, True
        pad, rw = int(min(W, H) * 0.025), max(84, int(min(W, H) * 0.16))
        bar_h = 46 * u
        top = pad + bar_h + 10 * u                        
        self.draw_taskbar(pad, pad, W - pad, bar_h)
        self.rrect(pad, top, pad + rw, H - pad, 30 * u, fill=RAIL, outline=LINE, width=1)
        y0 = top + 16 * u
        if self.img_mark:
            self.cv.create_image(pad + rw / 2, y0 + self.img_mark.height() / 2, image=self.img_mark, tags="dyn")
            y0 += self.img_mark.height() + 16 * u
        slot = (H - pad - y0 - 6 * u) / 5
        npos = self.ease("nav", float(self.page), 13.0, float(self.page))   
        hbg, hy = mix(ACCENT, RAIL, 0.84), y0 + slot * (npos + 0.5)
        self.rrect(pad + 10 * u, hy - slot * 0.42, pad + rw - 10 * u, hy + slot * 0.42, 24 * u, fill=hbg)
        self.rrect(pad + 3 * u, hy - slot * 0.16, pad + 8 * u, hy + slot * 0.16, 3 * u, fill=ACCENT)
        for i, name in enumerate(PAGES):
            cx, cy = pad + rw / 2, y0 + slot * (i + 0.5)
            near = max(0.0, 1 - abs(i - npos))
            col = mix(DIM, ACCENT, near)
            self.nav_icon(name, cx, cy - 9 * u, min(rw, slot) * 0.2, col)
            self.txt(cx, cy + slot * 0.29, LABELS[i], col, 13, near > 0.5)
            self.hits.append((pad, cy - slot / 2, pad + rw, cy + slot / 2, lambda e, i=i: self.goto(i)))
        px1, py1, px2, py2 = pad * 2 + rw, top, W - pad, H - pad
        self.rrect(px1, py1, px2, py2, 30 * u, fill=PANEL, outline=LINE, width=1)
        want_kb = (self.page == 2 and self.kb_visible) or (self.page == 3 and (self.editing_name or self.pw_mode))
        self.ease("kb", 1.0 if want_kb else 0.0, 15.0, 0.0)        
        pt = now - self.page_t0
        with self.anim_scope(ease_out(pt / 0.3), 16):              
            getattr(self, "page_" + PAGES[self.page])(px1, py1, px2, py2)
            if self.page != 2:
                self.hide_win("entry_win")
            if self.page != 3:
                self.hide_win("name_win")
                self.hide_win("pw_win")
            if self.page not in (2, 3):
                self.hide_win("kb_win")
            self.txt(px1 + 38 * u, py1 + 44 * u, TITLES[self.page], TEXT, 24, True, "w")
            self.rrect(px1 + 38 * u, py1 + 68 * u, px1 + 78 * u, py1 + 72 * u, 2 * u, fill=ACCENT)
            self.draw_status(px2 - 38 * u, py1 + 44 * u)
        cv.fade = 1.0
        ao = self.ease("osd", 1.0 if (self.osd_text and self.page in (2, 3, 4)) else 0.0, 18.0, 0.0)
        if ao > 0.02:
            cx = (px1 + px2) / 2
            available_w = max(160 * u, px2 - px1 - 40 * u)
            osd_font = tkfont.Font(root=self.root, family="DejaVu Sans",
                                   size=-max(9, int(20 * u)))
            text_limit = max(120 * u, available_w - 44 * u)
            lines, _ = self.wrap(str(self.osd_last), text_limit)
            line_h = osd_font.metrics("linespace")
            max_h = max(52 * u, min(220 * u, (py2 - py1) * 0.36))
            max_lines = max(1, int((max_h - 24 * u) / line_h))
            if len(lines) > max_lines:
                lines = lines[:max_lines]
                lines[-1] = lines[-1].rstrip(" .") + "…"
            text_w = max((osd_font.measure(line) for line in lines), default=0)
            bubble_w = min(available_w, max(180 * u, text_w + 44 * u))
            bubble_h = max(52 * u, len(lines) * line_h + 24 * u)
            oy = py1 + 12 * u
            with self.anim_scope(ao, -20):
                self.rrect(cx - bubble_w / 2, oy, cx + bubble_w / 2, oy + bubble_h,
                           bubble_h / 2, fill=CARD2, outline=ACCENT, width=2)
                cv.create_text(cx, oy + bubble_h / 2, text="\n".join(lines), fill=TEXT,
                               font=osd_font, justify="center", tags="dyn")
        rv = self.raven
        if rv and rv.state in ("listening", "thinking", "speaking") and rv.source == "voice":
            self.draw_raven()
        if self.ring:
            self.draw_ring()
            for attr in WINS:
                self.hide_win(attr)

    def draw_status(self, x, y):
        rv, parts = self.raven, []
        if rv is None:
            parts.append(("RavenAI aus", DIM))
        elif rv.state == "loading":
            parts.append(("RavenAI lädt …", AMBER))
        elif rv.error:
            parts.append(("RavenAI: Fehler", AMBER))
        elif getattr(rv, "status_note", ""):
            parts.append((rv.status_note, DIM))
        if self.muted:
            parts.insert(0, ("Mikrofon stumm", ACCENT))
        for text, color in reversed(parts):
            self.txt(x, y, text, color, 16, False, "e")
            x -= len(text) * 10 * self.u + 34 * self.u

    def hint_index(self, now):
        return int(now // 12) % len(HINTS)

    def set_tab(self, i):
        if i != self.clock_tab:
            self.clock_tab, self.dirty = i, True

    def sub_fade(self, page_key, key):
        """0..1-Fortschritt, der bei jedem Wechsel von 'key' neu startet (Reiterwechsel)."""
        k = self.sub_modes.get(page_key)
        if k is None or k[0] != key:
            self.sub_modes[page_key] = k = (key, self.now if k is not None else -9.0)
        return ease_out((self.now - k[1]) / 0.26)

    def tab_bar(self, x1, x2, cy, labels, key, cur, fn, dots=None):
        """Reiterleiste mit gleitender Markierung."""
        u, cv = self.u, self.cv
        bh = 44 * u
        by, tw = cy - bh / 2, (x2 - x1) / len(labels)
        self.rrect(x1, by, x2, by + bh, bh / 2, fill=CARD2, outline=LINE, width=1)
        pos = self.ease(key, float(cur), 14.0, float(cur))
        self.rrect(x1 + 4 * u + tw * pos, by + 4 * u, x1 + tw * (pos + 1) - 4 * u, by + bh - 4 * u,
                   (bh - 8 * u) / 2, fill=ACCENT)
        for i, name in enumerate(labels):
            near = max(0.0, 1 - abs(i - pos))
            dot = bool(dots and dots[i])
            tcx = x1 + tw * (i + 0.5)
            self.txt(tcx + (8 * u if dot else 0), cy, name, mix(DIM, "#ffffff", near), 17, near > 0.5)
            if dot:
                dx, r = tcx + 8 * u - len(name) * 5.2 * u - 12 * u, 4 * u
                cv.create_oval(dx - r, cy - r, dx + r, cy + r, fill=mix(ACCENT, "#ffffff", near), outline="", tags="dyn")
            self.hits.append((x1 + tw * i, by, x1 + tw * (i + 1), by + bh, lambda e, i=i: fn(i)))

    def page_clock(self, px1, py1, px2, py2):
        u = self.u
        cx = (px1 + px2) / 2
        bx = px1 + 190 * u                                
        self.tab_bar(bx, bx + 4 * 124 * u, py1 + 44 * u, CLOCK_TABS, "tab", self.clock_tab, self.set_tab,
                     dots=(False, self.sw_run, self.tm_state != "idle", any(a["on"] for a in self.alarms)))
        ytop, ybot = py1 + 80 * u, py2 - 128 * u
        key = str(self.clock_tab) + (("i" if self.tm_state == "idle" else "a") if self.clock_tab == 2 else "")
        with self.anim_scope(self.sub_fade("clock", key), 12):                
            (self.tab_clock, self.tab_stopwatch, self.tab_timer, self.tab_alarm)[self.clock_tab](px1, ytop, px2, ybot)
        cw, gap = 190 * u, 18 * u
        x0, y = cx - (3 * cw + 2 * gap) / 2, py2 - 100 * u
        go = lambda e: self.goto(1)
        self.chip(x0, y, cw, f"{self.volume}%", "speaker", TEXT, go)
        self.chip(x0 + cw + gap, y, cw, f"{self.brightness}%", "sun", AMBER, go)
        self.chip(x0 + 2 * (cw + gap), y, cw, "Stumm" if self.muted else "Aktiv", "mic",
                  ACCENT if self.muted else TEXT, go)
        note = self.errors[0] if self.errors else (self.raven.error if self.raven else "")
        if note:
            self.txt(cx, py2 - 52 * u, note[:110], AMBER, 14, False)

    def tab_clock(self, px1, y1, px2, y2):
        u, now, cv, dt = self.u, self.now, self.cv, datetime.now()
        cx, rh = (px1 + px2) / 2, y2 - y1
        size = int(min((px2 - px1) * 0.24, rh * 0.44))
        sec = int(size * 0.5)
        cy = y1 + rh * 0.46
        h = dt.hour
        greet = "Gute Nacht" if h < 5 or h >= 22 else "Guten Morgen" if h < 11 else "Guten Tag" if h < 17 else "Guten Abend"
        self.txt(cx, cy - size * 0.78, f"{self.tr(greet)}, {self.user_name}", ACCENT, 26)
        main_font = ("DejaVu Sans Mono", -size, "bold")
        sec_font = ("DejaVu Sans Mono", -sec, "bold")
        main_id = cv.create_text(cx - 26 * u, cy, text=dt.strftime("%H:%M"), anchor="center",
                                  fill=TEXT, tags="dyn", font=main_font)
        bbox = cv.bbox(main_id)
        sec_x = (bbox[2] + 28 * u) if bbox else (cx + size * 1.55 + 28 * u)
        sec_y = bbox[3] if bbox else (cy + size * 0.35)
        cv.create_text(sec_x, sec_y, text=dt.strftime("%S"), anchor="sw",
                       fill=ACCENT, tags="dyn", font=sec_font)
        self.txt(cx, cy + size * 0.66, self.format_date(dt), DIM, 28, False)
        
        idx = self.hint_index(now)
        if self.hint_idx is None or now - self.hint_seen > 1.5:
            self.hint_idx, self.hint_t0 = idx, -9.0
        elif idx != self.hint_idx:
            self.hint_prev, self.hint_idx, self.hint_t0 = self.hint_idx, idx, now
        self.hint_seen = now
        p, hy, base = ease_out((now - self.hint_t0) / 0.8), cy + size * 0.66 + 42 * u, mix(DIM, ACCENT, 0.35)
        if p < 1 and self.hint_prev is not None:
            self.need_frames = True
            self.txt(cx, hy - 14 * u * p, HINTS[self.hint_prev], mix(base, PANEL, p), 20, False)
            self.txt(cx, hy + 14 * u * (1 - p), HINTS[idx], mix(base, PANEL, 1 - p), 20, False)
        else:
            self.txt(cx, hy, HINTS[idx], base, 20, False)

    
    def start_hold(self, fn):
        fn()
        self.hold, self.dirty = [fn, time.time() + 0.45, 0], True

    def pill(self, x1, y1, x2, y2, label, fill, fg, fn=None, outline=LINE, size=20):
        self.rrect(x1, y1, x2, y2, (y2 - y1) / 2, fill=fill, outline=outline, width=2 if outline == ACCENT else 1)
        self.txt((x1 + x2) / 2, (y1 + y2) / 2, label, fg, size)
        if fn:
            self.hits.append((x1, y1, x2, y2, lambda e, f=fn: f()))

    def arrow_btn(self, cx, cy, up, fn):
        u, r = self.u, 24 * self.u
        self.cv.create_oval(cx - r, cy - r, cx + r, cy + r, fill=CARD2, outline=LINE, width=1, tags="dyn")
        s = -1 if up else 1
        self.cv.create_line(cx - 10 * u, cy - s * 4 * u, cx, cy + s * 5 * u, cx + 10 * u, cy - s * 4 * u,
                            fill=ACCENT, width=4, capstyle="round", joinstyle="round", tags="dyn")
        self.hits.append((cx - r - 6 * u, cy - r - 6 * u, cx + r + 6 * u, cy + r + 6 * u,
                          lambda e: self.start_hold(fn)))

    def time_editor(self, cx, cy, big, left, right, fl, fr, labels=None):
        """Zwei Ziffernpaare mit Pfeilen (Halten = schnell). fl/fr bekommen +1 oder -1."""
        u = self.u
        dx, gy = big * 1.05, big * 0.62 + 32 * u
        fnt = ("DejaVu Sans Mono", -int(big), "bold")
        self.cv.create_text(cx - dx, cy, text=left, fill=TEXT, font=fnt, tags="dyn")
        self.cv.create_text(cx, cy - big * 0.04, text=":", fill=ACCENT, font=fnt, tags="dyn")
        self.cv.create_text(cx + dx, cy, text=right, fill=TEXT, font=fnt, tags="dyn")
        for k, (x, f) in enumerate(((cx - dx, fl), (cx + dx, fr))):
            self.arrow_btn(x, cy - gy, True, lambda f=f: f(1))
            self.arrow_btn(x, cy + gy, False, lambda f=f: f(-1))
            if labels:
                self.txt(x, cy + gy + 44 * u, labels[k], DIM, 15, False)

    
    def sw_now(self):
        return self.sw_acc + (time.monotonic() - self.sw_t0 if self.sw_run else 0.0)

    def sw_toggle(self):
        if self.sw_run:
            self.sw_acc, self.sw_run = self.sw_now(), False
        else:
            self.sw_t0, self.sw_run = time.monotonic(), True
        self.dirty = True

    def sw_side(self):
        t = self.sw_now()
        if self.sw_run:
            prev = self.sw_laps[-1][0] if self.sw_laps else 0.0
            self.sw_laps.append((t, t - prev))
        else:
            self.sw_acc, self.sw_laps = 0.0, []
        self.dirty = True

    @staticmethod
    def fmt_sw(s):
        t, cs = int(s), int(s * 100) % 100
        h, m, sec = t // 3600, t // 60 % 60, t % 60
        return f"{h}:{m:02d}:{sec:02d}.{cs:02d}" if h else f"{m:02d}:{sec:02d}.{cs:02d}"

    def tab_stopwatch(self, px1, y1, px2, y2):
        u, cx, rh = self.u, (px1 + px2) / 2, y2 - y1
        t = self.sw_now()
        text = self.fmt_sw(t)
        size = int(min((px2 - px1) * 0.14, rh * 0.26) * (0.85 if len(text) > 8 else 1.0))
        self.cv.create_text(cx, y1 + rh * 0.24, text=text, fill=TEXT if (self.sw_run or t > 0) else DIM,
                            font=("DejaVu Sans Mono", -size, "bold"), tags="dyn")
        by, bw = y1 + rh * 0.55, 230 * u
        can = self.sw_run or t > 0
        self.pill(cx - 20 * u - bw, by - 32 * u, cx - 20 * u, by + 32 * u, "Runde" if self.sw_run else "Zurücksetzen",
                  PANEL if can else CARD2, TEXT if can else DIM, self.sw_side if can else None)
        self.pill(cx + 20 * u, by - 32 * u, cx + 20 * u + bw, by + 32 * u,
                  "Stopp" if self.sw_run else ("Weiter" if t > 0 else "Start"), ACCENT, "white", self.sw_toggle,
                  outline=ACCENT, size=22)
        for k, (tot, split) in enumerate(reversed(self.sw_laps[-3:])):
            y = by + 74 * u + k * 30 * u
            self.txt(cx - 250 * u, y, f"Runde {len(self.sw_laps) - k}", DIM, 17, False, "w")
            self.txt(cx + 70 * u, y, self.fmt_sw(tot), TEXT, 18, False, "e", True)
            self.txt(cx + 250 * u, y, "+" + self.fmt_sw(split), DIM, 18, False, "e", True)
        if self.sw_run:
            self.need_frames = True

    
    def tm_remaining(self):
        if self.tm_state == "run":
            return max(0.0, self.tm_end - time.monotonic())
        return self.tm_left if self.tm_state == "pause" else float(self.tm_set)

    @staticmethod
    def fmt_hms(s):
        s = int(math.ceil(s - 1e-6))
        h, m, sec = s // 3600, s // 60 % 60, s % 60
        return f"{h}:{m:02d}:{sec:02d}" if h else f"{m:02d}:{sec:02d}"

    def tm_adjust(self, dm, ds):
        self.tm_set, self.dirty = max(0, min(5999, self.tm_set + dm * 60 + ds)), True

    def tm_preset(self, mins):
        self.tm_set, self.dirty = mins * 60, True

    def tm_start(self):
        if self.tm_set > 0:
            self.tm_total, self.tm_end, self.tm_state, self.dirty = self.tm_set, time.monotonic() + self.tm_set, "run", True

    def tm_pause(self):
        if self.tm_state == "run":
            self.tm_left, self.tm_state = self.tm_remaining(), "pause"
        elif self.tm_state == "pause":
            self.tm_end, self.tm_state = time.monotonic() + self.tm_left, "run"
        self.dirty = True

    def tm_cancel(self):
        self.tm_state, self.dirty = "idle", True

    def tab_timer(self, px1, y1, px2, y2):
        u, rh, pw = self.u, y2 - y1, px2 - px1
        ex, cy = px1 + pw * 0.30, y1 + rh / 2
        c1, c2 = px1 + pw * 0.55, px2 - 36 * u
        if self.tm_state == "idle":
            self.time_editor(ex, cy, 86 * u, f"{self.tm_set // 60:02d}", f"{self.tm_set % 60:02d}",
                             lambda d: self.tm_adjust(d, 0), lambda d: self.tm_adjust(0, 5 * d), ("Minuten", "Sekunden"))
            cw = (c2 - c1 - 14 * u) / 2
            for k, mins in enumerate((1, 5, 10, 15)):
                x, y = c1 + (k % 2) * (cw + 14 * u), y1 + rh * 0.2 + (k // 2) * 66 * u
                unit = self.tr("Minute" if mins == 1 else "Minuten")
                self.pill(x, y - 26 * u, x + cw, y + 26 * u, f"{mins} {unit}", PANEL, TEXT, lambda m=mins: self.tm_preset(m))
            ok, sy = self.tm_set > 0, y1 + rh * 0.74
            self.pill(c1, sy - 38 * u, c2, sy + 38 * u, "Start", ACCENT if ok else CARD2, "white" if ok else DIM,
                      self.tm_start if ok else None, outline=ACCENT if ok else LINE, size=24)
            return
        rem, run = self.tm_remaining(), self.tm_state == "run"
        R = min(rh * 0.45, pw * 0.2)
        frac = min(1.0, rem / max(1, self.tm_total))
        self.cv.create_oval(ex - R, cy - R, ex + R, cy + R, outline=CARD2, width=14 * u, tags="dyn")
        if frac > 0.003:
            self.cv.create_arc(ex - R, cy - R, ex + R, cy + R, start=90, extent=-359.9 * frac, style="arc",
                               outline=ACCENT if run else AMBER, width=14 * u, tags="dyn")
        text = self.fmt_hms(rem)
        self.cv.create_text(ex, cy - 6 * u, text=text, fill=TEXT, font=("DejaVu Sans Mono", -int(R * (0.5 if len(text) <= 5 else 0.36)), "bold"), tags="dyn")
        sub = self.tr("Ende ") + (datetime.now() + timedelta(seconds=rem)).strftime("%H:%M") if run else self.tr("Pausiert")
        self.txt(ex, cy + R * 0.42, sub, DIM if run else AMBER, 18, False)
        self.pill(c1, cy - 50 * u - 36 * u, c2, cy - 50 * u + 36 * u, "Pause" if run else "Weiter", ACCENT, "white",
                  self.tm_pause, outline=ACCENT, size=24)
        self.pill(c1, cy + 50 * u - 36 * u, c2, cy + 50 * u + 36 * u, "Abbrechen", PANEL, TEXT, self.tm_cancel, size=22)
        if run:
            self.need_frames = True

    
    @staticmethod
    def days_text(days):
        if not any(days):
            return "Einmalig"
        if all(days):
            return "Täglich"
        if all(days[:5]) and not days[5] and not days[6]:
            return "Mo–Fr"
        if not any(days[:5]) and days[5] and days[6]:
            return "Wochenende"
        return ", ".join(WD[i] for i in range(7) if days[i])

    def alarm_add(self):
        if len(self.alarms) < 3:
            self.alarms.append({"h": 7, "m": 0, "on": True, "days": [False] * 7})
            self.alarm_sel, self.alarm_dirty, self.dirty = len(self.alarms) - 1, True, True

    def alarm_select(self, i):
        self.alarm_sel, self.dirty = i, True

    def alarm_toggle(self, i):
        self.alarms[i]["on"] = not self.alarms[i]["on"]
        self.alarm_sel, self.alarm_dirty, self.dirty = i, True, True

    def alarm_adj(self, field, d):
        a = self.alarms[self.alarm_sel]
        a[field] = (a[field] + d) % (24 if field == "h" else 60)
        a["on"], self.alarm_dirty, self.dirty = True, True, True

    def alarm_day(self, k):
        a = self.alarms[self.alarm_sel]
        a["days"][k], a["on"] = not a["days"][k], True
        self.alarm_dirty, self.dirty = True, True

    def alarm_delete(self):
        if self.alarm_sel is not None and self.alarm_sel < len(self.alarms):
            del self.alarms[self.alarm_sel]
            self.alarm_sel = min(self.alarm_sel, len(self.alarms) - 1) if self.alarms else None
            self.alarm_last.clear()
            self.alarm_dirty, self.dirty = True, True

    def tab_alarm(self, px1, y1, px2, y2):
        u, rh = self.u, y2 - y1
        lx1 = px1 + 36 * u
        lx2 = lx1 + (px2 - px1 - 72 * u) * 0.50
        rx1, rx2 = lx2 + 30 * u, px2 - 36 * u
        rowh, gap = 104 * u, 12 * u
        ry0 = y1 + (rh - (3 * rowh + 2 * gap)) / 2
        sel = self.alarm_sel if (self.alarm_sel is not None and self.alarm_sel < len(self.alarms)) else None
        for i in range(min(3, len(self.alarms) + 1)):
            ry = ry0 + i * (rowh + gap)
            if i == len(self.alarms):
                self.rrect(lx1, ry, lx2, ry + rowh, 24 * u, fill=PANEL, outline=ACCENT, width=2)
                self.txt((lx1 + lx2) / 2, ry + rowh / 2, "+  Wecker hinzufügen", ACCENT, 20)
                self.hits.append((lx1, ry, lx2, ry + rowh, lambda e: self.alarm_add()))
                continue
            a = self.alarms[i]
            on, s = a["on"], i == sel
            self.rrect(lx1, ry, lx2, ry + rowh, 24 * u, fill=mix(CARD2, ACCENT, 0.12) if s else CARD2,
                       outline=ACCENT if s else LINE, width=2 if s else 1)
            self.txt(lx1 + 28 * u, ry + rowh * 0.42, f"{a['h']:02d}:{a['m']:02d}", TEXT if on else DIM, 44, True, "w", True)
            self.txt(lx1 + 30 * u, ry + rowh * 0.80, self.days_text(a["days"]), DIM, 16, False, "w")
            sw, sh = 84 * u, 44 * u
            sx2 = lx2 - 28 * u
            sx1, sy = sx2 - sw, ry + rowh / 2
            av = self.ease(f"alsw{i}", 1.0 if on else 0.0, 16.0, 1.0 if on else 0.0)
            self.rrect(sx1, sy - sh / 2, sx2, sy + sh / 2, sh / 2, fill=mix(PANEL, ACCENT, av))
            kr, kx = sh / 2 - 6 * u, sx1 + sh / 2 + (sw - sh) * av
            self.cv.create_oval(kx - kr, sy - kr, kx + kr, sy + kr, fill=TEXT, outline="", tags="dyn")
            self.hits.append((sx1 - 14 * u, ry, lx2, ry + rowh, lambda e, i=i: self.alarm_toggle(i)))
            self.hits.append((lx1, ry, sx1 - 14 * u, ry + rowh, lambda e, i=i: self.alarm_select(i)))
        if sel is None:
            self.txt((rx1 + rx2) / 2, y1 + rh / 2, "Lege einen Wecker an.\nEr klingelt auf jeder Seite.", DIM, 18, False)
            return
        a, ecx = self.alarms[sel], (rx1 + rx2) / 2
        self.rrect(rx1, y1, rx2, y2, 24 * u, fill=CARD2, outline=LINE, width=1)
        self.txt(rx1 + 28 * u, y1 + 26 * u, "Wecker bearbeiten", DIM, 17, True, "w")
        self.time_editor(ecx, y1 + 134 * u, 64 * u, f"{a['h']:02d}", f"{a['m']:02d}",
                         lambda d: self.alarm_adj("h", d), lambda d: self.alarm_adj("m", d))
        cw = (rx2 - rx1 - 40 * u) / 7
        for k in range(7):
            x, on = rx1 + 20 * u + k * cw, a["days"][k]
            self.rrect(x + 3 * u, y1 + 244 * u, x + cw - 3 * u, y1 + 284 * u, 20 * u,
                       fill=ACCENT if on else PANEL, outline="" if on else LINE, width=1)
            self.txt(x + cw / 2, y1 + 264 * u, WD[k], "white" if on else DIM, 15, on)
            self.hits.append((x, y1 + 236 * u, x + cw, y1 + 292 * u, lambda e, k=k: self.alarm_day(k)))
        self.pill(ecx - 90 * u, y1 + 304 * u, ecx + 90 * u, y1 + 346 * u, "Löschen", PANEL, ACCENT,
                  self.alarm_delete, outline=ACCENT, size=17)

    
    def check_timers(self, now):
        if self.ring:
            if now - self.ring["t0"] > 90:                
                self.stop_ring()
            return
        if self.tm_state == "run" and time.monotonic() >= self.tm_end:
            self.tm_state = "idle"
            self.start_ring("timer", "Timer abgelaufen", self.fmt_hms(self.tm_total))
            return
        if self.snooze_until and now >= self.snooze_until:
            self.snooze_until = 0.0
            self.start_ring("alarm", "Wecker", "Schlummern beendet")
            return
        if not self.alarms:
            return
        dt = datetime.now()
        for i, a in enumerate(self.alarms):
            if not a["on"] or (any(a["days"]) and not a["days"][dt.weekday()]):
                continue
            due = dt.replace(hour=a["h"], minute=a["m"], second=0, microsecond=0)
            stamp = (dt.date(), a["h"], a["m"])
            if 0 <= (dt - due).total_seconds() < 60 and self.alarm_last.get(i) != stamp:
                self.alarm_last[i] = stamp
                if not any(a["days"]):                    
                    a["on"] = False
                    self.save_alarms()
                self.start_ring("alarm", "Wecker", f"{a['h']:02d}:{a['m']:02d}")
                return

    @staticmethod
    def make_alarm_wav():
        sr, frames = 22050, bytearray()

        def tone(freq, dur):
            n = int(sr * dur)
            for k in range(n):
                env = min(1.0, k / (sr * 0.01), (n - k) / (sr * 0.01))
                frames.extend(struct.pack("<h", int(14000 * env * math.sin(2 * math.pi * freq * k / sr))))

        for _ in range(4):
            tone(988, 0.12)
            frames.extend(b"\x00\x00" * int(sr * 0.08))
        frames.extend(b"\x00\x00" * int(sr * 0.6))
        with wave.open(str(ALARM_WAV), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(bytes(frames))

    def ring_loop(self, ev):
        try:
            if not ALARM_WAV.exists():
                self.make_alarm_wav()
        except Exception:
            pass
        while not ev.is_set():
            try:
                p = subprocess.Popen(["aplay", "-q", str(ALARM_WAV)])
            except Exception:
                return
            while p.poll() is None and not ev.is_set():
                time.sleep(0.05)
            if p.poll() is None:
                p.terminate()
            ev.wait(0.15)

    def start_ring(self, kind, title, sub):
        self.ring = {"kind": kind, "title": title, "sub": sub, "t0": time.time()}
        self.sleeping, self.av["sleep"] = False, 0.0        
        self.touch()
        self.ring_ev = ev = threading.Event()
        threading.Thread(target=self.ring_loop, args=(ev,), daemon=True).start()
        self.dirty = True

    def stop_ring(self):
        if self.ring_ev:
            self.ring_ev.set()
        self.ring, self.dirty = None, True

    def snooze(self):
        self.stop_ring()
        self.snooze_until = time.time() + 300
        self.toast("Schlummern: 5 Minuten")

    def draw_ring(self):
        cv, W, H, u, now, r = self.cv, self.w, self.h, self.u, self.now, self.ring
        cv.create_rectangle(0, 0, W, H, fill=BG, outline="", tags="dyn")
        self.hits, self.sliders = [], []
        cx, cy, R = W / 2, H * 0.32, min(W, H) * 0.12
        for i in range(3):
            p = (now * 0.8 + i / 3) % 1
            rr = R * (1.0 + 0.9 * p)
            cv.create_oval(cx - rr, cy - rr, cx + rr, cy + rr, outline=mix(ACCENT, BG, p), width=3, tags="dyn")
        shake = math.sin(now * 28) * 3 * u
        cv.create_oval(cx - R, cy - R, cx + R, cy + R, fill=PANEL, outline=ACCENT, width=4, tags="dyn")
        self.icon("clock", cx + shake, cy, R * 0.5, ACCENT, PANEL)
        self.txt(cx, H * 0.58, r["title"], TEXT, 38)
        self.txt(cx, H * 0.58 + 56 * u, r["sub"], ACCENT, 34, True, "center", True)
        by, bh = H * 0.80, 78 * u
        if r["kind"] == "alarm":
            self.pill(cx - 330 * u, by - bh / 2, cx - 10 * u, by + bh / 2, "Schlummern 5 Min", CARD2, TEXT, self.snooze, size=22)
            self.pill(cx + 10 * u, by - bh / 2, cx + 330 * u, by + bh / 2, "Stopp", ACCENT, "white", self.stop_ring,
                      outline=ACCENT, size=26)
        else:
            self.pill(cx - 160 * u, by - bh / 2, cx + 160 * u, by + bh / 2, "Stopp", ACCENT, "white", self.stop_ring,
                      outline=ACCENT, size=26)
        self.hits.append((0, 0, W, H, lambda e: None))
        self.need_frames = True

    def control_card(self, x1, y1, x2, y2, icon, label, value, key):
        u = self.u
        self.rrect(x1, y1, x2, y2, 24 * u, fill=CARD2, outline=LINE, width=1)
        self.icon(icon, x1 + 52 * u, y1 + 46 * u, 15 * u, ACCENT, CARD2)
        self.txt(x1 + 92 * u, y1 + 46 * u, label, TEXT, 24, True, "w")
        self.txt(x2 - 38 * u, y1 + 46 * u, f"{value}%", ACCENT, 32, True, "e")
        sx1, sx2, sy = x1 + 40 * u, x2 - 40 * u, y2 - 46 * u
        frac = self.ease("d_" + key, value / 100, 28.0, value / 100)   
        self.rrect(sx1, sy - 8 * u, sx2, sy + 8 * u, 8 * u, fill=PANEL)
        if frac > 0.02:
            self.rrect(sx1, sy - 8 * u, sx1 + (sx2 - sx1) * frac, sy + 8 * u, 8 * u, fill=ACCENT)
        kx, r = sx1 + (sx2 - sx1) * frac, 18 * u
        self.cv.create_oval(kx - r, sy - r, kx + r, sy + r, fill=TEXT, outline=ACCENT, width=4, tags="dyn")

        def fn(e):
            self.set_level(key, max(0.0, min(1.0, (e.x - sx1) / (sx2 - sx1))) * 100)

        self.sliders.append((sx1 - 30 * u, sy - 44 * u, sx2 + 30 * u, sy + 44 * u, fn))

    def page_sliders(self, px1, py1, px2, py2):
        u = self.u
        top, bottom, gap = py1 + 84 * u, py2 - 30 * u, 18 * u
        ch, x1, x2 = (bottom - top - 2 * gap) / 3, px1 + 36 * u, px2 - 36 * u
        self.control_card(x1, top, x2, top + ch, "speaker", "Lautstärke", self.volume, "vol")
        self.control_card(x1, top + ch + gap, x2, top + 2 * ch + gap, "sun", "Helligkeit", self.brightness, "bri")
        y1 = top + 2 * (ch + gap)
        ym = y1 + ch / 2
        self.rrect(x1, y1, x2, y1 + ch, 24 * u, fill=CARD2, outline=LINE, width=1)
        self.icon("mic", x1 + 52 * u, ym, 15 * u, ACCENT if self.muted else TEXT, CARD2)
        self.txt(x1 + 92 * u, ym - 16 * u, "Mikrofon", TEXT, 24, True, "w")
        self.txt(x1 + 92 * u, ym + 18 * u, "Stumm – ich höre nicht zu" if self.muted else "Aktiv – ich höre zu",
                 ACCENT if self.muted else DIM, 17, False, "w")
        pw, ph = 100 * u, 50 * u
        a = self.ease("mute", 1.0 if self.muted else 0.0, 16.0, 1.0 if self.muted else 0.0)
        self.rrect(x2 - 38 * u - pw, ym - ph / 2, x2 - 38 * u, ym + ph / 2, ph / 2, fill=mix(ACCENT, PANEL, a))
        r = ph / 2 - 6 * u
        kx = x2 - 38 * u - ph / 2 - (pw - ph) * a
        self.cv.create_oval(kx - r, ym - r, kx + r, ym + r, fill=TEXT, outline="", tags="dyn")
        self.hits.append((x1, y1, x2, y1 + ch, lambda e: self.toggle_mute()))

    def build_kb(self):
        kb = tk.Frame(self.root, bg=PANEL)
        for i in range(11):
            kb.columnconfigure(i, weight=1, uniform="k")
        for i in range(5):
            kb.rowconfigure(i, weight=1, uniform="r")
        self.kb_page = 0
        self.fill_kb(kb)
        return kb

    def fill_kb(self, kb):
        for w in kb.winfo_children():
            w.destroy()
        self.kb_letters = []
        font = ("DejaVu Sans", -int(24 * self.u), "bold")

        def key(text, cmd, r, c, span=1, bg=CARD2):
            b = tk.Button(kb, text=text, command=cmd, bg=bg, fg=TEXT, activebackground=ACCENT,
                          activeforeground="white", bd=0, relief="flat", font=font, highlightthickness=0)
            b.grid(row=r, column=c, columnspan=span, sticky="nsew", padx=2, pady=2)
            return b

        rows = (("1234567890ß", "qwertzuiopü", "asdfghjklöä", "yxcvbnm,.-") if self.kb_page == 0 else
                ("!?.,:;-_+=@", "()[]{}<>/\\|", "#$%&*€°§^'\"", "éèàçâêôû…"))
        for r, keys in enumerate(rows):
            for c, ch in enumerate(keys):
                b = key(ch, lambda ch=ch: self.type_key(ch), r, c)
                if self.kb_page == 0 and ch.isalpha():
                    self.kb_letters.append((b, ch))
        if self.kb_page == 0:
            self.shift_btn = key("⇧", self.toggle_shift, 4, 0, 2, ACCENT if self.shift else CARD2)
            key("?123", lambda: self.root.after(10, lambda: self.set_kb_page(1)), 4, 2, 2)
        else:
            self.shift_btn = None
            key("ABC", lambda: self.root.after(10, lambda: self.set_kb_page(0)), 4, 0, 4)
        key("Leerzeichen", lambda: self.type_key(" "), 4, 4, 4)
        key("⌫", self.backspace, 4, 8, 2)
        key("➤", self.enter_key, 4, 10, 1, ACCENT)
        self.refresh_keys()

    def set_kb_page(self, page):
        self.kb_page, self.shift = page, False
        self.fill_kb(self.kb)

    def wrap(self, text, maxw):
        key = (text, maxw)
        hit = self.wrap_cache.get(key)
        if hit:
            return hit
        meas, lines = self.cfont.measure, []
        for para in text.split("\n"):
            cur = ""
            for word in para.split(" "):
                cand = (cur + " " + word) if cur else word
                if meas(cand) <= maxw:
                    cur = cand
                    continue
                if cur:
                    lines.append(cur)
                cur = word
                while meas(cur) > maxw and len(cur) > 1:       
                    k = len(cur)
                    while k > 1 and meas(cur[:k]) > maxw:
                        k -= 1
                    lines.append(cur[:k])
                    cur = cur[k:]
            lines.append(cur)
        if len(self.wrap_cache) > 400:
            self.wrap_cache.clear()
        res = self.wrap_cache[key] = (lines, max(meas(x) for x in lines))
        return res

    
    def raven_command(self, act):
        box = queue.Queue(1)
        self.q.put(("cmd", (act, box)))
        return box.get(timeout=4)

    def do_command(self, a):
        k = a["a"]
        if k == "timer_set":
            if a["sec"] > 5999:
                return "Der Timer kann höchstens 99 Minuten laufen."
            self.tm_set = a["sec"]
            self.tm_start()
            return f"Timer auf {sp_dur(a['sec'])} gestellt."
        if k == "timer_stop":
            if self.tm_state == "idle":
                return "Es läuft gerade kein Timer."
            self.tm_cancel()
            return "Timer abgebrochen."
        if k == "timer_pause":
            if self.tm_state != "run":
                return "Es läuft gerade kein Timer."
            self.tm_pause()
            return "Timer pausiert."
        if k == "timer_resume":
            if self.tm_state != "pause":
                return "Der Timer ist nicht pausiert."
            self.tm_pause()
            return "Der Timer läuft weiter."
        if k == "timer_query":
            if self.tm_state == "idle":
                return "Es läuft gerade kein Timer."
            return f"Noch {sp_dur(math.ceil(self.tm_remaining()))}." + (" Der Timer ist pausiert." if self.tm_state == "pause" else "")
        if k == "alarm_set":
            h, m, days = a["h"], a["m"], a.get("days") or [False] * 7
            for i, al in enumerate(self.alarms):
                if (al["h"], al["m"]) == (h, m):          
                    al["on"], al["days"] = True, days
                    break
            else:
                if len(self.alarms) >= 3:
                    return "Du hast schon drei Wecker. Lösche zuerst einen."
                self.alarms.append({"h": h, "m": m, "on": True, "days": days})
                i = len(self.alarms) - 1
            self.alarm_sel, self.dirty = i, True
            self.alarm_last.pop(i, None)
            self.save_alarms()
            return f"Wecker auf {sp_clock(h, m)} gestellt." + (f" Er klingelt {sp_days(days)}." if any(days) else "")
        if k in ("alarm_off", "alarm_del"):
            if not self.alarms:
                return "Du hast keinen Wecker gestellt."
            cand = list(range(len(self.alarms)))
            if not a.get("all") and "h" in a:
                cand = [i for i in cand if (self.alarms[i]["h"], self.alarms[i]["m"]) == (a["h"], a["m"])]
                if not cand:
                    return "Diesen Wecker gibt es nicht."
            if k == "alarm_off":
                cand = [i for i in cand if self.alarms[i]["on"]]
                if not cand:
                    return "Es ist kein Wecker eingeschaltet."
            if len(cand) > 1 and not a.get("all"):
                return "Welchen Wecker meinst du? Sag die Uhrzeit dazu."
            for i in sorted(cand, reverse=True):
                if k == "alarm_off":
                    self.alarms[i]["on"] = False
                else:
                    del self.alarms[i]
            if k == "alarm_del":
                self.alarm_sel, _ = (0 if self.alarms else None), self.alarm_last.clear()
            self.save_alarms()
            self.dirty = True
            what = "Alle Wecker wurden" if len(cand) > 1 else "Der Wecker wurde"
            return f"{what} {'ausgeschaltet' if k == 'alarm_off' else 'gelöscht'}."
        if k == "alarm_query":
            on = [al for al in self.alarms if al["on"]]
            if not on:
                return "Es ist kein Wecker eingeschaltet."
            times = [f"um {sp_clock(al['h'], al['m'])}" for al in on]
            if len(on) == 1:
                return f"Dein Wecker klingelt {times[0]}."
            return f"Du hast {len(on)} Wecker: " + ", ".join(times[:-1]) + f" und {times[-1]}."
        if k.startswith("sw_"):
            t = self.sw_now()
            if k == "sw_start":
                if self.sw_run:
                    return "Die Stoppuhr läuft schon."
                self.sw_toggle()
                return "Stoppuhr gestartet."
            if k == "sw_stop":
                if not self.sw_run:
                    return "Die Stoppuhr läuft gerade nicht."
                self.sw_toggle()
                return f"Gestoppt bei {sp_dur(self.sw_acc)}." if self.sw_acc >= 1 else "Gestoppt."
            if k == "sw_reset":
                self.sw_run, self.sw_acc, self.sw_laps, self.dirty = False, 0.0, [], True
                return "Stoppuhr zurückgesetzt."
            if k == "sw_lap":
                if not self.sw_run:
                    return "Die Stoppuhr läuft gerade nicht."
                self.sw_side()
                return f"Runde {len(self.sw_laps)}: {sp_dur(self.sw_laps[-1][1])}."
            return f"Die Stoppuhr zeigt {sp_dur(t)}." if (self.sw_run or t > 0) else "Die Stoppuhr steht auf null."
        return None

    
    def chat_reset_view(self):
        self.chat_T, self.chat_off, self.scroll_to_end, self.dirty = -1.0, 0.0, False, True
        self.page_t0 = time.time()                        

    def chat_new(self):
        if self.raven and self.raven.new_chat():
            self.chat_reset_view()
        elif self.busy():
            self.toast("RavenAI ist beschäftigt")

    def chat_open(self, cid):
        if self.raven and self.raven.open_chat(cid):
            self.chat_reset_view()
        elif self.busy():
            self.toast("RavenAI ist beschäftigt")

    def chat_delete(self, cid):
        if self.raven and self.raven.delete_chat(cid):
            self.chat_reset_view()

    @staticmethod
    def chat_time(t):
        d, today = datetime.fromtimestamp(t), datetime.now().date()
        if d.date() == today:
            return "Heute " + d.strftime("%H:%M")
        if d.date() == today - timedelta(days=1):
            return "Gestern " + d.strftime("%H:%M")
        return d.strftime("%d.%m. %H:%M")

    def toggle_menu(self):
        self.mode_menu, self.dirty = not self.mode_menu, True
        if self.mode_menu and self.raven:
            self.raven.refresh_installed()

    def pick_mode(self, key):
        rv, md = self.raven, raven_core.MODES[key]
        self.mode_menu, self.dirty = False, True
        if not rv.model_ok(key):
            self.toast(f"Fehlt: ollama pull {md['model']}")
            return
        rv.set_mode(key)
        self.write_settings(mode=key)
        self.toast(f"Modus: {md['label']}")

    def chat_header(self, px1, py1, px2, py2):
        """Knopf fuer die Seitenleiste + Modus-Auswahl neben dem Titel. Gibt den neuen linken Rand zurueck."""
        u, rv = self.u, self.raven
        if not rv:
            return px1
        cy, bs = py1 + 44 * u, 44 * u
        bx, on = px1 + 170 * u, self.side_open
        self.rrect(bx, cy - bs / 2, bx + bs, cy + bs / 2, bs / 2, fill=ACCENT_D if on else CARD2, outline=LINE, width=1)
        for dy in (-6, 0, 6):
            self.cv.create_line(bx + bs / 2 - 9 * u, cy + dy * u, bx + bs / 2 + 9 * u, cy + dy * u, fill=TEXT, width=3,
                                capstyle="round", tags="dyn")
        self.hits.append((bx, cy - bs / 2, bx + bs, cy + bs / 2, lambda e: setattr(self, "side_open", not self.side_open)))
        md, mx, mw = raven_core.MODES[rv.mode], bx + bs + 12 * u, 206 * u
        self.rrect(mx, cy - bs / 2, mx + mw, cy + bs / 2, bs / 2, fill=CARD2,
                   outline=ACCENT if self.mode_menu else LINE, width=2 if self.mode_menu else 1)
        self.txt(mx + 22 * u, cy, md["label"], TEXT if rv.model_ok(rv.mode) else AMBER, 18, True, "w")
        self.cv.create_line(mx + mw - 36 * u, cy - 3 * u, mx + mw - 28 * u, cy + 4 * u, mx + mw - 20 * u, cy - 3 * u,
                            fill=DIM, width=3, capstyle="round", joinstyle="round", tags="dyn")
        self.hits.append((mx, cy - bs / 2, mx + mw, cy + bs / 2, lambda e: self.toggle_menu()))
        self.hdr = (mx, cy + bs / 2, mw)
        a = self.ease("side", 1.0 if self.side_open else 0.0, 14.0, 0.0)
        if a < 0.01:
            return px1
        sw, y0 = 290 * u, py1 + 84 * u
        x0 = px1 + 30 * u - (1 - a) * 40 * u
        with self.anim_scope(a, 0):
            self.draw_sidebar(x0, y0, sw, py2 - 30 * u)
        return px1 + (sw + 14 * u) * a

    def draw_sidebar(self, x0, y0, sw, y1b):
        u, rv = self.u, self.raven
        self.rrect(x0, y0, x0 + sw, y1b, 24 * u, fill=CARD2, outline=LINE, width=1)
        ok = rv.state == "idle"
        self.pill(x0 + 14 * u, y0 + 14 * u, x0 + sw - 14 * u, y0 + 60 * u, "+  Neuer Chat", ACCENT if ok else PANEL,
                  "white" if ok else DIM, self.chat_new if ok else None, outline=ACCENT if ok else LINE, size=18)
        y = y0 + 72 * u
        for cid, title, t, cur in rv.chat_list()[:6]:
            empty = title == "Neuer Chat"
            self.rrect(x0 + 14 * u, y, x0 + sw - 14 * u, y + 64 * u, 16 * u, fill=mix(PANEL, ACCENT, 0.14) if cur else PANEL,
                       outline=ACCENT if cur else LINE, width=2 if cur else 1)
            self.txt(x0 + 30 * u, y + 22 * u, title if len(title) <= 20 else title[:19] + "…", TEXT, 17, True, "w")
            self.txt(x0 + 30 * u, y + 46 * u, "Aktuell" if (cur and empty) else self.chat_time(t), DIM, 13, False, "w")
            if not empty:
                dx, dy = x0 + sw - 14 * u - 30 * u, y + 32 * u
                self.cv.create_line(dx - 6 * u, dy - 6 * u, dx + 6 * u, dy + 6 * u, fill=DIM, width=2, capstyle="round", tags="dyn")
                self.cv.create_line(dx - 6 * u, dy + 6 * u, dx + 6 * u, dy - 6 * u, fill=DIM, width=2, capstyle="round", tags="dyn")
                self.hits.append((dx - 22 * u, y, x0 + sw - 14 * u, y + 64 * u, lambda e, c=cid: self.chat_delete(c)))
            if not cur:
                self.hits.append((x0 + 14 * u, y, x0 + sw - 14 * u - 44 * u, y + 64 * u, lambda e, c=cid: self.chat_open(c)))
            y += 72 * u

    def mode_popup(self):
        rv = self.raven
        a = self.ease("mmenu", 1.0 if self.mode_menu else 0.0, 18.0, 0.0)
        if a < 0.02 or not rv:
            return
        u, (x, yb, _) = self.u, self.hdr
        w, rh = 400 * u, 76 * u
        y0 = yb + 8 * u
        with self.anim_scope(a, -10):
            self.rrect(x, y0, x + w, y0 + 3 * rh + 20 * u, 24 * u, fill=CARD2, outline=ACCENT, width=2)
            for i, key in enumerate(raven_core.MODE_ORDER):
                md, ry = raven_core.MODES[key], y0 + 10 * u + i * rh
                sel, ok = key == rv.mode, rv.model_ok(key)
                if sel:
                    self.rrect(x + 10 * u, ry, x + w - 10 * u, ry + rh - 6 * u, 18 * u, fill=mix(CARD2, ACCENT, 0.18))
                    cx, cy = x + w - 36 * u, ry + (rh - 6 * u) / 2
                    self.cv.create_line(cx - 8 * u, cy, cx - 2 * u, cy + 6 * u, cx + 9 * u, cy - 7 * u, fill=ACCENT, width=3,
                                        capstyle="round", joinstyle="round", tags="dyn")
                self.txt(x + 30 * u, ry + 24 * u, md["label"], TEXT if ok else DIM, 20, True, "w")
                self.txt(x + 30 * u, ry + 50 * u, md["desc"] if ok else "Nicht installiert: ollama pull " + md["model"],
                         DIM if ok else AMBER, 14, False, "w")
        if self.mode_menu and a > 0.5:                    
            self.hits.insert(0, (0, 0, self.w, self.h, lambda e: setattr(self, "mode_menu", False)))
            for i, key in enumerate(raven_core.MODE_ORDER):
                ry = y0 + 10 * u + i * rh
                self.hits.insert(0, (x, ry, x + w, ry + rh - 6 * u, lambda e, k=key: self.pick_mode(k)))

    def page_chat(self, px1, py1, px2, py2):
        u, cv, rv = self.u, self.cv, self.raven
        pad, ih = 30 * u, 58 * u
        px1 = self.chat_header(px1, py1, px2, py2)       
        kbf = (py2 - py1) * 0.46
        ka = self.av.get("kb", 0.0)                       
        kb_h = kbf * ka
        iy2 = py2 - pad - (kb_h + 12 * u * ka if ka > 0.01 else 0)
        iy1 = iy2 - ih
        band_top, band_bot = py1 + 84 * u, iy1 - 14 * u
        band_h = band_bot - band_top

        
        send_x1, kb_x1 = px2 - pad - ih, px2 - pad - 2 * ih - 10 * u
        self.rrect(px1 + pad, iy1, kb_x1 - 10 * u, iy2, ih / 2, fill=CARD2)
        self.show_win("entry_win", self.entry, px1 + pad + ih * 0.45, iy1 + 10 * u,
                      kb_x1 - 10 * u - (px1 + pad) - ih * 0.9, ih - 20 * u)
        self.rrect(kb_x1, iy1, kb_x1 + ih, iy2, ih / 2, fill=ACCENT_D if self.kb_visible else CARD2)
        kx, ky = kb_x1 + ih / 2, iy1 + ih / 2                       
        self.rrect(kx - 18 * u, ky - 12 * u, kx + 18 * u, ky + 12 * u, 5 * u, fill="", outline=TEXT, width=2)
        for ry, n in ((-5, 6), (1, 6), (7, 3)):
            for c in range(n):
                dx = (c - (n - 1) / 2) * (5.5 if n == 6 else 7) * u
                self.cv.create_oval(kx + dx - 1.4 * u, ky + ry * u - 1.4 * u, kx + dx + 1.4 * u, ky + ry * u + 1.4 * u,
                                    fill=TEXT, outline="", tags="dyn")
        busy = self.busy()
        sx, sy = send_x1 + ih / 2, iy1 + ih / 2
        self.rrect(send_x1, iy1, px2 - pad, iy2, ih / 2, fill=ACCENT)
        if busy:
            self.rrect(sx - 11 * u, sy - 11 * u, sx + 11 * u, sy + 11 * u, 4 * u, fill="white")
        else:
            cv.create_polygon(sx - 9 * u, sy - 12 * u, sx + 13 * u, sy, sx - 9 * u, sy + 12 * u, fill="white", tags="dyn")
        self.hits.append((kb_x1, iy1, kb_x1 + ih, iy2, lambda e: self.toggle_kb()))
        self.hits.append((send_x1, iy1, px2 - pad, iy2, lambda e: self.stop_ai() if self.busy() else self.send_chat()))
        if ka > 0.01:
            if self.kb is None:
                self.kb = self.build_kb()
            self.show_win("kb_win", self.kb, px1 + pad, py2 - pad - kb_h, px2 - px1 - 2 * pad, kbf)
        else:
            self.hide_win("kb_win")

        
        log = rv.log[-40:] if rv else []
        welcome = not log
        if welcome:
            log = [{"role": "assistant", "text": self.tr("Hello {name}! I am Raven. Say “Raven” or type your question.").format(name=self.user_name)}]
        padx, padv, lh, gap = 20 * u, 12 * u, self.cfont.metrics("linespace"), 14 * u
        maxw, blocks = int((px2 - px1) * 0.58), []
        for m in log:
            mine = m["role"] == "user"
            if m["text"]:
                lines, tw = self.wrap(m["text"], maxw)
                blocks.append((mine, lines, tw + 2 * padx, len(lines) * lh + 2 * padv))
            else:
                blocks.append((mine, None, 92 * u, 46 * u))
        T = sum(b[3] for b in blocks) + gap * (len(blocks) - 1)
        maxoff = max(0.0, T - band_h)
        if self.chat_T >= 0 and T != self.chat_T and not welcome:
            follow = self.chat_off < 2 * u or self.scroll_to_end      
            if self.chat_off > 0 or follow:
                self.chat_off += T - self.chat_T
            if follow and T > self.chat_T:
                self.scroll_to_end = True
        self.chat_T = T
        self.chat_off = max(0.0, self.chat_off if self.scroll_to_end else min(self.chat_off, maxoff))
        if self.scroll_to_end:                                        
            if self.chat_off > 0.5:
                self.chat_off *= math.exp(-self.dt * 8.0)
                self.need_frames = True
            else:
                self.chat_off, self.scroll_to_end = 0.0, False
        y = band_top + blocks[0][3] if welcome else band_bot + self.chat_off
        t = time.time()
        for mine, lines, w, h in reversed(blocks):
            yt, yb = y - h, y
            if yb > band_top and yt < band_bot:
                vt, vb = max(yt, band_top), min(yb, band_bot)         
                if vb - vt > 16 * u:
                    left = px2 - pad - w if mine else px1 + pad + 58 * u
                    self.rrect(left, vt, left + w, vb, 22 * u, fill=ACCENT if mine else CARD2)
                    if lines is None:
                        for k in range(3):
                            dy = math.sin(t * 6 + k * 0.8) * 4 * u
                            dx, dm = left + w / 2 + (k - 1) * 20 * u, (yt + yb) / 2 + dy
                            cv.create_oval(dx - 5 * u, dm - 5 * u, dx + 5 * u, dm + 5 * u, fill=DIM, outline="", tags="dyn")
                    else:
                        for n, ln in enumerate(lines):
                            ly = yt + padv + n * lh
                            if ly >= band_top and ly + lh <= band_bot:
                                cv.create_text(left + padx, ly, text=ln, anchor="nw", tags="dyn",
                                               fill="white" if mine else TEXT, font=self.cfont_t)
                    if not mine and yt >= band_top and yt + min(h, 48 * u) <= band_bot:
                        ax, ay, r = px1 + pad + 24 * u, yt + 24 * u, 24 * u
                        cv.create_oval(ax - r, ay - r, ax + r, ay + r, fill=mix(PANEL, ACCENT, 0.35),
                                       outline=ACCENT, width=2, tags="dyn")
                        self.txt(ax, ay, "R", TEXT, 22)
            y = yt - gap
            if y < band_top - 4:
                break
        if welcome:
            x, cy2 = px1 + pad + 58 * u, band_top + blocks[0][3] + 36 * u
            for text in ("Wie ist das Wetter?", "Was kannst du?", "Erzähl mir etwas Spannendes"):
                display_text = self.tr(text)
                cw = self.cfont.measure(display_text) + 44 * u
                if x + cw > px2 - pad:
                    x, cy2 = px1 + pad + 58 * u, cy2 + 62 * u
                self.rrect(x, cy2 - 24 * u, x + cw, cy2 + 24 * u, 24 * u, fill=PANEL, outline=ACCENT, width=2)
                self.txt(x + cw / 2, cy2, display_text, ACCENT, 19, False)
                quick_prompt = "Wie ist das Wetter?" if text == "Wie ist das Wetter?" else display_text
                self.hits.append((x, cy2 - 24 * u, x + cw, cy2 + 24 * u,
                                  lambda e, tx=quick_prompt: self.ask_quick(tx)))
                x += cw + 14 * u
        if maxoff > 0:
            th = max(30 * u, band_h * band_h / T)
            ty = band_top + (band_h - th) * (1 - min(1.0, self.chat_off / maxoff))
            self.rrect(px2 - 16 * u, ty, px2 - 11 * u, ty + th, 3 * u, fill=LINE)
        want_j = self.chat_off > 30 * u and not self.scroll_to_end
        aj = self.ease("jump", 1.0 if want_j else 0.0, 16.0, 0.0)     
        if aj > 0.02:
            bs = 50 * u
            bx, by = (px1 + px2) / 2 - bs / 2, band_bot - bs - 10 * u
            ax, ay = bx + bs / 2, by + bs / 2
            with self.anim_scope(aj, 16):
                cv.create_oval(bx, by, bx + bs, by + bs, fill=CARD2, outline=ACCENT, width=2, tags="dyn")
                cv.create_line(ax, ay - 11 * u, ax, ay + 11 * u, fill=ACCENT, width=3, capstyle="round", tags="dyn")
                cv.create_line(ax - 9 * u, ay + 2 * u, ax, ay + 11 * u, ax + 9 * u, ay + 2 * u, fill=ACCENT, width=3,
                               capstyle="round", joinstyle="round", tags="dyn")
            if want_j:
                self.hits.append((bx, by, bx + bs, by + bs, lambda e: setattr(self, "scroll_to_end", True)))

        def scroll(e):
            if self.scroll_ref is None:
                self.scroll_ref = (e.y, self.chat_off)
            y0, off0 = self.scroll_ref
            self.scroll_to_end = False
            self.chat_off, self.dirty = max(0.0, min(maxoff, off0 + (e.y - y0))), True

        self.sliders.append((px1 + pad, band_top, px2 - 8 * u, band_bot, scroll))
        self.mode_popup()

    def settings_card(self, x1, x2, y, icon, label, value, ae, field, caption):
        u = self.u
        ch = (110 + 66 * ae) * u
        self.rrect(x1, y, x2, y + ch, 24 * u, fill=CARD2, outline=LINE, width=1)
        self.icon(icon, x1 + 52 * u, y + 36 * u, 14 * u, ACCENT, CARD2)
        self.txt(x1 + 90 * u, y + 36 * u, label, DIM, 20, True, "w")
        if self.editing_name and self.edit_field == field:
            self.show_win("name_win", self.name_entry, x1 + 40 * u, y + 64 * u, x2 - x1 - 80 * u, 54 * u)
            by = y + 150 * u
            with self.anim_scope(ae, 8):
                for k, (text, fill, fn) in enumerate((("Speichern", ACCENT, self.save_name), ("Abbrechen", PANEL, self.stop_edit))):
                    bx = x1 + 40 * u + k * 210 * u
                    self.rrect(bx, by - 24 * u, bx + 190 * u, by + 24 * u, 24 * u, fill=fill, outline=LINE, width=1)
                    self.txt(bx + 95 * u, by, text, "white" if k == 0 else TEXT, 18)
                    self.hits.append((bx, by - 24 * u, bx + 190 * u, by + 24 * u, lambda e, fn=fn: fn()))
            return
        with self.anim_scope(1 - ae, 8):
            self.txt(x1 + 40 * u, y + 78 * u, value, TEXT, 32, True, "w")
            bw = 150 * u
            self.rrect(x2 - 40 * u - bw, y + 56 * u, x2 - 40 * u, y + 100 * u, 22 * u, fill=PANEL, outline=ACCENT, width=2)
            self.txt(x2 - 40 * u - bw / 2, y + 78 * u, "Ändern", ACCENT, 18)
            self.txt(x1 + 6 * u, y + ch + 24 * u, caption, DIM, 16, False, "w")
        if not self.editing_name:
            self.hits.append((x1, y, x2, y + ch, lambda e, f=field: self.start_edit(f)))

    def set_stab(self, i):
        if i != self.stab:
            if self.editing_name:
                self.stop_edit()
            self.wifi_cancel_pw()
            self.gear_off, self.gear_drag_ref = 0.0, None
            self.stab, self.dirty = i, True
            if i == 1:
                self.wifi_scan()

    def register_gear_scroll(self, x1, y1, x2, y2, content_bottom):
        u = self.u
        view_h = max(1.0, y2 - y1)
        
        total_h = max(view_h, content_bottom - y1)
        self.gear_max_off = max(0.0, total_h - view_h)
        self.gear_off = max(0.0, min(self.gear_max_off, self.gear_off))
        if self.gear_max_off > 0:
            th = max(36 * u, view_h * view_h / total_h)
            ty = y1 + (view_h - th) * (self.gear_off / self.gear_max_off)
            self.rrect(x2 - 14 * u, ty, x2 - 8 * u, ty + th, 3 * u, fill=LINE)

            def drag_gear(e):
                if self.gear_drag_ref is None:
                    self.gear_drag_ref = (e.y, self.gear_off)
                y0, off0 = self.gear_drag_ref
                self.gear_off = max(0.0, min(self.gear_max_off, off0 + (y0 - e.y)))
                self.dirty = True

            
            self.sliders.append((x1, y1, x2, y2, drag_gear))

    def page_gear(self, px1, py1, px2, py2):
        u, pad = self.u, 30 * self.u
        bx = px1 + 290 * u
        self.tab_bar(bx, bx + 3 * 124 * u, py1 + 44 * u, SETTINGS_TABS, "stab_bar", self.stab, self.set_stab)
        x1, x2, y1 = px1 + 36 * u, px2 - 36 * u, py1 + 96 * u
        y2 = py2 - 16 * u
        self.gear_view = (x1, y1, x2, y2)
        kbf, ka = (py2 - py1) * 0.46, self.av.get("kb", 0.0)
        hits_before = len(self.hits)
        items_before = set(self.cv.find_all())
        with self.anim_scope(self.sub_fade("gear", self.stab), 12):
            content_bottom = (self.settings_profile, self.settings_wlan, self.settings_system)[self.stab](x1, x2, y1, y2)
        gear_items = [item for item in self.cv.find_all() if item not in items_before]
        dy = -self.gear_off
        if self.gear_off:
            for item in gear_items:
                self.cv.move(item, 0, dy)
        for idx in range(hits_before, len(self.hits)):
            hx1, hy1, hx2, hy2, hfn = self.hits[idx]
            shifted_y1, shifted_y2 = hy1 + dy, hy2 + dy
            clipped_y1, clipped_y2 = max(y1, shifted_y1), min(y2, shifted_y2)
            if clipped_y2 > clipped_y1:
                self.hits[idx] = (hx1, clipped_y1, hx2, clipped_y2, hfn)
            else:
                self.hits[idx] = (hx1, -10000, hx2, -9999, hfn)
        self.register_gear_scroll(x1, y1, x2, y2, content_bottom)

        # Hide every scrolled settings card outside the viewport, including
        # portions that move above the rounded content panel and taskbar.
        for band in range(32):
            band_top = self.h * band / 32
            band_bottom = self.h * (band + 1) / 32 + 1
            clip_top, clip_bottom = max(0, band_top), min(py1, band_bottom)
            if clip_bottom > clip_top:
                self.cv.create_rectangle(
                    x1 - 2 * u, clip_top, x2 + 2 * u, clip_bottom,
                    fill=mix("#141a26", "#0b0a10", band / 31),
                    outline="", tags="dyn"
                )
        self.cv.create_rectangle(x1 - 2 * u, py1, x2 + 2 * u, y1,
                                 fill=PANEL, outline="", tags="dyn")
        self.cv.create_rectangle(x1 - 2 * u, y2, x2 + 2 * u, py2,
                                 fill=PANEL, outline="", tags="dyn")
        for band in range(32):
            band_top = self.h * band / 32
            band_bottom = self.h * (band + 1) / 32 + 1
            if band_bottom > py2:
                self.cv.create_rectangle(x1 - 2 * u, max(py2, band_top), x2 + 2 * u,
                                         band_bottom, fill=mix("#141a26", "#0b0a10", band / 31),
                                         outline="", tags="dyn")
        self.cv.create_line(x1, py2, x2, py2, fill=LINE, width=max(1, int(u)), tags="dyn")
        tab_hits = len(self.hits)
        self.tab_bar(bx, bx + 3 * 124 * u, py1 + 44 * u, SETTINGS_TABS,
                     "stab_bar", self.stab, self.set_stab)
        del self.hits[tab_hits:]
        taskbar_hits = len(self.hits)
        screen_pad = int(min(self.w, self.h) * 0.025)
        self.draw_taskbar(screen_pad, screen_pad, self.w - screen_pad, 46 * u)
        del self.hits[taskbar_hits:]
        self.cv.create_line(px1 + 30 * u, py1, px2 - 30 * u, py1,
                            fill=LINE, width=max(1, int(u)), tags="dyn")
        if self.stab != 0 or not self.editing_name:
            self.hide_win("name_win")
        if self.stab != 1 or not self.pw_mode:
            self.hide_win("pw_win")
        if (self.editing_name or self.pw_mode) and self.kb is None:
            self.kb = self.build_kb()
        if ka > 0.01 and self.kb is not None:
            self.show_win("kb_win", self.kb, px1 + pad, py2 - pad - kbf * ka, px2 - px1 - 2 * pad, kbf)
        else:
            self.hide_win("kb_win")

    def settings_profile(self, x1, x2, y1, py2):
        u = self.u
        f, ed = self.edit_field, self.editing_name
        en = self.ease("edit_n", 1.0 if (ed and f == "name") else 0.0, 14.0, 0.0)
        el = self.ease("edit_l", 1.0 if (ed and f == "loc") else 0.0, 14.0, 0.0)
        with self.anim_scope(1 - el, 0):                  
            self.settings_card(x1, x2, y1, "user", "Dein Name", self.user_name, en, "name",
                               "So begrüßt dich die Uhr, und so spricht dich RavenAI an.")
        y2 = y1 + 170 * u * (1 - el)                      
        with self.anim_scope(1 - en, 0):
            self.settings_card(x1, x2, y2, "pin", "Wetter-Standort", self.location, el, "loc",
                               "Dafür fragt RavenAI das Wetter ab. Ausland: „Paris, FR“.")
        return y2 + (176 * u if (ed and f == "loc") else 136 * u)

    
    def wifi_scan(self):
        w = self.wifi
        if w["scan"] or w["busy"]:
            return
        w["scan"], w["t"], self.dirty = True, time.time(), True

        def job():
            try:
                self.q.put(("wifi_nets", list_wifi()))
            except Exception as exc:
                self.q.put(("wifi_err", nm_error(str(exc))))
        threading.Thread(target=job, daemon=True).start()

    def wifi_rescan(self):
        self.wifi["msg"] = ""
        self.wifi_scan()

    def wifi_connect(self, ssid, pw, saved):
        self.wifi.update(busy=ssid, msg="")
        self.dirty = True
        threading.Thread(target=wifi_connect_job, args=(ssid, pw, saved, self.q), daemon=True).start()

    def wifi_pick(self, n):
        if self.wifi["busy"] or n["use"]:
            return
        if n["secure"] and not n["saved"]:                
            self.wifi_sel, self.pw_mode, self.pw_show, self.active, self.dirty = n["ssid"], True, False, self.pw_entry, True
            self.pw_entry.delete(0, "end")
            self.pw_entry.config(show="•")
            self.root.after(80, self.pw_entry.focus_set)
        else:
            self.wifi_connect(n["ssid"], None, n["saved"])

    def wifi_cancel_pw(self):
        if self.pw_mode:
            self.pw_mode, self.active, self.dirty = False, self.entry, True
            self.pw_entry.delete(0, "end")
            self.root.focus_set()

    def wifi_submit(self):
        pw = self.pw_entry.get()
        if len(pw) < 8:
            self.toast("Passwort: mindestens 8 Zeichen")
            return
        ssid = self.wifi_sel
        self.wifi_cancel_pw()
        self.wifi_connect(ssid, pw, False)

    def wifi_toggle_show(self):
        self.pw_show, self.dirty = not self.pw_show, True
        self.pw_entry.config(show="" if self.pw_show else "•")

    def lock_icon(self, cx, cy, col):
        u = self.u
        self.cv.create_arc(cx - 5 * u, cy - 10 * u, cx + 5 * u, cy + 2 * u, start=0, extent=180, style="arc",
                           outline=col, width=2, tags="dyn")
        self.rrect(cx - 7 * u, cy - 2 * u, cx + 7 * u, cy + 8 * u, 2 * u, fill=col)

    def settings_wlan(self, x1, x2, y1, py2):
        u, w = self.u, self.wifi
        if self.pw_mode:                                  
            ch = 170 * u
            self.rrect(x1, y1, x2, y1 + ch, 24 * u, fill=CARD2, outline=LINE, width=1)
            self.txt(x1 + 40 * u, y1 + 34 * u, f"Passwort für {self.wifi_sel[:30]}", TEXT, 22, True, "w")
            self.show_win("pw_win", self.pw_entry, x1 + 40 * u, y1 + 62 * u, x2 - x1 - 80 * u - 140 * u, 54 * u)
            self.pill(x2 - 40 * u - 124 * u, y1 + 62 * u, x2 - 40 * u, y1 + 116 * u,
                      "Verbergen" if self.pw_show else "Anzeigen", PANEL, TEXT, self.wifi_toggle_show, size=16)
            by = y1 + 144 * u
            self.pill(x1 + 40 * u, by - 22 * u, x1 + 230 * u, by + 22 * u, "Verbinden", ACCENT, "white", self.wifi_submit,
                      outline=ACCENT, size=18)
            self.pill(x1 + 250 * u, by - 22 * u, x1 + 440 * u, by + 22 * u, "Abbrechen", PANEL, TEXT, self.wifi_cancel_pw, size=18)
            return y1 + ch + 16 * u
        sh = 78 * u
        self.rrect(x1, y1, x2, y1 + sh, 22 * u, fill=CARD2, outline=LINE, width=1)
        self.icon("wifi" if w["cur"] else "nonet", x1 + 50 * u, y1 + sh / 2, 14 * u, ACCENT if w["cur"] else DIM, CARD2)
        if w["busy"]:
            top, topc, main = "Verbinde …", AMBER, w["busy"]
        elif w["msg"]:
            top, topc, main = w["msg"], AMBER, w["cur"] or "Nicht verbunden"
        else:
            top, topc, main = ("Verbunden mit" if w["cur"] else "WLAN"), DIM, w["cur"] or "Nicht verbunden"
        self.txt(x1 + 92 * u, y1 + 26 * u, top, topc, 16, False, "w")
        self.txt(x1 + 92 * u, y1 + 54 * u, main[:34], TEXT, 24, True, "w")
        busy = w["scan"] or w["busy"]
        self.pill(x2 - 40 * u - 170 * u, y1 + 18 * u, x2 - 40 * u, y1 + 60 * u, "Suche …" if busy else "Neu suchen",
                  PANEL, DIM if busy else TEXT, None if busy else self.wifi_rescan, outline=LINE, size=17)
        ry = y1 + sh + 10 * u
        avail_h = max(120 * u, py2 - 16 * u - ry)
        max_rows = min(12, max(4, int(avail_h // (52 * u))))
        gap = 6 * u
        rh = (avail_h - gap * (max_rows - 1)) / max_rows
        nets = w["nets"][:max_rows]
        if not nets:
            self.txt((x1 + x2) / 2, ry + 120 * u, "Suche Netzwerke …" if w["scan"] else "Keine Netzwerke gefunden",
                     DIM, 20, False)
            return ry + 200 * u
        for i, n in enumerate(nets):
            y, use = ry + i * (rh + gap), n["use"]
            self.rrect(x1, y, x2, y + rh, 14 * u, fill=mix(CARD2, ACCENT, 0.12) if use else CARD2,
                       outline=ACCENT if use else LINE, width=2 if use else 1)
            self.txt(x1 + 26 * u, y + rh * 0.34, n["ssid"][:36], TEXT, 19, True, "w")
            sub = "Verbunden" if use else "Gespeichert" if n["saved"] else ("Gesichert" if n["secure"] else "Offen")
            self.txt(x1 + 26 * u, y + rh * 0.72, sub, ACCENT if use else DIM, 12, False, "w")
            sx, lit, base = x2 - 40 * u - 32 * u, 1 + (n["sig"] >= 25) + (n["sig"] >= 50) + (n["sig"] >= 75), y + rh * 0.72
            for b in range(4):
                bh = (5 + 3.5 * b) * u
                self.rrect(sx + b * 8 * u, base - bh, sx + b * 8 * u + 5 * u, base, 1.5 * u, fill=TEXT if b < lit else LINE)
            if n["secure"]:
                self.lock_icon(sx - 28 * u, y + rh / 2, DIM)
            if not w["busy"]:
                self.hits.append((x1, y, x2, y + rh, lambda e, n=n: self.wifi_pick(n)))
        return ry + len(nets) * (rh + gap) + 12 * u

    
    def set_speak(self):
        self.speak_on, self.dirty = not self.speak_on, True
        self.write_settings(vorlesen=self.speak_on)

    def set_voice_language(self, language):
        if language not in dict(LANGUAGE_OPTIONS) or language == self.voice_language:
            return
        self.voice_language = language
        self.write_settings(assistant_language=language)
        if self.raven:
            self.raven.set_language(language)
        label = dict(LANGUAGE_OPTIONS)[language]
        self.toast(f"RavenAI-Sprache: {label}")
        self.dirty = True

    def set_standby_on(self):
        self.standby_on, self.dirty = not self.standby_on, True
        self.write_settings(standby_on=self.standby_on)
        self.touch()

    def set_standby_min(self, m):
        self.standby_min, self.dirty = m, True
        self.write_settings(standby_min=m)
        self.touch()

    def set_update_channel(self):
        self.update_channel = "stable" if self.update_channel == "beta" else "beta"
        self.write_settings(update_channel=self.update_channel)
        if self.update_channel == "beta":
            self.toast("Alpha- und Beta-Versionen sind jetzt aktiviert.")
        else:
            self.toast("Nur stabile Vollversionen werden angezeigt.")
        self.update_info["msg"] = (
            "Update-Kanal: Testversionen" if self.update_channel == "beta"
            else "Update-Kanal: Stable"
        )
        self.dirty = True

    def check_updates(self, channel=None, required_tag=None):
        if self.update_info.get("busy") or self.update_info.get("overlay"):
            return
        selected_channel = channel if channel in ("stable", "beta") else self.update_channel
        self.update_info.update(busy=True, overlay=True, progress=2,
                                msg="Suche nach einer neuen Version …", avail=False)
        try:
            self.root.grab_set()
        except tk.TclError:
            pass
        self.dirty = True

        def job():
            result = check_github_update(selected_channel, required_tag=required_tag)
            self.q.put(("update_result", result))
            ok, latest, _url, message, tag = result
            if not ok:
                self.q.put(("update_failed", message))
                return
            if not latest:
                self.q.put(("update_finished", message))
                return
            if parse_version(latest) <= parse_version(VERSION):
                self.q.put(("update_finished", "Du bist auf dem neuesten Stand."))
                return
            if update_manager is None:
                self.q.put(("update_failed", "Das Update-Modul fehlt in picontrol/."))
                return
            try:
                self.q.put(("update_progress", ("Raven wird beendet ...", 3)))
                if self.raven:
                    self.raven.stop()
                    self.raven.join(timeout=20)
                    preload_thread = getattr(self.raven, "preload_thread", None)
                    if preload_thread and preload_thread.is_alive():
                        preload_thread.join(timeout=65)
                    if self.raven.is_alive() or (preload_thread and preload_thread.is_alive()):
                        raise RuntimeError(
                            "Raven is still stopping. The update was cancelled to protect memory."
                        )

                self.q.put(("update_progress", ("Alle geladenen KI-Modelle werden aus dem RAM entfernt ...", 5)))
                update_manager.stop_all_models(
                    lambda text, percent: self.q.put(("update_progress", (text, percent)))
                )
                self.q.put(("update_progress", ("Neue Version gefunden. Update wird vorbereitet ...", 12)))
                backup = update_manager.perform_update(
                    lambda text, percent: self.q.put(("update_progress", (text, percent + 12))),
                    ref=tag,
                )
                self.q.put(("update_installed", str(backup)))
            except Exception as exc:
                self.q.put(("update_failed", str(exc)[:350]))

        threading.Thread(target=job, daemon=True, name="PiControlUpdate").start()

    def close_update_error(self):
        self.update_info.update(overlay=False, error="")
        try:
            self.root.grab_release()
        except tk.TclError:
            pass
        self.dirty = True

    def draw_update_overlay(self):
        """Vollbild-Overlay für Update-Fortschritt oder eine lesbare Fehlermeldung."""
        cv, w, h, u = self.cv, self.w, self.h, self.u
        info = self.update_info
        cv.create_rectangle(0, 0, w, h, fill="#090a10", outline="", tags="dyn")
        cx, cy = w / 2, h / 2
        card_w = min(w * 0.82, 820 * u)
        if info.get("error"):
            
            self.hits.clear()
            card_h = min(h * 0.72, 430 * u)
            self.rrect(cx - card_w / 2, cy - card_h / 2, cx + card_w / 2,
                       cy + card_h / 2, 28 * u, fill=PANEL, outline=AMBER, width=2)
            self.txt(cx, cy - card_h / 2 + 58 * u, "Update fehlgeschlagen", AMBER, 27, True)
            lines, _ = self.wrap(str(info.get("error", "Unbekannter Fehler")), card_w - 100 * u)
            cv.create_text(cx, cy - 18 * u, text="\n".join(lines[:8]), fill=TEXT,
                           width=card_w - 100 * u, justify="center",
                           font=self.f(17, False), tags="dyn")
            bw, bh = 210 * u, 54 * u
            bx1, by1 = cx - bw / 2, cy + card_h / 2 - 86 * u
            self.rrect(bx1, by1, bx1 + bw, by1 + bh, bh / 2, fill=ACCENT, outline=ACCENT)
            self.txt(cx, by1 + bh / 2, "Schliessen", "white", 18, True)
            self.hits.append((bx1, by1, bx1 + bw, by1 + bh,
                              lambda e: self.close_update_error()))
            return
        card_h = 300 * u
        self.rrect(cx - card_w / 2, cy - card_h / 2, cx + card_w / 2,
                   cy + card_h / 2, 28 * u, fill=PANEL, outline=ACCENT, width=2)
        self.txt(cx, cy - 92 * u, "PiControl wird aktualisiert", TEXT, 29, True)
        self.txt(cx, cy - 42 * u, info.get("msg", "Bitte warten …"), DIM, 17, False)
        x1, x2 = cx - card_w * 0.36, cx + card_w * 0.36
        by = cy + 22 * u
        self.rrect(x1, by, x2, by + 16 * u, 8 * u, fill=LINE, outline="")
        pct = max(0, min(100, int(info.get("progress", 0))))
        if pct:
            self.rrect(x1, by, x1 + (x2 - x1) * pct / 100, by + 16 * u,
                       8 * u, fill=ACCENT, outline="")
        self.txt(cx, by + 52 * u, f"{pct} %", TEXT, 19, True)
        self.txt(cx, cy + 112 * u, "Bitte Raspberry Pi nicht ausschalten.", AMBER, 15, False)

    def toggle_row(self, x1, x2, y, label, caption, on, key, fn):
        u, h = self.u, 96 * self.u
        self.rrect(x1, y, x2, y + h, 24 * u, fill=CARD2, outline=LINE, width=1)
        self.txt(x1 + 36 * u, y + 36 * u, label, TEXT, 24, True, "w")
        self.txt(x1 + 36 * u, y + 68 * u, caption, DIM, 16, False, "w")
        pw, ph, ym = 100 * u, 50 * u, y + h / 2
        a = self.ease(key, 1.0 if on else 0.0, 16.0, 1.0 if on else 0.0)
        sx2 = x2 - 38 * u
        self.rrect(sx2 - pw, ym - ph / 2, sx2, ym + ph / 2, ph / 2, fill=mix(PANEL, ACCENT, a))
        r, kx = ph / 2 - 6 * u, sx2 - pw + ph / 2 + (pw - ph) * a
        self.cv.create_oval(kx - r, ym - r, kx + r, ym + r, fill=TEXT, outline="", tags="dyn")
        self.hits.append((x1, y, x2, y + h, lambda e: fn()))
        return y + h

    def settings_system(self, x1, x2, y1, py2):
        u = self.u
        y = self.toggle_row(x1, x2, y1, "Antworten vorlesen", "RavenAI liest seine Antworten laut vor.",
                            self.speak_on, "sw_speak", self.set_speak) + 14 * u
        y = self.toggle_row(x1, x2, y, "Stand-by", "Shows the clock when the screen is not used.",
                            self.standby_on, "sw_standby", self.set_standby_on) + 14 * u
        lang_h = 112 * u
        self.rrect(x1, y, x2, y + lang_h, 22 * u, fill=CARD2, outline=LINE, width=1)
        self.txt(x1 + 30 * u, y + 28 * u, "Interface language", TEXT, 21, True, "w")
        self.txt(x1 + 30 * u, y + 57 * u, "Also changes RavenAI language", DIM, 14, False, "w")
        gap = 7 * u
        chip_x = x1 + 28 * u
        chip_y = y + 72 * u
        chip_w = (x2 - x1 - 56 * u - 3 * gap) / 4
        for index, (code, label) in enumerate(LANGUAGE_OPTIONS):
            left = chip_x + index * (chip_w + gap)
            selected = code == self.voice_language
            self.rrect(left, chip_y, left + chip_w, chip_y + 32 * u, 12 * u,
                       fill=ACCENT if selected else PANEL, outline=ACCENT if selected else LINE, width=1)
            self.txt(left + chip_w / 2, chip_y + 16 * u, label, "white" if selected else TEXT, 12, True)
            self.hits.append((left, chip_y - 3 * u, left + chip_w, chip_y + 35 * u,
                              lambda e, code=code: self.set_voice_language(code)))
        y += lang_h + 14 * u
        y = self.toggle_row(
            x1, x2, y, "Alpha-/Beta-Versionen",
            "Neueste Testversionen zusätzlich zu Stable anzeigen.",
            self.update_channel == "beta", "sw_update_beta", self.set_update_channel
        ) + 14 * u
        h, on = 96 * u, self.standby_on
        self.rrect(x1, y, x2, y + h, 24 * u, fill=CARD2, outline=LINE, width=1)
        self.txt(x1 + 36 * u, y + 36 * u, "Stand-by nach", TEXT if on else DIM, 24, True, "w")
        self.txt(x1 + 36 * u, y + 68 * u, "ohne Berührung und ohne Sprachbefehl", DIM, 16, False, "w")
        cx1 = x1 + (x2 - x1) * 0.42
        cw = (x2 - 36 * u - cx1 - 4 * 10 * u) / 5
        for k, m in enumerate(STANDBY_OPTS):
            x, sel = cx1 + k * (cw + 10 * u), m == self.standby_min
            self.rrect(x, y + 26 * u, x + cw, y + 70 * u, 22 * u, fill=(ACCENT if on else LINE) if sel else PANEL,
                       outline="" if sel else LINE, width=1)
            unit = self.tr("Minute" if m == 1 else "Minuten")
            self.txt(x + cw / 2, y + 48 * u, f"{m} {unit}", ("white" if on else DIM) if sel else (TEXT if on else DIM), 17)
            if on:
                self.hits.append((x, y + 16 * u, x + cw, y + 80 * u, lambda e, m=m: self.set_standby_min(m)))
        y += h + 14 * u
        up = self.update_info
        card_h = 132 * u
        self.rrect(x1, y, x2, y + card_h, 24 * u, fill=CARD2, outline=LINE, width=1)
        self.txt(x1 + 36 * u, y + 31 * u, "Software updates", TEXT, 23, True, "w")
        self.txt(x1 + 36 * u, y + 59 * u, f"{self.tr('Installed version')} {VERSION}", DIM, 15, False, "w")
        bw = 260 * u
        self.pill(x2 - bw - 28 * u, y + (card_h - 48 * u) / 2,
                  x2 - 28 * u, y + (card_h + 48 * u) / 2,
                  "Checking…" if up["busy"] else "Check for updates",
                  PANEL, DIM if up["busy"] else TEXT,
                  None if up["busy"] else self.check_updates, outline=LINE, size=14)
        msg_col = ACCENT if up["avail"] else DIM
        status_width = max(120 * u, x2 - x1 - bw - 120 * u)
        lines, _ = self.wrap(up.get("msg", ""), status_width)
        self.cv.create_text(x1 + 36 * u, y + 96 * u, text=" ".join(self.tr(line) for line in lines[:1]),
                            fill=msg_col, width=status_width, anchor="w",
                            justify="left", font=self.f(13, False), tags="dyn")
        return y + card_h + 16 * u

    def page_power(self, px1, py1, px2, py2):
        u, cx, cy = self.u, (px1 + px2) / 2, (py1 + py2) / 2
        self.icon("power", cx, cy - 120 * u, 54 * u, ACCENT, PANEL)
        self.txt(cx, cy - 10 * u, "Herunterfahren", TEXT, 34)
        self.txt(cx, cy + 34 * u, self.tr("See you soon, {name}! RavenAI will wait until you start it again.").format(name=self.user_name), DIM, 19, False)
        ask = time.time() < self.confirm_until
        bw, bh, by = 400 * u, 84 * u, cy + 120 * u
        ac = self.ease("conf", 1.0 if ask else 0.0, 14.0, 0.0)         
        bw *= 1 + 0.1 * ac
        self.rrect(cx - bw / 2, by - bh / 2, cx + bw / 2, by + bh / 2, bh / 2, fill=mix(CARD2, ACCENT, ac),
                   outline=ACCENT, width=2)
        self.txt(cx, by, "Ja, jetzt herunterfahren" if ask else "Herunterfahren", mix(TEXT, "#ffffff", ac), 24)
        self.hits.append((cx - bw / 2, by - bh / 2, cx + bw / 2, by + bh / 2, lambda e: self.shutdown()))

    def mix(self, c1, c2, f):
        a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
        b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
        return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))

    def draw_raven(self):
        rv, cv, W, H = self.raven, self.cv, self.w, self.h
        t, state = time.time(), rv.state
        col = {"listening": ACCENT, "thinking": AMBER, "speaking": TEXT}[state]
        label = {"listening": "RavenAI hört zu", "thinking": "RavenAI denkt nach …", "speaking": "RavenAI spricht"}[state]
        cv.create_rectangle(0, 0, W, H, fill=BG, outline="", tags="dyn")
        self.hits.insert(0, (0, 0, W, H, lambda e: rv.cancel()))
        cx, cy, R = W / 2, H * 0.40, min(W, H) * 0.14
        if state == "listening":
            for i in range(3):
                p = (t * 0.7 + i / 3) % 1
                r = R * (1.0 + 0.9 * p)
                cv.create_oval(cx - r, cy - r, cx + r, cy + r, outline=self.mix(col, BG, p), width=3, tags="dyn")
        elif state == "thinking":
            for i in range(3):
                st = (t * 160 + i * 120) % 360
                for k, rr in ((1.35, st), (1.15, -st * 1.3)):
                    cv.create_arc(cx - R * k, cy - R * k, cx + R * k, cy + R * k, start=rr, extent=60,
                                  style="arc", outline=col, width=5, tags="dyn")
        for i in range(48):
            a = 2 * math.pi * i / 48
            if state == "listening":
                amp = rv.level * (0.45 + 0.55 * abs(math.sin(t * 5 + i * 0.55)))
            elif state == "speaking":
                amp = 0.25 + 0.55 * abs(math.sin(t * 6 + i * 0.45) * math.sin(t * 2.1 + i * 0.13))
            else:
                amp = 0.04
            r1, r2 = R * 1.05, R * (1.08 + 0.7 * amp)
            cv.create_line(cx + r1 * math.cos(a), cy - r1 * math.sin(a), cx + r2 * math.cos(a),
                           cy - r2 * math.sin(a), fill=col, width=3, tags="dyn")
        cv.create_oval(cx - R * 0.95, cy - R * 0.95, cx + R * 0.95, cy + R * 0.95,
                       fill=PANEL, outline=col, width=3, tags="dyn")
        g = R * (0.55 + 0.08 * math.sin(t * 3))
        cv.create_oval(cx - g, cy - g, cx + g, cy + g, fill=self.mix(col, BG, 0.7), outline="", tags="dyn")
        self.txt(cx, cy, "R", "white", int(R * 0.7 / self.u))
        self.txt(cx, H * 0.70, label, col, 28)
        if rv.heard:
            cv.create_text(cx, H * 0.78, text=self.tr("Du: ") + rv.heard[-140:], fill=TEXT, width=W * 0.8,
                           justify="center", font=self.f(20, False), tags="dyn")
        if rv.answer:
            cv.create_text(cx, H * 0.88, text=rv.answer[-200:], fill=col, width=W * 0.8,
                           justify="center", font=self.f(20), tags="dyn")
        self.txt(cx, H * 0.96, "Tippen zum Abbrechen", DIM, 12, False)


if __name__ == "__main__":
    tk_root = tk.Tk()
    App(tk_root)
    tk_root.mainloop()