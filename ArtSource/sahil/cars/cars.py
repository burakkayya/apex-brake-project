"""Sahil / Ada araçları. mm; ön -Y, üst +Z. Hepsi özgün: gerçek marka ya da başka oyun aracı örnek alınmadı."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
GLASS, TRIM, LAMP, TAIL, METAL = "#27405C", "#3A3F4A", "#FFF3C4", "#FF3B30", "#D5DBE0"
CORAL, SEA, SAND, SKY, SUN, WHITE = "#FF7F6B", "#1FB5C9", "#F6DFA6", "#8FE3FF", "#FFE05C", "#FFF8EC"
PINK, MINT, WOOD, STRAW, LEAF, SKIN, ORANGE = "#FF9EB5", "#7FDDBD", "#B9794A", "#E2B457", "#4DB35F", "#D99A6C", "#FF9A2E"

def strut(p, n, a, b, w, d=None, mir=False, note=""):
    """a (alt) ile b (üst) arasında eğik çubuk; kesit yatay w × d."""
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), mir, note)
def cone(p, n, r0, z0, r1, z1, k=8, x=0, y=0, note="", mir=False, ph=.5):
    p.loft(n, f"xy({z0:g})", ngon(r0, k, x, y, ph), f"xy({z1:g})", ngon(r1, k, x, y, ph), mir, note)
def pocket_z(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note)
    p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def board(x, y0, y1, w):
    """Sörf tahtası planı: sivri burun, dar kuyruk."""
    L = y1-y0; f = ((0, 0), (.62, .12), (.95, .32), (1, .55), (.8, .82), (.4, 1))
    return [(x+w*a, y0+L*b) for a, b in f] + [(x-w*a, y0+L*b) for a, b in f[:0:-1]]
def driver(c, x, y, z, shirt, hair, wheel=-470):
    """Direksiyondaki sürücü: gövde, uzanan kollar, iri baş."""
    s = c.part("shirt", "sürücü gömleği", shirt)
    s.loft("torso", f"xy({z})", box2(x-190, x+190, y-110, y+130), f"xy({z+500})", box2(x-225, x+225, y-90, y+130), note="Sürücünün gövdesi")
    for q in (-1, 1): strut(s, "arm", (x+q*150, y-300, z+230), (x+q*235, y+10, z+450), 110, 190, note="Kol" if q < 0 else "")
    k = c.part("skin", "sürücü teni", SKIN)
    k.box("neck", x-65, x+65, y-50, y+80, z+490, z+580, note="Boyun")
    cone(k, "jaw", 120, z+560, 175, z+660, 8, x, y, "Baş"); cone(k, "head", 175, z+660, 150, z+840, 8, x, y)
    for q in (-1, 1): k.box("hand", x+q*140-55, x+q*140+55, y-430, y-290, z+210, z+310, note="Eller" if q < 0 else "")
    h = c.part("hair", "sürücü saçı ve gözlüğü", hair)
    h.box("shades", x-150, x+150, y-185, y-120, z+690, z+755, note="Güneş gözlüğü")
    w = c.part("steer", "direksiyon ve konsol", TRIM)
    w.py("steer", ngon(185, 8, x, z+260), y-450, y-415, note="Direksiyon"); w.box("dash", x-330, x+330, y-640, y-440, z+120, z+260, note="Gösterge")
    return k, h

def beach():
    c = Car("beach", "Plaj arabası"); p = c.part("paint", "boyalı gövde", CORAL)
    c.body(p, [(-1750,450),(-2060,560),(-2100,700),(-1960,840),(-700,1010),(900,1010),(1950,1060),(2090,960),(2060,620),(1850,450)],
        [(-430,-2120),(430,-2120),(660,-1900),(730,-600),(730,900),(640,2110),(-640,2110),(-730,900),(-730,-600),(-660,-1900)],
        [(-620,430),(620,430),(740,600),(740,900),(600,1080),(-600,1080),(-740,900),(-740,600)], "Basık burunlu, kuyruğu kalkık tekne gövde")
    c.flares(p, r0=650, r1=540, x0=470, x1=1000, zc=460, floor=430, well=520)
    pocket_z(p, "cockpit", box2(-520,520,-640,640), 1080, 480, "Açık kokpit")
    s = c.part("seat", "koltuk ve şeritler", WHITE)
    for x in (-265, 265): s.px("seat", [(60,560),(60,740),(420,710),(520,1220),(650,1220),(600,560)], x-215, x+215, note="Beyaz koltuk" if x < 0 else "")
    s.loft("hood_stripe", "xz(780)", box2(-170,170,900,1012), "xz(1960)", box2(-120,120,740,852), note="Kaput şeridi")
    s.px("side_wave", [(-640,640),(-420,800),(-200,680),(20,830),(240,690),(460,830),(660,700),(660,600),(-640,560)], 700, 762, True, "Yanda dalga şeridi")
    g = c.part("screen", "alçak ön cam", GLASS); g.px("screen", [(-800,990),(-740,990),(-560,1340),(-600,1340)], -500, 500, note="Alçak ön cam")
    m = c.part("metal", "krom borular", METAL)
    m.px("screen_frame", [(-840,960),(-770,960),(-560,1385),(-620,1385)], 500, 560, True, "Cam çerçevesi")
    m.py("hoop", [(-640,960),(-560,1500),(-420,1620),(420,1620),(560,1500),(640,960),(550,960),(480,1470),(380,1540),(-380,1540),(-480,1470),(-550,960)], 690, 770, note="Koltuk arkasında çember")
    m.pz("front_tube", [(-560,-2210),(560,-2210),(800,-1990),(760,-1940),(540,-2140),(-540,-2140),(-760,-1940),(-800,-1990)], 520, 610, note="Ön boru tampon")
    m.box("rear_tube", -700, 700, 2110, 2190, 560, 650, note="Arka boru tampon"); m.box("tube_leg", 380, 470, 1950, 2130, 560, 650, True)
    for y in (-1340, 1260): m.box("axle", 380, 800, y, y+90, 420, 510, True, "Salıncak kolları" if y < 0 else "")
    driver(c, 265, 260, 700, SKY, TRIM)
    h = c.part("hat", "hasır şapka", STRAW); cone(h, "brim", 300, 1500, 270, 1540, 8, 265, 260, "Geniş kenar"); cone(h, "crown", 180, 1530, 130, 1680, 8, 265, 260, "Hasır tepe")
    d = c.part("duck", "ördek simit", SUN); X, Y, Z = 0, 1420, 1040
    ring = lambda r: [(X+r*a, Y+r*b) for a, b in ngon(1, 8)]
    for i in range(8):
        a, b = i, (i+1) % 8; R = lambda r: ngon(r, 8, X, Y)
        d.loft("float_low", f"xy({Z})", [R(300)[a], R(530)[a], R(530)[b], R(300)[b]], f"xy({Z+130})", [R(240)[a], R(640)[a], R(640)[b], R(240)[b]], note="Şişme simit" if i == 0 else "")
        d.loft("float_top", f"xy({Z+130})", [R(240)[a], R(640)[a], R(640)[b], R(240)[b]], f"xy({Z+290})", [R(330)[a], R(530)[a], R(530)[b], R(330)[b]])
    d.loft("neck", f"xy({Z+200})", ngon(210, 8, 0, 980), f"xy({Z+520})", ngon(170, 8, 0, 960), note="Ördeğin boynu")
    d.loft("head_low", f"xy({Z+480})", ngon(200, 8, 0, 930), f"xy({Z+660})", ngon(300, 8, 0, 930), note="Ördeğin başı"); d.loft("head_top", f"xy({Z+660})", ngon(300, 8, 0, 930), f"xy({Z+920})", ngon(165, 8, 0, 930))
    d.loft("tail", f"xy({Z+220})", box2(-190,190,1880,2070), f"xy({Z+520})", box2(-70,70,2090,2170), note="Kalkık kuyruk")
    o = c.part("beak", "ördek gagası", ORANGE); o.pz("beak", [(-150,690),(-110,500),(110,500),(150,690)], Z+610, Z+690, note="Gaga")
    e = c.part("eyes", "ördek gözleri", TRIM); e.box("eye", 215, 300, 800, 880, Z+690, Z+790, True, "Göz")
    c.move("duck", ["duck", "beak", "eyes"], "swing", (0, 1420, 1040), (1, 0, 0), 5, 1.6)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(150, 8, 430, 790), -2130, -1880, True, "Yuvarlak far")
    r = c.part("tails", "stoplar", TAIL); r.py("tail", ngon(90, 8, 480, 850), 2060, 2130, True, "Yuvarlak stop")
    c.wheels(r=460, w=330, rim_r=275, spokes=5, rim_color=WHITE); return c

def surfvan():
    c = Car("surfvan", "Sörf minibüsü"); p = c.part("paint", "boyalı gövde", SEA)
    c.body(p, [(-2040,460),(-2130,600),(-2110,960),(-1980,1150),(2060,1150),(2110,960),(2110,600),(2040,460)],
        [(-560,-2140),(560,-2140),(790,-1920),(840,-1500),(840,1950),(760,2120),(-760,2120),(-840,1950),(-840,-1500),(-790,-1920)],
        [(-820,440),(820,440),(850,560),(850,1060),(800,1160),(-800,1160),(-850,1060),(-850,560)], "Kısa burunlu tek hacim gövde")
    c.flares(p, r0=610, r1=560, x0=780, x1=960, zc=440, floor=420, well=505)
    w = c.part("upper", "krem üst gövde", WHITE); c.cabin(w, (790,-1960,2080), 1140, (690,-1420,1990), 1880, "Krem üst kabin")
    w.loft("roof", "xy(1880)", rect(690,-1420,1990), "xy(2010)", rect(560,-1180,1850), note="Kubbeli tavan")
    w.box("belt", 838, 875, -1700, 2000, 1060, 1130, True, "Bel çizgisi")
    c.glass(GLASS, [(-700,1240),(700,1240),(630,1780),(-630,1780)], [[(-1700,1240),(-980,1240),(-980,1770),(-1370,1770)],[(-860,1240),(60,1240),(60,1770),(-860,1770)],[(180,1240),(1880,1240),(1840,1770),(180,1770)]])
    u = c.part("curtain", "perdeler", CORAL)
    for y in (240, 1560): u.px("curtain", [(y,1250),(y+240,1250),(y+200,1760),(y,1760)], 700, 792, True, "Arka camda perde" if y < 999 else "")
    b = c.part("board_a", "mercan sörf tahtası", CORAL); b.pz("board", board(-290,-1900,1500,270), 2190, 2260, note="Tavanda uzun tahta")
    b.px("fin", [(1150,2250),(1420,2250),(1440,2430)], -310, -270, note="Yüzgeç")
    b.box("rear_heart", -330, 330, 2100, 2135, 700, 960, note="Bagaj paneli")
    a = c.part("board_b", "sarı sörf tahtası", SUN); a.pz("board", board(300,-1550,1750,260), 2190, 2260, note="İkinci tahta"); a.px("fin", [(1400,2250),(1670,2250),(1690,2430)], 280, 320)
    k = c.part("stripe", "tahta şeritleri", SEA)
    k.box("stripe", -320, -260, -1650, 1080, 2255, 2272, note="Tahtanın orta çizgisi"); k.box("stripe", 180, 420, -650, -480, 2255, 2272); k.box("stripe", 180, 420, -380, -210, 2255, 2272)
    t = c.part("trim", "siyah parçalar", TRIM)
    for y in (-980, 1050): t.box("rack", -620, 620, y, y+80, 2110, 2195, note="Tavan taşıyıcısı" if y < 0 else ""); t.box("rack_leg", 500, 570, y, y+80, 1960, 2120, True)
    t.box("grille", -330, 330, -2160, -2050, 640, 760, note="Alt ızgara"); t.box("sill", 800, 900, -700, 700, 400, 480, True, "Eşik")
    t.box("mirror", 790, 960, -1700, -1620, 1330, 1540, True, "Yan ayna")
    m = c.part("metal", "krom tamponlar", METAL)
    m.pz("front_bumper", [(-600,-2230),(600,-2230),(900,-2010),(860,-1950),(580,-2130),(-580,-2130),(-860,-1950),(-900,-2010)], 460, 590, note="Kıvrık ön tampon")
    m.pz("rear_bumper", [(-600,2210),(600,2210),(880,2060),(840,2000),(580,2110),(-580,2110),(-840,2000),(-880,2060)], 460, 590, note="Arka tampon")
    m.box("pin_pole", 690, 730, 2040, 2080, 1100, 2330, note="Rüzgârgülü çubuğu")
    v = c.part("vane_a", "rüzgârgülü", SUN); q = c.part("vane_b", "rüzgârgülü", CORAL); zc = 2330
    for i in range(6):
        s = 2*math.pi*i/6; e = lambda r, a: (710+r*math.cos(s+a), zc+r*math.sin(s+a))
        (q if i % 2 else v).py("sail", [e(35,0), e(330,-.32), e(360,.22), e(170,.5)], 2110, 2145, note="Pervane yaprağı" if i < 2 else "")
    v.py("hub", ngon(65, 6, 710, zc), 2075, 2165, note="Göbek")
    c.move("pinwheel", ["vane_a", "vane_b"], "spin", (710, 2120, zc), (0, 1, 0), 260)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(165, 8, 560, 850), -2130, -1950, True, "İri yuvarlak far"); l.box("signal", 720, 830, -2010, -1890, 610, 690, True, "Sinyal")
    r = c.part("tails", "stoplar", TAIL); r.box("tail", 600, 730, 2090, 2150, 660, 960, True, "Dik stop")
    c.wheels(r=440, w=270, rim_r=280, style="dish", rim_color=WHITE); return c

def cabrio():
    c = Car("cabrio", "Üstü açık klasik"); p = c.part("paint", "boyalı gövde", PINK)
    c.body(p, [(-2050,430),(-2130,560),(-2120,830),(-1980,930),(-760,1000),(900,1000),(2080,940),(2170,760),(2130,520),(2030,430)],
        [(-700,-2140),(700,-2140),(820,-2020),(850,-600),(850,900),(800,2100),(700,2180),(-700,2180),(-800,2100),(-850,900),(-850,-600),(-820,-2020)],
        [(-800,410),(800,410),(860,540),(860,860),(780,1010),(-780,1010),(-860,860),(-860,540)], "Uzun, alçak gövde")
    c.flares(p, r0=570, r1=520, x0=780, x1=945, zc=430, floor=410, well=490)
    p.px("tailfin", [(560,880),(2140,820),(2290,1330),(2200,1330),(1500,1060),(560,1000)], 700, 850, True, "Kuyruğa doğru yükselen kanat")
    p.box("hood_scoop", -190, 190, -1850, -860, 940, 1050, note="Kaput kabarıklığı")
    pocket_z(p, "cockpit", box2(-640,640,-560,960), 1050, 470, "Açık kabin")
    s = c.part("seat", "krem döşeme", WHITE)
    for y in (0, 640): s.px("bench", [(y,560),(y,730),(y+250,700),(y+330,1090),(y+430,1090),(y+400,560)], -600, 600, note="Boydan boya koltuk" if y == 0 else "")
    s.loft("folded_top", "xy(980)", box2(-660,660,960,1400), "xy(1160)", box2(-580,580,1010,1310), note="Katlanmış tente")
    s.px("side_flash", [(-900,640),(900,560),(1950,640),(1950,800),(900,740)], 830, 872, True, "Yanda krem ok şerit")
    g = c.part("screen", "ön cam", GLASS); g.px("screen", [(-820,980),(-760,980),(-500,1400),(-550,1400)], -640, 640, note="Yatık ön cam")
    m = c.part("metal", "krom parçalar", METAL)
    m.px("screen_frame", [(-860,960),(-780,960),(-500,1450),(-570,1450)], 640, 700, True, "Cam çerçevesi"); m.px("screen_top", [(-560,1395),(-500,1395),(-480,1450),(-545,1450)], -660, 660)
    m.pz("front_bumper", [(-720,-2260),(720,-2260),(960,-2060),(940,-1960),(700,-2130),(-700,-2130),(-940,-1960),(-960,-2060)], 450, 590, note="Geniş krom tampon")
    m.py("grille", [(-560,630),(560,630),(480,800),(-480,800)], -2190, -2050, note="Geniş ağız ızgara")
    m.pz("rear_bumper", [(-720,2290),(720,2290),(940,2130),(920,2040),(700,2160),(-700,2160),(-920,2040),(-940,2130)], 450, 590, note="Arka tampon")
    m.px("spear", [(-1960,1050),(-1900,1150),(-1500,1080),(-1500,1050)], -28, 28, note="Kaput süsü")
    t = c.part("trim", "siyah parçalar", TRIM)
    for x in (-360, -120, 120): t.box("slot", x, x+190, -2205, -2150, 665, 765, note="Izgara gözleri" if x < -300 else "")
    k, h = driver(c, 310, 180, 770, WHITE, TRIM)
    q = c.part("scarf", "uçuşan atkı", CORAL); cone(q, "wrap", 150, 1300, 130, 1370, 8, 310, 190, "Boyundaki atkı"); 
    e = c.part("scarf_tail", "atkının ucu", CORAL)
    e.px("scarf_tail", [(290,1290),(560,1370),(830,1300),(1160,1410),(1200,1580),(850,1470),(570,1520),(290,1370)], 280, 345, note="Rüzgârda uçuşan uç")
    c.move("scarf", ["scarf_tail"], "swing", (310, 290, 1330), (0, 0, 1), 14, 2.4)
    b = c.part("bun", "sürücü saçı", "#7A3E2B"); cone(b, "hair", 190, 1550, 130, 1680, 8, 310, 200, "Toplu saç"); cone(b, "bun", 100, 1640, 60, 1770, 6, 310, 270, "Topuz")
    l = c.part("lamps", "farlar", LAMP)
    for x in (520, 700): l.py("headlamp", ngon(105, 8, x, 840), -2180, -1990, True, "İkili far" if x == 520 else "")
    r = c.part("tails", "stoplar", TAIL)
    for z, y in ((830, 2240), (1060, 2290)): r.py("tail", ngon(85, 6, 775, z), y-150, y+30, True, "Kanat ucundaki stop" if z == 830 else "")
    c.wheels(r=430, w=250, rim_r=320, style="dish", rim_color=WHITE); return c

def islander():
    c = Car("islander", "Ada jipi"); p = c.part("paint", "boyalı gövde", SUN)
    c.body(p, [(-1960,520),(-2030,620),(-2030,1080),(-1940,1150),(-760,1170),(-700,1040),(1880,1040),(1960,980),(1960,600),(1880,520)],
        [(-560,-2040),(560,-2040),(620,-1960),(660,-760),(800,-640),(800,1980),(-800,1980),(-800,-640),(-660,-760),(-620,-1960)],
        [(-700,500),(700,500),(800,640),(800,1200),(-800,1200),(-800,640)], "Dar kaputlu kutu gövde")
    for y in (-1300, 1300): p.px("fender", [(y-620,860),(y-470,1010),(y+450,1010),(y+600,860),(y+600,780),(y+420,930),(y-440,930),(y-620,780)], 560, 1010, True, "Düz sac çamurluk" if y < 0 else "")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, 460, 540), 1150, 470, "Teker boşluğu" if i == 0 else "")
    pocket_z(p, "cockpit", box2(-690,690,-560,1840), 1100, 460, "Açık kabin ve kasa")
    b = c.part("bamboo", "bambu direkler", STRAW)
    for y in (-660, 540, 1780): b.pz("post", ngon(52, 6, 730, y), 980, 1960, True, "Bambu direk" if y < 0 else "")
    b.px("front_log", ngon(105, 6, -2130, 660), -830, 830, note="Bambu ön tampon"); b.px("rear_log", ngon(95, 6, 2080, 640), -780, 780, note="Bambu arka tampon")
    b.box("rail", 700, 775, -600, 1840, 1190, 1260, True, "Yan korkuluk")
    h = c.part("thatch_low", "hasır çatı eteği", "#D49A3F")
    h.loft("eave", "xy(1860)", rect(1010,-1010,2080), "xy(2110)", rect(700,-640,1760), note="Geniş hasır saçak")
    for i, x in enumerate((-840, -420, 0, 420, 840)): h.py("fringe", [(x-190,1880),(x+190,1880),(x+90,1700),(x-90,1700)], 2000, 2050, note="Püskül" if i == 0 else ""); h.py("fringe", [(x-190,1880),(x+190,1880),(x+90,1720),(x-90,1720)], -980, -930)
    for y in (-620, -80, 460, 1000, 1540): h.px("side_fringe", [(y-230,1880),(y+230,1880),(y+110,1710),(y-110,1710)], 930, 980, True, "Yan püskül" if y < -600 else "")
    a = c.part("thatch_top", "hasır çatı tepesi", STRAW); a.loft("ridge", "xy(2060)", rect(780,-740,1850), "xy(2430)", rect(180,-80,1190), note="Çatının üst katı")
    g = c.part("screen", "ön cam", GLASS); g.px("screen", [(-740,1150),(-690,1150),(-640,1620),(-690,1620)], -600, 600, note="Dik ön cam")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("grille", -300, 300, -2070, -1960, 720, 1040, note="Izgara"); t.box("sill", 760, 920, -560, 560, 440, 530, True, "Basamak"); t.box("chassis", -430, 430, -1980, 2020, 430, 540, note="Şasi")
    t.box("screen_bar", -650, 650, -745, -690, 1610, 1670, note="Cam üst çubuğu"); t.box("screen_post", 600, 655, -770, -670, 1120, 1670, True)
    t.py("spare", ngon(350, 10, 0, 900), 1960, 2170, note="Arkada yedek lastik")
    s = c.part("seat", "mercan minderler", CORAL)
    for x in (-320, 320): s.px("seat", [(-40,600),(-40,770),(290,740),(390,1230),(500,1230),(470,600)], x-230, x+230, note="Minder" if x < 0 else "")
    s.py("spare_cap", ngon(200, 8, 0, 900), 2160, 2195, note="Yedek lastik göbeği")
    n = c.part("bars", "ızgara ve kasa çıtaları", WOOD)
    for x in (-210, -30, 150): n.box("grille_bar", x, x+60, -2095, -2060, 740, 1020, note="Izgara çıtası" if x < -200 else "")
    n.box("crate", -560, 100, 900, 1660, 700, 1180, note="Meyve kasası")
    f = c.part("fruit", "hindistancevizleri", "#7B4A2C")
    for x, y, z in ((-400,1080,1160), (-80,1130,1160), (-250,1430,1170), (-240,1240,1300)): cone(f, "coconut", 120, z, 170, z+90, 6, x, y, "Hindistancevizi" if z == 1300 else ""); cone(f, "coconut_top", 170, z+90, 80, z+230, 6, x, y)
    k = c.part("leaf", "ananas yaprağı ve çiçek", LEAF); y0 = 2010
    for q in range(5):
        s5 = 2*math.pi*q/5; C, S = math.cos(s5), math.sin(s5); k.loft("leaf", "xy(1520)", ngon(60, 4, 420+40*C, y0+40*S), "xy(1690)", ngon(12, 4, 420+150*C, y0+150*S), note="Ananas yaprağı" if q == 0 else "")
    i = c.part("pineapple", "asılı ananas", ORANGE); cone(i, "pineapple", 80, 1190, 150, 1310, 8, 420, y0, "Saçaktan sarkan ananas"); cone(i, "pineapple_top", 150, 1310, 95, 1530, 8, 420, y0)
    i.box("string", 408, 432, y0-12, y0+12, 1500, 1880, note="İp")
    c.move("pineapple", ["pineapple", "leaf"], "swing", (420, y0, 1870), (0, 1, 0), 16, 1.1)
    driver(c, 320, 140, 730, CORAL, TRIM)
    j = c.part("cap", "sürücü şapkası", SEA); cone(j, "cap", 185, 1530, 130, 1640, 8, 320, 140, "Kep"); j.box("peak", 200, 440, -200, 0, 1530, 1565, note="Siperlik")
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(135, 8, 440, 900), -2090, -1950, True, "Yuvarlak far")
    r = c.part("tails", "stoplar", TAIL); r.box("tail", 600, 730, 1960, 2010, 720, 960, True, "Stop")
    c.wheels(r=460, w=310, rim_r=265, spokes=5, rim_color=CORAL); return c

def icecream():
    c = Car("icecream", "Dondurma kamyoneti"); p = c.part("paint", "boyalı gövde", MINT)
    c.body(p, [(-2040,460),(-2130,600),(-2110,900),(-1960,1060),(-1400,1130),(2080,1130),(2120,980),(2120,600),(2060,460)],
        [(-560,-2140),(560,-2140),(780,-1960),(840,-1500),(840,2060),(780,2130),(-780,2130),(-840,2060),(-840,-1500),(-780,-1960)],
        [(-820,440),(820,440),(850,560),(850,1060),(800,1140),(-800,1140),(-850,1060),(-850,560)], "Yuvarlak burunlu gövde")
    c.cabin(p, (770,-1560,-500), 1110, (690,-1130,-480), 1800, "Sürücü kabini")
    c.flares(p, r0=610, r1=560, x0=780, x1=965, zc=440, floor=420, well=505)
    c.glass(GLASS, [(-660,1210),(660,1210),(610,1700),(-610,1700)], [[(-1390,1210),(-640,1210),(-640,1690),(-1090,1690)]])
    b = c.part("box", "krem kasa", WHITE); b.box("box", -860, 860, -520, 2090, 1100, 2060, note="Dondurma kasası")
    i = c.part("icing", "pembe krema", PINK); i.box("icing_top", -900, 900, -570, 2140, 2030, 2140, note="Kasanın üstündeki krema")
    dr = lambda a, n, w: [(a, 2060)]+[q for k in range(n) for u in [a+k*w] for d in [(300, 170, 360, 220, 280)[k % 5]] for q in ((u+.12*w,2060-d*.7),(u+.35*w,2060-d),(u+.6*w,2060-d),(u+.85*w,2060-d*.7),(u+w,1995 if k < n-1 else 2060))]
    i.px("drip", dr(-570, 5, 542), 850, 900, True, "Yandan damlayan krema"); i.py("drip", dr(-900, 4, 450), 2085, 2140, note="Arkadan damlayan krema")
    w = c.part("hatch", "servis penceresi", GLASS); w.box("hatch", 850, 875, -60, 1160, 1330, 1690, True, "Servis penceresi"); w.box("rear_window", -330, 330, 2085, 2110, 1330, 1640, note="Arka cam")
    a = c.part("awning", "mercan tente", CORAL); e = c.part("awning_b", "beyaz tente şeritleri", WHITE)

    for k in range(6):
        y = -100+k*215; (a if k % 2 == 0 else e).py("awning", [(850,1790),(1130,1610),(1130,1530),(850,1710)], y, y+215, True, "Çizgili tente" if k < 2 else "")
    e.box("counter", 850, 1010, -60, 1160, 1250, 1310, True, "Tezgâh")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("grille", -340, 340, -2160, -2040, 620, 760, note="Izgara"); t.box("sill", 800, 910, -700, 700, 400, 480, True, "Eşik"); t.box("mirror", 760, 950, -1390, -1310, 1300, 1500, True, "Yan ayna")
    t.box("stand", -240, 240, 480, 960, 2130, 2190, note="Külahın döner tablası")
    m = c.part("metal", "krom tamponlar", METAL)
    m.pz("front_bumper", [(-600,-2230),(600,-2230),(900,-2010),(860,-1950),(580,-2130),(-580,-2130),(-860,-1950),(-900,-2010)], 460, 580, note="Ön tampon"); m.box("rear_bumper", -820, 820, 2110, 2210, 460, 580, note="Arka tampon")
    x, y = 0, 720
    q = c.part("waffle", "dev külah", "#D8913F"); cone(q, "foot", 210, 2185, 120, 2260, 8, x, y, "Külah ayağı"); cone(q, "waffle", 110, 2230, 370, 2790, 8, x, y, "Dev külah"); cone(q, "lip", 410, 2760, 420, 2850, 8, x, y, "Külah ağzı")
    s = c.part("scoop_a", "çilek topu", CORAL); cone(s, "scoop_low", 400, 2840, 450, 2960, 8, x, y, "Çilek topu"); cone(s, "scoop_top", 450, 2960, 270, 3180, 8, x, y)
    s.loft("side_scoop", "xy(3420)", ngon(95, 6, 40, y), "xy(3520)", ngon(50, 6, 40, y), note="Tepedeki kiraz")
    v = c.part("scoop_b", "vanilya topu", SUN); cone(v, "vanilla_low", 290, 3150, 330, 3240, 8, x, y, "Vanilya topu"); cone(v, "vanilla_top", 330, 3240, 150, 3430, 8, x, y)
    f = c.part("wafer", "gofret çubuk", WOOD); strut(f, "wafer", (260, y+80, 3020), (430, y+140, 3560), 90, note="Gofret çubuk")
    c.move("cone", ["waffle", "scoop_a", "scoop_b", "wafer"], "spin", (x, y, 2190), (0, 0, 1), 55)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(150, 8, 560, 830), -2130, -1930, True, "Yuvarlak far")
    r = c.part("tails", "stoplar", TAIL); r.box("tail", 620, 760, 2100, 2150, 640, 900, True, "Stop")
    c.wheels(r=440, w=280, rim_r=285, style="dish", rim_color=PINK); return c

ALL = [beach, surfvan, cabrio, islander, icecream]
