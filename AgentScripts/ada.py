"""Logs/ada/<dünya>_s.jpg (siyah zemin) + _b.jpg (beyaz zemin) → saydam Assets/_Game/Resources/UI/Dunya/<dünya>_ada.png, 704 x 704, ada alta oturur.
python AgentScripts/ada.py dünya… ; --dene: yalnız Logs/ada/<dünya>.png"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
K = Path(__file__).resolve().parents[1]; dene = "--dene" in sys.argv
lin = lambda v: np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4); sr = lambda v: np.where(v <= .0031308, v*12.92, 1.055*np.clip(v, 0, 1)**(1/2.4)-.055)
for w in [a for a in sys.argv[1:] if a[0] != "-"]:
    s, b = (lin(np.asarray(Image.open(K/f"Logs/ada/{w}_{q}.jpg").convert("RGB"), np.float64)/255) for q in "sb"); a = np.clip(1-(b-s).mean(-1), 0, 1); a[a < .03] = 0; a[a > .97] = 1; p = s*(a > 0)[..., None]
    y, x = np.nonzero(a > .05); x0, x1, y0, y1 = x.min(), x.max()+1, y.min(), y.max()+1; o = min(700/(x1-x0), 700/(y1-y0)); g, h = round((x1-x0)*o), round((y1-y0)*o)
    k = [np.asarray(Image.fromarray(c[y0:y1, x0:x1].astype(np.float32)).resize((g, h), Image.LANCZOS)) for c in (*np.moveaxis(p, -1, 0), a)]; al = np.clip(k[3], 0, 1); r = sr(np.clip(np.stack(k[:3], -1)/np.maximum(al, 1e-3)[..., None], 0, 1))
    c = np.zeros((704, 704, 4)); X = (704-g)//2; c[704-h:, X:X+g] = np.concatenate([r, al[..., None]], -1); Image.fromarray((c*255+.5).astype(np.uint8)).save(K/f"Logs/ada/{w}.png" if dene else K/f"Assets/_Game/Resources/UI/Dunya/{w}_ada.png"); print(w, g, h)
