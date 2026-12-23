"""python ArtSource/tools/yeni.py <çıktı klasörü> <dünya/modül> [anahtar …] : denetim dökümü (studio.py bak:…)"""
import importlib, os, sys
sys.dont_write_bytecode = True; T = os.path.dirname(os.path.abspath(__file__)); w, mod = sys.argv[2].split("/")
sys.path[:0] = [T, os.path.join(os.path.dirname(T), w, "yeni")]
from poly import dump
L = [f() for f in importlib.import_module(mod).ALL if not sys.argv[3:] or f.__name__ in sys.argv[3:]]
for m in L: a, b = m.bounds(); print(m.key, m.tris(), [round(float(x), 2) for x in b-a], "taban", round(float(a[1]), 3))
dump(L, os.path.join(sys.argv[1], mod+".json"))
