"""Liman araçları: gece rıhtımda yarışan beş araç. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Siluetler: arkaya akan gece coupesi, arkası açık borulu drift sedanı, alçaltılmış açık kasalı pikap, dev yan plakalı ortadan motorlu hatch, kalın yanlı ağır kupa.
Yarış donanımı işlevleri (kafes, sürücü, numara, difüzör, egzoz) yarış pisti araçlarındaki ortak yardımcılardır; gövdelerin hepsi bu dünyaya özgüdür."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
PETROL, MAGENTA, STEEL, SLATE, COPPER = "#0F6A93", "#C2185B", "#93A4B8", "#4F657F", "#A8481C"
YELLOW, ORANGE, SKY = "#F2C230", "#F0622A", "#2FA7DC"
WHITE, NAVY, ICE = "#F4F6FA", "#1F5C8C", "#8FE3FF"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, GOLD = "#23262E", "#3D4752", "#1C2B40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#C99A3C"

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

def frame(p, n, x, z0, z1, w, y0, y1, note=""):
    """Boru çerçeve: iki dikme, iki yatay."""
    p.box(n, -x, x, y0, y1, z1-w, z1, note=note); p.box(n, -x, x, y0, y1, z0, z0+w); p.box(n, x-w, x, y0, y1, z0+w-5, z1-w+5, True)
def outlet(c, x0, x1, z0, z1, y0, y1, mir=False):
    """Dik dörtgen egzoz ağzı; içi koyu."""
    m = c.part("pipes", "egzoz", METAL); d = c.part("bores", "egzoz içi", BLACK)
    m.box("exhaust", x0, x1, y0, y1, z0, z1, mir, "Dik dörtgen egzoz"); d.box("bore", x0+22, x1-22, y1-60, y1+12, z0+22, z1-22, mir, "Koyu egzoz içi")
def fan(q, x, y, z, r, k=5, note=""):
    q.py("fan_hub", ngon(r*.26, 6, x, z), y, y+34, note=note)
    for i in range(k):
        a = 2*math.pi*i/k; e = lambda R, u: (x+R*math.cos(a+u), z+R*math.sin(a+u)); q.py("fan_blade", ccw([e(r*.2, -.5), e(r*.93, -.12), e(r*.93, .42), e(r*.2, .5)]), y+6, y+24)

def nightcoupe():
    c = Car("nightcoupe", "Gece coupesi"); p = c.part("paint", "boyalı gövde", PETROL); D = 850; R = 445
    top = [(-1890,722),(-760,905),(-250,935)]
    c.body(p, [(-2040,240),(-2130,330),(-2115,560),(-1900,720),(-760,905),(-200,938),(1250,1000),(2020,1000),(2085,950),(2085,500),(1990,320),(1900,240)],
        [(-600,-2150),(600,-2150),(820,-1920),(D,-1000),(D,1850),(800,2100),(-800,2100),(-D,1850),(-D,-1000),(-820,-1920)],
        [(-790,230),(790,230),(D+10,330),(D+10,790),(690,1010),(-690,1010),(-D-10,790),(-D-10,330)], "Alçak, geniş coupe gövdesi")
    boxflare(c, p, R, 600, 745, 1020, (-10, 40), 30)
    c.cabin(p, (715,-640,1900), 905, (535,-70,560), 1335, "Kuyruğa kadar akan fastback kabin")
    hollow(p, (630,-420,1480), 850, (470,-20,500), 1285, [[(-450,970),(330,970),(330,1278),(-90,1278)], [(430,970),(1060,970),(700,1235),(430,1278)]], [(-540,1040),(540,1040),(440,1272),(-440,1272)], 1900, 620)
    windscreen(c, [(-620,950),(620,950),(490,1288),(-490,1288)], 0)
    p.px("ducktail", ccw([(1700,985),(2040,1120),(2125,1120),(2090,940)]), -770, 770, note="Kalkık kuyruk ucu")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-640,-2260),(640,-2260),(935,-1980),(935,-1730),(-935,-1730),(-935,-1980)], 175, 218, note="Ön splitter"); k.box("skirt", 790, 985, -740, 740, 188, 245, True, "Yan etek")
    k.py("grille", [(-600,300),(600,300),(500,520),(-500,520)], -2150, -2040, note="Geniş hava girişi")
    k.px("lamp_pod", ccw([(-2030,640),(-2030,850),(-1900,860),(-1560,790),(-1560,740)]), -520, 520, note="Gece farı kasası")
    k.py("rear_panel", [(-770,500),(-790,860),(790,860),(770,500)], 2040, 2112, note="Koyu arka panel")
    for y in (-1470, -1300, -1130): k.box("louver", 775, 955, y-42, y+42, 905, 1002, True, "Çamurluk ızgarası" if y == -1470 else "")
    k.box("side_exit", 838, 868, -650, -520, 330, 700, True, "Çamurluk arkası çıkış")
    k.px("side_scoop", ccw([(560,560),(700,840),(790,840),(790,560)]), 780, 900, True, "Arka teker önü hava girişi")
    lower(k, D, [(1885,228),(1995,318),(2105,480),(2105,540),(2040,540),(1890,320)], 740)
    diffuser(k, 680, 1720, 2180, 215, 400, (130, 390, 650)); k.px("wing_leg", ccw([(1790,1040),(1900,1450),(2010,1450),(1990,1040)]), 470, 508, True, "Kanat ayağı")
    k.px("wing", ccw([(1740,1440),(1770,1482),(2130,1535),(2140,1500)]), -900, 900, note="Arka kanat")
    y = c.part("accent", "sarı livre", YELLOW)
    endplates(y, [(1700,1330),(1700,1520),(2190,1590),(2190,1330),(2060,1290)], 896, 28)
    ribbon(y, "hood_edge", top[:2], 370, 470, mir=True, note="Kaput kenar çizgisi"); slash(y, "door_slash", D+10, -520, -400, 330, 790, .55, note="Eğik sarı şerit"); slash(y, "door_slash", D+10, -340, -300, 330, 790, .55)
    y.box("splitter_edge", -620, 620, -2276, -2250, 180, 214, note="Splitter kenarı"); y.pz("roof_wedge", [(-500,-40),(-250,-40),(120,540),(-500,540)], 1320, 1345, note="Tavanda keskin kama"); y.pz("rear_edge", [(-300,2095),(300,2095),(300,2122),(-300,2122)], 520, 550, note="Arka ince şerit")
    w = c.part("plate", "ışıklı numara plakaları", WHITE); slash(w, "door_plate", D+10, -150, 300, 370, 760, .25, note="Numara plakası"); w.box("rear_plate", -200, 200, 2100, 2128, 640, 850, note="Arka numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "6", 290, D+18, 125, 565); rear_no(n, "6", 160, 2128, 0, 745)
    m = c.part("roof_digit", "tavan numarası", WHITE); roof_no(m, "6", 400, 1338, 270, -260)
    g = c.part("glow", "kanat ışık şeridi", STOP); g.px("wing_light", ccw([(2125,1500),(2125,1548),(2156,1552),(2156,1504)]), -880, 880, note="Kanat ucunda boydan boya ışık"); c.move("wing_light", ["glow"], "pulse", (0, 2140, 1526), (0, 0, 1), .22, 1.6)
    s = c.part("stops", "stoplar", STOP)
    for i, x in enumerate((330, 480, 630)): s.py("tail_lamp", ccw([(x, 660), (x+95, 660), (x+135, 830), (x+40, 830)]), 2090, 2146, True, "Üçlü eğik stop" if i == 0 else "")
    b = c.part("lamp_cores", "geri vites çizgisi", WHITE); b.box("reverse", 330, 760, 2095, 2128, 585, 622, True, "İnce geri vites çizgisi")
    mirror(c, YELLOW, 650, 770, 950, -420, -320, 965, 1065)
    cage(c, 620, 870, 455, 1282, 460, (1180, 900)); driver(c, 270, 70, 1005, "#2B3040", WHITE, YELLOW, 148)
    outlet(c, 470, 720, 410, 510, 2030, 2205, True); tow(c, -590, 2105, 590, (440, 500, -2230, -2110, 240, 380), YELLOW)
    l = c.part("lamps", "farlar", LAMP)
    for i, x in enumerate((-490, -160, 170)): l.py("night_lamp", ccw([(x, 690), (x+290, 690), (x+320, 830), (x+30, 830)]), -2062, -1985, note="Kesintisiz gece farı dizisi" if i == 0 else "")
    v = c.part("vanes", "ağız bölmeleri", CARBON)
    for x in (-330, -110, 80, 300): v.box("vane", x, x+30, -2165, -2100, 300, 520, note="Hava girişi bölmesi" if x == -330 else "")
    l.py("headlamp", ccw([(600,600),(800,600),(800,680),(600,680)]), -2110, -1860, True, "İnce far")
    wheels(c, R, 310, 300, 6, GOLD); return c

def driftsedan():
    c = Car("driftsedan", "Drift sedanı"); p = c.part("paint", "boyalı gövde", MAGENTA); D = 835; R = 440
    c.body(p, [(-2030,240),(-2095,330),(-2085,760),(-1975,850),(-820,950),(1400,1010),(1850,1020),(1915,970),(1915,610),(1800,420),(1640,240)],
        [(-740,-2110),(740,-2110),(820,-1960),(D,-1000),(D,1700),(800,1930),(-800,1930),(-D,1700),(-D,-1000),(-820,-1960)],
        [(-780,230),(780,230),(D+10,330),(D+10,860),(740,1035),(-740,1035),(-D-10,860),(-D-10,330)], "Köşeli üç hacimli gövde; arka alt bölümü kesik")
    boxflare(c, p, R, 610, 735, 1030, (25, 45), 22)
    c.cabin(p, (735,-790,1400), 945, (605,-300,930), 1465, "Dik camlı sedan kabini")
    hollow(p, (640,-590,1260), 890, (545,-230,870), 1410, [[(-620,1020),(140,1020),(140,1395),(-260,1395)], [(230,1020),(860,1020),(860,1395),(230,1395)]], [(-600,1050),(600,1050),(520,1390),(-520,1390)], 1700, 700)
    windscreen(c, [(-655,1000),(655,1000),(560,1415),(-560,1415)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-780,-2190),(780,-2190),(945,-2010),(945,-1730),(-945,-1730),(-945,-2010)], 172, 218, note="Ön splitter"); k.box("skirt", 780, 990, -740, 740, 180, 245, True, "Yan etek")
    k.py("grille", [(-560,620),(-560,760),(560,760),(560,620)], -2110, -2000, note="Üst ızgara"); k.py("intake", [(-680,280),(-640,540),(640,540),(680,280)], -2112, -2000, note="Büyük alt ağız")
    k.px("hood_vent", ccw([(-1500,885),(-1080,922),(-1080,952),(-1500,915)]), -420, 420, note="Kaput ortasında geniş çıkış"); k.box("side_exit", 822, 852, -650, -520, 330, 640, True, "Çamurluk arkası çıkış")
    k.box("lower_side", 770, D+18, -770, 770, 228, 350, True, "Koyu alt gövde")
    k.box("tub", -640, 640, 1500, 1905, 300, 640, note="Açık arka: koyu iç hacim"); k.py("boot_mouth", [(-470,640),(470,640),(470,930),(-470,930)], 1850, 1935, note="Bagajdaki radyatör yuvası")
    k.box("stop_bezel", 478, 806, 1860, 1932, 668, 918, True, "Koyu stop çerçevesi"); diffuser(k, 560, 1560, 2030, 210, 330, (0, 260, 540))
    k.px("wing_riser", ccw([(1600,1005),(1700,1005),(2010,1560),(1990,1600),(1900,1600)]), 560, 600, True, "Geriye yatık yüksek kanat ayağı"); k.px("wing", ccw([(1770,1590),(1800,1634),(2160,1700),(2172,1664)]), -940, 940, note="Yüksek kanat")
    w = c.part("livery", "beyaz livre", WHITE)
    w.px("lower_wedge", ccw([(-690,350),(690,350),(690,430),(300,560),(-690,420)]), D-4, D+20, True, "Alttan yükselen beyaz kama"); w.px("rear_wedge", ccw([(420,620),(700,620),(700,868),(560,868)]), D-4, D+18, True, "Arka eğik blok")
    ribbon(w, "hood_side", [(-1960,852),(-1540,888)], -640, 640, note="Beyaz burun bandı"); w.box("roof_plate", -330, 330, 40, 700, 1450, 1475, note="Tavan numara alanı"); ribbon(w, "deck_band", [(1450,1011),(1840,1020)], 380, 740, mir=True, note="Bagaj yanları")
    endplates(w, [(1730,1460),(1730,1670),(2210,1760),(2210,1440),(2060,1400)], 936, 28)
    n = c.part("number", "yarış numarası", BLACK); roof_no(n, "44", 420, 1475, 370)
    n2 = c.part("door_digits", "kapı numarası", WHITE); side_no(n2, "44", 250, D+12, -90, 705)
    t = c.part("tubes", "arka koruma boruları", SILVER); frame(t, "bash_bar", 660, 330, 590, 58, 2060, 2118, "Boru tampon")
    for z in (345, 530): t.box("bash_stay", 420, 474, 1620, 2075, z, z+46, True, "Tampon kolu" if z == 345 else "")
    t.py("bash_cross", ccw([(330,385),(390,385),(200,540),(140,540)]), 2066, 2112, True, "Çapraz boru")
    r = c.part("radiator", "bagaj radyatörü", METAL)
    for i in range(5): r.box("core", -450, 450, 1925, 1950, 662+i*54, 690+i*54, note="Radyatör petekleri" if i == 0 else "")
    q = c.part("fan_ring", "fan çemberi", BLACK); A, B = ngon(150, 10, 270, 785), ngon(122, 10, 270, 785); hoop(q, "fan_ring", A, B, 1940, 1985, "Fan çemberi")
    f = c.part("fan", "radyatör fanı", YELLOW); fan(f, 270, 1950, 785, 120, 5, "Dönen fan"); c.move("fan", ["fan"], "spin", (270, 1965, 785), (0, 1, 0), 700)
    y = c.part("accent", "sarı bloklar", YELLOW); y.box("splitter_edge", -760, 760, -2206, -2180, 176, 214, note="Splitter kenarı"); y.px("gurney", ccw([(2140,1680),(2140,1735),(2186,1744),(2186,1680)]), -936, 936, note="Kanat dudağı"); slash(y, "sponsor", D+20, -560, -330, 440, 500, .4, note="Sponsor bloğu"); y.box("end_sponsor", 962, 976, 1800, 2120, 1520, 1600, True, "Uç levha bloğu")
    mirror(c, WHITE, 690, 780, 970, -580, -470, 1010, 1110)
    cage(c, 650, 900, 540, 1408, 600, (1200, 930), color=YELLOW); driver(c, 300, 60, 1095, "#E9EDF4", MAGENTA, WHITE, 155)
    s = c.part("stops", "stoplar", STOP); s.py("tail_lamp", ccw([(500,740),(790,740),(790,900),(500,900)]), 1890, 1950, True, "Köşeli stop"); s.box("third_stop", -260, 260, 1900, 1935, 965, 1000, note="Üçüncü stop")
    a = c.part("signal", "sinyal ve çeki", "#FF9A2E"); a.box("signal", 500, 790, 1900, 1956, 690, 735, True, "Turuncu alt şerit")
    pipe(c, "e", [(-560, 470)], 1700, 2200, 98); tow(c, 560, 2122, 640, (-600, -540, -2190, -2060, 230, 370), YELLOW)
    l = c.part("lamps", "farlar", LAMP)
    for x in (640, 760): l.box("headlamp", x-52, x+52, -2112, -1960, 620, 750, True, "Çift kare far" if x == 640 else "")
    i = c.part("cooler", "ön ara soğutucu", METAL)
    for z in (330, 410, 490): i.box("cooler", -580, 580, -2130, -2100, z-20, z+20, note="Ara soğutucu petekleri" if z == 330 else "")
    wheels(c, R, 315, 300, 5, WHITE); return c

def dockpickup():
    c = Car("dockpickup", "Liman pikabı"); p = c.part("paint", "boyalı gövde", STEEL); D = 850; R = 450
    c.body(p, [(-1990,250),(-2075,350),(-2070,800),(-1970,890),(-860,1000),(500,1020),(2040,1020),(2090,980),(2090,520),(1980,250)],
        [(-700,-2090),(700,-2090),(830,-1930),(D,-1000),(D,2100),(-D,2100),(-D,-1000),(-830,-1930)],
        [(-790,240),(790,240),(D+10,340),(D+10,880),(770,1040),(-770,1040),(-D-10,880),(-D-10,340)], "Alçaltılmış pikap gövdesi")
    boxflare(c, p, R, 610, 750, 1030, (20, 20), 25)
    p.loft("bed", "xy(700)", box2(-650,650,560,1990), "xy(1100)", box2(-690,690,560,1990), cut=True, note="Açık kasa")
    c.cabin(p, (755,-900,470), 960, (640,-430,360), 1545, "Kısa kabin")
    hollow(p, (655,-700,380), 900, (585,-370,290), 1490, [[(-700,1050),(270,1050),(270,1470),(-360,1470)]], [(-560,1090),(560,1090),(520,1460),(-520,1460)], 800, 100)
    windscreen(c, [(-670,1030),(670,1030),(590,1490),(-590,1490)], -100)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-720,-2190),(720,-2190),(945,-1990),(945,-1740),(-945,-1740),(-945,-1990)], 185, 232, note="Ön splitter"); k.box("skirt", 790, 990, -740, 740, 195, 255, True, "Yan etek")
    k.py("grille", [(-640,560),(-600,800),(600,800),(640,560)], -2090, -1990, note="Blok ızgara"); k.py("intake", [(-560,300),(-520,480),(520,480),(560,300)], -2090, -1990, note="Alt hava girişi")
    k.box("bed_floor", -640, 640, 575, 1980, 690, 730, note="Koyu kasa tabanı"); k.px("hood_vent", ccw([(-1560,928),(-1160,968),(-1160,996),(-1560,956)]), 200, 520, True, "Kaput havalandırması")
    k.py("tail_panel", [(-600,560),(-600,930),(600,930),(600,560)], 2060, 2112, note="Koyu arka kapak paneli")
    lower(k, D, [(1965,236),(2100,400),(2100,500),(2040,500),(1950,300)], 760, sill=236)
    diffuser(k, 660, 1720, 2190, 225, 390, (0, 220, 440, 640))
    k.px("wing_leg", ccw([(1560,1020),(1660,1020),(1960,1340),(1960,1390),(1860,1390)]), 700, 740, True, "Kasa kenarından çıkan kanat ayağı"); k.px("wing", ccw([(1740,1370),(1770,1414),(2170,1476),(2182,1440)]), -900, 900, note="Kasa üstü kanat")
    k.px("roof_scoop", ccw([(-330,1535),(-330,1640),(-250,1655),(240,1550)]), -190, 190, note="Tavan hava girişi")
    h = c.part("bed_hoop", "kasa kafesi", YELLOW); B = 54
    hoop(h, "sport_hoop", [(-700,1000),(-560,1500),(560,1500),(700,1000)], [(-700+B,1000),(-560+B,1500-B),(560-B,1500-B),(700-B,1000)], 620, 620+B, "Kasa takla kemeri", closed=False)
    h.px("hoop_stay", ccw([(640,1500),(640,1440),(1430,740),(1510,740)]), 480, 530, True, "Kemer desteği")
    u = c.part("night_bar", "kemer lambaları", LAMP); g = c.part("lamp_cases", "lamba kasaları", BLACK)
    for i, x in enumerate((200, 430)): g.box("lamp_case", x-92, x+92, 560, 660, 1505, 1650, True, "Lamba kasası" if i == 0 else ""); u.box("work_lamp", x-74, x+74, 540, 565, 1525, 1632, True, "Öne bakan lamba" if i == 0 else "")
    e = c.part("cell", "yakıt hücresi", "#C9D0DA"); e.box("fuel_cell", -400, 400, 1260, 1840, 728, 960, note="Yakıt hücresi")
    e.pz("filler", ngon(80, 8, 0, 1560), 955, 1010, note="Dolum kapağı")
    v = c.part("spare", "yedek slick", "#2B2D33"); v.pz("spare_tyre", ngon(300, 12, 0, 940), 728, 930, note="Kasaya bağlı yedek lastik"); v2 = c.part("spare_rim", "yedek jant", WHITE); v2.pz("spare_rim", ngon(165, 8, 0, 940), 925, 945)
    w = c.part("plate", "beyaz livre", WHITE); slash(w, "door_plate", D+10, -560, 0, 380, 850, .12, note="Numara plakası"); w.box("gate_plate", -270, 270, 2100, 2130, 610, 890, note="Arka numara alanı")
    b = c.part("livery", "lacivert livre", NAVY)
    b.px("bed_wedge", ccw([(260,350),(660,350),(660,868),(520,868)]), D-4, D+20, True, "Kasa altında eğik blok"); slash(b, "door_slash", D+10, 120, 190, 350, 868, .5, note="Eğik şerit"); ribbon(b, "hood_stripe", [(-1950,892),(-870,1000)], -150, 150, note="Kaput şeridi"); b.box("roof_stripe", -640+90, -330, -400, 350, 1530, 1558, True, "Tavan şeritleri"); b.px("bed_rail", ccw([(640,1010),(1500,1010),(1500,1052),(640,1052)]), 700, 846, True, "Kasa kenarı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "71", 310, D+18, -245, 615); rear_no(n, "71", 215, 2130, 0, 750)
    o = c.part("accent", "turuncu bloklar", ORANGE); endplates(o, [(1700,1270),(1700,1450),(2220,1530),(2220,1270),(2080,1230)], 896, 28); o.box("splitter_edge", -700, 700, -2206, -2180, 190, 228, note="Splitter kenarı"); slash(o, "sponsor", D+20, 380, 600, 380, 450, .27, note="Sponsor bloğu")
    mirror(c, BLACK, 700, 790, 990, -700, -580, 1050, 1170)
    cage(c, 640, 900, 575, 1488, 230, None, color=ORANGE); driver(c, 300, -110, 1140, "#2B3040", ORANGE, WHITE, 155)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 690, 830, 2070, 2126, 580, 980, True, "Dik stop"); r = c.part("reverse", "geri vites lambası", WHITE); r.box("reverse", 700, 820, 2110, 2134, 740, 800, True)
    a = c.part("antenna", "telsiz anteni", CARBON); a.box("antenna", -520, -500, 260, 280, 1530, 1990, note="Telsiz anteni"); c.move("antenna", ["antenna"], "swing", (-510, 270, 1550), (1, 0, 0), 9, 1.8)
    outlet(c, 660, 850, 400, 500, 1990, 2200, True); tow(c, -380, 2112, 440, (460, 520, -2190, -2060, 240, 380), ORANGE)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(660,640),(810,640),(810,810),(660,780)]), -2078, -1940, True, "Köşeli far"); l.box("fog_lamp", 640, 760, -2085, -1990, 340, 440, True, "Sis farı")
    wheels(c, R, 320, 305, 6, WHITE); return c

def boxhatch():
    c = Car("boxhatch", "Geniş kasa hatch"); p = c.part("paint", "boyalı gövde", SLATE); D = 850; R = 450
    c.body(p, [(-1880,240),(-1960,340),(-1950,740),(-1840,840),(-960,975),(1500,1050),(1850,1050),(1910,1000),(1910,460),(1820,240)],
        [(-700,-1970),(700,-1970),(820,-1840),(D,-1000),(D,1850),(810,1915),(-810,1915),(-D,1850),(-D,-1000),(-820,-1840)],
        [(-790,230),(790,230),(D+10,330),(D+10,880),(750,1060),(-750,1060),(-D-10,880),(-D-10,330)], "Kısa, dik kutu gövde")
    boxflare(c, p, R, 620, 740, 1040, (35, 70), 16)
    c.cabin(p, (755,-930,1880), 960, (640,-420,1660), 1590, "Dik arkalı kutu kabin")
    hollow(p, (650,-720,1500), 900, (580,-360,1500), 1535, [[(-720,1050),(150,1050),(150,1510),(-380,1510)]], [(-560,1300),(560,1300),(520,1510),(-520,1510)], 2100, 1300)
    p.px("side_box", ccw([(420,560),(560,1180),(1560,1180),(1700,900),(1700,560)]), 700, 905, True, "Kapı arkasında dev hava kutusu")
    windscreen(c, [(-675,1020),(675,1020),(590,1535),(-590,1535)], -100)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-760,-2090),(760,-2090),(950,-1900),(950,-1710),(-950,-1710),(-950,-1900)], 172, 222, note="Ön splitter"); k.box("skirt", 790, 1000, -740, 740, 182, 248, True, "Yan etek")
    k.py("grille", [(-520,520),(-520,700),(520,700),(520,520)], -1985, -1880, note="Üst ızgara"); k.py("intake", [(-700,280),(-660,450),(660,450),(700,280)], -1985, -1880, note="Alt hava girişi")
    k.px("intake_mouth", ccw([(408,600),(520,1130),(600,1130),(600,600)]), 745, 880, True, "Hava kutusunun koyu ağzı")
    k.py("engine_mouth", [(-690,520),(-690,1000),(690,1000),(690,520)], 1860, 1935, note="Ortadaki motorun açık arka yüzü")
    k.py("engine_glass", [(-620,1040),(620,1040),(585,1250),(-585,1250)], 1780, 1865, note="Arka kapaktaki koyu ızgara yuvası")
    lower(k, D, [(1810,228),(1920,420),(1920,480),(1870,480),(1800,300)], 740); diffuser(k, 680, 1600, 2060, 212, 380, (0, 230, 450, 660))
    k.px("wing_low", ccw([(1700,1560),(1730,1604),(2110,1660),(2120,1624)]), -800, 800, note="Alt kanat"); k.px("wing_high", ccw([(1880,1790),(1905,1832),(2220,1894),(2230,1858)]), -800, 800, note="Üst kanat")
    v = c.part("slats", "motor ızgarası", CARBON)
    for i in range(4): v.px("slat", ccw([(1900,850-i*92),(1968,810-i*92),(1968,838-i*92),(1900,888-i*92)]), -660, 660, note="Arka motor ızgarası" if i == 0 else "")
    for i in range(2): v.px("glass_slat", ccw([(1840,1130-i*80+60),(1905,1090-i*80+60),(1905,1120-i*80+60),(1840,1166-i*80+60)]), -590, 590, note="Arka cam ızgarası" if i == 0 else "")
    b = c.part("livery", "beyaz livre", WHITE); o = c.part("accent", "turuncu livre", ORANGE)
    endplates(b, [(1560,1050),(1560,1600),(1800,1880),(2270,1960),(2270,1420),(2000,1050)], 796, 30, "Tavandan omuza inen dev yan plaka")
    b.px("door_wedge", ccw([(-690,340),(60,340),(400,880),(210,880)]), D-4, D+18, True, "Kapıda uzun kama"); ribbon(b, "hood_stripe", [(-1820,842),(-965,975)], 260, 620, mir=True, note="Kaput şeritleri"); b.box("roof_side", 330, 560, -390, 1600, 1575, 1602, True, "Tavan şeritleri")
    slash(o, "door_slash", D+10, 130, 210, 340, 880, .63, note="Turuncu eğik şerit"); ribbon(o, "hood_pin", [(-1820,842),(-965,975)], 170, 225, mir=True, note="Kaput ince çizgisi"); o.box("roof_pin", 230, 290, -390, 1600, 1575, 1602, True); o.px("box_edge", ccw([(700,1080),(1500,1080),(1540,1140),(700,1140)]), 900, 922, True, "Hava kutusu bloğu"); o.box("end_sponsor", 824, 838, 1760, 2180, 1500, 1590, True, "Yan plaka bloğu"); o.box("splitter_edge", -740, 740, -2106, -2080, 177, 217, note="Splitter kenarı"); o.px("gurney", ccw([(2200,1876),(2200,1926),(2244,1936),(2244,1876)]), -798, 798, note="Üst kanat dudağı")
    w = c.part("plate", "numara plakaları", YELLOW); slash(w, "door_plate", D+18, -360, 60, 520, 850, .12, note="Numara plakası"); w.box("wing_plate", -170, 170, 1925, 1974, 912, 1040, note="Arka numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "18", 250, D+26, -130, 685); rear_no(n, "18", 105, 1974, 0, 976)
    t = c.part("roof_digit", "tavan numarası", YELLOW); roof_no(t, "18", 420, 1592, 520)
    q = c.part("end_digit", "yan plaka numarası", BLACK); 
    for i, g in enumerate(digits("18", 230)): q.px("end_number", ccw([(1880+u, 1290+z) for u, z in g]), 822, 842, note="Yan plakada numara" if i == 0 else ""); q.px("end_number", ccw([(1880-u, 1290+z) for u, z in g]), -842, -822)
    mirror(c, WHITE, 690, 780, 980, -760, -640, 1040, 1160)
    cage(c, 640, 910, 575, 1532, 560, None, color=ORANGE); driver(c, 300, 30, 1150, "#2B3040", ORANGE, WHITE, 155)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 520, 800, 1920, 1980, 905, 1000, True, "Yatay stop"); s.box("tail_side", 705, 800, 1900, 1980, 620, 890, True, "Dik stop")
    f = c.part("rain", "yağmur ışığı", STOP); f.box("rain_light", -60, 60, 2040, 2100, 330, 410, note="Orta yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2070, 370), (0, 1, 0), .2, 2)
    outlet(c, 250, 610, 530, 650, 1880, 2100); tow(c, -560, 1925, 470, (440, 500, -2090, -1960, 235, 370), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(560,520),(810,520),(810,720),(560,720)]), -1985, -1830, True, "Büyük kare far"); g = c.part("lamp_bar", "far bölmesi", BLACK); g.box("lamp_bar", 672, 696, -1995, -1900, 520, 720, True, "Far bölmesi")
    wheels(c, R, 325, 300, 8, ORANGE); return c

def heavycup():
    c = Car("heavycup", "Ağır kupa"); p = c.part("paint", "boyalı gövde", COPPER); D = 880; R = 445
    top = [(-2060,800),(-800,955)]
    c.body(p, [(-2110,250),(-2200,350),(-2190,660),(-2070,800),(-800,955),(1350,1020),(2080,1085),(2150,1040),(2150,420),(2060,250)],
        [(-780,-2210),(780,-2210),(870,-2020),(D+5,-1000),(D+5,1700),(850,2160),(-850,2160),(-D-5,1700),(-D-5,-1000),(-870,-2020)],
        [(-840,240),(840,240),(D+10,330),(D+10,900),(800,1090),(-800,1090),(-D-10,900),(-D-10,330)], "Uzun, kalın yanlı kupa gövdesi")
    boxflare(c, p, R, 560, 770, 985, (30, 50), 14)
    c.cabin(p, (760,-720,1620), 965, (590,-120,760), 1425, "Yayvan kupa kabini")
    hollow(p, (670,-500,1330), 910, (530,-60,700), 1375, [[(-480,1035),(380,1035),(380,1362),(-110,1362)], [(480,1035),(1000,1035),(760,1362),(480,1362)]], [(-600,1075),(600,1075),(500,1358),(-500,1358)], 1800, 640)
    windscreen(c, [(-670,1010),(670,1010),(550,1380),(-550,1380)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-820,-2300),(820,-2300),(950,-2100),(950,-1760),(-950,-1760),(-950,-2100)], 180, 228, note="Ön splitter"); k.py("intake", [(-720,300),(-660,480),(660,480),(720,300)], -2215, -2080, note="Alt hava girişi"); k.box("skirt", 800, 960, -740, 740, 190, 262, True, "Yan etek")
    k.px("cowl", ccw([(-1150,905),(-760,955),(-760,990),(-1150,940)]), -430, 430, note="Kaput arkası hava girişi")
    k.px("roof_rail", ccw([(-60,1420),(-60,1470),(720,1470),(720,1420)]), 480, 510, True, "Tavan akış çıtası")
    k.box("window_net", 560, 585, -300, 340, 1040, 1230, note="Sürücü camı ağı")
    k.py("rear_panel", [(-820,650),(-830,900),(830,900),(820,650)], 2110, 2172, note="Koyu stop paneli"); k.py("bumper_vent", [(480,430),(760,430),(760,570),(480,570)], 2120, 2166, True, "Tampon hava çıkışı")
    lower(k, D, [(2045,238),(2165,410),(2165,440),(2100,440),(2040,300)], 800, sill=238); k.box("valance", -700, 700, 1990, 2130, 215, 330, note="Alt arka panel")
    k.px("blade", ccw([(2070,1070),(2160,1370),(2192,1370),(2112,1060)]), -850, 850, note="Boydan boya dik arka bıçak"); 
    for i, x in enumerate((0, 420)): k.px("blade_brace", ccw([(1850,1050),(1890,1050),(2150,1300),(2150,1345)]), x-14, x+14, x > 0, "Bıçak desteği" if i == 0 else "")
    w = c.part("livery", "beyaz livre", WHITE)
    w.px("side_wedge", ccw([(-700,350),(-60,350),(330,900),(-700,900)]), D-4, D+20, True, "Kapıyı kaplayan beyaz kama"); ribbon(w, "nose", [(-2060,800),(-1720,842)], -800, 800, note="Beyaz burun"); w.box("roof_plate", -430, 430, 20, 700, 1410, 1438, note="Tavan numara alanı"); w.py("rear_plate", [(-330,430),(330,430),(330,630),(-330,630)], 2130, 2172, note="Arka numara alanı")
    w.px("blade_edge", ccw([(2145,1330),(2165,1400),(2204,1400),(2184,1330)]), -848, 848, note="Beyaz bıçak kenarı")
    o = c.part("accent", "mavi livre", SKY); slash(o, "side_slash", D+10, 50, 130, 350, 900, .71, note="Mavi eğik şerit"); ribbon(o, "hood_stripe", [(-1720,842),(-1160,911)], -260, 260, note="Kaput bloğu"); o.box("splitter_edge", -800, 800, -2316, -2290, 186, 224, note="Splitter kenarı")
    slash(o, "sponsor", D+10, 480, 640, 360, 440, .4, note="Sponsor bloğu"); ribbon(o, "deck_stripe", [(1640,1046),(1960,1074)], 560, 800, mir=True, note="Arka kaput blokları")
    y = c.part("blocks", "sarı bloklar", YELLOW); y.py("blade_slash", [(-790,1120),(-560,1120),(-380,1310),(-610,1310)], 2110, 2190, note="Bıçağın solunda eğik bloklar"); y.py("blade_slash", [(-500,1120),(-420,1120),(-240,1310),(-320,1310)], 2110, 2190); slash(y, "sponsor", D+10, 360, 440, 500, 580, .4, note="Sponsor bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "92", 400, D+20, -350, 630); roof_no(n, "92", 520, 1438, 360); rear_no(n, "92", 150, 2172, 0, 530)
    mirror(c, WHITE, 700, 800, 980, -480, -380, 1030, 1130)
    cage(c, 660, 930, 525, 1372, 480, (1240, 960)); driver(c, 300, 130, 1085, "#E9EDF4", WHITE, SKY, 148)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 226, 800, 2150, 2200, 730, 830, True, "Boydan boya stop bandı"); f = c.part("rain", "yağmur ışığı", STOP); f.box("rain_light", -214, 214, 2150, 2198, 738, 822, note="Bandın ortasındaki yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2175, 785), (0, 1, 0), .2, 2)
    m = c.part("pipes", "egzoz", METAL); d = c.part("bores", "egzoz içi", BLACK)
    for z in (300,): m.box("side_pipe", 900, 1015, -560, 720, z-55, z+55, True, "Yassı yan egzoz"); d.box("side_bore", 1000, 1022, 480, 690, z-36, z+36, True, "Egzoz ağzı")
    pipe(c, "e", [(600, 360)], 2080, 2240, 80, 8, mir=True); tow(c, -420, 2172, 340, (520, 580, -2290, -2160, 240, 390), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(420,570),(820,570),(820,660),(420,660)]), -2215, -2030, True, "Yatay far")
    j = c.part("duct_tape", "ızgara çerçevesi", CARBON); j.py("grille", [(-330,560),(-300,680),(300,680),(330,560)], -2222, -2080, note="Küçük üst ızgara")
    for x in (-420, -150, 120, 390): j.box("vane", x, x+30, -2230, -2170, 300, 480, note="Hava girişi bölmesi" if x < -400 else "")
    wheels(c, R, 320, 300, 5, SILVER); return c

ALL = [nightcoupe, driftsedan, dockpickup, boxhatch, heavycup]
