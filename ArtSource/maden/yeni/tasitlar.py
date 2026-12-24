"""Maden kenarında duran iş makineleri ve araçlar. Marka ve kurum kimliği yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from ocak import damper, dekovil, rayi, kova_carki, CEVHER, BAKIR, ALTIN, KOMUR, teker
from ray import vagon, dizel
KIR, SAR, BEY, INK, CEL, OR, MAVI, YES, TK = "#D0382B", "#F2B91E", "#F1F0EC", "#17191D", "#8A929B", "#E8622A", "#2C64B8", "#2E8B5A", "#1FA898"
def dev(k, t, c, yuk): m = V(k, t, 3200); damper(m, .72, c, yuk); return m
def dev_sari(): return dev("dev_damper_sari", "Sarı dev maden damperi", SAR, CEVHER)
def dev_tk(): return dev("dev_damper_turkuaz", "Turkuaz dev maden damperi", TK, None)
def dev_oran(): return dev("dev_damper_turuncu", "Turuncu dev damper", OR, KOMUR)
def kazici():
    """Paletli dev kepçe (ön kürek)."""
    m = V("dev_kazici", "Kırmızı dev kazıcı", 2600); [m.box(.95, 1.1, 5.0, INK, s*1.35, 0, 0, .25) or [m.lathe([(s*1.30, .38), (s*1.86, .38)] if s > 0 else [(-1.86, .38), (-1.30, .38)], CEL, 0, .55, z, 9, "x", capcol=CEL) for z in (-1.7, -.6, .6, 1.7)] for s in (-1, 1)]; m.box(2.6, .4, 2.6, INK, 0, 1.0, 0); m.box(3.4, 2.0, 4.6, KIR, 0, 1.4, -.9, .08); m.box(1.3, 1.6, 1.7, KIR, -1.0, 3.2, .4, .08); m.box(1.1, .9, 1.74, GLASSB, -1.0, 3.7, .42); [m.box(.06, 1.2, 3, INK, 1.72, 1.8, -1.2) for _ in (0,)]; m.box(1.4, .5, 1.6, INK, .6, 3.4, -1.8, .05); m.cyl(.12, .9, CEL, 1.2, 3.4, -1.0, 7)
    m.prism([(1.2, 2.0), (1.2, 2.9), (4.0, 5.2), (4.5, 4.8), (3.9, 4.0)], .7, KIR, "x", .1); m.prism([(4.0, 5.2), (4.5, 5.0), (5.4, 2.0), (4.9, 1.9)], .55, KIR, "x", .17); m.prism([(4.4, .3), (6.0, .15), (6.3, .5), (5.9, 2.0), (4.6, 2.2)], 2.1, "#4A5058", "x", -.6); [m.prism([(6.1, .2), (6.7, .1), (6.2, .5)], .22, CEL, "x", -.5+.44*i) for i in range(5)]; m.tube([(.45, 2.6, 1.6), (.45, 4.6, 3.6)], .12, CEL, 6); return m
def dozer_(): return dozer("dozer_maden", "Sarı paletli dozer", SAR)
def kepce_(): return kepce("kepce_maden", "Turkuaz paletli kepçe", TK)
def yukleyici():
    m = V("yukleyici_maden", "Turuncu dev yükleyici", 2400); m.box(1.9, 1.2, 2.8, OR, 0, .9, -1.5, .1); m.box(1.6, .8, 1.7, OR, 0, .9, .7, .08); m.box(1.5, 1.5, 1.5, INK, 0, 1.9, -.4, .06); m.box(1.54, .9, 1.3, GLASSB, 0, 2.25, -.4); m.box(1.8, .14, 1.8, OR, 0, 3.4, -.4, .04); wh(m, 1.15, 1.1, .82, .6, OR); wh(m, 1.15, -1.7, .82, .6, OR); [m.prism([(.6, 1.7), (.9, 2.0), (2.7, 1.1), (2.6, .8)], .24, OR, "x", s*.62-.12) for s in (-1, 1)]; m.prism([(2.6, .2), (3.7, .12), (3.9, .3), (3.1, .5), (2.9, 1.5), (2.6, 1.6)], 3.0, "#4A5058", "x", -1.5); [m.blob(.42, CEVHER, x, 1.1, 3.2, .2, 0) for x in (-.9, 0, .9)]; [m.box(.2, .2, .05, HEAD, s*.6, 3.2, .55) for s in (-1, 1)]; return m
def delici():
    """Paletli delgi makinesi."""
    m = V("delgi_makinesi", "Mavi delgi makinesi", 1900); [m.box(.6, .8, 3.4, INK, s*.95, 0, 0, .2) for s in (-1, 1)]; m.box(1.9, 1.2, 2.8, MAVI, 0, .8, -.3, .07); m.box(1.0, 1.2, 1.2, MAVI, -.4, 2.0, .3, .06); m.box(1.04, .7, 1.0, GLASSB, -.4, 2.35, .35); m.box(.4, 6.4, .4, SAR, .55, .5, 1.6, .03); [m.box(.44, .08, .44, INK, .55, 1.0+.8*i, 1.6) for i in range(7)]; m.lathe([(0, .10), (5.4, .10)], CEL, .55, .05, 1.95, 7); m.box(.5, .7, .5, KIR, .55, 4.6, 1.9, .04); m.tube([(.5, 2.0, .6), (.55, 3.6, 1.4)], .09, CEL, 5); m.lathe([(0, .5), (.24, .08)], CEVHER[1], .55, 0, 1.95, 8); return m
def silindir():
    m = V("greyder", "Sarı greyder", 2200); m.box(1.5, 1.1, 2.6, SAR, 0, .9, -2.0, .08); m.box(1.4, 1.5, 1.4, INK, 0, 1.7, -.4, .05); m.box(1.44, .95, 1.2, GLASSB, 0, 2.0, -.4); m.box(1.6, .12, 1.6, SAR, 0, 3.2, -.4, .04); m.prism([(.2, 1.7), (.2, 2.1), (3.8, 1.5), (3.8, 1.1)], .4, SAR, "x", -.2); m.box(1.3, .3, .4, SAR, 0, .8, 3.7); wh(m, .85, 3.7, .56, .34, SAR); [wh(m, .95, z, .62, .4, SAR) for z in (-1.4, -2.8)]
    with m.at(0, .16, 1.5, ry=24): m.prism([(-.12, 0), (.1, 0), (.2, .35), (.1, .75), (-.02, .75), (.06, .35)], 3.4, CEL, "x", -1.7)
    m.lathe([(0, .5), (.12, .5)], INK, 0, 1.0, 1.4, 11); m.lathe([(0, .08), (.2, .06)], "#FFB347", 0, 3.32, -.4, 7); return m
def kam_su(): return kamyon("arazoz", "Toz bastıran su kamyonu", MAVI, lambda m: [m.lathe([(-4.0, .5), (-3.8, 1.1), (.4, 1.1), (.6, .5)], BEY, 0, 2.15, 0, 14, "z", capcol=CEL), m.box(1.7, .3, 4.6, INK, 0, .8, -1.6)]+[m.tube([(x, 1.0, -4.2), (x*1.7, .7, -5.0), (x*2.2, .1, -5.7)], [.05, .09, .14], "#CFEAF4", 5) for x in (-.8, -.3, .3, .8)])
def kam_yakit(): return kamyon("yakit_kamyonu", "Kırmızı yakıt kamyonu", KIR, lambda m: [m.lathe([(-4.0, .5), (-3.8, 1.1), (.4, 1.1), (.6, .5)], [KIR, BEY, KIR], 0, 2.15, 0, 14, "z", capcol=CEL), m.box(1.7, .3, 4.6, INK, 0, .8, -1.6)])
def kam_cevher(): return kamyon("cevher_kamyonu", "Bakır cevheri kamyonu", YES, lambda m: [m.prism([(-4.1, .95), (.5, .95), (.8, 2.3), (-4.3, 2.3)], 2.3, YES, "x", -1.15)]+[m.blob(.62, BAKIR if i % 3 else CEVHER, (-.55, .55)[i % 2], 2.5, -3.6+.62*i, .2, 0, (1.1, .7, 1)) for i in range(7)])
def tir(): return cekici("tir_makine", "Makine parçası taşıyan tır", INK, lambda m: [m.box(2.4, .3, 9.4, "#2B2F35", 0, .85, -1.6), m.lathe([(-.7, 1.35), (-.5, 1.6), (.5, 1.6), (.7, 1.35)], [INK, "#23262B", INK], 0, 1.95, -4.2, 14, "y", capcol=INK), m.prism([(-1.4, 1.15), (2.0, 1.15), (2.2, 2.6), (-1.6, 2.6)], 2.3, SAR, "x", -1.15)]+[m.tube([(s*1.15, 1.2, z), (0, 3.0, z), (-s*1.15, 1.2, z)], .04, OR, 4) for s in (1,) for z in (-4.2, .4)])
def pikap_(): return pikap("pikap_maden", "Bayraklı sarı pikap", SAR, lambda m: [m.tube([(-.7, 1.2, -2.2), (-.7, 3.6, -2.2)], .03, BEY, 4), m.prism([(-.7, 3.2), (-.1, 3.4), (-.7, 3.6)], .03, OR, "z", -2.21), m.box(1.2, .14, .26, "#FFB347", 0, 1.84, .1, .03)]+[m.blob(.34, CEVHER, x, 1.2, z, .2, 0) for x, z in ((-.3, -1.0), (.3, -1.5), (-.1, -1.9))])
def cip_(): return cip("cip_maden", "Beyaz ocak cipi", BEY, lambda m: [m.box(1.1, .1, 1.3, INK, 0, 1.98, -.4), m.box(1.2, .14, .26, "#FFB347", 0, 2.0, .45, .03)], OR)
def mini(): return minibus("madenci_servisi", "Madenci servis minibüsü", OR, BEY)
def dort(): return quad("dort_teker_maden", "Kırmızı dört teker", KIR)
def lok():
    m = V("maden_treni", "Sarı maden treni", 2600); rayi(m, 10); m.box(2.6, 1.1, 1.3, SAR, 3.0, .8, 0, .06); m.box(1.1, .9, 1.3, INK, 2.5, 1.8, 0, .05); m.box(.9, .6, 1.34, GLASSB, 2.5, 2.0, 0); m.box(1.4, .1, 1.5, SAR, 2.5, 2.7, 0, .03); m.box(.05, .3, .6, HEAD, 4.32, 1.2, 0); [teker(m, x, .75, .32) for x in (2.2, 3.8)]; [dekovil(m, x, 0, .24, c, y) for x, c, y in ((.2, "#4A5560", BAKIR), (-1.9, "#A5432E", ALTIN), (-4.0, "#4A5560", CEVHER))]; [m.box(.5, .1, .14, INK, x, .75, 0) for x in (1.45, -.85, -2.95)]; return m
def vag(): m = V("cevher_vagonu", "Cevher vagonu", 2600); rayi(m, 8.6); vagon(m, "acik", "#7A5694", k=ALTIN); return m
def heli_(): return heli("ocak_helikopteri", "Turuncu ocak helikopteri", OR, BEY)
ALL = [dev_sari, dev_tk, dev_oran, kazici, dozer_, kepce_, yukleyici, delici, silindir, kam_su, kam_yakit, kam_cevher, tir, pikap_, cip_, mini, dort, lok, vag, heli_]
