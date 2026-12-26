"""Araba ağı (yeni nesil, 2026-12-26): malzeme sınıfı, hareketli parça kemiği, pürüzsüz yüzey normali ve gölge payı ile doğrudan oyun paketine yazılır.
Metre; sol +X, üst +Y, ön +Z. Renk "#RRGGBB:sınıf" yazısıdır. poly.M'nin bütün katıları (box, prism, lathe, tube, rings) kullanılabilir."""
import math, os, sys
import numpy as np
sys.dont_write_bytecode = True
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T in sys.path or sys.path.insert(0, T)
from poly import M, ngon, shade, mix, rrect, inset, area
from araba import smooth as egri

BOYA, CAM, KARBON, METAL, MAT, ISIK, DISK, ENERJI, DUZ, LASTIK = range(10)      # DunyaAraba.shader ile aynı sıra
K_KANAT, K_KAPAK_SOL, K_KAPAK_SAG, K_SURUCU, K_KAFA, K_DIREKSIYON = 1, 2, 3, 4, 5, 6
def r(h, s): return f"{h[:7]}:{s}"
KRB, SYH, MTL, KOYU = r("#23262B", KARBON), r("#101114", MAT), r("#C9CED6", METAL), r("#3A3E45", METAL)


class Oto(M):
    def __init__(s, key, title):
        super().__init__(key, title, "araç", limit=16000); s.kemik_ = 0; s.kirik = 34.; s.g = 0; s.E = []; s.bilgi = {"egzoz": []}
    def add(s, V, F, col, nrm=None):
        """M.add'in topluca hesaplayan hali: dörtgenler kısa köşegenden, çokgenler yelpaze bölünür."""
        A = s.X[-1]; V = np.asarray(V, float) @ A[:3, :3].T+A[:3, 3]; flip = np.linalg.det(A[:3, :3]) < 0; T_, C = [], []; lis = isinstance(col, list)
        d4 = [i for i, f in enumerate(F) if len(f) == 4]; kis = {}
        if d4: q = V[np.array([F[i] for i in d4])]; k = np.linalg.norm(q[:, 1]-q[:, 3], axis=1) < np.linalg.norm(q[:, 0]-q[:, 2], axis=1)*.999; kis = dict(zip(d4, k))
        for i, f in enumerate(F):
            c = col[i] if lis else col
            for t in ([(f[1], f[2], f[3]), (f[1], f[3], f[0])] if kis.get(i) else [(f[0], f[j], f[j+1]) for j in range(1, len(f)-1)]): T_.append(t[::-1] if flip else t); C.append(c)
        if not T_: return
        Q = V[np.array(T_)]; u, v = Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]; n = np.stack([u[:, 1]*v[:, 2]-u[:, 2]*v[:, 1], u[:, 2]*v[:, 0]-u[:, 0]*v[:, 2], u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0]], 1); ok = (n*n).sum(1) > 1e-16; s.g += 1; e_ = (s.kemik_, s.g, s.kirik)
        for q, c, k in zip(Q, C, ok):
            if k: s.T.append((s.o, c, q)); s.E.append(e_)
    def kemik(s, k): return _Kip(s, "kemik_", k)
    def puruz(s, derece): return _Kip(s, "kirik", derece)
    def yuzey(s, G, col, ters=False, kapak=(None, None)):
        """G: (nu, nv, 3) ızgara; col sabit renk ya da f(i, j). u ileri, v yukarı/içe giderken yüz dışarı bakar (ters=True çevirir). Rengi None olan göz boş kalır."""
        G = np.asarray(G, float); nu, nv = G.shape[:2]; V = G.reshape(-1, 3); F, C = [], []
        for i in range(nu-1):
            for j in range(nv-1):
                c = col(i, j) if callable(col) else col
                if c is None: continue
                a, b, d, e = i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1; F.append((a, e, d, b) if not ters else (a, b, d, e)); C.append(c)
        if F: s.add(V, F, C)
        for q, c in zip((0, nu-1), kapak):
            if c: P = [tuple(p) for p in G[q]]; s.yelpaze(P, c, ters=(q == 0) == ters)
    def yelpaze(s, P, c, ters=False):
        o = tuple(np.mean(P, 0)); n = len(P); s.add([o]+list(P), [((0, i+1, (i+1) % n+1) if ters else (0, (i+1) % n+1, i+1)) for i in range(n)], c)
    # --- son hal
    def bitir(s):
        B = getattr(s, "boya", {}); s.T = [(t[0], B.get(t[1], t[1]), *t[2:]) for t in s.T]; n = len(s.T); P = np.array([t[2] for t in s.T]); ad = [t[0] for t in s.T]; hx = {}
        for t in s.T: hx.setdefault(t[1], (tuple(int(t[1][i:i+2], 16) for i in (1, 3, 5)), int(t[1][8:] or 0)))
        C = np.array([hx[t[1]][0] for t in s.T], np.uint8); S = np.array([hx[t[1]][1] for t in s.T]); K = np.array([e[0] for e in s.E]); G = np.array([e[1] for e in s.E]); kr = np.cos(np.radians([e[2] for e in s.E]))
        N = normaller(P, G, kr); s.son = dict(P=P, N=N, C=C, S=(S | K << 4).astype(np.uint8), ad=np.array(ad)); s.son["AO"] = golge(s.son); return s


class _Kip:
    def __init__(s, m, a, v): s.m, s.a, s.v = m, a, v
    def __enter__(s): s.e = getattr(s.m, s.a); setattr(s.m, s.a, s.v); return s.m
    def __exit__(s, *_): setattr(s.m, s.a, s.e)


def normaller(P, G, kr):
    """Aynı ekleme içinde, kırık açısından yumuşak birleşen yüzler ortak normal alır."""
    c = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); L = np.linalg.norm(c, axis=1, keepdims=True); f = c/np.maximum(L, 1e-12); n = len(P)
    e = [P[:, (k+1) % 3]-P[:, k] for k in range(3)]; e = [x/np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9) for x in e]
    ac = np.stack([np.arccos(np.clip(-(e[k-1]*e[k]).sum(1), -1, 1)) for k in range(3)], 1)      # köşe açısı ağırlığı
    q = np.column_stack([np.repeat(G, 3), np.round(P.reshape(-1, 3)*2000).astype(np.int64)]); _, vi = np.unique(q, axis=0, return_inverse=True); vi = vi.ravel()
    s = np.argsort(vi, kind="stable"); b = np.flatnonzero(np.r_[True, np.diff(vi[s]) > 0]); say = np.diff(np.r_[b, len(s)]); N = np.zeros((3*n, 3)); fy = s//3
    for k in np.unique(say):
        i = b[say == k][:, None]+np.arange(k); y = fy[i]; fn = f[y]; w = ac.ravel()[s[i]]*(L[y, 0] > 1e-9); d = np.einsum("aik,ajk->aij", fn, fn) >= kr[y][:, :, None]-1e-6
        N[s[i].ravel()] = np.einsum("aij,aj,ajk->aik", d.astype(float), w, fn).reshape(-1, 3)
    u = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(u > 1e-9, N/np.maximum(u, 1e-12), np.repeat(f, 3, 0)); return N.reshape(-1, 3, 3)


def golge(d, h=.045, yon=44, uz=1.0):
    """Köşe gölge payı: gövde küçük küplere bölünür, her köşeden yarım küreye ışın yürütülür (0 kapalı … 255 açık)."""
    P, N, ad = d["P"], d["N"], d["ad"]; kati = ad != "cam"; Q = P[kati]; lo = Q.reshape(-1, 3).min(0)-h*3; lo[1] = -h*2; hi = Q.reshape(-1, 3).max(0)+h*3; sz = np.ceil((hi-lo)/h).astype(int)+1; D = np.zeros(sz, bool)
    a = np.linalg.norm(np.cross(Q[:, 1]-Q[:, 0], Q[:, 2]-Q[:, 0]), axis=1)/2; say = np.clip((a/(h*h)*3).astype(int)+3, 3, 4000); t = np.repeat(np.arange(len(Q)), say); R = np.random.default_rng(1); u, v = R.random(len(t)), R.random(len(t)); k = u+v > 1; u[k], v[k] = 1-u[k], 1-v[k]
    p = Q[t, 0]+(Q[t, 1]-Q[t, 0])*u[:, None]+(Q[t, 2]-Q[t, 0])*v[:, None]; i = ((p-lo)/h).astype(int); D[i[:, 0], i[:, 1], i[:, 2]] = True; D[:, :2] = True
    V = np.column_stack([np.round(P.reshape(-1, 3)*200), np.round(N.reshape(-1, 3)*12)]).astype(int); _, ilk, ters = np.unique(V, axis=0, return_index=True, return_inverse=True); p = P.reshape(-1, 3)[ilk]; n = N.reshape(-1, 3)[ilk]
    g = (np.arange(yon)+.5)/yon; fi = np.arange(yon)*2.399963; z = np.sqrt(1-g); s = np.sqrt(g); L = np.column_stack([s*np.cos(fi), s*np.sin(fi), z])      # kosinüs ağırlıklı
    x = np.cross(n, np.where(np.abs(n[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]])); x /= np.linalg.norm(x, axis=1, keepdims=True)+1e-9; y = np.cross(n, x); top = np.zeros(len(p))
    for l in L:
        d_ = x*l[0]+y*l[1]+n*l[2]; acik = np.ones(len(p), bool); pay = np.ones(len(p))
        for tt in np.arange(1.7*h, uz, h*1.02):
            q = ((p+n*h*.9+d_*tt-lo)/h).astype(int); ic = ((q >= 0) & (q < sz)).all(1); c = np.zeros(len(p), bool); c[ic] = D[q[ic, 0], q[ic, 1], q[ic, 2]]; c &= acik; pay[c] = (tt/uz)**.7; acik &= ~c
        top += pay
    o = np.clip(top/yon, 0, 1); o = np.clip((o-.06)/.86, 0, 1); return np.round(o[ters.ravel()]*255).astype(np.uint8).reshape(-1, 3)


# --- eğri ve kesit yardımcıları
def yuvarla(P, R, k=3):
    """Kırık çizginin köşelerini yarıçapla yumuşatır; nokta sayısı hep aynıdır (R[i]=0 köşe keskin tek nokta)."""
    out = [P[0]]
    for i in range(1, len(P)-1):
        rr = R[i-1]
        if rr <= 0: out.append(P[i]); continue
        a, b, c = np.array(P[i-1], float), np.array(P[i], float), np.array(P[i+1], float); u, v = a-b, c-b; lu, lv = np.linalg.norm(u)+1e-9, np.linalg.norm(v)+1e-9; q = min(rr, lu*.48, lv*.48); s, e = b+u/lu*q, b+v/lv*q
        for t in np.linspace(0, 1, k+1): out.append(tuple(s*(1-t)**2+b*2*t*(1-t)+e*t*t))
    return out+[P[-1]]
def aralik(a, b, n): return [a+(b-a)*i/n for i in range(n+1)]
def iki(m, f):
    for sx in (1, -1):
        with m.at(k=(sx, 1, 1)): f(m)
def ss(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
