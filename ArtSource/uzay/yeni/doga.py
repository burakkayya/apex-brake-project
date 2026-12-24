"""Yabancı gezegen doğası: mor, mercan ve turkuaz ağaçlar, sarmal bitkiler, balon mantarlar, kristaller, kraterler, kaya kuleleri, gayzer, göl."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from yorunge import *
from orman import yaprakli, egrelti, KABUK
from kis import yere
D = lambda k, t, lim=3200, tough="topple": M(k, t, "doğa", tough, lim)
MORY = ["#8A5AD8", "#6E40BC", "#52309A", "#3A206E"]; MER = ["#FF7A5A", "#E85A3E", "#C2402C", "#8E2A20"]; TYA = ["#2FC4B0", "#1EA294", "#147E76", "#0C5652"]; SAY = ["#F0B43A", "#D89422", "#B07018", "#7E4E10"]; GOV_ = "#E9DCD0"
def a_mor(): m = D("mor_kure_agac", "Mor küre ağacı"); yaprakli(m, 6.8, 2.3, MORY, n=8, g=.24); return m
def a_mer(): m = D("mercan_agac", "Mercan rengi ağaç"); yaprakli(m, 6.0, 2.2, MER, n=7, g=.22); return m
def a_tur(): m = D("turkuaz_agac", "Turkuaz ağaç"); yaprakli(m, 7.4, 2.3, TYA, n=8, g=.24); return m
def katli(): m = D("katli_agac", "Kat kat şemsiye ağacı", 900); m.tube([(0, 0, 0), (.3, 2.6, 0), (0, 5.4, 0), (.1, 7.2, 0)], [.34, .24, .18, .1], GOV_, 7); [m.lathe([(-.18, r*.5), (-.28, r), (.05, r*.96), (.5, r*.4), (.62, .05)], [TYA[3], TYA[2], TYA[0], TYA[1]], x, y, 0, 11) for x, y, r in ((.2, 3.0, 2.3), (.05, 5.0, 1.8), (.1, 6.9, 1.2))]; return m
def sarmal(): m = D("sarmal_bitki", "Sarmal uçlu bitki", 1300); [m.tube([(x, 0, z)]+[(x+.05*i*s, h*i/6, z) for i in range(1, 6)]+[(x+.25*s+k*r*math.sin(t)*s, h*.92+k*r*(1-math.cos(t))*0+k*r*math.cos(t)*.0+r*math.sin(t*.5), z) for k, t in ()]+[(x+s*(.25+.62*r*math.sin(t)*(1-t/9)), h+.62*r*(1-math.cos(t))*(1-t/9)*1.0, z) for t in [.6*i for i in range(11)]], [.17]*6+[.16-.012*i for i in range(11)], c, 6) for x, z, h, r, s, c in ((0, 0, 4.6, 1.3, 1, "#C23A8E"), (-.9, .4, 3.2, 1.0, -1, "#8A3FC8"), (1.0, .5, 2.4, .8, 1, "#E85A8A"))]; return m
def balon_b(): m = D("balon_bitki", "Işıklı balon bitkiler", 1500); [m.tube([(x, 0, z), (x+.15, h*.5, z), (x, h, z)], [.12, .08, .07], "#1E8A7A", 6) or m.blob(r, c, x, h+r*.8, z, .03, 1) or cember(m, r*.98, x, h+r*.8, z, c[2], .04, 10) for x, z, h, r, c in ((0, 0, 3.8, .95, KPEM), (-1.5, .4, 2.5, .7, KTUR), (1.4, .3, 2.9, .75, KMOR), (.7, 1.1, 1.4, .45, KTUR))]; return m
def mercan():
    m = D("mercan_dal", "Dallı mercan bitkisi", 1300); R = m.rnd
    for i in range(7): a = 2*math.pi*i/7; e = R.uniform(.5, .9); h = R.uniform(2.2, 3.8); P = (e*math.cos(a), h*.55, e*math.sin(a)*.8); m.tube([(0, 0, 0), P, (P[0]*1.7, h, P[2]*1.7)], [.26, .19, .12], MER[i % 3], 6); m.blob(.24, "#FFB43A", P[0]*1.7, h+.08, P[2]*1.7, 0, 0); m.tube([P, (P[0]*2.4, h*.80, P[2]*1.2+.3)], [.14, .09], MER[(i+1) % 3], 5)
    return m
def kaktus(): m = D("uzay_kaktusu", "Turkuaz boğumlu kaktüs", 1200); [m.blob(r, TYA[:3], x, y, z, .04, 1, (1, .92, 1)) for r, x, y, z in ((1.0, 0, .8, 0), (.82, .05, 2.2, 0), (.64, 0, 3.3, .05), (.46, .04, 4.15, 0), (.55, 1.1, 2.5, 0), (.42, 1.3, 3.3, 0), (.5, -1.0, 1.8, .1))]; [m.lathe([(0, .10), (.14, .26), (.3, .04)], "#FF6AB8", x, y, z, 6) for x, y, z in ((.04, 4.55, 0), (1.3, 3.66, 0), (-1.0, 2.24, .1))]; return m
def ot(): m = D("mor_ot", "Mor çayır otu", 900, "break"); [grass(m, 10, .95, .5, x=x, z=z, col=("#8A5AD8", "#5C34A6")) if 0 else [m.tube([(x+.1*math.cos(a), 0, z+.1*math.sin(a)), (x+.3*math.cos(a), .5, z+.3*math.sin(a)), (x+.62*math.cos(a), .8+.05*i, z+.62*math.sin(a))], [.05, .04, .01], ["#8A5AD8", "#5C34A6", "#B06AE8"][i % 3], 4) for i, a in enumerate([2*math.pi*q/8+x for q in range(8)])] for x, z in ((0, 0), (.9, .3), (-.8, .35))]; return m
def cali(): m = D("mercan_cali", "Mercan çalı", 900, "break"); [m.blob(r, MER, x, r*.55, z, .18, 1, (1.2, .85, 1), flat=0) for r, x, z in ((1.0, 0, 0), (.7, 1.1, .2), (.6, -1.0, .2))]; return m
def cali2(): m = D("turkuaz_cali", "Turkuaz çiçekli çalı", 1300, "break"); [m.blob(r, TYA, x, r*.55, z, .18, 1, (1.2, .85, 1), flat=0) for r, x, z in ((.95, 0, 0), (.75, 1.0, .1))]; R = m.rnd; [m.blob(.14, "#FFD24A", 1.2*math.cos(a)+.4, .95-.3*abs(math.cos(a)), .75*abs(math.sin(a))+.1, .1, 0) for a in [2*math.pi*i/11 for i in range(11)]]; return m
def egr(): m = D("dev_yaprak", "Dev yapraklı bitki", 900); m.lathe([(0, .3), (.6, .16)], "#6E2458", n=7); egrelti(m, 0, 0, .2, 2.0, 9, ("#C23A8E", "#8E2A6E")); egrelti(m, 0, 0, .5, 1.2, 6, ("#FF7AB8", "#C23A8E")); return m
def kr(k, t, c1, c2): m = D(k, t, 900, "break"); [m.blob(r, KAYM, x, r*.35, z, .18, 1 if r > .8 else 0, (1.2, .8, 1), flat=0) for r, x, z in ((1.1, 0, 0), (.6, 1.4, .3))]; kristal(m, 0, 0, .7, 2.5, c1, 6, .36); kristal(m, 1.3, .4, .3, 1.2, c2, 4, .4); return m
def k1(): return kr("kristal_turkuaz_u", "Turkuaz gezegen kristali", KTUR, KMOR)
def k2(): return kr("kristal_pembe_u", "Pembe gezegen kristali", KPEM, KTUR)
def k3(): return kr("kristal_mor_u", "Mor gezegen kristali", KMOR, KPEM)
def krat(): m = D("mini_krater", "Küçük krater", 700, "solid"); krater(m, 2.6, 1.0, ic="#6E3420"); [m.blob(.4, KAYU, x, .2, z, .2, 0, flat=0) for x, z in ((3.7, .8), (-3.5, 1.2))]; return m
def kaya(): m = D("kizil_kaya", "Kızıl kaya öbeği", 900, "solid"); [m.blob(r, KAYU, x, r*.38, z, .2, 1, (1.2, .85, 1), flat=0) for r, x, z in ((1.4, 0, 0), (.8, 1.8, .4), (.6, -1.6, .5))]; return m
def kuleu():
    """Sivri, basamaklı kaya dişleri: her kat bir öncekinden dar, tepe eğik ve keskin."""
    m = D("kaya_kulesi_u", "Mor sivri kayalar", 700, "solid")
    for h, r, x, z, e in ((7.6, 1.9, 0, 0, .5), (5.0, 1.4, 2.4, .5, -.4), (3.6, 1.2, -2.2, .6, .3), (2.4, .9, 1.0, 1.9, .2)):
        t = [(0, 1), (.26, .80), (.27, .64), (.52, .50), (.53, .36), (.80, .20), (1, .02)]
        m.rings([[(x+e*a*1.6+r*b*math.cos(math.pi*(k/3+.12*j)), h*a, z-r*b*.8*math.sin(math.pi*(k/3+.12*j))) for k in range(6)] for j, (a, b) in enumerate(t)], [[KAYM[(j+k) % 4] for k in range(6)] for j in range(len(t)-1)])
    return m
def kemer(): m = D("kaya_kemeri_u", "Kızıl kaya kemeri", 900, "solid"); m.tube([(-3.0, -.3, 0), (-3.0, 2.4, .1), (-1.7, 4.6, 0), (.4, 5.4, -.1), (2.4, 4.4, 0), (3.3, 2.2, .1), (3.4, -.3, 0)], [1.1, .85, .75, .7, .8, .95, 1.25], [KAYU[i % 4] for i in range(6)], 8); [m.blob(.6, KAYU, x, .25, .9, .2, 0, flat=0) for x in (-3.6, 4.0)]; return m
def gol(): m = D("isikli_gol", "Işıklı gezegen gölü", 800, "solid"); m.lathe([(0, 3.8), (.32, 3.5), (.32, 3.1), (.14, 3.0)], [KAYM[0], KAYM[1], KAYM[3]], n=16); m.lathe([(.14, 3.05), (.2, 3.0)], "#18C8D8", n=16, capcol="#18C8D8"); m.lathe([(.2, 1.7), (.24, 1.6)], "#5FF0F0", .4, 0, .2, 12, capcol="#5FF0F0"); kristal(m, -2.6, -1.6, .2, 1.3, KPEM, 4, .4); [m.blob(.5, KAYM, x, .25, z, .2, 0, flat=0) for x, z in ((3.3, .9), (-2.9, 1.9), (1.2, 3.1))]; return m
def gayz(): m = D("buz_gayzeri", "Buz gayzeri", 800, "solid"); m.lathe([(0, 1.9), (.5, 1.2), (1.1, .7), (1.0, .4)], [KAYM[0], KAYM[1], KAYM[2]], n=10, capcol="#5FF0F0"); m.lathe([(1.0, .3), (3.6, .5), (4.8, .9)], ["#C8F6FF", "#EAFBFF"], n=8); [m.blob(r, ["#EAFBFF", "#C8F0FA"], x, y, z, .12, 1) for r, x, y, z in ((.9, 0, 5.2, 0), (.6, .9, 4.7, .2), (.6, -.8, 4.9, -.1), (.5, .2, 6.1, .1))]; return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (a_mor, a_mer, a_tur, katli, sarmal, balon_b, mercan, kaktus, ot, cali, cali2, egr, k1, k2, k3, krat, kaya, kuleu, kemer, gol, gayz)]
