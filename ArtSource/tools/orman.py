"""Orman parçaları: yapraklı ve iğneli ağaç çeşitleri, eğrelti, mantar, tomruk, ahşap yapı, yosunlu kaya."""
from arazi import *
from halk import *
KUTUK, KABUK, KABUK2, KESIT = "#8E6238", "#6B4A30", "#543A26", "#D9A868"
COPR = ["#5C8F3E", "#457632", "#325C28", "#22431E"]; YESILK = ["#86A83C", "#66892F", "#4A6C26", "#33501D"]; GUZ = ["#E08A2A", "#C96A22", "#A8501E", "#7E3A18"]; SARI_ = ["#EBC03A", "#D6A22C", "#B58422", "#8A621A"]; YOSUN = ["#7E9A3C", "#5F7E30"]; KAYA = ["#9A9C94", "#7E817B", "#62665F"]
def cam(m, h=9, r=2.0, x=0, z=0, y=0, kat=6, leaf=COPR, g=.16, n=9, bare=.16):
    """Tırtıklı katlı çam: her kat içe kıvrık etekli koni."""
    R = m.rnd; m.cyl(g*1.2, h*.9, KABUK, x, y, z, 6, r2=g*.35)
    for i in range(kat):
        t = i/kat; y0 = y+h*(bare+(1-bare)*t*.94); rr = r*(1-t)**.85+.16; hh = h*(1-bare)/kat*1.75; ph = R.uniform(0, 1); P = [(math.cos(2*math.pi*(j+ph)/(2*n)), -math.sin(2*math.pi*(j+ph)/(2*n))) for j in range(2*n)]
        out = [(x+a*rr*(1 if j % 2 else .70), y0-(.10*rr if j % 2 else -.05*rr), z+b*rr*(1 if j % 2 else .70)) for j, (a, b) in enumerate(P)]; mid = [(x+a*rr*.30, y0+hh*.62, z+b*rr*.30) for a, b in P]; tip = [(x+a*.02, y0+hh, z+b*.02) for a, b in P]
        m.rings([[(x+a*rr*.2, y0+.06*rr, z+b*rr*.2) for a, b in P], out, mid, tip], [[leaf[3]]*(2*n), [leaf[(j//2+i) % 2] if j % 4 < 2 else leaf[1+(j//2) % 2] for j in range(2*n)], leaf[0]])
def yaprakli(m, h=7, r=2.4, leaf=YESILK, x=0, z=0, y=0, g=.22, n=6, dal=3, sub=1):
    """Dallı gövde üstünde birkaç köşeli yaprak öbeği."""
    R = m.rnd; b = h*.42; m.tube([(x, y, z), (x+R.uniform(-.12, .12), y+b*.6, z), (x, y+b*1.15, z)], [g*1.35, g, g*.8], KABUK, 7); [m.tube([(x, y+.22, z), (x+math.cos(a)*g*2.6, y+.02, z+math.sin(a)*g*2.6)], [g*.7, g*.2], KABUK, 4) for a in [2*math.pi*i/4+.4 for i in range(4)]]
    for i in range(dal): a = 2*math.pi*i/dal+R.uniform(-.3, .3); m.tube([(x, y+b*(.75+.1*i), z), (x+math.cos(a)*r*.6, y+b*1.35, z+math.sin(a)*r*.6)], [g*.55, g*.25], KABUK, 5)
    for i in range(n): a = 2.4*i+R.uniform(-.3, .3); q = r*.56*(i > 0)*R.uniform(.8, 1.1); k = R.uniform(.50, .66)*(1.15 if i == 0 else 1); m.blob(r*k, leaf, x+math.cos(a)*q, y+h-r*(.55 if i == 0 else .72+.30*(i % 3)), z+math.sin(a)*q, .15, sub, (1, .86, 1))
def egrelti(m, x=0, z=0, y=0, r=.7, n=8, col=("#6E9A3A", "#4F7A2C")):
    R = m.rnd
    for i in range(n):
        a = 2*math.pi*i/n+R.uniform(-.2, .2); L = r*R.uniform(.85, 1.15); c, s = math.cos(a), math.sin(a); K = [(.05, .05), (.40, .62), (.78, .60), (1.0, .28)]; W = (.03, .17, .13, .01); up = [(x+c*q*L, y+t*L, z+s*q*L) for q, t in K]
        for sd in (-1, 1):
            ed = [(p[0]-s*sd*w*r, p[1]-w*r*.35, p[2]+c*sd*w*r) for p, w in zip(up, W)]
            for j in range(3): A, B, C, D = up[j], up[j+1], ed[j+1], ed[j]; T = [A, B, C, D] if sd < 0 else [D, C, B, A]; m.rings([[(p[0], p[1]-.015, p[2]) for p in T], T], col[(i+j) % 2])
def mantar(m, x, z, r=.3, h=.4, col="#C8332B", y=0, nok=True):
    m.lathe([(0, r*.34), (h, r*.24)], "#F0E6D2", x, y, z, 7); m.lathe([(h-.03, r*.9), (h+r*.12, r), (h+r*.45, r*.72), (h+r*.66, r*.2)], [col, col, shade(col, 1.12)], x, y, z, 9, capcol=shade(col, 1.12)); nok and [m.blob(r*.11, "#F7F0E2", x+math.cos(a)*r*.72, y+h+r*.38, z+math.sin(a)*r*.72, 0, 0) for a in (0, 1.3, 2.5, 3.8, 5.1)]
def tomruk(m, r, L, x=0, y=0, z=0, ax="x", col=KABUK, n=9): m.lathe([(0, r), (L, r)], col if isinstance(col, list) else [col], x, y, z, n, ax, capcol=KESIT); [m.lathe([(q, r*.55), (q+.012, r*.5)], shade(KESIT, .82), x, y, z, n, ax, capcol=shade(KESIT, 1.05)) for q in (L-.005,)]
def ist(m, L, r=.36, kat=3, en=4, x=0, z=0, ax="x"):
    """Piramit tomruk istifi (x boyunca)."""
    for k in range(kat):
        for i in range(en-k): tomruk(m, r, L, x-L/2+m.rnd.uniform(-.12, .12), r+k*r*1.74, z+(i-(en-k-1)/2)*r*2.02, ax, [KABUK, "#7A5638", KABUK2][(i+k) % 3])
def yosunkaya(m, r, x=0, z=0, y=0, k=.8): m.blob(r, KAYA, x, y+r*k*.5, z, .18, 1, (1.2, k, 1), flat=y); m.blob(r*.84, YOSUN, x-.05*r, y+r*k*.98, z-.03*r, .12, 1, (1.15, .36, .95))
def tahta(m, w, h, y0=0, n=None, cols=("#9A6A3C", "#8E6036", "#A87646"), z=0, x=0, dik=True, t=.06):
    """Tahta kaplama cephe (z düzleminde)."""
    n = n or max(3, round((w if dik else h)/.34)); [m.box(w/n*.95, h, t, cols[i % len(cols)], x-w/2+w*(i+.5)/n, y0, z) if dik else m.box(w, h/n*.93, t, cols[i % len(cols)], x, y0+h*i/n, z) for i in range(n)]
def duvarlar(m, w, d): return [(w, dict(z=d/2)), (d, dict(x=w/2, ry=90)), (w, dict(z=-d/2, ry=180)), (d, dict(x=-w/2, ry=-90))]
def kutukev(m, W, D, y, h, r=.17, x=0, z=0, col=KUTUK):
    """Yatay tomruk duvarlı gövde, köşelerde çapraz uçlar."""
    n = int(h/(2*r*.93)); m.box(W-.1, h, D-.1, KABUK2, x, y, z)
    for i in range(n):
        yy = y+r+2*r*.93*i; c = shade(col, .92+.05*(i % 4))
        for s in (-1, 1): m.lathe([(-W/2-.32, r), (W/2+.32, r)], c, x, yy, z+s*D/2, 6, "x", capcol=KESIT); m.lathe([(-D/2-.32, r), (D/2+.32, r)], c, x+s*W/2, yy+r*.93, z, 6, "z", capcol=KESIT)
def cati(m, W, L, y, h, col="#5A6B3A", wall=KUTUK, ov=.6, over=.6, t=.18, x=0, z=0, kiremit=True, sirt="x"):
    """Beşik çatı; mahya x (öne eğimli) ya da z (önden üçgen)."""
    with m.at(x, y, z, ry=0 if sirt == "z" else 90):
        a, b = (W, L) if sirt == "z" else (L, W); s = h/(a/2); m.prism([(-a/2, 0), (a/2, 0), (0, h)], b, wall, "z", -b/2)
        for q in (-1, 1):
            P = [(0, h+.02), (0, h+t+.02), (q*(a/2+ov), -s*ov+t), (q*(a/2+ov), -s*ov)]; m.prism(P, b+2*over, col, "z", -b/2-over)
            if kiremit: [m.prism([(q*(a/2+ov)*u, h+t+.02-(h+s*ov)*u+.0), (q*(a/2+ov)*(u+.05), h+t+.02-(h+s*ov)*(u+.05)), (q*(a/2+ov)*(u+.05), h+t+.10-(h+s*ov)*(u+.05)), (q*(a/2+ov)*u, h+t+.05-(h+s*ov)*u)], b+2*over-.05, shade(col, .84), "z", -b/2-over+.025) for u in (.18, .42, .66, .90)]
        m.box(.3, .14, b+2*over+.1, shade(col, .7), 0, h+t-.02, 0)
