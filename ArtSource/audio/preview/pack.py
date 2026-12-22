"""Dinleme sayfasını yayına hazırlar: python ArtSource/audio/preview/pack.py <hedef klasör>
Sesler core.wav ve dünya başına <dünya>.wav dosyasında art arda durur; packs.json her sesin yerini verir."""
import json, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[3] / "Assets/_Game/Audio"; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
cat = json.loads((R / "catalog.json").read_text("utf8")); packs = {}
for k in cat: packs.setdefault(k.split("_", 1)[1] if k[:4] in ("amb_", "even") else "core", []).append(k)
idx = {}
def pack(p):
    rate = 44100 if p == "core" else 22050; pcm = b""
    for k in packs[p]:
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(R / cat[k]["file"]), "-ar", str(rate), "-ac", "1", "-f", "s16le", "-"], capture_output=True, check=True).stdout
        idx[k] = [p, rate, len(pcm) // 2, len(b) // 2]; pcm += b
    with wave.open(str(out / f"{p}.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate); f.writeframes(pcm)
with ThreadPoolExecutor(4) as ex: list(ex.map(pack, packs))
(out / "packs.json").write_text(json.dumps(idx), "utf8")
(out / "index.html").write_bytes((Path(__file__).parent / "index.html").read_bytes())
print(len(idx), "ses", sum(f.stat().st_size for f in out.glob("*.wav")) // 1000, "KB")
