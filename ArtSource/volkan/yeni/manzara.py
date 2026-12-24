"""Volkan'ın ufku: dev yanardağ, bazalt uçurum, kömür basamakları, lav köprüsü, lav şelalesi, jeotermal ova, yanık sırt, krater gölü, patlama."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from volkan import *
from manzaralar import dag
C = lambda k, t, lim=9500: M(k, t, "manzara", "solid", lim)
TAS_, TAS2 = ["#5C5357", "#4D454A", "#6A6064"], ["#433B40", "#51484D", "#3A3338"]; YOS = ["#6F9434", "#5D802C", "#7FA43E"]; SARI2 = ["#B89A3C", "#A08432"]
KUL_ = ["#6E676E", "#5B545C", "#837B82", "#4B454E"]; KULA = ["#A59DA4", "#8F878F", "#BBB4BA"]
def yer(yos=26, kaya=.55):
    """Etek yosun, yukarısı bazalt."""
    return lambda y, s, x, z, R: R.choice(YOS) if y < yos+9*math.sin(x*.07)+6*math.sin(z*.11) and s < kaya else R.choice(TAS_) if s < .8 else R.choice(TAS2)
def koni(cx, cz, r, h, rk, p=1.35):
    """Krateri olan koni yükseklik fonksiyonu."""
    def f(x, z):
        d = math.hypot(x-cx, z-cz); a = math.atan2(z-cz, x-cx); w = 1+.07*math.sin(7*a)+.05*math.sin(11*a+1); u = max(0, 1-d*w/r); y = h*u**p; t = h*max(0, 1-rk/r)**p; return min(y, t) - (max(0, 1-d/rk)*h*.13 if d < rk else 0)
    return f
def ak(m, f, P, r, c=LAV[1], y=1.2):
    """Yamaçtan inen lav: f yüzeyi üstünde boru."""
    Q = []; P = list(P)+([(P[-1][0]*1.13, 116)] if P[-1][1] > 40 else [])
    for a, b in zip(P, P[1:]): n = max(2, int(math.dist(a, b)/9)); Q += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    Q.append(P[-1]); m.tube([(x, max(f(x, z)+y, r*.3), z) for x, z in Q], [r*(.62+.5*i/len(Q)) for i in range(len(Q))], c, 6)
def bulut_sutunu(m, x, y, z, k, n, c=KUL_, egim=.5, sub=1, dip=True):
    """Kül sütunu: yükseldikçe genişleyen topaklar."""
    R = m.rnd
    for i in range(n):
        t = i/(n-1); r = k*(.55+1.5*t**.8); yy = y+k*(5.2*t**.85)
        for j in range(2+int(3*t)): a = R.uniform(0, 6.28); q = r*.62*(j > 0); m.blob(r*R.uniform(.62, .95), c if t > .16 or not dip else ["#8A4A38", "#6E3C34"], x+egim*k*2.2*t*t+q*math.cos(a), yy+R.uniform(-.2, .3)*r, z+q*math.sin(a)*.7, .11, sub, (1.1, .9, 1))
def agaclar(m, f, n, x0, x1, z0, z1, top=60, yanik_=.35):
    R = m.rnd
    for _ in range(n):
        x, z = R.uniform(x0, x1), R.uniform(z0, z1); y = f(x, z) if f else 0
        if y > top: continue
        h = R.uniform(11, 19)
        if R.random() < yanik_: m.lathe([(0, .9), (h, .1)], "#3A3230", x, max(0, y-1), z, 5); [m.tube([(x, y+h*u, z), (x+s*h*.22, y+h*(u+.16), z)], [.4, .06], "#3A3230", 4) for u, s in ((.4, 1), (.55, -1), (.7, 1))]
        else: L = R.choice([("#4F7A3A", "#3C612E", "#5F8C46"), ("#4F7A3A", "#3C612E", "#5F8C46"), ("#C2602A", "#9E461E", "#D87A3A")]); [m.lathe([(h*a, h*.28*q), (h*b, .05)], L[i], x, max(0, y-2), z, 6) for i, (a, b, q) in enumerate(((.08, .52, 1.0), (.34, .78, .74), (.62, 1.0, .48)))]
def dag_volkan(): return dag("dag_volkan", "Bazalt sıradağ", 141, 720, 260, 190, [(.14, .5, .8, .24), (.34, .5, .95, .24), (.60, .5, .85, .27), (.84, .5, 1.0, .24)], 66, 30, .60, renk=(("#4E6E2C", "#5D802C", "#6F9434", "#56532F"), ("#5C5357", "#6A6064", "#4D454A"), ("#7A6F74", "#6C6166", "#8A7E83")))
def yanardag():
    """Kraterinden lav akan, tepesi tüten dev yanardağ."""
    m = C("yanardag_dev", "Dev yanardağ", 12000); k = koni(0, -20, 185, 205, 24, 1.45); k2 = koni(-120, 0, 80, 62, 9, 1.2); f = lambda x, z: max(k(x, z), k2(x, z), 0)*(1+.05*math.sin(x*.11+z*.07))*max(0, 1-(abs(x)/225)**8)*max(0, 1-(abs(z+15)/125)**8); arazi(m, f, 460, 260, 54, 32, yer(34), .24, 0, -15)
    m.lathe([(0, 21), (4, 20)], LAV[0], 0, 148, -20, 14, capcol=LAV[1]); m.lathe([(0, 11), (1.0, 10)], LAV[2], 0, 152, -20, 10, capcol=LAV[2])
    for P, r in (([(4, 2), (10, 22), (2, 44), (14, 66), (8, 96)], 4.6), ([(-9, 0), (-22, 18), (-30, 40), (-52, 60), (-60, 84)], 3.6), ([(17, -4), (38, 10), (52, 34), (78, 52), (88, 80)], 3.4)): ak(m, f, P, r, LAV[0]); ak(m, f, P, r*.55, LAV[2], 1.2+r*.62)
    bulut_sutunu(m, 0, 150, -20, 15, 8, egim=.9); agaclar(m, f, 74, -200, 200, 46, 104, 46); return m
def ucurum():
    """Dev altıgen sütunlardan uçurum, ortasında ince şelale."""
    m = C("bazalt_ucurum", "Dev bazalt uçurum", 12000); R = m.rnd; r = 6.6
    def h(x, z):
        b = 92+16*math.sin(x*.030+.6)+9*math.sin(x*.11+z*.2); on = z-(-34+16*math.sin(x*.045)); return 0 if on > 52+8*math.sin(x*.2) else b if on < 12 else b*max(.10, 1-(on-12)/44)+6*math.sin(x*.9+z)
    for i in range(31):
        for j in range(9):
            x = (i-15)*r*1.52; z = (j-4)*r*1.76+(r*.88 if i % 2 else 0); q = h(x, z); on = h(x, z+r*1.76)
            if q > 1 and on < q-1.5: c = R.choice(BAZ+["#7B7377", "#6A5A50"]); m.lathe([(0, r*.985), (q*.52, r*.985), (q, r*.985)], [shade(c, .86), c], x, 0, z, 6, capcol=R.choice(YOS) if q > 74 else R.choice(["#8D8588", "#7B7377", "#6F9434"]), ph=0)
    m.box(290, 78, 26, "#4D454A", 0, 0, -62)
    m.prism([(-7, 2), (7, 2), (5.4, 101), (-5.4, 101)], 3, "#8FD0E2", "z", 14) ; [m.box(1.6, 97, 1, "#EDF8FB", x, 3, 17) for x in (-4, -.6, 3.4)]; m.lathe([(0, 24), (1.6, 23)], "#4FB0CC", 0, 0, 40, 16, capcol="#5FC2DA"); [m.blob(R.uniform(3, 5), BUHAR, x, 4, 22, .12, 1) for x in (-8, -3, 3, 8)]
    [tas(m, R.uniform(4, 8), x, R.uniform(38, 62)) for x in [R.uniform(-138, 138) for _ in range(20)] if abs(x) > 26]; agaclar(m, None, 40, -140, -30, 44, 72, 60, .15); agaclar(m, None, 40, 30, 140, 44, 72, 60, .15); agaclar(m, lambda x, z: 78, 26, -134, 134, -68, -56, 99, .1); return m
def komur():
    """Basamak basamak kömür ocağı, dev kepçe çarklı makine."""
    m = C("komur_basamak", "Kömür ocağı basamakları", 9500); K1, K2 = ["#3A3840", "#2E2C34", "#474450"], ["#8E7A60", "#A08A6C", "#7C6A54"]; kat = 6
    f = lambda x, z: max(0, 1-(abs(x)/215)**10)*16.0*min(kat, max(0, math.floor((58+10*math.sin(x*.03)-z)/17)))*(1 if z > -78 else 0); arazi(m, f, 440, 180, 62, 44, lambda y, s, x, z, R: R.choice(K1) if (int(y/16+.5) % 2 == 0 and s < .5) or s >= .5 and int(y/16) % 3 == 1 else R.choice(K2), .08, 0, -6)
    def makine(x, y, z, k):
        with m.at(x, y, z, k=k):
            [m.box(5, 3, 13, "#3A4047", s*6, 0, 0, .3) for s in (-1, 1)]; m.box(17, 7, 12, SAR, 0, 3, 0, .4); m.box(7, 6, 6, BEY, -4, 10, 1, .3); m.box(7.1, 2.4, 6.1, GLASSB, -4, 12.4, 1); lattice(m, 3, 0, 20, 3, KIR, y=10, r=.25); [m.tube([(3, 30, 0), (e, 21-.0*e, 0)], .22, INK, 4) for e in (-26, 34)]; m.prism([(4, 9), (36, 19), (36, 22), (4, 13)], 3, SAR, "z", -1.5); m.prism([(-4, 13), (-30, 20), (-30, 23), (-4, 17)], 3, SAR, "z", -1.5); m.box(6, 6, 6, INK, -30, 16, 0, .3)
            m.lathe([(-1.4, 8.6), (1.4, 8.6)], KIR, 41, 20, 0, 16, "z", capcol="#A82218"); m.lathe([(-1.7, 3), (1.7, 3)], INK, 41, 20, 0, 10, "z"); [m.box(3.4, 3, 3.6, CEL, 41+9.4*math.cos(a), 18.6+9.4*math.sin(a), 0, .3) for a in [2*math.pi*i/11 for i in range(11)]]
    makine(-46, 16, 32, 1.25); makine(92, 48, -2, 1.0); [m.prism([(x, 5), (x+92, 41), (x+92, 44), (x, 8)], 4, KOR, "z", z) for x, z in ((26, 52),)]; [m.box(1.2, 5+.39*20*i, 1.2, CEL, 32+20*i, 0, 54) for i in range(5)]; m.lathe([(0, 28), (26, 1)], ["#2E2C34"], 20, 0, 66, 11); m.lathe([(0, 19), (17, 1)], ["#3A3840"], -8, 0, 72, 10)
    for x, z, y in ((-120, 44, 0), (-140, 26, 16), (150, 8, 32), (30, -4, 64)): [m.box(8, 5, 14, c, x+dx, y+2, z, .4) for dx, c in ((0, SAR),)]; m.box(6, 4, 4, BEY, x, y+7, z+4, .3); m.blob(4, K1, x, y+8, z-3, .15, 0, (1, .6, 1.4))
    agaclar(m, lambda x, z: 0, 34, -205, -110, 66, 80, 60, .4); agaclar(m, lambda x, z: 0, 34, 110, 205, 66, 80, 60, .4); return m
def lav_koprusu():
    """Lav kanyonunu aşan kırmızı çelik kemer köprü."""
    m = C("lav_koprusu", "Lav kanyonu köprüsü", 11000); R = m.rnd; H = 74; c = "#D0382B"
    for s in (-1, 1): katman(m, 66, 44, H-1, s*140, -4, 0, 20, 8, TAS_+TAS2[:1], .82, etek=.25, jit=.14, ust="#6F9434"); katman(m, 26, 22, 34, s*84, 26, 0, 12, 4, TAS2, .7, etek=.2, jit=.16)
    akinti(m, [(-6, -70), (10, -30), (-10, 6), (8, 40), (-4, 84)], 104, 1.2); [tas(m, R.uniform(4, 9), x, z, 1, c=KOYU) for x, z in [(R.uniform(-46, 46), R.uniform(-50, 74)) for _ in range(16)]]; [tas(m, R.uniform(6, 11), s*R.uniform(50, 62), z, c=KOYU) for s in (-1, 1) for z in (-40, -16, 8, 32, 56, 76)]
    m.box(320, 4, 17, "#4A4F56", 0, H, 0); [m.box(320, 2.0, 1, BEY, 0, H+4, z) for z in (-8, 8)]; n = 20; g = lambda x, d=0: 20+d+(H-24-d)*(1-(x/88)**2); X = [-88+176*i/n for i in range(n+1)]
    for z in (-7, 7):
        [m.tube([(a, g(a, d), z), (b, g(b, d), z)], 1.5, c, 6) for d in (0, 9) for a, b in zip(X, X[1:])]; [m.tube([(a, g(a, 9*(i % 2)), z), (b, g(b, 9*((i+1) % 2)), z)], .7, c, 4) for i, (a, b) in enumerate(zip(X, X[1:]))]; [m.box(1.4, max(.5, H-g(x, 9)), 1.4, c, x, g(x, 9), z) for x in X[::2]]
    [m.box(.7, 9, .7, CEL, -140+28*i, H+4, 8) or m.blob(1.5, "#FFD27A", -140+28*i, H+13.6, 8, 0, 0) for i in range(11)]; m.box(16, 6, 5.4, SAR, -30, H+4, 0, .5); m.box(14, 2.4, 5.6, GLASSB, -30, H+7, 0); m.box(8, 3.4, 4.4, TURK, 40, H+4, 0, .5); [agaclar(m, lambda x, z: H, 14, s*140-46, s*140+46, -32, 28, 99, .2) for s in (-1, 1)]; return m
def lav_selalesi():
    """Kara uçurumdan dökülen üç kollu lav şelalesi."""
    m = C("lav_selalesi", "Dev lav şelalesi", 9500); R = m.rnd
    for x, z, rx, rz, h in ((-104, -4, 52, 36, 104), (104, -6, 52, 36, 112), (0, -36, 84, 28, 130), (-48, -22, 32, 24, 98), (50, -22, 32, 24, 102)): katman(m, rx, rz, h, x, z, 0, 18, 8, TAS_+TAS2, .88, etek=.18, jit=.13, ust="#5F5659")
    for x, w, y1 in ((-22, 7, 126), (4, 13, 130), (34, 6, 124)):
        for a, b, q, z in ((56, y1, 1.0, -9), (4, 58, 1.3, 0)): m.prism([(x-w*q, a), (x+w*q, a), (x+w*q*.86, b), (x-w*q*.86, b)], 9, LAV[0], "z", z-5); m.prism([(x-w*q*.62, a), (x+w*q*.62, a), (x+w*q*.5, b), (x-w*q*.5, b)], 1.4, LAV[1], "z", z+4); m.prism([(x-w*q*.24, a), (x+w*q*.3, a), (x+w*q*.2, b), (x-w*q*.2, b)], 1.0, LAV[2], "z", z+5.4)
        m.box(w*3, 5, 12, TAS2[0], x, 53, 0, .8)
    akinti(m, [(0, 2), (6, 30), (-14, 56), (0, 84)], 92, 1.4); [tas(m, R.uniform(4, 8), s*R.uniform(46, 60), z, c=KOYU) for s in (-1, 1) for z in (10, 28, 46, 64, 80)]; [tas(m, R.uniform(3, 6), x, z, 1, c=KOYU) for x, z in ((-20, 36), (18, 52), (-6, 70), (26, 22))]
    [m.blob(R.uniform(6, 10), KULA, x, 10+R.uniform(0, 8), 14, .12, 1) for x in (-34, -12, 20, 44)]; agaclar(m, None, 30, -150, -70, 40, 78, 60, .7); agaclar(m, None, 30, 70, 150, 40, 78, 60, .7); return m
def jeotermal():
    """Buhar kulelerinin yükseldiği jeotermal santral ve turkuaz göl."""
    m = C("jeotermal_ufuk", "Jeotermal santral ufku", 9500); R = m.rnd; f = lambda x, z: 92*max(0, 1-math.hypot((x-20)/190, (z+70)/70))**1.1*(1+.1*math.sin(x*.09))+48*max(0, 1-math.hypot((x+130)/90, (z+60)/60)); arazi(m, f, 430, 130, 44, 14, yer(30), .24, 0, -62); m.prism([(150*math.cos(a), 52+26*math.sin(a)) for a in [2*math.pi*i/24 for i in range(24)]], 1.6, "#E9D9B0", "y", 0); m.prism([(140*math.cos(a), 52+22*math.sin(a)) for a in [2*math.pi*i/24 for i in range(24)]], .5, "#22B6C6", "y", 1.6); m.prism([(96*math.cos(a), 52+13*math.sin(a)) for a in [2*math.pi*i/20 for i in range(20)]], .3, "#5AD2DA", "y", 2.1)
    for x, k in ((-86, 1.0), (-46, 1.15), (74, 1.1), (112, .95)): m.lathe([(0, 17*k), (14*k, 13*k), (34*k, 10*k), (46*k, 10.4*k), (54*k, 12*k)], ["#D9D6CE", "#E9E6DE", "#E9E6DE", KIR], x, 0, 0, 18, capcol="#8D8F92"); [m.blob(r*k, BUHAR, x+dx*k, (56+dy)*k, 0, .12, 1) for r, dx, dy in ((9, 0, 2), (11, 4, 13), (13, 11, 26), (15, 20, 42))]
    m.box(52, 18, 22, "#E3E6E8", 14, 0, 4, .6); m.box(52.4, 4, 22.4, KOR, 14, 12, 4); [m.box(5, 6, .6, GLASSB, -6+8*i, 3, 15.2) for i in range(6)]; [m.lathe([(0, 1.8), (44, 1.4)], [KIR if j else BEY], 0, 0, 0, 8) if 0 else [m.lathe([(q*11, 2.0-.12*q), (q*11+11, 1.88-.12*q)], [BEY, KIR][q % 2], x, 18, -2, 9) for q in range(4)] for x in (0, 28)]; [m.blob(r, BUHAR, x+dx, 62+dy, -2, .12, 1) for x in (0, 28) for r, dx, dy in ((4, 0, 2), (6, 3, 9), (8, 8, 19))]
    for z in (22, 26): boru(m, [(-128, 4, z), (-20, 4, z), (-20, 11, z), (0, 11, z), (0, 4, z), (132, 4, z)], 1.3, "#D5D9DD", KIR if z == 22 else TURK, ayak=False)
    for x in (-116, 48, 138): m.lathe([(0, 9), (2, 9)], CONC, x, 0, 10, 14); m.lathe([(2+8*math.sin(math.pi/2*i/5), max(.1, 8*math.cos(math.pi/2*i/5))) for i in range(6)], ["#F1F0EC", "#DDE0E2"]*3, x, 0, 10, 14)
    agaclar(m, None, 44, -170, 170, 80, 92, 60, .2); return m
def yanik_sirt():
    """Yanmış orman sırtı: kor çizgileri ve duman."""
    m = C("yanik_sirt", "Yanık orman sırtı", 12000); R = m.rnd; f = lambda x, z: max(0, 1-(abs(x)/210)**6)*max(0, 1-(abs(z)/98)**8)*(6+92*max(0, min(1, (56-z)/120))**1.2*(.72+.3*math.sin(x*.026+1)+.12*math.sin(x*.07))); arazi(m, f, 430, 200, 50, 26, lambda y, s, x, z, R: R.choice(["#4B4244", "#3E3638", "#5A4E4E"]) if math.sin(x*.05+z*.08)+math.sin(z*.13) > -.6 else R.choice(["#7A5A34", "#6B7E30", "#5D6E2A"]), .28)
    for _ in range(190): x, z = R.uniform(-196, 196), R.uniform(-84, 88); y = f(x, z); h = R.uniform(13, 24); m.lathe([(0, 1.0), (h, .12)], ["#2E2826", "#3C3432"][_ % 2], x, y-1, z, 5); [m.tube([(x, y+h*u, z), (x+s*h*.2, y+h*(u+.12), z)], [.42, .06], "#3C3432", 3) for u, s in ((.42, 1), (.58, -1), (.74, 1))]
    for P in ([(-180, 30), (-120, 14), (-70, 34), (-20, 10), (30, 26), (84, 6), (150, 26)], [(-110, -26), (-50, -40), (10, -22), (60, -44), (120, -30)]): ak(m, f, P, 2.0, LAV[1], .6); [m.lathe([(0, r), (r*1.6, r*.8), (r*3.4, .1)], LAV[i % 3], x+R.uniform(-8, 8), f(x, z), z+R.uniform(-3, 3), 6) for x, z in P for i, r in enumerate((2.4, 1.6, 2.0))]
    [bulut_sutunu(m, x, f(x, z)+4, z, k, 6, KULA, .9, 1, False) for x, z, k in ((-96, -30, 9), (24, -40, 11), (118, -30, 8))]; agaclar(m, f, 20, -200, 200, 78, 96, 60, 0); return m
def krater():
    """Turkuaz krater gölü; duvarı kırmızı ve kükürt sarısı."""
    m = C("krater_golu", "Krater gölü", 9500); R = m.rnd
    def f(x, z):
        d = math.hypot(x/150, (z+6)/104); a = math.atan2(z+6, x); on = max(0, math.sin(a)); t = (118-88*on**.7)*(1+.10*math.sin(5*a)+.07*math.sin(9*a+1)); return t*(max(0, min(1, (d-.50)/.30)) if d < .80 else max(0, 1-(d-.80)/.55)**1.1)*max(0, 1-(abs(x)/212)**10)*max(0, 1-(abs(z+6)/146)**10)
    arazi(m, f, 440, 300, 60, 40, lambda y, s, x, z, R: R.choice(["#A8482C", "#8E3C28", "#BE5E36"]) if s > .5 and int((y+4*math.sin(x*.1))/13) % 3 == 0 else R.choice(SARI2+["#C9AE4A"]) if s > .5 and int((y+4*math.sin(x*.1))/13) % 3 == 1 else R.choice(TAS_) if s > .42 else R.choice(YOS) if y < 40 else R.choice(TAS_), .20, 0, -6)
    m.prism([(104*math.cos(a), -6+72*math.sin(a)) for a in [2*math.pi*i/30 for i in range(30)]], 14, "#19B4BE", "y", 0); m.prism([(74*math.cos(a), -6+50*math.sin(a)) for a in [2*math.pi*i/26 for i in range(26)]], .6, "#46D0D2", "y", 14); [m.blob(R.uniform(6, 9), BUHAR, x, 22+R.uniform(0, 8), z, .12, 1) for x, z in ((-46, -40), (30, -52), (66, -20))]
    x = 104; y = f(x, -58); m.box(24, 9, 16, BEY, x, y-2, -58, .4); m.lathe([(0, 8), (3, 8), (7, 6), (9.6, 2), (10, .2)], ["#DDE0E2", BEY, "#DDE0E2", BEY], x, y+7, -58, 14); lattice(m, x-20, -58, 34, 3.4, KIR, y=y-3, r=.35); agaclar(m, f, 60, -200, 200, 86, 132, 34, .1); return m
def patlama():
    """Patlayan yanardağ: lav fıskiyesi, dev kül sütunu, yamaçta lav."""
    m = C("patlama_dev", "Patlayan yanardağ", 14000); k = koni(0, -10, 170, 150, 30, 1.25); f = lambda x, z: max(k(x, z), 0)*(1+.06*math.sin(x*.12+z*.08))*max(0, 1-(abs(x)/205)**8)*max(0, 1-(abs(z+8)/122)**8); arazi(m, f, 420, 250, 50, 30, lambda y, s, x, z, R: R.choice(TAS2) if y > 60 else R.choice(TAS_) if y > 22 or s > .5 else R.choice(YOS), .24, 0, -8); y0 = 98; R = m.rnd; m.lathe([(0, 29), (6, 28)], LAV[0], 0, y0, -10, 16, capcol=LAV[1])
    [m.tube([(0, y0+4, -10)]+[(vx*t, y0+4+vy*t-7*t*t, -10+vz*t) for t in (.8, 1.7, 2.6, 3.5)], [3.6, 2.6, 1.9, 1.2, .3], LAV[i % 3], 5) for i, (vx, vy, vz) in enumerate([(R.uniform(-17, 17), R.uniform(34, 52), R.uniform(-6, 12)) for _ in range(26)])]; m.lathe([(0, 15), (26, 10), (52, 6), (74, .4)], [LAV[0], LAV[1], LAV[2]], 0, y0+2, -10, 11); m.lathe([(0, 8), (34, 5), (62, .3)], LAV[2], 2, y0+2, 0, 9)
    [m.blob(R.uniform(1.6, 3.4), LAV[i % 3], R.uniform(-62, 62), y0+R.uniform(10, 84), R.uniform(-24, 14), .15, 0) for i in range(34)]; bulut_sutunu(m, 0, y0+44, -26, 25, 9, egim=.35)
    for P, r in (([(3, 20), (12, 38), (2, 58), (16, 80), (6, 106)], 6.0), ([(-19, 14), (-36, 30), (-46, 54), (-72, 72), (-80, 98)], 4.8), ([(24, 10), (46, 24), (62, 46), (88, 60), (100, 92)], 4.6), ([(-29, -6), (-62, 8), (-96, 20), (-128, 44)], 3.8), ([(30, -8), (72, 2), (112, 22), (140, 46)], 3.6)): ak(m, f, P, r, LAV[0]); ak(m, f, P, r*.55, LAV[2], 1.2+r*.62)
    agaclar(m, f, 50, -190, 190, 74, 108, 34, .6); return m
def balon():
    m = C("balon_vlk", "Kor desenli balon", 1200); n = 16; L = [(4, .9), (7, 3.0), (11, 5.4), (15, 6.6), (19, 6.4), (22, 4.6), (23.6, 2.0), (24, .2)]; m.rings([[(r*math.cos(2*math.pi*i/n), y, -r*math.sin(2*math.pi*i/n)) for i in range(n)] for y, r in L], [[["#17191D", KOR, SAR, SAR, "#F4F1E8", "#F4F1E8", "#F4F1E8"][min(6, max(0, j+(1 if i % 4 in (1, 2) else 0)))] for i in range(n)] for j in range(len(L)-1)]); m.box(2.0, 1.5, 2.0, "#9A6A3C", 0, 0, 0, .1); m.box(2.2, .2, 2.2, "#5B3A2A", 0, 1.5, 0, .05); [m.tube([(sx*.95, 1.6, sz*.95), (sx*.7, 4.2, sz*.7)], .05, DARK, 4) for sx in (-1, 1) for sz in (-1, 1)]; m.lathe([(0, .2), (.8, .35), (1.4, .05)], "#FFB040", 0, 2.4, 0, 6); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (dag_volkan, yanardag, ucurum, komur, lav_koprusu, lav_selalesi, jeotermal, yanik_sirt, krater, patlama, balon)]
