"""Çöl yol kenarı: petrol pompası, boru hattı, taklar, tezgâhlar, izleyiciler, develer, eski yol eşyaları. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from kum import *
from araba import HEAD
S = lambda k, t, lim=1500, tough="topple": M(k, t, "sokak", tough, lim)
OR, INK = "#E8622A", "#17191D"
def tyre(m, x, y, z, r=.36, w=.24, ax="y", band=None): m.lathe([(-w/2, r*.86), (-w/2+.04, r), (w/2-.04, r), (w/2, r*.86)], ["#2E3137", band or "#24262B", "#2E3137"], x, y+(w/2 if ax == "y" else r), z, 12, ax, capcol=INK)
def at_basi():
    """At başlı petrol pompası; kol durmadan iner kalkar."""
    m = S("at_basi", "Petrol pompası", 2600, "solid"); m.box(7.4, .4, 2.4, CONC, 0, 0, 0, .05); c = "#D8562A"; [m.tube([(-.6+s, .4, q*.8), (0, 4.6, q*.12)], .12, c, 6) for s in (-.9, 1.5) for q in (-1, 1)]; m.box(1.3, 1.2, 1.4, "#3A4047", -2.7, .4, 0, .05); m.box(.9, .7, .8, "#2C64B8", -3.3, .4, .0, .05) if 0 else None; m.cyl(.12, 1.4, STEEL, 3.3, .4, 0, 8); m.box(.5, .3, .5, "#C8332B", 3.3, .9, 0, .04)
    def kol(m): m.prism([(-3.2, 4.45), (2.9, 4.45), (2.9, 4.85), (-3.2, 4.85)], .34, YEL, "z", -.17, .04); m.prism([(2.8, 3.7), (3.35, 3.6), (3.55, 4.5), (3.4, 5.5), (2.8, 5.4)], .42, c, "z", -.21, .05); m.box(.9, .9, .7, INK, -3.0, 4.2, 0, .06)
    moving(m, "kol", (0, 4.65, 0), (0, 0, 1), "swing", 14, .55, "always", kol); m.tube([(3.35, 1.7, 0), (3.40, 3.7, 0)], .03, DARK, 4)
    spin(m, "krank", (-2.7, 1.5, .85), (0, 0, 1), .55, lambda m: [m.lathe([(0, .62), (.14, .62)], c, -2.7, 1.5, .78, 12, "z"), m.box(.3, 1.2, .16, YEL, -2.7, 1.5, .92)]); return m
def sondaj():
    """Petrol kulesi."""
    m = S("sondaj", "Petrol kulesi", 5200, "solid"); m.box(7, .5, 7, CONC, 0, 0, 0); m.box(5.6, 2.0, 5.6, "#6D7278", 0, .5, 0); m.box(6.2, .24, 6.2, "#C8332B", 0, 2.5, 0); n = 6; H = 15; w = lambda t: 2.4-1.75*t
    for sx in (-1, 1):
        for sz in (-1, 1): m.tube([(sx*2.4, 2.7, sz*2.4), (sx*.65, 2.7+H, sz*.65)], .13, "#C8332B", 6)
    for i in range(n):
        t0, t1 = i/n, (i+1)/n; a, b = w(t0), w(t1); y0, y1 = 2.7+H*t0, 2.7+H*t1; c = WHITE if i % 2 else "#C8332B"
        for k in range(4):
            with m.at(ry=90*k): m.tube([(-a, y0, a), (b, y1, b)], .06, c, 4); m.tube([(a, y0, a), (-b, y1, b)], .06, c, 4); m.box(2*b, .12, .12, c, 0, y1-.06, b)
    m.box(1.8, .4, 1.8, YEL, 0, 17.7, 0); m.cyl(.10, 14, STEEL, 0, 3, 0, 6); m.box(.8, 1.0, .8, YEL, 0, 11, 0, .05); [m.box(1.6, 1.4, .8, k, x, 2.74, -2.2, .04) for x, k in ((-1.2, "#2C64B8"), (1.4, YEL))]; railing(m, -3, 3, 2.74, 3.0, 1.0, YEL, 12); return m
def boru_hatti():
    m = S("boru_hatti", "Boru hattı", 1400, "burst"); [m.lathe([(-3.2, .34), (3.2, .34)], c, 0, y, z, 12, "x", capcol=DARK) for y, z, c in ((1.1, 0, "#B9632F"), (.9, .85, "#C9CED4"))]; [m.lathe([(-.06, .46), (.06, .46)], DARK, x, 1.1, 0, 12, "x") for x in (-1.6, 1.6)]; [m.box(.22, .75, 1.6, CONC, x, 0, .4, .03) for x in (-2.4, 0, 2.4)]; m.cyl(.08, .5, STEEL, 0, 1.4, 0, 6); m.lathe([(-.04, .34), (.04, .34)], "#C8332B", 0, 1.95, 0, 12); return m
def vana():
    m = S("vana", "Boru vanası", 1600, "burst"); m.tube([(-1.8, 0, 0), (-1.8, 1.1, 0), (-1.5, 1.4, 0), (1.5, 1.4, 0), (1.8, 1.1, 0), (1.8, 0, 0)], .24, "#2C64B8", 10); [m.lathe([(-.07, .36), (.07, .36)], DARK, x, 1.4, 0, 12, "x") for x in (-.9, .9)]; m.lathe([(-.4, .3), (0, .44), (.4, .3)], YEL, 0, 1.4, 0, 12, "x"); m.cyl(.07, .7, STEEL, 0, 1.7, 0, 6); m.tube([(math.cos(a)*.5, 2.4, math.sin(a)*.5) for a in [2*math.pi*i/14 for i in range(14)]], .05, RED, 5, closed=True); [m.box(1.0, .05, .07, RED, 0, 2.38, 0) if k == 0 else m.box(.07, .05, 1.0, RED, 0, 2.38, 0) for k in (0, 1)]; m.lathe([(0, .16), (.06, .15)], WHITE, .9, 1.95, .1, 12, "z"); m.cyl(.03, .3, STEEL, .9, 1.62, .05, 5); return m
def depo_tank():
    m = S("depo_tank", "Yakıt deposu", 1800, "burst"); m.lathe([(-2.0, .55), (-1.8, 1.0), (1.8, 1.0), (2.0, .55)], [LGG, WHITE, LGG], 0, 1.6, 0, 16, "x", capcol=LGG); [m.lathe([(x-.08, 1.03), (x+.08, 1.03)], "#C8332B", 0, 1.6, 0, 16, "x", capcol="#C8332B") for x in (-1.2, 1.2)]; [m.prism([(-.8, 0), (.8, 0), (.6, .95), (-.6, .95)], .24, CONC, "x", x-.12) for x in (-1.2, 1.2)]; m.cyl(.22, .3, STEEL, 0, 2.55, 0, 10); m.box(.6, .1, .1, DARK, 0, 2.85, 0); m.tube([(1.0, 2.2, .75), (1.0, 0, 1.1)], .04, YEL, 4); m.tube([(1.4, 2.2, .75), (1.4, 0, 1.1)], .04, YEL, 4); [m.box(.4, .04, .04, YEL, 1.2, .3+.35*i, 1.08-.05*i) for i in range(6)]; return m
LGG = "#D5D8DB"
def variller(): m = S("variller", "Petrol varilleri", 2400, "burst"); [varil(m, x, z, c) for x, z, c in ((-.7, 0, "#C8332B"), (0, .1, "#2C64B8"), (.7, 0, YEL), (-.35, -.62, TURK), (.35, -.62, "#C8332B"))]; varil(m, -.02, -.2, OR, .9); varil(m, 1.5, .5, "#2C64B8", yat=True); return m
def ruzgar_pompasi():
    """Kuyudan su çeken çok kanatlı pervane."""
    m = S("ruzgar_pompasi", "Rüzgâr su pompası", 3400, "topple"); [m.tube([(sx*1.1, 0, sz*1.1), (sx*.2, 7.6, sz*.2)], .07, "#8A929B", 5) for sx in (-1, 1) for sz in (-1, 1)]
    for i in range(5):
        for k in range(4):
            with m.at(ry=90*k): a, b = 1.1-.18*i, 1.1-.18*(i+1); m.tube([(-a, 1.5*i, a), (b, 1.5*(i+1), b)], .03, "#8A929B", 4); m.box(2*b, .06, .06, "#8A929B", 0, 1.5*(i+1), b)
    m.box(.3, .3, 1.2, DARK, 0, 7.6, 0); m.prism([(-2.6, 7.4), (-.7, 7.7), (-2.6, 8.4)], .05, "#C8332B", "x", -.02)
    spin(m, "pervane", (0, 7.75, .7), (0, 0, 1), .9, lambda m: [m.cyl(.16, .2, RED, 0, 7.75, .62, 8, axis="z")]+[_kanat(m, i) for i in range(14)]); m.cyl(.9, .8, "#A5662F", 1.9, 0, .4, 12, capcol="#2FA9B0"); m.tube([(0, .6, 0), (1.3, .9, .3)], .05, STEEL, 5); return m
def _kanat(m, i):
    with m.at(0, 7.75, .7, rz=360/14*i): m.prism([(-.10, .35), (.10, .35), (.26, 1.55), (-.18, 1.55)], .03, WHITE if i % 2 else "#C9CED4", "z", 0)
def telgraf(): m = S("telgraf", "Telgraf direği", 700); m.lathe([(0, .17), (7.6, .11)], "#7A5A3E", n=7); [m.box(2.4-.6*i, .14, .14, "#6E4E34", 0, 6.9-.7*i, 0) for i in (0, 1)]; [m.lathe([(0, .08), (.18, .05)], TURK, x, y, 0, 6) for x, y in ((-1.1, 7.04), (-.5, 7.04), (.5, 7.04), (1.1, 7.04), (-.8, 6.34), (.8, 6.34))]; m.tube([(-.9, 6.9, 0), (0, 6.0, .02)], .03, STEEL, 4); return m
def lamba_col(): m = S("lamp_col", "Kerpiç ayaklı yol lambası", 900); m.box(.7, 1.0, .7, KER, 0, 0, 0, .08); m.cyl(.06, 3.6, "#3A2C22", 0, 1.0, 0, 7); m.tube([(0, 4.5, 0), (.5, 4.8, 0), (.9, 4.6, 0)], .04, "#3A2C22", 5); m.lathe([(0, .10), (.08, .24), (.42, .20), (.60, .04)], ["#3A2C22", "#FFD27A", "#3A2C22"], .9, 3.95, 0, 6); return m
def ok_tabelasi(): 
    m = S("ok_col", "Ahşap yön levhaları", 900); m.box(.16, 3.0, .16, AHSAP)
    for i, (c, s, a) in enumerate(((TURK, 1, 12), ("#C8332B", -1, -14), (YEL, 1, -8))):
        with m.at(0, 2.45-.52*i, 0, ry=a): m.prism([(-.7*s, 0), (.7*s, 0), (1.0*s, .19), (.7*s, .38), (-.7*s, .38)], .07, c, "z", .08); m.box(.9, .06, .02, WHITE, 0, .16, .16)
    birikinti(m, 1.2, 1.0, .2); return m
def rota_no(n, c): m = S(f"rota_{n}", f"{n}. kontrol noktası", 800); [m.box(.10, 1.9, .10, STEEL, x, 0, 0) for x in (-.5, .5)]; m.box(1.5, 1.5, .10, c, 0, 1.3, .05, .02); m.box(1.3, 1.3, .03, WHITE, 0, 1.4, .115); number_(m, str(n), 0, 2.05, .14, .85, INK); m.box(1.5, .22, .10, YEL, 0, 2.85, .05); return m
def number_(m, t, x, y, z, h, c):
    from araba import number
    with m.at(z=z): number(m, t, x, y, 0, h, c)
def rota_3(): return rota_no(3, OR)
def rota_6(): return rota_no(6, TURK)
def rota_9(): return rota_no(9, "#C8332B")
def deve_levhasi(): m = S("deve_levhasi", "Deve geçidi levhası", 900); m.box(.10, 2.3, .10, STEEL); m.prism([(-.72, 1.75), (0, 1.02), (.72, 1.75), (0, 2.48)], .06, INK, "z", .05); m.prism([(-.64, 1.75), (0, 1.11), (.64, 1.75), (0, 2.39)], .03, YEL, "z", .10); m.prism([(-.30, 1.62), (-.20, 1.80), (-.02, 1.98), (.12, 1.80), (.22, 1.78), (.32, 2.0), (.42, 1.98), (.30, 1.62), (.16, 1.60), (-.16, 1.60)], .02, INK, "z", .13); [m.box(.05, .26, .02, INK, x, 1.38, .14) for x in (-.2, -.08, .1, .22)]; return m
def start_col():
    """Yol üstünde kumaşlı ahşap tak."""
    m = S("start_col", "Kumaşlı etap takı", 3600, "solid"); W = 9.2
    for s in (-1, 1): kerpic(m, 1.8, 5.6, 1.8, KER, s*W, 0, 0, dik=.3); [m.box(1.84, .3, 1.84, c, s*W, y, 0) for y, c in ((3.6, TURK), (4.1, OR))]; flagpole(m, s*W, 5.9, 0, 2.6, OR if s < 0 else TURK)
    m.box(2*W-1.8, .3, .3, AHSAP, 0, 7.0, 0) if 0 else [m.tube([(-W+.8, 5.5, z), (0, 6.7, z), (W-.8, 5.5, z)], .10, AHSAP, 6) for z in (-.5, .5)]; n = 14
    for i in range(n): u0, u1 = -1+2*i/n, -1+2*(i+1)/n; f = lambda u: (u*(W-.85), 6.6-1.1*abs(u)); a, b = f(u0), f(u1); T = [(a[0], a[1]-1.2+.1*(i % 2)), (b[0], b[1]-1.2+.1*(i % 2)), b, a]; m.prism(T, .06, [KIREC, OR, KIREC, TURK][i % 4], "z", .56)
    return m
def tas_kapi():
    """Yolun üstünden geçen doğal kaya kapı."""
    m = S("tas_kapi", "Taş kapı", 1800, "solid"); kemer(m, 24, 11.5, 2.6, 3.2, n=14, kalin=1.9); [katman(m, 2.6, 2.2, 4.4, s*13.6, .4, n=8, kat=5, uc=.72) for s in (-1, 1)]; [birikinti(m, 6, 4, .5, s*13, 1.4) for s in (-1, 1)]; return m
def balon_tak():
    m = S("balon_tak", "Şişme rota takı", 1400, "break"); W, H = 8.8, 7.0; P = [(-W, 0), (-W, H*.55), (-W*.72, H*.86), (0, H), (W*.72, H*.86), (W, H*.55), (W, 0)]
    for i in range(6): a, b = P[i], P[i+1]; m.tube([(a[0], a[1], 0), (b[0], b[1], 0)], .62, [OR, KIREC, TURK, TURK, KIREC, OR][i], 9); i and m.blob(.64, KIREC if i in (2, 4) else TURK if i == 3 else OR, a[0], a[1], 0, 0, 1)
    [m.box(1.5, .3, 1.7, INK, s*W, 0, 0, .05) for s in (-1, 1)]; return m
def kuyu():
    m = S("kuyu", "Taş kuyu", 1400, "break"); m.lathe([(0, 1.1), (.9, 1.05), (.9, .80), (.3, .78)], ["#C9A878", "#DDBE8C", "#8E6E4A"], n=12, capcol="#1F6E78"); [m.box(.16, 2.6, .16, AHSAP, s*1.0, 0, 0) for s in (-1, 1)]; m.cyl(.10, 2.3, AHSAP, -1.15, 2.1, 0, 7, axis="x"); m.tube([(.1, 2.1, 0), (.1, 1.3, 0)], .02, "#D9C08A", 4); m.lathe([(0, .16), (.3, .22)], "#8A5A30", .1, 1.0, 0, 9); m.prism([(-.9, 2.6), (0, 3.2), (.9, 2.6), (.9, 2.72), (0, 3.34), (-.9, 2.72)], 2.6, "#B5532E", "x", -1.3); testi(m, 1.6, .7); return m
def tezgah(key, title, a, f):
    m = S(key, title, 2600, "break"); [m.cyl(.06, 2.7 if z < 0 else 2.3, AHSAP, x, 0, z, 6) for x in (-1.5, 1.5) for z in (-.8, .9)]; n = 7
    for i in range(n): x0 = -1.7+3.4*i/n; m.prism([(-1.0, 2.68), (1.3, 2.18), (1.3, 1.96), (1.26, 1.96), (1.26, 2.13), (-1.0, 2.62)], 3.4/n, a if i % 2 == 0 else KIREC, "x", x0)
    m.box(3.0, .8, .9, "#8A5A30", 0, 0, .3); m.box(3.1, .08, 1.0, "#A9763F", 0, .8, .3); f(m); person(m, .3, -.5, 0, a); return m
def tezgah_hali(): return tezgah("tezgah_hali", "Halı tezgâhı", "#A5322B", lambda m: [m.cyl(.13, 1.3, c, -1.2+.32*i, .88, .3, 8, axis="z") if 0 else m.lathe([(-.4, .14), (.4, .14)], c, -1.2+.34*i, 1.02, .3, 9, "z", capcol=KIREC) for i, c in enumerate(("#A5322B", TURK, YEL, "#2C64B8", "#8A3E6A", OR, "#3E7F4A"))]+[kilim(m, 1.4, 2.0, -2.6, .4, a="#1F5F7A", c="#A5322B")])
def tezgah_baharat(): return tezgah("tezgah_baharat", "Baharat tezgâhı", TURK, lambda m: [m.lathe([(0, .19), (.10, .21), (.30, .02)], [AHSAP, c], -1.25+.42*(i % 7), .88, .08+.44*(i//7), 8) for i, c in enumerate(("#E9A83A", "#C8332B", "#8A5A2A", "#6E8F3A", "#D8562A", "#F2D060", "#7A3A2A")*2)])
def tezgah_meyve(): return tezgah("tezgah_meyve", "Karpuz ve portakal tezgâhı", "#3E7F4A", lambda m: [m.blob(.22, ["#4E8A3A", "#3A6E2C"], -1.15+.46*i, 1.08, .1, .04, 1) for i in range(3)]+[m.blob(.11, "#F08A1C", .4+.23*(i % 4), .98+.17*(i//4), .5-.18*(i//4), .05, 0) for i in range(8)]+[m.box(.8, .4, .6, "#C29A5E", 2.2, 0, .5, .02), m.blob(.2, ["#4E8A3A", "#3A6E2C"], 2.1, .5, .5, .04, 1)])
def cadir_goc(): m = S("cadir_goc", "Göçebe çadırı", 2600, "break"); cadir(m, 5.4, 4, 3.0, "#3A2C26", "#8A3E2E"); kilim(m, 2.4, 1.6, 0, .6); [m.box(.6, .24, .6, c, x, 0, -.3, .06) for x, c in ((-1.4, TURK), (1.3, YEL))]; testi(m, 2.0, 1.8, .22, .6); m.lathe([(0, .2), (.12, .26), (.3, .2), (.42, .08)], YEL, 0, .06, .8, 9); return m
def gazebo_col(): m = S("kontrol_cadiri", "Zaman kontrol çadırı", 2200, "break"); [m.box(.07, 2.5, .07, STEEL, sx*1.5, 0, sz*1.5) for sx in (-1, 1) for sz in (-1, 1)]; m.rings([[(sx*q, y, -sz*q) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, y in ((1.7, 2.4), (1.7, 2.65), (.15, 3.6))], [WHITE, OR], capcol=OR); m.box(2.0, .06, .7, "#A9763F", 0, .75, .4); [m.box(.05, .75, .05, STEEL, s*.9, 0, .4) for s in (-1, 1)]; m.box(.5, .32, .05, INK, -.4, .82, .3); person(m, -.4, -.3, 0, OR, hat=YEL); person(m, .5, -.3, 0, OR, hat=YEL, arm=1); m.box(.7, .9, .08, TURK, 0, 1.0, 1.5) if 0 else None; return m
def izleyici_kumul():
    m = S("izleyici_kumul", "Kumul üstündeki izleyiciler", 5200, "break"); kumul(m, 9, 5, 1.0, nx=8, nz=6); [person(m, x, z, y, arm=a) for x, z, y, a in ((-2.4, .5, .55, 1), (-1.5, .1, .8, 0), (-.7, .4, .85, 2), (.2, .1, .92, 0), (1.0, .5, .75, 1), (1.9, .2, .68, 0), (2.7, .5, .45, 2))]; m.tube([(-3.6, 0, 1.9), (-3.6, 1.0, 1.9), (3.6, 1.0, 1.9), (3.6, 0, 1.9)], .03, OR, 5); return m
def izleyici_golge(): m = S("izleyici_golge", "Şemsiye altındaki izleyiciler", 2600, "break"); m.cyl(.05, 2.7, WHITE, 0, 0, 0, 6); m.lathe([(0, 1.7), (.12, 1.62), (.6, .06)], OR, 0, 2.3, 0, 10); [m.prism([(z-.25, .32), (z+.25, .38), (z+.25, .44), (z-.28, .40), (z-.45, 1.0), (z-.5, .98)], .55, c, "x", x-.27) or sitter(m, x, .42, z-.05) for x, z, c in ((-.9, .2, TURK), (.1, .5, YEL), (1.0, .2, RED))]; m.box(.7, .45, .45, "#2C64B8", 1.8, 0, .4, .05); m.box(.72, .08, .47, WHITE, 1.8, .45, .4, .03); return m
def izleyici_cati(): m = S("izleyici_bayrak", "Bayrak sallayan izleyiciler", 1900, "break"); [person(m, x, z, 0, c, arm=2) for x, z, c in ((-.6, 0, OR), (.4, .2, TURK))]; [flagpole(m, x, .8, .15, 2.4, c, 1.2, .8) for x, c in ((-.25, OR), (.75, TURK))]; return m
def kameraman_col(): m = S("kameraman_col", "Kum üstünde kameraman", 1500, "break"); birikinti(m, 3, 2.4, .35); person(m, 0, -.3, .3, "#3E5A3A", hat=KIREC); [m.tube([(0, 1.6, .35), (math.cos(a)*.5, .25, .35+math.sin(a)*.5)], .03, INK, 4) for a in (.5, 2.6, 4.7)]; m.box(.24, .26, .5, INK, 0, 1.6, .4, .03); m.cyl(.09, .25, DARK, 0, 1.73, .62, 9, axis="z", capcol=GLASSB); m.box(.8, .4, .5, YEL, 1.0, .15, .3, .04); return m
def deve_kosum(): m = S("deve_kosum", "Yük devesi", 1600, "break"); deve(m, 0, 0); return m
def deve_ikili(): m = S("deve_ikili", "Dinlenen develer", 3400, "break"); deve(m, -1.4, 0, ry=-15); deve(m, 1.5, .3, ry=20, col="#D9B078", yuk=TURK); person(m, 0, 1.6, 0, "#2C64B8", hat=KIREC); return m
def kemik_(): m = S("kemik", "Ağarmış boynuzlu kafatası", 700, "break"); birikinti(m, 2.4, 1.6, .25); kemik(m, 0, .1, .12, 1.3); return m
def kaburga(): m = S("kaburga", "Dev kaburga kemikleri", 1400, "break"); c = "#F0E8D6"; [m.tube([(s*.15, .3+h*.1, z), (s*h*.72, h*.5, z), (s*h*.55, h, z+.15), (s*h*.12, h*1.15, z+.3)], [.13, .11, .08, .03], c, 6) for z, h in ((-2.0, 1.9), (-1.0, 2.5), (0, 2.7), (1.0, 2.3), (2.0, 1.6)) for s in (-1, 1)]; m.tube([(0, .25, -3), (0, .4, 0), (0, .25, 3)], [.12, .2, .1], c, 6); birikinti(m, 5.4, 7, .35); return m
def cit_(): m = S("cit_col", "Ahşap çit", 700, "break"); cit_ahsap(m, 6); return m
def cit_kirik(): m = S("cit_kirik", "Kırık çit", 700, "break"); cit_ahsap(m, 6, kirik=((0, 1), (2, 0))); birikinti(m, 4, 1.4, .3, 1.5, .4); return m
def kum_citi(): m = S("kum_citi", "Kum tutma çiti", 1400, "break"); [m.box(.10, 1.3, .10, AHSAP, -3+2*i, 0, 0) for i in range(4)]; [m.box(.09, 1.15, .03, "#C99A5E", -2.95+.20*i, .05, .07) for i in range(30) if i % 11 != 7]; [m.box(6, .04, .05, STEEL, 0, y, .04) for y in (.35, .9)]; birikinti(m, 6.4, 1.8, .45, 0, -.7); return m
def lastik_dizi(): m = S("lastik_col", "Kuma gömülü lastikler", 1500, "break"); [tyre(m, -2.2+.75*i, -.22, 0, .42, .26, "x" if 0 else "z", [WHITE, OR][i % 2]) for i in range(7)]; m.T = [(t[0], t[1], np.c_[t[2][:, 0], np.maximum(t[2][:, 1], 0), t[2][:, 2]])+tuple(t[3:]) for t in m.T]; birikinti(m, 6.4, 1.5, .26); return m
def saman_col(): m = S("saman_col", "Saman balyası duvarı", 1000, "break"); [m.box(1.3, .62, .75, "#DDB04A" if (i+r) % 2 else "#CF9F3C", -1.9+1.33*i+.4*r, .62*r, 0, .05) for r in range(2) for i in range(4-r)]; [m.box(.05, .64, .77, "#8A5A30", -1.9+1.33*i+.4*r+q, .62*r, 0) for r in range(2) for i in range(4-r) for q in (-.35, .35)]; return m
def kasa_yigini(): m = S("kasa_col", "Sandık yığını", 1200, "break"); [m.box(w, h, d, c, x, y, z, .03) or [m.box(w+.04, .08, d+.04, shade(c, .75), x, y+q, z) for q in (.06, h-.14)] for x, y, z, w, h, d, c in ((-.7, 0, 0, 1.1, .9, 1.0, "#C29A5E"), (.6, 0, .1, 1.2, 1.0, 1.0, "#A9763F"), (-.2, .95, 0, 1.0, .8, .9, "#C9A46A"), (1.7, 0, .3, .7, .6, .7, TURK))]; return m
def bidonlar(): m = S("bidonlar", "Yakıt bidonları", 1100, "burst"); [m.box(.36, .52, .2, c, x, 0, z, .05) or m.box(.2, .07, .06, INK, x, .54, z) or m.cyl(.045, .08, YEL, x+.12, .5, z, 6) for x, z, c in ((-.6, 0, "#C8332B"), (-.15, .05, "#C8332B"), (.3, 0, "#3E5A3A"), (.75, .08, "#2C64B8"), (.05, -.35, "#3E5A3A"))]; return m
def tekerlek_eski(): m = S("tekerlek_eski", "Eski araba tekerleği", 700, "break"); c = "#8A5A30"; birikinti(m, 2.2, 1.4, .25); [m.tube([(0+math.cos(a)*.95, .92+math.sin(a)*.95, .1) for a in [2*math.pi*i/16 for i in range(16)]], .075, c, 5, closed=True)]; [m.tube([(0, .92, .1), (math.cos(a)*.95, .92+math.sin(a)*.95, .1)], .04, "#A9763F", 4) for a in [math.pi*i/5 for i in range(10)]]; m.cyl(.16, .24, DARK, 0, .92, -.02, 9, axis="z"); m.T = [(t[0], t[1], np.c_[t[2][:, 0], np.maximum(t[2][:, 1], 0), t[2][:, 2]])+tuple(t[3:]) for t in m.T]; return m
def telefon(): m = S("telefon", "Yol telefonu kulübesi", 900); m.box(1.1, .12, 1.1, CONC); [m.box(.09, 2.3, .09, "#C8332B", sx*.48, .12, sz*.48) for sx in (-1, 1) for sz in (-1, 1)]; [m.box(.9, 1.7, .03, GLASSB, 0, .6, -.47), m.box(.03, 1.7, .9, GLASSB, -.47, .6, 0), m.box(.03, 1.7, .9, GLASSB, .47, .6, 0)]; m.box(1.16, .36, 1.16, "#C8332B", 0, 2.42, 0, .05); m.box(.42, .6, .2, INK, 0, 1.1, -.35, .03); m.tube([(-.14, 1.5, -.2), (.14, 1.5, -.2)], .05, "#C9CED4", 6); return m
def posta(): m = S("posta", "Posta kutuları", 700, "break"); m.box(2.2, .10, .16, AHSAP, 0, 1.0, 0); [m.box(.12, 1.0, .12, AHSAP, x, 0, 0) for x in (-.8, .8)]; [m.prism([(-.16, 1.1), (.16, 1.1), (.16, 1.32), (.10, 1.43), (-.10, 1.43), (-.16, 1.32)], .46, c, "z", -.2) if 0 else (lambda x0: m.prism([(x0-.15, 1.1), (x0+.15, 1.1), (x0+.15, 1.30), (x0+.09, 1.42), (x0-.09, 1.42), (x0-.15, 1.30)], .48, c, "z", -.2))(x) or m.box(.03, .2, .10, RED, x+.17, 1.24, .0) for x, c in ((-.75, WHITE), (-.25, TURK), (.25, YEL), (.75, "#8A929B"))]; return m
def ilan(): m = S("ilan_col", "Eski yol panosu", 1400, "topple"); [m.box(.2, 3.0, .2, AHSAP, x, 0, -.1) for x in (-2.6, 0, 2.6)]; m.box(6.4, 3.0, .16, KIREC, 0, 2.2, .05); m.box(6.6, .14, .24, AHSAP, 0, 2.12, .06); m.box(6.6, .14, .24, AHSAP, 0, 5.18, .06); m.box(6.2, 1.2, .03, "#E9A83A", 0, 3.9, .14); m.lathe([(0, .55), (.03, .55)], "#F6E2B0", 1.6, 4.1, .16, 14, "z"); m.prism([(-3.1, 2.35), (3.1, 2.35), (3.1, 3.4), (1.8, 3.9), (.6, 3.3), (-.8, 4.3), (-2.0, 3.6), (-3.1, 3.9)], .03, OR, "z", .18); m.prism([(-3.1, 2.35), (3.1, 2.35), (3.1, 2.9), (.2, 3.0), (-1.8, 2.7), (-3.1, 3.0)], .03, "#8A3E26", "z", .21); [m.tube([(x, 5.2, .1), (x, 5.5, .5)], .03, DARK, 4) or m.box(.3, .12, .2, DARK, x, 5.46, .55) for x in (-2, 0, 2)]; return m
def neon_ok(): m = S("neon_ok", "Işıklı ok tabelası", 1500, "topple"); m.cyl(.14, 5.6, WHITE, 0, 0, 0, 8); m.box(2.6, 1.6, .3, TURK, .2, 3.6, 0, .08); m.prism([(-1.4, 5.3), (.6, 5.3), (.6, 4.9), (1.7, 5.7), (.6, 6.5), (.6, 6.1), (-1.4, 6.1)], .3, "#C8332B", "z", -.15, .05); [m.blob(.08, "#FFE08A", x, y, .17, 0, 0) for x, y in ((-1.2, 5.45), (-.7, 5.45), (-.2, 5.45), (.3, 5.45), (-1.2, 5.95), (-.7, 5.95), (-.2, 5.95), (.3, 5.95), (.8, 5.3), (1.2, 5.6), (1.2, 5.85), (.8, 6.15))]; m.box(2.2, 1.2, .04, KIREC, .2, 3.8, .16); chev(m, 1.7, .6, .2, 4.1, .19, OR, 4, .03); return m
def uydu(): m = S("uydu", "Uydu anteni", 900); m.box(1.4, .4, 1.4, CONC); m.cyl(.14, 1.4, STEEL, 0, .4, 0, 8); dish(m, 0, 2.2, .1, 1.3, 20); return m
def jenerator_col(): m = S("jenerator_col", "Ayaklı ışık jeneratörü", 1400); m.box(1.9, 1.1, 1.1, OR, 0, .35, 0, .05); [m.box(1.0, .05, .03, INK, -.2, .6+.13*i, .56) for i in range(5)]; [m.lathe([(-.1, .28), (.1, .28)], INK, 0, .28, z, 10, "z", capcol=STEEL) for z in (-.6, .6)]; m.cyl(.07, 4.4, STEEL, .5, 1.4, 0, 7); m.box(1.5, .08, .08, STEEL, .5, 5.7, 0); [m.box(.5, .4, .2, INK, .5+x, 5.6+y, .12, .02) or m.box(.42, .32, .03, HEAD, .5+x, 5.64+y, .23) for x in (-.45, .45) for y in (0, .46)]; return m
def panel_sira():
    m = S("panel_sira", "Güneş panelleri", 900, "break")
    for x in (-1.8, 1.8): m.box(.14, 1.2, .14, STEEL, x, 0, 0); m.prism([(-1.0, 1.7), (1.0, .75), (1.04, .83), (-.96, 1.78)], 3.4, "#23406E", "x", x-1.7); [m.prism([(-.95, 1.77), (1.0, .845), (1.0, .86), (-.95, 1.785)], .05, "#9DB8DC", "x", x-1.7+3.4*k/5-.025) for k in range(1, 5)]
    return m
def tas_yigma(): m = S("tas_yigma", "Taş yol işareti", 700, "break"); y = 0; [m.blob(r, KIZIL, .04*(-1)**i, sum((.62, .5, .4, .3, .22)[:i])*.92+r*.42, 0, .14, 1, (1.2, .55, 1.1), flat=0) for i, r in enumerate((.62, .5, .4, .3, .22))]; flagpole(m, 0, 1.7, 0, 1.2, OR, .6, .4); return m
def bayrak_sirasi(): m = S("bayrak_col", "Etap bayrakları", 1500, "topple"); flagrow(m, 4, 1.8, 4.2, [OR, KIREC, TURK, YEL]); return m
def kano(): m = S("kaktus_saksi", "Saksıda kaktüsler", 1800, "break"); [m.lathe([(0, r*.7), (h, r), (h, r*.85), (h-.1, r*.85)], c, x, 0, z, 10, capcol="#6E4E34") for x, z, r, h, c in ((-1.0, 0, .45, .7, "#B8632F"), (.2, .1, .55, .6, TURK), (1.3, 0, .4, .8, "#B8632F"))]; saguaro(m, 1.6, .16, -1.0, 0, .6, kol=2); fici_kaktus(m, .42, .2, .1, .5); frenk(m, 1.3, 0, .7, .7, 7); return m
def rock_kapi(): m = S("kum_heykeli", "Kumdan yarış arabası", 1400, "break"); c = "#DDAA5E"; m.box(5.2, .4, 2.8, "#C78E52", 0, 0, 0, .1); m.prism([(-2.1, .4), (2.1, .4), (2.2, .9), (1.2, 1.15), (.5, 1.65), (-.8, 1.65), (-1.5, 1.2), (-2.1, 1.15)], 1.7, c, "z", -.85, .16); [m.lathe([(-.95, .42), (.95, .42)], shade(c, .88), x, .8, 0, 12, "z") for x in (-1.25, 1.3)]; m.prism([(-2.4, 1.55), (-1.6, 1.5), (-1.6, 1.62), (-2.4, 1.7)], 1.8, c, "z", -.9); birikinti(m, 6.4, 3.8, .35); return m
ALL = [at_basi, sondaj, boru_hatti, vana, depo_tank, variller, ruzgar_pompasi, telgraf, lamba_col, ok_tabelasi, rota_3, rota_6, rota_9, deve_levhasi, start_col, tas_kapi, balon_tak, kuyu, tezgah_hali, tezgah_baharat, tezgah_meyve, cadir_goc, gazebo_col, izleyici_kumul, izleyici_golge, izleyici_cati, kameraman_col, deve_kosum, deve_ikili, kemik_, kaburga, cit_, cit_kirik, kum_citi, lastik_dizi, saman_col, kasa_yigini, bidonlar, tekerlek_eski, telefon, posta, ilan, neon_ok, uydu, jenerator_col, panel_sira, tas_yigma, bayrak_sirasi, kano, rock_kapi]
