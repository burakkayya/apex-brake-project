"""Dağ Geçidi araçları: sonbaharda dar dağ yolunda yarışan beş araç. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Siluetler: kırmızı bağlama çamurluklu köşeli drift coupe, yüksek duruşlu dağ sedanı, arkası boru şasi olan hafif hatch, açık kabinli roadster, dev kanatlı tırmanış canavarı.
Yarış donanımı işlevleri (kafes, sürücü, numara, difüzör, egzoz) yarış pisti araçlarındaki ortak yardımcılardır; gövdelerin hepsi bu dünyaya özgüdür.
Arka ve ön yüz okunmasın diye: egzoz yandadır ya da tek dikdörtgen çıkıştır, plaka egzoz çizgisinin üstündedir, yuvarlak far yoktur."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
RED, WHITE, PINE, OCHRE, CYAN, AMBER = "#C8362B", "#F4F2EA", "#1F5138", "#DB9A16", "#1FA3C8", "#F08A2C"
YELLOW = "#FFC928"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, GOLD = "#23262E", "#3A404B", "#1E2A40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#C99A3C"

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

def driftcoupe():
    c = Car("driftcoupe", "Drift coupe"); p = c.part("paint", "boyalı gövde", WHITE); D = 830; R = 435
    top = [(-2040,640),(-760,900),(-200,940)]
    c.body(p, [(-2030,240),(-2090,330),(-2100,520),(-2040,640),(-760,900),(-200,940),(1250,985),(1960,1030),(2050,1035),(2070,975),(2060,500),(1960,300),(1900,240)],
        [(-640,-2120),(640,-2120),(790,-1960),(D,-1000),(D,1850),(800,2080),(-800,2080),(-D,1850),(-D,-1000),(-790,-1960)],
        [(-780,230),(780,230),(D+10,330),(D+10,800),(700,1040),(-700,1040),(-D-10,800),(-D-10,330)], "Kama burunlu, köşeli coupe gövdesi")
    f = c.part("flares", "kırmızı bağlama çamurluk", RED); bolted(c, p, f, R, 598, 745, 1022, (5, 40), 22)
    c.cabin(p, (710,-640,1640), 900, (560,-70,780), 1395, "Uzun arka camlı kabin")
    hollow(p, (625,-430,1470), 850, (500,-15,715), 1342, [[(-430,980),(330,980),(330,1335),(-60,1335)], [(430,980),(1230,980),(800,1335),(430,1335)]], [(-560,1015),(560,1015),(475,1330),(-475,1330)], 1900, 500)
    windscreen(c, [(-620,955),(620,955),(520,1350),(-520,1350)], 0)
    k = c.part("carbon", "siyah parçalar", BLACK)
    ribbon(k, "hood_panel", top[:2], -520, 520, 14, note="Mat siyah kaput"); k.box("roof_panel", -520, 520, -40, 750, 1380, 1407, note="Siyah tavan")
    k.pz("splitter", [(-660,-2230),(660,-2230),(930,-1990),(930,-1740),(-930,-1740),(-930,-1990)], 175, 220, note="Ön splitter"); k.box("skirt", 780, 965, -740, 740, 190, 250, True, "Yan etek")
    k.py("grille", [(-660,300),(660,300),(620,480),(-620,480)], -2130, -2040, note="Yatay hava girişi"); k.py("rear_panel", [(-770,600),(-790,900),(790,900),(770,600)], 2040, 2098, note="Boydan boya koyu arka panel")
    for y in (-1480, -1300, -1120): k.box("louver", 800, 965, y-45, y+45, 940, 985, True, "Çamurluk ızgarası" if y == -1480 else "")
    lower(k, D, [(1890,228),(1985,318),(2085,560),(2030,560),(1890,320)], 720); diffuser(k, 600, 1700, 2150, 215, 330, (150, 360, 560))
    k.px("wing_strut", ccw([(1640,990),(1840,1600),(1950,1600),(1880,1020)]), 470, 505, True, "Kanat ayağı")
    w = c.part("wing", "kırmızı kanat", RED); w.px("wing", ccw([(1790,1580),(1815,1630),(2180,1690),(2200,1650)]), -905, 905, note="Yüksek drift kanadı")
    endplates(k, [(1740,1470),(1740,1660),(2250,1745),(2250,1470)], 902)
    slash(w, "door_flash", D+10, -640, -430, 330, 800, .55, note="Eğik kırmızı şerit"); slash(w, "door_flash", D+10, 300, 370, 330, 800, .55); ribbon(w, "deck_band", [(1660,1011),(1960,1031),(2040,1036)], -640, 640, 12, note="Bagaj bandı")
    b = c.part("bar", "arka boru tampon", RED); b.box("crash_bar", -640, 640, 2120, 2176, 470, 526, note="Boru tampon"); b.box("bar_mount", 420, 476, 2030, 2130, 475, 521, True, "Tampon bağlantısı"); b.box("bar_rung", 180, 226, 2124, 2172, 400, 475, True, "Tampon dikmesi")
    y = c.part("accent", "sarı bloklar", YELLOW); slash(y, "sponsor", D+10, 440, 600, 360, 450, .3, note="Sponsor bloğu"); y.box("end_sponsor", 924, 940, 1850, 2150, 1520, 1610, True, "Uç levha bloğu"); y.box("wing_sponsor", -330, 330, 2186, 2204, 1640, 1672, note="Kanat arkası bloğu")
    pl = c.part("plate", "numara alanları", "#FBFBF7"); pl.box("roof_plate", -290, 290, 60, 640, 1396, 1420, note="Tavan numara alanı"); pl.box("rear_plate", -230, 230, 2085, 2112, 650, 820, note="Arka numara alanı"); slash(pl, "door_plate", D+12, -330, 200, 360, 790, .2, note="Numara plakası")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "18", 300, D+20, -20, 575); roof_no(n, "18", 430, 1420, 350); rear_no(n, "18", 125, 2112, 0, 735)
    mirror(c, RED, 650, 760, 950, -430, -330, 990, 1080); cage(c, 610, 870, 470, 1338, 470, (1240, 930), color=RED); driver(c, 270, 90, 1050, "#2B3040", WHITE, RED)
    s = c.part("stops", "stoplar", STOP); s.box("tail_strip", -745, 745, 2085, 2124, 852, 892, note="Boydan boya ışık çizgisi"); s.py("tail_lamp", ccw([(560,690),(738,690),(748,856),(560,856)]), 2085, 2128, True, "Dış köşede stop")
    a = c.part("strap", "çekme kayışı", YELLOW); a.box("tow_strap", -590, -520, 2150, 2182, 250, 500, note="Sallanan arka çekme kayışı"); c.move("tow_strap", ["strap"], "swing", (-555, 2166, 500), (0, 1, 0), 16, 1.5)
    outlet(c, 330, 590, 330, 420, 1980, 2210); hook = c.part("tow", "ön çekme kancası", YELLOW); hook.box("front_strap", 440, 500, -2210, -2080, 230, 380, note="Ön çekme kayışı")
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(430,545),(760,545),(740,610),(430,610)]), -2118, -1960, True, "İnce yatay far")
    wheels(c, R, 320, 300, 6, SILVER); return c

def mountsedan():
    c = Car("mountsedan", "Dağ sedanı"); p = c.part("paint", "boyalı gövde", PINE); D = 840; R = 455
    hood = [(-1960,850),(-820,970)]
    c.body(p, [(-1990,280),(-2070,360),(-2075,740),(-1960,850),(-820,970),(1400,1035),(1960,1055),(2030,990),(2030,460),(1930,280)],
        [(-700,-2090),(700,-2090),(810,-1950),(D,-1000),(D,1850),(810,2040),(-810,2040),(-D,1850),(-D,-1000),(-810,-1950)],
        [(-790,270),(790,270),(D+10,370),(D+10,870),(730,1070),(-730,1070),(-D-10,870),(-D-10,370)], "Yüksek duruşlu sedan gövdesi")
    boxflare(c, p, R, 595, 745, 1005, (15, 25), 40)
    c.cabin(p, (740,-790,1480), 960, (605,-250,1000), 1510, "Dik sedan kabini")
    hollow(p, (640,-590,1330), 900, (548,-190,940), 1455, [[(-590,1040),(150,1040),(150,1440),(-220,1440)], [(250,1040),(1000,1040),(900,1440),(250,1440)]], [(-620,1075),(620,1075),(530,1435),(-530,1435)], 1800, 760)
    windscreen(c, [(-660,1020),(660,1020),(565,1460),(-565,1460)], 0)
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-740,-2180),(740,-2180),(920,-1990),(920,-1750),(-920,-1750),(-920,-1990)], 215, 262, note="Ön splitter"); k.box("skirt", 790, 955, -720, 720, 235, 295, True, "Yan etek")
    k.py("grille", [(-640,330),(640,330),(600,580),(-600,580)], -2100, -2000, note="Büyük ön hava girişi"); k.py("rear_panel", [(-780,470),(-800,745),(800,745),(780,470)], 2000, 2054, note="Koyu tampon")
    k.box("roof_vent", -200, 200, -150, 160, 1500, 1600, note="Tavan hava girişi"); k.box("scoop_mouth", -250, 250, -1320, -1270, 935, 1035, note="Kaput kepçesi ağzı")
    p.px("hood_scoop", ccw([(-1290,900),(-1290,1050),(-820,1070),(-700,960)]), -280, 280, note="Kaput kepçesi")
    for y in (-1420, -1200): k.box("louver", 790, 950, y-50, y+50, 1000, 1034, True, "Çamurluk ızgarası" if y < -1300 else "")
    lower(k, D, [(1920,268),(2040,440),(2040,490),(1990,490),(1920,330)], 740, z1=385, sill=270); diffuser(k, 640, 1700, 2090, 255, 370, (130, 370, 590))
    # yüksek tek parça ralli kanadı: iki yan levha, ortada üç dik kanatçık
    p.px("wing_side", ccw([(1520,1030),(1660,1520),(2160,1600),(2160,1430),(1980,1040)]), 640, 690, True, "Ralli kanadı yan levhası")
    p.px("wing", ccw([(1640,1490),(1670,1545),(2150,1625),(2170,1580)]), -760, 760, note="Yüksek ana kanat"); k.px("wing_lower", ccw([(1760,1250),(1775,1285),(2130,1335),(2140,1300)]), -645, 645, note="Alt kanat")
    k.px("wing_fin", ccw([(1900,1290),(1900,1560),(2110,1590),(2110,1320)]), 190, 215, True, "Dik kanatçık"); k.box("wing_fin", -13, 13, 1900, 2110, 1300, 1580)
    a = c.part("accent", "turuncu livre", AMBER)
    a.px("side_wedge", ccw([(-700,390),(700,390),(700,500),(-700,760)]), D-4, D+20, True, "Yan kama şerit"); ribbon(a, "hood_edge", hood, 520, 660, mir=True, note="Kaput kenar şeridi"); a.box("wing_edge", -758, 758, 2150, 2182, 1570, 1622, note="Kanat arka kenarı"); a.box("splitter_edge", -720, 720, -2196, -2172, 220, 258, note="Splitter kenarı")
    w = c.part("livery", "beyaz livre", WHITE); w.box("roof_panel", -560, 560, 200, 960, 1495, 1523, note="Beyaz tavan arkası"); w.box("rear_plate", -240, 240, 2046, 2072, 560, 730, note="Arka numara alanı"); slash(w, "door_plate", D+14, -280, 230, 430, 860, .15, note="Numara plakası"); ribbon(w, "deck_band", [(1500,1039),(1940,1054)], -560, 560, note="Bagaj paneli"); w.box("side_sponsor", 688, 702, 1860, 2100, 1400, 1470, True, "Kanat yan bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "63", 290, D+22, 10, 645); roof_no(n, "63", 480, 1523, 590); rear_no(n, "63", 125, 2072, 0, 645)
    pod = c.part("lightpod", "tavan önü ışık rafı", BLACK); pod.px("light_pod", ccw([(-1990,860),(-2060,900),(-2060,1040),(-1900,1060),(-1860,870)]), -430, 430, note="Kaput üstü ışık rafı")
    mirror(c, AMBER, 700, 790, 980, -580, -470, 1030, 1130); cage(c, 650, 920, 540, 1452, 660, (1260, 960), color=SILVER); driver(c, 300, 60, 1130, "#E9EDF4", AMBER, BLACK, 155)
    s = c.part("stops", "stoplar", STOP); s.box("tail_bar", -800, 800, 2020, 2064, 850, 910, note="Boydan boya stop çizgisi"); s.box("tail_corner", 690, 800, 2020, 2064, 770, 855, True, "Stop köşesi"); s.box("third_stop", -220, 220, 2136, 2158, 1345, 1375, note="Kanat altı stop")
    e = c.part("antenna", "telsiz anteni", CARBON); e.box("antenna", 440, 462, 820, 842, 1500, 1980, note="Telsiz anteni"); c.move("antenna", ["antenna"], "swing", (451, 831, 1520), (1, 0, 0), 9, 1.9)
    flaps(c, AMBER, 735, 975, 1800, 150, 520); outlet(c, -640, -400, 400, 500, 1960, 2140); tow(c, 520, 2054, 560, (560, 620, -2180, -2060, 270, 400), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(470,650),(800,650),(800,740),(520,740)]), -2094, -1930, True, "Kesik far"); l.box("pod_lamp", -390, 390, -2082, -2050, 925, 1015, note="Tek parça ışık çubuğu")
    wheels(c, R, 300, 295, 7, GOLD); return c

def lighthatch():
    c = Car("lighthatch", "Hafif hatch"); p = c.part("paint", "boyalı gövde", OCHRE); D = 810; R = 440
    hood = [(-1800,790),(-880,920)]
    c.body(p, [(-1840,250),(-1910,340),(-1900,690),(-1800,790),(-880,920),(640,980),(760,985),(900,900),(1700,900),(1830,880),(1830,560),(1700,280),(1640,250)],
        [(-600,-1930),(600,-1930),(760,-1800),(D,-1000),(D,1700),(770,1830),(-770,1830),(-D,1700),(-D,-1000),(-760,-1800)],
        [(-760,240),(760,240),(D+10,340),(D+10,850),(730,1000),(-730,1000),(-D-10,850),(-D-10,340)], "Kısa burunlu hafif gövde")
    boxflare(c, p, R, 575, 715, 1015, (15, 35), 25)
    c.cabin(p, (720,-880,860), 905, (610,-350,760), 1470, "Kısa kabin; arkası açık")
    hollow(p, (630,-660,1000), 860, (555,-290,900), 1415, [[(-650,1000),(230,1000),(230,1400),(-300,1400)], [(330,1000),(700,1000),(700,1400),(330,1400)]], None, 0, 0)
    windscreen(c, [(-650,960),(650,960),(565,1420),(-565,1420)], -100)
    # boru şasi: hatchback çizgisini yalnız borular tamamlar
    f = c.part("tubes", "boru şasi", WHITE); prof = [(700,1462),(1440,1440),(1770,900),(1700,880),(1405,1382),(700,1402)]
    f.px("side_frame", ccw(prof), 560, 618, True, "Hatchback çizgisini çizen boru"); f.px("frame_brace", ccw([(760,900),(820,880),(1430,1390),(1385,1425)]), 565, 612, True, "Çapraz boru")
    for y, z in ((1380, 1386), (1655, 960)): f.box("cross_tube", -565, 565, y, y+52, z, z+52, note="Ara boru" if y < 1500 else "")
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-620,-2030),(620,-2030),(910,-1850),(910,-1700),(-910,-1700),(-910,-1850)], 185, 230, note="Ön splitter"); k.box("skirt", 760, 960, -720, 720, 195, 255, True, "Yan etek")
    k.py("grille", [(-560,300),(560,300),(600,560),(-600,560)], -1946, -1850, note="Ön hava girişi"); k.px("canard", ccw([(-1900,440),(-1700,560),(-1700,585),(-1900,470)]), 745, 890, True, "Ön kanatçık")
    k.py("rear_panel", [(-740,420),(-760,830),(760,830),(740,420)], 1800, 1854, note="Koyu arka panel"); k.box("bay_floor", -640, 640, 850, 1690, 890, 925, note="Motor bölmesi tabanı")
    ribbon(k, "hood_vent", [(-1560,824),(-1180,878)], -340, 340, 14, note="Kaput havalandırması")
    lower(k, D, [(1650,238),(1760,330),(1850,470),(1800,470),(1640,330)], 700); diffuser(k, 600, 1500, 1930, 225, 350, (0, 230, 450))
    k.px("wing", ccw([(1330,1545),(1355,1590),(1800,1660),(1815,1620)]), -800, 800, note="Çatı kanadı"); k.px("wing_leg", ccw([(1330,1400),(1400,1570),(1560,1590),(1440,1400)]), 585, 614, True, "Kanat ayağı")
    endplates(p, [(1290,1480),(1290,1620),(1860,1715),(1860,1560),(1700,1480)], 797)
    e = c.part("engine", "ortadaki motor", METAL); e.box("engine_block", -330, 330, 980, 1480, 915, 1130, note="Açıkta duran motor"); e.box("cam_cover", -270, 270, 1040, 1420, 1125, 1180, note="Motor kapağı")
    t = c.part("trumpets", "hava hunileri", RED); [t.loft("trumpet", "xy(1170)", box2(x-34, x+34, y-34, y+34), "xy(1290)", box2(x-58, x+58, y-58, y+58), True, "Hava hunisi" if y < 1150 else "") for x in (150,) for y in (1110, 1230, 1350)]
    c.move("engine_shake", ["engine", "trumpets"], "slide", (0, 1230, 1050), (1, 0, 0), 7, 9)
    b = c.part("livery", "siyah livre", CARBON); b.px("rear_wedge", ccw([(150,330),(720,330),(720,850),(480,850)]), D-4, D+19, True, "Koyu arka kama"); ribbon(b, "hood_stripe", hood, 430, 600, mir=True, note="Kaput şeritleri")
    w = c.part("plate", "beyaz livre", WHITE); slash(w, "door_plate", D+10, -520, -40, 370, 820, .18, note="Numara plakası"); w.box("roof_plate", -330, 330, -60, 560, 1456, 1484, note="Tavan numara alanı"); w.box("rear_plate", -240, 240, 1840, 1872, 620, 810, note="Arka numara alanı"); w.box("end_sponsor", 820, 834, 1400, 1700, 1560, 1620, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "9", 310, D+18, -240, 595); roof_no(n, "9", 500, 1484, 250); rear_no(n, "9", 145, 1872, 0, 715)
    r = c.part("accent", "kırmızı bloklar", RED); r.box("splitter_edge", -600, 600, -2046, -2020, 190, 226, note="Splitter kenarı"); slash(r, "sponsor", D+19, 520, 640, 380, 470, .35, note="Sponsor bloğu"); r.box("gurney", -796, 796, 1796, 1826, 1622, 1690, note="Kanat dudağı"); r.box("hood_pin", 560, 640, -1760, -1690, 780, 830, True, "Kaput mandalı")
    mirror(c, RED, 680, 760, 950, -640, -530, 990, 1100); cage(c, 640, 880, 545, 1412, 600, None, color=WHITE); driver(c, 290, 60, 1090, "#2B3040", WHITE, OCHRE, 155)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 600, 730, 1840, 1880, 560, 810, True, "Dik dikdörtgen stop"); s.box("third_stop", -300, 300, 1700, 1722, 965, 1005, note="Üçüncü stop")
    outlet(c, -520, -290, 420, 520, 1760, 1990); tow(c, 420, 1854, 500, (420, 480, -2030, -1900, 240, 380), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.loft("headlamp", "xz(1740)", ccw([(500,610),(760,610),(770,700),(540,700)]), "xz(1920)", ccw([(430,590),(690,590),(700,680),(470,680)]), True, "Kısık far")
    wheels(c, R, 320, 290, 4, WHITE); return c

def roadster():
    c = Car("roadster", "Eski usul roadster"); p = c.part("paint", "boyalı gövde", CYAN); D = 700; R = 440
    hood = [(-2060,560),(-1700,740),(-420,880)]
    c.body(p, [(-1960,250),(-2100,340),(-2130,450),(-2060,560),(-1700,740),(-420,880),(150,915),(900,905),(1500,860),(2020,730),(2090,660),(2070,420),(1960,250)],
        [(-460,-2140),(460,-2140),(620,-1900),(D,-700),(D,800),(620,1600),(470,2110),(-470,2110),(-620,1600),(-D,800),(-D,-700),(-620,-1900)],
        [(-620,240),(620,240),(D+10,330),(D+10,690),(540,920),(-540,920),(-D-10,690),(-D-10,330)], "Uzun kaputlu, kuyruğa doğru daralan dar gövde")
    boxflare(c, p, R, 600, 520, 990, (-15, 25), 60)
    c.cab = ((640,-400,840), 860, (560,-200,800), 1100)
    p.loft("cockpit", "xy(620)", box2(-520, 520, -210, 700), "xy(1000)", box2(-560, 560, -240, 740), note="Açık kokpit", cut=True)
    h = c.part("cover", "yolcu tarafı kapağı", CARBON); h.px("tonneau", ccw([(-215,870),(-215,898),(715,930),(715,890)]), -530, -30, note="Yolcu tarafını örten sert kapak"); p.px("headrest", ccw([(660,880),(700,1190),(860,1205),(1560,870),(1500,800)]), 90, 450, note="Sürücü arkasında rüzgâr sırtlığı")
    g = c.part("screen", "alçak ön cam", GLASS); g.px("aeroscreen", ccw([(-420,880),(-385,880),(-150,1110),(-185,1110)]), -545, 545, note="Alçak, yatık ön cam"); g.px("side_screen", ccw([(-390,880),(220,905),(140,960),(-160,1105)]), 545, 565, True, "Yan rüzgârlık")
    m = c.part("hoop", "devrilme kemeri", METAL); hoop(m, "roll_hoop", [(20,900),(80,1330),(460,1330),(520,900)], [(66,900),(120,1284),(420,1284),(474,900)], 640, 688, "Devrilme kemeri", closed=False); m.px("hoop_stay", ccw([(680,1290),(680,1330),(1240,960),(1200,930)]), 250, 290, note="Kemer desteği")
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-480,-2240),(480,-2240),(880,-1980),(880,-1740),(-880,-1740),(-880,-1980)], 175, 220, note="Ön splitter"); k.box("skirt", 660, 900, -700, 700, 190, 245, True, "Yan etek")
    k.py("grille", [(-440,340),(440,340),(400,520),(-400,520)], -2150, -2050, note="Alçak ızgara"); k.py("rear_panel", [(-440,440),(-440,700),(440,700),(440,440)], 2070, 2120, note="Kuyruk paneli")
    k.box("fender_back", 560, 940, 1860, 1912, 400, 640, True, "Çamurluk arkası")
    for i in range(4): y = -1420+i*190; z = 740+(y+1700)*.109; k.px("hood_louver", ccw([(y,z),(y+30,z+42),(y+90,z+34),(y+90,z)]), 190, 440, True, "Kaput solungaçları" if i == 0 else "")
    lower(k, D, [(1900,238),(2020,320),(2110,470),(2060,470),(1890,330)], 440, -720, 720, 330); diffuser(k, 440, 1720, 2170, 215, 360, (0, 200, 400))
    b = c.part("straps", "kaput kayışları", "#8A5A2E"); [ribbon(b, "hood_strap", [(y, 740+(y+1700)*.1094),(y+75, 740+(y+1775)*.1094)], -560, 560, 24, note="Kaput kayışı" if y < -1200 else "") for y in (-1530, -620)]
    w = c.part("livery", "beyaz livre", WHITE); ribbon(w, "nose_band", hood[:2], -560, 560, 11, note="Beyaz burun bandı"); ribbon(w, "tail_stripe", [(1590,838),(2010,733)], -330, -60, 13, note="Kuyruk şeridi"); slash(w, "door_plate", D+10, -380, 120, 350, 690, .2, note="Numara plakası"); w.box("tail_plate", -230, 230, 2110, 2138, 520, 680, note="Arka numara alanı"); w.px("deck_plate", ccw([(760,905),(760,932),(1420,890),(1420,860)]), -500, -40, note="Arka kapak numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "36", 230, D+18, -100, 520); rear_no(n, "36", 120, 2138, 0, 600)
    for i, q in enumerate(digits("36", 330)): n.pz("deck_number", ccw([(-270-u, 1090-v) for u, v in q]), 880, 935, note="Kuyruk numarası" if i == 0 else "")
    r = c.part("accent", "kırmızı bloklar", RED); r.px("fender_band", ccw([(1190,1035),(1190,1062),(1410,1062),(1410,1035)]), 560, 985, True, "Arka çamurluk bandı"); r.px("fender_band", ccw([(-1410,995),(-1410,1022),(-1190,1022),(-1190,995)]), 560, 975, True); slash(r, "door_slash", D+10, 260, 340, 340, 690, .5, note="Eğik şerit"); r.box("splitter_edge", -470, 470, -2256, -2230, 180, 216, note="Splitter kenarı")
    t = c.part("spoiler", "ayarlı kuyruk rüzgârlığı", RED); t.px("tail_spoiler", ccw([(1880,775),(1900,800),(2150,900),(2165,868),(1960,760)]), -470, 470, note="Ayarlı kuyruk rüzgârlığı"); c.move("tail_spoiler", ["spoiler"], "swing", (0, 1900, 780), (1, 0, 0), 6, .5)
    v = c.part("mirrors", "ayna", WHITE); v.box("mirror", 580, 740, -330, -240, 960, 1050, True, "Ayna"); v.box("mirror_arm", 560, 620, -300, -270, 880, 970, True)
    driver(c, 270, 230, 960, WHITE, RED, WHITE, 150)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 860, 925, 1900, 1938, 430, 625, True, "Çamurluk dışında dik stop"); s.box("third_stop", -468, 468, 2150, 2172, 868, 898, note="Rüzgârlık altında ince stop çizgisi")
    # iki yanda gövde boyunca giden egzoz
    q = c.part("pipes", "yan egzoz", METAL); q.box("side_pipe", 712, 830, -640, 760, 262, 352, True, "Yan egzoz borusu"); u = c.part("bores", "egzoz içi", BLACK); u.box("pipe_mouth", 730, 812, 740, 768, 280, 334, True, "Yan çıkış ağzı"); [u.box("pipe_slot", 826, 838, y, y+60, 285, 330, True, "Isı kalkanı yarığı" if y < -400 else "") for y in (-500, -250, 0, 250, 500)]
    tow(c, 330, 2120, 420, (300, 360, -2230, -2110, 230, 370), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.px("headlamp", ccw([(-1868,560),(-1845,700),(-1780,760),(-1760,560)]), 650, 860, True, "Çamurluğa gömük dikdörtgen far")
    wheels(c, R, 300, 310, 8, SILVER); return c

def climber():
    c = Car("climber", "Tırmanış canavarı"); p = c.part("paint", "boyalı gövde", RED); D = 850; R = 460
    hood = [(-1960,560),(-900,860)]
    c.body(p, [(-1960,250),(-2080,340),(-2070,470),(-1960,560),(-900,860),(200,930),(1500,980),(2020,960),(2080,900),(2080,640),(1980,420),(1860,250)],
        [(-600,-2090),(600,-2090),(780,-1900),(D,-1000),(D,1900),(800,2090),(-800,2090),(-D,1900),(-D,-1000),(-780,-1900)],
        [(-790,230),(790,230),(D+10,330),(D+10,790),(700,990),(-700,990),(-D-10,790),(-D-10,330)], "Kama burunlu geniş gövde")
    boxflare(c, p, R, 615, 700, 1030, (-20, 40), 30)
    c.cabin(p, (690,-820,1150), 870, (520,-260,560), 1420, "Öne alınmış kabin")
    hollow(p, (605,-600,1000), 820, (465,-205,505), 1368, [[(-590,960),(140,960),(140,1355),(-245,1355)], [(240,960),(820,960),(560,1355),(240,1355)]], None, 0, 0)
    windscreen(c, [(-600,925),(600,925),(480,1372),(-480,1372)], -80)
    p.px("engine_cover", ccw([(380,860),(420,1400),(620,1410),(1700,1020),(1800,940)]), -300, 300, note="Hava bacasından kuyruğa inen motor kapağı")
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.px("front_wing", ccw([(-2420,215),(-2400,255),(-2050,300),(-1760,300),(-1760,215)]), -1000, 1000, note="Boydan boya ön kanat"); k.px("front_flap", ccw([(-2280,330),(-2270,365),(-2060,450),(-2045,415)]), -985, 985, note="Ön kanat flabı"); k.box("skirt", 790, 1010, -720, 720, 180, 250, True, "Geniş taban")
    k.box("snorkel", -170, 170, -120, 460, 1405, 1560, note="Tavan hava bacası"); k.px("side_intake", ccw([(180,420),(330,800),(620,800),(620,420)]), 780, 900, True, "Yan hava girişi"); k.py("nose_vent", [(-440,300),(440,300),(400,460),(-400,460)], -2096, -2000, note="Burun hava girişi")
    k.py("rear_panel", [(-780,440),(-790,870),(790,870),(780,440)], 2050, 2106, note="Koyu arka panel"); [ribbon(k, "cover_slat", [(y, 1410-(y-620)*.3611), (y+70, 1410-(y-550)*.3611)], -230, 230, 26, note="Motor kapağı ızgarası" if y < 750 else "") for y in (700, 850, 1000, 1150, 1300, 1450)]; ribbon(k, "hood_duct", [(-1640,652),(-1180,781)], -420, 420, 14, note="Kaput soğutma çıkışı")
    for y in (-1460, -1300, -1140): k.box("louver", 760, 960, y-45, y+45, 985, 1022, True, "Teker üstü ızgarası" if y == -1460 else "")
    lower(k, D, [(1850,228),(1990,318),(2110,470),(2060,470),(1850,330)], 740); diffuser(k, 760, 1700, 2330, 210, 440, (140, 340, 540, 740), "Uzun difüzör")
    k.px("wing_pylon", ccw([(1560,960),(1950,1760),(2110,1760),(1860,960)]), 330, 368, True, "Kalın kanat ayağı"); k.px("wing_main", ccw([(1830,1730),(1855,1785),(2260,1840),(2280,1795)]), -990, 990, note="Dev ana kanat"); k.px("wing_beam", ccw([(1990,1290),(2005,1325),(2260,1370),(2270,1335)]), -990, 990, note="Alt kiriş kanat")
    f = c.part("flap", "üst flap", WHITE); f.px("flap", ccw([(2265,1850),(2270,1890),(2460,2010),(2475,1972)]), -985, 985, note="Ayarlı üst flap"); c.move("wing_flap", ["flap"], "swing", (0, 2270, 1860), (1, 0, 0), 8, .5)
    p.px("end_plate", ccw([(1780,1500),(1780,1850),(2480,2060),(2480,1230),(2150,1230)]), 986, 1014, True, "Büyük uç levha"); p.px("front_plate", ccw([(-2440,200),(-2440,420),(-2040,540),(-1900,300),(-1900,200)]), 985, 1012, True, "Ön kanat uç levhası")
    w = c.part("livery", "beyaz livre", WHITE); slash(w, "door_plate", D+10, -500, 60, 350, 770, .25, note="Numara plakası"); ribbon(w, "nose_band", [(-1960,560),(-1700,634)], -560, 560, 12, note="Burun bandı"); w.px("plate_wedge", ccw([(1850,1560),(1850,1830),(2110,1905),(2380,1560)]), 1010, 1026, True, "Uç levhada beyaz kama")
    w.box("rear_plate", -240, 240, 2094, 2122, 670, 850, note="Arka numara alanı"); w.box("beam_edge", -700, 700, 2256, 2282, 1318, 1372, note="Alt kanat kenarı")
    y = c.part("accent", "sarı bloklar", YELLOW); y.box("front_edge", -980, 980, -2436, -2404, 218, 252, note="Ön kanat kenarı"); slash(y, "sponsor", D+10, 150, 210, 350, 780, .3, note="Eğik sarı şerit"); ribbon(y, "hood_stripe", [(-1660,646),(-920,855)], 460, 600, mir=True, note="Kaput şeritleri"); y.box("end_sponsor", 1024, 1036, 1900, 2140, 1600, 1690, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "5", 310, D+18, -165, 560); rear_no(n, "5", 135, 2122, 0, 760)
    for i, q in enumerate(digits("5", 230)): n.px("plate_number", ccw([(2190+u, 1720+v) for u, v in q]), 1010, 1036, note="Uç levha numarası" if i == 0 else ""); n.px("plate_number", ccw([(2190-u, 1720+v) for u, v in q]), -1036, -1010)
    mirror(c, WHITE, 640, 760, 940, -600, -500, 960, 1060); cage(c, 590, 860, 440, 1366, 330, None, color=METAL); driver(c, 250, 0, 1040, "#2B3040", YELLOW, BLACK, 145)
    s = c.part("stops", "stoplar", STOP); s.box("tail_blade", 700, 765, 2095, 2140, 480, 850, True, "Dik stop bıçağı"); b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -340, 340, 2270, 2296, 1335, 1358, note="Alt kanatta yağmur ışığı çubuğu"); c.move("rain_light", ["rain"], "pulse", (0, 2280, 1346), (0, 1, 0), .15, 2.2)
    outlet(c, 330, 610, 520, 630, 2040, 2240); tow(c, -480, 2106, 580, None, YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(480,480),(690,480),(670,535),(500,535)]), -2092, -1940, True, "İnce far")
    wheels(c, R, 330, 300, 5, CARBON); return c

ALL = [driftcoupe, mountsedan, lighthatch, roadster, climber]
