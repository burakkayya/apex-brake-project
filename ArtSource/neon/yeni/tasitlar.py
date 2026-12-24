"""Neon Gece'de park etmiş araçlar: gece taksileri, ışıklı kamyonlar, kapsül araç, tek tekerli motor, uçan dron taşıyıcı. Marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from isikli import CY, PK, VI, YE, GR, ORN, BL, tabela, simge, boru, cerceve
INK, BEY, CEL, KIR, TK, MOR, LAC, SAR = "#17191D", "#F1F0EC", "#8A929B", "#C8281E", "#128E9A", "#5A22A8", "#1D2A6A", "#D8A21A"
def yan(m, z0, z1, y, x, c): [m.box(.05, .08, z1-z0, c, s*x, y, (z0+z1)/2) for s in (-1, 1)]
def ustl(m, c, y=1.45, z=-.2): m.box(.7, .2, .28, c, 0, y, z, .03)
def tk1(): return sivil("gece_taksisi", "Sarı gece taksisi", "klasik", SAR, lambda m: ustl(m, CY, 1.42))
def tk2(): return sivil("neon_taksi", "Mor gece taksisi", "steysin", MOR, lambda m: ustl(m, YE, 1.55))
def k1(): return sivil("kucuk_turkuaz_n", "Turkuaz küçük araba", "kucuk", TK)
def k2(): return sivil("kucuk_pembe_n", "Pembe küçük araba", "kucuk", "#C8287A")
def k3(): return sivil("coupe_beyaz_n", "Beyaz gece coupe'si", "klasik", BEY)
def k4(): return sivil("steysin_lacivert_n", "Lacivert steyşın", "steysin", LAC)
def bus1(): return otobus_yeni("gece_otobusu", "Işık şeritli gece otobüsü", LAC, BEY, lambda m: [yan(m, -5.0, 4.6, 1.02, 1.30, CY), yan(m, -5.0, 4.6, 2.86, 1.30, PK)])
def bus2(): return otobus("parti_otobusu", "Parti otobüsü", MOR, BEY, lambda m: [yan(m, -4.1, 3.6, .98, 1.11, YE), yan(m, -4.0, 1.9, 2.68, 1.10, PK), m.box(1.5, .10, 5.4, CY, 0, 2.84, -1.0, .03)])
def mini1(): return minibus("erişte_minibusu".replace("ş", "s"), "Erişte dağıtım minibüsü", KIR, BEY, lambda m: tabela(m, 1.6, 1.0, 0, 2.3, -.6, "kase", YE, ORN))
def mini2(): return minibus("gece_kurye", "Turkuaz kurye minibüsü", TK, INK)
def kam1(): return kamyon("ekranli_kamyon", "Ekranlı reklam kamyonu", INK, lambda m: [m.box(2.2, 2.9, 5.0, "#1A1240", 0, .95, -1.7, .03)]+[m.box(.05, 2.4, 4.6, "#241A5A", s*1.12, 1.2, -1.7) for s in (-1, 1)]+[m.lathe([(0, .7), (.03, .7)] if s > 0 else [(-.03, .7), (0, .7)], PK, s*1.15, 2.6, -1.0, 14, "x", capcol=PK) for s in (-1, 1)]+[m.box(.04, .12, 4.4, c, s*1.17, y, -1.7) for s in (-1, 1) for y, c in ((1.35, CY), (1.6, CY), (3.4, YE))])
def kam2(): return kamyon("veri_kamyonu", "Veri taşıyan zırhsız kasa kamyonu".replace("zırhsız ", ""), LAC, lambda m: [m.box(2.2, 2.5, 5.0, "#C6CCD6", 0, .95, -1.7, .05)]+[m.box(.05, .14, 4.7, c, s*1.12, y, -1.7) for s in (-1, 1) for y, c in ((1.4, BL), (2.9, CY))])
def kam3(): return kamyon("neon_copcu", "Gece temizlik kamyonu", "#1E8A4A", lambda m: [m.box(2.2, 2.2, 4.2, "#1E8A4A", 0, .95, -1.4, .08), m.prism([(-3.4, .95), (-4.5, 1.3), (-4.3, 3.0), (-3.4, 3.15)], 2.1, INK, "x", -1.05)]+[m.box(.05, .16, 4.0, YE, s*1.12, 1.9, -1.4) for s in (-1, 1)])
def tir(): return cekici("neon_tir", "Işık çizgili gece tırı", MOR, lambda m: [m.box(2.5, 2.9, 9.4, "#E6E8EE", 0, .95, -1.6, .05), m.box(1.8, .3, 8.8, INK, 0, .75, -1.6)]+[m.prism([(-6.1, 1.4), (2.9, 1.4), (2.9, 2.2), (-6.1, 3.1)], .05, MOR, "x", s*1.27-.025) for s in (-1, 1)]+[m.box(.06, .10, 9.0, c, s*1.29, y, -1.6) for s in (-1, 1) for y, c in ((1.1, PK), (3.6, CY))])
def m1(): return motor("gece_motoru", "Pembe gece motosikleti", "#C8287A", CY)
def m2(): return motor("kurye_motoru_n", "Sarı kurye motosikleti", SAR, INK, lambda m: [m.box(.62, .6, .6, INK, 0, 1.05, -.72, .04), m.box(.64, .06, .62, YE, 0, 1.2, -.72)])
def tek():
    """Tek dev tekerli elektrikli motosiklet."""
    m = V("tek_teker", "Tek tekerli elektrikli motor", 1500); m.lathe([(-.16, .62), (-.12, .74), (.12, .74), (.16, .62)], [INK, "#23262B", INK], 0, .74, 0, 20, "x", capcol=INK); [m.lathe([(s*.17-.02, .52), (s*.17+.02, .52)], CY, 0, .74, 0, 18, "x", capcol=INK) for s in (-1, 1)]; [m.box(.12, .22, 1.1, BEY, s*.26, .66, 0, .05) for s in (-1, 1)]; m.prism([(-.7, 1.2), (.5, 1.3), (.75, 1.65), (.3, 1.75), (-.2, 1.5), (-.9, 1.56)], .42, "#C8287A", "x", -.21); m.box(.38, .1, .7, INK, 0, 1.53, -.4, .03); m.tube([(-.36, 1.9, .4), (0, 1.78, .5), (.36, 1.9, .4)], .035, INK, 5); m.box(.26, .10, .05, HEAD, 0, 1.52, .74); m.box(.26, .08, .05, TAIL, 0, 1.44, -.88); m.tube([(.2, .4, -.2), (.55, 0, -.3)], .04, CEL, 4); return m
def kapsul():
    m = V("kapsul_arac", "Cam kapsül şehir aracı", 1500); m.prism([(-1.4, .5), (1.4, .5), (1.6, .9), (1.3, 1.1), (-1.3, 1.1), (-1.6, .9)], 1.6, BEY, "x", -.8, .05); m.prism([(-1.2, 1.1), (1.3, 1.1), (.7, 2.0), (-.7, 2.1)], 1.44, "#3A5A86", "x", -.72, .05); m.box(.12, .1, 1.5, INK, 0, 2.06, 0); [wh(m, .82, z, .34, .2, CEL) for z in (-1.05, 1.05)]; [m.box(.5, .08, .05, HEAD, s*.42, .82, 1.6) or m.box(.5, .08, .05, TAIL, s*.42, .82, -1.6) for s in (-1, 1)]; yan(m, -1.2, 1.2, .62, .81, CY); return m
def tuk():
    m = V("tuk_tuk", "Işıklı üç tekerli taksi", 1700); m.box(1.3, .8, 1.9, SAR, 0, .4, -.5, .06); m.prism([(.4, .45), (1.35, .45), (1.45, .9), (1.0, 1.5), (.4, 1.5)], 1.0, SAR, "x", -.5, .05); m.prism([(1.02, 1.5), (.62, 2.1), (.5, 2.1), (.5, 1.5)], .94, "#3A5A86", "x", -.47); [m.box(.07, .95, .07, INK, s*.6, 1.2, z) for s in (-1, 1) for z in (-1.35, .3)]; m.box(1.5, .14, 2.3, MOR, 0, 2.1, -.4, .05); [m.box(.05, .07, 2.2, PK, s*.76, 2.1, -.4) for s in (-1, 1)]; m.box(1.1, .5, .3, "#8A2A1E", 0, 1.2, -1.2, .05); m.box(1.1, .2, .7, "#8A2A1E", 0, 1.15, -.9, .04); wh(m, .62, -.95, .32, .18, CEL); m.lathe([(-.09, .32), (.09, .32)], INK, 0, .32, 1.0, 11, "x", capcol=CEL); m.lathe([(0, .16), (.08, .14)], HEAD, 0, 1.05, 1.36, 9, "z", capcol=HEAD); [m.box(.16, .12, .05, TAIL, s*.5, .8, -1.47) for s in (-1, 1)]; return m
def _cek(m):
    m.box(2.2, .16, 5.2, INK, 0, .86, -1.35, .03); [m.box(.12, .22, 5.2, "#D8621E", s*1.08, .92, -1.35, .02) for s in (-1, 1)]; m.box(2.0, 1.0, .5, "#D8621E", 0, .95, 1.0, .05)
    [m.tube([(s*.5, 1.0, -.3), (s*.22, 2.7, -3.5)], .09, SAR, 6) for s in (-1, 1)]; [m.tube([(s*.6, 1.0, -2.0), (s*.3, 2.15, -2.45)], .07, CEL, 6) for s in (-1, 1)]; m.box(.62, .2, .24, SAR, 0, 2.62, -3.5, .03)
    m.tube([(0, 2.62, -3.52), (0, 1.45, -3.62)], .03, CEL, 5); m.tube([(0, 1.45, -3.62), (.12, 1.32, -3.62), (.10, 1.18, -3.62), (-.06, 1.16, -3.62)], .045, KIR, 6)
    m.cyl(.26, .9, CEL, 0, 1.02, .35, 10); yan(m, -3.9, 1.2, 1.0, 1.15, CY); m.box(1.5, .16, .26, "#FFB347", 0, 2.92, 1.9, .03)
def cek(): return kamyon("neon_cekici", "Tepe lambalı çekici", "#D8621E", _cek, 4800)
ALL = [tk1, tk2, k1, k2, k3, k4, bus1, bus2, mini1, mini2, kam1, kam2, kam3, tir, m1, m2, tek, kapsul, tuk, cek]
