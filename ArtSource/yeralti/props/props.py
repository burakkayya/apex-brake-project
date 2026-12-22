"""Yer Altı Suları çevresi: 1 simge (dev kristal kümesi), 2 yol üstü kemer, 5 büyük, 3 orta, 5 küçük model. mm; yola bakan yüz -Y, taban z = 0."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
TEAL, VIOLET, SUN, PINK, GREEN, SKY = "#2FF0DC", "#8A5CF0", "#F5E663", "#FF63C6", "#7DF08A", "#62B8FF"
ROCK, ROCK2, DARK, STEEL, WOOD, OAK = "#56618C", "#7480AE", "#2D3550", "#B9C7DA", "#B9794A", "#8A5636"
ORANGE, CREAM, CORE, WATER, GLOW, FOAM = "#FF9330", "#F3F0DC", "#FFC95A", "#2BB8F0", "#FFF0A0", "#D8FBFF"

def rot(cx, cy, s, a, ch=0, d=None):
    """Döndürülmüş dikdörtgen plan; ch pah."""
    h, g = s/2, (d or s)/2; q = [(-h,-g),(h,-g),(h,g),(-h,g)] if not ch else [(-h+ch,-g),(h-ch,-g),(h,-g+ch),(h,g-ch),(h-ch,g),(-h+ch,g),(-h,g-ch),(-h,-g+ch)]
    C, S = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(cx+x*C-y*S, cy+x*S+y*C) for x, y in q]
def strut(p, n, a, b, w, d=None, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def bar(p, n, a, b, w, lo, hi, axis="y", note=""):
    dx, dz = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dz); ex, ez = -dz/L*w/2, dx/L*w/2
    q = [(a[0]-ex, a[1]-ez), (b[0]-ex, b[1]-ez), (b[0]+ex, b[1]+ez), (a[0]+ex, a[1]+ez)]; (p.py if axis == "y" else p.px)(n, q, lo, hi, note=note)
def ball(p, n, r, x, y, z, k=8, note=""):
    q = ((-.92, .42), (-.35, .94), (.35, .94), (.92, .42))
    for i, ((a, s), (b, t)) in enumerate(zip(q, q[1:])): p.cone(n, r*s, z+r*a, r*t, z+r*b, k, x, y, note if i == 0 else "")
def sec(p, n, r0, a, r1, b, k=6, note="", ph=.5):
    """a noktasından b noktasına eğik kesik koni; kesitler yatay."""
    p.loft(n, f"xy({a[2]:g})", ngon(r0, k, a[0], a[1], ph), f"xy({b[2]:g})", ngon(r1, k, b[0], b[1], ph), note=note)
def mid(a, b, t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def shard(p, n, r, a, b, k=6, note="", sh=.72, tip=.12, lo=.8, ph=.5):
    """Kristal: eğik prizma ve sivrilen tepe."""
    m = mid(a, b, sh); sec(p, n, r*lo, a, r, m, k, note, ph); sec(p, n+"_tip", r, m, r*tip, b, k, "", ph)
def rock(p, n, x, y, r, h, k=7, note="", ph=.5, top=.6):
    sec(p, n, r, (x, y, 0), r*.92, (x, y, h*.5), k, note, ph); sec(p, n, r*.92, (x, y, h*.5), r*top, (x, y, h), k, "", ph)
def hollow(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note); q = "[" + ", ".join(f"[{a:.10g}, {b:.10g}]" for a, b in poly) + "]"
    p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({q}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def halves(p, n, r0, r1, k, cx, cz, y0, y1, note=""):
    f = lambda R, i: (cx+R*math.cos(2*math.pi*i/k), cz+R*math.sin(2*math.pi*i/k))
    for h in (0, k//2): p.py(n, [f(r1, i) for i in range(h, h+k//2+1)] + [f(r0, i) for i in range(h+k//2, h-1, -1)], y0, y1, note=note if h == 0 else "")

def crystalgiant():
    c = Prop("crystalgiant", "Dev kristal kümesi", HERO, "topple")   # simge: orta kristal olayda kırılıp öne devrilir
    r = c.part("rock", "kaya taban", ROCK); rock(r, "mound", 0, 1500, 7600, 2100, 9, "Geniş kaya taban"); rock(r, "ledge", -5600, -1500, 2700, 1300, 7); rock(r, "ledge", 5400, -1200, 2900, 1600, 7, ph=.2); rock(r, "ledge", 1200, -4600, 2200, 900, 6)
    t = c.part("teal", "turkuaz kristaller", TEAL); v = c.part("violet", "mor kristaller", VIOLET); k = c.part("pink", "pembe kristaller", PINK); g = c.part("green", "yeşil kristaller", GREEN); s = c.part("sky", "mavi kristaller", SKY)
    shard(v, "side_left", 1500, (-2800, 2000, 1500), (-7600, 2600, 14200), 6, "Sola yatan büyük kristal"); shard(k, "side_right", 1450, (2900, 2300, 1500), (7300, 3100, 12800), 6, "Sağa yatan büyük kristal")
    shard(s, "back", 1500, (300, 4500, 1500), (1300, 7600, 15500), 6, "Arkadaki kristal"); shard(g, "front_left", 950, (-3600, -1200, 900), (-6400, -3200, 7400), 5, "Öndeki yeşil kristal")
    shard(t, "front_right", 1000, (3700, -900, 900), (5900, -2900, 8200), 5, "Öndeki turkuaz kristal"); shard(v, "small", 620, (1200, -4200, 600), (1900, -5900, 4300), 5); shard(t, "small", 600, (-5700, -1900, 900), (-8300, -2700, 5000), 5)
    shard(k, "small", 560, (-1500, -3300, 1000), (-2300, -5200, 4600), 5); shard(g, "small", 640, (6200, -600, 1100), (9100, -900, 5300), 5); shard(s, "small", 560, (-6700, 1200, 700), (-9500, 1700, 4700), 5)
    b = c.part("stump", "orta kristalin kökü", TEAL); sec(b, "stump", 1900, (0, 1000, 1400), 2000, (0, 850, 5200), 6, "Kırılınca yerinde kalan kök")
    e = c.part("core", "kırılınca parlayan iç", CORE); e.cone("core", 1500, 5000, 1350, 5600, 6, 0, 850, "Işıklı öz")
    m = c.part("main_low", "orta kristalin gövdesi", TEAL); sec(m, "shaft", 2010, (0, 840, 5230), 2250, (0, 300, 13800), 6, "Devrilen ana kristal")
    u = c.part("main_top", "orta kristalin ucu", "#A6FFF3"); sec(u, "tip", 2250, (0, 300, 13830), 220, (0, 0, 19800), 6, "Açık renk sivri uç")
    w = c.part("main_band", "kristal kuşakları", VIOLET); sec(w, "band", 2120, (0, 650, 8300), 2140, (0, 610, 8900), 6, "Mor damar"); sec(w, "upper_band", 2215, (0, 440, 11600), 2225, (0, 415, 12000), 6)
    c.move("main", ["main_low", "main_top", "main_band"], "hinge", (0, -950, 5230), (1, 0, 0), 84, trigger="event")
    d = c.part("sparks", "süzülen kristal parçaları", CREAM)
    for x, y, z, q in ((-3700, -900, 10800, 420), (3600, -600, 11900, 380), (-1900, -1500, 15700, 330)): sec(d, "spark", q*.12, (x, y, z-q*1.5), q, (x, y, z), 5, "Havada süzülen parça" if q == 420 else ""); sec(d, "spark", q, (x, y, z), q*.12, (x, y, z+q*1.9), 5)
    c.move("sparks", ["sparks"], "slide", (0, 0, 12000), (0, 0, 1), 450, .35)
    return c

def crystalarch():
    c = Prop("crystalarch", "Kristal kemer", BIG, "break")   # açıklık 14,6 × 7,1 m
    r = c.part("rock", "kaya ayaklar", ROCK)
    for s in (-1, 1): rock(r, "foot", s*9750, 0, 2300, 1900, 7, "Kaya ayak" if s < 0 else "")
    V = {-1: c.part("violet", "sol ayak kristali", VIOLET), 1: c.part("teal", "sağ ayak kristali", TEAL)}
    for s in (-1, 1): sec(V[s], "leg", 1250, (s*9900, 0, 1500), 1250, (s*8850, 0, 8200), 6, "Kalın ayak kristali"); sec(V[s], "leg_tip", 1250, (s*8850, 0, 8230), 130, (s*8250, 0, 11600), 6)
    P = {-1: c.part("pink", "sol kiriş kristali", PINK), 1: c.part("sky", "sağ kiriş kristali", SKY)}
    for s in (-1, 1):   # yolun üstüne uzanan iki kiriş kristali ortada kavuşur
        a = [(-1000, 7350), (0, 7050), (1000, 7350), (1000, 8650), (0, 9000), (-1000, 8650)]; b = [(u*.86, 7350+(z-7050)*.82+520) for u, z in a]
        lo, hi = (a, b) if s < 0 else (b, a); x0, x1 = (-8700, -60) if s < 0 else (60, 8700)
        P[s].loft("beam", f"yz({x0})", lo, f"yz({x1})", hi, note="Yolu aşan yatay kristal")
    k = c.part("keystone", "tepe kristali", SUN); sec(k, "key", 700, (0, 0, 6900), 1500, (0, 0, 8900), 6, "Ortadaki kilit kristal"); sec(k, "key_top", 1500, (0, 0, 8900), 150, (0, 0, 12600), 6)
    g = c.part("green", "küçük kristaller", GREEN)
    for s in (-1, 1): shard(g, "small", 520, (s*10900, -900, 1200), (s*12100, -1900, 4700), 5, "Dipteki kristal" if s < 0 else "", ph=0); shard(g, "small", 430, (s*9900, -1700, 900), (s*10200, -2700, 3500), 5)
    q = c.part("crest", "kirişin üstündeki kristaller", TEAL); w = c.part("crest_violet", "kirişin üstündeki mor kristaller", VIOLET)
    for s, p in ((-1, q), (1, w)): shard(p, "crest", 480, (s*3300, 0, 8600), (s*3900, 0, 11300), 5, "Kiriş üstü kristal"); shard(p, "crest", 380, (s*5600, 0, 8400), (s*6200, 0, 10400), 5)
    return c

def woodarch():
    c = Prop("woodarch", "Ahşap destek kemeri", BIG, "break")   # açıklık 14,8 × 6,8 m
    w = c.part("posts", "ahşap direkler", WOOD); o = c.part("beams", "ahşap kirişler", OAK); s_ = c.part("straps", "demir bağlar", STEEL)
    for y in (-1300, 1300):
        for s in (-1, 1):
            strut(w, "post", (s*8700, y, 0), (s*8050, y, 7300), 1000, 900, "Eğik direk" if s < 0 and y < 0 else ""); bar(w, "brace", (s*8150, 5750), (s*6950, 7350), 480, y-300, y+300, note="Çapraz payanda" if s < 0 and y < 0 else "")
        o.box("beam", -11900, 11900, y-520, y+520, 7300, 8350, note="Yolu aşan kiriş" if y < 0 else "")
    for s in (-1, 1):
        for z in (6150,): x = s*(8700-650*z/7300); s_.box("strap", x-570, x+570, -1820, 1820, z, z+330, note="Demir bağ" if s < 0 else "")
        o.box("rail", s*8500-300, s*8500+300, -900, 900, 2300, 2800, note="Yan bağ" if s < 0 else ""); s_.box("shoe", s*8700-700, s*8700+700, -1950, 1950, 0, 500, note="Demir ayak" if s < 0 else "")
    p = c.part("planks", "tavan tahtaları", WOOD)
    for i, x in enumerate((-7600, -4600, -1500, 1600, 4700, 7700)): p.pz("plank", rot(x, 0, 2300, (-4, 3, -2, 4, -3, 2)[i], 0, 3900), 8330, 8650, note="Tavan tahtası" if i == 0 else "")
    r = c.part("rocks", "tavandaki kayalar", ROCK); r.cone("rock", 1500, 8620, 800, 10100, 6, -5200, 0, "Tavana oturmuş kaya"); r.cone("rock", 1900, 8620, 900, 10700, 7, -1900, 200); r.cone("rock", 1400, 8620, 700, 9900, 6, 5600, -100)
    g = c.part("gems", "kaya arasındaki kristaller", TEAL); shard(g, "gem", 620, (1500, 0, 8620), (2100, -400, 12000), 6, "Tavandaki kristal"); shard(g, "gem", 460, (3100, 200, 8620), (3900, 200, 10900), 5)
    n = c.part("sign", "yön levhası", SUN); n.py("sign", [(-2100, 6900), (1500, 6900), (2300, 7550), (1500, 8200), (-2100, 8200)], -2020, -1810, note="Ok biçimli levha")
    for s, k in ((-1, "lantern_left"), (1, "lantern_right")):
        x = s*11100; q = c.part(k, "asılı fener", GLOW); q.cone("glass", 300, 5150, 380, 5900, 6, x, -1300, "Fener camı"); m = c.part(k+"_cap", "fener kapağı", ORANGE); m.cone("cap", 520, 5900, 150, 6300, 6, x, -1300, "Kapak"); m.cyl("foot_ring", 420, 5000, 5150, 6, x, -1300); m.box("chain", x-60, x+60, -1360, -1240, 6250, 7340, note="Zincir")
        c.move("swing_"+("l" if s < 0 else "r"), [k, k+"_cap"], "swing", (x, -1300, 7300), (0, 1, 0), 10, .6 if s < 0 else .72)
    return c

def geyser():
    c = Prop("geyser", "Gayzer", BIG)   # zamanı gelince su sütunu yükselir
    r = c.part("terrace", "kireç taraçalar", ROCK2); z = 0
    for i, (a, x, y, h) in enumerate(((3900, 0, 0, 620), (3000, 250, 150, 700), (2150, 0, 250, 850))): r.cone("terrace", a, z, a*.9, z+h, 10, x, y, "Basamaklı kireç taraça" if i == 0 else ""); z += h-20
    r.cone("vent", 1450, z, 1050, z+900, 9, 0, 300, "Ağız konisi"); top = z+900
    hollow(r, "mouth", ngon(780, 9, 0, 300), top, 600, "Gayzerin ağzı")
    p = c.part("pools", "parlayan su birikintileri", TEAL); p.cyl("pool", 3150, 560, 690, 10, -150, -80, "Alt havuz"); p.cyl("pool_high", 2350, 1240, 1360, 10, 130, 180, "Üst havuz"); p.cyl("throat", 760, top-590, top-250, 9, 0, 300, "Ağızdaki su")
    g = c.part("crystals", "dip kristalleri", PINK); shard(g, "gem", 420, (-3500, 900, 200), (-4500, 1300, 2700), 5, "Kenar kristali"); shard(g, "gem", 330, (3400, -700, 200), (4200, -1100, 2100), 5)
    w = c.part("column", "su sütunu", WATER); w.cone("jet", 520, top-240, 700, top+4300, 8, 0, 300, "Su sütunu"); w.cone("jet_top", 700, top+4300, 1300, top+6200, 8, 0, 300)
    f = c.part("foam", "köpük ve buhar", FOAM)
    for x, y, h, q in ((0, 300, 6900, 1500), (-1250, 100, 6100, 850), (1300, 500, 6200, 900), (300, -700, 6000, 750)): ball(f, "foam", q, x, y, top+h, 8 if q > 1000 else 6, "Tepedeki köpük" if q == 1500 else "")
    s = c.part("drops", "su damlaları", TEAL)
    for x, y, h in ((-2100, 200, 4300), (2200, 500, 3900), (-1500, -500, 2600), (1600, -300, 5000)): ball(s, "drop", 300, x, y, top+h, 5, "Saçılan damla" if h == 4300 else "")
    c.move("burst_water", ["column", "foam", "drops"], "slide", (0, 300, top), (0, 0, 1), 1500, .4)
    return c

def waterwheel():
    c = Prop("waterwheel", "Su çarkı", BIG, "topple"); Z = 4300
    w = c.part("tower_frame", "ahşap ayaklar", OAK)
    for y in (-1700, 1500):
        for s in (-1, 1): bar(w, "leg", (s*2550, 140), (s*350, Z+500), 560, y-(230 if s < 0 else 200), y+(230 if s < 0 else 200), note="A biçimli ayak" if s < 0 and y < 0 else "")
        w.box("cross", -1950, 1950, y-150, y+150, 1500, 1900, note="Ara bağ" if y < 0 else "")
    r = c.part("rim_ring", "çark çemberleri", WOOD)
    for y in (-1150, 700): halves(r, "ring", 2750, 3250, 12, 0, Z, y, y+350, "Çark çemberi" if y < 0 else "")
    k = c.part("spokes", "çark kolları", OAK)
    for i in range(3):
        a = math.pi/3*i+math.pi/12; C, S = 2900*math.cos(a), 2900*math.sin(a); bar(k, "spoke", (-C, Z-S), (C, Z+S), 330, -1080+i*12, -870-i*12, note="Kol" if i == 0 else ""); bar(k, "spoke", (-C, Z-S), (C, Z+S), 330, 770+i*12, 980-i*12)
    k.py("shaft", ngon(330, 8, 0, Z), -2150, 1950, note="Çark mili")
    b = c.part("paddles", "su kepçeleri", TEAL)
    for i in range(12): a = 2*math.pi*(i+.5)/12; bar(b, "paddle", (2650*math.cos(a), Z+2650*math.sin(a)), (3750*math.cos(a), Z+3750*math.sin(a)), 230, -1000, 900, note="Kepçe tahtası" if i == 0 else "")
    c.move("wheel", ["rim_ring", "spokes", "paddles"], "spin", (0, 0, Z), (0, 1, 0), 40)
    h = c.part("hub", "mil kapağı", SUN); h.py("hub", ngon(520, 8, 0, Z), -2330, -2150, note="Sarı mil kapağı")
    t = c.part("trough", "su oluğu", WOOD); t.box("floor", 4050, 8200, -900, 800, 8300, 8480, note="Oluk tabanı"); t.box("wall", 4050, 8200, -1050, -880, 8300, 9000); t.box("wall", 4050, 8200, 780, 950, 8300, 9000)
    q = c.part("trough_legs", "oluk ayakları", OAK)
    for y in (-900, 600): strut(q, "leg", (7600, y+100, 0), (7200, y+100, 8310), 520, 420, "Oluk ayağı" if y < 0 else "")
    q.box("cross", 7050, 7650, -900, 800, 3800, 4250)
    f = c.part("water", "akan su", WATER); f.box("stream", 3850, 8100, -880, 780, 8470, 8780, note="Oluktaki su"); g = c.part("fall", "çarka dökülen su", SKY); g.box("fall", 3790, 4090, -820, 720, 500, 8600, note="Çarkı döndüren şelale")
    c.move("stream", ["water"], "flow", (0, 0, 8600), (-1, 0, 0), 2.5); c.move("falling_water", ["fall"], "flow", (3940, 0, 8600), (0, 0, -1), 5)
    p = c.part("basin", "su havuzu", ROCK); p.cone("basin", 5100, 0, 4850, 480, 10, 0, 0, "Taş havuz"); u = c.part("pool", "havuz suyu", TEAL); u.cyl("pool", 4550, 460, 560, 10, 0, 0, "Parlayan su")
    return c

def minelift():
    c = Prop("minelift", "Maden asansörü", BIG, "topple"); H = 9800
    b = c.part("platform", "taş kuyu ağzı", ROCK); b.pz("platform", rot(0, 0, 6200, 0, 900), 0, 700, note="Kuyu ağzı")
    w = c.part("tower", "kule direkleri", WOOD)
    for x in (-1, 1):
        for y in (-1, 1): strut(w, "post", (x*2300, y*2000, 650), (x*1650, y*1500, H), 460, None, "Kule direği" if x+y == -2 else "")
    for z, a, d in ((3600, 2350, 2050), (6700, 2150, 1850)):
        for y in (-1, 1): w.box("girt", -a, a, *sorted((y*(d-370), y*d)), z, z+380, note="Yatay kuşak" if z == 3600 and y < 0 else "") if y > 0 or z > 4000 else None
        for x in (-1, 1): w.box("girt_side", *sorted((x*(a-430), x*(a-60))), -d+80, d-80, z+20, z+360)
    o = c.part("head", "kule başlığı", OAK); o.box("head", -2400, 2400, -2000, 2000, H-30, H+470, note="Üst tabla")
    for x in (-900, 900): bar(o, "sheave_leg", (x*1.6, H+450), (x*.3, H+2300), 340, -520, -240); bar(o, "sheave_leg", (x*1.6, H+450), (x*.3, H+2300), 340, 240, 520)
    s = c.part("sheave", "makara", TEAL); halves(s, "rim_ring", 1000, 1350, 10, 0, H+2150, -170, 170, "Makara çemberi")
    for i in range(3): a = math.pi/3*i; bar(s, "spoke", (-1080*math.cos(a), H+2150-1080*math.sin(a)), (1080*math.cos(a), H+2150+1080*math.sin(a)), 200, -120+i*8, 120-i*8, note="Makara kolu" if i == 0 else "")
    s.py("axle", ngon(190, 6, 0, H+2150), -620, 620, note="Mil"); c.move("sheave", ["sheave"], "spin", (0, 0, H+2150), (0, 1, 0), 110)
    r = c.part("roof", "kule çatısı", VIOLET); r.py("roof", [(-3000, H+3300), (0, H+4700), (3000, H+3300), (3000, H+3650), (0, H+5100), (-3000, H+3650)], -1700, 1700, note="Beşik çatı"); 
    for x in (-1, 1): o.box("roof_post", *sorted((x*1900, x*2200)), -1400, -1100, H+460, H+3900); o.box("roof_post", *sorted((x*1900, x*2200)), 1100, 1400, H+460, H+3900)
    g = c.part("cage", "asansör kafesi", SUN); g.box("floor", -1250, 1250, -1150, 1150, 1500, 1750, note="Kafes tabanı"); g.box("ceiling", -1250, 1250, -1150, 1150, 3950, 4200)
    for x in (-1, 1):
        for y in (-1, 1): g.box("post", *sorted((x*1050, x*1230)), *sorted((y*950, y*1130)), 1700, 4000, note="Kafes direği" if x+y == -2 else "")
    k = c.part("cargo", "kafesteki kristal", PINK); shard(k, "gem", 560, (-250, 0, 1740), (-100, 0, 3700), 6, "Yukarı taşınan kristal"); shard(k, "gem", 380, (620, 150, 1740), (800, 150, 3000), 5)
    v = c.part("rope", "halat", STEEL); v.box("rope", -70, 70, -70, 70, 4150, H-1600, note="Halat"); c.move("lift", ["cage", "cargo", "rope"], "slide", (0, 0, 2000), (0, 0, 1), 750, .22)
    y = c.part("rope_top", "sabit halat", DARK); y.box("rope", -45, 45, -45, 45, H-1900, H+20, note="Kuleden inen halat")
    l = c.part("lamps", "fenerler", GLOW)
    for x in (-2050, 2050): l.box("lamp", x-260, x+260, -2350, -1990, H-150, H+380, note="Kule feneri" if x < 0 else "")
    return c

def dripstone():
    c = Prop("dripstone", "Damlataş", BIG, "break")   # tavandan yere birleşmiş sütun; kırılınca ışıklı içi görünür
    p = c.part("column_low", "alt gövde", ROCK2); z = 0
    for i, (a, b, h) in enumerate(((2500, 2050, 1100), (1900, 1550, 1500), (1450, 1150, 1700))): p.cone("tier", a, z, b, z+h, 9, 0, 0, "Kat kat büyüyen damlataş" if i == 0 else "", ) ; z += h-20
    e = c.part("core", "ışıklı öz", CORE); e.cyl("core", 720, z-250, z+900, 8, 0, 0, "Belinden görünen ışıklı iç"); z += 600
    q = c.part("column_high", "üst gövde", ROCK)
    for a, b, h in ((1050, 1400, 1700), (1550, 1950, 1500), (2150, 2700, 1100)): q.cone("tier", a, z, b, z+h, 9, 0, 0, "Tavana doğru açılan üst gövde" if a == 1050 else ""); z += h-20
    q.cone("cap", 3300, z-150, 2700, z+900, 9, 0, 0, "Kopmuş tavan parçası")
    f = c.part("rings", "parlayan mineral halkaları", TEAL); f.cone("ring", 2080, 980, 2080, 1200, 9, 0, 0, "Mineral halkası"); f.cone("ring", 1600, 2430, 1600, 2640, 9); f.cone("ring", 1620, z-2650, 1700, z-2400, 9); f.cone("ring", 2200, z-1170, 2280, z-930, 9)
    d = c.part("fangs", "asılı damlalar", SKY)
    for i in range(6): a = math.pi/3*i+.3; x, y = 2650*math.cos(a), 2650*math.sin(a); sec(d, "drip", 90, (x, y, z-(1900 if i % 2 else 2700)), 420, (x, y, z-60), 5, "Sarkan damla" if i == 0 else "")
    s = c.part("side", "yan dikitler", ROCK); s.cone("side", 900, 0, 150, 3100, 7, -2700, -900, "Yanında büyüyen dikit"); s.cone("side", 700, 0, 130, 2200, 7, 2600, -1100); u = c.part("pool", "su birikintisi", TEAL); u.cyl("pool", 2300, 0, 130, 9, 1300, -2300, "Parlayan birikinti")
    return c

def stalactite():
    c = Prop("stalactite", "Sarkıt", BIG, "break")   # yan duvardan uzanan kaya saçağı ve ondan sarkan taşlar
    r = c.part("rock", "kaya duvarı", ROCK); r.taper("wall", (-3600, 3600, 900, 4300), 0, (-3100, 3100, 1100, 3900), 7400, "Kaya duvarı"); r.px("overhang", [(1200, 5600), (-2600, 7400), (-3000, 8300), (-1500, 9100), (3600, 9100), (3900, 7300)], -3300, 3300, note="Yola uzanan saçak")
    t = c.part("top", "saçağın üstü", ROCK2); t.cone("hump", 1700, 9080, 900, 10100, 7, -900, 1000, "Üst kaya"); t.cone("hump", 1200, 9080, 600, 9800, 6, 1700, 600)
    s = c.part("spikes", "yan sarkıtlar", VIOLET)
    for x, y, L, a in ((-2500, -1500, 2700, 560), (2400, -1700, 3300, 620), (-1300, -300, 2000, 460), (1300, -200, 1900, 450)): sec(s, "drip", 80, (x, y, 8000-L-300), a, (x, y, 8000), 6, "Sarkıt" if x == -2500 else "")
    m = c.part("big_drip", "düşen büyük sarkıt", TEAL); sec(m, "drip_tip", 110, (0, -1700, 2900), 620, (0, -1700, 5600), 7, "Olayda düşen büyük sarkıt"); sec(m, "drip_body", 620, (0, -1700, 5600), 980, (0, -1700, 7560), 7)
    w = c.part("big_ring", "sarkıt halkaları", CREAM); w.cone("ring", 760, 6000, 800, 6200, 7, 0, -1700, "Açık renk halka"); w.cone("ring", 540, 4850, 590, 5050, 7, 0, -1700)
    c.move("falling", ["big_drip", "big_ring"], "slide", (0, -1700, 7500), (0, 0, -1), 2800, trigger="event")
    p = c.part("puddle", "damla birikintisi", WATER); p.cyl("puddle", 1700, 0, 140, 9, 0, -1700, "Damlaların birikintisi"); g = c.part("gem", "duvar kristalleri", PINK); shard(g, "gem", 520, (-2300, 700, 0), (-3000, -300, 2700), 5, "Dipteki kristal"); shard(g, "gem", 400, (2500, 700, 0), (3300, 0, 2100), 5)
    return c

def mushroom():
    c = Prop("mushroom", "Mantar feneri", BIG, "topple")
    s = c.part("stems", "mantar sapları", CREAM); d = c.part("spots", "parlak benekler", GLOW); M = ((0, 300, 4300, 2300, "cap_big", TEAL, 8), (-2100, -500, 2500, 1350, "cap_left", PINK, 7), (1900, -900, 1800, 1100, "cap_right", VIOLET, 7))
    u = c.part("gills", "ışıklı şapka altları", GLOW)
    for i, (x, y, h, r, n, k, N) in enumerate(M):
        s.cone("stem", r*.36, 0, r*.23, h*.55, N, x, y, "Kalın sap" if i == 0 else ""); s.cone("stem_top", r*.23, h*.55, r*.3, h+30, N, x, y)
        u.cone("gill", r*.42, h-r*.12, r*.9, h+r*.12, N, x, y, "Parlayan şapka altı" if i == 0 else "")
        p = c.part(n, "mantar şapkası", k); p.cone("cap", r, h+r*.1, r*.8, h+r*.45, N, x, y, "Şapka"); p.cone("cap_top", r*.8, h+r*.45, r*.28, h+r*.78, N, x, y)
        for j in range(3 if i == 0 else 2): a = -math.pi/2+(j-(1 if i == 0 else .5))*1.15; q = r*.76; d.pz("spot", ngon(r*.15, 6, x+q*math.cos(a), y+q*math.sin(a)), h+r*.35, h+r*.62, note="Benek" if i == j == 0 else "")
    c.move("glow_big", ["cap_big"], "pulse", (0, 300, 4300), (0, 0, 1), .05, .5)
    g = c.part("moss", "yosunlu taban", GREEN); g.cone("moss", 3100, 0, 2600, 300, 9, -100, -200, "Yosun öbeği"); return c

def minecart():
    c = Prop("minecart", "Maden arabası", BIG, "break")   # yuvarlak tekneli, kristal taşıyan ray arabası
    t = c.part("sleepers", "traversler", OAK)
    for x in (-3000, -1500, 0, 1500, 3000): t.box("sleeper", x-260, x+260, -1500, 1500, 0, 240, note="Travers" if x == -3000 else "")
    r = c.part("rails", "raylar", STEEL)
    for y in (-950, 950): r.box("rail", -3700, 3700, y-110, y+110, 220, 460, note="Ray" if y < 0 else "")
    f = c.part("chassis", "şasi", DARK); f.box("chassis", -2000, 2000, -800, 800, 900, 1250, note="Şasi")
    for s in (-1, 1): f.box("buffer", *sorted((s*1950, s*2450)), -350, 350, 930, 1230, note="Tampon" if s < 0 else "")
    b = c.part("tub", "yuvarlak tekne", ORANGE); b.px("tub", [(-1000, 1400), (-600, 1150), (600, 1150), (1000, 1400), (1400, 2500), (-1400, 2500)], -1900, 1900, note="Beşik biçimli tekne")
    k = c.part("rim_band", "ağız ve kuşaklar", SUN); k.box("rim_band", -2080, 2080, -1520, 1520, 2450, 2720, note="Ağız çemberi")
    for x in (-1000, 1000): k.px("band", [(-1060, 1390), (-620, 1110), (620, 1110), (1060, 1390), (1440, 2480), (-1440, 2480)], x-130, x+130)
    o = c.part("ore", "taş yığını", ROCK); o.taper("ore", (-1880, 1880, -1330, 1330), 2700, (-1100, 1100, -650, 650), 3250, "Taş yığını")
    g = c.part("gems", "turkuaz kristaller", TEAL); shard(g, "gem", 520, (-200, 0, 3000), (-350, -200, 5000), 6, "Tepedeki kristal"); shard(g, "gem", 330, (1250, 300, 2750), (1800, 400, 4000), 5)
    p = c.part("gems_pink", "pembe kristaller", PINK); shard(p, "gem", 420, (800, -350, 2900), (1100, -650, 4300), 5, "Pembe kristal"); shard(p, "gem", 360, (-1200, -300, 2750), (-1800, -500, 4100), 5)
    for i, x in enumerate((-1250, 1250)):
        n = f"wheels_{i}"; w = c.part(n, "tekerler", STEEL)
        w.py("axle", ngon(110, 6, x, 860), -1150, 1150, note="Dingil")
        for y in (-1080, 860): w.py("wheel", ngon(430, 8, x, 860), y, y+220, note="Ray tekeri" if y < 0 else "")
        d = c.part(f"wheel_marks_{i}", "teker göbekleri", SUN); d.box("mark", x-330, x+330, -1130, -1060, 790, 930, note="Teker kolu"); c.move(n, [n, f"wheel_marks_{i}"], "spin", (x, 0, 860), (0, 1, 0), 120)
    return c

def stalagmite():
    c = Prop("stalagmite", "Dikit", SMALL, "break")
    r = c.part("rock", "dikitler", ROCK2); r.cone("spire", 950, 0, 640, 1500, 7, 0, 200, "Kat kat dikit"); r.cone("spire_mid", 700, 1480, 380, 3000, 7, 0, 200); r.cone("side", 620, 0, 120, 2100, 6, -1050, -250, "Yandaki dikit"); r.cone("side", 520, 0, 110, 1500, 6, 950, -350)
    t = c.part("tip", "ışıklı uç", TEAL); t.cone("tip", 420, 2980, 60, 4300, 7, 0, 200, "Mineralden parlayan uç"); b = c.part("bands", "mineral halkaları", VIOLET); b.cone("band", 760, 1380, 740, 1580, 7, 0, 200, "Halka"); b.cone("band", 500, 600, 470, 780, 6, -1050, -250)
    p = c.part("puddle", "birikinti", WATER); p.cyl("puddle", 900, 0, 90, 7, 200, -1100, "Su birikintisi"); return c

def crystalcluster():
    c = Prop("crystalcluster", "Kristal", SMALL, "break")
    r = c.part("rock", "kaya", ROCK); r.cone("rock", 1350, 0, 900, 550, 7, 0, 100, "Kaya taban")
    t = c.part("teal", "büyük kristal", TEAL); shard(t, "gem", 520, (0, 200, 400), (150, 300, 3700), 6, "Büyük kristal")
    p = c.part("pink", "pembe kristaller", PINK); shard(p, "gem", 370, (-500, 0, 350), (-1350, -200, 2600), 5, "Sola yatan"); shard(p, "gem", 240, (250, -600, 300), (450, -1250, 1500), 5)
    v = c.part("violet", "mor kristaller", VIOLET); shard(v, "gem", 350, (550, 100, 350), (1450, 150, 2300), 5, "Sağa yatan"); shard(v, "gem", 230, (-350, -650, 300), (-700, -1250, 1300), 5); return c

def lantern():
    c = Prop("lantern", "Fener", SMALL, "topple")
    w = c.part("post", "ahşap direk", WOOD); w.box("post", 750, 1100, -175, 175, 0, 4400, note="Direk"); w.box("arm", -850, 1350, -130, 130, 3900, 4180, note="Askı kolu"); bar(w, "brace", (850, 2900), (-50, 3950), 230, -100, 100, note="Payanda")
    r = c.part("foot", "taş dip", ROCK); r.cone("foot", 750, 0, 500, 550, 7, 920, 0, "Taş dip")
    g = c.part("glass", "fener camı", GLOW); g.cone("glass", 430, 1950, 540, 2850, 6, -550, 0, "Işıklı cam")
    k = c.part("cap", "fener kapağı", ORANGE); k.cone("cap", 720, 2850, 200, 3300, 6, -550, 0, "Kapak"); k.cyl("bottom", 580, 1750, 1950, 6, -550, 0); k.box("hook", -610, -490, -60, 60, 3250, 3920, note="Halka")
    b = c.part("bars", "fener telleri", DARK)
    for a in (0, 2, 4): x, y = math.cos(math.pi/3*(a+.5)), math.sin(math.pi/3*(a+.5)); strut(b, "wire", (-550+470*x, 470*y, 1940), (-550+580*x, 580*y, 2860), 90, None, "Tel" if a == 0 else "")
    c.move("lamp", ["glass", "cap", "bars"], "swing", (-550, 0, 3900), (0, 1, 0), 11, .7); return c

def chest():
    c = Prop("chest", "Sandık", SMALL, "break")
    b = c.part("box", "ahşap sandık", WOOD); b.box("box", -1300, 1300, -850, 850, 0, 1150, note="Sandık gövdesi")
    s = c.part("straps", "sarı kuşaklar", SUN)
    for x in (-900, 900): s.box("strap", x-140, x+140, -930, 930, 0, 1200, note="Kuşak" if x < 0 else "")
    s.box("lock", -230, 230, -990, -840, 700, 1200, note="Kilit")
    g = c.part("coins", "altın yığını", "#FFD23E"); g.taper("coins", (-1150, 1150, -700, 700), 1130, (-600, 600, -350, 350), 1480, "Altın yığını")
    k = c.part("gems", "mücevherler", TEAL); shard(k, "gem", 280, (-350, -200, 1350), (-450, -350, 2150), 6, "Kristal"); p = c.part("gems_pink", "pembe mücevher", PINK); shard(p, "gem", 230, (450, -150, 1350), (600, -300, 2000), 5, "Pembe kristal")
    P = (0, 850, 1180); l = c.part("lid", "açık kapak", WOOD); l.px("lid", [(850, 1170), (1250, 1500), (1750, 2550), (1650, 2950), (1300, 3000), (900, 2750)], -1300, 1300, note="Arkaya açılmış kapak")
    t = c.part("lid_straps", "kapak kuşakları", SUN)
    for x in (-900, 900): t.px("strap", [(820, 1180), (1260, 1430), (1840, 2560), (1710, 3030), (1280, 3080), (820, 2790)], x-140, x+140, note="Kapak kuşağı" if x < 0 else "")
    c.move("lid", ["lid", "lid_straps"], "swing", P, (1, 0, 0), 5, .8); return c

def railswitch():
    c = Prop("railswitch", "Ray makası", SMALL, "topple")
    t = c.part("sleepers", "traversler", OAK)
    for y in (-900, 300, 1500): t.box("sleeper", -1700, 900, y-190, y+190, 0, 200, note="Travers" if y < 0 else "")
    r = c.part("rails", "makas rayları", STEEL); r.box("rail", -1450, -1270, -1300, 1900, 190, 400, note="Düz ray"); r.pz("rail_turn", [(-420, -1300), (-240, -1300), (420, 1900), (240, 1900)], 190, 400, note="Ayrılan ray")
    b = c.part("box", "makas kutusu", ORANGE); b.taper("box", (800, 1700, -450, 450), 0, (900, 1600, -350, 350), 850, "Makas kutusu")
    l = c.part("lever", "makas kolu", STEEL); bar(l, "lever", (1250, 700), (700, 3300), 170, -85, 85, note="Kol"); k = c.part("knob", "kol topuzu", PINK); ball(k, "knob", 270, 680, 0, 3420, 6, "Topuz")
    c.move("lever", ["lever", "knob"], "hinge", (1250, 0, 750), (0, 1, 0), 28, trigger="hit")
    m = c.part("mast", "işaret direği", DARK); m.box("mast", 1330, 1470, 120, 260, 800, 3700, note="Direk"); s = c.part("signal", "ışıklı işaret", TEAL); s.py("signal", ngon(560, 8, 1400, 4050), 60, 320, note="Yuvarlak işaret"); a = c.part("arrow", "yön oku", DARK); a.py("arrow", [(1050, 3950), (1400, 3950), (1400, 3730), (1780, 4050), (1400, 4370), (1400, 4150), (1050, 4150)], 10, 370, note="Ok"); return c

def waterbarrel():
    c = Prop("waterbarrel", "Su fıçısı", SMALL, "burst")   # çarpınca su saçarak dağılır
    s = c.part("stand", "ahşap sehpa", OAK)
    for x in (-700, 700): s.box("leg", x-170, x+170, -800, 800, 0, 450, note="Sehpa" if x < 0 else "")
    b = c.part("barrel", "fıçı", WOOD); b.cone("belly_low", 830, 440, 1080, 1500, 9, note="Karınlı fıçı"); b.cone("belly_high", 1080, 1500, 830, 2560, 9)
    h = c.part("hoops", "metal çemberler", STEEL); h.cone("hoop", 930, 720, 985, 930, 9, note="Çember"); h.cone("hoop", 985, 2070, 930, 2280, 9)
    w = c.part("water", "ağzına kadar su", TEAL); w.cyl("water", 700, 2540, 2640, 9, note="Parlayan su"); d = c.part("drop", "damla işareti", SKY); d.py("drop", [(0, 2050), (-330, 1450), (-250, 1130), (0, 1000), (250, 1130), (330, 1450)], -1130, -900, note="Damla")
    t = c.part("tap", "musluk", SUN); t.box("tap", -90, 90, -1250, -850, 620, 800, note="Musluk"); t.box("tap_handle", -200, 200, -1140, -1040, 790, 890); return c

ALL = [crystalgiant, crystalarch, woodarch, geyser, waterwheel, minelift, dripstone, stalactite, mushroom, minecart, stalagmite, crystalcluster, lantern, chest, railswitch, waterbarrel]
PLACES = {"crystalgiant": (0, 24000), "crystalarch": (-27000, 22000), "woodarch": (26000, 22000), "geyser": (-26000, 6000), "waterwheel": (-15000, 7000), "minelift": (14500, 7000), "dripstone": (24500, 7000), "stalactite": (-22000, -6000), "mushroom": (-13500, -4000), "minecart": (14000, -3500),
          "stalagmite": (-17000, -12000), "crystalcluster": (-12500, -12000), "lantern": (-8000, -12000), "chest": (8500, -12000), "railswitch": (13000, -12000), "waterbarrel": (17500, -12000)}
if __name__ == "__main__": main(ALL, "Yer Altı Suları çevresi", PLACES)
