"""Volkan'ın dört yeni aracı. Oyuncu aracı Magma ayrı üretilir: magma.py. Sol taraf +X."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
GLASS, TRIM, LAMP, TAIL, CREAM = "#27405C", "#3A3F4A", "#FFF3C4", "#FF3B30", "#FFF1D2"
LAVA, HOT, ROCK, METAL, STEEL = "#FF5A1F", "#FFC23D", "#6A5656", "#C9CDD1", "#8D99A3"

def ngon(x, z, r, n=8): return [(x+r*math.cos(2*math.pi*(i+.5)/n), z+r*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)]
def rc(hw, y0, y1): return [(-hw, y0), (hw, y0), (hw, y1), (-hw, y1)]
def bx(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def star(cy, cz, r, k, inner=.45, wide=.3):
    """Kolları geniş uçlu çark; tek çokgen."""
    return [(cy+q*math.cos(2*math.pi*(i+d)/k), cz+q*math.sin(2*math.pi*(i+d)/k)) for i in range(k) for d, q in ((-wide, r), (wide, r), (.5, r*inner))]
def shift(poly, dx, dy, k=1.0):
    cx, cy = sum(p[0] for p in poly)/len(poly), sum(p[1] for p in poly)/len(poly)
    return [(cx+dx+(x-cx)*k, cy+dy+(y-cy)*k) for x, y in poly]
def strip(pts, t):
    """Kırık çizgi boyunca sabit kalınlıkta tek çokgen."""
    h, L, R = t/2, [], []
    d = [((b[0]-a[0])/math.dist(a, b), (b[1]-a[1])/math.dist(a, b)) for a, b in zip(pts, pts[1:])]
    for i, (x, y) in enumerate(pts):
        a, b = d[max(i-1, 0)], d[min(i, len(d)-1)]
        k = h/(1+a[0]*b[0]+a[1]*b[1]); nx, ny = -(a[1]+b[1])*k, (a[0]+b[0])*k
        L.append((x+nx, y+ny)); R.append((x-nx, y-ny))
    return L + R[::-1]
def shard(p, n, base, z0, dx, dy, z1, k=.12, mir=True, note=""):
    p.loft(n, f"xy({z0:g})", base, f"xy({z1:g})", shift(base, dx, dy, k), mir, note)

def crusher():
    c = Car("crusher", "Kaya ezici"); p = c.part("paint", "boyalı gövde", HOT)
    c.body(p, [(-1960,440),(-2050,560),(-2050,1000),(-1960,1080),(-620,1080),(-520,900),(1980,900),(2060,820),(2060,560),(1980,440)],
        [(-780,-2060),(780,-2060),(880,-1900),(880,2070),(-880,2070),(-880,-1900)],
        [(-800,420),(800,420),(890,520),(890,1000),(820,1090),(-820,1090),(-890,1000),(-890,520)])
    c.flares(p, r0=665, r1=610, zc=480, well=540, x1=1045, floor=400)
    p.loft("engine_hood", "xy(1060)", bx(-800,-40,-1960,-640), "xy(1600)", bx(-740,-80,-1880,-640), note="Sağda motor bölümü, solda yarım kabin")
    p.box("cab_back", 40, 820, -760, -640, 1060, 2130, note="Kabin arka duvarı")
    p.box("cab_door", 780, 840, -1660, -760, 1060, 1400, note="Alçak kapı")
    p.pz("cab_roof", [(0,-2010),(800,-2010),(880,-1900),(880,-600),(0,-600)], 2130, 2220, note="Taş siperli kabin tavanı")
    p.loft("hopper", "xy(1120)", rc(520, 0, 1250), "xy(2050)", rc(960, -480, 1820), note="Yukarı açılan taş hunisi")
    p.loft("hopper_space", "xy(1300)", rc(505, 30, 1230), "xy(2050)", rc(880, -400, 1740), cut=True, note="Huninin içi")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("grille", -690, -130, -1990, -1850, 1130, 1500, note="Dik radyatör ızgarası")
    t.pz("push_bar", [(-760,-2230),(760,-2230),(980,-2060),(980,-1960),(-980,-1960),(-980,-2060)], 380, 700, note="Kalın ön tampon")
    t.box("cab_post", 60, 130, -1960, -1890, 1060, 2150, note="Kabin direkleri"); t.box("cab_post", 750, 820, -1960, -1890, 1060, 2150)
    t.box("hopper_frame", 420, 540, 60, 1200, 880, 1180, True, "Huni ayağı")
    t.box("sill", 800, 1000, -620, 620, 330, 470, True, "Basamak")
    t.px("stack", [(-900,1500),(-740,1500),(-740,2280),(-820,2420),(-900,2420)], -640, -500, note="Yüksek egzoz bacası")
    t.box("dash", 150, 740, -1800, -1640, 1060, 1330, note="Gösterge paneli")
    t.box("seat", 230, 660, -960, -780, 1060, 1750, note="Koltuk")
    t.box("chute", -420, 420, 1900, 2200, 560, 640, note="Arka oluk")
    d = c.part("stripes", "tampon şeritleri", CREAM)
    for x in (110, 480): d.py("stripe", [(x,400),(x+150,400),(x+260,680),(x+110,680)], -2242, -2200, True, "Eğik uyarı şeridi" if x == 110 else "")
    d.px("side_stripe", [(-560,640),(560,640),(500,760),(-500,760)], 880, 905, True, "Yan şerit")
    d.px("rib", [(300,1210),(420,1210),(420,1330),(300,1330)], 560, 575, True)
    f = c.part("flywheel", "volan çarkları", LAVA)
    f.px("flywheel", ngon(300, 1230, 360, 12), 1000, 1070, True, "Taş kıran çenenin volanı")
    f.px("shaft", ngon(300, 1230, 80, 6), -1110, 1110, note="Volan mili")
    k = c.part("flywheel_arms", "volan kolları", CREAM); k.px("arms", star(300, 1230, 290, 4, .3, .2), 1060, 1100, True, "Dönüşü gösteren kollar")
    c.move("flywheel", ["flywheel", "flywheel_arms"], "spin", (0, 300, 1230), (1, 0, 0), 420)
    r = c.part("rocks", "taşlar", ROCK)
    for x, y, s, h in ((-360, 180, 400, 2270), (340, 420, 430, 2400), (-260, 1030, 450, 2470), (400, 1200, 350, 2290)):
        q = ngon(x, y, s, 6); r.loft("rock", "xy(1880)", q, f"xy({h})", shift(q, 40, 30, .72), note="Hunideki taş" if s == 380 else "")
    e = c.part("embers", "kor taşlar", LAVA)
    for x, y, s, h in ((60, -60, 240, 2170), (30, 760, 300, 2300), (-560, 620, 210, 2190), (60, 1400, 230, 2190)):
        q = ngon(x, y, s, 5); e.loft("ember", "xy(1900)", q, f"xy({h})", shift(q, -20, 10, .68), note="Kor parça" if y == 40 else "")
    c.move("load", ["rocks", "embers"], "slide", (0, 700, 1900), (0, 0, 1), 28, 5)
    s = c.part("suit", "sürücü", LAVA)
    s.loft("torso", "xy(1180)", bx(260,640,-1180,-950), "xy(1640)", bx(220,680,-1130,-950), note="Sürücünün gövdesi")
    for x in (225, 565): s.loft("arm", "xz(1120)", bx(x,x+110,1440,1570), "xz(1660)", bx(x+(45 if x < 400 else -45),x+110+(45 if x < 400 else -45),1300,1430), note="Direksiyona uzanan kol" if x == 225 else "")
    h = c.part("helmet", "kask", CREAM)
    h.loft("helmet_low", "xy(1660)", ngon(450, -1050, 140, 8), "xy(1800)", ngon(450, -1050, 195, 8), note="Yuvarlak kask"); h.loft("helmet_top", "xy(1800)", ngon(450, -1050, 195, 8), "xy(1990)", ngon(450, -1050, 105, 8))
    v = c.part("visor", "kask camı", GLASS); v.box("visor", 320, 580, -1255, -1130, 1755, 1860, note="Kask camı")
    c.move("driver_head", ["helmet", "visor"], "swing", (450, -1050, 1660), (0, 0, 1), 16, .35)
    g = c.part("screen", "ön cam", GLASS); g.box("screen", 130, 750, -1945, -1915, 1080, 1700, note="Yarım ön cam")
    l = c.part("lamps", "farlar", LAMP)
    l.box("headlamp", 560, 780, -2090, -1950, 800, 960, True, "Kare far"); l.box("roof_lamp", 130, 330, -2060, -1980, 2230, 2370, note="Tavan lambaları"); l.box("roof_lamp", 540, 740, -2060, -1980, 2230, 2370)
    b = c.part("beacon", "uyarı ışığı", LAVA); b.pz("beacon", ngon(440, -760, 90, 6), 2200, 2370, note="Turuncu tepe ışığı")
    k = c.part("tails", "stoplar", TAIL); k.box("tail", 620, 820, 2030, 2090, 680, 840, True, "Kare stop")
    c.wheels(r=480, w=330, rim_r=280, spokes=6, rim_color=HOT); return c

def heatshield():
    c = Car("heatshield", "Isı kalkanlı kamyonet"); p = c.part("paint", "boyalı gövde", "#1FA39A")
    c.body(p, [(-1980,380),(-2080,520),(-2080,860),(-1960,1000),(-900,1080),(2050,1080),(2070,980),(2070,480),(2000,380)],
        [(-700,-2090),(700,-2090),(880,-1880),(890,-900),(890,2080),(-890,2080),(-890,-900),(-880,-1880)],
        [(-820,360),(820,360),(900,480),(900,950),(820,1100),(-820,1100),(-900,950),(-900,480)])
    c.cabin(p, (780,-900,400), 1050, (640,-430,330), 1640, "İki kişilik kabin")
    c.flares(p, r0=640, r1=585, zc=465, well=520, x1=1030, floor=370)
    c.glass(GLASS, [(-640,1150),(640,1150),(570,1580),(-570,1580)], [[(-720,1150),(290,1150),(270,1580),(-400,1580)]])
    s = c.part("shield", "gümüş ısı kalkanları", "#DDE3E8")
    s.px("hood_plate", [(-2010,1105),(-1960,1050),(-940,1140),(-960,1220)], -640, 640, note="Kaputun üstünde duran kalkan")
    s.px("visor_plate", [(-960,1660),(-930,1730),(420,1860),(420,1780)], -790, 790, note="Tavanı aşan güneş ve ısı siperi")
    s.px("side_plate", [(-640,520),(640,520),(560,840),(-560,840)], 890, 960, True, "Yan ısı levhası")
    s.py("nose_plate", [(-560,560),(560,560),(620,820),(-620,820)], -2160, -2060, note="Burun levhası")
    t = c.part("trim", "siyah parçalar", TRIM)
    for x in (560,): t.box("visor_post", x, x+70, -520, -440, 1600, 1720, True, "Kalkan ayağı"); t.box("visor_rear_post", x, x+70, 240, 310, 1600, 1800, True)
    t.box("hood_post", 400, 480, -1700, -1600, 960, 1120, True, "Kaput kalkanı ayağı")
    t.pz("front_bumper", [(-720,-2220),(720,-2220),(960,-1980),(960,-1880),(-960,-1880),(-960,-1980)], 330, 530, note="Ön tampon")
    t.box("rear_bumper", -880, 880, 2030, 2190, 380, 520, note="Arka tampon")
    t.box("sill", 800, 1000, -630, 630, 300, 420, True, "Basamak")
    t.px("spine", [(440,1050),(440,1650),(560,1650),(2010,1130),(2010,1050)], -45, 45, note="Panjur omurgası")
    t.py("fan_ring", ngon(0, 790, 300, 10), 2040, 2120, note="Fan yuvası")
    r = c.part("radiator", "kor renkli soğutucu", LAVA)
    r.box("core", 90, 700, 560, 1880, 1040, 1180, True, "Panjurların altında soğutucu")
    for x in (170, 470): r.py("bolt", ngon(x, 690, 42, 6), -2185, -2150, True, "Levha cıvatası" if x == 170 else "")
    for y in (-420, 340): r.px("side_bolt", ngon(y, 680, 45, 6), 950, 985, True)
    names = []
    for i in range(4):
        y, z = 620+i*370, 1690-i*133
        n = f"louver_{i+1}"; q = c.part(n, "hareketli panjur", "#DDE3E8" if i % 2 == 0 else "#FF8A3D")
        q.px("louver", [(y-190,z+60),(y-180,z+130),(y+200,z+125),(y+190,z+55)], -830+i*20, 830-i*20, note="Isıyı arkaya atan panjur")
        c.move(n, [n], "swing", (0, y-170, z+95), (1, 0, 0), 12, .45)
    f = c.part("fan", "arka fan", HOT); f.py("fan", star(0, 790, 265, 5, .3, .24), 2115, 2160, note="Fan kanatları")
    c.move("fan", ["fan"], "spin", (0, 2140, 790), (0, 1, 0), 540)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 640, 810, -2060, -1880, 650, 850, True, "Dik far")
    for x in (180, 480): l.py("roof_lamp", ngon(x, 1800, 85), -900, -790, True, "Siper lambası" if x == 180 else "")
    k = c.part("tails", "stoplar", TAIL); k.box("tail", 620, 850, 2050, 2100, 720, 960, True, "Dik stop")
    c.wheels(r=460, w=300, rim_r=290, spokes=8, rim_color="#DDE3E8"); return c

def obsidian():
    c = Car("obsidian", "Obsidyen spor"); p = c.part("paint", "boyalı gövde", "#6B4FA0")
    c.body(p, [(-2090,300),(-2170,370),(-1500,690),(-760,850),(900,960),(2030,1010),(2110,760),(1980,300)],
        [(-420,-2180),(420,-2180),(860,-1700),(800,-500),(890,900),(870,2000),(640,2120),(-640,2120),(-870,2000),(-890,900),(-800,-500),(-860,-1700)],
        [(-820,280),(820,280),(900,430),(880,700),(620,1040),(-620,1040),(-880,700),(-900,430)])
    c.cabin(p, (640,-860,1050), 840, (360,-60,430), 1230, "Damla kesimli alçak kabin")
    c.flares(p, r0=570, r1=520, zc=455, well=505, x1=1020, floor=330, tops=(0,30))
    c.glass("#332A4D", [(-560,880),(560,880),(380,1195),(-380,1195)], [[(-700,880),(660,880),(400,1185),(-40,1185)]])
    s = c.part("shards", "obsidyen parçaları", "#8E76C9")
    for x, y, w, h, top, dy in ((430, 1120, 125, 260, 1330, 230), (660, 1420, 115, 230, 1240, 220), (800, 1700, 90, 190, 1150, 190)):
        shard(s, "shard", [(x-w,y),(x,y-h),(x+w,y),(x,y+h)], 880, 30, dy, top, .42, True, "Arkaya yatan cam kristali" if x == 420 else "")
    s.px("front_facet", [(-2060,470),(-1560,720),(-1100,820),(-1500,600)], 300, 420, True, "Burun kırığı")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.pz("splitter", [(-520,-2280),(520,-2280),(960,-1840),(960,-1740),(-960,-1740),(-960,-1840)], 210, 320, note="İnce ön dudak")
    t.px("sill", [(-640,190),(700,190),(740,330),(-700,330)], 780, 1000, True, "Yan etek")
    t.py("diffuser", [(-620,210),(620,210),(760,480),(-760,480)], 1940, 2200, note="Arka yayıcı")
    t.box("wing_post", 180, 240, 1840, 1980, 960, 1330, True, "Kanat ayağı")
    g = c.part("glow", "lav çatlakları", LAVA)
    g.px("side_crack", strip([(-640,470),(-250,610),(-60,500),(330,690),(620,590)], 62), 800, 925, True, "Kapı boyunca kırık lav çizgisi")
    g.loft("hood_crack", "xy(560)", [(-70,-1900),(70,-1900),(70,-1100),(-70,-1100)], "xy(880)", [(-40,-1500),(40,-1500),(40,-750),(-40,-750)], note="Kaput ortasında lav damarı")
    g.box("under_glow", 760, 975, -600, 660, 150, 195, True, "Etek altı ışığı")
    g.py("rear_glow", strip([(-700,740),(-300,640),(0,720),(300,640),(700,740)], 70), 2060, 2130, note="Kırık çizgi stop")
    w = c.part("wing", "hareketli kanat", "#8E76C9")
    w.pz("wing_blade", [(-880,1760),(0,1640),(880,1760),(880,2060),(0,2120),(-880,2060)], 1330, 1375, note="Ok biçimli kanat")
    e = c.part("wing_tips", "kanat uçları", LAVA); e.px("wing_tip", [(1700,1260),(2120,1300),(2150,1470),(1840,1440)], 880, 915, True, "Kanat ucu")
    c.move("wing", ["wing", "wing_tips"], "swing", (0, 1910, 1340), (1, 0, 0), 12, .5)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", [(400,470),(760,560),(740,620),(420,545)], -2010, -1500, True, "Bıçak gibi ince far")
    c.wheels(r=450, w=310, rim_r=320, spokes=5, rim_color=LAVA); return c

def ashrally():
    c = Car("ashrally", "Kül rallisi"); p = c.part("paint", "boyalı gövde", "#DCD3C4")
    c.body(p, [(-1930,370),(-2040,500),(-2050,740),(-1930,900),(-1500,1010),(-800,1080),(1100,1080),(1750,960),(2030,740),(2040,480),(1960,370)],
        [(-560,-2070),(560,-2070),(830,-1850),(890,-1000),(890,1300),(800,1850),(560,2060),(-560,2060),(-800,1850),(-890,1300),(-890,-1000),(-830,-1850)],
        [(-800,340),(800,340),(900,470),(900,850),(740,1100),(-740,1100),(-900,850),(-900,470)])
    c.cabin(p, (740,-820,1760), 960, (560,-300,260), 1600, "Arkası boydan boya inen damla tavan")
    c.flares(p, r0=650, r1=590, zc=470, well=525, x1=1035, floor=370)
    c.glass(GLASS, [(-570,1110),(570,1110),(500,1530),(-500,1530)], [[(-590,1110),(150,1110),(150,1530),(-290,1530)], [(250,1110),(1150,1110),(420,1530),(250,1530)]])
    o = c.part("orange", "turuncu şeritler", LAVA)
    o.px("side_wedge", [(-660,520),(640,700),(640,900),(-660,620)], 885, 914, True, "Öne incelen yan şerit")
    o.px("roof_band", [(-320,1585),(-320,1625),(280,1625),(280,1585)], -150, 150, note="Tavan şeridi")
    o.box("flap_front", 780, 1000, -700, -665, 190, 470, True, "Ön paçalık"); o.box("flap_rear", 780, 1000, 1900, 1935, 190, 520, True, "Arka paçalık")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.pz("skid", [(-520,-2180),(520,-2180),(820,-1920),(820,-1820),(-820,-1820),(-820,-1920)], 280, 460, note="Karın koruması")
    t.py("bull_bar", strip([(-700,480),(-560,1010),(560,1010),(700,480)], 80), -2200, -2120, note="Lambaları taşıyan boru")
    t.box("bar_stay", 480, 550, -2130, -1900, 560, 640, True)
    t.box("sill", 800, 980, -630, 630, 300, 430, True, "Yan eşik")
    t.box("rack", 420, 480, -260, 300, 1580, 1700, True, "Tavan ayağı")
    t.box("rear_bumper", -700, 700, 1960, 2100, 380, 540, note="Arka tampon")
    t.loft("snorkel_foot", "xy(1560)", bx(-190,190,-60,240), "xy(1760)", bx(-130,130,-10,190), note="Hava borusu tabanı")
    t.pz("ash_pipe", ngon(0, 90, 95, 6), 1740, 1860, note="Hava borusu")
    y = c.part("spare", "yedek teker", "#2B2D33"); y.loft("spare_tire", "xz(-1880)", ngon(0, 900, 400, 12), "xz(-2210)", ngon(0, 900, 400, 12), note="Kuyrukta yedek teker"); y.loft("spare_edge", "xz(-2210)", ngon(0, 900, 400, 12), "xz(-2260)", ngon(0, 900, 340, 12))
    z = c.part("spare_rim", "yedek jant", HOT); z.py("spare_rim", star(0, 900, 235, 5, .45, .3), 2250, 2290, note="Yedek jant")
    b = c.part("cyclone", "kül ayırıcı", HOT)
    b.pz("cyclone_vanes", star(0, 90, 260, 8, .72, .2), 1850, 2130, note="Dönen kül ayırıcı kanatları")
    d = c.part("cyclone_cap", "ayırıcı kapağı", LAVA); d.loft("cyclone_cap", "xy(2120)", ngon(0, 90, 300, 8), "xy(2240)", ngon(0, 90, 120, 8), note="Koni kapak")
    c.move("cyclone", ["cyclone", "cyclone_cap"], "spin", (0, 90, 1850), (0, 0, 1), 420)
    q = c.part("wipers", "silecekler", TRIM)
    slope = 520/640
    for x in (-430, 90): yy = lambda h: -820+(h-960)*slope; q.loft("wiper", "xy(1090)", bx(x, x+50, yy(1090)-70, yy(1090)-15), "xy(1480)", bx(x+190, x+240, yy(1480)-70, yy(1480)-15), note="Külü silen silecek" if x < 0 else "")
    n = math.hypot(1, slope); c.move("wipers", ["wipers"], "swing", (0, -780, 1080), (0, -1/n, slope/n), 9, 1.1)
    a = c.part("ash", "biriken kül", "#A3978F")
    a.px("hood_ash", [(-1720,940),(-1640,1040),(-1040,1120),(-900,1060)], -420, 420, note="Kaputta biriken kül")
    l = c.part("lamps", "farlar", LAMP)
    for x in (150, 440): l.py("round_lamp", ngon(x, 880, 130), -2270, -2160, True, "Dörtlü yuvarlak lamba" if x == 150 else "")
    l.box("headlamp", 620, 780, -1990, -1820, 640, 780, True, "Köşe farı")
    k = c.part("tails", "stoplar", TAIL); k.box("tail", 480, 720, 1880, 2050, 700, 800, True, "Yatay stop")
    c.wheels(r=460, w=280, rim_r=300, spokes=7, rim_color=HOT); return c

ALL = [crusher, heatshield, obsidian, ashrally]
if __name__ == "__main__":
    d = sys.argv[1]; cs = [f() for f in ALL]
    for c in cs: c.write(d)
    a = cs[0]
    L = ["partdown 2", 'assembly "Volkan araçları" {'] + [f'  use {c.key} = assembly("{c.key}.asm")' for c in cs] + [""]
    L += [f"  joint {c.key}_place = fixed({a.key}.paint.base, {c.key}.paint.base, same_way: true, offset_a: place(origin: [{3200*i}, 0, 0], z: [0, 0, 1], x: [1, 0, 0]))" for i, c in enumerate(cs) if i]
    open(os.path.join(d, "main.asm.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L+["}", ""]))
