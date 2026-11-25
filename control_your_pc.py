# -*- coding: utf-8 -*-
"""Control Your PC

Control a Mac on your local network from a Windows PC over SSH: status, wake and sleep,
volume, notifications, clipboard, remote terminal and Claude Code, file transfer and
screenshots.

Only Windows' built-in OpenSSH tools (ssh, scp, ssh-keygen) are used. The app talks to no
outside service; traffic stays between this PC and your Mac.
"""
from __future__ import annotations

import base64
import ctypes
import functools
import io
import json
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from ctypes import wintypes
from datetime import datetime
from pathlib import Path

import webview

try:
    from PIL import Image
except ImportError:
    Image = None

APP_NAME = "Control Your PC"
VERSION = "1.0.0"
CONFIG_DIR = Path.home() / ".control-your-pc"
CONFIG_FILE = CONFIG_DIR / "settings.json"
HISTORY_FILE = CONFIG_DIR / "commands.json"
TEMP_DIR = Path(tempfile.gettempdir()) / "control-your-pc"
DEFAULTS = {
    "host": "",
    "user": "",
    "key": str(Path.home() / ".ssh" / "id_ed25519_control_your_pc"),
    "remote_dir": "~/Desktop",
    "download_dir": str(Path.home() / "Downloads" / "Mac"),
    "mac_address": "",
}
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
NEW_CONSOLE = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")
MAC_RE = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")


class UserError(Exception):
    """An error shown to the user as-is."""


def base_dir() -> Path:
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))


# ---------------------------------------------------------------- helpers

def load_settings() -> dict:
    s = dict(DEFAULTS)
    try:
        data = json.loads(CONFIG_FILE.read_text("utf-8"))
        s.update({k: v for k, v in data.items() if k in DEFAULTS and isinstance(v, str)})
    except (OSError, ValueError):
        pass
    return s


def shell_path(p: str) -> str:
    """A quoted path for the Mac shell; a leading ~ becomes $HOME."""
    p = (p or "").strip().rstrip("/") or "~"
    if p == "~":
        return '"$HOME"'
    if p.startswith("~/"):
        return '"$HOME"/' + shlex.quote(p[2:])
    return shlex.quote(p)


def scp_path(p: str) -> str:
    """A path for scp (SFTP mode): ~/x is written relative to the home folder."""
    p = (p or "").strip().rstrip("/") or "~"
    if p == "~":
        return "."
    return p[2:] if p.startswith("~/") else p


def ssh_error(code: int, err: str) -> str:
    if "REMOTE HOST IDENTIFICATION HAS CHANGED" in err or "Host key verification failed" in err:
        return ("The Mac's identity changed since the last connection. If you didn't reinstall it, "
                "don't connect. If you did, remove its old line from ~/.ssh/known_hosts.")
    if "Permission denied" in err:
        return "The Mac rejected the key. Install it from Setup."
    if "Could not resolve" in err or "No such host" in err:
        return "Mac not found. Check the address and that both computers are on the same network."
    if "timed out" in err or "Connection refused" in err or "No route" in err:
        return "Can't reach the Mac. It may be asleep, or Remote Login is off."
    lines = [s for s in err.strip().splitlines() if s.strip()]
    return lines[-1] if lines else f"Command exited with code {code}."


def send_magic_packet(mac_address: str) -> None:
    if not MAC_RE.match(mac_address or ""):
        raise UserError("The Mac's hardware address is unknown. Connect once while it's awake.")
    raw = bytes.fromhex(re.sub(r"[:-]", "", mac_address))
    packet = b"\xff" * 6 + raw * 16
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        for port in (9, 7):
            s.sendto(packet, ("255.255.255.255", port))


def _clipboard_api():
    u32 = ctypes.WinDLL("user32", use_last_error=True)
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    u32.OpenClipboard.argtypes = [wintypes.HWND]
    u32.OpenClipboard.restype = wintypes.BOOL
    u32.GetClipboardData.argtypes = [wintypes.UINT]
    u32.GetClipboardData.restype = wintypes.HANDLE
    u32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    u32.SetClipboardData.restype = wintypes.HANDLE
    k32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    k32.GlobalLock.restype = ctypes.c_void_p
    k32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    k32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    k32.GlobalAlloc.restype = wintypes.HGLOBAL
    return u32, k32


def clipboard_get() -> str:
    u32, k32 = _clipboard_api()
    if not u32.OpenClipboard(None):
        raise UserError("The clipboard is busy. Try again.")
    try:
        h = u32.GetClipboardData(13)  # CF_UNICODETEXT
        if not h:
            return ""
        p = k32.GlobalLock(h)
        try:
            return ctypes.wstring_at(p)
        finally:
            k32.GlobalUnlock(h)
    finally:
        u32.CloseClipboard()


def clipboard_set(text: str) -> None:
    data = text.encode("utf-16-le") + b"\x00\x00"
    u32, k32 = _clipboard_api()
    if not u32.OpenClipboard(None):
        raise UserError("The clipboard is busy. Try again.")
    try:
        u32.EmptyClipboard()
        h = k32.GlobalAlloc(0x0002, len(data))  # GMEM_MOVEABLE
        p = k32.GlobalLock(h)
        ctypes.memmove(p, data, len(data))
        k32.GlobalUnlock(h)
        u32.SetClipboardData(13, h)
    finally:
        u32.CloseClipboard()


class Mac:
    """An immutable snapshot of one connection, safe to use from worker threads."""

    def __init__(self, target: str, key: str) -> None:
        self.target = target
        self.key = key

    def options(self, batch: bool = True) -> list[str]:
        o = ["-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=8",
             "-o", "ServerAliveInterval=15"]
        if self.key and Path(self.key).is_file():
            o = ["-i", self.key, "-o", "IdentitiesOnly=yes"] + o
        if batch:
            o += ["-o", "BatchMode=yes"]
        return o

    def run(self, body: str, timeout: int | None = 60) -> str:
        """Runs a /bin/sh script on the Mac and returns its output."""
        # The script goes over stdin; { } </dev/null keeps inner commands from reading the rest of it.
        script = "{\n" + body.strip() + "\n} </dev/null\n"
        r = subprocess.run(["ssh", *self.options(), self.target, "/bin/sh -s"],
                           input=script.encode("utf-8"), capture_output=True, timeout=timeout,
                           creationflags=NO_WINDOW)
        out = r.stdout.decode("utf-8", "replace")
        err = r.stderr.decode("utf-8", "replace")
        if r.returncode == 255:
            raise UserError(ssh_error(r.returncode, err))
        if r.returncode != 0:
            raise UserError((err.strip() or out.strip() or f"Command exited with code {r.returncode}.")[-400:])
        return out

    def scp(self, args: list[str], cwd: str) -> None:
        r = subprocess.run(["scp", *self.options(), *args], cwd=cwd, capture_output=True,
                           stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)
        if r.returncode != 0:
            raise UserError(ssh_error(r.returncode, r.stderr.decode("utf-8", "replace")))


def endpoint(fn):
    """Wraps an API method so JavaScript always receives {ok, data} or {ok, error}."""
    @functools.wraps(fn)
    def wrap(self, *args):
        try:
            return {"ok": True, "data": fn(self, *args)}
        except UserError as e:
            return {"ok": False, "error": str(e)}
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": "The Mac didn't respond in time."}
        except FileNotFoundError:
            return {"ok": False, "error": "OpenSSH client not found. Add it in Settings → System → Optional features."}
        except Exception as e:  # anything unexpected still reaches the UI
            return {"ok": False, "error": f"{type(e).__name__}: {e}"}
    return wrap


STATUS_SCRIPT = r"""
echo CONNECTED
echo "name=$(scutil --get ComputerName 2>/dev/null)"
echo "model=$(sysctl -n hw.model 2>/dev/null)"
echo "macos=$(sw_vers -productVersion 2>/dev/null)"
echo "battery=$(pmset -g batt 2>/dev/null | grep -Eo '[0-9]+%; [^;]+' | head -n 1)"
echo "uptime=$(uptime | sed -E 's/.* up (.*), [0-9]+ users?.*/\1/')"
echo "disk=$(df -h /System/Volumes/Data 2>/dev/null | awk 'NR==2 {print $4 "|" $2}')"
echo "volume=$(osascript -e 'output volume of (get volume settings)' 2>/dev/null)"
echo "mac_address=$(ifconfig en0 2>/dev/null | awk '/ether/ {print $2}')"
CL=$(/bin/zsh -lic 'command -v claude' 2>/dev/null | tail -n 1)
echo "claude=${CL:-none}"
"""

TERMINAL_SCRIPT = r"""
on run argv
  set cmd to item 1 of argv
  set wid to (item 2 of argv) as integer
  set startCmd to item 3 of argv
  set t to missing value
  tell application "Terminal"
    activate
    try
      set t to selected tab of window id wid
    end try
    if t is missing value then
      set t to do script startCmd
      delay 0.6
      set wid to id of front window
    end if
    set index of window id wid to 1
    repeat 25 times
      if not busy of t then exit repeat
      delay 0.2
    end repeat
    if busy of t then
      -- something is still running there (top, an editor...): use a fresh window instead
      set t to do script startCmd
      delay 0.6
      set wid to id of front window
    end if
    set prevLen to count of characters of (history of t as text)
    do script cmd in t
    delay 0.4
    set stillBusy to true
    repeat 300 times
      if not busy of t then
        set stillBusy to false
        exit repeat
      end if
      delay 0.2
    end repeat
    delay 0.2
    set h to history of t as text
    set n to count of characters of h
    if n > prevLen then
      set addedText to text (prevLen + 1) thru n of h
    else
      set addedText to ""
    end if
  end tell
  return (wid as text) & linefeed & (stillBusy as text) & linefeed & addedText
end run
"""

DEMO_STATUS = {"name": "MacBook Pro", "model": "Mac16,1", "macos": "26.1", "battery": "84%; charging",
               "uptime": "2 days, 4:12", "disk": "312Gi|460Gi", "volume": "35", "claude": "/usr/local/bin/claude"}
DEMO_FILES = [("Project brief.pdf", 482_113, 3600), ("Clips/intro.mov", 184_220_331, 7200),
              ("Clips/outro.mov", 96_400_102, 9000), ("Screenshot 2026-11-25.png", 2_311_042, 86000),
              ("notes.md", 4_120, 172000)]


class Api:
    def __init__(self, demo: bool = False) -> None:
        self._demo = demo
        self._s = dict(DEFAULTS) if demo else load_settings()
        if demo:
            self._s.update(host="MacBook.local", user="you", download_dir=r"C:\Users\you\Downloads\Mac",
                           key=r"C:\Users\you\.ssh\id_ed25519_control_your_pc")
        self._window = None
        self._last_shot: Path | None = None
        self._term_window = 0  # id of the Terminal window on the Mac that receives commands

    # ------------------------------------------------------------ internals

    def _save(self) -> None:
        if self._demo:
            return
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps(self._s, ensure_ascii=False, indent=2), "utf-8")

    def _mac(self) -> Mac:
        h, u = self._s["host"].strip(), self._s["user"].strip()
        if not h:
            raise UserError("Add your Mac's address in Setup first.")
        if not NAME_RE.match(h) or h.startswith("-"):
            raise UserError("The address may only contain letters, digits, dots, dashes and underscores.")
        if u and (not NAME_RE.match(u) or u.startswith("-")):
            raise UserError("The username may only contain letters, digits, dots, dashes and underscores.")
        return Mac(f"{u}@{h}" if u else h, self._s["key"].strip())

    def _do(self, body: str, timeout: int = 60) -> str:
        if self._demo:
            return ""
        return self._mac().run(body, timeout)

    def _key_path(self) -> Path:
        return Path(self._s["key"].strip() or DEFAULTS["key"])

    def _toast(self, message: str, kind: str = "") -> None:
        if self._window:
            self._window.evaluate_js(f"toast({json.dumps(message)}, {json.dumps(kind)})")

    def _console(self, remote: str) -> bool:
        mac = self._mac()
        args = ["ssh", *mac.options(batch=False), "-t", mac.target, remote]

        def watch():
            start = time.monotonic()
            code = subprocess.Popen(args, creationflags=NEW_CONSOLE).wait()
            if code != 0 and time.monotonic() - start < 8:
                self._toast("The window closed right away. Test the connection in Setup.", "error")
        threading.Thread(target=watch, daemon=True).start()
        return True

    # ------------------------------------------------------------ settings

    @endpoint
    def get_settings(self):
        k = self._key_path()
        return {**self._s, "key_ready": self._demo or (k.is_file() and Path(str(k) + ".pub").is_file()),
                "version": VERSION, "demo": self._demo}

    @endpoint
    def save_settings(self, patch):
        for k, v in (patch or {}).items():
            if k in DEFAULTS and isinstance(v, str):
                self._s[k] = v.strip()
        self._save()
        return self.get_settings()["data"]

    # ------------------------------------------------------------ overview

    @endpoint
    def status(self):
        if self._demo:
            d = dict(DEMO_STATUS)
        else:
            out = self._mac().run(STATUS_SCRIPT, 30)
            if "CONNECTED" not in out:
                raise UserError("Unexpected reply from the Mac.")
            d = dict(line.split("=", 1) for line in out.splitlines() if "=" in line)
            mac_address = d.get("mac_address", "")
            if MAC_RE.match(mac_address) and mac_address != self._s["mac_address"]:
                self._s["mac_address"] = mac_address
                self._save()
        battery = d.get("battery", "")
        pct, _, state = battery.partition(";")
        free, _, total = d.get("disk", "").partition("|")
        return {
            "name": d.get("name") or "Mac", "model": d.get("model", ""), "macos": d.get("macos", ""),
            "battery": pct.strip(), "battery_state": state.strip(),
            "uptime": d.get("uptime", "").replace("  ", " "),
            "disk_free": free.replace("Gi", " GB").replace("Ti", " TB"),
            "disk_total": total.replace("Gi", " GB").replace("Ti", " TB"),
            "volume": int(d["volume"]) if d.get("volume", "").isdigit() else None,
            "claude": d.get("claude", "none") != "none",
            "mac_address": self._s["mac_address"],
        }

    @endpoint
    def wake(self):
        send_magic_packet(self._s["mac_address"])
        return True

    @endpoint
    def power(self, kind):
        scripts = {
            "display_off": "pmset displaysleepnow",
            "sleep": "(sleep 1; pmset sleepnow) >/dev/null 2>&1 &",
            "keep_awake": "nohup caffeinate -dimsu -t 3600 >/dev/null 2>&1 &",
            "release": "pkill -f 'caffeinate -dimsu -t'; true",
        }
        if kind not in scripts:
            raise UserError("Unknown action.")
        self._do(scripts[kind])
        return True

    @endpoint
    def set_volume(self, level):
        n = max(0, min(100, int(level)))
        self._do(f"osascript -e 'set volume output volume {n}' -e 'set volume without output muted'")
        return n

    @endpoint
    def mute(self):
        self._do("osascript -e 'set volume with output muted'")
        return True

    @endpoint
    def notify(self, text):
        text = (text or "").strip()
        if not text:
            raise UserError("Type a message first.")
        self._do("osascript -e 'on run argv' -e 'display notification (item 1 of argv) "
                 f"with title \"{APP_NAME}\"' -e 'end run' {shlex.quote(text)}")
        return True

    @endpoint
    def open_app(self, name):
        name = (name or "").strip()
        if not name:
            raise UserError("Type an app name, like Safari.")
        self._do(f"open -a {shlex.quote(name)}")
        return True

    @endpoint
    def open_url(self, url):
        url = (url or "").strip()
        if not re.match(r"^https?://\S+$", url):
            raise UserError("Links must start with http:// or https://.")
        self._do(f"open {shlex.quote(url)}")
        return True

    @endpoint
    def send_clipboard(self):
        text = clipboard_get()
        if not text:
            raise UserError("There's no text on this PC's clipboard.")
        enc = base64.b64encode(text.encode("utf-8")).decode("ascii")
        self._do(f"printf '%s' '{enc}' | base64 -D | LANG=en_US.UTF-8 pbcopy")
        return len(text)

    @endpoint
    def fetch_clipboard(self):
        out = "" if self._demo else self._mac().run("LANG=en_US.UTF-8 pbpaste | base64")
        text = base64.b64decode("".join(out.split())).decode("utf-8", "replace")
        clipboard_set(text)
        return len(text)

    # ------------------------------------------------------------ terminal

    @endpoint
    def open_terminal(self):
        d = shell_path(self._s["remote_dir"])
        return self._console(f"mkdir -p {d} && cd {d} && exec /bin/zsh -l")

    @endpoint
    def open_claude(self, prompt, unlock):
        d = shell_path(self._s["remote_dir"])
        prompt = " ".join((prompt or "").split())
        inner = f"cd {d} && exec claude" + (f" {shlex.quote(prompt)}" if prompt else "")
        if unlock:
            inner = 'security unlock-keychain "$HOME/Library/Keychains/login.keychain-db" && ' + inner
        return self._console(f"mkdir -p {d} && exec /bin/zsh -lic {shlex.quote(inner)}")

    @endpoint
    def run_command(self, command):
        command = (command or "").strip()
        if not command:
            raise UserError("Type a command first.")
        if self._demo:
            return "Hello from your Mac\n[exit 0]"
        d = shell_path(self._s["remote_dir"])
        return self._mac().run(f"cd {d} 2>/dev/null || cd \"$HOME\"\n"
                               f"/bin/zsh -lc {shlex.quote(command)} 2>&1\necho \"[exit $?]\"", 180)

    @endpoint
    def send_to_terminal(self, command):
        """Types the command into a Terminal window on the Mac, waits for it, returns what it printed."""
        command = (command or "").strip()
        if not command:
            raise UserError("Type a command first.")
        if self._demo:
            return {"output": f"you@MacBook Desktop % {command}\nHello from your Mac\n", "running": False}
        d = shell_path(self._s["remote_dir"])
        start = f"mkdir -p {d} 2>/dev/null; cd {d} 2>/dev/null || cd \"$HOME\"; clear"
        body = ("export LANG=en_US.UTF-8\n"
                f"osascript - {shlex.quote(command)} {int(self._term_window)} {shlex.quote(start)} <<'APPLESCRIPT'\n"
                + TERMINAL_SCRIPT.strip() + "\nAPPLESCRIPT\n")
        try:
            out = self._mac().run(body, 150)
        except UserError as e:
            msg = str(e)
            if "-1743" in msg or "Not authorized" in msg:
                raise UserError("Your Mac blocked this. On the Mac, click OK when asked to let sshd control "
                                "Terminal, or allow it in Privacy & Security → Automation.")
            if "-1712" in msg or "-600" in msg or "-10810" in msg:
                raise UserError("Terminal couldn't open on your Mac. Make sure you're logged in on the Mac.")
            raise
        wid, running, output = (out.split("\n", 2) + ["", "", ""])[:3]
        if wid.strip().isdigit():
            self._term_window = int(wid.strip())
        return {"output": output.replace("\r", ""), "running": running.strip() == "true"}

    @endpoint
    def clear_terminal(self):
        """Clears the Terminal window on the Mac that receives commands."""
        if self._demo or not self._term_window:
            return True
        script = f'tell application "Terminal" to do script "clear" in selected tab of window id {int(self._term_window)}'
        self._do("osascript -e " + shlex.quote(script))
        return True

    @endpoint
    def get_history(self):
        if self._demo:
            now = time.time()
            return [{"cmd": "ls -la", "at": now - 60}, {"cmd": "git status", "at": now - 600},
                    {"cmd": "brew update && brew upgrade", "at": now - 3600}]
        try:
            items = json.loads(HISTORY_FILE.read_text("utf-8"))
        except (OSError, ValueError):
            return []
        return [i for i in items if isinstance(i, dict) and isinstance(i.get("cmd"), str)][:200]

    @endpoint
    def save_history(self, items):
        clean = [{"cmd": str(i.get("cmd", ""))[:4000], "at": float(i.get("at") or 0)}
                 for i in (items or []) if isinstance(i, dict) and str(i.get("cmd", "")).strip()][:200]
        if not self._demo:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            HISTORY_FILE.write_text(json.dumps(clean, ensure_ascii=False, indent=2), "utf-8")
        return True

    # ------------------------------------------------------------ files

    @endpoint
    def list_files(self):
        if self._demo:
            now = time.time()
            return [{"name": n, "size": s, "mtime": now - a} for n, s, a in DEMO_FILES]
        out = self._mac().run(f"""
d={shell_path(self._s['remote_dir'])}
cd "$d" || exit 4
find . -maxdepth 2 -type f ! -path '*/.*' -exec stat -f '%m%t%z%t%N' {{}} +
""")
        rows = []
        for line in out.splitlines():
            p = line.split("\t", 2)
            if len(p) == 3 and p[0].isdigit() and p[1].isdigit():
                rows.append({"name": p[2][2:] if p[2].startswith("./") else p[2],
                             "size": int(p[1]), "mtime": int(p[0])})
        rows.sort(key=lambda r: r["mtime"], reverse=True)
        return rows[:2000]

    @endpoint
    def pick_upload(self):
        kind = getattr(getattr(webview, "FileDialog", None), "OPEN", None) or webview.OPEN_DIALOG
        paths = self._window.create_file_dialog(kind, allow_multiple=True) or []
        paths = [str(p) for p in paths]
        if not paths:
            return {"paths": [], "conflicts": []}
        names = [Path(p).name for p in paths]
        if len(set(names)) != len(names):
            raise UserError("Two of the selected files share a name.")
        body = f'd={shell_path(self._s["remote_dir"])}\nmkdir -p "$d" || exit 4\n' + "".join(
            f'[ -e "$d"/{shlex.quote(n)} ] && echo {shlex.quote(n)}\n' for n in names) + "true"
        conflicts = [s for s in self._do(body).splitlines() if s.strip()]
        return {"paths": paths, "conflicts": conflicts}

    @endpoint
    def upload(self, paths, overwrite):
        mac = self._mac()
        files = [Path(p) for p in paths]
        if not overwrite:
            body = f'd={shell_path(self._s["remote_dir"])}\n' + "".join(
                f'[ -e "$d"/{shlex.quote(p.name)} ] && echo {shlex.quote(p.name)}\n' for p in files) + "true"
            taken = set(self._do(body).splitlines())
            files = [p for p in files if p.name not in taken]
        if self._demo or not files:
            return len(files)
        dest = f"{mac.target}:{scp_path(self._s['remote_dir'])}/"
        groups: dict[Path, list[str]] = {}
        for p in files:
            groups.setdefault(p.parent, []).append("./" + p.name)
        for folder, names in groups.items():
            mac.scp([*names, dest], cwd=str(folder))
        return len(files)

    @endpoint
    def download(self, names):
        if not names:
            raise UserError("Select files first.")
        mac = self._mac()
        local = Path(self._s["download_dir"] or DEFAULTS["download_dir"])
        local.mkdir(parents=True, exist_ok=True)
        root = scp_path(self._s["remote_dir"])
        for name in names:
            base = Path(name).name
            target, n = local / base, 2
            while target.exists():  # never overwrite a local file
                target = local / f"{Path(base).stem}-{n}{Path(base).suffix}"
                n += 1
            if not self._demo:
                mac.scp([f"{mac.target}:{root}/{name}", target.name], cwd=str(local))
        return {"count": len(names), "folder": str(local)}

    @endpoint
    def open_on_mac(self, names):
        if not names:
            raise UserError("Select files first.")
        d = shell_path(self._s["remote_dir"])
        self._do(f"d={d}\n" + "".join(f'open "$d"/{shlex.quote(n)}\n' for n in names[:10]))
        return min(len(names), 10)

    @endpoint
    def choose_download_dir(self):
        kind = getattr(getattr(webview, "FileDialog", None), "FOLDER", None) or webview.FOLDER_DIALOG
        picked = self._window.create_file_dialog(kind)
        if picked:
            self._s["download_dir"] = str(Path(picked[0] if isinstance(picked, (list, tuple)) else picked))
            self._save()
        return self._s["download_dir"]

    @endpoint
    def open_download_dir(self):
        local = Path(self._s["download_dir"] or DEFAULTS["download_dir"])
        local.mkdir(parents=True, exist_ok=True)
        os.startfile(local)  # type: ignore[attr-defined]
        return True

    # ------------------------------------------------------------ screen

    @endpoint
    def screenshot(self):
        if self._demo:
            return ""
        mac = self._mac()
        path = mac.run('f="${TMPDIR:-/tmp}/control-your-pc-screen.jpg"\n'
                       'screencapture -x -t jpg "$f" || exit 7\necho "$f"', 30).strip().splitlines()[-1]
        TEMP_DIR.mkdir(parents=True, exist_ok=True)
        local = TEMP_DIR / "screen.jpg"
        mac.scp([f"{mac.target}:{path}", local.name], cwd=str(TEMP_DIR))
        self._last_shot = local
        if Image is None:
            raw = local.read_bytes()
        else:
            with Image.open(local) as im:
                im = im.convert("RGB")
                im.thumbnail((1800, 1800))
                buf = io.BytesIO()
                im.save(buf, "JPEG", quality=85)
                raw = buf.getvalue()
        return "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")

    @endpoint
    def save_screenshot(self):
        if not self._last_shot or not self._last_shot.exists():
            raise UserError("Take a screenshot first.")
        local = Path(self._s["download_dir"] or DEFAULTS["download_dir"])
        local.mkdir(parents=True, exist_ok=True)
        target = local / f"mac-screen-{datetime.now():%Y%m%d-%H%M%S}.jpg"
        shutil.copy2(self._last_shot, target)
        return str(target)

    # ------------------------------------------------------------ setup

    @endpoint
    def create_key(self):
        p = self._key_path()
        if p.exists() or Path(str(p) + ".pub").exists():
            return "exists"
        p.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-f", str(p), "-N", "", "-C", "control-your-pc"],
                           capture_output=True, stdin=subprocess.DEVNULL, creationflags=NO_WINDOW, timeout=30)
        if r.returncode != 0:
            raise UserError(r.stderr.decode("utf-8", "replace").strip() or "ssh-keygen failed.")
        return "created"

    @endpoint
    def install_key(self):
        pub = Path(str(self._key_path()) + ".pub")
        if not pub.is_file():
            raise UserError("Create a key first.")
        mac = self._mac()
        key = pub.read_bytes().strip() + b"\n"
        script = ('umask 077; mkdir -p "$HOME/.ssh"; touch "$HOME/.ssh/authorized_keys"; IFS= read -r k; '
                  'grep -qxF "$k" "$HOME/.ssh/authorized_keys" || printf "%s\\n" "$k" >> "$HOME/.ssh/authorized_keys"; '
                  'echo KEY_INSTALLED')
        args = ["ssh", "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=8",
                "-o", "PreferredAuthentications=keyboard-interactive,password",
                mac.target, "/bin/sh -c " + shlex.quote(script)]
        # A console opens so you can type your Mac password there; the app never sees it.
        proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, creationflags=NEW_CONSOLE)
        out, _ = proc.communicate(key, timeout=300)
        if b"KEY_INSTALLED" not in out:
            raise UserError("The key wasn't installed. The password may be wrong, or the window was closed.")
        return True


# ---------------------------------------------------------------- entry

def capture(window, path: str) -> None:
    """For the README: grabs the window after it renders, then closes it."""
    from PIL import ImageGrab
    user32 = ctypes.windll.user32
    for _ in range(60):  # wait for the page to finish rendering
        try:
            if window.evaluate_js("document.readyState") == "complete":
                break
        except Exception:
            pass
        time.sleep(0.25)
    time.sleep(2.5)
    rect = wintypes.RECT()
    saved = False
    for attempt in range(30):
        hwnd = user32.FindWindowW(None, APP_NAME)
        if hwnd:
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE; WebView2 needs a moment to repaint after this
                time.sleep(2)
            user32.SetForegroundWindow(hwnd)
            if (user32.GetWindowRect(hwnd, ctypes.byref(rect)) and rect.left > -1000
                    and rect.right - rect.left > 400 and rect.bottom - rect.top > 300):
                img = ImageGrab.grab((rect.left + 8, rect.top + 1, rect.right - 8, rect.bottom - 8))
                lo, hi = img.crop((30, 60, img.width - 30, img.height - 30)).convert("L").getextrema()
                if hi - lo > 40:  # the page has actually painted
                    img.save(path)
                    saved = True
                    break
                if attempt % 4 == 3:  # nudge WebView2 into repainting
                    window.resize(1121, 760)
                    window.resize(1120, 760)
        time.sleep(0.5)
    if not saved:
        print("capture failed: the window never painted", file=sys.stderr)
    window.destroy()


def main() -> None:
    shot = len(sys.argv) >= 3 and sys.argv[1] == "--shot"
    if shot:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    api = Api(demo=shot)
    page = sys.argv[3] if shot and len(sys.argv) > 3 else ""
    url = (base_dir() / "ui" / "index.html").as_uri() + (f"#{page}" if page else "")
    window = webview.create_window(APP_NAME, url, js_api=api, width=1120, height=760, min_size=(900, 620),
                                   background_color="#F6F6F4", x=40 if shot else None, y=40 if shot else None,
                                   on_top=shot)
    api._window = window
    if shot:
        webview.start(capture, (window, sys.argv[2]))
    else:
        webview.start()


if __name__ == "__main__":
    main()
