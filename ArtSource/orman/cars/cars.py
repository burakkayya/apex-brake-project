import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
GLASS, TRIM, LAMP, TAIL, CREAM, METAL = "#27405C", "#3A3F4A", "#FFF3C4", "#FF3B30", "#FFF1D2", "#C9CDD1"
LEAF, BARK, PINE, SUN, WOOD = "#5FAE4A", "#8A5A33", "#3E6B3A", "#FFB02E", "#E0B070"

def ngon(x, z, r, n=8): return [(x+r*math.cos(2*math.pi*(i+.5)/n), z+r*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)]
def rc(hw, y0, y1): return [(-hw, y0), (hw, y0), (hw, y1), (-hw, y1)]
def rx(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def strip(pts, t):
    """Kırık çizgi boyunca sabit kalınlıkta tek çokgen."""
    h, L, R = t/2, [], []
    d = [((b[0]-a[0])/math.dist(a, b), (b[1]-a[1])/math.dist(a, b)) for a, b in zip(pts, pts[1:])]
    for i, (x, y) in enumerate(pts):
        a, b = d[max(i-1, 0)], d[min(i, len(d)-1)]
        k = h/(1+a[0]*b[0]+a[1]*b[1]); nx, ny = -(a[1]+b[1])*k, (a[0]+b[0])*k
        L.append((x+nx, y+ny)); R.append((x-nx, y-ny))
    return L + R[::-1]
def arch(cy, cz, r, t, a0, a1, n=6):
    f = lambda R: [(cy+R*math.cos(math.radians(a0+(a1-a0)*i/n)), cz+R*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    return f(r+t) + f(r)[::-1]
def pocket_z(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note)
    p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def guard(y, z, a=480, b=260, t=50, drop=110):
    """Düz kırık çamurluk levhası."""
    return [(y-a,z-drop),(y-b,z),(y+b,z),(y+a,z-drop),(y+a,z-drop-t),(y+b,z-t),(y-b,z-t),(y-a,z-drop-t)]
def fender(p, y, x0, x1, top=1040, low=820, note=""):
    """Dolu, köşeli çamurluk; teker boşluğu sonradan oyulur."""
    p.px("fender", [(y-640,low),(y-440,top),(y+440,top),(y+640,low),(y+640,low-180),(y-640,low-180)], x0, x1, True, note)

def forest():
    c = Car("forest", "Orman 4x4'ü"); p = c.part("paint", "boyalı gövde", LEAF)
    c.body(p, [(-1900,500),(-1960,600),(-1960,1050),(-1890,1120),(-760,1160),(1930,1160),(1960,1100),(1960,600),(1880,500)],
        [(-680,-1970),(680,-1970),(820,-1830),(820,1890),(740,1970),(-740,1970),(-820,1890),(-820,-1830)],
        [(-820,480),(820,480),(820,1080),(750,1170),(-750,1170),(-820,1080)])
    c.cabin(p, (740,-760,520), 1140, (680,-620,480), 1770, "Kısa, dik ön kabin")
    c.flares(p, r0=650, r1=600, x0=600, x1=1000, zc=470, floor=440, well=540)
    p.box("hood_step", -300, 300, -1760, -900, 1090, 1200, note="Kaput kabarıklığı")
    p.box("mirror_cap", 700, 960, -720, -620, 1240, 1400, True, "Yan ayna")
    c.glass(GLASS, [(-630,1230),(630,1230),(590,1690),(-590,1690)], [[(-630,1230),(400,1230),(400,1690),(-545,1690)]])
    k = c.part("canvas", "branda arka", SUN)
    k.px("canvas", [(460,1150),(460,1810),(640,1810),(1870,1390),(1900,1150)], -715, 715, note="Kuyruğa doğru inen sarı branda")
    k.py("spare_cap", ngon(0, 1000, 190), 2150, 2175, note="Yedek lastik göbeği")
    b = c.part("wood", "ahşap parçalar", BARK)
    b.px("log_bumper", ngon(-2060, 660, 125), -860, 860, note="Kütükten ön tampon")
    b.box("plank", 800, 850, -590, 590, 600, 730, True, "Kapıda ahşap kaplama")
    b.box("plank", 800, 850, -590, 590, 765, 895, True)
    b.box("rack_slat", -560, -440, -480, 420, 1760, 1830, True, "Tavan kızağı")
    e = c.part("cream", "kütük uçları ve yaprak amblemi", CREAM)
    e.px("log_end", ngon(-2060, 660, 90), 850, 880, True, "Kesik kütük ucu")
    e.px("leaf", [(-170,985),(-60,1055),(70,1050),(180,985),(70,935),(-60,930)], 800, 838, True, "Yaprak amblemi")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("grille", -380, 380, -2000, -1900, 780, 1000, note="Izgara")
    t.box("bumper_core", -700, 700, -2050, -1880, 470, 600, note="Kütüğün arkasındaki tampon")
    t.box("sill", 780, 960, -620, 620, 410, 500, True, "Basamak")
    t.box("rear_bumper", -820, 820, 1900, 2080, 480, 610, note="Arka tampon")
    t.py("spare", ngon(0, 1000, 385, 10), 1885, 2160, note="Arkada yedek lastik")
    t.box("snorkel", 745, 835, -900, -810, 1060, 1900, note="Dereden geçmek için hava borusu")
    t.box("snorkel_head", 725, 855, -990, -790, 1870, 2010)
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", ngon(545, 890, 155), -2020, -1880, True, "İri yuvarlak far")
    l.py("roof_lamp", ngon(300, 1870, 105), -640, -530, True, "Tavan farı")
    r = c.part("tails", "stoplar", TAIL)
    r.box("tail", 590, 740, 1930, 2000, 760, 1020, True, "Dik stop")
    c.wheels(r=460, w=310, rim_r=270, spokes=5, rim_color=SUN); return c

def logger():
    c = Car("logger", "Tomruk kamyonu"); p = c.part("paint", "boyalı kabin", "#D9482F")
    c.body(p, [(-2050,520),(-2100,600),(-2100,1110),(-2010,1210),(-1450,1250),(-500,1250),(-500,520)],
        [(-680,-2110),(680,-2110),(820,-1950),(820,-490),(-820,-490),(-820,-1950)],
        [(-820,500),(820,500),(820,1160),(740,1260),(-740,1260),(-820,1160)], "Kısa burunlu ön gövde")
    c.cabin(p, (780,-1500,-520), 1230, (700,-1270,-540), 1920, "Dik ve yüksek kabin")
    fender(p, -1300, 780, 1010, 1060, 860, "Köşeli ön çamurluk")
    p.pocket_x("wheel_well", octa(-1300, 460, 540), 1150, 520, "Teker boşluğu")
    p.px("visor", [(-1230,1905),(-1470,1830),(-1470,1785),(-1290,1835)], -690, 690, note="Güneşlik")
    c.glass(GLASS, [(-660,1320),(660,1320),(615,1780),(-615,1780)], [[(-1370,1320),(-640,1320),(-640,1800),(-1210,1800)]])
    b = c.part("wood", "tomruklar ve kasa", BARK)
    b.box("deck", -880, 880, -420, 2110, 1000, 1075, note="Ahşap kasa tabanı")
    for x, z, y0, y1, n in ((-312,1377,-390,2140,"İri tomruklar"), (312,1377,-360,2170,""), (0,1925,-400,2110,"")):
        b.py("log", ngon(x, z, 330), y0, y1, note=n)
    e = c.part("cut_wood", "kesik yüzler", WOOD)
    for x, z, y in ((-312,1377,2140), (312,1377,2170), (0,1925,2110)):
        e.py("log_end", ngon(x, z, 265), y-20, y+15, note="Tomruk kesitleri" if x < 0 else "")
    e.py("log_front", ngon(0, 1925, 265), -415, -380)
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("chassis", -430, 430, -700, 2080, 500, 1010, note="Şasi")
    for y in (-230, 820, 1860): t.box("stake", 650, 730, y, y+90, 990, 1800, True, "Tomruk dikmeleri" if y < 0 else "")
    t.box("grille", -430, 430, -2130, -2000, 700, 1080, note="Yüksek ızgara")
    t.box("flap", 700, 1000, 1810, 1850, 260, 1010, True, "Paçalık")
    t.box("step", 780, 960, -760, -480, 430, 560, True, "Kabin basamağı")
    t.box("rear_bar", -780, 780, 2050, 2130, 600, 740, note="Arka tampon")
    m = c.part("metal", "krom parçalar", METAL)
    m.pz("bumper", [(-720,-2190),(720,-2190),(940,-2030),(940,-1960),(-940,-1960),(-940,-2030)], 470, 650, note="Kalın krom tampon")
    m.pz("stack", ngon(790, -455, 62, 6), 900, 2200, True, "Dik egzoz bacaları")
    for x in (-250, -40, 170): m.box("grille_bar", x, x+80, -2150, -2100, 740, 1040, note="Izgara çubukları" if x < -100 else "")
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", ngon(595, 860, 145), -2150, -1950, True, "Yuvarlak far")
    for x in (-480, -70, 340): l.box("marker", x, x+140, -1200, -1110, 1900, 1985, note="Tavan işaret ışıkları" if x < -100 else "")
    r = c.part("tails", "stoplar", TAIL)
    r.box("tail", 560, 760, 2100, 2150, 780, 930, True, "Stop")
    r.box("tail_arm", 600, 720, 2060, 2110, 700, 1010, True, "Stop ayağı")
    c.wheels(r=460, w=310, rim_r=260, style="dish", rim_color=CREAM); return c

def mossy():
    c = Car("mossy", "Yosunlu klasik"); p = c.part("paint", "solgun gövde", "#8CC4C0")
    c.body(p, [(-1980,440),(-2040,560),(-2020,780),(-1880,940),(-700,1040),(1000,1040),(1800,930),(2030,720),(2050,540),(1980,440)],
        [(-460,-2060),(460,-2060),(680,-1850),(760,-600),(760,900),(660,1850),(440,2060),(-440,2060),(-660,1850),(-760,900),(-760,-600),(-680,-1850)],
        [(-730,420),(730,420),(770,540),(770,880),(640,1060),(-640,1060),(-770,880),(-770,540)])
    c.cabin(p, (690,-700,1160), 1020, (610,-420,880), 1500, "Yüksek, yuvarlak eski kabin")
    p.loft("roof", "xy(1500)", rc(610,-420,880), "xy(1650)", rc(450,-200,660), note="Kubbeli tavan")
    c.flares(p, r0=640, r1=545, x0=440, x1=990, zc=440, floor=420, well=510)
    c.glass(GLASS, [(-560,1110),(560,1110),(500,1450),(-500,1450)], [[(-540,1110),(170,1110),(170,1450),(-340,1450)], [(260,1110),(1000,1110),(820,1450),(260,1450)]])
    g = c.part("moss", "yosun", LEAF)
    g.loft("roof_moss", "xy(1570)", rx(-340,570,-60,810), "xy(1730)", rx(-230,430,60,650), note="Tavanı saran yosun")
    g.loft("hood_moss", "xy(960)", rx(-420,160,-1560,-840), "xy(1110)", rx(-330,60,-1420,-930), note="Kaput yosunu")
    g.loft("trunk_moss", "xy(890)", rx(-420,440,1220,1830), "xy(1080)", rx(-300,320,1310,1720), note="Bagaj yosunu")
    g.px("moss_drip", [(-600,440),(-500,650),(-330,560),(-130,720),(90,590),(300,680),(480,550),(600,440)], 700, 792, True, "Eşikten tırmanan yosun")
    f = c.part("pine", "bagajda büyüyen çam", PINE)
    f.loft("crown_low", "xy(1330)", ngon(0,1510,360,6), "xy(1720)", ngon(0,1510,130,6), note="Çamın alt dalları")
    f.loft("crown_top", "xy(1700)", ngon(0,1510,270,6), "xy(2130)", ngon(0,1510,24,6), note="Çamın tepesi")
    b = c.part("bark", "çam gövdesi", BARK)
    b.pz("stem", ngon(0,1510,65,6), 1040, 1360, note="İnce gövde")
    s = c.part("cream", "mantar sapları", CREAM)
    for x, y, z in ((-120,190,1700), (130,480,1700), (-150,-1180,1080)): s.pz("stalk", ngon(x,y,45,6), z, z+130, note="Mantar sapı" if z == 1700 and x < 0 else "")
    r = c.part("tails", "stoplar ve mantar şapkaları", TAIL)
    for x, y, z, q in ((-120,190,1810,135), (130,480,1790,100), (-150,-1180,1180,125)):
        r.loft("cap", f"xy({z})", ngon(x,y,q,6), f"xy({z+95})", ngon(x,y,q*.45,6), note="Kırmızı mantar" if q == 135 else "")
    r.py("tail", ngon(790,730,85), 1800, 1880, True, "Yuvarlak stop")
    m = c.part("metal", "krom parçalar", METAL)
    m.pz("front_bumper", [(-640,-2180),(640,-2180),(860,-2030),(860,-1960),(620,-2090),(-620,-2090),(-860,-1960),(-860,-2030)], 470, 580, note="Kıvrık krom tampon")
    m.pz("rear_bumper", [(-640,2180),(640,2180),(860,2030),(860,1960),(620,2090),(-620,2090),(-860,1960),(-860,2030)], 470, 580)
    m.py("grille", [(-170,560),(170,560),(250,820),(130,940),(-130,940),(-250,820)], -2080, -1850, note="Kalkan ızgara")
    t = c.part("trim", "siyah parçalar", TRIM)
    for z in (640, 730, 820): t.box("grille_slot", -160, 160, -2095, -2060, z, z+45, note="Izgara yarıkları" if z == 640 else "")
    t.box("chassis", -430, 430, -2110, 2110, 430, 510, note="Şasi")
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", ngon(655,800,150), -1960, -1760, True, "Yuvarlak far")
    c.wheels(r=440, w=270, rim_r=265, style="dish", rim_color=CREAM); return c

def mudder():
    c = Car("mudder", "Çamur buggy'si"); p = c.part("paint", "boyalı gövde", "#9A55B8")
    c.body(p, [(-1960,470),(-2070,600),(-2040,780),(-1700,950),(-760,1060),(860,1060),(1010,900),(1010,470)],
        [(-440,-2080),(440,-2080),(630,-1800),(630,1020),(-630,1020),(-630,-1800)],
        [(-480,450),(480,450),(630,600),(630,920),(530,1070),(-530,1070),(-630,920),(-630,600)], "Kurbağa burunlu tekne gövde")
    pocket_z(p, "cockpit", rc(450,-520,600), 1060, 420, "Açık kokpit")
    p.py("eye", ngon(340,1040,200), -1720, -1350, True, "Kurbağa gözü yuvaları")
    for y in (-1300, 1300): p.px("guard", guard(y, 1060), 640, 1050, True, "Geniş çamur siperi" if y < 0 else "")
    w = c.part("screen", "alçak ön cam", GLASS)
    w.px("screen", [(-700,1040),(-640,1040),(-480,1330),(-520,1330)], -470, 470, note="Alçak ön cam")
    b = c.part("mud", "çamur sıçraması", BARK)
    b.px("mud", [(-1000,560),(-900,760),(-740,650),(-560,820),(-360,680),(-140,780),(60,640),(260,740),(460,620),(640,720),(760,560)], 590, 655, True, "Yanlarda çamur izi")
    y = c.part("sun", "pervane ve koltuk", SUN)
    y.py("blades", [q for i in range(4) for a in [math.pi/2*i+.4] for q in ((530*math.cos(a-.2),1290+530*math.sin(a-.2)),(530*math.cos(a+.2),1290+530*math.sin(a+.2)),(120*math.cos(a+.785),1290+120*math.sin(a+.785)))], 1810, 1850, note="Bataklık pervanesi")
    y.px("seat", [(-120,630),(-120,760),(330,740),(440,1290),(560,1290),(520,630)], -240, 240, note="Tek koltuk")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("rear_frame", -440, 440, 980, 2060, 480, 700, note="Arka şasi")
    t.py("ring_low", arch(0,1290,570,55,180,360,5), 1750, 1910, note="Pervane çemberi")
    t.py("ring_top", arch(0,1290,570,55,0,180,5), 1750, 1910)
    t.py("hoop", strip([(-520,980),(-520,1480),(-380,1640),(380,1640),(520,1480),(520,980)], 80), 640, 720, note="Sürücü arkasında koruma çemberi")
    for v in (-1360, 1240): t.box("axle_arm", 300, 760, v, v+120, 410, 510, True, "Salıncak" if v < 0 else "")
    for v in (-1340, 1260): t.box("guard_stay", 420, 1000, v, v+80, 960, 1015, True, "Siper ayağı" if v < 0 else "")
    t.py("mouth", [(-420,700),(-300,570),(300,570),(420,700),(360,740),(260,640),(-260,640),(-360,740)], -2100, -1960, note="Gülen ızgara")
    t.pz("front_bar", [(-420,-2180),(420,-2180),(680,-1960),(640,-1910),(400,-2110),(-400,-2110),(-640,-1910),(-680,-1960)], 450, 530, note="Ön boru tampon")
    t.box("rear_bar", -620, 620, 2050, 2170, 500, 610, note="Arka tampon")
    m = c.part("metal", "motor", METAL)
    m.box("engine", -290, 290, 1020, 1560, 680, 1040, note="Pervaneyi çeviren motor")
    m.py("shaft", ngon(0,1290,90,6), 1500, 1880, note="Pervane mili")
    m.box("pylon", -90, 90, 1420, 1560, 1000, 1330, note="Mil yatağı")
    m.box("cylinder", 270, 430, 1100, 1480, 760, 960, True, "Silindirler")
    l = c.part("lamps", "farlar", LAMP)
    l.py("eye_lamp", ngon(340,1040,150), -1760, -1700, True, "Göz farlar")
    l.py("hoop_lamp", ngon(180,1740,95,6), 620, 710, True, "Çember farları")
    k = c.part("pupil", "göz bebekleri", TRIM)
    k.box("pupil", 305, 375, -1785, -1750, 950, 1130, True, "Göz bebeği")
    r = c.part("tails", "stoplar", TAIL)
    r.box("tail", 400, 590, 2160, 2185, 515, 595, True, "Stop")
    c.wheels(r=460, w=360, rim_r=240, spokes=4, rim_color=SUN); return c

def ranger():
    c = Car("ranger", "Korucu pikabı"); p = c.part("paint", "boyalı gövde", "#2F7F6B")
    c.body(p, [(-1970,500),(-2060,600),(-2060,980),(-1960,1080),(-860,1130),(2070,1130),(2090,640),(2000,500)],
        [(-700,-2070),(700,-2070),(840,-1900),(840,2040),(800,2100),(-800,2100),(-840,2040),(-840,-1900)],
        [(-840,480),(840,480),(840,1040),(780,1140),(-780,1140),(-840,1040)])
    c.cabin(p, (760,-880,360), 1110, (680,-560,300), 1700, "Tek sıra kabin")
    for y in (-1300, 1300): fender(p, y, 800, 1010, 1050, 850, "Köşeli çamurluk" if y < 0 else "")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, 460, 540), 1150, 520, "Teker boşluğu" if i == 0 else "")
    p.box("mirror_cap", 720, 970, -760, -660, 1190, 1360, True, "Yan ayna")
    c.glass(GLASS, [(-640,1200),(640,1200),(590,1610),(-590,1610)], [[(-690,1200),(250,1200),(250,1610),(-480,1610)]])
    b = c.part("wood", "kütük kulübe", BARK)
    b.box("hut", -690, 690, 470, 2050, 1100, 1700, note="Kasada kütük kulübe")
    for z in (1150, 1330, 1510): b.box("hut_log", -735, 735, 430, 2090, z, z+120, note="Üst üste kütükler" if z == 1150 else "")
    h = c.part("roof", "kulübe çatısı", "#B5482A")
    h.py("roof", [(-880,1640),(880,1640),(880,1710),(0,2130),(-880,1710)], 380, 2140, note="Beşik çatı")
    m = c.part("metal", "baca ve tampon", METAL)
    m.box("chimney", 330, 520, 1500, 1690, 1700, 2230, note="Soba bacası")
    m.box("chimney_cap", 295, 555, 1465, 1725, 2230, 2280)
    m.pz("bumper", [(-740,-2180),(740,-2180),(930,-2020),(930,-1900),(-930,-1900),(-930,-2020)], 470, 640, note="Ön tampon")
    e = c.part("cream", "kuşak ve çam amblemi", CREAM)
    e.px("band", rx(-640,640,700,880), 820, 858, True, "Korucu kuşağı")
    e.box("hood_band", -170, 170, -1900, -950, 1060, 1143, note="Kaput kuşağı")
    e.box("door", -260, 260, 2080, 2110, 1160, 1600, note="Kulübe kapısı")
    f = c.part("emblem", "çam amblemi", PINE)
    f.px("pine", [(-130,730),(130,730),(60,800),(90,800),(0,930),(-90,800),(-60,800)], 830, 872, True, "Çam amblemi")
    s = c.part("light", "kulübe ışığı ve tepe lambası", SUN)
    s.box("window", 700, 755, 1000, 1500, 1290, 1530, True, "Işığı yanan pencere")
    s.box("beacon", -470, 470, -330, -190, 1740, 1850, note="Sarı tepe lambası")
    s.box("door_window", -120, 120, 2100, 2125, 1390, 1530)
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("beacon_base", -540, 540, -360, -160, 1690, 1750, note="Lamba tabanı")
    t.box("grille", -400, 400, -2100, -1980, 710, 930, note="Izgara")
    t.box("sill", 800, 970, -620, 620, 400, 500, True, "Basamak")
    t.box("rear_bumper", -860, 860, 2060, 2180, 480, 620, note="Arka tampon")
    t.box("window_bar", 720, 768, 1230, 1270, 1290, 1530, True, "Pencere çıtası")
    t.py("winch", ngon(0, 700, 90, 6), -2230+50, -2100, note="Vinç makarası")
    l = c.part("lamps", "farlar", LAMP)
    l.box("headlamp", 450, 690, -2095, -1950, 710, 930, True, "Köşeli far")
    r = c.part("tails", "stoplar", TAIL)
    r.box("tail", 630, 790, 2060, 2120, 780, 1060, True, "Dik stop")
    c.wheels(r=460, w=300, rim_r=270, style="dish", rim_color=CREAM); return c

ALL = [forest, logger, mossy, mudder, ranger]
if __name__ == "__main__":
    d = sys.argv[1]; cs = [f() for f in ALL]
    for c in cs: c.write(d)
    L = ["partdown 2", 'assembly "Orman araçları" {'] + [f'  use {c.key} = assembly("{c.key}.asm")' for c in cs] + [""]
    for i, c in enumerate(cs):
        x = (0, -2700, 2700, -5400, 5400)[i]
        if i: L.append(f"  joint {c.key}_place = fixed({cs[0].key}.paint.base, {c.key}.paint.base, same_way: true, offset_a: place(origin: [{x}, 0, 0], z: [0, 0, 1], x: [1, 0, 0]))")
    open(os.path.join(d, "main.asm.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L + ["}", ""]))
