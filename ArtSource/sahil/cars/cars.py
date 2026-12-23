"""Sahil araçları: kıyı yolunda yarışan beş tıknaz yarış aracı. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Barket (açık kokpit), fastback (kanat çerçeveli uzun kuyruk), targa (üstü açık, geniş kalçalı), kama (ortadan motorlu) ve kesik kuyruklu coupe.
Kamera arkadan bakar: arka panel, difüzör, kanat, stop ve egzoz en çok ayrıntıyı alır. Yarış donanımı işlevleri pist/cars/cars.py ile ortaktır."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
VERMILION, INDIGO, SEA, YELLOW, SILVER, ORANGE, WHITE, BLUE = "#E8401F", "#2B3AB8", "#0B8F78", "#FFC21A", "#B4BECB", "#FF6A13", "#F4F6FA", "#1F5FD0"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, RIM = "#23262E", "#363B46", "#1E2A40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2"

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

def lift(p, n, a, b, h, w0, w1=0, note="", mir=True):
    """Gövde yüzeyine oturan ince eğik levha; a, b = (y, z)."""
    p.px(n, ccw([a, b, (b[0], b[1]+h), (a[0], a[1]+h)]), w0, w1, mir, note)
def slats(p, n, y0, z0, y1, z1, k, w, d=130, t=22, note=""):
    """Eğik yüzey boyunca yatay lamalar."""
    for i in range(k):
        f = (i+.5)/k; y, z = y0+(y1-y0)*f, z0+(z1-z0)*f; p.px(n, ccw([(y-d*.55,z+10),(y+d*.45,z+10),(y+d*.45,z+10+t),(y-d*.55,z+10+t)]), -w(f), w(f), note=note if i == 0 else "")

def barchetta():
    c = Car("barchetta", "Açık kokpit barket"); p = c.part("paint", "boyalı gövde", VERMILION); D = 850; R = 440
    nose = [(-2090,520),(-1820,680),(-1000,830),(-440,885)]; tail = [(620,925),(1400,935),(1960,880)]
    c.body(p, [(-2040,240),(-2140,330),(-2130,500),(-1820,680),(-1000,830),(-440,885),(620,925),(1400,935),(1980,878),(2060,800),(2060,480),(1960,320),(1880,240)],
        [(-560,-2160),(560,-2160),(800,-1920),(D,-1000),(D,1900),(780,2085),(-780,2085),(-D,1900),(-D,-1000),(-800,-1920)],
        [(-790,230),(790,230),(D+10,330),(D+10,730),(680,950),(-680,950),(-D-10,730),(-D-10,330)], "Tavansız, alçak barket gövdesi")
    boxflare(c, p, R, 590, 740, 1015, (0, 45))
    c.cab = ((580,-330,450), 660, (580,-330,450), 1000); p.loft("cockpit", "xy(620)", box2(-20,590,-340,430), "xy(1000)", box2(-20,590,-340,430), note="Açık sürücü kokpiti", cut=True)
    u = lambda k: [(260+k*x, 900+k*z) for x, z in ((-200,-30),(200,-30),(130,270),(-130,270))]
    p.loft("headrest", "xz(-520)", u(1), "xz(-1880)", u(.3), note="Baş arkasından kuyruğa uzanan yüzgeç")
    g = c.part("screen", "alçak rüzgârlık", GLASS); g.px("deflector", ccw([(-430,880),(-400,880),(-215,1120),(-245,1120)]), -30, 600, note="Alçak rüzgârlık"); g.px("side_screen", ccw([(-420,880),(-235,1115),(250,985),(330,900)]), 590, 614, note="Yan rüzgârlık"); g.px("side_screen", ccw([(-420,880),(-235,1115),(250,985),(330,900)]), -44, -20)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-640,-2270),(640,-2270),(945,-1980),(945,-1730),(-945,-1730),(-945,-1980)], 172, 214, note="Ön splitter"); k.box("skirt", 790, 985, -740, 740, 188, 245, True, "Yan etek")
    k.pz("tonneau", [(-610,-300),(-60,-300),(-60,470),(-610,400)], 880, 938, note="Kapalı yolcu tarafı"); k.py("grille", [(-500,290),(500,290),(430,470),(-430,470)], -2160, -2040, note="Ön hava girişi")
    k.px("canard", ccw([(-2060,400),(-1820,540),(-1820,565),(-2060,430)]), 780, 935, True, "Ön kanatçık")
    for x in (300, 520): lift(k, "hood_vent", (-1450,757), (-1120,817), 24, x-80, x+80, "Kaput havalandırması" if x == 300 else "")
    for y in (-1460, -1290, -1120): k.box("louver", 770, 955, y-45, y+45, 900, 988, True, "Çamurluk ızgarası" if y == -1460 else "")
    k.py("rear_panel", [(-770,440),(-790,770),(-730,850),(730,850),(790,770),(770,440)], 2030, 2090, note="Koyu arka panel")
    for z in (545, 610): k.box("cooler_bar", 200, 560, 2080, 2112, z, z+30, True, "Yağ soğutucu ızgarası" if z == 545 else "")
    lower(k, D, [(1870,228),(1980,318),(2080,470),(2030,490),(1880,320)], 720); diffuser(k, 700, 1690, 2200, 212, 420, (0, 220, 440, 670), "Derin difüzör")
    k.px("wing_leg", ccw([(1720,890),(1880,1230),(2000,1230),(1930,880)]), 470, 506, True, "Kanat ayağı"); k.px("wing", ccw([(1760,1215),(1790,1255),(2130,1300),(2140,1268)]), -905, 905, note="Alçak arka kanat")
    f = c.part("flap", "kanat flabı", WHITE); f.px("flap", ccw([(2120,1300),(2125,1335),(2280,1420),(2292,1390)]), -900, 900, note="Ayarlı flap"); c.move("wing_flap", ["flap"], "swing", (0, 2125, 1315), (1, 0, 0), 7, .5)
    endplates(p, [(1700,1100),(1700,1300),(2310,1450),(2310,1150),(2180,1080)], 902)
    w = c.part("livery", "beyaz livre", WHITE)
    ribbon(w, "nose_band", nose, -420, -90, note="Sol taraftaki geniş beyaz bant"); ribbon(w, "tail_band", tail, -420, -90, note="Arka kapağa süren bant"); ribbon(w, "pin_stripe", nose, -20, 40, note="İnce şerit")
    slash(w, "door_plate", D+10, -430, 80, 330, 700, .3, note="Numara plakası"); slash(w, "door_slash", D+10, 260, 340, 330, 730, .7, note="Eğik şerit"); slash(w, "door_slash", D+10, 410, 450, 330, 730, .7); w.box("rear_plate", -165, 165, 2070, 2118, 640, 835, note="Arka numara plakası")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "8", 300, D+18, -120, 515); rear_no(n, "8", 160, 2118, 0, 738)
    y = c.part("accent", "sarı bloklar", YELLOW); slash(y, "sponsor", D+10, 520, 680, 350, 430, .3, note="Sponsor bloğu"); y.box("end_sponsor", 926, 940, 1810, 2130, 1160, 1240, True, "Uç levha bloğu"); y.box("splitter_edge", -620, 620, -2284, -2262, 176, 210, note="Splitter kenarı")
    m = c.part("cage", "takla kemeri", METAL); hoop(m, "main_hoop", [(20,890),(80,1420),(440,1420),(500,890)], [(72,890),(124,1368),(396,1368),(448,890)], 452, 506, "Sürücü arkası takla kemeri", closed=False)
    for x in (110, 372): m.px("rear_stay", ccw([(490,1340),(490,1400),(1010,960),(950,930)]), x, x+38, note="Kemer desteği" if x == 110 else "")
    driver(c, 260, 60, 1010, "#2B3040", WHITE, YELLOW, 150); mirror(c, WHITE, 640, 720, 890, -420, -330, 930, 1020)
    s = c.part("stops", "stoplar", STOP)
    for x in (610, 720): s.py("tail_blade", ccw([(x-32,610),(x+32,610),(x+52,805),(x-12,805)]), 2075, 2122, True, "Eğik stop bıçağı" if x == 610 else "")
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -150, 150, 2130, 2162, 432, 462, note="Difüzör üstünde ince yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2146, 447), (0, 1, 0), .2, 2)
    q = c.part("pipes", "egzoz", METAL); q.px("side_pipe", ccw([(-560,268),(700,268),(700,372),(-560,372)]), 930, 1012, True, "Yan egzoz kanalı"); d = c.part("bores", "egzoz içi", BLACK); d.box("exhaust_bore", 948, 1016, 640, 706, 288, 352, True, "Çıkış içi"); [d.box("heat_slot", 1004, 1018, yy, yy+130, 300, 340, True, "Isı kalkanı yarığı" if yy < -400 else "") for yy in (-460, -220, 20, 260)]
    tow(c, -330, 2112, 520, (430, 490, -2250, -2110, 235, 370))
    l = c.part("lamps", "farlar", LAMP); l.loft("headlamp", "xz(1860)", ccw([(500,560),(760,560),(790,630),(530,630)]), "xz(2090)", ccw([(430,440),(690,440),(720,510),(460,510)]), True, "Çekik far")
    wheels(c, R, 310, 300, 5, WHITE); return c

def fastback():
    c = Car("fastback", "Çerçeve kanatlı fastback"); p = c.part("paint", "boyalı gövde", INDIGO); D = 855; R = 445
    hood = [(-2000,745),(-700,925),(-420,950)]
    c.body(p, [(-2060,240),(-2160,330),(-2170,620),(-2000,745),(-700,925),(-300,960),(1500,1010),(2060,1035),(2130,980),(2110,480),(1980,240)],
        [(-660,-2190),(660,-2190),(830,-1960),(D,-1000),(D,1900),(820,2150),(-820,2150),(-D,1900),(-D,-1000),(-830,-1960)],
        [(-790,232),(790,232),(D+10,335),(D+10,820),(730,1040),(-730,1040),(-D-10,820),(-D-10,335)], "Uzun burunlu gövde")
    boxflare(c, p, R, 600, 750, 1020, (0, 50), 30)
    c.cabin(p, (700,-560,1980), 930, (520,30,560), 1395, "Kuyruğa kadar tek çizgide inen tavan")
    hollow(p, (620,-360,1500), 880, (460,80,500), 1345, [[(-350,1005),(380,1005),(380,1335),(20,1335)], [(470,1005),(1150,1005),(640,1335),(470,1335)]], [(-530,1080),(530,1080),(440,1330),(-440,1330)], 1900, 520)
    windscreen(c, [(-610,990),(610,990),(480,1350),(-480,1350)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    slats(k, "window_louver", 1500, 1085, 700, 1345, 5, lambda f: 610-130*f, 190, 24, "Arka cam lamaları"); k.px("louver_rail", ccw([(1640,1035),(640,1360),(640,1400),(1640,1078)]), 250, 282, True, "Lama taşıyıcısı")
    k.pz("splitter", [(-760,-2300),(760,-2300),(955,-2060),(955,-1750),(-955,-1750),(-955,-2060)], 175, 220, note="Ön splitter"); k.box("skirt", 795, 985, -740, 740, 188, 248, True, "Yan etek")
    k.py("grille", [(-600,520),(-560,660),(560,660),(600,520)], -2190, -2060, note="Üst ızgara"); k.py("intake", [(-660,280),(-590,440),(590,440),(660,280)], -2185, -2060, note="Alt hava girişi"); lift(k, "hood_vent", (-1480,805), (-1130,855), 26, 180, 520, "Kaput havalandırması")
    k.box("side_exit", D-10, D+18, -640, -500, 335, 690, True, "Çamurluk arkası çıkış")
    for y in (-1400, -1210): k.box("louver", 780, 960, y-55, y+55, 905, 1000, True, "Çamurluk ızgarası" if y == -1400 else "")
    k.py("rear_panel", [(-790,560),(-810,930),(810,930),(790,560)], 2090, 2155, note="Koyu arka panel"); lower(k, D, [(1960,232),(2126,480),(2126,575),(2070,575),(1950,300)], 780, sill=234); diffuser(k, 660, 1760, 2230, 222, 400, (120, 340, 600))
    k.px("wing", ccw([(1650,1560),(1680,1610),(2130,1660),(2140,1620)]), -800, 800, note="Çerçevenin içindeki kanat")
    q = c.part("wing_frame", "kanat çerçevesi", YELLOW); q.px("wing_fin", ccw([(1480,960),(1620,1640),(2170,1700),(2240,1480),(2120,960)]), 796, 832, True, "Çamurluktan yükselen dik kanat")
    f = c.part("flap", "kanat flabı", WHITE); f.px("flap", ccw([(2130,1655),(2130,1690),(2280,1770),(2292,1738)]), -790, 790, note="Ayarlı flap"); c.move("wing_flap", ["flap"], "swing", (0, 2132, 1672), (1, 0, 0), 7, .5)
    y = c.part("livery", "sarı livre", YELLOW)
    y.box("deck_band", -700, 700, 1890, 2010, 985, 1052, note="Arka kapakta boydan bant"); y.px("side_wedge", ccw([(-700,345),(740,345),(740,640)]), D-4, D+18, True, "Yanda kama şerit"); ribbon(y, "hood_stripe", hood, 545, 690, mir=True, note="Kaput kenar şeridi"); y.box("roof_stripe", 330, 430, 40, 550, 1380, 1408, True, "Tavan şeritleri"); y.box("splitter_edge", -740, 740, -2314, -2292, 180, 216, note="Splitter kenarı")
    w = c.part("plate", "beyaz livre", WHITE); slash(w, "door_plate", D+18, -380, 170, 420, 790, .25, note="Numara plakası"); w.box("rear_plate", -190, 190, 2135, 2176, 720, 905, note="Arka numara plakası"); w.box("fin_block", 830, 844, 1760, 2060, 1420, 1530, True, "Dik kanattaki sponsor bloğu"); slash(w, "hash", D+10, 440, 500, 660, 820, .6, note="Eğik çizgi"); slash(w, "hash", D+10, 560, 620, 660, 820, .6)
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "31", 285, D+26, -60, 605); rear_no(n, "31", 130, 2176, 0, 813)
    mirror(c, YELLOW, 650, 780, 960, -330, -230, 1020, 1120); cage(c, 600, 890, 455, 1342, 420, None); driver(c, 270, 90, 1050, "#E9EDF4", YELLOW, BLACK, 145)
    s = c.part("stops", "stoplar", STOP); s.py("tail_bar", ccw([(260,860),(770,860),(770,900),(260,900)]), 2140, 2182, True, "İnce üst stop"); s.py("tail_corner", ccw([(690,650),(770,650),(770,862),(730,862)]), 2140, 2182, True, "Köşe stopu")
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -34, 34, 2150, 2205, 500, 640, note="Dik yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2178, 570), (0, 1, 0), .2, 2)
    outlet(c, 450, 740, 452, 548, 2060, 2230); tow(c, -300, 2150, 610, (560, 620, -2290, -2160, 240, 380), ORANGE)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(610,540),(830,570),(830,650),(640,640)]), -2200, -1950, True, "Dar köşeli far"); l.py("lamp_slash", ccw([(610,470),(800,470),(800,500),(610,500)]), -2185, -1980, True, "Alt ışık çizgisi")
    wheels(c, R, 310, 300, 6, YELLOW); return c

def targa():
    c = Car("targa", "Targa kupa aracı"); p = c.part("paint", "boyalı gövde", SEA); D = 850; R = 440
    hood = [(-1900,640),(-800,820),(-560,865)]
    c.body(p, [(-1960,240),(-2050,330),(-2040,560),(-1900,640),(-800,820),(-380,905),(1000,945),(1700,900),(2030,760),(2070,480),(1950,250)],
        [(-600,-2060),(600,-2060),(790,-1880),(D,-1000),(D,1850),(760,2090),(-760,2090),(-D,1850),(-D,-1000),(-790,-1880)],
        [(-790,232),(790,232),(D+10,335),(D+10,740),(700,960),(-700,960),(-D-10,740),(-D-10,335)], "Kısa burunlu, geniş kalçalı gövde")
    p.px("front_pod", ccw([(-1990,400),(-1980,640),(-1760,850),(-1420,945),(-1080,930),(-640,840),(-560,400)]), 500, 846, True, "Kabarık ön çamurluk")
    boxflare(c, p, R, 595, 745, 1035, (0, 75), 30)
    c.cab = ((640,-560,400), 860, (540,-150,400), 1360); p.loft("cockpit", "xy(620)", rect(590,-440,330), "xy(1000)", rect(590,-440,330), note="Üstü açık kokpit", cut=True)
    g = c.part("screen", "camlar", GLASS); g.loft("windscreen", "xy(860)", rect(630,-590,-555), "xy(1330)", rect(535,-190,-155), note="Yatık ön cam")
    q = c.part("band", "targa bandı", WHITE); hoop(q, "targa_band", [(-740,890),(-590,1400),(590,1400),(740,890)], [(-630,890),(-505,1320),(505,1320),(630,890)], 330, 585, "Geniş takla bandı", closed=False); q.loft("screen_frame", "xy(1320)", rect(560,-205,-140), "xy(1375)", rect(550,-190,-125), note="Cam üst çerçevesi")
    q.loft("pillar", "xy(850)", box2(620,672,-610,-540), "xy(1330)", box2(525,577,-210,-140), True, "Ön direk")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-620,-2170),(620,-2170),(935,-1930),(935,-1730),(-935,-1730),(-935,-1930)], 175, 218, note="Ön splitter"); k.box("skirt", 790, 985, -740, 740, 188, 248, True, "Yan etek"); k.py("intake", [(-700,290),(-640,440),(640,440),(700,290)], -2075, -1950, note="Ön hava girişi"); lift(k, "hood_vent", (-1500,708), (-1160,763), 26, -330, 330, "Kaput radyatör çıkışı", False)
    k.px("side_scoop", ccw([(420,470),(560,760),(720,760),(720,470)]), 820, 880, True, "Arka teker önü hava girişi")
    k.px("rear_deck", ccw([(560,900),(560,1075),(720,1090),(1500,975),(1500,900)]), -520, 520, note="Bandın arkasında alçak motor kapağı"); k.px("tail_base", ccw([(1420,900),(1700,1130),(2090,1200),(2060,800)]), -560, 560, note="Motor kapağı ve kuyruk kaidesi"); slats(k, "engine_louver", 1440, 984, 760, 1086, 4, lambda f: 450, 120, 26, "Motor kapağı lamaları")
    k.py("rear_panel", [(-740,440),(-780,690),(-740,760),(740,760),(780,690),(740,440)], 2030, 2096, note="Koyu arka panel"); lower(k, D, [(1940,232),(2084,470),(2084,520),(2030,520),(1930,300)], 730, sill=234); diffuser(k, 640, 1740, 2190, 220, 380, (0, 230, 460, 610))
    p.px("whale_tail", ccw([(1690,1120),(1740,1185),(2240,1290),(2260,1220),(2060,1150)]), -800, 800, note="Geniş kuyruk kanadı")
    f = c.part("flap", "kuyruk dudağı", ORANGE); f.px("flap", ccw([(2200,1275),(2205,1310),(2330,1400),(2345,1365)]), -795, 795, note="Kalkan turuncu dudak"); c.move("wing_flap", ["flap"], "swing", (0, 2205, 1290), (1, 0, 0), 9, .5)
    endplates(p, [(1660,1060),(1700,1230),(2360,1430),(2360,1200),(2180,1080)], 796)
    w = c.part("livery", "beyaz livre", WHITE); ribbon(w, "hood_stripe", hood, -210, -50, note="Kaput şeritleri"); ribbon(w, "hood_stripe", hood, 50, 210); w.px("tail_stripe", ccw([(1740,1197),(2235,1301),(2235,1270),(1740,1165)]), 50, 210, True, "Kuyruk şeritleri")
    slash(w, "door_plate", D+10, -430, 90, 340, 720, .3, note="Numara plakası"); w.box("rear_plate", -175, 175, 2080, 2120, 570, 745, note="Arka numara plakası"); w.px("rocker", ccw([(-740,262),(720,262),(720,320),(-740,320)]), D-20, D+22, True, "Eşik şeridi")
    o = c.part("accent", "turuncu bloklar", ORANGE); slash(o, "door_slash", D+10, 190, 270, 340, 740, .55, note="Eğik turuncu şerit"); slash(o, "door_slash", D+10, 330, 365, 340, 740, .55); o.box("splitter_edge", -600, 600, -2184, -2162, 180, 214, note="Splitter kenarı"); o.box("end_sponsor", 818, 832, 1900, 2180, 1175, 1255, True, "Uç levha bloğu"); o.box("band_block", 610, 700, 400, 520, 1000, 1010)
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "62", 285, D+18, -110, 530); rear_no(n, "62", 125, 2120, 0, 658)
    mirror(c, ORANGE, 630, 770, 950, -500, -400, 980, 1080); driver(c, 270, 60, 1020, "#E9EDF4", ORANGE, WHITE, 150)
    m = c.part("cage", "kapı çubukları", METAL); m.px("door_bar", ccw([(-430,905),(-430,945),(340,1085),(340,1045)]), 560, 598, True, "Kapı çubuğu"); m.py("cross_brace", ccw([(-560,900),(-500,900),(520,1310),(460,1310)]), 345, 390, note="Bant içi çapraz")
    s = c.part("stops", "stoplar", STOP); s.py("tail_lamp", ccw([(300,690),(730,690),(752,740),(300,740)]), 2080, 2124, True, "İnce uzun stop"); s.py("tail_step", ccw([(620,600),(745,600),(752,640),(620,640)]), 2080, 2124, True, "Alt stop")
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -210, 210, 2075, 2112, 1085, 1120, note="Kuyruk altında yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2094, 1102), (0, 1, 0), .2, 2)
    outlet(c, 380, 640, 440, 530, 2040, 2200); tow(c, -290, 2094, 610, (500, 560, -2160, -2030, 240, 360), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.loft("headlamp", "xz(1790)", ccw([(560,690),(800,690),(800,770),(590,770)]), "xz(2010)", ccw([(540,560),(780,560),(780,640),(570,640)]), True, "Eğik köşeli far")
    wheels(c, R, 310, 300, 5, RIM); return c

def wedge():
    c = Car("wedge", "Ortadan motorlu kama"); p = c.part("paint", "boyalı gövde", YELLOW); D = 850; R = 440
    nose = [(-2120,405),(-1500,625),(-980,775)]
    c.body(p, [(-2090,230),(-2200,290),(-2190,380),(-1500,625),(-900,798),(300,880),(1400,945),(2040,965),(2110,910),(2110,520),(1980,232)],
        [(-700,-2210),(700,-2210),(850,-1960),(D,-1000),(D,1900),(820,2120),(-820,2120),(-D,1900),(-D,-1000),(-850,-1960)],
        [(-800,225),(800,225),(D+10,325),(D+10,760),(720,970),(-720,970),(-D-10,760),(-D-10,325)], "Bıçak burunlu kama gövde")
    boxflare(c, p, R, 590, 745, 1015, (-10, 30), 30)
    c.cabin(p, (660,-1000,760), 800, (450,-280,250), 1270, "Öne itilmiş alçak kabin")
    hollow(p, (580,-760,360), 760, (390,-220,190), 1215, [[(-690,890),(150,890),(150,1205),(-240,1205)]], None, 0, 0)
    windscreen(c, [(-570,850),(570,850),(420,1225),(-420,1225)], -260)
    p.px("buttress", ccw([(180,1262),(330,1262),(1650,975),(1650,900),(180,900)]), 420, 500, True, "Tavandan inen payanda")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.px("engine_bay", ccw([(240,860),(240,1150),(500,1130),(1560,960),(1560,900)]), -424, 424, note="Koyu motor kapağı"); slats(k, "engine_louver", 1480, 985, 560, 1130, 5, lambda f: 405, 130, 24, "Motor kapağı lamaları")
    k.px("roof_scoop", ccw([(-80,1262),(-60,1420),(260,1440),(900,1120),(900,1060),(200,1240)]), -140, 140, note="Tavan hava kepçesi"); k.box("roof_pad", -400, 400, -250, 230, 1262, 1280, note="Koyu tavan")
    k.pz("splitter", [(-760,-2330),(760,-2330),(960,-2090),(960,-1740),(-960,-1740),(-960,-2090)], 168, 212, note="Ön splitter"); k.box("skirt", 790, 985, -740, 740, 182, 242, True, "Yan etek"); lift(k, "nose_vent", (-1780,535), (-1420,652), 24, 130, 470, "Burun radyatör çıkışı")
    k.px("side_intake", ccw([(330,420),(520,790),(730,790),(730,420)]), 810, 876, True, "Büyük yan hava girişi")
    for y in (-1470, -1300, -1130): k.box("louver", 775, 955, y-45, y+45, 895, 978, True, "Çamurluk ızgarası" if y == -1470 else "")
    k.py("rear_panel", [(-790,560),(-810,900),(810,900),(790,560)], 2070, 2130, note="Açık koyu arka bölüm")
    for z in (600, 860): k.box("mesh_bar", -560, 560, 2120, 2146, z, z+22, note="Izgara çubuğu" if z == 600 else "")
    lower(k, D, [(1960,230),(2116,470),(2116,575),(2060,575),(1950,300)], 780, sill=232); diffuser(k, 740, 1700, 2270, 212, 440, (0, 200, 400, 600, 715), "Dev difüzör")
    k.px("wing", ccw([(1790,1500),(1820,1545),(2190,1590),(2200,1552)]), -925, 925, note="Ana kanat"); k.px("wing_pylon", ccw([(1700,950),(1900,1510),(2040,1530),(1960,950)]), -26, 26, note="Tek orta ayak")
    f = c.part("flap", "kanat flabı", BLUE); f.px("flap", ccw([(2190,1590),(2192,1626),(2350,1715),(2364,1682)]), -920, 920, note="Ayarlı flap"); c.move("wing_flap", ["flap"], "swing", (0, 2192, 1606), (1, 0, 0), 8, .5)
    k.px("tall_plate", ccw([(1760,1380),(1760,1600),(2380,1740),(2380,1330),(2230,560),(2060,560),(2060,1330)]), 922, 950, True, "Tampona inen uzun uç levha")
    u = c.part("livery", "mavi livre", BLUE)
    ribbon(u, "nose_wing", nose, 330, 640, mir=True, note="Burunda mavi bölümler"); u.px("side_wedge", ccw([(-720,345),(380,345),(520,640),(-100,560)]), D-4, D+19, True, "Yanda mavi kama"); u.px("buttress_edge", ccw([(330,1274),(1650,987),(1650,940),(330,1220)]), 416, 504, True, "Payanda kenarı"); u.box("deck_band", -720, 720, 1840, 1960, 940, 976, note="Arka kapak bandı")
    w = c.part("plate", "beyaz livre", WHITE); slash(w, "door_plate", D+19, -420, 60, 400, 750, .3, note="Numara plakası"); ribbon(w, "nose_line", nose, 285, 330, mir=True, note="Beyaz ince çizgi"); w.box("rear_plate", -170, 170, 2115, 2156, 655, 850, note="Arka numara plakası"); w.box("plate_block", 946, 960, 2110, 2340, 1400, 1560, True, "Uç levhada sponsor bloğu"); slash(w, "hash", D+19, 170, 220, 370, 470, .5, note="Eğik çizgi"); slash(w, "hash", D+19, 270, 320, 370, 470, .5)
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "4", 290, D+27, -130, 575); rear_no(n, "4", 155, 2156, 0, 752)
    mirror(c, BLUE, 600, 740, 910, -760, -660, 930, 1020); driver(c, 0, -90, 930, "#2B3040", WHITE, BLUE, 142)
    m = c.part("cage", "takla kafesi", METAL); hoop(m, "main_hoop", [(-540,800),(-405,1210),(405,1210),(540,800)], [(-490,800),(-362,1166),(362,1166),(490,800)], 130, 178, "Ana takla kemeri", closed=False)
    s = c.part("stops", "stoplar", STOP); s.py("tail_chevron", ccw([(390,640),(470,640),(770,850),(770,890),(690,890),(390,690)]), 2115, 2158, True, "Eğik ok stop")
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", -26, 26, 1965, 2022, 1100, 1400, note="Orta ayakta dik yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 1990, 1250), (0, 1, 0), .15, 2)
    outlet(c, 520, 770, 470, 560, 2080, 2235); tow(c, -300, 2146, 760, (-60, 0, -2370, -2230, 218, 330), ORANGE)
    l = c.part("lamps", "farlar", LAMP); l.loft("headlamp", "xz(1720)", ccw([(660,560),(830,560),(830,625),(660,625)]), "xz(2080)", ccw([(660,410),(830,410),(830,475),(660,475)]), True, "Bıçak far")
    wheels(c, R, 310, 300, 7, BLACK); return c

def kamm():
    c = Car("kamm", "Kesik kuyruklu coupe"); p = c.part("paint", "boyalı gövde", SILVER); D = 850; R = 440
    hood = [(-1950,795),(-800,925),(-640,938)]
    c.body(p, [(-2030,240),(-2110,330),(-2110,690),(-1960,795),(-800,925),(1880,985),(2050,970),(2075,470),(1960,240)],
        [(-680,-2130),(680,-2130),(820,-1960),(D,-1000),(D,1900),(810,2085),(-810,2085),(-D,1900),(-D,-1000),(-820,-1960)],
        [(-790,232),(790,232),(D+10,335),(D+10,820),(735,1000),(-735,1000),(-D-10,820),(-D-10,335)], "Kaslı, uzun tavanlı gövde")
    boxflare(c, p, R, 600, 750, 1015, (5, 20), 25)
    c.cabin(p, (720,-740,2020), 925, (570,-110,1850), 1420, "Dik kesilen uzun tavan")
    hollow(p, (630,-520,1900), 875, (510,-50,1740), 1365, [[(-540,1000),(300,1000),(300,1355),(-110,1355)], [(400,1000),(1250,1000),(1620,1355),(400,1355)]], [(-590,1050),(590,1050),(500,1350),(-500,1350)], 2200, 1500)
    windscreen(c, [(-640,985),(640,985),(530,1372),(-530,1372)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-740,-2240),(740,-2240),(945,-2010),(945,-1740),(-945,-1740),(-945,-2010)], 175, 220, note="Ön splitter"); k.box("skirt", 790, 985, -740, 740, 188, 248, True, "Yan etek"); k.py("grille", [(-640,300),(-700,560),(700,560),(640,300)], -2128, -2000, note="Geniş ön ızgara")
    k.px("hood_panel", ccw([(-1950,808),(-800,938),(-800,900),(-1950,770)]), -330, 330, note="Karbon kaput ortası"); lift(k, "hood_vent", (-1560,843), (-1230,882), 40, 390, 560, "Kaput havalandırması"); k.box("side_exit", D-10, D+18, -640, -510, 335, 660, True, "Çamurluk arkası çıkış")
    for y in (-1390, -1200): k.box("louver", 780, 955, y-55, y+55, 905, 1000, True, "Çamurluk ızgarası" if y == -1390 else "")
    k.py("rear_panel", [(-780,440),(-800,700),(800,700),(780,440)], 2040, 2098, note="Koyu tampon"); lower(k, D, [(1940,232),(2090,440),(2090,500),(2040,500),(1930,300)], 760, sill=234); diffuser(k, 680, 1730, 2180, 220, 385, (130, 340, 640))
    k.px("roof_wing", ccw([(1640,1430),(1660,1500),(2230,1570),(2245,1530),(1860,1420)]), -640, 640, note="Tavan uzantısı kanat"); k.box("tail_spine", -24, 24, 1990, 2060, 960, 1420, note="Arka camda orta direk"); k.px("roof_vane", ccw([(500,1410),(700,1490),(1660,1490),(1660,1410)]), 420, 442, True, "Tavan akış levhası")
    f = c.part("flap", "üst kanat", ORANGE); f.px("flap", ccw([(2010,1680),(2020,1715),(2310,1790),(2325,1755)]), -640, 640, note="İkinci kat kanat"); c.move("wing_flap", ["flap"], "swing", (0, 2020, 1698), (1, 0, 0), 7, .5)
    endplates(k, [(1600,1380),(1620,1560),(1990,1740),(2340,1830),(2340,1480)], 636)
    o = c.part("livery", "turuncu livre", ORANGE); o.px("rear_quarter", ccw([(180,335),(735,335),(735,830),(560,830)]), D-4, D+19, True, "Eğik turuncu arka bölüm"); slash(o, "door_slash", D+10, 20, 80, 335, 830, .77, note="Eğik turuncu şerit"); ribbon(o, "hood_edge", hood, 330, 385, mir=True, note="Kaput çizgisi"); o.box("roof_band", -560, 560, 0, 260, 1405, 1434, note="Tavan bandı"); o.box("hatch_band", -700, 700, 2040, 2092, 900, 968, note="Bagaj bandı"); o.box("splitter_edge", -720, 720, -2254, -2232, 180, 216, note="Splitter kenarı")
    w = c.part("plate", "beyaz livre", WHITE); slash(w, "door_plate", D+10, -540, -70, 370, 780, .2, note="Numara plakası"); w.box("roof_plate", -350, 350, 480, 1180, 1405, 1432, note="Tavan numara alanı"); w.box("rear_plate", -200, 200, 2060, 2104, 730, 885, note="Arka numara plakası"); w.box("end_sponsor", 660, 674, 1960, 2260, 1560, 1640, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "90", 265, D+18, -265, 570); roof_no(n, "90", 420, 1432, 830); rear_no(n, "90", 108, 2104, 0, 807)
    mirror(c, ORANGE, 670, 790, 970, -520, -410, 1000, 1100); cage(c, 630, 890, 505, 1362, 620, (1560, 950), color=ORANGE); driver(c, 290, 60, 1070, "#2B3040", ORANGE, BLACK, 152)
    s = c.part("stops", "stoplar", STOP)
    for z in (740, 800, 860): s.box("tail_bar", 470+(z-740)*.8, 790, 2050, 2104, z, z+34, True, "Üç kat yatay stop" if z == 740 else "")
    s.box("third_stop", -260, 260, 2228, 2256, 1532, 1562, note="Kanattaki üçüncü stop")
    a = c.part("antenna", "telsiz anteni", CARBON); a.box("antenna", -455, -435, 330, 350, 1400, 1830, note="Telsiz anteni"); c.move("antenna", ["antenna"], "swing", (-445, 340, 1420), (1, 0, 0), 10, 2)
    outlet(c, 400, 700, 446, 538, 2030, 2200); tow(c, -290, 2094, 610, (520, 580, -2230, -2100, 240, 370), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(500,620),(800,620),(800,740),(600,740)]), -2130, -1900, True, "Köşeli far"); l.box("fog_lamp", 720, 790, -2110, -1980, 340, 480, True, "Dik sis farı")
    wheels(c, R, 310, 300, 6, ORANGE); return c

ALL = [barchetta, fastback, targa, wedge, kamm]
