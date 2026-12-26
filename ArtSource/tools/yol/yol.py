"""Dünyaların yol yüzeyi: 16 x 32 m, iki yönde kesintisiz döşenir. r: iki ton arasındaki yer, g: yama sınırına uzaklık (su birikintisi, buz, kum yığını, çelik levha),
b: çizgi sınırına uzaklık (çatlak, derz, dalga). Uzaklık kanalları her yakınlıkta keskin kenar verir (0.5 = sınır, ±0.30 m).
python yol.py [dünya…] → Assets/_Game/Resources/Yol/<dünya>.png"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from scipy.spatial import cKDTree
W, H, EN, BOY, K = 512, 1024, 16., 32., 2; R = .30; MP = EN/W/K
Y, X = np.mgrid[0:H*K, 0:W*K]; x = (X+.5)*MP; y = (Y+.5)*MP
def gur(r, sig):
    """Kesintisiz gürültü, sig metre."""
    s = max(1, int(sig/MP/6)); g = gaussian_filter(r.standard_normal((H*K//s, W*K//s)), sig/MP/s, mode="wrap"); g = (g-g.mean())/g.std()
    return g if s == 1 else np.asarray(Image.fromarray(np.pad(g, 1, mode="wrap").astype(np.float32)).resize(((W*K//s+2)*s, (H*K//s+2)*s), Image.BICUBIC))[s:-s, s:-s][:H*K, :W*K] if (W*K) % s == 0 and (H*K) % s == 0 else np.asarray(Image.fromarray(g.astype(np.float32)).resize((W*K, H*K), Image.BICUBIC))
def vor(r, n, sx=1., sy=1., bur=None):
    """Kesintisiz Voronoi: (hücre no, sınıra uzaklık m)."""
    P = r.uniform(0, 1, (n, 2))*(EN, BOY); Q = np.concatenate([P+(a*EN, b*BOY) for a in (-1, 0, 1) for b in (-1, 0, 1)]); idx = np.tile(np.arange(n), 9); q = np.stack([x, y], -1) if bur is None else np.stack([x+bur[0], y+bur[1]], -1)
    t = cKDTree(Q*(1/sx, 1/sy)); d, i = t.query(q.reshape(-1, 2)*(1/sx, 1/sy), k=2, workers=1); a, b = Q[i[:, 0]], Q[i[:, 1]]; m = (a+b)/2; v = b-a; u = np.linalg.norm(v, axis=1)+1e-9
    return idx[i[:, 0]].reshape(x.shape), (((m-q.reshape(-1, 2))*v).sum(1)/u).reshape(x.shape)
def uz(m):
    """Maske → işaretli uzaklık (m, içeride +), döşemeye uygun."""
    p = int(R/MP)+4; q = np.pad(m, p, mode="wrap"); d = (edt(q)-edt(~q))*MP; return d[p:-p, p:-p]
def ton(r, id_, n, a=.5): return .5+(r.uniform(0, 1, n)-.5)[id_]*a*2
sin = np.sin; pi2 = 2*np.pi; HIC = -np.ones_like(x)

def kar(r):          # rüzgârın taradığı sıkışmış kar + mavi buz aynaları
    i, d = vor(r, 420, 1.0, 1.9); g = gur(r, 1.1); t = ton(r, i, 420, .34)+.12*g; buz = uz((gur(r, .85)+.5*gur(r, 2.4) > 1.55)); return t, buz, uz(np.abs(sin(pi2*(y/BOY*11+x/EN*3)+1.3*gur(r, 1.6))) < .045*(1+gur(r, .8)))
def col(r):          # rüzgâr dalgası + kum yığını + taş
    i, d = vor(r, 300, 1.4, 1.0); t = ton(r, i, 300, .30)+.10*gur(r, .9); dal = sin(pi2*(y/BOY*38+x/EN*3)+3.6*gur(r, 1.3)+.7*gur(r, .35)); tas = np.zeros_like(x, bool); return t, uz(gur(r, 1.5)+.35*gur(r, .5) > 1.05), uz(dal > .86-.34*np.clip(gur(r, 1.2)-.35, -1, .5))
def orman(r):        # çiğnenmiş çamur + su birikintisi + dağılmış topaklar
    i, d = vor(r, 900); g = gur(r, .8); t = ton(r, i, 900, .36)+.16*g; su = uz(gur(r, .75)*.8+gur(r, 1.9)*.75 > 1.32); j, e = vor(r, 5200); return t, su, np.where((r.uniform(0, 1, 5200) < .13)[j] & (su < -.10), e-.030, HIC)
def cakil(r, n=9000, seyrek=.62):      # kırma taş: iri taşlar ton farkı, aralar koyu
    i, d = vor(r, n); return ton(r, i, n, .5)*.75+.125+.10*gur(r, 1.6), uz(gur(r, 1.7)+.3*gur(r, .4) > 1.0), np.where((r.uniform(0, 1, n) < seyrek)[i], .016-d, HIC)
def dag(r): return cakil(r, 5600, .55)
def maden(r): return cakil(r, 4200, .75)
def volkan(r):       # bazalt kabuk: büyük plakalar, aralarında ince çatlak
    b = (.16*gur(r, .5), .16*gur(r, .5)); i, d = vor(r, 210, bur=b); return ton(r, i, 210, .55), uz(gur(r, 1.3)+.4*gur(r, .4) > 1.15), .030-d
def kanyon(r):       # kızıl kaya tablası + toz
    b = (.22*gur(r, .7), .22*gur(r, .7)); i, d = vor(r, 95, 1.0, 1.7, bur=b); return ton(r, i, 95, .42)+.10*gur(r, .5), uz(gur(r, 1.6)+.4*gur(r, .5) > .85), np.where((r.uniform(0, 1, 95) < .8)[i], .022-d, HIC)
def yeralti(r):      # düzgün olmayan mağara döşemesi + su
    b = (.10*gur(r, .5), .10*gur(r, .5)); i, d = vor(r, 330, bur=b); su = uz(gur(r, .8)*.8+gur(r, 2.0)*.7 > 1.35); return ton(r, i, 330, .5), su, .030-d
def uzay(r):         # ince toz + küçük çarpma çukurları
    t = .5+.13*gur(r, .7)+.10*gur(r, 2.2); c = np.full(x.shape, 9.); P = r.uniform(0, 1, (34, 2))*(EN, BOY); S = .16+.62*r.uniform(0, 1, 34)**3; bi = np.zeros_like(x)
    for (a, b), s in zip(P, S): dx = np.abs(x-a); dx = np.minimum(dx, EN-dx); dy = np.abs(y-b); dy = np.minimum(dy, BOY-dy); c = np.minimum(c, np.hypot(dx, dy)-s)
    i, d = vor(r, 2600); return t, -c, np.where(np.abs(c-.045) < .035, .035-np.abs(c-.045), np.where((r.uniform(0, 1, 2600) < .05)[i], d-.05, HIC))
def derz(gx, gy, k=.020, kay=0.):
    s = np.floor(y/gy); a = np.abs(((x+kay*(s % 2)) / gx % 1)-.5)*gx; b = np.abs((y/gy % 1)-.5)*gy; return np.maximum(k-(gx/2-a), k-(gy/2-b)), (s*37+np.floor((x+kay*(s % 2))/gx)).astype(int)
def catlak(r, n, k, p): b = (.3*gur(r, .5), .3*gur(r, .5)); i, d = vor(r, n, bur=b); j, e = vor(r, 60); return np.where((gur(r, 2.0) > p), k-d, HIC)
def liman(r):        # beton rıhtım plakaları + ıslak leke
    d, i = derz(4., 4., .022); u = np.unique(i, return_inverse=True)[1].reshape(x.shape); n = u.max()+1; return ton(r, u, n, .42)+.10*gur(r, .7), uz(gur(r, 1.4)+.35*gur(r, .4) > 1.1), np.maximum(d, catlak(r, 90, .012, .9))
def sahil(r):        # açık renk kıyı taşı, üstünde rüzgârla gelen kum dilleri
    d, i = derz(2., 1.6, .016, 1.); u = np.unique(i, return_inverse=True)[1].reshape(x.shape); n = u.max()+1; return ton(r, u, n, .5), uz(gur(r, 1.6)*.9+.45*gur(r, .6) > .72), d
def sanayi(r):       # beton zemin, gömülü çelik levhalar, perçin
    d, i = derz(4., 8., .022); u = np.unique(i, return_inverse=True)[1].reshape(x.shape); n = u.max()+1; lev = HIC.copy(); per = HIC.copy()
    for a, b, w, h in ((1.0, 3.5, 1.9, 2.6), (9.4, 8.4, 2.6, 1.7), (5.2, 14.2, 2.2, 2.2), (12.6, 19.6, 1.8, 2.8), (2.6, 23.6, 2.8, 1.8), (8.2, 28.6, 2.0, 2.3)):
        q = np.minimum(np.minimum(x-a, a+w-x), np.minimum(y-b, b+h-y)); lev = np.maximum(lev, q); fx = np.abs(((x-a-.12)/((w-.24)/6)+.5) % 1-.5)*(w-.24)/6; fy = np.abs(((y-b-.12)/((h-.24)/6)+.5) % 1-.5)*(h-.24)/6
        per = np.maximum(per, np.where((q > .05) & (q < .20), .030-np.hypot(fx, fy), HIC)); per = np.maximum(per, .014-np.abs(q))
    return ton(r, u, n, .36)+.12*gur(r, .6), lev, np.maximum(np.where(lev > .02, HIC, np.maximum(d, catlak(r, 110, .012, .6))), per)
def asfalt(r, ek=0., cat=.9): return .5+.10*gur(r, .25)+.12*gur(r, 1.6), uz(gur(r, 1.5)+.3*gur(r, .5) > 1.9), catlak(r, 46, .020, cat)
def sehir(r):        # şehir asfaltı: katranla kapatılmış çatlaklar, yamalar
    t, g, c = asfalt(r, cat=.55); m = np.zeros_like(x, bool)
    for a, b, w, h in ((2.2, 4., 2.4, 3.4), (10.5, 12.6, 3.0, 2.0), (6.0, 22.4, 2.0, 4.6)): m |= (x > a) & (x < a+w) & (y > b) & (y < b+h)
    return t, uz(m), c
def pist(r): t, g, c = asfalt(r); return t, HIC, uz(np.abs((x-4.+.03*gur(r, .4))) < .012) if False else HIC
def otoyol(r):       # oluklu beton otoyol
    d = .016-np.abs(((y/8.) % 1)-.5)*8.; e = .012-np.abs(((x-4.) % 8.)-4.)*1.; return .5+.09*gur(r, .5)+.06*np.sign(sin(pi2*y/.25)), HIC, np.maximum(d, HIC)
def metropol(r): t, g, c = asfalt(r); return t, uz(gur(r, .9)*.8+gur(r, 2.2)*.7 > 1.15), c
def neon(r):         # altıgen paneller
    a = 2/np.sqrt(3)*1.; ny = 16; hy = BOY/ny; hx = EN/8; q = []
    P = np.array([((i+.5*(j % 2))*hx, j*hy*1.) for j in range(ny) for i in range(8)]); n = len(P); Q = np.concatenate([P+(a_*EN, b_*BOY) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)]); i = np.tile(np.arange(n), 9)
    d, k = cKDTree(Q).query(np.stack([x, y], -1).reshape(-1, 2), k=2); A, B = Q[k[:, 0]], Q[k[:, 1]]; v = B-A; u = np.linalg.norm(v, axis=1); s = (((A+B)/2-np.stack([x, y], -1).reshape(-1, 2))*v).sum(1)/u; s = s.reshape(x.shape); c = i[k[:, 0]].reshape(x.shape); return ton(r, c, n, .5), np.where((r.uniform(0, 1, n) < .10)[c], s-.16, HIC), .016-s
D = "sehir pist kar col orman sahil liman dag volkan otoyol kanyon sanayi metropol maden yeralti neon uzay".split()
def yaz(k):
    t, g, b = globals()[k](np.random.default_rng(D.index(k)+11)); kt = lambda q: q.reshape(H, K, W, K).mean((1, 3)); s = lambda d: np.clip(kt(np.clip(d, -R, R))/R*.5+.5, 0, 1)
    p = Path(__file__).resolve().parents[3]/"Assets/_Game/Resources/Yol"/f"{k}.png"; Image.fromarray((np.stack([np.clip(kt(t), 0, 1), s(g), s(b)], -1)*255+.5).astype(np.uint8)).save(p, optimize=True); return k
if __name__ == "__main__":
    with Pool(6) as p: print(*p.imap_unordered(yaz, sys.argv[1:] or D))
