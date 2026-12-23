"""Sanayi araçları: çelik ve beton arasında yarışan beş ağır atölye yapımı yarış aracı. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Siluetler: kanadı çamurluk uzantılarına oturan ağır coupe, kaputundan hava kulesi çıkan köşeli sedan, kasasında turbo taşıyan pikap, tavanında çerçeve kanat olan çelik hatch, kısa yarış kamyonu.
Yarış donanımı işlevleri (kafes, sürücü, numara, difüzör, egzoz) diğer yarış dünyalarıyla ortaktır; gövdelerin hepsi bu dünyaya özgüdür."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
PLUM, MOSS, SULFUR, BARE, BRONZE = "#7A1E5E", "#4F7A28", "#D6DC1C", "#8E8B83", "#74441F"
WHITE, YELLOW, RED = "#F1F3F6", "#FFC928", "#E0321F"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, GOLD = "#24272D", "#3E464F", "#1E2A3A", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#C99A3C"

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
    s = c.part("seat", "yarış koltuğu", BLACK); s.px("seat", ccw([(y+100, z-330), (y+165, z+25), (y+235, z+25), (y+225, z-330)]), x-210, x+210, note="Yarış koltuğu"); s.box("dash", -c.cab[0][0]+90, c.cab[0][0]-90, c.cab[0][1]+240, c.cab[0][1]+330, z-330, z-140, note="Gösterge paneli")
    t = c.part("suit", "sürücü tulumu", suit); t.loft("torso", f"xy({z-330:g})", box2(x-150, x+150, y-110, y+110), f"xy({z-10:g})", box2(x-190, x+190, y-80, y+110), note="Omuzlar")
    h = c.part("helmet", "kask", shell); cone(h, "helmet_low", r*.86, z-20, r, z+70, 8, x, y, "Kask"); cone(h, "helmet_mid", r, z+70, r*.94, z+170, 8, x, y); cone(h, "helmet_top", r*.94, z+170, r*.5, z+245, 8, x, y)
    v = c.part("visor", "vizör ve kask şeridi", stripe); v.box("visor", x-r*.72, x+r*.72, y-r-8, y-r*.4, z+75, z+165, note="Koyu vizör"); v.box("helmet_stripe", x-32, x+32, y-r*.45, y+r*.62, z+150, z+256, note="Kask şeridi")
    c.move("driver_head", ["helmet", "visor"], "swing", (x, y, z-20), (0, 1, 0), 6, .5)
def diffuser(p, w, y0, y1, z0, z1, fins, note="Difüzör"):
    p.px("diffuser", ccw([(y0, z0), (y1, z1), (y1, z1+45), (y0, z0+70)]), -w, w, note=note)
    for i, x in enumerate(fins): p.px("diffuser_fin", ccw([(y0+60, z0+15), (y1+45, z1-85), (y1+45, z1+25), (y0+60, z0+60)]), x-14, x+14, x > 0, "Difüzör kanatçığı" if i == 0 else "")
def pipe(c, name, spots, y0, y1, r, k=8, mir=False):
    q = c.parts.get("pipes") or c.part("pipes", "egzoz", METAL); d = c.parts.get("bores") or c.part("bores", "egzoz içi", BLACK)
    for i, (x, z) in enumerate(spots): coney(q, "exhaust", r*.92, y0, r, y1, x, z, k, "Egzoz ucu" if i == 0 else "", mir); coney(d, "exhaust_bore", r*.7, y1-40, r*.7, y1+6, x, z, k, "Boru içi" if i == 0 else "", mir)
def boxpipe(c, x0, x1, z0, z1, y0, y1, mir=False):
    # why: arkadan yüz gibi okunmasın diye yuvarlak ikiz boru yerine köşeli çıkış, plaka hep üstte
    q = c.parts.get("pipes") or c.part("pipes", "egzoz", METAL); d = c.parts.get("bores") or c.part("bores", "egzoz içi", BLACK)
    q.box("exhaust", x0, x1, y0, y1, z0, z1, mir, "Köşeli egzoz çıkışı"); d.box("exhaust_bore", x0+22, x1-22, y1-40, y1+6, z0+20, z1-20, mir, "Boru içi")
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

def fender(p, n, prof, cy, x0, x1, k=.93, cz=300, note=""):
    """Gövdeden taşan çamurluk; dışa doğru aynı profil küçülür, yüzler düz kalır."""
    prof = ccw(prof); p.loft(n, f"yz({x0:g})", prof, f"yz({x1:g})", [(cy+(y-cy)*k, cz+(z-cz)*k) for y, z in prof], True, note)
def wells(p, r, gap=36, depth=470):
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, r, r+gap), 1150, depth, "Teker boşluğu" if i == 0 else "")

def rivets(p, x, z, ys, s=26, up=12):
    """Saç panel perçinleri (iki yanda)."""
    for i, y in enumerate(ys): p.box("rivet", x-6, x+up, y-s/2, y+s/2, z-s/2, z+s/2, True, "Panel perçini" if i == 0 else "")

def heavycoupe():
    c = Car("heavycoupe", "Ağır coupe"); p = c.part("paint", "boyalı gövde", PLUM); D = 850; R = 455
    hood = [(-2150,700),(-1500,860),(-620,930)]
    c.body(p, [(-2080,230),(-2200,330),(-2220,560)]+hood+[(1400,985),(2080,985),(2150,930),(2150,520),(2000,240)],
        [(-640,-2250),(640,-2250),(D,-1950),(D,2000),(800,2180),(-800,2180),(-D,2000),(-D,-1950)],
        [(-790,220),(790,220),(D+10,320),(D+10,820),(680,1000),(-680,1000),(-D-10,820),(-D-10,320)], "Uzun kaputlu, ağır oturan gövde")
    fender(p, "front_fender", [(-1980,300),(-2010,620),(-1820,930),(-1640,990),(-960,990),(-740,760),(-720,300)], -1300, 640, 1030, .95, note="Geniş kutu ön çamurluk")
    fender(p, "rear_fender", [(600,300),(600,760),(860,1010),(1060,1080),(2330,1080),(2330,800),(2080,640),(1960,300)], 1300, 690, 1040, .96, note="Gövdenin arkasına uzanan, kanadı taşıyan arka çamurluk")
    wells(p, R)
    c.cabin(p, (700,-620,1650), 905, (500,60,800), 1340, "Basık, geriye akan kabin")
    hollow(p, (610,-430,1480), 850, (440,110,750), 1296, [[(-370,990),(420,990),(420,1280),(40,1280)], [(510,990),(1190,990),(820,1280),(510,1280)]], [(-460,1005),(460,1005),(385,1280),(-385,1280)], 1720, 720)
    windscreen(c, [(-625,955),(625,955),(465,1300),(-465,1300)], 100)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-660,-2340),(660,-2340),(960,-2060),(960,-1780),(-960,-1780),(-960,-2060)], 165, 212, note="Ön splitter"); k.box("skirt", 800, 1000, -690, 570, 185, 245, True, "Yan etek")
    k.py("grille", ccw([(-600,310),(-690,540),(690,540),(600,310)]), -2250, -2080, note="Tek parça geniş ağız")
    ribbon(k, "hood_panel", [(-1960,747),(-1500,860),(-700,924)], -420, 420, 12, note="Mat siyah kaput")
    k.px("hood_scoop", ccw([(-1420,860),(-1390,1000),(-1330,1020),(-820,950),(-820,900)]), -210, 210, note="Kaput hava kepçesi")
    for y in (-1540, -1300, -1060): k.box("louver", 740, 950, y-55, y+55, 940, 1008, True, "Çamurluk ızgarası" if y == -1540 else "")
    k.px("side_duct", ccw([(560,470),(610,820),(770,900),(790,900),(790,470)]), 860, 975, True, "Arka fren hava girişi")
    k.py("rear_panel", ccw([(-684,430),(-684,930),(684,930),(684,430)]), 2110, 2182, note="Çamurlukların arasında gömülü koyu panel")
    for i, z in enumerate((470, 540, 610)): k.box("cooler_slat", -560, 560, 2170, 2214, z, z+34, note="Şanzıman soğutucusu panjuru" if i == 0 else "")
    lower(k, D, [(1960,232),(2080,330),(2170,440),(2110,440),(1930,330)], 684, y0=-700, y1=590)
    diffuser(k, 684, 1700, 2380, 205, 420, (0, 170, 340, 510), "Dev difüzör"); k.px("tunnel_side", ccw([(1960,300),(2060,250),(2330,330),(2330,640),(2080,640)]), 700, 740, True, "Difüzör yan duvarı")
    k.px("wing", ccw([(1900,1190),(1935,1240),(2300,1290),(2310,1252)]), -985, 985, note="Çamurluklara oturan ana kanat")
    f = c.part("flap", "kanat flabı", WHITE); f.px("flap", ccw([(2300,1262),(2300,1300),(2490,1385),(2504,1350)]), -980, 980, note="Ayarlı flap"); c.move("wing_flap", ["flap"], "swing", (0, 2300, 1280), (1, 0, 0), 8, .6)
    endplates(p, [(1780,1060),(1840,1300),(2530,1440),(2530,1180),(2330,1060)], 984, 30)
    w = c.part("livery", "beyaz livre", WHITE)
    slash(w, "door_plate", D+4, -480, 60, 360, 760, .25, note="Numara plakası"); slash(w, "door_slash", D+4, 200, 290, 360, 850, .4, note="Eğik şerit")
    w.pz("roof_plate", [(-400,110),(400,110),(400,780),(-400,780)], 1328, 1354, note="Tavan numara alanı"); w.box("rear_plate", -235, 235, 2176, 2200, 676, 846, note="Arka numara alanı")
    w.px("fender_blade", ccw([(1500,1010),(2300,1010),(2300,900),(1960,900)]), 1000, 1044, True, "Arka çamurlukta keskin kama")
    y = c.part("accent", "sarı bloklar", YELLOW); y.box("splitter_edge", -640, 640, -2356, -2330, 170, 209, note="Splitter kenarı"); slash(y, "door_slash", D+4, 345, 385, 360, 850, .4, note="İnce sarı şerit"); y.box("end_sponsor", 1008, 1022, 1960, 2420, 1225, 1300, True, "Uç levha bloğu"); y.px("skirt_line", ccw([(-660,198),(550,198),(550,234),(-660,234)]), 990, 1010, True, "Etek çizgisi")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "44", 270, D+13, -160, 560); roof_no(n, "44", 520, 1354, 445); rear_no(n, "44", 130, 2200, 0, 761)
    mirror(c, WHITE, 640, 780, 970, -430, -330, 1000, 1090)
    cage(c, 570, 900, 440, 1285, 600, (1130, 1000)); driver(c, 260, 170, 985, "#E9EDF4", PLUM, YELLOW, 145)
    s = c.part("stops", "stoplar", STOP); s.box("fin_lamp", 890, 975, 2300, 2352, 830, 1050, True, "Çamurluk ucunda dikey stop"); s.box("light_bar", -684, 684, 2176, 2204, 876, 908, note="Boydan boya ışık çubuğu")
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -40, 40, 2500, 2530, 1300, 1356, note="Kanatta yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2515, 1328), (0, 1, 0), .2, 2)
    q = c.part("pipes", "egzoz", METAL); q.box("side_exit", 960, 1035, 250, 560, 262, 372, True, "Kapı altından yana çıkan egzoz"); d = c.part("bores", "egzoz içi", BLACK); d.box("side_bore", 1000, 1042, 272, 538, 284, 350, True, "Çıkış içi")
    tow(c, 590, 2182, 540, (560, 630, -2330, -2180, 218, 350))
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(480,585),(790,585),(800,665),(520,665)]), -2215, -2020, True, "Alçak yatay far")
    wheels(c, R, 330, 310, 5, SILVER); return c

def worksedan():
    c = Car("worksedan", "Atölye sedanı"); p = c.part("paint", "boyalı gövde", MOSS); D = 835; R = 445
    hood = [(-2040,870),(-800,950)]; deck = [(1360,985),(2030,985)]
    c.body(p, [(-1980,240),(-2090,340),(-2110,800)]+hood+[(1250,985),(2040,985),(2100,930),(2100,440),(1970,240)],
        [(-780,-2150),(780,-2150),(D,-2000),(D,1980),(800,2130),(-800,2130),(-D,1980),(-D,-2000)],
        [(-780,230),(780,230),(D+10,330),(D+10,870),(760,1010),(-760,1010),(-D-10,870),(-D-10,330)], "Köşeli, düz saçlı üç hacimli gövde")
    fender(p, "front_fender", [(-1950,300),(-1980,700),(-1820,1010),(-790,1010),(-650,760),(-650,300)], -1300, 640, 1030, .95, note="Trapez ön çamurluk")
    fender(p, "rear_fender", [(650,300),(650,760),(790,1020),(1820,1020),(2000,760),(1980,300)], 1300, 700, 1035, .95, note="Trapez arka çamurluk")
    wells(p, R)
    c.cabin(p, (735,-740,1350), 930, (610,-260,900), 1480, "Dik sedan kabini")
    hollow(p, (640,-550,1190), 880, (550,-200,840), 1428, [[(-560,1015),(140,1015),(140,1410),(-240,1410)], [(230,1015),(860,1015),(690,1410),(230,1410)]], [(-590,1050),(590,1050),(520,1410),(-520,1410)], 1600, 650)
    windscreen(c, [(-655,985),(655,985),(565,1430),(-565,1430)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-840,-2250),(840,-2250),(960,-2130),(960,-1780),(-960,-1780),(-960,-2130)], 170, 215, note="Kare ön splitter"); k.box("skirt", 785, 990, -620, 620, 185, 250, True, "Yan etek")
    k.py("grille", ccw([(-420,620),(-420,790),(420,790),(420,620)]), -2126, -2000, note="Kutu ızgara"); k.py("intake", ccw([(-680,290),(-680,500),(680,500),(680,290)]), -2100, -1980, note="Alt soğutucu ağzı")
    k.px("tower", ccw([(-1540,890),(-1510,1130),(-1410,1190),(-1060,1190),(-1000,930)]), -250, 250, note="Kaputtan çıkan hava kulesi")
    k.py("rear_panel", ccw([(-420,560),(-420,840),(420,840),(420,560)]), 2070, 2122, note="Koyu numara bölmesi")
    for i in range(5): k.px("deck_louver", ccw([(1420+i*115,970),(1420+i*115,1040),(1520+i*115,1000),(1520+i*115,970)]), -470, 470, note="Bagajdaki soğutucu panjuru" if i == 0 else "")
    k.box("rear_corner", 780, 1000, 1960, 2040, 420, 640, True, "Teker arkası hava çıkışı")
    lower(k, D, [(1940,228),(2100,420),(2120,520),(2060,520),(1920,310)], 780, y0=-640, y1=640); diffuser(k, 760, 1720, 2220, 210, 400, (0, 230, 460, 690))
    k.px("wing_leg", ccw([(1760,960),(1830,1330),(1950,1330),(1960,960)]), 610, 650, True, "Kanat ayağı"); k.px("wing", ccw([(1700,1310),(1740,1365),(2180,1440),(2192,1400)]), -950, 950, note="Düz arka kanat")
    endplates(p, [(1620,1120),(1620,1420),(2260,1540),(2260,1120)], 948, 32)
    t = c.part("induction", "hava kulesi ağızları", METAL)
    for i, z in enumerate((985, 1060)): t.box("intake_slot", -205, 205, -1560, -1500, z, z+46, note="Kule hava ağzı" if i == 0 else "")
    t.box("tower_cap", -215, 215, -1400, -1080, 1184, 1206, note="Kule kapağı"); rivets(t, D+4, 800, (-560, -330, -100, 130, 360, 590))
    w = c.part("livery", "beyaz livre", WHITE)
    w.px("belt", ccw([(-640,860),(640,860),(640,900),(-640,900)]), D-6, D+16, True, "İnce omuz çizgisi"); slash(w, "door_plate", D+4, -430, 140, 355, 740, 0, note="Kare numara plakası")
    ribbon(w, "hood_side", hood, 430, 610, mir=True, note="Kaput şeritleri"); ribbon(w, "deck_side", deck, 520, 690, mir=True, note="Bagaj şeritleri"); w.pz("roof_plate", [(-440,-200),(440,-200),(440,850),(-440,850)], 1466, 1492, note="Tavan numara alanı"); w.box("rear_plate", -240, 240, 2116, 2140, 615, 800, note="Arka numara alanı"); w.box("gurney", -946, 946, 2172, 2206, 1424, 1480, note="Kanat dudağı")
    y = c.part("accent", "turuncu bloklar", "#FF7A1C"); y.box("splitter_edge", -820, 820, -2266, -2240, 176, 212, note="Splitter kenarı"); slash(y, "door_chevron", D+4, 240, 330, 355, 740, .5, note="Eğik blok"); slash(y, "door_chevron", D+4, 400, 440, 355, 740, .5); y.box("end_sponsor", 972, 988, 1760, 2160, 1190, 1280, True, "Uç levha bloğu"); y.box("tower_line", -254, 254, -1420, -1360, 1000, 1196, note="Kule bandı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "90", 280, D+13, -145, 548); roof_no(n, "90", 600, 1492, 330); rear_no(n, "90", 140, 2140, 0, 708)
    mirror(c, "#FF7A1C", 670, 800, 990, -500, -400, 1010, 1110)
    cage(c, 650, 900, 545, 1420, 600, (1150, 960), color=WHITE); driver(c, 300, 30, 1100, "#2B3040", WHITE, MOSS, 152)
    s = c.part("stops", "stoplar", STOP); s.box("corner_lamp", 690, 800, 2070, 2126, 640, 940, True, "Köşede dikey stop"); s.box("corner_foot", 480, 684, 2090, 2122, 885, 935, True, "Stopun iç kolu"); s.box("third_stop", -260, 260, 2196, 2212, 1500, 1526, note="Kanattaki üçüncü stop")
    a = c.part("antenna", "telsiz anteni", CARBON); a.box("antenna", 520, 542, 700, 722, 1440, 1880, note="Telsiz anteni"); c.move("antenna", ["antenna"], "swing", (531, 711, 1470), (1, 0, 0), 9, 1.8)
    boxpipe(c, -690, -330, 440, 545, 2020, 2200); tow(c, 560, 2122, 520, (-640, -570, -2250, -2090, 225, 380))
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 480, 770, -2130, -2020, 640, 790, True, "Dikdörtgen far")
    wheels(c, R, 325, 300, 4, WHITE); return c

def turbopickup():
    c = Car("turbopickup", "Turbo pikap"); p = c.part("paint", "boyalı gövde", SULFUR); D = 845; R = 465
    hood = [(-1990,860),(-1080,960)]
    c.body(p, [(-1960,260),(-2060,360),(-2080,760)]+hood+[(700,1000),(1980,1000),(2060,960),(2080,480),(1960,260)],
        [(-700,-2120),(700,-2120),(D,-1920),(D,1960),(800,2110),(-800,2110),(-D,1960),(-D,-1920)],
        [(-780,250),(780,250),(D+10,350),(D+10,900),(790,1020),(-790,1020),(-D-10,900),(-D-10,350)], "Öne alınmış kabin, arkada kasa")
    p.loft("bed", "xy(690)", box2(-655,655,740,1990), "xy(1200)", box2(-665,665,730,2000), note="Oyuk kasa", cut=True)
    p.loft("tailgate_opening", "xz(-2200)", [(-560,790),(560,790),(560,1200),(-560,1200)], "xz(-1900)", [(-560,790),(560,790),(560,1200),(-560,1200)], note="Açık kasa kapağı", cut=True)
    fender(p, "front_fender", [(-1960,320),(-1990,680),(-1800,1000),(-1660,1040),(-960,1040),(-700,860),(-680,320)], -1300, 660, 1040, .94, note="Yüksek ön çamurluk")
    fender(p, "rear_fender", [(620,320),(640,820),(860,1080),(1740,1080),(1980,880),(1980,320)], 1300, 690, 1050, .94, note="Kasadan taşan arka çamurluk")
    wells(p, R, 38)
    c.cabin(p, (745,-1060,700), 950, (620,-520,450), 1560, "Dik, kısa pikap kabini")
    hollow(p, (650,-860,610), 900, (560,-450,400), 1506, [[(-820,1050),(-60,1050),(-60,1490),(-470,1490)], [(30,1050),(440,1050),(340,1490),(30,1490)]], [(-540,1090),(540,1090),(500,1490),(-500,1490)], 900, 200)
    windscreen(c, [(-660,1010),(660,1010),(575,1515),(-575,1515)], -300)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-740,-2220),(740,-2220),(970,-2030),(970,-1790),(-970,-1790),(-970,-2030)], 180, 228, note="Ön splitter"); k.box("skirt", 795, 1010, -640, 590, 200, 268, True, "Yan etek")
    k.py("grille", ccw([(-560,340),(-690,560),(-620,740),(620,740),(690,560),(560,340)]), -2096, -1990, note="Büyük ağız")
    k.px("roof_scoop", ccw([(-420,1550),(-400,1690),(-300,1710),(300,1640),(420,1550)]), -260, 260, note="Turboya giden tavan kepçesi")
    for i, y in enumerate((-1560, -1390, -1220)): k.px("hood_louver", ccw([(y,900+i*18),(y,966+i*18),(y+120,940+i*18),(y+120,900+i*18)]), -300, 300, note="Kaput panjuru" if i == 0 else "")
    k.box("rear_panel", -780, 780, 2050, 2100, 500, 740, note="Kasa altı koyu bant")
    k.box("bed_floor", -640, 640, 760, 2060, 694, 716, note="Kasa tabanı")
    lower(k, D, [(1930,245),(2070,400),(2105,500),(2040,500),(1910,330)], 770, y0=-660, y1=610, z1=370, sill=245); diffuser(k, 720, 1700, 2200, 225, 420, (120, 370, 620))
    k.px("wing_tower", ccw([(1760,1000),(1700,1600),(1830,1600),(1940,1000)]), 700, 742, True, "Kasa duvarından çıkan kanat kulesi"); k.px("wing", ccw([(1580,1585),(1620,1645),(2130,1730),(2144,1688)]), -1000, 1000, note="Yüksek arka kanat")
    k.px("roof_stay", ccw([(420,1515),(420,1545),(1660,1620),(1660,1592)]), 540, 572, True, "Kabini kanada bağlayan gergi")
    endplates(p, [(1500,1470),(1500,1700),(2210,1830),(2210,1560),(2060,1470)], 998, 32)
    m = c.part("engine", "kasadaki turbo ünitesi", METAL)
    m.box("block", -330, 330, 860, 1420, 718, 960, note="Motor bloğu"); m.box("rail", -300, 300, 900, 1380, 965, 1030, note="Emme rayı"); conex_(m, "turbo", 215, 120, 215, 340, 1640, 900, "Tek büyük turbo salyangozu"); conex_(m, "turbo_mouth", 120, 342, 150, 470, 1640, 900)
    m.px("charge_pipe", ccw([(1330,1034),(1330,1130),(1660,1130),(1660,1034)]), 170, 270, note="Basınç borusu"); m.box("cooler", -560, -120, 1560, 1700, 720, 1120, note="Dik ara soğutucu")
    v = c.part("cell", "yakıt hücresi", RED); v.box("fuel_cell", -580, -380, 860, 1400, 718, 900, note="Yarış yakıt hücresi"); v.box("fuel_cell", 380, 580, 860, 1400, 718, 900)
    u = c.part("pulley", "kompresör kasnağı", GOLD); u.py("pulley", ngon(120, 8, 0, 880), 1426, 1470, note="Dönen kasnak"); u.box("pulley_bar", -100, 100, 1466, 1482, 860, 900, note="Kasnak kolu"); c.move("pulley", ["pulley"], "spin", (0, 1450, 880), (0, 1, 0), 720)
    w = c.part("livery", "beyaz livre", WHITE); b2 = c.part("stripes", "siyah livre", CARBON)
    slash(w, "door_plate", D+4, -470, 60, 390, 800, .2, note="Numara plakası"); w.pz("roof_plate", [(-420,-60),(-420,-440),(420,-440),(420,-60)][::-1], 1548, 1560.5, note="Tavan ön alanı")
    for i in range(3): slash(b2, "hazard", D+4, 210+i*130, 270+i*130, 390, 800, .5, note="Eğik koyu şeritler" if i == 0 else "")
    ribbon(b2, "hood_side", hood, 420, 640, mir=True, note="Kaput şeritleri"); b2.px("fender_wedge", ccw([(1080,1000),(1760,1000),(1900,860),(1260,860)]), 990, 1056, True, "Arka çamurluk kaması")
    w.box("rear_plate", -240, 240, 2096, 2120, 530, 712, note="Arka numara alanı"); w.box("bed_lip", 664, 720, 760, 1690, 1000, 1024, True, "Kasa kenarı"); w.box("gurney", -996, 996, 2128, 2160, 1712, 1770, note="Kanat dudağı")
    y = c.part("accent", "kırmızı bloklar", RED); y.box("splitter_edge", -720, 720, -2236, -2210, 186, 224, note="Splitter kenarı"); y.box("end_sponsor", 1022, 1040, 1640, 2080, 1580, 1660, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "19", 280, D+13, -165, 595); rear_no(n, "19", 135, 2120, 0, 621)
    mirror(c, RED, 700, 800, 1010, -760, -650, 1050, 1160)
    cage(c, 650, 940, 555, 1500, 330, None, color=RED); driver(c, 300, -230, 1140, "#E9EDF4", BLACK, SULFUR, 155)
    s = c.part("stops", "stoplar", STOP); s.box("bed_lamp", 600, 790, 2060, 2104, 800, 860, True, "Kasa köşesinde stop"); s.box("bed_lamp_low", 720, 790, 2060, 2104, 745, 796, True); s.box("roof_stop", -240, 240, 470, 520, 1500, 1540, note="Tavandaki üçüncü stop")
    q = c.part("pipes", "egzoz", METAL); q.px("stack", ccw([(1500,1010),(1640,1010),(1760,1330),(1620,1330)]), 470, 600, note="Kasadan yukarı çıkan egzoz"); d = c.part("bores", "egzoz içi", BLACK); d.px("stack_bore", ccw([(1640,1300),(1735,1300),(1752,1345),(1655,1345)]), 492, 578, note="Boru içi")
    tow(c, -560, 2100, 610, (560, 630, -2210, -2060, 235, 390))
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(660,640),(820,640),(820,820),(700,820)]), -2100, -1900, True, "Dikey far"); l.box("roof_bar", -500, 500, -505, -440, 1556, 1610, note="Tavan ışık çubuğu")
    wheels(c, R, 345, 290, 6, "#5C6672"); return c

def conex_(p, n, r0, x0, r1, x1, y, z, note="", k=10): p.loft(n, f"yz({x0:g})", ngon(r0, k, y, z), f"yz({x1:g})", ngon(r1, k, y, z), note=note)

def steelhatch():
    c = Car("steelhatch", "Çelik hatch"); p = c.part("paint", "ham çelik gövde", BARE); D = 820; R = 455
    hood = [(-1880,760),(-900,945)]
    c.body(p, [(-1880,240),(-1990,340),(-2000,640)]+hood+[(1300,1000),(1800,1000),(1860,940),(1860,440),(1740,240)],
        [(-560,-2030),(560,-2030),(D,-1700),(D,1760),(780,1880),(-780,1880),(-D,1760),(-D,-1700)],
        [(-770,230),(770,230),(D+10,330),(D+10,860),(740,1015),(-740,1015),(-D-10,860),(-D-10,330)], "Kısa, katlanmış saç gövde")
    fender(p, "front_fender", [(-1900,300),(-1930,560),(-1620,980),(-1040,980),(-720,640),(-720,300)], -1300, 640, 1025, .94, note="Üçgen kesimli ön çamurluk")
    fender(p, "rear_fender", [(680,300),(680,640),(1000,1020),(1600,1020),(1870,720),(1840,300)], 1300, 690, 1035, .94, note="Üçgen kesimli arka çamurluk")
    wells(p, R)
    c.cabin(p, (725,-840,1720), 930, (600,-330,1180), 1490, "Kesik arkalı saç kabin")
    hollow(p, (630,-650,1570), 880, (540,-270,1120), 1436, [[(-640,1015),(130,1015),(130,1420),(-310,1420)], [(230,1015),(1010,1015),(720,1420),(230,1420)]], [(-560,1070),(560,1070),(500,1410),(-500,1410)], 1900, 1000)
    windscreen(c, [(-645,985),(645,985),(555,1440),(-555,1440)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-600,-2130),(600,-2130),(950,-1840),(950,-1740),(-950,-1740),(-950,-1840)], 170, 215, note="Kama ön splitter"); k.box("skirt", 780, 990, -690, 640, 185, 250, True, "Yan etek")
    k.py("intake", ccw([(-500,300),(-600,440),(-500,580),(500,580),(600,440),(500,300)]), -2050, -1900, note="Altıgen ağız")
    for i in range(4): y = -1640+i*150; z = 760+(y+1880)*.1888; k.px("hood_louver", ccw([(y,z),(y,z+62),(y+110,z+34),(y+110,z)]), -330, 330, note="Kaput panjuru" if i == 0 else "")
    for i, z in enumerate((1110, 1205, 1300)): y = 1720-(z-930)*.964; k.px("window_bar", ccw([(y-10,z),(y+46,z-8),(y+14,z+34),(y-42,z+40)]), -640+i*22, 640-i*22, note="Arka cam yerine çelik lama" if i == 0 else "")
    k.py("rear_panel", ccw([(-760,560),(-760,800),(760,800),(760,560)]), 1830, 1886, note="Koyu orta bant")
    for y in (-640, 180, 560): k.box("seam", D+2, D+14, y, y+18, 350, 860, True, "Panel dikişi" if y == -640 else "")
    lower(k, D, [(1700,228),(1860,400),(1880,500),(1820,500),(1680,310)], 740, y0=-710, y1=660); diffuser(k, 700, 1500, 2020, 210, 400, (0, 210, 420, 630))
    r = c.part("frame_wing", "çerçeve kanat", RED)
    r.px("wing_side", ccw([(620,1470),(760,1790),(1890,1860),(1960,1600),(1560,1200),(1330,1330)]), 640, 676, True, "Tavandan kuyruğa inen dik kanat duvarı")
    k.px("wing_low", ccw([(1260,1560),(1290,1605),(1760,1650),(1770,1615)]), -638, 638, note="Çerçevenin alt kanadı"); k.px("wing_top", ccw([(1180,1775),(1215,1825),(1890,1890),(1905,1848)]), -700, 700, note="Çerçevenin üst kanadı")
    t = c.part("vent", "tavan havalandırması", RED); t.px("roof_flap", ccw([(-180,1492),(-180,1520),(40,1570),(60,1492)]), -170, 170, note="Açılıp kapanan tavan kapağı"); c.move("roof_vent", ["vent"], "swing", (0, -60, 1495), (1, 0, 0), 6, .7)
    g = c.part("rivets", "perçinler", CARBON); rivets(g, D+4, 820, (-540, -340, -140, 60, 360)); 
    for i, y in enumerate((-1560, -1300, -1040)): g.box("flare_bolt", 1012, 1034, y-26, y+26, 905, 950, True, "Çamurluk cıvatası" if i == 0 else "")
    for y in (1060, 1300, 1540): g.box("flare_bolt", 1020, 1044, y-26, y+26, 935, 985, True)
    w = c.part("livery", "beyaz livre", WHITE)
    slash(w, "door_plate", D+4, -480, 80, 365, 770, 0, note="Numara plakası"); w.box("rear_plate", -230, 230, 1882, 1906, 590, 775, note="Arka numara alanı")
    y = c.part("accent", "kırmızı livre", RED); ribbon(y, "hood_stripe", hood, 400, 560, mir=True, note="Kaput şeritleri"); y.box("splitter_edge", -580, 580, -2146, -2120, 176, 211, note="Splitter kenarı"); y.px("lower_wedge", ccw([(210,360),(640,360),(640,760)]), D-6, D+16, True, "Arkaya yükselen kırmızı kama"); y.box("belt", D-4, D+18, -700, 660, 868, 900, True, "Omuz çizgisi"); y.box("wing_lip", -698, 698, 1884, 1912, 1858, 1910, note="Kanat dudağı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "62", 280, D+13, -200, 567); rear_no(n, "62", 145, 1906, 0, 682)
    mirror(c, RED, 670, 790, 975, -590, -490, 1010, 1110)
    cage(c, 640, 900, 535, 1430, 620, (1330, 1000), color=YELLOW); driver(c, 295, 10, 1100, "#2B3040", RED, WHITE, 152)
    s = c.part("stops", "stoplar", STOP); s.box("light_bar", -764, 764, 1870, 1912, 806, 842, note="Boydan boya ışık çubuğu"); s.box("bar_end", 700, 764, 1872, 1914, 620, 804, True, "Uçta inen stop"); s.box("wing_stop", -300, 300, 1764, 1786, 1622, 1650, note="Kanattaki üçüncü stop")
    boxpipe(c, 330, 670, 450, 550, 1800, 1980); tow(c, -540, 1886, 510, (-600, -530, -2130, -1980, 225, 370))
    l = c.part("lamps", "farlar", LAMP); l.pz("headlamp", ccw([(470,-2060),(570,-2060),(760,-1960),(760,-1800),(470,-1940)]), 625, 690, True, "Kama far")
    wheels(c, R, 330, 300, 7, "#3E464F"); return c

def racetruck():
    c = Car("racetruck", "Kısa kamyon yarışçısı"); p = c.part("paint", "boyalı gövde", BRONZE); D = 870; R = 480
    c.body(p, [(-1960,260),(-2080,360),(-2100,1010),(-300,1010),(-180,820),(1960,820),(2060,740),(2060,480),(1960,300)],
        [(-760,-2150),(760,-2150),(D,-2020),(D,1980),(820,2090),(-820,2090),(-D,1980),(-D,-2020)],
        [(-800,250),(800,250),(D+10,350),(D+10,1100),(-D-10,1100),(-D-10,350)], "Önde kabin tabanı, arkada alçak şasi")
    fender(p, "front_fender", [(-1920,320),(-1940,800),(-1760,1060),(-820,1060),(-680,820),(-680,320)], -1300, 660, 1055, .95, note="Dev ön çamurluk")
    fender(p, "rear_fender", [(640,320),(640,860),(840,1120),(1760,1120),(1960,860),(1960,320)], 1300, 690, 1060, .95, note="Dev arka çamurluk")
    wells(p, R, 36)
    c.cabin(p, (850,-2060,-330), 1005, (745,-1800,-420), 1960, "Yüksek yarış kabini")
    hollow(p, (750,-1880,-450), 960, (665,-1700,-520), 1896, [[(-1720,1180),(-760,1180),(-760,1760),(-1640,1760)]], [(-620,1330),(620,1330),(590,1770),(-590,1770)], -200, -700)
    windscreen(c, [(-745,1310),(745,1310),(690,1830),(-690,1830)], -1500)
    p.px("deck_fairing", ccw([(-345,1010),(-345,1280),(-180,1280),(620,830),(620,800)]), -640, 640, note="Kabinin arkasından şasiye inen kaporta")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-800,-2240),(800,-2240),(980,-2080),(980,-1790),(-980,-1790),(-980,-2080)], 175, 228, note="Ön splitter"); k.box("skirt", 800, 1020, -640, 610, 195, 265, True, "Yan etek")
    k.py("grille", ccw([(-640,420),(-700,900),(700,900),(640,420)]), -2130, -2000, note="Tam boy ızgara")
    for i, z in enumerate((520, 640, 760)): k.box("grille_bar", -640, 640, -2150, -2120, z, z+40, note="Izgara lamaları" if i == 0 else "")
    k.px("roof_foil", ccw([(-1780,1955),(-1740,2080),(-1600,2110),(-600,2010),(-440,1950)]), -560, 560, note="Tavan rüzgârlığı")
    for i in range(4): y = -120+i*150; z = 1280-(y+180)*.5625; k.px("deck_louver", ccw([(y,z-6),(y+20,z+44),(y+130,z-20),(y+130,z-70)]), -420, 420, note="Motor kapağı panjuru" if i == 0 else "")
    k.box("chassis_deck", -660, 660, 640, 1960, 816, 846, note="Şasi üstü düz tabla")
    k.py("rear_panel", ccw([(-790,470),(-790,760),(790,760),(790,470)]), 2030, 2086, note="Koyu arka panel")
    diffuser(k, 740, 1720, 2220, 215, 430, (0, 240, 480, 700)); k.px("lower_rear", ccw([(1920,240),(2060,380),(2090,490),(2030,490),(1900,330)]), -760, 760, note="Koyu arka alt panel")
    k.px("wing_leg", ccw([(1700,830),(1760,1430),(1900,1430),(1920,830)]), 420, 466, True, "Kanat ayağı"); k.px("wing", ccw([(1620,1415),(1665,1480),(2200,1570),(2214,1522)]), -1000, 1000, note="Ağır arka kanat")
    endplates(p, [(1560,1240),(1560,1540),(2280,1670),(2280,1330),(2150,1240)], 998, 34)
    t = c.part("tanks", "yan depolar ve borular", METAL); t.px("side_tank", ccw([(-560,400),(-560,700),(-480,780),(420,780),(500,700),(500,400),(420,340),(-480,340)]), 860, 1000, True, "Alüminyum yan depo")
    for y in (-330, 230): k.box("tank_strap", 990, 1012, y, y+60, 350, 772, True, "Depo kelepçesi" if y < 0 else "")
    q = c.part("pipes", "egzoz", METAL); q.pz("stack", ngon(92, 8, 745, -215), 1010, 2090, True, "Dik egzoz bacası"); d = c.part("bores", "baca ısı kalkanı", BLACK); d.pz("stack_guard", ngon(118, 8, 745, -215), 1220, 1700, True, "Isı kalkanı"); d.pz("stack_bore", ngon(68, 8, 745, -215), 2060, 2098, True, "Boru içi")
    for i, s_ in enumerate((-1, 1)):
        f = c.part(f"cap_{i}", "baca kapağı", RED); f.box("cap", s_*745-105, s_*745+105, -325, -105, 2112, 2136, note="Titreyen baca kapağı"); c.move(f"stack_cap_{i}", [f"cap_{i}"], "swing", (s_*745, -325, 2124), (1, 0, 0), 14, 2.2)
    w = c.part("livery", "beyaz livre", WHITE); y = c.part("accent", "turuncu livre", "#FF7A1C")
    w.box("deck_plate", -400, 400, 960, 1560, 840, 868, note="Şasi üstünde numara alanı"); w.pz("roof_edge", box2(-700,-590,-1760,-460), 1950, 1974, True, "Tavan kenar şeridi")
    w.px("cab_wedge", ccw([(-2040,1035),(-420,1035),(-420,1130),(-2010,1130)]), 800, 862, True, "Kabini saran beyaz bant"); y.px("cab_line", ccw([(-2020,1135),(-400,1135),(-400,1165),(-2010,1165)]), 795, 856, True, "Turuncu ince bant")
    y.box("splitter_edge", -780, 780, -2256, -2230, 182, 224, note="Splitter kenarı"); y.box("end_sponsor", 1028, 1044, 1700, 2150, 1370, 1470, True, "Uç levha bloğu"); y.box("gurney", -996, 996, 2198, 2232, 1548, 1616, note="Kanat dudağı"); y.py("roof_mark", ccw([(-500,1985),(-300,1985),(-240,2060),(-440,2060)]), -1790, -1700, True, "Rüzgârlık blokları")
    w.px("fender_wedge", ccw([(1000,1040),(1800,1040),(1890,920),(1200,920)]), 1000, 1064, True, "Arka çamurluk kaması"); w.box("rear_plate", -260, 260, 2082, 2106, 520, 725, note="Arka numara alanı"); w.box("front_plate", -300, 300, -2166, -2110, 925, 1005, note="Ön beyaz blok"); w.box("tank_plate", 996, 1016, -240, 200, 410, 720, True, "Depodaki numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "84", 230, 1018, -20, 565); rear_no(n, "84", 155, 2106, 0, 622); roof_no(n, "84", 470, 868, 1260)
    mirror(c, "#FF7A1C", 780, 900, 1000, -1830, -1740, 1480, 1740)
    cage(c, 700, 1020, 610, 1890, -640, None, color=WHITE); driver(c, 330, -1120, 1500, "#E9EDF4", BRONZE, "#FF7A1C", 165)
    s = c.part("stops", "stoplar", STOP)
    for i, x in enumerate((560, 690)): s.box("block_lamp", x, x+105, 2076, 2118, 560, 720, True, "Kare blok stop" if i == 0 else "")
    s.box("wing_stop", -320, 320, 2228, 2246, 1566, 1600, note="Kanattaki üçüncü stop")
    tow(c, -420, 2086, 560, (610, 690, -2240, -2080, 236, 410))
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 720, 860, -2130, -1960, 520, 860, True, "Dikey far bloğu"); l.box("roof_lamp", -420, 420, -1800, -1730, 1900, 1950, note="Tavan ışık çubuğu")
    wheels(c, R, 360, 300, 6, SILVER); return c

ALL = [heavycoupe, worksedan, turbopickup, steelhatch, racetruck]
