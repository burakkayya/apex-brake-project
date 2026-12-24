"""Liman binaları: ambarlar, gümrük, kontrol kulesi, silolar, soğuk hava deposu, tersane hangarı … Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from liman import *
B = lambda k, t, lim=7500, tough="solid": M(k, t, "bina", tough, lim)
KREM, MAVI, KIRM, YESIL_ = "#EFE6D2", "#2F78A8", "#C8452E", "#2F8F6B"
def kapi(m, x, w, h, c="#D9DDE0", y=0, z=0, n=8): m.box(w+.3, h+.2, .10, "#3A424A", x, y, z); m.box(w, h, .10, c, x, y, z+.03); [m.box(w, .05, .04, shade(c, .8), x, y+h*(i+1)/n, z+.08) for i in range(n-1)]
def pen(m, x, y, w=1.3, h=1.1, cer=WHITE, z=0): m.box(w+.16, h+.16, .08, cer, x, y-.08, z); m.box(w, h, .06, "#3F7C96", x, y, z+.03); m.box(.05, h, .03, cer, x, y, z+.065)
def testere(m, w, d, y, n, h, col, cam="#8FC3D6", x=0, z=0):
    """Testere dişi çatı."""
    e = w/n; [m.prism([(x-w/2+e*i, y), (x-w/2+e*(i+1), y), (x-w/2+e*(i+1), y+h)], d, col, "z", z-d/2) or m.box(.06, h*.7, d-.8, cam, x-w/2+e*(i+1)+.03, y+.2, z) for i in range(n)]
def ambar_tugla():
    m = B("ambar_tugla", "Tuğla rıhtım ambarı", 8000); W, D_, H = 18, 10, 6.4; T = "#A8533A"; m.box(W+.5, .5, D_+.6, BETON); m.box(W, H, D_, T, 0, .3, 0)
    for i in range(3):
        x = -6+6*i; m.prism([(x-3, H+.3), (x+3, H+.3), (x, H+3.1)], D_, T, "z", -D_/2); [m.prism([(x, H+3.1), (x, H+3.36), (x+q*3.0, H+.36), (x+q*3.0, H+.10)], D_+.8, "#56616B", "z", -D_/2-.4) for q in (-1, 1)]
        with m.at(x, 0, D_/2): kapi(m, 0, 3.0, 3.4, [MAVI, YESIL_, KIRM][i], .5); m.box(3.5, .3, .16, KREM, 0, 4.1, .06); m.lathe([(0, .62), (.08, .62)], KREM, 0, 7.4, 0, 12, "z", capcol="#3F7C96"); [pen(m, q, 4.9, .9, 1.1, KREM) for q in (-1.7, 1.7)]; [m.box(.4, 6.2, .12, "#8E4430", q, .5, .03) for q in (-2.9,)]; m.box(.16, .16, 1.6, INK, 0, 8.5, .7); m.tube([(0, 8.5, 1.4), (0, 6.9, 1.4)], .03, INK, 4); m.box(.3, .3, .2, SARI, 0, 6.6, 1.4)
    [m.box(3.4, .9, 1.4, BETON, x, 0, D_/2+.9) for x in (-6, 0, 6)]; return m
def gumruk():
    """Kuleli gümrük binası."""
    m = B("gumruk", "Gümrük binası", 9000); m.box(16.6, .8, 10, BETON); m.box(16, 7.4, 9, KREM, 0, .8, -.2); cornice(m, 16, 9, 8.2, KREM, z=-.2); m.box(15.4, 1.4, 8.4, "#3E6F64", 0, 8.6, -.2, .3)
    with m.at(0, .8, 4.3): [pen(m, x, y, 1.2, 1.8) for x in (-6.4, -4.2, 4.2, 6.4) for y in (.9, 4.4)]; door(m, 0, 2.0, 3.0, MAVI); [m.cyl(.24, 5.6, WHITE, x, 0, .9, 9) for x in (-2.4, -.9, .9, 2.4)]; m.box(6.0, .5, 1.6, WHITE, 0, 5.6, .7, .05); m.prism([(-3.1, 6.1), (3.1, 6.1), (0, 7.5)], 1.6, KREM, "z", -.1)
    m.box(4, 6, 4, KREM, 0, 9.4, -.4); [m.lathe([(0, 1.25), (.08, 1.25)], WHITE, 0, 13.2, 1.6, 16, "z", capcol="#F6F4EE")]; m.box(.12, .9, .05, INK, 0, 13.2, 1.7); m.box(.6, .12, .05, INK, .25, 13.15, 1.7); cornice(m, 4, 4, 15.4, WHITE, z=-.4); m.lathe([(16.1, 2.2), (17.4, 1.7), (18.4, .3)], "#3E6F64", 0, 0, -.4, 8); flagpole(m, 0, 18.2, -.4, 2.6, SARI, 1.3, .8); [m.box(5, .27*(3-i), .5, BETON2, 0, 0, 5.1+.45*i) for i in range(3)]; return m
def kontrol():
    m = B("kontrol_kulesi", "Liman kontrol kulesi", 5200, "topple"); m.box(9, 3.4, 7, KREM, 0, 0, -.4); m.box(9.4, .3, 7.4, MAVI, 0, 3.4, -.4, .05); m.lathe([(0, 2.0), (17, 1.5)], "#E9ECEE", 0, 0, -.6, 12); [m.lathe([(y, 2.02-.03*y), (y+1.3, 1.98-.03*y)], KIRM, 0, 0, -.6, 12) for y in (6, 11)]; m.lathe([(16, 1.7), (18, 3.6), (18.4, 3.7), (20.8, 4.1), (21.1, 4.4), (21.7, 4.2), (22.2, 1.2)], ["#E9ECEE", MAVI, "#2E5568", WHITE, MAVI, "#E9ECEE"], 0, 0, -.6, 12)
    m.tube([(4.3*math.cos(a), 18.9, -.6+4.3*math.sin(a)) for a in [2*math.pi*i/12 for i in range(12)]], .05, SARI, 4, closed=True); m.cyl(.12, 3.2, CELIK, 0, 22.1, -.6, 6); spin(m, "radar", (0, 24.4, -.6), (0, 1, 0), .35, lambda m: m.box(3.4, .5, .18, WHITE, 0, 24.3, -.6)); dish(m, 1.6, 22.0, -.2, .7)
    with m.at(z=3.1): door(m, 0, 1.4, 2.4, MAVI); [pen(m, x, 1.0, 1.5, 1.3) for x in (-3.0, 3.0)]
    return m
def silolar():
    m = B("silolar", "Tahıl siloları", 8000, "topple")
    for i in range(4):
        x = -7.2+4.8*i; m.lathe([(0, 2.3), (14, 2.3), (15.6, .5), (16, .5)], [KREM, "#D9CDB4", "#D9CDB4"], x, 0, -1, 16); [m.lathe([(y, 2.36), (y+.22, 2.36)], BETON2, x, 0, -1, 16) for y in (3.4, 6.8, 10.2)]; m.box(.5, 13.4, .12, [KIRM, MAVI][i % 2], x, .3, 1.32)
    m.box(20, 1.9, 2.0, "#56616B", 0, 15.6, -1, .1); [m.box(1.0, .9, .06, "#8FC3D6", -8.4+2.4*i, 16.1, .02) for i in range(8)]; m.box(3.2, 19, 3.6, KREM, 11.2, 0, -1); [m.box(1.2, .9, .08, "#3F7C96", 11.2, 2.4+3.4*k, .82) for k in range(5)]; m.prism([(-9.4, 18.6), (-9.4, 19.2), (-19.4+9.4, 19.2)], .1, KREM, "z", 0) if 0 else None; beam(m, (9.6, 12, .6), (4, 3.2, 4.6), .9, SARI); m.box(7, 3, 2.4, BETON, -4, 0, 2.6); kapi(m, -4, 3.4, 2.5, MAVI, 0, 3.8); return m
def soguk_depo():
    m = B("soguk_depo", "Soğuk hava deposu", 6500); oluk(m, 18, 6.6, 10, "#DCE6EC", 0, .5, -.3, .9); m.box(18.4, .5, 10.6, BETON, 0, 0, -.2); m.box(18.3, 1.0, 10.3, "#2C86B8", 0, 6.4, -.3, .05)
    with m.at(z=4.7): [(kapi(m, x, 2.6, 2.9, "#F2F5F7", 1.1), m.box(3.2, .3, .7, INK, x, 4.0, .3), m.box(.34, 3.0, .6, INK, x-1.5, 1.0, .25), m.box(.34, 3.0, .6, INK, x+1.5, 1.0, .25), m.box(2.6, 1.0, .5, BETON2, x, 0, .3), [m.box(.3, .5, .2, SARI, x+q*1.1, .4, .62) for q in (-1, 1)]) for x in (-6.4, -2.2, 2.0)]; door(m, 6.4, 1.3, 2.3, "#2C86B8", y=.5)
    [m.prism([(6.2+q*math.cos(a)*.9-.1, 5.0+q*0+math.sin(a)*.9) for q in (1,)], .1, WHITE, "z", 0) for a in ()]; [m.tube([(6.4-.9*math.cos(a), 5.0-.9*math.sin(a), 4.82), (6.4+.9*math.cos(a), 5.0+.9*math.sin(a), 4.82)], .07, "#2C86B8", 4) for a in (0, math.pi/3, 2*math.pi/3)]; [m.box(2.4, 1.3, 2.0, "#B9C2C9", x, 7.4, -1.6, .08) or m.lathe([(8.7, .7), (8.9, .7)], INK, x, 0, -1.6, 10) for x in (-5, -1, 3)]; return m
def tersane():
    """Vinçli tersane hangarı, kızakta tekne."""
    m = B("tersane", "Tersane hangarı", 8000); W, D_, H = 14, 9, 8; oluk(m, W, H, D_, "#3E7F9A", 0, 0, -1.4, 1.0); m.prism([(-W/2-.5, H), (W/2+.5, H), (W/2+.2, H+.4), (0, H+3), (-W/2-.2, H+.4)], D_+.8, "#E9ECEE", "z", -D_/2-1.8)
    with m.at(z=D_/2-1.4): m.box(9.6, 6.8, .10, "#1F2B32", 0, 0, .06); [m.box(.3, 7.0, .3, SARI, s*4.9, 0, .1) for s in (-1, 1)]; serit(m, 10.1, .6, 0, 6.8, .2, n=12); m.lathe([(0, .9), (.1, .9)], WHITE, 0, 9.0, .30, 14, "z", capcol="#3F7C96")
    tekne(m, 9.4, 3.0, 2.0, KIRM, IS, WHITE, 3.4, .9, 0, .8); m.box(1.7, 1.4, 2.0, WHITE, 0, 2.7, 2.0, .06); [m.prism([(-1.7, 0), (1.7, 0), (.7, 1.0), (-.7, 1.0)], .4, IS2, "z", z) for z in (1.0, 4.6)]; [m.box(.16, .2, 11, CELIK, s*1.2, .0, 4.6) for s in (-1, 1)]; [isci(m, x, z, 0, r, a) for x, z, r, a in ((-3.2, 5.0, 60, 1), (3.0, 6.2, -80, 0))]; return m
def liman_ofisi():
    """Üst üste konteynerlerden kurulmuş ofis."""
    m = B("konteyner_ofis", "Konteyner ofis", 6500); 
    for x, y, z, c in ((-3.1, 0, 0, KIRM), (3.1, 0, 0, MAVI), (0, 2.6, 0, SARI), (0, 5.2, -.0, "#E3E6E8")): konteyner(m, x, y, z, 6.0, c, 0, kapi=False)
    with m.at(z=1.2): door(m, -4.6, 1.1, 2.1, WHITE); pen(m, -2.2, .8, 1.8, 1.2); pen(m, 3.1, .8, 3.6, 1.2); pen(m, 0, 3.4, 3.8, 1.2); pen(m, -.8, 6.0, 2.0, 1.2)
    [m.box(1.0, .08, .3, CELIK, 3.0+.32*i, 2.6-.30*i, 1.75) for i in range(9)]; railing(m, -2.9, 2.9, 5.2, 1.28, .9, SARI, 8, .03); m.box(6.2, .12, 1.0, CELIK, 0, 5.12, .8) if 0 else None; acunit(m, 2.2, 7.8, 0); dish(m, -2.2, 7.8, 0, .6); flagpole(m, 2.7, 7.8, .6, 2.4, OR, 1.2, .7); return m
def yolcu_terminali():
    m = B("feribot_iskelesi", "Feribot terminali", 7000); m.box(18, .4, 10, BETON); m.box(16, 4, 7, "#5F9DB8", 0, .4, -1); [m.box(.22, 4, .16, WHITE, -8+2*i, .4, 2.55) for i in range(9)]; [m.box(16, .14, .16, WHITE, 0, y, 2.55) for y in (1.6, 3.0)]
    n = 10; [m.prism([(-9.4+18.8*i/n, 4.4+1.9*abs(math.sin(math.pi*2*i/n))), (-9.4+18.8*(i+1)/n, 4.4+1.9*abs(math.sin(math.pi*2*(i+1)/n))), (-9.4+18.8*(i+1)/n, 4.7+1.9*abs(math.sin(math.pi*2*(i+1)/n))), (-9.4+18.8*i/n, 4.7+1.9*abs(math.sin(math.pi*2*i/n)))], 11, WHITE, "z", -5.6) for i in range(n)]; [m.tube([(x, .4, 4.4), (x, 4.5, 4.4)], .12, WHITE, 6) for x in (-9, -0.0, 9)]; [m.box(2.2, .45, .6, OR, x, .4, 3.9, .04) for x in (-5, 5)]; person(m, -5, 3.9, .85); m.lathe([(0, 1.0), (.1, 1.0)], MAVI, 0, 7.6, 5.0, 14, "z") if 0 else None; return m
def buz_fabrika():
    m = B("balik_hali", "Balık hali", 7000, "break"); m.box(17, .7, 9.6, BETON); [m.box(.34, 4.4, .34, WHITE, x, .7, z) for x in (-8, -4, 0, 4, 8) for z in (-4, 4)]; testere(m, 17.4, 9.6, 5.1, 5, 1.9, "#2C86B8"); m.box(17, 4, .2, KREM, 0, .7, -4.3)
    for i, x in enumerate((-6, -2, 2, 6)): m.box(3.0, .8, 1.4, WHITE, x, .7, 1.6); m.box(2.9, .10, 1.3, "#CFE6F0", x, 1.5, 1.6); [m.prism([(x-1.2+.5*k+q*.17, 1.62+w) for q, w in ((-1, .06), (0, .12), (1, .03), (1.5, .11), (1.5, -.03), (1, .0), (0, -.03))], .10, ["#8FA7B2", "#E0785A", "#5F7F92"][(k+i) % 3], "z", 1.4+.25*(k % 2)) for k in range(5)]; isci(m, x, .2, .7, 0, i % 3, WHITE)
    [yuk(m, x, .7, 3.6, .8, .5, .6, c) for x, c in ((-7, MAVI), (-3.8, OR), (4, MAVI))]; return m
def trafo_bina():
    m = B("pompa_istasyonu", "Pompa istasyonu", 6000); m.box(8, 4.4, 6, "#B8583C", -2.6, 0, -.4); m.box(8.5, .5, 6.5, BETON, -2.6, 4.4, -.4, .05)
    with m.at(z=2.6): kapi(m, -4.2, 2.6, 3.0, YESIL_); [pen(m, x, 1.6, 1.0, 1.7) for x in (-1.4, .4)]
    for z in (-1.6, .8): m.tube([(1.6, 1.4, z), (3.6, 1.4, z), (3.6, .4, z), (6.6, .4, z)], .42, YESIL_, 9); [m.lathe([(-.09, .58), (.09, .58)], CELIK, x, 1.4 if x < 3 else .4+.18, z, 10, "x") if x < 3 else None for x in (2.4,)]; m.cyl(.08, .8, CELIK, 2.9, 1.7, z, 6); m.tube([(2.9+.4*math.cos(a), 2.5, z+.4*math.sin(a)) for a in [2*math.pi*i/10 for i in range(10)]], .05, KIRM, 4, closed=True)
    m.lathe([(0, 2.0), (6, 2.0), (6.7, .3)], ["#DCE6EC", "#C2CDD4"], 7.6, 0, -.6, 16); m.lathe([(2.6, 2.05), (3.4, 2.05)], YESIL_, 7.6, 0, -.6, 16); return m
def yakit_tank():
    m = B("yakit_tanklari", "Dev yakıt tankları", 6500, "topple"); m.box(20, .4, 11, BETON2)
    for x, r, h, c in ((-5.4, 4.2, 7.6, "#EDEFEF"), (4.4, 3.6, 6.4, "#EDEFEF")): m.lathe([(.4, r), (h, r), (h+.7, r*.5), (h+.9, .2)], [c, "#D5DADC", "#D5DADC"], x, 0, -.4, 22); [m.lathe([(y, r+.05), (y+.16, r+.05)], CELIK, x, 0, -.4, 22) for y in (h*.33, h*.66)]; m.lathe([(h*.70, r+.03), (h*.86, r+.03)], OR, x, 0, -.4, 22); [m.X.append(m.X[-1] @ m.at(x+math.cos(a)*(r+.4), .6+h*.055*i, -.4+math.sin(a)*(r+.4), ry=-math.degrees(a)).a) or m.box(.8, .08, .4, CELIK) or m.X.pop() for i, a in enumerate([.5+.13*i for i in range(17)])]; m.tube([(x+math.cos(a)*(r-.1), h+.75, -.4+math.sin(a)*(r-.1)) for a in [2*math.pi*i/16 for i in range(16)]], .04, SARI, 4, closed=True)
    m.box(20.4, 1.1, .3, "#C2BFB4", 0, 0, 5.4); serit(m, 20, .5, 0, .3, 5.57, n=26); m.tube([(-1.2, 1.0, 3.4), (1.0, 1.0, 3.4), (1.0, 1.0, 1.4)], .22, OR, 7); return m
def isci_yurdu():
    m = B("denizci_oteli", "Denizci oteli", 7500); W, H = 11, 11.4; m.box(W, H, 8, "#C8745A"); m.box(W+.3, .5, 8.4, KREM, 0, 3.5, 0, .04); cornice(m, W, 8, H, KREM); parapet(m, W, 8, H+.5, KREM, .7)
    with m.at(z=4): m.box(7.6, 2.4, .10, "#2E5568", -1.2, .5, .02); m.box(.16, 2.4, .1, WHITE, -1.2, .5, .06); awning(m, -1.2, 3.3, 7.8, 1.3, .7, MAVI, WHITE, 10); door(m, 4.0, 1.3, 2.4, MAVI); [pen(m, x, y, 1.1, 1.6, KREM) for x in (-4, -1.4, 1.4, 4) for y in (4.8, 8.2)]; m.tube([(.5, 7.5, .3), (.5, 9.0, .3)], .07, INK, 5) if 0 else None
    m.box(.2, 4.6, 1.4, MAVI, W/2+.7, 5, 3.0, .05); m.box(.6, .1, .1, INK, W/2+.3, 9.2, 3.0); [m.blob(.10, "#FFE08A", W/2+.84, 5.4+.55*i, 3.0, 0, 0) for i in range(8)]; watertank(m, -2.6, H+.5, -1.2); return m
def tribun_konteyner():
    """Konteynerlerin üstünde tribün."""
    m = B("tribun_liman", "Konteyner tribün", 11000, "break"); [konteyner(m, x, 0, z, 6.0, c, 0, kapi=False) for x, z, c in ((-3.1, -1.4, KIRM), (3.1, -1.4, MAVI), (-3.1, 1.1, SARI), (3.1, 1.1, OR))]; 
    with m.at(y=2.6): rows(m, 12, 5, .3, 1.4, .48, .8, OR, base=BETON, seat2=MAVI)
    railing(m, -6, 6, 2.6, 2.3, .9, SARI, 12, .03); [m.tube([(x, 2.6, -2.5), (x, 8.6, -2.2)], .12, INK, 6) for x in (-6, -2, 2, 6)]; m.prism([(-3.0, 8.6), (2.6, 7.6), (2.6, 7.8), (-3.0, 8.85)], 13, "#2F78A8", "x", -6.5); chev(m, 11.6, .8, 0, .9, 2.36, WHITE, 11, .03); return m
def ambar_kavisli():
    m = B("kavisli_ambar", "Kavisli sac ambar", 6500); n = 9; W, H, L = 13, 7.4, 12; P = [(W/2*math.cos(a), H*math.sin(a)) for a in [math.pi*i/n for i in range(n+1)]]; [m.prism(P, 1.35, "#C2CDD4" if i % 2 else "#AEBAC2", "z", -L/2-.6+1.36*i) for i in range(8)]; m.prism([(x*1.03, y*1.03) for x, y in P], .4, MAVI, "z", L/2-1.7)
    with m.at(z=L/2-1.3): m.box(5.4, 4.6, .12, "#26323A", 0, 0, .05); [m.box(1.3, 4.6, .2, SARI, s*3.35, 0, .10) for s in (-1, 1)]; serit(m, 5.6, .4, 0, 4.6, .14, n=9); m.lathe([(0, .6), (.06, .6)], WHITE, 0, 5.9, .02, 12, "z", capcol="#3F7C96")
    yuk(m, -1.2, 0, 5.6); yuk(m, .2, 0, 5.4, 1.2, 1.1, 1.0, "#B08350"); return m
def geri_donusum():
    m = B("hurda_deposu", "Hurda metal deposu", 5200, "break"); R = m.rnd; [m.box(.4, 3.4, 9, BETON, s*7, 0, -.4) for s in (-1, 1)]; m.box(14.4, 3.4, .4, BETON, 0, 0, -4.8); [m.blob(r, [PAS, "#7A4A36", "#8E5A3E"], x, .2, z, .28, 1, (1.2, h, 1), flat=0) for x, z, r, h in ((-3, -1.6, 3.4, 1.0), (2.8, -2, 3.2, .85), (0, .6, 2.4, .6))]
    for _ in range(34): x, z = R.uniform(-5, 5), R.uniform(-3.6, 1.6); y = max(.2, 3.0-abs(x-(-3 if x < 0 else 2.8))*.8-abs(z+1.7)*.6); m.X.append(m.X[-1] @ m.at(x, y, z, R.uniform(-50, 50), R.uniform(0, 360), R.uniform(-50, 50)).a); m.box(R.uniform(.5, 1.8), R.uniform(.1, .5), R.uniform(.3, .9), R.choice([PAS, CELIK, "#5F6E7A", MAVI, KIRM, SARI])); m.X.pop()
    kafes(m, 5.4, 3.0, 7, 1.0); m.tube([(5.4, 7, 3.0), (0, 8.6, -.6)], .20, SARI, 6); m.tube([(0, 8.6, -.6), (0, 6.0, -.6)], .04, INK, 4); m.lathe([(5.4, .9), (6.0, .9)], INK, 0, 0, -.6, 12); return m
ALL = [ambar_tugla, gumruk, kontrol, silolar, soguk_depo, tersane, liman_ofisi, yolcu_terminali, buz_fabrika, trafo_bina, yakit_tank, isci_yurdu, tribun_konteyner, ambar_kavisli, lambda: yere(geri_donusum())]
