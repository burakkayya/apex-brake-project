"""Model dosyasını paketlemeden sınar: python dene_model.py <dosya.py>… -> üçgen sayısı, boy, taban, açık katı."""
import importlib.util, sys
from pathlib import Path
import numpy as np
T = Path(__file__).resolve().parent; sys.path.insert(0, str(T)); sys.dont_write_bytecode = True
from paket import opened
n = 0
for p in map(Path, sys.argv[1:]):
    sys.path.insert(0, str(p.resolve().parent)); s = importlib.util.spec_from_file_location("d_"+p.stem, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    for f in m.ALL:
        try:
            q = f(); lo, hi = q.bounds(); o = opened(np.array([t[2] for t in q.T])); n += 1; k = []
            if q.tris() > q.limit*1.6: k.append(f"FAZLA {q.limit}")
            if abs(lo[1]) >= .1 and not q.key.startswith("cloud") and q.cat != "sahil": k.append(f"TABAN {lo[1]:.2f}")
            if o: k.append(f"AÇIK {o}")
            print(f"{q.key:18}{q.tris():6} {hi[0]-lo[0]:7.2f}{hi[1]-lo[1]:7.2f}{hi[2]-lo[2]:7.2f}", *k)
        except Exception as e: import traceback; print("HATA", f.__name__, repr(e)[:160], traceback.extract_tb(e.__traceback__)[-1][1:3], [t.lineno for t in traceback.extract_tb(e.__traceback__) if p.name in t.filename][-1:])
print(n, "model")
