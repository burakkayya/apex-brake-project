"""Sahil çevresi: kıyı yarış yolu. 1 simge, 1 yol üstü kemer, 5 büyük, 7 orta, 5 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Boyalı çelik, beton, tik döşeme, kaya ve yelken bezi. Kayalar benzer çokgenlerin üst üste daralan katlarıdır; yüzleri düz kalır."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
RED, NAVY, WHITE, YELLOW, ORANGE, SEA, FOAM = "#D8322A", "#17375E", "#EEF1F4", "#FFC21A", "#FF6A13", "#1B7FA3", "#E6F2F5"
CONC, CONC2, CONC3, STEEL, STEEL2, BLACK, GLASS, LAMP = "#C3C7C9", "#9CA2A6", "#74797E", "#A7AFB8", "#5B626C", "#23262C", "#1F3F5B", "#FFF1BD"
WOOD, WOOD2, SAND, SAND2, ROCK, ROCK2, ROCK3 = "#A06B40", "#6B4329", "#D3B47C", "#B8965F", "#8C7D6C", "#6F6459", "#A8967F"
LEAF, LEAF2, GRASS, STRUCT = "#2C7440", "#418C45", "#7D8F42", "#B8402A"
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

def scaled(unit, r, cx=0, cy=0): r, cx, cy = round(r, 2), round(cx, 2), round(cy, 2); return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in unit]
def seg(p, n, a, b, w, y0, y1, note=""):
    """XZ düzleminde, kalınlığı çubuğa dik ölçülen eğik profil."""
    L = math.hypot(b[0]-a[0], b[1]-a[1]); u, v = -(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2
    p.py(n, ccw([(a[0]+u, a[1]+v), (a[0]-u, a[1]-v), (b[0]-u, b[1]-v), (b[0]+u, b[1]+v)]), y0, y1, note=note)
def barrel(p, n, r, x0, x1, y, z, k=8, note=""): p.px(n, ngon(r, k, y, z), x0, x1, note=note)
HULL = [(-1, -.27), (.35, -.27), (.72, -.16), (1.08, 0), (.72, .16), (.35, .27), (-1, .27)]

def lighthouse():
    c = Prop("lighthouse", "Deniz feneri", HERO, "topple")   # simge ve büyük olay: yola devrilir
    r = c.part("rocks", "kayalık burun", ROCK); crag(r, "rock_base", 0, 0, 11400, 10200, [(0,1,0,0),(1300,.93,0,80),(2000,.8,0,200)], 1, "Fenerin oturduğu kayalık")
    d = c.part("rocks_dark", "ıslak kayalar", ROCK2)
    for i, (x, y, w, h) in enumerate(((-4700, -3300, 2600, 1600), (4500, -3500, 2800, 1100), (900, -5000, 2100, 900), (5200, 2200, 2300, 1900))): crag(d, "wet_rock", x, y, w, w*.85, [(0,1,0,0),(h*.7,.88,0,60),(h,.5,80,100)], i, "Kopmuş kaya" if i == 0 else "")
    f = c.part("foam", "kayaya vuran köpük", FOAM); crag(f, "foam_line", 0, -150, 12600, 11400, [(0,1,0,0),(200,.985,0,0)], 1, "Köpük çizgisi")
    b = c.part("footing", "beton kaide", CONC); b.cone("plinth", 3100, 1900, 2950, 2500, 10, note="Beton kaide"); b.cone("plinth", 2500, 2490, 2350, 3100, 10)
    R = lambda z: 2100-(z-3000)*.068; Z = (3050, 5500, 7950, 10400, 12850, 15300)
    for i, (a, e) in enumerate(zip(Z, Z[1:])): c.part("band_%d" % i, "gövde kuşağı", WHITE if i % 2 else RED).cone("band", R(a), a, R(e), e, 10, note="Boyalı kagir gövde")
    k = c.part("gallery", "balkon", BLACK); k.cone("corbel", 1240, 15100, 1950, 15650, 10, note="Konsol"); k.cyl("gallery_deck", 2050, 15640, 15840, 10, note="Balkon döşemesi")
    q = c.part("gallery_rail", "balkon korkuluğu", STEEL, steel=True)
    A, B = ngon(1970, 10), ngon(1890, 10)
    for z in (16250, 16700): [q.pz("rail", ccw([A[i], A[(i+1)%10], B[(i+1)%10], B[i]]), z, z+80, note="Korkuluk" if i == 0 and z < 16500 else "") for i in range(10)]
    for x, y in ngon(1930, 10): q.box("rail_post", x-45, x+45, y-45, y+45, 15800, 16720)
    n = c.part("lantern", "fener camı", GLASS); n.cyl("lantern", 1050, 15830, 17900, 8, note="Cam oda"); m = c.part("mullions", "çelik çıtalar ve kubbe", RED)
    for x, y in ngon(1060, 8): m.box("mullion", x-65, x+65, y-65, y+65, 15830, 17950)
    m.cyl("sill_ring", 1130, 15830, 16250, 8, note="Fener eteği"); m.cone("eave", 1420, 17890, 1330, 18120, 8, note="Çatı saçağı"); m.cone("dome", 1330, 18110, 760, 18950, 8, note="Kubbe"); m.cone("dome_top", 760, 18940, 180, 19350, 8)
    t = c.part("finial", "paratoner", STEEL2, steel=True); t.cyl("finial", 60, 19300, 21000, 6, note="Paratoner"); t.box("vane", -500, 500, -30, 30, 20250, 20330, note="Rüzgâr oku")
    l = c.part("beam", "dönen ışık", "#FFE9A0"); u = lambda s: [(a, 17050+b) for a, b in ngon(s, 6)]
    for s in (1, -1): l.loft("beam", f"xz({s*900})", u(260), f"xz({s*3900})", u(620), note="Işık huzmesi" if s > 0 else "")
    c.move("light", ["beam"], "spin", (0, 0, 17050), (0, 0, 1), 45)
    o = c.part("openings", "kapı ve pencereler", NAVY); o.box("tower_door", -480, 480, -2300, -1500, 3050, 5000, note="Çelik kapı")
    for z in (6700, 9200, 11700, 14200): h = R(z-430); o.box("tower_window", -260, 260, -h-50, -h+500, z-430, z+430, note="Kule penceresi" if z < 7000 else "")
    w = c.part("cottage", "taş bekçi evi", ROCK3); w.box("cottage", 2500, 5100, -1100, 1700, 1700, 4300, note="Taş bekçi evi"); w.px("gable", [(-1100,4290),(1700,4290),(300,5500)], 2500, 5100, note="Kalkan duvar")
    e = c.part("cottage_roof", "ev çatısı", "#8E2F25")
    e.px("roof_front", ccw([(-1500,4000),(-1500,4230),(300,5790),(300,5520)]), 2300, 5300, note="Kiremit çatı"); e.px("roof_back", ccw([(2100,4000),(2100,4230),(300,5790),(300,5520)]), 2300, 5300)
    g = c.part("cottage_glass", "ev camları", GLASS); [g.box("cottage_window", x, x+620, -1160, -1040, 2700, 3600, note="Pencere" if x < 3200 else "") for x in (2900, 4050)]
    s = c.part("steps", "beton basamaklar", CONC2)
    for i in range(6): s.box("step", -750, 750, -6000+i*560, -5000+i*560 if i < 5 else -2300, 0, 480+i*420, note="Kapıya çıkan basamak" if i == 0 else "")
    y = c.part("step_rail", "merdiven korkuluğu", YELLOW, steel=True)
    for x in (-700, 640): y.px("stair_rail", ccw([(-5800,1450),(-5800,1540),(-2900,3640),(-2900,3550)]), x, x+60, note="Sarı korkuluk" if x < 0 else ""); [y.box("stair_post", x+5, x+55, yy, yy+60, z0, z0+1100) for yy, z0 in ((-5790, 400), (-4400, 1400), (-3000, 2430))]
    return c

def steelarch():
    c = Prop("steelarch", "Çelik köprü kemeri", BIG, "solid")   # iç açıklık yerde 15,6 m; x = ±7 m'de 7 m yüksek
    I = [(-7800,900),(-7800,3700),(-7350,6700),(-5700,8900),(-3000,10200),(0,10600)]; I += [(-x,z) for x, z in I[-2::-1]]
    O = [(-9500,900),(-9400,4100),(-8750,7600),(-6700,10350),(-3500,11900),(0,12400)]; O += [(-x,z) for x, z in O[-2::-1]]
    def strip(L, w):
        """Kırıklı kuşak: her köşede açıortaya göre kaydırılmış iki kenar."""
        o = []
        for i, (x, z) in enumerate(L):
            a, b = L[max(0, i-1)], L[min(len(L)-1, i+1)]; d = math.hypot(b[0]-a[0], b[1]-a[1]); o.append((-(b[1]-a[1])/d*w/2, (b[0]-a[0])/d*w/2))
        return [(x+u, z+v) for (x, z), (u, v) in zip(L, o)]+[(x-u, z-v) for (x, z), (u, v) in list(zip(L, o))[::-1]]
    a = c.part("chords", "kemer kuşakları", STRUCT, steel=True); d = c.part("webs", "kafes çaprazlar", "#96321F", steel=True)
    for i, y in enumerate((-2500, 2050)):
        a.py("lower_chord", ccw(strip(I, 420)), y, y+450, note="Alt kuşak" if i == 0 else ""); a.py("upper_chord", ccw(strip(O, 480)), y, y+450, note="Üst kuşak" if i == 0 else "")
        for k in range(10): A, B = (I[k], O[k+1]) if k % 2 == 0 else (O[k], I[k+1]); seg(d, "web_brace", A, B, 190, y+90, y+360, "Çapraz" if i == 0 and k == 0 else "")
    t = c.part("ties", "rüzgâr bağları", STEEL2, steel=True)
    for k in range(1, 10): x, z = O[k]; t.box("cross_tie", x-150, x+150, -2100, 2100, z-150, z+150, note="Enine bağ" if k == 1 else "")
    for k in (3, 5, 7): x, z = I[k]; t.box("lower_tie", x-120, x+120, -2100, 2100, z-110, z+110, note="Alt enine bağ" if k == 3 else "")
    f = c.part("footing", "beton mesnet", CONC)
    for s in (-1, 1): f.taper("abutment", (*sorted((s*7650, s*10600)), -3300, 3300), 0, (*sorted((s*7650, s*9950)), -2900, 2900), 1300, "Beton mesnet" if s < 0 else "")
    h = c.part("hazard", "ikaz blokları", YELLOW); [h.box("hazard_block", *sorted((s*x, s*(x+420))), -3390, -3120, 100, 900, note="Sarı ikaz bloğu" if s < 0 and x < 8000 else "") for s in (-1, 1) for x in (7800, 8640, 9480)]
    g = c.part("sign", "yön levhası", NAVY); g.box("sign_board", -3600, 3600, -2760, -2560, 7600, 9300, note="Lacivert yön levhası"); t.box("sign_hanger", -3000, -2850, -2560, -2400, 9200, 10250, note="Levha askısı"); t.box("sign_hanger", 2850, 3000, -2560, -2400, 9200, 10250)
    v = c.part("sign_art", "levha okları", WHITE); chevrons(v, -3000, 7950, 4, 1350, 1000, 620, -2820, -2740, "Beyaz oklar"); l = c.part("sign_edge", "levha kenarı", RED); l.box("sign_edge", -3650, 3650, -2790, -2540, 7460, 7620, note="Kırmızı kenar")
    b = c.part("beacon", "tepe ışığı", "#FF3B2A"); b.cyl("beacon", 240, 12600, 13150, 6, note="Tepe ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (0, 0, 12850), (0, 0, 1), .22, 1.1); return c

def marinacrane():
    c = Prop("marinacrane", "Marina vinci", BIG, "topple")
    X, Y = 3500, 2900; k = c.part("tyres", "lastikler", BLACK); h = c.part("hubs", "jantlar", YELLOW)
    for x in (-X, X):
        for y in (-Y, Y): coney(k, "tyre", 760, y-260, 760, y+260, x, 760, 10, "Kalın lastik" if x+y < -6000 else ""); coney(h, "hub", 330, y-300, 330, y+300, x, 760, 6, "Jant" if x+y < -6000 else "")
    f = c.part("legs", "mavi çelik ayaklar", "#1C5FA8", steel=True)
    for x in (-X, X):
        for y in (-Y, Y): f.box("leg", x-260, x+260, y-420 if y < 0 else y+300, y-300 if y < 0 else y+420, 420, 1900, note="Çatal" if x+y < -6000 else ""); f.box("fork_top", x-300, x+300, y-430, y+430, 1700, 2000); strut(f, "leg", (x, y, 1990), (x*.93, y*.93, 9000), 470, 430, "Ayak" if x+y < -6000 else "")
    for y in (-Y, Y): f.box("side_beam", -X*.93-230, X*.93+230, y*.93-240, y*.93+240, 8800, 9450, note="Boyuna kiriş" if y < 0 else "")
    for x in (-X, X): f.box("end_beam", x*.93-210, x*.93+210, -Y*.93, Y*.93, 8850, 9400, note="Enine kiriş" if x < 0 else "")
    w = c.part("bands", "ikaz bantları", YELLOW)
    for x in (-X, X): w.box("leg_band", x*.985-300, x*.985+300, -Y*.985-275, -Y*.985+275, 2700, 3200, note="Sarı ayak bandı" if x < 0 else ""); w.box("leg_band", x*.985-300, x*.985+300, Y*.985-275, Y*.985+275, 2700, 3200)
    t = c.part("trolleys", "vinç arabaları", STEEL2, steel=True); s = c.part("slings", "askı kayışları", ORANGE)
    for x in (-1700, 1500):
        t.box("trolley_beam", x-190, x+190, -2750, 2750, 9430, 9760, note="Hareketli köprü" if x < 0 else ""); [t.box("winch", x-330, x+330, y-330, y+330, 9750, 10230, note="Makara" if x+y < -2000 else "") for y in (-1700, 1700)]
        for y in (-1, 1): strut(s, "sling_strap", (x, y*1130, 4600), (x, y*1500, 9400), 260, 60, "Askı kayışı" if x+y < -1700 else "")
        s.box("sling_belly", x-130, x+130, -1160, 1160, 3150, 3290, note="Karina altından geçen kayış" if x < 0 else "")
        for y in (-1, 1): strut(s, "sling_side", (x, y*1120, 3150), (x, y*1130, 4620), 260, 60)
    L = c.part("hull_low", "karina", RED); L.loft("hull_low", "xy(3280)", scaled(HULL, 2700), "xy(4100)", scaled(HULL, 3500), note="Kırmızı karina"); H = c.part("hull", "tekne bordası", WHITE); H.loft("hull", "xy(4090)", scaled(HULL, 3500), "xy(5300)", scaled(HULL, 3950), note="Beyaz borda")
    N = c.part("cabin", "kamara", GLASS); N.taper("cabin", (-2500,900,-720,720), 5290, (-2200,100,-560,560), 6300, "Koyu camlı kamara"); J = c.part("keel", "salma ve pervane", BLACK); J.py("keel", ccw([(-900,2500),(500,2500),(800,3300),(-1100,3300)]), -110, 110, note="Salma"); J.box("engine", -4350, -3900, -330, 330, 4500, 5750, note="Kıçtan takma motor")
    P = c.part("hull_stripe", "borda şeridi", NAVY); P.loft("hull_stripe", "xy(4550)", scaled(HULL, 3705), "xy(4800)", scaled(HULL, 3800), note="Lacivert borda şeridi")
    c.move("hoist", ["slings", "hull_low", "hull", "cabin", "keel", "hull_stripe"], "swing", (0, 0, 9400), (1, 0, 0), 2.5, .3)
    a = c.part("cab", "operatör kabini", YELLOW); a.box("cab", -4500, -3560, -4150, -3250, 1500, 3300, note="Operatör kabini"); g = c.part("cab_glass", "kabin camı", GLASS); g.box("cab_glass", -4560, -3700, -4210, -3400, 2250, 3100, note="Kabin camı"); q = c.part("beacon", "ikaz lambası", ORANGE); q.cyl("beacon", 170, 3290, 3620, 6, -4050, -3700, "Döner ikaz lambası"); c.move("beacon", ["beacon"], "pulse", (-4050, -3700, 3450), (0, 0, 1), .2, 1.6); return c

def stand():
    c = Prop("stand", "Sahil tribünü", BIG, "break")
    N = 6; Y0, Z0, DY, DZ = -3300, 1500, 950, 620
    prof = [(Y0,Z0-150)]+[q for i in range(N) for q in ((Y0+i*DY, Z0+i*DZ), (Y0+(i+1)*DY, Z0+i*DZ))]+[(Y0+N*DY,Z0+(N-1)*DZ-150), (Y0+DY,Z0-150)]
    f = c.part("frames", "çelik makaslar", STEEL2, steel=True)
    for x in (-7600, -2600, 2600, 7600):
        f.px("raker", ccw([(-3250,1000),(-3250,1360),(-2350,1360),(2350,4425),(2350,4050),(-2250,1000)]), x-110, x+110, note="Eğik makas" if x < -7000 else ""); [f.box("frame_post", x-100, x+100, y-100, y+100, 0, h, note="Dikme" if x < -7000 and y < -2000 else "") for y, h in ((-2900, 1100), (-300, 2400), (2200, 4100))]; barx(f, "frame_brace", (-300, 200), (2200, 3500), 150, x-60, x+60)
    for s, x0, x1, col in (("a", -7900, -2700, NAVY), ("b", -2550, 2550, WHITE), ("c", 2700, 7900, NAVY)):
        c.part("steps_"+s, "basamak plakası", CONC).px("steps", prof, x0, x1, note="Kademeli döşeme"); q = c.part("seats_"+s, "koltuklar", col)
        for i in range(N): y, z = Y0+i*DY+380, Z0+i*DZ-15; q.px("seat_row", [(y,z),(y,z+300),(y+300,z+660),(y+450,z+660),(y+450,z)], x0+200, x1-200, note="Koltuk sırası" if i == 0 else "")
    w = c.part("front_wall", "ön perde", RED); w.box("front_wall", -8000, 8000, -3560, -3380, 250, 2050, note="Kırmızı ön perde"); a = c.part("wall_art", "eğik bloklar", WHITE); [slash(a, "wall_block", x, 520, 1500, 1200, -3620, -3540, .5, "Eğik beyaz blok" if x < -6000 else "") for x in (-7300, -2700, 1900)]
    y = c.part("wall_yellow", "sarı bloklar", YELLOW); [slash(y, "wall_block", x, 520, 420, 1200, -3620, -3540, .5, "Sarı blok" if x < -4000 else "") for x in (-5300, -700, 3900)]
    m = c.part("masts", "yelken direkleri", STEEL, steel=True)
    for x in (-5200, 0, 5200): m.box("mast", x-130, x+130, 2650, 2910, 0, 11600, note="Çelik direk" if x < 0 else ""); barx(m, "mast_arm", (2780, 7000), (-2600, 9150), 200, x-80, x+80, "Taşıyıcı kol" if x < 0 else "")
    for s, x in (("a", -5200), ("b", 0), ("c", 5200)): r = c.part("canopy_"+s, "yelken çatı", WHITE if s != "b" else RED); r.taper("canopy", (x-2560,x+2560,-3700,3500), 9000, (x-2560,x+2560,-3700,3500), 9150, "Gergi çatı eteği"); r.taper("canopy_peak", (x-2500,x+2500,-3600,3400), 9140, (x-260,x+260,2300,3000), 10900, "Tepesi direğe toplanan yelken bezi")
    b = c.part("rails", "yan korkuluk", YELLOW, steel=True)
    for x in (-7960, 7880): b.px("side_rail", ccw([(-3250,2500),(-3250,2590),(2300,6200),(2300,6110)]), x, x+80, note="Yan korkuluk" if x < 0 else ""); [b.box("rail_post", x, x+80, yy, yy+80, zz-1000, zz) for yy, zz in ((-3240, 2560), (-500, 4340), (2200, 6100))]
    return c

def pier():
    c = Prop("pier", "Marina iskelesi", BIG, "break")
    for i in range(4): c.part("deck_%d" % i, "tik döşeme", WOOD if i % 2 else "#8E5C36").box("deck", -6900+i*1720, -5230+i*1720, -1400, 1400, 1500, 1740, note="Döşeme bölümü")
    b = c.part("girders", "çelik kirişler", STEEL2, steel=True); [b.box("girder", -6900, -60, y, y+220, 1180, 1510, note="Boyuna kiriş" if y < 0 else "") for y in (-1250, 1030)]
    p = c.part("piles", "beton kazıklar", CONC2)
    for x in (-6100, -3300, -500):
        for y in (-1500, 1500): p.cyl("pile", 230, 0, 2150, 8, x, y, "Suya inen kazık" if x < -6000 and y < 0 else "")
    k = c.part("caps", "kazık başlıkları", RED); [k.cone("pile_cap", 270, 2100, 170, 2400, 8, x, y, "Kırmızı başlık" if x < -6000 and y < 0 else "") for x in (-6100, -3300, -500) for y in (-1500, 1500)]
    t = c.part("fenders", "lastik usturmaça", BLACK); [coney(t, "fender", 430, -1700, 430, -1410, x, 1150, 8, "Usturmaça" if x < -4500 else "") for x in (-4700, -1900)]
    e = c.part("end_deck", "uç platform", WOOD); e.box("end_deck", 60, 6400, -2600, 2600, 1480, 1760, note="Geniş uç platform"); g = c.part("end_piles", "uç kazıklar", CONC2); [g.cyl("pile", 240, 0, 1500, 8, x, y) for x in (700, 5800) for y in (-2200, 2200)]
    h = c.part("office", "marina ofisi", WHITE); h.box("office", 2300, 5600, -900, 1900, 1750, 4500, note="Marina ofisi"); w = c.part("office_glass", "ofis camları", GLASS); w.box("office_window", 3300, 5350, -960, 1960, 2700, 4000, note="Boydan cam"); w.box("office_side", 2240, 5660, -300, 1300, 2700, 4000); w.box("office_door", 2450, 3150, -960, -850, 1760, 3950, note="Kapı")
    r = c.part("office_roof", "konsol çatı", NAVY); r.px("office_roof", ccw([(-1900,4900),(-1900,5120),(2300,4720),(2300,4480)]), 1950, 5950, note="Öne uzanan eğik çatı"); s = c.part("roof_edge", "çatı alnı", YELLOW); s.box("roof_edge", 1930, 5970, -1960, -1880, 4860, 5150, note="Sarı alın")
    q = c.part("rail", "korkuluk", STEEL, steel=True); rail(q, 200, 6300, 2480, 1750, 5, 1000, 80); n = c.part("mooring", "babalar", YELLOW); [n.cone("mooring_post", 150, 1740, 210, 2250, 6, x, -2200, "Halat babası" if x < 1000 else "") for x in (600, 2000, 5900)]
    l = c.part("lamp_post", "iskele feneri", STEEL2, steel=True); l.cyl("lamp_post", 90, 1740, 7200, 6, 900, 1900, "Fener direği"); a = c.part("lamp", "yeşil fener", "#27C46B"); a.cyl("lamp", 230, 7180, 7700, 6, 900, 1900, "Yeşil seyir feneri")
    c.move("lamp", ["lamp"], "pulse", (900, 1900, 7440), (0, 0, 1), .2, .8); c.move("pier_end", ["end_deck", "end_piles", "office", "office_glass", "office_roof", "roof_edge", "rail", "mooring", "lamp_post"], "hinge", (60, 0, 1500), (0, 1, 0), 24, 1, "event"); return c

def boat():
    c = Prop("boat", "Yarış yatı", BIG, "break")
    k = c.part("hull_low", "karina", RED); k.loft("hull_low", "xy(1500)", scaled(HULL, 3300), "xy(2100)", scaled(HULL, 4300), note="Kırmızı karina"); h = c.part("hull", "borda", NAVY); h.loft("hull", "xy(2090)", scaled(HULL, 4300), "xy(3200)", scaled(HULL, 4900), note="Lacivert borda"); s = c.part("hull_stripe", "borda şeridi", WHITE); s.loft("hull_stripe", "xy(2750)", scaled(HULL, 4690), "xy(2920)", scaled(HULL, 4780), note="Beyaz borda şeridi")
    d = c.part("deck", "güverte", CONC); d.pz("deck", scaled(HULL, 4780), 3150, 3270, note="Kaymaz güverte"); e = c.part("coach", "alçak kamara", WHITE); e.taper("coach", (-1100,2300,-700,700), 3260, (-800,1300,-520,520), 3800, "Alçak kamara"); g = c.part("ports", "kamara camı", GLASS); g.taper("port", (-700,1350,-712,712), 3400, (-560,1000,-610,610), 3640, "Koyu cam şerit"); g.box("cockpit", -4200, -1400, -760, 760, 3262, 3290, note="Açık havuz")
    w = c.part("wheels", "dümenler", STEEL, steel=True); [w.px("helm", ngon(420, 8, y, 3950), -3100, -3030, note="Dümen" if y < 0 else "") for y in (-560, 560)]; [w.box("helm_post", -3180, -3030, y-60, y+60, 3280, 3960) for y in (-560, 560)]
    m = c.part("mast", "karbon direk", BLACK, steel=True); m.cone("mast", 140, 3250, 80, 14600, 6, 500, 0, "Karbon direk"); m.box("spreader", 440, 540, -900, 900, 7300, 7380, note="Gurcata"); m.box("spreader", 440, 540, -650, 650, 10600, 10680)
    P = lambda z: -3900+(z-4300)*.42; a = c.part("sail", "ana yelken", WHITE); a.py("sail_low", ccw([(330,4300),(P(4300),4300),(P(6200),6200),(330,6200)]), -45, 45, note="Ana yelken"); a.py("sail_top", ccw([(330,8000),(P(8000),8000),(P(13400),13400),(330,14200)]), -45, 45)
    r = c.part("sail_band", "yelken bandı", RED); r.py("sail_band", ccw([(330,6190),(P(6190),6190),(P(8010),8010),(330,8010)]), -52, 52, note="Kırmızı yelken bandı"); n = c.part("sail_number", "yelken numarası", NAVY); number(n, "27", 1300, -900, 9600, -90, -40, "Yelken numarası"); b = c.part("boom", "bumba", BLACK, steel=True); b.box("boom", -4050, 480, -85, 85, 4090, 4310, note="Bumba")
    c.move("mainsail", ["sail", "sail_band", "sail_number", "boom"], "swing", (500, 0, 4200), (0, 0, 1), 9, .3)
    j = c.part("jib", "ön yelken", "#4A525E"); j.py("jib", ccw([(900,3700),(4750,3500),(700,12200)]), -40, 40, note="Koyu ön yelken"); z = c.part("jib_band", "ön yelken bandı", YELLOW); z.py("jib_band", ccw([(880,4500),(4290,4500),(3990,5100),(863,5100)]), -48, 48, note="Sarı bant")
    f = c.part("keel", "salma", BLACK); f.py("keel", ccw([(-500,500),(500,500),(800,1560),(-700,1560)]), -120, 120, note="Salma"); f.box("bulb", -900, 900, -230, 230, 260, 620, note="Salma ağırlığı")
    q = c.part("cradle", "çelik beşik", YELLOW, steel=True)
    for x in (-2500, 1900): q.box("cradle_beam", x-130, x+130, -1700, 1700, 0, 260, note="Beşik kirişi" if x < 0 else ""); [strut(q, "cradle_arm", (x, y*1500, 240), (x, y*980, 2180), 200, note="Beşik kolu" if x+y < -2500 else "") for y in (-1, 1)]
    [q.box("cradle_rail", -2500, 1900, y-90, y+90, 40, 240) for y in (-1300, 1300)]; return c

def rock():
    c = Prop("rock", "Deniz kayası", BIG, "break")
    D = (("a", -1800, 500, 6200, 5200, ROCK, 1, steps(9800, 3300, 6700)), ("b", 3100, 300, 4600, 4300, ROCK2, 2, steps(6200, 2700)), ("c", -5300, -200, 3300, 3000, ROCK2, 0, steps(3700, 1500)))
    b = c.part("strata", "açık katman", ROCK3); m = c.part("grass", "otlu tepe", GRASS); f = c.part("foam", "köpük", FOAM)
    for S, x, y, w, d, col, s, L in D:
        crag(c.part("stack_"+S, "kaya kütlesi", col), "stack", x, y, w, d, L, s, "Dalganın yonttuğu kaya")
        for i in range(1, len(L)-1, 2): z, k, a, e = L[i]; crag(b, "stratum", x, y, w, d, [(z-420,k*1.03,a,e),(z+20,k*1.022,a,e)], s, "Açık renk katman" if S == "a" else "")
        cap(m, "grass_cap", x, y, w, d, L, s, "Otlu tepe" if S == "a" else ""); crag(f, "foam_line", x, y-60, w*1.14, d*1.14, [(0,1,0,0),(190,.98,0,0)], s, "Köpük çizgisi" if S == "a" else "")
    r = c.part("boulders", "düşmüş bloklar", ROCK3); [crag(r, "boulder", x, y, q, q*.85, [(0,1,0,0),(q*.45,.86,0,40),(q*.62,.5,60,60)], i, "Düşmüş blok" if i == 0 else "") for i, (x, y, q) in enumerate(((-3300, -3000, 1900), (900, -3100, 2300), (4700, -2700, 1700)))]
    return c

def breakwater():
    c = Prop("breakwater", "Dalgakıran", BIG, "break")   # kıyıyı dalgadan koruyan küt beton bloklar
    ps = [c.part("blocks", "beton bloklar", CONC), c.part("blocks_b", "ıslak bloklar", CONC2), c.part("blocks_c", "koyu bloklar", CONC3)]
    def pod(p, x, y, z, s, ph, note=""):
        """Dört küt kollu beton blok: biri yukarı, üçü yere."""
        p.cone("arm_up", 620*s, z+1100*s, 400*s, z+2700*s, 6, x, y, note)
        for i in range(3): t = 2*math.pi*(i+ph)/3; C, S = math.cos(t), math.sin(t); p.loft("arm", f"xy({z:g})", ngon(470*s, 6, x+1500*s*C, y+1500*s*S), f"xy({z+1500*s:g})", ngon(600*s, 6, x+130*s*C, y+130*s*S))
    for i, (x, y, z, s, ph) in enumerate(((-3900, 300, 0, 1, .1), (-1300, -500, 0, 1.05, .6), (1500, 200, 0, 1, .2), (4000, -300, 0, .92, .75), (-2600, 500, 1500, .95, .4), (200, 300, 1650, 1, .05), (2800, 300, 1400, .9, .5))): pod(ps[i % 3], x, y, z, s, ph, "Dört kollu blok" if i < 3 else "")
    r = c.part("fill", "dolgu kayaları", ROCK2); [crag(r, "fill_rock", x, y, w, w*.8, [(0,1,0,0),(h*.7,.87,0,40),(h,.5,60,60)], i, "Dolgu kayası" if i == 0 else "") for i, (x, y, w, h) in enumerate(((-2300, 1600, 3300, 1300), (2000, 1800, 3500, 1500)))]
    e = c.part("swell", "yükselen su", SEA); e.px("swell", ccw([(-3300,0),(-1300,0),(-1300,190),(-2700,190)]), -5300, 5300, note="Bloklara yürüyen dalga")
    f = c.part("splash", "dalga köpüğü", FOAM); Q = lambda h, k: ccw([(-1950+a*k, 170+b*k) for a, b in ((-600,0),(450,0),(350,h),(-50,h*1.25),(-420,h*.45))]); [(f.loft("crest", f"yz({x})", Q(h, .3), f"yz({x+w*.45:g})", Q(h, 1), note="Kırılan dalga tepesi" if x < -4000 else ""), f.loft("crest", f"yz({x+w*.45:g})", Q(h, 1), f"yz({x+w})", Q(h, .25))) for x, w, h in ((-5000, 2000, 500), (-3500, 3000, 1000), (-300, 2200, 620), (2000, 3000, 900))]; c.move("wave_splash", ["splash"], "pulse", (0, -1900, 250), (0, 0, 1), .16, .6)
    p = c.part("marker", "mendirek direği", RED, steel=True); p.cyl("marker_post", 150, 3300, 6900, 8, 200, 300, "Kırmızı mendirek direği"); w = c.part("marker_band", "beyaz bant", WHITE); w.cyl("marker_band", 172, 4900, 5600, 8, 200, 300, "Beyaz bant"); l = c.part("marker_lamp", "kırmızı fener", "#FF3B2A"); l.cyl("marker_lamp", 230, 6880, 7350, 6, 200, 300, "Mendirek feneri"); c.move("marker_lamp", ["marker_lamp"], "pulse", (200, 300, 7110), (0, 0, 1), .2, .9); return c

def guard():
    c = Prop("guard", "Kurtarma kulesi", MEDIUM, "topple"); H = 3000
    f = c.part("footing", "beton ayaklar", CONC2); [f.box("footing", x-420, x+420, y-420, y+420, 0, 260, note="Beton ayak" if x+y < -3000 else "") for x in (-1900, 1900) for y in (-1700, 1700)]
    l = c.part("legs", "galvaniz ayaklar", STEEL, steel=True); [strut(l, "leg", (x*1900, y*1700, 240), (x*1450, y*1250, H), 240, note="Kule ayağı" if x+y < -1 else "") for x in (-1, 1) for y in (-1, 1)]
    b = c.part("braces", "çapraz bağlar", STEEL2, steel=True); [strut(b, "brace", (x*1750, y*(1540+x*50), 550), (-x*1480, y*(1310+x*50), 2750), 130, 90, "Çapraz bağ" if x+y < -1 else "") for y in (-1, 1) for x in (-1, 1)]
    d = c.part("deck", "sahanlık", WOOD2); d.box("deck", -2500, 2500, -2700, 1900, H-20, H+200, note="Gözetleme sahanlığı"); w = c.part("cabin", "kulübe", RED); w.box("cabin", -1700, 1700, -1000, 1600, H+190, H+1500, note="Kırmızı alt gövde"); w.box("cabin_back", -1700, 1700, 1300, 1600, H+1490, H+2700); u = c.part("corner_frame", "beyaz direkler", WHITE); [u.box("corner_post", *sorted((s*1500, s*1700)), -1000, -800, H+1490, H+2700, note="Köşe direği" if s < 0 else "") for s in (-1, 1)]; u.box("cabin_band", -1740, 1740, -1040, 1640, H+800, H+1080, note="Beyaz kuşak")
    g = c.part("glass", "geniş camlar", GLASS); g.box("cabin_glass", -1640, 1640, -940, 1310, H+1490, H+2690, note="Çepeçevre cam"); r = c.part("roof", "eğik çatı", NAVY); r.px("roof", ccw([(-1900,H+2900),(-1900,H+3130),(2100,H+2860),(2100,H+2650)]), -2200, 2200, note="Öne kalkan çatı")
    n = c.part("rails", "korkuluk", YELLOW, steel=True); rail(n, -2480, 2480, -2640, H+190, 5, 1050, 80, "Sarı korkuluk"); raily(n, -2600, -1100, -2430, H+190, 2, 1050, 80); raily(n, -2600, -1100, 2430, H+190, 2, 1050, 80)
    t = c.part("stairs", "çelik merdiven", STEEL2, steel=True); [t.px("stringer", ccw([(1850,H+180),(1850,H-120),(4700,0),(5000,0)]), x, x+110, note="Merdiven kirişi" if x < 0 else "") for x in (-700, 590)]; [t.box("tread", -650, 650, 4600-i*560, 4900-i*560, 180+i*590, 240+i*590, note="Basamak" if i == 0 else "") for i in range(5)]
    m = c.part("pole", "bayrak direği", STEEL, steel=True); m.cyl("pole", 70, H+2700, 9400, 6, 1500, 1200, "Bayrak direği"); y = c.part("flag", "bayrağın üstü", RED); y.box("flag", 1560, 3500, 1170, 1230, 8650, 9250, note="Kırmızı yarı"); z = c.part("flag_low", "bayrağın altı", YELLOW); z.box("flag_low", 1560, 3500, 1165, 1235, 8060, 8660, note="Sarı yarı"); c.move("flag_wave", ["flag", "flag_low"], "swing", (1500, 1200, 8650), (0, 0, 1), 20, .9)
    a = c.part("lights", "projektör", LAMP); a.box("searchlight", -1500, -900, -2050, -1750, H+3110, H+3560, note="Arama projektörü"); q = c.part("board", "kurtarma tahtası", ORANGE); q.px("rescue_board", ccw([(-820,600),(-560,600),(-430,1200),(-430,2700),(-690,3000),(-950,2700),(-950,1200)]), 1980, 2070, note="Ayağa asılı kurtarma tahtası"); return c

def palm():
    c = Prop("palm", "Palmiye", SMALL, "topple")
    t = c.part("trunk", "kıvrık gövde", WOOD2); pts = [(-900, 0, 420), (-560, 2500, 310), (-120, 5000, 270), (500, 7600, 230)]
    for (x0, z0, r0), (x1, z1, r1) in zip(pts, pts[1:]): t.loft("trunk", f"xy({z0})", ngon(r0, 5, x0, 0), f"xy({z1})", ngon(r1*1.12, 5, x1, 0), note="Kıvrılan gövde" if z0 == 0 else "")
    X, Z = 500, 7550; ps = [c.part("fronds", "koyu yapraklar", LEAF), c.part("fronds_b", "açık yapraklar", LEAF2)]
    for i in range(8):
        a = 2*math.pi*(i+.25)/8; C, S = math.cos(a), math.sin(a); u = [(.4*C, .4*S), (-S, C), (-.4*C, -.4*S), (S, -C)]; k = i % 2
        q = lambda r, w: scaled(u, w, X+r*C, r*S); mz, tz, mr, tr = ((8700, 6700, 1700, 3700) if k else (8250, 5500, 1600, 3150))
        ps[k].loft("frond", f"xy({Z-100})", q(230, 120), f"xy({mz})", q(mr, 640), note="Yaprağın yükselen kısmı" if i < 2 else ""); ps[k].loft("frond_tip", f"xy({tz})", q(tr, 40), f"xy({mz})", q(mr, 640), note="Aşağı sarkan uç" if i < 2 else "")
    b = c.part("boots", "yaprak dipleri", WOOD); b.cone("boots", 260, 7000, 430, 7650, 6, X-40, 0, "Kuru yaprak dipleri"); c.move("crown", ["fronds", "fronds_b", "boots"], "swing", (X, 0, 7400), (0, 1, 0), 4, .4)
    r = c.part("planter", "taş çevre", ROCK3); crag(r, "planter", -850, 0, 2700, 2500, [(0,1,0,0),(320,.93,0,0)], 2, "Dipteki kesme taş"); return c

def dune():
    c = Prop("dune", "Otlu kumul", SMALL, "solid")
    s = c.part("sand", "kumul", SAND); crag(s, "sand", 0, 200, 6800, 3400, [(0,1,0,0),(520,.72,150,60),(820,.34,300,100)], 1, "Rüzgârın yığdığı kum"); d = c.part("sand_dark", "alçak kum", SAND2); crag(d, "sand_low", -1700, -900, 3700, 2000, [(0,1,0,0),(300,.62,100,40)], 0, "Öndeki alçak yığın")
    g = c.part("tufts", "kıyı otu", GRASS); h = c.part("tufts_dark", "koyu ot", LEAF)
    for i, (x, y, z, k) in enumerate(((-700, 100, 560, 1), (700, 300, 700, 1.15), (1700, 100, 420, .9), (-2100, -800, 180, .85))):
        for j in range(4): a = 2*math.pi*(j+.15*i)/4; C, S = math.cos(a), math.sin(a); (g if j % 2 else h).loft("blade", f"xy({z-150:g})", box2(x+125*C-80, x+125*C+80, y+125*S-60, y+125*S+60), f"xy({z+950*k:g})", box2(x+480*k*C-18, x+480*k*C+18, y+480*k*S-12, y+480*k*S+12), note="Kıyı otu" if i == 0 and j < 2 else "")
    r = c.part("stones", "taşlar", ROCK); crag(r, "stone", 2300, -900, 1100, 900, [(0,1,0,0),(380,.84,0,0),(540,.45,40,40)], 2, "Köşeli taş"); crag(r, "stone", 1300, -1200, 640, 560, [(0,1,0,0),(250,.8,0,0),(340,.4,0,0)], 1); return c

def buoy():
    c = Prop("buoy", "Seyir şamandırası", SMALL, "topple")
    w = c.part("ripple", "su halkası", SEA); w.cyl("ripple", 1750, 0, 90, 8, note="Su halkası"); f = c.part("float", "çelik yüzer gövde", RED); f.cone("float_low", 900, 80, 1150, 420, 8, note="Çelik gövde"); f.cyl("float_mid", 1150, 415, 800, 8); k = c.part("bumper", "lastik kuşak", BLACK); k.cyl("bumper", 1200, 480, 700, 8, note="Lastik kuşak")
    t = c.part("tower", "kafes kule", STEEL2, steel=True); [strut(t, "tower_leg", (x*620, y*620, 780), (x*260, y*260, 3000), 120, note="Kafes ayağı" if x+y < -1 else "") for x in (-1, 1) for y in (-1, 1)]; t.box("tower_ring", -480, 480, -480, 480, 1880, 1980, note="Ara platform"); t.box("tower_head", -340, 340, -340, 340, 2980, 3120)
    p = c.part("panels", "işaret levhaları", WHITE); p.py("day_mark", [(-360,2060),(360,2060),(290,2900),(-290,2900)], -560, -490, note="Beyaz işaret levhası"); p.py("day_mark", [(-360,2060),(360,2060),(290,2900),(-290,2900)], 490, 560); s = c.part("stripe", "kırmızı şerit", RED); [slash(s, "mark_slash", -230, 2230, 220, 480, y, y+50, .5) for y in (-590, 540)]
    l = c.part("lamp", "sarı fener", YELLOW); l.cyl("lamp", 200, 3110, 3600, 6, note="Çakar fener"); c.move("bob", ["float", "bumper", "tower", "panels", "stripe", "lamp"], "swing", (0, 0, 200), (1, 0, 0), 9, .5); return c

def fueldock():
    c = Prop("fueldock", "Marina yakıt istasyonu", MEDIUM, "burst")
    b = c.part("pad", "beton zemin", CONC2); b.box("pad", -4600, 4600, -2600, 2600, 0, 260, note="Beton zemin"); e = c.part("pad_edge", "ikaz kenarı", YELLOW); [e.box("pad_edge", x, x+1100, -2660, -2560, 60, 250, note="Sarı ikaz bloğu" if x < -4000 else "") for x in (-4500, -2300, -100, 2100)]
    s = c.part("saddles", "tank ayakları", STEEL2, steel=True); [s.px("saddle", [(-150,250),(2150,250),(1900,1500),(100,1500)], x-130, x+130, note="Tank ayağı" if x < 0 else "") for x in (-3000, 200)]
    t = c.part("tank", "yakıt tankı", WHITE); barrel(t, "tank", 1200, -4000, 1200, 1000, 2250, 10, "Yatay yakıt tankı"); [t.loft("tank_end", f"yz({a})", ngon(q, 10, 1000, 2250), f"yz({d})", ngon(r, 10, 1000, 2250)) for a, q, d, r in ((-4350, 760, -3990, 1200), (1190, 1200, 1550, 760))]
    r = c.part("tank_bands", "kırmızı kuşaklar", RED); [barrel(r, "tank_band", 1235, x, x+520, 1000, 2250, 10, "Kırmızı kuşak" if x < -2000 else "") for x in (-3500, 200)]; v = c.part("valves", "vana ve boru", STEEL, steel=True); v.cyl("manhole", 330, 3380, 3700, 8, -1400, 1000, "Dolum kapağı"); v.box("tank_pipe", 1500, 3000, 920, 1080, 1100, 1260, note="Boru hattı"); v.box("vent_pipe", -2700, -2580, 940, 1060, 3350, 4500, note="Havalandırma")
    d = c.part("warning", "ikaz üçgeni", YELLOW); d.py("warning_plate", [(-1950,1750),(-850,1750),(-1400,2700)], -330, -250, note="Yanıcı madde ikazı"); m = c.part("warning_mark", "ikaz işareti", BLACK); m.py("mark", [(-1470,1880),(-1330,1880),(-1350,2380),(-1450,2380)], -360, -310, note="Dikey işaret"); v.box("warning_post", -1470, -1330, -250, -130, 250, 2200, note="Levha ayağı")
    p = c.part("pumps", "yakıt pompaları", RED); g = c.part("pump_faces", "pompa ekranları", BLACK); n = c.part("nozzles", "tabanca yuvası ve hortum", STEEL2)
    for x in (2300, 3500): p.box("pump", x-360, x+360, -1200, -500, 250, 2000, note="Yakıt pompası" if x < 3000 else ""); g.box("pump_face", x-270, x+270, -1250, -1180, 1300, 1800, note="Ekran" if x < 3000 else ""); n.px("hose", ccw([(-1330,1500),(-1230,1500),(-1230,560),(-1500,480),(-1560,560),(-1330,640)]), x+370, x+440, note="Hortum" if x < 3000 else "")
    q = c.part("canopy", "sundurma", NAVY); q.px("canopy", ccw([(-2500,3900),(-2500,4170),(700,3920),(700,3690)]), 1700, 4400, note="Eğik sundurma"); v.box("canopy_post", 2850, 3000, -60, 90, 250, 3830, note="Sundurma direği"); a = c.part("canopy_edge", "sundurma alnı", YELLOW); a.box("canopy_edge", 1680, 4420, -2560, -2480, 3860, 4220, note="Sarı alın")
    l = c.part("beacon", "ikaz lambası", "#FF3B2A"); l.cyl("beacon", 170, 4040, 4420, 6, 3000, -900, "Kırmızı ikaz lambası"); c.move("beacon", ["beacon"], "pulse", (3000, -900, 4230), (0, 0, 1), .2, 1.4); return c

def rib():
    c = Prop("rib", "Kurtarma botu", MEDIUM, "break")
    t = c.part("trailer", "römork", STEEL, steel=True); [t.box("trailer_rail", -2900, 2300, y-80, y+80, 620, 790, note="Römork kirişi" if y < 0 else "") for y in (-720, 720)]; [t.box("trailer_cross", x-80, x+80, -900, 900, 600, 770, note="Enine kiriş" if x < -2000 else "") for x in (-2500, -200, 1900)]; t.box("drawbar", 2200, 4100, -80, 80, 610, 760, note="Çeki kolu"); t.box("jockey_leg", 3500, 3620, -60, 60, 0, 700, note="Destek ayağı")
    w = c.part("tyres", "römork lastikleri", BLACK); h = c.part("hubs", "jantlar", WHITE)
    for y in (-1080, 1080): coney(w, "tyre", 430, y-130, 430, y+130, -700, 430, 10, "Lastik" if y < 0 else ""); coney(h, "hub", 220, y-150, 220, y+150, -700, 430, 6, "Jant" if y < 0 else "")
    k = c.part("hull", "sert karina", WHITE); q = [(-1, -.2), (.45, -.2), (1, 0), (.45, .2), (-1, .2)]; k.loft("hull", "xy(850)", scaled(q, 2100), "xy(1500)", scaled(q, 2900), note="Sert karina")
    a = c.part("tubes", "şişme borda", ORANGE)
    for y in (-900, 900): barrel(a, "side_tube", 340, -3200, 1500, y, 1640, 8, "Şişme borda" if y < 0 else "")
    for s in (-1, 1): a.loft("bow_tube", "yz(1490)", ngon(340, 8, s*900, 1640), "yz(3200)", ngon(250, 8, s*190, 1800), note="Kavuşan burun" if s < 0 else "")
    b = c.part("tube_bands", "koyu bantlar", BLACK); [barrel(b, "tube_band", 362, x, x+260, y, 1640, 8, "Koyu bant" if x+y < -3000 else "") for x in (-2700, -900, 900) for y in (-900, 900)]
    d = c.part("deck", "güverte", STEEL2); d.box("deck", -3000, 1700, -700, 700, 1480, 1600, note="Güverte"); o = c.part("console", "dümen konsolu", NAVY); o.px("console", [(-420,1590),(420,1590),(420,2500),(-420,2500)], -500, 150, note="Dümen konsolu"); o.box("seat", -1700, -900, -330, 330, 1590, 2150, note="Oturak"); g = c.part("shield", "rüzgâr camı", GLASS); g.py("shield", ccw([(-60,2490),(60,2490),(-220,3000),(-300,3000)]), -400, 400, note="Rüzgâr camı")
    e = c.part("engine", "motor", BLACK); e.taper("engine_cowl", (-3850,-3150,-330,330), 2050, (-3750,-3250,-260,260), 2750, "Motor kaputu"); e.box("engine_leg", -3700, -3400, -120, 120, 1150, 2060, note="Motor ayağı"); r = c.part("engine_band", "motor şeridi", RED); r.taper("engine_band", (-3840,-3160,-326,326), 2200, (-3815,-3185,-310,310), 2350, "Kırmızı motor şeridi")
    m = c.part("arch", "radar kemeri", STEEL, steel=True); m.px("arch", [(-800,1590),(-650,3300),(650,3300),(800,1590),(690,1590),(560,3190),(-560,3190),(-690,1590)], -2500, -2380, note="Radar kemeri"); m.box("radar", -2600, -2280, -260, 260, 3290, 3480, note="Radar"); l = c.part("beacon", "mavi ikaz ışığı", "#2E8BFF"); l.box("beacon", -2540, -2340, 330, 610, 3290, 3500, note="Mavi ikaz ışığı"); l.box("beacon", -2540, -2340, -610, -330, 3290, 3500); c.move("beacon", ["beacon"], "pulse", (-2440, 0, 3390), (0, 0, 1), .15, 2); return c

def floodmast():
    c = Prop("floodmast", "Kıyı aydınlatma direği", MEDIUM, "topple")
    b = c.part("footing", "beton kaide", CONC); b.taper("footing", (-900,900,-900,900), 0, (-700,700,-700,700), 700, "Beton kaide"); s = c.part("stripes", "ikaz bantları", RED); s.taper("footing_band", (-840,840,-840,840), 260, (-772,772,-772,772), 480, "Kırmızı bant")
    p = c.part("pole", "çelik direk", STEEL, steel=True); p.cone("pole", 300, 690, 240, 5200, 8, note="Çelik direk"); p.cone("pole", 230, 5190, 160, 13400, 8); p.cyl("flange", 380, 5100, 5260, 8, note="Flanş"); s.cyl("pole_band", 305, 2000, 2700, 8, note="Kırmızı direk bandı")
    d = c.part("head", "projektör taşıyıcısı", STEEL2, steel=True); [d.box("lamp_bar", -2200, 2200, -330, -190, z, z+150, note="Taşıyıcı çubuk" if z < 12500 else "") for z in (12100, 13350)]; [d.box("lamp_upright", x-70, x+70, -340, -180, 12100, 13500) for x in (-1500, 0, 1500)]; d.box("head_deck", -1300, 1300, -200, 900, 11650, 11770, note="Bakım sahanlığı")
    y = c.part("head_rail", "sahanlık korkuluğu", YELLOW, steel=True); rail(y, -1300, 1300, 850, 11760, 3, 950, 70)
    h = c.part("housings", "projektör kasaları", BLACK); l = c.part("lamps", "projektörler", LAMP)
    for z in (12180, 13430):
        for x in (-1750, 0, 1750): h.px("housing", ccw([(-330,z+140),(-330,z+760),(-800,z+640),(-800,z-40)]), x-620, x+620, note="Projektör kasası" if x < 0 and z < 13000 else ""); l.px("lamp_face", ccw([(-795,z+10),(-795,z+590),(-850,z+590),(-850,z+10)]), x-540, x+540, note="Lamba yüzü" if x < 0 and z < 13000 else "")
    c.move("lamps", ["lamps"], "pulse", (0, -820, 13100), (0, 1, 0), .04, .5)
    q = c.part("ladder", "merdiven", STEEL2, steel=True); [q.box("ladder_side", x-35, x+35, 330, 420, 900, 11700, note="Merdiven" if x < 0 else "") for x in (-240, 240)]; [q.box("rung", -240, 240, 345, 405, z, z+55) for z in range(1500, 11500, 1100)]; [q.box("ladder_tie", -50, 50, 150, 350, z, z+80) for z in (3000, 7000, 10500)]
    e = c.part("control", "pano", NAVY); e.box("control_box", -330, 330, -640, -290, 1100, 1900, note="Elektrik panosu"); return c

def marshal():
    c = Prop("marshal", "Gözetmen noktası", MEDIUM, "break")
    b = c.part("base_blocks", "beton bloklar", CONC2); [b.taper("base_block", (x-620,x+620,-1300,1300), 0, (x-520,x+520,-1200,1200), 900, "Beton blok" if x < 0 else "") for x in (-1500, 1500)]; d = c.part("deck", "sahanlık", STEEL2, steel=True); d.box("deck", -2300, 2300, -1700, 1700, 890, 1050, note="Çelik sahanlık")
    w = c.part("walls", "arka ve yan duvarlar", ORANGE); w.box("back_wall", -1900, 1900, 1350, 1500, 1040, 3600, note="Arka duvar"); [w.px("side_wall", [(-300,1040),(1360,1040),(1360,3600),(300,3600),(-300,2300)], x, x+140, note="Yan duvar" if x < 0 else "") for x in (-1900, 1760)]
    f = c.part("front", "ön panel", WHITE); f.box("front_panel", -1900, 1900, -1450, -1330, 1040, 2150, note="Ön panel"); a = c.part("front_art", "eğik bloklar", ORANGE); [slash(a, "front_slash", x, 1150, 420, 880, -1490, -1430, .5, "Eğik blok" if x < -1000 else "") for x in (-1800, -1150, 1150)]; n = c.part("number", "nokta numarası", BLACK); number(n, "12", 640, 430, 1600, -1500, -1440, "Nokta numarası")
    p = c.part("posts", "çatı direkleri", STEEL2, steel=True); [p.box("roof_post", x-60, x+60, -1430, -1310, 1040, 3850, note="Çatı direği" if x < 0 else "") for x in (-1830, 1830)]; r = c.part("roof", "çatı", NAVY); r.px("roof", ccw([(-1900,3850),(-1900,4040),(1800,3750),(1800,3560)]), -2350, 2350, note="Eğik çatı")
    s = c.part("panel", "ışıklı pano", BLACK); s.box("light_board", 700, 1900, -1880, -1700, 2500, 3700, note="Işıklı pano"); s.box("board_arm", 1200, 1400, -1720, -1380, 3000, 3150); l = c.part("signal", "yeşil ışık", "#27C46B"); l.box("signal", 800, 1800, -1930, -1870, 2600, 3600, note="Yeşil ışık yüzü"); c.move("signal", ["signal"], "pulse", (1300, -1900, 3100), (0, 1, 0), .05, 1.6)
    e = c.part("extinguishers", "yangın tüpleri", RED); [e.cyl("extinguisher", 150, 1040, 1850, 6, x, -1050, "Yangın tüpü" if x < -1100 else "") for x in (-1500, -1080)]; k = c.part("chair", "masa ve telsiz", WOOD); k.box("desk", -300, 1500, 500, 1340, 1850, 1960, note="Masa"); k.box("desk_leg", -250, -130, 560, 1300, 1040, 1860); k.box("desk_leg", 1350, 1470, 560, 1300, 1040, 1860)
    m = c.part("flag_pole", "bayrak direği", STEEL, steel=True); m.box("flag_pole", -2260, -2160, -1480, -1380, 1040, 5900, note="Bayrak direği"); y = c.part("flag", "sarı bayrak", YELLOW); y.box("flag", -2170, -700, -1460, -1400, 4900, 5850, note="Sarı bayrak"); c.move("flag_wave", ["flag"], "swing", (-2210, -1430, 5400), (0, 0, 1), 24, 1); return c

def seawall():
    c = Prop("seawall", "Kıyı duvarı", SMALL, "break")
    for i, x in enumerate((-3000, -990, 1020)): c.part("block_%d" % i, "beton blok", CONC if i % 2 == 0 else "#B2B7BA").px("block", [(-560,0),(560,0),(560,260),(230,620),(160,1150),(-160,1150),(-230,620),(-560,260)], x, x+1980, note="Beton bariyer")
    k = c.part("core", "bağlantı demiri", BLACK); k.box("core", -2850, 2850, -110, 110, 120, 1030, note="Derzde görünen bağlantı"); r = c.part("red_marks", "kırmızı bloklar", RED); w = c.part("white_marks", "beyaz bloklar", WHITE)
    for i in range(6): (w if i % 2 else r).px("top_block", [(-178,860),(178,860),(172,1190),(-172,1190)], -2990+i*1000, -2010+i*1000, note="Boyalı üst blok" if i < 2 else "")
    f = c.part("fence", "çelik korkuluk", STEEL2, steel=True); [f.box("fence_post", x-50, x+50, -50, 50, 1150, 2050, note="Korkuluk dikmesi" if x < -2000 else "") for x in (-2700, 0, 2700)]; [f.box("fence_rail", -2850, 2850, -40, 40, z, z+80, note="Yatay boru" if z < 1700 else "") for z in (1560, 1980)]
    l = c.part("reflectors", "reflektörler", ORANGE); [l.box("reflector", x-110, x+110, -330, -200, 640, 740, note="Reflektör" if x < -1000 else "") for x in (-1500, 1500)]; return c

def tyrewall():
    c = Prop("tyrewall", "Lastik bariyer", MEDIUM, "break")
    ps = [c.part("tyres_red", "kırmızı lastikler", RED), c.part("tyres_white", "beyaz lastikler", WHITE), c.part("tyres_black", "siyah lastikler", BLACK)]
    for i in range(5):
        for j in range(4): ps[(0 if i % 2 == 0 else 1) if j == 2 else 2].cyl("tyre_stack", 545 if j % 2 else 530, j*330, j*330+295, 10, -2240+i*1120, 0, "Üst üste lastikler" if i < 2 else "")
    k = c.part("rods", "lastik içleri", CONC3); k.box("inner_rod", -2500, 2500, -150, 150, 60, 1180, note="Lastikleri bağlayan dolgu"); [k.cyl("tyre_hole", 300, 1250, 1310, 8, -2240+i*1120, 0, "Lastik içi" if i == 0 else "") for i in range(5)]; b = c.part("belt", "koruma bandı", NAVY); b.box("belt", -2750, 2750, -640, -520, 330, 900, note="Ön koruma bandı"); a = c.part("belt_art", "sarı oklar", YELLOW); chevrons(a, -2300, 420, 4, 1150, 390, 300, -690, -630, "Sarı ok"); return c

def banner():
    c = Prop("banner", "Yelken bayrak", SMALL, "topple")
    b = c.part("weight", "beton ağırlık", CONC2); b.taper("weight", (-520,520,-520,520), 0, (-400,400,-400,400), 330, "Beton ağırlık"); p = c.part("pole", "karbon direk", BLACK, steel=True); p.cyl("pole", 65, 320, 5600, 6, 0, 0, "Karbon direk")
    f = c.part("sail", "bayrak bezi", RED); f.py("sail", ccw([(50,1300),(1150,1550),(1150,4500),(900,5200),(500,5550),(50,5650)]), -28, 28, note="Yelken biçimli bez"); w = c.part("sail_band", "beyaz bölüm", WHITE); w.py("sail_band", ccw([(52,2300),(1148,2900),(1148,3700),(52,3100)]), -36, 36, note="Eğik beyaz bant"); n = c.part("sail_mark", "lacivert bant", NAVY); n.py("sail_mark", ccw([(52,3250),(1148,3850),(1148,4150),(52,3550)]), -36, 36, note="Eğik lacivert bant"); y = c.part("tip", "sarı uç", YELLOW); y.box("tip", -90, 90, -90, 90, 5580, 5760, note="Sarı uç")
    c.move("sail_wave", ["sail", "sail_band", "sail_mark"], "swing", (0, 0, 3500), (0, 0, 1), 26, .8); return c

ALL = [lighthouse, steelarch, marinacrane, stand, pier, boat, rock, breakwater, guard, palm, dune, buoy, fueldock, rib, floodmast, marshal, seawall, tyrewall, banner]
PLACES = {"steelarch": (0, -14000), "lighthouse": (-25000, -15000), "stand": (26000, -16000), "marinacrane": (-17000, -30000), "rock": (-45000, -18000), "boat": (15000, -29000), "pier": (30000, -30000), "breakwater": (-30000, -32000),
          "guard": (-9500, -41000), "fueldock": (11000, -40500), "floodmast": (-17000, -41000), "rib": (21500, -40500), "marshal": (28500, -41000), "palm": (-26000, -43000),
          "dune": (-21000, -50000), "buoy": (-14000, -50000), "seawall": (13500, -50000), "tyrewall": (21000, -50000), "banner": (-9500, -50000)}
if __name__ == "__main__": main(ALL, "Sahil çevresi", PLACES)
