"""Seyirci, tribün iskeleti, kafes direk gibi yarış alanı parçaları (bütün dünyalar)."""
import math
from cevre import *
SKIN = ["#E8B890", "#C98E62", "#8A5A3C", "#F0C9A4"]; CLOTH = ["#C8332B", "#F2B91E", "#2C64B8", "#F3F1EC", "#3E7F4A", "#E2702A", "#2B2F35", "#7A4FA0", "#3FA7B8"]; HAIR = ["#2A1D16", "#5B3A22", "#17181B", "#B98A4E"]
def sitter(m, x, y, z, k=1):
    R = m.rnd; c = R.choice(CLOTH); m.box(.40*k, .52*k, .26*k, c, x, y, z); m.box(.36*k, .16*k, .38*k, R.choice(["#2E3A52", "#3A3F46", "#6B5A48"]), x, y, z+.22*k); m.box(.22*k, .24*k, .22*k, R.choice(SKIN), x, y+.54*k, z); m.box(.25*k, .10*k, .25*k, R.choice(HAIR+CLOTH[:3]), x, y+.74*k, z-.01)
    if R.random() < .22: [m.box(.10*k, .42*k, .10*k, c, x+s*.22*k, y+.45*k, z+.04) for s in (-1, 1)]
def person(m, x=0, z=0, y=0, top=None, leg="#2E3A52", ry=0, hat=None, arm=0, skin=None):
    """Ayakta duran, köşeli küçük insan (1.75 m)."""
    R = m.rnd; top = top or R.choice(CLOTH); sk = skin or R.choice(SKIN)
    with m.at(x, y, z, ry=ry):
        [m.box(.16, .80, .19, leg, s*.10, .06, 0) or m.box(.17, .09, .29, "#1C1E22", s*.10, 0, .04) for s in (-1, 1)]; m.box(.42, .58, .25, top, 0, .84, 0, .04); m.box(.21, .24, .22, sk, 0, 1.46, 0, .03); m.box(.25, .11, .26, hat or R.choice(HAIR), 0, 1.65, -.01, .02)
        for s in (-1, 1):
            up = arm and (arm > 1 or s > 0); m.tube([(s*.25, 1.36, 0), (s*.36, 1.62 if up else 1.10, .05), (s*(.34 if up else .30), 1.92 if up else .86, .10)], .058, top, 5); m.box(.10, .11, .10, sk, s*(.34 if up else .30), 1.92 if up else .76, .10)
def rows(m, W, n, y0, z0, rise=.42, dep=.82, seat="#2C64B8", x0=0, fill=.7, base="#B9B6AE", seat2=None):
    """Kademeli oturma: öne (+Z) bakar; her sıra arkaya ve yukarı gider."""
    for r in range(n):
        y, z = y0+r*rise, z0-r*dep; m.box(W, y+.02 if r == 0 else rise+.08, dep+.04, base, x0, 0 if r == 0 else y-rise-.06, z); k = max(2, int(W/.62))
        m.box(W-.2, .10, .40, seat if (r % 4) < 2 or not seat2 else seat2, x0, y+.32, z-.05); m.box(W-.2, .34, .06, seat if (r % 4) < 2 or not seat2 else seat2, x0, y+.42, z-.26)
        for i in range(k):
            if m.rnd.random() < fill: sitter(m, x0-W/2+W*(i+.5)/k+m.rnd.uniform(-.05, .05), y+.42, z-.05, m.rnd.uniform(.92, 1.04))
def lattice(m, x, z, h, s=.6, col="#8A929B", y=0, r=.045, n=None):
    """Dört ayaklı kafes direk."""
    n = n or max(2, int(h/1.1)); c = [(x+a*s/2, z+b*s/2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for a, b in c: m.box(r*2, h, r*2, col, a, y, b)
    for i in range(n):
        for j in range(4): a, b = c[j], c[(j+1) % 4]; a, b = (a, b) if i % 2 else (b, a); m.tube([(a[0], y+h*i/n, a[1]), (b[0], y+h*(i+1)/n, b[1])], r*.6, col, 4)
def beam(m, a, b, s=.6, col="#8A929B", r=.045, n=None):
    """x boyunca yatay kafes kiriş, a=(x0,y,z) b=(x1,y,z)."""
    L = b[0]-a[0]; n = n or max(3, int(L/1.0)); y, z = a[1], a[2]
    for dy in (0, s):
        for dz in (-s/2, s/2): m.box(L, r*2, r*2, col, (a[0]+b[0])/2, y+dy, z+dz)
    for i in range(n):
        for dz in (-s/2, s/2): p, q = (0, s) if i % 2 else (s, 0); m.tube([(a[0]+L*i/n, y+p, z+dz), (a[0]+L*(i+1)/n, y+q, z+dz)], r*.6, col, 4)
def canopy(m, w, d, y, col="#F3F1EC", z=0, x=0, n=5, tilt=.9, rib="#5D666E", th=.16):
    """Öne yükselen konsol çatı, altında kaburgalar."""
    m.prism([(z-d/2, y), (z+d/2, y+tilt), (z+d/2, y+tilt+th), (z-d/2, y+th*1.6)], w, col, "x", x-w/2)
    for i in range(n): q = x-w/2+.25+(w-.5)*i/(n-1); m.prism([(z-d/2, y-.45), (z+d/2-.3, y+tilt-.10), (z+d/2-.3, y+tilt), (z-d/2, y)], .14, rib, "x", q-.07)
def flagrow(m, n, step, h=5, cols=CLOTH, x0=None, y=0, z=0, w=1.3):
    x0 = -(n-1)*step/2 if x0 is None else x0
    for i in range(n): flagpole(m, x0+i*step, y, z, h, cols[i % len(cols)], w, .8, name="flag")
def blocks(m, w, h, x, y, z, cols, nx, ny, d=.03):
    """Damalı ya da renkli bloklu yüz (yazı yerine desen)."""
    for i in range(nx):
        for j in range(ny): m.box(w/nx, h/ny, d, cols[(i+j) % len(cols)], x-w/2+w*(i+.5)/nx, y+h*j/ny, z)
def chev(m, w, h, x, y, z, col, n=5, d=.02, dirx=1):
    s = w/n
    for i in range(n): a = x-w/2+s*i; m.prism([(a, y), (a+s*.5, y), (a+s*.5+dirx*s*.32, y+h/2), (a+s*.5, y+h), (a, y+h), (a+dirx*s*.32, y+h/2)] if dirx > 0 else [(a+s*.5, y), (a+s, y), (a+s-s*.32, y+h/2), (a+s, y+h), (a+s*.5, y+h), (a+s*.5-s*.32, y+h/2)], d, col, "z", z)
