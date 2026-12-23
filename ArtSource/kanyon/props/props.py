"""Kanyon çevresi: 1 simge, 1 yol üstü kemer, 3 büyük, 5 orta, 6 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Beton ağırlık barajı, perçinli çelik kafes, ahşap demiryolu ayaklığı ve yatay katmanlı kızıl kaya. Kaya katmanları bütün modellerde aynı renk sırasını izler.
Kırılan modellerde her kiriş, taş ve levha ayrı katıdır; ayrı ayrı dağılır. Yazı ve marka yok; işaretler yalnız geometrik."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
MEDIUM = BIG
R1, R2, R3, R4, R5 = "#8A3F2C", "#C4552D", "#D9713F", "#F2B27A", "#A84A2B"   # kaya katmanları: koyu taban, kızıl, turuncu, kum, kiremit
CONC, CONC2, CONC3, TEAL, TEAL2, WATER, FOAM = "#C9BBA8", "#A89A88", "#8B7E70", "#3E7F8C", "#2B5D69", "#4FA9B5", "#DDF1EE"
STEEL, DARK, BLACK, RUST, WHITE, YELLOW, RED, LAMP = "#8C96A3", "#444C58", "#2A2E37", "#A63D2A", "#F1F3F6", "#F2C230", "#CF2F27", "#FFE7A8"
WOOD, WOOD2, WOOD3, BLEACH = "#A8744A", "#7C5236", "#5D3D2A", "#B9A58C"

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

# ---------- simge
def dam():
    c = Prop("dam", "Baraj duvarı", HERO, "solid")   # simge ve büyük olay: orta kapak yükselir, su boşalır
    w = c.part("wall", "beton gövde", CONC); W = [(3000,0),(3000,15000),(-300,15000),(-300,13000),(-7400,1900),(-7400,0)]
    for s in (-1, 1):
        for i, (a, b) in enumerate(((4650,7700),(7760,10800),(10860,13900))): w.px("monolith", ccw(W), min(s*a, s*b), max(s*a, s*b), note="Beton gövde dilimi" if s < 0 and i == 0 else "")
    b = c.part("buttress", "payandalar", CONC2)
    for s in (-1, 1):
        for i, x in enumerate((7730,10830,13600)): b.px("buttress", ccw([(-200,0),(-200,14200),(-1000,14200),(-1000,13000),(-8500,1300),(-8500,0)]), s*x-300, s*x+300, note="Payanda" if s < 0 and i == 0 else "")
        b.px("pier", ccw([(3000,0),(3000,17400),(-1700,17400),(-1700,12400),(-8900,2700),(-8900,0)]), min(s*3700, s*4600), max(s*3700, s*4600), note="Kapak ayağı" if s < 0 else "")
    ch = c.part("chute", "dolusavak", CONC3); ch.px("chute", ccw([(3000,0),(3000,9000),(600,9500),(-700,8800),(-7400,1300),(-9600,700),(-9600,0)]), -3690, 3690, note="Dolusavak yüzeyi")
    for x in (-2700, -900, 900, 2700): ch.taper("baffle", (x-420, x+420, -9500, -8500), 690, (x-420, x+420, -9000, -8600), 1700, note="Su kıran bloklar" if x < -2000 else "")
    g = c.part("gate", "çelik kapak", TEAL); g.box("gate_skin", -3660, 3660, -250, -40, 9480, 14300, note="Çelik kapak")
    r = c.part("gate_ribs", "kapak kirişleri", TEAL2)
    for i, z in enumerate((9500, 10700, 11900, 13100, 14060)): r.box("gate_beam", -3650, 3650, -620, -240, z, z+260, note="Yatay kapak kirişi" if i == 0 else "")
    for x in (-2400, 0, 2400): r.box("gate_post", x-130, x+130, -520, -240, 9600, 14250)
    m = c.part("gate_mark", "kapak uyarı bandı", YELLOW); m.box("gate_mark", -3600, 3600, -660, -610, 9520, 9740, note="Sarı alt kenar"); c.move("gate_lift", ["gate", "gate_ribs", "gate_mark"], "slide", (0, -300, 11900), (0, 0, 1), 3600, 1, "event")
    v = c.part("water", "dolusavak suyu", WATER); f = c.part("foam", "köpük şeritleri", FOAM); E = lambda t0, t1: ccw([(-690+0,8800+t1),(-7390,1300+t1),(-9560,700+t1),(-9560,700+t0),(-7390,1300+t0),(-690,8800+t0)])
    for x0, x1 in ((-3300,-2050),(-1500,300),(1500,3100)): v.px("sheet", E(-60, 110), x0, x1, note="Yüzeyden akan su" if x0 < -3000 else "")
    for x in (-2700, -700, 2300): f.px("streak", E(-40, 175), x-110, x+110, note="Köpük şeridi" if x < -2000 else "")
    c.move("spill", ["water", "foam"], "flow", (0, -5000, 5000), (0, 0, -1), 3)
    t = c.part("crest", "kret yolu", CONC2); t.box("crest_slab", -14000, 14000, 700, 3300, 15000, 15450, note="Kret yolu"); [t.box("crest_edge", s*9300-4600, s*9300+4600, -900, 690, 15000, 15350) for s in (-1, 1)]
    k = c.part("rails", "çelik korkuluk", WHITE, steel=True); rail(k, -13800, -4700, -780, 15350, 6, 1100, 110); rail(k, 4700, 13800, -780, 15350, 6, 1100, 110, "")
    h = c.part("hoist", "kaldırma iskelesi", RUST, steel=True)
    for x in (-4150, 4150):
        for y in (-900, 1500): h.box("hoist_leg", x-220, x+220, y-220, y+220, 17400, 20600, note="Kaldırma iskelesi" if x < 0 and y < 0 else "")
        barx(h, "hoist_brace", (-700,17500), (1300,20400), 220, x-90, x+90)
    for y in (-900, 1500): h.box("hoist_beam", -4700, 4700, y-300, y+300, 20600, 21200)
    n = c.part("winch", "vinç dairesi", WHITE); n.box("winch_house", -2300, 2300, -1100, 1700, 21210, 23300, note="Vinç dairesi"); nr = c.part("winch_roof", "daire çatısı", DARK); nr.taper("winch_roof", (-2600,2600,-1400,2000), 23300, (-2200,2200,-700,1300), 23850, "Çatı"); nr.box("winch_door", -400, 400, -1150, -1050, 21300, 22900); [nr.box("winch_window", x-450, x+450, -1140, -1050, 22000, 22800) for x in (-1500, 1500)]
    o = c.part("stairs", "kontrol kulesi", CONC); o.box("control", 9700, 12700, 100, 2700, 15450, 19300, note="Kontrol kulesi"); oc = c.part("control_top", "kule katı", DARK); oc.box("control_glass", 9500, 12900, -100, 2900, 17600, 18800, note="Cam kat"); oc.box("control_roof", 9200, 13200, -400, 3200, 19300, 19700); oc.box("control_door", 10700, 11600, 40, 200, 15460, 17100)
    p = c.part("pipes", "dip savak borusu", STEEL, steel=True); p.py("outlet_pipe", ngon(900, 8, -9270, 2300), -9300, -4500, note="Dip savak borusu"); p.py("pipe_flange", ngon(1130, 8, -9270, 2300), -9000, -8700); p.box("pipe_saddle", -10100, -8440, -8600, -7000, 0, 1500, note="Boru mesnedi")
    d = c.part("dark", "boru ağzı ve galeri kapısı", BLACK); d.py("pipe_mouth", ngon(690, 8, -9270, 2300), -9340, -9200, note="Boru ağzı"); d.px("gallery_door", ccw([(-7470,300),(-7470,1850),(-7300,1850),(-7300,300)]), 8700, 9900, note="Galeri kapısı")
    q = c.part("gauge", "su seviye cetveli", YELLOW)   # eğimli ayak yüzünde eşit aralıklı bloklar
    for i in range(6): z = 13200+i*700; q.box("gauge_mark", -4400, -3900, -1760, -1690, z, z+350, note="Seviye cetveli" if i == 0 else "")
    l = c.part("beacon", "uyarı lambası", RED); [l.box("beacon", x-170, x+170, 130, 470, 21200, 21650, note="Uyarı lambası" if x < 0 else "") for x in (-4200, 4200)]; c.move("beacon", ["beacon"], "pulse", (0, 300, 21400), (0, 0, 1), .02, 1)
    a = c.part("abutment", "kaya yamaç", R2); a2 = c.part("abutment_low", "yamaç dibi", R1)
    for i, (x, y, r0, z, sd) in enumerate(((-12200,-7400,1900,2300,3),(12100,-7300,2000,2700,8),(9800,-8900,1000,1000,5))): qv = crag(r0, r0, 7, sd); slab(a2, "rock_low", qv, 0, 1.0, z*.45, .93, x, y, "Yamaç kayası" if i == 0 else ""); slab(a, "rock_up", qv, z*.45, .84, z, .7, x, y)
    return c

# ---------- yol üstü kemer
def truss():
    c = Prop("truss", "Çelik kafes köprü kemeri", BIG, "solid")   # iç açıklık 14,9 x 7,1 m
    f = c.part("footing", "beton ayaklar", CONC2)
    for s in (-1, 1): f.taper("footing", (min(s*7480, s*9100), max(s*7480, s*9100), -2300, 2300), 0, (min(s*7480, s*8950), max(s*7480, s*8950), -2150, 2150), 1000, "Beton ayak" if s < 0 else "")
    p = c.part("legs", "kafes ayaklar", RUST, steel=True); t = c.part("chords", "ana kirişler", RUST, steel=True); d = c.part("webs", "kafes çubukları", "#C4552D", steel=True)
    for y in (-1700, 1700):
        a, b = y-170, y+170; q = y < 0
        for s in (-1, 1):
            for x in (7650, 8650): p.box("leg_post", s*x-150, s*x+150, a, b, 1000, 7600, note="Ayak dikmesi" if q and s < 0 and x < 8000 else "")
            zig(d, "py", "leg_lace", (s*8150, 1100), (s*8150, 7100), 480, 5, 170, y-60, y+60, "Ayak kafesi" if q and s < 0 else "")
            bary(t, "arch_chord", (s*8800, 7600), (s*5000, 10150), 380, a, b, "Eğik üst kiriş" if q and s < 0 else "")
        t.box("bottom_chord", -8850, 8850, a, b, 7120, 7600, note="Alt kiriş" if q else ""); t.box("top_chord", -5150, 5150, a, b, 9980, 10340, note="Üst kiriş" if q else "")
        for i, x in enumerate((-5000, -2500, 0, 2500, 5000)): d.box("vertical", x-120, x+120, y-110, y+110, 7590, 10000, note="Dikme" if q and i == 0 else "")
        for x0, x1 in ((-5000,-2500),(-2500,0),(5000,2500),(2500,0)): bary(d, "diagonal", (x0, 10000), (x1, 7600), 200, y-80, y+80, "Çapraz çubuk" if q and x0 == -5000 else "")
    e = c.part("ties", "enine bağlar", DARK, steel=True)
    for i, x in enumerate((-5000, -2500, 0, 2500, 5000)): e.box("cross_tie", x-110, x+110, -1540, 1540, 10030, 10290, note="Üst enine bağ" if i == 0 else "")
    for x in (-7000, -3500, 0, 3500, 7000): e.box("floor_beam", x-130, x+130, -1540, 1540, 7180, 7540)
    for s in (-1, 1): e.box("side_tie", s*8650-110, s*8650+110, -1540, 1540, 4100, 4400); barx(e, "side_x", (-1540,1300), (1540,4100), 180, s*8650-60, s*8650+60, "Yan çapraz" if s < 0 else "")
    k = c.part("deck", "bakım yolu", STEEL, steel=True); k.box("catwalk", -7300, 7300, -600, 600, 7545, 7640, note="Izgara bakım yolu")
    g = c.part("gussets", "perçinli düğüm levhaları", DARK, steel=True)
    for i, x in enumerate((-5000, 0, 5000)): g.py("gusset", [(x-560,7300),(x+560,7300),(x+300,8150),(x-300,8150)], -1925, -1860, note="Düğüm levhası" if i == 0 else ""); g.py("gusset", [(x-300,9700),(x+300,9700),(x+480,10240),(x-480,10240)], -1925, -1860)
    m = c.part("height_board", "yükseklik uyarı bandı", YELLOW)
    for i in range(5): x = -6900+i*3160; m.py("hazard", [(x,7170),(x+800,7170),(x+1150,7540),(x+350,7540)], -1920, -1860, note="Yükseklik uyarısı" if i == 0 else "")
    l = c.part("lights", "geçiş lambaları", LAMP); [l.box("light", x-260, x+260, -1500, -900, 6950, 7125, note="Aşağı bakan lamba" if x < -4000 else "") for x in (-5200, 0, 5200)]; c.move("lights", ["lights"], "pulse", (0, -1200, 7100), (0, 0, 1), .015, .5)
    return c

# ---------- büyük
def trestle():
    c = Prop("trestle", "Demiryolu köprüsü", BIG, "break"); X = (-10500, -3500, 3500, 10500)
    p = c.part("bents", "ahşap ayaklar", WOOD2); s = c.part("sills", "taban ve başlık kirişleri", WOOD3); b = c.part("braces", "çaprazlar", WOOD)
    for i, x in enumerate(X):
        o = "Eğik ahşap direk" if i == 0 else ""
        for y0, y1 in ((-3000,-1500),(-1000,-600),(1000,600),(3000,1500)): strut(p, "bent_post", (x, y0, 400), (x, y1, 7400), 420, 420, o); o = ""
        s.box("sill", x-300, x+300, -3600, 3600, 0, 400, note="Taban kirişi" if i == 0 else ""); s.box("cap_beam", x-300, x+300, -2200, 2200, 7400, 7850, note="Başlık kirişi" if i == 0 else "")
        barx(b, "bent_brace", (-2700,900), (1750,6600), 280, x-330, x-215, "Ayak çaprazı" if i == 0 else ""); barx(b, "bent_brace", (2700,900), (-1750,6600), 280, x+215, x+330); b.box("bent_tie", x-330, x+330, -2500, 2500, 3850, 4120)
    for i in range(3):
        for y in (-1950, 1950): bary(b, "long_brace", (X[i]+100, 4000), (X[i+1]-100, 7500), 260, y-110, y+110, "Boyuna çapraz" if i == 0 and y < 0 else "")
    d = c.part("stringers", "ana kirişler", WOOD3); [d.box("stringer", -13000, 13000, y-230, y+230, 7850, 8450, note="Ana kiriş" if y < 0 else "") for y in (-900, 900)]
    t = c.part("sleepers", "traversler", WOOD); [t.box("sleeper", x-160, x+160, -1900, 1900, 8450, 8700, note="Travers" if i == 0 else "") for i, x in enumerate(-12600+j*1680 for j in range(16))]
    r = c.part("rails", "çelik ray", STEEL, steel=True); [r.box("track_rail", -13000, 13000, y-75, y+75, 8700, 8890, note="Çelik ray" if y < 0 else "") for y in (-720, 720)]
    h = c.part("walk", "yan yürüme korkuluğu", WHITE, steel=True); h.box("hand_rail", -12700, 12700, -1880, -1790, 9620, 9710, note="Korkuluk"); [h.box("hand_post", x-50, x+50, -1880, -1790, 8690, 9630) for x in (-12600, -7560, -2520, 2520, 7560, 12600)]
    q = c.part("bolts", "çelik bağlantı levhaları", DARK, steel=True); [q.box("splice", x-520, x+520, -1160, -1125, 7900, 8400, note="Bağlantı levhası" if x < -9000 else "") for x in X]
    return c

def hoodoo():
    c = Prop("hoodoo", "Katmanlı kaya sütunu", BIG, "topple"); Q = [crag(2000, 1750, k, sd, .32) for k, sd in ((8,21),(7,4),(8,57),(7,66))]
    cols = {"low": ("koyu taban", R1), "red": ("kızıl katmanlar", R2), "orange": ("turuncu katmanlar", R3), "sand": ("kum taşı bantları", R4), "brick": ("kiremit katmanlar", R5)}; P = {k: c.part(k, t, h) for k, (t, h) in cols.items()}
    L = [("low",0,1.75,1200,1.6,0,0,0),("brick",1200,1.4,2700,1.3,1,100,50),("sand",2700,1.36,3000,1.34,1,100,50),("red",3000,1.12,5200,1.0,2,-150,0),("orange",5200,1.1,5700,1.08,3,-200,50),("brick",5700,.86,7300,.8,0,-80,0),("sand",7300,1.0,7600,.98,1,-60,0),
         ("red",7600,.76,9300,.72,2,60,30),("orange",9300,.9,9750,.92,3,160,0),("red",9750,1.12,11300,1.3,1,330,0),("sand",11300,1.36,11650,1.34,1,330,0),("brick",11650,1.2,12900,1.12,0,220,60),("low",12900,.8,13700,.72,3,-150,120)]
    seen = set()
    for k, z0, a, z1, b, w, x, y in L: slab(P[k], "layer", Q[w], z0, a, z1, b, x, y, "" if k in seen else cols[k][0].capitalize()); seen.add(k)
    s = c.part("spire", "yan sütun", R2); s2 = c.part("spire_cap", "yan sütun başlığı", R4); w = crag(950, 850, 6, 9, .3)
    slab(s, "spire_low", w, 0, 1.3, 2600, .95, 3000, 500, "Yan sütun"); slab(s, "spire_up", w, 2950, .8, 4700, .62, 3000, 500); slab(s2, "spire_band", w, 2600, 1.04, 2950, 1.0, 3000, 500, "Kum taşı bandı"); slab(s2, "spire_cap", w, 4700, 1.12, 5250, 1.05, 3120, 450)
    f = c.part("fallen", "düşmüş taşlar", R5); boulder(f, -3300, -1300, 0, 900, 1100, 5, "Düşmüş taş"); boulder(f, 700, -3300, 0, 650, 700, 12); boulder(f, -2500, 2300, 0, 700, 900, 31)
    return c

def cliff():
    c = Prop("cliff", "Kaya duvarı", BIG, "solid"); cols = {"low": ("koyu taban", R1), "red": ("kızıl duvar", R2), "orange": ("turuncu katman", R3), "sand": ("kum taşı bandı", R4), "brick": ("kiremit duvar", R5)}; P = {k: c.part(k, t, h) for k, (t, h) in cols.items()}
    def face(seed, x0, x1, y, rough, n):
        """Zikzak ön yüzlü katman kesiti; arka yüz düz."""
        g = random.Random(seed); f = [(round(x0+(x1-x0)*i/n+(0 if i in (0, n) else g.uniform(-350, 350)), 1), round(y+(rough if i % 2 else -rough)*g.uniform(.5, 1), 1)) for i in range(n+1)]; return ccw(f+[(x1, 3400), (x0, 3400)])
    L = [("low",0,2300,1.0,.985,-3300,1,700,8,(-12600,12600)),("brick",2300,4900,.97,.95,-2700,2,800,9,(-12600,12600)),("sand",4900,5400,1.0,.99,-2700,2,800,9,(-12600,12600)),("red",5400,8300,.95,.92,-2300,3,900,8,(-12400,12400)),
         ("orange",8300,9100,.97,.96,-2300,3,900,8,(-12400,12400)),("brick",9100,11600,.94,.9,-1700,4,900,6,(-12200,6800)),("sand",11600,12100,.95,.94,-1700,4,900,6,(-12200,6800)),("red",12100,14000,.95,.9,-900,5,700,4,(-11000,800)),("low",14000,14500,.94,.88,-900,5,700,4,(-11000,800))]
    seen = set()
    for k, z0, z1, a, b, y, sd, ro, n, (x0, x1) in L:
        q = face(sd, x0, x1, y, ro, n); m = (x0+x1)/2; f = lambda s: [(m+(u-m)*s, 3400+(v-3400)*s) for u, v in q]; P[k].loft("stratum", f"xy({z0:g})", f(a), f"xy({z1:g})", f(b), note="" if k in seen else cols[k][0].capitalize()); seen.add(k)
    s = c.part("columns", "ayrılmış kaya sütunları", R3); s2 = c.part("columns_low", "sütun dipleri", R1)
    for i, (x, y, r, h, sd) in enumerate(((-8800,-3500,1700,6300,14),(-1500,-3800,1450,4300,6),(6400,-3300,1900,7600,27))):
        q, q3 = crag(r, r*.85, 6, sd, .32), crag(r, r*.85, 5, sd+1, .3); slab(s2, "column_low", q, 0, 1.12, h*.36, 1.04, x, y, "Sütun dibi" if i == 0 else ""); slab(s, "column", q3, h*.36, 1.0, h*.8, .93, x+120, y+150, "Ayrılmış kaya sütunu" if i == 0 else ""); slab(s, "column_top", q, h*.8, .74, h, .66, x+350, y+350)
    t = c.part("talus", "dökülmüş taşlar", R5)
    for i, (x, y, r, h, sd) in enumerate(((-5200,-4500,950,1200,2),(-4000,-5100,560,650,11),(2300,-4600,1050,1400,18),(3700,-5100,600,620,23),(9900,-4300,1000,1250,40))): boulder(t, x, y, 0, r, h, sd, "Dökülmüş taş" if i == 0 else "")
    n = c.part("netting", "kaya tutucu çelik halat", STEEL, steel=True); [n.box("net_post", x-90, x+90, -5900, -5720, 0, 2100, note="Kaya tutucu direk" if x < -9000 else "") for x in (-10400, -5200, 0, 5200, 10400)]; [n.box("net_cable", -10400, 10400, -5850, -5790, z, z+70, note="Çelik halat" if z < 700 else "") for z in (600, 1250, 1900)]
    return c

# ---------- orta
def wagon():
    c = Prop("wagon", "Maden vagonu", MEDIUM, "topple"); t = c.part("track", "travers", WOOD2); r = c.part("rails", "çelik ray", STEEL, steel=True)
    for i in range(4): x = -2700+i*1800; t.box("sleeper", x-130, x+130, -1250, 1250, 0, 180, note="Travers" if i == 0 else "")
    for y in (-720, 720): r.box("track_rail", -3300, 3300, y-60, y+60, 180, 340, note="Çelik ray" if y < 0 else "")
    u = c.part("chassis", "şasi", DARK); [u.box("side_sill", -2350, 2350, y-90, y+90, 780, 1080, note="Şasi kirişi" if y < 0 else "") for y in (-520, 520)]; [u.box("cross_sill", x-110, x+110, -900, 900, 790, 1070) for x in (-2240, -900, 900, 2240)]; [u.box("coupler", *q, -130, 130, 830, 1020, note="Kanca takozu" if q[0] < 0 else "") for q in ((-2750,-2345),(2345,2750))]
    for i, x in enumerate((-1350, 1350)):
        w = c.part("wheels_"+"ab"[i], "tekerler", BLACK); w.py("axle", ngon(75, 6, x, 760), -900, 900, note="Dingil"); [w.py("wheel", ngon(420, 10, x, 760), y-65, y+65, note="Ray tekeri" if y < 0 else "") for y in (-790, 790)]; [w.py("wheel_boss", ngon(170, 6, x, 760), y-110, y+110) for y in (-790, 790)]; c.move("axle_"+"ab"[i], ["wheels_"+"ab"[i]], "spin", (x, 0, 760), (0, 1, 0), 300, 1, "hit")
    b = c.part("tub", "çelik kasa", RUST); b.taper("tub", (-2050,2050,-1000,1000), 1180, (-2500,2500,-1250,1250), 2700, "Çelik cevher kasası"); b.box("tub_neck", -1950, 1950, -900, 900, 1070, 1185)
    k = c.part("tub_ribs", "kasa kaburgaları", DARK); k.box("tub_lip", -2620, 2620, -1370, 1370, 2700, 2860, note="Kasa dudağı")
    for i, x in enumerate((-1500, -500, 500, 1500)):
        for s in (-1, 1): k.px("tub_rib", ccw([(s*960,1200),(s*1080,1200),(s*1340,2705),(s*1210,2705)]), x-70, x+70, note="Kaburga" if i == 0 and s < 0 else "")
    y = c.part("mark", "sarı uyarı bloğu", YELLOW)
    for i in range(4): x = -2350+i*1400; y.py("tub_mark", [(x,2715),(x+330,2715),(x+480,2845),(x+150,2845)], -1395, -1362, note="Dudakta eğik uyarı bloğu" if i == 0 else "")
    o = c.part("ore", "bakır cevheri", TEAL); o2 = c.part("ore_rock", "kızıl cevher", R2)
    slab(o2, "ore_bed", crag(2300, 1120, 9, 7, .1), 2700, 1.0, 3050, .8, note="Cevher yığını"); [boulder(o, x, yy, 2950, rr, h, sd, "Bakır cevheri" if i == 0 else "", 6) for i, (x, yy, rr, h, sd) in enumerate(((-1050,-200,520,620,3),(250,250,600,760,9),(1250,-250,430,500,14)))]; boulder(o2, -250, -450, 2950, 420, 430, 8, "", 6); boulder(o2, 1000, 480, 2950, 380, 420, 17, "", 6)
    h = c.part("brake", "el freni çarkı", STEEL, steel=True); h.box("brake_post", 2420, 2500, -40, 40, 1000, 3150, note="Fren kolu"); h.cyl("brake_wheel", 330, 3150, 3220, 8, 2460, 0, note="El freni çarkı"); return c

def watertank():
    c = Prop("watertank", "Su deposu", MEDIUM, "break"); Z = 4700
    f = c.part("legs", "ahşap ayaklar", WOOD2); o = "Eğik ayak"
    for x in (-1, 1):
        for y in (-1, 1): strut(f, "leg", (x*1950, y*1950, 250), (x*1450, y*1450, Z-400), 340, note=o); o = ""
    s = c.part("pads", "beton pabuçlar", CONC2); [s.box("pad", x-420, x+420, y-420, y+420, 0, 250, note="Beton pabuç" if x < 0 and y < 0 else "") for x in (-1950, 1950) for y in (-1950, 1950)]
    b = c.part("braces", "çaprazlar", WOOD)
    for y in (-1, 1): bary(b, "brace", (-1850,700), (1520,Z-600), 220, y*1760-70, y*1760+70, "Ayak çaprazı" if y < 0 else ""); bary(b, "brace", (1850,700), (-1520,Z-600), 220, y*1610-60, y*1610+60)
    for x in (-1, 1): barx(b, "side_brace", (-1850,700), (1520,Z-600), 220, x*1760-70, x*1760+70)
    d = c.part("deck", "taşıyıcı döşeme", WOOD3); [d.box("deck_beam", -2300, 2300, y-170, y+170, Z-400, Z-60, note="Döşeme kirişi" if y < -1000 else "") for y in (-1450, 0, 1450)]; d.box("deck_top", -2450, 2450, -2450, 2450, Z-60, Z+120, note="Döşeme")
    t = c.part("barrel", "ahşap fıçı gövde", WOOD); t.cone("barrel", 2150, Z+120, 2050, Z+3700, 12, note="Ahşap fıçı gövde")
    h = c.part("hoops", "çelik çemberler", DARK); [h.cyl("hoop", r, z, z+150, 12, note="Çelik çember" if i == 0 else "") for i, (z, r) in enumerate(((Z+400,2195),(Z+1350,2170),(Z+2300,2145),(Z+3250,2118)))]
    r = c.part("roof", "sac çatı", RUST); r.cone("roof", 2500, Z+3700, 350, Z+5000, 12, note="Sac çatı"); r2 = c.part("vent", "havalandırma", DARK); r2.cyl("vent", 260, Z+4900, Z+5250, 8, note="Havalandırma"); r2.cone("vent_cap", 420, Z+5250, 120, Z+5500, 8)
    g = c.part("gauge", "seviye göstergesi", WHITE); g.box("gauge_board", -300, 300, -2330, -2090, Z+700, Z+3100, note="Seviye levhası"); gm = c.part("gauge_marks", "seviye çizgileri", BLACK); [gm.box("gauge_mark", -270, -30, -2360, -2320, z, z+110, note="Seviye çizgisi" if i == 0 else "") for i, z in enumerate(range(Z+850, Z+3000, 420))]
    gp = c.part("pointer", "seviye iğnesi", RED); gp.box("pointer", -20, 340, -2390, -2325, Z+1950, Z+2110, note="Seviye iğnesi"); c.move("pointer", ["pointer"], "slide", (160, -2360, Z+2030), (0, 0, 1), 700, .15)
    p = c.part("riser", "besleme borusu", STEEL, steel=True); p.cyl("riser", 190, 0, Z-50, 8, note="Besleme borusu"); p.box("ladder_side", 2470, 2550, -330, -260, 0, Z+3900, note="Merdiven"); p.box("ladder_side", 2470, 2550, 260, 330, 0, Z+3900); [p.box("rung", 2480, 2540, -270, 270, z, z+60) for z in range(500, Z+3700, 800)]
    e = c.part("spout", "indirme oluğu", TEAL); X = [(-2050,Z+650),(-2050,Z+1000),(-4100,Z+350),(-4350,Z-150),(-4100,Z-100)]
    e.px("spout", ccw(X), 700, 1080, note="Olaylarda inen oluk"); c.move("spout_drop", ["spout"], "hinge", (890, -2100, Z+820), (1, 0, 0), 28, 1, "event"); return c

def balance():
    c = Prop("balance", "Denge taşı", MEDIUM, "topple"); q = crag(1900, 1600, 8, 33, .28); w = crag(3300, 2100, 7, 47, .3); w2 = crag(3100, 2000, 7, 52, .28)
    a = c.part("pedestal", "kaide", R1); slab(a, "pedestal", q, 0, 1.6, 900, 1.42, note="Kaya kaide"); b = c.part("pedestal_red", "kızıl kaide", R2); slab(b, "pedestal_red", q, 900, 1.2, 2100, .98, 150, 0, "Kızıl kaide"); s = c.part("neck", "kum taşı boyun", R4); slab(s, "neck_band", q, 2100, 1.05, 2400, 1.0, 50, 0, "Kum taşı boyun"); slab(b, "neck_top", q, 2400, .72, 3300, .5, 250, 50)
    t = c.part("top_low", "denge taşı altı", R5); slab(t, "top_low", w, 3300, .55, 4000, .98, 500, 0, "Denge taşının altı"); m = c.part("top_band", "denge taşı bandı", R4); slab(m, "top_band", w, 4000, 1.03, 4330, 1.0, 500, 0, "Kum taşı bandı"); u = c.part("top_red", "denge taşı", R2); slab(u, "top_red", w2, 4330, 1.0, 5900, .92, 350, 60, "Denge taşı"); v = c.part("top_cap", "denge taşı başlığı", R3); slab(v, "top_cap", w, 5900, .8, 6700, .7, 0, 100, "Turuncu üst katman")
    c.move("boulder", ["top_low", "top_band", "top_red", "top_cap"], "swing", (250, 0, 3300), (0, 1, 0), 2, .35)
    f = c.part("fallen", "düşmüş taşlar", R5); [boulder(f, x, y, 0, r, h, sd, "Düşmüş taş" if i == 0 else "") for i, (x, y, r, h, sd) in enumerate(((-3500,-800,850,900,1),(2700,-2000,600,560,6),(3500,700,1000,1100,13),(-2200,-2300,420,400,19)))]
    return c

def deadtree():
    c = Prop("deadtree", "Kuru ağaç", MEDIUM, "topple"); t = c.part("trunk", "gövde", "#8A6A50"); b = c.part("branches", "ana dallar", BLEACH); w = c.part("twigs", "ince dallar", "#CDBBA2")
    limb(t, "trunk_foot", (0,0,0), (60,0,500), 760, 520, 7, "Kök boğazı"); limb(t, "trunk_low", (60,0,500), (330,80,2300), 520, 400, 7, "Bükülen gövde"); limb(t, "trunk_mid", (330,80,2300), (-60,140,4000), 400, 300, 7); limb(t, "trunk_up", (-60,140,4000), (240,60,5600), 300, 180, 7)
    for i, (x, y) in enumerate(((1150,-300),(-1000,-650),(-600,900),(700,850))): limb(t, "root", (x, y, 0), (x*.28, y*.28, 620), 190, 260, 5, "Kök" if i == 0 else "")
    B = [((300,80,2250),(1900,-400,3300),230,150),((1900,-400,3300),(2600,-300,4700),150,85),((60,120,3300),(-1700,-200,4300),220,140),((-1700,-200,4300),(-2200,200,5900),140,75),((-60,140,4000),(900,1300,5200),190,105),((240,60,5600),(-600,-100,7200),170,70),((240,60,5600),(1200,-200,6900),160,65)]
    for i, (p, q, r0, r1) in enumerate(B): limb(b, "branch", p, q, r0, r1, 6, "Ana dal" if i == 0 else "")
    T = [((1900,-400,3300),(3300,-700,3900),100,40),((2600,-300,4700),(3300,-100,5500),75,30),((2600,-300,4700),(2200,-700,5600),70,30),((-1700,-200,4300),(-3000,-500,4900),95,35),((-2200,200,5900),(-3000,100,6700),65,28),((-2200,200,5900),(-1700,500,6800),65,28),((900,1300,5200),(1800,1700,6200),90,35),((900,1300,5200),(400,1900,6100),80,32),((-600,-100,7200),(-1200,-200,8000),62,26),((-600,-100,7200),(-200,200,8100),60,26),((1200,-200,6900),(1900,-300,7600),58,26)]
    for i, (p, q, r0, r1) in enumerate(T): limb(w, "twig", p, q, r0, r1, 5, "İnce dal" if i == 0 else "")
    c.move("crown", ["twigs"], "swing", (0, 0, 3000), (0, 1, 0), .8, .4)
    g = c.part("ground", "kaya dip", R2); boulder(g, -1500, -500, 0, 620, 560, 4, "Dipteki kaya"); boulder(g, 1500, 600, 0, 750, 700, 15); g2 = c.part("scar", "kırık dal yüzü", "#D9A066"); limb(g2, "stub", (390,-300,1500), (560,-720,1720), 170, 150, 6, "Kırılmış dal"); return c

def shelter():
    c = Prop("shelter", "Kamp sundurması", MEDIUM, "break"); p = c.part("poles", "direkler", DARK, steel=True)
    for x in (-2900, 0, 2900): p.box("front_pole", x-55, x+55, -1755, -1645, 0, 3140, note="Ön direk" if x < 0 else ""); p.box("back_pole", x-55, x+55, 1645, 1755, 0, 2350); p.px("rafter", ccw([(-1750,3130),(-1750,3230),(1750,2430),(1750,2330)]), x-45, x+45)
    [p.box("purlin", -2950, 2950, y-45, y+45, z, z+90) for y, z in ((-1700,3140),(1700,2350))]
    r = c.part("roof", "kızıl branda", R2); r2 = c.part("roof_bands", "kum rengi branda", R4)
    for i in range(6): x = -3300+i*1100; (r2 if i % 2 else r).px("canvas", ccw([(-2250,3345),(-2250,3400),(2050,2420),(2050,2365)]), x+4, x+1096, note="Gergin branda" if i < 2 else ""); (r2 if i % 2 else r).box("valance", x+4, x+1096, -2290, -2240, 3080, 3400, note="Sarkan kenar" if i < 2 else "")
    c.move("canopy", ["roof", "roof_bands"], "swing", (0, 0, 2800), (0, 1, 0), 1.2, .6)
    k = c.part("side_cloth", "yan perde", TEAL); k.px("side_cloth", ccw([(-1500,250),(-1500,3000),(1600,2300),(1600,250)]), 2960, 3010, note="Rüzgârda oynayan yan perde"); c.move("side_flap", ["side_cloth"], "swing", (2985, 0, 2900), (0, 1, 0), 5, .5)
    t = c.part("table", "çalışma masası", WOOD); t.box("table_top", -2500, -300, -900, 300, 900, 980, note="Çalışma masası"); [t.box("table_leg", x-45, x+45, y-45, y+45, 0, 905) for x in (-2400, -400) for y in (-800, 200)]
    m = c.part("gear", "telsiz ve ekran", BLACK); m.box("radio", -2300, -1650, -400, 0, 980, 1330, note="Telsiz"); m.box("radio_mast", -2230, -2190, -60, -20, 1320, 2150); m.px("laptop", ccw([(-250,985),(-250,1035),(80,1035),(180,1420),(215,1410),(110,985)]), -1300, -700, note="Süre bilgisayarı")
    l = c.part("map", "rota haritası", WHITE); l.box("map_board", -2500, -400, 1560, 1630, 1050, 2150, note="Rota panosu"); a = c.part("route", "rota çizgisi", RED); [bary(a, "route", u, v, 90, 1530, 1565, "Rota çizgisi" if i == 0 else "") for i, (u, v) in enumerate((((-2300,1250),(-1800,1850)),((-1800,1850),(-1200,1450)),((-1200,1450),(-600,1950))))]
    b = c.part("crates", "malzeme sandıkları", WOOD2); b.box("crate", 700, 1900, 200, 1200, 0, 800, note="Malzeme sandığı"); b.box("crate", 1000, 1800, 300, 1050, 810, 1400); b.box("crate", 1950, 2750, -300, 700, 0, 650); bb = c.part("crate_bands", "sandık kuşakları", YELLOW); bb.box("crate_band", 690, 1910, 190, 1210, 330, 470, note="Sarı kuşak"); bb.box("crate_band", 990, 1810, 290, 1060, 1050, 1160)
    e = c.part("cooler", "su bidonları", TEAL2); [e.cyl("water_can", 220, 0, 720, 8, x, -1000, note="Su bidonu" if x < 1400 else "") for x in (1250, 1800)]; h = c.part("lamp", "asılı fener", LAMP); h.cyl("lamp", 130, 2560, 2860, 6, -1300, -300, note="Asılı fener"); p.box("lamp_hook", -1315, -1285, -315, -285, 2850, 2960); c.move("lamp", ["lamp"], "swing", (-1300, -300, 2950), (1, 0, 0), 8, .7); return c

# ---------- küçük
def telegraph():
    c = Prop("telegraph", "Telgraf direği", SMALL, "topple"); p = c.part("pole", "ahşap direk", WOOD2); p.cone("pole", 190, 0, 125, 8200, 7, note="Ahşap direk"); p.cone("pole_cap", 150, 8200, 30, 8350, 7)
    a = c.part("arms", "çapraz kollar", WOOD); [a.box("cross_arm", -w, w, -260, -110, z, z+190, note="Çapraz kol" if z > 7400 else "") for z, w in ((7450,1500),(6550,1250))]; [bary(a, "arm_brace", (s*1000, 7480), (0, 6980), 80, -240, -160) for s in (-1, 1)]
    n = c.part("insulators", "cam izolatörler", TEAL); [n.cone("insulator", 95, z, 60, z+230, 6, x, -185, note="Cam izolatör" if i == 0 else "") for i, (x, z) in enumerate(((-1350,7640),(-650,7640),(650,7640),(1350,7640),(-1080,6740),(1080,6740)))]
    w = c.part("wires", "kopuk teller", DARK, steel=True); [w.px("wire", ccw([(-185,z),(-185,z+40),(-900,z-190),(-1500,z-900),(-1500,z-960),(-930,z-240)]), x-18, x+18, note="Sarkan tel" if i == 0 else "") for i, (x, z) in enumerate(((-1350,7700),(1080,6800)))]; c.move("wires", ["wires"], "swing", (0, -185, 7300), (1, 0, 0), 3, .6)
    s = c.part("steps", "basamak ve kuşak", STEEL, steel=True); [s.box("step", -330, 330, -30, 30, z, z+50, note="Tırmanma basamağı" if z < 2300 else "") for z in (2200, 3300, 4400, 5500)]; b = c.part("band", "sarı uyarı kuşağı", YELLOW); b.cyl("band", 205, 1000, 1500, 7, note="Uyarı kuşağı"); return c

def fence():
    c = Prop("fence", "Ahşap korkuluk", SMALL, "break"); p = c.part("posts", "direkler", WOOD2)
    for i, x in enumerate((-2900, -970, 970, 2900)): p.box("post", x-120, x+120, -110, 130, 0, 1250, note="Ahşap direk" if i == 0 else ""); p.taper("post_top", (x-120,x+120,-110,130), 1250, (x-60,x+60,-50,70), 1350)
    r = c.part("planks", "yatay kalaslar", WOOD)
    for i, z in enumerate((380, 830)):
        for x0, x1 in ((-3150,-980),(-960,960),(980,3150)):
            if (i, x0) != (1, 980): r.box("plank", x0, x1, -190, -112, z, z+240, note="Yatay kalas" if i == 0 and x0 < -3000 else "")
    bary(r, "loose_plank", (940, 950), (3050, 560), 230, -285, -195, "Gevşemiş kalas")
    b = c.part("bolts", "cıvata levhaları", DARK); [b.box("bolt_plate", x-70, x+70, -225, -185, z+50, z+190, note="Cıvata levhası" if i == 0 else "") for i, (x, z) in enumerate(((-2900,830),(-970,830),(970,380),(2900,380)))]
    m = c.part("reflectors", "reflektörler", RED); [m.box("reflector", x-90, x+90, -128, -108, 1100, 1220, note="Reflektör" if x < -2000 else "") for x in (-2900, -970, 970, 2900)]; return c

def rock():
    c = Prop("rock", "Kaya", SMALL, "break"); L = c.part("low", "koyu taban", R1); M = c.part("mid", "kızıl orta", R2); T = c.part("top", "turuncu üst", R3); S = c.part("band", "kum taşı bandı", R4)
    q = crag(1200, 1000, 8, 51, .16); slab(L, "rock_low", q, 0, .95, 520, 1.05, -300, 100, "Kaya tabanı"); slab(S, "rock_band", q, 520, 1.0, 660, .99, -300, 100, "Kum taşı bandı"); slab(M, "rock_mid", q, 660, .96, 1350, .8, -300, 100, "Kızıl katman"); slab(T, "rock_top", q, 1350, .84, 1800, .45, -300, 100, "Üst katman")
    q2 = crag(700, 640, 7, 62, .14); slab(L, "side_low", q2, 0, 1, 400, .98, 1150, -350); slab(M, "side_top", q2, 400, .92, 950, .5, 1150, -350); boulder(M, -1350, -900, 0, 430, 480, 71, "", 6); boulder(T, 500, -1100, 0, 300, 330, 77, "", 6); return c

def fuelstack():
    c = Prop("fuelstack", "Yakıt bidonu yığını", SMALL, "burst")   # büyük olay: parlar
    w = c.part("pallet", "ahşap palet", WOOD); [w.box("pallet_slat", -1150, 1150, y-170, y+170, 110, 170, note="Palet tahtası" if y < -300 else "") for y in (-480, 0, 480)]; [w.box("pallet_block", x-90, x+90, -640, 640, 0, 108) for x in (-1000, 1000)]
    A = ((-680,-200),(0,-200),(680,-200)); r = c.part("drums", "kızıl variller", RED); [r.cyl("drum", 300, 170, 1050, 8, x, y, note="Yakıt varili" if i == 0 else "") for i, (x, y) in enumerate(A)]; r.cyl("drum_top", 300, 1052, 1930, 8, -340, -120)
    b = c.part("bands", "beyaz kuşaklar", WHITE); [b.cyl("band", 316, 520, 700, 8, x, y, note="Beyaz kuşak" if i == 0 else "") for i, (x, y) in enumerate(A)]; b.cyl("band", 316, 1400, 1580, 8, -340, -120)
    j = c.part("cans", "yakıt bidonları", YELLOW); [j.px("fuel_can", ccw([(-420,z),(80,z),(80,z+430),(-30,z+560),(-420,z+560)]), x, x+210, note="Yakıt bidonu" if i == 0 else "") for i, (x, z) in enumerate(((180,1054),(450,1054)))]; j.px("fuel_can", ccw([(-330,0),(170,0),(170,430),(60,560),(-330,560)]), 1250, 1460)
    k = c.part("caps", "kapaklar", BLACK); [k.box("can_cap", x+60, x+150, y-60, y+40, z+540, z+620, note="Kapak" if i == 0 else "") for i, (x, y, z) in enumerate(((180,-280,1054),(450,-280,1054),(1250,-190,0)))]; k.cyl("drum_cap", 70, 1930, 1980, 6, -200, -120); return c

def sign():
    c = Prop("sign", "Uyarı levhası", SMALL, "topple"); p = c.part("posts", "ahşap direkler", WOOD2); [p.box("post", x-85, x+85, -60, 110, 0, 3300, note="Ahşap direk" if x < 0 else "") for x in (-560, 560)]; [p.box("cross", -700, 700, 111, 180, z, z+160) for z in (1500, 2900)]
    d = lambda k: [(0,2450-k),(k,2450),(0,2450+k),(-k,2450)]; b = c.part("edge", "siyah çerçeve", BLACK); b.py("edge", d(1180), -130, -62, note="Siyah çerçeve"); y = c.part("panel", "sarı levha", YELLOW); y.py("panel", d(1060), -170, -128, note="Sarı uyarı levhası")
    s = c.part("symbol", "düşen kaya simgesi", BLACK); s.py("slope", [(-570,2030),(-60,2030),(-570,2880)], -205, -168, note="Yamaç simgesi"); [s.py("falling_rock", ngon(r, 6, x, z), -205, -168, note="Düşen kaya simgesi" if i == 0 else "") for i, (x, z, r) in enumerate(((-60,2760,120),(190,2440,150),(330,2090,110)))]
    r = c.part("reflector", "alt reflektör levhası", WHITE); r.box("lower_board", -700, 700, -110, -62, 880, 1180, note="Alt levha"); q = c.part("stripes", "eğik şeritler", RED); [q.py("stripe", [(x,890),(x+190,890),(x+350,1170),(x+160,1170)], -135, -108, note="Eğik şerit" if x < -500 else "") for x in (-640, -200, 240)]
    l = c.part("lamp", "yanıp sönen lamba", "#FFB52E"); [l.py("lamp", ngon(150, 8, x, 3470), -150, 40, note="Uyarı lambası" if x < 0 else "") for x in (-560, 560)]; c.move("lamp", ["lamp"], "pulse", (0, -50, 3470), (0, 1, 0), .06, 1.8)
    g = c.part("ballast", "taş ağırlık", R5); [boulder(g, x, 0, 0, 380, 420, sd, "Dip taşı" if x < 0 else "", 6) for x, sd in ((-560,3),(560,8))]; return c

def gravel():
    c = Prop("gravel", "Çakıl yığını", SMALL, "break"); q = crag(1900, 1500, 9, 81, .14); q2 = crag(1000, 900, 8, 88, .14)
    a = c.part("heap", "çakıl yığını", R4); slab(a, "heap_low", q, 0, 1, 550, .74, note="Çakıl yığını"); b = c.part("heap_top", "taze çakıl", "#D9915A"); slab(b, "heap_mid", q, 550, .7, 1100, .4, note="Taze çakıl"); slab(b, "heap_tip", q, 1100, .36, 1400, .1); slab(a, "heap_side", q2, 0, 1, 640, .25, 1700, 500)
    s = c.part("stones", "iri taşlar", R5); [boulder(s, x, y, z, r, h, sd, "İri taş" if i == 0 else "", 5) for i, (x, y, z, r, h, sd) in enumerate(((-1500,-900,0,270,300,2),(-500,-1300,0,210,220,5),(900,-1150,0,250,260,9),(-700,-500,560,230,300,13)))]
    w = c.part("barrier", "uyarı kalası", WHITE); w.box("barrier_plank", -1100, 1100, -1780, -1700, 620, 860, note="Uyarı kalası"); d = c.part("stripes", "eğik şeritler", RED); [d.py("stripe", [(x,628),(x+220,628),(x+360,852),(x+140,852)], -1805, -1778, note="Eğik şerit" if x < -900 else "") for x in (-1020, -420, 180, 720)]
    k = c.part("stand", "çelik ayak", DARK, steel=True); [k.px("stand", ccw([(-2000,0),(-1920,0),(-1740,700),(-1560,0),(-1480,0),(-1700,900),(-1780,900)]), x-30, x+30, note="Katlanır ayak" if x < 0 else "") for x in (-850, 850)]; return c

ALL = [dam, truss, trestle, hoodoo, cliff, wagon, watertank, balance, deadtree, shelter, telegraph, fence, rock, fuelstack, sign, gravel]
PLACES = {"dam": (0, 56000), "truss": (26000, 56000), "trestle": (-31000, 56000), "hoodoo": (-41000, 38000), "cliff": (-20000, 36000), "wagon": (-1500, 36000), "watertank": (7000, 36000), "balance": (15500, 36000), "deadtree": (23500, 36000), "shelter": (32000, 36000),
          "telegraph": (-14000, 23000), "fence": (-8000, 23000), "rock": (-2000, 23000), "fuelstack": (3000, 23000), "sign": (7500, 23000), "gravel": (12500, 23000)}
if __name__ == "__main__": main(ALL, "Kanyon çevresi", PLACES)
