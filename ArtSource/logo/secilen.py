"""Seçilen logo (3. Fren Diski) -> arayüz parçaları: dönen disk, duran kaliper + A, yazı, uygulama simgesi. python secilen.py"""
import re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image
sys.dont_write_bytecode = True
import logo as L
H = Path(__file__).parent; O = H.parent / "ui/mobil/img"; T = Path(tempfile.mkdtemp())
m = L.disc_mark(); cut = m.index("<g mask"); end = m.index("</g>", cut) + 4
mask, ring, rest = m[:cut], m[cut:end], m[end:]
spin = re.sub(r'<path d="[^"]*" fill="#000"/></mask>', "</mask>", mask)            # dönen diskte kaliper boşluğu yok
gap = f'<path d="{re.search(r"<path d=.([^ ].*?). fill=.#000./></mask>", mask).group(1)}" fill="#1A1F3A"/>'   # kaliperin koyu yuvası
two = L.two("dark", 500, 380, 124, 522, 124)[0]
J = {"logo_disk": (spin + ring, "0 0 200 200", 480, 480), "logo_kaliper": (gap + rest, "0 0 200 200", 480, 480), "logo_yazi": (two, "150 360 700 310", 1120, 496)}
for n, (b, vb, w, h) in J.items():
    (T / f"{n}.html").write_text(f'<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}" style="display:block">{b}</svg>', "utf8")
ic = (H / "svg/disk_ikon.svg").read_text("utf8"); (T / "logo_ikon.html").write_text(f'<body style="margin:0">{ic.replace("<svg ", "<svg style=display:block ", 1)}', "utf8"); J["logo_ikon"] = (0, 0, 512, 512)
for n, (_, _, w, h) in J.items():
    subprocess.run(["C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--hide-scrollbars", "--default-background-color=00000000", f"--user-data-dir={T / 'p'}", f"--window-size={w},{h}", f"--screenshot={O / (n + '.png')}", (T / f"{n}.html").as_uri()], capture_output=True)
    q = Image.open(O / f"{n}.png").convert("RGBA").crop((0, 0, w, h)); q = q.crop(q.getbbox()) if n == "logo_yazi" else q; q.save(O / f"{n}.png", optimize=True); print(n, q.size)
