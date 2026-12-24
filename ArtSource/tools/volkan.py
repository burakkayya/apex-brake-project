"""Volkan dünyasının ortak parçaları: bazalt, obsidyen, lav, yanık ağaç, buhar. Lav renkleri studyoda ışır (birikim.js)."""
from orman import *
from kis import yere, stones, face
from liman import varil, isci, serit, yatay
from araba import HEAD, TAIL, number
BAZ = ["#6A6164", "#564E52", "#474044", "#5F5659"]; KOYU = ["#4A4347", "#3B3539", "#332E32", "#443D41"]; KULR = ["#8D8588", "#7B7377", "#9A9295"]
LAV = ["#FF4A10", "#FF7A12", "#FFC23A"]; OBS = ["#2A2A38", "#1D1D29", "#3A3A4E", "#24303F"]; KUKURT = ["#E8CF3A", "#D9B82A", "#F0DE6A"]; LIKEN = ("#86A83C", "#5E8230"); BUHAR = ["#F1F2F4", "#E2E5E9", "#FAFBFC"]
KOR, KIR, INK, SAR, TURK, BEY, CEL, PAS = "#E2521A", "#C8281E", "#17191D", "#F2B91E", "#1FA7A6", "#F1F0EC", "#8A929B", "#9C5230"
def tas(m, r, x=0, z=0, y=0, k=.8, c=BAZ): m.blob(r, c, x, y+r*k*.5, z, .19, 1, (1.2, k, 1), flat=y)
def lavtas(m, r, x=0, z=0, y=0, k=.8, c=KOYU):
    """Çatlaklarından kor görünen bazalt."""
    m.blob(r*.95, LAV[:2], x, y+r*k*.5, z, .05, 1, (1.17, k, .98), flat=y); R = m.rnd
    for i in range(9): a = R.uniform(0, 6.28); u = R.uniform(.12, .95); q = math.sqrt(1-u*u*.8); m.blob(r*R.uniform(.34, .46), c, x+1.02*r*q*math.cos(a), y+r*k*(.42+.55*u), z+.86*r*q*math.sin(a), .2, 0, (1.15, .8, 1))
def sutun(m, r, h, x=0, z=0, y=0, c=None, ust=None): c = c or m.rnd.choice(BAZ); m.lathe([(0, r), (h*.33, r), (h*.34, r*.97), (h*.68, r), (h, r)], [c, shade(c, .8), shade(c, 1.08), c], x, y, z, 6, capcol=ust or shade(c, 1.28), ph=0)
def sutunlar(m, nx, nz, r, f, x0=0, z0=0, y=0, ust=None):
    """Altıgen bazalt sütun dizisi; f(x,z) -> boy (0 ise yok)."""
    for i in range(nx):
        for j in range(nz):
            x = (i-(nx-1)/2)*r*1.52; z = (j-(nz-1)/2)*r*1.76+(r*.88 if i % 2 else 0); h = f(x, z); h > .05 and sutun(m, r*.985, h, x0+x, z0+z, y, None, ust(h) if ust else None)
def yanik(m, h=6, x=0, z=0, y=0, g=.2, n=6, kor=False, c="#3A3230"):
    """Yanmış, dalları kalmış ağaç."""
    R = m.rnd; T = [(x, y, z), (x+R.uniform(-.2, .2), y+h*.35, z), (x+R.uniform(-.4, .4), y+h*.7, z+R.uniform(-.3, .3)), (x+R.uniform(-.4, .4), y+h, z)]; m.tube(T, [g*1.25, g, g*.6, .02], [c, shade(c, 1.25), c], 7)
    for i in range(n): a = 2.4*i+R.uniform(-.4, .4); u = .32+.55*i/n; b = (x, y+h*u, z); L = h*.30*(1.2-u); p = (x+L*math.cos(a), y+h*u+L*.6, z+L*math.sin(a)); m.tube([b, p, (p[0]+L*.3*math.cos(a+.6), p[1]+L*.45, p[2]+L*.3*math.sin(a+.6))], [g*.45, g*.25, .01], c, 5)
    if kor: [m.blob(g*.5, LAV[1], x+R.uniform(-.1, .1)*2, y+h*u, z+g*.9, .1, 0) for u in (.12, .24, .42)]; m.lathe([(0, g*1.9), (.1, g*1.4)], LAV[1], x, y, z, 7)
def buhar(m, x, y, z, k=1, n=5, c=BUHAR):
    R = m.rnd; [m.blob(k*(.35+.17*i), c, x+k*(.10*i*i*.6+R.uniform(-.1, .1)), y+k*(.3+.62*i), z+R.uniform(-.1, .1)*k, .12, 1 if i > 1 else 0) for i in range(n)]
def akinti(m, P, w, y=.05, c=LAV):
    """Yerde akan lav: P (x,z) çizgisi."""
    for k, (q, cc) in enumerate(((1.0, c[0]), (.66, c[1]), (.30, c[2]))):
        L, Rr = [], []
        for i, (x, z) in enumerate(P): a, b = P[max(0, i-1)], P[min(len(P)-1, i+1)]; d = math.hypot(b[0]-a[0], b[1]-a[1]) or 1; nx, nz = -(b[1]-a[1])/d*w*q/2, (b[0]-a[0])/d*w*q/2; L.append((x+nx, z+nz)); Rr.append((x-nx, z-nz))
        m.prism(L+Rr[::-1], y*(1+.5*k), cc, "y", 0)
def kristal(m, h, r, x=0, z=0, y=0, rx=0, rz=0, c=OBS):
    with m.at(x, y, z, rx=rx, rz=rz): cc = m.rnd.choice(c); m.lathe([(-.2, r*.8), (h*.72, r), (h, r*.12)], [cc, shade(cc, 1.35)], 0, 0, 0, 6, ph=m.rnd.uniform(0, 1))
def boru(m, P, r=.3, c="#C9CED4", bant=KOR, ayak=True):
    m.tube(P, r, c, 9)
    for a in P: m.blob(r*1.12, c, *a, 0, 1)
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b)
        for i in range(1, max(2, int(L/2.4))): t = i/max(2, int(L/2.4)); p = [u+(v-u)*t for u, v in zip(a, b)]; ayak and abs(a[1]-b[1]) < .2 and p[1] > r*1.6 and m.box(.16, p[1], .16, CEL, p[0], 0, p[2])
        e = [(v-u)/L for u, v in zip(a, b)]; q = [u+(v-u)*.5 for u, v in zip(a, b)]; m.tube([q, [u+.18*v for u, v in zip(q, e)]], r*1.16, bant, 9)
