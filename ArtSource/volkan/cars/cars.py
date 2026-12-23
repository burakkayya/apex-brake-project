"""Volkan'ın dört rakibi: lav tarlası için koyu gövdeli arazi yarışçıları. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Oyuncu aracı Magma ayrı üretilir: magma.py. Siluetler ayrıdır: kabini önde açık kasalı ağır kamyonet, arkası radyatör kuleli pikap, sırt yüzgeçli alçak
prototip, dev kanatlı üç kutu sedan. Isı donanımı ortaktır: levha kalkan, altın folyo, panjur. Egzozlar yanda ve dikdörtgendir; hiçbir arka yüz gibi okunmaz.
Donanım işlevleri (kafes, sürücü, numara, difüzör) Kanyon araçlarıyla ortaktır, gövdelerin hepsi bu dünyaya özgüdür."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
LIME, SILVER, VIOLET, AZURE, WHITE, GOLD, YELLOW = "#74B816", "#DCE3EA", "#6A2BD9", "#1AA3EC", "#F2F5FA", "#E0A52E", "#FFC928"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, RUBBER = "#24262D", "#3B404B", "#1E2638", "#AEB6C4", "#FF2418", "#FFF3C4", "#2B2D33"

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

def tyre_flat(c, x, y, z, r, w=230, rim=METAL, k=12):
    """Kasada yatan yedek teker."""
    t = c.parts.get("spare") or c.part("spare", "yedek lastik", RUBBER); q = c.parts.get("spare_rim") or c.part("spare_rim", "yedek jant", rim)
    cone(t, "spare_low", r-40, z, r, z+40, k, x, y, "Yatan yedek lastik"); cone(t, "spare_mid", r, z+40, r, z+w-40, k, x, y); cone(t, "spare_top", r, z+w-40, r-40, z+w, k, x, y)
    q.pz("spare_dish", ngon(r*.6, 10, x, y), z+w-6, z+w+12, note="Çelik jant tabanı"); t.pz("spare_centre", ngon(r*.3, 8, x, y), z+w+4, z+w+22, note="Göbek boşluğu"); q.box("spare_strap", x-r-6, x+r+6, y-32, y+32, z+w-4, z+w+34, note="Bağlama kayışı")

def crusher():
    c = Car("crusher", "Ağır arazi kamyoneti"); p = c.part("paint", "boyalı gövde", LIME); D = 860; R = 480
    c.body(p, [(-2000,520),(-2070,620),(-2070,1080),(-2010,1130),(-470,1130),(-470,1010),(2000,1010),(2060,950),(2060,620),(1980,520)],
        [(-760,-2090),(760,-2090),(D,-1960),(D,2000),(820,2070),(-820,2070),(-D,2000),(-D,-1960)],
        [(-790,500),(790,500),(D+10,600),(D+10,1060),(810,1140),(-810,1140),(-D-10,1060),(-D-10,600)], "Kabini önde ağır gövde")
    boxflare(c, p, R, 660, 750, 1055, (0, 10), 24, floor=440, gap=52)
    c.cabin(p, (800,-2050,-500), 1100, (715,-1800,-580), 2010, "Öne alınmış dik kabin")
    hollow(p, (715,-1900,-620), 1040, (640,-1700,-680), 1950, [[(-1800,1270),(-730,1270),(-730,1820),(-1650,1820)]], [(-600,1400),(600,1400),(570,1820),(-570,1820)], 0, -900)
    windscreen(c, [(-715,1260),(715,1260),(655,1925),(-655,1925)], -1300)
    k = c.part("carbon", "karbon ve koyu parçalar", BLACK)
    skid(k, -2110, 440, 620, "Eğik ön taban koruması"); k.pz("splitter", [(-740,-2210),(740,-2210),(960,-2040),(960,-1900),(-960,-1900),(-960,-2040)], 520, 580, note="Kalkık ön tampon")
    Y(k, "grille", [(-760,660),(-760,1020),(760,1020),(760,660)], -2098, -2000, note="Boydan boya koyu ön ızgara"); k.box("rock_slider", 790, 955, -720, 720, 440, 530, True, "Kaya kızağı")
    k.box("lower_side", 780, D+16, -720, 720, 530, 690, True, "Koyu alt gövde"); k.box("roof_skin", -640, 640, -1770, -600, 1996, 2030, note="Koyu tavan levhası")
    X(k, "roof_visor", [(-1850,2010),(-1980,1950),(-1990,1985),(-1840,2065),(-560,2110),(-560,2030)], -715, 715, note="Kül siperi ve tavan deflektörü")
    k.box("bed_floor", -760, 760, -400, 2000, 1000, 1050, note="Açık kasa tabanı")
    Y(k, "rear_panel", [(-790,560),(-800,840),(800,840),(790,560)], 2050, 2120, note="Koyu çelik arka tampon"); diffuser(k, 520, 1760, 2170, 460, 570, (0, 300), "Arka taban koruması ve difüzör")
    w = c.part("bed", "kasa yan panelleri", LIME); X(w, "bed_side", [(-380,1040),(-380,1330),(-200,1400),(1980,1400),(2070,1330),(2070,1040)], 770, 848, True, "Yüksek kasa paneli")
    Y(w, "tailgate", [(-790,1000),(-800,1330),(800,1330),(790,1000)], 2004, 2066, note="Arka kapak")
    b = c.part("livery", "siyah livre", CARBON); X(b, "door_slash", [(-690,700),(-330,700),(180,1060),(-180,1060)], D-4, D+20, True, "Keskin eğik blok"); X(b, "bed_slash", [(560,1080),(840,1080),(1160,1370),(880,1370)], 838, 866, True, "Kasa bloğu"); X(b, "bed_slash", [(980,1080),(1090,1080),(1410,1370),(1300,1370)], 838, 866, True)
    n0 = c.part("plate", "beyaz numara alanı", WHITE); X(n0, "door_plate", [(250,720),(700,720),(700,1060),(250,1060)], D-4, D+22, True, "Numara plakası"); n0.box("tail_plate", -300, 300, 2060, 2090, 1050, 1300, note="Arka numara alanı"); n0.box("roof_plate", -330, 330, -1330, -830, 2040, 2112, note="Tavan numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "36", 250, D+26, 475, 890); rear_no(n, "36", 190, 2090, 0, 1175); roof_no(n, "36", 330, 2112, -1080)
    m = c.part("metal", "çelik donanım", METAL); m.box("axle", -700, 700, 1240, 1360, 420, 540, note="Arka aks"); m.box("axle_case", -170, 170, 1150, 1480, 330, 620, note="Diferansiyel")
    springs(c, YELLOW, (600, 1560, 500), (560, 1640, 960), 74, k=2)
    tyre_flat(c, 0, 480, 1050, 440, 240); tyre_flat(c, 0, 1420, 1050, 440, 240)
    g = c.part("cage", "takla kafesi", CARBON); hoop(g, "bed_hoop", [(-740,1050),(-700,2000),(700,2000),(740,1050)], [(-680,1050),(-645,1945),(645,1945),(680,1050)], -330, -270, "Kasa önü takla kemeri", closed=False)
    X(g, "bed_stay", [(-290,2000),(-290,1930),(1780,1395),(1880,1395)], 640, 696, True, "Kasaya inen takla borusu"); Y(g, "stay_tie", box2(-650, 650, 1700, 1752), 700, 756, note="Bağ borusu")
    e = c.part("pipes", "egzoz", METAL); e.box("stack", -760, -620, -480, -340, 1040, 1800, note="Kabin arkasında dik egzoz"); e.px("stack_top", ccw([(-480,1800),(-340,1800),(-240,2000),(-380,2000)]), -760, -620)
    h = c.part("shield", "altın ısı folyosu", GOLD); h.box("stack_shield", -790, -590, -335, -312, 1150, 1720, note="Egzoz ısı kalkanı")
    mirror(c, BLACK, 760, 860, 1030, -1900, -1790, 1420, 1720); driver(c, 330, -1180, 1470, "#2B3040", WHITE, LIME, 160)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 700, 830, 2050, 2110, 870, 990, True, "Köşe stop"); rain(c, -110, 110, 2110, 2145, 650, 720)
    aerial(c, 600, -640, 2090, 430, 9, 1.4); tow(c, -330, 2118, 690, (520, 585, -2210, -2060, 570, 700)); flaps(c, BLACK, 250, 760, 1860, -760)
    k.box("light_case", -640, 640, -2150, -2060, 1040, 1160, note="Boydan far kasası"); l = c.part("lamps", "farlar", LAMP); l.box("light_bar", -600, 600, -2166, -2140, 1062, 1138, note="Tek parça uzun far")
    a = c.part("edges", "sarı uyarı kenarları", YELLOW); a.box("splitter_edge", -720, 720, -2226, -2202, 530, 570, note="Tampon kenarı"); slash(a, "sponsor", D+20, -420, -200, 590, 650, .4, note="Sponsor bloğu")
    wheels(c, R, 330, 275, 6, SILVER); return c

def heatshield():
    c = Car("heatshield", "Isı kalkanlı pikap"); p = c.part("paint", "boyalı gövde", SILVER); D = 850; R = 465
    c.body(p, [(-1960,400),(-2090,520),(-2080,790),(-1950,900),(-900,1040),(700,1070),(2040,1070),(2090,1010),(2090,560),(1960,400)],
        [(-640,-2110),(640,-2110),(810,-1930),(D,-1000),(D,1900),(810,2100),(-810,2100),(-D,1900),(-D,-1000),(-810,-1930)],
        [(-780,390),(780,390),(D+10,500),(D+10,930),(740,1085),(-740,1085),(-D-10,930),(-D-10,500)], "Uzun kaputlu pikap gövdesi")
    boxflare(c, p, R, 640, 750, 1045, (5, 35), 28, floor=390, gap=54)
    c.cabin(p, (735,-800,780), 1000, (595,-310,470), 1590, "Kısa, basık kabin")
    hollow(p, (640,-610,620), 940, (535,-250,400), 1535, [[(-610,1100),(580,1100),(430,1510),(-250,1510)]], None, 0, 0)
    windscreen(c, [(-655,1070),(655,1070),(548,1540),(-548,1540)], 0)
    k = c.part("carbon", "karbon ve koyu parçalar", BLACK)
    skid(k, -2140, 340, 560); k.pz("splitter", [(-660,-2220),(660,-2220),(940,-2000),(940,-1850),(-940,-1850),(-940,-2000)], 420, 465, note="Kalkık ön splitter"); Y(k, "grille", [(-560,560),(-520,770),(520,770),(560,560)], -2125, -2000, note="Ön hava girişi")
    k.box("rock_slider", 790, 965, -740, 740, 360, 440, True, "Kaya kızağı"); lower(k, D, [(1960,390),(2110,540),(2110,700),(2050,700),(1930,470)], 760, z1=570, sill=430); k.box("roof_skin", -560, 560, -270, 440, 1578, 1606, note="Koyu tavan")
    X(k, "tower", [(790,1050),(1010,1480),(1240,1560),(1960,1420),(2130,1360),(2130,1060)], -640, 640, note="Arka radyatör kulesi"); diffuser(k, 600, 1780, 2200, 390, 530, (0, 240, 480))
    f = c.part("foil", "altın ısı folyosu", GOLD); X(f, "tower_foil", [(850,1080),(1040,1455),(1250,1530),(1940,1395),(2090,1340),(2090,1080)], 634, 664, True, "Kulenin yanında altın folyo"); f.box("hood_foil", -520, 520, -1700, -1000, 940, 1046, note="Kalkanın altındaki folyo"); f.box("door_foil", D-4, D+16, -560, 560, 600, 940, True, "Kapı kalkanı folyosu")
    s = c.part("shield", "çelik ısı kalkanları", SILVER)
    X(s, "hood_shield", [(-1840,962),(-1830,998),(-930,1110),(-920,1074)], -600, 600, note="Kaputtan ayrı duran ısı kalkanı"); X(s, "roof_shield", [(-330,1650),(-330,1684),(520,1716),(520,1682)], -600, 600, note="Tavan ısı kalkanı"); X(s, "tower_shield", [(1030,1540),(1240,1622),(1960,1482),(1950,1446),(1240,1586),(1050,1510)], -600, 600, note="Kule üst kalkanı")
    X(s, "door_shield", [(-640,640),(430,640),(600,900),(-470,900)], D+16, D+56, True, "Kapı ısı kalkanı")
    q = c.part("posts", "kalkan ayakları", CARBON); [q.box("shield_post", 470, 530, y, y+60, z, z+90, True, "Kalkan ayağı" if y < -200 else "") for y, z in ((-240, 1580), (360, 1600))]; [q.box("shield_bolt", D+50, D+68, y-26, y+26, z-26, z+26, True) for y, z in ((-480, 690), (440, 850))]
    names = []
    for i in range(4): z = 1130+i*58; v = "louver"; o = c.parts.get(v) or c.part(v, "arka panjur", "#7D8694"); X(o, "slat", [(2118,z),(2118,z+16),(2182,z-14),(2182,z-32)], -560, 560, note="Isıyı arkaya atan panjur" if i == 0 else "")
    g = c.part("glow", "kızgın soğutucu", "#FF5A1F"); g.box("core", -560, 560, 2110, 2138, 1090, 1335, note="Panjur arkasında kızgın soğutucu")
    d = c.part("livery", "siyah livre", CARBON); X(d, "hood_band", [(-1846,994),(-1846,1010),(-924,1126),(-920,1106)], -170, 170, note="Kaput şeridi"); X(d, "rear_slash", [(1960,640),(2020,640),(2060,1020),(1850,1020)], 790, 862, True, "Arka köşe bloğu"); slash(d, "side_slash", D+10, 640, 720, 600, 1000, .3, note="Yan çizgi")
    Y(d, "tail_panel", [(-700,720),(-700,1040),(700,1040),(700,720)], 2080, 2118, note="Koyu arka panel")
    w = c.part("plate", "sarı numara alanı", YELLOW); X(w, "door_plate", [(-350,665),(80,665),(80,880),(-350,880)], D+50, D+72, True, "Numara plakası"); w.box("tail_plate", -270, 270, 2110, 2146, 790, 1030, note="Arka numara alanı"); w.box("splitter_edge", -640, 640, -2236, -2212, 428, 458, note="Splitter kenarı"); X(w, "hood_block", [(-1700,1016),(-1700,1032),(-1500,1057),(-1500,1040)], 260, 560, note="Kaput sponsor bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "74", 180, D+74, -135, 772); rear_no(n, "74", 185, 2146, 0, 910); roof_no(n, "74", 400, 1702, 110)
    mirror(c, BLACK, 690, 800, 1000, -580, -470, 1080, 1200); cage(c, 640, 950, 530, 1530, 520, None, color=METAL); driver(c, 300, 40, 1150, "#E9EDF4", GOLD, BLACK, 150)
    t = c.part("stops", "stoplar", STOP); Y(t, "tail_lamp", [(720,760),(720,1040),(800,1040),(800,760)], 2080, 2140, True, "Dik ince stop"); t.box("third_stop", -260, 260, 2100, 2140, 1366, 1394, note="Kule üstü stop"); rain(c, -70, 70, 2110, 2150, 610, 690)
    outlet(c, 480, 730, 590, 690, 1960, 2180); tow(c, 330, 2115, 640, (440, 500, -2220, -2080, 465, 590)); flaps(c, BLACK, 230, 680, 1850)
    l = c.part("lamps", "farlar", LAMP); Y(l, "headlamp", [(590,700),(780,700),(780,790),(590,820)], -2075, -1900, True, "Kısa far"); l.box("nose_light", -480, 480, -2132, -2060, 800, 838, note="Burun far çubuğu")
    wheels(c, R, 315, 285, 8, CARBON); return c

def obsidian():
    c = Car("obsidian", "Obsidyen prototip"); p = c.part("paint", "boyalı gövde", VIOLET); D = 830; R = 450
    c.body(p, [(-2060,340),(-2160,430),(-2120,520),(-1500,740),(-820,830),(900,900),(1700,960),(2080,930),(2110,600),(1980,340)],
        [(-460,-2180),(460,-2180),(760,-1800),(780,-900),(700,-300),(D,700),(D,1900),(760,2120),(-760,2120),(-D,1900),(-D,700),(-700,-300),(-780,-900),(-760,-1800)],
        [(-740,330),(740,330),(D+10,430),(D+10,780),(640,970),(-640,970),(-D-10,780),(-D-10,430)], "Alçak kama gövde")
    X(p, "front_fender", [(-1900,560),(-1720,930),(-1450,1000),(-1150,990),(-820,800),(-700,560)], 640, 1020, True, "Keskin ön çamurluk"); X(p, "rear_fender", [(640,560),(820,900),(1120,1040),(1480,1050),(2060,900),(2090,560)], 660, 1035, True, "Keskin arka çamurluk")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, R, R+46), 1150, 470, "Teker boşluğu" if i == 0 else "")
    c.cabin(p, (560,-900,820), 800, (360,-250,330), 1330, "Dar damla kabin")
    hollow(p, (470,-700,620), 760, (300,-200,270), 1285, [[(-560,890),(250,890),(230,1260),(-210,1260)]], None, 0, 0)
    windscreen(c, [(-490,870),(490,870),(318,1290),(-318,1290)], -60)
    k = c.part("carbon", "karbon ve koyu parçalar", BLACK)
    skid(k, -2210, 260, 430); k.pz("splitter", [(-520,-2270),(520,-2270),(980,-1960),(980,-1840),(-980,-1840),(-980,-1960)], 330, 372, note="Geniş ön splitter"); k.box("skirt", 700, 985, -700, 690, 300, 372, True, "Yan taban ve kızak")
    X(k, "side_duct", [(-520,440),(-250,820),(640,860),(640,440)], 690, 790, True, "Koyu yan hava kanalı"); X(k, "nose_duct", [(-1960,585),(-1520,744),(-1240,782),(-1240,752),(-1520,700),(-1930,556)], -300, 300, note="Burun hava kanalı")
    X(k, "airbox", [(150,1300),(150,1470),(230,1490),(760,1330),(900,1100),(400,1100)], -120, 120, note="Tavan hava kutusu"); X(k, "lower_rear", [(1960,330),(2125,520),(2125,800),(2060,800),(1900,420)], -770, 770, note="Koyu arka alt panel")
    Y(k, "rear_grid", [(-740,540),(-740,860),(740,860),(740,540)], 2100, 2146, note="Boydan boya arka ızgara"); diffuser(k, 660, 1720, 2220, 310, 500, (0, 270, 540)); X(k, "wing_neck", [(1560,930),(1800,1420),(1960,1420),(1800,930)], 330, 370, True, "Kanat boynu")
    X(k, "wing", [(1760,1400),(1780,1448),(2160,1500),(2175,1464)], -960, 960, note="Boydan boya arka kanat")
    for i in range(3): X(k, "deck_louver", [(980+i*230,905+i*14),(990+i*230,960+i*14),(1170+i*230,934+i*14),(1160+i*230,905+i*14)], -520, 520, note="Arka güverte panjuru" if i == 0 else "")
    v = c.part("fin", "sırt yüzgeci", VIOLET); X(v, "fin", [(620,1330),(760,1400),(1980,1330),(2090,1200),(2060,920),(700,900)], -24, 24, note="Sırt yüzgeci")
    fl = c.part("flap", "kanat flabı", WHITE); X(fl, "flap", [(2150,1490),(2152,1524),(2300,1596),(2314,1566)], -956, 956, note="Ayarlı flap"); c.move("wing_flap", ["flap"], "swing", (0, 2154, 1506), (1, 0, 0), 8, .5)
    e = c.part("wing_ends", "kanat uçları", VIOLET); endplates(e, [(1720,1240),(1720,1500),(2320,1650),(2320,1240)], 960, 26)
    w = c.part("livery", "beyaz livre", WHITE); X(w, "fender_cut", [(-1690,936),(-1450,1000),(-1450,1016),(-1160,1006),(-1080,950),(-1130,950),(-1450,980)], 760, 1024, True, "Ön çamurluk çizgisi"); X(w, "rear_cut", [(1120,1030),(1120,1056),(1480,1066),(1960,942),(1960,910),(1480,1036)], 780, 1030, True, "Arka çamurluk çizgisi")
    X(w, "fin_block", [(1420,1010),(1420,1290),(1900,1262),(1900,1010)], -34, 34, note="Yüzgeç numara alanı"); w.box("tail_plate", -240, 240, 2140, 2170, 620, 830, note="Arka numara alanı"); X(w, "door_plate", [(-240,560),(200,560),(200,820),(-180,800)], 784, 806, True, "Numara plakası"); w.box("splitter_edge", -500, 500, -2286, -2262, 337, 366, note="Splitter kenarı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "9", 190, 810, 0, 688); rear_no(n, "9", 165, 2170, 0, 725)
    for i, z in enumerate(digits("9", 210)): n.px("fin_number", ccw([(1660+a, 1148+b) for a, b in z]), 26, 46, note="Yüzgeç numarası" if i == 0 else ""); n.px("fin_number", ccw([(1660-a, 1148+b) for a, b in z]), -46, -26)
    m = c.part("metal", "çelik donanım", METAL); m.box("half_shaft", 180, 720, 1262, 1338, 420, 490, True, "Aks mili"); springs(c, LIME, (620, -1300, 470), (560, -1240, 760), 60, "Ön amortisör", 2)
    o = c.part("accent", "yeşil bloklar", LIME); X(o, "duct_slash", [(300,470),(380,470),(560,820),(480,820)], 784, 804, True, "Yeşil çizgi"); X(o, "nose_slash", [(-1500,742),(-1500,760),(-830,850),(-830,832)], 380, 470, True, "Burun çizgisi")
    mirror(c, BLACK, 480, 640, 810, -640, -550, 960, 1070); cage(c, 450, 800, 305, 1280, 300, None, color=METAL); driver(c, 0, -20, 960, "#E9EDF4", VIOLET, WHITE, 135)
    s = c.part("stops", "stoplar", STOP); Y(s, "tail_bar", [(-740,872),(-740,912),(740,912),(740,872)], 2080, 2152, note="Boydan boya stop"); rain(c, -50, 50, 2205, 2240, 420, 480)
    outlet(c, 440, 680, 610, 690, 2020, 2190); tow(c, -340, 2146, 590, (300, 360, -2280, -2120, 372, 470), LIME); flaps(c, BLACK, 220, 620, 1880, -770)
    l = c.part("lamps", "farlar", LAMP); X(l, "headlamp", [(-1912,600),(-1800,800),(-1760,800),(-1870,600)], 760, 1000, True, "Çamurluk içinde eğik far"); l.box("nose_light", -240, 240, -2150, -2060, 520, 566, note="Burun far çubuğu")
    wheels(c, R, 310, 290, 5, WHITE); return c

def ashrally():
    c = Car("ashrally", "Kül rallisi"); p = c.part("paint", "boyalı gövde", AZURE); D = 845; R = 455
    c.body(p, [(-1970,350),(-2090,460),(-2080,800),(-1950,890),(-900,1000),(1300,1040),(2050,1060),(2110,990),(2090,560),(1960,350)],
        [(-660,-2110),(660,-2110),(810,-1950),(D,-1000),(D,1900),(810,2110),(-810,2110),(-D,1900),(-D,-1000),(-810,-1950)],
        [(-780,340),(780,340),(D+10,450),(D+10,900),(735,1075),(-735,1075),(-D-10,900),(-D-10,450)], "Üç kutu ralli gövdesi")
    boxflare(c, p, R, 630, 745, 1035, (10, 30), 28, floor=360, gap=50)
    c.cabin(p, (735,-860,1300), 980, (590,-330,790), 1550, "Kısa bagajlı sedan kabini")
    hollow(p, (640,-670,1130), 920, (535,-270,730), 1495, [[(-660,1070),(140,1070),(140,1470),(-270,1470)], [(240,1070),(1000,1070),(730,1470),(240,1470)]], [(-590,1110),(590,1110),(500,1460),(-500,1460)], 1700, 760)
    windscreen(c, [(-655,1045),(655,1045),(545,1500),(-545,1500)], 0)
    k = c.part("carbon", "karbon ve koyu parçalar", BLACK)
    skid(k, -2140, 295, 580); k.pz("splitter", [(-690,-2220),(690,-2220),(935,-2000),(935,-1790),(-935,-1790),(-935,-2000)], 345, 387, note="Ön splitter"); Y(k, "grille", [(-600,470),(-560,700),(560,700),(600,470)], -2115, -2000, note="Tek parça ön ızgara")
    k.box("skirt", 790, 980, -745, 745, 310, 380, True, "Yan etek kızağı"); lower(k, D, [(1950,340),(2110,480),(2110,600),(2050,600),(1930,410)], 750, z1=540, sill=345); X(k, "hood_vent", [(-1600,930),(-1180,974),(-1180,1002),(-1600,958)], -330, 330, note="Kaput hava çıkışı")
    k.box("roof_skin", -540, 540, -290, 760, 1538, 1566, note="Koyu tavan"); X(k, "roof_scoop", [(-230,1550),(-230,1690),(-130,1706),(420,1560)], -170, 170, note="Kül filtreli tavan hava girişi")
    Y(k, "rear_panel", [(-790,590),(-800,840),(800,840),(790,590)], 2085, 2136, note="Koyu arka panel"); diffuser(k, 640, 1760, 2210, 330, 480, (0, 260, 520)); X(k, "wing_leg", [(1560,1040),(1760,1500),(1920,1500),(1740,1040)], 430, 472, True, "Uzun kanat ayağı")
    X(k, "wing_low", [(1500,1230),(1515,1268),(1840,1300),(1850,1270)], -470, 470, note="Alt kanat"); [k.box("fender_louver", 790, 970, y-44, y+44, 880, 1052, True, "Çamurluk ızgarası" if y < -1300 else "") for y in (-1400, -1230)]
    w2 = c.part("wing", "arka kanat", AZURE); X(w2, "wing_main", [(1680,1480),(1700,1536),(2170,1610),(2185,1568)], -900, 900, note="Dev arka kanat")
    w = c.part("livery", "beyaz livre", WHITE); endplates(w, [(1580,1270),(1640,1580),(2280,1700),(2280,1400),(2120,1270)], 900, 28); X(w, "gurney", [(2170,1600),(2170,1650),(2215,1656),(2215,1566)], -900, 900, note="Kanat dudağı")
    X(w, "side_wedge", [(-790,560),(-100,560),(560,1010),(200,1010),(-420,680),(-790,680)], D-4, D+19, True, "Yükselen beyaz kama"); ribbon(w, "hood_stripe", [(-1950,891),(-1640,924)], -560, 560, note="Burun bandı"); X(w, "hood_diag", [(-1140,975),(-1140,1000),(-900,1025),(-900,1000)], -560, 560, note="Kaput bandı")
    w.box("tail_plate", -280, 280, 2100, 2146, 815, 1040, note="Arka numara alanı"); X(w, "door_plate", [(150,570),(640,570),(640,860),(300,860),(150,755)], D-4, D+22, True, "Numara plakası"); w.box("roof_plate", -330, 330, 440, 750, 1560, 1600, note="Tavan numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "21", 220, D+26, 430, 712); rear_no(n, "21", 175, 2146, 0, 928); roof_no(n, "21", 240, 1600, 595)
    for i, v in enumerate(digits("21", 190)): n.px("end_number", ccw([(1980+a, 1480+b) for a, b in v]), 920, 942, note="Uç levha numarası" if i == 0 else ""); n.px("end_number", ccw([(1980-a, 1480+b) for a, b in v]), -942, -920)
    o = c.part("accent", "sarı bloklar", YELLOW); slash(o, "sponsor", D+10, -700, -420, 800, 870, .3, note="Sponsor bloğu"); slash(o, "sponsor", D+10, -640, -480, 910, 950, .3); o.box("splitter_edge", -670, 670, -2236, -2212, 352, 382, note="Splitter kenarı"); o.box("trunk_block", 130, 560, 1940, 2060, 1046, 1074, note="Bagaj bloğu")
    mirror(c, BLACK, 690, 800, 1000, -610, -500, 1070, 1190); cage(c, 645, 930, 530, 1492, 560, (1180, 980), color=WHITE); driver(c, 300, 30, 1130, "#2B3040", AZURE, YELLOW, 152)
    s = c.part("stops", "stoplar", STOP); Y(s, "tail_lamp", [(470,960),(470,1030),(800,1030),(800,700),(720,700),(720,960)], 2085, 2150, True, "Köşeyi dönen stop"); s.box("third_stop", -300, 300, 2160, 2196, 1540, 1566, note="Kanat altı stop"); rain(c, -65, 65, 2130, 2180, 630, 730)
    aerial(c, -400, 620, 1560, 480, 9, 2); outlet(c, 480, 740, 600, 695, 2030, 2220); tow(c, -330, 2140, 670, (-560, -500, -2220, -2080, 387, 500)); flaps(c, YELLOW, 210, 640)
    k.box("pod_case", -500, 500, -2170, -2060, 760, 930, note="Dörtlü far kasası"); l = c.part("lamps", "farlar", LAMP); [l.box("pod_lens", -480+i*245, -255+i*245, -2186, -2160, 780, 910, note="Bitişik uzak far" if i == 0 else "") for i in range(4)]; Y(l, "headlamp", [(620,720),(800,720),(790,830),(620,820)], -2090, -1920, True, "Köşe farı")
    wheels(c, R, 315, 292, 7, WHITE); return c

ALL = [crusher, heatshield, obsidian, ashrally]
