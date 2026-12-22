"""Yer Altı Suları araçları. mm; ön -Y, üst +Z. Hepsi özgün tasarım: gerçek marka ya da başka oyun aracı örnek alınmadı.
Kamera arkadan baktığı için her aracın kendine özgü yanı arkasındadır: kristal küfesi, halkalı pervane, taş bandı, kristal öbeği, tulumba kolu."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
GLASS, TRIM, LAMP, TAIL, METAL = "#1F3358", "#2D3550", "#FFF6C2", "#FF3B4E", "#B9C7DA"
TEAL, SUN, VIOLET, PINK, GREEN = "#29D3C2", "#F5E663", "#7A54DA", "#FF63C6", "#7DF08A"
ORANGE, WOOD, CREAM, ROCK, SKY = "#FF9330", "#B9794A", "#F3F0DC", "#56618C", "#62B8FF"

def yl(p, n, a, ya, b, yb, mir=False, note=""):
    """Y boyunca iki kesit arası kütle; ya > yb (arkadan öne)."""
    p.loft(n, f"xz({-ya:g})", a, f"xz({-yb:g})", b, mir, note)
def cone(p, n, r0, z0, r1, z1, k=8, x=0, y=0, note="", mir=False, ph=.5):
    p.loft(n, f"xy({z0:g})", ngon(r0, k, x, y, ph), f"xy({z1:g})", ngon(r1, k, x, y, ph), mir, note)
def ball(p, n, r, x, y, z, k=8, note="", mir=False):
    q = ((-.92, .42), (-.35, .94), (.35, .94), (.92, .42))
    for i, ((a, s), (b, t)) in enumerate(zip(q, q[1:])): cone(p, n, r*s, z+r*a, r*t, z+r*b, k, x, y, note if i == 0 else "", mir)
def strut(p, n, a, b, w, d=None, mir=False, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), mir, note)
def pocket_z(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note)
    p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def ring(p, n, r0, r1, k, cx, cz, y0, y1, note=""):
    """Y eksenli halka: dolu tekerden ortası oyulur; parça yalnız halkaysa kullanılır."""
    f = lambda R, i: (cx+R*math.cos(2*math.pi*i/k), cz+R*math.sin(2*math.pi*i/k))
    for h in (0, k//2): p.py(n, [f(r1, i) for i in range(h, h+k//2+1)] + [f(r0, i) for i in range(h+k//2, h-1, -1)], y0, y1, note=note if h == 0 else "")
def shard(p, n, r, a, b, k=5, mir=False, note="", ph=.5, tip=.18, sh=.7):
    """Kristal: a tabanından b ucuna eğik prizma ve sivrilen tepe. Kesitler ölçekli aynı çokgen olduğu için yüzler düz kalır."""
    m = tuple(a[i]+(b[i]-a[i])*sh for i in range(3))
    p.loft(n, f"xy({a[2]:g})", ngon(r*.78, k, a[0], a[1], ph), f"xy({m[2]:g})", ngon(r, k, m[0], m[1], ph), mir, note)
    p.loft(n+"_tip", f"xy({m[2]:g})", ngon(r, k, m[0], m[1], ph), f"xy({b[2]:g})", ngon(r*tip, k, b[0], b[1], ph), mir)

def miner():
    c = Car("miner", "Madenci buggy'si"); p = c.part("paint", "boyalı gövde", SUN)
    c.body(p, [(-1850,480),(-2060,600),(-2000,760),(-900,960),(700,960),(1500,900),(1880,820),(1900,560),(1750,460)],
        [(-430,-2080),(430,-2080),(560,-1500),(640,-700),(640,900),(540,1900),(-540,1900),(-640,900),(-640,-700),(-560,-1500)],
        [(-560,450),(560,450),(660,580),(660,800),(520,980),(-520,980),(-660,800),(-660,580)], "Kısa burunlu buggy teknesi")
    pocket_z(p, "cockpit", box2(-440,440,-620,620), 960, 320, "Açık kokpit")
    for y in (-1300, 1300): p.loft("fender", "xy(930)", box2(620,1010,y-520,y+520), "xy(1040)", box2(650,980,y-300,y+300), True, "Ayrık çamurluk" if y < 0 else "")
    for y in (-1300, 1300): p.box("fender_arm", 420, 700, y-90, y+90, 760, 960, True)
    t = c.part("cage", "kafes ve şasi", TRIM); t.box("belly", -520, 520, -1500, 1650, 400, 500, note="Karter")
    for y in (-1300, 1300): t.box("axle", -760, 760, y-70, y+70, 390, 510)
    strut(t, "front_leg", (560,-760,900), (500,-330,1800), 80, None, True, "Kafes ön direği"); strut(t, "rear_leg", (560,640,900), (500,420,1800), 80, None, True, "Kafes arka direği")
    t.box("roof_side", 455, 545, -380, 470, 1780, 1870, True, "Tavan borusu"); t.box("roof_front", -470, 470, -380, -290, 1780, 1870); t.box("roof_rear", -470, 470, 380, 470, 1780, 1870)
    t.box("bumper", -620, 620, -2200, -2080, 480, 600, note="Ön boru tampon"); t.box("bumper_arm", 280, 360, -2120, -1850, 500, 580, True)
    t.box("seat", -330, 330, 240, 420, 700, 1330, note="Koltuk sırtı")
    r = c.part("roof_plate", "tavan plakası", TEAL); r.loft("plate", "xy(1866)", rect(520,-420,500), "xy(1950)", rect(440,-330,420), note="Kaya koruma tavanı")
    r.box("door_bar", 600, 690, -560, 560, 700, 830, True, "Yan şerit"); r.py("hood_scoop", [(-230,860),(230,860),(170,1010),(-170,1010)], -1350, -850, note="Kaput çıkıntısı")
    w = c.part("basket", "kristal küfesi", WOOD)   # arkaya bakan ahşap küfe
    w.loft("tub", "xy(860)", rect(520,900,1860), "xy(1380)", rect(690,800,2010), note="Yukarı açılan ahşap küfe")
    b = c.part("hoops", "küfe çemberleri", METAL); b.loft("hoop", "xy(900)", rect(560,875,1890), "xy(1000)", rect(595,850,1925), note="Alt çember"); b.loft("rim", "xy(1310)", rect(705,785,2025), "xy(1420)", rect(730,765,2050), note="Ağız çemberi")
    for x in (-330, 330): b.box("stave", x-45, x+45, 1880, 2035, 900, 1350)
    q = c.part("crystal_teal", "turkuaz kristaller", "#2FF0DC")
    shard(q, "gem", 240, (-120,1420,1390), (-160,1520,2330), 6, note="Ortadaki büyük kristal"); shard(q, "gem_side", 170, (420,1650,1390), (620,1860,2000), 5)
    v = c.part("crystal_pink", "pembe kristaller", PINK); shard(v, "gem", 210, (300,1220,1390), (430,1190,2180), 5, note="Pembe kristal"); shard(v, "gem_side", 170, (-430,1700,1390), (-650,1930,1930), 5)
    g = c.part("crystal_green", "yeşil kristaller", GREEN); shard(g, "gem", 175, (90,1780,1390), (130,1990,1960), 5, note="Yeşil kristal"); shard(g, "gem_side", 160, (-470,1080,1390), (-640,1010,1980), 5)
    d = c.part("driver", "madenci", VIOLET); cone(d, "torso", 290, 680, 200, 1240, 8, 0, 40, "Tulumlu gövde")
    f = c.part("face", "madencinin yüzü", "#FFCF9E"); ball(f, "head", 225, 0, 20, 1400, 8, "Baş")
    h = c.part("helmet", "baret", ORANGE); cone(h, "brim", 285, 1450, 275, 1500, 8, 0, 20, "Baret siperi"); cone(h, "dome", 250, 1500, 120, 1690, 8, 0, 20)
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", ngon(135, 8, 330, 800), -2060, -1700, True, "Yuvarlak far"); l.py("helmet_lamp", ngon(75, 6, 0, 1580), -300, -140, note="Baret lambası")
    l.box("roof_lamp", 130, 380, -470, -370, 1880, 2010, True, "Tavan projektörü")
    s = c.part("tails", "stoplar", TAIL); s.py("tail", ngon(110, 8, 400, 690), 1850, 1960, True, "Yuvarlak stop")
    e = c.part("lantern_post", "fener askısı", TRIM); e.box("post", 770, 840, 1000, 1070, 1000, 2360, note="Fener direği"); e.box("arm", 770, 840, 1000, 1700, 2290, 2360, note="Askı kolu"); e.box("brace", 600, 800, 960, 1080, 1000, 1080)
    n = c.part("lantern", "sallanan fener", LAMP); cone(n, "glass", 95, 1880, 125, 2100, 6, 805, 1640, "Fener camı")
    m = c.part("lantern_cap", "fener kapağı", ORANGE); cone(m, "cap", 160, 2100, 60, 2210, 6, 805, 1640, "Kapak"); cone(m, "foot", 140, 1820, 140, 1880, 6, 805, 1640); m.box("hook", 790, 820, 1625, 1655, 2200, 2295)
    c.move("lantern", ["lantern", "lantern_cap"], "swing", (805, 1640, 2295), (0, 1, 0), 14, 1.4)
    c.wheels(r=460, w=330, rim_r=270, spokes=6, rim_color=TEAL); return c

def capsule():
    c = Car("capsule", "Keşif kapsülü"); p = c.part("paint", "boyalı tekne", TEAL)
    o = lambda r, z: ngon(r, 10, 0, z)   # damla biçimli tekne
    yl(p, "hull_tail", o(470, 1010), 1950, o(850, 1080), 900, note="Arkaya incelen kuyruk"); yl(p, "hull_mid", o(850, 1080), 900, o(880, 1090), -900, note="Yuvarlak tekne"); yl(p, "hull_nose", o(880, 1090), -900, o(620, 1060), -1750, note="Burun")
    p.box("skirt", -820, 820, -1900, 1850, 430, 900, note="Etek"); c.flares(p, r0=600, r1=530, x0=600, x1=990, zc=440, floor=430, well=500)
    cone(p, "tower", 430, 1850, 380, 2130, 8, 0, 150, "Gözetleme kulesi")
    y = c.part("yellow", "sarı parçalar", SUN)
    yl(y, "belt", o(905, 1088), 620, o(912, 1090), 440, note="Tekne kuşağı"); yl(y, "belt_front", o(918, 1090), -620, o(912, 1090), -800)
    cone(y, "hatch", 470, 2130, 470, 2200, 8, 0, 150, "Kapak"); cone(y, "hatch_top", 330, 2200, 200, 2290, 8, 0, 150)
    y.px("fin_top", [(1150,1700),(1900,1350),(2150,1980),(1850,2050)], -45, 45, note="Üst yüzgeç")
    y.pz("fin_side", [(560,1250),(1050,1650),(1050,2020),(480,1880)], 1010, 1090, True, "Yan yüzgeç")
    y.box("bumper", -760, 760, -2060, -1880, 460, 620, note="Ön tampon")
    s = c.part("shroud", "pervane halkası", METAL); ring(s, "ring", 560, 660, 12, 0, 1000, 1980, 2230, "Koruyucu halka")
    s.py("strut", box2(-600,600,960,1040), 1900, 1990, note="Halka kolu"); s.py("strut_v", box2(-40,40,430,1580), 1900, 1985)
    k = c.part("propeller", "pervane", ORANGE); k.py("hub", ngon(140, 8, 0, 1000), 2000, 2290, note="Göbek")
    for i in range(4):
        a = math.pi/2*i+.4; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); f = lambda r, h: (u[0]*r+v[0]*h, 1000+u[1]*r+v[1]*h)
        k.py("blade", [f(90,-60),f(300,-150),f(520,-130),f(525,90),f(300,130),f(90,60)], 2080, 2150, note="Pervane kanadı" if i == 0 else "")
    c.move("propeller", ["propeller"], "spin", (0, 2100, 1000), (0, 1, 0), 420)
    g = c.part("glass", "lombozlar", "#8FE9FF"); yl(g, "dome", ngon(560, 10, 0, 1090), -1700, ngon(330, 10, 0, 1090), -2080, note="Kubbe ön cam")
    for q in (-560, 40, 640): g.px("port", ngon(200, 8, q, 1190), 820, 900, True, "Yuvarlak lomboz" if q < 0 else "")
    g.py("tower_port", ngon(120, 8, 0, 2000), -290, 560, note="Kule penceresi")
    r = c.part("rings", "lomboz çerçeveleri", GLASS); yl(r, "dome_ring", ngon(660, 10, 0, 1080), -1600, ngon(620, 10, 0, 1080), -1790, note="Cam çerçevesi")
    for q in (-560, 40, 640): r.px("port_ring", ngon(255, 8, q, 1190), 800, 875, True)
    n = c.part("periscope", "periskop", METAL); n.box("tube", -60, 60, 350, 470, 2150, 2620, note="Periskop borusu"); n.box("head", -90, 90, 200, 480, 2560, 2720)
    e = c.part("lamps", "farlar", LAMP); e.py("headlamp", ngon(150, 8, 590, 780), -2040, -1850, True, "Dalış farı"); e.box("eye", -65, 65, 180, 202, 2585, 2695, note="Periskop gözü")
    d = c.part("lamp_seat", "far yuvaları", GLASS); d.py("seat", ngon(195, 8, 590, 780), -1990, -1800, True, "Far yuvası")
    t = c.part("tails", "stoplar", TAIL); t.py("tail", ngon(130, 8, 670, 660), 1800, 1930, True, "Stop"); t.box("beacon", -60, 60, 2000, 2110, 2000, 2110, note="Yüzgeç feneri")
    c.wheels(r=440, w=280, rim_r=290, style="dish", rim_color=SUN); return c

def driller():
    c = Car("driller", "Tünel açma kamyonu"); p = c.part("paint", "boyalı gövde", ORANGE)
    p.px("hood", [(-1500,560),(-1500,1250),(-900,1330),(1700,1330),(1900,1180),(1900,560)], -760, 760, note="Kutu gövde")
    c.cabin(p, (720,-1000,50), 1320, (640,-820,0), 1900, "Dik kabin"); p.box("roof", -720, 720, -960, 80, 1890, 2000, note="Tavan")
    for y in (-1200, 1300): p.box("fender", 740, 1040, y-560, y+560, 960, 1090, True, "Köşeli çamurluk" if y < 0 else "")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, 470, 530), 1150, 470, "Teker boşluğu" if i == 0 else "")
    c.glass(GLASS, [(-560,1400),(560,1400),(520,1840),(-520,1840)], [[(-850,1400),(-80,1400),(-80,1840),(-750,1840)]])
    t = c.part("trim", "şasi ve baca", TRIM); t.box("chassis", -430, 430, -1500, 1950, 430, 600, note="Şasi"); t.py("collar", ngon(420, 10, 0, 930), -1660, -1480, note="Kafa yatağı")
    t.box("stack", 610, 760, 180, 330, 1300, 2320, True, "Egzoz bacası"); t.box("rear_bar", -900, 900, 1880, 2060, 470, 640, note="Arka tampon")
    m = c.part("cutter", "kesici kafa", METAL); yl(m, "disc", ngon(880, 12, 0, 1010), -1650, ngon(880, 12, 0, 1010), -1830, note="Düz ve geniş tünel açma diski"); yl(m, "face", ngon(880, 12, 0, 1010), -1830, ngon(620, 12, 0, 1010), -1960, note="Pahlı ön yüz")
    s = c.part("cutter_arms", "kesici kollar", SUN)
    for i in range(3):
        a = math.pi/3*i; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); f = lambda r, h: (u[0]*r+v[0]*h, 1010+u[1]*r+v[1]*h); w = 85
        s.py("arm", [f(-820,-w),f(820,-w),f(820,w),f(-820,w)], -2030+i*8, -1800, note="Kepçe kolu" if i == 0 else "")
    s.py("boss", ngon(210, 8, 0, 1010), -2100, -1900, note="Göbek")
    r = c.part("rollers", "kesici makaralar", TRIM)
    for i in range(6):
        a = math.pi/3*(i+.5); r.py("roller", ngon(120, 6, 560*math.cos(a), 1010+560*math.sin(a)), -2020, -1900, note="Döner makara" if i == 0 else "")
    c.move("cutter", ["cutter", "cutter_arms", "rollers"], "spin", (0, -1850, 1010), (0, 1, 0), 140)
    b = c.part("belt", "taş bandı", "#3B4568")   # tünelden çıkan taşı arkaya taşıyan bant
    b.px("belt", [(350,1500),(420,1370),(2300,1930),(2230,2070)], -400, 400, note="Arkaya yükselen bant"); b.px("belt_end", ngon(125, 8, 2260, 2000), -400, 400, note="Bant tamburu")
    f = c.part("belt_frame", "bant kasnağı", SUN); f.px("rail", [(330,1420),(390,1300),(2360,1880),(2290,2030)], 400, 490, True, "Bant kirişi"); f.box("leg", 400, 490, 1600, 1780, 1310, 1760, True, "Bant ayağı")
    k = c.part("rubble", "taşlar", ROCK); g = c.part("gems", "taş arasındaki kristaller", "#2FF0DC"); h = c.part("gems_pink", "pembe kristaller", PINK)
    for i, (x, y, r0) in enumerate(((-170, 700, 210), (150, 1180, 230), (-120, 1660, 220), (190, 2060, 200))): z = 1500+(y-380)*.298-30; cone(k, "rock", r0, z, r0*.55, z+r0*1.2, 6, x, y, "Banttaki taş" if i == 0 else "")
    for (q, x, y) in ((g, 190, 760), (h, -200, 1230), (g, 180, 1640), (h, -170, 2080)): z = 1500+(y-380)*.298-30; shard(q, "gem", 160, (x,y,z), (x*1.3,y+90,z+600), 5)
    e = c.part("hazard", "uyarı levhası", SUN); e.box("panel", -720, 720, 1880, 1950, 700, 1240, note="Arka levha")
    d = c.part("chevrons", "uyarı okları", TRIM)
    for q in (0, 1, 2): x = 110+q*230; d.py("chevron", [(x,760),(x+110,760),(x+230,970),(x+110,1180),(x,1180),(x+120,970)], 1930, 1975, True, "Yön oku" if q == 0 else "")
    l = c.part("lamps", "farlar", LAMP); l.box("roof_lamp", 380, 620, -1040, -940, 1900, 2060, True, "Tavan projektörü"); l.box("roof_lamp_mid", -130, 130, -1040, -940, 1900, 2060)
    n = c.part("beacon", "tepe lambası", "#FFC04A"); cone(n, "beacon", 120, 1990, 90, 2200, 8, 0, -420, "Tepe lambası")
    a = c.part("tails", "stoplar", TAIL); a.box("tail", 730, 890, 1960, 2090, 660, 900, True, "Dik stop")
    c.wheels(r=460, w=340, rim_r=280, style="dish", rim_color=METAL); return c

def crystal():
    c = Car("crystal", "Kristal coupe"); p = c.part("paint", "boyalı gövde", VIOLET)
    c.body(p, [(-1950,380),(-2120,520),(-2000,660),(-900,840),(700,900),(1750,980),(2050,900),(2080,560),(1900,380)],
        [(-560,-2140),(0,-2060),(560,-2140),(850,-1700),(780,-300),(860,900),(900,1600),(640,2090),(-640,2090),(-900,1600),(-860,900),(-780,-300),(-850,-1700)][::1],
        [(-760,370),(760,370),(920,560),(900,740),(560,1000),(-560,1000),(-900,740),(-920,560)], "Yontulmuş taş gibi alçak gövde")
    c.cabin(p, (680,-650,1100), 820, (380,-60,560), 1330, "Kesme taş kabin")
    c.flares(p, r0=570, r1=500, x0=640, x1=1000, zc=430, floor=380, well=490, tops=(0, 40))
    c.glass(GLASS, [(-560,900),(560,900),(370,1270),(-370,1270)], [[(-520,890),(880,890),(560,1270),(-60,1270)]])
    q = c.part("crystal_teal", "turkuaz kristaller", "#2FF0DC")
    shard(q, "fin", 210, (300,1450,880), (760,2060,1950), 5, True, "Kanat yerine kristal öbeği"); shard(q, "low", 130, (640,1700,850), (1040,2100,1330), 5, True)
    v = c.part("crystal_pink", "pembe kristaller", PINK); shard(v, "crest", 230, (0,1350,900), (0,1900,2150), 6, note="Orta sırt kristali"); shard(v, "mid", 140, (560,1250,860), (1010,1560,1620), 5, True)
    w = c.part("crystal_light", "açık renk kristaller", "#C9FFF6"); shard(w, "chip", 110, (190,1780,930), (330,2230,1480), 5, True, "Küçük kristal"); shard(w, "hood", 90, (330,-1250,740), (400,-1080,1010), 5, True, "Kaput kristali")
    g = c.part("glow", "ışıklı çatlaklar", "#2FF0DC"); g.px("vein", [(-900,560),(-350,700),(150,600),(720,760),(740,690),(160,520),(-340,620),(-880,500)], 770, 935, True, "Yandaki ışıklı damar")
    g.py("rear_vein", [(-600,640),(-250,760),(0,680),(250,760),(600,640),(600,570),(250,690),(0,610),(-250,690),(-600,570)], 2000, 2110, note="Boydan boya ışıklı damar")
    t = c.part("trim", "alt etekler", TRIM); t.pz("splitter", [(-700,-2180),(0,-2090),(700,-2180),(960,-1850),(-960,-1850)], 300, 390, note="Ön ayırıcı"); t.py("diffuser", [(-760,300),(760,300),(660,540),(-660,540)], 1880, 2130, note="Difüzör"); t.box("skirt", 760, 920, -760, 740, 310, 420, True, "Yan etek")
    e = c.part("exhaust", "egzoz", METAL); e.py("pipe", ngon(95, 6, 240, 430), 2080, 2200, True, "Altıgen egzoz")
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", [(330,560),(800,640),(760,720),(400,660)], -2080, -1650, True, "Keskin far")
    s = c.part("tails", "stoplar", TAIL); s.py("tail", [(420,800),(820,760),(780,860),(480,890)], 1700, 2100, True, "Keskin stop")
    c.wheels(r=430, w=290, rim_r=310, spokes=6, rim_color="#8FE9FF"); return c

def railcar():
    c = Car("railcar", "Ray aracı"); p = c.part("paint", "boyalı kabin", "#FF5C5C")
    p.pz("deck", [(-560,-1900),(560,-1900),(820,-1600),(820,2060),(-820,2060),(-820,-1600)], 620, 860, note="Ray aracı tablası")
    p.loft("cab_low", "xy(850)", [(-420,-1750),(420,-1750),(730,-1350),(730,250),(-730,250),(-730,-1350)], "xy(1320)", [(-420,-1750),(420,-1750),(730,-1350),(730,250),(-730,250),(-730,-1350)], note="Yontuk burunlu kabin")
    c.cabin(p, (725,-1330,240), 1310, (690,-1240,220), 1960, "Yüksek tramvay kabini")
    for y in (-1300, 1300): p.box("fender", 760, 1010, y-480, y+480, 850, 990, True, "Teker örtüsü" if y < 0 else "")
    c.glass(GLASS, [(-600,1420),(-40,1420),(-40,1880),(-590,1880)], [[(-1190,1420),(-620,1420),(-620,1880),(-1150,1880)],[(-500,1420),(120,1420),(120,1880),(-500,1880)]])
    s = c.parts["screens"]   # ortadan bölünmüş camın öbür yarısı
    k = [i for i, x in enumerate(s.l) if "area0 = polygon" in x][0]; s.l.insert(k+1, f"    area1 = polygon({P([(40,1420),(600,1420),(590,1880),(40,1880)])})")
    r = c.part("cream", "tavan ve şerit", CREAM); r.loft("roof", "xy(1950)", rect(820,-1420,420), "xy(2130)", rect(560,-1180,180), note="Saçaklı tavan"); r.box("stripe", -750, 750, -1330, 262, 1130, 1250, note="Kuşak"); r.box("deck_edge", -840, 840, 300, 2090, 700, 780, note="Tabla şeridi")
    t = c.part("trim", "şasi", TRIM); t.box("chassis", -480, 480, -1850, 2000, 430, 640, note="Şasi"); t.box("rear_buffer_bar", -780, 780, 2040, 2130, 520, 690, note="Arka tampon kirişi")
    for y in (-1300, 1300): t.box("axle", -760, 760, y-80, y+80, 380, 520)
    w = c.part("yellow", "sarı parçalar", SUN); yl(w, "plow", box2(-840,840,330,640), -1850, box2(-250,250,330,560), -2250, note="Ray süpürgesi"); w.py("buffer", ngon(160, 8, 520, 600), 2110, 2240, True, "Yuvarlak tampon"); w.box("smoke_cap", -210, 210, -900, -560, 2110, 2210, note="Havalandırma")
    q = c.part("rails", "korkuluk", SUN)
    for y in (980, 1960): q.box("post", 730, 800, y, y+70, 850, 1400, True, "Korkuluk direği" if y < 1000 else "")
    q.box("rail", 720, 810, 420, 2050, 1380, 1460, True, "Yan korkuluk")
    m = c.part("pump_base", "tulumba ayağı", METAL); m.px("stand", [(880,850),(1520,850),(1290,1620),(1110,1620)], -130, 130, note="Tulumba kulesi"); m.px("pin", ngon(75, 6, 1200, 1560), -230, 230, note="Mil")
    h = c.part("pump_arm", "tulumba kolu", "#2FF0DC"); h.px("beam", [(330,1500),(1200,1480),(2130,1500),(2130,1600),(1200,1690),(330,1600)], 140, 230, True, "İnip kalkan kol")
    g = c.part("pump_grip", "tutamaklar", CREAM); g.px("grip", ngon(70, 6, 2080, 1550), -660, 660, note="Arka tutamak"); g.px("grip_front", ngon(70, 6, 400, 1550), -520, 520)
    c.move("pump", ["pump_arm", "pump_grip"], "swing", (0, 1200, 1560), (1, 0, 0), 13, 1.1)
    a = c.part("lamps", "farlar", LAMP); a.py("big_lamp", ngon(270, 10, 0, 1090), -1920, -1740, note="Tek büyük far"); a.py("roof_lamp", ngon(130, 8, 0, 2210), -1290, -1130, note="Tavan feneri")
    j = c.part("lamp_ring", "far çemberi", SUN); j.py("ring", ngon(330, 10, 0, 1090), -1860, -1720, note="Far çemberi"); j.box("lamp_foot", -130, 130, -1240, -1140, 2050, 2200)
    e = c.part("tails", "stoplar", TAIL); e.py("tail", ngon(105, 8, 700, 960), 2000, 2130, True, "Korkuluk dibindeki stop"); e.py("cab_tail", ngon(90, 8, 560, 1030), 230, 320, True)
    c.wheels(r=430, w=230, rim_r=350, spokes=8, rim_color=METAL); return c

ALL = [miner, capsule, driller, crystal, railcar]
if __name__ == "__main__":
    d = sys.argv[1]
    for f in ALL: f().write(d)
