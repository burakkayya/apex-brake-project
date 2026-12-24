"""Yarış Pisti'nin ufku: yeşil tepeler, uzak dağlar, karşı tribün, dönme dolap, kasaba, rüzgâr gülleri, zeplin, gösteri uçağı."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from manzaralar import *
def _yere(m): m.T = [(o, c, np.c_[q[:, 0], np.maximum(q[:, 1], 0), q[:, 2]]) for o, c, q in m.T]; return m
CAYIR = (("#4E7431", "#5F8638", "#7A9A42", "#3F6A2C"), ("#4E7431", "#8A8F55", "#6E8E3C"), ("#8FA24E", "#A39A6E", "#7A9A42"))
def tepe_yesil(): return dag("tepe_yesil", "Yeşil tepeler", 7, 640, 260, 74, [(.18, .5, .70, .30), (.42, .5, 1.0, .36), (.66, .5, .78, .32), (.86, .5, .52, .24)], 58, 30, .95, CAYIR)
def tepe_orman(): return dag("tepe_orman", "Ormanlı yamaç", 19, 480, 240, 118, [(.34, .5, 1.0, .42), (.62, .5, .74, .38), (.82, .5, .40, .24)], 56, 32, .92)
def dag_uzak(): return dag("dag_uzak", "Uzak sıradağ", 31, 700, 260, 210, [(.16, .5, .60, .26), (.36, .5, 1.0, .34), (.58, .5, .72, .30), (.80, .5, .86, .28)], 64, 32, .62)
def karsi_tribun():
    m = C("karsi_tribun", "Karşı düzlük tribünü", 5200); L = 180; R = m.rnd; P = ["#D2362C", "#F3F1EC", "#1F6FB8", "#F2B91E", "#2B2F35", "#E8622A"]
    m.box(L, 3, .8, "#1B2C52", 0, 0, 12); m.prism([(12, 0), (12, 3), (-10, 17), (-12, 17), (-12, 0)], L, "#B9B6AE", "x", -L/2)
    for r in range(9):
        y, z = 3.4+r*1.5, 11-r*2.36
        for i in range(45): m.box(3.7, 1.1, 1.1, R.choice(P), -L/2+2+4*i, y, z)
    m.prism([(-13, 25), (14, 29), (14, 30), (-13, 26.6)], L+4, "#F3F1EC", "x", -L/2-2); [m.box(1.1, 26, 1.1, "#7E878D", -L/2+4+i*(L-8)/8, 0, -11.5) for i in range(9)]; [m.tube([(-L/2+4+i*(L-8)/8, 17, -11.5), (-L/2+4+i*(L-8)/8, 28.4, 8)], .35, "#7E878D", 4) for i in range(9)]
    for i in range(10): x = -L/2+9+i*18; m.cyl(.16, 7, "#C9CED4", x, 27, -9, 5); m.box(4.2, 2.4, .16, P[i % 4], x+2.2, 31.4, -9)
    return m
def donme_dolap():
    m = C("donme_dolap", "Dönme dolap", 5000); H, R = 40, 34; W = "#F3F1EC"; m.box(34, 2.4, 20, "#B9B6AE", 0, 0, 0, .3)
    for z in (-6, 6): [m.tube([(s*15, 2, z*1.3), (0, H, z*.55)], [1.0, .8], W, 6) for s in (-1, 1)]; m.box(17, 1.0, 1.0, W, 0, 18, z)
    m.cyl(2.2, 9, "#D2362C", 0, H, -4.5, 12, axis="z")
    def cark(m):
        n = 20
        for z in (-2.4, 2.4): [m.tube([(k*math.cos(2*math.pi*i/n), H+k*math.sin(2*math.pi*i/n), z) for i in range(n)], q, c, 4, True) for k, q, c in ((R, .5, W), (R*.62, .3, "#D2362C"))]; [m.tube([(0, H, z), (R*math.cos(2*math.pi*i/n), H+R*math.sin(2*math.pi*i/n), z)], .22, W, 4) for i in range(n)]
        for i in range(n): a = 2*math.pi*i/n; x, y = R*math.cos(a), H+R*math.sin(a); m.box(.5, .5, 5.4, "#7E878D", x, y-.25, 0); m.box(3.2, 3.4, 3.4, ["#D2362C", "#F2B91E", "#1F6FB8", "#3FA7B8"][i % 4], x, y-4.2, 0, .4); m.box(3.3, 1.2, 3.0, GLASSB, x, y-2.8, 0)
    spin(m, "cark", (0, H, 0), (0, 0, 1), .05, cark); return m
def kasaba():
    m = C("kasaba", "Tepedeki kasaba", 3600); R = m.rnd; m.rings([[(k*a*95, y, k*b*46) for a, b in [(math.cos(2*math.pi*i/14), -math.sin(2*math.pi*i/14)) for i in range(14)]] for y, k in ((0, 1), (9, .82), (15, .55), (18, .2))], ["#5F8638", "#6E8E3C", "#7A9A42"], capcol="#7A9A42")
    for i in range(34):
        a, q = R.uniform(0, 6.28), R.uniform(.12, .80); x, z = 95*q*math.cos(a), 46*q*math.sin(a); y = max(0, 17*(1-q*.95))-3; w, d, h = R.uniform(8, 13), R.uniform(8, 11), R.uniform(8, 13)
        m.box(w, h, d, R.choice(["#F3EADB", "#E9D8B8", "#F0C9A0", "#E6E2D6", "#D9B48A"]), x, y, z); m.prism([(x-w*.56, y+h-.2), (x+w*.56, y+h-.2), (x, y+h+w*.36)], d*1.08, R.choice(["#B5502F", "#C2603A", "#9A4228"]), "z", z-d*.54); [m.box(1.2, 1.7, .2, "#4A6A84", x+s*w*.24, y+h*.55, z+d/2+.02) for s in (-1, 1)]
    m.box(8, 34, 8, "#EDE3CF", 6, 12, -4); m.rings([[(6+a*5, 46, -4+b*5) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], [(6+a*.2, 60, -4+b*.2) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]], "#9A4228"); m.box(3, 5, 8.4, "#2B3A55", 6, 37, -4)
    for i in range(16): a = R.uniform(0, 6.28); x, z = 88*math.cos(a), 42*math.sin(a); m.blob(R.uniform(4, 6.5), ["#42652C", "#365727", "#4E7431"], x, 5, z, .12, 1, (1, 1.2, 1))
    return _yere(m)
def _gul(m, x, z, h, r, ad, ph=0):
    W = "#F3F1EC"; m.cyl(1.5, h, W, x, 0, z, 10, r2=.8); m.box(2.4, 2.4, 6.4, W, x, h-.6, z+.6, .4)
    def k(m):
        m.blob(1.3, W, x, h+.6, z+4.2, 0, 1)
        for i in range(3): a = ph+2*math.pi*i/3; c, s = math.cos(a), math.sin(a); f = lambda u, v, w: (x+c*u-s*v, h+.6+s*u+c*v, z+4.2+w); m.rings([[f(u, v*q, w*q2) for v, w in ((-1, 0), (0, -.35), (1, 0), (0, .35))] for u, q, q2 in ((.8, .7, 1.6), (r*.22, 1.5, 1), (r*.7, .9, .6), (r, .2, .3))], W)
    spin(m, ad, (x, h+.6, z+4.2), (0, 0, 1), .16, k)
def ruzgar_gulleri(): m = C("ruzgar_gulleri", "Rüzgâr gülleri", 2400); [_gul(m, x, z, h, r, f"pervane{i}", i) for i, (x, z, h, r) in enumerate(((-70, 0, 74, 34), (0, -22, 82, 36), (66, 6, 70, 32)))]; return m
def zeplin():
    m = C("zeplin", "Zeplin", 1400); n = 14; L = [(-30, .6), (-27, 3.4), (-18, 6.6), (-4, 8.2), (12, 7.8), (24, 5.2), (30, 2.0), (31.4, .2)]
    m.rings([[(r*math.cos(2*math.pi*(i+.5)/n), 14+r*math.sin(2*math.pi*(i+.5)/n), z) for i in range(n)] for z, r in L], [[("#E8622A" if j in (1, 5) else "#F3F1EC" if (i//2) % 2 else "#DDE2E6") for i in range(n)] for j in range(len(L)-1)], capcol="#E8622A")
    m.box(4, 3.2, 13, "#1B2C52", 0, 3.6, 3, .5); m.box(4.1, 1.2, 10, GLASSB, 0, 5.0, 3.4)
    for a in range(4): q = math.pi/4+a*math.pi/2; c, s = math.cos(q), math.sin(q); m.rings([[(c*k+(-s)*t, 14+s*k+c*t, z) for t, z in ((-.3, z0), (.3, z0), (.3, z1), (-.3, z1))] for k, z0, z1 in ((3.0, -16, -28), (10.5, -23, -30))], "#E8622A")
    m.T = [(o, c, q-np.array([0, 3.6, 0])) for o, c, q in m.T]; return m
def ucak_gosteri():
    m = C("ucak_gosteri", "Gösteri uçakları", 1600)
    for x, y, z, c in ((0, 0, 0, "#D2362C"), (-13, 1.4, -11, "#F3F1EC"), (13, 1.4, -11, "#1F6FB8")):
        m.lathe([(-3.4, .16), (-1.2, .55), (1.4, .72), (2.6, .62), (2.9, .30)], c, x, y+1.0, z, 8, "z"); m.box(9.2, .16, 1.5, c, x, y+.72, z+.9); m.box(9.3, .17, .4, "#F2B91E", x, y+.72, z+1.3); m.box(3.2, .12, .9, c, x, y+1.0, z-3.0); m.prism([(z-3.6, y+1.0), (z-2.5, y+1.1), (z-3.1, y+2.4), (z-3.6, y+2.4)], .14, c, "x", x-.07); m.blob(.5, GLASSB, x, y+1.62, z+.5, 0, 1, (.8, .8, 1.7)); m.cyl(.9, .05, "#C9CED4", x, y+1.0, z+2.95, 12, axis="z"); [m.tube([(x+s*.5, y+.7, z+1.5), (x+s*1.0, y+.22, z+1.6)], .06, "#C9CED4", 4) or m.lathe([(-.09, .24), (.09, .24)], "#24262B", x+s*1.05, y+.24, z+1.6, 8, "x") for s in (-1, 1)]
    return m
def gozlem_kulesi():
    m = C("gozlem_kulesi", "Seyir kulesi", 1800); W = "#F3F1EC"; m.lathe([(0, 15), (3, 15), (3, 9), (5, 7.5)], "#B9B6AE", n=12); m.rings([[(k*math.cos(2*math.pi*i/8+t), y, -k*math.sin(2*math.pi*i/8+t)) for i in range(8)] for y, k, t in ((4, 6.4, 0), (30, 4.2, .3), (62, 3.0, .6), (84, 3.6, .9))], ["#D2362C", W, "#D2362C"]); m.lathe([(82, 4), (86, 13), (88, 13.6)], W, n=14); m.lathe([(88, 12.6), (94, 13.2)], GLASSB, n=14); m.lathe([(94, 14.2), (95.4, 14), (99, 5), (100, 1), (122, .2)], [W, "#D2362C", W, W], n=14); return m
def gol_uzak():
    m = C("gol_uzak", "Uzak göl ve kıyısı", 1800); n = 22; r = np.random.RandomState(5); k = [1+r.uniform(-.14, .14) for _ in range(n)]; f = lambda q, y: [(110*q*k[i]*math.cos(2*math.pi*i/n), y, -44*q*k[i]*math.sin(2*math.pi*i/n)) for i in range(n)]
    m.rings([f(1.0, 0), f(.96, 1.6), f(.90, 1.0)], ["#5F8638", "#C9B98A"], capcol="#4C9AB8"); R = m.rnd
    for i in range(18): a = R.uniform(0, 6.28); m.blob(R.uniform(3.4, 5.6), ["#42652C", "#365727", "#4E7431"], 104*math.cos(a), 4, 41*math.sin(a), .12, 1, (1, 1.25, 1))
    for x, z in ((-30, 6), (18, -8), (44, 10)): m.prism([(x-3.4, 1.1), (x+3.4, 1.1), (x+4.4, 2.4), (x-4, 2.4)], 2, "#F3F1EC", "z", z-1); m.prism([(x-.2, 3), (x+3.8, 3), (x-.2, 12)], .14, "#E8622A" if x < 0 else "#F3F1EC", "z", z); m.box(.2, 10.4, .2, "#8E6239", x-.35, 2.2, z)
    return _yere(m)
ALL = [tepe_yesil, tepe_orman, dag_uzak, karsi_tribun, donme_dolap, kasaba, ruzgar_gulleri, zeplin, ucak_gosteri, gozlem_kulesi, gol_uzak]
