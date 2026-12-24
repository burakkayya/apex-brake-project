"""Yer altında duran keşif araçları, maden trenleri, tekneler, delgi araçları. Marka ve kurum kimliği yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from magara import dekovil, rayi, teker, TUR, MOR, PEM, KEH, SU, disk, fener, kristal, GLASSB, AHS
from deniz import tekne
from halk import lattice
KIR, SAR, BEY, INK, CEL, OR, MAVI, YES, TK, PET = "#D0382B", "#F2B91E", "#F1F0EC", "#17191D", "#8A929B", "#E8761A", "#2C64B8", "#2E8B5A", "#18A89A", "#1E6E78"
def isik(m, y, z, n=4, w=1.3): m.box(w, .10, .12, INK, 0, y, z-.04); [m.box(w/n*.72, .16, .05, HEAD, -w/2+w*(i+.5)/n, y-.02, z+.04) for i in range(n)]
def cip1(): return cip("cip_kesif", "Turkuaz keşif cipi", TK, lambda m: [m.box(1.2, .12, 1.4, INK, 0, 1.98, -.4), isik(m, 2.1, .45)], BEY)
def cip2(): return acik_cip("cip_acik_y", "Açık mağara cipi", OR, lambda m: isik(m, 1.72, .35))
def k44(): return kutu4x4("arazi_4x4_y", "Mor arazi aracı", "#6E2FC0", BEY, lambda m: isik(m, 2.12, .6))
def pk(): return pikap("pikap_kristal", "Kristal taşıyan pikap", BEY, lambda m: [kristal(m, 0, -1.4, .9, 1.1, TUR, 6, .5), kristal(m, .4, -1.9, .9, .7, MOR, 3), isik(m, 1.86, .1)])
def pk2(): return pikap("pikap_fener", "Kırmızı bakım pikabı", KIR, lambda m: [m.box(1.3, .7, 1.5, "#8A5A34", 0, .85, -1.5, .03), fener(m, .3, 1.55, -1.4, 1.0), fener(m, -.3, 1.55, -1.6, 1.0)])
def kam1(): return kamyon("kristal_kamyonu", "Kristal kamyonu", PET, lambda m: [m.prism([(-4.1, .95), (.5, .95), (.7, 2.1), (-4.3, 2.1)], 2.3, PET, "x", -1.15)]+[kristal(m, x, z, 1.7, k, c, 4, .3) for x, z, k, c in ((-.5, -3.4, 1.4, TUR), (.5, -2.6, 1.7, MOR), (-.4, -1.6, 1.5, TUR), (.4, -.6, 1.3, PEM))])
def kam2(): return kamyon("sondaj_kamyonu", "Dik kuleli sondaj kamyonu", OR, lambda m: [m.box(2.2, .3, 4.8, INK, 0, .9, -1.8), m.box(1.8, 1.2, 1.3, OR, 0, 1.2, -.3, .05), m.box(1.4, .2, .1, SAR, 0, 1.7, .36), lattice(m, 0, -3.3, 6.4, 1.1, SAR, 1.2, .06, 6), m.box(1.3, .3, 1.3, INK, 0, 7.5, -3.3, .04), m.box(.8, .7, .8, "#C8281E", 0, 5.0, -3.3, .05), m.lathe([(.5, .11), (5.0, .11)], CEL, 0, 0, -3.3, 7)]+[m.lathe([(0, .34), (.07, .34)], CEL, 0, .7+.42*q, -3.3, 9) for q in range(10)]+[m.lathe([(-3.0, .09), (-1.1, .09)], CEL, x, 1.45, 0, 6, "z") for x in (-.75, .75)]+[m.box(.24, .9, .24, CEL, s*1.15, 0, -3.9) or m.box(.5, .1, .5, INK, s*1.15, 0, -3.9) for s in (-1, 1)])
def kam3(): return kamyon("su_tankeri_y", "Temiz su tankeri", MAVI, lambda m: [m.lathe([(-4.0, .5), (-3.8, 1.1), (.4, 1.1), (.6, .5)], [BEY, "#BFE8F0", BEY], 0, 2.15, 0, 14, "z", capcol=CEL), m.box(1.7, .3, 4.6, INK, 0, .8, -1.6)])
def tir(): return cekici("tir_cark", "Su çarkı taşıyan tır", KIR, lambda m: [m.box(2.4, .3, 9.4, "#2B2F35", 0, .85, -1.6), m.tube([(0, 2.7+1.5*math.sin(a), -2.6+1.5*math.cos(a)) for a in [2*math.pi*i/14 for i in range(14)]], .12, AHS[0], 5, closed=True)]+[m.tube([(0, 2.7, -2.6), (0, 2.7+1.5*math.sin(a), -2.6+1.5*math.cos(a))], .08, AHS[1], 4) for a in [math.pi*i/4 for i in range(8)]]+[m.box(1.6, 1.0, 1.6, AHS[1], 0, 1.15, z, .04) for z in (.8, -5.2)])
def mini(): return minibus("kesif_minibusu", "Mağaracılar minibüsü", SAR, INK)
def mini2(): return kamp_minibus("kamp_minibusu_y", "Turkuaz kamp minibüsü", TK, BEY)
def quad1(): return quad("dort_teker_y", "Turuncu dört teker", OR)
def quad2(): return quad("dort_teker_mor", "Mor dört teker", "#7A34C8")
def moto(): return motor("motosiklet_y", "Sarı arazi motosikleti", SAR, INK)
def kapsul():
    """Cam kubbeli tekerlekli keşif kapsülü."""
    m = V("kesif_kapsulu", "Cam kubbeli keşif kapsülü", 1900); m.lathe([(0, .7), (.3, 1.25), (1.0, 1.35), (1.3, 1.2)], [INK, SAR, SAR], 0, .55, 0, 14); m.lathe([(0, 1.15), (.5, 1.0), (.9, .6), (1.05, .06)], ["#6FC4D8", "#86D2E2", "#A6E2EE"], 0, 1.85, 0, 12); [m.tube([(1.17*math.cos(a), 1.85, 1.17*math.sin(a)), (1.0*math.cos(a), 2.37, 1.0*math.sin(a)), (0, 2.93, 0)], .05, SAR, 4) for a in [math.pi*i/3 for i in range(6)]]; [wh(m, 1.15, z, .5, .4, SAR) for z in (-1.15, 1.15)]; [m.box(.3, .24, .1, HEAD, s*.45, 1.05, 1.30) for s in (-1, 1)]; m.tube([(.6, 1.4, 1.1), (.8, 1.2, 1.9), (.6, .8, 2.3)], .07, CEL, 5); m.box(.3, .1, .3, CEL, .6, .66, 2.3); return m
def denizalti():
    """Küçük sarı araştırma dalgıç aracı, tekerlekli kızakta."""
    m = V("dalgic_araci", "Sarı araştırma dalgıcı", 1900); m.box(1.9, .2, 4.6, INK, 0, .5, 0); wh(m, .95, -1.5, .4, .26, CEL); wh(m, .95, 1.3, .4, .26, CEL); [m.box(1.6, .5, .2, KIR, 0, .7, z) for z in (-1.2, 1.2)]; m.lathe([(-2.2, .35), (-1.4, .95), (1.2, 1.0), (1.7, .8)], [SAR, SAR, OR], 0, 1.9, 0, 14, "z", capcol=SAR); m.lathe([(1.7, .78), (2.1, .6), (2.3, .2)], "#6FC4D8", 0, 1.9, 0, 12, "z", capcol="#86D2E2"); m.box(.9, .7, 1.0, SAR, 0, 2.7, -.2, .1); m.lathe([(0, .34), (.1, .3)], INK, 0, 3.4, -.2, 9); [m.prism([(-2.2, 1.9), (-1.6, 1.9), (-1.9, 2.9 if s > 0 else .95), (-2.4, 2.9 if s > 0 else .95)], .1, OR, "x", -.05) for s in (-1, 1)]; [m.box(.24, .24, .3, HEAD, s*.75, 1.2, 1.3) for s in (-1, 1)]; [m.lathe([(-.05, .3), (.05, .3)], INK, s*1.0, 1.95, .2, 9, "x", capcol="#6FC4D8") for s in (-1, 1)]; return m
def tren(k, t, c, y1, y2):
    m = V(k, t, 2400); rayi(m, 10); m.box(2.6, 1.0, 1.3, c, 3.0, .8, 0, .06); m.box(1.1, .9, 1.3, INK, 2.5, 1.7, 0, .05); m.box(.9, .55, 1.34, GLASSB, 2.5, 1.95, 0); m.box(1.4, .1, 1.5, c, 2.5, 2.6, 0, .03); m.lathe([(0, .22), (.1, .2)], HEAD, 4.30, 1.3, 0, 9, "x", capcol=HEAD); [teker(m, x, .75, .32) for x in (2.2, 3.8)]; [dekovil(m, x, 0, .24, q, y) for x, q, y in ((.2, INK, y1), (-1.9, c, y2), (-4.0, INK, y1))]; [m.box(.5, .1, .14, INK, x, .75, 0) for x in (1.45, -.85, -2.95)]; return m
def tr1(): return tren("kristal_treni", "Turkuaz kristal treni", TK, TUR, MOR)
def tr2(): return tren("ametist_treni", "Kırmızı ametist treni", KIR, MOR, PEM)
def dekduz():
    m = V("drezin", "Kollu drezin", 1300); rayi(m, 5); [m.lathe([(s*.72-.05, .3), (s*.72+.05, .3)], INK, x, .75, 0, 10, "z", capcol=CEL) for s in (-1, 1) for x in (-.8, .8)]; m.box(2.6, .16, 1.6, AHS[1], 0, 1.0, 0, .03); m.prism([(-.35, 1.16), (.35, 1.16), (.1, 2.1), (-.1, 2.1)], .3, KIR, "z", -.15); m.tube([(-1.1, 2.4, 0), (1.1, 1.9, 0)], .06, CEL, 5); [m.tube([(x, y, -.45), (x, y, .45)], .05, INK, 5) for x, y in ((-1.1, 2.4), (1.1, 1.9))]; fener(m, 1.1, 1.16, .5, 1.0, HEAD); return m
def tekne_(): m = V("kesif_teknesi", "Kırmızı keşif teknesi", 1500); disk(m, 4.0, SU[0], 0, 0, 0, .8); tekne(m, 5.6, 1.9, 1.0, KIR, y=.05); m.box(1.2, 1.2, 1.3, BEY, 0, .7, -.4, .04); m.box(1.24, .5, 1.1, GLASSB, 0, 1.2, -.4); m.box(1.4, .1, 1.6, INK, 0, 1.9, -.4, .03); isik(m, 2.1, .3); fener(m, 0, .95, 1.9, 1.1); return m
ALL = [cip1, cip2, k44, pk, pk2, kam1, kam2, kam3, tir, mini, mini2, quad1, quad2, moto, kapsul, denizalti, tr1, tr2, dekduz, tekne_]
