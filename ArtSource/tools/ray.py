"""Demiryolu ve ahşap takımı: ray, vagon, lokomotif, kereste köprü, dekovil, ahşap ev parçaları (Kanyon, Maden, Yeraltı). Yazı ve marka yok."""
from volkan import *
AHS = ["#9A6A3C", "#8A5A34", "#A8784A"]; KOYUA = "#6E4528"; RAY = "#5B636B"; TK = "#17A2A2"; KREM = "#EFE0C2"
def rayi(m, L, x=0, z=0, y=0, ax="x", g=.72, tr="#6E4E36", bal=True):
    """L boyunda ray; ax x ya da z."""
    with m.at(x, y, z, ry=0 if ax == "x" else 90):
        bal and m.prism([(-1.7, 0), (1.7, 0), (1.25, .28), (-1.25, .28)], L, "#8F8478", "x", -L/2); n = max(2, int(L/.8)); [m.box(.24, .12, 2.3, tr, -L/2+L*(i+.5)/n, .26 if bal else 0, 0) for i in range(n)]; [m.box(L, .15, .09, RAY, 0, .37 if bal else .11, s*g) for s in (-1, 1)]
def teker(m, x, y, r=.4, g=.72, c="#4A5058", n=11): [m.lathe([(s*g-.06, r), (s*g+.06, r)], c, x, y, 0, n, "x" if 0 else "z", capcol=CEL) for s in (-1, 1)]
def boji(m, x, y, r=.38, d=.62): [teker(m, x+s*d, y+r, r) for s in (-1, 1)]; m.box(2.0, .22, 1.1, INK, x, y+r*.9, 0, .03)
def vagon(m, tip, c, x=0, y=.5, L=7.4, k=None):
    """Yük vagonu; uzunluğu x ekseninde, y ray üstü. tip: kapali, tanker, acik, duz, silo, yolcu."""
    with m.at(x, y, 0):
        [boji(m, s*L*.33, 0) for s in (-1, 1)]; m.box(L, .24, 2.0, INK, 0, .78, 0, .03); [m.box(.5, .2, .3, CEL, s*(L/2+.2), .8, 0) for s in (-1, 1)]
        if tip == "kapali": m.box(L-.2, 2.5, 2.3, c, 0, 1.0, 0, .05); [m.box(.09, 2.4, 2.38, shade(c, .84), -L/2+.4+(L-.8)*i/9, 1.03, 0) for i in range(10)]; m.box(1.9, 2.2, 2.44, shade(c, 1.12), 0, 1.1, 0); [m.box(.08, 2.2, 2.5, shade(c, .7), sx*.95, 1.1, 0) for sx in (-1, 1)]; m.prism([(-1.25, 3.5), (1.25, 3.5), (.8, 3.75), (-.8, 3.75)], L, CEL, "x", -L/2)
        elif tip == "tanker": m.lathe([(-L/2+.2, .7), (-L/2+.5, 1.08), (L/2-.5, 1.08), (L/2-.2, .7)], [c, c, c], 0, 2.1, 0, 14, "x", capcol=c); [m.lathe([(u, 1.11), (u+.12, 1.11)], k or BEY, 0, 2.1, 0, 14, "x") for u in (-L*.3, -.06, L*.28)]; m.cyl(.4, .4, CEL, 0, 3.1, 0, 10); m.box(1.6, .06, 1.2, CEL, 0, 3.2, 0)
        elif tip == "acik":
            [m.box(L-.2, 1.3, .1, c, 0, 1.0, s*1.05) for s in (-1, 1)]; [m.box(.1, 1.3, 2.1, c, s*(L/2-.15), 1.0, 0) for s in (-1, 1)]; [m.box(.12, 1.35, 2.3, shade(c, .8), -L/2+.4+(L-.8)*i/6, 1.0, 0) if i in (0, 6) else [m.box(.12, 1.35, .1, shade(c, .8), -L/2+.4+(L-.8)*i/6, 1.0, s*1.13) for s in (-1, 1)] for i in range(7)]; R = m.rnd; [m.blob(R.uniform(.5, .7), k or KOYU, -L/2+.9+(L-1.8)*i/6, 2.1, R.uniform(-.3, .3), .2, 0, (1.2, .8, 1.3)) for i in range(7)]; m.box(L-.5, 1.0, 1.9, (k or KOYU)[0], 0, 1.05, 0)
        elif tip == "duz": [m.lathe([(-L*.44, .3), (L*.44, .3)], KABUK, 0, 1.35+.55*j, -.65+.65*i+.32*(j % 2), 8, "x", capcol=KESIT) for j in range(3) for i in range(3-j)]; [m.box(.12, 1.7, .12, INK, sx*L*.3, 1.0, s*1.05) for sx in (-1, 1) for s in (-1, 1)]
        elif tip == "silo": m.prism([(-L/2+.2, 3.4), (-L/2+.2, 2.0), (-L/4, 1.05), (0, 2.0), (L/4, 1.05), (L/2-.2, 2.0), (L/2-.2, 3.4)], 2.2, c, "z", -1.1); [m.box(.1, 1.4, 2.3, shade(c, .84), -L/2+.4+(L-.8)*i/7, 2.05, 0) for i in range(8)]; m.box(L-.2, .16, 1.6, CEL, 0, 3.4, 0)
        elif tip == "yolcu": m.box(L-.2, 2.3, 2.2, c, 0, 1.0, 0, .06); m.box(L-.16, .9, 2.24, KREM, 0, 1.95, 0); n = 6; [m.box(.7, .7, 2.28, GLASSB if i % 2 else "#FFE2A0", -L/2+.9+(L-1.8)*i/(n-1), 2.05, 0, .03) for i in range(n)]; m.prism([(-1.25, 3.3), (1.25, 3.3), (.8, 3.65), (-.8, 3.65)], L+.3, shade(c, .6), "x", -L/2-.15)
def buharli(m, c="#1F7A5C", c2="#C8281E", x=0, y=.5):
    """Kısa buharlı lokomotif (burnu +x)."""
    with m.at(x, y, 0):
        m.box(7.0, .3, 1.7, INK, 0, .8, 0); [teker(m, xx, .72, .72, .78, c2, 14) for xx in (-1.7, -.1, 1.5)]; [teker(m, xx, .38, .38, .72, c2) for xx in (2.7,)]; m.box(3.6, .12, .1, CEL, -.1, .72, .92); m.box(3.6, .12, .1, CEL, -.1, .72, -.92)
        m.lathe([(-1.2, .86), (2.9, .86), (3.1, .7)], [c, INK], 0, 2.0, 0, 14, "x", capcol=INK); [m.lathe([(u, .89), (u+.1, .89)], SAR, 0, 2.0, 0, 14, "x") for u in (-.7, .6, 1.9)]; m.lathe([(0, .2), (.7, .2), (.9, .42), (1.2, .42)], [INK, INK, c2], 2.4, 2.75, 0, 10); m.lathe([(0, .32), (.4, .3), (.6, .08)], SAR, 1.0, 2.8, 0, 10); m.lathe([(0, .26), (.35, .22), (.45, .06)], SAR, -.1, 2.82, 0, 10)
        m.box(1.9, 2.1, 2.1, c, -2.3, .95, 0, .04); [m.box(.9, .8, .06, GLASSB, -2.3, 2.1, s*1.06) for s in (-1, 1)]; m.prism([(-1.3, 3.05), (1.3, 3.05), (.9, 3.4), (-.9, 3.4)], 2.5, c2, "x", -3.5); m.prism([(3.3, .25), (4.2, .25), (3.4, 1.0), (3.3, 1.0)], 1.7, c2, "z", -.85); m.lathe([(0, .2), (.12, .18)], HEAD, 3.1, 2.65, 0, 9, "x", capcol=HEAD); m.box(.2, .5, .3, INK, 2.98, 2.3, 0)
def dizel(m, c=KOR, c2=SAR, x=0, y=.5):
    with m.at(x, y, 0): [boji(m, s*2.5, 0, .42, .7) for s in (-1, 1)]; m.box(8.2, .3, 2.1, INK, 0, .85, 0); m.box(5.0, 1.9, 1.7, c, -1.3, 1.1, 0, .06); [m.box(.05, 1.2, 1.76, shade(c, .7), -3.4+.3*i, 1.4, 0) for i in range(8)]; m.prism([(1.2, 1.1), (3.9, 1.1), (3.9, 2.2), (3.0, 3.6), (1.2, 3.6)], 2.1, c, "z", -1.05); m.prism([(3.15, 2.45), (3.72, 2.45), (3.12, 3.3)], 1.7, GLASSB, "z", -.85) if 0 else m.prism([(3.93, 2.3), (3.05, 3.62), (2.98, 3.5), (3.84, 2.2)], 1.7, GLASSB, "z", -.85); [m.box(1.1, .8, .05, GLASSB, 2.1, 2.4, s*1.06) for s in (-1, 1)]; m.box(8.0, .35, 2.14, c2, 0, 1.15, 0); m.box(2.0, .2, 1.0, INK, -1.8, 3.0, 0, .04); [m.box(.05, .3, .4, HEAD, 3.95, 1.55, s*.6) for s in (-1, 1)]; m.box(1.8, .2, 2.0, shade(c, .7), 2.0, 3.6, 0, .05)
def dekovil(m, x=0, z=0, y=0, c=PAS, yuk=None, ry=0):
    """Küçük maden arabası."""
    with m.at(x, y, z, ry=ry): [m.lathe([(s*.42-.05, .22), (s*.42+.05, .22)], INK, xx, .24, 0, 9, "z", capcol=CEL) for s in (-1, 1) for xx in (-.45, .45)]; m.box(1.5, .14, .8, INK, 0, .36, 0); m.prism([(-.65, .5), (.65, .5), (.92, 1.35), (-.92, 1.35)], 1.2, c, "z", -.6); m.box(1.94, .1, 1.32, shade(c, .75), 0, 1.3, 0); [m.box(.08, .8, 1.26, shade(c, .75), xx, .52, 0) for xx in (-.45, .45)]; R = m.rnd; [m.blob(.34, yuk or KOYU, -.5+.5*i, 1.4, .22*(-1)**i, .2, 0, (1.2, .8, 1.1)) for i in range(3)]
def iskele(m, L, H, w=2.4, n=4, c=None, x=0, z=0, y=0, t=.2):
    """Kereste ayaklı köprü (trestle), L x ekseninde."""
    c = c or AHS
    with m.at(x, y, z):
        for i in range(n+1):
            a = -L/2+L*i/n; [m.tube([(a, 0, s*(w/2+H*.16)), (a, H, s*w*.4)], t*.6, c[0], 4) for s in (-1, 1)]; k = max(1, int(H/3))
            for j in range(k): u0, u1 = H*j/k, H*(j+1)/k; q = lambda u: w/2+H*.16-(H*.16+w*.1)*u/H; m.tube([(a+.02, u0+.1, -q(u0)), (a+.02, u1-.1, q(u1))], t*.4, c[1], 4); m.tube([(a-.02, u0+.1, q(u0)), (a-.02, u1-.1, -q(u1))], t*.4, c[2], 4); m.box(t, t, q(u1)*2+.3, c[1], a, u1-t, 0)
            if i < n: [m.tube([(a, H*.15, s*(w/2+H*.13)), (a+L/n, H*.85, s*w*.43)], t*.4, c[2], 4) for s in (-1, 1)]
        m.box(L+.4, t*1.4, w, c[0], 0, H-t*.2, 0)
def cephe(m, W, H, c, y=0, z=0, dikme=None, n=None):
    """Dikey tahtalı ön yüz."""
    n = n or int(W/.42); [m.box(W/n-.03, H, .08, shade(c, [1, .92, 1.07, .97][i % 4]), -W/2+W*(i+.5)/n, y, z) for i in range(n)]
def ahsap_ev(m, W, H, D, c, cat, y=0, bel=.9, yalan=1.4):
    """Yalancı alınlıklı kasaba dükkânı."""
    m.box(W, H, D, shade(c, .9), 0, y, -D/2); cephe(m, W, H+yalan, c, y, .06); m.box(W+.3, .24, .3, cat, 0, y+H+yalan, .06, .03); m.prism([(-D-.1, y+H+.5), (0, y+H+yalan*.6), (0, y+H+yalan*.6+.15), (-D-.1, y+H+.65)], W, "#6D7278", "x", -W/2); m.prism([(.1, y+H*.80), (2.0, y+H*.66), (2.0, y+H*.70), (.1, y+H*.86)], W+.2, cat, "x", -W/2-.1); [m.box(.16, H*.67, .16, BEY, s*(W/2-.15), y, 1.85) for s in (-1, 1)]; m.box(W+.2, .2, 2.2, AHS[1], 0, y, 1.1)
