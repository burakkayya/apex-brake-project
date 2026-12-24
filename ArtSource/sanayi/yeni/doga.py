"""Sanayi yeşili: tel örgü kenarında kavak, çınar, akasya, yabani ot, toprak yığını, atık su havuzu, kanal."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from tesis import CONC, CEL, INK, SAR, PAS, KIR, dirsek, GRI, OR, MAVI, TUGLA
from kis import yere
D = lambda k, t, lim=2600, tough="topple": M(k, t, "doğa", tough, lim)
YES = ["#6C9A44", "#558236", "#406A28", "#2D4F1D"]; ACIK = ["#A4C44C", "#86A83A", "#698A2C", "#49641F"]; SARI = ["#EDB932", "#DB9D25", "#BC7A1C", "#8A5814"]; PASY = ["#C8703A", "#AE562A", "#8C421E", "#642C14"]; CAM = ["#4B8052", "#38683F", "#294E30", "#1B3822"]; CIM = ("#98AC48", "#6E8634"); TOP = ["#8A6E52", "#765C44", "#9C8062"]
def cinar(): m = D("cinar_s", "Fabrika çınarı", 3400); yaprakli(m, 7.8, 2.6, YES, n=8, g=.28); return m
def akasya(): m = D("akasya_s", "Yol akasyası", 3200); yaprakli(m, 6.4, 2.1, ACIK, n=7, g=.2); return m
def sari(): m = D("sari_agac_s", "Sararan ıhlamur", 3200); yaprakli(m, 6.8, 2.2, SARI, n=7, g=.22); return m
def pas(): m = D("pas_agac_s", "Pas rengi meşe", 3200); yaprakli(m, 6.2, 2.2, PASY, n=7, g=.24); return m
def kavak(): m = D("kavak_s", "Fabrika kavağı", 1500); m.lathe([(0, .22), (2.4, .14)], KABUK, n=7); m.lathe([(1.2, .35), (2.6, 1.0), (5.2, 1.1), (8.2, .7), (11, .06)], [YES[3], YES[2], YES[1], YES[0]], n=8, ph=.2); [m.blob(.5, YES, .7*math.cos(a), y, .7*math.sin(a), .2, 0, (1, 1.5, 1)) for a, y in ((0, 3), (2.1, 4.4), (4.2, 5.8), (1, 7.2))]; return m
def kavaklar():
    m = D("kavak_dizi_s", "Kavak perdesi", 2400, "solid")
    for x, h in ((-3.6, 10.4), (-1.2, 11.4), (1.2, 10.2), (3.6, 11.8)): m.lathe([(0, .2), (2.2, .13)], KABUK, x, 0, 0, 6); m.lathe([(1.0, .3), (2.4, .92), (h*.48, 1.02), (h*.76, .66), (h, .05)], [YES[3], YES[2], YES[1], YES[0]], x, 0, 0, 8, ph=x)
    return m
def cam_(): m = D("cam_s", "Koyu çam"); cam(m, 8.8, 2.0, kat=6, leaf=CAM); return m
def cam_obek(): m = D("cam_obek_s", "Çam öbeği", 5200, "solid"); [cam(m, h, r, x, z, kat=6, leaf=CAM) for h, r, x, z in ((9.0, 2.0, 0, 0), (7.0, 1.7, 2.8, .8), (6.2, 1.6, -2.6, .9))]; return m
def genc(): m = D("genc_agac_s", "Destekli fidan", 1500); yaprakli(m, 3.8, 1.2, ACIK, n=5, g=.09); [m.tube([(s*.5, 0, 0), (s*.42, 1.8, 0)], .05, "#A9814F", 5) for s in (-1, 1)]; m.box(1.0, .07, .07, INK, 0, 1.5, 0); return m
def cali(): m = D("cali_s", "Yaban çalısı", 1100, "break"); [m.blob(r, YES, x, r*.6, z, .18, 1, (1.2, .85, 1), flat=0) for r, x, z in ((1.0, 0, 0), (.7, 1.1, .2), (.65, -1.0, .15))]; return m
def leylak(): m = D("leylak_s", "Fabrika leylağı", 1700, "break"); R = m.rnd; [m.blob(r, YES, x, r*.7, z, .17, 1, (1.05, 1, 1), flat=0) for r, x, z in ((1.1, 0, 0), (.8, 1.1, .2), (.75, -1.0, .1))]; [m.lathe([(0, .14), (.3, .12), (.55, .02)], R.choice(["#9A6AD0", "#B58AE2", "#7E50B8"]), 1.7*math.cos(a)*u, 1.65-.7*abs(math.cos(a)*u), .85*math.sin(a)*u+.15, 6) for a, u in [(R.uniform(0, 6.28), R.uniform(.2, .9)) for _ in range(24)]]; return m
def ot(): m = D("ot_s", "Tel örgü otu", 700, "break"); [grass(m, 9, .7, .45, x=x, z=z, col=CIM) for x, z in ((0, 0), (.7, .3), (-.6, .35))]; return m
def dikenli(): m = D("devedikeni_s", "Devedikenleri", 1400, "break"); R = m.rnd; [m.cyl(.03, h, "#6E8A3A", x, 0, z, 5) or m.blob(.15, "#7E9A44", x, h, z, .1, 0) or m.lathe([(0, .12), (.18, .16), (.24, .04)], "#C2489A", x, h+.06, z, 7) for x, z, h in [(R.uniform(-1.4, 1.4), R.uniform(-.5, .5), R.uniform(.7, 1.3)) for _ in range(12)]]; grass(m, 10, .5, .6, col=CIM); return m
def cicek():
    m = D("cicek_s", "Yol kenarı papatyaları", 1300, "break"); R = m.rnd; [grass(m, 7, .45, .4, x=x, z=z, col=CIM) for x, z in ((0, 0), (1.0, .2), (-.9, .1))]
    for i in range(18): x, z = R.uniform(-1.7, 1.7), R.uniform(-.7, .7); h = R.uniform(.35, .6); m.cyl(.018, h, "#5E8A2E", x, 0, z, 4); m.lathe([(h, .11), (h+.05, .08)], ["#F6F4EA", "#F2B91E"][i % 2], x, 0, z, 7, capcol=["#F2B91E", "#D98A1E"][i % 2])
    return m
def toprak(): m = D("toprak_yigini", "Toprak ve kum yığını", 900, "solid"); m.blob(1.9, TOP, -.7, .3, 0, .13, 1, (1.25, .85, 1), flat=0); m.blob(1.3, ["#D9B878", "#CBA766"], 1.7, .2, .3, .12, 1, (1.2, .8, 1), flat=0); m.tube([(-.4, 1.4, .8), (.3, 2.7, 1.0)], .04, "#8A5A34", 4); m.box(.36, .42, .05, CEL, -.52, 1.1, .78); return m
def moloz(): m = D("moloz_s", "Beton moloz", 1100, "solid"); R = m.rnd; [m.blob(r, [CONC, "#A9A69C", "#8F8D88"], x, r*.4, z, .22, 0, (1.3, .8, 1), flat=0) for r, x, z in ((1.0, 0, 0), (.7, 1.3, .3), (.6, -1.2, .3), (.4, .5, 1.0))]; [m.box(.6, .3, .34, shade(TUGLA, R.uniform(.85, 1.1)), R.uniform(-1.8, 1.8), 0, R.uniform(.7, 1.3), .03) for _ in range(7)]; [m.tube([(x, .6, 0), (x+.3, 1.6, .2), (x+.7, 1.8, .1)], .03, PAS, 4) for x in (-.4, .2)]; return m
def kaya(): m = D("kaya_s", "Gri kaya", 700, "solid"); [m.blob(r, ["#9A9DA0", "#82868A", "#6D7277"], x, r*.4, z, .18, 1, (1.2, .8, 1), flat=0) for x, z, r in ((0, 0, .95), (1.2, .4, .55), (-1.0, .5, .4))]; return m
def kanal():
    m = D("beton_kanal", "Beton su kanalı", 1500, "solid"); [m.box(8, .7, .5, CONC, 0, 0, z, .05) for z in (-1.5, 1.5)]; m.box(8, .14, 2.6, "#4FA8BC", 0, 0, 0); [m.box(R_, .03, .12, "#D5EFF4", x, .14, z) for x, z, R_ in ((-2.6, .4, .9), (.4, -.5, 1.2), (2.4, .3, .8))]; m.lathe([(-2.5, .5), (-1.2, .5)], GRI, -2.4, .7, 0, 11, "z", capcol=INK); [grass(m, 7, .5, .25, x=x, z=1.9, col=CIM) for x in (-3, -.4, 2.6)]; [m.box(.08, 1.0, .08, SAR, -3.6+1.8*i, .7, -1.5) for i in range(5)]; m.tube([(-3.6, 1.65, -1.5), (3.6, 1.65, -1.5)], .04, SAR, 4); return m
def havuz(): m = D("aritma_havuzu", "Arıtma havuzu", 1500, "solid"); m.lathe([(0, 3.0), (1.1, 3.0), (1.1, 2.7), (.8, 2.7)], [CONC, "#D8D3C6", CONC], n=20); m.lathe([(0, 2.7), (.82, 2.7)], "#3E9AAE", n=20, capcol="#4FB0C4"); m.box(5.8, .12, .5, CEL, 0, 1.3, 0); [m.tube([(-2.9, 1.9, z), (2.9, 1.9, z)], .04, SAR, 4) for z in (-.25, .25)]; [m.box(.06, .6, .06, SAR, -2.7+1.35*i, 1.35, z) for i in range(5) for z in (-.25, .25)]; m.lathe([(.8, .4), (2.0, .4)], MAVI, n=10); return m
def sarmasik(): m = D("sarmasik_duvar", "Sarmaşıklı tuğla duvar", 1900, "break"); m.box(5.2, 2.2, .4, TUGLA); m.box(5.4, .2, .6, CONC, 0, 2.2, 0); [m.box(5.22, .04, .42, "#8E3626", 0, .44*i, 0) for i in range(1, 5)]; R = m.rnd; [m.blob(R.uniform(.3, .55), YES, x, R.uniform(.3, 2.3)*(1-abs(x)*.12), .24, .18, 0, (1.2, 1, .4)) for x in [R.uniform(-2.4, 2.4) for _ in range(17)]]; return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (cinar, akasya, sari, pas, kavak, kavaklar, cam_, cam_obek, genc, cali, leylak, ot, dikenli, cicek, toprak, moloz, kaya, kanal, havuz, sarmasik)]
