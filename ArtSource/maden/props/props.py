"""Maden çevresi: 1 simge, 1 yol üstü kemer, 3 büyük, 5 orta, 6 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Açık ocak: kehribar iş makineleri, perçinli çelik, eskimiş ahşap, beton ve kahverengi kaya. Cevher bütün modellerde aynı bakır rengidir.
Kırılan modellerde her kiriş, tahta, boru ve kaya ayrı katıdır; ayrı ayrı dağılır. Yazı ve marka yok; işaretler geometrik."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
MEDIUM = 1200   # §9: orta modeller büyük sınırını paylaşır
AMBER, AMBER2, BLUE, BLUE2 = "#F2A81D", "#C98412", "#3C8DAD", "#2A6680"
R1, R2, R3, R4, ORE, ORE2 = "#54463A", "#6B5A4A", "#8C7A66", "#D9C2A0", "#C4662B", "#9C4A1E"
CONC, CONC2, STEEL, STEEL2, DARK, BLACK, WHITE, RED, LAMP, GLASS = "#B9B2A6", "#8F897F", "#99A0A8", "#6A727C", "#434A54", "#23262C", "#F4F2EA", "#CF2F27", "#FFF1BD", "#24475C"
WOOD, WOOD2, WOOD3 = "#A07447", "#7A5534", "#5B3E27"

# ---------- yardımcılar
def ccw(q): return q if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) > 0 else q[::-1]
def _bar(a, b, w): dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz); u, v = -dz/l*w/2, dx/l*w/2; return ccw([(a[0]+u, a[1]+v), (b[0]+u, b[1]+v), (b[0]-u, b[1]-v), (a[0]-u, a[1]-v)])
def bary(p, n, a, b, w, y0, y1, note=""):
    """XZ düzleminde eğik çubuk; a, b = (x, z), w dik kalınlık."""
    p.py(n, _bar(a, b, w), y0, y1, note=note)
def barx(p, n, a, b, w, x0, x1, note=""):
    """YZ düzleminde eğik çubuk; a, b = (y, z)."""
    p.px(n, _bar(a, b, w), x0, x1, note=note)
def strut(p, n, a, b, w, d=None, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2); p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note=""): p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), note=note)
def ringy(p, n, x, z, r0, r1, k, y0, y1, note=""):
    A, B = ngon(r0, k, x, z), ngon(r1, k, x, z)
    for i in range(k): j = (i+1) % k; p.py(n, ccw([A[i], A[j], B[j], B[i]]), y0, y1, note=note if i == 0 else "")
def rail(p, x0, x1, y, z, n, h=1000, t=70, note="Korkuluk"):
    for k, zz in enumerate((h-t, h*.5)): p.box("rail", x0, x1, y-t/2, y+t/2, z+zz, z+zz+t, note=note if k == 0 else "")
    for i in range(n): x = x0+t/2+(x1-x0-t)*i/(n-1); p.box("rail_post", x-t/2, x+t/2, y-t*.45, y+t*.45, z, z+h-t+5)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
def number(p, text, h, x, z, y0, y1, note="Numara"):
    w, t = h*.56, h*.2; W = len(text)*w+(len(text)-1)*w*.28; S = {"a": (0, w, h-t, h), "g": (0, w, h/2-t/2, h/2+t/2), "d": (0, w, 0, t), "f": (0, t, h/2-t/2, h), "e": (0, t, 0, h/2+t/2), "b": (w-t, w, h/2-t/2, h), "c": (w-t, w, 0, h/2+t/2)}
    for i, ch in enumerate(text):
        o = x+i*w*1.28-W/2; q = [S[s] for s in SEG[ch]]
        if ch == "1": o -= w*.35; q = [(w-t, w, 0, h), (w-2*t, w-t+2, h-1.2*t, h-.2*t)]
        if ch == "7": q = [S["a"], (w-t, w, 0, h)]
        for k, (a, b, c, d) in enumerate(q): p.box("digit", o+a, o+b, y0, y1, z-h/2+c, z-h/2+d, note=note if i+k == 0 else "")
def slash(p, n, x, z, w, h, y0, y1, lean=.5, note=""): p.py(n, ccw([(x, z), (x+w, z), (x+w+h*lean, z+h), (x+h*lean, z+h)]), y0, y1, note=note)
SHAPES = ([(-10,-3),(-5,-9),(7,-8),(10,1),(4,9),(-8,6)], [(-9,-7),(4,-9),(10,-3),(8,7),(-3,9),(-10,3)], [(-10,-5),(1,-9),(9,-7),(10,4),(2,9),(-7,8)])
def crag(p, n, x, y, w, d, levels, s=0, note=""):
    """Katmanlı kaya: levels = [(z, ölçek, dx, dy)]; aynı çokgen ölçeklendiği için yan yüzler düzdür."""
    q = lambda k, dx, dy: [(round(x+dx+a*w/20*k, 2), round(y+dy+b*d/20*k, 2)) for a, b in SHAPES[s % 3]]
    for i, ((z0, k0, a0, b0), (z1, k1, a1, b1)) in enumerate(zip(levels, levels[1:])): p.loft(n, f"xy({z0:g})", q(k0, a0, b0), f"xy({z1:g})", q(k1, a1, b1), note=note if i == 0 else "")
def lump(p, x, y, z, w, s, note=""): crag(p, "lump", x, y, w, w*.85, [(z, .75, 0, 0), (z+w*.3, 1, 0, 0), (z+w*.62, .5, w*.05, w*.04)], s, note)
def heap(p, x, y, r, h, k=8, z=0, note=""):
    """Döküm konisi: dibi geniş, tepesi küt."""
    p.cone("heap_low", r, z, r*.52, z+h*.55, k, x, y, note); p.cone("heap_top", r*.52, z+h*.55, r*.1, z+h, k, x, y)
def crawler(p, q, x0, x1, y0, y1, h, note="Palet"):
    """Paletli yürüyüş takımı: p = koyu zincir, q = açık yan plaka."""
    e = h*.42; p.py("track", ccw([(x0+e,0),(x1-e,0),(x1,h*.45),(x1-e*.8,h),(x0+e*.8,h),(x0,h*.45)]), y0, y1, note=note)
    q.py("track_plate", ccw([(x0+e*1.3,h*.24),(x1-e*1.3,h*.24),(x1-e*.75,h*.5),(x1-e*1.2,h*.78),(x0+e*1.2,h*.78),(x0+e*.75,h*.5)]), y0-70, y1+70, note="Palet yan plakası")

def excavator():
    c = Prop("excavator", "Kepçe tekerli ekskavatör", HERO, "topple")   # simge ve büyük olay: yola devrilir
    t = c.part("tracks", "paletler", BLACK); a = c.part("track_frames", "palet şasisi", AMBER2)
    for y in (-4500, 2700): crawler(t, a, -5600, 5600, y, y+1800, 2100, "Dev palet" if y < 0 else "")
    a.box("undercarriage", -3000, 3000, -2800, 2800, 1100, 2700, note="Alt şasi"); d = c.part("turntable", "döner tabla", STEEL2); d.cyl("turntable", 2700, 2690, 3420, 12, note="Döner tabla")
    k = c.part("deck", "üst şasi", AMBER); k.box("deck", -4300, 5600, -2900, 2900, 3410, 4050, note="Üst şasi")
    h = c.part("house", "makine dairesi", "#E8DCC4"); h.box("machine_house", 700, 5400, -2600, 2600, 4040, 7500, note="Makine dairesi"); r = c.part("house_roof", "makine dairesi çatısı", BLUE2); r.px("house_roof", ccw([(-2850,7480),(2850,7480),(2850,7680),(0,8250),(-2850,7680)]), 500, 5600, note="Kırma çatı")
    v = c.part("house_dark", "ızgara ve kapı", DARK); [v.box("louver", 1200, 3000, -2670, -2580, z, z+260, note="Havalandırma ızgarası" if z < 5000 else "") for z in (4800, 5250, 5700, 6150)]; v.box("house_door", 3700, 4700, -2660, -2580, 4050, 6250, note="Kapı")
    # A çerçeve kule
    m = c.part("mast", "taşıyıcı kule", AMBER, steel=True); T = (200, 18200)
    for y in (-1500, 1240): bary(m, "mast_leg", (-2600, 3900), T, 420, y, y+260, "Kule ayağı" if y < 0 else ""); bary(m, "mast_back", (5000, 7400), T, 340, y, y+260); bary(m, "mast_tie", (-1550, 9200), (2900, 11800), 220, y+20, y+240)
    m.box("mast_head", -250, 650, -1700, 1700, 17800, 18600, note="Kule başı"); [m.box("mast_cross", x-140, x+140, -1300, 1300, z, z+280) for x, z in ((-1150, 11000), (-450, 14600))]
    # kepçe kolu: iki kafes yüz, aralarında bant
    b = c.part("boom", "kepçe kolu", AMBER, steel=True);
    W = (-10550, 5150); X = (-2200, -3500, -4800, -6100, -7400)
    for y in (-1500, 1240):
        bary(b, "boom_low", (-2200, 5500), (W[0], W[1]-150), 360, y, y+260, "Alt kiriş" if y < 0 else ""); bary(b, "boom_up", (-2200, 8700), (W[0], W[1]+250), 320, y, y+260, "Üst kiriş" if y < 0 else "")
        zl = lambda x: 5500+(x+2200)*(500/8350); zu = lambda x: 8700+(x+2200)*(3300/8350)
        for i in range(4): x0, x1 = X[i], X[i+1]; bary(b, "boom_brace", *(((x0, zl(x0)), (x1, zu(x1))) if i % 2 == 0 else ((x0, zu(x0)), (x1, zl(x1)))), 170, y+30, y+230, "Kafes çaprazı" if i == 0 and y < 0 else "")
        b.box("boom_root", -2500, -2000, y, y+260, 4000, 8800)
    [b.box("boom_cross", x-130, x+130, -1260, 1260, zl(x)-60, zl(x)+200, note="Ara kiriş" if x > -3000 else "") for x in (-3500, -6100)]
    e = c.part("belt", "koldaki bant", BLACK); bary(e, "belt", (-1500, 6900), (-6900, 5950), 220, -850, 850, "Toplama bandı"); bary(e, "discharge", (3000, 3000), (10600, 5400), 300, -900, 900, "Boşaltma bandı"); o = c.part("belt_ore", "bant üstü cevher", ORE); [lump(o, x, 0, 6900+(x+1500)*.176+60, 1200, i, "Bantta cevher" if i == 0 else "") for i, x in enumerate((-2600, -4400, -6200))]
    # kazıcı teker
    w = c.part("wheel", "kazıcı teker", STEEL2); ringy(w, "wheel_rim", *W, 2650, 3150, 10, -520, 520, "Teker çemberi")
    for i in range(3): q = math.pi*i/3+.2; bary(w, "wheel_spoke", (W[0]-2800*math.cos(q), W[1]-2800*math.sin(q)), (W[0]+2800*math.cos(q), W[1]+2800*math.sin(q)), 380, -300+i*20, 300-i*20, "Kol" if i == 0 else "")
    coney(w, "wheel_hub", 700, -1700, 700, 1700, *W, 8, "Göbek mili"); u = c.part("buckets", "kepçeler", RED); g = c.part("bucket_lips", "kepçe ağızları", STEEL)
    for i in range(10):
        q = 2*math.pi*i/10; f = lambda R, s: (W[0]+R*math.cos(q)-s*math.sin(q), W[1]+R*math.sin(q)+s*math.cos(q))
        u.py("bucket", ccw([f(3000, -500), f(3000, 560), f(3700, 760), f(4150, 300), f(3850, -500)]), -880, 880, note="Kepçe" if i == 0 else ""); g.py("bucket_lip", ccw([f(3650, 700), f(4150, 260), f(4330, 420), f(3800, 900)]), -930, 930, note="Kesici ağız" if i == 0 else "")
    c.move("bucket_wheel", ["wheel", "buckets", "bucket_lips"], "spin", (W[0], 0, W[1]), (0, 1, 0), 26)
    # karşı ağırlık kolu ve gergiler
    n = c.part("counter_boom", "karşı ağırlık kolu", AMBER, steel=True)
    for y in (-1500, 1240):
        bary(n, "counter_low", (5000, 7000), (12600, 8300), 320, y, y+260, "Karşı kol" if y < 0 else ""); bary(n, "counter_up", (5000, 9300), (12600, 9900), 280, y, y+260)
        [bary(n, "counter_brace", p0, p1, 170, y+30, y+230) for p0, p1 in (((5200, 9200), (7600, 7600)), ((7600, 7600), (10000, 9600)))]
    B = c.part("ballast", "karşı ağırlık", R1); B.box("ballast", 10200, 14300, -2300, 2300, 7300, 11000, note="Karşı ağırlık bloğu"); s = c.part("stripes", "ikaz şeritleri", WHITE); [slash(s, "stripe", x, 7650, 480, 1150, -2370, -2290, .5, "Eğik ikaz şeridi" if x < 11000 else "") for x in (10400, 11350, 12300, 13200)]
    y = c.part("stays", "gergi halatları", DARK, steel=True)
    for Y in (-1440, 1330): bary(y, "stay_front", (0, 18200), (-8800, 6250), 110, Y, Y+110, "Ön gergi" if Y < 0 else ""); bary(y, "stay_mid", (0, 17900), (-5000, 7650), 110, Y, Y+110); bary(y, "stay_back", (400, 18200), (12400, 10900), 110, Y, Y+110, "Arka gergi" if Y < 0 else "")
    C = c.part("cab", "operatör kabini", AMBER); C.box("cab_floor", -5700, -3300, -3700, -1450, 5300, 5700, note="Kabin tabanı"); C.box("cab_roof", -5850, -3200, -3800, -1450, 7500, 7760, note="Kabin çatısı"); G = c.part("cab_glass", "kabin camı", GLASS); G.py("cab_glass", ccw([(-5500,5680),(-3400,5680),(-3400,7520),(-5800,7520)]), -3600, -1500, note="Yola bakan kabin camı"); C.box("cab_post", -4560, -4400, -3680, -3500, 5690, 7510, note="Kabin dikmesi"); C.box("cab_post", -3480, -3320, -3680, -3500, 5690, 7510)
    R = c.part("deck_rail", "güverte korkuluğu", BLUE, steel=True); rail(R, -2900, 600, -2830, 4040, 3); rail(R, 700, 5500, 2830, 4040, 3); L = c.part("ladder", "merdiven", BLUE, steel=True); [L.box("ladder_side", x, x+90, -3120, -3020, 300, 4900, note="Merdiven" if x < -1500 else "") for x in (-1700, -1000)]; [L.box("rung", -1650, -960, -3100, -3040, z, z+80) for z in (900, 1700, 2500, 3300)]
    H = c.part("spoil", "döküm yığını", ORE2); heap(H, 11700, 0, 2900, 3500, 7, 0, "Boşaltma altındaki yığın"); S = c.part("support", "bant ayağı", AMBER2, steel=True); S.box("belt_leg", 7800, 8100, -800, 800, 0, 4450, note="Bant ayağı")
    N = c.part("mark", "makine numarası", BLACK); number(N, "07", 900, 2100, 6950, -2680, -2590)
    z = c.part("beacon", "ikaz ışığı", "#FF3B2A"); z.box("beacon", -50, 450, -250, 250, 18580, 19080, note="Kule ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (200, 0, 18830), (0, 0, 1), .22, 1.1); return c

def conveyor():
    c = Prop("conveyor", "Konveyör kemeri", BIG, "break")   # iç açıklık 15,6 m; en alçak yerde 7,2 m yüksek
    S = .085; F = lambda x: 7500+(x+11600)*S
    def sl(p, n, x0, x1, dz0, dz1, y0, y1, note=""): p.py(n, [(x0,F(x0)+dz0),(x1,F(x1)+dz0),(x1,F(x1)+dz1),(x0,F(x0)+dz1)], y0, y1, note=note)
    f = c.part("footing", "beton ayaklar", CONC); [f.box("footing", *sorted((s*7800, s*10600)), y-900, y+900, 0, 700, note="Beton ayak" if s < 0 and y < 0 else "") for s in (-1, 1) for y in (-1700, 1700)]
    l = c.part("legs", "çelik ayaklar", AMBER, steel=True); x = c.part("braces", "çaprazlar", AMBER2, steel=True)
    for s in (-1, 1):
        for y in (-1600, 1600):
            for x0, x1 in ((8150, 8500), (10250, 9900)): bary(l, "leg", (s*x0, 650), (s*x1, F(s*x1)-300), 330, y-150, y+150, "Kafes ayak" if s < 0 and y < 0 and x0 < 9000 else "")
            bary(x, "leg_brace", (s*8200, 1100), (s*10050, 4000), 170, y-90, y+90, "Ayak çaprazı" if s < 0 and y < 0 else ""); bary(x, "leg_brace", (s*10050, 4000), (s*8450, 6900), 170, y-90, y+90)
        x.box("leg_tie", *sorted((s*8330, s*8600)), -1500, 1500, 3850, 4100, note="Ayak bağı" if s < 0 else "")
    for S0, x0, x1 in (("a", -11600, -4050), ("b", -4000, 3950), ("c", 4000, 11800)): q = c.part("floor_"+S0, "galeri tabanı", R2 if S0 != "b" else "#77654F", steel=True); sl(q, "floor", x0, x1, -420, 0, -1750, 1750, "Galeri tabanı")
    h = c.part("hazard", "ikaz şeridi", AMBER); [sl(h, "hazard", X, X+750, -360, -60, -1830, -1740, "Alın kirişinde ikaz bloğu" if X < -7000 else "") for X in range(-7500, 7000, 1500)]
    p = c.part("frame_posts", "galeri dikmeleri", STEEL2, steel=True)
    for y in (-1700, 1560): [p.box("gallery_post", X-80, X+80, y, y+140, F(X)-20, F(X)+2650, note="Galeri dikmesi" if y < 0 and X < -11000 else "") for X in (-11400, -7600, -3800, 0, 3800, 7600, 11500)]
    b = c.part("belt", "bant", BLACK); sl(b, "belt", -11700, 13200, 380, 560, -1050, 1050, "Taşıyıcı bant"); o = c.part("ore", "banttaki cevher", ORE); [lump(o, X, 0, F(X)+520, 1500, i, "Banttaki cevher" if i == 0 else "") for i, X in enumerate((-9600, -6200, -1900, 1900, 5700, 9500))]
    w = c.part("cladding", "sac kaplama", BLUE); [sl(w, "cladding", X, X+3500, 1250 if i % 2 else 60, 2600, -1800, -1690, "Oluklu sac kaplama" if i == 0 else "") for i, X in enumerate((-11450, 3950))]; sl(w, "cladding_low", -7500, 3850, 60, 620, -1800, -1690, "Alçak yan sac"); sl(w, "cladding_back", -11500, 11600, 60, 1100, 1690, 1800, "Arka sac")
    r = c.part("roof", "galeri çatısı", "#E8DCC4"); [sl(r, "roof", x0, x1, 2600, 2820, -2050, 2050, "Galeri çatısı" if x0 < -9000 else "") for x0, x1 in ((-11900, -3850), (-3790, 3790), (3850, 12000))]
    # aktarma kulesi (sol) ve baş tambur (sağ)
    t = c.part("tower", "aktarma kulesi", R3); t.box("tower", -14700, -11700, -2600, 2600, 0, 10900, note="Sac kaplı aktarma kulesi"); u = c.part("tower_roof", "kule çatısı", BLUE2); u.px("tower_roof", ccw([(-2950,10880),(2950,10880),(2950,11150),(-2950,12100)]), -14950, -11400, note="Tek eğimli çatı"); k = c.part("tower_dark", "kapı ve pencere", GLASS); k.box("tower_window", -14100, -12300, -2670, -2580, 8300, 9600, note="Kule penceresi"); k.box("tower_door", -13900, -12500, -2670, -2580, 0, 2600, note="Kapı")
    v = c.part("tower_band", "kule kuşağı", AMBER); [slash(v, "tower_slash", X, 5000, 450, 1000, -2680, -2590, .6, "Kule şeritleri" if X < -14000 else "") for X in (-14500, -13550, -12600)]
    d = c.part("drum", "baş tambur", RED); coney(d, "drum", 620, -1200, 620, 1200, 13200, F(13200)+100, 8, "Dönen baş tambur"); [d.box("drum_bar", 12700, 13700, y-30, y+30, F(13200)+30, F(13200)+170) for y in (-1230, 1230)]; c.move("head_drum", ["drum"], "spin", (13200, 0, F(13200)+100), (0, 1, 0), 140)
    m = c.part("drum_arm", "tambur kolu", STEEL2, steel=True); [bary(m, "drum_arm", (11300, F(11300)-150), (13300, F(13300)+60), 260, y, y+120, "Tambur kolu" if y < 0 else "") for y in (-1420, 1300)]; g = c.part("pile", "döküm yığını", ORE2); heap(g, 12700, 0, 2250, 3900, 8, 0, "Bandın altındaki cevher yığını")
    return c

def crusher():
    c = Prop("crusher", "Cevher kırıcı", BIG, "break")
    e = c.part("ramp", "kaya rampa", R3); e.px("ramp", ccw([(2600,0),(8200,0),(7000,8300),(2600,8300)]), -5600, 5600, note="Kamyonun yanaştığı dolgu"); q = c.part("ramp_rock", "rampa kayaları", R2); [crag(q, "ramp_rock", x, 4300, 3400, 3600, [(0,1,0,0),(h*.7,.9,0,150),(h,.5,0,300)], i, "Dolgu eteği" if i == 0 else "") for i, (x, h) in enumerate(((-6100, 6200), (6200, 5200)))]
    w = c.part("piers", "beton ayaklar", CONC); [w.box("pier", *sorted((s*3200, s*5000)), -2600, 2700, 0, 5200, note="Beton ayak" if s < 0 else "") for s in (-1, 1)]; b = c.part("beam", "beton kiriş", CONC2); b.box("beam", -5300, 5300, -2900, 2900, 5190, 6000, note="Taşıyıcı kiriş")
    j = c.part("jaw", "kırıcı gövdesi", AMBER); j.py("jaw", ccw([(-1900,1700),(1500,1700),(2400,3300),(2100,5250),(-2100,5250),(-2500,3000)]), -1700, 1700, note="Çeneli kırıcı gövdesi"); [j.box("jaw_rib", x, x+240, -1900, 1900, 1900, 5200, note="Gövde kaburgası" if x < -1000 else "") for x in (-1650, 1300)]; j.box("jaw_foot", -2300, 2100, -1500, 1500, 0, 900, note="Makine kaidesi"); [j.box("jaw_leg", x, x+500, -1300, 1300, 880, 1750) for x in (-1900, 1100)]
    f = c.part("flywheel", "volan", RED); ringy(f, "flywheel", -300, 3600, 900, 1250, 10, -2300, -1960, "Volan"); [bary(f, "fly_spoke", (-300-1000*math.cos(a), 3600-1000*math.sin(a)), (-300+1000*math.cos(a), 3600+1000*math.sin(a)), 240, -2240+i*20, -2040-i*20, "Volan kolu" if i == 0 else "") for i, a in enumerate((.3, 1.35, 2.4))]; coney(f, "fly_hub", 280, -2420, 280, -1690, -300, 3600, 6, "Volan göbeği"); c.move("flywheel", ["flywheel"], "spin", (-300, -2100, 3600), (0, 1, 0), 220)
    h = c.part("hopper", "besleme hunisi", R2); 
    for n, lo, hi in (("hopper_front", (-2300,2300,-2300,-2100), (-5000,5000,-3500,-3300)), ("hopper_back", (-2300,2300,2100,2300), (-5000,5000,2900,3100))): h.taper(n, lo, 5990, hi, 9200, "Huninin geniş yüzü" if "front" in n else "")
    for s in (-1, 1): h.loft("hopper_side", "xy(5990)", box2(*sorted((s*2100, s*2300)), -2250, 2250), "xy(9200)", box2(*sorted((s*4800, s*5000)), -3450, 3050), note="Huninin yan yüzü" if s < 0 else "")
    l = c.part("hopper_lip", "huni ağzı", AMBER); l.box("lip_front", -5250, 5250, -3750, -3250, 9190, 9600, note="Sarı huni ağzı"); [l.box("lip_side", *sorted((s*4750, s*5250)), -3260, 3400, 9190, 9590) for s in (-1, 1)]; k = c.part("ribs", "huni kaburgaları", DARK, steel=True)
    for x0, x1 in ((-1900, -4100), (-650, -1450), (650, 1450), (1900, 4100)): k.loft("hopper_rib", "xy(5995)", box2(x0-90, x0+90, -2480, -2290), "xy(9195)", box2(x1-90, x1+90, -3680, -3490), note="Kaburga" if x0 < -1000 else "")
    o = c.part("ore", "hunideki cevher", ORE); crag(o, "ore", 0, -200, 8800, 5600, [(8300,.86,0,0),(9500,.98,0,0),(10100,.55,200,0),(10500,.2,300,0)], 0, "Hunideki cevher"); r = c.part("rocks", "iri taşlar", ORE2); [lump(r, x, y, z, 1700, i, "İri cevher" if i == 0 else "") for i, (x, y, z) in enumerate(((-2300, -1500, 9500), (2500, -900, 9500), (300, -2100, 9450)))]
    d = c.part("conveyor", "çıkış bandı", DARK); bary(d, "out_belt", (1200, 900), (10800, 4300), 420, -900, 900, "Çıkış bandı"); s = c.part("conveyor_rails", "bant yan kirişi", AMBER, steel=True); [bary(s, "belt_rail", (1500, 1200), (10900, 4530), 260, y, y+130, "Bant kirişi" if y < 0 else "") for y in (-1030, 900)]; [bary(s, "belt_leg", (7600, 0), (8100, 3200), 260, y, y+200) for y in (-900, 700)]
    p = c.part("pile", "kırılmış cevher", ORE); heap(p, 12000, 0, 2700, 3200, 8, 0, "Kırılmış cevher yığını"); g = c.part("cabin", "kumanda kabini", "#E8DCC4"); g.box("cabin", -8200, -5350, -2700, 200, 5200, 7900, note="Kumanda kabini"); [g.box("cabin_leg", x, x+260, -2500, -2240, 0, 5210) for x in (-8000, -5900)]; [g.box("cabin_leg", x, x+260, -300, -40, 0, 5210) for x in (-8000, -5900)]
    u = c.part("cabin_glass", "kabin camı", GLASS); u.box("cabin_glass", -7900, -5650, -2770, -2680, 6300, 7500, note="Kabin camı"); v = c.part("cabin_roof", "kabin çatısı", BLUE); v.px("cabin_roof", ccw([(-3050,7880),(450,7880),(450,8080),(-3050,8380)]), -8450, -5250, note="Kabin çatısı"); t = c.part("marks", "ikaz şeritleri", AMBER); [slash(t, "pier_stripe", x, 500, 420, 900, -2680, -2590, .5, "Ayak ikaz şeridi" if x < -4000 else "") for x in (-4950, -4150, 3300, 4100)]; return c

def screener():
    c = Prop("screener", "Eleme tesisi", BIG, "break")
    f = c.part("footing", "beton kaide", CONC); [f.box("footing", x-600, x+600, y-600, y+600, 0, 500, note="Beton kaide" if x < 0 and y < 0 else "") for x in (-3200, 3200) for y in (-2200, 2200)]
    m = c.part("columns", "çelik kolonlar", STEEL2, steel=True); [m.box("column", x-170, x+170, y-170, y+170, 480, 9200, note="Kolon" if x < 0 and y < 0 else "") for x in (-3200, 3200) for y in (-2200, 2200)]
    k = c.part("beams", "kat kirişleri", STEEL, steel=True)
    for z in (3300, 6600): [k.box("beam_x", -3500, 3500, y-130, y+130, z, z+300, note="Kat kirişi" if y < 0 and z < 4000 else "") for y in (-2200, 2200)]; [k.box("beam_y", x-130, x+130, -2060, 2060, z, z+300) for x in (-3200, 3200)]
    b = c.part("braces", "çaprazlar", STEEL, steel=True); [bary(b, "brace", (-3100, z0), (3100, z1), 170, y, y+130, "Çapraz" if y < 0 and z0 < 2000 else "") for y in (2130,) for z0, z1 in ((700, 3200), (6500, 3700))]; [barx(b, "side_brace", (-2100, 700), (2100, 3200), 170, x-60, x+60) for x in (-3200, 3200)]
    # iki kat eğik titreşimli elek
    s = c.part("screens", "elek kasaları", AMBER); d = c.part("mesh", "elek telleri", BLACK)
    for i, (a, z) in enumerate((((-3700, 8300), (3700, 7000)), ((3700, 5000), (-3700, 3900)))):
        for y in (-1850, 1700): bary(s, "screen_side", a, z, 900, y, y+150, "Elek kasası" if i == 0 and y < 0 else "")
        bary(d, "screen_mesh", (a[0], a[1]+60), (z[0], z[1]+60), 160, -1720, 1720, "Elek teli"); [bary(s, "screen_rib", (a[0]+(z[0]-a[0])*t, a[1]+(z[1]-a[1])*t-330), (a[0]+(z[0]-a[0])*t, a[1]+(z[1]-a[1])*t+330), 180, -1960, -1840, "Kasa kaburgası" if i == 0 and t < .3 else "") for t in (.2, .5, .8)]
    o = c.part("ore", "elekteki cevher", ORE); [lump(o, x, y, z, 1000, i, "Elekteki cevher" if i == 0 else "") for i, (x, y, z) in enumerate(((-2400, -500, 8150), (-500, 500, 7800), (1500, -300, 7450)))]
    c.move("screen_shake", ["screens", "mesh", "ore"], "slide", (0, 0, 6500), (1, 0, .35), 45, 7)
    h = c.part("feed", "besleme kutusu", BLUE); h.taper("feed_box", (-4300,-1900,-1300,1300), 8950, (-4900,-1500,-1900,1900), 10900, "Besleme kutusu"); [h.box("feed_leg", x, x+180, y, y+180, 6800, 9000) for x in (-4100, -2300) for y in (-1500, 1320)]
    p = c.part("feed_belt", "besleme bandı", DARK); barx(p, "feed_belt", (8200, 900), (600, 11700), 380, -4000, -2400, "Arkadan çıkan besleme bandı"); q = c.part("feed_rails", "bant kirişi", AMBER2, steel=True); [barx(q, "feed_rail", (8300, 1200), (700, 12000), 240, x, x+130, "Bant kirişi" if x < -4000 else "") for x in (-4130, -2400)]; q.box("feed_support", -3900, -2500, 5000, 5250, 0, 5300, note="Bant ayağı")
    r = c.part("roof", "çatı", "#E8DCC4"); r.py("roof", ccw([(-1300,9500),(3900,9500),(3900,9700),(-1300,10500)]), -2700, 2700, note="Tek eğimli sac çatı"); [r.box("roof_post", -1100, -960, y-70, y+70, 6890, 9700) for y in (-2200, 2200)]
    t = c.part("chutes", "oluklar", BLUE2); bary(t, "chute_right", (3500, 6500), (6300, 4600), 300, -900, 900, "Sağ oluk"); bary(t, "chute_left", (-3500, 3500), (-6100, 3000), 300, -900, 900, "Sol oluk"); barx(t, "chute_front", (-1600, 3400), (-3900, 2300), 280, -700, 900, "Ön oluk")
    for S, col, x, y, R, H in (("coarse", R3, 7100, 0, 3000, 3900), ("fine", R4, -6900, 0, 2700, 2700), ("ore", ORE2, 100, -4900, 2300, 2000)): heap(c.part("pile_"+S, "elenmiş yığın", col), x, y, R, H, 8, 0, "Elenmiş malzeme konisi")
    y = c.part("deck_rail", "korkuluk", AMBER, steel=True); rail(y, -1800, 3400, -2330, 6890, 3); w = c.part("deck", "yürüme yolu", DARK); w.box("walkway", -3500, 3500, -2900, -2080, 6590, 6700, note="Yürüme yolu"); return c

def drillrig():
    c = Prop("drillrig", "Sondaj kulesi", BIG, "topple")
    t = c.part("tracks", "paletler", BLACK); a = c.part("track_frames", "palet şasisi", AMBER2); [crawler(t, a, -2600, 5200, y, y+950, 1300, "Palet" if y < 0 else "") for y in (-2300, 1350)]
    k = c.part("deck", "ana şasi", AMBER); k.box("deck", -3000, 5600, -1900, 1900, 1290, 1850, note="Ana şasi"); k.box("jack_beam", -3300, -2700, -2700, 2700, 1400, 1750, note="Denge kolu"); j = c.part("jacks", "denge ayakları", STEEL, steel=True)
    for x, y in ((-3000, -2500), (-3000, 2500), (5300, -1600), (5300, 1600)): j.box("jack", x-140, x+140, y-140, y+140, 150, 1800, note="Denge ayağı" if x < 0 and y < 0 else ""); j.box("jack_pad", x-420, x+420, y-420, y+420, 0, 170)
    h = c.part("engine", "motor dairesi", BLUE); h.box("engine_house", 700, 5500, -1700, 1700, 1840, 4200, note="Motor dairesi"); v = c.part("engine_dark", "ızgaralar", DARK); [v.box("grille", x, x+1700, -1770, -1690, 2300, 3700, note="Motor ızgarası" if x < 1200 else "") for x in (1050, 3150)]; v.box("exhaust", 4300, 4560, 600, 860, 4190, 5600, note="Egzoz bacası"); v.box("engine_top", 600, 5600, -1800, 1800, 4190, 4330, note="Koyu üst kapak")
    q = c.part("cab", "kumanda kabini", "#E8DCC4"); q.box("cab_low", -2300, -300, -2100, -500, 1840, 2700, note="Kabin altı"); q.box("cab_roof", -2500, -150, -2250, -400, 4050, 4250, note="Kabin çatısı"); g = c.part("cab_glass", "kabin camı", GLASS); g.box("cab_glass", -2250, -350, -2050, -550, 2690, 4060, note="Kabin camı")
    # kafes kule
    X, Y, W = -3700, 0, 760; Z = (1000, 5100, 9200, 13300, 17500); m = c.part("mast", "kafes kule", RED, steel=True)
    for i in range(4):
        p = c.part("mast_%d" % i, "kafes kule dilimi", RED if i % 2 == 0 else WHITE, steel=True) if i else m; z0, z1 = Z[i], Z[i+1]
        for x in (-W, W):
            for y in (-W, W): p.box("mast_leg", X+x-95, X+x+95, y-95, y+95, z0, z1, note="Kule dikmesi" if x < 0 and y < 0 else "")
        for y in (-W, W-90): bary(p, "mast_brace", (X-W, z0+100) if i % 2 else (X+W, z0+100), (X+W, z1-250) if i % 2 else (X-W, z1-250), 130, y, y+90, "Kule çaprazı" if y < 0 else "")
        p.box("mast_ring", X-W, X+W, -W, 90-W, z1-170, z1-20, note="Kuşak")
        for x in (-W, W-90): barx(p, "mast_side", (-W, z0+100), (W, z1-250), 130, X+x, X+x+90)
    n = c.part("crown", "kule başı", AMBER); n.box("crown", X-1050, X+1050, -1050, 1050, 17490, 17900, note="Kule başı"); coney(n, "sheave", 520, -160, 520, 160, X+500, 18250, 8, "Halat makarası"); s = c.part("stay", "kule payandası", AMBER2, steel=True); [bary(s, "mast_stay", (900, 4300), (X+W+60, 11000), 230, y, y+170, "Kule payandası" if y < 0 else "") for y in (-850, 680)]
    r = c.part("drill", "döner başlık ve sondaj borusu", STEEL2); r.box("rod", X-150, X+150, -150, 150, 60, 14800, note="Sondaj borusu"); r.box("rotary", X-560, X+560, -300, 300, 8800, 10000, note="Döner başlık"); r.box("rotary_cap", X-300, X+300, -560, 560, 9100, 9700); c.move("drill_string", ["drill"], "spin", (X, 0, 7000), (0, 0, 1), 200)
    o = c.part("cuttings", "sondaj kırıntısı", ORE2); o.cone("cuttings", 1300, 0, 350, 650, 6, X-600, -1900, "Sondaj kırıntısı"); i0 = c.part("rack", "boru rafı", WOOD2); [i0.box("rack_sleeper", x, x+240, -4300, -2800, 0, 260, note="Ahşap takoz" if x < 1000 else "") for x in (400, 4200)]; u = c.part("rods", "yedek borular", STEEL)
    for i, (y, z) in enumerate(((-3825, 410), (-3475, 410), (-3650, 700))): u.px("spare_rod", ngon(170, 6, y, z), 0, 5000, note="Yedek sondaj borusu" if i == 0 else "")
    l = c.part("beacon", "tepe lambası", "#FF3B2A"); l.box("beacon", X-700, X-350, -170, 170, 17890, 18300, note="Tepe lambası"); c.move("beacon", ["beacon"], "pulse", (X-525, 0, 18100), (0, 0, 1), .22, 1.1); return c

def haultruck():
    c = Prop("haultruck", "Dev damperli kamyon", MEDIUM, "solid")
    t = c.part("tires", "dev lastikler", BLACK); r = c.part("rims", "jantlar", STEEL); X = (-2900, 2300)
    for x in X:
        for s in (-1, 1): y0 = 1300 if s > 0 else -2500; coney(t, "tire", 1380, y0+40, 1380, y0+1160, x, 1380, 10, "Dev lastik" if x < 0 and s < 0 else ""); coney(r, "rim", 720, y0-60, 720, y0+1260, x, 1380, 8, "Jant" if x < 0 and s < 0 else "")
    f = c.part("chassis", "şasi", DARK); f.box("chassis", -4300, 3700, -1100, 1100, 1200, 2300, note="Şasi"); f.box("axle", 1900, 2700, -1350, 1350, 1100, 1700); f.box("axle", -3300, -2500, -1350, 1350, 1100, 1700)
    a = c.part("front", "burun ve çamurluk", AMBER); a.box("nose", -4900, -2000, -1500, 1500, 2100, 3700, note="Motor kaputu"); a.box("deck", -4900, -1700, -2600, 2600, 3690, 3900, note="Ön platform"); a.box("bumper", -5200, -4500, -2500, 2500, 1000, 1700, note="Ön tampon")
    g = c.part("dark", "ızgara ve basamak", BLACK); g.box("grille", -4990, -4880, -1250, 1250, 2200, 3500, note="Radyatör ızgarası"); [g.box("step", -4950, -4300, -2620, -2300, z, z+110, note="Basamak" if z < 2000 else "") for z in (1950, 2450, 2950, 3400)]
    q = c.part("cab", "kabin", "#E8DCC4"); q.box("cab", -4300, -2100, -2350, -500, 3890, 4250, note="Kabin altı"); q.box("cab_roof", -4400, -2000, -2450, -400, 5200, 5370); w = c.part("cab_glass", "kabin camı", GLASS); w.box("cab_glass", -4250, -2150, -2300, -550, 4240, 5210, note="Kabin camı")
    b = c.part("bed", "damper", AMBER); b.py("bed", ccw([(-1500,2900),(3000,2350),(4900,3600),(4700,5350),(-1800,5600)]), -2500, 2500, note="Damper kasası"); b.py("canopy", ccw([(-5000,5650),(-5000,5900),(-1500,5900),(-1500,5500),(-1900,5450)]), -2500, 2500, note="Kabini örten siper")
    k = c.part("bed_ribs", "damper kaburgaları", AMBER2)
    for i, (x0, x1) in enumerate(((-900, -1100), (500, 400), (1900, 1900), (3300, 3400))): bary(k, "bed_rib", (x0, 2850-(x0+1500)*.12+(0 if x0 < 3000 else 350)), (x1, 5450-(x1+1800)*.03), 260, -2640, 2640, "Kaburga" if i == 0 else "")
    o = c.part("ore", "cevher yükü", ORE); crag(o, "ore_load", 1500, 0, 5900, 4500, [(5250,1,0,0),(5900,.78,0,0),(6500,.35,200,0)], 1, "Cevher yükü"); d = c.part("load_rocks", "iri taşlar", ORE2); lump(d, 100, -1100, 5650, 1300, 0, "İri taş"); lump(d, 2700, -900, 5600, 1500, 2)
    c.move("tip_bed", ["bed", "bed_ribs", "ore", "load_rocks"], "hinge", (3300, 0, 2400), (0, 1, 0), 34, 1, "event")
    n = c.part("mark", "kapı numarası ve şerit", BLACK); number(n, "31", 900, 1200, 4250, -2580, -2490); s = c.part("rail", "platform korkuluğu", BLUE, steel=True); rail(s, -4850, -4350, -2550, 3890, 2, 900); s.box("ladder_side", -4960, -4880, -2660, -2580, 1700, 4700, note="Merdiven kirişi"); l = c.part("lamps", "farlar", LAMP); [l.box("lamp", -5260, -5190, *sorted((y*1500, y*2300)), 1250, 1550, note="Far" if y < 0 else "") for y in (-1, 1)]; z = c.part("chocks", "takozlar", RED); [z.py("chock", ccw([(x,0),(x+700,0),(x+(700 if u else 0),500)]), -2450, -1500, note="Teker takozu" if u else "") for x, u in ((550, 1), (3400, 0))]; return c

def orecar():
    c = Prop("orecar", "Cevher vagonu", MEDIUM, "topple")
    b = c.part("ballast", "balast", R3); b.px("ballast", [(-1900,0),(1900,0),(1500,220),(-1500,220)], -4600, 4600, note="Balast yatağı"); t = c.part("sleepers", "traversler", WOOD3); [t.box("sleeper", x-160, x+160, -1350, 1350, 200, 380, note="Travers" if x < -3500 else "") for x in range(-4000, 4001, 1600)]; r = c.part("rails", "ray", STEEL, steel=True); [r.box("rail_bar", -4600, 4600, y-70, y+70, 370, 560, note="Ray" if y < 0 else "") for y in (-820, 820)]
    w = c.part("wheels", "tekerler", BLACK); [coney(w, "wheel", 470, y0, 470, y0+200, x, 1030, 10, "Teker" if x < 0 and y0 < 0 else "") for x in (-1700, 1700) for y0 in (-920, 720)]; h = c.part("hubs", "teker göbekleri", RED); [coney(h, "hub", 190, -1010, 190, 1010, x, 1030, 6, "Aks" if x < 0 else "") for x in (-1700, 1700)]
    f = c.part("chassis", "şasi", DARK, steel=True); [f.box("chassis_side", -3000, 3000, y-110, y+110, 1250, 1600, note="Şasi kirişi" if y < 0 else "") for y in (-1080, 1080)]; [f.box("headstock", *sorted((s*2800, s*3060)), -1350, 1350, 1200, 1650, note="Alın kirişi" if s < 0 else "") for s in (-1, 1)]; [f.box("coupler", *sorted((s*3050, s*3550)), -150, 150, 1300, 1530, note="Koşum" if s < 0 else "") for s in (-1, 1)]
    # tahta kaplı kasa: her tahta ayrı katı
    for i, (z, col) in enumerate(((1640, WOOD2), (2120, WOOD), (2600, WOOD2), (3080, WOOD))):
        p = c.part("plank_%d" % i, "kasa tahtası", col); [p.box("side_plank", -2800, 2800, y-60, y+60, z, z+455, note="Yan tahta" if y < 0 else "") for y in (-1250, 1250)]; [p.box("end_plank", x-60, x+60, -1180, 1180, z, z+455) for x in (-2700, 2700)]
    s = c.part("straps", "çelik kuşaklar", AMBER, steel=True)
    for x in (-2650, -900, 900, 2650): [s.box("strap", x-110, x+110, y-55, y+55, 1500, 3640, note="Sarı çelik kuşak" if y < 0 and x < -2000 else "") for y in (-1360, 1360)]
    [s.box("rim", -2900, 2900, y-90, y+90, 3530, 3680, note="Üst kenar" if y < 0 else "") for y in (-1280, 1280)]; [bary(s, "strap_brace", (x, 1650), (x+1500*d, 3500), 150, -1400, -1320, "Çapraz kuşak" if d > 0 else "") for x, d in ((-2450, 1), (2450, -1))]
    d = c.part("floor", "kasa tabanı", BLACK); d.box("floor", -2650, 2650, -1190, 1190, 1590, 1680, note="Kasa tabanı"); o = c.part("ore", "cevher", ORE); crag(o, "ore_load", 0, 0, 5200, 2350, [(2500,.94,0,0),(3600,.96,0,0),(4150,.62,0,0),(4400,.25,200,0)], 1, "Cevher yükü"); k = c.part("load_blue", "mavi cevher damarı", BLUE); [lump(k, x, y, z, 1000, i, "Mavi cevher" if i == 0 else "") for i, (x, y, z) in enumerate(((-1300, -500, 3700), (600, -450, 3850), (1500, 350, 3650)))]
    a = c.part("brake", "fren kolu", RED, steel=True); a.box("brake_post", 2950, 3040, -1050, -960, 1600, 4300, note="Fren direği"); a.pz("brake_wheel", ngon(330, 8, 2995, -1005), 4290, 4370, note="Fren çarkı"); c.move("brake_wheel", ["brake"], "swing", (2995, -1005, 3000), (0, 0, 1), 14, .5); return c

def bunker():
    c = Prop("bunker", "Yükleme bunkeri", MEDIUM, "break")
    f = c.part("footing", "taş ayaklar", CONC2); [f.box("footing", x-480, x+480, y-480, y+480, 0, 420, note="Taş ayak" if x < 0 and y < 0 else "") for x in (-2700, 2700) for y in (-1900, 1900)]
    l = c.part("legs", "ahşap ayaklar", WOOD3); [l.box("leg", x-210, x+210, y-210, y+210, 400, 9000, note="Kalın ahşap ayak" if x < 0 and y < 0 else "") for x in (-2700, 2700) for y in (-1900, 1900)]; b = c.part("braces", "çaprazlar", WOOD2)
    for y in (-2190, 2070): bary(b, "brace", (-2700, 800), (2700, 3700), 230, y, y+120, "Çapraz kiriş" if y < 0 else ""); bary(b, "brace", (2700, 800), (-2700, 3700), 230, y+(115 if y < 0 else -115), y+(235 if y < 0 else 5))
    for x in (-2850, 2750): barx(b, "side_brace", (-1900, 800), (1900, 3700), 230, x, x+110)
    for i, (z, col) in enumerate(((5000, WOOD), (5950, WOOD2), (6900, WOOD), (7850, WOOD2))): p = c.part("wall_%d" % i, "bunker tahtası", col); [p.box("wall_front", -3050, 3050, y-90, y+90, z, z+900, note="Yan duvar tahtası" if y < 0 else "") for y in (-2200, 2200)]; [p.box("wall_side", x-90, x+90, -2100, 2100, z, z+900) for x in (-2950, 2950)]
    h = c.part("cone", "çelik huni", R2); h.taper("funnel", (-800,800,-700,700), 3500, (-2850,2850,-2050,2050), 5080, "Çelik huni"); g = c.part("chute", "boşaltma oluğu", AMBER); g.box("gate_box", -950, 950, -850, 850, 2950, 3520, note="Kapak kutusu"); barx(g, "chute", (-500, 3050), (-3100, 2050), 260, -700, 700, "Yola uzanan oluk"); [barx(g, "chute_wall", (-500, 3300), (-3100, 2300), 420, x, x+90) for x in (-750, 660)]
    c.parts["chute"].steel = True
    s = c.part("straps", "çelik kuşaklar", DARK, steel=True); [s.box("strap", x-90, x+90, -2330, -2285, 4980, 8780, note="Çelik kuşak" if x < -1500 else "") for x in (-2300, -700, 900, 2300)]; o = c.part("ore", "cevher", ORE); crag(o, "ore", 0, 0, 5600, 4000, [(7800,.98,0,0),(8700,.98,0,0),(9500,.6,0,0),(9900,.25,200,0)], 0, "Ağzına kadar cevher"); q = c.part("ore_spill", "dökülen cevher", ORE2); heap(q, 0, -3500, 1300, 900, 7, 0, "Oluğun altındaki cevher")
    r = c.part("roof", "sac sundurma", BLUE); r.px("roof", ccw([(-2700,11050),(2700,11050),(2700,11250),(0,12200),(-2700,11250)]), -3500, 3500, note="Mavi sac çatı"); [l.box("roof_post", x-120, x+120, y-120, y+120, 8990, 11100) for x in (-2700, 2700) for y in (-1900, 1900)]
    a = c.part("ladder", "merdiven", AMBER, steel=True); [a.box("ladder_side", 3130, 3220, y, y+90, 0, 9300, note="Merdiven" if y < 0 else "") for y in (-400, 400)]; [a.box("rung", 3135, 3215, -380, 450, z, z+80) for z in range(900, 9000, 1150)]
    w = c.part("flap", "oluk kapağı", RED); w.box("chute_flap", -720, 720, -3200, -3120, 1650, 2500, note="Sallanan oluk kapağı"); c.move("chute_flap", ["flap"], "swing", (0, -3160, 2500), (1, 0, 0), 9, .7); return c

def fueltank():
    c = Prop("fueltank", "Yakıt tankı", MEDIUM, "burst")
    b = c.part("bund", "beton taşma havuzu", CONC); b.box("slab", -4300, 4300, -2300, 2300, 0, 220, note="Beton zemin"); [b.box("bund_long", -4300, 4300, y-120, y+120, 210, 850, note="Taşma duvarı" if y < 0 else "") for y in (-2180, 2180)]; [b.box("bund_short", x-120, x+120, -2070, 2070, 210, 850) for x in (-4180, 4180)]
    s = c.part("saddles", "beton semerler", CONC2); [s.px("saddle", ccw([(-1500,210),(1500,210),(1350,1700),(-1350,1700)]), x-260, x+260, note="Semer" if x < 0 else "") for x in (-2100, 2100)]
    t = c.part("tank", "tank gövdesi", WHITE); t.px("tank", ngon(1500, 12, 0, 2650), -3200, 3200, note="Yatık silindir tank"); k = c.part("ends", "tank bombeleri", STEEL); [k.loft("tank_end", f"yz({s0*3190})", ngon(1420, 12, 0, 2650), f"yz({s0*3420})", ngon(1100, 12, 0, 2650), note="Tank alını" if s0 < 0 else "") for s0 in (-1, 1)]
    a = c.part("bands", "kehribar kuşak", AMBER); [a.px("band", ngon(1540, 12, 0, 2650), x-190, x+190, note="Kehribar kuşak" if x < 0 else "") for x in (-2100, 2100)]; m = c.part("sign", "yanıcı sıvı levhası", RED); m.py("diamond", [(0,2050),(620,2670),(0,3290),(-620,2670)], -1620, -1430, note="Eşkenar ikaz levhası"); n = c.part("sign_mark", "levha işareti", WHITE); n.py("drop", [(-190,2380),(190,2380),(250,2640),(0,3040),(-250,2640)], -1660, -1600, note="Damla işareti")
    w = c.part("walkway", "üst yürüme yolu", DARK, steel=True); w.box("walkway", -2700, 2700, -420, 420, 4130, 4230, note="Üst yürüme yolu"); h = c.part("rail", "korkuluk", BLUE, steel=True); rail(h, -2700, 2700, -400, 4220, 4, 850); rail(h, -2700, 2700, 400, 4220, 4, 850); l = c.part("ladder", "merdiven", BLUE, steel=True); [l.box("ladder_side", 3480, 3570, y, y+90, 220, 5000, note="Merdiven" if y < 0 else "") for y in (-330, 260)]; [l.box("rung", 3490, 3560, -310, 330, z, z+80) for z in range(800, 4800, 650)]; w.box("ladder_deck", 2690, 3560, -400, 400, 4130, 4229)
    v = c.part("fittings", "havalık ve kapak", STEEL2); v.cyl("manhole", 420, 4120, 4500, 8, 900, 0, "Tank kapağı"); v.cyl("vent", 90, 4120, 5300, 6, -1700, 0, "Havalık"); v.cyl("vent_cap", 190, 5290, 5480, 6, -1700, 0); p = c.part("pump", "pompa dolabı", RED); p.box("pump", -3900, -2700, -3300, -2500, 0, 2000, note="Yakıt pompası"); q = c.part("pump_dark", "pompa göstergesi", BLACK); q.box("pump_face", -3700, -2900, -3370, -3290, 1100, 1750, note="Pompa göstergesi"); q.box("pipe", -3400, -3200, -2520, -1200, 900, 1060, note="Besleme borusu"); q.box("pipe_up", -3390, -3210, -1360, -1200, 1050, 1900)
    e = c.part("beacon", "ikaz lambası", "#FF9A24"); e.box("beacon", -3480, -3120, -3080, -2720, 1990, 2300, note="Pompa ikaz lambası"); c.move("beacon", ["beacon"], "pulse", (-3300, -2900, 2140), (0, 0, 1), .15, 1.5); return c

def lighttower():
    c = Prop("lighttower", "Projektör kulesi", MEDIUM, "topple")
    b = c.part("footing", "beton kaide", CONC); b.taper("footing", (-1900,1900,-1900,1900), 0, (-1600,1600,-1600,1600), 600, "Beton kaide"); s = c.part("stripes", "ikaz blokları", AMBER); [slash(s, "stripe", x, 130, 380, 330, -1880, -1690, .5, "İkaz bloğu" if x < -1000 else "") for x in (-1500, -650, 200, 1050)]
    H = lambda z: 1150-700*(z-590)/11400; Z = (590, 4600, 8500, 12000)
    for i in range(3):
        p = c.part("mast_%d" % i, "kafes direk", (AMBER, WHITE, AMBER)[i], steel=True); z0, z1 = Z[i], Z[i+1]; h0, h1 = H(z0), H(z1)
        for x in (-1, 1):
            for y in (-1, 1): strut(p, "mast_leg", (x*h0, y*h0, z0), (x*h1, y*h1, z1), 200-20*i, note="Direk ayağı" if x+y < 0 else "")
        for y in (-1, 1): strut(p, "mast_brace", (y*h0, y*h0, z0+80), (-y*h1, y*h1, z1-120), 110, note="Çapraz" if y < 0 else ""); strut(p, "mast_brace", (y*h0, -y*h0, z0+80), (y*h1, y*h1, z1-120), 110); p.box("mast_ring", -h1, h1, y*h1-55, y*h1+55, z1-130, z1-10)
    d = c.part("deck", "ışık sahanlığı", DARK); d.box("deck", -2300, 2300, -900, 900, 11990, 12150, note="Işık sahanlığı"); r = c.part("rail", "korkuluk", STEEL, steel=True); rail(r, -2250, 2250, 840, 12140, 3, 950)
    f = c.part("frame_lamps", "lamba çerçevesi", STEEL2, steel=True); [f.box("lamp_post", x-90, x+90, -500, -320, 12140, 15500, note="Lamba dikmesi" if x < 0 else "") for x in (-1500, 1500)]; [f.box("lamp_beam", -2300, 2300, -520, -300, z, z+150) for z in (13150, 14750)]
    k = c.part("boxes", "projektör kutuları", BLACK); l = c.part("glow", "projektör camları", LAMP)
    for i, x in enumerate((-1500, 0, 1500)):
        for z in (12900, 14500): k.px("lamp_box", ccw([(-1050,z-420),(-560,z-300),(-560,z+420),(-900,z+520)]), x-620, x+620, note="Projektör kutusu" if i == 0 and z < 13000 else ""); l.px("lamp_glass", ccw([(-1100,z-350),(-1010,z-360),(-880,z+440),(-970,z+450)]), x-530, x+530, note="Projektör camı" if i == 0 and z < 13000 else "")
    c.move("lamp_glow", ["glow"], "pulse", (0, -950, 13700), (0, 1, 0), .02, 4)
    g = c.part("box", "pano", BLUE); g.box("control_box", 1250, 2100, -500, 500, 590, 2300, note="Elektrik panosu"); w = c.part("box_mark", "pano işareti", AMBER); w.py("warning", [(1420,1100),(1930,1100),(1675,1560)], -560, -490, note="Üçgen ikaz levhası"); a = c.part("ladder", "merdiven", BLUE, steel=True); [strut(a, "ladder_side", (x, 1330, 600), (x, 600, 12000), 80, note="Merdiven" if x < 0 else "") for x in (-280, 280)]; [a.box("rung", -270, 270, 1330-730*(z-600)/11400-35, 1330-730*(z-600)/11400+35, z, z+70) for z in range(1500, 11800, 1800)]; return c

def generator():
    c = Prop("generator", "Jeneratör", SMALL, "burst")
    b = c.part("skid", "kızak", DARK, steel=True); [b.box("skid", -1900, 1900, y-130, y+130, 0, 260, note="Kızak" if y < 0 else "") for y in (-650, 650)]; t = c.part("fuel", "yakıt haznesi", RED); t.box("fuel", -1750, 1750, -780, 780, 250, 620, note="Alt yakıt haznesi")
    h = c.part("housing", "gövde", AMBER); h.box("housing", -1700, 1700, -750, 750, 610, 1950, note="Ses yalıtımlı gövde"); r = c.part("roof", "üst kapak", BLUE2); r.px("roof", ccw([(-820,1940),(820,1940),(820,2010),(500,2150),(-500,2150),(-820,2010)]), -1780, 1780, note="Pahlı üst kapak")
    v = c.part("grille", "ızgaralar", BLACK); [v.box("louver", -1500, -300, -800, -740, z, z+110, note="Soğutma ızgarası" if z < 900 else "") for z in (800, 1020, 1240, 1460, 1680)]; v.box("panel", 700, 1450, -800, -740, 1150, 1750, note="Kumanda paneli"); v.box("back_louver", -1500, 1300, 740, 800, 800, 1750)
    g = c.part("gauge", "gösterge", LAMP); g.box("gauge", 800, 1100, -830, -790, 1450, 1650, note="Işıklı gösterge"); s = c.part("stripes", "ikaz şeridi", WHITE); [slash(s, "stripe", x, 680, 170, 330, -800, -740, .5, "Eğik şerit" if x < 100 else "") for x in (0, 380, 760, 1140)]
    e = c.part("exhaust", "egzoz", STEEL); e.box("exhaust", 1050, 1250, 150, 350, 2100, 2750, note="Egzoz borusu"); e.box("rain_cap", 1000, 1330, 110, 390, 2740, 2800, note="Yağmur kapağı"); e.box("lifting_eye", -160, 160, -60, 60, 2140, 2400, note="Kaldırma halkası")
    c.move("engine_shake", ["housing", "roof", "grille", "gauge", "stripes", "exhaust"], "slide", (0, 0, 1200), (0, 1, 0), 12, 11); return c

def rockpile():
    c = Prop("rockpile", "Kaya yığını", SMALL, "break")
    a = c.part("block_a", "koyu kaya", R2); crag(a, "block", -900, 250, 2500, 2100, [(0,1,0,0),(1050,.95,40,20),(1650,.55,160,100)], 0, "Köşeli büyük kaya"); b = c.part("block_b", "açık kaya", R3); crag(b, "block", 1050, 200, 2100, 1900, [(0,1,0,0),(800,.93,-40,20),(1250,.55,-140,80)], 1, "Yan kaya"); d = c.part("block_c", "üst kaya", "#7B6A58"); crag(d, "block", 100, 350, 1600, 1400, [(1050,.8,0,0),(1650,1,0,0),(2250,.55,60,40)], 2, "Üste yığılmış kaya")
    s = c.part("seam", "cevher damarı", ORE); [lump(s, x, y, z, w, i, "Kayadan çıkan bakır renkli cevher" if i == 0 else "") for i, (x, y, z, w) in enumerate(((-1450, -560, 380, 760), (-900, -640, 720, 560), (-250, -210, 1330, 620)))]
    e = c.part("chips", "kırıklar", R4); [crag(e, "chip", x, y, w, w*.8, [(0,1,0,0),(w*.38,.85,0,0),(w*.55,.45,0,0)], i, "Açık renk kırık" if i == 0 else "") for i, (x, y, w) in enumerate(((-300, -1100, 800), (900, -1050, 620), (2050, -500, 560)))]
    o = c.part("ore_chips", "cevher parçası", BLUE); [crag(o, "ore_chip", x, y, w, w, [(0,1,0,0),(w*.5,.8,0,0),(w*.8,.3,0,0)], i, "Mavi cevher parçası" if i == 0 else "") for i, (x, y, w) in enumerate(((330, -1250, 380), (-1750, -950, 460)))]; return c

def crib():
    c = Prop("crib", "Ahşap takoz", SMALL, "break")   # maden tahkimatında kullanılan kafes istif
    for i in range(5):
        p = c.part("layer_%d" % i, "kiriş katı", (WOOD, WOOD2, WOOD)[i % 3] if i != 3 else "#8C6340"); z = i*330; o = (0, 40, -30, 25, -20)[i]
        for y in ((-780, 780) if i % 2 == 0 else ()): p.box("timber_x", -1250+o, 1250+o, y-170, y+170, z, z+328, note="Kalın kiriş" if y < 0 else "")
        for x in ((-780, 780) if i % 2 else ()): p.box("timber_y", x-170, x+170, -1250+o, 1250+o, z, z+328, note="Kalın kiriş" if x < 0 else "")
    e = c.part("ends", "kesik uçlar", R4)
    for i, x in ((1, -780), (1, 780), (3, -780), (3, 780)): z = i*330; o = (0, 40, -30, 25)[i]; e.box("end_grain", x-140, x+140, -1262+o, -1240+o, z+35, z+293, note="Açık renk kesik uç" if i == 1 and x < 0 else "")
    w = c.part("wedges", "takozlar", AMBER); [w.px("wedge", ccw([(-940,1648),(-620,1648),(-620,1700),(-940,1810)]), x-200, x+200, note="Kama takoz" if x < 0 else "") for x in (-700, 0, 700)]; r = c.part("rock", "aradaki kaya", R2); crag(r, "fill", 0, 0, 1250, 1250, [(0,.95,0,0),(900,1,0,0),(1500,.6,0,0)], 1, "Kafesin içindeki taş dolgu")
    s = c.part("cap", "üst kiriş", WOOD3); s.box("cap_beam", -1400, 1400, 250, 680, 1648, 1960, note="Üst kiriş"); d = c.part("dogs", "çelik kenetler", STEEL, steel=True); [d.box("dog", x-35, x+35, -985, -945, 120, 900, note="Çelik kenet" if x < 0 else "") for x in (-1080, 1080)]; return c

def warnsign():
    c = Prop("warnsign", "Uyarı levhası", SMALL, "topple")
    b = c.part("base_rocks", "dip taşları", R2); [crag(b, "stone", x, y, w, w*.8, [(0,1,0,0),(w*.35,.85,0,0),(w*.5,.45,0,0)], i, "Dip taşı" if i == 0 else "") for i, (x, y, w) in enumerate(((-900, 60, 760), (900, 0, 880)))]
    p = c.part("posts", "ahşap dikmeler", WOOD2); [p.box("post", x-95, x+95, -95, 95, 0, 3500, note="Ahşap dikme" if x < 0 else "") for x in (-900, 900)]; f = c.part("board", "levha", AMBER); f.py("board", ccw([(-1350,1750),(-1150,1550),(1150,1550),(1350,1750),(1350,3150),(1150,3350),(-1150,3350),(-1350,3150)]), -200, -95, note="Kehribar levha"); e = c.part("border", "levha çerçevesi", BLACK); [e.box("border", -1130, 1130, -225, -190, z, z+70, note="Çerçeve çizgisi" if z < 2000 else "") for z in (1650, 3180)]
    k = c.part("symbol", "kamyon ve eğim işareti", BLACK); k.py("slope", [(-1100,1850),(1100,1850),(1100,2150)], -235, -190, note="Eğim işareti"); k.py("truck_bed", ccw([(-150,2440),(700,2500),(800,2920),(-320,2880)]), -235, -190, note="Damper işareti"); k.box("truck_cab", -620, -300, -235, -190, 2330, 2760, note="Kabin işareti"); k.box("truck_frame", -640, 640, -235, -190, 2260, 2370); [k.py("truck_wheel", ngon(170, 7, x, 2230), -240, -190) for x in (-380, 400)]
    h = c.part("reflectors", "reflektörler", RED); [h.box("reflector", x-70, x+70, -130, -90, 900, 1200, note="Kırmızı reflektör" if x < 0 else "") for x in (-900, 900)]; l = c.part("lamp", "sarı lamba", "#FF9A24"); l.box("lamp", -170, 170, -170, 60, 3340, 3620, note="Yanıp sönen lamba"); c.move("lamp", ["lamp"], "pulse", (0, -50, 3480), (0, 1, 0), .15, 1.8); q = c.part("rail_tie", "arka bağ", WOOD3); q.box("tie", -1000, 1000, 90, 170, 2050, 2300, note="Arka bağ tahtası"); return c

def pipestack():
    c = Prop("pipestack", "Boru yığını", SMALL, "break")
    r = 330; P = [(-690, 540, 0), (0, 540, 1), (690, 540, 0), (-345, 1138, 1), (345, 1138, 0), (0, 1736, 1)]
    a = c.part("pipes", "mavi borular", BLUE); b = c.part("pipes_steel", "çelik borular", STEEL); d = c.part("bores", "boru içi", BLACK)
    for i, (y, z, k) in enumerate(P): (b if k else a).px("pipe", ngon(r, 8, y, z), -2300+(i % 3)*70, 2300-(i % 2)*110, note="Kalın boru" if i < 2 else ""); d.px("pipe_bore", ngon(235, 6, y, z), -2312+(i % 3)*70, 2312-(i % 2)*110, note="Koyu boru içi" if i == 0 else "")
    w = c.part("sleepers", "ahşap yatak", WOOD2); [w.box("sleeper", x-130, x+130, -1250, 1250, 0, 235, note="Ahşap yatak" if x < 0 else "") for x in (-1500, 1500)]; k = c.part("chocks", "takozlar", AMBER); [k.px("chock", ccw([(s*1020,230),(s*1240,230),(s*1240,650)]), x-120, x+120, note="Yan takoz" if s < 0 and x < 0 else "") for s in (-1, 1) for x in (-1500, 1500)]; return c

def marker():
    c = Prop("marker", "İşaret direği", SMALL, "topple")
    b = c.part("cairn", "taş kaide", R3); crag(b, "cairn", 0, 0, 1500, 1350, [(0,1,0,0),(330,.88,0,0),(560,.5,0,0)], 0, "Taş yığını kaide"); e = c.part("cairn_dark", "koyu taş", R1); crag(e, "stone", -620, -480, 560, 480, [(0,1,0,0),(220,.8,0,0),(320,.4,0,0)], 1, "Koyu taş"); crag(e, "stone", 600, -350, 460, 420, [(0,1,0,0),(180,.8,0,0),(260,.4,0,0)], 2)
    for i, (z, col) in enumerate(((450, RED), (1150, WHITE), (1850, RED), (2550, WHITE), (3250, RED))): c.part("post_%d" % i, "boyalı direk", col, steel=True).cyl("post", 85, z, z+699, 6, note="Kırmızı beyaz direk")
    a = c.part("arrow", "yön oku", AMBER); a.py("arrow", ccw([(-150,2500),(900,2500),(1350,2800),(900,3100),(-150,3100)]), -190, -80, note="Yön oku levhası"); k = c.part("arrow_mark", "ok şeridi", BLACK); [k.py("chevron", ccw([(x,2600),(x+190,2600),(x+390,2800),(x+190,3000),(x,3000),(x+200,2800)]), -215, -180, note="Ok işareti" if x < 100 else "") for x in (0, 380)]
    r = c.part("reflector", "reflektör", LAMP); r.box("reflector", -60, 60, -110, -70, 1950, 2250, note="Reflektör"); f = c.part("flag", "bez flama", RED); f.py("flag", ccw([(60,3960),(60,3560),(1150,3760)]), -20, 20, note="Uçtaki kırmızı flama"); r.cyl("tip", 60, 3940, 4120, 6, note="Direk ucu"); c.move("flag", ["flag"], "swing", (60, 0, 3760), (0, 0, 1), 20, 1.3); return c

ALL = [excavator, conveyor, crusher, screener, drillrig, haultruck, orecar, bunker, fueltank, lighttower, generator, rockpile, crib, warnsign, pipestack, marker]
PLACES = {"excavator": (-24000, 46000), "conveyor": (19000, 46000), "crusher": (-28000, 28000), "screener": (0, 28000), "drillrig": (24000, 28000), "bunker": (-29000, 12000), "haultruck": (-14000, 12000), "orecar": (0, 13000),
          "fueltank": (13500, 13000), "lighttower": (27000, 13000), "rockpile": (-11000, 5500), "generator": (-4500, 5500), "warnsign": (0, 6000), "crib": (4500, 5500), "pipestack": (10500, 5500), "marker": (15500, 5500)}
if __name__ == "__main__": main(ALL, "Maden çevresi", PLACES)
