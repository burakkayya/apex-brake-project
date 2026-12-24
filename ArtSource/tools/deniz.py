"""Kıyı parçaları (Sahil, Liman): tekne gövdesi, yelken, palmiye, şemsiye, şezlong, sörf tahtası, can simidi, iskele, hasır çatı, deniz kayası."""
from arazi import *
from halk import *
from kum import hurma
KUMR = ["#F2DEB2", "#EBD29E", "#F6E6C2", "#E2C78E"]; IS, IS2, KAZIK = "#C99C68", "#B08350", "#7A5A3E"; DENIZ, DENIZ2, KOPUK = "#2FA9B8", "#1F7F94", "#EAF8F8"; MERCAN, TURKU, LACI, HASIR = "#F0624A", "#22A6A6", "#1F3F6A", ["#D9B26A", "#C99C54", "#E4C484"]
def tekne(m, L, W, H, col, ic=IS, serit=WHITE, z=0, y=0, x=0, kic=.78, ax="z"):
    """Gövde: burun +Z (ya da +X), dip dar, ağız geniş. y su çizgisi altından başlar."""
    ry = 90 if ax == "x" else 0
    with m.at(x, y, z, ry=ry):
        S = [(-.5, kic*.62, kic, .04), (-.25, .78, 1.0, 0), (.10, .74, 1.0, 0), (.32, .46, .80, .06), (.45, .16, .42, .16), (.5, .02, .08, .26)]
        R = [[(-W/2*a, H*q, L*t), (W/2*a, H*q, L*t), (W/2*(a*.35+b*.65), H*.62, L*t), (W/2*b, H*(1+q*.55), L*t), (-W/2*b, H*(1+q*.55), L*t), (-W/2*(a*.35+b*.65), H*.62, L*t)] for t, a, b, q in S]
        m.rings(R, [[shade(col, .8), col, serit, ic, serit, col]]*(len(S)-1), capcol=col)
def yelken(m, h, w, c=WHITE, y=0, z=0, x=0, c2=None, on=True):
    """Direk, ana yelken ve flok (burun +Z)."""
    m.cyl(.05, h+.5, "#C9CED4", x, y, z, 6, r2=.03); m.box(.07, .07, w*.95, "#C9CED4", x, y+.75, z-w*.48); n = 4
    for i in range(n): a, b = i/n, (i+1)/n; g = lambda t: (z-.06-w*(1-t)*.96, y+.9+(h-.6)*t); P = [(z-.06, y+.9+(h-.6)*a), g(a), g(b), (z-.06, y+.9+(h-.6)*b)]; m.prism(P, .035, (c2 or c) if i in (1,) else c, "x", x+.05*(1-abs(a-.4)))
    on and m.prism([(z+.08, y+.8), (z+w*.72, y+.6), (z+.08, y+h*.82)], .03, c2 or c, "x", x-.05)
def semsiye(m, x=0, z=0, r=1.25, h=2.2, a=MERCAN, b=WHITE, y=0, n=10):
    m.cyl(.035, h, "#EDE7DA", x, y, z, 6); P = lambda q, yy: [(x+q*math.cos(2*math.pi*i/n), y+yy, z-q*math.sin(2*math.pi*i/n)) for i in range(n)]; m.rings([P(r*.96, h-.06), P(r, h-.02), P(r*.62, h+.26), P(.05, h+.42)], [[a if i % 2 else b for i in range(n)]]*3, capcol=shade(a, .8))
def sezlong(m, x=0, z=0, c=TURKU, ry=0, y=0):
    with m.at(x, y, z, ry=ry): m.box(.62, .06, 1.25, IS, 0, .28, .25); m.box(.56, .07, 1.2, c, 0, .34, .25, .02); m.prism([(-.36, .32), (-.98, .74), (-1.02, .68), (-.38, .24)], .58, c, "x", -.29); [m.box(.05, .3, .05, IS2, sx*.26, 0, z_) for sx in (-1, 1) for z_ in (-.3, .8)]
def havlu(m, x, z, a=YEL, b=WHITE, ry=0, w=.9, L=1.7):
    with m.at(x, 0, z, ry=ry): [m.box(w, .03, L/5, a if i % 2 == 0 else b, 0, .01, -L/2+L*(i+.5)/5) for i in range(5)]
def sorf(m, x, y, z, h=2.1, c=MERCAN, c2=WHITE, lean=0, ry=0, w=.29):
    with m.at(x, y, z, rx=lean, ry=ry): P = [(w*.50, 0), (w*.92, h*.12), (w, h*.4), (w*.86, h*.72), (w*.42, h*.94), (0, h), (-w*.42, h*.94), (-w*.86, h*.72), (-w, h*.4), (-w*.92, h*.12), (-w*.50, 0)]; m.prism(P, .06, c, "z", -.03, .02); m.box(.05, h*.86, .012, c2, 0, h*.05, .03); m.prism([(-w*.9, h*.42), (w*.96, h*.42), (w*.93, h*.58), (-w*.93, h*.58)], .012, c2, "z", .031)
def simit(m, x, y, z, r=.36, ax="z"): n = 12; [m.tube([(x+r*math.cos(a), y+r*math.sin(a), z) if ax == "z" else (x, y+r*math.sin(a), z+r*math.cos(a)) for a in [2*math.pi*(i+q)/n for q in (0, .5, 1)]], .085, "#E23B2A" if i % 3 == 0 else WHITE, 5) for i in range(n)]
def iskele(m, W, L, y=1.2, x=0, z=0, kaz=True, kork=False):
    """Kalaslı ahşap iskele (uzunluk z)."""
    n = max(4, round(L/.55)); [m.box(W, .10, L/n*.92, IS if i % 2 else "#BE9160", x, y, z-L/2+L*(i+.5)/n) for i in range(n)]; [m.box(.16, .2, L, IS2, x+s*W*.42, y-.2, z) for s in (-1, 1)]
    if kaz: k = max(2, round(L/3)+1); [m.cyl(.14, y+.35 if s else y, KAZIK, x+s*W*.47, 0, z-L/2+.3+(L-.6)*i/(k-1), 7, capcol=IS) for s in (-1, 1) for i in range(k)]
    if kork: [m.box(.09, .95, .09, WHITE, x+s*W*.46, y+.1, z-L/2+.2+(L-.4)*i/5) for s in (-1, 1) for i in range(6)]; [m.box(.08, .08, L, WHITE, x+s*W*.46, y+.98, z) for s in (-1, 1)]
def hasir(m, r, y, h=1.5, x=0, z=0, n=12, kat=2):
    """Hasır konik çatı: sarkan saçaklı katlar."""
    for k in range(kat): q = 1-.42*k; P = lambda s, yy, d=0: [(x+r*q*s*(1+(.05 if (i+k) % 2 else -.03)*(d > 0))*math.cos(2*math.pi*(i+k*.5)/n), y+yy-(.10 if (i % 2) and d else 0), z-r*q*s*(1+(.05 if (i+k) % 2 else -.03)*(d > 0))*math.sin(2*math.pi*(i+k*.5)/n)) for i in range(n)]; b = h*.42*k; m.rings([P(.90, b-.02), P(1, b-.10, 1), P(.94, b+.10), P(.03, b+h*(.62 if k < kat-1 else .70))], [[HASIR[(i+j) % 3] for i in range(n)] for j in range(3)], capcol=HASIR[1])
def dkaya(m, r, x=0, z=0, y=0, cols=("#A89A86", "#8C7F6E", "#C2B49C"), k=.9): m.blob(r, list(cols), x, y+r*k*.45, z, .20, 1, (1.15, k, 1), flat=y)
def palmiye(m, h=7, x=0, z=0, y=0, lean=1.0, ry=0, hc=True):
    """Tropik palmiye: yatık halkalı gövde, geniş kırık yapraklar, hindistan cevizleri."""
    R = m.rnd; a0 = math.radians(ry); P = [(x+lean*(t**1.7)*math.cos(a0), y+h*t, z+lean*(t**1.7)*math.sin(a0)) for t in [i/7 for i in range(8)]]; m.tube(P, [.32, .24, .21, .19, .18, .17, .16, .19], ["#B08A5E", "#A07A50"][0], 7); tx, ty, tz = P[-1]; n = 9
    for i in range(n):
        a = 2*math.pi*i/n+R.uniform(-.15, .15); L = h*.40*R.uniform(.9, 1.1); c, s = math.cos(a), math.sin(a); up = R.uniform(.10, .20)*(1 if i % 2 else 1.8); K = [(0, .02), (.30, up), (.66, up*.35), (1.0, -.42)]; W = (.04, .19, .16, .015); T = [(tx+c*q*L, ty+t*L, tz+s*q*L) for q, t in K]
        for sd in (-1, 1):
            E = [(p[0]-s*sd*w*L, p[1]-w*L*.42, p[2]+c*sd*w*L) for p, w in zip(T, W)]
            for j in range(3): Q = [T[j], T[j+1], E[j+1], E[j]] if sd < 0 else [E[j], E[j+1], T[j+1], T[j]]; m.rings([[(p[0], p[1]-.03, p[2]) for p in Q], Q], ["#6FA83A", "#578F2E", "#7FB845"][(i+j) % 3])
    hc and [m.blob(.17, "#8A5A30", tx+.26*math.cos(a), ty-.16, tz+.26*math.sin(a), .05, 0) for a in (.3, 2.3, 4.4)]
def marti(m, x, y, z, k=1, ry=0):
    with m.at(x, y, z, ry=ry, k=k): m.rings([[(a*w, .22+b*w, zz) for a, b in ngon(1, 6)] for zz, w in ((-.26, .03), (-.05, .10), (.14, .09), (.24, .06))], WHITE, capcol="#8A929B"); m.blob(.07, WHITE, 0, .34, .24, 0, 0); m.lathe([(0, .025), (.09, .005)], YEL, 0, .34, .29, 5, "z"); [m.tube([(s*.03, .14, 0), (s*.03, 0, .02)], .01, YEL, 3) for s in (-1, 1)]; m.box(.16, .03, .24, "#A9B1B8", 0, .29, -.08)
