"""Oyuncak Odası araçları. mm; ön -Y, üst +Z. Hepsi özgün oyuncak tasarımı: gerçek marka ya da başka oyun aracı örnek alınmadı.
Kamera arkadan baktığı için her aracın kendine özgü yanı arkasındadır: kurma anahtarı, harfli bloklar, geniş kanat, sepetteki köpek, yıldız alev."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
GLASS, TRIM, LAMP, TAIL, METAL = "#27405C", "#3A3F4A", "#FFF3C4", "#FF3B30", "#C9D3DE"
RED, BLUE, WOOD, CREAM, GREEN = "#FF4F6D", "#3D8BFF", "#F2C48D", "#FFF1D6", "#57C84D"
SUN, OAK, VIOLET, WHITE, FIRE, ORANGE = "#FFC933", "#C98A4B", "#8560E8", "#FFFFFF", "#EE3B2E", "#FF8A2B"

def yl(p, n, a, ya, b, yb, mir=False, note=""):
    """Y boyunca iki kesit arası kütle; ya > yb (arkadan öne)."""
    p.loft(n, f"xz({-ya:g})", a, f"xz({-yb:g})", b, mir, note)
def cone(p, n, r0, z0, r1, z1, k=8, x=0, y=0, note="", mir=False, ph=.5):
    p.loft(n, f"xy({z0:g})", ngon(r0, k, x, y, ph), f"xy({z1:g})", ngon(r1, k, x, y, ph), mir, note)
def ball(p, n, r, x, y, z, k=8, note="", mir=False):
    """Üç kuşaklı top; z merkezdir."""
    q = ((-.92, .42), (-.35, .94), (.35, .94), (.92, .42))
    for i, ((a, s), (b, t)) in enumerate(zip(q, q[1:])): cone(p, n, r*s, z+r*a, r*t, z+r*b, k, x, y, note if i == 0 else "", mir)
def strut(p, n, a, b, w, d=None, mir=False, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), mir, note)
def pocket_z(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note)
    p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def halves(p, n, r0, r1, k, cx, cz, y0, y1, note=""):
    f = lambda R, i: (cx+R*math.cos(2*math.pi*i/k), cz+R*math.sin(2*math.pi*i/k))
    for h in (0, k//2): p.py(n, [f(r1, i) for i in range(h, h+k//2+1)] + [f(r0, i) for i in range(h+k//2, h-1, -1)], y0, y1, note=note if h == 0 else "")
def star(cx, cz, r, k=5, q=.48, ph=math.pi/2): return [(cx+(r if j % 2 == 0 else r*q)*math.cos(math.pi*j/k+ph), cz+(r if j % 2 == 0 else r*q)*math.sin(math.pi*j/k+ph)) for j in range(2*k)]
GL = {"A": [(-.5,-.5),(-.17,.5),(.17,.5),(.5,-.5),(.22,-.5),(.13,-.2),(-.13,-.2),(-.22,-.5)],
      "T": [(-.12,-.5),(-.12,.24),(-.46,.24),(-.46,.5),(.46,.5),(.46,.24),(.12,.24),(.12,-.5)],
      "H": [(-.46,-.5),(-.46,.5),(-.2,.5),(-.2,.13),(.2,.13),(.2,.5),(.46,.5),(.46,-.5),(.2,-.5),(.2,-.13),(-.2,-.13),(-.2,-.5)],
      "O": [(.28,-.5),(.5,-.24),(.5,.24),(.28,.5),(-.28,.5),(-.5,.24),(-.5,-.24),(-.28,-.5)]}
def glyph(ch, cx, cz, s): return [(cx+s*a, cz+s*b) for a, b in GL[ch]]

def windup():
    c = Car("windup", "Kurmalı araba"); p = c.part("paint", "boyalı gövde", BLUE)
    c.body(p, [(-1900,450),(-2060,600),(-2040,800),(-1850,980),(-900,1100),(1050,1100),(1750,1010),(2020,820),(2060,600),(1900,450)],
        [(-420,-2070),(420,-2070),(680,-1820),(790,-900),(790,900),(690,1820),(440,2070),(-440,2070),(-690,1820),(-790,900),(-790,-900),(-680,-1820)],
        [(-700,430),(700,430),(800,580),(800,880),(620,1110),(-620,1110),(-800,880),(-800,580)], "Tombul teneke gövde")
    c.cabin(p, (690,-760,1080), 1080, (560,-430,760), 1560, "Baloncuk kabin")
    p.loft("roof", "xy(1560)", rect(560,-430,760), "xy(1740)", rect(360,-200,520), note="Kubbeli tavan")
    c.flares(p, r0=650, r1=545, x0=480, x1=1000, zc=450, floor=430, well=515)
    c.glass(GLASS, [(-590,1160),(590,1160),(500,1510),(-500,1510)], [[(-430,1160),(760,1160),(850,1260),(700,1500),(-280,1500),(-480,1260)]])
    s = c.part("cream", "krem şerit ve tampon", CREAM)
    s.loft("roof_stripe", "xy(1690)", rect(170,-300,620), "xy(1775)", rect(150,-190,510), note="Tavan şeridi")
    yl(s, "hood_stripe", [(-190,960),(190,960),(190,1125),(-190,1125)], -790, [(-140,820),(140,820),(140,1000),(-140,1000)], -1880, note="Kaput şeridi")
    s.pz("front_bumper", [(-560,-2190),(560,-2190),(850,-2000),(820,-1920),(540,-2080),(-540,-2080),(-820,-1920),(-850,-2000)], 470, 600, note="Kıvrık tampon")
    s.pz("rear_bumper", [(-560,2190),(560,2190),(850,2000),(820,1920),(540,2080),(-540,2080),(-820,1920),(-850,2000)], 470, 600)
    s.box("seam", -812, 812, -700, 700, 520, 590, note="Teneke dikiş kuşağı"); s.px("door_disc", ngon(230, 10, 330, 800), 780, 822, True, "Kapı rozeti")
    r = c.part("star", "kırmızı yıldız ve burun", RED)
    r.px("door_star", star(330, 800, 185), 800, 850, True, "Kapı yıldızı")
    r.py("mouth", [(-330,700),(-220,580),(220,580),(330,700),(260,740),(170,660),(-170,660),(-260,740)], -2110, -1950, note="Gülen ızgara")
    r.py("socket", ngon(250, 10, 0, 1180), 1500, 2090, note="Anahtar yuvası")
    k = c.part("key", "kurma anahtarı", SUN); Z = 1180
    k.py("shaft", ngon(95, 6, 0, Z), 2060, 2330, note="Anahtar mili")
    k.py("web", [(-330,Z-95),(330,Z-95),(330,Z+95),(-330,Z+95)], 2300, 2400, note="Kelebek anahtarın ortası")
    for q in (-1, 1): halves(k, "wing", 180, 390, 10, q*560, Z, 2290, 2410, "Kelebek kanadı" if q < 0 else "")
    k.py("boss", ngon(190, 8, 0, Z), 2270, 2450, note="Göbek")
    c.move("key", ["key"], "spin", (0, 2350, Z), (0, 1, 0), 150)
    a = c.part("lamps", "farlar", LAMP); a.py("headlamp", ngon(165, 10, 470, 820), -2080, -1800, True, "İri yuvarlak far")
    t = c.part("tails", "stoplar", TAIL); t.py("tail", ngon(135, 8, 560, 710), 1840, 2085, True, "Yuvarlak stop")
    m = c.part("metal", "far çemberi ve anten", METAL); m.py("ring", ngon(205, 10, 470, 820), -2040, -1790, True, "Far çemberi"); m.py("tail_ring", ngon(175, 8, 560, 710), 1820, 2065, True, "Stop çemberi")
    m.box("aerial", 455, 485, 560, 590, 1500, 2150, note="Anten"); b = c.part("bead", "anten topu", RED); ball(b, "bead", 85, 470, 575, 2190, 6, "Anten topu")
    c.wheels(r=450, w=290, rim_r=280, style="dish", rim_color=CREAM); return c

def blocktruck():
    c = Car("blocktruck", "Blok kamyon"); p = c.part("paint", "boyalı kabin", GREEN)
    p.box("nose", -720, 720, -2060, -1180, 560, 1130, note="Küp burun")
    p.box("cab", -800, 800, -1240, -250, 520, 1180, note="Küp kabin altı"); c.cabin(p, (780,-1180,-270), 1170, (740,-1060,-290), 1800, "Dik kabin")
    p.box("roof", -830, 830, -1150, -230, 1790, 1930, note="Blok tavan")
    p.box("fender", 700, 1010, -1880, -720, 860, 1010, True, "Köşeli çamurluk"); p.pocket_x("wheel_well", octa(-1300, 460, 530), 1150, 470, "Teker boşluğu")
    c.glass(GLASS, [(-640,1270),(640,1270),(620,1720),(-620,1720)], [[(-1010,1270),(-430,1270),(-430,1720),(-960,1720)]])
    w = c.part("wood", "ahşap kasa", WOOD)
    w.box("deck", -900, 900, -200, 2080, 940, 1060, note="Kasa tabanı"); w.box("side", 830, 900, -200, 2080, 1040, 1290, True, "Alçak yan tahta")
    for y in (-200, 2010): w.box("board", -850, 850, y, y+70, 1040, 1290 if y < 0 else 1150, note="Ön ve arka tahta" if y < 0 else "")
    t = c.part("trim", "şasi", TRIM); t.box("chassis", -420, 420, -1900, 2060, 440, 950, note="Şasi"); t.box("bumper", -860, 860, -2170, -2040, 460, 660, note="Ön tampon")
    t.box("rear_bar", -860, 860, 2060, 2170, 500, 680, note="Arka tampon"); t.box("flap", 660, 1010, 1800, 1840, 280, 940, True, "Paçalık")
    t.box("grille", -360, 360, -2090, -2020, 720, 1040, note="Izgara")
    B = {}
    def blk(n, title, col, x0, y0, z0, s, ch):
        q = c.part(n, title, col); q.box("block", x0, x0+s, y0, y0+s, z0, z0+s, note=title.capitalize()); B[n] = (x0+s/2, y0+s/2, z0+s/2, s, ch)
    blk("block_red", "kırmızı blok", RED, -790, 1230, 1062, 760, "A"); blk("block_blue", "mavi blok", BLUE, 30, 1230, 1062, 760, "T")
    blk("block_sun", "sarı blok", SUN, -790, 410, 1062, 760, "O"); blk("block_violet", "mor blok", VIOLET, 30, 410, 1062, 760, "H")
    f = c.part("panels", "blokların krem yüzleri", CREAM); g = c.part("letters", "harfler", TRIM)
    for n, (x, y, z, s, ch) in B.items():
        h = s*.38
        if y > 1500: f.py("panel", box2(x-h, x+h, z-h, z+h), y+s/2-20, y+s/2+18, note="Arka yüz" if x < 0 else ""); g.py("letter", glyph(ch, x, z, s*.55), y+s/2, y+s/2+42, note="Arkaya bakan harf" if x < 0 else "")
        q = 1 if x > 0 else -1; a, b = sorted((q*(abs(x)+s/2-20), q*(abs(x)+s/2+18))); f.px("panel", box2(y-h, y+h, z-h, z+h), a, b)
        a, b = sorted((q*(abs(x)+s/2), q*(abs(x)+s/2+42))); g.px("letter", glyph(ch, y, z, s*.55), a, b)
    o = c.part("top_block", "tepedeki blok", ORANGE); X, Y, Z = 0, 1330, 1824; s = 700
    o.box("block", X-350, X+350, Y-350, Y+350, Z, Z+s, note="Sallanan tepe bloğu")
    u = c.part("top_panel", "tepe bloğunun yüzleri", CREAM); u.py("panel", box2(-265,265,Z+85,Z+615), Y+330, Y+368, note="Krem yüz"); u.px("panel", box2(Y-265,Y+265,Z+85,Z+615), 330, 368, True); u.py("panel", box2(-265,265,Z+85,Z+615), Y-368, Y-330)
    v = c.part("top_star", "tepe bloğunun yıldızı", RED); v.py("star", star(0, Z+335, 235), Y+350, Y+395, note="Yıldız"); v.px("star", star(Y, Z+335, 235), 350, 395, True)
    c.move("wobble", ["top_block", "top_panel", "top_star"], "swing", (0, Y, Z), (0, 1, 0), 4, 1.3)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 430, 680, -2110, -2030, 760, 1000, True, "Kare far"); l.box("roof_lamp", 250, 450, -1190, -1130, 1810, 1910, True, "Tavan lambası")
    r = c.part("tails", "stoplar", TAIL); r.box("tail", 560, 800, 2150, 2200, 530, 650, True, "Stop")
    y = c.part("sun", "sarı parçalar", SUN); y.box("hood_block", -330, 330, -1840, -1340, 1120, 1250, note="Kaputtaki yassı blok"); y.box("step", 790, 960, -700, -300, 440, 560, True, "Basamak")
    c.wheels(r=460, w=330, rim_r=300, style="dish", rim_color=SUN); return c

def woodracer():
    c = Car("woodracer", "Ahşap yarışçı"); p = c.part("paint", "ahşap gövde", WOOD)
    c.body(p, [(-1900,480),(-2030,620),(-1980,780),(-700,960),(900,960),(1980,820),(2030,680),(1900,480)],
        [(-250,-2040),(250,-2040),(420,-1700),(560,-500),(560,900),(400,1700),(270,2040),(-270,2040),(-400,1700),(-560,900),(-560,-500),(-420,-1700)],
        [(-420,470),(420,470),(570,620),(570,820),(420,970),(-420,970),(-570,820),(-570,620)], "Puro biçimli ahşap gövde")
    p.loft("headrest", "xy(930)", box2(-260,260,560,1500), "xy(1370)", box2(-190,190,600,900), note="Sürücü arkası kambur")
    pocket_z(p, "cockpit", box2(-330,330,-440,500), 970, 330, "Kokpit oyuğu")
    d = c.part("oak", "koyu ahşap parçalar", OAK)
    for y in (-1300, 1300): d.px("axle", ngon(85, 6, y, 460), -760, 760, note="Ahşap mil" if y < 0 else "")
    d.box("wing_post", 260, 360, 1640, 1840, 740, 1480, True, "Kanat ayağı"); d.box("belly", -330, 330, -1500, 1600, 400, 500, note="Alt tahta")
    yl(d, "tail_plug", ngon(210, 8, 0, 690), 2130, ngon(260, 8, 0, 690), 1960, note="Kuyruk takozu")
    r = c.part("red", "kırmızı parçalar", RED)
    r.pz("wing", [(-960,1560),(960,1560),(1020,1640),(1020,1900),(900,1990),(-900,1990),(-1020,1900),(-1020,1640)], 1460, 1570, note="Geniş ahşap kanat")
    yl(r, "nose_back", ngon(250, 8, 0, 680), -1940, ngon(290, 8, 0, 680), -2060, note="Kırmızı burun topu"); yl(r, "nose_front", ngon(290, 8, 0, 680), -2060, ngon(140, 8, 0, 680), -2230)
    r.box("band", -585, 585, -1010, -860, 560, 860, note="Gövde kuşağı"); r.box("band", -580, 580, 960, 1110, 560, 860)
    b = c.part("blue", "kanat uçları", BLUE); b.px("plate", [(1480,1300),(2060,1300),(2060,1700),(1900,1800),(1560,1800),(1480,1700)], 1010, 1080, True, "Kanat ucu levhası")
    n = c.part("cream", "numara rozetleri", CREAM); n.py("tail_disc", ngon(165, 10, 0, 690), 2110, 2160, note="Kuyruk rozeti"); n.px("side_disc", ngon(210, 10, 330, 720), 545, 600, True, "Yan rozet")
    n.box("wing_stripe", -300, 300, 1545, 2005, 1445, 1590, note="Kanat şeridi")
    u = c.part("star", "yıldızlar", SUN); u.py("star", star(0, 690, 135), 2140, 2190, note="Kuyruk yıldızı"); u.px("side_star", star(330, 720, 170), 580, 630, True, "Yan yıldız"); u.py("wing_star", star(0, 1690, 200), 1700, 1770, note="Kanat üstü yıldız")
    g = c.part("green", "yeşil topuzlar", GREEN); ball(g, "knob", 120, 640, 1770, 1660, 8, "Kanat topuzu", True)
    doll = c.part("doll", "tahta sürücü", BLUE); cone(doll, "doll", 270, 680, 180, 1230, 8, 0, 60, "Tahta bebek gövdesi")
    k = c.part("face", "sürücü başı", "#FFDCB0"); ball(k, "head", 245, 0, 50, 1400, 8, "Yuvarlak baş")
    h = c.part("helmet", "sürücü kaskı", RED); cone(h, "helmet", 262, 1440, 235, 1580, 8, 0, 60, "Kask"); cone(h, "helmet_top", 235, 1580, 110, 1690, 8, 0, 60); h.box("scarf", -220, 220, -140, 270, 1175, 1245, note="Atkı"); h.box("scarf_tail", 60, 180, 230, 620, 1150, 1235, note="Uçuşan atkı ucu")
    e = c.part("eyes", "gözler ve direksiyon", TRIM); e.box("eye", 60, 120, -210, -150, 1370, 1440, True, "Göz")
    c.move("driver", ["doll", "face", "helmet", "eyes"], "swing", (0, 60, 700), (0, 1, 0), 6, 1.5)
    s = c.part("cord", "çekme ipi ve cam", GLASS); s.px("screen", [(-560,930),(-500,930),(-400,1160),(-450,1160)], -330, 330, note="Alçak ön cam")
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(105, 8, 330, 760), -1840, -1560, True, "Küçük far")
    t = c.part("tails", "stoplar", TAIL); t.py("tail", ngon(100, 8, 760, 1400), 1890, 1960, True, "Kanat altı stop"); t.box("tail_arm", 720, 800, 1800, 1900, 1380, 1480, True, "Stop bağlantısı")
    c.wheels(r=460, w=260, rim_r=330, style="dish", rim_color=RED); c.tire.color = "#E0A868"; return c

def firetruck():
    c = Car("firetruck", "Plastik itfaiye"); p = c.part("paint", "boyalı gövde", FIRE)
    c.body(p, [(-1960,480),(-2060,600),(-2060,1080),(-1960,1220),(-560,1260),(1990,1260),(2060,1190),(2060,560),(1960,480)],
        [(-640,-2070),(640,-2070),(860,-1850),(860,1900),(740,2070),(-740,2070),(-860,1900),(-860,-1850)],
        [(-800,460),(800,460),(870,560),(870,1150),(780,1270),(-780,1270),(-870,1150),(-870,560)], "Şişme gibi tombul plastik gövde")
    c.cabin(p, (800,-1900,-640), 1240, (700,-1680,-690), 1800, "Öne yaslı geniş kabin"); p.loft("roof", "xy(1800)", rect(700,-1680,-690), "xy(1900)", rect(580,-1540,-780), note="Yumuşak tavan")
    p.box("box_body", -790, 790, -480, 1950, 1250, 1500, note="Dolap üstü")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, 450, 530), 1150, 520, "Teker boşluğu" if i == 0 else "")
    c.glass(GLASS, [(-660,1320),(660,1320),(590,1740),(-590,1740)], [[(-1720,1320),(-840,1320),(-840,1740),(-1610,1740)]])
    w = c.part("white", "beyaz plastik", WHITE)
    w.box("belt", -885, 885, -640, 640, 920, 1060, note="Yan kuşak"); w.box("bumper", -900, 900, -2190, -2030, 460, 680, note="Ön tampon"); w.box("rear_bumper", -900, 900, 2030, 2190, 460, 660, note="Arka tampon")
    w.box("shutter", -470, 470, 2040, 2095, 780, 1400, note="Arka dolap kapağı"); w.box("shutter_side", 780, 835, -330, 600, 1200, 1430, True, "Yan dolap")
    y = c.part("yellow", "sarı parçalar", SUN)
    y.py("reel", ngon(255, 10, 0, 1090), 2080, 2170, note="Arkadaki hortum makarası")
    y.pz("turntable", ngon(420, 8, 0, -120), 1490, 1640, note="Döner tabla"); y.box("handle", 540, 620, 2050, 2120, 900, 1350, True, "Tutamak")
    k = c.part("trim", "koyu parçalar", TRIM); k.py("reel_hub", ngon(120, 8, 0, 1090), 2150, 2215, note="Makara göbeği"); k.box("grille", -400, 400, -2095, -2030, 760, 960, note="Izgara"); k.box("sill", 820, 960, -640, 640, 420, 540, True, "Basamak")
    # merdiven: önden arkaya yükselir, ucunda sepet
    l = c.part("ladder", "merdiven", "#FFE27A"); A, B = (-250, 1700), (1500, 2130); at = lambda t: (A[0]+(B[0]-A[0])*t, A[1]+(B[1]-A[1])*t)
    l.px("rail", [A, B, (B[0], B[1]+130), (A[0], A[1]+130)], 230, 310, True, "Merdiven yanı")
    for i in range(6): a, b = at((i+.5)/6); l.box("rung", -250, 250, a-40, a+40, b+25, b+105, note="Basamak" if i == 0 else "")
    l.box("pivot", -200, 200, -260, 20, 1620, 1800, note="Merdiven ayağı")
    b = c.part("basket", "sepet", BLUE); b.box("floor_pan", -430, 430, 1430, 2050, 2080, 2170, note="Sepet tabanı")
    b.box("wall", -430, 430, 1980, 2050, 2150, 2480, note="Arka duvar"); b.box("wall", -430, 430, 1430, 1500, 2150, 2480); b.box("wall", 360, 430, 1480, 2000, 2150, 2480, True)
    g = c.part("dog", "itfaiyeci köpek", "#FFF6E8"); cone(g, "chest", 210, 2160, 170, 2560, 8, 0, 1740, "Köpeğin gövdesi"); ball(g, "head", 270, 0, 1740, 2740, 8, "Köpeğin başı"); g.box("snout", -110, 110, 1400, 1560, 2610, 2750, note="Burun kısmı")
    h = c.part("dog_ears", "kulak, burun ve benek", TRIM); h.box("ear", 240, 330, 1660, 1860, 2520, 2860, True, "Sarkık kulak"); h.box("dog_nose", -50, 50, 1370, 1410, 2700, 2770, note="Burun"); h.py("spot", ngon(85, 6, 90, 2700), 1900, 2010, note="Ense beneği"); h.box("eye", 80, 135, 1470, 1510, 2790, 2850, True, "Göz")
    m = c.part("dog_helmet", "köpeğin bareti", FIRE); cone(m, "brim", 350, 2890, 330, 2940, 8, 0, 1760, "Baret kenarı"); cone(m, "crown", 260, 2930, 150, 3130, 8, 0, 1760, "Baret tepesi")
    c.move("ladder", ["ladder", "basket", "dog", "dog_ears", "dog_helmet"], "swing", (0, -120, 1640), (0, 0, 1), 5, .6)
    s = c.part("beacon", "tepe lambası", "#4FC3FF"); s.box("beacon", -520, -180, -1240, -1060, 1890, 2060, note="Mavi lamba"); s.box("beacon", 180, 520, -1240, -1060, 1890, 2060)
    a = c.part("lamps", "farlar", LAMP); a.py("headlamp", ngon(150, 8, 570, 860), -2110, -1950, True, "Yuvarlak far")
    t = c.part("tails", "stoplar", TAIL); t.color = "#FF9A2E"; t.py("tail", ngon(110, 8, 700, 800), 1960, 2110, True, "Yuvarlak stop"); t.py("tail_top", ngon(90, 8, 690, 1385), 1900, 1985, True, "Üst ikaz")
    c.wheels(r=450, w=310, rim_r=280, style="dish", rim_color=SUN); return c

def tinrocket():
    """Teneke uzay oyuncağı: tekerlekli, açık kokpitli, burnunda yumuşak top, arkasında yıldız alev."""
    c = Car("tinrocket", "Teneke roket araba"); p = c.part("paint", "boyalı gövde", VIOLET); Z = 830
    S = ((2000, 400), (1300, 600), (-300, 680), (-1300, 560), (-1900, 330))
    for i, ((a, r), (b, q)) in enumerate(zip(S, S[1:])): yl(p, "hull", ngon(r, 10, 0, Z), a, ngon(q, 10, 0, Z), b, note="Yuvarlak teneke gövde" if i == 0 else "")
    c.flares(p, r0=640, r1=540, x0=420, x1=1000, zc=450, floor=430, well=515)
    p.box("sill", 420, 860, -800, 800, 440, 640, True, "Yan basamak"); pocket_z(p, "cockpit", ngon(420, 8, 0, -120), 1560, 560, "Açık kokpit")
    m = c.part("metal", "teneke kuşaklar", METAL)
    for a, r, q in ((1380, 625, 640), (-960, 645, 630)): yl(m, "band", ngon(r, 10, 0, Z), a, ngon(q, 10, 0, Z), a-130, note="Perçinli kuşak" if a > 0 else "")
    yl(m, "bell_ring", ngon(480, 10, 0, Z), 2090, ngon(480, 10, 0, Z), 1960, note="Arka çember"); m.pz("collar", ngon(490, 8, 0, -120), 1370, 1500, note="Kokpit çemberi")
    n = c.part("nose", "burun topu ve yüzgeçler", RED)
    yl(n, "nose_back", ngon(340, 10, 0, Z), -1880, ngon(390, 10, 0, Z), -2020, note="Yumuşak burun topu"); yl(n, "nose_front", ngon(390, 10, 0, Z), -2020, ngon(200, 10, 0, Z), -2230)
    fin = [(900,1300),(1500,1320),(1900,1900),(2250,1950),(2250,1650),(1950,1050),(1000,1050)]
    n.px("fin_top", fin, -70, 70, note="Üst yüzgeç")
    n.pz("fin_side", [(520,900),(1000,1700),(1150,2250),(860,2250),(560,1950),(380,1900),(420,1000)], 960, 1080, True, "Yan yüzgeç")
    y = c.part("yellow", "sarı toplar ve yıldızlar", SUN); ball(y, "tip", 150, 0, 2130, 1990, 8, "Yüzgeç ucu topu"); ball(y, "tip_side", 150, 1000, 2180, 1040, 8, "", True)
    y.px("side_star", star(330, Z+20, 230), 610, 700, True, "Yan yıldız")
    b = c.part("bell", "arka çan", BLUE); yl(b, "bell", ngon(560, 10, 0, Z), 2260, ngon(400, 10, 0, Z), 2060, note="Geniş arka çan")
    f = c.part("flame", "yıldız alev", ORANGE); f.py("flame", star(0, Z, 500, 8, .66), 2250, 2330, note="Yıldız biçimli alev"); g = c.part("flame_core", "alevin içi", "#FFE27A"); g.py("flame_core", star(0, Z, 300, 8, .62), 2320, 2400, note="Sarı orta")
    c.move("flame", ["flame", "flame_core"], "pulse", (0, 2290, Z), (0, 1, 0), .14, 3)
    s = c.part("suit", "astronot ayıcık", WHITE); cone(s, "torso", 280, 1080, 230, 1540, 8, 0, -100, "Beyaz tulum"); ball(s, "helmet", 340, 0, -100, 1790, 8, "Yuvarlak başlık"); s.box("pack", -190, 190, 90, 250, 1250, 1600, note="Sırt çantası")
    e = c.part("bear", "ayıcık yüzü ve kulakları", OAK); ball(e, "ear", 120, 230, -80, 2100, 6, "Kulak", True); e.py("face", ngon(230, 8, 0, 1770), -480, -350, note="Yüz")
    v = c.part("visor", "gözler ve çanta düğmesi", TRIM); v.box("eye", 60, 120, -520, -470, 1790, 1850, True, "Göz"); v.box("bear_nose", -45, 45, -520, -470, 1690, 1740, note="Burun")
    x = c.part("lights", "sırt çantası ışıkları", GREEN); x.box("pack_light", 40, 140, 240, 285, 1430, 1530, True, "Yeşil ışık")
    c.move("bear", ["suit", "bear", "visor", "lights"], "swing", (0, -100, 1150), (0, 1, 0), 5, 1.1)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(150, 8, 620, 900), -1960, -1600, True, "Yuvarlak far"); l.px("porthole", ngon(150, 8, -480, 900), 590, 690, True, "Lomboz")
    t = c.part("tails", "stoplar", TAIL); t.py("tail", ngon(120, 8, 720, 620), 1780, 1940, True, "Yuvarlak stop"); k = c.part("trim", "tamponlar", TRIM)
    k.box("axle", 300, 760, -1370, -1230, 420, 540, True, "Dingil"); k.box("axle", 300, 760, 1230, 1370, 420, 540, True); k.box("rear_bar", -840, 840, 1760, 1880, 470, 570, note="Arka çubuk"); k.box("front_bar", -780, 780, -1830, -1700, 470, 570, note="Ön çubuk")
    k.box("lamp_arm", 420, 700, -1760, -1650, 540, 860, True, "Far ayağı")
    c.wheels(r=450, w=290, rim_r=290, spokes=6, rim_color=SUN); c.tire.color = "#F4F0E8"; return c

ALL = [windup, blocktruck, woodracer, firetruck, tinrocket]
if __name__ == "__main__":
    d = sys.argv[1]; cs = [f() for f in ALL]
    for c in cs: c.write(d)
    L = ["partdown 2", 'assembly "Oyuncak Odası araçları" {'] + [f'  use {c.key} = assembly("{c.key}.asm")' for c in cs] + [""]
    for i, c in enumerate(cs):
        x = (0, -2900, 2900, -5800, 5800)[i]
        if i: L.append(f"  joint {c.key}_place = fixed({cs[0].key}.paint.base, {c.key}.paint.base, same_way: true, offset_a: place(origin: [{x}, 0, 0], z: [0, 0, 1], x: [1, 0, 0]))")
    open(os.path.join(d, "main.asm.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L + ["}", ""]))
