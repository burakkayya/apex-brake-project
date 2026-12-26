"""Araba grafikleri atlası: 2x8 kare, her kare arabanın açılmış yüzü (u: arka → ön, v: eşik → yan → üst orta çizgi). Kanal = sınıra uzaklık (keskin kenar her boyda).
python desen.py → Assets/_Game/Resources/Golge/Desen.png"""
import sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, map_coordinates
W, H, K = 512, 256, 4; YAY = 14.
y, x = np.mgrid[0:H*K, 0:W*K]; u = (x+.5)/(W*K); v = 1-(y+.5)/(H*K); z = u*5-2.5; s = v*2.4       # z metre (ileri +), s yüzey boyu metre (0 eşik … 2.25 orta)
def uz(m):
    d = edt(m)-edt(~m); d = d.reshape(H, K, W, K).mean((1, 3))/K; return np.clip(d/YAY*.5+.5, 0, 1)
E = lambda a, b, t: (t > a) & (t < b)
rng = np.random.default_rng(7)
def gur(n, sig): g = gaussian_filter(rng.standard_normal((H*K//4, W*K//4)), sig/4*K, mode="nearest"); g = (g-g.mean())/g.std(); return np.kron(g, np.ones((4, 4))) if n == 0 else map_coordinates(g, [y/4, x/4], order=1, mode="nearest")
def egik(a, b, k): return E(a, b, z-k*s)
def kesik():      # 0 fren çizgisi: yana yaslanan bıçaklar, arkaya doğru sıklaşır
    a = egik(-.15, .55, .9); b = np.zeros_like(a)
    for i in range(6): b |= egik(-.42-.30*i, -.30-.30*i-.016*i, .9)
    return a & (s > .15) & (s < 1.28), b & (s > .12) & (s < 1.12)
def kirik():      # 1 buz kırığı: arkadan öne sivrilen keskin üçgenler
    U = [(-2.5, .10, -2.5, .75, .55, .50), (-2.5, .80, -2.5, 1.12, -.2, 1.02), (-1.3, .20, -.55, .16, 1.35, .70), (-2.5, 1.20, -1.7, 1.75, .9, 1.42), (-2.5, 1.80, -2.5, 2.4, .35, 2.02), (-.9, .62, -.45, .92, .85, .98)]
    I = [(-2.5, .78, -2.5, .84, .1, .74), (-.5, .16, -.30, .16, 1.15, .52), (-2.5, 1.16, -2.0, 1.20, .3, 1.24), (-1.0, 1.72, -.8, 1.80, 1.0, 1.60)]
    def uc(T):
        a = np.array(T, float).reshape(3, 2); c = [(a[k-1][0]-a[k-2][0])*(s-a[k-2][1])-(a[k-1][1]-a[k-2][1])*(z-a[k-2][0]) for k in range(3)]; return ((c[0] > 0) & (c[1] > 0) & (c[2] > 0)) | ((c[0] < 0) & (c[1] < 0) & (c[2] < 0))
    return np.logical_or.reduce([uc(t) for t in U]), np.logical_or.reduce([uc(t) for t in I])
def tepe():      # 2 yükselti çizgileri
    g = gur(1, 34)+.55*z; f = (g*2.6) % 1; return E(.0, .17, f) & (z < 1.5), E(.0, .17, f) & ((g*2.6).astype(int) % 4 == 0) & (z < 1.7)
def erime():      # 3 öne doğru dağılan altıgen/nokta geçişi
    c = .115; r = np.round(s/(c*.866)); zz = z-(r % 2)*c/2; q = np.round(zz/c); dz, ds = zz-q*c, s-r*c*.866; d = np.maximum(np.abs(ds), np.abs(dz)*.866+np.abs(ds)*.5); k = np.clip((.75-(q*c))/2.4, 0, 1); return d < k*.62*c, (d < k*.62*c) & (((q*7+r*13) % 11) < 1.5)
def serit():      # 4 orta çift şerit + yan ok
    a = E(1.62, 1.92, s) | E(2.10, 2.4, s); b = E(1.94, 1.985, s); ok = (np.abs(s-.62)*1.1+z < .35) & (np.abs(s-.62)*1.1+z > .02) & E(.28, .96, s); return a | ok, b | ((np.abs(s-.62)*1.1+z < -.05) & (np.abs(s-.62)*1.1+z > -.14) & E(.28, .96, s))
def gunes():      # 5 ön tekerden yayılan ışınlar
    a = np.degrees(np.arctan2(s-.12, z-1.15)); f = ((a+4) % 24) < 11; r = np.hypot(z-1.15, s-.12); return f & (r > .62) & (z < 1.1), E(.55, .60, r) | (E(1.9, 1.95, r) & f)
def dalga():      # 6 deniz dalgası
    b = .62+.16*np.sin(z*2.6)+.06*np.sin(z*5.7+1); a = s < b; c = E(.05, .12, s-b-.05*np.sin(z*3)) | E(.19, .225, s-b-.09*np.sin(z*2.1+.6)); return a & (z < 1.6), c & (z < 1.75)
def devre():      # 7 ışık hatları (neon)
    m = np.zeros(z.shape, bool); n = m.copy()
    for i, (a, b, c) in enumerate([(.42, -.9, .30), (.60, .15, -.22), (.98, -.4, .24), (1.42, .3, -.28), (1.95, -.2, .16)]):
        t = np.clip((z-b)*1.6, 0, 1); L = a+c*t; m |= np.abs(s-L) < .013; n |= np.abs(s-L-.055) < .005
    return n, m
def catlak():      # 8 soğuyan lav kabuğu: arkaya ve aşağıya doğru açılan uzun çatlaklar
    P = np.column_stack([rng.uniform(-2.8, 2.8, 34), rng.uniform(-.2, 2.6, 34)]); w = .07*gur(1, 12); d = np.full(z.shape, 9.); e = d.copy()
    for a, b in P: t = np.hypot((z-a)*.62+w, s-b-w); n = t < d; e = np.where(n, d, np.minimum(e, t)); d = np.where(n, t, d)
    k = np.clip((1.1-z)*.016, 0, .034)*np.clip(1.25-s*.42, .25, 1); return (e-d < k*1.9+.006) & (z < 1.0) & (k > .003) | (s < .34+.10*gur(1, 16)) & (z < .4), (e-d < k) & (k > .004)
def blok():      # 9 kargo blokları: büyük köşeli alanlar
    a = (z < -.35) | ((z < .15) & (s > 1.35)); b = E(-.35, -.27, z) & (s < 1.35) | E(1.31, 1.35, s) & E(-.27, .15, z) | E(.15, .20, z) & (s > 1.35); t = E(-.02, .10, ((z+s*.8) % .24)) & E(.22, .40, s) & E(-.25, 1.0, z); return a | t, b
def ok():      # 10 üst üste oklar (geriye bakan)
    f = (z+np.abs(s-1.15)*.9); m = np.zeros(z.shape, bool)
    for i in range(5): m |= E(-.05-.46*i, .20-.46*i-.035*i, f)
    return m & (s > .18), E(.26, .31, f) & (s > .18)
def yarim():      # 11 çapraz iki renk + ince çizgi
    f = z-.55*s+.35; return f < 0, E(.05, .085, f) | E(.13, .145, f)
def girdap():      # 12 hız girdabı: akan ince hatlar
    g = s+.16*np.sin(z*1.7+s*2)-.10*z; f = (g*3.4) % 1; k = np.clip((1.3-z)*.10, 0, .30); return f < k, (f < k*.35) & (((g*3.4).astype(int) % 3) == 1)
def yildiz():      # 13 gece göğü: kuşak ve noktalar
    m = np.zeros(z.shape, bool); n = m.copy()
    for a, b, c in np.column_stack([rng.uniform(-2.3, 1.7, 120), rng.uniform(.1, 2.35, 120), rng.random(120)**3*.028+.007]): (n if c > .017 else m)[(np.abs(z-a)+np.abs(s-b) < c)] = True
    f = s-.72-.20*z; return m | E(-.02, .10, f), n | E(.13, .15, f)
def dis():      # 14 dişli kenar: testere bölme
    t = (z % .30)/.30; b = .74+.12*np.where(t < .5, t*2, 2-t*2)+.05*z; return s < b-.02, E(.02, .055, s-b)
def tek():      # 15 tek kalın çizgi: burundan omuza, omuzdan kuyruğa
    c = np.interp(z, [-2.3, -1.0, .6, 1.7, 2.3], [1.02, .98, .78, 1.55, 1.9]); return np.abs(s-c) < np.interp(z, [-2.3, .6, 2.3], [.20, .055, .11]), np.abs(s-c-np.interp(z, [-2.3, .6, 2.3], [.255, .10, .16])) < .018
HEPSI = [kesik, kirik, tepe, erime, serit, gunes, dalga, devre, catlak, blok, ok, yarim, girdap, yildiz, dis, tek]
if __name__ == "__main__":
    A = np.zeros((H*8, W*2, 3), np.uint8); G = np.zeros((H*8, W*2, 3), np.uint8)
    for i, f in enumerate(HEPSI):
        a, b = f(); a, b = uz(a), uz(b); r, c = i//2, i % 2; q = np.stack([a, b, a*0], -1); A[r*H:(r+1)*H, c*W:(c+1)*W] = np.round(q*255); o = np.where(b[..., None] > .5, [240, 240, 240], np.where(a[..., None] > .5, [40, 42, 48], [224, 94, 0])); G[r*H:(r+1)*H, c*W:(c+1)*W] = o
    p = Path(__file__).resolve().parents[3]/"Assets/_Game/Resources/Golge/Desen.png"; Image.fromarray(A).save(p); len(sys.argv) > 1 and Image.fromarray(G).save(sys.argv[1]); print(p)
