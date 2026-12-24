"""Yer altı doğası: dikitler, sütunlar, ışıyan bitkiler, gün ışığı alan obruk ağaçları, yosunlu kaya, su, kristal duvar."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from magara import *
from kis import yere
D = lambda k, t, lim=2600, tough="topple": M(k, t, "doğa", tough, lim)
YP = ["#5CB86A", "#3F9A58", "#2C7A48", "#1C5636"]; TYP = ["#2FB8A4", "#1E9A8C", "#147A72", "#0C5450"]; MYP = ["#9A5AD8", "#7E40BC", "#62309A", "#45206E"]
def d_buyuk(): m = D("dikit_buyuk", "Büyük dikit", 500, "solid"); dikit(m, 7.4, 1.5); dikit(m, 3.8, .9, 1.7, .5); dikit(m, 2.6, .7, -1.5, .6); return m
def d_obek(): m = D("dikit_obek", "Dikit öbeği", 700, "break"); [dikit(m, h, r, x, z, c=c) for h, r, x, z, c in ((3.6, .8, 0, 0, TAS), (2.6, .6, 1.2, .4, TASK), (2.0, .5, -1.1, .4, TAS), (1.3, .4, .5, 1.1, TASK), (1.6, .45, -1.9, -.1, TAS))]; return m
def d_kirec(): m = D("dikit_kirec", "Kireçli açık dikit", 600, "break"); [dikit(m, h, r, x, z, c=KIREC) for h, r, x, z in ((5.4, 1.1, 0, 0), (3.0, .7, 1.4, .4), (2.2, .55, -1.2, .5))]; return m
def sut(): m = D("kaya_sutunu", "Mağara sütunu", 700, "solid"); sutun(m, 11, 1.4); sutun(m, 7.4, .8, 2.5, .6, c=TASK); [tas(m, r, x, z) for r, x, z in ((.7, -2.3, .7), (.5, .9, 2.2))]; return m
def sut_k(): m = D("kirec_sutunu", "Kireçli ince sütunlar", 1000, "solid"); [sutun(m, h, r, x, z, c=KIREC, n=9) for h, r, x, z in ((9.4, .9, 0, 0), (7.6, .6, 1.9, .3), (6.2, .5, -1.7, .4))]; return m
def ag_tur(): m = D("isik_agaci_turkuaz", "Işıklı turkuaz ağaç", 3200); yaprakli(m, 6.6, 2.1, TYP, n=7, g=.22); R = m.rnd; [m.blob(.13, TUR[2], 1.5*math.cos(a)*u, 4.2+R.uniform(-.4, 1.4), 1.5*math.sin(a)*u+.2, 0, 0) for a, u in [(R.uniform(0, 6.28), R.uniform(1.0, 1.4)) for _ in range(16)]]; return m
def ag_mor(): m = D("isik_agaci_mor", "Mor mağara ağacı", 3200); yaprakli(m, 5.8, 2.1, MYP, n=7, g=.22); R = m.rnd; [m.blob(.13, PEM[2], 1.5*math.cos(a)*u, 3.5+R.uniform(-.4, 1.4), 1.5*math.sin(a)*u+.2, 0, 0) for a, u in [(R.uniform(0, 6.28), R.uniform(1.0, 1.4)) for _ in range(14)]]; return m
def ag_yes(): m = D("obruk_agaci", "Obruk altı ağacı", 3400); yaprakli(m, 7.2, 2.4, YP, n=8, g=.24); return m
def sarmas(): m = D("sarmasik_kaya", "Sarmaşıklı kaya", 1500, "solid"); tas(m, 1.9, k=1.3); tas(m, 1.0, 1.9, .5); R = m.rnd; [m.blob(R.uniform(.28, .5), YP, 1.7*math.cos(a)*.9, y, 1.5*math.sin(a)*.95, .2, 0, (1.1, .8, .7)) for a, y in [(.35+.32*i, .4+.55*(i*7 % 4)) for i in range(9)]]; m.blob(1.2, YP, 0, 2.35, 0, .16, 1, (1.2, .45, 1)); return m
def egr(): m = D("egrelti_y", "Mağara eğreltisi", 1100, "break"); [egrelti(m, x, z, r=r, col=("#3FA86A", "#2A8050")) for x, z, r in ((0, 0, 1.0), (1.2, .4, .75), (-1.1, .3, .8))]; return m
def dev_egr(): m = D("agac_egrelti", "Ağaç eğrelti", 1400); m.tube([(0, 0, 0), (.15, 1.6, 0), (0, 3.4, 0)], [.24, .17, .14], KABUK, 8); egrelti(m, 0, 0, 3.0, 2.1, 11, ("#48B074", "#2F8A58")); egrelti(m, 0, 0, 3.3, 1.3, 7, ("#6CCB84", "#48B074")); return m
def cicek():
    m = D("isik_cicegi", "Işıyan çan çiçekleri", 1600, "break"); R = m.rnd
    for i in range(13): x, z, h = R.uniform(-1.5, 1.5), R.uniform(-.7, .7), R.uniform(.6, 1.5); c = [TUR, PEM, KEH][i % 3]; m.tube([(x, 0, z), (x+.05, h*.7, z), (x+.22, h, z)], .03, "#2F8A58", 4); m.lathe([(0, .16), (.14, .12), (.26, .03)], [c[2], c[0]], x+.24, h-.2, z, 7, capcol=c[2])
    [egrelti(m, x, 0, r=.5, n=6, col=("#3FA86A", "#2A8050")) for x in (-.9, .8)]; return m
def yosun(): m = D("isik_yosunu", "Işıklı yosun öbeği", 900, "break"); [m.blob(r, TYP, x, r*.35, z, .16, 1, (1.3, .6, 1), flat=0) for r, x, z in ((.9, 0, 0), (.6, 1.1, .2), (.55, -1.0, .2))]; R = m.rnd; [m.lathe([(0, .02), (.3, .02), (.32, .09), (.42, .03)], TUR[2], R.uniform(-1.4, 1.4), .3, R.uniform(-.4, .5), 5) for _ in range(16)]; return m
def ot(): m = D("ot_yer", "Turkuaz mağara otu", 700, "break"); [grass(m, 9, .85, .45, x=x, z=z, col=("#2FAE9A", "#1E8478")) for x, z in ((0, 0), (.7, .3), (-.6, .35))]; return m
def kaya(): m = D("magara_kayasi", "Mağara kayası", 700, "solid"); tas(m, 1.3); tas(m, .8, 1.5, .4); tas(m, .6, -1.3, .5); return m
def moloz(): m = D("moloz_y", "Kaya döküntüsü", 900, "break"); R = m.rnd; [m.blob(r, TAS, R.uniform(-1.9, 1.9), r*.4, R.uniform(-.8, .8), .2, 0, (1.2, .85, 1), flat=0) for r in [R.uniform(.2, .62) for _ in range(13)]]; [kristal(m, x, .4, 0, .6, c, 3) for x, c in ((-1.0, TUR), (.9, MOR))]; return m
def duvar(): m = D("kristal_duvar", "Kristal damarlı duvar", 2000, "solid"); katman(m, 4.4, 2.0, 7.0, 0, -.3, 0, 14, 7, TAS, .82, etek=.12, jit=.13); [kristal(m, x, z, y, k, c, 5, .4) for x, z, y, k, c in ((-2.4, 1.5, .4, 2.0, TUR), (.4, 1.6, .2, 2.8, MOR), (2.7, 1.3, .4, 1.8, PEM), (-.8, .2, 6.6, 1.7, TUR))]; return m
def basamak(): m = D("yosunlu_basamak", "Yosunlu kaya basamağı", 1500, "solid"); [katman(m, rx, rz, h, x, z, 0, 12, k, TAS, .86, etek=.10, jit=.12) for rx, rz, h, x, z, k in ((3.6, 2.2, 2.8, 0, 0, 3), (2.7, 1.7, 5.2, -.3, -.5, 5), (1.6, 1.1, 7.6, -.6, -.8, 6))]; [m.blob(r, YOS, x, y, z, .14, 1, (1.5, .35, 1.0)) for r, x, y, z in ((1.0, 1.7, 2.85, .9), (.9, 1.1, 5.25, .1), (.8, -.6, 7.65, -.8))]; return m
def gol(): m = D("isikli_golet", "Işıklı yer altı göleti", 1300, "solid"); disk(m, 3.8, TAS[2], 0, k=.8, t=.22); disk(m, 3.2, SU[0], .2, k=.8, t=.05); disk(m, 1.9, SU[1], .25, .3, .1, .8, t=.03); [tas(m, r, 3.5*math.cos(a), 2.8*math.sin(a)) for a, r in ((.4, .5), (1.6, .36), (2.7, .6), (3.6, .45), (5.0, .5))]; [m.lathe([(0, .34), (.05, .32)], YOS[2], x, .27, z, 8) or m.lathe([(.05, .06), (.2, .16), (.26, .02)], PEM[2], x, .27, z, 6) for x, z in ((-1.2, .6), (.8, -1.0), (1.4, .9))]; isilti(m, 1.6, .7, TUR, -3.4, -1.6); return m
def dere():
    m = D("yeralti_deresi", "Yer altı deresi", 1900, "solid"); n = 12; P = [(-4+8*i/n, .5*math.sin(i*.9)) for i in range(n+1)]; [m.prism([(a[0], -(a[1]+.9)), (b[0], -(b[1]+.9)), (b[0], -(b[1]-.9)), (a[0], -(a[1]-.9))], .12, SU[i % 2], "y", 0) for i, (a, b) in enumerate(zip(P, P[1:]))]; R = m.rnd; [m.blob(r, TAS, x, r*.45, .5*math.sin((x+4)/8*n*.9)+s*(1.0+r*.6), .2, 0, (1.2, .8, 1), flat=0) for x, s, r in [(R.uniform(-3.8, 3.8), (-1) ** q, R.uniform(.2, .42)) for q in range(22)]]; [isilti(m, h, r, c, x, z, n=9) for h, r, c, x, z in ((.9, .4, TUR, -2.4, 2.0), (.7, .34, MOR, 1.8, -2.0))]; return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (d_buyuk, d_obek, d_kirec, sut, sut_k, ag_tur, ag_mor, ag_yes, sarmas, egr, dev_egr, cicek, yosun, ot, kaya, moloz, duvar, basamak, gol, dere)]
