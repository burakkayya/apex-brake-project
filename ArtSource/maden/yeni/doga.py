"""Maden doğası: ocak basamakları, renkli kayalar, turkuaz gölet, çam, huş, ardıç, yaban çiçekleri, cevherli dere."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from ocak import CEVHER, BAKIR, ALTIN, MORT, kristal, katman, yigin, CONC, INK, SAR
from kis import yere
D = lambda k, t, lim=2600, tough="topple": M(k, t, "doğa", tough, lim)
CAM = ["#4E8C58", "#3A7046", "#2A5636", "#1B3A24"]; YES = ["#7FAE46", "#648F38", "#4C722A", "#34501D"]; SARI = ["#F2BE2E", "#E0A024", "#BE7C1C", "#8A5614"]; TUR = ["#E87A2C", "#CC5F20", "#A44818", "#703010"]; ARD = ["#6E9A6A", "#558054", "#40653F", "#2B472B"]; CIM = ("#A2B048", "#768634"); TURK_ = ["#2FB0B4", "#5CCFCB", "#D8F6F2"]
def cam_(): m = D("cam_md", "Ocak çamı"); cam(m, 9.0, 2.0, kat=6, leaf=CAM); return m
def cam_genc(): m = D("cam_genc_md", "Genç çam"); cam(m, 5.2, 1.6, kat=4, leaf=CAM); return m
def cam_obek(): m = D("cam_obek_md", "Çam öbeği", 5200, "solid"); [cam(m, h, r, x, z, kat=6, leaf=CAM) for h, r, x, z in ((9.4, 2.0, 0, 0), (7.2, 1.7, 2.8, .8), (6.4, 1.6, -2.6, .9))]; return m
def hus(): m = D("hus_md", "Sarı huş", 3200); yaprakli(m, 7.0, 1.9, SARI, n=7, g=.17); return m
def mese(): m = D("mese_md", "Turuncu meşe", 3400); yaprakli(m, 6.6, 2.4, TUR, n=8, g=.26); return m
def kavak(): m = D("yesil_agac_md", "Yayla ağacı", 3200); yaprakli(m, 7.0, 2.2, YES, n=7, g=.22); return m
def ardic(): m = D("ardic_md", "Rüzgârda eğilmiş ardıç", 1500); m.tube([(0, 0, 0), (.4, 1.2, 0), (1.0, 2.2, .1), (1.9, 2.9, .1)], [.36, .26, .2, .09], "#8A6A50", 7); [m.blob(r, ARD, x, y, z, .18, 1, (1.35, .7, 1.05)) for r, x, y, z in ((1.0, 1.9, 3.1, .1), (.8, 3.0, 3.0, .3), (.7, .9, 3.0, -.2))]; return m
def kuru(): m = D("kuru_agac_md", "Kuru ağaç", 900); m.tube([(0, 0, 0), (.15, 1.6, 0), (-.1, 3.0, .1), (.1, 4.6, 0)], [.3, .22, .15, .04], "#A08C78", 7); [m.tube([(x, y, 0), (x+dx, y+dy, dz)], [.11, .03], "#A08C78", 5) for x, y, dx, dy, dz in ((.1, 1.5, 1.2, 1.2, .3), (-.05, 2.6, -1.1, 1.0, -.2), (0, 3.4, .8, .9, -.3), (.1, 1.9, -.9, .7, .4))]; return m
def cali(): m = D("cali_md", "Yayla çalısı", 1100, "break"); [m.blob(r, YES, x, r*.6, z, .18, 1, (1.2, .85, 1), flat=0) for r, x, z in ((1.0, 0, 0), (.7, 1.1, .2), (.65, -1.0, .15))]; return m
def fundalik(): m = D("funda_md", "Mor funda", 1500, "break"); R = m.rnd; [m.blob(r, YES, x, r*.55, z, .18, 1, (1.2, .8, 1), flat=0) for r, x, z in ((.8, 0, 0), (.6, 1.0, .2), (.55, -.95, .15))]; [m.lathe([(0, .11), (.24, .09), (.42, .02)], R.choice(["#B45AC8", "#9A46B4", "#D07AE0"]), 1.45*math.cos(a)*u, 1.05-.5*abs(math.cos(a)*u), .7*math.sin(a)*u+.1, 5) for a, u in [(R.uniform(0, 6.28), R.uniform(.1, .9)) for _ in range(26)]]; return m
def ot(): m = D("ot_md", "Ocak otu", 700, "break"); [grass(m, 9, .75, .45, x=x, z=z, col=CIM) for x, z in ((0, 0), (.7, .3), (-.6, .35))]; return m
def cicek():
    m = D("cicek_md", "Turuncu yayla çiçekleri", 1500, "break"); R = m.rnd; [grass(m, 7, .45, .4, x=x, z=z, col=CIM) for x, z in ((0, 0), (1.0, .2), (-.9, .1))]
    for i in range(20): x, z = R.uniform(-1.7, 1.7), R.uniform(-.7, .7); h = R.uniform(.35, .7); c = ["#F07A1E", "#F2BE2E", "#F5F1E4", "#D04A9A"][i % 4]; m.cyl(.018, h, "#5E8A2E", x, 0, z, 4); m.lathe([(h, .05), (h+.05, .13), (h+.13, .09)], c, x, 0, z, 6, capcol=INK if i % 4 == 0 else "#F2B91E")
    return m
def kaya(): m = D("cevher_kayasi", "Cevherli kaya", 900, "solid"); [m.blob(r, CEVHER, x, r*.4, z, .18, 1, (1.2, .85, 1), flat=0) for x, z, r in ((0, 0, 1.15), (1.4, .4, .65), (-1.2, .5, .5))]; [m.blob(.2, BAKIR, x, y, z, .2, 0) for x, y, z in ((.3, .95, .85), (-.4, .7, .95), (1.5, .5, .95))]; return m
def basamak(): m = D("ocak_basamagi", "Ocak basamağı", 1300, "solid"); [katman(m, rx, rz, h, x, z, 0, 12, k, CEVHER, .86, etek=.10, jit=.12) for rx, rz, h, x, z, k in ((3.6, 2.2, 3.2, 0, 0, 3), (2.7, 1.7, 5.8, -.3, -.5, 5), (1.6, 1.1, 8.0, -.6, -.8, 6))]; return m
def kule(): m = D("renkli_kule_md", "Renkli kaya kuleleri", 1500, "solid"); [katman(m, r, r*.9, h, x, z, 0, 9, k, [CEVHER, CEVHER, [MORT[0], CEVHER[2], BAKIR[0], CEVHER[0], CEVHER[4]]][j], .7, etek=.25, jit=.16) for j, (r, h, x, z, k) in enumerate(((1.4, 6.4, 0, 0, 8), (1.0, 4.4, 1.9, .5, 6), (.9, 3.4, -1.7, .6, 5)))]; return m
def moloz(): m = D("moloz_md", "Kaya döküntüsü", 900, "break"); R = m.rnd; [m.blob(r, CEVHER, R.uniform(-1.9, 1.9), r*.4, R.uniform(-.8, .8), .2, 0, (1.2, .85, 1), flat=0) for r in [R.uniform(.2, .62) for _ in range(14)]]; return m
def damar(): m = D("damarli_duvar", "Altın damarlı kaya duvarı", 1700, "solid"); katman(m, 4.4, 1.8, 5.2, 0, 0, 0, 14, 6, CEVHER, .82, etek=.14, jit=.13); [m.tube([(-3.4, .9, 1.7), (-2.0, 1.9, 1.86), (-.8, 1.6, 1.95), (.6, 2.7, 1.8), (2.0, 2.5, 1.75), (3.2, 3.4, 1.2)], [.12, .2, .15, .22, .16, .08], ALTIN[0], 5)]; [m.blob(.26, ALTIN, x, y, z, .2, 0) for x, y, z in ((-2.0, 1.9, 1.9), (.6, 2.7, 1.85), (2.0, 2.5, 1.8))]; kristal(m, 3.9, 1.6, 0, 1.3, BAKIR, 5); return m
def golet(): m = D("turkuaz_golet", "Turkuaz ocak gölü", 1500, "solid"); m.lathe([(0, 3.7), (.34, 3.4), (.3, 3.0), (.12, 3.0)], [CEVHER[2], CEVHER[0], CEVHER[1]], n=15); m.lathe([(0, 3.02), (.17, 3.0)], TURK_[0], n=15, capcol=TURK_[0]); m.lathe([(.17, 1.9), (.19, 1.85)], TURK_[1], .3, 0, .2, 12, capcol=TURK_[1]); [m.blob(r, CEVHER, 3.3*math.cos(a), r*.5, 3.3*math.sin(a), .2, 0, (1.2, .8, 1)) for a, r in ((.4, .5), (1.6, .36), (2.7, .6), (3.6, .45), (5.0, .5))]; kristal(m, 1.6, -1.0, .1, 1.1, BAKIR, 4); return m
def dere():
    m = D("bakir_dere", "Bakır yeşili dere", 1900, "solid"); n = 12; P = [(-4+8*i/n, .5*math.sin(i*.9)) for i in range(n+1)]; [m.prism([(a[0], -(a[1]+.9)), (b[0], -(b[1]+.9)), (b[0], -(b[1]-.9)), (a[0], -(a[1]-.9))], .12, TURK_[i % 2], "y", 0) for i, (a, b) in enumerate(zip(P, P[1:]))]; R = m.rnd; [m.blob(r, CEVHER if i % 3 else BAKIR, x, r*.45, .5*math.sin((x+4)/8*n*.9)+s*(1.0+r*.6), .2, 0, (1.2, .8, 1), flat=0) for i, (x, s, r) in enumerate([(R.uniform(-3.8, 3.8), (-1) ** q, R.uniform(.2, .42)) for q in range(24)])]; return m
def tepe(): m = D("cimenli_tepecik_md", "Çimenli atık tepesi", 1700, "solid"); m.blob(2.6, ["#A2B048", "#8C9C40", "#B4C05A"], 0, .2, 0, .12, 1, (1.35, .62, 1), flat=0); [m.blob(r, CEVHER, x, y, z, .2, 0, flat=-.4) for r, x, y, z in ((.5, 1.9, .9, 1.0), (.4, -1.6, 1.0, 1.1), (.36, .3, 1.5, .9))]; cam(m, 3.0, .9, -.8, -.4, y=1.3, kat=3, leaf=CAM); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (cam_, cam_genc, cam_obek, hus, mese, kavak, ardic, kuru, cali, fundalik, ot, cicek, kaya, basamak, kule, moloz, damar, golet, dere, tepe)]
