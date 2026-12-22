"""Şeker Diyarı araçları. mm; ön -Y, üst +Z. Hepsi özgün: gerçek marka ya da başka oyun aracı örnek alınmadı."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
GLASS, TRIM, LAMP, TAIL, CHROME = "#4A3A5C", "#5A3A4A", "#FFF6D0", "#FF3B4E", "#F3E6EE"
PINK, MINT, VANILLA, BLUSH, CHOC = "#FF8CC6", "#8DE0D0", "#FFE3B0", "#FFD6EC", "#7A4A32"
HOT, DOUGH, CREAM, LEMON, LILAC, CHERRY, WAFFLE, WAFFLE2, DARKCHOC, SKYB, LIME, GOLD = "#FF5FA8", "#E9B26C", "#FFF7EA", "#FFD23F", "#B99AF2", "#F2304A", "#EDB868", "#C88843", "#5B3322", "#6FC8FF", "#8EDB5A", "#FFC445"

def yd(p, n, prof, k, cx, cz, note="", mir=False, ph=.5):
    """Arkaya bakan yuvarlak kütle: prof = [(y, yarıçap), ...]."""
    for i, ((a, r), (b, q)) in enumerate(zip(prof, prof[1:])):
        p.loft(n, f"xz({-a:g})", ngon(r, k, cx, cz, ph), f"xz({-b:g})", ngon(q, k, cx, cz, ph), mir, note if i == 0 else "")
def zd(p, n, prof, k, cx, cy, note="", mir=False, ph=.5):
    """Dik yuvarlak kütle: prof = [(z, yarıçap), ...]."""
    for i, ((a, r), (b, q)) in enumerate(zip(prof, prof[1:])):
        p.loft(n, f"xy({a:g})", ngon(r, k, cx, cy, ph), f"xy({b:g})", ngon(q, k, cx, cy, ph), mir, note if i == 0 else "")
def ball(p, n, r, z, x, y, k=8, note="", mir=False): zd(p, n, [(z, r*.55), (z+r*.5, r), (z+r*1.15, r*.95), (z+r*1.75, r*.45)], k, x, y, note, mir)
def cut_y(p, n, poly, y0, depth, note=""):
    n = p.nm(n); p.note(note); p.l += [f"  sketch {n}_plan on xz({-y0:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def cut_z(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note); p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def wavy(r, d, k, cx, cz): return [(cx+(r if i % 2 else r-d)*math.cos(math.pi*2*i/k), cz+(r if i % 2 else r-d)*math.sin(math.pi*2*i/k)) for i in range(k)]
def stick(cx, cz, r, a, L, w, t):
    """Merkezden r uzakta, a açısında, t kadar dönük küçük çubuk (şeker serpme)."""
    x, z = cx+r*math.cos(a), cz+r*math.sin(a); C, S = math.cos(t), math.sin(t)
    return [(x+u*C-v*S, z+u*S+v*C) for u, v in ((-L/2, -w/2), (L/2, -w/2), (L/2, w/2), (-L/2, w/2))]
def strut(p, n, a, b, w, d=None, mir=False, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), mir, note)
def donut_wheels(c, r, w, dough, icing):
    """Lastik yerine donut: hamur halka, dışında akmış krema."""
    c.wheels(r=r, w=w); h = w/2; ng = lambda R, k=16: ngon(R, k)
    t = c.tire = Part(f"{c.title}: donut lastik", dough)
    for a, x, b, y in ((r-70, -h, r, -h+80), (r, -h+80, r, h-80), (r, h-80, r-70, h)): t.loft("dough", f"yz({x:g})", ng(a), f"yz({y:g})", ng(b), note="Kızarmış hamur" if a != b and x < 0 else "")
    n = t.nm("hole"); t.l += [f"  sketch {n}_plan on yz({h:g}) {{ outline = polygon({P(ng(120, 8))}) }}", f"  {n} = cut({n}_plan, depth: 90)"]
    q = c.rim = Part(f"{c.title}: donut kreması", icing); q.px("icing", wavy(r-45, 60, 16, 0, 0), h-30, h+35, note="Akmış krema")
    n = q.nm("hole"); q.l += [f"  sketch {n}_plan on yz({h+35:g}) {{ outline = polygon({P(ng(150, 8))}) }}", f"  {n} = cut({n}_plan, depth: 80)"]

def donutcup():
    c = Car("donutcup", "Donut kupa"); p = c.part("paint", "boyalı gövde", MINT)
    c.body(p, [(-1960,430),(-2090,560),(-2070,760),(-1900,880),(-800,980),(900,1000),(1880,990),(2060,900),(2080,600),(1950,430)],
        [(-620,-2100),(620,-2100),(810,-1880),(850,-600),(850,1200),(800,1900),(680,2090),(-680,2090),(-800,1900),(-850,1200),(-850,-600),(-810,-1880)],
        [(-800,410),(800,410),(860,540),(860,840),(760,1010),(-760,1010),(-860,840),(-860,540)], "Tombul, yuvarlak hatlı kupa gövde")
    c.flares(p, r0=620, r1=560, x0=600, x1=970, zc=440, floor=410, well=510)
    c.cabin(p, (710,-760,1320), 960, (560,-230,800), 1440)
    c.glass(GLASS, [(-590,1040),(590,1040),(490,1390),(-490,1390)], [[(-560,1040),(240,1040),(240,1385),(-190,1385)],[(330,1040),(1130,1040),(800,1385),(330,1385)]])
    i = c.part("icing", "çilekli krema", HOT)
    i.loft("roof_icing", "xy(1415)", rect(625,-290,860), "xy(1530)", rect(520,-150,730), note="Tavandan akan krema")
    for y, L in ((-130, 90), (80, 190), (300, 110), (520, 230), (720, 120)): i.box("drip", 560, 640, y-75, y+75, 1425-L, 1440, True, "Yandan sarkan damlalar" if y < -100 else "")
    for x, L in ((-420, 70), (-150, 150), (120, 80), (390, 130)): i.loft("front_drip", f"xy({1430-L})", box2(x-80,x+80,-300-L*1.0,-230-L), "xy(1440)", box2(x-90,x+90,-300,-200), note="Öndeki damlalar" if x < -400 else "")
    i.loft("hood_icing", "xz(900)", [(-330,930),(330,930),(330,1000),(-330,1000)], "xz(1880)", [(-230,820),(230,820),(230,915),(-230,915)], note="Kaput kreması")
    d = c.part("dough", "arkadaki dev donut", DOUGH); Z = 1500
    yd(d, "donut", [(1430,430),(1530,560),(1790,560),(1890,460)], 14, 0, Z, "Bagajda dikili dev donut"); cut_y(d, "hole", ngon(165, 8, 0, Z), 1400, 520, "Donut deliği")
    f = c.part("glaze", "donut kreması", HOT); f.py("glaze", wavy(525, 75, 18, 0, Z), 1830, 1945, note="Dalgalı krema"); cut_y(f, "hole", ngon(205, 8, 0, Z), 1800, 180)
    f.py("glaze_front", wavy(525, 75, 18, 0, Z), 1385, 1480); cut_y(f, "hole_front", ngon(205, 8, 0, Z), 1300, 190)
    for n, col, o in (("a", LEMON, 0), ("b", CREAM, 1), ("d", SKYB, 2)):
        s = c.part("sprinkle_"+n, "renkli serpmeler", col)
        for j in range(5): a = 2*math.pi*(j*3+o)/15; s.py("sprinkle", stick(0, Z, 300+70*((j+o) % 3), a, 125, 42, a*2.3+o), 1920, 1980, note="Serpme" if j == 0 else "")
    c.move("donut", ["dough", "glaze", "sprinkle_a", "sprinkle_b", "sprinkle_d"], "spin", (0, 1660, Z), (0, 1, 0), 50)
    w = c.part("wafer", "gofret tampon ve ayaklar", VANILLA)
    w.box("rear_wafer", -760, 760, 2060, 2170, 470, 610, note="Gofret arka tampon"); w.box("front_wafer", -640, 640, -2180, -2060, 450, 580, note="Gofret ön tampon")
    for x in (-430, 430): w.box("stand", x-70, x+70, 1560, 1780, 940, 1260, note="Donut ayağı" if x < 0 else "")
    m = c.part("mouth", "ızgara", TRIM); m.py("smile", [(-420,790),(-330,660),(330,660),(420,790),(290,740),(-290,740)], -2110, -1980, note="Gülümseyen ızgara")
    q = c.part("straw", "pipet egzozlar", CHERRY); yd(q, "straw", [(1960,75),(2230,75)], 8, 430, 420, "Pipet egzoz", True)
    l = c.part("lamps", "farlar", LAMP); yd(l, "headlamp", [(-2110,110),(-1850,150)], 8, 560, 780, "Yuvarlak far", True)
    r = c.part("tails", "stoplar", TAIL); yd(r, "tail", [(1950,130),(2110,130),(2150,85)], 8, 590, 790, "Kiraz stop", True)
    donut_wheels(c, 445, 280, DOUGH, HOT); return c

def conevan():
    c = Car("conevan", "Külah minibüs"); p = c.part("paint", "boyalı gövde", PINK)
    c.body(p, [(-2010,440),(-2110,580),(-2090,820),(-1960,940),(1900,940),(2060,860),(2080,580),(1980,440)],
        [(-600,-2120),(600,-2120),(800,-1900),(840,-1400),(840,1900),(740,2090),(-740,2090),(-840,1900),(-840,-1400),(-800,-1900)],
        [(-810,420),(810,420),(850,550),(850,860),(790,950),(-790,950),(-850,860),(-850,550)], "Kısa burunlu şasi gövde")
    c.flares(p, r0=600, r1=550, x0=600, x1=965, zc=435, floor=420, well=490)
    c.cabin(p, (790,-1960,-60), 930, (680,-1420,-140), 1660, "Sürücü kabini")
    c.glass(GLASS, [(-690,1040),(690,1040),(610,1560),(-610,1560)], [[(-1640,1040),(-1010,1040),(-1010,1560),(-1330,1560)],[(-920,1040),(-250,1040),(-250,1560),(-920,1560)]])
    r = c.part("roof", "krema tavan", CREAM); r.loft("roof", "xy(1645)", rect(740,-1490,-60), "xy(1770)", rect(590,-1240,-160), note="Krema tavan")
    for y, L in ((-1200, 120), (-850, 230), (-480, 140)): r.box("drip", 670, 755, y-100, y+100, 1660-L, 1680, True, "Kremadan damlalar" if y < -999 else "")
    w = c.part("cup", "waffle külah kasa", WAFFLE); lo, hi = (640,120,1880), (880,-20,2130)
    w.loft("cup", "xy(920)", rect(*lo), "xy(1560)", rect(*hi), note="Yukarı açılan külah kasa")
    g = c.part("lattice", "külah çizgileri", WAFFLE2); T = lambda z: (z-920)/640; W = lambda z: 640+240*T(z); B = lambda z: 1880+250*T(z); F = lambda z: 120-140*T(z)
    for z in (1060, 1250, 1440): g.loft("band", f"xy({z})", rect(W(z)+24,F(z)-10,B(z)+24), f"xy({z+50})", rect(W(z+50)+24,F(z+50)-10,B(z+50)+24), note="Külahın yatay çizgisi" if z == 1060 else "")
    for t in (-.75, -.25, .25, .75): strut(g, "rib", (t*640, 1880, 920), (t*880, 2130, 1560), 50, 60, note="Külahın dik çizgisi" if t < -.5 else "")
    for t in (.15, .4, .65, .9): g.loft("side_rib", "xy(920)", box2(610,665,120+1760*t-25,120+1760*t+25), "xy(1560)", box2(850,905,-20+2150*t-25,-20+2150*t+25), True)
    e = c.part("collar", "külah ağzı", VANILLA); e.loft("collar", "xy(1530)", rect(925,-50,2170), "xy(1640)", rect(945,-60,2190), note="Kalın külah ağzı")
    S = []
    for n, col, x, y, z, R in (("strawberry", BLUSH, -430, 1130, 1600, 500), ("mint", MINT, 430, 1130, 1600, 500), ("vanilla", LEMON, 0, 1080, 2110, 480), ("lilac", LILAC, 0, 420, 1600, 480)):
        s = c.part(n, "dondurma topu", col); S.append(n)
        zd(s, "skirt", [(z, R*.98), (z+90, R*1.06), (z+190, R*.93)], 10, x, y, "Topun eteği"); zd(s, "scoop", [(z+190, R*.93), (z+430, R*.8), (z+600, R*.36)], 10, x, y)
    h = c.part("sauce", "çikolata sosu", CHOC); S.append("sauce"); zd(h, "sauce", [(2520,425),(2600,390),(2745,170)], 10, 0, 1080, "Tepeden akan sos")
    for j in range(5):
        a = 2*math.pi*j/5+math.pi/2; x, y = 400*math.cos(a), 1080+400*math.sin(a); L = (240, 130, 190, 150, 220)[j]; strut(h, "sauce_drip", (x*1.13, 1080+(y-1080)*1.13, 2540-L), (x, y, 2560), 110, note="Sos damlası" if j == 0 else "")
    k = c.part("cherry", "tepe kirazı", CHERRY); S.append("cherry"); ball(k, "cherry", 150, 2700, 0, 1080, 8, "Kiraz")
    f = c.part("wafer", "gofret çubuklar", WAFFLE2); S.append("wafer"); strut(f, "wafer", (430, 1000, 2000), (700, 900, 2850), 130, 130, note="Rulo gofret"); strut(f, "wafer", (330, 760, 2100), (480, 480, 2820), 120, 120)
    c.move("scoops", S, "swing", (0, 1100, 1600), (0, 1, 0), 3, 1.3)
    m = c.part("chrome", "tampon ve ızgara", CREAM); m.box("bumper", -760, 760, -2210, -2080, 450, 590, note="Ön tampon"); m.box("rear_bumper", -780, 780, 2070, 2190, 450, 590, note="Arka tampon"); m.py("badge", ngon(150, 8, 0, 770), -2140, -2050, note="Burundaki yuvarlak arma")
    l = c.part("lamps", "farlar", LAMP); yd(l, "headlamp", [(-2130,140),(-1950,170)], 8, 530, 760, "Yuvarlak far", True)
    t = c.part("tails", "stoplar", TAIL); yd(t, "tail", [(1960,120),(2110,120),(2140,80)], 8, 600, 760, "Yuvarlak stop", True)
    c.wheels(r=440, w=270, rim_r=290, spokes=6, rim_color=BLUSH); return c

def bear(c, n, col, dark, x, y, z, s, d, wave=False):
    """Jelibon ayı: iri baş, yuvarlak kulaklar, açık kollar. d = +1 arkaya, -1 öne bakar."""
    p = c.part(n, "jelibon ayı", col); q = lambda v: v*s
    zd(p, "torso", [(z, q(300)), (z+q(180), q(360)), (z+q(420), q(330)), (z+q(560), q(230))], 8, x, y, "Ayının gövdesi")
    zd(p, "head", [(z+q(520), q(230)), (z+q(680), q(325)), (z+q(860), q(310)), (z+q(1000), q(190))], 8, x, y+d*q(20), "Ayının başı")
    for i in (-1, 1):
        p.py("ear", ngon(q(115), 6, x+i*q(235), z+q(985)), y-q(70), y+q(70), note="Kulak" if i < 0 else "")
        a, b = sorted((y+d*q(200), y+d*q(560))); p.py("leg", ngon(q(140), 6, x+i*q(230), z+q(140)), a, b, note="Öne uzanan bacak" if i < 0 else "")
        if not (wave and i > 0): p.loft("arm", f"xy({z+q(230):g})", box2(x+i*q(400)-q(80), x+i*q(400)+q(80), y+d*q(210)-q(90), y+d*q(210)+q(90)), f"xy({z+q(500):g})", box2(x+i*q(270)-q(80), x+i*q(270)+q(80), y-q(90), y+q(90)), note="Kol" if i < 0 else "")
    a, b = sorted((y+d*q(280), y+d*q(400))); f = c.part(n+"_snout", "ayının burnu", CREAM); f.py("snout", ngon(q(130), 8, x, z+q(690)), a, b, note="Burun")
    e = c.part(n+"_eyes", "ayının gözleri", dark)
    for i in (-1, 1): a, b = sorted((y+d*q(250), y+d*q(345))); e.box("eye", x+i*q(125)-q(38), x+i*q(125)+q(38), a, b, z+q(800), z+q(900), note="Göz" if i < 0 else "")
    a, b = sorted((y+d*q(380), y+d*q(430))); e.box("nose", x-q(48), x+q(48), a, b, z+q(710), z+q(770), note="Burun ucu")
    if wave:
        w = c.part(n+"_arm", "sallanan kol", col); w.loft("arm", f"xy({z+q(430):g})", box2(x+q(230), x+q(400), y-q(90), y+q(90)), f"xy({z+q(860):g})", box2(x+q(480), x+q(650), y-q(80), y+q(80)), note="Selam veren kol")
        c.move("wave", [n+"_arm"], "swing", (x+q(280), y, z+q(450)), (0, 1, 0), 16, 1.5)

def gummy():
    c = Car("gummy", "Jelibon buggy"); p = c.part("paint", "boyalı gövde", LEMON)
    c.body(p, [(-1650,470),(-1960,560),(-2080,720),(-1980,860),(-1500,970),(-700,960),(1000,960),(1700,990),(1980,900),(2040,700),(1930,540),(1700,470)],
        [(-330,-2100),(330,-2100),(560,-1900),(650,-1300),(620,-600),(720,100),(730,1000),(640,1750),(420,2060),(-420,2060),(-640,1750),(-730,1000),(-720,100),(-620,-600),(-650,-1300),(-560,-1900)],
        [(-560,440),(560,440),(740,600),(740,860),(560,1010),(-560,1010),(-740,860),(-740,600)], "Fasulye şekeri gibi yuvarlak tekne")
    cut_z(p, "cockpit", box2(-500,500,-620,560), 1050, 480, "Açık kokpit")
    f = c.part("fenders", "jöle çamurluklar", "#FF9A3D")
    for y in (-1300, 1300):
        f.px("fender", [(y-600,720),(y-430,940),(y-160,1030),(y+160,1030),(y+430,940),(y+600,720),(y+520,680),(y+360,860),(y+130,940),(y-130,940),(y-360,860),(y-520,680)], 640, 1020, True, "Yumuşak çamurluk" if y < 0 else "")
        f.box("fender_stem", 500, 720, y-60, y+60, 860, 960, True)
    a = c.part("axles", "salıncaklar", TRIM)
    for y in (-1300, 1300): a.box("axle", 380, 780, y-60, y+60, 400, 500, True, "Dingil" if y < 0 else "")
    a.py("steer", ngon(175, 8, 0, 1110), -520, -485, note="Direksiyon"); a.box("column", -40, 40, -650, -500, 1000, 1110)
    s = c.part("cane_red", "şeker bastonu barlar", CHERRY); w = c.part("cane_white", "barların beyazı", CREAM)
    H = [(640,900),(640,1130),(640,1360),(610,1580),(480,1740),(280,1810),(0,1810)]; H = H+[(-x, z) for x, z in H[-2::-1]]
    for i, (u, v) in enumerate(zip(H, H[1:])):
        dx, dz = v[0]-u[0], v[1]-u[1]; L = math.hypot(dx, dz); nx, nz = -dz/L*55, dx/L*55
        (w if i % 2 else s).py("bar", [(u[0]-nx,u[1]-nz),(v[0]-nx,v[1]-nz),(v[0]+nx,v[1]+nz),(u[0]+nx,u[1]+nz)], 640, 750, note="Koltuk arkasında çizgili çember" if i < 2 else "")
    for i in range(5): (w if i % 2 else s).box("bumper", -600+i*240, -360+i*240, -2220, -2110, 540, 650, note="Çizgili ön tampon" if i < 2 else "")
    w.box("bumper_leg", 260, 340, -2130, -1950, 560, 640, True)
    bear(c, "driver", LIME, TRIM, 0, -60, 700, .8, -1); bear(c, "rider", CHERRY, DARKCHOC, 0, 1330, 960, 1.08, 1, True)
    j = c.part("beans_a", "fasulye şekerleri", SKYB); k = c.part("beans_b", "fasulye şekerleri", HOT)
    for q, (x, y, z, r) in ((j, (-430,1080,930,150)), (k, (450,1000,930,160)), (k, (-470,1560,900,140)), (j, (480,1620,890,140))): ball(q, "bean", r, z, x, y, 6, "Dökülmüş şeker")
    l = c.part("lamps", "farlar", LAMP); yd(l, "headlamp", [(-1990,110),(-1790,150)], 8, 360, 930, "Pörtlek far", True)
    t = c.part("tails", "stoplar", TAIL); yd(t, "tail", [(1830,125),(2020,125),(2060,80)], 8, 480, 690, "Yuvarlak stop", True)
    c.wheels(r=460, w=330, rim_r=290, spokes=5, rim_color=HOT); return c

def choctruck():
    c = Car("choctruck", "Çikolata kamyon"); p = c.part("paint", "boyalı kabin", "#B56A42")
    c.body(p, [(-2010,480),(-2110,600),(-2110,1010),(-2000,1110),(-1300,1160),(-420,1160),(-420,860),(2050,860),(2080,520),(2000,480)],
        [(-600,-2130),(600,-2130),(760,-1950),(810,-1300),(810,2090),(-810,2090),(-810,-1300),(-760,-1950)],
        [(-770,460),(770,460),(820,580),(820,1080),(740,1180),(-740,1180),(-820,1080),(-820,580)], "Burunlu kamyon ve şasi")
    c.flares(p, r0=620, r1=570, x0=600, x1=980, zc=450, floor=430, well=520)
    c.cabin(p, (760,-1420,-440), 1140, (660,-1120,-440), 1750, "Yüksek kabin")
    c.glass(GLASS, [(-660,1230),(660,1230),(590,1680),(-590,1680)], [[(-1240,1230),(-560,1230),(-560,1680),(-1050,1680)]])
    b = c.part("bar", "çikolata tablet kasa", DARKCHOC); b.box("bar", -790, 790, -380, 2040, 860, 2280, note="Dev çikolata tablet")
    for i in range(3):
        for j in range(3): x, z = -770+i*520, 885+j*465; b.loft("tile", "xz(-2030)", box2(x,x+500,z,z+445), "xz(-2130)", box2(x+70,x+430,z+70,z+375), note="Arka kareler" if i+j == 0 else "")
    for i in range(2):
        for j in range(3): y, z = 850+i*590, 885+j*465; b.loft("side_tile", "yz(780)", box2(y,y+570,z,z+445), "yz(870)", box2(y+70,y+500,z+70,z+375), True, "Yan kareler" if i+j == 0 else "")
    for i in range(3): x = -770+i*520; b.loft("top_tile", "xy(2270)", box2(x,x+500,1440,2010), "xy(2350)", box2(x+70,x+430,1510,1940), note="Üst kareler" if i == 0 else "")
    cut_y(b, "bite", [(1000,2500),(180,2500),(230,2230),(400,2120),(430,1950),(610,1880),(660,1720),(850,1660),(1000,1660)], 1480, 900, "Köşesinden ısırılmış")
    k = c.part("caramel", "karamel dolgu", GOLD); k.py("caramel", [(780,2200),(290,2200),(320,2150),(450,2050),(480,1880),(660,1810),(700,1720),(780,1700)], 1380, 1540, note="Isırıktan görünen karamel"); k.box("caramel_core", -500, 500, 0, 1400, 1000, 1900)
    f = c.part("foil", "altın folyo", GOLD)
    f.px("foil", [(-400,850),(860,850),(1010,1010),(850,1170),(1030,1340),(860,1500),(1040,1680),(860,1840),(1020,2010),(870,2170),(960,2320),(-400,2320)], -835, 835, note="Yırtık kenarlı folyo")
    g = c.part("label", "pembe kâğıt kılıf", HOT); g.box("label", -870, 870, -330, 620, 880, 2355, note="Pembe ambalaj kılıfı")
    h = c.part("heart", "kılıf amblemi", CREAM); h.px("heart", [(145,1300),(400,1580),(400,1760),(300,1860),(200,1830),(145,1740),(90,1830),(-10,1860),(-110,1760),(-110,1580)], -900, 900, note="Kalp amblem")
    v = c.part("flap", "kalkık folyo", "#FFD977"); v.px("flap", [(840,2310),(1080,2440),(1330,2700),(1290,2740),(1040,2520),(820,2370)], -800, -60, note="Rüzgârda kalkan folyo"); c.move("foil_flap", ["flap"], "swing", (0, 850, 2320), (1, 0, 0), 9, 2.2)
    m = c.part("cream", "krema tampon ve süsler", CREAM); m.box("bumper", -800, 800, -2230, -2100, 480, 640, note="Ön tampon"); m.box("rear_bumper", -800, 800, 2070, 2180, 560, 700, note="Arka tampon")
    for x in (-330, -110, 110, 330): m.box("grille", x-45, x+45, -2150, -2080, 720, 1000, note="Izgara çubukları" if x < -300 else "")
    m.loft("roof", "xy(1735)", rect(700,-1170,-440), "xy(1830)", rect(570,-1030,-480), note="Kabin üstü krema")
    n = c.part("cherry", "kabin kirazı", CHERRY); ball(n, "cherry", 170, 1810, 0, -760, 8, "Kiraz")
    l = c.part("lamps", "farlar", LAMP); yd(l, "headlamp", [(-2160,130),(-1980,150)], 8, 590, 880, "Yuvarlak far", True)
    t = c.part("tails", "stoplar", TAIL); t.box("tail", 560, 790, 2060, 2200, 730, 850, True, "Stop")
    c.wheels(r=455, w=300, rim_r=300, style="dish", rim_color=GOLD); return c

def macaron():
    c = Car("macaron", "Makaron spor"); p = c.part("paint", "boyalı kabuklar", LILAC)
    PL = lambda a, b: [(-620+a,-2130+b),(620-a,-2130+b),(860-a,-1800+b*.6),(880-a,-500),(880-a,1300),(820-a,1900-b*.6),(600-a,2130-b),(-600+a,2130-b),(-820+a,1900-b*.6),(-880+a,1300),(-880+a,-500),(-860+a,-1800+b*.6)]
    p.px("lower", [(-2000,300),(-2130,420),(-2130,560),(2130,560),(2130,440),(1980,300)], -900, 900, note="Alt kabuk"); p.inside("plan_shape", "xy", PL(0, 0), "Yuvarlak köşeler")
    p.px("upper", [(-2110,650),(-1980,740),(-900,870),(1200,930),(1980,900),(2110,780),(2110,650)], -780, 780, note="Üst kabuk")
    p.loft("upper_edge", "xy(650)", rect(850,-1500,1880), "xy(800)", rect(780,-1300,1830), note="Üst kabuğun omzu")
    c.flares(p, r0=560, r1=510, x0=600, x1=985, zc=420, floor=320, well=480)
    c.cabin(p, (690,-900,1150), 850, (500,-180,480), 1210, "Damla kabin")
    c.glass(GLASS, [(-560,920),(560,920),(440,1165),(-440,1165)], [[(-640,925),(140,925),(140,1165),(-160,1165)],[(220,925),(820,925),(480,1165),(220,1165)]])
    k = c.part("cream", "makaron kreması", CREAM)
    E = []
    for i in range(15): E.append((830+(55 if i % 2 else 0), -1750+i*250))
    R = [(x, y) for x, y in E]; T = [(620,2080),(480,2165),(330,2100),(160,2170),(0,2105)]; U = [(560,-2090),(280,-2160),(0,-2110)]
    k.pz("cream", U[::-1]+R+T+[(-x, y) for x, y in T[-2::-1]]+[(-x, y) for x, y in R[::-1]]+[(-x, y) for x, y in U[:-1]], 545, 665, note="Kabukların arasından taşan krema")
    w = c.part("wing", "gofret kanat", WAFFLE)
    w.box("wing", -880, 880, 1690, 2090, 1190, 1260, note="Gofret kanat"); w.box("wing_leg", 520, 600, 1760, 1980, 850, 1200, True, "Kanat ayağı"); w.box("wing_tip", 850, 920, 1660, 2120, 1130, 1350, True, "Kanat ucu")
    def mac(n, m, col, x, y, z, r, h):
        a = c.part(n, "makaron kabukları", col); q = c.part(m, "makaron kreması", CREAM); s = h/10
        zd(a, "shell", [(z, r*.86), (z+1.4*s, r), (z+4*s, r)], 10, x, y, "Alt kabuk"); zd(q, "filling", [(z+4*s, r*.9), (z+5*s, r*.98), (z+6*s, r*.9)], 10, x, y, "Krema"); zd(a, "shell", [(z+6*s, r), (z+8.2*s, r*.96), (z+10*s, r*.62)], 10, x, y, "Üst kabuk")
    mac("mac_a", "fill_a", PINK, 0, 1880, 1255, 430, 330); mac("mac_b", "fill_b", MINT, 25, 1870, 1580, 330, 270)
    s = c.part("berry", "ahududu", CHERRY); ball(s, "berry", 110, 1835, 20, 1870, 6, "Tepedeki ahududu")
    c.move("tower", ["mac_a", "fill_a", "mac_b", "fill_b", "berry"], "swing", (0, 1880, 1255), (0, 1, 0), 4, 1.7)
    m = c.part("trim", "difüzör ve ızgara", TRIM); m.box("diffuser", -560, 560, 2040, 2150, 320, 440, note="Difüzör"); m.py("mouth", [(-460,380),(460,380),(360,520),(-360,520)], -2150, -2040, note="Alçak ağız")
    q = c.part("pipes", "gofret egzozlar", WAFFLE2); yd(q, "pipe", [(2000,85),(2220,85)], 8, 200, 390, "Rulo gofret egzoz", True)
    l = c.part("lamps", "farlar", LAMP); l.loft("headlamp", "xz(1700)", [(470,770),(740,770),(740,850),(470,850)], "xz(2090)", [(470,665),(720,665),(720,745),(470,745)], True, "Yatık far")
    t = c.part("tails", "stoplar", TAIL); yd(t, "tail", [(1980,105),(2130,105),(2165,70)], 8, 590, 790, "Yuvarlak stop", True); yd(t, "tail", [(1980,85),(2130,85),(2160,55)], 8, 370, 790, "", True)
    c.wheels(r=420, w=280, rim_r=300, style="dish", rim_color=PINK); return c

ALL = [donutcup, conevan, gummy, choctruck, macaron]
