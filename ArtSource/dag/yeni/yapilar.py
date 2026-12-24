"""Dağ Geçidi yapıları: taş ve ahşap dağ mimarisi, geçit hanı, tünel evi, teleferik, verici, manastır. Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from kis import warm, stones, face, yere, logs
B = lambda k, t, lim=7000, tough="solid": M(k, t, "bina", tough, lim)
TIRE = "#1E2125"
ARD, KIR, AH, AH2, SV, TAS = "#4A5560", "#A5432E", "#8A5A34", "#6E4528", "#EFE6D4", "#8F9296"
def bacali(m, x, z, h, w=.9, y=0): m.box(w, h, w, TAS, x, y, z, .05); m.box(w+.2, .18, w+.2, "#6D7278", x, y+h, z); m.cyl(.16, .4, "#A3512F", x, y+h+.18, z, 7)
def tasgov(m, W, L, h, y=0, yuz=(0, 1, 3), col="#7E8389"):
    m.box(W, h, L, col, 0, y, 0)
    for i in yuz:
        with face(m, W, L, i): stones(m, (W, L)[i % 2], h, 0, y)
def cicek(m, x, y, z, w=1.1, col="#D8364A"): m.box(w, .22, .26, AH2, x, y, z); [m.blob(.13, [col, shade(col, 1.15)], x-w/2+w*(i+.5)/5, y+.28, z+.03, .12, 0) for i in range(5)]
def saray(m, W, y, z, d=1.2, col=AH):
    """Uzun ahşap balkon, oyma korkuluk."""
    m.box(W, .16, d, AH2, 0, y, z+d/2); m.box(W, .10, .10, col, 0, y+1.0, z+d-.06); n = int(W/.32); [m.box(.15, .84, .05, [col, shade(col, 1.1)][i % 2], -W/2+W*(i+.5)/n, y+.16, z+d-.06) for i in range(n)]
def gecit_hani():
    """Geçidin iki katlı hanı: taş zemin, ahşap üst kat, çiçekli balkon."""
    m = B("gecit_hani", "Geçit hanı", 9000); W, L = 11, 8; tasgov(m, W, L, 3.0); m.box(W+.3, 5.4, L+.3, SV, 0, 3.0, 0); m.box(W+.4, 2.6, L+.4, AH, 0, 5.8, 0); [m.box(W+.44, .05, L+.44, AH2, 0, 5.9+.42*k, 0) for k in range(6)]; cati(m, W+.4, L+.4, 8.4, 3.0, ARD, AH, 1.2, 1.1, .2, sirt="z")
    with m.at(z=L/2):
        door(m, 0, 1.7, 2.4, "#4A2C1C"); [warm(m, x, .9, 1.4, 1.3, .1, shut="#2E6B4F") for x in (-3.8, 3.8)]; m.prism([(-1.7, 2.7), (1.7, 2.7), (0, 3.5)], 1.2, KIR, "z", .1)
    with m.at(z=L/2+.2):
        for y, h in ((3.05, 1.5), (5.85, 1.5)): saray(m, 10.4, y, 0); [warm(m, x, y+.75, 1.1, h, shut="#2E6B4F") for x in (-3.8, 0, 3.8)]; [cicek(m, x, y+1.0, 1.22, 1.8) for x in (-3.6, 0, 3.6)]
        warm(m, 0, 8.9, 1.2, 1.2)
    for i in (1, 3):
        with face(m, W+.4, L+.4, i): [warm(m, x, y, 1.0, 1.3, shut="#2E6B4F") for x in (-2.3, 2.3) for y in (3.8, 6.4)]
    bacali(m, 3.2, -1.5, 4.4, y=8.4); flagpole(m, -6.4, 0, 4.2, 6.2, KIR, 1.5, .9); [m.cyl(.55, .1, "#A9763F", x, .75, 6.6, 9) or m.cyl(.09, .75, AH2, x, 0, 6.6, 6) for x in (-3.4, 3.4)]; return m
def ciftlik():
    """Geniş saçaklı yayla evi, damında taş."""
    m = B("yayla_evi", "Yayla evi", 8000); W, L = 9, 7.4; tasgov(m, W, L, 1.5); logs(m, W-.2, L-.2, 1.5, 2.7, r=.17, col=AH); cati(m, W, L, 4.2, 2.2, "#7A6A58", AH, 1.3, 1.0, sirt="z"); R = m.rnd
    [m.blob(.24, KAYA, s*(1.4+1.3*i), 4.2+2.2-.489*(1.4+1.3*i)+.35, -3+2.0*j, .14, 0, (1.2, .7, 1)) for s in (-1, 1) for i in range(3) for j in range(4)]
    with m.at(z=L/2): door(m, 1.9, 1.1, 2.0, "#2E6B4F", y=1.5); [warm(m, x, 2.3, 1.1, 1.0, shut=KIR) for x in (-2.6, -.4)]; [cicek(m, x, 2.0, .2) for x in (-2.6, -.4)]; [m.box(1.6, .38*(3-i), .34, TAS, 1.9, 0, .5+.34*i) for i in range(4) if i < 3]; warm(m, 0, 4.7, .9, .8)
    ist(m, 2.4, .15, 4, 6, -5.6, .5, "z"); bacali(m, -2.2, -1.4, 3.2, .8, 4.2); m.box(2.4, .5, .8, "#7A5230", 3.0, 0, 5.4); m.box(2.2, .08, .6, "#3E93A8", 3.0, .46, 5.4); m.lathe([(0, .12), (1.3, .10)], AH2, 4.4, 0, 5.4, 6); m.tube([(4.4, 1.1, 5.4), (3.8, 1.0, 5.4)], .05, STEEL, 5); return m
def tunel_evi():
    """Dağ yamacına açılan yol tüneli ağzı (kenar süsü)."""
    m = B("tunel_agzi", "Taş tünel ağzı", 6400); K = ["#8C9094", "#777B80", "#9DA1A4"]; katman(m, 9.4, 5.0, 9.5, 0, -3.0, 0, 13, 5, K, .72, etek=.2, jit=.12, ust="#6E8A44"); n = 12; r = 3.1; P = [(-5.4, 0), (-r, 0), (-r, 2.6)]+[(-r*math.cos(math.pi*i/n), 2.6+r*math.sin(math.pi*i/n)) for i in range(1, n)]+[(r, 2.6), (r, 0), (5.4, 0), (5.4, 7.2), (-5.4, 7.2)]
    m.prism(P, 1.5, "#A29C8E", "z", 1.6); m.prism([(-r, 0), (r, 0), (r, 2.6)]+[(r*math.cos(math.pi*i/n), 2.6+r*math.sin(math.pi*i/n)) for i in range(1, n)]+[(-r, 2.6)], .1, "#14171B", "z", 1.75)
    for i in range(n+1): a = math.pi*i/n; m.X.append(m.X[-1] @ m.at(-math.cos(a)*(r+.3), 2.6+math.sin(a)*(r+.3), 3.1, rz=90-math.degrees(a)).a); m.box(.72, .7, .34, "#C4BDAC" if i % 2 else "#B2AB9B", 0, -.35, 0, .04); m.X.pop()
    m.box(11.6, .5, 1.9, "#C4BDAC", 0, 7.2, 2.35, .06); [m.box(1.1, 7.2, .5, "#B2AB9B", s*4.7, 0, 3.2, .05) for s in (-1, 1)]; [m.box(.5, .35, .3, "#FFD27A", s*3.9, 4.6, 3.3, .04) for s in (-1, 1)]; [m.box(.9, .45, .04, YEL if (i % 2) else DARK, -2.2+.9*i, 6.25, 3.12) for i in range(6)]
    [cam(m, h, h*.26, x, z, 8.6, 5) for x, z, h in ((-5, -3.4, 4.2), (4.6, -4, 5), (.6, -5, 3.6))]; return m
def teleferik():
    """Alt istasyon: cam cepheli hangar, içinden çıkan halat ve kabin."""
    m = B("teleferik_dag", "Teleferik istasyonu", 8600); W, L = 10, 9; tasgov(m, W, L, 1.6); m.box(W, 4.6, L, "#C9CED2", 0, 1.6, 0); m.prism([(-L/2-.6, 5.8), (L/2+1.8, 7.6), (L/2+1.8, 8.0), (-L/2-.6, 6.3)], W+1.2, KIR, "x", -(W+1.2)/2)
    with m.at(z=L/2): m.box(6.2, 4.4, .14, GLASSB, 1.2, 1.7, .03); [m.box(.14, 4.5, .2, WHITE, -1.9+1.55*i, 1.65, .08) for i in range(5)]; [m.box(6.4, .14, .2, WHITE, 1.2, y, .08) for y in (1.65, 3.8, 6.0)]; door(m, -3.6, 1.2, 2.3, "#23407A", y=1.6); [m.box(1.8, 1.6*(3-i)/3, .4, CONC, -3.6, 0, .3+.4*i) for i in range(3)]
    [m.tube([(x, 6.6, 5.6), (x, 12.4, 13)], .06, DARK, 5) for x in (-1.4, 3.8)]; [m.box(.7, 1.6, .7, STEEL, x, 5.6, 5.2, .05) for x in (-1.4, 3.8)]
    for x, z, y, c in ((-1.4, 9.6, 6.9, YEL), ): m.tube([(x, y+2.85, z), (x, y+2.0, z)], .07, DARK, 5); m.box(2.2, 2.0, 1.9, c, x, y, z, .25); m.box(2.24, .85, 1.94, GLASSB, x, y+.85, z, .1); m.box(1.2, .15, .8, DARK, x, y+2.0, z)
    for i in (1, 3):
        with face(m, W, L, i): [m.box(1.8, 1.5, .10, GLASSB, x, 3.0, .03) or m.box(1.95, .12, .18, WHITE, x, 2.9, .06) for x in (-2.8, 0, 2.8)]
    flagpole(m, 4.8, 7.4, 3.6, 3, "#23407A", 1.2, .7); return m
def verici():
    """Verici istasyonu: bina ve kırmızı beyaz direk."""
    m = B("verici_istasyonu", "Verici istasyonu", 6400, "topple"); m.box(6.4, .3, 5, CONC); m.box(6, 3.0, 4.4, "#D9DCDC", 0, .3, 0, .05); m.box(6.5, .3, 4.9, ARD, 0, 3.3, 0)
    with m.at(z=2.2): door(m, -1.8, 1.0, 2.1, "#23407A", y=.3); [m.box(1.1, .8, .06, GLASSB, x, 1.6, .03) or m.box(1.25, .1, .14, WHITE, x, 1.5, .05) for x in (.2, 1.9)]
    H = 21; [lattice(m, 4.6, -.6, 5.25, 1.7-.3*i, "#D0382B" if i % 2 == 0 else WHITE, y=5.25*i, r=.07) for i in range(4)]; m.cyl(.08, 3.4, WHITE, 4.6, H, -.6, 6); m.blob(.22, "#FF4A3A", 4.6, H+3.5, -.6, 0, 1); [dish(m, 4.6+.5*q, y, .1, r, 20*q) for y, r, q in ((9, 1.0, 1), (12.6, .8, -1), (15.4, .7, 1))]
    dish(m, -1.6, 3.7, -.2, 1.1, 20); acunit(m, 1.6, 3.6, -.6, .9); [m.box(.08, 2, .08, STEEL, x, 0, 4.2) for x in (-3, -1, 1, 3)]; [m.tube([(-3, y, 4.2), (3, y, 4.2)], .025, STEEL, 4) for y in (.5, 1.0, 1.5, 1.95)]; return m
def manastir():
    """Kaya çıkıntısında çan kuleli dağ şapeli."""
    m = B("dag_sapeli", "Kaya üstü şapel", 7600); K = ["#8C9094", "#777B80", "#9DA1A4"]; katman(m, 6.6, 5.4, 4.2, 0, 0, 0, 13, 3, K, .86, etek=.18, jit=.1, ust="#6E8A44"); y = 4.1; m.box(5.2, 3.6, 6.6, SV, .6, y, -.2); m.box(5.4, .5, 6.8, TAS, .6, y, -.2); cati(m, 5.2, 6.6, y+3.6, 2.4, ARD, SV, .4, .3, sirt="z", x=.6, z=-.2)
    m.box(2.2, 7.4, 2.2, SV, -2.6, y, 1.6); m.box(2.5, .3, 2.5, TAS, -2.6, y+5.2, 1.6); m.box(2.5, .3, 2.5, TAS, -2.6, y+7.4, 1.6); m.lathe([(0, 1.75), (.3, 1.6), (3.6, .06)], ARD, -2.6, y+7.7, 1.6, 4, ph=.5); m.blob(.16, YEL, -2.6, y+11.4, 1.6, 0, 1)
    [m.box(1.0, 1.4, .1, "#2A2622", -2.6, y+5.7, 2.72) or m.lathe([(0, .34), (.3, .26), (.62, .12)], "#D9A21E", -2.6, y+5.9, 2.8, 8)]; [warm(m, .6+q, y+1.2, .7, 1.7, 3.1) for q in (-1.6, 1.6)]; m.box(1.3, 2.3, .14, AH2, .6, y+.1, 3.14); m.lathe([(0, .7), (.08, .6)], "#FFD27A", .6, y+4.2, 3.12, 14, "z", capcol="#FFD27A")
    [m.box(1.5, 4.0*(8-i)/8, .5, "#A7A9AA", .8, 0, 4.9+.45*i) for i in range(8)]; cam(m, 4.6, 1.2, 4.6, -1.6, 3.2, 5); return m
def gozetleme():
    """Uçuruma uzanan cam seyir terası."""
    m = B("seyir_cikintisi", "Uçurum seyir terası", 5600, "break"); K = ["#8C9094", "#777B80", "#9DA1A4"]; katman(m, 6, 3.6, 4.6, 0, -2.0, 0, 13, 4, K, .86, etek=.2, jit=.1, ust="#6E8A44"); m.box(9, .3, 7.4, "#5D666E", 0, 4.6, 1.2, .04); m.box(8.7, .06, 7.1, "#9A6A3C", 0, 4.9, 1.2); [m.tube([(s*3.2, 4.6, 4.2), (s*2.4, 1.6, .8)], .16, STEEL, 6) for s in (-1, 1)]
    [m.box(1.36, 1.0, .06, "#A9D3DC", -3.6+1.44*i, 5.0, 4.8) for i in range(6)]; [m.box(.09, 1.15, .09, STEEL, -4.32+1.44*i, 4.95, 4.8) for i in range(7)]; [m.box(.06, 1.0, 1.3, "#A9D3DC", s*4.4, 5.0, 4.0-1.45*i) for s in (-1, 1) for i in range(4)]
    [person(m, x, z, 4.96, arm=a) for x, z, a in ((-3, 4.0, 1), (-1.8, 4.2, 0), (.2, 4.0, 2), (1.5, 4.2, 1), (3.1, 4.0, 0))]; [m.cyl(.07, 1.1, "#23407A", x, 4.95, 4.3, 6) or m.box(.42, .22, .30, STEEL, x, 6.05, 4.35, .04) for x in (-.8, 2.4)]; [m.box(1.4, 4.9*(9-i)/9, .42, "#7A5230", -5.4, 0, -2.4+.42*i) for i in range(9)]; flagpole(m, 4.1, 4.9, -1.9, 3.6, KIR, 1.3, .8); return m
def servis():
    m = B("dag_garaji", "Dağ yolu garajı", 6400); W, L = 11, 7; tasgov(m, W, L, 1.2); m.box(W, 3.2, L, "#D8962E", 0, 1.2, 0); m.prism([(-L/2-.5, 4.3), (L/2+1.0, 5.1), (L/2+1.0, 5.4), (-L/2-.5, 4.6)], W+.8, ARD, "x", -(W+.8)/2)
    with m.at(z=L/2):
        for x in (-3.2, 1.0): m.box(3.4, 3.3, .1, "#22262B", x, 0, .06); [m.box(3.5, .28, .12, "#C9CED2" if k % 2 else "#B4BABF", x, 2.4+.3*k, .10) for k in range(3)]; m.box(3.7, .2, .2, WHITE, x, 3.3, .1)
        door(m, 4.2, 1.1, 2.2, "#23407A"); m.box(9.8, .7, .12, "#23407A", 0, 3.75, .06); chev(m, 9.2, .5, 0, 3.85, .14, YEL, 12, .03)
    [m.lathe([(0, .42), (.24, .42)], TIRE, 6.2, .25*i, 2.6, 12, capcol="#3A4047") for i in range(4)]; m.box(1.4, 1.0, .7, KIR, 6.3, 0, 1.0, .05); [m.cyl(.28, .85, ["#23407A", YEL][i], -6.3, 0, 2.6-.7*i, 9) for i in (0, 1)]; dish(m, 3.6, 5.2, -.4, .5); return m
def tribun_dag():
    """Yamaca oturan taş basamaklı tribün."""
    m = B("tribun_dag", "Yamaç tribünü", 9000, "break"); [m.box(12.6, .42*(i+1), .92, ["#9A9C9A", "#8B8E8D"][i % 2], 0, 0, 1.9-.9*i, .03) for i in range(6)]; R = m.rnd
    for i in range(6):
        for k in range(15): R.random() < .72 and sitter(m, -5.9+.84*k, .42*(i+1), 1.9-.9*i)
    [m.box(.2, 6.0, .2, STEEL, x, 0, -3.3) for x in (-6, -2, 2, 6)]; m.prism([(-3.7, 5.9), (1.9, 5.0), (1.9, 5.2), (-3.7, 6.2)], 13, KIR, "x", -6.5); [m.prism([(-3.71, 6.2), (1.91, 5.2), (1.91, 5.26), (-3.71, 6.26)], 1.3, WHITE, "x", -5.2+2.6*i-.0) for i in range(4)]; [m.tube([(x, 6.0, -3.3), (x, 5.2, 1.7)], .06, STEEL, 5) for x in (-6, -2, 2, 6)]
    m.box(12.8, .9, .16, "#23407A", 0, 0, 2.55); chev(m, 12, .55, 0, .17, 2.65, YEL, 13, .03); [flagpole(m, x, 6.0, -3.4, 2.2, c, 1.1, .65) for x, c in ((-6, YEL), (-2, KIR), (2, YEL), (6, KIR))]; return m
def kablo_evi():
    """Çelik ayaklı su deposu ve pompa evi."""
    m = B("su_kulesi_dag", "Dağ su deposu", 4200, "topple"); [m.tube([(sx*2.0, 0, sz*2.0), (sx*1.5, 6.5, sz*1.5)], .13, STEEL, 6) for sx in (-1, 1) for sz in (-1, 1)]
    for k in range(4):
        with m.at(ry=90*k): m.tube([(-2.0, .1, 2.0), (1.75, 3.2, 1.75)], .05, STEEL, 4); m.tube([(1.75, 3.2, 1.75), (-1.5, 6.4, 1.5)], .05, STEEL, 4); m.box(3.5, .12, .12, STEEL, 0, 3.2, 1.75)
    m.lathe([(0, 2.4), (.2, 2.5), (3.2, 2.5), (3.3, 2.7), (5.0, .1)], ["#5B4632", "#A5733E", ARD, ARD], 0, 6.5, 0, 14); [m.lathe([(y, 2.54), (y+.1, 2.54)], DARK, 0, 6.5, 0, 14) for y in (.6, 1.5, 2.4)]; m.box(2.4, 2.2, 2.0, SV, 3.4, 0, .6); cati(m, 2.4, 2.0, 2.2, .9, KIR, SV, .25, .25, x=3.4, z=.6, sirt="z"); m.box(.8, 1.7, .08, "#2E6B4F", 3.4, 0, 1.63); m.tube([(0, 6.5, 0), (0, .5, 0), (2.2, .5, .4)], .14, "#3E6E8E", 7); return m
def dag_oteli():
    """Yamaçta kademeli dağ oteli."""
    m = B("dag_oteli", "Zirve oteli", 10500); 
    for i, (W, L, h, y) in enumerate(((15, 9, 3.2, 0), (13.4, 8.2, 3.0, 3.2), (11, 7.4, 3.0, 6.2))): tasgov(m, W, L, h, y) if i == 0 else m.box(W, h, L, [AH, SV][i % 2], 0, y, -.6*i)
    cati(m, 11, 7.4, 9.2, 3.6, ARD, SV, 1.3, 1.1, .2, z=-1.2); [m.prism([(s*6.7, 6.2), (s*5.4, 6.2), (s*5.4, 7.4)], 8.4, ARD, "z", -4.8) for s in (-1, 1)]
    with m.at(z=4.5): [m.box(1.9, 2.0, .1, "#FFD98A", x, .7, .1) or m.box(2.1, .14, .2, AH2, x, .6, .14) or m.box(.1, 2.0, .16, AH2, x, .7, .14) for x in (-5.8, -3.2, 3.2, 5.8)]; door(m, 0, 2.2, 2.6, "#4A2C1C"); m.box(4, .2, 2.2, ARD, 0, 2.9, 1.0); [m.box(.18, 2.9, .18, AH2, s*1.8, 0, 1.9) for s in (-1, 1)]
    with m.at(z=3.5): saray(m, 12.8, 3.3, 0, 1.0); [warm(m, x, 4.1, 1.2, 1.6) for x in (-5, -2.5, 0, 2.5, 5)]; [cicek(m, x, 4.3, 1.05, 2.0, "#E8622A") for x in (-4.8, -1.6, 1.6, 4.8)]
    with m.at(z=2.5): saray(m, 10.4, 6.3, 0, .9); [warm(m, x, 7.0, 1.1, 1.5, shut=KIR) for x in (-3.8, -1.3, 1.3, 3.8)]
    with m.at(z=2.5): warm(m, 0, 9.9, 1.4, 1.4)
    bacali(m, -3.4, -2, 5, 1.1, 9.0); flagpole(m, 0, 13.0, 1.4, 2.6, KIR, 1.2, .7); [cam(m, 3.4, .9, s*8.6, 3.2, 0, 4) for s in (-1, 1)]; return m
def dagci_barinak():
    """Kırmızı kepenkli sac kaplı zirve barınağı."""
    m = B("dagci_barinagi", "Dağcı barınağı", 4600, "break"); m.box(7.0, .8, 5.4, TAS, 0, 0, 0, .1); m.box(5.6, 2.9, 4.2, "#C4392B", 0, .8, 0); [m.box(5.66, .05, 4.26, "#9E2C21", 0, 1.1+.45*i, 0) for i in range(6)]; cati(m, 5.6, 4.2, 3.7, 2.0, "#C9CED2", "#C4392B", .5, .5, kiremit=False, sirt="z")
    with m.at(z=2.1): door(m, 0, 1.1, 2.0, WHITE, y=.8); [warm(m, x, 1.6, .9, .9, shut=WHITE) for x in (-1.8, 1.8)]; m.box(1.6, .4, .6, CONC, 0, 0, .9); m.box(.9, .9, .06, WHITE, 0, 4.1, .05); m.box(.64, .2, .04, "#C4392B", 0, 4.45, .10); m.box(.2, .64, .04, "#C4392B", 0, 4.23, .10)
    solar(m, -1.4, 4.6, .4, 1) if 0 else m.cyl(.1, 1.4, STEEL, 1.8, 4.6, -.6, 6); flagpole(m, 3.0, .8, 2.0, 4.2, YEL, 1.1, .7); [m.tube([(-3.1+.3*i, .8, 2.3), (-2.9+.3*i, 2.5, 2.12)], .03, YEL, 4) for i in range(3)]; return m
def peynirci():
    """Yayla peynircisi: taş ev, tahta tekerlek peynirler."""
    m = B("peynirci", "Yayla peynircisi", 6400); W, L = 7, 6; tasgov(m, W, L, 3.2); cati(m, W, L, 3.2, 2.6, KIR, AH, .7, .7, sirt="z")
    with m.at(z=L/2+.1): door(m, -1.9, 1.1, 2.1, AH2); m.box(3.2, 1.4, .1, "#3A2A20", 1.2, 1.1, .02); m.box(3.4, .12, .8, "#A9763F", 1.2, 1.0, .35); [m.lathe([(0, .30), (.22, .30)], "#F2C14A" if i % 2 else "#E6A93A", .1+.72*i, 1.12, .4, 12, capcol="#F6D777") for i in range(4)]; awning(m, 1.2, 2.8, 3.8, 1.2, .5, "#2E6B4F", WHITE, 7); warm(m, 0, 3.9, .9, .9)
    [m.lathe([(-.18, .85), (.18, .85)], "#F2C14A", 4.6, .85, 2.0, 18, "z", capcol="#F6D777")]; m.prism([(4.3, .55), (5.3, .9), (5.3, .2)], .4, "#B8863A", "z", 1.8) if 0 else None; bacali(m, 2.0, -1.2, 3.2, .8, 3.2); [m.lathe([(0, .3), (.1, .34), (.75, .24), (.9, .3)], "#B9C0C6", -4.4, 0, 2.4-.7*i, 9) for i in (0, 1)]; return m
def kopru_ofisi():
    """Yol bakım istasyonu: tuz silosu ve kürek kamyonu alanı."""
    m = B("yol_bakim", "Yol bakım istasyonu", 5600); m.box(7, 3.4, 5, "#E8622A", -1.4, 0, 0, .04); m.box(7.4, .3, 5.4, ARD, -1.4, 3.4, 0)
    with m.at(z=2.5): m.box(3.4, 2.9, .1, "#22262B", -2.6, 0, .02); [m.box(3.4, .07, .06, "#4A5058", -2.6, .35+.42*i, .08) for i in range(6)]; door(m, .6, 1.0, 2.1, WHITE); m.box(1.0, .8, .06, GLASSB, 1.6, 1.5, .02) if 0 else None; chev(m, 6.4, .4, -1.4, 3.0, .04, YEL, 9, .03)
    m.lathe([(0, .35), (1.2, 1.6), (6.2, 1.6), (7.2, .3)], ["#8A929B", "#D5D8DB", "#8A929B"], 4.6, 1.6, 0, 14); [m.box(.16, 2.8, .16, STEEL, 4.6+sx*1.2, 0, sz*1.2) for sx in (-1, 1) for sz in (-1, 1)]; [m.lathe([(y, 1.63), (y+.12, 1.63)], "#E8622A", 4.6, 1.6, 0, 14) for y in (2.2, 4.4)]; m.blob(1.3, ["#9A9C9A", "#8B8E8D"], 4.6, .4, 2.8, .14, 1, (1.3, .7, 1), flat=0); return m
ALL = [gecit_hani, ciftlik, tunel_evi, teleferik, verici, manastir, gozetleme, servis, tribun_dag, kablo_evi, dag_oteli, dagci_barinak, peynirci, kopru_ofisi]
