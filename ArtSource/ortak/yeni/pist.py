"""Bütün dünyalarda ortak yarış pisti parçaları (yeni tarz). Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cevre import *
from araba import number
P_ = lambda k, t, lim=1800, tough="break": M(k, t, "pist", tough, lim)
INK, ORG = "#17191D", "#F07A1A"
def checker(m, w, h, x, y, z, nx, ny=2, d=.03):
    m.box(w, h, d, WHITE, x, y, z); s, q = w/nx, h/ny
    for i in range(nx):
        for j in range(ny):
            if (i+j) % 2: m.box(s, q, d*.6, INK, x-w/2+s*(i+.5), y+q*j, z+d*.6)
def truss(m, x0, x1, y, z, s=.5, col=STEEL, n=None):
    """Yatay kafes kiriş."""
    n = n or max(2, round(abs(x1-x0)/1.2)); L = x1-x0
    for a in (0, s):
        for b in (-s/2, s/2): m.box(L, .08, .08, col, (x0+x1)/2, y+a, z+b)
    for i in range(n): a, b = x0+L*i/n, x0+L*(i+1)/n; [m.tube([(a, y+(.04 if i % 2 else s), z+q), (b, y+(s if i % 2 else .04), z+q)], .025, col, 4) for q in (-s/2, s/2)]
def mast(m, x, z, h, s=.5, col=STEEL, y=0):
    for a in (-s/2, s/2):
        for b in (-s/2, s/2): m.box(.08, h, .08, col, x+a, y, z+b)
    n = max(2, round(h/1.1))
    for i in range(n):
        a, b = y+h*i/n, y+h*(i+1)/n; q = s/2*(1 if i % 2 else -1); [m.tube([(x-q, a, z+t), (x+q, b, z+t)], .025, col, 4) for t in (-s/2, s/2)]; [m.tube([(x+t, a, z-q), (x+t, b, z+q)], .025, col, 4) for t in (-s/2, s/2)]
def startgate():
    m = P_("startgate", "Start kapısı", 4000, "solid"); w = 16
    for x in (-w/2, w/2): m.box(1.7, .5, 1.7, CONC, x, 0, 0, .05); mast(m, x, 0, 6.8, .9, "#D5DADF", .5); m.box(1.1, 3.4, 1.1, ORG, x, .5, 0, .06); m.box(1.12, .3, 1.12, WHITE, x, 1.6, 0); m.box(1.12, .3, 1.12, WHITE, x, 2.4, 0)
    truss(m, -w/2, w/2, 6.2, 0, .9, "#D5DADF", 14); m.box(w-1.6, 1.7, .5, "#1E2329", 0, 5.7, .55, .05); checker(m, w-1.8, .55, 0, 5.78, .81, 28); m.box(w-1.8, .12, .03, ORG, 0, 6.45, .82)
    for i in range(5): m.box(.74, .74, .14, "#0E1012", -2.4+1.2*i, 6.58, .84, .03); m.cyl(.27, .06, "#E3261E", -2.4+1.2*i, 6.95, .91, 12, axis="z")
    checker(m, w-1.8, 1.1, 0, 5.9, .26, 28); [flagpole(m, x, 7.3, 0, 2.2, c, 1.3, .8, n) for x, c, n in ((-w/2, ORG, "flag_l"), (w/2, WHITE, "flag_r"))]; return m
def tyre(m, x, y, z, r=.36, h=.26, col="#24262B", band=None):
    m.lathe([(0, r*.62), (0, r*.92), (.05, r), (h-.05, r), (h, r*.92), (h, r*.62), (h*.55, r*.55)], [col, col, band or shade(col, 1.12), col, col, "#101113"], x, y, z, 10, capcol="#101113")
def tirewall(): m = P_("tirewall", "Lastik duvarı", 3200); [tyre(m, -1.13+.75*i+(.0 if k % 2 == 0 else .05), .27*k, .36*j-.18+(-.18 if j == 0 else .18), band=(WHITE if (i+k) % 2 == 0 else RED) if k == 1 or k == 3 else None) for i in range(4) for k in range(4) for j in range(2) if j == 1 or k == 3]; m.box(3.05, .16, .03, YEL, 0, .5, .76); return m
def concrete(): m = P_("concrete", "Beton blok", 400); m.prism([(-.34, 0), (.34, 0), (.34, .1), (.17, .36), (.11, 1.0), (-.11, 1.0), (-.17, .36), (-.34, .1)], 3, CONC, "x", -1.5, .03); [m.prism([(.175, .42), (.135, .82), (.150, .82), (.19, .42)], .5, c, "x", -1.4+.56*i) for i, c in enumerate((RED, WHITE, RED, WHITE, RED))]; [m.tube([(x, .95, 0), (x, 1.1, -.0), (x+.2, 1.1, 0), (x+.2, .95, 0)], .02, STEEL, 4) for x in (-1.0, .8)]; return m
def plastic():
    m = P_("plastic", "Plastik bariyer", 700, "topple")
    for i in range(3): c = RED if i % 2 == 0 else WHITE; m.prism([(-.27, 0), (.27, 0), (.27, .16), (.14, .42), (.12, .8), (-.12, .8), (-.14, .42), (-.27, .16)], .98, c, "x", -1.5+i+.01, .04); m.box(.4, .14, .02, shade(c, .85), -1+i, .52, .13); m.cyl(.05, .04, DARK, -1+i, .8, 0, 6)
    return m
def guardrail():
    m = P_("guardrail", "Çelik bariyer", 700); [m.box(.12, 1.0, .16, "#6F7880", x, 0, -.14) for x in (-1.5, 0, 1.5)]
    for y in (.3, .68): m.prism([(-.02, y), (.05, y+.03), (.05, y+.10), (-.02, y+.15), (.05, y+.20), (.05, y+.27), (-.02, y+.30), (-.06, y+.30), (-.06, y)], 4, "#C3CAD0", "x", -2)
    [m.box(.1, .1, .03, RED if x else WHITE, x, .78, .06) for x in (-1.5, 0, 1.5)]; return m
def chevron():
    m = P_("chevron", "Viraj levhası", 500); [m.box(.1, 1.2, .1, STEEL, x, 0, -.06) for x in (-1.1, 1.1)]; m.box(3, 1.1, .07, INK, 0, .85, 0, .02)
    for i in range(3): x = -.98+.95*i; m.prism([(x-.33, .92), (x+.02, .92), (x+.36, 1.4), (x+.02, 1.88), (x-.33, 1.88), (x+.01, 1.4)], .02, YEL, "z", .035)
    return m
def distance(): m = P_("distance", "Mesafe levhası", 500); [m.box(.08, 1.4, .08, STEEL, x, 0, -.05) for x in (-.35, .35)]; m.box(1.15, 1.5, .08, WHITE, 0, 1.2, 0, .02); number(m, "100", 0, 2.18, .045, .48, INK); [m.box(.95, .14, .02, RED, 0, 1.36+.22*i, .045) for i in range(2)]; return m
def banner(): m = P_("banner", "Pist kenarı pankartı", 500, "topple"); m.box(4, .95, .06, "#1E4F9C", 0, .18, 0); [m.prism([(-1.9+.9*i, .18), (-1.5+.9*i, .18), (-1.1+.9*i, 1.13), (-1.5+.9*i, 1.13)], .015, c, "z", .03) for i, c in enumerate((ORG, WHITE, ORG))]; m.box(.9, .3, .015, WHITE, 1.35, .5, .035); [m.tube([(x, 1.13, -.03), (x, 0, -.6)], .025, STEEL, 4) or m.box(.05, 1.15, .05, STEEL, x, 0, -.05) for x in (-1.9, 0, 1.9)]; return m
def marshal():
    m = P_("marshal", "Gözetmen kulesi", 1600); [m.box(.14, 2.6, .14, "#8F979E", x, 0, z) for x in (-1.1, 1.1) for z in (-.9, .9)]; m.box(2.6, .16, 2.2, CONCD, 0, 2.5, 0); m.box(2.4, .95, .08, ORG, 0, 2.66, 1.0); [m.box(.08, .95, 2.0, ORG, x, 2.66, 0) for x in (-1.16, 1.16)]; m.box(2.4, 2.1, .08, "#D9DEE2", 0, 2.66, -1.0); [m.box(.09, 2.1, .09, "#8F979E", x, 2.66, 1.0) for x in (-1.14, 1.14)]; m.prism([(-1.35, 4.7), (1.35, 4.9), (1.35, 5.02), (-1.35, 4.82)], 2.8, "#3B4248", "x", -1.4)
    [m.tube([(x, 0, -2.0), (x, 2.6, -1.0)], .04, STEEL, 4) for x in (.5, 1.0)]; [m.box(.5, .04, .1, STEEL, .75, .3+.35*i, -1.88+.135*i) for i in range(7)]; [m.box(.45, .45, .06, c, -.7+.7*i, 2.9, 1.06, .02) for i, c in enumerate((GREEN, YEL, RED))]; flagpole(m, 1.25, 4.9, 1.1, 1.5, YEL, .95, .65); return m
def lighttower():
    m = P_("lighttower", "Projektör kulesi", 2200, "topple"); m.box(2.2, .5, 2.2, CONC, 0, 0, 0, .05); mast(m, 0, 0, 11, .8, "#AEB6BD", .5); m.box(3.6, .14, .5, "#3B4248", 0, 11.4, .1)
    with m.at(0, 11.5, .2, rx=16): m.box(3.6, 2.0, .12, "#3B4248", 0, 0, 0); [m.box(.72, .72, .16, "#22272B", -1.3+.87*i, .12+.95*j, .12, .03) or m.box(.58, .58, .03, "#FFF6D8", -1.3+.87*i, .19+.95*j, .20) for i in range(4) for j in range(2)]
    return m
def cone(): m = P_("cone", "Koni", 200, "topple"); m.box(.5, .06, .5, INK, 0, 0, 0, .02); m.lathe([(0, .19), (.22, .145), (.38, .11), (.50, .085), (.72, .035)], [ORG, WHITE, ORG, ORG], 0, .06, 0, 10); return m
def drum(): m = P_("drum", "Şeritli varil", 300, "topple"); m.lathe([(0, .36), (.08, .36), (.08, .30), (.28, .295), (.46, .285), (.64, .275), (.82, .265), (.98, .25), (1.02, .2)], [INK, INK, ORG, WHITE, ORG, WHITE, ORG, ORG], n=12); m.box(.3, .1, .07, INK, 0, 1.0, 0, .02); return m
def catchfence():
    m = P_("catchfence", "Güvenlik ağı", 900); m.box(4, .9, .3, CONC, 0, 0, 0, .04); [m.tube([(x, .5, -.1), (x, 3.0, -.1), (x, 3.7, .45)], .05, STEEL, 6) for x in (-1.95, 0, 1.95)]; [m.box(4, .022, .022, "#9AA3AA", 0, 1.05+.32*i, -.1) for i in range(7)]; [m.box(.018, 2.1, .018, "#9AA3AA", -1.8+.3*i, .9, -.1) for i in range(13)]; [m.tube([(-2, y, z), (2, y, z)], .02, STEEL, 4) for y, z in ((3.0, -.1), (3.35, .17), (3.7, .45))]; [m.box(1.3, .4, .02, c, x, .28, .155) for x, c in ((-1.3, ORG), (0, WHITE), (1.3, ORG))]; return m
def crowd(m, W, rows, x0=0, seed=.8):
    """Oturan seyirciler: gövde + baş; rows = [(y, z)]."""
    R = m.rnd; C = (RED, BLUE, YEL, WHITE, GREEN, ORG, "#5B3F7A", "#3A4A57", "#E88FA6"); K = ("#E3B08A", "#B97F56", "#8A5836", "#F0C8A4")
    for y, z in rows:
        n = int(W/.62)
        for i in range(n):
            if R.random() < seed: x = x0-W/2+W*(i+.5)/n+R.uniform(-.05, .05); m.box(.36, .52, .26, R.choice(C), x, y, z); m.box(.2, .24, .2, R.choice(K), x, y+.55, z)
def grandstand():
    m = P_("grandstand", "Çatılı tribün", 6500, "solid"); W = 14; n = 7
    for i in range(n): m.box(W, .55*(i+1)+.6, .95, "#B9BDC1" if i % 2 else "#C7CBCE", 0, 0, 2.4-.95*i); m.box(W-.3, .08, .4, BLUE if i % 2 else ORG, 0, .55*(i+1)+.6, 2.2-.95*i)
    crowd(m, W-.8, [(.55*(i+1)+.68, 2.2-.95*i) for i in range(n)], seed=.55); m.box(W, 1.0, .1, "#1E4F9C", 0, .6, 2.95); [m.box(1.6, .5, .02, WHITE if i % 2 else ORG, -5.4+2.7*i, .85, 3.01) for i in range(5)]
    [m.tube([(x, 0, -4.2), (x, 8.2, -4.2)], .14, "#E4E8EB", 6) or m.tube([(x, 8.0, -4.2), (x, 8.9, 2.4)], .10, "#E4E8EB", 5) or m.tube([(x, 5.2, -4.2), (x, 8.45, -.8)], .07, "#E4E8EB", 5) for x in (-6.6, -2.2, 2.2, 6.6)]; m.prism([(-4.8, 8.1), (2.9, 9.05), (2.9, 9.2), (-4.8, 8.25)], W+.8, "#E9ECEF", "x", -W/2-.4); m.box(W+.8, .4, .12, ORG, 0, 8.85, 2.95); [m.box(.1, 4.6, 6.6, "#D5DADF", x, 0, -.9) if False else None for x in ()]; [flagpole(m, x, 9.0, 2.2, 1.9, c, 1.1, .7, f"flag{i}") for i, (x, c) in enumerate(((-6.5, RED), (6.5, YEL)))]; return m
def stand_small():
    m = P_("stand_small", "Açık tribün", 3500); W = 6
    for i in range(4): m.box(W, .06, .75, WOOD, 0, .5+.45*i, 1.1-.75*i); m.box(W, .05, .3, ORG if i % 2 else BLUE, 0, .78+.45*i, 1.0-.75*i); [m.box(.07, .5+.45*i, .07, STEEL, x, 0, 1.1-.75*i) for x in (-2.8, 0, 2.8)]
    [m.tube([(x, .5, 1.45), (x, 2.0, -1.4)], .035, STEEL, 4) or m.tube([(x, 1.2, 1.45), (x, 2.9, -1.5)], .03, STEEL, 4) for x in (-3, 3)]; railing(m, -3, 3, 1.9, -1.55, 1.0, STEEL, 8); crowd(m, W-.5, [(.83+.45*i, 1.0-.75*i) for i in range(4)], seed=.6); return m
def tent(m, x, c, c2):
    P = lambda r, y: [(x-r, y, r), (x+r, y, r), (x+r, y, -r), (x-r, y, -r)]; m.rings([P(1.65, 2.35), P(1.65, 2.75), P(.75, 3.25), P(.08, 4.1)], [[c, c2, c, c2]]*3, capcol=c); [m.box(.08, 2.4, .08, WHITE, x+a, 0, b) for a in (-1.55, 1.55) for b in (-1.55, 1.55)]; m.blob(.09, YEL, x, 4.15, 0, 0, 0)
def pittent(): m = P_("pittent", "Pit çadırları", 1800); tent(m, -1.8, RED, WHITE); tent(m, 1.8, BLUE, WHITE); [m.box(2.0, .8, .7, "#3B4248", x, 0, -.8, .04) or m.box(2.1, .06, .8, "#C9CED3", x, .8, -.8) for x in (-1.8, 1.8)]; [tyre(m, -2.9, .27*k, .9) for k in range(3)]; m.box(.7, .9, .5, RED, 2.8, 0, .9, .04); [m.box(.6, .02, .02, WHITE, 2.8, .2+.2*i, 1.16) for i in range(4)]; return m
def pitgarage():
    m = P_("pitgarage", "Pit garajları", 3200, "solid"); W = 18; m.box(W, 4.6, 7, "#DDE1E4", 0, 0, -.5); m.box(W+.6, .5, 8.2, "#2B3138", 0, 4.4, 0, .05); m.box(W, .7, .1, ORG, 0, 3.6, 3.05)
    for i in range(4): x = -6.75+4.5*i; m.box(3.9, 3.3, .08, "#171B1F", x, 0, 3.0); m.box(3.9, .5, .10, "#9AA3AA", x, 2.8, 3.02); m.box(.5, 3.6, .3, WHITE, x-2.25, 0, 3.05); number(m, str(i+1), x, 3.95, 3.12, .5, WHITE); m.box(1.0, .9, .3, (RED, BLUE, GREEN, YEL)[i], x-1.2, 0, 3.1, .03); tyre(m, x+1.3, 0, 3.4); tyre(m, x+1.3, .27, 3.4)
    m.box(.5, 3.6, .3, WHITE, 9.0-.25, 0, 3.05); m.box(W-1, 2.6, 5, GLASSB, 0, 4.9, -1.2); [m.box(.12, 2.6, .12, WHITE, -8.4+1.4*i, 4.9, 1.32) for i in range(13)]; m.box(W, .35, 6, WHITE, 0, 7.5, -1.0, .05); railing(m, -9, 9, 4.9, 3.9, 1.0, STEEL, 24); acunit(m, -4, 7.85, -1.5); acunit(m, 4, 7.85, -1.5); [flagpole(m, x, 7.8, .5, 2.4, c, 1.3, .8, f"flag{i}") for i, (x, c) in enumerate(((-8, YEL), (8, RED)))]; return m
def podium(): m = P_("podium", "Podyum", 900); [m.box(1.3, h, 1.2, c, x, 0, 0, .03) or m.box(1.3, .08, 1.2, WHITE, x, h, 0) for x, h, c in ((0, 1.1, YEL), (-1.35, .8, "#B9C0C6"), (1.35, .55, "#B8743A"))]; [number(m, t, x, y, .605, .4, INK) for t, x, y in (("1", 0, .6), ("2", -1.35, .42), ("3", 1.35, .29))]; m.box(5, 2.8, .12, "#1E2329", 0, 0, -1.0); checker(m, 4.8, .5, 0, 2.2, -.93, 12); [m.box(.9, .4, .02, c, -1.5+1.5*i, 1.6, -.93) for i, c in enumerate((ORG, WHITE, ORG))]; return m
def timing(): m = P_("timing", "Sıralama kulesi", 1200, "solid"); m.box(2, .5, 1.6, CONC, 0, 0, 0, .05); m.box(1.5, 9, .9, "#1E2329", 0, .5, 0, .06); m.box(1.7, .9, 1.1, ORG, 0, 9.4, 0, .05); [m.box(1.2, .85, .03, "#0C0E10", 0, .9+.95*i, .46) or number(m, str(9-i), -.32, 1.33+.95*i, .49, .5, YEL) or m.box(.4, .12, .02, WHITE, .3, 1.27+.95*i, .48) for i in range(9)]; checker(m, 1.4, .4, 0, 9.6, .56, 8); return m
def arrowboard(): m = P_("arrowboard", "Işıklı ok panosu", 900, "topple"); m.box(1.8, .3, 1.0, ORG, 0, .3, 0, .04); [m.cyl(.3, .14, INK, x, .3, 0, 10, axis="x") for x in (-1.05, .91)]; m.box(.12, 1.1, .12, STEEL, 0, .6, 0); m.box(2.3, 1.15, .1, INK, 0, 1.6, 0, .03); moving(m, "arrow", (0, 2.2, 0), (0, 1, 0), "pulse", .15, 2.5, "always", lambda m: [m.cyl(.065, .03, "#FFC23A", x, y, .05, 6, axis="z") for x, y in [(-.8+.25*i, 2.17) for i in range(7)]+[(.45, 2.42), (.45, 1.92), (.2, 2.6), (.2, 1.74)]]); return m
def arch():
    m = P_("arch", "Şişme takı", 900, "topple"); n = 14; w = 7.2; P = [(-w, 0, 0), (-w, 2.2, 0)]+[(-w*math.cos(math.pi*i/n), 2.2+4.6*math.sin(math.pi*i/n), 0) for i in range(1, n)]+[(w, 2.2, 0), (w, 0, 0)]; k = len(P)
    for i in range(k-1): m.tube([P[i], P[i+1]], .75, (ORG, WHITE, "#1E4F9C")[i % 3], 10)
    [m.box(2.1, .4, 2.1, INK, x, 0, 0, .05) for x in (-w, w)]; m.box(6, 1.1, .08, WHITE, 0, 6.2, .75); checker(m, 5.8, .9, 0, 6.3, .8, 18); return m
def kerb(): m = P_("kerb", "Pist kenar taşı", 300, "solid"); [m.prism([(-.45, 0), (.45, 0), (.40, .05), (-.40, .13)], 1.0, RED if i % 2 else WHITE, "x", -4+i) for i in range(8)]; return m
def camtower(): m = P_("camtower", "Yayın kamerası kulesi", 1300, "topple"); mast(m, 0, 0, 4.2, 1.3, "#5D666E"); m.box(2.0, .12, 2.0, WOOD, 0, 4.2, 0); [railing(m, -1, 1, 4.3, z, .95, STEEL, 5) for z in (-.97, .97)]; m.cyl(.05, 1.1, DARK, 0, 4.3, .3, 6); swing(m, "camera", (0, 5.4, .3), (0, 1, 0), lambda m: (m.box(.34, .4, .8, "#3A4148", 0, 5.4, .3, .04), m.cyl(.15, .35, INK, 0, 5.6, .7, 10, axis="z"), m.cyl(.12, .02, "#5B86A0", 0, 5.6, 1.05, 10, axis="z"), m.box(.12, .14, .3, INK, 0, 5.8, .1)), 35, .25); return m
def fireext(): m = P_("fireext", "Yangın söndürme noktası", 900, "burst"); m.box(1.1, 1.3, .08, RED, 0, .3, -.12); m.box(.9, .3, .02, WHITE, 0, 1.2, -.07); [m.box(.07, .4, .07, STEEL, x, 0, -.12) for x in (-.45, .45)]; [m.lathe([(0, .11), (.04, .13), (.55, .13), (.64, .06), (.72, .05)], "#D2322A", x, .35, .06, 9) or m.box(.2, .05, .06, INK, x, 1.05, .06) or m.tube([(x+.05, 1.05, .08), (x+.18, .9, .12), (x+.16, .6, .14)], .018, INK, 4) for x in (-.25, .25)]; return m
def tyrestack(): m = P_("tyrestack", "Lastik yığını", 1500, "topple"); [tyre(m, x+.02*((k*7) % 3-1), .27*k, z, band=b if k % 2 else None) for x, z, n, b in ((0, 0, 5, RED), (.78, .1, 3, WHITE), (.38, .7, 2, YEL)) for k in range(n)]; return m
def pitwall(): m = P_("pitwall", "Pit duvarı standı", 1200); m.box(4.2, 1.0, .3, WHITE, 0, 0, .7, .03); m.box(4.2, .25, .32, RED, 0, .7, .7); m.box(4.2, .12, 1.5, CONCD, 0, 0, -.2); m.box(3.8, .08, .6, "#3B4248", 0, .95, -.0); [m.box(.75, .5, .06, INK, -1.35+.9*i, 1.12, .2) or m.box(.67, .42, .02, ("#2D8FA8", "#3E8F4A", "#2D8FA8", ORG)[i], -1.35+.9*i, 1.16, .16) for i in range(4)]; [m.box(.09, 2.4, .09, STEEL, x, 0, -.6) for x in (-1.9, 1.9)]; m.prism([(-1.0, 2.35), (.9, 2.6), (.9, 2.7), (-1.0, 2.45)], 4.4, ORG, "x", -2.2); [m.cyl(.17, .06, INK, x, .6, -.35, 8) or m.cyl(.04, .6, STEEL, x, 0, -.35, 6) for x in (-1.2, 0, 1.2)]; return m
ALL = [startgate, tirewall, concrete, plastic, guardrail, chevron, distance, banner, marshal, lighttower, cone, drum, catchfence, grandstand, stand_small, pittent, pitgarage, podium, timing, arrowboard, arch, kerb, camtower, fireext, tyrestack, pitwall]
