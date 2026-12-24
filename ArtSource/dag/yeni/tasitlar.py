"""Dağ Geçidi'nde yol kenarında duran araçlar. Yarışa girmezler; marka ve kurum kimliği yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from orman import KAYA
KIR, LAC, KREM, YSL, OR = "#D0382B", "#23407A", "#F0E6D2", "#2E6B4F", "#E8622A"
def tur_otobusu(): return otobus_yeni("tur_otobusu", "Camlı tur otobüsü", KIR, WHITE)
def gecit_otobusu(): return otobus("gecit_otobusu", "Sarı geçit otobüsü", YEL, KREM, lambda m: [m.box(.7, .4, .5, c, x, 2.95, z, .04) for x, z, c in ((-.4, -1.6, "#8A5A34"), (.4, -1.0, KIR), (-.3, .2, LAC), (.4, .9, "#8A5A34"))])
def tas_kamyonu():
    def ek(m): m.box(2.3, .2, 5.0, OR, 0, .95, -1.4); [m.box(.12, 1.1, 5.0, OR, s*1.1, 1.1, -1.4) for s in (-1, 1)]; m.box(2.3, 1.1, .12, OR, 0, 1.1, 1.05); [m.blob(r, KAYA, x, 1.3+r*.5, z, .16, 0) for x, z, r in ((-.5, -3.0, .6), (.5, -2.6, .55), (-.4, -1.6, .7), (.5, -1.0, .6), (-.3, -.1, .55), (.4, .4, .45), (.1, -2.0, .75))]
    return kamyon("tas_kamyonu", "Kaya taşıyan kamyon", OR, ek)
def sut_kamyonu():
    def ek(m): m.lathe([(-3.9, .5), (-3.75, 1.0), (.9, 1.0), (1.05, .5)], ["#D5D9DD", "#E9ECF0", "#D5D9DD"], 0, 2.05, 0, 14, "z", capcol="#C9CED4"); [m.lathe([(z, 1.03), (z+.12, 1.03)], LAC, 0, 2.05, 0, 14, "z") for z in (-2.8, -.4)]; m.box(1.6, .3, 4.4, DARK, 0, .9, -1.4); m.cyl(.3, .2, STEEL, 0, 3.0, -1.4, 10)
    return kamyon("sut_kamyonu", "Yayla süt tankeri", KREM, ek)
def yol_kamyonu():
    def ek(m): m.box(2.2, 1.3, 4.6, YEL, 0, .95, -1.5, .06); m.prism([(-1.2, 2.2), (1.2, 2.2), (.9, 2.7), (-.9, 2.7)], 4.4, "#9A9C9A", "z", -3.7); [m.box(.4, .3, .04, KIR if i % 2 else WHITE, -.8+.53*i, 1.5, -3.83) for i in range(4)]; m.box(1.4, .16, .4, "#FFB347", 0, 3.0, 2.0, .04); m.prism([(3.7, .2), (3.9, .2), (4.0, 1.1), (3.75, 1.1)], 2.8, KIR, "x", -1.4); m.box(.6, .3, .6, DARK, 0, .5, 3.5)
    return kamyon("yol_kamyonu", "Yol bakım kamyonu", YEL, ek)
def tir(): 
    def ek(m): m.box(2.5, 2.7, 9.6, LAC, 0, .95, -1.6, .05); sidebox(m, 9.2, .7, "#F4F5F7", -1.6, 1.5, 1.256, .012); sidebox(m, 9.2, .2, YEL, -1.6, 2.4, 1.256, .012)
    return cekici("tir_dag", "Lacivert uzun yol tırı", LAC, ek)
def kurtarma_cipi(): return cip("kurtarma_cipi", "Dağ kurtarma cipi", KIR, lambda m: [m.box(1.2, .13, .26, "#FFB347", 0, 2.04, .1, .03), m.box(1.2, .3, .5, YEL, 0, 2.02, -1.3, .04), m.box(.5, .16, .02, WHITE, .0, .95, 2.13), m.box(.16, .5, .02, WHITE, 0, .78, 2.135)], WHITE)
def yayla_cipi(): return acik_cip("yayla_cipi", "Üstü açık yayla cipi", YSL, lambda m: [m.box(.5, .4, .5, "#C29A5E", x, 1.12, -1.5, .02) for x in (-.3, .35)])
def pikap_ot(): return pikap("pikap_ot", "Ot yüklü pikap", "#3E7F8A", lambda m: [m.lathe([(-.7, .42), (.7, .42)], "#C9B24A", 0, y, z, 11, "x", capcol="#B39A36") for y, z in ((1.5, -2.0), (1.5, -1.1), (2.2, -1.55))])
def pikap_bisiklet():
    def ek(m):
        for x in (-.35, .3):
            for z in (-2.2, -1.2): m.tube([(x, 1.60+.36*math.cos(a), z+.36*math.sin(a)) for a in [2*math.pi*i/11 for i in range(11)]], .04, INKK, 4, closed=True)
            [m.tube([a, b], .03, OR if x > 0 else "#2F86C4", 4) for a, b in (((x, 1.6, -2.2), (x, 2.05, -1.95)), ((x, 2.05, -1.95), (x, 2.05, -1.4)), ((x, 1.6, -2.2), (x, 1.62, -1.72)), ((x, 1.62, -1.72), (x, 2.05, -1.4)), ((x, 1.6, -1.2), (x, 2.2, -1.42)))]
    return pikap("pikap_bisiklet", "Bisiklet taşıyan pikap", "#F4F5F7", ek, rim="#2B2F35")
def kamp(): return kamp_minibus("kamp_minibus_dag", "Mavi kamp minibüsü", "#4C9BB8", KREM, lambda m: [m.prism([(-1.6, 2.2), (.6, 2.2), (.4, 2.9), (-1.5, 2.45)], 1.5, OR, "x", -.75)])
def karavan(): return cekme("karavan_dag", "Kırmızı şeritli karavan", WHITE, KIR)
def kutu(): return kutu4x4("arazi_evi", "Çatı çadırlı arazi evi", "#C9A46A", KREM, lambda m: [m.prism([(-1.5, 2.2), (.4, 2.2), (.3, 2.5), (-.5, 3.2), (-1.4, 2.5)], 1.5, YSL, "x", -.75), m.lathe([(-.12, .4), (.12, .4)], INKK, 0, 1.4, -2.65, 13, "z", capcol="#C9CED4")])
def motor_gezi(): return motor("motor_gezi", "Gezi motosikleti", OR, DARK, lambda m: [m.box(.26, .34, .46, "#8A929B", s*.34, .55, -.62, .04) for s in (-1, 1)])
def motor_iki(): return motor("motor_mavi_dag", "Mavi yol motosikleti", "#2456A6", WHITE)
def quad_(): return quad("quad_dag", "Dağ dört tekeri", KIR)
def kurtarma_heli(): return heli("kurtarma_heli", "Dağ kurtarma helikopteri", KIR, WHITE)
def kepce_(): return kepce("kepce_dag", "Yol açma kepçesi", YEL)
def dozer_(): return dozer("dozer_dag", "Kaya dozeri", OR)
def klasik(): return sivil("klasik_dag", "Krem klasik coupe", "klasik", "#EAD9B4")
def steysin(): return sivil("steysin_dag", "Yeşil steyşın", "steysin", YSL, lambda m: [m.box(.7, .3, .9, "#8A5A34", 0, 1.50, -.7, .04)])
def kucuk(): return sivil("kucuk_dag", "Kırmızı küçük araba", "kucuk", KIR)
def traktor():
    """Yayla traktörü ve ot römorku."""
    m = V("yayla_traktoru", "Yayla traktörü", 4200); G = YSL; m.box(.9, .8, 1.9, G, 0, .85, 1.0, .08); grill(m, 1.96, .95, .7, .6, 5); [m.box(.2, .16, .04, HEAD, s*.28, 1.45, 1.95, .02) for s in (-1, 1)]; m.box(1.2, .5, 1.3, G, 0, .8, -.4, .05); [wh(m, s*.85, -.55, .82, .42, YEL) or wh(m, s*.7, 1.45, .48, .28, YEL) for s in (-1, 1)]; [m.box(.08, 1.5, .08, DARK, sx*.6, 1.3, z) for sx in (-1, 1) for z in (-.95, .2)]; m.box(1.5, .1, 1.5, KREM, 0, 2.75, -.38, .03); m.box(.6, .16, .6, DARK, 0, 1.35, -.6, .04); m.tube([(.3, 1.6, 1.3), (.3, 2.5, 1.3)], .05, DARK, 6); m.lathe([(-.03, .2), (.03, .2)], DARK, 0, 1.75, .1, 10, "z")
    m.box(2.0, .2, 3.2, "#8A5A34", 0, .8, -3.4, .03); [wh(m, s*.95, -3.6, .46, .26, YEL) for s in (-1, 1)]; m.tube([(0, .75, -1.1), (0, .85, -1.9)], .06, DARK, 5); [m.lathe([(-.85, .55), (.85, .55)], "#C9B24A", 0, y, z, 12, "x", capcol="#B39A36") for y, z in ((1.55, -4.1), (1.55, -2.9), (2.45, -3.5))]; return m
ALL = [tur_otobusu, gecit_otobusu, tas_kamyonu, sut_kamyonu, yol_kamyonu, tir, kurtarma_cipi, yayla_cipi, pikap_ot, pikap_bisiklet, kamp, karavan, kutu, motor_gezi, motor_iki, quad_, kurtarma_heli, kepce_, dozer_, klasik, steysin, kucuk, traktor]
