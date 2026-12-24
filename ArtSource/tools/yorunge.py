"""Uzay takımı: kubbe, silindir modül, güneş paneli, çanak, mürettebatlı keşif roketi, astronot, bitki kubbesi, iniş ayağı, gezegen."""
from halk import *
from ocak import kristal, yigin
from isikli import boru, daire, cerceve, simge
BEY, GRI, KOY, INK, CEL = "#EEF0F3", "#B4BAC6", "#4A5268", "#17191D", "#8A929B"; TUR_, SAR, TEAL, MOR, KIR = "#E8621A", "#E0A21E", "#128E9A", "#6A2AC8", "#C8281E"
CY, PK, GR, SICAK = "#18E6F2", "#FF2A92", "#2EE67A", "#FFD27A"; CAMU = ["#4FB8D8", "#3A9CC4", "#74D0E6", "#48AACE"]; PAN = ["#1D3FA8", "#16328A"]
KAYU = ["#C8683A", "#B0542C", "#DA7E48", "#9C4826"]; KAYM = ["#7A5AA8", "#664894", "#8E6CBC", "#563C80"]; KTUR, KMOR, KPEM = ["#18C8B8", "#0EA898", "#3FE8D4"], ["#8A3FE0", "#6E2AC0", "#B06AF8"], ["#E83F9A", "#C82A80", "#FF6AB8"]
def cember(m, r, x, y, z, c, t=.06, n=18, ax="y"): m.tube([(x+r*math.cos(a), y, z+r*math.sin(a)) if ax == "y" else (x+r*math.cos(a), y+r*math.sin(a), z) if ax == "z" else (x, y+r*math.sin(a), z+r*math.cos(a)) for a in [2*math.pi*i/n for i in range(n)]], t, c, 4, closed=True)
def kubbe(m, r, x=0, z=0, y=0, c=None, taban=BEY, serit=TUR_, n=14, bas=.55, kapi=True, kaburga=True):
    """Cam panelli, kaburgalı kubbe."""
    c = c or CAMU; m.lathe([(0, r*1.06), (bas, r*1.06), (bas+.12, r*1.0)], [taban, taban], x, y, z, n); m.lathe([(bas*.4, r*1.075), (bas*.7, r*1.075)], serit, x, y, z, n); H = [(r*math.cos(t), bas+.1+r*.86*math.sin(t)) for t in [math.pi/2*j/5 for j in range(6)]]
    P = [[(x+q*math.cos(2*math.pi*i/n), y+h, z+q*math.sin(2*math.pi*i/n)) for i in range(n)] for q, h in H[:-1]]; m.rings(P+[[(x+.05*math.cos(2*math.pi*i/n), y+H[-1][1], z+.05*math.sin(2*math.pi*i/n)) for i in range(n)]], [[c[(i+2*j) % len(c)] for i in range(n)] for j in range(5)])
    if kaburga: [m.tube([(x+q*1.01*math.cos(a), y+h+.02, z+q*1.01*math.sin(a)) for q, h in H], r*.018+.02, taban, 4) for a in [2*math.pi*i/(n//2) for i in range(n//2)]]
    if kapi: gecitk(m, x, y, z+r*1.02, 1.0 if r > 3 else .7, serit)
def gecitk(m, x, y, z, k=1.0, c=TUR_): m.prism([(x-1.1*k, y), (x+1.1*k, y), (x+1.1*k, y+1.7*k), (x+.6*k, y+2.4*k), (x-.6*k, y+2.4*k), (x-1.1*k, y+1.7*k)], 1.2*k, BEY, "z", z-.7*k); m.prism([(x-.74*k, y+.05), (x+.74*k, y+.05), (x+.74*k, y+1.6*k), (x+.4*k, y+2.1*k), (x-.4*k, y+2.1*k), (x-.74*k, y+1.6*k)], .08, c, "z", z+.48*k); m.box(.7*k, .34*k, .06, "#22304F", x, y+1.35*k, z+.58*k)
def modul(m, L, r, x=0, y=0, z=0, ax="x", c=BEY, s=TUR_, pen=3, n=14, cap=GRI):
    """Yatay silindir yaşam modülü; y alt nokta."""
    cy = y+r; F = [(-L/2, r*.55), (-L/2+r*.35, r), (-L*.22, r), (-L*.22+.01, r*1.05), (-L*.12, r*1.05), (-L*.12+.01, r), (L/2-r*.35, r), (L/2, r*.55)]; m.lathe(F, [cap, c, s, s, s, c, cap], x, cy, z, n, ax, capcol=INK)
    for i in range(pen):
        q = -L*.02+L*.40*(i+.2)/pen
        if ax == "x": m.lathe([(r*.9, r*.24), (r*1.04, r*.24)], INK, x+q, cy+r*.12, z, 9, "z", capcol=SICAK if i % 2 else "#4FB8D8")
        else: [m.lathe([(s_*r*1.04, r*.22), (s_*r*.9, r*.22)][::s_], INK, x, cy+r*.12, z+q, 9, "x", capcol=SICAK) for s_ in (-1, 1)]
def bacak(m, L, r, x=0, y=0, z=0, h=1.0, c=KOY): [m.box(.28, h+r*.4, .28, c, x+a*L*.32, y, z+b*r*.62) or m.box(.7, .14, .7, c, x+a*L*.32, y, z+b*r*.62) for a in (-1, 1) for b in (-1, 1)]
def gunes(m, w, h, x=0, y=0, z=0, rx=-52, ry=0, nx=4, ny=2, t=.12):
    """Eğik güneş paneli; merkez y."""
    with m.at(x, y, z, rx=rx, ry=ry): m.box(w, h, t, BEY, 0, -h/2, 0); [m.box(w/nx*.86, h/ny*.86, .04, PAN[(i+j) % 2], -w/2+w*(i+.5)/nx, -h/2+h*(j+.07)/ny, t/2+.01) for i in range(nx) for j in range(ny)]
def canak(m, r, x, y, z, rx=-40, ry=0, c=BEY, s=TUR_, n=14):
    """Haberleşme çanağı; merkez x,y,z, yüzü +z'ye dönük, rx ile yukarı kalkar."""
    with m.at(x, y, z, rx=rx, ry=ry): m.lathe([(-.34*r, .12*r), (-.30*r, .30*r), (-.14*r, .70*r), (.06*r, r), (.11*r, r), (-.08*r, .68*r), (-.22*r, .28*r), (-.24*r, .02)], [CEL, c, c, s, c, GRI, c], 0, 0, 0, n, "z"); [m.tube([(.62*r*math.cos(a), .62*r*math.sin(a), -.06*r), (0, 0, .56*r)], .025*r+.01, CEL, 3) for a in (.5, 2.6, 4.7)]; m.lathe([(.48*r, .09*r), (.62*r, .12*r)], s, 0, 0, 0, 7, "z")
def roket(m, h, r, x=0, z=0, y=0, c=BEY, s=TUR_, n=12, ayak=True, yan=True):
    """Pencereli, iniş ayaklı mürettebatlı keşif roketi."""
    b = y+(h*.07 if ayak else 0); H = h*.93 if ayak else h
    m.lathe([(0, r*.62), (H*.05, r*.72), (H*.05+.01, r), (H*.18, r), (H*.18+.01, r*1.03), (H*.24, r*1.03), (H*.24+.01, r), (H*.62, r), (H*.62+.01, r*1.03), (H*.66, r*1.03), (H*.66+.01, r), (H*.74, r*.96), (H*.86, r*.66), (H*.95, r*.28), (H, .02)], [CEL, INK, c, s, s, s, c, s, s, s, c, c, s, s], x, b, z, n)
    [m.lathe([(r*.86, r*.20), (r*1.05, r*.20)], INK, x, b+H*q, z, 9, "z", capcol="#4FB8D8") for q in (.70, .56, .48)]; [m.box(r*.5, H*.012, r*.1, KOY, x, b+H*(.28+.03*i), z+r) for i in range(5)]
    if yan: [m.lathe([(0, r*.30), (H*.03, r*.40), (H*.36, r*.40), (H*.45, .04)], [INK, c, s], x+q*r*1.36, b+H*.02, z, 9) or m.box(r*.5, H*.02, r*.3, CEL, x+q*r*1.1, b+H*.30, z) for q in (-1, 1)]
    if ayak: [m.tube([(x+r*.8*math.cos(a), b+H*.12, z+r*.8*math.sin(a)), (x+r*1.9*math.cos(a), y+h*.012, z+r*1.9*math.sin(a))], r*.12, KOY, 5) or m.lathe([(0, r*.34), (h*.012, r*.30)], CEL, x+r*1.9*math.cos(a), y, z+r*1.9*math.sin(a), 7) for a in [math.pi/4+math.pi/2*i for i in range(4)]]
def astronot(m, x=0, z=0, y=0, c=TUR_, ry=0, el=0):
    with m.at(x, y, z, ry=ry): [m.box(.2, .8, .24, BEY, s*.14, 0, 0, .04) or m.box(.22, .16, .3, c, s*.14, 0, .03, .03) for s in (-1, 1)]; m.box(.58, .7, .38, BEY, 0, .78, 0, .06); m.box(.6, .1, .4, c, 0, .98, 0, .02); m.box(.46, .62, .24, GRI, 0, .84, -.28, .04); m.box(.2, .14, .05, c, 0, 1.18, .2); m.tube([(-.32, 1.4, 0), (-.46, 1.1, .05), (-.40, .82, .16)], .09, BEY, 5); m.tube([(.32, 1.4, 0), (.5, 1.7 if el else 1.1, .05), (.46, 2.05 if el else .82, .16)], .09, BEY, 5); m.blob(.29, BEY, 0, 1.72, 0, 0, 1); m.blob(.22, "#E0A21E", 0, 1.73, .13, 0, 1, (1, .8, .9))
def seraf(m, r, x=0, z=0, y=0, n=12, agac=None, taban=BEY, serit=GR):
    """Kaburgalı açık bahçe kubbesi; içindeki ağaçlar görünür."""
    m.lathe([(0, r*1.05), (.7, r*1.05), (.75, r*.97), (.6, r*.95)], [taban, taban, GRI], x, y, z, n, capcol="#5AA83E"); cember(m, r*1.06, x, y+.42, z, serit, .07, n); H = [(r*math.cos(t), .7+r*.92*math.sin(t)) for t in [math.pi/2*j/5 for j in range(6)]]; [m.tube([(x+q*math.cos(a), y+h, z+q*math.sin(a)) for q, h in H], .09, taban, 4) for a in [2*math.pi*i/n for i in range(n)]]; [cember(m, H[j][0], x, y+H[j][1], z, taban, .08, n) for j in (1, 2, 3, 4)]; agac and agac(m)
def kasa(m, x, y, z, w=1.6, h=1.3, d=1.3, c=TUR_): m.box(w, h, d, c, x, y, z, .06); [m.box(w+.05, .12, d+.05, INK, x, y+h*q, z) for q in (.04, .86)]; m.box(w*.4, h*.34, .05, BEY, x, y+h*.36, z+d/2+.01)
def krater(m, r, h, x=0, z=0, c=KAYU, ic=None, n=16):
    R = m.rnd; J = [R.uniform(.88, 1.14) for _ in range(n)]; V_ = [R.uniform(.8, 1.2) for _ in range(n)]; P = [[(x+r*q*math.cos(2*math.pi*i/n)*(J[i] if 0 < k < 4 else 1), max(0, h*y*(V_[i] if k == 2 else 1)), z+r*q*math.sin(2*math.pi*i/n)*(J[i] if 0 < k < 4 else 1)) for i in range(n)] for k, (q, y) in enumerate(((1.42, 0), (1.18, .45), (1.0, 1.0), (.84, .62), (.62, .16)))]; m.rings(P, [[c[(i+j) % len(c)] for i in range(n)] for j in range(4)]); m.lathe([(0, r*.7), (h*.17, r*.7)], c[-1], x, 0, z, n, capcol=ic or c[-1])
