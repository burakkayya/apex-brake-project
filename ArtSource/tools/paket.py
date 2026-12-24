"""Yeni tarz paketleyici: ArtSource/<dünya>/yeni/*.py modelleri → <çıktı>/<dünya>/{Cars,Props,palette.png,<dünya>.mtl,catalog.json} (game.py ile aynı biçim).
    python ArtSource/tools/paket.py <dünya> [çıktı klasörü]     Varsayılan çıktı: ArtSource/yeni (onaya kadar); onaydan sonra Assets/_Game/Art/Worlds
Katalogda her çevre modelinin "cat" alanı vardır: bina, sokak, pist, doğa, taşıt … Oynanış yerleşimi buna göre yapılır."""
import importlib.util, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
T = Path(__file__).resolve().parent; SRC = T.parent; CELL, GRID, MOST = 8, 16, 250
FAR = {"#FFF6DA": "lamp_head", "#D81E1E": "lamp_tail"}      # araçta bu renkteki yüzeyler ayrı parçadır: oyunda ışır, frende arka lamba parlar
WHEELS = {"wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"}; ORDER = ["arabalar", "binalar", "gokdelen", "sokak", "tasitlar", "doga"]
def load(p):
    sys.path[:0] = [str(T), str(p.parent)]; s = importlib.util.spec_from_file_location(f"{p.parent.parent.name}_{p.stem}", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def build(a):
    p, i = a; m = load(Path(p)).ALL[i](); from poly import normal
    A = np.array([t[2] for t in m.T]); N = np.array([normal(t[2], t[3:]) for t in m.T]); return dict(key=m.key, title=m.title, cat=m.cat, tough=m.tough, limit=m.limit, moves=m.moves, sari=m.cat == "araç" and getattr(m, "S", {}).get("far") == "sari", paint=getattr(m, "paint", None) if m.cat == "araç" else None, fix=getattr(m, "paint", None), o=[t[0] for t in m.T], c=[t[1] for t in m.T], A=A, N=N)
def opened(A):
    """Kapalı olmayan kenar sayısı (kir.py kapalı katı ister)."""
    k = np.round(A.reshape(-1, 3), 4); _, i = np.unique(k, axis=0, return_inverse=True); i = i.reshape(-1, 3); e = np.concatenate([i[:, [0, 1]], i[:, [1, 2]], i[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; n = i.max()+1
    a, ca = np.unique(e[:, 0]*n+e[:, 1], return_counts=True); b, cb = np.unique(e[:, 1]*n+e[:, 0], return_counts=True); d = dict(zip(a, ca)); 
    for q, c in zip(b, cb): d[q] = d.get(q, 0)-c
    return sum(1 for v in d.values() if v)
def lab(h): c = np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)/255; c = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); y = np.array([[.4122, .5363, .0515], [.2119, .6807, .1074], [.0883, .2817, .6300]]) @ c; y = np.cbrt(y); return np.array([[.2105, .7936, -.0041], [1.9780, -2.4286, .4506], [.0259, .7828, -.8087]]) @ y
def merge(cnt, most):
    """En yakın tonları birleştirir (algısal uzaklık × az kullanım)."""
    K = sorted(cnt, key=lambda c: -cnt[c]); P = np.array([lab(c) for c in K]); W = np.array([cnt[c] for c in K], float); to = list(range(len(K))); D = ((P[:, None]-P[None])**2).sum(-1); np.fill_diagonal(D, 9); alive = len(K)
    C = D*np.minimum(W[:, None], W[None])**.35
    while alive > most: i, j = np.unravel_index(np.argmin(C), C.shape); i, j = (i, j) if W[i] >= W[j] else (j, i); W[i] += W[j]; to[j] = i; C[j] = C[:, j] = 1e9; alive -= 1
    def root(i):
        while to[i] != i: i = to[i]
        return i
    return {c: K[root(i)] for i, c in enumerate(K)}
def world(w, out):
    t0 = time.time(); fs = sorted((SRC/w/"yeni").glob("*.py"), key=lambda p: (ORDER.index(p.stem) if p.stem in ORDER else 99, p.stem)); J = [(str(p), i) for p in fs for i in range(len(load(p).ALL))]
    with ProcessPoolExecutor(5) as ex: ML = list(ex.map(build, J, chunksize=3))
    assert len({m["key"] for m in ML}) == len(ML), "yinelenen anahtar"; cnt = {}
    for m in ML:
        if m["cat"] == "araç": m["o"] = [FAR.get(c.upper(), o) if o == "body" else o for o, c in zip(m["o"], m["c"])]; m["c"] = ["#FFC94A" if m["sari"] and o == "lamp_head" else c for o, c in zip(m["o"], m["c"])]
        m["c"] = [c if c != "paint" or m["paint"] else m["fix"] for c in m["c"]]
        for c in m["c"]:
            if c != "paint": cnt[c.upper()] = cnt.get(c.upper(), 0)+1
    cars = [m for m in ML if m["paint"]]; to = merge(cnt, MOST-len(cars)); cells, colors = {}, []
    def cell(k, h):
        if k not in cells: cells[k] = len(colors); colors.append(h)
        return cells[k]
    uv = lambda i: ((i % GRID+.5)/GRID, 1-(i//GRID+.5)/GRID); cat = {"world": w, "palette": "palette.png", "cars": [], "props": []}; bad = []
    for m in cars: cell(("paint", m["key"]), m["paint"])
    for m in ML:
        car = m["cat"] == "araç"; A, N = m["A"], m["N"]; lo, hi = A.reshape(-1, 3).min(0), A.reshape(-1, 3).max(0); n = len(A); objs = list(dict.fromkeys(m["o"]))
        assert n <= max(m["limit"], 1)*1.6, (m["key"], n, m["limit"]); assert np.isfinite(A).all() and np.isfinite(N).all(), m["key"]
        if car: assert set(objs) == WHEELS | {"body", "lamp_head", "lamp_tail"} | set(m["moves"]), (m["key"], objs)
        assert set(m["moves"]) <= set(objs), m["key"]
        if not m["key"].startswith("cloud") and m["cat"] != "sahil":      # tabanı tam yere oturt (kıyıda y = 0 su çizgisidir, ayaklar altına iner)
            assert abs(lo[1]) < .1, (m["key"], "taban", lo[1]); A[:, :, 1] -= lo[1]
            for k in m["moves"].values(): k["pivot"][1] = round(k["pivot"][1]-float(lo[1]), 4)
        q = opened(A); q and bad.append((m["key"], q))
        ord_ = sorted(range(n), key=lambda i: objs.index(m["o"][i])); v, vt, vn, body = {}, {}, {}, []; last = None; ix = lambda D, k: D.setdefault(k, len(D)+1)
        for i in ord_:
            c = m["c"][i]; ci = cell(("paint", m["key"]), m["paint"]) if c == "paint" else cell(to[c.upper()], to[c.upper()])
            if m["o"][i] != last: last = m["o"][i]; body += [f"o {last}", f"usemtl {w}"]
            ti, ni = ix(vt, uv(ci)), ix(vn, tuple(N[i])); body.append("f "+" ".join(f"{ix(v, tuple(np.round(p, 4)))}/{ti}/{ni}" for p in A[i]))
        f = out/w/("Cars" if car else "Props")/f"{m['key']}.obj"; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("\n".join([f"mtllib ../{w}.mtl"]+["v %g %g %g" % p for p in v]+["vt %g %g" % p for p in vt]+["vn %g %g %g" % p for p in vn]+body)+"\n", encoding="utf8", newline="\n")
        e = {"key": m["key"], "title": m["title"], "tris": n, "size": [round(float(x), 2) for x in hi-lo]}
        if m["moves"]: e["moves"] = m["moves"]
        if car: r = max(float(A[i][:, 1].max()) for i in range(n) if m["o"][i] == "wheel_FL")/2; e |= {"paint": m["paint"], "paintSeedUv": uv(cells[("paint", m["key"])]), "wheelRadius": round(r, 3), "far": "sari" if m["sari"] else "beyaz"}
        else: e |= {"cat": m["cat"], "tough": m["tough"], "limit": m["limit"]}
        cat["cars" if car else "props"].append(e)
    assert len(colors) <= GRID*GRID; im = Image.new("RGB", (CELL*GRID,)*2)
    for i, c in enumerate(colors): im.paste(tuple(int(c[k:k+2], 16) for k in (1, 3, 5)), (i % GRID*CELL, i//GRID*CELL, i % GRID*CELL+CELL-1, i//GRID*CELL+CELL-1))
    im.save(out/w/"palette.png"); (out/w/f"{w}.mtl").write_text(f"newmtl {w}\nKd 1 1 1\nmap_Kd palette.png\n", encoding="utf8", newline="\n"); (out/w/"catalog.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
    P = cat["props"]; print(w, len(cat["cars"]), "araç", len(P), "çevre", {k: sum(p["cat"] == k for p in P) for k in dict.fromkeys(p["cat"] for p in P)}, "| renk", len(cnt), "→", len(colors), "| üçgen", sum(e["tris"] for e in P), "|", round(time.time()-t0), "sn"); print("  açık katılar:", bad or "yok")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); world(sys.argv[1], Path(sys.argv[2]) if len(sys.argv) > 2 else SRC/"yeni")
