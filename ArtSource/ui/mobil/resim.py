"""Arayüz görselleri: stüdyo çekimlerinden (ada:<d>, oyun:…ad=poz|genis|temiz) python resim.py <çekim klasörü>  ->  img/"""
import json, sys
from pathlib import Path
from PIL import Image
S = Path(sys.argv[1]); H = Path(__file__).parent; O = H / "img"; O.mkdir(exist_ok=True)
D = [w["key"] for w in json.loads((H.parents[1] / "bolumler/bolumler.json").read_text("utf8"))]
def mid(d, k): f = sorted((S / d).glob("*.jpg")); return Image.open(f[min(len(f) - 1, int(len(f) * k))]).convert("RGB")
for w in D:
    if (S / f"island_{w}.png").exists():
        m = Image.open(S / f"island_{w}.png"); m = m.crop(m.getbbox()); m.thumbnail((760, 700)); m.quantize(200, dither=Image.Dither.NONE).save(O / f"island_{w}.png", optimize=True)
    if (S / f"{w}_poz").exists(): m = mid(f"{w}_poz", .5); m.crop((60, 330, 660, 986)).resize((168, 184), Image.LANCZOS).save(O / f"kart_{w}.jpg", quality=86)
for w in ("otoyol", "sehir", "liman"):   # açılış, ana ekran, yeni dünya (uz=1.35)
    if (S / f"{w}_genis").exists(): mid(f"{w}_genis", .5).save(O / f"{w}_low.jpg", quality=86)
for n, (w, k) in {"sehir_race": ("sehir", 4), "sehir_start": ("sehir", 2), "pist_race": ("pist", 2), "dag_race": ("dag", 2)}.items():   # HUD'suz oyun kareleri
    if (S / f"{w}_temiz").exists(): Image.open(S / f"{w}_temiz/{k:04d}.jpg").save(O / f"{n}.jpg", quality=86)
print(sum(f.stat().st_size for f in O.iterdir()) // 1024, "KB")
