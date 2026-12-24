"""Orman binaları: tomruk evler, bıçkıhane, su değirmeni, yangın gözetleme kulesi, ağaç ev … Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from kis import warm, stones, face
B = lambda k, t, lim=7000, tough="solid": M(k, t, "bina", tough, lim)
YCATI, KCATI, ACATI, TAS = "#4F6B3A", "#A5482E", "#4A3A30", "#8D9299"
def bacali(m, x, z, h, w=1.0): m.box(w, h, w, TAS, x, 0, z, .05); m.box(w+.2, .18, w+.2, "#6D7278", x, h, z); m.cyl(.16, .4, "#A3512F", x, h+.18, z, 7)
def veranda(m, W, d, z, h=2.5, y=.35, col="#9A6A3C", n=4, cati_=YCATI):
    m.box(W, y, d, col, 0, 0, z+d/2); [m.box(.18, h, .18, KUTUK, -W/2+.15+(W-.3)*i/(n-1), y, z+d-.15) for i in range(n)]; m.prism([(z-.1, h+y+.55), (z+d+.35, h+y-.05), (z+d+.35, h+y+.10), (z-.1, h+y+.72)], W+.4, cati_, "x", -(W+.4)/2); [railing(m, a, b, y, z+d-.15, .9, KUTUK, 6, .035) for a, b in ((-W/2+.15, -.9), (.9, W/2-.15))]; [m.box(1.6, y*k, .4, "#8A5E36", 0, 0, z+d+.2+.35*(1-i)) for i, k in ((0, .35), (1, .7))]
def orman_evi():
    m = B("orman_evi", "Tomruk ev", 8000); kutukev(m, 7.6, 6, .35, 3.0, .18); m.box(8, .4, 6.4, TAS); cati(m, 7.6, 6, 3.35, 2.4, YCATI, "#A87646", .7, .6); veranda(m, 7.4, 1.9, 3.1)
    with m.at(z=3.2): door(m, 0, 1.1, 2.1, "#2F5D50", y=.35); [warm(m, x, 1.15, 1.1, 1.1, shut="#A5322B") for x in (-2.4, 2.4)]
    for i in (1, 3):
        with face(m, 7.6, 6.2, i): [warm(m, x, 1.2, 1.0, 1.1, .12) for x in (-1.5, 1.5)]
    bacali(m, 2.4, -1.2, 6.6); ist(m, 2.0, .16, 3, 5, -5.0, 1.0, "z"); return m
def uc_ev():
    """Yere kadar inen çatılı üçgen ev."""
    m = B("ucgen_ev", "Üçgen orman evi", 4000); W, L, H = 7.2, 7.4, 7.4; m.box(W+.4, .3, L+1.6, "#9A6A3C", 0, 0, .6); m.prism([(-W/2+.3, .3), (W/2-.3, .3), (0, H-.3)], L, "#C08F52", "z", -L/2); [m.prism([(0, H), (0, H+.25), (q*(W/2+.35), .35), (q*(W/2+.12), .3)], L+1.2, KCATI, "z", -L/2-.3) for q in (-1, 1)]
    with m.at(z=L/2): m.prism([(-1.7, 3.2), (1.7, 3.2), (0, 6.3)], .10, "#FFD27A", "z", 0); [m.box(.10, 3.0, .16, "#4A2C1C", x, 3.2, .06) for x in (0,)]; m.box(3.6, .14, .18, "#4A2C1C", 0, 3.12, .08); door(m, 0, 1.2, 2.2, "#4A2C1C", y=.3); [warm(m, x, 1.0, .8, 1.3) for x in (-1.5, 1.5)]; balcony(m, 0, 3.0, 4.2, .9, "#8A5E36", "#4A2C1C") if 0 else None
    with m.at(z=L/2+1.3): [railing(m, a, b, .3, 0, .9, "#7A4E2C", 5, .035) for a, b in ((-3.6, -1.0), (1.0, 3.6))]
    bacali(m, -2.2, -1.8, 6.0, .8); return m
def bickihane():
    """Dev testereli bıçkıhane: bant üstünde tomruk, istifte kereste."""
    m = B("bickihane", "Bıçkıhane", 9000); [m.box(.34, 5.2, .34, KUTUK, x, 0, z) for x in (-6, -2, 2, 6) for z in (-3.4, 3.4)]; m.box(12.6, .3, 7.4, "#7E817B", 0, 0, 0)
    with m.at(z=-3.4): tahta(m, 12.2, 5.0, .3)
    with m.at(x=-6.05, ry=-90): tahta(m, 6.8, 5.0, .3)
    cati(m, 13, 7.6, 5.2, 2.0, KCATI, "#9A6A3C", .8, .7, sirt="x"); m.box(9.5, .7, 1.2, "#4A5058", -.5, .3, .6); [m.cyl(.16, 1.2, STEEL, -5.0+.9*i, 1.05, 0, 8, axis="z") for i in range(11)]; tomruk(m, .52, 5.4, -4.8, 1.75, .6); m.box(1.8, 1.8, 1.4, YEL, 1.6, .3, 2.0, .06)
    spin(m, "testere", (1.6, 2.0, .62), (0, 0, 1), 3.0, lambda m: [m.lathe([(-.04, 1.25), (.04, 1.25)], "#C9CED4", 1.6, 2.0, .62, 24, "z"), m.lathe([(-.08, .3), (.08, .3)], RED, 1.6, 2.0, .62, 10, "z")]+[m.box(.16, .16, .07, "#E9ECF0", 1.6+1.28*math.cos(2*math.pi*i/18), 1.92+1.28*math.sin(2*math.pi*i/18), .62) for i in range(18)])
    [m.box(4.2, .14, .5, ["#E0B474", "#D0A060"][(i+k) % 2], 8.8, .1+.17*k, -1.4+.56*i) for k in range(8) for i in range(4)]; m.blob(1.6, ["#E6C48A", "#D8B070"], 4.6, .5, 2.4, .14, 1, (1.2, .6, 1), flat=.3); ist(m, 5, .34, 3, 4, -9.4, 0); return m
def su_degirmeni():
    m = B("su_degirmeni", "Su değirmeni", 9000); m.box(6.6, 2.6, 6, TAS)
    for i in (0, 1, 3):
        with face(m, 6.6, 6, i): stones(m, (6.6, 6)[i % 2], 2.6)
    m.box(6.8, 2.8, 6.2, "#C9A46A", 0, 2.6, 0); [m.box(.18, 2.8, .10, "#5B3A2A", x, 2.6, 3.13) for x in (-3.3, -1.1, 1.1, 3.3)]; m.box(6.9, .18, .12, "#5B3A2A", 0, 2.6, 3.14); cati(m, 6.8, 6.2, 5.4, 2.8, KCATI, "#C9A46A", .6, .6)
    with m.at(z=3.1): door(m, -1.6, 1.2, 2.1, "#2F5D50"); warm(m, 1.4, .8, 1.0, 1.1, .08); [warm(m, x, 3.3, 1.0, 1.2, .05, shut="#2F5D50") for x in (-2.0, 0, 2.0)]; warm(m, 0, 6.0, .9, 1.0, .05)
    m.box(1.8, .5, 8, "#6D7278", 4.9, 0, 0) if 0 else m.prism([(3.5, -4), (6.4, -4), (6.4, 5), (3.5, 5)], .12, "#3E8FA6", "y", 0)
    def cark(m):
        [m.lathe([(x, 2.25), (x+.12, 2.25), (x+.12, 1.95), (x, 1.95), (x, 2.25)], ["#6E4E34"]*4, 0, 2.45, 0, 18, "x") if 0 else m.tube([(x, 2.45+2.2*math.cos(a), 2.2*math.sin(a)) for a in [2*math.pi*i/18 for i in range(18)]], .10, "#6E4E34", 5, closed=True) for x in (3.95, 5.25)]
        for i in range(12): a = 2*math.pi*i/12; c, s = math.cos(a), math.sin(a); m.tube([(4.6, 2.45, 0), (4.6, 2.45+2.1*c, 2.1*s)], .07, "#8A5E36", 4); m.prism([(2.05*s-.05*c, 2.45+2.05*c+.05*s), (2.45*s-.05*c, 2.45+2.45*c+.05*s), (2.45*s+.05*c, 2.45+2.45*c-.05*s), (2.05*s+.05*c, 2.45+2.05*c-.05*s)], 1.3, "#A5733E", "x", 3.95)
        m.cyl(.18, 2.6, DARK, 3.3, 2.45, 0, 8, axis="x")
    spin(m, "cark", (4.6, 2.45, 0), (1, 0, 0), .35, cark); [m.box(.2, 2.45, .2, KUTUK, 5.8, 0, z) for z in (-.4, .4)]; [yosunkaya(m, .5, x, z) for x, z in ((3.6, 4.8), (6.5, 3.2), (6.6, -.6), (6.4, -3.6))]; return m
def yangin_kulesi():
    """Orman yangını gözetleme kulesi."""
    m = B("yangin_kulesi", "Yangın gözetleme kulesi", 5200, "topple"); H = 11; [m.tube([(sx*2.6, 0, sz*2.6), (sx*1.5, H, sz*1.5)], .16, KUTUK, 6) for sx in (-1, 1) for sz in (-1, 1)]
    for i in range(4):
        a, b = 2.6-1.1*i/4, 2.6-1.1*(i+1)/4; y0, y1 = H*i/4, H*(i+1)/4
        for k in range(4):
            with m.at(ry=90*k): m.tube([(-a, y0, a), (b, y1, b)], .07, "#7A5638", 4); m.tube([(a, y0, a), (-b, y1, b)], .07, "#7A5638", 4); m.box(2*b, .16, .16, KUTUK, 0, y1-.1, b)
    m.box(5.2, .22, 5.2, "#8A5E36", 0, H, 0); m.box(3.6, 1.0, 3.6, "#A5322B", 0, H+.22, 0); m.box(3.5, 1.4, 3.5, GLASSB, 0, H+1.2, 0); [m.box(.16, 1.5, .16, WHITE, sx*1.75, H+1.15, sz*1.75) for sx in (-1, 0, 1) for sz in (-1, 0, 1) if sx or sz]; m.lathe([(0, 3.5), (.15, 3.5), (1.5, .12)], [YCATI, shade(YCATI, 1.05)], 0, H+2.6, 0, 4, ph=.5)
    for k in range(4):
        with m.at(ry=90*k): railing(m, -2.5, 2.5, H+.22, 2.5, .95, KUTUK, 8, .035)
    m.tube([(1.0, 0, 2.9), (1.0, H, 1.7)], .05, STEEL, 4); m.tube([(1.5, 0, 2.9), (1.5, H, 1.7)], .05, STEEL, 4); [m.box(.5, .05, .05, STEEL, 1.25, .5+.55*i, 2.86-.06*i) for i in range(19)]; flagpole(m, 0, H+4.0, 0, 1.8, "#E8622A", .9, .5); return m
def agac_ev():
    """Meşenin üstünde ağaç ev."""
    m = B("agac_ev", "Ağaç ev", 6000, "break"); yaprakli(m, 11, 3.4, n=8, g=.55, dal=4, x=-.6, z=-1.2); m.box(5.2, .2, 4.4, "#9A6A3C", 0, 3.7, .4); [m.tube([(sx*2.3, 3.7, .4+sz*1.9), (-.6+sx*.3, 1.6, -1.2+sz*.2+.6)], .10, KUTUK, 5) for sx in (-1, 1) for sz in (-1, 1)]; m.box(3.2, 2.2, 2.6, "#C08F52", .5, 3.9, .3)
    with m.at(.5, 0, 1.62): tahta(m, 3.2, 2.2, 3.9, cols=("#C08F52", "#B5824A", "#CB9A5C")); door(m, -.7, .8, 1.7, "#2F5D50", y=3.9); warm(m, .8, 4.6, .8, .9, .05)
    cati(m, 3.2, 2.6, 6.1, 1.3, KCATI, "#C08F52", .5, .4, x=.5, z=.3); railing(m, -2.5, 2.5, 3.9, 2.5, .9, KUTUK, 9, .035); m.tube([(2.0, 0, 3.4), (2.0, 3.8, 2.6)], .05, KUTUK, 4); m.tube([(1.4, 0, 3.4), (1.4, 3.8, 2.6)], .05, KUTUK, 4); [m.box(.6, .07, .09, "#9A6A3C", 1.7, .4+.45*i, 3.32-.094*i) for i in range(8)]; m.tube([(-1.9, 3.7, 2.2), (-1.9, 1.0, 2.2)], .02, "#D9C08A", 4); m.lathe([(-.09, .42), (.09, .42)], "#24262B", -1.9, .65, 2.2, 12, "z", capcol="#4A5058"); return m
def ahir():
    m = B("ahir", "Kırmızı ahır", 5000); R_ = "#A5322B"; W, L = 8, 10; P = [(-W/2, 0), (W/2, 0), (W/2, 4), (W*.32, 6.4), (0, 7.6), (-W*.32, 6.4), (-W/2, 4)]; m.prism(P, L, R_, "z", -L/2)
    for a, b in (((W/2+.35, 3.6), (W*.32, 6.5)), ((W*.32, 6.4), (0, 7.75))): [m.prism([(q*a[0], a[1]), (q*b[0], b[1]), (q*b[0], b[1]+.22), (q*a[0], a[1]+.22)], L+1, ACATI, "z", -L/2-.5) for q in (-1, 1)]
    with m.at(z=L/2): [m.box(.05, h, .03, "#8A2620", -3.75+.5*i, 0, .01) for i, h in enumerate([4]*16)]; m.box(3.6, 3.4, .10, "#7A211C", 0, 0, .05); [m.box(1.7, 3.3, .08, R_, s*.9, .02, .12) for s in (-1, 1)]; [m.tube([(s*.1, .1, .18), (s*1.7, 3.2, .18)], .06, WHITE, 4) or m.tube([(s*1.7, .1, .18), (s*.1, 3.2, .18)], .06, WHITE, 4) for s in (-1, 1)]; [m.box(.14, 3.5, .12, WHITE, x, 0, .14) for x in (-1.8, 0, 1.8)]; m.box(3.8, .16, .12, WHITE, 0, 3.4, .14); m.box(1.5, 1.5, .10, "#3A2A20", 0, 4.6, .05); [m.box(1.7, .12, .12, WHITE, 0, y, .1) for y in (4.5, 6.1)]; [m.box(.12, 1.7, .12, WHITE, x, 4.5, .1) for x in (-.8, .8)]
    for i in (1, 3):
        with face(m, W, L, i): [warm(m, x, 1.4, .9, .9) for x in (-3, 0, 3)]
    [m.lathe([(-.6, .62), (.6, .62)], "#DDB04A", x, .62, 6.4, 12, "x", capcol="#C99A34") for x in (-3.2, 3.2)]; m.box(.5, .8, .5, WHITE, 0, 7.7, 0); m.lathe([(0, .55), (.5, .03)], ACATI, 0, 8.5, 0, 4); return m
def bekci_kulubesi(): 
    m = B("bekci_kulubesi", "Orman bekçisi kulübesi", 5200); kutukev(m, 5, 4.4, .3, 2.6, .16, col="#7A5638"); m.box(5.4, .3, 4.8, TAS); cati(m, 5, 4.4, 2.9, 1.7, "#2F5D50", "#7A5638", .6, .5, sirt="z")
    with m.at(z=2.35): door(m, -1.1, 1.0, 2.0, YEL, y=.3); warm(m, 1.1, 1.0, 1.1, 1.0, .06, shut="#2F5D50"); m.prism([(-.35, 3.3), (.35, 3.3), (.42, 3.75), (0, 4.0), (-.42, 3.75)], .08, YEL, "z", .02); m.prism([(-.2, 3.42), (.2, 3.42), (0, 3.86)], .04, "#2F5D50", "z", .10)
    flagpole(m, 3.4, 0, 2.4, 5.5, "#2F5D50", 1.3, .8); m.box(1.4, 1.0, .10, "#8A5E36", -3.4, 1.1, 2.6); [m.box(.12, 2.1, .12, KUTUK, -3.4+s*.7, 0, 2.6) for s in (-1, 1)]; m.box(1.2, .8, .04, "#E9E2D0", -3.4, 1.2, 2.67); return m
def motel_orman():
    m = B("orman_lokantasi", "Orman lokantası", 8600); m.box(12, .4, 8, TAS); kutukev(m, 11.4, 6.4, .4, 3.4, .2, z=-.6); cati(m, 11.4, 6.4, 3.8, 2.6, ACATI, "#9A6A3C", .7, .6, z=-.6)
    with m.at(z=2.75): shopfront(m, 6.4, .4, 2.8, "#7A211C", None, ("#A5322B", "#F3F1EC")) if 0 else [m.box(1.5, 1.6, .08, "#FFD27A", x, 1.1, .1) or m.box(1.7, .12, .14, "#4A2C1C", x, 1.0, .12) or m.box(.08, 1.6, .12, "#4A2C1C", x, 1.1, .12) for x in (-4.2, -2.2, 2.2, 4.2)]; door(m, 0, 1.5, 2.4, "#A5322B", y=.4); awning(m, 0, 3.1, 11, 1.3, .7, "#A5322B", "#F3F1EC", 15)
    [m.cyl(.45, .1, "#A9763F", x, 1.1, 4.4, 10) or m.cyl(.12, .75, KUTUK, x, .35, 4.4, 6) for x in (-4, 4)]; [tomruk(m, .2, .5, x, .4, z, "z") if 0 else m.cyl(.24, .5, KABUK, x, 0, z, 8, capcol=KESIT) for x in (-5, -3, 3, 5) for z in (4.4,)]; bacali(m, -3.6, -2.4, 7.4, 1.1); m.box(3.4, 1.4, .25, "#2F5D50", 0, 6.0, 2.4, .05); chev(m, 2.8, .8, 0, 6.3, 2.54, YEL, 4, .04); return m
def seyir_terasi():
    m = B("seyir_terasi", "Orman seyir terası", 4200, "break"); [m.box(.26, 3.6, .26, KUTUK, x, 0, z) for x in (-3.6, 0, 3.6) for z in (-2, 2)]; m.box(8.2, .22, 5, "#9A6A3C", 0, 3.6, 0); [m.box(8.2, .02, .05, "#7A5230", 0, 3.82, -2.3+.45*i) for i in range(11)]
    for z, r in ((2.4, 0), (-2.4, 0)): railing(m, -4, 4, 3.82, z, 1.0, KUTUK, 13, .035)
    [person(m, x, z, 3.82, arm=a) for x, z, a in ((-3, 1.7, 1), (-2, 1.8, 0), (-.9, 1.7, 2), (.4, 1.8, 1), (1.5, 1.7, 0), (2.8, 1.8, 2))]; [m.box(.18, 2.4, .18, KUTUK, sx*3.6, 3.8, sz*2) for sx in (-1, 1) for sz in (-1, 1)]; m.box(9, .22, 5.8, YCATI, 0, 6.2, 0, .05); [m.box(1.2, .22*(i+1)*1.0, .5, "#8A5E36", -4.9, .0+.0, 2-.4*i) if 0 else m.box(1.2, .45*(i+1), .4, "#8A5E36", -4.8, 0, 2.0-.42*i) for i in range(8)]; chev(m, 7.6, .5, 0, 3.0, 2.55, "#E8622A", 8, .04); return m
def tribun_orman():
    m = B("tribun_orman", "Kütük tribün", 9000, "break"); rows(m, 12, 5, .4, 2.2, .5, .9, "#E8622A", base="#8A5E36", seat2="#2F5D50"); m.box(12.4, .8, .2, "#2F5D50", 0, 0, 2.8); chev(m, 11.8, .5, 0, .15, 2.92, YEL, 12, .03); [m.box(.26, 6.2, .26, KUTUK, x, 0, -2.4) for x in (-6, -2, 2, 6)]; m.prism([(-2.7, 6.1), (2.0, 5.2), (2.0, 5.4), (-2.7, 6.35)], 12.8, YCATI, "x", -6.4); [m.tube([(x, 6.0, -2.4), (x, 5.3, 1.8)], .07, KUTUK, 5) for x in (-6, -2, 2, 6)]; [flagpole(m, x, 6.2, -2.4, 1.9, c, 1.0, .6) for x, c in ((-6, "#E8622A"), (0, YEL), (6, "#2F5D50"))]; return m
def odun_deposu():
    m = B("odun_deposu", "Odun kurutma ambarı", 6400, "break"); [m.box(.24, 3.4 if z > 0 else 2.7, .24, KUTUK, x, 0, z) for x in (-4, 0, 4) for z in (-1.5, 1.5)]; m.prism([(-1.9, 2.65), (2.1, 3.5), (2.1, 3.7), (-1.9, 2.85)], 9, KCATI, "x", -4.5); R = m.rnd
    for i in range(16):
        for k in range(8): m.cyl(R.uniform(.17, .2), 1.9, [KABUK, "#7A5638", KABUK2][(i+k) % 3], -3.6+.48*i, .2+.33*k, -1.0, 6, axis="z", capcol=[KESIT, "#C99A5E"][(i*3+k) % 2]) if k < 7 or i % 3 else None
    return m
def kamp_ofisi():
    m = B("kamp_ofisi", "Tomruk kampı ofisi", 4600); m.box(7.4, .5, 3.4, KUTUK); m.box(7.2, 2.6, 3.2, "#D8962E", 0, .5, 0, .05); [m.box(7.24, .04, 3.24, "#B57A22", 0, .8+.4*i, 0) for i in range(6)]; m.box(7.6, .2, 3.6, ACATI, 0, 3.1, 0)
    with m.at(z=1.6): door(m, -2.3, 1.0, 2.1, "#3A4047", y=.5); [warm(m, x, 1.4, 1.3, 1.0, .02) for x in (-.2, 2.0)]; m.box(1.6, .5, .9, KUTUK, -2.3, 0, .6)
    acunit(m, 2.4, 3.3, 0, .8); m.cyl(.10, 1.4, STEEL, -2.8, 3.3, -.8, 7); [m.cyl(.2, .4, YEL, 4.4+.5*i, 0, 1.0, 8) for i in range(2)]; dish(m, .4, 3.5, 0, .5); return m
def sera_():
    m = B("fidanlik", "Fidan serası", 5200, "break"); n = 9
    for i in range(6): z = -4+1.6*i; m.tube([(2.6*math.cos(a), .4+2.9*math.sin(a), z) for a in [math.pi*k/n for k in range(n+1)]], .06, WHITE, 4)
    P = [(2.55*math.cos(math.pi*k/n), .4+2.85*math.sin(math.pi*k/n)) for k in range(n+1)]; m.prism(P, 7.8, "#BFE0DC", "z", -3.95); m.box(5.6, .4, 8.4, TAS, 0, 0, 0)
    with m.at(z=3.9): m.box(1.5, 2.2, .10, "#2F5D50", 0, .4, .05); m.box(1.2, 1.8, .05, GLASSB, 0, .6, .11)
    for s in (-1, 1):
        for i in range(7): m.lathe([(0, .16), (.3, .22)], "#A3512F", s*3.6, 0, -3.4+1.1*i, 7, capcol="#4A3222"); cam(m, 1.3, .45, s*3.6, -3.4+1.1*i, .25, 3, g=.04, n=6)
    return m
def kopru_ev():
    """Üstü kapalı ahşap köprü evi (yol kenarı)."""
    m = B("kapali_kopru", "Kapalı ahşap köprü", 5200); R_ = "#A5322B"; m.prism([(-7, 0), (-5, 0), (-3.6, 1.6), (3.6, 1.6), (5, 0), (7, 0), (7, 2.4), (-7, 2.4)], 5, TAS, "z", -2.5); m.box(14, .3, 5.2, "#7A5230", 0, 2.4, 0); [m.box(14, 1.2, .2, R_, 0, 2.7, z) for z in (-2.4, 2.4)]; [m.box(.3, 3.3, .3, WHITE, -6.8+13.6*i/6, 2.7, z) for i in range(7) for z in (-2.4, 2.4)]; [m.tube([(-6.8+13.6*i/6, 3.9, z), (-6.8+13.6*(i+1)/6, 5.9, z)], .08, WHITE, 4) for i in range(6) for z in (-2.4, 2.4)]; cati(m, 14, 5.2, 6.0, 1.9, ACATI, R_, .6, .5, sirt="x"); m.prism([(-7, -2.4), (7, -2.4), (7, 4.2), (-7, 4.2)], .10, "#3E8FA6", "y", 0) if 0 else None; m.box(6.8, .10, 8, "#3E8FA6", 0, 0, .6); [yosunkaya(m, .5, s*3.6, 3.6) for s in (-1, 1)]; return m
def telsiz():
    m = B("telsiz_orman", "Telsiz kulübesi", 3200, "topple"); m.box(3.8, .2, 3.4, "#62665F"); m.box(3.4, 2.6, 3, "#A6A89F", 0, .2, 0); m.box(3.8, .2, 3.4, YCATI, 0, 2.8, 0)
    with m.at(z=1.5): door(m, -.7, .9, 2.0, "#2F5D50", y=.2); m.box(.9, .7, .06, DARK, .9, 1.4, .03)
    lattice(m, 2.6, -.4, 13, .8, "#C8332B"); [dish(m, 2.6, y, 0, r) for y, r in ((9, .7), (11, .5))]; m.cyl(.05, 2, WHITE, 2.6, 13, -.4, 5); solar(m, -.4, 3.1, 0, 2); return m
def bungalov():
    m = B("bungalov", "Ayaklı bungalov", 5200); [m.box(.3, 1.5, .3, KUTUK, x, 0, z) for x in (-2.8, 0, 2.8) for z in (-2, 2)]; m.box(6.6, .22, 6.2, "#9A6A3C", 0, 1.5, .5); m.box(5.8, 2.7, 4.2, "#3E6A62", 0, 1.72, -.3)
    with m.at(z=1.8): tahta(m, 5.8, 2.7, 1.72, cols=("#3E6A62", "#467468", "#38625A")); door(m, 1.4, 1.0, 2.1, YEL, y=1.72); m.box(2.4, 1.6, .06, "#FFD27A", -1.2, 2.2, .06); [m.box(.08, 1.7, .10, WHITE, x, 2.15, .08) for x in (-2.4, -1.2, 0)]; [m.box(2.5, .08, .10, WHITE, -1.2, y, .08) for y in (2.15, 3.8)]
    m.prism([(-2.8, 4.4), (3.6, 5.3), (3.6, 5.5), (-2.8, 4.62)], 6.8, ACATI, "x", -3.4); railing(m, -3.2, 1.6, 1.72, 3.5, .9, WHITE, 8, .03); [m.box(1.4, .38*(i+1), .4, "#8A5E36", 2.5, 0, 4.9-.4*i) for i in range(4)]; bacali(m, 2.3, -1.4, 0, .1) if 0 else m.cyl(.14, 1.4, DARK, 1.8, 4.9, -1.2, 7); return m
ALL = [orman_evi, uc_ev, bickihane, su_degirmeni, yangin_kulesi, agac_ev, ahir, bekci_kulubesi, motel_orman, seyir_terasi, tribun_orman, odun_deposu, kamp_ofisi, sera_, kopru_ev, telsiz, bungalov]
