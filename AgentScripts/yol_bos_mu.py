# Çevre yola taşıyor mu: python -X utf8 AgentScripts/yol_bos_mu.py <yerleşim klasörü> [liste]   (aktar.py çıktısı ile oyunun pisti LevelCatalog'dan karşılaştırılır)
import sys, re, json, math, collections
import numpy as np
K = sys.argv[1]; A = dict(S25='Straight25', S50='Straight50', S100='Straight100', BUMP='Bump', RAMP='Ramp', N3='Narrow3_60', N2='Narrow2_60', R180='CornerR180_R35', L180='CornerL180_R35')
def ad(t):
    t = t.strip().strip('"')
    if t in A or t[0] not in 'LR' or '_' not in t: return A.get(t, t)
    m = re.match(r'([LR])(\d+)_(\d+)$', t); return f'Corner{m[1]}{m[2]}_R{m[3]}'
def pistler():
    G = []
    for f, d in (('LevelCatalog.cs', r'new\[\] \{ (S100[^}]*?) \}'), ('LevelCatalog.Worlds.cs', r'new\[\] \{ ("Straight100"[^}]*?) \}')):
        G += [[ad(x) for x in m.split(',')] for m in re.findall(d, open('Assets/_Game/Scripts/Game/' + f, encoding='utf-8-sig').read())]
    return G
def yol(ids):   # 1 m aralıklı orta çizgi: x, z, yarı en
    x = z = h = 0.; P = []
    for i in ids:
        m = re.match(r'Corner([LR])(\d+)_R(\d+)', i)
        if m:
            t = (-1 if m[1] == 'R' else 1) * math.radians(int(m[2])); n = abs(t) * int(m[3])
            for u in np.arange(0, n, 1.): q = t * u / n; P.append((x + (math.cos(h) - math.cos(h + q)) * n / t, z + (math.sin(h + q) - math.sin(h)) * n / t, 9.5))
            x += (math.cos(h) - math.cos(h + t)) * n / t; z += (math.sin(h + t) - math.sin(h)) * n / t; h += t
        else:
            n = {'Ramp': 46., 'Bump': 12.}.get(i) or (60. if i[0] == 'N' else float(i[8:]))
            dar = float(i[6]) * 1.6 + 1.5 if i[0] == 'N' else 9.5   # yol + gevşek kenar yarı eni; daralma uçlarda 15 m sürer
            for u in np.arange(0, n, 1.): P.append((x + math.sin(h) * u, z + math.cos(h) * u, 9.5 + (dar - 9.5) * min(1., min(u, n - u) / 15)))
            x += math.sin(h) * n; z += math.cos(h) * n
    return np.array(P)
W = [w['key'] for w in json.load(open('ArtSource/bolumler/bolumler.json', encoding='utf8'))]; G = pistler(); assert len(G) == 170
C = {w: {p['key']: p['size'] for p in json.load(open(f'ArtSource/yeni/{w}/catalog.json', encoding='utf8'))['props']} for w in W + ['ortak']}
top = collections.Counter(); kotu = 0; ayak = collections.defaultdict(list)
for n, w in enumerate(W):
    for b in range(10):
        d = json.load(open(f'{K}/{w}_{b+1}.json', encoding='utf8')); P = yol(G[n * 10 + b]); bul = collections.Counter()
        for o in d['o']:
            k = d['key'][o[0]]; kw, kk = k.split('/'); s = C[kw].get(kk); x, y, z, qx, qy, qz, qw, sx, sy, sz = o[1:11]
            if s is None or o[11] in (1, 2, 3) or y > 5 or s[1] * sy < .35: continue   # uçanlar ve yerdeki izler sayılmaz
            a, c = s[0] * sx / 2, s[2] * sz / 2; r = math.hypot(a, c); q = P[(P[:, 0] - x) ** 2 + (P[:, 1] - z) ** 2 < (r + 10) ** 2]
            if not len(q): continue
            t = math.atan2(2 * (qw * qy + qx * qz), 1 - 2 * (qy * qy + qz * qz)); dx, dz = q[:, 0] - x, q[:, 1] - z
            lx, lz = dx * math.cos(t) - dz * math.sin(t), dx * math.sin(t) + dz * math.cos(t); u = np.hypot(np.maximum(abs(lx) - a, 0), np.maximum(abs(lz) - c, 0)).min()
            m = np.hypot(dx, dz).min()   # ortası yolda olan: ya kemer (dünyada her bölümde bir tane) ya hata
            tas = (np.hypot(dx, dz) < q[:, 2] - .25).any()
            if ('hepsi' in sys.argv and u < 6.5) or tas: bul[kk] += 1; ayak[w, kk].append((b + 1, round(float(m), 1), round(y, 1)))
        if bul: kotu += 1; top.update(bul); 'liste' in sys.argv and print(w, b + 1, dict(bul.most_common(8)))
hata = {k: v for k, v in ayak.items() if len({q[0] for q in v}) < 7 or len(v) > 10}
print('kemer sayılan:', len(ayak) - len(hata), '| yolun ortasında duran:', sum(map(len, hata.values())))
for k, v in sorted(hata.items()): print(*k, v[:9])
