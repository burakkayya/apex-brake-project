"""Yeni tarz (2026-12-24) model üreteci: yüzeyi doğrudan kurar. Metre; sağ elli OBJ ekseni: sol +X, üst +Y, ön (yola bakan yüz) +Z, taban y = 0.
Her ekleme kapalı bir katıdır (kir.py ayrı katıları parçalara böler). Renk yüzeyde "#RRGGBB" olarak durur; "paint" araç boyasıdır.
Model = M(key, başlık, tür). Parça adı (o) hareketli parçalar içindir, varsayılan "body"."""
import math, random
import numpy as np

def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def hexc(c): return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(x)))) for x in c)
def shade(h, k): return hexc([x*k for x in rgb(h)]) if k <= 1 else hexc([x+(255-x)*(k-1) for x in rgb(h)])
def mix(a, b, t): return hexc([x+(y-x)*t for x, y in zip(rgb(a), rgb(b))])
def ngon(r, n=12, ph=.5, rx=None): return [((rx or r)*math.cos(2*math.pi*(i+ph)/n), r*math.sin(2*math.pi*(i+ph)/n)) for i in range(n)]
def rrect(w, h, r, k=2):
    """Köşesi yuvarlak dikdörtgen (saat yönünün tersine), merkezde."""
    if r <= 0: return [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
    P = []
    for cx, cy, a0 in ((w/2-r, -h/2+r, -90), (w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180)):
        for i in range(k+1): a = math.radians(a0+90*i/k); P.append((cx+r*math.cos(a), cy+r*math.sin(a)))
    return P
def area(P): return sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)))/2
def inset(P, d):
    """Çokgeni içeri kaydırır (dışbükeye yakın çokgenler için)."""
    P = P if area(P) > 0 else P[::-1]; n = len(P); out = []
    for i in range(n):
        a, b, c = P[i-1], P[i], P[(i+1) % n]
        u = (b[0]-a[0], b[1]-a[1]); v = (c[0]-b[0], c[1]-b[1]); lu, lv = math.hypot(*u) or 1, math.hypot(*v) or 1
        n1, n2 = (-u[1]/lu, u[0]/lu), (-v[1]/lv, v[0]/lv); s = (n1[0]+n2[0], n1[1]+n2[1]); k = 1+n1[0]*n2[0]+n1[1]*n2[1]
        out.append((b[0]+s[0]*d/max(k, .3), b[1]+s[1]*d/max(k, .3)))
    return out
def tri2(P):
    """Kulak kesme; P saat yönünün tersine basit çokgen."""
    L = list(range(len(P))); T = []; o = lambda a, b, c: (P[b][0]-P[a][0])*(P[c][1]-P[a][1])-(P[b][1]-P[a][1])*(P[c][0]-P[a][0])
    while len(L) > 3:
        best = None
        for i in range(len(L)):
            a, b, c = L[i-1], L[i], L[(i+1) % len(L)]; ar = o(a, b, c)
            if ar <= 1e-12 or any(q not in (a, b, c) and o(a, b, q) >= -1e-12 and o(b, c, q) >= -1e-12 and o(c, a, q) >= -1e-12 for q in L): continue
            s = ar/(math.dist(P[a], P[b])+math.dist(P[b], P[c])+math.dist(P[c], P[a]))**2
            if best is None or s > best[0]: best = (s, i)
        if best is None: best = (0, 1)
        i = best[1]; T.append((L[i-1], L[i], L[(i+1) % len(L)])); L.pop(i)
    return T+[tuple(L)]

class M:
    def __init__(s, key, title, cat="", tough="solid", limit=1500):
        s.key, s.title, s.cat, s.tough, s.limit, s.moves = key, title, cat, tough, limit, {}
        s.T = []            # (parça, renk, 3x3)
        s.o = "body"; s.X = [np.eye(4)]; s.rnd = random.Random(key)
    # --- yerleştirme: with m.at(x, y, z, ry=derece): ...
    def at(s, x=0, y=0, z=0, rx=0, ry=0, rz=0, k=1):
        a = np.eye(4); cx, sx, cy, sy, cz, sz = (f(math.radians(q)) for q in (rx, ry, rz) for f in (math.cos, math.sin))
        R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
        a[:3, :3] = R @ np.diag(np.broadcast_to(np.array(k, float), 3)); a[:3, 3] = (x, y, z); return _Ctx(s, a)
    def part(s, name): return _Part(s, name)
    def move(s, obj, kind, pivot, axis, amount, speed=1.0, trigger="always"):
        s.moves[obj] = {"kind": kind, "pivot": list(pivot), "axis": list(axis), "amount": amount, "speed": speed, "trigger": trigger}
    def add(s, V, F, col, nrm=None):
        """V noktalar, F yüzler (çokgen dizinleri; dışarıdan bakınca saat yönünün tersine), col renk ya da yüz başına renk listesi."""
        A = s.X[-1]; V = np.asarray(V, float) @ A[:3, :3].T + A[:3, 3]; flip = np.linalg.det(A[:3, :3]) < 0
        for i, f in enumerate(F):
            c = col[i] if isinstance(col, list) else col; f = f[::-1] if flip else f
            tr = [(f[0], f[j], f[j+1]) for j in range(1, len(f)-1)]
            if len(f) == 4:   # bükük dörtgende kısa köşegen
                a, b, d, e = (V[q] for q in f)
                if np.linalg.norm(b-e) < np.linalg.norm(a-d)*.999: tr = [(f[1], f[2], f[3]), (f[1], f[3], f[0])]
            for t in tr:
                q = V[list(t)]
                if np.linalg.norm(np.cross(q[1]-q[0], q[2]-q[0])) > 1e-9: s.T.append((s.o, c, q) if nrm is None else (s.o, c, q, tuple(np.linalg.inv(A[:3, :3]).T @ np.array(nrm, float))))
    def rings(s, R, col, cap=(True, True), capcol=None, nrm=None):
        """Aynı sayıda noktalı 3B halkaları birbirine bağlar (R[0] taban). Halkalar +yönden bakınca saat yönünün tersine."""
        n = len(R[0]); V = [p for r in R for p in r]; F = []; C = []; col = col if isinstance(col, list) else [col]*(len(R)-1)
        for j in range(len(R)-1):
            for i in range(n): k = (i+1) % n; F.append((j*n+i, j*n+k, (j+1)*n+k, (j+1)*n+i)); C.append(col[j][i % len(col[j])] if isinstance(col[j], (list, tuple)) else col[j])
        for q, (use, r) in enumerate(zip(cap, (R[0], R[-1]))):
            if not use: continue
            b = 0 if q == 0 else (len(R)-1)*n; P = _flat(r)
            for t in tri2(P) if area(P) > 0 else [x[::-1] for x in tri2(P[::-1])]:
                t = tuple(b+(x if area(P) > 0 else n-1-x) for x in t); F.append(t[::-1] if q == 0 else t); C.append(capcol or (col[0] if q == 0 else col[-1]) if not isinstance(col[0 if q == 0 else -1], (list, tuple)) else (capcol or col[0][0]))
        s.add(V, F, C, nrm)
    def box(s, w, h, d, col, x=0, y=0, z=0, b=0, top=None, center=False):
        """w×h×d kutu; (x, z) merkez, y taban (center=True ise merkez). b pah, top üst yüz rengi."""
        y0 = y-h/2 if center else y; b = min(b, w/2.01, h/2.01, d/2.01)
        r = lambda q, yy: [(x-w/2+q, yy, z+d/2-q), (x+w/2-q, yy, z+d/2-q), (x+w/2-q, yy, z-d/2+q), (x-w/2+q, yy, z-d/2+q)]
        if b <= 0: s.rings([r(0, y0), r(0, y0+h)], col, capcol=None if not top else top); return
        o = lambda yy: [(x-w/2+b, yy, z+d/2), (x+w/2-b, yy, z+d/2), (x+w/2, yy, z+d/2-b), (x+w/2, yy, z-d/2+b), (x+w/2-b, yy, z-d/2), (x-w/2+b, yy, z-d/2), (x-w/2, yy, z-d/2+b), (x-w/2, yy, z+d/2-b)]
        i = lambda yy: [(px+(b if px < x else -b)*(1 if abs(px-x) > w/2-b/2 else 0), yy, pz+(b if pz < z else -b)*(1 if abs(pz-z) > d/2-b/2 else 0)) for px, _, pz in o(yy)]
        lo, hi = i(y0), i(y0+h)
        s.rings([_quad8(lo), o(y0+b), o(y0+h-b), _quad8(hi)], [col, col, top or col], capcol=top or None)
    def prism(s, P, d, col, axis="z", at=0, b=0, face=None):
        """2B çokgeni ekseni boyunca d kalınlığında çıkarır; at başlangıç. axis z: P=(x,y) · x: P=(z,y) · y: P=(x,z). b ön/arka kenar pahı, face kapak rengi."""
        P = [(-a, c) for a, c in P] if axis == "x" else [(a, -c) for a, c in P] if axis == "y" else list(P); P = P if area(P) > 0 else P[::-1]
        f = {"z": lambda p, t: (p[0], p[1], t), "x": lambda p, t: (t, p[1], -p[0]), "y": lambda p, t: (p[0], t, -p[1])}[axis]
        q = inset(P, b) if b else P
        R = [[f(p, at) for p in q]]+([[f(p, at+b) for p in P], [f(p, at+d-b) for p in P]] if b else [])+[[f(p, at+d) for p in q]]
        s.rings(R, col, capcol=face)
    def cyl(s, r, h, col, x=0, y=0, z=0, n=12, r2=None, b=0, axis="y", capcol=None, ph=.5):
        """Silindir ya da kesik koni; (x, y, z) taban merkezi, axis boyunca +yönde uzar."""
        r2 = r if r2 is None else r2; L = [(0, r-b), (b, r), (h-b, r2), (h, r2-b)] if b else [(0, r), (h, r2)]
        s.lathe(L, col, x, y, z, n, axis, capcol, ph)
    def lathe(s, L, col, x=0, y=0, z=0, n=12, axis="y", capcol=None, ph=.5):
        """L = [(eksen boyu, yarıçap)]; r=0 uç noktadır."""
        e = {"y": lambda a, c, t: (x+a, y+t, z-c), "x": lambda a, c, t: (x+t, y+a, z+c), "z": lambda a, c, t: (x+a, y+c, z+t)}[axis]
        s.rings([[e(a, c, t) for a, c in ngon(max(r, 1e-4), n, ph)] for t, r in L], col, capcol=capcol)
    def tube(s, P, r, col, n=6, closed=False):
        """Noktalardan geçen boru (direk, korkuluk, dal). r sayı ya da nokta başına liste."""
        P = [np.array(p, float) for p in P]; R = r if isinstance(r, (list, tuple)) else [r]*len(P); rings = []; up = None
        for i, p in enumerate(P):
            a = P[i]-P[i-1] if i or closed else P[1]-P[0]; c = P[(i+1) % len(P)]-P[i] if i < len(P)-1 or closed else a
            t = a/np.linalg.norm(a)+c/np.linalg.norm(c); t = t/np.linalg.norm(t); g = max(.5, float(np.dot(t, c/np.linalg.norm(c))))
            if up is None: up = np.array([0, 1., 0]) if abs(t[1]) < .9 else np.array([1., 0, 0])
            u = np.cross(up, t); u = u if np.linalg.norm(u) > 1e-3 else np.cross((1., 0, 0) if abs(t[0]) < .9 else (0, 0, 1.), t); u /= np.linalg.norm(u); v = np.cross(t, u); up = v
            rings.append([tuple(p+(u*x+v*y)*(1/g if len(P) > 2 else 1)) for x, y in ngon(R[i], n)])
        if closed:
            V = [q for r_ in rings for q in r_]; k = len(rings); s.add(V, [(j*n+i, j*n+(i+1) % n, ((j+1) % k)*n+(i+1) % n, ((j+1) % k)*n+i) for j in range(k) for i in range(n)], col)
        else: s.rings(rings, col)
    def blob(s, r, col, x=0, y=0, z=0, jit=.16, sub=1, squash=(1, 1, 1), flat=None):
        """Köşeli öbek: yaprak kümesi, kaya, bulut. col liste ise üstten alta ton. flat: bu yüksekliğin altı düzlenir."""
        V, F = _ico(sub); V = V*np.array([[1+s.rnd.uniform(-jit, jit)] for _ in V])*np.array(squash)*r+np.array([x, y, z])
        if flat is not None: V[:, 1] = np.maximum(V[:, 1], flat)
        cols = col if isinstance(col, (list, tuple)) else [col]; C = []
        for f in F:
            q = V[list(f)]; n = np.cross(q[1]-q[0], q[2]-q[0]); h = n[1]/(np.linalg.norm(n)+1e-9); C.append(cols[min(len(cols)-1, max(0, int((1-(h*.5+.5)+s.rnd.uniform(-.1, .1))*len(cols))))])
        s.add(V, F, C)
    # --- çıktı
    def tris(s): return len(s.T)
    def bounds(s): P = np.concatenate([t[2] for t in s.T]); return P.min(0), P.max(0)
class _Ctx:
    def __init__(s, m, a): s.m, s.a = m, a
    def __enter__(s): s.m.X.append(s.m.X[-1] @ s.a); return s.m
    def __exit__(s, *_): s.m.X.pop()
class _Part:
    def __init__(s, m, n): s.m, s.n = m, n
    def __enter__(s): s.old = s.m.o; s.m.o = s.n; return s.m
    def __exit__(s, *_): s.m.o = s.old
def _quad8(P):   # pahlı kutunun üst yüzü: 8 nokta, çakışanlar add içinde elenir
    return P
def _flat(R):
    A = np.array(R, float); n = np.zeros(3)
    for i in range(len(A)): n += np.cross(A[i-1], A[i])
    l = np.linalg.norm(n); n = n/l if l > 1e-12 else np.array([0, 1., 0]); u = np.cross(n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u); w = np.cross(n, u)
    return [(float(p @ u), float(p @ w)) for p in A]
def _ico(sub):
    t = (1+5**.5)/2; V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [np.array(v, float)/np.linalg.norm(v) for v in V]
    for _ in range(sub):
        c = {}; G = []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in c: q = V[a]+V[b]; V.append(q/np.linalg.norm(q)); c[k] = len(V)-1
            return c[k]
        for a, b, d in F: ab, bd, da = mid(a, b), mid(b, d), mid(d, a); G += [(a, ab, da), (b, bd, ab), (d, da, bd), (ab, bd, da)]
        F = G
    return np.array(V), F

def normal(q, nn=None):
    n = np.array(nn[0]) if nn else np.cross(q[1]-q[0], q[2]-q[0]); return [round(float(x), 4) for x in n/(np.linalg.norm(n)+1e-12)]
def dump(models, path):
    """Denetim sayfası (studio/bak.html) için renkli ağ dökümü."""
    import json
    out = []
    for m in models:
        pal, parts = {}, {}
        for o, c, q, *nn in m.T:
            c = getattr(m, "paint", "#D8322A") if c == "paint" else c; p = parts.setdefault(o, {"pos": [], "col": [], "nor": []}); p["nor"] += normal(q, nn)*3; p["pos"] += [round(float(x), 4) for x in q.reshape(-1)]; p["col"].append(pal.setdefault(c, len(pal)))
        out.append({"key": m.key, "title": m.title, "cat": m.cat, "tris": m.tris(), "pal": list(pal), "parts": list(parts.values())})
    open(path, "w", encoding="utf8").write(json.dumps(out))
