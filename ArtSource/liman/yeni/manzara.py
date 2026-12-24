"""Limanın ufku: dev rıhtım vinçleri, konteyner gemisi, liman şehri, kuleli asma köprü, deniz rüzgâr türbinleri, kuru havuz, küre tanklı gemi, deniz platformu, üç direkli yelkenli, dalgakıran feneri."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from liman import *
C = lambda k, t, lim=6000: M(k, t, "manzara", "solid", lim)
MAVI, KIRM, YESIL_ = "#2F78A8", "#C8452E", "#2F8F6B"
def blok(m, R, x, y, z, L=12.0, c=None): m.box(L, 5.0, 5.0, c or R.choice(KK), x, y, z); m.box(L*.96, .4, 5.2, "#22282E", x, y+4.8, z) if 0 else None
def govde(m, L, W, H, c, alt=PAS):
    """Uzunluk x; burun +x."""
    S_ = [(-.5, .55, .9, 0), (-.42, .9, 1, 0), (.34, .9, 1, 0), (.45, .45, .72, .10), (.5, .03, .06, .26)]; m.rings([[(L*t, 0, W/2*a), (L*t, 0, -W/2*a), (L*t, H*.3, -W/2*(a+b)/2), (L*t+(L*.012 if t > .4 else 0), H*(1+q), -W/2*b), (L*t+(L*.012 if t > .4 else 0), H*(1+q), W/2*b), (L*t, H*.3, W/2*(a+b)/2)] for t, a, b, q in S_], [[alt, alt, c, "#6E7A84", c, alt]]*4, capcol=c)
def dag_liman(): return dag("dag_liman", "Liman arkası tepeler", 73, 640, 240, 130, [(.16, .5, .7, .28), (.38, .5, 1.0, .32), (.60, .5, .8, .30), (.82, .5, .9, .26)], 60, 28, .8, renk=(("#4E6B38", "#5C7A42", "#6B884C", "#7A9558"), ("#8C8472", "#7D7666", "#998F7B"), ("#A8A08C", "#B5AC97", "#9B9380")))
def sts(m, x, c, z=0, k=1, yukari=False, R=None):
    """Gemi boşaltma vinci: iki portal ayak, denize uzanan bom."""
    with m.at(x, 0, z, k=k):
        for sx in (-9, 9):
            for sz in (-10, 10): m.box(2.0, 46, 2.0, c, sx, 0, sz)
            m.box(1.6, 1.8, 20, c, sx, 14, 0); m.tube([(sx, 15, -10), (sx, 44, 10)], .7, c, 5)
        [m.box(20, 2.0, 1.8, c, 0, y, sz) for y in (15, 45) for sz in (-10, 10)]; [m.box(6, 2.4, 3, INK, sx, 0, sz) for sx in (-9, 9) for sz in (-10, 10)]; m.box(3.0, 24, 3.0, c, 0, 46, 10); a = (0, 47, 12)
        if yukari: e = (0, 47+56, 12+22)
        else: e = (0, 47, 12+62)
        for sx in (-2.6, 2.6): m.tube([(sx, 47, -34), (sx, 47, 12)], 1.0, c, 4); m.tube([(sx, a[1], a[2]), (sx, e[1], e[2])], .95, c, 4)
        [m.tube([(-2.6, a[1]+(e[1]-a[1])*t, a[2]+(e[2]-a[2])*t), (2.6, a[1]+(e[1]-a[1])*t, a[2]+(e[2]-a[2])*t)], .5, c, 4) for t in (.2, .4, .6, .8, 1)]; m.tube([(0, 70, 10), (0, a[1]+(e[1]-a[1])*.7, a[2]+(e[2]-a[2])*.7)], .4, c, 4); m.tube([(0, 70, 10), (0, 47, -32)], .4, c, 4); m.box(8, 6, 12, "#E3E6E8", 0, 48, -24, .4)
        if not yukari: m.box(5, 3, 5, INK, 0, 43.4, 40); [m.tube([(q, 43.4, 40), (q, 27, 40)], .16, INK, 3) for q in (-2, 2)]; m.box(12, 5, 5, KK[1] if c != MAVI else SARI, 0, 22, 40)
def dev_vincler():
    """Sıra sıra dev vinçler ve önünde istifler."""
    m = C("dev_vincler", "Dev rıhtım vinçleri", 9000); R = m.rnd; m.box(300, 4, 86, BETON, 0, 0, -12); [sts(m, x, c, 0, 1.25, y) for x, c, y in ((-112, SARI, False), (-56, KIRM, True), (0, SARI, False), (56, MAVI, False), (112, KIRM, True))]
    for i in range(20):
        for j in range(2): [blok(m, R, -132+13.9*i, 4+5.1*k, -44+5.6*j) for k in range(R.randint(1, 5))]
    return m
def dev_gemi():
    """Rıhtıma yanaşan dev konteyner gemisi."""
    m = C("dev_gemi", "Dev konteyner gemisi", 9500); R = m.rnd; govde(m, 230, 36, 24, "#1F4F86"); m.box(14, 42, 34, WHITE, -62, 22, 0, .5); m.box(15, 5, 42, WHITE, -62, 62, 0, .4); m.box(15.2, 2.6, 41, "#33485A", -61.6, 63.4, 0); [m.box(.4, 1.8, 26, "#33485A", -54.8, 27+5.6*k, 0) for k in range(6)]; m.box(10, 30, 12, OR, -88, 22, 0, .6); m.box(10.3, 3, 12.3, WHITE, -88, 44, 0); m.cyl(.8, 12, WHITE, -62, 67, 0, 6)
    for i in range(12):
        x = -42+11.2*i if i < 11 else -104
        if i == 11: x = -106
        n = [7, 7, 6, 7, 6, 6, 5, 5, 4, 4, 3, 5][i]
        for j in range(5):
            for k in range(max(1, n-R.randint(0, 2))): (j in (0, 4) or k >= n-3) and blok(m, R, x, 23+5.1*k, (j-2)*6.6, 10.6)
    [m.blob(5, KOPUK, 116+3*i, .4, s*(5+4*i), .15, 0, (1.7, .5, 1)) for i in (0, -1, -2, -3) for s in (-1, 1)]; return m
def liman_sehri():
    """Yamaçlı liman şehri: eski evler, birkaç kule, saat kulesi."""
    m = C("liman_sehri", "Liman şehri", 12500); R = m.rnd; f = lambda x, z: max(0, 1-(abs(x)/170)**5)*max(0, 1-(abs(z+20)/88)**6)*(3+58*max(0, (28-z)/95)**1.1*(1-.2*(x/170)**2)+7*math.sin(x*.045+1)); arazi(m, f, 350, 180, 36, 18, lambda y, s, x, z, R: R.choice(["#6F8A52", "#5C7644", "#7F9A60"]) if y > 4 else R.choice([BETON, BETON2]), .22, 0, -20); col = ["#C8745A", "#E3C08A", "#EFE6D2", "#A8533A", "#8FA9B8", "#D9A07A"]; roof = ["#7A3F30", "#56616B", "#8E4A38"]
    for j in range(6):
        for i in range(15):
            x = -140+20*i+R.uniform(-3, 3)+(9 if j % 2 else 0); z = 38-14*j+R.uniform(-1.5, 1.5)
            if abs(x) > 148-6*j or R.random() < .12: continue
            y = max(1, f(x, z)-3); w, d, h = R.uniform(11, 15), 10, R.uniform(13, 22); m.box(w, h, d, R.choice(col), x, y, z); m.prism([(z-d*.6, y+h), (z+d*.6, y+h), (z, y+h+4.4)], w+1.2, R.choice(roof), "x", x-w/2-.6); [m.box(1.7, 2.4, .3, R.choice(["#FFE2A0", "#46616E", "#46616E"]), x+q*w*.25, y+h-4.6-5.4*k, z+d/2) for q in (-1, 1) for k in range(2)]
    for x, z, w, h, c in ((-96, -52, 20, 88, "#5F86A0"), (-66, -60, 17, 112, "#7FA3B8"), (74, -56, 20, 98, "#4F7590"), (108, -48, 18, 72, "#8FB0C0")): y = f(x, z)-3; m.box(w, h, w, c, x, y, z, .4); [m.box(w+.5, 1.0, w+.5, "#DCE6EC", x, y+9*k, z) for k in range(1, int(h/9))]; m.box(w*.6, 5, w*.6, "#DCE6EC", x, y+h, z)
    y = f(8, -26)-2; m.box(13, 56, 13, "#C8745A", 8, y, -26); m.box(15, 2, 15, "#EFE6D2", 8, y+44, -26); m.lathe([(0, 4.6), (.4, 4.6)], WHITE, 8, y+50, -19.6, 16, "z"); m.box(.8, 3.8, .3, INK, 8, y+50, -19.0); m.box(2.8, .8, .3, INK, 9, y+49.8, -19.0); m.lathe([(y+56, 9.6), (y+72, .3)], "#3E6F64", 8, 0, -26, 4, ph=math.pi/4); m.box(310, 4, 14, BETON, 0, 0, 56, .3)
    for x, c in ((-110, KIRM), (-60, MAVI), (30, YESIL_), (86, OR)): m.box(24, 11, 12, c, x, 4, 54); m.prism([(47, 15), (61, 15), (54, 20)], 25, "#56616B", "x", x-12.5)
    return m
def kuleli_kopru():
    """İki çelik kuleli asma köprü (430 m)."""
    m = C("kuleli_kopru", "Çelik asma köprü", 6000); c = "#C8452E"; L = 430; m.box(L, 3.2, 17, c, 0, 34, 0); m.box(L, .4, 14, "#3F434B", 0, 37.2, 0); n = 36; [m.tube([(-L/2+L*i/n, 34.5, 8.6), (-L/2+L*(i+.5)/n, 31, 8.6), (-L/2+L*(i+1)/n, 34.5, 8.6)], .34, c, 4) for i in range(n)]; m.box(L, .8, .8, c, 0, 30.6, 8.6)
    for x in (-118, 118):
        for z in (-9.5, 9.5): m.rings([[(x+a*k, y, z+b*k) for a, b in ((-3.4, 2.4), (3.4, 2.4), (3.4, -2.4), (-3.4, -2.4))] for y, k in ((6, 1.25), (40, 1.05), (104, .8))], c)
        m.box(18, 9, 34, BETON, x, 0, 0, .8); [m.box(4.6, 5, 19, c, x, y, 0) for y in (54, 78, 98)]; m.box(6.6, 3, 26, c, x, 104, 0)
    for z in (-9.5, 9.5):
        P = lambda x: 43+60*((abs(x)/118)**2) if abs(x) <= 118 else 103-62*((abs(x)-118)/97)**.9; X = [-215+430*i/52 for i in range(53)]; m.tube([(x, P(x), z) for x in X], .75, c, 5); [m.tube([(x, 37, z), (x, P(x), z)], .20, c, 3) for x in X[2:-2] if P(x) > 40]
    [m.box(1.6, 1.2, 1.0, "#FFE2A0", -200+22*i, 38.6, 8.4) for i in range(19)]; return m
def deniz_turbin():
    """Denizde rüzgâr türbinleri."""
    m = C("deniz_turbin", "Deniz rüzgâr türbinleri", 5200)
    for i, (x, z, k, ph) in enumerate(((-110, -20, 1.0, .2), (-62, 24, 1.2, .9), (-8, -10, 1.1, 1.7), (46, 26, 1.3, .5), (98, -14, 1.05, 1.2))):
        H = 74*k; m.lathe([(0, 4*k), (9*k, 3.6*k)], SARI, x, 0, z, 10); m.lathe([(9*k, 2.6*k), (H, 1.5*k)], WHITE, x, 0, z, 10); m.box(4*k, 4*k, 10*k, WHITE, x, H-1.6*k, z-1.5*k, .4); c = (x, H+.4*k, z+5.4*k)
        spin(m, f"kanat{i}", c, (0, 0, 1), .16, lambda m, c=c, k=k, ph=ph: [m.lathe([(-1.6*k, 2.0*k), (1.6*k, .5*k)], WHITE, c[0], c[1], c[2], 8, "z")]+[m.prism([(c[0]+k*(r*math.cos(a)-w*math.sin(a)), c[1]+k*(r*math.sin(a)+w*math.cos(a))) for r, w in ((1, -1.2), (10, -1.6), (36, -.3), (36, .3), (12, 1.6), (1, 1.2))], .7*k, WHITE, "z", c[2]-.3*k) for a in (ph, ph+2.0944, ph+4.1888)])
    return m
def kuru_havuz():
    """Kuru havuzda boyanan gemi, üstünde dev köprülü vinç."""
    m = C("kuru_havuz", "Kuru havuz ve dev vinç", 6500); [m.box(210, 13, 12, BETON, 0, 0, z) for z in (-34,)]; m.box(210, 5, 12, BETON, 0, 0, 34); 
    with m.at(0, 5, 0): govde(m, 170, 34, 25, KIRM, "#7A3A2C"); m.box(16, 24, 30, WHITE, -58, 24, 0, .5); m.box(16.4, 3, 34, "#33485A", -57.6, 42, 0); m.box(9, 14, 10, OR, -76, 24, 0, .5)
    m.box(150, 5, 40, BETON2, 0, 0, 0); c = SARI; [m.tube([(s*92, 0, z*24), (s*92, 92, z*7)], 2.4, c, 6) for s in (-1, 1) for z in (-1, 1)]; [m.box(3, 3, 26+14*q, c, s*92, 68-38*q, 0) for s in (-1, 1) for q in (0, 1)]; [m.box(214, 9, 5, c, 0, 90, z) for z in (-7, 7)]; [m.box(8, 5, 5.3, INK, -92+23*i, 92, 7) for i in range(9)]; m.box(16, 7, 20, KIRM, 26, 99, 0, .5); [m.tube([(26+q, 92, 0), (26+q, 58, 0)], .4, INK, 4) for q in (-4, 4)]; m.box(22, 7, 14, "#8C9AA4", 26, 51, 0, .4)
    for x in (-40, 0, 44): [m.box(12, 1, 3, IS, x, y, 19.4) for y in (12, 20, 28)]; [m.box(.7, 26, .7, CELIK, x+q, 5, 20.6) for q in (-6, 6)]
    return m
def kure_gemi():
    m = C("kure_gemi", "Küre tanklı gemi", 4200); govde(m, 200, 32, 20, "#2F8F8A"); [m.lathe([(17.5*math.sin(a)+20, max(.05, 17.5*math.cos(a))) for a in [math.pi/2*i/7 for i in range(8)]], ["#F2F5F7", "#E0E7EB", "#F2F5F7", "#E0E7EB", OR, "#F2F5F7", "#F2F5F7"], x, 0, 0, 18) for x in (-34, 4, 42)]; m.box(17, 26, 28, WHITE, -78, 18, 0, .5); m.box(17.4, 3, 34, "#33485A", -77.6, 38, 0); m.box(8, 12, 9, OR, -88, 44, 0, .4); m.box(120, 2, 4, SARI, 4, 37.6, 0); m.cyl(.7, 14, WHITE, 78, 20, 0, 6); [m.blob(5, KOPUK, 101+3*i, .4, s*(5+4*i), .15, 0, (1.7, .5, 1)) for i in (0, -1, -2) for s in (-1, 1)]; return m
def deniz_platformu():
    m = C("deniz_platformu", "Deniz platformu", 6500); [m.lathe([(0, 7), (4, 5.4), (46, 5.4)], SARI, x, 0, z, 12) for x in (-34, 34) for z in (-24, 24)]; [m.tube([(-34, 14 if s < 0 else 40, z), (34, 40 if s < 0 else 14, z)], 1.6, SARI, 6) for s in (-1, 1) for z in (-24, 24)]; m.box(96, 9, 70, "#5F6E7A", 0, 44, 0, .6); m.box(98, 1.6, 72, OR, 0, 53, 0); lattice(m, -8, 0, 66, 13, KIRM, 54, .7, 7); m.box(6, 5, 6, KIRM, -8, 118, 0)
    for x, z, w, h, d, c in ((30, 16, 26, 16, 20, "#E3E6E8"), (30, -14, 22, 10, 18, MAVI), (-36, 18, 18, 12, 20, "#E3E6E8"), (-38, -14, 16, 8, 22, YESIL_)): m.box(w, h, d, c, x, 54.6, z, .4); [m.box(2.2, 2, .4, "#FFE2A0", x-w/2+4+5*i, 54.6+h*.5, z+d/2+.1) for i in range(int(w/5))]
    m.lathe([(70.6, 13), (72, 13)], "#3E6F64", 34, 0, 12, 18); m.tube([(-46, 56, 30), (-84, 92, 40)], 1.3, SARI, 5); m.lathe([(0, 2.4), (5, 3.4), (13, .3)], ["#FFB347", "#FFE08A"], -84, 92, 40, 8); m.tube([(44, 56, -28), (44, 84, -28), (78, 98, -10)], 1.2, SARI, 5); m.tube([(78, 98, -10), (78, 70, -10)], .25, INK, 4); [m.blob(3, KOPUK, x+8*math.cos(a), .3, z+8*math.sin(a), .15, 0, (1.4, .5, 1)) for x in (-34, 34) for z in (-24, 24) for a in (0, 1.6, 3.1, 4.7)]; return m
def uc_direkli():
    """Üç direkli eski yelkenli."""
    m = C("uc_direkli", "Üç direkli yelkenli", 4200); govde(m, 92, 17, 11, "#5B3A28", "#3E2A20"); m.box(80, .9, 15.4, IS, -3, 10.4, 0); m.box(18, 6, 15, "#6E4630", -36, 10, 0, .3); m.box(84, .7, 17.4, "#E0B45C", -4, 8.6, 0); m.tube([(44, 13, 0), (66, 22, 0)], [.9, .4], IS2, 6)
    for x, H, w in ((-26, 52, 22), (2, 64, 28), (27, 54, 24)):
        m.cyl(.9, H, IS2, x, 10, 0, 7, r2=.4)
        for y, h, q in ((16, .24, 1.0), (16+H*.27, .22, .82), (16+H*.51, .18, .62), (16+H*.70, .12, .42)): W_, h_ = w*q, H*h; n = 5; m.tube([(x+.6, y+h_, -W_/2-1), (x+.6, y+h_, W_/2+1)], .35, IS2, 5); [m.rings([[(x+1.0+3.0*math.sin(math.pi*(i+a)/n)*s_+d, y+h_*b, W_*((i+a)/n-.5)) for a, b, s_ in ((0, 0, .55), (0, .5, 1.0), (0, 1, .25))]+[(x+1.0+3.0*math.sin(math.pi*(i+a)/n)*s_+d, y+h_*b, W_*((i+a)/n-.5)) for a, b, s_ in ((1, 1, .25), (1, .5, 1.0), (1, 0, .55))] for d in (0, .3)], ["#F6EFDC", "#EADFC4"][i % 2]) for i in range(n)]
        m.prism([(x+.2, 10+H), (x-6, 10+H+.8), (x+.2, 10+H+2.2)], .2, KIRM, "z", -.1)
    for a, b in (((62, 20.4, 0), (28, 52, 0)), ((54, 17.2, 0), (28, 40, 0))): m.rings([[(p[0], p[1], z) for p in ((a[0], a[1], 0), (b[0]+1, a[1]-1, 0), (b[0]+1, b[1], 0))] for z in (-.2, .2)], "#F6EFDC")
    [m.blob(3, KOPUK, 48+3*i, .3, s*(3+3*i), .15, 0, (1.6, .5, 1)) for i in (0, -1, -2) for s in (-1, 1)]; return m
def dalgakiran_feneri():
    m = C("dalgakiran_feneri", "Dalgakıran feneri", 5000); R = m.rnd; [m.blob(R.uniform(4, 7), ["#9A9890", "#7F7D76", "#B2B0A6"], -96+7.4*i+R.uniform(-2, 2), 1.4, R.choice([-9, 9])+R.uniform(-2, 2), .22, 0, (1.2, .8, 1)) for i in range(20) for _ in range(2)]; m.box(150, 6, 13, BETON, -22, 0, 0, .4); m.box(150, 2.6, 1.6, BETON2, -22, 6, -5.6); m.lathe([(0, 21), (7, 17)], BETON, 62, 0, 0, 14); r = lambda t: 7.2-2.6*t; H = 58; n = 6; [m.lathe([(7+H*i/n, r(i/n)), (7+H*(i+1)/n, r((i+1)/n))], [YESIL_, WHITE][i % 2], 62, 0, 0, 16) for i in range(n)]; T = 7+H; m.lathe([(T, 4.8), (T+1, 7), (T+2, 7)], WHITE, 62, 0, 0, 16); m.lathe([(T+2, 3.6), (T+9, 3.6)], "#FFE08A", 62, 0, 0, 12); m.lathe([(T+9, 5), (T+10, 5), (T+14, .3)], YESIL_, 62, 0, 0, 12); m.tube([(62+6.6*math.cos(a), T+4.8, 6.6*math.sin(a)) for a in [2*math.pi*i/14 for i in range(14)]], .18, INK, 4, closed=True); [m.box(1.2, 5, 1.2, SARI, -88+16*i, 6, 4.6) for i in range(9)]; return m
def balon_lmn():
    m = C("balon_lmn", "Turuncu çizgili balon", 1200); n = 16; L = [(4, .9), (7, 3.0), (11, 5.4), (15, 6.6), (19, 6.4), (22, 4.6), (23.6, 2.0), (24, .2)]; m.rings([[(r*math.cos(2*math.pi*i/n), y, -r*math.sin(2*math.pi*i/n)) for i in range(n)] for y, r in L], [[(OR if (i//2) % 2 else MAVI) if j not in (3, 4) else WHITE if (i//2) % 2 else SARI for i in range(n)] for j in range(len(L)-1)]); m.box(2.0, 1.5, 2.0, "#9A6A3C", 0, 0, 0, .1); m.box(2.2, .2, 2.2, "#5B3A2A", 0, 1.5, 0, .05); [m.tube([(sx*.95, 1.6, sz*.95), (sx*.7, 4.2, sz*.7)], .05, DARK, 4) for sx in (-1, 1) for sz in (-1, 1)]; m.lathe([(0, .2), (.8, .35), (1.4, .05)], "#FFB040", 0, 2.4, 0, 6); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (dag_liman, dev_vincler, dev_gemi, liman_sehri, kuleli_kopru, deniz_turbin, kuru_havuz, kure_gemi, deniz_platformu, uc_direkli, dalgakiran_feneri, balon_lmn)]
