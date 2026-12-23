"""Neon Gece araçları: ışıklı şehir merkezindeki gece sokak pistinin beş yarış aracı. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Yarış donanımı işlevleri Yarış Pisti'nin cars.py dosyasından kopyadır; gövdeler, kanatlar ve arka yüzler bu dünyaya özgüdür.
Neon burada süs değil çizgidir: her araçta tek renk ince ışık (etek altı, kanat dudağı). Egzozlar yanlarda dikdörtgen, plaka egzoz hizasının üstünde: arka görünüş yüze benzemez."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
CYAN, MAG, VERM, YEL, VIOLET, LIME, PEARL, GREEN, WHITE = "#0FB4D2", "#FF2E7E", "#F0441A", "#F2D200", "#7430D8", "#B8F01E", "#E6EAF2", "#19E88C", "#F2F5FA"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, GOLD, AQUA, YELLOW = "#1D2029", "#343946", "#1B2338", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#C99A3C", "#2BF5FF", "#FFC928"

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
def rainlight(c, x0, x1, y0, y1, z0, z1, amount=.18):
    b = c.part("rain", "yağmur ışığı", STOP); b.box("rain_light", x0, x1, y0, y1, z0, z1, note="Nabız atan yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (0, 1, 0), amount, 2)


def glowline(c, color, x0, x1, y0=-740, y1=740, z0=246, z1=266):
    """Etek boyunca ince ışık çizgisi; aracın tek neon rengi."""
    g = c.part("glow", "ince ışık çizgileri", color); g.box("skirt_glow", x0, x1, y0, y1, z0, z1, True, "Etekte ince ışık çizgisi"); return g

def lightwedge():
    c = Car("lightwedge", "Işık kaması"); p = c.part("paint", "boyalı gövde", CYAN); D = 850; R = 430
    top = [(-2170,395),(-1000,745),(-420,852)]
    c.body(p, [(-2060,220),(-2210,285),(-2190,390),(-1000,745),(-420,852),(1250,935),(2060,985),(2120,960),(2100,540),(1960,245)],
        [(-560,-2225),(560,-2225),(835,-1960),(D,-1000),(D,1900),(810,2130),(-810,2130),(-D,1900),(-D,-1000),(-835,-1960)],
        [(-790,215),(790,215),(D+10,315),(D+10,700),(720,960),(720,1020),(-720,1020),(-720,960),(-D-10,700),(-D-10,315)], "Burundan kuyruğa düz yükselen kama gövde")
    boxflare(c, p, R, 595, 730, 1005, (-35, 30), 26)
    c.cabin(p, (690,-850,1150), 800, (430,-60,480), 1240, "Öne çekilmiş kama kabin")
    hollow(p, (600,-600,980), 760, (360,-10,430), 1190, [[(-560,890),(250,890),(250,1185),(-70,1185)], [(345,890),(800,890),(520,1185),(345,1185)]], None, 0, 0)
    windscreen(c, [(-600,860),(600,860),(395,1198),(-395,1198)], -30)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-600,-2330),(600,-2330),(960,-2040),(960,-1730),(-960,-1730),(-960,-2040)], 165, 206, note="Ön splitter"); k.box("skirt", 780, 965, -740, 740, 178, 240, True, "Yan etek")
    k.py("grille", [(-520,250),(520,250),(430,345),(-430,345)], -2206, -2080, note="Alçak ön hava girişi"); k.py("rear_panel", [(-790,500),(-790,880),(790,880),(790,500)], 2060, 2128, note="Koyu arka panel")
    for y in (-1450, -1300, -1150): k.box("louver", 735, 935, y-42, y+42, 855, 962, True, "Çamurluk ızgarası" if y == -1450 else "")
    k.px("engine_deck", ccw([(470,1200),(500,1246),(1960,1010),(1960,930),(900,880)]), -430, 430, note="Kuyruğa inen motor kapağı")
    for i in range(5): y = 690+i*245; z = 1246-(y-500)*.1616; k.px("deck_slat", ccw([(y,z-30),(y+20,z+44),(y+175,z+16),(y+175,z-50)]), -390, 390, note="Motor kapağı panjuru" if i == 0 else "")
    ribbon(k, "hood_panel", top, -250, 250, note="Kaputta siyah bant"); k.px("side_intake", ccw([(420,430),(620,730),(780,730),(780,430)]), 790, 868, True, "Yan hava girişi"); k.box("roof_intake", -120, 120, 60, 470, 1230, 1318, note="Tavan hava girişi")
    lower(k, D, [(1950,232),(2060,350),(2115,520),(2060,520),(1950,330)], 740)
    diffuser(k, 690, 1720, 2230, 205, 430, (0, 230, 460, 660))
    k.px("wing", ccw([(1870,1420),(1900,1468),(2270,1500),(2275,1458)]), -900, 900, note="Çerçeveyi kapatan arka kanat")
    k.px("tail_blade", ccw([(1700,860),(1990,1455),(2290,1530),(2290,470),(2140,400),(1960,560),(1800,760)]), 900, 930, True, "Tampondan kanada uzanan yan levha")
    g = glowline(c, MAG, 958, 976); g.box("frame_glow", 896, 934, 2286, 2304, 480, 1522, True, "Kuyruk çerçevesinde ışık çizgisi"); g.box("wing_glow", -896, 896, 2268, 2290, 1462, 1488, note="Kanat dudağında ışık çizgisi")
    ribbon(g, "hood_line", top, 262, 290, mir=True, note="Kaputta ince ışık")
    w = c.part("livery", "beyaz livre", WHITE)
    slash(w, "door_plate", D+10, -500, -10, 345, 690, .3, note="Numara plakası"); slash(w, "door_slash", D+10, 130, 215, 330, 690, .7, note="Eğik beyaz şerit"); w.box("rear_plate", -185, 185, 2110, 2146, 650, 845, note="Arka numara plakası"); w.box("splitter_edge", -580, 580, -2344, -2320, 170, 202, note="Splitter kenarı"); w.px("blade_block", ccw([(2020,1140),(2110,1330),(2230,1350),(2230,1140)]), 928, 944, True, "Yan levhada sponsor bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "7", 280, D+18, -200, 518); rear_no(n, "7", 150, 2146, 0, 748); roof_no(w, "7", 260, 1240, 300, 270)
    mirror(c, BLACK, 600, 740, 930, -520, -425, 900, 985)
    cage(c, 580, 800, 365, 1186, 300, None); driver(c, 0, -30, 890, "#262A36", WHITE, MAG, 145)
    s = c.part("stops", "stoplar", STOP); s.box("stop_bar", -790, 790, 2100, 2146, 905, 932, note="İnce stop çizgisi"); s.py("stop_corner", ccw([(560,870),(790,870),(790,600),(740,600),(740,825),(560,825)]), 2100, 2150, True, "Köşe stopu")
    rainlight(c, -30, 30, 2160, 2232, 470, 610); outlet(c, 430, 690, 452, 540, 2040, 2210); tow(c, -290, 2126, 620, (400, 460, -2310, -2160, 215, 340))
    l = c.part("lamps", "farlar", LAMP); l.px("headlamp", ccw([(-1960,452),(-1700,530),(-1700,566),(-1960,488)]), 440, 720, True, "Kaputa gömülü ince far")
    wheels(c, R, 310, 300, 6, BLACK); return c

def longnose():
    c = Car("longnose", "Uzun burun coupe"); p = c.part("paint", "boyalı gövde", VERM); D = 850; R = 440
    top = [(-2020,700),(-1700,790),(-250,905)]
    c.body(p, [(-2010,240),(-2120,330),(-2130,640),(-2020,700),(-1700,790),(-250,905),(1500,975),(1960,990),(2040,930),(2030,420),(1900,250)],
        [(-700,-2145),(700,-2145),(830,-2010),(D,-1100),(D,1800),(790,2050),(-790,2050),(-D,1800),(-D,-1100),(-830,-2010)],
        [(-790,235),(790,235),(D+10,335),(D+10,770),(730,1000),(-730,1000),(-D-10,770),(-D-10,335)], "Uzun kaputlu, kısa kuyruklu gövde")
    boxflare(c, p, R, 600, 740, 1020, (0, 45), 12)
    c.cabin(p, (720,-230,1880), 900, (530,330,1080), 1365, "Geriye çekilmiş kabin")
    hollow(p, (630,-60,1640), 850, (470,390,1010), 1315, [[(-60,985),(620,985),(620,1300),(330,1300)], [(715,985),(1320,985),(1010,1300),(715,1300)]], [(-560,1040),(560,1040),(455,1300),(-455,1300)], 1900, 900)
    windscreen(c, [(-635,955),(635,955),(495,1320),(-495,1320)], 400)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-760,-2240),(760,-2240),(945,-2060),(945,-1740),(-945,-1740),(-945,-2060)], 175, 220, note="Ön splitter"); k.box("skirt", 790, 975, -740, 740, 186, 245, True, "Yan etek")
    k.py("grille", [(-720,290),(-760,560),(760,560),(720,290)], -2150, -2000, note="Tam genişlikte ön ızgara"); k.py("rear_panel", [(-780,480),(-780,900),(780,900),(780,480)], 1990, 2052, note="Koyu arka panel")
    k.px("airbox", ccw([(-1500,800),(-1430,985),(-1300,1010),(-560,1010),(-420,900)]), -270, 270, note="Kaputtan çıkan hava kutusu")
    for y in (-1480, -1300, -1120): k.box("louver", 755, 930, y-50, y+50, 915, 1005, True, "Çamurluk ızgarası" if y == -1480 else "")
    k.box("side_exit", 838, 876, -660, -480, 335, 720, True, "Çamurluk arkası çıkış"); k.px("hood_vent", ccw([(-1050,842),(-600,878),(-600,904),(-1050,868)]), 400, 560, True, "Kaput havalandırması")
    lower(k, D, [(1890,236),(2020,415),(2035,500),(1990,500),(1880,320)], 740)
    diffuser(k, 680, 1660, 2120, 215, 410, (0, 220, 440, 640))
    k.px("wing_low", ccw([(1790,1440),(1820,1488),(2060,1520),(2065,1478)]), -905, 905, note="Yüksek arka kanat"); k.px("wing_top", ccw([(2080,1545),(2085,1590),(2260,1668),(2275,1632)]), -905, 905, note="İkinci kanat dilimi")
    k.px("wing_strut", ccw([(1640,930),(1830,1470),(1990,1490),(1930,940)]), 300, 334, True, "Kanat ayağı")
    endplates(p, [(1740,1330),(1770,1560),(2120,1700),(2300,1700),(2300,1330)], 905, 28)
    g = glowline(c, AQUA, 968, 986); g.box("grille_glow", -700, 700, -2166, -2140, 566, 588, note="Izgara üstünde ışık çizgisi"); g.box("wing_glow", -902, 902, 2268, 2288, 1634, 1658, note="Kanat dudağında ışık çizgisi")
    w = c.part("livery", "beyaz livre", WHITE)
    w.px("door_field", ccw([(-690,520),(-690,740),(120,740),(560,340),(250,340)]), D-4, D+18, True, "Kapıda keskin beyaz kama"); w.box("side_plate", D-4, D+26, 110, 560, 420, 760, True, "Numara plakası")
    ribbon(w, "hood_stripe", top, 300, 372, mir=True, note="Kaput şeritleri"); w.box("roof_stripe", 300, 390, 385, 1070, 1350, 1377, True, "Tavan şeritleri"); w.box("rear_plate", -195, 195, 2040, 2076, 640, 830, note="Arka numara plakası"); w.box("splitter_edge", -740, 740, -2254, -2230, 180, 216, note="Splitter kenarı"); w.px("end_block", ccw([(1800,1390),(1820,1530),(2230,1640),(2230,1390)]), 930, 944, True, "Uç levhada sponsor alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "22", 250, D+26, 335, 590); rear_no(n, "22", 145, 2076, 0, 735); roof_no(w, "22", 380, 1365, 730)
    mirror(c, WHITE, 680, 790, 965, 10, 110, 985, 1075)
    cage(c, 610, 870, 465, 1312, 900, (1560, 940)); driver(c, 270, 560, 1010, "#C9D2DE", VERM, WHITE, 150)
    s = c.part("stops", "stoplar", STOP)
    s.box("tail_bar", -780, 780, 2030, 2078, 858, 888, note="Boydan boya stop çizgisi"); s.py("tail_step", ccw([(560,858),(780,858),(780,640),(730,640),(700,800),(560,820)]), 2030, 2078, True, "Köşede inen stop")
    rainlight(c, -240, 240, 2056, 2092, 936, 964, .12); outlet(c, 430, 700, 440, 540, 1990, 2130); tow(c, 300, 2050, 610, (-560, -500, -2230, -2090, 240, 380))
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 470, 800, -2126, -1980, 610, 668, True, "Dar yatay far"); l.box("day_lamp", 800, 842, -1990, -1700, 610, 640, True, "Yana dönen gündüz ışığı")
    wheels(c, R, 320, 305, 5, WHITE); return c

def lowute():
    c = Car("lowute", "Alçak kasalı"); p = c.part("paint", "boyalı gövde", YEL); D = 850; R = 440
    c.body(p, [(-1960,250),(-2060,340),(-2090,650),(-1960,790),(-950,915),(420,950),(1950,1005),(2050,980),(2060,420),(1930,250)],
        [(-640,-2105),(640,-2105),(825,-1930),(D,-1000),(D,1900),(820,2065),(-820,2065),(-D,1900),(-D,-1000),(-825,-1930)],
        [(-790,240),(790,240),(D+10,340),(D+10,860),(780,1010),(-780,1010),(-D-10,860),(-D-10,340)], "Alçak, kasalı gövde")
    boxflare(c, p, R, 595, 735, 1015, (10, 10), 30)
    c.cabin(p, (735,-900,470), 905, (590,-380,240), 1420, "Öne çekilmiş dik kabin")
    hollow(p, (645,-700,380), 850, (530,-320,180), 1370, [[(-650,995),(60,995),(60,1350),(-340,1350)]], [(-560,1040),(560,1040),(490,1340),(-490,1340)], 520, 60)
    p.loft("bed_space", "xy(700)", box2(-655, 655, 560, 1960), "xy(1100)", box2(-655, 655, 560, 1960), note="Açık kasa boşluğu", cut=True)
    windscreen(c, [(-650,965),(650,965),(550,1375),(-550,1375)], -100)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-700,-2190),(700,-2190),(935,-2000),(935,-1740),(-935,-1740),(-935,-2000)], 180, 226, note="Ön splitter"); k.box("skirt", 790, 975, -740, 740, 190, 250, True, "Yan etek")
    k.py("grille", [(-620,300),(-700,540),(700,540),(620,300)], -2094, -1980, note="Ön hava girişi"); k.py("tailgate", [(-790,470),(-790,860),(790,860),(790,470)], 2010, 2076, note="Koyu kasa kapağı")
    k.box("bed_floor", -650, 650, 565, 1955, 695, 730, note="Kasa tabanı"); k.loft("cell", "xy(730)", box2(-420,420,800,1500), "xy(1010)", box2(-340,340,880,1420), note="Yakıt hücresi kapağı")
    for y in (-1440, -1260, -1080): k.box("louver", 775, 950, y-50, y+50, 920, 1006, True, "Çamurluk ızgarası" if y == -1440 else "")
    k.px("hood_vent", ccw([(-1640,836),(-1180,892),(-1180,918),(-1640,862)]), 130, 430, True, "Kaput havalandırması"); k.box("side_exit", 838, 876, -660, -520, 340, 760, True, "Çamurluk arkası çıkış")
    lower(k, D, [(1920,238),(2050,415),(2064,490),(2010,490),(1910,320)], 750)
    diffuser(k, 700, 1690, 2140, 218, 405, (110, 340, 560, 680))
    k.px("wing", ccw([(1700,1330),(1730,1380),(2140,1450),(2150,1405)]), -800, 800, note="Kasa üstü kanat"); p.px("sail", ccw([(560,960),(620,1010),(1560,1010),(1760,1480),(2190,1520),(2090,960)]), 800, 836, True, "Kasadan yükselen yan levha")
    p.px("roof_lip", ccw([(150,1400),(150,1428),(560,1470),(575,1440),(330,1370)]), -560, 560, note="Tavan arkası dudağı")
    m = cage(c, 640, 900, 520, 1368, 330, None); m.px("bed_stay", ccw([(500,1330),(500,1385),(560,1385),(1650,760),(1650,705),(1590,705)]), 470, 520, True, "Kasaya inen destek boruları")
    b = c.part("livery", "siyah livre", CARBON)
    b.px("door_wedge", ccw([(-690,340),(-120,340),(220,860),(-690,860)]), D-4, D+18, True, "Kapıda koyu kama"); ribbon(b, "hood_block", [(-1960,792),(-950,917)], -110, 110, note="Kaput ortası"); b.pz("roof_block", [(-570,-360),(570,-360),(570,-140),(-570,120)], 1405, 1432, note="Tavanda eğik koyu alan")
    b.px("sail_block", ccw([(1690,1100),(1790,1330),(1990,1350),(1890,1100)]), 830, 846, True, "Yan levhada eğik blok"); b.px("sail_block", ccw([(1960,1100),(2050,1300),(2110,1305),(2050,1100)]), 830, 846, True)
    g = glowline(c, "#FF7A00", 968, 986); g.box("wing_glow", -798, 798, 2140, 2160, 1412, 1438, note="Kanat dudağında ışık çizgisi"); g.box("bed_glow", 640, 662, 600, 1900, 960, 984, True, "Kasa kenarında ışık")
    w = c.part("plates", "beyaz plakalar", WHITE); slash(w, "door_plate", D+18, -590, -130, 430, 800, .2, note="Numara plakası"); w.box("rear_plate", -200, 200, 2066, 2098, 620, 820, note="Arka numara plakası"); slash(w, "door_slash", D+10, 220, 300, 350, 850, .65, note="Eğik beyaz şerit")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "64", 250, D+27, -322, 615); rear_no(n, "64", 150, 2098, 0, 720); roof_no(n, "64", 260, 1420, 30, -290)
    mirror(c, BLACK, 690, 800, 985, -620, -515, 1010, 1110)
    driver(c, 290, -110, 1050, "#E6EAF2", BLACK, YEL, 150)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 700, 800, 2050, 2100, 500, 930, True, "Dik köşe stopu"); s.box("tail_link", 420, 698, 2060, 2094, 896, 930, True, "Yatay stop ucu")
    rainlight(c, -34, 34, 2080, 2140, 1080, 1330, .15); k.box("rain_post", -26, 26, 1990, 2078, 1000, 1360, note="Yağmur ışığı direği")
    outlet(c, 330, 600, 440, 535, 1990, 2170); tow(c, -330, 2074, 560, (420, 480, -2170, -2040, 250, 390), STOP)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(330,640),(810,700),(810,745),(330,690)]), -2076, -1860, True, "Eğik ince far")
    wheels(c, R, 310, 295, 8, METAL); return c

def fastsedan():
    c = Car("fastsedan", "Akıcı sedan"); p = c.part("paint", "boyalı gövde", VIOLET); D = 850; R = 440
    top = [(-2060,560),(-1820,720),(-860,900)]
    c.body(p, [(-1990,235),(-2110,320),(-2130,500),(-2060,560),(-1820,720),(-860,900),(1500,985),(1930,1040),(2140,1120),(2165,1085),(2090,860),(2090,460),(1950,240)],
        [(-600,-2150),(600,-2150),(830,-1920),(D,-1000),(D,1880),(800,2175),(-800,2175),(-D,1880),(-D,-1000),(-830,-1920)],
        [(-790,230),(790,230),(D+10,330),(D+10,790),(740,1010),(740,1140),(-740,1140),(-740,1010),(-D-10,790),(-D-10,330)], "Ördek kuyruklu dört kapılı gövde")
    boxflare(c, p, R, 595, 740, 1005, (5, 35), 40)
    c.cabin(p, (730,-800,2010), 905, (540,-190,700), 1405, "Kuyruğa akan uzun kabin")
    hollow(p, (640,-590,1780), 855, (480,-130,640), 1355, [[(-560,990),(170,990),(170,1340),(-150,1340)], [(265,990),(860,990),(720,1340),(265,1340)], [(950,990),(1290,990),(880,1250),(870,1250)]], None, 0, 0)
    windscreen(c, [(-645,960),(645,960),(505,1360),(-505,1360)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-660,-2250),(660,-2250),(945,-2010),(945,-1740),(-945,-1740),(-945,-2010)], 172, 214, note="Ön splitter"); k.box("skirt", 790, 965, -740, 740, 184, 244, True, "Yan etek")
    k.py("grille", [(-640,280),(-520,470),(520,470),(640,280)], -2138, -2020, note="Ön hava girişi"); k.py("rear_panel", [(-795,470),(-795,870),(795,870),(795,470)], 2050, 2116, note="Koyu arka panel")
    for y in (-1430, -1200): k.box("louver", 770, 945, y-62, y+62, 915, 1004, True, "Çamurluk ızgarası" if y < -1300 else "")
    k.px("hood_vent", ccw([(-1500,776),(-1080,858),(-1080,884),(-1500,802)]), 250, 520, True, "Kaput havalandırması"); k.box("side_exit", 838, 876, -660, -520, 335, 740, True, "Çamurluk arkası çıkış")
    # arka cam panjuru: tavandan kuyruğa inen basamaklar
    for i in range(6): y = 790+i*190; z = 1405-(y-700)*.3817; k.px("glass_slat", ccw([(y,z-40),(y+10,z+30),(y+140,z+2),(y+140,z-70)]), -(505-i*0), 505, note="Arka cam panjuru" if i == 0 else "")
    k.px("roof_fin", ccw([(150,1395),(420,1560),(760,1570),(1960,1090),(1960,1000),(720,1390)]), -13, 13, note="Tavandan kuyruğa sırt yüzgeci")
    lower(k, D, [(1940,234),(2085,455),(2085,520),(2050,520),(1930,310)], 760)
    diffuser(k, 720, 1740, 2210, 212, 430, (0, 180, 360, 540, 690), "Geniş difüzör")
    k.px("tail_wing", ccw([(1880,1185),(1910,1230),(2260,1330),(2270,1290)]), -880, 880, note="Kuyruk üstü alçak kanat"); k.px("wing_strut", ccw([(1880,1040),(1960,1220),(2060,1240),(2060,1080)]), 520, 550, True, "Kısa kanat ayağı"); endplates(p, [(1850,1080),(1860,1230),(2290,1380),(2290,1080)], 880, 26)
    g = glowline(c, LIME, 958, 976); g.box("tail_glow", -878, 878, 2264, 2284, 1298, 1324, note="Kanat dudağında ışık çizgisi"); g.box("nose_glow", -560, 560, -2146, -2120, 484, 504, note="Burunda ışık çizgisi")
    w = c.part("livery", "beyaz livre", WHITE)
    w.px("side_arrow", ccw([(-700,360),(-560,360),(20,790),(-260,790)]), D-4, D+18, True, "Yanda keskin beyaz bant"); w.px("side_arrow", ccw([(-440,360),(-360,360),(220,790),(140,790)]), D-4, D+18, True); slash(w, "door_plate", D+18, 230, 610, 400, 760, .1, note="Numara plakası")
    ribbon(w, "hood_stripe", top, 90, 210, mir=True, note="Kaput çift şeridi"); w.box("roof_stripe", 90, 210, -180, 700, 1390, 1417, True, "Tavan çift şeridi"); w.box("rear_plate", -200, 200, 2104, 2140, 620, 810, note="Arka numara plakası"); w.px("end_block", ccw([(1910,1130),(1920,1210),(2230,1310),(2230,1130)]), 904, 918, True, "Uç levhada sponsor bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "13", 240, D+27, 435, 580); rear_no(n, "13", 145, 2140, 0, 715)
    mirror(c, WHITE, 690, 790, 965, -560, -455, 985, 1080)
    cage(c, 630, 880, 475, 1352, 560, None); driver(c, 285, 40, 1060, "#23262E", LIME, BLACK, 150)
    s = c.part("stops", "stoplar", STOP); s.py("tail_wrap", ccw([(300,850),(790,850),(790,780),(690,780),(640,810),(300,810)]), 2100, 2146, True, "Köşeye kalınlaşan stop"); s.box("tail_edge", 760, 800, 2096, 2140, 560, 778, True, "Dik stop ucu")
    rainlight(c, -32, 32, 2180, 2238, 450, 590); outlet(c, 420, 700, 440, 535, 2040, 2210); tow(c, 310, 2114, 625, (-560, -500, -2235, -2090, 230, 370))
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(390,560),(780,640),(780,690),(560,640)]), -2090, -1820, True, "Bıçak far")
    wheels(c, R, 310, 305, 10, SILVER); return c

def twinhyper():
    c = Car("twinhyper", "Çift gövdeli hiper"); p = c.part("paint", "boyalı gövde", PEARL); D = 850; R = 440
    top = [(-2130,420),(-1750,585),(-820,790),(-420,850)]
    c.body(p, [(-2020,215),(-2160,280),(-2140,415),(-1750,585),(-820,790),(-420,850),(700,900),(1700,850),(2180,760),(2200,640),(2120,480),(1950,330),(1800,220)],
        [(-520,-2170),(520,-2170),(850,-1880),(870,-950),(840,-300),(760,380),(470,900),(330,1700),(250,2210),(-250,2210),(-330,1700),(-470,900),(-760,380),(-840,-300),(-870,-950),(-850,-1880)],
        [(-800,210),(800,210),(880,310),(880,680),(700,905),(-700,905),(-880,680),(-880,310)], "Arkada incelen orta gövde")
    p.px("pontoon", ccw([(780,235),(840,560),(1010,900),(1620,900),(2080,790),(2120,520),(1960,235)]), 690, 985, True, "Ayrı arka teker gövdesi")
    boxflare(c, p, R, 595, 690, 1010, (-20, 45), 24)
    c.cabin(p, (640,-720,1100), 800, (400,-90,420), 1235, "Damla kabin")
    hollow(p, (555,-490,900), 760, (335,-40,370), 1185, [[(-450,880),(700,880),(400,1175),(0,1175)]], None, 0, 0)
    windscreen(c, [(-560,850),(560,850),(365,1196),(-365,1196)], -30)
    p.px("engine_cover", ccw([(350,900),(350,1232),(520,1232),(1500,1000),(2160,830),(2160,740)]), -210, 210, note="İnce motor kapağı")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-560,-2290),(560,-2290),(965,-2010),(965,-1735),(-965,-1735),(-965,-2010)], 160, 202, note="Ön splitter"); k.box("skirt", 780, 975, -740, 720, 172, 236, True, "Yan etek")
    k.py("grille", [(-500,245),(500,245),(400,370),(-400,370)], -2156, -2030, note="Ön hava girişi"); k.py("tail_cap", ccw([(-225,560),(-225,800),(225,800),(225,560)]), 2170, 2212, note="Koyu kuyruk ucu"); k.box("tunnel_floor", -700, 700, 760, 2060, 215, 262, note="Gövdeler arası taban")
    for z in (430, 640): k.box("arm", 225, 720, 1255+z//8, 1330+z//8, z, z+52, True, "Açıkta duran salıncak" if z == 430 else "")
    k.px("pod_intake", ccw([(782,300),(850,560),(960,770),(1000,770),(1000,300)]), 720, 955, True, "Arka gövde hava girişi");
    for i in range(3): k.box("pod_vent", 712, 890, 2070, 2126, 560+i*72, 592+i*72, True, "Arka gövde hava çıkışı" if i == 0 else "")
    for y in (-1440, -1300, -1160): k.box("louver", 735, 935, y-42, y+42, 865, 975, True, "Çamurluk ızgarası" if y == -1440 else "")
    for i in range(4): y = 720+i*230; z = 1232-(y-520)*.237; k.px("engine_slot", ccw([(y,z-60),(y,z+16),(y+110,z-10),(y+110,z-90)]), -150, 150, note="Motor kapağı yarıkları" if i == 0 else "")
    k.box("side_low", 800, 890, -760, 700, 228, 340, True, "Koyu alt gövde"); k.px("side_mouth", ccw([(330,380),(560,640),(760,640),(760,380)]), 560, 800, True, "Yan hava kanalı")
    diffuser(k, 690, 1760, 2250, 205, 420, (0, 200, 420, 640), "Tünel difüzörü")
    k.px("bridge_wing", ccw([(1900,1215),(1930,1262),(2290,1330),(2300,1288)]), -985, 985, note="İki gövdeyi bağlayan kanat"); k.px("pod_strut", ccw([(1650,880),(1920,1240),(2110,1280),(2040,780)]), 830, 866, True, "Kanadı taşıyan yüzgeç"); k.px("spine", ccw([(900,1140),(1700,1500),(2150,1520),(2100,800),(1500,980)]), -14, 14, note="Orta sırt yüzgeci")
    b = c.part("buttress", "köprü destekler", PEARL)
    b.loft("buttress", "xz(-420)", box2(330, 420, 1130, 1225), "xz(-1250)", box2(700, 790, 930, 1010), True, "Tavandan arka gövdeye köprü")
    g = glowline(c, GREEN, 968, 986, y1=700); g.box("wing_glow", -983, 983, 2290, 2310, 1294, 1320, note="Kanat dudağında ışık çizgisi"); g.box("pod_glow", 676, 692, 1000, 2060, 700, 724, True, "Gövdeler arası ışık çizgisi")
    w = c.part("livery", "siyah livre", CARBON)
    ribbon(w, "nose_stripe", top, 150, 420, mir=True, note="Burunda geniş koyu şeritler"); w.px("door_wedge", ccw([(-700,360),(-300,360),(60,700),(-700,700)]), 846, 892, True, "Kapıda koyu kama"); w.px("pod_block", ccw([(1690,560),(1830,840),(1960,810),(1840,560)]), 980, 1000, True, "Arka gövdede eğik blok"); w.box("roof_block", -150, 150, -70, 400, 1222, 1248, note="Tavan bandı")
    a = c.part("plates", "sarı plakalar", YELLOW); slash(a, "door_plate", 886, -620, -210, 380, 670, .2, note="Numara plakası"); a.box("rear_plate", -190, 190, 2195, 2232, 600, 770, note="Arka numara plakası"); a.box("splitter_edge", -540, 540, -2304, -2280, 165, 198, note="Splitter kenarı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "88", 215, 895, -385, 525); rear_no(n, "88", 125, 2232, 0, 685)
    mirror(c, GREEN, 560, 730, 915, -450, -360, 880, 965)
    cage(c, 520, 800, 330, 1182, 320, None); driver(c, 0, 10, 890, "#E6EAF2", BLACK, GREEN, 145)
    s = c.part("stops", "stoplar", STOP); s.py("pod_stop", ccw([(915,470),(975,470),(975,800),(915,760)]), 2070, 2140, True, "Dış kenarda dik stop"); s.box("wing_stop", -520, 520, 2270, 2306, 1255, 1280, note="Kanat altında ince stop")
    rainlight(c, -26, 26, 2140, 2176, 1000, 1420); outlet(c, 730, 930, 430, 520, 2060, 2200); tow(c, 0, 2222, 540, (380, 440, -2270, -2120, 210, 330))
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(470,440),(800,540),(800,585),(470,490)]), -2070, -1700, True, "Bıçak far")
    wheels(c, R, 320, 305, 7, GOLD); return c

ALL = [lightwedge, longnose, lowute, fastsedan, twinhyper]
