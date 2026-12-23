"""Kar araçları: buzda ve karda yarışan beş çivili lastikli ralli aracı. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Siluetler: çift katlı dev kanatlı kısa ralli coupesi, dik arkalı uzun etap vagonu, tavanı yüzgeçli kısa çivili hatch, ayrık çamurluklu buz prototipi, arkadan motorlu alçalan sırtlı coupe.
Yarış donanımı işlevleri (kafes, sürücü, numara, difüzör, egzoz) öteki yarış dünyalarıyla ortaktır; gövdelerin hepsi bu dünyaya özgüdür.
Arka ve ön yüz okunmasın diye: egzoz yandadır ya da tek dikdörtgen çıkıştır, plaka egzoz çizgisinin üstündedir, yuvarlak far yoktur."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
CRIMSON, NAVY, WHITE, ORANGE, ULTRA, FLUO, JET, CYAN, VIOLET, AMBER = "#CF1F3A", "#16284A", "#F6F8FB", "#FF6212", "#1D45C4", "#DDEB1C", "#22252E", "#22BFE8", "#5A2CB4", "#FF8A1E"
YELLOW = "#FFC928"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, STUD = "#22252D", "#3A404B", "#1E2A40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#E4E9F0"

# ---------- çizim yardımcıları
def ccw(q): return q if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) > 0 else q[::-1]
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note="", mir=False):
    p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), mir, note)
def cone(p, n, r0, z0, r1, z1, k=8, x=0, y=0, note="", mir=False):
    p.loft(n, f"xy({z0:g})", ngon(r0, k, x, y), f"xy({z1:g})", ngon(r1, k, x, y), mir, note)
def hoop(p, n, A, B, y0, y1, note="", mir=False, closed=True):
    k = len(A)
    for i in range(k if closed else k-1): j = (i+1) % k; p.py(n, ccw([A[i], A[j], B[j], B[i]]), y0, y1, mir, note if i == 0 else "")
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
def digits(text, h, w=None, t=None, lean=.16, gap=.28):
    """Yarış numarası: (u, v) çokgenleri; u sağa, v yukarı, orta (0, 0)."""
    w = w or h*.56; t = t or h*.2; W = len(text)*w+(len(text)-1)*w*gap; o = []
    S = {"a": (0, w, h-t, h), "g": (0, w, h/2-t/2, h/2+t/2), "d": (0, w, 0, t), "f": (0, t, h/2-t/2, h), "e": (0, t, 0, h/2+t/2), "b": (w-t, w, h/2-t/2, h), "c": (w-t, w, 0, h/2+t/2)}
    for i, ch in enumerate(text):
        x = i*w*(1+gap)-W/2; q = [S[s] for s in SEG[ch]]
        if ch in "1": x -= w*.2; q = [(w-t, w, 0, h), (w-1.9*t, w-t+1, h-1.25*t, h-.25*t)]
        if ch == "7": q = [S["a"], (w-t, w, 0, h)]
        for a, b, c, d in q: o.append([(x+u+(v-h/2)*lean, v-h/2) for u, v in ((a, c), (b, c), (b, d), (a, d))])
    return o
def side_no(p, text, h, x, y, z, up=16):
    """İki kapıya da düz okunan numara; x = kapı yüzeyi."""
    for i, q in enumerate(digits(text, h)):
        p.px("door_number", ccw([(y+u, z+v) for u, v in q]), x-14, x+up, note="Kapı numarası" if i == 0 else "")
        p.px("door_number", ccw([(y-u, z+v) for u, v in q]), -x-up, -x+14)
def rear_no(p, text, h, y, x, z):
    for i, q in enumerate(digits(text, h)): p.py("rear_number", ccw([(x-u, z+v) for u, v in q]), y-10, y+16, note="Arka numara" if i == 0 else "")
def roof_no(p, text, h, z, y, x=0):
    """Tavan numarası arkadan gelen kameraya düz okunur."""
    for i, q in enumerate(digits(text, h)): p.pz("roof_number", ccw([(x-u, y-v) for u, v in q]), z-10, z+18, note="Tavan numarası" if i == 0 else "")
def ribbon(p, n, line, x0, x1, up=12, mir=False, note=""):
    """Gövdenin üst çizgisini izleyen boya şeridi; line = artan y ile (y, z)."""
    p.px(n, ccw([(y, z+up) for y, z in line]+[(y, z-40) for y, z in line[::-1]]), x0, x1, mir, note)
def slash(p, n, x, y0, y1, z0, z1, lean=.55, up=9, note=""):
    """Kapıda keskin eğik blok (iki yanda)."""
    d = (z1-z0)*lean; p.px(n, ccw([(y0, z0), (y1, z0), (y1+d, z1), (y0+d, z1)]), x-14, x+up, True, note)

# ---------- yarış donanımı
def boxflare(c, p, r, r0, x0, x1, tops=(0, 0), inset=35, floor=300, gap=36):
    """Köşeli, geniş çamurluk; teker boşluğu lastiğe yakın."""
    q = lambda y, e, k: [(y+u*k, r+v*k) for u, v in ((r0, floor-r), (r0*.97, .28*r0), (r0*.63, .92*r0+e), (-r0*.63, .92*r0+e), (-r0*.97, .28*r0), (-r0, floor-r))]   # benzer çokgen: yüzler düz kalır
    for i, y in enumerate((-1300, 1300)):
        n = ("front_flare", "rear_flare")[i]; p.loft(n, f"yz({640 if i == 0 else x0})", q(y, tops[i], 1), f"yz({x1})", q(y, tops[i], 1-inset/r0), True, "Köşeli geniş çamurluk" if i == 0 else "")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, r, r+gap), 1150, 462, "Teker boşluğu" if i == 0 else "")
def hollow(p, lo, zlo, hi, zhi, sides, rear, y_rear, y_mid):
    """Kabinin içini boşaltır, yan camları ve arka camı açar."""
    p.loft("cockpit", f"xy({zlo:g})", rect(*lo), f"xy({zhi:g})", rect(*hi), note="Oyuk kabin içi", cut=True)
    for i, q in enumerate(sides): p.loft("side_opening", "yz(-1000)", q, "yz(1000)", q, note="Açık yan cam" if i == 0 else "", cut=True)
    if rear: p.loft("rear_opening", f"xz({-y_rear:g})", rear, f"xz({-y_mid:g})", rear, note="Açık arka cam", cut=True)
def windscreen(c, poly, y_mid, band=None, t=12):
    lo, zlo, hi, zhi = c.cab; g = lambda r: (r[0]+t, r[1]-t, r[2]+t); q = c.part("screen", "ön cam", GLASS)
    q.loft("shell_outer", f"xy({zlo:g})", rect(*g(lo)), f"xy({zhi:g})", rect(*g(hi)), note="Kabinin biraz dışında cam")
    q.inside("screen_shape", "xz", poly, "Yalnız ön cam kalır"); q.inside("front_half", "xy", box2(-1200, 1200, -2500, y_mid))
    q.loft("cabin_space", f"xy({zlo:g})", rect(*lo), f"xy({zhi:g})", rect(*hi), cut=True, note="Cam kabinin üstüne oturur")
def cage(c, w0, z0, w1, z1, y, stay=None, x_brace=True, color=METAL, b=46):
    m = c.part("cage", "takla kafesi", color)
    A = [(-w0, z0), (-w1, z1), (w1, z1), (w0, z0)]; B = [(-w0+b, z0), (-w1+b, z1-b), (w1-b, z1-b), (w0-b, z0)]
    hoop(m, "main_hoop", A, B, y, y+b, "Ana takla kemeri", closed=False)
    if x_brace:
        for s in (-1, 1): m.py("diagonal", ccw([(-s*(w0-60), z0+20), (-s*(w0-120), z0+20), (s*w1, z1-30), (s*(w1-60), z1-30)]), y+4, y+b-4, note="Çapraz destek" if s < 0 else "")
    if stay: y1, zz = stay; m.px("rear_stay", ccw([(y+6, z1-b), (y+6, z1), (y+60, z1), (y1+50, zz), (y1-20, zz)]), w1-b-20, w1-24, True, "Arka kemer desteği")
    return m
def driver(c, x, y, z, suit, shell, stripe=BLACK, r=150):
    """Kasklı sürücü ve yarış koltuğu; kafa virajda yana yatar. z = kaskın alt kenarı."""
    s = c.part("seat", "yarış koltuğu", BLACK); s.px("seat", ccw([(y+100, z-330), (y+190, z+120), (y+250, z+120), (y+230, z-330)]), x-210, x+210, note="Yarış koltuğu"); s.box("dash", -c.cab[0][0]+90, c.cab[0][0]-90, c.cab[0][1]+240, c.cab[0][1]+330, z-330, z-140, note="Gösterge paneli")
    t = c.part("suit", "sürücü tulumu", suit); t.loft("torso", f"xy({z-330:g})", box2(x-150, x+150, y-110, y+110), f"xy({z-10:g})", box2(x-190, x+190, y-80, y+110), note="Omuzlar")
    h = c.part("helmet", "kask", shell); cone(h, "helmet_low", r*.86, z-20, r, z+70, 8, x, y, "Kask"); cone(h, "helmet_mid", r, z+70, r*.94, z+170, 8, x, y); cone(h, "helmet_top", r*.94, z+170, r*.5, z+245, 8, x, y)
    v = c.part("visor", "vizör ve kask şeridi", stripe); v.box("visor", x-r*.72, x+r*.72, y-r-8, y-r*.4, z+75, z+165, note="Koyu vizör"); v.box("helmet_stripe", x-32, x+32, y-r*.45, y+r*.62, z+150, z+256, note="Kask şeridi")
    c.move("driver_head", ["helmet", "visor"], "swing", (x, y, z-20), (0, 1, 0), 6, .5)
def diffuser(p, w, y0, y1, z0, z1, fins, note="Difüzör"):
    p.px("diffuser", ccw([(y0, z0), (y1, z1), (y1, z1+45), (y0, z0+70)]), -w, w, note=note)
    for i, x in enumerate(fins): p.px("diffuser_fin", ccw([(y0+60, z0-10), (y1+45, z0+40), (y1+45, z1+25), (y0+60, z0+60)]), x-14, x+14, x > 0, "Difüzör kanatçığı" if i == 0 else "")
def pipe(c, name, spots, y0, y1, r, k=8, mir=False):
    q = c.parts.get("pipes") or c.part("pipes", "egzoz", METAL); d = c.parts.get("bores") or c.part("bores", "egzoz içi", BLACK)
    for i, (x, z) in enumerate(spots): coney(q, "exhaust", r*.92, y0, r, y1, x, z, k, "Egzoz ucu" if i == 0 else "", mir); coney(d, "exhaust_bore", r*.7, y1-40, r*.7, y1+6, x, z, k, "Boru içi" if i == 0 else "", mir)
def outlet(c, x0, x1, z0, z1, y0, y1, mir=True):
    """Alçak, geniş dikdörtgen egzoz çıkışı. Arkada yüz gibi durmasın diye ortada iki yuvarlak boru kullanılmaz."""
    q = c.part("pipes", "egzoz", METAL); q.box("exhaust", x0, x1, y0, y1, z0, z1, mir, "Dikdörtgen egzoz çıkışı"); d = c.part("bores", "egzoz içi", BLACK); d.box("exhaust_bore", x0+22, x1-22, y1-40, y1+6, z0+20, z1-20, mir, "Çıkış içi")
def tow(c, x, y, z, front=None, color=YELLOW):
    q = c.part("tow", "çekme halkası", color); hoop(q, "tow_ring", ngon(72, 6, x, z), ngon(38, 6, x, z), y, y+26, "Arka çekme halkası")
    if front: q.box("front_strap", *front, note="Ön çekme kayışı")
def lower(p, D, rear, w=700, y0=-770, y1=770, z1=345, sill=228):
    """Koyu alt gövde: kapı altı bandı ve difüzörün üstünü örten arka alt panel."""
    p.box("lower_side", 780, D+17, y0, y1, sill, z1, True, "Koyu alt gövde"); p.px("lower_rear", ccw(rear), -w, w, note="Koyu arka alt panel")
def mirror(c, color, xi, x0, x1, y0, y1, z0, z1):
    m = c.part("mirrors", "ayna", color); m.box("mirror", x0, x1, y0, y1, z0, z1, True, "Ayna"); m.box("mirror_arm", xi, x0+20, y0+25, y1-20, z0+20, z0+50, True, "Ayna kolu")
def endplates(p, prof, x, t=26, note="Kanat uç levhası"): p.px("end_plate", ccw(prof), x, x+t, True, note)

def wheels(c, r, w, rim, spokes, color):
    """Kar lastiği: iki yana şaşırtmalı iri dişler, dişlerin sırtında metal çiviler. Jant sade ve açık kolludur."""
    c.R = r; N = 12; b, r0, h = 46, r-22, w/2; ng = lambda R, n=N: ngon(R, n)
    t = c.tire = Part(f"{c.title}: çivili lastik", "#2A2C33")
    t.loft("inner_shoulder", f"yz({-h:g})", ng(r0-b), f"yz({-h+b:g})", ng(r0), note="Lastiğin iç omzu"); t.px("tread", ng(r0), -h+b, h-b, note="Yere basan sırt"); t.loft("outer_shoulder", f"yz({h-b:g})", ng(r0), f"yz({h:g})", ng(r0-b), note="Lastiğin dış omzu")
    t.pocket_x_one("rim_seat", ng(rim+16), h, 70, "Jant yuvası")
    q = c.rim = Part(f"{c.title}: jant ve çiviler", color); K = 12
    for i in range(K):   # her diş lastiğin bir düz yüzünün ortasındadır: az üçgen
        a = 2*math.pi*(i+1)/K; s = 1 if i % 2 else -1; e, n = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a)); u = lambda R, d: (R*n[0]+d*e[0], R*n[1]+d*e[1]); x0, x1 = (-24, h-b-4) if s > 0 else (-h+b+4, 24); f = r0*math.cos(math.pi/N)
        t.px("lug", ccw([u(f-20, -78), u(r+4, -62), u(r+4, 62), u(f-20, 78)]), x0, x1, note="İri kar dişi" if i < 2 else "")
        if i % 4 < 2: q.px("stud", ccw([u(r-14, -20), u(r+18, 0), u(r-14, 20)]), s*h*.36-16, s*h*.36+16, note="Metal çivi" if i == 0 else "")
    A, B = ngon(rim+4, 10), ngon(rim*.84, 10)
    for i in range(10): j = (i+1) % 10; q.px("rim_ring", ccw([A[i], A[j], B[j], B[i]]), h-64, h-4, note="Jant çemberi" if i == 0 else "")
    pts = []
    for i in range(spokes):
        a = 2*math.pi*i/spokes
        for da, R in ((-.26*math.pi/spokes, rim*.9), (.26*math.pi/spokes, rim*.9), (math.pi/spokes, rim*.32)): pts.append((R*math.cos(a+da), R*math.sin(a+da)))
    q.px("spokes", pts, h-60, h-18, note="Kalın kollar"); q.px("hub", ngon(66, 6), h-60, h+10, note="Tek bijonlu göbek")
def _pocket_one(s, n, poly, x, depth, note=""):
    n = s.nm(n); s.note(note); s.l += [f"  sketch {n}_plan on yz({x:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
Part.pocket_x_one = _pocket_one
def _disc(s, n, r, z0, z1, y, note=""): return s.pz(n, ngon(r, 12, 0, y), z0, z1, note=note)
Part.cyl8 = _disc   # yatık disk

# ---------- bu dünyaya özgü donanım
def bolted(c, p, f, r, r0, x0, x1, tops=(0, 0), inset=30, floor=300, gap=36):
    """Bağlama çamurluk: ayrı renk parça f; teker boşluğu hem gövdeden hem çamurluktan kesilir."""
    boxflare(c, f, r, r0, x0, x1, tops, inset, floor, gap)
    for y in (-1300, 1300): p.pocket_x("wheel_well", octa(y, r, r+gap), 1150, 462)
def outlet(c, x0, x1, z0, z1, y0, y1):
    """Tek dikdörtgen egzoz çıkışı."""
    q = c.part("pipes", "egzoz", METAL); q.box("exhaust", x0, x1, y0, y1, z0, z1, note="Dikdörtgen egzoz çıkışı"); d = c.part("bores", "egzoz içi", BLACK); d.box("exhaust_bore", x0+22, x1-22, y1-30, y1+6, z0+22, z1-22, note="Çıkış içi")
def flaps(c, color, x0, x1, y, z0, z1):
    """Arka tekerin arkasında sallanan çamur paçalığı."""
    q = c.part("mudflaps", "çamur paçalığı", color); q.box("mudflap", x0, x1, y, y+22, z0, z1, True, "Çamur paçalığı"); c.move("mudflaps", ["mudflaps"], "swing", (0, y+10, z1), (1, 0, 0), 12, 1.6)

def rallycoupe():
    c = Car("rallycoupe", "Buz ralli coupesi"); p = c.part("paint", "boyalı gövde", CRIMSON); D = 835; R = 455
    hood = [(-1930,825),(-800,960)]
    c.body(p, [(-1960,290),(-2040,370),(-2045,700),(-1930,825),(-800,960),(1250,1010),(1840,1030),(1920,960),(1910,470),(1800,300)],
        [(-690,-2060),(690,-2060),(800,-1920),(D,-1000),(D,1800),(800,1930),(-800,1930),(-D,1800),(-D,-1000),(-800,-1920)],
        [(-785,280),(785,280),(D+10,380),(D+10,860),(725,1045),(-725,1045),(-D-10,860),(-D-10,380)], "Kısa, kaslı coupe gövdesi")
    boxflare(c, p, R, 600, 745, 1010, (15, 30), 40)
    c.cabin(p, (735,-760,1620), 950, (595,-210,800), 1490, "Alçalan sırtlı kabin")
    hollow(p, (635,-560,1440), 890, (540,-150,740), 1435, [[(-560,1035),(230,1035),(230,1420),(-190,1420)], [(330,1035),(1080,1035),(700,1420),(330,1420)]], [(-600,1070),(600,1070),(510,1415),(-510,1415)], 1850, 620)
    windscreen(c, [(-655,1010),(655,1010),(555,1440),(-555,1440)], 0)
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-720,-2160),(720,-2160),(930,-1960),(930,-1740),(-930,-1740),(-930,-1960)], 225, 272, note="Ön splitter"); k.box("skirt", 790, 960, -720, 720, 245, 305, True, "Yan etek")
    k.py("grille", [(-640,330),(640,330),(600,560),(-600,560)], -2072, -1980, note="Büyük ön hava girişi"); k.py("rear_panel", [(-770,480),(-790,840),(790,840),(770,480)], 1900, 1950, note="Koyu arka panel")
    p.px("roof_scoop", ccw([(-150,1470),(-170,1610),(60,1620),(270,1485)]), -210, 210, note="Tavan kepçesi"); k.box("scoop_mouth", -175, 175, -180, -140, 1510, 1590, note="Kepçe ağzı")
    for y in (-1430, -1220): k.box("louver", 790, 960, y-50, y+50, 1005, 1040, True, "Çamurluk ızgarası" if y < -1300 else "")
    ribbon(k, "hood_vent", [(-1330,897),(-1010,935)], -330, 330, 14, note="Kaput sıcak hava çıkışı")
    lower(k, D, [(1790,290),(1915,440),(1915,500),(1870,500),(1790,340)], 720, z1=395, sill=280); diffuser(k, 630, 1600, 2010, 260, 385, (130, 350, 570))
    # iki kat kanat: yüksek uç levhalar, gövdeden çıkan iki kalın ayak
    k.px("wing_leg", ccw([(1450,1020),(1700,1680),(1900,1700),(1760,1025)]), 400, 442, True, "Kalın kanat ayağı"); p.px("wing", ccw([(1560,1655),(1590,1712),(2090,1800),(2110,1752)]), -900, 900, note="Üst kanat"); k.px("wing_lower", ccw([(1640,1330),(1655,1368),(2050,1430),(2062,1390)]), -900, 900, note="Alt kanat")
    n0 = c.part("livery", "lacivert livre", NAVY); endplates(n0, [(1530,1230),(1530,1740),(2150,1850),(2150,1500),(1960,1230)], 897, 28)
    n0.px("side_wedge", ccw([(120,395),(720,395),(720,860),(560,860)]), D-4, D+18, True, "Kapı arkasında lacivert kama"); ribbon(n0, "hood_side", hood, 470, 640, mir=True, note="Kaput kenarı"); n0.box("deck_side", 470, 640, 1640, 1830, 1000, 1042, True, "Bagaj kenarı")
    w = c.part("white", "beyaz livre", WHITE); slash(w, "door_plate", D+10, -520, -60, 420, 850, .18, note="Numara plakası"); slash(w, "side_slash", D+18, 10, 80, 420, 850, .35, note="Eğik beyaz şerit"); w.box("roof_plate", -330, 330, 350, 790, 1476, 1506, note="Tavan numara alanı"); w.box("rear_plate", -240, 240, 1940, 1968, 640, 810, note="Arka numara alanı"); w.box("wing_edge", -896, 896, 2092, 2124, 1748, 1802, note="Kanat arka kenarı"); w.box("end_block", 923, 937, 1760, 2060, 1560, 1650, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "3", 300, D+18, -250, 635); roof_no(n, "3", 370, 1506, 570); rear_no(n, "3", 125, 1968, 0, 725)
    pod = c.part("lightpod", "kaput önü ışık rafı", BLACK); pod.px("light_pod", ccw([(-1960,830),(-2050,880),(-2050,1050),(-1880,1070),(-1830,850)]), -520, 520, note="Kaput önü ışık rafı")
    mirror(c, NAVY, 690, 790, 980, -580, -470, 1020, 1120); cage(c, 645, 910, 530, 1432, 560, (1240, 960), color=WHITE); driver(c, 295, 60, 1110, "#E9EDF4", CRIMSON, WHITE, 155)
    s = c.part("stops", "stoplar", STOP); s.py("tail_lamp", ccw([(560,700),(760,570),(772,830),(560,830)]), 1940, 1972, True, "Dış köşede kesik stop"); s.box("third_stop", -260, 260, 2050, 2070, 1396, 1426, note="Alt kanatta üçüncü stop")
    e = c.part("antenna", "telsiz anteni", CARBON); e.box("antenna", 420, 442, 640, 662, 1480, 1980, note="Telsiz anteni"); c.move("antenna", ["antenna"], "swing", (431, 651, 1500), (1, 0, 0), 9, 1.9)
    flaps(c, CRIMSON, 740, 985, 1810, 150, 520); outlet(c, 420, 680, 400, 500, 1840, 2030); tow(c, -480, 1950, 560, (560, 620, -2160, -2030, 290, 420), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(470,620),(790,620),(790,710),(530,710)]), -2064, -1900, True, "Kesik far"); [l.box("pod_lamp", x, x+210, -2072, -2040, 910, 1030, True, "Dikdörtgen etap lambası" if x < 100 else "") for x in (22, 262)]
    wheels(c, R, 310, 285, 5, WHITE); return c

def stagewagon():
    c = Car("stagewagon", "Etap vagonu"); p = c.part("paint", "boyalı gövde", ORANGE); D = 845; R = 460
    hood = [(-1950,850),(-790,975)]
    c.body(p, [(-1980,290),(-2060,380),(-2065,740),(-1950,850),(-790,975),(1500,1015),(2070,1025),(2130,950),(2130,440),(2020,300)],
        [(-700,-2080),(700,-2080),(810,-1950),(D,-1000),(D,1900),(820,2140),(-820,2140),(-D,1900),(-D,-1000),(-810,-1950)],
        [(-795,280),(795,280),(D+10,380),(D+10,870),(740,1045),(-740,1045),(-D-10,870),(-D-10,380)], "Uzun vagon gövdesi")
    boxflare(c, p, R, 595, 755, 1005, (15, 15), 35)
    c.cabin(p, (755,-740,2070), 960, (640,-200,1880), 1510, "Dik arkalı uzun kabin")
    hollow(p, (650,-535,1895), 905, (577,-138,1797), 1453, [[(-540,1045),(190,1045),(190,1440),(-180,1440)], [(290,1045),(1010,1045),(1010,1432),(290,1432)], [(1110,1045),(1830,1045),(1712,1436),(1110,1424)]], [(-620,1085),(620,1085),(550,1435),(-550,1435)], 2200, 1700)
    windscreen(c, [(-675,1020),(675,1020),(595,1460),(-595,1460)], 0)
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-740,-2180),(740,-2180),(920,-1980),(920,-1750),(-920,-1750),(-920,-1980)], 225, 275, note="Ön splitter"); k.box("skirt", 790, 955, -720, 720, 245, 305, True, "Yan etek")
    k.py("grille", [(-660,340),(660,340),(610,590),(-610,590)], -2092, -1990, note="Büyük ön hava girişi"); k.py("rear_panel", [(-790,470),(-805,900),(805,900),(790,470)], 2100, 2156, note="Koyu arka panel")
    k.px("bonnet_scoop", ccw([(-1300,900),(-1320,1040),(-900,1060),(-760,960)]), -260, 260, note="Kaput hava girişi")
    for y in (-1430, -1220): k.box("louver", 800, 950, y-50, y+50, 1005, 1036, True, "Çamurluk ızgarası" if y < -1300 else "")
    lower(k, D, [(2010,290),(2138,440),(2138,490),(2080,490),(2010,340)], 740, z1=395, sill=280); diffuser(k, 640, 1780, 2200, 265, 390, (120, 380))
    k.px("roof_fin", ccw([(1430,1500),(1730,1640),(2010,1680),(1862,1500)]), 480, 512, True, "Tavan yüzgeci"); k.px("roof_fin", ccw([(1430,1500),(1730,1640),(2010,1680),(1862,1500)]), -16, 16)
    k.px("spoiler", ccw([(1690,1605),(1715,1655),(2270,1745),(2290,1700)]), -790, 790, note="Tavan kanadı"); endplates(p, [(1660,1470),(1660,1670),(2310,1790),(2310,1450),(2060,1400)], 789, 27)
    k.px("side_wedge", ccw([(270,395),(720,395),(720,870),(610,870)]), D-4, D+18, True, "Koyu yan kama"); ribbon(k, "hood_stripe", hood, 400, 570, mir=True, note="Kaput şeritleri")
    # tavanda yatık yedek lastik ve askısı
    r = c.part("spare", "tavandaki yedek lastik", "#2A2C33"); r.cyl8("spare_low", 370, 1505, 1540, 380); r.cyl8("spare_high", 400, 1540, 1670, 380)
    w = c.part("white", "beyaz livre", WHITE); w.cyl8("spare_rim", 215, 1660, 1684, 380); slash(w, "door_plate", D+10, -470, 110, 420, 860, .15, note="Numara plakası"); w.box("roof_plate", -360, 360, 860, 1380, 1496, 1526, note="Tavan numara alanı"); w.box("rear_plate", -250, 250, 2146, 2174, 690, 870, note="Arka numara alanı"); w.box("spoiler_edge", -786, 786, 2268, 2302, 1694, 1750, note="Kanat arka kenarı"); w.box("end_block", 813, 827, 1960, 2220, 1560, 1640, True, "Uç levha bloğu")
    q = c.part("strap", "yedek lastik kayışları", YELLOW); q.box("strap", -430, 430, 350, 410, 1668, 1692, note="Bağlama kayışı"); q.box("strap", -30, 30, -40, 800, 1668, 1694)
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "17", 290, D+18, -145, 640); roof_no(n, "17", 420, 1526, 1120); rear_no(n, "17", 130, 2174, 0, 780)
    pod = c.part("lightpod", "tavan önü ışık çubuğu", BLACK); pod.px("light_pod", ccw([(-190,1490),(-260,1540),(-260,1660),(-130,1680),(-60,1500)]), -540, 540, note="Tavan önü ışık çubuğu")
    mirror(c, BLACK, 710, 800, 990, -560, -450, 1030, 1130); cage(c, 660, 920, 570, 1452, 640, (1750, 960), color=METAL); driver(c, 300, 80, 1130, "#23304F", WHITE, ORANGE, 155)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 700, 800, 2146, 2180, 540, 890, True, "Dik köşe stopu"); s.box("third_stop", -330, 330, 2210, 2232, 1655, 1682, note="Kanat altı stop")
    e = c.part("vents", "arka panel yarıkları", METAL); [e.py("rear_slat", ccw([(-640,z),(-330,z),(-330,z+40),(-640,z+40)]), 2150, 2172, False, "Arka soğutma yarığı" if z < 560 else "") for z in (550, 650)]
    flaps(c, WHITE, 750, 985, 1810, 150, 530); outlet(c, -650, -390, 400, 500, 2060, 2250); tow(c, 470, 2156, 455, (560, 620, -2180, -2050, 290, 420), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(460,650),(800,650),(800,750),(460,750)]), -2084, -1920, True, "Dikdörtgen far"); [l.box("pod_lamp", x, x+230, -280, -250, 1555, 1645, True, "Dikdörtgen etap lambası" if x < 100 else "") for x in (20, 280)]
    wheels(c, R, 310, 285, 5, "#EDEFF3"); return c

def studhatch():
    c = Car("studhatch", "Çivili hatch"); p = c.part("paint", "boyalı gövde", ULTRA); D = 815; R = 450
    hood = [(-1830,840),(-880,960)]
    c.body(p, [(-1860,290),(-1930,380),(-1930,720),(-1830,840),(-880,960),(1200,1000),(1700,1000),(1770,920),(1760,520),(1650,310)],
        [(-660,-1945),(660,-1945),(780,-1810),(D,-1000),(D,1640),(780,1780),(-780,1780),(-D,1640),(-D,-1000),(-780,-1810)],
        [(-765,280),(765,280),(D+10,380),(D+10,850),(720,1030),(-720,1030),(-D-10,850),(-D-10,380)], "Kısa, dik gövde")
    boxflare(c, p, R, 590, 725, 1025, (20, 40), 30)
    c.cabin(p, (725,-850,1660), 940, (600,-330,1200), 1500, "Kısa hatch kabini")
    hollow(p, (625,-650,1480), 880, (545,-270,1120), 1445, [[(-640,1025),(330,1025),(330,1430),(-290,1430)], [(440,1025),(1250,1025),(1030,1430),(440,1430)]], [(-590,1070),(590,1070),(510,1425),(-510,1425)], 1800, 960)
    windscreen(c, [(-645,1000),(645,1000),(560,1450),(-560,1450)], -100)
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-680,-2040),(680,-2040),(920,-1850),(920,-1720),(-920,-1720),(-920,-1850)], 225, 272, note="Ön splitter"); k.box("skirt", 770, 970, -720, 720, 245, 305, True, "Yan etek")
    k.py("grille", [(-600,330),(600,330),(560,540),(-560,540)], -1958, -1860, note="Ön hava girişi"); k.py("rear_panel", [(-755,460),(-765,890),(765,890),(755,460)], 1745, 1796, note="Koyu arka panel")
    ribbon(k, "hood_vent", [(-1450,888),(-1130,928)], -380, 380, 14, note="Kaput havalandırması"); k.box("fender_back", 760, 1000, 1700, 1752, 470, 760, True, "Çamurluk arkası")
    lower(k, D, [(1640,300),(1765,450),(1765,500),(1715,500),(1640,350)], 700, z1=395, sill=280); diffuser(k, 610, 1440, 1870, 260, 390, (210, 520))
    # tavandan yükselen kutu kanat: iki yatay yüzey, arada dik yüzgeçler
    k.px("wing_leg", ccw([(780,1480),(1130,1800),(1330,1815),(1180,1480)]), 330, 368, True, "Tavan kanat ayağı"); p.px("wing", ccw([(1090,1780),(1120,1835),(1790,1925),(1810,1878)]), -860, 860, note="Üst kanat yüzeyi"); k.px("wing_lower", ccw([(1190,1590),(1205,1628),(1760,1690),(1772,1652)]), -860, 860, note="Alt kanat yüzeyi")
    [k.px("wing_fin", ccw([(1420,1640),(1420,1840),(1740,1885),(1740,1670)]), x, x+24, True, "Dik yüzgeç" if x < 300 else "") for x in (300,)]
    f = c.part("accent", "sarı livre", FLUO); endplates(f, [(1060,1530),(1060,1860),(1850,1975),(1850,1530)], 857, 28)
    for i, y in enumerate((210, 380, 550)): slash(f, "side_slash", D+10, y, y+90, 400, 850, .35, note="Üçlü eğik şerit" if i == 0 else "")
    ribbon(f, "hood_flash", hood, -640, -440, 13, note="Kaputta tek yana sarı şerit")
    f.box("splitter_edge", -660, 660, -2056, -2032, 230, 268, note="Splitter kenarı")
    w = c.part("white", "beyaz livre", WHITE); slash(w, "door_plate", D+12, -530, 40, 410, 840, .15, note="Numara plakası"); w.box("roof_plate", -340, 340, -170, 450, 1486, 1516, note="Tavan numara alanı"); w.box("rear_plate", -240, 240, 1786, 1814, 690, 870, note="Arka numara alanı"); w.box("wing_edge", -856, 856, 1790, 1824, 1872, 1930, note="Kanat arka kenarı"); w.box("end_block", 883, 897, 1420, 1720, 1690, 1780, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "34", 280, D+20, -215, 625); roof_no(n, "34", 480, 1516, 140); rear_no(n, "34", 130, 1814, 0, 780)
    m = c.part("skid", "ön karter koruması", METAL); m.px("skid_plate", ccw([(-1990,300),(-1960,330),(-1700,215),(-1700,180)]), -360, 360, note="Eğik karter koruması"); f.py("panel_flash", [(-420,520),(-330,520),(-230,660),(-320,660)], 1786, 1812, note="Arka panelde eğik sarı blok")
    pod = c.part("lightpod", "tampon üstü ışık rafı", BLACK); pod.px("light_pod", ccw([(-1840,840),(-1940,880),(-1940,1050),(-1790,1070),(-1740,860)]), -460, 460, note="Ön ışık rafı")
    mirror(c, FLUO, 690, 780, 970, -640, -530, 1000, 1100); cage(c, 640, 900, 540, 1442, 520, (1330, 950), color=FLUO); driver(c, 290, 30, 1110, "#23304F", FLUO, BLACK, 155)
    s = c.part("stops", "stoplar", STOP); s.py("tail_lamp", ccw([(450,850),(745,850),(745,560),(660,560),(660,765),(450,765)]), 1786, 1822, True, "Köşeli stop"); s.box("third_stop", -240, 240, 1762, 1782, 1658, 1686, note="Alt kanatta üçüncü stop")
    flaps(c, FLUO, 745, 1000, 1756, 150, 480); outlet(c, 430, 680, 400, 490, 1690, 1880); tow(c, -540, 1796, 520, (520, 580, -2050, -1920, 290, 410), "#FF6A1E")
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(440,600),(740,600),(760,700),(440,700)]), -1950, -1790, True, "Köşeli far"); l.box("pod_lamp", -430, 430, -1962, -1930, 920, 1020, note="Tek parça ışık çubuğu")
    wheels(c, R, 320, 285, 5, FLUO); return c

def iceproto():
    c = Car("iceproto", "Buz prototipi"); p = c.part("paint", "boyalı gövde", JET); D = 560; R = 445
    c.body(p, [(-1900,250),(-2110,310),(-2140,430),(-1960,560),(-700,810),(200,880),(1400,880),(2040,800),(2080,700),(2060,480),(1940,270)],
        [(-300,-2160),(300,-2160),(420,-1700),(D,-500),(D,1100),(470,2090),(-470,2090),(-D,1100),(-D,-500),(-420,-1700)],
        [(-540,240),(540,240),(D+10,330),(D+10,720),(450,900),(-450,900),(-D-10,720),(-D-10,330)], "Dar burunlu gövde")
    f = c.part("pods", "ayrık çamurluklar", CYAN); bolted(c, p, f, R, 595, 640, 1010, (-20, 20), 45, 330)
    c.cabin(p, (490,-640,960), 790, (330,-170,420), 1260, "Dar kapalı kabin")
    hollow(p, (400,-450,760), 760, (280,-120,370), 1215, [[(-380,900),(140,900),(140,1180),(-140,1180)], [(230,900),(620,900),(410,1180),(230,1180)]], None, 0, 0)
    windscreen(c, [(-430,850),(430,850),(300,1222),(-300,1222)], -60)
    k = c.part("carbon", "siyah parçalar", CARBON)
    k.px("side_pod", ccw([(-560,270),(-420,600),(600,640),(820,300),(700,270)]), 530, 900, True, "Yan soğutma kanalı"); k.box("floor", -930, 930, -700, 760, 225, 272, note="Düz taban")
    k.px("front_wing", ccw([(-2330,235),(-2310,275),(-2020,330),(-1960,330),(-1960,235)]), -985, 985, note="Boydan boya ön kanat"); diffuser(k, 620, 1640, 2220, 235, 430, (110, 330, 550), "Uzun difüzör")
    k.py("rear_panel", [(-430,460),(-440,780),(440,780),(430,460)], 2040, 2100, note="Kuyruk paneli"); k.px("wing_pylon", ccw([(1560,820),(1860,1330),(2010,1350),(1900,800)]), 250, 286, True, "Kanat ayağı")
    [ribbon(k, "engine_slat", [(y, 880), (y+80, 880)], -330, 330, 34, note="Motor kapağı ızgarası" if y < 1050 else "") for y in (1000, 1130, 1260)]
    [k.py("pod_back", ccw([(700,470),(980,470),(980,760),(700,760)]), 1850, 1900, True, "Çamurluk arkası")]
    m = c.part("arms", "salıncaklar", METAL)
    for y in (-1500, -1160, 1140, 1480): m.box("wishbone", 330 if y < 0 else 440, 660, y-26, y+26, 520, 566, True, "Açıkta duran salıncak" if y == -1500 else "")
    k.box("gearbox", -150, 150, 2090, 2190, 400, 545, note="Arkaya taşan şanzıman"); m.box("rear_strut", 440, 640, 1280, 1330, 640, 690, True, "Yatay amortisör")
    k.px("wing", ccw([(1790,1315),(1815,1365),(2290,1440),(2310,1392)]), -965, 965, note="Alçak geniş kanat")
    p.px("spine", ccw([(300,1160),(420,1330),(560,1340),(2240,1330),(2120,780),(1380,860)]), -17, 17, note="Sırt yüzgeci")
    endplates(f, [(1740,1060),(1740,1400),(2350,1500),(2350,1000),(2050,900)], 962, 28); endplates(f, [(-2360,220),(-2360,430),(-1980,470),(-1960,220)], 980, 26, "Ön kanat uç levhası")
    w = c.part("white", "beyaz livre", WHITE); ribbon(w, "nose_stripe", [(-1950,562),(-720,806)], -90, 90, 12, note="Burun şeridi"); [k.box("fender_louver", 720, 940, y-40, y+40, 1010, 1062, True, "Çamurluk ızgarası" if y < 1250 else "") for y in (1210, 1370)]; w.px("pod_plate", ccw([(-330,330),(330,330),(400,585),(-330,560)]), 895, 912, True, "Numara plakası"); w.box("rear_plate", -210, 210, 2092, 2120, 590, 750, note="Arka numara alanı"); w.box("wing_edge", -960, 960, 2288, 2322, 1386, 1444, note="Kanat arka kenarı"); w.px("fin_plate", ccw([(1250,920),(1250,1290),(1800,1290),(1700,900)]), -30, 30, note="Yüzgeç numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "2", 210, 912, 10, 455); rear_no(n, "2", 120, 2120, 0, 670)
    for i, q in enumerate(digits("2", 270)): n.px("fin_number", ccw([(1500+u, 1100+v) for u, v in q]), 20, 42, note="Yüzgeç numarası" if i == 0 else ""); n.px("fin_number", ccw([(1500-u, 1100+v) for u, v in q]), -42, -20)
    a = c.part("accent", "turuncu bloklar", ORANGE); a.box("front_edge", -960, 960, -2346, -2318, 238, 272, note="Ön kanat kenarı"); a.px("pod_intake", ccw([(-575,300),(-440,610),(-400,610),(-535,300)]), 580, 860, True, "Soğutma ağzı"); a.box("end_block", 988, 1002, 1900, 2200, 1200, 1290, True, "Uç levha bloğu")
    v = c.part("mirrors", "ayna", ORANGE); v.box("mirror", 520, 690, -420, -330, 960, 1050, True, "Ayna"); v.box("mirror_arm", 420, 560, -385, -355, 900, 985, True)
    cage(c, 400, 790, 262, 1185, 385, None, color=METAL, b=40); driver(c, 0, 60, 930, "#E9EDF4", ORANGE, BLACK, 140)
    s = c.part("stops", "stoplar", STOP); [s.box("tail_slat", 740, 940, 1890, 1926, z, z+46, True, "Çamurlukta yatay stop dilimi" if z < 560 else "") for z in (530, 620, 700)]
    b = c.part("rain", "kar ışığı", STOP); b.box("rain_light", -60, 60, 2322, 2346, 1392, 1440, note="Kanat ortasında yanıp sönen kar ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2334, 1416), (0, 1, 0), .15, 2.2)
    # yan egzoz
    q = c.part("pipes", "yan egzoz", METAL); q.px("side_pipe", ccw([(560,420),(560,520),(900,560),(900,460)]), 780, 960, True, "Yan dikdörtgen egzoz"); u = c.part("bores", "egzoz içi", BLACK); u.box("pipe_mouth", 800, 940, 885, 906, 478, 542, True, "Egzoz ağzı")
    tow(c, -330, 2100, 520, None, YELLOW); l = c.part("lamps", "farlar", LAMP); l.px("headlamp", ccw([(-1880,560),(-1860,700),(-1800,790),(-1770,560)]), 690, 960, True, "Çamurluk önünde dikdörtgen far"); l.box("nose_lamp", -200, 200, -2150, -2110, 400, 440, note="Burun ışık çubuğu")
    wheels(c, R, 320, 285, 6, WHITE); return c

def reartail():
    c = Car("reartail", "Arkadan motorlu coupe"); p = c.part("paint", "boyalı gövde", VIOLET); D = 790; R = 455
    hood = [(-1890,730),(-930,900)]
    c.body(p, [(-1880,280),(-1990,360),(-2000,620),(-1890,730),(-930,900),(900,980),(1700,930),(2050,800),(2080,700),(2060,480),(1900,310)],
        [(-560,-2010),(560,-2010),(720,-1860),(D,-1000),(D,1500),(740,2090),(-740,2090),(-D,1500),(-D,-1000),(-720,-1860)],
        [(-740,270),(740,270),(D+10,370),(D+10,800),(640,990),(-640,990),(-D-10,800),(-D-10,370)], "Alçak burunlu, kuyruğa akan gövde")
    boxflare(c, p, R, 600, 700, 1035, (0, 40), 45)
    c.cabin(p, (700,-790,1560), 890, (530,-250,480), 1450, "Tavandan kuyruğa inen kabin")
    hollow(p, (600,-590,1000), 850, (475,-195,430), 1395, [[(-600,985),(230,985),(230,1380),(-230,1380)], [(330,985),(980,985),(560,1380),(330,1380)]], None, 0, 0)
    windscreen(c, [(-615,945),(615,945),(485,1402),(-485,1402)], -80)
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-600,-2110),(600,-2110),(900,-1880),(900,-1730),(-900,-1730),(-900,-1880)], 215, 262, note="Ön splitter"); k.box("skirt", 750, 960, -720, 720, 235, 295, True, "Yan etek")
    k.py("grille", [(-520,320),(520,320),(480,470),(-480,470)], -2022, -1920, note="Alçak ön hava girişi"); k.py("rear_panel", [(-710,470),(-730,770),(730,770),(710,470)], 2030, 2094, note="Koyu arka panel")
    Z = lambda y: 1450-(y-480)*.5185   # kabinin arka eğimi
    [k.px("rear_slat", ccw([(y,Z(y)-10),(y+20,Z(y)+42),(y+130,Z(y)+18),(y+130,Z(y+130)-10)]), -400, 400, note="Arka cam panjuru" if y < 700 else "") for y in (640, 800, 960, 1120, 1280)]
    k.px("side_intake", ccw([(620,560),(760,830),(960,830),(960,560)]), 770, 840, True, "Motor hava girişi"); lower(k, D, [(1890,300),(2060,470),(2060,520),(2010,520),(1890,350)], 690, z1=385, sill=270); diffuser(k, 600, 1740, 2150, 250, 380, (120, 330, 540))
    ribbon(k, "nose_vent", [(-1640,774),(-1330,829)], -360, 360, 14, note="Burun hava çıkışı"); k.box("louver", 780, 960, 1210, 1390, 1040, 1072, True, "Arka çamurluk ızgarası")
    # kuyruk: motor kapağından yükselen kalın spoyler, üstünde kanat
    p.px("tail_base", ccw([(1480,900),(1640,1090),(2160,1190),(2190,1130),(2040,780)]), -620, 620, note="Kuyruk spoyleri"); k.px("wing_leg", ccw([(1700,1090),(1840,1500),(2000,1520),(1950,1130)]), 440, 476, True, "Kanat ayağı"); a = c.part("accent", "turuncu livre", AMBER); a.px("wing", ccw([(1720,1470),(1750,1525),(2260,1610),(2280,1562)]), -890, 890, note="Turuncu kanat")
    endplates(k, [(1680,1350),(1680,1560),(2320,1670),(2320,1350)], 887, 28); a.box("tail_edge", -618, 618, 2162, 2204, 1128, 1186, note="Spoyler dudağı"); a.px("side_wedge", ccw([(-720,390),(560,390),(560,470),(-720,640)]), D-4, D+17, True, "Yan kama şerit"); ribbon(a, "hood_stripe", hood, -470, -250, 12, note="Burunda tek yana şerit")
    w = c.part("white", "beyaz livre", WHITE); slash(w, "door_plate", D+12, -420, 120, 400, 800, .15, note="Numara plakası"); w.box("roof_plate", -330, 330, -150, 430, 1438, 1466, note="Tavan numara alanı"); w.box("rear_plate", -230, 230, 2084, 2112, 580, 750, note="Arka numara alanı"); ribbon(w, "hood_band", hood, -230, -190, 12, note="İnce beyaz şerit"); w.box("end_block", 913, 927, 1900, 2180, 1440, 1520, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "70", 260, D+20, -120, 600); roof_no(n, "70", 440, 1466, 140); rear_no(n, "70", 125, 2112, 0, 665)
    e = c.part("engine", "açıkta kalan motor", METAL); e.box("turbo_box", -640, -330, 2070, 2150, 500, 720, note="Arkada görünen soğutucu"); [k.box("cooler_bar", x, x+18, 2140, 2160, 500, 720, note="Soğutucu çubuğu" if x < -560 else "") for x in (-580, -500, -420)]
    pod = c.part("lightpod", "burun ışık rafı", BLACK); pod.px("light_pod", ccw([(-1880,725),(-1970,770),(-1970,930),(-1810,950),(-1760,750)]), -420, 420, note="Burun üstü ışık rafı")
    mirror(c, AMBER, 640, 740, 920, -600, -500, 960, 1060); cage(c, 610, 870, 465, 1392, 420, None, color=AMBER); driver(c, 260, 20, 1060, "#E9EDF4", WHITE, VIOLET, 148)
    s = c.part("stops", "stoplar", STOP); s.box("tail_bar", -700, 700, 2070, 2106, 790, 832, note="Boydan boya ince stop"); s.box("third_stop", -250, 250, 2262, 2284, 1520, 1550, note="Kanat altı stop")
    flaps(c, AMBER, 745, 1010, 1810, 150, 520); outlet(c, 380, 640, 390, 490, 2000, 2200); tow(c, 480, 2094, 640, (460, 520, -2110, -1990, 280, 400), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(420,560),(700,560),(690,640),(480,640)]), -2010, -1840, True, "Eğik kesik far"); l.box("pod_lamp", -390, 390, -1992, -1960, 810, 900, note="Tek parça ışık çubuğu")
    wheels(c, R, 325, 285, 5, AMBER); return c

ALL = [rallycoupe, stagewagon, studhatch, iceproto, reartail]
