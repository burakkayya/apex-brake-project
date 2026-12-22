import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
GLASS, TRIM, LAMP, TAIL, CREAM, RUBBER = "#27405C", "#3A3F4A", "#FFF3C4", "#FF3B30", "#FFF1D2", "#2B2D33"
AMBER, RUST, TEAL, METAL = "#E9A23B", "#B5482A", "#21B6A8", "#C9CDD1"

def ngon(x, z, r, n=8): return [(x+r*math.cos(2*math.pi*(i+.5)/n), z+r*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)]
def rc(hw, y0, y1): return [(-hw, y0), (hw, y0), (hw, y1), (-hw, y1)]
def sun(cy, cz, r, k=8): return [(cy+(r if i % 2 == 0 else r*.6)*math.sin(math.pi*i/k), cz+(r if i % 2 == 0 else r*.6)*math.cos(math.pi*i/k)) for i in range(2*k)]
def strip(pts, t):
    """Kırık çizgi boyunca sabit kalınlıkta tek çokgen: boru kafes, köşelerde fazladan yüzey üretmeden."""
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

def buggy():
    c = Car("buggy", "Kumul buggy'si"); p = c.part("paint", "boyalı gövde", AMBER)
    c.body(p, [(-2010,430),(-2090,560),(-2010,700),(-820,980),(1000,980),(1120,700),(1120,430)],
        [(-300,-2110),(300,-2110),(600,-900),(600,900),(500,1130),(-500,1130),(-600,900),(-600,-900)],
        [(-460,400),(460,400),(600,560),(600,860),(490,1000),(-490,1000),(-600,860),(-600,560)])
    pocket_z(p, "cockpit", rc(470, -580, 700), 1000, 430, "Açık kokpit")
    for i, y in enumerate((-1300, 1300)): p.px("fender", arch(y, 460, 535, 45, 25, 155), 700, 1020, True, "Lastiğin üstünde duran çamurluk" if i == 0 else "")
    p.px("roof", [(-440,1590),(-440,1640),(530,1690),(530,1640)], -560, 560, note="Güneşlik tavan")
    g = c.part("cage", "boru kafes", TEAL)
    g.px("side_rail", strip([(-860,900),(-430,1580),(520,1630),(1060,1270),(1760,980),(1860,520)], 75), 490, 565, True, "Yan kafes borusu")
    g.px("main_hoop", strip([(640,900),(500,1600)], 75), 490, 565, True, "Ana çember")
    g.px("brace", strip([(620,1000),(1080,1260)], 60), 497, 558, True)
    for y, z in ((-430,1540), (490,1590), (1690,990)): g.box("cross_bar", -500, 500, y, y+70, z-35, z+35, note="Ara boru" if y == -430 else "")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("rear_frame", -430, 430, 1050, 1900, 430, 540, note="Arka şasi")
    for y in (-1360, 1240): t.box("axle_arm", 250, 760, y, y+120, 410, 510, True, "Salıncak" if y < 0 else "")
    t.py("fender_stay", [(400,760),(400,840),(760,1035),(760,985)], -1335, -1265, True, "Ön çamurluk ayağı")
    t.box("rear_stay", 540, 760, 1265, 1335, 990, 1040, True)
    t.pz("front_bar", [(-300,-2190),(300,-2190),(560,-1980),(500,-1930),(270,-2110),(-270,-2110),(-500,-1930),(-560,-1980)], 560, 640, note="Boru ön tampon")
    t.pz("skid", [(-240,-2180),(240,-2180),(400,-1700),(-400,-1700)], 400, 470, note="Karın koruması")
    t.box("rear_bar", -600, 600, 1890, 1980, 520, 610, note="Arka tampon")
    t.box("dash", -480, 480, -640, -520, 880, 1060, note="Gösterge tablosu")
    t.box("lamp_bar", -480, 480, -440, -370, 1630, 1690, note="Tavan ışık çubuğu")
    t.py("steering", ngon(250, 1080, 130), -430, -395, note="Direksiyon")
    s = c.part("seats", "koltuklar ve güneş amblemi", RUST)
    s.px("seat", [(-150,560),(-150,760),(300,740),(420,1270),(540,1270),(480,560)], 60, 430, True, "Yarış koltuğu")
    s.px("sun", sun(-60, 710, 105), 610, 640, True, "Güneş amblemi")
    w = c.part("white", "numara yuvarlağı", CREAM)
    w.px("roundel", ngon(-60, 710, 148, 10), 590, 618, True, "Amblem zemini")
    w.pz("flag_pole", ngon(-530, 1720, 14, 4), 980, 2250, note="Kumulda görünmek için bayrak direği")
    m = c.part("metal", "motor ve egzoz", METAL)
    m.box("engine", -270, 270, 1060, 1600, 540, 940, note="Açıkta arka motor")
    for y in (1130, 1300, 1470): m.box("cylinder", -400, 400, y, y+90, 640, 860, note="Silindirler" if y == 1130 else "")
    m.loft("exhaust", "xz(-1590)", ngon(170, 800, 60, 6), "xz(-2150)", ngon(170, 1080, 95, 6), True, "Yukarı bakan egzoz")
    for i, y in enumerate((-1200, 1130)): m.py("damper", [(400,930),(470,970),(790,560),(720,520)], y, y+70, True, "Amortisör" if i == 0 else "")
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", ngon(300, 900, 135), -1830, -1660, True, "Burun üstünde iri far")
    for x in (130, 370): l.py("roof_lamp", ngon(x, 1740, 92, 6), -470, -390, True, "Tavan farları" if x == 130 else "")
    r = c.part("tails", "stoplar ve bayrak", TAIL)
    r.box("tail", 400, 580, 1970, 2010, 520, 610, True, "Stop")
    r.px("flag", [(1720,2240),(1720,2010),(2130,2125)], -545, -515, note="Üçgen bayrak")
    c.wheels(r=465, w=320, rim_r=270, spokes=5, rim_color="#FFF1D2"); return c

def raid():
    c = Car("raid", "Ralli pikabı"); p = c.part("paint", "boyalı gövde", TEAL)
    c.body(p, [(-1960,520),(-2080,640),(-2060,800),(-1900,900),(-700,1110),(2080,1130),(2110,760),(1880,520)],
        [(-620,-2090),(620,-2090),(840,-1800),(860,-900),(780,-500),(780,600),(880,900),(860,2110),(-860,2110),(-880,900),(-780,600),(-780,-500),(-860,-900),(-840,-1800)],
        [(-800,500),(800,500),(890,600),(890,960),(800,1150),(-800,1150),(-890,960),(-890,600)])
    c.cabin(p, (740,-680,800), 1060, (590,-60,640), 1640, "Ortaya oturan alçak kabin")
    c.flares(p, r0=690, r1=620, x0=610, x1=1030, zc=470, floor=440, well=545, tops=(0,30))
    pocket_z(p, "bed", rc(620, 880, 1990), 1130, 260, "Açık kasa")
    p.loft("scoop", "xy(1620)", [(-230,20),(230,20),(230,600),(-230,600)], "xy(1760)", [(-190,60),(190,60),(190,360),(-190,360)], note="Tavan hava girişi")
    p.box("mirror_cap", 640, 920, -500, -390, 1130, 1250, True, "Yan ayna")
    c.glass(GLASS, [(-580,1150),(580,1150),(500,1580),(-500,1580)], [[(-480,1160),(130,1160),(130,1580),(-60,1580)], [(210,1160),(700,1160),(600,1580),(210,1580)]])
    s = c.part("stripe", "turuncu desen", "#FF8A3C")
    s.px("slash", [(-520,560),(-260,560),(60,1000),(-200,1000)], 770, 802, True, "Eğik kapı şeritleri")
    s.px("slash", [(-160,560),(-60,560),(260,1000),(160,1000)], 770, 802, True)
    s.px("hood_band", [(-1890,880),(-1890,925),(-720,1130),(-720,1080)], 180, 420, True, "Kaput şeritleri")
    s.py("spare_rim", ngon(0, 1330, 210, 10), 1130, 1175, note="Yedek jantı")
    s.py("spare_rim", ngon(0, 1330, 210, 10), 1830, 1870)
    k = c.part("spare", "yedek lastikler", RUBBER)
    k.py("spare_front", ngon(0, 1330, 400, 10), 1160, 1430, note="Kasada iki dik yedek lastik")
    k.py("spare_rear", ngon(0, 1330, 400, 10), 1570, 1840)
    w = c.part("white", "numara panosu", CREAM)
    w.px("plate", [(330,640),(620,640),(620,960),(330,960)], 770, 805, True, "Boş numara panosu")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.px("skid", [(-2180,560),(-2130,680),(-1960,680),(-1700,420),(-1840,420)], -560, 560, note="Eğimli alt koruma")
    t.box("grille", -430, 430, -2100, -1950, 700, 800, note="Izgara")
    t.box("sill", 740, 900, -560, 560, 440, 560, True, "Yan eşik")
    t.px("bed_rail", strip([(840,1080),(800,1690),(1010,1690),(2040,1160)], 70), 560, 630, True, "Kasa kafesi")
    t.box("bed_cross", -560, 560, 780, 850, 1640, 1710)
    t.box("bed_mid", -560, 560, 1470, 1530, 1130, 1440, note="Lastik bağı")
    t.box("rear_bar", -760, 760, 2090, 2180, 600, 700, note="Arka tampon")
    t.box("flap", 760, 1000, 1890, 1930, 250, 620, True, "Paçalık")
    t.box("lamp_rail", -520, 520, -60, 10, 1630, 1700, note="Tavan ışık rayı")
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", [(470,740),(780,700),(780,860),(520,860)], -2090, -1750, True, "Çekik far")
    for x in (125, 370): l.py("roof_lamp", ngon(x, 1770, 104, 6), -100, -20, True, "Tavan projektörleri" if x == 125 else "")
    r = c.part("tails", "stoplar", TAIL)
    r.box("tail", 640, 820, 2050, 2130, 850, 1060, True, "Dik stop")
    c.wheels(r=470, w=330, rim_r=265, spokes=6, rim_color="#FF8A3C"); return c

def safari():
    c = Car("safari", "Safari 4x4"); p = c.part("paint", "boyalı gövde", "#8B9A46")
    c.body(p, [(-1960,480),(-1980,560),(-1980,1090),(-1930,1130),(1880,1130),(1880,480)],
        [(-800,-1990),(800,-1990),(860,-1900),(860,1890),(-860,1890),(-860,-1900)],
        [(-860,460),(860,460),(860,1080),(820,1140),(-820,1140),(-860,1080)])
    c.cabin(p, (820,-820,1870), 1100, (760,-700,1840), 1800, "Dik camlı kutu kabin")
    for y in (-1300, 1300): p.px("fender", [(y-700,860),(y-540,1030),(y+540,1030),(y+700,860),(y+700,800),(y-700,800)], 820, 1020, True, "Köşeli çamurluk" if y < 0 else "")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, 460, 540), 1150, 520, "Teker boşluğu" if i == 0 else "")
    p.box("hood_step", -480, 480, -1900, -860, 1120, 1175, note="Kaput basamağı")
    p.box("mirror_cap", 780, 1040, -800, -710, 1220, 1430, True, "Yan ayna")
    c.glass(GLASS, [(-700,1210),(700,1210),(660,1720),(-660,1720)], [[(-680,1210),(20,1210),(20,1720),(-590,1720)], [(110,1210),(860,1210),(860,1720),(110,1720)], [(950,1210),(1750,1210),(1750,1720),(950,1720)]])
    s = c.part("cream", "tavan ve yaban çizgileri", CREAM)
    s.loft("roof", "xy(1790)", rc(790, -760, 1880), "xy(1880)", rc(740, -700, 1820), note="Açık renk tavan")
    s.box("lookout_roof", -680, 680, -380, 1440, 2190, 2260, note="Yükselen gözlem tavanı")
    for y, a in ((-470, 60), (-240, 60), (-10, 60), (220, 60)):
        s.px("stripe", [(y,620),(y+70+a,850),(y+20,1070),(y+150,1070),(y+160+a,850),(y+80,620)], 850, 885, True, "Zebra çizgisi" if y == -470 else "")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("grille", -480, 480, -2010, -1900, 700, 1040, note="Izgara")
    t.box("front_bumper", -900, 900, -2120, -1960, 480, 640, note="Düz ön tampon")
    t.px("bull_post", strip([(-2080,600),(-2140,980),(-2000,1120)], 70), 300, 370, True, "Ön koruma borusu")
    t.box("bull_bar", -560, 560, -2175, -2105, 870, 940)
    t.box("rear_bumper", -860, 860, 1860, 2010, 480, 610, note="Arka tampon")
    t.box("sill", 800, 980, -640, 640, 400, 490, True, "Basamak")
    for y in (-330, 1330): t.box("lookout_post", 570, 630, y, y+60, 1870, 2200, True, "Gözlem tavanı ayağı" if y < 0 else "")
    t.box("hatch", -600, 600, -300, 1360, 1870, 1905, note="Tavan açıklığı")
    t.py("spare", ngon(180, 1100, 400, 12), 1870, 2110, note="Arka kapıda yedek lastik")
    for x in (-660, -400): t.box("ladder_rail", x, x+45, 1880, 1950, 700, 1880, note="Arka merdiven" if x == -660 else "")
    for z in (900, 1180, 1460): t.box("ladder_step", -660, -355, 1885, 1945, z, z+45)
    k = c.part("canvas", "branda ve bidonlar", RUST)
    k.py("rolled_canvas", ngon(700, 2120, 62, 6), -300, 1360, True, "Sarılı yan branda")
    k.box("spare_cap", 60, 300, 2100, 2150, 980, 1220, note="Yedek lastik göbeği")
    k.box("jerrycan", -790, -500, -1760, -1500, 1130, 1330, note="Çamurluk üstünde su bidonu")
    k.box("jerrycan", 500, 790, -1760, -1500, 1130, 1330)
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", ngon(640, 880, 135), -2030, -1900, True, "Yuvarlak far")
    l.py("roof_lamp", ngon(420, 1940, 95), -760, -660, True, "Tavan farı")
    r = c.part("tails", "stoplar", TAIL)
    r.box("tail", 690, 840, 1840, 1915, 720, 980, True, "Dik stop")
    c.wheels(r=460, w=290, rim_r=275, style="dish", rim_color="#FFF1D2"); return c

def rusty():
    c = Car("rusty", "Paslı kupa"); p = c.part("paint", "paslı gövde", RUST)
    c.body(p, [(-1960,430),(-2010,560),(-1970,980),(-1880,1050),(150,1090),(1250,1090),(1760,960),(2060,700),(2080,500),(2000,430)],
        [(-330,-2020),(330,-2020),(470,-1900),(700,-300),(720,900),(560,1900),(430,2090),(-430,2090),(-560,1900),(-720,900),(-700,-300),(-470,-1900)],
        [(-700,410),(700,410),(740,520),(740,900),(600,1100),(-600,1100),(-740,900),(-740,520)])
    c.cabin(p, (640,-60,1560), 1030, (520,250,980), 1450, "Basık, küçük kabin")
    c.flares(p, r0=650, r1=540, x0=440, x1=1000, zc=440, floor=420, well=500)
    pocket_z(p, "engine_bay", rc(300, -1500, -560), 1100, 260, "Kaputsuz motor yuvası")
    c.glass(GLASS, [(-500,1120),(500,1120),(440,1400),(-440,1400)], [[(170,1120),(820,1120),(820,1400),(300,1400)]])
    a = c.part("patch", "başka araçtan parçalar", AMBER)
    a.px("odd_door", [(-150,520),(660,520),(660,920),(-150,920)], 640, 752, note="Yalnız solda, renk tutmayan kapı")
    a.box("roof_patch", -260, 180, 380, 760, 1440, 1466, note="Tavan yaması")
    d = c.part("rust", "koyu pas lekeleri", "#75301F")
    d.px("rust_low", [(-180,440),(-120,600),(80,540),(260,680),(420,560),(660,620),(720,440)], -752, -690, note="Sağ kapı altında pas")
    d.box("trunk_patch", -330, 120, 1290, 1600, 900, 1096, note="Bagaj yaması")
    d.px("hood_rust", [(-1840,1040),(-1840,1068),(-1560,1074),(-1560,1040)], -340, 210)
    m = c.part("metal", "motor ve egzozlar", METAL)
    m.box("block", -230, 230, -1430, -620, 830, 1130, note="Açıkta iri motor")
    m.loft("blower", "xy(1120)", rc(170, -1330, -740), "xy(1290)", rc(130, -1290, -780), note="Hava kompresörü")
    for y in (-1240, -1040, -840): m.box("intake", -210, 210, y, y+110, 1270, 1370, note="Hava boğazları" if y == -1240 else "")
    for y in (-650, -450): m.py("header", [(540,880),(540,970),(780,900),(840,540),(760,540),(715,830)], y, y+80, True, "Egzoz boruları" if y == -650 else "")
    m.px("side_pipe", [(-700,470),(-700,570),(760,570),(860,640),(860,530),(780,470)], 750, 870, True, "Yan egzoz")
    m.pz("front_bumper", [(-760,-2160),(760,-2160),(880,-2030),(820,-1980),(700,-2070),(-700,-2070),(-820,-1980),(-880,-2030)], 470, 580, note="Krom ön tampon")
    m.box("rear_bumper", -640, 640, 2080, 2170, 480, 580, note="Krom arka tampon")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.py("grille", [(-260,620),(260,620),(300,980),(-300,980)], -2040, -1900, note="Dik ızgara")
    t.box("chassis", -420, 420, -2080, 2100, 420, 500, note="Şasi")
    t.box("board", 640, 960, -700, 700, 400, 460, True, "Yan basamak")
    t.box("lamp_stalk", 330, 640, -1900, -1840, 800, 850, True, "Far ayağı")
    w = c.part("cream", "ızgara çubukları ve bavul", "#E8C98A")
    for x in (-190, -30, 130): w.box("bar", x, x+60, -2065, -2030, 640, 960, note="Izgara çubukları" if x == -190 else "")
    w.box("case", -330, 330, 1660, 1990, 850, 1130, note="Bagajda eski bavul")
    w.py("blind_lamp", ngon(-560, 860, 150, 10), -2010, -1790, note="Yanmayan sağ far")
    l = c.part("lamps", "tek far", LAMP)
    l.py("headlamp", ngon(560, 860, 150, 10), -2010, -1790, note="Çalışan sol far")
    r = c.part("tails", "stoplar", TAIL)
    r.py("tail", ngon(760, 740, 85), 1800, 1900, True, "Yuvarlak stop")
    r.box("strap", -345, 345, 1790, 1850, 840, 1145, note="Bavul kayışı")
    c.wheels(r=440, w=290, rim_r=260, spokes=5, rim_color="#E8C98A"); return c

def trek():
    c = Car("trek", "Arazi vagonu"); p = c.part("paint", "boyalı gövde", CREAM)
    c.body(p, [(-1880,480),(-1990,620),(-2030,940),(-1960,1010),(-700,1060),(1960,1060),(2010,980),(2010,620),(1920,480)],
        [(-760,-2040),(760,-2040),(880,-1880),(890,-900),(890,1900),(840,2020),(-840,2020),(-890,1900),(-890,-900),(-880,-1880)],
        [(-820,460),(820,460),(900,580),(900,920),(820,1070),(-820,1070),(-900,920),(-900,580)])
    c.cabin(p, (790,-760,1700), 1020, (680,-300,2040), 1600, "Arka camı öne yatan uzun kabin")
    c.flares(p, r0=640, r1=580, zc=460, well=525, x1=1010, floor=440)
    p.box("mirror_cap", 680, 950, -600, -490, 1120, 1240, True, "Yan ayna")
    c.glass(GLASS, [(-640,1120),(640,1120),(570,1540),(-570,1540)],
        [[(-570,1120),(180,1120),(180,1540),(-240,1540)], [(270,1120),(1000,1120),(1000,1540),(270,1540)], [(1090,1120),(1640,1120),(1890,1540),(1090,1540)]])
    for n, col, z, h in (("rust", RUST, 0, 80), ("orange", "#F07C2E", 80, 80), ("amber", "#F6B93B", 160, 80)):
        q = c.part(n, "kuşak", col); z += 640
        q.px("side_band", [(-640,z),(420,z),(640,z+60),(640,z+60+h),(420,z+h),(-640,z+h)], 885, 912, True, "Yükselen yan kuşak")
        x = -240+(z-640)*2; q.px("hood_band", [(-1950,1000),(-1950,1025),(-780,1071),(-780,1040)], x, x+160, note="Kaput kuşağı")
    o = c.part("tent", "tavan çadırı", "#F07C2E")
    o.px("tent", [(20,1720),(1760,1720),(1760,2230),(1660,2230)], -560, 560, note="Kama gibi açılan tavan çadırı")
    g = c.part("mesh", "çadır penceresi", GLASS)
    g.px("tent_window", [(980,1790),(1640,1790),(1640,2110),(1560,2110)], -575, 575, note="Çadırın yan penceresi")
    g.box("tent_door", -330, 330, 1740, 1775, 1790, 2110)
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("tent_base", -620, 620, -40, 1820, 1670, 1730, note="Çadır tabanı")
    for y in (80, 1620): t.box("rack_leg", -600, 600, y, y+70, 1590, 1680, note="Portbagaj ayağı" if y == 80 else "")
    t.box("grille", -420, 420, -2050, -1900, 740, 920, note="Izgara")
    t.pz("front_bumper", [(-700,-2170),(700,-2170),(920,-1990),(920,-1850),(-920,-1850),(-920,-1990)], 480, 640, note="Ön tampon")
    t.box("rear_bumper", -880, 880, 1960, 2170, 480, 620, note="Arka tampon")
    t.box("sill", 800, 980, -640, 640, 400, 500, True, "Basamak")
    t.pz("spare", ngon(0, -1420, 330, 10), 1000, 1190, note="Kaputta yedek lastik")
    for x in (430, 660): t.px("ladder_rail", strip([(2090,620),(2090,1500),(1790,1700)], 45), x, x+45, note="Arka merdiven" if x == 430 else "")
    for z in (850, 1200): t.box("ladder_step", 440, 700, 2070, 2110, z, z+45)
    m = c.part("metal", "yedek jant", METAL)
    m.pz("spare_rim", ngon(0, -1420, 180, 8), 1180, 1215, note="Yedek jantı")
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", ngon(620, 830, 125, 6), -2070, -1880, True, "Yuvarlak far")
    r = c.part("tails", "stoplar", TAIL)
    r.box("tail", 740, 860, 1940, 2035, 700, 980, True, "Dik stop")
    c.wheels(r=460, w=290, rim_r=280, spokes=5, rim_color="#F6B93B"); return c

ALL = [buggy, raid, safari, rusty, trek]
if __name__ == "__main__":
    d = sys.argv[1]; cs = [f() for f in ALL]
    for c in cs: c.write(d)
    L = ["partdown 2", 'assembly "Çöl araçları" {'] + [f'  use {c.key} = assembly("{c.key}.asm")' for c in cs] + [""]
    for i, c in enumerate(cs):
        x = (0, -2700, 2700, -5400, 5400)[i]
        if i: L.append(f"  joint {c.key}_place = fixed({cs[0].key}.paint.base, {c.key}.paint.base, same_way: true, offset_a: place(origin: [{x}, 0, 0], z: [0, 0, 1], x: [1, 0, 0]))")
    open(os.path.join(d, "main.asm.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L + ["}", ""]))
