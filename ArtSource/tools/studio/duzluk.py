"""Her bölümde manzarası görünen düzlüğü bulur: python duzluk.py <dünya> [düzlük sırası] -> on başlangıç metresi (kare 85'te araba düzlüğün başındadır)."""
import json, math, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
def duzlukler(P):
    s, L, c = 0, [], None
    for p in P:
        m = re.match(r"Corner[RL](\d+)_R(\d+)", p); n = math.radians(int(m[1]))*int(m[2]) if m else 12.13 if p == "Bump" else 46.2 if p == "Ramp" else 60 if p.startswith("Narrow") else int(p[8:])
        if m: c = None
        elif c is None: c = [s, s+n]; L.append(c)
        else: c[1] = s+n
        s += n
    return L, s
def baslangic(w, sira=0):
    B = next(q for q in json.loads((R/"bolumler/bolumler.json").read_text("utf8")) if q["key"] == w)["bolumler"]; o = []
    for b in B:
        L, T = duzlukler(b["parcalar"]); K = sorted((q for q in L if q[1]-q[0] >= 62 and 160 < q[0] < T-160), key=lambda q: -(q[1]-q[0])) or L[1:]; q = K[sira % len(K)]; o.append(max(60, int(q[0]-38)))
    return o
if __name__ == "__main__": print(*baslangic(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0))
