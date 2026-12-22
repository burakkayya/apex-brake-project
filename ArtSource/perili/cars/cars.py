"""Perili Kasaba araçları. mm; ön -Y, üst +Z. Hepsi özgün: gerçek marka ya da başka oyun aracı örnek alınmadı. Kamera arkadan bakar: en çok karakter arkada."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
GLASS, TRIM, LAMP, TAIL, METAL = "#241F4A", "#34304A", "#FFF0A8", "#FF2E4D", "#C9CCE0"
VIOLET, SLATE, PUMPKIN, WINE, MOSS = "#7B4FE0", "#465394", "#FF8A1F", "#D4286E", "#5FA878"
GHOST, GREEN, AMBER, LILAC, WOOD, WOOD2, CREAM, INK = "#F1EEFF", "#8BFF6A", "#FFB52E", "#B48CFF", "#8A5A3C", "#B47A4C", "#EADFC4", "#17142B"

def strut(p, n, a, b, w, d=None, mir=False, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), mir, note)
def cone(p, n, r0, z0, r1, z1, k=8, x=0, y=0, note="", mir=False, ph=.5):
    p.loft(n, f"xy({z0:g})", ngon(r0, k, x, y, ph), f"xy({z1:g})", ngon(r1, k, x, y, ph), mir, note)
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note="", mir=False):
    """Ekseni Y olan kesik koni."""
    p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), mir, note)
def pocket_z(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note)
    p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def scaled(unit, r, cx=0, cy=0): return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in unit]
def arc(y, z, r0, r1, a0, a1, n=7):
    f = lambda r, i: (y+r*math.cos(math.radians(a0+(a1-a0)*i/n)), z+r*math.sin(math.radians(a0+(a1-a0)*i/n)))
    return [f(r1, i) for i in range(n+1)]+[f(r0, i) for i in range(n, -1, -1)]
def flip(poly): return [(-x, z) for x, z in poly[::-1]]

def hotrod():
    c = Car("hotrod", "Hayalet hot rod"); p = c.part("paint", "boyalı gövde", VIOLET)
    c.body(p, [(-1640,430),(-1700,560),(-1700,860),(-560,900),(-440,1130),(-250,1200),(760,1200),(1250,1150),(1800,930),(2010,700),(2000,560),(1850,430)],
        [(-330,-1720),(330,-1720),(400,-1200),(570,-500),(650,-50),(650,900),(590,1500),(420,2020),(-420,2020),(-590,1500),(-650,900),(-650,-50),(-570,-500),(-400,-1200)],
        [(-540,420),(540,420),(660,600),(660,960),(520,1210),(-520,1210),(-660,960),(-660,600)], "Dar burunlu, kuyruğu yuvarlak açık gövde")
    pocket_z(p, "cockpit", box2(-440,440,-230,640), 1210, 500, "Açık kokpit")
    p.px("rear_fender", arc(1300, 440, 495, 580, 8, 168), 690, 1000, True, "Arka tekerin üstünde kavisli çamurluk")
    p.px("front_fender", arc(-1300, 440, 490, 550, 25, 150, 5), 730, 980, True, "Ön çamurluk")
    s = c.part("seat", "koltuk ve sepet", "#3B2B78"); s.px("seat", [(330,740),(330,900),(480,1330),(620,1330),(620,740)], -400, 400, note="Koltuk")
    t = c.part("trim", "koyu parçalar", TRIM)
    t.box("chassis", 300, 420, -1900, 2060, 400, 500, True, "Şasi kirişi")
    for y in (-1300, 1300): t.box("axle", -760, 760, y-55, y+55, 385, 495, note="Aks" if y < 0 else "")
    for y in (-1300, 1300): t.box("stay", 600, 850, y-40, y+40, 480, 960, True, "Çamurluk ayağı" if y < 0 else "")
    t.box("block", -300, 300, -1420, -640, 820, 1090, note="Açıkta duran motor bloğu")
    t.box("grille", -250, 250, -1790, -1650, 560, 1080, note="Koyu ızgara")
    t.py("steer", ngon(170, 8, 0, 1180), -330, -295, note="Direksiyon")
    m = c.part("metal", "krom parçalar", METAL)
    m.py("shell", [(-340,480),(-340,1080),(-200,1230),(200,1230),(340,1080),(340,480),(255,480),(255,1040),(160,1130),(-160,1130),(-255,1040),(-255,480)], -1830, -1660, note="Krom ızgara çerçevesi")
    m.box("blower", -190, 190, -1330, -760, 1080, 1230, note="Üfleyici")
    m.px("scoop", [(-1360,1220),(-1420,1470),(-1240,1470),(-840,1330),(-800,1220)], -170, 170, note="Hava ağzı")
    for y in (-1330, -1130, -930, -730): m.py("header", [(270,960),(430,930),(560,640),(650,640),(500,1010),(270,1040)], y-45, y+45, True, "Dışarı kıvrılan egzoz kolları" if y < -1300 else "")
    m.box("collector", 560, 660, -1400, 700, 540, 650, True, "Yan egzoz borusu")
    coney(m, "tail_pipe", 100, 1650, 150, 2130, 300, 560, 8, "Arka egzoz", True)
    m.box("bumper", -620, 620, 2090, 2160, 700, 790, note="İnce arka tampon"); m.box("bumper_leg", 420, 480, 1840, 2110, 700, 790, True)
    g = c.part("bars", "yeşil ızgara çubukları", GREEN)
    for x in (-160, 0, 160): g.box("bar", x-28, x+28, -1815, -1700, 580, 1050, note="Parlak çubuk" if x < 0 else "")
    w = c.part("screen", "alçak ön cam", GLASS); w.px("screen", [(-440,1120),(-370,1120),(-230,1480),(-290,1480)], -470, 470, note="Alçak ön cam")
    # hayalet sürücü
    d = c.part("driver", "hayalet sürücü", GHOST)
    cone(d, "sheet", 300, 760, 250, 1330, 8, 0, 190, "Sürücünün çarşafı"); cone(d, "head_low", 200, 1310, 255, 1480, 8, 0, 180, "Yuvarlak baş"); cone(d, "head_top", 255, 1480, 130, 1770, 8, 0, 180)
    d.loft("sleeve", "xy(1080)", box2(110,230,-300,-180), "xy(1280)", box2(150,290,40,220), True, "Direksiyona uzanan kol")
    e = c.part("driver_eyes", "sürücünün gözleri", INK); e.py("eye", ngon(55, 6, 95, 1510), -100, 40, True, "Göz")
    f = c.part("scarf", "uçuşan yeşil atkı", GREEN); cone(f, "wrap", 285, 1290, 270, 1390, 8, 0, 185, "Atkı")
    f.px("scarf_tail", [(400,1300),(400,1390),(700,1470),(960,1420),(990,1540),(1040,1380),(700,1370)], 90, 210, note="Rüzgârda atkı ucu")
    c.move("scarf_flap", ["scarf"], "swing", (0, 185, 1340), (0, 0, 1), 9, 2.2)
    # bagajdan arkaya bakan yolcu hayalet
    h = c.part("rider", "arkaya bakan yolcu hayalet", GHOST); X, Y = 0, 1330
    wave = [((1.12 if i % 2 else .88)*math.cos(2*math.pi*(i+.5)/12), (1.12 if i % 2 else .88)*math.sin(2*math.pi*(i+.5)/12)) for i in range(12)]
    h.loft("skirt", "xy(900)", scaled(wave, 430, X, Y), "xy(1290)", scaled(wave, 330, X, Y), note="Dalgalı etek")
    cone(h, "ghost_body", 330, 1240, 315, 1660, 10, X, Y, "Hayaletin gövdesi"); cone(h, "ghost_dome", 315, 1660, 230, 1880, 10, X, Y); cone(h, "ghost_top", 230, 1880, 80, 1980, 10, X, Y)
    h.py("ghost_arm", [(240,1420),(520,1640),(600,1800),(660,1690),(560,1450),(280,1260)], 1290, 1400, True, "Yukarı kalkık kollar")
    q = c.part("rider_face", "yolcu hayaletin yüzü", INK)
    q.py("big_eye", [(70,1640),(70,1770),(120,1820),(185,1780),(190,1660),(130,1600)], 1500, 1665, True, "Kocaman göz"); q.py("mouth", ngon(80, 6, 0, 1480), 1500, 1670, note="Şaşkın ağız")
    k = c.part("rider_cheek", "hayaletin yanakları", "#FF8FC8"); k.py("cheek", ngon(42, 6, 200, 1560), 1480, 1630, True, "Pembe yanak")
    c.move("rider", ["rider", "rider_face", "rider_cheek"], "slide", (0, 1330, 1000), (0, 0, 1), 70, .8)
    b = c.part("fire", "yeşil hayalet alevi", GREEN); coney(b, "flame", 115, 2110, 165, 2210, 300, 560, 6, "Egzozdan çıkan yeşil alev", True); coney(b, "flame_tip", 165, 2210, 20, 2480, 300, 560, 6, "", True)
    c.move("fire", ["fire"], "pulse", (0, 2130, 560), (0, 1, 0), .25, 5)
    l = c.part("lamps", "farlar", LAMP); coney(l, "headlamp", 100, -1560, 150, -1760, 500, 900, 8, "Dışarıda duran far", True)
    t.box("lamp_arm", 300, 540, -1640, -1580, 800, 870, True, "Far kolu")
    r = c.part("tails", "stoplar", TAIL); coney(r, "tail", 90, 1720, 110, 2030, 500, 900, 8, "Yuvarlak stop", True)
    c.wheels(r=440, w=280, rim_r=290, spokes=6, rim_color=GREEN); return c

def hearse():
    c = Car("hearse", "Cenaze arabası"); p = c.part("paint", "boyalı gövde", SLATE)
    c.body(p, [(-1950,440),(-2070,600),(-2050,900),(-1850,1010),(-850,1090),(2040,1100),(2100,1000),(2100,560),(2000,440)],
        [(-560,-2090),(560,-2090),(740,-1900),(800,-1000),(810,1700),(740,2110),(-740,2110),(-810,1700),(-800,-1000),(-740,-1900)],
        [(-740,430),(740,430),(820,560),(820,960),(720,1110),(-720,1110),(-820,960),(-820,560)], "Uzun, vakur gövde")
    c.flares(p, r0=600, r1=555, x0=760, x1=975, zc=440, floor=400, well=500)
    c.cabin(p, (740,-720,2060), 1070, (650,-330,2010), 1700)
    p.loft("roof", "xy(1700)", rect(650,-330,2010), "xy(1810)", rect(520,-150,1900), note="Kubbeli tavan")
    c.glass(GLASS, [(-640,1160),(640,1160),(580,1630),(-580,1630)], [[(-600,1160),(80,1160),(80,1630),(-330,1630)],[(240,1160),(900,1160),(900,1450),(570,1650),(240,1450)],[(1060,1160),(1720,1160),(1720,1450),(1390,1650),(1060,1450)]])
    m = c.part("metal", "gümüş süsler", METAL)
    goth = lambda w, z0, z1, z2: [(-w,z0),(w,z0),(w,z1),(w*.6,(z1*.35+z2*.65)),(0,z2),(-w*.6,(z1*.35+z2*.65)),(-w,z1)]
    m.py("arch_frame", goth(520, 700, 1400, 1790), 1960, 2125, note="Arkada sivri kemerli kapı çerçevesi")
    m.box("belt", 810, 850, -1000, 1960, 1000, 1050, True, "Gümüş bel çizgisi")
    m.box("rail", 470, 530, -80, 1840, 1860, 1920, True, "Tavan rayı")
    for y in (0, 880, 1720): m.box("rail_leg", 475, 525, y-30, y+30, 1720, 1900, True)
    m.pz("front_bumper", [(-560,-2210),(560,-2210),(850,-2000),(810,-1930),(540,-2110),(-540,-2110),(-810,-1930),(-850,-2000)], 500, 620, note="Ön tampon")
    m.box("rear_bumper", -780, 780, 2080, 2200, 480, 600, note="Arka tampon")
    m.py("grille", [(-300,640),(-300,1080),(0,1230),(300,1080),(300,640)], -2130, -1880, note="Sivri kemerli ızgara")
    m.box("lamp_hook", 640, 960, 1990, 2050, 1640, 1690, True, "Fener kolu")
    a = c.part("glow", "ışıklı arka cam", AMBER); a.py("glow", goth(420, 790, 1370, 1680), 2000, 2150, note="Sıcak ışıklı cam")
    k = c.part("silhouette", "camda tabut gölgesi", "#3A2160"); k.py("coffin_shadow", [(-120,830),(120,830),(230,1290),(130,1500),(-130,1500),(-230,1290)], 2050, 2172, note="Camda tabut gölgesi")
    g = c.part("grille_dark", "ızgara boşlukları", TRIM)
    for x in (-180, 0, 180): g.box("slot", x-45, x+45, -2155, -2050, 690, 1060, note="Izgara boşluğu" if x < 0 else "")
    g.box("sill", 780, 880, -720, 720, 410, 480, True, "Eşik")
    w = c.part("coffin", "tavanda tabut", WOOD2); cof = lambda s: [(-250*s,60+(1-s)*400),(250*s,60+(1-s)*400),(430*s,620),(280*s,1880-(1-s)*400),(-280*s,1880-(1-s)*400),(-430*s,620)]
    w.pz("coffin", cof(1), 1890, 2150, note="Tavandaki tabut")
    n = c.part("coffin_in", "tabutun yeşil içi", GREEN); n.pz("lining", cof(.88), 2100, 2185, note="Yeşil parlayan iç")
    v = c.part("coffin_eyes", "tabuttan bakan gözler", "#FFE94A"); v.py("eye", ngon(60, 6, 105, 2255), 1560, 1790, True, "Kapağın altından bakan göz")
    x = c.part("shade", "gözlerin arkası", INK); x.pz("shade", box2(-215,215,1100,1740), 2160, 2320, note="Karanlıkta biri var")
    d = c.part("lid", "aralık kapak", WOOD); d.px("lid", [(20,2160),(20,2240),(1920,2480),(1920,2390)], -500, 500, note="Arkası aralık kapak")
    d.inside("coffin_plan", "xy", [(-275,30),(275,30),(465,620),(310,1915),(-310,1915),(-465,620)], "Tabut biçimi")
    c.move("lid_creak", ["lid"], "swing", (0, 60, 2190), (1, 0, 0), 4, .9)
    u = c.part("plume", "mor tüyler", LILAC)
    for y in (-60, 1900): cone(u, "plume_low", 40, 1740, 130, 2080, 6, 600, y, "Köşe tüyü" if y < 0 else "", True); cone(u, "plume_top", 130, 2080, 30, 2330, 6, 600, y, "", True)
    o = c.part("lantern", "sallanan fenerler", TRIM); cone(o, "lantern_cap", 130, 1560, 40, 1660, 6, 910, 2020, "Fener şapkası", True); cone(o, "lantern_base", 110, 1290, 110, 1330, 6, 910, 2020, "", True)
    z = c.part("lantern_glow", "fener ışığı", "#FF8A1F"); cone(z, "lantern_light", 80, 1320, 105, 1570, 6, 910, 2020, "Turuncu ışık", True)
    c.move("lanterns", ["lantern", "lantern_glow"], "swing", (0, 2020, 1665), (1, 0, 0), 14, 1.3)
    l = c.part("lamps", "farlar", LAMP); coney(l, "headlamp", 120, -1850, 165, -2110, 540, 880, 8, "Yuvarlak far", True)
    r = c.part("tails", "stoplar", TAIL); r.py("tail", [(590,680),(740,680),(740,960),(665,1090),(590,960)], 2060, 2135, True, "Sivri stop")
    c.wheels(r=440, w=260, rim_r=290, style="dish", rim_color=METAL); return c

def pumpkin():
    c = Car("pumpkin", "Balkabağı coupe"); p = c.part("paint", "boyalı gövde", PUMPKIN)
    c.body(p, [(-1850,430),(-2060,560),(-2090,740),(-1900,900),(-1000,1040),(1500,1080),(2010,1020),(2100,820),(2090,560),(1950,430)],
        [(-420,-2110),(420,-2110),(680,-1880),(780,-1000),(800,1200),(700,1980),(560,2110),(-560,2110),(-700,1980),(-800,1200),(-780,-1000),(-680,-1880)],
        [(-700,420),(700,420),(810,600),(810,860),(640,1090),(-640,1090),(-810,860),(-810,600)], "Tombul alt gövde")
    c.flares(p, r0=640, r1=540, x0=700, x1=1000, zc=450, floor=420, well=510)
    for x in (-420, 0, 420): p.px("hood_rib", [(-1960,820),(-1860,960),(-900,1130),(-700,1130),(-700,900),(-1900,780)], x-130, x+130, note="Kaputta kabak dilimi" if x < 0 else "")
    N = 16; U = [((1 if i % 2 else .9)*.62*math.cos(2*math.pi*(i+.5)/N), (1 if i % 2 else .9)*math.sin(2*math.pi*(i+.5)/N)) for i in range(N)]
    Z = ((980, 1330), (1240, 1370), (1560, 1130), (1790, 700)); Y = 420
    def dome(q, o, nm, note):
        for (z0, r0), (z1, r1) in zip(Z, Z[1:]): q.loft(nm, f"xy({z0})", scaled(U, r0+o, 0, Y), f"xy({z1})", scaled(U, r1+o, 0, Y), note=note if z0 == 980 else "")
    dome(p, 0, "dome", "Dilimli kabak kabin")
    s = c.part("screen", "ön cam", GLASS); dome(s, 28, "screen", "Kabuğa oturan ön cam"); s.inside("screen_view", "xz", [(-560,1160),(560,1160),(430,1650),(-430,1650)]); s.inside("screen_front", "yz", box2(-1200,-120,1000,1750))
    w = c.part("windows", "yan camlar", GLASS); dome(w, 24, "window", "Yan camlar"); w.inside("window_view", "yz", [[(-40,1180),(420,1180),(420,1600),(180,1600)],[(540,1180),(980,1180),(860,1560),(540,1600)]])
    f = c.part("face", "ışıklı kabak yüzü", "#FFE23A"); dome(f, 34, "face", "Arkada kabak yüzü: gözler")
    f.inside("face_view", "xz", [[(120,1230),(600,1330),(560,1450),(330,1690)],[(-560,1450),(-600,1330),(-120,1230),(-330,1690)],[(-85,1090),(85,1090),(0,1240)]]); f.inside("face_back", "yz", box2(900,1950,1000,1700))
    g = c.part("grin", "ışıklı sırıtış", "#FFE23A")
    g.py("grin", [(-600,960),(-440,850),(-400,940),(-260,940),(-220,820),(-60,810),(-20,900),(120,900),(160,815),(300,840),(340,940),(440,940),(470,860),(600,960),(540,740),(400,640),(330,730),(190,730),(150,610),(-120,610),(-160,710),(-300,710),(-340,630),(-520,740)], 2040, 2125, note="Dişli sırıtış arka paneli kaplar")
    t = c.part("trim", "koyu parçalar", TRIM); t.box("rear_lip", -640, 640, 2020, 2140, 440, 550, note="Arka tampon"); t.box("front_lip", -500, 500, -2150, -1980, 460, 560, note="Ön tampon"); t.box("sill", 780, 900, -720, 720, 410, 490, True, "Eşik")
    v = c.part("vine", "sap ve sarmaşık", "#3FBF4F")
    cone(v, "stem_low", 230, 1740, 130, 1940, 6, 0, Y, "Kalın sap"); strut(v, "stem_top", (0, Y, 1920), (0, Y+260, 2240), 170, 170, note="Geriye kıvrılan sap")
    c.move("stem", ["vine"], "swing", (0, Y, 1780), (1, 0, 0), 7, 1.7)
    b = c.part("leaf", "sapın dibindeki yapraklar", "#57D65A"); leaf = [(60,330),(330,130),(480,260),(800,140),(760,420),(960,620),(660,640),(520,840),(360,620),(60,560)]
    b.pz("leaf", leaf, 1765, 1815, True, "Tavanda iri yaprak"); b.box("leaf_mid", -140, 140, 360, 530, 1760, 1820, note="Yaprakların birleştiği yer")
    k = c.part("curl", "yaprak damarı", "#2F8F45"); k.box("leaf_vein", 200, 800, 400, 440, 1800, 1835, True, "Yaprak damarı")
    l = c.part("lamps", "üçgen farlar", LAMP); l.py("headlamp", [(300,700),(610,720),(480,920)], -2080, -1800, True, "Üçgen far")
    r = c.part("tails", "stoplar", TAIL); r.box("tail", 610, 770, 1900, 2030, 700, 960, True, "Köşe stop")
    c.wheels(r=440, w=290, rim_r=285, spokes=5, rim_color="#57D65A"); return c

def bat():
    c = Car("bat", "Yarasa kanatlı spor"); p = c.part("paint", "boyalı gövde", WINE)
    c.body(p, [(-2020,400),(-2140,480),(-1950,620),(-760,850),(900,930),(2040,980),(2090,900),(2060,560),(1960,400)],
        [(-300,-2150),(300,-2150),(700,-1850),(800,-1000),(760,-300),(800,700),(820,1800),(700,2100),(-700,2100),(-820,1800),(-800,700),(-760,-300),(-800,-1000),(-700,-1850)],
        [(-760,390),(760,390),(830,520),(830,780),(620,990),(-620,990),(-830,780),(-830,520)], "Alçak kama gövde")
    c.flares(p, r0=590, r1=540, x0=720, x1=990, zc=430, floor=380, well=495, tops=(0, 50))
    c.cabin(p, (640,-760,1300), 830, (440,-120,560), 1270)
    c.glass(GLASS, [(-560,900),(560,900),(410,1220),(-410,1220)], [[(-480,900),(150,900),(150,1210),(-90,1210)],[(270,900),(900,900),(560,1210),(270,1210)]])
    e = c.part("ears", "yarasa kulakları", TRIM)
    e.loft("ear", "xy(1240)", box2(190,440,80,300), "xy(1640)", box2(400,440,170,210), True, "Tavanda sivri kulak")
    i = c.part("ears_in", "kulak içi", "#FF7FB6"); i.loft("ear_in", "xy(1290)", box2(250,390,270,320), "xy(1530)", box2(370,415,190,235), True, "Pembe kulak içi")
    t = c.part("trim", "koyu parçalar", TRIM)
    t.pz("splitter", [(-320,-2210),(320,-2210),(860,-1850),(820,-1700),(-820,-1700),(-860,-1850)], 370, 430, note="Ön dudak")
    t.box("sill", 760, 900, -760, 760, 370, 460, True, "Eşik")
    t.py("diffuser", [(-700,370),(-620,640),(620,640),(700,370),(560,370),(480,500),(330,370),(170,500),(0,370),(-170,500),(-330,370),(-480,500),(-560,370)], 2000, 2150, note="Kanat biçimli arka panel")
    t.box("shoulder", 180, 420, 1290, 1470, 880, 1130, True, "Kanat omzu")
    t.py("engine_vents", [(-300,1000),(300,1000),(220,900),(-220,900)], 700, 1500, note="Motor kapağı")
    bone = [(250,1000),(290,1190),(600,1660),(680,1900),(750,1720),(1260,2060),(1230,1900),(1430,1330),(1360,1330),(1130,1840),(1040,1190),(970,1190),(1000,1760),(720,1590),(670,1080),(600,1080),(620,1500),(400,1160),(400,1000)]
    mem = [(330,1050),(640,1590),(720,1650),(1190,1950),(1390,1360),(1210,1460),(1005,1215),(840,1330),(635,1110),(500,1190),(400,1040)]
    for sgn, S in ((1, "l"), (-1, "r")):
        g = (lambda q: q) if sgn > 0 else flip
        b = c.part("bone_"+S, "kanat kemikleri", "#4A2C6E"); b.py("bones", g(bone), 1330, 1430, note="Kanat kemikleri")
        q = c.part("wing_"+S, "kanat zarı", "#FF5FA8"); q.py("membrane", g(mem), 1355, 1405, note="Parlak kanat zarı")
        c.move("wing_"+S.upper(), ["bone_"+S, "wing_"+S], "swing", (sgn*300, 1380, 1050), (0, sgn, 0), 12, 1.6)
    l = c.part("lamps", "çekik farlar", LAMP); l.loft("headlamp", "xy(560)", box2(380,640,-1960,-1700), "xy(740)", box2(560,690,-1600,-1450), True, "Çekik far")
    r = c.part("tails", "göz biçimli stoplar", "#FF3B6B"); r.py("tail", [(130,720),(620,960),(720,930),(720,760),(480,670)], 2010, 2135, True, "Kızgın göz biçimli stop")
    w = c.part("fangs", "beyaz dişler", GHOST); w.py("fang", [(150,660),(310,660),(230,430)], 2060, 2190, True, "Vampir dişi")
    u = c.part("glow", "gövde altı ışığı", "#C46BFF"); u.box("underglow", 700, 780, -700, 700, 330, 390, True, "Alttan mor ışık"); u.box("rear_strip", -120, 120, 2050, 2130, 780, 830, note="Orta ışık")
    c.wheels(r=425, w=290, rim_r=290, spokes=5, rim_color="#FF7FB6"); return c

def oldvan():
    c = Car("oldvan", "Eski minibüs"); p = c.part("paint", "boyalı gövde", MOSS)
    c.body(p, [(-1960,450),(-2070,600),(-2060,980),(-1900,1150),(-1700,1200),(2060,1200),(2090,1150),(2090,560),(2000,450)],
        [(-600,-2090),(600,-2090),(790,-1900),(840,-1400),(840,2000),(800,2100),(-800,2100),(-840,2000),(-840,-1400),(-790,-1900)],
        [(-800,440),(800,440),(850,560),(850,1120),(820,1210),(-820,1210),(-850,1120),(-850,560)], "Kısa burunlu yüksek gövde")
    c.flares(p, r0=600, r1=550, x0=780, x1=965, zc=440, floor=420, well=500)
    u = c.part("upper", "solgun üst gövde", CREAM); c.cabin(u, (790,-1780,2060), 1190, (720,-1330,2050), 1900)
    u.loft("roof", "xy(1900)", rect(720,-1330,2050), "xy(2010)", rect(600,-1130,1960), note="Basık tavan")
    c.glass(GLASS, [(-690,1270),(690,1270),(640,1800),(-640,1800)], [[(-1550,1270),(-820,1270),(-820,1800),(-1250,1800)],[(-660,1270),(420,1270),(420,1800),(-660,1800)],[(580,1270),(1800,1270),(1800,1800),(580,1800)]])
    b = c.part("planks", "çakılmış tahtalar", WOOD2)
    for i, (a, d) in enumerate((((560,1360),(1840,1480)), ((560,1700),(1840,1560)))): b.px("plank", [a,(a[0],a[1]+130),(d[0],d[1]+130),d], 740, 850, True, "Cama çakılmış tahta" if i == 0 else "")
    k = c.part("patch", "paslı yama", "#C8603A"); k.px("patch", [(-560,700),(-160,640),(-60,960),(-480,1040)], 800, 868, True, "Yan yama"); k.py("rear_patch", [(-760,640),(-560,610),(-520,860),(-740,840)], 2000, 2165, note="Arka yama")
    # arka: soldaki kapı kapalı, sağdaki aralık; içeriden biri bakıyor
    k2 = c.part("dark", "karanlık iç", INK); k2.box("inside", 0, 680, 1900, 2110, 640, 1830, note="Aralık kapının ardındaki karanlık")
    y = c.part("peek", "karanlıktan bakan gözler", GREEN); y.py("peek_eye", ngon(105, 8, 210, 1430), 2050, 2135, note="Yeşil göz"); y.py("peek_eye", ngon(85, 8, 450, 1400), 2050, 2135); y.py("peek_grin", [(130,1180),(230,1120),(420,1110),(540,1190),(420,1210),(230,1220)], 2050, 2130, note="Gülüş")
    q = c.part("pupils", "göz bebekleri", INK); q.box("pupil", 190, 240, 2100, 2150, 1390, 1480, note="Göz bebeği"); q.box("pupil", 430, 475, 2100, 2150, 1360, 1440)
    e = c.part("door_a", "kapalı arka kapı", MOSS); e.box("left_door", -720, -20, 2040, 2150, 620, 1850, note="Kapalı kapı")
    g = c.part("door_a_glow", "kapı penceresi", AMBER); g.box("left_window", -600, -150, 2100, 2165, 1260, 1720, note="Sıcak ışıklı pencere")
    t = c.part("trim", "koyu parçalar", TRIM); t.box("muntin", -395, -355, 2120, 2180, 1240, 1740, note="Pencere çıtası"); t.box("muntin", -620, -130, 2125, 2175, 1470, 1510)
    an = math.radians(66); hx, hy = 740, 2120; f = lambda s, w: (round(hx-s*math.cos(an)+w*math.sin(an), 1), round(hy+s*math.sin(an)+w*math.cos(an), 1))
    sl = lambda a, z, w0, w1: [f(a, w0), f(z, w0), f(z, w1), f(a, w1)]
    o = c.part("door_b", "gıcırdayan arka kapı", MOSS); o.pz("right_door", sl(0, 690, -40, 40), 640, 1850, note="Aralık kapı")
    og = c.part("door_b_glow", "aralık kapının camı", AMBER); og.pz("right_window", sl(130, 560, -55, 55), 1260, 1720, note="Kapı camı")
    ob = c.part("door_b_bar", "kapı çıtası ve kolu", TRIM); ob.pz("right_bar", sl(320, 360, -65, 65), 1240, 1740, note="Pencere çıtası"); ob.pz("knob", sl(590, 660, -75, 75), 1000, 1080, note="Kapı kolu")
    c.move("back_door", ["door_b", "door_b_glow", "door_b_bar"], "swing", (hx, hy, 1200), (0, 0, 1), 14, .7)
    m = c.part("metal", "tamponlar ve soba borusu", "#A9A6BC")
    m.box("front_bumper", -820, 820, -2170, -2040, 480, 610, note="Ön tampon"); m.loft("rear_bumper", "yz(-840)", box2(2060,2230,430,550), "yz(840)", box2(2060,2230,490,610), note="Yamuk arka tampon")
    strut(m, "chimney", (-450, -500, 1950), (-540, -460, 2420), 170, note="Eğri soba borusu"); m.box("chimney_cap", -680, -400, -600, -320, 2400, 2470, note="Boru şapkası")
    m.box("grille", -420, 420, -2110, -2000, 720, 800, note="Izgara"); m.box("grille", -420, 420, -2110, -2000, 860, 940)
    r0 = c.part("rack", "tavan rafı", WOOD); r0.box("rack_side", 560, 630, -300, 1800, 2040, 2130, True, "Tavan rafı")
    for yy in (-300, 700, 1730): r0.box("rack_bar", -640, 640, yy, yy+80, 1980, 2070, note="Raf çıtası" if yy < 0 else "")
    s = c.part("luggage", "bavullar", "#A24A7A"); s.box("case", -480, 60, 60, 640, 2060, 2360, note="Büyük bavul"); s.box("case_small", 140, 520, 100, 560, 2060, 2260, note="Küçük bavul")
    s2 = c.part("straps", "bavul kayışları", AMBER); s2.box("strap", -380, -310, 40, 660, 2055, 2380, note="Kayış"); s2.box("strap", -110, -40, 40, 660, 2055, 2380)
    # tavanda arkaya bakan kara kedi
    h = c.part("cat", "kara kedi", "#3A2E5E"); X, Y = 230, 1420
    cone(h, "cat_body", 230, 2050, 150, 2420, 8, X, Y, "Oturan kara kedi"); cone(h, "cat_head", 165, 2390, 205, 2500, 8, X, Y+30, "Kedinin başı"); cone(h, "cat_crown", 205, 2500, 150, 2640, 8, X, Y+30)
    for d in (-1, 1): h.loft("cat_ear", "xy(2600)", box2(X+d*105-60, X+d*105+60, Y-20, Y+80), "xy(2790)", box2(X+d*135-12, X+d*135+12, Y+20, Y+44), note="Kulak" if d < 0 else "")
    ey = c.part("cat_eyes", "kedi gözleri", "#FFE94A"); 
    for d in (-1, 1): ey.py("cat_eye", ngon(46, 6, X+d*78, 2525), Y+120, Y+245, note="Sarı göz" if d < 0 else "")
    tl = c.part("cat_tail", "kedi kuyruğu", "#3A2E5E"); tl.py("cat_tail", [(X+120,2060),(X+120,2150),(X+290,2160),(X+350,2330),(X+290,2480),(X+370,2520),(X+450,2330),(X+350,2060)], Y-110, Y-30, note="Kıvrık kuyruk")
    c.move("cat_tail", ["cat_tail"], "swing", (X+140, Y-70, 2100), (0, 0, 1), 24, 1.1)
    l = c.part("lamps", "farlar", LAMP); coney(l, "headlamp", 130, -1900, 170, -2130, 560, 850, 8, "Yuvarlak far", True)
    r = c.part("tails", "stoplar", TAIL); r.box("tail", 725, 830, 2060, 2150, 760, 1040, True, "Dik stop")
    c.wheels(r=440, w=270, rim_r=280, style="dish", rim_color=CREAM); return c

ALL = [hotrod, hearse, pumpkin, bat, oldvan]
