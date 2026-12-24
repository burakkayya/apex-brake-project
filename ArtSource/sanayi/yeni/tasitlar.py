"""Sanayi kenarında duran araçlar. Marka ve kurum kimliği yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from ray import dizel, vagon, rayi
from liman import varil, serit, istif
KIR, SAR, BEY, INK, CEL, OR, MAVI, YES, GRI, TK = "#D0382B", "#F2B91E", "#F1F0EC", "#17191D", "#8A929B", "#E8622A", "#2C64B8", "#2E8B5A", "#C3C9CE", "#17A2A2"
def tanker(): return cekici("tir_kimya", "Parlak kimya tankeri", MAVI, lambda m: [m.lathe([(-6.4, .6), (-6.2, 1.15), (3.0, 1.15), (3.2, .6)], ["#D5D9DD", "#E9ECEE", "#D5D9DD"], 0, 2.15, 0, 15, "z", capcol=CEL)]+[m.lathe([(z, 1.18), (z+.10, 1.18)], SAR, 0, 2.15, 0, 15, "z") for z in (-5.2, -3.2, -1.2, .8, 2.4)]+[m.box(1.6, .3, 8.6, INK, 0, .8, -1.6)])
def rulo(): return cekici("tir_rulo", "Sac rulo taşıyan tır", KIR, lambda m: [m.box(2.4, .3, 9.4, INK, 0, .85, -1.6)]+[m.lathe([(-.7, .82), (.7, .82)], GRI, 0, 1.95, z, 14, "x", capcol="#8A929B") or m.lathe([(-.72, .3), (.72, .3)], INK, 0, 1.95, z, 9, "x", capcol=INK) for z in (-5.0, -2.6, -.2, 2.0)])
def silobas(): return cekici("tir_silobas", "Çimento silobası", OR, lambda m: [m.lathe([(-6.4, .5), (-5.4, 1.2), (-2.2, 1.2), (-1.7, 1.0), (-1.2, 1.2), (2.2, 1.2), (3.2, .5)], [BEY]*6, 0, 2.3, 0, 14, "z", capcol=CEL), m.box(1.6, .3, 8.8, INK, 0, .8, -1.6)]+[m.prism([(z-.8, 1.4), (z+.8, 1.4), (z+.2, .7), (z-.2, .7)], .9, GRI, "x", -.45) for z in (-3.8, .4)])
def mikser():
    def ek(m): m.box(1.6, .3, 4.4, INK, 0, .8, -1.6); [m.lathe([(-2.3, .55), (-1.3, 1.15), (.6, 1.15), (1.8, .6)], [SAR, BEY, SAR], 0, 2.2, -1.5, 13, "z", capcol=INK)]; m.prism([(-4.3, 2.6), (-3.5, 2.6), (-3.8, 1.6), (-4.1, 1.6)], .9, CEL, "x", -.45); m.tube([(0, 1.7, -4.0), (.3, 1.0, -4.5)], .2, CEL, 6)
    return kamyon("beton_mikseri", "Sarı beton mikseri", SAR, ek)
def damper(): return kamyon("damperli_s", "Turuncu damperli kamyon", OR, lambda m: [m.prism([(-4.1, .95), (.5, .95), (.8, 2.4), (-4.3, 2.4)], 2.3, OR, "x", -1.15), m.box(1.9, .1, 4.4, INK, 0, 2.36, -1.7)]+[m.box(.1, 1.3, .1, shade(OR, .8), s*1.18, 1.0, -3.8+1.0*i) for i in range(5) for s in (-1, 1)])
def vinc():
    """Bomlu mobil vinç."""
    def ek(m): m.box(2.2, .5, 4.6, SAR, 0, .85, -1.6, .04); m.box(1.7, 1.3, 1.8, SAR, 0, 1.35, -2.4, .06); m.box(1.0, 1.2, 1.3, SAR, .5, 1.35, -.8, .06); m.box(1.04, .7, 1.2, GLASSB, .5, 1.8, -.75); m.prism([(-3.2, 2.5), (-3.2, 3.1), (4.6, 3.9), (4.6, 3.5)], .6, SAR, "x", -.75); m.prism([(4.5, 3.55), (4.5, 3.85), (6.2, 4.0), (6.2, 3.75)], .4, INK, "x", -.65); m.tube([(-.45, 3.75, 6.0), (-.45, 2.6, 6.0)], .03, INK, 4); m.box(.3, .3, .3, KIR, -.45, 2.4, 6.0, .04); [m.box(.3, .8, .3, INK, s*1.4, .2, z) for s in (-1, 1) for z in (-3.6, .2)]
    return kamyon("mobil_vinc", "Sarı mobil vinç", SAR, ek)
def itfaiye():
    def ek(m): m.box(2.3, 1.9, 4.6, KIR, 0, .95, -1.6, .05); m.box(2.34, .4, 4.62, BEY, 0, 1.3, -1.6); [m.box(.05, .9, 1.0, GRI, s*1.16, 1.75, z) for s in (-1, 1) for z in (-3.1, -1.8, -.5)]; [m.box(.09, .09, 4.4, CEL, s*.4, 3.0, -1.6) for s in (-1, 1)]; [m.box(.8, .06, .08, CEL, 0, 3.0, -3.6+.45*i) for i in range(10)]; m.box(1.5, .18, .4, "#3A7FE0", 0, 3.0, 2.0, .04)
    return kamyon("tesis_itfaiyesi", "Tesis itfaiyesi", KIR, ek)
def forklift(c=SAR, k="forklift_sari", t="Sarı forklift", yuk=True):
    m = V(k, t, 1800); m.box(1.2, .8, 1.9, c, 0, .3, -.3, .08); m.box(1.24, .5, .6, INK, 0, .35, -1.15, .08); wh(m, .55, .5, .34, .24); wh(m, .52, -.9, .28, .22); [m.box(.08, 1.3, .08, INK, sx*.5, 1.05, z) for sx in (-1, 1) for z in (-.9, .35)]; m.box(1.2, .1, 1.5, INK, 0, 2.35, -.28, .03); m.box(.5, .4, .5, INK, 0, 1.0, -.55, .05); [m.box(.1, 2.6, .12, CEL, sx*.36, .15, .82) for sx in (-1, 1)]; [m.box(.14, .06, 1.1, INK, sx*.3, .3, 1.4) for sx in (-1, 1)]; m.box(.9, .5, .08, INK, 0, .3, .9); m.lathe([(0, .08), (.16, .06)], "#FFB347", 0, 2.45, -.6, 7); [m.box(.2, .1, .04, HEAD, s*.36, .95, .67) for s in (-1, 1)]; yuk and (m.box(1.1, .1, 1.0, "#9A6A3C", 0, .36, 1.45), m.box(1.0, .8, .9, "#C29A5E", 0, .46, 1.45, .03), m.box(.14, .82, .92, SAR if c != SAR else MAVI, 0, .46, 1.45)); return m
def forklift2(): return forklift(OR, "forklift_turuncu", "Turuncu forklift", False)
def yukleyici():
    """Tekerlekli yükleyici."""
    m = V("yukleyici", "Tekerlekli yükleyici", 2400); m.box(1.7, 1.1, 2.6, SAR, 0, .8, -1.4, .1); m.box(1.5, .7, 1.6, SAR, 0, .8, .7, .08); m.box(1.4, 1.5, 1.4, INK, 0, 1.7, -.4, .06); m.box(1.44, .9, 1.2, GLASSB, 0, 2.05, -.4); m.box(1.7, .14, 1.7, SAR, 0, 3.2, -.4, .04); wh(m, 1.05, 1.0, .72, .5, SAR); wh(m, 1.05, -1.6, .72, .5, SAR); [m.prism([(.6, 1.6), (.9, 1.9), (2.5, 1.0), (2.4, .7)], .22, SAR, "x", s*.6-.11) for s in (-1, 1)]; m.prism([(2.4, .2), (3.4, .12), (3.6, .3), (2.9, .5), (2.7, 1.3), (2.4, 1.4)], 2.7, "#4A5058", "x", -1.35); [m.box(.2, .2, .05, HEAD, s*.6, 3.0, .46) for s in (-1, 1)]; m.lathe([(0, .1), (.2, .08)], "#FFB347", .5, 3.34, -.7, 8); return m
def kepce_(): return kepce("kepce_sanayi", "Mavi kepçe", MAVI)
def minibus_(): return minibus("vardiya_minibusu", "Vardiya minibüsü", BEY, SAR)
def otobus_(): return otobus_yeni("servis_otobusu", "Sarı servis otobüsü", SAR, INK)
def pikap_(): return pikap("pikap_kaynak", "Kaynak takımlı pikap", YES, lambda m: [m.box(.8, .7, .7, SAR, -.3, 1.12, -1.0, .05)]+[m.lathe([(0, .16), (.9, .16), (1.1, .06)], [c, CEL], .5, 1.12, z, 8) for z, c in ((-2.0, TK), (-1.6, KIR))]+[m.box(1.2, .14, .26, "#FFB347", .1, 1.84, .1, .03)])
def pikap2(): return pikap("pikap_boru", "Boru taşıyan pikap", BEY, lambda m: [m.lathe([(-2.8, .1), (1.6, .1)], c, x, y, 0, 8, "z", capcol=INK) for x, y, c in ((-.4, 2.0, OR), (-.15, 2.0, GRI), (.1, 2.0, GRI), (.35, 2.0, OR), (-.02, 2.18, GRI))]+[m.box(1.4, .08, .1, INK, 0, 1.88, z) for z in (.1, -2.1)]+[m.box(.08, .8, .08, INK, s*.7, 1.1, -2.1) for s in (-1, 1)])
def cip_(): return cip("cip_sanayi", "Turuncu tesis cipi", OR, lambda m: [m.box(1.2, .14, .3, "#FFB347", 0, 2.0, 0, .04)])
def arac_mini(): return sivil("kucuk_sanayi", "Kırmızı küçük araba", "kucuk", KIR)
def stey(): return sivil("steysin_sanayi", "Mavi steyşın", "steysin", MAVI, lambda m: [m.box(.8, .1, 1.4, INK, 0, 1.5, -.5)])
def mot(): return motor("motor_sanayi", "Sarı motosiklet", SAR, INK)
def lok(): m = V("dizel_sanayi", "Sarı manevra lokomotifi", 2600); rayi(m, 9.6); dizel(m, SAR, INK); return m
def vagon_(): m = V("tanker_vagon_s", "Beyaz tanker vagon", 2600); rayi(m, 8.6); vagon(m, "tanker", BEY, k=OR); return m
ALL = [tanker, rulo, silobas, mikser, damper, vinc, itfaiye, forklift, forklift2, yukleyici, kepce_, minibus_, otobus_, pikap_, pikap2, cip_, arac_mini, stey, mot, lok, vagon_]
