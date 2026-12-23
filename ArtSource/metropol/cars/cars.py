"""Yağmurlu Metropol araçları: ıslak gece sokaklarının beş yarış aracı. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Yarış donanımı işlevleri Yarış Pisti'nin cars.py dosyasından kopyadır; gövdeler, kanatlar ve arka yüzler bu dünyaya özgüdür.
Yağmur işareti: hepsinde nabız atan yağmur ışığı ve çalışan silecek. Egzozlar yanlarda dikdörtgen, plaka egzoz hizasının üstünde: arka görünüş yüze benzemez."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
RED, ICE, INDIGO, AMBER, SILV, FLAG, ORANGE, NAVY, EMERALD, WHITE = "#E5484D", "#8FD3FF", "#3D38C2", "#FFB020", "#C6D0DE", "#D8202C", "#F59A00", "#1B2A55", "#00A86B", "#F2F5FA"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, GOLD, YELLOW = "#23262E", "#363B46", "#1E2A40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#C99A3C", "#FFC928"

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
def wiper(c, x, a, b, side=-1, half=55, amount=32, name="wiper", w=16):
    """Silecek: camın eğimini izleyen kol ve lastik; a = alt mil (y, z), b = üst uç. side = -1 ön cam, +1 arka cam."""
    L = math.hypot(b[0]-a[0], b[1]-a[1]); n = (-(b[1]-a[1])/L, (b[0]-a[0])/L); n = n if n[1] > 0 else (-n[0], -n[1]); f = lambda q, h: (round(q[0]+n[0]*h), round(q[1]+n[1]*h)); m = (a[0]+(b[0]-a[0])*.38, a[1]+(b[1]-a[1])*.38)
    p = c.part(name, "silecek", BLACK); p.px("wiper_arm", ccw([f(a, 14), f(b, 14), f(b, 40), f(a, 40)]), x-w/2, x+w/2, note="Silecek kolu"); p.px("wiper_blade", ccw([f(m, 6), f(b, 6), f(b, 26), f(m, 26)]), x-w*1.4, x+w*1.4, note="Silecek lastiği")
    c.move(name, [name], "swing", (x, round(a[0], 1), round(a[1], 1)), (0, round(n[0], 4), round(n[1], 4)), amount, .9)
def rainlight(c, x0, x1, y0, y1, z0, z1, amount=.18):
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", x0, x1, y0, y1, z0, z1, note="Nabız atan yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (0, 1, 0), amount, 2)

def wetcoupe():
    c = Car("wetcoupe", "Islak yol coupesi"); p = c.part("paint", "boyalı gövde", RED); D = 850; R = 440
    top = [(-2110,545),(-1880,695),(-750,885),(-250,922)]; deck = [(1480,992),(1960,1010),(2120,1085)]
    c.body(p, [(-2060,240),(-2170,330),(-2130,530),(-1880,695),(-750,885),(-250,922),(1300,985),(1960,1010),(2120,1085),(2155,1070),(2090,900),(2095,520),(1990,330),(1900,240)],
        [(-600,-2190),(600,-2190),(815,-1920),(D,-1000),(D,1850),(800,2165),(-800,2165),(-D,1850),(-D,-1000),(-815,-1920)],
        [(-790,230),(790,230),(D+10,330),(D+10,760),(700,1000),(700,1100),(-700,1100),(-700,1000),(-D-10,760),(-D-10,330)], "Uzun kaputlu, ördek kuyruklu gövde")
    boxflare(c, p, R, 595, 740, 1010, (-10, 40))
    c.cabin(p, (700,-680,1720), 895, (500,-80,560), 1345, "Kuyruğa kadar akan kabin")
    hollow(p, (630,-460,1420), 845, (440,-30,500), 1295, [[(-470,965),(330,965),(330,1285),(-90,1285)], [(425,965),(1180,965),(640,1285),(425,1285)]], [(-550,1015),(550,1015),(425,1280),(-425,1280)], 1800, 470)
    windscreen(c, [(-610,950),(610,950),(465,1300),(-465,1300)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.loft("bubble", "xy(1340)", box2(85, 420, 80, 530), "xy(1400)", box2(150, 355, 150, 470), True, "Çift kabarcıklı tavan")
    k.pz("splitter", [(-560,-2290),(560,-2290),(935,-2010),(935,-1730),(-935,-1730),(-935,-2010)], 175, 215, note="Ön splitter"); k.box("skirt", 790, 975, -740, 740, 188, 245, True, "Yan etek")
    k.py("grille", [(-600,290),(600,290),(480,480),(-480,480)], -2185, -2080, note="Ön hava girişi"); k.py("rear_panel", [(-780,500),(-800,880),(800,880),(780,500)], 2060, 2118, note="Koyu arka panel")
    for y in (-1470, -1300, -1130): k.box("louver", 770, 945, y-42, y+42, 905, 990, True, "Çamurluk ızgarası" if y == -1470 else "")
    k.box("side_exit", 838, 866, -640, -500, 330, 720, True, "Çamurluk arkası çıkış")
    ribbon(k, "hood_panel", top, -330, 330, note="Kaputtan kuyruğa siyah bant"); ribbon(k, "deck_panel", deck, -600, 600, note="Boydan boya siyah kuyruk"); k.box("roof_panel", -480, 480, 60, 550, 1330, 1357, note="Siyah tavan arkası")
    lower(k, D, [(1885,228),(1995,318),(2110,520),(2060,520),(1890,320)], 730)
    diffuser(k, 660, 1700, 2180, 215, 400, (120, 350, 590)); k.px("spine_fin", ccw([(1330,1040),(1900,1580),(2230,1580),(2110,1050),(1960,980)]), -20, 20, note="Kanadı ikiye bölen sırt yüzgeci")
    k.px("wing", ccw([(1830,1455),(1860,1500),(2210,1545),(2215,1505)]), 24, 925, True, "İki parçalı arka kanat"); k.px("wing_strut", ccw([(1830,985),(1900,1485),(2010,1485),(2010,1005)]), 600, 632, True, "Kanat ayağı")
    endplates(p, [(1780,1330),(1780,1520),(2260,1620),(2260,1330)], 925)
    w = c.part("ice", "buz mavisi çizgiler", ICE)
    ribbon(w, "hood_line", top, 344, 384, mir=True, note="Kaput ince çizgisi"); ribbon(w, "deck_line", deck, 612, 652, mir=True, note="Kuyruk ince çizgisi"); w.box("roof_line", -480, 480, 15, 48, 1330, 1357, note="Tavan ince çizgisi"); w.px("gurney", ccw([(2190,1535),(2190,1590),(2225,1595),(2225,1530)]), 24, 922, True, "Kanat dudağı")
    slash(w, "door_slash", D+10, 300, 350, 330, 760, .7, note="Eğik çizgiler"); slash(w, "door_slash", D+10, 420, 540, 330, 760, .7); w.box("splitter_edge", -540, 540, -2304, -2280, 180, 212, note="Splitter kenarı"); w.box("end_sponsor", 948, 962, 1850, 2170, 1385, 1465, True, "Uç levha bloğu")
    t = c.part("plates", "beyaz plakalar", WHITE); slash(t, "door_plate", D+10, -430, 110, 350, 745, .3, note="Numara plakası"); t.box("rear_plate", -190, 190, 2100, 2136, 640, 850, note="Arka numara plakası")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "11", 310, D+18, -100, 548); rear_no(n, "11", 165, 2136, 0, 745)
    mirror(c, ICE, 640, 765, 945, -430, -335, 965, 1055)
    cage(c, 600, 865, 435, 1292, 400, (1150, 915)); driver(c, 265, 60, 1020, "#2B3040", WHITE, RED)
    s = c.part("stops", "stoplar", STOP); s.py("tail_lamp", ccw([(420,860),(800,860),(790,560),(730,560),(720,790),(440,790)]), 2095, 2140, True, "Köşeyi dönen stop")
    rainlight(c, -34, 34, 2150, 2245, 1180, 1520)
    outlet(c, 440, 700, 440, 535, 2020, 2200); tow(c, -270, 2112, 560, (400, 460, -2270, -2130, 240, 380))
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(420,545),(790,590),(790,645),(450,605)]), -2062, -1860, True, "Çekik far")
    wiper(c, -180, (-640,925), (-190,1262)); wheels(c, R, 310, 300, 5, SILVER); return c

def nightsedan():
    c = Car("nightsedan", "Gece sedanı"); p = c.part("paint", "boyalı gövde", INDIGO); D = 850; R = 440
    c.body(p, [(-1990,245),(-2090,340),(-2120,690),(-2000,810),(-880,930),(1380,985),(2010,1000),(2110,930),(2085,420),(1970,245)],
        [(-660,-2140),(660,-2140),(835,-1960),(D,-1000),(D,1880),(800,2115),(-800,2115),(-D,1880),(-D,-1000),(-835,-1960)],
        [(-790,235),(790,235),(D+10,335),(D+10,820),(740,1005),(-740,1005),(-D-10,820),(-D-10,335)], "Üç hacimli keskin gövde")
    boxflare(c, p, R, 595, 745, 1012, (15, 15), 28)
    c.cabin(p, (735,-780,1350), 930, (580,-210,860), 1425, "Alçak sedan kabini")
    hollow(p, (640,-570,1210), 880, (520,-150,800), 1375, [[(-560,1005),(140,1005),(140,1355),(-170,1355)], [(235,1005),(990,1005),(770,1355),(235,1355)]], [(-600,1035),(600,1035),(505,1350),(-505,1350)], 1700, 700)
    windscreen(c, [(-650,985),(650,985),(540,1378),(-540,1378)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-720,-2220),(720,-2220),(940,-2030),(940,-1740),(-940,-1740),(-940,-2030)], 175, 218, note="Ön splitter"); k.box("skirt", 790, 980, -740, 740, 186, 245, True, "Yan etek")
    k.py("grille", [(-700,300),(-580,560),(580,560),(700,300)], -2116, -2000, note="Alçak geniş hava girişi"); k.py("rear_panel", [(-795,455),(-810,900),(810,900),(795,455)], 2030, 2112, note="Koyu arka panel")
    for y in (-1420, -1200): k.box("louver", 785, 955, y-60, y+60, 925, 1012, True, "Çamurluk ızgarası" if y < -1300 else "")
    k.px("hood_vent", ccw([(-1620,842),(-1200,888),(-1200,912),(-1620,866)]), 180, 330, True, "Kaput havalandırması"); k.box("side_exit", 838, 866, -650, -520, 335, 690, True, "Çamurluk arkası çıkış")
    lower(k, D, [(1955,232),(2090,415),(2090,470),(2030,470),(1940,300)], 760)
    diffuser(k, 690, 1740, 2160, 215, 385, (0, 240, 480, 670)); k.px("blade", ccw([(1800,1395),(1830,1440),(2170,1480),(2175,1440)]), -768, 768, note="Yüzgeçleri bağlayan kanat"); k.px("blade_low", ccw([(1960,1205),(1980,1235),(2150,1255),(2152,1228)]), -768, 768, note="Alt ince kanat")
    k.box("roof_vent", -260, 260, 690, 830, 1415, 1470, note="Tavan arkası hava çıkışı")
    p.px("boot_fin", ccw([(1320,960),(1800,1500),(2230,1540),(2110,930)]), 768, 800, True, "Bagaj kenarı yüzgeci")
    w = c.part("livery", "beyaz livre", WHITE)
    w.px("door_field", ccw([(-690,350),(200,350),(560,810),(-690,810)]), D-4, D+18, True, "Kapıda keskin beyaz alan"); ribbon(w, "hood_wedge", [(-1990,812),(-880,932)], -120, 120, note="Kaput şeridi"); w.pz("roof_wedge", [(-570,-190),(570,-190),(570,60),(-570,560)], 1410, 1437, note="Tavanda eğik beyaz alan"); w.box("rear_plate", -205, 205, 2095, 2130, 600, 780, note="Arka numara plakası"); ribbon(w, "boot_stripe", [(1420,986),(2000,1000)], -120, 120, note="Bagaj şeridi")
    a = c.part("accent", "amber livre", AMBER)
    slash(a, "door_slash", D+10, 330, 440, 350, 810, .78, note="Amber eğik şerit"); slash(a, "door_slash", D+10, 500, 540, 350, 810, .78); a.pz("roof_slash", [(-570,620),(570,120),(570,210),(-570,710)], 1410, 1437, note="Tavan şeridi"); a.box("splitter_edge", -700, 700, -2234, -2210, 180, 214, note="Splitter kenarı"); a.px("fin_block", ccw([(1810,1360),(1850,1470),(2190,1505),(2165,1395)]), 800, 812, True, "Yüzgeç bloğu"); a.px("gurney", ccw([(2150,1475),(2150,1525),(2185,1528),(2185,1472)]), -766, 766, note="Kanat dudağı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "46", 290, D+18, -260, 570); roof_no(n, "46", 330, 1437, 40, 150); rear_no(n, "46", 135, 2130, 0, 690)
    mirror(c, AMBER, 690, 790, 975, -540, -435, 1000, 1095)
    cage(c, 640, 900, 515, 1372, 560, (1130, 930)); driver(c, 290, 60, 1085, "#E9EDF4", AMBER, BLACK, 150)
    s = c.part("stops", "stoplar", STOP); s.box("stop_bar", -800, 800, 2085, 2128, 838, 880, note="Boydan boya ince stop"); s.py("stop_end", ccw([(720,838),(800,838),(790,560),(750,560)]), 2085, 2128, True, "Aşağı inen stop ucu")
    rainlight(c, -300, 300, 2146, 2182, 1180, 1212, .12)
    outlet(c, 420, 690, 445, 540, 2020, 2190); tow(c, 330, 2112, 660, (-600, -540, -2210, -2080, 235, 375), RED)
    l = c.part("lamps", "farlar", LAMP); l.pz("headlamp", ccw([(400,-2138),(664,-2156),(848,-1968),(848,-1880),(400,-1900)]), 655, 700, True, "Köşeyi dönen ince far"); l.box("fog_lamp", 690, 740, -2126, -2000, 330, 560, True, "Dik gündüz ışığı")
    wiper(c, -200, (-740,965), (-290,1355)); wheels(c, R, 310, 300, 7, AMBER); return c

def widegt():
    c = Car("widegt", "Geniş GT"); p = c.part("paint", "boyalı gövde", SILV); R = 440; D = 830
    top = [(-2160,440),(-1840,645),(-900,825),(-300,872)]
    c.body(p, [(-2050,220),(-2190,300),(-2170,430),(-1840,645),(-900,825),(-300,872),(1250,930),(1900,955),(2140,940),(2155,500),(2020,300),(1900,220)],
        [(-640,-2210),(640,-2210),(860,-1930),(870,-950),(D,-500),(D,500),(885,850),(885,2000),(840,2170),(-840,2170),(-885,2000),(-885,850),(-D,500),(-D,-500),(-870,-950),(-860,-1930)],
        [(-820,215),(820,215),(890,320),(890,740),(740,965),(-740,965),(-890,740),(-890,320)], "Yere yapışık, kalçaları geniş gövde")
    boxflare(c, p, R, 640, 760, 1015, (-10, 60), 20)
    c.cabin(p, (720,-580,1560), 850, (510,50,620), 1255, "Basık kabin")
    hollow(p, (640,-350,1290), 800, (450,105,560), 1205, [[(-350,920),(320,920),(320,1195),(20,1195)], [(415,920),(1060,920),(690,1195),(415,1195)]], [(-560,955),(560,955),(440,1190),(-440,1190)], 1700, 480)
    windscreen(c, [(-630,900),(630,900),(470,1212),(-470,1212)], 100)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-660,-2320),(660,-2320),(985,-2060),(985,-1740),(-985,-1740),(-985,-2060)], 160, 205, note="Geniş splitter"); k.box("skirt", 770, 985, -740, 740, 170, 235, True, "Yan etek"); k.px("skirt_fin", ccw([(430,235),(740,235),(740,400)]), 950, 975, True, "Etek kanatçığı")
    k.py("grille", [(-720,260),(720,260),(560,420),(-560,420)], -2196, -2080, note="Ön hava girişi"); k.py("rear_panel", [(-850,470),(-850,800),(850,800),(850,470)], 2090, 2172, note="Koyu arka panel")
    for y in (-1520, -1380, -1240, -1100): k.box("louver", 740, 960, y-38, y+38, 860, 985, True, "Teker üstü ızgarası" if y == -1520 else "")
    k.px("nostril", ccw([(-1500,712),(-1050,798),(-1050,822),(-1500,736)]), 90, 430, True, "Kaput hava çıkışı"); k.px("hip_intake", ccw([(560,420),(720,760),(850,760),(850,420)]), 780, 900, True, "Kalça hava girişi")
    lower(k, D, [(1890,205),(2030,290),(2165,500),(2100,500),(1890,300)], 830)
    diffuser(k, 830, 1640, 2330, 195, 430, (0, 210, 420, 630, 800), "Dev difüzör")
    k.px("tail_base", ccw([(1420,920),(1760,1100),(2320,1190),(2330,1120),(2110,900)]), -820, 820, note="Balina kuyruğu tabanı")
    for i in range(3): k.box("engine_slot", -430, 430, 1290+i*130, 1360+i*130, 940, 1010+i*38, note="Motor kapağı yarıkları" if i == 0 else "")
    p.px("tail_lip", ccw([(2210,1150),(2260,1345),(2350,1360),(2350,1130)]), -915, 915, note="Kalkık arka kenar"); p.px("tail_side", ccw([(1560,960),(1760,1170),(2262,1345),(2330,1130),(2100,920)]), 822, 915, True, "Kuyruğun yan kenarı")
    r = c.part("accent", "kırmızı livre", FLAG)
    r.px("tail_line", ccw([(2255,1343),(2255,1385),(2360,1398),(2360,1300),(2348,1300),(2348,1356)]), -915, 915, note="Kuyruk dudağı"); ribbon(r, "hood_stripe", top, 455, 640, mir=True, note="Kaput şeritleri"); r.box("roof_stripe", 300, 440, 60, 610, 1240, 1267, True, "Tavan şeritleri")
    slash(r, "door_slash", D, 60, 230, 330, 720, .8, note="Eğik kırmızı şerit"); slash(r, "door_slash", D, 290, 340, 330, 720, .8); r.box("splitter_edge", -640, 640, -2335, -2310, 165, 200, note="Splitter kenarı")
    n = c.part("number", "yarış numarası", BLACK); w = c.part("plates", "beyaz plakalar", WHITE)
    slash(w, "door_plate", D, -500, -70, 340, 710, .2, note="Numara plakası"); side_no(n, "8", 300, D+9, -248, 525); roof_no(n, "8", 440, 1255, 330); w.box("rear_plate", -200, 200, 2155, 2192, 590, 770, note="Arka numara plakası"); rear_no(n, "8", 145, 2192, 0, 680); w.box("lip_sponsor", -600, 600, 2342, 2364, 1190, 1270, note="Kuyruk üstü blok")
    mirror(c, FLAG, 620, 770, 960, -330, -235, 920, 1005)
    cage(c, 600, 830, 445, 1202, 420, (1100, 860)); driver(c, 270, 100, 930, "#C9D2DE", FLAG, WHITE, 145)
    s = c.part("stops", "stoplar", STOP)
    for i in range(3): s.py("tail_slash", ccw([(520+i*115,560),(585+i*115,560),(545+i*115,770),(480+i*115,770)]), 2150, 2196, True, "Üçlü eğik stop" if i == 0 else "")
    rainlight(c, -36, 36, 2300, 2352, 440, 580)
    outlet(c, 500, 800, 350, 440, 2080, 2310); tow(c, 340, 2172, 690, (430, 490, -2300, -2150, 215, 350))
    l = c.part("lamps", "farlar", LAMP)
    for i in range(3): l.loft("headlamp", "xz(1860)", box2(560+i*95, 630+i*95, 560, 640), "xz(2150)", box2(480+i*95, 550+i*95, 440, 500), True, "Üç dilimli far" if i == 0 else "")
    wiper(c, 0, (-540,880), (-20,1212), amount=38); wheels(c, R, 310, 305, 8, BLACK); return c

def rallyhatch():
    c = Car("rallyhatch", "Ralli hatch"); p = c.part("paint", "boyalı gövde", ORANGE); D = 840; R = 450
    c.body(p, [(-1870,300),(-1960,390),(-1960,760),(-1830,880),(-900,985),(1450,1045),(1860,1045),(1935,960),(1935,480),(1820,300)],
        [(-680,-1975),(680,-1975),(810,-1800),(D,-1000),(D,1750),(800,1940),(-800,1940),(-D,1750),(-D,-1000),(-810,-1800)],
        [(-780,290),(780,290),(D+10,390),(D+10,880),(745,1050),(-745,1050),(-D-10,880),(-D-10,390)], "Kısa, yüksek ralli gövdesi")
    boxflare(c, p, R, 595, 740, 1015, (35, 35), 22, 340)
    c.cabin(p, (750,-930,1790), 970, (625,-400,1520), 1575, "Dik arkalı yüksek kabin")
    hollow(p, (650,-720,1600), 910, (565,-340,1430), 1520, [[(-710,1050),(210,1050),(210,1500),(-350,1500)], [(310,1050),(1130,1050),(1000,1500),(310,1500)]], None, 0, 0)
    windscreen(c, [(-670,1025),(670,1025),(580,1525),(-580,1525)], -100)
    g = c.part("rear_glass", "koyu arka cam", GLASS); g.px("rear_glass", ccw([(1755,1090),(1575,1490),(1480,1490),(1660,1090)]), -570, 570, note="Kapalı arka cam")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-700,-2050),(700,-2050),(930,-1890),(930,-1760),(-930,-1760),(-930,-1890)], 230, 290, note="Kalın alt koruma"); k.box("skirt", 780, 975, -740, 740, 235, 310, True, "Yan etek")
    k.py("grille", [(-640,370),(-700,640),(700,640),(640,370)], -1972, -1880, note="Büyük ön ızgara"); k.px("roof_scoop", ccw([(-200,1565),(-200,1700),(-90,1710),(430,1580)]), -150, 150, note="Tavan kepçesi"); k.py("rear_panel", [(-790,460),(-790,700),(790,700),(790,460)], 1880, 1962, note="Koyu tampon")
    lower(k, D, [(1815,285),(1940,430),(1960,530),(1900,530),(1810,350)], 740, z1=400, sill=290)
    diffuser(k, 640, 1600, 1990, 260, 420, (180, 420, 610)); k.px("wing_low", ccw([(1400,1570),(1450,1625),(1900,1690),(1905,1650),(1600,1560)]), -640, 640, note="Alt tavan kanadı")
    p.px("wing_top", ccw([(1560,1870),(1590,1915),(2020,1985),(2025,1940)]), -700, 700, note="Üst tavan kanadı"); k.px("wing_fin", ccw([(1520,1600),(1600,1885),(1960,1945),(1870,1660)]), 190, 214, True, "Dik kanat bölmeleri"); p.px("wing_side", ccw([(1420,1560),(1530,1930),(2060,2020),(2000,1600),(1600,1540)]), 640, 700, True, "Kanat yan levhası")
    for x in (330,): k.px("hood_vent", ccw([(-1520,912),(-1150,954),(-1150,980),(-1520,938)]), x-110, x+110, True, "Kaput havalandırması")
    b = c.part("belt", "lacivert alt bölüm", NAVY); b.px("belt", ccw([(-700,400),(760,400),(760,560),(-420,690),(-700,690)]), D-4, D+18, True, "Lacivert yan bölüm"); ribbon(b, "hood_block", [(-1830,882),(-900,987)], -180, 180, note="Kaput bloğu"); b.pz("roof_block", [(-610,480),(610,40),(610,1400),(-610,1400)], 1560, 1588, note="Tavanda eğik lacivert alan")
    b.px("gurney", ccw([(2005,1945),(2005,2030),(2040,2034),(2040,1942)]), -640, 640, note="Üst kanat dudağı")
    w = c.part("livery", "beyaz livre", WHITE); slash(w, "door_plate", D+18, -390, 130, 420, 800, .15, note="Numara plakası"); slash(w, "door_slash", D+12, 300, 380, 400, 860, .6, note="Eğik beyaz şerit"); slash(w, "door_slash", D+12, 450, 480, 400, 860, .6); w.pz("roof_slash", [(-610,370),(610,-70),(610,0),(-610,440)], 1560, 1588, note="Tavan şeridi"); w.box("rear_plate", -210, 210, 1945, 1982, 715, 915, note="Arka numara plakası")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "35", 280, D+27, -100, 610); roof_no(w, "35", 400, 1588, 740); rear_no(n, "35", 150, 1982, 0, 815)
    mirror(c, NAVY, 700, 800, 985, -660, -550, 1060, 1170)
    cage(c, 650, 930, 570, 1518, 780, (1450, 960)); driver(c, 300, 80, 1180, NAVY, ORANGE, WHITE, 155)
    f = c.part("flaps", "çamurluk paçaları", FLAG); f.box("mud_flap", 760, 995, 1822, 1850, 130, 420, True, "Çamur paçası"); c.move("mud_flaps", ["flaps"], "swing", (0, 1836, 420), (1, 0, 0), 9, 1.6)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 700, 800, 1890, 1962, 720, 1000, True, "Dik köşe stopu"); s.px("tail_upper", ccw([(1790,1060),(1640,1410),(1600,1410),(1750,1060)]), 610, 670, True, "Cam kenarında yükselen stop")
    rainlight(c, -230, 230, 1885, 1925, 1652, 1688, .12)
    outlet(c, 380, 640, 480, 570, 1880, 2050); tow(c, -330, 1962, 615, (400, 460, -2060, -1930, 300, 430))
    d = c.part("pods", "kaput lambası kutusu", BLACK); d.box("pod_bar", -620, 620, -1905, -1790, 850, 1080, note="Kaput lambası kutusu"); l = c.part("lamps", "farlar", LAMP); l.pz("headlamp", ccw([(540,-1974),(684,-1990),(824,-1808),(824,-1700),(540,-1700)]), 675, 785, True, "Köşeyi dönen far")
    for x in (170, 465): l.box("pod_lamp", x-125, x+125, -1920, -1890, 885, 1045, True, "Gece etabı lambası" if x == 170 else "")
    wiper(c, -200, (-890,1010), (-480,1470)); wiper(c, 0, (1752,1100), (1610,1415), 1, amount=40, name="rear_wiper"); wheels(c, R, 310, 290, 6, WHITE); return c

def longtail():
    c = Car("longtail", "Uzun kuyruk"); p = c.part("paint", "boyalı gövde", EMERALD); R = 430; D = 850
    top = [(-2110,435),(-1780,610),(-800,805),(-330,850)]
    c.body(p, [(-2010,220),(-2140,300),(-2120,430),(-1780,610),(-800,805),(-300,853),(700,900),(1500,880),(2330,770),(2400,710),(2390,500),(2180,260),(2040,220)],
        [(-560,-2160),(560,-2160),(850,-1880),(D,-900),(D,1500),(640,2410),(-640,2410),(-D,1500),(-D,-900),(-850,-1880)],
        [(-800,215),(800,215),(D+10,320),(D+10,660),(690,910),(-690,910),(-D-10,660),(-D-10,320)], "Geriye doğru incelen uzun gövde")
    boxflare(c, p, R, 600, 730, 1008, (-25, 0), 30)
    p.px("spat", ccw([(760,470),(1840,470),(1640,850),(960,850)]), 1006, 1026, True, "Arka tekerin yarısını örten kapak")
    c.cabin(p, (620,-650,960), 830, (410,-70,400), 1235, "Damla kabin")
    hollow(p, (540,-430,800), 780, (350,-25,360), 1185, [[(-410,905),(660,905),(420,1170),(10,1170)]], None, 0, 0)
    windscreen(c, [(-540,880),(540,880),(372,1195),(-372,1195)], -20)
    p.px("engine_cover", ccw([(330,850),(330,1232),(520,1232),(1500,1000),(2250,790),(2250,700)]), -250, 250, note="Kuyruğa inen motor kapağı")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-620,-2270),(620,-2270),(960,-2020),(960,-1740),(-960,-1740),(-960,-2020)], 165, 208, note="Ön splitter"); k.box("skirt", 780, 975, -740, 740, 178, 238, True, "Yan etek")
    k.py("grille", [(-540,255),(540,255),(420,400),(-420,400)], -2146, -2030, note="Ön hava girişi"); k.py("rear_panel", [(-630,430),(-630,690),(630,690),(630,430)], 2340, 2415, note="Koyu arka panel")
    for i in range(4): y = 720+i*230; z = 1232-(y-520)*.237; k.px("engine_slot", ccw([(y,z-60),(y,z+14),(y+110,z-12),(y+110,z-90)]), -190, 190, note="Motor kapağı yarıkları" if i == 0 else "")
    k.px("side_intake", ccw([(560,470),(720,690),(850,690),(850,470)]), 790, 866, True, "Yan hava girişi"); k.box("roof_intake", -110, 110, -20, 330, 1225, 1325, note="Tavan hava girişi")
    for y in (-1440, -1300, -1160): k.box("louver", 740, 940, y-40, y+40, 850, 965, True, "Teker üstü ızgarası" if y == -1440 else "")
    lower(k, D, [(2040,205),(2190,250),(2405,495),(2405,560),(2330,560),(2050,300)], 600)
    diffuser(k, 600, 1850, 2540, 200, 420, (0, 200, 400, 570), "Uzun difüzör")
    p.px("tail_fin", ccw([(1050,860),(1700,1260),(2520,1330),(2480,860),(2330,700),(1500,800)]), 560, 592, True, "Kuyruk boyunca uzanan yüzgeç")
    k.px("wing", ccw([(2030,1195),(2060,1240),(2330,1265),(2335,1230)]), -558, 558, note="Yüzgeçler arasında alçak kanat")
    ribbon(k, "tail_panel", [(1500,882),(2330,772)], 285, 545, mir=True, note="Yüzgeçler arası siyah kuyruk"); f = c.part("flap", "kanat flabı", WHITE); f.px("flap", ccw([(2335,1255),(2340,1290),(2520,1385),(2535,1355)]), -552, 552, note="Açılan flap"); c.move("wing_flap", ["flap"], "swing", (0, 2340, 1270), (1, 0, 0), 9, .45)
    w = c.part("livery", "beyaz livre", WHITE); ribbon(w, "nose_stripe", top, 120, 230, mir=True, note="Burun çizgileri"); ribbon(w, "nose_wing", [(-1780,612),(-1000,767)], 470, 640, mir=True, note="Kaput kenar bloğu")
    slash(w, "door_plate", D+10, -520, 0, 340, 655, .25, note="Numara plakası"); slash(w, "door_slash", D+10, 160, 250, 330, 655, .8, note="Eğik şerit"); slash(w, "door_slash", D+10, 310, 340, 330, 655, .8); w.px("fin_field", ccw([(1560,1000),(1760,1235),(2130,1268),(1960,1000)]), 590, 604, True, "Yüzgeçte beyaz alan"); w.box("rear_plate", -190, 190, 2395, 2434, 500, 672, note="Arka numara plakası")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "50", 260, D+18, -225, 498); rear_no(n, "50", 125, 2434, 0, 586)
    n.px("spat_slash", ccw([(980,480),(1100,480),(1300,840),(1180,840)]), 1020, 1036, True, "Teker kapağında siyah çizgi"); n.px("spat_slash", ccw([(1170,480),(1210,480),(1410,840),(1370,840)]), 1020, 1036, True)
    mirror(c, WHITE, 540, 700, 890, -430, -340, 900, 985)
    cage(c, 510, 810, 345, 1182, 330, None); driver(c, 0, 20, 900, "#23262E", WHITE, EMERALD, 145)
    s = c.part("stops", "stoplar", STOP); s.box("fin_stop", 555, 597, 2480, 2522, 900, 1250, True, "Yüzgeç ucunda dik stop"); s.py("tail_corner", ccw([(400,690),(630,690),(630,600),(590,600),(590,650),(400,650)]), 2390, 2432, True, "İnce köşe stopu")
    rainlight(c, -210, 210, 2322, 2356, 1206, 1236, .12)
    outlet(c, 330, 560, 452, 540, 2330, 2500); tow(c, -265, 2415, 600, (400, 460, -2250, -2110, 220, 340))
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(480,470),(770,520),(770,580),(520,535)]), -2048, -1780, True, "Bıçak far")
    wiper(c, 0, (-610,860), (-120,1202), amount=36); wheels(c, R, 310, 300, 8, WHITE); return c

ALL = [wetcoupe, nightsedan, widegt, rallyhatch, longtail]
