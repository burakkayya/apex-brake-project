"""Çölün ufku: kumul denizi, kaya masaları, dev kemer, vaha, kerpiç şehir, petrol sahası, kayaya oyulmuş tapınak, güneş kulesi, deve kervanı, kum fırtınası duvarı, balon."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from kum import *
C = lambda k, t, lim=5000: M(k, t, "manzara", "solid", lim)
KZ = (("#C9683C", "#D98A52", "#BF6238", "#E0A06A"), ("#A04A2C", "#B5552F", "#8E3F26", "#C9683C"), ("#D98A52", "#E0A06A", "#CF7A46"))
def uhurma(m, h, x, z, y=0, n=7):   # uzakta sade hurma
    m.tube([(x, y, z), (x+.05*h, y+h*.96, z)], [.045*h, .025*h], "#7A5A3E", 5); R = m.rnd; tx, ty = x+.05*h, y+h*.95
    for i in range(n): a = 2*math.pi*i/n+R.uniform(-.2, .2); L = h*.42; c, s = math.cos(a), math.sin(a); m.tube([(tx, ty, z), (tx+c*L*.55, ty+h*.10, z+s*L*.55), (tx+c*L, ty-h*.10, z+s*L)], [.03*h, .05*h, .006*h], "#4F7A30" if i % 2 else "#3E6426", 3)
def kumul_deniz():
    m = C("kumul_deniz", "Kumul denizi", 5200)
    def f(x, z): e = min(1, max(0, 1-(abs(x)/330)**4))*min(1, max(0, 1-(abs(z)/170)**4)); t = z+34*math.sin(x*.012)+14*math.sin(x*.031+1); k = (t/62) % 1; dal = k/.72 if k < .72 else (1-k)/.28; return e*(18+34*math.exp(-((z+60)/110)**2)+(26+10*math.sin(x*.017+2))*dal**1.3)
    arazi(m, f, 660, 340, 62, 38, lambda y, s, x, z, R: R.choice(["#EDC687", "#E6B870", "#F1CF97"]) if s < .16 else R.choice(["#D49C50", "#C98F46", "#DDAA5E"]), .22); return m
def dag_col(): return dag("dag_col", "Uzak kızıl sıradağ", 77, 720, 260, 170, [(.16, .5, .6, .26), (.36, .5, 1.0, .28), (.58, .5, .78, .28), (.80, .5, .92, .24)], 66, 30, .60, KZ)
def masa_dag():
    """Düzlükte yükselen üç kaya masası."""
    m = C("masa_dag", "Kaya masaları", 6500)
    for x, z, rx, rz, h, s in ((-92, 0, 46, 34, 92, .86), (6, -30, 58, 40, 118, .88), (104, 6, 34, 28, 80, .84), (62, 26, 9, 8, 70, .7), (-30, 34, 12, 10, 46, .7)): katman(m, rx, rz, h, x, z, 0, 26 if rx > 20 else 12, 9, KIZIL, s, etek=.55, jit=.13)
    return m
def kemer_dev(): m = C("kemer_dev", "Dev kaya kemeri", 2600); kemer(m, 120, 84, 20, 24, n=20, kalin=1.8); [katman(m, 24, 20, h, x, 2, 0, 18, 7, KIZIL, .80, etek=.4) for x, h in ((-82, 46), (88, 38))]; [m.blob(R_, KIZIL, x, 2, z, .2, 0, (1.3, .8, 1), flat=0) for R_, x, z in ((8, -34, 14), (6, 28, 18), (5, 4, -16))]; return m
def vaha_dev():
    m = C("vaha_dev", "Vaha kasabası", 7500); R = m.rnd; m.prism([(96*math.cos(a)*(1+.07*math.sin(3*a)), 40*math.sin(a)*(1+.07*math.sin(2*a))) for a in [2*math.pi*i/24 for i in range(24)]], 1.0, "#E6B870", "y", 0); m.prism([(52*math.cos(a)*(1+.08*math.sin(3*a)), 15*math.sin(a)+16) for a in [2*math.pi*i/20 for i in range(20)]], .8, "#2FA9B0", "y", .6)
    for i in range(20):
        x = -78+8.2*i+R.uniform(-2, 2); z = -14+R.uniform(-10, 6); w, h = R.uniform(9, 14), R.uniform(8, 17); c = R.choice([KIREC, "#EBD3A8", KER, "#E3C08A"]); m.box(w, h, w*.9, c, x, 0, z, .6); m.box(w*.8, .8, w*.7, shade(c, .85), x, h, z); [m.box(1.2, 2.0, .3, "#4A3222", x+q*w*.26, h*k, z+w*.45) for q in (-1, 0, 1) for k in (.3, .65)]; i % 4 == 0 and kubbe(m, w*.42, x, h, z, TURK if i % 8 else KIREC, k=1.1, n=10)
    m.box(7, 34, 7, KIREC, 20, 0, -20, .5); m.box(9, 1.4, 9, TURK, 20, 28, -20); kubbe(m, 3.6, 20, 34, -20, TURK, k=1.3, n=10); [uhurma(m, R.uniform(13, 21), x, z) for x, z in [(R.uniform(-84, 84), R.choice([R.uniform(2, 6), R.uniform(30, 34)])) for _ in range(26)]]; return m
def kerpic_sehir():
    """Surlu, kuleli kerpiç şehir: tepeye tırmanan evler."""
    m = C("kerpic_sehir", "Surlu kerpiç şehir", 7500); R = m.rnd; T = lambda x, z: 30*max(0, 1-math.hypot(x/92, (z+6)/50))
    for i in range(64):
        a, q = R.uniform(0, 6.28), R.uniform(0, .86)**.7; x, z = 84*q*math.cos(a), 38*q*math.sin(a)-6; w, h = R.uniform(9, 15), R.uniform(9, 19); y = T(x, z); c = R.choice([KER, "#C99C60", "#E3C08A", "#B8854A", "#D6A863"]); m.box(w, h+y, w*.9, c, x, 0, z, .5); m.box(w*.84, .7, w*.75, shade(c, .84), x, h+y, z); [m.box(1.2, 1.9, .3, "#4A3222", x+k*w*.27, y+h*j, z+w*.45) for k in (-1, 0, 1) for j in (.35, .7)]
    for i in range(9):
        a = math.pi*(1+i/8) if 0 else math.pi*i/8; x, z = -100*math.cos(a), 46*math.sin(a)*.9; m.cyl(6.4, 24, KER2, x, 0, z, 9, r2=5.2); [m.box(1.8, 2.2, 1.8, KER2, x+4.4*math.cos(b), 24, z+4.4*math.sin(b)) for b in [2*math.pi*k/6 for k in range(6)]]
        if i < 8: b = math.pi*(i+1)/8; x2, z2 = -100*math.cos(b), 46*math.sin(b)*.9; L = math.hypot(x2-x, z2-z); m.X.append(m.at((x+x2)/2, 0, (z+z2)/2, ry=-math.degrees(math.atan2(z2-z, x2-x))).a); m.X[-1] = m.X[-2] @ m.X[-1]; m.box(L, 16, 4, "#C99C60"); [m.box(2.2, 2, 4.2, "#C99C60", -L/2+L*(k+.5)/7, 16, 0) for k in range(7)]; m.X.pop()
    m.box(10, 58, 10, "#D6A863", 6, 0, -8, .6); m.box(12.5, 2, 12.5, KER2, 6, 46, -8); kubbe(m, 5.4, 6, 58, -8, TURK, k=1.25, n=10); [kubbe(m, r, x, T(x, z)+h, z, k, k=1.1, n=10) for x, z, r, h, k in ((-34, -4, 9, 16, KIREC), (40, -2, 10, 15, TURK))]; return m
def petrol_ufuk():
    m = C("petrol_ufuk", "Petrol sahası", 6500); R = m.rnd
    for x, z, H in ((-70, 0, 62), (0, -20, 76), (72, 4, 58)):
        m.box(20, 6, 20, "#5B646D", x, 0, z); w = lambda t: 8-6*t
        for sx in (-1, 1):
            for sz in (-1, 1): m.tube([(x+sx*8, 6, z+sz*8), (x+sx*2, H, z+sz*2)], .5, "#C8332B", 5)
        for i in range(6):
            for k in range(4):
                with m.at(x, 0, z, ry=90*k): a, b = w(i/6), w((i+1)/6); y0, y1 = 6+(H-6)*i/6, 6+(H-6)*(i+1)/6; m.tube([(-a, y0, a), (b, y1, b)], .26, WHITE if i % 2 else "#C8332B", 4); m.tube([(a, y0, a), (-b, y1, b)], .26, WHITE if i % 2 else "#C8332B", 4)
        m.box(6, 2, 6, YEL, x, H, z)
    for x, z, r, h in ((-36, 10, 11, 13), (-108, 6, 12, 14), (34, 12, 12, 12), (108, 10, 10, 15)): m.cyl(r, h, "#E3E6E8", x, 0, z, 18); m.lathe([(0, r), (2.4, .5)], "#C9CED4", x, h, z, 18); m.cyl(r+.15, 1.4, "#E8622A", x, h*.6, z, 18); m.cyl(r*.99, .1, "#C9CED4", x, h-.1, z, 18)
    m.lathe([(0, 1.6), (48, .9)], "#8A929B", 140, 0, -6, 8); m.lathe([(0, .8), (5, 3.0), (11, 1.6), (16, .2)], ["#FFB02E", "#FF7A1C", "#FFD060"], 140, 48, -6, 7); [m.lathe([(-150, .9), (150, .9)], c, 0, 3, z, 6, "x") for z, c in ((26, "#B9632F"), (29, "#C9CED4"))]; return m
def kaya_tapinak():
    """Kızıl yamaca oyulmuş sütunlu cephe."""
    m = C("kaya_tapinak", "Kayaya oyulmuş tapınak", 6500); c, d = "#D98A52", "#C0703E"
    for x, rx, rz, h, z in ((-58, 40, 26, 74, -10), (58, 42, 27, 82, -12), (0, 46, 24, 96, -26)): katman(m, rx, rz, h, x, z, 0, 22, 8, KIZIL, .84, etek=.30, jit=.12)
    m.box(54, 62, 10, c, 0, 0, 2, .8); m.box(60, 3, 14, d, 0, 0, 3); m.box(48, 24, 1, "#4A2618", 0, 3, 6.9)
    for i in range(6): x = -20+8*i; m.lathe([(0, 2.2), (1.4, 2.2), (1.6, 1.7), (22, 1.5), (23, 2.3), (24.4, 2.3)], [d, d, c, c, d], x, 3, 9.4, 10)
    m.box(54, 4, 7, d, 0, 27.4, 8.4, .4); m.prism([(-25, 31.4), (25, 31.4), (0, 40)], 6, c, "z", 5.6, .4); m.box(9, 14, 1, "#2E170E", 0, 3, 7.6)
    for x in (-18, 18): m.box(12, 16, 5, c, x, 40, 7, .4); m.box(14, 2, 6.4, d, x, 56, 7); [m.lathe([(0, .9), (14, .8)], d, x+q, 41, 9.8, 8) for q in (-4.6, 4.6)]; m.box(4, 9, .6, "#4A2618", x, 41, 9.3)
    m.lathe([(0, 7.4), (14, 7.0), (15, 8.4), (16.5, 8.4), (24, 1.0), (28, .8)], [c, d, d, d, c], 0, 40, 7, 14); m.blob(2.0, c, 0, 69, 7, 0, 1); m.box(5, 9, .6, "#4A2618", 0, 41, 13.8); [m.box(26-2*i, 1.0, 2.2, d, 0, 0+1.0*i, 16-2.0*i) for i in range(3)]; return m
def gunes_kulesi():
    """Aynalı güneş kulesi."""
    m = C("gunes_kulesi", "Güneş kulesi ve ayna tarlası", 6000); m.lathe([(0, 9), (96, 5.4)], WHITE, 0, 0, -20, 14); [m.cyl(6.6, 3, "#E8622A", 0, y, -20, 14) for y in (30, 60)]; m.box(15, 16, 15, "#3A4047", 0, 94, -20, .8); m.box(11, 11, 15.6, "#FFE9A8", 0, 96.5, -20); m.cyl(.5, 14, STEEL, 0, 110, -20, 6)
    for r in range(6):
        for i in range(17):
            a = math.pi*(.04+.92*i/16); q = 44+16*r; x, z = q*math.cos(a)*1.15, -16+q*math.sin(a)*.62; h = 7
            with m.at(x, 0, z, ry=math.degrees(math.atan2(-x, -20-z))): m.box(.7, h*.6, .7, STEEL); m.prism([(-3.4, 3.0), (2.6, 6.2), (2.4, 6.6), (-3.6, 3.4)], 8.6, "#8FC0E4", "x", -4.3)
    return m
def deve_kervani():
    m = C("deve_kervani", "Kumul sırtında deve kervanı", 6500); H = lambda x, z: 26*max(0, 1-(x/100)**2)**.8*max(0, 1-abs(z)/(30 if z > 0 else 46))**1.15; kumul_ = arazi(m, H, 200, 92, 30, 18, lambda y, s, x, z, R: R.choice(["#EDC687", "#E6B870", "#F1CF97"]) if s < .10 else R.choice(["#D49C50", "#DDAA5E", "#CF9648"]), .2)
    [deve(m, x, 0, H(x, 0)-1.0, 3.0, 90, c, y) for x, c, y in ((-44, "#8A5E38", "#A5322B"), (-26, "#9A6A3C", TURK), (-8, "#8A5E38", "#E8622A"), (10, "#9A6A3C", "#A5322B"), (28, "#8A5E38", TURK))]
    with m.at(42, H(42, 0)-.6, 0, k=3): person(m, 0, 0, 0, "#2C64B8", hat=KIREC, ry=90)
    return m
def firtina_duvari():
    """Ufukta yükselen kum bulutu (yalnızca manzara)."""
    m = C("firtina_duvari", "Kum fırtınası duvarı", 13000); R = m.rnd; c = ["#DDB07A", "#D3A36A", "#C2905A", "#A8774A"]
    for i in range(34): x = -300+600*(i+.5)/34+R.uniform(-8, 8); t = R.random(); y = 14+118*t*(1-.35*abs(x/300)); r = R.uniform(30, 48)*(1.15-.35*t); m.blob(r, c, x, y, R.uniform(-22, 22)+16*(1-t), .045, 2, (1.15, .95, .9), flat=0)
    m.box(560, 40, 30, "#B07A46", 0, 0, -10); return m
def balon_col():
    m = C("balon_col", "Sıcak hava balonu", 1200); n = 16; L = [(4, .9), (7, 3.0), (11, 5.4), (15, 6.6), (19, 6.4), (22, 4.6), (23.6, 2.0), (24, .2)]; m.rings([[(r*math.cos(2*math.pi*i/n), y, -r*math.sin(2*math.pi*i/n)) for i in range(n)] for y, r in L], [[(TURK if (i//2+j) % 2 else "#E8622A") if j != 3 else KIREC for i in range(n)] for j in range(len(L)-1)]); m.box(2.0, 1.5, 2.0, "#9A6A3C", 0, 0, 0, .1); m.box(2.2, .2, 2.2, "#5B3A2A", 0, 1.5, 0, .05); [m.tube([(sx*.95, 1.6, sz*.95), (sx*.7, 4.2, sz*.7)], .05, DARK, 4) for sx in (-1, 1) for sz in (-1, 1)]; m.lathe([(0, .2), (.8, .35), (1.4, .05)], "#FFB040", 0, 2.4, 0, 6); return m
ALL = [kumul_deniz, dag_col, masa_dag, kemer_dev, vaha_dev, kerpic_sehir, petrol_ufuk, kaya_tapinak, gunes_kulesi, deve_kervani, firtina_duvari, balon_col]
