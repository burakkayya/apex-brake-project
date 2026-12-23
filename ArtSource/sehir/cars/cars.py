"""Şehir araçları: beş sokak yarışçısı. mm; ön -Y, üst +Z. Hepsi özgün: gerçek marka ya da başka oyun aracı örnek alınmadı; sponsor blokları yalnız geometriktir."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
GLASS, TRIM, LAMP, TAIL, METAL, WHITE = "#1F3148", "#33373F", "#FFF3C4", "#FF2E2A", "#B9C1CC", "#F4F6FA"
ORANGE, YEL, BLUE, NAVY, VIOLET, RED, CYAN = "#F2541B", "#FFC81F", "#1F5BE0", "#1B2A5C", "#5B2BC4", "#E23C2E", "#27B6E8"

# --- ortak yarış donanımı ---
DIG = {"1": [(1.2,0),(2.8,0),(2.8,7),(1.6,7),(.3,5.8),(.3,4.4),(1.2,5)],
       "2": [(0,0),(4,0),(4,1.4),(1.4,1.4),(1.4,2.8),(4,2.8),(4,7),(0,7),(0,5.6),(2.6,5.6),(2.6,4.2),(0,4.2)],
       "3": [(0,0),(4,0),(4,7),(0,7),(0,5.6),(2.6,5.6),(2.6,4.2),(.9,4.2),(.9,2.8),(2.6,2.8),(2.6,1.4),(0,1.4)],
       "5": [(0,0),(4,0),(4,4.2),(1.4,4.2),(1.4,5.6),(4,5.6),(4,7),(0,7),(0,2.8),(2.6,2.8),(2.6,1.4),(0,1.4)],
       "7": [(.8,0),(2.4,0),(4,5.2),(4,7),(0,7),(0,5.6),(2.4,5.6)]}
def ccw(p): return p if sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))) > 0 else p[::-1]
def number(p, txt, face, u, v, h, lo, hi, note="Yarış numarası"):
    """Blok rakamlar; face: L/R yan, T tavan (arkadan okunur), B arka. (u, v) yazının ortası; lo..hi kalınlık."""
    k = h/7; w = 4*k; g = 1.1*k; W = len(txt)*w+(len(txt)-1)*g
    for i, c in enumerate(txt):
        q = [(i*(w+g)-W/2+a*k, v-h/2+b*k) for a, b in DIG[c]]; t = note if i == 0 else ""
        if face == "L": p.px("digit", ccw([(u+a, b) for a, b in q]), lo, hi, note=t)
        elif face == "R": p.px("digit", ccw([(u-a, b) for a, b in q]), -hi, -lo, note=t)
        elif face == "T": p.pz("digit", ccw([(u-a, 2*v-b) for a, b in q]), lo, hi, note=t)
        else: p.py("digit", ccw([(u-a, b) for a, b in q]), lo, hi, note=t)
def strut(p, n, a, b, w, d=None, mir=False, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), mir, note)
def cone(p, n, r0, z0, r1, z1, k=8, x=0, y=0, note="", mir=False):
    p.loft(n, f"xy({z0:g})", ngon(r0, k, x, y), f"xy({z1:g})", ngon(r1, k, x, y), mir, note)
def cut_z(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note)
    p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def cut_back(p, n, poly, y, depth, note=""):
    """y düzleminden arkaya doğru oyar (poly = x, z)."""
    n = p.nm(n); p.note(note)
    p.l += [f"  sketch {n}_plan on xz({-y:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def hollow(p, lo, z0, hi, z1): p.loft("cockpit", f"xy({z0:g})", rect(*lo), f"xy({z1:g})", rect(*hi), cut=True, note="Boşaltılmış yarış kabini")
def windscreen(c, z0, w0, y0, z1, w1, y1, banner):
    g = c.part("screen", "ön cam", GLASS)
    g.loft("screen", f"xy({z0:g})", box2(-w0, w0, y0-26, y0+30), f"xy({z1:g})", box2(-w1, w1, y1-26, y1+30), note="Yapıştırma ön cam")
    m = lambda a, b, t: a+(b-a)*t; t = .74; b = c.part("banner", "cam bandı", banner)
    b.loft("banner", f"xy({m(z0,z1,t):g})", box2(-m(w0,w1,t)-12, m(w0,w1,t)+12, m(y0,y1,t)-40, m(y0,y1,t)), f"xy({z1+6:g})", box2(-w1-12, w1+12, y1-40, y1), note="Ön cam bandı")
def cockpit(c, z, top, suit, helmet, band, x=265, y=150, cage=WHITE, hoop=(500, 440, 470), stays=None, cross=None):
    """z = zemin, top = tavanın altı. Koltuk, kemer, kasklı sürücü, direksiyon, takla kafesi."""
    t = c.part("inside", "koltuk, zemin ve direksiyon", TRIM)
    t.box("floor", -560, 560, -480, 640, z-30, z+10, note="Kabin zemini")
    H = top-z; s = (H-90)/600     # kabin yüksekliğine göre ölçek
    zz = lambda a: z+a*s
    t.px("seat", [(y-90, z+10), (y-90, zz(150)), (y+150, zz(130)), (y+240, zz(430)), (y+330, zz(430)), (y+260, z+10)], x-215, x+215, note="Kabuk koltuk")
    t.loft("headrest", f"xy({zz(420):g})", box2(x-215, x+215, y+225, y+330), f"xy({zz(540):g})", box2(x-120, x+120, y+255, y+345), note="Baş koruması")
    t.py("steer", ngon(150, 8, x, zz(290)), y-330, y-300, note="Direksiyon"); t.box("dash", -540, 540, y-640, y-460, z+10, zz(330), note="Gösterge")
    u = c.part("suit", "sürücü tulumu", suit)
    u.loft("torso", f"xy({zz(120):g})", box2(x-150, x+150, y-60, y+150), f"xy({zz(400):g})", box2(x-205, x+205, y-10, y+190), note="Sürücü")
    for q in (-1, 1): strut(u, "arm", (x+q*110, y-290, zz(230)), (x+q*185, y+70, zz(370)), 95, 150)
    h = c.part("helmet", "kask", helmet); hz = zz(400)
    cone(h, "helmet_low", 105, hz, 160, hz+95, 8, x, y+60, "Kask"); cone(h, "helmet_top", 160, hz+95, 95, hz+262, 8, x, y+60)
    b = c.part("visor", "vizör ve kask bandı", band)
    b.box("visor", x-122, x+122, y-112, y-60, hz+85, hz+160, note="Vizör"); b.box("helmet_band", x-34, x+34, y-60, y+222, hz+90, hz+272, note="Kask şeridi")
    c.move("driver_head", ["helmet", "visor"], "swing", (x, y+60, hz), (0, 1, 0), 5, .9)
    k = c.part("cage", "takla kafesi", cage); a, d, hy = hoop; m = 52
    k.py("hoop", [(-a-m, z), (-d-m, top), (d+m, top), (a+m, z), (a, z), (d, top-m), (-d, top-m), (-a, z)], hy, hy+m, note="Ana takla barı")
    k.box("harness_bar", -a+10, a-10, hy, hy+m, zz(330), zz(330)+m, note="Kemer barı")
    if stays: strut(k, "stay", (stays[0], stays[1], stays[2]), (d-20, hy+m/2, top-30), m, m, True, "Arka destek boruları")
    if cross:
        cy, xa, za, xb, zb = cross; f = 44
        for q in (-1, 1): k.py("cross", ccw([(q*xa-f*.7, za), (q*xa+f*.7, za), (-q*xb+f*.7, zb), (-q*xb-f*.7, zb)]), cy+(q+1)*24, cy+(q+1)*24+44, note="Arka çapraz" if q < 0 else "")
def wing(p, y, z, w, ch=340, th=58, n="wing", note="Arka kanat"):
    """Aşağı kavisli kesit; (y, z) hücum kenarı."""
    p.px(n, [(y, z), (y+.35*ch, z-.12*ch), (y+ch, z+.16*ch), (y+ch, z+.16*ch+26), (y+.4*ch, z-.12*ch+th), (y+.05*ch, z+th*.55)], -w, w, note=note)
def endplate(p, x, y, z, ch, h, t=30): p.px("endplate", [(y-40, z-h*.45), (y+ch*.7, z-h*.6), (y+ch+60, z-h*.2), (y+ch+60, z+h*.4), (y+10, z+h*.4), (y-40, z+h*.12)], x, x+t, True, "Kanat ucu")
def diffuser(t, y=1800, w=640, back=2190, n=5, z0=170):
    t.px("diffuser", [(y, z0), (back, z0+150), (back, z0+230), (y, z0+270)], -w, w, note="Yükselen difüzör")
    for i in range(n):
        x = -w+30+(2*w-60)*i/(n-1); t.px("fin", [(y+60, z0+10), (back+30, z0+95), (back+30, z0+215), (y+60, z0+215)], x-22, x+22, note="Difüzör kanatçıkları" if i == 0 else "")
def tow(c, col, y0=-2060, y1=2040, z=400, x=-430):
    r = c.part("tow", "çekme kayışları", col)
    for n, y, s in (("tow_front", y0, -1), ("tow_rear", y1, 1)):
        r.px(n, ccw([(y-s*60, z), (y+s*150, z-10), (y+s*185, z-60), (y+s*150, z-110), (y+s*110, z-60), (y-s*60, z-45)]), x-28, x+28, note="Çekme kayışı" if s < 0 else "")
def plates(c, num, u, v, side, h=230, w=430, tilt=50, plate=WHITE, ink=TRIM):
    p = c.part("plate", "numara plakaları", plate); q = c.part("digits", "yarış numaraları", ink)
    a = [(u-w/2-tilt*.5, v-h*.72), (u+w/2-tilt*.5, v-h*.72), (u+w/2+tilt*.5, v+h*.72), (u-w/2+tilt*.5, v+h*.72)]
    p.px("door_plate", a, side-20, side+8, True, "Kapı plakası"); number(q, num, "L", u, v, h, side, side+20); number(q, num, "R", u, v, h, side, side+20)
    return p, q
def blocks(p, y, z, side, sizes, h=64, lean=26, note="Sponsor blokları"):
    for i, w in enumerate(sizes): p.px("sponsor", [(y, z), (y+w, z), (y+w+lean, z+h), (y+lean, z+h)], side-15, side+14, True, note if i == 0 else ""); y += w+34
def twin(p, x, z, r, y0, y1, core, note="Egzoz"):
    p.py("exhaust", ngon(r, 8, x, z), y0, y1, True, note); core.py("exhaust_core", ngon(r*.66, 8, x, z), y1-5, y1+8, True)
def center(p, xs, z, r, y0, y1, core, note="Egzoz"):
    for i, x in enumerate(xs): p.py("exhaust", ngon(r, 8, x, z), y0, y1, note=note if i == 0 else ""); core.py("exhaust_core", ngon(r*.66, 8, x, z), y1-5, y1+8)

def hatch():
    c = Car("hatch", "Sokak hatchback"); p = c.part("paint", "boyalı gövde", ORANGE)
    c.body(p, [(-2000,290),(-2090,420),(-2085,640),(-1980,790),(-1000,960),(1850,1030),(1990,960),(2050,720),(2060,520),(1800,290)],
        [(-700,-2110),(700,-2110),(870,-1880),(895,-900),(895,1500),(820,2070),(-820,2070),(-895,1500),(-895,-900),(-870,-1880)],
        [(-820,280),(820,280),(905,400),(905,790),(770,1050),(-770,1050),(-905,790),(-905,400)], "Kısa, geniş sokak yarışçısı gövdesi")
    c.cabin(p, (755,-1000,1900), 950, (610,-330,1600), 1530)
    c.flares(p, r0=650, r1=590, x0=790, x1=1030, zc=455, floor=300, well=512, tops=(0,20))
    hollow(p, (600,-640,1500), 770, (530,-250,1500), 1470)
    p.pocket_x("door_window", [(-700,1060),(-290,1450),(330,1450),(330,1060)], 1000, 500, "Açık yan pencere")
    p.pocket_x("rear_side_window", [(430,1060),(430,1450),(1300,1450),(1430,1060)], 1000, 500)
    cut_back(p, "rear_window", [(-540,1090),(540,1090),(490,1440),(-490,1440)], 1300, 800, "Açık arka pencere: içeride kafes ve sürücü görünür")
    p.px("roof_wing", [(1450,1530),(1600,1530),(1990,1600),(1990,1640),(1500,1610)], -600, 600, note="Uzun tavan spoyleri")
    p.box("mirror_cap", 690, 960, -800, -690, 1075, 1185, True, "Yan ayna")
    p.px("skirt_blade", [(-760,300),(760,300),(760,420),(-760,360)], 890, 1000, True, "Etek bıçağı")
    windscreen(c, 1030, 640, -945, 1500, 560, -390, TRIM)
    t = c.part("trim", "karbon parçalar", TRIM)
    t.pz("splitter", [(-700,-2280),(700,-2280),(960,-2040),(960,-1840),(-960,-1840),(-960,-2040)], 200, 250, note="Geniş ön splitter")
    t.py("mouth", [(-560,330),(560,330),(660,440),(580,600),(-580,600),(-660,440)], -2115, -1990, note="Geniş hava ağzı")
    t.box("sill", 800, 1010, -780, 780, 210, 290, True, "Yan etek")
    diffuser(t, w=660, back=2200)
    t.py("rear_panel", [(-810,560),(810,560),(850,700),(800,880),(-800,880),(-850,700)], 1950, 2068, note="Siyah arka panel")
    t.px("wing_end", [(1440,1500),(2040,1560),(2040,1720),(1600,1690)], 600, 635, True, "Spoyler ucu")
    t.px("hood_vent", [(-1500,895),(-1180,948),(-1180,985),(-1500,915)], 210, 520, True, "Kaput havalandırması")
    t.box("wheel_vent", 800, 920, 1880, 1960, 560, 800, True, "Teker arkası havalandırma")
    for i in range(3): t.px("roof_fin", [(1480,1590),(1760,1640),(1700,1700),(1560,1690)], -330+i*315, -300+i*315, note="Girdap kanatçıkları" if i == 0 else "")
    w = c.part("stripe", "beyaz livery", WHITE)
    w.px("hood_stripe", [(-1985,785),(-1005,955),(-1005,978),(-1992,805)], -150, 150, note="Kaput şeridi")
    w.px("roof_stripe", [(-330,1520),(1500,1520),(1500,1548),(-330,1548)], -370, 370, note="Tavan şeridi")
    w.px("slash", [(480,480),(640,480),(860,900),(700,900)], 885, 912, True, "Keskin çapraz şerit"); w.px("slash", [(700,560),(760,560),(940,900),(880,900)], 885, 912, True)
    pl, dg = plates(c, "27", 0, 640, 905); pl.py("rear_plate", [(-240,590),(240,590),(260,830),(-260,830)], 2060, 2082, note="Arka numara levhası")
    number(dg, "27", "B", 0, 710, 170, 2078, 2096); number(dg, "27", "T", 0, 640, 520, 1545, 1562)
    s = c.part("sponsor", "sponsor blokları", CYAN); blocks(s, -560, 392, 905, (150, 90, 240, 120)); s.box("wing_logo", -260, 260, 1700, 1860, 1578, 1640, note="Spoyler bloğu")
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", [(500,620),(790,640),(820,740),(560,760)], -2100, -1760, True, "Kısık far"); l.py("day_light", [(620,400),(760,470),(760,520),(620,450)], -2110, -1950, True)
    r = c.part("tails", "stop lambaları", TAIL)
    r.py("tail", [(330,770),(700,770),(760,600),(830,600),(790,850),(330,850)], 2040, 2090, True, "Kanca biçimli stop"); r.box("rain_light", -60, 60, 2195, 2235, 300, 380, note="Yağmur ışığı")
    e = c.part("metal", "egzoz", METAL); center(e, (-105, 105), 470, 88, 2030, 2230, t, "Ortada çift egzoz")
    cockpit(c, 790, 1475, RED, WHITE, ORANGE, stays=(430, 1150, 800), cross=(1040, 460, 830, 420, 1420))
    tow(c, RED, z=420, x=-560); c.wheels(r=458, w=310, rim_r=275, spokes=5, rim_color=WHITE); return c

def taxi():
    c = Car("taxi", "Sprint sedan"); p = c.part("paint", "boyalı gövde", YEL)
    c.body(p, [(-2010,290),(-2095,420),(-2095,650),(-2020,800),(-900,940),(1200,960),(1980,985),(2070,920),(2075,520),(1810,290)],
        [(-720,-2120),(720,-2120),(870,-1900),(895,-900),(895,1500),(850,1960),(760,2095),(-760,2095),(-850,1960),(-895,1500),(-895,-900),(-870,-1900)],
        [(-820,280),(820,280),(905,400),(905,800),(790,1010),(-790,1010),(-905,800),(-905,400)], "Üç hacimli, alçak burunlu gövde")
    c.cabin(p, (765,-860,1330), 920, (625,-310,860), 1450)
    c.flares(p, r0=635, r1=580, x0=790, x1=1030, zc=448, floor=300, well=505)
    hollow(p, (600,-600,900), 760, (535,-240,770), 1390)
    p.pocket_x("door_window", [(-600,1030),(-260,1370),(240,1370),(240,1030)], 1000, 500, "Açık yan pencere")
    p.pocket_x("rear_side_window", [(340,1030),(340,1370),(790,1370),(1010,1030)], 1000, 500)
    cut_back(p, "rear_window", [(-560,1040),(560,1040),(510,1370),(-510,1370)], 700, 900, "Açık arka pencere")
    p.box("mirror_cap", 720, 960, -760, -650, 1050, 1150, True, "Yan ayna")
    p.px("bumper_fin", [(-2090,330),(-1880,330),(-1880,470),(-2050,430)], 780, 940, True, "Köşe kanatçığı")
    windscreen(c, 985, 650, -825, 1425, 570, -375, YEL)
    t = c.part("trim", "siyah livery ve karbon", TRIM)
    t.pz("splitter", [(-740,-2280),(740,-2280),(960,-2060),(960,-1840),(-960,-1840),(-960,-2060)], 200, 250, note="Ön splitter")
    t.py("mouth", [(-420,320),(420,320),(500,440),(420,690),(-420,690),(-500,440)], -2125, -1990, note="Altıgen ağız")
    t.py("side_mouth", [(560,340),(780,380),(760,560),(560,520)], -2115, -1950, True, "Yan hava girişi")
    t.px("hood_panel", [(-1990,800),(-905,936),(-905,960),(-1996,822)], -520, 520, note="Siyah kaput")
    t.px("roof_panel", [(-300,1440),(850,1440),(850,1466),(-300,1466)], -600, 600, note="Siyah tavan")
    t.px("boot_panel", [(1340,960),(1975,982),(1975,1008),(1340,986)], -600, 600, note="Siyah bagaj")
    t.px("door_wedge", [(-780,400),(420,400),(700,560),(-780,480)], 885, 913, True, "Alttan yükselen siyah kama")
    t.box("sill", 800, 1010, -780, 780, 205, 290, True, "Yan etek"); diffuser(t, w=600, back=2210, n=4)
    t.py("rear_panel", [(-740,420),(740,420),(790,560),(740,640),(-740,640),(-790,560)], 1980, 2098, note="Arka hava çıkışı")
    for x in (430,): t.px("wing_post", [(1690,970),(1820,970),(1900,1330),(1960,1420),(1850,1420),(1780,1330)], x, x+34, True, "Kuğu boynu kanat ayağı")
    endplate(t, 850, 1760, 1400, 340, 260)
    y2 = c.part("wing", "sarı kanat", "#FFD84D"); wing(y2, 1760, 1390, 850, 340, 60)
    k = c.part("wing_mark", "kanat blokları", TRIM)
    for x in (-650, -330, 330, 650): k.px("wing_block", [(1880,1410),(2090,1448),(2090,1474),(1890,1424)], x-100, x+100, note="Kanat blokları" if x == -650 else "")
    w = c.part("stripe", "beyaz livery", WHITE)
    w.px("hood_chevron", [(-1980,822),(-1300,908),(-1300,930),(-1984,843)], 60, 130, True, "Kaput çizgileri"); w.px("side_line", [(-780,500),(440,580),(660,690),(620,690),(420,610),(-780,530)], 885, 916, True, "Kama kenarı")
    pl, dg = plates(c, "51", -90, 680, 905, h=190, w=380); number(pl, "51", "T", 0, 280, 480, 1462, 1480)
    pl.py("rear_plate", [(-230,680),(230,680),(250,900),(-250,900)], 2070, 2092, note="Arka numara levhası"); number(dg, "51", "B", 0, 790, 160, 2088, 2106)
    s = c.part("sponsor", "sponsor blokları", RED); blocks(s, 460, 760, 905, (90, 170), 54); s.box("boot_logo", -200, 200, 1560, 1680, 1000, 1024, note="Bagaj bloğu")
    l = c.part("lamps", "farlar", LAMP)
    for x in (600, 770): l.py("headlamp", ngon(82, 6, x, 720), -2120, -1820, True, "Çift altıgen far" if x == 600 else "")
    r = c.part("tails", "stop lambaları", TAIL)
    for i in range(3): r.py("tail", [(330+i*150,720),(440+i*150,720),(470+i*150,860),(360+i*150,860)], 2060, 2108, True, "Üç eğik stop" if i == 0 else "")
    r.box("rain_light", -60, 60, 2200, 2240, 300, 380)
    e = c.part("metal", "egzoz", METAL); twin(e, 560, 520, 78, 2050, 2230, t, "Çift egzoz"); e.py("side_pipe", box2(930, 1030, 300, 380), 420, 760, True, "Yan egzoz")
    cockpit(c, 780, 1395, NAVY, YEL, TRIM, y=90, hoop=(500, 445, 400), stays=(440, 860, 800), cross=(700, 470, 1000, 440, 1360))
    a = c.part("antenna", "telsiz anteni", TRIM); strut(a, "antenna", (-380, 620, 1455), (-380, 760, 1880), 26); c.move("antenna", ["antenna"], "swing", (-380, 620, 1455), (1, 0, 0), 7, 3)
    tow(c, RED, z=420, x=-620); c.wheels(r=452, w=300, rim_r=272, spokes=7, rim_color="#E9EDF2"); return c

def van():
    c = Car("van", "Panel yarışçı"); p = c.part("paint", "boyalı gövde", WHITE)
    c.body(p, [(-1980,290),(-2070,420),(-2070,680),(-1960,860),(-1560,1010),(1990,1010),(2060,900),(2070,520),(1810,290)],
        [(-720,-2090),(720,-2090),(870,-1840),(895,-1000),(895,2080),(-895,2080),(-895,-1000),(-870,-1840)],
        [(-820,280),(820,280),(905,400),(905,1040),(-905,1040),(-905,400)], "Alçaltılmış panel gövde")
    c.cabin(p, (868,-1640,2040), 1000, (745,-960,1930), 1790, "Basık panel kabini")
    c.flares(p, r0=645, r1=590, x0=790, x1=1035, zc=452, floor=300, well=508)
    hollow(p, (650,-1150,120), 790, (650,-880,120), 1700)
    p.pocket_x("door_window", [(-1310,1120),(-960,1590),(-420,1590),(-420,1120)], 1100, 500, "Açık yan pencere")
    p.box("mirror_cap", 820, 1050, -1330, -1210, 1160, 1290, True, "Yan ayna")
    p.px("roof_lip", [(1700,1780),(1930,1780),(2110,1840),(2110,1880),(1750,1850)], -735, 735, note="Tavan arka dudağı")
    windscreen(c, 1080, 760, -1555, 1740, 675, -1040, BLUE)
    b = c.part("band", "mavi livery", BLUE)
    b.px("side_wedge", [(-300,420),(620,420),(1000,1030),(320,1030)], 885, 914, True, "Büyük çapraz kama")
    b.loft("upper_wedge", "xy(1040)", box2(845,884,300,1000), "xy(1740)", box2(738,772,740,1440), True, "Kamanın kabindeki devamı")
    b.px("nose_band", [(-1965,862),(-1575,1008),(-1575,1034),(-1972,884)], -700, 700, note="Mavi burun")
    b.px("roof_band", [(-300,1782),(1700,1782),(1700,1812),(-300,1812)], 330, 640, True, "Tavan bantları")
    b.py("tail_door", [(-690,1060),(690,1060),(640,1700),(-640,1700)], 1900, 2068, note="Mavi arka kapak")
    t = c.part("trim", "karbon parçalar", TRIM)
    t.pz("splitter", [(-740,-2260),(740,-2260),(970,-2030),(970,-1830),(-970,-1830),(-970,-2030)], 200, 255, note="Ön splitter")
    t.py("mouth", [(-640,330),(640,330),(700,450),(620,640),(-620,640),(-700,450)], -2098, -1980, note="Geniş ağız")
    t.box("sill", 800, 1015, -780, 780, 205, 290, True, "Yan etek"); diffuser(t, w=690, back=2210, n=6)
    t.box("rear_bumper", -880, 880, 1990, 2120, 420, 600, note="Arka çerçeve")
    for x in (-310, 310): t.py("fan_ring", ngon(255, 10, x, 1420), 2060, 2100, note="Radyatör fanı yuvası" if x < 0 else "")
    t.loft("roof_scoop", "xy(1785)", box2(-230,230,-640,60), "xy(1925)", box2(-190,190,-620,-160), note="Tavan hava girişi")
    t.px("wing_post", [(1760,1840),(1900,1840),(1990,2010),(1880,2010)], 420, 455, True, "Kanat ayağı"); endplate(t, 800, 1820, 2040, 330, 230)
    t.loft("side_louvre", "xy(1250)", box2(805,850,1150,1160), "xy(1550)", box2(760,800,1250,1260), True)
    w = c.part("wing", "mavi kanat", BLUE); wing(w, 1820, 2030, 800, 330, 58)
    f = c.part("fans", "sol fan", METAL); g = c.part("fans_r", "sağ fan", METAL)
    for q, x in ((f, 310), (g, -310)):
        q.py("hub", ngon(62, 6, x, 1420), 2092, 2128, note="Fan göbeği")
        for i in range(5):
            a = 2*math.pi*i/5; e = lambda r, d: (x+r*math.cos(a+d), 1420+r*math.sin(a+d)); q.py("blade", ccw([e(40,-.5), e(222,-.1), e(222,.4), e(40,.5)]), 2096, 2114, note="Fan kanatları" if i == 0 else "")
    c.move("fan_l", ["fans"], "spin", (310, 2105, 1420), (0, 1, 0), 620); c.move("fan_r", ["fans_r"], "spin", (-310, 2105, 1420), (0, 1, 0), -620)
    pl, dg = plates(c, "35", -330, 720, 905, h=230, w=420, plate=YEL); number(dg, "35", "T", 0, 620, 440, 1788, 1806)
    pl.py("rear_plate", [(-250,680),(250,680),(270,940),(-270,940)], 2060, 2090, note="Arka numara levhası"); number(dg, "35", "B", 0, 810, 190, 2086, 2104)
    s = c.part("sponsor", "sponsor blokları", YEL); blocks(s, -700, 440, 905, (110, 180), 60); s.py("tail_logo", [(-420,1080),(420,1080),(440,1130),(-440,1130)], 2060, 2086, note="Arka kapak bloğu")
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", [(500,700),(800,720),(820,830),(540,800)], -2080, -1740, True, "Kısık far"); l.py("day_light", [(760,440),(820,440),(820,600),(760,600)], -2080, -1900, True)
    r = c.part("tails", "stop lambaları", TAIL); r.py("tail", [(770,660),(870,660),(870,1010),(820,1010)], 2050, 2100, True, "Dik stop"); r.py("tail_low", [(420,900),(780,900),(780,960),(440,960)], 2050, 2096, True); r.box("rain_light", -60, 60, 2200, 2240, 300, 380)
    e = c.part("metal", "egzoz", METAL); twin(e, 640, 500, 80, 2090, 2220, t, "Çift egzoz")
    cockpit(c, 800, 1700, BLUE, WHITE, BLUE, x=330, y=-420, hoop=(610, 600, -60))
    tow(c, RED, z=400, x=-560); c.wheels(r=455, w=310, rim_r=272, spokes=6, rim_color=BLUE); return c

def patrol():
    c = Car("patrol", "Pist sedanı"); p = c.part("paint", "boyalı gövde", NAVY)
    c.body(p, [(-2000,290),(-2090,430),(-2080,660),(-1960,820),(-960,985),(1500,1020),(2000,1010),(2070,930),(2070,530),(1820,290)],
        [(-660,-2110),(660,-2110),(870,-1860),(895,-900),(895,1600),(830,2085),(-830,2085),(-895,1600),(-895,-900),(-870,-1860)],
        [(-820,280),(820,280),(905,410),(905,820),(770,1050),(-770,1050),(-905,820),(-905,410)], "Geniş omuzlu pist sedanı")
    c.cabin(p, (760,-930,1560), 960, (610,-360,1010), 1480)
    c.flares(p, r0=660, r1=600, x0=790, x1=1035, zc=460, floor=300, well=516, tops=(0,15))
    hollow(p, (600,-640,1050), 780, (520,-280,900), 1420)
    p.pocket_x("door_window", [(-640,1070),(-300,1400),(260,1400),(260,1070)], 1000, 500, "Açık yan pencere")
    p.pocket_x("rear_side_window", [(360,1070),(360,1400),(930,1400),(1190,1070)], 1000, 500)
    cut_back(p, "rear_window", [(-550,1070),(550,1070),(500,1400),(-500,1400)], 820, 900, "Açık arka pencere")
    p.box("mirror_cap", 720, 960, -800, -690, 1090, 1190, True, "Yan ayna")
    p.px("canard", [(-2040,560),(-1800,640),(-1800,670),(-2040,590)], 780, 960, True, "Köşe kanatçığı"); p.px("ducktail", [(1850,1000),(2010,1005),(2130,1090),(2060,1090)], -780, 780, note="Kalkık bagaj ucu")
    windscreen(c, 1020, 645, -890, 1455, 555, -430, RED)
    w = c.part("stripe", "beyaz livery", WHITE)
    w.px("roof_panel", [(-350,1470),(1000,1470),(1000,1496),(-350,1496)], -585, 585, note="Beyaz tavan")
    w.px("hood_stripe", [(-1950,818),(-965,980),(-965,1006),(-1956,842)], 90, 420, True, "Geniş kaput şeritleri")
    w.px("boot_stripe", [(1590,1012),(1960,1005),(1960,1030),(1590,1038)], 90, 420, True, "Bagaj şeritleri")
    w.px("rear_wedge", [(470,430),(750,430),(585,900),(305,900)], 885, 913, True, "Beyaz çapraz kama")
    w.px("sill_line", [(-790,420),(400,420),(370,480),(-790,480)], 885, 913, True, "Etek çizgisi")
    a = c.part("accent", "kırmızı çizgiler", RED); a.px("pin_line", [(790,430),(850,430),(650,1000),(590,1000)], 885, 916, True, "Kırmızı ince çizgi")
    a.px("hood_pin", [(-1950,818),(-965,980),(-965,1008),(-1956,844)], -45, 45, note="Kaput orta çizgisi")
    t = c.part("trim", "karbon parçalar", TRIM)
    t.pz("splitter", [(-680,-2290),(680,-2290),(970,-2030),(970,-1830),(-970,-1830),(-970,-2030)], 200, 250, note="Ön splitter")
    t.py("mouth", [(-600,320),(600,320),(520,640),(-520,640)], -2112, -1980, note="Yamuk hava ağzı")
    t.box("sill", 800, 1015, -770, 770, 205, 290, True, "Yan etek"); diffuser(t, w=680, back=2240, n=6)
    t.py("rear_panel", [(-820,560),(820,560),(820,800),(-820,800)], 1980, 2092, note="Siyah arka panel")
    t.px("hood_vent", [(-1560,888),(-1240,940),(-1240,985),(-1560,912)], 480, 640, True, "Kaput havalandırması")
    t.px("wing_post", [(1640,1010),(1800,1010),(1930,1440),(1930,1540),(1830,1540),(1780,1440)], 470, 508, True, "Yüksek kanat ayağı")
    f = c.part("wing", "beyaz kanat", WHITE); wing(f, 1760, 1530, 900, 300, 56)
    v = c.part("flap", "hareketli flap", RED); wing(v, 2030, 1625, 880, 170, 40, "flap", "Açılır kapanır kanat"); c.move("flap", ["flap"], "swing", (0, 2040, 1640), (1, 0, 0), 9, .6)
    q = c.part("plates", "kanat uçları", RED); endplate(q, 900, 1750, 1560, 400, 330)
    pl, dg = plates(c, "12", -230, 700, 905, h=210, w=400); number(dg, "12", "T", 0, 330, 500, 1492, 1510)
    pl.py("rear_plate", [(-230,590),(230,590),(230,780),(-230,780)], 2085, 2104, note="Arka numara levhası"); number(dg, "12", "B", 0, 685, 145, 2100, 2118)
    s = c.part("sponsor", "sponsor blokları", CYAN); blocks(s, -720, 540, 905, (90, 90), 60); s.box("roof_logo", -240, 240, -260, -120, 1492, 1512, note="Tavan bloğu")
    l = c.part("lamps", "farlar", LAMP); l.py("headlamp", [(470,660),(800,730),(820,810),(500,740)], -2090, -1720, True, "Çatık far"); l.py("day_light", [(660,400),(780,480),(780,540),(660,460)], -2100, -1900, True)
    r = c.part("tails", "stop lambaları", TAIL); r.py("tail_bar", box2(-790, 790, 860, 915), 2060, 2104, note="Boydan boya stop"); r.py("tail", [(620,740),(790,740),(790,870),(680,870)], 2060, 2112, True, "Köşe stop"); r.box("rain_light", -60, 60, 2225, 2265, 300, 380)
    e = c.part("metal", "egzoz", METAL)
    for x in (420, 590): twin(e, x, 470, 66, 2040, 2250, t, "Dörtlü egzoz" if x == 420 else "")
    cockpit(c, 790, 1425, WHITE, RED, WHITE, y=110, hoop=(500, 440, 430), stays=(430, 900, 800), cross=(840, 460, 1030, 430, 1390))
    tow(c, YEL, z=420, x=-660); c.wheels(r=462, w=315, rim_r=278, spokes=5, rim_color=RED); return c

def muscle():
    c = Car("muscle", "Kaslı coupe"); p = c.part("paint", "boyalı gövde", VIOLET)
    c.body(p, [(-1960,300),(-2100,440),(-2100,760),(-2030,880),(-1500,955),(-420,985),(1300,1010),(2030,1040),(2090,940),(2070,560),(1780,300)],
        [(-780,-2130),(780,-2130),(875,-1920),(890,-800),(865,0),(905,900),(895,1960),(820,2100),(-820,2100),(-895,1960),(-905,900),(-865,0),(-890,-800),(-875,-1920)],
        [(-820,280),(820,280),(910,410),(910,790),(770,1060),(-770,1060),(-910,790),(-910,410)], "Uzun burunlu, kalçası geniş gövde")
    c.cabin(p, (725,-480,1880), 930, (565,60,820), 1430, "Arkaya akan alçak kabin")
    c.flares(p, r0=650, r1=590, x0=790, x1=1035, zc=465, floor=300, well=512, tops=(0,55))
    hollow(p, (590,-240,820), 780, (490,120,760), 1375)
    p.pocket_x("door_window", [(-160,1050),(140,1350),(560,1350),(560,1050)], 1000, 500, "Açık yan pencere")
    p.box("mirror_cap", 680, 940, -330, -220, 1050, 1150, True, "Yan ayna")
    p.px("ducktail", [(1780,1020),(2040,1035),(2170,1150),(2090,1160)], -800, 800, note="Kalkık bagaj ucu")
    p.px("hip", [(700,960),(1500,1000),(2000,1030),(1500,1100),(1000,1080)], 640, 850, True, "Kaslı arka omuz")
    windscreen(c, 985, 615, -455, 1405, 515, 0, YEL)
    t = c.part("trim", "karbon parçalar", TRIM)
    t.py("grille", [(-740,520),(740,520),(700,760),(-700,760)], -2132, -2000, note="Tam genişlik ızgara")
    t.pz("splitter", [(-760,-2300),(760,-2300),(965,-2060),(965,-1850),(-965,-1850),(-965,-2060)], 200, 255, note="Ön splitter")
    t.box("sill", 800, 1000, -760, 760, 205, 290, True, "Yan etek"); diffuser(t, w=700, back=2220, n=5)
    t.box("rear_panel", -790, 790, 1990, 2110, 640, 860, note="Stop paneli")
    for i in range(5):
        y = 900+i*185; z = 1412-(y-820)*.4717; u = 500-i*12
        t.px("slat", [(y,z-10),(y+30,z+62),(y+150,z+22),(y+190,z-85)], -u, u, note="Arka cam panjuru" if i == 0 else "")
    t.px("wing_post", [(1700,1030),(1860,1040),(1960,1400),(1840,1400)], 520, 560, True, "Kanat ayağı"); endplate(t, 890, 1800, 1430, 360, 330)
    t.px("hood_vent", [(-1500,950),(-1250,960),(-1250,990),(-1500,965)], 470, 640, True, "Kaput havalandırması")
    w = c.part("wing", "sarı kanat", YEL); wing(w, 1800, 1410, 890, 360, 64)
    b = c.part("wing_mark", "kanat blokları", TRIM); b.px("wing_block", [(1930,1436),(2145,1478),(2145,1503),(1940,1451)], -330, 330, note="Kanat ortası bloğu"); b.px("wing_block", [(1930,1436),(2145,1478),(2145,1503),(1940,1451)], 520, 700, True)
    h = c.part("scoop", "titreyen hava kutusu", TRIM); h.loft("scoop", "xy(940)", box2(-270,270,-1480,-700), "xy(1170)", box2(-220,220,-1440,-900), note="Kaputtan çıkan hava kutusu")
    n = c.part("scoop_mouth", "hava kutusu ağzı", RED); n.box("scoop_mouth", -180, 180, -1492, -1410, 1020, 1130, note="Kırmızı ağız"); c.move("scoop", ["scoop", "scoop_mouth"], "swing", (0, -1090, 940), (0, 1, 0), 1.6, 9)
    s = c.part("stripe", "sarı livery", YEL)
    s.px("hood_stripe", [(-2020,880),(-1500,951),(-430,981),(-430,1008),(-1503,978),(-2028,904)], 300, 450, True, "Kaput şeridi")
    s.px("roof_stripe", [(70,1420),(810,1420),(810,1446),(70,1446)], 300, 450, True, "Tavan şeridi")
    s.px("side_spear", [(-760,560),(-200,480),(760,480),(760,560),(-120,560),(-700,640)], 880, 922, True, "Yanda uzun şerit")
    s.box("tail_stripe", 300, 450, 1840, 2030, 1030, 1058, True)
    pl, dg = plates(c, "77", 160, 730, 905, h=200, w=400); number(pl, "77", "T", 0, 440, 430, 1428, 1450)
    pl.py("rear_plate", [(-190,660),(190,660),(190,840),(-190,840)], 2100, 2122, note="Arka numara levhası"); number(dg, "77", "B", 0, 750, 135, 2118, 2136)
    q = c.part("sponsor", "sponsor blokları", CYAN); blocks(q, -700, 400, 905, (90, 200, 120), 54)
    l = c.part("lamps", "farlar", LAMP)
    for x in (430, 610): l.py("headlamp", ngon(84, 8, x, 640), -2150, -2050, True, "Çift yuvarlak far" if x == 430 else "")
    r = c.part("tails", "stop lambaları", TAIL)
    for i in range(3): r.py("tail", [(250+i*180,680),(390+i*180,680),(420+i*180,820),(280+i*180,820)], 2095, 2128, True, "Üçlü eğik stop" if i == 0 else "")
    r.box("rain_light", -60, 60, 2210, 2250, 300, 380)
    m = c.part("metal", "egzoz boruları", METAL)
    for z in (330, 420): m.box("side_pipe", 900, 1000, -680, 640, z-32, z+32, True, "Yan egzoz borusu" if z == 330 else "")
    twin(m, 480, 500, 92, 2040, 2230, t, "İri arka egzoz")
    cockpit(c, 790, 1380, VIOLET, YEL, VIOLET, y=330, hoop=(480, 410, 640))
    tow(c, RED, z=400, x=-660); c.wheels(r=468, w=330, rim_r=280, spokes=5, rim_color=YEL); return c

ALL = [hatch, taxi, van, patrol, muscle]
