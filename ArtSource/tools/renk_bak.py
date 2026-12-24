"""Bozuk renk adı arar: python renk_bak.py <dünya>"""
import sys, glob, importlib.util, os
from pathlib import Path
T = Path(__file__).resolve().parent; sys.path.insert(0, str(T)); w = sys.argv[1]
for p in sorted(glob.glob(str(T.parent/w/"yeni"/"*.py"))):
    s = importlib.util.spec_from_file_location("r_"+Path(p).stem, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    for f in m.ALL:
        q = f(); k = {str(t[1]) for t in q.T}; b = [c for c in k if not (c.startswith("#") and len(c) == 7) and c != "paint"]; b and print(Path(p).name, q.key, b)
