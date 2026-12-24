"""Uzak manzara parçaları (yeni dünyalar): koru, ev, blok, rüzgâr türbini, tepe, yol, gökdelen. Az üçgenli, büyük ölçekli (metre)."""
from volkan import *
from manzaralar import dag
from arazi import arazi
C = lambda k, t, lim=9500: M(k, t, "manzara", "solid", lim)
CIMEN, ORMAN_ = ["#7A9E42", "#6A8E38", "#8AAE4E"], ["#4F7A3A", "#3C612E", "#5F8C46"]; TASG = ["#8D949A", "#767D84", "#A0A6AA"]
def koru(m, f, n, x0, x1, z0, z1, top=60, tur=("cam", "cam", "yap"), L=None, h=(11, 19), bos=None, col=(("#4F7A3A", "#3C612E", "#5F8C46"), ("#3B7048", "#2B5538", "#4A8258"))):
    """f(x,z) arazisi (yoksa düz) üstüne az üçgenli ağaçlar; bos(x,z) doğruysa atlar."""
    R = m.rnd
    for _ in range(n):
        x, z = R.uniform(x0, x1), R.uniform(z0, z1); y = f(x, z) if f else 0
        if y > top or (bos and bos(x, z)): continue
        k = R.uniform(*h); c = R.choice(col)
        if R.choice(tur) == "cam": [m.lathe([(k*a, k*.28*q), (k*b, .05)], c[i], x, max(0, y-2), z, 6) for i, (a, b, q) in enumerate(((.08, .52, 1.0), (.34, .78, .74), (.62, 1.0, .48)))]
        else: m.lathe([(0, k*.05), (k*.4, k*.04)], "#6E4E36", x, max(0, y-1), z, 5); m.blob(k*.32, list(c), x, max(0, y-1)+k*.6, z, .16, 0, (1.05, .95, 1.05))
def ev(m, x, y, z, w=12, h=8, d=9, ry=0, duv="#EFE6D4", cat_="#A5432E", isik=True):
    with m.at(x, y, z, ry=ry):
        m.box(w, h, d, duv, 0, -1, 0); m.prism([(-d*.62, h-1), (d*.62, h-1), (0, h-1+d*.46)], w*1.08, cat_, "x", -w*.54); isik and [m.box(1.6, 2.2, .3, "#FFE2A0" if (q+int(x)) % 3 == 0 else GLASSB, q*w*.28, h*.35, d/2) for q in (-1, 0, 1)]
def blok(m, x, z, w, h, d, c, cam_="#3E6E92", y=0, kat=7.0, tip=0, tepe=True):
    """Uzak gökdelen; tip 0 yatay bant, 1 dikey bant, 2 cam kule, 3 basamaklı."""
    if tip == 0: m.box(w, h, d, c, x, y, z); [m.box(w+.5, kat*.46, d+.5, cam_, x, y+kat*(i+.35), z) for i in range(int(h/kat)-1)]
    elif tip == 1: m.box(w, h, d, cam_, x, y, z); n = max(3, int(w/4.5)); [m.box(1.5, h+1, d+.8, c, x-w/2+w*i/(n-1), y, z) for i in range(n)]
    elif tip == 2: m.box(w, h, d, cam_, x, y, z, 1.2); [m.box(w+.4, .8, d+.4, c, x, y+kat*2*(i+1), z, 1.2) for i in range(int(h/kat/2)-1)]
    else: [m.box(w*k, h*b-h*a, d*k, c, x, y+h*a, z) or m.box(w*k+.4, (h*b-h*a)*.8, d*k*.6, cam_, x, y+h*a+(h*b-h*a)*.1, z) or m.box(w*k*.6, (h*b-h*a)*.8, d*k+.4, cam_, x, y+h*a+(h*b-h*a)*.1, z) for a, b, k in ((0, .5, 1), (.5, .78, .76), (.78, 1, .5))]
    if tepe: m.box(w*.4, 3, d*.4, shade(c, .8), x, y+h, z); m.rnd.random() < .4 and m.cyl(.5, h*.14, CEL, x, y+h+3, z, 5)
def turbin(m, x, z, y=0, h=62, r=30, a=0, kir="#D0382B"):
    m.lathe([(0, h*.042), (h, h*.022)], "#F1F3F4", x, y, z, 8); m.box(h*.05, h*.055, h*.15, "#E4E8EA", x, y+h-h*.02, z+h*.02, .4); m.lathe([(0, h*.028), (h*.05, .1)], "#E4E8EA", x, y+h+h*.008, z+h*.095, 8, "z")
    for i in range(3):
        t = a+2*math.pi*i/3; q = lambda u, v: (x+math.cos(t)*u-math.sin(t)*v, y+h+h*.008+math.sin(t)*u+math.cos(t)*v); m.prism([q(1, -r*.03), q(r*.25, -r*.075), q(r*.86, -r*.018), q(r, 0), q(r*.86, r*.018), q(r*.2, r*.04), q(1, r*.03)], .7, "#F6F7F8", "z", z+h*.10); m.prism([q(r*.84, -r*.026), q(r*.94, -r*.016), q(r*.94, r*.016), q(r*.84, r*.024)], .9, kir, "z", z+h*.10-.1)
def yolu(m, P, w=10, c="#565C62", kalin=2.4, kenar="#F2EFE6", kutup=True):
    """3B yol şeridi: P noktaları (x,y,z), iki kenarı korkuluk."""
    n = len(P); R = []
    for i, (x, y, z) in enumerate(P): a, b = P[max(0, i-1)], P[min(n-1, i+1)]; d = math.hypot(b[0]-a[0], b[2]-a[2]) or 1; nx, nz = -(b[2]-a[2])/d*w/2, (b[0]-a[0])/d*w/2; R.append([(x-nx, y-kalin, z-nz), (x+nx, y-kalin, z+nz), (x+nx, y, z+nz), (x-nx, y, z-nz)])
    m.rings(R, c); [m.tube([(r[k][0], r[k][1]+.9, r[k][2]) for r in R], .7, kenar, 4) for k in (2, 3)]
def ayaklar(m, P, her=2, r=2.4, c="#C6C2B8", yer=0): [m.lathe([(yer-.5, r*1.1), (y-2, r)], c, x, 0, z, 8) for x, y, z in P[::her] if y > yer+5]
def otobus_(m, x, y, z, ry=0, c="#D0382B"):
    with m.at(x, y, z, ry=ry): m.box(16, 6, 5.2, c, 0, 0, 0, .5); m.box(14.6, 2.4, 5.4, "#2B4658", 0, 3, 0)
def araba_(m, x, y, z, ry=0, c="#F2B91E"):
    with m.at(x, y, z, ry=ry): m.box(8, 2.2, 4, c, 0, .4, 0, .4); m.box(4.4, 1.6, 3.6, "#2B4658", -.4, 2.5, 0, .4)
def balonu(key, title, cols, n=16):
    m = C(key, title, 1200); L = [(4, .9), (7, 3.0), (11, 5.4), (15, 6.6), (19, 6.4), (22, 4.6), (23.6, 2.0), (24, .2)]; m.rings([[(r*math.cos(2*math.pi*i/n), y, -r*math.sin(2*math.pi*i/n)) for i in range(n)] for y, r in L], [[cols[(i//2+(j if len(cols) > 3 else 0)) % len(cols)] for i in range(n)] for j in range(len(L)-1)]); m.box(2.0, 1.5, 2.0, "#9A6A3C", 0, 0, 0, .1); m.box(2.2, .2, 2.2, "#5B3A2A", 0, 1.5, 0, .05); [m.tube([(sx*.95, 1.6, sz*.95), (sx*.7, 4.2, sz*.7)], .05, DARK, 4) for sx in (-1, 1) for sz in (-1, 1)]; m.lathe([(0, .2), (.8, .35), (1.4, .05)], "#FFB040", 0, 2.4, 0, 6); return m
def kenar(x, z, w, d): return max(0, 1-(abs(x)/w)**8)*max(0, 1-(abs(z)/d)**8)
