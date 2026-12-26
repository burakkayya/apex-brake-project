"""Stüdyodaki bölüm yerleşimlerini Unity için yazar: python aktar.py <çıktı klasörü> [dünya | dünya:bölüm ...]   → <dünya>_<bölüm>.json
Bir başsız Chrome bölümleri sırayla açar; üç Chrome aynı anda çalışır."""
import json, subprocess, sys, tempfile, threading, time, shutil
from concurrent.futures import ThreadPoolExecutor
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
from pathlib import Path as P
ROOT = P(__file__).resolve().parents[3]
BROWSER = next(p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if P(p).exists())
OUT = P(sys.argv[1]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
D = sys.argv[2:] or [w["key"] for w in json.loads((ROOT / "ArtSource/bolumler/bolumler.json").read_text("utf8"))]


def run(isler):
    done = threading.Event(); res = {"n": 0, "son": time.time()}

    class H(SimpleHTTPRequestHandler):
        def __init__(s, *a): super().__init__(*a, directory=str(ROOT))
        def log_message(s, *a): pass
        def do_POST(s):
            body = s.rfile.read(int(s.headers.get("Content-Length", 0))); p = unquote(s.path)
            if p.startswith("/save/"): (OUT / P(p[6:]).name).write_bytes(body); res["n"] += 1; res["son"] = time.time()
            else: res["msg"] = p[6:]; done.set()
            s.send_response(200); s.send_header("Content-Length", "0"); s.end_headers()

    ThreadingHTTPServer.request_queue_size = 128
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    prof = tempfile.mkdtemp(prefix="apexaktar_"); (w, b), kalan = isler[0], isler[1:]
    url = f"http://127.0.0.1:{srv.server_port}/ArtSource/tools/studio/oyun.html?w={w}&yeni=1&bolum={b}&start=75&aktar=" + ",".join(f"{x}:{y}" for x, y in kalan)
    c = subprocess.Popen([BROWSER, "--headless=new", "--use-angle=d3d11", "--no-first-run", "--disable-background-timer-throttling", f"--user-data-dir={prof}", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    while not done.wait(2) and time.time() - res["son"] < 90: pass
    subprocess.run(["taskkill", "/PID", str(c.pid), "/T", "/F"], capture_output=True); srv.shutdown(); shutil.rmtree(prof, ignore_errors=True)
    return f"{isler[0]}…{isler[-1]}: {res.get('msg', 'ZAMAN AŞIMI')} {res['n']}/{len(isler)}"


if __name__ == "__main__":
    t = time.time(); hepsi = [(w.split(":")[0], b) for w in D for b in ([int(w.split(":")[1])] if ":" in w else range(1, 11))]; n = 3; bol = [hepsi[i::n] for i in range(n)] if len(hepsi) <= 10 else [hepsi[len(hepsi) * i // n:len(hepsi) * (i + 1) // n] for i in range(n)]
    with ThreadPoolExecutor(n) as ex:
        for r in ex.map(run, [b for b in bol if b]): print(ascii(r), flush=True)
    print(f"{time.time() - t:.0f} sn")
