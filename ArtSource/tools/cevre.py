"""Çevre parçaları (yeni tarz): cephe, çatı, ağaç, sokak donatısı. Bütün dünyalar kullanır. Metre; yola bakan yüz +Z."""
import math, random
import numpy as np
from poly import M, ngon, rrect, shade, mix, inset
GLASS, GLASSB, FRAME, CONC, CONCD, STEEL, DARK, WOOD = "#33485A", "#4E7FA8", "#EDE7DA", "#B9B6AE", "#8F8D88", "#8A929B", "#2B2F35", "#9A6A3C"
BRICK, BROWN, SAND, CREAM, SLATE, BRONZE = "#B8593A", "#8A4A34", "#D9A95A", "#E6DCC6", "#5A6069", "#5B4A3A"
LEAF = ["#A9C23F", "#8DAE33", "#6E9429", "#4F7422"]; PINE = ["#5F8F4E", "#4A7A42", "#386437", "#2A4F2C"]; TRUNK = "#6F4E37"; GRASS = "#7FA03A"
RED, YEL, BLUE, WHITE, GREEN, ORANGE = "#C8332B", "#F2B91E", "#2C64B8", "#F3F1EC", "#3E7F4A", "#E2702A"

def world(m, p, d=False):
    """Yerel nokta/yönü model uzayına çevirir (hareket ekseni için)."""
    A = m.X[-1]; v = A[:3, :3] @ np.array(p, float)
    if d: return [round(float(q), 4) for q in v/np.linalg.norm(v)]
    return [round(float(q), 4) for q in v+A[:3, 3]]
def moving(m, name, pivot, axis, kind, amount, speed, trigger, f):
    """Hareketli parça; model başına aynı addan yalnız ilki hareketlidir (çizim sayısı az kalsın)."""
    if name in m.moves: f(m); return
    m.move(name, kind, world(m, pivot), world(m, axis, True), amount, speed, trigger)
    with m.part(name): f(m)
def spin(m, name, pivot, axis, speed, f): moving(m, name, pivot, axis, "spin", 360, speed, "always", f)
def swing(m, name, pivot, axis, f, amount=6, speed=1.0, trigger="always"): moving(m, name, pivot, axis, "swing", amount, speed, trigger, f)
def flagpole(m, x, y, z, h=4, col=RED, w=1.4, fh=.85, name="flag"):
    m.cyl(.055, h, STEEL, x, y, z, 6, r2=.035); m.blob(.08, YEL, x, y+h+.04, z, 0, 0)
    def f(m):
        n = 4; P = [(x+.05+w*i/n, y+h-.08-.05*math.sin(i*1.3), z+.13*math.sin(i*1.7)) for i in range(n+1)]
        for a, b in zip(P, P[1:]): q = lambda p, t, dy: (p[0], p[1]-dy, p[2]+t); m.rings([[q(a, .015, fh), q(b, .015, fh), q(b, -.015, fh), q(a, -.015, fh)], [q(a, .015, 0), q(b, .015, 0), q(b, -.015, 0), q(a, -.015, 0)]], col)
    swing(m, name, (x, y+h, z), (0, 1, 0), f, 10, 1.4)
def four(w, d):
    """Dört cephe: (genişlik, yerleştirme) ön, sağ(+X), arka, sol."""
    return ((w, dict(z=d/2)), (d, dict(x=w/2, ry=90)), (w, dict(z=-d/2, ry=180)), (d, dict(x=-w/2, ry=-90)))
def window(m, x, y, w=1.1, h=1.6, frame=FRAME, glass=GLASS, sill=True, bars=1, arch=False, depth=.10, lintel=None):
    """Cephe düzleminde (z=0, dışarı +Z) tek pencere: çerçeve, geride cam, denizlik, üst söve."""
    t = .11
    for a, b, c, d in ((x-w/2-t/2, y, t, h), (x+w/2+t/2, y, t, h)): m.box(c, d, depth, frame, a, b, depth/2-.01)
    m.box(w+2*t, t, depth, frame, x, y+h, depth/2-.01); m.box(w, h, .05, glass, x, y, .005)
    for i in range(bars): m.box(.05, h, .05, frame, x-w/2+w*(i+1)/(bars+1), y, .035)
    if bars: m.box(w, .05, .05, frame, x, y+h*.52, .035)
    if sill: m.box(w+.42, .12, depth+.12, lintel or frame, x, y-.12, depth/2+.03)
    if lintel: m.box(w+.42, .22, depth+.05, lintel, x, y+h+t, depth/2)
def windows(m, W, cols, ys, w=1.1, h=1.6, skip=(), pad=.9, **k):
    """Bir cepheye sıra sıra pencere; skip = {(sütun, satır)}."""
    for i in range(cols):
        x = 0 if cols == 1 else -(W/2-pad-w/2)+(W-2*pad-w)*i/(cols-1)
        for j, y in enumerate(ys):
            if (i, j) not in skip: window(m, x, y, w, h, **k)
def around(m, bw, bd, cols, ys, x=0, z=0, sides=(0, 1, 2, 3), **k):
    """cols = (ön/arka, yan) sütun sayısı."""
    for i, (W, p) in enumerate(four(bw, bd)):
        if i in sides:
            with m.at(x=p.get("x", 0)+x, z=p.get("z", 0)+z, ry=p.get("ry", 0)): windows(m, W, cols[i % 2], ys, **k)
def cornice(m, w, d, y, col, h=.5, out=.35, x=0, z=0, dent=True):
    m.box(w+.2, h*.35, d+.2, col, x, y, z); m.box(w+out*2, h*.4, d+out*2, col, x, y+h*.35+h*.12, z, .05); m.box(w+out, h*.14, d+out, shade(col, .85), x, y+h*.35, z)
    if dent:
        for i, (W, p) in enumerate(four(w, d)):
            if i == 2: continue
            with m.at(x=p.get("x", 0)+x, z=p.get("z", 0)+z, ry=p.get("ry", 0)):
                n = max(2, int(W/.9))
                for j in range(n): m.box(.16, h*.32, .22, shade(col, .92), -W/2+W*(j+.5)/n, y+h*.05, .15)
def parapet(m, w, d, y, col, h=.8, t=.25, cap=None, x=0, z=0, roof="#8B8C8E"):
    m.box(w-.02, .12, d-.02, roof, x, y, z)
    for W, p in four(w-t, d-t):
        with m.at(x=p.get("x", 0)+x, z=p.get("z", 0)+z, ry=p.get("ry", 0)): m.box(W+t*(1 if "ry" not in p or p["ry"] == 180 else -1), h, t, col, 0, y, 0); m.box(W+t*(1.3 if "ry" not in p or p["ry"] == 180 else -.7), .1, t+.1, cap or shade(col, .85), 0, y+h, 0)
def door(m, x, w=1.2, h=2.3, col="#5A3B28", frame=FRAME, y=0, glass=True, steps=0, stepcol=CONC):
    y0 = y+steps*.18; m.box(w+.34, h+.2, .14, frame, x, y0, .05); m.box(w, h, .12, col, x, y0, .10, .02)
    if glass: m.box(w*.64, h*.42, .04, GLASS, x, y0+h*.48, .165)
    m.box(.05, .24, .06, YEL, x+w*.36, y0+h*.42, .18)
    for i in range(steps): m.box(w+.9, .18, .34*(steps-i)+.1, shade(stepcol, 1-.03*i), x, y+i*.18, .17*(steps-i)+.04)
def awning(m, x, y, w, d=1.1, h=.62, a=RED, b=WHITE, n=None, flap=.22):
    """Çizgili tente: her şerit ayrı katı."""
    n = n or max(3, round(w/.42)); s = w/n
    for i in range(n): m.prism([(0, y), (d, y-h), (d, y-h-flap), (d-.04, y-h-flap), (d-.04, y-h-.05), (0, y-.07)], s*.995, a if i % 2 == 0 else b, "x", x-w/2+i*s)
def shopfront(m, W, y=0, h=3.2, col="#2F5D50", sign=None, awn=(RED, WHITE), door_at=.0, glass=GLASSB, base=None):
    """Zemin kat dükkân cephesi (z=0 düzleminde)."""
    m.box(W, .5, .14, base or shade(col, .8), 0, y, .06); m.box(W, .62, .22, col, 0, y+h-.62, .10, .03)
    for x in (-W/2+.12, W/2-.12): m.box(.24, h-.6, .22, col, x, y, .10)
    n = max(2, round((W-1.4)/1.7)); dx = door_at*W
    m.box(1.1, h-.75, .12, shade(col, .75), dx, y, .10); m.box(.8, h-1.15, .05, glass, dx, y+.28, .17); m.box(.05, .5, .06, YEL, dx+.32, y+1.0, .20)
    for a, b in ((-W/2+.24, dx-.6), (dx+.6, W/2-.24)):
        if b-a < .5: continue
        k = max(1, round((b-a)/1.6)); s = (b-a)/k
        for i in range(k): m.box(s-.10, h-1.24, .05, glass, a+s*(i+.5), y+.5, .06); m.box(.10, h-1.1, .14, col, a+s*(i+1)-.02, y+.5, .08)
    if sign:
        m.box(min(W*.62, 4.2), .46, .10, sign[0], 0, y+h-.54, .25, .02)
        for i in range(sign[2] if len(sign) > 2 else 5): q = min(W*.62, 4.2)*.72; k = sign[2] if len(sign) > 2 else 5; m.box(q/k*.62, .20, .04, sign[1], -q/2+q*(i+.5)/k, y+h-.41, .31)
    if awn: awning(m, 0, y+h-.66, W-.3, 1.15, .5, *awn)
def acunit(m, x, y, z, k=1, col="#D9DBD8"):
    with m.at(x, y, z, k=k): m.box(1.1, .85, .8, col, 0, .08, 0, .04); m.cyl(.34, .03, DARK, 0, .93, 0, 10); spin(m, 'fan', (0, .97, 0), (0, 1, 0), 2.0, lambda m: [m.box(.56, .02, .10, '#8F979C', 0, .965, 0), m.box(.10, .02, .56, '#8F979C', 0, .966, 0)]); m.box(.9, .5, .03, "#9DA3A6", 0, .25, .40); [m.box(.1, .1, .8, STEEL, q, 0, 0) for q in (-.42, .42)]
def dish(m, x, y, z, r=.42, ry=30):
    with m.at(x, y, z, ry=ry): m.cyl(.04, .55, STEEL, n=6); 
    with m.at(x, y+.72, z, ry=ry, rx=-28): m.lathe([(-.10, .05), (-.02, r*.7), (.08, r), (.05, r*.72), (-.04, .03)], ["#C9CDD0", "#C9CDD0", WHITE, WHITE], 0, 0, 0, 10, "z"); m.tube([(0, 0, 0), (0, 0, .34)], .018, DARK, 4)
def watertank(m, x, y, z, r=1.5, h=2.6, leg=2.2, wood="#A5662F"):
    with m.at(x, y, z):
        for i in range(4): a = math.pi/4+i*math.pi/2; c, s = math.cos(a)*r*.82, math.sin(a)*r*.82; m.tube([(c*1.12, 0, s*1.12), (c, leg, s)], .09, BRONZE, 4); a2 = a+math.pi/2; m.tube([(c*1.1, .3, s*1.1), (math.cos(a2)*r*.83, leg-.2, math.sin(a2)*r*.83)], .04, BRONZE, 4)
        m.cyl(r*1.08, .16, BRONZE, 0, leg, 0, 12); n = 14
        for i in range(n):
            a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n; m.rings([[(r*math.cos(a), leg+.16, -r*math.sin(a)), (r*math.cos(b), leg+.16, -r*math.sin(b)), (.05*math.cos(b), leg+.16, -.05*math.sin(b))], [(r*.95*math.cos(a), leg+h, -r*.95*math.sin(a)), (r*.95*math.cos(b), leg+h, -r*.95*math.sin(b)), (.05*math.cos(b), leg+h, -.05*math.sin(b))]], wood if i % 2 else shade(wood, .88))
        for q in (.2, .5, .8): m.lathe([(0, r*1.0), (0, r*1.03), (.07, r*1.03), (.07, r*1.0)], DARK, 0, leg+.16+(h-.3)*q, 0, 14)
        m.lathe([(0, r*1.10), (.10, r*1.10), (r*.62, .10), (r*.62+.2, .05)], [shade(wood, .7), shade(wood, .62), DARK], 0, leg+h, 0, 14); m.tube([(r*.99, .1, 0), (r*.99, leg+h, 0)], .035, STEEL, 4)
def skylight(m, x, y, z, w=2.4, d=1.6, h=.7): m.box(w, .25, d, CONCD, x, y, z); m.rings([[(x-w/2+.1, y+.25, z+d/2-.1), (x+w/2-.1, y+.25, z+d/2-.1), (x+w/2-.1, y+.25, z-d/2+.1), (x-w/2+.1, y+.25, z-d/2+.1)], [(x-w/2+.6, y+h, z+.05), (x+w/2-.6, y+h, z+.05), (x+w/2-.6, y+h, z-.05), (x-w/2+.6, y+h, z-.05)]], GLASSB)
def solar(m, x, y, z, n=2, ry=0):
    with m.at(x, y, z, ry=ry):
        for i in range(n):
            with m.at((i-(n-1)/2)*1.75, .45, 0, rx=28): m.box(1.65, .07, 1.05, "#D5D9DD", 0, 0, 0); m.box(1.55, .02, .95, "#24407A", 0, .07, 0); [m.box(.03, .02, .95, "#8FA6C8", -.52+.52*q, .082, 0) for q in range(3)]
            m.box(.08, .5, .08, STEEL, (i-(n-1)/2)*1.75, 0, -.25)
def vent(m, x, y, z, h=1.0, r=.18): m.cyl(r, h, STEEL, x, y, z, 8); m.cyl(r*1.7, .12, STEEL, x, y+h, z, 8, r2=r*.6)
def chimney(m, x, y, z, w=.8, h=1.6, col=BRICK): m.box(w, h, w*.8, col, x, y, z); m.box(w+.16, .16, w*.8+.16, CONC, x, y+h, z); m.cyl(.14, .4, "#A3512F", x-.15, y+h+.16, z, 7); m.cyl(.14, .32, "#A3512F", x+.18, y+h+.16, z, 7)
def escape(m, W, ys, x=0, w=3.0):
    """Yangın merdiveni: sahanlık, korkuluk, eğik merdiven (z=0 cephesinde)."""
    C = "#30353B"
    for i, y in enumerate(ys):
        m.box(w, .07, 1.0, C, x, y, .55)
        for h in (.5, .95): m.tube([(x-w/2, y+h, .1), (x-w/2, y+h, 1.03), (x+w/2, y+h, 1.03), (x+w/2, y+h, .1)], .028, C, 4)
        for q in range(6): m.box(.03, .95, .03, C, x-w/2+w*q/5, y, 1.03)
        if i < len(ys)-1:
            s = 1 if i % 2 else -1; H = ys[i+1]-y
            for zz in (.45, .85): m.tube([(x-s*w*.38, y+.05, zz), (x+s*w*.30, y+H, zz)], .035, C, 4)
            for q in range(7): t = (q+.5)/7; m.box(.24, .03, .42, C, x-s*w*.38+s*w*.68*t, y+H*t, .65)
def railing(m, x0, x1, y, z=0, h=1.0, col=DARK, n=None, r=.022):
    n = n or max(2, int((x1-x0)/.25)); m.box(x1-x0, .05, .05, col, (x0+x1)/2, y+h, z); m.box(x1-x0, .04, .04, col, (x0+x1)/2, y+.08, z)
    for i in range(n+1): m.box(r*2, h, r*2, col, x0+(x1-x0)*i/n, y, z)
def balcony(m, x, y, w=2.6, d=1.2, slab=CONC, rail=DARK, solid=False):
    m.box(w, .18, d, slab, x, y, d/2, .02)
    if solid: m.box(w, .9, .08, solid, x, y+.18, d-.05); [m.box(.08, .9, d-.1, solid, x+q*(w/2-.04), y+.18, d/2) for q in (-1, 1)]
    else:
        railing(m, x-w/2+.05, x+w/2-.05, y+.18, d-.06, .9, rail, max(3, int(w/.3)))
        for q in (-1, 1): m.box(.04, .05, d-.1, rail, x+q*(w/2-.05), y+1.08, d/2)
def sidewalk(m, w, d, h=.16, col="#C3C0B8"): m.box(w, h, d, col, 0, 0, 0, .04)
# --- doğa
def tree(m, h=6, r=2.2, leaf=LEAF, trunk=TRUNK, n=7, lean=.0, bare=.42, x=0, z=0, flat=1.0, tr=.16, sub=1, y=0):
    """Öbek yapraklı ağaç: kıvrımlı gövde, birkaç dal, üst üste binen köşeli öbekler."""
    R = m.rnd; b = h*bare; P = [(x, y, z), (x+R.uniform(-.12, .12)+lean*.3, y+b*.5, z+R.uniform(-.12, .12)), (x+lean, y+b, z), (x+lean*1.3, y+b+h*.18, z)]
    m.tube(P, [tr*1.7, tr*1.15, tr, tr*.6], trunk, 7); c = (x+lean*1.2, y+b+(h-b)*.45, z)
    for i in range(4): a = 2*math.pi*i/4+R.uniform(-.3, .3); m.tube([(P[2][0], P[2][1]-.25, P[2][2]), (c[0]+math.cos(a)*r*.6, c[1]-.05, c[2]+math.sin(a)*r*.6)], [tr*.55, tr*.25], trunk, 5)
    m.blob(r*.78, leaf, c[0], c[1]+(h-b)*.22*flat, c[2], .13, sub, (1, .80*flat, 1))
    for i in range(n):
        a = 2*math.pi*i/n+R.uniform(-.25, .25); q = R.uniform(.55, .78); k = R.uniform(.42, .60); m.blob(r*k, leaf, c[0]+math.cos(a)*r*q, c[1]+R.uniform(-.16, .20)*(h-b)*flat, c[2]+math.sin(a)*r*q, .15, 1, (1, .78, 1))
def cypress(m, h=5, r=.7, leaf=PINE, x=0, z=0, y=0): m.cyl(.12, .5, TRUNK, x, y, z, 6); m.lathe([(0, r*.45), (h*.12, r*.95), (h*.35, r), (h*.65, r*.72), (h*.88, r*.32), (h, .02)], [leaf[3], leaf[2], leaf[1], leaf[1], leaf[0]], x, y+.35, z, 8)
def pine(m, h=7, r=1.9, leaf=PINE, tiers=4, x=0, z=0, snow=None, y=0):
    m.cyl(.17, h*.25, TRUNK, x, y, z, 7, r2=.13); R = m.rnd; y0 = h*.16
    for i in range(tiers):
        t = i/tiers; a = y+y0+(h-y0)*t*.92; q = r*(1-t*.80); H = (h-y0)/tiers*1.55; ph = R.uniform(0, 1); k = 9
        P = [(x+q*(1 if j % 2 else .80)*math.cos(2*math.pi*(j+ph)/(k*2)), a-(.0 if j % 2 == 0 else H*.10), z-q*(1 if j % 2 else .80)*math.sin(2*math.pi*(j+ph)/(k*2))) for j in range(k*2)]
        T = [(x+(p[0]-x)*.12, a+H, z+(p[2]-z)*.12) for p in P]; mid = [(x+(p[0]-x)*.55, a+H*.42, z+(p[2]-z)*.55) for p in P]
        m.rings([P, mid, T], [snow or leaf[min(3, 2-(i % 2))], snow or leaf[1 if i % 2 else 0]], capcol=leaf[3])
def palm(m, h=6.5, leaf=("#8FB53A", "#6F9A2E"), x=0, z=0, y=0, lean=.5, n=9):
    P = [(x+lean*(t*t), y+h*t, z) for t in (0, .2, .4, .6, .8, 1)]; m.tube(P, [.30, .24, .21, .19, .17, .15], "#A9794A", 8)
    for i in range(1, 9): t = i/9; m.lathe([(0, .20), (.09, .25-.08*t), (.13, .18)], "#8E6239", x+lean*t*t, y+h*t, z, 8)
    c = (x+lean, y+h, z); m.blob(.28, "#7E5A2E", *c, .1, 0)
    for i in range(n):
        a = 2*math.pi*i/n; L = 2.5+.3*(i % 2); ca, sa = math.cos(a), math.sin(a); up = .55 if i % 2 else .85; pr = [(0, 0), (.30, up*.72), (.62, up*.55), (.88, -.15), (1.0, -.75)]; wd = [.10, .34, .40, .26, .03]
        for s in (1, -1):
            top = [(c[0]+ca*L*u, c[1]+v, c[2]-sa*L*u) for u, v in pr]; ed = [(p[0]-sa*s*w_, p[1]-.16*w_/.4-.05, p[2]-ca*s*w_) for p, w_ in zip(top, wd)]
            V = top+ed+[(p[0], p[1]-.05, p[2]) for p in top]+[(p[0], p[1]-.05, p[2]) for p in ed]; k = len(pr); F = []
            for j in range(k-1): F += [(j, j+1, k+j+1, k+j), (2*k+j, 3*k+j, 3*k+j+1, 2*k+j+1), (k+j, k+j+1, 3*k+j+1, 3*k+j), (j+1, j, 2*k+j, 2*k+j+1)]
            F += [(0, k, 3*k, 2*k), (k-1, 3*k-1, 4*k-1, 2*k-1)]
            m.add(V, F if s < 0 else [f[::-1] for f in F], leaf[(i+(s > 0)) % 2])
def bush(m, r=.7, leaf=LEAF, n=4, x=0, z=0, y=0, flower=None):
    R = m.rnd; m.blob(r, leaf, x, y+r*.55, z, .14, 1, (1.1, .82, 1), flat=y)
    for i in range(n): a = 2*math.pi*i/n+R.uniform(-.3, .3); m.blob(r*R.uniform(.5, .7), leaf, x+math.cos(a)*r*.85, y+r*.38, z+math.sin(a)*r*.85, .15, 1, (1, .85, 1), flat=y)
    if flower:
        for i in range(14): a, q = R.uniform(0, 6.28), R.uniform(.3, 1.15); m.blob(.07, flower, x+math.cos(a)*r*q, y+r*(1.32-.62*q*q), z+math.sin(a)*r*q, .1, 0)
def hedge(m, w, h=.9, d=.7, leaf=LEAF, x=0, y=0, z=0):
    n = max(2, int(w/.75)); R = m.rnd
    for i in range(n): m.blob(1, leaf, x-w/2+w*(i+.5)/n, y+h*.5, z, .07, 1, (w/n*.72, h*.56*R.uniform(.94, 1.06), d*.58), flat=y)
def rock(m, r=1.0, col=("#A9A59C", "#8F8B83", "#75726C"), x=0, y=0, z=0, sq=(1.2, .75, 1), sub=1): m.blob(r, col, x, y+r*sq[1]*.55, z, .20, sub, sq, flat=y)
def grass(m, n=9, h=.45, r=.4, col=("#8FB03C", "#6F9230"), x=0, y=0, z=0):
    R = m.rnd
    for i in range(n):
        a, q = R.uniform(0, 6.28), R.uniform(0, r); px, pz = x+math.cos(a)*q, z+math.sin(a)*q; k = R.uniform(.7, 1.2)*h; b = R.uniform(0, 6.28); w = .045; dx, dz = math.cos(b)*w, math.sin(b)*w; lx, lz = math.cos(a)*k*.35, math.sin(a)*k*.35
        m.rings([[(px-dx, y, pz-dz), (px+dz*.5, y, pz-dx*.5), (px+dx, y, pz+dz)][::1], [(px-dx*.7+lx*.4, y+k*.6, pz-dz*.7+lz*.4), (px+dz*.35+lx*.4, y+k*.6, pz-dx*.35+lz*.4), (px+dx*.7+lx*.4, y+k*.6, pz+dz*.7+lz*.4)], [(px-dx*.05+lx, y+k, pz-dz*.05+lz), (px+dz*.05+lx, y+k, pz-dx*.05+lz), (px+dx*.05+lx, y+k, pz+dz*.05+lz)]], col[i % len(col)])
def cloud(m, r=3, n=6, x=0, y=0, z=0):
    R = m.rnd
    for i in range(n): t = (i-(n-1)/2)/n*2; m.blob(r*(1-.55*t*t)*R.uniform(.8, 1.0), ["#FFFFFF", "#F2F5F8", "#DCE4EC"], x+t*r*2.0, y+r*.7, z+R.uniform(-.5, .5)*r, .08, 1, (1.1, .72, 1), flat=y+r*.25)
def planter(m, w=1.6, d=.7, h=.6, col=CONC, x=0, z=0, y=0): m.box(w, h, d, col, x, y, z, .04); m.box(w-.16, .04, d-.16, "#5A4030", x, y+h-.02, z)
def bollard(m, x=0, z=0, h=.95, a=YEL, b=DARK): 
    for i in range(4): m.cyl(.09, h/4, a if i % 2 == 0 else b, x, h/4*i, z, 8)
    m.cyl(.09, .06, a, x, h, z, 8, r2=.04)
