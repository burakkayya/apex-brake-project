"""Metropol'ün binaları: art deco kule, burgulu cam kule, yükseltilmiş metro durağı, tiyatro, saat kuleli gar, müze, pasaj, su depolu tuğla blok, otopark, teras kafe, tribün. Yazı ve marka yok."""
import os, sys
_t = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path[:0] = [os.path.join(_t, "tools"), os.path.join(_t, "sehir", "yeni")]
from gokdelen import *
from halk import rows, canopy, flagrow, chev, person
from kis import yere
INK, SAR, TK, PIR, LAC, BEY, OR = "#17191D", "#F2B91E", "#17A2A2", "#C98A3E", "#23406E", "#F1F0EC", "#E8622A"
B = lambda k, t, lim=9000: M(k, t, "bina", "solid", lim)
ISIK = "#FFD98A"
def deko():
    """Kademeli art deco kule: pirinç taç ve iğne."""
    m = B("deko_kule", "Art deco kule", 15000); y = kaide(m, 28, 26, tas="#D6BE92", cam=CAM["lac"], sac=PIR); w, d = 25, 23
    for fl in (12, 7, 5): y = cephe(m, w, d, y, fl, "kaburga", CAM["lac"], "#DCC79E", aks=1.9, pay=.45); m.box(w+.7, 1.2, d+.7, PIR, 0, y, 0, .08); [m.prism([(x-1.1, y+1.2), (x+1.1, y+1.2), (x, y+4.2)], .5, PIR, "z", s*(d/2)-.25) for x in (-w*.32, 0, w*.32) for s in (-1, 1)]; y += 1.2; w -= 5.6; d -= 5.2
    for i, r in enumerate((6.4, 5.2, 3.9, 2.6)): m.lathe([(0, r), (3.0, r*.86)], [PIR, "#E3B45E"][i % 2], 0, y+3.0*i, 0, 8, ph=math.pi/8); [m.prism([(-r*.30, y+3.0*i+.3), (r*.30, y+3.0*i+.3), (0, y+3.0*i+2.7)], .2, ISIK, "z", s*r*.90-.1) for s in (-1, 1)]
    m.lathe([(0, 1.3), (6, .4), (15, .05)], [PIR, "#E3B45E"], 0, y+12, 0, 8); return m
def burgu():
    """Kat kat dönen cam kule."""
    m = B("burgu_kule", "Burgulu cam kule", 15000); y0 = kaide(m, 26, 26, tas="#D7DADB", cam=CAM["mavi"]); n = 32
    for i in range(n):
        with m.at(0, y0+i*3.4, 0, ry=i*3.4): w = 22-6*(i/n)**1.6; m.box(w, 3.0, w, CAM["mavi"][i % 3 if i % 5 else 2], 0, .4, 0, .8); m.box(w+.9, .42, w+.9, BEYAZ, 0, 0, 0, .8); i % 3 == 0 and [m.box(w*.24, 2.2, .1, ISIK, w*q, .7, w/2) for q in (-.25, .2)]
    with m.at(0, y0+n*3.4, 0, ry=n*3.4): m.box(17, .8, 17, BEYAZ, 0, 0, 0, .8); m.box(9, 3.4, 9, "#BFC3C5", 0, .8, 0, .1); m.cyl(.3, 12, WHITE, 0, 4.2, 0, 7, r2=.06); [acunit(m, x, .8, 6, 1.4) for x in (-5, 0, 5)]
    return m
def metro_durak():
    """Ayaklar üstünde metro istasyonu ve bekleyen tren."""
    m = B("metro_duragi", "Yükseltilmiş metro durağı", 7000); [m.box(1.2, 6.4, 2.4, CONC, x, 0, 0, .1) or m.box(1.8, .9, 8.6, CONC, x, 5.6, 0, .1) for x in (-10, -3.4, 3.4, 10)]; m.box(26, .7, 9, "#A9ACB0", 0, 6.4, 0); [m.box(26, .12, .16, CEL_, 0, 7.1, z) for z in (-1.0, .6)]; m.box(26, 1.0, 2.6, CONC, 0, 7.1, 3.2); m.box(26, .1, .3, SAR, 0, 8.1, 2.05)
    for i in range(3): x = -8.4+8.4*i; m.box(8.0, 3.0, 2.7, "#E9ECEE", x, 7.5, -.2, .25); m.box(8.04, .5, 2.74, TK, x, 7.9, -.2); [m.box(1.1, 1.1, .06, GLASS, x-3+1.5*j, 8.8, 1.17) for j in (0, 1, 3, 4)]; m.box(1.3, 2.2, .06, SAR, x+.0, 7.8, 1.17)
    m.prism([(-3.4, 12.2), (4.9, 11.6), (5.1, 11.9), (0, 13.6), (-3.4, 12.8)], 25, LAC, "x", -12.5); [m.tube([(x, 8.1, 4.0), (x, 11.8, 4.0)], .12, SAR, 6) for x in range(-12, 13, 4)]; [m.box(3.4, 1.6, .06, GLASSB, x, 8.3, 4.5) for x in range(-10, 11, 4)]; m.lathe([(0, .9), (.2, .9)], BEY, 0, 12.4, 4.9, 16, "z", capcol=BEY); [m.box(.1, .6, .04, INK, 0, 12.4, 5.14), m.box(.45, .1, .04, INK, .2, 12.38, 5.14)]
    for s in (-1, 1): m.prism([(0, 0), (6.6, 6.4), (6.6, 7.0), (-.7, 0)], 2.0, CONC, "x", s*11.4-1.0) if 0 else [m.box(2.0, .5+.55*i, .8, CONC, s*(6.6-.0*i), 0, 9.4-.8*i) for i in range(6)]
    [person(m, x, 3.2, 8.1, top=c, ry=180) for x, c in ((-7, "#C8332B"), (-2, SAR), (5, TK), (9, "#7A4BC2"))]; return m
CEL_ = "#8A929B"
def tiyatro():
    """Işıklı saçaklı büyük tiyatro."""
    m = B("tiyatro_m", "Işıklı büyük tiyatro", 5000); m.box(22, 11, 17, "#9C3B34", 0, 0, 0); cornice(m, 22, 17, 11, "#E3C78E", .8, .5); parapet(m, 22, 17, 11.8, "#E3C78E", 1.0); m.box(8, 5, 14, "#8A322C", 0, 11.8, -1)
    with m.at(0, 0, 8.5):
        for x in (-9, -6.2, 6.2, 9): m.cyl(.5, 9, "#E3C78E", x, .8, .4, 10); m.box(1.4, .8, 1.4, "#E3C78E", x, 0, .4); m.box(1.4, .5, 1.4, "#E3C78E", x, 9.8, .4)
        [m.prism([(x+1.1*math.cos(a), 7.4+1.1*math.sin(a)) for a in [math.pi*i/7 for i in range(8)]]+[(x-1.1, 4.6), (x+1.1, 4.6)], .1, ISIK, "z", .02) for x in (-3.4, 0, 3.4)]; [door(m, x, 1.8, 3, "#3A2018") for x in (-3.4, -1.1, 1.1, 3.4)]
        m.box(11, .5, 3.4, INK, 0, 4.0, 1.7, .05); m.box(11.4, 1.5, .3, BEY, 0, 3.6, 3.4, .05); chev(m, 9, .8, 0, 3.95, 3.57, "#C8332B", 9, .04); [m.box(.2, .2, .2, ISIK, -5.5+.5*i, y, 3.6) for i in range(23) for y in (3.36, 5.1)]; m.box(1.7, 8.4, 1.4, INK, 0, 5.4, 1.4, .1); [m.lathe([(0, .55), (.08, .5)], [SAR, "#E85A8A", TK][i % 3], 0, 6.4+1.4*i, 2.1, 10, "z", capcol=BEY) for i in range(5)]; m.lathe([(0, .2), (1.0, .8), (2.0, .1)], SAR, 0, 13.8, 1.4, 6)
    return m
def gar():
    """Saat kuleli merkez garı."""
    m = B("merkez_gar", "Saat kuleli merkez gar", 6000); c = "#D8C6A0"; m.box(32, 8, 14, c, 0, 0, 0); cornice(m, 32, 14, 8, BEY, .7, .4); m.prism([(8.2*math.cos(math.pi*i/12), 8.4+6*math.sin(math.pi*i/12)) for i in range(13)], 15, "#3F6A8C", "z", -7.5); [m.prism([(8.5*math.cos(math.pi*i/12), 8.4+6.3*math.sin(math.pi*i/12)) for i in range(13)], .5, BEY, "z", z) for z in (-7.8, -3, 2.4, 7.3)]; m.prism([(6.6*math.cos(math.pi*i/10), 8.8+4.4*math.sin(math.pi*i/10)) for i in range(11)], .2, ISIK, "z", 7.7); [m.box(.3, 4.6, .3, BEY, x, 8.6, 7.9) for x in (-4, -2, 0, 2, 4)]
    with m.at(0, 0, 7.0): [m.prism([(x+1.3*math.cos(a), 4.6+1.3*math.sin(a)) for a in [math.pi*i/7 for i in range(8)]]+[(x-1.3, .4), (x+1.3, .4)], .12, GLASS if abs(x) > 5 else ISIK, "z", 0) for x in (-13.6, -10.2, -6.8, -3.4, 0, 3.4, 6.8, 10.2)]; m.box(33, .4, 3, CONC, 0, 0, 1.4)
    m.box(5.4, 22, 5.4, c, 13.6, 0, .5); cornice(m, 5.4, 5.4, 22, BEY, .7, .4, 13.6, .5); m.prism([(-3.1, 22.8), (3.1, 22.8), (0, 28.4)], .1, "#3F6A8C", "z", 0) if 0 else m.lathe([(0, 4.2), (6.4, .1)], "#3F6A8C", 13.6, 22.8, .5, 4, ph=math.pi/4)
    for W, p in four(5.4, 5.4):
        with m.at(p.get("x", 0)+13.6, 17.6, p.get("z", 0)+.5, ry=p.get("ry", 0)): m.lathe([(0, 1.9), (.14, 1.9)], BEY, 0, 1.4, 0, 18, "z", capcol=BEY); m.box(.16, 1.3, .05, INK, 0, 1.4, .15); m.box(.95, .16, .05, INK, .45, 1.32, .15)
    return m
def muze():
    m = B("kent_muzesi", "Sütunlu kent müzesi", 4200); m.box(26, 1.6, 16, CONC); [m.box(16, .32, 1.0*(5-i), "#CFCBC0", 0, .32*i, 8+(5-i)*.5) for i in range(5)]; m.box(23, 8.4, 12, "#E6DFCF", 0, 1.6, -1); [m.lathe([(0, .85), (.4, .7), (6.8, .58), (7.2, .85)], BEY, -9+3.0*i, 1.6, 6.4, 10) for i in range(7)]; m.box(24.6, 1.4, 15, BEY, 0, 8.8, .2, .05); m.prism([(-12.6, 10.2), (12.6, 10.2), (0, 14.4)], 14.8, "#D8D0BC", "z", -7.2); m.prism([(-10, 10.6), (10, 10.6), (0, 13.6)], .2, TK, "z", 7.6); m.lathe([(0, 1.0), (.2, 1.0)], SAR, 0, 11.6, 7.7, 14, "z", capcol=SAR); [m.box(1.7, 6.4, .1, c, x, 2.2, 5.3) for x, c in ((-7.5, "#C8332B"), (-4.5, LAC), (4.5, LAC), (7.5, "#C8332B"))]; m.box(3, 5, .1, INK, 0, 1.6, 5.06); m.lathe([(0, 5), (1, 5), (4, 3), (5, .3)], ["#D8D0BC", "#4F8C86", "#5FA39C"], 0, 12, -2, 16); return m
def pasaj():
    """Cam tonozlu alışveriş pasajı."""
    m = B("cam_pasaj", "Cam tonozlu pasaj", 5000); [m.box(8, 8.4, 15, c, s*9, 0, 0) for s, c in ((-1, "#D98A5A"), (1, "#5F8FA0"))]; [cornice(m, 8, 15, 8.4, BEY, .6, .35, s*9, 0) for s in (-1, 1)]; P = [(5.1*math.cos(math.pi*i/10), 7.6+4.4*math.sin(math.pi*i/10)) for i in range(11)]; m.prism(P, 14.4, "#7FB4C8", "z", -7.2); [m.prism([(x*1.03, y+.12) for x, y in P]+[(x*.95, y-.12) for x, y in P[::-1]], .24, BEY, "z", z) for z in (-7.3, -4.4, -1.5, 1.4, 4.3, 7.2)]; m.box(10, 7.4, .3, ISIK, 0, 0, 6.2); [m.box(.3, 7.6, .4, BEY, x, 0, 6.4) for x in (-4.8, -2.4, 0, 2.4, 4.8)]; m.box(10, .4, .5, BEY, 0, 3.6, 6.4)
    for s, a in ((-1, ("#C8332B", BEY)), (1, (TK, BEY))):
        with m.at(s*9, 0, 7.5): shopfront(m, 7.6, h=3.4, col=INK, awn=a); [window(m, x, 5.0, 1.2, 2.0, arch=True) for x in (-2.4, 0, 2.4)]
    return m
def depolu(): m = B("depolu_blok", "Çatısı su depolu blok", 8000); w, d = 20, 15; m.box(w, 20, d, BRICK); around(m, w, d, (5, 4), [4.6+3.3*i for i in range(5)]); cornice(m, w, d, 20, CREAM, .8, .5); parapet(m, w, d, 20.8, "#A04C30"); [watertank(m, x, 20.8, z, r, 3.4, 2.6) for x, z, r in ((-5.6, -2, 2.1), (.2, 2.4, 1.8), (6.0, -2.4, 2.2))]; [solar(m, x, 21.2, 5.2, 2) for x in (-7, 6)]; shop_(m, w, d); return m
def shop_(m, w, d):
    with m.at(0, 0, d/2): shopfront(m, w-1, h=3.6, col=LAC, awn=(SAR, BEY))
def merdivenli(): m = B("merdivenli_blok", "Yangın merdivenli blok", 9000); w, d = 16, 13; m.box(w, 23.4, d, "#7F4538"); around(m, w, d, (4, 3), [4.6+3.3*i for i in range(6)]); cornice(m, w, d, 23.4, "#D9C8A0", .9, .6); parapet(m, w, d, 24.3, "#7F4538"); _esc(m, d, w); watertank(m, 3.4, 24.6, -1.5); vent(m, -4, 24.5, 2); acunit(m, -3.4, 24.5, -2.4, 1.6); return m
def _esc(m, d, w):
    with m.at(0, 0, d/2): escape(m, w, [4.6+3.3*i for i in range(6)], x=0, w=4.4); shopfront(m, w-1, h=3.6, col="#7A2A24", awn=("#1F7A5A", BEY))
def ekranli():
    """Köşesi dev ekranlarla kaplı ofis; ekranlarda resim, yazı yok."""
    m = B("ekranli_ofis", "Dev ekranlı ofis", 9000); y = kaide(m, 24, 20, tas="#5B636C", cam=CAM["duman"], sac=SAR); y = cephe(m, 21, 17, y, 9, "bant", CAM["duman"], "#5E6B78", aks=2.6); cati(m, 21, 17, y, "#4A525B", "direk")
    with m.at(0, 0, 9.4): m.box(17, 10, .5, INK, 0, 11.5, 0, .1); m.box(16, 9, .1, "#1E8FB8", 0, 12, .28); m.lathe([(0, 2.1), (.06, 2.1)], ISIK, 4, 17.6, .36, 18, "z", capcol=ISIK); m.prism([(-8, 12), (8, 12), (8, 13.4), (3.6, 15.4), (.6, 13.8), (-3.2, 17), (-8, 14)], .06, "#2E5E9E", "z", .40); m.prism([(-2, 12), (2.4, 12), (.7, 14), (.3, 14)], .06, INK, "z", .48); m.box(6, 5, .4, INK, -5, 5.6, 0, .1); m.prism([(-7.5, 6.1), (-2.5, 6.1), (-2.5, 10), (-7.5, 10)], .06, "#E85A8A", "z", .24); m.lathe([(0, 1.2), (.05, 1.2)], BEY, -5, 8, .3, 14, "z", capcol=SAR); m.box(6, 5, .4, INK, 5, 5.6, 0, .1); m.box(5, 3.9, .06, SAR, 5, 6.1, .27); chev(m, 4.2, 2, 5, 7.0, .35, INK, 3, .04)
    return m
def otopark(): m = B("sarmal_otopark", "Sarmal rampalı otopark", 6000); w, d = 20, 14; [m.box(w, .5, d, CONC, 0, 3.2*i, 0) or m.box(w+.2, 1.0, .25, [BEY, SAR][i % 2], 0, 3.2*i+.4, d/2) or m.box(.25, 1.0, d, [BEY, SAR][i % 2], w/2, 3.2*i+.4, 0) or m.box(w, .9, .25, BEY, 0, 3.2*i+.4, -d/2) for i in range(6)]; [m.box(.8, 16.4, .8, "#A9ACB0", x, 0, z) for x in (-9, -3, 3, 9) for z in (-5.8, 0, 5.8)]; [m.box(3.6, .8, 1.8, c, x, 3.2*i+.75, 4.6, .15) or m.box(2.0, .6, 1.5, GLASS, x-.1, 3.2*i+1.5, 4.6, .15) for i, x, c in ((0, -6, "#C8332B"), (1, 1, BEY), (2, -1, TK), (3, 6, SAR), (4, -6, LAC), (5, 0, OR))]; n = 78; m.rings([[(-16+r*math.cos(a), 16.0*i/n+dy, r*math.sin(a)) for r, dy in ((2.4, 0), (5.8, 0), (5.8, .4), (2.4, .4))] for i in range(n+1) for a in (2*math.pi*5*i/n,)], CONC); m.cyl(1.7, 18, SAR, -16, 0, 0, 12); m.box(6, 3, 5, "#BFC3C5", 5, 16.5, -3); return m
def tribun(): m = B("tribun_metropol", "Şehir içi tribünü", 11000); rows(m, 18, 6, 1.4, 1.4, seat=LAC, seat2=TK) ; m.box(18.6, 1.4, .4, INK, 0, 0, 1.9); chev(m, 17, .8, 0, .3, 2.12, SAR, 14, .04); m.box(18.4, 1.2, 5.6, "#A9ACB0", 0, 0, -1.4); canopy(m, 19, 7.4, 7.6, BEY, -1.4, 0, 6, .9, TK); [m.tube([(x, 1, -4.0), (x, 8.2, -4.0)], .14, SAR, 6) for x in (-9, -3, 3, 9)]; flagrow(m, 6, 3.4, 4, [TK, SAR, LAC], y=8.0, z=-3.6); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (deko, burgu, metro_durak, tiyatro, gar, muze, pasaj, depolu, merdivenli, ekranli, otopark, tribun)]
