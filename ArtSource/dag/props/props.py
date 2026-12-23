"""Dağ Geçidi çevresi: 1 simge, 1 yol üstü kemer, 3 büyük, 5 orta, 6 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Sonbaharda dağ yolu: kesme taş, beton, galvaniz çelik, ahşap. Kayalar benzer çokgenlerin üst üste daralan katlarıdır; yüzleri düz kalır."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
RED, WHITE, PINE, PINE2, LEAF, LEAF2, LEAF3 = "#C8362B", "#F4F2EA", "#2F5A41", "#23452F", "#C8362B", "#E0642A", "#A3271F"
STONE, STONE2, STONE3, ROCK, ROCK2, ROCK3, MOSS = "#A3A5A4", "#85898A", "#6A6F73", "#7E7F80", "#686B6F", "#94938F", "#6E7F43"
CONC, CONC2, STEEL, STEEL2, BLACK, GLASS, WOOD, WOOD2, YELLOW, AMBER, LAMP, WATER, FOAM = "#C2C5C6", "#9A9FA3", "#98A1AB", "#5B626C", "#23262C", "#27435E", "#8A5A36", "#6B4329", "#FFC928", "#FF9A24", "#FFF1BD", "#3F8FB8", "#EAF5F8"
MEDIUM = 1200   # §9: orta modeller büyük sınırını paylaşır

# ---------- yardımcılar
def ccw(q): return q if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) > 0 else q[::-1]
def strut(p, n, a, b, w, d=None, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2); p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note=""): p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), note=note)
def bary(p, n, a, b, w, y0, y1, note=""):
    """XZ düzleminde eğik çubuk (kafes kiriş çaprazı); a, b = (x, z)."""
    p.py(n, ccw([(a[0]-w/2, a[1]), (a[0]+w/2, a[1]), (b[0]+w/2, b[1]), (b[0]-w/2, b[1])]), y0, y1, note=note)
def barx(p, n, a, b, w, x0, x1, note=""): p.px(n, ccw([(a[0]-w/2, a[1]), (a[0]+w/2, a[1]), (b[0]+w/2, b[1]), (b[0]-w/2, b[1])]), x0, x1, note=note)
def rail(p, x0, x1, y, z, n, h=1000, t=70, note="Korkuluk"):
    """X boyunca korkuluk: n dikme, iki yatay boru."""
    for k, zz in enumerate((h-t, h*.5)): p.box("rail", x0, x1, y-t/2, y+t/2, z+zz, z+zz+t, note=note if k == 0 else "")
    for i in range(n): x = x0+t/2+(x1-x0-t)*i/(n-1); p.box("rail_post", x-t/2, x+t/2, y-t*.45, y+t*.45, z, z+h-t+5)
def raily(p, y0, y1, x, z, n, h=1000, t=70):
    for zz in (h-t, h*.5): p.box("rail", x-t/2, x+t/2, y0, y1, z+zz, z+zz+t)
    for i in range(n): y = y0+t/2+(y1-y0-t)*i/(n-1); p.box("rail_post", x-t*.45, x+t*.45, y-t/2, y+t/2, z, z+h-t+5)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
def number(p, text, h, x, z, y0, y1, note="Numara"):
    w, t = h*.56, h*.2; W = len(text)*w+(len(text)-1)*w*.28; S = {"a": (0, w, h-t, h), "g": (0, w, h/2-t/2, h/2+t/2), "d": (0, w, 0, t), "f": (0, t, h/2-t/2, h), "e": (0, t, 0, h/2+t/2), "b": (w-t, w, h/2-t/2, h), "c": (w-t, w, 0, h/2+t/2)}
    for i, ch in enumerate(text):
        o = x+i*w*1.28-W/2; q = [S[s] for s in SEG[ch]]
        if ch == "1": o -= w*.35; q = [(w-t, w, 0, h), (w-2*t, w-t+2, h-1.2*t, h-.2*t)]
        if ch == "7": q = [S["a"], (w-t, w, 0, h)]
        for k, (a, b, c, d) in enumerate(q): p.box("digit", o+a, o+b, y0, y1, z-h/2+c, z-h/2+d, note=note if i+k == 0 else "")
def slash(p, n, x, z, w, h, y0, y1, lean=.5, note=""): p.py(n, [(x, z), (x+w, z), (x+w+h*lean, z+h), (x+h*lean, z+h)], y0, y1, note=note)
SHAPES = ([(-10,-3),(-5,-9),(7,-8),(10,1),(4,9),(-8,6)], [(-9,-7),(4,-9),(10,-3),(8,7),(-3,9),(-10,3)], [(-10,-5),(1,-9),(9,-7),(10,4),(2,9),(-7,8)])
def crag(p, n, x, y, w, d, levels, s=0, note=""):
    """Katmanlı kaya: levels = [(z, ölçek, dx, dy)]; aynı çokgen ölçeklendiği için yan yüzler düzdür."""
    q = lambda k, dx, dy: [(round(x+dx+a*w/20*k, 2), round(y+dy+b*d/20*k, 2)) for a, b in SHAPES[s % 3]]
    for i, ((z0, k0, a0, b0), (z1, k1, a1, b1)) in enumerate(zip(levels, levels[1:])): p.loft(n, f"xy({z0:g})", q(k0, a0, b0), f"xy({z1:g})", q(k1, a1, b1), note=note if i == 0 else "")
def cap(p, n, x, y, w, d, L, s, note=""):
    """Kaya tepesinin tam üstüne oturan otlu örtü."""
    z, k, a, b = L[-1]; crag(p, n, x, y, w, d, [(z-160,k*1.05,a,b),(z+120,k*1.03,a,b),(z+380,k*.8,a,b)], s, note)
def steps(z, *cut):
    """Dik yüzlü, basamak basamak geri çekilen uçurum katları."""
    L = [(0,1,0,0)]; k = 1; b = 0
    for i, c in enumerate(cut): L += [(c,k-.03,0,b)]; k -= .15; b += 260; L += [(c+240,k,60*(i%2),b)]
    return L+[(z,k-.05,60,b+60)]
def chevrons(p, x, z, k, step, h, w, y0, y1, note="Yön oku"):
    for i in range(k): o = x+i*step; p.py("chevron", ccw([(o,z),(o+w,z),(o+w+h*.45,z+h/2),(o+w,z+h),(o,z+h),(o+h*.45,z+h/2)]), y0, y1, note=note if i == 0 else "")

def tower():
    c = Prop("tower", "Verici kulesi", HERO, "topple")   # simge ve büyük olay: yola devrilir
    b = c.part("footing", "beton temel", CONC); b.box("footing", -4000, 4000, -4000, 4000, 0, 450, note="Beton radye"); [b.taper("leg_foot", (x-620,x+620,y-620,y+620), 440, (x-420,x+420,y-420,y+420), 1200, "Ayak kaidesi" if x+y < -5000 else "") for x in (-2600, 2600) for y in (-2600, 2600)]
    Z = (1100, 5600, 9800, 13700, 17300, 20600); H = lambda z: 2600-1950*(z-1100)/19500
    for i in range(5):
        z0, z1 = Z[i], Z[i+1]; h0, h1 = H(z0), H(z1); p = c.part("mast_%d" % i, "kafes gövde", RED if i % 2 == 0 else WHITE, steel=True); w = 330-30*i; t = 150-10*i
        for x in (-1, 1):
            for y in (-1, 1): strut(p, "leg", (x*h0, y*h0, z0), (x*h1, y*h1, z1), w, note="Kule ayağı" if x+y == -2 else "")
        for s in (-1, 1): p.box("ring_x", -h1, h1, s*h1-t/2, s*h1+t/2, z1-t-10, z1-10, note="Yatay kuşak" if s < 0 else ""); p.box("ring_y", s*h1-t/2, s*h1+t/2, -h1, h1, z1-t-10, z1-10)
        o = 1 if i % 2 else -1
        for s in (-1, 1): strut(p, "brace", (o*h0, s*h0, z0+60), (-o*h1, s*h1, z1-60), t, note="Çapraz" if s < 0 else ""); strut(p, "brace", (s*h0, -o*h0, z0+60), (s*h1, o*h1, z1-60), t)
    d = c.part("deck", "bakım sahanlığı", STEEL2, steel=True); d.box("deck", -2500, 2500, -2500, 2500, 13700, 13860, note="Çelik sahanlık"); d.box("top_deck", -1100, 1100, -1100, 1100, 20600, 20740, note="Üst sahanlık")
    r = c.part("deck_rail", "sahanlık korkuluğu", YELLOW, steel=True)
    for y in (-2430, 2430): rail(r, -2500, 2500, y, 13850, 2, note="Korkuluk" if y < 0 else "")
    for x in (-2430, 2430): raily(r, -2380, 2380, x, 13850, 2)
    l = c.part("ladder", "merdiven", STEEL, steel=True); x0 = 560
    for x in (-x0/2, x0/2): strut(l, "ladder_side", (x, -2730, 1200), (x, -1260, 13700), 80, note="Merdiven kirişi" if x < 0 else "")
    for i in range(8): z = 2000+i*1500; y = -2730+1470*(z-1200)/12500; l.box("rung", -x0/2, x0/2, y-35, y+35, z, z+60, note="Basamak" if i == 0 else "")
    for S, s in (("front", -1), ("back", 1)):
        q = c.part("dish_"+S, "çanak anten", WHITE); y = 1560*s
        a, e = y+150*s, y+900*s
        if s < 0: coney(q, "dish", 1450, e, 500, a, -700, 15900, 10, "Çanak anten"); coney(q, "dish_hub", 200, a-10, 200, -700, -700, 15900, 6, "Bağlantı")
        else: coney(q, "dish", 420, a, 1250, e, 700, 16100, 10, "Çanak anten"); coney(q, "dish_hub", 200, 700, 200, a+10, 700, 16100, 6, "Bağlantı")
    f = c.part("dish_face", "çanak içi", STEEL2); coney(f, "dish_face", 1330, -2480, 1330, -2440, -700, 15900, 10, "Koyu çanak içi"); coney(f, "dish_face", 1140, 2440, 1140, 2480, 700, 16100, 10); m = c.part("feed", "besleme ucu", AMBER); m.box("feed", -780, -620, -2900, -2460, 15820, 15980, note="Besleme ucu"); m.box("feed", 620, 780, 2460, 2900, 16020, 16180)
    s = c.part("side_dish", "dönen yan anten", RED); s.px("side_dish", ngon(900, 8, 0, 18600), 1250, 1560, note="Yan anten"); s.px("side_mount", ngon(180, 6, 0, 18600), 500, 1260); c.move("side_dish", ["side_dish"], "swing", (900, 0, 18600), (0, 0, 1), 14, .15)
    k = c.part("top_mast", "tepe direği", WHITE, steel=True); k.cyl("top_mast", 170, 20700, 24300, 6, note="Tepe direği"); g = c.part("panels", "panel antenler", STEEL)
    for i, (x, y) in enumerate(((-520, 0), (520, 0), (0, -520), (0, 520))): g.box("panel_antenna", x-150, x+150, y-150, y+150, 21300, 23400, note="Panel anten" if i == 0 else "")
    k.box("panel_arm", -520, 520, -45, 45, 22200, 22300, note="Panel kolu"); k.box("panel_arm", -45, 45, -520, 520, 22400, 22500); n = c.part("whip", "kırmızı uç direk", RED, steel=True); n.cyl("whip", 90, 24250, 26600, 6, note="Uç direk")
    B = c.part("beacon", "ikaz ışığı", "#FF3B2A"); B.cyl("beacon", 260, 26550, 27050, 6, note="Tepe ikaz ışığı"); B.box("deck_beacon", -2650, -2350, -2650, -2350, 14850, 15150, note="Sahanlık ikaz ışığı"); B.box("deck_beacon", 2350, 2650, -2650, -2350, 14850, 15150); c.move("beacon", ["beacon"], "pulse", (0, 0, 26800), (0, 0, 1), .22, 1.1)
    # donanım kulübesi
    h = c.part("hut", "donanım kulübesi", CONC2); h.box("hut", 4300, 8300, -2200, 2200, 0, 3000, note="Beton donanım kulübesi"); v = c.part("hut_roof", "kulübe çatısı", STEEL2); v.px("hut_roof", ccw([(-2600,3000),(-2600,3180),(2600,3480),(2600,3000)]), 4000, 8600, note="Eğik sac çatı"); v.box("plinth", 4250, 8350, -2250, 2250, 0, 320, note="Koyu taban")
    e = c.part("hut_door", "kapı", RED); e.box("hut_door", 4700, 5700, -2260, -2150, 320, 2450, note="Kırmızı sac kapı"); u = c.part("hut_vent", "ızgara", BLACK); [u.box("hut_louver", 6300, 7800, -2260, -2150, z, z+170, note="Havalandırma" if z < 1500 else "") for z in (1400, 1700, 2000, 2300)]
    j = c.part("tray", "kablo kanalı", STEEL2, steel=True); j.box("cable_tray", 1900, 4400, -200, 200, 2550, 2700, note="Kulübeden kuleye kablo kanalı")
    return c

def portal():
    c = Prop("portal", "Taş tünel kapısı", BIG, "solid")   # iç açıklık 15,4 m; x = ±7 m'de 6,8 m yüksek
    A = [(-7700,0),(-7700,1900),(-7700,3750),(-7700,5600),(-6900,7000),(-4000,8000),(-1300,8000),(1300,8000),(4000,8000),(6900,7000),(7700,5600),(7700,3750),(7700,1900),(7700,0)]
    B = [(-9300,0),(-9300,1900),(-9300,3750),(-9300,6100),(-7900,8300),(-4500,9500),(-1500,9500),(1500,9500),(4500,9500),(7900,8300),(9300,6100),(9300,3750),(9300,1900),(9300,0)]
    a = c.part("blocks_light", "açık kemer taşları", STONE); b = c.part("blocks_dark", "koyu kemer taşları", STONE3)
    for i in range(13): j = i+1; (a if i % 2 == 0 else b).py("voussoir", ccw([A[i], A[j], B[j], B[i]]), -3200, 3200, note="Kemer taşı" if i < 2 else "")
    k = c.part("keystone", "kilit taşı", RED); k.py("keystone", [(-700,7950),(700,7950),(950,10100),(-950,10100)], -3420, 3420, note="Kırmızı kilit taşı")
    w = c.part("wall", "taş ön duvar", STONE2)
    for s in (-1, 1): w.py("wall_side", ccw([(s*9290,0),(s*13200,0),(s*13200,10700),(s*4480,10700),(s*4480,9490),(s*7900,8290),(s*9290,6090)]), -2600, 2600, note="Kesme taş duvar" if s < 0 else "")
    w.box("wall_top", -4500, 4500, -2600, 2600, 9490, 10700, note="Kemer üstü duvar")
    q = c.part("quoins", "köşe taşları", STONE)
    for s in (-1, 1):
        q.taper("buttress", (*sorted((s*11600, s*13900)), -3700, 3700), 0, (*sorted((s*12000, s*13500)), -3000, 3000), 9200, "Payanda" if s < 0 else "")
        for x, z in ((9750, 1500), (10350, 3400), (9900, 5400), (10500, 7400), (8600, 9300)): q.box("wall_stone", *sorted((s*x, s*(x+1150))), -2700, 2700, z, z+560, note="Çıkıntılı taş" if s < 0 and z < 2000 else "")
    n = c.part("cornice", "korniş", STONE3); n.box("cornice", -13700, 13700, -3150, 3150, 10680, 11150, note="Taş korniş"); m = c.part("parapet", "korkuluk duvarı", STONE); m.box("parapet", -13300, 13300, -2950, -2350, 11140, 12000, note="Korkuluk duvarı"); m.box("parapet", -13300, 13300, 2350, 2950, 11140, 12000)
    h = c.part("hill", "tünel üstü yamaç", MOSS); crag(h, "hill", 0, 0, 23500, 4600, [(11100,1,0,0),(12700,.86,-300,0),(14000,.55,-900,0)], 0, "Otlu yamaç"); r = c.part("hill_rock", "yamaç kayaları", ROCK2); crag(r, "hill_rock", -4500, 200, 7600, 3700, [(12200,1,0,0),(14600,.8,200,0),(16000,.4,500,0)], 1, "Çıplak kaya"); crag(r, "hill_rock", 5600, 0, 6200, 3400, [(12000,1,0,0),(13600,.75,200,0),(14600,.4,-300,0)], 2)
    t = c.part("pines", "yamaç çamları", PINE)
    for x, z, k0 in ((1100, 13000, 1), (10000, 11600, .8), (-10300, 11700, .9)): t.cone("pine_low", 1150*k0, z+500*k0, 380*k0, z+2100*k0, 6, x, 0, "Çam" if x == 1100 else ""); t.cone("pine_top", 850*k0, z+1700*k0, 60, z+3600*k0, 6, x, 0)
    g = c.part("lamp_boxes", "lamba kutuları", BLACK)
    for s in (-1, 1): g.box("lamp_box", *sorted((s*9500, s*10500)), -3000, -2500, 6350, 7000, note="İkaz lambası kutusu" if s < 0 else "")
    l = c.part("warning", "ikaz lambaları", AMBER); [l.box("warning_lamp", *sorted((s*9620, s*10380)), -3080, -2980, 6450, 6900, note="Sarı ikaz lambası" if s < 0 else "") for s in (-1, 1)]; c.move("warning_lamps", ["warning"], "pulse", (0, -3030, 6675), (0, 1, 0), .06, 1.4)
    i = c.part("ceiling", "tünel içi ışıklar", LAMP); [i.box("ceiling_light", x-900, x+900, -2400, 2400, 7920, 8010, note="Tavan ışığı" if x < 0 else "") for x in (-2300, 2300)]
    u = c.part("kerb", "kırmızı beyaz koruma", RED); [u.box("guard", *sorted((s*7560, s*7760)), y, y+1000, 0, 850, note="Kapı kenarı koruması" if s < 0 and y < -3000 else "") for s in (-1, 1) for y in (-3300, -1300, 700)]; o = c.part("kerb_white", "beyaz koruma", WHITE); [o.box("guard", *sorted((s*7570, s*7750)), y, y+1000, 0, 840) for s in (-1, 1) for y in (-2300, -300, 1700)]
    return c

def viaduct():
    c = Prop("viaduct", "Viyadük ayağı", BIG, "break")
    f = c.part("plinth", "taş kaide", STONE3); f.taper("plinth", (-3300,3300,-3900,3900), 0, (-2700,2700,-3300,3300), 1500, "Taş kaplı kaide")
    k = c.part("cores", "derzde görünen iç", BLACK); k.box("pier_core", -1150, 1150, -2050, 2050, 1400, 10900, note="Koyu beton çekirdek")
    for i, (z0, z1, w0, w1, d0, d1) in enumerate(((1500, 4500, 2100, 1900, 2800, 2650), (4620, 7600, 1890, 1690, 2645, 2500), (7720, 10700, 1680, 1480, 2490, 2350))): c.part("pier_%d" % i, "ayak dilimi", CONC if i % 2 == 0 else "#B3B7B9").taper("pier", (-w0,w0,-d0,d0), z0, (-w1,w1,-d1,d1), z1, "Daralan beton ayak")
    h = c.part("crosshead", "başlık kirişi", CONC2); h.py("crosshead", [(-1500,10650),(1500,10650),(3300,12000),(3300,12700),(-3300,12700),(-3300,12000)], -3300, 3300, note="Başlık kirişi")
    for S, s in (("a", -1), ("b", 1)):
        g = c.part("girder_"+S, "taşıyıcı kiriş", "#8E3B2E", steel=True)
        for y in (-2700, -200, 2300): g.py("girder", ccw([(s*30,12690),(s*11200,12690),(s*11200,13900),(s*30,13900)]), y, y+400, note="Pas kırmızısı çelik kiriş" if y < -2000 else "")
        for y in (-2800, 2350): g.py("knee", ccw([(s*3200,12100),(s*3200,12720),(s*7200,12720)]), y+80, y+370, note="Köşe takviyesi" if y < 0 else "")
        d = c.part("deck_"+S, "tabliye", CONC); d.py("deck", ccw([(s*20,13890),(s*11600,13890),(s*11900,14350),(s*20,14350)]), -3900, 3900, note="Yol tabliyesi"); a = c.part("road_"+S, "asfalt", "#3C4048"); a.box("asphalt", *sorted((s*30, s*11500)), -3300, 3300, 14340, 14430, note="Asfalt")
        r = c.part("rail_"+S, "çelik korkuluk", STEEL, steel=True)
        for y in (-3750, 3650): r.box("beam", *sorted((s*60, s*11600)), y, y+100, 14850, 15150, note="Korkuluk kirişi" if y < 0 else ""); [r.box("rail_post", s*x-70, s*x+70, y+10, y+90, 14330, 15060) for x in (700, 4200, 7700, 11200)]
        e = c.part("rebar_"+S, "kırık uçta donatı", WOOD2); [e.box("rebar", *sorted((s*11500, s*12500)), y-50, y+50, 14050, 14150, note="Açıkta donatı" if y < -2000 else "") for y in (-2800, -900, 900, 2800)]
    j = c.part("expansion", "genleşme derzi", BLACK); j.box("joint", -90, 90, -3850, 3850, 13900, 14380, note="Genleşme derzi"); m = c.part("marks", "ayak ikaz şeridi", RED); m.taper("pier_band", (-2130,2130,-2840,2840), 2300, (-2070,2070,-2795,2795), 3200, "Kırmızı bant"); o = c.part("marks_white", "beyaz bant", WHITE); o.taper("pier_band", (-2090,2090,-2810,2810), 3200, (-2050,2050,-2775,2775), 3800, "Beyaz bant")
    l = c.part("ladder", "bakım merdiveni", YELLOW, steel=True)
    for x in (-300, 220): strut(l, "ladder_side", (x+40, -2860, 1500), (x+40, -2440, 10700), 80, note="Bakım merdiveni" if x < 0 else "")
    for i in range(9): z = 2100+i*950; y = -2860+420*(z-1500)/9200; l.box("rung", -300, 300, y-30, y+30, z, z+60)
    return c

def station():
    c = Prop("station", "Dağ istasyonu", BIG, "break")
    p = c.part("plinth", "taş taban", STONE3); p.box("plinth", -7400, 7400, -4700, 4400, 0, 700, note="Taş kaplı taban")
    b = c.part("ground", "beton alt kat", CONC); b.box("ground_floor", -6800, 6800, -3600, 3900, 690, 4300, note="Beton alt kat")
    g = c.part("doors", "servis kapıları", RED); w = c.part("door_marks", "kapı şeritleri", WHITE)
    for x in (-6200, -2500): g.box("roller_door", x, x+3200, -3700, -3500, 700, 3600, note="Sarmal servis kapısı" if x < -6000 else ""); slash(w, "door_mark", x+700, 900, 600, 2400, -3760, -3650, .4, "Eğik şerit" if x < -6000 else "")
    k = c.part("glass", "camlar", GLASS); k.box("front_window", 2600, 6200, -3680, 3980, 1600, 3500, note="Karşılıklı geniş pencere"); k.box("entry", 1100, 2200, -3680, -3500, 700, 3100, note="Giriş kapısı")
    f = c.part("floor_slab", "kat döşemesi ve balkon", STEEL2); f.box("floor_slab", -7100, 7100, -5300, 4100, 4290, 4600, note="Balkon döşemesi"); [f.box("balcony_post", x-110, x+110, -5150, -4930, 700, 4300, note="Balkon direği" if x < -6000 else "") for x in (-6800, -2300, 2300, 6800)]
    u = c.part("upper", "ahşap üst kat", WOOD); u.box("upper_floor", -6600, 6600, -3400, 3800, 4590, 7600, note="Ahşap kaplı üst kat"); u.px("gable", [(-3400,7590),(3800,7590),(200,10100)], -6500, 6500, note="Kalkan duvar")
    t = c.part("timber", "koyu kirişler", WOOD2); [t.box("timber_post", x-130, x+130, -3520, 3920, 4600, 7600, note="Ahşap dikme" if x < -6000 else "") for x in (-6470, -2150, 2150, 6470)]; t.box("timber_band", -6640, 6640, -3500, 3900, 7350, 7620, note="Alın kirişi")
    n = c.part("upper_glass", "üst kat camları", GLASS); [n.box("upper_window", x, x+w0, -3480, 3880, 5300, 7050, note="Üst kat penceresi" if x < -5000 else "") for x, w0 in ((-5900, 3300), (-1750, 3500), (2600, 3300))]; n.px("gable_window", [(-1300,7900),(1700,7900),(200,9000)], -6580, 6580, note="Kalkan penceresi")
    r = c.part("roof", "metal çatı", PINE); o = [(-4700,7000),(-4700,7280),(200,10700),(5100,7280),(5100,7000),(200,10380)]; r.px("roof_front", ccw([o[0],o[1],o[2],o[5]]), -7500, 7500, note="Ön çatı yüzü"); r.px("roof_back", ccw([o[2],o[3],o[4],o[5]]), -7500, 7500, note="Arka çatı yüzü"); s = c.part("seams", "çatı kenetleri", PINE2)
    for x in (-7450, -4900, -2450, 0, 2450, 4900, 7270): s.px("seam", ccw([(-4710,7270),(-4710,7370),(200,10795),(200,10695)]), x, x+180, note="Çatı kenedi" if x < -7000 else "")
    q = c.part("rail", "balkon korkuluğu", STEEL, steel=True); rail(q, -7050, 7050, -5220, 4590, 8, 1100, note="Balkon korkuluğu"); h = c.part("chimney", "taş baca", STONE2); h.box("chimney", 3600, 4700, 1300, 2400, 8000, 11600, note="Taş baca"); h.box("chimney_cap", 3480, 4820, 1180, 2520, 11590, 11850)
    a = c.part("sign", "istasyon levhası", BLACK); a.box("sign", -2100, 2100, -5420, -5270, 4900, 5900, note="Koyu levha"); d = c.part("sign_art", "yön okları", YELLOW); chevrons(d, -1500, 5080, 3, 950, 640, 420, -5470, -5400)
    m = c.part("pole", "rüzgâr tulumu direği", WHITE, steel=True); m.cyl("sock_pole", 75, 7000, 12600, 6, -6000, 1500, "Direk"); y = c.part("sock", "rüzgâr tulumu", RED); y.loft("sock", "yz(-5900)", ngon(330, 6, 1500, 12300), "yz(-4100)", ngon(170, 6, 1500, 12300), note="Rüzgâr tulumu"); z = c.part("sock_band", "tulum bandı", WHITE); z.loft("sock_band", "yz(-5350)", ngon(310, 6, 1500, 12300), "yz(-4850)", ngon(265, 6, 1500, 12300), note="Beyaz bant"); c.move("windsock", ["sock", "sock_band"], "swing", (-6000, 1500, 12300), (0, 0, 1), 22, .35)
    return c

def cliff():
    c = Prop("cliff", "Kaya perdesi", BIG, "break")
    D = (("a", -8300, 400, 8400, 6600, ROCK, 0, steps(6900, 3100)), ("b", -2400, 800, 9000, 7600, ROCK2, 1, steps(10600, 3900, 7600)), ("c", 4300, 500, 8600, 7000, ROCK, 2, steps(8500, 2900, 5900)), ("d", 9500, 700, 6000, 5800, ROCK2, 0, steps(4700, 2300)))
    b = c.part("strata", "açık katman", ROCK3); m = c.part("moss", "otlu sırtlar", MOSS); t = c.part("trees", "sırttaki çamlar", PINE); u = c.part("trunks", "gövdeler", WOOD2); n = c.part("bolts", "kaya bulonları", STEEL, steel=True)
    for S, x, y, w, d, col, s, L in D:
        q = c.part("block_"+S, "kaya kütlesi", col); crag(q, "block", x, y, w, d, L, s, "Dik yüzlü kaya kütlesi")
        for i in range(1, len(L)-1, 2): z, k, a, e = L[i]; crag(b, "stratum", x, y, w, d, [(z-420,k*1.025,a,e),(z+20,k*1.02,a,e)], s, "Çıkıntılı açık katman" if S == "a" else "")
        cap(m, "grass_cap", x, y, w, d, L, s, "Otlu sırt" if S == "a" else "")
    for i, (x, y, z, k) in enumerate(((-3500, 1500, 10950, 1), (-1100, 1700, 10950, .75), (4700, 1300, 8850, .95), (-8200, 900, 7250, .85), (9700, 1200, 5050, .7))): u.cyl("trunk", 130, z-200, z+900*k, 5, x, y, "Çam gövdesi" if i == 0 else ""); t.cone("pine_low", 1150*k, z+600*k, 420*k, z+2200*k, 6, x, y, "Çam" if i == 0 else ""); t.cone("pine_top", 850*k, z+1800*k, 60, z+3900*k, 6, x, y)
    e = c.part("ledges", "çıkıntılar", ROCK3); crag(e, "ledge", -5600, -2700, 3200, 2100, [(0,1,0,0),(1300,.93,0,80),(1900,.6,150,200)], 1, "Önde kopmuş blok"); crag(e, "ledge", 1300, -3100, 3500, 2300, [(0,1,0,0),(1700,.92,0,80),(2400,.55,-150,200)], 2); crag(e, "ledge", 7100, -2700, 2700, 1900, [(0,1,0,0),(900,.92,0,60),(1400,.6,100,150)], 0)
    for i, (x, y, z) in enumerate(((-9000, -2470, 1900), (-7300, -2530, 1900), (-3700, -1980, 5500), (-1700, -2160, 5500), (4000, -1980, 4300), (5900, -1880, 4300))): n.box("bolt_plate", x-260, x+260, y-160, y+1500, z, z+520, note="Kaya bulonu plakası" if i == 0 else "")
    return c

def maple():
    c = Prop("maple", "Kızıl akçaağaç", MEDIUM, "topple")
    t = c.part("trunk", "gövde", WOOD2); t.cone("trunk", 430, 0, 270, 3000, 6, note="Kalın gövde"); [strut(t, "branch", (0, 0, 2700), e, 260, note="Ana dal" if i == 0 else "") for i, e in enumerate(((-1700, -200, 5000), (1700, 300, 4900), (200, -900, 5600), (100, 1100, 5400)))]; [t.box("root", *q, 0, 260, note="Kök" if i == 0 else "") for i, q in enumerate(((-900, 900, -150, 150), (-150, 150, -850, 850)))]
    for S, col, blobs in (("a", LEAF, ((-1900, -300, 4200, 1900, 1), (300, -1200, 5200, 1750, 2))), ("b", LEAF2, ((1950, 200, 4300, 1850, 0), (-300, 1300, 4900, 1700, 1))), ("c", LEAF3, ((0, 0, 6300, 1950, 2),))):
        p = c.part("crown_"+S, "yaprak kümesi", col)
        for i, (x, y, z, r, s) in enumerate(blobs): crag(p, "leaf_mass", x, y, 2*r, 2*r, [(z,.62,0,0),(z+r*.5,1,0,0),(z+r*1.05,.86,40,0),(z+r*1.5,.42,80,40)], s, "Kızıl yaprak kümesi" if i == 0 else "")
    c.move("crown", ["crown_a", "crown_b", "crown_c"], "swing", (0, 0, 3200), (0, 1, 0), 2.2, .3)
    l = c.part("fallen", "dökülmüş yapraklar", LEAF2); g = c.part("fallen_dark", "koyu yapraklar", LEAF3)
    for i, (x, y, r) in enumerate(((-1500, -900, 330), (900, -1400, 260), (1800, 500, 300), (-700, 1500, 280))): (l if i % 2 else g).pz("leaf_patch", [(round(x+a*r/10), round(y+b*r/10)) for a, b in SHAPES[i % 3]], 0, 45, note="Yerdeki yapraklar" if i < 2 else "")
    return c

def pine():
    c = Prop("pine", "Dağ çamı", MEDIUM, "topple")
    t = c.part("trunk", "gövde", WOOD2); t.cone("trunk", 330, 0, 200, 3400, 6, note="Çam gövdesi"); t.cone("trunk", 220, 0, 140, 1800, 6, 2300, 700, "Küçük çam gövdesi"); s = c.part("stone", "dip kayası", ROCK); crag(s, "stone", -1100, -300, 1500, 1200, [(0,1,0,0),(450,.8,30,30),(700,.4,60,60)], 1, "Dipte kaya")
    a = c.part("tiers", "koyu dal katları", PINE2); b = c.part("tiers_light", "açık dal katları", PINE)
    for i, (z, r, h) in enumerate(((1500, 2250, 2700), (3300, 1900, 2500), (5000, 1550, 2300), (6600, 1200, 2100), (8100, 850, 2300))):
        q = a if i % 2 == 0 else b; k = 8; r0 = ngon(r, k, ph=.5 if i % 2 else 0); q.loft("tier", f"xy({z})", r0, f"xy({z+h})", ngon(r*.26 if i < 4 else 40, k, ph=.5 if i % 2 else 0), note="Dal katı" if i < 2 else ""); q.loft("tier_skirt", f"xy({z-260})", ngon(r*.8, k, ph=.5 if i % 2 else 0), f"xy({z})", r0, note="Kat altı" if i < 2 else "")
    m = c.part("small_tiers", "küçük çam", PINE)
    for z, r, h in ((900, 1250, 1700), (2000, 950, 1600), (3100, 650, 1700)): m.cone("small_tier", r, z, r*.25 if z < 3000 else 30, z+h, 7, 2300, 700, "Küçük çam katı" if z < 1000 else "")
    c.move("crown", ["tiers", "tiers_light"], "swing", (0, 0, 1200), (0, 1, 0), 1.8, .25)
    return c

def rocknet():
    c = Prop("rocknet", "Kaya ağı", MEDIUM, "break")
    f = c.part("footing", "beton temel", CONC); f.px("footing", [(-700,0),(900,0),(900,500),(500,900),(-400,900),(-700,500)], -6300, 6300, note="Beton temel")
    k = c.part("stripes", "kırmızı ikaz", RED); [k.box("stripe", x, x+1000, -740, -690, 120, 480, note="Kırmızı ikaz bloğu" if x < -5000 else "") for x in (-6100, -3700, -1300, 1100, 3700)]
    p = c.part("posts", "çelik dikmeler", STEEL2, steel=True)
    for x in (-6000, -2000, 2000, 6000): p.px("post", ccw([(-150,850),(150,850),(-650,5200),(-890,5200)]), x-110, x+110, note="Öne yatık dikme" if x < -5000 else ""); p.px("back_stay", ccw([(700,850),(860,850),(-480,3900),(-590,3750)]), x-60, x+60, note="Arka gergi" if x < -5000 else "")
    # ağ, dikmelerle aynı eğimde
    Y = lambda z: -(z-850)*.17+20; n = c.part("net", "tel ağ", STEEL, steel=True); N = 9
    for i in range(N):
        x0 = -5900+i*11800/N; x1 = x0+11800/N
        for a, b in (((x0, x1)), ((x1, x0))):
            strut(n, "net_wire", (a, Y(950)-40*(a < b), 950), (b, Y(5050)-40*(a < b), 5050), 60, 34, "Ağ teli" if i == 0 else "")
    h = c.part("cables", "yatay halatlar", BLACK, steel=True)
    for z in (1000, 2350, 3700, 5050): h.box("cable", -6050, 6050, Y(z)-120, Y(z)-50, z, z+80, note="Yatay halat" if z < 2000 else "")
    c.move("net", ["net", "cables"], "swing", (0, 0, 900), (1, 0, 0), 7, 2, "hit")
    r = c.part("caught", "ağa takılan kayalar", ROCK); crag(r, "caught_rock", -3900, 900, 2300, 1700, [(700,.7,0,0),(1500,1,0,0),(2300,.8,0,0),(2800,.4,0,0)], 0, "Ağa takılmış kaya"); crag(r, "caught_rock", 4100, 900, 2700, 1800, [(700,.7,0,0),(1700,1,0,0),(2700,.8,0,0),(3300,.4,0,0)], 1); q = c.part("caught_dark", "koyu kayalar", ROCK2); crag(q, "caught_rock", -100, 900, 1900, 1500, [(700,.8,0,0),(1300,1,0,0),(1900,.5,0,0)], 2, "Koyu kaya"); crag(q, "caught_rock", 1900, 1000, 1300, 1200, [(700,.8,0,0),(1100,1,0,0),(1500,.5,0,0)], 0)
    a = c.part("caps", "dikme başlıkları", YELLOW); [a.box("post_cap", x-170, x+170, -950, -590, 5150, 5400, note="Sarı başlık" if x < -5000 else "") for x in (-6000, -2000, 2000, 6000)]
    return c

def waterfall():
    c = Prop("waterfall", "Şelale kayası", MEDIUM, "break")
    LA, LB = steps(8000, 2700, 5500), steps(6800, 3600); A, B = (-3400, 700, 5000, 5600), (3400, 600, 5200, 5400)
    a = c.part("mass_left", "sol kaya", ROCK); crag(a, "rock_left", *A, LA, 0, "Sol kaya kütlesi"); b = c.part("mass_right", "sağ kaya", ROCK2); crag(b, "rock_right", *B, LB, 1, "Sağ kaya kütlesi")
    e = c.part("strata", "açık katman", ROCK3)
    for i, (Q, L, k, s) in enumerate(((A, LA, 1, 0), (A, LA, 3, 0), (B, LB, 1, 1))): z, f, dx, dy = L[k]; crag(e, "stratum", *Q, [(z-360,f*1.025,dx,dy),(z+20,f*1.02,dx,dy)], s, "Çıkıntılı açık katman" if i == 0 else "")
    m = c.part("mass_back", "arka kaya", ROCK3); m.px("lip", [(-900,0),(-900,3000),(-300,3150),(-300,6900),(200,7150),(3000,7150),(3400,0)], -2000, 2000, note="Suyun aktığı kademeli kaya")
    w = c.part("water", "akan su", WATER); w.px("cascade", ccw([(2600,7120),(2600,7260),(60,7260),(-520,6800),(-560,3300),(-1130,3060),(-1230,250),(-1010,250),(-880,3000),(-300,3140),(-280,6880),(180,7120)]), -1150, 1150, note="İki kademeli şelale"); s = c.part("streaks", "köpük şeritleri", FOAM)
    for x, d in ((-850, 230), (-150, 320), (620, 200)): s.px("streak", ccw([(-500,6700),(-620,6700),(-650,3315),(-1220,3075),(-1320,350),(-1190,350),(-1090,2940),(-520,3190)]), x, x+d, note="Köpük şeridi" if x < -500 else "")
    c.move("cascade", ["water", "streaks"], "flow", (0, -700, 3700), (0, 0, -1), 4)
    p = c.part("pool", "gölet", WATER); p.pz("pool", [(-2500,-1000),(-2100,-2700),(0,-3300),(2200,-2700),(2600,-1000)], 0, 260, note="Dipteki gölet"); r = c.part("rim", "gölet taşları", ROCK3)
    for i, (x, y, k) in enumerate(((-2500, -2300, 1), (-1300, -3100, .8), (300, -3400, 1), (1800, -3000, .85), (2800, -2000, 1.05))): crag(r, "rim_stone", x, y, 1400*k, 1000*k, [(0,1,0,0),(380*k,.8,0,0),(560*k,.45,0,0)], i, "Kenar taşı" if i == 0 else "")
    f = c.part("foam", "köpük", FOAM); [f.cyl("foam", q, 230, 350+40*i, 6, x, y, "Çarpma köpüğü" if i == 0 else "") for i, (x, y, q) in enumerate(((-650, -1500, 420), (150, -1650, 500), (820, -1450, 380)))]; c.move("foam", ["foam"], "pulse", (0, -1550, 250), (0, 0, 1), .12, 1.6)
    g = c.part("moss", "yosun", MOSS); cap(g, "moss_cap", *A, LA, 0, "Yosunlu tepe"); cap(g, "moss_cap", *B, LB, 1)
    t = c.part("bush", "kızıl çalı", LEAF); crag(t, "bush", -3700, 1200, 2000, 1800, [(8300,.75,0,0),(8800,1,0,0),(9350,.55,100,0)], 2, "Tepede kızıl çalı"); crag(t, "bush", 3900, 1000, 1700, 1500, [(7100,.75,0,0),(7500,1,0,0),(7950,.55,0,0)], 0)
    o = c.part("bush_orange", "turuncu çalı", LEAF2); crag(o, "bush", -2500, 700, 1500, 1300, [(8300,.75,0,0),(8650,1,0,0),(9050,.55,0,0)], 1, "Turuncu çalı"); crag(o, "bush", 2900, 1300, 1300, 1200, [(7100,.75,0,0),(7400,1,0,0),(7700,.55,0,0)], 2); return c

def powerpole():
    c = Prop("powerpole", "Elektrik direği", MEDIUM, "burst")
    b = c.part("footing", "beton temel", CONC); b.taper("footing", (-700,700,-700,700), 0, (-520,520,-520,520), 600, "Beton temel"); p = c.part("pole", "direk", WOOD); p.cone("pole", 230, 580, 150, 10300, 8, note="Ahşap direk"); k = c.part("bands", "ikaz bantları", YELLOW); k.cyl("band", 262, 1100, 1500, 8, note="Sarı bant"); k.cyl("band", 262, 1900, 2300, 8); d = c.part("bands_dark", "siyah bantlar", BLACK); d.cyl("band", 260, 1500, 1900, 8, note="Siyah bant")
    a = c.part("arms", "traversler", WOOD2); a.box("crossarm", -2300, 2300, -330, -120, 9200, 9460, note="Üst travers"); a.box("crossarm", -1800, 1800, -330, -120, 7900, 8140, note="Alt travers"); s = c.part("braces", "payandalar", STEEL2, steel=True)
    for x in (-1, 1): bary(s, "arm_brace", (x*170, 8350), (x*1300, 9250), 90, -400, -330, "Travers payandası" if x < 0 else ""); bary(s, "arm_brace", (x*170, 7100), (x*1100, 7950), 90, -400, -330)
    i = c.part("insulators", "yalıtkanlar", "#9E3B2C"); 
    for x, z in ((-2100, 9450), (-1150, 9450), (1150, 9450), (2100, 9450), (-1600, 8130), (1600, 8130)): i.cone("insulator", 120, z, 70, z+330, 6, x, -225, "Seramik yalıtkan" if x == -2100 else ""); i.cyl("insulator_cap", 95, z+320, z+430, 6, x, -225)
    t = c.part("transformer", "trafo kazanı", STEEL); t.cyl("tank", 620, 4700, 6300, 8, 0, -1000, "Trafo kazanı"); t.cone("tank_lid", 660, 6290, 420, 6550, 8, 0, -1000, "Kapak"); f = c.part("fins", "soğutma kanatları", STEEL2)
    for x in (-900, 720): [f.box("fin", x, x+180, -1500+j*230, -1420+j*230, 4900, 6050, note="Soğutma kanadı" if x < 0 and j == 0 else "") for j in range(5)]
    f.box("bracket", -200, 200, -480, -100, 4800, 4980, note="Askı"); f.box("bracket", -200, 200, -480, -100, 5900, 6080); u = c.part("bushings", "trafo uçları", "#9E3B2C"); [u.cone("bushing", 110, 6400, 65, 6850, 6, x, -1000, "Trafo ucu" if x < 0 else "") for x in (-280, 280)]
    w = c.part("warning", "ikaz levhası", YELLOW); w.py("warning_plate", [(-380,2900),(380,2900),(0,3560)], -290, -200, note="Üçgen ikaz levhası"); v = c.part("warning_mark", "levha işareti", BLACK); v.py("mark", [(-70,2980),(70,2980),(50,3300),(-50,3300)], -320, -280, note="Dikey işaret")
    l = c.part("lamp_arm", "lamba kolu", STEEL2, steel=True); l.box("lamp_arm", -60, 60, -1900, -100, 7150, 7250, note="Lamba kolu"); l.box("lamp_head", -230, 230, -2300, -1700, 7080, 7280, note="Lamba başlığı"); g = c.part("lamp_glow", "lamba", LAMP); g.box("lamp", -180, 180, -2240, -1760, 7030, 7090, note="Yol lambası"); c.move("lamp_glow", ["lamp_glow"], "pulse", (0, -2000, 7060), (0, 0, 1), .08, 3)
    return c

def guardrail():
    c = Prop("guardrail", "Çelik korkuluk", SMALL, "break")
    p = c.part("posts", "dikmeler", STEEL2, steel=True); [p.box("post", x-70, x+70, -20, 160, 0, 900, note="Çelik dikme" if x < -2000 else "") for x in (-2700, -900, 900, 2700)]; [p.box("spacer", x-110, x+110, -130, -15, 560, 840, note="Takoz" if x < -2000 else "") for x in (-2700, -900, 900, 2700)]
    for S, x0, x1 in (("a", -3300, -5), ("b", 5, 3300)): c.part("beam_"+S, "oluklu kiriş", STEEL, steel=True).px("beam", ccw([(-130,860),(-130,800),(-230,760),(-230,700),(-150,660),(-150,620),(-230,580),(-230,520),(-130,480),(-130,420),(-95,420),(-95,860)]), x0, x1, note="Oluklu çelik kiriş")
    k = c.part("splice", "ek plakası", STEEL2); k.box("splice", -230, 230, -170, -120, 610, 670, note="Ek plakası"); r = c.part("reflectors", "reflektörler", RED); [r.box("reflector", x-90, x+90, -262, -225, 715, 755, note="Kırmızı reflektör" if x < -2000 else "") for x in (-2700, -900, 900, 2700)]
    e = c.part("ends", "uç başlıkları", YELLOW); [e.box("end_cap", *sorted((s*3270, s*3420)), -260, -60, 400, 880, note="Sarı uç başlığı" if s < 0 else "") for s in (-1, 1)]
    b = c.part("sill", "beton kiriş", CONC2); b.px("base", [(-170,0),(330,0),(280,190),(-120,190)], -3350, 3350, note="Beton taban kirişi"); return c

def mirror():
    c = Prop("mirror", "Viraj aynası", SMALL, "topple")
    b = c.part("footing", "beton kaide", CONC); b.taper("footing", (-480,480,-480,480), 0, (-340,340,-340,340), 420, "Beton kaide"); p = c.part("pole", "direk", AMBER, steel=True); p.cyl("pole", 75, 410, 3900, 8, note="Turuncu direk")
    k = c.part("pole_bands", "beyaz bantlar", WHITE); [k.cyl("pole_band", 88, z, z+260, 8, note="Beyaz bant" if z < 900 else "") for z in (800, 1500)]
    r = c.part("rim", "ayna çerçevesi", AMBER); coney(r, "rim", 720, -330, 640, -110, 0, 3300, 12, "Ayna çerçevesi"); r.box("hood", -560, 560, -520, -150, 3960, 4040, note="Üst siperlik"); m = c.part("glass", "dışbükey ayna", "#BFD6E4"); coney(m, "mirror_dome", 380, -440, 630, -325, 0, 3300, 12, "Dışbükey ayna")
    s = c.part("arrow_board", "ok levhası", BLACK); s.box("arrow_board", -560, 560, -170, -80, 1900, 2420, note="Yön levhası"); a = c.part("arrows", "oklar", YELLOW); chevrons(a, -440, 1980, 2, 430, 360, 200, -200, -160)
    c.move("mirror_head", ["rim", "glass"], "swing", (0, 0, 3300), (0, 0, 1), 24, 1.6, "hit"); return c

def retwall():
    c = Prop("retwall", "İstinat duvarı", SMALL, "break")
    for i, x in enumerate((-4000, -1320, 1360)): c.part("panel_%d" % i, "beton pano", CONC if i % 2 == 0 else "#B3B7B9").px("panel", [(-700,0),(700,0),(700,2900),(-250,2900)], x, x+2640, note="Eğimli beton pano")
    k = c.part("core", "derz içi", BLACK); k.px("core", [(-520,30),(620,30),(620,2850),(-130,2850)], -3900, 3900, note="Koyu derz"); p = c.part("ribs", "nervürler", CONC2)
    for x in (-3000, -300, 2380): p.px("rib", ccw([(-880,0),(-650,0),(-230,2700),(-400,2700)]), x-170, x+170, note="Nervür" if x < -2000 else "")
    t = c.part("coping", "taş harpuşta", STONE3); t.box("coping", -4100, 4100, -430, 800, 2890, 3150, note="Taş harpuşta"); d = c.part("drains", "drenaj ağızları", BLACK)
    for x in (-3650, -1050, 1650, 3500): coney(d, "drain", 110, -760, 110, -350, x, 1000, 6, "Drenaj ağzı" if x < -3000 else "")
    r = c.part("stripe", "kırmızı bant", RED); [r.px("stripe", ccw([(-730,0),(-690,0),(-588,420),(-640,420)]), x, x+900, note="Kırmızı taban bandı" if x < -3000 else "") for x in (-3950, -2100, 500, 2650)]; g = c.part("moss", "sarkan ot", MOSS); [g.box("moss", x, x+w, -480, 300, 3080, 3260, note="Üstten sarkan ot" if x < -3000 else "") for x, w in ((-3700, 1100), (-700, 1500), (2200, 900))]; return c

def hazard():
    c = Prop("hazard", "İkaz lambası", SMALL, "topple")
    b = c.part("footing", "beton kaide", CONC); b.taper("footing", (-450,450,-450,450), 0, (-320,320,-320,320), 380, "Beton kaide"); p = c.part("pole", "direk", STEEL, steel=True); p.cyl("pole", 70, 370, 4300, 6, note="Galvaniz direk")
    r = c.part("sign", "üçgen levha", RED); r.py("sign", [(-850,2050),(850,2050),(0,3520)], -150, -75, note="Kırmızı kenarlı üçgen"); w = c.part("sign_face", "levha yüzü", WHITE); w.py("sign_face", [(-590,2200),(590,2200),(0,3220)], -175, -140, note="Beyaz yüz")
    k = c.part("sign_mark", "kaya düşmesi işareti", BLACK); k.py("slope", [(-400,2260),(-90,2260),(-110,2860)], -200, -165, note="Yamaç"); [k.py("falling_rock", ngon(q, 5, x, z), -200, -165, note="Düşen kaya" if q > 80 else "") for x, z, q in ((130, 2370, 95), (60, 2640, 70))]
    h = c.part("lamp_box", "lamba kutusu", BLACK); h.box("lamp_box", -330, 330, -190, 190, 3640, 4100, note="Lamba kutusu"); l = c.part("lamp", "sarı ikaz lambası", AMBER); l.box("lamp", -270, 270, -270, -180, 3700, 4040, note="Yanıp sönen lamba"); l.box("lamp_back", -270, 270, 180, 270, 3700, 4040); c.move("lamp", ["lamp"], "pulse", (0, 0, 3870), (0, 1, 0), .14, 1.8)
    s = c.part("panel", "güneş paneli", GLASS); s.px("solar", ccw([(-420,4300),(-400,4240),(420,4560),(400,4620)]), -480, 480, note="Güneş paneli"); f = c.part("panel_frame", "panel çerçevesi", STEEL2); f.px("solar_frame", ccw([(-440,4240),(-420,4190),(440,4520),(420,4570)]), -510, 510, note="Panel çerçevesi"); f.box("control", -170, 170, 60, 330, 1100, 1700, note="Akü kutusu"); y = c.part("bands", "sarı bantlar", YELLOW); [y.cyl("pole_band", 84, z, z+240, 6, note="Sarı bant" if z < 700 else "") for z in (600, 1000, 1760)]; return c

def rock():
    c = Prop("rock", "Kaya", SMALL, "break")
    L = [(0,.96,0,0),(1050,1,0,0),(1230,.86,60,60),(2050,.76,160,120),(2250,.5,220,160)]
    a = c.part("block", "büyük blok", ROCK); crag(a, "block", -250, 150, 2800, 2300, L, 0, "Köşeli büyük blok"); b = c.part("side", "yan blok", ROCK2); crag(b, "side_block", 1250, -300, 1700, 1500, [(0,1,0,0),(800,.93,-40,40),(1250,.55,-160,120)], 1, "Yan blok"); d = c.part("chips", "kırıklar", ROCK3); crag(d, "chip", -1300, -950, 950, 800, [(0,1,0,0),(380,.85,20,20),(520,.5,40,40)], 2, "Kopmuş parça"); crag(d, "chip", 350, -1250, 640, 560, [(0,1,0,0),(270,.8,0,0),(360,.45,0,0)], 0)
    s = c.part("seam", "açık damar", ROCK3); crag(s, "seam", -250, 150, 2800, 2300, [(760,1.025,0,0),(1070,1.03,0,0)], 0, "Açık renk damar"); m = c.part("moss", "yosun", MOSS); crag(m, "moss_cap", -250, 150, 2800, 2300, [(2120,.7,190,140),(2290,.56,220,160)], 0, "Yosunlu tepe"); return c

def milestone():
    c = Prop("milestone", "Kilometre taşı", SMALL, "break")
    b = c.part("foot", "taş kaide", STONE3); b.taper("base", (-620,620,-420,420), 0, (-540,540,-340,340), 260, "Taş kaide"); s = c.part("slab", "beyaz taş", WHITE); s.box("slab", -450, 450, -230, 230, 250, 1250, note="Kilometre taşı"); r = c.part("cap", "kırmızı baş", RED); r.py("cap", [(-470,1240),(470,1240),(470,1420),(260,1640),(-260,1640),(-470,1420)], -250, 250, note="Kırmızı baş")
    n = c.part("digits", "kilometre", BLACK); number(n, "12", 420, 0, 900, -255, -215, "Kilometre sayısı"); n.box("rule", -330, 330, -250, -215, 500, 550, note="Alt çizgi"); w = c.part("cap_mark", "geçit işareti", WHITE); w.py("peak", [(-250,1300),(250,1300),(0,1560)], -275, -240, note="Dağ işareti")
    g = c.part("stones", "dip taşları", ROCK); crag(g, "stone", -760, -250, 520, 460, [(0,1,0,0),(200,.8,0,0),(290,.4,0,0)], 1, "Dip taşı"); crag(g, "stone", 720, 150, 640, 560, [(0,1,0,0),(260,.8,0,0),(380,.4,0,0)], 2); m = c.part("moss", "yosun", MOSS); m.box("moss", -470, -120, -262, -225, 255, 420, note="Yosun"); m.box("moss", 160, 455, -262, -225, 255, 340); return c

ALL = [tower, portal, viaduct, station, cliff, maple, pine, rocknet, waterfall, powerpole, guardrail, mirror, retwall, hazard, rock, milestone]
PLACES = {"portal": (0, 34000), "tower": (-27000, 32000), "viaduct": (29000, 33000), "station": (-24000, 17000), "cliff": (24000, 18000), "waterfall": (0, 19000), "maple": (-9500, 19000), "pine": (9000, 21000),
          "rocknet": (-22000, 7000), "powerpole": (-12500, 8000), "retwall": (12500, 7000), "guardrail": (21500, 6500), "mirror": (-8500, 6500), "hazard": (27500, 6500), "rock": (-9500, 0), "milestone": (9500, 0)}
if __name__ == "__main__": main(ALL, "Dağ Geçidi çevresi", PLACES)
