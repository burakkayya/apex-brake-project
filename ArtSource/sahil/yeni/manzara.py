"""Sahilin ufku: sivri yeşil adalar, fenerli burun, yelken yarışı, deniz kemeri, koy kasabası, yolcu gemisi, eğlence iskelesi, dev dalga, balina kuyruğu, tropik ada."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from deniz import *
from kis import yere
C = lambda k, t, lim=6000: M(k, t, "manzara", "solid", lim)
YES, KAYA_ = ["#4F8A3A", "#3F7530", "#62A046", "#6FAE4C"], ["#B9A98C", "#A08F74", "#CDBE9E"]
def upalm(m, x, y, z, h=12):   # uzak palmiye
    m.tube([(x, y, z), (x+h*.10, y+h*.55, z), (x+h*.28, y+h, z)], [.5, .4, .3], "#A07A50", 5); n = 7
    for i in range(n): a = 2*math.pi*i/n+x; c, s = math.cos(a)*h*.36, math.sin(a)*h*.36; o = (x+h*.28, y+h, z); w = h*.07; p = (o[0]+c*.55, o[1]+h*.08, o[2]+s*.55); e = (o[0]+c, o[1]-h*.12, o[2]+s); sx, sz = -math.sin(a)*w, math.cos(a)*w; T = [o, (p[0]+sx, p[1]-.3, p[2]+sz), e, (p[0]-sx, p[1]-.3, p[2]-sz)]; [m.rings([[(q[0], q[1]-.25, q[2]) for q in t], t], YES[i % 3]) for t in ([o, T[1], p], [p, T[1], e], [o, p, T[3]], [p, e, T[3]])] 
def kopuk(m, x, z, r, n=9, k=.7): [m.blob(r*.16, KOPUK, x+math.cos(a)*r, .2, z+math.sin(a)*r*k, .15, 0, (1.5, .35, 1)) for a in [2*math.pi*i/n+.2 for i in range(n)]]
def dag_ada(): return dag("dag_ada", "Yeşil sıradağ", 57, 640, 240, 150, [(.16, .5, .6, .26), (.36, .5, 1.0, .30), (.58, .5, .72, .28), (.80, .5, .86, .28)], 60, 28, .85)
def sivri_adalar():
    """Denizden dik yükselen sivri yeşil dağlar."""
    m = C("sivri_adalar", "Sivri yeşil adalar", 8500); P = ((-20, -30, 74, 180), (62, -20, 58, 128), (-104, -14, 62, 118), (128, 4, 40, 74), (-168, 6, 40, 66)); g = lambda x, z: max(h*max(0, 1-math.hypot(x-cx, (z-cz)*1.1)/r)**1.35*(1+.10*math.sin(math.atan2(z-cz, x-cx)*7+cx)) for cx, cz, r, h in P)
    arazi(m, g, 440, 200, 58, 26, lambda y, s, x, z, R: R.choice(KAYA_ if s > .80 and R.random() < .62 else YES), .28); R = m.rnd
    [m.blob(1, KUMR, x, .1, z, .08, 1, (a, 1.4, b), flat=0) for x, z, a, b in ((-20, 34, 52, 16), (92, 30, 34, 12), (-120, 34, 38, 12))]; [upalm(m, R.uniform(-60, 20) if i < 9 else R.uniform(74, 110) if i < 14 else R.uniform(-140, -96), 1.0, R.uniform(30, 42), R.uniform(11, 17)) for i in range(19)]; return m
def fener_burnu():
    """Kayalık burunda çizgili deniz feneri."""
    m = C("fener_burnu", "Fenerli burun", 6500); katman(m, 46, 36, 36, 0, 0, 0, 16, 5, KAYA_, .82, etek=.35, jit=.14, ust="#6FAE4C"); katman(m, 24, 20, 20, 52, 8, 0, 12, 4, KAYA_, .8, etek=.4, jit=.15, ust="#62A046"); katman(m, 17, 15, 12, -52, 14, 0, 11, 3, KAYA_, .8, etek=.4, jit=.15, ust="#62A046")
    y = 35.5; r = lambda t: 8.6-3.4*t; n = 7; H = 62; m.lathe([(y, 11), (y+3, 10.4)], "#D9CDB4", -4, 0, 0, 18); [m.lathe([(y+3+H*i/n, r(i/n)), (y+3+H*(i+1)/n, r((i+1)/n))], ["#E2452F", WHITE][i % 2], -4, 0, 0, 18) for i in range(n)]; T = y+3+H; m.lathe([(T, 5.2), (T+1, 7.6), (T+2, 7.6)], WHITE, -4, 0, 0, 18); m.lathe([(T+2, 3.8), (T+9, 3.8)], "#FFE08A", -4, 0, 0, 12); m.lathe([(T+9, 5.4), (T+10, 5.4), (T+15, .3)], "#E2452F", -4, 0, 0, 12); [m.tube([(-4+7.2*math.cos(a), T+2, 7.2*math.sin(a)), (-4+7.2*math.cos(a), T+5, 7.2*math.sin(a))], .15, DARK, 4) for a in [2*math.pi*i/14 for i in range(14)]]; m.tube([(-4+7.2*math.cos(a), T+5, 7.2*math.sin(a)) for a in [2*math.pi*i/14 for i in range(14)]], .18, DARK, 4, closed=True); [m.box(2, 3, 1, "#33485A", -4, y+12+16*i, r((9+16*i)/H)-.4) for i in range(3)]
    with m.at(20, y-.4, 6): m.box(16, 8, 11, WHITE, 0, 0, 0, .2); m.prism([(-6.6, 7.8), (6.6, 7.8), (0, 13.5)], 18, "#C8553A", "x", -9); [m.box(2.4, 3, .4, "#33485A", q, 3, 5.5) for q in (-4.5, 0, 4.5)]
    R = m.rnd; [m.blob(R.uniform(2.4, 4.2), YES, R.uniform(-32, 34), y+.6, R.uniform(-20, 24), .16, 1, (1.1, .8, 1)) for _ in range(12)]; [dkaya(m, R.uniform(4, 8), x, z) for x, z in ((-78, 22), (84, 18), (30, 40), (-24, 44), (4, 50))]; kopuk(m, 0, 6, 74, 18, .72); return m
def yelken_yarisi():
    """Şamandırayı dönen yelkenli filosu."""
    m = C("yelken_yarisi", "Yelken yarışı", 5500)
    for x, z, s, a, c in ((-64, -8, 1.0, MERCAN, 8), (-34, 14, 1.25, SARI, -4), (-6, -14, 1.1, LACI, 6), (26, 8, 1.4, TURKU, -6), (58, -12, 1.0, WHITE, 5), (84, 12, 1.15, MERCAN, -8)):
        with m.at(x, 0, z, ry=74, rx=0, rz=c, k=s): tekne(m, 26, 6, 3.4, WHITE, IS, a, 0, -.4, 0, .66); yelken(m, 38, 13, "#FBF8F0", 2.4, 2, 0, a); [m.blob(1.6, KOPUK, q, .3, zz, .15, 0, (1.2, .5, 1.6)) for q, zz in ((-2.4, 11), (2.4, 11), (0, -15))]
    [m.lathe([(0, 2.6), (6, 2.2), (9, .2)], "#F08A1C", x, 0, 30, 10) for x in (-46, 44)]; return m
SARI = "#F2C35A"
def deniz_kemeri():
    m = C("deniz_kemeri", "Deniz kemeri", 6500); K = ["#C9B48C", "#BFA97F", "#D3BF98", "#B8A276"]; kemer(m, 92, 78, 30, 34, K, n=16, kalin=1.55); katman(m, 24, 21, 68, 74, -6, 0, 14, 7, K, .72, etek=.5, jit=.16, ust="#62A046"); katman(m, 12, 11, 46, -86, 8, 0, 12, 6, K, .66, etek=.6, jit=.16, ust="#62A046"); katman(m, 8, 7, 24, -108, 16, 0, 10, 4, K, .7, etek=.6, jit=.16, ust="#62A046"); R = m.rnd; [m.blob(R.uniform(5, 9), YES, x, 76-abs(x)*.12, R.uniform(-6, 6), .14, 1, (1.3, .42, 1.1)) for x in (-22, -8, 6, 20)]; [dkaya(m, r, x, z, cols=K[:3]) for r, x, z in ((7, -30, 22), (6, 34, 24), (5, 6, 30), (6, 104, 12))]; [kopuk(m, x, z, r, 9) for x, z, r in ((-48, 4, 26), (48, 4, 26), (76, -2, 36), (-86, 10, 20))]; return m
def koy_kasabasi():
    """Yamaca dizilmiş renkli kasaba ve küçük marina."""
    m = C("koy_kasabasi", "Renkli koy kasabası", 12000); R = m.rnd; f = lambda x, z: max(0, 1-(abs(x)/150)**5)*max(0, 1-(abs(z+20)/82)**6)*(3+78*max(0, (30-z)/92)**1.05*(1-.25*(x/150)**2)+8*math.sin(x*.05)); arazi(m, f, 310, 170, 36, 20, lambda y, s, x, z, R: R.choice(KAYA_ if y < 5 else YES), .22, 0, -20)
    col = ["#F2A08C", "#F2C35A", "#F6F0E0", "#8FCFBE", "#E9826A", "#F6DCC0", "#A9CBE0"]; roof = ["#C8553A", "#B84A34", "#D8694A"]
    for j in range(6):
        for i in range(13):
            x = -118+19.6*i+R.uniform(-3, 3)+(9 if j % 2 else 0); z = 34-13.5*j+R.uniform(-1.5, 1.5)
            if abs(x) > 128-6*j or R.random() < .12: continue
            y = max(1, f(x, z)-3); w, d, h = R.uniform(10, 14), 10, R.uniform(12, 19); c = R.choice(col); m.box(w, h, d, c, x, y, z); m.prism([(z-d*.6, y+h), (z+d*.6, y+h), (z, y+h+4)], w+1.4, R.choice(roof), "x", x-w/2-.7); [m.box(1.7, 2.4, .3, "#46616E", x+q*w*.25, y+h-4.6-5*k, z+d/2) for q in (-1, 1) for k in range(2)]
    y = f(24, -34)-2; m.box(12, 44, 12, "#F6F0E0", 24, y, -34); m.box(14, 1.6, 14, "#D9CDB4", 24, y+34, -34); m.box(4, 6, 13, "#46616E", 24, y+36, -34); m.lathe([(y+44, 7.4), (y+49, 5.6), (y+53, .3)], TURKU, 24, 0, -34, 8); m.box(270, 3, 12, "#D9CDB4", 0, 0, 50, .3)
    for x, a in ((-90, MERCAN), (-62, LACI), (-30, SARI), (8, TURKU), (40, MERCAN), (76, LACI)):
        with m.at(x, 0, 66, ry=R.uniform(-14, 14)): tekne(m, 13, 4, 2.4, WHITE, IS, a, 0, -.3); m.cyl(.2, 15, WHITE, 0, 2, 0, 5); m.tube([(0, 16, 0), (0, 2.6, 6)], .10, WHITE, 3)
    [upalm(m, x, 2.4, 50, R.uniform(10, 14)) for x in (-112, -76, -44, -8, 26, 60, 98)]; return m
def yolcu_gemisi():
    m = C("yolcu_gemisi", "Beyaz yolcu gemisi", 6000); L = 190; m.rings([[(L*t, 0, -10*a), (L*t, 0, 10*a), (L*t+d, 16+q, 13*b), (L*t+d, 16+q, -13*b)] for t, a, b, d, q in ((-.5, .55, .85, -3, 1), (-.4, .95, 1, 0, 0), (.25, .9, 1, 0, 0), (.40, .5, .75, 3, 1.5), (.5, .04, .06, 9, 4))], [["#DDE3E8", LACI, "#EDE6D6", LACI]]*4, capcol=LACI)
    for k, (x0, x1, w) in enumerate(((-82, 66, 12), (-80, 62, 11.4), (-78, 58, 10.8), (-72, 54, 10.2), (-66, 50, 9.6))): y = 16+4.6*k; m.box(x1-x0, 4.6, 2*w, WHITE, (x0+x1)/2, y, 0, .3); [m.box((x1-x0)/19*.62, 2.0, .5, "#3E6F8A", x0+(x1-x0)*(i+.7)/19.4, y+1.4, w) for i in range(18)]; k in (1, 2) and [m.box(4.6, 2.2, 3, "#F08A1C", -58+17*i, y+.6, w+1.4, .4) for i in range(7) if k == 1]
    m.box(26, 6, 22, WHITE, 40, 39, 0, .5); m.box(26.4, 2.4, 22.4, "#33485A", 40.4, 41.4, 0); [m.prism([(x-6, 39), (x+6, 39), (x+2, 53), (x-8, 53)], 9, MERCAN, "z", -4.5, .4) or m.box(9, 2, 9.4, WHITE, x-2.6, 48, 0) for x in (-34, -8)]; m.cyl(.5, 14, WHITE, 34, 45, 0, 6); m.prism([(-64, 39.2), (-46, 39.2), (-46, 39.5), (-64, 39.5)], 14, DENIZ, "z", -7); [m.blob(5, KOPUK, 100+4*i, .4, s*(4+4*i), .15, 0, (1.7, .5, 1)) for i in (-1, -2, -3) for s in (-1, 1)]; return m
def eglence_iskelesi():
    """Denize uzanan ışıklı eğlence iskelesi: dönme dolap, hız treni, kuleler."""
    m = C("eglence_iskelesi", "Eğlence iskelesi", 13000); m.box(230, 3, 44, "#C99C68", 0, 12, 0); m.box(231, 1.2, 45, WHITE, 0, 15, 0); [m.cyl(1.0, 12, KAZIK, x, 0, z, 6) for x in range(-108, 112, 18) for z in (-17, 17)]; [m.tube([(x, 2, 17), (x+18, 11, 17)], .4, KAZIK, 4) for x in range(-108, 100, 18)]; cx, cy, r = -58, 54, 36
    for z in (-3, 3): m.tube([(cx+r*math.cos(a), cy+r*math.sin(a), z) for a in [2*math.pi*i/28 for i in range(28)]], .8, TURKU, 5, closed=True); [m.tube([(cx, cy, z), (cx+r*math.cos(a), cy+r*math.sin(a), z)], .28, WHITE, 4) for a in [2*math.pi*i/14 for i in range(14)]]; [m.tube([(cx+s*18, 15.5, z*2.4), (cx, cy, z*1.2)], 1.0, WHITE, 5) for s in (-1, 1)]
    m.cyl(3, 8, MERCAN, cx, cy, -4, 12, axis="z"); [m.lathe([(-6, 1.6), (-4.6, 3), (-1.4, 3), (0, .6)], [MERCAN, SARI, TURKU, WHITE, LACI][i % 5], cx+r*math.cos(a), cy+r*math.sin(a), 0, 8) for i, a in enumerate([2*math.pi*i/14 for i in range(14)])]
    P = [(x, 16+y, z) for x, y, z in [(0, 10, 8), (12, 34, 8), (24, 40, 8), (36, 18, 8), (46, 6, 8), (56, 20, 8), (66, 26, 6), (78, 14, 2), (86, 10, -6), (76, 16, -12), (62, 24, -12), (48, 12, -12), (34, 26, -12), (20, 18, -12), (6, 12, -8), (-3, 10, 0)]]; Q = []
    for i in range(len(P)): p0, p1, p2, p3 = [np.array(P[(i+k) % len(P)], float) for k in (-1, 0, 1, 2)]; Q += [tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)) for t in (0, .25, .5, .75)]
    m.tube(Q, .8, MERCAN, 5, closed=True); [m.tube([(q[0], 15.6, q[2]), q], .35, WHITE, 4) for q in Q[::2]]; [m.box(3.4, 2.2, 2.4, SARI, Q[8+k][0], Q[8+k][1]+.5, Q[8+k][2], .3) for k in (0, 1)]
    m.box(26, 14, 20, "#F6F0E0", -6-6, 15.6, 6, .3); m.lathe([(10*math.sin(a), max(.03, 10*math.cos(a))) for a in [math.pi/2*i/5 for i in range(6)]], [[TURKU if i % 2 else WHITE for i in range(16)]]*5, -12, 29.6, 6, 16); [m.lathe([(15.6, 3.6), (32, 3.6)], "#F6F0E0", x, 0, 12, 10) or m.lathe([(32, 4.8), (40, .2)], c, x, 0, 12, 10) for x, c in ((100, MERCAN), (-106, SARI))]; [m.blob(.8, "#FFE08A", -112+8*i, 18, 22.4, 0, 0) for i in range(29)]; return m
def dev_dalga():
    """Kıvrılan dev dalga; tepesinde köpük, yüzünde sörfçü."""
    m = C("dev_dalga", "Dev dalga", 9000); R = m.rnd; n = 34; W = 250; prof = [(-58, 0), (-40, 10), (-22, 30), (-6, 52), (10, 66), (26, 70), (38, 64), (42, 54), (36, 50), (24, 54), (12, 48), (4, 34), (2, 18), (10, 7), (28, 1.4), (52, 0)]; cols = ["#1F6F8F", "#1F7F9A", "#2690A6", "#2FA9B8", "#48BDC4", "#BFEDEA", KOPUK, KOPUK, "#BFEDEA", "#48BDC4", "#2FA9B8", "#2596A8", "#1F8298", "#2FA9B8", "#8FDCDC"]; V = []
    for i in range(n+1): t = i/n; k = math.sin(math.pi*min(1, max(0, .06+t*.88)))**.62; c = .35+.65*k; V.append([((t-.5)*W+(R.uniform(-1.8, 1.8) if 0 < i < n else 0), max(0, y*k*(1+.05*math.sin(i*.9))+(R.uniform(-1.0, 1.0) if 0 < j < len(prof)-1 else 0)), z*c-14*(1-k)+(R.uniform(-1.0, 1.0) if 0 < j < len(prof)-1 else 0)) for j, (z, y) in enumerate(prof)])
    m.rings([v[::-1] for v in V], [[shade(cols[::-1][j-1] if j else "#1F6F8F", R.uniform(.94, 1.06)) for j in range(len(prof))] for _ in range(n)], capcol="#1F7F9A")
    for i in range(44): t = R.uniform(.12, .88); k = math.sin(math.pi*t)**.62; c = .35+.65*k; m.blob(R.uniform(3, 6.4)*(.5+.5*k), [KOPUK, "#D8F2F2"], (t-.5)*W, 66*k+R.uniform(-3, 5), 34*c-14*(1-k)+R.uniform(-5, 5), .18, 1, (1.2, .8, 1))
    [m.blob(R.uniform(3, 6), [KOPUK, "#D8F2F2"], (R.random()-.5)*W*.86, .8, R.uniform(46, 58), .18, 0, (1.7, .5, 1)) for _ in range(26)]
    with m.at(26, 22, 14, rx=-34, ry=-62, k=4.2): m.X.append(m.X[-1] @ m.at(0, 0, -1.1, rx=90).a); sorf(m, 0, 0, 0, 2.3, MERCAN, WHITE); m.X.pop(); person(m, 0, 0, .06, SARI, leg=LACI, arm=2)
    return m
def balina():
    m = C("balina_kuyrugu", "Balina kuyruğu", 1600); c = "#3E566B"; m.tube([(0, 0, -8), (0, 12, -3), (0, 24, 0), (0, 32, 1)], [7, 4.6, 2.6, 1.8], c, 9); [m.rings([[(s*x, y, z-d) for x, y, z in P] for d in (1.0, 0)] if s > 0 else [[(s*x, y, z-d) for x, y, z in P[::-1]] for d in (1.0, 0)], [shade(c, 1.12)]*1, capcol=shade(c, 1.25)) for s in (-1, 1) for P in ([(0, 30, 1), (9, 33, 2), (20, 42, 1), (15, 44, 1), (6, 40, 1.4), (0, 37, 1.4)],)]; [m.blob(r, KOPUK, 9*math.cos(a), .6, -7+7*math.sin(a), .16, 0, (1.3, .6, 1)) for r, a in [(2.2+.7*(i % 2), 2*math.pi*i/10) for i in range(10)]]; return m
def tropik_ada():
    m = C("tropik_ada", "Tropik ada", 7500); R = m.rnd; f = lambda x, z: 70*max(0, 1-math.hypot(x+8, (z+8)*1.2)/62)**1.1+(8*math.sin(x*.09)*math.sin(z*.11)+5)*max(0, 1-math.hypot(x, z*1.3)/88)**.5; arazi(m, lambda x, z: max(0, f(x, z)), 200, 140, 34, 24, lambda y, s, x, z, R: R.choice(KUMR if y < 7.5 else KAYA_ if s > .72 and R.random() < .6 else YES), .28); m.lathe([(0, 98), (.5, 96)], "#6FCFCB", 0, 0, 0, 30) if 0 else None
    for i in range(30): a = R.uniform(0, 6.28); q = R.uniform(56, 70); x, z = q*math.cos(a), q*.72*math.sin(a); upalm(m, x, max(0, f(x, z)-1.4), z, R.uniform(12, 19))
    for x, z in ((-24, 62), (0, 66), (24, 62)):
        with m.at(x, 0, z): [m.cyl(.5, 5, KAZIK, q, 0, w, 5) for q in (-3.4, 3.4) for w in (-3, 3)]; m.box(9, .8, 8, IS, 0, 4.6, 0); m.box(6.4, 5, 5.6, "#D9B27A", 0, 5.4, -.4); m.lathe([(10, 6.6), (17, .3)], HASIR[0], 0, 0, -.4, 10)
    m.box(60, .8, 2.4, IS, 0, 4.4, 56); kopuk(m, 0, 0, 92, 22, .72); return m
def balon_deniz():
    m = C("balon_deniz", "Mercan çizgili balon", 1200); n = 16; L = [(4, .9), (7, 3.0), (11, 5.4), (15, 6.6), (19, 6.4), (22, 4.6), (23.6, 2.0), (24, .2)]; m.rings([[(r*math.cos(2*math.pi*i/n), y, -r*math.sin(2*math.pi*i/n)) for i in range(n)] for y, r in L], [[(MERCAN if (i//2) % 2 else WHITE) if j not in (3,) else TURKU for i in range(n)] for j in range(len(L)-1)]); m.box(2.0, 1.5, 2.0, "#9A6A3C", 0, 0, 0, .1); m.box(2.2, .2, 2.2, "#5B3A2A", 0, 1.5, 0, .05); [m.tube([(sx*.95, 1.6, sz*.95), (sx*.7, 4.2, sz*.7)], .05, DARK, 4) for sx in (-1, 1) for sz in (-1, 1)]; m.lathe([(0, .2), (.8, .35), (1.4, .05)], "#FFB040", 0, 2.4, 0, 6); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (dag_ada, sivri_adalar, fener_burnu, yelken_yarisi, deniz_kemeri, koy_kasabasi, yolcu_gemisi, eglence_iskelesi, dev_dalga, balina, tropik_ada, balon_deniz)]
