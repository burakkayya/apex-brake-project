"""Araba parçaları: sürücü, teker ve donanım (gövde sac.py'de)."""
from cekirdek import *
B, B2, B3 = r("#808080", BOYA), r("#808081", DUZ), r("#808082", DUZ)       # boya yer tutucuları: üretimde aracın renkleriyle değişir
FAR, STOP = r("#FFF6DA", ISIK), r("#D81E1E", ISIK)

# ------------------------------------------------------------------ sürücü ve kokpit (bütün araçlarda aynı ölçü: kafa y = koltuk + .62)
def surucu(m, S, kask="#F2F4F7", kask2="#D8322A", tulum="#1E2128", koltuk=None):
    y, z = S["koltuk"]; m.bilgi["kokpit"] = [y, z]; ct = r(koltuk or "#17191D", MAT); tu = r(tulum, MAT)
    m.prism([(z-.30, y+.02), (z+.10, y-.06), (z+.12, y), (z-.14, y+.06), (z-.30, y+.60), (z-.40, y+.62), (z-.42, y+.05)], .40, ct, "x", -.20, .02); m.prism([(z-.36, y+.55), (z-.27, y+.56), (z-.30, y+.80), (z-.40, y+.80)], .24, ct, "x", -.12, .02)
    m.box(.70, .06, .10, KRB, 0, y+.30, z+.66, .02)
    with m.kemik(K_SURUCU):
        with m.at(0, y+.08, z-.16, rx=-10): m.lathe([(0, .13), (.10, .165), (.30, .19), (.42, .16), (.48, .07)], tu, 0, 0, 0, 10, capcol=tu)
        iki(m, lambda m: (m.tube([(.165, y+.47, z-.20), (.225, y+.33, z-.02), (.155, y+.33, z+.24)], [.062, .052, .040], tu, 7), m.tube([(.10, y+.52, z-.20), (.06, y+.30, z-.035)], .022, r(kask2, MAT), 4)))
        m.box(.14, .05, .26, KRB, 0, y+.52, z-.21, .02)
    with m.kemik(K_KAFA), m.at(0, y+.665, z-.17):
        c, c2, v = r(kask, DUZ), r(kask2, DUZ), r("#0C1016", CAM); n = 16; L = [(-.125, .075), (-.09, .112), (-.03, .135), (.035, .137), (.085, .112), (.118, .066), (.130, .012)]; G = []
        for a in range(n+1): t = 2*math.pi*a/n; G.append([(rr*math.sin(t)*.93, h, rr*math.cos(t)*1.10-(.015 if h < -.05 else 0)) for h, rr in L])
        with m.puruz(60): m.yuzey(G, lambda i, j: v if j in (2, 3) and (i < 3 or i >= n-3) else c2 if j == 4 or (j < 2 and 3 <= i < n-3) else c, ters=False)
        m.prism([(-.06, .118), (.05, .122), (-.13, .155), (-.15, .10)], .05, c2, "x", -.025)
    with m.kemik(K_DIREKSIYON), m.at(0, y+.33, z+.30, rx=24):
        m.tube([(-.15, .02, 0), (-.13, .085, 0), (.13, .085, 0), (.15, .02, 0), (.13, -.075, 0), (-.13, -.075, 0)], .017, SYH, 5, closed=True); m.box(.18, .07, .03, KRB, 0, -.03, .01, .01); m.box(.09, .035, .006, r("#7FE8FF", ISIK), 0, .0, -.012)
        iki(m, lambda m: m.box(.055, .085, .065, r(kask2, MAT), .148, -.03, -.005, .015))

# ------------------------------------------------------------------ kanat
PRF = [(.50, .000), (.42, .050), (.18, .085), (-.15, .080), (-.50, .018), (-.50, .004), (-.10, -.012), (.25, -.030), (.45, -.028)]

# ------------------------------------------------------------------ teker
def teker(m, S, stil="kol", jant="#C9CED6", dudak=None, n=5, dis="yol", kaliper="#D8322A", yazi=None):
    for sx in (1, -1):
        for zc in (S["zf"], S["zr"]): _teker(m, S, sx, zc, stil, jant, dudak, n, dis, kaliper, yazi)
def _teker(m, S, sx, zc, stil, jant, dudak, n, dis, kaliper, yazi):
    R, w, x = S["r"], S["tw"], S["tx"]; rr = R*S.get("jr", .74); o = x+w/2; ad = "wheel_"+("F" if zc > 0 else "R")+("L" if sx > 0 else "R"); L, J, D = r("#1C1D20", LASTIK), r(jant, METAL), dudak if dudak and ":" in dudak else r(dudak or jant, METAL); L2 = r(yazi, LASTIK) if yazi else L
    with m.at(0, R, zc, k=(sx, 1, 1)):
        with m.part(ad):
            d = .012; oy = [] if dis != "yol" else [q for t in (-.20, .20) for q in ((x+w*t-.016, R), (x+w*t, R-d*1.5), (x+w*t+.016, R))]
            pr = [(x-w/2+.015, rr), (x-w/2, rr+(R-rr)*.45), (x-w/2+.018, R-.022), (x-w/2+.055, R)]+oy+[(o-.055, R), (o-.018, R-.022), (o, rr+(R-rr)*.55), (o-.004, rr+(R-rr)*.30), (o-.020, rr+.004)]
            cev = lambda P, n: [[(a, b*math.cos(t), b*math.sin(t)) for a, b in P] for t in np.linspace(0, 2*math.pi, n+1)]; np_ = len(pr)
            with m.puruz(50): m.yuzey(cev(pr, 26), lambda i, j: L2 if j == np_-3 else L, ters=False)
            m.yelpaze([(x-w/2+.015, rr*math.cos(t), rr*math.sin(t)) for t in np.linspace(0, 2*math.pi, 20, endpoint=False)], SYH)
            if dis == "disli":     # arazi dişi
                for i in range(20):
                    a = 2*math.pi*i/20
                    with m.at(rx=math.degrees(a)): m.box(w*.44, .024, R*.17, L, x+w*(.24 if i % 2 else -.24), R-.006, 0, .004); m.box(.02, R*.16, R*.13, L, o-.012, R-R*.17, 0)
            if dis == "civi":
                for i in range(26):
                    a = 2*math.pi*i/26
                    with m.at(rx=math.degrees(a)): m.box(.012, .012, .012, MTL, x+w*((i % 4)-1.5)*.23, R-.002, 0)
            with m.puruz(40): m.yuzey([[(a, b*math.cos(t), b*math.sin(t)) for a, b in ((o-.022, rr+.004), (o+.004, rr-.004), (o+.002, rr-.022), (o-.035, rr-.030), (o-w*.80, rr-.040))] for t in np.linspace(0, 2*math.pi, 29)], lambda i, j: D if j < 3 else r(shade(jant, .45), MAT), ters=False)
            dx = o-w*.52; rd = rr*.80; m.yuzey([[(a, b*math.cos(t), b*math.sin(t)) for a, b in ((dx-.03, rd), (dx, rd), (dx, rd*.52))] for t in np.linspace(0, 2*math.pi, 29)], r("#8E949C", DISK), ters=False)       # fren diski
            for i in range(10):
                a = 2*math.pi*i/10; t = a+.32; p = lambda rad, an, q: (dx+.002, rad*math.cos(an+q), rad*math.sin(an+q)); m.add([p(rd*.60, a, -.02), p(rd*.60, a, .02), p(rd*.95, t, .018), p(rd*.95, t, -.018)], [(0, 1, 2, 3)], r("#1A1B1E", DISK))
            m.lathe([(dx-.01, rd*.54), (dx+.035, rd*.50), (dx+.045, rd*.30)], [KOYU, KOYU], 0, 0, 0, 14, "x", capcol=KOYU); jantlar(m, stil, n, o, rr, J, D, w, jant)
        # kaliper gövdede durur (dönmez)
        A = [math.radians(a) for a in (-34, -17, 0, 17, 34)]; k = 1 if zc < 0 else -1; g = [[(dx+a, b*math.sin(t), k*b*math.cos(t)) for a, b in ((-.035, rd*.62), (.040, rd*.62), (.050, rd*.80), (.040, rd*1.04), (-.035, rd*1.04))] for t in A]; kc = r(kaliper, DUZ); m.yuzey(g, kc, ters=k > 0, kapak=(kc, kc))
def jantlar(m, stil, n, o, rr, J, D, w, jant):
    ic = r(shade(jant, .55), METAL); p = lambda x, rad, a: (x, rad*math.cos(a), rad*math.sin(a))
    def kol(a, w0, w1, x0, x1, r0, r1, t=.028, c=J, kay=0.):
        q = [p(x0, r0, a-w0), p(x0, r0, a+w0), p(x1, r1, a+kay+w1), p(x1, r1, a+kay-w1)]; m.rings([[(x-t, y, z) for x, y, z in q], q], ic, capcol=c)
    g = o-w*.30
    if stil == "kol":        # içbükey kollar
        for i in range(n): a = 2*math.pi*i/n; kol(a, .34, .075, g, o-.012, rr*.20, rr*.965)
    elif stil == "y":
        for i in range(n):
            a = 2*math.pi*i/n; kol(a, .30, .10, g, o-w*.16, rr*.20, rr*.58)
            for s in (-1, 1): kol(a+s*.03, .055, .040, o-w*.165, o-.010, rr*.54, rr*.965, .022, J, s*.21)
    elif stil == "ince":
        for i in range(n): a = 2*math.pi*i/n; kol(a, .13, .034, g, o-.010, rr*.20, rr*.965, .02)
    elif stil == "turbo":      # hava çeken kanatçıklı jant
        for i in range(n): a = 2*math.pi*i/n; q = [p(o-.020, rr*.42, a-.10), p(o-.052, rr*.42, a+.13), p(o-.040, rr*.93, a+.30), p(o-.004, rr*.93, a+.12)]; m.rings([[(x-.008, y, z) for x, y, z in q], q], ic, capcol=J)
        m.lathe([(o-.055, rr*.46), (o-.022, rr*.46), (o-.012, rr*.36)], [J, J], 0, 0, 0, 20, "x", capcol=J)
    elif stil == "disk":       # kapalı aero disk, n yarıklı
        T_ = np.linspace(0, 2*math.pi, n*6+1)
        m.yuzey([[p(o-.030, rr*.16, t), p(o-.012, rr*.40, t), p(o-.004, rr*.60, t), p(o-.004, rr*.86, t), p(o-.010, rr*.97, t)] for t in T_], lambda i, j: None if j == 2 and i % 6 in (1, 2) else (D if j == 3 else J))
    elif stil == "delik":        # beadlock: delikli tabla, cıvatalı halka
        T_ = np.linspace(0, 2*math.pi, n*4+1); m.yuzey([[p(o-w*.22, rr*.18, t), p(o-w*.20, rr*.46, t), p(o-w*.18, rr*.74, t), p(o-.02, rr*.88, t), p(o+.006, rr*.90, t), p(o+.006, rr*1.0, t)] for t in T_], lambda i, j: None if j == 1 and i % 4 in (0, 1) else (D if j >= 3 else J))
        for i in range(16): m.box(.014, .020, .020, MTL, o+.008, rr*.95*math.cos(2*math.pi*i/16)-.01, rr*.95*math.sin(2*math.pi*i/16))
    elif stil == "ag":        # uzay: örgü teker
        for i in range(n):
            a = 2*math.pi*i/n
            for s in (-1, 1): kol(a, .035, .022, g+.02, o-.012, rr*.22, rr*.965, .014, J, s*.55)
    elif stil == "bicak":     # üç geniş bıçak
        for i in range(n): a = 2*math.pi*i/n; kol(a, .42, .22, g, o-.012, rr*.20, rr*.965, .03, J, .32)
    m.lathe([(g-.03, rr*.25), (g+.008, rr*.235), (g+.020, rr*.16)], [J, J], 0, 0, 0, 14, "x", capcol=J); m.lathe([(g+.018, rr*.115), (g+.050, rr*.105)], [D], 0, 0, 0, 6, "x", capcol=D)

# ------------------------------------------------------------------ türlere kimlik veren parçalar
def kepce(m, y, z, w=.34, h=.13, l=.62, col=B, agiz=SYH, geri=.0):
    """Tavan ya da kaput hava kepçesi."""
    X = np.linspace(-1, 1, 9); G = []
    for t in np.linspace(0, 1, 7): hh = h*(1-t**1.8*(1-geri)); ww = w/2*(1-.35*t); G.append([(x*ww, y-.03+(hh+.03)*(1-abs(x)**3.2), z-l*t) for x in X[::-1]])
    m.yuzey(G, col, ters=False); m.prism([(x*w*.46, y-.02+(h-.004)*(1-abs(x)**3.2)) for x in X], .012, agiz, "z", z-.05); m.yuzey([[(x*w/2, y-.03+(h+.03)*(1-abs(x)**3.2), z) for x in X[::-1]], [(x*w*.45, y-.03+(h+.006)*(1-abs(x)**3.2), z-.045) for x in X[::-1]]], KRB, ters=True)
def lambalar(m, P, r_=.085, kasa=KRB, halka=MTL, sari=False):
    """Yuvarlak ek farlar: P = [(x, y, z)]."""
    for x, y, z in P:
        m.lathe([(-.09, r_*.55), (-.02, r_*1.06), (.02, r_*1.08), (.026, r_*.90), (.012, r_*.86)], [kasa, kasa, halka, halka], x, y, z, 14, "z", capcol=SYH)
        with m.part("lamp_head"): m.lathe([(.010, r_*.84), (.020, r_*.60)], [FAR], x, y, z, 14, "z", capcol=FAR)
def yedek(m, x, y, z, R=.40, w=.26, rx=0, ry=0, rz=0, jant="#C9CED6"):
    """Gövdede taşınan yedek teker (yatık)."""
    L, J = r("#1C1D20", LASTIK), r(jant, METAL)
    with m.at(x, y, z, rx, ry, rz):
        with m.puruz(50): m.lathe([(-w/2+.01, R*.70), (-w/2, R*.86), (-w/2+.05, R), (w/2-.05, R), (w/2, R*.86), (w/2-.01, R*.70), (w/2-.05, R*.66)], [L, L, L, L, L, J], 0, 0, 0, 22, "y", capcol=J)
        m.lathe([(w/2-.06, R*.22), (w/2-.01, R*.18)], [J], 0, 0, 0, 10, "y", capcol=KOYU); [m.box(R*.10, .016, R*.46, KOYU, R*.42*math.sin(a), w/2-.056, R*.42*math.cos(a)) if False else m.tube([(R*.20*math.sin(a), w/2-.045, R*.20*math.cos(a)), (R*.64*math.sin(a), w/2-.04, R*.64*math.cos(a))], .022, J, 5) for a in [2*math.pi*i/7 for i in range(7)]]
def paclik(m, S, col=B2, ar=.40, h=.26, arka=True):
    """Çamurluk paçası: koyu lastik levha, altında ince renkli şerit."""
    iki(m, lambda m: [(m.box(S["tw"]*.98, h, .014, SYH, S["tx"], .06, z-S["r"]-.085), m.box(S["tw"]*.90, h*.13, .018, col, S["tx"], .06+h*.12, z-S["r"]-.085)) for z in ((S["zf"], S["zr"]) if arka else (S["zf"],))])
def motor(m, y, z, n=4, boy=.62, w=.30, kapak=r("#C8352A", DUZ), boynuz=True, h=.16):
    """Açıkta duran V motor: iki sıra kapak, hava boynuzları."""
    m.box(w*.9, .20, boy, KOYU, 0, y-.10, z, .02)
    def f(m):
        with m.at(w*.42, y+.03, z, rz=-38): m.box(w*.42, .10, boy*.94, kapak, 0, 0, 0, .025); [m.box(w*.44, .012, .03, MTL, 0, .10, boy*(-.36+.24*i)) for i in range(4)]
        [m.tube([(w*.55, y-.02, z+boy*(-.36+.72*i/(n-1))), (w*.86, y-.08, z+boy*(-.36+.72*i/(n-1))-.03), (w*.92, y-.20, z+boy*(-.36+.72*i/(n-1))-.09)], .026, r("#9A7B56", METAL), 7) for i in range(n)]
        if boynuz: [m.lathe([(0, .026), (h*.6, .030), (h, .050), (h+.006, .044), (h*.8, .026)], [MTL, MTL, MTL, SYH], w*.17, y+.09, z+boy*(-.36+.72*i/(n-1)), 11, "y", capcol=SYH) for i in range(n)]
    iki(m, f)
def telsiz(m, x, y, z, h=.42, egim=.18): m.lathe([(0, .022), (.03, .014)], [SYH], x, y, z, 8, "y", capcol=SYH); m.tube([(x, y, z), (x, y+h*.5, z-egim*.35*h/.42), (x, y+h, z-egim*h/.42)], [.007, .005, .003], SYH, 4)
def cekme(m, x, y, z, col=r("#E8321E", DUZ)): m.tube([(x, y, z-.03*(1 if z > 0 else -1)), (x, y, z+.05*(1 if z > 0 else -1)), (x, y+.075, z+.05*(1 if z > 0 else -1)), (x, y+.075, z-.03*(1 if z > 0 else -1))], .012, col, 5)
def ayna(m, S, z, x, y, col=KRB):
    """İnce kollu kamera ayna."""
    iki(m, lambda m: (m.tube([(x-.16, y-.05, z-.02), (x, y, z)], .012, KRB, 5), m.prism([(z+.09, y-.025), (z+.02, y+.05), (z-.08, y+.045), (z-.09, y-.035)], .055, col, "x", x-.01, .010)))
