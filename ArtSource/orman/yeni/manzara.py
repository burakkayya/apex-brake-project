"""Ormanın ufku: göllü dağ, sisli tepeler, çamlı kaya kuleleri, dev şelale, çelik köprü, taş viyadük ve tren, değirmen vadisi, dev ağaç, balon."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
C = lambda k, t, lim=5000: M(k, t, "manzara", "solid", lim)
CIM_, KAYA_ = ["#5E8638", "#4E7530", "#6C9440"], ["#8C8E86", "#757870", "#A0A298"]
def ucam(m, h, r, x, z, y=0, leaf=("#3E6B34", "#2E5428", "#4C7A3C")):   # uzak çam: üç koni
    ph = m.rnd.uniform(0, 1); [m.lathe([(h*a, r*q), (h*b, .05)], leaf[i % 3], x, y, z, 6, ph=ph) for i, (a, b, q) in enumerate(((.08, .52, 1.0), (.34, .78, .74), (.62, 1.0, .48)))]
def yayv(m, h, r, x, z, y=0, leaf=YESILK): m.cyl(.09*h, h*.5, KABUK, x, y, z, 5); m.blob(r, leaf, x, y+h*.68, z, .12, 1, (1, .85, 1))
def boya(y, s, x, z, R): return R.choice(KAYA_) if s > .42 else R.choice(CIM_)
def dag_orman(): return dag("dag_orman", "Ormanlı sıradağ", 91, 720, 260, 165, [(.18, .5, .7, .28), (.40, .5, 1.0, .30), (.62, .5, .74, .28), (.84, .5, .9, .26)], 66, 30, .80)
def sisli_tepeler():
    """Üst üste binen çamlı tepeler."""
    m = C("sisli_tepeler", "Çamlı tepeler", 9000); f = lambda x, z: max(0, 1-(abs(x)/300)**4)*max(0, 1-(abs(z)/130)**4)*(26+46*max(0, math.sin(x*.016+z*.02+.6))**1.4+30*max(0, math.sin(x*.031-1.2))*max(0, 1-(z+60)/150)); arazi(m, f, 600, 260, 44, 18, boya, .28); R = m.rnd
    for i in range(110): x, z = R.uniform(-270, 270), R.uniform(-70, 105); ucam(m, R.uniform(13, 21), R.uniform(4, 6), x, z, max(0, f(x, z)-2.5))
    return m
def gol_dag():
    """Göl kıyısında yükselen karlı zirve."""
    m = C("gol_dag", "Göllü dağ", 9500); g = lambda x, z, cx, cz, r, h, p=1.25: h*max(0, 1-math.hypot(x-cx, (z-cz)*1.25)/r)**p; f = lambda x, z: max(g(x, z, -20, -55, 150, 190), g(x, z, 95, -50, 105, 118), g(x, z, -130, -45, 95, 104))+5*math.sin(x*.12)*math.sin(z*.1+1)*min(1, max(0, g(x, z, -20, -55, 150, 190))/30)
    def renk(y, s, x, z, R): return R.choice(["#F4F8FA", "#DCE8EE"]) if y > 104+10*math.sin(x*.1) else R.choice(["#7E8890", "#6A747C", "#939CA2"]) if y > 46 or s > .55 else R.choice(CIM_)
    arazi(m, lambda x, z: f(x, z)*max(0, 1-(abs(x)/215)**6)*max(0, 1-(abs(z+20)/115)**6), 430, 250, 50, 28, renk, .30, 0, -20); m.prism([(150*math.cos(a), 34+52*math.sin(a)) for a in [2*math.pi*i/26 for i in range(26)]], 1.4, "#3E93B0", "y", 0); R = m.rnd
    for i in range(80): x = R.uniform(-190, 190); z = R.choice([R.uniform(-28, -14), R.uniform(84, 96)]) if abs(x) < 140 else R.uniform(-30, 80); h = R.uniform(13, 21); ucam(m, h, h*.30, x, z, max(0, f(x, z)-1.5) if z < 0 else 0)
    m.box(14, 7, 10, "#A87646", -84, 1, 60, .3); m.prism([(-9, 0), (9, 0), (0, 8)], 13, "#A5322B", "z", 53.5) if 0 else None
    with m.at(-84, 8, 60): m.prism([(-9, 0), (9, 0), (0, 8)], 13, "#A5322B", "z", -6.5)
    m.box(4, 1.6, 26, "#8A5E36", -84, 1.2, 40) if 0 else None; return m
def kaya_kuleler():
    """Çamlı sivri kaya sütunları."""
    m = C("kaya_kuleler", "Çamlı kaya kuleleri", 9000); R = m.rnd
    for x, z, r, h in ((-88, 0, 17, 108), (-50, -22, 20, 146), (-14, 8, 13, 88), (18, -18, 22, 170), (56, 4, 16, 118), (92, -14, 19, 138), (118, 16, 11, 70), (-116, 18, 11, 64)):
        katman(m, r, r*.86, h, x, z, 0, 14, 8, ["#8E948C", "#7A8078", "#A2A79C", "#868C82"], .66, etek=.7, jit=.15, ust="#5E8638"); [ucam(m, R.uniform(12, 18), 4.6, x+R.uniform(-.4, .4)*r, z+R.uniform(-.3, .35)*r, h-1) for _ in range(5)]; [m.blob(R.uniform(3, 5), COPR, x+math.cos(a)*r*(1-.34*t)*.98, h*t, z+math.sin(a)*r*.86*(1-.34*t)*.98, .16, 0, (1.2, .9, 1)) for a, t in [(R.uniform(.2, 2.9), R.uniform(.35, .9)) for _ in range(5)]]
    [ucam(m, R.uniform(14, 22), 5.4, R.uniform(-128, 128), R.uniform(18, 44)) for _ in range(46)]; return m
def selale_dev():
    """Üç kademe dökülen dev şelale."""
    m = C("selale_dev", "Dev şelale", 9500); R = m.rnd; K = ["#7E867E", "#6A726A", "#949B92", "#737B72"]
    for x, z, rx, rz, h in ((-74, -8, 50, 34, 118), (74, -10, 50, 34, 126), (0, -34, 52, 26, 104)): katman(m, rx, rz, h, x, z, 0, 22, 9, K, .84, etek=.22, jit=.12, ust="#5E8638")
    for i, (y0, y1, w, z) in enumerate(((58, 105, 13, -7), (24, 58, 17, 3), (3, 24, 22, 12))):
        m.prism([(-w, y0), (w, y0), (w*.9, y1), (-w*.9, y1)], 8, "#8CCBDC", "z", z-4); [m.box(w*.16, y1-y0-1, .8, "#E9F6F9", -w*.75+w*1.5*k/4, y0+.5, z+4) for k in range(5)]; m.box(w*2.5, 3, 12, K[i], 0, y0-3, z+5, .5); [m.blob(R.uniform(2.4, 4.4), "#F1F9FB", -w+2*w*k/7, y0+1.4, z+6.5, .12, 0) for k in range(8)]
    m.prism([(56*math.cos(a), 36+24*math.sin(a)) for a in [2*math.pi*i/22 for i in range(22)]], 2.0, "#3E93A8", "y", 0)
    for i in range(74): s = R.choice((-1, 1)); t = R.random(); x, z, y = (s*R.uniform(34, 112), R.uniform(-26, 8), 116 if 0 else (117 if s < 0 else 125)) if t < .42 else (s*R.uniform(46, 118), R.uniform(36, 58), 0); inside = t >= .42 or ((x-s*74)/40)**2+((z+9)/26)**2 < .72; inside and ucam(m, R.uniform(13, 21), R.uniform(4, 5.6), x, z, y)
    return m
def celik_kopru():
    """Vadinin üstünde çelik kemer köprü."""
    m = C("celik_kopru", "Çelik kemer köprü", 9500); R = m.rnd; c = "#C8452E"; n = 16; A = lambda i: (-90+180*i/n, 8+58*math.sin(math.pi*i/n)); 
    for s in (-1, 1): katman(m, 48, 36, 78, s*130, -4, 0, 20, 7, ["#7E867E", "#6A726A", "#949B92"], .86, etek=.3, jit=.12, ust="#5E8638"); [ucam(m, R.uniform(12, 19), 4.8, s*130+R.uniform(-30, 30), -4+R.uniform(-22, 22), 77) for _ in range(12)]; [ucam(m, R.uniform(13, 20), 5, s*R.uniform(70, 150), R.uniform(34, 56)) for _ in range(12)]
    for z in (-7, 7):
        for i in range(n):
            a, b = A(i), A(i+1); m.tube([(a[0], a[1], z), (b[0], b[1], z)], 1.7, c, 5); a2, b2 = (a[0], a[1]+8-4*math.sin(math.pi*i/n)), (b[0], b[1]+8-4*math.sin(math.pi*(i+1)/n)); m.tube([(a2[0], a2[1], z), (b2[0], b2[1], z)], 1.2, c, 5); m.tube([(a[0], a[1], z), (b2[0], b2[1], z)], .7, c, 4); m.tube([(a[0], a[1], z), (a2[0], a2[1], z)], .7, c, 4); a2[1] < 74 and m.tube([(a[0], a2[1], z), (a[0], 77, z)], .8, c, 4)
    for i in range(0, n+1, 2): a = A(i); m.tube([(a[0], a[1], -7), (a[0], a[1], 7)], .8, c, 4)
    m.box(260, 3, 20, "#5B626A", 0, 77, 0); [m.box(260, 1.4, .7, "#E9E4D8", 0, 80, z) for z in (-9.6, 9.6)]; [m.box(.6, 9, .6, STEEL, -84+24*i, 80, 9.6) or m.blob(1.1, "#FFD98A", -84+24*i, 89.5, 9.6, 0, 0) for i in range(8)]; m.prism([(-78, 60), (78, 60), (58, -40), (-58, -40)], 1.4, "#3E93A8", "y", 0); return m
def tas_viyaduk():
    """Kemerli taş viyadük üstünde buharlı tren."""
    m = C("tas_viyaduk", "Taş viyadük ve tren", 9500); R = m.rnd; T1, T2 = "#A39A86", "#8D8472"; n, w, H = 8, 32, 62; k = 9
    for i in range(n):
        x0 = -n*w/2+w*i; r = w/2-3.6; P = [(x0, 0), (x0+3.6, 0), (x0+3.6, H-r-7)]+[(x0+w/2-r*math.cos(math.pi*j/k), H-r-7+r*math.sin(math.pi*j/k)) for j in range(1, k)]+[(x0+w-3.6, H-r-7), (x0+w-3.6, 0), (x0+w, 0), (x0+w, H), (x0, H)]; m.prism(P, 11, T1 if i % 2 else "#9C937F", "z", -5.5)
    for i in range(n+1): m.box(8.4, 3, 13, T2, -n*w/2+w*i, 0, 0, .3); m.box(7.8, 1.6, 12.4, T2, -n*w/2+w*i, H-24, 0)
    m.box(n*w+8, 2.4, 13, T2, 0, H, 0); [m.box(n*w+8, 2, .8, T1, 0, H+2.4, z) for z in (-6, 6)]; y = H+3.4
    m.lathe([(-9, 2.6), (7, 2.6)], "#1F4A3C", 52, y+4, 0, 12, "x", capcol=DARK); m.box(9, 7.5, 6, "#1F4A3C", 40, y+.8, 0, .2); m.box(10, .8, 6.8, "#C8332B", 40, y+8.3, 0); m.lathe([(0, .9), (4, 1.3)], DARK, 57, y+6.2, 0, 8); m.box(20, 1.4, 5, "#C8332B", 49, y+.2, 0); [m.lathe([(z, 1.5), (z+.5, 1.5)], DARK, x, y+1.0, 0, 10, "z") for x in (42, 46.5, 51, 55.5) for z in (2.6,)]
    for i in range(6): x = 26-17.5*i; m.box(16, 6, 6, ["#A5322B", "#EBD9B0"][i % 2], x, y+1.2, 0, .2); m.box(16.4, .9, 6.6, "#4A3A30", x, y+7.2, 0); [m.box(1.9, 2.2, .2, "#FFE2A0", x-5.6+2.8*j, y+3.6, 3.05) for j in range(5)]
    [m.blob(r, ["#F3F1EC", "#DCDAD6"], 57-dx, y+dy, 0, .08, 1) for r, dx, dy in ((2.0, 1, 12), (3.0, 6, 16), (4.0, 13, 20.5), (5.0, 23, 25), (5.6, 35, 28))]
    for s in (-1, 1): katman(m, 26, 26, H-2, s*(n*w/2+18), -2, 0, 14, 6, ["#7E867E", "#6A726A", "#949B92"], .8, etek=.4, jit=.14, ust="#5E8638")
    [ucam(m, R.uniform(12, 21), 5.2, R.uniform(-150, 150), R.choice([R.uniform(12, 40), R.uniform(-40, -14)])) for _ in range(64)]; return m
def degirmen_vadi():
    """Yamaçlı vadide değirmen köyü ve bıçkıhane."""
    m = C("degirmen_vadi", "Değirmen köyü", 9500); R = m.rnd; f = lambda x, z: max(0, 1-(abs(x)/130)**6)*max(0, 1-(abs(z)/72)**6)*(4+44*max(0, (-z+18)/90)**1.2+26*(abs(x)/130)**2.4); arazi(m, f, 270, 150, 30, 16, boya, .28)
    m.prism([(-12, 74), (14, 74), (9, 40), (16, 14), (4, -12), (-6, -12), (4, 14), (-3, 40)], 1.0, "#3E93A8", "y", f(0, 30)+2.2)
    for x, z, w, c, k in ((-62, 16, 13, "#A5322B", "#4A3A30"), (-38, 32, 11, "#C9A46A", "#4F6B3A"), (-84, 34, 12, "#8E6238", "#A5482E"), (40, 24, 14, "#8E6238", "#4F6B3A"), (66, 34, 12, "#C9A46A", "#A5482E"), (88, 14, 13, "#8E6238", "#4A3A30"), (-22, 4, 11, "#EBD9B0", "#A5482E"), (34, -6, 12, "#EBD9B0", "#4A3A30"), (62, -10, 11, "#A5322B", "#4F6B3A")):
        with m.at(x, max(0, f(x, z)-2), z, ry=R.uniform(-22, 22)): m.box(w, 9, w*.8, c, 0, 0, 0, .3); m.prism([(-w*.6, 8.8), (w*.6, 8.8), (0, 8.8+w*.55)], w*.95, k, "z", -w*.47); [m.box(1.8, 2.4, .3, "#FFE2A0", q*w*.28, 4, w*.4) for q in (-1, 1)]; m.box(1.8, 7, 1.8, KAYA_[0], w*.3, 9, -w*.1)
    x, z = 14, 40; y = f(x, z)-1
    with m.at(x+12, y, z):
        m.box(16, 16, 12, "#8C8E86", 0, 0, 0, .3); m.prism([(-10, 16), (10, 16), (0, 25)], 14, "#A5482E", "z", -7); [m.box(2.2, 3, .3, "#FFE2A0", q*4, 8, 6) for q in (-1, 1)]
        spin(m, "cark", (-10.4, 9, 0), (1, 0, 0), .22, lambda m: [m.tube([(-10.4+q, 9+8*math.cos(a), 8*math.sin(a)) for a in [2*math.pi*i/16 for i in range(16)]], .5, "#6E4E34", 4, closed=True) for q in (-1.6, 1.6)]+[m.box(3.6, 2.6, .4, "#A5733E", -10.4, 9+6.4*math.cos(a)-1.3, 6.4*math.sin(a)) if abs(math.cos(a)) > .9 else m.tube([(-10.4, 9, 0), (-10.4, 9+8.6*math.cos(a), 8.6*math.sin(a))], .45, "#A5733E", 4) for a in [2*math.pi*i/12 for i in range(12)]])
    for i in range(86): x, z = R.uniform(-124, 124), R.uniform(-62, 58); (z < -14 or abs(x) > 98) and ucam(m, R.uniform(12, 20), R.uniform(4, 5.6), x, z, max(0, f(x, z)-2))
    [yayv(m, R.uniform(9, 13), R.uniform(4, 5.4), x, z, max(0, f(x, z)-1), l) for x, z, l in ((-50, 48, YESILK), (-10, 22, GUZ), (52, 48, SARI_), (78, 52, YESILK), (-74, 52, SARI_), (20, 12, YESILK), (-100, 40, GUZ))]; return m
def sekoya_dev():
    """Bulutlara değen dev ağaç: gövdesinde merdiven, ışıklı evler."""
    m = C("sekoya_dev", "Dev ağaç", 9500); R = m.rnd; n = 16; H = 150; c = ["#8E4E32", "#7A402A", "#9C5A3A"]
    ring = lambda y, r, k: [(math.cos(2*math.pi*i/n)*r*(1+k*(i % 2)), y, -math.sin(2*math.pi*i/n)*r*(1+k*(i % 2))) for i in range(n)]
    L = ((0, 27, .55), (7, 19, .34), (20, 14.4, .16), (55, 12.2, .10), (100, 9.6, .08), (H, 4.5, .05)); m.rings([ring(*q) for q in L], [[c[(i+j) % 3] for i in range(n)] for j in range(5)]); rad = lambda y: np.interp(y, [q[0] for q in L], [q[1] for q in L])
    [m.tube([(math.cos(a)*22, 6.6, math.sin(a)*22), (math.cos(a)*36, 4.0, math.sin(a)*32), (math.cos(a)*50, .8, math.sin(a)*44)], [6, 3.6, .6], c[i % 3], 6) for i, a in enumerate([2*math.pi*i/9+.2 for i in range(9)])]
    for i in range(34): a = 2.4*i; t = i/33; y = 70+92*t; q = (44-20*t)*(.55+.45*((i*7) % 5)/4); x, z = math.cos(a)*q, math.sin(a)*q; m.tube([(math.cos(a)*6, y-9, math.sin(a)*6), (x*.7, y-2, z*.7), (x, y, z)], [2.4, 1.5, .7], c[1], 5); m.blob(R.uniform(13, 18)*(1.05-.3*t), COPR, x, y+3, z, .14, 1, (1.15, .56, 1.1))
    m.blob(15, COPR, 0, 168, 0, .14, 1, (1, .8, 1))
    for i in range(46): a = .5+.19*i; y = 5+1.12*i; r = rad(y)+1.6; m.X.append(m.X[-1] @ m.at(math.cos(a)*r, y, math.sin(a)*r, ry=-math.degrees(a)).a); m.box(4.2, .6, 2.6, "#D9A868"); m.X.pop()
    for a, y in ((1.4, 26), (2.2, 44), (.8, 60), (1.7, 72)):
        r = rad(y)+3.6
        with m.at(math.cos(a)*r, y, math.sin(a)*r, ry=90-math.degrees(a)): m.box(12, 1, 9, "#9A6A3C"); m.box(7.6, 6.4, 5.6, "#C08F52", 0, 1, -.6, .2); m.prism([(-5.4, 7.2), (5.4, 7.2), (0, 11.6)], 8, "#A5482E", "z", -4.4); [m.box(1.7, 2.2, .3, "#FFD98A", q*2.1, 3.2, 2.2) for q in (-1, 1)]; m.blob(.8, "#FFE9A8", 4.8, 4.4, 3.6, 0, 0)
    [ucam(m, R.uniform(13, 20), 5, 62*math.cos(a)*R.uniform(.85, 1.2), 50*math.sin(a)*R.uniform(.85, 1.15)) for a in [2*math.pi*i/26 for i in range(26)]]; return m
def balon_orm():
    m = C("balon_orm", "Yeşil çizgili balon", 1200); n = 16; L = [(4, .9), (7, 3.0), (11, 5.4), (15, 6.6), (19, 6.4), (22, 4.6), (23.6, 2.0), (24, .2)]; m.rings([[(r*math.cos(2*math.pi*i/n), y, -r*math.sin(2*math.pi*i/n)) for i in range(n)] for y, r in L], [[("#2F5D50" if (i//2) % 2 else "#F2B91E") if j not in (3, 4) else ("#F0E6D2" if (i//2) % 2 else "#E8622A") for i in range(n)] for j in range(len(L)-1)]); m.box(2.0, 1.5, 2.0, "#9A6A3C", 0, 0, 0, .1); m.box(2.2, .2, 2.2, "#5B3A2A", 0, 1.5, 0, .05); [m.tube([(sx*.95, 1.6, sz*.95), (sx*.7, 4.2, sz*.7)], .05, DARK, 4) for sx in (-1, 1) for sz in (-1, 1)]; m.lathe([(0, .2), (.8, .35), (1.4, .05)], "#FFB040", 0, 2.4, 0, 6); return m
ALL = [dag_orman, sisli_tepeler, gol_dag, kaya_kuleler, selale_dev, celik_kopru, tas_viyaduk, degirmen_vadi, sekoya_dev, balon_orm]
