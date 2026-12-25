"""Modellerin köşe gölge payını hesaplar (golge.html, ekran kartında): python golge.py [dünya ...]  → ArtSource/yeni/<dünya>/ao/<Props|Cars>_<model>.bin"""
import json, subprocess, sys, tempfile, threading, time, shutil
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
ROOT = Path(__file__).resolve().parents[3]; YENI = ROOT / "ArtSource/yeni"
BROWSER = next(p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if Path(p).exists())


def dunya(w):
    done = threading.Event(); al = {}

    class H(SimpleHTTPRequestHandler):
        def __init__(s, *a): super().__init__(*a, directory=str(ROOT))
        def log_message(s, *a): pass
        def do_POST(s):
            al[unquote(s.path).split("_golge")[-1]] = s.rfile.read(int(s.headers.get("Content-Length", 0))); s.send_response(200); s.send_header("Content-Length", "0"); s.end_headers()
            if ".txt" in al: done.set()

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); prof = tempfile.mkdtemp(prefix="apexgolge_"); t = time.time()
    c = subprocess.Popen([BROWSER, "--headless=new", "--use-angle=d3d11", "--no-first-run", "--disable-background-timer-throttling", f"--user-data-dir={prof}", f"http://127.0.0.1:{srv.server_port}/ArtSource/tools/studio/golge.html?w={w}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    done.wait(280); subprocess.run(["taskkill", "/PID", str(c.pid), "/T", "/F"], capture_output=True); srv.shutdown(); shutil.rmtree(prof, ignore_errors=True)
    m = al.get(".txt", b"ZAMAN ASIMI").decode("utf8")
    if m != "ok": return f"{w}: {m}"
    k = YENI / w / "ao"; k.mkdir(exist_ok=True); y = 0; ad = json.loads(al[".json"])
    for n, b in ad: (k / f"{n}.bin").write_bytes(al[".bin"][y:y + b]); y += b
    return f"{w}: {len(ad)} model, {y / 1e6:.1f} M kose, {time.time() - t:.0f} sn"


if __name__ == "__main__":
    for w in sys.argv[1:] or [p.name for p in sorted(YENI.iterdir()) if (p / "catalog.json").exists()]: print(ascii(dunya(w)), flush=True)
