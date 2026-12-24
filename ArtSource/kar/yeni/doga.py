"""Kar doğası: karlı çamlar, çıplak ağaçlar, kar yığınları, buz kayaları, donmuş göl ve şelale."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from kis import *
D = lambda k, t, lim=1800, tough="topple": M(k, t, "doğa", tough, lim)
KOYU = ["#335E6A", "#264A57", "#1B3844", "#12262F"]
def cam_karli(): m = D("cam_karli", "Karlı çam"); kpine(m, 7.4, 2.0); return m
def cam_karli_genc(): m = D("cam_karli_genc", "Genç karlı çam", 1200); kpine(m, 3.8, 1.3, 3); return m
def cam_karli_ulu(): m = D("cam_karli_ulu", "Ulu karlı çam", 2400); kpine(m, 11.5, 2.7, 6, kar=.58); return m
def cam_mavi(): m = D("cam_mavi", "Mavi ladin", 1800); kpine(m, 8.4, 1.8, 5, leaf=KOYU, kar=.5); return m
def cam_ince(): m = D("cam_ince", "İnce ladin", 1800); kpine(m, 8.8, 1.2, 5, leaf=KOYU, kar=.66); return m
def cam_karli_obek(): m = D("cam_karli_obek", "Karlı çam öbeği", 4200, "solid"); [kpine(m, h, r, t, x, z) for h, r, t, x, z in ((8.4, 2.0, 4, 0, 0), (6.4, 1.7, 4, 2.6, .8), (5.4, 1.5, 3, -2.3, 1.0))]; mound(m, 7.5, 4, .35, .2, .4, sub=1); return m
def cam_karli_sira(): m = D("cam_karli_sira", "Karlı çam sırası", 5600, "solid"); [kpine(m, m.rnd.uniform(6, 9), m.rnd.uniform(1.5, 2.0), 4, -5.4+2.7*i, m.rnd.uniform(-.6, .6), leaf=KCAM if i % 2 else KOYU) for i in range(5)]; return m
def ciplak_agac(): m = D("ciplak_agac", "Karlı çıplak ağaç"); bare(m, 6.4, 2.0); mound(m, 1.8, 1.6, .22, sub=1); return m
def ciplak_ulu(): m = D("ciplak_ulu", "Ulu çıplak meşe", 2600); bare(m, 8.6, 3.2, tr=.27, n=9, col="#5C4638"); mound(m, 3, 2.6, .3, sub=1); return m
def hus_kis(): m = D("hus_kis", "Kış huşu", 2000); bare(m, 7.6, 1.5, col="#E3E0D8", tr=.12, n=7); [m.box(.26, .06, .27, "#2B2F35", 0, .4+.42*i, 0) for i in range(5)]; return m
def ardic(): m = D("ardic", "Karlı ardıç", 1200, "break"); R = m.rnd; [m.blob(r, KCAM, x, r*.7, z, .16, 1, (1.1, .85, 1), flat=0) or m.blob(r*.82, KAR, x+.03, r*1.08, z, .1, 1, (1.1, .5, 1)) for r, x, z in ((.8, 0, 0), (.6, .95, .2), (.55, -.85, .3))]; return m
def cali_kuru(): m = D("cali_kuru", "Kuru çalı", 900, "break"); R = m.rnd; [m.tube([(0, 0, 0), (math.cos(a)*.3, .5, math.sin(a)*.3), (math.cos(a+.2)*.7, 1.0+.3*(i % 3), math.sin(a+.2)*.7)], [.04, .03, .008], "#7A5B42", 4) or m.blob(.10, "#C8332B", math.cos(a+.2)*.62, .92+.27*(i % 3), math.sin(a+.2)*.62, 0, 0) for i, a in enumerate([i*.63 for i in range(10)])]; mound(m, 1.6, 1.4, .25, sub=1); return m
def ot_kuru(): m = D("ot_kuru", "Kardan çıkan ot", 700, "break"); [grass(m, 7, .7, .45, x=x, z=z, col=("#C9A963", "#A98A4A")) for x, z in ((-.5, 0), (.5, .25), (0, -.5))]; mound(m, 2.2, 1.8, .16, sub=1); return m
def kutuk(): m = D("kutuk", "Karlı kütük", 700, "break"); m.lathe([(0, .62), (.15, .48), (.55, .42)], "#6F4E37", n=10, capcol="#D8A868"); m.lathe([(0, .40), (.10, .42), (.22, .30)], KAR[0], .02, .55, -.03, 9); [m.tube([(math.cos(a)*.4, .15, math.sin(a)*.4), (math.cos(a)*.95, .02, math.sin(a)*.95)], [.14, .04], "#6F4E37", 5) for a in (.4, 1.9, 3.3, 4.9)]; return m
def devrik(): m = D("devrik", "Devrik karlı gövde", 1200, "break"); m.tube([(-3, .45, 0), (0, .5, .1), (3, .38, -.1)], [.46, .42, .30], "#6F4E37", 9); [m.tube([(x, .6, 0), (x+.4, 1.3, s*.5)], [.12, .03], "#6F4E37", 5) for x, s in ((-1, 1), (.8, -1), (2.0, 1))]; [m.blob(.42, KAR, -2.6+.75*i, .84, m.rnd.uniform(-.05, .05), .08, 1, (1.25, .42, .85)) for i in range(8)]; mound(m, 7, 2, .28, sub=1); return m
def kar_yigini(): m = D("kar_yigini", "Kar yığını", 900, "break"); [mound(m, w, d, h, x, z, sub=1) for w, d, h, x, z in ((3.0, 2.2, 1.0, 0, 0), (2.0, 1.8, .7, 1.5, .3), (1.8, 1.6, .55, -1.5, .4))]; return m
def kar_tepe(): m = D("kar_tepe", "Kar tepesi", 1200, "solid"); mound(m, 13, 8, 2.6); mound(m, 7, 5, 1.6, 4.5, 1.6, sub=1); return m
def kar_dalga(): m = D("kar_dalga", "Rüzgâr kar dalgası", 700, "break"); m.prism([(-1.6, 0), (1.3, 0), (1.55, .9), (1.2, 1.15), (.7, 1.0), (-.6, .42)], 5, KAR[0], "x", -2.5, .05); mound(m, 6, 3.4, .5, 0, -.4, sub=1); return m
def kaya_karli(): m = D("kaya_karli", "Karlı kaya", 800, "break"); [rock(m, r, ("#8A929C", "#6E7681", "#505863"), x, 0, z) or m.blob(r*.86, KAR, x-.05, r*.80, z-.03, .12, 1, (1.15, .36, .95)) for r, x, z in ((1.15, 0, 0), (.65, 1.35, .3))]; return m
def kaya_karli_dev(): m = D("kaya_karli_dev", "Dev karlı kaya", 1600, "solid"); [m.blob(r, ("#87909B", "#6C7480", "#4F5762"), x, r*h*.5, z, .20, 1, (1, h, .9), flat=0) or m.blob(r*.8, KAR, x, r*h*1.18, z, .1, 1, (1.05, .34, .95)) for r, x, z, h in ((2.0, 0, 0, 1.5), (1.4, 2.2, .5, 1.1), (1.2, -2.0, .7, .9))]; mound(m, 8, 5, .5, 0, .6, sub=1); return m
def buz_kristal():
    m = D("buz_kristal", "Buz kristalleri", 700, "break"); R = m.rnd
    for i in range(9):
        a = i*2.4; q = .25+.13*i; h = 2.7-.22*i; r = .36-.018*i
        with m.at(math.cos(a)*q, -.1, math.sin(a)*q, rx=math.sin(a)*(8+3*i), rz=-math.cos(a)*(8+3*i)): m.rings([[(k*r*math.cos(2*math.pi*j/6), y, -k*r*math.sin(2*math.pi*j/6)) for j in range(6)] for y, k in ((0, .8), (h*.72, 1), (h, .06))], [BUZ[i % 2+1], BUZ[0]])
    mound(m, 3.4, 3, .3, sub=1); return yere(m)
def buz_kaya():
    m = D("buz_kaya", "Buz bloğu", 900, "solid"); R = m.rnd
    for x, z, w, h in ((0, 0, 2.6, 3.4), (2.0, .5, 1.8, 2.1), (-1.9, .4, 1.6, 2.6)): P = [(math.cos(a)*w*.5*R.uniform(.85, 1.12), -math.sin(a)*w*.42*R.uniform(.85, 1.12)) for a in [2*math.pi*i/7 for i in range(7)]]; m.rings([[(x+p*k, y+(R.uniform(-.2, .2) if y else 0), z+q*k) for p, q in P] for y, k in ((0, 1.1), (h*.55, 1), (h, .62))], [BUZ[2], BUZ[1]], capcol=BUZ[0]); m.blob(w*.36, KAR, x, h, z, .1, 1, (1.05, .28, .9))
    mound(m, 6.4, 3.4, .4, 0, .4, sub=1); return m
def selale_buz():
    m = D("selale_buz", "Donmuş şelale", 2400, "solid"); m.rings([[(x, 0, z) for x, z in ((-5, 1.6), (5, 1.6), (5.4, -3), (-5.4, -3))], [(x, 4.4, z) for x, z in ((-4.6, .7), (4.4, .9), (4.8, -3), (-4.8, -3))], [(x, 8.6, z) for x, z in ((-4.0, -.3), (3.8, -.1), (4.2, -3), (-4.2, -3))]], ["#6C7480", "#87909B"], capcol=KAR[0]); R = m.rnd
    for i in range(15): x = -3.4+6.8*i/14; h = R.uniform(5.2, 8.6); r = R.uniform(.26, .46); m.tube([(x, 8.6, -.1), (x+R.uniform(-.1, .1), 5.2, 1.0), (x, 8.7-h, 1.6+R.uniform(0, .3))], [r*.9, r*1.1, r*.16], [BUZ[0], BUZ[1], KAR[0]][i % 3], 6)
    [m.blob(r, KAR, x, 8.7, -1.3, .1, 1, (1.3, .4, 1)) for r, x in ((1.6, -2.6), (1.9, .3), (1.5, 2.8))]; [m.blob(r, BUZ, x, .1, 2.2, .14, 0, flat=0) for r, x in ((.8, -2), (1.0, .4), (.7, 2.4))]; [m.blob(1.3, ("#87909B", "#6C7480", "#4F5762"), x, .5, 1.6, .2, 1, flat=0) for x in (-5, 5)]; return m
def gol_donmus():
    m = D("gol_donmus", "Donmuş gölet", 1700, "solid"); n = 18; R = m.rnd; K = [R.uniform(.88, 1.1) for _ in range(n)]; f = lambda a, y: [(5.2*a*K[i]*math.cos(2*math.pi*i/n), y, -3.4*a*K[i]*math.sin(2*math.pi*i/n)) for i in range(n)]; m.rings([f(1.12, 0), f(1.04, .30), f(.93, .16)], [KAR[1], KAR[0]], capcol="#9FD2E8")
    [m.box(L, .012, .05, "#E8F6FC", x, .165, z) for L, x, z in ((3.2, -.5, .3), (1.8, 1.4, -.8), (1.4, -2, -1))]; [m.blob(r, KAR, x, .2, z, .1, 1, (1.2, .5, 1)) for r, x, z in ((.9, -4.6, 1), (.7, 4.4, -1.2), (.8, 3.6, 2))]; m.cyl(.34, .03, "#24506E", 1.2, .16, .9, 10); m.box(.9, .4, .4, "#B23A2C", .1, .17, 1.1, .03); m.tube([(.6, .5, 1.0), (1.3, 1.0, .9)], .02, DARK, 4); return yere(m)
def koru_kis(): m = D("koru_kis", "Kış korusu", 6500, "solid"); bare(m, 7, 1.9, -2.4, .4); bare(m, 6, 1.6, 2.6, .8, col="#E3E0D8", tr=.12); kpine(m, 8.6, 1.9, 4, .2, -1.4); kpine(m, 5.6, 1.5, 3, 3.2, -1.6, leaf=KOYU); mound(m, 8, 5, .4, sub=1); return m
ALL = [cam_karli, cam_karli_genc, cam_karli_ulu, cam_mavi, cam_ince, cam_karli_obek, cam_karli_sira, ciplak_agac, ciplak_ulu, hus_kis, ardic, cali_kuru, ot_kuru, kutuk, devrik, kar_yigini, kar_tepe, kar_dalga, kaya_karli, kaya_karli_dev, buz_kristal, buz_kaya, selale_buz, gol_donmus, koru_kis]
