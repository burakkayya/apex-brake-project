"""Kanyon yapıları: istasyon, kasaba dükkânları, kaya evi, baraj santrali, teleferik, köprü ofisi. Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ray import *
from arazi import katman, KIZIL
from halk import rows, flagrow
B = lambda k, t, lim=7000, tough="solid": M(k, t, "bina", tough, lim)
KZ, KZD = "#C9683C", "#A04A2C"
def pn(m, x, y, w=.9, h=1.1, c=BEY, g=GLASSB, z=.12): m.box(w, h, .06, g, x, y, z); [m.box(q, t, .12, c, x+dx, y+dy, z+.02) for q, t, dx, dy in ((w+.18, .09, 0, -.09), (w+.18, .09, 0, h), (.08, h, -w/2-.04, 0), (.08, h, w/2+.04, 0), (.05, h, 0, 0))]
def istasyon():
    """Saat kuleli küçük tren istasyonu, peronda yolcu vagonu."""
    m = B("istasyon", "Kanyon tren istasyonu", 9000); m.box(17, .6, 5, CONC, 0, 0, .4); m.box(10, 3.6, 4, KREM, -1.6, .6, -.6); m.box(10.04, .8, 4.04, KZ, -1.6, .6, -.6); m.prism([(-3.1, 4.1), (2.2, 4.1), (-.5, 6.4)], 11, "#1F7A5C", "x", -7.1); m.box(3, 7.4, 3.2, KREM, 5.4, .6, -.6); m.prism([(-2.5, 8.0), (1.3, 8.0), (-.6, 10.4)], 3.6, "#1F7A5C", "x", 3.6)
    with m.at(-1.6, .6, 1.42): door(m, 0, 1.2, 2.5, "#1F7A5C"); [pn(m, x, 1.0, 1.1, 1.4, z=.05) for x in (-3.8, -2.0, 2.0, 3.8)]
    with m.at(5.4, .6, 1.02): m.lathe([(0, .85), (.1, .85)], BEY, 0, 5.7, 0, 16, "z", capcol=BEY); m.box(.08, .6, .04, INK, 0, 5.7, .11); m.box(.4, .08, .04, INK, .18, 5.68, .11); pn(m, 0, 2.6, 1.0, 1.3, z=.05); door(m, 0, 1.0, 2.1, "#1F7A5C")
    m.prism([(1.4, 3.6), (4.4, 3.2), (4.4, 3.35), (1.4, 3.8)], 11, "#1F7A5C", "x", -7.1); [m.box(.16, 2.8, .16, BEY, -6.6+3.3*i, .6, 2.7) for i in range(4)]; m.box(1.8, .1, .5, AHS[0], -5, 1.0, 2.2); flagpole(m, 7.7, .6, 1.4, 5, KOR); return m
def dukkan():
    m = B("kasaba_dukkani", "Yalancı alınlıklı kasaba dükkânı", 4200, "break"); ahsap_ev(m, 7, 3.4, 5, "#D9774A", "#1F7A5C")
    with m.at(0, .2, .06): door(m, 0, 1.2, 2.3, "#1F7A5C"); [pn(m, x, .7, 1.6, 1.4, z=.06) for x in (-2.2, 2.2)]; [pn(m, x, 3.35 if 0 else 3.4, .8, .7, z=.06) for x in (-1.6, 1.6)]
    m.box(2.8, .7, .12, SAR, 0, 3.2, 1.95, .03); chev(m, 2.2, .4, 0, 3.35, 2.02, INK, 4, .03); [varil(m, x, 1.4, "#8A5A34", .2) for x in (-3.0, 3.0)]; return m
def otel():
    m = B("kanyon_oteli", "Balkonlu kanyon oteli", 8000); ahsap_ev(m, 10, 6.6, 6, "#E0B46A", KZD, yalan=1.6); m.box(10.2, .2, 2.0, AHS[1], 0, 3.5, 1.0); m.box(10.2, .1, .1, BEY, 0, 4.5, 1.95); [m.box(.08, .9, .08, BEY, -5+.5*i, 3.65, 1.95) for i in range(21)]; [m.box(.18, 5.0, .18, BEY, x, .2, 1.85) for x in (-1.7, 1.7)]
    with m.at(0, .2, .06): door(m, 0, 1.4, 2.4, KZD); [pn(m, x, y, 1.0, 1.4, z=.06) for y in (.8, 4.0) for x in (-3.7, -2.1, 2.1, 3.7)]; pn(m, 0, 4.0, 1.0, 1.6, z=.06)
    m.box(3.6, .9, .14, KZD, 0, 7.0, .2, .03); chev(m, 3.0, .5, 0, 7.2, .3, SAR, 5, .03); return m
def kaya_evi():
    """Kaya masasına yaslanmış taş evler."""
    m = B("kaya_evleri", "Kayaya oyulmuş evler", 4200); katman(m, 8.2, 3.6, 11, 0, -2.2, 0, 16, 7, KIZIL, .84, etek=.12, jit=.10); [m.box(w, h, 3.2, c, x, 0, 1.4, .08) for x, w, h, c in ((-4.4, 4, 4.6, "#D98A52"), (0, 4.4, 6.6, "#E0A06A"), (4.4, 3.8, 3.8, "#C9683C"))]; [m.box(w+.3, .26, 3.4, "#8E3F26", x, h, 1.4) for x, w, h in ((-4.4, 4, 4.6), (0, 4.4, 6.6), (4.4, 3.8, 3.8))]
    with m.at(z=3.0): [m.box(1.0, 2.0, .06, "#4A2A20", x, 0, .02) for x in (-4.4, 0, 4.4)]; [m.box(.7, .8, .06, "#FFD27A" if i % 2 else "#4A2A20", x, y, .02) for i, (x, y) in enumerate(((-5.4, 2.8), (-3.4, 2.8), (-1.2, 2.8), (1.2, 2.8), (0, 4.8), (5.4, 2.4)))]; [m.tube([(x+.6*k, y, -.2), (x+.6*k, y, .3)], .08, KOYUA, 5) for x, y in ((-5.2, 4.1), (-1.0, 6.1)) for k in range(4)]
    m.tube([(2.0, 0, 4.0), (2.3, 6.8, 3.0)], .06, AHS[0], 4); m.tube([(2.7, 0, 4.0), (3.0, 6.8, 3.0)], .06, AHS[0], 4); [m.box(.8, .08, .1, AHS[0], 2.38+.3*i/9, .6+.65*i, 3.95-.95*(.6+.65*i)/6.8) for i in range(9)]; return m
def santral():
    m = B("baraj_santrali", "Baraj santrali", 6000); m.box(14, 5.4, 6, "#D8D3C6", 0, 0, -1, .06); m.box(14.4, .7, 6.4, KZD, 0, 5.4, -1, .06); [m.box(.6, 5.4, .5, "#C6C2B8", x, 0, 2.2, .04) for x in (-6.7, -4, -1.3, 1.3, 4, 6.7)]; [m.box(1.9, 3.4, .1, GLASSB, x, 1.2, 2.04) or [m.box(1.9, .08, .16, BEY, x, y, 2.05) for y in (2.0, 2.9, 3.8)] for x in (-5.35, -2.65, 2.65, 5.35)]; m.box(1.9, 3.2, .12, KZD, 0, 0, 2.04)
    for x in (-4.4, 0, 4.4): m.lathe([(0, 1.3), (.5, 1.3), (.7, .9)], ["#2F86C4", SAR], x, 6.1, -1, 13); m.cyl(.3, .7, CEL, x, 6.8, -1, 8)
    [m.lathe([(-4.6, .6), (-3.0, .6)], "#2F86C4", x, 1.2, 0, 10, "z", capcol=INK) for x in (-4, 0, 4)]; return m
def teleferik():
    """Kırmızı kabinli teleferik istasyonu."""
    m = B("teleferik_kanyon", "Teleferik istasyonu", 5000); m.box(9, .5, 7, CONC); m.box(7, 3.4, 5, KREM, 0, .5, -.6, .05); m.box(7.04, .8, 5.04, KZ, 0, .5, -.6); m.prism([(-4.2, 5.8), (3.6, 7.8), (3.6, 8.2), (-4.2, 6.2)], 8.6, "#1F7A5C", "x", -4.3); [m.box(.36, h, .36, BEY, sx*3.6, .5, z) for sx in (-1, 1) for z, h in ((-3.4, 5.4), (2.9, 7.0))]
    m.lathe([(0, 1.5), (.35, 1.5)], SAR, 0, 5.4, .4, 16, capcol=INK); m.tube([(-1.5, 5.6, .4), (-1.5, 6.4, 9)], .05, INK, 4) if 0 else None; m.box(.1, 1.2, .1, INK, 0, 4.4, 3.2) ; m.box(2.2, 2.0, 1.7, "#D0382B", 0, 2.4, 3.2, .2); m.box(2.24, .9, 1.74, GLASSB, 0, 3.2, 3.2, .1); m.box(2.0, .2, 1.5, BEY, 0, 4.35, 3.2, .06); m.tube([(0, 5.5, .4), (0, 5.6, 4.4)], .06, INK, 5)
    with m.at(0, .5, 1.92): door(m, -2.2, 1.0, 2.1, "#1F7A5C"); pn(m, 2.2, 1.0, 1.4, 1.2, z=.05)
    return m
def kopru_evi():
    m = B("kopru_bekcisi", "Köprü bekçisi kulübesi", 4000, "break"); m.box(6, .4, 5, CONC); [m.box(5+.12*(i % 2), .36, 3.8+.12*(i % 2), [KZ, "#D98A52", KZD][i % 3], 0, .4+.36*i, -.3, .04) for i in range(9)]; m.prism([(-2.8, 3.6), (2.2, 3.6), (-.3, 5.6)], 6, "#4A5560", "x", -3); m.box(.8, 2.2, .8, KZD, 1.8, 4.2, -.9, .04)
    with m.at(0, .4, 1.62): door(m, -1.3, 1.1, 2.2, "#1F7A5C"); pn(m, 1.1, .9, 1.3, 1.2, z=.1)
    signal = [(2.6, KIR), (2.6, "#6FE08A")]; m.cyl(.08, 4.4, INK, 3.6 if 0 else 2.75, .4, 2.0, 6); m.box(.4, 1.0, .3, INK, 2.75, 3.6, 2.1, .03); [m.lathe([(0, .13), (.05, .13)], c, 2.75, 4.3-.4*i, 2.25, 9, "z", capcol=c) for i, (_, c) in enumerate(signal)]; return m
def lokomotif_hangari():
    """İki gözlü tuğla lokomotif hangarı, birinden buharlı çıkıyor."""
    m = B("lokomotif_hangari", "Lokomotif hangarı", 9000); m.box(13, 5.4, 6, "#A5432E", 0, 0, -3, .04); [m.prism([(x-3.4, 5.4), (x+3.4, 5.4), (x, 7.4)], 6.3, "#4A5560", "z", -6.1) for x in (-3.2, 3.2)]; m.prism([(-6.5, 5.3), (0, 5.3), (-3.2, 7.1)], .2, "#A5432E", "z", 0); m.prism([(0, 5.3), (6.5, 5.3), (3.2, 7.1)], .2, "#A5432E", "z", 0); [m.lathe([(0, .5), (.1, .5)], GLASSB, x, 5.9, .2, 12, "z", capcol=GLASSB) for x in (-3.2, 3.2)]
    A = [math.pi*i/10 for i in range(11)]; [m.prism([(x+2.1*math.cos(a), 2.9+1.5*math.sin(a)) for a in A]+[(x-2.1, 0), (x+2.1, 0)], .12, "#22262C", "z", .02) for x in (-3.2, 3.2)]; [m.prism([(x+2.4*math.cos(a), 2.9+1.8*math.sin(a)) for a in A]+[(x+2.1*math.cos(a), 2.9+1.5*math.sin(a)) for a in A[::-1]], .3, "#E9E2D3", "z", .02) for x in (-3.2, 3.2)]
    with m.at(-3.2, -.35, 2.0, ry=-90, k=.92): rayi(m, 9, y=.0, bal=False); buharli(m, x=.6, y=.25)
    [rayi(m, 5, 3.2, 2.8, 0, "z", bal=False)]; return m
def su_kulesi(): m = B("tren_su_kulesi", "Tren su kulesi", 2400, "break"); [m.tube([(sx*1.9, 0, sz*1.9), (sx*1.4, 5.0, sz*1.4)], .16, AHS[1], 5) for sx in (-1, 1) for sz in (-1, 1)]; [m.tube([(-1.8, .8, sz*1.8), (1.5, 4.6, sz*1.45)], .09, AHS[2], 4) or m.tube([(1.8, .8, sz*1.8), (-1.5, 4.6, sz*1.45)], .09, AHS[2], 4) for sz in (-1, 1)]; m.box(4.4, .24, 4.4, AHS[0], 0, 5.0, 0); m.lathe([(0, 1.9), (3.2, 1.8)], AHS[0], 0, 5.24, 0, 14); [m.lathe([(y, 1.97), (y+.12, 1.97)], INK, 0, 5.24, 0, 14) for y in (.4, 1.6, 2.7)]; m.lathe([(0, 2.3), (1.4, .1)], KZD, 0, 8.44, 0, 14); m.tube([(0, 5.6, 1.9), (0, 5.2, 3.2), (0, 4.0, 3.5)], .16, INK, 7); return m
def tribun(): m = B("tribun_kanyon", "Ahşap kanyon tribünü", 16000); W = 13; rows(m, W, 5, .9, 2.4, .5, .9, KOR, fill=.72, base=AHS[1], seat2="#0FA3A3"); m.box(W+.3, .9, .3, AHS[0], 0, 0, 2.7); chev(m, W-.6, .5, 0, .2, 2.87, SAR, 12); [m.box(.24, 7.4, .24, KOYUA, x, 0, z) for x in (-6.2, 0, 6.2) for z in (-2.6, 2.4)]; m.prism([(-3.4, 6.7), (3.0, 7.7), (3.0, 7.9), (-3.4, 6.9)], W+1, "#0FA3A3", "x", -(W+1)/2); [m.prism([(-3.4, 6.9), (3.0, 7.9), (3.0, 7.96), (-3.4, 6.96)], 1.1, BEY, "x", -6.4+3.0*i) for i in range(5)]; flagrow(m, 5, 3.2, 9.4, [KOR, "#0FA3A3", SAR], z=-3.0); return m
def seyir():
    """Uçuruma uzanan camlı seyir terası."""
    m = B("seyir_terasi", "Cam seyir terası", 4000); katman(m, 5.4, 3.4, 5.6, 0, -1.8, 0, 14, 5, KIZIL, .9, etek=.12, jit=.1); m.box(9, .4, 5, "#D8DCE0", 0, 5.6, -.6, .06); m.prism([(-4.5, 1.8), (4.5, 1.8), (2.8, 4.4), (-2.8, 4.4)], .3, "#9CCBE0", "y", 5.65); [m.tube([(x, 6.0, z), (x, 7.0, z)], .05, BEY, 5) for x, z in ((-4.5, 1.8), (-2.8, 4.4), (0, 4.4), (2.8, 4.4), (4.5, 1.8))]; m.tube([(-4.5, 7.0, 1.8), (-2.8, 7.0, 4.4), (2.8, 7.0, 4.4), (4.5, 7.0, 1.8)], .06, KOR, 5); [m.tube([(s*2.2, 5.6, 4.0), (s*2.0, 1.6, 1.4)], .14, KOR, 6) for s in (-1, 1)]; [person(m, x, z, 6.0, c, arm=a) for x, z, c, a in ((-1.6, 3.2, KOR, 1), (.2, 3.6, SAR, 0), (1.7, 3.0, "#0FA3A3", 1))]; m.lathe([(0, 2.6), (.24, 2.6), (1.2, .1)], "#1F7A5C", 0, 8.4, -1.2, 10); m.cyl(.12, 2.6, BEY, 0, 6.0, -1.2, 7); return m
def kamp(): m = B("rafting_evi", "Rafting evi", 4200, "break"); ahsap_ev(m, 6, 3.0, 4.4, "#0FA3A3", KOR, yalan=1.0); [(lambda x, c: (m.lathe([(-1.5, .1), (-1.1, .42), (1.1, .42), (1.5, .1)], c, x, 2.2, 2.4, 9, "y", capcol=c)))(x, c) for x, c in ((-3.9, KOR), (4.0, SAR))]; m.lathe([(-1.7, .08), (-1.0, .3), (1.0, .3), (1.7, .08)], KIR, 0, 4.3, .5, 9, "x"); [m.tube([(4.9+.3*i, 0, 1.6), (5.1+.3*i, 2.4, .9)], .04, AHS[0], 4) for i in range(3)]; return m
def _pencere(): pass
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (istasyon, dukkan, otel, kaya_evi, santral, teleferik, kopru_evi, lokomotif_hangari, su_kulesi, tribun, seyir, kamp)]
