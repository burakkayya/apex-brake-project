"""Neon takımı: ışık borusu, çerçeve, resimli tabela, ışıklı pencere, neon kenarlı bina (Neon Gece). Parlak doygun renkler studyoda ışır. Yazı ve marka yok."""
from halk import *
from cevre import acunit, dish, watertank, vent, planter
from araba import HEAD, TAIL
CY, PK, VI, YE, GR, ORN, BL = "#18E6F2", "#FF2A92", "#8A3CFF", "#FFC81E", "#2AF08A", "#FF7A1E", "#2A6AFF"
INK, KOYU, LACI, MURD, GRIK, BEY, CEL = "#15171F", "#23263A", "#1E2C56", "#3A2558", "#4A5068", "#F1F0EC", "#8A929B"
GOV = ["#2C3354", "#3B2A5C", "#23405C", "#4A2A50", "#2A2F44", "#34406A"]; SICAK = ["#FFD27A", "#FFE2A0", "#FFB95A"]; CAMN = ["#2A3C66", "#22304F", "#36507E"]
def boru(m, P, c, r=.07, kapali=False): m.tube(P, r, c, 4, closed=kapali)
def cerceve(m, w, h, x, y, z, c, t=.09, d=.09): [m.box(w, t, d, c, x, yy, z) for yy in (y, y+h-t)]; [m.box(t, h, d, c, x+s*(w/2-t/2), y, z) for s in (-1, 1)]
def daire(m, r, x, y, z, c, t=.07, n=16, a0=0, a1=2*math.pi): f = abs(a1-a0) > 6.2; m.tube([(x+r*math.cos(a0+(a1-a0)*i/n), y+r*math.sin(a0+(a1-a0)*i/n), z) for i in range(n if f else n+1)], t, c, 4, closed=f)
def simge(m, tip, x, y, z, k, c, c2):
    """Işık borusundan simge; k yarı boy."""
    L = lambda P, cc=c, t=.055: m.tube([(x+a*k, y+b*k, z) for a, b in P], t*max(k, .6), cc, 4)
    if tip == "kase": L([(-.8, 0), (-.5, -.6), (.5, -.6), (.8, 0), (-.8, 0)]); [L([(q, .15), (q+.12, .4), (q, .65)], c2) for q in (-.35, 0, .35)]; L([(.3, .1), (.9, .9)], c2)
    elif tip == "balik": daire(m, .45*k, x-.1*k, y, z, c, .05*k, 12); L([(.33, 0), (.85, .4), (.85, -.4), (.33, 0)]); daire(m, .07*k, x-.3*k, y+.1*k, z, c2, .05*k, 6)
    elif tip == "kahve": L([(-.5, .1), (-.4, -.7), (.3, -.7), (.4, .1), (-.5, .1)]); L([(.4, 0), (.75, -.1), (.65, -.45), (.33, -.45)]); [L([(q, .25), (q+.1, .5), (q, .8)], c2) for q in (-.25, .1)]
    elif tip == "oyun": L([(-.85, -.4), (-.7, .4), (.7, .4), (.85, -.4), (.4, -.15), (-.4, -.15), (-.85, -.4)]); L([(-.55, .12), (-.2, .12)], c2); L([(-.37, -.04), (-.37, .28)], c2); daire(m, .09*k, x+.4*k, y+.14*k, z, c2, .05*k, 6)
    elif tip == "nota": L([(-.3, -.5), (-.3, .7), (.5, .85), (.5, -.35)]); [daire(m, .17*k, x+q*k, y+w*k, z, c2, .07*k, 8) for q, w in ((-.47, -.5), (.33, -.35))]
    elif tip == "yildiz": L([((1 if i % 2 == 0 else .42)*.85*math.sin(i*math.pi/5), (1 if i % 2 == 0 else .42)*.85*math.cos(i*math.pi/5)) for i in range(11)])
    elif tip == "simsek": L([(.15, .9), (-.4, 0), (.05, 0), (-.2, -.9), (.45, .15), (0, .15), (.15, .9)])
    elif tip == "araba": L([(-.95, -.3), (-.85, .05), (-.4, .12), (-.15, .45), (.4, .45), (.65, .1), (.95, 0), (.95, -.3), (-.95, -.3)]); [daire(m, .2*k, x+q*k, y-.32*k, z, c2, .05*k, 9) for q in (-.5, .52)]
    elif tip == "palmiye": L([(-.1, -.9), (0, -.2), (.1, .3)], c2); [L([(.1, .3), (.1+a*.5, .3+b*.5+.12), (.1+a, .3+b-.1)]) for a, b in ((-.7, .1), (.7, .1), (-.5, .45), (.5, .45))]
    elif tip == "ay": daire(m, .7*k, x, y, z, c, .06*k, 12, .9, 5.4); daire(m, .55*k, x+.28*k, y, z, c, .05*k, 10, 1.2, 5.1); daire(m, .1*k, x+.6*k, y+.3*k, z, c2, .05*k, 5)
    elif tip == "robot": cerceve(m, 1.2*k, .9*k, x, y-.5*k, z, c, .09*k); [daire(m, .12*k, x+q*k, y, z, c2, .06*k, 7) for q in (-.28, .28)]; L([(-.25, -.28), (.25, -.28)], c2); L([(0, .4), (0, .8)]); daire(m, .08*k, x, y+.85*k, z, c2, .05*k, 6)
    elif tip == "elma": daire(m, .5*k, x, y-.15*k, z, c, .06*k, 12); L([(0, .35), (.1, .7)], c2); L([(.1, .55), (.45, .75), (.4, .5), (.1, .55)], c2)
    elif tip == "dalga": [L([(-.9+.2*i, w+.13*(-1) ** i) for i in range(10)], cc) for w, cc in ((.3, c), (0, c2), (-.3, c))]
def tabela(m, w, h, x, y, z, tip, c, c2, zemin=INK, d=.24): m.box(w, h, d, zemin, x, y, z, .04); cerceve(m, w*.94, h*.94, x, y+h*.03, z+d/2+.03, c2); simge(m, tip, x, y+h/2, z+d/2+.06, min(w, h)*.36, c, c2)
def dik(m, w, h, x, y, z, c, c2, L, zemin=INK):
    """Duvardan çıkan dikey tabela; L simgeler."""
    m.box(.3, h, w, zemin, x, y, z, .04); [cerceve_y(m, w*.92, h*.96, x+s*.18, y+h*.02, z, c2) for s in (-1, 1)]; n = len(L)
    for i, t in enumerate(L):
        for s in (-1, 1):
            with m.at(x+s*.2, y+h*(i+.5)/n, z, ry=90*s): simge(m, t, 0, 0, 0, min(w, h/n)*.36, c, c2)
def cerceve_y(m, w, h, x, y, z, c, t=.09): [m.box(.06, t, w, c, x, yy, z) for yy in (y, y+h-t)]; [m.box(.06, h, t, c, x, y, z+s*(w/2-t/2)) for s in (-1, 1)]
def pencere(m, W, D, y0, kat, fh=3.2, aks=2.2, G=CAMN, isik=SICAK, oran=.34, x=0, z=0, h=1.5, yuz=4):
    R = m.rnd
    for k, (w, p) in enumerate(((W, dict(z=D/2)), (D, dict(x=W/2, ry=90)), (D, dict(x=-W/2, ry=-90)), (W, dict(z=-D/2, ry=180)))[:yuz]):
        with m.at(x+p.get("x", 0), 0, z+p.get("z", 0), ry=p.get("ry", 0)):
            n = max(1, int(w/aks)); [m.box(w/n*.62, h, .06, R.choice(isik) if R.random() < oran else R.choice(G), -w/2+w*(i+.5)/n, y0+fh*j+.9, .02) for j in range(kat) for i in range(n)]
def bina(m, W, D, kat, c, n1, n2=None, y=0, x=0, z=0, fh=3.2, kose=True, oran=.34, aks=2.2, cati=True):
    """Koyu gövde, sıcak pencereler, köşelerde ve çatıda neon hat."""
    H = kat*fh; m.box(W, H, D, c, x, y, z, .05); pencere(m, W, D, y, kat, fh, aks, oran=oran, x=x, z=z); [m.box(W+.24, .26, D+.24, shade(c, 1.25), x, y+fh*j-.1, z) for j in range(3, kat, 4)]
    if kose: [m.box(.16, H, .16, n1, x+sx*(W/2+.03), y, z+sz*(D/2+.03)) for sx in (-1, 1) for sz in (-1, 1)]
    if cati: m.box(W+.4, .5, D+.4, shade(c, .8), x, y+H, z, .04); [m.box(W+.5, .14, .12, n2 or n1, x, y+H+.18, z+s*(D/2+.22)) or m.box(.12, .14, D+.5, n2 or n1, x+s*(W/2+.22), y+H+.18, z) for s in (-1, 1)]
    return y+H
def dukkan(m, W, z, c, tente, y=0, x=0): m.box(W, 3.0, .1, c, x, y, z); m.box(W*.86, 2.0, .06, "#FFE2A0", x, y+.6, z+.06); [m.box(.08, 2.0, .05, INK, x-W*.43+W*.86*i/4, y+.6, z+.1) for i in range(5)]; m.prism([(z, y+3.4), (z+1.5, y+2.8), (z+1.5, y+2.9), (z, y+3.6)], W, tente, "x", x-W/2); [m.box(.10, .26, .04, BEY, x-W/2+W*(i+.5)/8, y+2.62, z+1.5) for i in range(8)]
