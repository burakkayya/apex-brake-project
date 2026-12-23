"""Şehir binaları (yeni tarz). Yola bakan yüz +Z, taban y = 0, merkez orijin. Yazı ve gerçek marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cevre import *
B = lambda k, t, lim=5000, tough="break": M(k, t, "bina", tough, lim)

def walkup(key, title, w, d, fl, col, fr=FRAME, cols=(4, 3), H=3.3, base=None, trim=CREAM, ground="door", band=True, **k):
    """Tuğla apartman gövdesi; döner: (model, çatı kotu)."""
    m = B(key, title, k.pop("lim", 6000)); g = 3.6; top = g+fl*H
    m.box(w+.16, .55, d+.16, base or CONC); m.box(w, g, d, col if ground == "door" else shade(col, .9), 0, 0, 0)
    for i in range(fl): m.box(w-.02*(i % 2), H, d-.02*(i % 2), col, 0, g+i*H, 0)
    if band:
        for i in range(fl+1):
            if i in (0, fl) or fl < 4: m.box(w+.18, .20, d+.18, trim, 0, g+i*H-.12, 0, .03)
    around(m, w, d, cols, [g+.85+i*H for i in range(fl)], frame=fr, lintel=trim, **k); return m, top

def walkup_corner():
    m, t = walkup("walkup_corner", "Köşe apartmanı", 11, 10, 3, BRICK, ground="shop")
    with m.at(z=5): shopfront(m, 10.4, col="#24413A", sign=("#24413A", "#F0C860", 6), awn=("#1F2A2C", "#1F2A2C"), door_at=-.34)
    with m.at(x=5.5, ry=90): shopfront(m, 9.4, col="#24413A", awn=("#1F2A2C", "#1F2A2C"), door_at=.3)
    parapet(m, 11, 10, t, BRICK); watertank(m, 2.6, t+.1, -1.6); solar(m, -2.6, t+.1, 1.6, 3); acunit(m, -3.4, t+.1, -2.6); dish(m, 4.6, t+.9, 4.0); vent(m, -.4, t+.1, -3.4); return m
def walkup_escape():
    m, t = walkup("walkup_escape", "Yangın merdivenli apartman", 10, 9, 4, "#A94F34")
    with m.at(z=4.5): door(m, -3.4, steps=2); window(m, 0, 1.1, 1.3, 1.7, lintel=CREAM); window(m, 3, 1.1, 1.3, 1.7, lintel=CREAM); escape(m, 10, [4.0+i*3.3 for i in range(4)], 1.2, 3.4); awning(m, -3.4, 3.35, 1.9, 1.0, .4, GREEN, WHITE)
    cornice(m, 10, 9, t, CREAM); parapet(m, 9.6, 8.6, t+.4, "#A94F34", .5); chimney(m, -3, t+.4, -2, col="#A94F34"); m.box(2.4, 2.2, 2.4, "#94452D", 2, t+.4, -1.6); m.box(2.7, .16, 2.7, DARK, 2, t+2.6, -1.6); vent(m, -1, t+.5, 1.5); dish(m, .3, t+.5, 3); return m
def walkup_bay():
    m = B("walkup_bay", "Cumbalı apartman", 6000); w, d, t = 12, 9, 10.6; c = "#C0663F"; m.box(w+.2, .6, d+.2, CONC); m.box(w, t, d, c); around(m, w, d, (0, 3), [1.2, 4.6, 7.9], sides=(1, 3), lintel=CREAM); 
    with m.at(z=-d/2, ry=180): windows(m, w, 4, [1.2, 4.6, 7.9], lintel=CREAM)
    for x in (-3.9, 3.9):   # iki yarım altıgen cumba
        P = [(x-1.9, d/2-.1), (x-1.15, d/2+1.1), (x+1.15, d/2+1.1), (x+1.9, d/2-.1)]; m.prism(P, t-.6, shade(c, 1.06), "y", .6)
        for y in (.6, 3.7, 7.0, t-.05): m.prism([(x-2.05, d/2-.1), (x-1.22, d/2+1.24), (x+1.22, d/2+1.24), (x+2.05, d/2-.1)], .22, CREAM, "y", y)
        for y in (1.2, 4.5, 7.8):
            with m.at(x, 0, d/2+1.1): window(m, 0, y, 1.3, 1.75, sill=False)
            for s in (-1, 1):
                with m.at(x+s*1.525, 0, d/2+.5, ry=s*58): window(m, 0, y, .72, 1.75, bars=0, sill=False)
    with m.at(z=d/2):
        door(m, 0, 1.3, 2.4, "#6A2E22", steps=3); m.box(3.0, .3, 1.5, CREAM, 0, 3.4, .8, .05); [m.cyl(.13, 2.9, CREAM, q, .5, 1.35, 8) for q in (-1.3, 1.3)]; [window(m, 0, y, 1.3, 1.75, lintel=CREAM) for y in (4.6, 7.9)]
    cornice(m, w, d, t, CREAM, .6); m.box(w-.6, .1, d-.6, "#7E8082", 0, t+.5, 0); skylight(m, 3, t+.5, -1); skylight(m, -3, t+.5, -1); acunit(m, 0, t+.5, -2.5); railing(m, -5.6, 5.6, t+.5, d/2, .8); return m
def rowhouse(key, title, col, door_c, fl=2, dormer=True):
    m = B(key, title, 4000); w, d, t = 6.6, 9, 3.4*(fl)+1.2; m.box(w+.12, 1.0, d+.12, "#A79E8E"); m.box(w, t, d, col); around(m, w, d, (3, 2), [1.7+3.3*i for i in range(1, fl)], lintel=CREAM, sides=(0, 2)); around(m, w, d, (3, 2), [1.7+3.3*i for i in range(fl)], lintel=CREAM, sides=(1, 3), bars=0)
    with m.at(z=d/2): door(m, -1.9, 1.15, 2.3, door_c, y=0, steps=5, stepcol="#B7AE9E"); [window(m, q, 1.7, 1.1, 1.8, lintel=CREAM) for q in (.35, 2.15)]; [m.tube([(q, 1.0, .3), (q, 1.9, .3), (q, .95, 1.75), (q, 0, 1.75)], .035, DARK, 5) for q in (-2.75, -1.05)]
    cornice(m, w, d, t, CREAM, .5, .3)
    if dormer:   # mansart çatı
        r = lambda q, y: [(-w/2-.1+q, y, d/2+.1-q), (w/2+.1-q, y, d/2+.1-q), (w/2+.1-q, y, -d/2-.1+q), (-w/2-.1+q, y, -d/2-.1+q)]
        m.rings([r(0, t+.45), r(.75, t+2.6), r(1.0, t+2.75)], ["#5B626C", "#4A5059"]); 
        for q in (-1.7, 1.7): m.box(1.3, 1.7, 1.0, CREAM, q, t+.7, d/2-.45); m.prism([(q-.85, t+2.4), (q+.85, t+2.4), (q, t+3.0)], 1.1, "#4A5059", "z", d/2-1.0); m.box(.8, 1.1, .05, GLASS, q, t+1.0, d/2+.06)
        chimney(m, 2.2, t+2.0, -2, col=col)
    else: parapet(m, w-.3, d-.3, t+.4, col, .5); vent(m, 1, t+.5, -1); acunit(m, -1.4, t+.5, -2)
    return m
def rowhouse_red(): return rowhouse("rowhouse_red", "Mansart çatılı sıra ev", "#B25A3C", "#1F4A56")
def rowhouse_cream(): return rowhouse("rowhouse_cream", "Taş sıra ev", "#D8C6A2", "#7A2A24", 3, False)
def rowhouse_blue(): return rowhouse("rowhouse_blue", "Boyalı sıra ev", "#6E93A6", "#C98A2B")
def loft():
    m = B("loft", "Dönüştürülmüş fabrika loftu", 5500); w, d, t = 14, 10, 11.2; c = "#A65A3A"; m.box(w, t, d, c); m.box(w+.2, .7, d+.2, CONCD)
    for W, p in four(w, d):
        with m.at(**p):
            n = 4 if W > 12 else 3
            for i in range(n+1): m.box(.55, t+.3, .24, shade(c, .88), -W/2+.27+(W-.54)*i/n, 0, .08)
            for i in range(n):
                x = -W/2+.27+(W-.54)*(i+.5)/n
                for y in (1.1, 4.5, 7.9): m.box((W-.54)/n-.9, 2.4, .06, GLASSB, x, y, .03); [m.box((W-.54)/n-.9, .06, .06, DARK, x, y+2.4*q, .07) for q in (.33, .66, .98)]; [m.box(.06, 2.4, .06, DARK, x+(q-.5)*((W-.54)/n-.9)*.66, y, .07) for q in (0, .5, 1)]; m.box((W-.54)/n-.6, .16, .2, CONC, x, y-.16, .08)
    with m.at(z=d/2): m.box(2.8, 3.0, .16, DARK, -5.0, 0, .12); m.box(2.4, 2.6, .05, "#C9702F", -5.0, .15, .22); awning(m, 0, 3.6, 3.4, 1.4, .5, "#3A3F45", "#3A3F45")
    parapet(m, w, d, t, c, .9); watertank(m, -4, t+.1, -1.6, 1.7, 3.0, 2.6); m.box(4.2, 1.7, 2.4, "#C9CBC8", 3, t+.1, -2, .06); m.tube([(5, t+1, -2), (5.6, t+1, -2), (5.6, t+1, 2.5), (5.6, t+.2, 2.5)], .32, "#C9CBC8", 8); solar(m, 1.5, t+.1, 2, 3); return m
def shops(key, title, col, spec, h=4.4):
    m = B(key, title, 4500); n = len(spec); w = 4.6*n; d = 8; m.box(w, h, d, col); m.box(w+.1, .3, d+.1, CONCD)
    for i, (c, sg, aw) in enumerate(spec):
        with m.at(-w/2+4.6*(i+.5), 0, d/2): shopfront(m, 4.3, col=c, sign=sg, awn=aw, door_at=(-.28, .28, 0)[i % 3])
    m.box(w+.3, .3, d+.3, CREAM, 0, h-.2, 0, .04); parapet(m, w, d, h, col, .6)
    for i in range(n): acunit(m, -w/2+4.6*(i+.5), h+.1, -1.8, .9)
    with m.at(z=-d/2, ry=180): windows(m, w, 2*n, [1.6], 1.0, 1.2)
    return m
def shops_a(): return shops("shops_a", "Üçlü dükkân sırası", SAND, [("#8E2F2A", ("#8E2F2A", "#F6E7C2"), (RED, WHITE)), ("#2C5A70", ("#2C5A70", "#F6E7C2", 4), (BLUE, WHITE)), ("#3F6B3C", ("#3F6B3C", "#F6E7C2", 6), (GREEN, WHITE))])
def shops_b(): return shops("shops_b", "Köşe market", "#C77B4A", [("#D79A26", ("#26303A", "#F2B91E", 5), (YEL, WHITE)), ("#26303A", ("#D79A26", "#26303A", 4), ("#26303A", "#D79A26"))])
def cafe():
    m = B("cafe", "Teraslı kafe", 5000); w, d = 9, 8; m.box(w, 4, d, "#B9603C"); m.box(w+.1, .4, d+.1, CONC)
    with m.at(z=d/2): shopfront(m, 8.6, col="#3B2A22", sign=("#3B2A22", "#F3D9A0", 4), awn=("#E8B23A", WHITE), door_at=0)
    parapet(m, w, d, 4, "#B9603C", .5); m.box(5, 2.8, 5, "#A85435", -1.6, 4, -1); m.box(5.3, .2, 5.3, CREAM, -1.6, 6.8, -1); 
    with m.at(-1.6, 0, 1.5): windows(m, 5, 2, [4.9], 1.2, 1.3)
    railing(m, -4.3, 4.3, 4.5, d/2-.15, .7)
    for x in (2.6,): m.cyl(.05, 2.3, DARK, x, 4.1, 1.8, 6); m.cyl(1.3, .5, "#E8B23A", x, 6.2, 1.8, 8, r2=.05); m.cyl(.5, .06, WOOD, x, 4.9, 1.8, 10); m.cyl(.05, .8, DARK, x, 4.1, 1.8, 6)
    # çatı panosu: fincan amblemi
    m.box(3.4, 1.9, .16, "#F3EFE2", 1.9, 5.0, -2.6, .04); m.box(3.2, .5, .04, "#E2702A", 1.9, 5.05, -2.5); m.cyl(.34, .6, "#8E2F2A", 1.9, 5.6, -2.45, 10); m.tube([(2.2, 6.1, -2.45), (2.5, 6.0, -2.45), (2.45, 5.75, -2.45), (2.2, 5.7, -2.45)], .05, "#8E2F2A", 5); [m.box(.12, 1.3, .12, DARK, q, 4.1, -2.7) for q in (.6, 3.2)]
    return m
def diner():
    m = B("diner", "Krom lokanta", 4500); w, d = 12, 6.4
    P = rrect(w, d, 1.3, 3); r = lambda k, y: [(x*k, y, -z*k) for x, z in P]
    m.rings([r(1.02, 0), r(1.02, .5)], CONCD); m.rings([r(1, .5), r(1, 1.3)], "#D9DDE1"); m.rings([r(1.005, 1.3), r(1.005, 1.46)], RED); m.rings([r(.985, 1.46), r(.985, 2.9)], GLASSB); m.rings([r(1.01, 2.9), r(1.01, 3.3)], "#E9ECEF"); m.rings([r(1.03, 3.3), r(1.03, 3.5)], RED); m.rings([r(1.0, 3.5), r(.90, 4.0)], "#C9CED3")
    for i in range(9): m.box(.12, 1.5, .14, "#E9ECEF", -4.4+1.1*i, 1.43, d/2-.03); m.box(.12, 1.5, .14, "#E9ECEF", -4.4+1.1*i, 1.43, -d/2+.03)
    m.box(1.9, 3.1, 1.2, "#E9ECEF", 0, 0, d/2+.3, .06); m.box(1.2, 2.4, .06, GLASS, 0, .3, d/2+.92); m.box(2.1, .22, 1.5, RED, 0, 3.1, d/2+.3, .04)
    m.box(4.6, 1.2, .3, RED, 0, 4.1, 1, .05); [m.box(.5, .56, .08, "#FFE9A8", -1.65+.82*i, 4.42, 1.18) for i in range(5)]; m.cyl(.42, .14, YEL, 2.9, 4.6, .93, 10, axis="z"); acunit(m, -3.6, 4, -.8); vent(m, 3.4, 4, -1.4); return m
def tower_glass():
    m = B("tower_glass", "Kavisli cam kule", 6500, "solid"); n = 16; H = 46
    ring = lambda k, y: [(x*k*5.6, y, -z*k*5.0) for x, z in [(math.copysign(abs(math.cos(a))**.72, math.cos(a)), math.copysign(abs(math.sin(a))**.72, math.sin(a))) for a in [2*math.pi*(i+.5)/n for i in range(n)]]]
    m.rings([ring(1.12, 0), ring(1.12, 1.0)], CONC); m.rings([ring(.94, 1.0), ring(.94, 5)], GLASSB); m.rings([ring(1.12, 5), ring(1.12, 5.5)], WHITE)
    for i in range(12): y = 5.5+i*3.2; m.rings([ring(.97, y), ring(.97, y+2.55)], [["#3F6E9E" if j % 4 else "#5F92C0" for j in range(n)]]); m.rings([ring(1.02, y+2.55), ring(1.02, y+3.2)], WHITE)
    for i in (1.5, 5.5, 9.5, 13.5):
        a = 2*math.pi*(i+.5)/n; c = ring(1.02, 0)[int(i)]; e = ring(1.02, 0)[(int(i)+1) % n]; x, z = (c[0]+e[0])/2, (c[2]+e[2])/2; m.box(1.3, 41, 1.3, "#E8EAEC", x*.98, 5, z*.98, .12)
    m.rings([ring(.8, 43.9), ring(.8, 45.6)], WHITE); m.rings([ring(.55, 45.6), ring(.55, 47.4)], "#C9CED3"); m.cyl(.12, 5, STEEL, 0, 47.4, 0, 6); m.cyl(.2, .35, RED, 0, 52.4, 0, 6); return m
def slab_tower(key, title, w, d, fl, glass, ribs, crown, fh=3.2):
    """Düşey kaburgalı ofis kulesi: cam çekirdek, kat bantları, kolon kaburgaları."""
    m = B(key, title, 6500, "solid"); t = 5+fl*fh; m.box(w+1.6, .5, d+1.6, CONC); m.box(w-.5, 4.6, d-.5, GLASSB, 0, .4, 0); m.box(w+.5, .6, d+.5, ribs, 0, 4.7, 0, .06); m.box(w-.3, fl*fh, d-.3, glass, 0, 5.2, 0)
    for i in range(1, fl): m.box(w-.08, .55, d-.08, shade(ribs, .94), 0, 5+i*fh, 0)
    for W, p in four(w, d):
        with m.at(**p):
            n = max(3, round(W/1.7))
            for i in range(n+1): m.box(.34, t-4.9+.4, .34, ribs, -W/2+.17+(W-.34)*i/n, 5.0, 0)
    for x in (-w/2, w/2):
        for z in (-d/2, d/2): m.box(.9, t+.6, .9, ribs, x, 0, z, .08)
    crown(m, t); 
    with m.at(z=d/2): m.box(4.2, .24, 2.4, DARK, 0, 3.4, 1.1, .04); [m.box(.14, 3.2, .14, STEEL, q, .3, 2.1) for q in (-1.9, 1.9)]; m.box(2.6, 2.7, .1, GLASS, 0, .5, -.2)
    return m
def tower_blue():
    def crown(m, t): m.box(10.4, 1.2, 9.4, WHITE, 0, t+.4, 0, .06); m.box(7, 2.4, 6, "#C9CED3", 0, t+1.6, 0, .05); [m.cyl(.8, .4, DARK, q, t+4.0, 0, 10) for q in (-2, 2)]; m.box(5.2, 1.6, .3, "#28415C", 0, t+1.7, 4.4, .04); m.box(3.8, .5, .1, "#F0C860", 0, t+2.2, 4.58)
    return slab_tower("tower_blue", "Mavi ofis kulesi", 10, 9, 12, "#33598A", "#DDE1E5", crown)
def tower_dark():
    def crown(m, t): m.box(9.2, .8, 9.2, "#3A3F47", 0, t+.4, 0, .05); m.box(6, 3.4, 6, "#454B54", 0, t+1.2, 0); m.box(3.4, 2.4, 3.4, "#3A3F47", 0, t+4.6, 0); m.cyl(.14, 7, STEEL, 0, t+7, 0, 6); m.cyl(.22, .4, RED, 0, t+14, 0, 6)
    return slab_tower("tower_dark", "Koyu cam kule", 8.8, 8.8, 15, "#24384B", "#59616C", crown)
def tower_stone():
    m = B("tower_stone", "Basamaklı taş kule", 6500, "solid"); c = "#D9CDB4"; y = 0
    for w, d, h in ((13, 11, 16), (10, 8.4, 13), (7, 6, 11), (4.4, 4, 5)):
        m.box(w, h, d, c, 0, y, 0)
        for W, p in four(w, d):
            with m.at(p.get("x", 0), y, p.get("z", 0), ry=p.get("ry", 0)):
                n = max(2, round(W/2.0))
                for i in range(n+1): m.box(.5, h+.5, .3, shade(c, 1.12), -W/2+.25+(W-.5)*i/n, 0, .10)
                for i in range(n):
                    x = -W/2+.25+(W-.5)*(i+.5)/n; m.box((W-.5)/n-.75, h-(3.8 if y == 0 else 1.6), .06, "#3B4F60", x, 3.2 if y == 0 else .8, .03)
                    for q in range(1, int((h-3)/3.0)+1): m.box((W-.5)/n-.75, .7, .10, "#A8926A", x, (3.0 if y == 0 else .3)+q*3.0, .05)
        m.box(w+.4, .5, d+.4, "#B89A5E", 0, y+h-.1, 0, .05); y += h
    m.rings([[(q*sx, y+.4, q*sz) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for q in (2.0,)]+[[(.12*sx, y+6, .12*sz) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]], "#8A6F3E"); m.cyl(.09, 3, STEEL, 0, y+6, 0, 5)
    with m.at(z=5.5): m.box(3.6, 4.2, .5, "#B89A5E", 0, 0, .1, .05); m.box(2.6, 3.4, .1, GLASS, 0, .1, .36)
    return m
def residence():
    m = B("residence", "Balkonlu konut bloğu", 7000, "solid"); w, d, fl = 13, 9, 7; c = "#E9E4D8"; m.box(w, 3.8+fl*3, d, c); m.box(w+.2, .4, d+.2, CONCD)
    for s in (-1, 1): m.box(1.2, 3.8+fl*3+.6, d+.5, "#C46B45", s*(w/2-.4), 0, 0)
    for i in range(fl):
        y = 3.9+i*3
        for z, r in ((d/2, 0), (-d/2, 180)):
            with m.at(0, 0, z, ry=r):
                for x in (-3.3, 0, 3.3): m.box(2.3, 2.2, .06, GLASSB, x, y+.05, .02); m.box(.08, 2.2, .06, WHITE, x, y+.05, .06)
                if r == 0: [balcony(m, x, y-.16, 2.7, 1.25, WHITE, solid="#8FB7C4" if (i+k) % 3 else "#E2A04A") for k, x in enumerate((-3.3, 0, 3.3))]
    with m.at(z=d/2): shopfront(m, 9.8, h=3.3, col="#3A4148", awn=None, sign=("#3A4148", "#E8ECEF", 6)); m.box(10, .18, 1.7, WHITE, 0, 3.45, .8)
    t = 3.8+fl*3; parapet(m, w, d, t, c, .8); m.box(4, 2.4, 3.4, "#D5D0C4", 0, t, -1.6); acunit(m, 4, t+.1, 1); acunit(m, -4, t+.1, 1); [bush(m, .5, n=2, x=q, z=2.6, y=t+.55) for q in (-1.4, 1.4)]; [planter(m, 1.6, .8, .6, WOOD, q, 2.6, t+.1) for q in (-1.4, 1.4)]; return m
def hotel():
    m = B("hotel", "Klasik otel", 7000); w, d, fl = 15, 10, 4; c = "#6B6258"; t = 4.4+fl*3.2; m.box(w, t, d, c); m.box(w+.3, .8, d+.3, CREAM)
    around(m, w, d, (6, 4), [5.2+i*3.2 for i in range(fl)], w=1.0, h=1.7, lintel=CREAM, skip=((2, 0), (3, 0)))
    for y in (4.2, 7.4, 10.6): m.box(w+.25, .28, d+.25, CREAM, 0, y, 0, .04)
    for x in (-w/2, w/2):
        for z in (-d/2, d/2): m.box(1.0, t, 1.0, CREAM, x, 0, z, .06)
    with m.at(z=d/2):
        m.box(5.4, .5, 3.4, CREAM, 0, 3.7, 1.7, .06); [m.cyl(.24, 3.7, CREAM, q, 0, 3.0, 10, r2=.2) for q in (-2.3, 2.3)]; m.box(3.2, 3.2, .1, GLASSB, 0, .2, .06); m.box(5.8, .2, 3.8, "#A8322C", 0, 0, 1.9); railing(m, -2.6, 2.6, 4.2, 3.3, .8); [windows(m, w, 6, [1.3], 1.1, 2.0, skip=((2, 0), (3, 0)), lintel=CREAM)]
    cornice(m, w, d, t, CREAM, .7, .45); parapet(m, w-.4, d-.4, t+.6, CREAM, .5); m.box(5, 2.2, .3, "#8E2F2A", 0, t+1.2, 3.6, .05); [m.box(.6, 1.0, .1, "#FFE2A0", -1.75+.88*i, t+1.8, 3.8) for i in range(5)]; [m.box(.14, 1.0, .14, DARK, q, t+.6, 3.5) for q in (-2, 2)]; [m.cyl(.05, 3.2, STEEL, q, t+.7, 4.4, 5) or m.box(1.2, .7, .03, f, q+.62, t+3.1, 4.4) for q, f in ((-6, RED), (5, BLUE))]; return m
def townhall():
    m = B("townhall", "Taş belediye binası", 7000); w, d, t = 16, 9, 9.4; c = "#DDAE62"; m.box(w, t, d, c); m.box(w+.4, 1.1, d+.4, shade(c, .8), 0, 0, 0, .06)
    around(m, w, d, (7, 3), [1.9, 5.6], w=1.0, h=2.2, frame="#EFD9A6", lintel="#EFD9A6", skip=((3, 0), (3, 1)))
    for x in (-w/2, w/2):   # köşe kuleleri
        m.lathe([(0, 1.5), (t+2.6, 1.5)], shade(c, 1.05), x, 0, d/2, 8); m.lathe([(0, 1.75), (.5, 1.75), (.5, 1.5)], shade(c, .85), x, t+2.6, d/2, 8); [m.box(.5, .7, .5, c, x+1.35*math.cos(a), t+3.1, d/2+1.35*math.sin(a)) for a in [math.pi/4*q for q in range(8)]]; m.box(.6, 1.9, .1, GLASS, x, 5.8, d/2+1.42); m.box(.6, 1.9, .1, GLASS, x, t+.2, d/2+1.42)
    with m.at(z=d/2):
        m.box(4.6, t+2, 1.0, shade(c, 1.05), 0, 0, .3); m.prism([(-2.7, t+2), (2.7, t+2), (0, t+4)], 1.3, "#EFD9A6", "z", -.3, .05); m.lathe([(0, 1.0), (.12, 1.0), (.14, .85)], ["#EFD9A6", "#EFD9A6"], 0, t-.2, .8, 14, "z", capcol=WHITE); m.box(.08, .62, .04, DARK, 0, t-.2, .98); m.box(.44, .08, .04, DARK, .2, t-.24, .98); door(m, 0, 2.0, 3.2, "#5A3B28"); m.box(3.2, .5, .5, "#EFD9A6", 0, 3.6, 1.0, .05); window(m, 0, 5.3, 1.6, 2.4, frame="#EFD9A6")
        for i in range(4): m.box(6-i*.5, .18, 2.4-i*.4, CONC, 0, i*.18, 1.6-i*.2)
    m.box(w+.3, .5, d+.3, "#EFD9A6", 0, t, 0, .05); [m.box(.7, .8, .5, c, -w/2+1.6+1.6*i, t+.5, d/2) for i in range(9) if abs(-w/2+1.6+1.6*i) > 2.8]
    m.rings([[(-w/2+.5, t+.5, d/2-.6), (w/2-.5, t+.5, d/2-.6), (w/2-.5, t+.5, -d/2+.4), (-w/2+.5, t+.5, -d/2+.4)], [(-w/2+2.6, t+2.9, .1), (w/2-2.6, t+2.9, .1), (w/2-2.6, t+2.9, -.1), (-w/2+2.6, t+2.9, -.1)]], "#5E6A64"); m.cyl(.07, 5, STEEL, 0, t+4, d/2+.3, 6); m.box(1.7, 1.0, .04, BLUE, .9, t+7.8, d/2+.3); return m
def firestation():
    m = B("firestation", "İtfaiye binası", 5500); w, d, t = 14, 9, 7.6; c = "#B23A2C"; m.box(w, t, d, c); m.box(w+.2, .5, d+.2, CONC)
    with m.at(z=d/2):
        for x in (-4.4, 0, 4.4): m.box(3.7, 4.0, .2, CREAM, x, 0, .04); m.box(3.2, 3.6, .1, "#D9DDE1", x, 0, .14); [m.box(3.2, .06, .04, "#9AA2AA", x, .6*q, .20) for q in range(1, 6)]; [m.box(.62, .5, .04, GLASS, x-1.1+.74*q, 2.45, .2) for q in range(4)]
        windows(m, w, 6, [5.0], 1.1, 1.5, lintel=CREAM); m.box(6, .6, .14, CREAM, 0, 4.2, .06); [m.box(.5, .3, .06, RED, -2.1+.7*i, 4.35, .15) for i in range(7)]
    around(m, w, d, (4, 3), [1.2, 5.0], sides=(1, 2, 3), lintel=CREAM); parapet(m, w, d, t, c, .7, cap=CREAM); m.box(3.2, 7, 3.2, c, w/2-1.6, t, -d/2+1.6); m.box(3.6, .4, 3.6, CREAM, w/2-1.6, t+7, -d/2+1.6, .05); [m.box(1.6, 2.4, 3.3, DARK, w/2-1.6, t+3.8, -d/2+1.6), m.box(3.3, 2.4, 1.6, DARK, w/2-1.6, t+3.8, -d/2+1.6)]; m.rings([[(w/2-1.6+q*sx, t+7.4, -d/2+1.6+q*sz) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for q in (1.9,)]+[[(w/2-1.6+.05*sx, t+9, -d/2+1.6+.05*sz) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]], "#5B626C"); return m
def parking():
    m = B("parking", "Katlı otopark", 6500, "solid"); w, d = 16, 11; c = "#C4C2BB"
    for i in range(5): y = i*3.1; m.box(w, .4, d, c, 0, y, 0, .04); [m.box(W, .95, .18, WHITE if i % 2 else "#D9D6CE", p.get("x", 0), y+.4, p.get("z", 0)) for W, p in ()]
    for i in range(1, 5):
        for W, p in four(w, d):
            with m.at(p.get("x", 0), 0, p.get("z", 0), ry=p.get("ry", 0)): m.box(W, .95, .18, "#DDDAD2", 0, i*3.1+.4, -.09)
    for x in (-7.4, -2.5, 2.5, 7.4):
        for z in (-5, 0, 5): m.box(.6, 12.6, .6, shade(c, .85), x, 0, z)
    m.box(12, 12.2, 7, "#3A3D42", 0, .2, -.6); m.box(3.4, 15.4, 3.4, "#E2A03A", -w/2+1.7, 0, d/2-1.2, .05); m.box(1.6, 1.6, .1, BLUE, -w/2+1.7, 12.8, d/2+.52, .05); m.box(.25, 1.1, .06, WHITE, -w/2+1.4, 13.05, d/2+.6); m.box(.5, .22, .06, WHITE, -w/2+1.75, 13.9, d/2+.6); m.box(.5, .2, .06, WHITE, -w/2+1.75, 13.5, d/2+.6); m.box(.2, .5, .06, WHITE, -w/2+2.0, 13.55, d/2+.6)
    m.box(4.4, .3, .3, YEL, 3.6, 2.6, d/2+.1); m.box(4.2, 2.4, .1, "#1E2126", 3.6, .1, d/2-.3); m.tube([(1.4, .9, d/2+.6), (5.4, .9, d/2+.6)], .06, RED, 6); m.box(.4, 1.1, .4, YEL, 1.4, 0, d/2+.6); [m.cyl(.08, 3, STEEL, x, 12.8, 0, 6) or m.box(1.4, .12, .3, DARK, x, 15.8, 0) for x in (-3, 4)]; return m
def gasstation():
    m = B("gasstation", "Akaryakıt istasyonu", 5500, "burst"); m.box(16, .16, 12, "#B9B6AE", 0, 0, 0, .04); m.box(11, .8, 7.4, WHITE, 1.5, 5, 1.6, .08); m.box(11.15, .3, 7.55, RED, 1.5, 5.25, 1.6)
    for x in (-1.6, 4.6):
        m.box(3.4, .22, 1.3, "#D9D6CE", x, .16, 1.6, .05); [m.box(.35, 4.7, .35, WHITE, x+q, .3, 1.6) for q in (-1.3, 1.3)]
        for q in (-.45, .45): m.box(.6, 1.7, .55, RED, x+q, .38, 1.6, .05); m.box(.42, .4, .6, "#26303A", x+q, 1.4, 1.6); m.tube([(x+q+.3, 1.5, 1.6), (x+q+.42, 1.1, 1.75), (x+q+.36, .7, 1.7), (x+q+.32, 1.2, 1.85)], .03, DARK, 5)
    m.box(10, 3.6, 4, "#E9E4D8", 0, .16, -4); m.box(10.2, .5, 4.2, RED, 0, 3.4, -4, .04)
    with m.at(z=-2): [m.box(1.9, 2.2, .06, GLASSB, x, .6, .02) for x in (-3.6, -1.4, 3.4)]; m.box(1.3, 2.5, .08, GLASS, 1.0, .16, .02)
    acunit(m, -2, 3.9, -4.4); m.box(.4, 6.5, .4, STEEL, -7, .1, 4.6); m.box(2.4, 3.2, .4, WHITE, -7, 4.6, 4.6, .06); m.box(2.1, .8, .44, RED, -7, 6.7, 4.6); [m.box(1.5, .4, .44, "#26303A", -7, 4.9+.6*i, 4.6) for i in range(3)]; m.cyl(.8, 3.2, "#D9DDE1", 5.8, .96, -4.6, 12, axis="x"); return m
def cinema():
    m = B("cinema", "Eski sinema", 5500); w, d, t = 12, 11, 10; c = "#7E3B3A"; m.box(w, t, d, c); m.box(w+.2, .5, d+.2, CONCD)
    with m.at(z=d/2):
        m.box(8.4, 1.5, 2.6, CREAM, 0, 3.4, 1.3, .06); m.box(8.0, .9, .06, "#FFF1C8", 0, 3.7, 2.62); [m.box(.5, .4, .04, "#26303A", -3+.85*i, 3.95, 2.67) for i in range(8) if i != 3]; [m.cyl(.09, .06, "#FFD25A", -4.05+.45*i, 3.34, 2.5, 6) for i in range(19)]
        for x in (-3.2, 0, 3.2): m.box(2.2, 2.8, .1, GLASS, x, .2, .02); m.box(.1, 2.8, .1, YEL, x, .2, .07)
        for x in (-4.9, 4.9): m.box(1.1, 1.8, .12, YEL, x, 1.0, .02); m.box(.9, 1.6, .06, "#2F6E7E", x, 1.1, .08)
        m.box(1.6, 8.4, .9, "#C8332B", 0, 5.0, .5, .08); [m.box(1.0, .9, .06, "#FFE2A0", 0, 5.7+1.25*i, .97) for i in range(6)]
        for x in (-4.4, -3.2, 3.2, 4.4): m.box(.5, 4.6, .2, shade(c, 1.2), x, 5.1, .06)
    m.box(w+.4, .5, d+.4, CREAM, 0, t, 0, .05); acunit(m, -3, t+.5, -2); acunit(m, 2, t+.5, -3); around(m, w, d, (3, 3), [2, 6], sides=(1, 2, 3), bars=0); return m
def warehouse():
    m = B("warehouse", "Tuğla depo", 4500); w, d, t = 15, 10, 6; c = "#9B5B43"; m.box(w, t, d, c); m.box(w+.2, .8, d+.2, CONCD)
    for s in (-1, 0, 1): m.prism([(s*5-2.5, t), (s*5+2.5, t), (s*5+2.5, t+.4), (s*5-1.9, t+2.6), (s*5-2.5, t+2.6)], d, "#7F868D", "z", -d/2); m.box(.08, 1.6, d-1, GLASSB, s*5-2.52, t+.7, 0)
    with m.at(z=d/2):
        for x in (-4.6, 4.6): m.box(4, 3.9, .16, DARK, x, 0, .02); m.box(3.6, 3.6, .08, "#4F7C8E", x, 0, .10); [m.box(3.6, .06, .05, "#3D6474", x, .45*q, .15) for q in range(1, 8)]; [m.cyl(.09, 1, YEL, x+q, 0, .8, 8) for q in (-2.1, 2.1)]
        door(m, 0, col="#3D6474"); m.box(5, 1.0, .1, "#E8DCC0", 0, 4.4, .04); [m.box(.5, .5, .05, "#9B5B43", -1.8+.72*i, 4.65, .11) for i in range(6)]
    around(m, w, d, (4, 3), [3.2], sides=(1, 2, 3), w=1.6, h=1.2, bars=2); return m
def site():
    m = B("site", "İnşaat halinde bina", 6500, "topple"); w, d = 10, 8; m.box(w+2, .2, d+2, "#A78F6C")
    for i in range(5):
        y = .2+i*3; m.box(w, .3, d, CONC, 0, y+2.7, 0) if i < 4 else None
        for x in (-4.5, 0, 4.5):
            for z in (-3.5, 3.5): m.box(.45, 2.7 if i < 4 else 1.5, .45, CONCD, x, y, z); [m.box(.04, .8, .04, "#A3512F", x+q, y+1.5, z+q) for q in (-.12, .12)] if i == 4 else None
    for i in range(2): m.box(w-.4, 2.6, .2, BRICK, 0, .2+i*3, -3.6); m.box(.2, 2.6, d-.6, BRICK, -4.6, .2+i*3, 0)
    for x in (-5.4, -1.8, 1.8, 5.4): m.cyl(.05, 11, YEL, x, .2, 5.2, 5); m.cyl(.05, 11, YEL, x, .2, 4.5, 5)
    for i in range(1, 6): m.box(11, .08, .8, WOOD, 0, i*2, 4.85); m.tube([(-5.4, i*2+1, 5.2), (5.4, i*2+1, 5.2)], .035, YEL, 4)
    [m.tube([(-5.4+3.6*i, 2*i+.2, 5.24), (-1.8+3.6*i, 2*i+4.2, 5.24)], .035, YEL, 4) for i in range(3)]; m.box(7, 3.6, .04, "#3E7F4A", 1.4, 4.4, 5.3); return m
def bank():
    m = B("bank", "Sütunlu banka", 5000); w, d = 13, 9; c = "#E4DDCB"; m.box(w, 7.4, d-1.6, c, 0, .7, -.8); [m.box(w+1.2-.5*i, .24, d+1.2-.5*i, "#CFC8B6", 0, .24*i, .2) for i in range(3)]
    for i in range(6): x = -5.4+2.16*i; m.lathe([(0, .62), (.25, .62), (.3, .46), (6.2, .38), (6.3, .56), (6.6, .60)], c, x, .72, 3.7, 12)
    m.box(w+.5, 1.1, d+.4, c, 0, 7.3, .1, .05); m.prism([(-w/2-.5, 8.4), (w/2+.5, 8.4), (0, 11.2)], d+.6, "#D5CDB8", "z", -d/2-.1, .05); m.prism([(-w/2+1.0, 8.7), (w/2-1.0, 8.7), (0, 10.7)], .06, "#B9AF97", "z", d/2+.49); m.cyl(.62, .1, "#C59A3C", 0, 9.4, d/2+.5, 12, axis="z")
    with m.at(z=d/2-1.6): door(m, 0, 2.2, 3.8, "#4F3A28", y=.72); [window(m, x, 2.2, 1.2, 2.8, sill=True) for x in (-4.3, 4.3)]
    around(m, w, d-1.6, (3, 3), [2.2, ], z=-.8, sides=(1, 2, 3), w=1.2, h=2.8); m.box(6, .5, .08, "#8A7A58", 0, 7.6, d/2+.32); return m
ALL = [walkup_corner, walkup_escape, walkup_bay, rowhouse_red, rowhouse_cream, rowhouse_blue, loft, shops_a, shops_b, cafe, diner, tower_glass, tower_blue, tower_dark, tower_stone, residence, hotel, townhall, firestation, parking, gasstation, cinema, warehouse, site, bank]
