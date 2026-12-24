"""Otoyol kenarında duran araçlar. Yarışa girmezler; marka ve kurum kimliği yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from liman import varil, serit
KIR, INK, SAR, BEY, CEL, OR, YSL, LAC, TUR = "#D0382B", "#17191D", "#F2B91E", "#F1F0EC", "#8A929B", "#E8622A", "#0E8A5A", "#23407A", "#17A2A2"
def kasa(c, s, ek=None):
    def f(m): m.box(2.5, 2.7, 9.6, c, 0, .95, -1.6, .05); sidebox(m, 9.2, .8, s, -1.6, 1.4, 1.256, .012); [m.box(.03, 2.4, .05, shade(c, .85), sx*1.262, 1.1, -5.8+1.2*i) for i in range(8) for sx in (-1, 1)]; ek and ek(m)
    return f
def tir_mavi(): return cekici("tir_mavi", "Mavi uzun yol tırı", "#1D6FD1", kasa(BEY, "#1D6FD1"))
def tir_kirmizi(): return cekici("tir_kirmizi_o", "Kırmızı perdeli tır", KIR, kasa(KIR, BEY))
def tir_soguk(): return cekici("tir_soguk", "Soğuk zincir tırı", BEY, kasa(BEY, TUR, lambda m: m.box(2.0, 1.3, .5, CEL, 0, 2.2, 3.4, .05)))
def tir_tanker():
    def ek(m): m.lathe([(-6.4, .6), (-6.2, 1.2), (3.0, 1.2), (3.2, .6)], [CEL, "#D5D9DD", CEL], 0, 2.2, 0, 15, "z", capcol=CEL); [m.lathe([(z, 1.23), (z+.14, 1.23)], OR, 0, 2.2, 0, 15, "z") for z in (-4.6, -1.6, 1.4)]; m.box(1.6, .3, 8.6, DARK, 0, .85, -1.6); [m.cyl(.3, .2, CEL, 0, 3.35, z, 9) for z in (-3.6, 0)]
    return cekici("tir_tanker", "Turuncu tanker tır", OR, ek)
def tir_araba():
    """Araba taşıyıcı."""
    def ek(m):
        m.box(2.3, .16, 9.8, LAC, 0, .95, -1.7); m.prism([(-6.5, 2.6), (2.6, 2.75), (2.6, 2.9), (-6.5, 2.75)], 2.3, LAC, "x", -1.15); [m.box(.14, 1.8, .14, LAC, s*1.1, 1.0, z) for s in (-1, 1) for z in (-6.2, -3.2, -.4, 2.4)]
        for z, y, c in ((-4.9, 1.12, KIR), (-.4, 1.12, SAR), (-4.7, 2.76, TUR), (-.2, 2.86, BEY)): m.box(1.8, .5, 3.9, c, 0, y+.22, z, .1); m.box(1.5, .48, 1.9, "#2B4658", 0, y+.7, z-.2, .12); m.box(1.3, .06, 1.4, c, 0, y+1.16, z-.2, .02); [m.lathe([(-.95, .3), (.95, .3)], INK, 0, y+.3, z+q, 9, "x", capcol=CEL) for q in (-1.2, 1.2)]
    return cekici("tir_araba", "Araba taşıyan tır", LAC, ek)
def cekici_kam():
    def ek(m): m.prism([(-3.9, .95), (.6, 1.1), (.6, 1.25), (-3.9, 1.1)], 2.2, SAR, "x", -1.1); m.box(2.2, .5, .8, SAR, 0, .95, .8, .04); [m.tube([(s*.7, 1.2, .8), (0, 2.6, .2)], .08, INK, 5) for s in (-1, 1)]; m.box(1.6, .16, .4, "#FFB347", 0, 3.0, 2.0, .04); [serit(m, 1.0, .2, 0, .75, -3.96)]
    return kamyon("yol_yardim", "Sarı yol yardım aracı", SAR, ek)
def bakim_kamyonu():
    def ek(m): m.box(2.2, .9, 4.8, OR, 0, .95, -1.4, .05); m.box(2.4, 1.7, .14, INK, 0, 2.0, -3.6); chev(m, 2.0, 1.1, 0, 2.3, -3.69, "#FFC23A", 3, .03); [m.box(.5, .08, .5, INK, x, 1.85, z) or m.lathe([(.08, .18), (.5, .08), (.8, .03)], ["#F0601E", BEY], x, 1.85, z, 8) for x in (-.6, .1, .7) for z in (-.4, .3)]; m.box(1.6, .16, .4, "#FFB347", 0, 3.0, 2.0, .04)
    return kamyon("bakim_kamyonu", "Turuncu yol bakım kamyonu", OR, ek)
def silindir():
    m = V("yol_silindiri", "Yol silindiri", 2600); m.lathe([(-.95, .75), (.95, .75)], "#5B636B", 0, .75, 1.7, 18, "x", capcol=CEL); [m.box(.14, .5, 1.6, SAR, s*1.05, .75, 1.5, .03) for s in (-1, 1)]; m.box(2.2, .3, .5, SAR, 0, 1.2, .8, .04); m.box(1.7, 1.0, 2.3, SAR, 0, .75, -.7, .1); grill(m, -1.86, .95, 1.1, .5, 4) if 0 else [m.box(1.1, .05, .03, INK, 0, 1.0+.14*i, -1.87) for i in range(4)]; [wh(m, .95, -1.0, .72, .5, SAR)]; [m.box(.1, 1.6, .1, INK, sx*.75, 1.7, z) for sx in (-1, 1) for z in (-1.3, .3)]; m.box(1.9, .14, 2.1, BEY, 0, 3.2, -.5, .04); m.box(.6, .16, .6, INK, 0, 1.75, -.5, .04); m.lathe([(-.03, .22), (.03, .22)], INK, 0, 2.15, .15, 10, "z"); m.lathe([(0, .1), (.2, .08)], "#FFB347", 0, 3.34, -.5, 8); return m
def finiser():
    """Asfalt serme makinesi."""
    m = V("asfalt_makinesi", "Asfalt serme makinesi", 2400); [m.prism([(-1.7, .1), (1.7, .1), (1.9, .45), (1.7, .8), (-1.7, .8), (-1.9, .45)], .4, INK, "x", s*.95-.2) for s in (-1, 1)]; m.box(2.0, 1.0, 2.6, SAR, 0, .8, -.4, .06); m.prism([(1.0, .7), (2.4, .7), (2.7, 1.7), (1.0, 1.7)], 2.8, "#D9A21E", "x", -1.4); m.box(2.4, .1, 1.3, "#26282C", 0, 1.64, 1.75); m.box(3.8, .5, .7, "#5B636B", 0, .1, -2.3, .03); [m.box(.1, 1.7, .1, INK, sx*.85, 1.8, z) for sx in (-1, 1) for z in (-1.4, .5)]; m.box(2.3, .14, 2.4, BEY, 0, 3.4, -.45, .04); person(m, .3, -.6, 1.8, OR, hat=SAR); m.lathe([(0, .1), (.2, .08)], "#FFB347", -.8, 3.54, .4, 8); return m
def otobus_a(): return otobus_yeni("otobus_kirmizi_o", "Kırmızı şehirler arası otobüs", KIR, BEY)
def otobus_b(): return otobus_yeni("otobus_beyaz_o", "Beyaz yeşil otobüs", BEY, YSL)
def karavan(): return cekme("karavan_otoyol", "Mavi şeritli karavan", BEY, "#1D6FD1")
def kamp(): return kamp_minibus("kamp_otoyol", "Sarı kamp minibüsü", SAR, BEY)
def minibus_(): return minibus("servis_minibusu", "Turuncu servis minibüsü", BEY, OR, lambda m: m.box(1.2, .14, .3, "#FFB347", 0, 2.42, .6, .03))
def pikap_y(): return pikap("pikap_isaret", "Levha taşıyan pikap", BEY, lambda m: [m.box(1.5, 1.2, .08, INK, 0, 1.3, -2.2), chev(m, 1.3, .8, 0, 1.5, -2.26, "#FFC23A", 3, .02), m.box(1.2, .13, .24, "#FFB347", .1, 1.84, .1, .03)]+[m.lathe([(0, .18), (.5, .08), (.75, .03)], ["#F0601E", BEY], x, 1.14, -1.2, 8) for x in (-.5, 0, .5)])
def pikap_t(): return pikap("pikap_tekne", "Bagajlı mavi pikap", LAC, lambda m: [m.box(.7, .5, .6, c, x, 1.14, z, .05) for x, z, c in ((-.4, -2.0, OR), (.4, -1.9, TUR), (0, -1.2, "#8A5A34"))])
def cip_(): return cip("yol_cipi", "Beyaz yol devriye cipi", BEY, lambda m: [m.box(1.2, .14, .3, "#FFB347", 0, 2.0, .0, .04), m.box(1.86, .2, 3.4, OR, 0, .92, -.1)], BEY)
def motor_a(): return motor("motor_spor_o", "Yeşil spor motosiklet", YSL, INK)
def motor_b(): return motor("motor_tur_o", "Çantalı tur motosikleti", LAC, CEL, lambda m: [m.box(.26, .34, .46, LAC, s*.34, .55, -.62, .04) for s in (-1, 1)])
def heli_(): return heli("heli_trafik", "Trafik haber helikopteri", "#1D6FD1", BEY)
def kepce_(): return kepce("kepce_otoyol", "Yol kazı kepçesi", SAR)
def sedan(): return sivil("coupe_otoyol", "Turkuaz coupe", "klasik", TUR)
def steysin(): return sivil("steysin_otoyol", "Bagajlı steyşın", "steysin", "#8A2F3A", lambda m: [m.box(.8, .3, 1.1, INK, 0, 1.50, -.6, .06)])
def kucuk(): return sivil("kucuk_otoyol", "Sarı küçük araba", "kucuk", SAR)
ALL = [tir_mavi, tir_kirmizi, tir_soguk, tir_tanker, tir_araba, cekici_kam, bakim_kamyonu, silindir, finiser, otobus_a, otobus_b, karavan, kamp, minibus_, pikap_y, pikap_t, cip_, motor_a, motor_b, heli_, kepce_, sedan, steysin, kucuk]
