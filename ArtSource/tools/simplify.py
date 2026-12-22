"""Aynı düzlemdeki komşu üçgenleri çokgende birleştirip en az üçgenle yeniden böler. Şekil değişmez, ağ kapalı kalır."""
import math
from collections import defaultdict
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def cross(u, v): return (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
def dot(u, v): return u[0]*v[0]+u[1]*v[1]+u[2]*v[2]
def norm(v):
    l = math.sqrt(dot(v, v)); return (v[0]/l, v[1]/l, v[2]/l) if l else (0, 0, 0)
def o2(a, b, c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def segx(a, b, c, d):
    return o2(a, b, c)*o2(a, b, d) < -1e-9 and o2(c, d, a)*o2(c, d, b) < -1e-9
def earclip(loop, P):
    """loop: köşe kimlikleri (delikler köprülenmiş), P: 2B noktalar. Saat yönünün tersine."""
    L, out = list(loop), []
    while len(L) > 3:
        best = None
        for i in range(len(L)):
            a, b, c = L[i-1], L[i], L[(i+1) % len(L)]
            A, B, C = P[a], P[b], P[c]; ar = o2(A, B, C)
            if ar <= 1e-6: continue
            if any(q not in (a, b, c) and o2(A, B, P[q]) >= -1e-9 and o2(B, C, P[q]) >= -1e-9 and o2(C, A, P[q]) >= -1e-9 for q in L): continue
            per = math.dist(A, B)+math.dist(B, C)+math.dist(C, A); s = ar/per**2
            if best is None or s > best[0]: best = (s, i)
        if best is None: return None
        i = best[1]; out.append((L[i-1], L[i], L[(i+1) % len(L)])); L.pop(i)
    if o2(*(P[q] for q in L)) <= 1e-6: return None
    return out+[tuple(L)]
def bridge(outer, holes, P):
    outer = list(outer); holes = [list(h) for h in holes]
    while holes:
        cand = sorted((math.dist(P[a], P[b]), i, h, j) for i, a in enumerate(outer) for h, H in enumerate(holes) for j, b in enumerate(H))
        for d, i, h, j in cand:
            a, b = outer[i], holes[h][j]
            if a == b: continue
            es = [(L[k-1], L[k]) for L in [outer]+holes for k in range(len(L))]
            if any(segx(P[a], P[b], P[c], P[e]) for c, e in es): continue
            if any(q not in (a, b) and abs(o2(P[a], P[b], P[q])) < 1e-6*max(d, 1) and min(P[a][0], P[b][0])-1e-9 <= P[q][0] <= max(P[a][0], P[b][0])+1e-9 and min(P[a][1], P[b][1])-1e-9 <= P[q][1] <= max(P[a][1], P[b][1])+1e-9 for L in [outer]+holes for q in L): continue
            H = holes.pop(h); outer = outer[:i+1]+H[j:]+H[:j+1]+outer[i:]; break
        else: return None
    return outer
def simplify(tris):
    ids, V = {}, []
    def vid(p):
        k = tuple(round(x, 2) for x in p)
        if k not in ids: ids[k] = len(V); V.append(k)
        return ids[k]
    T = [t for t in (tuple(vid(p) for p in t) for t in tris) if len(set(t)) == 3]
    N = [norm(cross(sub(V[b], V[a]), sub(V[c], V[a]))) for a, b, c in T]
    E = {}
    for i, t in enumerate(T):
        for k in range(3): E.setdefault((t[k], t[(k+1) % 3]), []).append(i)
    reg = [-1]*len(T); R = []
    for i in range(len(T)):
        if reg[i] >= 0 or N[i] == (0, 0, 0): continue
        big, st = [], [i]; reg[i] = len(R); d0 = dot(N[i], V[T[i][0]])
        while st:
            j = st.pop(); big.append(j)
            for k in range(3):
                nb = E.get((T[j][(k+1) % 3], T[j][k]), [])
                if len(nb) != 1: continue
                m = nb[0]
                if reg[m] < 0 and (N[m] == (0, 0, 0) or dot(N[m], N[i]) > 0.99999) and all(abs(dot(N[i], V[q])-d0) < 0.05 for q in T[m]): reg[m] = len(R); st.append(m)
        R.append((N[i], big))
    B, deg = [], defaultdict(set)
    for n, big in R:
        s = set(big); nx = defaultdict(list)
        for j in big:
            for k in range(3):
                a, b = T[j][k], T[j][(k+1) % 3]
                if not any(m in s for m in E.get((b, a), [])): nx[a].append(b); deg[a].add(b); deg[b].add(a)
        B.append(nx)
    def straight(v):
        if len(deg[v]) != 2: return False
        a, b = deg[v]; return dot(norm(sub(V[v], V[a])), norm(sub(V[b], V[v]))) > 0.9999995
    drop = {v for v in deg if straight(v)}; out = []
    for (n, big), nx in zip(R, B):
        ok = all(len(x) == 1 for x in nx.values()); loops = []
        if ok:
            left = {a: x[0] for a, x in nx.items()}
            while left:
                a = next(iter(left)); L = []
                while a in left: L.append(a); a = left.pop(a)
                L = [v for v in L if v not in drop]
                if len(L) >= 3: loops.append(L)
        u = norm(cross(n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0))); w = cross(n, u)
        res = None
        if ok and loops:
            P = {v: (dot(V[v], u), dot(V[v], w)) for L in loops for v in L}
            ar = [sum(P[L[k-1]][0]*P[L[k]][1]-P[L[k]][0]*P[L[k-1]][1] for k in range(len(L))) for L in loops]
            outs = [L for L, a in zip(loops, ar) if a > 0]
            if len(outs) == 1:
                M = bridge(outs[0], [L for L, a in zip(loops, ar) if a <= 0], P); res = earclip(M, P) if M else None
                if res and abs(sum(o2(*(P[q] for q in t)) for t in res)-sum(ar)) > 1e-3*abs(sum(ar)): res = None
        if res is None: return [[V[q] for q in t] for t in T], True  # güvenli geri dönüş: ağ olduğu gibi kalır
        out += [[V[q] for q in t] for t in res]
    return out, False
