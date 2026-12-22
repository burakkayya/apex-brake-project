"""Yakın plan araçlar: 3D Builds STL'leri → Unity için LOD'lu OBJ + palet + metal/pürüz dokusu + manifest.
Kullanım: python ArtSource/tools/hero.py <dünya>/cars <araç> [--stl <klasör>]
Araç modülü (ör. ArtSource/volkan/cars/magma.py) OBJ, INST, LODS (use: o LOD'da yerine geçen nesneler), MATS ve mat_of verir. Adımlar: hata ölçülü
sadeleştirme (QEM) → hiçbir yönden görünmeyen üçgenleri atma → kıvrım açılı, alan ağırlıklı yumuşak normaller → OBJ."""
import sys, os, json, math, heapq, struct, importlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]; CREASE = 50; CELL, GRID = 8, 8

def read(p):
    b = open(p, "rb").read(); n = struct.unpack_from("<I", b, 80)[0]
    a = np.frombuffer(b, np.dtype([("n", "<3f4"), ("v", "<9f4"), ("k", "<u2")]), n, 84); return a["v"].reshape(-1, 3, 3).astype(float)
def weld(T, q=.02):
    k = np.round(T.reshape(-1, 3)/q).astype(np.int64); u, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    F = inv.reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; return T.reshape(-1, 3)[i], F

def qem(V, F, target=0, maxerr=1e9):
    """Garland–Heckbert kenar çökertme; ters dönen ya da ağı bozan çökertmeler reddedilir."""
    V = [tuple(v) for v in V]; F = [list(f) for f in F]; Q = np.zeros((len(V), 11)); A = np.array(V)
    fa = np.array(F); a, b, c = A[fa[:, 0]], A[fa[:, 1]], A[fa[:, 2]]; n = np.cross(b-a, c-a); l = np.linalg.norm(n, axis=1); ok = l > 1e-9; n[ok] /= l[ok, None]
    d = -(n*a).sum(1); w = l/2; p = np.c_[n, d]; iu = [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (1, 2), (1, 3), (2, 2), (2, 3), (3, 3)]
    K = np.stack([p[:, i]*p[:, j]*w for i, j in iu]+[w], 1)
    for k in range(3): np.add.at(Q, fa[:, k], K)
    Q = [tuple(q) for q in Q]; vf = [set() for _ in V]
    for i, f in enumerate(F):
        for v in f: vf[v].add(i)
    live = [True]*len(F); alive = len(F); ver = [0]*len(V)
    def err(q, x): X, Y, Z = x; return q[0]*X*X+2*q[1]*X*Y+2*q[2]*X*Z+2*q[3]*X+q[4]*Y*Y+2*q[5]*Y*Z+2*q[6]*Y+q[7]*Z*Z+2*q[8]*Z+q[9]
    def best(u, v):
        q = tuple(x+y for x, y in zip(Q[u], Q[v])); pu, pv = V[u], V[v]; c = [pu, pv, tuple((x+y)/2 for x, y in zip(pu, pv))]
        a00, a01, a02, b0, a11, a12, b1, a22, b2, _, _ = q
        D = a00*(a11*a22-a12*a12)-a01*(a01*a22-a12*a02)+a02*(a01*a12-a11*a02); s = (a00+a11+a22)/3
        if abs(D) > 1e-3*s**3 and s > 0:
            x = -(b0*(a11*a22-a12*a12)-a01*(b1*a22-a12*b2)+a02*(b1*a12-a11*b2))/D; y = -(a00*(b1*a22-b2*a12)-b0*(a01*a22-a12*a02)+a02*(a01*b2-b1*a02))/D; z = -(a00*(a11*b2-a12*b1)-a01*(a01*b2-b1*a02)+b0*(a01*a12-a11*a02))/D
            if math.dist((x, y, z), c[2]) < 1.5*math.dist(pu, pv): c.append((x, y, z))
        e, x = min((max(err(q, x), 0)+1e-6*math.dist(pu, pv)**2, x) for x in c); return e, x, q
    H = []
    def push(u, v): e, x, q = best(u, v); heapq.heappush(H, (e, u, v, ver[u], ver[v], x))
    for u, v in {(min(f[i], f[i-1]), max(f[i], f[i-1])) for f in F for i in range(3)}: push(u, v)
    def nrm(a, b, c):
        u = (b[0]-a[0], b[1]-a[1], b[2]-a[2]); v = (c[0]-a[0], c[1]-a[1], c[2]-a[2]); return (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
    while alive > target and H:
        e, u, v, a, b, x = heapq.heappop(H)
        if ver[u] != a or ver[v] != b: continue
        if e > maxerr*maxerr*(Q[u][10]+Q[v][10]): continue
        sh = vf[u] & vf[v]
        if not sh: continue
        nu = {w for f in vf[u] for w in F[f]}; nv = {w for f in vf[v] for w in F[f]}
        if len((nu & nv)-{u, v}) != len(sh): continue
        bad = False
        for s in (u, v):
            for f in vf[s]-sh:
                t = [V[w] for w in F[f]]; o = nrm(*t); m = nrm(*[x if w == s else V[w] for w in F[f]]); lo = math.hypot(*o); lm = math.hypot(*m)
                if lm < 1e-6 or sum(i*j for i, j in zip(o, m)) < .3*lo*lm: bad = True; break
            if bad: break
        if bad: continue
        Q[u] = tuple(i+j for i, j in zip(Q[u], Q[v])); V[u] = x; ver[u] += 1; ver[v] += 1
        for f in sh:
            live[f] = False; alive -= 1
            for w in F[f]: vf[w].discard(f)
        for f in list(vf[v]): F[f][F[f].index(v)] = u; vf[u].add(f)
        vf[v] = set()
        for w in {w for f in vf[u] for w in F[f]}-{u}: push(min(u, w), max(u, w))
    return np.array(V), np.array([f for f, k in zip(F, live) if k])

def prep(a):
    """Bir parçanın bütün LOD'ları: önce gözle fark edilmeyen hatayla (tol mm), sonra her LOD bir öncekinden sadeleşir."""
    path, levels = a; T = read(path); raw = len(T); V, F = weld(T); out = []
    for target, ratio, tol in levels:
        if target is None: V, F = qem(V, F, 0, tol); n = len(F); tg = max(8, int(n*ratio)) if ratio < 1 else None
        else: tg = target
        if tg and tg < len(F): V, F = qem(V, F, tg)
        out.append(V[F])
    return out, raw

def dirs(n):
    i = np.arange(n)+.5; ph = np.arccos(1-2*i/n); th = math.pi*(1+5**.5)*i; return np.c_[np.cos(th)*np.sin(ph), np.sin(th)*np.sin(ph), np.cos(ph)]
def visible(T, views=32, res=300):
    """Hangi üçgenler dışarıdan en az bir yönden görünüyor (nokta örnekli derinlik tamponu)."""
    N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); ar = np.linalg.norm(N, axis=1)/2; ext = np.ptp(T.reshape(-1, 3), axis=0).max(); px = ext*1.02/res
    k = np.clip((ar/(px*px*.25)).astype(int), 24, 60000); idx = np.repeat(np.arange(len(T)), k); rng = np.random.default_rng(1); u = rng.random((len(idx), 2)); f = u.sum(1) > 1; u[f] = 1-u[f]
    P = T[idx, 0]+(T[idx, 1]-T[idx, 0])*u[:, :1]+(T[idx, 2]-T[idx, 0])*u[:, 1:]; c = (T.reshape(-1, 3).min(0)+T.reshape(-1, 3).max(0))/2; P = P-c; R = np.linalg.norm(P, axis=1).max(); seen = np.zeros(len(T), bool); Nu = N/np.maximum(ar[:, None]*2, 1e-12)
    for d in dirs(views):
        a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); s = 2*R/res
        ij = ((P@a+R)/s).astype(int)*(res+2)+((P@b+R)/s).astype(int); z = P@d; buf = np.full((res+2)**2, -1e9); o = np.argsort(z); buf[ij[o]] = z[o]
        ok = (z > buf[ij]-s*1.2) & ((Nu@d)[idx] > .05); seen |= np.bincount(idx[ok], minlength=len(T)) > np.maximum(2, k*.06)   # örnek boşluklarından sızan tek tük noktalar sayılmaz
    return seen

def normals(T):
    """Köşe başına: aynı noktayı paylaşan ve kıvrım açısının altında kalan yüzlerin alan ağırlıklı ortalaması."""
    N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); L = np.linalg.norm(N, axis=1); U = N/np.maximum(L[:, None], 1e-12)
    e = lambda i, j: (T[:, i]-T[:, j])/np.maximum(np.linalg.norm(T[:, i]-T[:, j], axis=1)[:, None], 1e-9)
    ang = np.stack([np.arccos(np.clip((e((k+1) % 3, k)*e((k+2) % 3, k)).sum(1), -1, 1)) for k in range(3)], 1)
    at = {}; key = np.round(T/.05).astype(np.int64)
    for i in range(len(T)):
        for k in range(3): at.setdefault(tuple(key[i, k]), []).append((i, k))
    out = np.zeros((len(T), 3, 3)); c = math.cos(math.radians(CREASE))
    for g in at.values():
        fs = np.array([i for i, _ in g]); w = L[fs]*np.array([ang[i, k] for i, k in g]); D = U[fs]@U[fs].T > c
        S = (D*w)@U[fs]; S /= np.maximum(np.linalg.norm(S, axis=1)[:, None], 1e-12)
        for (i, k), n in zip(g, S): out[i, k] = n
    return out

def main():
    import time; t0 = time.time(); lap = lambda m: print(f'[{time.time()-t0:.0f} sn] {m}', flush=True)
    D = ROOT/"ArtSource"/sys.argv[1]; car = sys.argv[2]; stl = Path(sys.argv[sys.argv.index("--stl")+1]) if "--stl" in sys.argv else D/"stl"
    sys.path.insert(0, str(D)); M = importlib.import_module(car); world = sys.argv[1].split("/")[0]; out = ROOT/"Assets/_Game/Art/Worlds"/world/"Cars"; out.mkdir(parents=True, exist_ok=True)
    mats = list(M.MATS); cell = {m: ((i % GRID+.5)/GRID, 1-(i//GRID+.5)/GRID) for i, m in enumerate(mats)}
    im, ms, em = Image.new("RGB", (CELL*GRID,)*2), Image.new("RGBA", (CELL*GRID,)*2), Image.new("RGB", (CELL*GRID,)*2)
    for i, m in enumerate(mats):
        h, me, sm, e = M.MATS[m]; b = (i % GRID*CELL, i//GRID*CELL, i % GRID*CELL+CELL-1, i//GRID*CELL+CELL-1); rgb = tuple(int(h[k:k+2], 16) for k in (1, 3, 5))
        im.paste(rgb, b); ms.paste((int(me*255), 0, 0, int(sm*255)), b); em.paste(rgb if e else (0, 0, 0), b)
    im.save(out/f"{car}_palette.png"); ms.save(out/f"{car}_metallic_smoothness.png"); em.save(out/f"{car}_emission.png")
    jobs = {}; lv = {}
    for li, L in enumerate(M.LODS):
        for o in M.OBJ:
            if o not in {L.get("use", {}).get(i["src"], i["src"]) for i in M.INST.values()}: continue
            for n in M.OBJ[o]:
                if n in L["drop"]: continue
                jobs[li, o, n] = len(lv.setdefault(n, [])); lv[n].append((L["target"].get(n), 1 if o.endswith("wheel") else L.get("ratio", 1), L.get("tol", .15)))
    with ProcessPoolExecutor(min(6, os.cpu_count())) as ex:
        order = sorted(lv, key=lambda n: -(stl/f"{n}.stl").stat().st_size); done = dict(zip(order, ex.map(prep, [(str(stl/f"{n}.stl"), lv[n]) for n in order])))
        R = {k: (done[k[2]][0][i], done[k[2]][1]) for k, i in jobs.items()}; objs = {}; lap('sadeleştirme')
        ks = [(li, o) for li in range(len(M.LODS)) for o in M.OBJ if any(k[:2] == (li, o) for k in jobs)]; tri = {}
        for k in ks: ns = [n for l, o, n in jobs if (l, o) == k]; tri[k] = (np.concatenate([R[(*k, n)][0] for n in ns]), np.concatenate([[mats.index(M.mat_of(n))]*len(R[(*k, n)][0]) for n in ns]), {n: len(R[(*k, n)][0]) for n in ns})
        for k, s in zip(ks, ex.map(visible, [tri[k][0] for k in ks])):
            T, m, _ = tri[k]; objs[k] = (T, m, s)
        lap('görünürlük')
        NR = dict(zip(ks, ex.map(normals, [objs[k][0] for k in ks])))
    # OBJ dosyası sağ elli: (x, z, -y) metre; Unity içe aktarımı X'i çevirir → ön +Z, sol -X
    cv = lambda p: (p[0]/1000, p[2]/1000, -p[1]/1000); man = {"key": car, "title": M.TITLE, "axes": "OBJ sağ elli, metre, üst +Y, ön +Z, sol +X; Unity X'i çevirir (sol -X)", "wheelRadius": M.R/1000, "palette": f"{car}_palette.png",
        "metallicSmoothness": f"{car}_metallic_smoothness.png (R: metal, A: pürüzsüzlük)", "emission": f"{car}_emission.png", "paintSeedUv": cell["paint"], "materials": {m: dict(zip(("color", "metallic", "smoothness", "emissive"), v)) for m, v in M.MATS.items()}, "objects": {}, "lods": []}
    for o, i in M.INST.items():
        man["objects"][o] = {"pivot": [round(x, 4) for x in cv(i["pivot"])]}
        if "end" in i: man["objects"][o]["end"] = [round(x, 4) for x in cv(i["end"])]
    for li, L in enumerate(M.LODS):
        V, VN, body, cnt = {}, {}, [], {}; vt = [cell[m] for m in mats]; idx = lambda D, k: D.setdefault(k, len(D)+1); lo = 1e9
        for o, i in M.INST.items():
            src = L.get("use", {}).get(i["src"], i["src"])
            if (li, src) not in objs: continue
            T, m, s = objs[li, src]; N = NR[li, src]; S = np.array(i["m"], float); flip = S.prod() < 0; T2 = T[s]*S+np.array(i["t"], float); N2 = N[s]*S; body += [f"o {o}", f"usemtl {car}"]; cnt[o] = int(s.sum()); lo = min(lo, T2[..., 2].min())
            for t, n, mm in zip(T2, N2, m[s]):
                r = [f"{idx(V, tuple(round(x, 5) for x in cv(p)))}/{mm+1}/{idx(VN, (round(q[0], 3), round(q[2], 3), round(-q[1], 3)))}" for p, q in zip(t, n)]; body.append("f "+" ".join(r[::-1] if flip else r))
        tot = sum(cnt.values()); assert abs(lo) < 15, f"taban {lo} mm"
        (out/f"{car}_LOD{li}.obj").write_text("\n".join([f"mtllib {car}.mtl"]+["v %g %g %g" % v for v in V]+["vt %g %g" % t for t in vt]+["vn %g %g %g" % n for n in VN]+body)+"\n", encoding="utf8", newline="\n")
        man["lods"].append({"file": f"{car}_LOD{li}.obj", "tris": tot, "limit": L["limit"], "objects": cnt}); print(f"LOD{li}: {tot} / {L['limit']}", "SINIR AŞILDI" if tot > L["limit"] else "", cnt)
        print("   ", {n: (c, ) if li else (R[li, o, n][1], c) for (l, o), (_, _, q) in tri.items() if l == li for n, c in q.items()}, "gizli atılan", {o: int((~objs[li, o][2]).sum()) for l, o in objs if l == li})
    (out/f"{car}.mtl").write_text(f"newmtl {car}\nKd 1 1 1\nmap_Kd {car}_palette.png\nmap_Ke {car}_emission.png\n", encoding="utf8", newline="\n")
    (out/f"{car}_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
    if any(l["tris"] > l["limit"] for l in man["lods"]): sys.exit(1)
if __name__ == "__main__": main()
