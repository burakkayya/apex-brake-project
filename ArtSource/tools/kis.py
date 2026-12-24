"""Kış parçaları: karlı beşik çatı, kar şapkası, sarkıt, tomruk duvar, karlı çam, kar yığını (Kar ve Dağ dünyaları kullanır)."""
import math
from halk import *
KAR, BUZ = ["#F6FAFD", "#E3EDF4", "#C6D8E6"], ["#D3EEF9", "#A6D8EE", "#6FB6DA"]
SNOW, SNOW2, ICE1, ICE2, LOG, LOGD, STONE = "#F4F9FC", "#D9E6EF", "#BFE6F6", "#7FC4E4", "#A8703C", "#7C4E2A", "#8D9299"
KCAM = ["#3F6F55", "#2F5946", "#234838", "#17332A"]
def slab(m, W, L, y, h, t, col, ov, front, x=0, z=0, cut=0.0, th2=None):
    """Beşik çatı tabakası: açıklık W, mahya boyu L; ov saçak, cut kenardan içeri çekme."""
    a = W/2+ov-cut; s = h/(W/2); e = y-s*(ov-cut); P = [(-a, e), (0, y+h), (a, e), (a, e+(th2 or t)), (0, y+h+t), (-a, e+(th2 or t))]
    if front: m.prism([(px+x, py) for px, py in P], L, col, "z", z-L/2)
    else: m.prism([(pz+z, py) for pz, py in P], L, col, "x", x-L/2)
def roof(m, W, L, y, h, col="#5B3A2A", wall=None, ov=.6, over=.6, t=.16, snow=.26, front=True, x=0, z=0, ice=True):
    """Karlı beşik çatı. front: üçgen alınlık yola (+Z) bakar; W açıklık, L derinlik."""
    if wall:
        T = [(-W/2, y-.01), (W/2, y-.01), (0, y+h)]
        if front: m.prism([(a+x, b) for a, b in T], L, wall, "z", z-L/2)
        else: m.prism([(a+z, b) for a, b in T], L, wall, "x", x-L/2)
    slab(m, W, L+2*over, y, h, t, col, ov, front, x, z); s = h/(W/2)
    if snow: 
        u = t*math.sqrt(1+s*s)*.98; slab(m, W, L+2*over-.24, y+u, h, snow, KAR[0], ov, front, x, z, .16, snow*.72)
        n = max(3, int(L/1.4)); R = m.rnd
        for i in range(n):
            for q in (-1, 1): a = W/2+ov-.28-R.uniform(0, .5); l = -L/2+L*(i+.5)/n+R.uniform(-.2, .2); r = R.uniform(.20, .34); yy = y-s*(a-W/2)+u+snow*.5; m.blob(r, KAR, *((x+q*a, yy, z+l) if front else (x+l, yy, z+q*a)), .1, 0, (1.5, .55, 1.6))
    if ice:
        n = max(3, int(L/.55)); R = m.rnd; a = W/2+ov-.06; e = y-s*ov
        for i in range(n):
            for q in (-1, 1): l = -(L/2+over)+(L+2*over)*(i+.5)/n; k = R.uniform(.18, .52); px, pz = (x+q*a, z+l) if front else (x+l, z+q*a); m.cyl(.012, k, ICE1, px, e-k+.03, pz, 5, r2=.05)
def cap(m, w, d, y, x=0, z=0, h=.22, sag=.08):
    """Düz yüzey üstünde yumuşak kar şapkası."""
    f = lambda a, b, q: [(x-a/2, q, z+b/2), (x-a/4, q-.02, z+b/2+.04), (x+a/4, q+.01, z+b/2+.03), (x+a/2, q, z+b/2), (x+a/2, q, z-b/2), (x-a/2, q, z-b/2)]
    m.rings([f(w+sag, d+sag, y), f(w+sag*1.4, d+sag*1.4, y+h*.55), f(w-.12*min(w, 2), d-.12*min(d, 2), y+h)], [KAR[1], KAR[0]], capcol=KAR[0])
def drift(m, w, d=1.2, h=.5, x=0, z=0, y=0, n=None):
    """Duvar dibinde kar birikintisi."""
    R = m.rnd; n = n or max(2, int(w/1.1))
    for i in range(n): m.blob(1, KAR, x-w/2+w*(i+.5)/n, y+.02, z+R.uniform(-.12, .12), .07, 1, (w/n*.86, h*R.uniform(.7, 1.15), d*.55), flat=y)
def mound(m, w, d, h, x=0, z=0, y=0, sub=2, col=KAR): m.blob(1, col, x, y+.01, z, .06, sub, (w/2, h, d/2), flat=y)
def logs(m, w, d, y, h, x=0, z=0, r=.16, col=LOG, end="#D8A868"):
    """Köşede birbirine geçen tomruk duvar."""
    n = max(2, round(h/(r*1.86))); s = h/n
    for i in range(n):
        yy = y+s*(i+.5); c = col if i % 2 else shade(col, .88)
        for q in (-1, 1): m.cyl(r, w+.7, c, x-(w+.7)/2, yy, z+q*(d/2-r), 7, axis="x", capcol=end); m.cyl(r, d+.7, c, x+q*(w/2-r), yy+s*.5 if i < n-1 else yy-.01, z-(d+.7)/2, 7, axis="z", capcol=end)
    m.box(w-r*2, h, d-r*2, shade(col, .7), x, y, z)
def stones(m, w, h, x=0, y=0, z=0, t=.14, cols=("#8D9299", "#7B8087", "#A0A4A8", "#6D7278")):
    """Taş örgü kaplama (z düzleminde)."""
    R = m.rnd; ny = max(1, round(h/.42)); s = h/ny; m.box(w, h, t*.6, "#5E636A", x, y, z)
    for j in range(ny):
        a = -w/2
        while a < w/2-.05: q = min(R.uniform(.45, .85), w/2-a); m.box(max(.1, q-.05), s-.05, t, R.choice(cols), x+a+q/2, y+j*s+.025, z+R.uniform(0, .05)); a += q
def warm(m, x, y, w=1.0, h=1.2, z=0, frame="#F3EDE0", bars=1, shut=None, box=False):
    """Kışlık pencere: ılık ışıklı cam, denizlikte kar, istenirse kepenk ve kutu."""
    window(m, x, y, w, h, frame, "#F2C46A" if m.rnd.random() < .55 else GLASS, bars=bars); cap(m, w+.4, .28, y-.01, x, .10, .10, .02)
    if shut: [m.box(w*.46, h+.1, .07, shut, x+s*(w*.5+w*.23+.13), y-.04, .06, .01) for s in (-1, 1)]
def face(m, W, L, i=0):
    """Cephe yerleştirici: 0 ön, 1 sağ, 2 arka, 3 sol."""
    p = four(W, L)[i][1]; return m.at(x=p.get("x", 0), z=p.get("z", 0), ry=p.get("ry", 0))
def kpine(m, h=7, r=1.9, tiers=4, x=0, z=0, y=0, leaf=KCAM, kar=.62):
    """Karlı çam: her katın altı yeşil iğne, üstü kar; uçlardan yeşil görünür."""
    m.cyl(.17, h*.25, TRUNK, x, y, z, 7, r2=.13); R = m.rnd; y0 = h*.15
    for i in range(tiers):
        t = i/tiers; a = y+y0+(h-y0)*t*.92; q = r*(1-t*.80); H = (h-y0)/tiers*1.55; ph = R.uniform(0, 1); k = 8; c = lambda j: 2*math.pi*(j+ph)/(k*2)
        o = lambda f, e, dy, w=0: [(x+q*f*(1 if j % 2 else .78+w)*math.cos(c(j)), a+dy-(0 if j % 2 == 0 else e), z-q*f*(1 if j % 2 else .78+w)*math.sin(c(j))) for j in range(k*2)]
        m.rings([o(1, H*.10, 0), o(.70, H*.05, H*.30), o(.10, 0, H)], [leaf[1 if i % 2 else 2], leaf[0]], capcol=leaf[3])
        m.rings([o(.90, H*.09, H*.10+.02, .06), o(.93, H*.09, H*.10+.10, .05), o(kar, H*.03, H*.44, .10), o(.09, 0, H*1.05)], [KAR[1], KAR[0], KAR[0] if i % 2 else KAR[1]], capcol=KAR[1])
def bare(m, h=6, r=1.8, x=0, z=0, y=0, col="#6B5444", tr=.16, n=6, snow=True):
    """Yapraksız kış ağacı: kıvrımlı gövde, çatallı dallar, dal üstünde kar."""
    R = m.rnd; T = [(x, y, z), (x+R.uniform(-.15, .15), y+h*.28, z+R.uniform(-.1, .1)), (x+R.uniform(-.25, .25), y+h*.58, z+R.uniform(-.2, .2)), (x+R.uniform(-.3, .3), y+h, z+R.uniform(-.2, .2))]; m.tube(T, [tr*1.7, tr*1.1, tr*.7, tr*.12], col, 7)
    for i in range(n):
        t = .34+.52*i/n; k = t*3; j = min(2, int(k)); f = k-j; b = [T[j][q]+(T[j+1][q]-T[j][q])*f for q in range(3)]; a = i*2.4+R.uniform(-.3, .3); L = r*(1.15-.55*t)*R.uniform(.85, 1.1); ca, sa = math.cos(a), math.sin(a)
        p1 = (b[0]+ca*L*.5, b[1]+L*.34, b[2]+sa*L*.5); p2 = (b[0]+ca*L, b[1]+L*.95, b[2]+sa*L); m.tube([b, p1, p2], [tr*.52, tr*.36, tr*.08], col, 5)
        for s in (-1, 1): a2 = a+s*.75; m.tube([p1, (p1[0]+math.cos(a2)*L*.5, p1[1]+L*.42, p1[2]+math.sin(a2)*L*.5)], [tr*.26, tr*.06], col, 4)
        if snow: m.tube([(b[0]+ca*.1, b[1]+tr*.42+.03, b[2]+sa*.1), (p1[0], p1[1]+tr*.32+.03, p1[2]), ((p1[0]+p2[0])/2, (p1[1]+p2[1])/2+tr*.2+.02, (p1[2]+p2[2])/2)], [tr*.34, tr*.38, tr*.12], KAR[0], 5)
def skis(m, x, y, z, col=RED, h=1.8, lean=8, poles=True):
    with m.at(x, y, z, rx=-lean): [m.prism([(-.045, 0), (.045, 0), (.05, h*.9), (.02, h), (-.02, h), (-.05, h*.9)], .025, col, "z", 0) if s == 0 else m.prism([(.075, 0), (.165, 0), (.17, h*.9), (.14, h), (.10, h), (.07, h*.9)], .025, shade(col, .85), "z", 0) for s in (0, 1)]; m.box(.22, .1, .06, DARK, .06, h*.42, .03)
    if poles: m.tube([(x+.26, y, z+.05), (x+.24, y+h*.66, z-.16)], .014, STEEL, 4); m.cyl(.05, .02, DARK, x+.26, y+.08, z+.03, 6)
def kisi(m, x=0, z=0, y=0, ry=0, top=None, arm=0, hat=None):
    """Kışlık kıyafetli insan: mont, bere, atkı."""
    R = m.rnd; c = top or R.choice(["#C8332B", "#F08A1C", "#2C64B8", "#0E6B5C", "#F2B91E", "#7A2E4A", "#2B2F35"]); person(m, x, z, y, top=c, leg=R.choice(["#22262C", "#2E3A52", "#4A4038"]), ry=ry, arm=arm, hat=hat or R.choice(["#F3F1EC", "#C8332B", "#2C64B8", "#F2B91E"]))
    with m.at(x, y, z, ry=ry): m.box(.50, .44, .33, c, 0, .92, 0, .06); m.box(.30, .10, .29, R.choice(["#F3F1EC", "#F2B91E", "#C8332B"]), 0, 1.40, 0, .03); m.blob(.06, "#F3F1EC", 0, 1.80, -.01, 0, 0)
def upine(m, h, r, x=0, z=0, y=0, leaf=KCAM):
    """Ufuk için sade karlı çam (yaklaşık 70 üçgen)."""
    k = 6; ph = m.rnd.uniform(0, 1); o = lambda q, yy: [(x+q*math.cos(2*math.pi*(i+ph)/k), y+yy, z-q*math.sin(2*math.pi*(i+ph)/k)) for i in range(k)]
    for a, b, q in ((.06, .62, 1.0), (.38, 1.0, .72)): m.rings([o(r*q, h*a), o(r*q*.62, h*(a+(b-a)*.36)), o(r*q*.05, h*b)], [leaf[1], KAR[0]], capcol=leaf[3])
def yere(m):
    """Zemin altında kalan noktaları zemine çeker."""
    m.T = [(t[0], t[1], np.c_[t[2][:, 0], np.maximum(t[2][:, 1], 0), t[2][:, 2]])+tuple(t[3:]) for t in m.T]; return m
