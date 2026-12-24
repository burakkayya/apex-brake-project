"""Kanyon kenarında duran araçlar. Marka ve kurum kimliği yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from ray import dizel, dekovil, rayi, KOR, AHS
TK, KIR, SAR, BEY, INK, CEL, OR, YSL, KREM = "#0FA3A3", "#D0382B", "#F2B91E", "#F1F0EC", "#17191D", "#8A929B", "#E8622A", "#1F7A5C", "#EFE0C2"
def bot(m, y, c=OR): P = [(.8*math.cos(a), y+.2*abs(math.sin(a))**6, -.3+1.7*math.sin(a)) for a in [2*math.pi*i/14 for i in range(14)]]; m.tube(P, .28, c, 6, closed=True); m.prism([(x*.9, -z*.95) for x, _, z in P], .08, INK, "y", y-.1)
def cip_a(): return acik_cip("cip_acik_k", "Turkuaz açık cip", TK)
def cip_b(): return cip("cip_kanyon", "Turuncu keşif cipi", OR, lambda m: [m.box(1.3, .3, 1.4, INK, 0, 1.95, -.6, .05), m.box(.6, .3, .8, SAR, -.2, 2.2, -.6, .05)])
def rafting_minibus(): return minibus("rafting_minibusu", "Bot taşıyan minibüs", BEY, TK, lambda m: bot(m, 2.65))
def kamp(): return kamp_minibus("kamp_kanyon", "Kızıl kamp minibüsü", "#C9563C", KREM)
def tur(): return otobus("tur_otobusu_k", "Krem tur otobüsü", KREM, "#C9563C")
def karavan(): return cekme("karavan_kanyon", "Turuncu şeritli karavan", BEY, OR)
def tomruk():
    def ek(m): m.box(2.4, .3, 9.4, INK, 0, .8, -1.6); [m.lathe([(-6.2, .36), (2.8, .34)], "#6E4E36", -.72+.72*i+.36*(j % 2), 1.45+.62*j, 0, 9, "z", capcol="#D9B27C") for j in range(3) for i in range(3-j)]; [m.box(.14, 1.9, .14, CEL, s*1.2, 1.1, z) for s in (-1, 1) for z in (-5.4, -1.6, 2.2)]
    return cekici("tir_tomruk", "Tomruk taşıyan tır", YSL, ek)
def kaya_kam(): return kamyon("kamyon_kaya", "Kızıl kaya kamyonu", SAR, lambda m: [m.prism([(-3.9, .95), (.5, .95), (.8, 2.3), (-4.1, 2.3)], 2.3, SAR, "x", -1.15), m.box(1.9, .1, 4.2, INK, 0, 2.25, -1.6)]+[m.blob(.62, ["#C9683C", "#B5552F", "#D98A52"], x, 2.45, z, .2, 0, (1.2, .8, 1.1)) for x in (-.5, .5) for z in (-3.2, -2.1, -1.0, -.1)])
def su(): return kamyon("su_kamyonu_k", "Mavi su kamyonu", "#2F86C4", lambda m: [m.lathe([(-3.9, .7), (-3.7, 1.05), (.4, 1.05), (.6, .7)], ["#2F86C4", BEY, "#2F86C4"], 0, 2.0, 0, 14, "z", capcol="#2F86C4"), m.box(1.6, .3, 4.4, INK, 0, .8, -1.6), m.cyl(.3, .25, CEL, 0, 3.0, -1.6, 9)])
def pikap_a(): return pikap("pikap_kano", "Kanolu pikap", "#8E2430", lambda m: [m.lathe([(-2.3, .05), (-1.4, .28), (1.4, .28), (2.3, .05)], c, x, 2.05, -.6, 8, "z") for x, c in ((-.32, SAR), (.32, TK))]+[m.box(1.5, .07, .08, INK, 0, 1.8, z) for z in (.1, -1.4)]+[m.box(.08, .7, .08, INK, s*.7, 1.1, -1.4) for s in (-1, 1)])
def pikap_b(): return pikap("pikap_saman", "Saman balyalı pikap", KREM, lambda m: [m.box(.72, .5, .9, "#E0BC4E", x, y, z, .05) for x, y, z in ((-.38, 1.14, -1.9), (.38, 1.14, -1.9), (-.38, 1.14, -1.0), (.38, 1.14, -1.0), (0, 1.64, -1.5))])
def dort(): return kutu4x4("kutu4x4_kanyon", "Zeytin yeşili arazi aracı", "#7A8A3A", INK)
def quad_(): return quad("quad_kanyon", "Turkuaz dört teker", TK)
def mot(): return motor("motor_kanyon", "Krem gezgin motosikleti", KREM, INK, lambda m: [m.box(.24, .32, .44, AHS[1], s*.33, .55, -.62, .04) for s in (-1, 1)])
def heli_(): return heli("heli_kanyon", "Kanyon turu helikopteri", KIR, KREM)
def klasik(): return sivil("coupe_kanyon", "Kızıl klasik coupe", "klasik", "#B5392B")
def stey(): return sivil("steysin_kanyon", "Ahşap yanlı steyşın", "steysin", "#8A5A34", lambda m: [m.box(.8, .28, 1.1, OR, 0, 1.50, -.6, .06)])
def kepce_(): return kepce("kepce_kanyon", "Turuncu kepçe", OR)
def dizel_(): m = V("dizel_lokomotif", "Turuncu dizel lokomotif", 2600); rayi(m, 9.6); dizel(m); return m
def dekovil_():
    m = V("ray_araci", "El pompalı ray aracı", 1600); rayi(m, 4.4); m.box(2.6, .2, 1.8, AHS[0], 0, .95, 0, .03); [m.lathe([(s*.72-.06, .3), (s*.72+.06, .3)], INK, x, .75, 0, 10, "z", capcol=CEL) for s in (-1, 1) for x in (-.8, .8)]; m.prism([(-.35, 1.15), (.35, 1.15), (.12, 2.1), (-.12, 2.1)], .3, KIR, "z", -.15); m.tube([(-1.1, 1.85, 0), (1.1, 2.35, 0)], .05, INK, 5); [m.tube([(x, y, -.45), (x, y, .45)], .045, AHS[1], 5) for x, y in ((-1.1, 1.85), (1.1, 2.35))]; m.box(.7, .5, .7, AHS[2], -.6, 1.15, -.4, .03); return m
ALL = [cip_a, cip_b, rafting_minibus, kamp, tur, karavan, tomruk, kaya_kam, su, pikap_a, pikap_b, dort, quad_, mot, heli_, klasik, stey, kepce_, dizel_, dekovil_]
