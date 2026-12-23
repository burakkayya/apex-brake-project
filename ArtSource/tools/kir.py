"""Yıkım parçaları: python ArtSource/tools/kir.py <dünya>
Oyundaki çevre modellerini kapalı yüzeyli parçalara böler → Props/Kirik/<model>.obj (p00, p01 …) ve Props/Kirik/kirik.json.
Önce ayrı katılar, sonra büyük katıların düzlemle kesilmesi; kesik yüz, aynı rengin paletteki koyu tonunu alır."""
import json, os, random, sys
from collections import defaultdict
sys.dont_write_bytecode = True
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(T)); sys.path.insert(0, T)
import numpy as np
from PIL import Image
from simplify import bridge, earclip

def load(p):
    V, U, F = [], [], []
    for l in open(p, encoding="utf-8"):
        a = l.split()
        if not a: continue
        if a[0] == "v": V.append(tuple(map(float, a[1:4])))
        elif a[0] == "vt": U.append(tuple(map(float, a[1:3])))
        elif a[0] == "f":
            q = [tuple(map(int, x.split("/")[:2])) for x in a[1:]]
            for i in range(1, len(q)-1): F.append(([V[q[k][0]-1] for k in (0, i, i+1)], U[q[0][1]-1]))
    return F
key = lambda p: (round(p[0], 4), round(p[1], 4), round(p[2], 4))
def comps(F):
    par = {}
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t, _ in F:
        k = [key(p) for p in t]
        for x in k: par.setdefault(x, x)
        for x in k[1:]: par[f(x)] = f(k[0])
    g = defaultdict(list)
    for q in F: g[f(key(q[0][0]))].append(q)
    return list(g.values())
def closed(F):
    e = defaultdict(int)
    for t, _ in F:
        k = [key(p) for p in t]
        for i in range(3): e[(k[i], k[(i+1) % 3])] += 1; e[(k[(i+1) % 3], k[i])] -= 1
    return not any(e.values())
def vol(F): return sum(float(np.dot(t[0], np.cross(t[1], t[2]))) for t, _ in F)/6
def box(F): a = np.array([p for t, _ in F for p in t]); return a.min(0), a.max(0)
def cut(F, n, d, dark):
    """n·x = d düzlemiyle ikiye böler, iki yanı da kapatır. Olmazsa None."""
    n = np.array(n, float); S = ([], []); seg = []
    for t, uv in F:
        s = [float(np.dot(n, p))-d for p in t]
        if any(abs(x) < 1e-4 for x in s): return None        # köşeye değen düzlem: başka düzlem denensin
        if all(x > 0 for x in s): S[0].append((t, uv)); continue
        if all(x < 0 for x in s): S[1].append((t, uv)); continue
        i = next(i for i in range(3) if (s[i] > 0) != (s[i-1] > 0) and (s[i] > 0) != (s[(i+1) % 3] > 0))
        a, b, c = t[i], t[(i+1) % 3], t[(i+2) % 3]; sa, sb, sc = s[i], s[(i+1) % 3], s[(i+2) % 3]
        def mid(p, q, sp, sq):
            if key(p) > key(q): p, q, sp, sq = q, p, sq, sp   # komşu üçgende aynı nokta çıksın
            k = sp/(sp-sq); return tuple(p[j]+(q[j]-p[j])*k for j in range(3))
        ab, ac = mid(a, b, sa, sb), mid(a, c, sa, sc); one, two = (0, 1) if sa > 0 else (1, 0)
        S[one].append(([a, ab, ac], uv)); S[two].extend([([ab, b, c], uv), ([ab, c, ac], uv)])
        seg.append((ab, ac) if sa > 0 else (ac, ab))          # üst parçanın kenar yönü
    if not S[0] or not S[1] or not seg: return None
    nx = {}; P3 = {}
    for a, b in seg:
        ka, kb = key(a), key(b); P3[ka] = a; P3[kb] = b
        if ka == kb: continue
        if ka in nx: return None
        nx[ka] = kb
    loops = []
    while nx:
        s0 = a = next(iter(nx)); L = []
        while a in nx: L.append(a); a = nx.pop(a)
        if a != s0: return None
        if len(L) > 2: loops.append(L)
    u = np.cross(n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u); w = np.cross(n, u)
    P = {k: (float(np.dot(P3[k], u))*1000, float(np.dot(P3[k], w))*1000) for L in loops for k in L}   # mm: earclip eşikleri mm'ye göre
    area = lambda L: sum(P[L[i-1]][0]*P[L[i]][1]-P[L[i]][0]*P[L[i-1]][1] for i in range(len(L)))/2
    pos = [L for L in loops if area(L) > 0]; neg = [L for L in loops if area(L) <= 0]
    def inside(q, L):
        x, y = P[q]; r = False
        for i in range(len(L)):
            (x1, y1), (x2, y2) = P[L[i-1]], P[L[i]]
            if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: r = not r
        return r
    if not pos and neg: return None
    own = {i: [] for i in range(len(pos))}
    for h in neg:
        c = [i for i, L in enumerate(pos) if inside(h[0], L)]
        if not c: return None
        own[min(c, key=lambda i: area(pos[i]))].append(h)
    for i, L in enumerate(pos):
        M = bridge(L, own[i], P) if own[i] else L; r = earclip(M, P) if M else None
        if not r: return None
        for t in r:
            q = [P3[k] for k in t]; S[0].append((q[::-1], dark)); S[1].append((q, dark))
    # kapak yönü: üst parçada -n'e bakmalı
    for part, want in ((S[0], -n), (S[1], n)):
        caps = [t for t, uv in part if uv is dark]
        if caps and sum(float(np.dot(np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])), want)) for t in caps) < 0:
            part[:] = [(t[::-1], uv) if uv is dark else (t, uv) for t, uv in part]
    if not closed(S[0]) or not closed(S[1]): return None
    return S
def darker(im, uv):
    W, H = im.size; px = lambda u, v: np.array(im.getpixel((min(W-1, int(u*W)), min(H-1, int((1-v)*H)))), float)
    want = px(*uv)*.62; best = None
    for y in range(3, H, 8):   # palet 8 piksellik hücreler
        for x in range(3, W, 8):
            e = float(((np.array(im.getpixel((x, y)), float)-want)**2).sum())
            if best is None or e < best[0]: best = (e, ((x+.5)/W, 1-(y+.5)/H))
    return best[1]
def fracture(F, im, rnd, most):
    lo, hi = box(F); size = hi-lo; big = float(max(size)); target = max(.35, min(4.5, big/3.2)); cache = {}
    todo = comps(F); solid = [c for c in todo if closed(c)]; out = [c for c in todo if not closed(c)]; skip = len(out)
    geo = lambda c: float(np.prod(np.maximum(box(c)[1]-box(c)[0], .03)))**(1/3)
    whole = float(np.prod(size))**(1/3); solid.sort(key=lambda c: -geo(c))
    small = [c for i, c in enumerate(solid) if i >= 3 and (geo(c) < .2*whole or i >= most*.6)]   # pencere, saksı… en yakın kütleye yapışır
    pieces = [c for c in solid if not any(c is q for q in small)]; out += small; guard = 0
    while guard < 400 and len(pieces) < most:
        guard += 1; pieces.sort(key=lambda c: -float(np.prod(np.maximum(box(c)[1]-box(c)[0], .05))**(1/3)+.35*max(box(c)[1]-box(c)[0])))
        k = next((i for i, c in enumerate(pieces) if max(box(c)[1]-box(c)[0]) > target and not getattr(c[0], "x", 0) and id(c) not in cache), None)
        if k is None: break
        c = pieces[k]; a, b = box(c); s = b-a; ax = int(np.argmax(s)); cnt = defaultdict(float)
        for t, uv in c: cnt[uv] += float(np.linalg.norm(np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))))
        uv = max(cnt, key=cnt.get); dark = fracture.dark.setdefault(uv, None) or darker(im, uv); fracture.dark[uv] = dark; dark = tuple(dark); done = None
        for _ in range(9):
            n = np.zeros(3); n[ax] = 1; n += np.array([rnd.uniform(-.38, .38) for _ in range(3)]); n /= np.linalg.norm(n)
            p = a+s*np.array([rnd.uniform(.36, .64) for _ in range(3)]); done = cut(c, n, float(np.dot(n, p)), dark)
            if done and min(abs(vol(done[0])), abs(vol(done[1]))) > .04*abs(vol(c)): break
            done = None
        if done: pieces.pop(k); pieces += [q for h in done for q in comps(h)]
        else: cache[id(c)] = c
    # küçük kırıntılar en yakın parçaya yapışır
    pieces += out; pieces.sort(key=lambda c: -float(np.prod(np.maximum(box(c)[1]-box(c)[0], .03))))
    keep, rest = pieces[:most], pieces[most:]
    while len(keep) > 4 and float(np.prod(np.maximum(box(keep[-1])[1]-box(keep[-1])[0], .03))) < 2e-4*float(np.prod(size)): rest.append(keep.pop())
    B = [box(c) for c in keep]
    for c in rest:
        m = (box(c)[0]+box(c)[1])/2; i = min(range(len(keep)), key=lambda i: float(np.linalg.norm(np.maximum(0, np.maximum(B[i][0]-m, m-B[i][1]))))); keep[i] = keep[i]+c
    return keep, skip
fracture.dark = {}
def one(a):
    """Tek modelin kırık dosyasını yazar; katalog kaydını döner."""
    A, w, p = a; im = Image.open(f"{A}/palette.png").convert("RGB"); fracture.dark = {}
    cell = [(x, y) for y in range(4, im.height, 8) for x in range(4, im.width, 8)]; koyu = min(cell, key=lambda q: abs(sum(im.getpixel(q))-190)+max(im.getpixel(q))-min(im.getpixel(q))); koyu = ((koyu[0])/im.width, 1-(koyu[1])/im.height)
    F = load(f"{A}/Props/{p['key']}.obj"); rnd = random.Random(p["key"]); most = 26 if p["tris"] > 900 else 18 if max(p["size"]) > 4 else 9
    P, skip = fracture(F, im, rnd, most); v0, v1 = vol(F), sum(vol(c) for c in P)
    if abs(v0-v1) > 2e-3*abs(v0): print("  HACİM FARKI", p["key"], v0, v1)
    out = [f"# {p['key']} yıkım parçaları"]; vi = ti = ni = 0; info = []
    for i, c in enumerate(P):
        out.append(f"o p{i:02d}"); vs, tx, fs = {}, {}, []
        body = []
        for t, uv in c:
            n = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])); l = np.linalg.norm(n)
            if l < 1e-9: continue
            if w == "neon" and l > 24 and max(im.getpixel((int(uv[0]*im.width), int((1-uv[1])*im.height)))) > 150: uv = koyu   # gövdenin içinden geçen gizli ışık plakası
            body.append((t, uv, n/l))
        for t, _, _ in body:
            for q in t:
                if key(q) not in vs: vs[key(q)] = vi = vi+1; out.append("v %g %g %g" % key(q))
        for _, uv, _ in body:
            if uv not in tx: tx[uv] = ti = ti+1; out.append("vt %.5f %.5f" % uv)
        for t, uv, n in body: ni += 1; out.append("vn %.4f %.4f %.4f" % tuple(n)); fs.append("f "+" ".join(f"{vs[key(q)]}/{tx[uv]}/{ni}" for q in t))
        out += fs; a, b = box(c); info.append({"center": [round(float(x), 3) for x in (a+b)/2], "size": [round(float(x), 3) for x in b-a], "tris": len(body)})
    open(f"{A}/Props/Kirik/{p['key']}.obj", "w", encoding="utf-8", newline="\n").write("\n".join(out)+"\n")
    skip and print(w, p["key"], f"({skip} açık katı bütün kaldı)")
    return p['key'], info
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); from concurrent.futures import ProcessPoolExecutor
    w = sys.argv[1]; A = f"{sys.argv[2] if len(sys.argv) > 2 else R+'/Assets/_Game/Art/Worlds'}/{w}"; C = json.load(open(f"{A}/catalog.json", encoding="utf-8")); os.makedirs(f"{A}/Props/Kirik", exist_ok=True)
    with ProcessPoolExecutor(5) as ex: man = dict(ex.map(one, [(A, w, p) for p in C["props"] if p.get("cat") is None or p["tough"] != "solid"]))
    json.dump(man, open(f"{A}/Props/Kirik/kirik.json", "w", encoding="utf-8"), ensure_ascii=False); print(w, len(man), "model kırıldı,", sum(len(v) for v in man.values()), "parça")
