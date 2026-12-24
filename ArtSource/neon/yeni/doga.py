"""Neon Gece bitkileri: pembe kiraz, ışık sarılı palmiye, bambu, bonsai, holo ağaç, ışıklı saksı ağaçları, su bahçesi. """
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from deniz import palmiye
from isikli import CY, PK, VI, YE, GR, ORN, BL, INK, GRIK, boru
from kis import yere
D = lambda k, t, lim=3200, tough="topple": M(k, t, "doğa", tough, lim)
PEM = ["#E868A8", "#D04A90", "#A83274", "#7E2258"]; YES = ["#3FA86A", "#2C8A56", "#1E6A44", "#124A32"]; MORY = ["#8A5AD8", "#6E40BC", "#52309A", "#3A206E"]; SARY = ["#E8A83A", "#D08A22", "#A86A18", "#7A4A10"]; KAYA_ = ["#4E5674", "#3E4662", "#5E6888"]
def sar(m, h, r, c, n=5, x=0, z=0):
    """Gövdeye sarılı ışık."""
    boru(m, [(x+r*math.cos(t), .3+h*t/(n*6.283), z+r*math.sin(t)) for t in [n*6.283*i/(n*8) for i in range(n*8+1)]], c, .035)
def kiraz(): m = D("kiraz_neon", "Pembe kiraz ağacı"); yaprakli(m, 6.2, 2.4, PEM, n=8, g=.22); sar(m, 2.4, .32, YE, 4); return m
def kiraz2(): m = D("kiraz_egik", "Eğik kiraz ağacı", 2200); m.tube([(0, 0, 0), (.5, 1.5, 0), (.2, 2.8, .1), (1.2, 4.0, .1)], [.34, .24, .2, .1], KABUK, 7); [m.blob(r, PEM, x, y, z, .16, 1, (1.2, .8, 1.05)) for r, x, y, z in ((1.5, 1.2, 4.6, 0), (1.1, 2.7, 4.2, .3), (1.1, -.3, 4.0, -.2), (.8, 1.8, 5.5, -.1))]; return m
def palm(): m = D("palmiye_neon", "Işık sarılı palmiye", 2600); palmiye(m, 7.6, lean=.3, hc=False); sar(m, 4.6, .34, PK, 6); return m
def palm2(): m = D("palmiye_ikiz_n", "İkiz ışıklı palmiye", 4600); palmiye(m, 8.2, lean=.3, hc=False); palmiye(m, 5.8, 1.6, .5, lean=.6, ry=40, hc=False); sar(m, 4.4, .34, CY, 6); return m
def mor(): m = D("mor_agac_n", "Mor şehir ağacı"); yaprakli(m, 6.8, 2.2, MORY, n=7, g=.22); return m
def yesil(): m = D("yesil_agac_n", "Koyu yeşil cadde ağacı"); yaprakli(m, 7.2, 2.4, YES, n=8, g=.24); sar(m, 2.6, .34, GR, 4); return m
def gink(): m = D("sari_agac_n", "Amber sokak ağacı"); yaprakli(m, 6.4, 2.0, SARY, n=7, g=.2); return m
def bambu():
    m = D("bambu", "Bambu öbeği", 2400); R = m.rnd
    for i in range(11):
        x, z, h = R.uniform(-1.4, 1.4), R.uniform(-.7, .7), R.uniform(4.2, 7.2); e = R.uniform(-.5, .5); m.lathe([(h*j/6, .09*(1-.08*j)) for j in range(7)], [["#5AA83E", "#4A9032"][j % 2] for j in range(6)], x, 0, z, 6); [m.prism([(0, 0), (.5, .16), (1.0, -.1), (.5, -.06)], .05, ["#4FB04A", "#3A9040"][j % 2], "z", -.025) if 0 else m.blob(.42, ["#4FB04A", "#3A9040", "#62C45A"], x+.25*(-1) ** j, h*(.6+.13*j), z, .25, 0, (1.4, .45, 1)) for j in range(4)]
    m.box(3.6, .3, 2.0, INK, 0, 0, 0, .04); m.box(3.64, .08, 2.04, GR, 0, .1, 0); return m
def bonsai(): m = D("dev_bonsai", "Işıklı saksıda dev bonsai", 1900); m.box(2.6, .8, 1.7, INK, 0, 0, 0, .1); m.box(2.64, .08, 1.74, ORN, 0, .3, 0); m.tube([(0, .8, 0), (-.5, 1.6, 0), (.3, 2.3, 0), (.0, 3.2, 0)], [.34, .26, .18, .10], KABUK, 7); [m.tube([(-.2, 1.9, 0), (-1.3, 2.3, .1)], [.14, .06], KABUK, 5), m.tube([(.25, 2.3, 0), (1.4, 2.7, 0)], [.14, .06], KABUK, 5)]; [m.blob(r, YES, x, y, z, .15, 1, (1.4, .55, 1.1)) for r, x, y, z in ((.8, -1.5, 2.6, .1), (.85, 1.6, 3.0, 0), (.95, 0, 3.7, 0))]; return m
def holo():
    """Işık borusundan ağaç."""
    m = D("holo_agac", "Işık borusundan ağaç", 1200); m.lathe([(0, .9), (.24, .9)], INK, n=12); m.lathe([(.24, .12), (1.8, .10)], GRIK, n=7); [m.tube([(r*math.cos(a), y, r*math.sin(a)) for a in [2*math.pi*i/9 for i in range(9)]], .05, c, 4, closed=True) for r, y, c in ((1.7, 1.8, CY), (1.35, 2.8, VI), (1.0, 3.8, PK), (.6, 4.8, CY), (.25, 5.6, PK))]; [boru(m, [(1.7*math.cos(a), 1.8, 1.7*math.sin(a)), (0, 6.2, 0)], c, .045) for a, c in [(2*math.pi*i/6, CY if i % 2 else PK) for i in range(6)]]; return m
def holo2(): m = D("holo_cicek", "Işıklı dev çiçekler", 1500); [m.tube([(x, 0, z), (x+.1, h*.6, z), (x, h, z)], .06, "#1E8A5A", 5) or [m.lathe([(0, .02), (.35, .24), (.8, .02)], c, x+.42*math.cos(a), h-.1, z+.42*math.sin(a), 5) for a in [2*math.pi*i/6 for i in range(6)]] or m.blob(.2, YE, x, h+.2, z, 0, 0) for x, z, h, c in ((0, 0, 3.0, PK), (-1.3, .3, 2.2, VI), (1.3, .2, 2.5, CY))]; return m
def saksi(): m = D("saksi_top_n", "Işıklı saksıda top ağaç", 900); m.box(1.4, 1.0, 1.4, INK, 0, 0, 0, .05); m.box(1.44, .08, 1.44, PK, 0, .7, 0); m.cyl(.1, 1.6, KABUK, 0, 1.0, 0, 6); m.blob(1.1, YES, 0, 3.2, 0, .08, 1); return m
def selvi(): m = D("selvi_neon", "Işık halkalı selvi", 700); m.cyl(.14, .5, KABUK, n=6); m.lathe([(.3, .3), (1.4, 1.0), (3.6, .9), (6.4, .05)], [YES[1], YES[0], YES[1]], n=9); [m.tube([(r*math.cos(a), y, r*math.sin(a)) for a in [2*math.pi*i/10 for i in range(10)]], .05, CY, 4, closed=True) for y, r in ((1.5, 1.05), (3.0, .98), (4.5, .70))]; return m
def cit(): m = D("cali_cit_n", "Işıklı budanmış çit", 700, "break"); [m.box(1.5, 1.0, .9, YES[i % 2], -2.4+1.6*i, .1, 0, .10) for i in range(4)]; m.box(6.6, .14, 1.1, INK, 0, 0, 0); m.box(6.62, .06, .06, VI, 0, .05, .56); return m
def cali(): m = D("cali_n", "Pembe çiçekli çalı", 1300, "break"); [m.blob(r, YES, x, r*.6, z, .18, 1, (1.2, .85, 1), flat=0) for r, x, z in ((1.0, 0, 0), (.7, 1.1, .2), (.65, -1.0, .15))]; R = m.rnd; [m.blob(.13, PK, 1.4*math.cos(a)*u, 1.05-.4*abs(math.cos(a))*u, .8*abs(math.sin(a))*u+.2, .1, 0) for a, u in [(R.uniform(0, 6.28), R.uniform(.3, .95)) for _ in range(14)]]; return m
def ot(): m = D("ot_n", "Süs otu", 800, "break"); [grass(m, 9, .85, .45, x=x, z=z, col=("#3F9A7A", "#2A745C")) for x, z in ((0, 0), (.7, .3), (-.6, .35))]; return m
def su(): m = D("isikli_su_bahcesi", "Işıklı su bahçesi", 1300, "solid"); m.lathe([(0, 3.5), (.4, 3.4), (.4, 3.0), (.2, 3.0)], [INK, GRIK, INK], n=18); m.lathe([(.2, 3.02), (.26, 3.0)], "#1E7AA8", n=18, capcol="#1E7AA8"); m.tube([(3.45*math.cos(a), .44, 3.45*math.sin(a)) for a in [2*math.pi*i/18 for i in range(18)]], .06, CY, 4, closed=True); [m.lathe([(0, .5), (.05, .46)], "#2C8A56", x, .27, z, 9) or m.lathe([(.05, .08), (.24, .26), (.34, .04)], PK, x, .27, z, 7) for x, z in ((-1.3, .8), (1.1, -1.0), (.9, 1.2))]; m.lathe([(0, .2), (1.6, .12), (2.0, .5)], "#9AD8F0", 0, .26, 0, 8); return m
def kaya(): m = D("kaya_n", "Işık çizgili park kayası", 800, "solid"); [m.blob(r, KAYA_, x, r*.4, z, .18, 1, (1.2, .85, 1), flat=0) for r, x, z in ((1.2, 0, 0), (.7, 1.5, .4), (.5, -1.3, .5))]; return m
def duvar(): m = D("dikey_bahce_n", "Işıklı dikey bahçe", 2300, "solid"); m.box(5.4, 4.6, .6, INK, 0, 0, 0, .05); R = m.rnd; [m.blob(R.uniform(.3, .42), [YES, MORY, PEM, YES][R.randrange(4)], -2.3+.52*i, .6+.56*j, .34, .2, 0, (1.1, 1, .7)) for i in range(10) for j in range(7)]; [m.box(5.6, .12, .7, c, 0, y, 0) for y, c in ((0.02, CY), (4.6, PK))]; return m
def cam_(): m = D("cam_n", "Koyu şehir çamı", 3200); cam(m, 8.6, 1.9, kat=6, leaf=YES); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (kiraz, kiraz2, palm, palm2, mor, yesil, gink, bambu, bonsai, holo, holo2, saksi, selvi, cit, cali, ot, su, kaya, duvar, cam_)]
