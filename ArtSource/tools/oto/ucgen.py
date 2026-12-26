"""85 arabanın üçgen sayısı: python ucgen.py"""
import turler
from pathlib import Path
L = [l.split("|")[0] for l in (Path(__file__).parent / "arabalar.txt").read_text("utf8").strip().split("\n")]; o = []
for a in L: f, i = turler.BUL[a]; o.append((len(f(i).T), a))
print("en az", min(o), "en çok", max(o), "ortalama", sum(x for x, _ in o) // len(o)); print(sorted(o)[-6:])
