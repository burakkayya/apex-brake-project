"""Ekranları yerelde görüntüler: python onizle.py <çıktı kökü> [ekran ...]  ->  <kök>/onizleme/*.png (Chrome, 4 paralel)"""
import re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(sys.argv[1]).resolve(); P = R / "project"; O = R / "onizleme"; O.mkdir(exist_ok=True); H = Path(__file__).parent
shutil.copytree(H / "img", P / "img", dirs_exist_ok=True); (P / "support.js").write_text((H / "onizle.js").read_text(encoding="utf8"), encoding="utf8")
def go(f):
    w, h = re.search(r'"width":(\d+),"height":(\d+)', f.read_text(encoding="utf8")).groups()
    # başsız Chrome dar pencereyi büyütür: geniş pencere açılır, fazlası kırpılır
    n = f.name[:-8]; out = O / f"{n}.png"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--allow-file-access-from-files", "--hide-scrollbars", f"--user-data-dir={d}", f"--window-size={max(int(w), 600)},{int(h) + 100}", "--force-device-scale-factor=1.5", "--virtual-time-budget=6000", f"--screenshot={out}", f.as_uri()], capture_output=True, timeout=60)
    from PIL import Image; Image.open(out).crop((0, 0, int(int(w) * 1.5), int(int(h) * 1.5))).save(out)
with ThreadPoolExecutor(4) as ex: list(ex.map(go, [f for f in sorted(P.glob("*.dc.html")) if not sys.argv[2:] or f.name[:-8] in sys.argv[2:]]))
