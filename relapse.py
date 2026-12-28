"""
relapse code — Ako Ang Bagyo (SHEAN)
Run in VS Code terminal:
    python relapse.py

Combo: Python 3 (byte-range HTTP server + live synced terminal lyrics)
     + Native Chrome/Edge App Window (pure 60fps HTML5 Canvas video, zero controls, instant autoplay).
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import http.server
import os
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import wave
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
AUDIO_FILE = BASE_DIR / "ako-ang-bagyo.mp3"
SCENE_FILE = BASE_DIR / "scene.html"

# Terminal lyrics as (start_seconds, "text"). Empty here because the song's lyrics belong to the artist.
LYRICS: list[tuple[float, str]] = []

BROWSER_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

started_event = threading.Event()
stop_event = threading.Event()


def silent_track(folder: str) -> Path:
    """Used when there is no mp3 and YouTube cannot load: the animation reads its time from the audio."""
    path = Path(folder) / "silent.wav"
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(1)
        f.setframerate(8000)
        f.writeframes(b"\x80" * int(8000 * 273.24))
    return path


def find_browser() -> str | None:
    for path in BROWSER_CANDIDATES:
        if os.path.isfile(path):
            return path
    for name in ("chrome", "msedge", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    return None


class RelapseHandler(http.server.SimpleHTTPRequestHandler):
    audio_file = AUDIO_FILE

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def log_message(self, format: str, *args) -> None:
        # Keep VS Code terminal clean for the synced lyrics output.
        return

    def do_POST(self) -> None:
        if self.path == "/_started":
            started_event.set()
            self.send_response(204)
            self.end_headers()
            return
        if self.path == "/_ended":
            stop_event.set()
            self.send_response(204)
            self.end_headers()
            return
        self.send_response(404)
        self.end_headers()

    def do_GET(self) -> None:
        if self.path in ("/", "/?yt", "/index.html"):
            self.path = "/scene.html"

        # Serve MP3 with proper HTTP 206 byte-range support for instant audio playback.
        if self.path == "/ako-ang-bagyo.mp3":
            content_type = "audio/mpeg" if self.audio_file == AUDIO_FILE else "audio/wav"
            self._serve_range_file(self.audio_file, content_type)
            return

        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        super().do_GET()

    def _serve_range_file(self, file_path: Path, content_type: str) -> None:
        size = file_path.stat().st_size
        range_header = self.headers.get("Range")
        start = 0
        end = size - 1
        status = 200

        if range_header:
            m = re.match(r"bytes=(\d+)-(\d*)", range_header)
            if m:
                start = int(m.group(1))
                if m.group(2):
                    end = min(int(m.group(2)), size - 1)
                status = 206

        length = max(0, end - start + 1)
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()

        try:
            with file_path.open("rb") as f:
                f.seek(start)
                remaining = length
                while remaining > 0:
                    chunk = f.read(min(65536, remaining))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def get_work_area() -> tuple[int, int, int, int]:
    user32 = ctypes.windll.user32
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass
    rect = wintypes.RECT()
    if user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
        return rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top
    return 0, 0, int(user32.GetSystemMetrics(0)), int(user32.GetSystemMetrics(1))


def center_app_window(pid: int, timeout: float = 15.0) -> None:
    """Find the Chrome/Edge app window by owning PID and force-center it via Win32 SetWindowPos."""
    user32 = ctypes.windll.user32
    left, top, work_w, work_h = get_work_area()

    # Exact 16:9 comfortable centered cinema size in physical pixels (accounts for taskbar & DPI scaling)
    win_w = min(int(work_w * 0.74), int((work_h - 90) * 16 / 9))
    win_h = int(win_w * 9 / 16) + 34  # thin native app title bar
    x = left + (work_w - win_w) // 2
    y = top + (work_h - win_h) // 2

    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    found_hwnd: list[int] = []

    def enum_cb(hwnd: int, _lparam: int) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        if user32.GetWindowTextLengthW(hwnd) <= 0:
            return True
        # Match by PID, not title: VS Code's title also contains the folder name "relapse code".
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid:
            found_hwnd.append(hwnd)
            return False
        return True

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and not stop_event.is_set():
        found_hwnd.clear()
        user32.EnumWindows(WNDENUMPROC(enum_cb), 0)
        if found_hwnd:
            hwnd = found_hwnd[0]
            SW_RESTORE = 9
            HWND_TOP = 0
            SWP_SHOWWINDOW = 0x0040
            user32.ShowWindow(hwnd, SW_RESTORE)
            user32.SetWindowPos(hwnd, HWND_TOP, x, y, win_w, win_h, SWP_SHOWWINDOW)
            time.sleep(0.18)
            user32.SetWindowPos(hwnd, HWND_TOP, x, y, win_w, win_h, SWP_SHOWWINDOW)
            user32.SetForegroundWindow(hwnd)
            return
        time.sleep(0.08)


ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def render_centered_terminal(current_line: str = "", timestamp: str = "") -> None:
    """Render title + active lyric centered both horizontally and vertically inside the terminal."""
    size = shutil.get_terminal_size((100, 24))
    cols, rows = size.columns, size.lines

    lines = [
        "\033[1mRELAPSE CODE\033[0m  \033[90m·  Ako Ang Bagyo — SHEAN\033[0m",
        "\033[90m" + ("─" * min(54, max(20, cols - 4))) + "\033[0m",
        "",
        f"\033[90m[{timestamp}]\033[0m  \033[97m{current_line}\033[0m" if current_line else "\033[90m♪  playing...\033[0m",
        "",
        "\033[90m[Space] Pause/Play   [F / Double-click] Fullscreen   [Esc / Close] Exit\033[0m",
    ]

    top_pad = max(0, (rows - len(lines)) // 2)
    out = ["\033[2J\033[H"]
    out.extend("\n" for _ in range(top_pad))
    for ln in lines:
        vis = len(ANSI_RE.sub("", ln))
        pad = max(0, (cols - vis) // 2)
        out.append(f"{' ' * pad}{ln}\n")
    sys.stdout.write("".join(out))
    sys.stdout.flush()


def stream_terminal_lyrics() -> None:
    if not started_event.wait(timeout=15):
        return
    t0 = time.monotonic()
    idx = 0
    render_centered_terminal()
    while idx < len(LYRICS) and not stop_event.is_set():
        elapsed = time.monotonic() - t0
        ts, line = LYRICS[idx]
        if elapsed >= ts:
            mins = int(ts // 60)
            secs = int(ts % 60)
            render_centered_terminal(line, f"{mins}:{secs:02d}")
            idx += 1
        else:
            stop_event.wait(timeout=min(0.15, ts - elapsed))


def main() -> int:
    if not SCENE_FILE.is_file():
        print("Missing scene.html in:", BASE_DIR)
        return 1

    browser = find_browser()
    if not browser:
        print("Chrome or Microsoft Edge is required to open the native video window.")
        return 1

    # Enable ANSI colors & center initial terminal screen
    os.system("")
    render_centered_terminal()

    profile_dir = tempfile.mkdtemp(prefix="relapse-code-")
    if not AUDIO_FILE.is_file():
        RelapseHandler.audio_file = silent_track(profile_dir)

    server = ReusableTCPServer(("127.0.0.1", 0), RelapseHandler)
    port = server.server_address[1]
    # No mp3: the page plays the song from the artist's YouTube upload instead.
    url = f"http://127.0.0.1:{port}/" + ("" if AUDIO_FILE.is_file() else "?yt")

    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    lyric_thread = threading.Thread(target=stream_terminal_lyrics, daemon=True)
    lyric_thread.start()

    proc = subprocess.Popen(
        [
            browser,
            f"--app={url}",
            "--window-size=1024,576",
            "--autoplay-policy=no-user-gesture-required",
            f"--user-data-dir={profile_dir}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-extensions",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # Force-center the native video window via Win32 API (immune to Windows DPI scaling & Chrome profile quirks)
    threading.Thread(target=center_app_window, args=(proc.pid,), daemon=True).start()

    try:
        while proc.poll() is None:
            if stop_event.is_set():
                time.sleep(1.5)
                break
            time.sleep(0.25)
    except KeyboardInterrupt:
        pass
    finally:
        stop_event.set()
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
        server.shutdown()
        server.server_close()
        shutil.rmtree(profile_dir, ignore_errors=True)
        render_centered_terminal("ended", "--:--")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
