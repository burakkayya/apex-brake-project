"""Metropol'ün ufku: art deco silueti, bulutlara giren cam kule, körfez köprüsü, dev dönme dolap, kemerli stadyum, üst üste metro hatları, saat sarayı, TV kulesi tepesi, park gölü, ikiz yelken kuleler."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ufuk import *
PIR, LAC, ISIK, SUY = "#D09A48", "#2A4A80", "#FFD98A", ["#3E9AB8", "#5FB4CE", "#DDF2F8"]
K = ["#E9DEC4", "#C9885A", "#D8DCE0", "#B5684A", "#EFE6D4", "#7F9CB8", "#D9A85A", "#9FB4C4"]; G = ["#2F5E92", "#27507E", "#3E7EA8"]
Z = lambda m, w=430, d=170, c="#7E8A8C", z=0: m.box(w, 3, d, c, 0, 0, z)
def agac(m, n=80, z0=58, z1=84, bos=None): koru(m, None, n, -205, 205, z0, z1, tur=("yap",), h=(9, 14), bos=bos, col=(("#5FA63E", "#4A8A34", "#7ABF4E"), ("#F4C12E", "#E3A524", "#F8D25A"), ("#4A8A34", "#356C28", "#5FA63E")))
def isiklar(m, x, z, w, h, n=8):
    R = m.rnd; [m.box(1.6, 2.4, .5, ISIK, x+R.uniform(-w*.4, w*.4), R.uniform(8, h*.92), z) for _ in range(n)]
def deko_(m, x, z, w, h, c, s=PIR, cam_=None):
    """Uzak art deco kule: üç kademe, düşey nervür, pirinç taç ve iğne."""
    y = 3; q = cam_ or G[0]
    for a, k in ((.56, 1), (.24, .74), (.12, .5)):
        W, H = w*k, h*a; m.box(W, H, W, q, x, y, z); n = max(3, int(W/4.2)); [m.box(1.5, H+1.5, W+.9, c, x-W/2+.7+(W-1.4)*i/(n-1), y, z) for i in range(n)]; m.box(W+1.6, 2.4, W+1.6, s, x, y+H, z); y += H+2.4
    r = w*.25; [m.lathe([(0, r*(1-.26*i)), (h*.03, r*(.84-.26*i))], [s, shade(s, 1.12)][i % 2], x, y+h*.03*i, z, 8) for i in range(3)]; m.lathe([(0, r*.25), (h*.16, .2)], s, x, y+h*.09, z, 6)
def sira(m, z, n, h0, h1, s=0, orta=0, gen=(17, 23)):
    R = m.rnd
    for i in range(n):
        x = -200+400*i/(n-1)+R.uniform(-3, 3)
        if abs(x) < orta: continue
        h = R.uniform(h0, h1)*(1.12-.3*abs(x)/200); w = R.uniform(*gen); blok(m, x, z+R.uniform(-5, 5), w, h, 16, K[(i*3+s) % 8], G[(i+s) % 3], 3, 7, (i+s) % 4); i % 2 and isiklar(m, x, z+14.6, w, h, 4)
def dag_m(): return dag("dag_metropol", "Mavi sıradağ", 263, 720, 260, 140, [(.14, .5, .85, .26), (.38, .5, .7, .28), (.64, .5, 1.0, .28), (.88, .5, .8, .24)], 66, 30, .66, renk=(("#5F8E56", "#4F7E4A", "#70A062", "#456E42"), ("#7C8EA4", "#6C7E94", "#8E9EB2"), ("#B4C0CC", "#A0ACB8", "#C6D0DA")))
def siluet():
    """Pirinç taçlı art deco kuleler silueti."""
    m = C("deko_siluet", "Art deco kent silueti", 17000); Z(m); sira(m, -50, 13, 60, 110, 1, 30); [deko_(m, x, z, w, h, c, s, q) for x, z, w, h, c, s, q in ((0, -22, 40, 176, "#E9DEC4", PIR, G[0]), (-66, -12, 30, 128, "#C9885A", "#5FB4A8", G[1]), (70, -14, 32, 140, "#D8DCE0", PIR, G[2]), (-126, -6, 27, 104, "#EFE6D4", PIR, G[0]), (132, -4, 28, 112, "#B5684A", "#5FB4A8", G[1]))]; [isiklar(m, x, z, w, h, 9) for x, z, w, h in ((0, -1.6, 34, 90), (-66, 3.4, 26, 66), (70, 2.4, 28, 74), (-126, 8, 22, 54), (132, 10.4, 24, 58))]; sira(m, 34, 15, 16, 34, 2, 14); agac(m, 90, 54, 84); return m
def bulut_kule():
    """Bulutların içinden geçen burgulu cam kule."""
    m = C("bulut_kulesi", "Bulutlara giren cam kule", 15000); Z(m); sira(m, -46, 13, 48, 96, 0, 34); n = 30
    for i in range(n):
        with m.at(0, 3+7.4*i, -18, ry=4.2*i): w = 46-26*(i/n)**1.15; m.box(w, 6.6, w, G[i % 3], 0, .8, 0, 3); m.box(w+1.4, 1.1, w+1.4, "#E9F0F5", 0, 0, 0, 3)
    m.lathe([(0, 5), (8, 3), (34, .3)], "#E9F0F5", 0, 225, -18, 8); [m.blob(r, BUHAR, x, y, z, .12, 1, (1.25, .85, 1)) for x, y, z, r in ((-30, 150, -8, 15), (-46, 146, -12, 11), (-14, 146, 6, 11), (30, 164, -6, 14), (46, 160, -12, 10), (16, 160, 6, 9))]
    [m.box(w, 14, 40, c, x, 3, 14, 1) for x, w, c in ((0, 70, "#D8DCE0"),)]; m.box(72, 2, 42, LAC, 0, 17, 14, 1); [m.box(5, 9, 1, ISIK, -28+8*i, 5, 34.2) for i in range(8)]; sira(m, 26, 13, 18, 44, 3, 46); agac(m, 90, 54, 84); return m
def kopru():
    """Lacivert asma köprü ve arkasında ışıklı kent."""
    m = C("korfez_koprusu", "Lacivert körfez köprüsü", 14000); m.box(440, 1, 190, SUY[0], 0, 0, 0); R = m.rnd; [m.box(R.uniform(12, 30), .4, 1.2, SUY[1+i % 2], R.uniform(-190, 190), 1, R.uniform(-20, 88)) for i in range(40)]; m.box(420, 5, 46, "#7E8A8C", 0, 0, -72); sira(m, -70, 17, 40, 104, 5); deko_(m, -30, -62, 28, 116, "#E9DEC4"); L = "#2F62B0"
    for s in (-1, 1):
        [m.box(7, 152, 7, L, s*96, 0, z) for z in (-9, 9)]; [m.box(6, 6, 24, L, s*96, y, 0) for y in (52, 92, 132, 150)]; m.box(22, 12, 34, "#C6C2B8", s*96, 0, 0, 1)
        for z in (-9, 9): m.tube([(s*96, 152, z), (s*140, 96, z), (s*212, 48, z)], 1.4, L, 5); [m.tube([(s*(96+u), 152-u*1.27+u*u*.0035, z), (s*(96+u), 46, z)], .4, "#C9D6EA", 3) for u in range(14, 100, 14)]
    for z in (-9, 9): P = [(x, 58+94*(x/96)**2, z) for x in range(-96, 97, 12)]; m.tube(P, 1.4, L, 5); [m.tube([p, (p[0], 46, z)], .4, "#C9D6EA", 3) for p in P[1:-1]]
    m.box(436, 6, 22, "#4A6EA8", 0, 40, 0); m.box(436, 2, 24, "#E9ECEE", 0, 46, 0); [(otobus_ if i % 4 == 0 else araba_)(m, -190+27*i, 48, 6 if i % 2 else -6, 0, [KIR, SAR, BEY, TURK, "#7A4BC2"][i % 5]) for i in range(15)]; [m.lathe([(0, .7), (14, .5)], BEY, x, 48, 10, 5) or m.blob(1.6, ISIK, x, 63, 10, 0, 0) for x in range(-200, 201, 40) if abs(x) not in (80, 120)]
    m.prism([(-52, 40), (-6, 40), (6, 48), (-6, 56), (-52, 56)], 8, BEY, "y", 1) if 0 else m.prism([(-52, -48), (-6, -48), (8, -55), (-6, -62), (-52, -62)], 8, BEY, "y", 1); m.box(40, 6, 11, "#E9F0F5", -28, 9, 55, .8); m.box(41, 2, 11.4, G[0], -28, 11, 55); m.box(24, 5, 9, "#E9F0F5", -30, 15, 55, .8); m.lathe([(0, 3), (9, 2.6)], KIR, -34, 20, 55, 9); [m.box(420, 4, 14, "#8F9A8A", 0, 0, 90)]; koru(m, None, 60, -205, 205, 84, 95, tur=("yap",), h=(7, 11)); return m
def dolap():
    m = C("dev_donme_dolap", "Işıklı dev dönme dolap", 13000); Z(m); sira(m, -56, 17, 40, 84, 2); R, y0, n = 74, 92, 28; Q = [(R*math.cos(2*math.pi*i/n), y0+R*math.sin(2*math.pi*i/n)) for i in range(n)]
    for z in (-7, 7): m.tube([(x, y, z) for x, y in Q], 1.7, "#E9ECEE", 5, closed=True); m.tube([(x*.9, y0+(y-y0)*.9, z) for x, y in Q], 1.0, TURK, 4, closed=True); [m.tube([(0, y0, z*.6), (x*.98, y0+(y-y0)*.98, z)], .5, "#C9D6EA", 3) for x, y in Q[::2]]
    for i, (x, y) in enumerate(Q): c = ["#E0322A", SAR, TURK, "#7A4BC2", "#E85A8A", "#F07A1E", "#2C64B8"][i % 7]; m.box(9, 8, 10, c, x*1.04, y0+(y-y0)*1.04-5, 0, 1.2); m.box(9.3, 3, 8, ISIK, x*1.04, y0+(y-y0)*1.04-1.4, 0)
    m.lathe([(-12, 8), (12, 8)], PIR, 0, y0, 0, 14, "z", capcol=SAR); [m.tube([(0, y0, z), (s*46, 3, z*2.4)], 3.0, "#E9ECEE", 7) for s in (-1, 1) for z in (-13, 13)]; m.box(120, 9, 26, LAC, 0, 3, 30, 1); m.box(122, 2, 28, SAR, 0, 12, 30); [m.box(6, 5, .8, ISIK, -52+11.5*i, 5, 43.2) for i in range(10)]
    [m.lathe([(0, 15), (12, 15), (24, .5)], [c, BEY], x, 3, 32, 12) for x, c in ((-120, KIR), (-88, TURK), (92, SAR), (126, "#7A4BC2"))]; [m.lathe([(0, .3), (6, .2)], INK, x, 27, 32, 4) for x in (-120, -88, 92, 126)]; agac(m, 90, 56, 84); return m
def stat():
    """Dev beyaz kemerli stadyum."""
    m = C("kemerli_stadyum", "Dev kemerli stadyum", 13000); Z(m); sira(m, -66, 17, 44, 90, 4); n = 40; F = lambda r, y, k=.62: [(r*math.cos(2*math.pi*i/n), y, -14+r*k*math.sin(2*math.pi*i/n)) for i in range(n)]; m.rings([F(104, 3), F(116, 34), F(112, 46), F(74, 52), F(74, 48), F(108, 40), F(104, 6)], [[c if i % 2 or c in (SAR,) else shade(c, .9) for i in range(n)] for c in (LAC, SAR, "#E9ECEE", "#E9ECEE", "#C6CCD2", TURK)]); [m.box(3, 36, 3, "#E9ECEE", 111*math.cos(a), 2, -14+69*math.sin(a)) for a in [math.pi*(.04+.92*i/16) for i in range(17)]]
    P = [(-118+236*i/24, 6+142*math.sin(math.pi*i/24), -14+18*math.sin(math.pi*i/24)) for i in range(25)]; m.tube(P, 4.6, "#F4F6F8", 8); m.tube([(x*.965, y*.94, z) for x, y, z in P[1:-1]], 1.4, SAR, 5); [m.tube([P[i], (P[i][0]*.86, 50, -14+q)], .5, "#DCE6F0", 3) for i in range(4, 21, 2) for q in (-30, 32)]
    [m.lathe([(0, 1.4), (72, .9)], "#E9ECEE", x, 3, 20, 6) or m.box(20, 11, 3, INK, x, 74, 20) or [m.box(3.4, 3, .6, "#FFF1C8", x-7+4.6*i, 75.5+5*j, 21.8) for i in range(4) for j in range(2)] for x in (-146, 146)]; m.box(420, 2, 14, "#565C62", 0, 3, 72); [araba_(m, -180+30*i, 5, 72, 0, [KIR, SAR, BEY, TURK][i % 4]) for i in range(13)]; agac(m, 90, 54, 64); return m
def metro():
    """Kentin önünde üst üste geçen metro köprüleri."""
    m = C("metro_duzumu", "Üst üste metro hatları", 13000); Z(m); sira(m, -52, 15, 64, 128, 3); deko_(m, 52, -40, 32, 140, "#C9885A", "#5FB4A8")
    for j, (y, z, c, t) in enumerate(((30, 40, LAC, SAR), (58, 14, "#1F7A7A", KIR), (88, -12, "#7A3E96", TURK))):
        P = [(-216+24*i, y+5*math.sin(i*.35+j*2), z+9*math.sin(i*.4+j)) for i in range(19)]; yolu(m, P, 12, c, 5, "#E9ECEE"); ayaklar(m, P, 3, 2.8, "#D8DCE0")
        for i in (range(4, 11) if j == 0 else range(8, 15) if j == 1 else range(2, 9)): a, b = P[i], P[i+1]; ry = -math.degrees(math.atan2(b[2]-a[2], b[0]-a[0])); m.at; q = ((a[0]+b[0])/2, (a[1]+b[1])/2, (a[2]+b[2])/2); vag(m, q, ry, t)
    m.box(86, 5, 26, "#C6C2B8", 78, 27, 44, 1); m.prism([(56, 52), (32, 52), (26, 56), (44, 62), (62, 56)], 90, LAC, "x", 33); [m.box(1.6, 22, 1.6, SAR, 38+16*i, 31, 56) for i in range(6)]; sira(m, 66, 13, 10, 20, 6, 0, (14, 19)); agac(m, 60, 78, 85); return m
def vag(m, q, ry, t):
    with m.at(*q, ry=ry): m.box(22.6, 10, 8, "#EDF0F2", 0, 1, 0, 1); m.box(22.8, 2, 8.3, t, 0, 2.4, 0); [m.box(4, 3.6, 8.4, ISIK if i % 2 else GLASSB, -8+5.3*i, 5.4, 0) for i in range(4)]
def saray():
    """Dev saat kuleli kent sarayı ve meydan havuzu."""
    m = C("saat_sarayi", "Saat kuleli kent sarayı", 13000); Z(m); c = "#E3CFA0"; Y = "#4F9C90"; sira(m, -66, 15, 50, 100, 1, 34)
    m.box(236, 44, 34, c, 0, 3, -20); m.box(238, 3, 36, BEY, 0, 47, -20); [m.prism([(-39, 50), (-1, 50), (-10, 66), (-30, 66)], 238, Y, "x", -119)]; [m.box(5, 11, .8, G[0] if (i+j) % 3 else ISIK, -110+11.6*i, 9+18*j, -2.8) for i in range(20) for j in range(2) if abs(-110+11.6*i) > 24]; [m.box(26, 58, 40, c, s*106, 3, -20) or m.box(28, 3, 42, BEY, s*106, 61, -20) or m.lathe([(0, 19), (20, 9), (32, .5)], [Y, shade(Y, 1.12)], s*106, 64, -20, 4, ph=math.pi/4) for s in (-1, 1)]
    m.box(38, 118, 38, c, 0, 3, -20); m.box(42, 4, 42, BEY, 0, 121, -20); m.box(34, 26, 34, c, 0, 125, -20); m.box(40, 4, 40, BEY, 0, 151, -20); m.lathe([(0, 27), (22, 13), (30, 13), (56, .5)], [Y, BEY, Y], 0, 155, -20, 4, ph=math.pi/4); m.lathe([(0, 13), (1.6, 13)], PIR, 0, 104, -1.2, 24, "z", capcol=BEY); m.box(1.8, 10, .8, INK, 0, 104, 1.2); m.box(7, 1.8, .8, INK, 3.2, 103.2, 1.2); [m.box(1, 2, .7, INK, 10.6*math.cos(a)-.0, 103+10.6*math.sin(a), 1.0) for a in [math.pi*i/6 for i in range(12)]]
    [m.box(3, 18, 1, ISIK, x, 129, -2.8) for x in (-10, 0, 10)]; m.prism([(-13, 3), (13, 3), (13, 24), (8, 33), (0, 37), (-8, 33), (-13, 24)], 1.4, ISIK, "z", -1.4); [m.box(4, 34, 5, BEY, s*17, 3, 0) for s in (-1, 1)]; m.box(150, 1.4, 34, "#C6C2B8", 0, 3, 36); m.box(130, 1, 24, SUY[0], 0, 4.2, 36); [m.tube([(x, 5, 36), (x+1, 17, 36), (x+4, 5, 36)], .8, SUY[2], 5) for x in range(-55, 56, 11)]; [m.lathe([(0, .8), (22, .5)], CEL, s*x, 4, 58, 5) or m.box(9, 6, .6, q, s*x+5, 19, 58) for s in (-1, 1) for x, q in ((36, KIR), (58, TURK), (80, SAR))]; agac(m, 60, 62, 84, lambda x, z: abs(x) < 30); return m
def tv():
    """Yeşil tepede TV kulesi, eteğinde kent."""
    m = C("tv_kulesi", "Tepedeki TV kulesi", 14000); f = lambda x, z: (64*math.exp(-(x/84)**2-((z+22)/50)**2)+7*math.sin(x*.05+z*.07)+8)*kenar(x, z, 222, 98)+2; arazi(m, f, 440, 196, 44, 20, lambda x, z, y, n=None: ["#5FA63E", "#6FB548", "#4F9436"][int(abs(x*.13+z*.2)) % 3], .3) if 0 else arazi(m, f, 440, 196, 44, 20, renk_(), .3)
    y = f(0, -22); m.lathe([(0, 10), (30, 5.4), (74, 4.2), (80, 15), (86, 17), (94, 16), (98, 8), (106, 5), (110, 9), (115, 8), (118, 3), (170, .4)], ["#E9ECEE", "#D8DCE0", "#E9ECEE", G[0], ISIK, KIR, "#E9ECEE", "#E9ECEE", KIR, "#E9ECEE", KIR], 0, y-4, -22, 16); R = m.rnd
    for i in range(26): x = -198+396*i/25+R.uniform(-3, 3); z = R.uniform(22, 44); h = R.uniform(18, 46)*(.6+.5*abs(x)/200); blok(m, x, z, R.uniform(13, 18), h+f(x, z), 14, K[i % 8], G[i % 3], 0, 7, i % 4)
    [m.tube([(s*4, y+4, -14), (s*70, f(s*70, 20)+16, 26)], .4, INK, 3) or [m.box(8, 6, 5, q, s*(4+66*t), y+4+(f(s*70, 20)+16-y-4)*t-8, -14+40*t, .8) for t, q in ((.3, KIR), (.7, SAR))] for s in (-1, 1)]; koru(m, f, 110, -205, 205, -60, 18, 80, ("yap", "cam"), h=(9, 14), bos=lambda x, z: x*x+(z+22)**2 < 330, col=(("#5FA63E", "#4A8A34", "#7ABF4E"), ("#F4C12E", "#E3A524", "#F8D25A"))); koru(m, f, 70, -205, 205, 56, 90, 80, ("yap",), h=(9, 13)); return m
def renk_(): return lambda *a: ["#6DB048", "#5FA03E", "#7CBE54"][int(abs(sum(float(q) for q in a[:3] if isinstance(q, (int, float)))*.21)) % 3]
def park():
    """Kent parkı: göl, kemerli köprü, arkada kule duvarı."""
    m = C("park_golu", "Kent parkı ve göl", 15000); m.box(430, 3, 190, "#6DB048", 0, 0, 0); sira(m, -70, 17, 78, 136, 0); deko_(m, -48, -58, 30, 128, "#EFE6D4"); deko_(m, 62, -58, 28, 116, "#D8DCE0", "#5FB4A8", G[2]); m.lathe([(0, 1), (.6, 1)], SUY[0], 0, 3, 0, 6) if 0 else m.prism([(150*math.cos(a)*(1+.10*math.sin(3*a)), -(26+40*math.sin(a)*(1+.12*math.cos(2*a)))) for a in [2*math.pi*i/30 for i in range(30)]], .9, SUY[0], "y", 3); R = m.rnd; [m.box(R.uniform(10, 24), .3, 1.2, SUY[1+i % 2], R.uniform(-96, 96), 4, R.uniform(4, 50)) for i in range(18)]
    n = 16; P = [(-64+128*i/n, 5+26*math.sin(math.pi*i/n), 8) for i in range(n+1)]; yolu(m, P, 13, "#D8C6A0", 3.4, BEY); [m.box(6, h, 13, "#E3CFA0", x, 2, 8) for x, h in ((-44, 17), (44, 17))]; [m.lathe([(0, 9), (.8, 9)], BEY, x, 3, 48, 12) or m.lathe([(0, 1), (12, .8)], BEY, x, 4, 48, 6) for x in ()]; [m.prism([(x-6, -44-q), (x+6, -44-q), (x+4, -48-q), (x-4, -48-q)], 2, c, "y", 4) or m.prism([(x, 6), (x+5.6, 7), (x, 19)], .5, BEY, "z", 46+q) for x, q, c in ((-60, 0, KIR), (-20, 8, LAC), (46, 2, SAR))]
    [m.lathe([(0, .9), (12, .9)], BEY, 128+13*math.cos(a), 3, 40+9*math.sin(a), 6) for a in [math.pi*i/4 for i in range(8)]]; m.lathe([(0, 17), (8, 9), (12, .5)], ["#4F9C90", "#5FB0A2"], 128, 15, 40, 14); koru(m, None, 150, -208, 208, -46, 92, tur=("yap",), h=(11, 17), bos=lambda x, z: (x/168)**2+((z-26)/54)**2 < 1 or (x-128)**2+(z-40)**2 < 420, col=(("#5FA63E", "#4A8A34", "#7ABF4E"), ("#F4C12E", "#E3A524", "#F8D25A"), ("#E05A2E", "#C44424", "#EE7A48"))); return m
def yelken():
    """Yelken biçimli ikiz cam kule ve gök köprüsü."""
    m = C("ikiz_yelken", "Yelken biçimli ikiz kuleler", 14000); Z(m); sira(m, -56, 15, 46, 94, 6, 20); n = 24
    for s, H in ((-1, 196), (1, 176)):
        F = lambda t: 8+44*math.sqrt(max(0, 1-t**1.7)); [m.box(F(i/n), H/n*.82, 30-10*i/n, G[i % 3], s*(12+F(i/n)/2), 3+H*i/n+H/n*.18, -14) or m.box(F(i/n)+1.6, H/n*.18, 32-10*i/n, "#EDF2F6", s*(12+F(i/n)/2), 3+H*i/n, -14) for i in range(n)]; m.box(3, H+24, 34, "#EDF2F6", s*11, 3, -14); m.box(3.4, 10, 35, KIR, s*11, H+16, -14); isiklar(m, s*32, 1.4, 34, H*.6, 9)
    [m.box(24, 7, 12, G[2], 0, y, -14) or m.box(24, 1.6, 14, "#EDF2F6", 0, y-1.6, -14) or m.box(24, 1.6, 14, "#EDF2F6", 0, y+7, -14) for y in (76, 124)]; m.box(150, 14, 44, "#D8DCE0", 0, 3, 14, 1); m.box(152, 2, 46, LAC, 0, 17, 14, 1); [m.box(6, 9, 1, ISIK, -66+12*i, 5, 36.2) for i in range(12)]; sira(m, 30, 13, 18, 42, 5, 84); agac(m, 90, 54, 84); return m
def balon_a(): return balonu("balon_metropol", "Lacivert sarı balon", [LAC, SAR, BEY])
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (dag_m, siluet, bulut_kule, kopru, dolap, stat, metro, saray, tv, park, yelken, balon_a)]
