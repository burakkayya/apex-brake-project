"""Varlık stüdyosu: paketlenmiş OBJ'leri oyundaki ışıkla görüntüler (three.js, başsız Chrome).

    python ArtSource/tools/studio/studio.py <çıktı klasörü> <iş> [<iş> ...]
    iş: "oyun:col&bolum=10&start=60&sec=13&ev=crash@60,topple@150"  cars:sehir  props:kar  cut:col  vitrin:orman  "drive:volkan&view=side&sec=4&ramp=70"

Aynı anda iki iş çalışır. drive kareleri <dünya>_<görünüm>/ altına, yanına da .mp4 yazılır."""
import os, re, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[3]
BROWSER = next(p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if Path(p).exists())
OUT = Path(sys.argv[1]).resolve()
LIMIT = int(os.environ.get("STUDIO_LIMIT", 170))   # iş başına saniye


def birlestir(w, v="oyun"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", str(OUT / f"{w}_{v}/%04d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(OUT / f"{w}_{v}.mp4")], check=True)


def run(job):
    kind, rest = job.split(":", 1); done = threading.Event(); res = {}; t0 = time.time()

    class H(SimpleHTTPRequestHandler):
        def __init__(s, *a): super().__init__(*a, directory=str(ROOT))
        def log_message(s, *a): pass
        def translate_path(s, p): return str(OUT / unquote(p.split('?')[0])[5:]) if p.startswith('/out/') else super().translate_path(p)
        def do_POST(s):
            body = s.rfile.read(int(s.headers.get("Content-Length", 0))); p = unquote(s.path)
            if p.startswith("/save/"):
                f = (OUT / p[6:]).resolve(); assert OUT in f.parents; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(body); res["n"] = res.get("n", 0) + 1
            else: res["msg"] = p[6:]; done.set()
            s.send_response(200); s.send_header("Content-Length", "0"); s.end_headers()

    ThreadingHTTPServer.request_queue_size = 128
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    prof = tempfile.mkdtemp(prefix="apexstudio_")
    try:
        url = f"http://127.0.0.1:{srv.server_port}/ArtSource/tools/studio/{kind if kind in ('oyun', 'vitrin', 'ada', 'bak', 'harita', 'sahne') else 'index'}.html?job={kind}&w={rest}"
        b = subprocess.Popen([BROWSER, "--headless=new", "--use-angle=d3d11", "--force_high_performance_gpu", "--no-first-run", "--disable-background-timer-throttling", f"--user-data-dir={prof}", "--window-size=1600,1280", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ok = done.wait(LIMIT); subprocess.run(["taskkill", "/PID", str(b.pid), "/T", "/F"], capture_output=True); srv.shutdown()
    finally:
        for _ in range(4):   # Chrome dosyaları geç bırakır; silinmezse sistem temizler
            shutil.rmtree(prof, ignore_errors=True)
            if not os.path.exists(prof): break
            time.sleep(.5)
    if kind == "oyun" and res.get("msg") == "ok" and "from=" not in rest:
        w = rest.split("&")[0]; v = (re.search(r"(?:^|&)ad=(\w+)", rest) or [0, "oyun"])[1]; birlestir(w, v)
    if kind == "vitrin" and res.get("msg") == "ok": birlestir(rest.split("&")[0], (re.search(r"(?:^|&)ad=(\w+)", rest) or [0, "vitrin"])[1])
    if kind == "drive" and res.get("msg") == "ok":
        w = rest.split("&")[0]; v = (re.search(r"view=(\w+)", rest) or [0, "chase"])[1]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", str(OUT / f"{w}_{v}/%04d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", str(OUT / f"{w}_{v}.mp4")], check=True)
    return f"{job}: {res.get('msg') if ok else 'ZAMAN AŞIMI'} {res.get('n', 0)} görüntü {time.time() - t0:.0f} sn"


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(run, sys.argv[2:]): print(r, flush=True)
