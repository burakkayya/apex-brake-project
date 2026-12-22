"""Neon Gece araçları. mm; ön -Y, üst +Z. Hepsi özgün: gerçek marka ya da başka oyun aracı örnek alınmadı. Kamera arkadan bakar: en çok karakter arkada.
Gövdeler mat ve koyu (doygunluk < .55: oyunda parlamaz); kenarlar, stoplar ve jantlar doygun neon (parlar)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
GLASS, TRIM, PANEL, METAL, WHITE = "#20264A", "#2C2F45", "#191B2C", "#A9AFCB", "#F2F6FF"
CYAN, PINK, LIME, AMBER, VIOLET, RED, BLUE = "#2BF5FF", "#FF2E97", "#B6FF2E", "#FFB21F", "#A24BFF", "#FF3355", "#3D7BFF"

def strut(p, n, a, b, w, d=None, mir=False, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), mir, note)
def cone(p, n, r0, z0, r1, z1, k=8, x=0, y=0, note="", mir=False):
    p.loft(n, f"xy({z0:g})", ngon(r0, k, x, y), f"xy({z1:g})", ngon(r1, k, x, y), mir, note)
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note="", mir=False):
    """Ekseni Y olan kesik koni."""
    p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), mir, note)
def hoop(p, n, A, B, y0, y1, note="", mir=False, closed=True):
    """İki çokgen arasında kalan neon çerçeve; karşılıklı köşelerden dörtgen dilimler."""
    k = len(A)
    for i in range(k if closed else k-1): j = (i+1) % k; p.py(n, [A[i], A[j], B[j], B[i]], y0, y1, mir, note if i == 0 else "")
def star(r0, r1, k, x, z, w=.5):
    """Pervane kanatları."""
    o = []
    for i in range(k):
        a = 2*math.pi*i/k
        for da, R in ((-.1*w, r0), (.1*w, r1), (.55*w, r1), (.75*w, r0)): o.append((x+R*math.cos(a+da*2*math.pi/k*1.6), z+R*math.sin(a+da*2*math.pi/k*1.6)))
    return o

def wedge():
    c = Car("wedge", "Kama spor"); p = c.part("paint", "boyalı gövde", "#3A4676")
    c.body(p, [(-2080,370),(-2190,430),(-2130,500),(-700,790),(400,930),(1900,1080),(2090,1050),(2060,700),(1960,380)],
        [(-560,-2200),(560,-2200),(800,-1800),(830,-800),(780,0),(850,900),(850,1900),(760,2100),(-760,2100),(-850,1900),(-850,900),(-780,0),(-830,-800),(-800,-1800)],
        [(-800,360),(800,360),(860,480),(860,800),(720,1090),(-720,1090),(-860,800),(-860,480)], "Burundan kuyruğa tek çizgi kama")
    c.flares(p, r0=575, r1=530, x0=720, x1=985, zc=430, floor=370, well=490, tops=(-10, 40))
    c.cabin(p, (640,-1000,1350), 800, (400,-150,700), 1270)
    c.glass(GLASS, [(-570,900),(570,900),(400,1225),(-400,1225)], [[(-760,880),(150,900),(150,1215),(-180,1215)],[(270,900),(1050,1010),(660,1215),(270,1215)]])
    t = c.part("trim", "koyu parçalar", TRIM)
    t.pz("splitter", [(-600,-2260),(600,-2260),(900,-1830),(860,-1700),(-860,-1700),(-900,-1830)], 330, 390, note="Ön dudak")
    t.box("sill", 770, 920, -740, 740, 350, 450, True, "Eşik")
    b = c.part("panel", "koyu arka panel", PANEL); b.py("rear_panel", [(-770,600),(-700,1030),(700,1030),(770,600),(560,400),(-560,400)], 2000, 2125, note="Koyu arka panel")
    for x in (-300, 0, 300): t.py("diffuser_fin", box2(x-22,x+22,340,560), 1900, 2190, note="Difüzör kanadı" if x < 0 else "")
    # arka: iç içe üç neon ok
    n = c.part("chevron", "iç içe neon oklar", CYAN)
    V = lambda w, z0, z1, h: [(-w,z1),(-w+h*1.1,z1),(0,z0+h*1.1),(w-h*1.1,z1),(w,z1),(0,z0)]
    n.py("chevron", V(690,590,990,80), 2090, 2175, note="En dıştaki ok")
    m = c.part("chevron_in", "içteki oklar", PINK); m.py("chevron_mid", V(440,690,990,66), 2090, 2175, note="Orta ok")
    k = c.part("chevron_core", "parlak çekirdek", WHITE); k.py("chevron_core", [(-165,990),(165,990),(0,860)], 2090, 2180, note="Parlak üçgen çekirdek")
    c.move("chevron_pulse", ["chevron_in", "chevron_core"], "pulse", (0, 2100, 900), (0, 1, 0), .1, 2.4)
    n.py("corner", [(600,470),(720,590),(720,680),(570,530),(330,530),(330,470)], 2090, 2160, True, "Alt köşe çizgisi")
    # hava freni kapakları
    for sgn, S in ((1, "l"), (-1, "r")):
        f = c.part("flap_"+S, "hava freni kapağı", "#4C5A94"); xs = sorted((sgn*90, sgn*660)); f.loft("flap", "yz(%g)" % xs[0], [(1330,1060),(1330,1110),(2010,1340),(2010,1270)], "yz(%g)" % xs[1], [(1330,1060),(1330,1110),(2010,1340),(2010,1270)], note="Hava freni kapağı")
        e = c.part("flap_glow_"+S, "kapağın neon kenarı", CYAN); e.px("flap_edge", [(1990,1255),(1990,1350),(2050,1365),(2050,1275)], *xs, note="Neon kenar")
        c.move("flap_"+S.upper(), ["flap_"+S, "flap_glow_"+S], "swing", (0, 1340, 1080), (1, 0, 0), 9, .8)
    # yanlarda yüksek kuyruk yüzgeçleri
    q = c.part("fins", "kuyruk yüzgeçleri", "#4C5A94"); q.px("fin", [(1150,960),(1950,1480),(2180,1480),(2060,960)], 730, 800, True, "Yüksek kuyruk yüzgeci")
    g = c.part("edges", "neon kenarlar", CYAN)
    g.px("fin_edge", [(1180,1000),(1930,1488),(2200,1488),(2200,1555),(1900,1555),(1120,1050)], 742, 788, True, "Yüzgecin neon kenarı")
    g.box("underglow", 860, 940, -720, 720, 280, 345, True, "Alttan ışık")
    g.pz("nose_line", [(-560,-2275),(560,-2275),(840,-1880),(840,-1800),(540,-2215),(-540,-2215),(-840,-1800),(-840,-1880)], 400, 440, note="Burundaki ışık çizgisi")
    l = c.part("lamps", "farlar", WHITE); l.py("headlamp", [(330,470),(690,490),(660,560),(360,520)], -2140, -1800, True, "İnce far")
    c.wheels(r=425, w=290, rim_r=295, spokes=6, rim_color=CYAN); return c

def coupe():
    c = Car("coupe", "Neon coupe"); p = c.part("paint", "boyalı gövde", "#6A3D80")
    c.body(p, [(-1960,410),(-2100,560),(-2080,780),(-1850,900),(-700,980),(1300,1020),(2010,1060),(2110,980),(2100,560),(1980,410)],
        [(-620,-2110),(620,-2110),(790,-1850),(820,-900),(790,0),(830,1000),(820,1900),(740,2120),(-740,2120),(-820,1900),(-830,1000),(-790,0),(-820,-900),(-790,-1850)],
        [(-760,400),(760,400),(840,540),(840,840),(720,1070),(-720,1070),(-840,840),(-840,540)], "Uzun kaputlu yuvarlak gövde")
    c.flares(p, r0=600, r1=550, x0=730, x1=985, zc=440, floor=400, well=500, tops=(0, 30))
    c.cabin(p, (690,-700,1330), 960, (520,-150,720), 1440)
    c.glass(GLASS, [(-610,1040),(610,1040),(500,1390),(-500,1390)], [[(-480,1040),(240,1040),(240,1385),(-160,1385)],[(360,1040),(1010,1040),(720,1385),(360,1385)]])
    t = c.part("trim", "koyu parçalar", TRIM); t.box("sill", 780, 910, -720, 720, 380, 470, True, "Eşik"); t.box("front_lip", -600, 600, -2150, -1950, 400, 500, note="Ön dudak"); t.box("rear_lip", -640, 640, 2020, 2170, 390, 480, note="Arka dudak")
    b = c.part("panel", "koyu arka panel", PANEL); b.py("rear_panel", [(-750,560),(-770,760),(-700,980),(700,980),(770,760),(750,560)], 2040, 2150, note="Koyu arka panel")
    # iki iri halka stop
    r = c.part("rings", "neon halka stoplar", PINK); hoop(r, "ring", ngon(215, 10, 510, 770), ngon(150, 10, 510, 770), 2110, 2215, "İri neon halka", True)
    d = c.part("ring_core", "halka çekirdeği", CYAN); d.py("ring_core", ngon(85, 8, 510, 770), 2110, 2205, True, "Mavi çekirdek")
    # ekolayzır: üç grup farklı hızda oynar
    for i, (xs, z, col, v) in enumerate((((-216, 144), 800, LIME, 2.3), ((-126, 54), 850, AMBER, 3.1), ((-36, 234), 770, PINK, 2.7))):
        q = c.part("bars_%d" % i, "ekolayzır çubukları", col)
        for x in xs: q.box("bar", x-34, x+34, 2120, 2190, 620, z, note="Ekolayzır çubuğu" if x < 0 else "")
        c.move("beat_%d" % i, ["bars_%d" % i], "slide", (0, 2150, 620), (0, 0, 1), 55, v)
    # bagajda dev hoparlörler
    s = c.part("box", "hoparlör kasası", "#3B2A55"); s.px("speaker_box", [(1200,1030),(1330,1520),(1900,1480),(1900,1030)], -660, 660, note="Bagajdaki hoparlör kasası")
    w = c.part("speaker_ring", "hoparlör halkaları", CYAN); hoop(w, "speaker_ring", ngon(225, 10, 330, 1255), ngon(178, 10, 330, 1255), 1860, 1950, "Hoparlörün neon halkası", True)
    k = c.part("cones", "hoparlör konileri", VIOLET); coney(k, "speaker_cone", 165, 1880, 70, 1960, 330, 1255, 10, "Titreşen koni", True)
    c.move("bass", ["cones"], "pulse", (0, 1900, 1255), (0, 1, 0), .14, 3.4)
    e = c.part("edges", "neon kenarlar", PINK)
    e.px("arch_line", [(1160,1035),(1300,1555),(1920,1510),(1920,1560),(1262,1610),(1100,1035)], 610, 690, True, "Kasanın neon kenarı")
    e.box("underglow", 850, 930, -700, 700, 300, 370, True, "Alttan ışık"); e.box("belt", 800, 846, -700, 780, 850, 900, True, "Yan çizgi")
    e.box("rear_line", -560, 560, 2100, 2185, 500, 540, note="Alt ışık çizgisi")
    v = c.part("visor", "ön cam üstü ışık", CYAN); v.box("visor", -470, 470, -230, -130, 1425, 1495, note="Ön cam üstü ışık")
    l = c.part("lamps", "farlar", WHITE); coney(l, "headlamp", 110, -1900, 125, -2125, 560, 720, 10, "Yuvarlak far", True); e.box("nose_line", -400, 400, -2130, -2020, 700, 745, note="Burun çizgisi")
    c.wheels(r=440, w=280, rim_r=295, spokes=5, rim_color=PINK); return c

def stripper():
    c = Car("striptruck", "Şerit motorlu kamyonet"); p = c.part("paint", "boyalı gövde", "#466B70")
    c.body(p, [(-1960,520),(-2080,640),(-2060,1040),(-1900,1120),(-900,1180),(2060,1180),(2110,1120),(2110,620),(2000,520)],
        [(-700,-2090),(700,-2090),(830,-1900),(860,-1000),(860,2000),(820,2120),(-820,2120),(-860,2000),(-860,-1000),(-830,-1900)],
        [(-800,510),(800,510),(870,640),(870,1080),(800,1190),(-800,1190),(-870,1080),(-870,640)], "Yüksek kamyonet gövdesi")
    c.flares(p, r0=630, r1=585, x0=770, x1=1010, zc=470, floor=470, well=520)
    c.cabin(p, (740,-960,520), 1130, (640,-560,430), 1690)
    c.glass(GLASS, [(-650,1230),(650,1230),(590,1630),(-590,1630)], [[(-740,1230),(-250,1230),(-250,1630),(-500,1630)],[(-130,1230),(370,1230),(370,1630),(-130,1630)]])
    n = p.nm("bed"); p.note("Açık kasa"); p.l += [f"  sketch {n}_plan on xy(1185) {{ outline = polygon({P(box2(-690,690,620,1990))}) }}", f"  {n} = cut({n}_plan, depth: 300)"]
    t = c.part("trim", "koyu parçalar", TRIM)
    t.box("front_bumper", -820, 820, -2200, -2030, 520, 700, note="Ön tampon"); t.box("rear_bumper", -820, 820, 2090, 2230, 500, 640, note="Arka tampon"); t.box("sill", 800, 960, -680, 680, 480, 580, True, "Basamak")
    # kasada ışık şeritli motor: iki sıra parlak silindir
    e = c.part("engine", "motor bloğu", PANEL); e.px("engine_block", [(680,860),(680,1120),(780,1200),(1830,1200),(1930,1120),(1930,860)], -430, 430, note="Kasadaki motor bloğu")
    for i, (ys, col) in enumerate((((860, 1500), AMBER), ((1180, 1820), "#FF6A1F"))):
        q = c.part("tubes_%d" % i, "ışıklı silindirler", col); h = c.part("caps_%d" % i, "silindir kapakları", METAL)
        for y in ys:
            cone(q, "tube", 135, 1180, 135, 1510, 8, 240, y, "Parlak silindir" if y < 1200 else "", True); cone(h, "tube_cap", 165, 1500, 120, 1600, 8, 240, y, "Kapak" if y < 1200 else "", True)
        c.move("piston_%d" % i, ["tubes_%d" % i, "caps_%d" % i], "slide", (0, 1300, 1200), (0, 0, 1), 60, 2.6 if i else 2.1)
    # kafes ve ışık çubuğu
    m = c.part("cage", "takla kemeri", METAL)
    m.py("cage", [(-800,1150),(-690,1800),(690,1800),(800,1150),(700,1150),(610,1710),(-610,1710),(-700,1150)], 545, 635, note="Takla kemeri")
    for x in (-650, 650): strut(m, "stay", (x*1.12, 1900, 1160), (x, 600, 1740), 80, 90, note="Kemer desteği" if x < 0 else "")
    a = c.part("lightbar", "tavan ışık çubuğu", AMBER)
    for x in (-480, -160, 160, 480): a.box("light", x-125, x+125, 560, 700, 1810, 1930, note="Tavan ışığı" if x < -200 else "")
    # arka kapak: ışıklı şeritler dıştan içe akar
    b = c.part("panel", "koyu arka kapak", PANEL); b.box("tailgate", -700, 700, 2060, 2140, 690, 1130, note="Koyu arka kapak")
    f = c.part("strips", "akan ışık şeritleri", AMBER); s2 = c.part("strips_red", "akan ışık şeritleri, iç", RED)
    for i, x in enumerate((560, 370, 180)): (f if i != 1 else s2).py("strip", [(x-60,740),(x+30,740),(x+110,910),(x+30,1080),(x-60,1080),(x+20,910)], 2110, 2190, True, "Akan ok şeridi" if i == 0 else "")
    c.move("strips", ["strips", "strips_red"], "pulse", (0, 2140, 910), (0, 1, 0), .05, 2.2)
    r = c.part("tails", "dik stoplar", RED); r.box("tail", 730, 850, 2070, 2160, 700, 1130, True, "Dik stop")
    g = c.part("edges", "neon kenarlar", AMBER); g.box("bed_line", 790, 870, 560, 2080, 1165, 1215, True, "Kasanın neon kenarı"); g.box("underglow", 880, 965, -660, 660, 405, 475, True, "Alttan ışık"); g.box("nose_line", -560, 560, -2120, -2040, 960, 1010, note="Burun çizgisi")
    w = c.part("whip", "anten", METAL); w.box("whip", -765, -735, 1965, 1995, 1150, 2350, note="Esnek anten"); y = c.part("whip_flag", "parlak flama", PINK); y.px("flag", [(1970,2060),(1970,2330),(2330,2190)], -765, -735, note="Parlak flama")
    c.move("whip", ["whip", "whip_flag"], "swing", (-750, 1980, 1160), (1, 0, 0), 8, 1.9)
    l = c.part("lamps", "farlar", WHITE); l.box("headlamp", 420, 740, -2130, -1980, 800, 930, True, "Dikdörtgen far")
    c.wheels(r=470, w=300, rim_r=290, spokes=6, rim_color=AMBER); return c

def holosedan():
    c = Car("holosedan", "Holo sedan"); p = c.part("paint", "boyalı gövde", "#C6CAE6")
    c.body(p, [(-1980,410),(-2110,520),(-2090,720),(-1850,850),(-800,960),(1200,1000),(1960,1010),(2110,900),(2110,540),(2000,410)],
        [(-520,-2120),(520,-2120),(760,-1880),(810,-1000),(810,1500),(740,2000),(620,2120),(-620,2120),(-740,2000),(-810,1500),(-810,-1000),(-760,-1880)],
        [(-740,400),(740,400),(820,530),(820,800),(690,1010),(-690,1010),(-820,800),(-820,530)], "Akıcı, sakin sedan gövdesi")
    c.flares(p, r0=585, r1=535, x0=740, x1=960, zc=435, floor=400, well=495)
    c.cabin(p, (680,-900,1420), 920, (480,-250,760), 1450)
    c.glass("#2A3570", [(-590,1010),(590,1010),(460,1400),(-460,1400)], [[(-690,1010),(130,1010),(130,1400),(-240,1400)],[(250,1010),(1130,1010),(770,1400),(250,1400)]])
    t = c.part("trim", "koyu parçalar", TRIM); t.box("sill", 770, 890, -720, 720, 370, 450, True, "Eşik"); t.box("front_lip", -480, 480, -2160, -1980, 400, 480, note="Ön dudak"); t.box("rear_lip", -580, 580, 2020, 2160, 390, 500, note="Arka dudak")
    # arkada boydan boya üç renkli ışık
    for n, z, col, w in (("band_a", 850, CYAN, 640), ("band_b", 760, VIOLET, 690), ("band_c", 670, PINK, 660)):
        q = c.part(n, "ışık bandı", col); q.box("band", -w, w, 2050, 2150, z-32, z+32, note="Boydan boya ışık bandı")
        q.px("band_side", [(1700,z-32),(1700,z+32),(2100,z+32),(2100,z-32)], 640, 800, True, "Yana dönen ışık")
    # bagajdaki yansıtıcı ve havada yüzen balık
    b = c.part("projector", "holo yansıtıcı", PANEL); cone(b, "projector", 330, 990, 270, 1090, 10, 0, 1690, "Bagajdaki holo yansıtıcı")
    o = c.part("lens", "yansıtıcı merceği", WHITE); cone(o, "lens", 200, 1080, 160, 1130, 10, 0, 1690, "Parlak mercek")
    h = c.part("rays", "ışık huzmesi", VIOLET)
    for x, y in ((-150, 0), (150, 0)): strut(h, "ray", (x*.6, 1690, 1110), (x*2.6, 1690, 1640), 34, 34, note="Işık huzmesi" if x < 0 else "")
    X = lambda q: [(x, 1870+z) for x, z in q]
    f = c.part("koi", "holo balık", CYAN)
    f.py("koi_body", X([(-640,-20),(-520,130),(-260,230),(60,210),(330,90),(430,30),(430,-50),(330,-110),(60,-210),(-260,-220),(-520,-150)]), 1620, 1760, note="Yandan görünen balık")
    f.py("koi_belly", X([(-520,0),(-300,140),(40,130),(260,0),(40,-130),(-300,-140)]), 1570, 1810, note="Dolgun orta gövde")
    k = c.part("koi_fins", "balığın yüzgeçleri", PINK); k.py("koi_top_fin", X([(-280,215),(-60,400),(220,380),(90,190)]), 1650, 1730, note="Sırt yüzgeci"); k.py("koi_low_fin", X([(-240,-205),(-60,-380),(120,-340),(20,-200)]), 1650, 1730, note="Alt yüzgeç"); k.py("koi_patch", X([(-180,120),(40,110),(130,20),(-60,-30),(-220,40)]), 1550, 1830, note="Pembe benek")
    y = c.part("koi_eye", "balığın gözü", WHITE); y.py("koi_eye", ngon(48, 6, -440, 1910), 1590, 1790, note="Göz")
    u = c.part("koi_tail", "balığın kuyruğu", PINK); u.py("koi_tail", X([(400,40),(640,300),(860,340),(740,0),(860,-320),(640,-290),(400,-50)]), 1660, 1720, note="Kuyruk")
    c.move("koi", ["koi", "koi_fins", "koi_eye"], "swing", (0, 1690, 1870), (0, 0, 1), 11, 1.1); c.move("koi_tail", ["koi_tail"], "swing", (150, 1690, 1870), (0, 0, 1), 24, 1.1)
    g = c.part("edges", "neon kenarlar", VIOLET); g.box("underglow", 830, 910, -700, 700, 290, 365, True, "Alttan ışık"); g.box("nose_line", -500, 500, -2150, -2040, 640, 680, note="Burun çizgisi"); g.box("belt", 790, 832, -720, 720, 800, 840, True, "Yan çizgi")
    l = c.part("lamps", "farlar", WHITE); l.box("headlamp", 380, 660, -2060, -1880, 620, 700, True, "İnce far")
    c.wheels(r=430, w=270, rim_r=295, style="dish", rim_color=VIOLET); return c

def hyper():
    c = Car("hyper", "Gece hiper"); p = c.part("paint", "boyalı gövde", "#3B3D58")
    c.body(p, [(-2040,350),(-2150,420),(-2020,560),(-1300,800),(-700,760),(300,840),(1300,960),(2050,900),(2110,820),(2060,480),(1960,350)],
        [(-420,-2160),(420,-2160),(820,-1860),(860,-1000),(640,-500),(620,300),(840,900),(870,1800),(740,2120),(-740,2120),(-870,1800),(-840,900),(-620,300),(-640,-500),(-860,-1000),(-820,-1860)],
        [(-800,340),(800,340),(880,470),(880,760),(640,970),(-640,970),(-880,760),(-880,470)], "Beli ince, uzun kuyruklu gövde")
    c.flares(p, r0=575, r1=525, x0=700, x1=1000, zc=430, floor=360, well=490, tops=(0, 50))
    c.cabin(p, (480,-850,900), 760, (300,-250,350), 1230)
    c.glass("#1F2B4E", [(-420,830),(420,830),(290,1190),(-290,1190)], [[(-690,830),(-20,830),(-20,1190),(-230,1190)],[(80,830),(740,860),(370,1190),(80,1190)]])
    t = c.part("trim", "koyu parçalar", TRIM)
    t.pz("splitter", [(-440,-2230),(440,-2230),(920,-1880),(900,-1720),(-900,-1720),(-920,-1880)], 310, 365, note="Ön dudak"); t.box("sill", 620, 940, -740, 740, 320, 410, True, "Geniş eşik")
    t.py("diffuser", [(-760,340),(-700,560),(700,560),(760,340),(600,340),(520,460),(360,340),(240,460),(0,340),(-240,460),(-360,340),(-520,460),(-600,340)], 1980, 2200, note="Dişli difüzör")
    # arkada dev türbin
    b = c.part("housing", "türbin yuvası", PANEL); coney(b, "housing", 400, 1700, 350, 2140, 0, 800, 12, "Türbin yuvası")
    r = c.part("ring", "türbin halkası", LIME); hoop(r, "ring", ngon(385, 12, 0, 800), ngon(310, 12, 0, 800), 2090, 2215, "Yeşil neon halka")
    f = c.part("fan", "türbin kanatları", METAL); f.py("fan", star(110, 285, 7, 0, 800), 2125, 2185, note="Dönen kanatlar")
    k = c.part("fan_hub", "türbin göbeği", LIME); coney(k, "fan_hub", 125, 2110, 40, 2270, 0, 800, 7, "Parlak göbek")
    c.move("turbine", ["fan", "fan_hub"], "spin", (0, 2150, 800), (0, 1, 0), 540)
    # sırt yüzgeci ve kanat
    q = c.part("fin", "sırt yüzgeci", "#4A4D70"); q.px("back_fin", [(200,1200),(1500,1560),(1900,1560),(1800,1000),(900,940)], -32, 32, note="Köpek balığı yüzgeci")
    e = c.part("edges", "neon kenarlar", LIME); e.px("fin_edge", [(180,1225),(1490,1555),(1990,1555),(1990,1620),(1480,1620),(180,1275)], -26, 26, note="Yüzgecin neon kenarı")
    e.box("underglow", 860, 935, -700, 700, 250, 315, True, "Alttan ışık"); e.pz("nose_line", [(-420,-2245),(420,-2245),(880,-1910),(880,-1840),(410,-2185),(-410,-2185),(-880,-1840),(-880,-1910)], 372, 412, note="Burun çizgisi")
    for i, (x, h) in enumerate(((500, 200), (610, 270), (720, 330))): e.py("tail_blade", [(x-32,820-h*.55),(x+32,820-h*.55),(x+62,820+h*.35),(x-2,820+h*.35)], 1990, 2170, True, "Basamaklı stop bıçakları" if i == 0 else "")
    w = c.part("wing", "arka kanat", "#4A4D70"); w.px("wing", [(1840,1330),(1850,1385),(2190,1440),(2200,1395)], -860, 860, note="Geniş arka kanat")
    we = c.part("wing_glow", "kanadın ışığı", RED); we.box("wing_light", -860, 860, 2180, 2240, 1375, 1450, note="Boydan boya fren ışığı"); we.px("end_plate", [(1780,1240),(1780,1480),(2240,1540),(2240,1240)], 850, 890, True, "Kanat uç levhası")
    c.move("wing", ["wing", "wing_glow"], "slide", (0, 2000, 1380), (0, 0, 1), 45, .7)
    t.px("pylon", [(1800,900),(1900,1400),(2060,1400),(2040,900)], 400, 450, True, "Kanat ayağı")
    l = c.part("lamps", "farlar", WHITE); l.loft("headlamp", "xy(500)", box2(520,760,-1990,-1780), "xy(700)", box2(660,760,-1620,-1480), True, "Dikey çekik far")
    c.wheels(r=425, w=300, rim_r=300, spokes=7, rim_color=LIME); return c

ALL = [wedge, coupe, stripper, holosedan, hyper]
