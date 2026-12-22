"""Şeker Diyarı çevresi: 1 simge, 2 yol üstü kemer, 5 büyük, 3 orta, 5 küçük model. mm; yola bakan yüz -Y, taban z = 0."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
from carkit import P
PINK, MINT, VANILLA, BLUSH, CHOC = "#FF8CC6", "#8DE0D0", "#FFE3B0", "#FFD6EC", "#7A4A32"
HOT, DOUGH, CREAM, LEMON, LILAC, CHERRY, WAFFLE, WAFFLE2, DARKCHOC, SKYB, LIME, GINGER = "#FF5FA8", "#E9B26C", "#FFF7EA", "#FFD23F", "#B99AF2", "#F2304A", "#EDB868", "#C88843", "#5B3322", "#6FC8FF", "#8EDB5A", "#C9793F"
TAU = 2*math.pi

def zd(p, n, prof, k, cx=0, cy=0, note="", ph=.5):
    """Dik yuvarlak kütle: prof = [(z, yarıçap), ...]."""
    for i, ((a, r), (b, q)) in enumerate(zip(prof, prof[1:])):
        p.loft(n, f"xy({a:g})", ngon(r, k, cx, cy, ph), f"xy({b:g})", ngon(q, k, cx, cy, ph), note=note if i == 0 else "")
def yd(p, n, prof, k, cx, cz, note="", ph=.5):
    """Yola bakan yuvarlak kütle: prof = [(y, yarıçap), ...]."""
    for i, ((a, r), (b, q)) in enumerate(zip(prof, prof[1:])):
        p.loft(n, f"xz({-a:g})", ngon(r, k, cx, cz, ph), f"xz({-b:g})", ngon(q, k, cx, cz, ph), note=note if i == 0 else "")
def ball(p, n, r, z, x=0, y=0, k=8, note=""): zd(p, n, [(z, r*.55), (z+r*.5, r), (z+r*1.15, r*.95), (z+r*1.75, r*.45)], k, x, y, note)
def drop(p, n, r, z, x=0, y=0, k=6, note=""): zd(p, n, [(z, r), (z+r*.8, r*.9), (z+r*1.5, r*.35)], k, x, y, note)
def cut_y(p, n, poly, y0, depth, note=""):
    n = p.nm(n); p.note(note); p.l += [f"  sketch {n}_plan on xz({-y0:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def cut_z(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note); p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def wavy(r, d, k, cx, cz): return [(cx+(r if i % 2 else r-d)*math.cos(TAU*i/k), cz+(r if i % 2 else r-d)*math.sin(TAU*i/k)) for i in range(k)]
def stick(cx, cz, L, w, t):
    C, S = math.cos(t), math.sin(t); return [(cx+u*C-v*S, cz+u*S+v*C) for u, v in ((-L/2, -w/2), (L/2, -w/2), (L/2, w/2), (-L/2, w/2))]
def strut(p, n, a, b, w, d=None, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def drips(p, r, z, lens, w, t, cx=0, cy=0, skip=None, note="Aşağı akan damla"):
    """Kenar boyunca sarkan damlalar; skip(açı) doğruysa atlanır."""
    n = len(lens)
    for i, L in enumerate(lens):
        a = TAU*(i+.5)/n
        if skip and skip(a): continue
        C, S = round(math.cos(a), 3), round(math.sin(a), 3); X, Y = round(cx+r*C, 1), round(cy+r*S, 1)
        q = lambda k: [(X+k*(u*C-v*S), Y+k*(u*S+v*C)) for u, v in ((-t, -w), (t, -w), (t, w), (-t, w))]
        p.loft("drip", f"xy({z-L:g})", q(.6), f"xy({z:g})", q(1), note=note if i == 0 else "")
def ground(p, W=20000): p.inside("ground", "xz", [(-W, 0), (W, 0), (W, 30000), (-W, 30000)], "Zeminin altı kesilir")

def cake():
    c = Prop("cake", "Katlı pasta", HERO)   # simge: çikolata selinde üst katlar devrilir
    b = c.part("plate", "servis tabağı", CREAM); zd(b, "plate", [(0, 8300), (250, 9000), (450, 9000)], 16, note="Geniş tabak")
    A = (0, -2600); half = .34
    def pac(r, cy=0, k=14):
        a0 = -math.pi/2+half; return [A]+[(r*math.cos(a0+(TAU-2*half)*i/k), cy+r*math.sin(a0+(TAU-2*half)*i/k)) for i in range(k+1)]
    skip = lambda a: abs(((a+math.pi/2+math.pi) % TAU)-math.pi) < half+.12
    f1 = c.part("tier_a", "pembe alt kat", PINK); f1.pz("tier", pac(7600), 400, 4300, note="Bir dilimi alınmış alt kat")
    g1 = c.part("glaze_a", "çikolata kaplama", CHOC); g1.pz("glaze", pac(7850), 4300, 4850, note="Akan çikolata"); drips(g1, 7560, 4350, (1300, 2300, 900, 1900, 1400, 2600, 1100, 2000, 1500, 900, 2300, 1200, 1900, 1000), 520, 330, skip=skip)
    def seam(p, z0, z1, d, note=""):
        """Kesik yüzde görünen katman: V biçimli ince dilim."""
        L = 4700; q = 1.12*half; P0 = (0, A[1]-d*2.6); a = (L*math.tan(q)*.98, A[1]-L); i = (a[0]-d*1.1, a[1])
        p.pz("layer", [A, (-a[0], a[1]), (-i[0], i[1]), P0, i, a], z0, z1, note=note)
    s = c.part("sponge", "pandispanya", LEMON); k = c.part("filling", "kremalı ve çilekli katlar", CREAM); h = c.part("jam", "reçel", CHERRY)
    for z in (450, 1850, 3250): seam(s, z, z+900, 330, "Pandispanya katı" if z == 450 else "")
    for z in (1350, 2750): seam(k, z, z+250, 250, "Krema katı" if z == 1350 else ""); seam(h, z+250, z+500, 280, "Reçel katı" if z == 1350 else "")
    f2 = c.part("tier_b", "nane ikinci kat", MINT); f2.cyl("tier", 5400, 4850, 8100, 14, 0, 1500, "İkinci kat")
    g2 = c.part("glaze_b", "krema kaplama", CREAM); g2.cyl("glaze", 5620, 8100, 8550, 14, 0, 1500, "Beyaz krema"); drips(g2, 5380, 8150, (900, 1700, 700, 1500, 1100, 1900, 800, 1400, 1000, 1700, 700, 1300), 480, 300, 0, 1500)
    f3 = c.part("tier_c", "lila üçüncü kat", LILAC); f3.cyl("tier", 3700, 8550, 11300, 12, 0, 1500, "Üçüncü kat")
    g3 = c.part("glaze_c", "pembe kaplama", HOT); g3.cyl("glaze", 3920, 11300, 11700, 12, 0, 1500, "Çilek kreması"); drips(g3, 3700, 11350, (1500, 800, 1200, 700, 1600, 900, 1300, 700, 1100, 800), 400, 280, 0, 1500)
    f4 = c.part("tier_d", "vanilya tepe katı", VANILLA); f4.cyl("tier", 2150, 11700, 13700, 10, 0, 1500, "Tepe katı")
    g4 = c.part("glaze_d", "tepe kreması", CHOC); g4.cyl("glaze", 2350, 13700, 14050, 10, 0, 1500, "Tepe kaplaması"); drips(g4, 2150, 13750, (700, 1200, 600, 1000, 800, 1300, 600, 900), 330, 240, 0, 1500)
    r = c.part("cherries", "kirazlar", CHERRY)
    for i in range(8):
        a = TAU*(i+.5)/8-math.pi/2
        ball(r, "cherry", 620, 4750, 6900*math.cos(a), 500+6500*math.sin(a), 6, "Kat kenarında kiraz" if i == 0 else "")
    t = c.part("top_cherry", "tepe kirazı", CHERRY); ball(t, "cherry", 1150, 13950, 0, 1500, 8, "Dev kiraz"); strut(t, "stem", (0, 1500, 15800), (450, 1500, 17300), 180, note="Sap")
    m = c.part("candles", "mumlar", SKYB); w = c.part("candle_rings", "mum şeritleri", CREAM); l = c.part("flames", "mum alevleri", "#FF9A2E")
    for i in range(6):
        a = TAU*i/6-math.pi/6; x, y = 3050*math.cos(a), 1500+3050*math.sin(a); m.cyl("candle", 210, 11650, 13300, 6, x, y, "Mum" if i == 0 else ""); w.cyl("stripe", 235, 12250, 12550, 6, x, y, "Beyaz şerit" if i == 0 else "")
        zd(l, "flame", [(13350, 100), (13650, 230), (14150, 40)], 6, x, y, "Alev" if i == 0 else "")
    c.move("fall", ["tier_d", "glaze_d", "top_cherry"], "hinge", (0, -650, 11700), (1, 0, 0), 62, trigger="event")
    c.move("flicker", ["flames"], "pulse", (0, 1500, 13400), (0, 0, 1), .12, 3)
    return c

def donutarch():
    c = Prop("donutarch", "Donut kemer", BIG); Z, RI = 2300, 8600   # açıklık yerde 16,3 m, 6,5 m yükseklikte 14,5 m
    d = c.part("dough", "kızarmış hamur", DOUGH); yd(d, "donut", [(-1900, 11700), (-1000, 12500), (1000, 12500), (1900, 11700)], 20, 0, Z, "Yere yarı gömülü dev donut"); cut_y(d, "hole", ngon(RI, 20, 0, Z), -2500, 5000, "Yolun geçtiği delik"); ground(d)
    f = c.part("icing", "çilekli krema", HOT)
    for a, b, n in ((-2200, -1800, "Ön yüzde dalgalı krema"), (1800, 2200, "")): f.py("icing", wavy(12050, 750, 26, 0, Z), a, b, note=n)
    cut_y(f, "hole", ngon(9150, 20, 0, Z), -2500, 5000); ground(f)
    for q, (n, col) in enumerate((("a", LEMON), ("b", CREAM), ("d", SKYB), ("e", LIME))):
        s = c.part("sprinkle_"+n, "renkli serpmeler", col)
        for i in range(q, 17, 4): a = math.pi*(-.02+1.04*(i+.5)/17); r = 10250+(500 if i % 2 else -350); s.py("sprinkle", stick(r*math.cos(a), Z+r*math.sin(a), 1150, 360, a*3+i), -2420, 2420, note="Serpme" if i == q else "")
    g = c.part("cream", "dipteki krema", CREAM)
    for x in (-1, 1): zd(g, "cream", [(0, 2700), (700, 2500), (1300, 1500)], 8, x*10700, 0, "Dipteki krema yığını" if x < 0 else "")
    b = c.part("berries", "çilekler", CHERRY)
    for x, y in ((-10100, -1300), (10500, -1400), (-11300, -900)): drop(b, "berry", 620, 1050, x, y, 6, "Çilek" if x == -10100 else "")
    return c

def wafflearch():
    c = Prop("wafflearch", "Waffle kemeri", BIG)   # açıklık 14,6 m x 7,2 m
    w = c.part("waffle", "waffle gövde", WAFFLE); g = c.part("grid", "waffle dik çizgileri", WAFFLE2); h = c.part("rungs", "waffle yatay çizgileri", WAFFLE2)
    for x0, x1 in ((-10100, -7300), (7300, 10100)):
        w.box("pillar", x0, x1, -700, 700, 0, 7300, note="Waffle ayak" if x0 < 0 else "")
        for x in (x0+10, (x0+x1)/2-180, x1-370): g.box("bar", x, x+360, -920, 920, 600, 7300, note="Dik çizgi" if x == x0+10 else "")
        for z in (1900, 3800, 5700): h.box("rung", x0-120, x1+120, -900, 900, z, z+360, note="Yatay çizgi" if x0 < 0 and z == 1900 else "")
    O = [(-10700, 7200), (10700, 7200), (10700, 8300), (9600, 10000), (7400, 11500), (4000, 12500), (-4000, 12500), (-7400, 11500), (-9600, 10000), (-10700, 8300)]
    w.py("top", O, -800, 800, note="Yarım waffle üst")
    top = lambda x: next(a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0]) for a, b in zip(((0, 12500), (4000, 12500), (7400, 11500), (9600, 10000)), ((4000, 12500), (7400, 11500), (9600, 10000), (10700, 8300))) if a[0] <= x <= b[0])
    for x in (-9000, -6000, -3000, 0, 3000, 6000, 9000): g.box("top_bar", x-190, x+190, -1000, 1000, 7200, top(abs(x)+190)-60, note="Üstün dik çizgisi" if x == -9000 else "")
    for z, W in ((7250, 10650), (9000, 10050), (10700, 8400)): h.box("top_rung", -W, W, -980, 980, z, z+380, note="Üstün yatay çizgisi" if z == 7250 else "")
    s = c.part("syrup", "çikolata sosu", CHOC)
    s.py("syrup", [(-7700,11300),(-7300,9600),(-6300,9500),(-5900,10900),(-4700,10900),(-4300,8500),(-3200,8400),(-2800,10700),(-1300,10800),(-900,9300),(300,9300),(700,10800),(2000,10700),(2400,8000),(3600,8000),(4000,10800),(5400,10800),(5800,9800),(6800,9800),(7300,11250),(7600,11600),(4100,12800),(-4100,12800),(-7600,11650)], -1250, 1250, note="Üstten akan sos")
    i = c.part("scoop_a", "çilekli top", PINK); zd(i, "scoop", [(12500, 2100), (12850, 2350), (13300, 2050), (14400, 1650), (15100, 750)], 10, -1500, 0, "Dondurma topu")
    j = c.part("scoop_b", "naneli top", MINT); zd(j, "scoop", [(12500, 1700), (12800, 1900), (13200, 1650), (14000, 1350), (14600, 600)], 10, 2000, 0, "Dondurma topu")
    b = c.part("berries", "kiraz ve çilekler", CHERRY); ball(b, "cherry", 700, 14850, -1500, 0, 8, "Kiraz")
    for x in (-5600, 5300): drop(b, "berry", 800, 11900, x, 0, 6, "Çilek" if x < 0 else "")
    k = c.part("cream", "krema tabanlar", CREAM)
    for x in (-8700, 8700): zd(k, "cream", [(0, 2500), (600, 2300), (1000, 1500)], 8, x, 0, "Krema taban" if x < 0 else "")
    return c

def fountain():
    c = Prop("fountain", "Çikolata çeşmesi", BIG)   # sel olayında çikolata akışı hızlanır
    b = c.part("bowl", "porselen çanaklar", CREAM); zd(b, "bowl", [(0, 3300), (500, 3700), (1500, 4500), (1900, 4500)], 12, note="Büyük havuz")
    b.cyl("stem", 700, 1500, 8000, 8, note="Orta direk"); zd(b, "dish", [(3500, 900), (4300, 2900), (4550, 2900)], 12, note="Orta tabak"); zd(b, "dish_top", [(6200, 600), (6800, 1750), (7000, 1750)], 10, note="Üst tabak")
    d = c.part("pool", "çikolata havuzu", CHOC); d.cyl("pool", 4150, 1850, 2060, 12, note="Havuzdaki çikolata"); d.cyl("pool_mid", 2700, 4500, 4680, 12); d.cyl("pool_top", 1600, 6950, 7120, 10)
    f = c.part("flow_low", "akan çikolata", "#8A5538")
    drips(f, 2880, 4680, [2720]*8, 640, 210, note="Alt kata akan çikolata"); drips(f, 1740, 7080, [2460]*6, 560, 190, note="Üst kattan akan çikolata")
    zd(f, "crown", [(7050, 900), (7700, 760), (8300, 480), (8600, 180)], 8, note="Fışkıran tepe")
    c.move("choc_flow", ["flow_low"], "flow", (0, 0, 2000), (0, 0, -1), 2.2)
    s = c.part("berries", "çilekler", CHERRY); l = c.part("leaves", "çilek yaprakları", LIME)
    for i in range(7): a = TAU*(i+.3)/7; x, y = 4350*math.cos(a), 4350*math.sin(a); drop(s, "berry", 560, 1850, x, y, 6, "Kenara dizili çilek" if i == 0 else ""); l.cyl("leaf", 330, 2500, 2790, 5, x, y, "Yaprak" if i == 0 else "")
    m = c.part("marsh", "batırılmış marşmelovlar", BLUSH); w = c.part("skewers", "çubuklar", WAFFLE2)
    for x, y in ((-2900, -2600), (3000, -2500)): w.cyl("skewer", 90, 1900, 4400, 6, x, y, "Çubuk" if x < 0 else ""); m.cyl("marsh", 520, 2300, 3200, 8, x, y, "Marşmelov" if x < 0 else ""); m.cyl("marsh", 520, 3300, 4100, 8, x, y)
    return c

def house():
    c = Prop("house", "Kurabiye ev", BIG, "break")
    w = c.part("walls", "zencefilli duvarlar", GINGER); w.py("walls", [(-3000, 0), (3000, 0), (3000, 3600), (0, 7000), (-3000, 3600)], -2600, 2600, note="Kurabiye duvarlar")
    r = c.part("roof", "krema çatı", CREAM); r.py("roof", [(-3900, 3150), (-3450, 2850), (0, 6750), (3450, 2850), (3900, 3150), (0, 7750)], -3100, 3000, note="Kalın krema çatı")
    for i, L in enumerate((900, 500, 1100, 600, 1000, 500)): y = -2600+i*1000; r.box("icicle", 3480, 3800, y, y+420, 3150-L, 3150, mir=True, note="Saçaktan damlayan krema" if i == 0 else "")
    for x in (-2700, -1700, -700, 700, 1700, 2700): z = 7100-abs(x)*1.13; r.taper("front_drip", (x-130, x+130, -3080, -2700), z-900-(300 if abs(x) == 1700 else 0), (x-240, x+240, -3080, -2600), z-100, note="Ön saçak kreması" if x == -2700 else "")
    t = c.part("tiles", "çatı şekerleri", PINK); u = c.part("tiles_b", "çatı şekerleri", MINT); v = c.part("tiles_c", "çatı şekerleri", LEMON)
    for i in range(3):
        for j in range(3): x, z = 850+i*1000, 7750-(850+i*1000)*1.18; q = (t, u, v)[(i+j) % 3]; y = -2100+j*2000; q.loft("candy", f"xy({z-150:g})", ngon(430, 6, x, y), f"xy({z+330:g})", ngon(300, 6, x, y), note="Draje kiremit" if j == 0 and i < 1 else ""); q.loft("candy", f"xy({z-150:g})", ngon(430, 6, -x, y), f"xy({z+330:g})", ngon(300, 6, -x, y))
    d = c.part("door", "çikolata kapı", DARKCHOC); d.py("door", [(-750, 0), (750, 0), (750, 1900), (450, 2450), (-450, 2450), (-750, 1900)], -2780, -2500, note="Çikolata kapı")
    f = c.part("frames", "krema çerçeveler", BLUSH); g = c.part("glow", "ışıklı camlar", "#FFE27A")
    for x in (-1950, 1950): f.box("frame", x-650, x+650, -2720, -2500, 1100, 2500, note="Pencere çerçevesi" if x < 0 else ""); g.box("glass", x-430, x+430, -2790, -2600, 1320, 2280, note="Sıcak ışık" if x < 0 else "")
    f.py("round_frame", ngon(800, 8, 0, 4100), -2720, -2500, note="Yuvarlak tepe penceresi"); g.py("round_glass", ngon(520, 8, 0, 4100), -2790, -2600)
    s = c.part("cane_red", "şeker sütunlar", CHERRY); k = c.part("cane_white", "sütunların beyazı", CREAM)
    for x in (-2950, 2950):
        for i in range(5): (k if i % 2 else s).cyl("column", 290, i*620, (i+1)*620, 6, x, -2750, "Çizgili sütun" if x < 0 and i < 2 else "")
    h = c.part("chimney", "bisküvi baca", WAFFLE2); h.box("chimney", 1500, 2400, 900, 1800, 5000, 7900, note="Baca")
    o = c.part("smoke", "pamuk şeker duman", BLUSH); ball(o, "puff", 700, 7950, 1950, 1350, 7, "Pamuk şeker duman"); ball(o, "puff", 900, 8900, 2300, 1350, 7); c.move("puff", ["smoke"], "pulse", (1950, 1350, 7900), (0, 0, 1), .1, .6)
    return c

def icemount():
    c = Prop("icemount", "Dondurma dağı", BIG)
    def scoop(p, x, y, z, r, k=10, note=""): zd(p, "scoop", [(z, r*.98), (z+r*.13, r*1.07), (z+r*.32, r*.95), (z+r*.85, r*.84), (z+r*1.2, r*.42)], k, x, y, note)
    b = c.part("puddle", "erimiş dondurma", BLUSH); b.pz("puddle", wavy(6600, 1100, 18, 0, 0), 0, 260, note="Eriyen dondurma")
    v = c.part("vanilla", "vanilyalı top", VANILLA); scoop(v, -2700, -500, 200, 3300, note="Vanilya"); m = c.part("mint", "naneli top", MINT); scoop(m, 2700, -300, 200, 3200, note="Nane"); l = c.part("lilac", "böğürtlenli top", LILAC); scoop(l, 0, 2300, 200, 3500, note="Böğürtlen")
    s = c.part("strawberry", "çilekli top", PINK); scoop(s, 0, 200, 3300, 3400, note="Çilek"); t = c.part("choc", "çikolatalı top", CHOC); scoop(t, 100, 300, 6700, 2600, note="Çikolata")
    k = c.part("cream", "karlı tepe", CREAM); zd(k, "snow", [(8700, 2380), (9250, 2050), (10050, 800)], 10, 100, 300, "Tepedeki krema"); drips(k, 2330, 8800, (1300, 600, 1000, 1500, 700, 1200, 800, 1100), 400, 230, 100, 300)
    h = c.part("cherry", "kiraz", CHERRY); ball(h, "cherry", 900, 9950, 100, 300, 8, "Kiraz"); strut(h, "stem", (100, 300, 11400), (700, 300, 12600), 150)
    w = c.part("wafer", "gofretler", WAFFLE); strut(w, "wafer", (2100, 700, 6200), (4200, 900, 11200), 1000, 260, "Saplanmış gofret"); strut(w, "wafer", (-1700, 1200, 7600), (-2900, 1700, 11400), 380, 380, "Rulo gofret")
    g = c.part("sprinkles", "serpmeler", LEMON); q = c.part("sprinkles_b", "serpmeler", SKYB)
    for i, (x, z) in enumerate(((-1900, 4500), (-900, 5400), (300, 4400), (1500, 5300), (2300, 4300))): (q if i % 2 else g).py("sprinkle", stick(x, z, 620, 200, i*1.3), -3400+abs(x)*.42+(z-4300)*.35, -1800, note="Serpme" if i < 2 else "")
    return c

def gumball():
    c = Prop("gumball", "Sakız makinesi", BIG, "burst")
    b = c.part("stand", "kırmızı gövde", CHERRY); zd(b, "foot", [(0, 1300), (300, 1200), (500, 650)], 8, note="Geniş ayak"); b.cyl("post", 420, 450, 1700, 8, note="Direk"); zd(b, "box", [(1650, 800), (1900, 1250), (3000, 1250), (3250, 1050)], 8, note="Mekanizma kutusu")
    g = c.part("globe", "cam küre", "#CFEFF5"); zd(g, "globe", [(3200, 1050), (3700, 1650), (4700, 1850), (5600, 1550), (6100, 900)], 10, note="Cam küre")
    h = c.part("lid", "kapak", HOT); zd(h, "lid", [(6050, 1050), (6300, 1000), (6500, 450)], 8, note="Kapak"); ball(h, "knob", 260, 6450, 0, 0, 6, "Tutamak")
    B = [c.part("gum_"+n, "sakızlar", k) for n, k in (("pink", HOT), ("lemon", LEMON), ("sky", SKYB), ("lime", LIME))]; i = 0
    for z, r, n, o in ((3450, 1370, 6, .5), (4020, 1660, 8, 0), (4600, 1720, 7, .25)):
        for j in range(n): a = TAU*(j+o)/n; ball(B[(i*3+j) % 4], "gum", 360, z, (r-60)*math.cos(a), (r-60)*math.sin(a), 5, "Renkli sakız" if z == 3450 and j < 4 else "")
        i += 1
    p = c.part("plate", "krom plaka", CREAM); p.box("plate", -550, 550, -1330, -1100, 2050, 2950, note="Plaka"); p.box("chute", -350, 350, -1560, -1100, 1750, 2000, note="Hazne ağzı")
    k = c.part("crank", "çevirme kolu", LEMON); k.py("crank_disc", ngon(300, 8, 0, 2520), -1450, -1300, note="Kolun göbeği"); k.box("crank", -420, 420, -1540, -1430, 2440, 2600, note="Çevirme kolu"); c.move("turn", ["crank"], "spin", (0, -1400, 2520), (0, 1, 0), 90)
    return c

def cottontree():
    c = Prop("cottontree", "Pamuk şeker ağacı", BIG, "break")
    t = c.part("trunk", "kâğıt külah gövde", CREAM); s = c.part("stripes", "külah şeritleri", HOT)
    R = lambda z: 330+z*.125
    for i in range(6): z = i*620; (s if i % 2 else t).cone("cone", R(z), z, R(z+620), z+620, 8, note="Yukarı açılan külah gövde" if i < 2 else "")
    P0 = (("fluff_a", PINK, ((0, 0, 3500, 1900), (-1500, -300, 4100, 1300))), ("fluff_b", SKYB, ((1500, 200, 4000, 1450), (-300, 300, 6300, 1200))), ("fluff_c", LILAC, ((-700, 500, 5000, 1550), (900, -300, 5500, 1350))))
    for n, col, L in P0:
        p = c.part(n, "pamuk şeker", col)
        for x, y, z, r in L: ball(p, "fluff", r, z, x, y, 8, "Pamuk şeker topağı" if (x, y) == L[0][:2] else "")
    b = c.part("base_candy", "dipteki drajeler", LEMON)
    for x, y, r in ((-700, -400, 330), (650, -500, 280), (300, 650, 300)): drop(b, "candy", r, 0, x, y, 6, "Draje" if x == -700 else "")
    c.move("sway", ["fluff_a", "fluff_b", "fluff_c"], "swing", (0, 0, 3500), (0, 1, 0), 3, .5); return c

def cupcake():
    c = Prop("cupcake", "Kek", BIG, "break")
    k = 16; Q = lambda r: [(r*(1 if i % 2 else .9)*round(math.cos(TAU*i/k), 3), r*(1 if i % 2 else .9)*round(math.sin(TAU*i/k), 3)) for i in range(k)]
    p = c.part("paper", "kıvrımlı kek kâğıdı", MINT); p.loft("paper", "xy(0)", Q(1150), "xy(1500)", Q(1650), note="Kıvrımlı kâğıt")
    b = c.part("sponge", "çikolatalı kek", CHOC); zd(b, "sponge", [(1300, 1450), (1700, 1750), (2000, 1700)], 12, note="Taşan kek"); b.cyl("crumb", 900, 2000, 2500, 8, note="Kekin içi")
    f = c.part("frosting", "pembe krema", PINK); zd(f, "swirl", [(1950, 1350), (2250, 1620), (2650, 1300)], 10, note="Kat kat krema"); g = c.part("frosting_b", "açık pembe krema", BLUSH); zd(g, "swirl", [(2600, 1050), (2880, 1270), (3250, 950)], 10, 60, 0, "İkinci kat krema", .1)
    h = c.part("frosting_c", "tepe kreması", PINK); zd(h, "swirl", [(3200, 700), (3450, 880), (3950, 300)], 10, 0, 40, "Tepe kreması")
    q = c.part("cherry", "kiraz", CHERRY); ball(q, "cherry", 430, 3800, 0, 0, 8, "Kiraz"); strut(q, "stem", (0, 0, 4500), (250, 0, 5050), 80)
    s = c.part("sprinkles", "serpmeler", LEMON); u = c.part("sprinkles_b", "serpmeler", SKYB)
    for i in range(10): a = TAU*i/10; z, r = ((2440, 1420), (3060, 1070))[i % 2]; x, y = r*math.cos(a), r*math.sin(a); (u if i % 3 == 0 else s).pz("sprinkle", stick(x, y, 420, 130, a*2), z-60, z+130, note="Serpme" if i < 2 else "")
    return c

def jelly():
    c = Prop("jelly", "Jöle", BIG, "burst")
    k = 16; Q = lambda r: [(r*(1 if i % 2 else .86)*round(math.cos(TAU*i/k), 3), r*(1 if i % 2 else .86)*round(math.sin(TAU*i/k), 3)) for i in range(k)]
    p = c.part("plate", "tabak", CREAM); zd(p, "plate", [(0, 1500), (180, 2100), (300, 2100)], 12, note="Tabak")
    a = c.part("jelly_low", "çilekli jöle", HOT); a.loft("jelly", "xy(280)", Q(1700), "xy(1500)", Q(1420), note="Oluklu alt kat")
    b = c.part("jelly_mid", "limonlu jöle", LEMON); b.loft("jelly", "xy(1500)", Q(1330), "xy(2300)", Q(1120), note="Oluklu orta kat")
    d = c.part("jelly_top", "yeşil jöle", LIME); d.loft("jelly", "xy(2300)", Q(1020), "xy(2950)", Q(780), note="Oluklu üst kat")
    f = c.part("cream", "krema", CREAM); zd(f, "cream", [(2900, 640), (3100, 760), (3500, 250)], 8, note="Krema"); q = c.part("cherry", "kiraz", CHERRY); ball(q, "cherry", 300, 3380, 0, 0, 7, "Kiraz")
    c.move("wobble", ["jelly_low", "jelly_mid", "jelly_top", "cream", "cherry"], "pulse", (0, 0, 280), (0, 0, 1), .06, 1.8); return c

def lollipop():
    c = Prop("lollipop", "Lolipop", BIG, "topple"); Z, R = 5000, 1700
    s = c.part("stem", "beyaz çubuk", CREAM); s.cyl("stem", 150, 0, 3700, 6, note="Çubuk"); zd(s, "mound", [(0, 700), (250, 450)], 8, note="Krema taban")
    d = c.part("disc", "pembe şeker", HOT); yd(d, "disc", [(-330, R-200), (-150, R), (150, R), (330, R-200)], 16, 0, Z, "Yuvarlak lolipop")
    w = c.part("swirl", "beyaz kıvrım", CREAM); n = 6
    for i in range(n):
        t = TAU*i/n; e = lambda r, a: (r*math.cos(t+a), Z+r*math.sin(t+a)); w.py("swirl", [e(120, 0), e(620, -.05), e(1080, .28), e(1440, .72), e(1440, 1.18), e(1030, .85), e(600, .62)], -400, 400, note="Dönen kıvrım" if i == 0 else "")
    w.py("eye", ngon(330, 8, 0, Z), -440, 440, note="Orta nokta")
    b = c.part("bow", "fiyonk", LEMON)
    for q in (-1, 1): b.py("bow", [(q*60, 3150), (q*800, 3520), (q*800, 2780)][::q], -230, 40, note="Fiyonk" if q < 0 else "")
    b.box("knot", -170, 170, -290, 170, 2980, 3320, note="Düğüm")
    c.move("twirl", ["disc", "swirl"], "spin", (0, 0, Z), (0, 1, 0), 40); return c

def cane():
    c = Prop("cane", "Şeker bastonu", BIG, "topple"); r = c.part("red", "kırmızı şeritler", CHERRY); w = c.part("white", "beyaz şeritler", CREAM); H, a = 4400, 310
    zc = [0]+[350+i*(H-350)/6 for i in range(7)]; X = -1000
    for i in range(6): (w if i % 2 else r).cyl("band", a, zc[i+1]-(350 if i == 0 else 0), zc[i+2], 8, X, 0, "Çizgili gövde" if i < 2 else "")
    n, C, R = 7, (0, H), 1000
    for i in range(n):
        t0, t1 = math.pi*(1-i*1.12/n), math.pi*(1-(i+1)*1.12/n); e = lambda q, t: (C[0]+q*math.cos(t), C[1]+q*math.sin(t)); p = r if i % 2 == 0 else w
        o = lambda m: [e(R-m, t0), e(R+m, t0), e(R+m, t1), e(R-m, t1)]
        p.py("hook", o(a*.95), -a*.45, a*.45, note="Kıvrık tepe" if i < 2 else ""); p.py("hook", o(a*.5), -a*.93, a*.93)
    b = c.part("bow", "yeşil fiyonk", MINT)
    for q in (-1, 1): b.py("bow", [(X+q*60, 3000), (X+q*900, 3420), (X+q*900, 2580)][::q], -480, -180, note="Fiyonk" if q < 0 else "")
    b.box("knot", X-200, X+200, -560, 340, 2800, 3200, note="Düğüm"); d = c.part("drops", "dipteki drajeler", LEMON)
    for x, y, q in ((-1550, -350, 330), (-450, -300, 290)): drop(d, "drop", q, 0, x, y, 6, "Draje" if x < -999 else "")
    return c

def jar():
    c = Prop("jar", "Şeker kavanozu", BIG, "break")
    g = c.part("glass", "cam kavanoz", "#D4F1F4"); zd(g, "jar", [(0, 1200), (250, 1450), (2500, 1450), (2900, 1050), (3050, 1050)], 10, note="Cam kavanoz")
    l = c.part("lid", "kapak", CHERRY); l.cyl("lid", 1250, 3000, 3450, 10, note="Kapak"); ball(l, "knob", 330, 3400, 0, 0, 6, "Tutamak")
    B = [c.part("candy_"+n, "kavanozdaki şekerler", k) for n, k in (("pink", HOT), ("lemon", LEMON), ("sky", SKYB))]
    for q, (z, n, o) in enumerate(((330, 8, 0), (930, 8, .5), (1530, 8, 0))):
        for j in range(n): a = TAU*(j+o)/n-math.pi/2; ball(B[(j+q*2) % 3], "candy", 390, z, 1230*math.cos(a), 1230*math.sin(a), 5, "Cama dayanmış şeker" if q == 0 and j < 3 else "")
    t = c.part("label", "etiket", CREAM); t.py("label", [(-800, 1000), (800, 1000), (800, 1900), (-800, 1900)], -1640, -1200, note="Etiket")
    h = c.part("heart", "kalp", PINK); h.py("heart", [(0, 1130), (380, 1500), (380, 1680), (220, 1780), (0, 1660), (-220, 1780), (-380, 1680), (-380, 1500)], -1700, -1600, note="Kalp")
    return c

def marsh():
    c = Prop("marsh", "Marşmelov yığını", BIG, "break")
    b = c.part("biscuit", "bisküvi taban", WAFFLE); b.box("biscuit", -1950, 1950, -2150, 1100, 0, 300, note="Kalın bisküvi"); h = c.part("choc", "çikolata katı", CHOC); h.pz("choc", [(-1750,-1950),(1700,-2000),(1800,850),(300,1000),(-1700,900)], 290, 500, note="Erimiş çikolata")
    for n, k, x, y, z in (("white", CREAM, -900, 0, 490), ("pink", BLUSH, 900, 100, 490), ("top", CREAM, 0, 60, 1670), ("mint", MINT, 60, -1250, 490)):
        zd(c.part(n, "marşmelov", k), "marsh", [(z, 720), (z+150, 850), (z+1030, 850), (z+1180, 720)], 8, x, y, "Yumuşak marşmelov")
    t = c.part("toast", "kızarmış tepe", WAFFLE2); zd(t, "toast", [(2560, 880), (2720, 880), (2900, 690)], 8, 0, 60, "Kızarmış üst"); return c

def macarons():
    c = Prop("macarons", "Makaron yığını", BIG, "break"); z = 0; f = c.part("cream", "makaron kreması", CREAM)
    for i, (n, k, x, y, r) in enumerate((("pink", PINK, 0, 0, 1350), ("mint", MINT, 150, -60, 1250), ("lilac", LILAC, -90, 60, 1150), ("lemon", LEMON, 80, 0, 1000))):
        p = c.part(n, "makaron kabuğu", k); h = 760-i*40; q = lambda t: z+h*t
        zd(p, "shell", [(q(0), r*.8), (q(.16), r), (q(.38), r)], 8, x, y, "Alt kabuk"); f.cyl("cream", r*.92, q(.37), q(.6), 8, x, y, "Krema" if i == 0 else ""); zd(p, "shell_top", [(q(.59), r), (q(.8), r*.97), (q(1), r*.66)], 8, x, y, "Üst kabuk"); z += h-10
    b = c.part("berry", "ahududu", CHERRY); ball(b, "berry", 330, z-20, 80, 0, 6, "Ahududu"); return c

def fence():
    c = Prop("fence", "Gofret çit", BIG, "break")
    p = c.part("posts", "gofret kazıklar", WAFFLE); d = c.part("dots", "drajeler", HOT); e = c.part("dots_b", "drajeler", MINT)
    for i in range(6): x = -2750+i*1100; p.py("post", [(x-230, 0), (x+230, 0), (x+230, 1500), (x, 1800), (x-230, 1500)], -130, 130, note="Gofret kazık" if i == 0 else ""); (d if i % 2 else e).py("dot", ngon(150, 6, x, 1330), -210, 210, note="Draje" if i < 2 else "")
    r = c.part("rail_low", "çikolata kiriş", CHOC); r.box("rail", -3000, 3000, -90, 190, 380, 640, note="Alt kiriş"); q = c.part("rail_top", "çikolata kiriş", CHOC); q.box("rail", -3000, 3000, -90, 190, 920, 1160, note="Üst kiriş")
    k = c.part("cream", "krema tepeler", CREAM)
    for i in range(6): x = -2750+i*1100; drop(k, "cream", 210, 1650, x, 0, 6, "Krema tepe" if i == 0 else "")
    return c

ALL = [cake, donutarch, wafflearch, fountain, house, icemount, gumball, cottontree, cupcake, jelly, lollipop, cane, jar, marsh, macarons, fence]
PLACES = {"cake": (0, 24000), "donutarch": (-27000, 24000), "wafflearch": (25000, 24000), "fountain": (-20000, 3000), "house": (18500, 2500), "icemount": (30000, 3000), "gumball": (-11500, 1500), "cottontree": (11500, 2000), "cupcake": (-14000, -9500), "jelly": (-9000, -9500), "lollipop": (-5000, -9000), "cane": (-1000, -9000), "jar": (3000, -9500), "marsh": (7200, -9000), "macarons": (11200, -9500), "fence": (17000, -9000)}
