"""Volkan yapıları: jeotermal santral, gözlemevi, kaplıca, bazalt evler, kömür ocağı, kırma tesisi. Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from volkan import *
from halk import rows, flagrow
B = lambda k, t, lim=7000, tough="solid": M(k, t, "bina", tough, lim)
DUV = ("#6A6164", "#564E52", "#746A6E", "#5F5659")
def govde(m, W, L, h, y=0, x=0, z=0, yuz=(0, 1, 3)):
    m.box(W, h, L, "#5A5255", x, y, z)
    for i in yuz:
        with m.at(x=x, z=z):
            with face(m, W, L, i): stones(m, (W, L)[i % 2], h, 0, y, cols=DUV)
def cam_(m, x, y, w, h, c=BEY, n=1): m.box(w, h, .08, GLASSB, x, y, .06); [m.box(q, t, .16, c, x+dx, y+dy, .08) for q, t, dx, dy in ((w+.2, .1, 0, -.1), (w+.2, .1, 0, h), (.1, h, -w/2-.05, 0), (.1, h, w/2+.05, 0))]; [m.box(.07, h, .12, c, x-w/2+w*(i+1)/(n+1), y, .08) for i in range(n)]
def jeotermal():
    """Buhar ayırıcı tanklar, türbin binası, gümüş borular."""
    m = B("jeotermal", "Jeotermal santral", 9000); m.box(15, .25, 9, CONC); m.box(8, 5.0, 6, "#E3E6E8", -2.8, .25, -1, .06); m.box(8.04, .9, 6.04, KOR, -2.8, 3.6, -1); m.prism([(-4.3, 5.25), (2.3, 5.25), (2.3, 5.6), (-1, 6.5), (-4.3, 5.6)], 8.4, "#4A5560", "x", -7.0)
    with m.at(-2.8, .25, 2.03): m.box(2.6, 3.0, .1, INK, -2.0, 0, 0); [m.box(2.6, .05, .06, CEL, -2.0, .4+.42*i, .06) for i in range(6)]; [cam_(m, x, 1.4, 1.2, 1.2) for x in (.9, 2.7)]
    for i, x in enumerate((3.4, 6.0)): m.lathe([(0, .9), (.5, 1.05), (4.4, 1.05), (5.0, .8), (5.4, .2)], ["#C9CED4", "#E3E6E8", "#D5D9DD", "#C9CED4"], x, .8, -1.6, 14); [m.box(.16, .8, .16, CEL, x+dx, .1, -1.6+dz) for dx in (-.7, .7) for dz in (-.7, .7)]; m.lathe([(2.2, 1.08), (2.7, 1.08)], TURK if i else SAR, x, .8, -1.6, 14)
    boru(m, [(6.0, 1.4, .8), (3.4, 1.4, .8), (3.4, 1.4, 3.4), (-7, 1.4, 3.4)], .28); boru(m, [(3.4, 6.2, -1.6), (1.0, 6.2, -1.6)], .24, ayak=False); m.cyl(.42, 3.0, CEL, -5.2, 5.6, -2.4, 10); buhar(m, -5.2, 8.6, -2.4, .9, 5); m.cyl(.42, 2.6, CEL, -3.4, 5.6, -2.4, 10); buhar(m, -3.4, 8.2, -2.4, .7, 4); return m
def gozlemevi():
    """Yanardağı izleyen istasyon: camlı kule, çanak antenler, sismik direk."""
    m = B("yanardag_gozlemevi", "Yanardağ gözlem istasyonu", 8000); govde(m, 9, 6, 2.6); m.box(9.4, .3, 6.4, "#4A5560", 0, 2.6, 0, .04); m.box(6, 2.8, 5, BEY, -1.2, 2.9, -.2, .05); m.box(6.04, .5, 5.04, KIR, -1.2, 5.0, -.2)
    with m.at(z=3.02): door(m, -3.0, 1.1, 2.1, KIR); [cam_(m, x, .8, 1.4, 1.2) for x in (-.6, 1.6, 3.4)]
    with m.at(-1.2, 0, 2.32): m.box(5.2, 1.3, .1, GLASSB, 0, 3.5, 0); [m.box(.09, 1.4, .16, INK, -2.6+1.3*i, 3.45, .04) for i in range(5)]
    m.box(6.5, .25, 5.5, "#4A5560", -1.2, 5.7, -.2, .04); m.lathe([(0, 1.0), (4.6, 1.0)], [BEY], 3.2, 2.9, -.8, 10); m.lathe([(0, 1.1), (1.3, 1.6)], [GLASSB], 3.2, 7.2, -.8, 10); m.lathe([(0, 1.8), (.3, 1.75), (1.0, .2)], KIR, 3.2, 8.5, -.8, 10); m.cyl(.05, 2.2, CEL, 3.2, 9.4, -.8, 5); m.blob(.14, LAV[1], 3.2, 11.7, -.8, 0, 0); dish(m, -2.8, 5.95, -.8, 1.2, 20); dish(m, .6, 5.95, .2, .8, -30); lattice(m, -5.8, 0, 7, .7, KIR); m.blob(.14, LAV[1], -5.8, 7.2, 0, 0, 0); return m
def bazalt_ev():
    m = B("bazalt_ev", "Bazalt taş ev", 7600); W, L = 8, 6.4; govde(m, W, L, 3.0); cati(m, W, L, 3.0, 2.3, KIR, "#EDE3D2", .7, .6, sirt="x")
    with m.at(z=L/2): door(m, 0, 1.2, 2.2, TURK); [cam_(m, x, .9, 1.2, 1.2) for x in (-2.5, 2.5)]; [m.box(1.5, .2*(2-i), .4, CONC, 0, 0, .3+.4*i) for i in range(2)]; [m.box(1.4, .25, .3, "#8A5A34", x, .5, .2) for x in (-2.5, 2.5)]; [m.blob(.14, [TURK, SAR][i % 2], x-.5+.25*i, .82, .24, .1, 0) for x in (-2.5, 2.5) for i in range(5)]
    m.box(.9, 2.6, .9, DUV[1], 2.4, 3.6, -1.0, .04); m.box(1.1, .2, 1.1, DUV[2], 2.4, 6.2, -1.0); buhar(m, 2.4, 6.5, -1.0, .45, 4); [tas(m, .5, x, 4.0) for x in (-4.4, 4.6)]; return m
def kaplica():
    """Turkuaz sıcak su havuzu ve ahşap kaplıca evi."""
    m = B("kaplica", "Kaplıca", 9000); W = 9; m.box(13, .3, 5.0, DUV[0], 0, 0, 3.2, .05); m.box(11, .12, 3.4, "#3FD0CE", 0, .24, 3.3); [tas(m, m.rnd.uniform(.4, .7), 6.2*math.cos(a), 3.2+2.4*math.sin(a), c=KULR) for a in [2*math.pi*i/14 for i in range(14)]]; m.box(W, 3.0, 4.4, "#8A5A34", 0, 0, -2.4); [m.box(W+.04, .06, 4.44, "#6E4528", 0, .4+.42*i, -2.4) for i in range(6)]; m.prism([(-5.2, 3.6), (1.2, 2.9), (1.2, 3.12), (-5.2, 3.85)], W+1.2, "#4A5560", "x", -(W+1.2)/2)
    with m.at(z=-.18): m.box(5.4, 2.1, .1, GLASSB, 1.2, .3, 0); [m.box(.12, 2.2, .18, "#EDE3D2", -1.5+1.35*i, .28, .04) for i in range(5)]; door(m, -3.2, 1.2, 2.2, TURK)
    [m.box(.18, 2.9, .18, "#6E4528", x, 0, .95) for x in (-4.4, 0, 4.4)]; [buhar(m, x, .3, z, .5, 4) for x, z in ((-3.6, 3.6), (.6, 2.6), (3.8, 3.8))]
    for x, z, c in ((-1.8, 3.4, KIR), (2.2, 4.0, TURK), (2.9, 2.6, SAR)): m.blob(.2, "#D9A07A", x, .62, z, 0, 1); m.lathe([(.28, .34), (.44, .24)], "#D9A07A", x, 0, z, 8); m.lathe([(.76, .2), (.84, .12)], c, x, 0, z, 8)
    return m
def lav_garaji():
    m = B("lav_garaji", "Pist kenarı garaj", 8000); W, L = 10, 6.5; m.box(W, 4.2, L, "#D9D4CC", 0, 0, 0, .05); m.box(W+.06, .9, L+.06, KIR, 0, 3.3, 0); m.box(W+.4, .3, L+.4, INK, 0, 4.2, 0, .04)
    with m.at(z=L/2):
        for x, ac in ((-2.9, 1), (.9, 0)): m.box(3.2, 3.0, .08, "#24272C" if ac else CEL, x, 0, .02); [m.box(3.2, .05, .06, "#6D7278", x, (2.4 if ac else .3)+.33*i, .08) for i in range(2 if ac else 8)]; [m.box(.2, 3.1, .22, SAR, x+s*1.7, 0, .06) for s in (-1, 1)]; m.box(3.6, .2, .22, SAR, x, 3.0, .06)
        door(m, 3.9, 1.0, 2.2, TURK); chev(m, 8.6, .5, 0, 3.5, .06, SAR, 9, .03)
    tw = [(x, z) for x in (3.4, 4.2) for z in (4.2, 5.0)]; [m.lathe([(0, .34), (.05, .4), (.2, .4), (.25, .34)], [INK, "#2E3137", INK], x, .25*k, z, 11, capcol="#24262B") for x, z in tw for k in range(3)]; varil(m, -5.6, 2.6, KIR); varil(m, -5.6, 3.3, SAR); acunit(m, -2, 4.5, -1); vent(m, 1.4, 4.5, -.6); flagpole(m, 4.4, 4.5, -2, 3.2, KOR); return m
def tribun():
    m = B("tribun_volkan", "Bazalt tribün", 16000); W = 14; govde(m, W, 1.0, 1.1, 0, 0, 2.9, (0,)); rows(m, W, 6, 1.1, 2.4, .5, .9, KOR, fill=.72, base="#8D8588", seat2=INK); [m.box(.3, 7.4, .3, INK, x, 0, -3.2) for x in (-6.8, -2.3, 2.3, 6.8)]; m.prism([(-3.8, 7.3), (3.0, 6.3), (3.0, 6.55), (-3.8, 7.6)], W+1, KIR, "x", -(W+1)/2); [m.prism([(-3.8, 7.6), (3.0, 6.55), (3.0, 6.62), (-3.8, 7.68)], 1.0, SAR, "x", -6.6+3.05*i) for i in range(5)]; m.box(W+.2, .16, .2, SAR, 0, 1.1, 3.4); flagrow(m, 5, 3.4, 9.2, [KOR, SAR, BEY], z=-3.6); return m
def muze():
    """Koni biçimli yanardağ müzesi; tepesinden ışık çıkar."""
    m = B("volkan_muzesi", "Yanardağ müzesi", 7000); m.lathe([(0, 6.2), (.5, 6.2), (.5, 5.6), (3.4, 4.0), (6.4, 2.2), (7.4, 1.9)], [CONC, CONC, BAZ[0], BAZ[1], BAZ[3]], 0, 0, -.5, 12, capcol=LAV[1]); [m.tube([(1.86*math.cos(a), 7.4, -.5+1.86*math.sin(a)), (2.3*math.cos(a), 6.4, -.5+2.3*math.sin(a)), (4.1*math.cos(a+.1), 3.4, -.5+4.1*math.sin(a+.1)), (5.1*math.cos(a), 1.6, -.5+5.1*math.sin(a))], [.22, .2, .16, .06], LAV[1], 5) for a in (.5, 1.25, 2.1, 2.75, 4.0, 5.4)]
    m.prism([(-3.2, 0), (3.2, 0), (2.4, 3.2), (-2.4, 3.2)], 2.6, BEY, "z", 3.4); m.prism([(-2.7, .1), (2.7, .1), (2.1, 2.8), (-2.1, 2.8)], .1, GLASSB, "z", 5.98); [m.box(.1, 2.7, .16, INK, x, .1, 6.02) for x in (-1.3, 0, 1.3)]; m.box(6.0, .3, 3.2, KIR, 0, 3.2, 4.8, .04); [m.box(5.4+1.0*i, .16*(3-i), .5, CONC, 0, 0, 6.3+.5*i) for i in range(3)]; [flagpole(m, s*5.6, 0, 5.4, 4.4, c) for s, c in ((-1, KOR), (1, TURK))]; return m
def ocak_kulesi():
    """Kömür ocağı asansör kulesi ve makine evi."""
    m = B("komur_kulesi", "Kömür ocağı kulesi", 7000); m.box(6, 3.6, 5, "#8A4A34", 2.4, 0, -.6); [m.box(6.04, .1, 5.04, "#6E3828", 2.4, .7*i, -.6) for i in range(1, 5)]; m.X.append(m.X[-1] @ m.at(2.4, 3.6, -.6).a); m.prism([(-2.9, 0), (2.9, 0), (0, 1.8)], 6.6, "#4A5560", "x", -3.3); m.X.pop()
    with m.at(2.4, 0, 1.92): door(m, -1.6, 1.2, 2.3, INK); [cam_(m, x, 1.2, 1.0, 1.3) for x in (.4, 2.0)]
    [m.tube([(-3.4+sx*1.5, 0, sz*1.5), (-3.4+sx*.6, 9.0, sz*.6)], .16, KIR, 6) for sx in (-1, 1) for sz in (-1, 1)]; [m.tube([(-3.4+a*(1.5-.1*y), y, b*(1.5-.1*y)), (-3.4+c*(1.5-.1*(y+2)), y+2, d*(1.5-.1*(y+2)))], .07, KIR, 4) for y in (0, 2, 4, 6) for a, b, c, d in ((-1, 1, 1, 1), (1, 1, -1, 1), (1, -1, 1, 1), (-1, -1, -1, 1))]; m.box(2.0, .24, 2.0, INK, -3.4, 9.0, 0); m.tube([(-3.4, 9.2, .3), (1.4, 5.0, -.4)], .05, INK, 4)
    spin(m, "cark", (-3.4, 10.4, .3), (0, 0, 1), .5, lambda m: [m.tube([(-3.4+1.2*math.cos(a), 10.4+1.2*math.sin(a), .3) for a in [2*math.pi*i/14 for i in range(14)]], .10, INK, 5, closed=True)]+[m.tube([(-3.4-1.2*math.cos(a), 10.4-1.2*math.sin(a), .3), (-3.4+1.2*math.cos(a), 10.4+1.2*math.sin(a), .3)], .05, CEL, 4) for a in (0, 1.05, 2.09)]); [m.box(.2, 1.5, .2, KIR, -3.4+s*.3, 9.1, .3+.0) for s in (-1, 1)]; [m.blob(r, KOYU, x, r*.4, 3.4, .2, 0, flat=0) for x, r in ((-1.6, .8), (-.4, .6), (-2.8, .55))]; return m
def kirma():
    """Kırma tesisi: siloya çıkan bant."""
    m = B("bazalt_kirma", "Bazalt kırma tesisi", 7600); [m.box(.24, 4.2, .24, CEL, 3.2+sx*1.5, 0, sz*1.5) for sx in (-1, 1) for sz in (-1, 1)]; m.box(3.6, 3.0, 3.6, SAR, 3.2, 4.2, 0, .05); m.prism([(1.4, 7.2), (5.0, 7.2), (5.0, 7.5), (3.2, 8.4), (1.4, 7.5)], 3.8, "#4A5560", "z", -1.9); m.lathe([(0, .3), (1.6, 1.4)], CEL, 3.2, 2.6, 0, 8); m.blob(1.2, KULR, 3.2, .3, 0, .15, 1, (1.2, .8, 1.1), flat=0)
    m.prism([(-6.4, .8), (2.0, 7.0), (2.0, 7.5), (-6.4, 1.3)], 1.1, "#3A4047", "z", -.55); m.prism([(-6.4, 1.3), (2.0, 7.5), (2.0, 7.6), (-6.4, 1.4)], .8, KOYU[0], "z", -.4); [m.tube([(x, 0, z), (x, .8+(x+6.4)*.738, z)], .09, CEL, 5) for x in (-4.4, -1.6, 1.0) for z in (-.5, .5)]; [m.blob(.26, BAZ, -5.6+1.1*i, 1.75+.81*i, 0, .2, 0) for i in range(7)]; m.lathe([(0, .7), (1.2, 1.6)], KIR, -6.2, 1.2, 0, 4, ph=.5); [tas(m, r, x, z) for x, z, r in ((-7.4, 1.4, .8), (-6.2, 2.0, .6), (-5.2, 1.6, .5))]; m.box(2.2, 2.4, 2.0, BEY, -1.0, 0, 2.8, .05); m.box(2.24, .8, 2.04, GLASSB, -1.0, 1.2, 2.8); m.box(2.5, .2, 2.3, KIR, -1.0, 2.4, 2.8, .03); return m
def siginak():
    m = B("lav_siginagi", "Lav sığınağı", 5000); r = 3.4; n = 10; P = [(r*1.3*math.cos(math.pi*i/n), r*math.sin(math.pi*i/n)) for i in range(n+1)]; m.prism(P, 8, CONC, "z", -5); [m.prism([(x*1.05, y*1.05) for x, y in P], .5, CONCD, "z", z) for z in (-4.4, -2.0, .4, 2.7)]; m.prism([(x*.62, y*.74) for x, y in P], .12, KIR, "z", 3.0); m.box(.1, 2.5, .1, INK, 0, 0, 3.16); [m.box(.5, .12, .14, SAR, s*.5, 1.2, 3.16) for s in (-1, 1)]; [m.box(.5, 2.2, 2.6, CONC, s*4.9, 0, 3.6, .05) for s in (-1, 1)]; [serit(m, .52, .4, s*4.9, 1.6, 4.92) for s in (-1, 1)]; [m.box(.4, .3, .3, "#FFD27A", x, 2.75, 3.3) for x in (-1.2, 1.2)]; m.cyl(.3, 1.4, CEL, 0, 3.3, -2.6, 8, r2=.3); m.cyl(.5, .2, CEL, 0, 4.7, -2.6, 8); m.blob(1.6, KOYU, -3.6, .6, -3, .2, 1, (1.2, 1, 1.4), flat=0); m.blob(1.4, KOYU, 4.0, .6, -2.4, .2, 1, (1.2, 1, 1.4), flat=0); return m
def nobet():
    m = B("gaz_nobet_kulesi", "Gaz izleme kulesi", 4200, "topple"); [m.tube([(sx*1.6, 0, sz*1.6), (sx*1.1, 7, sz*1.1)], .13, KOR, 6) for sx in (-1, 1) for sz in (-1, 1)]; [m.tube([(a*(1.6-.07*y), y, 1.6-.07*y), (-a*(1.6-.07*(y+3)), y+3, 1.6-.07*(y+3))], .06, KOR, 4) for y in (.3, 3.4) for a in (-1, 1)]; m.box(3.2, .2, 3.2, INK, 0, 7, 0); m.box(2.6, 1.0, 2.6, BEY, 0, 7.2, 0); m.box(2.5, 1.1, 2.5, GLASSB, 0, 8.2, 0); [m.box(.14, 1.1, .14, BEY, sx*1.24, 8.2, sz*1.24) for sx in (-1, 1) for sz in (-1, 1)]; m.lathe([(0, 2.3), (.2, 2.2), (1.1, .3)], KIR, 0, 9.3, 0, 4, ph=.5); m.cyl(.05, 1.6, CEL, 0, 10.4, 0, 5); m.blob(.15, LAV[1], 0, 12.0, 0, 0, 0); [m.box(.5, .05, .06, CEL, 1.9, .4+.45*i, 0) for i in range(15)]; [m.box(.06, 7, .06, CEL, 1.9+s*.25, 0, 0) for s in (-1, 1)]; return m
def yanik_ev():
    m = B("yanik_ev", "Lavın yıktığı ev", 5200); W, L = 7, 5.4; m.box(W, .3, L, CONCD); m.box(.4, 3.2, L, "#D8CDBB", -W/2+.2, .3, 0); m.box(W, 2.4, .4, "#D8CDBB", 0, .3, -L/2+.2); m.prism([(-3.5, .3), (-1.0, .3), (-1.0, 2.3), (-1.8, 3.2), (-3.5, 3.2)], .4, "#D8CDBB", "z", L/2-.4); m.box(1.2, 4.4, 1.0, DUV[1], -2.4, .3, -1.6); [m.tube([(-3.3, 3.4, z), (1.2+z*.5, .8, z+.4)], .10, "#3A3230", 5) for z in (-1.6, 0, 1.4)]; [lavtas(m, r, x, z) for x, z, r in ((2.4, 0, 1.3), (3.6, 1.8, 1.0), (1.4, 1.9, .8), (3.8, -1.4, .9))]; akinti(m, [(2.6, -2.2), (2.2, .2), (2.8, 2.4), (1.6, 4.2)], 1.6, .4); cam_(m, 0, 0, .01, .01) if 0 else None; return m
def lokanta():
    """Kor ızgara: kırmızı tenteli yol lokantası."""
    m = B("kor_lokantasi", "Kor ızgara lokantası", 8000); W = 9; govde(m, W, 5, 1.0); m.box(W-.1, 2.4, 4.9, "#E9D9BE", 0, 1.0, 0); m.box(W+.6, .3, 5.6, INK, 0, 3.4, 0, .04); m.box(W+.7, .1, 5.7, KOR, 0, 3.52, 0)
    with m.at(z=2.46): m.box(4.8, 1.5, .1, GLASSB, 1.4, 1.2, 0); [m.box(.1, 1.6, .18, BEY, -1.0+1.2*i, 1.15, .04) for i in range(5)]; door(m, -2.8, 1.2, 2.3, KIR); awning(m, 1.4, 3.0, 5.4, 1.2, .5, KIR, "#F4F1E8")
    m.lathe([(0, 1.3), (.6, 1.1), (1.6, .5), (1.8, .45)], [BAZ[1], BAZ[0], BAZ[2]], 1.4, 3.7, .6, 9, capcol=LAV[1]); buhar(m, 1.4, 5.5, .6, .4, 4)
    for x in (-3.4, .2, 3.6): m.cyl(.6, .08, "#A9763F", x, .75, 5.0, 9); m.cyl(.07, .75, INK, x, 0, 5.0, 6); m.cyl(.05, 2.4, CEL, x, .8, 5.0, 5); m.lathe([(0, 1.3), (.55, .05)], [KOR, TURK, SAR][int(x+4) % 3], x, 2.9, 5.0, 8)
    return m
def sogutma():
    m = B("sogutma_kulesi", "Soğutma kulesi", 4600); m.lathe([(0, 4.4), (.6, 4.4), (3.6, 3.3), (6.6, 2.7), (8.6, 2.75), (10.2, 3.1)], [CONCD, "#D9D6CE", "#E3E0D8", KIR, "#E3E0D8"], 0, 0, 0, 16, capcol="#6D7278"); [m.box(.7, 1.3, .5, INK, 4.05*math.cos(a), .1, 4.05*math.sin(a)) for a in [2*math.pi*i/12 for i in range(12)]]; buhar(m, 0, 10.0, 0, 2.2, 4); boru(m, [(5.6, .8, 3.0), (5.6, .8, -3.6)], .32); return m
def kubbe_kamp():
    """Bilim kampı: geodezik kubbeler ve konteyner laboratuvar."""
    m = B("bilim_kampi", "Yanardağ bilim kampı", 7000)
    for x, z, r, c in ((-3.6, 0, 3.0, "#F1F0EC"), (2.2, -1.2, 2.2, KOR)):
        P = [(math.pi/2*i/4) for i in range(5)]; m.lathe([(r*math.sin(a), max(.03, r*math.cos(a))) for a in P], [c, shade(c, .9), c, shade(c, .94)], x, .1, z, 10); m.lathe([(0, r+.15), (.12, r+.15)], INK, x, 0, z, 10); m.prism([(x-.6, 0), (x+.6, 0), (x+.6, 1.6), (x, 2.0), (x-.6, 1.6)], .7, INK, "z", z+r*.82); m.box(.9, 1.0, .06, GLASSB, x+0, .5, z+r*.82+.72)
    m.box(4.4, 2.5, 2.4, TURK, 5.2, .1, 1.6, .04); [m.box(.08, 2.3, .06, shade(TURK, .8), 3.3+.55*i, .2, 2.82) for i in range(8)]; m.box(1.6, .9, .1, GLASSB, 5.8, 1.1, 2.84); dish(m, 5.0, 2.65, 1.4, .8, 25); solar(m, -.2, 0, 3.2, 2); person(m, .6, 2.6, 0, "#D9DDE1", hat="#D9DDE1", arm=1); person(m, 2.0, 3.0, 0, KOR, hat=SAR); m.box(.9, .7, .6, SAR, 1.3, 0, 3.4, .04); flagpole(m, -6.8, 0, 1.0, 5, KOR); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (jeotermal, gozlemevi, bazalt_ev, kaplica, lav_garaji, tribun, muze, ocak_kulesi, kirma, siginak, nobet, yanik_ev, lokanta, sogutma, kubbe_kamp)]
