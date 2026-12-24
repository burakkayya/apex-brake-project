"""Kar binaları: dağ evi, kayak oteli, teleferik istasyonu, tomruk kulübe, gözlemevi … Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from kis import *
B = lambda k, t, lim=7000, tough="solid": M(k, t, "bina", tough, lim)
NAVY, TEAL, RUBY, OCHRE = "#1F3350", "#1F7A78", "#A5322B", "#D8962E"
def baca(m, x, y, z, w=.9, h=1.8): m.box(w, h, w, STONE, x, y, z, .04); m.box(w+.2, .16, w+.2, "#6D7278", x, y+h, z); m.cyl(.18, .4, "#4A4F55", x, y+h+.16, z, 7); cap(m, w*.5, w+.1, y+h+.15, x-w*.28, z, .14, .02)
def beams(m, W, y, h, z, col=LOGD, n=4): [m.box(.16, h, .10, col, -W/2+W*i/n, y, z) for i in range(n+1)]; [m.box(W+.16, .16, .10, col, 0, q, z) for q in (y, y+h-.16)]

def dag_evi():
    """Taş zeminli, geniş saçaklı ahşap dağ evi."""
    m = B("dag_evi", "Dağ evi", 9000); W, L = 9, 8; m.box(W, 2.7, L, "#80858C", 0, 0, 0)
    for i in (0, 1, 3):
        with face(m, W, L, i): stones(m, (W, L)[i % 2], 2.7)
    m.box(W+.3, 2.9, L+.3, LOG, 0, 2.7, 0); [m.box(W+.34, .05, L+.34, LOGD, 0, 2.7+.36*k, 0) for k in range(1, 8)]
    with m.at(z=L/2+.16):
        door(m, -2.7, 1.2, 2.2, "#4A2C1C"); [warm(m, x, .9, 1.1, 1.1, shut="#A5322B") for x in (.4, 2.9)]; balcony(m, 0, 2.75, 8.6, 1.3, LOGD, LOGD, "#8A5A30"); [warm(m, x, 3.55, 1.1, 1.5, shut="#2F5D50") for x in (-2.7, 0, 2.7)]; warm(m, 0, 6.25, 1.0, 1.1); cap(m, 8.5, .16, 3.82, 0, 1.18, .12, .03)
        [m.tube([(s*4.2, 2.7, .1), (s*4.2, 2.0, .1), (s*4.2, 2.72, 1.1)], .08, LOGD, 4) for s in (-1, 1)]
    for i in (1, 3):
        with face(m, W+.3, L+.3, i): [warm(m, x, 3.5, 1.0, 1.3, shut="#A5322B") for x in (-2.2, 2.2)]
    roof(m, W+.3, L+.3, 5.6, 3.1, "#4A3024", LOG, 1.2, 1.2, .2, .34); baca(m, 2.6, 6.9, -1.6); drift(m, 9, 1.4, .7, 0, L/2+.5); drift(m, 3, 1.2, .6, -3, -L/2-.3); return m

def kayak_oteli():
    m = B("kayak_oteli", "Kayak oteli", 16000); W, L = 18, 10; m.box(W, 3.4, L, "#7B8087", 0, 0, 0); m.box(W-.2, 9.6, L-.2, "#EFE4CE", 0, 3.4, 0)
    with m.at(z=L/2): 
        stones(m, 5.4, 3.3, -6.2); stones(m, 5.4, 3.3, 6.2); m.box(6.6, 3.1, .14, GLASSB, 0, 0, .05); [m.box(.14, 3.1, .2, LOGD, -3.3+1.1*i, 0, .1) for i in range(7)]; m.box(7.6, .3, 2.6, LOGD, 0, 3.1, 1.2); cap(m, 7.4, 2.4, 3.4, 0, 1.2, .3); [m.box(.3, 3.1, .3, LOGD, s*3.5, 0, 2.2) for s in (-1, 1)]; [warm(m, x, 1.0, 1.4, 1.4) for x in (-7.4, -5, 5, 7.4)]
        for j in range(3):
            y = 3.9+3.1*j; [balcony(m, x, y-.3, 3.2, 1.2, LOGD, LOGD, "#9A6535") for x in (-6.8, -2.3, 2.3, 6.8)]; [warm(m, x+d, y+.35, .95, 1.7, 0) for x in (-6.8, -2.3, 2.3, 6.8) for d in (-.75, .75)]; [cap(m, 3.1, .16, y+.62, x, 1.08, .10, .02) for x in (-6.8, -2.3, 2.3, 6.8)]
        beams(m, W-.2, 3.4, 9.6, 0, n=4)
    for i in (1, 3):
        with face(m, W-.2, L-.2, i): [warm(m, x, 4.4+3.1*j, 1.1, 1.5, shut="#2F5D50") for x in (-3, 0, 3) for j in range(3)]
    roof(m, L-.2, W-.2, 13.0, 4.0, "#4A3024", "#EFE4CE", 1.3, .9, .22, .40, front=False)
    for x in (-5.4, 5.4): m.box(3.4, 3.2, 4.4, "#EFE4CE", x, 13.0, 2.6); roof(m, 3.4, 4.2, 16.2, 1.6, "#4A3024", "#EFE4CE", .5, .4, .16, .28, x=x, z=2.7);
    [warm(m, x, 14.0, 1.2, 1.5) if 0 else window(m, x, 14.0, 1.2, 1.5, glass="#F2C46A") for x in ()]
    with m.at(z=4.82): [warm(m, x, 14.1, 1.2, 1.5) for x in (-5.4, 5.4)]
    m.box(2.6, 5.6, 2.6, "#EFE4CE", 0, 15.4, 0); m.rings([[(x*1.9, 21, z*1.9) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))], [(x*.1, 25, z*.1) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]], KAR[0]); m.box(3.0, .2, 3.0, LOGD, 0, 20.9, 0); m.lathe([(0, .95), (.12, .9)], WHITE, 0, 19, 1.3, 16, "z"); m.box(.08, .7, .04, DARK, 0, 19, 1.44); m.box(.5, .08, .04, DARK, .2, 19, 1.44)
    baca(m, -7.4, 15, -1.6, 1.1, 2.6); baca(m, 7.4, 15, -1.6, 1.1, 2.6); drift(m, 5, 1.6, .8, -6.4, L/2+.6); drift(m, 5, 1.6, .8, 6.4, L/2+.6); return m

def teleferik_istasyon():
    m = B("teleferik_istasyon", "Teleferik istasyonu", 9000); m.box(13, 4.4, 9, "#B4BAC0", 0, 0, -.5, .1); stones(m, 13, 1.4, 0, 0, 4.06); m.box(13.6, .4, 9.8, NAVY, 0, 4.4, -.4, .06)
    for x in (-5, 5): m.box(.7, 4.6, .8, "#8C949B", x, 4.8, 3.4); m.box(.7, 4.6, .8, "#8C949B", x, 4.8, -3.6)
    m.prism([(-5.2, 9.2), (5.4, 9.8), (5.4, 10.2), (-5.2, 9.7)], 12.4, RUBY, "x", -6.2, .04); m.prism([(-4.9, 9.72), (5.2, 10.22), (5.0, 10.6), (-4.8, 10.15)], 12.0, KAR[0], "x", -6.0); m.box(12.2, 4.4, .16, GLASSB, 0, 4.8, -3.9)
    m.lathe([(-.18, 2.7), (-.08, 2.9), (.08, 2.9), (.18, 2.7), (.10, 2.2), (-.10, 2.2)], [RUBY, YEL, RUBY, "#8C949B", "#8C949B"], 0, 8.4, 0, 22); m.cyl(.35, 3.8, STEEL, 0, 5.6, 0, 10); [m.box(4.8, .12, .24, "#8C949B", 0, 8.3, 0) if i == 0 else m.box(.24, .12, 4.8, "#8C949B", 0, 8.3, 0) for i in (0, 1)]
    for s in (-1, 1): m.tube([(s*2.8, 8.4, 0), (s*2.8, 8.6, 6.4)], .05, DARK, 5)
    kabin(m, 2.8, 4.95, 4.6, RUBY); kabin(m, -2.8, 4.95, 1.0, OCHRE)
    with m.at(z=4.12): door(m, 0, 2.4, 2.7, "#22303F"); [warm(m, x, 1.6, 1.8, 1.5, bars=2) for x in (-4.4, 4.4)]
    for i in range(8): m.box(1.8, .2, .5, "#9AA1A8", -7.6, .56*i, 3.4-.55*i)
    m.tube([(-8.5, 1.0, 3.6), (-8.5, 5.4, -.7)], .05, YEL, 5); m.tube([(-6.75, 1.0, 3.6), (-6.75, 5.4, -.7)], .05, YEL, 5); railing(m, -6.4, 6.4, 4.8, 4.4, 1.0, YEL, 26); [kisi(m, x, 3.4, 4.8, arm=a) for x, a in ((-1.2, 0), (.2, 1), (1.4, 0))]; drift(m, 12, 1.4, .6, 0, 4.8); return m
def kabin(m, x, y, z, col):
    """Teleferik kabini; y taban."""
    with m.at(x, y, z): m.box(1.9, .8, 2.2, col, 0, 0, 0, .14); m.box(1.84, 1.0, 2.14, GLASSB, 0, .8, 0, .05); [m.box(.12, 1.0, .12, col, a*.92, .8, b*1.06) for a in (-1, 1) for b in (-1, 0, 1)]; m.box(1.9, .2, 2.2, col, 0, 1.8, 0, .06); cap(m, 1.6, 1.9, 2.0, 0, 0, .14, .02); m.tube([(0, 2.0, 0), (0, 3.4, 0)], .06, STEEL, 5); m.box(.3, .16, .8, STEEL, 0, 3.4, 0, .03); m.box(1.96, .12, 2.26, WHITE, 0, .34, 0)

def kulube():
    m = B("kulube", "Tomruk kulübe", 5200, "break"); logs(m, 6, 5, .3, 2.7); m.box(6.8, .3, 7.4, "#8A5A30", 0, 0, .8); 
    with m.at(z=2.52): door(m, -1.3, 1.1, 2.0, RUBY, y=.3); warm(m, 1.3, 1.15, 1.2, 1.1, shut="#2F5D50")
    with face(m, 6, 5, 1): warm(m, 0, 1.2, 1.1, 1.1)
    [m.cyl(.11, 2.6, LOGD, x, .3, 4.2, 7) for x in (-3.1, 3.1)]; railing(m, .2, 3.1, .3, 4.2, .9, LOGD, 9); roof(m, 5, 6, 3.0, 2.1, "#4A3024", LOG, .5, .5, front=False); m.prism([(2.6, 3.1), (4.9, 2.65), (4.9, 2.85), (2.6, 3.35)], 6.8, "#4A3024", "x", -3.4); m.prism([(2.7, 3.36), (4.8, 2.88), (4.7, 3.10), (2.8, 3.60)], 6.6, KAR[0], "x", -3.3)
    baca(m, 2.0, 3.6, -.9, .8, 2.0); [m.cyl(.13, .9, "#C99A5E", -3.9+.0*i, .13+.25*(i//4), -1.4+.27*(i % 4)+.13*((i//4) % 2), 7, axis="x", capcol="#E3B77C") for i in range(11)]; drift(m, 6, 1.2, .55, 0, -2.9); skis(m, 2.6, .3, 2.75, YEL); return m

def ikiz_ev():
    m = B("ikiz_ev", "Kırmızı ve sarı kasaba evleri", 9000)
    for x, w, c, h, s in ((-4.1, 7.2, "#B23A2C", 5.4, "#F3EDE0"), (3.7, 7.6, "#D9A03A", 6.2, "#2F5D50")):
        with m.at(x=x):
            m.box(w, .7, 7.2, "#7B8087"); m.box(w-.2, h, 7, c, 0, .7, 0); [m.box(.2, h, .2, "#F3EDE0", a*(w/2-.1), .7, 3.5) for a in (-1, 1)]; [m.box(w-.18, .04, 7.02, shade(c, .84), 0, .7+.45*k, 0) for k in range(1, int(h/.45))]
            with m.at(z=3.52): door(m, -w*.27, 1.1, 2.1, "#2B3E52", y=.7, steps=0); m.box(1.7, .7, 1.0, "#9AA1A8", -w*.27, 0, .5); [warm(m, a*w, 1.5, 1.1, 1.3, shut=s) for a in (.06, .32)]; [warm(m, a*w, 4.2, 1.0, 1.3, shut=s) for a in (-.3, 0, .3)]; warm(m, 0, h+1.35, .9, 1.0); m.prism([(0, 3.4), (1.2, 3.0), (1.2, 3.16), (0, 3.6)], 2.0, "#4A3024", "x", -w*.27-1.0); m.prism([(.05, 3.6), (1.15, 3.18), (1.1, 3.36), (.05, 3.82)], 1.9, KAR[0], "x", -w*.27-.95)
            roof(m, w-.2, 7, h+.7, 2.7, "#3A4148", c, .5, .5); baca(m, w*.24, h+1.9, -1.4)
    drift(m, 5, 1.2, .5, 2.4, 4.0); drift(m, 3, 1.2, .5, -6, 4.0); return m

def kahve_evi():
    m = B("kahve_evi", "Yamaç kahvesi", 9000); m.box(11, 3.4, 6.4, "#8A5A30", 0, .4, -1); m.box(12, .4, 10.4, "#9A6A3C", 0, 0, .6); [m.box(11.02, .04, 6.42, "#6E4626", 0, .4+.38*k, -1) for k in range(1, 9)]
    with m.at(z=2.2): m.box(6.4, 2.6, .10, "#F2C46A", -1.6, .7, .04); [m.box(.12, 2.6, .18, "#F3EDE0", -4.8+1.28*i, .7, .1) for i in range(6)]; [m.box(6.5, .12, .18, "#F3EDE0", -1.6, y, .1) for y in (.65, 2.2, 3.25)]; door(m, 3.6, 1.3, 2.3, TEAL, y=.4); awning(m, -1.6, 3.7, 6.8, 1.4, .5, TEAL, WHITE)
    roof(m, 6.4, 11, 3.8, 1.9, "#3A4148", "#8A5A30", .7, .6, front=False, z=-1); baca(m, -3.6, 4.6, -1.8, 1.0, 2.0); R = m.rnd
    for x, z, c in ((-4.4, 4.2, RUBY), (-1.2, 4.6, OCHRE), (2.2, 4.3, RUBY)):
        m.cyl(.05, .75, STEEL, x, .4, z, 6); m.cyl(.62, .07, "#D8A868", x, 1.15, z, 12); m.cyl(.035, 2.3, STEEL, x, .4, z, 6); m.lathe([(0, 1.35), (.10, 1.3), (.62, .06)], c, x, 2.6, z, 8); m.lathe([(.12, 1.18), (.30, .95), (.76, .05)], KAR[0], x, 2.62, z, 8); [kisi(m, x+s*1.0, z, .4, ry=-90*s) for s in (-1, 1)]; m.cyl(.05, .1, WHITE, x+.2, 1.22, z+.1, 7)
    railing(m, -5.9, 5.9, .4, 5.7, .95, "#6E4626", 30); cap(m, 11.6, .12, 1.36, 0, 5.7, .09, .03); return m

def kayak_kiralama():
    m = B("kayak_kiralama", "Kayak kiralama", 8000); W = 9; m.box(W, 3.6, 7, "#D6DDE2", 0, 0, 0); stones(m, W, .9, 0, 0, 3.55)
    with m.at(z=3.52): shopfront(m, W-.4, 0, 3.4, NAVY, (YEL, NAVY, 6), None, .28, "#F2C46A")
    m.box(W+.4, .3, 7.4, LOGD, 0, 3.6, 0); m.box(W-.4, 2.6, 6.6, LOG, 0, 3.9, 0); [m.box(W-.36, .04, 6.64, LOGD, 0, 3.9+.4*k, 0) for k in range(1, 7)]
    with m.at(z=3.32): [warm(m, x, 4.6, 1.1, 1.3, shut=NAVY) for x in (-2.8, 0, 2.8)]
    roof(m, W-.4, 6.6, 6.5, 2.5, "#3A4148", LOG, .7, .7); m.box(4.2, .1, .1, LOGD, -2.3, 1.35, 4.4); [m.box(.1, 1.4, .1, LOGD, x, 0, 4.4) for x in (-4.4, -.2)]; [skis(m, -4.1+.6*i, 0, 4.7, [RED, YEL, "#2C64B8", TEAL, "#E2702A", WHITE][i], 1.85, 10, i % 2 == 0) for i in range(6)]
    with m.at(3.3, 7.3, 3.95, rz=24): m.box(.3, 2.6, .08, RED, 0, -1.3, 0, .03); m.box(.34, .5, .12, DARK, 0, -.3, 0)
    with m.at(3.3, 7.3, 4.05, rz=-24): m.box(.3, 2.6, .08, YEL, 0, -1.3, 0, .03); m.box(.34, .5, .12, DARK, 0, -.3, 0)
    drift(m, 3, 1.0, .5, 3.4, 4.3); return m

def buz_sarayi():
    """Buz otel: kristal kuleler, kemerli giriş."""
    m = B("buz_sarayi", "Buz sarayı", 5200, "break"); R = m.rnd; n = 14
    m.lathe([(0, 6.4), (1.6, 6.3), (3.4, 5.2), (4.8, 3.4), (5.5, 1.2), (5.6, .1)], [KAR[0], KAR[1], KAR[0], BUZ[0], KAR[0]], 0, 0, -1.5, n)
    m.prism([(-2.4, 0), (-2.4, 2.4), (-1.5, 3.8), (0, 4.4), (1.5, 3.8), (2.4, 2.4), (2.4, 0), (1.5, 0), (1.5, 2.2), (.9, 3.0), (0, 3.4), (-.9, 3.0), (-1.5, 2.2), (-1.5, 0)], 1.4, BUZ[0], "z", 4.2, .06); m.box(3.0, 3.4, .2, "#2A5F86", 0, 0, 4.3)
    for x, z, h, r in ((-5.2, 2.4, 7.5, 1.1), (5.2, 2.4, 6.6, 1.0), (-3.6, -4.8, 9.6, 1.2), (3.8, -4.6, 8.6, 1.1)):
        with m.at(x, 0, z): m.rings([[(k*r*math.cos(2*math.pi*(i+t)/6), y, -k*r*math.sin(2*math.pi*(i+t)/6)) for i in range(6)] for y, k, t in ((0, 1.25, 0), (h*.35, 1.0, .1), (h*.74, .86, .2), (h, .05, .25))], [BUZ[1], BUZ[0], KAR[0]], capcol=BUZ[1])
    for i in range(10): a = 2*math.pi*i/10+.3; m.blob(.8, BUZ, 6.3*math.cos(a), .1, -1.5+6.3*math.sin(a), .1, 0, (1, .9, 1), flat=0) if abs(math.sin(a)-.95) > .15 else None
    [m.box(.9, .9, .9, BUZ[i % 2], x, .0, 6.6, .06) or m.lathe([(0, .16), (.35, .05)], "#F2C46A", x, .92, 6.6, 6) for i, x in enumerate((-3.4, 3.4))]; m.box(2.4, .05, 3.6, "#A5322B", 0, .0, 7.0); return m

def can_kulesi():
    m = B("can_kulesi", "Kasaba çan kulesi", 6500); stones(m, 4.4, 4.2, 0, 0, 2.2); m.box(4.4, 9, 4.4, "#E9E2D2", 0, 0, 0); m.box(4.8, .3, 4.8, LOGD, 0, 9, 0)
    for i in range(4):
        with face(m, 4.4, 4.4, i): m.lathe([(0, 1.15), (.10, 1.1)], WHITE, 0, 7.4, .02, 18, "z"); m.lathe([(0, 1.25), (.06, 1.25)], LOGD, 0, 7.4, .0, 18, "z"); m.box(.09, .8, .04, DARK, 0, 7.4, .13); m.box(.6, .09, .04, DARK, .25, 7.36, .13); window(m, 0, 4.4, .8, 1.3, glass="#F2C46A")
    [m.box(.45, 2.6, .45, "#E9E2D2", s*1.85, 9.3, t*1.85) for s in (-1, 1) for t in (-1, 1)]; m.box(4.6, .3, 4.6, LOGD, 0, 11.9, 0); m.lathe([(0, .9), (.2, .85), (.9, .5), (1.2, .2)], OCHRE, 0, 10.0, 0, 12); m.tube([(-1.8, 11.4, 0), (1.8, 11.4, 0)], .09, LOGD, 5)
    q = lambda k, y: [(x*k, y, z*k) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; m.rings([q(2.9, 12.1), q(1.5, 13.6), q(.08, 18.6)], ["#3E6A5E", "#3E6A5E"]); m.rings([q(2.75, 12.36), q(1.62, 13.72), q(.9, 15.8), q(.5, 16.4)], [KAR[0], KAR[0], KAR[1]]); m.cyl(.05, 1.2, YEL, 0, 18.5, 0, 5); m.blob(.18, YEL, 0, 19.7, 0, 0, 1)
    with m.at(z=2.22): door(m, 0, 1.6, 2.6, "#4A2C1C", y=0)
    drift(m, 5, 1.3, .6, 0, 2.6); return m

def servis_garaji():
    m = B("servis_garaji", "Ralli servis garajı", 9000); W = 15; m.box(W, 4.6, 8, "#39434E", 0, 0, -.5); m.box(W+.4, .5, 8.6, "#CE1620", 0, 4.6, -.4, .05); cap(m, W, 8.2, 5.1, 0, -.4, .4)
    for i in range(3):
        x = -4.8+4.8*i; m.box(4.0, 3.6, .1, "#F2C46A" if i == 1 else "#C8CFD5", x, 0, 3.52); [m.box(4.0, .05, .05, "#8C949B", x, .6*k, 3.59) for k in range(1, 6)] if i != 1 else [m.box(3.4, .05, 2, "#5B636B", x, .02, 4.6), m.box(1.2, 1.1, .5, "#CE1620", x-1.2, 0, 4.0, .04), m.box(.05, 1.0, .4, STEEL, x+1.3, 0, 4.1)]; [m.box(.24, 4.6, .3, "#F4F5F7", x+s*2.2, 0, 3.6) for s in (-1, 1)]; m.box(3.6, .5, .08, ["#F6C21C", "#8FD3EE", "#F08A1C"][i], x, 3.8, 3.62)
    for k in range(4): m.lathe([(0, .34), (.26, .34)], "#24262B", 6.6, .27*k, 4.4, 12, capcol="#C9CED4"); m.lathe([(0, .34), (.26, .34)], "#24262B", -6.7, .27*k, 4.2, 12, capcol="#C9CED4") if k < 3 else None
    flagrow(m, 5, 3.4, 2.6, y=5.3, z=3.2); acunit(m, -4, 5.4, -2); [kisi(m, x, 5.3, ry=r, top="#CE1620") for x, r in ((-.8, 30), (1.0, -40))]; drift(m, 4, 1.2, .6, 6, -4.6); return m

def kar_hangari():
    m = B("kar_hangari", "Kar aracı hangarı", 5200); n = 12; P = [(6.2*math.cos(math.pi*i/n), 5.4*math.sin(math.pi*i/n)) for i in range(n+1)]; m.prism(P, 12, "#A9B4BC", "z", -7.6); 
    for q in range(6): m.prism([(1.012*x, 1.02*y) for x, y in P], .24, "#8C98A1", "z", -7.4+2.2*q)
    m.prism([(3.7*math.cos(math.pi*(i+.5)/9)*1.18, 5.5+.0+.6*math.sin(math.pi*(i+.5)/9)-.55*abs(math.cos(math.pi*(i+.5)/9))**2*2.2) for i in range(9)], 11.4, KAR[0], "z", -7.3)
    m.box(7.4, 3.9, .16, "#CE1620", 0, 0, 4.44); [m.box(7.4, .06, .06, "#8E1218", 0, .55*k, 4.55) for k in range(1, 7)]; [m.box(.2, 4.0, .3, WHITE, s*3.8, 0, 4.5) for s in (-1, 1)]; m.box(7.8, .3, .3, WHITE, 0, 3.95, 4.5); [m.box(.8, .3, .1, YEL if i % 2 else DARK, -3.2+.8*i, 4.3, 4.5) for i in range(9)]
    [m.lathe([(0, .28), (.02, .30), (.88, .29)], c, x, 0, 5.0, 12) for x, c in ((5.0, "#2C64B8"), (5.6, YEL))]; drift(m, 12, 1.8, 1.1, -6.6, -1.6, n=3); drift(m, 3, 1.4, .8, 6.8, -3); lattice(m, 4.8, -4, 8, .5); return m

def gozlemevi():
    m = B("gozlemevi", "Dağ gözlemevi", 5200); m.box(9, 3.2, 7.4, "#DDE2E6", 0, 0, 0, .08); stones(m, 9, 1.0, 0, 0, 3.7); m.box(9.4, .3, 7.8, NAVY, 0, 3.2, 0); cap(m, 8.6, 7.0, 3.5, 0, 0, .3); m.lathe([(0, 3.1), (2.6, 3.0)], "#C6CDD3", 0, 3.4, 0, 18); m.lathe([(0, 3.3), (.3, 3.3)], NAVY, 0, 5.9, 0, 18)
    m.lathe([(0, 3.15), (1.2, 2.9), (2.2, 2.2), (2.9, 1.2), (3.15, .1)], [WHITE, "#E3E9EE", WHITE, KAR[0]], 0, 6.2, 0, 18)
    with m.at(0, 6.3, 0, rx=-42): m.box(1.1, .5, 3.35, "#24303C", 0, -.25, 1.65); m.cyl(.36, 3.0, "#C9CED4", 0, .1, 1.0, 12, axis="z", capcol=GLASSB); m.cyl(.42, .5, YEL, 0, .1, 3.5, 12, axis="z", capcol=GLASSB)
    with m.at(z=3.78): door(m, -2.8, 1.2, 2.2, "#22303F"); [warm(m, x, 1.2, 1.3, 1.2) for x in (.2, 2.6)]
    lattice(m, 4.0, -2.6, 5, .5, y=3.4); dish(m, -3.6, 3.6, 2.2, .9, 30); drift(m, 8, 1.3, .6, 0, 4.3); return m

def hava_istasyonu():
    m = B("hava_istasyonu", "Meteoroloji istasyonu", 4600); [m.box(.3, 1.6, .3, STEEL, x, 0, z) for x in (-3.4, 0, 3.4) for z in (-2, 2)]; m.box(8, .3, 5, "#8C949B", 0, 1.6, 0); m.box(7, 2.8, 4, "#E2702A", 0, 1.9, 0, .25); m.box(7.06, .5, 4.06, WHITE, 0, 2.9, 0, .2); cap(m, 6.4, 3.4, 4.7, 0, 0, .3)
    with m.at(z=2.0): door(m, -2.2, 1.0, 2.0, NAVY, y=1.95); [warm(m, x, 2.75, 1.0, 1.0, bars=0) for x in (.2, 2.1)]
    for i in range(6): m.box(1.1, .1, .3, STEEL, -2.2, .27*i, 4.1-.3*i)
    railing(m, -1.4, 3.9, 1.9, 2.45, .9, YEL, 12); m.cyl(.07, 6, STEEL, 2.8, 4.7, -.8, 6); spin(m, "anemometre", (2.8, 10.6, -.8), (0, 1, 0), 1.0, lambda m: [m.tube([(2.8, 10.6, -.8), (2.8+.7*math.cos(a), 10.6, -.8+.7*math.sin(a))], .025, DARK, 4) or m.blob(.15, RED, 2.8+.75*math.cos(a), 10.6, -.8+.75*math.sin(a), 0, 1) for a in (0, 2.09, 4.19)])
    m.box(1.4, .06, .06, STEEL, 2.8, 9.4, -.8); m.lathe([(0, .5), (.7, .8), (1.4, .75), (1.9, .1)], WHITE, -2.2, 4.7, -.6, 12); solar(m, .6, 4.9, .4, 2); drift(m, 7, 1.6, .6, 0, 0); return m

def tribun_kar():
    m = B("tribun_kar", "Kar tribünü", 15000, "break"); W = 14; m.box(W, 1.6, .4, "#CE1620", 0, 0, 3.0); chev(m, W-1, .9, 0, .4, 3.22, WHITE, 9); R = m.rnd
    for r in range(6):
        y, z = 1.6+.45*r, 2.4-.95*r; m.box(W, y, .99, KAR[1 if r % 2 else 0], 0, 0, z, .04)
        for i in range(19):
            if R.random() < .62: kisi_otur(m, -W/2+.6+i*(W-1.2)/18, y, z)
    [m.cyl(.12, 7.2, LOGD, x, 0, -3.4, 7) for x in (-6.6, -2.2, 2.2, 6.6)]; m.prism([(-3.9, 7.4), (2.6, 6.8), (2.6, 7.0), (-3.9, 7.62)], W+.8, "#4A3024", "x", -W/2-.4); m.prism([(-3.8, 7.62), (2.5, 7.02), (2.4, 7.34), (-3.7, 7.98)], W+.5, KAR[0], "x", -W/2-.25); [m.cyl(.1, 6.8, LOGD, x, 0, 2.5, 7) for x in (-6.8, 6.8)]; flagrow(m, 5, 3.4, 2.4, y=7.6, z=-3.4); drift(m, 13, 1.2, .6, 0, 3.6); return m
def kisi_otur(m, x, y, z):
    R = m.rnd; c = R.choice(["#C8332B", "#F08A1C", "#2C64B8", "#0E6B5C", "#F2B91E", "#7A2E4A", "#2B2F35"]); m.box(.46, .56, .32, c, x, y, z, .05); m.box(.38, .18, .42, "#22262C", x, y, z+.26); m.box(.22, .22, .22, R.choice(SKIN), x, y+.58, z); m.box(.26, .14, .26, R.choice(["#F3F1EC", "#C8332B", "#2C64B8", "#F2B91E"]), x, y+.76, z, .03)
    if R.random() < .25: [m.box(.12, .44, .12, c, x+s*.27, y+.45, z+.05) for s in (-1, 1)]

def etap_merkezi():
    m = B("etap_merkezi", "Etap merkezi", 8000); m.box(14, 3.4, 8, "#2C3A48"); m.box(12.6, 2.4, .1, "#F2C46A", 0, .5, 4.04); [m.box(.12, 2.6, .2, WHITE, -6.3+1.4*i, .4, 4.1) for i in range(10)]; m.box(15.4, .4, 10, LOGD, 0, 3.4, .6, .05); cap(m, 15, 9.6, 3.8, 0, .6, .34)
    m.box(9, 3.0, 6.4, "#E6EBEF", 2, 3.8, -.4); m.box(8, 1.9, .1, GLASSB, 2, 4.4, 2.84); [m.box(.1, 1.9, .16, "#2C3A48", -2+1.0*i, 4.4, 2.88) for i in range(9)]; m.prism([(-4.2, 6.8), (3.6, 7.5), (3.6, 7.8), (-4.2, 7.1)], 10, "#CE1620", "x", -3); m.prism([(-4.0, 7.12), (3.4, 7.78), (3.3, 8.1), (-3.9, 7.45)], 9.7, KAR[0], "x", -2.85)
    m.box(3.0, 9.4, .5, "#CE1620", -5.4, 0, 4.4, .06); [m.box(.5, 7.6, .06, WHITE, -5.9+.5*2*i, .9, 4.68) for i in range(2)]; m.lathe([(0, 1.0), (.1, .95)], WHITE, -5.4, 8.3, 4.66, 18, "z"); m.box(.1, .7, .05, DARK, -5.4, 8.3, 4.78); door(m, 0, 2.0, 2.5, "#22303F", y=0) if 0 else None
    with m.at(z=4.1): door(m, 1.4, 2.0, 2.5, "#CE1620")
    lattice(m, 5.2, -2, 6, .6, y=7.2); dish(m, 3.4, 7.6, -1, 1.0, 20); flagrow(m, 3, 2.2, 5, x0=3.2, z=6) if 0 else [flagpole(m, x, 0, 6.4, 5, c) for x, c in ((3.4, RED), (5.4, YEL), (7.4, "#2C64B8"))]; drift(m, 4, 1.2, .5, -3, 4.9); return m

def ucgen_ev():
    m = B("ucgen_ev", "Üçgen dağ evi", 4200); W, H, L = 7.4, 7.6, 7; m.box(W+1.2, .5, L+3, "#8A5A30", 0, 0, .8); m.prism([(-W/2+.3, .5), (W/2-.3, .5), (0, H)], L-.8, "#C98F52", "z", -L/2+.2)
    m.prism([(-W/2-.2, .4), (-W/2+.3, .4), (0, H-.5), (W/2-.3, .4), (W/2+.2, .4), (0, H+.4)], L+.8, "#3A4148", "z", -L/2-.2); m.prism([(-W/2-.1, 1.4), (0, H+.42), (W/2+.1, 1.4), (W/2+.22, 1.6), (0, H+.86), (-W/2-.22, 1.6)], L+.4, KAR[0], "z", -L/2)
    with m.at(z=L/2-.58): m.prism([(-2.0, 3.6), (2.0, 3.6), (0, 6.9)], .06, "#F2C46A", "z", 0); m.box(4.2, .18, .14, WHITE, 0, 3.5, .05); m.box(.12, 3.2, .14, WHITE, 0, 3.6, .05); m.tube([(-2.05, 3.6, .06), (0, 7.0, .06), (2.05, 3.6, .06)], .08, WHITE, 4); door(m, 0, 1.2, 2.2, TEAL, y=.5); [warm(m, s*1.9, 1.3, 1.0, 1.2) for s in (-1, 1)]
    railing(m, -4.1, 4.1, .5, 5.1, .9, LOGD, 20); cap(m, 8.2, .14, 1.44, 0, 5.1, .1, .02); baca(m, 1.7, 4.6, -1.8, .8, 3.0); drift(m, 3, 1.4, .8, -4.2, 0); drift(m, 3, 1.4, .8, 4.2, -1); return m

def ambar():
    m = B("ambar", "Kırmızı ambar", 6000, "break"); W, L = 9, 10; m.box(W, 4.4, L, "#A8322A", 0, 0, 0); [m.box(.07, 4.4, .05, "#8A2620", -W/2+.6*i, 0, L/2+.01) for i in range(1, 15)]; s = [(-W/2, 4.4), (W/2, 4.4), (W/2-1.5, 7.0), (0, 8.5), (-W/2+1.5, 7.0)]; m.prism(s, L, "#A8322A", "z", -L/2)
    o = [(-W/2-.5, 3.9), (-W/2+1.3, 7.1), (0, 8.75), (W/2-1.3, 7.1), (W/2+.5, 3.9)]; m.prism(o+[(x*1.03, y+.24) for x, y in o[::-1]], L+1.2, "#3A4148", "z", -L/2-.6); m.prism([(x*.99, y+.26) for x, y in o]+[(x*.97, y+.62) for x, y in o[::-1]], L+.9, KAR[0], "z", -L/2-.45)
    with m.at(z=L/2+.02):
        m.box(3.8, 3.6, .1, "#C23E34", 0, 0, .05); [m.tube([(a, .1, .13), (b, 3.5, .13)], .08, WHITE, 4) for a, b in ((-1.8, -.1), (-.1, -1.8), (.1, 1.8), (1.8, .1))]; [m.box(.14, 3.6, .14, WHITE, x, 0, .09) for x in (-1.9, 0, 1.9)]; [m.box(3.9, .14, .14, WHITE, 0, y, .09) for y in (0, 3.55)]; m.box(1.6, 1.5, .12, WHITE, 0, 5.2, .05); m.box(1.3, 1.2, .14, "#4A3024", 0, 5.35, .06); [warm(m, s*3.3, 1.7, .9, 1.0) for s in (-1, 1)]
    m.box(.2, .2, 1.6, LOGD, 0, 8.0, L/2+.7); [m.lathe([(-.5, .55), (.5, .55)], "#D9B45C", x, .55, 6.2, 12, "x", capcol="#C79A42") for x in (3.4,)]; m.cyl(1.4, 7.4, "#B9C1C7", 6.2, 0, -2, 14); m.lathe([(0, 1.45), (.7, 1.1), (1.3, .1)], KAR[0], 6.2, 7.4, -2, 14); drift(m, 4, 1.4, .7, -3, 5.4); return m

def bicki_atolyesi():
    m = B("bicki_atolyesi", "Kereste atölyesi", 8000, "break"); [m.box(.3, 4, .3, LOGD, x, 0, z) for x in (-6, -2, 2, 6) for z in (-3, 3)]; m.box(12.4, 3.8, .16, LOG, 0, 0, -3.1); m.box(.16, 3.8, 6, LOG, 6.1, 0, 0); roof(m, 6.2, 12.4, 4.0, 1.9, "#4A3024", LOG, .7, .6, front=False)
    m.box(5.6, .9, 1.4, "#8C949B", -2.6, 0, 0, .04); m.lathe([(-.03, .75), (.03, .75)], "#D5DADE", -1.6, 1.0, 0, 18, "z"); m.cyl(.36, 5.0, "#9A6A3C", -5.6, 1.28, .5, 9, axis="x", capcol="#E3B77C")
    for r, (n, y) in enumerate(((5, .3), (4, .84), (3, 1.38), (2, 1.92))): [m.cyl(.31, 5, ["#8A5A30", "#9A6A3C"][(i+r) % 2], -6.2, y, 5.8+.0-(i-(n-1)/2)*.62, 8, axis="x", capcol="#E3B77C") for i in range(n)]
    for k in range(6): m.box(3.6, .12, 1.6, ["#E3B77C", "#D4A468"][k % 2], 3.4, .1+.2*k, .6); [m.box(.1, .08, 1.6, "#8A5A30", x, .22+.2*k, .6) for x in (2.2, 4.6)]
    cap(m, 4.6, 1.2, 2.2, -3.7, 5.8, .2); m.blob(1.2, ["#E8C78F", "#DDB777", "#C99F5C"], 4.8, .1, 4.2, .08, 1, (1.2, .8, 1), flat=0); kisi(m, 1.0, 1.8, ry=-60, top="#E2702A"); return m

def igloo_koyu():
    m = B("igloo_koyu", "İglo köyü", 5200, "break")
    for x, z, r in ((-4, -1, 2.6), (3.2, .6, 2.2), (.2, -4.2, 2.0)):
        with m.at(x, 0, z):
            n = 14
            for j in range(5): a, b = math.pi/2*j/5, math.pi/2*(j+1)/5; m.lathe([(r*math.sin(a), r*math.cos(a)), (r*math.sin(b)-.03, r*math.cos(b)+.0 if j < 4 else .12)], KAR[j % 2], 0, 0, 0, n, ph=.5*(j % 2))
            m.prism([(1.0*math.cos(math.pi*i/8), 1.25*math.sin(math.pi*i/8)) for i in range(9)], 1.3, KAR[1], "z", r-.4); m.prism([(.62*math.cos(math.pi*i/8), .92*math.sin(math.pi*i/8)) for i in range(9)], .05, "#F2B45A", "z", r+.9)
    [m.cyl(.07, 1.3, LOGD, x, 0, 4.6, 6) or m.lathe([(0, .14), (.14, .2), (.4, .03)], "#FF9A2E", x, 1.3, 4.6, 6) for x in (-1.6, 1.0)]; skis(m, -1.0, 0, 2.0, RED); skis(m, 5.6, 0, 1.0, "#2C64B8"); m.box(1.6, .45, .5, "#C99A5E", 0, 0, 3.2, .03); drift(m, 10, 2, .5, 0, -5); return m
ALL = [dag_evi, kayak_oteli, teleferik_istasyon, kulube, ikiz_ev, kahve_evi, kayak_kiralama, buz_sarayi, can_kulesi, servis_garaji, kar_hangari, gozlemevi, hava_istasyonu, tribun_kar, etap_merkezi, ucgen_ev, ambar, bicki_atolyesi, igloo_koyu]
