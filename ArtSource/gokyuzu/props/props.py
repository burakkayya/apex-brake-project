"""Gökyüzü Adaları çevresi: 16 model. mm, üst +Z, yola bakan yüz -Y, taban z = 0."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
CLOUD, SHADE, BRASS, GRASS, LEAF = "#F4F7FF", "#C9DCF5", "#E0A040", "#7CC46B", "#A5DB7E"
SKY, RED, BLUE, STONE, ROCK = "#7FC8FF", "#E94F64", "#3E93E0", "#D8D3CC", "#A08C86"
WOOD, BARK, ROPE, DARK, GLOW = "#B98350", "#7A4A32", "#E2C58F", "#3A3F4A", "#FFD978"
CORE, SUN, PINK, WATER = "#D9694A", "#FFC94A", "#FF9DB0", "#5CC3F0"

def scaled(unit, r, cx=0, cy=0):
    r, cx, cy = round(r, 2), round(cx, 2), round(cy, 2); return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in unit]
def rough(radii, sx=1, sy=1, ph=0.0):
    n = len(radii); return [(sx*k*math.cos(2*math.pi*(i+ph)/n), sy*k*math.sin(2*math.pi*(i+ph)/n)) for i, k in enumerate(radii)]
CRAG = rough((1, .88, 1.05, .9, 1.02, .86, 1.04, .93), 1.08, .92)
def stack(p, n, unit, cx, cy, rings, note=""):
    """rings: (z, yarıçap) listesi; aynı kesitin ölçekli halkaları."""
    for i in range(len(rings)-1):
        (a, r), (b, q) = rings[i], rings[i+1]; p.loft(n, f"xy({a:g})", scaled(unit, r, cx, cy), f"xy({b:g})", scaled(unit, q, cx, cy), note=note if i == 0 else "")
def puff(p, x, y, z, r, h, k=7, ph=0.0, note="", n="puff"):
    u = [(math.cos(2*math.pi*(i+ph)/k), math.sin(2*math.pi*(i+ph)/k)) for i in range(k)]
    stack(p, n, u, x, y, ((z, r*.6), (z+h*.34, r), (z+h*.7, r*.82), (z+h, r*.36)), note)
def strut(p, n, a, b, w, w2=None, note=""):
    q = lambda c, w: box2(c[0]-w/2, c[0]+w/2, c[1]-w/2, c[1]+w/2)
    p.loft(n, f"xy({a[2]:g})", q(a, w), f"xy({b[2]:g})", q(b, w2 or w), note=note)
def bar(p, n, a, b, w, lo, hi, axis="y", note=""):
    dx, dz = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dz); ex, ez = -dz/L*w/2, dx/L*w/2
    (p.py if axis == "y" else p.px)(n, [(a[0]-ex, a[1]-ez), (b[0]-ex, b[1]-ez), (b[0]+ex, b[1]+ez), (a[0]+ex, a[1]+ez)], lo, hi, note=note)
def feathers(root, tips, w):
    out = []
    for x, z in tips:
        dx, dz = x-root[0], z-root[1]; L = math.hypot(dx, dz); dx, dz = dx/L, dz/L
        q = lambda d, k: (root[0]+dx*L*d-dz*k*w, root[1]+dz*L*d+dx*k*w)
        out.append([q(0, -.35), q(.82, -1), q(1, -.4), q(1, .4), q(.82, 1), q(0, .35)])
    return out
def meadow(c, r, h=160, sx=1.1, sy=.85, k=9, col=GRASS):
    u = [(sx*math.cos(2*math.pi*(i+.5)/k), sy*math.sin(2*math.pi*(i+.5)/k)) for i in range(k)]
    c.part("grass", "dipteki çimen", col).loft("grass", "xy(0)", scaled(u, r), f"xy({h:g})", scaled(u, r*.82), note="Çimen tümseği")
def gores(p, q, X, Y, Z, H, R, prof, K, note=""):
    """Balon: p tam zarf, q birer atlayan renkli dilimler."""
    U = [(math.cos(2*math.pi*(i+.5)/K), math.sin(2*math.pi*(i+.5)/K)) for i in range(K)]
    stack(p, "envelope", U, X, Y, [(Z+H*a, R*b) for a, b in prof], note)
    m = len(prof)-1
    for g in range(0, K, 2):
        u = [(U[j % K][0]*s, U[j % K][1]*s) for s, j in ((.75, g), (1.025, g), (1.025, g+1), (.75, g+1))]
        stack(q, "gore", u, X, Y, [(Z+H*a+(-30 if i == 0 else 30 if i == m else 0), R*b) for i, (a, b) in enumerate(prof)], "Renkli dilim" if g == 0 else "")
BALLOON = ((0, .3), (.2, .74), (.48, 1), (.74, .87), (.92, .52), (1, .2))

def clocktower():
    c = Prop("clocktower", "Kanatlı saat kulesi", HERO, "topple")
    r = c.part("rock", "ada kayası", ROCK); stack(r, "rock", CRAG, 0, 0, ((0, 4300), (900, 3900)), "Kulenin oturduğu kaya")
    g = c.part("lawn", "çimen", GRASS); stack(g, "lawn", CRAG, 0, 0, ((850, 4050), (1250, 3600)), "Kayanın üstünde çimen")
    b = c.part("plinth", "taş kaide", STONE); b.cone("plinth", 2500, 1150, 2250, 2700, 8, note="Sekizgen kaide"); b.cyl("plinth_lip", 2450, 2650, 2950, 8)
    k = c.part("core", "kırılınca görünen iç", CORE); k.cyl("core", 1250, 2900, 11200, 6, note="Kulenin sıcak renkli içi")
    w = c.part("shaft_low", "alt gövde", CLOUD); w.cone("shaft", 2050, 2920, 1800, 5700, 8, note="Alt gövde")
    w2 = c.part("shaft_high", "üst gövde", CLOUD); w2.cone("shaft", 1780, 5760, 1560, 8300, 8, note="Üst gövde")
    s = c.part("belts", "pirinç kuşaklar", BRASS); s.cyl("belt", 1960, 5600, 5900, 8, note="Pirinç kuşak"); s.cone("corbel", 1600, 8150, 2350, 8750, 8, note="Saat odasını taşıyan konsol"); s.cyl("cornice", 2420, 11450, 11800, 8)
    h = c.part("clock_room", "saat odası", CLOUD); h.cyl("clock_room", 2150, 8700, 11500, 8, note="Sekizgen saat odası")
    d = c.part("dial", "saat kadranı", GLOW); d.py("dial", ngon(1150, 12, 0, 10120), -2170, 2170, note="Önde ve arkada parlayan kadran")
    e = c.part("dial_rim", "kadran çemberi", BLUE); O, I = ngon(1360, 12, 0, 10120), ngon(1130, 12, 0, 10120)
    for a, z in ((0, 6), (6, 12)):
        f = [O[i % 12] for i in range(a, z+1)]+[I[i % 12] for i in range(z, a-1, -1)]; e.py("dial_rim", f, -2230, 2230, note="Kadran çemberi" if a == 0 else "")
    t = c.part("ticks", "saat işaretleri", DARK)
    for i in range(4):
        x, z = 960*math.cos(math.pi*i/2), 10120+960*math.sin(math.pi*i/2); t.box("tick", x-65, x+65, -2215, -2100, z-65, z+65, note="Saat işareti" if i == 0 else "")
    turn = lambda P, a: [(x*math.cos(a)-(z-10120)*math.sin(a), 10120+x*math.sin(a)+(z-10120)*math.cos(a)) for x, z in P]
    m = c.part("minute", "yelkovan", DARK); m.py("minute", turn([(-75, 9900), (75, 9900), (45, 10980), (0, 11080), (-45, 10980)], -.95), -2330, -2270, note="Yelkovan"); m.py("pin", ngon(130, 6, 0, 10120), -2350, -2140)
    q = c.part("hour", "akrep", RED); q.py("hour", turn([(-85, 9980), (0, 9900), (85, 9980), (60, 10700), (0, 10800), (-60, 10700)], .95), -2265, -2205, note="Akrep")
    c.move("minute_hand", ["minute"], "spin", (0, -2300, 10120), (0, 1, 0), 60); c.move("hour_hand", ["hour"], "spin", (0, -2235, 10120), (0, 1, 0), 12)
    o = c.part("dome", "mavi kubbe", BLUE); stack(o, "dome", [(math.cos(2*math.pi*(i+.5)/8), math.sin(2*math.pi*(i+.5)/8)) for i in range(8)], 0, 0, ((11760, 2300), (12700, 1950), (13500, 1150), (14900, 160)), "Soğan kubbe")
    p = c.part("spire", "tepe topu", SUN); p.cyl("spire", 70, 14800, 16300, 5, note="Paratoner"); puff(p, 0, 0, 15050, 330, 560, 6, note="Altın top", n="ball"); p.py("bolt", [(-60, 16150), (520, 16150), (180, 16600), (560, 16600), (-180, 17400), (40, 16800), (-330, 16800)], -60, 60, note="Şimşek biçimli rüzgâr gülü")
    for v, tag in ((1, "l"), (-1, "r")):
        R = (v*2000, 9500); A = c.part("wing_"+tag, "uzun kanat tüyleri", CLOUD); B = c.part("wing_mid_"+tag, "orta kanat tüyleri", SKY); D = c.part("wing_root_"+tag, "kanat omzu", BRASS)
        for i, f in enumerate(feathers(R, [(v*x, z) for x, z in ((5100, 14300), (6300, 13300), (7000, 12000), (7000, 10600))], 480)): A.py("feather", f[::v], -330+i*150, -205+i*150, note="Uzun tüy" if i == 0 else "")
        for i, f in enumerate(feathers(R, [(v*x, z) for x, z in ((4300, 12300), (5000, 11300), (5200, 10200))], 430)): B.py("feather", f[::v], -780+i*150, -655+i*150, note="Orta tüy" if i == 0 else "")
        D.py("shoulder", ngon(620, 8, v*2150, 9550), -860, 420, note="Kanat mafsalı")
        c.move("wing_"+tag, ["wing_"+tag, "wing_mid_"+tag, "wing_root_"+tag], "swing", (v*2000, 0, 9500), (0, 1, 0), 9, .45)
    n = c.part("windows", "ışıklı pencereler", GLOW)
    for z in (4100, 6900): n.py("window", [(-300, z-500), (300, z-500), (300, z+250), (0, z+600), (-300, z+250)], -1900, 1900, note="Kemerli pencere" if z < 5000 else "")
    x = c.part("door", "kapı", RED); x.py("door", [(-560, 1200), (560, 1200), (560, 2150), (0, 2600), (-560, 2150)], -2420, -1900, note="Kemerli kapı"); 
    y = c.part("stairs", "basamaklar", STONE)
    for i in range(2): y.box("step", -950+i*180, 950-i*180, -3250+i*420, -2100, 1150, 1330+i*170, note="Taş basamak" if i == 0 else "")
    z = c.part("islet_rock", "kopan ada kayası", ROCK); stack(z, "islet_rock", CRAG, 4150, 300, ((2300, 350), (3300, 1050), (4300, 1500)), "Yandaki küçük ada"); z.box("bridge", 1700, 3000, 60, 640, 3900, 4250, note="Kuleye bağlayan taş")
    z = c.part("islet_grass", "kopan adanın çimeni", GRASS); stack(z, "islet_grass", CRAG, 4150, 300, ((4250, 1580), (4550, 1380)), "Adanın çimeni")
    z = c.part("turret", "küçük kule", CLOUD); z.cyl("turret", 650, 4500, 6000, 6, 4200, 300, note="Adadaki küçük kule")
    z = c.part("turret_roof", "küçük kule çatısı", RED); z.cone("turret_roof", 900, 5950, 90, 7350, 6, 4200, 300, note="Sivri çatı")
    c.move("islet", ["islet_rock", "islet_grass", "turret", "turret_roof"], "hinge", (2000, 300, 4000), (0, 1, 0), 78, trigger="event")
    return c

def cloudarch():
    c = Prop("cloudarch", "Bulut kemeri", BIG, "break")
    p = c.part("pillars", "taş ayaklar", STONE); b = c.part("bands", "pirinç bilezikler", BRASS); g = c.part("lawn", "çimen", GRASS)
    for s in (-1, 1):
        x = s*8700; n = "Ayağın dibindeki çimen" if s < 0 else ""
        g.cone("lawn", 1650, 0, 1400, 300, 8, x, 0, n); p.cone("pillar", 1250, 200, 950, 4000, 8, x, 0, "Taş ayak" if s < 0 else ""); p.cone("capital", 950, 3950, 1400, 4600, 8, x, 0)
        for z in (900, 3300): b.cyl("band", 1300 if z < 999 else 1130, z, z+280, 8, x, 0, "Bilezik" if s < 0 and z < 999 else "")
    A, B = c.part("puffs", "ak bulut kümeleri", CLOUD), c.part("puffs_blue", "gölgeli bulut kümeleri", SHADE)
    P = ((8850, 4500, 1700, 2500), (8250, 6650, 1650, 2300), (6500, 8300, 1750, 2400), (4300, 9350, 1700, 2300), (2150, 9900, 1650, 2300))
    for i, (x, z, r, h) in enumerate(P):
        for s in (-1, 1): puff(B if i % 2 else A, s*x, (-250, 250)[i % 2], z, r, h, 7, .25*i, "Bulut topağı" if s < 0 and i < 2 else "")
    puff(c.part("puffs_top", "tepedeki bulut", CLOUD), 0, -450, 9950, 1800, 2700, 8, note="Tepedeki bulut")
    k = 8
    for name, col, r in (("rainbow_a", RED, 10100), ("rainbow_b", SUN, 9680), ("rainbow_c", BLUE, 9260)):
        f = lambda q: [(q*.94*math.cos(math.pi*i/k), 4900+q*math.sin(math.pi*i/k)) for i in range(k+1)]
        c.part(name, "gökkuşağı", col).py("rainbow", f(r)+f(r-430)[::-1], 420, 700, note="Bulutun arkasından çıkan gökkuşağı")
    S = c.part("stars", "asılı yıldızlar", SUN); T = c.part("star_ropes", "yıldız ipleri", ROPE)
    for x, z in ((-4300, 8050), (0, 8500), (4300, 8050)):
        S.py("star", [(x+q*math.sin(math.pi*i/5), z+q*math.cos(math.pi*i/5)) for i in range(10) for q in ((560, 250)[i % 2],)], -330, -170, note="Sallanan yıldız" if x < 0 else ""); T.box("star_rope", x-35, x+35, -285, -215, z+480, z+1700)
    c.move("stars", ["stars", "star_ropes"], "swing", (0, -250, 10200), (1, 0, 0), 7, .5); c.move("clouds", ["puffs", "puffs_top"], "pulse", (0, 0, 7500), (0, 0, 1), .015, .3)
    return c

def windmill():
    c = Prop("windmill", "Yel değirmeni", BIG, "break")
    g = c.part("footing", "taş temel", ROCK); g.cone("footing", 2700, 0, 2450, 1300, 8, note="Taş temel")
    k = c.part("core", "iç dolgu", CORE); k.cyl("core", 1050, 1200, 7000, 6, note="Kırılınca görünen iç")
    a = c.part("wall_low", "alt gövde", CLOUD); a.cone("wall", 2250, 1250, 1900, 3900, 8, note="Alt gövde")
    b = c.part("wall_high", "üst gövde", CLOUD); b.cone("wall", 1840, 4080, 1500, 7000, 8, note="Üst gövde")
    f = c.part("gallery", "balkon", WOOD); f.cyl("gallery", 2750, 3850, 4100, 8, note="Çepeçevre balkon")
    for i in range(8): x, y = ngon(2620, 8)[i]; f.box("post", x-70, x+70, y-70, y+70, 4050, 4800, note="Korkuluk direği" if i == 0 else "")
    u = c.part("rail", "korkuluk", BARK); O, I = ngon(2700, 8), ngon(2560, 8)
    for i in range(0, 8, 2): u.pz("rail", [O[i], O[(i+1) % 8], O[(i+2) % 8], I[(i+2) % 8], I[(i+1) % 8], I[i]], 4740, 4860, note="Korkuluk" if i == 0 else "")
    o = c.part("roof", "kırmızı külah", RED); o.cone("roof", 1950, 6950, 1250, 8200, 8, note="Külah çatı"); o.cone("roof_top", 1250, 8200, 150, 9300, 8)
    q = c.part("door", "kapı", BLUE); q.py("door", [(-520, 0), (520, 0), (520, 1700), (0, 2150), (-520, 1700)], -2620, -1700, note="Mavi kapı")
    w = c.part("windows", "pencereler", GLOW); w.py("window", ngon(420, 6, 0, 5400), -1790, 1790, note="Yuvarlak pencere"); w.px("window_side", ngon(380, 6, 0, 2900), -2130, 2130)
    zc = 7350; s = c.part("spars", "kanat kolları", BARK); d = c.part("cloth", "kanat bezi", CLOUD); e = c.part("cloth_tip", "kanat ucu", RED)
    for i in range(4):
        t = math.pi*i/2+.35; C, S = math.cos(t), math.sin(t); P = lambda r, h: (r*C-h*S, zc+r*S+h*C)
        s.py("spar", [P(200, -95), P(5150, -70), P(5150, 70), P(200, 95)], -2560, -2420, note="Kanat kolu" if i == 0 else "")
        d.py("cloth", [P(950, 60), P(3850, 60), P(3850, 1150), P(950, 850)], -2500, -2440, note="Yelken bezi" if i == 0 else ""); e.py("cloth_tip", [P(3900, 60), P(5000, 60), P(5000, 1270), P(3900, 1150)], -2500, -2440, note="Kırmızı uç" if i == 0 else "")
    h = c.part("hub", "kanat göbeği", BRASS); h.py("hub", ngon(360, 8, 0, zc), -2720, -2380, note="Göbek")
    x = c.part("axle", "mil", DARK); x.py("axle", ngon(190, 6, 0, zc), -2450, -900, note="Mil")
    c.move("sails", ["spars", "cloth", "cloth_tip", "hub"], "spin", (0, -2500, zc), (0, 1, 0), 38)
    return c

def balloon():
    c = Prop("balloon", "Sıcak hava balonu", BIG, "burst")
    meadow(c, 2300)
    e = c.part("envelope", "sarı zarf", SUN); s = c.part("gores", "mavi dilimler", BLUE); gores(e, s, 0, 0, 3900, 6900, 3150, BALLOON, 10, "Dev balon zarfı")
    b = c.part("belt", "zarf kuşağı", CLOUD); b.cyl("belt", 3290, 3900+6900*.45, 3900+6900*.53, 10, note="Beyaz kuşak")
    k = c.part("skirt", "balon eteği", RED); k.cone("skirt", 760, 3450, 990, 4000, 10, note="Etek"); k.cyl("crown", 760, 10740, 10950, 10, note="Tepe kapağı")
    w = c.part("basket", "hasır sepet", WOOD); w.taper("basket", (-750, 750, -750, 750), 700, (-900, 900, -900, 900), 1750, "Hasır sepet")
    r = c.part("rim", "sepet kenarı", BARK); r.box("rim", -970, 970, -970, 970, 1680, 1880, note="Deri kenar"); r.box("weave", -850, 850, -850, 850, 1150, 1290, note="Örgü şeridi")
    o = c.part("ropes", "halatlar", ROPE)
    for x in (-1, 1):
        for y in (-1, 1): strut(o, "rope", (x*830, y*830, 1750), (x*560, y*560, 3650), 90, note="Askı halatı" if x+y == -2 else "")
    f = c.part("flame", "alev", "#FF8A3D"); f.cone("flame", 170, 2350, 260, 2700, 6, note="Isıtıcı alevi"); f.cone("flame", 260, 2700, 40, 3400, 6)
    u = c.part("burner", "ısıtıcı", DARK); u.cyl("burner", 230, 1850, 2400, 6, note="Isıtıcı")
    q = c.part("sacks", "kum torbaları", ROPE)
    for x, y in ((-1090, -500), (-1090, 500), (1090, -500), (1090, 500), (-420, -1090), (420, -1090)): q.cone("sack", 190, 1000, 90, 1560, 5, x, y, "Kum torbası" if x < -999 and y < 0 else "")
    p = c.part("pegs", "yer kazıkları", BARK); t = c.part("tethers", "bağlama ipleri", ROPE)
    for s in (-1, 1): p.box("peg", s*1950-90, s*1950+90, -90, 90, 0, 600, note="Yer kazığı" if s < 0 else ""); strut(t, "tether", (s*1950, 0, 480), (s*930, 0, 1720), 70, note="Bağlama ipi" if s < 0 else "")
    c.move("balloon", ["envelope", "gores", "belt", "skirt", "basket", "rim", "ropes", "burner", "sacks"], "slide", (0, 0, 1700), (0, 0, 1), 130, .3); c.move("flame", ["flame"], "pulse", (0, 0, 2350), (0, 0, 1), .22, 2.6)
    return c

def ropebridge():
    c = Prop("ropebridge", "Halat köprü", BIG, "break"); X = 4600
    r = c.part("rocks", "iki ada kayası", ROCK); g = c.part("lawns", "çimenli tepeler", GRASS)
    for s, h in ((-1, 3300), (1, 2700)):
        stack(r, "rock", CRAG, s*X, 0, ((0, 1500), (h*.45, 1250), (h, 1950)), "Ortası incelen kaya" if s < 0 else ""); stack(g, "lawn", CRAG, s*X, 0, ((h-60, 2050), (h+350, 1750)), "Kayanın çimeni" if s < 0 else "")
    p = c.part("posts", "köprü direkleri", BARK)
    for s, h in ((-1, 3300), (1, 2700)):
        for y in (-1, 1): p.box("post", s*3500-130, s*3500+130, y*750-130, y*750+130, h+200, h+1750, note="Köprü direği" if s < 0 and y < 0 else "")
    N = 9; xs = [-3500+7000*i/N for i in range(N+1)]; f = lambda x: 3370-300*(x+3500)/7000*2+700*((x/3500)**2-1)
    d = c.part("planks", "sallanan tahtalar", WOOD); o = c.part("ropes", "halatlar", ROPE)
    for i in range(N): a, b = xs[i]+70, xs[i+1]-70; bar(d, "plank", (a, f(a)), (b, f(b)), 130, -700, 700, note="Döşeme tahtası" if i == 0 else "")
    J = [-3500, -2100, -700, 700, 2100, 3500]
    for y in (-750, 750):
        for i in range(5): bar(o, "hand_rope", (J[i], f(J[i])+1150), (J[i+1], f(J[i+1])+1150), 95, y-45, y+45, note="El halatı" if i == 0 and y < 0 else "")
        for x in J[1:-1]: o.box("hanger", x-35, x+35, y-40, y+40, f(x)-60, f(x)+1130, note="Askı ipi" if x == J[1] and y < 0 else "")
    q = c.part("pennants", "bayrakçıklar", RED)
    for x in (-1400, 0, 1400): z = f(x)+1190; q.py("pennant", [(x-260, z), (x, z-560), (x+260, z)], -830, -790, note="Üçgen bayrak" if x < 0 else "")
    c.move("deck", ["planks", "ropes", "pennants"], "swing", (0, 0, 4300), (1, 0, 0), 5, .4)
    k = c.part("hut", "nöbetçi kulübesi", CLOUD); k.box("hut", -5700, -4500, -500, 700, 3550, 4800, note="Küçük kulübe"); 
    k = c.part("hut_roof", "kulübe çatısı", BLUE); k.taper("hut_roof", (-5950, -4250, -750, 950), 4750, (-5250, -4950, -50, 250), 5900, "Mavi çatı")
    k = c.part("hut_door", "kulübe kapısı", BRASS); k.box("hut_door", -5350, -4900, -560, -450, 3600, 4450, note="Kapı")
    b = c.part("bush", "çalılar", LEAF); puff(b, 5200, 300, 2950, 800, 1200, 7, note="Karşı adadaki çalı")
    return c

def floatrock():
    c = Prop("floatrock", "Yüzen kaya", BIG)
    s = c.part("pebbles", "yerdeki kopuk taşlar", ROCK)
    for i, (x, y, r, h) in enumerate(((0, 0, 900, 550), (-1500, -500, 480, 330), (1350, 450, 560, 380))): stack(s, "pebble", CRAG, x, y, ((0, r), (h, r*.6)), "Kopmuş taş" if i == 0 else "")
    k = c.part("chain", "çapa zinciri", BRASS)
    for i in range(5):
        z = 480+i*400; (k.py if i % 2 else k.px)("link", [(-130, z), (130, z), (130, z+470), (-130, z+470)], -45, 45, note="Zincir halkası" if i < 2 else "")
    r = c.part("rock", "yüzen kaya", ROCK); stack(r, "rock", CRAG, 0, 0, ((2300, 500), (3500, 1500), (4700, 2500), (5500, 3000)), "Altı sivri ada kayası")
    for x, y, z, q in ((-1700, -500, 3000, 700), (1600, 400, 3300, 750)): stack(r, "spike", CRAG, x, y, ((z, q*.25), (z+1700, q)))
    g = c.part("lawn", "ada çimeni", GRASS); stack(g, "lawn", CRAG, 0, 0, ((5420, 3150), (5900, 2800)), "Çimenli üst")
    t = c.part("trunk", "ağaç gövdesi", BARK); strut(t, "trunk", (-1000, 400, 5800), (-700, 400, 7700), 380, 260, "Adadaki ağaç")
    l = c.part("crown", "ağaç tacı", LEAF); puff(l, -700, 400, 7200, 1500, 1900, 7, note="Yuvarlak taç"); puff(l, 600, 900, 5800, 750, 900, 6, .3)
    h = c.part("house", "ada evi", CLOUD); h.box("house", 900, 2100, -900, 300, 5800, 6900, note="Küçük ada evi")
    h = c.part("house_roof", "ev çatısı", RED); h.py("house_roof", [(700, 6850), (2300, 6850), (1500, 7750)], -1100, 500, note="Beşik çatı")
    h = c.part("house_window", "ev penceresi", GLOW); h.box("house_window", 1250, 1750, -960, -850, 6150, 6600, note="Işıklı pencere")
    w = c.part("falls", "havaya dökülen su", WATER); w.px("falls", [(-3080, 5000), (-2850, 5960), (-1200, 5960), (-1200, 5800), (-2700, 5780), (-2830, 1900), (-3010, 1900)], -900, 200, note="Adanın kenarından dökülen su")
    f = c.part("foam", "su şeritleri", CLOUD)
    for x, a, b in ((-650, 2500, 5000), (-200, 2000, 4200), (80, 3100, 5300)): f.px("foam", [(-3110, a), (-2950, a), (-2950, b), (-3110, b)], x-70, x+70, note="Köpük şeridi" if x == -650 else "")
    m = c.part("mist", "dökülen suyun sisi", SHADE); puff(m, -350, -2920, 1200, 850, 950, 7, note="Suyun dağıldığı sis")
    x = c.part("crystals", "kaldıran kristaller", SUN)
    for a, b, z, q in ((-600, -900, 2500, 230), (700, -700, 2650, 200), (100, 900, 2500, 210)): x.cone("crystal", 30, z, q, z+750, 5, a, b, "Kayayı havada tutan kristal" if a < 0 else ""); x.cone("crystal", q, z+750, q*.6, z+1300, 5, a, b)
    c.move("island", ["rock", "lawn", "trunk", "crown", "house", "house_roof", "house_window", "crystals"], "slide", (0, 0, 4500), (0, 0, 1), 110, .25); c.move("water", ["falls", "foam"], "flow", (0, -2900, 4000), (0, 0, -1), 3); c.move("mist", ["mist"], "pulse", (-350, -2920, 1650), (0, 0, 1), .12, .9)
    return c

def turbine():
    c = Prop("turbine", "Rüzgâr türbini", BIG, "topple"); zc = 10300
    b = c.part("base_ring", "beton taban", STONE); b.cone("base_ring", 1500, 0, 1250, 500, 8, note="Taban"); 
    k = c.part("core", "direğin içi", CORE); k.cyl("core", 330, 400, 6200, 6, note="Kırılınca görünen iç")
    m = c.part("mast_low", "alt direk", CLOUD); m.cone("mast", 680, 450, 520, 3900, 8, note="Alt direk"); n = c.part("mast_mid", "kırmızı kuşak", RED); n.cone("mast", 540, 3850, 480, 5000, 8, note="Kırmızı kuşak"); h = c.part("mast_high", "üst direk", CLOUD); h.cone("mast", 465, 4960, 300, 10100, 8, note="Üst direk")
    q = c.part("nacelle", "türbin başlığı", BLUE); q.px("nacelle", [(-850, zc-450), (600, zc-420), (1500, zc-150), (1500, zc+250), (600, zc+480), (-850, zc+450)], -430, 430, note="Damla biçimli başlık"); q.px("tail_fin", [(1000, zc+200), (1750, zc+200), (2000, zc+1250), (1550, zc+1250)], -60, 60, note="Kuyruk")
    a = c.part("blades", "kanatlar", CLOUD); t = c.part("blade_tips", "kanat uçları", RED)
    for i in range(3):
        g = math.pi/2+2*math.pi*i/3; C, S = math.cos(g), math.sin(g); P = lambda r, w: (r*C-w*S, zc+r*S+w*C)
        a.py("blade", [P(150, -170), P(1100, -430), P(4100, -230), P(4100, 130), P(150, 190)], -1210, -1080, note="Geniş kanat" if i == 0 else ""); t.py("blade_tip", [P(4060, -235), P(5000, -150), P(5150, 40), P(4060, 135)], -1225, -1065, note="Kırmızı uç" if i == 0 else "")
    s = c.part("spinner", "burun konisi", BRASS); s.loft("spinner", "xz(840)", ngon(480, 8, 0, zc), "xz(1550)", ngon(140, 8, 0, zc), note="Burun konisi")
    c.move("rotor", ["blades", "blade_tips", "spinner"], "spin", (0, -1150, zc), (0, 1, 0), 75)
    d = c.part("door", "servis kapısı", BLUE); d.box("door", -260, 260, -760, -400, 480, 1500, note="Servis kapısı")
    return c

def airship():
    c = Prop("airship", "Zeplin", BIG, "burst"); zc = 6000; K = 10
    U = [(math.cos(2*math.pi*(i+.5)/K), math.sin(2*math.pi*(i+.5)/K)) for i in range(K)]
    a = c.part("hull", "krem balon gövde", CLOUD); b = c.part("bands", "kırmızı kuşaklar", RED)
    X = ((-4300, 500), (-3700, 1250), (-2300, 1850), (-300, 2000), (1700, 1750), (3300, 1100), (4300, 420))
    for i in range(6): (x, r), (y, q) = X[i], X[i+1]; a.loft("hull", f"yz({x})", scaled(U, r, 0, zc), f"yz({y})", scaled(U, q, 0, zc), note="Tombul balon gövde" if i == 0 else "")
    for x, y, r, q in ((-4360, -3650, 520, 1300), (-1100, 300, 2010, 2010), (1650, 2500, 1800, 1490)): b.loft("band", f"yz({x})", scaled(U, r, 0, zc), f"yz({y})", scaled(U, q, 0, zc), note="Kırmızı kuşak" if x < -4000 else "")
    f = c.part("fins", "kuyruk yüzgeçleri", BLUE); f.py("fin", [(2600, zc), (4500, zc), (4900, zc+1700), (4000, zc+1700), (2700, zc+1000)], -70, 70, note="Üst yüzgeç"); f.pz("side_fin", [(2700, -900), (4000, -1750), (4900, -1750), (4500, 0), (4900, 1750), (4000, 1750), (2700, 900)], zc-70, zc+70, note="Yan yüzgeçler")
    g = c.part("gondola", "yolcu kabini", WOOD); g.py("gondola", [(-1500, zc-2250), (-1150, zc-2750), (900, zc-2750), (1200, zc-2250), (1200, zc-1750), (-1500, zc-1750)], -620, 620, note="Ahşap yolcu kabini")
    w = c.part("cabin_windows", "kabin pencereleri", GLOW)
    for x in (-1050, -350, 350): w.box("cabin_window", x, x+450, -660, 660, zc-2430, zc-2080, note="Kabin penceresi" if x < -999 else "")
    p = c.part("propeller", "kuyruk pervanesi", BRASS); p.px("blade", [(-1050, zc-180), (-1050, zc+180), (0, zc+80), (1050, zc+180), (1050, zc-180), (0, zc-80)], 4480, 4540, note="Pervane"); p.px("hub", ngon(190, 6, 0, zc), 4250, 4640, note="Pervane göbeği")
    c.move("propeller", ["propeller"], "spin", (4510, 0, zc), (1, 0, 0), 420)
    t = c.part("tethers", "bağlama halatları", ROPE); k = c.part("mast", "bağlama direği", BARK)
    strut(k, "mast", (-5300, 0, 0), (-5000, 0, 6300), 420, 260, "Bağlama direği"); k.box("mast_arm", -5100, -4250, -90, 90, zc-90, zc+90, note="Burun halkası kolu"); k.box("crate", -4400, -3500, -900, 0, 0, 850, note="Yük sandığı"); 
    for x, y in ((2900, -1300), (2900, 1300)): strut(t, "tether", (x, y, 200), (x-900, y*.45, zc-1450), 80, note="Yere inen halat" if y < 0 else ""); k.box("peg", x-110, x+110, y-110, y+110, 0, 480)
    d = c.part("crate_top", "sandık kapağı", RED); d.box("crate_top", -4450, -3450, -950, 50, 800, 980, note="Sandık kapağı")
    c.move("airship", ["hull", "bands", "fins", "gondola", "cabin_windows"], "slide", (0, 0, zc), (0, 0, 1), 60, .3)
    return c

def ruin():
    c = Prop("ruin", "Taş kemer", BIG, "break")
    g = c.part("lawn", "çimen", GRASS); s = c.part("blocks", "taş bloklar", STONE); d = c.part("blocks_dark", "koyu taş bloklar", ROCK); b = c.part("caps", "pirinç başlıklar", BRASS)
    for q in (-1, 1):
        x = q*3000; g.cone("lawn", 1500, 0, 1250, 260, 8, x, 0, "Çimen" if q < 0 else "")
        for i in range(4): (d if i % 2 else s).box("block", x-820+i*30+q*40*(i % 2), x+820-i*30+q*40*(i % 2), -820+i*30, 820-i*30, 180+i*1000, 1150+i*1000, note="Üst üste taş blok" if q < 0 and i < 2 else "")
        b.box("cap", x-900, x+900, -880, 880, 4150, 4450, note="Pirinç başlık" if q < 0 else "")
    n = 7; f = lambda r, a: (r*math.cos(a), 4450+r*.95*math.sin(a))
    for i in range(n):
        if i == 3: continue
        a, e = math.pi*(i+.05)/n, math.pi*(i+.95)/n; (d if i % 2 else s).py("voussoir", [f(2250, a), f(3650, a), f(3650, e), f(2250, e)], -700, 700, note="Kemer taşı" if i < 2 else "")
    k = c.part("keystone", "havada duran kilit taşı", BLUE); a, e = math.pi*3.1/n, math.pi*3.9/n; k.py("keystone", [(x, z+650) for x, z in (f(2150, a), f(3900, a), f(3900, e), f(2150, e))], -780, 780, note="Yerinden yükselmiş kilit taşı")
    r = c.part("rune", "kilit taşındaki ışık", SUN); r.py("rune", ngon(330, 6, 0, 8100), -840, 840, note="Parlayan nişan")
    h = c.part("shards", "havada dönen kırıklar", GLOW)
    for x, z in ((-1000, 8900), (1050, 9100), (150, 9700)): h.cone("shard", 40, z-300, 170, z, 4, x, 0, "Havada duran kırık" if x < -999 else ""); h.cone("shard", 170, z, 40, z+300, 4, x, 0)
    c.move("keystone", ["keystone", "rune"], "slide", (0, 0, 7800), (0, 0, 1), 170, .3); c.move("shards", ["shards"], "spin", (0, 0, 9200), (0, 0, 1), 45)
    v = c.part("ivy", "sarmaşık", LEAF); puff(v, -3700, -900, 100, 700, 1000, 7, note="Dipteki çalı"); v.py("ivy", [(2300, 4400), (3700, 4500), (3600, 3300), (3250, 3700), (3000, 2500), (2650, 3500)], -940, -760, note="Sarkan sarmaşık")
    l = c.part("fallen", "düşmüş taş", STONE); l.box("fallen", 700, 1700, -1500, -700, 0, 700, note="Yere düşmüş blok")
    return c

def tree():
    c = Prop("tree", "Rüzgâr ağacı", BIG, "topple"); meadow(c, 1500, 220)
    s = c.part("stump", "kütük", BARK); s.cone("stump", 620, 0, 400, 900, 7, note="Dipte kalan kütük"); k = c.part("core", "açık renk öz", GLOW); k.cyl("core", 300, 800, 1050, 6, note="Kırılınca görünen öz")
    t = c.part("trunk", "eğri gövde", BARK); strut(t, "trunk", (0, 0, 950), (450, 0, 2500), 620, 480, "Rüzgârla eğilmiş gövde"); strut(t, "trunk", (430, 0, 2400), (1300, 0, 4200), 460, 300); strut(t, "branch", (350, 0, 2400), (-750, -100, 3700), 330, 220, "Yan dal")
    a = c.part("crown_low", "koyu çiçekler", RED); b = c.part("crown", "pembe çiçekler", PINK); d = c.part("crown_top", "açık çiçekler", "#FFD3DB")
    puff(a, -950, -100, 3300, 1250, 1150, 8, note="Yassı çiçek tabakası"); puff(b, 1450, 0, 3900, 1950, 1400, 8, .3, "Ana çiçek tabakası"); puff(d, 1900, 100, 5050, 1250, 1050, 7, .2, "Tepe tabakası"); puff(d, -1000, -100, 4250, 700, 650, 7)
    p = c.part("petals", "uçuşan yapraklar", PINK)
    for x, y, z in ((2700, -900, 3200), (3000, 300, 2500), (2300, -1200, 2300), (3300, -400, 3700)): p.pz("petal", [(x-170, y), (x, y-90), (x+170, y), (x, y+90)], z, z+50, note="Uçuşan yaprak" if x == 2700 else "")
    c.move("crown", ["crown_low", "crown", "crown_top"], "swing", (300, 0, 2400), (0, 1, 0), 3, .45); c.move("petals", ["petals"], "slide", (2700, 0, 3000), (1, 0, -.5), 380, .3)
    return c

def flagpole():
    c = Prop("flagpole", "Bayrak direği", SMALL, "topple")
    b = c.part("plinth", "taş taban", STONE); b.cone("plinth", 650, 0, 480, 420, 6, note="Taş taban"); p = c.part("pole", "direk", WOOD); p.cone("pole", 120, 350, 80, 5700, 6, note="Ahşap direk"); t = c.part("ball", "tepe topu", SUN); t.cone("ball", 90, 5650, 230, 5850, 6, note="Altın top"); t.cone("ball", 230, 5850, 80, 6100, 6)
    c.part("arm", "tulum çemberi", BRASS).box("arm", -80, 260, -50, 50, 5190, 5270, note="Rüzgâr tulumunun kolu")
    N = []
    for i, (x, y, r, q, col) in enumerate(((230, 900, 420, 370, RED), (900, 1550, 370, 310, CLOUD), (1550, 2150, 310, 250, RED), (2150, 2700, 250, 190, CLOUD))):
        z = lambda v: 5230-(v-230)*.12
        n = f"sock_{i+1}"; c.part(n, "rüzgâr tulumu", col).loft("sock", f"yz({x})", ngon(r, 7, 0, 5130), f"yz({y})", ngon(q, 7, 0, 5130), note="Şişmiş rüzgâr tulumu"); N.append(n)
    c.move("windsock", N, "swing", (0, 0, 5230), (0, 0, 1), 20, .7)
    M = []
    for i, (z, col) in enumerate(((4100, BLUE), (3250, SUN), (2400, LEAF))): n = f"flag_{i+1}"; c.part(n, "flama", col).py("flag", [(60, z-330), (1650-i*150, z), (60, z+330)], -35, 35, note="Üçgen flama"); M.append(n)
    c.move("flags", M, "swing", (0, 0, 3250), (0, 0, 1), 26, 1.1)
    return c

def column():
    c = Prop("column", "Taş sütun", SMALL, "break")
    b = c.part("plinth", "sütun tabanı", STONE); b.box("plinth", -780, 780, -780, 780, 0, 380, note="Kare taban"); k = c.part("core", "sıcak renkli iç", CORE); k.cyl("core", 330, 350, 2650, 6, note="Taşların arasında görünen iç")
    d = c.part("drum_a", "alt kasnak", CLOUD); d.cyl("drum", 600, 360, 1250, 9, note="Alt kasnak"); e = c.part("drum_b", "orta kasnak", STONE); e.cyl("drum", 560, 1310, 2050, 9, 40, 0, "Hafif kaymış kasnak"); f = c.part("drum_c", "üst kasnak", CLOUD); f.cyl("drum", 530, 2110, 2700, 9, -20, 0, "Üst kasnak")
    r = c.part("band", "pirinç bilezik", BRASS); r.cyl("band", 640, 420, 560, 9, note="Bilezik")
    t = c.part("capital", "havada duran başlık", BRASS); t.cone("capital", 480, 3150, 780, 3600, 8, note="Havada duran başlık"); u = c.part("slab", "başlık taşı", CLOUD); u.box("slab", -820, 820, -820, 820, 3560, 3800, note="Başlık taşı"); o = c.part("orb", "ışık küresi", SKY); puff(o, 0, 0, 3780, 520, 850, 7, note="Işık küresi", n="orb")
    c.move("capital", ["capital", "slab", "orb"], "slide", (0, 0, 3500), (0, 0, 1), 130, .45)
    g = c.part("rubble", "döküntü", ROCK)
    for x, y, q in ((-1050, -500, 330), (1000, -650, 260)): g.cone("rubble", q, 0, q*.6, q*.9, 5, x, y, "Dökülmüş taş" if x < 0 else "")
    return c

def birdhouse():
    c = Prop("birdhouse", "Kuş evi", SMALL, "break")
    p = c.part("post", "direk", BARK); strut(p, "post", (0, 0, 0), (60, 0, 1500), 190, 150, "Direk"); p.box("knee", -420, 480, -60, 60, 1380, 1500, note="Taşıyıcı kol")
    h = c.part("house", "kuş evi", SKY); h.py("house", [(-430, 1480), (490, 1480), (490, 2080), (30, 2480), (-430, 2080)], -420, 420, note="Mavi kuş evi")
    r = c.part("roof", "çatı", RED); r.py("roof", [(-620, 1930), (30, 2480), (680, 1930), (680, 2080), (30, 2640), (-620, 2080)], -580, 560, note="Kırmızı çatı")
    d = c.part("holes", "giriş deliği", DARK); d.py("hole", ngon(170, 7, 30, 1960), -450, -380, note="Giriş deliği"); q = c.part("perch", "tünek", BRASS); q.box("perch", -20, 80, -680, -380, 1640, 1720, note="Tünek")
    b = c.part("birds", "kuşlar", SUN); w = c.part("bird_wings", "kuş kanatları", CLOUD)
    for i, z in enumerate((1950, 2350, 1650)):
        a = 2*math.pi*i/3+.4; x, y = 30+1000*math.cos(a), 1000*math.sin(a); C, S = -math.sin(a), math.cos(a); P = lambda u, v: (x+u*C-v*S, y+u*S+v*C)
        b.pz("bird", [P(-200, 0), P(-60, -90), P(120, -70), P(210, 0), P(120, 70), P(-60, 90)], z-70, z+90, note="Uçan kuş" if i == 0 else ""); w.pz("bird_wing", [P(-60, -290), P(70, -40), P(70, 40), P(-60, 290), P(-70, 0)], z+40, z+75)
    c.move("birds", ["birds", "bird_wings"], "spin", (30, 0, 1950), (0, 0, 1), 95)
    meadow(c, 620, 120, k=7)
    return c

def chimes():
    c = Prop("chimes", "Rüzgâr çanı", BIG, "break"); meadow(c, 2000, 150, 1.25, .6)
    p = c.part("posts", "direkler", BARK)
    for s in (-1, 1): strut(p, "post", (s*1750, 0, 0), (s*1500, 0, 3700), 330, 260, "Eğik direk" if s < 0 else "")
    p.box("beam", -1950, 1950, -150, 150, 3500, 3780, note="Üst kiriş")
    r = c.part("roof", "kalkık çatı", BLUE); r.py("roof", [(-2500, 4050), (-2100, 3760), (2100, 3760), (2500, 4050), (1000, 4250), (0, 4750), (-1000, 4250)], -560, 560, note="Uçları kalkık çatı"); q = c.part("ridge", "çatı topu", SUN); q.cone("ridge", 240, 4650, 60, 5250, 6, note="Tepe topu")
    t = c.part("tubes", "çan boruları", BRASS); u = c.part("tubes_blue", "açık mavi borular", SKY); o = c.part("strings", "ipler", ROPE)
    for i, (x, L) in enumerate(((-1050, 1250), (-620, 1600), (-190, 1950), (240, 1750), (670, 1400), (1100, 1050))): z = 3150; (u if i % 2 else t).cyl("tube", 135, z-L, z, 6, x, 0, "Çan borusu" if i < 2 else ""); o.box("string", x-25, x+25, -25, 25, z-60, 3560, note="İp" if i == 0 else "")
    c.move("tubes", ["tubes", "tubes_blue", "strings"], "swing", (0, 0, 3560), (1, 0, 0), 11, .8)
    k = c.part("clapper", "çan yaprağı", RED); k.py("clapper", [(30, 700), (330, 380), (30, 60+140), (-270, 380)], -30, 30, note="Rüzgârı tutan yaprak"); k.box("clapper_rope", 5, 55, -25, 25, 650, 1290); c.move("clapper", ["clapper"], "swing", (30, 0, 1290), (1, 0, 0), 24, 1.1)
    return c

def pinwheels():
    c = Prop("pinwheels", "Rüzgârgülü çiçekler", SMALL, "break"); meadow(c, 900, 130, 1.15, .75, 7)
    s = c.part("stems", "saplar", GRASS)
    for i, (x, y, h, r, a, b) in enumerate(((0, 0, 1850, 620, RED, CLOUD), (-720, -200, 1150, 460, SUN, BLUE), (700, -250, 1350, 480, BLUE, CLOUD))):
        strut(s, "stem", (x*.7, y, 0), (x, y, h), 110, 80, "Sap" if i == 0 else ""); s.pz("leaf", [(x*.7, y-60), (x*.7+330, y-150), (x*.7+420, y), (x*.7, y+60)], h*.4, h*.4+60)
        A, B, H = c.part(f"petal_a{i}", "çark yaprağı", a), c.part(f"petal_b{i}", "çark yaprağı", b), c.part(f"hub_{i}", "çark göbeği", SUN if a != SUN else RED)
        for j in range(6):
            t = 2*math.pi*j/6; e = lambda q, d: (x+q*math.cos(t+d), h+q*math.sin(t+d)); (B if j % 2 else A).py("petal", [e(50, 0), e(r*.92, -.3), e(r, .22), e(r*.48, .55)], y-150, y-110, note="Kıvrık yaprak" if j == 0 else "")
        H.py("hub", ngon(r*.2, 4, x, h), y-210, y-20, note="Göbek"); c.move(f"wheel_{i}", [f"petal_a{i}", f"petal_b{i}", f"hub_{i}"], "spin", (x, y-130, h), (0, 1, 0), (170, -240, 210)[i])
    return c

def cloud():
    c = Prop("cloud", "Bulut", SMALL, "break")
    b = c.part("under", "gölgeli taban", SHADE); puff(b, -780, 150, 0, 560, 900, 7, note="Yandaki topak"); puff(b, 800, 100, 0, 520, 800, 7, .3)
    a = c.part("puffs", "ak topaklar", CLOUD); puff(a, -260, 0, 150, 800, 1250, 8, .2, "Ana topak"); puff(c.part("puff_high", "yüksek topak", CLOUD), 430, 60, 420, 640, 1230, 6, .1, "Yandan taşan yüksek topak")
    d = c.part("small_puffs", "ön topaklar", CLOUD); puff(d, -480, -560, 0, 430, 640, 7, note="Öndeki küçük topak"); puff(d, 430, -600, 0, 380, 540, 7, .4)
    s = c.part("sparks", "içindeki ışıltılar", SUN)
    for x, y, z in ((-1130, -150, 1300), (1180, -250, 1250), (-300, -250, 1850)): s.py("spark", [(x+q*math.sin(math.pi*i/4), z+q*math.cos(math.pi*i/4)) for i in range(8) for q in ((190, 65)[i % 2],)], y-35, y+35, note="Işıltı" if x < -999 else "")
    c.move("puffs", ["under", "puffs", "puff_high", "small_puffs"], "pulse", (0, 0, 0), (0, 0, 1), .06, .5); c.move("sparks", ["sparks"], "slide", (0, -200, 1500), (0, 0, 1), 110, .7)
    return c

ALL = [clocktower, cloudarch, windmill, balloon, ropebridge, floatrock, turbine, airship, ruin, tree, flagpole, column, birdhouse, chimes, pinwheels, cloud]
PLACES = {"clocktower": (0, 26000), "cloudarch": (24000, 26000), "windmill": (-15000, 26000), "turbine": (-27000, 26000), "balloon": (41000, 26000), "airship": (-34000, 9500), "floatrock": (-22000, 9500), "ropebridge": (-10500, 9500),
          "ruin": (12000, 9500), "tree": (19000, 9500), "chimes": (25500, 9500), "flagpole": (31000, 9500), "column": (35000, 9500), "birdhouse": (38000, 9500), "pinwheels": (41000, 9500), "cloud": (44500, 9500)}
if __name__ == "__main__": main(ALL, "Gökyüzü Adaları çevresi", PLACES)
