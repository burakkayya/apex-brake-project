"""Uzay'da park etmiş araçlar: ay gezginleri, iniş araçları, yük taşıyıcıları, keşif dronları, kazıcı. Marka yok, silah yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from yorunge import *
INK = "#17191D"
def teker(m, xs, zs, r=.5, w=.36, c=CEL): [m.lathe([(x-w/2, r*.84), (x-w/2+.05, r), (x+w/2-.05, r), (x+w/2, r*.84)], [INK, "#2A2D34", INK], 0, r, z, 12, "x", capcol=c) for x in xs for z in zs]
def isik(m, y, z0, z1, x=.7): [m.box(.26, .16, .06, HEAD, s*x, y, z1) or m.box(.24, .14, .06, TAIL, s*x, y, z0) for s in (-1, 1)]
def gezici(key, t, c, c2=BEY, ek=lambda m: None):
    """Altı tekerli kapalı gezgin."""
    m = V(key, t, 3200); teker(m, (-1.05, 1.05), (-1.7, 0, 1.7), .55, .42); m.box(1.7, .3, 4.8, KOY, 0, .6, 0, .04); m.prism([(-2.5, .9), (2.3, .9), (2.7, 1.4), (1.7, 2.5), (-2.3, 2.6), (-2.6, 2.2)], 2.1, c2, "x", -1.05, .07); m.prism([(2.62, 1.44), (1.74, 2.42), (1.70, 2.36), (2.5, 1.4)], 1.8, "#3A9CC4", "x", -.9); [m.box(.06, .34, 4.3, c, s*1.06, 1.12, -.1) or m.box(.06, .5, .8, "#3A9CC4", s*1.06, 1.7, q) for s in (-1, 1) for q in (-1.4, .3)]; isik(m, 1.12, -2.62, 2.62, .75); m.cyl(.04, 1.0, CEL, .7, 2.55, -1.9, 5); m.blob(.1, KIR, .7, 3.55, -1.9, 0, 0); ek(m); return m
def g1(): return gezici("gezgin_turuncu", "Turuncu kapalı gezgin", TUR_, ek=lambda m: canak(m, .5, -.5, 3.1, -1.4, -45, 20))
def g2(): return gezici("gezgin_turkuaz", "Turkuaz kapalı gezgin", TEAL, ek=lambda m: gunes(m, 1.9, 1.9, 0, 2.72, -.9, -88, nx=3, ny=3))
def g3(): return gezici("gezgin_sari", "Sarı kurtarma gezgini", SAR, "#E8C25A", ek=lambda m: m.box(1.2, .2, .4, KIR, 0, 2.55, .8, .03))
def acik(key, t, c, ek=lambda m: None):
    """Açık ay arabası."""
    m = V(key, t, 2600); teker(m, (-.92, .92), (-1.15, 1.15), .46, .32); m.box(1.5, .16, 3.0, c, 0, .62, 0, .04); [m.box(.52, .14, .5, INK, s*.38, .8, -.1, .03) or m.box(.52, .62, .12, INK, s*.38, .88, -.38, .03) for s in (-1, 1)]; m.box(1.3, .42, .3, BEY, 0, .78, .95, .04); m.tube([(0, 1.1, .8), (0, 1.35, .55)], .04, CEL, 4); m.box(1.4, .5, .8, GRI, 0, .78, -1.0, .05); m.cyl(.03, 1.7, CEL, .55, .78, 1.2, 5); isik(m, .82, -1.48, 1.52, .5); ek(m); return m
def a1(): return acik("ay_arabasi", "Çanaklı ay arabası", TUR_, lambda m: (canak(m, .6, .55, 2.75, 1.1, -40, 15), astronot(m, -.38, -.05, .5, TEAL)))
def a2(): return acik("ay_arabasi_mor", "Yük taşıyan ay arabası", MOR, lambda m: [kasa(m, x, 1.28, -1.0, .6, .5, .6, c) for x, c in ((-.35, SAR), (.35, TEAL))])
def inis(key, t, c):
    """Dört ayaklı mürettebatlı iniş aracı."""
    m = V(key, t, 2800); [m.tube([(1.3*math.cos(a), 2.2, 1.3*math.sin(a)), (2.9*math.cos(a), .15, 2.9*math.sin(a))], .11, CEL, 5) or m.tube([(1.2*math.cos(a), 1.2, 1.2*math.sin(a)), (2.4*math.cos(a), .75, 2.4*math.sin(a))], .07, CEL, 4) or m.lathe([(0, .46), (.14, .40)], GRI, 2.9*math.cos(a), 0, 2.9*math.sin(a), 9) for a in [math.pi/4+math.pi/2*i for i in range(4)]]; m.lathe([(.7, .75), (1.2, .4)], KOY, n=10); m.lathe([(1.2, 1.7), (1.3, 1.9), (2.4, 1.9), (2.5, 1.7)], ["#C98A1E", "#E0A21E", "#C98A1E"], n=8); m.lathe([(2.5, 1.3), (2.8, 1.65), (4.0, 1.5), (4.7, .7)], [GRI, BEY, c], n=10); m.box(.9, .6, .3, INK, 0, 3.2, 1.36, .04); m.box(.7, .42, .06, "#4FB8D8", 0, 3.3, 1.53); m.cyl(.05, .7, CEL, .4, 4.6, 0, 5); canak(m, .42, -.35, 5.0, 0, -45, 20); [m.box(.5, .06, .06, CEL, 0, .4+.3*i, 2.1-.13*i) for i in range(7)]; [m.box(.24, .16, .06, HEAD, s*.7, 2.0, 1.86) or m.box(.24, .16, .06, TAIL, s*.7, 2.0, -1.86) for s in (-1, 1)]; return m
def i1(): return inis("inis_araci", "Altın kaplama iniş aracı", TUR_)
def i2(): return inis("inis_araci_mavi", "Turkuaz iniş aracı", TEAL)
def mekik():
    """Kısa kanatlı yolcu mekiği."""
    m = V("yolcu_mekigi", "Yolcu mekiği", 2800); m.prism([(-4.0, .9), (3.0, .9), (4.4, 1.5), (3.0, 2.4), (1.4, 3.0), (-3.6, 3.0), (-4.2, 2.4)], 2.4, BEY, "x", -1.2, .1); m.prism([(3.9, 1.72), (2.98, 2.38), (1.5, 2.94), (1.5, 2.6), (2.8, 2.0)], 2.0, "#3A9CC4", "x", -1.0); [m.prism([(-3.8, 1.2), (1.6, 1.2), (-2.4, 1.2+.18), (-3.8, 1.38)], 1.8, c, "x", x0) for c, x0 in ((TUR_, 1.15), (TUR_, -2.95))]; [m.prism([(-3.9, 2.9), (-2.4, 2.9), (-3.5, 4.4), (-4.2, 4.4)], .18, TUR_, "x", x) for x in (-1.1, .92)]; [m.lathe([(-4.7, .5), (-4.1, .38)], INK, s*.6, 1.9, 0, 10, "z", capcol="#FFD27A") for s in (-1, 1)]; [m.box(.06, .4, .4, "#3A9CC4", s*1.21, 2.0, -2.8+.8*i) for s in (-1, 1) for i in range(6)]; [m.box(.06, .16, 6.0, TEAL, s*1.21, 1.5, -.6) for s in (-1, 1)]; [m.box(.16, .9, .16, KOY, x, .2, z) or m.lathe([(-.1, .26), (.1, .26)], INK, x, .26, z, 9, "x") for x, z in ((0, 2.4), (-.9, -2.2), (.9, -2.2))]; isik(m, 1.5, -4.2, 3.9, .7); return m
def yuk(key, t, c, ek):
    """Sekiz tekerli uzun yük taşıyıcısı."""
    m = V(key, t, 4400); teker(m, (-1.1, 1.1), (-3.2, -2.0, .8, 3.0), .56, .44); m.box(1.8, .36, 8.4, KOY, 0, .62, -.1, .04); m.prism([(2.2, .98), (4.1, .98), (4.4, 1.6), (3.9, 2.8), (2.2, 2.9)], 2.3, c, "x", -1.15, .08); m.prism([(4.36, 1.72), (3.92, 2.7), (3.86, 2.66), (4.24, 1.68)], 1.9, "#3A9CC4", "x", -.95); [m.box(.06, .7, .8, "#3A9CC4", s*1.16, 1.9, 3.1) for s in (-1, 1)]; m.box(2.4, .2, 6.2, GRI, 0, .98, -1.3); m.box(1.4, .14, .3, SAR, 0, 2.9, 3.0, .03); isik(m, 1.2, -4.42, 4.3, .8); ek(m); return m
def y1(): return yuk("kargo_tasiyici", "Kargo kutulu taşıyıcı", TUR_, lambda m: [kasa(m, 0, 1.18, z, 2.2, 1.9, 1.8, c) for z, c in ((.8, TEAL), (-1.3, SAR), (-3.4, MOR))])
def y2(): return yuk("yakit_tasiyici", "Yakıt küresi taşıyan araç", TEAL, lambda m: [m.blob(1.25, [BEY, GRI], 0, 2.4, z, 0, 2) or cember(m, 1.29, 0, 2.4, z, c, .1, 14) for z, c in ((.4, TUR_), (-2.6, SAR))])
def y3(): return yuk("modul_tasiyici", "Yaşam modülü taşıyan araç", "#3A56C8", lambda m: modul(m, 5.8, 1.15, 0, 1.18, -1.4, "z", s=TUR_, pen=2))
def y4(): return yuk("kristal_tasiyici", "Kristal taşıyan araç", MOR, lambda m: (m.box(2.4, .8, 5.6, KOY, 0, 1.18, -1.4, .05), kristal(m, 0, -.2, 1.9, 1.7, KTUR, 5, .35), kristal(m, 0, -2.6, 1.9, 1.5, KPEM, 5, .35)))
def dron():
    m = V("kesif_dronu", "Park etmiş keşif dronu", 1800); m.box(1.6, .5, 1.9, BEY, 0, .9, 0, .12); m.box(1.64, .12, 1.94, TUR_, 0, 1.06, 0, .04); m.lathe([(0, .3), (.12, .34), (.2, .2)], INK, 0, 1.0, .92, 10, "z", capcol="#4FB8D8")
    for sx in (-1, 1):
        for sz in (-1, 1): m.tube([(.6*sx, 1.2, .7*sz), (1.6*sx, 1.5, 1.5*sz)], .09, KOY, 5); cember(m, .92, 1.6*sx, 1.55, 1.5*sz, TEAL, .08, 12); m.lathe([(0, .82), (.04, .82)], "#5A6484", 1.6*sx, 1.53, 1.5*sz, 10); m.tube([(.7*sx, .95, .6*sz), (.95*sx, 0, .9*sz)], .06, CEL, 4)
    isik(m, 1.1, -.98, .98, .55); return m
def kazici(): return kepce("regolit_kazici", "Paletli toprak kazıcı", TUR_)
def doz(): return dozer("krater_dozeri", "Krater dozeri", SAR)
def kup(): return minibus("ekip_minibusu", "Ekip minibüsü", BEY, TUR_, lambda m: gunes(m, 1.5, 2.4, 0, 2.42, -.4, -89, nx=3, ny=3))
def kam(): return kamyon("istasyon_kamyonu", "İstasyon servis kamyonu", TEAL, lambda m: [m.box(2.2, 2.3, 4.8, BEY, 0, .95, -1.6, .06)]+[m.box(.05, .3, 4.6, TUR_, s*1.12, 1.6, -1.6) for s in (-1, 1)]+[canak(m, .7, 0, 3.8, -2.6, -45, 0)])
def dorttek(): return quad("krater_atv", "Mor krater ATV'si", MOR)
def tek(): return motor("yorunge_motoru", "Beyaz yörünge motosikleti", BEY, TUR_)
ALL = [g1, g2, g3, a1, a2, i1, i2, mekik, y1, y2, y3, y4, dron, kazici, doz, kup, kam, dorttek, tek]
