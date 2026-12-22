import sys, os, math
from carkit import *
GLASS, TRIM, LAMP, TAIL, WHITE = "#27405C", "#3A3F4A", "#FFF3C4", "#FF3B30", "#F4F6FA"

def hatch():
    c = Car("hatch", "Sokak hatchback"); p = c.part("paint", "boyalı gövde", "#FF5A3C")
    c.body(p, [(-2030,330),(-2090,470),(-2070,760),(-1960,890),(-980,1030),(1900,1080),(2030,960),(2060,480),(2000,330)],
        [(-620,-2100),(620,-2100),(860,-1800),(890,-900),(890,1500),(780,2070),(-780,2070),(-890,1500),(-890,-900),(-860,-1800)],
        [(-800,300),(800,300),(900,430),(900,800),(760,1100),(-760,1100),(-900,800),(-900,430)])
    c.cabin(p, (745,-1080,1900), 1000, (590,-420,1520), 1600)
    c.flares(p, r0=625, r1=570, zc=455, well=512, x1=1015, tops=(0,25))
    p.px("roof_wing", [(1380,1570),(1540,1580),(1830,1630),(1830,1680),(1400,1640)], -590, 590, note="Tavan spoyleri")
    p.loft("hood_scoop", "xy(930)", [(-250,-1650),(250,-1650),(250,-1150),(-250,-1150)], "xy(1085)", [(-210,-1560),(210,-1560),(210,-1200),(-210,-1200)], note="Kaput hava girişi")
    p.box("mirror_cap", 640, 930, -860, -740, 1100, 1210, True, "Yan ayna")
    c.glass(GLASS, [(-560,1110),(560,1110),(490,1535),(-490,1535)],
        [[(-740,1110),(280,1110),(280,1530),(-375,1530)], [(370,1110),(1560,1110),(1330,1530),(370,1530)]])
    t = c.part("trim", "siyah parçalar", TRIM)
    t.pz("splitter", [(-600,-2190),(600,-2190),(850,-1950),(850,-1850),(-850,-1850),(-850,-1950)], 250, 345, note="Ön dudak")
    t.box("sill", 800, 960, -760, 760, 250, 400, True, "Yan eşik")
    t.box("diffuser", -640, 640, 1900, 2130, 270, 470, note="Arka difüzör")
    t.py("grille", [(-330,430),(330,430),(390,560),(330,690),(-330,690),(-390,560)], -2110, -2000, note="Geniş ağız")
    t.box("scoop_mouth", -150, 150, -1625, -1500, 965, 1050, note="Hava girişinin ağzı")
    t.box("wing_end", 590, 630, 1420, 1870, 1540, 1720, True, "Spoyler ucu")
    t.box("fin", 180, 215, 1950, 2170, 200, 300, True)
    s = c.part("stripe", "yarış şeritleri", WHITE)
    s.px("hood_stripe", [(-1950,880),(-985,1018),(-985,1040),(-1955,902)], 300, 420, True, "Kaput şeridi")
    s.box("roof_stripe", 230, 350, -410, 1460, 1590, 1612, True, "Tavan şeridi")
    s.px("door_flash", [(-600,520),(640,620),(640,720),(-600,560)], 885, 912, True, "Kapı çizgisi")
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", [(420,600),(480,540),(640,560),(700,660),(660,770),(480,770),(420,710)], -2115, -1800, True, "İri köşeli far")
    l.box("fog", 420, 600, -2105, -1900, 400, 470, True, "Sis farı")
    r = c.part("tails", "stop lambaları", TAIL)
    r.py("tail", [(430,820),(760,820),(790,960),(690,960),(670,890),(430,890)], 1950, 2075, True, "Köşeli stop")
    e = c.part("metal", "egzoz", "#B9C1CC")
    e.py("exhaust", [(300+62*math.cos(math.pi*(i+.5)/4),370+62*math.sin(math.pi*(i+.5)/4)) for i in range(8)], 2050, 2190, True, "Çift egzoz")
    c.wheels(r=455, w=300, rim_r=300, spokes=5); return c

def taxi():
    c = Car("taxi", "Taksi"); p = c.part("paint", "boyalı gövde", "#FFD21F")
    c.body(p, [(-2020,330),(-2060,480),(-2060,840),(-1960,930),(-930,1000),(1250,1010),(1960,980),(2060,880),(2060,480),(2010,330)],
        [(-740,-2080),(740,-2080),(870,-1880),(890,-900),(890,1500),(850,1950),(700,2080),(-700,2080),(-850,1950),(-890,1500),(-890,-900),(-870,-1880)],
        [(-820,300),(820,300),(900,420),(900,860),(800,1040),(-800,1040),(-900,860),(-900,420)])
    c.cabin(p, (770,-930,1330), 960, (640,-520,930), 1640)
    c.flares(p, r0=600, r1=550, zc=435, well=492, x1=1010)
    p.box("hood_ridge", -300, 300, -1900, -960, 900, 1025, note="Kaput kabartması")
    p.box("mirror_cap", 660, 940, -830, -710, 1080, 1200, True, "Yan ayna")
    c.glass(GLASS, [(-600,1080),(600,1080),(535,1560),(-535,1560)],
        [[(-740,1080),(170,1080),(170,1560),(-440,1560)], [(260,1080),(1140,1080),(900,1560),(260,1560)]])
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("grille", -430, 430, -2090, -1950, 560, 800, note="Izgara")
    t.box("sill", 800, 970, -790, 790, 250, 390, True, "Yan eşik")
    for i in range(5): t.box("tile", 880, 914, -640+i*280, -500+i*280, 690, 790, True, "Damalı kuşak" if i == 0 else "")
    for i in range(4): t.box("tile_low", 880, 914, -497+i*280, -363+i*280, 590, 690, True)
    t.box("sign_base", -360, 360, 40, 360, 1630, 1680, note="Tabela tabanı")
    w = c.part("white", "beyaz parçalar", WHITE)
    w.box("belt", 880, 906, -640, 620, 590, 790, True, "Damaların beyaz zemini")
    m = c.part("metal", "krom parçalar", "#C9D1DB")
    m.pz("front_bumper", [(-760,-2200),(760,-2200),(930,-2020),(930,-1880),(-930,-1880),(-930,-2020)], 340, 500, note="Kalın ön tampon")
    m.pz("rear_bumper", [(-930,1880),(930,1880),(930,2020),(780,2180),(-780,2180),(-930,2020)], 340, 500, note="Kalın arka tampon")
    for z in (610, 690): m.box("grille_bar", -430, 430, -2110, -2080, z, z+35)
    l = c.part("lamps", "farlar ve tabela", LAMP)
    l.py("headlamp", [(590+125*math.cos(math.pi*(i+.5)/4),690+125*math.sin(math.pi*(i+.5)/4)) for i in range(8)], -2110, -1950, True, "Yuvarlak far")
    l.loft("roof_sign", "xy(1680)", [(-320,70),(320,70),(320,330),(-320,330)], "xy(1850)", [(-270,130),(270,130),(270,270),(-270,270)], note="Işıklı tavan tabelası")
    r = c.part("tails", "stop lambaları", TAIL)
    r.box("tail", 560, 780, 1950, 2090, 600, 850, True, "Dik stop")
    c.wheels(r=435, w=290, rim_r=285, style="dish", rim_color="#DDE3EA"); return c

def van():
    c = Car("van", "Teslimat minibüsü"); p = c.part("paint", "boyalı gövde", "#F4F6FA")
    c.body(p, [(-2000,330),(-2060,480),(-2040,860),(-1900,1010),(-1560,1060),(2030,1060),(2060,900),(2060,480),(2030,330)],
        [(-700,-2080),(700,-2080),(870,-1800),(890,-1000),(890,2080),(-890,2080),(-890,-1000),(-870,-1800)],
        [(-820,300),(820,300),(900,420),(900,1080),(-900,1080),(-900,420)])
    c.cabin(p, (880,-1720,2040), 1050, (770,-1130,1960), 2060, "Yüksek yük kabini")
    c.flares(p, r0=600, r1=550, zc=435, well=492, x1=1010)
    p.box("mirror_cap", 780, 1030, -1330, -1220, 1230, 1470, True, "Uzun yan ayna")
    c.glass(GLASS, [(-720,1180),(720,1180),(670,1760),(-670,1760)], [[(-1420,1200),(-640,1200),(-640,1740),(-1120,1740)]])
    b = c.part("band", "mavi kuşak ve amblem", "#2F6BFF")
    b.px("side_band", [(-690,640),(700,640),(760,860),(-560,860)], 880, 915, True, "Alt yan kuşak")
    b.loft("arrow", "yz(780)", [(150,1290),(800,1290),(800,1170),(1180,1400),(800,1630),(800,1510),(150,1510)], "yz(868)", [(150,1290),(800,1290),(800,1170),(1180,1400),(800,1630),(800,1510),(150,1510)], True, "Teslimat oku")
    b.pz("nose_band", [(-640,-2110),(640,-2110),(640,-1950),(-640,-1950)], 780, 860, note="Burun kuşağı")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.pz("front_bumper", [(-720,-2170),(720,-2170),(930,-1960),(930,-1850),(-930,-1850),(-930,-1960)], 260, 480, note="Ön tampon")
    t.box("rear_step", -900, 900, 2000, 2170, 260, 430, note="Arka basamak")
    t.box("sill", 800, 970, -790, 790, 250, 390, True, "Yan eşik")
    t.box("grille", -380, 380, -2090, -1950, 540, 720, note="Izgara")
    t.box("rack_rail", 620, 680, -950, 1850, 2100, 2150, True, "Tavan bagajı rayı")
    for y in (-900, 0, 900, 1750): t.box("rack_bar", -680, 680, y, y+60, 2040, 2105)
    t.box("door_gap", -12, 12, 2020, 2066, 500, 1040, note="Arka kapı aralığı")
    k = c.part("cargo", "koliler", "#D29A5B")
    k.box("crate_big", -520, 180, 250, 1000, 2105, 2480, note="Büyük koli")
    k.box("crate_small", 240, 560, 420, 860, 2105, 2340)
    k.box("crate_front", -420, 300, -620, -80, 2105, 2330)
    e = c.part("tape", "koli bantları", "#FF5A3C")
    e.box("tape_big", -240, -100, 238, 1012, 2107, 2492, note="Koli bandı")
    e.box("tape_front", -130, 10, -632, -68, 2107, 2342)
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", [(470,540),(740,560),(760,740),(500,760)], -2090, -1850, True, "Büyük far")
    r = c.part("tails", "stop lambaları", TAIL)
    r.box("tail", 760, 880, 1980, 2085, 560, 1000, True, "Dik stop")
    c.wheels(r=435, w=290, rim_r=270, spokes=6, rim_color="#AEB7C4"); return c

def patrol():
    c = Car("patrol", "Devriye arabası"); p = c.part("paint", "boyalı gövde", "#2F6BFF")
    c.body(p, [(-2010,360),(-2080,500),(-2060,830),(-1950,960),(-960,1080),(1950,1110),(2050,960),(2060,500),(2010,360)],
        [(-680,-2100),(680,-2100),(870,-1850),(890,-900),(890,1700),(800,2080),(-800,2080),(-890,1700),(-890,-900),(-870,-1850)],
        [(-820,330),(820,330),(900,450),(900,860),(780,1130),(-780,1130),(-900,860),(-900,450)])
    c.cabin(p, (765,-1020,1900), 1050, (630,-500,1580), 1690)
    c.flares(p, r0=635, r1=580, zc=460, well=518, x1=1020, floor=350, tops=(0,10))
    p.box("mirror_cap", 650, 940, -860, -730, 1150, 1270, True, "Yan ayna")
    p.loft("hood_dome", "xy(980)", [(-380,-1800),(380,-1800),(380,-1000),(-380,-1000)], "xy(1125)", [(-300,-1500),(300,-1500),(300,-1050),(-300,-1050)], note="Kaput kubbesi")
    c.glass(GLASS, [(-590,1160),(590,1160),(525,1620),(-525,1620)],
        [[(-760,1160),(180,1160),(180,1620),(-420,1620)], [(270,1160),(980,1160),(980,1620),(270,1620)], [(1070,1160),(1640,1160),(1430,1620),(1070,1620)]])
    w = c.part("white", "beyaz kapılar", WHITE)
    w.px("door", [(-640,480),(660,480),(660,850),(-500,850)], 880, 914, True, "Beyaz kapı")
    w.box("roof_panel", -540, 540, -420, 1500, 1680, 1704, note="Beyaz tavan")
    g = c.part("badge", "sarı yıldız", "#FFD21F")
    star = [((120 if i%2==0 else 52)*math.sin(math.pi*i/5), 670+(120 if i%2==0 else 52)*math.cos(math.pi*i/5)) for i in range(10)]
    g.px("star", star, 900, 930, True, "Kapı yıldızı")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("grille", -450, 450, -2100, -1950, 560, 780, note="Izgara")
    t.pz("front_bumper", [(-660,-2150),(660,-2150),(900,-1930),(900,-1850),(-900,-1850),(-900,-1930)], 290, 460, note="Ön tampon")
    t.box("push_post", 250, 330, -2270, -2130, 330, 860, True, "Ön koruma dikmesi")
    for z in (420, 760): t.box("push_bar", -480, 480, -2300, -2220, z, z+80, note="Ön koruma çubuğu" if z == 420 else "")
    t.box("sill", 800, 960, -760, 760, 270, 420, True, "Yan basamak")
    t.box("rear_bumper", -820, 820, 1950, 2150, 300, 470, note="Arka tampon")
    t.box("bar_base", -560, 560, -130, 170, 1700, 1745, note="Tepe lambası tabanı")
    t.box("antenna", 400, 425, 1300, 1325, 1690, 2120, note="Anten")
    b = c.part("bluelight", "mavi tepe lambası", "#4FC3FF")
    b.loft("beacon", "xy(1745)", [(90,-110),(540,-110),(540,150),(90,150)], "xy(1870)", [(110,-60),(490,-60),(490,100),(110,100)], note="Mavi ışık")
    r2 = c.part("redlight", "kırmızı tepe lambası ve stoplar", TAIL)
    r2.loft("beacon", "xy(1745)", [(-540,-110),(-90,-110),(-90,150),(-540,150)], "xy(1870)", [(-490,-60),(-110,-60),(-110,100),(-490,100)], note="Kırmızı ışık")
    r2.box("tail", 600, 800, 1930, 2075, 720, 920, True, "Stop lambası")
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", [(500,600),(760,640),(760,780),(500,800)], -2090, -1850, True, "Çatık far")
    l.box("center_light", -80, 80, -95, 135, 1745, 1840, note="Orta beyaz ışık")
    c.wheels(r=460, w=300, rim_r=295, spokes=5, rim_color="#C9D1DB"); return c

def muscle():
    c = Car("muscle", "Kaslı coupe"); p = c.part("paint", "boyalı gövde", "#7A3FF2")
    c.body(p, [(-1960,340),(-2100,480),(-2100,820),(-2010,930),(-1500,1010),(-420,1040),(1300,1060),(2040,1090),(2070,960),(2000,480),(1940,340)],
        [(-760,-2120),(760,-2120),(870,-1900),(880,-800),(860,0),(900,900),(880,2000),(800,2090),(-800,2090),(-880,2000),(-900,900),(-860,0),(-880,-800),(-870,-1900)],
        [(-820,300),(820,300),(905,430),(905,800),(760,1110),(-760,1110),(-905,800),(-905,430)])
    c.cabin(p, (720,-480,1880), 960, (560,60,980), 1500, "Arkaya akan alçak kabin")
    c.flares(p, r0=620, r1=565, zc=460, well=505, x1=1020, tops=(0,55))
    p.box("mirror_cap", 600, 910, -330, -220, 1070, 1170, True, "Yan ayna")
    p.px("duck_tail", [(1800,1060),(2040,1080),(2130,1190),(2060,1190)], -780, 780, note="Kalkık bagaj ucu")
    c.glass(GLASS, [(-545,1070),(545,1070),(470,1440),(-470,1440)], [[(-180,1080),(620,1080),(620,1430),(110,1430)]])
    t = c.part("trim", "siyah parçalar", TRIM)
    t.py("grille", [(-760,540),(760,540),(740,760),(-740,760)], -2125, -2000, note="Tam genişlik ızgara")
    t.pz("chin", [(-740,-2220),(740,-2220),(900,-1980),(900,-1850),(-900,-1850),(-900,-1980)], 240, 340, note="Çene spoyleri")
    t.box("sill", 800, 970, -760, 700, 240, 370, True, "Yan eşik")
    t.loft("scoop", "xy(930)", [(-270,-1450),(270,-1450),(270,-720),(-270,-720)], "xy(1180)", [(-230,-1420),(230,-1420),(230,-900),(-230,-900)], note="Kaputtan çıkan hava kutusu")
    t.box("wing_plate", -900, 900, 1830, 2160, 1500, 1545, note="Büyük arka kanat")
    t.box("wing_post", 480, 530, 1870, 2060, 1080, 1505, True, "Kanat ayağı")
    t.box("wing_end", 880, 925, 1790, 2190, 1420, 1640, True, "Kanat ucu")
    t.box("rear_panel", -760, 760, 1960, 2075, 700, 900, note="Stop paneli")
    s = c.part("stripe", "yarış şeritleri", "#FFD21F")
    s.px("hood_stripe", [(-1990,915),(-1500,992),(-430,1022),(-430,1052),(-1503,1022),(-2005,945)], 330, 470, True, "Kaput şeridi")
    s.box("roof_stripe", 250, 390, 70, 960, 1490, 1512, True, "Tavan şeridi")
    s.box("wing_stripe", 250, 390, 1822, 2168, 1492, 1553, True, "Kanat şeridi")
    m = c.part("metal", "krom parçalar", "#C9D1DB")
    m.box("scoop_mouth", -170, 170, -1462, -1380, 1030, 1140, note="Hava kutusu ağzı")
    for z in (300, 385): m.box("side_pipe", 900, 975, -640, 640, z-20, z+45, True, "Yan egzoz borusu" if z == 300 else "")
    m.box("rear_bumper", -840, 840, 1960, 2120, 400, 520, note="Arka tampon")
    l = c.part("lamps", "farlar", LAMP)
    for x in (420, 620): l.py("headlamp", [(x+82*math.cos(math.pi*(i+.5)/4),650+82*math.sin(math.pi*(i+.5)/4)) for i in range(8)], -2150, -2050, True, "Çift yuvarlak far" if x == 420 else "")
    r = c.part("tails", "stop lambaları", TAIL)
    for x in (280, 440, 600): r.box("tail", x, x+120, 1990, 2095, 740, 860, True, "Üçlü stop" if x == 280 else "")
    c.wheels(r=460, w=310, rim_r=310, spokes=5, rim_color="#FFD21F"); return c

ALL = [hatch, taxi, van, patrol, muscle]
if __name__ == "__main__":
    d, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5
    cs = [f() for f in ALL[:n]]
    for c in cs: c.write(d)
    L = ["partdown 2", 'assembly "Şehir araçları" {'] + [f'  use {c.key} = assembly("{c.key}.asm")' for c in cs] + [""]
    for i, c in enumerate(cs):
        x = (0, -2700, 2700, -5400, 5400)[i]
        if i: L.append(f"  joint {c.key}_place = fixed({cs[0].key}.paint.base, {c.key}.paint.base, same_way: true, offset_a: place(origin: [{x}, 0, 0], z: [0, 0, 1], x: [1, 0, 0]))")
    open(os.path.join(d, "main.asm.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L + ["}", ""]))
