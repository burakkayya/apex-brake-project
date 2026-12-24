"""Sanayi'nin ufku: dev rafineri, soğutma kuleleri, yüksek fırın, silo şehri, trafo tarlası, küre tank sahası, çelik nehir köprüsü, bacalar, konveyör dağı, dev vinç tersanesi."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ufuk import *
from tesis import TUGLA, GRI, MAVI, YES as YSL, OR, kure, tank, baca, kafes, kiris
from volkan import buhar
Z = lambda m, w=430, d=170, c="#8E9484", z=0: m.box(w, 3, d, c, 0, 0, z)
def agac(m, n=80, z0=60, z1=84, bos=None): koru(m, None, n, -205, 205, z0, z1, tur=("yap", "cam", "yap"), h=(9, 15), bos=bos, col=(("#6C9A44", "#558236", "#7EAC50"), ("#4B8052", "#38683F", "#5C9464")))
def duman(m, x, y, z, k, n=7, c=BUHAR): R = m.rnd; [m.blob(k*(.55+.32*i)*R.uniform(.9, 1.1), c, x+k*(.34*i*i*.45+R.uniform(-.2, .2)), y+k*(.4+.86*i), z+R.uniform(-.3, .3)*k, .12, 1, (1.1, .92, 1)) for i in range(n)]
def fabrika_(m, x, z, w, h, d, c, cat="#4A5560", tip=0):
    m.box(w, h, d, c, x, 3, z); m.box(w+.6, 2.2, d+.6, shade(c, .75), x, 3+h*.76, z); n = max(3, int(w/7)); [m.box(3.4, h*.34, .8, "#FFD27A" if (i+int(x)) % 4 == 0 else GLASSB, x-w/2+w*(i+.5)/n, 3+h*.22, z+d/2) for i in range(n)]
    if tip == 0: m.box(w+1, 1.6, d+1, cat, x, 3+h, z)
    elif tip == 1: q = max(2, int(w/11)); [m.prism([(x-w/2+w*i/q, 3+h), (x-w/2+w*(i+1)/q, 3+h), (x-w/2+w*(i+1)/q, 9+h)], d+.4, cat, "z", z-d/2) for i in range(q)]
    else: m.prism([(z-d/2-1, 3+h), (z+d/2+1, 3+h), (z, 3+h+d*.28)], w+1, cat, "x", x-w/2-.5)
def dag_s(): return dag("dag_sanayi", "Mavi yeşil sıradağ", 251, 720, 260, 150, [(.12, .5, .8, .26), (.36, .5, .7, .28), (.62, .5, .95, .28), (.86, .5, .75, .24)], 66, 30, .66, renk=(("#6E8E46", "#5F7E3C", "#7E9E52", "#527036"), ("#7E8A94", "#6E7A84", "#909CA6"), ("#A8B2BA", "#949EA8", "#BAC4CC")))
def rafineri():
    """Işıklı kuleler, tanklar ve alev bacasıyla dev rafineri."""
    m = C("rafineri_ufku", "Dev rafineri", 16000); R = m.rnd; Z(m)
    for x, z, r, h, c in ((-96, -20, 8, 128, BEY), (-66, -28, 6, 158, GRI), (-40, -14, 9, 104, "#E9ECEE"), (44, -22, 8, 146, BEY), (72, -14, 6, 118, GRI), (104, -26, 9, 134, "#E9ECEE"), (4, -34, 7, 172, BEY)): m.lathe([(3, r), (h, r), (h+r*.8, r*.3)], [c, shade(c, .9)], x, 0, z, 12); [m.lathe([(h*u, r*1.45), (h*u+1.6, r*1.45)], [SAR, CEL, OR][i % 3], x, 0, z, 12, capcol="#6D7278") for i, u in enumerate((.3, .52, .74, .94))]; m.lathe([(h*.80, r*1.03), (h*.88, r*1.03)], KIR, x, 0, z, 12)
    [kafes(m, 34, h, 22, c, 4, x, z, 3, 1.6, False) for x, z, h, c in ((-54, 10, 62, OR), (22, 6, 74, SAR), (88, 10, 56, OR))]; [m.lathe([(-14, 5), (14, 5)], c, x, y, z, 10, "x", capcol=c) for x, z, y, c in ((-54, 10, 24, BEY), (-54, 10, 46, MAVI), (22, 6, 26, KIR), (22, 6, 52, BEY), (88, 10, 22, SAR), (88, 10, 42, BEY))]
    [m.tube([(-150, y, z), (150, y, z)], r, c, 7) for y, z, r, c in ((16, 32, 2.6, GRI), (22, 30, 2.0, KIR), (27, 32, 1.7, MAVI), (31, 30, 1.4, SAR))]; [m.box(1.8, 32, 6, CEL, x, 3, 31) for x in range(-150, 151, 25)]; [tank(m, 15, 18, x, 52, 3, BEY, [OR, MAVI, SAR, KIR][i % 4], "kubbe", 16, False) for i, x in enumerate((-176, -140, -104, 104, 140, 176))]
    for x, h in ((-150, 150), (150, 132)): m.lathe([(3, 3.4), (h, 2.2)], GRI, x, 0, -16, 8); [m.lathe([(h*u, 3.6), (h*u+6, 3.4)], KIR, x, 0, -16, 8) for u in (.6, .75, .9)]; m.lathe([(0, 3), (6, 7), (22, .3)], LAV[0], x, h, -16, 8); m.lathe([(0, 2.4), (5, 4.6), (14, .3)], LAV[2], x, h, -13, 7)
    duman(m, -66, 164, -28, 9, 5); [m.box(2, 2, .8, "#FFE3A6", R.uniform(-110, 110), R.uniform(20, 90), 23) for _ in range(26)]; agac(m, 70, 70, 84); return m
def kuleler():
    """Dört dev soğutma kulesi ve kömür santrali."""
    m = C("sogutma_kuleleri", "Dev soğutma kuleleri", 12000); Z(m, z=4)
    for x, z, k in ((-128, -18, 1.0), (-46, -34, 1.18), (48, -34, 1.18), (130, -18, 1.0)): P = [(0, 34), (24, 27.5), (52, 22), (74, 20.6), (94, 22.4)]; m.lathe([(y*k, r*k) for y, r in P], ["#DDE1E4", "#E9ECEE", "#DDE1E4", "#E9ECEE"], x, 3, z, 22, capcol="#8A929B"); m.lathe([(80*k, 21.4*k), (88*k, 22.2*k)], KIR, x, 3, z, 22); [m.box(1.6, 9, 1.6, INK, x+33.4*k*math.cos(a), 3, z+33.4*k*math.sin(a)) for a in [math.pi*i/9 for i in range(10)]]; duman(m, x, 94*k, z, 17*k, 6)
    fabrika_(m, 0, 30, 92, 34, 34, "#C9CED4", MAVI, 0); fabrika_(m, -84, 40, 54, 22, 28, TUGLA, tip=1); fabrika_(m, 84, 40, 54, 24, 28, "#D8DCE0", OR, 2); [baca(m, 5, h, x, 4, 3, "#E9ECEE", ((.66, .74), (.82, .9), (.97, 1.0)), KIR) for x, h in ((-14, 148), (14, 160))]; duman(m, 14, 160, 4, 7, 6); [m.box(26, 5, 5, SAR, x, 26, 58) for x in (-40, 40)]; agac(m, 90, 68, 90); return m
def firin():
    """Yüksek fırınlar, akan erimiş çelik, eğik yük asansörü."""
    m = C("yuksek_firin", "Yüksek fırınlar", 14000); Z(m)
    for x, k, c in ((-72, 1.0, "#9C5230"), (26, 1.18, "#7A4630")):
        with m.at(x, 3, -16, k=k): m.lathe([(0, 17), (16, 17), (22, 21), (46, 22), (84, 13), (96, 13), (104, 7)], [INK, KIR, c, shade(c, 1.15), "#5B636B", SAR], 0, 0, 0, 16); [m.lathe([(y, r), (y+2, r)], SAR, 0, 0, 0, 16, capcol="#5B636B") for y, r in ((24, 27), (48, 27), (72, 21), (90, 18))]; [m.box(2.2, 92, 2.2, CEL, sx*25, 0, sz*18) for sx in (-1, 1) for sz in (-1, 1)]; [m.tube([(s*8, 102, 0), (s*22, 122, 0), (s*36, 96, 0), (s*40, 30, 0)], 4.4, "#8A5A3E", 9) for s in (-1, 1)]; [m.lathe([(0, 9), (52, 9), (60, 3)], [GRI, OR], s*42, 0, -10, 12) for s in (-1, 1)]; m.prism([(-9, 0), (9, 0), (6, 15), (-6, 15)], 3, LAV[1], "z", 18); m.box(5, 14, 3, LAV[2], 0, 0, 20)
    [m.prism([(x-7, -8), (x+7, -8), (x+w, -76), (x-w, -76)], 1.2, c, "y", 3+.5*i) for x in (-72, 26) for i, (w, c) in enumerate(((16, LAV[0]), (10, LAV[1])))]; m.prism([(66, 3), (74, 3), (34, 116), (26, 116)], 9, OR, "z", 2); [m.box(1.6, h, 1.6, CEL, 66-.36*h+6, 3, 6) for h in (24, 52, 80)]
    fabrika_(m, 142, -4, 96, 44, 54, "#5B636B", OR, 2); m.box(34, 26, 2, LAV[1], 142, 3, 23.6); m.box(24, 18, 2, LAV[2], 142, 3, 24.6); fabrika_(m, -164, 2, 74, 38, 46, TUGLA, tip=1); [baca(m, 4.6, h, x, -34, 3, TUGLA, duman=0) for x, h in ((-186, 118), (-166, 134), (-146, 112), (112, 126), (170, 140))]; [duman(m, x, h, -34, 7, 5, ["#D8CFC8", "#C6BCB4"]) for x, h in ((-166, 134), (170, 140), (112, 126))]; duman(m, 26, 128, -16, 8, 5); agac(m, 50, 74, 84, lambda x, z: -100 < x < 60); return m
def silolar():
    m = C("silo_sehri", "Silo şehri", 12000); R = m.rnd; Z(m)
    for j, (z, h0, r) in enumerate(((-30, 112, 13), (4, 76, 12))):
        for i in range(12 if j == 0 else 11): x = -148+27*i+(13 if j else 0); h = h0+(16 if (i+j) % 4 == 0 else 0); c = [BEY, "#E9E2D3", GRI][(i+j) % 3]; m.lathe([(3, r), (h, r), (h+8, 2)], [c, shade(c, .85)], x, 0, z, 14); m.lathe([(h*.72, r*1.02), (h*.86, r*1.02)], [OR, MAVI, YSL, SAR, KIR][(i*2+j) % 5], x, 0, z, 14)
    m.box(316, 14, 14, "#D8DCE0", 0, 118, -30); [m.box(5, 6, 1, GLASSB, -150+12*i, 122, -22.6) for i in range(26)]; m.box(40, 178, 28, "#E9E2D3", -172, 3, -30, 1); m.box(42, 10, 30, KIR, -172, 160, -30); [m.box(5, 8, 1, GLASSB, -184+8*q, 20+22*k, -15.6) for q in range(4) for k in range(6)]; [m.tube([(-156, 172, -30), (x, 122, -30)], 1, CEL, 4) for x in (-100, -30)]
    m.prism([(196, 3), (204, 3), (156, 128), (148, 128)], 10, SAR, "z", -35); [m.box(24, 10, 9, c, x, 6, 46, .5) or m.box(22, 2, 7, INK, x, 3, 46) for x, c in ((-120, OR), (-92, "#8A5A34"), (-64, MAVI), (-36, OR), (-8, "#8A5A34"), (20, YSL), (48, OR))]; m.box(400, 1, 8, "#6E4E36", 0, 3, 46); agac(m, 80, 58, 84); return m
def trafo():
    """Elektrik direkleri ormanı ve trafo tarlası."""
    m = C("trafo_tarlasi", "Trafo tarlası", 14000); Z(m, c="#A9A494")
    def dir_(x, z, h):
        [m.tube([(x+sx*h*.12, 3, z+sz*h*.12), (x+sx*h*.022, h*.68, z+sz*h*.022), (x+sx*h*.012, h, z+sz*h*.012)], h*.011, CEL, 4) for sx in (-1, 1) for sz in (-1, 1)]; [m.tube([(x-s*h*.115, 5, z+h*.115), (x+s*h*.03, h*.6, z+h*.03)], h*.006, CEL, 4) for s in (-1, 1)]; [m.prism([(x-w, y+h*.03), (x, y), (x+w, y+h*.03), (x, y+h*.055)], h*.03, KIR if y > h*.85 else CEL, "z", z-h*.015) or [m.lathe([(0, h*.012), (h*.05, h*.02)], TURK, x+s*w*.92, y-h*.02, z, 6) for s in (-1, 1)] for y, w in ((h*.66, h*.23), (h*.79, h*.18), (h*.91, h*.13))]
    P = ((-176, -40, 120), (-112, -14, 146), (-44, -40, 172), (36, -40, 172), (106, -14, 146), (172, -40, 120)); [dir_(*p) for p in P]
    for a, b in zip(P, P[1:]):
        for y, w in ((.64, .23), (.89, .13)): p, q = (a[0]+a[2]*w*.92, a[2]*y, a[1]), (b[0]-b[2]*w*.92, b[2]*y, b[1]); m.tube([p, ((p[0]+q[0])/2, min(p[1], q[1])-12, (p[2]+q[2])/2), q], .4, INK, 3)
    for i in range(9): x = -144+36*i; m.box(22, 17, 15, "#5B8A8A", x, 3, 26, 1); [m.box(1.2, 13, 4, "#4A7272", x-9+3*k, 5, 35) for k in range(7)]; [m.lathe([(0, 1), (14, 1)], CEL, x+7*q, 20, 24, 5) or [m.lathe([(0, 2.2), (1.6, 1.4)], "#A5432E", x+7*q, 22+3.4*k, 24, 7) for k in range(3)] for q in (-1, 0, 1)]
    [m.box(3, 46, 3, SAR, x, 3, 8) for x in range(-162, 163, 54)]; m.box(328, 3, 3, SAR, 0, 46, 8); [m.lathe([(0, 1.6), (9, 1)], TURK, -156+18*i, 36, 8, 6) for i in range(18) if i % 3]; fabrika_(m, 0, 54, 64, 22, 18, "#E9E2D3", MAVI, 0); agac(m, 80, 64, 84, lambda x, z: abs(x) < 40); return m
def kureler(): m = C("kure_sahasi", "Küre tank sahası", 16000); Z(m); [kure(m, r, x, z, 3, c, s) for r, x, z, c, s in ((30, -128, -24, BEY, OR), (36, -44, -34, "#E9ECEE", MAVI), (36, 46, -34, BEY, KIR), (30, 130, -24, "#E9ECEE", SAR), (17, -86, 26, BEY, YSL), (17, 0, 24, SAR, INK), (17, 86, 26, BEY, OR))]; [m.tube([(-180, y, 48), (180, y, 48)], r, c, 7) for y, r, c in ((12, 2.4, GRI), (17, 1.8, KIR), (21, 1.5, SAR))]; [m.box(1.8, 20, 5, CEL, x, 3, 48) for x in range(-180, 181, 30)]; [baca(m, 4, h, x, -58, 3, BEY, bc=KIR) for x, h in ((-186, 130), (-90, 146), (0, 158), (92, 146), (186, 130))]; [duman(m, x, h, -58, 6, 5) for x, h in ((-90, 146), (92, 146))]; agac(m, 90, 62, 84); return m
def kopru():
    """Sanayi ırmağı üstünde kaldırma köprüsü ve fabrikalar."""
    m = C("kaldirma_koprusu", "Kırmızı kaldırma köprüsü", 14000); c = "#D0382B"; [Z(m, 150, 170) for _ in ()]; [m.box(150, 8, 170, "#8E9484", s*142, 0, 0) for s in (-1, 1)]; m.box(140, 1, 170, "#4FA8BC", 0, 0, 0); R = m.rnd; [m.box(R.uniform(8, 20), .3, 1, "#CFEAF0", R.uniform(-52, 52), 1, R.uniform(10, 80)) for _ in range(20)]
    for s in (-1, 1):
        [m.box(5, 146, 5, c, s*62+dx, 0, dz) for dx in (-9, 9) for dz in (-10, 10)]; [m.box(23, 4, 25, c, s*62, y, 0) for y in (42, 76, 110, 144)]; [m.tube([(s*62-9, y, 11), (s*62+9, y+32, 11)], 1.1, c, 4) for y in (12, 46, 80, 112)]; m.box(18, 12, 16, "#4A5058", s*62, 148, 0, 1); m.lathe([(-2, 8), (2, 8)], SAR, s*62, 160, 12, 14, "z", capcol=INK); m.box(30, 22, 32, CONC, s*62, 0, 0, 1); m.box(14, 26, 12, "#8F8D88", s*62, 58, -1)
        m.box(150, 5, 18, "#C6C2B8", s*146, 26, 0); [m.box(6, 26, 14, CONC, s*(92+34*i), 0, 0) for i in range(4)]; [m.tube([(s*(76+12*i), 31 if i % 2 else 48, 9), (s*(88+12*i), 48 if i % 2 else 31, 9)], 1, c, 4) for i in range(11)]; m.box(136, 2.4, 2.4, c, s*146, 48, 9)
    m.box(104, 5, 18, "#C6C2B8", 0, 74, 0); [m.box(104, 2.6, 2.6, c, 0, y, z) for y in (79, 98) for z in (-9, 9)]; [m.tube([(-52+10.4*i, 80 if i % 2 else 98, z), (-41.6+10.4*i, 98 if i % 2 else 80, z)], 1.1, c, 4) for i in range(10) for z in (-9, 9)]; [m.tube([(s*52, 98, z), (s*58, 152, z)], .5, INK, 4) for s in (-1, 1) for z in (-7, 7)]
    fabrika_(m, -156, -50, 86, 40, 36, TUGLA, tip=1); fabrika_(m, 156, -50, 86, 36, 36, "#3F78B8", tip=2); [baca(m, 5, h, x, -66, 3, TUGLA if x < 0 else BEY, bc=BEY if x < 0 else KIR) for x, h in ((-190, 130), (-164, 146), (-138, 126), (150, 140), (178, 128))]; [duman(m, x, h, -66, 7, 5) for x, h in ((-164, 146), (150, 140))]
    m.prism([(-26, 40), (12, 40), (24, 48), (12, 56), (-26, 56)], 7, KIR, "y", 0) if 0 else m.prism([(-26, -44), (12, -44), (24, -52), (12, -60), (-26, -60)], 7, MAVI, "y", 1); m.box(10, 8, 10, BEY, -16, 8, 52, .5); [m.box(9, 5, 9, q, -2+10*i, 8, 52, .4) for i, q in enumerate((OR, SAR))]; [agac_ for agac_ in ()]; koru(m, None, 50, -205, -84, 40, 84, tur=("yap",), h=(9, 14)); koru(m, None, 50, 84, 205, 40, 84, tur=("yap",), h=(9, 14)); return m
def bacalar():
    m = C("baca_ufku", "Tuğla bacalar ve fabrikalar", 14000); R = m.rnd; Z(m)
    for i in range(9): x = -168+42*i; h = 104+62*math.exp(-(x/70)**2)+R.uniform(-8, 10); baca(m, 6.2, h, x+R.uniform(-5, 5), -38+R.uniform(-6, 6), 3, TUGLA if i % 3 else BEY, bc=BEY if i % 3 else KIR); i % 2 == 0 and duman(m, x, h, -38, 9, 6, BUHAR if i % 4 else ["#CFC6C0", "#BEB4AC"])
    for i, (x, w, h, c, t) in enumerate(((-160, 74, 40, TUGLA, 1), (-86, 64, 52, "#C9885A", 2), (-14, 74, 60, TUGLA, 1), (66, 72, 46, "#D9A85A", 0), (146, 80, 42, TUGLA, 1))): fabrika_(m, x, 2, w, h, 40, c, tip=t)
    m.box(22, 104, 22, "#B5553A", 26, 3, 14, .8); m.prism([(1, 107), (27, 107), (14, 128)], 26, "#4A5560", "x", 13); m.lathe([(0, 8), (1, 8)], BEY, 26, 90, 25, 18, "z", capcol=BEY); m.box(1.2, 6.4, .6, INK, 26, 90, 26.4); m.box(4.6, 1.2, .6, INK, 28, 89.6, 26.4); [m.lathe([(0, 11), (22, 11), (30, 2)], [BEY, OR], x, 3, 44, 13) for x in (-118, -92, 104, 130)]; agac(m, 90, 58, 84); return m
def konv():
    """Koni koni hammadde yığınları ve göğe tırmanan konveyörler."""
    m = C("konveyor_daglari", "Hammadde dağları ve konveyörler", 12000); Z(m, c="#A08C70"); K = {"#8A4A2E": 1, "#4A4650": 2, "#D9B878": 3}
    for x, z, r, h, c in ((-138, -20, 62, 78, "#A5583A"), (-34, -34, 70, 96, "#5B5660"), (76, -30, 66, 88, "#D9B878"), (162, -14, 46, 58, "#A5583A"), (-88, 30, 32, 36, "#D9B878"), (24, 34, 30, 32, "#A5583A"), (118, 34, 30, 34, "#5B5660")): m.lathe([(3, r), (h*.45, r*.56), (h*.92, r*.08), (h, 1)], [shade(c, .92), c, shade(c, 1.12)], x, 0, z, 17); [m.blob(m.rnd.uniform(3, 5), [c, shade(c, .85)], x+r*.94*math.cos(a), 4, z+r*.94*math.sin(a), .2, 0) for a in (.5, 1.2, 1.9, 2.6)]
    for x0, x1, h, z, c in ((-206, -138, 92, -20, SAR), (-100, -34, 112, -34, OR), (8, 76, 104, -30, SAR), (206, 162, 74, -14, OR)): m.prism([(x0-3, 8), (x0+3, 8), (x1+3, h), (x1-3, h+5)], 7, c, "z", z-3.5); [m.tube([(x0+(x1-x0)*t, 3, z+s*7), (x0+(x1-x0)*t, 8+(h-8)*t, z+s*2)], 1.0, CEL, 4) for t in (.3, .6, .9) for s in (-1, 1)]; m.box(11, 8, 10, "#4A5560", x1, h, z, .5); m.lathe([(-h*.10, .4), (0, 2)], shade("#A5583A", .9), x1, h, z, 6)
    fabrika_(m, -160, 44, 60, 30, 24, "#3F78B8", tip=2); m.box(26, 60, 22, "#D8DCE0", -8, 3, 14, .6); m.box(28, 7, 24, OR, -8, 50, 14); m.prism([(-8, 58), (74, 26), (74, 31), (-8, 63)], 6, SAR, "z", 12); [m.box(14, 8, 8, SAR, x, 3, 60, .8) or m.box(6, 5, 7, GLASSB, x+5, 10, 60, .4) for x in (-50, 60, 150)]; agac(m, 80, 68, 84); return m
def vinc():
    """Dev sarı köprü vinci ve çelik montaj sahası."""
    m = C("dev_kopru_vinci", "Dev sarı köprü vinci", 12000); Z(m, c="#A9A8A2"); c = SAR
    for z in (-14, 14):
        [m.prism([(s*118-16, 3), (s*118-9, 3), (s*118+3, 132), (s*118-3, 132)], 5, c, "z", z-2.5) or m.prism([(s*118+9, 3), (s*118+16, 3), (s*118+3, 132), (s*118-3, 132)], 5, c, "z", z-2.5) or m.box(20, 4, 5, c, s*118, 60, z-2.5) for s in (-1, 1)]
    m.box(300, 20, 12, c, 0, 130, -14); m.box(300, 20, 12, c, 0, 130, 14); m.box(302, 3, 42, shade(c, .85), 0, 150, 0); [m.box(24, 14, 1, INK, -126+28*i, 133, 20.4) or m.box(24, 14, 1.2, c, -112+28*i, 133, 20.4) for i in range(9)]; [m.box(32, 6, 38, INK, s*118, 2, 0) for s in (-1, 1)]; m.box(26, 14, 34, KIR, -34, 150, 0, 1); [m.tube([(x, 130, z), (x, 86, z)], .7, INK, 4) for x in (-42, -26) for z in (-8, 8)]; m.box(46, 26, 34, "#E9ECEE", -34, 60, 0, 1); m.box(47, 6, 35, OR, -34, 74, 0); [m.box(5, 6, 1, GLASSB, -50+8*i, 65, 17.4) for i in range(5)]
    [kafes(m, 40, h, 30, q, 4, x, -4, 3, 1.8, False) for x, h, q in ((30, 64, OR), (72, 48, MAVI))]; fabrika_(m, -180, -34, 60, 58, 60, "#3F78B8", tip=2); fabrika_(m, 182, -34, 60, 52, 60, "#D8DCE0", OR, 2); [m.box(24, 14, 18, q, x, 3, 48, .6) for x, q in ((-90, KIR), (-60, SAR), (-6, MAVI), (24, OR), (96, KIR))]; [baca(m, 4, h, x, -60, 3, BEY, bc=KIR) for x, h in ((-70, 120), (60, 134))]; duman(m, 60, 134, -60, 7, 5); agac(m, 70, 62, 84); return m
def balon_a(): return balonu("balon_sanayi", "Sarı siyah balon", [SAR, "#2A2D33", SAR])
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (dag_s, rafineri, kuleler, firin, silolar, trafo, kureler, kopru, bacalar, konv, vinc, balon_a)]
