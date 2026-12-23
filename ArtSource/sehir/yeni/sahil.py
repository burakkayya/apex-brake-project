"""Şehir'in kıyısı (yeni tarz): gökdelen kümesi, deniz feneri, lunapark iskelesi, plaj, tekneler. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cevre import *
C = lambda k, t, lim=1800, tough="solid": M(k, t, "sahil", tough, lim)
WOOD, WOOD2, SAND, NAVY, TEAL, CREAM2 = "#B98A58", "#94683F", "#E0C795", "#2C4A6B", "#2F8F92", "#EFE7D6"

# --- gökdelen kümesi: koyu cam, ince açık kaburga, gerçek boy
def kule(key, title, w, d, fl, glass, rib, crown, bay=1.25, band=4, fh=3.1, podium="#D8D3C6"):
    m = M(key, title, "bina", "solid", 7000); H = 7+fl*fh; m.box(w+5, 6.2, d+5, podium, 0, 0, 0, .15); m.box(w+5.5, .5, d+5.5, WHITE, 0, 6.2, 0, .08)
    for W, p in four(w+5, d+5):
        with m.at(**p):
            n = max(3, round(W/2.6))
            for i in range(n): m.box(W/n-.55, 3.9, .12, "#33506A", -W/2+W*(i+.5)/n, .5, .02)
            m.box(W-.4, .22, 1.2, WHITE, 0, 4.7, .6, .04)
    m.box(w-.3, fl*fh+.3, d-.3, glass, 0, 6.7, 0)
    for W, p in four(w, d):
        with m.at(**p):
            n = max(4, round(W/bay)); [m.box(.16, fl*fh+.3, .28, rib, -W/2+W*i/n, 6.7, -.02) for i in range(n+1)]
            for i in range(1, fl): m.box(W-.05, .5 if i % band else 1.1, .16, rib if i % band == 0 else shade(glass, 1.22), 0, 6.7+i*fh, -.06)
            for i, j in [(m.rnd.randrange(n), m.rnd.randrange(1, fl)) for _ in range(fl//2)]: m.box(W/n-.2, fh-.75, .05, "#8FB4CC", -W/2+W*(i+.5)/n, 6.7+j*fh+.55, -.11)
    [m.box(.9, fl*fh+.8, .9, rib, sx*(w/2-.2), 6.7, sz*(d/2-.2), .1) for sx in (-1, 1) for sz in (-1, 1)]; crown(m, H, w, d); return m
def tower_marina():
    def cr(m, t, w, d): m.box(w+.6, 1, d+.6, WHITE, 0, t-.2, 0, .08); m.box(w-3, 3.4, d-3, "#C9CED3", 0, t+.8, 0, .08); m.box(w-2.4, .5, d-2.4, WHITE, 0, t+4.2, 0, .05); acunit(m, -2, t+4.7, 0, 1.6); vent(m, 2.5, t+4.7, 1, 1.4); m.cyl(.12, 8, STEEL, 0, t+4.7, -2, 6)
    return kule("tower_marina", "Marina kulesi", 14, 12, 22, "#23405E", "#E9E6DC", cr)
def tower_navy():
    def cr(m, t, w, d):
        for i, k in enumerate((.82, .6, .38)): m.box(w*k, 4, d*k, "#2B4C6E", 0, t+i*4, 0, .06); m.box(w*k+.5, .5, d*k+.5, "#E9E6DC", 0, t+i*4+4, 0, .05)
        m.cyl(.16, 14, STEEL, 0, t+12, 0, 6, r2=.05); m.cyl(.22, .4, RED, 0, t+26, 0, 6)
    return kule("tower_navy", "Lacivert kule", 13, 13, 28, "#1E3852", "#CFD6DB", cr, 1.6, 7)
def tower_bronze():
    def cr(m, t, w, d): parapet(m, w, d, t-.2, "#C9A97E", 2.2, .4); m.box(6, 3, 5, "#B08E63", -1, t+.4, 0, .06); solar(m, 3.4, t+.3, 2, 2); watertank(m, -3.6, t+3.2, 0, 1.2, 2, .8)
    return kule("tower_bronze", "Bronz cepheli kule", 12, 12, 17, "#3A4E5C", "#D8B98C", cr, 1.9, 3)
def tower_slab():
    def cr(m, t, w, d): m.prism([(-w/2-.3, t-.2), (w/2+.3, t-.2), (w/2+.3, t+6.5), (-w/2-.3, t+2)], d+.6, "#E9E6DC", "z", -(d+.6)/2, .1); m.box(5, .2, 5, "#4B5157", 3, t+5, 0)
    return kule("tower_slab", "Eğik tepeli kule", 17, 9, 19, "#2E6076", "#EDEAE0", cr, 1.4, 5)
def tower_twin():
    m = M("tower_twin", "Köprülü ikiz kule", "bina", "solid", 9000); m.box(28, 6, 13, "#D8D3C6", 0, 0, 0, .15); m.box(28.5, .5, 13.5, WHITE, 0, 6, 0, .08); g = "#274868"
    for W, p in four(28, 13):
        with m.at(**p): n = round(W/3); [m.box(W/n-.6, 3.8, .12, "#33506A", -W/2+W*(i+.5)/n, .5, .02) for i in range(n)]
    for x, fl in ((-8, 24), (8, 20)):
        m.box(9.8, fl*3.1, 9.8, g, x, 6.5, 0)
        with m.at(x, 0, 0):
            for W, p in four(10, 10):
                with m.at(**p): [m.box(.16, fl*3.1, .26, "#E9E6DC", -5+10*i/7, 6.5, -.02) for i in range(8)]; [m.box(9.95, .5, .15, shade(g, 1.25) if i % 6 else "#E9E6DC", 0, 6.5+i*3.1, -.06) for i in range(1, fl)]
            t = 6.5+fl*3.1; m.box(10.6, .9, 10.6, "#E9E6DC", 0, t, 0, .08); m.box(6, 3, 6, "#C9CED3", 0, t+.9, 0, .06); acunit(m, 0, t+3.9, 0, 1.4)
    for y in (32, 47): m.box(6.4, 3.4, 4, "#33506A", 0, y, 0); m.box(6.4, .5, 4.6, "#E9E6DC", 0, y-.5, 0, .05); m.box(6.4, .5, 4.6, "#E9E6DC", 0, y+3.4, 0, .05)
    return m
def villa_white():
    m = M("villa_white", "Teraslı kıyı apartmanı", "bina", "solid", 5000); y = 0
    for i, (w, d) in enumerate(((14, 11), (14, 10), (11, 9), (8, 7))):
        z = -(11-d)/2; m.box(w, 3.1, d, CREAM2 if i % 2 else WHITE, 0, y, z); m.box(w+.5, .3, d+.9, WHITE, 0, y+3.0, z+.3, .05)
        with m.at(0, y, z+d/2): n = int(w/2.6); [m.box(1.9, 2.2, .08, "#4F87A0", -w/2+w*(j+.5)/n, .35, .02) for j in range(n)]; railing(m, -w/2, w/2, .1 if i else 0, .75, .9, "#8FA7B2", max(4, n)) if i else None
        y += 3.1
    bush(m, .5, n=2, x=-6, z=3.6, y=6.3); bush(m, .5, n=2, x=4.6, z=2.6, y=9.4); parapet(m, 8, 7, y, WHITE, .7, .2, z=-2); acunit(m, 1.6, y+.1, -3, 1.0); return m

# --- kıyı simgeleri
def lighthouse():
    m = C("lighthouse", "Deniz feneri", 3500); m.lathe([(0, 4.2), (.8, 4.2), (1.2, 3.8)], CONC, n=14); L = [(1.2+i*3.0, 2.7-i*.22) for i in range(6)]
    for i in range(5): m.lathe([L[i], L[i+1]], RED if i % 2 == 0 else WHITE, n=14)
    m.lathe([(16.2, 1.6), (16.6, 2.4), (16.9, 2.4)], WHITE, n=14); [m.tube([(2.25*math.cos(a), 16.9, 2.25*math.sin(a)), (2.25*math.cos(a), 17.9, 2.25*math.sin(a))], .04, DARK, 4) for a in [k*math.pi/7 for k in range(14)]]
    m.tube([(2.25*math.cos(a), 17.9, 2.25*math.sin(a)) for a in [k*math.pi/7 for k in range(14)]], .05, DARK, 4, True); m.cyl(1.25, 2.1, "#FFE9A8", 0, 16.9, 0, 10); [m.box(.1, 2.1, .1, DARK, 1.27*math.cos(a), 16.9, 1.27*math.sin(a)) for a in [k*math.pi/5 for k in range(10)]]
    m.lathe([(19, 1.65), (19.3, 1.65), (20.5, .5), (20.9, .22), (21.6, .05)], RED, n=12)
    with m.at(0, 1.2, 2.62): m.box(1.2, 2.2, .3, "#5A3B28", 0, 0, -.05); m.box(1.5, .2, .5, WHITE, 0, 2.2, 0)
    for y, z in ((6, 2.38), (11.5, 1.98)): m.box(.7, 1.0, .25, GLASS, 0, y, z-.1); m.box(.95, .15, .35, WHITE, 0, y-.15, z-.05)
    with m.at(5.4, 0, -.6): m.box(4.6, 3, 4, WHITE); m.prism([(-2.5, 3), (2.5, 3), (0, 4.9)], 5, RED, "x", -2.5, .05); [m.box(.8, 1, .08, GLASS, q, 1.1, 2.0) for q in (-1.3, 1.3)]; m.box(.9, 2, .1, "#5A3B28", 0, 0, 2.0)
    return m
def ferris():
    m = C("ferris", "Dönme dolap", 6500); H, R, n = 13.5, 11, 16; m.box(12, .6, 7, WOOD2, 0, 0, 0, .05); K = ["#E8574A", "#F2B53A", "#3E9EA8", "#F1EDE2"]
    for z in (-1.8, 1.8): [m.tube([(s*5, .5, z*1.5), (0, H, z*.8)], .28, "#F1EDE2", 6) for s in (-1, 1)]; m.tube([(-2.6, H*.5, z*1.14), (2.6, H*.5, z*1.14)], .14, "#F1EDE2", 5)
    def tek(_):
        A = [2*math.pi*i/n for i in range(n)]
        for z in (-1.0, 1.0): m.tube([(R*math.cos(a), H+R*math.sin(a), z) for a in A], .15, "#E8574A" if z > 0 else "#F1EDE2", 5, True); m.tube([(R*.55*math.cos(a), H+R*.55*math.sin(a), z) for a in A], .08, "#F1EDE2", 4, True); [m.tube([(0, H, z), (R*math.cos(a), H+R*math.sin(a), z)], .06, "#F1EDE2", 4) for a in A]
        for i, a in enumerate(A): x, y = R*math.cos(a), H+R*math.sin(a); m.tube([(x, y, -1), (x, y, 1)], .09, STEEL, 4); m.lathe([(-.1, .5), (.12, .8), (.75, .8)], K[i % 3], x, y-1.9, 0, 8); m.lathe([(1.75, .9), (2.15, .15)], K[i % 3], x, y-1.9, 0, 8); [m.tube([(x+.65*c, y-1.15, .65*s_), (x+.65*c, y-.1, .65*s_)], .035, STEEL, 4) for c, s_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        m.cyl(.9, 2.6, "#F2B53A", 0, H, -1.3, 10, axis="z")
    moving(m, "teker", (0, H, 0), (0, 0, 1), "spin", 14, 1.0, "always", tek); m.box(2, 2.6, 2, "#3E9EA8", 4.4, .6, 2.2, .05); m.box(2.4, .25, 2.4, WHITE, 4.4, 3.2, 2.2, .05); return m
def _dek(m, L, W, y, dub=3):
    [m.box(.92, .16, W, shade(WOOD, m.rnd.uniform(.9, 1.06)), -L/2+.5+i, y, 0) for i in range(int(L))]; [m.box(L, .35, .3, WOOD2, 0, y-.35, z) for z in (-W/2+.5, W/2-.5)]
    for i in range(dub): x = -L/2+L*(i+.5)/dub; [m.cyl(.22, y+3.6, WOOD2, x, -3.6, z, 7) for z in (-W/2+.5, W/2-.5)]; m.tube([(x, -.6, -W/2+.5), (x, y-.5, W/2-.5)], .09, WOOD2, 4); m.tube([(x, y-.5, -W/2+.5), (x, -.6, W/2-.5)], .09, WOOD2, 4)
def pier_deck(): m = C("pier_deck", "İskele parçası", 2600); _dek(m, 12, 6, 2); railing(m, -6, 6, 2.16, 2.8, 1, WHITE, 8); railing(m, -6, 6, 2.16, -2.8, 1, WHITE, 8); m.cyl(.06, 3.4, IRON_, 0, 2.1, 2.6, 6); m.blob(.24, "#FFE9B0", 0, 5.6, 2.6, 0, 1); return m
IRON_ = "#25302E"
def pier_pavilion():
    m = C("pier_pavilion", "İskele pavyonu", 4200); _dek(m, 16, 14, 2, 4); m.box(11, 4, 8, CREAM2, 0, 2.15, 0); m.box(11.6, .3, 8.6, WHITE, 0, 6.1, 0, .05)
    m.rings([[(x*k, y, z*k) for x, z in ((-6.2, 4.7), (6.2, 4.7), (6.2, -4.7), (-6.2, -4.7))] for k, y in ((1, 6.4), (.55, 8.6), (.35, 8.6), (.35, 9.8), (.42, 9.8), (.02, 11.8))], [TEAL, TEAL, CREAM2, TEAL, TEAL])
    for W, p in four(11, 8):
        with m.at(**{**p, "y": 2.15}): n = round(W/2.2); [window(m, -W/2+W*(i+.5)/n, 1.0, 1.3, 2.0) for i in range(n)]; awning(m, 0, 3.55, W*.8, 1.1, .5, RED, WHITE)
    railing(m, -8, 8, 2.16, 6.8, 1, WHITE, 10); railing(m, -8, 8, 2.16, -6.8, 1, WHITE, 10); m.cyl(.06, 2.4, STEEL, 0, 11.7, 0, 5); return m
def sea_rocks(): m = C("sea_rocks", "Kıyı kayaları", 900); [m.blob(r, ("#B4A993", "#988D7A", "#776E60"), x, y, z, .2, 1, (1.2, q, 1), flat=-1.4) for r, x, y, z, q in ((2.6, 0, .4, 0, .9), (1.7, 2.9, .1, .8, .8), (1.3, -2.6, 0, 1.2, .8), (1.0, 1.2, 0, 2.4, .6), (.7, -1.0, 0, 2.7, .6))]; return m
def headland(): m = C("headland", "Kayalık burun", 1800); [m.blob(r, ("#C9BCA2", "#A79B86", "#857B6B"), x, y, z, .15, 2, (1.25, q, 1), flat=-3) for r, x, y, z, q in ((8, 0, -1.6, 0, .55), (5, 8, -1.8, 2, .5), (4.4, -7.5, -1.8, 2.4, .5))]; m.lathe([(2.2, 5.6), (2.75, 5.2)], "#9FAE5E", 0, 0, 0, 11); return m

# --- plaj
def _umb(m, x, z, a, b, k=1.0, tilt=8):
    with m.at(x, 0, z, rz=tilt, k=k): m.cyl(.03, 2.3, WHITE, 0, 0, 0, 5); n = 8; P = [(1.35*math.cos(2*math.pi*i/n), 1.85, 1.35*math.sin(2*math.pi*i/n)) for i in range(n)]; [m.add([(0, 2.4, 0), P[i], P[(i+1) % n], (0, 2.3, 0)], [(0, 2, 1), (3, 1, 2), (0, 1, 3), (0, 3, 2)], a if i % 2 else b) for i in range(n)]
def _bed(m, x, z, c, ry=0):
    with m.at(x, 0, z, ry=ry): m.box(.62, .07, 1.3, c, 0, .30, .2, .02); m.prism([(-.45, .30), (-1.05, .72), (-1.08, .66), (-.45, .22)], .62, c, "x", -.31); [m.box(.05, .3, .05, WHITE, q, 0, w) for q in (-.26, .26) for w in (.75, -.35)]
def beach_set(): m = C("beach_set", "Şemsiye ve şezlonglar", 700, "break"); _umb(m, 0, -.3, "#E8574A", WHITE); _bed(m, -.85, .2, "#F6EFE0"); _bed(m, .85, .2, "#F6EFE0"); m.box(.4, .35, .4, WOOD, 0, 0, .2, .02); return m
def beach_row(): m = C("beach_row", "Şezlong sırası", 1500, "break"); [(_umb(m, x, -.3, c, WHITE, 1, 6), _bed(m, x+.8, .25, "#F6EFE0"), _bed(m, x-.75, .25, shade(c, 1.3))) for x, c in ((-3.4, "#2F8F92"), (0, "#F2B53A"), (3.4, "#2F8F92"))]; return m
def beach_towels(): m = C("beach_towels", "Havlular ve top", 500, "break"); [m.box(.9, .03, 1.8, c, x, 0, z) or m.box(.9, .034, .25, WHITE, x, 0, z+.5) for x, z, c in ((-1.3, 0, "#E8574A"), (.2, .3, "#3E9EA8"))]; _umb(m, -.5, -1, "#F2B53A", "#E8574A"); m.blob(.22, [WHITE, "#E8574A", "#3E78C8"], 1.4, .2, .8, 0, 1); m.box(.5, .32, .34, "#3E78C8", 1.2, 0, -.5, .03); m.box(.52, .1, .36, WHITE, 1.2, .32, -.5, .02); return m
def lifeguard():
    m = C("lifeguard", "Cankurtaran kulesi", 1600, "topple"); [m.tube([(sx*1.3, 0, sz*1.3), (sx*1.0, 2.0, sz*1.0)], .09, WHITE, 5) for sx in (-1, 1) for sz in (-1, 1)]; m.box(3, .15, 3, WOOD, 0, 2.0, 0); m.box(2.1, 1.9, 1.8, "#E8574A", 0, 2.15, -.4, .03); m.box(1.5, .8, .06, "#33506A", 0, 2.95, .5)
    m.prism([(-1.7, 4.0), (1.4, 4.45), (1.4, 4.6), (-1.7, 4.15)], 2.7, WHITE, "x", -1.35); railing(m, -1.45, 1.45, 2.15, 1.42, .8, WHITE, 5); m.prism([(1.4, 2.0), (3.6, 0), (3.4, 0), (1.4, 1.8)], .9, WOOD, "x", .3); m.cyl(.04, 1.6, STEEL, -.9, 4.2, -.9, 5); m.box(.8, .5, .03, "#F2B53A", -.5, 5.2, -.9); m.lathe([(0, .3), (.08, .36), (.16, .3)], ORANGE, .75, 2.6, .52, 10, "z"); return m
def beach_bar():
    m = C("beach_bar", "Plaj büfesi", 2600, "break"); m.box(4.4, .2, 3.4, WOOD); m.box(3.8, 1.1, .5, "#3E9EA8", 0, .2, 1.1, .03); m.box(4.1, .1, .8, WOOD, 0, 1.3, 1.15, .02); m.box(3.8, 2.3, .15, CREAM2, 0, .2, -1.3); [m.cyl(.08, 2.5, WOOD2, sx*1.85, .2, sz*1.3, 6) for sx in (-1, 1) for sz in (-1, 1)]
    m.rings([[(x*k, y, z*k) for x, z in ((-2.7, 2.1), (2.7, 2.1), (2.7, -2.1), (-2.7, -2.1))] for k, y in ((1, 2.55), (.98, 2.75), (.45, 3.9), (.05, 4.3))], ["#C79A52", "#DDB266", "#C79A52"]); [m.cyl(.18, .08, "#F2B53A", x, .75, 2.0, 8) or m.cyl(.04, .75, STEEL, x, 0, 2.0, 5) for x in (-1.4, -.5, .4, 1.3)]
    [m.cyl(.06, .3, c, -1.4+.35*i, 1.75, -1.15, 6) for i, c in enumerate(("#3F7D4E", "#B5452F", "#E0B040", "#3F7D4E", "#4F87A0", "#B5452F"))]; m.box(2.6, .06, .3, WOOD2, -.5, 1.68, -1.1); return m
def beach_hut(): 
    m = C("beach_hut", "Soyunma kabinleri", 1500, "break")
    for i, c in enumerate(("#E8574A", "#F2B53A", "#3E9EA8")):
        x = (i-1)*2.1; m.box(1.8, 2.2, 1.8, c, x, .25, 0); [m.box(.2, 2.2, .03, WHITE, x-.8+.4*q, .25, .9) for q in range(5) if q != 2]; m.box(.7, 1.7, .06, WHITE, x, .3, .92); m.prism([(-1.05+x, 2.4), (1.05+x, 2.4), (x, 3.4)], 2.1, WHITE, "z", -1.0, .04)
    m.box(6.6, .25, 2.6, WOOD, 0, 0, .3); return m
def surf_rack(): m = C("surf_rack", "Sörf tahtaları", 700, "break"); [m.box(.1, 1.3, .1, WOOD2, x, 0, 0) for x in (-1.5, 1.5)]; [m.box(3.2, .08, .1, WOOD2, 0, y, 0) for y in (.5, 1.2)]; [m.prism([(-1.2+.6*i+.27*math.sin(t), 1.15+1.1*math.cos(t)) for t in [2*math.pi*k/10 for k in range(10)]], .07, c, "z", .08, .02) for i, c in enumerate(("#E8574A", WHITE, "#3E9EA8", "#F2B53A", "#2C4A6B"))]; return m
def volley(): m = C("volley", "Plaj voleybolu filesi", 600, "topple"); [m.cyl(.06, 2.6, WOOD2, x, 0, 0, 6) for x in (-4, 4)]; m.box(8, .1, .04, WHITE, 0, 2.35, 0); m.box(8, .06, .04, WHITE, 0, 1.5, 0); [m.box(.03, .85, .02, WHITE, -3.8+.4*i, 1.5, 0) for i in range(20)]; [m.box(8, .03, .02, WHITE, 0, 1.7+.2*i, 0) for i in range(3)]; m.blob(.16, [WHITE, "#F2B53A"], 1.6, .15, 1.4, 0, 1); return m
def kayaks(): m = C("kayaks", "Kanolar", 600, "break"); [m.lathe([(-1.8, .02), (-1.2, .24), (0, .34), (1.2, .24), (1.8, .02)], c, 0, .3+.0*i, z, 6, "x") for i, (z, c) in enumerate(((-.8, "#E8574A"), (0, "#F2B53A"), (.8, "#3E9EA8")))]; [m.box(.12, .16, 2.6, WOOD2, x, 0, 0) for x in (-.8, .8)]; return m
def shower(): m = C("shower", "Plaj duşu", 400, "topple"); m.box(1.6, .1, 1.6, WOOD); m.box(.16, 2.4, .16, "#3E9EA8", 0, .1, -.4, .02); [m.tube([(0, 2.3, -.4), (s*.45, 2.4, -.1), (s*.45, 2.25, -.1)], .03, STEEL, 5) or m.cyl(.1, .05, STEEL, s*.45, 2.2, -.1, 8) for s in (-1, 1)]; return m
def promenade(): 
    m = C("promenade", "Kordon parçası", 1800); m.box(8, .5, .7, "#D9CFBA", 0, 0, 0, .05); [m.box(.42, 1.0, .42, "#EFE7D6", x, .5, 0, .05) or m.box(.54, .12, .54, WHITE, x, 1.5, 0, .03) for x in (-3.8, 0, 3.8)]; m.box(8, .14, .3, WHITE, 0, 1.28, 0, .03)
    [m.lathe([(0, .10), (.12, .06), (.38, .12), (.62, .06), (.78, .10)], "#EFE7D6", s*(.55+.48*i), .5, 0, 6) for i in range(6) for s in (-1, 1)]; return m

# --- tekneler
def _hull(m, L, W, H, col, deck=WOOD, stripe=None, y=-.35):
    st = [(-.5, .74, .92), (-.3, .95, .96), (0, 1, 1), (.25, .82, 1.05), (.42, .42, 1.13), (.5, .04, 1.2)]
    R = [[(z*L*-1, yy, x) for x, yy in ((0, y), (w*W*.34, y+.10*H), (w*W*.5, y+H*h), (-w*W*.5, y+H*h), (-w*W*.34, y+.10*H))][::1] for z, w, h in st]
    R = [[(-a, b, c) for a, b, c in r][::-1] for r in R]; m.rings(R, [[stripe or col, col, deck, col, col][::-1][1:]+[stripe or col]]*(len(R)-1))
def sailboat():
    m = C("sailboat", "Yelkenli", 900); _hull(m, 8, 2.5, 1.35, WHITE, WOOD); m.box(2.6, .5, 1.3, CREAM2, .4, .95, 0, .08); m.box(1.8, .2, 1.34, "#33506A", .4, 1.1, 0); m.cyl(.07, 10, "#E9E6DC", .7, .9, 0, 6, r2=.04); m.tube([(.7, 1.9, 0), (-3.2, 1.9, 0)], .05, "#E9E6DC", 5)
    for a, b, c, w in (((.55, 10.3), (.55, 2.05), (-3.1, 2.05), .5), ((.95, 9.0), (3.9, 1.5), (1.0, 1.7), -.45)):
        k = ((a[0]+b[0]+c[0])/3, (a[1]+b[1]+c[1])/3); V = [(*a, 0), (*b, 0), (*c, 0), (*k, w), (*k, w-.06)]; m.add(V, [(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)], "#FBF6EA")
    m.box(.5, .3, .02, "#E8574A", .45, 10.5, 0); return m
def yacht():
    m = C("yacht", "Motoryat", 1600); _hull(m, 17, 4.6, 2.3, WHITE, WOOD, y=-.5); m.box(9, 1.5, 3.4, WHITE, -1.4, 1.7, 0, .25); m.box(8.4, .7, 3.46, "#22384C", -1.4, 2.2, 0, .05); m.box(5.6, 1.3, 2.9, WHITE, -2.2, 3.2, 0, .25); m.box(5.0, .6, 2.96, "#22384C", -2.0, 3.6, 0, .05); m.box(3.8, .12, 2.7, WHITE, -2.6, 5.1, 0, .03); m.cyl(.05, 1.6, STEEL, -2.6, 5.2, 0, 5); m.lathe([(0, .5), (.25, .35)], WHITE, -1.6, 5.2, 0, 8); m.tube([(4.2, 1.9, 1.5), (6.6, 2.3, .9), (8, 2.75, 0), (6.6, 2.3, -.9), (4.2, 1.9, -1.5)], .04, STEEL, 4); return m
def speedboat(): m = C("speedboat", "Sürat teknesi", 700); _hull(m, 6.4, 2.2, 1.1, "#E8574A", WHITE); m.prism([(-.9, .85), (.9, .85), (.7, 1.45), (-.7, 1.45)], .08, "#33506A", "x", .9); [m.box(.6, .4, .6, "#2C4A6B", -.4, .7, s*.5, .06) for s in (-1, 1)]; m.box(1.2, .45, 1.5, "#2C4A6B", -2.0, .7, 0, .06); m.box(.5, .9, .4, DARK, -3.4, .2, 0, .06); return m
def buoy(): m = C("buoy", "Şamandıra", 300); m.lathe([(-.5, .5), (0, .8), (.35, .8), (.6, .45)], RED, n=10); m.lathe([(.6, .4), (1.9, .12)], WHITE, n=6); m.cyl(.14, .25, "#FFE9A8", 0, 1.9, 0, 6); return m
def dock(): m = C("dock", "Marina iskelesi", 1500); _dek(m, 14, 2.4, .8, 3); [m.cyl(.14, 1.0, WHITE, x, .9, z, 6) for x in (-6, -2, 2, 6) for z in (-1, 1)]; [m.box(.35, .9, .3, "#3E9EA8", x, .95, 0, .03) for x in (-4, 4)]; return m
def bannerplane():
    m = C("bannerplane", "Afişli gösteri uçağı", 1800); Y = "#F2B53A"; r = "#D8372B"; m.lathe([(-4.2, .12), (-2.4, .42), (-.4, .62), (1.6, .62), (2.6, .48)], [r, Y, Y, r], 0, 0, 0, 10, "x"); m.lathe([(2.6, .3), (3.1, .04)], WHITE, 0, 0, 0, 8, "x"); m.lathe([(-.9, .1), (-.4, .42), (.5, .42), (1.0, .1)], "#33506A", 0, .55, 0, 8, "x")
    for s in (-1, 1): m.prism([(1.3, s*.4), (1.1, s*5.4), (.2, s*5.6), (-.5, s*.4)], .16, Y, "y", -.2, .04); m.prism([(1.12, s*4.0), (1.1, s*5.4), (.2, s*5.6), (.0, s*4.0)], .2, r, "y", -.22); m.prism([(-3.2, s*.1), (-3.6, s*1.7), (-4.2, s*1.8), (-4.2, s*.1)], .1, Y, "y", .1); m.tube([(.9, -.5, s*.3), (1.0, -1.2, s*.9)], .06, DARK, 5); m.cyl(.28, .16, DARK, 1.0, -1.25, s*.9-.08, 9, axis="z")
    m.prism([(-3.0, .3), (-3.9, 1.8), (-4.4, 1.8), (-4.2, .2)], .12, r, "z", -.06); spin(m, "pervane", (2.9, 0, 0), (1, 0, 0), 3, lambda _: m.box(.08, 2.6, .2, DARK, 2.9, -1.3, 0))
    m.tube([(-4.2, .1, 0), (-8, -.2, 0)], .03, DARK, 4); [m.box(1.0, 1.7, .06, r if i % 2 else WHITE, -8.6-i, -1.05+.12*math.sin(i*.9), .16*math.sin(i*.9)) for i in range(9)]; return m
def bridge_span():
    m = C("bridge_span", "Kıyı köprüsü parçası", 1500); L = 20; m.box(L, .5, 11, "#D9CFBA", 0, 5.2, 0, .05); m.box(L, .08, 9.6, "#50545C", 0, 5.7, 0); [m.box(L, 1, .35, "#EFE7D6", 0, 5.5, z, .05) for z in (-5.3, 5.3)]; [m.box(2, .03, .16, WHITE, -8+4*i, 5.78, 0) for i in range(5)]
    for x in (-6.5, 6.5): m.prism([(-4.6, 4.2), (4.6, 4.2), (5.2, 5.25), (-5.2, 5.25)], 1.6, "#CFC4AE", "x", x-.8, .05); [m.box(1.3, 8.4, 1.4, "#CFC4AE", x, -4.2, z, .12) for z in (-3, 3)]
    return m
def palm_boulevard(): m = C("palm_boulevard", "Palmiyeli orta refüj", 4600, "break"); m.prism([(x, z) for x, z in rrect(11, 2.4, 1.1, 3)], .24, "#E3DACA", "y", 0, .04); m.prism([(x, z) for x, z in rrect(10.6, 2.0, .95, 3)], .06, "#8FA84A", "y", .22); [palm(m, h, x=x, y=.24, lean=.35) for h, x in ((7.2, -3.8), (8.0, 0), (6.8, 3.8))]; [bush(m, .42, n=2, x=x, y=.26, flower=c) for x, c in ((-1.9, "#E8574A"), (1.9, "#F2B53A"))]; return m
ALL = [tower_marina, tower_navy, tower_bronze, tower_slab, tower_twin, villa_white, lighthouse, ferris, pier_deck, pier_pavilion, sea_rocks, headland, beach_set, beach_row, beach_towels, lifeguard, beach_bar, beach_hut, surf_rack, volley, kayaks, shower, promenade, sailboat, yacht, speedboat, buoy, dock, bannerplane, bridge_span, palm_boulevard]
