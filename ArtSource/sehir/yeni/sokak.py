"""Şehir sokak donatısı (yeni tarz). Yola bakan yüz +Z. Yazı yok; işaretler biçimle anlatılır."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cevre import *
from araba import number
S = lambda k, t, lim=1800, tough="topple": M(k, t, "sokak", tough, lim)
IRON = "#25302E"

def base(m, r=.22, col=IRON, x=0, z=0): m.lathe([(0, r), (.10, r), (.16, r*.72), (.42, r*.55), (.50, r*.62), (.56, r*.34)], col, x, 0, z, 8)
def lantern(m, x, y, z, k=1, col=IRON):
    with m.at(x, y, z, k=k): m.cyl(.13, .06, col, 0, 0, 0, 6); m.lathe([(.06, .13), (.46, .21)], "#FFE9B0", n=6); m.lathe([(.46, .27), (.52, .27), (.68, .09), (.80, .02)], col, n=6); [m.tube([(.135*math.cos(a), .06, .135*math.sin(a)), (.215*math.cos(a), .46, .215*math.sin(a))], .014, col, 4) for a in [math.pi/3*i+math.pi/6 for i in range(6)]]
def lamp_classic(): m = S("lamp_classic", "Klasik sokak lambası"); base(m); m.cyl(.07, 3.5, IRON, 0, .5, 0, 8, r2=.05); m.cyl(.10, .08, IRON, 0, 3.3, 0, 8); lantern(m, 0, 3.95, 0, 1.1); m.tube([(-.45, 3.2, 0), (.45, 3.2, 0)], .025, IRON, 5); return m
def lamp_twin():
    m = S("lamp_twin", "Çift kollu lamba"); base(m, .26); m.cyl(.08, 4.4, IRON, 0, .5, 0, 8, r2=.055)
    for s in (-1, 1): m.tube([(0, 4.2, 0), (s*.45, 4.75, 0), (s*.9, 4.7, 0), (s*1.0, 4.45, 0)], .035, IRON, 6); m.lathe([(0, .10), (-.05, .24), (-.22, .20), (-.30, .08)][::-1], ["#FFE9B0", "#FFE9B0", IRON], s*1.0, 4.45, 0, 8)
    m.blob(.10, IRON, 0, 4.95, 0, 0, 1)
    with m.at(0, 2.9, 0): m.tube([(-.75, .8, 0), (.75, .8, 0)], .02, IRON, 5); [m.box(.52, 1.0, .03, c, q, -.25, 0) for q, c in ((-.42, "#2C64B8"), (.42, "#E2702A"))]; [m.box(.52, .22, .035, WHITE, q, .05, 0) for q in (-.42, .42)]
    return m
def lamp_modern(): m = S("lamp_modern", "Cadde aydınlatması"); m.cyl(.20, .25, STEEL, n=8); m.tube([(0, .2, 0), (0, 6.2, 0), (0, 7.0, .35), (0, 7.3, 1.1), (0, 7.35, 2.2)], [.11, .085, .075, .065, .055], STEEL, 8); m.box(.34, .12, .95, "#5D666E", 0, 7.27, 2.4, .03); m.box(.24, .03, .7, "#FFF3CF", 0, 7.245, 2.45); return m
def head(m, x, y, z, lit=0, k=1):
    with m.at(x, y, z, k=k):
        m.box(.36, 1.02, .26, "#23272B", 0, 0, 0, .04); m.box(.50, 1.16, .04, "#23272B", 0, -.07, -.12)
        for i, c in enumerate((GREEN, YEL, RED)): m.cyl(.11, .03, c if i == lit else shade(c, .5), 0, .19+.32*i, .13, 10, axis="z"); m.prism([(-.14, .19+.32*i), (-.10, .31+.32*i), (0, .345+.32*i), (.10, .31+.32*i), (.14, .19+.32*i), (.11, .19+.32*i), (.08, .29+.32*i), (0, .315+.32*i), (-.08, .29+.32*i), (-.11, .19+.32*i)], .16, "#23272B", "z", .12)
def signal_arm():
    m = S("signal_arm", "Kollu trafik ışığı"); m.cyl(.22, .3, CONC, n=8); m.tube([(0, .2, 0), (0, 5.6, 0)], [.12, .09], "#3B4248", 8); m.tube([(0, 5.3, 0), (.9, 5.75, 0), (5.0, 5.95, 0)], [.075, .07, .045], "#3B4248", 7); [head(m, x, 4.72, .16, 0) or m.tube([(x, 5.75, 0), (x, 5.95, 0)], .03, "#3B4248", 5) for x in (2.4, 4.6)]; head(m, 0, 2.6, .2, 0, .9); m.box(1.7, .42, .05, GREEN, 1.3, 5.05, .08, .0); m.box(1.3, .12, .03, WHITE, 1.3, 5.2, .11); return m
def signal_post(): m = S("signal_post", "Yaya ışığı"); m.cyl(.16, .15, CONC, n=8); m.cyl(.06, 3.0, "#3B4248", 0, .1, 0, 8); head(m, 0, 2.3, .12, 2, .85); m.box(.2, .3, .14, YEL, 0, 1.1, .08, .02); m.cyl(.04, .03, WHITE, 0, 1.25, .15, 8, axis="z"); return m
def post(m, h=2.6): m.cyl(.045, h, STEEL, n=6); m.box(.34, .06, .34, CONCD)
def sign(key, title, f, h=2.6):
    m = S(key, title, 500); post(m, h); f(m, h-.35); return m
def plate_(m, P, y, col, rim=WHITE, z=.05):
    m.prism([(a, b+y) for a, b in P], .03, rim, "z", z); m.prism([(a, b+y) for a, b in inset(P, .05)], .012, col, "z", z+.03)
def arrow(m, y, d=1, col=WHITE, z=.09, k=1): m.prism([(d*x*k, q*k+y) for x, q in ((-.24, -.05), (.04, -.05), (.04, -.16), (.27, 0), (.04, .16), (.04, .05), (-.24, .05))], .012, col, "z", z)
def sign_stop(): return sign("sign_stop", "Dur işareti", lambda m, y: (plate_(m, ngon(.42, 8), y, "#C3261F"), m.box(.52, .12, .012, WHITE, 0, y-.06, .092)))
def sign_noentry(): return sign("sign_noentry", "Girilmez işareti", lambda m, y: (plate_(m, ngon(.40, 14), y, "#C3261F"), m.box(.52, .13, .012, WHITE, 0, y-.065, .092)))
def sign_speed(): return sign("sign_speed", "Hız işareti", lambda m, y: (plate_(m, ngon(.40, 14), y, WHITE, "#C3261F"), number(m, "50", 0, y, .098, .30, "#17191D")))
def sign_yield(): return sign("sign_yield", "Yol ver işareti", lambda m, y: (plate_(m, [(0, -.42), (.46, .36), (-.46, .36)], y, WHITE, "#C3261F")))
def sign_oneway(): return sign("sign_oneway", "Tek yön işareti", lambda m, y: (plate_(m, rrect(.95, .42, .05), y, "#1E4F9C"), arrow(m, y, 1, k=1.2)))
def sign_parking(): return sign("sign_parking", "Park işareti", lambda m, y: (plate_(m, rrect(.62, .78, .06), y, "#1E4F9C"), m.box(.09, .48, .012, WHITE, -.12, y-.24, .092), m.box(.22, .09, .012, WHITE, .02, y+.15, .092), m.box(.22, .09, .012, WHITE, .02, y-.05, .092), m.box(.09, .29, .012, WHITE, .13, y-.05, .093)))
def sign_crossing(): return sign("sign_crossing", "Yaya geçidi işareti", lambda m, y: (plate_(m, rrect(.72, .72, .05), y, "#1E4F9C"), m.prism([(-.27, y-.22), (.27, y-.22), (0, y+.27)], .012, WHITE, "z", .092), [m.box(.05, .14, .012, "#17191D", -.12+.08*i, y-.20, .104) for i in range(4)]))
def sign_works(): return sign("sign_works", "Yol çalışması işareti", lambda m, y: (plate_(m, ngon(.48, 4, 0), y, "#F08A1C", "#17191D"), m.box(.07, .24, .012, "#17191D", 0, y-.02, .092), m.box(.07, .07, .012, "#17191D", 0, y-.15, .092)))
def sign_streets():
    m = S("sign_streets", "Sokak adı tabelaları", 500); post(m, 3.0); [m.box(1.15, .24, .04, GREEN, .28, 2.72, 0), m.box(.85, .07, .05, WHITE, .28, 2.80, 0), m.box(.04, .24, 1.15, GREEN, 0, 2.42, .28), m.box(.05, .07, .85, WHITE, 0, 2.50, .28)]; return m
def sign_gantry():
    m = S("sign_gantry", "Cadde üstü yön tabelası", 2200, "solid"); w = 15
    for x in (-w/2, w/2): m.box(1, .5, 1, CONC, x, 0, 0, .05); [m.box(.13, 6.6, .13, STEEL, x+a, .4, b) for a in (-.25, .25) for b in (-.25, .25)]; [m.tube([(x-.25, .8+1.2*i, .25), (x+.25, 2.0+1.2*i, .25)], .03, STEEL, 4) for i in range(5)]
    for y, z in ((6.4, -.25), (6.4, .25), (7.2, -.25), (7.2, .25)): m.box(w+.5, .12, .12, STEEL, 0, y, z)
    for i in range(12): m.tube([(-w/2+w*i/12, 6.45, .25), (-w/2+w*(i+1)/12, 7.25, .25)], .03, STEEL, 4)
    for x, c, d in ((-3.9, GREEN, -1), (3.2, "#1E4F9C", 1)):
        m.box(5.4, 2.1, .12, WHITE, x, 5.7, .42, .02); m.box(5.2, 1.9, .03, c, x, 5.8, .475)
        with m.at(x+d*1.8, 0, .42): arrow(m, 6.75, d, k=2.4)
        [m.box(2.6-.7*i, .26, .03, WHITE, x-d*.7, 7.0-.55*i, .49) for i in range(2)]
    return m
def bench():
    m = S("bench", "Ahşap bank")
    for x in (-.8, .8): m.tube([(x, 0, .28), (x, .42, .26), (x, .42, -.2), (x, .88, -.32)], .035, IRON, 5); m.tube([(x, 0, -.3), (x, .42, -.2)], .035, IRON, 5); m.tube([(x, .42, .26), (x, .64, .26), (x, .64, -.24)], .025, IRON, 5)
    for i in range(4): m.box(1.9, .05, .11, WOOD if i % 2 else shade(WOOD, .9), 0, .44, .22-.135*i, .012)
    for i in range(3): m.box(1.9, .11, .04, WOOD if i % 2 else shade(WOOD, .9), 0, .54+.13*i, -.25-.035*i, .012)
    return m
def bench_stone(): m = S("bench_stone", "Taş bank"); [m.box(.32, .4, .5, CONCD, x, 0, 0, .04) for x in (-.7, .7)]; m.box(2.1, .13, .62, CONC, 0, .4, 0, .04); return m
def bin_street(): m = S("bin_street", "Çöp kutusu"); m.lathe([(0, .24), (.06, .28), (.74, .30)], "#2F4B40", n=10); [m.box(.05, .62, .02, "#46685A", .295*math.cos(a), .08, .295*math.sin(a)) for a in [math.pi/5*i for i in range(10)]]; m.lathe([(.74, .33), (.80, .33), (.98, .20), (1.02, .05)], IRON, n=10); m.box(.30, .11, .02, "#101315", 0, .80, .28); return m
def bins_recycle(): m = S("bins_recycle", "Geri dönüşüm kutuları"); [(m.box(.55, 1.0, .58, c, x, .06, 0, .05), m.box(.6, .12, .64, shade(c, .75), x, 1.06, 0, .04), m.box(.34, .09, .02, "#14181A", x, .86, .295), m.box(.22, .22, .02, WHITE, x, .42, .295)) for x, c in ((-.62, "#2C64B8"), (0, "#3E8F4A"), (.62, "#E2A92A"))]; return m
def hydrant():
    m = S("hydrant", "Yangın musluğu", 900, "burst"); c = "#D2322A"; m.lathe([(0, .24), (.06, .24), (.08, .16), (.58, .15), (.60, .20), (.66, .20), (.70, .16), (.82, .10), (.88, .05)], c, n=10); m.cyl(.05, .07, YEL, 0, .86, 0, 5)
    for s in (-1, 1): m.cyl(.075, .13, c, s*.13 if s > 0 else -.26, .44, 0, 8, axis="x"); m.cyl(.09, .04, YEL, .26 if s > 0 else -.30, .44, 0, 6, axis="x")
    m.cyl(.09, .13, c, 0, .40, .13, 8, axis="z"); m.cyl(.11, .05, YEL, 0, .40, .26, 6, axis="z"); return m
def mailbox(): m = S("mailbox", "Posta kutusu", 700); c = "#24539B"; m.prism([(-.3, .28), (.3, .28), (.3, 1.05), (.21, 1.24), (0, 1.32), (-.21, 1.24), (-.3, 1.05)], .5, c, "z", -.25, .02); [m.box(.07, .3, .07, shade(c, .7), x, 0, z) for x in (-.24, .24) for z in (-.18, .18)]; m.box(.44, .05, .03, "#101820", 0, 1.0, .25); m.box(.46, .26, .03, shade(c, 1.15), 0, .66, .25); m.box(.3, .14, .02, WHITE, 0, .44, .255); return m
def newsstand():
    m = S("newsstand", "Gazete büfesi", 3000, "break"); c = "#2C5A4E"; m.box(3.2, .16, 1.8, CONCD); m.box(3.0, 2.3, 1.1, c, 0, .16, -.3); m.box(2.6, 1.0, .06, "#1C2A2C", 0, 1.2, .26); m.box(3.1, .1, .75, WOOD, 0, .95, .58, .02); m.box(3.0, .8, .6, shade(c, .8), 0, .16, .5)
    R = m.rnd; [m.box(.24, .32, .03, R.choice((RED, YEL, BLUE, WHITE, ORANGE, "#7FB7C9")), -1.2+.3*i, 1.35+.4*j, .31) for i in range(9) for j in range(2)]; [m.box(.3, .08+.03*(i % 3), .4, R.choice((WHITE, "#E8DFCF", "#CFD8DC")), -1.25+.42*i, 1.05, .6) for i in range(7)]
    m.box(3.4, .14, 1.5, shade(c, .8), 0, 2.46, -.3, .03); swing(m, "awning", (0, 2.5, .3), (1, 0, 0), lambda m: awning(m, 0, 2.56, 3.2, 1.1, .4, "#D9A62B", WHITE), 14, 3, "hit"); m.box(2.0, .5, .14, "#D9A62B", 0, 2.6, .1, .03); [m.box(.22, .24, .03, c, -.7+.35*i, 2.73, .19) for i in range(5)]; return m
def kiosk():
    m = S("kiosk", "Sekizgen kiosk", 2600, "break"); c = "#8E2F2A"; P = lambda r, y: [(x, y, -z) for x, z in ngon(r, 8)]
    m.rings([P(1.5, 0), P(1.5, .2)], CONCD); m.rings([P(1.25, .2), P(1.25, 1.1)], c); m.rings([P(1.15, 1.1), P(1.15, 2.4)], GLASSB); [m.box(.12, 1.4, .12, CREAM, x, 1.05, z) for x, z in ngon(1.22, 8)]; m.rings([P(1.65, 2.4), P(1.65, 2.55), P(.5, 3.3), P(.32, 3.5)], [CREAM, shade(c, .9), shade(c, .8)]); m.lathe([(0, .30), (.35, .34), (.6, .12), (.95, .02)], YEL, 0, 3.5, 0, 8); m.box(1.1, .08, .45, CREAM, 0, 1.1, 1.3, .02); return m
def busstop():
    m = S("busstop", "Cam durak", 2400, "break"); m.box(4.6, .14, 1.8, CONC, 0, 0, 0, .03); [m.box(.1, 2.5, .1, IRON, x, .14, z) for x in (-2.1, 0, 2.1) for z in (-.7,)]; [m.box(.1, 2.5, .1, IRON, x, .14, .45) for x in (-2.1, 2.1)]; [m.box(1.95, 1.8, .04, "#8FC1D6", x, .5, -.7) for x in (-1.05, 1.05)]; [m.box(.04, 1.8, 1.0, "#8FC1D6", x, .5, -.12) for x in (-2.1,)]; m.box(.12, 1.9, 1.1, "#23272B", 2.1, .4, -.12, .02); m.box(.02, 1.6, .85, ORANGE, 2.17, .55, -.12); m.box(.02, 1.6, .85, "#2F6E7E", 2.03, .55, -.12)
    m.box(4.8, .14, 1.9, IRON, 0, 2.64, .0, .04); m.box(4.6, .05, 1.7, "#5B86A0", 0, 2.78, 0); [m.box(3.4, .05, .1, WOOD, -.2, .58, -.5+.13*i) for i in range(3)]; [m.box(.06, .45, .3, IRON, x, .14, -.38) for x in (-1.6, 0, 1.2)]; m.cyl(.045, 3.4, STEEL, -2.6, 0, .5, 6); swing(m, "sign", (-2.6, 3.4, .5), (0, 0, 1), lambda m: (m.box(.6, .6, .05, BLUE, -2.6, 2.8, .5, .02), m.box(.36, .2, .02, WHITE, -2.6, 3.05, .53), m.box(.36, .06, .02, WHITE, -2.6, 2.93, .53)), 16, 3, "hit"); return m
def phonebox(): m = S("phonebox", "Telefon kabini", 1600, "break"); c = "#2C64B8"; m.box(1.0, .1, 1.0, CONCD); [m.box(.09, 2.2, .09, STEEL, x, .1, z) for x in (-.42, .42) for z in (-.42, .42)]; m.box(1.0, .38, 1.0, c, 0, 2.2, 0, .04); m.box(.6, .16, .02, WHITE, 0, 2.3, .5); [m.box(.76, .06, .04, STEEL, 0, y, -.42) for y in (.3, 1.1, 2.1)]; m.box(.76, 1.9, .03, "#8FC1D6", 0, .25, -.42); [m.box(.03, 1.9, .76, "#8FC1D6", x, .25, 0) for x in (-.42, .42)]; m.box(.34, .55, .22, "#23272B", 0, 1.1, -.28, .02); m.tube([(-.10, 1.5, -.15), (-.2, 1.2, -.05), (-.16, 1.1, -.15)], .018, DARK, 4); m.box(.07, .24, .08, "#101315", -.1, 1.3, -.14, .02); return m
def bollards(): m = S("bollards", "Yol babaları", 900); [bollard(m, x, 0) for x in (-1.5, -.5, .5, 1.5)]; return m
def bollards_chain():
    m = S("bollards_chain", "Zincirli babalar", 1500)
    for i in range(4): m.lathe([(0, .14), (.10, .14), (.14, .09), (.80, .075), (.84, .11), (.92, .11), (1.02, .04)], IRON, -2.1+1.4*i, 0, 0, 8)
    for i in range(3): a = -2.1+1.4*i; m.tube([(a+1.4*t, .80-.5*(t-t*t)*1.2, 0) for t in (0, .2, .4, .6, .8, 1)], .022, IRON, 4)
    return m
def parkmeter(): m = S("parkmeter", "Park sayacı", 500); m.cyl(.035, 1.1, STEEL, n=6); m.cyl(.1, .05, CONCD, n=6); m.box(.2, .3, .14, "#4A555E", 0, 1.08, 0, .03); m.lathe([(0, .11), (.10, .09), (.14, .03)], "#4A555E", 0, 1.36, 0, 8); m.box(.12, .08, .01, "#A8D8B0", 0, 1.27, .072); m.box(.07, .02, .01, YEL, 0, 1.18, .072); return m
def bike(m, x=0, z=0, col=RED, ry=90, lean=6):
    with m.at(x, 0, z, ry=ry, rz=lean):
        for a in (-.52, .52): n = 14; m.tube([(0, .34+.31*math.sin(2*math.pi*i/n), a+.31*math.cos(2*math.pi*i/n)) for i in range(n)], .022, "#1C1E21", 4, True); [m.tube([(0, .34, a), (0, .34+.3*math.sin(t), a+.3*math.cos(t))], .006, STEEL, 3) for t in [math.pi/3*i for i in range(6)]]
        for p in ([(0, .34, -.52), (0, .78, -.18), (0, .76, .34), (0, .30, -.05), (0, .34, -.52)], [(0, .30, -.05), (0, .88, -.22)], [(0, .34, .52), (0, .92, .32)]): m.tube(p, .02, col, 5)
        m.box(.13, .05, .25, DARK, 0, .88, -.24, .02); m.tube([(-.24, .94, .26), (0, .94, .34), (.24, .94, .26)], .016, DARK, 4)
def bikerack(): m = S("bikerack", "Bisikletlik", 3200); m.box(2.6, .05, .1, STEEL, 0, 0, -.35); m.box(2.6, .05, .1, STEEL, 0, 0, .35); [m.tube([(x, 0, -.35), (x, .7, -.35), (x, .8, 0), (x, .7, .35), (x, 0, .35)], .025, STEEL, 5) for x in (-1.1, -.4, .3, 1.0)]; bike(m, -.72, .05, RED, 0, 7); bike(m, .66, -.05, "#2F8F8A", 180, -7); return m
def planter_tree():
    m = S("planter_tree", "Saksılı cadde ağacı", 1800); planter(m, 1.8, 1.8, .55, "#6A6F74"); [m.box(.09, .48, .03, IRON, -.75+.25*i, .04, .91) for i in range(7)]; tree(m, 5.0, 1.55, n=6, y=.5, bare=.40, tr=.11); return m
def planter_flowers(): m = S("planter_flowers", "Çiçekli saksı", 1600); planter(m, 2.6, .8, .55, CONC); [bush(m, .34, n=2, x=x, y=.5, flower=c) for x, c in ((-.85, "#E8457A"), (0, "#F6C62C"), (.85, "#F2F0EA"))]; return m
def fence_iron():
    m = S("fence_iron", "Demir parmaklık", 1500, "break"); m.box(4, .35, .35, CONC, 0, 0, 0, .03)
    for x in (-2, 0, 2): m.box(.1, 1.5, .1, IRON, x, .3, 0); m.blob(.09, IRON, x, 1.88, 0, 0, 0)
    for y in (.5, 1.45): m.box(4, .05, .05, IRON, 0, y, 0)
    for i in range(20): x = -1.9+.2*i; m.box(.03, 1.2, .03, IRON, x, .42, 0); m.cyl(.035, .14, IRON, x, 1.62, 0, 4, r2=.003)
    return m
def gate_pillar():
    m = S("gate_pillar", "Taş kapı sütunu", 900, "break"); R = m.rnd
    for i in range(6): m.box(.86-.02*(i % 2), .38, .86-.02*(i % 2), shade("#B9AF9C", R.uniform(.92, 1.04)), 0, .39*i, 0, .03)
    m.box(1.1, .18, 1.1, "#D2CABA", 0, 2.34, 0, .04); m.rings([[(q*a, y, q*b) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for q, y in ((.48, 2.52), (.1, 2.85))], "#D2CABA"); lantern(m, 0, 2.85, 0, .9); return m
def wall_brick():
    m = S("wall_brick", "Tuğla bahçe duvarı", 1500, "break"); R = m.rnd; m.box(4, .2, .42, CONC); m.box(3.96, 1.35, .30, BRICK, 0, .2, 0); [m.box(.36, .12, .03, shade(BRICK, R.choice((.8, .88, 1.12, 1.2))), R.uniform(-1.75, 1.75), .3+.19*R.randrange(6), .151) for _ in range(26)]; m.box(4.1, .14, .46, CREAM, 0, 1.55, 0, .03); [m.box(.5, 1.75, .5, shade(BRICK, .92), x, 0, 0) or m.box(.62, .14, .62, CREAM, x, 1.75, 0, .03) for x in (-1.95, 1.95)]; return m
def flags(): m = S("flags", "Bayrak direkleri", 900); [m.box(.5, .3, .5, CONC, x, 0, 0, .03) or flagpole(m, x, .3, 0, 6.5+.5*(i % 2), c, 1.7, 1.05, f"flag{i}") for i, (x, c) in enumerate(((-2.2, ORANGE), (0, BLUE), (2.2, YEL)))]; return m
def fountain():
    m = S("fountain", "Meydan havuzu", 2600, "break"); c = "#CFC8B8"; O = lambda r, y: [(x, y, -z) for x, z in ngon(r, 12)]
    m.rings([O(3.3, 0), O(3.3, .25)], shade(c, .85)); n = 12
    for i in range(n): a, b = [(2*math.pi*(i+.5+q)/n) for q in (0, 1)]; q = lambda r, t, y: (r*math.cos(t), y, -r*math.sin(t)); m.rings([[q(3.0, a, .25), q(3.0, b, .25), q(2.6, b, .25), q(2.6, a, .25)], [q(3.05, a, .75), q(3.05, b, .75), q(2.55, b, .75), q(2.55, a, .75)]], c)
    m.rings([O(2.6, .25), O(2.6, .6)], "#4FA6C9"); m.lathe([(0, .5), (.8, .3), (1.0, .35), (1.15, 1.25), (1.35, 1.35)], c, 0, .5, 0, 12); m.cyl(1.18, .06, "#6FC0DB", 0, 1.78, 0, 12); m.lathe([(0, .22), (.7, .14), (.8, .5), (.95, .56)], c, 0, 1.84, 0, 10); m.cyl(.45, .05, "#6FC0DB", 0, 2.76, 0, 10)
    for i in range(8): a = math.pi/4*i; m.tube([((.55+d)*math.cos(a), y, (.55+d)*math.sin(a)) for d, y in ((0, 2.7), (.25, 2.75), (.5, 2.4), (.62, 1.85))], [.05, .05, .045, .04], "#BFE6F2", 4); m.tube([((1.3+d)*math.cos(a+.4), y, (1.3+d)*math.sin(a+.4)) for d, y in ((0, 1.8), (.3, 1.75), (.6, 1.2), (.7, .6))], [.06, .06, .05, .05], "#BFE6F2", 4)
    m.lathe([(0, .10), (.6, .06), (.9, .02)], "#DDF3FA", 0, 2.78, 0, 6); return m
def sculpture(): m = S("sculpture", "Halka heykel", 1200, "break"); m.box(2.2, .5, 2.2, "#4A4F55", 0, 0, 0, .05); m.box(1.7, .3, 1.7, "#5A6067", 0, .5, 0, .04); n = 16; [m.tube([(x+r*math.cos(2*math.pi*i/n), 2.35+dy+r*math.sin(2*math.pi*i/n), z+.35*math.sin(2*math.pi*i/n+q)) for i in range(n)], .15, c, 6, True) for x, dy, z, r, q, c in ((-.25, .0, 0, 1.4, 0, ORANGE), (.35, .5, .1, 1.05, 2, "#F0C53A"))]; return m
def clockpost():
    m = S("clockpost", "Meydan saati", 1500); base(m, .3); m.cyl(.09, 2.9, IRON, 0, .5, 0, 8, r2=.07); m.cyl(.52, .3, IRON, 0, 3.9, -.15, 16, axis="z"); m.lathe([(0, .16), (.1, .2), (.35, .04)], IRON, 0, 4.38, 0, 8)
    m.cyl(.14, .2, IRON, 0, 3.32, 0, 8)
    for s in (1, -1):
        with m.at(ry=0 if s > 0 else 180): m.cyl(.44, .02, "#FFF6DD", 0, 3.9, .15, 16, axis="z"); [m.box(.03, .08, .01, DARK, .37*math.sin(a), 3.9+.37*math.cos(a), .172, center=True) for a in [math.pi/6*i for i in range(12)]]
    spin(m, "minute", (0, 3.9, .18), (0, 0, -1), .02, lambda m: m.box(.035, .36, .012, DARK, 0, 3.88, .182)); spin(m, "hour", (0, 3.9, .19), (0, 0, -1), .0017, lambda m: m.box(.24, .045, .012, DARK, .10, 3.88, .195)); return m
def pano(m, w, h, y, art, z=0):
    m.box(w+.3, h+.3, .22, "#3B4248", 0, y-.15, z, .03); m.box(w, h, .03, art[0], 0, y, z+.11)
    k = art[1] if len(art) > 1 else 0
    if k == "car":   # soyut araç silueti ve hız çizgileri
        q = h*.36; m.prism([(-2.1*q, y+h*.26), (2.2*q, y+h*.26), (2.3*q, y+h*.42), (1.3*q, y+h*.5), (.5*q, y+h*.68), (-.8*q, y+h*.68), (-1.6*q, y+h*.5), (-2.1*q, y+h*.48)], .02, art[2], "z", z+.14); [m.cyl(q*.36, .03, "#17191D", x*q, y+h*.27, z+.15, 12, axis="z") or m.cyl(q*.18, .04, WHITE, x*q, y+h*.27, z+.15, 10, axis="z") for x in (-1.25, 1.35)]; [m.box(w*(.30-.06*i), h*.035, .02, art[3], -w*.30+.05*i*w, y+h*(.80-.08*i), z+.14) for i in range(3)]
    if k == "stripe": [m.prism([(-w/2+w*t, y), (-w/2+w*(t+.13), y), (-w/2+w*(t+.28), y+h), (-w/2+w*(t+.15), y+h)], .02, c, "z", z+.14) for t, c in ((.08, art[2]), (.26, art[3]), (.44, art[2]))]; m.cyl(h*.22, .03, WHITE, w*.36, y+h*.5, z+.14, 14, axis="z")
def billboard():
    m = S("billboard", "Büyük reklam panosu", 1600); m.box(1.6, .5, 1.6, CONC, 0, 0, 0, .04); m.cyl(.34, 6.0, "#4A5258", 0, .3, -.1, 10); m.box(9, .3, .5, "#4A5258", 0, 5.9, -.15); pano(m, 9.6, 4.2, 6.2, ("#1F3F66", "car", ORANGE, "#F6D24A")); m.box(9.6, .08, .9, "#4A5258", 0, 5.75, .6); railing(m, -4.8, 4.8, 5.83, 1.0, .5, "#4A5258", 16)
    moving(m, "lamps", (0, 6, .8), (0, 1, 0), "pulse", .15, 1.5, "always", lambda m: [m.box(.5, .12, .2, "#FFF1C8", x, 6.05, 1.0, .03) for x in (-3.4, 0, 3.4)]); return m
def billboard_low(): m = S("billboard_low", "Alçak pano", 700); [m.box(.16, 2.2, .16, "#4A5258", x, 0, -.1) for x in (-1.6, 1.6)]; pano(m, 4.6, 2.2, 1.0, ("#E2702A", "stripe", "#F6D24A", "#8E2F2A")); return m
def screen():
    m = S("screen", "Dijital reklam ekranı", 700); m.box(1.5, .2, .6, CONCD, 0, 0, 0, .03); m.box(1.3, 2.7, .28, "#1E2226", 0, .2, 0, .05); [m.box(1.1, 2.1, .02, "#2D8FA8", 0, .55, z) for z in (.145, -.145)]; m.prism([(-.55, .55), (.1, .55), (.55, 1.4), (.55, 2.0)], .02, "#F2B91E", "z", .155); m.cyl(.24, .02, ORANGE, -.2, 2.1, .155, 12, axis="z"); return m
def chair(m, x, z, ry=0, col="#2F5D50"):
    with m.at(x, 0, z, ry=ry): m.box(.42, .04, .42, col, 0, .44, 0, .01); m.box(.42, .4, .03, col, 0, .5, -.2, .01); [m.tube([(a, 0, b*1.15), (a*.9, .45, b)], .015, IRON, 4) for a in (-.18, .18) for b in (-.18, .18)]
def cafe_set():
    m = S("cafe_set", "Şemsiyeli kafe masası", 1800, "break"); m.cyl(.28, .06, CONCD, n=8); m.cyl(.035, 2.5, STEEL, n=6); m.cyl(.48, .05, WOOD, 0, .72, 0, 12); n = 8
    def f(m):
        for i in range(n):
            a, b = 2*math.pi*(i+.5)/n, 2*math.pi*(i+1.5)/n; q = lambda r, t, y: (r*math.cos(t), y, -r*math.sin(t)); c = ORANGE if i % 2 else "#F6EAD2"; m.rings([[q(1.35, a, 2.05), q(1.35, b, 2.05), q(.06, b, 2.48), q(.06, a, 2.48)], [q(1.35, a, 2.10), q(1.35, b, 2.10), q(.06, b, 2.62), q(.06, a, 2.62)]], c); m.rings([[q(1.35, a, 1.90), q(1.35, b, 1.90), q(1.32, b, 1.90), q(1.32, a, 1.90)], [q(1.35, a, 2.08), q(1.35, b, 2.08), q(1.32, b, 2.08), q(1.32, a, 2.08)]], c)
    swing(m, "parasol", (0, 2.4, 0), (0, 0, 1), f, 3, .8); [chair(m, .85*math.sin(a), .85*math.cos(a), math.degrees(a)+180) for a in (.5, 2.6, 4.7)]; m.cyl(.05, .1, WHITE, .2, .77, .1, 8); m.cyl(.05, .1, WHITE, -.2, .77, -.12, 8); return m
def cafe_row(): m = S("cafe_row", "Kafe önü masaları", 1800, "break"); [(m.cyl(.36, .04, "#F3F1EC", x, .72, 0, 12), m.cyl(.03, .72, IRON, x, 0, 0, 6), m.cyl(.2, .03, IRON, x, 0, 0, 8), chair(m, x-.62, 0, 90, "#B5452F"), chair(m, x+.62, 0, -90, "#B5452F")) for x in (-1.6, 0, 1.6)] and [chair(m, x, .7, 180, "#B5452F") for x in (-1.6, 1.6)]; return m
def foodcart():
    m = S("foodcart", "Yiyecek arabası", 2200, "break"); c = "#D2432F"; m.box(2.0, .9, .95, c, 0, .4, 0, .05); m.box(2.1, .07, 1.05, "#D9DEE2", 0, 1.3, 0, .02); m.box(.9, .4, .7, "#A8D0DC", -.45, 1.37, 0, .02); m.box(.6, .22, .5, STEEL, .5, 1.37, 0, .03); [m.cyl(.32, .08, DARK, x, .32, z, 12, axis="z") or m.cyl(.14, .1, YEL, x, .32, z, 8, axis="z") for x in (-.6,) for z in (.46, -.54)]; m.box(.08, .4, .08, STEEL, .85, 0, 0); m.tube([(1.0, 1.1, -.35), (1.4, 1.15, -.35), (1.4, 1.15, .35), (1.0, 1.1, .35)], .03, STEEL, 5); [m.box(1.6, .1, .03, "#F6EAD2", 0, .6+.25*i, .48) for i in range(2)]
    m.cyl(.035, 1.5, STEEL, 0, 1.3, 0, 6); m.rings([[(x*1.5, 2.35, -z*1.5) for x, z in ngon(1, 8)], [(x*.05, 2.95, -z*.05) for x, z in ngon(1, 8)]], [[YEL, "#F6EAD2"]*4], capcol="#C9A03A"); return m
def dumpster():
    m = S("dumpster", "Çöp konteyneri", 1200); c = "#2F6B4A"; m.prism([(-.75, .18), (.62, .18), (.85, 1.05), (.75, 1.3), (-.75, 1.45)], 2.6, c, "x", -1.3, .02); [m.box(.09, .9, .06, shade(c, .8), x, .25, .86) for x in (-.9, -.3, .3, .9)]; [m.box(.12, .16, .5, STEEL, s*1.36, .85, 0) for s in (-1, 1)]; [m.cyl(.09, .08, DARK, x, .09, z, 8, axis="x") for x in (-1.1, 1.0) for z in (-.5, .5)]
    for i, x in enumerate((-.65, .65)): moving(m, f"lid{i}", (x, 1.45, -.75), (1, 0, 0), "hinge", -70, 3, "hit", lambda m: m.prism([(-.78, 1.46), (-.78, 1.52), (.80, 1.37), (.80, 1.31)], 1.26, "#23282B", "x", x-.63))
    return m
def crate(m, x, y, z, s=.9, ry=0, c="#B98A4E"):
    with m.at(x, y, z, ry=ry): 
        m.box(s*.92, s*.92, s*.92, shade(c, .8), 0, s*.04, 0)
        for a in (-1, 1):
            for b in (-1, 1): m.box(.1*s, s, .1*s, c, a*s*.45, 0, b*s*.45); m.box(s*.8, .1*s, .06*s, c, 0, s*.45+a*s*.45-.05*s+(.0 if a > 0 else .05*s), b*s*.47); m.box(.06*s, .1*s, s*.8, c, b*s*.47, s*.45+a*s*.45-.05*s+(.0 if a > 0 else .05*s), 0)
def crates(): m = S("crates", "Tahta kasalar", 1400, "break"); crate(m, -.55, 0, 0, 1.0, 6); crate(m, .55, 0, .05, .9, -8); crate(m, -.1, 1.0, 0, .85, 20); return m
def pallets(): m = S("pallets", "Palet yığını", 1800, "break"); [(m.box(1.2, .03, .14, shade(WOOD, 1.1 if j % 2 else 1), 0, .19*i+.11, -.42+.21*j) or None) for i in range(5) for j in range(5)] and [m.box(.1, .09, 1.0, shade(WOOD, .8), x, .19*i+.02, 0) for i in range(5) for x in (-.52, 0, .52)]; return m
def utilbox(): m = S("utilbox", "Trafo dolabı", 700, "burst"); c = "#7F8C86"; m.box(1.5, .14, .7, CONC); m.box(1.35, 1.35, .55, c, 0, .14, 0, .03); m.box(1.45, .1, .65, shade(c, .85), 0, 1.49, 0, .03); [m.box(.6, 1.1, .02, shade(c, 1.12), x, .26, .28) for x in (-.33, .33)]; m.box(.04, .16, .04, DARK, -.06, .75, .3); [m.box(.4, .03, .01, DARK, x, 1.08+.07*i, .295) for x in (-.33, .33) for i in range(3)]; m.prism([(.2, .5), (.46, .5), (.33, .74)], .012, YEL, "z", .29); return m
def bags(): m = S("bags", "Çöp torbaları", 700); [m.blob(r, ["#3A3F45", "#2A2E33", "#1D2024"], x, r*.7, z, .14, 1, (1, .85, 1), flat=0) or m.cyl(.05, .14, "#3A3F45", x, r*1.45, z, 5, r2=.10) for x, z, r in ((-.45, 0, .4), (.3, .1, .45), (-.05, -.45, .36), (.05, .5, .3))]; return m
def pole_transformer():
    m = S("pole_transformer", "Trafolu elektrik direği", 1500, "burst"); m.cyl(.17, 9, "#7A5A3E", n=8, r2=.12); [m.box(2.4, .13, .13, "#6A4C33", 0, y, .12) for y in (8.3, 7.4)]; [m.lathe([(0, .05), (.05, .08), (.1, .05), (.16, .07), (.2, .03)], "#7FA8B5", x, y+.13, .12, 6) for y in (8.3, 7.4) for x in (-1.1, -.55, .55, 1.1)]; m.lathe([(0, .28), (.05, .32), (.95, .32), (1.02, .26)], "#8E979D", .5, 5.7, .1, 10); [m.cyl(.04, .2, "#7FA8B5", .5+q, 6.72, .1, 6) for q in (-.12, .12)]; m.tube([(.4, 6.9, .1), (.55, 7.4, .12)], .015, DARK, 4); m.tube([(0, 5.6, 0), (0, 5.6, .9), (0, 5.4, 1.5)], .04, STEEL, 5); m.box(.3, .1, .5, "#5D666E", 0, 5.3, 1.6, .03); return m
def gascage(): m = S("gascage", "Tüp kafesi", 1600, "burst"); m.box(2.2, .1, .9, CONCD); [m.lathe([(0, .17), (.05, .2), (.7, .2), (.8, .12), (.84, .06), (.92, .06)], c, x, .1, z, 9) for i, (x, z) in enumerate([(-.75+.5*a, -.2+.42*b) for a in range(4) for b in range(2)]) for c in [("#D98B2B", "#4F7FB0")[i % 2]]]; [m.box(.06, 1.5, .06, IRON, x, .1, z) for x in (-1.05, 1.05) for z in (-.4, .4)]; [m.box(2.1, .04, .04, IRON, 0, y, z) for y in (.5, 1.0, 1.56) for z in (-.4, .4)]; [m.box(.025, 1.4, .025, IRON, -1.05+.21*i, .15, .4) for i in range(11)]; m.box(2.2, .06, .95, RED, 0, 1.6, 0); return m
def cabledrum(): m = S("cabledrum", "Kablo makarası", 900); [m.cyl(.85, .1, shade(WOOD, 1.1), x, .85, 0, 14, axis="x") for x in (-.5, .4)]; m.cyl(.58, .8, "#2B2F35", -.4, .85, 0, 14, axis="x"); [m.cyl(.6, .06, "#E2702A", -.33+.2*i, .85, 0, 14, axis="x") for i in range(4)]; m.cyl(.12, 1.06, IRON, -.53, .85, 0, 8, axis="x"); return m
def pipes():
    m = S("pipes", "Beton boru yığını", 1600, "break")
    for x, y in ((-1.05, .52), (0, .52), (1.05, .52), (-.52, 1.43), (.52, 1.43)):
        n = 12
        for i in range(n): a, b = [2*math.pi*(i+q)/n for q in (0, 1)]; q = lambda r, t, z: (x+r*math.cos(t), y+r*math.sin(t), z); m.rings([[q(.40, a, -1.3), q(.52, a, -1.3), q(.52, b, -1.3), q(.40, b, -1.3)], [q(.40, a, 1.3), q(.52, a, 1.3), q(.52, b, 1.3), q(.40, b, 1.3)]], CONC if i % 2 else shade(CONC, .95))
    [m.box(.16, .2, 2.0, WOOD, s*1.62, 0, 0) for s in (-1, 1)]; return m
def scaffold():
    m = S("scaffold", "Cephe iskelesi", 2200, "break")
    for x in (-3, 0, 3):
        for z in (-.5, .5): m.cyl(.04, 6.6, YEL, x, 0, z, 5)
    for y in (2, 4, 6): m.box(6.3, .07, 1.1, WOOD, 0, y, 0); [m.tube([(-3, y+h, .5), (3, y+h, .5)], .028, YEL, 4) for h in (.5, 1.0) if y+h < 6.8 or h < 1]; [m.tube([(x, y, -.5), (x, y, .5)], .028, YEL, 4) for x in (-3, 0, 3)]
    for i in range(3): m.tube([(-3 if i % 2 else 0, 2*i+.1, -.5), (0 if i % 2 else 3, 2*i+2, -.5)], .025, STEEL, 4)
    swing(m, "net", (1.5, 6, .55), (1, 0, 0), lambda m: m.box(2.8, 1.85, .02, "#3E8F6A", 1.5, 4.1, .55), 3, 1); m.box(.5, .35, .4, RED, -1.5, 2.07, 0, .02); return m
def crane():
    m = S("crane", "Kule vinç", 3200); c = "#F0B323"; m.box(3, .8, 3, CONCD, 0, 0, 0, .05); H = 24
    for a in (-.6, .6):
        for b in (-.6, .6): m.box(.14, H, .14, c, a, .7, b)
    for i in range(14): y = .8+i*1.7; [m.tube(p, .04, c, 4) for p in ([(-.6, y, .6), (.6, y+1.7, .6)], [(.6, y, -.6), (-.6, y+1.7, -.6)], [(.6, y, .6), (.6, y+1.7, -.6)], [(-.6, y, -.6), (-.6, y+1.7, .6)])]
    T = H+.7; m.box(1.6, .4, 1.6, DARK, 0, T, 0)
    def jib(m):
        m.box(1.1, 1.5, 1.1, WHITE, 1.0, T+.5, .9, .05); m.box(1.0, .8, .04, GLASSB, 1.0, T+1.0, 1.46); m.tube([(-.5, T+.4, 0), (0, T+5, 0), (.5, T+.4, 0)], .1, c, 5)
        for z, y in ((-.5, 1.4), (.5, 1.4), (0, 2.4)): m.box(24, .12, .12, c, 5.5, T+y, z)
        for i in range(18): x = -6+i*1.33; m.tube([(x, T+1.45, .5), (x+.66, T+2.45, 0), (x+1.33, T+1.45, .5)], .035, c, 4); m.tube([(x, T+1.45, -.5), (x+.66, T+2.45, 0)], .035, c, 4)
        m.box(2.4, 1.6, 1.2, CONC, -5.2, T+.2, 0, .04); [m.tube([(0, T+5, 0), (x, T+2.4, 0)], .03, DARK, 4) for x in (-5, 6, 14)]; m.box(.8, .3, .9, DARK, 10, T+1.1, 0); m.tube([(10, T+1.1, 0), (10, T-7, 0)], .03, DARK, 4); m.box(.3, .5, .3, RED, 10, T-7.4, 0, .04); m.box(2.6, .14, 1.0, "#A3512F", 10, T-8.6, 0); [m.tube([(10, T-7.4, 0), (10+q, T-8.5, 0)], .02, DARK, 4) for q in (-1.1, 1.1)]
    swing(m, "jib", (0, T, 0), (0, 1, 0), jib, 18, .12); return m
def road_elevated():
    m = S("road_elevated", "Yükseltilmiş yol parçası", 1200, "solid"); L = 16; m.box(L, .35, 9, "#4A4E54", 0, 7.0, 0); m.prism([(-4.6, 7.0), (4.6, 7.0), (2.6, 6.1), (-2.6, 6.1)], L, CONC, "x", -L/2); [m.box(L, .95, .3, CONC, 0, 7.0, s*4.5, .05) for s in (-1, 1)]; [m.box(L, .08, .08, STEEL, 0, 8.25, s*4.5) or [m.box(.08, .35, .08, STEEL, -7+2*i, 7.9, s*4.5) for i in range(8)] for s in (-1, 1)]; [m.box(1.6, .02, .14, WHITE, -6+3.2*i, 7.35, 0) for i in range(5)]
    m.box(1.8, 5.2, 2.2, CONC, 0, 0, 0, .12); m.prism([(-1.1, 5.0), (1.1, 5.0), (3.4, 6.15), (-3.4, 6.15)], 1.8, shade(CONC, .94), "x", -.9); m.box(2.6, .35, 3.0, CONCD, 0, 0, 0, .06); return m
def metro_track():
    m = S("metro_track", "Metro viyadüğü", 1800, "solid"); L = 14; c = "#4D6B66"
    for z in (-2.2, 2.2): m.box(L, .9, .4, c, 0, 5.6, z); m.box(L, .12, .7, shade(c, .85), 0, 5.5, z); m.box(L, .12, .7, shade(c, .85), 0, 6.45, z); [m.box(.1, .8, .5, shade(c, .85), -6.5+1.3*i, 5.62, z) for i in range(11)]
    [m.box(.3, .18, 5.2, "#6B5240", -6.7+.75*i, 6.57, 0) for i in range(19)]; [m.box(L, .16, .1, STEEL, 0, 6.75, z) for z in (-1.7, -.45, .45, 1.7)]; railing(m, -7, 7, 6.6, 2.7, .9, c, 14); railing(m, -7, 7, 6.6, -2.7, .9, c, 14)
    for z in (-2.2, 2.2): m.box(.7, 5.5, .6, c, 0, 0, z); m.box(1.2, .4, 1.2, CONCD, 0, 0, z, .04); [m.tube([(0, 4.2, z), (s*1.8, 5.55, z)], .12, c, 4) for s in (-1, 1)]
    m.box(.6, .7, 5.0, c, 0, 4.85, 0); m.tube([(0, 3.4, -2.2), (0, 4.9, 0), (0, 3.4, 2.2)], .1, c, 4); return m
def metro_train():
    m = S("metro_train", "Metro vagonu", 1800, "solid"); L = 13; c = "#C9CFD4"; P = [(-1.3, .55), (1.3, .55), (1.38, 1.4), (1.34, 2.7), (.95, 3.3), (-.95, 3.3), (-1.34, 2.7), (-1.38, 1.4)]; m.prism(P, L, c, "x", -L/2, .08)
    for s in (0, 180):
        with m.at(ry=s): m.box(L-.1, .28, .04, ORANGE, 0, 1.12, 1.37); [m.box(1.5, .85, .05, "#22303B", x, 1.65, 1.36) for x in (-5.4, -1.9, 1.6)]; [m.box(1.15, 1.95, .05, "#AEB6BC", x, .7, 1.37) or m.box(.42, .9, .02, "#22303B", x-.27, 1.6, 1.40) or m.box(.42, .9, .02, "#22303B", x+.27, 1.6, 1.40) for x in (-3.65, -.15, 3.4)]
    for s in (-1, 1): m.box(.05, 1.0, 2.1, "#22303B", s*(L/2+.0), 1.7, 0); m.box(.06, .3, 2.2, ORANGE, s*(L/2), 1.1, 0); [m.cyl(.13, .05, "#FFF3CF", s*(L/2)+(0 if s > 0 else -.05), .85, z, 8, axis="x") for z in (-.8, .8)]
    [m.box(2.6, .4, 2.0, "#33383E", x, .15, 0, .05) for x in (-4.2, 4.2)]; [m.cyl(.36, .12, DARK, x+q, .36, z, 10, axis="z") for x in (-4.2, 4.2) for q in (-.8, .8) for z in (-.95, .83)]; [m.box(1.8, .25, 1.2, STEEL, x, 3.3, 0, .04) for x in (-3.5, 0, 3.5)]; return m
def footbridge():
    m = S("footbridge", "Yaya üst geçidi", 3000, "solid"); w = 20; c = "#3F6F8C"; m.box(w, .3, 2.6, CONC, 0, 5.6, 0)
    for z in (-1.3, 1.3):
        for y in (5.75, 7.6): m.box(w, .14, .14, c, 0, y, z)
        for i in range(11): x = -w/2+w*i/10; m.box(.1, 1.9, .1, c, x, 5.75, z); i < 10 and m.tube([(x, 5.8 if i % 2 else 7.6, z), (x+w/10, 7.6 if i % 2 else 5.8, z)], .045, c, 4)
    m.box(w, .1, 2.9, "#8FB4C6", 0, 7.75, 0)
    for s in (-1, 1):
        m.box(.7, 5.6, 1.6, CONC, s*(w/2-.4), 0, 0, .08); n = 14; [m.box(2.2, .16, .42, CONC, s*(w/2+.75), 5.6*(1-(i+1)/n), 1.0+.40*i) for i in range(n)]; [m.tube([(s*(w/2+.75)+q, 6.6, 1.0), (s*(w/2+.75)+q, 1.2, 6.4)], .04, c, 5) for q in (-1.05, 1.05)]; [m.tube([(s*(w/2+.75)+q, 5.4, .9), (s*(w/2+.75)+q, .1, 6.4)], .1, c, 4) for q in (-1.05, 1.05)]; m.box(2.4, .3, 1.8, CONC, s*(w/2+.75), 5.6, 0)
    return m
def subway():
    m = S("subway", "Metro girişi", 2400, "break"); c = "#2F5D50"; m.box(3.2, .2, 5, CONC, 0, 0, 0, .03); m.box(2.2, .02, 4.0, "#1A1D20", 0, .2, .2); [m.box(2.2, .10, .36, shade(CONC, .9-.08*i), 0, .21-.005*i, 2.0-.42*i) for i in range(6)]
    for x in (-1.35, 1.35): m.box(.22, .7, 4.4, CONC, x, .2, 0, .03); [m.box(.05, .7, .05, c, x, .9, -2.1+.35*i) for i in range(13)]; m.box(.07, .07, 4.4, c, x, 1.6, 0)
    m.box(2.9, 1.4, .22, CONC, 0, .2, -2.2, .03); [m.cyl(.06, 3.0, c, x, .2, 2.1, 8) for x in (-1.35, 1.35)]; m.box(3.0, .55, .16, c, 0, 2.7, 2.1, .03); m.cyl(.26, .2, "#F2B91E", -1.0, 2.97, 2.12, 12, axis="z"); [m.box(.2, .22, .03, WHITE, -.4+.34*i, 2.87, 2.19) for i in range(5)]; [m.blob(.17, "#BFE3A8", x, 3.35, 2.1, 0, 1) for x in (-1.35, 1.35)]; return m
def roof_dish(): m = S("roof_dish", "Çatı uydu antenleri", 600); dish(m, -.5, 0, 0, .55, 30); dish(m, .6, 0, .2, .42, -20); return m
def roof_solar(): m = S("roof_solar", "Güneş panelleri", 700, "break"); solar(m, 0, 0, .7, 3); solar(m, 0, 0, -.8, 3); return m
def roof_ac(): m = S("roof_ac", "Klima üniteleri", 900); acunit(m, -.75, 0, 0, 1.1); acunit(m, .75, 0, 0, 1.1); m.tube([(-1.4, .5, -.4), (-1.4, .5, -.9), (1.5, .5, -.9), (1.5, 0, -.9)], .08, STEEL, 6); return m
def roof_tank(): m = S("roof_tank", "Ahşap su deposu", 1800, "burst"); watertank(m, 0, 0, 0); return m
def roof_vents(): m = S("roof_vents", "Havalandırma bacaları", 900); vent(m, -.7, 0, 0, 1.2, .2); vent(m, 0, 0, -.3, .8, .16); m.box(.9, .7, .9, "#C9CBC8", .9, 0, 0, .05); m.lathe([(0, .3), (.2, .3), (.3, .42), (.6, .46), (.8, .25)], "#A9B0B5", .9, .7, 0, 10); return m
def roof_skylight(): m = S("roof_skylight", "Çatı feneri", 300, "break"); skylight(m, 0, 0, 0, 3, 2, .9); return m
def kerbside():
    m = S("kerbside", "Kaldırım parçası", 900, "solid"); R = m.rnd; m.box(8, .16, 3, "#9FA09C"); m.box(8, .2, .22, "#D6D3CA", 0, 0, 1.55, .03); [m.box(.96, .03, .96, shade("#C3C0B8", R.uniform(.93, 1.05)), -3.5+i, .16, -1.0+j, .0) for i in range(8) for j in range(3) if not (i == 6 and j == 2)]; m.cyl(.36, .035, "#5A6067", 2.5, .16, 1.0, 12); return m
def crosswalk(): m = S("crosswalk", "Yaya geçidi", 200, "solid"); [m.box(.55, .02, 3.2, WHITE, -6.05+1.1*i, 0, 0) for i in range(12)]; return m
ALL = [lamp_classic, lamp_twin, lamp_modern, signal_arm, signal_post, sign_stop, sign_noentry, sign_speed, sign_yield, sign_oneway, sign_parking, sign_crossing, sign_works, sign_streets, sign_gantry, bench, bench_stone, bin_street, bins_recycle, hydrant, mailbox, newsstand, kiosk, busstop, phonebox, bollards, bollards_chain, parkmeter, bikerack, planter_tree, planter_flowers, fence_iron, gate_pillar, wall_brick, flags, fountain, sculpture, clockpost, billboard, billboard_low, screen, cafe_set, cafe_row, foodcart, dumpster, crates, pallets, utilbox, bags, pole_transformer, gascage, cabledrum, pipes, scaffold, crane, road_elevated, metro_track, metro_train, footbridge, subway, roof_dish, roof_solar, roof_ac, roof_tank, roof_vents, roof_skylight, kerbside, crosswalk]
