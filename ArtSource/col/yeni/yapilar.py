"""Çöl binaları: eski benzinlik, motel, kerpiç evler, kervansaray, pazar, gözlemevi, ralli kampı … Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from kum import *
B = lambda k, t, lim=7000, tough="solid": M(k, t, "bina", tough, lim)
def sac(m, w, d, y0, y1, z, col="#B5532E", x=0, n=None):
    """Eğimli oluklu sac çatı (öne alçalır)."""
    m.prism([(z-d/2, y1), (z+d/2, y0), (z+d/2, y0+.10), (z-d/2, y1+.10)], w, col, "x", x-w/2); n = n or int(w/.55); [m.prism([(z-d/2, y1+.10), (z+d/2, y0+.10), (z+d/2, y0+.16), (z-d/2, y1+.16)], .10, shade(col, .82), "x", x-w/2+w*(i+.5)/n-.05) for i in range(n)]
def tabela(m, x, y, z, w, h, col, k2=WHITE, dir=1): m.box(w, h, .22, col, x, y, z, .05); m.box(w-.24, h-.24, .05, k2, x, y+.12, z+.11); chev(m, w*.62, h*.42, x, y+h*.29, z+.15, col, 3, .03, dir)
def benzinlik():
    m = B("benzinlik", "Eski benzinlik", 9000); W = 8; m.box(16, .16, 10, "#B9A98C", 0, 0, 2); m.box(W, 3.6, 5, "#E9DCC0", -2.6, .16, -.6); m.box(W+.02, .8, 5.02, TURK, -2.6, .16, -.6); parapet(m, W+.2, 5.2, 3.76, "#E9DCC0", .7, .25, "#C8332B", -2.6, -.6)
    with m.at(-2.6, .16, 1.92): m.box(4.2, 1.9, .10, GLASSB, 1.2, .8, 0); [m.box(.10, 1.9, .18, WHITE, -.9+1.4*i, .8, .04) for i in range(4)]; [m.box(4.3, .10, .18, WHITE, 1.2, y, .04) for y in (.74, 2.7)]; door(m, -2.4, 1.1, 2.3, "#C8332B"); awning(m, .2, 3.4, 7.4, 1.0, .4, RED, WHITE)
    m.box(3.4, .3, .5, "#C8332B", -2.6, 4.6, 1.8, .05); chev(m, 3.0, .7, -2.6, 4.95, 1.8, "#F2B91E", 4, .14)
    m.box(4.2, 3.2, 5, "#CDB98F", 3.6, .16, -.6); m.box(3.2, 2.6, .12, "#6D7278", 3.6, .16, 1.95); [m.box(3.2, .05, .05, "#555B61", 3.6, .5+.36*i, 2.03) for i in range(6)]; sac(m, 4.8, 5.8, 3.36, 3.9, -.5, x=3.6)
    m.box(8.4, .42, 4.6, "#EFE7D6", 0, 4.4, 5.2, .08); m.box(8.5, .18, 4.7, "#C8332B", 0, 4.52, 5.2, .05); [m.box(.32, 4.3, .32, WHITE, s*3.4, .1, 5.2, .04) for s in (-1, 1)]; m.box(6.0, .24, 1.3, "#D8CBB0", 0, .16, 5.2, .06)
    for x in (-1.4, 1.4): pompa(m, x, .4, 5.2, "#C8332B" if x < 0 else TURK)
    [varil(m, x, 2.6, c, .16) for x, c in ((6.2, "#2C64B8"), (6.9, "#C8332B"))]; tirewall_(m, 6.6, .16, .9); acunit(m, -4.4, 3.9, -1.4); vent(m, -1.0, 3.9, -1.6); return m
def pompa(m, x, y, z, c):
    m.box(.72, 1.45, .46, c, x, y, z, .08); m.lathe([(0, .34), (.16, .34)], WHITE, x, y+1.72, z-.08, 14, "z", capcol=WHITE); m.box(.18, .3, .16, c, x, y+1.4, z); [m.lathe([(0, .19), (.03, .18)], WHITE, x, y+1.08, z+s*.23, 12, "z", capcol=WHITE) if s > 0 else 0 for s in (1,)]; m.box(.44, .3, .03, "#22262B", x, y+.52, z+.235); m.tube([(x+.36, y+1.0, z), (x+.58, y+.7, z+.08), (x+.52, y+.25, z+.1), (x+.40, y+.62, z+.14)], .035, INKK_, 5)
INKK_ = "#17191D"
def tirewall_(m, x, y, z, n=4): [m.lathe([(0, .30), (.05, .36), (.19, .36), (.24, .30)], ["#2E3137", "#24262B", "#2E3137"], x+(.04 if i % 2 else -.03), y+.24*i, z, 12, capcol="#17191D") for i in range(n)]
def motel():
    m = B("motel", "Yol kenarı moteli", 12000); W = 18; c = "#EBC9A0"; m.box(W+1, .2, 8.4, "#B9A98C", 0, 0, .8); m.box(W, 3.0, 5.4, c, 0, .2, -.6); m.box(W+.02, .9, 5.42, "#D8704A", 0, .2, -.6); parapet(m, W+.1, 5.5, 3.2, c, .5, .25, TURK, 0, -.6); m.box(W+1, .18, 2.6, TURK, 0, 3.2, 3.2, .04); [m.box(.14, 3.0, .14, WHITE, -W/2+W*i/6, .2, 4.3) for i in range(7)]
    for i in range(6):
        x = -W/2+W*(i+.5)/6
        with m.at(x, .2, 2.1): door(m, -.75, .95, 2.1, [TURK, "#C8332B", "#E9A83A"][i % 3], glass=False); window(m, .65, .95, 1.1, 1.1, glass="#F2C46A" if i % 3 == 1 else GLASS); m.box(.5, .42, .5, [TURK, "#C8332B"][i % 2], .65, 0, .75, .05); m.box(.5, .5, .08, [TURK, "#C8332B"][i % 2], .65, .42, .52, .03)
        if i % 2: acunit(m, x, 3.4, -1.4)
    m.box(5, 2.7, 5.2, "#D8704A", -4.8, 3.3, -.7); parapet(m, 5.1, 5.3, 6.0, "#D8704A", .5, .25, WHITE, -4.8, -.7)
    with m.at(-4.8, 3.3, 1.92): [window(m, x, .8, 1.1, 1.2) for x in (-1.3, 1.3)]
    m.cyl(.22, 9.5, WHITE, 7.4, .1, 5.0, 8); m.box(4.4, 1.3, .4, TURK, 7.4, 7.0, 5.0, .1); m.box(3.3, 1.0, .4, "#C8332B", 7.4, 5.8, 5.0, .1); chev(m, 3.6, .7, 7.4, 7.3, 5.21, WHITE, 5, .05); blocks(m, 2.7, .5, 7.4, 6.05, 5.22, [WHITE, "#F2B91E"], 6, 1); ok = [(6.0, 8.5), (7.0, 8.5), (7.0, 8.3), (8.9, 9.6), (8.6, 9.9), (6.8, 8.9), (6.0, 9.3)]; m.blob(.8, YEL, 7.4, 9.7, 5.0, 0, 0); return m
def lokanta():
    """Gümüş vagon biçimli yol lokantası."""
    m = B("lokanta", "Vagon lokanta", 9000); L = 13; P = [(-2.2, .5), (2.2, .5), (2.4, 1.2), (2.3, 2.8), (1.6, 3.5), (.6, 3.8), (-.6, 3.8), (-1.6, 3.5), (-2.3, 2.8), (-2.4, 1.2)]; m.box(L+1, .5, 5.2, "#A08D70", 0, 0, 0); m.prism(P, L, "#C9D0D6", "x", -L/2, .25); [m.prism([(-2.42, y), (2.42, y), (2.42, y+.10), (-2.42, y+.10)], L-.5, "#C8332B" if i == 1 else "#A6AFB7", "x", -L/2+.25) for i, y in enumerate((.95, 1.2, 1.45))]
    with m.at(z=2.36): [m.box(1.05, .95, .08, GLASS if i % 3 else "#F2C46A", -5.4+1.35*i, 1.75, 0) or m.box(1.2, .08, .14, WHITE, -5.4+1.35*i, 2.72, .02) for i in range(9) if i != 4]; door(m, 0, 1.2, 2.3, "#C8332B", y=.5); m.box(2.4, .5, 1.2, "#A08D70", 0, 0, .7); awning(m, 0, 3.3, 11.6, 1.0, .35, RED, WHITE, flap=.18)
    m.box(6.4, .3, .5, "#C8332B", 0, 3.8, .6, .05); m.box(6.0, 1.2, .24, "#1F2A38", 0, 4.1, .6, .06); blocks(m, 5.2, .5, 0, 4.45, .74, ["#F2B91E", "#C8332B", WHITE], 9, 1); vent(m, 3.6, 3.7, -.8, .9, .25); vent(m, 4.4, 3.6, -.8, .7, .2)
    for x in (-4.6, 4.6): m.cyl(.06, .7, STEEL, x, 0, 4.4, 6); m.cyl(.6, .07, WHITE, x, .7, 4.4, 12); m.cyl(.04, 2.2, STEEL, x, 0, 4.4, 6); m.lathe([(0, 1.4), (.10, 1.35), (.6, .06)], RED if x < 0 else TURK, x, 2.1, 4.4, 8); [m.cyl(.22, .45, "#C8332B", x+s*.95, 0, 4.4, 9) for s in (-1, 1)]
    return m
def kerpic_ev():
    m = B("kerpic_ev", "Kerpiç ev", 6000); kerpic(m, 7.4, 3.2, 6); kerpic(m, 4.2, 2.7, 4.4, KER2, -1.4, 3.3, -.6)
    with m.at(z=3.08): kapi(m, -.4); pen(m, -2.5, 1.2); pen(m, 2.0, 1.2)
    with m.at(-1.4, 3.3, 1.68): pen(m, 0, 1.0, .9)
    [m.tube([(2.4+s*.28, .1, 4.1), (2.4+s*.28, 3.9, 3.0)], .05, AHSAP, 5) for s in (-1, 1)]; [m.box(.6, .06, .06, AHSAP, 2.4, .5+.45*i, 3.98-.13*i) for i in range(8)]; testi(m, -3.2, 3.6); testi(m, 1.0, 3.6, .22, .6, "#8E4A24"); birikinti(m, 8, 1.6, .3, 0, 3.4); return m
def kubbeli_ev():
    m = B("kubbeli_ev", "Kubbeli evler", 7000)
    for x, z, r, h, c in ((-2.8, 0, 2.3, 2.7, KIREC), (2.2, -.4, 2.7, 3.2, "#EBD3A8"), (.0, 1.6, 1.3, 2.2, KIREC)): kerpic(m, r*2, h, r*2, c, x, 0, z, dik=.22, kiris=False); kubbe(m, r*.92, x, h+.1, z, WHITE if c == KIREC else "#E2B878", k=1.1)
    with m.at(z=2.95): kapi(m, 0, 1.0, 1.9)
    with m.at(z=2.34): pen(m, -3.4, 1.2, .6, .9)
    with m.at(z=2.36): pen(m, 3.0, 1.4, .7, 1.0)
    testi(m, 1.7, 3.0); birikinti(m, 9, 2, .3, 0, 3.2); return m
def kervansaray():
    m = B("kervansaray", "Kervansaray", 14000); W = 17; c = "#D3AE78"; m.box(W, 5.4, 9, c, 0, 0, -1.2); [m.box(W+.06, .06, 9.06, shade(c, .86), 0, .9*i, -1.2) for i in range(1, 6)]; kemerli(m, W, 4.6, 7, 1.6, c, 0, 0, 3.3); m.box(W, .8, 1.6, c, 0, 4.6, 4.1); [m.box(.7, .7, .5, c, -W/2+.5+W*i/13*.96, 5.4, 4.6) for i in range(14)]
    m.box(5.4, 7.6, 2.4, "#C99C60", 0, 0, 4.2, .05); m.prism([(-1.5, 0), (1.5, 0), (1.5, 3.4), (.9, 4.6), (0, 5.3), (-.9, 4.6), (-1.5, 3.4)], .2, "#3B2A20", "z", 5.33); m.prism([(-1.9, 0), (-1.5, 0), (-1.5, 3.4), (-.9, 4.6), (0, 5.3), (.9, 4.6), (1.5, 3.4), (1.5, 0), (1.9, 0), (1.9, 3.6), (1.15, 5.0), (0, 5.9), (-1.15, 5.0), (-1.9, 3.6)], .34, TURK, "z", 5.3); blocks(m, 4.8, .5, 0, 6.5, 5.42, [TURK, KIREC, "#C8332B", KIREC], 12, 1, .06); [m.box(.6, .6, .5, "#C99C60", -2.3+.92*i, 7.6, 5.1) for i in range(6)]
    for s in (-1, 1): m.cyl(1.5, 6.6, c, s*W/2, 0, 4.0, 12, r2=1.3); kubbe(m, 1.45, s*W/2, 6.6, 4.0, TURK, k=1.2); [m.box(.3, .7, .3, "#3B2A20", s*W/2+q, 4.6, 5.3) for q in (0,)]
    kubbe(m, 2.6, 0, 5.4, -2.2, TURK); [kubbe(m, 1.3, x, 5.4, -2.2, KIREC, False) for x in (-6, -3.6, 3.6, 6)]; kilim(m, 1.8, 1.2, -4.8, 5.8, ry=0); testi(m, 3.4, 5.6, .35, 1.0); return m
def pazar():
    m = B("pazar", "Kapalı pazar", 14000); W = 14; m.box(W, 4.2, 5, KER, 0, 0, -1.6); kemerli(m, W, 3.9, 5, .7, KIREC, 0, 0, 2.0); m.box(W, .3, 2.6, KER2, 0, 3.9, 1.6); s = W/5; R = m.rnd
    for i in range(5):
        x = -W/2+s*(i+.5); c = [TURK, "#C8332B", "#E9A83A", "#2C64B8", "#8A3E6A"][i]; kubbe(m, 1.15, x, 4.2, -.4, [TURK, KIREC][i % 2], i == 2, 1.1); m.box(1.9, 2.6, .1, shade(c, .5), x, 0, .92); m.box(1.7, .8, .8, AHSAP, x, 0, 2.2); awning(m, x, 3.0, 2.3, 1.4, .5, c, KIREC, 5, .2)
        for j in range(8): m.lathe([(0, .17), (.10, .19), (.26, .02)], [AHSAP, R.choice(["#E9A83A", "#C8332B", "#8A5A2A", "#6E8F3A", "#D8562A"])], x-.6+.4*(j % 4), .8, 2.0+.38*(j//4), 7)
    [person(m, x, 3.8, 0, ry=180+a) for x, a in ((-4, 20), (1.2, -15), (4.4, 10))]; kilim(m, 1.6, 2.2, -6.4, 3.6); testi(m, 6.4, 3.4); testi(m, 6.0, 3.9, .22, .55, "#8E4A24"); return m
def tamirhane():
    m = B("tamirhane", "Çöl tamirhanesi", 9000); W = 11; c = "#8FA3A0"; m.box(W, 4.0, 7, c, 0, 0, 0); [m.box(.07, 4.0, .05, shade(c, .84), -W/2+.55*i, 0, 3.52) for i in range(1, 20)]; m.prism([(-W/2-.4, 4.0), (W/2+.4, 4.0), (0, 6.2)], 7.8, "#A34A2C", "z", -3.9); m.prism([(-W/2, 4.0), (W/2, 4.0), (0, 5.95)], .12, c, "z", 3.82)
    with m.at(z=3.52):
        for x, a in ((-2.8, 1), (2.8, 0)): m.box(3.8, 3.2, .16, "#22262B", x, 0, .0); m.box(4.1, .24, .3, YEL, x, 3.2, .05); a or [m.box(3.7, .10, .10, "#C9CED4", x, .1+.4*i, .1) for i in range(8)]
        m.lathe([(0, .7), (.1, .66)], WHITE, 0, 4.75, .32, 16, "z"); m.lathe([(0, .38), (.12, .34)], RED, 0, 4.75, .36, 12, "z")
    tirewall_(m, -5.2, 0, 4.3, 5); tirewall_(m, -4.4, 0, 4.4, 3); varil(m, 5.0, 4.2, "#2C64B8"); varil(m, 5.7, 4.4, YEL); m.box(1.3, .9, .6, "#C8332B", .1, 0, 4.0, .04); [m.box(1.2, .03, .04, STEEL, .1, .25+.25*i, 4.31) for i in range(3)]; person(m, -2.6, 4.6, 0, "#2C64B8"); return m
def su_evi():
    m = B("su_evi", "Su deposu evi", 6000); kerpic(m, 5.4, 3.0, 5, KER2); 
    with m.at(z=2.58): kapi(m, -1.0, 1.0, 2.0, "#C8332B"); pen(m, 1.3, 1.2, panjur="#C8332B")
    [m.box(.22, 4.4, .22, AHSAP, x, 3.0, z) for x in (-1.5, 1.5) for z in (-1.5, 1.5)]; [m.tube([(-1.5*s, 3.3, z), (1.5*s, 7.0, z)], .06, AHSAP, 4) for s in (-1, 1) for z in (-1.5, 1.5)]; m.box(3.8, .2, 3.8, AHSAP, 0, 7.3, 0); m.cyl(1.75, 2.8, "#A5662F", 0, 7.5, 0, 14); [m.cyl(1.80, .12, DARK, 0, y, 0, 14) for y in (8.0, 9.0, 9.9)]; m.lathe([(0, 2.0), (1.2, .1)], "#B5532E", 0, 10.3, 0, 14); m.cyl(.08, 7.3, STEEL, 1.9, .1, 1.9, 6); return m
def telsiz_evi():
    m = B("telsiz_evi", "Telsiz istasyonu", 7000); m.box(7, 3.2, 5, "#E9E2D0", 0, .3, 0); m.box(7.6, .3, 5.6, CONC, 0, 0, 0); parapet(m, 7.1, 5.1, 3.5, "#E9E2D0", .5, .22, "#D8562A")
    with m.at(z=2.52, y=.3): door(m, -2.2, 1.1, 2.2, "#D8562A"); [window(m, x, 1.0, 1.5, 1.2) for x in (.2, 2.3)]
    lattice(m, 2.0, -1.0, 13, 1.0, "#C8332B", 3.6, .06, 10); [m.box(1.12, 1.2, 1.12, WHITE, 2.0, 3.6+y, -1.0) if 0 else 0 for y in ()]; dish(m, -1.6, 3.7, -.6, 1.1, 20); dish(m, 2.0, 12.2, -.4, .7, 0); m.blob(.16, RED, 2.0, 16.7, -1.0, 0, 0); solar(m, -.4, 3.65, -1.4, 2); return m
def gozlemevi_col():
    m = B("gozlemevi_col", "Çöl gözlemevi", 8000); kerpic(m, 11, 3.0, 7, "#E6D3AE", dik=.4, kiris=False); m.cyl(3.0, 2.2, WHITE, 1.6, 3.2, -.4, 18); kubbe(m, 3.1, 1.6, 5.4, -.4, "#D9DEE3", False, 1.0, 18); m.prism([(-.55, 0), (.55, 0), (.55, 3.0), (-.55, 3.0)], .3, "#22262B", "z", 0) if 0 else None
    with m.at(1.6, 5.4, -.4, rx=-38): m.box(1.1, .3, 3.3, "#22262B", 0, -.1, 1.5); m.cyl(.42, 2.6, "#C8332B", 0, .1, 1.4, 12, axis="z", capcol=GLASSB)
    with m.at(z=3.58): kapi(m, -3.4, 1.2, 2.2); [pen(m, x, 1.2, 1.0, 1.1) for x in (-1.0, 1.4, 3.8)]
    solar(m, -3.6, 3.2, -.8, 3); flagpole(m, -5.0, 3.1, 3.0, 3, TURK); return m
def tribun_col():
    m = B("tribun_col", "Gölgelikli çöl tribünü", 16000); W = 14; rows(m, W, 6, .9, 2.6, .5, .9, TURK, fill=.72, base="#C9A46A", seat2="#E8622A")
    for i in range(5): x = -W/2+W*i/4; m.tube([(x, 0, -3.4), (x, 7.2, -2.6)], .11, WHITE, 7); i < 4 and m.tube([(x+W/8, 0, 3.6), (x+W/8, 4.9, 3.4)], .09, WHITE, 7)
    for i in range(4): x0 = -W/2+W*i/4; xm = x0+W/8; x1 = x0+W/4; c = [KIREC, "#E8622A"][i % 2]; [m.rings([[(p, q-.05, r) for p, q, r in T], T], c) for T in ([(x0, 7.1, -2.6), (xm, 4.8, 3.6), (x1, 7.1, -2.6)], )]; i < 3 and m.rings([[(p, q-.05, r) for p, q, r in T] for T in ([(xm, 4.8, 3.6), (xm+W/4, 4.8, 3.6), (x1, 7.1, -2.6)],)]+[[(xm, 4.8, 3.6), (xm+W/4, 4.8, 3.6), (x1, 7.1, -2.6)]], shade(c, .9))
    m.box(W+.4, 1.0, .16, "#E8622A", 0, 0, 3.3); chev(m, W-.6, .5, 0, .25, 3.39, WHITE, 14); flagrow(m, 5, 3.4, 9, [TURK, "#E8622A", WHITE], z=-3.6); return m
def ralli_kampi():
    m = B("ralli_kampi", "Ralli kampı", 12000); cadir(m, 7, 5, 3.6, KIREC, "#E8622A", -4, 0, n=8); cadir(m, 6, 5, 3.2, KIREC, TURK, 3.6, -.2, n=7); kilim(m, 3, 2.4, -4, .4); m.box(2.2, .75, .8, "#C29A5E", 3.4, 0, .2, .02); m.box(1.0, .5, .5, "#22262B", 3.2, .75, .1, .03); m.tube([(4.6, 0, 1.6), (4.6, 5.6, 1.6)], .05, STEEL, 6); m.box(.7, .1, .1, RED, 4.6, 5.6, 1.6)
    [person(m, x, z, 0, t, ry=r, arm=a) for x, z, t, r, a in ((-3.4, 1.9, "#E8622A", 20, 0), (-4.6, 1.6, TURK, -10, 0), (2.4, 1.6, "#E8622A", 0, 1), (5.4, 1.2, WHITE, -30, 0))]; [varil(m, x, 2.9, c) for x, c in ((-7.0, "#2C64B8"), (-6.3, "#C8332B"))]; tirewall_(m, .1, 0, 1.6, 4); tirewall_(m, .2, 0, .8, 3); m.box(.9, .6, .6, "#C8332B", 6.4, 0, 2.0, .04); return m
def guvercinlik():
    """Yüksek rüzgâr kulesi olan ev."""
    m = B("ruzgar_kuleli_ev", "Rüzgâr kuleli ev", 7000); kerpic(m, 8, 4.0, 6, "#E3C08A"); kerpic(m, 2.6, 9.6, 2.6, "#D6A863", -2.0, 0, -1.2, dik=.2, kiris=False)
    for i in range(4):
        with m.at(-2.0, 0, -1.2, ry=90*i): [m.box(.34, 2.4, .10, "#4A3222", -.72+.48*k, 6.8, 1.33) for k in range(4)]; [m.cyl(.07, .5, AHSAP, -.8+.8*k, 6.2, 1.2, 5, axis="z") for k in range(3)]
    with m.at(z=3.08): kapi(m, 1.4, 1.4, 2.6); pen(m, -1.6, 1.4); pen(m, -3.0, 1.4); pen(m, 3.2, 1.6)
    m.prism([(3.0, 3.1), (5.0, 2.8), (5.0, 2.86), (3.0, 3.18)], 3.4, "#C8332B", "x", .2); [m.cyl(.06, 2.8, AHSAP, x, 0, 4.9, 6) for x in (.4, 3.4)]; kilim(m, 1.6, 1.2, 2.0, 4.0); testi(m, -.4, 3.6); return m
def gunes_santrali():
    m = B("gunes_santrali", "Güneş santrali binası", 8000); m.box(10, 3.6, 5.4, "#EFE9DC", 0, 0, -1.2, .06); m.box(10.04, .5, 5.44, "#E9A83A", 0, 2.6, -1.2); m.box(10.4, .2, 5.8, "#5B646D", 0, 3.6, -1.2)
    for i in range(4): m.prism([(-3.4+1.35*i, 3.8), (-2.4+1.35*i, 3.8), (-3.4+1.35*i, 4.5)], 9.6, "#23406E", "x", -4.8); [m.box(.05, .02, 1.2, "#8FB0D8", -4.6+1.15*k, 0, 0) for k in ()]
    with m.at(z=1.52): door(m, -3.4, 1.3, 2.3, "#23406E"); m.box(4.6, 1.3, .08, GLASSB, 1.4, 1.0, 0); [m.box(.08, 1.3, .14, WHITE, -.9+1.15*i, 1.0, .03) for i in range(5)]
    for x in (-4.2, 0, 4.2): gunes_panel(m, x, 4.0)
    return m
def gunes_panel(m, x, z, y=0, w=3.4): m.box(.14, 1.2, .14, STEEL, x, y, z); [m.box(.08, .08, 1.4, STEEL, x+s*1.0, y+1.1, z) for s in (-1, 1)]; m.prism([(z-1.0, y+1.7), (z+1.0, y+.75), (z+1.04, y+.83), (z-.96, y+1.78)], w, "#23406E", "x", x-w/2); [m.prism([(z-.95, y+1.77), (z+1.0, y+.845), (z+1.0, y+.86), (z-.95, y+1.785)], .04, "#9DB8DC", "x", x-w/2+w*k/5-.02) for k in range(1, 5)]
def harabe():
    m = B("harabe", "Sütunlu harabe", 6000); c = "#DDBE8C"; m.box(12, .5, 6, shade(c, .85), 0, 0, 0); m.box(11, .4, 5, c, 0, .5, 0); R = m.rnd
    for i, h in enumerate((5.0, 5.0, 3.0, 5.0, 1.8)): x = -4.6+2.3*i; m.box(1.2, .3, 1.2, c, x, .9, 1.5); m.lathe([(0, .46), (h*.5, .43), (h, .38)], [c, shade(c, 1.05)], x, 1.2, 1.5, 9, capcol=shade(c, .9)); h > 4 and m.box(1.1, .35, 1.1, shade(c, 1.05), x, 1.2+h, 1.5)
    m.box(3.6, .8, 1.2, c, -3.5, 6.55, 1.5, .06); m.box(10, 3.6, .8, c, 0, .9, -1.9, .05); m.prism([(-.9, .9), (.9, .9), (.9, 3.4), (0, 4.2), (-.9, 3.4)], .1, "#4A3222", "z", -1.5); [m.blob(R.uniform(.35, .7), [c, shade(c, .85)], R.uniform(-5, 5), .3, R.uniform(3.2, 4), .2, 0, flat=0) for _ in range(7)]; birikinti(m, 7, 2, .5, 3, 2.8); return m
def petrol_ofisi():
    m = B("petrol_ofisi", "Petrol sahası ofisi", 7000)
    for x, y, c in ((-3.2, 0, "#2C64B8"), (3.2, 0, "#E2A02B"), (-1.6, 2.7, WHITE)):
        m.box(6.2, 2.6, 2.6, c, x, y, 0, .04); [m.box(.08, 2.3, .06, shade(c, .82), x-2.9+.45*k, y+.15, 1.3) for k in range(14)]
        with m.at(x, y, 1.34): door(m, -1.8, .95, 2.0, WHITE if y == 0 else "#C8332B"); window(m, .2, .9, 1.2, 1.0); window(m, 1.9, .9, 1.0, 1.0)
    railing(m, 1.5, 6.3, 2.62, 1.2, 1.0, YEL, 12); [m.box(1.0, .1, .3, STEEL, 6.7, .28*i, 1.0-.28*i+.6) for i in range(10)]; lattice(m, 5.2, -.4, 6, .6, "#C8332B", 2.6, .05, 5); m.blob(.16, RED, 5.2, 8.7, -.4, 0, 0); [varil(m, x, 2.4, c) for x, c in ((-6.0, "#C8332B"), (-5.3, "#2C64B8"), (-5.6, YEL))]; acunit(m, -3.4, 5.3, 0); return m
def bekci_kulesi(): 
    m = B("seyir_kulesi", "Ahşap seyir kulesi", 5000, "topple"); [m.tube([(sx*1.9, 0, sz*1.9), (sx*1.3, 6.2, sz*1.3)], .15, AHSAP, 6) for sx in (-1, 1) for sz in (-1, 1)]
    for i in range(3):
        for k in range(4):
            with m.at(ry=90*k): q0, q1 = 1.9-.1*i*2, 1.9-.1*(i+1)*2; y = 2.0*i; m.tube([(-q0, y+.1, q0), (q1, y+2.0, q1)], .07, "#8E6A3A", 4); m.box(2*q1, .12, .12, "#8E6A3A", 0, y+1.95, q1)
    m.box(3.8, .2, 3.8, "#9A6A3C", 0, 6.2, 0); [m.cyl(.09, 2.5, AHSAP, sx*1.6, 6.4, sz*1.6, 6) for sx in (-1, 1) for sz in (-1, 1)]
    for k in range(4):
        with m.at(ry=90*k): railing(m, -1.7, 1.7, 6.4, 1.75, 1.0, AHSAP, 8, .04)
    m.lathe([(0, 3.0), (1.3, .12)], "#C79A52", 0, 8.9, 0, 4, ph=.5); [m.tube([(s*.25, 0, 2.5), (s*.25, 6.4, 1.7)], .05, AHSAP, 5) for s in (-1, 1)]; [m.box(.5, .06, .06, AHSAP, 0, .4+.45*i, 2.45-.055*i) for i in range(13)]; person(m, .4, .8, 6.4, "#E8622A", arm=1); flagpole(m, 0, 10.1, 0, 2, "#E8622A"); return m
ALL = [benzinlik, motel, lokanta, kerpic_ev, kubbeli_ev, kervansaray, pazar, tamirhane, su_evi, telsiz_evi, gozlemevi_col, tribun_col, ralli_kampi, guvercinlik, gunes_santrali, harabe, petrol_ofisi, bekci_kulesi]
