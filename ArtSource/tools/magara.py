"""Yer altı takımı: mağara kayası, dikit, sütun, ışıyan mantar, kristal, su, çarklı düzenek (Yer Altı Suları). Yazı ve marka yok."""
from ocak import *
from orman import egrelti, grass, yaprakli, KABUK, KESIT
from halk import rows, flagrow, canopy, person, chev, lattice
from liman import varil, isci
TAS = ["#5E7086", "#4C5C72", "#728499", "#566880"]; TASK = ["#40506A", "#364459", "#4C5C76"]; KIREC = ["#C9B79A", "#B39E80", "#DCCDB4"]
TUR = ["#18C8B8", "#0EA898", "#3FE8D4"]; MOR = ["#8A3FE0", "#6E2AC0", "#B06AF8"]; PEM = ["#E83F9A", "#C82A80", "#FF6AB8"]; KEH = ["#F2A21E", "#DA7E12", "#FFC24A"]; YOS = ["#4F9A5C", "#3C7E4A", "#6CB86A"]; SU = ["#1496A8", "#22BCC8", "#C8FFF6"]
def tas(m, r, x=0, z=0, y=0, k=.8, c=TAS): m.blob(r, c, x, y+r*k*.5, z, .19, 1 if r > .8 else 0, (1.2, k, 1), flat=y)
def dikit(m, h, r, x=0, z=0, y=0, c=TAS, n=9, eg=0):
    """Halkalı dikit."""
    L = [(0, r*1.25), (h*.10, r), (h*.13, r*.86), (h*.34, r*.70), (h*.37, r*.58), (h*.62, r*.40), (h*.65, r*.31), (h, .03)]
    with m.at(x, y, z, rz=eg): m.lathe(L, [c[0], c[2], c[1], c[2], c[0], c[2], c[1]], 0, 0, 0, n)
def sutun(m, h, r, x=0, z=0, y=0, c=TAS, n=10): m.lathe([(0, r*1.8), (h*.08, r*1.25), (h*.28, r*.82), (h*.46, r*.62), (h*.52, r*.72), (h*.70, r*.78), (h*.90, r*1.25), (h, r*1.9)], [c[0], c[1], c[2], c[0], c[2], c[1], c[0]], x, y, z, n)
def isilti(m, h, r, c=TUR, x=0, z=0, y=0, eg=0, sap="#E9E2D0", n=12):
    """Işıyan dev mantar: kıvrık sap, şapkanın altı parlak, üstünde benekler."""
    a = math.radians(eg); tx, tz = x+h*math.sin(a), z; m.tube([(x, y, z), (x+(tx-x)*.25, y+h*.5, z), (tx, y+h, tz)], [r*.22, r*.14, r*.12], sap, 8); m.lathe([(0, r*.30), (.05*h, r*.16)], sap, tx, y+h*.80, tz, 9)
    m.lathe([(-r*.10, r*.20), (-r*.16, r*.92), (0, r), (r*.22, r*.80), (r*.40, r*.42), (r*.46, r*.05)], [c[2], c[2], c[0], c[1], c[0]], tx, y+h, tz, n); [m.lathe([(0, r*q), (r*.035, r*q*.6)], c[2], tx+r*.62*math.cos(b), y+h+r*.30, tz+r*.62*math.sin(b), 6) for b, q in ((.3, .12), (1.5, .09), (2.6, .13), (3.9, .10), (5.2, .11))]
def fener(m, x, y, z, k=1.0, c="#FFC24A"): m.lathe([(0, .16*k), (.06*k, .16*k)], INK, x, y, z, 6, capcol=INK); m.lathe([(.06*k, .12*k), (.42*k, .14*k)], c, x, y, z, 6); m.lathe([(.42*k, .20*k), (.60*k, .05*k)], INK, x, y, z, 6); [m.box(.02*k, .36*k, .02*k, INK, x+.15*k*math.cos(a), y+.06*k, z+.15*k*math.sin(a)) for a in (.5, 1.57, 2.6, 3.7, 4.7, 5.8)]
def cark(m, r, w, x=0, y=0, z=0, c=AHS, kol=8, kan=14):
    """Kanatlı su çarkı; ekseni z."""
    for s in (-1, 1): m.tube([(x+r*math.cos(a), y+r*math.sin(a), z+s*w/2) for a in [2*math.pi*i/kan for i in range(kan)]], r*.045, c[0], 4, closed=True); [m.tube([(x, y, z+s*w/2), (x+r*math.cos(a), y+r*math.sin(a), z+s*w/2)], r*.035, c[1], 4) for a in [2*math.pi*i/kol for i in range(kol)]]
    for i in range(kan):
        a = 2*math.pi*i/kan
        with m.at(x+r*.97*math.cos(a), y+r*.97*math.sin(a), z, rz=math.degrees(a)): m.box(r*.24, r*.03, w*1.05, c[2], 0, 0, 0)
    m.lathe([(-w*.8, r*.09), (w*.8, r*.09)], INK, x, y, z, 8, "z", capcol=SAR)
def selale(m, w, h, x=0, y=0, z=0, d=.4, n=None, c=SU):
    """Şeritli düz şelale; öne doğru hafif eğimli."""
    n = n or max(3, int(w/.5)); R = m.rnd; [m.prism([(z-d, y+h), (z+d*.3, y+h), (z+d*R.uniform(.7, 1.1), y), (z-d, y)], w/n*.98, c[2] if i % 3 == 1 else c[i % 2], "x", x-w/2+w*i/n) for i in range(n)]; [m.blob(w*R.uniform(.09, .15), "#E9FFFB", x-w/2+w*(i+.5)/n, y+w*.05, z+d*1.3, .15, 0, (1.2, .8, 1)) for i in range(n)]
def disk(m, r, c, y=.05, x=0, z=0, k=.62, n=18, t=.1): m.prism([(x+r*math.cos(a)*(1+.05*math.sin(3*a)), -(z-r*k*math.sin(a)*(1+.06*math.cos(2*a)))) for a in [2*math.pi*i/n for i in range(n)]], t, c, "y", y)
