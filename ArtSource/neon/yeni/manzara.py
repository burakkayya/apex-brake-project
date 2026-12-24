"""Neon Gece'nin ufku: holo kule, ışıklı siluet, basamaklı piramit, dev halka, üst üste yollar, veri kuleleri, bobin santrali, holo balina, ikiz sarmal, ışıklı köprü. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ufuk import *
from isikli import *
Z = lambda m, w=430, d=180, c="#262A3E", z=0: m.box(w, 3, d, c, 0, 0, z)
NE = [CY, PK, VI, YE, BL, GR, ORN]
def kul(m, x, z, w, d, h, i, tip=0, y=3):
    """Uzak neon kule: gövde, pencere bantları, köşe ışıkları, tepe."""
    R = m.rnd; c = GOV[i % 6]; n1, n2 = NE[i % 7], NE[(i*3+1) % 7]; m.box(w, h, d, c, x, y, z, .3); f = z+d/2; n = max(2, int(h/9))
    if tip == 0: [m.box(w*R.uniform(.5, .86), 2.0, .8, R.choice(SICAK) if R.random() < .55 else CAMN[2], x+R.uniform(-.06, .06)*w, y+6+9*j, f) for j in range(n)]; [m.box(1.1, h, 1.1, n1, x+s*w/2, y, f) for s in (-1, 1)]; m.box(w+2, 1.2, d+2, n1, x, y+h, z)
    elif tip == 1: [m.box(w+1.4, 1.1, d+1.4, n1 if j % 2 else n2, x, y+8+9*j, z) for j in range(n)]; m.box(w*.6, 8, d*.6, c, x, y+h, z, .3); m.cyl(.7, 20, CEL, x, y+h+8, z, 5); m.blob(1.7, PK, x, y+h+28, z, 0, 0)
    elif tip == 2: k = max(3, int(w/5)); [m.box(1.0, h*.94, .8, [n1, CAMN[2]][q % 2], x-w/2+w*(q+.5)/k, y+3, f) for q in range(k)]; m.prism([(x-w/2, y+h), (x+w/2, y+h), (x+w/2, y+h+w*.6)], d, c, "z", z-d/2); m.tube([(x-w/2, y+h+.6, f+.3), (x+w/2, y+h+w*.6+.6, f+.3)], .8, n2, 4)
    else: q = max(2, int(w/6)); [m.box(3.0, 3.4, .8, R.choice(SICAK) if R.random() < .45 else CAMN[R.randrange(3)], x-w/2+w*(a+.5)/q, y+5+7*b, f) for a in range(q) for b in range(int(h/7.4))]; m.box(w*.8, w*.5, 2, INK, x, y+h+1, z); cerceve(m, w*.8, w*.5, x, y+h+1, z+1.3, n2, 1.1, .8); simge(m, ["yildiz", "ay", "nota", "simsek", "palmiye", "robot"][i % 6], x, y+h+1+w*.25, z+1.8, w*.19, n1, n2)
def kent(m, L):
    for i, (x, z, w, h, t) in enumerate(L): kul(m, x, z, w, w*.8, h, i*5+t, t)
def on(m, n=26, z0=46, z1=88, bos=None):
    """Önde alçak bloklar ve ışıklı ağaçlar."""
    R = m.rnd; k = 0; i = 0
    while k < n and i < 400:
        i += 1; x, z = R.uniform(-204, 204), R.uniform(z0, z1)
        if bos and bos(x, z): continue
        k += 1
        if k % 3 == 0: w, h = R.uniform(14, 22), R.uniform(9, 18); m.box(w, h, 13, GOV[k % 6], x, 3, z, .3); m.box(w+.8, 1.0, 13.8, NE[k % 7], x, 3+h, z); [m.box(2.6, 2.6, .6, SICAK[q % 3], x-w/2+w*(q+.5)/3, 6, z+6.6) for q in range(3)]
        else: r = R.uniform(4, 6); m.cyl(.8, 6, "#54382A", x, 3, z, 5); m.blob(r, [["#D04A90", "#A83274", "#E868A8"], ["#2C8A56", "#1E6A44", "#3FA86A"], ["#6E40BC", "#52309A", "#8A5AD8"]][k % 3 if k % 6 else 1], x, 8+r*.7, z, .15, 0)
def cad(m, z=66, c="#1A1D2C"): m.box(426, .6, 15, c, 0, 3, z); [m.box(7, .3, .9, PK if i % 2 else CY, -200+20.5*i, 3.6, z) for i in range(20)]
def dag_n(): return dag("dag_neon", "Mor gece sıradağı", 377, 720, 260, 130, [(.12, .5, .8, .26), (.36, .5, .7, .28), (.62, .5, 1.0, .28), (.86, .5, .8, .24)], 72, 34, .66, renk=(("#3A3468", "#322C5C", "#443C78", "#2C2852"), ("#4E4480", "#443A72", "#5A4E90"), ("#8A6AB8", "#785AA4", "#9C7CC8")))
def holo():
    """Işık huzmesi üstünde dönen dev fren diski hologramı."""
    m = C("holo_kule", "Holo kule", 14000); Z(m); kent(m, [(-176, -40, 34, 78, 0), (-132, -52, 32, 108, 1), (-92, -44, 30, 84, 3), (92, -44, 30, 92, 2), (132, -52, 32, 116, 0), (176, -40, 34, 82, 3), (-50, -66, 28, 122, 2), (50, -66, 28, 112, 1)]); m.lathe([(0, 34), (6, 32), (6, 24), (22, 16), (24, 21), (28, 21)], [INK, GRIK, INK, GOV[0], INK], 0, 3, 0, 18); [m.tube([(r*math.cos(a), y, r*math.sin(a)) for a in [2*math.pi*i/20 for i in range(20)]], .8, c, 4, closed=True) for r, y, c in ((33, 9.6, CY), (21.4, 31.4, PK), (27, 9.8, VI))]
    [boru(m, [(20*math.cos(a), 32, 20*math.sin(a)), (44*math.cos(a), 74, 14*math.sin(a))], CY, .35) for a in [2*math.pi*i/10 for i in range(10)]]; cy = 122
    for r, t, c in ((52, 2.0, CY), (45, .9, CY), (21, 1.4, PK), (11, 1.2, CY)): m.tube([(r*math.cos(a), cy+r*math.sin(a), 0) for a in [2*math.pi*i/32 for i in range(32)]], t, c, 5, closed=True)
    [m.lathe([(-.8, 2.0), (.8, 2.0)], CY, q*math.cos(a+.12*j), cy+q*math.sin(a+.12*j), 0, 7, "z", capcol=CY) for a in [2*math.pi*i/12 for i in range(12)] for j, q in enumerate((27, 33, 39))]; [m.lathe([(-.8, 1.8), (.8, 1.8)], PK, 16*math.cos(a), cy+16*math.sin(a), 0, 7, "z", capcol=PK) for a in [2*math.pi*i/5+.3 for i in range(5)]]
    m.tube([(58*math.cos(a), cy+58*math.sin(a), 0) for a in [.25+1.25*i/14 for i in range(15)]], 3.4, YE, 6); cad(m); on(m, 20, 42, 88, lambda x, z: abs(z-66) < 14 or abs(x) < 40 and z < 50); return m
def siluet(): m = C("neon_silueti", "Neon kent silueti", 14000); Z(m); kent(m, [(-190, -30, 30, 64, 3), (-156, -46, 32, 104, 0), (-118, -34, 34, 86, 1), (-78, -52, 32, 142, 2), (-38, -36, 32, 118, 3), (2, -56, 36, 176, 1), (44, -36, 32, 128, 0), (84, -52, 34, 154, 2), (124, -34, 32, 92, 3), (160, -46, 32, 112, 1), (192, -30, 28, 70, 0)]); cad(m); on(m, 34, 20, 90, lambda x, z: abs(z-66) < 14); return m
def piramit():
    """Kat kat bahçeli ışıklı dev piramit."""
    m = C("neon_piramit", "Işıklı basamaklı piramit", 12000); Z(m); kent(m, [(-184, -40, 32, 84, 0), (-148, -56, 30, 66, 3), (148, -56, 30, 74, 2), (184, -40, 32, 92, 1)]); R = m.rnd
    for j in range(9): w = 210-21*j; d = 100-9.6*j; y = 3+15*j; m.box(w, 15, d, GOV[(j*2) % 6], 0, y, -20, .4); m.box(w+2, 1.3, d+2, [CY, PK, VI][j % 3], 0, y+14.4, -20); n = int(w/11); [m.box(6.4, 6.6, .8, R.choice(SICAK) if R.random() < .5 else CAMN[R.randrange(3)], -w/2+w*(i+.5)/n, y+3.6, -20+d/2) for i in range(n)]; [m.blob(3.2, [["#2C8A56", "#1E6A44"], ["#D04A90", "#A83274"]][i % 2], -w/2+w*(i+.5)/(n//2+1)+4, y+17, -20+d/2-2.4, .15, 0) for i in range(n//2+1)]
    m.lathe([(0, 15), (26, .4)], "#8AE8FF", 0, 138, -20, 4, ph=math.pi/4); m.lathe([(0, 1.6), (30, .5)], CY, 0, 160, -20, 6); [m.prism([(x-12, 30), (x+12, 30), (x+5, 62), (x-5, 62)], 2, INK, "z", 32) for x in ()]; cad(m); on(m, 22, 42, 90, lambda x, z: abs(z-66) < 14); return m
def halka():
    """Kentin ortasında dik duran dev ışık halkası."""
    m = C("dev_isik_halkasi", "Dev ışık halkası", 13000); Z(m); kent(m, [(-182, -40, 34, 96, 1), (-142, -52, 30, 118, 0), (-104, -60, 28, 82, 2), (104, -60, 28, 90, 3), (142, -52, 30, 128, 2), (182, -40, 34, 88, 0), (0, -76, 34, 112, 1), (-42, -72, 28, 86, 3), (42, -72, 28, 94, 0)]); cy, r = 88, 82; n = 36
    q = lambda R_, z, y=cy: [(R_*math.cos(a), y+R_*math.sin(a), z) for a in [2*math.pi*i/n for i in range(n)]]; ic = [q(r-9, -14), q(r+4, -14), q(r+4, 10), q(r-9, 10), q(r-9, -14)]; m.rings([[(x, max(.5, y), z) for x, y, z in P] for P in ic], [[GOV[(i//3+j) % 6] for i in range(n)] for j in range(4)]) if 0 else m.tube(q(r-2, -2), 7.6, [GOV[0], GOV[4], GOV[1]][0], 8, closed=True); [m.tube(q(R_, z), t, c, 4, closed=True) for R_, z, t, c in ((r-9, 4, 1.4, CY), (r+3, 5.6, 1.4, PK), (r-3, 6.4, .8, "#EAF6FF"))]
    [m.box(1.8, 3.6, 1.2, SICAK[i % 3], (r-5.4)*math.cos(a), cy+(r-5.4)*math.sin(a)-1.8, 5.0) for i, a in enumerate([2*math.pi*i/44 for i in range(44)])]; [m.prism([(s*(r-34), 3), (s*(r+18), 3), (s*(r+6), 34), (s*(r-16), 20)][::s], 26, INK, "z", -16) or m.box(3, 1.4, 27, CY, s*(r-8), 24, -3) for s in (-1, 1)]; m.box(60, 5, 20, INK, 0, 3, -2, .5); m.box(61, 1, 21, CY, 0, 8, -2); cad(m); on(m, 24, 40, 90, lambda x, z: abs(z-66) < 14); return m
def yollar():
    """Kuleler arasında üst üste ışıklı yollar."""
    m = C("isikli_ust_yollar", "Üst üste ışıklı yollar", 14000); Z(m); kent(m, [(-184, -50, 32, 118, 0), (-138, -58, 34, 146, 2), (-88, -56, 32, 104, 1), (-40, -66, 32, 166, 3), (8, -60, 34, 128, 0), (56, -66, 32, 156, 2), (102, -56, 32, 112, 1), (146, -58, 34, 150, 3), (188, -50, 30, 104, 0)])
    for j, (y0, y1, z, c1, c2) in enumerate(((34, 48, 26, "#FF3A2A", YE), (62, 56, 4, CY, "#FF3A2A"), (86, 104, -18, YE, PK))):
        N = 22; P = [(-214+428*i/N, y0+(y1-y0)*i/N+7*math.sin(i/N*math.pi*1.5), z+8*math.sin(i/N*math.pi*2)) for i in range(N+1)]; [m.prism([(a[0], a[1]), (b[0], b[1]), (b[0], b[1]+3), (a[0], a[1]+3)], 15, "#3A4060", "z", a[2]-7.5) for a, b in zip(P, P[1:])]; [m.tube([(x, y+4.0, zz+dz) for x, y, zz in P], .7, c, 4) for dz, c in ((7.6, c1), (3, c2), (-3, c1))]; [m.box(7, P[i][1]-2, 7, "#2E344E", P[i][0], 3, P[i][2], .4) for i in (3, 9, 15, 20)]
    cad(m, 74); on(m, 22, 44, 92, lambda x, z: abs(z-74) < 14); return m
def veri():
    """Yan yana veri kuleleri; ışık çizgileri aşağı akar."""
    m = C("veri_kuleleri", "Veri kuleleri", 14000); Z(m); R = m.rnd
    for i, (x, z, r, h) in enumerate(((-168, -30, 22, 92), (-112, -40, 24, 126), (-54, -34, 25, 150), (6, -46, 28, 176), (66, -34, 25, 140), (122, -40, 24, 118), (174, -30, 21, 96))):
        m.lathe([(0, r), (h, r)], GOV[(i*2) % 6], x, 3, z, 10); [m.lathe([(h*u, r*1.05), (h*u+2.4, r*1.05)], [CY, PK, BL][(i+k) % 3], x, 3, z, 10) for k, u in enumerate((.12, .5, .88))]; m.lathe([(0, r*.8), (10, r*.5), (12, r*.9), (14, r*.9)], [INK, CEL, [CY, PK, GR][i % 3]], x, 3+h, z, 10, capcol=INK)
        for q in range(10):
            a = 2*math.pi*(q+.5)/10
            if math.sin(a) < -.2: continue
            for _ in range(6): y = R.uniform(.02, .9); L = R.uniform(.03, .16); m.box(1.3, h*L, 1.3, R.choice((CY, CY, GR, BL, "#EAF6FF")), x+r*.95*math.cos(a), 3+h*min(y, 1-L), z+r*.95*math.sin(a))
    [boru(m, [(x0, y0, z), ((x0+x1)/2, (y0+y1)/2-9, z+4), (x1, y1, z)], c, 1.0) for x0, y0, x1, y1, z, c in ((-168, 80, -112, 104, -20, CY), (-112, 104, -54, 128, -22, PK), (-54, 128, 6, 146, -26, CY), (6, 146, 66, 118, -26, CY), (66, 118, 122, 98, -22, PK), (122, 98, 174, 80, -20, CY))]; cad(m); on(m, 30, 14, 90, lambda x, z: abs(z-66) < 14); return m
def bobin():
    """Üç dev bobin, aralarında elektrik yayları."""
    m = C("bobin_santrali", "Yıldırım bobinli santral", 13000); Z(m); kent(m, [(-186, -50, 32, 88, 2), (186, -50, 32, 96, 0), (-58, -76, 28, 94, 1), (58, -76, 28, 104, 3)]); K = ((-116, -14, 104), (0, -26, 138), (116, -14, 110)); R = m.rnd
    for x, z, h in K: m.box(52, 16, 44, GOV[4], x, 3, z, .5); m.box(53, 1.4, 45, YE, x, 17, z); [m.box(6, 8, .8, SICAK[i % 3], x-18+12*i, 6, z+22) for i in range(4)]; m.lathe([(0, 17), (6, 13)], INK, x, 19, z, 14); [m.lathe([(8+(h-34)*i/12, 11), (8+(h-34)*(i+.62)/12, 11)], "#C26A34" if i % 2 else "#8A4A24", x, 19, z, 14) for i in range(12)]; m.lathe([(0, 9), (4, 23), (10, 27), (16, 23), (20, 8)], ["#7A88A8", "#98A6C4", "#7A88A8", "#98A6C4"], x, h-10, z, 18); m.tube([(x+27.4*math.cos(a), h, z+27.4*math.sin(a)) for a in [2*math.pi*i/18 for i in range(18)]], 1.2, CY, 4, closed=True)
    def yay(a, b, g=9, t=1.3, dal=2):
        P = [tuple(a[k]+(b[k]-a[k])*i/9+(R.uniform(-g, g) if 0 < i < 9 and k != 2 else 0) for k in range(3)) for i in range(10)]; m.tube(P, t, "#9AF4FF", 4); [m.tube([P[q], tuple(P[q][k]+R.uniform(-14, 14)*(k != 2) for k in range(3)), tuple(P[q][k]+R.uniform(-24, 24)*(k != 2) for k in range(3))], [t*.7, t*.5, .2], CY, 4) for q in (3, 6)[:dal]]
    yay((-90, 108, -10), (-26, 136, -20)); yay((26, 138, -20), (90, 112, -10)); yay((-116, 114, -10), (-168, 60, 4), 8, 1.0); yay((116, 120, -10), (170, 58, 4), 8, 1.0); yay((0, 148, -18), (24, 186, -20), 6, 1.0, 1); yay((-8, 146, -18), (-44, 178, -20), 6, 1.0, 1); cad(m); on(m, 24, 34, 90, lambda x, z: abs(z-66) < 14); return m
def balina():
    """Kentin üstünde yüzen dev holo balina; ışık çizgilerinden."""
    m = C("holo_balina", "Gökte yüzen holo balina", 14000); Z(m); kent(m, [(-186, -44, 32, 72, 0), (-144, -56, 32, 96, 1), (-100, -48, 32, 62, 3), (-56, -60, 30, 86, 2), (-12, -50, 32, 58, 0), (32, -60, 30, 74, 3), (76, -48, 32, 66, 1), (122, -56, 32, 98, 2), (170, -44, 34, 80, 0)]); X0, cy = -16, 140; L = [(-104, 3), (-88, 17), (-64, 28), (-34, 33), (0, 31), (32, 23), (62, 13), (88, 5), (100, 3)]; eg = lambda x: cy+10*math.sin((x+60)/70)
    H = [[(X0+x, eg(x)+r*.72*math.sin(a), r*.9*math.cos(a)) for a in [2*math.pi*i/12 for i in range(12)]] for x, r in L]; m.rings(H, [[("#2A4AA8" if i < 6 else "#6AC8E8") if (i+j) % 2 else ("#3458B8" if i < 6 else "#8ADCF2") for i in range(12)] for j in range(len(H)-1)]); [m.tube(h, .7, CY, 4, closed=True) for h in H[1:-1]]
    y = eg(100); m.prism([(X0+96, y-2), (X0+122, y+4), (X0+134, y+20), (X0+104, y+3)], 5, "#3458B8", "z", -2.5); [m.tube([(X0+100, y, 0), (X0+122, y+12, s*16), (X0+134, y+18, s*30), (X0+118, y+9, s*20), (X0+100, y, 0)], 1.6, CY, 5) for s in (-1, 1)]; [m.prism([(X0-50, cy-14), (X0-34, cy-14), (X0-14, cy-46), (X0-26, cy-42)], 4, "#3458B8", "z", z) for z in (22, -26)]; m.tube([(X0-50, cy-14, 26.4), (X0-26, cy-42, 26.4), (X0-14, cy-46, 26.4), (X0-34, cy-14, 26.4)], .7, CY, 4, closed=True); m.blob(3.0, "#EAF6FF", X0-78, cy+0, 22, 0, 1); [m.tube([(X0-100, cy-10-3*i, 12+i*3), (X0-70, cy-17-1.4*i, 22), (X0-40, cy-20, 24)], .5, "#EAF6FF", 4) for i in range(3)]
    [m.lathe([(0, 1.2), (.5, 1.2)], PK, X0+x, yy, z, 6) for x, yy, z in ()]; [boru(m, [(X0+x*.4, 40, -6), (X0+x, cy-26, 0)], VI, .5) for x in (-70, -35, 0, 35, 66)]; m.box(60, 12, 30, INK, X0, 34, -14) if 0 else None; cad(m); on(m, 34, 14, 90, lambda x, z: abs(z-66) < 14); return m
def sarmal():
    """Birbirine sarılan ikiz ışık kuleleri."""
    m = C("ikiz_sarmal", "İkiz sarmal kule", 14000); Z(m); kent(m, [(-180, -40, 34, 86, 3), (-138, -54, 32, 108, 1), (-94, -46, 30, 76, 0), (94, -46, 30, 82, 2), (138, -54, 32, 118, 3), (180, -40, 34, 90, 1)]); m.box(96, 14, 60, GOV[4], 0, 3, -16, .6); m.box(98, 1.4, 62, CY, 0, 16, -16); [m.box(7, 8, .8, SICAK[i % 3], -40+10*i, 6, 14.2) for i in range(9)]; n = 26
    for s, c, k in ((0, CY, 0), (math.pi, PK, 1)):
        P = [(23*math.cos(s+3.6*i/n)*(1-.35*i/n), 17+6.2*i, -16+17*math.sin(s+3.6*i/n)*(1-.35*i/n)) for i in range(n+1)]; [m.lathe([(0, 13-5*i/n), (5.0, 13-5*i/n)], [CAMN[(i+k) % 3]], *P[i], 10) or m.lathe([(5.0, 13.8-5*i/n), (6.2, 13.8-5*i/n)], c if i % 2 else GOV[5], *P[i], 10) for i in range(n)]
    [m.box(30-6*j, 3, 7, INK, 0, y, -16) for j, y in enumerate((62, 104, 146))]; m.lathe([(0, 12), (6, 9), (30, .5)], [INK, YE], 0, 178, -16, 10); cad(m); on(m, 24, 34, 90, lambda x, z: abs(z-66) < 14); return m
def kopru():
    """Suyun üstünde ışık telli köprü ve yansıyan kent."""
    m = C("neon_koprusu", "Işık telli köprü", 14000); m.box(430, 3, 120, "#143A6E", 0, 0, 30); m.box(430, 4, 70, "#262A3E", 0, 0, -65); kent(m, [(-190, -64, 30, 76, 0), (-150, -72, 32, 112, 2), (-106, -64, 32, 88, 3), (-60, -74, 32, 128, 1), (-14, -66, 32, 96, 0), (34, -74, 32, 142, 2), (80, -64, 32, 104, 3), (126, -72, 32, 122, 1), (172, -64, 32, 84, 0)]); H = 48; [m.prism([(x-9, 0), (x+9, 0), (x+3.4, 150), (x-3.4, 150)], 11, "#C6CCDE", "z", 2) or m.box(3, 146, .8, CY, x, 2, 13.6) for x in (-72, 72)]; m.box(430, 4, 17, "#4A5274", 0, H, 8); [m.box(430, 1.0, .8, c, 0, H+dy, 17) for dy, c in ((3.4, PK), (.2, CY))]
    [m.tube([(x, 146-7.4*i, 8), (x+s*(12+10.4*i), H+4, 14)], .5, "#9AF0FF" if i % 2 else PK, 3) for x in (-72, 72) for s in (-1, 1) for i in range(1, 11) if abs(x+s*(12+10.4*i)) < 212]; R = m.rnd; [m.box(R.uniform(1.4, 3), .3, R.uniform(16, 46), R.choice(NE[:5]), R.uniform(-206, 206), 3, R.uniform(24, 64)) for _ in range(46)]; [m.prism([(x-15, 6), (x+13, 6), (x+18, 11), (x-15, 11)], 9, c, "z", z) or m.box(14, 5, 7, BEY, x-3, 11, z+4.5) or m.box(14.4, 1.0, 7.4, YE, x-3, 13, z+4.5) for x, z, c in ((-124, 50, PK), (18, 62, "#C8281E"), (136, 44, VI))]; return m
def balon_a(): return balonu("balon_neon", "Işık şeritli gece balonu", ["#C8287A", "#5A22A8", CY])
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (dag_n, holo, siluet, piramit, halka, yollar, veri, bobin, balina, sarmal, kopru, balon_a)]
