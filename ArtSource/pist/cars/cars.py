"""Yarış Pisti araçları: tıknaz ama ciddi beş yarış aracı (tarz pilotu). mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Ortak yarış donanımı işlevleri (kafes, sürücü, kanat, difüzör, egzoz, numara) başka dünyaların cars.py dosyalarına kopyalanabilir.
Kamera arkadan bakar: arka panel, difüzör, kanat, stop ve egzoz en çok ayrıntıyı alır. Kabin gerçekten oyuktur; yan ve arka açıklıktan kafes ile kasklı sürücü görünür."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
RED, WHITE, YELLOW, BLUE, GREEN, ORANGE = "#E23C2E", "#F4F6FA", "#FFC928", "#2458C9", "#1C7F4C", "#FF7A1C"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, GOLD = "#23262E", "#363B46", "#1E2A40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#C99A3C"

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
    """Yarış jantı: açık kollu; kolların arasından koyu lastik içi görünür."""
    c.wheels(r=r, w=w, rim_r=rim, spokes=spokes, rim_color=color); h = w/2; q = c.rim = Part(f"{c.title}: jant", color); A, B = ngon(rim+6, 12), ngon(rim*.85, 12)
    for i in range(12): j = (i+1) % 12; q.px("rim_ring", ccw([A[i], A[j], B[j], B[i]]), h-66, h-4, note="Jant çemberi" if i == 0 else "")
    pts = []
    for i in range(spokes):
        a = 2*math.pi*i/spokes
        for da, R in ((-.24*math.pi/spokes, rim*.92), (.24*math.pi/spokes, rim*.92), (math.pi/spokes, rim*.30)): pts.append((R*math.cos(a+da), R*math.sin(a+da)))
    q.px("spokes", pts, h-62, h-18, note="İnce kollar"); q.px("hub", ngon(62, 6), h-62, h+10, note="Tek bijonlu göbek")

def gt():
    c = Car("gt", "GT coupe"); p = c.part("paint", "boyalı gövde", RED); D = 850; R = 445
    top = [(-1900,700),(-700,890),(-250,925)]; deck = [(1300,965),(2010,985)]
    c.body(p, [(-2060,240),(-2140,320),(-2120,520),(-1900,700),(-700,890),(-200,925),(1300,965),(2020,985),(2085,930),(2085,520),(1990,330),(1900,240)],
        [(-560,-2160),(560,-2160),(810,-1900),(D,-1000),(D,1900),(790,2110),(-790,2110),(-D,1900),(-D,-1000),(-810,-1900)],
        [(-790,230),(790,230),(D+10,330),(D+10,770),(690,990),(-690,990),(-D-10,770),(-D-10,330)], "Uzun kaputlu alçak gövde")
    boxflare(c, p, R, 590, 740, 1010, (-20, 45))
    c.cabin(p, (700,-640,1400), 890, (530,-60,760), 1335, "Arkaya akan kabin")
    hollow(p, (630,-420,1230), 840, (470,-10,700), 1285, [[(-440,960),(300,960),(300,1275),(-70,1275)], [(395,960),(1060,960),(700,1275),(395,1275)]], [(-560,1000),(560,1000),(455,1270),(-455,1270)], 1700, 500)
    windscreen(c, [(-610,945),(610,945),(490,1290),(-490,1290)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-600,-2260),(600,-2260),(930,-1960),(930,-1720),(-930,-1720),(-930,-1960)], 175, 215, note="Ön splitter"); k.box("skirt", 790, 975, -740, 740, 190, 245, True, "Yan etek")
    k.px("canard", ccw([(-2070,420),(-1830,560),(-1830,585),(-2070,450)]), 790, 930, True, "Ön kanatçık"); k.py("grille", [(-520,300),(520,300),(440,500),(-440,500)], -2160, -2050, note="Ön hava girişi")
    k.py("rear_panel", [(-760,470),(-790,840),(-740,900),(740,900),(790,840),(760,470)], 2050, 2112, note="Koyu arka panel")
    for y in (-1480, -1300, -1120): k.box("louver", 775, 950, y-45, y+45, 900, 990, True, "Çamurluk ızgarası" if y == -1480 else "")
    for x in (290, 480): k.px("hood_vent", ccw([(-1330,798),(-1080,838),(-1080,858),(-1330,818)]), x-75, x+75, True, "Kaput havalandırması" if x < 400 else "")
    k.box("side_exit", 838, 866, -640, -480, 330, 720, True, "Çamurluk arkası çıkış")
    lower(k, D, [(1885,228),(1995,318),(2100,520),(2050,520),(1890,320)], 730)
    diffuser(k, 660, 1700, 2170, 215, 400, (140, 360, 600)); k.px("swan_neck", ccw([(1640,900),(1880,1545),(1960,1545),(1820,900)]), 340, 372, True, "Kuğu boynu kanat ayağı")
    k.px("wing", ccw([(1770,1490),(1800,1530),(2080,1560),(2080,1525)]), -930, 930, note="Ana kanat")
    f = c.part("flap", "kanat flabı", WHITE); f.px("flap", ccw([(2070,1555),(2075,1590),(2260,1670),(2270,1640)]), -925, 925, note="Ayarlı üst flap"); c.move("wing_flap", ["flap"], "swing", (0, 2075, 1570), (1, 0, 0), 7, .5)
    endplates(p, [(1730,1390),(1730,1575),(2290,1700),(2290,1390)], 928)
    w = c.part("livery", "beyaz livre", WHITE)
    ribbon(w, "hood_stripe", top, -190, 190, note="Kaput şeridi"); ribbon(w, "deck_stripe", [(1420,969),(2010,985)], -190, 190, note="Arka kaput şeridi"); w.box("roof_stripe", -330, 330, -50, 750, 1320, 1343, note="Tavan alanı"); w.box("rear_plate", -165, 165, 2090, 2128, 620, 850, note="Arka numara plakası")
    slash(w, "door_plate", D+10, -420, 90, 350, 750, .3, note="Numara plakası"); slash(w, "door_slash", D+10, 250, 330, 330, 770, .7, note="Eğik şerit"); slash(w, "door_slash", D+10, 400, 440, 330, 770, .7)
    y = c.part("accent", "sarı bloklar", YELLOW); slash(y, "sponsor", D+10, 520, 690, 350, 430, .3, note="Sponsor bloğu"); y.box("end_sponsor", 950, 962, 1830, 2130, 1450, 1530, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "7", 320, D+18, -105, 550); roof_no(n, "7", 540, 1343, 350); rear_no(n, "7", 175, 2128, 0, 735)
    mirror(c, WHITE, 640, 760, 940, -400, -310, 960, 1050)
    cage(c, 610, 860, 465, 1282, 470, (1130, 900)); driver(c, 270, 90, 1010, "#2B3040", WHITE, RED)
    s = c.part("stops", "stoplar", STOP); s.py("tail_lamp", ccw([(330,770),(760,770),(775,600),(700,600),(690,705),(330,705)]), 2095, 2135, True, "Köşeli stop")
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -140, 140, 2040, 2102, 922, 956, note="Kaput dudağında ince yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2070, 939), (0, 1, 0), .2, 2)
    outlet(c, 400, 660, 452, 545, 2020, 2195); tow(c, -270, 2105, 535, (420, 480, -2230, -2100, 240, 380))
    l = c.part("lamps", "farlar", LAMP); l.loft("headlamp", "xz(1880)", ccw([(520,600),(770,600),(790,680),(560,680)]), "xz(2100)", ccw([(460,470),(710,470),(730,550),(500,550)]), True, "Çekik far")
    wheels(c, R, 310, 300, 5, SILVER); return c

def touring():
    c = Car("touring", "Touring sedan"); p = c.part("paint", "boyalı gövde", BLUE); D = 850; R = 440
    c.body(p, [(-2030,240),(-2100,320),(-2090,760),(-1980,850),(-800,950),(1400,1010),(2010,1020),(2065,970),(2065,420),(1960,240)],
        [(-700,-2110),(700,-2110),(830,-1950),(D,-1000),(D,1900),(820,2075),(-820,2075),(-D,1900),(-D,-1000),(-830,-1950)],
        [(-790,230),(790,230),(D+10,330),(D+10,850),(730,1025),(-730,1025),(-D-10,850),(-D-10,330)], "Üç hacimli dik gövde")
    boxflare(c, p, R, 600, 750, 1015, (10, 20), 25)
    c.cabin(p, (740,-800,1430), 945, (600,-260,960), 1470, "Yüksek sedan kabini")
    hollow(p, (640,-600,1290), 890, (540,-200,900), 1415, [[(-610,1020),(150,1020),(150,1400),(-230,1400)], [(240,1020),(880,1020),(880,1400),(240,1400)]], [(-610,1050),(610,1050),(520,1395),(-520,1395)], 1700, 700)
    windscreen(c, [(-660,1000),(660,1000),(560,1420),(-560,1420)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-760,-2200),(760,-2200),(940,-2000),(940,-1740),(-940,-1740),(-940,-2000)], 175, 220, note="Ön splitter"); k.box("skirt", 790, 980, -740, 740, 185, 245, True, "Yan etek")
    k.py("grille", [(-560,560),(-520,740),(520,740),(560,560)], -2112, -2000, note="Üst ızgara"); k.py("intake", [(-640,290),(-560,470),(560,470),(640,290)], -2112, -2000, note="Alt hava girişi")
    k.py("rear_panel", [(-790,440),(-810,700),(810,700),(790,440)], 2030, 2090, note="Koyu tampon bölümü")
    for y in (-1420, -1240): k.box("louver", 790, 960, y-50, y+50, 920, 1016, True, "Çamurluk ızgarası" if y < -1300 else "")
    k.px("hood_vent", ccw([(-1500,882),(-1150,915),(-1150,938),(-1500,905)]), 250, 560, True, "Kaput havalandırması"); k.box("side_exit", 838, 866, -650, -520, 330, 640, True, "Çamurluk arkası çıkış")
    lower(k, D, [(1950,228),(2080,415),(2080,470),(2030,470),(1940,300)], 760)
    diffuser(k, 680, 1740, 2140, 215, 380, (0, 230, 460, 660)); k.px("wing_strut", ccw([(1700,990),(1780,1330),(1900,1330),(1900,990)]), 520, 555, True, "Kanat ayağı")
    k.px("wing", ccw([(1690,1310),(1720,1350),(2090,1420),(2100,1390)]), -860, 860, note="Bagaj kanadı"); k.box("roof_vent", -170, 170, -120, 60, 1460, 1530, note="Tavan hava girişi")
    endplates(p, [(1650,1200),(1650,1390),(2130,1470),(2130,1200)], 856)
    g = c.part("gurney", "kanat dudağı", YELLOW); g.px("gurney", ccw([(2060,1405),(2060,1455),(2110,1465),(2110,1405)]), -858, 858, note="Sarı kanat dudağı"); g.box("splitter_edge", -740, 740, -2215, -2190, 180, 215, note="Splitter kenarı"); slash(g, "door_slash", D+10, 420, 520, 330, 860, .5, note="Eğik sarı şerit"); g.box("end_sponsor", 878, 890, 1720, 2000, 1255, 1335, True, "Uç levha bloğu")
    w = c.part("livery", "beyaz livre", WHITE)
    w.px("belt", ccw([(-690,650),(300,650),(700,860),(-690,860)]), D-4, D+18, True, "Kapı üstü beyaz bölüm"); slash(w, "door_plate", D+10, -350, 170, 370, 700, .25, note="Numara plakası")
    ribbon(w, "hood_side", [(-1970,850),(-800,950)], 590, 700, mir=True, note="Kaput kenar şeridi"); ribbon(w, "deck_side", [(1450,1011),(2000,1020)], 590, 700, mir=True, note="Bagaj kenar şeridi"); w.pz("roof_panel", [(-590,-230),(-250,-230),(590,930),(-590,930)], 1455, 1479, note="Tavanda keskin beyaz üçgen"); w.box("rear_plate", -200, 200, 2070, 2108, 540, 690, note="Arka numara plakası")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "21", 270, D+18, -50, 535); roof_no(n, "21", 480, 1479, 560, 150); rear_no(n, "21", 112, 2108, 0, 615); 
    mirror(c, YELLOW, 690, 790, 980, -560, -450, 1010, 1110)
    cage(c, 650, 900, 535, 1412, 620, (1220, 930)); driver(c, 300, 60, 1100, "#E9EDF4", YELLOW, BLACK, 155)
    s = c.part("stops", "stoplar", STOP); s.py("tail_lamp", ccw([(500,850),(500,930),(820,930),(820,730),(730,730),(730,850)]), 2050, 2105, True, "L stop"); s.box("third_stop", -260, 260, 2058, 2085, 950, 985, note="Üçüncü stop")
    a = c.part("antenna", "telsiz anteni", CARBON); a.box("antenna", -455, -435, 700, 720, 1440, 1880, note="Telsiz anteni"); c.move("antenna", ["antenna"], "swing", (-445, 710, 1470), (1, 0, 0), 9, 1.8)
    outlet(c, -680, -360, 448, 540, 2020, 2185, False); tow(c, 420, 2088, 560, (-600, -540, -2190, -2060, 230, 370), RED)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(580,600),(800,640),(800,760),(600,740)]), -2100, -1900, True, "Köşeli far"); l.box("fog_lamp", 660, 760, -2105, -2000, 380, 470, True, "Sis farı")
    wheels(c, R, 310, 300, 6, WHITE); return c

def prototype():
    c = Car("prototype", "Uzun kuyruk prototip"); p = c.part("paint", "boyalı gövde", WHITE); R = 440
    c.body(p, [(-2040,220),(-2150,290),(-2140,360),(-1700,520),(-900,650),(1200,700),(2150,680),(2230,640),(2230,480),(2050,220)],
        [(-640,-2190),(640,-2190),(880,-1950),(880,-800),(800,-500),(800,400),(900,700),(900,2200),(-900,2200),(-900,700),(-800,400),(-800,-500),(-880,-800),(-880,-1950)],
        [(-900,215),(900,215),(920,300),(920,620),(800,720),(-800,720),(-920,620),(-920,300)], "Alçak, yayvan prototip gövdesi")
    p.px("front_pod", ccw([(-2150,250),(-2170,430),(-1900,760),(-1560,925),(-1050,925),(-560,680),(-480,300)]), 560, 985, True, "Yükselen ön çamurluk")
    p.px("rear_pod", ccw([(420,250),(420,560),(900,890),(1200,965),(1700,960),(2260,850),(2260,420),(2050,250)]), 590, 1000, True, "Kuyruğa uzanan arka çamurluk")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, R, R+36), 1150, 560, "Teker boşluğu" if i == 0 else "")
    c.cabin(p, (450,-820,1350), 640, (270,-220,420), 1190, "Damla kabin")
    hollow(p, (385,-560,560), 700, (215,-150,370), 1140, [[(-470,800),(330,800),(330,1120),(-190,1120)]], None, 0, 0)
    windscreen(c, [(-385,730),(385,730),(262,1150),(-262,1150)], -60)
    p.px("engine_cover", ccw([(340,700),(340,1185),(480,1185),(1500,860),(2100,700)]), -230, 230, note="Motor kapağı")
    o = c.part("accent", "turuncu livre", ORANGE)
    o.px("shark_fin", ccw([(620,1000),(1080,1290),(2080,1290),(2060,660),(1500,700)]), -20, 20, note="Sırt yüzgeci")
    o.px("pod_stripe", ccw([(-1900,772),(-1560,937),(-1050,937),(-560,692),(-560,640),(-1050,880),(-1560,880),(-1900,710)]), 700, 840, True, "Ön çamurluk şeridi"); o.px("tail_stripe", ccw([(900,902),(1200,977),(1700,972),(2250,864),(2250,800),(1700,910),(1200,910),(900,840)]), 700, 840, True, "Arka çamurluk şeridi")
    ribbon(o, "nose_stripe", [(-2130,363),(-1700,520),(-900,650)], -130, 130, note="Burun şeridi"); o.px("side_slash", ccw([(-420,260),(-250,260),(120,620),(-50,620)]), 780, 812, True, "Yan eğik şerit")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-700,-2300),(700,-2300),(985,-2100),(985,-1760),(-985,-1760),(-985,-2100)], 165, 210, note="Ön splitter"); k.box("floor_edge", 780, 975, -560, 560, 180, 235, True, "Taban kenarı")
    k.px("side_intake", ccw([(150,430),(300,680),(430,680),(430,430)]), 560, 830, True, "Yan hava girişi"); k.box("roof_intake", -120, 120, -40, 380, 1180, 1290, note="Tavan hava girişi")
    for y in (-1480, -1300, -1120): k.box("louver", 610, 690, y-50, y+50, 900, 940, True, "Teker üstü ızgarası" if y == -1480 else "")
    k.py("rear_panel", [(-880,400),(-880,640),(-590,700),(590,700),(880,640),(880,400)], 2200, 2262, note="Açık koyu arka bölüm")
    k.px("lower_rear", ccw([(2035,208),(2245,478),(2245,560),(2180,560),(2000,300)]), -860, 860, note="Koyu arka alt panel")
    k.px("lower_pod", ccw([(2030,222),(2274,415),(2274,470),(2200,470),(2010,300)]), 588, 985, True, "Koyu çamurluk altı")
    diffuser(k, 780, 1720, 2360, 210, 440, (0, 200, 400, 600, 770), "Dev difüzör"); k.px("wing_pylon", ccw([(1900,660),(2060,1150),(2180,1150),(2160,660)]), 300, 334, True, "Kanat ayağı")
    k.px("wing", ccw([(2020,1130),(2040,1170),(2300,1210),(2310,1180)]), -985, 985, note="Boydan boya kanat")
    f = c.part("flap", "kanat flabı", ORANGE); f.px("flap", ccw([(2300,1205),(2300,1240),(2450,1320),(2465,1290)]), -980, 980, note="Açılan flap"); c.move("wing_flap", ["flap"], "swing", (0, 2305, 1215), (1, 0, 0), 9, .45)
    k.px("end_plate", ccw([(1980,840),(1980,1240),(2480,1350),(2480,700),(2240,640)]), 982, 1008, True, "Uzun uç levha")
    n = c.part("number", "yarış numarası", BLACK)
    for i, q in enumerate(digits("3", 330)):
        n.px("fin_number", ccw([(1640+u, 1060+v) for u, v in q]), 10, 34, note="Yüzgeç numarası" if i == 0 else ""); n.px("fin_number", ccw([(1640-u, 1060+v) for u, v in q]), -34, -10)
    w = c.part("plate", "numara plakaları", YELLOW)
    q = c.part("rear_plate", "arka numara plakası", "#F4F6FA"); q.box("rear_plate", -165, 165, 2240, 2280, 500, 672, note="Arka numara plakası"); rear_no(n, "3", 125, 2280, 0, 586); w.px("side_plate", ccw([(560,470),(620,640),(800,640),(740,470)]), 985, 1012, True, "Yan plaka"); w.box("end_sponsor", 1004, 1018, 2080, 2400, 900, 1010, True, "Uç levha bloğu")
    m = c.part("mirrors", "ayna", ORANGE); m.box("mirror", 700, 860, -1090, -1000, 900, 1020, True, "Çamurluk aynası")
    driver(c, 0, 0, 870, "#2B3040", ORANGE, BLACK, 145)
    s = c.part("stops", "stoplar", STOP); s.box("tail_blade", 900, 960, 2240, 2290, 460, 830, True, "Dik stop bıçağı"); s.box("tail_bar", 640, 900, 2240, 2285, 770, 830, True, "Üst stop kolu")
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -30, 30, 2045, 2105, 760, 1060, note="Yüzgeç arkasında dik yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2080, 910), (0, 1, 0), .2, 2)
    outlet(c, 400, 700, 482, 575, 2150, 2330); tow(c, -290, 2262, 560, (-60, 0, -2330, -2200, 215, 330), YELLOW)
    l = c.part("lamps", "farlar", LAMP)
    for z in (420, 540): l.py("headlamp", ccw([(620,z),(930,z+30),(930,z+100),(650,z+80)]), -2180+(z-420)*.6, -1800, True, "Kat kat far" if z == 420 else "")
    wheels(c, R, 310, 300, 7, ORANGE); return c

def cuphatch():
    c = Car("cuphatch", "Kupa hatchback"); p = c.part("paint", "boyalı gövde", YELLOW); D = 840; R = 435
    c.body(p, [(-1920,240),(-1990,330),(-1975,760),(-1850,860),(-900,970),(1500,1030),(1880,1030),(1945,960),(1945,430),(1850,240)],
        [(-620,-2000),(620,-2000),(790,-1850),(D,-1000),(D,1800),(790,1950),(-790,1950),(-D,1800),(-D,-1000),(-790,-1850)],
        [(-780,230),(780,230),(D+10,330),(D+10,860),(740,1035),(-740,1035),(-D-10,860),(-D-10,330)], "Kısa, güdük kupa gövdesi")
    boxflare(c, p, R, 585, 740, 1010, (20, 20), 30)
    c.cabin(p, (750,-960,1900), 960, (620,-420,1560), 1570, "Dik arkalı yüksek kabin")
    hollow(p, (640,-740,1780), 900, (560,-360,1480), 1515, [[(-740,1040),(200,1040),(200,1490),(-370,1490)], [(300,1040),(1180,1040),(1180,1330),(1000,1490),(300,1490)]], [(-610,1090),(610,1090),(530,1470),(-530,1470)], 2100, 1200)
    windscreen(c, [(-670,1010),(670,1010),(575,1515),(-575,1515)], -100)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-660,-2090),(660,-2090),(925,-1900),(925,-1720),(-925,-1720),(-925,-1900)], 175, 220, note="Ön splitter"); k.box("skirt", 780, 975, -740, 740, 185, 245, True, "Yan etek")
    k.py("grille", [(-600,300),(-660,640),(660,640),(600,300)], -2002, -1900, note="Büyük ön ızgara"); k.px("roof_scoop", ccw([(-150,1560),(-150,1680),(-60,1690),(420,1575)]), -130, 130, note="Tavan kepçesi")
    k.py("rear_panel", [(-770,330),(-770,620),(770,620),(770,330)], 1900, 1975, note="Koyu tampon"); k.px("hood_vent", ccw([(-1540,892),(-1200,932),(-1200,956),(-1540,916)]), -330, 330, note="Kaput havalandırması")
    lower(k, D, [(1840,228),(1960,420),(1960,470),(1900,470),(1840,300)], 730)
    diffuser(k, 640, 1650, 2030, 215, 330, (0, 260, 520))
    k.px("roof_wing", ccw([(1480,1590),(1500,1650),(2070,1720),(2085,1680)]), -760, 760, note="Tavan kanadı"); k.px("wing_leg", ccw([(1500,1540),(1540,1660),(1700,1670),(1640,1540)]), 380, 412, True, "Kanat ayağı")
    k.box("c_pillar_vent", 690, 760, 1330, 1550, 1090, 1180, True, "Arka direk çıkışı")
    endplates(p, [(1440,1530),(1440,1690),(2120,1780),(2120,1580),(1900,1530)], 756)
    b2 = c.part("livery", "siyah livre", CARBON); w = c.part("plate", "beyaz livre", WHITE)
    b2.px("rear_quarter", ccw([(330,325),(760,325),(760,860),(560,860)]), D-4, D+19, True, "Eğik siyah arka bölüm"); slash(b2, "door_slash", D+10, 100, 170, 330, 860, .43, note="Eğik siyah şerit"); ribbon(b2, "hood_stripe", [(-1840,862),(-900,970)], 420, 560, mir=True, note="Kaput şeritleri")
    b2.box("roof_side", 420, 560, -380, 1470, 1555, 1580, True, "Tavan şeritleri")
    slash(w, "door_plate", D+10, -520, -20, 360, 800, .18, note="Numara plakası"); w.box("roof_plate", -300, 300, 480, 1240, 1555, 1582, note="Tavan numara alanı"); w.box("hatch_plate", -330, 330, 1935, 1966, 700, 940, note="Bagaj numara alanı"); w.box("end_sponsor", 780, 792, 1560, 1960, 1610, 1690, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "14", 290, D+18, -235, 580); roof_no(n, "14", 520, 1582, 860); rear_no(n, "14", 190, 1966, 0, 820)
    r = c.part("accent", "kırmızı bloklar", RED); r.box("splitter_edge", -640, 640, -2105, -2080, 180, 215, note="Splitter kenarı"); slash(r, "sponsor", D+19, 470, 640, 360, 440, .43, note="Sponsor bloğu"); r.box("skirt_edge", 965, 985, -700, 700, 195, 235, True, "Etek kenarı")
    mirror(c, RED, 700, 780, 970, -720, -610, 1030, 1140)
    cage(c, 660, 910, 555, 1512, 700, (1560, 960), color=RED); driver(c, 300, 60, 1160, "#2B3040", RED, WHITE, 160)
    s = c.part("stops", "stoplar", STOP); s.py("tail_lamp", ccw([(560,680),(780,680),(780,1010),(690,1010),(690,770),(560,770)]), 1930, 1978, True, "Dik köşeli stop"); s.box("third_stop", -240, 240, 2068, 2096, 1690, 1722, note="Kanattaki üçüncü stop")
    a = c.part("antenna", "telsiz anteni", CARBON); a.box("antenna", -500, -480, 1290, 1310, 1550, 1960, note="Telsiz anteni"); c.move("antenna", ["antenna"], "swing", (-490, 1300, 1570), (1, 0, 0), 10, 2)
    outlet(c, 430, 690, 385, 478, 1880, 2065); tow(c, -300, 1978, 545, (480, 540, -2080, -1960, 230, 370), RED)
    l = c.part("lamps", "farlar", LAMP); l.loft("headlamp", "xz(1780)", ccw([(560,690),(800,690),(810,810),(590,810)]), "xz(1995)", ccw([(480,665),(720,665),(730,785),(510,785)]), True, "Köşeli far")
    wheels(c, R, 310, 295, 5, WHITE); return c

def muscle():
    c = Car("muscle", "Kaslı GT"); p = c.part("paint", "boyalı gövde", GREEN); D = 860; R = 445
    top = [(-2020,890),(-700,1010)]
    c.body(p, [(-2070,250),(-2140,340),(-2175,820),(-2030,890),(-700,1010),(1400,1060),(2040,1090),(2120,1050),(2090,420),(1980,250)],
        [(-760,-2190),(760,-2190),(860,-1980),(D,-1000),(D,1900),(840,2130),(-840,2130),(-D,1900),(-D,-1000),(-860,-1980)],
        [(-800,240),(800,240),(D+10,340),(D+10,880),(770,1095),(-770,1095),(-D-10,880),(-D-10,340)], "Kalın omuzlu, uzun burunlu gövde")
    boxflare(c, p, R, 610, 760, 1030, (20, 60), 25)
    c.cabin(p, (720,-420,1430), 1000, (560,90,780), 1430, "Geride duran basık kabin")
    hollow(p, (640,-210,1290), 950, (500,140,710), 1380, [[(-200,1065),(430,1065),(430,1370),(100,1370)], [(530,1065),(1040,1065),(720,1370),(530,1370)]], [(-580,1100),(580,1100),(480,1365),(-480,1365)], 1700, 600)
    windscreen(c, [(-640,1050),(640,1050),(520,1385),(-520,1385)], 250)
    p.loft("hood_bulge", "xy(900)", box2(-330,330,-1800,-560), "xy(1110)", box2(-240,240,-1500,-600), note="Kaput kubbesi"); p.px("ducktail", ccw([(1720,1060),(2060,1230),(2140,1230),(2110,1020)]), -770, 770, note="Kalkık kuyruk")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-840,-2290),(840,-2290),(960,-2080),(960,-1760),(-960,-1760),(-960,-2080)], 180, 230, note="Ön splitter"); k.py("grille", [(-800,560),(-780,800),(780,800),(800,560)], -2195, -2050, note="Boydan boya ızgara"); k.py("intake", [(-600,300),(-560,460),(560,460),(600,300)], -2170, -2050, note="Alt hava girişi")
    k.box("scoop_mouth", -200, 200, -1520, -1400, 1010, 1105, note="Kaput kepçesi ağzı"); k.box("skirt", 800, 960, -740, 740, 190, 250, True, "Yan etek")
    k.py("rear_panel", [(-800,700),(-820,1000),(820,1000),(800,700)], 2080, 2150, note="Boydan boya koyu stop paneli")
    for y in (-1430, -1210): k.box("louver", 800, 970, y-60, y+60, 980, 1050, True, "Çamurluk ızgarası" if y < -1400 else "")
    lower(k, D, [(1970,235),(2104,415),(2110,700),(2060,700),(1950,300)], 780, sill=236)
    diffuser(k, 640, 1760, 2190, 230, 390, (150, 380, 610)); k.px("blade_leg", ccw([(1880,1120),(1930,1420),(2030,1420),(2040,1120)]), 560, 596, True, "Kanat ayağı"); k.px("blade", ccw([(1830,1410),(1850,1450),(2200,1500),(2210,1465)]), -880, 880, note="Düz arka kanat")
    endplates(k, [(1800,1330),(1800,1480),(2240,1545),(2240,1330)], 876)
    g = c.part("livery", "altın şeritler", YELLOW)
    ribbon(g, "hood_stripe", [(-2010,892),(-1790,912)], 60, 230, mir=True, note="Çift burun şeridi"); g.px("bulge_stripe", ccw([(-1500,1100),(-600,1100),(-600,1124),(-1500,1124)]), 60, 230, True, "Kubbe şeridi"); g.box("roof_stripe", 60, 230, 100, 770, 1415, 1442, True, "Tavan şeridi"); g.px("tail_stripe", ccw([(1720,1074),(2060,1244),(2140,1244),(2140,1190),(2060,1190),(1720,1020)]), 60, 230, True, "Kuyruk şeridi"); g.px("rocker_stripe", ccw([(-700,300),(700,300),(700,360),(-700,360)]), D-4, D+20, True, "Eşik şeridi")
    w = c.part("plate", "beyaz livre", WHITE); slash(w, "door_plate", D+10, -330, 230, 420, 850, .15, note="Numara plakası"); slash(w, "hash", D+10, 420, 490, 420, 870, .5, note="Eğik çizgi"); w.box("rear_plate", -200, 200, 2130, 2170, 765, 935, note="Arka numara alanı"); w.box("end_sponsor", 898, 912, 1880, 2160, 1385, 1465, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "55", 290, D+18, -20, 635); rear_no(n, "55", 125, 2170, 0, 850)
    o = c.part("accent", "turuncu bloklar", ORANGE); o.box("splitter_edge", -820, 820, -2306, -2280, 185, 225, note="Splitter kenarı"); o.px("gurney", ccw([(2170,1488),(2170,1535),(2215,1545),(2215,1488)]), -876, 876, note="Kanat dudağı")
    mirror(c, YELLOW, 650, 780, 970, -230, -120, 1070, 1170)
    cage(c, 630, 970, 495, 1376, 480, (1180, 1010)); driver(c, 280, 180, 1105, "#E9EDF4", GREEN, YELLOW, 145)
    s = c.part("stops", "stoplar", STOP)
    for i, x in enumerate((300, 480, 660)): s.py("tail_segment", ccw([(x-55,750),(x+55,750),(x+85,950),(x-25,950)]), 2130, 2180, True, "Üçlü dik stop" if i == 0 else "")
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -170, 170, 2090, 2150, 1115, 1150, note="Kuyruk altında ince yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2130, 1132), (0, 1, 0), .2, 2)
    outlet(c, 410, 720, 452, 552, 2040, 2210)
    coney(c.parts["pipes"], "side_pipe", 62, -560, 62, 640, 965, 300, 6, "Yan egzoz borusu", True)
    tow(c, -270, 2110, 560, (560, 620, -2280, -2150, 240, 390), RED)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(100, 6, 640, 680, 0), -2225, -2150, True, "Yuvarlak far"); l.py("headlamp", ngon(84, 6, 420, 680, 0), -2225, -2150, True)
    wheels(c, R, 310, 300, 5, GOLD); return c

ALL = [gt, touring, prototype, cuphatch, muscle]
