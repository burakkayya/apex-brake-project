"""Stüdyo çekimlerinden arayüz görselleri: python resim.py <çekim klasörü>  ->  img/"""
import sys
from pathlib import Path
from PIL import Image
S = Path(sys.argv[1]); H = Path(__file__).parent; O = H / "img"; O.mkdir(exist_ok=True)
for n, f in {"volkan_low": "volkan_hero/0006", "sehir_low": "sehir_hero/0015", "col_low": "col_hero/0015", "sehir_race": "sehir_chase/0070", "sehir_start": "sehir_chase/0040", "kar_race": "kar_chase/0070", "col_race": "col_chase/0060"}.items():
    Image.open(S / f"{f}.jpg").save(O / f"{n}.jpg", quality=88)
for w in ("sehir", "kar", "col", "volkan"):
    m = Image.open(S / f"island_{w}.png"); m = m.crop(m.getbbox()); m.thumbnail((840, 760)); m.save(O / f"island_{w}.png", optimize=True)
for d in (H.parents[2] / "Assets/_Game/Art/UI/Worlds").glob("*/amblem.png"):
    Image.open(d).convert("RGBA").resize((256, 256), Image.LANCZOS).save(O / f"amblem_{d.parent.name}.png", optimize=True)
print(sum(f.stat().st_size for f in O.iterdir()) // 1024, "KB")
