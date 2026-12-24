"""Sahil binaları: renkli kıyı evleri, hasır bar, kazıklı lokanta, otel, sörf okulu, su kaydırağı … Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from deniz import *
from kis import face
B = lambda k, t, lim=7000, tough="solid": M(k, t, "bina", tough, lim)
KREM, SARI, NANE, PEMBE, GOK, BEYAZ = "#F4EAD2", "#F2C35A", "#8FCFBE", "#F2A08C", "#7FB9DA", "#F6F4EE"
def pnc(m, x, y, w=1.1, h=1.4, cer=BEYAZ, pan=TURKU, z=0, cam="#4E93B0"): m.box(w+.18, h+.18, .08, cer, x, y-.09, z); m.box(w, h, .05, cam, x, y, z+.04); m.box(.06, h, .04, cer, x, y, z+.07); pan and [m.box(w*.42, h+.06, .07, pan, x+s*(w*.74), y-.03, z+.03) for s in (-1, 1)]
def tahtali(m, w, h, y0, c, z=0, n=None): n = n or max(4, round(h/.32)); m.box(w, h, .06, c, 0, y0, z); [m.box(w, .035, .02, shade(c, .84), 0, y0+h*(i+1)/n-.02, z+.03) for i in range(n-1)]
def kirma(m, w, d, y, h, col, ov=.5, x=0, z=0):
    """Kırma çatı."""
    a, b = w/2+ov, d/2+ov; r = max(0, a-b); m.rings([[(x-a, y, z+b), (x+a, y, z+b), (x+a, y, z-b), (x-a, y, z-b)], [(x-a, y+.16, z+b), (x+a, y+.16, z+b), (x+a, y+.16, z-b), (x-a, y+.16, z-b)], [(x-r-.02, y+h, z+.02), (x+r+.02, y+h, z+.02), (x+r+.02, y+h, z-.02), (x-r-.02, y+h, z-.02)]], [BEYAZ, [col, shade(col, .92), col, shade(col, .92)]], capcol=col)
def kiyi_evleri():
    """Yan yana üç renkli kıyı evi."""
    m = B("kiyi_evleri", "Renkli kıyı evleri", 6500)
    for i, (x, c, p, k, h) in enumerate(((-5.2, PEMBE, TURKU, "#C8553A", 6.4), (0, NANE, "#F0624A", "#3E6F8A", 7.2), (5.2, SARI, LACI, "#C8553A", 6.2))):
        with m.at(x):
            m.box(5, .4, 8, CONC); m.box(4.8, h-.4, 7, c, 0, .4, -.4)
            with m.at(z=3.1): tahtali(m, 4.8, h-.4, .4, c, .02); door(m, -1.2, 1.1, 2.2, p, y=.4); pnc(m, 1.0, 1.2, 1.2, 1.3, pan=p, z=.05); [pnc(m, q, 3.9, .9, 1.3, pan=p, z=.05) for q in (-1.2, 1.2)]; m.box(4.9, .14, 1.4, BEYAZ, 0, 3.1, .7); [m.box(.12, 2.7, .12, BEYAZ, q, .4, 1.3) for q in (-2.3, 2.3)]; railing(m, -2.3, 2.3, 3.24, 1.3, .8, BEYAZ, 9, .03); m.box(1.6, .25, .8, CONC, -1.2, 0, 1.3)
            m.prism([(-2.4, h), (2.4, h), (0, h+2.0)], 7, c, "z", -3.9); [m.prism([(0, h+2.0), (0, h+2.2), (q*2.8, h-.12), (q*2.8, h-.32)], 7.8, k, "z", -4.2) for q in (-1, 1)]; m.lathe([(0, .42), (.06, .42)], BEYAZ, 0, h+.75, 3.12, 12, "z", capcol="#4E93B0")
    return m
def hasir_bar():
    m = B("hasir_bar", "Hasır çatılı bar", 4600, "break"); m.lathe([(0, 4.6), (.25, 4.6)], IS, n=16, capcol="#BE9160"); [m.tube([(3.4*math.cos(a), .25, 3.4*math.sin(a)), (3.3*math.cos(a), 3.1, 3.3*math.sin(a))], .12, KAZIK, 6) for a in [2*math.pi*i/8+.2 for i in range(8)]]; m.lathe([(0, 2.2), (1.1, 2.2), (1.1, 2.5), (1.24, 2.5), (1.24, 1.5)], [TURKU, IS2, IS, IS], 0, .25, 0, 14); hasir(m, 4.6, 3.0, 3.4, n=16)
    [m.cyl(.22, .08, MERCAN, 3.0*math.cos(a), .95, 3.0*math.sin(a), 8) or m.cyl(.05, .72, STEEL, 3.0*math.cos(a), .25, 3.0*math.sin(a), 5) for a in [math.pi*(.1+.8*i/6) for i in range(7)]]; person(m, 0, .4, .25, BEYAZ, arm=1); [m.cyl(.07, .26, c, 2.0*math.cos(a), 1.5, 2.0*math.sin(a), 6) for a, c in ((.5, MERCAN), (.8, SARI), (1.4, TURKU), (1.9, MERCAN), (2.5, SARI))]; sorf(m, 4.2, .2, 1.6, 2.4, TURKU, WHITE, -8, 30); return m
def kazikli_lokanta():
    m = B("kazikli_lokanta", "Kazık üstünde balık lokantası", 7500); iskele(m, 13, 10, 1.4, 0, 0); m.box(9, 3, 6, "#3E7F9A", 0, 1.5, -1.4)
    with m.at(z=1.6): tahtali(m, 9, 3, 1.5, "#4A8FAA", .02); door(m, 0, 1.6, 2.3, BEYAZ, y=1.5); [pnc(m, x, 2.3, 1.5, 1.4, pan=None, z=.05) for x in (-3.1, 3.1)]; awning(m, 0, 4.3, 8.6, 1.4, .8, MERCAN, WHITE, 11)
    kirma(m, 9, 6, 4.5, 2.2, "#C8553A", .7, 0, -1.4); [semsiye(m, x, 3.9, 1.15, 2.2, a, WHITE, 1.5) or m.cyl(.5, .08, IS, x, 2.2, 3.9, 10) or m.cyl(.06, .7, WHITE, x, 1.5, 3.9, 6) for x, a in ((-4.6, TURKU), (4.6, TURKU))]; [m.box(.09, .95, .09, WHITE, -6.3+1.05*i, 1.5, 4.85) for i in range(13) if i not in (6,)]; [m.box(5.2, .08, .08, WHITE, s*3.7, 2.4, 4.85) for s in (-1, 1)]
    with m.at(0, 6.3, 1.2): m.prism([(-1.5, .5), (-.9, .95), (.2, 1.1), (1.0, .6), (1.6, 1.0), (1.6, 0), (1.0, .4), (.2, -.1), (-.9, .05)], .25, MERCAN, "z", -.1, .05); m.blob(.10, WHITE, -.8, .62, .18, 0, 0)
    [m.box(1.8, .47*(3-i), .45, IS2, 0, 0, 5.2+.42*i) for i in range(3)]; simit(m, -4.1, 3.2, 1.75, .38); return m
def sahil_oteli():
    m = B("sahil_oteli", "Kıyı oteli", 14000); W, D_ = 20, 9; m.box(W, 4, D_, KREM); m.box(W-1, 15, D_-1, BEYAZ, 0, 4, -.5)
    with m.at(z=D_/2): m.box(8, 3.2, .10, "#4E93B0", 0, .1, .03); [m.box(.16, 3.3, .16, BEYAZ, -4+1.6*i, 0, .1) for i in range(6)]; m.box(9.4, .35, 3.2, TURKU, 0, 3.6, 1.5, .1); [m.cyl(.16, 3.6, BEYAZ, s*4.3, 0, 2.7, 8) for s in (-1, 1)]; [pnc(m, x, 1.0, 1.8, 1.8, pan=None) for x in (-8, -5.8, 5.8, 8)]
    with m.at(z=D_/2-1):
        for j in range(5):
            y = 4.2+3*j; c = [TURKU, MERCAN][j % 2]
            for i in range(6): x = -7.9+3.16*i; m.box(1.9, 2.1, .06, "#4E93B0", x, y+.2, .02); m.box(2.7, .16, 1.3, BEYAZ, x, y, .65); m.box(2.7, .75, .07, c, x, y+.16, 1.28)
    m.box(W, .5, D_, KREM, 0, 19, -.5); m.box(6, 3, 5, BEYAZ, -4, 19.4, -1); [m.prism([(4+3*i, 19.5), (7+3*i, 19.5), (5.5+3*i, 21.4)], .2, [MERCAN, SARI][i % 2], "z", 0) for i in range(1)]; semsiye(m, 5, 0, 1.6, 2.4, MERCAN, WHITE, 19.5); semsiye(m, 8, .5, 1.6, 2.4, TURKU, WHITE, 19.5); [palmiye(m, 5.4, x, 6.6, lean=.4) for x in (-7.6, 7.6)]; return m
def artdeco():
    m = B("artdeco_otel", "Yuvarlak köşeli kıyı oteli", 8500); W, D_, H = 12, 8, 12; r = 2.6; P = [(-W/2, -D_/2), (W/2, -D_/2)]+[(W/2-r+r*math.cos(a), D_/2-r+r*math.sin(a)) for a in [math.pi/2*i/6 for i in range(7)]]+[(-W/2+r-r*math.sin(a), D_/2-r+r*math.cos(a)) for a in [math.pi/2*i/6 for i in range(7)]]; Q = [(x, -z) for x, z in P]
    m.prism(Q, H, "#F6D8C8", "y", 0); [m.prism([(x*1.03, z*1.035) for x, z in Q], .35, c, "y", y) for y, c in ((3.4, TURKU), (6.6, BEYAZ), (9.8, BEYAZ), (12, TURKU))]; [m.prism([(x*1.006, z*1.008) for x, z in Q], 1.5, "#4E93B0", "y", y) for y in (4.4, 7.6, 10.2)]
    with m.at(z=D_/2): m.box(2.6, 17, .9, MERCAN, 0, 0, .1, .1); [m.box(.28, 16.4, .3, BEYAZ, x, .2, .6) for x in (-.7, 0, .7)]; m.box(6.4, .3, 2, TURKU, 0, 2.9, 1.0, .1); m.box(2.0, 2.5, .2, "#2E5A70", 0, .1, .55); [m.box(1.9, 1.9, .10, "#4E93B0", s*3.3, .8, .02) for s in (-1, 1)]
    m.box(.12, 3, .12, STEEL, 0, 17, 4.1); return m
def sorf_okulu():
    m = B("sorf_okulu", "Sörf okulu", 5200, "break"); m.box(8, .4, 6.6, IS); m.box(7.4, 3, 4.6, TURKU, 0, .4, -.8)
    with m.at(z=1.5): tahtali(m, 7.4, 3, .4, "#2BB3B0", .02); m.box(3.4, 2.2, .10, "#24454A", -1.4, .6, .04); m.box(3.8, .16, .5, IS, -1.4, 1.3, .3); door(m, 2.4, 1.1, 2.2, SARI, y=.4)
    m.prism([(-3.4, 3.9), (3.3, 3.2), (3.3, 3.4), (-3.4, 4.12)], 8.4, SARI, "x", -4.2); [m.box(.14, 2.9, .14, WHITE, x, .4, 2.9) for x in (-3.8, 3.8)]; [sorf(m, x, .4, 2.0, h, c, d, -7) for x, h, c, d in ((.65, 2.5, MERCAN, WHITE), (1.3, 2.3, SARI, LACI))]; [sorf(m, 4.3+.42*i, 0, 1.6-.2*i, 2.4-.1*i, c, d, -10) for i, (c, d) in enumerate(((WHITE, MERCAN), (LACI, WHITE), (MERCAN, SARI), (NANE, WHITE)))]; m.X.append(m.X[-1] @ m.at(-.0, 4.35, 1.6, rz=0).a); sorf(m, 0, 0, 0, 3.0, MERCAN, WHITE); m.X.pop(); m.box(.9, .5, .7, "#E9C46A", -3.2, .4, 2.2, .04); return m
def dondurmaci():
    m = B("dondurmaci", "Dondurmacı", 3600, "break"); m.lathe([(0, 2.5), (.3, 2.5), (.3, 2.3), (2.9, 2.3)], [CONC, BEYAZ, PEMBE], n=16); m.lathe([(1.2, 2.34), (2.2, 2.34)], "#4E93B0", n=16, capcol=PEMBE); m.lathe([(2.6, 2.9), (2.75, 3.1), (3.0, 2.7)], [BEYAZ, MERCAN], n=16, capcol=BEYAZ); m.box(2.6, .14, .7, BEYAZ, 0, 1.1, 2.35); m.lathe([(3.0, .16), (5.0, 1.25)], ["#D9A35A"], n=12, capcol="#C98A42"); [m.lathe([(3.4+.42*i, .16+.23*i), (3.46+.42*i, .20+.24*i)], "#B97A38", n=12) for i in range(1, 4)]
    [m.blob(r, c, x, y, z, .05, 2) for r, c, x, y, z in ((.85, "#F6C3CC", -.5, 5.5, .2), (.85, "#F6EFD8", .55, 5.5, .1), (.8, "#8A5A3E", 0, 6.4, 0))]; m.blob(.2, RED, .1, 7.2, .1, .02, 1); person(m, 1.6, 3.6, 0, TURKU, ry=200); return m
def cankurtaran_merkezi():
    m = B("cankurtaran_merkezi", "Cankurtaran merkezi", 5200); m.box(8, 3.4, 5, BEYAZ); m.box(4.2, 3, 4, BEYAZ, -1.6, 3.4, -.3); m.box(4.6, 1.5, 4.4, "#4E93B0", -1.6, 4.2, -.3); m.box(5.4, .3, 5.2, RED, -1.6, 6.4, -.3, .05); m.box(8.4, .3, 5.4, RED, 0, 3.3, 0, .05)
    with m.at(z=2.5): m.box(2.8, 2.7, .10, RED, 2.0, 0, .04); [m.box(2.8, .05, .04, WHITE, 2.0, .5+.5*i, .10) for i in range(5)]; door(m, -2.6, 1.1, 2.2, RED); pnc(m, -.6, 1.1, 1.1, 1.2, pan=None); simit(m, -1.6, 2.6, .12, .38)
    railing(m, .8, 4.1, 3.6, 2.5, .9, WHITE, 7, .03); lattice(m, 3.0, -1.4, 5.5, .5, WHITE, 3.6); m.box(1.2, .3, .3, "#FFB347", -1.6, 6.7, 1.4); flagpole(m, -3.6, 6.7, -1.8, 2.4, RED, 1.2, .7); return m
def su_parki():
    """Dolanan kaydıraklı su parkı kulesi."""
    m = B("su_parki", "Su kaydırağı kulesi", 9000, "topple"); H = 9; [m.box(.3, H, .3, WHITE, x, 0, z) for x in (-1.6, 1.6) for z in (-3.4, -.2)]; [m.box(3.8, .2, 3.8, TURKU, 0, y, -1.8) for y in (3, 6, 9)]; hasir(m, 2.9, 11.3, 1.9, 0, -1.8, 12); [m.box(.12, 2.4, .12, WHITE, x, 9, z) for x in (-1.6, 1.6) for z in (-3.4, -.2)]
    for i in range(6): s = 1 if i % 2 else -1; m.prism([(-3.0*s, 1.5*i), (3.0*s, 1.5*(i+1)), (3.0*s, 1.5*(i+1)+.18), (-3.0*s, 1.5*i+.18)], .9, IS, "z", -5.4+.0)
    for k, (c, r, a0, n) in enumerate(((MERCAN, 2.7, 0, 34), (SARI, 3.6, 2.6, 40))):
        P = [(r*math.cos(a0+a)*(1 if t < .8 else 1)+(2.0 if k else -2.0)*t, 9.3*(1-t)+.45, r*math.sin(a0+a)*.8+1.6+t*2.2) for t, a in [(i/n, (4.6+k)*math.pi*i/n) for i in range(n+1)]]
        for i in range(n): m.tube([P[i], P[i+1]], .42, c if (i//2) % 2 else shade(c, 1.15), 8)
    m.prism([(6.4*math.cos(a), 3.0*math.sin(a)-4.6) for a in [2*math.pi*i/20 for i in range(20)]], .5, BEYAZ, "y", 0); m.prism([(6.0*math.cos(a), 2.65*math.sin(a)-4.6) for a in [2*math.pi*i/20 for i in range(20)]], .56, DENIZ, "y", 0); [m.blob(.45, KOPUK, x, .6, 4.2, .15, 0) for x in (-2.0, -1.4, 2.2, 2.8)]; [simit(m, x, .75, z, .45) if 0 else m.tube([(x+.45*math.cos(a), .66, z+.45*math.sin(a)) for a in [2*math.pi*i/10 for i in range(10)]], .13, c, 6, closed=True) for x, z, c in ((-4.0, 4.8, MERCAN), (4.2, 5.2, SARI))]; return m
def beyaz_ev():
    m = B("beyaz_ev", "Mavi kubbeli beyaz evler", 5200); [m.box(w, h, d, BEYAZ, x, 0, z, .12) for w, h, d, x, z in ((6, 4.4, 6, -2.4, -.6), (4.6, 7, 5, 2.6, -1.2), (3.4, 2.8, 2.6, 3.0, 2.2))]; M_ = "#2466B0"
    for r, x, y, z in ((2.2, -2.4, 4.4, -.6), (1.5, 2.6, 7, -1.2)): m.lathe([(0, r+.12), (.35, r+.12)], BEYAZ, x, y, z, 16); m.lathe([(r*math.sin(a), max(.03, r*math.cos(a))) for a in [math.pi/2*i/6 for i in range(7)]], [M_, shade(M_, 1.08), M_, shade(M_, 1.08), M_, M_], x, y+.35, z, 16); m.cyl(.05, .6, SARI, x, y+r+.3, z, 5)
    with m.at(z=2.4): door(m, -3.4, 1.1, 2.2, M_); pnc(m, -1.3, 1.2, .9, 1.2, pan=M_)
    with m.at(z=1.3): pnc(m, 2.0, 4.6, .9, 1.3, pan=M_); pnc(m, 3.4, 4.6, .8, 1.3, pan=None) if 0 else None
    [m.box(1.4, .35*(i+1), .45, BEYAZ, .6, 0, 2.6-.45*i) for i in range(5)]; [m.lathe([(0, .3), (.5, .42)], "#C8703A", x, 0, 3.3, 9) or m.blob(.42, ["#D83A8A", "#F06AAC"], x, .8, 3.3, .15, 1) for x in (-4.7, -2.3)]; [m.blob(r, ["#D83A8A", "#B82A72", "#F06AAC"], x, y, 2.5, .2, 1, (1, .9, .4)) for r, x, y in ((.6, -4.6, 3.8), (.5, -3.9, 4.2), (.4, -5.0, 3.0))]; return m
def tekne_hangari():
    m = B("tekne_hangari", "Tekne hangarı", 5200); W, D_, H = 9, 8, 4.4; m.box(W, H, D_, "#C8483A", 0, 0, -.5); m.prism([(-W/2, H), (W/2, H), (0, H+2.6)], D_, "#C8483A", "z", -D_/2-.5); [m.prism([(0, H+2.6), (0, H+2.85), (q*(W/2+.5), H-.12), (q*(W/2+.5), H-.36)], D_+1, "#5A6A74", "z", -D_/2-1) for q in (-1, 1)]
    with m.at(z=D_/2-.5): tahtali(m, W, H, 0, "#C8483A", .02); m.box(5.4, 3.7, .10, "#26343A", 0, 0, .04); [m.box(.18, 3.9, .14, WHITE, s*2.8, 0, .06) for s in (-1, 1)]; m.box(5.8, .2, .14, WHITE, 0, 3.7, .06); m.lathe([(0, .6), (.06, .6)], WHITE, 0, H+.9, .02, 14, "z", capcol="#4E93B0")
    tekne(m, 4.6, 1.8, .9, WHITE, IS, TURKU, 3.6, .55, 0); [m.box(2.0, .5, .25, KAZIK, 0, 0, z) for z in (2.4, 4.8)]; [m.box(.12, .16, 9, STEEL, s*.8, .02, 4.4) for s in (-1, 1)]; simit(m, 3.7, 2.4, 3.62, .4); m.X.append(m.X[-1] @ m.at(-3.7, 1.1, 3.6, rz=40).a); m.box(.08, 2.6, .05, IS2); m.box(.26, .7, .05, IS2, 0, 2.3); m.X.pop(); return m
def fener_evi():
    m = B("fener_evi", "Fener bekçisinin evi", 4600, "topple"); m.lathe([(0, 2.2), (.8, 2.0)], CONC, 3.0, 0, 0, 14); L = [(.8+1.9*i, 1.7-.16*i) for i in range(6)]; [m.lathe([L[i], L[i+1]], LACI if i % 2 else WHITE, 3.0, 0, 0, 14) for i in range(5)]; m.lathe([(10.3, 1.0), (10.5, 1.6), (10.7, 1.6)], WHITE, 3.0, 0, 0, 14); m.lathe([(10.7, .8), (12.2, .8)], "#FFE08A", 3.0, 0, 0, 10); m.lathe([(12.2, 1.15), (12.4, 1.15), (13.4, .08)], [RED, RED], 3.0, 0, 0, 10); [m.tube([(3+1.5*math.cos(a), 10.7, 1.5*math.sin(a)), (3+1.5*math.cos(a), 11.5, 1.5*math.sin(a))], .03, DARK, 4) for a in [2*math.pi*i/12 for i in range(12)]]; m.tube([(3+1.5*math.cos(a), 11.5, 1.5*math.sin(a)) for a in [2*math.pi*i/12 for i in range(12)]], .035, DARK, 4, closed=True)
    m.box(6, 3, 5, WHITE, -2.2, 0, 0); kirma(m, 6, 5, 3, 1.8, "#C8553A", .5, -2.2)
    with m.at(-2.2, 0, 2.5): door(m, 0, 1.1, 2.2, LACI); [pnc(m, x, 1.0, 1.0, 1.2, pan=LACI) for x in (-1.9, 1.9)]
    m.box(.7, 1.6, .7, "#B8593A", -3.8, 4, -.6); return m
def lunapark():
    m = B("lunapark_salonu", "İskele eğlence salonu", 7000); m.box(12, 4.2, 8, KREM); [m.lathe([(0, 1.5), (6, 1.5)], KREM, s*5.2, 0, 3.0, 12) or m.lathe([(0, 1.9), (.3, 1.9), (2.6, .05)], [WHITE, [MERCAN if i % 2 else SARI for i in range(12)]], s*5.2, 6, 3.0, 12, capcol=MERCAN) or flagpole(m, s*5.2, 8.5, 3.0, 1.6, TURKU, .8, .5) for s in (-1, 1)]; m.lathe([(4*math.sin(a), max(.03, 4*math.cos(a))) for a in [math.pi/2*i/6 for i in range(7)]], [[TURKU if i % 2 else WHITE for i in range(16)]]*6, 0, 4.2, -.4, 16); flagpole(m, 0, 8.1, -.4, 2.0, MERCAN, 1.1, .7)
    with m.at(z=4): m.box(5.6, 3.0, .10, "#2E3C52", 0, 0, .03); [m.box(.2, 3.2, .2, WHITE, x, 0, .1) for x in (-2.8, -.95, .95, 2.8)]; m.box(6.6, 1.2, .3, MERCAN, 0, 3.2, .1, .08); [m.blob(.10, "#FFE08A", -3.1+.44*i, 4.25, .42, 0, 0) or m.blob(.10, "#FFE08A", -3.1+.44*i, 3.35, .42, 0, 0) for i in range(15)]; chev(m, 4.6, .6, 0, 3.5, .27, WHITE, 6, .03)
    return m
def tribun_sahil():
    m = B("tribun_sahil", "Yelken gölgelikli tribün", 9500, "break"); rows(m, 12, 5, .5, 2.2, .5, .9, TURKU, base=BEYAZ, seat2=MERCAN); m.box(12.4, .9, .2, LACI, 0, 0, 2.8); chev(m, 11.8, .55, 0, .18, 2.92, SARI, 12, .03); [m.tube([(x, 0, -2.8), (x, 6.6, -2.2)], .11, WHITE, 7) for x in (-6, -2, 2, 6)]; [m.cyl(.09, 4.6, WHITE, x, 0, 2.6, 6) for x in (-6, -2, 2, 6)]
    for i, c in enumerate((WHITE, MERCAN, WHITE)): x = -4+4*i; T = [(x-1.95, 6.4, -2.2), (x+1.95, 6.4, -2.2), (x+1.95, 4.6, 2.6), (x-1.95, 4.6, 2.6)]; C_ = (x, 5.0, .2); [m.rings([[(p[0], p[1]-.05, p[2]) for p in (C_, T[k], T[(k+1) % 4])][::-1], [C_, T[k], T[(k+1) % 4]][::-1]], shade(c, .94+.03*k)) for k in range(4)]
    [flagpole(m, x, 6.6, -2.2, 1.9, c, 1.0, .6) for x, c in ((-6, MERCAN), (6, SARI))]; return m
def balik_pazari():
    m = B("balik_pazari", "Balık pazarı", 6500, "break"); [m.box(.26, 4, .26, WHITE, x, 0, z) for x in (-6, -2, 2, 6) for z in (-2.6, 2.6)]
    for i in range(6): x = -5+2*i; m.prism([(-3.1, 4.0), (3.1, 4.0), (0, 5.6)], 2.0, [LACI, WHITE][i % 2], "x", x-1)
    for x, c in ((-4, TURKU), (0, MERCAN), (4, TURKU)): m.box(3.4, .9, 1.4, c, x, 0, 1.2); m.prism([(.5, .9), (1.95, .9), (1.95, 1.0), (.5, 1.3)], 3.4, "#DCEBF0", "x", x-1.7); [m.prism([(x-1.4+.56*i+q*.18, .95+.14*(i % 2)+w) for q, w in ((-1, .06), (0, .12), (1, .03), (1.5, .11), (1.5, -.03), (1, .0), (0, -.03))], .10, ["#8FA7B2", "#E0785A", "#C9D2D6"][i % 3], "z", 1.3+.2*(i % 2)) for i in range(6)]; person(m, x, .2, 0, WHITE, hat=c)
    m.box(12.4, 3.6, .2, KREM, 0, 0, -2.7); return m
def dalis():
    m = B("dalis_merkezi", "Dalış merkezi", 4800); m.box(7, 3.4, 5, LACI, 0, 0, -.4); m.box(7.4, .3, 5.6, WHITE, 0, 3.4, -.3, .05)
    with m.at(z=2.1): m.box(3.0, 2.2, .10, "#4E93B0", -1.5, .5, .03); door(m, 1.9, 1.2, 2.3, SARI); m.box(6.4, .5, .14, SARI, 0, 2.85, .06)
    m.blob(1.5, ["#C98A3A", "#B87A30"], -.6, 5.0, .2, .03, 2); m.lathe([(0, 1.3), (.35, 1.45), (.5, 1.2)], "#A56A28", -.6, 3.7, .2, 14); [m.lathe([(0, .62), (.22, .62), (.24, .5)], ["#8A5A22", "#8A5A22"], x, 5.1, z, 12, ax, capcol="#4E93B0") for x, z, ax in ((-.6, 1.5, "z"), (.75, .2, "x"))]; [m.cyl(.16, .9, c, 3.9+.42*i, 0, 1.4, 9) or m.cyl(.06, .16, STEEL, 3.9+.42*i, .9, 1.4, 6) for i, c in enumerate((SARI, SARI, "#C9CED4"))]; flagpole(m, 3.2, 3.7, -2, 2.6, RED, 1.3, .8); return m
def bungalov():
    m = B("hasir_bungalov", "Hasır çatılı bungalov", 5200, "break"); iskele(m, 7.4, 7.6, 1.2, 0, .4); m.box(5, 2.6, 4, "#D9B27A", 0, 1.3, -.8)
    with m.at(z=1.2): [m.box(.16, 2.6, .05, "#C49A60", -2.4+.3*i, 1.3, .02) for i in range(17)]; door(m, 0, 1.2, 2.1, TURKU, y=1.3); [pnc(m, x, 2.0, .8, 1.0, pan=TURKU, z=.05) for x in (-1.6, 1.6)]
    with m.at(0, 0, -.8, k=1): hasir(m, 4.3, 3.9, 3.0, n=14); 
    [m.tube([(s*2.8, 1.3, 3.0), (s*2.6, 3.9, 2.0)], .10, KAZIK, 6) for s in (-1, 1)]; sezlong(m, -2.6, 3.2, MERCAN, 0, 1.3); sezlong(m, 2.6, 3.2, SARI, 0, 1.3); [m.box(1.4, .42*(3-i), .4, IS2, 0, 0, 4.5+.38*i) for i in range(3)]; return m
def seyir_kulesi_():
    m = B("deniz_kulesi", "Panoramik deniz kulesi", 5200, "topple"); m.lathe([(0, 3.4), (.6, 3.2)], CONC, n=16); m.lathe([(.6, 1.3), (19, .8)], WHITE, n=14); [m.lathe([(y, 1.34-.027*(y-.6)), (y+.8, 1.32-.027*(y-.6))], MERCAN, n=14) for y in (4, 8, 12)]; m.lathe([(17.4, 1.2), (18.4, 3.4), (18.8, 3.6), (20.6, 3.4), (20.9, 3.7), (21.6, 2.4), (22.2, .4)], [WHITE, TURKU, "#4E93B0", WHITE, TURKU, WHITE], n=18); m.cyl(.10, 4, RED, 0, 22.2, 0, 6)
    with m.at(z=2.6): m.box(3.4, 2.8, 2.0, BEYAZ, 0, .3, 0, .06); m.box(1.6, 2.2, .06, "#4E93B0", 0, .4, 1.0); m.box(4, .25, 2.8, TURKU, 0, 3.1, .2, .05)
    return m
ALL = [kiyi_evleri, hasir_bar, kazikli_lokanta, sahil_oteli, artdeco, sorf_okulu, dondurmaci, cankurtaran_merkezi, su_parki, beyaz_ev, tekne_hangari, fener_evi, lunapark, tribun_sahil, balik_pazari, dalis, bungalov, seyir_kulesi_]
