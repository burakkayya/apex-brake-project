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
KART = dict(sehir=1, pist=6, kar=3, col=2, orman=5, sahil=2, liman=5, dag=3, volkan=2, otoyol=4, kanyon=4, sanayi=4, metropol=3, maden=8, yeralti=3, neon=2, uzay=1)   # dünya kartı: en tanıtıcı bölümün oyun karesi
for w, n in KART.items(): Image.open(H.parents[2] / f"docs/screens/yeni_{w}_{n}.jpg").convert("RGB").crop((72, 110, 648, 741)).resize((168, 184), Image.LANCZOS).save(O / f"kart_{w}.jpg", quality=90)
YENI = {"sehir_a": "sehir_pa", "sehir_b": "sehir_pb", "sehir_c": "sehir_pc", "sehir_d": "sehir_pd"}   # yeni tarz şehir pozları
for n, d in YENI.items():
    if (S / d).exists(): mid(d, .9).save(O / f"{n}.jpg", quality=86)
for n, k in {"sehir_race": "te/0004", "sehir_start": "te/0002", "sehir_drift": "td/0001"}.items():
    if (S / f"sehir_{k}.jpg").exists(): Image.open(S / f"sehir_{k}.jpg").save(O / f"{n}.jpg", quality=86)
if (S / "harita_sehir.jpg").exists(): Image.open(S / "harita_sehir.jpg").save(O / "harita_sehir.jpg", quality=86)
for w in ("otoyol", "liman"):   # açılış, ana ekran, yeni dünya (uz=1.35)
    if (S / f"{w}_genis").exists(): mid(f"{w}_genis", .5).save(O / f"{w}_low.jpg", quality=86)
for n, (w, k) in {"pist_race": ("pist", 2), "dag_race": ("dag", 2)}.items():   # HUD'suz oyun kareleri
    if (S / f"{w}_temiz").exists(): Image.open(S / f"{w}_temiz/{k:04d}.jpg").save(O / f"{n}.jpg", quality=86)
print(sum(f.stat().st_size for f in O.iterdir()) // 1024, "KB")
