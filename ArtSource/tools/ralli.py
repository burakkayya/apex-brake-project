"""Araç ekleri (bütün dünyalar): ek far, paçalık, karter koruma, tavan girişi, anten, yarış numarası, boru tampon, yedek teker, yükseltilmiş büyük teker."""
from araba import *
INK, PAPER, YELL = "#14161A", "#F4F5F7", "#F6C21C"
def nums(m, txt, z, y, h=.25, lean=5, bg=PAPER, col=INK): side(m, lambda m: number(m, txt, 0, 0, 0, h, col, bg=bg), z, y, lean)
def round_head(m, x, y, z, r=.085, ring=CHROME): both(m, lambda m: m.lathe([(0, r), (.035, r*.93), (.045, r*.6)], [ring, HEAD], x, y, z, 14, "z", capcol=HEAD))
def round_tail(m, x, y, z, r=.06): both(m, lambda m: m.lathe([(0, r), (-.03, r), (-.04, r*.55)], [CHROME, TAIL], x, y, z, 12, "z", capcol=TAIL))
def louvers(m, zs, v0, v1, w=.05, col=INK):
    for z in zs: patch(m, [(z+w, v0), (z-w, v0), (z-w, v1), (z+w, v1)], col, .010, 1, 2)
def pod(m, xs, y, z, r=.10, lens=HEAD, bar=True):
    if bar: m.box(max(xs)-min(xs)+.16, .04, .05, INK, (max(xs)+min(xs))/2, y-r-.05, z-.05)
    for x in xs: m.lathe([(-.09, r*.55), (-.03, r*1.05), (.02, r*1.08), (.025, r*.86)], [INK, INK, CHROME], x, y, z, 12, "z", capcol=lens); m.box(.03, .07, .03, INK, x, y-r-.05, z-.04)
def ledbar(m, y, z, w=1.0, n=7): m.box(w, .09, .08, INK, 0, y, z, .02); [m.box(w/n*.72, .055, .02, HEAD, -w/2+w*(i+.5)/n, y+.018, z+.042) for i in range(n)]
def flaps(m, z=(1.3, -1.3), col="#C8141E", x=.82):
    for q in z: both(m, lambda m: m.box(.25, .24, .018, col, x, .07, q-.43))
def guard(m, z, w=.9, col="#AEB6BD"): m.prism([(z-.42, .115), (z-.42, .09), (z-.04, .11), (z+.02, .25), (z-.02, .26), (z-.07, .135)], w, col, "x", -w/2)
def roofvent(m, z=-.25, col="paint"): y = m.f["roof"]; m.prism([(z-.30, y-.01), (z+.12, y-.01), (z+.10, y+.075), (z-.02, y+.10)], .34, col, "x", -.17, .01); m.box(.27, .055, .012, "#05070A", 0, y+.018, z+.112)
def whips(m, z=-.8, h=.34): y = m.f["roof"]+.01; [m.tube([(s*.30, y-.01, z), (s*.32, y+h, z-h*.4)], [.009, .004], INK, 4) for s in (-1, 1)]
def bullbar(m, z, y0=.22, y1=.72, w=.62, col=INK, r=.028):
    """Ön boru tampon."""
    both(m, lambda m: m.tube([(w, y0, z-.12), (w, y0+.02, z+.06), (w*.86, y1-.06, z+.02), (w*.5, y1, z), (0, y1, z+.01)], r, col, 6)); m.tube([(-w*1.1, y0+.02, z+.05), (w*1.1, y0+.02, z+.05)], r, col, 6); m.tube([(-w*.95, (y0+y1)/2, z+.05), (w*.95, (y0+y1)/2, z+.05)], r*.8, col, 6)
def rearbar(m, z, y=.36, w=.70, col=INK): m.tube([(-w, y+.18, z+.12), (-w*.9, y, z-.05), (w*.9, y, z-.05), (w, y+.18, z+.12)], .03, col, 6); m.tube([(-w*.5, y, z-.05), (-w*.4, y+.22, z-.02), (w*.4, y+.22, z-.02), (w*.5, y, z-.05)], .025, col, 6)
def snorkel(m, x=.70, z=.80): f = m.f; m.tube([(x, f["sh"](z)-.02, z+.10), (x+.02, f["sh"](z)+.12, z-.02), (x-.10, f["roof"]-.02, z-.52), (x-.10, f["roof"]+.10, z-.54)], .035, INK, 6); m.box(.09, .10, .12, INK, x-.10, f["roof"]+.08, z-.50, .02)
def spare(m, y, z, r=.40, w=.24, x=0, ax="y", rim=RIM): m.lathe([(-w/2, r*.86), (-w/2+.03, r), (w/2-.03, r), (w/2, r*.86)], [TIRE, "#2E3137", TIRE], x, y, z, 16, ax, capcol=rim)
def rack(m, z0, z1, w=.56, y=None, col=INK):
    """Tavan sepeti."""
    y = (y or m.f["roof"])+.05; both(m, lambda m: m.tube([(w, y+.07, z0), (w, y+.07, z1)], .016, col, 5)); [m.tube([(-w, y, z), (w, y, z)], .012, col, 4) for z in [z0+(z1-z0)*i/5 for i in range(6)]]; [m.tube([(-w, y+.07, z), (w, y+.07, z)], .016, col, 5) for z in (z0, z1)]; [m.box(.02, .10, .02, col, s*w, y-.03, z) for s in (-1, 1) for z in (z0, (z0+z1)/2, z1)]
def steps(m, y=.24, z0=.82, z1=-.82, col=INK): both(m, lambda m: m.tube([(.86, y+.04, z0), (.94, y, z0-.10), (.94, y, z1+.10), (.86, y+.04, z1)], .032, col, 6))
def kaldir(m, r=.42, w=.30, x=None, **k):
    """Gövdeyi büyük tekere göre yükseltir; S['arch'] = r + .06 verilmiş olmalı."""
    d = r-RW; m.T = [(t[0], t[1], t[2]+np.array([0, d, 0]))+tuple(t[3:]) for t in m.T if not t[0].startswith("wheel_")]; o = {**m.S.get("wheel", {}), **k}; o.pop("r", None); o["w"] = w; o["x"] = x if x is not None else .80
    for sx in (1, -1):
        for zc in (ZF, ZR): wheel(m, sx, zc, r=r, **o)
    return m
import json as _j, os as _o, copy as _c
def gov(ad, on=0, arka=0, y=0, w=1, cam=0, **k):
    """Kitaplıktaki gövdeden yeni gövde: on/arka burun ve kuyruk uzaması (m), y omuz/kaput yükselmesi, w genişlik katı, cam tavan yükselmesi; k ile her ölçü ezilir (cabin birleştirilir)."""
    S = _c.deepcopy(_j.load(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "govde.json"), encoding="utf8"))[ad]); F, R = S["front"], S["rear"]; q = 1.76
    z = lambda t: t+on*(t-q)/(F-q) if t > q else t+arka*(t+q)/(R+q)*-1 if t < -q else t
    for a in ("width", "shoulder", "top", "crown", "sill"): S[a] = [(z(t), v*(w if a == "width" else 1)+(y if a in ("shoulder", "top", "crown") else 0)) for t, v in S[a]]
    S["stations"] = tuple(z(t) for t in S["stations"]); S["front"], S["rear"] = z(F), z(R); c = S["cabin"]; c["roof"] += y+cam; c["xb"] = [v*w for v in c["xb"]]; c["xt"] = [v*w for v in c["xt"]]; c.update(k.pop("cabin", {})); S.update(k); return S
def serit(m, col, u0, u1, z0=None, z1=None, arka=True, tavan=False):
    """Kaput (ve bagaj) boyunca çift şerit; u 4.4 … 6 kesit konumu."""
    f = m.f; z0 = z0 or 1.0; z1 = z1 or f["L1"]-.10; patch(m, [(z1, u0), (z0, u0), (z0, u1), (z1, u1)], col, .005, 6); arka and f["L0"] < -1.9 and patch(m, [(f["L0"]+.42, u0), (-1.72+.5*0+.0, u0), (-1.72, u1), (f["L0"]+.42, u1)], col, .005, 2)
def kusak(m, col, v0, v1, z0=.62, z1=-.80, kay=0): patch(m, [(z0, v0), (z1, v0+kay), (z1, v1+kay), (z0, v1)], col, .005, 8)
