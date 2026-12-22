"""Sahil / Ada çevresi: 1 simge, 1 yol üstü kemer, 3 büyük, 4 orta, 5 küçük model. mm; yola bakan yüz -Y, taban z = 0."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
CORAL, SEA, SAND, SKY, SUN, WHITE = "#FF7F6B", "#1FB5C9", "#F6DFA6", "#8FE3FF", "#FFE05C", "#FFF8EC"
WOOD, DARKWOOD, STRAW, THATCH, ROCK, ROCK2 = "#C98B57", "#8A5636", "#E2B457", "#C98F3C", "#9A8478", "#B9A08C"
LEAF, LEAF2, PINK, GLOW, DARK, STEEL, CONC = "#3FAE62", "#7CCB5A", "#FFB3A6", "#FFB347", "#3A3F4A", "#C9D1D6", "#C9C3B8"

def scaled(unit, r, cx=0, cy=0):
    """Birim şekil 3, yarıçap 2 basamak: ölçekli iki kesit tam paralel kalır, yüzler bükülmez."""
    r, cx, cy = round(r, 2), round(cx, 2), round(cy, 2); return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in unit]
def rough(radii, sx=1, sy=1, ph=0.0):
    n = len(radii); return [(sx*k*math.cos(2*math.pi*(i+ph)/n), sy*k*math.sin(2*math.pi*(i+ph)/n)) for i, k in enumerate(radii)]
STONE = rough((1, .82, 1.08, .86, 1.04, .9)); BIGROCK = rough((1, .86, 1.06, .9, 1.02, .84, 1.05, .93))
def stone(p, r, z0, z1, k, cx=0, cy=0, u=STONE, note=""): p.loft("stone", f"xy({z0:g})", scaled(u, r, cx, cy), f"xy({z1:g})", scaled(u, r*k, cx, cy), note=note)
def strut(p, n, a, b, w, d=None, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def mound(c, r, h, k=8, sx=1, sy=1, name="sand", col=SAND, note="dipteki kum"):
    u = [(sx*math.cos(2*math.pi*(i+.5)/k), sy*math.sin(2*math.pi*(i+.5)/k)) for i in range(k)]
    c.part(name, note, col).loft(name, "xy(0)", scaled(u, r), f"xy({h:g})", scaled(u, r*.7), note=note)
def ring(p, n, r0, r1, z0, z1, k=8, cx=0, cy=0, note=""):
    """Yatay halka: k adet yamuk parça."""
    A, B = ngon(r0, k, cx, cy), ngon(r1, k, cx, cy)
    for i in range(k): j = (i+1) % k; p.pz(n, [A[i], B[i], B[j], A[j]], z0, z1, note=note if i == 0 else "")
def halves(p, n, r0, r1, k, cx, cz, y0, y1, note=""):
    """Dik halka (ekseni Y): iki yarım, tek parça halinde birleşir."""
    f = lambda R, i: (cx+R*math.cos(2*math.pi*i/k), cz+R*math.sin(2*math.pi*i/k))
    for h in (0, k//2): p.py(n, [f(r1, i) for i in range(h, h+k//2+1)] + [f(r0, i) for i in range(h+k//2, h-1, -1)], y0, y1, note=note if h == 0 else "")
def board(x, z0, z1, w):
    L = z1-z0; f = ((.4, 0), (.85, .16), (1, .42), (.95, .68), (.6, .89), (0, 1))
    return [(x+w*a, z0+L*b) for a, b in f] + [(x-w*a, z0+L*b) for a, b in f[-2::-1]]

def lighthouse():
    c = Prop("lighthouse", "Deniz feneri", HERO)   # simge: ışık sürekli döner
    r = c.part("rocks", "kayalık ada", ROCK); stone(r, 5300, 0, 1300, .8, 0, 0, BIGROCK, "Fenerin oturduğu kayalık"); stone(r, 3900, 1250, 2100, .85, -200, 100, BIGROCK)
    for x, y, q, h in ((-4300, -2600, 1200, 1500), (4300, -2700, 1100, 1000), (1200, -4600, 900, 1100), (-4700, 1500, 1000, 2100)): stone(r, q, 0, h, .55, x, y)
    f = c.part("foam", "kayaya vuran köpük", WHITE); f.loft("foam", "xy(0)", scaled(BIGROCK, 5800), "xy(260)", scaled(BIGROCK, 5600), note="Köpük")
    g = c.part("grass", "çim örtü", LEAF2); stone(g, 3300, 2080, 2300, .92, -200, 100, BIGROCK, "Yeşil düzlük")
    w = c.part("tower", "beyaz kule", WHITE); s = c.part("stripes", "mercan kuşaklar", CORAL)
    Z = (2200, 4700, 7200, 9700, 12200, 14700); R = lambda z: 2100-(z-2200)*.075
    for i, (a, b) in enumerate(zip(Z, Z[1:])): (s if i % 2 else w).cone("band", R(a), a, R(b), b, 10, note="Gövde kuşağı" if i < 2 else "")
    w.cone("plinth", 2450, 2150, 2350, 2700, 10, note="Kaide")
    k = c.part("gallery", "balkon", DARK); k.cone("corbel", 1150, 14500, 1850, 15000, 10, note="Konsol"); k.cyl("deck", 1950, 15000, 15200, 10, note="Balkon döşemesi")
    ring(k, "rail", 1800, 1900, 15900, 15990, 10, note="Korkuluk")
    for x, y in ngon(1850, 10): k.box("post", x-45, x+45, y-45, y+45, 15150, 15950, note="Dikme" if (x > 0 and abs(y) < 900) else "")
    n = c.part("lantern", "fener camı", SKY); n.cyl("lantern", 1080, 15150, 17000, 8, note="Cam oda")
    m = c.part("mullions", "cam çıtaları ve kubbe", CORAL)
    for x, y in ngon(1090, 8): m.box("mullion", x-60, x+60, y-60, y+60, 15150, 17050)
    m.cone("eave", 1400, 16980, 1300, 17200, 8, note="Çatı saçağı"); m.cone("dome", 1300, 17200, 850, 18000, 8, note="Kubbe"); m.cone("dome_top", 850, 18000, 200, 18450, 8)
    t = c.part("finial", "tepe topuzu", SUN); t.cone("ball_low", 120, 18400, 260, 18650, 6, note="Tepe topuzu"); t.cone("ball_top", 260, 18650, 80, 18900, 6)
    l = c.part("beam", "dönen ışık", "#FFF3B0"); hx = lambda r, dz=0: [(a, 16050+dz+b) for a, b in ngon(r, 6)]
    for q in (1, -1): l.loft("beam", f"xz({q*300})", hx(330), f"xz({q*4600})", hx(900), note="Işık huzmesi" if q > 0 else "")
    c.move("light", ["beam"], "spin", (0, 0, 16050), (0, 0, 1), 45)
    d = c.part("doors", "kapı ve pencereler", SEA); d.box("door", -450, 450, -2330, -1900, 2250, 4000, note="Kule kapısı")
    for z in (6200, 8900, 11600): q = R(z-420); d.box("window", -260, 260, -q-60, -q+250, z-420, z+420, note="Kule penceresi" if z < 7000 else "")
    h = c.part("cottage", "bekçi evi", "#FFEBC8"); h.box("cottage", 2100, 4700, -900, 1500, 900, 3600, note="Bekçi evi")
    o = c.part("cottage_roof", "ev çatısı", CORAL); o.px("roof", [(-1200, 3450), (1800, 3450), (300, 4900)], 1950, 4850, note="Beşik çatı"); o.box("chimney", 4000, 4400, 500, 900, 4000, 5250, note="Baca")
    e = c.part("cottage_glow", "ışıklı pencereler", SUN); e.box("glow", 2500, 3100, -960, -850, 2300, 3000, note="Sıcak ışık"); e.box("glow", 3700, 4300, -960, -850, 2300, 3000); 
    st = c.part("steps", "taş basamaklar", CONC)
    for i in range(5): st.box("step", -650, 650, -5300+i*560, -4400+i*560, 0, 500+i*400, note="Kapıya çıkan basamak" if i == 0 else "")
    return c

def shellarch():
    c = Prop("shellarch", "Deniz kabuğu kemeri", BIG)   # açıklık yerde 15,2 m, 6,5 m yükseklikte 14 m
    a = c.part("ribs", "mercan dilimler", CORAL); b = c.part("ribs_b", "krem dilimler", WHITE)
    I = [(-7600, 0), (-7700, 2300), (-7550, 4500), (-7100, 6550), (-5600, 8050), (-3300, 8900), (-1100, 9150)]; I += [(-x, z) for x, z in I[::-1]]
    O = [(-9800, 0), (-10100, 2500), (-9900, 5200), (-9200, 7700), (-7300, 9900), (-4300, 11050), (-1500, 11450)]; O += [(-x, z) for x, z in O[::-1]]
    for i in range(13):
        k = i % 2; w = 1150 if k else 950
        (b if k else a).py("rib", [I[i], O[i], O[i+1], I[i+1]][::-1], -w, w, note="Kabuk dilimi" if i < 2 else "")
    f = c.part("fan", "tepedeki tarak", CORAL); g = c.part("fan_b", "tarağın krem dilimleri", WHITE); C = (0, 10300)
    for i in range(9):
        t0, t1 = math.radians(180-i*20), math.radians(160-i*20); e = lambda r, t: (C[0]+r*math.cos(t), C[1]+r*math.sin(t)); tm = (t0+t1)/2
        (g if i % 2 else f).py("fan", [e(500, t0), e(3500, t0), e(4000, tm), e(3500, t1), e(500, t1)][::-1], -1250 if i % 2 else -1400, -750, note="Tarak dilimi" if i < 2 else "")
    n = c.part("nacre", "sedef taban", PINK); n.py("nacre", [(-1900, 9250), (1900, 9250), (1300, 10500), (-1300, 10500)], -1550, -700, note="Tarağın menteşe tarafı")
    p = c.part("pearl", "inci", "#FFF6FA"); o = (0, 10250)
    p.loft("pearl_back", "xz(1300)", ngon(700, 8, *o), "xz(1750)", ngon(820, 8, *o), note="İnci"); p.loft("pearl_front", "xz(1750)", ngon(820, 8, *o), "xz(2300)", ngon(380, 8, *o))
    c.move("glow", ["pearl"], "pulse", (0, -1750, 10250), (0, 0, 1), .1, .7)
    s = c.part("spiral", "ayaklardaki salyangozlar", STRAW)
    for q, h in ((-1, 1), (1, .82)):
        z = 250; r = 1500*h
        for i in range(5): s.cone("whorl", r, z, r*.9, z+700*h, 7, q*9300, -1500, "Kat kat salyangoz" if i == 0 and q < 0 else "", ) ; z += 660*h; r *= .7
    d = c.part("sand", "dipteki kum", SAND)
    for q in (-1, 1): d.cone("sand", 2500, 0, 1900, 420, 8, q*9900, -300, "Kum yığını" if q < 0 else "")
    k = c.part("star", "denizyıldızları", SUN)
    for x, z, r in ((-8700, 4300, 750), (8900, 3300, 650)): k.py("star", [(x+(r if j % 2 == 0 else r*.45)*math.cos(math.pi*j/5+.3), z+(r if j % 2 == 0 else r*.45)*math.sin(math.pi*j/5+.3)) for j in range(10)], -1330, -900, note="Denizyıldızı" if x < 0 else "")
    return c

def ferris():
    c = Prop("ferris", "Dönme dolap", BIG, "topple"); Z, R = 7600, 5500
    b = c.part("platform", "iskele tabanı", WOOD); b.box("platform", -4300, 4300, -2300, 2300, 0, 550, note="Ahşap platform"); b.box("step", -1300, 1300, -2900, -2200, 0, 280, note="Basamak")
    l = c.part("legs", "A ayaklar", WHITE, steel=True)
    for y in (-1, 1):
        for x in (-1, 1): strut(l, "leg", (x*3300, y*1750, 500), (x*250, y*1000, Z), 420, 300, "A ayak" if x < 0 and y < 0 else "")
        l.box("brace", -2100, 2100, y*1475-120, y*1475+120, 3100, 3400, note="Çapraz bağ" if y < 0 else "")
    l.py("axle", ngon(260, 6, 0, Z), -1300, 1300, note="Mil")
    w = c.part("rim", "çark çemberi", CORAL, steel=True); halves(w, "rim", R-330, R, 16, 0, Z, -260, 260, "Dış çember"); w.py("hub", ngon(950, 8, 0, Z), -520, 520, note="Göbek")
    s = c.part("spokes", "ispitler", WHITE, steel=True)
    for i in range(4):
        t = math.pi*i/4+math.pi/8; C, S = math.cos(t), math.sin(t); e = lambda r, v: (r*C-v*S, Z+r*S+v*C)
        s.py("spoke", [e(-R+150, -130), e(R-150, -130), e(R-150, 130), e(-R+150, 130)], -180+i*8, 180-i*8, note="İspit" if i == 0 else "")
    st = c.part("star", "göbek yıldızı", SUN); st.py("star", [((1500 if j % 2 == 0 else 700)*math.cos(math.pi*j/6), Z+(1500 if j % 2 == 0 else 700)*math.sin(math.pi*j/6)) for j in range(12)], -640, -420, note="Işıklı yıldız")
    cols = (("sea", SEA), ("sun", SUN), ("leaf", LEAF2), ("pink", PINK)); ps = [c.part("cabin_"+n, "gondollar", k) for n, k in cols]; roof = c.part("canopy", "gondol çemberleri", WHITE)
    for i in range(8):
        t = math.pi*i/4; x, z = R*math.cos(t), Z+R*math.sin(t)
        ps[i % 4].py("cabin", ngon(800, 8, x, z), -720, 720, note="Yuvarlak gondol" if i < 4 else ""); roof.py("window", ngon(500, 8, x, z), -790, 790, note="Gondolun penceresi" if i == 0 else "")
    u = c.part("bulbs", "ampuller", GLOW)
    for i in range(8): t = math.pi*(i+.5)/4; x, z = R*.985*math.cos(t), Z+R*.985*math.sin(t); u.box("bulb", x-190, x+190, -400, 400, z-190, z+190, note="Ampul" if i == 0 else "")
    c.move("wheel", ["rim", "spokes", "star", "cabin_sea", "cabin_sun", "cabin_leaf", "cabin_pink", "canopy", "bulbs"], "spin", (0, 0, Z), (0, 1, 0), 14)
    k = c.part("booth", "bilet gişesi", SEA); k.box("booth", 2500, 4000, -2100, -900, 500, 2400, note="Bilet gişesi")
    r = c.part("booth_roof", "gişe çatısı", CORAL); r.taper("booth_roof", (2250, 4250, -2350, -650), 2380, (3000, 3500, -1700, -1300), 3300, "Sivri çatı")
    g = c.part("booth_window", "gişe ışığı", SUN); g.box("booth_window", 2800, 3700, -2160, -2050, 1350, 2050, note="Işıklı pencere")
    return c

def bungalow():
    c = Prop("bungalow", "Bungalov", BIG, "break")
    f = c.part("floor", "döşeme", WOOD); f.box("floor", -3700, 3700, -3400, 2700, 1150, 1450, note="Ahşap döşeme")
    p = c.part("posts", "kazıklar ve direkler", DARKWOOD, steel=True)
    for x in (-3300, 0, 3300):
        for y in (-3000, 2300): p.box("stilt", x-170, x+170, y-170, y+170, 0, 1200, note="Kazık" if x < 0 and y < 0 else "")
    for x in (-3400, 3400): p.box("porch_post", x-110, x+110, -3260, -3040, 1400, 4300, note="Veranda direği" if x < 0 else "")
    X, Y0, Y1, Z0, Z1, t = 2900, -1300, 2300, 1420, 4250, 220
    a = c.part("wall_front", "ön duvar", SAND)
    a.py("wall", [(-X, Z0), (-650, Z0), (-650, 3750), (650, 3750), (650, Z0), (X, Z0), (X, Z1), (-X, Z1)], Y0, Y0+t, note="Kapı boşluklu ön duvar")
    c.part("wall_back", "arka duvar", SAND).box("wall", -X, X, Y1-t, Y1, Z0, Z1, note="Arka duvar")
    c.part("wall_left", "sol duvar", "#EBCB8B").box("wall", -X, -X+t, Y0+t-20, Y1-t+20, Z0, Z1-20, note="Sol duvar"); c.part("wall_right", "sağ duvar", "#EBCB8B").box("wall", X-t, X, Y0+t-20, Y1-t+20, Z0, Z1-20, note="Sağ duvar")
    g = c.part("glow", "içerideki sıcak ışık", GLOW); g.box("room", -2200, 2200, -900, 1700, 1420, 3900, note="Kırılınca görünen ışıklı iç"); 
    w = c.part("windows", "pencereler", SUN)
    for x in (-1750, 1750): w.box("window", x-520, x+520, Y0-50, Y0+60, 2300, 3300, note="Işıklı pencere" if x < 0 else "")
    k = c.part("shutters", "turkuaz kepenkler", SEA)
    for x in (-2470, -1030, 1030, 2470): k.box("shutter", x-190, x+190, Y0-90, Y0+40, 2230, 3370, note="Kepenk" if x < -2000 else "")
    e = c.part("thatch", "alt saçak", THATCH); e.taper("eave", (-4200, 4200, -3900, 3200), 4150, (-2700, 2700, -2200, 1700), 5500, "Geniş hasır saçak")
    for x in (-3400, -1700, 0, 1700, 3400): e.py("fringe", [(x-760, 4180), (x+760, 4180), (x+420, 3780), (x-420, 3780)][::-1], -3860, -3680, note="Hasır püskül" if x < -3000 else "")
    r = c.part("thatch_top", "üst çatı", STRAW); r.taper("roof", (-3000, 3000, -2500, 2000), 5400, (-1200, 1200, -450, 0), 7300, "Üst hasır çatı"); r.box("ridge", -1450, 1450, -520, 70, 7200, 7480, note="Mahya")
    s = c.part("steps", "basamaklar", WOOD)
    for i in range(3): s.box("step", -900, 900, -4500+i*380, -4080+i*380, 0, 380+i*380, note="Basamak" if i == 0 else "")
    n = c.part("rail", "veranda korkuluğu", WHITE)
    n.box("rail", 1000, 3400, -3200, -3100, 2350, 2470, note="Korkuluk")
    for x in (1050, 1850, 2650): n.box("baluster", x-55, x+55, -3195, -3105, 1420, 2380)
    h = c.part("hammock", "hamak", CORAL); h.py("hammock", [(-3300, 3300), (-2900, 2500), (-2300, 2200), (-1700, 2500), (-1300, 3300), (-1200, 3300), (-1550, 2300), (-2300, 1950), (-3050, 2300), (-3400, 3300)], -2650, -1750, note="Verandada hamak")
    c.move("hammock_swing", ["hammock"], "swing", (-2300, -2200, 3900), (1, 0, 0), 14, .5)
    return c

def pier():
    c = Prop("pier", "İskele", BIG, "break")
    ps = [c.part("deck_a", "döşeme", WOOD), c.part("deck_b", "döşeme", "#DDA56E")]
    for i in range(4): ps[i % 2].box("deck", -5800+i*1500, -4350+i*1500, -1300, 1300, 1500, 1720, note="Döşeme bölümü" if i < 2 else "")
    p = c.part("piles", "kazıklar", DARKWOOD, steel=True)
    for x in (-5400, -2800, -200):
        for y in (-1250, 1250): p.cyl("pile", 190, 0, 2350, 6, x, y, "Suya inen kazık" if x < -5000 and y < 0 else "")
    k = c.part("caps", "kazık başlıkları", WHITE)
    for x in (-5400, -2800, -200): k.cone("cap", 230, 2330, 120, 2520, 6, x, -1250, "Beyaz başlık" if x < -5000 else "")
    q = c.part("ropes", "halat", STRAW)
    for x in (-5400, -2800): q.py("rope", [(x, 2150), (x+700, 1930), (x+1900, 1930), (x+2600, 2150), (x+2600, 2060), (x+1900, 1840), (x+700, 1840), (x, 2060)][::-1], -1290, -1210, note="Sarkan halat" if x < -5000 else "")
    e = c.part("end_deck", "uç platform", WOOD); e.box("end_deck", 220, 5400, -2100, 2100, 1480, 1740, note="Geniş uç platform")
    g = c.part("end_piles", "uç kazıklar", DARKWOOD, steel=True)
    for x in (600, 5000):
        for y in (-1750, 1750): g.cyl("pile", 200, 0, 1500, 6, x, y)
    h = c.part("hut", "balıkçı kulübesi", SEA); h.box("hut", 1900, 4600, -900, 1500, 1700, 4000, note="Balıkçı kulübesi")
    r = c.part("hut_roof", "kulübe çatısı", CORAL); r.py("hut_roof", [(1500, 3850), (5000, 3850), (3250, 5400)], -1250, 1800, note="Beşik çatı")
    d = c.part("hut_door", "kapı ve pencere", SUN); d.box("door", 2150, 2900, -960, -850, 1720, 3350, note="Kapı"); d.box("window", 3350, 4250, -960, -850, 2450, 3250, note="Işıklı pencere")
    w = c.part("ring", "can simidi", WHITE); ring_ = lambda r: ngon(r, 8, 3250, 4450); halves(w, "ring", 230, 430, 8, 3250, 4450, -1380, -1230, "Can simidi")
    c.move("pier_end", ["end_deck", "end_piles", "hut", "hut_roof", "hut_door", "ring"], "hinge", (220, 0, 1500), (0, 1, 0), 24, 1, "event")
    V = [(-.95, -.36), (.45, -.36), (1, 0), (.45, .36), (-.95, .36)]; b = c.part("boat", "bağlı kayık", CORAL); b.loft("hull", "xy(150)", scaled(V, 1550, -3100, -2350), "xy(900)", scaled(V, 1950, -3100, -2350), note="Kayık teknesi")
    v = c.part("boat_in", "kayığın içi", SAND); v.pz("inside", scaled(V, 1650, -3100, -2350), 850, 950, note="Kayığın içi")
    u = c.part("boat_seat", "oturaklar", DARKWOOD)
    for x in (-4200, -2900): u.box("bench", x, x+350, -2980, -1720, 890, 1000, note="Oturak" if x < -4000 else "")
    c.move("boat_bob", ["boat", "boat_in", "boat_seat"], "slide", (-3300, -2350, 500), (0, 0, 1), 130, .4)
    return c

def boat():
    c = Prop("boat", "Yelkenli tekne", BIG, "break")
    U = [(-.9, -.32), (.42, -.32), (1.06, 0), (.42, .32), (-.9, .32)]; lo, md, hi = (scaled(U, r, 0, 0) for r in (3000, 3700, 4150))   # aynı şeklin ölçeklileri: yüzler düz
    h = c.part("hull", "tekne gövdesi", WHITE); h.loft("hull", "xy(250)", lo, "xy(1100)", md, note="Tekne gövdesi")
    s = c.part("gunwale", "turkuaz küpeşte", SEA); s.loft("gunwale", "xy(1080)", md, "xy(1700)", hi, note="Turkuaz küpeşte")
    d = c.part("deck", "güverte", WOOD); d.pz("deck", scaled(U, 3850), 1650, 1760, note="Ahşap güverte")
    k = c.part("cabin", "kamara", CORAL); k.taper("cabin", (-2700, -700, -800, 800), 1740, (-2500, -900, -680, 680), 2750, "Kamara")
    r = c.part("cabin_roof", "kamara çatısı", WHITE); r.box("cabin_roof", -2850, -550, -900, 900, 2720, 2880, note="Kamara çatısı")
    g = c.part("ports", "lombozlar", SUN)
    for x in (-2150, -1250): g.py("port", ngon(230, 6, x, 2250), -790, 790, note="Yuvarlak pencere" if x < -2000 else "")
    m = c.part("mast", "direk", DARKWOOD, steel=True); m.cone("mast", 130, 1700, 80, 8300, 6, 400, 0, "Yelken direği")
    a = c.part("sail", "ana yelken", WHITE); X = 400
    Y = lambda x, z: (x, z)
    a.py("sail_low", [(300, 3000), (-3100, 3000), (-2250, 4500), (300, 4500)][::-1], -45, 45, note="Ana yelken"); a.py("sail_top", [(300, 5800), (-1500, 5800), (-300, 7900), (300, 7900)][::-1], -45, 45)
    e = c.part("sail_band", "yelken şeridi", CORAL); e.py("sail_band", [(300, 4480), (-2262, 4480), (-1490, 5820), (300, 5820)][::-1], -55, 55, note="Mercan yelken şeridi")
    b = c.part("boom", "bumba", DARKWOOD, steel=True); b.box("boom", -3300, 420, -80, 80, 2820, 2980, note="Bumba")
    c.move("mainsail", ["sail", "sail_band", "boom"], "swing", (400, 0, 3000), (0, 0, 1), 11, .3)
    j = c.part("jib", "ön yelken", SUN); j.py("jib", [(700, 2300), (3900, 2100), (650, 7300)], -40, 40, note="Flok yelken")
    q = c.part("keel", "salma ve kızak", DARKWOOD); q.box("keel", -2600, 1300, -110, 110, 0, 300, note="Salma")
    for x in (-2200, 900): q.py("cradle", [(-1, 0)] and [(x-130, 0), (x+130, 0), (x+130, 420), (x-130, 420)], -1000, 1000, note="Kızak ayağı" if x < 0 else "")
    f = c.part("pennant", "direk flaması", CORAL); f.py("pennant", [(380, 8250), (-700, 8050), (380, 7850)][::-1], -30, 30, note="Flama")
    return c

def guard():
    c = Prop("guard", "Cankurtaran kulesi", BIG, "topple"); H = 2600
    l = c.part("legs", "ayaklar", WHITE, steel=True)
    for x in (-1, 1):
        for y in (-1, 1): strut(l, "leg", (x*1900, y*1700, 0), (x*1350, y*1150, H), 260, note="Kule ayağı" if x < 0 and y < 0 else "")
    b = c.part("braces", "çapraz bağlar", CORAL, steel=True)
    for y in (-1, 1):
        for x in (-1, 1): strut(b, "brace", (x*1750, y*(1430+x*70), 450), (-x*1450, y*(1430+x*70)-y*160, 2350), 170, 90, "Çapraz bağ" if x < 0 and y < 0 else "")
    d = c.part("deck", "platform", WOOD); d.box("deck", -2100, 2100, -2300, 1700, H-20, H+220, note="Gözetleme platformu")
    r = c.part("ramp", "rampa", WOOD); r.px("ramp", [(1500, H+150), (5200, 0), (4700, 0), (1500, H-150)], -650, 650, note="Kuma inen rampa")
    w = c.part("walls", "kulübe duvarları", CORAL); w.box("walls", -1500, 1500, -900, 1400, H+200, 4900, note="Kulübe")
    s = c.part("stripe", "beyaz kuşak", WHITE); s.box("stripe", -1540, 1540, -940, 1440, 3150, 3450, note="Beyaz kuşak")
    g = c.part("window", "geniş pencere", SKY); g.box("window", -1150, 1150, -960, -850, 3650, 4600, note="Denize bakan pencere"); g.box("window_side", -1560, 1560, -400, 900, 3650, 4600)
    t = c.part("roof", "çatı", SUN); t.taper("roof", (-2000, 2000, -1700, 1900), 4850, (-700, 700, -350, 450), 5900, "Güneş sarısı çatı")
    n = c.part("rails", "korkuluk", WHITE, steel=True); n.box("rail", -2050, 2050, -2260, -2160, 3650, 3780, note="Korkuluk")
    for x in (-2000, -700, 700, 2000): n.box("post", x-60, x+60, -2260, -2160, H+200, 3670)
    m = c.part("pole", "bayrak direği", STEEL, steel=True); m.box("pole", 1650, 1750, -100, 0, H+200, 7900, note="Bayrak direği")
    f = c.part("flag", "uyarı bayrağı", CORAL); f.py("flag", [(1760, 6700), (3500, 6850), (3500, 7650), (1760, 7800)][::-1], -90, -20, note="Bayrak"); h = c.part("flag_b", "bayrağın sarısı", SUN); h.py("flag", [(1760, 7240), (3520, 7240), (3520, 7700), (1760, 7840)][::-1], -100, -10, note="Sarı yarısı")
    c.move("flag_wave", ["flag", "flag_b"], "swing", (1700, -50, 7200), (0, 0, 1), 20, .9)
    k = c.part("ring", "can simidi", WHITE); halves(k, "ring", 230, 450, 8, -900, 3080, -2420, -2270, "Can simidi")
    q = c.part("rescue", "kurtarma tahtası", SEA); q.py("rescue", board(2250, 0, 2700, 330), -2050, -1960, note="Kuma saplı kurtarma tahtası")
    return c

def breakwater():
    c = Prop("breakwater", "Dalgakıran", BIG)   # beton tetrapodlar: kıyıyı dalgadan koruyan küt bloklar
    ps = [c.part("blocks", "beton bloklar", CONC), c.part("blocks_b", "ıslak bloklar", "#A9A79F")]
    def pod(p, x, y, z, s, ph, note=""):
        """Dört küt kollu beton blok: biri yukarı, üçü yere."""
        p.cone("arm_up", 620*s, z+1100*s, 400*s, z+2700*s, 6, x, y, note)
        for i in range(3):
            t = 2*math.pi*(i+ph)/3; C, S = math.cos(t), math.sin(t)
            p.loft("arm", f"xy({z:g})", ngon(470*s, 6, x+1500*s*C, y+1500*s*S), f"xy({z+1500*s:g})", ngon(600*s, 6, x+130*s*C, y+130*s*S))
    for i, (x, y, z, s, ph) in enumerate(((-3900, 300, 0, 1, .1), (-1300, -500, 0, 1.05, .6), (1500, 200, 0, 1, .2), (4000, -300, 0, .92, .75), (-2600, 500, 1500, .95, .4), (200, 300, 1650, 1, .05), (2800, 300, 1400, .9, .5))): pod(ps[i % 2], x, y, z, s, ph, "Tetrapod" if i < 2 else "")
    r = c.part("rocks", "dolgu kayaları", ROCK); stone(r, 1500, 0, 1100, .7, -2600, 1300, note="Dolgu kayası"); stone(r, 1600, 0, 1300, .65, 700, 1500); stone(r, 1300, 0, 900, .7, 3300, 1400)
    w = c.part("water", "sığ su", SEA); w.pz("water", scaled(rough((1, .9, 1.05, .92, 1, .95, 1.04, .9), 1, .42), 5900), 0, 120, note="Kıyıdaki su")
    f = c.part("splash", "patlayan köpük", WHITE)
    for x, y, q, h in ((-2600, -2000, 700, 1500), (-3400, -1900, 520, 900), (-1800, -2100, 480, 1000), (2500, -1900, 600, 1200), (3200, -1800, 430, 700)): f.cone("splash", q, 100, q*.25, h, 5, x, y, "Kayaya çarpan su" if q == 700 else "")
    c.move("wave_splash", ["splash"], "pulse", (0, -1900, 100), (0, 0, 1), .22, .6)
    return c

def rock():
    c = Prop("rock", "Deniz kayası", BIG)
    A = rough((1, .84, 1.05, .9, 1, .82, 1.06, .92), 1.05, .85)
    d = c.part("stone_low", "alt kaya", ROCK); m = c.part("stone_mid", "açık katman", ROCK2); lay = lambda p, z0, z1, r0, r1, x, y, n="": p.loft("layer", f"xy({z0})", scaled(A, r0, x, y), f"xy({z1})", scaled(A, r1, x, y), note=n)
    lay(d, 0, 1500, 2900, 2300, -500, 200, "Dalganın oyduğu alt kaya"); lay(m, 1450, 2100, 2500, 2450, -500, 200, "Kum taşı katmanı"); lay(d, 2050, 4300, 2350, 1750, -600, 200); lay(m, 4250, 4800, 1900, 1800, -600, 200); lay(d, 4750, 6100, 1650, 1250, -650, 250)
    lay(d, 0, 1300, 1500, 1250, 3000, -300, "Yan kaya"); lay(m, 1250, 1650, 1330, 1280, 3000, -300); lay(d, 1600, 2700, 1180, 800, 3000, -300)
    g = c.part("moss", "tepedeki yeşillik", LEAF2); lay(g, 6050, 6500, 1450, 1050, -650, 250, "Yeşil tepe"); lay(g, 2650, 2950, 950, 700, 3000, -300)
    f = c.part("foam", "köpük çizgisi", WHITE); f.loft("foam", "xy(0)", scaled(A, 3400, -500, 200), "xy(180)", scaled(A, 3250, -500, 200), note="Köpük"); f.loft("foam", "xy(0)", scaled(A, 1900, 3000, -300), "xy(180)", scaled(A, 1780, 3000, -300))
    s = c.part("star", "denizyıldızı ve midye", CORAL); s.py("star", [(-900+(650 if j % 2 == 0 else 290)*math.cos(math.pi*j/5+.2), 3150+(650 if j % 2 == 0 else 290)*math.sin(math.pi*j/5+.2)) for j in range(10)], -1900, -1300, note="Denizyıldızı")
    y0 = -3000; k = c.part("crab", "yengeç", "#FF5A45")
    k.loft("shell", "xy(180)", scaled([(1, 0), (.6, .7), (-.6, .7), (-1, 0), (-.6, -.7), (.6, -.7)], 480, 0, y0), "xy(520)", scaled([(1, 0), (.6, .7), (-.6, .7), (-1, 0), (-.6, -.7), (.6, -.7)], 330, 0, y0), note="Yengecin kabuğu")
    for x in (-1, 1):
        k.pz("claw", [(x*a, b) for a, b in ((380, y0-150), (700, y0-420), (1000, y0-420), (900, y0-700), (640, y0-620), (330, y0-300))][::x], 240, 400, note="Kıskaç" if x < 0 else "")
        for i in (-1, 1): k.box("foot", x*300-60+x*230, x*300+60+x*230, y0+i*190-50, y0+i*190+50, 0, 330, note="Bacak" if x < 0 and i < 0 else "")
    e = c.part("crab_eyes", "yengecin gözleri", DARK); 
    for x in (-150, 150): e.box("eye", x-55, x+55, y0-230, y0-120, 480, 730, note="Göz" if x < 0 else "")
    c.move("crab_walk", ["crab", "crab_eyes"], "slide", (0, y0, 0), (1, 0, 0), 900, .35)
    return c

def palm():
    c = Prop("palm", "Palmiye", SMALL, "topple")
    t = c.part("trunk", "kıvrık gövde", WOOD); pts = [(-900, 0, 400), (-560, 2100, 300), (-120, 4200, 260), (500, 6300, 220)]
    for (x0, z0, r0), (x1, z1, r1) in zip(pts, pts[1:]): t.loft("trunk", f"xy({z0})", ngon(r0*1.0, 5, x0, 0), f"xy({z1})", ngon(r1*1.12, 5, x1, 0), note="Kıvrılan gövde" if z0 == 0 else "")
    X, Z = 500, 6250; ps = [c.part("fronds", "yapraklar", LEAF), c.part("fronds_b", "açık yapraklar", LEAF2)]
    for i in range(7):
        a = 2*math.pi*(i+.25)/7; C, S = math.cos(a), math.sin(a); u = [(.5*C, .5*S), (-S, C), (-.5*C, -.5*S), (S, -C)]; k = i % 2
        q = lambda r, w: scaled(u, w, X+r*C, r*S); mz, tz, mr, tr = ((7350, 5150, 1500, 3300) if k else (7000, 4350, 1450, 2900))
        ps[k].loft("frond", f"xy({Z-100})", q(120, 210), f"xy({mz})", q(mr, 820), note="Yaprağın yükselen kısmı" if i < 2 else ""); ps[k].loft("frond_tip", f"xy({tz})", q(tr, 40), f"xy({mz})", q(mr, 820), note="Aşağı sarkan uç" if i < 2 else "")
    n = c.part("coconuts", "hindistancevizleri", DARKWOOD)
    for x, y in ((X-220, -230), (X+230, -160)): n.cone("coconut", 150, 5950, 260, 6250, 5, x, y, "Hindistancevizi" if y < -200 else "")
    c.move("crown", ["fronds", "fronds_b", "coconuts"], "swing", (X, 0, 6200), (0, 1, 0), 4, .4)
    mound(c, 1500, 260); return c

def umbrella():
    c = Prop("umbrella", "Plaj şemsiyesi", SMALL, "topple")
    p = c.part("pole", "direk", WHITE, steel=True); p.cyl("pole", 60, 0, 3300, 6, 0, 0, "Şemsiye direği")
    a = c.part("panels", "mercan dilimler", CORAL); b = c.part("panels_b", "beyaz dilimler", WHITE); A = ngon(1, 8)
    for i in range(8):
        q = lambda r: [(k*u[0], k*u[1]) for k, u in ((45, A[i]), (r, A[i]), (r, A[(i+1) % 8]), (45, A[(i+1) % 8]))]
        (b if i % 2 else a).loft("panel", "xy(2650)", q(1900), "xy(3450)", q(260), note="Şemsiye dilimi" if i < 2 else "")
    k = c.part("tip", "tepe topuzu", SUN); k.cone("tip", 170, 3400, 60, 3720, 6, note="Tepe topuzu")
    c.move("canopy", ["panels", "panels_b", "tip"], "swing", (0, 0, 2600), (0, 1, 0), 5, .6)
    s = c.part("lounger", "şezlong", SEA); s.px("lounger", [(-1500, 330), (300, 330), (1150, 1050), (1230, 930), (370, 200), (-1500, 200)], 650, 1450, note="Şezlong")
    f = c.part("feet", "şezlong ayakları ve kova", WOOD)
    for y in (-1300, 150): f.box("foot", 700, 1400, y, y+110, 0, 250, note="Ayak" if y < 0 else "")
    d = c.part("ball", "plaj topu", SUN); d.cone("ball_low", 200, 0, 380, 330, 8, -1150, -900, "Plaj topu"); d.cone("ball_top", 380, 330, 200, 680, 8, -1150, -900)
    e = c.part("ball_cap", "topun kapağı", CORAL); e.cone("ball_cap", 250, 600, 110, 730, 8, -1150, -900, "Topun mercan kapağı")
    return c

def surfboards():
    c = Prop("surfboards", "Sörf tahtaları", SMALL, "break")
    for i, (n, col, x, h, w, y) in enumerate((("coral", CORAL, -1050, 3300, 400, -120), ("sea", SEA, 0, 3750, 430, 40), ("sun", SUN, 1050, 3050, 400, -120))): c.part("board_"+n, "sörf tahtası", col).py("board", board(x, 0, h, w), y-60, y+60, note="Kuma saplı tahta")
    s = c.part("stripes", "tahta desenleri", WHITE); s.box("stripe", -1110, -990, -200, 30, 300, 2900, note="Orta çizgi"); s.py("flash", [(-380, 1500), (390, 2050), (380, 2500), (-400, 1950)], -40, 120, note="Çapraz şerit")
    for z in (1350, 1750): s.box("band", 680, 1420, -200, -40, z, z+200)
    r = c.part("rack", "ahşap askı", WOOD); r.box("bar", -1750, 1750, 120, 260, 1050, 1230, note="Askı çıtası")
    for x in (-1650, 1650): r.box("post", x-90, x+90, 100, 280, 0, 1750, note="Askı direği" if x < 0 else "")
    m = c.part("sand", "dipteki kum", SAND); m.loft("sand", "xy(0)", scaled(rough((1,)*8, 1, .4, .5), 2100), "xy(230)", scaled(rough((1,)*8, 1, .4, .5), 1650), note="Kum yığını")
    return c

def buoy():
    c = Prop("buoy", "Şamandıra", SMALL, "topple")
    w = c.part("ripple", "su halkası", SEA); w.cyl("ripple", 1700, 0, 90, 10, note="Su halkası"); f = c.part("foam", "köpük halkası", WHITE); f.cone("foam", 1250, 80, 1150, 150, 10, note="Köpük")
    b = c.part("float", "yüzer gövde", CORAL); b.cone("float_low", 800, 120, 1000, 450, 8, note="Yüzer gövde"); b.cone("float_top", 1000, 450, 760, 800, 8); b.cone("band_low", 640, 780, 520, 1450, 8, note="Mercan kuşak")
    k = c.part("band", "beyaz kuşak", WHITE); k.cone("band", 520, 1440, 400, 2100, 8, note="Beyaz kuşak")
    t = c.part("top", "mercan başlık", CORAL); t.cone("top", 400, 2090, 300, 2650, 8, note="Üst kuşak"); t.cone("lamp_cap", 300, 3130, 120, 3330, 8, note="Lamba başlığı")
    l = c.part("lamp", "sarı lamba", SUN); l.cyl("lamp", 230, 2630, 3150, 6, note="Lamba")
    c.move("bob", ["float", "band", "top", "lamp"], "swing", (0, 0, 200), (1, 0, 0), 9, .5)
    return c

def crate():
    c = Prop("crate", "Meyve sandığı", SMALL, "burst")   # çarpınca meyveler saçılır
    W, D, H = 1000, 800, 1300
    c.part("core", "koyu iç", "#5A3420").box("core", -W+90, W-90, -D+90, D-90, 60, 1050, note="Sandığın koyu içi")
    for n, a in (("front", (-W+100, W-100, -D, -D+100)), ("back", (-W+100, W-100, D-100, D)), ("left", (-W, -W+100, -D+100, D-100)), ("right", (W-100, W, -D+100, D-100))):
        p = c.part("side_"+n, "yan tahtalar", WOOD if n in ("front", "back") else "#B87A49")
        for z in (80, 500, 920): p.box("plank", *a, z, z+360, note="Tahta" if z == 80 else "")
    q = c.part("corners", "köşe dikmeleri", DARKWOOD)
    for x in (-1, 1):
        for y in (-1, 1): q.box("corner", *sorted((x*(W-130), x*(W+50))), *sorted((y*(D-130), y*(D+50))), 0, H+60, note="Köşe dikmesi" if x < 0 and y < 0 else "")
    l = c.part("lid", "aralık kapak", "#DDA56E"); l.px("lid", [(D+40, 1370), (D+130, 1470), (-250, 2230), (-340, 2130)], -W-60, W+60, note="Aralık kapak")
    c.move("lid_open", ["lid"], "hinge", (0, D+60, 1380), (1, 0, 0), -75, 1, "hit")
    o = c.part("oranges", "portakallar", "#FF9A2E")
    for x, y, z in ((-600, -400, 1000), (150, -430, 1030)): o.cone("orange", 200, z, 300, z+230, 6, x, y, "Portakal" if x < 0 else ""); o.cone("orange_top", 300, z+230, 130, z+480, 6, x, y)
    m = c.part("melon", "karpuz", LEAF); m.cone("melon", 260, 1000, 400, 1300, 7, 520, 180, "Karpuz"); m.cone("melon_top", 400, 1300, 200, 1620, 7, 520, 180)
    s = c.part("seal", "sandık damgası", CORAL); s.py("seal", ngon(270, 6, 0, 690), -D-45, -D+20, note="Mercan damga")
    return c

ALL = [lighthouse, shellarch, ferris, bungalow, pier, boat, guard, breakwater, rock, palm, umbrella, surfboards, buoy, crate]
PLACES = {"shellarch": (0, 16000), "lighthouse": (-22000, 16000), "ferris": (20000, 15000), "bungalow": (-21000, 2000), "pier": (20000, 1000), "boat": (-9500, 3000), "guard": (10500, 3500),
          "breakwater": (-20000, -10000), "rock": (19000, -10000), "palm": (-12000, -5500), "umbrella": (-7500, -9500), "surfboards": (-2500, -9500), "buoy": (2500, -9500), "crate": (6500, -9500)}
if __name__ == "__main__": main(ALL, "Sahil çevresi", PLACES)
