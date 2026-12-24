"""Liman parçaları: konteyner, istif, kafes ayak, baba, halat, palet, varil, sac yapı, uyarı şeridi. Marka ve kurum kimliği yok."""
from deniz import *
from kis import yere
KK = ["#C8452E", "#2468A8", "#2F8F6B", "#F08A1C", "#E3E6E8", "#1F3F6A", "#F2B91E", "#7A3B3B", "#5F6E7A", "#17A2A2"]; BETON, BETON2, CELIK, PAS = "#A9A8A2", "#8C8B86", "#7C8792", "#A5532E"; SARI, INK, OR = "#F6B91A", "#17191D", "#F07A1C"
def konteyner(m, x, y, z, L=6.0, c=KK[0], ry=0, H=2.6, W=2.44, kapi=True, ayr=True):
    """Oluklu yanları, köşe takozları ve kapı kolları olan konteyner (uzunluk x)."""
    with m.at(x, y, z, ry=ry):
        m.box(L-.16, H-.16, W-.12, c, 0, .08, 0); n = max(4, round(L/.75)); d = shade(c, .84)
        if ayr: [m.box(L/n*.46, H-.42, .05, d, -L/2+L*(i+.5)/n, .21, s*(W/2-.05)) for i in range(n) for s in (-1, 1)]
        [m.box(L, .15, .15, d, 0, yy, s*(W/2-.075)) for yy in (0, H-.15) for s in (-1, 1)]; [m.box(.16, H, .16, d, sx*(L/2-.08), 0, sz*(W/2-.08)) for sx in (-1, 1) for sz in (-1, 1)]
        if kapi: [m.box(.05, H-.4, .05, "#D9DDE0", L/2, .2, zz) for zz in (-.72, -.28, .28, .72)]; m.box(.04, H-.3, .05, d, L/2-.01, .15, 0)
def istif(m, R, nx, nz, kat, L=6.0, x=0, z=0, y=0, H=2.6, W=2.44, bos=.12, cols=KK, ayr=True):
    """nx sıra (x), nz derinlik (z), kat yükseklik; üst katlar eksik olabilir."""
    for i in range(nx):
        for j in range(nz):
            for k in range(kat):
                if k and R.random() < bos*k: break
                konteyner(m, x+(i-(nx-1)/2)*(L+.18), y+k*H, z+(j-(nz-1)/2)*(W+.12), L, R.choice(cols), 0 if R.random() < .5 else 180, H, W, True, ayr and (j in (0, nz-1)))
def kafes(m, x, z, h, s=1.2, col=SARI, y=0, r=.09, n=None): lattice(m, x, z, h, s, col, y, r, n)
def baba(m, x=0, z=0, y=0, k=1, c=INK): m.lathe([(y, .34*k), (y+.10*k, .34*k), (y+.12*k, .22*k), (y+.52*k, .22*k), (y+.62*k, .36*k), (y+.78*k, .34*k)], c, x, 0, z, 10, capcol=shade(c, 1.6))
def palet(m, x=0, z=0, y=0, w=1.2, d=1.0): [m.box(w, .03, d/7, IS, x, y+.12, z-d/2+d*(i+.5)/5) for i in range(5)]; [m.box(.09, .12, d, IS2, x+q*w*.42, y, z) for q in (-1, 0, 1)]
def varil(m, x, z, c=KK[1], y=0, r=.29, h=.88): m.lathe([(y, r), (y+h*.33, r), (y+h*.36, r*1.05), (y+h*.40, r), (y+h*.63, r), (y+h*.66, r*1.05), (y+h*.70, r), (y+h, r)], c, x, 0, z, 10, capcol=shade(c, .8))
def serit(m, w, h, x, y, z, a=SARI, b=INK, n=None, d=.03):
    """Çapraz sarı siyah uyarı şeridi (z yüzünde)."""
    n = n or max(3, round(w/h/1.4)); m.box(w, h, d, a, x, y, z); e = w/n; [m.prism([(x-w/2+e*i+e*.05, y), (x-w/2+e*(i+.5), y), (x-w/2+min(w, e*(i+.95)), y+h), (x-w/2+e*(i+.45), y+h)], .012, b, "z", z+d/2) for i in range(n)]
def oluk(m, w, h, d, c, x=0, y=0, z=0, adim=.8):
    """Oluklu sac duvarlı kütle (ön ve arka yüzde dikme)."""
    m.box(w, h, d, c, x, y, z); n = max(3, round(w/adim)); [m.box(w/n*.42, h-.1, .07, shade(c, .9), x-w/2+w*(i+.5)/n, y+.05, z+s*(d/2+.01)) for i in range(n) for s in (-1, 1)]
def isci(m, x=0, z=0, y=0, ry=0, arm=0, c=OR): person(m, x, z, y, c, ry=ry, hat=SARI, arm=arm); m.box(.46, .06, .30, "#F4F6F0", x, y+1.06, z)
def yatay(m, a, b, r=.06, c=CELIK, n=5): m.tube([a, b], r, c, n)
def yuk(m, x, y, z, w=1.1, h=.9, d=.9, c="#C49A60"): m.box(w, h, d, c, x, y, z, .02); m.box(w+.02, .06, d+.02, shade(c, .8), x, y+h*.5, z); m.box(.08, h+.02, d+.02, shade(c, .8), x, y, z)
