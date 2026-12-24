"""Otoyol doğası: şevde tek tek ağaçlar, tarlalar, ayçiçeği, lavanta, kaya yarması, dere menfezi."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from arazi import katman
from kis import yere
D = lambda k, t, lim=2600, tough="topple": M(k, t, "doğa", tough, lim)
YES = ["#6FA043", "#588834", "#437026", "#2F541B"]; ZEY = ["#8FA468", "#758B50", "#5E7340", "#46582F"]; SARI = ["#EDC233", "#DBA625", "#BE861C", "#8F6014"]; KIZ = ["#D8622C", "#BC4A24", "#96381D", "#682614"]; CAM = ["#4F8A4A", "#3B7038", "#2B552B", "#1D3D1F"]; KR = ["#C9B08A", "#B59A72", "#D8C29E"]; CIM = ("#8DB042", "#658A32")
def cinar(): m = D("cinar_oto", "Yol çınarı", 3400); yaprakli(m, 8.2, 2.9, YES, n=8, g=.30); return m
def ihlamur(): m = D("ihlamur_oto", "Ihlamur", 3200); yaprakli(m, 6.6, 2.3, YES, n=7, g=.22); return m
def akca_s(): m = D("akca_sari_oto", "Sarı akçaağaç", 3200); yaprakli(m, 6.8, 2.4, SARI, n=7, g=.22); return m
def akca_k(): m = D("akca_kizil_oto", "Kızıl akçaağaç", 3200); yaprakli(m, 6.2, 2.2, KIZ, n=7, g=.22); return m
def kavak(): m = D("kavak_oto", "Rüzgâr kavağı", 1500); m.lathe([(0, .22), (2.4, .14)], KABUK, n=7); m.lathe([(1.2, .35), (2.6, 1.05), (5.0, 1.15), (8.0, .75), (10.6, .06)], [YES[3], YES[2], YES[1], YES[0]], n=8, ph=.2); [m.blob(.55, YES, .7*math.cos(a), y, .7*math.sin(a), .2, 0, (1, 1.5, 1)) for a, y in ((0, 3), (2.1, 4.4), (4.2, 5.8), (1, 7.2), (5.2, 2.6))]; return m
def kavak_sirasi():
    m = D("kavak_sirasi", "Kavak sırası", 2400, "solid")
    for x, h in ((-3.6, 9.4), (-1.2, 10.6), (1.2, 9.8), (3.6, 11.0)): m.lathe([(0, .2), (2.2, .13)], KABUK, x, 0, 0, 6); m.lathe([(1.0, .3), (2.4, .95), (h*.48, 1.05), (h*.76, .7), (h, .05)], [YES[3], YES[2], YES[1], YES[0]], x, 0, 0, 8, ph=x); m.blob(.5, YES, x+.6, 3.4, .5, .2, 0, (1, 1.5, 1))
    return m
def cam_(): m = D("cam_oto", "Şev çamı"); cam(m, 8.6, 2.1, kat=6, leaf=CAM); return m
def cam_obek(): m = D("cam_obek_oto", "Çam öbeği", 5200, "solid"); [cam(m, h, r, x, z, kat=6, leaf=CAM) for h, r, x, z in ((9.0, 2.0, 0, 0), (7.0, 1.7, 2.8, .8), (6.2, 1.6, -2.6, .9))]; return m
def fistik():
    m = D("fistik_oto", "Fıstık çamı", 1600); m.tube([(0, 0, 0), (.2, 2.6, 0), (0, 5.2, .1)], [.28, .2, .16], KABUK, 7); [m.tube([(0, 4.6, 0), (1.5*math.cos(a), 6.1, 1.5*math.sin(a))], .08, KABUK, 4) for a in (.4, 2.5, 4.6)]; [m.blob(r, CAM, x, y, z, .13, 1, (1.35, .5, 1.25)) for r, x, y, z in ((1.7, 0, 6.8, 0), (1.2, 1.7, 6.3, .3), (1.2, -1.6, 6.4, -.3), (1.0, .2, 6.2, 1.4))]; return m
def zeytin(): m = D("zeytin_oto", "Zeytin ağacı", 2000); m.tube([(0, 0, 0), (.3, .9, 0), (-.1, 1.9, .1)], [.4, .28, .2], "#8A7A66", 7); [m.tube([(0, 1.5, 0), (1.1*math.cos(a), 2.6, 1.1*math.sin(a))], .1, "#8A7A66", 4) for a in (0, 2.1, 4.2)]; [m.blob(r, ZEY, x, y, z, .17, 1, (1.1, .8, 1.05)) for r, x, y, z in ((1.25, 0, 3.3, 0), (.95, 1.2, 2.8, .3), (.95, -1.1, 2.9, -.2), (.8, .1, 2.7, 1.0))]; return m
def cit_cali(): m = D("cali_siti", "Budanmış çalı çiti", 900, "break"); [m.box(1.55, 1.2+.1*(i % 2), 1.0, YES[i % 2], -2.4+1.6*i, 0, 0, .16) for i in range(4)]; R = m.rnd; [m.blob(.3, YES, R.uniform(-3, 3), 1.2, R.uniform(-.3, .3), .2, 0) for _ in range(9)]; return m
def zakkum(): m = D("zakkum_oto", "Pembe zakkum", 1700, "break"); R = m.rnd; [m.blob(r, YES, x, r*.7, z, .17, 1, (1.05, .95, 1), flat=0) for r, x, z in ((1.0, 0, 0), (.75, 1.1, .2), (.7, -1.0, .1))]; [m.blob(.15, R.choice(["#F06A9A", "#F8A6C2", "#E2447C"]), 1.6*math.cos(a)*u, 1.5-.7*abs(math.cos(a)*u)+.1, .85*math.sin(a)*u+.15, .1, 0) for a, u in [(R.uniform(0, 6.28), R.uniform(.2, .95)) for _ in range(34)]]; return m
def aycicegi():
    m = D("aycicegi_oto", "Ayçiçeği tarlası", 2600, "break"); m.box(5.4, .1, 2.6, "#7A5A38"); R = m.rnd
    for i in range(7):
        for z in (-.8, 0, .8):
            x = -2.35+.78*i+R.uniform(-.1, .1); h = R.uniform(1.3, 1.75); m.cyl(.035, h, "#5E8A2E", x, .1, z, 5); [m.prism([(x, .5+.2*k), (x+s*.4, .75+.2*k), (x+s*.1, .85+.2*k)], .03, YES[k], "z", z) for k, s in ((0, 1), (1, -1))]
            with m.at(x, h+.1, z+.05, rx=-12): m.lathe([(0, .30), (.05, .24)], "#F6C21C", 0, 0, 0, 9, "z", capcol="#F6C21C"); m.lathe([(.05, .15), (.09, .12)], "#6B3E1E", 0, 0, 0, 8, "z", capcol="#4E2C16")
    return m
def lavanta(): m = D("lavanta_oto", "Lavanta sıraları", 1700, "break"); m.box(5.4, .08, 2.8, "#8A6A48"); R = m.rnd; [m.blob(R.uniform(.34, .42), ["#7A52B8", "#9068CC", "#6440A0"], -2.3+.66*i, .34, z, .16, 0, (1.05, .95, .9)) or m.blob(.3, YES[1], -2.3+.66*i, .14, z, .1, 0, (1.2, .6, 1)) for i in range(8) for z in (-.95, 0, .95)]; return m
def bugday(): m = D("bugday_oto", "Buğday tarlası", 1500, "break"); m.box(5.4, .78, 2.6, "#E2B53C", 0, 0, 0, .06); R = m.rnd; [m.prism([(x-.06, .7), (x+.06, .7), (x+R.uniform(-.1, .1), R.uniform(1.0, 1.2))], .05, R.choice(["#F0CB58", "#D9A62E"]), "z", z) for x in [-2.6+.22*i for i in range(24)] for z in (-1.1, -.4, .3, 1.0, 1.2)]; return m
def papatya():
    m = D("papatya_oto", "Şev çiçekleri", 1500, "break"); R = m.rnd; [grass(m, 8, .5, .4, x=x, z=z, col=CIM) for x, z in ((0, 0), (1.1, .3), (-1.0, -.2))]
    for i in range(20): x, z = R.uniform(-1.8, 1.8), R.uniform(-.8, .8); h = R.uniform(.35, .7); m.cyl(.018, h, "#5E8A2E", x, 0, z, 4); m.lathe([(h, .11), (h+.05, .08)], ["#F6F4EA", "#D0382B", "#F2B91E"][i % 3], x, 0, z, 7, capcol=["#F2B91E", "#2B1A1A", "#D98A1E"][i % 3])
    return m
def ot(): m = D("ot_oto", "Şev otu", 700, "break"); [grass(m, 9, .6, .45, x=x, z=z, col=CIM) for x, z in ((0, 0), (.7, .3), (-.6, .35))]; return m
def yarma(): m = D("kaya_yarmasi", "Ağlı kaya yarması", 2600, "solid"); [katman(m, r, 1.8, h, x, z, 0, 10, 5, KR, .74, etek=.14, jit=.15, ust="#86A644") for x, z, r, h in ((-2.4, 0, 2.2, 5.0), (.8, -.2, 2.4, 6.4), (3.2, .1, 1.7, 4.2))]; [m.box(.14, 2.0, .14, "#8A929B", x, 0, 2.3) for x in (-4, -1.4, 1.4, 4)]; [m.tube([(-4, y, 2.3), (4, y, 2.3)], .035, "#8A929B", 4) for y in (.6, 1.2, 1.8)]; return m
def kaya(): m = D("kaya_oto", "Şev kayası", 700, "solid"); [m.blob(r, KR, x, r*.4, z, .18, 1, (1.2, .8, 1), flat=0) for x, z, r in ((0, 0, 1.0), (1.3, .4, .55), (-1.1, .5, .4))]; return m
def menfez(): m = D("dere_menfezi", "Dere ve taş menfez", 1500, "solid"); m.prism([(-1.4, -2.2), (1.4, -2.2), (1.8, 0), (1.2, 2.4), (-1.6, 2.4), (-1.2, 0)], .10, "#4FB0CC", "y", 0); m.prism([(-3, 0), (-1.5, 0), (-1.3, 1.1), (-.7, 1.7), (0, 1.9), (.7, 1.7), (1.3, 1.1), (1.5, 0), (3, 0), (3, 2.6), (-3, 2.6)], .8, "#C6C2B8", "z", -2.8); m.box(6.4, .3, 1.1, "#B4B2AB", 0, 2.6, -2.4, .04); [m.blob(.4, KR, s*1.9, .14, z, .18, 0, (1.2, .7, 1), flat=0) for s in (-1, 1) for z in (-1.4, -.4, .7, 1.8)]; [grass(m, 7, .7, .3, x=s*2.3, z=1.0, col=CIM) for s in (-1, 1)]; return m
def tepecik(): m = D("cicekli_tepecik", "Çiçekli tepecik", 1500, "solid"); m.blob(2.6, ["#7FA83E", "#6F9834", "#8DB64A"], 0, .2, 0, .08, 2, (1.4, .55, .9), flat=0); R = m.rnd; [m.blob(.16, R.choice(["#F06A9A", "#F2B91E", "#F4F5F7"]), 3.0*math.cos(a)*u, .2+1.42*math.sqrt(max(0, 1-u*u)), 1.9*math.sin(a)*u, .1, 0) for a, u in [(R.uniform(0, 6.28), R.uniform(.1, .8)) for _ in range(26)]]; m.blob(.6, YES, 1.2, 1.5, -.3, .17, 1); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (cinar, ihlamur, akca_s, akca_k, kavak, kavak_sirasi, cam_, cam_obek, fistik, zeytin, cit_cali, zakkum, aycicegi, lavanta, bugday, papatya, ot, yarma, kaya, menfez, tepecik)]
