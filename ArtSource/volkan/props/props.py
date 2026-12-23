"""Volkan çevresi: 1 simge, 1 yol üstü kemer, 5 büyük, 6 orta, 7 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Koyu bazalt, kızıl cüruf, çelik ve beton. Lav yalnız ince kollarda ve çatlaklarda görünür. Kırılan modellerde her kütle ayrı katıdır ve ayrı ayrı dağılır.
Yazı ve marka yok; işaretler yalnız geometrik."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
MEDIUM = BIG
B1, B2, B3, B4, SCORIA, SCORIA2 = "#4B4C57", "#62636E", "#7B7C86", "#989AA2", "#7A4438", "#5E3A35"   # bazalt: koyudan açığa; kızıl cüruf
LAVA, HOT, SULPHUR, CHAR, GLASS1, GLASS2 = "#FF5A1F", "#FF9A2E", "#B99F45", "#35333A", "#2B2A3A", "#55536E"
CONC, CONC2, STEEL, STEEL2, DARK, RUST = "#A9A8A6", "#83838A", "#9AA5B2", "#667282", "#383D48", "#A4492C"
WHITE, YELLOW, ORANGE, RED, BLUE, PANE = "#EEF1F5", "#F2B824", "#F0641E", "#C42E26", "#2F6FA8", "#22384F"

# ---------- yardımcılar
def ccw(q): return q if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) > 0 else q[::-1]
def strut(p, n, a, b, w, d=None, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2); p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def limb(p, n, a, b, r0, r1, k=6, note=""): p.loft(n, f"xy({a[2]:g})", ngon(r0, k, a[0], a[1]), f"xy({b[2]:g})", ngon(r1, k, b[0], b[1]), note=note)
def bary(p, n, a, b, w, y0, y1, note=""):
    """XZ düzleminde eğik çubuk; a, b = (x, z). w dik kalınlıktır."""
    dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz); u, v = -dz/l*w/2, dx/l*w/2; p.py(n, ccw([(a[0]+u, a[1]+v), (b[0]+u, b[1]+v), (b[0]-u, b[1]-v), (a[0]-u, a[1]-v)]), y0, y1, note=note)
def barx(p, n, a, b, w, x0, x1, note=""):
    """YZ düzleminde eğik çubuk; a, b = (y, z)."""
    dy, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dy, dz); u, v = -dz/l*w/2, dy/l*w/2; p.px(n, ccw([(a[0]+u, a[1]+v), (b[0]+u, b[1]+v), (b[0]-u, b[1]-v), (a[0]-u, a[1]-v)]), x0, x1, note=note)
def zig(p, face, n, a, b, wide, k, w, lo, hi, note=""):
    """a → b çizgisi boyunca iki yana wide kadar açılan tek katı zikzak kafes."""
    dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz); e = (dx/l, dz/l); m = (-e[1], e[0]); t = l/k; s = w*wide/(t+w)
    at = lambda h, q: (round(a[0]+e[0]*h+m[0]*q, 2), round(a[1]+e[1]*h+m[1]*q, 2)); L = [((-wide+s, wide-s)[i % 2], i*t) for i in range(k+1)]
    getattr(p, face)(n, ccw([at(h, q+s) for q, h in L]+[at(h, q-s) for q, h in reversed(L)]), lo, hi, note=note)
def rail(p, x0, x1, y, z, n, h=1000, t=70, note="Korkuluk"):
    for k, zz in enumerate((h-t, h*.5)): p.box("rail", x0, x1, y-t/2, y+t/2, z+zz, z+zz+t, note=note if k == 0 else "")
    for i in range(n): x = x0+t/2+(x1-x0-t)*i/(n-1); p.box("rail_post", x-t/2, x+t/2, y-t*.45, y+t*.45, z, z+h-t+5)
def crag(rx, ry, n, seed, rough=.16):
    """Köşeli kaya kesiti: birim çokgen; ölçeklenince kenarlar paralel kalır, yüzler düz olur."""
    g = random.Random(seed); return [(round(rx*math.cos(a)*q, 1), round(ry*math.sin(a)*q, 1)) for i in range(n) for a in [2*math.pi*(i+g.uniform(-.2, .2))/n] for q in [1-g.uniform(0, rough)]]
def slab(p, n, q, z0, k0, z1, k1, x=0, y=0, note=""):
    """Kaya katmanı: aynı kesit altta k0, üstte k1 ölçeğinde."""
    f = lambda k: [(x+a*k, y+b*k) for a, b in q]; p.loft(n, f"xy({z0:g})", f(k0), f"xy({z1:g})", f(k1), note=note)
def boulder(p, x, y, z, r, h, seed, note="", n=7):
    q = crag(r, r*.86, n, seed, .12); slab(p, "boulder", q, z, .82, z+h*.45, 1, x, y, note); slab(p, "boulder_top", q, z+h*.45, 1, z+h, .55, x, y)

def rough(radii, sx=1, sy=1, ph=0.0):
    n = len(radii); return [(sx*k*math.cos(2*math.pi*(i+ph)/n), sy*k*math.sin(2*math.pi*(i+ph)/n)) for i, k in enumerate(radii)]
def quad(t, d=.5, w=.5):
    """t yönüne bakan dörtgen birim kesit: d derinlik, w genişlik (yarım)."""
    C, S = math.cos(t), math.sin(t); return [(a*C-b*S, a*S+b*C) for a, b in ((-d, -w), (d, -w), (d, w), (-d, w))]
def scaled(u, r, cx=0, cy=0):
    r, cx, cy = round(r, 2), round(cx, 2), round(cy, 2); return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in u]
def tube(p, n, u, pts, note=""):
    """Kaydırılıp ölçeklenen kesitlerden dikey gövde: pts = (x, y, z, r)."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])): p.loft(n, f"xy({a[2]:g})", scaled(u, a[3], a[0], a[1]), f"xy({b[2]:g})", scaled(u, b[3], b[0], b[1]), note=note if i == 0 else "")
def hexes(p, items, note=""):
    """Altıgen bazalt sütunları: (x, y, r, z0, z1)."""
    for i, (x, y, r, z0, z1) in enumerate(items): p.cyl("column", r, z0, z1, 6, x, y, note=note if i == 0 else "")
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note="", ph=.5): p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z, ph), f"xz({-y1:g})", ngon(r1, k, x, z, ph), note=note)
def conex(p, n, r0, x0, r1, x1, y, z, k=8, note="", ph=.5): p.loft(n, f"yz({x0:g})", ngon(r0, k, y, z, ph), f"yz({x1:g})", ngon(r1, k, y, z, ph), note=note)

# ---------- simge
def cone():
    c = Prop("cone", "Yanardağ", HERO, "solid")   # simge ve büyük olay: krater kenarı altı parça halinde dışarı devrilir
    U = rough((1.02, .88, 1.08, .92, .84, 1.05, .95, 1.1, .86, .98, 1.06, .85)); L = ((0, 14000), (1400, 11700), (3600, 9000), (6400, 6500), (9300, 4800))
    def surf(a, z):
        """a açısında, z yüksekliğinde yamacın yarıçapı."""
        r = next(r0+(r1-r0)*(z-z0)/(z1-z0) for (z0, r0), (z1, r1) in zip(L, L[1:]) if z0 <= z <= z1); C, S = math.cos(a), math.sin(a)
        for p, q in zip(U, U[1:]+U[:1]):
            e = (q[0]-p[0], q[1]-p[1]); D = C*e[1]-S*e[0]
            if abs(D) < 1e-9: continue
            t = (p[0]*e[1]-p[1]*e[0])/D; s = (p[0]*S-p[1]*C)/D
            if t > 0 and -1e-6 <= s <= 1+1e-6: return t*r
    for n, t, col, a, b in (("skirt", "geniş etek", B1, 0, 2), ("slope", "orta yamaç", B2, 2, 3), ("neck", "kızıl cüruf boyun", SCORIA, 3, 4)):
        p = c.part(n, t, col)
        for i in range(a, b): (z0, r0), (z1, r1) = L[i], L[i+1]; p.loft("layer", f"xy({z0})", scaled(U, r0), f"xy({z1})", scaled(U, r1), note="Dikleşen yamaç" if i == a else "")
    k = c.part("core", "kraterdeki lav", LAVA); k.cone("core", 3300, 9290, 3100, 9900, 9, note="Kenar kopunca görünen lav gölü"); c.move("lava_lake", ["core"], "pulse", (0, 0, 9300), (0, 0, 1), .04, .6)
    for i, (z1, w, col) in enumerate(((11100, 1.0, B2), (10500, .95, SCORIA2), (11700, 1.05, B2), (10900, 1, B1), (12300, 1, SCORIA2), (10300, .95, B1))):
        t = 2*math.pi*(i+.5)/6; C, S = math.cos(t), math.sin(t); n = f"rim_{i+1}"; p = c.part(n, "krater kenarı", col)
        tube(p, "rim", quad(t, .36, .98), [(3780*C, 3780*S, 9250, 2380*w), (3680*C, 3680*S, 9250+(z1-9250)*.45, 2150*w), (3450*C, 3450*S, z1, 1250*w)], "Krater kenarındaki kaya"); c.move(n, [n], "hinge", (4700*C, 4700*S, 9300), (-S, C, 0), 120, 1, "event")
    s = c.part("streams", "ince lav kolları", LAVA)
    for j, (P, w) in enumerate(((((-1.62, 9290), (-1.55, 6400), (-1.72, 4900), (-1.52, 3600), (-1.64, 1400), (-1.5, 0)), 330), (((-.62, 9290), (-.75, 6400), (-.6, 3600), (-.76, 1400), (-.7, 0)), 240), (((-1.72, 4900), (-2.0, 3600), (-2.08, 1400), (-2.24, 0)), 230), (((2.4, 9290), (2.25, 6400), (2.4, 3600), (2.3, 1400), (2.42, 0)), 260))):
        t = sum(a for a, _ in P)/len(P); u = quad(t, 1.3, 1)
        tube(s, "stream", u, [(math.cos(a)*(surf(a, z)-w*.75), math.sin(a)*(surf(a, z)-w*.75), z, w*(1+.45*(1-z/9300))) for a, z in P[::-1]], "Kraterden kıvrılarak inen lav" if j == 0 else "")
    c.move("lava_flow", ["streams"], "flow", (0, 0, 9300), (0, 0, -1), 1.4)
    e = c.part("ridges", "yamaç sırtları", B2)
    for j, (t, w) in enumerate(((-1.12, 1500), (-2.62, 1800), (-.12, 1700), (.75, 1450), (1.65, 1750), (3.0, 1500))):
        u = [(a*math.cos(t)-b*math.sin(t), a*math.sin(t)+b*math.cos(t)) for a, b in ((-1, -.8), (.05, -.7), (.34, .1), (.05, .75), (-1, .8))]
        tube(e, "ridge", u, [(r*math.cos(t), r*math.sin(t), z, w*k) for r, z, k in ((surf(t, 0)*.97, 0, 1.35), (surf(t, 1400)*.98, 1400, 1.15), (surf(t, 3600)*.98, 3600, .8), (surf(t, 5800)*.96, 5800, .4))], "Yamaçtan inen geniş kaya sırtı" if j == 0 else "")
    v = c.part("side_cone", "yan cüruf konisi", SCORIA2); V = rough((1, .86, 1.08, .9, 1.02, .84, 1.05)); tube(v, "side_cone", V, [(10300, -7600, 0, 3600), (10250, -7500, 1500, 2300), (10200, -7450, 2700, 1350)], "Etekteki eski yan koni")
    b = c.part("boulders", "etekteki kayalar", B2)
    for i, (x, y, r, h) in enumerate(((-3300, -13300, 1000, 900), (4200, -12800, 1250, 1200), (13500, -2600, 1000, 900), (-13000, 1500, 1200, 1100))): boulder(b, x, y, 0, r, h, 31+i, "Etekteki kayalar" if i == 0 else "")
    return c

# ---------- kemer
def lava_arch():
    c = Prop("lava_arch", "Bazalt kemer", BIG, "solid")   # yol açıklığı 15 m genişlik, 6,8 m yükseklik
    R, sx, sy = 900, 1580, 1370; a = c.part("legs", "sütun demetleri", B2); d = c.part("legs_dark", "öndeki kısa sütunlar", B1); g = c.part("lintel", "asılı sütunlar", B3); H = {(5, 0): 9400, (6, 0): 9100, (7, 0): 7400, (5, 1): 9500, (6, 1): 8300, (7, 1): 5200, (5, -1): 6100, (6, -1): 4200, (7, -1): 2300}
    q = {"legs": [], "dark": []}
    for s in (-1, 1):
        for (i, j), h in H.items(): h = h-(700 if s > 0 and j != 0 else 0); q["dark" if j < 0 else "legs"].append((s*(i*sx+(j % 2)*sx/2+80), j*sy, R, 0, h))
    hexes(a, q["legs"], "Altıgen bazalt sütunlar"); hexes(d, q["dark"], "Kırık kısa sütunlar")
    B = (6900, 7000, 7250, 7050, 6850, 7150, 7300, 7000, 6900); B2_ = (7500, 7200, 7000, 7350, 7200, 6950, 7250, 7450)
    hexes(g, [((i-4)*sx, 0, R, B[i], 9500+(i % 3)*160) for i in range(9)]+[((i-3.5)*sx, sy, R, B2_[i], 9700-(i % 2)*200) for i in range(8)], "Yola bakan asılı sütunlar")
    k = c.part("cap", "üst lav katmanı", B4); k.px("cap", [(-950, 9350), (2350, 9350), (2250, 10250), (1200, 10650), (-600, 10450), (-1000, 9900)], -8700, 8400, note="Sütunları bağlayan kalın üst katman"); k.px("cap_step", [(-300, 10350), (1900, 10350), (1600, 11200), (100, 11050)], -5200, 2600, note="Üstteki ikinci katman")
    m = c.part("seam", "ince lav çatlağı", LAVA); m.pz("seam", [(9300, -3300), (10700, -2900), (12100, -3200), (11900, -2700), (10500, -2450), (9400, -2800)], 0, 70, note="Ayak dibinde ince lav")
    r = c.part("rubble", "düşmüş kayalar", B1)
    for i, (x, y, r0, h) in enumerate(((-9200, -2900, 800, 800), (-12600, -1700, 1000, 1000), (13300, 200, 850, 800))): boulder(r, x, y, 0, r0, h, 61+i, "Düşmüş kayalar" if i == 0 else "")
    return c

# ---------- büyük
def lavafall():
    c = Prop("lavafall", "Lav akan yar", BIG, "solid")
    def scarp(n, t, col, q, y0, y1, y2, note):
        """Dişli sırt çizgili kaya duvarı: ön yüzü biraz küçük, arkası düz."""
        p = c.part(n, t, col); g = [(x*.95, z*.95) for x, z in q]; p.loft(n+"_face", f"xz({-y0:g})", g, f"xz({-y1:g})", q, note=note); k = .82 if n == "scarp_back" else 1; p.loft(n+"_mass", f"xz({-y1:g})", q, f"xz({-y2:g})", [(x*k, z*k) for x, z in q])
    scarp("scarp_back", "arka duvar", B3, [(-6500,0),(6200,0),(5600,3600),(4000,5200),(3300,7400),(1500,8300),(600,10000),(-900,9500),(-1900,7200),(-2900,7000),(-3500,8900),(-4800,8300),(-5900,5000)], 1200, 1900, 3300, "En yüksek duvar")
    scarp("scarp_mid", "orta duvar", B2, [(-6900,0),(6800,0),(6300,2600),(4800,3500),(3500,5600),(1900,6100),(700,5000),(-1400,5300),(-1900,4600),(-2900,4600),(-3400,5700),(-5000,6200),(-6300,3800)], -300, 300, 1150, "Orta basamak")
    scarp("scarp_front", "ön duvar", B1, [(-6200,0),(6900,0),(6500,1500),(5000,2300),(3800,1900),(2300,2900),(600,2200),(-1300,2800),(-1800,2200),(-3000,2200),(-3500,3100),(-5000,2500),(-5900,1300)], -1800, -1250, -350, "Ön basamak")
    f = c.part("fall", "akan lav", LAVA); f.px("fall", ccw([(2600,7250),(1040,7050),(1040,4850),(-460,4650),(-460,2450),(-1960,2250),(-1960,0),(-1600,0),(-1600,2000),(-100,2150),(-100,4350),(1400,4550),(1400,6750),(2600,6950)]), -2750, -2050, note="Üç basamaktan inen dar lav akıntısı")
    f.px("fall_low", ccw([(-1000,2330),(-1930,2210),(-2060,0),(-1500,0),(-1500,2000),(-1000,2060)]), -3150, -2760, note="Alt basamakta ayrılan kol"); c.move("lava_flow", ["fall"], "flow", (0, -900, 7000), (0, 0, -1), 2.2)
    p = c.part("pool", "lav birikintisi", LAVA); w = rough((1, .85, 1.08, .9, 1, .82, 1.05), 1.5, .6); p.loft("pool", "xy(0)", scaled(w, 1500, -2500, -2700), "xy(110)", scaled(w, 1400, -2500, -2700), note="Dipteki birikinti")
    r = c.part("rubble", "döküntü kayalar", B2)
    for i, (x, y, r0, h0) in enumerate(((-5700, -2600, 1000, 1000), (700, -2700, 1000, 900), (3200, -2500, 750, 650), (-600, -3700, 600, 480), (6100, -2300, 850, 800))): boulder(r, x, y, 0, r0, h0, 81+i, "Dökülen kayalar" if i == 0 else "")
    return c

def metal_bridge():
    c = Prop("metal_bridge", "Çelik servis köprüsü", BIG, "break"); f = c.part("piers", "beton ayaklar", CONC2, steel=True)
    for x in (-5600, 5600): f.taper("pier", (x-1000, x+1000, -1750, 1750), 0, (x-700, x+700, -1600, 1600), 2700, "Beton ayak" if x < 0 else ""); f.box("pier_cap", x-850, x+850, -1850, 1850, 2700, 2960)
    d = c.part("deck", "çelik döşeme", DARK); [d.box("deck", -6900+i*3460, -6900+i*3460+3400, -1430, 1430, 3000, 3200, note="Dört ayrı döşeme parçası" if i == 0 else "") for i in range(4)]
    X = [-6700, -4467, -2233, 0, 2233, 4467, 6700]; Z = [3100, 5300, 6250, 6600, 6250, 5300, 3100]
    for s, n in ((-1, "front"), (1, "back")):
        y0, y1 = sorted((s*1460, s*1720)); m0, m1 = sorted((s*1500, s*1680)); a = c.part("chord_"+n, "ana kirişler", RUST); a.box("chord", -6950, 6950, y0, y1, 2960, 3300, note="Alt kiriş")
        for i in range(6): bary(a, "top_chord", (X[i], Z[i]), (X[i+1], Z[i+1]), 300, y0, y1, "Kırık çizgili üst kiriş" if i == 0 else "")
        b = c.part("web_"+n, "dikmeler ve çaprazlar", STEEL2)
        for i in range(1, 6): b.box("post", X[i]-90, X[i]+90, m0, m1, 3150, Z[i], note="Dikmeler" if i == 1 else "")
        for i, (p, q) in enumerate((((X[1], Z[1]), (X[2], 3200)), ((X[2], Z[2]), (X[3], 3200)), ((X[4], Z[4]), (X[3], 3200)), ((X[5], Z[5]), (X[4], 3200)))): bary(b, "diagonal", p, q, 170, m0, m1, "Çaprazlar" if i == 0 else "")
    t = c.part("ties", "üst bağlar", RUST); [t.box("tie", x-110, x+110, -1500, 1500, z-120, z+60, note="Üst enine bağ" if x < 0 else "") for x, z in ((X[2], Z[2]), (X[3], Z[3]), (X[4], Z[4]))]
    w = c.part("warning", "uyarı levhaları", YELLOW); [w.box("warning", x-420, x+420, -1960, -1850, 2250, 2850, note="Köprü başı uyarı levhası" if x < 0 else "") for x in (-5600, 5600)]; k = c.part("warning_mark", "levha şeritleri", DARK)
    for x in (-5600, 5600): [k.py("mark", [(x+o-120, 2260), (x+o+10, 2260), (x+o+150, 2840), (x+o+20, 2840)], -1975, -1955) for o in (-240, 60)]
    return c

def columns():
    c = Prop("columns", "Bazalt sütunları", BIG, "break"); R, sx, sy = 600, 1060, 920; C = {"high": [], "mid": [], "low": []}
    H = {(0, 0): 6700, (1, 0): 5300, (-1, 0): 7600, (0, 1): 8300, (1, 1): 6100, (-1, 1): 7200, (0, -1): 4300, (1, -1): 2900, (-1, -1): 5600, (2, 0): 3400, (-2, 0): 4900, (2, 1): 3800, (-1, -2): 2600, (0, -2): 1700, (-2, -1): 3100, (3, 0): 1500}
    for (i, j), h in H.items(): C["high" if h > 5500 else "mid" if h > 3000 else "low"].append((i*sx+(j % 2)*sx/2-250, j*sy, R, 0, h))
    for n, col, t in (("high", B3, "yüksek sütunlar"), ("mid", B2, "orta sütunlar"), ("low", B1, "alçak sütunlar")): hexes(c.part(n, t, col), C[n], "Altıgen sütunlar")
    a = c.part("caps", "kırık sütun başları", B4)
    for i, (x, y, r, _, z) in enumerate(C["high"]+C["mid"]): p = ngon(r-8, 6, x, y); a.loft("cap", f"xy({z-4})", p, f"xy({z+150})", [(x+(u-x)*.86, y+(v-y)*.86) for u, v in p], note="Aşınmış baş" if i == 0 else "")
    d = c.part("fallen", "devrilmiş sütunlar", B2); conex(d, "fallen", 520, 1500, 520, 4300, -2300, 455, 6, "Yere yatmış sütun", ph=0); coney(d, "fallen", 480, -4100, 480, -2300, -2300, 420, 6, ph=0)
    return c

def geotherm():
    c = Prop("geotherm", "Jeotermal buhar ayırıcı", BIG, "burst"); b = c.part("pad", "beton zemin", CONC2); b.box("pad", -4700, 4700, -2100, 2100, 0, 260, note="Beton zemin")
    s = c.part("saddles", "çelik ayaklar", DARK, steel=True); [s.taper("saddle", (x-160, x+160, -900, 900), 250, (x-160, x+160, -700, 700), 1250, "Tank ayağı" if x < 0 else "") for x in (-500, 3100)]
    t = c.part("tank", "yatay buhar tankı", STEEL); conex(t, "tank_end", 700, -1550, 1080, -1200, 0, 2000, 12, "Yatay basınç tankı"); conex(t, "tank", 1080, -1200, 1080, 3800, 0, 2000, 12); conex(t, "tank_end", 1080, 3800, 700, 4150, 0, 2000, 12)
    v = c.part("vessel", "dik ayırıcı", WHITE)
    v.cyl("vessel", 780, 700, 5600, 12, -3500, 0, "Dik buhar ayırıcı"); v.cone("vessel_top", 780, 5600, 390, 6020, 12, -3500, 0); v.cone("vessel_foot", 468, 260, 780, 700, 12, -3500, 0)
    o = c.part("bands", "turuncu kuşaklar", ORANGE); o.cyl("band", 810, 3900, 4300, 12, -3500, 0, "Turuncu tanıtım kuşağı"); conex(o, "tank_band", 1110, 1000, 1110, 1450, 0, 2000, 12)
    p = c.part("pipes", "buhar boruları", STEEL2); p.box("pipe", -3680, -3320, -180, 180, 5950, 6900, note="Buhar çıkış borusu"); p.box("pipe", -3700, 700, -190, 190, 6550, 6930); p.box("pipe", 320, 700, -190, 190, 3000, 6930); p.box("pipe", -2800, -1300, -170, 170, 1800, 2140); p.box("drain", 2400, 2700, -1900, -900, 1200, 1500, note="Boşaltma borusu"); p.box("drain", 2400, 2700, -1900, -1600, 250, 1500)
    f = c.part("flanges", "flanş ve vanalar", RED); f.box("flange", 230, 790, -280, 280, 3050, 3200, note="Kırmızı flanş"); f.box("flange", -2250, -2050, -280, 280, 1690, 2250); f.py("valve", ngon(300, 8, 2550, 1850), -1800, -1720, note="Vana çarkı"); f.box("valve_stem", 2510, 2590, -1790, -1700, 1480, 1850)
    g = c.part("platform", "çalışma platformu", DARK); g.box("platform", 900, 3400, -1000, 1000, 3090, 3190, note="Tank üstü platform"); rail(g, 950, 3350, -950, 3180, 3, 850, 70); rail(g, 950, 3350, 950, 3180, 3, 850, 70, "")
    [g.box("ladder", x, x+70, -1290, -1220, 250, 4030, note="Merdiven" if x < 1500 else "") for x in (1300, 1750)]; [g.box("rung", 1310, 1800, -1280, -1230, 700+i*640, 760+i*640) for i in range(5)]
    return c

def observatory():
    c = Prop("observatory", "Yanardağ izleme istasyonu", BIG, "break"); b = c.part("plinth", "beton ayaklar", CONC2); b.box("plinth", -4000, 4000, -2100, 2300, 0, 500, note="Beton zemin")
    [b.box("stilt", x-250, x+250, y-250, y+250, 500, 1100) for x in (-2900, 0) for y in (-1500, 1500)]
    a = c.part("lab", "ölçüm odası", WHITE); a.box("lab", -3700, 900, -1900, 1900, 1100, 3900, note="Ana ölçüm odası"); t = c.part("tower", "gözlem kulesi", CONC); t.box("tower", 1000, 3600, -1600, 1600, 500, 6000, note="Gözlem kulesi")
    k = c.part("deck", "gözlem katı", DARK); k.box("deck", 700, 3900, -1950, 1950, 6000, 6250, note="Gözlem katı döşemesi"); k.taper("roof", (650, 3950, -2000, 2000), 7750, (900, 3700, -1700, 1700), 8050, "Eğimli çatı"); k.box("lab_roof", -3950, 950, -2150, 2150, 3900, 4150, note="Kül taşıyan kalın çatı")
    g = c.part("panes", "camlar", PANE); g.box("glass_room", 900, 3700, -1750, 1750, 6250, 7750, note="Dört yanı camlı gözlem odası"); g.box("pane", -3300, 500, -1940, 1940, 2500, 3350, note="Uzun pencere bandı")
    m = c.part("mullions", "cam çerçeveleri", STEEL); [m.box("mullion", x-60, x+60, y-60, y+60, 6250, 7750, note="Köşe dikmesi" if x < 1000 and y < 0 else "") for x in (900, 2300, 3700) for y in (-1750, 1750)]; [m.box("mullion", x-50, x+50, -1970, -1930, 2500, 3350) for x in (-2030, -770)]
    r = c.part("stripe", "turuncu kuşak", ORANGE); r.box("stripe", -3740, 940, -1935, 1935, 1500, 1800, note="Turuncu kuşak"); r.box("tower_stripe", 960, 3640, -1640, 1640, 5000, 5400)
    d = c.part("door", "kapı ve merdiven", DARK); d.box("door", 1900, 2700, -1660, -1590, 500, 2600, note="Çelik kapı"); d.box("step", 1700, 2900, -2050, -1600, 500, 640)
    s = c.part("antenna_mast", "anten direği", STEEL2); s.box("antenna_mast", 2200, 2400, -100, 100, 8040, 9000, note="Anten direği"); h = c.part("radar", "dönen tarama anteni", WHITE); h.px("radar", [(-180, 8950), (120, 8950), (260, 9500), (120, 9560), (-60, 9120), (-180, 9080)], 800, 3800, note="Dönen tarama anteni"); c.move("radar_turn", ["radar"], "spin", (2300, 0, 9000), (0, 0, 1), 70)
    v = c.part("roof_kit", "çatı donanımı", STEEL2); v.box("cooler", -3100, -1900, -700, 700, 4140, 4850, note="Klima dış ünitesi"); v.box("exhaust", -800, -400, -200, 200, 4140, 5150, note="Havalandırma bacası"); v.py("dish_arm", [(-1350, 4140), (-1150, 4140), (-1150, 4900), (-1350, 4900)], -900, -700)
    coney(v, "dish", 620, -1250, 200, -900, -1250, 5000, 10, "Veri çanağı"); return c

# ---------- orta
def gas_vent():
    c = Prop("gas_vent", "Kükürtlü gaz yarığı", MEDIUM, "solid"); V = ((-1500, 300, 1500, 3600, 0), (1050, 600, 1250, 2500, .4), (300, -1100, 900, 1300, .8))
    m = c.part("foot", "yarık sırtı", B1); a = c.part("chimney", "kırık baca kayaları", B2); b = c.part("sulphur", "kükürt kabuğu", SULPHUR); k = c.part("throat", "bacanın içi", LAVA)
    m.loft("mound", "xy(0)", scaled(rough((1, .78, .95, .8, 1.05, .84, .98, .76), 1.45, .85), 2700), "xy(700)", scaled(rough((1, .78, .95, .8, 1.05, .84, .98, .76), 1.45, .85), 1900), note="Alçak yarık sırtı")
    for i, (x, y, r, h, ph) in enumerate(V):
        nt = lambda s: s if i == 0 else ""
        for q, (g, w, e) in enumerate(((1, .74, 1.0), (.72, .8, .9), (.88, .66, 1.05), (.56, .78, .95))):
            t = ph+.35+q*math.pi/2; C, S = math.cos(t), math.sin(t); u = quad(t, .34, w); a.loft("slab", "xy(300)", scaled(u, r, x+C*r*.72, y+S*r*.72), f"xy({h*g:g})", scaled(u, r*.62, x+C*r*.42*e, y+S*r*.42*e), note=nt("İçe yaslanan kırık kaya levhaları") if q == 0 else "")
        k.cone("throat", r*.42, 600, r*.24, h*.52, 6, x, y, nt("Levhaların arasından görünen kor"))
    w = rough((1, .72, 1.08, .8, .95, .7, 1.05, .82), 1.3, .7); b.loft("stain", "xy(0)", scaled(w, 1500, 2300, -1900), "xy(60)", scaled(w, 1420, 2300, -1900), note="Yerdeki kükürt lekesi"); b.loft("stain", "xy(0)", scaled(w, 900, -2900, -1700), "xy(50)", scaled(w, 840, -2900, -1700)); b.loft("crust", "xy(690)", scaled(w, 620, -300, -400), "xy(780)", scaled(w, 520, -300, -400), note="Sırttaki kükürt kabuğu"); c.move("throat_glow", ["throat"], "pulse", (0, 0, 600), (0, 0, 1), .05, .8)
    r = c.part("rubble", "kaya parçaları", SCORIA2); [boulder(r, x, y, 0, q, h, 101+i, "Kaya parçaları" if i == 0 else "") for i, (x, y, q, h) in enumerate(((-3700, -500, 700, 620), (3900, -300, 620, 560), (-900, -2500, 480, 400)))]; return c

def obsidian():
    c = Prop("obsidian_rock", "Obsidyen kayası", MEDIUM, "break"); d = c.part("dark", "camsı koyu levhalar", GLASS1); l = c.part("light", "parlak kırık yüzler", GLASS2); u = rough((1, .72, 1.05, .8, 1), 1.15, .8)
    for i, (x, y, r, h, dx, dy) in enumerate(((-500, 500, 1500, 4600, 500, 300), (1300, 300, 1150, 3300, 700, 0), (-1900, -100, 1000, 2500, -500, -100), (300, -1100, 950, 1900, 200, -350), (2300, -900, 640, 1300, 350, -200))):
        p, q = (d, l) if i != 1 else (l, d); f = .7; p.loft("slab", "xy(0)", scaled(u, r, x, y), f"xy({h*f:g})", scaled(u, r*.86, x+dx*f, y+dy*f), note="Eğik kırılmış levha" if i < 2 else ""); q.loft("facet", f"xy({h*f:g})", scaled(u, r*.86, x+dx*f, y+dy*f), f"xy({h:g})", scaled(u, r*.3, x+dx*1.6, y+dy*1.4), note="Keskin kırık yüz" if i < 2 else "")
    b = c.part("bedrock", "taban kayası", B1); [boulder(b, x, y, 0, r, h, 121+i, "Taban kayaları" if i == 0 else "") for i, (x, y, r, h) in enumerate(((-2300, -1500, 750, 650), (1500, -1900, 700, 560), (2900, 700, 800, 700)))]; return c

def monitor_mast():
    c = Prop("monitor_mast", "Gaz ölçüm direği", MEDIUM, "topple"); b = c.part("footing", "beton kaide", CONC2); b.box("footing", -1000, 1000, -1000, 1000, 0, 350, note="Beton kaide")
    m = c.part("legs", "kafes direk", STEEL, steel=True); [strut(m, "leg", (sx*620, sy*620, 340), (sx*230, sy*230, 9000), 130, note="Daralan dört ayak" if sx < 0 and sy < 0 else "") for sx in (-1, 1) for sy in (-1, 1)]
    e = c.part("bracing", "çaprazlar", STEEL2); W = lambda z: 620-390*(z-340)/8660; Z = (900, 2300, 3700, 5100, 6500, 7900)
    for i, (z0, z1) in enumerate(zip(Z, Z[1:])):
        s = (-1)**i; bary(e, "brace_front", (-s*W(z0), z0), (s*W(z1), z1), 80, -W(z0)-30, -W(z1)+50, "Ön ve arka çaprazlar" if i == 0 else ""); bary(e, "brace_back", (s*W(z0), z0), (-s*W(z1), z1), 80, W(z1)-50, W(z0)+30)
    t = c.part("bands", "kırmızı uyarı kuşakları", RED); [t.box("band", -W(z)-90, W(z)+90, -W(z)-90, W(z)+90, z, z+330, note="Kırmızı uyarı kuşağı" if z < 5000 else "") for z in (4400, 8550)]
    a = c.part("arms", "ölçüm kolları", DARK); a.box("arm", -1500, 1500, -50, 50, 7250, 7350, note="Ölçüm aletlerinin kolu"); a.box("top_pole", -50, 50, -50, 50, 8850, 10150, note="Tepe direği"); a.box("sensor", -1620, -1220, -200, 200, 6750, 7260, note="Gaz ölçer"); a.box("sensor", 1300, 1560, -130, 130, 7340, 7800)
    n = c.part("cups", "rüzgârölçer", ORANGE); n.box("cup_arm", -480, 480, -40, 40, 10140, 10220, note="Dönen rüzgârölçer"); n.box("cup_cross", -40, 40, -480, 480, 10225, 10300); [n.box("cup", x-110, x+110, y-110, y+110, 10090, 10330) for x, y in ((-500, 0), (500, 0), (0, -500), (0, 500))]; c.move("wind_cups", ["cups"], "spin", (0, 0, 10180), (0, 0, 1), 220)
    s = c.part("solar", "güneş paneli", PANE); s.px("solar", [(-1500, 2100), (-1440, 2050), (-700, 3150), (-760, 3200)], -900, 900, note="Eğik güneş paneli"); k = c.part("box", "kayıt kutusu", YELLOW); k.box("logger", -450, 450, -920, -560, 900, 1700, note="Kayıt kutusu"); return c

def pipeline():
    c = Prop("pipeline", "Buhar boru hattı", MEDIUM, "break"); s = c.part("supports", "çelik ayaklar", DARK, steel=True); R = 330; z = 1500
    for x in (-5300, -2300, 2300, 5300): s.box("support", x-110, x+110, -700, -520, 0, z-150, note="H ayaklar" if x < -5000 else ""); s.box("support", x-110, x+110, 520, 700, 0, z-150); s.box("support_beam", x-130, x+130, -800, 800, z-R-200, z-R)
    p = c.part("pipe", "yalıtımlı borular", STEEL); [conex(p, "pipe", R, a, R, b, 0, z, 10, "Yatay boru" if a < -5000 else "") for a, b in ((-6400, -3850), (-3750, -1950), (1950, 3750), (3850, 6400))]
    q = c.part("bend", "genleşme halkası", STEEL); [q.cyl("riser", R, z-R, 3700, 10, x, 0, "Genleşme halkasının dikmesi" if x < 0 else "") for x in (-1600, 1600)]; conex(q, "crossover", R, -1920, R, 1920, 0, 4040, 10, "Üstten geçen boru")
    f = c.part("flanges", "flanşlar", ORANGE); [conex(f, "flange", 430, x-55, 430, x+55, 0, z, 10, "Turuncu flanşlar" if x < -3000 else "") for x in (-3800, -1990, 1990, 3800)]; [f.cyl("flange_ring", 430, 2550, 2660, 10, x, 0) for x in (-1600, 1600)]
    w = c.part("wheel", "vana", RED); w.box("valve_body", 4350, 4850, -200, 200, 1790, 2150, note="Vana gövdesi"); w.cyl("valve_stem", 60, 2140, 2500, 6, 4600, 0); w.cyl("valve_wheel", 380, 2480, 2560, 8, 4600, 0, "Vana çarkı")
    r = c.part("rocks", "kayalar", B1); [boulder(r, x, y, 0, a, b, 141+i, "Kayalar" if i == 0 else "") for i, (x, y, a, b) in enumerate(((-200, -300, 850, 800), (3700, -700, 520, 450)))]; return c

def ash_shelter():
    c = Prop("ash_shelter", "Çelik sığınak", MEDIUM, "break"); a = c.part("hut", "konteyner gövde", BLUE); a.box("hut", -2700, 2700, -1200, 1200, 250, 2700, note="Çelik konteyner"); r = c.part("ribs", "saç kıvrımları", "#245A8C"); [r.box("rib", x-90, x+90, -1260, 1260, 420, 2560, note="Oluklu saç" if x < -2300 else "") for x in (-2400, -1900, 1500, 1950, 2400)]
    k = c.part("skids", "kızaklar ve köşeler", DARK); [k.box("skid", -2800, 2800, y-140, y+140, 0, 260, note="Çelik kızak" if y < 0 else "") for y in (-900, 900)]; [k.box("corner", x-90, x+90, y-90, y+90, 250, 2790) for x in (-2690, 2690) for y in (-1190, 1190)]
    t = c.part("roof", "kül çatısı", STEEL2); t.py("roof", [(-3100, 3000), (3100, 3500), (3100, 3640), (-3100, 3140)], -1700, 1600, note="Külü kaydıran eğik çatı"); [k.box("roof_post", x-70, x+70, y-70, y+70, 2690, z) for x, z in ((-2500, 3080), (2500, 3480)) for y in (-1000, 1000)]
    h = c.part("ash_heap", "çatıda biriken kül", B4); h.py("ash_heap", [(-2900, 3150), (900, 3455), (700, 3620), (-2300, 3480)], -1300, 1200, note="Çatıda biriken kül")
    d = c.part("door", "kapı", ORANGE); d.box("door", -900, 100, -1300, -1190, 300, 2400, note="Turuncu çelik kapı"); d.box("vent_flap", 500, 1200, -1290, -1190, 1500, 2100, note="Kepenk"); g = c.part("panes", "cam", PANE); g.box("pane", -650, -150, -1330, -1290, 1550, 2100, note="Kapı camı")
    m = c.part("kit", "dış donanım", STEEL); m.box("generator", 2850, 4000, -700, 500, 0, 1100, note="Jeneratör kutusu"); m.box("exhaust", 3050, 3200, 150, 300, 1090, 1750); m.box("locker", -3600, -2850, -600, 500, 0, 1400, note="Dolap"); y = c.part("marks", "sarı levhalar", YELLOW); y.py("mark", [(-2100, 1700), (-1300, 1700), (-1700, 2400)], -1300, -1250, note="Üçgen uyarı levhası"); y.box("kit_mark", 3100, 3750, -730, -690, 500, 800); return c

def lavawall():
    c = Prop("lavawall", "Lav yönlendirme duvarı", MEDIUM, "break"); a = c.part("blocks", "beton bloklar", CONC); b = c.part("blocks_dark", "isli bloklar", CONC2); y = c.part("bands", "sarı uyarı bandı", YELLOW)
    J = lambda x0, x1, z0: [(x0+60, z0), (x1-60, z0), (x1, z0+80), (x1, z0+1080), (x1-60, z0+1140), (x0+60, z0+1140), (x0, z0+1080), (x0, z0+80)]
    for k, (z, X) in enumerate(((0, (-4500, -2250, 0, 2250, 4500)), (1150, (-3375, -1125, 1125, 3375)), (2300, (-2250, 0)))):
        for i, x in enumerate(X): (a if (i+k) % 3 else b).py("block", J(x-1100, x+1100, z), -650+k*40, 650-k*40, note="Üst üste geçen beton blok" if (k, i) in ((0, 0), (0, 1)) else "")
    [y.box("band", x-1000, x+1000, -680, -630, 700, 960, note="Uyarı bandı" if x < -4000 else "") for x in (-4500, 0, 4500)]; s = c.part("stripes", "band şeritleri", DARK); [s.py("stripe", [(x+o, 700), (x+o+220, 700), (x+o+420, 960), (x+o+200, 960)], -695, -675) for x in (-4500, 0, 4500) for o in (-800, 100)]
    l = c.part("crust", "arkada soğuyan lav", CHAR); l.px("crust", [(600, 0), (3400, 0), (2900, 900), (1700, 1900), (680, 2100)], -4300, 3300, note="Duvarın arkasında yığılmış lav kabuğu"); g = c.part("glow", "kabuk çatlakları", LAVA); [barx(g, "crack", (690, 2110), (1720, 1910), 60, x-90, x+90, "Kabuktaki kor çatlak" if x < -3000 else "") for x in (-3300, -1400, 700, 2500)]; c.move("crack_glow", ["glow"], "pulse", (0, 1200, 2000), (0, 0, 1), .04, .7); return c

# ---------- küçük
def lava_rock():
    c = Prop("lava_rock", "Kor çatlaklı kaya", SMALL, "solid"); a = c.part("shell", "kaya kabuk", B1); b = c.part("shell_red", "kızıl kabuk", SCORIA2); R = rough((1.1, .74, 1.02, .8, 1.12, .7))
    for i, (x, y, r, z) in enumerate(((-780, 150, 880, 1900), (820, 300, 800, 1450), (80, -900, 640, 1050))): p = b if i == 1 else a; tube(p, "shell", R, [(x*1.1, y*1.1, 0, r*1.12), (x*1.05, y*1.05, z*.5, r), (x*.8+90*i, y*.8, z, r*.45)], "Ayrılmış kabuk" if i < 2 else "")
    k = c.part("core", "içteki kor", LAVA); k.cone("core", 850, 0, 560, 1080, 7, 0, 80, "Çatlaklardan görünen kor"); return c

def burnt_tree():
    c = Prop("burnt_tree", "Yanmış ağaç", SMALL, "topple"); t = c.part("trunk", "kömürleşmiş gövde", CHAR); [limb(t, "trunk", a, b, r0, r1, 6, "Eğri gövde" if a[2] == 0 else "") for a, b, r0, r1 in (((0, 0, 0), (50, 0, 700), 520, 330), ((50, 0, 700), (-90, 40, 3000), 330, 240), ((-90, 40, 3000), (220, 0, 5600), 240, 60))]
    b = c.part("limbs", "çıplak dallar", "#4A4549"); [limb(b, "limb", p, q, r0, r1, 5, "Çıplak dal" if i == 0 else "") for i, (p, q, r0, r1) in enumerate((((-80, 40, 2500), (-1300, 100, 4100), 150, 45), ((0, 0, 3500), (1350, -150, 4700), 130, 40), ((-700, 70, 3300), (-1700, -200, 3900), 80, 30), ((90, 0, 4500), (-500, 200, 5700), 90, 30), ((700, -70, 4100), (900, 300, 5200), 70, 25)))]
    a = c.part("ash", "dipteki kül", B4); a.cone("ash", 1250, 0, 700, 190, 8, note="Kül yığını"); return c

def fuel_drums():
    c = Prop("fuel_drums", "Yakıt varilleri", SMALL, "burst"); p = c.part("pallet", "çelik palet", DARK); [p.box("pallet_foot", -1350, 1350, y-90, y+90, 0, 130, note="Palet ayağı" if y < 0 else "") for y in (-800, 800)]; p.box("pallet", -1400, 1400, -950, 950, 130, 230, note="Çelik palet")
    D = ((-680, -300), (640, -350), (0, 560)); b = c.part("drums", "kırmızı variller", RED, steel=True); [b.cyl("drum", 560, 230, 1850, 10, x, y, "Yakıt varili" if x < -600 else "") for x, y in D]
    r = c.part("hoops", "varil çemberleri", STEEL2); [r.cyl("hoop", 590, 960, 1060, 10, x, y, "Orta çember" if x < -600 else "") for x, y in D]; w = c.part("marks", "uyarı levhaları", YELLOW); [w.py("mark", [(x-210, 1430), (x, 1220), (x+210, 1430), (x, 1640)], y-575, y-530, note="Baklava uyarı levhası" if x < 0 else "") for x, y in D[:2]]
    s = c.part("cap", "dolum ağızları", DARK); [s.box("cap", x+120, x+300, y-90, y+90, 1845, 1910) for x, y in D]; return c

def hazard_sign():
    c = Prop("hazard_sign", "Uyarı levhası", SMALL, "topple"); p = c.part("posts", "çelik direkler", STEEL2, steel=True); [p.box("post", x-70, x+70, -60, 60, 0, 3300, note="Çelik direk" if x < 0 else "") for x in (-600, 600)]
    b = c.part("board", "siyah kenar", DARK); b.py("board", [(-1450, 1700), (1450, 1700), (0, 4150)], -130, -60, note="Üçgen levha"); b.box("lower", -1150, 1150, -130, -60, 1080, 1560, note="Alt levha")
    y = c.part("face", "sarı yüz", YELLOW); y.py("face", [(-1180, 1850), (1180, 1850), (0, 3850)], -160, -125, note="Sarı yüz"); s = c.part("symbol", "yanardağ simgesi", DARK); s.py("symbol", [(-640, 2000), (640, 2000), (190, 2720), (-190, 2720)], -185, -155, note="Yanardağ simgesi"); r = c.part("arrow", "kırmızı ok", RED); r.py("eruption", [(-90, 2790), (90, 2790), (150, 3250), (-150, 3250)], -185, -155, note="Püskürme çizgisi"); r.py("arrow", [(-900, 1250), (350, 1250), (350, 1130), (950, 1320), (350, 1510), (350, 1390), (-900, 1390)], -160, -125, note="Kaçış yönü oku"); return c

def seismo():
    c = Prop("seismo", "Deprem ölçüm kutusu", SMALL, "topple"); b = c.part("pad", "beton taban", CONC2); b.box("pad", -950, 950, -700, 700, 0, 200, note="Beton taban"); a = c.part("cabinet", "alet dolabı", WHITE); a.box("cabinet", -750, 250, -450, 450, 200, 1450, note="Alet dolabı")
    d = c.part("trim", "dolap ayrıntıları", DARK); d.box("lid", -810, 310, -510, 510, 1450, 1540, note="Kapak"); d.box("grille", -600, 100, -475, -440, 380, 620); d.box("mast", 560, 680, -60, 60, 200, 3050, note="Direk"); o = c.part("stripe", "turuncu kuşak", ORANGE); o.box("stripe", -765, 265, -465, 465, 950, 1150, note="Turuncu kuşak"); o.box("beacon", 540, 700, -80, 80, 3050, 3260, note="İkaz lambası")
    s = c.part("solar", "güneş paneli", PANE); s.px("solar", [(-560, 1950), (-510, 1900), (330, 2600), (280, 2660)], -100, 1340, note="Eğik güneş paneli"); g = c.part("solar_edge", "panel çerçevesi", STEEL); g.px("solar_edge", [(-590, 1880), (-540, 1835), (360, 2585), (310, 2630)], -150, -100); g.px("solar_edge", [(-590, 1880), (-540, 1835), (360, 2585), (310, 2630)], 1340, 1390); return c

def windsock():
    c = Prop("windsock", "Rüzgâr hortumu", SMALL, "topple"); b = c.part("footing", "beton kaide", CONC2); b.box("footing", -450, 450, -450, 450, 0, 300, note="Beton kaide"); p = c.part("pole", "çelik direk", STEEL, steel=True); p.cyl("pole", 85, 290, 5600, 6, note="Çelik direk")
    f = c.part("ring", "ağız halkası", DARK); f.box("swivel", -110, 420, -60, 60, 5150, 5270, note="Döner bağlantı"); conex(f, "ring", 440, 400, 440, 480, 0, 5210, 8, "Ağız halkası"); o = c.part("sock_orange", "turuncu dilimler", ORANGE); w = c.part("sock_white", "beyaz dilimler", WHITE)
    r = lambda i: 420-i*48; z = lambda i: 5210-i*45
    for i in range(5): q = o if i % 2 == 0 else w; q.loft("sock", f"yz({480+i*520})", ngon(r(i), 8, 0, z(i)), f"yz({480+(i+1)*520})", ngon(r(i+1), 8, 0, z(i+1)), note="Kumaş dilimi" if i < 2 else "")
    c.move("sock", ["ring", "sock_orange", "sock_white"], "swing", (0, 0, 5210), (0, 0, 1), 22, .35); return c

def basaltpile():
    c = Prop("basaltpile", "Devrik sütun parçaları", SMALL, "break"); a = c.part("lying", "yatan sütunlar", B2); conex(a, "lying", 480, -1700, 480, 700, -350, 418, 6, "Yatan sütun", ph=0); conex(a, "lying", 440, -1300, 440, 900, 560, 384, 6, ph=0); conex(a, "lying", 430, -1000, 430, 1000, 60, 1130, 6, "Üstteki sütun", ph=0)
    b = c.part("standing", "dik kırık sütunlar", B1); [b.cyl("standing", r, 0, h, 6, x, y, "Dik kırık sütun" if i == 0 else "") for i, (x, y, r, h) in enumerate(((1500, 100, 520, 1700), (1250, 1080, 500, 1150), (1700, -950, 440, 620)))]
    t = c.part("faces", "taze kırık yüzler", B4); [t.cyl("broken_top", r*.86, h-5, h+60, 6, x, y) for x, y, r, h in ((1500, 100, 520, 1700), (1250, 1080, 500, 1150))]; conex(t, "broken_end", 400, -1740, 400, -1695, -350, 418, 6, "Taze kırık uç", ph=0); return c

ALL = [cone, lava_arch, lavafall, metal_bridge, columns, geotherm, observatory, gas_vent, obsidian, monitor_mast, pipeline, ash_shelter, lavawall, lava_rock, burnt_tree, fuel_drums, hazard_sign, seismo, windsock, basaltpile]
PLACES = {"cone": (0, 0), "lava_arch": (31000, 0), "lavafall": (-24000, 0), "metal_bridge": (-29000, -17000), "columns": (-16000, -17000), "geotherm": (-5000, -17000), "observatory": (6500, -17000), "gas_vent": (17000, -17000), "obsidian_rock": (25500, -17000), "monitor_mast": (33000, -17000),
          "pipeline": (-28000, -28000), "ash_shelter": (-15000, -28000), "lavawall": (-3000, -28000), "lava_rock": (6500, -28000), "burnt_tree": (11500, -28000), "fuel_drums": (16000, -28000), "hazard_sign": (20500, -28000), "seismo": (25000, -28000), "windsock": (29000, -28000), "basaltpile": (35500, -28000)}
if __name__ == "__main__": main(ALL, "Volkan çevresi", PLACES)
