"""Uzay çevresi: 1 simge, 1 yol üstü kemer, 3 büyük, 6 orta, 5 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Oyuncak gibi, dost canlısı keşif üssü. Karanlık dünya: lomboz, lamba ve kristaller doygun parlak renk, gövdeler beyaz ve orta ton."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
WHITE, STEEL, GREY, NAVY, SOIL, ROCKC, ROCKD = "#F2F4F8", "#C3C8DA", "#8B8FA3", "#343C6B", "#6E6A96", "#8580AE", "#514D78"
ORANGE, SUN, CYAN, PINK, VIOLET, BLUE, LIME, TEAL, RED, WARM, CORE, STEAM = "#FF6A2B", "#FFC22E", "#4FE3FF", "#FF3FA4", "#8C6BFF", "#2F7BFF", "#8CFF5A", "#16C7B0", "#FF3B4A", "#FFD75A", "#C4502A", "#CFE4FF"
MEDIUM = 1200   # §9: orta modeller büyük sınırını paylaşır

def scaled(unit, r, cx=0, cy=0):
    r, cx, cy = round(r, 2), round(cx, 2), round(cy, 2); return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in unit]
ROCK = [(k*math.cos(2*math.pi*i/8), k*math.sin(2*math.pi*i/8)) for i, k in enumerate((1, .84, 1.06, .88, 1.03, .9, 1.05, .86))]
def lump(p, n, r, z0, k, z1, cx=0, cy=0, u=ROCK, note=""): p.loft(n, f"xy({z0:g})", scaled(u, r, cx, cy), f"xy({z1:g})", scaled(u, r*k, cx, cy), note=note)
def ground(c, r, h=130, col=SOIL, name="soil"): lump(c.part(name, "ay toprağı", col), name, r, 0, .84, h, note="Ay toprağı öbeği")
def strut(p, n, a, b, w, d=None, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def arc(cx, cy, r0, r1, a0, a1, n):
    f = lambda r, i: (cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n)))
    return [f(r1, i) for i in range(n+1)]+[f(r0, i) for i in range(n, -1, -1)]
def ball(p, n, r, x, y, z, k=8, note="", q=((-.92, .42), (-.35, .94), (.35, .94), (.92, .42))):
    for i, ((a, s), (b, t)) in enumerate(zip(q, q[1:])): p.cone(n, r*s, z+r*a, r*t, z+r*b, k, x, y, note if i == 0 else "")
def seat(p, o, z, x):
    f = p.nm("seat"); v = lambda q: "["+", ".join(f"{round(a, 6):.9g}" for a in q)+"]"
    p.l.append(f"  frame {f} = place(origin: {v(o)}, z: {v(z)}, x: {v(x)})"); return f
def on(p, f, n, poly, h, note=""):
    """Eğik düzlemde çizim, çerçevenin z'si boyunca h uzatılır."""
    from carkit import P
    n = p.nm(n); p.note(note); p.l += [f"  sketch {n}_plan on {f} {{ outline = polygon({P(poly)}) }}", f"  {n} = extrude({n}_plan, {h:g})"]
def lathe(p, n, prof, o, ax, x, k=12, cut=False, note=""):
    """prof: [(yarıçap, eksen boyunca)]; eğik eksenli çokgen torna."""
    for i, ((a, h), (b, g)) in enumerate(zip(prof, prof[1:])):
        F = [seat(p, [o[j]+ax[j]*v for j in range(3)], ax, x) for v in (h, g)]; p.loft(n, F[0], ngon(a, k), F[1], ngon(b, k), note=note if i == 0 else "", cut=cut)
def gem(p, n, r, h, x, y, z, lx=0, ly=0, k=6, note=""):
    m = h*.64; p.loft(n, f"xy({z:g})", ngon(r*.74, k, x, y), f"xy({z+m:g})", ngon(r, k, x+lx*.64, y+ly*.64), note=note)
    p.loft(n+"_tip", f"xy({z+m:g})", ngon(r, k, x+lx*.64, y+ly*.64), f"xy({z+h:g})", ngon(r*.14, k, x+lx, y+ly))
def tilt(a, b):
    """x'e a, y'ye b eğik birim dik ve düzlemin iki ekseni."""
    nz = (a, b, math.sqrt(1-a*a-b*b)); l = math.hypot(nz[0], nz[2]); ex = (nz[2]/l, 0, -nz[0]/l)
    return nz, ex, (nz[1]*ex[2]-nz[2]*ex[1], nz[2]*ex[0]-nz[0]*ex[2], nz[0]*ex[1]-nz[1]*ex[0])
def crate(c, n, col, glow, cx, cy, s, z, h, e=110):
    c.part(n, "kargo kutusu", col).box("crate", cx-s, cx+s, cy-s, cy+s, z, z+h, note="Kutu"); f = c.part(n+"_trim", "köşebent", WHITE); q = 45
    for sx in (-1, 1):
        for sy in (-1, 1): X, Y = (sorted((cx+sx*(s-e), cx+sx*(s+q))), sorted((cy+sy*(s-e), cy+sy*(s+q)))); f.box("corner", *X, *Y, z, z+h+q, note="Köşebent" if sx+sy == -2 else "")
    m = z+h/2; r = s*.5; c.part(n+"_glow", "ışıklı etiket", glow).py("label", [(cx-r,m),(cx,m-r),(cx+r,m),(cx,m+r)], cy-s-40, cy+s+40, note="Işıklı eşkenar dörtgen")

def launchtower():
    """Keşif roketi: yuvarlak gövdeli, lombozlu, dört ayaklı mürettebat aracı ve hizmet kulesi. Olayda roket yükselir, kollar açılır."""
    c = Prop("launchtower", "Fırlatma kulesi ve roket", HERO, "break"); X = 1900
    s = c.part("pad", "fırlatma pisti", GREY); s.cone("pad", 6900, 0, 6500, 700, 8, note="Sekizgen pist"); r = c.part("pad_ring", "pist çemberi", SUN); r.cyl("pad_ring", 3700, 690, 780, 12, X, 0, "Sarı iniş çemberi"); d = c.part("pad_mark", "pist ortası", NAVY); d.cyl("pad_mark", 3150, 690, 830, 12, X, 0, "Koyu orta")
    l = c.part("pad_lamps", "pist lambaları", CYAN)
    for i in range(8): a = math.radians(45*i+22.5); l.cone("pad_lamp", 330, 650, 230, 1150, 6, 6150*math.cos(a), 6150*math.sin(a), "Pist lambası" if i == 0 else "")
    # roket
    b = c.part("hull", "roket gövdesi", WHITE); K = 12
    c.part("hull_core", "sıcak iç", CORE).cyl("core", 1500, 3600, 15000, 8, X, 0, "Kırılınca görünen sıcak iç")
    for z0, r0, z1, r1 in ((3000,1700,6200,2720), (7000,2800,11800,2800), (11800,2800,15200,2300)): b.cone("hull", r0, z0, r1, z1, K, X, 0, "Tombul gövde" if z0 == 3000 else "")
    o = c.part("bands", "turuncu kuşak ve burun", ORANGE); o.cone("belt", 2720, 6200, 2800, 7000, K, X, 0, "Turuncu kuşak"); o.cone("nose", 2300, 15200, 1750, 16900, K, X, 0, "Yuvarlak burun"); o.cone("nose_top", 1750, 16900, 800, 18000, K, X, 0)
    f = c.part("fins", "ayak kanatları", ORANGE); q = [(1300,3400),(1300,6000),(2650,7000),(3700,4900),(4050,900),(3400,830),(3000,2700)]
    for k in (1, -1): f.py("fin", [(X+k*x, z) for x, z in q][::k], -210, 210, note="Ayaklı kanat" if k > 0 else ""); f.px("fin", [(k*x, z) for x, z in q][::k], X-210, X+210)
    g = c.part("port_rings", "lomboz halkaları", SUN); w = c.part("ports", "lombozlar", CYAN)
    for z, R in ((12300, 1200), (9000, 900)): g.py("port_ring", ngon(R, 10, X, z), -2930, 2930, note="Lomboz halkası" if R > 1000 else ""); w.py("port", ngon(R*.72, 10, X, z), -3010, 3010, note="Işıklı lomboz" if R > 1000 else "")
    e = c.part("bell", "motor çanı", NAVY); e.cone("bell", 1450, 2050, 950, 3050, 10, X, 0, "Motor çanı"); h = c.part("glow", "motor ışığı", WARM); h.cone("glow", 350, 900, 1050, 2100, 8, X, 0, "Motorun sıcak ışığı")
    t = c.part("nose_star", "burun topu", PINK); ball(t, "nose_ball", 520, X, 0, 18350, 6, "Burun topu")
    c.move("rocket", ["hull", "hull_core", "bands", "fins", "port_rings", "ports", "bell", "glow", "nose_star"], "slide", (X, 0, 9000), (0, 0, 1), 60000, .03, "event")
    p = c.part("steam", "buhar öbekleri", STEAM)
    for x, y, R in ((-1900,-3300,900), (1500,-4300,1150), (4900,-2700,1000), (5000,2700,1100), (700,4000,1000)): ball(p, "steam", R, x+0, y, 700+R*.55, 6, "Buhar öbeği" if R == 900 else "", ((-.6, .8), (.1, 1), (.75, .6)))
    c.move("steam", ["steam"], "pulse", (X, 0, 700), (0, 0, 1), .05, .5)
    # hizmet kulesi
    T, a = -4100, 1250
    for i, (z0, z1, n) in enumerate(((650, 6600, "low"), (6600, 12800, "mid"), (12800, 18800, "high"))):
        k = c.part("tower_"+n, "kule katı", VIOLET if i != 1 else "#6F7BFF")
        for sx in (-1, 1):
            for sy in (-1, 1): k.box("post", T+sx*a-170, T+sx*a+170, sy*a-170, sy*a+170, z0, z1, note="Kule dikmesi" if sx+sy == -2 else "")
        k.box("tower_deck", T-1650, T+1650, -1650, 1650, z1-350, z1, note="Kat döşemesi")
        for y in (-1, 1): k.py("brace", [(T-1200,z0+200),(T-800,z0+200),(T+1200,z1-500),(T+800,z1-500)] if (i+(y > 0)) % 2 == 0 else [(T+800,z0+200),(T+1200,z0+200),(T-800,z1-500),(T-1200,z1-500)], y*a-90, y*a+90, note="Çapraz" if y < 0 else "")
    v = c.part("lift", "asansör", SUN); v.box("lift", T-750, T+750, -800, 800, 850, 2900, note="Asansör kabini")
    m = c.part("arms", "hizmet kolları", WHITE); u = c.part("arm_glow", "kol ışıkları", LIME)
    for z in (8300, 14300): x1 = X-2880 if z < 9000 else X-2560; m.box("arm", T+1000, x1, -480, 480, z, z+850, note="Biniş köprüsü" if z < 9000 else ""); u.box("arm_light", T+2100, x1-350, -540, 540, z+280, z+560, note="Köprü ışığı" if z < 9000 else "")
    c.move("arms", ["arms", "arm_glow"], "hinge", (T+1250, 0, 11000), (0, 0, 1), -80, trigger="event")
    n = c.part("cabin", "kontrol odası", WHITE); n.taper("cabin", (T-1700,T+1700,-1700,1700), 18750, (T-1350,T+1350,-1350,1350), 20900, "Kontrol odası"); y = c.part("cabin_glow", "oda pencereleri", WARM)
    y.box("cabin_window", T-1250, T+1250, -1690, 1690, 19350, 20250, note="Sıcak pencere"); y.box("cabin_window", T-1690, T+1690, -1150, 1150, 19360, 20240)
    j = c.part("beacon", "tepe lambası", PINK); j.box("beacon_bar", T-1200, T+1200, -170, 170, 21500, 21850, note="Dönen ışık kolu"); j.cone("beacon_hub", 330, 20800, 230, 22400, 6, T, 0, "Tepe lambası"); c.move("beacon", ["beacon"], "spin", (T, 0, 21600), (0, 0, 1), 130); return c

def ringarch():
    c = Prop("ringarch", "Halka kemer", BIG, "solid"); Z = 300   # iç açıklık 19 m; |x| = 7 m'de yaklaşık 6,8 m
    w = c.part("blocks", "halka blokları", WHITE); o = c.part("links", "ara halkalar", ORANGE); g = c.part("strip", "iç ışık", CYAN); l = c.part("panels", "blok ışıkları", PINK)
    S = 180/(7+6*.34); L = S*.34; a = 0
    for i in range(7):
        w.py("block", arc(0, Z, 9750, 11500, a, a+S, 2), -850, 850, note="Halka bloğu" if i == 0 else ""); l.py("panel", arc(0, Z, 10350, 10900, a+S*.22, a+S*.78, 1), -930, 930, note="Blok ışığı" if i == 0 else ""); a += S
        if i < 6: o.py("link", arc(0, Z, 9950, 11250, a-.6, a+L+.6, 1), -600, 600, note="Ara halka" if i == 0 else ""); a += L
    g.py("strip", arc(0, Z, 9560, 9960, 1, 179, 14), -300, 300, note="İçte boydan boya ışık")
    b = c.part("feet", "ayaklar", GREY); d = c.part("feet_top", "ayak bilezikleri", NAVY)
    for sx in (-1, 1): x = sx*10900; b.taper("foot", (x-1700,x+1700,-2200,2200), 0, (x-1150,x+1150,-1300,1300), 1500, "Geniş ayak" if sx < 0 else ""); d.box("collar", x-1290, x+1290, -1230, 1230, 1450, 1900, note="Bilezik" if sx < 0 else "")
    r = c.part("cart", "halka üstünde gezen bakım arabası", SUN); r.py("cart", [(-900,Z+11330),(900,Z+11330),(780,Z+12000),(-780,Z+12000)], -620, 620, note="Bakım arabası"); t = c.part("cart_glow", "araba lambası", LIME); t.box("cart_lamp", -420, 420, -420, 420, Z+11990, Z+12420, note="Araba lambası")
    c.move("cart", ["cart", "cart_glow"], "swing", (0, 0, Z), (0, 1, 0), 58, .06)
    return c

def dome():
    c = Prop("dome", "Kubbe", BIG, "break"); K = 12
    b = c.part("ring", "taban halkası", WHITE); b.cone("ring", 6000, 0, 5600, 1300, K, note="Taban halkası"); c.part("core", "sıcak iç", CORE).cone("core", 4300, 1200, 2600, 5000, 8, note="Kırılınca görünen sıcak iç")
    g = c.part("glass_low", "cam kuşak", BLUE); g.cone("glass_low", 5250, 1300, 4750, 3500, K, note="Mavi cam kuşak"); m = c.part("glass_mid", "üst cam", "#4AA3FF"); m.cone("glass_mid", 4750, 3500, 3350, 5500, K, note="Üst cam"); t = c.part("glass_top", "tepe cam", CYAN); t.cone("glass_top", 3350, 5500, 1300, 6650, K, note="Parlak tepe")
    r = c.part("ribs", "kubbe kaburgaları", WHITE); q = [(5250,1300),(4750,3500),(3350,5500),(1300,6650)]; e = [(5560,1250),(5030,3640),(3540,5760),(1350,6960)]
    poly = [(x, z) for x, z in e]+[(-x, z) for x, z in e[::-1]]+[(-x*.94, z*.97) for x, z in q]+[(x*.94, z*.97) for x, z in q[::-1]]
    for i in range(3): a = math.radians(60*i+30); on(r, seat(r, (-math.sin(a)*-130, math.cos(a)*-130, 0), (-math.sin(a), math.cos(a), 0), (-math.cos(a), -math.sin(a), 0)), "rib", poly, 260, "Kaburga" if i == 0 else "")
    h = c.part("hub", "tepe başlığı", ORANGE); h.cone("hub", 1450, 6600, 1000, 7250, 8, note="Turuncu başlık")
    k = c.part("airlock", "giriş tüneli", WHITE); A = [(-1500,0),(1500,0),(1500,1900),(1000,2800),(-1000,2800),(-1500,1900)]; k.py("airlock", A, -7600, -4900, note="Giriş tüneli")
    o = c.part("airlock_ring", "kapı halkası", ORANGE); o.py("door_ring", [(x*1.16, z*1.1) for x, z in A], -7900, -7400, note="Turuncu kapı halkası"); d = c.part("door", "ışıklı kapı", WARM); d.py("door", [(x*.72, 100+z*.78) for x, z in A], -7990, -7300, note="Sıcak ışıklı kapı")
    # sera
    s = c.part("green_base", "sera tabanı", GREY); s.cyl("green_base", 2350, 0, 800, 10, 7300, 700, "Sera tabanı"); s.box("tunnel", 4900, 6000, 150, 1250, 300, 1700, note="Bağlantı"); v = c.part("greenhouse", "ışıklı sera", LIME); v.cone("green_low", 2100, 790, 1750, 2000, 10, 7300, 700, "Yeşil sera"); v.cone("green_top", 1750, 2000, 700, 2850, 10, 7300, 700)
    a = c.part("antenna", "döner anten", PINK); a.cyl("antenna_rod", 110, 7200, 9000, 6, note="Direk"); a.box("antenna_bar", -1300, 1300, -130, 130, 8500, 8780, note="Dönen kol"); a.box("antenna_end", 1000, 1300, -380, 380, 8250, 9030)
    c.move("antenna", ["antenna"], "spin", (0, 0, 8600), (0, 0, 1), 90); return c

def dish():
    c = Prop("dish", "Dev anten", BIG, "topple"); O = (0, -500, 7300); ax = (0, -.8, .6); ex = (1, 0, 0)
    b = c.part("house", "taban odası", WHITE); b.taper("house", (-2600,2600,-2300,2300), 0, (-2200,2200,-1900,1900), 2300, "Taban odası"); c.part("house_core", "sıcak iç", CORE).box("core", -1500, 1500, -1300, 1300, 200, 2400, note="Sıcak iç")
    w = c.part("house_glow", "pencereler", WARM); w.box("window", -1500, 1500, -2280, 2280, 900, 1600, note="Sıcak pencere"); o = c.part("roof", "çatı kuşağı", ORANGE); o.cone("roof", 2500, 2250, 1700, 3100, 8, note="Turuncu döner taban")
    p = c.part("column", "döner kule", GREY); p.cone("column", 1150, 3050, 800, 5600, 8, note="Kule"); p.box("yoke", -1100, 1100, -600, 900, 5500, 7200, note="Çatal")
    d = c.part("bowl", "çanak", WHITE); lathe(d, "bowl", [(1100, 0), (3900, 900), (5400, 2100)], O, ax, ex, 12, note="Çanak"); lathe(d, "bowl_hollow", [(1300, 500), (3700, 1150), (5250, 2101)], O, ax, ex, 12, True, "Çanağın içi")
    r = c.part("bowl_ring", "çanak kenarı", ORANGE)
    F = seat(r, [O[i]+ax[i]*2000 for i in range(3)], ax, ex)
    for a in (0, 180): on(r, F, "rim", arc(0, 0, 5150, 5650, a+15, a+195, 6), 260, "Turuncu kenar" if a == 0 else "")
    g = c.part("bowl_glow", "ışıklı göbek", CYAN); lathe(g, "bowl_glow", [(1500, 480), (1250, 760)], O, ax, ex, 8, note="Işıklı göbek")
    h = c.part("horn", "alıcı", PINK); lathe(h, "horn", [(170, 700), (170, 3600)], O, ax, ex, 6, note="Alıcı kolu"); lathe(h, "horn_head", [(620, 3500), (380, 4300)], O, ax, ex, 6, note="Alıcı")
    c.move("dish", ["bowl", "bowl_ring", "bowl_glow", "horn"], "swing", (0, 100, 6500), (0, 0, 1), 32, .12); return c

def planet():
    c = Prop("planet", "Halkalı gezegen", BIG, "solid"); Z, R = 7600, 3500
    ground(c, 3900, 700, ROCKD); b = c.part("emitter", "taşıyıcı taban", GREY); b.cone("emitter", 2500, 650, 1900, 1500, 10, note="Taşıyıcı taban"); e = c.part("emitter_glow", "taşıyıcı ışık", CYAN); e.cone("emitter_glow", 1500, 1450, 1000, 1900, 10, note="Işıklı göbek")
    h = c.part("prongs", "taşıyıcı kollar", ORANGE)
    for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1)): strut(h, "prong", (x*2000, y*2000, 1300), (x*2900, y*2900, 3300), 420, note="Taşıyıcı kol" if x == 1 else "")
    p = c.part("planet_low", "gezegen altı", VIOLET); q = c.part("planet_mid", "gezegen ortası", PINK); s = c.part("planet_top", "gezegen üstü", ORANGE); K = 12
    p.cone("south", R*.35, Z-R*.96, R*.8, Z-R*.62, K, note="Güney"); p.cone("south", R*.8, Z-R*.62, R*.98, Z-R*.22, K); q.cone("equator", R*.98, Z-R*.22, R*.98, Z+R*.22, K, note="Ekvator"); s.cone("north", R*.98, Z+R*.22, R*.8, Z+R*.62, K, note="Kuzey"); s.cone("north", R*.8, Z+R*.62, R*.35, Z+R*.96, K)
    t = c.part("spots", "kraterler", SUN); t.py("spot", ngon(620, 7, -900, Z+300), -3560, 3560, note="Parlak benek"); t.py("spot", ngon(420, 7, 1100, Z-1000), -3420, 3420); t.px("spot", ngon(560, 7, 300, Z+200), -3560, 3560)
    c.move("planet", ["planet_low", "planet_mid", "planet_top", "spots"], "spin", (0, 0, Z), (0, 0, 1), 14)
    nz, ex, ey = tilt(-.34, -.34); o = c.part("orbit", "halka", CYAN); f = seat(o, [(0, 0, Z)[i]-nz[i]*90 for i in range(3)], nz, ex)
    for a in (0, 180): on(o, f, "orbit", arc(0, 0, 4500, 5700, a, a+180, 8), 180, "Eğik halka" if a == 0 else "")
    o2 = c.part("orbit_outer", "dış halka", WARM); f = seat(o2, [(0, 0, Z)[i]-nz[i]*60 for i in range(3)], nz, ex)
    for a in (0, 180): on(o2, f, "orbit_outer", arc(0, 0, 5950, 6450, a, a+180, 8), 120, "Dış halka" if a == 0 else "")
    m = c.part("moons", "uydular", WHITE)
    for a, k in ((40, 800), (200, 520)): u, v = 5600*math.cos(math.radians(a)), 5600*math.sin(math.radians(a)); ball(m, "moon", k, *((0, 0, Z)[i]+ex[i]*u+ey[i]*v for i in range(3)), 7, "Küçük uydu" if k == 800 else "")
    c.move("orbit", ["orbit", "orbit_outer", "moons"], "spin", (0, 0, Z), nz, 24); return c

def solar():
    c = Prop("solar", "Güneş paneli", MEDIUM, "topple"); ground(c, 1900)
    b = c.part("foot", "ayak", GREY); b.cone("foot", 1150, 100, 700, 700, 8, note="Ayak"); p = c.part("post", "direk", WHITE, True); p.cone("post", 330, 650, 260, 3300, 8, note="Direk"); h = c.part("hinge", "mafsal", ORANGE); h.box("hinge", -650, 650, -420, 420, 3100, 3560, note="Mafsal")
    ax = (0, -.64, math.sqrt(1-.64**2)); ex = (1, 0, 0); O = (0, 0, 3800); w = c.part("panel", "panel çerçevesi", WHITE); f = seat(w, O, ax, ex)
    for s in (-1, 1): on(w, f, "panel", [(s*x, y) for x, y in ((200,-1900),(3900,-1900),(4250,-1500),(4250,1500),(3900,1900),(200,1900))][::s], 170, "Panel kanadı" if s < 0 else "")
    on(w, f, "spar", box2(-230, 230, -500, 500), 150, "Orta kiriş"); g = c.part("cells", "güneş gözeleri", BLUE); f = seat(g, [O[i]+ax[i]*140 for i in range(3)], ax, ex); y2 = c.part("cells_b", "açık gözeler", "#45B4FF"); f2 = seat(y2, [O[i]+ax[i]*140 for i in range(3)], ax, ex)
    for s in (-1, 1):
        for i in range(3):
            for j in range(2): x = (400+i*1240)*s; q, F = (g, f) if (i+j) % 2 == 0 else (y2, f2); on(q, F, "cell", box2(min(x, x+s*1120), max(x, x+s*1120), -1680+j*1730, -50+j*1730), 110, "Göze" if s < 0 and i == 0 else "")
    c.move("panel", ["panel", "cells", "cells_b"], "swing", (0, 0, 3700), (0, 0, 1), 20, .12)
    k = c.part("battery", "akü kutusu", TEAL); k.box("battery", 900, 1900, -750, 250, 100, 1300, note="Akü"); l = c.part("charge", "şarj ışığı", LIME)
    for i in range(3): l.box("charge", 1040+i*260, 1220+i*260, -800, -700, 350, 700+i*180, note="Şarj çubuğu" if i == 0 else "")
    return c

def landingpad():
    c = Prop("landingpad", "İniş rampası", MEDIUM, "break")
    d = c.part("deck", "pist", GREY); d.cone("deck", 3900, 900, 4300, 1400, 8, note="Sekizgen pist"); g = c.part("legs", "pist ayakları", NAVY)
    for x in (-1, 1):
        for y in (-1, 1): strut(g, "leg", (x*2900, y*2900, 0), (x*2200, y*2200, 1000), 620, note="Ayak" if x+y == -2 else "")
    s = c.part("target", "iniş çemberi", SUN); s.cyl("target", 2900, 1380, 1450, 12, note="Sarı çember"); t = c.part("target_in", "çember içi", NAVY); t.cyl("target_in", 2350, 1390, 1500, 12, note="Koyu orta")
    r = c.part("ramp", "rampa", ORANGE); r.px("ramp", [(-6900,0),(-3700,0),(-3700,1390),(-4100,1390),(-6900,160)], -1100, 1100, note="Yük rampası"); l = c.part("lamps", "pist lambaları", PINK)
    for i in range(8):
        a = math.radians(45*i+22.5); l.cone("lamp", 280, 1380, 180, 1900, 6, 3850*math.cos(a), 3850*math.sin(a), "Pist lambası" if i == 0 else "")
    # inen kapsül
    b = c.part("lander_low", "kapsül altı", SUN); b.cone("lander_low", 1150, 2900, 1600, 3500, 8, note="Altın kaplı alt gövde"); b.cone("lander_low", 1600, 3500, 1500, 4000, 8)
    w = c.part("lander", "kapsül", WHITE); w.cone("lander", 1400, 4000, 1300, 5000, 8, note="Kapsül"); w.cone("lander", 1300, 5000, 600, 5850, 8); v = c.part("lander_glow", "kapsül penceresi", CYAN); v.py("port", ngon(560, 8, 0, 4650), -1420, 1420, note="Lomboz")
    k = c.part("lander_legs", "kapsül ayakları", STEEL)
    for x in (-1, 1):
        for y in (-1, 1): strut(k, "lander_leg", (x*1750, y*1750, 1950), (x*1000, y*1000, 3700), 190, note="İniş ayağı" if x+y == -2 else ""); k.box("lander_foot", x*1750-330, x*1750+330, y*1750-330, y*1750+330, 1850, 1980, note="Taban" if x+y == -2 else "")
    f = c.part("lander_flame", "iniş ışığı", CYAN); f.cone("lander_flame", 250, 1950, 800, 2950, 8, note="Yumuşak iniş ışığı"); a = c.part("lander_top", "kapsül anteni", PINK); a.cone("lander_top", 330, 5800, 200, 6500, 6, note="Tepe lambası")
    c.move("lander", ["lander_low", "lander", "lander_glow", "lander_legs", "lander_flame", "lander_top"], "slide", (0, 0, 4000), (0, 0, 1), 320, .22); return c

def fueltank():
    c = Prop("fueltank", "Yakıt tankı", MEDIUM, "burst"); Z, R = 3500, 2300; ground(c, 2900)
    c.part("core", "sıcak iç", CORE).cone("core", 1500, Z-1300, 1500, Z+1300, 8, note="Sıcak iç"); b = c.part("tank_low", "tank altı", WHITE); t = c.part("tank_top", "tank üstü", WHITE); K = 12
    b.cone("tank", R*.42, Z-R*.95, R*.8, Z-R*.62, K, note="Küre tank"); b.cone("tank", R*.8, Z-R*.62, R, Z-R*.18, K); o = c.part("belt", "turuncu kuşak", ORANGE); o.cyl("belt", R*1.06, Z-R*.2, Z+R*.2, K, note="Kuşak"); t.cone("tank", R, Z+R*.18, R*.8, Z+R*.62, K, note="Üst yarı"); t.cone("tank", R*.8, Z+R*.62, R*.42, Z+R*.95, K)
    g = c.part("legs", "tank ayakları", GREY)
    for x in (-1, 1):
        for y in (-1, 1): strut(g, "leg", (x*1950, y*1950, 60), (x*1500, y*1500, Z), 420, note="Ayak" if x+y == -2 else ""); g.box("leg_foot", x*1950-420, x*1950+420, y*1950-420, y*1950+420, 60, 330)
    w = c.part("gauge", "seviye göstergesi", LIME)
    for i in range(3): w.py("level", box2(-900+i*640, -380+i*640, Z-230, Z+230), -R*1.12, R*1.12, note="Seviye ışığı" if i == 0 else "")
    d = c.part("drop", "damla simgesi", CYAN); d.py("drop", [(0,Z+1650),(-330,Z+1020),(-240,Z+720),(0,Z+610),(240,Z+720),(330,Z+1020)], -2120, 2120, note="Damla simgesi")
    q = c.part("cap", "dolum kapağı", NAVY); q.cone("cap", 900, Z+R*.94, 750, Z+R*1.12, 8, note="Dolum kapağı"); v = c.part("valve", "vana çarkı", PINK); v.cyl("valve_rod", 130, Z+R*1.1, Z+R*1.42, 6, note="Vana mili"); v.box("valve_bar", -850, 850, -140, 140, Z+R*1.3, Z+R*1.4, note="Vana kolu"); v.box("valve_bar", -140, 140, -850, 850, Z+R*1.3, Z+R*1.4)
    c.move("valve", ["valve"], "spin", (0, 0, Z+R*1.3), (0, 0, 1), 50)
    p = c.part("pipe", "boru", STEEL); p.box("pipe", 2150, 2500, -200, 200, 330, Z+150, note="Boru"); p.box("pipe", 1900, 3300, -180, 180, 340, 680); u = c.part("pump", "pompa", TEAL); u.box("pump", 3100, 4100, -550, 550, 0, 1500, note="Pompa kutusu"); return c

def satellite():
    c = Prop("satellite", "Uydu", MEDIUM, "break"); Z = 4700; ground(c, 1700)
    b = c.part("stand", "stand", GREY); b.cone("stand", 1050, 100, 600, 700, 8, note="Taban"); b.cone("stand_pole", 210, 650, 150, Z-900, 6, note="İnce direk"); l = c.part("stand_glow", "taban ışığı", CYAN); l.cyl("stand_glow", 760, 640, 820, 8, note="Işıklı halka")
    g = c.part("bus", "uydu gövdesi", SUN); g.cyl("bus", 900, Z-900, Z+800, 8, note="Altın kaplı gövde"); c.part("bus_core", "sıcak iç", CORE).cyl("core", 550, Z-850, Z+780, 6, note="Sıcak iç")
    w = c.part("bands", "beyaz kuşaklar", WHITE); w.cyl("band", 990, Z-880, Z-600, 8, note="Kuşak"); w.cyl("band", 990, Z+520, Z+800, 8); w.box("arm", -1500, 1500, -110, 110, Z-120, Z+120, note="Kanat kolu")
    f = c.part("frames", "kanat çerçeveleri", STEEL); q = c.part("cells", "güneş gözeleri", BLUE)
    for s in (-1, 1):
        f.box("wing", min(s*1450, s*4500), max(s*1450, s*4500), -70, 70, Z-900, Z+900, note="Kanat" if s < 0 else "")
        for i in range(3):
            for j in (0, 1): x = sorted((s*(1570+i*980), s*(1570+i*980+850))); q.box("cell", *x, -130, 130, Z-790+j*830, Z-40+j*830, note="Güneş gözesi" if s < 0 and i+j == 0 else "")
    d = c.part("dish", "çanak", WHITE); lathe(d, "dish", [(250, 0), (950, 480)], (0, -850, Z), (0, -1, 0), (1, 0, 0), 10, note="Çanak"); e = c.part("dish_glow", "çanak ışığı", CYAN); lathe(e, "dish_glow", [(780, 440), (780, 540)], (0, -850, Z), (0, -1, 0), (1, 0, 0), 10, note="Işıklı çanak"); h = c.part("horn", "alıcı", PINK); lathe(h, "horn", [(110, 500), (190, 1000)], (0, -850, Z), (0, -1, 0), (1, 0, 0), 6, note="Alıcı")
    a = c.part("top", "tepe anteni", ORANGE); a.cone("top", 620, Z+790, 300, Z+1250, 8, note="Tepe"); a.cone("top_rod", 90, Z+1200, 60, Z+2300, 6, note="Anten")
    c.move("satellite", ["bus", "bus_core", "bands", "frames", "cells", "dish", "dish_glow", "horn", "top"], "spin", (0, 0, Z), (0, 0, 1), 26); return c

def crystals():
    c = Prop("crystals", "Kristal öbeği", MEDIUM, "break"); ground(c, 2900, 260, ROCKD); r = c.part("rock", "kaya", ROCKC); lump(r, "rock", 1900, 200, .7, 900, 0, 200, note="Kaya kaide"); lump(r, "rock_side", 900, 100, .6, 650, -1700, -900)
    a = c.part("big", "büyük kristal", CYAN); gem(a, "big", 900, 5600, 100, 300, 700, 300, 200, note="Büyük kristal"); b = c.part("left", "pembe kristal", PINK); gem(b, "left", 640, 3700, -1000, 0, 600, -900, -300, note="Pembe kristal")
    d = c.part("right", "mor kristal", VIOLET); gem(d, "right", 700, 3900, 1250, 100, 600, 1000, -200, note="Mor kristal"); e = c.part("front", "yeşil kristal", LIME); gem(e, "front", 460, 2100, 350, -1150, 500, 150, -500, note="Yeşil kristal"); f = c.part("small", "küçük kristaller", CYAN); gem(f, "small", 330, 1500, -900, -1300, 400, -300, -350, note="Küçük kristal"); gem(f, "small", 380, 1700, 1700, -900, 300, 400, -350)
    h = c.part("shards", "yüzen kıymıklar", WARM)
    for x, y, z, k in ((-1700, 300, 5000, 260), (1900, 500, 5500, 230), (-300, -900, 6500, 200)): h.loft("shard", f"xy({z-2*k})", ngon(k*.15, 5, x, y), f"xy({z})", ngon(k, 5, x, y), note="Yüzen kıymık" if k == 260 else ""); h.loft("shard_top", f"xy({z})", ngon(k, 5, x, y), f"xy({z+2*k})", ngon(k*.15, 5, x, y))
    c.move("shards", ["shards"], "spin", (100, 200, 5200), (0, 0, 1), 35); return c

def robot():
    c = Prop("robot", "Gezgin robot", MEDIUM, "break"); w = c.part("wheels", "tekerler", NAVY); h = c.part("hubs", "teker göbekleri", ORANGE)
    for y in (-1150, 0, 1150):
        for s in (-1, 1): a, b = sorted((s*820, s*1230)); w.px("wheel", ngon(480, 10, y, 480), a, b, note="Teker" if y < 0 and s < 0 else ""); a, b = sorted((s*1200, s*1290)); h.px("hub", ngon(230, 6, y, 480), a, b, note="Göbek" if y < 0 and s < 0 else "")
    k = c.part("rocker", "teker kolları", GREY); k.px("rocker", [(-1200,450),(-1150,620),(-300,900),(1150,620),(1200,450),(0,700)], -900, 900, note="Teker kolu")
    b = c.part("body", "gövde", WHITE); b.taper("body", (-850,850,-1250,1250), 850, (-950,950,-1350,1350), 1500, "Gövde"); c.part("body_core", "sıcak iç", CORE).box("core", -550, 550, -900, 900, 900, 1480, note="Sıcak iç")
    s = c.part("cells", "sırt paneli", BLUE)
    for i in range(3): s.box("cell", -850+i*590, -850+i*590+520, -200, 1250, 1490, 1580, note="Sırt gözesi" if i == 0 else "")
    l = c.part("chest", "göğüs ışıkları", LIME)
    for i in range(3): l.box("chest_light", -500+i*380, -260+i*380, -1420, -1200, 1080, 1290, note="Göğüs ışığı" if i == 0 else "")
    n = c.part("neck", "boyun", ORANGE); n.cone("neck", 300, 1450, 190, 2350, 6, 0, -750, "Boyun"); d = c.part("head", "kafa", WHITE); d.taper("head", (-780,780,-1250,-350), 2300, (-680,680,-1150,-400), 3150, "Kafa"); e = c.part("eyes", "gözler", CYAN); e.py("eye", ngon(270, 8, -360, 2730), -1330, -1000, note="İri göz"); e.py("eye", ngon(270, 8, 360, 2730), -1330, -1000)
    a = c.part("ears", "kulak anteni", PINK); a.box("ear_rod", 480, 540, -800, -740, 3100, 3850, note="Anten"); ball(a, "ear", 160, 510, -770, 3950, 6, "Anten topu"); a.box("ear_pad", -900, 900, -900, -600, 2550, 2850, note="Kulaklık")
    c.move("head", ["head", "eyes", "ears"], "swing", (0, -750, 2300), (0, 0, 1), 30, .35)
    r = c.part("arm", "sallanan kol", SUN); r.px("arm", [(-1000,1250),(-1000,1430),(-1500,2150),(-1350,2250),(-800,1450),(-800,1250)], 960, 1140, note="Selam veren kol"); r.px("hand", [(-1650,2120),(-1650,2420),(-1500,2280),(-1400,2280),(-1250,2450),(-1250,2150)], 930, 1170, note="El"); c.move("arm", ["arm"], "swing", (1050, -900, 1350), (0, 1, 0), 14, 1.1); return c

def oxygen():
    c = Prop("oxygen", "Oksijen tankı", SMALL, "burst"); b = c.part("sled", "kızak", GREY); b.box("sled", -1050, 1050, -550, 550, 0, 260, note="Kızak"); b.box("rack", -1000, 1000, 330, 470, 250, 1500, note="Arkalık")
    t = c.part("tank_a", "yeşil tüp", LIME); u = c.part("tank_b", "mavi tüp", TEAL); w = c.part("caps", "tüp başlıkları", WHITE); v = c.part("valves", "vanalar", ORANGE)
    for p, x in ((t, -510), (u, 510)): p.cyl("tank", 430, 250, 1750, 8, x, -60, "Oksijen tüpü"); w.cone("cap", 430, 1740, 220, 2080, 8, x, -60, "Yuvarlak başlık" if x < 0 else ""); v.cyl("valve", 130, 2050, 2330, 6, x, -60, "Vana" if x < 0 else ""); v.box("valve_grip", x-260, x+260, -120, 0, 2200, 2290)
    s = c.part("strap", "kemer", NAVY); s.box("strap", -1010, 1010, -540, 350, 950, 1120, note="Bağlama kemeri"); g = c.part("gauge", "gösterge", CYAN); g.py("gauge", ngon(210, 8, -510, 1420), -540, -300, note="Işıklı gösterge"); g.py("gauge", ngon(210, 8, 510, 1420), -540, -300); return c

def crater():
    c = Prop("crater", "Krater", SMALL, "solid"); r = c.part("rim", "krater kenarı", ROCKC); u = [(k*math.cos(2*math.pi*i/12), k*math.sin(2*math.pi*i/12)) for i, k in enumerate((1, .93, 1.05, .95, 1.02, .9, 1.04, .96, 1, .92, 1.06, .94))]
    r.loft("rim", "xy(0)", scaled(u, 3600), "xy(850)", scaled(u, 2550), note="Yükselen kenar"); r.loft("bowl", "xy(851)", scaled(u, 2150), "xy(150)", scaled(u, 1300), note="Çukur", cut=True)
    g = c.part("glow", "ışıklı taban", CYAN); lump(g, "glow", 1350, 120, 1.1, 380, u=[(x, y) for x, y in u], note="Dipte ışıyan mineral"); k = c.part("gems", "krater kristalleri", PINK); gem(k, "gem", 330, 1500, 250, 250, 180, 200, 150, 5, "Dipteki kristal"); gem(k, "gem", 230, 950, -450, -150, 180, -150, -100, 5)
    s = c.part("stones", "taşlar", ROCKD); lump(s, "stone", 560, 0, .6, 620, 3300, -1700, note="Taş"); lump(s, "stone", 420, 0, .6, 450, -3500, -1100); c.move("gems", ["gems"], "pulse", (0, 0, 180), (0, 0, 1), .07, .6); return c

def cargobox():
    c = Prop("cargobox", "Kargo kutuları", SMALL, "topple"); crate(c, "low_a", ORANGE, CYAN, -820, 0, 760, 0, 1500); crate(c, "low_b", TEAL, SUN, 900, 150, 700, 0, 1380); crate(c, "high", VIOLET, LIME, -80, 60, 620, 1550, 1220); return c

def craterrock():
    c = Prop("craterrock", "Krater kayası", SMALL, "break"); a = c.part("rock_a", "büyük kaya", ROCKC); lump(a, "rock", 1500, 0, 1.12, 900, note="Kaya altı"); lump(a, "rock", 1680, 900, .55, 2500, note="Kaya üstü")
    U = [(y, x) for x, y in ROCK][::-1]; b = c.part("rock_b", "yan kaya", ROCKD); lump(b, "side", 950, 0, 1.08, 600, 1750, -350, U, "Yan kaya"); lump(b, "side", 1026, 600, .5, 1500, 1750, -350, U)
    p = c.part("pits", "krater benekleri", "#A9A4D0"); p.py("pit", ngon(300, 7, -470, 1480), -1340, -900, note="Krater izi"); p.py("pit", ngon(210, 7, 420, 1250), -1480, -900)
    g = c.part("vein", "kristal damarı", CYAN); gem(g, "vein", 380, 1500, -650, 300, 1900, -450, 0, 5, "Kayadan çıkan kristal"); gem(g, "vein", 260, 1000, 1900, -300, 1150, 350, -100, 5); k = c.part("vein_b", "pembe damar", PINK); gem(k, "vein", 280, 1100, 150, 250, 2000, 350, 100, 5, "Pembe kristal"); return c

def moonlamp():
    c = Prop("moonlamp", "Yol feneri", SMALL, "topple"); f = c.part("foot", "ayak", GREY); f.cone("foot", 620, 0, 380, 420, 8, note="Ayak"); p = c.part("pole", "direk", WHITE, True); p.cone("pole", 170, 400, 120, 4300, 6, note="Direk"); o = c.part("collar", "bilezik", ORANGE); o.cyl("collar", 260, 1500, 1800, 6, note="Bilezik"); o.cone("lamp_base", 260, 4200, 520, 4500, 8, note="Fener tabanı")
    g = c.part("light", "fener ışığı", CYAN); ball(g, "light", 560, 0, 0, 4960, 8, "Işıklı küre"); h = c.part("cap", "fener şapkası", WHITE); h.cone("cap", 560, 5380, 260, 5650, 8, note="Şapka"); r = c.part("ring", "fener halkası", PINK); ex = tilt(.28, -.25); F = seat(r, [(0, 0, 4960)[i]-ex[0][i]*35 for i in range(3)], ex[0], ex[1])
    for a in (0, 180): on(r, F, "ring", arc(0, 0, 720, 920, a, a+180, 6), 70, "Eğik halka" if a == 0 else "")
    c.move("ring", ["ring"], "spin", (0, 0, 4960), (0, 0, 1), 80); return c

ALL = [launchtower, ringarch, dome, dish, planet, solar, landingpad, fueltank, satellite, crystals, robot, oxygen, crater, cargobox, craterrock, moonlamp]
PLACES = {"ringarch": (0, 25000), "launchtower": (-24000, 25000), "planet": (22000, 24000), "dome": (-22000, 9000), "dish": (-8500, 11000), "landingpad": (4000, 11500), "crystals": (12500, 9500), "satellite": (21000, 9000),
          "solar": (-15500, -3500), "fueltank": (-7800, -3000), "robot": (9000, -3500), "crater": (15500, -3500), "oxygen": (-10500, -9500), "cargobox": (-5500, -9500), "craterrock": (0, -9500), "moonlamp": (4500, -9500)}
if __name__ == "__main__": main(ALL, "Uzay çevresi", PLACES)
