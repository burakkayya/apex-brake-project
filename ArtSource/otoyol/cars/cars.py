"""Otoyol araçları: gün batımında çok şeritli yolda yarışan beş hızlı yol aracı. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Siluetler: ortadan motorlu süper coupe, çift katlı kanatlı turbo sedan, sırt yüzgeçli uzun GT, alçak station, dışarı açık çamurluklu geniş hatch.
Yarış donanımı işlevleri (kafes, sürücü, numara, difüzör, egzoz) yarış pisti araçlarındaki ortak yardımcılardır; gövdelerin hepsi bu dünyaya özgüdür."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
AZURE, FLAME, WINE, TEAL, LIME = "#0E74FF", "#F2681C", "#9C1230", "#0A8F80", "#A8D016"
WHITE, YELLOW, RED = "#F4F6FA", "#FFC928", "#E23C2E"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, GOLD = "#23262E", "#3B4252", "#1E2A40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#C99A3C"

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

def supercoupe():
    c = Car("supercoupe", "Süper coupe"); p = c.part("paint", "boyalı gövde", AZURE); D = 840; R = 445
    nose = [(-2150,430),(-1900,600),(-1250,755),(-960,795)]
    c.body(p, [(-2060,220),(-2170,290)]+nose+[(600,950),(1900,990),(2070,950),(2090,560),(1960,240)],
        [(-560,-2200),(560,-2200),(800,-1960),(D,-1000),(D,1950),(780,2110),(-780,2110),(-D,1950),(-D,-1000),(-800,-1960)],
        [(-790,215),(790,215),(D+10,310),(D+10,800),(660,1000),(-660,1000),(-D-10,800),(-D-10,310)], "Kama burunlu, ortadan motorlu alçak gövde")
    fender(p, "front_fender", [(-1880,300),(-1900,580),(-1650,880),(-1450,962),(-1140,962),(-770,800),(-730,300)], -1300, 640, 1015, .93, note="Burundan yükselen ön çamurluk")
    fender(p, "rear_fender", [(690,300),(560,640),(900,960),(1160,1040),(1560,1040),(2060,985),(2085,600),(1960,300)], 1300, 700, 1025, .93, note="Hava girişli geniş arka çamurluk")
    wells(p, R)
    c.cabin(p, (670,-1010,1000), 775, (500,-330,470), 1190, "Öne alınmış alçak kabin")
    hollow(p, (590,-800,860), 730, (445,-280,425), 1145, [[(-740,880),(330,880),(330,1125),(-300,1125)]], [(-440,985),(440,985),(390,1135),(-390,1135)], 1300, 300)
    windscreen(c, [(-585,825),(585,825),(465,1155),(-465,1155)], 0)
    p.px("buttress", ccw([(420,1000),(420,1185),(700,1165),(1780,1030),(1780,960)]), 470, 580, True, "Kabinden kuyruğa inen yan kemer")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-560,-2300),(560,-2300),(950,-2010),(950,-1760),(-950,-1760),(-950,-2010)], 165, 208, note="Ön splitter"); k.box("skirt", 790, 985, -720, 640, 185, 240, True, "Yan etek")
    k.py("nose_intake", ccw([(180,285),(640,285),(700,420),(220,440)]), -2230, -2020, True, "İkiz burun girişi"); k.px("canard", ccw([(-2080,430),(-1850,560),(-1850,590),(-2080,465)]), 780, 940, True, "Ön kanatçık")
    k.px("side_intake", ccw([(545,420),(505,640),(700,850),(760,850),(760,420)]), 850, 965, True, "Yan motor girişi")
    for i, y in enumerate((900, 1080, 1260, 1440, 1620)): k.px("engine_louver", ccw([(y,960),(y,1040-i*4),(y+130,1012-i*4),(y+130,960)]), -455, 455, note="Motor kapağı ızgarası" if i == 0 else "")
    k.px("roof_scoop", ccw([(-60,1170),(-40,1290),(60,1300),(560,1210),(860,1080),(860,1000),(420,1000)]), -125, 125, note="Motoru besleyen tavan kepçesi")
    for y in (-1470, -1290, -1110): k.box("louver", 720, 930, y-48, y+48, 900, 978, True, "Çamurluk ızgarası" if y == -1470 else "")
    k.py("rear_panel", ccw([(-760,430),(-800,880),(800,880),(760,430)]), 2050, 2122, note="Açık koyu arka panel")
    lower(k, D, [(1940,228),(2060,330),(2125,480),(2060,480),(1920,330)], 760, y1=600)
    diffuser(k, 740, 1700, 2230, 205, 430, (0, 210, 420, 640), "Derin difüzör"); k.px("wing_pylon", ccw([(1700,960),(1840,1330),(1970,1330),(1960,960)]), 560, 596, True, "Kanat ayağı")
    k.px("wing", ccw([(1760,1310),(1790,1352),(2060,1385),(2065,1350)]), -930, 930, note="Ana kanat")
    f = c.part("flap", "hava freni flabı", WHITE); f.px("flap", ccw([(2070,1360),(2070,1394),(2250,1455),(2262,1424)]), -925, 925, note="Frende kalkan flap"); c.move("wing_flap", ["flap"], "swing", (0, 2070, 1377), (1, 0, 0), 9, .5)
    endplates(p, [(1700,1200),(1700,1400),(2290,1500),(2290,1200),(2180,1130)], 928)
    w = c.part("livery", "beyaz livre", WHITE)
    ribbon(w, "nose_stripe", nose, 90, 330, mir=True, note="Çift burun şeridi"); w.box("roof_stripe", 160, 400, -300, 440, 1176, 1202, True, "Tavan şeritleri")
    slash(w, "door_plate", D+8, -430, 60, 350, 730, .3, note="Numara plakası"); slash(w, "door_slash", D+8, 210, 290, 330, 780, .55, note="Eğik şerit")
    w.px("tail_blade", ccw([(1060,850),(1880,870),(1960,915),(1300,930)]), 985, 1040, True, "Arka çamurlukta keskin beyaz kama")
    y = c.part("accent", "sarı bloklar", YELLOW); y.box("splitter_edge", -540, 540, -2316, -2290, 170, 205, note="Splitter kenarı"); y.px("skirt_line", ccw([(-700,195),(620,195),(620,232),(-700,232)]), 975, 995, True, "Etek çizgisi"); y.box("end_sponsor", 950, 962, 1780, 2060, 1260, 1345, True, "Uç levha bloğu"); w.box("rear_plate", -230, 230, 2110, 2136, 600, 785, note="Arka numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "8", 300, D+16, -120, 540); rear_no(n, "8", 145, 2136, 0, 692)
    mirror(c, WHITE, 600, 760, 950, -720, -630, 890, 980)
    cage(c, 530, 800, 425, 1138, 372, (900, 960)); driver(c, 250, -40, 868, "#E9EDF4", WHITE, AZURE, 140)
    s = c.part("stops", "stoplar", STOP); s.py("light_bar", ccw([(-780,800),(-790,860),(790,860),(780,800)]), 2110, 2150, note="Boydan boya ışık çubuğu"); s.py("tail_hook", ccw([(640,800),(780,800),(740,600),(690,600)]), 2110, 2150, True, "Uçta inen stop")
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -50, 50, 2200, 2270, 455, 535, note="Orta yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2235, 495), (0, 1, 0), .2, 2)
    boxpipe(c, 400, 640, 455, 555, 2050, 2240, True); tow(c, -230, 2122, 530, (560, 620, -2280, -2130, 215, 340))
    l = c.part("lamps", "farlar", LAMP); l.px("headlamp", ccw([(-1855,640),(-1735,785),(-1690,750),(-1800,615)]), 700, 930, True, "İnce far")
    wheels(c, R, 320, 305, 5, SILVER); return c

def turbosedan():
    c = Car("turbosedan", "Turbo sedan"); p = c.part("paint", "boyalı gövde", FLAME); D = 830; R = 445
    hood = [(-2060,845),(-760,930)]
    c.body(p, [(-1990,240),(-2060,360),(-2150,770)]+hood+[(1300,985),(1990,1000),(2040,950),(2050,420),(1950,240)],
        [(-760,-2170),(760,-2170),(D,-1980),(D,1950),(790,2070),(-790,2070),(-D,1950),(-D,-1980)],
        [(-780,230),(780,230),(D+10,330),(D+10,860),(740,1010),(-740,1010),(-D-10,860),(-D-10,330)], "Öne eğik burunlu, köşeli üç hacimli gövde")
    fender(p, "front_fender", [(-1960,300),(-1990,640),(-1880,900),(-1760,985),(-840,985),(-700,900),(-690,300)], -1300, 640, 1025, .95, note="Kutu ön çamurluk")
    fender(p, "rear_fender", [(620,300),(620,860),(760,1020),(2010,1020),(2045,940),(2045,480),(1930,300)], 1300, 700, 1030, .95, note="Kuyruğa kadar giden kutu arka çamurluk")
    wells(p, R)
    c.cabin(p, (720,-760,1290), 915, (590,-230,860), 1450, "Dik, kısa sedan kabini")
    hollow(p, (630,-560,1150), 870, (530,-170,800), 1395, [[(-560,1000),(110,1000),(110,1380),(-210,1380)], [(200,1000),(770,1000),(770,1380),(200,1380)]], [(-590,1040),(590,1040),(510,1380),(-510,1380)], 1600, 650)
    windscreen(c, [(-640,975),(640,975),(545,1400),(-545,1400)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-820,-2260),(820,-2260),(960,-2100),(960,-1760),(-960,-1760),(-960,-2100)], 170, 215, note="Kare ön splitter"); k.box("skirt", 780, 990, -690, 620, 185, 250, True, "Yan etek")
    k.py("grille", ccw([(-700,600),(-720,760),(720,760),(700,600)]), -2170, -2000, note="Üst ızgara"); k.py("intercooler", ccw([(-620,280),(-640,500),(640,500),(620,280)]), -2110, -1990, note="Dev ara soğutucu ağzı")
    k.px("hood_vent", ccw([(-1560,868),(-1180,895),(-1180,935),(-1560,890)]), -360, 360, note="Turbo kaput çıkışı")
    for y in (900, 1700): k.box("fender_vent", 800, 960, y-70, y+70, 1000, 1034, True, "Çamurluk üstü çıkış" if y == 900 else "")
    k.box("wheel_exit", 850, 990, 1985, 2062, 540, 860, True, "Teker arkası hava çıkışı")
    k.py("rear_panel", ccw([(-740,640),(-750,930),(750,930),(740,640)]), 2020, 2078, note="Koyu stop paneli")
    lower(k, D, [(1935,228),(2075,430),(2075,540),(2020,540),(1920,310)], 780, y0=-690, y1=620); diffuser(k, 700, 1720, 2170, 210, 385, (120, 360, 600))
    k.px("wing_strut", ccw([(1640,980),(1700,1235),(1760,1470),(1880,1470),(1870,980)]), 500, 536, True, "Çift kat kanat ayağı")
    k.px("lower_wing", ccw([(1700,1200),(1730,1240),(2060,1290),(2070,1258)]), -850, 850, note="Alt kanat"); k.px("upper_wing", ccw([(1740,1450),(1770,1495),(2140,1575),(2152,1540)]), -870, 870, note="Üst kanat")
    endplates(p, [(1650,1120),(1650,1330),(1730,1560),(2200,1650),(2200,1180),(2080,1120)], 868, 30)
    w = c.part("livery", "beyaz livre", WHITE)
    w.px("lower_wedge", ccw([(-690,340),(610,340),(610,760),(-690,480)]), D-6, D+14, True, "Geriye yükselen beyaz kama"); ribbon(w, "hood_side", hood, 440, 640, mir=True, note="Kaput şeritleri"); ribbon(w, "deck_side", [(1340,986),(1980,1000)], 440, 640, mir=True, note="Bagaj şeritleri")
    w.pz("roof_plate", [(-420,-190),(420,-190),(420,820),(-420,820)], 1436, 1462, note="Tavan numara alanı"); w.box("gurney", -866, 866, 2120, 2160, 1560, 1615, note="Kanat dudağı")
    w.px("fender_flash", ccw([(1700,520),(1860,520),(1985,900),(1825,900)]), 985, 1046, True, "Çamurluk şeridi")
    y = c.part("accent", "sarı bloklar", YELLOW); y.box("splitter_edge", -800, 800, -2276, -2250, 175, 212, note="Splitter kenarı"); y.box("end_sponsor", 890, 904, 1770, 2110, 1240, 1330, True, "Uç levha bloğu"); slash(y, "sponsor", D+4, -640, -420, 700, 800, .3, note="Sponsor bloğu"); slash(y, "sponsor", D+4, -350, -230, 700, 800, .3)
    n = c.part("number", "yarış numarası", BLACK); roof_no(n, "16", 560, 1462, 330); side_no(n, "16", 250, D+12, 190, 540)
    mirror(c, YELLOW, 660, 790, 980, -520, -410, 990, 1090)
    cage(c, 640, 880, 525, 1390, 560, (1130, 930), color=WHITE); driver(c, 295, 20, 1075, "#2B3040", YELLOW, BLACK, 152)
    s = c.part("stops", "stoplar", STOP)
    s.py("block_lamp", ccw([(330,770),(330,840),(700,840),(700,690),(560,690),(560,770)]), 2070, 2112, True, "Köşeye inen blok stop")
    s.box("third_stop", -220, 220, 2068, 2092, 885, 915, note="Üçüncü stop")
    a = c.part("antenna", "telsiz anteni", CARBON); a.box("antenna", -505, -483, 700, 722, 1420, 1850, note="Telsiz anteni"); c.move("antenna", ["antenna"], "swing", (-494, 711, 1450), (1, 0, 0), 9, 1.8)
    boxpipe(c, 300, 620, 480, 600, 1990, 2180); coney(c.parts["pipes"], "side_exit", 58, 380, 62, 610, 985, 300, 6, "Yan egzoz çıkışı", True)
    tow(c, -560, 2078, 560, (-610, -540, -2250, -2120, 225, 370))
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(500,630),(690,630),(700,745),(500,745)]), -2182, -2100, True, "Kare far"); l.box("corner_light", 655, 735, -2120, -2000, 300, 480, True, "Köşede dikey ışık")
    wheels(c, R, 320, 300, 6, WHITE); return c

def longgt():
    c = Car("longgt", "Uzun GT"); p = c.part("paint", "boyalı gövde", WINE); D = 840; R = 450
    hood = [(-2120,625),(-1300,790),(-150,900)]
    c.body(p, [(-2080,240),(-2240,340),(-2270,480)]+hood+[(1500,960),(2130,955),(2260,985),(2290,930),(2260,560),(2060,250)],
        [(-420,-2300),(420,-2300),(740,-2080),(D,-1500),(D,1800),(700,2310),(-700,2310),(-D,1800),(-D,-1500),(-740,-2080)],
        [(-780,230),(780,230),(D+10,330),(D+10,760),(620,1000),(-620,1000),(-D-10,760),(-D-10,330)], "Upuzun burun ve toplanan kuyruk")
    fender(p, "front_fender", [(-1940,300),(-1960,560),(-1700,870),(-1480,972),(-1140,972),(-560,850),(-520,300)], -1300, 620, 1010, .92, note="Uzun ön çamurluk")
    fender(p, "rear_fender", [(560,300),(560,700),(980,985),(1200,1040),(1560,1040),(2160,880),(2180,520),(2040,300)], 1300, 660, 1020, .92, note="Kuyruğa akan arka çamurluk")
    wells(p, R)
    c.cabin(p, (650,-170,2020), 880, (450,420,860), 1290, "Geriye yaslanan damla kabin")
    hollow(p, (570,30,1700), 830, (400,460,820), 1245, [[(130,990),(620,990),(620,1235),(440,1235)], [(710,990),(1220,990),(860,1235),(710,1235)]], [(-440,1010),(440,1010),(370,1235),(-370,1235)], 2100, 760)
    windscreen(c, [(-575,935),(575,935),(420,1250),(-420,1250)], 560)
    k = c.part("carbon", "karbon parçalar", BLACK)
    for i in range(5): y = 960+i*165; z = 1290-(y-860)*.3535; k.px("rear_louver", ccw([(y,z+4),(y+20,z+34),(y+135,z-14),(y+115,z-44)]), -452, 452, note="Arka cam panjuru" if i == 0 else "")
    k.pz("splitter", [(-480,-2370),(480,-2370),(900,-2060),(930,-1780),(-930,-1780),(-900,-2060)], 170, 212, note="Ön splitter"); k.box("skirt", 790, 975, -530, 560, 190, 245, True, "Yan etek")
    k.py("grille", ccw([(-480,330),(-520,470),(520,470),(480,330)]), -2300, -2140, note="Alçak geniş ağız"); k.px("hood_vent", ccw([(-1180,802),(-820,836),(-820,868),(-1180,822)]), 150, 400, True, "Kaput çıkışı")
    for i in range(3): slash(k, "side_gill", D+4, -500+i*105, -445+i*105, 480, 760, .35, 14, "Ön teker arkası solungaç" if i == 0 else "")
    for y in (-1470, -1290, -1110): k.box("louver", 740, 920, y-46, y+46, 920, 988, True, "Çamurluk ızgarası" if y == -1470 else "")
    k.py("rear_panel", ccw([(-660,560),(-690,880),(690,880),(660,560)]), 2240, 2322, note="Kesik kuyruk paneli")
    lower(k, D, [(2020,232),(2180,330),(2290,520),(2230,520),(1990,330)], 680, y0=-520, y1=540); diffuser(k, 620, 1780, 2390, 205, 400, (150, 380, 580))
    k.px("ducktail", ccw([(1990,945),(2300,1115),(2370,1125),(2350,1085),(2240,940)]), -700, 700, note="Kalkık kuyruk kanadı")
    w = c.part("livery", "beyaz livre", WHITE)
    w.px("dorsal_fin", ccw([(560,1240),(800,1390),(1900,1330),(2230,1240),(2160,940),(1700,980)]), 235, 268, note="Sürücünün arkasındaki sırt yüzgeci")
    ribbon(w, "hood_stripe", hood, 440, 600, mir=True, note="Kaput kenar şeritleri"); w.pz("roof_stripe", [(-420,440),(-200,440),(-200,850),(-420,850)], 1276, 1302, note="Tavan şeridi")
    slash(w, "door_plate", D+4, -90, 440, 350, 730, .2, note="Numara plakası"); w.box("rear_plate", -240, 240, 2300, 2334, 590, 840, note="Arka numara alanı"); w.px("fender_flash", ccw([(1790,540),(1900,540),(2030,800),(1920,800)]), 950, 1036, True, "Arka çamurluk şeridi")
    y = c.part("accent", "altın bloklar", YELLOW); y.box("splitter_edge", -460, 460, -2386, -2360, 175, 209, note="Splitter kenarı"); ribbon(y, "nose_band", [(-2060,637),(-1860,677)], -380, 380, 14, note="Burun bandı"); y.px("tail_lip", ccw([(2330,1110),(2330,1150),(2385,1158),(2385,1118)]), -698, 698, note="Kuyruk dudağı"); y.px("fin_block", ccw([(1300,1170),(1700,1150),(1760,1260),(1360,1285)]), 226, 278, note="Yüzgeç bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "5", 300, D+12, 210, 540); rear_no(n, "5", 190, 2334, 0, 715)
    mirror(c, WHITE, 560, 740, 930, 40, 130, 1000, 1090)
    cage(c, 520, 900, 385, 1238, 690, (1200, 1010)); driver(c, 230, 400, 965, "#2B3040", WINE, YELLOW, 142)
    s = c.part("stops", "stoplar", STOP)
    for i, z in enumerate((610, 700, 790)): s.py("tail_slat", ccw([(300,z),(660+i*8,z),(668+i*8,z+48),(300,z+48)]), 2315, 2350, True, "Üç sıra yatay stop" if i == 0 else "")
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -45, 45, 2330, 2420, 420, 500, note="Orta yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2375, 460), (0, 1, 0), .2, 2)
    boxpipe(c, 350, 590, 430, 520, 2180, 2370, True); tow(c, 200, 2322, 480, (-60, 0, -2400, -2250, 215, 330))
    l = c.part("lamps", "farlar", LAMP); l.px("headlamp", ccw([(-1932,590),(-1745,815),(-1700,780),(-1880,560)]), 700, 900, True, "Gömme far"); l.box("fog_slit", 560, 700, -2215, -2050, 395, 430, True, "İnce sis ışığı")
    wheels(c, R, 310, 315, 8, GOLD); return c

def wagon():
    c = Car("wagon", "Hızlı station"); p = c.part("paint", "boyalı gövde", TEAL); D = 840; R = 440
    hood = [(-1960,800),(-830,940)]
    c.body(p, [(-1960,240),(-2070,340),(-2080,680)]+hood+[(1900,1010),(2060,1000),(2100,930),(2100,430),(1980,240)],
        [(-660,-2110),(660,-2110),(D,-1900),(D,1950),(800,2120),(-800,2120),(-D,1950),(-D,-1900)],
        [(-780,230),(780,230),(D+10,330),(D+10,850),(750,1020),(-750,1020),(-D-10,850),(-D-10,330)], "Alçak burun, uzun gövde")
    fender(p, "front_fender", [(-1910,300),(-1930,600),(-1690,900),(-1500,975),(-1110,975),(-760,860),(-720,300)], -1300, 640, 1015, .93, note="Ön çamurluk")
    fender(p, "rear_fender", [(660,300),(660,720),(930,980),(1120,1020),(1500,1020),(1980,930),(1990,480),(1900,300)], 1300, 700, 1025, .93, note="Arka çamurluk")
    wells(p, R)
    c.cabin(p, (740,-880,2060), 930, (610,-300,1800), 1440, "Arkaya kadar uzanan tavan")
    hollow(p, (640,-680,1960), 880, (550,-240,1740), 1388, [[(-680,1010),(150,1010),(150,1375),(-300,1375)], [(240,1010),(940,1010),(940,1375),(240,1375)], [(1030,1010),(1800,1010),(1680,1375),(1030,1375)]], [(-600,1060),(600,1060),(530,1375),(-530,1375)], 2300, 1500)
    windscreen(c, [(-660,985),(660,985),(560,1390),(-560,1390)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-680,-2210),(680,-2210),(950,-1990),(950,-1750),(-950,-1750),(-950,-1990)], 170, 215, note="Ön splitter"); k.box("skirt", 790, 980, -710, 650, 185, 245, True, "Yan etek")
    k.py("grille", ccw([(-560,300),(-700,520),(-560,700),(560,700),(700,520),(560,300)]), -2122, -2000, note="Altıgen geniş ızgara")
    k.px("hood_vent", ccw([(-1560,856),(-1200,900),(-1200,930),(-1560,876)]), 180, 470, True, "Kaput havalandırması")
    for y in (-1420, -1220): k.box("louver", 760, 930, y-60, y+60, 920, 990, True, "Çamurluk ızgarası" if y == -1420 else "")
    k.px("roof_wing", ccw([(1640,1450),(1660,1500),(2130,1580),(2145,1545)]), -720, 720, note="Uzun tavan kanadı"); k.px("wing_leg", ccw([(1600,1420),(1640,1480),(1840,1510),(1790,1420)]), 300, 334, True, "Kanat ayağı")
    k.px("roof_rail", ccw([(-180,1430),(-60,1530),(1450,1530),(1600,1430)]), 520, 556, True, "Tavan boyunca hava bıçağı")
    k.py("rear_panel", ccw([(-780,440),(-800,660),(800,660),(780,440)]), 2070, 2128, note="Koyu tampon bölümü")
    lower(k, D, [(1970,228),(2110,420),(2110,480),(2050,480),(1950,310)], 760, y0=-720, y1=660); diffuser(k, 700, 1740, 2200, 210, 385, (0, 220, 440, 650))
    q = c.part("cell", "yakıt hücresi ve iç destek", CARBON); q.box("cell", -430, 430, 1250, 1700, 860, 1080, note="Bagajdaki yakıt hücresi"); q.box("brace", -560, 560, 1130, 1180, 1250, 1300, note="Kule gergisi")
    endplates(p, [(1600,1440),(1620,1560),(2170,1650),(2200,1480),(2060,1400)], 718, 30)
    w = c.part("livery", "beyaz livre", WHITE)
    w.px("belt", ccw([(-720,740),(650,740),(650,850),(-720,850)]), D-6, D+14, True, "Boydan boya omuz şeridi"); slash(w, "door_plate", D+4, -430, 120, 350, 700, .25, note="Numara plakası"); ribbon(w, "hood_stripe", hood, -140, 140, note="Kaput şeridi"); w.box("grille_split", -140, 140, -2146, -2060, 290, 712, note="Izgarayı bölen beyaz şerit")
    w.box("roof_plate", -400, 400, 560, 1420, 1426, 1452, note="Tavan numara alanı"); w.box("hatch_plate", -300, 300, 2090, 2116, 720, 960, note="Bagaj numara alanı"); w.pz("roof_arrow", [(-420,-280),(420,-280),(420,60),(0,400),(-420,60)], 1426, 1450, note="Tavanda geriye dönük ok")
    y = c.part("accent", "sarı bloklar", YELLOW); y.box("splitter_edge", -660, 660, -2226, -2200, 175, 211, note="Splitter kenarı"); slash(y, "door_slash", D+4, 260, 330, 350, 700, .25, note="Eğik şerit"); slash(y, "door_slash", D+4, 390, 430, 350, 700, .25); y.box("end_sponsor", 742, 758, 1740, 2080, 1500, 1570, True, "Uç levha bloğu"); y.px("wing_lip", ccw([(2120,1562),(2120,1605),(2160,1612),(2160,1562)]), -716, 716, note="Kanat dudağı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "63", 270, D+12, -110, 525); roof_no(n, "63", 560, 1452, 990); rear_no(n, "63", 180, 2116, 0, 840)
    mirror(c, WHITE, 690, 800, 980, -640, -540, 1000, 1100)
    cage(c, 650, 900, 545, 1382, 640, (1750, 960), color=WHITE); driver(c, 300, 20, 1080, "#E9EDF4", TEAL, WHITE, 152)
    s = c.part("stops", "stoplar", STOP); s.loft("pillar_lamp", "xy(960)", box2(640,722,2020,2082), "xy(1420)", box2(556,616,1800,1862), True, "Tavana kadar çıkan dikey stop"); s.py("lamp_foot", ccw([(400,850),(400,905),(790,905),(790,700),(705,700),(705,850)]), 2088, 2136, True, "Stopun alt kolu")
    boxpipe(c, 470, 710, 450, 545, 2030, 2190, True); tow(c, -330, 2128, 560, (520, 580, -2200, -2070, 225, 360))
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(620,725),(910,725),(910,815),(640,800)]), -1960, -1720, True, "Çekik far"); l.box("day_light", 700, 790, -2020, -1900, 330, 560, True, "Dikey gündüz ışığı")
    wheels(c, R, 315, 300, 7, SILVER); return c

def widehatch():
    c = Car("widehatch", "Geniş hatch"); p = c.part("paint", "boyalı gövde", LIME); D = 800; R = 455
    hood = [(-1800,840),(-860,945)]
    c.body(p, [(-1840,250),(-1950,350),(-1950,740)]+hood+[(1250,1010),(1680,1000),(1770,930),(1780,560),(1700,470),(1500,420),(1500,250)],
        [(-600,-1980),(600,-1980),(D,-1760),(D,1650),(740,1790),(-740,1790),(-D,1650),(-D,-1760)],
        [(-760,240),(760,240),(D+10,340),(D+10,850),(720,1020),(-720,1020),(-D-10,850),(-D-10,340)], "Kısa, arkası kesik gövde")
    v = c.part("flares", "vidalı geniş çamurluk", CARBON)
    fender(v, "front_flare", [(-1870,300),(-1920,640),(-1700,930),(-1560,985),(-1040,985),(-820,820),(-700,300)], -1300, 700, 1050, .94, note="Vidalanan dev ön çamurluk")
    fender(v, "rear_flare", [(660,300),(740,800),(1010,1000),(1580,1000),(1850,790),(1830,640),(1300,640),(1300,300)], 1300, 700, 1060, .94, note="Arkası açık dev çamurluk: lastik görünür")
    wells(p, R, 40, 480); wells(v, R, 40, 480)
    c.cabin(p, (710,-860,1690), 925, (580,-320,820), 1500, "Arkaya eğimli kısa kabin")
    hollow(p, (610,-660,1540), 880, (520,-260,770), 1445, [[(-660,1010),(150,1010),(150,1430),(-310,1430)], [(240,1010),(1100,1010),(780,1430),(240,1430)]], [(-570,1060),(570,1060),(495,1425),(-495,1425)], 1900, 640)
    windscreen(c, [(-630,980),(630,980),(535,1450),(-535,1450)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-700,-2180),(700,-2180),(1040,-1960),(1040,-1720),(-1040,-1720),(-1040,-1960)], 165, 215, note="Taşan ön splitter"); k.box("skirt", 780, 1030, -680, 640, 180, 235, True, "Geniş yan etek")
    k.py("intake", ccw([(-600,310),(-680,660),(680,660),(600,310)]), -1998, -1880, note="Dev ön ağız")
    for z in (380, 530): k.px("canard", ccw([(-2010,z),(-1790,z+110),(-1790,z+140),(-2010,z+30)]), 740, 1000, True, "Çift ön kanatçık" if z == 380 else "")
    k.px("hood_vent", ccw([(-1500,866),(-1120,908),(-1120,945),(-1500,890)]), -380, 380, note="Kaput çıkışı"); k.py("rear_panel", ccw([(-690,560),(-710,830),(710,830),(690,560)]), 1740, 1806, note="Koyu arka panel")
    k.box("lower_side", 760, D+16, -690, 640, 228, 345, True, "Koyu alt gövde")
    diffuser(k, 640, 1480, 2110, 200, 420, (0, 200, 400, 600), "Uzun difüzör"); k.px("wing_tower", ccw([(1640,640),(1760,1660),(1890,1660),(1860,1100),(1800,640)]), 440, 480, True, "Şasiden çıkan kanat kulesi")
    k.px("wing", ccw([(1680,1640),(1715,1695),(2130,1750),(2140,1710)]), -1000, 1000, note="Dev arka kanat"); 
    f = c.part("flap", "kanat flabı", WHITE); f.px("flap", ccw([(2130,1735),(2130,1770),(2300,1850),(2314,1818)]), -995, 995, note="Ayarlı flap"); c.move("wing_flap", ["flap"], "swing", (0, 2130, 1750), (1, 0, 0), 8, .6)
    endplates(p, [(1610,1520),(1610,1760),(2340,1890),(2340,1560),(2200,1480)], 998, 30)
    t = c.part("tubes", "borulu arka tampon", RED); t.box("tube_low", -640, 640, 1930, 1990, 520, 580, note="Boru tampon"); t.box("tube_top", -560, 560, 1880, 1935, 680, 730); t.px("tube_arm", ccw([(1760,500),(1760,560),(1935,575),(1935,525)]), 520, 570, True, "Tampon kolu"); t.py("tube_post", ccw([(560,575),(620,575),(540,690),(480,690)]), 1885, 1930, True, "Tampon dikmesi"); t.px("tube_arm", ccw([(1770,684),(1770,726),(1890,726),(1890,684)]), 380, 425, True)
    w = c.part("livery", "beyaz livre", WHITE)
    slash(w, "door_plate", D+4, -480, 20, 360, 820, .15, note="Numara plakası"); w.box("roof_plate", -430, 430, -270, 780, 1486, 1512, note="Tavan numara alanı"); w.box("flare_edge", 1040, 1066, -1500, -1100, 890, 940, True, "Çamurluk çizgisi"); w.box("flare_edge", 1050, 1076, 1080, 1520, 900, 950, True); w.box("end_sponsor", 1024, 1038, 1760, 2220, 1650, 1740, True, "Uç levha bloğu")
    b2 = c.part("stripes", "siyah şeritler", BLACK); ribbon(b2, "hood_stripe", hood, 400, 560, 14, True, "Kaput şeritleri"); slash(b2, "door_slash", D+4, 180, 270, 360, 860, .45, note="Eğik kapı şeridi"); slash(b2, "door_slash", D+4, 340, 380, 360, 860, .45)
    y = c.part("accent", "kırmızı bloklar", RED); y.box("splitter_edge", -680, 680, -2196, -2170, 172, 212, note="Splitter kenarı"); y.box("skirt_edge", 1020, 1040, -640, 600, 188, 228, True, "Etek kenarı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "30", 280, D+12, -200, 590); roof_no(n, "30", 600, 1512, 255)
    mirror(c, RED, 660, 770, 960, -620, -510, 1000, 1110)
    cage(c, 620, 890, 515, 1440, 600, (1420, 960), color=RED); driver(c, 290, 10, 1100, "#2B3040", WHITE, RED, 155)
    s = c.part("stops", "stoplar", STOP); s.py("tail_lamp", ccw([(430,850),(430,930),(700,930),(760,870),(700,790),(600,790),(620,850)]), 1755, 1815, True, "Kanca stop"); s.box("wing_stop", -260, 260, 2310, 2330, 1800, 1830, note="Kanattaki üçüncü stop")
    boxpipe(c, -430, -130, 588, 672, 1780, 2010); tow(c, 300, 1806, 640, (-560, -490, -2170, -2040, 225, 370), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(460,690),(720,690),(740,800),(480,800)]), -1965, -1840, True, "Köşeli far")
    wheels(c, R, 340, 290, 5, WHITE); return c

ALL = [supercoupe, turbosedan, longgt, wagon, widehatch]
