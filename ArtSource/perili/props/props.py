"""Perili Kasaba çevresi: 1 simge, 1 yol üstü kemer, 3 büyük, 6 orta, 5 küçük model. mm; yola bakan yüz -Y, taban z = 0. Gece dünyası: pencere, fener ve yüzler doygun parlak renk."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
STONE, STONE2, STONE3, WALL, WALL2, ROOF, IRON = "#8079A6", "#9C95C2", "#5E5786", "#6C4AB6", "#8A6AD0", "#3D3470", "#3A3556"
WOOD, WOOD2, DARKWOOD, EARTH, GRASS, CORE, INK = "#8A5A3C", "#B47A4C", "#5B3A34", "#4B3A55", "#3F7A5A", "#2A1838", "#17142B"
AMBER, ORANGE, GREEN, YELLOW, GHOST, VIOLET, PUMP, PUMP2, LEAF = "#FFB52E", "#FF7A1A", "#8BFF6A", "#FFE23A", "#F1EEFF", "#B48CFF", "#FF8A1F", "#E86A12", "#3FBF4F"
MEDIUM = 1200   # §9: orta modeller büyük sınırını paylaşır

def scaled(unit, r, cx=0, cy=0):
    r, cx, cy = round(r, 2), round(cx, 2), round(cy, 2); return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in unit]
def rough(radii, sx=1, sy=1, ph=0.0):
    n = len(radii); return [(sx*k*math.cos(2*math.pi*(i+ph)/n), sy*k*math.sin(2*math.pi*(i+ph)/n)) for i, k in enumerate(radii)]
ROCK = rough((1, .84, 1.06, .88, 1.03, .9, 1.05, .86)); RIB = rough((1, .87)*8, ph=.5); RIB8 = rough((1, .88)*5, ph=.25)
def lump(p, n, u, r, z0, k, z1, cx=0, cy=0, note=""): p.loft(n, f"xy({z0:g})", scaled(u, r, cx, cy), f"xy({z1:g})", scaled(u, r*k, cx, cy), note=note)
def strut(p, n, a, b, w, d=None, w1=None, note=""):
    """a ile b arasında eğik çubuk; w1 verilirse üstte incelir."""
    d = d or w; k = (w1 or w)/w; q = lambda x, y, s: box2(x-s*w/2, x+s*w/2, y-s*d/2, y+s*d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1], 1), f"xy({b[2]:g})", q(b[0], b[1], k), note=note)
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note=""): p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), note=note)
def ground(c, r, h=120, sx=1, sy=1, col=EARTH, name="soil"): lump(c.part(name, "toprak öbeği", col), name, [(x*sx, y*sy) for x, y in ROCK], r, 0, .82, h, note="Toprak öbeği")
def goth(cx, z0, w, h): return [(cx-w,z0),(cx+w,z0),(cx+w,z0+h*.6),(cx+w*.6,z0+h*.85),(cx,z0+h),(cx-w*.6,z0+h*.85),(cx-w,z0+h*.6)]
def ringz(p, n, r0, r1, z0, z1, k=8, cx=0, cy=0, note=""):
    A, B = ngon(r0, k, cx, cy), ngon(r1, k, cx, cy)
    for i in range(k): j = (i+1) % k; p.pz(n, [A[i], B[i], B[j], A[j]], z0, z1, note=note if i == 0 else "")
def pumpkin(c, name, r, x, y, z, col=PUMP, k=1.0, u=RIB):
    """Dilimli kabak: üç kesik kütle."""
    p = c.part(name, "dilimli kabak", col); lump(p, "low", u, r*.72, z, 1.38, z+r*.5*k, x, y, "Kabağın altı")
    lump(p, "middle", u, r*.9936, z+r*.5*k, .98, z+r*.95*k, x, y); lump(p, "upper", u, r*.9737, z+r*.95*k, .55, z+r*1.42*k, x, y)
def face(p, r, x, y, z, yf, k=1.0, d=300):
    """Kabak yüzü: iki göz, sırıtış; yf ön yüzün y'si."""
    h = r*k; q = lambda a, b: (x+a*r, z+b*h)
    p.py("eye", [q(.16,.88), q(.56,.94), q(.38,1.22)], yf, yf+d, note="Üçgen göz"); p.py("eye", [q(-.38,1.22), q(-.56,.94), q(-.16,.88)], yf, yf+d)
    p.py("grin", [q(-.62,.72), q(-.34,.6), q(-.3,.72), q(-.12,.7), q(-.08,.56), q(.12,.56), q(.16,.7), q(.32,.72), q(.36,.6), q(.62,.72), q(.4,.36), q(.14,.28), q(.1,.4), q(-.1,.4), q(-.14,.28), q(-.4,.36)], yf, yf+d, note="Dişli sırıtış")

def clocktower():
    c = Prop("clocktower", "Saat kulesi", HERO, "break")   # simge ve büyük olay: katlar ayrı kütle, çöker
    s = c.part("steps", "taş basamaklar", STONE3); s.taper("plinth", (-3900,3900,-3900,3900), 0, (-3600,3600,-3600,3600), 700, "Kaide"); s.box("stair", -1500, 1500, -4900, -3500, 0, 350, note="Basamak"); s.box("stair", -1300, 1300, -4300, -3500, 300, 650)
    # eğri yığılmış katlar: (z0, z1, yarı alt, yarı üst, x kayması)
    F = ((650, 4700, 3000, 2750, 0), (4900, 8700, 2600, 2450, 180), (8900, 12300, 2400, 2300, 60)); names = ("ground", "middle", "upper")
    for (z0, z1, a, b, dx), n, col in zip(F, names, (STONE, WALL, STONE)):
        c.part(n+"_core", "koyu iç", CORE).box("core", dx-a+500, dx+a-500, -a+500, a-500, z0-150, z1+150, note="Kırılınca görünen koyu iç")
        p = c.part(n, "kule katı", col); p.taper("storey", (dx-a,dx+a,-a,a), z0, (dx-b,dx+b,-b,b), z1, "Eğri kat")
        q = c.part(n+"_band", "taş silme", STONE2); q.box("cornice", dx-b-250, dx+b+250, -b-250, b+250, z1-120, z1+260, note="Taş silme")
        for sx in (-1, 1): q.box("corner", *sorted((dx+sx*(b-250), dx+sx*(a+120))), -a-120, -b+250, z0+100, z1, note="Köşe taşı" if sx < 0 else "")
    d = c.part("door", "kule kapısı", DARKWOOD); d.py("door", goth(0, 700, 850, 2900), -3150, -2700, note="Sivri kemerli kapı")
    w = c.part("windows", "ışıklı pencereler", ORANGE)
    w.py("window", goth(-1100, 5700, 420, 1900), -2680, -2350, note="Sıcak ışıklı pencere"); w.py("window", goth(1400, 6200, 420, 1700), -2680, -2350)
    w.py("window", goth(180, 5700, 480, 1900), 2350, 2680); w.py("fanlight", ngon(420, 8, 0, 4150), -2950, -2600, note="Kapı üstü ışığı")
    for x0, x1 in ((-2560, -2200), (2560, 2900)): w.px("side_window", goth(0, 5700, 480, 1900), x0, x1, note="Yan pencere" if x0 < 0 else "")
    for x in (-1050, 60, 1170): w.py("window", goth(x, 9700, 330, 1700), -2480, -2150, note="Üçlü pencere" if x < 0 else "")
    w.py("window", goth(60, 9700, 420, 1700), 2150, 2480)
    x = c.part("buttress", "payandalar", STONE3)
    for sx in (-1, 1):
        for y in (-1900, 1900): x.py("buttress", [(sx*2700,600),(sx*4000,600),(sx*3900,1700),(sx*2700,4300)][::sx], y-350, y+350, note="Eğik payanda" if sx < 0 and y < 0 else "")
    gg = c.part("gargoyles", "köşe yarasaları", VIOLET)
    for sx in (-1, 1): gg.py("perched", [(60+sx*a_, 12750+b_) for a_, b_ in ((2600,0),(3100,-150),(4300,650),(3700,500),(3500,900),(3150,600),(2950,1000),(2600,700))][::sx], -2950, -2650, note="Tünemiş yarasa" if sx < 0 else "")
    # saat katı
    X, ZC, R = 60, 14900, 2250
    c.part("clock_core", "koyu iç", CORE).box("core", X-2000, X+2000, -2000, 2000, 12300, 17300, note="Saat odasının içi")
    k = c.part("clock_room", "saat odası", WALL2); k.box("room", X-2850, X+2850, -2650, 2650, 12450, 17200, note="Taşan saat odası")
    r = c.part("clock_rim", "saat çerçeveleri", STONE2); g = c.part("dial", "parlak kadran", GREEN); m = c.part("marks", "saat çizgileri", INK)
    r.py("rim", ngon(R+250, 12, X, ZC), -2850, -2550, note="Kadran çerçevesi"); g.py("dial", ngon(R, 12, X, ZC), -2930, -2700, note="Parlayan kadran")
    r.py("rim", ngon(R+250, 12, X, ZC), 2550, 2850); g.py("dial", ngon(R, 12, X, ZC), 2700, 2930)
    for a, b in ((-2930, -2700), (2820, 3050)): g.px("side_dial", ngon(1700, 12, 0, ZC), min(a,b), max(a,b), note="Yan kadran" if a < 0 else "")
    for a in (0, 90, 180, 270):
        x, z = X+1850*math.cos(math.radians(a)), ZC+1850*math.sin(math.radians(a)); u, v = (240, 100) if a % 180 == 0 else (100, 240)
        m.py("mark", [(x-u,z-v),(x+u,z-v),(x+u,z+v),(x-u,z+v)], -2980, -2850, note="Saat çizgisi" if a == 0 else "")
    h1 = c.part("minute", "yelkovan", INK); h1.py("minute", [(X-90,ZC-350),(X+90,ZC-350),(X+130,ZC+1100),(X,ZC+1700),(X-130,ZC+1100)], -3080, -2990, note="Yelkovan")
    h2 = c.part("hour", "akrep", INK); h2.py("hour", [(X-200,ZC-200),(X+100,ZC-260),(X+1020,ZC+480),(X+1150,ZC+800),(X+820,ZC+700)], -3180, -3090, note="Akrep"); h2.py("pin", ngon(220, 6, X, ZC), -3240, -2900, note="Göbek")
    c.move("minute_hand", ["minute"], "spin", (X, -3030, ZC), (0, -1, 0), 40); c.move("hour_hand", ["hour"], "spin", (X, -3130, ZC), (0, -1, 0), -14)
    # çan köşkü
    b = c.part("belfry", "çan köşkü", STONE); b.box("belfry_floor", X-2900, X+2900, -2900, 2900, 17000, 17450, note="Köşk döşemesi")
    for sx in (-1, 1):
        for sy in (-1, 1): b.box("belfry_post", X+sx*2100-350, X+sx*2100+350, sy*2100-350, sy*2100+350, 17350, 20350, note="Köşk dikmesi" if sx < 0 and sy < 0 else "")
    b.box("belfry_top", X-2700, X+2700, -2700, 2700, 20250, 20700, note="Üst kiriş")
    be = c.part("bell", "sallanan çan", AMBER); be.cone("bell_mouth", 1150, 18000, 850, 18400, 8, X, 0, "Çanın ağzı"); be.cone("bell_body", 850, 18400, 620, 19500, 8, X, 0); be.cone("bell_crown", 620, 19500, 250, 19850, 8, X, 0); be.cyl("bell_rod", 110, 19700, 20200, 6, X, 0, note="Askı")
    be.cyl("clapper", 220, 18030, 18100, 6, X, 0, note="Tokmak"); c.move("bell", ["bell"], "swing", (X, 0, 20150), (0, 1, 0), 18, .7)
    t = c.part("roof", "sivri çatı", ROOF); t.taper("eave", (X-3200,X+3200,-3200,3200), 20600, (X-2300,X+2300,-2300,2300), 21900, "Geniş saçak")
    t2 = c.part("spire", "eğri külah", ROOF); t2.taper("spire_low", (X-2300,X+2300,-2300,2300), 21900, (X-900,X+1300,-1100,1100), 25400, "Eğri külah")
    t3 = c.part("spire_tip", "külah ucu", WALL); t3.taper("spire_top", (X-900,X+1300,-1100,1100), 25400, (X+900,X+1100,-100,100), 28600, "Yana kıvrık uç")
    o = c.part("roof_lamps", "çatı pencereleri", AMBER); o.py("dormer_glow", goth(X+80, 22500, 450, 1500), -2450, -1500, note="Çatı penceresi")
    v = c.part("vane", "yarasa rüzgârgülü", VIOLET); q = [(0,0),(250,250),(420,180),(700,520),(1300,700),(1050,300),(700,-50),(350,-60),(0,-350)]; q += [(-x, z) for x, z in q[-2:0:-1]]
    v.py("bat_vane", [(X+1000+x, 29300+z) for x, z in q], -60, 60, note="Yarasa biçimli rüzgârgülü"); v.box("vane_rod", X+940, X+1060, -61, 61, 28300, 29100, note="Mil")
    fl = c.part("flock", "kulenin çevresinde dönen yarasalar", "#C46BFF"); q2 = [(0,-120),(300,260),(520,180),(900,620),(1500,760),(1150,250),(750,-100),(400,-120),(0,-450)]; q2 += [(-a_, b_) for a_, b_ in q2[-2:0:-1]]
    for x, y, z in ((0, -5200, 18700), (0, 5200, 20600)): fl.py("flying_bat", [(X+x+a_, z+b_) for a_, b_ in q2], y-60, y+60, note="Uçan yarasa" if y < 0 else "")
    fl.px("flying_bat", [(a_, 22300+b_) for a_, b_ in q2], X+4600, X+4720)
    c.move("flock", ["flock"], "spin", (X, 0, 19000), (0, 0, 1), 28)
    c.move("vane", ["vane"], "swing", (X+1000, 0, 28500), (0, 0, 1), 50, .4); return c

def gravearch():
    c = Prop("gravearch", "Mezar kapısı kemeri", BIG, "solid")   # iç açıklık 14,8 m; |x| = 7 m'de 7,2 m yükseklik
    for sx, S in ((-1, "l"), (1, "r")):
        p = c.part("pier_"+S, "taş ayak", STONE); P0 = sx*8600; p.box("pier", P0-1000, P0+1000, -1000, 1000, 700, 7100, note="Taş ayak")
        b = c.part("base_"+S, "ayak kaidesi", STONE3); b.taper("pier_base", (P0-1190,P0+1190,-1500,1500), 0, (P0-1100,P0+1100,-1200,1200), 900, "Kaide")
        t = c.part("cap_"+S, "ayak başlığı", STONE2); t.box("pier_cap", P0-1190, P0+1190, -1300, 1300, 7000, 7450, note="Başlık"); t.taper("cap_top", (P0-1000,P0+1000,-1000,1000), 7440, (P0-350,P0+350,-350,350), 8500, "Piramit tepe")
        pumpkin(c, "topper_"+S, 1150, P0, 0, 8000, u=RIB8)
    f = c.part("topper_face", "kabak yüzleri", YELLOW)
    for x in (-8600, 8600): face(f, 1150, x, 0, 8000, -1190, d=600)
    a = c.part("arch", "demir kemer", "#4B3F8C"); f2 = lambda r, i, n=6: (r*7700*math.cos(math.pi*i/n), 6900+(r*3300 if r < 1.1 else r*3300+150)*math.sin(math.pi*i/n))
    a.py("arch_low", [f2(1.045, i) for i in range(7)]+[f2(.97, i) for i in range(6, -1, -1)], -160, 160, note="Alt demir yay"); a.py("arch_top", [f2(1.29, i) for i in range(7)]+[f2(1.22, i) for i in range(6, -1, -1)], -160, 160, note="Üst demir yay")
    ab = c.part("arch_bars", "kemer dikmeleri", IRON)
    for i in range(1, 6):
        (x0, z0), (x1, z1) = f2(1.0, i), f2(1.25, i); u = 130; ab.py("arch_bar", [(x0-u,z0),(x0+u,z0),(x1+u,z1),(x1-u,z1)], -90, 90, note="Dikme" if i == 1 else "")
    g = c.part("sign", "parlak ay", GREEN); g.py("moon", [(300+1500*math.cos(math.radians(k)), 12900+1500*math.sin(math.radians(k))) for k in range(60, 301, 40)]+[(700+1050*math.cos(math.radians(k)), 12900+1130*math.sin(math.radians(k))) for k in range(270, 89, -45)], -240, 240, note="Tepede hilal")
    m = c.part("moon_leg", "hilal ayağı", IRON); m.box("moon_leg", -350, 150, -120, 120, 10800, 11600, note="Hilal ayağı")
    bt = c.part("bats", "yarasalar", VIOLET); q = [(0,-60),(200,200),(600,420),(1150,560),(700,0),(0,-320)]; q += [(-x, z) for x, z in q[-2:0:-1]]
    for x, z in ((-3300, 11700), (3300, 11700)): bt.py("bat", [(x+a_, z+b_) for a_, b_ in q], -80, 80, note="Yarasa" if x < 0 else "")
    for x in (-3300, 3300): m.box("bat_leg", x-60, x+60, -60, 60, 10300, 11600, note="Yarasa mili")
    l = c.part("lantern_glow", "asılı fenerler", ORANGE); h = c.part("lantern", "fener kafesi", IRON)
    for x in (-3000, 3000): l.cone("lantern_light", 260, 8250, 340, 8950, 5, x, 0, "Turuncu ışık" if x < 0 else ""); h.cone("lantern_cap", 430, 8930, 100, 9250, 5, x, 0, "Fener şapkası" if x < 0 else ""); h.cyl("chain", 50, 9200, 9950, 4, x, 0, note="Zincir"); h.box("lantern_base", x-300, x+300, -300, 300, 8150, 8270)
    c.move("lanterns", ["lantern_glow", "lantern"], "swing", (0, 0, 9900), (1, 0, 0), 13, .8)
    d = c.part("gate", "açık demir kapı kanadı", IRON); db = c.part("gate_bars", "kanat çubukları", IRON)
    for sx in (-1, 1):
        x = sx*7520; o = lambda y0, y1, z0, z1, nt="": d.box("gate", x-60, x+60, y0, y1, z0, z1, note=nt)
        o(1000, 4000, 500, 680, "Ardına kadar açık kanat" if sx < 0 else ""); o(1000, 4000, 3200, 3380)
        for y in (1500, 2550, 3600): db.box("gate_bar", x-45, x+45, y-55, y+55, 200, 4300, note="Kanat çubuğu" if y == 1500 and sx < 0 else "")
    return c

def house():
    c = Prop("house", "Eğri ev", BIG, "break")
    c.part("core_low", "koyu iç", CORE).box("core", -2700, 2700, -2200, 2200, 200, 4300, note="Alt katın içi")
    c.part("core_up", "sıcak iç", "#7A2E1E").taper("core", (-2800,2800,-2300,2300), 4500, (-2300,3300,-2300,2300), 8000, "Üst katın içi")
    p = c.part("ground", "alt kat", WALL); p.taper("ground", (-3300,3300,-2800,2800), 0, (-3100,3400,-2800,2800), 4200, "Alt kat")
    u = c.part("upper", "taşan üst kat", WALL2); u.taper("upper", (-3700,3700,-3200,3200), 4350, (-3100,4300,-3100,3100), 8000, "Yana yatık üst kat")
    b = c.part("beams", "koyu kirişler", ROOF); b.box("beam", -3850, 3850, -3350, 3350, 4150, 4500, note="Kat kirişi")
    r = c.part("roof", "eğri çatı", ROOF); r.py("roof", [(-3900,7800),(5000,7950),(3100,9900),(2500,13200),(1300,12900),(-900,10300)], -3700, 3500, note="Bükük sivri çatı")
    t = c.part("tower", "köşe kulesi", WALL); t.cone("tower", 1250, 3300, 1350, 9500, 8, -3700, -2500, "Köşe kulesi"); t.cone("tower_foot", 350, 2300, 1250, 3320, 8, -3700, -2500)
    k = c.part("tower_roof", "kule külahı", "#4B3F8C"); k.cone("tower_eave", 1850, 9400, 1100, 10600, 8, -3700, -2500, "Külah"); k.loft("tower_tip", "xy(10600)", ngon(1100, 8, -3700, -2500), "xy(13600)", ngon(90, 8, -4300, -2500), note="Eğri uç")
    w = c.part("windows", "ışıklı pencereler", ORANGE)
    w.py("window", goth(1900, 1300, 620, 1900), -2920, -2500, note="Alt pencere")
    w.py("window", [(300,5300),(1500,5450),(1600,7050),(420,6900)], -3330, -2900, note="Yamuk üst pencere"); w.py("window", [(2400,5500),(3400,5350),(3560,6950),(2560,7050)], -3330, -2900)
    w.py("attic", ngon(560, 8, 1500, 9900), -3830, -3400, note="Çatı penceresi")
    w.px("side_window", goth(0, 5400, 600, 1700), 3500, 4150, note="Yan pencere"); w.py("back_window", goth(0, 5400, 700, 1700), 2900, 3330)
    g = c.part("green_window", "yeşil ışıklı kule penceresi", GREEN); g.py("tower_window", goth(-3700, 6700, 450, 1900), -3900, -3200, note="Kulede yeşil ışık")
    x = c.part("muntins", "pencere çıtaları", INK); x.box("muntin", 880, 980, -3370, -3200, 5300, 7050, note="Çıta"); x.box("muntin", 2940, 3040, -3370, -3200, 5350, 7050); x.box("muntin", 1850, 1950, -2960, -2800, 1300, 3150)
    d = c.part("door", "kapı", DARKWOOD); d.py("door", goth(-900, 300, 750, 2700), -2960, -2500, note="Sivri kapı"); s = c.part("porch", "basamak ve sundurma", WOOD)
    s.box("step", -2000, 200, -4000, -2700, 0, 300, note="Basamak"); s.px("porch_roof", [(-4100,3150),(-4100,3350),(-2700,3950),(-2700,3700)], -2100, 300, note="Sundurma"); s.box("porch_post", -1950, -1750, -3950, -3750, 250, 3300, note="Direk"); s.box("porch_post", -50, 150, -3950, -3750, 250, 3300)
    h = c.part("shutter", "sallanan kepenk", LEAF); h.py("shutter", [(1650,5350),(2250,5450),(2330,7050),(1750,7150)], -3420, -3310, note="Gevşek kepenk"); c.move("shutter", ["shutter"], "swing", (2000, -3360, 7100), (0, 1, 0), 9, .9)
    q = c.part("chimney", "eğri baca", STONE); strut(q, "chimney", (3400, 1500, 8600), (3900, 1500, 12400), 900, 900, note="Eğri baca"); q.box("chimney_cap", 3300, 4500, 900, 2100, 12300, 12700, note="Baca başlığı"); return c

def crypt():
    c = Prop("crypt", "Mozole", BIG, "break")
    s = c.part("base_steps", "basamaklar", STONE3); s.box("plinth", -4400, 4400, -3600, 3600, 0, 450, note="Alt basamak"); s.box("plinth", -4000, 4000, -3200, 3200, 400, 850)
    c.part("core", "koyu iç", CORE).box("core", -2700, 2700, -1700, 2300, 850, 5300, note="Karanlık oda")
    w = c.part("walls", "taş duvarlar", STONE); w.box("wall_side", 2500, 3300, -1900, 2700, 850, 5400, True, "Yan duvar"); w.box("wall_back", -2700, 2700, 2100, 2700, 850, 5400, note="Arka duvar"); w.box("wall_front", 1200, 2700, -1900, -1400, 850, 5400, True, "Ön duvar")
    g = c.part("glow", "içeriden gelen yeşil ışık", GREEN); g.box("glow", -1250, 1250, -1780, -1500, 900, 4700, note="İçeriden yeşil ışık")
    d = c.part("slab", "aralanan taş kapı", STONE2); d.box("slab", -1300, 250, -2250, -1950, 850, 4500, note="Kayan taş kapı"); d.py("emblem", ngon(380, 6, -350, 3100), -2330, -2150, note="Kabartma")
    c.move("slab", ["slab"], "slide", (0, 0, 850), (1, 0, 0), 250, .25)
    e = c.part("eyes", "içeriden bakan gözler", "#FF3B6B"); e.py("eye", ngon(170, 6, 560, 3500), -1900, -1700, note="Kırmızı göz"); e.py("eye", ngon(170, 6, 980, 3500), -1900, -1700)
    p = c.part("columns", "sütunlar", STONE2)
    for x in (-3000, -1700, 1700, 3000): p.cyl("column", 340, 850, 5300, 8, x, -2700, note="Sütun" if x < -2000 else ""); p.box("column_foot", x-450, x+450, -3150, -2250, 800, 1150)
    l = c.part("lintel", "üst kiriş", STONE3); l.box("lintel", -3800, 3800, -3200, 3000, 5300, 6000, note="Üst kiriş")
    r = c.part("pediment", "üçgen alınlık", ROOF); r.py("pediment", [(-4100,5950),(4100,5950),(0,8600)], -3400, 3200, note="Beşik çatı")
    m = c.part("skull_moon", "alınlıkta parlak ay", YELLOW); m.py("moon", ngon(620, 10, 0, 6850), -3500, -3200, note="Parlak ay")
    t = c.part("urns", "köşe vazoları", STONE2)
    for x in (-3500, 3500): t.cone("urn", 250, 5950, 480, 7000, 6, x, -2800, "Taş vazo" if x < 0 else ""); t.cone("urn_top", 480, 7000, 200, 7350, 6, x, -2800)
    f = c.part("urn_fire", "yeşil alevler", GREEN)
    for x in (-3500, 3500): f.cone("urn_fire", 330, 7250, 40, 8300, 6, x, -2800, "Yeşil alev" if x < 0 else "")
    c.move("fires", ["urn_fire"], "pulse", (0, -2800, 7300), (0, 0, 1), .2, 3.5); return c

def deadtree():
    c = Prop("deadtree", "Kuru ağaç", BIG, "topple"); B = "#6A4A6E"; B2 = "#543A5C"
    ground(c, 2500, 180, col=EARTH); u = rough((1, .8, 1.08, .84, 1, .86), ph=.2)
    r = c.part("roots", "kökler", B2)
    for a in (20, 100, 170, 235, 310): x, y = 1950*math.cos(math.radians(a)), 1950*math.sin(math.radians(a)); r.loft("root", "xy(40)", ngon(330, 5, x, y), "xy(1500)", ngon(260, 5, x*.25, y*.25), note="Kök" if a == 20 else "")
    t = c.part("trunk", "bükük gövde", B); t.loft("trunk", "xy(100)", scaled(u, 1400), "xy(3400)", scaled(u, 1050, 250, 0), note="Kalın gövde"); t.loft("trunk", "xy(3400)", scaled(u, 1050, 250, 0), "xy(6200)", scaled(u, 720, -250, 0))
    f = c.part("hollow", "kovukta ışıklı yüz", ORANGE); f.py("eye", [(-520,3050),(80,2700),(60,3250)], -1300, -300, note="Kovuk göz"); f.py("eye", [(420,2700),(1020,3050),(440,3250)], -1300, -300); f.py("howl", [(-220,1400),(220,1150),(620,1400),(700,2000),(230,2400),(-280,2000)], -1420, -300, note="Uluyan ağız")
    def limb(p, n, pts, nt):
        for i, ((x, y, z, w), (X, Y, Z, W)) in enumerate(zip(pts, pts[1:])): p.loft(n, f"xy({z})", ngon(w*1.35, 5, x, y), f"xy({Z})", ngon(W*1.35, 5, X, Y), note=nt if i == 0 else "")
    b = c.part("limb_a", "sol dal", B); limb(b, "limb", ((-250,0,5600,420),(-1700,100,7000,320),(-2900,100,7500,240),(-3300,100,9300,60)), "Sol dal"); limb(b, "twig", ((-1700,100,6900,220),(-1500,300,8900,150),(-2100,300,10300,40)), "Sürgün")
    d = c.part("limb_b", "sağ dal", B); limb(d, "limb", ((-150,0,5500,420),(1300,-200,6900,320),(2700,-200,7400,250),(3500,-200,8900,60)), "Sağ dal"); limb(d, "twig", ((1300,-200,6800,230),(1200,-100,9000,160),(2000,-100,10900,40)), "Sürgün")
    m = c.part("limb_c", "tepe dalı", B); limb(m, "limb", ((-250,0,6000,480),(200,200,8600,300),(-500,200,11600,50)), "Tepe dalı")
    o = c.part("owl", "baykuş", VIOLET); o.cone("owl", 330, 7450, 420, 7950, 6, 2550, -200, "Baykuş"); o.cone("owl_head", 420, 7950, 330, 8450, 6, 2550, -200)
    for q in (-1, 1): o.loft("owl_ear", "xy(8400)", ngon(120, 4, 2550+q*200, -200), "xy(8700)", ngon(20, 4, 2550+q*260, -200))
    e = c.part("owl_eyes", "baykuş gözleri", YELLOW)
    for q in (-1, 1): e.py("owl_eye", ngon(140, 6, 2550+q*165, 8150), -660, -400, note="Sarı göz" if q < 0 else "")
    s = c.part("swing", "ipte salıncak", WOOD2); s.box("seat", -3250, -2150, -150, 250, 3600, 3760, note="Salıncak tahtası")
    for x in (-3150, -2310): s.box("rope", x, x+60, 20, 80, 3700, 7400, note="İp" if x < -3000 else "")
    c.move("swing", ["swing"], "swing", (-2700, 50, 7350), (1, 0, 0), 20, .45); return c

def well():
    c = Prop("well", "Kuyu", MEDIUM, "break")
    ground(c, 2000, 120); A = c.part("ring_a", "taş halka", STONE); B = c.part("ring_b", "taş halka üstü", STONE2)
    ringz(A, "stone", 950, 1500, 60, 750, 8, note="Alt taş sıra"); I, O = ngon(950, 8, ph=0), ngon(1560, 8, ph=0)
    for i in range(8): j = (i+1) % 8; B.pz("stone", [I[i], O[i], O[j], I[j]], 740, 1350, note="Üst taş sıra" if i == 0 else "")
    g = c.part("glow", "kuyudan yükselen ışık", GREEN); g.cyl("glow", 990, 80, 1150, 8, note="Yeşil parlayan su")
    p = c.part("posts", "ahşap direkler", WOOD); p.box("post", 1150, 1400, -125, 125, 1200, 4000, True, "Direk"); p.box("beam", -1500, 1500, -90, 90, 3650, 3850, note="Kiriş")
    r = c.part("roof_l", "çatı sol", ROOF); r.px("roof_slab", [(-1500,3700),(-1500,3900),(60,5250),(60,4950)], -1900, 1800, note="Çatı kanadı"); q = c.part("roof_r", "çatı sağ", WALL); q.px("roof_slab", [(1500,3700),(1500,3900),(-60,5270),(-60,4970)], -1800, 1900, note="Çatı kanadı")
    k = c.part("rope", "ip", AMBER); k.px("drum", ngon(230, 6, 0, 3750), -450, 450, note="İp makarası"); k.box("rope", -40, 40, -40, 40, 2350, 3700, note="İp")
    b = c.part("bucket", "kova", WOOD2); b.cone("bucket", 330, 1650, 440, 2350, 8, note="Kova"); s = c.part("slime", "kovadan taşan yeşil", GREEN); s.cyl("slime", 380, 2300, 2420, 8, note="Parlak su"); s.box("drip", -120, 90, -470, -330, 1800, 2380, note="Damla")
    c.move("bucket", ["rope", "bucket", "slime"], "swing", (0, 0, 3750), (1, 0, 0), 10, .7); return c

def cauldron():
    c = Prop("cauldron", "Kazan", MEDIUM, "burst")
    ground(c, 2100, 100); s = c.part("stones", "ocak taşları", STONE)
    for i in range(7): a = 2*math.pi*(i+.5)/7; lump(s, "stone", rough((1,.8,1.05,.85,1)), 380+40*(i % 2), 40, .7, 480, 1500*math.cos(a), 1500*math.sin(a), "Ocak taşı" if i == 0 else "")
    l = c.part("logs", "odunlar", WOOD); l.px("log", ngon(170, 6, -350, 250), -1000, 1000, note="Odun"); l.px("log", ngon(170, 6, 350, 250), -1000, 1000)
    f = c.part("fire", "ateş", ORANGE); g = c.part("fire_in", "alevin içi", YELLOW)
    for x, y, h in ((-650, -450, 1500), (0, -700, 1250), (650, -400, 1600), (-500, 550, 1500), (550, 600, 1400)): f.cone("flame", 330, 150, 40, h, 5, x, y, "Alev" if x == -650 else "")
    g.cone("flame_in", 210, 160, 30, 850, 5, -350, -1000, "Parlak alev"); g.cone("flame_in", 210, 160, 30, 900, 5, 380, -980)
    c.move("fire", ["fire", "fire_in"], "pulse", (0, 0, 100), (0, 0, 1), .18, 4)
    p = c.part("pot", "kara kazan", "#4A4470"); p.cone("pot_low", 700, 900, 1400, 1500, 10, note="Kazan gövdesi"); p.cone("pot_mid", 1400, 1500, 1450, 2100, 10); p.cone("pot_top", 1450, 2100, 1150, 2600, 10)
    r = c.part("pot_rim", "kazan ağzı", STONE2); ringz(r, "rim", 1080, 1420, 2550, 2780, 10, note="Kalın ağız")
    q = c.part("legs", "kazan ayakları", IRON)
    for a in (30, 150, 270): x, y = math.cos(math.radians(a)), math.sin(math.radians(a)); strut(q, "leg", (1250*x, 1250*y, 0), (950*x, 950*y, 1500), 240, note="Ayak" if a == 30 else "")
    b = c.part("brew", "yeşil iksir", GREEN); b.cyl("brew", 1130, 2300, 2700, 10, note="Fokurdayan iksir"); b.box("drip", -650, -350, -1480, -1100, 1900, 2800, note="Taşan damla"); b.box("drip", 300, 500, -1480, -1100, 2200, 2800)
    v = c.part("bubbles", "köpükler", "#C9FF8F")
    for x, y, z, R in ((-450, 100, 2650, 330), (350, -300, 2680, 420), (300, 500, 2650, 280), (-150, -550, 2650, 230)): v.cone("bubble", R*.8, z, R, z+R*.6, 6, x, y, "Köpük" if x == -450 else ""); v.cone("bubble_top", R, z+R*.6, R*.45, z+R*1.35, 6, x, y)
    c.move("bubbles", ["bubbles"], "slide", (0, 0, 2700), (0, 0, 1), 110, 1.1); return c

def bell():
    c = Prop("bell", "Çan", MEDIUM, "break")
    b = c.part("plinth", "taş kaide", STONE3); b.taper("plinth", (-2300,2300,-1200,1200), 0, (-2100,2100,-1000,1000), 500, "Taş kaide")
    for sx, S in ((-1, "l"), (1, "r")):
        p = c.part("post_"+S, "ahşap ayak", WOOD); strut(p, "leg", (sx*1700, -800, 450), (sx*1500, -120, 4700), 330, note="Eğik ayak"); strut(p, "leg", (sx*1700, 800, 450), (sx*1500, 120, 4700), 330); p.box("tie", sx*1610-140, sx*1610+140, -650, 650, 1700, 1950, note="Bağlantı")
    t = c.part("beam", "üst kiriş", WOOD2); t.box("beam", -2300, 2300, -220, 220, 4500, 4950, note="Kiriş")
    r = c.part("roof", "küçük çatı", ROOF); r.px("roof", [(-1200,4900),(1200,4900),(0,6400)], -2500, 2500, note="Beşik çatı")
    m = c.part("bell", "tunç çan", AMBER); m.cone("bell_mouth", 1100, 1750, 820, 2100, 10, note="Çanın ağzı"); m.cone("bell_body", 820, 2100, 640, 3300, 10); m.cone("bell_crown", 640, 3300, 250, 3750, 10); m.cyl("bell_ring", 130, 3700, 4600, 6, note="Askı")
    n = c.part("bell_band", "çan kuşağı", ORANGE); n.cone("band", 830, 2250, 800, 2450, 10, note="Kuşak"); k = c.part("clapper", "tokmak", IRON); k.cyl("clapper", 220, 1450, 1850, 6, note="Tokmak"); k.cyl("clapper_rod", 60, 1800, 2200, 5)
    g = c.part("bell_face", "çandaki yüz", INK); g.py("eye", [(120,2850),(420,2950),(380,3130),(140,3050)], -800, -500, note="Kızgın göz"); g.py("eye", [(-380,3130),(-420,2950),(-120,2850),(-140,3050)], -800, -500)
    c.move("bell", ["bell", "bell_band", "clapper", "bell_face"], "swing", (0, 0, 4650), (1, 0, 0), 16, .7)
    l = c.part("lantern", "yeşil mumlar", GREEN)
    for x in (-2050, 2050): l.cone("candle_flame", 150, 480, 190, 900, 6, x, -900, "Yeşil fener" if x < 0 else ""); l.cone("candle_tip", 190, 900, 30, 1350, 6, x, -900)
    return c

def scarecrow():
    c = Prop("scarecrow", "Korkuluk", MEDIUM, "topple")
    ground(c, 1100, 200, col="#5A4630"); w = c.part("pole", "ahşap direk", WOOD); w.box("pole", -110, 110, -110, 110, 60, 3100, note="Direk"); w.box("cross", -1800, 1800, -90, 90, 2500, 2680, note="Kollar")
    p = c.part("coat", "yamalı ceket", "#8A3FA8"); p.taper("coat", (-750,750,-380,380), 1250, (-520,520,-300,300), 2750, "Yamalı ceket"); p.loft("sleeve", "yz(-1550)", box2(-260,260,2300,2850), "yz(1550)", box2(-260,260,2300,2850), note="Geniş kollar")
    for x in (-600, -200, 200, 600): p.py("rag", [(x-190,1300),(x+190,1300),(x+40,850)], -300, 300, note="Yırtık etek" if x == -600 else "")
    q = c.part("patch", "turuncu yama", ORANGE); q.box("patch", 80, 400, -420, -250, 1500, 1850, note="Yama"); q.box("patch", -330, -130, -400, -230, 2100, 2320)
    s = c.part("straw", "saman", "#FFD35A")
    for sx in (-1, 1): s.px("straw_hand", [(-200,2350),(200,2350),(330,2250),(330,2900),(200,2800),(-200,2800),(-330,2900),(-330,2250)], *sorted((sx*1500, sx*1880)), note="Saman eller" if sx < 0 else "")
    s.cone("collar", 480, 2700, 330, 2900, 8, note="Saman yaka")
    pumpkin(c, "head", 620, 0, 0, 2820, k=1.0); f = c.part("head_face", "ışıklı yüz", YELLOW); face(f, 620, 0, 0, 2820, -640, d=330)
    h = c.part("hat", "sivri şapka", "#4B3F8C"); h.cone("brim", 850, 3640, 800, 3740, 8, note="Geniş kenar"); h.cone("hat_low", 480, 3730, 300, 4300, 8, note="Şapka"); h.loft("hat_tip", "xy(4300)", ngon(300, 8), "xy(4950)", ngon(40, 8, 300, 150), note="Kıvrık uç"); n = c.part("hat_band", "şapka kuşağı", GREEN); n.cone("hat_band", 500, 3730, 470, 3880, 8, note="Kuşak")
    k = c.part("crow", "karga", "#3A3570"); k.px("crow", [(-330,2820),(-120,2700),(200,2700),(420,2860),(620,2900),(330,3000),(60,3130),(-60,3260),(-260,3260),(-330,3130)], 1080, 1330, note="Kolda karga"); y = c.part("crow_beak", "karga gagası ve gözü", AMBER); y.px("beak", [(-300,3100),(-560,3120),(-300,3220)], 1150, 1260, note="Gaga"); y.box("crow_eye", 1060, 1350, -200, -130, 3140, 3200, note="Göz")
    c.move("sway", ["head", "head_face", "hat", "hat_band"], "swing", (0, 0, 2850), (0, 1, 0), 9, .8); return c

def coffincart():
    c = Prop("coffincart", "Tabut arabası", MEDIUM, "break")
    b = c.part("bed", "araba kasası", WOOD); b.box("bed", -1000, 1000, -2000, 2000, 1000, 1220, note="Araba kasası"); b.box("side_rail", 900, 1040, -2050, 2050, 1180, 1500, True, "Kenarlık"); b.box("axle", -1250, 1250, -1330, -1170, 680, 850, note="Dingil"); b.box("axle", -1250, 1250, 1170, 1330, 680, 850); b.box("axle_leg", 300, 500, -1330, -1170, 800, 1050, True); b.box("axle_leg", 300, 500, 1170, 1330, 800, 1050, True)
    s = c.part("shaft", "çeki oku", WOOD2); s.px("shaft", [(-1900,980),(-1900,1120),(-3400,300),(-3400,160)], -100, 100, note="Çeki oku"); s.box("shaft_foot", -420, 420, -3430, -3300, 0, 330, note="Ok başı")
    t = c.part("wheels", "çemberler", IRON); k = c.part("spokes", "tekerlek kolları", AMBER)
    for sx in (-1, 1):
        for y in (-1250, 1250):
            x0, x1 = sorted((sx*1130, sx*1290)); f = lambda R, i: (y+R*math.cos(math.pi*(i+.5)/5), 803+R*math.sin(math.pi*(i+.5)/5))
            for h in (0, 5): t.px("tyre", [f(803, i) for i in range(h, h+6)]+[f(620, i) for i in range(h+5, h-1, -1)], x0, x1, note="Tekerlek çemberi" if sx < 0 and y < 0 and h == 0 else "")
            for a in (0, 60, 120): r = math.radians(a); u, v = 670*math.cos(r), 670*math.sin(r); m, n = 55*math.sin(r), 55*math.cos(r); k.px("spoke", [(y-u-m,803-v+n),(y-u+m,803-v-n),(y+u+m,803+v-n),(y+u-m,803+v+n)], x0+30, x1-30, note="Tekerlek kolu" if sx < 0 and y < 0 and a == 0 else "")
    C = lambda q: [(-420*q,-1700*q),(420*q,-1700*q),(720*q,-500*q),(460*q,1700*q),(-460*q,1700*q),(-720*q,-500*q)]
    p = c.part("coffin", "tabut", "#7A46B8"); p.pz("coffin", C(1), 1200, 1950, note="Mor tabut"); g = c.part("lining", "yeşil iç ışık", GREEN); g.pz("lining", C(.9), 1850, 2010, note="İçeriden yeşil ışık")
    d = c.part("lid", "aralık kapak", "#8F5AD0"); d.px("lid", [(-1780,2010),(-1780,2150),(1780,2720),(1780,2560)], -900, 900, note="Aralık kapak"); d.inside("coffin_plan", "xy", C(1.05), "Tabut biçimi")
    e = c.part("lid_mark", "kapaktaki hilal", YELLOW); e.box("mark", -90, 90, -900, 500, 2260, 2560, note="Kapak süsü")
    c.move("lid", ["lid", "lid_mark"], "hinge", (0, -1780, 2050), (1, 0, 0), 55, 1, "hit")
    l = c.part("lantern_glow", "fener ışığı", ORANGE); i = c.part("lantern_pole", "fener direği", IRON)
    for x in (-960, 960): i.box("lantern_pole", x-45, x+45, -2040, -1950, 1400, 2700, note="Fener direği" if x < 0 else ""); l.cone("lantern_light", 130, 2650, 190, 3050, 6, x, -1995, "Turuncu ışık" if x < 0 else ""); i.cone("lantern_cap", 240, 3030, 50, 3230, 6, x, -1995)
    return c

def web():
    c = Prop("web", "Örümcek ağı", MEDIUM, "break"); B = "#6A4A6E"
    for sx, S in ((-1, "l"), (1, "r")):
        p = c.part("trunk_"+S, "çatallı kuru gövde", B); p.loft("trunk", "xy(0)", ngon(480, 6, sx*2500, 0), "xy(2600)", ngon(300, 6, sx*2250, 0), note="Kuru gövde"); p.loft("trunk", "xy(2600)", ngon(300, 6, sx*2250, 0), "xy(5400)", ngon(90, 6, sx*900, 0)); p.loft("fork", "xy(2500)", ngon(230, 5, sx*2250, 0), "xy(4600)", ngon(50, 5, sx*3300, 0), note="Çatal dal")
    w = c.part("web", "parlak ağ", GHOST); Z = 2700; A = [(i*45+22.5) for i in range(8)]; pt = lambda r, a: (r*math.cos(math.radians(a)), Z+r*math.sin(math.radians(a)))
    L = {22.5: 2020, 67.5: 2450, 112.5: 2450, 157.5: 2020, 202.5: 2350, 247.5: 2100, 292.5: 2100, 337.5: 2350}
    for a in A[:4]:
        (x0, z0), (x1, z1) = pt(L[a], a), pt(L[a+180], a+180); d = 52; m, n = d*math.sin(math.radians(a)), d*math.cos(math.radians(a)); w.py("thread", [(x1+m,z1-n),(x0+m,z0-n),(x0-m,z0+n),(x1-m,z1+n)], -34, 34, note="Ana iplik" if a == 22.5 else "")
    for r in (850, 1750):
        for a in A:
            am = a+22.5; P0, P1, M = pt(r, a), pt(r, a+45), pt(r*.86, am); q = lambda t, k: (t[0]*k, Z+(t[1]-Z)*k); k = 1-105/r
            w.py("ring", [P0, M, P1, q(P1, k), q(M, k), q(P0, k)], -24, 24, note="Halka iplik" if a == 22.5 else "")
    s = c.part("spider", "sevimli örümcek", VIOLET); X, zc = 350, 3000; coney(s, "abdomen", 330, -380, 430, -210, X, zc+150, 8, "Örümcek gövdesi"); coney(s, "abdomen_back", 430, -210, 300, -60, X, zc+150, 8); s.py("spider_head", ngon(270, 8, X, zc-330), -420, -120, note="Baş")
    for q in (-1, 1):
        for i, (dz, ex, ez) in enumerate(((60,900,650),(-60,980,200),(-180,900,-350))): a, b = (X+q*250, zc+dz), (X+q*ex*.62, zc+ez+260); e = (X+q*ex, zc+ez-120); s.py("leg", [(a[0],a[1]-50),(a[0],a[1]+50),(b[0],b[1]+55),(e[0],e[1]),(b[0]-q*30,b[1]-50)], -230, -150, note="Bacak" if i == 0 and q < 0 else "")
    e = c.part("spider_eyes", "örümcek gözleri", GREEN)
    for q in (-1, 1): e.py("eye", ngon(95, 6, X+q*120, zc-300), -480, -380, note="Yeşil göz" if q < 0 else "")
    c.move("spider", ["spider", "spider_eyes"], "slide", (X, -200, zc), (0, 0, 1), 350, .4)
    g = c.part("caught", "ağa yakalanan ateş böceği", YELLOW); g.py("firefly", ngon(150, 6, -950, 2050), -110, 90, note="Parlak ateş böceği"); g.py("firefly", ngon(110, 6, -500, 3900), -110, 90); return c

def jack():
    c = Prop("jack", "Balkabağı", SMALL, "burst"); r = 1150
    pumpkin(c, "shell", r, 0, 0, 0, k=.95); f = c.part("face", "ışıklı yüz", YELLOW); face(f, r, 0, 0, 0, -1140, k=.95, d=520)
    s = c.part("stem", "sap", LEAF); s.loft("stem", "xy(1500)", ngon(300, 6), "xy(2050)", ngon(150, 6, 150, 100), note="Kıvrık sap"); s.pz("leaf", [(60,-150),(500,-420),(700,-180),(1000,0),(640,120),(420,330),(60,160)], 1545, 1600, note="Yaprak")
    pumpkin(c, "small", 520, 1350, -500, 0, PUMP2, .9, RIB8); return c

def grave():
    c = Prop("grave", "Mezar taşı", SMALL, "break")
    m = c.part("mound", "toprak öbek", EARTH); lump(m, "mound", [(x*.8, y*1.25) for x, y in ROCK], 1300, 0, .7, 330, 0, 300, "Toprak öbek"); b = c.part("plinth", "kaide", STONE3); b.box("plinth", -950, 950, -500, 500, 0, 420, note="Kaide")
    s = c.part("slab_low", "taşın altı", STONE2); s.py("slab_low", [(-780,380),(780,380),(740,1300),(300,1150),(-150,1420),(-760,1250)], -240, 240, note="Çatlağın altı")
    t = c.part("slab_top", "taşın üstü", STONE); t.py("slab_top", [(-760,1300),(-150,1470),(300,1200),(790,1350),(800,1900),(600,2350),(120,2580),(-380,2480),(-740,2100)], -230, 250, note="Kırık üst parça")
    f = c.part("ghost_mark", "parlak hayalet kabartma", GREEN); f.py("ghost", [(-250,1560),(-120,1640),(30,1540),(170,1620),(300,1520),(300,1980),(170,2200),(-110,2200),(-250,2000)], -300, -100, note="Parlak hayalet kabartma"); i = c.part("ghost_eyes", "gözler", INK); i.py("eye", ngon(48, 5, -50, 1950), -340, -200, note="Göz"); i.py("eye", ngon(48, 5, 120, 1950), -340, -200)
    g = c.part("moss", "yosun ve ot", GRASS)
    for x in (-900, 820): g.cone("tuft", 260, 0, 60, 430, 5, x, -520, "Ot öbeği" if x < 0 else "")
    k = c.part("candle", "mumlar", GHOST); k.cyl("candle", 120, 300, 780, 6, 480, -640, note="Mum"); k.cyl("candle", 110, 150, 560, 6, 180, -760); l = c.part("candle_fire", "mum alevi", ORANGE); l.cone("candle_flame", 85, 760, 15, 1080, 5, 480, -640, "Mum alevi"); l.cone("candle_flame", 85, 540, 15, 850, 5, 180, -760); return c

def fence():
    c = Prop("fence", "Demir çit", SMALL, "break")
    for sx, S in ((-1, "l"), (1, "r")):
        p = c.part("post_"+S, "taş baba", STONE if sx < 0 else STONE2); p.box("post", sx*2300-330, sx*2300+330, -330, 330, 0, 2100, note="Taş baba"); q = c.part("cap_"+S, "baba tepesi", STONE3); q.taper("cap", (sx*2300-450,sx*2300+450,-450,450), 2060, (sx*2300-200,sx*2300+200,-200,200), 2500, "Başlık")
    g = c.part("orbs", "ışıklı küreler", GREEN)
    for x in (-2300, 2300): g.cone("orb", 170, 2450, 300, 2680, 6, x, 0, "Işıklı küre" if x < 0 else ""); g.cone("orb_top", 300, 2680, 130, 2960, 6, x, 0)
    r = c.part("rails", "demir raylar", IRON); r.box("rail", -2100, 2100, -60, 60, 450, 580, note="Alt ray"); r.px("rail", box2(-60,60,1550,1680), -2100, 2100, note="Üst ray")
    b = c.part("bars", "eğri çubuklar", "#5A5088")
    for i, x in enumerate((-1600, -960, -320, 320, 960, 1600)): t = (0, 40, -60, 130, -30, 0)[i]; strut(b, "bar", (x, 0, 150), (x+t, 0, 2050), 95, 80, note="Çubuk" if i == 0 else "")
    k = c.part("knobs", "yuvarlak uçlar", VIOLET)
    for i, x in enumerate((-1600, -960, -320, 320, 960, 1600)): t = (0, 40, -60, 130, -30, 0)[i]; k.box("knob", x+t-110, x+t+110, -110, 110, 1980, 2190, note="Yuvarlak uç" if i == 0 else "")
    return c

def gaslamp():
    c = Prop("gaslamp", "Gaz lambası", SMALL, "topple")
    b = c.part("foot", "döküm ayak", STONE3); b.cone("foot", 520, 0, 380, 450, 8, note="Döküm ayak"); p = c.part("pole", "eğri direk", IRON, True); p.cone("pole_foot", 210, 400, 150, 1300, 6, note="Direk altı"); p.cone("pole", 100, 1250, 80, 5300, 6, note="Direk")
    p.py("arm", [(-60,5050),(-60,5250),(500,5650),(1250,5650),(1350,5450),(1250,5480),(560,5480),(60,5050)], -60, 60, note="Kıvrık kol"); p.py("scroll", [(60,4300),(60,4450),(820,5500),(930,5500)], -40, 40, note="Payanda")
    n = c.part("ring", "bilezik", VIOLET); n.cone("ring", 230, 1250, 230, 1400, 6, note="Mor bilezik"); n.cone("finial", 140, 5200, 40, 5700, 6, note="Tepe")
    h = c.part("cap", "fener şapkası", IRON); X = 1250; h.cone("lamp_cap", 520, 4960, 160, 5330, 6, X, 0, "Şapka"); h.cyl("lamp_hook", 45, 5280, 5500, 4, X, 0, note="Askı"); h.cone("lamp_base", 230, 4020, 300, 4120, 6, X, 0, "Fener tabanı")
    g = c.part("light", "gaz ışığı", "#FFC23A"); g.cone("lamp_glass", 270, 4110, 430, 4970, 6, X, 0, "Sıcak ışıklı cam"); c.move("lamp", ["cap", "light"], "swing", (X, 0, 5480), (1, 0, 0), 12, .8); return c

def candles():
    c = Prop("candles", "Mum öbeği", SMALL, "break")
    ground(c, 1200, 200, col=STONE3, name="slab"); w = c.part("wax_a", "büyük mum", GHOST); w.cone("wax", 430, 180, 330, 2100, 7, -150, 150, "Büyük mum"); w.box("wax_drip", -420, -230, -230, 100, 1300, 2080, note="Erimiş damla"); w.box("wax_drip", 0, 150, -230, 100, 900, 2080)
    v = c.part("wax_b", "mor mum", VIOLET); v.cone("wax", 360, 150, 290, 1400, 7, 560, -250, "Mor mum"); v.box("wax_drip", 480, 640, -620, -300, 800, 1380); o = c.part("wax_c", "turuncu mum", ORANGE); o.cone("wax", 330, 150, 270, 900, 7, -700, -400, "Turuncu mum")
    f = c.part("flames", "yeşil alevler", GREEN)
    for x, y, z, r in ((-150, 150, 2060, 210), (560, -250, 1360, 180), (-700, -400, 860, 170)): f.cone("flame", r*.6, z, r, z+r*1.3, 6, x, y, "Yeşil alev" if z > 2000 else ""); f.cone("flame_tip", r, z+r*1.3, 15, z+r*4, 6, x, y)
    c.move("flames", ["flames"], "pulse", (-80, -100, 1300), (0, 0, 1), .06, 4); return c

ALL = [clocktower, gravearch, house, crypt, deadtree, well, cauldron, bell, scarecrow, coffincart, web, jack, grave, fence, gaslamp, candles]
PLACES = {"gravearch": (0, 22000), "clocktower": (-22000, 22000), "house": (21000, 20000), "crypt": (-19000, 9000), "deadtree": (19000, 8000), "well": (-9000, 9000), "cauldron": (-3500, 9500), "bell": (3000, 9500), "scarecrow": (9500, 9500),
          "coffincart": (-15000, -1500), "web": (14500, -1500), "jack": (-10500, -7500), "grave": (-6000, -7500), "fence": (0, -7800), "gaslamp": (5500, -7500), "candles": (10000, -7500)}
if __name__ == "__main__": main(ALL, "Perili Kasaba çevresi", PLACES)
