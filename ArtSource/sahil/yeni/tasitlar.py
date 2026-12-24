"""Sahilde duran araçlar ve denizdeki tekneler. Yarışa girmezler; marka ve kurum kimliği yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from deniz import *
from kis import yere
KREM, SARI = "#EFE3C4", "#F2C35A"
DT = lambda k, t, lim=3000: V(k, t, lim, "solid")
def _tahta(m, y, z=-1.4, xs=((-.3, MERCAN, WHITE), (.3, SARI, LACI))): [m.X.append(m.X[-1] @ m.at(x, y, z-1.1, rx=90).a) or sorf(m, 0, 0, 0, 2.3, c, d, w=.25) or m.X.pop() for x, c, d in xs]
def surf_minibus(): return kamp_minibus("surf_minibus", "Sörf minibüsü", TURKU, KREM, lambda m: [m.box(1.5, .06, .08, STEEL, 0, 2.18, z) for z in (-1.2, .2)]+[_tahta(m, 2.30, .5)])
def dondurma_kamyonu(): return minibus("dondurma_kamyonu", "Dondurma minibüsü", "#F2A08C", WHITE, lambda m: [m.lathe([(2.1, .06), (3.0, .42)], "#D9A35A", 0, 0, -.6, 10), m.blob(.45, "#F6EFD8", 0, 3.2, -.6, .04, 1), m.blob(.12, RED, 0, 3.7, -.6, 0, 0)])
def cankurtaran_pikap(): return pikap("cankurtaran_pikap", "Cankurtaran pikabı", "#E2452F", lambda m: [m.box(1.2, .14, .3, "#FFB347", 0, 1.86, .2, .03), simit(m, 0, 1.75, -2.3, .34), m.box(.5, .34, 1.4, SARI, -.4, 1.12, -1.6, .04)], rim=WHITE)
def plaj_cipi(): return acik_cip("plaj_cipi", "Üstü açık plaj cipi", SARI, lambda m: _tahta(m, 1.98, .1, ((0, TURKU, WHITE),)), seat=WHITE)
def cip_mavi(): return cip("cip_mavi", "Mavi kıyı cipi", "#2F7FA8", lambda m: [m.box(1.2, .10, 1.8, STEEL, 0, 2.02, -.9), m.box(.9, .3, .8, MERCAN, 0, 2.12, -1.1, .05)], WHITE)
def ustu_acik():
    def ek(m): pass
    return sivil("kiyi_klasik", "Pembe klasik", "klasik", "#F08A8A", roofcol=WHITE)
def kucuk_sari(): return sivil("kucuk_sari", "Sarı küçük araba", "kucuk", SARI)
def scooter(): return motor("scooter_sahil", "Nane rengi motosiklet", "#8FCFBE", WHITE)
def turist_otobusu(): return otobus_yeni("turist_otobusu", "Kıyı gezi otobüsü", TURKU, WHITE)
def tekne_romork():
    m = DT("tekne_romorku", "Römorkta sürat teknesi", 2400); [m.box(.12, .12, 5.4, STEEL, s*.7, .45, 0) for s in (-1, 1)]; m.tube([(-.7, .5, 2.6), (0, .5, 3.9), (.7, .5, 2.6)], .06, STEEL, 5); [m.box(1.6, .12, .12, STEEL, 0, .45, z) for z in (-2.4, -.6, 1.4)]; [wh(m, s*1.0, -.9, .36, .24) for s in (-1, 1)]; tekne(m, 5.4, 1.9, 1.0, WHITE, KREM, MERCAN, 0, .55); m.prism([(.5, 1.6), (.9, 1.6), (.4, 2.1), (.3, 2.08)], 1.4, GLASS, "x", -.7); m.box(1.2, .4, .5, MERCAN, 0, 1.25, -.5, .05); m.box(.4, .9, .4, DARK, 0, .9, -2.9, .05); return m
def karavan_plaj(): return cekme("karavan_plaj", "Çizgili plaj karavanı", KREM, TURKU)
# --- denizdekiler (y=0 su yüzü; gövde biraz altta başlar)
def yelkenli():
    m = DT("yelkenli", "Yelkenli", 1500); tekne(m, 7.4, 2.3, 1.15, WHITE, IS, LACI, 0, 0, 0, .7); m.box(1.3, .5, 2.4, WHITE, 0, 1.1, .3, .1); m.box(1.32, .18, 1.6, "#33485A", 0, 1.28, .3); yelken(m, 8.6, 3.4, "#FBF8F0", 1.1, .9, 0, MERCAN); return m
def yelkenli_mavi():
    m = DT("yelkenli_mavi", "Turkuaz yelkenli", 1500); tekne(m, 6.2, 2.1, 1.0, LACI, IS, WHITE, 0, 0, 0, .7); m.box(1.1, .4, 1.8, WHITE, 0, .95, .3, .1); yelken(m, 7.4, 2.9, "#BFE6E2", .95, .8, 0, TURKU); return m
def katamaran():
    m = DT("katamaran", "Katamaran", 1700); [tekne(m, 7.6, .95, 1.0, WHITE, WHITE, TURKU, 0, 0, s*1.9, .7) for s in (-1, 1)]; m.box(4.2, .25, 4.2, WHITE, 0, .95, -.7, .05); m.box(3.2, .9, 2.4, WHITE, 0, 1.2, -.9, .14); m.box(3.24, .34, 1.9, "#33485A", 0, 1.55, -.8); yelken(m, 9.4, 3.6, "#FBF8F0", 1.2, .9, 0, SARI); return m
def motoryat():
    m = DT("motoryat", "Motoryat", 2400); tekne(m, 13, 3.8, 2.0, WHITE, IS, LACI, 0, 0, 0, .86); m.prism([(-4.6, 2.0), (2.6, 2.0), (1.0, 3.5), (-4.0, 3.5)], 3.0, WHITE, "x", -1.5, .08); m.prism([(-4.0, 2.55), (2.0, 2.55), (1.35, 3.2), (-3.7, 3.2)], 3.04, "#33485A", "x", -1.52); m.prism([(-3.4, 3.5), (.4, 3.5), (-.5, 4.6), (-3.0, 4.6)], 2.4, WHITE, "x", -1.2, .08); m.prism([(-3.0, 3.85), (.1, 3.85), (-.4, 4.4), (-2.8, 4.4)], 2.44, "#33485A", "x", -1.22); m.box(1.8, .1, .6, WHITE, 0, 5.3, -2.0); [m.tube([(s*.8, 4.6, -2.4), (s*.7, 5.3, -2.0)], .05, WHITE, 4) for s in (-1, 1)]; [m.box(.03, .55, .03, STEEL, s*(1.75-.22*max(0, i-2)), 2.0+.09*max(0, i-2), 1.6+.75*i) for s in (-1, 1) for i in range(6)]; return m
def surat_teknesi(): m = DT("surat_teknesi", "Sürat teknesi", 1500); tekne(m, 6.4, 2.1, 1.05, MERCAN, KREM, WHITE, 0, 0, 0, .9); m.prism([(.4, 1.05), (1.1, 1.05), (.4, 1.7), (.3, 1.68)], 1.7, GLASS, "x", -.85); [m.box(1.3, .45, .5, KREM, 0, .8, z, .06) for z in (-.6, -1.7)]; person(m, -.35, -.2, .6, TURKU, hat=WHITE); m.box(.5, .9, .4, DARK, 0, .5, -3.3, .05); [m.blob(r, KOPUK, x, .1, z, .15, 0, (1.2, .5, 1.4)) for r, x, z in ((.6, -.8, -3.9), (.6, .8, -3.9), (.7, 0, -4.8))]; return m
def balikci():
    m = DT("balikci_teknesi", "Balıkçı teknesi", 2200); tekne(m, 9.4, 3.2, 1.9, "#2F7FA8", IS2, WHITE, 0, 0, 0, .8); m.box(2.2, 2.0, 2.6, WHITE, 0, 1.7, -1.4, .08); m.box(2.24, .7, 2.3, "#33485A", 0, 2.6, -1.3); m.box(2.6, .18, 3.0, MERCAN, 0, 3.7, -1.4, .04); m.cyl(.10, 5, KAZIK, 0, 1.8, 1.2, 7); m.tube([(0, 3.4, 1.2), (0, 5.8, 3.8)], .06, KAZIK, 5); m.tube([(0, 3.4, 1.2), (0, 5.4, -2.6)], .06, KAZIK, 5); m.tube([(0, 6.7, 1.2), (0, 5.8, 3.8)], .02, DARK, 3); [m.box(.7, .4, .5, c, x, 1.7, 2.0, .02) for x, c in ((-.6, IS), (.4, TURKU))]; [simit(m, s*1.14, 2.2, -1.4, .3, "x") for s in (-1, 1)]; [m.blob(.2, "#F08A3A", s*1.55, 1.3, z, 0, 1) for s in (-1, 1) for z in (-2.4, 0, 1.6)]; return m
def jetski(): m = DT("jet_ski", "Jet ski", 1200); tekne(m, 3.0, 1.0, .62, SARI, DARK, WHITE, 0, 0, 0, .85); m.box(.42, .4, 1.1, DARK, 0, .55, -.5, .05); m.prism([(.2, .6), (1.1, .6), (.5, 1.1), (.2, 1.1)], .7, SARI, "x", -.35, .04); m.box(.8, .05, .05, DARK, 0, 1.18, .3); person(m, 0, -.35, .45, MERCAN, leg=LACI, arm=0); [m.blob(r, KOPUK, x, .1, z, .15, 0, (1, .5, 1.3)) for r, x, z in ((.4, -.4, -1.9), (.4, .4, -1.9), (.35, 0, -2.6))]; return m
def muz_bot(): m = DT("muz_bot", "Muz bot", 1200); m.tube([(0, .34, -2.6), (0, .28, -1.6), (0, .28, 1.4), (0, .7, 2.5)], [.12, .36, .36, .12], YEL, 9); [m.tube([(s*.6, .16, -2.0), (s*.6, .16, 1.4), (s*.45, .4, 2.1)], [.20, .20, .08], "#F6DC6A", 7) for s in (-1, 1)]; [sitter(m, 0, .55, z) for z in (-1.5, -.5, .5)]; return m
def samandira(): m = DT("samandira", "Kırmızı şamandıra", 800); m.lathe([(0, .85), (.5, .95), (.8, .7)], RED, n=12); [m.tube([(.6*math.cos(a), .8, .6*math.sin(a)), (.16*math.cos(a), 2.6, .16*math.sin(a))], .05, WHITE, 4) for a in (0, 1.57, 3.14, 4.71)]; m.lathe([(2.6, .24), (3.0, .24), (3.15, .05)], ["#FFE08A", RED], n=9); m.lathe([(1.6, .44), (1.75, .40)], WHITE, n=10); return m
def heli_sahil(): return heli("helicopter", "Kıyı helikopteri", "#E2452F", WHITE)
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (surf_minibus, dondurma_kamyonu, cankurtaran_pikap, plaj_cipi, cip_mavi, ustu_acik, kucuk_sari, scooter, turist_otobusu, tekne_romork, karavan_plaj, yelkenli, yelkenli_mavi, katamaran, motoryat, surat_teknesi, balikci, jetski, muz_bot, samandira, heli_sahil)]
