"""Ormanda yol kenarında duran araçlar. Yarışa girmezler; marka ve kurum kimliği yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from orman import tomruk, KABUK, KABUK2, KUTUK, KESIT, ist
YES, OR, KREM = "#2F5D50", "#E8622A", "#F0E6D2"
def istif_z(m, z0, L, y, r=.32, w=3, k=3): [tomruk(m, r, L, (i-(w-1-(j % 2))/2)*r*2.04, y+r+j*r*1.76, z0, "z", [KABUK, "#7A5638", KABUK2][(i+j) % 3]) for j in range(k) for i in range(w-(j % 2))]
def tomruk_kamyonu():
    def ek(m): [m.box(.14, 1.9, .14, DARK, s*1.12, .85, z) for s in (-1, 1) for z in (-3.6, -1.4, .9)]; istif_z(m, -4.5, 5.7, .95)
    return kamyon("tomruk_kamyonu", "Tomruk kamyonu", YES, ek)
def tomruk_tiri():
    def ek(m): m.box(2.2, .24, 9.6, "#3A4047", 0, .95, -1.6); [m.box(.14, 2.0, .14, OR, s*1.14, 1.1, z) for s in (-1, 1) for z in (-5.6, -3.2, -.8, 1.6, 2.9)]; istif_z(m, -6.6, 9.8, 1.18, .34, 3, 4)
    return cekici("tomruk_tiri", "Uzun tomruk tırı", "#A5322B", ek)
def kereste_kamyonu():
    def ek(m): [m.box(2.1, .15, 4.8, ["#E0B474", "#D0A060", "#E9C48A"][k % 3], 0, .95+.17*k, -1.4) for k in range(8)]; [m.box(2.16, 1.42, .08, OR, 0, .93, z) for z in (-3.0, .2)]
    return kamyon("kereste_kamyonu", "Kereste kamyonu", YEL, ek)
def destek_orman():
    def ek(m): m.box(2.4, 2.5, 5.2, KREM, 0, .9, -1.3, .05); sidebox(m, 5.0, .6, YES, -1.3, 1.2, 1.205, .012); sidebox(m, 5.0, .16, OR, -1.3, 1.95, 1.205, .012); [m.lathe([(0, .44), (.24, .44)], TIRE, x, 3.4, z, 14, capcol=LG) for x, z in ((-.5, -2.6), (.5, -2.6))]; m.box(1.6, .5, 1.0, YES, 0, 3.4, .0, .05)
    return kamyon("destek_orman", "Servis kamyonu", KREM, ek, 5200)
def bekci_cipi(): return cip("bekci_cipi", "Orman bekçisi cipi", YES, lambda m: [m.box(1.1, .12, .25, "#FFB347", 0, 2.04, .1, .03), m.box(1.3, .26, 1.2, "#8A5A30", 0, 2.02, -1.0, .04)], KREM)
def gezi_cipi(): return acik_cip("gezi_orman", "Üstü açık arazi cipi", "#A5322B", lambda m: m.box(.9, .3, .4, "#3E5A3A", 0, 1.14, -1.6, .04))
def pikap_odun(): return pikap("pikap_odun", "Odun yüklü pikap", "#3E7F8A", lambda m: [m.cyl(.15, 1.5, [KABUK, "#7A5638"][(i+j) % 2], -.75, 1.12+.27*j, -2.35+.31*i, 6, axis="x", capcol=KESIT) for j in range(3) for i in range(5-(j % 2))])
def pikap_eski(): return pikap("pikap_eski", "Eski kırmızı pikap", "#A5322B", lambda m: [m.box(.6, .5, .5, "#C29A5E", x, 1.12, z, .02) for x, z in ((-.4, -1.9), (.35, -1.5), (-.3, -1.2))], rim=KREM)
def kamp_minibus_(): return kamp_minibus("kamp_minibus_orman", "Yeşil kamp minibüsü", "#5F8A4A", KREM, lambda m: m.box(1.3, .3, 1.8, OR, 0, 2.16, -.4, .06))
def okul_otobusu(): return otobus("gezi_otobusu", "Sarı gezi otobüsü", YEL, WHITE)
def karavan(): return cekme("karavan_orman", "Ahşap şeritli karavan", KREM, "#8A5E36")
def kutu_arazi(): return kutu4x4("kutu_arazi", "Tavan çadırlı arazi aracı", "#6E7F4A", KREM, lambda m: m.prism([(-1.4, 2.2), (.5, 2.2), (.4, 2.5), (-.4, 3.1), (-1.3, 2.5)], 1.4, OR, "x", -.7))
def motor_(): return motor("motor_orman", "Orman motosikleti", YES, KREM)
def quad_(): return quad("quad_orman", "Dört teker orman motoru", OR)
def kepce_(): return kepce("kepce_orman", "Yol açma kepçesi", YEL)
def sedan(): return sivil("steysin_orman", "Kanolu steyşın", "steysin", "#2C64B8", lambda m: m.rings([[(x+.36*w*math.cos(a), 1.62+.34*math.sin(a), z) for a in [math.pi*k/6 for k in range(7)]] for z, w, x in ((-2.0, .1, 0), (-1.3, .8, 0), (0, 1, 0), (1.0, .8, 0), (1.6, .1, 0))], ["#C8332B", "#D8453A", "#D8453A", "#C8332B"], capcol="#C8332B"))
def istifci():
    """Kıskaçlı tomruk toplama aracı."""
    m = V("istifci", "Kıskaçlı tomruk aracı", 4200); m.box(2.0, .9, 5.6, YEL, 0, .9, -.4, .08); [wh(m, s*1.15, z, .78, .55, YEL) for s in (-1, 1) for z in (-2.2, 1.6)]; m.box(1.5, 1.7, 1.7, YEL, 0, 1.8, .7, .08); m.box(1.3, 1.1, .05, GLASS, 0, 2.2, 1.56); [m.box(.05, 1.0, 1.3, GLASS, s*.76, 2.25, .7) for s in (-1, 1)]; m.box(1.7, .16, 1.9, DARK, 0, 3.5, .7, .04); m.box(1.7, .8, 1.6, "#3A4047", 0, 1.8, -1.5, .06); m.cyl(.09, .9, STEEL, .6, 2.6, -1.2, 7)
    m.tube([(0, 1.8, -.3), (0, 4.2, .3), (0, 4.6, 2.4), (0, 3.0, 3.9)], [.18, .17, .14, .12], OR, 6); [m.tube([(s*.1, 3.0, 3.9), (s*.65, 2.6, 3.9), (s*.35, 1.9, 3.9)], .08, DARK, 5) for s in (-1, 1)]; tomruk(m, .40, 4.4, -2.2, 2.35, 3.9); both_ = [m.box(.3, .18, .05, HEAD, s*.6, 1.3, 2.42) for s in (-1, 1)]; [m.box(.24, .16, .05, TAIL, s*.7, 1.3, -3.22) for s in (-1, 1)]; return m
ALL = [tomruk_kamyonu, tomruk_tiri, kereste_kamyonu, destek_orman, bekci_cipi, gezi_cipi, pikap_odun, pikap_eski, kamp_minibus_, okul_otobusu, karavan, kutu_arazi, motor_, quad_, kepce_, sedan, istifci]
