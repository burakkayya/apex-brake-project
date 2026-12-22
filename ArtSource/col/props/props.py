import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
AMBER, RUST, SAND, CREAM, TEAL = "#E9A23B", "#B5482A", "#E8C98A", "#FFD9A0", "#21B6A8"
BRICK, CLAY, DUNE, BONE, WOOD = "#963A24", "#CF6A3C", "#D9B06C", "#F6E7C8", "#8A5636"
GREEN, LEAF, STEEL, DARK, GLASS, RED = "#4E9A54", "#6DB35E", "#8D99A3", "#3B3A40", "#2E4A5E", "#E2492F"

def scaled(unit, r, cx=0, cy=0):
    """ngon ile aynı kural: birim şekil 3, yarıçap 2 basamak; ölçekli iki kesit tam paralel kalır."""
    r, cx, cy = round(r, 2), round(cx, 2), round(cy, 2); return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in unit]
def rough(radii, sx=1, sy=1, ph=0.0):
    """Düzensiz kaya kesiti: her köşenin yarıçapı ayrı."""
    n = len(radii); return [(sx*k*math.cos(2*math.pi*(i+ph)/n), sy*k*math.sin(2*math.pi*(i+ph)/n)) for i, k in enumerate(radii)]
def strata(c, name, unit, cx, cy, layers, note):
    """Renkli kaya katmanları: (renk adı, renk, z0, z1, r0, r1). Aynı renk tek parçada; katmanlar 40 mm iç içe."""
    ps = {}
    for tag, col, z0, z1, r0, r1 in layers:
        first = tag not in ps
        if first: ps[tag] = c.part(f"{name}_{tag}", f"{note}, {tag} katmanlar", col)
        z = max(0, z0-40); ps[tag].loft("layer", f"xy({z:g})", scaled(unit, r0, cx, cy), f"xy({z1:g})", scaled(unit, r1, cx, cy), note="Yatay kaya katmanı" if first else "")
def mound(c, r, h, k=9, sx=1, sy=1, col=DUNE):
    u = [(sx*math.cos(2*math.pi*(i+.5)/k), sy*math.sin(2*math.pi*(i+.5)/k)) for i in range(k)]
    c.part("sand", "dipteki kum", col).loft("sand", "xy(0)", scaled(u, r), f"xy({h:g})", scaled(u, r*.62), note="Rüzgârın yığdığı kum")
def strut(p, n, a, b, w, note=""):
    """İki nokta arasında eğik çıta: aynı kare kesit kaydırılır."""
    q = lambda x, y: box2(x-w/2, x+w/2, y-w/2, y+w/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)

def cactus():
    c = Prop("cactus", "Kaktüs", SMALL)
    u = [((1 if i % 2 else .78)*math.cos(math.pi*i/6), (1 if i % 2 else .78)*math.sin(math.pi*i/6)) for i in range(12)]
    b = c.part("trunk", "oluklu gövde", GREEN)
    for i, (z0, z1, r0, r1) in enumerate(((0, 2300, 560, 660), (2300, 4700, 660, 560), (4700, 5250, 560, 250))):
        b.loft("trunk", f"xy({z0})", scaled(u, r0), f"xy({z1})", scaled(u, r1), note="Dikine oluklu gövde" if i == 0 else "")
    e = c.part("elbows", "dirsekler", GREEN)
    e.px("elbow", ngon(270, 6, 0, 1900, 0), 300, 1700, note="Sağ dirsek"); e.px("elbow", ngon(250, 6, 0, 2750, 0), -1560, -300, note="Sol dirsek")
    a = c.part("arms", "yukarı kıvrılan kollar", LEAF)
    for x, z0, z1, r in ((1500, 1600, 3700, 360), (-1380, 2460, 4150, 330)):
        a.cone("arm", r*.8, z0, r, z0+450, 7, x, 0, "Kol" if x > 0 else ""); a.cyl("arm", r, z0+450, z1, 7, x); a.cone("arm_tip", r, z1, r*.4, z1+330, 7, x)
    f = c.part("flowers", "çiçekler", "#FF5C7A")
    for x, z, r in ((0, 5200, 190), (1500, 3990, 150), (-1380, 4440, 150)): f.cone("flower", r*.5, z, r, z+190, 5, x, note="Açmış çiçek" if x == 0 else "")
    mound(c, 1500, 260, 8)
    return c

def mesa():
    c = Prop("mesa", "Kanyon kayası", BIG)
    A = rough((1, .88, 1.06, .9, 1.02, .84, 1.05, .93, .98), 1.1, .85)
    strata(c, "main", A, -1300, 500, (("kiremit", BRICK, 0, 1500, 4300, 3500), ("kum", SAND, 1500, 2000, 3250, 3200), ("pas", RUST, 2000, 4700, 3400, 2950),
        ("turuncu", CLAY, 4700, 5500, 2700, 2650), ("kiremit", BRICK, 5500, 7300, 2850, 2500), ("kum", SAND, 7300, 7750, 2300, 2250), ("pas", RUST, 7750, 9200, 2550, 2150)), "Ana kule")
    B = rough((1, .85, 1.05, .9, 1.04, .88, .97), 1, .9, .3)
    strata(c, "side", B, 3300, -300, (("kiremit", BRICK, 0, 1300, 2300, 1800), ("kum", SAND, 1300, 1700, 1650, 1620), ("pas", RUST, 1700, 3700, 1780, 1500),
        ("turuncu", CLAY, 3700, 4250, 1350, 1330), ("kiremit", BRICK, 4250, 5500, 1500, 1200)), "Yan kule")
    r = c.part("rubble", "dökülen kayalar", CLAY); D = rough((1, .8, 1.1, .85, 1.05))
    for x, y, s, h in ((1200, -3500, 900, 900), (-3300, -3700, 700, 620), (5300, -2000, 600, 520)): r.loft("boulder", "xy(0)", scaled(D, s, x, y), f"xy({h})", scaled(D, s*.6, x, y), note="Düşmüş kaya" if s == 900 else "")
    return c

def arch():
    c = Prop("arch", "Kaya kemeri", BIG)   # iç açıklık yerde 14 m, tepe altı 7 m: dört şerit geçer
    L, R = rough((1, .9, 1.05, .92, 1.04, .88, 1, .95), 1, .8, .5), rough((.98, .92, 1, .86, 1.02, .94, 1.05, .9), 1, .85, .5)
    strata(c, "left", L, -9900, 0, (("kiremit", BRICK, 0, 1600, 2750, 2350), ("kum", SAND, 1600, 2150, 2150, 2130), ("pas", RUST, 2150, 4900, 2350, 2250), ("turuncu", CLAY, 4900, 5600, 2150, 2300), ("kiremit", BRICK, 5600, 7700, 2450, 2900)), "Sol ayak")
    strata(c, "right", R, 9400, 0, (("kiremit", BRICK, 0, 1300, 2300, 2000), ("kum", SAND, 1300, 1800, 1820, 1800), ("pas", RUST, 1800, 4400, 2000, 1900), ("turuncu", CLAY, 4400, 5200, 1800, 1950), ("kiremit", BRICK, 5200, 7500, 2100, 2600)), "Sağ ayak")
    a = c.part("span", "köprü kayası", RUST)
    a.py("span", [(-12500, 7450), (-7600, 7100), (-4600, 7750), (-300, 8150), (4200, 7800), (7200, 7100), (11700, 7300), (11300, 8900), (-12900, 8900)], -1700, 1750, note="Altı oyulmuş köprü")
    s = c.part("seam", "kum damarı", SAND); s.py("seam", [(-12500, 8850), (11050, 8850), (10900, 9450), (-12350, 9450)], -1550, 1600, note="Açık renkli damar")
    t = c.part("crown", "tepe katmanı", CLAY)
    t.py("crown", [(-12850, 9400), (11200, 9400), (10400, 10300), (6200, 10550), (1500, 11300), (-5200, 11500), (-9600, 10900), (-12300, 10500)], -1800, 1850, note="Düzensiz tepe")
    k = c.part("cap", "tepedeki taş", BRICK); k.py("cap", [(-9000, 10700), (-1200, 10700), (-2500, 12150), (-6500, 12350), (-8300, 11900)], -1250, 1250, note="Dengede duran taş")
    r = c.part("rubble", "dökülen kayalar", CLAY); D = rough((1, .8, 1.1, .85, 1.05))
    for x, y, q, h in ((-9000, -2900, 800, 800), (9900, -2700, 950, 950), (11900, -1500, 600, 520)): r.loft("boulder", "xy(0)", scaled(D, q, x, y), f"xy({h})", scaled(D, q*.6, x, y), note="Düşmüş kaya" if x < 0 else "")
    return c

def station():
    c = Prop("station", "Benzinlik", BIG)
    g = c.part("apron", "beton zemin", "#C9B79A"); g.box("apron", -6200, 6200, -5000, 5000, 0, 150, note="Beton zemin")
    b = c.part("house", "kerpiç bina", CREAM)
    b.box("house", -5000, 2800, 700, 4600, 150, 3500, note="Dükkân")
    b.py("facade", [(-5200, 150), (3000, 150), (3000, 4100), (900, 4100), (900, 4900), (-3100, 4900), (-3100, 4100), (-5200, 4100)], 400, 720, note="Basamaklı kovboy cephesi")
    w = c.part("trim", "turkuaz saçaklar", TEAL)
    w.box("trim_mid", -3250, 1050, 330, 790, 4860, 5080, note="Cephe tepeliği")
    w.box("trim_left", -5330, -3060, 330, 790, 4060, 4260); w.box("trim_right", 860, 3130, 330, 790, 4060, 4260)
    w.box("skirt", -5260, 3060, 340, 780, 150, 620, note="Boyalı etek")
    w.box("eave", -5120, 2920, 760, 4720, 3460, 3680, note="Çatı kenarı")
    f = c.part("panes", "camlar", GLASS)
    for x0, x1 in ((-4700, -3000), (-2700, -1000)): f.box("window", x0, x1, 330, 700, 1150, 2700, note="Vitrin" if x0 < -4000 else "")
    f.box("side_window", 2700, 2860, 1600, 3400, 1300, 2600, note="Yan pencere")
    d = c.part("door", "kapı", RED); d.box("door", 600, 1900, 310, 700, 150, 2650, note="Kırmızı kapı")
    i = c.part("inset", "kapı camı", GLASS); i.box("inset", 800, 1700, 270, 400, 1300, 2400, note="Kapının camı")
    p = c.part("canopy", "sundurma", AMBER); p.px("canopy", [(-4700, 4150), (420, 3150), (420, 3400), (-4700, 4500)], -4700, 2500, note="Öne doğru yükselen sundurma")
    q = c.part("fascia", "sundurma alnı", RED); q.box("fascia", -4820, 2620, -4850, -4640, 4080, 4570, note="Kırmızı alın")
    z = c.part("posts", "sundurma direkleri", BONE, steel=True)
    z.py("post", [(-3750, 300), (-3450, 300), (-2950, 3950), (-3350, 3950)], -3750, -3450, note="Eğik direk"); z.py("post", [(1550, 300), (1250, 300), (750, 3950), (1150, 3950)][::-1], -3750, -3450)
    n = c.part("island", "pompa adası", STEEL); n.box("island", -4000, 1800, -4050, -3150, 150, 330, note="Pompa adası")
    m = c.part("pumps", "yakıt pompaları", RED)
    e = c.part("pump_heads", "pompa başlıkları", BONE); y = c.part("dials", "göstergeler", DARK)
    for k, x in enumerate((-2100, -100)):
        nt = lambda t: t if k == 0 else ""
        m.box("pump", x-380, x+380, -3900, -3300, 330, 1650, note=nt("Pompa gövdesi"))
        e.py("head", [(x-420, 1650), (x+420, 1650), (x+420, 2250), (x+210, 2520), (x-210, 2520), (x-420, 2250)], -3940, -3260, note=nt("Yuvarlak omuzlu başlık"))
        y.box("dial", x-270, x+270, -3990, -3210, 1800, 2200, note=nt("Gösterge"))
    s = c.part("sign_pole", "tabela direği", STEEL, steel=True); s.box("pole", 4480, 4680, -3900, -3700, 150, 6300, note="Tabela direği"); s.box("pole", 5120, 5320, -3900, -3700, 150, 6300)
    o = c.part("sign", "güneş tabela", AMBER); o.py("sun", ngon(1300, 12, 4900, 6700), -3980, -3620, note="Güneş biçimli tabela")
    h = c.part("sign_core", "tabela göbeği", RED); h.py("core", ngon(880, 12, 4900, 6700), -4060, -3540, note="Tabelanın göbeği")
    j = c.part("sign_mark", "tabela işareti", CREAM); j.py("mark", [(4500, 6500), (4900, 6900), (5300, 6500), (5300, 6900), (4900, 7300), (4500, 6900)], -4130, -3470, note="Yukarı ok işareti")
    v = c.part("sign_board", "fiyat panosu", TEAL); v.box("board", 4180, 5620, -4000, -3600, 4100, 5150, note="Fiyat panosu")
    x = c.part("tank", "su deposu", TEAL); x.cyl("tank", 1050, 150, 2700, 9, 4500, 3000, "Su deposu"); x.cone("tank_roof", 1200, 2700, 260, 3250, 9, 4500, 3000, "Depo çatısı")
    t = c.part("tires", "lastik yığını", DARK)
    for k, (tx, ty) in enumerate(((2500, -100), (2560, -60), (2470, -130))): t.cyl("tire", 400-8*k, 150+k*270, 400+k*270, 8, tx, ty, "Lastik" if k == 0 else "")
    a = c.part("cooler", "çatıdaki klima", STEEL); a.box("cooler", -3900, -2500, 2000, 3300, 3680, 4350, note="Çatı kliması")
    return c

def windpump():
    c = Prop("windpump", "Rüzgâr pompası", BIG)
    H, B, T = 9000, 1500, 330; at = lambda z: B+(T-B)*z/H
    l = c.part("legs", "kule ayakları", WOOD, steel=True)
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): strut(l, "leg", (sx*B, sy*B, 0), (sx*T, sy*T, H), 170, "Kule ayağı" if k == 0 else "")
    r = c.part("rings", "yatay kuşaklar", WOOD, steel=True)
    for z in (2500, 5000, 7200):
        q = at(z)
        for s in (-1, 1):
            r.box("ring", -q-150, q+150, s*q-50, s*q+50, z, z+120, note="Yatay kuşak" if z == 2500 and s < 0 else ""); r.box("ring_side", s*q-50, s*q+50, -q-150, q+150, z+130, z+250)
    b = c.part("braces", "çapraz çıtalar", STEEL, steel=True)
    for i, (z0, z1) in enumerate(((200, 2500), (2700, 5000), (5250, 7200))):
        a0, a1, s = at(z0), at(z1), 1 if i % 2 else -1
        for f in (-1, 1): strut(b, "brace", (s*f*a0, f*a0, z0), (-s*f*a1, f*a1, z1), 80, "Çapraz çıta" if i == 0 and f < 0 else ""); strut(b, "brace_side", (f*a0, -s*f*a0, z0), (f*a1, s*f*a1, z1), 80)
    d = c.part("deck", "bakım platformu", SAND); d.box("deck", -760, 760, -760, 760, 8650, 8800, note="Bakım platformu")
    n = c.part("nacelle", "dişli kutusu", STEEL, steel=True)
    n.box("mast", -130, 130, -130, 130, 8750, 10100, note="Mil yatağı"); n.box("gearbox", -260, 260, -1050, 500, 9850, 10350, note="Dişli kutusu"); n.box("tail_boom", -60, 60, 480, 2300, 10050, 10170, note="Kuyruk kolu")
    v = c.part("tail", "kuyruk kanadı", TEAL); v.px("tail", [(2000, 10000), (3600, 9500), (3600, 10750), (2000, 10250)], -40, 40, note="Rüzgâra döndüren kuyruk")
    Z = 10100
    for nm, col, o in (("red", RED, 0), ("cream", BONE, 1)):
        p = c.part("blades_"+nm, "pervane kanatları", col)
        for i in range(o, 12, 2):
            t = 2*math.pi*i/12; e = lambda r, w: (r*math.cos(t)-w*math.sin(t), Z+r*math.sin(t)+w*math.cos(t))
            p.py("blade", [e(520, -95), e(2150, -420), e(2150, 420), e(520, 95)], -1230 if o else -1260, -1190 if o else -1220, note="Kanat" if i == o else "")
    h = c.part("hub", "göbek ve çember", STEEL, steel=True); h.py("hub", ngon(330, 8, 0, Z), -1330, -1000, note="Pervane göbeği")
    for i in range(6):
        t = [2*math.pi*(i+j)/6 for j in (0, 1)]; e = lambda r, a: (r*math.cos(a), Z+r*math.sin(a))
        h.py("hoop", [e(1420, t[0]), e(1520, t[0]), e(1520, t[1]), e(1420, t[1])], -1180, -1120, note="Kanatları bağlayan çember" if i == 0 else "")
    k = c.part("rod", "pompa mili", DARK, steel=True); k.box("rod", -45, 45, -45, 45, 0, 8700, note="Kuyuya inen mil")
    w = c.part("trough", "su teknesi", CLAY); w.taper("trough", (1900, 3700, -650, 650), 0, (1800, 3800, -750, 750), 750, "Hayvan sulağı")
    q = c.part("water", "su", "#5CCBD6"); q.box("water", 1930, 3670, -620, 620, 700, 790, note="Teknedeki su")
    j = c.part("pipe", "su borusu", STEEL, steel=True); j.box("pipe", 0, 2300, -40, 40, 1100, 1190, note="Tekneye giden boru"); j.box("spout", 2210, 2300, -40, 40, 850, 1100, note="Musluk ağzı")
    return c

def bones():
    c = Prop("bones", "İskelet", BIG)
    r = c.part("ribs", "kaburgalar", BONE)
    for i, (y, s) in enumerate(((-1500, .82), (-700, 1), (100, 1.04), (900, .94), (1700, .76))):
        o = [(150, 2500), (1050, 2350), (1600, 1500), (1450, 0), (1230, 0), (1350, 1450), (930, 2120), (150, 2270)]
        r.py("rib", [(x*s, z*s) for x, z in o][::-1], y-110, y+110, True, "Kuma gömülü kaburga" if i == 0 else "")
    v = c.part("spine", "omurga", CREAM)
    for i, (y, z, w) in enumerate(((-2300, 1980, 190), (-1500, 2080, 210), (-700, 2450, 230), (100, 2560, 230), (900, 2330, 220), (1700, 1890, 200), (2450, 1350, 170), (3100, 800, 140), (3650, 330, 110))):
        q = lambda k, dy=0: (-k*w, k*w, y+dy-k*300, y+dy+k*300)
        v.taper("vertebra", q(1), z-w, q(1), z+w*.8, "Omur" if i == 0 else ""); v.taper("spike", q(.5), z+w*.8, q(.2, 120), z+w*2.6, "Omur çıkıntısı" if i == 0 else "")
    k = c.part("skull", "kafatası", BONE)
    k.loft("cranium", "xz(3000)", [(-560, 1050), (560, 1050), (480, 2150), (-480, 2150)], "xz(3900)", [(-448, 1080), (448, 1080), (384, 1960), (-384, 1960)], note="Alın")
    k.loft("snout", "xz(3900)", [(-400, 1060), (400, 1060), (340, 1700), (-340, 1700)], "xz(5100)", [(-280, 850), (280, 850), (238, 1298), (-238, 1298)], note="Uzun burun")
    n = c.part("jaw", "alt çene", CREAM); n.loft("jaw", "xz(3200)", [(-380, 60), (380, 60), (380, 360), (-380, 360)], "xz(4900)", [(-228, 0), (228, 0), (228, 180), (-228, 180)], note="Yere düşmüş alt çene")
    e = c.part("sockets", "göz çukurları", DARK); e.px("socket", ngon(190, 6, -3600, 1640), -520, 520, note="Göz çukurları"); e.box("nostril", -170, 170, -5130, -4900, 930, 1080, note="Burun boşluğu")
    h = c.part("horns", "boynuzlar", DUNE)
    for s in (1, -1):
        h.loft("horn", f"yz({s*400})", ngon(200, 6, -3250, 1950), f"yz({s*1300})", ngon(140, 6, -3350, 2150), note="Boynuz" if s > 0 else ""); h.loft("horn_tip", f"yz({s*1300})", ngon(140, 6, -3350, 2150), f"yz({s*1900})", ngon(28, 6, -3500, 2950))
    m = c.part("neck", "boyun omurları", CREAM); m.box("neck", -170, 170, -3050, -2560, 1650, 1950, note="Boyun")
    mound(c, 3000, 260, 10, .8, 1.35)
    return c

def signpost():
    c = Prop("signpost", "Tabela", SMALL)
    p = c.part("post", "direk", WOOD); p.taper("post", (-130, 130, -130, 130), 0, (-100, 100, -100, 100), 4300, "Ahşap direk")
    arrow = lambda s, x0, x1, z, h: (lambda q: q if s > 0 else q[::-1])([(s*x0, z), (s*x1, z), (s*(x1+h*.62), z+h/2), (s*x1, z+h), (s*x0, z+h)])
    chev = lambda s, x, z, h, w: (lambda q: q if s > 0 else q[::-1])([(s*x, z), (s*(x+w), z), (s*(x+w+h*.5), z+h/2), (s*(x+w), z+h), (s*x, z+h), (s*(x+h*.5), z+h/2)])
    for nm, col, s, x0, x1, z, h, ink in (("top", RED, 1, -900, 1500, 3250, 720, CREAM), ("middle", TEAL, -1, -800, 1350, 2380, 660, CREAM), ("low", AMBER, 1, -700, 1050, 1620, 580, DARK)):
        c.part("board_"+nm, "ok levha", col).py("board", arrow(s, x0, x1, z, h), -230, -110, note="Ok biçimli levha")
        k = c.part("marks_"+nm, "levhadaki oklar", ink)
        for i in range(3): k.py("chevron", chev(s, -350+i*430, z+h*.2, h*.6, 170), -265, -200, note="Yön oku" if i == 0 else "")
    k = c.part("cap", "direk başlığı", BONE); k.cone("cap", 190, 4280, 60, 4560, 6, note="Direk başlığı")
    r = c.part("stones", "dipteki taşlar", CLAY); D = rough((1, .8, 1.1, .85, 1.05))
    for x, y, q, h in ((420, -260, 330, 330), (-430, 60, 380, 420), (200, 450, 300, 260)): r.loft("stone", "xy(0)", scaled(D, q, x, y), f"xy({h})", scaled(D, q*.6, x, y), note="Taş" if q == 330 else "")
    mound(c, 1050, 160, 8)
    return c

def shrub():
    c = Prop("shrub", "Çalı", SMALL)
    def leaves(name, col, n, ph, rb, wb, mid, tip, note):
        """Etli yaprak: dar dip, geniş orta, sivri uç. mid ve tip = (yarıçap, yükseklik, genişlik)."""
        p = c.part(name, "yapraklar", col)
        for i in range(n):
            t = 2*math.pi*(i+ph)/n; C, S = math.cos(t), math.sin(t); u = [(.45*C, .45*S), (-S, C), (-.45*C, -.45*S), (S, -C)]
            q = lambda r, w: scaled(u, w, r*C, r*S)
            p.loft("leaf", "xy(0)", q(rb, wb), f"xy({mid[1]})", q(mid[0], mid[2]), note=note if i == 0 else ""); p.loft("leaf_tip", f"xy({mid[1]})", q(mid[0], mid[2]), f"xy({tip[1]})", q(tip[0], tip[2]))
    leaves("outer", "#5FA66A", 7, 0, 420, 150, (820, 480, 210), (1500, 800, 14), "Dışa yatan yaprak")
    leaves("inner", "#86C46E", 5, .5, 200, 100, (420, 850, 170), (800, 1600, 12), "Dik duran yaprak")
    s = c.part("stalk", "çiçek sapı", WOOD); s.cone("stalk", 70, 0, 45, 2500, 5, note="Çiçek sapı")
    f = c.part("bloom", "çiçek", AMBER)
    for z, r in ((1750, 230), (2100, 190), (2430, 140)): f.cone("bloom", r, z, r*.35, z+260, 6, note="Kat kat çiçek" if z == 1750 else "")
    return c

ALL = [station, cactus, windpump, arch, mesa, bones, signpost, shrub]
PLACES = {"station": (0, 0), "cactus": (-10000, 0), "windpump": (11500, 0), "arch": (30000, 0),
          "mesa": (-19500, 0), "bones": (-10500, -12000), "signpost": (-3500, -12000), "shrub": (1500, -12000)}
if __name__ == "__main__": main(ALL, "Çöl çevresi", PLACES)
