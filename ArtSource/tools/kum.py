"""Çöl ve kurak yer parçaları: kerpiç duvar, kemerli açıklık, kubbe, kaktüs, hurma, çadır, kum birikintisi."""
from arazi import *
from halk import *
KER, KER2, KIREC, AHSAP, TURK = "#D9A566", "#C78E52", "#F0E2C6", "#7A4E2C", "#1F8A8F"
KAKT = ["#6E9A4A", "#557F3C", "#40652F", "#2F4D26"]
def birikinti(m, w, d, h, x=0, z=0, y=0, sub=1): m.blob(1, KUM, x, y+.01, z, .07, sub, (w/2, h, d/2), flat=y)
def kerpic(m, w, h, d, col=KER, x=0, y=0, z=0, sus=True, dik=.35, kiris=True):
    """Kerpiç kütle: pahlı kenar, geri çekik dam, dışarı çıkan kirişler."""
    m.rings([[(x+a*(w/2+q), y+t, z+b*(d/2+q)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for q, t in ((.10, 0), (0, h*.4), (-.04, h), (-.16, h+.12))], [shade(col, .94), col, col], capcol=shade(col, .86)); p = .26
    for s in (-1, 1): m.box(w-.1, dik, p, col, x, y+h, z+s*(d/2-p/2-.05), .06); m.box(p, dik, d-.1-2*p, col, x+s*(w/2-p/2-.05), y+h, z, .06)
    if kiris: n = max(2, int(w/1.3)); [m.cyl(.09, .42, AHSAP, x-w/2+w*(i+.5)/n, y+h-.42, z+d/2-.08, 6, axis="z", capcol="#B98A4E") for i in range(n)]
def kapi(m, x, w=1.2, h=2.2, col=TURK, y=0, z=0, cer=None):
    """Üstü yuvarlak ahşap kapı."""
    k = [(x-w/2, y), (x+w/2, y)]+[(x+w/2*math.cos(a), y+h-w/2+w/2*math.sin(a)) for a in [math.pi*i/6 for i in range(7)]]; b = w+.36; K = [(x-b/2, y), (x+b/2, y)]+[(x+b/2*math.cos(a), y+h-w/2+b/2*math.sin(a)) for a in [math.pi*i/6 for i in range(7)]]
    m.prism(K, .12, cer or KIREC, "z", z-.02); m.prism(k, .12, col, "z", z+.04); [m.box(.04, h*.8, .03, shade(col, .75), x+q*w, y+.08, z+.165) for q in (-.22, 0, .22)]; m.blob(.05, YEL, x+w*.34, y+h*.45, z+.19, 0, 0)
def pen(m, x, y, w=.8, h=1.0, col="#3B2A20", panjur=TURK, z=0):
    """Derin küçük pencere, ahşap lento, panjur."""
    m.box(w, h, .08, col, x, y, z); m.box(w+.4, .16, .16, AHSAP, x, y+h, z+.02); m.box(w+.2, .10, .18, KIREC, x, y-.10, z+.04)
    if panjur: [m.box(w*.46, h, .05, panjur, x+s*(w*.74), y, z+.05) for s in (-1, 1)]
def kubbe(m, r, x, y, z, col=KIREC, tepe=True, k=1.0, n=14): m.lathe([(r*k*math.sin(a), max(.03, r*math.cos(a))) for a in [math.pi/2*i/5 for i in range(6)]], [shade(col, .94+.03*i) for i in range(5)], x, y, z, n); tepe and (m.cyl(.05, .5, YEL, x, y+r*k-.02, z, 6), m.blob(.14, YEL, x, y+r*k+.5, z, 0, 1))
def kemerli(m, W, H, n, d, col, x=0, y=0, z=0, r=None, sut=.34):
    """n açıklıklı kemer dizisi (z ekseninde d kalın), önden bakınca gerçek boşluk."""
    s = W/n; r = r or s/2-sut/2
    for i in range(n):
        a0 = x-W/2+s*i; c = a0+s/2; yk = y+H-r-.35; A = [(c-r*math.cos(t), yk+r*math.sin(t)) for t in [math.pi*j/8 for j in range(9)]]
        for j in range(8): (p, q), (p2, q2) = A[j], A[j+1]; m.prism([(p, q), (p2, q2), (p2, y+H), (p, y+H)], d, col, "z", z)
    for i in range(n+1): c = x-W/2+s*i; w = s/2-r; a, b = max(x-W/2, c-w), min(x+W/2, c+w); m.box(b-a, H, d, col, (a+b)/2, y, z+d/2); m.box(b-a+.10, .14, d+.10, shade(col, .88), (a+b)/2, y+H-r-.42, z+d/2)
def saguaro(m, h=5, r=.32, x=0, z=0, y=0, kol=2, cols=KAKT, cic=True):
    R = m.rnd; n = 8
    def kolon(P, r):   # dilimli gövde
        m.tube(P, [r*.92]+[r]*(len(P)-2)+[r*.62], cols[1], n); m.blob(r*.68, cols, *P[-1], .04, 1, (1, .7, 1))
        for i in range(n): a = 2*math.pi*(i+.5)/n; [m.tube([(p[0]+math.cos(a)*r*.97, p[1], p[2]+math.sin(a)*r*.97), (q[0]+math.cos(a)*r*.97, q[1], q[2]+math.sin(a)*r*.97)], r*.07, cols[0], 3) for p, q in zip(P, P[1:]) if abs(p[0]-q[0])+abs(p[2]-q[2]) < .02 and q[1]-p[1] > r]
    kolon([(x, y, z), (x, y+h*.5, z), (x, y+h-r*.4, z)], r)
    for i in range(kol): s = 1 if i % 2 == 0 else -1; a = R.uniform(-.5, .5); dx, dz = s*math.cos(a), math.sin(a); yk = y+h*(.34+.13*i); L = h*(.36-.06*i); q = r*.70; kolon([(x+dx*r*.6, yk, z+dz*r*.6), (x+dx*r*2.4, yk+.02, z+dz*r*2.4), (x+dx*r*3.1, yk+r*1.2, z+dz*r*3.1), (x+dx*r*3.1, yk+L, z+dz*r*3.1)], q)
    if cic: [m.blob(r*.26, "#F3B6C4" if i % 2 else "#F6D24A", x+math.cos(a)*r*.6, y+h+r*.1, z+math.sin(a)*r*.6, .1, 0) for i, a in enumerate((0, 1.6, 3.1, 4.7))]
def fici_kaktus(m, r=.5, x=0, z=0, y=0, cic="#E8622A"):
    n = 12; pr = [(0, .72), (.25, .95), (.62, 1.0), (.98, .80), (1.18, .42)]; m.lathe([(a*r, b*r*.93) for a, b in pr], [KAKT[2], KAKT[1], KAKT[1], KAKT[0]], x, y, z, n, capcol="#E6D9A0"); [m.tube([(x+math.cos(a)*b*r*.97, y+q*r, z+math.sin(a)*b*r*.97) for q, b in pr], r*.06, "#D9D08A", 3) for a in [2*math.pi*i/n for i in range(n)]]; [m.blob(r*.16, cic, x+math.cos(a)*r*.28, y+r*1.22, z+math.sin(a)*r*.28, .1, 0) for a in (0, 1.3, 2.5, 3.8, 5.0)]
def frenk(m, x=0, z=0, y=0, k=1.0, n=9):
    """Yassı kollu kaktüs: her kol bir öncekinin tepesinden çıkar."""
    R = m.rnd; say = [0]
    def pul(r, s):
        m.lathe([(-r*.13, r*.62), (0, r), (r*.13, r*.62)], KAKT[s % 2:s % 2+1]*2, 0, r*.9, 0, 9, "z", capcol=KAKT[s % 2]); say[0] += 1
        if s >= 2 or say[0] >= n: m.blob(r*.17, "#D8305A" if say[0] % 2 else "#F2B91E", 0, r*1.92, 0, .1, 0); return
        for q in ((-1, 1) if s == 0 else (R.choice((-1, 1)),)):
            with m.at(q*r*.42, r*1.5, 0, ry=R.uniform(-28, 28), rz=-q*R.uniform(14, 34)): pul(r*R.uniform(.74, .86), s+1)
    for i in range(max(1, round(n/4))):
        a = 2.4*i+.6; q = 0 if i == 0 else .62*k
        with m.at(x+math.cos(a)*q, y, z+math.sin(a)*q*.7, ry=R.uniform(-55, 55), rz=R.uniform(-8, 8)): pul(k*(.42-.05*i), 0)
def agave(m, r=.8, x=0, z=0, y=0, n=13, col=("#7FA08A", "#5F8470")):
    for i in range(n): a = 2.4*i; t = .35+.65*(1-i/n); m.prism([(-.10*r, 0), (.10*r, 0), (.07*r, .55*r), (0, r), (-.07*r, .55*r)], .05*r, col[i % 2], "z", 0) if 0 else m.tube([(x, y+.02, z), (x+math.cos(a)*r*t*.55, y+r*(.55-.25*t), z+math.sin(a)*r*t*.55), (x+math.cos(a)*r*t, y+r*(.95-.62*t), z+math.sin(a)*r*t)], [.10*r, .09*r, .008], col[i % 2], 4)
def hurma(m, h=7, x=0, z=0, y=0, lean=.5, n=11, meyve=True):
    """Boğumlu gövdeli hurma, katlanmış yapraklar, meyve salkımı."""
    R = m.rnd; ph = R.uniform(0, 6.28); P = [(x+lean*(i/6)**2*math.cos(ph), y+h*i/6, z+lean*(i/6)**2*math.sin(ph)) for i in range(7)]; m.tube(P, [.30, .23, .21, .20, .19, .18, .22], "#8A6442", 7); [m.lathe([(0, .245-.012*i), (.10, .29-.012*i)], "#6E4E34", *P[i], 7) for i in range(1, 7)]; tx, ty, tz = P[-1]
    for i in range(n):
        a = 2*math.pi*i/n+R.uniform(-.15, .15); L = h*.40*R.uniform(.88, 1.1); dr = .55 if i % 2 else .95; c, s = math.cos(a), math.sin(a); K = [(0, .05), (.35, .55-.15*(i % 2)), (.72, .32-.3*(i % 2)), (1.0, -dr*.55)]; W = (.10, .34, .30, .03)
        for sd in (-1, 1):
            up = [(tx+c*q*L, ty+t*L*.42, tz+s*q*L) for q, t in K]; ed = [(p[0]-s*sd*w, p[1]-w*.45, p[2]+c*sd*w) for p, w in zip(up, W)]
            for j in range(3):
                A, B, C, D = up[j], up[j+1], ed[j+1], ed[j]; T = [A, B, C, D] if sd < 0 else [D, C, B, A]; m.rings([[(p[0], p[1]-.03, p[2]) for p in T], T], "#5E8F35" if (i+j) % 2 else "#4A7A2C")
    if meyve: [m.blob(.20, ["#B5642A", "#94481F"], tx+math.cos(a)*.34, ty-.32, tz+math.sin(a)*.34, .14, 0, (.8, 1.5, .8)) for a in (.5, 2.6, 4.7)]
def cadir(m, w, d, h, a=KIREC, b="#C8332B", x=0, z=0, y=0, n=8, acik=True):
    """Çizgili göçebe çadırı: orta direk, dalgalı etek."""
    s = w/n; pr = lambda u: h*(.52+.48*max(0, 1-abs(u)/.92)**.75)
    for i in range(n):
        u0, u1 = -1+2*i/n, -1+2*(i+1)/n; c = a if i % 2 else b; X0, X1 = x+u0*w/2, x+u1*w/2; H0, H1 = pr(u0), pr(u1)
        for z0, z1, k0, k1 in ((-d/2, 0, .62, 1), (0, d/2, 1, .62)): Q = [(X0, y+H0*k0, z+z0), (X0, y+H0*k1, z+z1), (X1, y+H1*k1, z+z1), (X1, y+H1*k0, z+z0)]; m.rings([[(p, q-.05, r) for p, q, r in Q], Q], c)
        for zz in ((-1,) if acik else (-1, 1)): q0, q1 = H0*.62, H1*.62; zc = z+zz*d/2; m.rings([[(X0, y, zc+zz*.35+.03), (X1, y, zc+zz*.35+.03), (X1, y, zc+zz*.35-.03), (X0, y, zc+zz*.35-.03)], [(X0, y+q0, zc+.03), (X1, y+q1, zc+.03), (X1, y+q1, zc-.03), (X0, y+q0, zc-.03)]], c)
    for sx in (-1, 1): m.rings([[(x+sx*(w/2+.3)+q, y, z+r) for q, r in ((-.03, d/2), (.03, d/2), (.03, -d/2), (-.03, -d/2))], [(x+sx*w/2+q, y+pr(1)*.62, z+r) for q, r in ((-.03, d/2), (.03, d/2), (.03, -d/2), (-.03, -d/2))]], b)
    [m.cyl(.06, h*k, AHSAP, x+u*w/2, y, z+q, 6) for u, q, k in ((0, 0, 1.12), (-.5, d/2, .52), (.5, d/2, .52), (0, d/2, .66))]; m.blob(.12, YEL, x, y+h*1.14, z, 0, 0)
def kilim(m, w, d, x=0, z=0, y=0, a="#A5322B", b="#E9C46A", c="#1F5F7A", ry=0):
    with m.at(x, y, z, ry=ry): m.box(w, .04, d, a); m.box(w-.3, .012, d-.3, b, 0, .04, 0); m.box(w-.44, .012, d-.44, a, 0, .048, 0); n = max(2, int(w/.7)); [m.prism([(q-.24, 0), (q, .24), (q+.24, 0), (q, -.24)], .012, c, "y", .058) for q in [-w/2+w*(i+.5)/n for i in range(n)]]
def testi(m, x, z, r=.3, h=.8, col="#B8632F", y=0): m.lathe([(0, r*.5), (h*.35, r), (h*.62, r*.85), (h*.80, r*.38), (h*.90, r*.38), (h, r*.52)], [col, shade(col, 1.08), col, shade(col, .85), col], x, y, z, 10, capcol="#3B2016")
def varil(m, x, z, col="#C8332B", y=0, yat=False, r=.30, h=.9):
    L = [(0, r), (h*.30, r), (h*.32, r*1.06), (h*.36, r), (h*.64, r), (h*.66, r*1.06), (h*.70, r), (h, r)]; ax = dict(axis="z") if yat else {}; m.lathe(L, [col, shade(col, .8), shade(col, .8), col, shade(col, .8), shade(col, .8), col], x, y+(r*1.06 if yat else 0), z, 12, capcol=shade(col, .72), **ax)
def deve(m, x=0, z=0, y=0, k=1.0, ry=0, col="#C99A5E", yuk="#A5322B"):
    d = shade(col, .82)
    with m.at(x, y, z, ry=ry, k=k):
        m.rings([[(a*w, h+b*q, zz) for a, b in ngon(1, 8)] for zz, w, q, h in ((-1.1, .24, .30, 1.62), (-.7, .42, .44, 1.62), (.3, .44, .48, 1.60), (.9, .28, .36, 1.70))], [col, col, col], capcol=col); m.blob(.44, [col, d], 0, 2.12, -.2, .1, 1, (.8, 1.0, 1.0)); m.tube([(0, 1.62, .85), (0, 1.55, 1.35), (0, 2.1, 1.75), (0, 2.55, 1.80)], [.24, .20, .16, .15], col, 7); m.rings([[(a*w, h+b*q, zz) for a, b in ngon(1, 7)] for zz, w, q, h in ((1.62, .13, .15, 2.62), (1.9, .15, .17, 2.60), (2.25, .09, .10, 2.50))], [col, d], capcol=d); [m.box(.05, .12, .05, d, s*.10, 2.74, 1.66) for s in (-1, 1)]
        for zz in (-.85, .72): [m.tube([(s*.22, 1.45, zz), (s*.21, .75, zz+.05), (s*.21, .06, zz)], [.15, .08, .07], d, 6) or m.box(.18, .08, .24, d, s*.21, 0, zz+.03) for s in (-1, 1)]
        m.tube([(0, 1.7, -1.1), (0, 1.2, -1.28)], .03, d, 4)
        if yuk: m.box(.98, .55, .75, yuk, 0, 1.55, -.2, .05); m.box(1.0, .10, .77, YEL, 0, 1.75, -.2); m.box(.5, .4, .5, "#E9DFC6", 0, 2.35, -.2, .06)
def kemik(m, x=0, z=0, y=0, k=1.0):
    """Güneşte ağarmış boynuzlu hayvan başı."""
    c = "#F0E8D6"
    with m.at(x, y, z, k=k): m.rings([[(a*w, .26+b*h, zz) for a, b in ngon(1, 6)] for zz, w, h in ((-.32, .20, .16), (0, .24, .20), (.32, .13, .12), (.62, .12, .09))], [c, c, shade(c, .9)], capcol=c); [m.tube([(s*.18, .36, -.18), (s*.55, .42, -.22), (s*.80, .72, -.14)], [.075, .055, .015], "#D9CDB2", 6) or m.box(.09, .08, .05, "#2A211A", s*.13, .30, .12) for s in (-1, 1)]
def cit_ahsap(m, L, h=1.1, n=None, x=0, z=0, col="#A9814F", kirik=()):
    n = n or max(2, round(L/2)); [m.box(.16, h+.12, .16, shade(col, .85), x-L/2+L*i/n, 0, z, .02) for i in range(n+1)]
    for i in range(n):
        for j, q in enumerate((.42, .84)):
            if (i, j) in kirik: m.tube([(x-L/2+L*i/n, h*q, z+.1), (x-L/2+L*(i+.8)/n, .06, z+.35)], .055, col, 4)
            else: m.box(L/n+.2, .13, .06, col, x-L/2+L*(i+.5)/n, h*q, z+.10)
