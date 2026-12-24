"""Şehir'in ufku: kıyı dağları, eğik askılı köprü, yolcu gemisi, balonlar, deniz kemeri, martı. Uzaktan görülür; her bölümün manzarası bunlardan kurulur (studio/manzara.js)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cevre import *
C = lambda k, t, lim=4000: M(k, t, "manzara", "solid", lim)
def _noise(seed):
    r = np.random.RandomState(seed); G = r.rand(64, 64)
    def f(x, y):
        i, j = int(math.floor(x)), int(math.floor(y)); u, v = x-i, y-j; u, v = u*u*(3-2*u), v*v*(3-2*v); g = lambda a, b: G[a % 64, b % 64]
        return (g(i, j)*(1-u)+g(i+1, j)*u)*(1-v)+(g(i, j+1)*(1-u)+g(i+1, j+1)*u)*v
    return f
def _dag(key, title, seed, w, d, h, tepe, nx=66, nz=36, kaya=.74):
    """Sırtlı dağ kütlesi: eteği orman, dik yüzü ve tepesi kaya. tepe = [(x, z, yükseklik, yarıçap)] oranla."""
    m = C(key, title, 5200); f = _noise(seed); r = np.random.RandomState(seed+1); V = []
    for j in range(nz+1):
        for i in range(nx+1):
            u, v = i/nx, j/nz; ic = 0 < i < nx and 0 < j < nz
            if ic: u += r.uniform(-.34, .34)/nx; v += r.uniform(-.34, .34)/nz
            y = 0
            if ic:
                for a, b, q, s in tepe: e = math.hypot((u-a)/s*1.0, (v-b)/s*(d/w)*1.25); y = max(y, q*max(0, 1-e)**1.12)
                rg = 1-abs(2*f(u*6.5+3, v*5+9)-1); r2 = 1-abs(2*f(u*14+7, v*11+2)-1); r3 = f(u*31+5, v*24+8); w0 = min(1, min(u, 1-u, v, 1-v)/.17); w0 = w0*w0*(3-2*w0); y = h*y*(.50+.44*rg+.26*r2+.10*r3)*w0
            V.append(((u-.5)*w, y, (v-.5)*d))
    F, K = [], []; N = nx+1
    for j in range(nz):
        for i in range(nx):
            a, b, c, e = j*N+i, j*N+i+1, (j+1)*N+i, (j+1)*N+i+1
            for t in (((a, c, b), (b, c, e)) if (i+j) % 2 else ((a, c, e), (a, e, b))):
                q = [np.array(V[k]) for k in t]; n = np.cross(q[1]-q[0], q[2]-q[0]); n = n/(np.linalg.norm(n)+1e-9); y = sum(p[1] for p in q)/3/h; k = y*.75+(1-abs(n[1]))*.75*min(1, y/.30)+r.uniform(-.07, .07)
                F.append(t); K.append(("#24401F", "#2C4B23", "#365727", "#42652C")[int(r.randint(4))] if k < kaya else ("#75705F", "#857D69", "#686758")[int(r.randint(3))] if k < kaya+.30 else ("#A39A86", "#958D7B", "#B3AA96")[int(r.randint(3))])
    B = [i for i in range(nx)]+[j*N+nx for j in range(nz)]+[nz*N+i for i in range(nx, 0, -1)]+[j*N for j in range(nz, 0, -1)]; o = len(V); V.append((0, 0, 0))
    for k in range(len(B)): F.append((o, B[k], B[(k+1) % len(B)])); K.append("#2C4B23")
    m.add(V, F, K); return m
def dag_sirt(): return _dag("dag_sirt", "Kıyı sıradağı", 4, 620, 260, 190, [(.22, .5, .72, .34), (.45, .48, 1.0, .36), (.68, .52, .80, .34), (.84, .5, .46, .24)])
def dag_zirve(): return _dag("dag_zirve", "Sivri zirve", 11, 360, 300, 260, [(.5, .5, 1.0, .52), (.30, .56, .50, .34), (.70, .44, .58, .34)], 46, 40, .66)
def dag_masa(): return _dag("dag_masa", "Denize inen yamaç", 23, 460, 240, 140, [(.36, .5, 1.0, .44), (.62, .48, .86, .42), (.80, .52, .42, .28)], 58, 34, .80)
def _sutun(m, cx, cz, R, H, seed, n=14):
    """Katmanlı deniz kayası: açıya bağlı sırtlar, basamaklı kat kat gövde, çimli tepe."""
    r = np.random.RandomState(seed); sirt = [1+.20*math.sin(i*2.7+seed)+r.uniform(-.12, .12) for i in range(n)]; L = [(0, 1.12), (.06, 1.18), (.16, 1.0), (.19, 1.06), (.36, .92), (.39, .98), (.56, .84), (.59, .92), (.76, .80), (.79, .88), (.93, .76), (.985, .62), (1.0, .30)]; T = []
    for t, k in L:
        q = [max(.05, R*k*(1+(g-1)*(1.15-t*.5))*(1+r.uniform(-.05, .05))) for g in sirt]
        T.append([(cx+math.cos(2*math.pi*(i+.5)/n)*q[i], H*t+(r.uniform(-.018, .018)*H if 0 < t < .9 else 0), cz-math.sin(2*math.pi*(i+.5)/n)*q[i]) for i in range(n)])
    c = ["#6E6350", "#8C7C62", "#A3906F", "#857459", "#B09C79", "#8C7C62", "#A8946F", "#7E6E55", "#B09C79", "#94825F", "#42652C", "#4E7431"]; m.rings(T, c, capcol="#4E7431")
    for i in range(6): a = r.uniform(0, 6.28); d = R*r.uniform(.1, .42); m.blob(R*r.uniform(.13, .22), ["#5B8036", "#42652C", "#2C4B23"], cx+math.cos(a)*d, H*1.0, cz+math.sin(a)*d, sub=1)
def kaya_kule():
    m = C("kaya_kule", "Denizden yükselen kayalar", 1900); _sutun(m, 0, 0, 13, 58, 3); _sutun(m, 25, -9, 8.5, 34, 8); _sutun(m, -21, 8, 6.4, 22, 15, 11); return m
def kopru_askili():
    """Eğik askılı köprü: iki A biçimli ayak, yelpaze kablolar, ince tabliye. x boyunca 420 m."""
    m = C("kopru_askili", "Eğik askılı köprü", 5200); L = 420; W = "#F2EEE4"; W2 = "#D8D2C4"
    m.prism([(-9, 24.2), (9, 24.2), (11, 26.4), (-11, 26.4)], L, W2, "x", -L/2); m.box(L, .25, 18, "#3F434B", 0, 26.4, 0); [m.box(L, 1.1, .5, W, 0, 26.4, z) for z in (-10.4, 10.4)]
    for s in (-1, 1):
        x = s*105
        for z in (-1, 1): m.rings([[(x+a*k, y, z*c+b*k) for a, b in ((-2.6, 2.0), (2.6, 2.0), (2.6, -2.0), (-2.6, -2.0))] for y, c, k in ((0, 13.5, 1.25), (26, 13.2, 1.0), (92, 2.3, .8), (118, 2.0, .62))], W)
        m.box(4.4, 3, 26, W, x, 21.2, 0); m.box(3.2, 24, 4.6, W, x, 92, 0); m.box(15, 5, 34, W2, x, 0, 0, .6)
        for i in range(11):
            for e in (-1, 1):
                for z in (-1, 1): m.tube([(x+e*(12+i*8.6), 27.2, z*9.6), (x+e*.8, 84+i*3.0, z*1.6)], .22, W, 4)
    for x in (-190, 0, 190):
        if x: [m.box(5, 24.4, 3.4, W2, x, 0, z) for z in (-6, 6)]
    return m
def gemi_yolcu():
    m = C("gemi_yolcu", "Yolcu gemisi", 3600); W = "#F5F3EC"; N = "#20345C"; G = "#24476E"
    def kat(L0, L1, w): return [(L0, w*.42), (L0, -w*.42), (L0+4, -w*.5), (L1-26, -w*.5), (L1-9, -w*.3), (L1, 0), (L1-9, w*.3), (L1-26, w*.5), (L0+4, w*.5)]
    m.prism([(x*.97, z*.86) for x, z in kat(-62, 66, 20)], 3, "#A8322A", "y", 0); m.prism(kat(-62, 68, 20), 6, N, "y", 3, 0); m.prism(kat(-62, 69, 20.6), 3.4, W, "y", 9, .3); y = 12.4
    for i, (a, b, w) in enumerate(((-57, 52, 19), (-55, 48, 18.6), (-53, 45, 18.2), (-50, 41, 17.6), (-46, 36, 16.8))):
        m.prism(kat(a, b, w), 2.9, W, "y", y); m.prism(kat(a-1, b+1.4, w+1.2), .3, W, "y", y+2.9)
        for z in (-1, 1): m.box(b-a-34, 1.3, .3, G, (a+b)/2-11, y+.8, z*w*.5); [m.box(.5, 2.4, .5, W, a+8+q*((b-a-36)/9), y+.2, z*(w*.5+.35)) for q in range(10)]
        y += 3.2
    m.box(10, 3.2, 21, W, 30, y, 0, .4); m.box(.4, 1.5, 19, G, 35, y+1, 0); m.box(16, .4, 9, "#3FA7B8", 0, y, 0); m.prism([(-34, y), (-22, y), (-25, y+9), (-35, y+9)], 7, "#D8402E", "z", -3.5, .3); m.prism([(-35, y+9), (-25, y+9), (-25.4, y+10.6), (-35.2, y+10.6)], 7, N, "z", -3.5); m.tube([(27, y+3, 0), (27, y+12, 0)], .3, W, 5)
    for x in range(-34, 26, 10): [m.box(7.4, 1.8, 2, "#EF8A1F", x, 13.2, z*10.4, .4) for z in (-1, 1)]
    return m
def _balon(key, title, A, B):
    m = C(key, title, 900); n = 16; L = [(5.6, .9), (7.0, 2.3), (9.4, 4.3), (12.4, 5.9), (15.6, 6.3), (18.4, 5.5), (20.6, 3.5), (21.8, 1.2), (22, .05)]
    m.rings([[(max(r, .01)*math.cos(2*math.pi*(i+.5)/n), y, -max(r, .01)*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)] for y, r in L], [[(A if (i//2) % 2 else B) if j not in (3,) else "#FFF6E4" for i in range(n)] for j in range(len(L)-1)], capcol=A)
    m.box(1.9, 1.5, 1.9, "#8A5A34", 0, 0, 0, .15); m.box(2.1, .2, 2.1, "#5E3B22", 0, 1.45, 0); [m.tube([(x*.85, 1.5, z*.85), (x*.55, 5.7, z*.55)], .05, "#5E3B22", 4) for x in (-1, 1) for z in (-1, 1)]; return m
def balon_kirmizi(): return _balon("balon_kirmizi", "Kırmızı balon", "#D7322A", "#F4B324")
def balon_mavi(): return _balon("balon_mavi", "Mavi balon", "#1F5FB4", "#F1EDE2")
def deniz_kemeri():
    m = C("deniz_kemeri", "Deniz kemeri", 700); r = m.rnd; P = [(-23, -3), (-22, 9), (-17, 19), (-6, 25.5), (6, 26), (16, 21), (22, 11), (24, -3)]; S = [8, 7.2, 6.6, 6, 6, 6.8, 8.4, 10]
    m.tube([(x, y+3, 0) for x, y in P], S, "#A6957A", 8); m.T = [(o, ("#66823E" if q[:, 1].min() > 28.4 else ("#8A7A62", "#9A8769", "#B3A184")[r.randrange(3)]), np.c_[q[:, 0]*1.0, np.maximum(q[:, 1], 0), q[:, 2]*.95]) for o, c, q in m.T]; m.T = [t for t in m.T if np.linalg.norm(np.cross(t[2][1]-t[2][0], t[2][2]-t[2][0])) > 1e-6]; return m
def marti():
    m = C("marti", "Martı", 200); W = "#F7F6F1"; m.lathe([(-.42, .02), (-.2, .10), (.12, .12), (.34, .07), (.40, .055), (.52, .01)], W, 0, .12, 0, 6, "z"); m.add([(-.02, .12, -.40), (.02, .12, -.40), (.12, .12, -.62), (-.12, .12, -.62), (0, .16, -.40)], [(0, 1, 2, 3), (0, 3, 4), (3, 2, 4), (2, 1, 4), (1, 0, 4)], "#D9DAD6")
    for s, k in ((1, "sol"), (-1, "sag")):
        with m.part(f"kanat_{k}"):
            q = [(s*.06, .16, .18), (s*.62, .26, .20), (s*1.22, .20, -.06), (s*.60, .24, -.10), (s*.06, .15, -.12)]; o = [(x, y-.03, z) for x, y, z in q]; V = q+o; n = 5; F = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]; F = F if s < 0 else [f[::-1] for f in F]; m.add(V, F, [W, "#C9CCCB"]+["#3B3E45" if i in (1, 2) else W for i in range(n)])
        m.move(f"kanat_{k}", "swing", (s*.06, .15, 0), (0, 0, 1), s*24, 1.5)
    return m
ALL = [dag_sirt, dag_zirve, dag_masa, kaya_kule, kopru_askili, gemi_yolcu, balon_kirmizi, balon_mavi, deniz_kemeri, marti]
