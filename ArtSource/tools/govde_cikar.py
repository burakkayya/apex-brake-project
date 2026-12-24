"""Onaylanan arabaların gövde ölçülerini kitaplığa toplar: python govde_cikar.py -> govde.json (gov() bunlardan yeni gövde türetir)."""
import importlib.util, json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R/"tools")); o = {}
for w in ("sehir", "pist", "kar", "col"):
    p = R/w/"yeni/arabalar.py"; s = importlib.util.spec_from_file_location("a_"+w, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    for f in m.ALL: q = f(); o[q.key] = {k: v for k, v in q.S.items() if k in ("rear", "front", "stations", "width", "shoulder", "top", "crown", "sill", "cabin", "flare", "rflare", "arch", "skirt", "hw", "stripe")}
(R/"tools/govde.json").write_text(json.dumps(o), "utf8"); print({k: (v["rear"], v["front"], v["cabin"]["roof"]) for k, v in o.items()})
