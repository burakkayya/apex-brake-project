"""Uzay'ın ufku: halkalı gezegen, kubbe şehir, dev krater, güneş tarlası, çanak vadisi, yakıt kenti, halka istasyon, kargo tüpleri, göktaşı yağmuru, fırlatma rampası, asansör; gökteki gezegenler. Yazı, marka ve silah yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ufuk import *
from yorunge import *
Z = lambda m, w=430, d=180, c="#8A5A78", z=0: m.box(w, 3, d, c, 0, 0, z)
TEPE = (("#9A5A86", "#8A4E78", "#AA6A94", "#7A446A"), ("#C8683A", "#B0542C", "#DA7E48", "#9C4826")); BITKI = (["#8A5AD8", "#6E40BC", "#52309A"], ["#2FC4B0", "#1EA294", "#147E76"], ["#FF7A5A", "#E85A3E", "#C2402C"])
def on(m, n=26, z0=40, z1=88, bos=None):
    """Önde renkli ağaçlar ve kristaller."""
    R = m.rnd; k = i = 0
    while k < n and i < 500:
        i += 1; x, z = R.uniform(-206, 206), R.uniform(z0, z1)
        if bos and bos(x, z): continue
        k += 1
        if k % 5 == 0: kristal(m, x, z, 2, R.uniform(8, 13), [KTUR, KPEM, KMOR][k % 3], 3, .35)
        else: r = R.uniform(4, 6.4); m.cyl(.8, 7, "#E9DCD0", x, 2.5, z, 5); m.blob(r, BITKI[k % 3], x, 8+r*.7, z, .15, 0)
def tepeler(m, z=-62, h=(26, 50), n=9, c=0, x0=-205, x1=205):
    R = m.rnd; [m.blob(1, TEPE[c], x0+(x1-x0)*i/(n-1)+R.uniform(-8, 8), 2, z+R.uniform(-12, 12), .16, 1, (R.uniform(30, 44), R.uniform(*h), 26), flat=2.5) for i in range(n)]
def ev_(m, x, z, r, s): kubbe(m, r, x, z, 3, serit=s, n=12, bas=r*.12, kapi=False)
def gez(m, r, x, y, z, c, n=22, k=12, eg=0):
    """Bantlı dev gezegen."""
    with m.at(x, y, z, rz=eg): m.lathe([(-r*math.cos(math.pi*i/k), max(.02, r*math.sin(math.pi*i/k))) for i in range(k+1)], [c[i % len(c)] for i in range(k)], n=n)
def halkalar(m, r, x, y, z, L, eg=-20, yat=16, n=36):
    with m.at(x, y, z, rz=eg, rx=yat):
        for a, b, c in L: m.rings([[(r*q*math.cos(2*math.pi*i/n), h, r*q*math.sin(2*math.pi*i/n)) for i in range(n)] for q, h in ((a, 0), (b, 0), (b, r*.02), (a, r*.02), (a, 0))], c)
TURB = ["#F09A4A", "#E07A2E", "#F6B46A", "#D0602A", "#F2A85A", "#C2502A"]; MORB = ["#7A4AD8", "#9A6AE8", "#5E34B8", "#B48AF0", "#6A40C8"]; YESB = ["#22B8A8", "#4AD8C4", "#168E88", "#7AE8D4"]
def dag_u(): return dag("dag_uzay", "Mor gezegen sıradağı", 411, 720, 260, 140, [(.10, .5, .85, .24), (.34, .5, .70, .26), (.60, .5, 1.0, .26), (.86, .5, .78, .24)], 73, 33, .66, renk=(("#9A5A86", "#8A4E78", "#AA6A94", "#7A446A"), ("#C8683A", "#B0542C", "#DA7E48"), ("#F2B48A", "#E89E72", "#FAC8A4")))
def dogus():
    """Üssün ardından doğan halkalı dev gezegen."""
    m = C("halkali_gezegen", "Halkalı gezegenin doğuşu", 12000); Z(m); gez(m, 92, 22, 96, -70, TURB, 28, 14, -20); halkalar(m, 92, 22, 96, -70, ((1.22, 1.42, "#F4D8A8"), (1.46, 1.68, "#D89A5E"), (1.72, 1.82, "#F4E4C8")), -20, 14, 40); tepeler(m, -20, (16, 32), 10, 0); [ev_(m, x, z, r, s) for x, z, r, s in ((-150, 26, 20, TUR_), (-112, 38, 13, TEAL), (120, 30, 18, SAR), (158, 34, 13, TUR_), (-20, 32, 15, TEAL), (16, 40, 10, TUR_))]; m.lathe([(0, 7), (4, 5), (62, 3), (64, 9), (70, 10), (74, 5)], [KOY, BEY, BEY, "#3A9CC4", TUR_], -70, 3, 20, 12); on(m, 26, 48, 88); return m
def sehir():
    """İçinde kuleler ve ağaçlar görünen dev kaburgalı kubbeler."""
    m = C("kubbe_sehir", "Kubbe şehir", 14000); Z(m); R = m.rnd; tepeler(m, -74, (22, 40), 9, 1)
    for x, z, r, n, s in ((0, -10, 88, 16, TUR_), (-138, 4, 52, 14, TEAL), (138, 4, 52, 14, SAR)):
        m.lathe([(0, r*1.05), (7, r*1.05), (8, r*.97), (5, r*.95)], [BEY, BEY, GRI], x, 3, z, n, capcol="#4FA84A"); cember(m, r*1.06, x, 7, z, s, 1.3, n); H = [(r*math.cos(t), 10+r*.96*math.sin(t)) for t in [math.pi/2*j/5 for j in range(6)]]; [m.tube([(x+q*math.cos(a), h, z+q*math.sin(a)) for q, h in H], 1.0, BEY, 4) for a in [2*math.pi*i/n for i in range(n)]]; [cember(m, H[j][0], x, H[j][1], z, BEY, .8, n) for j in (1, 2, 3, 4)]
        for i in range(9 if r > 60 else 5):
            a = 2*math.pi*i/(9 if r > 60 else 5)+.3; q = r*R.uniform(.25, .56) if i else 0; h = (r*.74-q*.62)*R.uniform(.8, 1.0); w = r*.17; xx, zz = x+q*math.cos(a), z+q*math.sin(a); m.lathe([(0, w*.62), (h*.8, w*.5), (h, w*.12)], [[BEY, "#C8D4E4"][i % 2], [TUR_, TEAL, SAR][i % 3]], xx, 8, zz, 8); [m.lathe([(h*u, w*.62), (h*u+2.4, w*.60)], "#3A9CC4", xx, 8, zz, 8) for u in (.2, .42, .62)]
        for i in range(12 if r > 60 else 7): a = 2*math.pi*i/(12 if r > 60 else 7); m.blob(r*.075, (["#4FA84A", "#3A8A3C"], ["#D85A9A", "#B8407E"], ["#F0B43A", "#D89422"])[i % 3], x+r*.74*math.cos(a), 12, z+r*.74*math.sin(a), .14, 0)
    [m.lathe([(-q, 6), (q, 6)], "#C8D4E4", s*87, 12, 6, 8, "x") for s, q in ((-1, 9), (1, 9))]; on(m, 18, 58, 88, lambda x, z: abs(x) < 95 and z < 84); return m
def krat():
    """Basamaklı dev krater, içinden kristal yükselir."""
    m = C("dev_krater", "Kristalli dev krater", 13000); Z(m); n = 40; R = m.rnd; J = [R.uniform(.93, 1.08) for _ in range(n)]; K = [R.uniform(.82, 1.16) for _ in range(n)]; on_ = lambda a: .34+.66*max(0, min(1, (1-math.sin(a))*.75))
    P = [[(q*200*math.cos(2*math.pi*i/n)*(J[i] if 0 < k < 7 else 1), max(2.5, 3+h*on_(2*math.pi*i/n)*(K[i] if k in (3, 4) else 1)), -4+q*88*math.sin(2*math.pi*i/n)*(J[i] if 0 < k < 7 else 1)) for i in range(n)] for k, (q, h) in enumerate(((1.02, 0), (.94, 26), (.90, 52), (.84, 76), (.76, 70), (.70, 44), (.62, 40), (.56, 10), (.40, 2)))]; m.rings(P, [[(TEPE[1] if j % 3 else ("#F2A66A", "#E8945A", "#FAB880", "#D88448"))[(i+j) % 4] for i in range(n)] for j in range(8)]); m.lathe([(0, 1), (3.4, 1)], "#18C8D8", 0, 0, -4, 6)
    kristal(m, 0, -4, 3, 92, KTUR, 9, .22); kristal(m, -62, -2, 3, 56, KPEM, 6, .26); kristal(m, 62, -2, 3, 60, KMOR, 6, .26); [ev_(m, x, z, r, s) for x, z, r, s in ((-166, 66, 13, TUR_), (172, 64, 14, TEAL))]; on(m, 20, 72, 88); return m
def gunes_t():
    """Aynalı güneş kulesi ve panel tarlası."""
    m = C("gunes_tarlasi", "Güneş kulesi ve panel tarlası", 14000); Z(m); tepeler(m, -76, (30, 56), 10, 1); m.lathe([(0, 16), (6, 14), (8, 8), (112, 5), (113, 11), (118, 12), (134, 12), (137, 8)], [KOY, GRI, BEY, GRI, TUR_, "#FFE9A8", TUR_], 0, 3, -30, 14); m.cyl(.8, 22, CEL, 0, 140, -30, 5); [m.tube([(12*math.cos(a), 127, -30+12*math.sin(a)), (34*math.cos(a), 131, -30+20*math.sin(a))], [1.1, .2], "#FFE9A8", 4) for a in [2*math.pi*i/14+.1 for i in range(14)]]
    for j, (r, k) in enumerate(((52, 9), (84, 13), (118, 17), (152, 19), (186, 21))):
        for i in range(k):
            a = math.pi*(.06+.88*i/(k-1)); x, z = r*math.cos(a), -34+r*.62*math.sin(a)
            if z > 84: continue
            m.cyl(.7, 7, CEL, x, 3, z, 5); gunes(m, 15, 9, x, 11.5, z, -46, math.degrees(math.atan2(-x, -(z+30)))+180 if 0 else -x*.10, nx=3, ny=2, t=1.0)
    [m.lathe([(0, 11), (3, 10), (24, 10), (29, 5)], [KOY, BEY, c], x, 3, -52, 12) for x, c in ((-150, TUR_), (-124, TEAL), (124, TEAL), (150, TUR_))]; [ev_(m, x, 8, 18, SAR) for x in (-192, 192)]; return m
def canak_v():
    """Yan yana dev haberleşme çanakları."""
    m = C("canak_vadisi", "Dev çanaklar vadisi", 12000); Z(m); tepeler(m, -78, (30, 58), 10, 0)
    for x, z, r, h, ry, s in ((0, -24, 54, 60, 0, TUR_), (-108, -14, 38, 44, 14, TEAL), (108, -14, 38, 44, -14, TEAL), (-178, 8, 24, 30, 20, SAR), (178, 8, 24, 30, -20, SAR)): m.lathe([(0, r*.44), (4, r*.42), (h*.55, r*.18), (h, r*.13)], [KOY, GRI, BEY], x, 3, z-r*.1, 10); m.box(r*.5, r*.18, r*.4, KOY, x, h-2, z-r*.1, .5); canak(m, r, x, h+r*.5, z+r*.12, -34, ry, BEY, s, 20); m.box(r*.5, 9, r*.34, BEY, x, 3, z+r*.5, .4); m.box(r*.42, 3, .8, "#3A9CC4", x, 7, z+r*.68)
    [m.tube([(x0, 6, 34), ((x0+x1)/2, 6, 40), (x1, 6, 34)], 1.6, SAR, 6) for x0, x1 in ((-108, 0), (0, 108))]; on(m, 28, 46, 88); return m
def yakit():
    m = C("yakit_kenti", "Dev yakıt küreleri", 13000); Z(m); tepeler(m, -78, (26, 44), 9, 1)
    for x, z, r, y, c, q in ((0, -20, 42, 74, TUR_, 0), (-92, -10, 32, 56, TEAL, 1), (92, -10, 32, 56, SAR, 1), (-162, 6, 24, 40, MOR, 2), (162, 6, 24, 40, TUR_, 2)): m.blob(r, [BEY, "#D8DEE8", "#E6EAF0"], x, y, z, 0, 2); m.lathe([(-r*.13, r*1.015), (r*.13, r*1.015)], c, x, y, z, 22); [m.tube([(x+r*.8*math.cos(a), y-r*.5, z+r*.8*math.sin(a)), (x+r*.96*math.cos(a), 3, z+r*.96*math.sin(a))], r*.05, CEL, 6) for a in [2*math.pi*i/8 for i in range(8)]]; m.cyl(r*.09, 9, KOY, x, y+r-1, z, 7); m.lathe([(0, r*.2), (3, r*.2)], c, x, y+r+7, z, 9); cember(m, r*.92, x, y-r*.62, z, GRI, 1.0, 18)
    [m.tube([(x0, y0, 14), (x0, 14, 26), (x1, 14, 26), (x1, y1, 14)], 2.6, c, 8) for x0, y0, x1, y1, c in ((0, 30, -84, 26, SAR), (6, 30, 84, 26, TEAL), (-98, 26, -156, 20, TUR_), (98, 26, 156, 20, KIR))]; [m.lathe([(0, 8), (30, 8), (36, 4)], [BEY, [TUR_, TEAL, SAR][i % 3]], -52+17*i if i < 3 else 18+17*(i-3), 3, 34, 11) for i in range(6)]; [m.box(9, 5, 1, "#3A9CC4", x, 10, 47) for x in ()]; on(m, 24, 52, 88); return m
def istasyon():
    """Gökte asılı dönen halka istasyon ve bağlı mekikler."""
    m = C("halka_istasyon", "Gökte dönen halka istasyon", 14000); Z(m); tepeler(m, -66, (28, 60), 10, 0); cy = 120; q = lambda r, a: (r*math.cos(a), cy+r*.60*math.sin(a), -20+r*.72*math.sin(a)); N = 36
    m.tube([q(92, 2*math.pi*i/N) for i in range(N)], 10, [BEY], 10, closed=True) if 0 else m.tube([q(92, 2*math.pi*i/N) for i in range(N)], 10, BEY, 10, closed=True); [m.tube([q(r, 2*math.pi*i/N) for i in range(N)], t, c, 5, closed=True) for r, t, c in ((102.4, 1.6, TUR_), (81.8, 1.8, CY))]; [m.tube([q(14, a), q(84, a)], 4.0, GRI, 7) for a in [math.pi/4+math.pi/2*i for i in range(4)]]; [m.blob(5.6, [TUR_, "#C2441A"], *q(92, a), 0, 1) if i % 2 else m.box(13, 13, 13, KOY, q(92, a)[0], q(92, a)[1]-6.5, q(92, a)[2], 1) for i, a in enumerate([2*math.pi*i/8+.2 for i in range(8)])]
    with m.at(0, cy, -20, rx=50): m.lathe([(-34, 5), (-30, 9), (-16, 9), (-15, 17), (14, 17), (16, 9), (32, 9), (40, 3)], [KOY, BEY, BEY, "#3A9CC4", BEY, TUR_, BEY], n=14)
    [gunes(m, 60, 20, s*150, cy+6, -24, -30, 0, 6, 2, 1.4) or m.tube([(s*102, cy, -20), (s*122, cy+5, -24)], 2, CEL, 5) for s in (-1, 1)]; [m.prism([(x-15, y), (x+9, y), (x+18, y+3), (x+8, y+7), (x-12, y+7)], 8, BEY, "z", 14) or m.prism([(x-15, y+6), (x-6, y+6), (x-13, y+15), (x-17, y+15)], 1.4, c, "z", 17) or m.box(5, 2, .6, "#3A9CC4", x+8, y+3.4, 22.2) for x, y, c in ((-120, 62, TUR_), (104, 76, TEAL))]; [ev_(m, x, z, r, s) for x, z, r, s in ((-150, 14, 19, TUR_), (-104, 26, 14, SAR), (-30, 18, 17, TEAL), (40, 24, 21, TUR_), (104, 18, 15, TEAL), (156, 20, 18, SAR))]; on(m, 26, 46, 88); return m
def kargo():
    """Vadiyi aşan cam kargo tüpleri ve rıhtım kuleleri."""
    m = C("kargo_tupleri", "Kargo tüpleri ve rıhtım", 14000); Z(m); tepeler(m, -78, (34, 62), 10, 1)
    for y, z, c, dk in ((58, -34, TUR_, 1), (34, 0, TEAL, 0)):
        N = 16; X = [-214+428*i/N for i in range(N+1)]; [m.lathe([(X[i], 9), (X[i+1], 9)], CAMU[i % 4], 0, y, z, 10, "x") for i in range(N)]; [m.lathe([(x-1.2, 10.4), (x+1.2, 10.4)], BEY, 0, y, z, 10, "x") for x in X[1:-1]]; m.box(428, 2, 6, c, 0, y-11.5, z); [m.prism([(x-6, 3), (x+6, 3), (x+2.6, y-9), (x-2.6, y-9)], 7, BEY, "z", z-3.5) for x in X[2:-1:4]]
    for x, h, s in ((-140, 116, TUR_), (0, 146, SAR), (140, 122, TEAL)): m.lathe([(0, 20), (5, 18), (6, 13), (h*.6, 11), (h*.6+1, 17), (h*.7, 17), (h*.7+1, 10), (h, 7)], [KOY, GRI, BEY, BEY, "#3A9CC4", BEY, BEY], x, 3, -22, 14); [m.lathe([(h*u, 14.4), (h*u+3, 14)], s, x, 3, -22, 14) for u in (.18, .40, .86)]; m.box(58, 5, 8, SAR, x+14, h+3, -22, .4); m.box(12, 8, 12, KOY, x-8, h+8, -22, .5); m.tube([(x+36, h+3, -22), (x+36, h-24, -22)], .7, INK, 4); m.box(17, 13, 12, [TEAL, TUR_, MOR][int(x/140)+1], x+36, h-37, -22, .5)
    R = m.rnd; C_ = [TUR_, TEAL, SAR, MOR, "#EEF0F3", "#3A56C8"]; [m.box(17, 9, 9, C_[(i*2+j) % 6], -190+20*i, 3+9.2*j, 32, .3) for i in range(20) for j in range(R.randrange(1, 4))]; on(m, 26, 48, 88); return m
def goktasi():
    """Kuyruklu göktaşları kristal tepelerin üstünden geçer."""
    m = C("goktasi_yagmuru", "Göktaşı yağmuru", 13000); Z(m); tepeler(m, -60, (34, 70), 10, 0); R = m.rnd
    for x, y, r, k in ((-20, 142, 15, 1.0), (-126, 168, 9, .8), (96, 186, 10, .8), (140, 116, 8, .7), (-90, 104, 7, .7), (40, 98, 6, .6), (-176, 118, 6, .6), (184, 172, 6, .6)):
        dx, dy = .80, .60; L = r*9*k; m.blob(r*1.12, ["#8A4A3A", "#6E3A34", "#A85A3E", "#5A3A44"], x, y, -30, .24, 1); [m.tube([(x+dx*r*.2, y+dy*r*.2+oy*r, -30-2*q), (x+dx*L*.4*l, y+dy*L*.4*l+oy*r*.7, -30-2*q), (x+dx*L*l, y+dy*L*l, -30-2*q)], [r*w, r*w*.62, .1], c, 7) for q, (w, l, c, oy) in enumerate(((.62, .55, "#FFF0B8", 0), (.86, .8, "#FFB43A", .02), (1.04, 1.0, "#F06A1E", 0)), 1)]; [m.blob(r*.16, "#FFB43A", x+dx*L*u+R.uniform(-r, r), y+dy*L*u+R.uniform(-r, r), -26, .1, 0) for u in (.35, .6, .85)]
    [kristal(m, x, z, 3, h, c, 5, .3) for x, z, h, c in ((-150, 0, 46, KTUR), (-60, 8, 38, KPEM), (54, 4, 48, KMOR), (150, 6, 42, KTUR))]; [krater(m, r, 9, x, z, TEPE[1], n=14) for x, z, r in ((-104, 30, 17), (6, 34, 20), (106, 32, 17))]; on(m, 24, 56, 88); return m
def firlatma():
    """Kalkan mürettebatlı keşif roketi, rampa kulesi ve bulutlanan buhar."""
    m = C("firlatma_rampasi", "Keşif roketi fırlatma rampası", 14000); Z(m); tepeler(m, -78, (24, 42), 9, 1); R = m.rnd; m.box(120, 8, 60, KOY, 0, 3, -20, .5); m.box(122, 2, 62, SAR, 0, 9, -20, .5); roket(m, 118, 13, 0, -20, 74, n=16, ayak=False); m.tube([(0, 76, -20), (0, 52, -20), (0, 34, -20)], [9, 11, 6], "#FFB43A", 9); m.tube([(0, 76, -19), (0, 60, -18), (0, 44, -18)], [5.6, 6.4, 2], "#FFF4C8", 8)
    BU = ["#F4F6FA", "#E2E8F0", "#D2DAE6"]; [m.blob(r, BU, x, y, z, .10, 1) for x, y, z, r in ((0, 24, -16, 22), (-26, 20, -12, 20), (28, 20, -12, 21), (-54, 17, -8, 18), (56, 17, -8, 18), (-80, 13, -2, 14), (82, 13, -2, 14), (-14, 40, -24, 13), (15, 42, -24, 12), (-40, 14, 12, 14), (40, 14, 12, 14), (0, 14, 14, 16), (-100, 10, 4, 9), (102, 10, 4, 9))]
    for s in (-1, 1): lattice(m, s*46, -34, 176, 13, KIR if s < 0 else SAR, 3, .9, 11); [m.box(24, 3, 5, CEL, s*32, y, -30) for y in (74, 112, 150)]; m.box(15, 7, 15, KOY, s*46, 178, -34, .6); m.cyl(.6, 18, CEL, s*46, 185, -34, 5)
    [ev_(m, x, z, r, s) for x, z, r, s in ((-170, 0, 24, TUR_), (172, 0, 24, TEAL), (-138, 30, 13, SAR), (140, 30, 13, SAR))]; [m.lathe([(0, 9), (36, 9), (43, 5)], [BEY, c], x, 3, -44, 11) for x, c in ((-128, TEAL), (-106, TUR_), (106, TUR_), (128, TEAL))]; on(m, 22, 48, 88); return m
def asansor():
    """Göğe uzanan uzay asansörü."""
    m = C("uzay_asansoru", "Göğe uzanan uzay asansörü", 12000); Z(m); tepeler(m, -78, (30, 56), 10, 0); m.lathe([(0, 62), (6, 60), (8, 46), (22, 40), (24, 30), (46, 20), (48, 13)], [KOY, BEY, TUR_, BEY, "#3A9CC4", BEY], 0, 3, -20, 18); [m.tube([(9*math.cos(a), 48, -20+9*math.sin(a)), (5*math.cos(a), 300, -20+5*math.sin(a))], 1.3, BEY, 5) for a in [2*math.pi*i/4+.78 for i in range(4)]]; m.cyl(2.2, 252, CY, 0, 48, -20, 6); [cember(m, 9.6-.018*y, 0, y, -20, TUR_ if i % 2 else TEAL, 1.3, 12) for i, y in enumerate(range(66, 290, 22))]; [m.lathe([(0, 6), (3, 11), (15, 11), (19, 6)], [c, BEY, c], 0, y, -20, 12) or m.lathe([(6, 11.4), (11, 11.4)], "#3A9CC4", 0, y, -20, 12) for y, c in ((92, TUR_), (172, TEAL))]
    m.lathe([(0, 10), (5, 34), (13, 36), (19, 22), (24, 9)], [GRI, "#3A9CC4", BEY, TUR_], 0, 226, -20, 18); [m.prism([(s*58, 3), (s*92, 3), (s*20, 52), (s*17, 40)][::s], 12, BEY, "z", -26) for s in (-1, 1)]; [ev_(m, x, z, r, s) for x, z, r, s in ((-120, -4, 24, TEAL), (120, -4, 24, SAR), (-168, 14, 18, TUR_), (168, 14, 18, TUR_), (-86, 34, 12, SAR), (88, 34, 12, TEAL))]; on(m, 26, 48, 88); return m
def balon_a(): m = C("gezegen_halka", "Gökte halkalı gezegen", 2600); gez(m, 40, 0, 40, 0, TURB, 20, 12, -18); halkalar(m, 40, 0, 40, 0, ((1.25, 1.50, "#F4D8A8"), (1.55, 1.78, "#C88A54")), -18, 16, 30); return m
def gz2(): m = C("gezegen_mor", "Gökte mor gezegen ve ayı", 1600); gez(m, 40, 0, 39.68, 0, MORB, 20, 12, 24); gez(m, 9, 58, 70, 16, ["#E8E0EC", "#D4C8DC"], 12, 7, 0); return m
def gz3(): m = C("gezegen_yesil", "Gökte turkuaz gezegen", 1700); gez(m, 36, 0, 35.89, 0, YESB, 20, 12, -30); [m.blob(r, "#F2FBFA", 36*math.cos(a)*math.cos(b), 36+36*math.sin(b), 36*math.sin(a)*math.cos(b), .1, 0, (1, .4, 1)) for a, b, r in ((1.2, .2, 8), (1.9, -.3, 7), (.7, -.2, 6), (1.6, .7, 6), (4.4, .2, 8), (5.0, -.4, 7))]; gez(m, 6, -50, 66, 10, ["#F0B43A", "#E09A22"], 10, 6, 0); return m
def _y(f): return lambda: yere(f())
from kis import yere
ALL = [_y(f) for f in (dag_u, dogus, sehir, krat, gunes_t, canak_v, yakit, istasyon, kargo, goktasi, firlatma, asansor, balon_a, gz2, gz3)]
