"""Yarış Pisti çevresi: 1 simge, 1 yol üstü kemer, 3 büyük, 5 orta, 6 küçük model (tarz pilotu). mm; yola bakan yüz -Y, taban z = 0.
Gerçek yapı oranı ve dik açı: beton, çelik, cam. Ayrıntı kirişten, korkuluktan, merdivenden ve donanımdan gelir. Panolarda yalnız geometrik şekil var, marka yok."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
RED, WHITE, DARK, SKY, YELLOW = "#E23C2E", "#F4F6FA", "#30353F", "#7FB6E8", "#FFC928"
CONC, CONC2, STEEL, STEEL2, GLASS, BLACK, BLUE, RUBBER, LAMP = "#C3C8D0", "#959DAA", "#7A8391", "#525A68", "#26466E", "#1D2027", "#2458C9", "#26282E", "#FFF1BD"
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
def checker(p, x0, z0, s, nx, nz, y0, y1, note="Damalı şerit"):
    for j in range(nz):
        for i in range(nx):
            if (i+j) % 2 == 0: p.box("checker", x0+i*s+2, x0+(i+1)*s-2, y0, y1, z0+j*s+2, z0+(j+1)*s-2, note=note if i+j == 0 else "")
def slash(p, n, x, z, w, h, y0, y1, lean=.5, note=""): p.py(n, [(x, z), (x+w, z), (x+w+h*lean, z+h), (x+h*lean, z+h)], y0, y1, note=note)

def tower():
    c = Prop("tower", "Yarış kontrol kulesi", HERO, "topple")   # simge ve büyük olay: yola devrilir
    b = c.part("podium", "giriş katı", CONC); b.box("podium", -5200, 5200, -3600, 3600, 0, 4000, note="Betonarme giriş katı")
    k = c.part("podium_trim", "kat silmesi", DARK); k.box("plinth", -5300, 5300, -3700, 3700, 0, 450, note="Koyu taban"); k.box("cornice", -5350, 5350, -3750, 3750, 3950, 4350, note="Çatı silmesi")
    g = c.part("podium_glass", "giriş camları", GLASS)
    for x in (-4700, -3050): g.box("window", x, x+1450, -3650, 3650, 1300, 3300, note="Karşılıklı pencere" if x < -4000 else "")
    for x in (1600, 3250): g.box("window", x, x+1450, -3650, 3650, 1300, 3300)
    g.box("door", -1100, 1100, -3650, -3400, 450, 3000, note="Cam giriş kapısı")
    Z = (4300, 7700, 11100, 14500)
    for i in range(3): c.part("shaft_%d" % i, "beton gövde", CONC if i % 2 else "#D3D7DE").box("shaft", -2100, 2100, -2100, 2100, Z[i], Z[i+1]-120, note="Kule gövdesi")
    j = c.part("shaft_core", "asansör boşluğu", DARK); j.box("core", -1950, 1950, -1950, 1950, 4100, 14700, note="Derzlerde görünen koyu iç")
    s = c.part("stripe", "kırmızı şerit", RED); s.box("stripe", -1750, -950, -2190, -2000, 4700, 14300, note="Ön cephede dikey şerit"); s.box("stripe", 950, 1750, 2000, 2190, 4700, 14300)
    w = c.part("slits", "merdiven pencereleri", GLASS)
    for z in (5000, 6400, 8400, 9800, 11800, 13100): w.box("slit", -350, 1550, -2170, 2170, z, z+800, note="Yatay pencere" if z == 5000 else "")
    # yan yangın merdiveni
    t = c.part("stairs", "çelik dış merdiven", STEEL2, steel=True); n = 5; H = 2000
    for i in range(n):
        z = 4350+i*H; y0, y1 = (-1500, 1500) if i % 2 == 0 else (1500, -1500); t.box("landing", 2050, 3700, min(y1, y1*1.5), max(y1, y1*1.5), z+H-90, z+H, note="Sahanlık" if i == 0 else "")
        t.px("flight", ccw([(y0*1.05, z-40), (y0*1.05, z+200), (y1, z+H-5), (y1, z+H-230)]), *((2200, 2840) if i % 2 == 0 else (2900, 3540)), note="Merdiven kolu" if i == 0 else "")
    for y in (-2200, 2200): t.box("stair_post", 3560, 3700, y-70, y+70, 4300, 15200, note="Merdiven direği" if y < 0 else "")
    r = c.part("stair_rail", "merdiven korkuluğu", YELLOW, steel=True)
    for i in range(n): z = 4350+i*H; y0, y1 = (-1500, 1500) if i % 2 == 0 else (1500, -1500); r.px("stair_rail", ccw([(y0, z+950), (y0, z+1040), (y1, z+H+1040), (y1, z+H+950)]), *((2790, 2845) if i % 2 == 0 else (3490, 3545)), note="Sarı korkuluk" if i == 0 else "")
    # seyir katı
    f = c.part("collar", "seyir katı tabanı", CONC2); f.taper("collar", (-2150,2150,-2150,2150), 14300, (-3900,3900,-3900,3900), 15500, "Genişleyen konsol"); f.box("deck", -5000, 5000, -5000, 5000, 15500, 15850, note="Balkon döşemesi")
    a = c.part("fascia", "balkon alnı", RED); a.box("fascia_front", -5060, 5060, -5080, -4980, 15420, 15930, note="Kırmızı alın"); a.box("fascia_back", -5060, 5060, 4980, 5080, 15420, 15930); a.box("fascia_side", -5080, -4980, -4970, 4970, 15420, 15930); a.box("fascia_side", 4980, 5080, -4970, 4970, 15420, 15930)
    q = c.part("balcony", "balkon korkuluğu", WHITE, steel=True)
    for y in (-4850, 4850): rail(q, -4900, 4900, y, 15850, 6, note="Balkon korkuluğu" if y < 0 else "")
    for x in (-4850, 4850): raily(q, -4750, 4750, x, 15850, 5)
    v = c.part("cab", "yarış kontrol odası", GLASS); v.taper("cab", (-3500,3500,-3500,3500), 15800, (-4100,4100,-4100,4100), 19000, "Dışa eğik camlı oda")
    m = c.part("mullions", "cam çıtaları", WHITE, steel=True); e = lambda t: 3500+600*t
    for x in (-1, -.34, .34, 1):
        for y in (-1, 1): strut(m, "mullion", (x*3500, y*3530, 15850), (x*4100, y*4130, 18980), 170, note="Cam çıtası" if x == -1 and y < 0 else "")
    for y in (-.34, .34):
        for x in (-1, 1): strut(m, "mullion", (x*3530, y*3500, 15850), (x*4130, y*4100, 18980), 170)
    h = c.part("roof", "çatı", CONC); h.box("roof", -4800, 4800, -4800, 4800, 18950, 19450, note="Geniş saçak"); h.box("plant_room", -1700, 1700, -900, 2300, 19400, 20900, note="Tesisat odası")
    d = c.part("roof_trim", "saçak kenarı", DARK); d.box("roof_trim", -4850, 4850, -4870, -4780, 18900, 19520, note="Koyu saçak kenarı"); d.box("roof_trim", -4850, 4850, 4780, 4870, 18900, 19520); d.box("ac_unit", -4000, -2300, 400, 2100, 19400, 20300, note="Klima ünitesi"); d.box("louver", -1500, 1500, -960, -850, 19700, 20600, note="Havalandırma")
    T = c.part("timing", "sıralama panosu", BLACK); T.box("timing_board", -2750, 2750, -5450, -5120, 13300, 15300, note="Sıralama panosu"); T.box("timing_arm", -2300, -2050, -5150, -3300, 15150, 15500); T.box("timing_arm", 2050, 2300, -5150, -3300, 15150, 15500)
    for i, (col, x1) in enumerate(((RED, 2300), (YELLOW, 1500), (SKY, 700))): c.part("bar_%d" % i, "sıralama çubuğu", col).box("bar", -1900, x1, -5510, -5400, 14760-i*560, 15060-i*560, note="Sıralama çubuğu")
    l = c.part("rows", "sıra işaretleri", WHITE)
    for i in range(3): l.box("row_mark", -2450, -2130, -5510, -5400, 14760-i*560, 15060-i*560, note="Sıra işareti" if i == 0 else "")
    c.move("timing_bars", ["bar_1", "bar_2"], "pulse", (-1900, -5450, 14300), (1, 0, 0), .16, .5)
    M = c.part("mast", "anten direği", STEEL, steel=True); M.cyl("mast", 130, 20850, 25200, 6, 900, 1500, "Anten direği"); M.box("mast_cross", 200, 1600, 1440, 1560, 23400, 23520, note="Travers"); M.cyl("whip", 55, 20850, 23800, 4, -1200, 1700, "Çubuk anten")
    B = c.part("beacon", "tepe ışığı", RED); B.cyl("beacon", 260, 25150, 25650, 6, 900, 1500, "Kırmızı tepe ışığı"); c.move("beacon", ["beacon"], "pulse", (900, 1500, 25400), (0, 0, 1), .25, 1.2)
    R = c.part("scanner", "rüzgâr ölçer", WHITE); R.box("scanner_bar", -1650, 1250, 620, 780, 21600, 22150, note="Dönen verici"); R.cyl("scanner_neck", 170, 20800, 21700, 6, -200, 700); c.move("scanner", ["scanner"], "spin", (-200, 700, 21500), (0, 0, 1), 70)
    return c

def bridge():
    c = Prop("bridge", "Köprü tribün kemeri", BIG, "solid")   # iç açıklık 14,8 x 7 m
    p = c.part("piers", "beton ayaklar", CONC)
    for s in (-1, 1): p.box("pier", *sorted((s*7400, s*9500)), -2000, 2000, 0, 7100, note="Beton ayak" if s < 0 else "")
    k = c.part("pier_base", "ayak koruması", RED)
    for s in (-1, 1): k.box("pier_guard", *sorted((s*7380, s*9560)), -2300, 2300, 0, 900, note="Kırmızı koruma" if s < 0 else "")
    w = c.part("pier_guard", "beyaz bloklar", WHITE)
    for s in (-1, 1):
        for y in (-2350, -550, 1250): w.box("guard_block", *sorted((s*7360, s*9580)), y, y+900, 30, 870, note="Kırmızı beyaz blok" if s < 0 and y < -2000 else "")
    d = c.part("deck", "köprü tabliyesi", DARK); d.box("deck", -9700, 9700, -2600, 2600, 7050, 7550, note="Köprü tabliyesi")
    t = c.part("truss", "ön kafes kiriş", STEEL, steel=True)
    for y in (-2600, 2420):
        t.box("chord", -9700, 9700, y, y+180, 8850, 9030, note="Üst başlık" if y < 0 else ""); [t.box("end_post", x-90, x+90, y+10, y+170, 7500, 8860) for x in (-9600, 9600)]
        for i in range(8 if y < 0 else 0): x = -9500+i*2375; bary(t, "brace", (x, 7500), (x+2375, 8900), 170, y+20, y+160, "Kafes çaprazı" if i == 0 and y < 0 else "") if i % 2 == 0 else bary(t, "brace", (x+2375, 7500), (x, 8900), 170, y+20, y+160)
    f = c.part("fascia", "ön pano", BLACK); f.box("fascia", -6300, 6300, -2760, -2560, 7400, 8900, note="Koyu ön pano")
    h = c.part("checkers", "damalı şerit", WHITE); checker(h, -6200, 7450, 700, 6, 2, -2830, -2700); checker(h, 2000, 7450, 700, 6, 2, -2830, -2700, "")
    y = c.part("chevrons", "sarı işaret", YELLOW)
    for i in range(3): slash(y, "chevron", -1500+i*900, 7650, 450, 1000, -2830, -2700, .5, "Eğik sarı blok" if i == 0 else "")
    # koltuk sıraları (sürücülere bakar) ve sundurma
    s = c.part("steps", "tribün basamakları", CONC2); s.px("steps", [(-1700,7500),(-1700,8100),(-700,8100),(-700,8700),(300,8700),(300,9300),(1300,9300),(1300,9900),(2300,9900),(2300,7500)], -9000, 9000, note="Kademeli tribün")
    for col, xs in ((RED, (-8700, 3300)), (WHITE, (-2700,)),):
        q = c.part("seats_red" if col == RED else "seats_white", "koltuk sıraları", col)
        for i in range(4):
            for x in xs: q.px("seat_row", [(-1450+i*1000,8080+i*600),(-1450+i*1000,8420+i*600),(-1050+i*1000,8420+i*600),(-1000+i*1000,8800+i*600),(-850+i*1000,8800+i*600),(-850+i*1000,8080+i*600)], x, x+5400, note="Koltuk sırası" if i == 0 and x == xs[0] else "")
    r = c.part("roof", "sundurma", WHITE); r.px("roof", [(-2900,12500),(-2900,12750),(2500,12250),(2500,12000)], -9600, 9600, note="Eğik sundurma")
    e = c.part("roof_edge", "sundurma kenarı", RED); e.box("roof_edge", -9650, 9650, -3000, -2860, 12380, 12860, note="Kırmızı sundurma kenarı")
    o = c.part("posts", "sundurma direkleri", STEEL2, steel=True)
    for x in (-9300, -4700, 0, 4700, 9300):
        o.box("roof_post", x-120, x+120, 2280, 2520, 7500, 12200, note="Çelik direk" if x < -9000 else ""); barx(o, "roof_brace", (2350, 10700), (-900, 12330), 200, x-90, x+90, "Eğik payanda" if x < -9000 else "")
    l = c.part("start_rig", "start ışığı askısı", BLACK); l.box("start_rig", -2600, 2600, -2500, -2100, 6620, 7200, note="Start ışığı kutusu")
    n = c.part("start_lights", "start ışıkları", RED)
    for i in range(5): n.py("start_light", ngon(200, 8, -2000+i*1000, 6910), -2580, -2450, note="Start ışığı" if i == 0 else "")
    c.move("start_lights", ["start_lights"], "pulse", (0, -2500, 6910), (0, 1, 0), .5, .6)
    return c

def grandstand():
    c = Prop("grandstand", "Ana tribün", BIG, "break")
    N = 7; Y0, Z0, DY, DZ = -4000, 1900, 1050, 720
    prof = [(Y0,0)]+[q for i in range(N) for q in ((Y0+i*DY, Z0+i*DZ), (Y0+(i+1)*DY, Z0+i*DZ))]+[(Y0+N*DY,0)]
    for s, x0, x1 in (("a", -9000, -3050), ("b", -2950, 2950), ("c", 3050, 9000)): c.part("steps_"+s, "beton tribün", CONC if s != "b" else "#D3D7DE").px("steps", prof, x0, x1, note="Kademeli beton tribün")
    for s, col, x0, x1 in (("a", RED, -8700, -3350), ("b", WHITE, -2650, 2650), ("c", BLUE, 3350, 8700)):
        q = c.part("seats_"+s, "koltuklar", col)
        for i in range(N):
            y, z = Y0+i*DY+420, Z0+i*DZ-20; q.px("seat_row", [(y,z),(y,z+330),(y+330,z+330),(y+380,z+700),(y+520,z+700),(y+520,z)], x0, x1, note="Koltuk sırası" if i == 0 else "")
    w = c.part("front_wall", "ön duvar", DARK); w.box("front_wall", -9100, 9100, -4250, -3950, 0, 2300, note="Pist kenarı duvarı")
    a = c.part("wall_art", "duvar blokları", YELLOW); 
    for x in (-8300, -2000, 4300): slash(a, "wall_block", x, 600, 2600, 1100, -4310, -4200, .5, "Eğik sponsor bloğu" if x < -8000 else "")
    b = c.part("wall_art_white", "beyaz bloklar", WHITE)
    for x in (-5000, 1300, 7100): slash(b, "wall_block", x, 600, 700, 1100, -4310, -4200, .5)
    k = c.part("back", "arka kat", CONC2); k.box("back", -9000, 9000, 3350, 5400, 0, 9000, note="Arka yapı"); g = c.part("lounge", "loca camı", GLASS); g.box("lounge", -8600, 8600, 3280, 5460, 7300, 8700, note="Loca camı"); g.box("back_window", -8000, 8000, 5300, 5470, 1300, 3000, note="Arka giriş camı"); g.box("back_window", -8000, 8000, 5300, 5470, 4300, 5900)
    o = c.part("columns", "çatı taşıyıcıları", STEEL2, steel=True)
    for x in (-8700, -2900, 2900, 8700):
        o.box("column", x-180, x+180, 4500, 4860, 8900, 11720, note="Çelik kolon" if x < -8000 else ""); barx(o, "raker", (4300, 9600), (-600, 12150), 330, x-110, x+110, "Eğik payanda" if x < -8000 else "")
    r = c.part("roof", "konsol çatı", WHITE); r.px("roof", [(-4300,12400),(-4300,12700),(5500,11950),(5500,11600)], -9300, 9300, note="Konsol çatı")
    e = c.part("roof_edge", "çatı alnı", RED); e.box("roof_edge", -9350, 9350, -4450, -4260, 12250, 12900, note="Kırmızı çatı alnı")
    l = c.part("floods", "çatı projektörleri", LAMP)
    for x in (-7000, -2300, 2300, 7000): l.box("flood", x-500, x+500, -4180, -3800, 12080, 12400, note="Projektör" if x < -6000 else "")
    f = c.part("flag_poles", "bayrak direkleri", STEEL, steel=True)
    for x in (-8000, 0, 8000): f.box("flag_pole", x-60, x+60, 4440, 4560, 11600, 15600, note="Bayrak direği" if x < 0 else "")
    for s, x, col in (("a", -8000, RED), ("b", 0, YELLOW), ("c", 8000, SKY)):
        q = c.part("flag_"+s, "bayrak", col); q.box("flag", x+50, x+1900, 4470, 4530, 14300, 15500, note="Bayrak"); c.move("flag_"+s.upper(), ["flag_"+s], "swing", (x, 4500, 15000), (0, 0, 1), 22, .7+.1*abs(x)/8000)
    return c

def pits():
    c = Prop("pits", "Pit binası", BIG, "break")
    X = (-6000, 0, 6000)
    s = c.part("walls", "bölme duvarları", CONC)
    for x in (-9000, -3000, 3000, 9000): s.box("bay_wall", x-300, x+300, -3500, 3500, 0, 4200, note="Garaj bölmesi" if x < -8000 else "")
    s.box("back_wall", -9000, 9000, 3100, 3500, 0, 4200, note="Arka duvar")
    f = c.part("slab", "kat döşemesi", CONC2); f.box("slab", -9500, 9500, -4300, 3700, 4200, 4750, note="Öne çıkan döşeme"); f.box("apron", -9300, 9300, -3600, 3500, 0, 90, note="Garaj zemini")
    b = c.part("bay_back", "takım paneli", DARK)
    for x in X: b.box("team_panel", x-2600, x+2600, 2900, 3140, 90, 3900, note="Garaj arka paneli" if x < 0 else "")
    for S, x, col in (("a", -6000, RED), ("b", 0, YELLOW), ("c", 6000, SKY)):
        q = c.part("bay_"+S, "garaj rengi", col); q.box("header", x-2700, x+2700, -3560, -3350, 3500, 4200, note="Garaj alınlığı"); q.box("bench", x-2400, x+2400, 2100, 2850, 90, 1100, note="Takım tezgâhı"); slash(q, "panel_slash", x-900, 1700, 900, 1500, 2830, 2950, .5, "Panel bloğu")
    n = c.part("bay_numbers", "garaj numaraları", WHITE)
    for i, x in enumerate(X): number(n, str(i+1), 520, x, 3850, -3610, -3500, "Garaj numarası" if i == 0 else "")
    h = c.part("shutter", "kepenk", STEEL)
    for i in range(4): h.box("slat", 3350, 8650, -3330, -3250+(i % 2)*40, 1700+i*460, 2150+i*460, note="Yarı açık kepenk" if i == 0 else "")
    c.move("shutter", ["shutter"], "slide", (6000, -3300, 2600), (0, 0, 1), 420, .25)
    u = c.part("lounge", "üst kat camı", GLASS); u.box("lounge", -8800, 8800, -2300, 3300, 4700, 7900, note="Camlı üst kat")
    m = c.part("lounge_frame", "cephe çıtaları", WHITE, steel=True)
    for i in range(9): x = -8700+i*2175; m.box("mullion", x-80, x+80, -2380, 3380, 4750, 7850, note="Cephe çıtası" if i == 0 else "")
    r = c.part("roof", "çatı", CONC); r.box("roof", -9500, 9500, -3300, 3800, 7850, 8350, note="Geniş saçaklı çatı"); r.box("stair_head", 5500, 8200, 500, 3000, 8300, 10300, note="Merdiven kulesi")
    e = c.part("roof_edge", "çatı alnı", RED); e.box("roof_edge", -9550, 9550, -3420, -3290, 7780, 8450, note="Kırmızı çatı alnı")
    t = c.part("terrace", "teras korkuluğu", STEEL2, steel=True); rail(t, -9400, 9400, -4200, 4750, 6, note="Teras korkuluğu"); rail(t, -9300, 5000, -3100, 8350, 4, note="Çatı korkuluğu")
    a = c.part("roof_kit", "çatı donanımı", DARK); a.box("ac_unit", -7500, -5700, 600, 2400, 8300, 9400, note="Klima"); a.box("ac_unit", -4900, -3100, 600, 2400, 8300, 9400); a.box("gantry", -8800, 8800, -4150, -3950, 3050, 3230, note="Hortum rayı")
    for x in (-8700, -3000, 3000, 8700): a.box("gantry_drop", x-70, x+70, -4120, -3980, 3200, 4250)
    return c

def screen():
    c = Prop("screen", "Dev ekran", BIG, "topple")
    b = c.part("footing", "beton ayak", CONC)
    for x in (-3600, 3600): b.taper("footing", (x-1400,x+1400,-1700,1900), 0, (x-1200,x+1200,-1500,1700), 800, "Beton ayak" if x < 0 else "")
    k = c.part("legs", "kafes direkler", STEEL, steel=True)
    for x in (-3600, 3600):
        for sx in (-700, 700):
            for y in (-500, 900): k.box("leg", x+sx-90, x+sx+90, y-90, y+90, 700, 11400, note="Kafes dikmesi" if x < 0 and sx < 0 and y < 0 else "")
        for i in range(2):
            for y in (-500, 900): bary(k, "brace", (x-700, 800+i*1900), (x+700, 2700+i*1900), 130, y-60, y+60, "Çapraz" if x < 0 and i == 0 and y < 0 else "")
    s = c.part("screen_case", "ekran kasası", DARK); s.box("screen_case", -6300, 6300, -1250, -550, 4800, 11900, note="Ekran kasası")
    p = c.part("panel", "ekran", "#17305A"); p.box("panel", -5950, 5950, -1330, -1200, 5150, 11550, note="Ekran yüzeyi")
    # ekranda pist haritası ve sıralama
    out = [(-5200,6300),(-4200,5600),(-1800,5600),(-1100,6500),(-1500,7600),(-500,8700),(-600,10100),(-2000,11000),(-4300,10900),(-5300,9600),(-4600,8000)]
    cx, cz = sum(a for a, _ in out)/11, sum(b for _, b in out)/11; m = c.part("track_map", "pist haritası", WHITE)
    for i in range(11):
        A, B = out[i], out[(i+1) % 11]; g = lambda q: (cx+(q[0]-cx)*.86, cz+(q[1]-cz)*.86); m.py("track_line", ccw([A, B, g(B), g(A)]), -1400, -1300, note="Pist haritası" if i == 0 else "")
    d = c.part("start_mark", "haritadaki araç", RED); d.py("car_dot", ngon(300, 8, -550, 9400), -1470, -1320, note="Lider işareti"); d.box("bar", 500, 5300, -1400, -1300, 10250, 10950, note="Lider çubuğu"); c.move("car_dot", ["start_mark"], "pulse", (500, -1400, 9900), (0, 0, 1), .05, 1)
    for i, (col, x1) in enumerate(((YELLOW, 4500), (SKY, 3700), ("#3FBF6E", 2900), (WHITE, 2300))): q = c.part("bar_%d" % i, "sıralama çubuğu", col); q.box("bar", 500, x1, -1400, -1300, 9200-i*1050, 9900-i*1050, note="Sıralama çubuğu")
    c.move("bars", ["bar_0", "bar_1", "bar_2"], "pulse", (500, -1350, 8500), (1, 0, 0), .12, .4)
    h = c.part("hood", "ekran siperi", BLACK); h.box("hood", -6400, 6400, -1900, -500, 11850, 12050, note="Güneş siperi"); h.box("hood_side", -6420, -6250, -1650, -500, 4750, 11900); h.box("hood_side", 6250, 6420, -1650, -500, 4750, 11900)
    w = c.part("catwalk", "bakım yolu", STEEL2, steel=True); w.box("catwalk", -6300, 6300, -560, 1300, 4500, 4650, note="Arka bakım yolu"); rail(w, -6200, 6200, 1230, 4650, 7, note="Yol korkuluğu"); w.box("rear_rib", -6000, 6000, -600, -300, 7000, 7300, note="Arka kiriş"); w.box("rear_rib", -6000, 6000, -600, -300, 9800, 10100)
    l = c.part("ladder", "merdiven", YELLOW, steel=True); l.box("ladder_side", 4950, 5030, 1300, 1380, 0, 5500, note="Bakım merdiveni"); l.box("ladder_side", 5470, 5550, 1300, 1380, 0, 5500)
    for i in range(9): l.box("rung", 5000, 5500, 1310, 1370, 400+i*550, 460+i*550)
    a = c.part("ad_strip", "alt bant", RED); a.box("ad_strip", -6300, 6300, -1290, -560, 4350, 4790, note="Kırmızı alt bant")
    return c

def podium():
    c = Prop("podium", "Podyum", MEDIUM, "break")
    b = c.part("stage", "sahne", DARK); b.box("stage", -5200, 5200, -2600, 2600, 0, 700, note="Sahne platformu")
    e = c.part("stage_edge", "sahne kenarı", RED); e.box("stage_edge", -5250, 5250, -2680, -2580, 420, 760, note="Kırmızı sahne kenarı")
    for S, x, h, col in (("one", 0, 1500, YELLOW), ("two", -2100, 1050, WHITE), ("three", 2100, 700, WHITE)): c.part("step_"+S, "basamak", col).box("step", x-1020, x+1020, -1200, 900, 700, 700+h, note="Derece basamağı")
    n = c.part("digits", "derece numaraları", BLACK); number(n, "1", 900, 0, 1500, -1260, -1150); number(n, "2", 660, -2100, 1230, -1260, -1150, ""); number(n, "3", 480, 2100, 1060, -1260, -1150, "")
    s = c.part("backdrop", "arka pano", DARK); s.box("backdrop", -4700, 4700, 1500, 1750, 700, 6200, note="Arka pano")
    r = c.part("panel_red", "kırmızı bloklar", RED); w = c.part("panel_white", "beyaz bloklar", WHITE)
    for i, x in enumerate((-4300, -2300, -300, 1700)):
        slash(r if i % 2 == 0 else w, "panel_block", x, 3900, 1100, 1700, 1430, 1560, .4, "Eğik pano bloğu" if i < 2 else "")
    checker(w, -4600, 2950, 460, 20, 1, 1430, 1560, "Damalı bant")
    t = c.part("frame_steel", "çelik kasa", STEEL, steel=True)
    for x in (-4950, 4950): t.box("truss_post", x-130, x+130, 1450, 1710, 650, 6700, note="Yan kule" if x < 0 else ""); t.box("truss_post", x-130, x+130, 2150, 2410, 650, 6700); [barx(t, "truss_brace", (1600, 800+i*1500), (2280, 2300+i*1500), 100, x-60, x+60) for i in range(4)]
    t.box("truss_top", -5080, 5080, 1450, 1710, 6500, 6760, note="Üst kiriş"); t.box("truss_top", -5080, 5080, 2150, 2410, 6500, 6760)
    for x in (-3000, 0, 3000): t.box("truss_link", x-70, x+70, 1650, 2200, 6560, 6700)
    l = c.part("spots", "sahne ışıkları", LAMP); k = c.part("spot_case", "ışık kasaları", BLACK)
    for x in (-3600, -1200, 1200, 3600): k.box("spot_case", x-240, x+240, 900, 1450, 6250, 6720, note="Işık kasası" if x < -3000 else ""); l.box("spot", x-190, x+190, 850, 920, 6300, 6670, note="Sahne ışığı" if x < -3000 else "")
    c.move("spots", ["spots"], "pulse", (0, 885, 6485), (0, 1, 0), .6, .9)
    a = c.part("stair", "yan merdiven", STEEL2)
    for i in range(3): a.box("stage_step", -6100+i*300, -5190, -900, 900, 0, 230*(i+1), note="Yan basamak" if i == 0 else "")
    g = c.part("trophy", "kupa", "#D9A62E"); g.cone("cup", 170, 1900, 380, 2500, 8, 4100, -900, "Kupa"); g.cyl("cup_stem", 90, 1550, 1950, 6, 4100, -900); g.box("cup_foot", 3880, 4320, -1120, -680, 1450, 1580); h = c.part("plinth", "kupa ayağı", WHITE); h.box("plinth", 3750, 4450, -1250, -550, 680, 1460, note="Kupa kaidesi"); return c

def tent():
    c = Prop("tent", "Takım çadırı", MEDIUM, "break")
    f = c.part("poles", "çadır direkleri", STEEL, steel=True)
    for x in (-3400, 0, 3400):
        for y in (-2300, 2300): f.box("pole", x-65, x+65, y-65, y+65, 0, 3100, note="Çadır direği" if x < 0 and y < 0 else "")
    for y in (-2300, 2300): f.box("eave_bar", -3450, 3450, y-60, y+60, 3000, 3120)
    w = c.part("weights", "ayak ağırlıkları", DARK)
    for x in (-3400, 3400):
        for y in (-2300, 2300): w.box("weight", x-300, x+300, y-300, y+300, 0, 260, note="Beton ağırlık" if x < 0 and y < 0 else "")
    for s, x0, x1, col in (("a", -3700, -1240, RED), ("b", -1235, 1235, WHITE), ("c", 1240, 3700, RED)):
        c.part("roof_"+s, "çadır örtüsü", col).px("canopy", [(-2600,2750),(-2600,3150),(0,4300),(2600,3150),(2600,2750),(2520,2750),(2520,3100),(0,4200),(-2520,3100),(-2520,2750)], x0, x1, note="Gergin çadır örtüsü")
    b = c.part("back_wall", "arka perde", DARK); b.box("back_wall", -3350, 3350, 2240, 2300, 60, 3000, note="Arka perde")
    a = c.part("wall_art", "perde bloğu", YELLOW)
    for i in range(3): slash(a, "wall_slash", -2400+i*1500, 800, 700, 1500, 2190, 2260, .4, "Eğik blok" if i == 0 else "")
    s = c.part("side_flap", "yan perde", WHITE); s.box("side_flap", 3400, 3450, -2200, 2200, 150, 3000, note="Yan perde"); c.move("side_flap", ["side_flap"], "swing", (3425, 0, 3000), (0, 1, 0), 5, .5)
    t = c.part("bench", "çalışma tezgâhı", STEEL2); t.box("bench_top", -2900, 100, 1300, 2100, 850, 950, note="Tezgâh"); 
    for x in (-2800, -100): t.box("bench_leg", x-50, x+50, 1350, 2050, 0, 870)
    d = c.part("drawers", "takım sandığı", RED); d.box("tool_chest", -2600, -1200, 1400, 2050, 100, 840, note="Alet sandığı"); d.box("crate", -900, -250, 1450, 2000, 950, 1350, note="Malzeme kutusu")
    m = c.part("monitor", "telemetri ekranı", BLACK); m.box("monitor", -2500, -1300, 1750, 1850, 1150, 1900, note="Telemetri ekranı"); m.box("monitor_foot", -2000, -1800, 1700, 1900, 940, 1200)
    g = c.part("graph", "telemetri çizgisi", SKY); [g.box("graph_bar", -2400+i*220, -2260+i*220, 1720, 1770, 1240, 1240+h, note="Telemetri çubuğu" if i == 0 else "") for i, h in enumerate((200, 380, 300, 520, 430))]; c.move("graph", ["graph"], "pulse", (-1900, 1745, 1240), (0, 0, 1), .15, 1)
    r = c.part("tyres", "yedek lastikler", RUBBER)
    for x, k in ((1300, 4), (2350, 3)):
        for i in range(k): r.cone("tyre", 400, 20+i*330, 440, 165+i*330, 10, x, 1500, "Lastik istifi" if x < 2000 and i == 0 else ""); r.cone("tyre_top", 440, 165+i*330, 400, 325+i*330, 10, x, 1500)
    return c

def tyrerack():
    c = Prop("tyrerack", "Lastik istasyonu", MEDIUM, "break")
    f = c.part("rack", "raf iskeleti", STEEL, steel=True)
    for x in (-2700, 0, 2700):
        for y in (-520, 520): f.box("rack_post", x-55, x+55, y-55, y+55, 0, 2900, note="Raf dikmesi" if x < 0 and y < 0 else "")
    for z in (260, 1500):
        for y in (-330, 330): f.box("rack_beam", -2750, 2750, y-50, y+50, z, z+90, note="Raf kirişi" if z < 300 and y < 0 else "")
    r = c.part("tyres", "yarış lastikleri", RUBBER); h = c.part("rims", "jantlar", WHITE); k = c.part("bands", "karışım bandı", YELLOW)
    for z in (775, 2015):
        for i, x in enumerate((-2050, -900, 900, 2050)):
            coney(r, "tyre", 440, -210, 440, 210, x, z, 10, "Dizili lastik" if i == 0 and z < 900 else ""); coney(k, "band", 345, -225, 345, 225, x, z, 8, "Yan bant" if i == 0 and z < 900 else ""); coney(h, "rim", 285, -240, 285, 240, x, z, 8, "Jant" if i == 0 and z < 900 else "")
    t = c.part("sign", "üst tabela", RED); t.box("sign", -2800, 2800, -620, 620, 2880, 3380, note="Kırmızı üst tabela"); w = c.part("sign_art", "tabela blokları", WHITE); [slash(w, "sign_block", -2300+i*950, 2960, 450, 330, -670, -600, .5, "Eğik blok" if i == 0 else "") for i in range(5)]
    # hava kompresörü ve hortum kolu
    a = c.part("compressor", "hava kompresörü", BLUE); a.box("compressor", 3200, 4700, -650, 650, 300, 1150, note="Kompresör gövdesi"); a.px("tank", ngon(330, 8, 0, 1450), 3150, 4750, note="Yatay hava tankı")
    d = c.part("skid", "kompresör ayağı", DARK); d.box("skid", 3100, 4800, -700, 700, 0, 310, note="Taşıyıcı kızak"); d.box("grille", 3350, 4250, -700, -640, 450, 1000, note="Havalandırma")
    m = c.part("mast", "hortum direği", STEEL2, steel=True); m.box("mast", 3850, 4050, 730, 930, 0, 3900, note="Hortum direği")
    b = c.part("boom", "hortum kolu", YELLOW); b.box("boom", 3870, 4030, -1900, 900, 3750, 3900, note="Dönen hortum kolu"); b.box("hose", 3915, 3985, -1880, -1810, 1700, 3800, note="Sarkan hortum"); b.box("hose_end", 3850, 4050, -1950, -1740, 1500, 1720, note="Hortum ucu"); c.move("boom", ["boom"], "swing", (3950, 830, 3800), (0, 0, 1), 24, .35)
    g = c.part("gauge", "gösterge", RED); coney(g, "gauge", 170, -740, 170, -640, 4480, 800, 8, "Basınç göstergesi"); c.move("gauge", ["gauge"], "pulse", (4480, -690, 800), (0, 1, 0), .15, 1.4); return c

def generator():
    c = Prop("generator", "Jeneratör", MEDIUM, "burst")   # büyük olay: patlar
    s = c.part("skid", "kızak ve yakıt deposu", DARK); s.box("skid", -2900, 2900, -1150, 1150, 0, 520, note="Kızak ve yakıt deposu"); [s.box("fork_pocket", x-280, x+280, -1190, 1190, 140, 360) for x in (-1200, 1200)]
    b = c.part("cabinet", "ses yalıtımlı kabin", YELLOW); b.box("cabinet", -2750, 1500, -1050, 1050, 520, 2700, note="Kabin")
    e = c.part("radiator", "radyatör bölümü", CONC2); e.box("radiator", 1520, 2750, -1050, 1050, 520, 2600, note="Radyatör bölümü")
    r = c.part("lid", "üst kapak", DARK); r.box("lid", -2850, 1600, -1150, 1150, 2690, 2840, note="Üst kapak"); r.box("corner", -2800, -2650, -1100, 1100, 520, 2700, note="Koyu köşe")
    l = c.part("louvers", "havalandırma panjuru", BLACK)
    for x in (-2300, -900):
        for i in range(4): l.box("louver", x, x+1100, -1100, 1100, 850+i*330, 1050+i*330, note="Panjur" if x < -2000 and i == 0 else "")
    d = c.part("door_lines", "kapı kolları", STEEL); d.box("handle", 330, 420, -1120, 1120, 1500, 1850, note="Kapı kolu"); d.box("hinge", 1300, 1380, -1110, 1110, 900, 1050); d.box("hinge", 1300, 1380, -1110, 1110, 2100, 2250)
    f = c.part("fan_ring", "fan çerçevesi", BLACK); f.px("fan_ring", ngon(820, 10, 0, 1560), 2700, 2800, note="Fan çerçevesi"); g = c.part("fan", "soğutma fanı", WHITE)
    for i in range(4): a = math.pi/2*i; g.px("blade", ccw([(R*math.cos(a+t), 1560+R*math.sin(a+t)) for R, t in ((160, -.6), (720, -.12), (720, .5), (160, .6))]), 2790, 2850, note="Fan kanadı" if i == 0 else "")
    g.px("fan_hub", ngon(200, 6, 0, 1560), 2780, 2890, note="Fan göbeği"); c.move("fan", ["fan"], "spin", (2820, 0, 1560), (1, 0, 0), 420)
    x = c.part("stack", "egzoz bacası", STEEL, steel=True); x.cyl("stack", 170, 2750, 3900, 8, -1900, 400, "Egzoz bacası"); x.cyl("muffler", 330, 2830, 3350, 8, -1900, 400, "Susturucu"); h = c.part("rain_cap", "baca kapağı", RED); h.box("rain_cap", -2120, -1680, 180, 620, 3930, 3990, note="Titreyen baca kapağı"); c.move("rain_cap", ["rain_cap"], "swing", (-1900, 180, 3960), (1, 0, 0), 14, 5)
    p = c.part("panel", "kumanda paneli", WHITE); p.box("panel", 520, 1200, -1110, -1000, 1350, 2350, note="Kumanda paneli"); q = c.part("lamps", "uyarı lambaları", RED); [q.box("lamp", 600+i*200, 720+i*200, -1150, -1090, 2080, 2230, note="Uyarı lambası" if i == 0 else "") for i in range(3)]; c.move("lamps", ["lamps"], "pulse", (860, -1120, 2155), (0, 1, 0), .5, 2)
    w = c.part("warning", "uyarı şeridi", BLACK); [slash(w, "hazard", -2550+i*620, 560, 260, 190, -1080, -1000, .8, "Uyarı şeridi" if i == 0 else "") for i in range(6)]
    k = c.part("cable", "kablo kutusu", "#FF7A1C"); k.box("outlet", 1700, 2500, -1190, -1040, 700, 1200, note="Priz kutusu"); k.box("cable", 1850, 1970, -1700, -1100, 0, 110, note="Kablo"); k.box("cable", 1850, 1970, -1220, -1100, 0, 800); k.box("cable", 2200, 2320, -1900, -1100, 0, 110); k.box("cable", 2200, 2320, -1220, -1100, 0, 800); return c

def camtower():
    c = Prop("camtower", "Kamera kulesi", MEDIUM, "topple"); W = 1150; H = 6000
    f = c.part("scaffold", "iskele dikmeleri", STEEL, steel=True)
    for x in (-W, W):
        for y in (-W, W): f.box("leg", x-60, x+60, y-60, y+60, 0, H+1100, note="İskele dikmesi" if x < 0 and y < 0 else "")
    for z in (300, 2200, 4100):
        for s in (-W, W): f.box("ledger_x", -W, W, s-45, s+45, z, z+90, note="Yatay boru" if z < 400 and s < 0 else ""); f.box("ledger_y", s-45, s+45, -W, W, z+100, z+190)
    b = c.part("braces", "çapraz borular", YELLOW, steel=True)
    for i in range(3):
        z = 390+i*1900
        for s in (-W, W): bary(b, "brace_x", (-W, z), (W, z+1800), 80, s*1.055-35, s*1.055+35, "Sarı çapraz" if i == 0 and s < 0 else ""); barx(b, "brace_y", (W, z), (-W, z+1800), 80, s*1.055-35, s*1.055+35)
    p = c.part("jacks", "ayak pabuçları", DARK)
    for x in (-W, W):
        for y in (-W, W): p.box("foot", x-230, x+230, y-230, y+230, 0, 130, note="Ayak pabucu" if x < 0 and y < 0 else "")
    d = c.part("platform", "platform", CONC2); d.box("platform", -1500, 1500, -1500, 1500, H, H+150, note="Çalışma platformu")
    s = c.part("skirt", "korkuluk örtüsü", RED); s.box("skirt", -1520, 1520, -1540, -1480, H+100, H+1000, note="Kırmızı örtü"); s.box("skirt_side", -1540, -1480, -1470, 1500, H+100, H+1000); s.box("skirt_side", 1480, 1540, -1470, 1500, H+100, H+1000)
    w = c.part("skirt_art", "örtü blokları", WHITE); [slash(w, "skirt_block", -1200+i*800, H+320, 380, 450, -1580, -1520, .5, "Eğik blok" if i == 0 else "") for i in range(3)]
    r = c.part("canopy", "tente", WHITE); r.px("canopy", [(-1700,H+2900),(-1700,H+3020),(1600,H+2700),(1600,H+2580)], -1650, 1650, note="Eğik tente"); q = c.part("canopy_posts", "tente direkleri", STEEL2, steel=True)
    for x in (-1400, 1400): q.box("post", x-45, x+45, 1330, 1420, H+100, H+2640, note="Tente direği" if x < 0 else ""); q.box("post", x-45, x+45, -1420, -1330, H+100, H+2900)
    l = c.part("ladder", "merdiven", STEEL2, steel=True); [l.box("ladder_side", x-35, x+35, 1330, 1400, 0, H+900, note="Tırmanma merdiveni" if x < 0 else "") for x in (-270, 270)]; [l.box("rung", -240, 240, 1340, 1390, 350+i*480, 400+i*480) for i in range(12)]
    t = c.part("tripod", "kamera ayağı", BLACK); t.cyl("tripod", 60, H+140, H+1300, 6, 0, -700, "Kamera ayağı"); [strut(t, "tripod_leg", (x, y, H+140), (x*.12, -700+(y+700)*.12, H+950), 70, note="") for x, y in ((-450, -950), (450, -950), (0, -200))]
    k = c.part("camera", "yayın kamerası", DARK); k.box("camera", -230, 230, -1050, -150, H+1300, H+1750, note="Yayın kamerası"); k.box("viewfinder", 230, 430, -500, -200, H+1500, H+1750, note="Bakaç"); m = c.part("lens", "objektif", SKY); coney(m, "lens", 220, -1550, 170, -1040, 0, H+1525, 8, "Objektif"); c.move("camera", ["camera", "lens"], "swing", (0, -700, H+1300), (0, 0, 1), 32, .35)
    a = c.part("tally", "yayın ışığı", RED); a.box("tally", -1450, -1250, -1500, -1300, H+3000, H+3250, note="Yayın ışığı"); c.move("tally", ["tally"], "pulse", (-1350, -1400, H+3100), (0, 0, 1), .3, 1.5); return c

def pitwall():
    c = Prop("pitwall", "Pit duvarı", SMALL, "break")
    w = c.part("wall", "beton duvar", CONC); w.px("wall", [(-450,0),(-450,250),(-200,450),(-170,1150),(170,1150),(200,450),(450,250),(450,0)], -2500, 2500, note="Beton pit duvarı")
    s = c.part("wall_band", "duvar bandı", RED); s.box("wall_band", -2510, 2510, -220, 220, 960, 1180, note="Kırmızı üst bant")
    f = c.part("gantry", "komuta sehpası", STEEL2, steel=True); [f.box("gantry_post", x-60, x+60, 260, 380, 0, 2900, note="Sehpa direği" if x < 0 else "") for x in (-1900, 1900)]; f.box("desk", -2050, 2050, 230, 900, 1250, 1340, note="Komuta masası")
    r = c.part("canopy", "gölgelik", WHITE); r.px("canopy", [(-700,2950),(-700,3060),(1200,2820),(1200,2710)], -2300, 2300, note="Gölgelik")
    m = c.part("monitors", "ekranlar", BLACK); g = c.part("monitor_glow", "ekran görüntüsü", SKY)
    for i, x in enumerate((-1400, -470, 470, 1400)): m.box("monitor", x-400, x+400, 300, 400, 1700, 2300, note="Ekran" if i == 0 else ""); g.box("glow", x-340, x+340, 390, 430, 1760, 2240, note="Ekran görüntüsü" if i == 0 else "")
    m.box("monitor_bar", -1950, 1950, 280, 360, 1960, 2040); c.move("screens", ["monitor_glow"], "pulse", (0, 410, 2000), (0, 1, 0), .4, .8)
    t = c.part("stools", "tabureler", YELLOW); [t.box("stool", x-200, x+200, 950, 1350, 850, 950, note="Tabure" if x < 0 else "") for x in (-1200, 0, 1200)]; [f.box("stool_leg", x-40, x+40, 1110, 1190, 0, 860) for x in (-1200, 0, 1200)]; return c

def foamblock():
    c = Prop("foamblock", "Köpük blok", SMALL, "break")
    for i, (x, z, col) in enumerate(((-1530, 0, RED), (0, 0, WHITE), (1530, 0, RED), (-765, 1000, WHITE), (765, 1000, RED))): c.part("block_%d" % i, "köpük blok", col).pz("block", ccw([(x-750,-450),(x-650,-550),(x+650,-550),(x+750,-450),(x+750,450),(x+650,550),(x-650,550),(x-750,450)]), z+(10 if z else 0), z+990, note="Çarpışma köpüğü")
    s = c.part("straps", "bağlama kayışları", BLACK); [s.box("strap", -2310, 2310, -580, 580, z, z+90, note="Kayış" if z < 500 else "") for z in (260, 660)]; s.box("strap", -1545, 1545, -580, 580, 1450, 1540); return c

def adboard():
    c = Prop("adboard", "Reklam panosu", SMALL, "break")
    b = c.part("board", "pano", DARK); b.box("board", -3000, 3000, -60, 60, 250, 1550, note="Pist kenarı panosu")
    r = c.part("block_red", "kırmızı blok", RED); r.py("block", [(-2950,300),(-1300,300),(-700,1500),(-2950,1500)], -110, -40, note="Keskin renk bloğu"); w = c.part("block_white", "beyaz blok", WHITE); [slash(w, "stripe", -1000+i*430, 300, 200, 1200, -110, -40, .5, "Eğik şerit" if i == 0 else "") for i in range(3)]
    y = c.part("block_yellow", "sarı üçgen", YELLOW); y.py("triangle", [(1150,420),(2050,420),(1600,1380)], -110, -40, note="Üçgen işaret"); y.py("hexagon", ngon(430, 6, 2450, 900, 0), -110, -40, note="Altıgen işaret")
    f = c.part("frame_steel", "taşıyıcı", STEEL, steel=True); f.box("top_rail", -3060, 3060, -80, 80, 1540, 1630, note="Üst profil"); f.box("low_rail", -3060, 3060, -80, 80, 170, 260)
    for x in (-2400, 0, 2400): f.box("leg", x-45, x+45, 50, 130, 0, 1560, note="Ayak" if x < 0 else ""); barx(f, "brace", (850, 60), (110, 1300), 90, x-35, x+35, "Arka payanda" if x < 0 else ""); f.box("foot", x-60, x+60, -350, 950, 0, 70)
    return c

def flagpole():
    c = Prop("flagpole", "Bayrak direği", SMALL, "topple")
    b = c.part("footing", "beton kaide", CONC); b.taper("footing", (-550,550,-550,550), 0, (-420,420,-420,420), 450, "Beton kaide"); p = c.part("pole", "direk", WHITE, steel=True); p.cone("pole", 95, 430, 60, 8200, 8, note="Direk"); p.box("arm", 0, 2450, -30, 30, 7950, 8020, note="Üst kol"); p.cyl("cap", 110, 8180, 8330, 6, note="Tepe")
    f = c.part("flag_cloth", "bayrak", BLACK); f.box("flag", 90, 2400, -22, 22, 3750, 7940, note="Dikey yarış bayrağı"); w = c.part("flag_checks", "damalar", WHITE); checker(w, 100, 5800, 570, 4, 3, -40, 40, "Dama deseni"); r = c.part("flag_band", "bayrak bandı", RED); r.box("band", 90, 2400, -40, 40, 3760, 4500, note="Kırmızı alt bant"); r.box("band_top", 90, 2400, -40, 40, 5450, 5640)
    c.move("flag", ["flag_cloth", "flag_checks", "flag_band"], "swing", (0, 0, 6000), (0, 0, 1), 16, .7); return c

def fueldrum():
    c = Prop("fueldrum", "Yakıt varili", SMALL, "burst")
    p = c.part("pallet", "çelik palet", STEEL2); p.box("pallet", -1000, 1000, -650, 650, 90, 190, note="Palet"); [p.box("runner", x-90, x+90, -640, 640, 0, 95) for x in (-850, 0, 850)]
    for S, x, col in (("a", -480, RED), ("b", 480, BLUE)):
        d = c.part("drum_"+S, "yakıt varili", col); d.cyl("drum", 400, 190, 1250, 8, x, 0, "Yakıt varili"); k = c.part("ribs_"+S, "varil çemberleri", WHITE if S == "a" else YELLOW); [k.cyl("rib", 425, z, z+60, 8, x, 0, "Çember" if z < 300 else "") for z in (510, 860)]
    l = c.part("caps", "kapak ve pompa", BLACK); l.cyl("lid", 330, 1240, 1290, 8, -480, 0, "Varil kapağı"); l.cyl("lid", 330, 1240, 1290, 8, 480, 0); l.cyl("pump", 55, 1280, 1900, 6, -480, 0, "El pompası"); l.box("spout", -480, -80, -40, 40, 1650, 1730, note="Pompa ağzı"); l.box("hose", -160, -80, -40, 40, 700, 1660, note="Hortum")
    h = c.part("crank", "pompa kolu", YELLOW); h.box("crank", -510, -450, -420, 60, 1860, 1930, note="Pompa kolu"); h.box("grip", -520, -440, -430, -350, 1750, 2050); c.move("crank", ["crank"], "swing", (-480, 0, 1900), (0, 0, 1), 20, .5); return c

def toolcart():
    c = Prop("toolcart", "El arabası takım dolabı", SMALL, "break")
    b = c.part("cabinet", "dolap", RED); b.box("cabinet", -750, 750, -380, 420, 260, 1250, note="Takım dolabı"); t = c.part("top", "üst tabla", RUBBER); t.box("top", -800, 800, -430, 470, 1245, 1320, note="Lastik üst tabla"); t.box("bumper", -790, 790, -420, 460, 200, 270)
    d = c.part("drawers", "çekmeceler", DARK); [d.box("drawer", -680, 680, -420, -360, z, z+h, note="Çekmece" if z < 400 else "") for z, h in ((310, 260), (600, 160))]; o = c.part("open_drawer", "açık çekmece", STEEL); o.box("open_drawer", -680, 680, -760, -300, 1010, 1190, note="Açılan çekmece"); c.move("open_drawer", ["open_drawer"], "slide", (0, -500, 1100), (0, 1, 0), 170, .4); d.box("drawer", -680, 680, -420, -360, 790, 960)
    k = c.part("grips", "kulplar", WHITE); [k.box("grip", -450, 450, -460, -410, z, z+45, note="Çekmece kulbu" if z < 500 else "") for z in (490, 690)]; k.px("push_bar", ccw([(-300,1050),(-300,1130),(340,1130),(340,1050)]), 880, 940, note="İtme kolu"); k.box("bar_mount", 740, 900, -260, -200, 1060, 1120); k.box("bar_mount", 740, 900, 240, 300, 1060, 1120)
    w = c.part("casters", "tekerlekler", RUBBER); [w.px("caster", ngon(115, 6, y, 99.59, 0), x-40, x+40, note="Tekerlek" if x < 0 and y < 0 else "") for x in (-620, 620) for y in (-270, 310)]
    p = c.part("backboard", "alet panosu", DARK); p.box("backboard", -750, 750, 400, 460, 1320, 2050, note="Alet panosu"); s = c.part("tools", "aletler", STEEL)
    for i, h in enumerate((520, 450, 380, 310)): x = -580+i*180; s.box("spanner", x-28, x+28, 370, 410, 1420, 1420+h, note="Anahtar takımı" if i == 0 else ""); s.box("spanner_head", x-60, x+60, 365, 410, 1410+h, 1500+h)
    s.box("tray", 200, 650, 0, 330, 1315, 1450, note="Bijon kutusu"); y = c.part("board_art", "sarı blok", YELLOW); y.box("parts_bin", 180, 380, 330, 410, 1500, 1900, note="Parça kutusu"); y.box("parts_bin", 450, 650, 330, 410, 1500, 1900); return c

ALL = [tower, bridge, grandstand, pits, screen, podium, tent, tyrerack, generator, camtower, pitwall, foamblock, adboard, flagpole, fueldrum, toolcart]
PLACES = {"bridge": (0, 32000), "tower": (-22000, 30000), "grandstand": (22000, 30000), "pits": (-22000, 15000), "screen": (0, 17000), "podium": (16000, 15000), "tent": (27500, 15000), "tyrerack": (-24000, 5500), "generator": (-14500, 5500),
          "camtower": (-8500, 5500), "pitwall": (9000, 5500), "foamblock": (15000, 5500), "adboard": (21500, 5500), "flagpole": (27500, 5500), "fueldrum": (-9500, 0), "toolcart": (9500, 0)}
if __name__ == "__main__": main(ALL, "Yarış Pisti çevresi", PLACES)
