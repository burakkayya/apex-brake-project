"""Kanyon doğası: ardıç, kavak, kızılçam, agav, kızıl katmanlı kayalar, denge taşı, dere, küçük kemer."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from kum import agave as agav_, frenk
from arazi import katman, kemer, denge, KIZIL
from kis import yere
D = lambda k, t, lim=2600, tough="topple": M(k, t, "doğa", tough, lim)
ARD = ["#5E8A52", "#4A7242", "#385A33", "#274225"]; KAV = ["#9CC04A", "#7FA63A", "#658A2C", "#46631F"]; SAR_ = ["#F0BE34", "#DDA228", "#BC801E", "#8A5A14"]; CAM = ["#5A8C46", "#446F36", "#325428", "#223B1C"]; CIM = ("#A8B64A", "#7C8C34"); SU = "#3FB6C4"
def ardic():
    m = D("ardic_k", "Kıvrık ardıç", 1600); m.tube([(0, 0, 0), (.5, 1.0, .1), (.1, 2.0, 0), (.6, 3.2, .1)], [.42, .30, .22, .1], "#8A6A50", 7); [m.tube([(x, y, 0), (x+dx, y+.8, dz)], [.14, .06], "#8A6A50", 5) for x, y, dx, dz in ((.4, 1.1, 1.3, .3), (.1, 1.9, -1.2, .1))]; [m.blob(r, ARD, x, y, z, .18, 1, (1.2, .75, 1.1)) for r, x, y, z in ((1.1, .6, 3.5, .1), (.85, 1.8, 2.2, .4), (.85, -1.2, 2.9, .1), (.6, .2, 4.2, -.1))]; return m
def ardic_kucuk(): m = D("ardic_genc_k", "Yuvarlak ardıç", 900, "break"); [m.blob(r, ARD, x, r*.7, z, .17, 1, (1.1, .95, 1), flat=0) for r, x, z in ((1.0, 0, 0), (.65, 1.1, .3), (.6, -.9, .2))]; return m
def kavak(): m = D("kavak_k", "Dere kavağı", 3200); yaprakli(m, 7.6, 2.3, KAV, n=7, g=.24); return m
def kavak_sari(): m = D("kavak_sari_k", "Sarı dere kavağı", 3200); yaprakli(m, 7.0, 2.2, SAR_, n=7, g=.22); return m
def cam_(): m = D("cam_k", "Kanyon çamı"); cam(m, 9.6, 1.9, kat=7, leaf=CAM, bare=.24); return m
def cam_g(): m = D("cam_genc_k", "Genç kanyon çamı", 1500); cam(m, 4.6, 1.4, kat=5, leaf=CAM, bare=.12, g=.11); return m
def cam_obek(): m = D("cam_obek_k", "Çam öbeği", 5200, "solid"); [cam(m, h, r, x, z, kat=6, leaf=CAM, bare=.2) for h, r, x, z in ((9.6, 1.9, 0, 0), (7.2, 1.6, 2.6, .7), (6.4, 1.5, -2.4, .8))]; return m
def kuru(): m = D("kuru_ardic", "Kuru ardıç", 900); c = "#A08C78"; m.tube([(0, 0, 0), (.4, 1.4, .1), (-.1, 2.8, 0), (.4, 4.4, .1)], [.4, .28, .18, .03], c, 7); [m.tube([(x, y, 0), (x+dx*.6, y+.6, dz), (x+dx, y+1.5, dz*1.6)], [.13, .08, .01], c, 5) for x, y, dx, dz in ((.35, 1.3, 1.6, .3), (0, 2.2, -1.5, -.2), (0, 3.0, 1.1, .4), (.1, 3.6, -.8, .3))]; return m
def agave(): m = D("agave_k", "Kanyon agavları", 900, "break"); [agav_(m, r, x, z) for r, x, z in ((.9, 0, 0), (.6, 1.2, .3), (.55, -1.1, .2))]; return m
def incir(): m = D("frenk_k", "Frenk inciri", 1400, "break"); frenk(m, 0, 0, 0, 1.5); frenk(m, 1.3, .3, 0, 1.0, 6); return m
def adacayi(): m = D("adacayi_k", "Mor adaçayı", 1500, "break"); R = m.rnd; [m.blob(r, ["#8A9E70", "#75895C", "#9DB082"], x, r*.6, z, .18, 1, (1.15, .8, 1), flat=0) for r, x, z in ((.75, 0, 0), (.55, 1.0, .2), (.5, -.9, .2))]; [m.prism([(x-.05, y), (x+.05, y), (x, y+.5)], .05, R.choice(["#8A5CC8", "#A47ADC"]), "z", z) for x, y, z in [(R.uniform(-1.2, 1.3), R.uniform(.45, .8), R.uniform(-.3, .4)) for _ in range(22)]]; return m
def ot(): m = D("ot_k", "Kanyon otu", 700, "break"); [grass(m, 9, .65, .45, x=x, z=z, col=CIM) for x, z in ((0, 0), (.7, .3), (-.6, .35))]; return m
def cicek():
    m = D("cicek_k", "Kızıl kanyon çiçekleri", 1500, "break"); R = m.rnd; [grass(m, 7, .45, .4, x=x, z=z, col=CIM) for x, z in ((0, 0), (1.0, .2), (-.9, .1))]
    for i in range(18): x, z = R.uniform(-1.7, 1.7), R.uniform(-.7, .7); h = R.uniform(.35, .65); m.cyl(.018, h, "#6E8A2E", x, 0, z, 4); m.lathe([(h, .04), (h+.10, .12), (h+.13, .06)], ["#E2421E", "#F2B91E", "#F47A9A"][i % 3], x, 0, z, 6)
    return m
def kaya(): m = D("kaya_k", "Kızıl kaya", 700, "solid"); [m.blob(r, KIZIL[:4], x, r*.4, z, .18, 1, (1.2, .85, 1), flat=0) for x, z, r in ((0, 0, 1.0), (1.3, .4, .55), (-1.1, .5, .45))]; return m
def katmanli(): m = D("kaya_katman_k", "Katmanlı kanyon kayası", 1800, "solid"); [katman(m, r, r*.75, h, x, z, 0, 10, 6, KIZIL, .78, etek=.16, jit=.14) for x, z, r, h in ((0, 0, 2.2, 4.6), (2.6, .5, 1.3, 2.6), (-2.3, .6, 1.2, 2.0))]; return m
def duvar(): m = D("kanyon_duvari", "Kanyon duvarı", 2600, "solid"); [katman(m, r, 1.9, h, x, z, 0, 11, 7, KIZIL, .82, etek=.12, jit=.12, ust="#A8B64A") for x, z, r, h in ((-2.9, 0, 2.4, 7.0), (.6, -.3, 2.5, 8.6), (3.5, .1, 2.0, 6.0))]; m.blob(.8, ARD, .6, 8.9, -.2, .18, 1, (1.2, .8, 1)); return m
def kule(): m = D("kaya_kule_k", "Kaya kuleleri", 2200, "solid"); [katman(m, r, r*.9, h, x, z, 0, 9, 8, KIZIL, .62, etek=.24, jit=.18) for x, z, r, h in ((0, 0, 1.4, 8.4), (2.0, .3, 1.1, 6.0), (-1.9, .4, 1.0, 5.0), (.9, 1.2, .7, 3.2))]; return m
def dengeli(): m = D("denge_tasi_k", "Kanyon denge taşı", 1600, "solid"); denge(m, 1.9, 5.4); return m
def kemerli(): m = D("kemer_k", "Pencere kaya", 1600, "solid"); kemer(m, 7.4, 6.0, 1.5, 1.9, n=11, kalin=1.8); [m.blob(r, KIZIL[:3], x, r*.4, z, .18, 0, (1.2, .8, 1), flat=0) for r, x, z in ((.7, -3.0, 1.3), (.5, 3.3, 1.2))]; return m
def dere(): m = D("dere_k", "Turkuaz kanyon deresi", 2000, "solid"); m.prism([(-4, -.4), (-2, -.1), (0, -.5), (2.2, 0), (4, -.3), (4, -2.3), (2.2, -2.2), (0, -2.5), (-2, -2.1), (-4, -2.4)], .1, SU, "y", 0); R = m.rnd; [m.blob(R.uniform(.3, .55), KIZIL[:4], -3.8+.72*i, .12, .1 if s > 0 else 2.5, .18, 0, (1.2, .75, 1), flat=0) for i in range(12) for s in (-1, 1)]; [m.box(.8, .03, .12, "#E6F7F8", x, .1, z) for x, z in ((-2.4, 1.0), (0, 1.6), (2.4, .9))]; [grass(m, 7, .8, .25, x=x, z=-.1, col=CIM) for x in (-3, 1.2)]; return m
def selale(): m = D("selale_k", "Kanyon şelalesi", 2600, "solid"); [katman(m, r, 1.9, h, x, z, 0, 11, 6, KIZIL, .84, etek=.12, jit=.12, ust="#A8B64A") for x, z, r, h in ((-2.4, 0, 2.2, 6.4), (2.4, 0, 2.2, 6.0), (0, -.9, 2.2, 6.0))]; m.prism([(-.8, .1), (.8, .1), (.6, 6.0), (-.6, 6.0)], .3, SU, "z", 1.05); [m.box(.14, 5.6, .1, "#EAF8FA", x, .2, 1.36) for x in (-.4, .1, .45)]; m.lathe([(0, 1.7), (.12, 1.6)], SU, 0, 0, 2.2, 12, capcol="#7FD2DC"); [m.blob(.4, "#F1F8FA", x, .25, 1.6, .1, 0) for x in (-.6, 0, .6)]; return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (ardic, ardic_kucuk, kavak, kavak_sari, cam_, cam_g, cam_obek, kuru, agave, incir, adacayi, ot, cicek, kaya, katmanli, duvar, kule, dengeli, kemerli, dere, selale)]
