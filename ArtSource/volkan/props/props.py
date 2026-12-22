"""Volkan'ın 14 çevre modeli: 1 işaret, 1 yol üstü kemer, 3 büyük, 4 orta, 5 küçük."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
LAVA, HOT, ROCK, DARK, RED, ASH = "#FF5A1F", "#FFC23D", "#6A5656", "#4A3B3B", "#8A3B33", "#A3918A"
CRUST, SULPHUR, PUFF, CHAR, WOOD, STEEL, RUST, CREAM, GEM, GEM2 = "#57494A", "#E8C948", "#EADFD6", "#3B3236", "#8A5636", "#8D99A3", "#B5482A", "#FFF1D2", "#6B4FA0", "#9C86D6"

def scaled(unit, r, cx=0, cy=0):
    """Ölçekli iki kesit tam paralel kalsın diye birim şekil 3, yarıçap 2 basamak."""
    r, cx, cy = round(r, 2), round(cx, 2), round(cy, 2); return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in unit]
def rough(radii, sx=1, sy=1, ph=0.0):
    n = len(radii); return [(sx*k*math.cos(2*math.pi*(i+ph)/n), sy*k*math.sin(2*math.pi*(i+ph)/n)) for i, k in enumerate(radii)]
def quad(t, d=.5, w=.5):
    """t yönüne bakan dörtgen birim kesit: d derinlik, w genişlik (yarım)."""
    C, S = math.cos(t), math.sin(t); return [(a*C-b*S, a*S+b*C) for a, b in ((-d, -w), (d, -w), (d, w), (-d, w))]
def tube(p, n, u, pts, note=""):
    """Kaydırılıp ölçeklenen kesitlerden dikey gövde: pts = (x, y, z, r)."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        p.loft(n, f"xy({a[2]:g})", scaled(u, a[3], a[0], a[1]), f"xy({b[2]:g})", scaled(u, b[3], b[0], b[1]), note=note if i == 0 else "")
def span(p, n, u, pts, note=""):
    """tube ile aynı, X boyunca: pts = (x, y, z, r)."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        p.loft(n, f"yz({a[0]:g})", scaled(u, a[3], a[1], a[2]), f"yz({b[0]:g})", scaled(u, b[3], b[1], b[2]), note=note if i == 0 else "")
def strut(p, n, a, b, w, note=""):
    q = lambda x, y: box2(x-w/2, x+w/2, y-w/2, y+w/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def bar(a, b, w):
    """xz düzleminde iki nokta arası çubuk."""
    l = math.dist(a, b); nx, nz = -(b[1]-a[1])/l*w/2, (b[0]-a[0])/l*w/2
    return [(a[0]+nx, a[1]+nz), (a[0]-nx, a[1]-nz), (b[0]-nx, b[1]-nz), (b[0]+nx, b[1]+nz)]
def hexes(p, items, note=""):
    """Altıgen bazalt sütunları: (x, y, r, z0, z1)."""
    for i, (x, y, r, z0, z1) in enumerate(items): p.cyl("column", r, z0, z1, 6, x, y, note=note if i == 0 else "")
def rocks(p, items, note="Düşmüş kaya"):
    u = rough((1, .8, 1.1, .85, 1.05))
    for i, (x, y, r, h) in enumerate(items): p.loft("boulder", "xy(0)", scaled(u, r, x, y), f"xy({h:g})", scaled(u, r*.6, x, y), note=note if i == 0 else "")

def cone():
    c = Prop("cone", "Kraterli koni", HERO)
    U = rough((1, .9, 1.05, .93, 1.02, .88, 1.04, .92, 1.0, .9, 1.06, .94))
    for n, t, col, lay in (("skirt", "etek", CRUST, ((0, 1700, 12000, 9900), (1700, 4600, 9700, 7600))), ("waist", "kızıl orta kuşak", RED, ((4560, 8200, 7350, 5350),)),
                           ("neck", "üst kuşak", ROCK, ((8160, 11200, 5150, 3850),)), ("band", "kül şeritleri", ASH, ((4300, 4760, 7900, 7750), (7950, 8380, 5600, 5480)))):
        p = c.part(n, t, col)
        for i, (z0, z1, r0, r1) in enumerate(lay): p.loft("layer", f"xy({z0})", scaled(U, r0), f"xy({z1})", scaled(U, r1), note="Basamaklı koni" if i == 0 else "")
    k = c.part("core", "krater içindeki lav", LAVA); k.cone("core", 3300, 10800, 3000, 12300, 9, note="Tepe kopunca görünen lav")
    h = c.part("heart", "lavın sıcak ortası", HOT); h.cone("heart", 2000, 12200, 1500, 12650, 7, note="Sarı sıcak orta")
    c.move("lava_lake", ["core", "heart"], "pulse", (0, 0, 10800), (0, 0, 1), .05, .7)
    # Tepe: altı ayrı kaya; olayda her biri dışarı devrilir
    for i, (z1, lean, col) in enumerate(((15000, 1.0, ROCK), (13900, .9, CRUST), (15600, 1.05, ROCK), (14300, .9, RED), (15200, 1.0, ROCK), (13600, .95, CRUST))):
        t = 2*math.pi*(i+.5)/6; C, S = math.cos(t), math.sin(t); u = quad(t, .42, .98); n = f"rim_{i+1}"
        p = c.part(n, "kopan tepe kayası", col)
        zm = 11100+(z1-11100)*.5
        tube(p, "rim", u, [(3350*C, 3350*S, 11100, 1950), (3080*C, 3080*S, zm, 1720), (2620*lean*C, 2620*lean*S, z1, 1150)], "Kraterin kenarındaki kaya")
        tube(p, "rim_ledge", u, [(3780*C, 3780*S, 11100, 1250), (3520*C, 3520*S, zm-500, 900)], "Dış basamak")
        g = c.part(n+"_glow", "kayanın kor iç yüzü", LAVA); gu = quad(t, .1, .7)
        tube(g, "glow", gu, [(2580*C, 2580*S, 12250, 1500), (2400*C, 2400*S, zm+300, 1300)], "Kopan kayanın kor iç yüzü")
        c.move(n, [n, n+"_glow"], "hinge", (4100*C, 4100*S, 11100), (-S, C, 0), 125, 1, "event")
    s = c.part("streams", "yamaçtan akan lav", LAVA)
    for j, (t, w) in enumerate(((-math.pi/2+.05, 1500), (-math.pi/2+1.15, 1000), (-math.pi/2-1.25, 1150), (math.pi*.6, 1100))):
        u = quad(t, .5, 1.0); C, S = math.cos(t), math.sin(t)
        pts = ((3700, 11600, .62), (5050, 8150, .75), (7550, 4500, .9), (9750, 1600, 1.05), (11900, 0, 1.25))
        tube(s, "stream", u, [(r*C, r*S, z, w*k) for r, z, k in pts[::-1]], "Kraterden inen lav kolu" if j == 0 else "")
    q = c.part("streams_hot", "lavın sarı ortası", HOT)
    for t, w in ((-math.pi/2+.05, 560), (-math.pi/2+1.15, 380), (-math.pi/2-1.25, 420)):
        u = quad(t, 1.1, 1.0); C, S = math.cos(t), math.sin(t)
        tube(q, "stream_hot", u, [((r+220)*C, (r+220)*S, z, w*k) for r, z, k in ((3900, 11500, .62), (5250, 8150, .75), (7800, 4500, .9), (10050, 1600, 1.05), (12250, 0, 1.25))[::-1]], "Akıntının ortası" if w == 560 else "")
    e = c.part("ridges", "yamaç sırtları", ROCK)
    for j, (t, w) in enumerate(((-1.05, 900), (-2.15, 1000), (-.05, 1000), (.75, 900), (2.65, 950), (3.45, 850))):
        u = [(a*math.cos(t)-b*math.sin(t), a*math.sin(t)+b*math.cos(t)) for a, b in ((-1, -.6), (.2, -.6), (.62, 0), (.2, .6), (-1, .6))]
        tube(e, "ridge", u, [(r*math.cos(t), r*math.sin(t), z, w*k) for r, z, k in ((11700, 0, 1.35), (9500, 2100, 1.15), (7250, 5000, .9), (5600, 7600, .55))], "Yamaçtan inen kaya sırtı" if j == 0 else "")
    v = c.part("vent", "yan krater", RED); V = rough((1, .9, 1.05, .92, 1.03, .88, 1))
    tube(v, "vent", V, [(-6900, -8300, 0, 3300), (-6900, -8300, 2300, 2000), (-6900, -8300, 3700, 1250)], "Yamaçtaki küçük krater")
    o = c.part("vent_lava", "yan kraterin lavı", LAVA); o.cone("vent_lava", 950, 3600, 760, 3860, 7, -6900, -8300, "Küçük kraterin ağzı")
    tube(o, "vent_stream", quad(-1.9, .5, .9), [(-6900+math.cos(-1.9)*r, -8300+math.sin(-1.9)*r, z, w) for r, z, w in ((3500, 0, 760), (2150, 2300, 560), (1200, 3800, 430))], "Küçük kraterden taşan lav")
    f = c.part("plume", "tepedeki duman", PUFF); W = rough((1, .92, 1.04, .9, 1, .95, 1.03))
    for x, y, z, r in ((200, 0, 16300, 1500), (1500, 300, 18300, 2000), (200, 500, 20600, 1600), (2600, 200, 21700, 1150)):
        tube(f, "puff", W, [(x, y, z-r*.72, r*.55), (x, y, z-r*.1, r), (x, y, z+r*.65, r*.55)], "Yükselen duman" if z == 16300 else "")
    c.move("plume", ["plume"], "slide", (0, 0, 16000), (0, 0, 1), 500, .18)
    c.move("lava_flow", ["streams", "streams_hot"], "flow", (0, 0, 11600), (0, 0, -1), 1.6)
    b = c.part("boulders", "eteğe düşen kayalar", ROCK); rocks(b, ((-1900, -12300, 800, 760), (4700, -11200, 800, 760), (10600, -5200, 1000, 900), (-10900, 3600, 900, 800)))
    return c

def lava_arch():
    c = Prop("lava_arch", "Lav kemeri", BIG)   # iç açıklık yerde 14,4 m, ortada 8 m
    u = rough((1, .9, 1.04, .9, 1, .92, 1.05, .88), 1, .82, .5); v = rough((.8, .9, .82, .92, .8, .88, .82, .9), 1, 1, .5)
    for s, n in ((-1, "left"), (1, "right")):
        f = 1 if s < 0 else .92
        a = c.part(n+"_foot", "ayak", CRUST); tube(a, "foot", u, [(s*9900, 0, 0, 2650*f), (s*9750, 0, 2500, 2150*f)], "Geniş ayak")
        b = c.part(n+"_leg", "kızıl orta", RED); tube(b, "leg", u, [(s*9650, 0, 2460, 1950*f), (s*9350, 0, 5200, 1850*f)], "Kızıl kaya")
        d = c.part(n+"_shoulder", "omuz", ROCK); tube(d, "shoulder", u, [(s*9250, 0, 5160, 2050*f), (s*8900, 0, 8600, 2150*f), (s*8300, 0, 10300, 1150*f)], "Omuz")
    w = c.part("crown", "kemer kayası", CRUST); span(w, "crown", v, [(-8800, 0, 8450, 1900), (-4300, 0, 9750, 1500), (300, 0, 10250, 1250), (4600, 0, 9800, 1450), (8800, 0, 8350, 1800)], "Köprü kayası")
    h = c.part("horns", "tepe dikenleri", ROCK)
    for x, y, z, r, k in ((-6200, 200, 9900, 900, 2600), (-2300, -100, 10700, 700, 1900), (2600, 100, 10900, 800, 2500), (6300, -150, 9900, 850, 1900)): h.loft("horn", f"xy({z})", scaled(rough((1, .85, 1, .9, 1.05)), r, x, y), f"xy({z+k})", scaled(rough((1, .85, 1, .9, 1.05)), r*.25, x*1.05, y), note="Sivri kaya" if x == -6200 else "")
    l = c.part("seam", "lav damarı", LAVA); q = [(-1, -.5), (.4, -.5), (.4, .5), (-1, .5)]
    span(l, "seam", q, [(-9300, -1250, 8300, 620), (-4300, -1000, 9850, 560), (300, -820, 10350, 520), (4600, -980, 9900, 560), (9300, -1200, 8250, 620)], "Kemer boyunca lav damarı")
    for s in (-1, 1): tube(l, "leg_seam", quad(-math.pi/2, .5, .55), [(s*9900, -2350, 0, 1050), (s*9750, -1950, 2500, 800), (s*9350, -1720, 5200, 700), (s*9050, -1700, 8600, 620)], "Ayaktan inen lav" if s < 0 else "")
    for x, z in ((-5200, 7250), (5400, 7300)): l.cone("drip", 90, z, 330, z+1400, 5, x, -900, "Donmuş lav damlası" if x < 0 else "")
    c.move("lava_flow", ["seam"], "flow", (0, -1000, 9000), (0, 0, -1), 1.1)
    e = c.part("pools", "dipteki lav gölcükleri", HOT)
    for s in (-1, 1): e.loft("pool", "xy(0)", scaled(rough((1, .8, 1.05, .9, 1, .85)), 1500, s*10100, -2700), "xy(110)", scaled(rough((1, .8, 1.05, .9, 1, .85)), 1320, s*10100, -2700), note="Lav gölcüğü" if s < 0 else "")
    b = c.part("rubble", "dökülen kayalar", ROCK); rocks(b, ((-12100, -1700, 800, 760), (12000, -1500, 900, 850), (8600, 2700, 700, 620)))
    return c

def lavafall():
    c = Prop("lavafall", "Lav şelalesi", BIG)
    a = c.part("cliff", "bazalt duvar", CRUST); hexes(a, ((-4300, 900, 980, 0, 7600), (-2650, 1500, 980, 0, 9300), (2650, 1500, 980, 0, 8900), (4300, 900, 980, 0, 6900), (-5050, -750, 900, 0, 4300), (5050, -750, 900, 0, 3700)), "Altıgen bazalt sütunlar")
    b = c.part("cliff_red", "kızıl sütunlar", RED); hexes(b, ((-3300, -350, 820, 0, 6000), (3300, -350, 820, 0, 5300), (-1050, 2300, 1000, 0, 9900), (1000, 2300, 1000, 0, 9500)), "Kızıl sütunlar")
    t = c.part("caps", "kül kaplı başlar", ASH)
    for i, (x, y, r, z) in enumerate(((-4300, 900, 980, 7600), (-2650, 1500, 980, 9300), (2650, 1500, 980, 8900), (4300, 900, 980, 6900), (-5050, -750, 900, 4300), (5050, -750, 900, 3700), (-3300, -350, 820, 6000), (3300, -350, 820, 5300))): t.cone("ash_cap", r+60, z-30, r*.8, z+260, 6, x, y, "Kül başlığı" if i == 0 else "")
    k = c.part("shelf", "arka kaya", ROCK); k.taper("shelf", (-2300, 2300, 300, 2200), 0, (-1900, 1900, 700, 2200), 7900, "Lavın üstünden aktığı kaya")
    f = c.part("fall", "akan lav", LAVA)
    f.px("fall", [(2100, 7850), (2100, 8350), (500, 8300), (-150, 7700), (-500, 5200), (-650, 5000), (-900, 1900), (-1250, 1500), (-1500, 0), (300, 0), (300, 1500), (700, 7800)], -1650, 1650, note="Basamaklı lav perdesi")
    h = c.part("fall_hot", "lavın sıcak ortası", HOT)
    for x0, x1, d in ((-950, -250, 110), (250, 700, 140)): h.px("streak", [(2000, 8300), (2000, 8300+d), (450, 8300+d), (-150-d, 7750), (-500-d, 5230), (-650-d, 5030), (-900-d, 1930), (-1250-d, 1530), (-1500-d, 0), (-1300, 0), (-700, 1900), (-300, 5200), (100, 7600), (520, 8200)], x0, x1, note="Sarı akıntı" if x0 < 0 else "")
    c.move("lava_flow", ["fall", "fall_hot"], "flow", (0, -500, 8000), (0, 0, -1), 3)
    u = rough((1, .9, 1.06, .88, 1.02, .92, 1.05, .9), 1.25, .8)
    p = c.part("pool", "lav havuzu", LAVA); p.loft("pool", "xy(0)", scaled(u, 3300, 0, -2300), "xy(180)", scaled(u, 3100, 0, -2300), note="Lav havuzu")
    r = c.part("rubble", "havuz kenarı kayaları", ROCK); rocks(r, ((-4100, -3000, 1000, 1000), (3900, -3400, 850, 800), (-1900, -4800, 700, 520), (1700, -4900, 600, 480), (5300, -2400, 650, 560)))
    return c

def basalt_bridge():
    c = Prop("basalt_bridge", "Bazalt köprü", BIG, "break")
    a = c.part("pillars", "altıgen ayaklar", CRUST)
    for i, x in enumerate((-5200, 0, 5200)): hexes(a, [(x-560, 0, 620, 0, 4300-(i == 1)*300), (x+560, 0, 620, 0, 4100-(i == 1)*300), (x, 960, 620, 0, 4200-(i == 1)*300)], "Üçlü sütun demetleri" if i == 0 else "")
    k = c.part("capitals", "sütun başları", RED)
    for i, x in enumerate((-5200, 0, 5200)): k.taper("capital", (x-1150, x+1150, -750, 1650), 3800, (x-1650, x+1650, -1150, 1950), 4500, "Kızıl sütun başı" if i == 0 else "")
    d = c.part("deck", "taş tabliyeler", ROCK); X = ((-7300, -4000, 0), (-3750, -1450, 260), (-1200, 1200, 420), (1450, 3750, 260), (4000, 7300, 0))
    for i, (x0, x1, h) in enumerate(X): d.py("slab", [(x0, 4450), (x1, 4450), (x1, 5050+h), (x1-120, 5170+h), (x0+120, 5170+h), (x0, 5050+h)], -1500, 2300, note="Kambur köprünün ayrı taşları" if i == 0 else "")
    e = c.part("core", "taş arasındaki kor", LAVA)
    for i, (x, h) in enumerate(((-3875, 60), (-1325, 270), (1325, 270), (3875, 60))): e.box("core", x-500, x+500, -1380, 2180, 4620+h, 4960+h, note="Yarıklardan görünen kor" if i == 0 else "")
    c.move("gap_glow", ["core"], "pulse", (0, 400, 4900), (0, 0, 1), .03, .8)
    r = c.part("rail", "korkuluk taşları", ASH)
    for i, (x, h) in enumerate(((-6700, 0), (-4500, 0), (-2600, 260), (0, 420), (2600, 260), (4500, 0), (6700, 0))):
        for y in (-1200, 2000): r.cone("rail_post", 300, 5100+h, 230, 6050+h-(i % 3)*160, 6, x, y, "Kısa altıgen korkuluklar" if i == 0 and y < 0 else "")
    p = c.part("pool", "köprü altındaki lav", LAVA); p.loft("pool", "xy(0)", scaled(rough((1, .9, 1.05, .88, 1.02, .9)), 1500, -2600, 300), "xy(130)", scaled(rough((1, .9, 1.05, .88, 1.02, .9)), 1350, -2600, 300), note="Lav gölcüğü")
    return c

def metal_bridge():
    c = Prop("metal_bridge", "Metal köprü", BIG, "break")
    f = c.part("piers", "beton ayaklar", ASH, steel=True)
    for x in (-5400, 5400): f.taper("pier", (x-1000, x+1000, -1700, 1700), 0, (x-650, x+650, -1500, 1500), 3000, "Beton ayak" if x < 0 else "")
    d = c.part("deck", "tabliye", STEEL); d.box("deck", -6600, -250, -1450, 1450, 2950, 3200, note="Ortadan ayrık iki tabliye"); d.box("deck", 250, 6600, -1450, 1450, 2950, 3200)
    k = c.part("joint_plate", "kızgın orta parça", LAVA); k.box("joint_plate", -330, 330, -1300, 1300, 2990, 3160, note="Isınan bağlantı")
    c.move("hot_joint", ["joint_plate"], "pulse", (0, 0, 3075), (0, 0, 1), .06, .8)
    for s, n in ((-1, "front"), (1, "back")):
        y0, y1 = sorted((s*1450, s*1700)); a = c.part("chord_"+n, "boyuna kirişler", RUST)
        a.box("chord", -6700, 6700, y0, y1, 2850, 3250, note="Alt kiriş"); a.box("top_chord", -4500, 4500, y0, y1, 5750, 6050, note="Üst kiriş")
        b = c.part("web_"+n, "çaprazlar", "#D9653A"); m0, m1 = sorted((s*1490, s*1660))
        P = [(-6450, 3150), (-4300, 5850), (-2150, 3150), (0, 5850), (2150, 3150), (4300, 5850), (6450, 3150)]
        for i, (q, w) in enumerate(zip(P, P[1:])): b.py("diagonal", bar(q, w, 240), m0, m1, note="Zikzak çaprazlar" if i == 0 else "")
        g = c.part("plates_"+n, "bağlantı plakaları", HOT); o0, o1 = sorted((s*1400, s*1760))
        for i, (x, z) in enumerate(((-4300, 5850), (0, 5850), (4300, 5850), (-2150, 3100), (2150, 3100))): g.py("plate", ngon(430, 6, x, z), o0, o1, note="Altıgen plaka" if i == 0 else "")
    t = c.part("ties", "üst bağlar", RUST)
    for x in (-4300, 0, 4300): t.box("tie", x-130, x+130, -1500, 1500, 5800, 6000, note="Üst enine bağ" if x < 0 else "")
    r = c.part("rubble", "kayalar", ROCK); rocks(r, ((-3300, -900, 800, 700), (3000, 700, 950, 820)))
    return c

def columns():
    c = Prop("columns", "Bazalt sütun", BIG, "break")
    R, sx, sy = 560, 990, 860; C = {"outer": [], "mid": [], "inner": []}
    H = {(0, 0): 6900, (1, 0): 6100, (-1, 0): 5700, (0, 1): 7600, (1, 1): 5200, (-1, 1): 6500, (0, -1): 4900, (1, -1): 3500, (-1, -1): 4200, (2, 0): 3900, (-2, 0): 3300, (2, 1): 3000, (0, -2): 2500, (1, -2): 1500, (-1, -2): 1900, (2, -1): 2000, (-2, -1): 1400}
    for (i, j), h in H.items(): C["inner" if h > 5500 else "mid" if h > 3000 else "outer"].append((i*sx+(j % 2)*sx/2-250, j*sy, R, 0, h))
    for n, col, t in (("inner", ROCK, "yüksek sütunlar"), ("mid", CRUST, "orta sütunlar"), ("outer", RED, "alçak sütunlar")): hexes(c.part(n, t, col), C[n], "Altıgen sütunlar")
    a = c.part("caps", "kül başlıklar", ASH)
    for i, (x, y, r, _, z) in enumerate(C["inner"]+C["mid"]): a.cone("ash_cap", r-20, z-30, r*.72, z+190, 6, x, y, "Pahlı baş" if i == 0 else "")
    g = c.part("glow", "sütun arasındaki kor", LAVA); g.cone("glow", 2050, 0, 1500, 2700, 6, -100, 0, "Aralardan sızan kor")
    return c

def crane():
    c = Prop("crane", "Maden vinci", BIG, "topple")
    b = c.part("plinth", "taş kaide", ROCK); b.cone("plinth", 2100, 0, 1800, 600, 8, note="Taş kaide")
    m = c.part("mast", "ahşap ayaklar", WOOD, steel=True)
    for i, (x, y) in enumerate(((-1250, -1150), (1250, -1150), (-1250, 1150), (1250, 1150))): strut(m, "leg", (x, y, 550), (x*.32, y*.32, 6400), 300, "Dört eğik ayak" if i == 0 else "")
    for z, k in ((2300, .8), (4300, .55)):
        for y in (-1150, 1150): m.box("tie", -1250*k-150, 1250*k+150, y*k-90, y*k+90, z, z+240, note="Ahşap bağ" if z == 2300 and y < 0 else "")
    h = c.part("cabin", "vinç kulübesi", RUST); h.box("cabin", -800, 800, -800, 800, 6300, 7700, note="Kulübe"); 
    q = c.part("cabin_roof", "kulübe çatısı", HOT); q.py("cabin_roof", [(-1050, 7650), (1050, 7650), (1050, 7800), (0, 8500), (-1050, 7800)], -1000, 1000, note="Üçgen çatı")
    w = c.part("pane", "kulübe camı", "#27405C"); w.box("pane", -450, 450, -840, 840, 6750, 7350, note="Pencere")
    a = c.part("boom", "vinç kolu", HOT); a.py("boom", [(-2300, 6700), (-700, 6500), (5400, 8300), (5400, 8650), (-700, 7250), (-2300, 7250)], -230, 230, note="Yukarı bakan kol")
    t = c.part("ballast", "karşı ağırlık", DARK); t.box("ballast", -3000, -1900, -650, 650, 6200, 7500, note="Taş ağırlık")
    k = c.part("rope", "halat", DARK); k.box("rope", 5050, 5130, -40, 40, 3550, 8400, note="Halat")
    u = c.part("bucket", "maden kovası", STEEL); u.taper("bucket", (4550, 5630, -540, 540), 2000, (4290, 5890, -800, 800), 3100, "Kova"); u.py("bail", [(4350, 3050), (4500, 3050), (5090, 3600), (5680, 3050), (5830, 3050), (5090, 3780)], -70, 70, note="Kova sapı")
    e = c.part("ore", "kor cevher", LAVA); e.cone("ore", 740, 3050, 330, 3420, 6, 5090, 0, "Kovadaki kor cevher")
    c.move("bucket", ["rope", "bucket", "ore"], "swing", (5090, 0, 8400), (0, 1, 0), 9, .35)
    d = c.part("pulley", "makara", RUST); pts = [(r*math.cos(2*math.pi*(i+f)/5), r*math.sin(2*math.pi*(i+f)/5)) for i in range(5) for f, r in ((-.32, 620), (.32, 620), (.5, 260))]
    d.py("pulley", [(5090+x, 8480+z) for x, z in pts], -330, 330, note="Uçtaki makara")
    c.move("pulley", ["pulley"], "spin", (5090, 0, 8480), (0, 1, 0), 60)
    return c

def gas_vent():
    c = Prop("gas_vent", "Gaz bacası", BIG)
    u = rough((1, .88, 1.05, .9, 1.02, .86, 1.04)); V = ((-1500, 500, 1250, 4900), (1150, 700, 1050, 3500), (300, -1350, 900, 2300))
    a = c.part("chimney", "kaya bacalar", ROCK); b = c.part("sulphur", "kükürt halkaları", SULPHUR); k = c.part("throat", "bacanın içi", LAVA); m = c.part("chimney_foot", "baca tabanı", RED)
    for i, (x, y, r, h) in enumerate(V):
        nt = lambda s: s if i == 0 else ""
        tube(m, "foot", u, [(x, y, 0, r*1.35), (x, y, h*.28, r)], nt("Yayvan taban"))
        tube(a, "chimney", u, [(x, y, h*.27, r*.88), (x+80, y, h*.62, r*.72), (x+80, y, h, r*.62)], nt("Kaya baca"))
        tube(b, "sulphur", u, [(x+80, y, h-60, r*.62), (x+80, y, h+260, r*.86)], nt("Kükürt kabuğu")); b.loft("sulphur_band", f"xy({h*.6:g})", scaled(u, r*.84, x+80, y), f"xy({h*.6+190:g})", scaled(u, r*.8, x+80, y))
        k.cone("throat", r*.5, h+200, r*.42, h+320, 6, x+80, y, nt("Kor ağız"))
        n = f"puff_{i+1}"; p = c.part(n, "buhar topağı", PUFF); w = rough((1, .92, 1.04, .9, 1, .95))
        for dx, dz, s in ((0, 900, .75), (r*.45, 1850, .95), (-r*.1, 2900, .6)):
            z = h+dz; tube(p, "puff", w, [(x+80+dx, y, z-r*s*.7, r*s*.55), (x+80+dx, y, z, r*s), (x+80+dx, y, z+r*s*.7, r*s*.5)], nt("Yükselen buhar") if dz == 900 else "")
        c.move(n, [n], "slide", (x+80, y, h), (0, 0, 1), 260+60*i, .3+.08*i)
    r = c.part("crust", "kükürtlü zemin", SULPHUR); r.loft("crust", "xy(0)", scaled(rough((1, .85, 1.05, .9, 1, .88, 1.04, .9)), 3000), "xy(120)", scaled(rough((1, .85, 1.05, .9, 1, .88, 1.04, .9)), 2800), note="Sarı kabuk")
    return c

def obsidian():
    c = Prop("obsidian_rock", "Obsidyen kristal", BIG, "break")
    d = c.part("dark", "koyu kristaller", GEM); l = c.part("light", "parlak kristaller", GEM2); u = rough((1, .92, 1, .9, 1.04, .94)); 
    for i, (x, y, r, h, dx, dy) in enumerate(((0, 300, 900, 6400, 250, 200), (-1500, 200, 720, 4700, -1150, 100), (1450, 100, 760, 5100, 1200, 0), (-650, -1200, 560, 2900, -350, -750), (900, -1300, 520, 2500, 500, -800), (-2500, -500, 460, 2300, -1050, -250), (2500, -300, 480, 2700, 1100, -200))):
        p = d if i in (0, 3, 6, 5) else l; f = .74
        tube(p, "crystal", u, [(x, y, 0, r*.8), (x+dx*f, y+dy*f, h*f, r)], "Eğik altıgen kristal" if i < 2 else ""); (l if p is d else d).loft("tip", f"xy({h*f:g})", scaled(u, r, x+dx*f, y+dy*f), f"xy({h:g})", scaled(u, r*.16, x+dx*1.05, y+dy*1.05), note="Kesik uç" if i < 2 else "")
    g = c.part("glow", "dipteki kor", LAVA); w = rough((1, .85, 1.08, .88, 1.02, .9, 1.05, .84)); g.loft("glow", "xy(0)", scaled(w, 3300, 0, -200), "xy(200)", scaled(w, 2900, 0, -200), note="Kristalin çıktığı kor yarık")
    r = c.part("rubble", "çevre kayaları", CRUST); rocks(r, ((-2700, -2000, 650, 620), (2500, -2100, 750, 700), (0, -2900, 500, 420), (3100, 1200, 600, 700)))
    return c

def lava_rock():
    c = Prop("lava_rock", "Lav kayası", SMALL)
    a = c.part("slabs", "çatlak kabuk", CRUST); b = c.part("slab_red", "kızıl kabuk", RED); R = rough((1, .9, 1.05, .92, 1.03, .9))
    for i, (x, y, r, z) in enumerate(((-850, 100, 900, 1900), (820, 250, 820, 1500), (50, -950, 620, 1000), (150, 1150, 700, 2300))):
        p = b if i == 1 else a; u = R; tube(p, "slab", u, [(x*1.15, y*1.15, 0, r*1.12), (x, y, z*.6, r), (x*.8, y*.8, z, r*.6)], "Lavın ayırdığı kabuk" if i < 2 else "")
    k = c.part("core", "lav çekirdeği", LAVA); k.cone("core", 1500, 0, 1050, 1250, 7, 0, 100, "Aralardan görünen lav"); k.cone("core_top", 1050, 1250, 450, 1650, 7, 0, 100)
    p = c.part("puddle", "sızan lav", HOT); w = rough((1, .8, 1.06, .86, 1.02, .84)); p.loft("puddle", "xy(0)", scaled(w, 1000, 900, -1300), "xy(90)", scaled(w, 880, 900, -1300), note="Sızan lav")
    return c

def ember_rock():
    c = Prop("ember_rock", "Kor kaya", SMALL, "break")
    k = c.part("core", "kor çekirdek", LAVA); n = 7
    for z0, r0, z1, r1 in ((220, 620, 750, 1010), (750, 1010, 1350, 1010), (1350, 1010, 1880, 620)): k.cone("core", r0, z0, r1, z1, n, note="Kor küre" if z0 == 220 else "")
    c.move("ember", ["core"], "pulse", (0, 0, 1050), (0, 0, 1), .07, .9)
    p = c.part("plates", "soğumuş kabuk", CRUST)
    for i in range(5):
        t = 2*math.pi*(i+.25)/5; u = quad(t, .22, .54); C, S = math.cos(t), math.sin(t)
        tube(p, "plate", u, [(760*C, 760*S, 60, 700), (1010*C, 1010*S, 760, 900), (1010*C, 1010*S, 1320, 900), (720*C, 720*S, 1980, 560)], "Küreyi saran kabuk" if i == 0 else "")
    h = c.part("crown", "tepe kabuğu", RED); h.cone("crown", 520, 1840, 300, 2150, 5, note="Tepe kabuğu")
    a = c.part("ash", "dipteki kül", ASH); a.cone("ash", 1450, 0, 1050, 150, 8, note="Kül halkası")
    return c

def burnt_tree():
    c = Prop("burnt_tree", "Yanık ağaç", SMALL, "topple")
    u = rough((1, .85, 1.05, .9, 1.0)); t = c.part("trunk", "kömürleşmiş gövde", CHAR)
    tube(t, "trunk", u, [(0, 0, 0, 720), (60, 0, 700, 430), (-120, 40, 2700, 330), (160, 0, 4700, 210), (520, 0, 6500, 50)], "Bükülen gövde")
    b = c.part("limbs", "dallar", CHAR); w = rough((1, 1, 1, 1))
    for i, P in enumerate((((-120, 0, 2500, 230), (-1500, 100, 3900, 160), (-1750, 100, 5600, 40)), ((60, 0, 3400, 210), (1500, -150, 4500, 140), (2150, -200, 5900, 35)), ((-1000, 60, 3400, 130), (-2300, 0, 3900, 35)), ((100, 0, 4400, 150), (-650, -100, 5500, 110), (-600, -100, 6600, 30)))): tube(b, "limb", w, P, "Yapraksız çatal dal" if i == 0 else "")
    e = c.part("cracks", "gövdedeki kor", LAVA)
    for x, z, h in ((-110, 700, 1100), (80, 2100, 1300)): strut(e, "crack", (x, -330 if z < 1000 else -250, z), (x-80 if z < 1000 else x+60, -230 if z < 1000 else -150, z+h), 200, "Kabuk çatlağı" if z == 700 else "")
    c.move("crack_glow", ["cracks"], "pulse", (0, -250, 1900), (0, 0, 1), .05, 1.1)
    a = c.part("ash", "dipteki kül", ASH); a.cone("ash", 1450, 0, 800, 230, 8, note="Kül yığını")
    s = c.part("embers", "közler", HOT); rocks(s, ((900, -700, 240, 330), (-820, -850, 190, 290)), "Köz")
    return c

def coal_barrel():
    c = Prop("coal_barrel", "Kömür varili", SMALL, "burst")
    b = c.part("drum", "varil", RED, steel=True); b.cyl("drum", 600, 0, 1650, 10, note="Sac varil")
    r = c.part("hoops", "varil çemberleri", STEEL)
    for z in (80, 760, 1500): r.cyl("hoop", 650, z, z+130, 10, note="Çember" if z == 80 else "")
    p = c.part("label", "sarı kuşak", HOT); p.cyl("label", 615, 960, 1330, 10, note="Sarı kuşak")
    k = c.part("coal", "kömür", CHAR); k.cone("coal", 545, 1600, 260, 1980, 7, note="Kömür yığını")
    e = c.part("embers", "yanan kömür", LAVA); 
    for x, y, q, h in ((230, -230, 230, 2010), (-260, -60, 210, 2060), (60, 270, 200, 1980)): e.cone("ember", q, 1620, q*.5, h, 5, x, y, "Yanan parça" if x == 230 else "")
    c.move("ember_glow", ["embers"], "pulse", (0, 0, 1650), (0, 0, 1), .08, 1.3)
    s = c.part("spill", "dökülen kömür", CHAR); rocks(s, ((900, -350, 230, 260), (720, -760, 170, 180), (-840, -420, 200, 210)), "Yere düşen kömür")
    return c

def mine_cart():
    c = Prop("mine_cart", "Maden arabası", SMALL, "break")
    t = c.part("tub", "sac tekne", RUST); t.py("tub", [(-1050, 700), (1050, 700), (1450, 1850), (-1450, 1850)], -780, 780, note="Öne arkaya açılan tekne")
    r = c.part("lip", "tekne ağzı", HOT); r.box("lip", -1540, 1540, -860, 860, 1780, 1930, note="Kalın ağız"); 
    f = c.part("chassis", "şasi", CHAR); f.box("chassis", -1250, 1250, -620, 620, 520, 740, note="Şasi")
    w = c.part("wheels", "tekerler", STEEL)
    for x in (-720, 720): w.py("wheel", ngon(360, 8, x, 480), -800, 800, note="Ray tekerleri" if x < 0 else "")
    o = c.part("ore", "kor cevher", LAVA); u = rough((1, .85, 1.05, .9, 1))
    for i, (x, y, q, h) in enumerate(((-650, 100, 620, 2500), (550, -80, 680, 2650))): tube(o, "ore", u, [(x, y, 1850, q), (x+40, y, h, q*.45)], "Kor cevher" if i == 0 else "")
    g = c.part("gems", "obsidyen parçaları", GEM2)
    for x, y, q, h in ((-60, -420, 260, 2650), (80, 420, 280, 2500)): g.cone("gem", q, 1850, q*.2, h, 5, x, y, "Kristal" if y < 0 else "")
    c.move("cart", ["tub", "lip", "chassis", "wheels", "ore", "gems"], "slide", (0, 0, 0), (1, 0, 0), 420, .18)
    l = c.part("rails", "raylar", STEEL, steel=True)
    for y in (-620, 620): l.box("rail", -2300, 2300, y-60, y+60, 60, 135, note="Ray" if y < 0 else "")
    s = c.part("sleepers", "traversler", WOOD)
    for i in range(4): x = -1800+i*1200; s.box("sleeper", x-170, x+170, -950, 950, 0, 80, note="Travers" if i == 0 else "")
    return c

ALL = [cone, lava_arch, lavafall, basalt_bridge, metal_bridge, columns, crane, gas_vent, obsidian, lava_rock, ember_rock, burnt_tree, coal_barrel, mine_cart]
PLACES = {"cone": (0, 0), "lava_arch": (29000, 0), "lavafall": (-21000, 0), "basalt_bridge": (-23000, -17000), "metal_bridge": (-5500, -17000), "columns": (7000, -17000), "crane": (15000, -17000),
          "gas_vent": (26000, -17000), "obsidian_rock": (35000, -17000), "lava_rock": (-14000, -29000), "ember_rock": (-8000, -29000), "burnt_tree": (-2000, -29000), "coal_barrel": (3000, -29000), "mine_cart": (8500, -29000)}
if __name__ == "__main__": main(ALL, "Volkan çevresi", PLACES)
