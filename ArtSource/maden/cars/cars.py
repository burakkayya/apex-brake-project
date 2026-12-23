"""Maden araçları: açık ocakta yarışan beş araç. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Siluetler: tavanından kuyruğuna eğik payandalar inen pikap, gövdesi borudan açık buggy, basık camlı kare 4x4, sırtında bıçak yüzgeç taşıyan köşeli coupe, kasası rüzgâr teknesi olan kısa damperli.
Yarış donanımı işlevleri (kafes, sürücü, numara, difüzör, egzoz) öteki yarış dünyalarıyla ortaktır; gövdelerin hepsi bu dünyaya özgüdür.
Arka ve ön yüz okunmasın diye: egzoz yanda ya da tek dikdörtgen çıkıştır, plaka egzoz çizgisinin üstündedir, yuvarlak far yoktur."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
AMBER, BLUE, CREAM, GARNET, MALACHITE = "#F2A81D", "#3C8DAD", "#EFE4CC", "#A8173F", "#12784F"
UMBER, SAND, WHITE, YELLOW, ORANGE, SKY = "#5A3A28", "#D9C2A0", "#F4F2EA", "#FFC928", "#EE6A1F", "#8FC4D8"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, GOLD = "#23262E", "#3A404B", "#1E2A40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#C99A3C"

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
def tube(p, n, pts, t, x0, x1, mir=False, note=""):
    """YZ düzleminde kırık çizgi boyunca kare boru; köşeler gönyelidir."""
    N = []
    for (a, b), (c, d) in zip(pts, pts[1:]): l = math.hypot(c-a, d-b); N.append((-(d-b)/l, (c-a)/l))
    o = []
    for i, (y, z) in enumerate(pts):
        a, b = N[max(i-1, 0)], N[min(i, len(N)-1)]; m = (a[0]+b[0], a[1]+b[1]); k = 2/(m[0]**2+m[1]**2); o.append((m[0]*k*t/2, m[1]*k*t/2))
    p.px(n, ccw([(y+u, z+v) for (y, z), (u, v) in zip(pts, o)]+[(y-u, z-v) for (y, z), (u, v) in list(zip(pts, o))[::-1]]), x0, x1, mir, note)
def arch(p, n, y, z, r, t, a0, a1, k, x0, x1, note=""):
    """Tekeri saran açık çamurluk; açılar derece, 90 = tepe."""
    q = lambda R: [(y+R*math.cos(math.radians(a0+(a1-a0)*i/k)), z+R*math.sin(math.radians(a0+(a1-a0)*i/k))) for i in range(k+1)]
    p.px(n, ccw(q(r)+q(r+t)[::-1]), x0, x1, True, note)
def tailgate_no(p, text, h, y, z, up=14):
    for i, q in enumerate(digits(text, h)): p.py("tail_number", ccw([(-u, z+v) for u, v in q]), y-10, y+up, note="Arka kapakta iri numara" if i == 0 else "")

def quarrypickup():
    c = Car("quarrypickup", "Maden pikabı"); p = c.part("paint", "boyalı gövde", AMBER); D = 845; R = 465
    hood = [(-1990,820),(-1010,950)]
    c.body(p, [(-1960,270),(-2070,370),(-2085,700)]+hood+[(640,1000),(2000,1000),(2070,950),(2080,480),(1960,270)],
        [(-680,-2110),(680,-2110),(D,-1900),(D,1960),(800,2100),(-800,2100),(-D,1960),(-D,-1900)],
        [(-780,260),(780,260),(D+10,360),(D+10,880),(760,1020),(-760,1020),(-D-10,880),(-D-10,360)], "Uzun kuyruklu pikap gövdesi")
    p.loft("bed", "xy(800)", box2(-590,590,760,1930), "xy(1200)", box2(-600,600,750,1940), note="Alçak kasa boşluğu", cut=True)
    boxflare(c, p, R, 610, 720, 1030, (-5, 35), 42)
    c.cabin(p, (735,-930,620), 945, (590,-390,330), 1470, "Tek sıra kısa kabin")
    hollow(p, (640,-730,530), 900, (530,-325,280), 1418, [[(-700,1035),(400,1035),(290,1405),(-350,1405)]], [(-540,1080),(540,1080),(480,1400),(-480,1400)], 900, 150)
    windscreen(c, [(-650,1000),(650,1000),(550,1425),(-550,1425)], -200)
    # tavandan kuyruğa inen eğik payandalar
    for s in (-1, 1): p.loft("buttress", "xy(980)", box2(*sorted((s*640, s*745)), 430, 1980), "xy(1462)", box2(*sorted((s*520, s*588)), 200, 470), note="Tavandan kuyruğa inen payanda" if s < 0 else "")
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-700,-2230),(700,-2230),(975,-2010),(975,-1780),(-975,-1780),(-975,-2010)], 185, 235, note="Ön splitter"); k.box("skirt", 795, 990, -700, 700, 200, 268, True, "Yan etek")
    k.py("grille", ccw([(-700,340),(-700,560),(-560,700),(560,700),(700,560),(700,340)]), -2098, -1990, note="Büyük köşeli hava girişi")
    k.box("roof_panel", -470, 470, -350, 290, 1462, 1482, note="Siyah tavan"); k.box("roof_vent", -170, 170, -330, -60, 1475, 1550, note="Tavan hava girişi")
    k.box("bed_floor", -585, 585, 765, 1925, 802, 830, note="Kasa tabanı")
    for y in (-1450, -1300, -1150): k.box("louver", 790, 970, y-42, y+42, 1010, 1046, True, "Çamurluk ızgarası" if y == -1450 else "")
    ribbon(k, "hood_vent", [(-1700,859),(-1290,913)], -330, 330, 14, note="Kaput soğutma çıkışı")
    k.box("rear_panel", -790, 790, 2060, 2104, 400, 640, note="Kasa altı koyu bant")
    lower(k, D, [(1930,255),(2070,400),(2104,470),(2040,500),(1910,330)], 770, y0=-690, y1=690, z1=380, sill=255); diffuser(k, 700, 1720, 2200, 225, 400, (110, 340, 570))
    # kuyruk kanadı: payandaların bittiği yerde, alçak ve geniş
    k.px("wing", ccw([(1740,1300),(1770,1352),(2230,1440),(2246,1396)]), -935, 935, note="Kuyruk kanadı"); p.px("wing_post", ccw([(1760,980),(1830,1330),(2030,1360),(1980,980)]), 640, 700, True, "Kanat ayağı")
    endplates(p, [(1690,1220),(1690,1400),(2290,1520),(2290,1290),(2180,1220)], 933, 30)
    # kasada yatan radyatör ve dönen pervane
    m = c.part("cooler", "kasadaki radyatör", CARBON); m.box("core", -470, 470, 900, 1620, 826, 960, note="Yatık yarış radyatörü"); g = c.part("cooler_frame", "radyatör çerçevesi", BLUE)
    for y0, y1 in ((860, 920), (1600, 1660)): g.box("cooler_rail", -520, 520, y0, y1, 826, 985, note="Mavi radyatör çerçevesi" if y0 < 900 else "")
    g.box("cooler_side", 460, 520, 915, 1605, 828, 983, True); g.box("fan_bridge", -465, 465, 1235, 1285, 962, 980, note="Pervane taşıyıcısı")
    f = c.part("fan", "pervane", SILVER)
    for i in range(3): a = math.pi*i/3; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); f.pz("blade", ccw([(round(L*u[0]+W*v[0], 1), round(1260+L*u[1]+W*v[1], 1)) for L, W in ((-300, -58), (300, -34), (300, 58), (-300, 34))]), 984+i*5, 1004+i*5, note="Pervane kanadı" if i == 0 else "")
    c.move("cooler_fan", ["fan"], "spin", (0, 1260, 995), (0, 0, 1), 900)
    w = c.part("livery", "beyaz livre", WHITE); w.box("tail_plate", -470, 470, 2074, 2100, 668, 905, note="Kasa kapağında beyaz alan"); slash(w, "door_plate", D+10, -430, 130, 400, 830, .2, note="Numara plakası"); w.box("end_sponsor", 960, 976, 1900, 2180, 1300, 1400, True, "Uç levha bloğu"); ribbon(w, "nose_band", [(-1985,820),(-1800,845)], -640, 640, 12, note="Burun bandı")
    b = c.part("stripes", "mavi livre", BLUE); [slash(b, "side_slash", D+10, y, y+w0, 400, 830, .6, note="Keskin mavi şeritler" if y < 250 else "") for y, w0 in ((220, 150), (420, 70))]; ribbon(b, "hood_side", hood, 440, 620, mir=True, note="Kaput şeritleri"); b.box("gurney", -930, 930, 2226, 2256, 1418, 1482, note="Kanat dudağı"); b.box("splitter_edge", -690, 690, -2246, -2220, 190, 230, note="Splitter kenarı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "24", 285, D+18, -105, 615); tailgate_no(n, "24", 185, 2100, 787); roof = c.part("roof_no", "tavan numarası", WHITE)
    for i, q in enumerate(digits("24", 250)): roof.pz("roof_number", ccw([(-u, 125-v) for u, v in q]), 1476, 1496, note="Tavan numarası" if i == 0 else "")
    mirror(c, BLUE, 690, 790, 990, -700, -590, 1040, 1140); cage(c, 630, 930, 525, 1408, 330, None, color=SILVER); driver(c, 290, -60, 1080, "#2B3040", BLUE, WHITE, 150)
    s = c.part("stops", "stoplar", STOP); s.box("tail_strip", -795, 795, 2066, 2108, 925, 955, note="Kapak üstünde ince stop çizgisi"); s.box("tail_lamp", 690, 795, 2066, 2112, 690, 900, True, "Dış köşede dik stop")
    outlet(c, 380, 640, 455, 555, 2000, 2215); tow(c, -500, 2104, 520, (520, 585, -2230, -2070, 240, 380), YELLOW); flaps(c, BLACK, 740, 990, 1815, 150, 500)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ccw([(730,600),(835,600),(835,760),(690,760)]), -2060, -1890, True, "Köşede kesik far"); l.box("roof_bar", -420, 420, -420, -360, 1440, 1490, note="Tavan ışık çubuğu")
    wheels(c, R, 340, 300, 6, SILVER); return c

def pitbuggy():
    c = Car("pitbuggy", "Ocak buggy'si"); p = c.part("paint", "boyalı gövde", BLUE); R = 465
    c.body(p, [(-1960,300),(-2090,400),(-2080,520),(-1900,640),(-1000,830),(-560,900),(760,900),(800,560),(760,300)],
        [(-300,-2110),(300,-2110),(560,-1000),(620,-560),(620,790),(-620,790),(-620,-560),(-560,-1000)],
        [(-560,290),(560,290),(630,380),(630,780),(500,960),(-500,960),(-630,780),(-630,380)], "Dar, sivri burunlu tekne gövde")
    c.cab = ((560,-620,760), 880, (480,-150,560), 1500)
    p.loft("cockpit", "xy(560)", box2(-500,500,-420,700), "xy(1000)", box2(-520,520,-440,720), note="Açık kokpit", cut=True)
    for y, x0 in ((-1300, 690), (1300, 690)): arch(p, "fender", y, R, R+50, 42, 158, 12, 5, x0, 1015, "Tekeri saran açık çamurluk" if y < 0 else "")
    p.box("roof_plate", -470, 470, -60, 610, 1528, 1556, note="Tek parça tavan levhası")
    p.px("side_pod", ccw([(-420,330),(-380,640),(560,760),(720,760),(720,330)]), 600, 900, True, "Yan radyatör kutusu")
    f = c.part("tubes", "boru şasi", CREAM)
    tube(f, "cage_side", [(-600,860),(-70,1495),(640,1510),(1180,1020),(1930,900)], 52, 455, 507, True, "Burundan kuyruğa inen kafes borusu"); tube(f, "main_hoop", [(660,880),(560,1500)], 50, 455, 505, True); tube(f, "rear_low", [(740,420),(1930,470)], 56, 400, 456, True, "Arka alt boru"); tube(f, "rear_post", [(1900,470),(1900,900)], 52, 402, 454, True)
    for i, (y, z) in enumerate(((-96, 1470), (586, 1482), (1154, 994), (1880, 880))): f.box("cross_tube", -460, 460, y, y+50, z, z+50, note="Ara boru" if i == 0 else "")
    f.py("hoop_brace", ccw([(-440,900),(-380,900),(440,1480),(380,1480)]), 590, 636, note="Çapraz destek"); f.box("front_loop", 250, 300, -2170, -2050, 480, 530, True, "Ön boru tampon"); f.box("front_bar", -420, 420, -2210, -2160, 478, 532)
    # açıkta süspansiyon kolları ve amortisörler
    a = c.part("arms", "süspansiyon kolları", CARBON)
    for y in (-1300, 1300):
        for dy, z in ((-190, 430), (130, 430), (-40, 610)): a.box("arm", 380, 730, y+dy, y+dy+56, z, z+44, True, "Salıncak kolu" if y < 0 and dy < -100 else "")
        a.box("fender_stay", 640, 720, y-30, y+30, 610, 985, True, "Çamurluk ayağı" if y < 0 else "")
    d = c.part("springs", "yaylar", YELLOW)
    for y, x0, z0, x1, z1 in ((-1250, 640, 560, 470, 960), (1330, 640, 560, 470, 1040)):
        for s in (-1, 1): d.loft("spring", f"xy({z0})", box2(s*x0-55, s*x0+55, y-55, y+55), f"xy({z1})", box2(s*x1-55, s*x1+55, y-55, y+55), note="Uzun stroklu yay" if s < 0 and y < 0 else "")
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-560,-2160),(560,-2160),(700,-1960),(700,-1800),(-700,-1800),(-700,-1960)], 215, 258, note="Ön kızak ve splitter"); k.box("belly", -600, 600, -1000, 760, 238, 306, note="Alt kızak"); k.box("belly_rear", -470, 470, 740, 1980, 330, 392, note="Arka kızak")
    k.box("pod_mouth", 640, 870, -428, -380, 380, 640, True, "Yan radyatör ağzı"); k.px("pod_slat", ccw([(100,400),(160,400),(300,690),(240,690)]), 890, 912, True, "Yan ızgara"); k.px("pod_slat", ccw([(280,400),(340,400),(480,700),(420,700)]), 890, 912, True)
    k.box("firewall", -480, 480, 700, 735, 560, 1250, note="Motor bölme duvarı"); diffuser(k, 420, 1700, 2120, 240, 400, (0, 200, 390))
    # tavanın üstünden geriye uzanan kanat
    k.px("wing", ccw([(900,1640),(930,1695),(1440,1770),(1458,1726)]), -900, 900, note="Tavan arkasında yüksek kanat"); k.px("wing_leg", ccw([(560,1540),(640,1560),(1180,1720),(1180,1670),(700,1500)]), 460, 500, True, "Kanat ayağı"); endplates(p, [(850,1560),(850,1730),(1500,1840),(1500,1640),(1380,1560)], 898, 28)
    e = c.part("engine", "açıkta motor", METAL); e.box("engine_block", -300, 300, 800, 1440, 470, 900, note="Açıkta duran motor"); e.box("cam_cover", 80, 260, 840, 1400, 895, 965, True, "Üst kapaklar"); e.box("gearbox", -200, 200, 1435, 1780, 480, 760, note="Şanzıman")
    q = c.part("intake", "emme kutusu", ORANGE); q.loft("airbox", "xy(890)", box2(-70,70,880,1360), "xy(1120)", box2(-150,150,860,1380), note="Turuncu emme kutusu")
    c.move("engine_shake", ["engine", "intake"], "slide", (0, 1100, 700), (1, 0, 0), 7, 9)
    r = c.part("radiator", "arka radyatör", CARBON); r.px("radiator", ccw([(1540,985),(1620,970),(1820,1250),(1740,1265)]), -430, 430, note="Eğik arka radyatör")
    r.box("radiator_leg", 330, 380, 1600, 1650, 890, 1000, True)
    w = c.part("livery", "beyaz livre", WHITE); w.box("roof_field", -300, 300, 10, 545, 1546, 1572, note="Tavan numara alanı"); w.box("rear_plate", -230, 230, 1936, 1962, 540, 730, note="Arka numara alanı"); w.box("plate_mount", 160, 220, 1900, 1940, 560, 700, True); ribbon(w, "nose_stripe", [(-1890,642),(-1000,830),(-580,897)], -110, 110, 13, note="Burun şeridi"); slash(w, "pod_plate", 900, -250, 60, 380, 620, .15, note="Yan numara alanı"); w.box("end_sponsor", 922, 936, 1100, 1420, 1650, 1740, True, "Uç levha bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "81", 185, 909, -78, 500); roof_no(n, "81", 370, 1572, 278); rear_no(n, "81", 140, 1962, 0, 635)
    y = c.part("accent", "sarı bloklar", YELLOW); y.box("gurney", -896, 896, 1436, 1466, 1746, 1812, note="Kanat dudağı"); y.box("radiator_top", -430, 430, 1735, 1835, 1252, 1290, note="Radyatör üst kirişi"); y.box("splitter_edge", -550, 550, -2176, -2150, 218, 254, note="Splitter kenarı"); y.px("nose_side", ccw([(-1500,480),(-900,480),(-700,700),(-1100,700)]), 380, 632, True, "Burun yan bloğu")
    mirror(c, YELLOW, 500, 640, 820, -330, -230, 1120, 1210)
    driver(c, 0, 230, 1060, CREAM, YELLOW, BLACK, 155)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 780, 1000, 1800, 1868, 500, 566, True, "Çamurluk ucunda yatay stop"); s.box("third_stop", -240, 240, 1922, 1950, 885, 922, note="Üçüncü stop"); a.box("lamp_stay", 400, 800, 1810, 1856, 512, 554, True, "Stop taşıyıcısı")
    outlet(c, 270, 400, 760, 860, 1500, 2060); tow(c, -330, 1962, 440, None, ORANGE)
    l = c.part("lamps", "farlar", LAMP); l.box("nose_lamp", -240, 240, -2130, -2060, 560, 610, note="Tek parça burun ışığı") ; l.box("roof_bar", -380, 380, -150, -100, 1530, 1590, note="Tavan ışık çubuğu"); a.box("roof_bar_foot", 300, 340, -110, -50, 1500, 1545, True)
    wheels(c, R, 340, 275, 5, CREAM); return c

def heavy4x4():
    c = Car("heavy4x4", "Ağır 4x4"); p = c.part("paint", "boyalı gövde", CREAM); D = 855; R = 470
    hood = [(-1930,960),(-860,1040)]
    c.body(p, [(-1940,350),(-2030,450),(-2050,880)]+hood+[(1980,1090),(2050,1040),(2050,470),(1940,350)],
        [(-740,-2060),(740,-2060),(D,-1930),(D,1960),(810,2060),(-810,2060),(-D,1960),(-D,-1930)],
        [(-790,340),(790,340),(D+10,440),(D+10,960),(790,1110),(-790,1110),(-D-10,960),(-D-10,440)], "Kare burunlu, yüksek gövde")
    boxflare(c, p, R, 625, 730, 1045, (25, 45), 30, 330)
    c.cabin(p, (760,-840,1960), 1030, (650,-470,1720), 1500, "Basık camlı uzun kabin")
    hollow(p, (670,-680,1850), 990, (590,-410,1660), 1450, [[(-650,1130),(120,1130),(120,1440),(-400,1440)], [(230,1130),(980,1130),(980,1440),(230,1440)]], [(-580,1160),(580,1160),(530,1430),(-530,1430)], 2100, 1500)
    windscreen(c, [(-680,1085),(680,1085),(600,1452),(-600,1452)], 0)
    p.loft("power_bulge", "xy(930)", box2(-430,430,-1880,-820), "xy(1105)", box2(-330,330,-1560,-880), note="Kaput çıkıntısı")
    u = c.part("lower_band", "koyu kahve alt gövde", UMBER); u.box("side_band", 800, D+15, -760, 760, 380, 620, True, "Kahverengi alt yarı"); u.py("tail_band", [(-812,480),(-812,745),(812,745),(812,480)], 2010, 2068, note="Arkada kahverengi bant"); u.py("nose_band", [(-790,460),(-790,640),(790,640),(790,460)], -2062, -1960, note="Önde kahverengi bant"); ribbon(u, "hood_top", [(-1545,1080),(-890,1085)], -290, 290, 28, note="Mat kaput paneli")
    [u.box("roof_rib", x-32, x+32, -380, 1600, 1490, 1524, note="Tavan nervürü" if x < -400 else "") for x in (-520, 520)]
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-760,-2190),(760,-2190),(980,-2010),(980,-1800),(-980,-1800),(-980,-2010)], 260, 316, note="Ön splitter"); k.px("skid", ccw([(-2120,300),(-2070,300),(-1950,440),(-2030,470)]), -420, 420, note="Ön kızak")
    k.py("grille", ccw([(-650,670),(650,670),(600,860),(-600,860)]), -2074, -1980, note="Yatay ızgara"); k.box("scoop_mouth", -270, 270, -1600, -1530, 1020, 1090, note="Kaput hava girişi")
    k.box("skirt", 800, 1010, -690, 690, 270, 345, True, "Yan basamaklı etek"); k.box("rear_low", -800, 800, 2000, 2064, 395, 490, note="Koyu arka tampon"); diffuser(k, 720, 1740, 2180, 290, 440, (120, 370, 620))
    for y in (-1470, -1300, -1130): k.box("louver", 800, 985, y-45, y+45, 1070, 1096, True, "Çamurluk ızgarası" if y == -1470 else "")
    # tavan ucundan taşan üç kanatçıklı spoyler
    k.px("wing", ccw([(1560,1560),(1590,1612),(2190,1700),(2208,1655)]), -800, 800, note="Tavan ucu kanadı"); k.px("wing_fin", ccw([(1500,1495),(1560,1590),(2060,1660),(1900,1500),(1720,1480)]), 330, 356, True, "Kanat altı kanatçığı"); k.box("wing_fin", -13, 13, 1620, 1760, 1495, 1620)
    endplates(p, [(1500,1480),(1500,1640),(2240,1760),(2240,1580),(2020,1480)], 797, 30)
    # dış kafes: kaputtan tavana
    o = c.part("exo", "dış kafes", ORANGE); tube(o, "exo_front", [(-1250,1080),(-880,1190),(-430,1540),(300,1545)], 50, 668, 716, True, "Kaputtan tavana uzanan dış boru"); o.box("exo_cross", -670, 670, -455, -405, 1512, 1562, note="Ön tavan borusu"); o.box("exo_foot", 672, 712, 250, 298, 1300, 1530, True)
    slash(o, "door_flash", D+15, 330, 420, 620, 900, .8, note="Eğik turuncu şerit"); slash(o, "door_flash", D+15, 500, 540, 620, 900, .8); o.box("band_line", 852, D+20, -760, 760, 612, 640, True, "Alt yarının turuncu sınırı"); o.box("tail_line", -812, 812, 2040, 2076, 745, 772, note="Arkada turuncu çizgi"); o.box("gurney", -798, 798, 2184, 2214, 1676, 1740, note="Kanat dudağı"); o.box("splitter_edge", -740, 740, -2206, -2180, 266, 312, note="Splitter kenarı")
    w = c.part("plate", "numara alanları", WHITE); slash(w, "door_plate", D+17, -420, 150, 430, 900, .12, note="Numara plakası"); w.box("rear_plate", -270, 270, 2056, 2084, 520, 720, note="Arka numara alanı"); w.box("roof_field", -380, 380, 150, 900, 1492, 1516, note="Tavan numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "40", 320, D+25, -110, 665); rear_no(n, "40", 150, 2084, 0, 620); roof_no(n, "40", 540, 1516, 525)
    # boydan boya oluklu arka kapak; mandal bir yandadır
    k.box("gate_field", -640, 640, 2036, 2062, 800, 1010, note="Koyu arka kapak"); [u.box("gate_rib", -610, 610, 2050, 2082, z, z+36, note="Kapak oluğu" if z < 830 else "") for z in (824, 888, 952)]; o.box("gate_latch", 430, 520, 2070, 2098, 870, 942, note="Turuncu kapak mandalı")
    k.box("cargo_cover", -575, 575, 760, 1790, 985, 1125, note="Koyu bagaj örtüsü")
    mirror(c, ORANGE, 720, 820, 1030, -640, -520, 1130, 1240); cage(c, 660, 1000, 575, 1445, 560, None, color=METAL); driver(c, 310, 60, 1130, "#2B3040", ORANGE, CREAM, 155)
    s = c.part("stops", "stoplar", STOP); s.py("tail_lamp", ccw([(660,800),(815,800),(815,1020),(760,1020),(760,860),(660,860)]), 2030, 2076, True, "Köşeli L stop"); s.box("third_stop", -300, 300, 2150, 2184, 1636, 1662, note="Kanat altında üçüncü stop")
    q = c.part("pipes", "yan egzoz", METAL); q.box("side_pipe", 1000, 1080, 80, 700, 286, 366, note="Sağ etekte yan egzoz"); x = c.part("bores", "egzoz içi", BLACK); x.box("pipe_mouth", 1014, 1066, 690, 708, 300, 352, note="Çıkış ağzı")
    tow(c, 560, 2064, 440, (-600, -530, -2200, -2060, 320, 460), YELLOW); flaps(c, UMBER, 760, 1010, 1830, 160, 540)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 680, 845, -2064, -1930, 690, 850, True, "Kare far"); l.box("roof_bar", -560, 560, -480, -440, 1572, 1632, note="Tavan ışık çubuğu"); o.box("bar_foot", 380, 420, -470, -430, 1550, 1580, True)
    wheels(c, R, 360, 285, 8, "#4C535E"); return c

def rockcoupe():
    c = Car("rockcoupe", "Kaya coupesi"); p = c.part("paint", "boyalı gövde", GARNET); D = 835; R = 455
    hood = [(-2010,560),(-1500,760),(-700,880)]
    c.body(p, [(-1980,240),(-2110,330),(-2120,480)]+hood+[(300,940),(1500,1010),(1990,1000),(2090,900),(2050,560),(1950,300),(1880,240)],
        [(-420,-2130),(420,-2130),(800,-1860),(D,-900),(D+20,900),(790,2090),(-790,2090),(-D-20,900),(-D,-900),(-800,-1860)],
        [(-700,230),(700,230),(D+30,470),(D-40,740),(560,1030),(-560,1030),(-D+40,740),(-D-30,470)], "Kırık yüzeyli, köşeli coupe gövdesi")
    boxflare(c, p, R, 600, 720, 1035, (-15, 45), 95)
    c.cabin(p, (690,-760,1000), 880, (450,-130,520), 1385, "Yontulmuş kısa kabin")
    p.loft("fastback", "xy(900)", box2(-600,600,300,1960), "xy(1375)", box2(-425,425,260,540), note="Kuyruğa kadar inen eğik sırt")
    hollow(p, (600,-560,860), 850, (400,-80,470), 1335, [[(-540,960),(330,960),(330,1330),(-95,1330)]], None, 0, 0)
    windscreen(c, [(-600,930),(600,930),(420,1345),(-420,1345)], -40)
    p.loft("hood_facet", "xy(640)", box2(-420,420,-1860,-560), "xy(925)", box2(-190,190,-1120,-640), note="Kaputta yontulmuş yükselti")
    k = c.part("carbon", "siyah parçalar", BLACK)
    k.pz("splitter", [(-420,-2270),(420,-2270),(960,-1980),(960,-1760),(-960,-1760),(-960,-1980)], 170, 218, note="Ok uçlu splitter"); k.box("skirt", 790, 1000, -740, 740, 185, 248, True, "Yan etek")
    k.py("grille", ccw([(-380,280),(380,280),(300,440),(-300,440)]), -2136, -2030, note="Orta hava girişi"); k.py("duct", ccw([(500,290),(760,290),(760,460),(560,400)]), -2010, -1820, True, "Fren hava kanalı")
    # sırt yüzgeci
    k.px("spine", ccw([(140,1370),(420,1470),(620,1470),(2060,1200),(2060,980),(1900,900),(540,1330)]), -17, 17, note="Tavandan kuyruğa sırt yüzgeci")
    slope = lambda y: 1375-(y-540)*475/1420
    for i, y in enumerate((760, 940, 1120, 1300, 1480)): e = 395-(y-760)*.02; [k.px("back_slat", ccw([(y,slope(y)-20),(y,slope(y)+34),(y+105,slope(y+105)+20),(y+105,slope(y+105)-20)]), *sorted((s*60, s*e)), note="Arka cam panjuru" if i == 0 and s < 0 else "") for s in (-1, 1)]
    k.py("rear_panel", ccw([(-760,560),(-790,850),(790,850),(760,560)]), 2030, 2092, note="Koyu arka panel")
    lower(k, D, [(1870,228),(1960,300),(2070,560),(2020,560),(1880,330)], 730); diffuser(k, 740, 1680, 2280, 205, 430, (130, 330, 530, 720), "Uzun difüzör")
    [k.box("louver", 790, 950, y-45, y+45, 985, 1026, True, "Çamurluk ızgarası" if y < 1200 else "") for y in (1130, 1300, 1470)]
    # kuğu boynu ayaklı kanat: ayaklar kanadı üstten tutar
    k.px("wing_neck", ccw([(1500,960),(1660,1600),(1960,1640),(1960,1590),(1740,1540),(1660,960)]), 420, 452, True, "Kuğu boynu kanat ayağı"); k.px("wing", ccw([(1760,1500),(1790,1562),(2230,1610),(2246,1566)]), -960, 960, note="Geniş ana kanat")
    endplates(p, [(1700,1360),(1700,1590),(2300,1680),(2300,1440),(2160,1360)], 958, 30)
    b = c.part("livery", "taş rengi livre", SAND)
    slash(b, "side_blade", D+27, 180, 400, 330, 600, 1.1, note="Keskin yan bıçak"); slash(b, "side_blade", D+27, 480, 550, 330, 600, 1.1); ribbon(b, "hood_blade", hood[:2], 450, 610, 12, True, "Kaput bıçağı")
    b.box("gurney", -956, 956, 2226, 2258, 1590, 1656, note="Kanat dudağı"); b.px("plate_wedge", ccw([(1740,1390),(1740,1560),(2000,1600),(2150,1390)]), 984, 1000, True, "Uç levhada kama"); b.box("deck_band", -700, -80, 1880, 1990, 990, 1022, note="Bagaj bandı"); b.box("deck_band", 80, 700, 1880, 1990, 990, 1022)
    w = c.part("plate", "numara alanları", WHITE); slash(w, "door_plate", D+27, -470, 60, 330, 660, .3, note="Numara plakası"); w.box("rear_plate", -240, 240, 2080, 2108, 610, 790, note="Arka numara alanı"); ribbon(w, "nose_plate", [(-1990,568),(-1880,611)], -400, 400, 12, note="Burun bandı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "73", 240, D+35, -160, 495); rear_no(n, "73", 135, 2108, 0, 700)
    y = c.part("accent", "sarı bloklar", YELLOW); y.px("spine_edge", ccw([(420,1470),(620,1470),(2060,1200),(2060,1236),(630,1506),(410,1506)]), -20, 20, note="Yüzgeç kenarı"); y.px("splitter_blade", ccw([(-2280,176),(-2280,212),(-2240,212),(-2240,176)]), -410, 410, note="Splitter ucu"); y.box("wing_sponsor", -300, 300, 2250, 2268, 1604, 1642, note="Kanat arkası bloğu")
    mirror(c, SAND, 610, 740, 940, -520, -420, 960, 1050); cage(c, 570, 890, 380, 1330, 430, None, color=SILVER); driver(c, 230, 90, 1010, WHITE, SAND, GARNET, 145)
    s = c.part("stops", "stoplar", STOP); s.box("tail_strip", -780, 780, 2050, 2104, 818, 846, note="Boydan boya stop çizgisi"); s.py("tail_blade", ccw([(620,600),(690,600),(780,800),(620,800)]), 2060, 2104, True, "Kesik stop"); r = c.part("rain", "yağmur ışığı", STOP); r.box("rain_light", -26, 26, 2050, 2078, 1010, 1180, note="Yüzgeç ucunda yağmur ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2064, 1095), (0, 1, 0), .15, 2.2)
    outlet(c, 330, 590, 470, 560, 1980, 2230); tow(c, -470, 2100, 520, (300, 360, -2290, -2110, 225, 350), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.loft("headlamp", "xz(1700)", ccw([(500,560),(800,560),(800,625),(500,600)]), "xz(1960)", ccw([(420,520),(720,520),(720,585),(420,560)]), True, "Eğik ince far")
    wheels(c, R, 340, 300, 5, GOLD); return c

def shorttipper():
    c = Car("shorttipper", "Kısa damperli yarışçı"); p = c.part("paint", "boyalı gövde", MALACHITE); D = 850; R = 480
    c.body(p, [(-1920,320),(-2030,420),(-2060,860),(-1960,960),(-640,1010),(-420,900),(1900,900),(1990,840),(1990,500),(1880,330)],
        [(-660,-2080),(660,-2080),(D,-1900),(D,1900),(790,2010),(-790,2010),(-D,1900),(-D,-1900)],
        [(-780,310),(780,310),(D+10,410),(D+10,880),(780,1030),(-780,1030),(-D-10,880),(-D-10,410)], "Alçak, düz şasi gövdesi")
    boxflare(c, p, R, 625, 730, 1045, (30, 10), 38, 320)
    c.cabin(p, (760,-1880,-420), 940, (640,-1330,-500), 1640, "Öne alınmış yüksek kabin")
    hollow(p, (670,-1690,-520), 900, (570,-1260,-560), 1585, [[(-1640,1080),(-640,1080),(-640,1560),(-1310,1560)]], [(-560,1120),(560,1120),(500,1560),(-500,1560)], -300, -800)
    windscreen(c, [(-670,1010),(670,1010),(575,1590),(-575,1590)], -1100)
    # rüzgâr teknesi biçimli yarış damperi: yanları dışa açılır, arkası açıktır
    b = c.part("bed", "yarış damperi", WHITE); lo, hi = (690,-250,1880), (900,-330,2060)
    b.loft("bed_tub", "xy(1010)", rect(*lo), "xy(1500)", rect(*hi), note="Yanları dışa açılan hafif damper"); b.loft("bed_space", "xy(1060)", rect(630,-190,2400), "xy(1520)", rect(826,-275,2600), cut=True, note="Damperin içi; arkası açık")
    t = c.part("bed_paint", "damper livresi", "#12784F")
    W = lambda z: 690+(z-1010)*210/490
    def lean(q, n, y0, y1, z0, z1, up=16, note=""):
        for s in (-1, 1): q.loft(n, f"xy({z0})", box2(*sorted((s*(W(z0)-20), s*(W(z0)+up))), y0, y1), f"xy({z1})", box2(*sorted((s*(W(z1)-20), s*(W(z1)+up))), y0, y1), note=note if s < 0 else "")
    lean(t, "bed_field", 760, 1790, 1090, 1430, 14, "Damperde yeşil alan"); lean(t, "bed_foot", -230, 640, 1020, 1090, 14, "Alt yeşil çizgi")
    k = c.part("carbon", "siyah parçalar", BLACK)
    for y in (-180, 700, 1840): lean(k, "bed_rib", y, y+58, 1015, 1490, 44, "Damper kaburgası" if y < 0 else "")
    f = c.part("bed_dark", "damper içi", CARBON); f.box("bed_floor", -622, 622, -180, 1860, 1062, 1084, note="Koyu damper tabanı"); [f.px("bed_vane", ccw([(760,1080),(1840,1080),(1840,1230),(1560,1230)]), x-14, x+14, note="Hava yönlendirici" if x < -300 else "") for x in (-380, 0, 380)]
    g = c.part("bed_wing", "damper kanadı", YELLOW); g.px("bed_wing", ccw([(1690,1640),(1720,1700),(2220,1790),(2238,1742)]), -960, 960, note="Damper üstünde ana kanat"); y0 = c.part("bed_plates", "kanat uç levhaları", BLACK); y0.px("wing_plate", ccw([(1620,1440),(1640,1720),(2280,1850),(2280,1640),(1990,1440)]), 958, 988, True, "Damper kenarından yükselen uç levha"); y0.box("wing_root", 850, 970, 1660, 1960, 1440, 1492, True, "Uç levha bağlantısı")
    # kanat arkası numara damperle birlikte gider
    c.move("race_bed", ["bed", "bed_paint", "bed_dark", "bed_wing", "bed_plates"], "swing", (0, 1850, 1010), (1, 0, 0), .8, 2.6)
    k.pz("splitter", [(-680,-2200),(680,-2200),(985,-1990),(985,-1790),(-985,-1790),(-985,-1990)], 215, 270, note="Ön splitter"); k.box("skirt", 800, 1010, -680, 680, 225, 300, True, "Yan etek"); k.py("grille", ccw([(-640,360),(640,360),(560,600),(-560,600)]), -2074, -1960, note="Büyük ön hava girişi"); ribbon(k, "cowl", [(-2000,915),(-1900,962)], -560, 560, 12, note="Ön cam altı panel")
    k.box("bed_rail", 420, 520, -300, 1880, 890, 1008, True, "Damper kirişi"); k.box("rear_panel", -780, 780, 1960, 2014, 520, 800, note="Koyu arka panel"); k.box("side_box", 640, 850, -350, 120, 900, 990, True, "Yan ekipman kutusu")
    lower(k, D, [(1850,315),(1960,420),(2010,520),(1950,520),(1840,390)], 760, y0=-660, y1=660, z1=430, sill=315); diffuser(k, 740, 1660, 2160, 255, 440, (130, 380, 630))
    k.box("roof_wing_leg", 400, 430, -640, -540, 1630, 1740, True, "Tavan saptırıcı ayağı"); k.px("roof_deflector", ccw([(-1000,1650),(-980,1685),(-470,1800),(-458,1762)]), -600, 600, note="Tavandan kanada hava veren saptırıcı")
    w = c.part("livery", "beyaz livre", WHITE); slash(w, "door_plate", D+10, -640, -120, 460, 860, .15, note="Numara plakası"); w.box("rear_plate", -250, 250, 2004, 2030, 575, 760, note="Arka numara alanı"); w.py("nose_field", ccw([(-655,640),(-120,640),(60,835),(-655,835)]), -2076, -2010, note="Burunda eğik beyaz blok"); w.box("roof_band", -560, 560, -1240, -1060, 1630, 1656, note="Tavan ön bandı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "56", 285, D+18, -350, 660); rear_no(n, "56", 140, 2030, 0, 668)
    v = c.part("bed_number", "damper numarası", BLACK)
    for i, q in enumerate(digits("56", 270)): v.py("bed_number", ccw([(-u*1.15, 1320+w0) for u, w0 in q]), -262, -178, note="Damper ön duvarında numara; arkadan okunur" if i == 0 else "")
    c.moves["race_bed"]["parts"].append("bed_number")
    a = c.part("accent", "sarı bloklar", YELLOW); slash(a, "side_slash", D+10, 180, 270, 440, 860, .6, note="Eğik sarı şerit"); slash(a, "side_slash", D+10, 360, 400, 440, 860, .6); a.box("splitter_edge", -670, 670, -2216, -2190, 222, 264, note="Splitter kenarı"); a.box("deflector_edge", -596, 596, -474, -446, 1758, 1812, note="Saptırıcı kenarı")
    mirror(c, YELLOW, 700, 800, 1000, -1590, -1480, 1180, 1330); cage(c, 660, 930, 560, 1575, -640, None, color=YELLOW); driver(c, 300, -960, 1160, "#2B3040", YELLOW, BLACK, 160)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 610, 775, 1980, 2026, 690, 780, True, "Dış köşede yatay stop"); s.box("tail_lamp_low", 700, 775, 1980, 2026, 540, 694, True); s.box("third_stop", -400, 400, 1880, 1960, 905, 940, note="Damper altında stop çizgisi")
    q = c.part("pipes", "egzoz", METAL)
    q.box("exhaust", 860, 1010, 150, 760, 330, 420, note="Sağ yanda dikdörtgen egzoz"); d = c.part("bores", "egzoz içi", BLACK); d.box("exhaust_bore", 880, 990, 750, 768, 346, 404, note="Çıkış içi")
    tow(c, -520, 2014, 600, (560, 630, -2210, -2060, 275, 420), ORANGE); flaps(c, BLACK, 750, 1010, 1830, 160, 540)
    l = c.part("lamps", "farlar", LAMP); l.box("light_line", -700, 700, -2084, -2010, 862, 898, note="Boydan boya tek ışık çizgisi"); l.box("roof_bar", -520, 520, -1370, -1320, 1590, 1640, note="Tavan ışık çubuğu")
    wheels(c, R, 360, 290, 6, SILVER); return c

ALL = [quarrypickup, pitbuggy, heavy4x4, rockcoupe, shorttipper]
