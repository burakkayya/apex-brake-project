"""Hızlı önizleme: python onizle.py <çıktı.jpg> <anahtar ...|dünya> [--ry 205,35] [--rx 14] [--cols 4] ; oyundaki son görünüm için AgentScripts/Arkadan.cs"""
import json, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from cekirdek import *
import turler
def fren(m, t=1):
    """Kanat kemiğini frendeki yerine getirir."""
    d = m.son; i = d["S"] >> 4 == 1; y, z, a, k = m.bilgi["kanat"]; a = math.radians(a)*t; P = d["P"][i]; q = P[..., 1]-y, P[..., 2]-z
    P[..., 1] = y+k*t+q[0]*math.cos(a)-q[1]*math.sin(a); P[..., 2] = z+q[0]*math.sin(a)+q[1]*math.cos(a); d["P"][i] = P
def dok(m):
    d = m.son; S = d["S"] & 15; out = []; PAL = {}
    mat = {BOYA: (.22, .15, 1), DUZ: (.22, .15, 1), CAM: (.05, .1, .42), KARBON: (.38, .3, 1), METAL: (.25, .9, 1), MAT: (.85, 0, 1), LASTIK: (.8, 0, 1), DISK: (.3, .8, 1), ISIK: (.4, 0, 1), ENERJI: (.4, 0, 1)}
    for s in np.unique(S):
        i = S == s; c = d["C"][i].astype(float); c = np.where(s == ENERJI, [[235, 40, 24]], c); pal, ci = np.unique(c.astype(int), axis=0, return_inverse=True)
        out.append(dict(pos=np.round(d["P"][i], 4).ravel().tolist(), nor=np.round(d["N"][i], 3).ravel().tolist(), col=[PAL.setdefault("#%02x%02x%02x" % tuple(pal[q]), len(PAL)) for q in ci.ravel()], ao=np.round((d["AO"][i]/255*.75+.25), 2).ravel().tolist(), m=mat[int(s)], isi=int(s in (ISIK, ENERJI))))
    return dict(key=m.key, title=m.title, cat="araç", tris=len(d["P"]), pal=list(PAL), parts=out)
if __name__ == "__main__":
    A = [a for a in sys.argv[1:] if not a.startswith("--")]; o = dict(zip([a[2:] for a in sys.argv if a.startswith("--")], [sys.argv[i+1] for i, a in enumerate(sys.argv) if a.startswith("--")])); A = [a for a in A if a not in o.values()]
    L = list(ProcessPoolExecutor(6).map(turler.yap, turler.liste(A[1:]))); [fren(m) for m in L if "fren" in o]; t = Path(tempfile.mkdtemp(prefix="oto_")); (t/"oto.json").write_text(json.dumps([dok(m) for m in L])); [print(m.key, len(m.T), "üçgen", [round(float(x), 2) for x in m.son["P"].reshape(-1, 3).max(0)-m.son["P"].reshape(-1, 3).min(0)]) for m in L]
    q = "&".join([f"s={o.get('s', 640)}", f"h={o.get('h', 400)}", f"ry={o.get('ry', '205,32')}", f"rx={o.get('rx', 14)}", f"cols={o.get('cols', 2)}", f"z={o.get('z', .52)}", f"bg=%23{o.get('bg', 'b9c6d2')}"]); subprocess.run([sys.executable, str(Path(T)/"studio/studio.py"), str(t), "bak:oto&"+q], check=True); (t/"oto.jpg").replace(A[0]); print(A[0])
