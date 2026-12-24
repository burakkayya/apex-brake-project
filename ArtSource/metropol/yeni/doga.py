"""Metropol yeşili: ıslak bulvar ağaçları, saksı ağaçları, park adası, gölet, dikey bahçe, sokak çiçekleri."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from cevre import planter
from volkan import CONC, CEL, INK, SAR, TURK, KIR
from kis import yere
D = lambda k, t, lim=2600, tough="topple": M(k, t, "doğa", tough, lim)
YES = ["#5FA63E", "#4A8A34", "#356C28", "#22491B"]; ACIK = ["#A6CC48", "#86AE38", "#688E2C", "#466420"]; SARI = ["#F4C12E", "#E3A524", "#C2801C", "#8C5814"]; KZ = ["#E05A2E", "#C44424", "#9C321C", "#6C2014"]; PEM = ["#F7A8C4", "#EE84AA", "#D8628E", "#A8446A"]; MOR = ["#B58AE2", "#9A6AD0", "#7E50B8", "#58368A"]; CAM = ["#3F8A6A", "#2F7056", "#225642", "#163A2C"]; CIM = ("#7EB044", "#5A8A30")
def cinar(): m = D("cinar_m", "Bulvar çınarı", 3400); yaprakli(m, 7.6, 2.5, YES, n=8, g=.26); return m
def ihlamur(): m = D("ihlamur_m", "Işıl yeşil ıhlamur", 3200); yaprakli(m, 6.6, 2.1, ACIK, n=7, g=.2); return m
def gingko(): m = D("gingko_m", "Altın sarısı mabet ağacı", 3200); yaprakli(m, 7.2, 2.1, SARI, n=7, g=.2); return m
def akca(): m = D("akcaagac_m", "Kızıl akçaağaç", 3200); yaprakli(m, 6.2, 2.1, KZ, n=7, g=.2); return m
def kiraz(): m = D("kiraz_m", "Pembe kiraz ağacı", 3200); yaprakli(m, 5.6, 2.2, PEM, n=8, g=.2); return m
def jaka(): m = D("jakaranda", "Mor jakaranda", 3200); yaprakli(m, 6.4, 2.3, MOR, n=8, g=.22); return m
def cam_(): m = D("cam_m", "Koyu park çamı"); cam(m, 8.4, 1.9, kat=6, leaf=CAM); return m
def selvi(): m = D("selvi_m", "Sütun selvi", 700); m.lathe([(0, .16), (.6, .12)], KABUK, n=6); m.lathe([(.4, .3), (1.4, .8), (3.6, .86), (5.6, .55), (7.4, .04)], [CAM[3], CAM[2], CAM[1], CAM[0]], n=9); return m
def selviler(): m = D("selvi_dizi_m", "Selvi perdesi", 2200, "solid"); [m.lathe([(0, .4), (1.2, .8), (h*.48, .86), (h*.78, .5), (h, .04)], [CAM[3], CAM[2], CAM[1], CAM[0]], x, .5, 0, 8, ph=x) for x, h in ((-3, 6.4), (-1, 7.0), (1, 6.2), (3, 7.2))]; m.box(8.4, .6, 1.8, "#5B636B", b=.05); return m
def saksi_agac(): m = D("saksi_agaci", "Saksıda top ağaç", 1500, "break"); planter(m, 1.5, 1.5, 1.0, "#5B636B"); m.lathe([(.9, .11), (2.4, .08)], KABUK, n=6); m.blob(1.0, YES, 0, 3.1, 0, .07, 1); m.lathe([(0, .7), (.12, .7)], SAR, 0, .84, 0, 4, ph=math.pi/4) if 0 else None; return m
def cit(): m = D("cit_m", "Budanmış şimşir çit", 1300, "break"); [m.box(1.55, 1.1, .9, YES[i % 2], -2.4+1.6*i, 0, 0, .12) for i in range(4)]; [m.blob(.42, YES, x, 1.35, 0, .1, 1) for x in (-3.0, 3.0)]; return m
def cali(): m = D("cali_m", "Ortanca çalısı", 1800, "break"); R = m.rnd; [m.blob(r, YES, x, r*.65, z, .17, 1, (1.1, .9, 1), flat=0) for r, x, z in ((1.0, 0, 0), (.75, 1.1, .2), (.7, -1.0, .1))]; [m.blob(.23, R.choice([["#6AA0F0", "#5486DA"], ["#E88AC0", "#D06CA6"], ["#A78AEE", "#8C6CD8"]]), 1.6*math.cos(a)*u, 1.35-.55*abs(math.cos(a)*u), .85*math.sin(a)*u+.2, .1, 0) for a, u in [(R.uniform(0, 6.28), R.uniform(.2, .95)) for _ in range(18)]]; return m
def cicek():
    m = D("cicek_m", "Lale tarhı", 1900, "break"); m.box(3.8, .22, 1.7, CONC, b=.04); m.box(3.5, .06, 1.4, "#5A4030", 0, .2, 0); C = [KIR, SAR, "#E85A8A", "#F1F0EC", "#7A4BC2"]
    for i in range(11):
        for j in range(4): x, z = -1.6+.32*i, -.5+.33*j; m.cyl(.018, .4, "#4A8A34", x, .22, z, 4); m.lathe([(.58, .05), (.68, .11), (.84, .07)], C[(i//2+j) % 5], x, 0, z, 6, capcol=C[(i//2+j) % 5])
    return m
def ot(): m = D("ot_m", "Süs otu", 800, "break"); [grass(m, 11, .9, .5, x=x, z=z, col=CIM) for x, z in ((0, 0), (.8, .3), (-.7, .35))]; return m
def ada(): m = D("park_adasi_m", "Ağaçlı park adası", 4600, "solid"); m.lathe([(0, 3.6), (.3, 3.6), (.42, 3.3)], [CONC, CIM[0]], n=20, capcol=CIM[0]); yaprakli(m, 6.0, 1.8, YES, x=-.6, z=-.4, n=6, g=.2); [m.blob(r, YES, x, .4+r*.5, z, .16, 1, (1.1, .8, 1), flat=.4) for r, x, z in ((.7, 1.9, .4), (.55, -2.2, 1.0), (.5, .9, 1.9))]; [m.lathe([(.4, .02), (.9, .12), (1.0, .06)], [KIR, SAR][i % 2], 2.6*math.cos(a), 0, 2.6*math.sin(a), 6) for i, a in enumerate([.3+.28*q for q in range(9)])]; return m
def golet(): m = D("park_goleti", "Nilüferli park gölü", 1900, "solid"); m.lathe([(0, 3.4), (.3, 3.3), (.34, 2.9), (.12, 2.9)], [CONC, "#D8D3C6", CONC], n=16); m.lathe([(0, 2.9), (.16, 2.9)], "#3E9AB8", n=16, capcol="#55B4CE"); [m.lathe([(.17, r), (.21, r)], "#4A9A44", x, 0, z, 9, capcol="#5FB054") for x, z, r in ((-1.2, .6, .5), (.9, 1.1, .4), (1.4, -.7, .55), (-.3, -1.3, .42))]; [m.lathe([(.22, .08), (.42, .22), (.5, .06)], c, x, 0, z, 7) for x, z, c in ((-1.1, .6, "#F7A8C4"), (1.4, -.7, "#F1F0EC"))]; [grass(m, 8, 1.1, .3, x=x, z=z, y=.1, col=CIM) for x, z in ((-2.3, -1.2), (2.2, 1.4))]; return m
def dikey(): m = D("dikey_bahce", "Dikey bahçe duvarı", 3200, "break"); m.box(4.4, 3.4, .5, INK, 0, 0, 0, .04); R = m.rnd; [m.blob(R.uniform(.24, .34), R.choice([YES, ACIK, CAM, YES, PEM, MOR]), -1.9+.42*i, .3+.4*j, .26, .16, 0, (1.1, 1, .6)) for i in range(10) for j in range(8)]; m.box(4.6, .16, .8, TURK, 0, 3.4, 0, .03); return m
def kaya(): m = D("kaya_m", "Park kayası", 700, "solid"); [m.blob(r, ["#9A9DA0", "#82868A", "#6D7277"], x, r*.4, z, .18, 1, (1.2, .8, 1), flat=0) for x, z, r in ((0, 0, .95), (1.2, .4, .55), (-1.0, .5, .4))]; return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (cinar, ihlamur, gingko, akca, kiraz, jaka, cam_, selvi, selviler, saksi_agac, cit, cali, cicek, ot, ada, golet, dikey, kaya)]
