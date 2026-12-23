"""Kanyon araçları: uzun yol ve arazi yarışından beş yarış aracı. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Hepsi yüksek gövdeli, kızaklı ve paçalıklıdır; siluetleri ayrıdır: açık kasalı pikap, uzun beş kapılı, alçalan sırtlı coupe, dik kutu 4x4, dar kabinli hafif raid.
Kamera arkadan bakar: stepne, süspansiyon, kızak, stop ve egzoz arkada görünür. Egzozlar yanda ve dikdörtgendir; hiçbir ön ya da arka yüz gibi okunmaz.
Donanım işlevleri (kafes, sürücü, numara, difüzör) Yarış Pisti araçlarıyla ortaktır, gövdelerin hepsi bu dünyaya özgüdür."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
WHITE, YELLOW, CRIMSON, TURQ, SAND, JET, GOLD, ULTRA, CORAL, UMBER = "#F1F3F6", "#FFC928", "#C81D33", "#12959B", "#E2BE86", "#2F3440", "#E3A72B", "#2B45D4", "#FF5A3C", "#6B3323"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, RUBBER = "#23262E", "#3A404D", "#1E2A40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#2B2D33"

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

# ---------- arazi donanımı
def X(p, n, q, x0, x1, mir=False, note=""): p.px(n, ccw(q), x0, x1, mir, note)
def Y(p, n, q, y0, y1, mir=False, note=""): p.py(n, ccw(q), y0, y1, mir, note)
def lean(p, n, a, b, r, k=6, mir=False, note=""):
    """a → b eğik boru (x, y, z); süspansiyon için."""
    p.loft(n, f"xy({a[2]:g})", ngon(r, k, a[0], a[1]), f"xy({b[2]:g})", ngon(r, k, b[0], b[1]), mir, note)
def tyre_back(c, x, y, z, r, w=250, rim=WHITE, k=12):
    """Arkaya bakan yedek teker: lastik ve jant kolları."""
    t = c.part("spare", "yedek lastik", RUBBER); q = c.part("spare_rim", "yedek jant", rim)
    coney(t, "spare_tyre", r-45, y, r, y+45, x, z, k, "Yedek lastik"); t.py("spare_tread", ngon(r, k, x, z), y+45, y+w-45); coney(t, "spare_out", r, y+w-45, r-45, y+w, x, z, k)
    s = r*.62; pts = []
    for i in range(6):
        a = 2*math.pi*i/6
        for da, R in ((-.14, s), (.14, s), (math.pi/6, s*.34)): pts.append((x+R*math.cos(a+da), z+R*math.sin(a+da)))
    q.py("spare_spokes", pts, y+w-6, y+w+26, note="Yedek jant kolları"); q.py("spare_nut", ngon(52, 6, x, z), y+w, y+w+60, note="Bağlama somunu")
def skid(k, y, z, w, note="Ön kızak"):
    """Burnun altını koruyan eğik kızak; y burun ucu, z alt kenar."""
    X(k, "skid", [(y-60, z+150), (y-60, z+205), (y+60, z+215), (y+420, z+40), (y+420, z-15), (y+190, z-15)], -w, w, note=note)
def flaps(c, color, z0=230, z1=640, yr=1812, yf=-790):
    q = c.part("mudflaps", "çamur paçalıkları", color); q.box("rear_flap", 705, 1012, yr, yr+24, z0, z1, True, "Arka paçalık"); q.box("front_flap", 720, 1005, yf, yf+24, z0, z1-60, True, "Ön paçalık")
def pods(c, xs, y, z0, z1, w, back=110):
    """Öne bakan dik dörtgen uzak farlar: koyu kasa, aydınlık cam."""
    h = c.part("pods", "uzak far kasaları", BLACK); g = c.part("pod_glass", "uzak farlar", LAMP)
    for i, x in enumerate(xs): h.box("pod", x-w/2, x+w/2, y, y+back, z0, z1, True, "Uzak far kasası" if i == 0 else ""); g.box("pod_lens", x-w/2+16, x+w/2-16, y-16, y+8, z0+16, z1-16, True, "Uzak far" if i == 0 else "")
def springs(c, color, a, b, r=62, note="Uzun yollu amortisör", k=3):
    m = c.parts.get("metal") or c.part("metal", "çelik donanım", METAL); s = c.parts.get("springs") or c.part("springs", "yaylar", color)
    f = lambda t: tuple(round(a[i]+(b[i]-a[i])*t, 2) for i in range(3)); lean(m, "damper", a, b, r*.55, 6, True, note)
    for i in range(k): lean(s, "coil", f(.24+i*.2), f(.36+i*.2), r, 8, True, "Yay sarımı" if i == 0 else "")
def rain(c, x0, x1, y0, y1, z0, z1, mir=False):
    """Toz bulutunda yanıp sönen arka ışık."""
    c.part("rain", "toz ışığı", STOP).box("rain_light", x0, x1, y0, y1, z0, z1, mir, "Toz ışığı"); c.move("rain_light", ["rain"], "pulse", (0 if mir else (x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (0, 1, 0), .1 if mir else .2, 2)
def aerial(c, x, y, z, h, amp=9, speed=1.8):
    c.part("antenna", "telsiz anteni", CARBON).box("antenna", x-11, x+11, y-11, y+11, z-20, z+h, note="Telsiz anteni"); c.move("antenna", ["antenna"], "swing", (x, y, z+10), (1, 0, 0), amp, speed)

def trophy():
    c = Car("trophy", "Trophy pikap"); p = c.part("paint", "boyalı gövde", WHITE); D = 840; R = 460
    c.body(p, [(-1930,440),(-2070,570),(-2060,900),(-1920,1000),(-780,1140),(600,1160),(600,440)],
        [(-620,-2090),(620,-2090),(800,-1900),(D,-1000),(D,620),(-D,620),(-D,-1000),(-800,-1900)],
        [(-770,430),(770,430),(D+10,550),(D+10,1010),(740,1170),(-740,1170),(-D-10,1010),(-D-10,550)], "Yüksek, kısa kabinli burun")
    X(p, "bedside", [(540,700),(540,1100),(700,1180),(2030,1225),(2130,1150),(2090,740)], 740, 862, True, "Ayrı duran arka yan panel")
    boxflare(c, p, R, 640, 700, 1040, (10, 45), 30, floor=420, gap=62)
    c.cabin(p, (735,-780,560), 1080, (615,-350,440), 1690, "Kısa yarış kabini")
    hollow(p, (640,-590,480), 1010, (555,-290,370), 1635, [[(-600,1185),(350,1185),(350,1610),(-290,1610)]], [(-560,1215),(560,1215),(500,1600),(-500,1600)], 900, 100)
    windscreen(c, [(-650,1165),(650,1165),(565,1635),(-565,1635)], -100)
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2130, 390, 560); k.pz("splitter", [(-640,-2190),(640,-2190),(900,-1990),(900,-1900),(-900,-1900),(-900,-1990)], 505, 548, note="Kalkık ön splitter")
    Y(k, "grille", [(-540,640),(-490,860),(490,860),(540,640)], -2095, -1990, note="Ön hava girişi"); k.box("rock_slider", 790, 930, -745, 745, 420, 500, True, "Kaya kızağı"); X(k, "hood_vent", [(-1560,1022),(-1160,1071),(-1160,1099),(-1560,1050)], 190, 520, True, "Kaput havalandırması")
    k.box("bed_floor", -735, 735, 605, 2060, 640, 690, note="Açık kasa tabanı"); k.box("chassis_rail", 400, 500, 600, 2080, 520, 645, True, "Şasi kirişi")
    Y(k, "tail_panel", [(-740,770),(-740,1120),(740,1120),(740,770)], 2060, 2116, note="Koyu arka panel"); X(k, "tail_deck", [(1800,1190),(2170,1330),(2190,1290),(1850,1140)], -862, 862, note="Kalkık arka deflektör")
    diffuser(k, 470, 1780, 2170, 440, 560, (0, 300), "Arka kızak ve difüzör"); X(k, "roof_scoop", [(-250,1680),(-250,1800),(-160,1815),(360,1700)], -190, 190, note="Tavan hava girişi")
    m = c.part("metal", "çelik donanım", METAL); m.box("axle", -700, 700, 1240, 1360, 405, 520, note="Arka aks"); m.box("axle_case", -170, 170, 1150, 1480, 330, 600, note="Diferansiyel")
    m.box("fuel_cell", 60, 640, 1020, 1640, 690, 1010, note="Yakıt hücresi"); m.pz("filler", ngon(80, 8, 350, 1330), 1005, 1060, note="Dolum kapağı")
    springs(c, CRIMSON, (585, 1180, 540), (560, 860, 1200), 78, k=2); tyre_back(c, -330, 1330, 1128, 425, 260)
    w = c.part("livery", "kızıl livre", CRIMSON)
    X(w, "door_block", [(-760,560),(250,560),(560,1040),(-480,1040)], D-4, D+20, True, "Kapıda keskin kızıl blok")
    ribbon(w, "hood_stripe", [(-1910,1001),(-790,1140)], -150, 150, note="Kaput şeridi"); X(w, "bed_stripe", [(1130,1120),(2060,1120),(2095,1170),(2030,1212),(1190,1184)], 850, 884, True, "Arka yan panel şeridi")
    w.box("roof_block", -430, 430, -330, 430, 1675, 1703, note="Tavan bloğu"); X(w, "deck_edge", [(2160,1322),(2160,1372),(2200,1384),(2200,1300)], -866, 866, note="Kızıl deflektör dudağı")
    g = c.part("rear_cage", "arka takla borusu", CRIMSON); X(g, "rear_stay", [(420,1690),(420,1620),(1960,1150),(2060,1150)], 560, 618, True, "Kasaya inen takla borusu"); Y(g, "stay_tie", box2(-575, 575, 1372, 1430), 1240, 1300, note="Bağ borusu")
    n = c.part("number", "yarış numarası", WHITE); side_no(n, "63", 330, D+18, -105, 800)
    b = c.part("plate", "sarı plaka", YELLOW); b.box("tail_plate", -290, 290, 2100, 2136, 820, 1080, note="Arka numara alanı"); b.box("splitter_edge", -620, 620, -2206, -2182, 512, 542, note="Splitter kenarı"); slash(b, "sponsor", D+20, 300, 420, 590, 660, .65, note="Sponsor bloğu")
    d = c.part("digits", "arka numara", BLACK); rear_no(d, "63", 205, 2136, 0, 950)
    mirror(c, CRIMSON, 690, 800, 1000, -560, -450, 1200, 1330)
    cage(c, 645, 1010, 550, 1632, 380, None, color=METAL); driver(c, 300, -40, 1240, "#2B3040", WHITE, CRIMSON, 155)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 735, 860, 2090, 2150, 800, 1110, True, "Dik stop"); rain(c, 420, 640, 2105, 2140, 1010, 1070, True)
    aerial(c, -549, 411, 1690, 540, 11); outlet(c, 520, 730, 575, 676, 1980, 2170); tow(c, 0, 2120, 690, (380, 440, -2180, -2040, 560, 690)); flaps(c, CRIMSON, 260, 720)
    k.box("light_bar", -580, 580, -400, -340, 1690, 1735, note="Tavan far barı"); pods(c, (170, 440), -440, 1735, 1870, 230)
    l = c.part("lamps", "farlar", LAMP); Y(l, "headlamp", [(560,720),(760,720),(760,850),(560,870)], -2075, -1860, True, "Keskin far")
    wheels(c, R, 320, 285, 6, CRIMSON); return c

def longrally():
    c = Car("longrally", "Uzun yol ralli"); p = c.part("paint", "boyalı gövde", TURQ); D = 850; R = 450
    c.body(p, [(-1990,340),(-2100,450),(-2090,800),(-1960,890),(-860,1000),(1500,1060),(2030,1070),(2100,1010),(2090,560),(1960,340)],
        [(-660,-2120),(660,-2120),(820,-1950),(D,-1000),(D,1900),(810,2110),(-810,2110),(-D,1900),(-D,-1000),(-820,-1950)],
        [(-790,330),(790,330),(D+10,440),(D+10,900),(740,1075),(-740,1075),(-D-10,900),(-D-10,440)], "Uzun, yüksek ralli gövdesi")
    boxflare(c, p, R, 620, 750, 1030, (10, 25), 25, floor=350, gap=50)
    c.cabin(p, (745,-840,2030), 990, (600,-280,1560), 1580, "Arkaya kadar uzanan kabin")
    hollow(p, (640,-640,1880), 930, (540,-220,1480), 1525, [[(-640,1075),(80,1075),(80,1500),(-240,1500)], [(170,1075),(850,1075),(850,1500),(170,1500)], [(940,1075),(1700,1075),(1420,1500),(940,1500)]], [(-600,1130),(600,1130),(510,1490),(-510,1490)], 2300, 1200)
    windscreen(c, [(-660,1050),(660,1050),(555,1525),(-555,1525)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2150, 285, 600); k.pz("splitter", [(-700,-2230),(700,-2230),(940,-2010),(940,-1780),(-940,-1780),(-940,-2010)], 330, 372, note="Ön splitter")
    Y(k, "grille", [(-560,470),(-560,690),(560,690),(560,470)], -2125, -2010, note="Tek parça ön ızgara"); k.box("skirt", 790, 985, -745, 745, 300, 365, True, "Yan etek kızağı")
    Y(k, "rear_panel", [(-780,560),(-800,800),(800,800),(780,560)], 2080, 2136, note="Koyu arka panel"); lower(k, D, [(1960,330),(2110,470),(2110,570),(2060,570),(1940,400)], 740, z1=440, sill=325)
    diffuser(k, 640, 1760, 2210, 320, 470, (0, 260, 520)); X(k, "wing_leg", [(1560,1540),(1660,1540),(1830,1850),(1690,1850)], 420, 456, True, "İkinci kat kanat ayağı")
    X(k, "wing_low", [(1500,1570),(1520,1625),(2060,1690),(2075,1655)], -650, 650, note="Alt tavan kanadı"); X(k, "wing_high", [(1660,1830),(1680,1875),(2080,1950),(2095,1915)], -650, 650, note="Üst tavan kanadı")
    k.box("snorkel_pipe", -790, -700, -760, -650, 960, 1600, note="Yüksek hava borusu"); k.box("snorkel_head", -810, -680, -800, -600, 1600, 1720, note="Hava borusu başlığı"); X(k, "roof_scoop", [(-170,1570),(-170,1690),(-90,1700),(400,1585)], -80, 80, note="Tavan hava girişi")
    for y in (-1400, -1220): k.box("louver", 780, 960, y-46, y+46, 860, 1030, True, "Çamurluk ızgarası" if y < -1300 else "")
    X(k, "hood_vent", [(-1560,932),(-1200,968),(-1200,994),(-1560,958)], 330, 560, True, "Kaput havalandırması")
    k.box("cargo_floor", -560, 560, 720, 1800, 925, 965, note="Koyu arka bölme tabanı")
    q = c.part("wing_ends", "kanat uçları", CORAL); endplates(q, [(1480,1540),(1640,1900),(2120,2000),(2140,1620),(2020,1580)], 646, 28); X(q, "gurney", [(2062,1942),(2062,1990),(2105,1996),(2105,1915)], -650, 650, note="Kanat dudağı")
    s2 = c.part("livery", "kum rengi livre", SAND)
    X(s2, "lower_wedge", [(-790,450),(790,450),(790,870),(620,870),(-200,640),(-790,640)], D-4, D+19, True, "Yükselen kum rengi kama"); ribbon(s2, "hood_side", [(-1950,891),(-870,1000)], 90, 300, mir=True, note="Çift kaput şeridi"); s2.box("roof_stripe", 90, 300, -260, 1480, 1565, 1592, True, "Çift tavan şeridi")
    Y(s2, "tail_band", [(-740,820),(-740,1040),(740,1040),(740,820)], 2090, 2126, note="Bagaj bandı")
    w = c.part("plate", "beyaz plaka", WHITE); slash(w, "door_plate", D+20, -560, -80, 500, 850, .15, note="Numara plakası"); w.box("tail_plate", -270, 270, 2110, 2146, 830, 1060, note="Arka numara alanı"); w.box("roof_plate", -330, 330, 560, 1130, 1570, 1606, note="Tavan numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "29", 270, D+28, -295, 675); rear_no(n, "29", 180, 2146, 0, 945); roof_no(n, "29", 420, 1606, 845)
    o = c.part("accent", "mercan bloklar", CORAL); slash(o, "door_slash", D+20, 60, 130, 700, 890, .6, note="Mercan şerit"); slash(o, "sponsor", D+20, 260, 420, 510, 590, .3, note="Sponsor bloğu"); o.box("splitter_edge", -680, 680, -2246, -2222, 337, 366, note="Splitter kenarı")
    mirror(c, CORAL, 690, 800, 1000, -600, -490, 1070, 1190)
    cage(c, 655, 930, 545, 1522, 620, (1640, 980), color=WHITE); driver(c, 300, 40, 1140, "#E9EDF4", CORAL, BLACK, 155)
    t = c.part("stops", "stoplar", STOP); Y(t, "tail_lamp", [(420,700),(420,780),(700,780),(700,1030),(800,1030),(800,700)], 2100, 2154, True, "Köşeyi dönen stop"); t.box("third_stop", -300, 300, 2070, 2102, 1660, 1692, note="Kanat altı stop")
    rain(c, -60, 60, 2130, 2180, 610, 720); aerial(c, -409, 1241, 1580, 480, 9, 2)
    outlet(c, 480, 740, 570, 665, 2040, 2230); tow(c, -320, 2140, 640, (-560, -500, -2230, -2090, 380, 500)); flaps(c, CORAL, 210, 640)
    k.box("pod_bar", -580, 580, -2160, -2090, 700, 740, note="Uzak far barı"); pods(c, (150, 435), -2220, 735, 895, 250)
    l = c.part("lamps", "farlar", LAMP); Y(l, "headlamp", [(610,690),(800,690),(790,820),(610,810)], -2100, -1920, True, "Kısa far")
    wheels(c, R, 315, 295, 8, WHITE); return c

def offcoupe():
    c = Car("offcoupe", "Arazi coupe"); p = c.part("paint", "boyalı gövde", JET); D = 845; R = 455
    c.body(p, [(-1960,350),(-2060,450),(-2040,680),(-1880,800),(-900,930),(400,990),(1500,1010),(2020,900),(2080,820),(2060,520),(1900,350)],
        [(-560,-2080),(560,-2080),(800,-1860),(D,-1000),(D,1700),(740,2095),(-740,2095),(-D,1700),(-D,-1000),(-800,-1860)],
        [(-780,340),(780,340),(D+10,450),(D+10,850),(690,1015),(-690,1015),(-D-10,850),(-D-10,450)], "Arkaya alçalan coupe gövdesi")
    boxflare(c, p, R, 635, 740, 1040, (0, 60), 35, floor=360, gap=52)
    c.cabin(p, (715,-720,1880), 930, (555,-130,560), 1490, "Tek yayda akan sırt")
    hollow(p, (620,-500,900), 870, (490,-80,470), 1435, [[(-480,1015),(420,1015),(420,1410),(-130,1410)]], None, 0, 0)
    windscreen(c, [(-630,985),(630,985),(505,1440),(-505,1440)], 80)
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2110, 300, 500); k.pz("splitter", [(-600,-2180),(600,-2180),(930,-1940),(930,-1780),(-930,-1780),(-930,-1940)], 345, 385, note="Ön splitter"); Y(k, "intake", [(-430,470),(-430,620),(430,620),(430,470)], -2085, -1980, note="Ön hava girişi")
    k.box("skirt", 790, 975, -745, 745, 310, 375, True, "Yan etek kızağı"); lower(k, D, [(1900,340),(2075,500),(2090,600),(2030,600),(1890,410)], 680, z1=445, sill=335)
    X(k, "side_scoop", [(500,660),(560,860),(740,880),(740,660)], 830, 905, True, "Motor hava girişi")
    diffuser(k, 600, 1760, 2190, 330, 490, (0, 220, 420)); X(k, "tail_grille", [(1840,926),(2075,815),(2115,815),(2115,640),(2050,640)], -650, 650, note="Açık motor bölmesi")
    y2 = c.part("livery", "altın livre", GOLD)
    X(y2, "door_wedge", [(-740,455),(560,455),(330,640),(-740,560)], D-4, D+19, True, "Alttan incelen altın kama"); ribbon(y2, "nose_v", [(-1870,801),(-910,929)], 230, 420, mir=True, note="Kaput şeritleri"); y2.box("roof_stripe", 230, 420, -110, 540, 1475, 1502, True, "Tavan şeritleri")
    for i in range(4):
        y0 = 600+i*290; z0 = 1490-(y0-560)*560/1320; e = 560/1320; X(y2, "back_louver", [(y0,z0-30),(y0,z0+34),(y0+190,z0+34-190*e),(y0+190,z0-30-190*e)], -430-i*28, 430+i*28, note="Sırt panjuru" if i == 0 else "")
    b = c.part("ducktail", "kalkık kuyruk kanadı", JET); X(b, "ducktail", [(1700,975),(2090,1230),(2170,1240),(2150,1180),(2000,890)], -700, 700, note="Kuyruktan yükselen kanat"); X(y2, "duck_edge", [(2080,1218),(2080,1262),(2185,1278),(2185,1218)], -704, 704, note="Altın kanat dudağı")
    X(k, "duck_side", [(1660,940),(2060,1290),(2200,1310),(2190,960),(2050,860)], 700, 728, True, "Kuyruk yan levhası")
    g = c.part("guard", "arka boru koruma", GOLD); g.box("guard_bar", -640, 640, 2170, 2226, 560, 616, note="Boru koruma"); g.box("guard_arm", 400, 456, 2010, 2175, 562, 614, True, "Koruma kolu")
    e = c.part("metal", "motor bloğu", METAL); e.box("engine", -330, 330, 2085, 2140, 670, 790, note="Görünen motor bloğu"); [e.box("fin", -330, 330, 2130, 2152, 678+i*30, 692+i*30) for i in range(4)]
    w = c.part("plate", "beyaz plaka", WHITE); slash(w, "door_plate", D+10, -480, 40, 600, 850, .15, note="Numara plakası"); X(w, "tail_plate", [(2100,960),(2100,1170),(2200,1175),(2200,960)], -250, 250, note="Arka numara alanı"); w.box("roof_plate", -190, 190, 60, 460, 1475, 1504, note="Tavan numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "88", 200, D+18, -200, 725); rear_no(n, "88", 160, 2200, 0, 1066); roof_no(n, "88", 250, 1504, 260)
    o = c.part("accent", "kırmızı bloklar", STOP); slash(o, "sponsor", D+19, 120, 260, 475, 540, .3, note="Sponsor bloğu"); slash(o, "door_slash", D+10, 180, 240, 660, 860, .5, note="Kırmızı çizgi"); o.box("splitter_edge", -580, 580, -2196, -2172, 350, 380, note="Splitter kenarı")
    mirror(c, GOLD, 650, 780, 980, -480, -380, 1010, 1120)
    cage(c, 600, 880, 480, 1430, 480, None, color=GOLD); driver(c, 280, 90, 1060, "#E9EDF4", GOLD, BLACK, 145)
    s = c.part("stops", "stoplar", STOP); Y(s, "tail_bar", [(-740,810),(-740,862),(740,862),(740,810)], 2060, 2126, note="Boydan boya stop")
    rain(c, -55, 55, 2150, 2200, 510, 555); outlet(c, 560, 730, 650, 770, 1980, 2170); tow(c, -240, 2226, 588, (360, 420, -2180, -2050, 395, 520), STOP); flaps(c, GOLD, 220, 660)
    k.box("light_case", -500, 500, -60, 44, 1480, 1610, note="Tavan far kasası"); lm = c.part("bar_light", "tavan farı", LAMP); lm.box("bar_light", -480, 480, -84, -52, 1525, 1598, note="Uzun tavan farı")
    l = c.part("lamps", "farlar", LAMP); Y(l, "headlamp", [(480,640),(760,640),(760,700),(480,700)], -2065, -1780, True, "İnce far"); l.box("nose_light", -300, 300, -2085, -1990, 380+330, 760, note="Burun far çubuğu")
    wheels(c, R, 325, 285, 5, GOLD); return c

def endurance():
    c = Car("endurance", "Dayanıklılık 4x4"); p = c.part("paint", "boyalı gövde", SAND); D = 850; R = 460
    c.body(p, [(-1930,430),(-2010,520),(-2010,930),(-1930,1040),(-900,1120),(1900,1150),(1960,1090),(1960,560),(1880,430)],
        [(-740,-2030),(740,-2030),(830,-1920),(D,-1000),(D,1900),(820,1970),(-820,1970),(-D,1900),(-D,-1000),(-830,-1920)],
        [(-790,420),(790,420),(D+10,520),(D+10,1050),(790,1160),(-790,1160),(-D-10,1050),(-D-10,520)], "Dik kutu gövde")
    boxflare(c, p, R, 630, 750, 1040, (20, 20), 20, floor=420, gap=58)
    c.cabin(p, (770,-820,1930), 1090, (680,-520,1800), 1800, "Dik ve yüksek kabin")
    hollow(p, (680,-670,1830), 1030, (610,-450,1710), 1745, [[(-600,1210),(200,1210),(200,1690),(-430,1690)], [(330,1210),(1450,1210),(1450,1690),(330,1690)]], [(-640,1260),(640,1260),(580,1690),(-580,1690)], 2300, 1200)
    windscreen(c, [(-700,1160),(700,1160),(625,1735),(-625,1735)], -200)
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2060, 370, 600); k.pz("splitter", [(-760,-2130),(760,-2130),(930,-1980),(930,-1880),(-930,-1880),(-930,-1980)], 470, 520, note="Kalkık ön splitter")
    Y(k, "grille", [(-790,620),(-790,890),(790,890),(790,620)], -2035, -1930, note="Boydan boya ızgara"); k.box("rock_slider", 790, 960, -740, 740, 400, 470, True, "Kaya kızağı"); X(k, "hood_vent", [(-1600,1066),(-1200,1097),(-1200,1125),(-1600,1094)], 230, 560, True, "Kaput havalandırması")
    Y(k, "rear_panel", [(-800,560),(-800,760),(800,760),(800,560)], 1950, 2030, note="Koyu çelik tampon"); diffuser(k, 560, 1660, 2060, 430, 540, (0, 260, 500), "Arka kızak ve difüzör")
    k.box("snorkel_pipe", -880, -790, -800, -690, 1050, 1800, note="Yüksek hava borusu"); k.box("snorkel_head", -900, -770, -850, -650, 1800, 1930, note="Hava borusu başlığı")
    k.box("cargo_floor", -600, 600, 660, 1740, 1025, 1065, note="Koyu arka bölme tabanı")
    rk = c.part("rack", "tavan taşıyıcısı", CARBON); rk.box("rack_side", 610, 660, -420, 1740, 1880, 1930, True, "Tavan rayı"); [rk.box("rack_bar", -620, 620, y, y+50, 1870, 1905, note="Enine çubuk" if y < -300 else "") for y in (-400, 320, 1040, 1680)]; [rk.box("rack_foot", 610, 660, y, y+50, 1790, 1890, True) for y in (-300, 1600)]
    bx = c.part("cases", "servis yükü", UMBER); bx.box("case", 60, 560, 1080, 1660, 1905, 2090, note="Servis sandığı"); bx.box("sand_ramp", -560, -130, 380, 1660, 1905, 1965, note="Kum rampası"); [bx.box("ramp_rib", -560, -130, y, y+70, 1960, 1990) for y in (480, 760, 1040, 1320)]
    X(k, "roof_wing", [(1760,1800),(1770,1850),(2080,1890),(2090,1855)], -690, 690, note="Tavan arka kanadı"); X(k, "wing_end", [(1740,1760),(1740,1870),(2110,1930),(2110,1790)], 690, 716, True, "Kanat ucu")
    u = c.part("livery", "koyu kızıl livre", UMBER)
    X(u, "lower_block", [(-780,530),(780,530),(780,760),(300,760),(60,1040),(-240,1040),(-20,760),(-780,760)], D-4, D+19, True, "Alt blok ve eğik şerit"); ribbon(u, "hood_stripe", [(-1920,1041),(-910,1120)], -170, 170, note="Kaput şeridi"); X(u, "tail_block", [(1950,800),(1950,1090),(1985,1090),(1985,800)], 100, 820, note="Arka kapı bloğu")
    t = c.part("accent", "turkuaz bloklar", TURQ); X(t, "door_line", [(120,1040),(200,1040),(440,760),(360,760)], D-4, D+20, True, "Turkuaz çizgi"); slash(t, "sponsor", D+20, 420, 700, 590, 680, .3, note="Sponsor bloğu"); t.box("splitter_edge", -740, 740, -2146, -2122, 478, 512, note="Splitter kenarı"); t.box("case_strap", 270, 340, 1070, 1670, 1900, 2100, note="Sandık kayışı")
    w = c.part("plate", "beyaz plaka", WHITE); w.box("door_plate", D-4, D+24, -640, -270, 640, 1010, True, "Numara plakası"); w.box("tail_plate", 180, 680, 1980, 2006, 820, 1070, note="Arka numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "47", 250, D+28, -455, 825); rear_no(n, "47", 200, 2006, 430, 945)
    mirror(c, UMBER, 740, 850, 1050, -640, -520, 1220, 1400)
    cage(c, 680, 1030, 612, 1740, 560, (1600, 1080), color=TURQ); driver(c, 330, -60, 1310, "#2B3040", WHITE, TURQ, 160)
    k.box("spare_mount", -430, -230, 1930, 1990, 900, 1120, note="Stepne bağlantısı"); tyre_back(c, -330, 1985, 1010, 400, 230, TURQ)
    st = c.part("ladder", "arka merdiven", METAL); [st.box("ladder_side", x, x+44, 1985, 2030, 1130, 1880, note="Arka merdiven" if x < 400 else "") for x in (330, 636)]; [st.box("rung", 340, 670, 1990, 2024, z, z+40) for z in (1240, 1400, 1560, 1720)]; [st.box("ladder_arm", x, x+40, 1880, 2000, 1780, 1820) for x in (332, 638)]; [st.box("ladder_foot", x, x+40, 1900, 2000, 1132, 1170) for x in (332, 638)]
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 740, 845, 1940, 2000, 800, 1110, True, "Dik stop"); rain(c, -90, 90, 2020, 2052, 630, 700)
    aerial(c, -639, 1711, 1800, 620, 9, 1.5); outlet(c, 520, 760, 600, 710, 1960, 2130); tow(c, -320, 2030, 660, (480, 545, -2130, -2000, 525, 660)); flaps(c, UMBER, 240, 700)
    k.box("light_bar", -600, 600, -500, -440, 1790, 1850, note="Tavan far barı"); pods(c, (165, 445), -545, 1850, 2000, 240)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 560, 760, -2055, -1960, 670, 840, True, "Dörtgen far"); l.box("fog_lamp", 600, 740, -2060, -1960, 540, 600, True, "Sis farı")
    wheels(c, R, 325, 280, 6, UMBER); return c

def lightraid():
    c = Car("lightraid", "Hafif raid"); p = c.part("paint", "boyalı gövde", ULTRA); R = 455
    c.body(p, [(-1880,360),(-2050,450),(-2040,560),(-1500,800),(-900,900),(900,900),(1100,860),(1100,360)],
        [(-330,-2070),(330,-2070),(560,-1500),(650,-760),(780,-560),(780,700),(620,1100),(-620,1100),(-780,700),(-780,-560),(-650,-760),(-560,-1500)],
        [(-700,350),(700,350),(790,450),(790,760),(650,905),(-650,905),(-790,760),(-790,450)], "Dar burunlu, geniş yanlı hafif gövde")
    X(p, "front_fender", [(-1860,690),(-1700,960),(-1420,1050),(-1120,1040),(-820,890),(-700,560),(-770,540),(-890,830),(-1140,975),(-1420,985),(-1650,900),(-1800,670)], 640, 1040, True, "Ayrı ön çamurluk")
    X(p, "rear_fender", [(700,520),(780,910),(1120,1060),(1500,1070),(1820,980),(2040,820),(2020,760),(1800,910),(1480,1005),(1140,995),(850,860),(790,500)], 640, 1045, True, "Ayrı arka çamurluk")
    c.cabin(p, (600,-900,860), 880, (400,-330,380), 1500, "Dar damla kabin")
    hollow(p, (500,-690,620), 830, (330,-280,310), 1445, [[(-560,985),(260,985),(260,1410),(-300,1410)]], None, 0, 0)
    windscreen(c, [(-520,950),(520,950),(350,1450),(-350,1450)], -120)
    X(p, "engine_cover", [(700,860),(420,1430),(640,1440),(1500,1090),(1660,860)], -330, 330, note="Motor kapağı")
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2110, 300, 330); k.pz("splitter", [(-420,-2180),(420,-2180),(1000,-1960),(1000,-1860),(-1000,-1860),(-1000,-1960)], 420, 460, note="Ön splitter"); X(k, "splitter_leg", [(-1960,455),(-1900,455),(-1780,760),(-1830,760)], 830, 860, True, "Splitter askısı")
    k.box("skid_floor", -640, 640, -1500, 1650, 300, 362, note="Boydan kızak taban"); k.box("rock_slider", 760, 900, -560, 640, 340, 420, True, "Kaya kızağı"); X(k, "side_pod", [(-420,460),(-300,760),(560,760),(640,460)], 770, 800, True, "Koyu yan panel")
    X(k, "airbox", [(60,1480),(60,1690),(150,1710),(760,1500),(760,1400),(300,1420)], -150, 150, note="Tavan hava kutusu"); k.box("gearbox", -190, 190, 1500, 2010, 380, 720, note="Açık şanzıman")
    X(k, "wing_pylon", [(1560,700),(1800,1560),(1930,1560),(1800,700)], 150, 186, True, "Çift kanat ayağı"); X(k, "wing", [(1700,1540),(1725,1590),(2120,1650),(2135,1612)], -930, 930, note="Yüksek arka kanat")
    diffuser(k, 560, 1640, 2150, 300, 480, (0, 200, 400)); X(k, "engine_grille", [(1180,1205),(1195,1240),(1480,1123),(1465,1088)], -250, 250, note="Motor ızgarası")
    f = c.part("flap", "kanat flabı", CORAL); X(f, "flap", [(2118,1645),(2120,1682),(2290,1770),(2305,1738)], -926, 926, note="Ayarlı üst flap"); c.move("wing_flap", ["flap"], "swing", (0, 2122, 1660), (1, 0, 0), 8, .5)
    q = c.part("wing_ends", "kanat uçları", WHITE); endplates(q, [(1660,1430),(1660,1640),(2310,1800),(2310,1430)], 930, 28)
    m = c.part("metal", "çelik donanım", METAL)
    for y in (1160, 1440): m.box("rear_arm", 170, 730, y-34, y+34, 420, 480, True, "Alt salıncak" if y < 1200 else "")
    m.box("half_shaft", 180, 720, 1262, 1338, 520, 590, True, "Aks mili"); m.box("front_arm", 380, 730, -1400, -1340, 420, 478, True, "Ön salıncak"); m.box("front_arm", 380, 730, -1240, -1180, 420, 478, True)
    springs(c, CORAL, (600, 1420, 470), (300, 1240, 1080), 82); springs(c, CORAL, (640, -1300, 470), (430, -1220, 860), 66, "Ön amortisör")
    m.box("fender_strut", 330, 700, 1880, 1930, 800, 860, True, "Çamurluk askısı"); m.box("frame_side", 300, 360, 1500, 1970, 800, 860, True, "Arka boru çerçeve"); lean(m, "fender_strut", (540, -1225, 780), (690, -1225, 1005), 34, 6, True)
    m.box("tail_beam", -720, 720, 1965, 2015, 800, 860, note="Arka çerçeve kirişi"); m.box("tail_beam", -420, 420, 1965, 2015, 520, 570); m.box("tail_post", 340, 400, 1966, 2014, 560, 810, True)
    w = c.part("livery", "beyaz livre", WHITE)
    ribbon(w, "nose_stripe", [(-2030,564),(-1500,800),(-900,900)], -110, 110, note="Burun şeridi"); X(w, "front_stripe", [(-1420,1000),(-1420,1064),(-1120,1054),(-1120,990)], 760, 900, True, "Ön çamurluk şeridi"); X(w, "rear_stripe", [(1120,1010),(1120,1074),(1500,1084),(1500,1020)], 760, 900, True, "Arka çamurluk şeridi"); X(w, "rear_drop", [(1500,1030),(1500,1084),(1820,994),(2046,832),(2030,790),(1810,940)], 760, 900, True)
    w.box("roof_plate", -260, 260, -260, 40, 1490, 1514, note="Tavan numara alanı"); slash(w, "door_plate", 800, -330, 100, 490, 750, .1, note="Numara plakası"); w.box("tail_plate", -260, 260, 2010, 2040, 590, 800, note="Arka numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "5", 210, 808, -100, 620); rear_no(n, "5", 170, 2040, 0, 695); roof_no(n, "5", 230, 1514, -110)
    for i, v in enumerate(digits("5", 210)): n.px("end_number", ccw([(2000+a, 1590+b) for a, b in v]), 950, 972, note="Uç levha numarası" if i == 0 else ""); n.px("end_number", ccw([(2000-a, 1590+b) for a, b in v]), -972, -950)
    o = c.part("accent", "mercan bloklar", CORAL); slash(o, "side_slash", 800, 190, 280, 480, 750, .5, note="Mercan şerit"); slash(o, "side_slash", 800, 340, 380, 480, 750, .5); o.box("splitter_edge", -410, 410, -2196, -2172, 426, 456, note="Splitter kenarı"); o.box("airbox_mouth", -110, 110, 44, 72, 1510, 1670, note="Hava kutusu ağzı")
    mirror(c, WHITE, 520, 700, 880, -640, -550, 1060, 1170)
    cage(c, 480, 860, 335, 1440, 330, None, color=CORAL); driver(c, 0, -60, 1090, "#2B3040", CORAL, WHITE, 140)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 480, 720, 1990, 2050, 790, 870, True, "Yatay stop"); rain(c, -60, 60, 2015, 2060, 510, 570)
    outlet(c, 440, 640, 600, 720, 1700, 2110); m.box("pipe_arm", 380, 460, 1970, 2010, 640, 690, True, "Egzoz askısı"); tow(c, 0, 2140, 440, (-40, 40, -2230, -2090, 455, 560)); flaps(c, CORAL, 230, 700, 1850)
    l = c.part("lamps", "farlar", LAMP); Y(l, "headlamp", [(700,740),(980,740),(980,830),(700,830)], -1880, -1700, True, "Çamurluk farı"); l.box("nose_light", -210, 210, -1930, -1780, 600, 676, note="Burun far çubuğu")
    wheels(c, R, 320, 285, 5, WHITE); return c

ALL = [trophy, longrally, offcoupe, endurance, lightraid]
