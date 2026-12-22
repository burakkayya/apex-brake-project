"""Gökyüzü Adaları araçları. mm; ön -Y, üst +Z. Hepsi özgün: gerçek marka ya da başka oyun aracı örnek alınmadı.
Kamera arkadan baktığı için her aracın asıl imzası arkasındadır: pervane halkası, tüy kuyruk, balon, çark, rüzgâr türbinleri."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
GLASS, TRIM, LAMP, TAIL, METAL = "#27405C", "#3A3F4A", "#FFF3C4", "#FF3B30", "#D5DBE0"
RED, BRASS, CLOUD, SKY, GRASS = "#E94F64", "#E0A040", "#F4F7FF", "#7FC8FF", "#7CC46B"
BLUE, COPPER, PATINA, WICKER, LEATHER, SKIN = "#3E93E0", "#C9713D", "#3FA79A", "#B98350", "#7A4A32", "#D99A6C"

def strut(p, n, a, b, w, d=None, mir=False, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), mir, note)
def cone(p, n, r0, z0, r1, z1, k=8, x=0, y=0, note="", mir=False, ph=.5):
    p.loft(n, f"xy({z0:g})", ngon(r0, k, x, y, ph), f"xy({z1:g})", ngon(r1, k, x, y, ph), mir, note)
def pocket_z(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note)
    p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def hoop(p, n, r, w, y0, y1, cx, cz, k=12, note=""):
    """Arkadan görünen dik çember: iki yarım halka."""
    f = lambda R: [(cx+R*math.cos(2*math.pi*i/k), cz+R*math.sin(2*math.pi*i/k)) for i in range(k+1)]
    o, q, h = f(r), f(r-w), k//2
    p.py(n, o[:h+1]+q[:h+1][::-1], y0, y1, note=note); p.py(n, o[h:]+q[h:][::-1], y0, y1)
def blade(p, n, a, r0, r1, w0, w1, y0, y1, cx, cz, note=""):
    """Göbekten dışa genişleyen, ucu pahlı pervane kanadı."""
    e = lambda r, w: (cx+r*math.cos(a)-w*math.sin(a), cz+r*math.sin(a)+w*math.cos(a))
    p.py(n, [e(r0, -w0), e(r1*.8, -w1), e(r1, -w1*.45), e(r1, w1*.6), e(r1*.72, w1), e(r0, w0)], y0, y1, note=note)
def cog(cx, cz, r, k, t=.8):
    return [(cx+q*math.cos(2*math.pi*(i+d)/k), cz+q*math.sin(2*math.pi*(i+d)/k)) for i in range(k) for d, q in ((-.3, r*t), (-.2, r), (.2, r), (.3, r*t))]
def puff(p, n, x, y, z, r, h, k=7, mir=False, note=""):
    for i, ((a, s), (b, t)) in enumerate(zip(((0, .6), (.35, 1), (.72, .8)), ((.35, 1), (.72, .8), (1, .35)))):
        cone(p, n, r*s, z+h*a, r*t, z+h*b, k, x, y, note if i == 0 else "", mir)
def pilot(c, x, y, z, shirt, cap, wheel=True):
    """Deri başlıklı, gözlüklü pilot: gövde, uzanan kollar, iri baş."""
    s = c.part("shirt", "pilot ceketi", shirt)
    s.loft("torso", f"xy({z})", box2(x-180, x+180, y-110, y+130), f"xy({z+480})", box2(x-215, x+215, y-90, y+130), note="Pilotun gövdesi")
    for q in (-1, 1): strut(s, "arm", (x+q*140, y-300, z+230), (x+q*225, y+10, z+430), 110, 190, note="Kol" if q < 0 else "")
    k = c.part("skin", "pilot yüzü", SKIN); cone(k, "jaw", 115, z+520, 168, z+660, 8, x, y, "Yüz"); k.box("neck", x-60, x+60, y-50, y+70, z+460, z+560)
    h = c.part("cap", "pilot başlığı", cap); cone(h, "cap_low", 182, z+650, 178, z+760, 8, x, y+12, "Pilot başlığı"); cone(h, "cap_top", 178, z+760, 95, z+880, 8, x, y+12)
    g = c.part("goggles", "pilot gözlüğü", BRASS); g.box("goggles", x-150, x+150, y-205, y-120, z+660, z+750, note="Pilot gözlüğü"); g.box("strap", x-60, x+60, y+150, y+200, z+680, z+735, note="Arkada gözlük tokası")
    if wheel:
        w = c.part("steer", "direksiyon ve gösterge", TRIM); w.py("steer", ngon(175, 8, x, z+260), y-450, y-415, note="Direksiyon"); w.box("dash", x-260, x+260, y-600, y-440, z+120, z+260, note="Gösterge")

def propracer():
    c = Car("propracer", "Pervaneli yarışçı"); p = c.part("paint", "boyalı gövde", RED)
    c.body(p, [(-2020,520),(-2060,640),(-2060,820),(-1960,930),(-700,1090),(500,1110),(1500,1010),(1900,880),(1900,640),(1500,430),(-1700,390)],
        [(-330,-2100),(330,-2100),(470,-1800),(560,-900),(570,500),(430,1450),(250,1950),(-250,1950),(-430,1450),(-570,500),(-560,-900),(-470,-1800)],
        [(-330,380),(330,380),(570,600),(570,860),(330,1120),(-330,1120),(-570,860),(-570,600)], "Sekizgen kesitli, kuyruğa doğru incelen tekne gövde")
    for i, y in enumerate((-1300, 1300)):
        p.px("spat", [(y-590,430),(y-560,700),(y-330,950),(y+20,1010),(y+400,900),(y+(840 if i == 0 else 620),560),(y+(840 if i == 0 else 620),430)], 690, 1020, True, "Damla biçimli çamurluk" if i == 0 else "")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, 440, 505), 1150, 520, "Teker boşluğu" if i == 0 else "")
    pocket_z(p, "cockpit", [(-330,-420),(330,-420),(400,-200),(400,480),(250,620),(-250,620),(-400,480),(-400,-200)], 1150, 540, "Açık kokpit")
    w = c.part("wings", "krem kanatçıklar", CLOUD)
    for y in (-1300, 1300): w.px("wing", [(y-330,520),(y-260,620),(y+60,640),(y+400,560),(y+60,500)], -700, 700, note="Gövdeyi çamurluğa bağlayan kanat" if y < 0 else "")
    w.px("side_stripe", [(-1500,700),(1250,780),(1450,850),(1250,880),(-1500,840)], 535, 590, True, "Gövde boyunca beyaz şerit")
    n = c.part("nose", "pirinç burun", BRASS)
    n.loft("cowl", "xz(1960)", ngon(400, 8, 0, 735), "xz(2140)", ngon(330, 8, 0, 735), note="Yuvarlak burun halkası"); n.loft("spinner", "xz(2120)", ngon(150, 8, 0, 735), "xz(2290)", ngon(50, 8, 0, 735), note="Burun konisi")
    b = c.part("grille", "burun ızgarası", TRIM); b.py("grille", ngon(265, 8, 0, 735), -2165, -2100, note="Koyu hava girişi")
    b.box("skid", 60, 160, 1500, 2050, 330, 420, True, "Halkayı taşıyan alt kızak"); b.px("windscreen_base", [(-520,1060),(-400,1060),(-400,1130),(-520,1130)], -300, 300)
    cz = 1130
    r = c.part("ring", "pirinç pervane halkası", BRASS); hoop(r, "ring", 800, 105, 1880, 2180, 0, cz, 14, "Kocaman pervane halkası")
    s = c.part("stays", "halka kolları", TRIM)
    for a in (0, 1, 2):
        t = math.pi/2+2*math.pi*a/3; e = lambda R, q: (R*math.cos(t)-q*math.sin(t), cz+R*math.sin(t)+q*math.cos(t))
        s.py("stay", [e(60,-38), e(730,-38), e(730,38), e(60,38)], 1890, 1950, note="Göbeği tutan kol" if a == 0 else "")
    s.py("bearing", ngon(130, 8, 0, cz), 1840, 1990, note="Göbek yatağı"); s.px("pylon", [(1500,960),(1500,1060),(1860,1210),(1960,1210),(1960,1040),(1800,860)], -70, 70, note="Gövdeden göbeğe uzanan sırt")
    v = c.part("prop_a", "pervane", CLOUD)
    for i in range(4): blade(v, "blade", math.pi/4+math.pi*i/2, 60, 665, 70, 165, 2050, 2100, 0, cz, "Geniş pervane kanadı" if i == 0 else "")
    h = c.part("prop_hub", "pervane göbeği", RED); h.loft("hub", "xz(-2010)", ngon(150, 8, 0, cz), "xz(-2260)", ngon(55, 8, 0, cz), note="Kırmızı göbek konisi")
    c.move("propeller", ["prop_a", "prop_hub"], "spin", (0, 2075, cz), (0, 1, 0), 900)
    f = c.part("fins", "kuyruk kanatları", CLOUD)
    f.px("fin", [(1780,1900),(2060,1900),(2330,2380),(2130,2380)], -45, 45, note="Halkanın tepesindeki dik kuyruk")
    f.px("side_fin", [(1880,1010),(2160,1010),(2330,1360),(2180,1360),(1900,1240)], 780, 1110, True, "Yan kuyruk kanadı")
    t = c.part("fin_tips", "kuyruk şeritleri", RED); t.px("fin_tip", [(2010,2170),(2215,2170),(2345,2400),(2145,2400)], -55, 55, note="Kırmızı kuyruk ucu"); t.px("side_tip", [(1870,1000),(2170,1000),(2345,1370),(2170,1370),(1890,1250)], 1020, 1120, True)
    g = c.part("screen", "ön cam", GLASS); g.loft("screen", "xy(1080)", box2(-330,330,-560,-500), "xy(1330)", box2(-230,230,-420,-370), note="Küçük rüzgâr camı")
    e = c.part("seat", "deri koltuk", LEATHER); e.px("seat", [(250,650),(250,1080),(330,1320),(470,1320),(500,650)], -240, 240, note="Koltuk"); e.loft("headrest", "xy(1080)", box2(-210,210,450,1150), "xy(1290)", box2(-120,120,480,760), note="Arkaya akan başlık")
    pilot(c, 0, 90, 640, WICKER, LEATHER)
    q = c.part("scarf", "uçuşan atkı", CLOUD); q.px("scarf", [(190,1120),(420,1190),(640,1130),(900,1230),(930,1390),(660,1290),(430,1350),(190,1240)], 90, 150, note="Rüzgârda uçuşan atkı")
    c.move("scarf", ["scarf"], "swing", (120, 190, 1180), (0, 0, 1), 15, 2.4)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(115, 8, 855, 720), -1935, -1780, True, "Çamurluk farı")
    k = c.part("tails", "stoplar", TAIL); k.py("tail", ngon(95, 8, 855, 700), 1830, 1955, True, "Çamurluk stopu"); 
    k.box("ring_tail", -190, 190, 2170, 2215, 355, 415, note="Halkanın altında stop")
    c.wheels(r=440, w=270, rim_r=290, spokes=6, rim_color=BRASS); return c

def feathers(root, tips, w):
    """Kökten açılan, uçları yuvarlak tüyler; her biri ayrı çokgen."""
    out = []
    for (x, z) in tips:
        dx, dz = x-root[0], z-root[1]; L = math.hypot(dx, dz); dx, dz = dx/L, dz/L; nx, nz = -dz, dx
        q = lambda d, k: (root[0]+dx*L*d+nx*k*w, root[1]+dz*L*d+nz*k*w)
        out.append([q(0, -.35), q(.8, -1), q(1, -.45), q(1, .45), q(.8, 1), q(0, .35)])
    return out

def wingster():
    c = Car("wingster", "Kanatçıklı roadster"); p = c.part("paint", "boyalı gövde", BLUE)
    c.body(p, [(-1960,430),(-2120,560),(-2140,720),(-1980,880),(-800,1010),(900,1040),(1750,960),(2060,780),(2060,560),(1950,420)],
        [(-380,-2150),(380,-2150),(720,-1850),(830,-900),(830,900),(740,1700),(470,2080),(-470,2080),(-740,1700),(-830,900),(-830,-900),(-720,-1850)],
        [(-780,400),(780,400),(850,540),(850,820),(640,1050),(-640,1050),(-850,820),(-850,540)], "Kuş gövdesi gibi yuvarlak roadster")
    c.flares(p, r0=620, r1=545, x0=720, x1=985, zc=440, floor=390, well=500)
    pocket_z(p, "cockpit", [(-560,-480),(560,-480),(600,-200),(600,560),(430,720),(-430,720),(-600,560),(-600,-200)], 1080, 480, "Açık kabin")
    w = c.part("cream", "krem göğüs", CLOUD)
    w.loft("chest", "xz(2060)", [(-470,470),(470,470),(330,800),(-330,800)], "xz(2175)", [(-330,520),(330,520),(230,740),(-230,740)], note="Krem göğüs paneli")
    w.px("belly", [(-760,440),(760,440),(640,640),(-600,640)], 835, 885, True, "Yanda krem karın çizgisi")
    w.px("seat", [(300,600),(300,760),(480,1230),(600,1230),(640,600)], -480, 480, note="Krem koltuk")
    b = c.part("beak", "gaga ızgara", BRASS); b.loft("beak", "xz(2130)", [(-210,600),(210,600),(150,790),(-150,790)], "xz(2360)", [(-50,600),(50,600),(36,645),(-36,645)], note="Gaga biçimli burun")
    b.px("hood_line", [(-1980,890),(-820,1015),(-820,1050),(-1960,930)], -45, 45, note="Kaput ortası pirinç çıta")
    g = c.part("screen", "ön cam", GLASS); g.px("screen", [(-740,990),(-680,990),(-510,1300),(-550,1300)], -400, 400, note="Yatık alçak cam")
    g.px("screen_side", [(-700,980),(-430,980),(-430,1130),(-520,1295),(-550,1295)], 400, 450, True, "Camın yan kulağı")
    pilot(c, 230, 130, 640, CLOUD, RED)
    for s, tag in ((1, "l"), (-1, "r")):
        r = (s*740, 830)
        A = c.part("wing_"+tag, "kanat tüyleri", CLOUD); B = c.part("wing_low_"+tag, "kanadın kısa tüyleri", SKY); D = c.part("wing_root_"+tag, "kanat omzu", BRASS)
        for i, f in enumerate(feathers(r, [(s*x, z) for x, z in ((980,1890),(1190,1700),(1310,1460))], 105)): A.py("feather", f[::s], 700+i*45, 736+i*45, note="Uzun tüy" if i == 0 else "")
        for i, f in enumerate(feathers(r, [(s*x, z) for x, z in ((900,1510),(1070,1370),(1190,1190))], 110)): B.py("feather", f[::s], 850+i*40, 884+i*40, note="Kısa tüy" if i == 0 else "")
        D.py("shoulder", ngon(130, 7, r[0]+s*30, r[1]+30), 660, 900, note="Kanat mafsalı")
        c.move("wing_"+tag, ["wing_"+tag, "wing_low_"+tag, "wing_root_"+tag], "swing", (r[0], 850, r[1]), (0, 1, 0), 13, 1.1)
    F = [c.part("tail_"+n, "kuyruk tüyü", col) for n, col in (("a", CLOUD), ("b", SKY), ("c", RED))]
    fan = feathers((0, 760), [(-820,1330),(-590,1640),(-300,1830),(0,1900),(300,1830),(590,1640),(820,1330)], 150)
    for i, f in enumerate(fan): F[(1, 0, 1, 2, 1, 0, 1)[i]].py("feather", f, *((2085,2125) if i % 2 else (2030,2070)), note="Yelpaze kuyruk tüyü" if i < 2 or i == 3 else "")
    h = c.part("tail_root", "kuyruk göbeği", BRASS); h.py("tail_root", ngon(230, 8, 0, 760), 1990, 2160, note="Yelpazenin göbeği"); h.py("tail_ring", ngon(110, 6, 0, 760), 2140, 2200)
    c.move("tail", ["tail_a", "tail_b", "tail_c", "tail_root"], "swing", (0, 2090, 760), (1, 0, 0), 7, .8)
    m = c.part("metal", "krom tamponlar", METAL); m.pz("rear_bumper", [(-600,2140),(600,2140),(860,1960),(830,1890),(560,2050),(-560,2050),(-830,1890),(-860,1960)], 420, 530, note="Arka tampon")
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(155, 8, 560, 740), -2060, -1820, True, "İri kuş gözü far")
    e = c.part("pupils", "göz bebekleri", TRIM); e.py("pupil", ngon(70, 6, 545, 750), -2075, -2040, True, "Göz bebeği")
    k = c.part("tails", "stoplar", TAIL); k.py("tail", ngon(100, 8, 690, 680), 1800, 1990, True, "Yuvarlak stop")
    c.wheels(r=440, w=280, rim_r=300, spokes=7, rim_color=CLOUD); return c

def balloonvan():
    c = Car("balloonvan", "Balon minibüs"); p = c.part("paint", "boyalı gövde", GRASS)
    c.body(p, [(-1950,440),(-2060,580),(-2050,900),(-1900,1090),(1960,1090),(2070,960),(2070,580),(1980,440)],
        [(-500,-2080),(500,-2080),(800,-1850),(860,-1400),(860,1800),(720,2080),(-720,2080),(-860,1800),(-860,-1400),(-800,-1850)],
        [(-820,420),(820,420),(870,560),(870,1010),(800,1100),(-800,1100),(-870,1010),(-870,560)], "Yuvarlak köşeli kısa minibüs")
    c.flares(p, r0=620, r1=560, x0=760, x1=985, zc=440, floor=410, well=505)
    u = c.part("upper", "krem üst gövde", CLOUD); c.cabin(u, (800,-1820,1980), 1080, (690,-1330,1850), 1700, "Krem üst kabin"); u.loft("roof", "xy(1700)", rect(690,-1330,1850), "xy(1800)", rect(560,-1130,1690), note="Tavan kubbesi")
    c.glass(GLASS, [(-680,1180),(680,1180),(620,1610),(-620,1610)], [[(-1540,1180),(-850,1180),(-850,1600),(-1210,1600)],[(-730,1180),(130,1180),(130,1600),(-730,1600)],[(250,1180),(1760,1180),(1720,1600),(250,1600)]])
    b = c.part("wicker", "hasır kuşak", WICKER)
    b.box("wicker_side", 855, 915, -640, 640, 520, 930, True, "Sepet örgülü yan panel"); b.box("wicker_back", -560, 560, 2050, 2130, 560, 1000, note="Sepet örgülü arka kapak")
    b.box("roof_rim", -640, 640, -1000, -900, 1780, 1960, note="Tavan sepetinin kenarı"); b.box("roof_rim", -640, 640, 1480, 1580, 1780, 1960); b.box("roof_side", 540, 640, -950, 1530, 1780, 1960, True)
    d = c.part("weave", "sepet şeritleri", LEATHER)
    for z in (640, 800): d.box("weave_side", 900, 930, -640, 640, z, z+50, True, "Örgü şeridi" if z == 640 else ""); d.box("weave_back", -560, 560, 2115, 2145, z+30, z+80)
    d.box("roof_floor", -560, 560, -920, 1500, 1790, 1830, note="Tavan sepetinin tabanı")
    X, Y, Z, R, H, K = 0, 300, 2230, 1080, 1560, 10
    prof = ((0, .34), (.22, .78), (.5, 1), (.76, .84), (.93, .48), (1, .2))
    e = c.part("envelope", "balonun krem dilimleri", CLOUD); s = c.part("gores", "balonun kırmızı dilimleri", RED)
    for i in range(5): cone(e, "envelope", R*prof[i][1], Z+H*prof[i][0], R*prof[i+1][1], Z+H*prof[i+1][0], K, X, Y, "Balon zarfı" if i == 0 else "")
    for g in range(0, K, 2):
        for i in range(5):
            f = lambda t: [ngon(R*t*q, K, X, Y)[j % K] for q, j in ((.7, g), (1.025, g), (1.025, g+1), (.7, g+1))]
            s.loft("gore", f"xy({Z+H*prof[i][0]+(-12 if i == 0 else 0):g})", f(prof[i][1]), f"xy({Z+H*prof[i+1][0]+(14 if i == 4 else 0):g})", f(prof[i+1][1]), note="Kırmızı dilim" if g == i == 0 else "")
    m = c.part("skirt", "balon eteği", BRASS); cone(m, "skirt", 300, Z-130, 390, Z+40, K, X, Y, "Pirinç etek halkası"); cone(m, "crown", 230, Z+H-10, 120, Z+H+70, 8, X, Y, "Tepe kapağı")
    o = c.part("ropes", "balon halatları", LEATHER)
    for y in (-1, 1): strut(o, "rope", (560, Y+y*760, 1820), (330, Y+y*240, Z-60), 50, note="Balonu tutan halat" if y < 0 else "", mir=True)
    c.move("balloon", ["envelope", "gores", "skirt", "ropes"], "slide", (0, Y, Z), (0, 0, 1), 45, .7)
    q = c.part("burner", "ısıtıcı", TRIM); cone(q, "burner", 190, 1800, 150, 1960, 8, X, Y, "Isıtıcı gövdesi")
    v = c.part("flame", "ısıtıcı alevi", "#FFB23E"); cone(v, "flame", 90, 1940, 130, 2020, 6, X, Y, "Isıtıcı alevi"); cone(v, "flame", 130, 2020, 25, 2210, 6, X, Y)
    c.move("flame", ["flame"], "pulse", (X, Y, 1940), (0, 0, 1), .22, 3)
    t = c.part("trim", "siyah parçalar", TRIM)
    t.pz("front_bumper", [(-540,-2180),(540,-2180),(860,-1980),(840,-1880),(500,-2070),(-500,-2070),(-840,-1880),(-860,-1980)], 430, 570, note="Ön tampon"); t.box("rear_bumper", -820, 820, 2040, 2180, 420, 540, note="Arka tampon")
    t.box("sill", 800, 960, -680, 680, 380, 470, True, "Basamak"); t.box("grille", -300, 300, -2090, -2030, 640, 760, note="Izgara")
    j = c.part("sacks", "kum torbaları", "#D9B77E")
    for x in (400, 690): cone(j, "sack", 110, 1130, 145, 1250, 7, x, 2110, "Arkada sarkan kum torbası" if x == 400 else "", True); cone(j, "sack", 145, 1250, 50, 1420, 7, x, 2110, "", True)
    c.move("sacks", ["sacks"], "swing", (0, 2110, 1440), (1, 0, 0), 8, 1.2)
    z = c.part("ladder", "arka merdiven", BRASS)
    z.box("ladder_side", 130, 180, 2030, 2100, 1080, 1990, True, "Tavana çıkan merdiven")
    for h in (1200, 1400, 1600, 1800): z.box("rung", -170, 170, 2045, 2085, h, h+50)
    z.box("sack_rail", 160, 830, 2080, 2140, 1420, 1470, True, "Torba askısı"); z.box("rail_arm", 740, 790, 1880, 2100, 1420, 1470, True)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(150, 8, 530, 830), -2110, -1900, True, "Yuvarlak far")
    k = c.part("tails", "stoplar", TAIL); k.box("tail", 610, 760, 2030, 2100, 620, 900, True, "Dik stop")
    c.wheels(r=440, w=280, rim_r=285, style="dish", rim_color=CLOUD); return c

def copper():
    c = Car("copper", "Bakır coupe"); p = c.part("paint", "boyalı gövde", COPPER)
    c.body(p, [(-2000,420),(-2120,560),(-2120,860),(-1960,980),(-900,1080),(1100,1090),(1850,960),(2080,740),(2080,520),(1980,400)],
        [(-300,-2130),(300,-2130),(480,-1900),(700,-900),(850,-300),(860,1200),(720,1900),(480,2100),(-480,2100),(-720,1900),(-860,1200),(-850,-300),(-700,-900),(-480,-1900)],
        [(-760,380),(760,380),(870,520),(870,860),(620,1100),(-620,1100),(-870,860),(-870,520)], "Uzun burunlu, geniş omuzlu gövde")
    c.cabin(p, (720,-560,1500), 1030, (500,-60,700), 1570, "Alçak, geriye akan kabin")
    c.flares(p, r0=640, r1=560, x0=560, x1=990, zc=450, floor=390, well=510)
    c.glass(GLASS, [(-560,1130),(560,1130),(460,1500),(-460,1500)], [[(-370,1130),(360,1130),(360,1500),(-60,1500)],[(470,1130),(1080,1130),(700,1500),(470,1500)]])
    b = c.part("brass", "pirinç parçalar", BRASS)
    b.py("grille_ring", ngon(330, 10, 0, 730), -2190, -2050, note="Yuvarlak pirinç burun"); b.px("spine", [(-2060,930),(-900,1080),(-520,1090),(-520,1130),(-900,1130),(-2040,990)], -50, 50, note="Kaput sırtı"); b.px("roof_spine", [(-90,1560),(700,1560),(1560,1010),(1620,1040),(740,1625),(-90,1625)], -50, 50, note="Tavandan arkaya inen sırt")
    b.px("belt", [(-1450,790),(1500,800),(1500,850),(-1450,840)], 850, 890, True, "Perçinli kuşak")
    for y in (-420, 0, 420): b.px("rivet", ngon(48, 6, y, 660), 860, 905, True, "İri perçin" if y == -420 else "")
    b.pz("rear_bumper", [(-560,2210),(560,2210),(860,2010),(830,1930),(530,2110),(-530,2110),(-830,1930),(-860,2010)], 400, 520, note="Kıvrık arka tampon"); b.pz("front_bumper", [(-420,-2290),(420,-2290),(840,-2010),(800,-1930),(380,-2190),(-380,-2190),(-800,-1930),(-840,-2010)], 400, 510, note="Ön tampon")
    g = c.part("grille", "burun ızgarası", TRIM); g.py("grille", ngon(255, 10, 0, 730), -2215, -2160, note="Koyu ızgara"); g.box("sill", 780, 960, -620, 620, 350, 440, True, "Eşik")
    g.py("gear_well", ngon(430, 12, 0, 850), 1930, 2105, note="Arkadaki dişli yuvası")
    a = c.part("gear", "büyük dişli", BRASS); a.py("gear", cog(0, 850, 385, 10), 2095, 2160, note="Arkada dönen büyük dişli")
    h = c.part("gear_arms", "dişli kolları", PATINA); h.py("gear_arms", cog(0, 850, 250, 5, .42), 2150, 2195, note="Dişlinin bakır yeşili göbeği"); h.py("gear_cap", ngon(75, 6, 0, 850), 2180, 2230)
    c.move("gear", ["gear", "gear_arms"], "spin", (0, 2130, 850), (0, 1, 0), 150)
    o = c.part("small_gears", "küçük dişliler", "#8F4E28"); o.py("small_gear", cog(545, 850, 190, 7, .76), 2050, 2150, True, "Yan küçük dişli")
    t = c.part("pipes", "buhar bacaları", PATINA)
    for x, y, z in ((640, 1330, 1690), (640, 1640, 1480)): cone(t, "pipe", 95, 900, 95, z, 8, x, y, "Dik buhar bacası" if y == 1330 else "", True); cone(t, "pipe_mouth", 105, z-60, 150, z+60, 8, x, y, "", True)
    s = c.part("steam", "buhar bulutu", CLOUD)
    puff(s, "steam", 640, 1360, 1720, 185, 280, 7, True, "Bacadan çıkan buhar"); puff(s, "steam_small", 640, 1690, 1510, 145, 210, 7, True)
    c.move("steam", ["steam"], "pulse", (0, 1500, 1650), (0, 0, 1), .12, 1.8)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(165, 8, 600, 800), -1990, -1700, True, "İri yuvarlak far"); m = c.part("lamp_rims", "far çerçevesi", BRASS); m.py("lamp_rim", ngon(200, 8, 600, 800), -1930, -1640, True, "Pirinç far çanağı")
    k = c.part("tails", "stoplar", TAIL); k.py("tail", ngon(95, 8, 760, 640), 1880, 2060, True, "Yuvarlak stop")
    c.wheels(r=450, w=280, rim_r=315, spokes=8, rim_color=BRASS); return c

def windbuggy():
    c = Car("windbuggy", "Rüzgâr buggy'si"); p = c.part("paint", "boyalı gövde", "#FFC94A")
    c.body(p, [(-1850,520),(-1990,640),(-1960,760),(-900,960),(700,980),(1500,900),(1600,700),(1500,480),(-900,420)],
        [(-200,-2000),(200,-2000),(400,-1500),(560,-700),(560,900),(440,1600),(-440,1600),(-560,900),(-560,-700),(-400,-1500)],
        [(-420,400),(420,400),(600,560),(600,800),(440,990),(-440,990),(-600,800),(-600,560)], "Kano gibi dar gövde")
    pocket_z(p, "cockpit", [(-400,-600),(400,-600),(430,-300),(430,560),(-430,560),(-430,-300)], 1020, 480, "Açık kokpit")
    p.px("front_guard", [(-1800,900),(-1640,1000),(-1000,1000),(-820,880),(-820,830),(-1000,950),(-1640,950),(-1800,850)], 700, 1000, True, "İnce ön çamurluk")
    t = c.part("tubes", "boru iskelet", CLOUD)
    for y in (-1300, 1300):
        for z in (430, 700): t.box("arm", -720, 720, y-(180 if z > 500 else -110), y-(110 if z > 500 else -180), z, z+70, note="Açık süspansiyon kolu" if y < 0 and z == 430 else "")
    strut(t, "guard_leg", (640, -1270, 480), (780, -1300, 960), 70, note="Çamurluk ayağı", mir=True)
    strut(t, "roll_post", (520, 620, 820), (330, 700, 1700), 90, note="Koltuk arkasında kafes", mir=True); t.box("roll_top", -375, 375, 655, 745, 1660, 1750)
    strut(t, "roll_stay", (430, 1450, 850), (330, 730, 1650), 70, mir=True)
    t.box("nose_bar", -420, 420, -2090, -2010, 560, 640, note="Ön boru"); t.box("nose_leg", 230, 300, -2060, -1700, 560, 640, True)
    s = c.part("seat", "koltuk", RED); s.px("seat", [(60,560),(60,700),(380,680),(480,1240),(600,1240),(560,560)], -260, 260, note="Kırmızı koltuk")
    s.px("side_wave", [(-1300,700),(-900,860),(-300,760),(200,880),(900,740),(1300,760),(900,650),(200,790),(-300,670),(-900,770)], 480, 625, True, "Yanda rüzgâr çizgisi")
    pilot(c, 0, 220, 620, BLUE, CLOUD)
    m = c.part("mast", "direk ve serenler", LEATHER); cone(m, "mast", 62, 850, 45, 3080, 6, 0, 860, "Yelken direği"); m.box("yard", -640, 640, 790, 860, 2930, 3000, note="Üst seren"); m.box("boom", -900, 900, 790, 860, 1810, 1880, note="Alt seren")
    a = c.part("sail_a", "yelken", CLOUD); b = c.part("sail_b", "yelken şeritleri", RED); W = lambda z: 880-(z-1850)*.235
    for i in range(5):
        z0, z1 = 1850+i*220, 2070+i*220
        y = lambda q: 905+[0, 95, 140, 140, 95, 0][q]
        (b if i % 2 else a).loft("panel", f"xy({z0})", box2(-W(z0), W(z0), y(i), y(i)+40), f"xy({z1})", box2(-W(z1), W(z1), y(i+1), y(i+1)+40), note="Rüzgârla şişen yelken dilimi" if i < 2 else "")
    c.move("sail", ["mast", "sail_a", "sail_b"], "swing", (0, 860, 900), (0, 0, 1), 9, .6)
    d = c.part("turbine_deck", "türbin rafı", TRIM); d.box("deck", -900, 900, 1560, 2010, 780, 860, note="Arka türbin rafı"); d.box("deck_leg", 260, 360, 1350, 1640, 560, 800, True); d.box("turbine_post", 580, 620, 1770, 1810, 850, 1760, True, "Türbin mili"); d.box("top_bar", -660, 660, 1750, 1830, 1730, 1790, note="Üst yatak"); d.box("top_leg", -40, 40, 1750, 1830, 850, 1750)
    for q, tag in ((1, "l"), (-1, "r")):
        for part, col, ph in (("vane_a_"+tag, SKY, 0), ("vane_b_"+tag, RED, .5)):
            v = c.part(part, "dikey türbin kanadı", col)
            for i in range(2):
                a = 2*math.pi*(i/2+ph/2); e = lambda r, t: (q*600+r*math.cos(a+t), 1790+r*math.sin(a+t))
                v.pz("vane", [e(45,-.3), e(180,-.42), e(275,-.05), e(290,.3), e(200,-.02), e(60,.5)], 900, 1690, note="Rüzgârı tutan kıvrık kanat" if i == 0 else "")
        c.move("turbine_"+tag, ["vane_a_"+tag, "vane_b_"+tag], "spin", (q*600, 1790, 1300), (0, 0, 1), q*420)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(115, 8, 330, 860), -1720, -1500, True, "Yuvarlak far")
    k = c.part("tails", "stoplar", TAIL); k.box("tail", 640, 880, 2000, 2050, 770, 870, True, "Raf stopu"); k.box("tail_mid", -130, 130, 1590, 1640, 600, 720, note="Orta stop")
    c.wheels(r=460, w=320, rim_r=270, spokes=5, rim_color=RED); return c

ALL = [propracer, wingster, balloonvan, copper, windbuggy]
if __name__ == "__main__":
    for f in ALL: c = f(); c.write(sys.argv[1]); print(c.key, len(c.parts), "parça")
