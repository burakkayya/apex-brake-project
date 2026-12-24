"""Volkan'da yol kenarında duran araçlar. Yarışa girmezler; marka ve kurum kimliği yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from volkan import KOR, KIR, INK, SAR, TURK, BEY, CEL, PAS, BAZ, KOYU, KULR, KUKURT, tas, varil, serit
def bazalt_kamyonu():
    def ek(m): m.box(2.3, .2, 5.0, SAR, 0, .95, -1.4); [m.box(.12, 1.2, 5.0, SAR, s*1.1, 1.1, -1.4) for s in (-1, 1)]; m.box(2.3, 1.2, .12, SAR, 0, 1.1, 1.05); [m.lathe([(0, .42), (h, .42)], BAZ[i % 4], x, 1.15, z, 6, capcol=KULR[i % 3]) for i, (x, z, h) in enumerate([(-.6+.6*a, -3.4+.78*b, .9+.35*((a*3+b*5) % 3)) for a in range(3) for b in range(6)])]
    return kamyon("bazalt_kamyonu", "Bazalt taşıyan kamyon", SAR, ek)
def komur_kamyonu():
    def ek(m): m.prism([(-3.9, .95), (1.1, .95), (1.1, 2.4), (-3.7, 2.4)], 2.3, "#5B636B", "x", -1.15); [m.box(.05, 1.4, .1, "#474E55", s*1.16, .98, -3.4+.9*i) for i in range(5) for s in (-1, 1)]; [m.blob(r, ["#2C2A30", "#201F24", "#3A3840"], x, 2.4, z, .22, 0, (1.2, .6, 1.2)) for x, z, r in ((-.4, -3.0, .7), (.4, -2.2, .75), (-.3, -1.2, .8), (.4, -.3, .7), (-.4, .4, .5))]
    return kamyon("komur_kamyonu_v", "Kömür kamyonu", KIR, ek)
def su_kamyonu():
    def ek(m): m.lathe([(-3.9, .5), (-3.75, 1.0), (.9, 1.0), (1.05, .5)], [TURK, "#2BBAB8", TURK], 0, 2.05, 0, 14, "z", capcol=TURK); [m.lathe([(z, 1.03), (z+.14, 1.03)], BEY, 0, 2.05, 0, 14, "z") for z in (-2.8, -.4)]; m.box(1.6, .3, 4.4, DARK, 0, .9, -1.4); m.cyl(.3, .2, CEL, 0, 3.0, -1.4, 10); m.tube([(-1.0, .8, -4.0), (1.0, .8, -4.0)], .07, CEL, 6)
    return kamyon("su_kamyonu_v", "Yol sulama kamyonu", BEY, ek)
def itfaiye():
    def ek(m): m.box(2.24, 1.7, 5.0, KIR, 0, .95, -1.4, .05); m.box(2.28, .22, 5.04, BEY, 0, 1.4, -1.4); [m.box(.02, .9, 1.2, CEL, s*1.13, 1.65, -3.1+1.5*i) for s in (-1, 1) for i in range(3)]; m.box(.5, .14, 5.2, CEL, .4, 2.75, -1.2); [m.box(.5, .05, .06, INK, .4, 2.88, -3.6+.45*i) for i in range(11)]; m.lathe([(0, .16), (.5, .12)], INK, -.6, 2.65, .2, 8); m.lathe([(0, .10), (1.0, .07)], SAR, -.6, 3.1, .3, 8, "z"); m.box(1.5, .18, .3, "#3C8AE8", 0, 3.0, 2.2, .05)
    return kamyon("itfaiye_v", "Kırmızı söndürme kamyonu", KIR, ek)
def tir():
    def ek(m): [boru_(m, x, y) for x, y in ((-.72, 1.4), (0, 1.4), (.72, 1.4), (-.36, 2.02), (.36, 2.02))]; m.box(2.4, .16, 9.6, "#3A4047", 0, .95, -1.6); [m.box(.1, 1.6, .1, SAR, s*1.18, 1.0, z) for s in (-1, 1) for z in (-5.6, -2.8, 0, 2.4)]
    def boru_(m, x, y): m.lathe([(-6.2, .34), (2.8, .34)], "#C9CED4", x, y, 0, 11, "z", capcol=INK); m.lathe([(-2.0, .355), (-1.4, .355)], KOR, x, y, 0, 11, "z")
    return cekici("tir_volkan", "Buhar borusu taşıyan tır", TURK, ek)
def arastirma(): return cip("arastirma_cipi", "Turuncu araştırma cipi", KOR, lambda m: [m.box(1.3, .08, 1.7, INK, 0, 1.98, -.8), m.box(.7, .3, .6, SAR, -.2, 2.06, -1.1, .05), m.tube([(.5, 2.0, -.3), (.5, 3.2, -.3)], .02, INK, 4), m.lathe([(0, .3), (.12, .1)], BEY, .4, 2.06, -1.3, 10), m.box(1.2, .13, .2, "#FFB347", 0, 2.04, .1, .03)], KOR)
def acik(): return acik_cip("tur_cipi_v", "Krater turu cipi", TURK, lambda m: [m.tube([(s*.72, 1.1, z), (s*.68, 2.1, z)], .05, INK, 5) for s in (-1, 1) for z in (.5, -1.5)]+[m.prism([(-1.7, 2.1), (.7, 2.1), (.7, 2.2), (-1.7, 2.25)], 1.6, BEY, "x", -.8)])
def dev_teker():
    """Dev lastikli lav gezi aracı."""
    m = V("lav_gezgini", "Dev tekerli lav gezgini", 4600); shell(m, [(-2.8, 1.3), (-2.8, 3.3), (1.2, 3.3), (1.8, 2.4), (2.9, 2.2), (3.0, 1.3)], 2.1, KOR, .08); screen_(m, (1.82, 2.5), (1.24, 3.2), 1.8); [m.box(.02, .7, .9, GLASS, s*1.06, 2.35, -2.2+1.1*i) for i in range(3) for s in (-1, 1)]; [m.box(.02, .3, 5.4, INK, s*1.06, 1.5, 0) for s in (-1, 1)]; grill(m, 3.0, 1.6, 1.1, .3, 4); [m.box(.3, .2, .04, HEAD, s*.75, 1.85, 3.0, .02) for s in (-1, 1)]; [m.box(.2, .26, .04, TAIL, s*.85, 1.8, -2.82) for s in (-1, 1)]; [wh(m, s*1.15 if 0 else 1.15, z, .82, .55, SAR) for z in (1.7, -1.7) for s in (1,)]; m.box(1.8, .1, 2.6, INK, 0, 3.35, -.9); [m.box(.3, .2, .12, HEAD, x, 3.4, 1.0, .02) for x in (-.6, -.2, .2, .6)]; m.box(1.8, .5, .3, INK, 0, 1.0, 3.0, .05); return m
def pikap_alet(): return pikap("pikap_boru", "Aletli bakım pikabı", BEY, lambda m: [m.box(1.6, .5, .5, SAR, 0, 1.12, -.95, .03), m.lathe([(-2.4, .12), (.9, .12)], "#C9CED4", -.4, 2.0, -.6, 8, "z"), m.lathe([(-2.4, .12), (.9, .12)], TURK, -.1, 2.0, -.6, 8, "z"), m.box(1.5, .1, .1, INK, 0, 1.84, -2.2), m.box(1.2, .13, .24, "#FFB347", .1, 1.84, .1, .03)]+[m.tube([(s*.7, 1.1, -2.2), (s*.7, 1.88, -2.2)], .04, INK, 5) for s in (-1, 1)])
def pikap_kukurt(): return pikap("pikap_kukurt", "Kükürt taşıyan pikap", "#5A5F68", lambda m: [m.blob(r, KUKURT, x, 1.15, z, .2, 0, (1.2, .8, 1.1)) for x, z, r in ((-.3, -1.9, .5), (.35, -1.6, .5), (0, -1.1, .5))], rim="#2B2F35")
def minibus_(): return minibus("minibus_volkan", "Kaplıca minibüsü", BEY, TURK)
def kamp(): return kamp_minibus("kamp_v", "Kor turuncusu kamp minibüsü", KOR, "#F0E6D2", lambda m: [m.prism([(-1.6, 2.2), (.6, 2.2), (.4, 2.9), (-1.5, 2.45)], 1.5, BEY, "x", -.75)])
def otobus_(): return otobus_yeni("otobus_volkan", "Krater tur otobüsü", TURK, BEY)
def kutu(): return kutu4x4("arazi_lab", "Arazi laboratuvarı", BEY, BEY, lambda m: [m.box(1.92, .3, 2.2, KOR, 0, 1.5, -1.5), m.lathe([(0, .3), (.12, .1)], CEL, .4, 2.62, -1.4, 10)])
def karavan(): return cekme("karavan_v", "Turkuaz şeritli karavan", BEY, TURK)
def motor_(): return motor("motor_v", "Kırmızı arazi motosikleti", KIR, BEY)
def quad_(): return quad("quad_v", "Turuncu dört teker", KOR)
def heli_(): return heli("heli_v", "Gözlem helikopteri", SAR, INK)
def kepce_(): return kepce("kepce_v", "Lav set kepçesi", KOR)
def dozer_(): return dozer("dozer_v", "Sarı dozer", SAR)
def klasik(): return sivil("klasik_v", "Turkuaz klasik coupe", "klasik", TURK)
def steysin(): return sivil("steysin_v", "Beyaz steyşın", "steysin", BEY, lambda m: [m.box(.7, .3, .9, KOR, 0, 1.50, -.7, .04)])
ALL = [bazalt_kamyonu, komur_kamyonu, su_kamyonu, itfaiye, tir, arastirma, acik, dev_teker, pikap_alet, pikap_kukurt, minibus_, kamp, otobus_, kutu, karavan, motor_, quad_, heli_, kepce_, dozer_, klasik, steysin]
