"""Park eden taşıt parçaları (yeni tarz): teker, yan profil, kabin, ızgara, sivil araba. Trafik yok; gerçek marka, polis ya da taksi kimliği yok."""
from cevre import *
import araba as A
from araba import HEAD, TAIL, AMBER, TIRE, CHROME, TRIM
V = lambda k, t, lim=3500, tough="topple": M(k, t, "taşıt", tough, lim)
def wh(m, x, z, r=.42, w=.28, rim="#C9CED4", dual=False):
    for s in (-1, 1):
        with m.at(k=(s, 1, 1)): m.lathe([(x-w/2-(w if dual else 0), r*.9), (x-w/2-(w if dual else 0)+.03, r), (x+w/2-.03, r), (x+w/2, r*.92), (x+w/2, r*.66), (x+w/2-.05, r*.56)], [TIRE, TIRE, TIRE, '#33363B', shade(rim, .6)], 0, r, z, 14, "x", capcol=rim); m.lathe([(x+w/2-.06, r*.26), (x+w/2+.0, r*.2)], rim, 0, r, z, 8, "x"); [m.box(.02, .05, .05, "#6E757C", x+w/2-.045, r+r*.40*math.sin(a)-.025, z+r*.40*math.cos(a)) for a in [2*math.pi*i/5 for i in range(5)]]
def side_(P, wheels, r, y0, n=7):
    """Yan profil: P üst noktalar (arkadan öne), alt kenara teker yuvaları açılır. P[0] arka alt, P[-1] ön alt."""
    Q = list(P)
    for zc, yc in sorted(wheels, reverse=True):
        a0 = math.asin(min(1, max(-1, (y0-yc)/r))); [Q.append((zc+r*math.cos(a), yc+r*math.sin(a))) for a in [a0+(math.pi-2*a0)*i/n for i in range(n+1)]]
    return Q
def shell(m, P, w, col, b=.05): m.prism(P, w, col, "x", -w/2, b)
def sidebox(m, w, h, col, z, y, x, t=.02):
    for s in (-1, 1): m.box(t, h, w, col, s*x, y, z)
def lights(m, zf, zr, x, y, yr=None, w=.26, h=.16):
    for s in (-1, 1): m.box(w, h, .04, HEAD, s*x, y, zf, .01); m.box(w*.4, h, .05, AMBER, s*(x+w*.68), y, zf-.01); m.box(w*.7, h*1.2, .04, TAIL, s*x, yr or y, zr, .01)
def mirrors(m, x, y, z, col=DARK, h=.34):
    for s in (-1, 1): m.tube([(s*(x-.12), y+.1, z), (s*(x+.12), y+.12, z+.03)], .02, DARK, 4); m.box(.10, h, .18, col, s*(x+.18), y-.05, z+.04, .02)
def screen_(m, a, b, w, col=GLASS, t=.012, bar=False):
    """Eğik ön/arka cam: a, b = (z, y) alt ve üst nokta."""
    d = np.array([b[1]-a[1], -(b[0]-a[0])]); d = d/np.linalg.norm(d)*(1 if a[0] > 0 else -1); P = [a, b, (b[0]+d[0]*t, b[1]+d[1]*t), (a[0]+d[0]*t, a[1]+d[1]*t)]; m.prism(P, w, col, "x", -w/2)
def grill(m, z, y, w, h, n=4): m.box(w, h, .03, "#1B1E22", 0, y, z); [m.box(w*.94, .02, .02, "#646B72", 0, y+h*(i+1)/(n+1)-.01, z+.02) for i in range(n)]
def civ(key, title, S, extra=lambda m: None, grl=(.55, .5, .1)):
    S = {"stations": (-2.05, -1.9, -.55, 0, .45, 1.8, 1.95), "wheel": dict(rim="#C3C8CE", spokes=5, style="single"), **S}; m = A.car(key, title, S); m.cat, m.tough = "taşıt", "topple"; f = m.f; F, Rr = S["front"], S["rear"]
    A.mirror_(m, .72); A.doors(m, .70, -1.02 if S.get("four", True) else -.45, -.20 if S.get("four", True) else None); A.hoodlines(m, 1.10, F-.22); A.bumper(m, F-.07, .22, 1.50, .24); A.grille(m, F+.02, f["sh"](F)-.10, grl[1]*1.8, grl[2], bars=2); A.grille(m, F+.02, .33, .9, .12, bars=1)
    A.patch(m, [(F-.10, 2.45), (F-.46, 2.55), (F-.48, 3.35), (F-.14, 3.25)], HEAD, .010, 3); A.bumper(m, Rr+.06, .30, 1.62, .27); A.both(m, lambda m: m.box(.36, .15, .03, TAIL, .54, f["sh"](Rr)-.16, Rr-.005, .015)); A.plateno(m, Rr-.03, .42); A.plateno(m, F+.03, .24); extra(m); m.T = [("body",)+t[1:] for t in m.T if not t[0].startswith("wheel")]; r = S["wheel"].get("r", .345); wh(m, .80, 1.3, r, .24); wh(m, .80, -1.3, r, .24); return m
def crate(m, x, z): m.box(.6, .5, .6, "#C29A5E", x, 1.04, z, .02); m.box(.62, .06, .62, "#8E6A3A", x, 1.26, z)
def cab(m, z, c, w=2.2, y=.55, h=1.9, d=1.7):
    """Kabin üstü motorlu kamyon kabini; z arka duvar."""
    P = [(z, y), (z+d, y), (z+d+.05, y+h*.45), (z+d-.22, y+h-.1), (z+d-.4, y+h), (z, y+h)]; shell(m, P, w, c, .08); screen_(m, (z+d+.035, y+h*.49), (z+d-.18, y+h*.90), w-.3); [m.prism([(z+.45, y+h*.48), (z+d-.12, y+h*.48), (z+d-.32, y+h*.88), (z+.45, y+h*.88)], .012, GLASS, "x", x) for x in (w/2+.002, -w/2-.014)]; sidebox(m, .02, h*.8, "#22262A", z+.38, y+.1, w/2, .012); sidebox(m, .02, h*.8, "#22262A", z+d-.05, y+.1, w/2-.01, .012); sidebox(m, .18, .05, DARK, z+.52, y+h*.4, w/2+.01, .03)
    grill(m, z+d+.03, y+.12, w*.62, h*.26, 4); [m.box(.28, .2, .04, HEAD, s*w*.40, y+.12, z+d+.02, .02) for s in (-1, 1)]; m.box(w+.06, .3, .22, "#3A4047", 0, y-.24, z+d-.02, .04); mirrors(m, w/2, y+h*.55, z+d-.15); [m.box(.14, .05, .08, AMBER, x, y+h, z+d-.5) for x in (-.6, 0, .6)]
