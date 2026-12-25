"""Arayüz görsellerini Unity'ye hazırlar: simge atlası, logo, dünya adaları, kartlar, haritalar, gök → Assets/_Game/Resources/UI

    python ArtSource/ui/mobil/unity.py"""
import re
from pathlib import Path
from PIL import Image, ImageDraw
from kit import B3, W3, Y3, ico, sky
H = Path(__file__).parent; O = H.parents[2] / "Assets/_Game/Resources/UI"
AD = "coin accel speed tire energy gear world map pause play back retry home lock check flag sound music buzz next bulb".split()
IS = [(n, None) for n in AD] + [("lock", Y3), ("sound", B3), ("music", B3), ("buzz", B3), ("star", Y3), ("star", ("#8E9BC2", "#7482AE", "#5C6995")), ("calendar", W3), ("flame", None), ("medal", W3), ("car", W3), ("eye", B3)]   # sonrakiler renkli: Stil.Adlar ile aynı sıra


def ciz(s, w, h, k, zemin=(0, 0, 0, 0)):
    m = Image.new("RGBA", (w * k, h * k), zemin); d = ImageDraw.Draw(m); vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', s)[1].split()]; o = w * k / vb[2]
    for p, c in re.findall(r'<polygon points="([^"]+)" fill="(#\w+)"', s): d.polygon([tuple(float(a) * o for a in q.split(",")) for q in p.split()], fill=c)
    return m


atlas = Image.new("RGBA", (1024, 512))
for i, (n, c) in enumerate(IS):
    g = ciz(ico(n, 24, c), 24, 24, 40).convert("RGBa").resize((112, 112), Image.LANCZOS).convert("RGBA"); atlas.paste(g, (i % 8 * 128 + 8, i // 8 * 128 + 8))
O.mkdir(parents=True, exist_ok=True); atlas.save(O / "simgeler.png", optimize=True)
ciz(sky(390, 844, 5, True, 0), 390, 844, 4).convert("RGB").resize((780, 1688), Image.LANCZOS).save(O / "gok.jpg", quality=90)
(O / "Logo").mkdir(exist_ok=True); (O / "Dunya").mkdir(exist_ok=True)
for n in ("disk", "kaliper", "yazi"): Image.open(H / f"img/logo_{n}.png").convert("RGBA").save(O / f"Logo/logo_{n}.png", optimize=True)
for f in sorted((H / "img").glob("island_*.png")):
    m = Image.open(f).convert("RGBA"); m.thumbnail((700, 700)); t = Image.new("RGBA", (704, 704)); t.paste(m, ((704 - m.width) // 2, 704 - m.height)); t.save(O / f"Dunya/{f.stem[7:]}_ada.png", optimize=True)
for f in (H / "img").glob("kart_*.jpg"): (O / f"Dunya/{f.stem[5:]}_kart.jpg").write_bytes(f.read_bytes())
for f in (H / "img").glob("harita_*.jpg"): (O / f"Dunya/{f.stem[7:]}_harita.jpg").write_bytes(f.read_bytes())
print(sum(f.stat().st_size for f in O.rglob("*") if f.suffix in (".png", ".jpg")) // 1024, "KB")
