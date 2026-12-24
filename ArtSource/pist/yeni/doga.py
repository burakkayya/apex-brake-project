"""Pist çevresi: koru, çim tepeler, çitler, çiçekler."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cevre import *
D = lambda k, t, lim=1800, tough="topple": M(k, t, "doğa", tough, lim)
DEEP, LIME, GOLD, RUST = ["#5D8C38", "#447330", "#305A29", "#21421F"], ["#93A93A", "#74902F", "#567526", "#3B561E"], ["#E0A736", "#C98A28", "#A56B20", "#7A4E1B"], ["#C65E34", "#A84A2A", "#873822", "#64291B"]
def mese(): m = D("mese", "Meşe", 2600); tree(m, 7.4, 3.0, DEEP, n=9, bare=.36, tr=.30); return m
def ihlamur(): m = D("ihlamur", "Ihlamur"); tree(m, 6.6, 2.1, LIME, n=7, bare=.34, flat=1.1); return m
def kayin(): m = D("kayin", "Kayın"); tree(m, 8.2, 2.0, LEAF, "#8C8A80", n=7, bare=.44, flat=1.0); return m
def hus():
    m = D("hus", "Huş", 1900); tree(m, 7.2, 1.5, LIME, "#E6E2D6", n=6, bare=.44, flat=1.1, tr=.12); [m.box(.13, .05, .27, "#2B2F35", 0, .5+.5*i, 0) for i in range(5)]; return m
def kavak(): m = D("kavak", "Kavak", 900); m.cyl(.16, 1.4, TRUNK, n=7); [m.blob(r, DEEP, m.rnd.uniform(-.1, .1), y, m.rnd.uniform(-.1, .1), .12, 1, (1, 1.35, 1)) for r, y in ((.85, 2.0), (1.0, 3.6), (.95, 5.2), (.8, 6.8), (.5, 8.1))]; return m
def kavak_sirasi(): 
    m = D("kavak_sirasi", "Kavak sırası", 3400, "solid")
    for q in range(4): x = -4.8+3.2*q; k = m.rnd.uniform(.88, 1.1); m.cyl(.16, 1.4, TRUNK, x, 0, 0, 6); [m.blob(r*k, DEEP if q % 2 else LEAF, x+m.rnd.uniform(-.1, .1), y*k, m.rnd.uniform(-.1, .1), .12, 1, (1, 1.35, 1)) for r, y in ((.85, 2.0), (1.0, 3.6), (.95, 5.2), (.8, 6.8), (.5, 8.1))]
    return m
def cam_genc(): m = D("cam_genc", "Genç çam", 700); pine(m, 4.4, 1.3, tiers=3); return m
def cam_buyuk(): m = D("cam_buyuk", "Yüksek çam", 1100); pine(m, 9.6, 2.3, tiers=5); return m
def cam_obek(): m = D("cam_obek", "Çam öbeği", 2600, "solid"); [pine(m, h, r, x=x, z=z, tiers=4) for h, r, x, z in ((8, 1.9, 0, 0), (6.2, 1.6, 2.4, .7), (5.2, 1.4, -2.1, .9))]; return m
def akcaagac(): m = D("akcaagac", "Kızıl akçaağaç"); tree(m, 6, 2.0, RUST, n=7, bare=.36); return m
def altin_agac(): m = D("altin_agac", "Altın yapraklı ağaç"); tree(m, 5.6, 1.8, GOLD, n=6, bare=.38); return m
def koru(): m = D("koru", "Koru öbeği", 5200, "solid"); tree(m, 6.8, 2.2, DEEP, n=6, x=-2.2); tree(m, 5.8, 1.9, LEAF, n=6, x=1.7, z=1.0); tree(m, 7.6, 2.0, LIME, n=6, x=1.2, z=-2.2); bush(m, .8, x=-.4, z=2.2); bush(m, .6, DEEP, x=3.4, z=2.4); return m
def cali_uzun(): m = D("cali_uzun", "Uzun çalı sırası", 1600, "break"); [m.blob(m.rnd.uniform(.55, .85), LEAF if i % 2 else DEEP, -2.6+.66*i, .42, m.rnd.uniform(-.15, .15), .14, 1, (1.1, .9, 1), flat=0) for i in range(9)]; return m
def cali_cicek(): m = D("cali_cicek", "Sarı çiçekli çalı", 1300, "break"); bush(m, .75, LEAF, flower="#F6C62C"); return m
def cit_duz(): m = D("cit_duz", "Budanmış uzun çit", 1100, "break"); m.box(4, .9, .7, LEAF[2], 0, 0, 0, .08, LEAF[1]); hedge(m, 4.0, 1.02, .82); return m
def cicek_yatak():
    m = D("cicek_yatak", "Renkli çiçek yatağı", 2600, "break"); m.prism([(x, z) for x, z in rrect(4.6, 1.6, .5, 3)], .18, CONC, "y", 0, .03); m.prism([(x, z) for x, z in rrect(4.3, 1.3, .45, 3)], .04, "#5A4030", "y", .18); R = m.rnd
    for i in range(60): x, z = R.uniform(-2.0, 2.0), R.uniform(-.5, .5); m.cyl(.014, .22, "#5C8A35", x, .2, z, 3); m.blob(.09, ("#D2362C", "#F3F1EC", "#1F6FB8", "#F2B91E")[int((x+2)/1.01) % 4], x, .46, z, .1, 0, (1, .7, 1))
    return m
def cim_tepe(): m = D("cim_tepe", "Çim tepe", 900, "solid"); m.blob(5, ["#7C9A3C", "#66862F", "#557728"], 0, .2, 0, .05, 2, (1.4, .36, .9), flat=0); [grass(m, 8, .4, .4, x=x, z=z, y=y) for x, z, y in ((-3, 1.5, 1.2), (2, 2, 1.1), (4, -1, .9))]; return m
def cim_set(): m = D("cim_set", "Çim set ve lastik sırası", 1700, "break"); m.prism([(-1.4, 0), (1.4, 0), (.5, .9), (-.5, .9)], 6, "#6E8E34", "x", -3); [m.lathe([(0, .30), (.24, .30)], WHITE if i % 2 else "#24262B", -2.8+.62*i, 0, 1.75, 10, capcol="#33363C") for i in range(10)]; return m
def cayir(): m = D("cayir", "Çayır otu", 700, "break"); [grass(m, 8, .55, .5, x=x, z=z, col=("#8FA83E", "#6F8C2F")) for x, z in ((-.6, 0), (.5, .3), (0, -.6))]; [m.blob(.06, c, x, .5, z, 0, 0) for x, z, c in ((-.4, .2, WHITE), (.3, -.2, "#F2B91E"), (.7, .4, WHITE), (-.7, -.4, "#F2B91E"))]; return m
def kaya_pist(): m = D("kaya_pist", "Yosunlu kaya", 600, "break"); rock(m, 1.1); rock(m, .55, x=1.1, z=.4); m.blob(.5, LIME, -.2, 1.0, 0, .1, 1, (1.2, .35, 1)); return m
def gol():
    m = D("gol", "Süs göleti", 1500, "solid"); m.prism([(x, z) for x, z in rrect(8, 5, 2.2, 4)], .14, "#A9A294", "y", 0, .03); m.prism([(x*.94, z*.90) for x, z in rrect(8, 5, 2.2, 4)], .03, "#3E8FA8", "y", .13); [rock(m, r, x=x, z=z) for r, x, z in ((.5, -3.6, .8), (.35, -3.2, 1.8), (.6, 3.4, -1.4))]; [m.cyl(.03, 1.2, "#6F8C2F", 2.6+.12*i, .1, 1.5+.1*(i % 3), 4) or m.cyl(.06, .26, "#6A4A34", 2.6+.12*i, 1.2, 1.5+.1*(i % 3), 5) for i in range(7)]; [m.lathe([(0, .3), (.03, .28)], "#5D8C38", x, .16, z, 8) for x, z in ((-1.2, .8), (-.5, 1.2), (.4, -.9))]; return m
ALL = [mese, ihlamur, kayin, hus, kavak, kavak_sirasi, cam_genc, cam_buyuk, cam_obek, akcaagac, altin_agac, koru, cali_uzun, cali_cicek, cit_duz, cicek_yatak, cim_tepe, cim_set, cayir, kaya_pist, gol]
