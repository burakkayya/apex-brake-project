"""Tesis takımı: tank, silo, baca, küre, boru, konveyör, kreyn, trafo, çelik yapı (Sanayi, Maden, Uzay). Yazı ve marka yok."""
from volkan import *
TUGLA, GRI, MAVI, YES, OR = "#A5432E", "#C3C9CE", "#2C64B8", "#2E8B5A", "#E8622A"
def tank(m, r, h, x=0, z=0, y=0, c=BEY, s=OR, cat="koni", n=16, merdiven=True):
    m.lathe([(0, r), (h, r)], c, x, y, z, n); [m.lathe([(h*u, r*1.015), (h*u+.10, r*1.015)], shade(c, .82), x, y, z, n) for u in (.02, .5, .97)]; m.lathe([(h*.70, r*1.02), (h*.84, r*1.02)], s, x, y, z, n)
    if cat == "koni": m.lathe([(0, r*1.04), (r*.34, r*.12)], shade(c, .92), x, y+h, z, n)
    elif cat == "kubbe": m.lathe([(0, r), (r*.3, r*.82), (r*.46, r*.4), (r*.5, .05)], shade(c, .94), x, y+h, z, n)
    if merdiven:
        P = [(x+(r+.28)*math.cos(a), y+.2+h*.92*i/8, z+(r+.28)*math.sin(a)) for i, a in enumerate([.4+1.9*i/8 for i in range(9)])]; [m.box(.42, .08, .42, CEL, *(p[0], p[1], p[2])) for p in P]; m.tube([(p[0], p[1]+.75, p[2]) for p in P], .035, SAR, 4)
def silo(m, r, h, x=0, z=0, y=0, c=GRI, s=None, bacak=1.6, n=14):
    [m.box(.2, bacak+.6, .2, CEL, x+r*.8*math.cos(a), y, z+r*.8*math.sin(a)) for a in (.78, 2.36, 3.93, 5.5)]; m.lathe([(bacak*.2, r*.2), (bacak, r), (bacak+h, r), (bacak+h+r*.45, r*.12)], [shade(c, .8), c, shade(c, .9)], x, y, z, n); [m.lathe([(bacak+h*u, r*1.03), (bacak+h*u+.1, r*1.03)], shade(c, .8), x, y, z, n) for u in (.0, .33, .66, .97)]; s and m.lathe([(bacak+h*.70, r*1.02), (bacak+h*.9, r*1.02)], s, x, y, z, n)
def baca(m, r, h, x=0, z=0, y=0, c=TUGLA, bant=((.80, .88), (.94, 1.0)), bc=BEY, duman=0, n=12, uc=.72):
    q = lambda u: r*(1-(1-uc)*u); m.lathe([(0, r*1.15), (h*.04, r*1.15), (h*.05, r), (h, r*uc)], [CONC, CONC, c], x, y, z, n, capcol=INK); [m.lathe([(h*a, q(a)*1.03), (h*b, q(b)*1.03)], bc, x, y, z, n) for a, b in bant]; duman and buhar(m, x, y+h, z, duman, 5)
def kure(m, r, x=0, z=0, y=0, c=BEY, s=OR, n=18):
    """Ayaklı küre tank."""
    H = r*1.45; [m.tube([(x+r*.86*math.cos(a), y, z+r*.86*math.sin(a)), (x+r*.86*math.cos(a), y+H, z+r*.86*math.sin(a))], r*.055, CEL, 6) for a in [2*math.pi*i/8 for i in range(8)]]; [m.tube([(x+r*.86*math.cos(a), y+.1*r, z+r*.86*math.sin(a)), (x+r*.86*math.cos(a+.785), y+H*.7, z+r*.86*math.sin(a+.785))], r*.02, CEL, 4) for a in [2*math.pi*i/8 for i in range(8)]]
    L = [(-r*math.cos(math.pi*i/10), max(.02, r*math.sin(math.pi*i/10))) for i in range(11)]; m.lathe(L, [c if i not in (4, 5) else s for i in range(10)], x, y+H, z, n); m.cyl(r*.14, r*.1, CEL, x, y+H+r*.97, z, 9); [m.tube([(x+math.sin(t)*r*1.05*.9, y+H+r*1.05*math.cos(t), z+math.sin(t)*r*1.05*.45) for t in [.25+1.4*i/7 for i in range(8)]], r*.03, SAR, 4)]
def kiris(m, L, x=0, y=0, z=0, h=.5, c=SAR, w=.4): m.box(L, h, w, c, x, y, z); m.box(L+.1, h*.18, w*1.5, shade(c, .85), x, y+h, z); m.box(L+.1, h*.18, w*1.5, shade(c, .85), x, y-h*.18, z)
def konveyor(m, a, b, w=1.2, c=SAR, yuk=None, cati=None, z=0):
    """a(x,y) → b(x,y) eğimli bant."""
    L = math.dist(a, b); dx, dy = (b[0]-a[0])/L, (b[1]-a[1])/L; q = lambda t, h: (a[0]+dx*t-dy*h, a[1]+dy*t+dx*h); m.prism([q(0, -.35), q(L, -.35), q(L, 0), q(0, 0)], w, c, "z", z-w/2); m.prism([q(-.1, 0), q(L+.1, 0), q(L+.1, .10), q(-.1, .10)], w*.8, INK, "z", z-w*.4); n = max(2, int(L/3))
    for i in range(1, n): t = L*i/n; x, y = q(t, -.3); y > .6 and [m.tube([(x, 0, z+s*w*.75), (x, y, z+s*w*.42)], .09, CEL, 5) for s in (-1, 1)]
    if yuk: R = m.rnd; [m.blob(w*.3, yuk, *q(L*(i+.5)/int(L/1.1), .28), z+R.uniform(-.1, .1), .2, 0, (1.2, .7, 1)) for i in range(int(L/1.1))]
    if cati: m.prism([q(0, .9), q(L, .9), q(L, 1.0), q(0, 1.0)], w*1.2, cati, "z", z-w*.6); [m.tube([(*q(L*i/n, 0), z+s*w*.5), (*q(L*i/n, .9), z+s*w*.5)], .05, CEL, 4) for i in range(n+1) for s in (-1, 1)]
def kafes(m, W, H, D, c=OR, kat=3, x=0, z=0, y=0, t=.16, zemin=True):
    """Çelik kat iskeleti."""
    [m.box(t, H, t, c, x+sx*W/2, y, z+sz*D/2) for sx in (-1, 1) for sz in (-1, 1)]
    for i in range(1, kat+1):
        yy = y+H*i/kat; [m.box(W, t, t, c, x, yy-t, z+s*D/2) for s in (-1, 1)]; [m.box(t, t, D, c, x+s*W/2, yy-t, z) for s in (-1, 1)]; zemin and i < kat and m.box(W, .06, D, "#6D7278", x, yy, z); s = (-1)**i; m.tube([(x-s*W/2, yy-H/kat, z+D/2), (x+s*W/2, yy, z+D/2)], t*.35, c, 4)
def yapi_(m, W, H, D, c, sus, cat="#4A5560", x=0, z=0, tip="duz", serit_=True):
    """Oluklu cepheli sanayi yapısı; tip duz, testere, besik."""
    m.box(W, H, D, c, x, 0, z, .03); [m.box(.10, H-.2, .05, shade(c, .88), x-W/2+W*(i+.5)/int(W/.7), .1, z+D/2+.02) for i in range(int(W/.7))]; serit_ and m.box(W+.06, .6, D+.06, sus, x, H-1.0, z)
    if tip == "duz": m.box(W+.4, .28, D+.4, cat, x, H, z, .04)
    elif tip == "besik": m.prism([(z-D/2-.3, H), (z+D/2+.3, H), (z, H+D*.26)], W+.4, cat, "x", x-W/2-.2)
    else: n = max(2, int(W/3.4)); [m.prism([(x-W/2+W*i/n, H), (x-W/2+W*(i+1)/n, H), (x-W/2+W*(i+1)/n, H+1.6)], D+.2, cat, "z", z-D/2-.1) or m.box(.06, 1.2, D-.4, "#9CCBE0", x-W/2+W*(i+1)/n+.02, H+.2, z) for i in range(n)]
def sarmal(m, r, h, x=0, z=0, y=0, c="#8E5A3A", n=9): [m.lathe([(h*i/n, r), (h*(i+.7)/n, r)], c if i % 2 else shade(c, 1.2), x, y, z, 10) for i in range(n)]
def izolator(m, x, y, z, h=.8, c="#7A3B2E"): m.cyl(.05, h, CEL, x, y, z, 5); [m.lathe([(0, .16), (.08, .10)], c, x, y+h*(.15+.22*i), z, 8) for i in range(4)]
def dirsek(m, P, r=.3, c=GRI, bant=OR):
    m.tube(P, r, c, 9); [m.blob(r*1.1, c, *p, 0, 1) for p in P[1:-1]]
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); k = max(0, int(L/2.6))
        for i in range(1, k+1): t = i/(k+1); d = [(v-u)/L for u, v in zip(a, b)]; p = [u+(v-u)*t for u, v in zip(a, b)]; m.tube([tuple(p), tuple(p[j]+d[j]*.16 for j in range(3))], r*1.16, bant, 9)
