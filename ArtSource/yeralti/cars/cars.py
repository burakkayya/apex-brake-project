"""Yer Altı Suları araçları: su basmış mağara ve eski su tüneli için beş yarış aracı. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Yarış donanımı işlevleri Yağmurlu Metropol'ün cars.py dosyasından kopyadır; gövdeler, kanatlar ve arka yüzler bu dünyaya özgüdür.
Dünya işareti: su için yüksek hava alıkları, karanlık için tek parça ışık çubukları, difüzör üstünde su sıçratan paçalar.
Egzozlar yanlarda dikdörtgen, plaka egzoz hizasının üstünde: arka görünüş yüze benzemez."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
LIME, HEAT, PEARL, VIOLET, SIGNAL, TEAL, WHITE = "#C4EE12", "#FF5316", "#EAF3F6", "#7A3DF2", "#E0142E", "#12B8B0", "#F2F5FA"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, YELLOW, NAVY = "#23262E", "#363B46", "#17323F", "#AEB6C4", "#FF2418", "#FFF3C4", "#FFC928", "#16294F"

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

def lightbar(c, x, y0, y1, z0, z1, n=5):
    """Tek parça ışık çubuğu: koyu kasa içinde yan yana dizilmiş hücreler (göz gibi iki far değil)."""
    k = c.part("bar", "ışık çubuğu kasası", CARBON); k.box("bar_case", -x, x, y0, y1, z0, z1, note="Işık çubuğu kasası"); l = c.parts.get("lamps") or c.part("lamps", "ışıklar", LAMP); w = (2*x-40)/n
    for i in range(n): l.box("bar_cell", -x+20+i*w+8, -x+20+(i+1)*w-8, y0-16, y0+20, z0+22, z1-22, note="Işık hücresi" if i == 0 else "")
def flaps(c, x0, x1, y, z0, z1, color):
    f = c.part("flaps", "su paçaları", color); f.box("mud_flap", x0, x1, y, y+28, z0, z1, True, "Su sıçratmayan paça"); c.move("mud_flaps", ["flaps"], "swing", (0, y+14, z1), (1, 0, 0), 9, 1.6)

def tunnelcoupe():
    c = Car("tunnelcoupe", "Tünel coupesi"); p = c.part("paint", "boyalı gövde", LIME); D = 850; R = 440
    top = [(-1960,650),(-1050,880),(-560,935)]
    c.body(p, [(-1960,240),(-2100,330),(-2110,540),(-1960,650),(-1050,880),(-560,935),(1300,1000),(2010,1050),(2120,1020),(2110,520),(1990,320),(1880,240)],
        [(-560,-2140),(560,-2140),(820,-1880),(D,-1000),(D,1850),(790,2130),(-790,2130),(-D,1850),(-D,-1000),(-820,-1880)],
        [(-790,230),(790,230),(D+10,330),(D+10,780),(720,1060),(-720,1060),(-D-10,780),(-D-10,330)], "Kısa burunlu, yüksek kuyruklu gövde")
    boxflare(c, p, R, 600, 740, 1014, (0, 40), 26)
    c.cabin(p, (700,-820,1150), 900, (520,-200,620), 1370, "Öne alınmış kabin")
    hollow(p, (620,-620,1000), 860, (455,-140,560), 1320, [[(-560,980),(240,980),(240,1310),(-160,1310)], [(330,980),(850,980),(630,1310),(330,1310)]], [(-440,1060),(440,1060),(405,1305),(-405,1305)], 1500, 500)
    windscreen(c, [(-620,960),(620,960),(485,1325),(-485,1325)], -80)
    p.px("buttress", ccw([(560,1368),(700,1368),(1960,1090),(1960,980),(560,980)]), 470, 560, True, "Tavandan kuyruğa inen payanda")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-600,-2260),(600,-2260),(940,-2010),(940,-1735),(-940,-1735),(-940,-2010)], 175, 218, note="Ön splitter"); k.box("skirt", 790, 978, -740, 740, 186, 245, True, "Yan etek")
    k.py("grille", [(-640,300),(-760,500),(760,500),(640,300)], -2128, -2000, note="Geniş ön hava girişi"); k.py("rear_panel", [(-770,470),(-790,960),(790,960),(770,470)], 2060, 2130, note="Koyu arka panel")
    for y in (-1450, -1290, -1130): k.box("louver", 775, 950, y-42, y+42, 905, 1000, True, "Çamurluk ızgarası" if y == -1450 else "")
    k.box("deck_panel", -462, 462, 1130, 1960, 960, 1052, note="Payandalar arasında motor kapağı")
    for i in range(4): k.px("deck_slat", ccw([(1180+i*190,1045),(1300+i*190,1135),(1330+i*190,1135),(1330+i*190,1045)]), -400, 400, note="Motor kapağı panjuru" if i == 0 else "")
    ribbon(k, "hood_panel", top, -300, 300, note="Mat siyah kaput bandı"); k.px("roof_duct", ccw([(-60,1360),(-60,1490),(40,1505),(640,1390),(640,1350)]), -170, 170, note="Su üstünde kalan tavan hava alığı")
    k.box("side_exit", 838, 868, -650, -520, 340, 720, True, "Çamurluk arkası çıkış"); lower(k, D, [(1880,230),(1995,320),(2125,515),(2070,515),(1890,320)], 740)
    diffuser(k, 670, 1700, 2190, 215, 405, (0, 230, 450, 640))
    k.px("swan_neck", ccw([(1800,1080),(1900,1080),(2010,1600),(2170,1600),(2170,1655),(1960,1655)]), 380, 412, True, "Kanadı üstten tutan kuğu boynu")
    k.px("wing", ccw([(1930,1530),(1960,1585),(2300,1625),(2305,1580)]), -835, 835, note="Geniş arka kanat")
    p.px("end_plate", ccw([(1880,1400),(1900,1640),(2340,1700),(2360,1480),(2240,1400)]), 835, 864, True, "Kanat uç levhası")
    w = c.part("livery", "beyaz livre", WHITE); slash(w, "door_plate", D+10, -540, 20, 350, 760, .2, note="Numara plakası"); w.box("rear_plate", -205, 205, 2115, 2150, 640, 826, note="Arka numara plakası")
    t = c.part("accent", "turkuaz livre", TEAL); slash(t, "door_slash", D+10, 190, 330, 350, 770, .7, note="Eğik turkuaz şerit"); slash(t, "door_slash", D+10, 400, 450, 350, 770, .7); ribbon(t, "hood_edge", top, 318, 380, mir=True, note="Kaput çizgisi"); t.px("gurney", ccw([(2270,1620),(2270,1672),(2312,1676),(2312,1612)]), -832, 832, note="Kanat dudağı"); t.box("splitter_edge", -580, 580, -2274, -2250, 180, 214, note="Splitter kenarı"); t.px("buttress_line", ccw([(720,1290),(820,1290),(1900,1050),(1900,1010)]), 555, 572, True, "Payanda çizgisi")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "27", 300, D+18, -220, 555); rear_no(n, "27", 145, 2150, 0, 732)
    mirror(c, TEAL, 660, 790, 970, -570, -465, 985, 1080)
    cage(c, 600, 880, 465, 1318, 420, (1050, 900)); driver(c, 270, -20, 1030, "#22303A", LIME, BLACK, 148)
    s = c.part("stops", "stoplar", STOP); s.box("stop_bar", -770, 770, 2100, 2146, 890, 925, note="Boydan boya ince stop")
    for i in range(3): s.py("stop_slash", ccw([(520+i*85,690),(560+i*85,690),(610+i*85,868),(570+i*85,868)]), 2100, 2142, True, "Eğik stop dilimi" if i == 0 else "")
    rainlight(c, -34, 34, 2150, 2192, 440, 580)
    outlet(c, 440, 710, 440, 535, 2030, 2200); tow(c, 340, 2130, 700, (420, 480, -2250, -2110, 230, 365), SIGNAL)
    l = c.part("lamps", "ışıklar", LAMP); l.pz("headlamp", ccw([(430,-2090),(610,-2112),(836,-1880),(836,-1770),(430,-1880)]), 610, 668, True, "Köşeyi dönen ince far"); lightbar(c, 420, -250, -130, 1372, 1452, 5)
    wiper(c, -180, (-770,935), (-260,1320)); wheels(c, R, 310, 298, 5, WHITE); return c

def wader():
    c = Car("wader", "Derin su kupası"); p = c.part("paint", "boyalı gövde", HEAT); D = 850; R = 465
    c.body(p, [(-1880,400),(-1990,490),(-2010,800),(-1930,900),(-960,1010),(-700,1030),(1300,1090),(1930,1100),(2010,1040),(2000,540),(1890,400)],
        [(-700,-2030),(700,-2030),(D,-1830),(D,1830),(780,2030),(-780,2030),(-D,1830),(-D,-1830)],
        [(-780,390),(780,390),(D+10,480),(D+10,920),(770,1100),(-770,1100),(-D-10,920),(-D-10,480)], "Yüksek, kısa arazi gövdesi")
    boxflare(c, p, R, 620, 740, 1016, (30, 40), 20, 380)
    c.cabin(p, (740,-900,640), 1000, (620,-470,420), 1600, "Kısa, dik kabin")
    hollow(p, (650,-710,480), 940, (565,-400,340), 1545, [[(-690,1075),(300,1075),(250,1525),(-420,1525)]], [(-600,1140),(600,1140),(540,1520),(-540,1520)], 800, 250)
    windscreen(c, [(-660,1050),(660,1050),(575,1550),(-575,1550)], -250)
    k = c.part("carbon", "koyu parçalar", BLACK)
    k.px("bash_plate", ccw([(-2130,640),(-2130,460),(-1800,250),(-1650,250),(-1650,340)]), -560, 560, note="Eğik karter koruması"); k.box("bumper", -760, 760, -2110, -1950, 480, 690, note="Kısa çelik tampon"); k.box("skirt", 780, 975, -740, 740, 300, 385, True, "Marşpiyel")
    k.py("rear_panel", [(-770,560),(-770,930),(770,930),(770,560)], 1950, 2026, note="Koyu arka panel"); k.box("bed", -640, 640, 720, 1890, 1040, 1115, note="Açık arka güverte")
    for y in (-1420, -1220): k.box("louver", 780, 950, y-60, y+60, 1005, 1090, True, "Çamurluk ızgarası" if y < -1300 else "")
    k.box("hood_vent", -520, -160, -1500, -1180, 920, 1000, note="Kaput havalandırması"); k.box("hood_vent", 160, 520, -1500, -1180, 920, 1000)
    lower(k, D, [(1840,350),(1960,480),(2010,600),(1950,600),(1830,420)], 720, z1=480, sill=365)
    diffuser(k, 600, 1620, 2060, 330, 480, (0, 280, 560), "Arka koruma ve difüzör")
    q = c.part("snorkel", "yüksek hava alığı", CARBON); q.box("snorkel_foot", 775, 880, -960, -700, 1010, 1130, note="Hava alığı dirseği"); q.px("snorkel_pipe", ccw([(-860,1125),(-760,1125),(-420,1620),(-420,1760),(-520,1760),(-520,1640)]), 790, 865, note="Ön direğe yaslanan boru"); q.box("snorkel_head", 765, 890, -590, -380, 1750, 1910, note="Suyun üstünde hava başlığı")
    m = cage(c, 640, 960, 565, 1545, 330, None); H = c.part("hoop", "arka kemer", METAL)
    A = [(-690,1090),(-640,1790),(640,1790),(690,1090)]; B = [(-635,1090),(-590,1738),(590,1738),(635,1090)]; hoop(H, "deck_hoop", A, B, 700, 760, "Güverte kemeri", closed=False); H.px("hoop_stay", ccw([(745,1700),(755,1760),(1850,1130),(1790,1100)]), 590, 640, True, "Kemer payandası")
    p.px("roof_wing", ccw([(640,1800),(670,1850),(1130,1930),(1135,1885)]), -760, 760, note="Kemer üstünde kanat"); k.px("wing_plate", ccw([(560,1740),(590,1900),(1180,1990),(1200,1800),(900,1740)]), 760, 788, True, "Kanat uç levhası")
    e = c.part("engine_box", "yalıtımlı kutu", "#50565F"); e.box("dry_box", -560, -60, 830, 1240, 1118, 1420, note="Su geçirmez donanım kutusu"); e.box("dry_lid", -580, -40, 810, 1260, 1420, 1470, note="Kutu kapağı")
    t = c.part("spare", "yedek lastik", "#2B2D33"); t.pz("spare_tyre", ngon(400, 12, 330, 1400), 1118, 1370, note="Yatık yedek lastik"); r = c.part("spare_rim", "yedek jant", YELLOW); r.pz("spare_rim", ngon(235, 8, 330, 1400), 1340, 1392, note="Yedek jant")
    b = c.part("belt", "lacivert alt bölüm", NAVY); b.px("belt", ccw([(-700,480),(760,480),(760,620),(-480,760),(-700,760)]), D-4, D+18, True, "Lacivert yan bölüm"); ribbon(b, "hood_block", [(-1930,902),(-960,1012),(-740,1028)], -130, 130, note="Kaput bloğu"); b.pz("roof_block", [(-600,-440),(600,-440),(600,-120),(-600,240)], 1588, 1616, note="Tavanda eğik alan")
    w = c.part("livery", "beyaz livre", WHITE); slash(w, "door_plate", D+18, -430, 100, 500, 890, .12, note="Numara plakası"); slash(w, "door_slash", D+12, 300, 390, 500, 960, .6, note="Eğik beyaz şerit"); slash(w, "door_slash", D+12, 455, 490, 500, 960, .6); w.box("rear_plate", -200, 200, 2010, 2044, 730, 915, note="Arka numara plakası"); w.px("wing_blocks", ccw([(700,1846),(700,1866),(1080,1932),(1080,1912)]), 300, 620, True, "Kanat üstü sponsor bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "63", 275, D+27, -140, 695); rear_no(n, "63", 145, 2044, 0, 822)
    mirror(c, NAVY, 700, 895, 1010, -640, -540, 1130, 1240); driver(c, 300, -20, 1220, NAVY, HEAT, WHITE, 152); flaps(c, 755, 1000, 1850, 170, 480, NAVY)
    s = c.part("stops", "stoplar", STOP); s.px("side_stop", ccw([(1880,600),(1880,1080),(2030,1040),(2030,600)]), 775, 812, True, "Köşeyi dönen dik stop"); s.box("wing_stop", -300, 300, 1120, 1150, 1890, 1925, note="Kanattaki üçüncü stop")
    outlet(c, 500, 730, 480, 565, 1960, 2110); tow(c, -330, 2026, 660, (-430, -365, -2190, -2060, 500, 640))
    l = c.part("lamps", "ışıklar", LAMP); l.pz("headlamp", ccw([(560,-2016),(706,-2042),(862,-1836),(862,-1740),(560,-1760)]), 755, 850, True, "Köşeyi dönen far"); lightbar(c, 520, -560, -430, 1600, 1705, 6)
    wiper(c, -210, (-860,1040), (-510,1500)); wheels(c, R, 320, 285, 6, YELLOW); return c

def fluteproto():
    c = Car("fluteproto", "Kanallı prototip"); p = c.part("paint", "boyalı gövde", PEARL); R = 430; D = 840
    c.body(p, [(-2050,210),(-2170,270),(-2150,400),(-1500,560),(-700,740),(-300,800),(900,860),(1700,850),(2230,800),(2290,760),(2270,520),(2100,280),(1980,210)],
        [(-420,-2190),(420,-2190),(500,-1700),(560,-850),(D,-480),(D,1500),(700,2300),(-700,2300),(-D,1500),(-D,-480),(-560,-850),(-500,-1700)],
        [(-800,205),(800,205),(D+10,310),(D+10,640),(660,870),(-660,870),(-D-10,640),(-D-10,310)], "Dar burunlu, geniş kalçalı prototip")
    boxflare(c, p, R, 590, 740, 1010, (-20, 0), 40)
    c.cabin(p, (520,-700,1100), 780, (330,-120,360), 1215, "Ortada tek kişilik kabarcık")
    hollow(p, (440,-480,700), 740, (275,-70,300), 1165, [[(-430,870),(560,870),(330,1150),(-30,1150)]], None, 0, 0)
    windscreen(c, [(-450,835),(450,835),(292,1175),(-292,1175)], -40)
    p.px("engine_cover", ccw([(300,800),(300,1210),(480,1210),(1500,960),(2150,800),(2150,740)]), -210, 210, note="Sırt boyunca motor kapağı")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-480,-2300),(480,-2300),(985,-2060),(985,-1735),(-985,-1735),(-985,-2060)], 160, 205, note="Geniş splitter"); k.box("skirt", 770, 980, -740, 740, 172, 235, True, "Yan etek")
    k.px("flute_floor", ccw([(-1980,205),(-1980,330),(-900,430),(-560,560),(-560,205)]), 505, 662, True, "Burun ile çamurluk arasındaki hava kanalı"); k.px("flute_wing", ccw([(-1960,520),(-1935,556),(-1640,590),(-1640,552)]), 470, 640, True, "Kanal kanatçığı")
    k.px("side_intake", ccw([(560,430),(740,640),(860,640),(860,430)]), 780, 858, True, "Yan hava girişi"); k.py("rear_panel", [(-690,480),(-690,740),(690,740),(690,480)], 2235, 2302, note="Koyu arka panel"); k.box("roof_intake", -100, 100, 40, 330, 1205, 1320, note="Tavan hava girişi")
    for i in range(3): k.box("rear_louver", 600, 880, 1130+i*170, 1210+i*170, 840, 962, True, "Teker üstü ızgarası" if i == 0 else "")
    lower(k, D, [(2000,205),(2140,260),(2290,500),(2230,500),(2000,300)], 680); diffuser(k, 690, 1760, 2400, 195, 440, (110, 330, 550, 670), "Uzun difüzör")
    k.px("deck_panel", ccw([(1720,810),(1720,866),(2225,816),(2225,760)]), -690, 690, note="Boydan boya koyu arka güverte"); p.px("shark_fin", ccw([(420,1190),(640,1350),(2060,1350),(2230,1250),(2200,780),(1500,950)]), -20, 20, note="Boydan boya sırt yüzgeci")
    p.px("tail_plate", ccw([(1760,800),(1900,1330),(2440,1370),(2470,1130),(2290,760)]), 800, 832, True, "Kuyruk levhası")
    k.px("wing", ccw([(2010,1230),(2040,1280),(2330,1310),(2335,1270)]), -798, 798, note="Alçak geniş kanat"); f = c.part("flap", "kanat flabı", SIGNAL); f.px("flap", ccw([(2340,1290),(2345,1326),(2470,1410),(2485,1380)]), -792, 792, note="Açılan flap"); c.move("wing_flap", ["flap"], "swing", (0, 2342, 1300), (1, 0, 0), 9, .45)
    t = c.part("accent", "kırmızı livre", SIGNAL); ribbon(t, "nose_arrow", [(-2140,405),(-1500,562),(-700,742)], -95, 95, note="Burun oku"); t.px("fender_line", ccw([(-1520,872),(-1520,890),(-1080,890),(-1080,872)]), 700, 760, True, "Çamurluk çizgisi"); t.px("fin_field", ccw([(1300,1130),(1500,1352),(1700,1352),(1500,1130)]), -30, 30, note="Yüzgeçte eğik blok"); t.px("fin_field", ccw([(1580,1130),(1780,1352),(1850,1352),(1650,1130)]), -30, 30); t.px("tail_block", ccw([(1880,1000),(1960,1250),(2140,1262),(2060,1000)]), 828, 842, True, "Kuyruk bloğu"); slash(t, "pod_slash", D+10, 130, 260, 320, 630, .8, note="Eğik kırmızı şerit"); slash(t, "pod_slash", D+10, 320, 365, 320, 630, .8)
    g = c.part("plates", "koyu plaka", BLACK); slash(g, "pod_plate", D+10, -440, 40, 325, 625, .2, note="Numara plakası"); w = c.part("livery", "beyaz yazı ve plaka", WHITE); side_no(w, "9", 240, D+18, -170, 475); w.box("rear_plate", -180, 180, 2288, 2322, 565, 725, note="Arka numara plakası"); rear_no(g, "9", 120, 2322, 0, 645)
    mirror(c, SIGNAL, 430, 640, 810, -420, -330, 880, 960); cage(c, 420, 790, 270, 1160, 250, None); driver(c, 0, -20, 890, "#2A2F3A", SIGNAL, WHITE, 140)
    s = c.part("stops", "stoplar", STOP); s.box("plate_stop", 795, 838, 2440, 2474, 1120, 1330, True, "Kuyruk levhası ucunda dik stop"); s.box("tail_line", 330, 690, 2270, 2312, 700, 735, True, "İnce stop çizgisi"); rainlight(c, -32, 32, 2360, 2404, 455, 560)
    outlet(c, 400, 620, 482, 560, 2230, 2380); tow(c, -270, 2302, 640, (330, 385, -2290, -2160, 210, 330))
    l = c.part("lamps", "ışıklar", LAMP); l.loft("headlamp", "xz(1770)", box2(690, 960, 660, 720), "xz(1960)", box2(690, 960, 520, 570), True, "Çamurluğun önünde eğik far")
    wiper(c, 0, (-640,820), (-160,1180), amount=36); wheels(c, R, 310, 302, 8, SIGNAL); return c

def slatback():
    c = Car("slatback", "Panjurlu kama"); p = c.part("paint", "boyalı gövde", VIOLET); D = 860; R = 435
    c.body(p, [(-2010,235),(-2140,320),(-2125,440),(-1000,800),(-620,870),(1500,950),(1990,950),(2030,880),(2010,430),(1900,235)],
        [(-700,-2160),(700,-2160),(840,-1900),(D,-1000),(D,1850),(820,2040),(-820,2040),(-D,1850),(-D,-1000),(-840,-1900)],
        [(-800,225),(800,225),(D+10,330),(D+10,740),(750,960),(-750,960),(-D-10,740),(-D-10,330)], "Kama burunlu, kesik arkalı gövde")
    boxflare(c, p, R, 605, 750, 1018, (-10, 25), 30)
    c.cabin(p, (735,-740,2000), 860, (560,150,1180), 1330, "Kuyruğa akan uzun kabin")
    hollow(p, (650,-510,1800), 820, (500,200,1120), 1280, [[(-440,935),(340,935),(340,1265),(110,1265)], [(430,935),(1130,935),(1130,1265),(430,1265)]], None, 0, 0)
    windscreen(c, [(-650,915),(650,915),(520,1285),(-520,1285)], 230)
    k = c.part("carbon", "karbon parçalar", BLACK)
    for i in range(5): y = 1290+i*150; z = 1330-(y-1180)*.573; hw = 545-i*4; k.px("rear_slat", ccw([(y,z-10),(y-10,z+40),(y+150,z+18),(y+150,z-30)]), -hw, hw, note="Arka cam panjurları" if i == 0 else "")
    k.pz("splitter", [(-760,-2270),(760,-2270),(945,-2060),(945,-1735),(-945,-1735),(-945,-2060)], 172, 215, note="Ön splitter"); k.box("skirt", 800, 982, -740, 740, 182, 240, True, "Yan etek")
    k.py("grille", [(-660,262),(-660,380),(660,380),(660,262)], -2146, -2000, note="İnce ön hava girişi"); k.py("rear_panel", [(-800,470),(-800,900),(800,900),(800,470)], 1975, 2050, note="Koyu arka panel")
    for i in range(3): k.px("hood_slat", ccw([(-1500+i*210,662+i*66),(-1500+i*210,700+i*66),(-1380+i*210,705+i*66),(-1380+i*210,640+i*66)]), -430, 430, note="Kaput panjuru" if i == 0 else "")
    k.px("quarter", ccw([(1180,930),(1180,1275),(1290,1250),(1700,1000),(1700,930)]), 540, 742, True, "Kapalı arka yan panel"); k.box("side_exit", 848, 880, -650, -540, 340, 690, True, "Çamurluk arkası çıkış")
    lower(k, D, [(1890,225),(1980,330),(2040,520),(1980,520),(1890,330)], 780); diffuser(k, 740, 1680, 2140, 205, 410, (0, 240, 480, 710))
    p.px("roof_fin", ccw([(1000,1300),(1380,1500),(2060,1530),(2020,1330),(1960,900),(1700,960)]), 640, 676, True, "Kuyruk yanında dik yüzgeç"); k.px("wing", ccw([(1650,1420),(1680,1470),(2090,1505),(2095,1465)]), -638, 638, note="Yüzgeçler arasında kanat"); p.px("duck_tail", ccw([(1830,930),(2050,1030),(2085,1030),(2040,860)]), -800, 800, note="Kesik kuyruk dudağı")
    y_ = c.part("accent", "sarı livre", YELLOW); ribbon(y_, "hood_stripe", [(-2060,460),(-1000,802),(-700,857)], 500, 590, mir=True, note="Kaput kenar çizgisi"); y_.px("belt_line", ccw([(-700,350),(700,350),(760,410),(-700,410)]), D-4, D+18, True, "Yan alt çizgi"); y_.px("gurney", ccw([(2060,1495),(2060,1550),(2100,1553),(2100,1488)]), -636, 636, note="Kanat dudağı"); y_.px("fin_block", ccw([(1380,1360),(1500,1490),(1800,1505),(1680,1360)]), 670, 688, True, "Yüzgeç bloğu"); y_.box("splitter_edge", -740, 740, -2284, -2262, 176, 212, note="Splitter kenarı")
    w = c.part("livery", "beyaz livre", WHITE); slash(w, "door_plate", D+10, -520, -20, 440, 780, .2, note="Numara plakası"); slash(w, "door_slash", D+10, 150, 260, 440, 790, .8, note="Eğik beyaz şerit"); slash(w, "door_slash", D+10, 320, 355, 440, 790, .8); w.box("rear_plate", -205, 205, 2036, 2072, 630, 806, note="Arka numara plakası")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "88", 250, D+18, -238, 610); w.pz("roof_slash", [(-548,560),(548,190),(548,290),(-548,660)], 1318, 1347, note="Tavanda eğik beyaz şerit"); y_.pz("roof_slash", [(-548,720),(548,350),(548,560),(-548,930)], 1318, 1347, note="Tavanda eğik sarı şerit"); rear_no(n, "88", 135, 2072, 0, 718)
    mirror(c, YELLOW, 680, 800, 980, -440, -340, 930, 1015); cage(c, 610, 830, 505, 1278, 560, (1500, 860)); driver(c, 290, 200, 975, "#2A2F3A", VIOLET, YELLOW, 145)
    s = c.part("stops", "stoplar", STOP)
    for i in range(6): s.box("stop_cell", 300+i*84, 362+i*84, 2030, 2068, 830, 880, True, "Dilimli stop sırası" if i == 0 else "")
    s.box("fin_stop", 634, 682, 2040, 2074, 1330, 1500, True, "Yüzgeç ucunda stop"); rainlight(c, -30, 30, 2090, 2136, 445, 560)
    outlet(c, 520, 790, 450, 540, 1960, 2130); tow(c, -340, 2050, 700, (-520, -460, -2262, -2120, 220, 340), SIGNAL)
    l = c.part("lamps", "ışıklar", LAMP); l.pz("headlamp", ccw([(300,-2128),(708,-2178),(858,-1900),(858,-1840),(300,-2000)]), 430, 478, True, "Burun kenarında ince far")
    wiper(c, -190, (-690,895), (90,1290), amount=34); wheels(c, R, 310, 300, 6, YELLOW); return c

def pontoon():
    c = Car("pontoon", "Ayrık çamurluklu"); p = c.part("paint", "boyalı gövde", SIGNAL); D = 470; R = 450
    c.body(p, [(-1950,300),(-2090,380),(-2080,560),(-1000,800),(-640,860),(700,900),(760,300)],
        [(-250,-2110),(250,-2110),(400,-1100),(D,-600),(D,800),(-D,800),(-D,-600),(-400,-1100)],
        [(-400,290),(400,290),(D+10,380),(D+10,760),(400,910),(-400,910),(-D-10,760),(-D-10,380)], "Dar gövde: tekerler ayrı çamurlukların altında")
    p.loft("cockpit", "xy(560)", rect(330,-420,420), "xy(960)", rect(350,-520,440), note="Üstü açık kokpit", cut=True)
    q = lambda y, e, k: [(y+u*k, R+v*k) for u, v in ((590, -60), (570, 170), (360, 555+e), (-360, 555+e), (-570, 170), (-590, -60))]
    for i, y in enumerate((-1300, 1300)): p.loft(("front_pod", "rear_pod")[i], "yz(660)", q(y, i*30, 1), "yz(1018)", q(y, i*30, .955), True, "Tek başına duran çamurluk" if i == 0 else "")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, R, R+36), 1150, 462, "Teker boşluğu" if i == 0 else "")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-560,-2230),(560,-2230),(985,-2040),(985,-1780),(-985,-1780),(-985,-2040)], 210, 255, note="Ön kanat tabanı"); k.px("front_wing", ccw([(-2190,400),(-2170,440),(-1860,520),(-1855,480)]), 262, 940, True, "Ön kanat"); k.box("front_plate", 940, 968, -2200, -1800, 250, 560, True, "Ön kanat uç levhası"); k.box("floor", -760, 760, -1000, 1900, 230, 300, note="Düz taban"); k.box("skirt", 760, 960, -760, 760, 215, 285, True, "Yan etek")
    for y in (-1300, 1300): k.box("pod_strut", 380, 700, y-60, y+60, 760, 830, True, "Çamurluk bağlantısı" if y < 0 else "")
    k.box("cockpit_rim", -400, 400, 440, 560, 860, 960, note="Kokpit arkası"); k.px("engine_base", ccw([(760,300),(760,700),(1850,620),(1850,300)]), -430, 430, note="Motor kaidesi"); k.box("rear_panel", -760, 760, 1840, 1900, 480, 800, note="Arka çapraz panel")
    diffuser(k, 740, 1640, 2150, 235, 440, (0, 230, 460, 700)); k.box("wing_post", 300, 334, 1700, 1960, 760, 1190, True, "Kanat dikmesi")
    e = c.part("engine", "açık motor", METAL); e.px("engine_block", ccw([(790,690),(790,930),(1560,930),(1620,640)]), -230, 230, note="Açıkta duran motor bloğu"); e.box("engine_head", 235, 370, 830, 1500, 720, 880, True, "Silindir kapağı")
    for i in range(4): k.box("intake_box", 90, 190, 860+i*170, 980+i*170, 925, 1090, True, "Hava alığı kutusu" if i == 0 else "")
    k.px("intake_scoop", ccw([(600,1090),(560,1390),(700,1400),(1560,1130),(1560,1085)]), -200, 200, note="Sürücünün arkasında yüksek hava alığı")
    z = c.part("pods", "yan radyatör", CARBON); z.px("side_pod", ccw([(-420,310),(-420,690),(-340,740),(560,700),(640,310)]), 478, 760, True, "Yan radyatör kutusu"); w = c.part("livery", "beyaz livre", WHITE); w.px("pod_cover", ccw([(-330,310),(-330,745),(560,705),(560,310)]), 740, 790, True, "Yan kutu kapağı")
    p.px("wing", ccw([(1720,1180),(1750,1240),(2190,1300),(2195,1250)]), -900, 900, note="Alçak, çok geniş arka kanat"); k.px("wing_top", ccw([(2010,1400),(2030,1440),(2250,1510),(2260,1470)]), -900, 900, note="Üst kanatçık"); w.px("end_plate", ccw([(1640,1080),(1700,1420),(2300,1560),(2330,1240),(2180,1080)]), 900, 932, True, "Kanat uç levhası"); k.px("plate_slash", ccw([(1850,1120),(1960,1120),(2150,1480),(2040,1450)]), 926, 942, True, "Levhada eğik blok")
    ribbon(w, "nose_stripe", [(-2060,565),(-1000,802),(-680,853)], -70, 70, note="Burun şeridi"); w.box("rear_plate", -190, 190, 1888, 1922, 590, 770, note="Arka numara plakası"); w.px("pod_line", ccw([(-1560,1006),(-1560,1024),(-1040,1024),(-1040,1006)]), 760, 840, True, "Çamurluk çizgisi"); w.px("pod_line", ccw([(1040,1036),(1040,1054),(1560,1054),(1560,1036)]), 760, 840, True)
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "14", 270, 790, 110, 520); rear_no(n, "14", 135, 1922, 0, 680)
    H = c.part("cage", "takla kafesi", METAL); hoop(H, "main_hoop", [(-380,860),(-290,1420),(290,1420),(380,860)], [(-325,860),(-245,1370),(245,1370),(325,860)], 470, 525, "Ana takla kemeri", closed=False); H.px("halo_side", ccw([(-560,880),(-520,930),(470,1230),(490,1180)]), 300, 345, True, "Kokpit yan koruma borusu"); H.box("halo_front", -345, 345, -580, -520, 860, 925, note="Kokpit ön borusu"); H.px("hoop_stay", ccw([(520,1340),(520,1400),(1500,960),(1440,930)]), 245, 290, True, "Kemer payandası")
    x = c.part("screen", "rüzgârlık", GLASS); x.px("screen", ccw([(-700,850),(-560,1030),(-530,1030),(-630,850)]), -300, 300, note="Alçak rüzgârlık")
    c.cab = ((430,-650,700), 850, (300,0,400), 1200); driver(c, 0, 60, 960, "#2A2F3A", WHITE, SIGNAL, 150)
    s = c.part("stops", "stoplar", STOP); s.box("plate_stop", 894, 938, 2290, 2326, 1230, 1500, True, "Kanat levhası ucunda dik stop"); s.box("pod_stop", 760, 985, 1868, 1900, 560, 600, True, "Çamurluk altı ince stop"); rainlight(c, -230, 230, 2180, 2216, 1262, 1296, .12)
    outlet(c, 440, 660, 480, 570, 1840, 2040); tow(c, 300, 1900, 690, (-200, -140, -2230, -2080, 260, 400)); mirror(c, WHITE, 420, 560, 720, -560, -470, 900, 985)
    l = c.part("lamps", "ışıklar", LAMP); l.box("pod_lamp", 740, 960, -1890, -1850, 440, 500, True, "Çamurluk önünde ince far"); lightbar(c, 230, -2060, -1960, 610, 690, 4)
    wheels(c, R, 310, 292, 6, WHITE); return c

ALL = [tunnelcoupe, wader, fluteproto, slatback, pontoon]
