import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
LEAF, WOOD, PINE, SKY, AMBER = "#5FAE4A", "#8A5A33", "#3E6B3A", "#CFEFC2", "#FFB02E"
LIME, BARK, PLANK, CORE, MOSS = "#8CCB52", "#6B4529", "#B9824C", "#F0C284", "#79A84A"
STONE, SLATE, CREAM, RED, DARK = "#93A08F", "#6F7C70", "#F5E7C6", "#D9482F", "#33291F"
WATER, FOAM, ROPE = "#4DB9D6", "#E4F8F4", "#D8BE8A"

def scaled(unit, r, cx=0, cy=0):
    """Birim şekil 3, yarıçap ve merkez 2 basamak: ölçekli iki kesit tam paralel kalır, yüzler bükülmez."""
    r, cx, cy = round(r, 2), round(cx, 2), round(cy, 2); return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in unit]
def rough(radii, sx=1, sy=1, ph=0.0):
    n = len(radii); return [(sx*k*math.cos(2*math.pi*(i+ph)/n), sy*k*math.sin(2*math.pi*(i+ph)/n)) for i, k in enumerate(radii)]
ROCK = rough((1, .88, 1.06, .9, 1.02, .84, 1.05), 1.1, .9)
def blob(p, cx, cy, z, r, h, k=7, ph=0.0, note="", n="leaves"):
    """Yaprak topağı: üç halkalı, tepesi basık düz yüzeyli top."""
    u = [(math.cos(2*math.pi*(i+ph)/k), math.sin(2*math.pi*(i+ph)/k)) for i in range(k)]
    q = [(0, .58), (.34, 1), (.68, .84), (1, .36)]
    for i in range(3): p.loft(n, f"xy({z+h*q[i][0]:g})", scaled(u, r*q[i][1], cx, cy), f"xy({z+h*q[i+1][0]:g})", scaled(u, r*q[i+1][1], cx, cy), note=note if i == 0 else "")
def strut(p, n, a, b, w, w2=None, note=""):
    """İki nokta arasında eğik kare kesitli çıta; w2 verilirse uca doğru incelir."""
    q = lambda c, w: box2(c[0]-w/2, c[0]+w/2, c[1]-w/2, c[1]+w/2)
    p.loft(n, f"xy({a[2]:g})", q(a, w), f"xy({b[2]:g})", q(b, w2 or w), note=note)
def bar(p, n, a, b, w, lo, hi, axis="y", note=""):
    """Bir düzlemde iki nokta arasında çubuk; axis = kalınlık yönü."""
    dx, dz = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dz); ex, ez = -dz/L*w/2, dx/L*w/2
    q = [(a[0]-ex, a[1]-ez), (b[0]-ex, b[1]-ez), (b[0]+ex, b[1]+ez), (a[0]+ex, a[1]+ez)]
    (p.py if axis == "y" else p.px)(n, q, lo, hi, note=note)
def stones(c, spots, col=STONE, name="stones"):
    p = c.part(name, "dipteki taşlar", col)
    for i, (x, y, r, h) in enumerate(spots): p.loft("stone", "xy(0)", scaled(ROCK, r, x, y), f"xy({h:g})", scaled(ROCK, r*.6, x, y), note="Taş" if i == 0 else "")
def grass(c, r, h=160, sx=1, sy=1, k=9):
    u = [(sx*math.cos(2*math.pi*(i+.5)/k), sy*math.sin(2*math.pi*(i+.5)/k)) for i in range(k)]
    c.part("grass", "dipteki çimen", MOSS).loft("grass", "xy(0)", scaled(u, r), f"xy({h:g})", scaled(u, r*.8), note="Çimen tümseği")

def giant():
    c = Prop("giant", "Dev ağaç", HERO, "topple")
    s = c.part("stump", "kütükte kalan dip", BARK); s.cone("stump", 2150, 0, 1500, 1700, 9, note="Devrilince yerde kalan dip")
    for i in range(7):
        t = 2*math.pi*(i+.25)/7; C, S = math.cos(t), math.sin(t); R = 3900 if i % 2 else 3300
        u = [(d*C-w*S, d*S+w*C) for d, w in ((.38, -.13), (.38, .13), (-.38, .13), (-.38, -.13))]
        s.loft("root", "xy(0)", scaled(u, R, R*.62*C, R*.62*S), "xy(1500)", scaled(u, R*.4, 1250*C, 1250*S), note="Yere yayılan kök" if i == 0 else "")
    k = c.part("core", "kırılınca görünen öz", CORE); k.cone("core", 1330, 1500, 1180, 1960, 9, note="Kırık yüzeydeki açık renk odun")
    for x, y, h in ((-600, 200, 2500), (250, -500, 2350), (500, 450, 2650), (-100, 700, 2300)): k.cone("splinter", 330, 1900, 40, h, 4, x, y)
    m = c.part("moss", "yosun ve mantarlar", MOSS)
    for x, y, r in ((-2700, -1900, 900), (2600, -1500, 700), (600, 2900, 900)): blob(m, x, y, 0, r, 420, 6, note="Kökler arası yosun" if r == 900 and x < 0 else "")
    t = c.part("trunk", "devrilen gövde", BARK)
    t.cone("trunk", 1500, 1720, 1130, 5200, 9, note="Ana gövde"); t.cone("trunk", 1130, 5200, 950, 9200, 9)
    for a, b, w, w2 in (((-500, 0, 6000), (-4300, -300, 10200), 1050, 520), ((500, 100, 6600), (4400, -200, 10600), 1000, 500), ((0, 300, 7800), (900, 2700, 11500), 900, 500), ((0, -300, 7600), (-700, -2700, 10800), 800, 420)):
        strut(t, "branch", a, b, w, w2, "Kalın dal" if a[0] == -500 else "")
    g = c.part("strips", "gövdedeki açık şeritler", WOOD)
    for i, (z0, z1) in enumerate(((1900, 5000), (2500, 5600), (2100, 4700), (2900, 6100), (2000, 5200))):
        a = 2*math.pi*(i+.5)/5; f = lambda z: 1500-(z-1720)*.106-60
        strut(g, "strip", (f(z0)*math.cos(a), f(z0)*math.sin(a), z0), (f(z1)*math.cos(a), f(z1)*math.sin(a), z1), 330, 190, "Kabuk damarı" if i == 0 else "")
    h = c.part("hollow", "ağaç kovuğu", DARK); h.py("hollow", scaled(rough((1, .95, 1, .95, 1, .95), .62, 1), 640, 0, 3550), -1420, -900, note="Baykuş kovuğu")
    e = c.part("eyes", "kovuktaki gözler", AMBER)
    for x in (-150, 150): e.py("eye", ngon(95, 6, x, 3650), -1465, -1400, note="Parlayan göz" if x < 0 else "")
    L = c.part("crown_low", "alt taç", PINE)
    for i, (x, y, z, r, q) in enumerate(((-4600, -200, 8900, 2700, 3300), (4700, 0, 9300, 2600, 3200), (-600, -3000, 9500, 2500, 3000), (1000, 3000, 9900, 2700, 3300))): blob(L, x, y, z, r, q, 8, .2*i, "Koyu alt yapraklar" if i == 0 else "")
    M = c.part("crown_mid", "orta taç", LEAF)
    for i, (x, y, z, r, q) in enumerate(((-2700, -900, 11000, 3000, 3500), (2700, -700, 11300, 3100, 3500), (0, 1900, 11600, 3000, 3600))): blob(M, x, y, z, r, q, 8, .3*i, "Orta yapraklar" if i == 0 else "")
    T = c.part("crown_top", "tepe", LIME)
    for i, (x, y, z, r, q) in enumerate(((100, -200, 13200, 2900, 3300), (-3300, -1500, 13500, 1500, 1500), (3500, -1300, 13800, 1450, 1500))): blob(T, x, y, z, r, q, 8, .15*i, "Güneş alan tepe" if i == 0 else "")
    v = c.part("vines", "sarkan sarmaşık", MOSS)
    for i, (x, y, z0, z1) in enumerate(((-5300, -1300, 6500, 9800), (-3600, -1500, 7300, 9800), (4100, -1500, 6900, 10200), (5700, -900, 7600, 10200), (300, -3900, 7700, 10200))):
        strut(v, "vine", (x, y, z0), (x, y, z1), 90, 150, "Sarmaşık" if i == 0 else ""); v.cone("leaf", 60, z0-350, 260, z0+60, 5, x, y)
    c.move("tree", ["trunk", "strips", "hollow", "eyes", "crown_low", "crown_mid", "crown_top", "vines"], "hinge", (0, -1300, 1750), (1, 0, 0), 86, trigger="event")
    return c

def ropebridge():
    c = Prop("ropebridge", "Asma köprü kemeri", BIG, "break")
    X = 9000
    p = c.part("posts", "kule direkleri", WOOD)
    for s in (-1, 1):
        for y in (-1, 1):
            strut(p, "post", (s*(X-200), y*1500, 0), (s*(X-200), y*1050, 10600), 620, 420, "Kalın direk" if s < 0 and y < 0 else "")
        p.box("tie", s*(X-200)-190, s*(X-200)+190, -1750, 1750, 9600, 9950, note="Üst bağlama kirişi" if s < 0 else "")
        for a, b in ((-1, 1), (1, -1)): bar(p, "brace", (a*1350, 1100), (b*1230, 6300), 260, s*(X-200)-(110 if a < 0 else -10), s*(X-200)+(-10 if a < 0 else 110), "x", "Çapraz destek" if s < 0 and a < 0 else "")
    f = c.part("platforms", "köprü başı sekisi", PLANK)
    for s in (-1, 1): f.box("platform", min(s*(X-1300), s*(X+1300)), max(s*(X-1300), s*(X+1300)), -1900, 1900, 7050, 7350, note="Köprü başı" if s < 0 else "")
    r = c.part("roofs", "kule çatıları", RED)
    for s in (-1, 1): r.taper("roof", (s*(X-200)-1500, s*(X-200)+1500, -2100, 2100), 10450, (s*(X-200)-250, s*(X-200)+250, -900, 900), 12300, "Kırma çatı" if s < 0 else "")
    sag = lambda x, lo, hi: lo+(hi-lo)*(x/7700)**2
    xs = [-7700+15400*i/10 for i in range(11)]
    d = c.part("planks", "sallanan döşeme", PLANK); R = c.part("ropes", "halatlar", ROPE)
    for i in range(10):
        a, b = xs[i], xs[i+1]; za, zb = sag(a, 6720, 7180), sag(b, 6720, 7180); g = 90
        bar(d, "plank", (a+g, za+(zb-za)*g/1540), (b-g, zb-(zb-za)*g/1540), 170, -1000, 1000, note="Döşeme tahtası" if i == 0 else "")
    ys = [-8700]+[-7700+15400*i/6 for i in range(1, 6)]+[8700]
    for y in (-1, 1):
        for i in range(6): bar(R, "handrail", (ys[i], sag(ys[i], 7800, 9600)), (ys[i+1], sag(ys[i+1], 7800, 9600)), 150, min(y*940, y*1060), max(y*940, y*1060), note="El halatı" if i == 0 and y < 0 else "")
        for x in ys[1:-1]: R.box("hanger", x-45, x+45, min(y*950, y*1050), max(y*950, y*1050), sag(x, 6720, 7180)-60, sag(x, 7800, 9600)-60, note="Askı halatı" if x == ys[1] and y < 0 else "")
    l = c.part("lanterns", "ışıklı fenerler", AMBER); lc = c.part("caps", "fener başlıkları", DARK)
    for i, x in enumerate((-5133, 0, 5133)):
        z = sag(x, 7800, 9600)-130
        l.cone("lantern", 150, z-620, 240, z-120, 6, x, -1230, "Fener" if i == 0 else ""); lc.cone("lantern_cap", 290, z-130, 90, z+100, 6, x, -1230, "Fener kapağı" if i == 0 else "")
    stones(c, [(s*(X-200+dx), y, q, h) for s in (-1, 1) for dx, y, q, h in ((0, -1500, 900, 750), (0, 1500, 900, 750))])
    c.move("deck", ["planks", "ropes", "lanterns", "caps"], "swing", (0, 0, 9600), (1, 0, 0), 4, .35)
    return c

def ring(p, n, r, w, y0, y1, cx, cz, k=12, note=""):
    """Dik çember: iki yarım halka."""
    o = [(cx+r*math.cos(2*math.pi*i/k), cz+r*math.sin(2*math.pi*i/k)) for i in range(k+1)]; q = [(cx+(r-w)*math.cos(2*math.pi*i/k), cz+(r-w)*math.sin(2*math.pi*i/k)) for i in range(k+1)]
    h = k//2; p.py(n, o[:h+1]+q[:h+1][::-1], y0, y1, note=note); p.py(n, o[h:]+q[h:][::-1], y0, y1)

def mill():
    c = Prop("mill", "Değirmen", BIG, "break")
    b = c.part("footing", "taş zemin katı", STONE); b.taper("footing", (-2700, 3300, -2300, 2700), 0, (-2500, 3100, -2100, 2500), 2500, "Taş zemin katı")
    w = c.part("walls", "üst kat", CREAM); w.py("walls", [(-2650, 2450), (3250, 2450), (3250, 5000), (300, 7350), (-2650, 5000)], -2300, 2650, note="Sıvalı üst kat")
    t = c.part("timber", "ahşap çatkı", BARK)
    t.box("sill", -2760, 3360, -2420, 2770, 2350, 2650, note="Kat kirişi")
    for x in (-2600, 3200): t.box("corner", x-160, x+160, -2420, 2770, 2600, 4950, note="Köşe dikmesi" if x < 0 else "")
    bar(t, "tie", (-2650, 4850), (3250, 4850), 240, -2420, 2770, note="Alın kirişi"); t.box("king_post", 190, 410, -2415, 2765, 4900, 7000, note="Orta dikme")
    r = c.part("roof", "saman çatı", AMBER)
    z = lambda x: 7900-.8*abs(x-300)
    r.py("roof", [(-3550, z(-3550)-520), (300, 7380), (4150, z(4150)-520), (4150, z(4150)), (300, 7900), (-3550, z(-3550))], -3000, 3300, note="Kalın saman çatı")
    r2 = c.part("ridge", "çatı sırtı", WOOD); r2.py("ridge", [(-250, 7560), (300, 8130), (850, 7560), (300, 7760)], -3120, 3420, note="Sırt örtüsü")
    k = c.part("chimney", "baca", SLATE); k.box("chimney", 1750, 2550, 700, 1500, 5600, 8600, note="Taş baca"); k.box("chimney_top", 1640, 2660, 590, 1610, 8450, 8750)
    d = c.part("door", "kapı", RED); d.py("door", [(1500, 0), (2600, 0), (2600, 1650), (2350, 2050), (1750, 2050), (1500, 1650)], -2400, -1900, note="Kemerli kapı")
    g = c.part("windows", "ışıklı pencereler", "#FFD98A")
    for x in (1500, 2350): g.box("window", x-300, x+300, -2390, 2740, 3250, 4250, note="Işıklı pencere" if x == 1500 else "")
    cx, cz = -1500, 2450
    q = c.part("wheel", "su çarkı", WOOD)
    for i, (a, e) in enumerate(((-3750, -3570), (-2830, -2650))): ring(q, "rim", 2250, 270, a, e, cx, cz, 12, "Çark çemberi" if i == 0 else "")
    for i in range(3):
        a = math.pi*i/3; bar(q, "spoke", (cx-2100*math.cos(a), cz-2100*math.sin(a)), (cx+2100*math.cos(a), cz+2100*math.sin(a)), 190, -3700, -3610, note="Kollar" if i == 0 else "")
    o = c.part("paddles", "çark kanatları", PLANK)
    for i in range(12):
        a = 2*math.pi*(i+.5)/12; bar(o, "paddle", (cx+1820*math.cos(a), cz+1820*math.sin(a)), (cx+2380*math.cos(a), cz+2380*math.sin(a)), 90, -3560, -2840, note="Su alan kanat" if i == 0 else "")
    o.py("hub", ngon(330, 8, cx, cz), -3850, -2600, note="Göbek")
    x = c.part("axle", "mil ve yatağı", DARK); x.py("axle", ngon(150, 6, cx, cz), -4000, -2000, note="Mil")
    f = c.part("flume", "su oluğu", PLANK); f.box("flume", -5200, -1700, -3640, -2760, 4830, 4930, note="Su getiren oluk")
    for y in (-3640, -2760): f.box("flume_side", -5200, -1700, y-60, y+60, 4850, 5200)
    for y in (-3500, -2900): strut(f, "flume_leg", (-4900, y, 0), (-4700, y, 4860), 200, note="Oluk ayağı" if y < -3000 else "")
    s = c.part("stream", "akan su", WATER); s.box("stream", -5150, -1500, -3560, -2840, 4900, 5080, note="Oluktaki su"); s.px("fall", [(-3500, 300), (-2900, 300), (-2900, 5060), (-3500, 5060)], -4060, -3890, note="Çarkın yanından dökülen su")
    s.loft("pond", "xy(0)", scaled(rough((1, .9, 1.05, .92, 1, .9, 1.04, .95)), 2700, -2000, -3300), "xy(160)", scaled(rough((1, .9, 1.05, .92, 1, .9, 1.04, .95)), 2620, -2000, -3300), note="Çarkın altındaki gölcük")
    stones(c, ((-4550, -4300, 520, 480), (500, -4900, 600, 420), (-2300, -5700, 560, 380)), SLATE)
    c.move("wheel", ["wheel", "paddles"], "spin", (cx, -3200, cz), (0, 1, 0), 40)
    c.move("water", ["stream"], "flow", (-3900, -3200, 2500), (0, 0, -1), 1.6)
    return c

def tower():
    c = Prop("tower", "Gözlem kulesi", BIG, "topple")
    l = c.part("legs", "ayaklar", WOOD)
    for x in (-1, 1):
        for y in (-1, 1): strut(l, "leg", (x*2050, y*2050, 0), (x*1350, y*1350, 7300), 420, 340, "Kalın ayak" if x+y == -2 else "")
    b = c.part("braces", "çaprazlar", PLANK)
    e = lambda z: 2050-700*z/7300
    for i, (z0, z1) in enumerate(((500, 3500), (3800, 6700))):
        for s in (-1, 1):
            for a, k in ((-1, 0), (1, 110)):
                bar(b, "brace", (a*e(z0), z0), (-a*e(z1), z1), 210, s*e((z0+z1)/2)-105+k, s*e((z0+z1)/2)-5+k, "y", "Çapraz bağ" if i == 0 and s == a == -1 else "")
    for s in (-1, 1): b.box("side_tie", s*e(3650)-110, s*e(3650)+110, -e(3650)-150, e(3650)+150, 3530, 3770)
    f = c.part("floor", "seyir balkonu", PLANK); f.box("floor", -2700, 2700, -2700, 2700, 7250, 7550, note="Balkon döşemesi")
    r = c.part("rail", "korkuluk", WOOD)
    for s in (-1, 1):
        r.box("rail_x", -2650, 2650, min(s*2530, s*2650), max(s*2530, s*2650), 8300, 8450, note="Korkuluk" if s < 0 else ""); r.box("rail_y", min(s*2530, s*2650), max(s*2530, s*2650), -2600, 2600, 8300, 8450)
        for x in (-2590, -900, 900, 2590): r.box("baluster", x-60, x+60, min(s*2520, s*2660), max(s*2520, s*2660), 7500, 8350)
    h = c.part("cabin", "korucu kulübesi", PINE); h.box("cabin", -1700, 1700, -1700, 1700, 7500, 8600, note="Kulübenin alt duvarı"); h.box("cabin_head", -1700, 1700, -1700, 1700, 9850, 10150, note="Pencere üstü")
    for x in (-1, 1):
        for y in (-1, 1): h.box("cabin_post", min(x*1450, x*1700), max(x*1450, x*1700), min(y*1450, y*1700), max(y*1450, y*1700), 8550, 9900)
    g = c.part("windows", "çepeçevre pencere", "#FFD98A"); g.box("windows", -1560, 1560, -1560, 1560, 8560, 9890, note="Işıklı pencereler")
    o = c.part("roof", "kule çatısı", RED); o.taper("roof", (-2450, 2450, -2450, 2450), 10100, (-260, 260, -260, 260), 11900, "Piramit çatı")
    m = c.part("mast", "bayrak direği", CREAM); m.cyl("mast", 70, 11800, 14000, 5, note="Bayrak direği")
    q = c.part("flag", "flama", AMBER); q.py("flag", [(50, 12950), (1750, 13400), (50, 13850)], -40, 40, note="Üçgen flama")
    d = c.part("ladder", "merdiven", CREAM)
    for x in (-330, 330): bar(d, "ladder_side", (-3250, 0), (-2500, 7400), 130, x-60, x+60, "x", "Merdiven kolu" if x < 0 else "")
    for i in range(8): z = 600+i*860; y = -3250+750*z/7400; d.box("rung", -300, 300, y-50, y+50, z-50, z+50, note="Basamak" if i == 0 else "")
    stones(c, [(x*2050, y*2050, 620, 480) for x in (-1, 1) for y in (-1, 1)])
    c.move("pennant", ["flag"], "swing", (0, 0, 13400), (0, 0, 1), 24, .8)
    return c

def falls():
    c = Prop("falls", "Şelale kayası", BIG)
    A = rough((1, .9, 1.04, .88, 1.02, .9, 1.06, .93), 1.05, .8)
    a = c.part("cliff", "ana kaya", STONE); b = c.part("ledges", "koyu katmanlar", SLATE)
    for i, (x, y, z0, z1, r0, r1) in enumerate(((-3300, 600, 0, 3400, 2700, 2300), (-3100, 900, 3700, 7600, 2150, 1700), (3400, 700, 0, 2700, 2600, 2200), (3300, 1000, 3000, 6100, 2050, 1650), (0, 1900, 0, 6300, 2900, 2500))):
        a.loft("rock", f"xy({z0})", scaled(A, r0, x, y), f"xy({z1})", scaled(A, r1, x, y), note="Üst üste kaya kütlesi" if i == 0 else "")
    for i, (x, y, z0, z1, r) in enumerate(((-3200, 750, 3350, 3750, 2450), (3350, 850, 2650, 3050, 2350))): b.loft("ledge", f"xy({z0})", scaled(A, r, x, y), f"xy({z1})", scaled(A, r*.93, x, y), note="Kaya basamağı" if i == 0 else "")
    m = c.part("moss", "yosunlu tepeler", LEAF)
    for i, (x, y, z, r) in enumerate(((-3100, 900, 7550, 1950), (3300, 1000, 6050, 1900))): m.loft("moss", f"xy({z})", scaled(A, r, x, y), f"xy({z+450})", scaled(A, r*.72, x, y), note="Yosunlu tepe" if i == 0 else "")
    for x, y, z, r, h in ((-3600, 800, 7900, 1150, 1500), (-2300, 1300, 7900, 800, 1000), (3700, 1100, 6400, 1000, 1300)): blob(m, x, y, z, r, h, 7)
    w = c.part("water", "dökülen su", WATER)
    w.px("water", [(-900, 150), (-650, 3000), (-350, 5600), (-260, 6480), (2600, 6480), (2600, 6250), (400, 6200), (300, 150)], -1250, 1250, note="Kayadan dökülen su")
    s = c.part("streaks", "sudaki ak çizgiler", FOAM)
    for i, (x, q, z0, z1) in enumerate(((-850, 130, 900, 5000), (-250, 180, 2000, 5500), (450, 120, 700, 3800), (950, 150, 1800, 5300))):
        y = lambda z: -900+250*(z-150)/2850 if z < 3000 else -650+300*(z-3000)/2600
        P = [(y(z0)-60, z0)]+([(-710, 3000)] if z1 > 3000 else [])+[(y(z1)-60, z1), (y(z1)+150, z1)]+[(y(z0)+150, z0)]
        s.px("streak", P, x-q, x+q, note="Akış çizgisi" if i == 0 else "")
    p = c.part("pool", "gölcük", "#3FA5C4"); B = rough((1, .92, 1.05, .95, 1, .9, 1.04, .94, 1), 1.25, .85); p.loft("pool", "xy(0)", scaled(B, 3000, 0, -2100), "xy(170)", scaled(B, 2920, 0, -2100), note="Dökülen suyun gölcüğü")
    f = c.part("foam", "köpük", FOAM)
    for i, (x, y, r, h) in enumerate(((-950, -1100, 520, 420), (0, -1350, 650, 520), (950, -1100, 540, 400))): blob(f, x, y, 60, r, h, 6, .3*i, "Köpük" if i == 0 else "", "foam")
    stones(c, ((-3300, -2900, 700, 600), (3400, -2500, 800, 700), (-1500, -4500, 520, 380), (2000, -4300, 600, 420)))
    c.move("cascade", ["water", "streaks"], "flow", (0, -600, 3200), (0, 0, -1), 4)
    c.move("splash", ["foam"], "pulse", (0, -1200, 60), (0, 0, 1), .16, 1.6)
    return c

def stonebridge():
    c = Prop("stonebridge", "Taş köprü", BIG, "break")
    arc = lambda r, z, n=8: [(r*math.cos(math.pi*i/n), z+r*math.sin(math.pi*i/n)) for i in range(n+1)]
    top = [(-5200, 900), (-2600, 2750), (2600, 2750), (5200, 900)]
    b = c.part("wall", "taş gövde", STONE); I = arc(1750, 350)
    b.py("wall", [(-5200, 0)]+top+[(5200, 0), (1750, 0)]+I+[(-1750, 0)], -1500, 1500, note="Kemerli taş gövde")
    k = c.part("voussoirs", "kemer taşları", CREAM); O = arc(2250, 350); I = arc(1720, 350)
    for i in range(8):
        g = lambda P, t: (P[i][0]+(P[i+1][0]-P[i][0])*t, P[i][1]+(P[i+1][1]-P[i][1])*t)
        k.py("voussoir", [g(I, .06), g(O, .06), g(O, .94), g(I, .94)][::-1], -1620, 1620, note="Kemer taşı" if i == 0 else "")
    d = c.part("paving", "yol kaplaması", SLATE); up = [(x, z+160) for x, z in top]
    d.py("paving", [(x, z-90) for x, z in top]+up[::-1], -1320, 1320, note="Taş döşeme")
    p = c.part("parapet", "korkuluk taşları", STONE)
    for y in (-1, 1):
        for i, x in enumerate((-2150, -720, 720, 2150)): p.box("parapet", x-620, x+620, min(y*1180, y*1640), max(y*1180, y*1640), 2700, 3420, note="Korkuluk bloğu" if i == 0 and y < 0 else "")
        for x in (-1, 1): bar(p, "ramp_wall", (x*3000, 2780), (x*4900, 1420), 640, min(y*1200, y*1630), max(y*1200, y*1630))
    e = c.part("lamps", "köprü fenerleri", AMBER); t = c.part("lamp_posts", "fener ayakları", DARK)
    for x in (-1, 1): t.cyl("lamp_post", 90, 3300, 4150, 6, x*2150, -1410, "Fener ayağı" if x < 0 else ""); e.cone("lamp", 170, 4120, 270, 4560, 6, x*2150, -1410, "Fener" if x < 0 else ""); t.cone("lamp_cap", 330, 4540, 70, 4800, 6, x*2150, -1410)
    w = c.part("creek", "dere", WATER); w.box("creek", -1690, 1690, -3300, 3300, 0, 130, note="Kemerin altından geçen dere")
    m = c.part("ivy", "sarmaşık", LEAF)
    for i, (x, z, r) in enumerate(((3700, 0, 900), (-4100, 0, 750))): blob(m, x, -1750, z, r, r*1.25, 7, note="Köprü dibindeki çalı" if i == 0 else "")
    m.py("ivy", [(2500, 1400), (3300, 900), (3900, 1500), (3500, 2300), (2600, 2700), (2300, 2200)], -1590, -1400, note="Duvara tırmanan sarmaşık")
    c.move("water", ["creek"], "flow", (0, 0, 0), (0, -1, 0), 1.2)
    return c

def star(r, n=8, k=.72, ph=0): return scaled([((1 if i % 2 else k)*math.cos(math.pi*(i+ph)/n), (1 if i % 2 else k)*math.sin(math.pi*(i+ph)/n)) for i in range(2*n)], r)
def pine():
    c = Prop("pine", "Çam", SMALL, "topple")
    t = c.part("trunk", "gövde", WOOD); t.cone("trunk", 420, 0, 260, 2300, 7, note="Gövde")
    R = []
    for i, (n, col, z0, z1, r0, r1) in enumerate((("low", PINE, 1700, 4700, 2350, 700), ("mid", "#4C8443", 3700, 6500, 1900, 520), ("high", LEAF, 5600, 8100, 1430, 350), ("top", LIME, 7300, 9600, 950, 60))):
        c.part("boughs_"+n, "dal katı", col).loft("boughs", f"xy({z0})", star(r0, 7, .7, i), f"xy({z1})", star(r1, 7, .7, i), note="Yıldız kesitli dal katı"); R.append("boughs_"+n)
    q = c.part("cones", "kozalaklar", PLANK)
    for i, (x, y, z) in enumerate(((-1150, -1050, 1680), (1100, -1100, 1720), (500, -1450, 3520))): q.cone("cone", 90, z-330, 210, z+130, 5, x, y, "Kozalak" if i == 0 else "")
    grass(c, 1350, 200, k=8)
    c.move("crown", R+["cones"], "swing", (0, 0, 1700), (0, 1, 0), 2.2, .3)
    return c

def tent():
    c = Prop("tent", "Kamp çadırı", BIG, "break")
    T = lambda w, h: [(-w, 0), (w, 0), (0, h)]
    a = c.part("canvas", "çadır bezi", AMBER)
    V = lambda o, zo, i, zi: [(-o, 0), (-i, 0), (0, zi), (i, 0), (o, 0), (0, zo)]
    a.py("canvas", V(2330, 3130, 2150, 2860), -1900, 2300, note="Çadır bezi")
    a.py("canvas_end", T(2050, 2750), 2060, 2200, note="Arka bez")
    r = c.part("stripe", "bez şeritleri", CREAM)
    for y in (-1960, 1000): r.py("stripe", V(2420, 3240, 2200, 2930), y, y+360, note="Açık renk şerit" if y < 0 else "")
    k = c.part("inside", "karanlık iç", DARK); k.py("inside", T(1950, 2650), -1050, 2100, note="Çadırın içi")
    f = c.part("flaps", "açık kapı kanatları", "#E8902A")
    for s in (-1, 1): f.py("flap", [(s*2080, 0), (s*1150, 0), (s*420, 1500), (s*30, 2740)][::-s], -1840, -1720, note="Kenara toplanmış kapı bezi" if s < 0 else "")
    p = c.part("poles", "direkler ve kazıklar", WOOD)
    for y in (-1800, 2150):
        for s in (-1, 1): bar(p, "pole", (-s*330, 3500), (s*2300, -0+60), 110, y-110*(s > 0), y+110*(s < 0), note="Çapraz direk" if y < 0 and s < 0 else "")
    g = c.part("ropes", "gergi ipleri", ROPE)
    for y in (-1600, 1700):
        for s in (-1, 1): bar(g, "guy_rope", (s*1150, 1560), (s*3300, 60), 70, y-35, y+35, note="Gergi ipi" if y < 0 and s < 0 else ""); p.box("peg", s*3300-60, s*3300+60, y-60, y+60, 0, 330)
    l = c.part("firewood", "ateş odunları", BARK); X, Y = 900, -3500
    for i in range(5):
        t = 2*math.pi*(i+.3)/5; strut(l, "firewood", (X+640*math.cos(t), Y+640*math.sin(t), 0), (X+90*math.cos(t), Y+90*math.sin(t), 620), 190, 150, "Çatılmış odun" if i == 0 else "")
    e = c.part("flame", "alev", "#FF7A2B"); e.cone("flame", 300, 250, 430, 620, 6, X, Y, "Alev"); e.cone("flame", 430, 620, 40, 1500, 6, X, Y)
    e2 = c.part("flame_core", "alevin parlak ucu", "#FFE07A"); e2.cone("flame_core", 170, 420, 230, 700, 5, X-330, Y-250, "Parlak alev"); e2.cone("flame_core", 230, 700, 20, 1200, 5, X-330, Y-250)
    stones(c, [(X+950*math.cos(2*math.pi*i/7), Y+950*math.sin(2*math.pi*i/7), 250, 260) for i in range(7)])
    h = c.part("backpack", "sırt çantası", RED); h.taper("backpack", (-2000, -1050, -3000, -2450), 0, (-1900, -1150, -2950, -2500), 1050, "Sırt çantası"); h.box("pocket", -1800, -1250, -3130, -2900, 150, 550)
    b = c.part("bedroll", "mat", LEAF); b.px("bedroll", ngon(200, 7, -2720, 1200), -2150, -900, note="Çantaya bağlı mat")
    c.move("fire", ["flame", "flame_core"], "pulse", (X, Y, 250), (0, 0, 1), .18, 2.4)
    return c

def raft():
    c = Prop("raft", "Tomruk salı", BIG, "break")
    B = rough((1, .93, 1.05, .95, 1, .92, 1.04, .94, 1, .95), 1.3, 1)
    w = c.part("pond", "su birikintisi", WATER); w.loft("pond", "xy(0)", scaled(B, 3300), "xy(150)", scaled(B, 3220), note="Salın yüzdüğü su")
    l = c.part("logs", "tomruklar", WOOD); e = c.part("ends", "kesik uçlar", CORE)
    for i in range(6):
        y = -1400+i*560; d = (0, 220, -120, 160, -60, 240)[i]
        l.px("log", ngon(290, 8, y, 330), -2600+d, 2500+d, note="Tomruk" if i == 0 else ""); e.px("cut_end", ngon(215, 8, y, 330), -2640+d, 2540+d, note="Kesik uç" if i == 0 else "")
    r = c.part("lashing", "halat bağları", ROPE)
    for x in (-1900, 1900): r.box("lashing", x-130, x+130, -1760, 1760, 560, 680, note="Tomrukları bağlayan halat" if x < 0 else "")
    m = c.part("mast", "direk", BARK); m.cone("mast", 130, 500, 90, 4700, 6, -200, 300, "Direk"); m.box("yard", -1700, 1300, 240, 360, 4150, 4290, note="Seren"); m.box("boom", -1500, 1100, 240, 360, 1650, 1770)
    s = c.part("sail", "yelken", CREAM); s.py("sail", [(-1400, 1720), (1000, 1720), (1200, 4170), (-1600, 4170)], 130, 220, note="Bez yelken")
    k = c.part("sail_leaf", "yelkendeki yaprak", LEAF); k.py("sail_leaf", [(-250, 2250), (450, 2700), (420, 3300), (-200, 3700), (-760, 3300), (-800, 2700)], 95, 160, note="Yaprak arması"); k.box("sail_leaf_stem", -230, -170, 95, 160, 2000, 2400)
    x = c.part("crates", "sandıklar", PLANK); x.box("crate", 1050, 2000, -1250, -300, 600, 1500, note="Sandık"); x.box("crate", 1250, 1950, 550, 1250, 600, 1250)
    t = c.part("crate_bands", "sandık kuşakları", BARK); t.box("band", 1010, 2040, -1290, -260, 930, 1130, note="Kuşak"); t.box("band", 1210, 1990, 510, 1290, 850, 1000)
    a = c.part("lantern", "fener", AMBER); a.cone("lantern", 130, 1520, 200, 1950, 6, 1500, -780, "Fener")
    o = c.part("lantern_cap", "fener kapağı", DARK); o.cone("lantern_cap", 250, 1940, 60, 2180, 6, 1500, -780, "Fener kapağı")
    q = c.part("reeds", "sazlar", PINE)
    for i, (rx, ry, h) in enumerate(((-3650, -1300, 1900), (-3350, -1600, 1500), (-3850, -900, 1300), (3500, 1500, 2000), (3750, 1150, 1500))): strut(q, "reed", (rx, ry, 0), (rx+120, ry, h), 150, 50, "Saz" if i == 0 else "")
    y = c.part("cattails", "saz başları", BARK)
    for rx, ry, h in ((-3530, -1300, 1900), (-3230, -1600, 1500), (3620, 1500, 2000)): y.cyl("cattail", 110, h-250, h+350, 5, rx, ry)
    p = c.part("lilies", "nilüfer yaprakları", LEAF)
    for lx, ly, lr in ((-1900, -2500, 420), (-900, -2750, 320), (2900, -1500, 400)): p.cyl("lily", lr, 100, 210, 7, lx, ly)
    c.move("float", ["logs", "ends", "lashing", "mast", "sail", "sail_leaf", "crates", "crate_bands", "lantern", "lantern_cap"], "slide", (0, 0, 330), (0, 0, 1), 90, .35)
    return c

def log():
    c = Prop("log", "Kütük", SMALL, "break")
    b = c.part("bark", "kabuk", BARK); b.px("bark", ngon(850, 9, 0, 840, .5), -2300, 2200, note="Devrik kalın gövde")
    strut(b, "stub", (700, 0, 1300), (1250, -150, 2350), 520, 330, "Kırık dal")
    e = c.part("ends", "kesik uçlar", CORE); e.px("cut_end", ngon(700, 9, 0, 840, .5), -2380, 2280, note="Açık renk kesik yüz")
    r = c.part("hollow", "kovuk ve halkalar", DARK); r.px("hollow", ngon(430, 7, -40, 800), -2430, 2330, note="Kovuk")
    m = c.part("moss", "yosun örtüsü", LEAF); m.px("moss", [(-560, 1250), (560, 1250), (640, 1480), (300, 1760), (-330, 1760), (-660, 1480)], -1700, 500, note="Üstteki yosun")
    m.py("moss_drip", [(-1500, 1500), (-300, 1500), (-500, 800), (-800, 1050), (-1100, 600), (-1350, 1000)], -960, -500, note="Sarkan yosun")
    f = c.part("shelf", "raf mantarları", AMBER)
    for i, (x, z, q) in enumerate(((400, 1150, 420), (1000, 780, 350), (1550, 1200, 300))): f.cone("shelf", q*.55, z, q, z+130, 6, x, -760, "Raf mantarı" if i == 0 else "")
    grass(c, 1900, 130, 1.35, .75, 8)
    return c

def mushroom():
    c = Prop("mushroom", "Mantar", SMALL, "break")
    s = c.part("stems", "saplar", CREAM); a = c.part("caps", "şapkalar", RED); g = c.part("gills", "şapka altı", CORE); d = c.part("dots", "benekler", "#FFF6E0")
    for i, (x, y, h, r, k) in enumerate(((0, 0, 1700, 1500, 8), (1550, -550, 850, 750, 7), (-1450, -500, 550, 560, 6))):
        s.cone("stem", r*.36, 0, r*.24, h+60, 6, x, y, "Kalın sap" if i == 0 else ""); g.cone("gill", r*.34, h-r*.12, r*.86, h+20, k, x, y, "Şapkanın altı" if i == 0 else "")
        a.cone("cap_low", r, h, r*.8, h+r*.42, k, x, y, "Geniş şapka" if i == 0 else ""); a.cone("cap_high", r*.8, h+r*.42, r*.3, h+r*.8, k, x, y)
        d.cyl("dot", r*.2, h+r*.7, h+r*.88, 5, x, y, "Benek" if i == 0 else "")
        for t in ((.2, .4) if i == 0 else (.24,)):
            u, v = math.cos(2*math.pi*(t+.5)), math.sin(2*math.pi*(t+.5)); d.cone("dot", r*.17, h+r*.36, r*.13, h+r*.65, 5, x+r*.59*u, y+r*.59*v)
    grass(c, 1950, 150, 1.1, .7, 8)
    c.move("caps", ["caps", "dots", "gills"], "pulse", (0, 0, 1700), (0, 0, 1), .05, .5)
    return c

def bush():
    c = Prop("bush", "Çalı", SMALL, "break")
    a = c.part("back", "arka yapraklar", PINE); blob(a, -750, 350, 0, 1150, 1500, 7, note="Koyu arka topak"); blob(a, 1000, 300, 0, 950, 1150, 7, .4)
    b = c.part("front", "ön yapraklar", LEAF); blob(b, 150, -250, 0, 1150, 1900, 7, .2, "Ana topak")
    t = c.part("tuft", "açık renk sürgün", LIME); blob(t, -1000, -550, 0, 700, 850, 6, note="Öndeki sürgün"); blob(t, 1050, -600, 0, 560, 620, 6, .5)
    r = c.part("berries", "böğürtlenler", RED)
    for i, (x, y, z) in enumerate(((-250, -1260, 750), (520, -1270, 900), (150, -1210, 1150), (-500, -900, 1350), (750, -880, 1300))): r.cone("berry", 70, z-110, 130, z, 5, x, y, "Yemiş" if i == 0 else ""); r.cone("berry", 130, z, 50, z+110, 5, x, y)
    c.move("leaves", ["front", "berries"], "swing", (150, -250, 0), (0, 1, 0), 3, .45)
    return c

def logpile():
    c = Prop("logpile", "Tomruk yığını", SMALL, "break")
    l = c.part("logs", "tomruklar", WOOD); d = c.part("logs_dark", "koyu tomruklar", BARK); e = c.part("ends", "kesik yüzler", CORE); R = 520
    for i, (x, z, o) in enumerate(((-1080, 0, 0), (0, 0, 130), (1080, 0, -90), (-540, 900, -120), (540, 900, 60), (0, 1800, 0))):
        (d if i in (1, 3) else l).py("log", ngon(R, 7, x, z+R*.901+130, .75), -2000+o, 2000+o, note="Tomruk" if i == 0 else ""); e.py("cut_end", ngon(R*.74, 7, x, z+R*.901+130, .75), -2050+o, 2050+o, note="Kesik yüz" if i == 0 else "")
    s = c.part("stakes", "yan kazıklar", PLANK)
    for x in (-1, 1):
        for y in (-1250, 1250): strut(s, "stake", (x*1700, y, 0), (x*1850, y, 1900), 190, 150, "Yığını tutan kazık" if x+y < -1000 and x < 0 else "")
    for y in (-1250, 1250): s.box("runner", -1850, 1850, y-130, y+130, 0, 170, note="Alt kiriş" if y < 0 else "")
    return c

def beehive():
    c = Prop("beehive", "Arı kovanı", BIG, "burst")
    p = c.part("post", "askı direği", WOOD); strut(p, "post", (-1150, 200, 0), (-1000, 200, 4120), 340, 250, "Askı direği"); p.box("roof_post", 210, 390, 110, 290, 3700, 4120, note="Çatı dikmesi"); p.box("arm", -1200, 500, 90, 310, 3600, 3830, note="Askı kolu"); bar(p, "knee", (-1050, 2700), (-250, 3680), 180, 110, 290, note="Payanda")
    k = c.part("roof", "küçük çatı", RED); k.py("roof", [(-1500, 3780), (-350, 4450), (800, 3780), (800, 4000), (-350, 4700), (-1500, 4000)], -550, 950, note="Yağmur çatısı")
    r = c.part("rope", "kovan ipi", ROPE); r.box("rope", 60, 140, 160, 240, 3050, 3700, note="İp")
    h = c.part("hive", "hasır kovan", AMBER); q = c.part("bands", "kovan boğumları", "#D98A1C")
    Z = ((1150, 620, 900), (1600, 900, 900), (2050, 900, 740), (2500, 740, 430))
    for i, (z, a, b) in enumerate(Z): h.cone("hive", a, z, b, z+400, 8, 100, 200, "Hasır boğum" if i == 0 else "")
    for z, a in ((1540, 830), (1990, 820), (2440, 670)): q.cyl("band", a, z, z+70, 8, 100, 200, "Boğum arası" if z == 1540 else "")
    h.cone("hive_top", 430, 2890, 130, 3120, 8, 100, 200)
    o = c.part("entrance", "kovan ağzı", DARK); o.py("entrance", ngon(230, 6, 100, 1830), -720, -400, note="Arıların girdiği ağız")
    n = c.part("honey", "damlayan bal", "#FFD54A"); n.cone("honey", 330, 1000, 450, 1200, 6, 100, 200, "Alttan sızan bal"); n.cone("drip", 40, 640, 130, 1050, 5, 230, 60)
    y = c.part("bees", "arılar", "#FFD54A"); w = c.part("wings", "arı kanatları", FOAM); s = c.part("bee_marks", "arı çizgileri", DARK)
    for i in range(4):
        t = 2*math.pi*(i+.3)/4; x, v, z = 100+1720*math.cos(t), 200+1720*math.sin(t), (1500, 2350, 1850, 2700)[i]
        y.box("bee", x-170, x+170, v-110, v+110, z-110, z+110, note="Arı" if i == 0 else ""); s.box("stripe", x-40, x+50, v-125, v+125, z-125, z+125); w.box("wing", x-60, x+80, v-260, v+260, z+100, z+140)
    grass(c, 1250, 150, 1.1, .8, 7)
    c.move("hive", ["rope", "hive", "bands", "entrance", "honey"], "swing", (100, 200, 3700), (0, 1, 0), 7, .5)
    c.move("bees", ["bees", "wings", "bee_marks"], "spin", (100, 200, 2100), (0, 0, 1), 110)
    return c

ALL = [giant, ropebridge, mill, tower, falls, stonebridge, pine, tent, raft, log, mushroom, bush, logpile, beehive]
PLACES = {"giant": (0, 0), "ropebridge": (20000, 0), "mill": (-14000, 0), "tower": (36000, 0), "falls": (-26000, 0),
          "stonebridge": (-22000, -15000), "raft": (-11500, -15000), "tent": (-3000, -14500), "pine": (4000, -14000),
          "log": (9500, -15000), "logpile": (15000, -15000), "mushroom": (20000, -15500), "bush": (24500, -15500), "beehive": (28500, -15500)}
if __name__ == "__main__": main(ALL, "Orman çevresi", PLACES)
