"""Neon Gece çevresi: 1 simge, 1 yol üstü kemer, 3 büyük, 6 orta, 5 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Gece şehri: gövdeler koyu ve mat (doygunluk < .55), kenar, tabela ve pencereler doygun neon (oyunda parlar). Tabelalarda yazı ve marka yok, yalnız özgün resimler."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
NIGHT, NIGHT2, SLATE, SLATE2, PLUM, PLUM2, TEAL, INK, CORE = "#343A60", "#444B78", "#4C5170", "#666C90", "#573A6B", "#70508A", "#3D6168", "#171930", "#22182F"
CYAN, PINK, LIME, AMBER, VIOLET, RED, ORANGE, WHITE, METAL, SKIN = "#2BF5FF", "#FF2E97", "#B6FF2E", "#FFB21F", "#A24BFF", "#FF3355", "#FF6A1F", "#F2F6FF", "#A9AFCB", "#FFE23A"
MEDIUM = 1200   # §9: orta modeller büyük sınırını paylaşır

def strut(p, n, a, b, w, d=None, w1=None, note=""):
    d = d or w; k = (w1 or w)/w; q = lambda x, y, s: box2(x-s*w/2, x+s*w/2, y-s*d/2, y+s*d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1], 1), f"xy({b[2]:g})", q(b[0], b[1], k), note=note)
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note=""): p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), note=note)
def hoop(p, n, A, B, y0, y1, note="", closed=True, axis="y"):
    """İki çokgen arasında kalan çerçeve (neon boru, halka)."""
    k = len(A); f = {"y": p.py, "z": p.pz, "x": p.px}[axis]
    for i in range(k if closed else k-1): j = (i+1) % k; f(n, [A[i], A[j], B[j], B[i]], y0, y1, note=note if i == 0 else "")
def frame4(p, n, x0, x1, z0, z1, w, y0, y1, note=""): hoop(p, n, [(x0,z0),(x1,z0),(x1,z1),(x0,z1)], [(x0+w,z0+w),(x1-w,z0+w),(x1-w,z1-w),(x0+w,z1-w)], y0, y1, note)
def move_poly(q, dx=0, dz=0, k=1.0): return [(dx+x*k, dz+z*k) for x, z in q]
def star(r0, r1, k, x, y, w=.5):
    o = []
    for i in range(k):
        a = 2*math.pi*i/k
        for da, R in ((-.1*w, r0), (.1*w, r1), (.55*w, r1), (.75*w, r0)): o.append((x+R*math.cos(a+da*3.2*math.pi/k), y+R*math.sin(a+da*3.2*math.pi/k)))
    return o

def holotower():
    c = Prop("holotower", "Holo kule", HERO, "break")   # simge ve büyük olay: elektrik kesilir, burularak yükselen katlar çöker
    b = c.part("podium", "kaide", SLATE); b.cone("podium", 4600, 0, 4300, 700, 8, note="Sekizgen kaide"); b.cone("podium_top", 3900, 700, 3700, 1300, 8)
    e = c.part("podium_line", "kaide ışığı", PINK); e.cone("podium_line", 4380, 690, 4350, 850, 8, note="Kaidenin neon çizgisi")
    T = ((1250, 5600, 3300, 3000, NIGHT2, CYAN), (5850, 10000, 2900, 2600, PLUM2, PINK), (10250, 14000, 2500, 2200, NIGHT2, CYAN), (14250, 17500, 2050, 1700, PLUM2, PINK))
    for i, (z0, z1, r0, r1, col, neon) in enumerate(T):
        ph = .5+i*.5; q = lambda r: ngon(r, 4, 0, 0, ph)
        c.part("core_%d" % i, "koyu iç", CORE).loft("core", f"xy({z0-300})", q(r0*.72), f"xy({z1+300})", q(r1*.72), note="Kırılınca görünen koyu iç")
        p = c.part("tier_%d" % i, "kule katı", col); p.loft("tier", f"xy({z0})", q(r0*1.18), f"xy({z1})", q(r1*1.18), note="Döndürülmüş kat")
        n = c.part("tier_line_%d" % i, "kat arası neon", neon); n.loft("tier_line", f"xy({z1-60})", q(r1*1.29), f"xy({z1+260})", q(r1*1.29), note="Kat arası neon halka")
        # pencere şeritleri: kare katların yüzleri -Y'ye bakan katlarda (1. ve 3.)
        w = c.part("lights_%d" % i, "pencere şeritleri", AMBER if i % 2 == 0 else CYAN)
        h = r0*1.18*math.cos(math.pi/4)
        if i % 2 == 0:
            for k in range(3):
                z = z0+700+k*(z1-z0-900)/3; s = h*(1-.09*(z-z0)/(z1-z0)); w.box("window_row", -s*.72, s*(.72-.3*k), -s-45, s+45, z, z+420, note="Pencere şeridi" if k == 0 else "")
        else:
            for k in range(3):
                z = z0+700+k*(z1-z0-900)/3; s = r0*1.18*(1-.12*(z-z0+420)/(z1-z0)); w.cone("window_ring", s+30, z, s+30, z+230, 4, note="Köşeyi dönen pencere şeridi") if False else w.loft("window_ring", f"xy({z:g})", q(s+110), f"xy({z+230:g})", q(s+110), note="Köşeyi dönen ışık" if k == 0 else "")
    # iki yanda dikey neon tabelalar
    s = c.part("blade", "dikey tabela", INK); s.box("blade", 2250, 3500, -330, 330, 6100, 12600, note="Yan dikey tabela"); s.box("blade_arm", 1200, 2400, -120, 120, 6900, 7200, note="Tabela kolu"); s.box("blade_arm", 1200, 2400, -120, 120, 11500, 11800)
    a = c.part("blade_line", "tabela çerçevesi", LIME); frame4(a, "blade_line", 2200, 3550, 6050, 12650, 130, -400, 400, "Neon çerçeve")
    g = c.part("blade_icons", "tabela resimleri", PINK)
    for i, z in enumerate((7300, 9300, 11300)): g.py("icon", ngon(420, (6, 4, 3)[i], 2875, z, (.5, 0, .25)[i]), -400, 400, note="Şekil: altıgen, baklava, üçgen" if i == 0 else "")
    # tepe: yansıtıcı, dönen halkalar ve holo gezegen
    r = c.part("crown", "yansıtıcı taç", SLATE2); r.cone("crown", 1500, 17700, 1950, 18500, 8, note="Yansıtıcı taç"); r.cyl("crown_neck", 1300, 17400, 17800, 8)
    l = c.part("crown_light", "yansıtıcı ışığı", WHITE); l.cone("crown_light", 1450, 18480, 1200, 18700, 8, note="Yukarı bakan ışık"); l.cyl("beam", 110, 18600, 20300, 6, note="Işık huzmesi")
    o = c.part("planet", "holo gezegen", CYAN); o.cone("planet_low", 900, 20150, 1900, 21150, 10, note="Alçak çokgenli gezegen"); o.cone("planet_mid", 1900, 21150, 1900, 22150, 10); o.cone("planet_top", 1900, 22150, 900, 23150, 10)
    d = c.part("planet_band", "gezegen kuşağı", VIOLET); d.cone("planet_band", 1960, 21450, 1960, 21850, 10, note="Mor kuşak")
    c.move("planet", ["planet", "planet_band"], "spin", (0, 0, 21650), (0, 0, 1), 28)
    h = c.part("halo", "dönen halka", PINK); hoop(h, "halo", ngon(3000, 12), ngon(2500, 12), 21550, 21750, "Gezegenin halkası", axis="z")
    m = c.part("halo_moon", "halkadaki uydu", SKIN); m.cone("moon_low", 260, 21250, 430, 21650, 6, 2750, 0, "Uydu"); m.cone("moon_top", 430, 21650, 260, 22050, 6, 2750, 0)
    c.move("halo", ["halo", "halo_moon"], "spin", (0, 0, 21650), (.26, 0, .966), -46)
    k = c.part("door", "giriş", AMBER); k.py("door", [(-900,1250),(900,1250),(900,2900),(0,3500),(-900,2900)], -2950, -2600, note="Işıklı giriş"); return c

def neonarch():
    c = Prop("neonarch", "Neon kemer", BIG, "solid")   # iç açıklık 15,2 m; |x| = 7 m'de 7,6 m yükseklik
    out = [(-9000,0),(-9700,5200),(-6200,10600),(6200,10600),(9700,5200),(9000,0)]; inn = [(-7600,0),(-8100,5000),(-5500,9000),(5500,9000),(8100,5000),(7600,0)]
    mid = lambda t: [(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t) for a, b in zip(out, inn)]
    p = c.part("frame_body", "koyu kemer gövdesi", NIGHT2); hoop(p, "arch_body", out, inn, -700, 700, "Altı köşeli kemer", closed=False)
    a = c.part("line_out", "dış neon çizgi", PINK); hoop(a, "line_out", mid(.12), mid(.3), -800, 800, "Dış neon boru", closed=False)
    b = c.part("line_in", "iç neon çizgi", CYAN); hoop(b, "line_in", mid(.68), mid(.88), -800, 800, "İç neon boru", closed=False)
    f = c.part("feet", "ayaklar", SLATE)
    for sx in (-1, 1): f.taper("foot", (sx*8350-1050, sx*8350+1050, -1500, 1500), 0, (sx*8450-950, sx*8450+950, -1100, 1100), 900, "Kaide" if sx < 0 else "")
    # tepede akan oklar ve ortada göz kırpan ay-kedi değil: neon güneş
    s = c.part("board", "tabela levhası", INK); s.py("board", [(-3300,10300),(-3900,11600),(-3300,12900),(3300,12900),(3900,11600),(3300,10300)], -420, 420, note="Tepedeki koyu tabela")
    e = c.part("board_line", "tabela çerçevesi", LIME); B = [(-3300,10300),(-3900,11600),(-3300,12900),(3300,12900),(3900,11600),(3300,10300)]; hoop(e, "board_line", move_poly(B, 0, 11600*.0, 1), [(x*.93, 11600+(z-11600)*.8) for x, z in B], -500, 500, "Neon çerçeve")
    for S, xs, col in (("a", (-2500, 1300), SKIN), ("b", (-1700, 2100), PINK), ("c", (-900, 2900), CYAN)):
        q = c.part("arrow_"+S, "yanıp sönen ok", col)
        for x in xs: q.py("arrow", [(x-450,12350),(x-100,12350),(x+300,11600),(x-100,10850),(x-450,10850),(x-50,11600)], -510, 510, note="Yanan ok" if x < 0 else "")
        c.move("arrow_"+S.upper(), ["arrow_"+S], "pulse", (0, 0, 11600), (0, 0, 1), .06, {"a": 1.4, "b": 1.8, "c": 2.2}[S])
    # asılı fenerler
    h = c.part("lamp_rods", "fener askıları", SLATE2); l = c.part("lamps", "asılı neon fenerler", ORANGE)
    for x in (-4300, -1450, 1450, 4300): h.cyl("rod", 60, 8500, 9100, 4, x, 0, note="Askı" if x < -4000 else ""); l.cone("lamp_low", 280, 7750, 430, 8100, 6, x, 0, "Neon fener" if x < -4000 else ""); l.cone("lamp_top", 430, 8100, 250, 8550, 6, x, 0)
    c.move("lamps", ["lamp_rods", "lamps"], "swing", (0, 0, 9050), (1, 0, 0), 12, .8)
    w = c.part("side_panel", "ayak ekranları", VIOLET)
    for sx in (-1, 1): w.box("side_panel", *sorted((sx*8000, sx*9000)), -1180, 1180, 1300, 3400, note="Ayak ekranı" if sx < 0 else "")
    return c

def datatower():
    c = Prop("datatower", "Veri kulesi", BIG, "break")
    b = c.part("plinth", "kaide", SLATE); b.taper("plinth", (-2700,2700,-2300,2300), 0, (-2400,2400,-2000,2000), 600, "Kaide")
    c.part("core", "parlak çekirdek", VIOLET).box("core", -900, 900, -900, 900, 400, 14300, note="Raflar arasından görünen parlak çekirdek")
    Z = (700, 3500, 6300, 9100, 11900); names = "abcde"
    for i, z in enumerate(Z):
        r = c.part("rack_"+names[i], "sunucu rafı", NIGHT2 if i % 2 == 0 else TEAL); dx = (0, 260, -260, 200, -120)[i]
        r.box("rack", -2050+dx, 2050+dx, -1750, 1750, z, z+2300, note="Sunucu rafı")
    g = c.part("leds", "yeşil ledler", LIME); h = c.part("leds_pink", "pembe ledler", PINK); s = c.part("slots", "hava yarıkları", INK)
    for i, z in enumerate(Z):
        if i == 2: continue
        dx = (0, 260, -260, 200, -120)[i]
        s.box("slot", -1750+dx, 1750+dx, -1810, 1810, z+260, z+1000, note="Koyu yarık" if i == 0 else "")
        for k, x in enumerate((-1500, -900, -300, 700)): (g if (k+i) % 3 else h).box("led", x+dx, x+dx+430, -1870, 1870, z+1350, z+1750, note="Led" if k < 2 and i == 0 else "")
    # ortadaki raf açılıp kapanan çekmece
    d = c.part("drawer", "kayan çekmece", SLATE2); d.box("drawer", -1950, 1450, -2500, -1650, 6550, 8350, note="Kayan sunucu çekmecesi")
    e = c.part("drawer_light", "çekmece ışığı", CYAN); e.py("drawer_ring", ngon(620, 8, -900, 7450), -2570, -2450, note="Dönen veri ışığı"); e.box("drawer_bar", 100, 1200, -2570, -2450, 7000, 7250, note="Işık çubuğu"); e.box("drawer_bar", 100, 900, -2570, -2450, 7600, 7850)
    c.move("drawer", ["drawer", "drawer_light"], "slide", (0, -2000, 7450), (0, 1, 0), 320, .35)
    t = c.part("dish_leg", "tepe direği", METAL); t.cyl("mast", 170, 14100, 16300, 6, note="Direk"); t.taper("cap", (-1500,1500,-1300,1300), 14150, (-900,900,-800,800), 14900, "Çatı")
    q = c.part("dish", "dönen çanak", WHITE); q.loft("dish", "xz(250)", ngon(350, 8, 0, 16500), "xz(1150)", ngon(1350, 8, 0, 16700), note="Çanak anten")
    k = c.part("dish_tip", "çanak ucu", RED); k.box("dish_tip", -170, 170, -1650, -1050, 16450, 16800, note="Kırmızı uç")
    c.move("dish", ["dish", "dish_tip"], "spin", (0, 0, 16500), (0, 0, 1), 35); return c

def noodle():
    c = Prop("noodle", "Çorbacı binası", BIG, "break")   # neon bina
    b = c.part("shop", "dükkân katı", PLUM2); b.box("shop", -3300, 3300, -2500, 2600, 0, 3600, note="Dükkân katı")
    m = c.part("middle", "orta kat", NIGHT2); m.box("middle", -2700, 3500, -2100, 2400, 3650, 7000, note="Yana kaymış orta kat")
    u = c.part("upper", "üst kat", PLUM); u.box("upper", -3100, 2300, -2300, 2200, 7050, 10200, note="Üst kat")
    w = c.part("shop_glow", "vitrin", AMBER); w.box("shop_glow", -2800, 1300, -2570, -2400, 700, 2500, note="Sıcak ışıklı vitrin"); w.py("window", ngon(720, 8, -1300, 5300), -2180, 2480, note="Yuvarlak pencere"); w.py("window", ngon(720, 8, 1000, 5300), -2180, 2480)
    q = c.part("cool_windows", "mavi pencereler", CYAN)
    for x in (-2500, -800, 900): q.box("window", x, x+1000, -2370, 2270, 7900, 9400, note="Mavi pencere" if x < -2000 else "")
    d = c.part("door", "kapı", CYAN); d.box("door", 1750, 2850, -2570, -2400, 0, 2500, note="Işıklı kapı")
    a = c.part("awning", "tente", RED); a.px("awning", [(-3700,2650),(-3700,2850),(-2400,3450),(-2400,2950)], -3500, 3500, note="Tente")
    s = c.part("awning_stripes", "tente şeritleri", WHITE)
    for x in (-2600, -1000, 600, 2200): s.px("stripe", [(-3740,2620),(-3740,2890),(-2450,3500),(-2450,3150)], x, x+700, note="Beyaz şerit" if x < -2000 else "")
    e = c.part("edges", "neon kenarlar", PINK); e.box("edge", -3380, 3580, -2580, -2380, 3480, 3700, note="Kat arası neon"); e.box("edge", -3180, 3580, -2380, -2200, 6900, 7120); e.box("edge", -3180, 2380, -2380, -2200, 10120, 10320)
    # çatıda dev çorba kâsesi
    r = c.part("bowl", "dev kâse", RED); r.cone("bowl_foot", 1000, 10150, 1000, 10600, 10, -300, 0, "Kâse ayağı"); r.cone("bowl", 1200, 10550, 2500, 12400, 10, -300, 0, "Dev çorba kâsesi")
    y = c.part("bowl_rim", "kâse kenarı", CYAN); y.cone("bowl_rim", 2580, 12250, 2620, 12550, 10, -300, 0, "Kâsenin neon kenarı")
    n = c.part("noodles", "erişteler", SKIN); n.cone("noodles", 2250, 12500, 1500, 13100, 8, -300, 0, "Erişte tepeciği")
    g = c.part("egg", "yumurta", WHITE); g.cone("egg", 620, 12800, 480, 13350, 8, 700, -900, "Yarım yumurta"); g2 = c.part("yolk", "yumurta sarısı", ORANGE); g2.cone("yolk", 330, 13300, 230, 13480, 7, 700, -900, "Sarısı")
    k = c.part("sticks", "yemek çubukları", METAL)
    for x in (-1100, -500): strut(k, "stick", (x, 300, 12700), (x+(-1900 if x < -900 else -1500), 900, 16600), 230, 230, 330, note="Yemek çubuğu" if x < -900 else "")
    c.move("sticks", ["sticks"], "swing", (-800, 400, 12900), (0, 1, 0), 8, .9)
    f = c.part("steam", "buhar", "#8FF3FF")
    for x, z in ((300, 13900), (1000, 14700), (400, 15500)): f.cone("puff", 260, z, 430, z+300, 6, x, 200, "Neon buhar" if z < 14000 else ""); f.cone("puff_top", 430, z+300, 200, z+620, 6, x, 200)
    c.move("steam", ["steam"], "slide", (0, 200, 14500), (0, 0, 1), 380, .5); return c

def arcade():
    c = Prop("arcade", "Oyun salonu", BIG, "break")   # dev oyun makinesi biçiminde bina
    prof = [(-2600,0),(-2600,3300),(-3500,4300),(-3500,4800),(-1700,5600),(-1100,10200),(-2600,10900),(-2600,12900),(2400,12900),(2400,0)]
    c.part("core", "koyu iç", CORE).box("core", -2700, 2700, -900, 2000, 200, 12300, note="Kırılınca görünen koyu iç")
    for S, x0, x1 in (("l", -3400, -2900), ("r", 2900, 3400)): c.part("side_"+S, "yan duvar", PLUM2).px("side_wall", prof, x0, x1, note="Oyun makinesi biçimli yan duvar")
    lo = c.part("lower", "alt gövde", NIGHT2); lo.box("lower", -2900, 2900, -2350, 2200, 0, 3500, note="Alt gövde")
    ba = c.part("back", "arka gövde", NIGHT); ba.box("back", -2900, 2900, -700, 2200, 3550, 12600, note="Arka gövde")
    dk = c.part("deck", "kumanda masası", SLATE2); dk.px("deck", [(-3350,4300),(-3350,4650),(-1600,5400),(-1600,4300)], -2900, 2900, note="Eğik kumanda masası")
    sc = c.part("screen", "ekran", INK); sc.px("screen", [(-1500,5650),(-900,10050),(-600,10050),(-600,5650)], -2650, 2650, note="Eğik dev ekran")
    # ekranda özgün piksel surat
    px = c.part("pixels", "ekrandaki piksel surat", LIME); y = lambda z: -1500+(z-5650)*600/4400
    def cell(p, x0, x1, z0, z1, n=""): p.px("pixel", [(y(z0)-90, z0), (y(z1)-90, z1), (y(z1)+250, z1), (y(z0)+250, z0)], x0, x1, note=n)
    cell(px, -1500, -700, 8200, 9300, "Göz"); cell(px, 700, 1500, 8200, 9300); cell(px, -1100, 1100, 6500, 6950, "Gülümseme"); cell(px, -1650, -1100, 6900, 7400); cell(px, 1100, 1650, 6900, 7400)
    mq = c.part("marquee", "ışıklı tabela", PINK); mq.box("marquee", -2800, 2800, -2500, -800, 11050, 12750, note="Işıklı üst tabela")
    st = c.part("marquee_star", "tabeladaki yıldızlar", SKIN)
    for x in (-1800, 0, 1800): st.py("star", [(x+(620 if i % 2 == 0 else 260)*math.sin(math.pi*i/4), 11900+(620 if i % 2 == 0 else 260)*math.cos(math.pi*i/4)) for i in range(8)], -2600, -2400, note="Parlak yıldız" if x < 0 else "")
    c.move("stars", ["marquee_star"], "pulse", (0, -2500, 11900), (0, 0, 1), .07, 1.6)
    jb = c.part("stick", "oyun kolu", METAL); strut(jb, "stick", (-1500, -2550, 4700), (-1500, -2550, 6300), 230, note="Dev oyun kolu"); jr = c.part("stick_ball", "kolun topu", RED); jr.cone("ball_low", 330, 6150, 560, 6500, 8, -1500, -2550, "Kırmızı top"); jr.cone("ball_top", 560, 6500, 300, 7000, 8, -1500, -2550)
    c.move("stick", ["stick", "stick_ball"], "swing", (-1500, -2550, 4850), (0, 1, 0), 17, .9)
    bt = c.part("buttons", "düğmeler", CYAN)
    for x, y0 in ((400, -2850), (1300, -2650), (2200, -2450)): bt.cyl("button", 330, 4600, 5350+(y0+2850)*.4, 8, x, y0, note="Dev düğme" if x < 500 else "")
    dr = c.part("door", "giriş", AMBER); dr.box("door", -1000, 1000, -2430, -2250, 0, 2400, note="Işıklı giriş"); 
    ed = c.part("edges", "neon kenarlar", CYAN)
    for x in (-3400, 2900): ed.px("edge", [(-2700,3300),(-3620,4270),(-3620,4870),(-1810,5670),(-1210,10150),(-1090,10150),(-1690,5530),(-3500,4730),(-3500,4330),(-2600,3400)], x, x+500, note="Yan duvarın neon kenarı" if x < 0 else "")
    co = c.part("coin", "jeton yuvaları", LIME); co.box("coin", -2300, -1700, -2430, -2250, 1500, 2500, note="Jeton yuvası"); co.box("coin", 1700, 2300, -2430, -2250, 1500, 2500); return c

def monorail():
    c = Prop("monorail", "Tek ray", MEDIUM, "break")   # köprü: yol kenarında ray parçası
    r = c.part("rail", "ray kirişi", SLATE2); r.box("rail", -5800, 5800, -420, 420, 5200, 6000, note="Ray kirişi")
    for sx, S in ((-1, "l"), (1, "r")):
        p = c.part("pier_"+S, "ayak", NIGHT2); x = sx*3700; p.taper("pier", (x-900,x+900,-900,900), 0, (x-420,x+420,-420,420), 4300, "Ayak"); p.py("head", [(x-420,4250),(x+420,4250),(x+1100,5250),(x-1100,5250)], -500, 500, note="Ayak başlığı")
        q = c.part("pier_line_"+S, "ayak ışığı", PINK); q.taper("pier_line", (x-860,x+860,-860,860), 900, (x-830,x+830,-830,830), 1200, "Ayak halkası")
    e = c.part("rail_line", "ray ışığı", CYAN); e.box("rail_line", -5800, 5800, -480, 480, 5500, 5650, note="Rayın neon çizgisi")
    t = c.part("pod", "vagon", WHITE); t.py("pod", [(-2400,6050),(-2700,6700),(-1900,8000),(1900,8000),(2700,6700),(2400,6050)], -950, 950, note="Vagon")
    w = c.part("pod_windows", "vagon camları", AMBER)
    for x in (-1650, -500, 650): w.box("window", x, x+950, -1000, 1000, 6950, 7650, note="Sıcak ışıklı cam" if x < -1000 else "")
    l = c.part("pod_line", "vagon şeridi", PINK); l.box("pod_line", -2350, 2350, -1010, 1010, 6450, 6620, note="Vagon şeridi"); l.box("tail_light", -2720, -2400, -500, 500, 6560, 6900, note="Arka ışık"); l.box("tail_light", 2400, 2720, -500, 500, 6560, 6900)
    c.move("pod", ["pod", "pod_windows", "pod_line"], "slide", (0, 0, 6050), (1, 0, 0), 2600, .16); return c

def transformer():
    c = Prop("transformer", "Trafo", MEDIUM, "burst")
    b = c.part("pad", "beton kaide", SLATE); b.box("pad", -2300, 2300, -1500, 1500, 0, 350, note="Beton kaide")
    t = c.part("tank", "trafo kazanı", TEAL); t.box("tank", -1500, 1500, -850, 850, 300, 2900, note="Kazan")
    f = c.part("fins", "soğutma kanatları", SLATE2)
    for x in (-1250, -650, 650, 1250): f.box("fin", x-110, x+110, -1250, 1250, 600, 2600, note="Soğutma kanadı" if x < -1000 else "")
    s = c.part("bolt_plate", "uyarı levhası", INK); s.py("plate", [(-480,1050),(480,1050),(480,2400),(-480,2400)], -960, -800, note="Uyarı levhası")
    z = c.part("bolt", "şimşek işareti", SKIN); z.py("bolt", [(120,2300),(-300,1650),(-30,1650),(-150,1130),(320,1830),(40,1830)], -1010, -900, note="Şimşek işareti")
    i = c.part("insulators", "yalıtkanlar", WHITE); g = c.part("coils", "parlak bobinler", CYAN)
    for x in (-1000, 0, 1000):
        i.cone("insulator", 280, 2850, 180, 3300, 8, x, 0, "Yalıtkan" if x < 0 else ""); i.cyl("insulator_rod", 110, 3250, 4500, 6, x, 0)
        for z0 in (3350, 3750, 4150): g.cone("coil", 330, z0, 330, z0+190, 8, x, 0, "Parlak bobin" if x < 0 and z0 < 3400 else "")
    c.move("hum", ["coils"], "pulse", (0, 0, 3850), (0, 0, 1), .05, 4)
    k = c.part("caps", "bobin başlıkları", VIOLET)
    for x in (-1000, 0, 1000): k.cone("cap_ball", 180, 4450, 300, 4650, 6, x, 0, "Parlak uç" if x < 0 else ""); k.cone("cap_top", 300, 4650, 130, 4900, 6, x, 0)
    a = c.part("fan_box", "fan kutusu", SLATE); a.box("fan_box", 1500, 2150, -700, 700, 700, 2100, note="Fan kutusu"); e = c.part("pad_line", "kaide ışığı", ORANGE); e.box("pad_line", -2350, 2350, -1550, 1550, 170, 270, note="Uyarı çizgisi"); return c

def vending():
    c = Prop("vending", "Otomat", MEDIUM, "break")
    b = c.part("cabinet", "otomat gövdesi", RED); b.box("cabinet_back", -1200, 1200, 200, 900, 150, 4100, note="Arka gövde"); b.box("cabinet_left", -1200, -950, -900, 250, 150, 4100, note="Sol yan"); b.box("cabinet_right", 450, 1200, -900, 250, 150, 4100, note="Sağ kumanda sütunu"); b.box("cabinet_low", -1000, 500, -900, 250, 150, 1150, note="Alt gövde"); b.box("cabinet_top", -1000, 500, -900, 250, 3850, 4100)
    f = c.part("feet", "ayaklar", INK); f.box("feet", -1100, 1100, -800, 800, 0, 200, note="Ayak"); f.box("tray", -800, 300, -960, -850, 450, 850, note="Alma gözü")
    g = c.part("inside", "ışıklı iç", "#8FF3FF"); g.box("inside", -960, 460, 120, 230, 1140, 3860, note="Işıklı iç duvar")
    s = c.part("shelves", "raflar", METAL)
    for z in (1200, 2070, 2940): s.box("shelf", -970, 470, -700, 160, z, z+90, note="Raf" if z < 1300 else "")
    for S, col, xs in (("a", PINK, ((-780, 0), (-250, 1), (280, 2))), ("b", LIME, ((-250, 0), (280, 1), (-780, 2))), ("c", ORANGE, ((280, 0), (-780, 1), (-250, 2)))):
        q = c.part("cans_"+S, "içecek kutuları", col)
        for x, k in xs: q.cyl("can", 185, 1280+k*870, 1840+k*870, 8, x, -430, note="İçecek kutusu" if k == 0 else "")
    c.move("cans_drop", ["cans_a"], "slide", (0, -430, 1500), (0, 0, 1), 45, 2.0)
    p = c.part("buttons", "seçim düğmeleri", CYAN)
    for z in (2100, 2450, 2800): p.box("button", 620, 1030, -960, -850, z, z+200, note="Düğme" if z < 2200 else "")
    d = c.part("display", "gösterge", SKIN); d.box("display", 600, 1050, -960, -850, 3150, 3550, note="Gösterge"); 
    t = c.part("sign", "tepe tabelası", INK); t.box("sign", -1250, 1250, -500, 500, 4050, 5000, note="Tepe tabelası"); e = c.part("sign_line", "tabela çerçevesi", CYAN); frame4(e, "sign_line", -1320, 1320, 4060, 5070, 110, -580, 580, "Neon çerçeve")
    k = c.part("drop", "damla işareti", PINK); k.py("drop", [(0,4900),(230,4550),(210,4330),(0,4230),(-210,4330),(-230,4550)], -590, 590, note="Damla işareti"); k.py("dot", ngon(120, 6, -700, 4540), -590, 590, note="Nokta"); k.py("dot", ngon(120, 6, 700, 4540), -590, 590); return c

def flysign():
    c = Prop("flysign", "Uçan tabela", MEDIUM, "topple")
    b = c.part("dock", "şarj istasyonu", SLATE); b.cone("dock", 1100, 0, 900, 350, 8, note="Yerdeki şarj istasyonu"); r = c.part("dock_ring", "istasyon ışığı", CYAN); r.cone("dock_ring", 780, 340, 700, 440, 8, note="Işık halkası"); t = c.part("tether", "bağ kablosu", METAL); t.cyl("tether", 55, 400, 4600, 5, note="İnce bağ kablosu")
    d = c.part("hub", "taşıyıcı gövde", NIGHT2); d.cone("hub_low", 500, 7900, 900, 8250, 8, note="Uçan taşıyıcı"); d.cone("hub_top", 900, 8250, 500, 8700, 8)
    d.box("arm", -2600, 2600, -110, 110, 8170, 8330, note="Pervane kolu")
    e = c.part("eye", "taşıyıcının gözü", LIME); e.box("eye", -420, 420, -900, -600, 8180, 8420, note="Parlak göz")
    g = c.part("guards", "pervane halkaları", PINK)
    for x in (-2600, 2600): hoop(g, "guard", ngon(1150, 8, x, 0), ngon(1000, 8, x, 0), 8250, 8480, "Neon koruma halkası" if x < 0 else "", axis="z"); d.cyl("motor", 190, 8100, 8480, 6, x, 0, note="Motor" if x < 0 else ""); d.box("guard_bar", x-1040, x+1040, -60, 60, 8190, 8290, note="Halka taşıyıcı" if x < 0 else "")
    for S, x in (("L", -2600), ("R", 2600)):
        p = c.part("rotor_"+S.lower(), "pervane", WHITE); p.pz("rotor", star(150, 930, 3, x, 0, .5), 8500, 8560, note="Dönen pervane"); c.move("rotor_"+S, ["rotor_"+S.lower()], "spin", (x, 0, 8530), (0, 0, 1), 900 if S == "L" else -900)
    # sallanan tabela: neon balık kılçığı değil, dilim karpuz
    h = c.part("hanger", "tabela askıları", METAL)
    for x in (-1300, 1300): h.box("hanger", x-50, x+50, -50, 50, 7100, 8200, note="Askı" if x < 0 else "")
    s = c.part("panel", "tabela levhası", INK); s.box("panel", -2000, 2000, -200, 200, 4550, 7200, note="Koyu tabela"); f = c.part("panel_line", "tabela çerçevesi", CYAN); frame4(f, "panel_line", -2080, 2080, 4470, 7280, 150, -280, 280, "Neon çerçeve")
    m = c.part("melon_rind", "karpuz kabuğu", LIME); arc = lambda R: [(R*math.cos(math.pi*(1+i/8)), 6500+R*math.sin(math.pi*(1+i/8))) for i in range(9)]
    hoop(m, "rind", arc(1450), arc(1230), -300, 300, "Yeşil kabuk", closed=False); n = c.part("melon", "karpuz dilimi", RED); n.py("melon", arc(1130), -300, 300, note="Kırmızı dilim"); o = c.part("seeds", "çekirdekler", WHITE)
    for x, z in ((-520, 6150), (0, 6000), (520, 6150)): o.py("seed", [(x,z+190),(x+90,z-60),(x,z-150),(x-90,z-60)], -340, 340, note="Çekirdek" if x < 0 else "")
    c.move("sign_swing", ["hanger", "panel", "panel_line", "melon_rind", "melon", "seeds"], "swing", (0, 0, 8150), (0, 1, 0), 7, .6); return c

def catsign():
    c = Prop("catsign", "Kedi tabelası", MEDIUM, "break")   # tabela: el sallayan neon kedi
    p = c.part("posts", "direkler", SLATE2); p.box("post", -1700, -1400, 100, 400, 0, 4000, note="Direk"); p.box("post", 1400, 1700, 100, 400, 0, 4000); p.box("foot", -1950, -1150, -300, 800, 0, 300, note="Ayak"); p.box("foot", 1150, 1950, -300, 800, 0, 300)
    b = c.part("panel", "koyu levha", INK); b.py("panel", [(-2500,3300),(2500,3300),(2900,3900),(2900,8500),(2200,9200),(-2200,9200),(-2900,8500),(-2900,3900)], 0, 400, note="Koyu levha")
    O = [(-2500,3300),(2500,3300),(2900,3900),(2900,8500),(2200,9200),(-2200,9200),(-2900,8500),(-2900,3900)]; e = c.part("line", "neon çerçeve", VIOLET); hoop(e, "line", [(x*1.03, 6250+(z-6250)*1.03) for x, z in O], [(x*.95, 6250+(z-6250)*.95) for x, z in O], -80, 480, "Neon çerçeve")
    k = c.part("cat", "neon kedi", CYAN); k.py("cat_head", [(-1500,7900),(-1550,8900),(-900,8450),(300,8450),(950,8900),(900,7900),(700,6900),(200,6500),(-800,6500),(-1300,6900)], -200, 100, note="Kedi başı"); k.py("cat_body", [(-1100,6550),(500,6550),(900,5500),(900,4100),(-1500,4100),(-1500,5500)], -200, 100, note="Oturan gövde")
    f = c.part("cat_face", "kedinin yüzü", INK); f.py("eye", [(-1050,7600),(-850,7850),(-650,7600),(-720,7530),(-850,7680),(-980,7530)], -280, -100, note="Gülen göz"); f.py("eye", [(50,7600),(250,7850),(450,7600),(380,7530),(250,7680),(120,7530)], -280, -100); f.py("mouth", [(-480,7250),(-120,7250),(-300,7000)], -280, -100, note="Burun")
    n = c.part("cat_pink", "kedinin pembe yerleri", PINK); n.py("ear_in", [(-1400,8250),(-1420,8650),(-1080,8420)], -280, -100, note="Kulak içi"); n.py("ear_in", [(800,8250),(820,8650),(480,8420)], -280, -100); n.py("collar", [(-1130,6420),(530,6420),(600,6700),(-1200,6700)], -300, -100, note="Tasma"); n.py("cheek", ngon(170, 6, -1150, 7250), -280, -100, note="Yanak"); n.py("cheek", ngon(170, 6, 550, 7250), -280, -100)
    g = c.part("bell", "çıngırak", SKIN); g.py("bell", ngon(320, 8, -300, 6250), -340, -100, note="Çıngırak"); g.py("coin", [(-900,4500),(300,4500),(300,5500),(-900,5500)], -280, -100, note="Parlak levha")
    a = c.part("paw", "sallanan pati", CYAN); a.py("paw", [(850,5700),(1300,5550),(1900,7000),(2250,7300),(2250,8000),(1700,8250),(1300,7900),(1350,7300)], -420, -240, note="Kalkık pati"); a2 = c.part("paw_pad", "pati yastığı", PINK); a2.py("paw_pad", ngon(260, 6, 1780, 7720), -480, -300, note="Pati yastığı")
    c.move("paw", ["paw", "paw_pad"], "swing", (1050, -300, 5750), (0, 1, 0), 15, 1.1); return c

def cablepole():
    c = Prop("cablepole", "Kablo direği", MEDIUM, "topple")
    p = c.part("pole", "direk", SLATE2); p.cone("pole", 330, 0, 200, 9600, 8, note="Direk"); q = c.part("collar", "direk kuşağı", AMBER); q.cone("collar", 360, 700, 350, 1000, 8, note="Uyarı kuşağı"); q.cone("collar", 350, 1300, 340, 1600, 8)
    a = c.part("arms", "traversler", PLUM2); a.box("arm", -2600, 2600, -130, 130, 8700, 8980, note="Travers"); a.box("arm", -1900, 1900, -130, 130, 7500, 7760)
    i = c.part("insulators", "parlak yalıtkanlar", CYAN)
    for x, z in ((-2350, 8950), (-1300, 8950), (1300, 8950), (2350, 8950), (-1700, 7730), (1700, 7730)): i.cone("insulator", 210, z, 130, z+480, 6, x, 0, "Yalıtkan" if x == -2350 else "")
    t = c.part("box", "trafo kutusu", TEAL); t.cyl("can", 620, 5300, 7000, 8, 850, 0, note="Direk trafosu"); b = c.part("box_line", "kutu ışığı", LIME); b.cone("can_line", 660, 6000, 660, 6250, 8, 850, 0, "Kutu ışığı")
    m = c.part("meter", "sayaç dolabı", NIGHT2); m.box("meter", -900, -150, -420, 420, 2300, 3700, note="Sayaç dolabı"); d = c.part("meter_glow", "sayaç ekranı", ORANGE); d.box("meter_glow", -800, -300, -490, -380, 2900, 3450, note="Sayaç ekranı")
    # sarkan kablolar: bükülmeyen kısa parçalar
    for S, sx, col in (("L", -1, PINK), ("R", 1, VIOLET)):
        k = c.part("cable_"+S.lower(), "sarkan ışıklı kablo", col); Z = lambda u: 9250-1750*4*u*(1-u) if u < .5 else 7500
        P0 = [(sx*(2350-u*4.2*560), 9100-2500*u*(1-u)*2.2) for u in (0, .25, .5, .75, 1)]
        k.py("cable", [(x, z+70) for x, z in P0]+[(x, z-70) for x, z in P0[::-1]] if sx < 0 else [(x, z+70) for x, z in P0[::-1]]+[(x, z-70) for x, z in P0], -330 if sx < 0 else 200, -210 if sx < 0 else 320, note="Sarkan kablo")
    l = c.part("lamp_arm", "lamba kolu", SLATE); l.py("lamp_arm", [(0,4500),(0,4800),(-2300,5350),(-2300,5150)], -110, 110, note="Lamba kolu"); h = c.part("lamp", "lamba", SKIN); h.cone("lamp", 480, 4750, 260, 5180, 6, -2250, 0, "Sallanan lamba")
    c.move("lamp", ["lamp"], "swing", (-2250, 0, 5250), (0, 1, 0), 13, .9); return c

def laserfence():
    c = Prop("laserfence", "Işın çiti", SMALL, "break")
    for sx, S in ((-1, "l"), (1, "r")):
        p = c.part("post_"+S, "çit direği", SLATE2); x = sx*2000; p.taper("post", (x-330,x+330,-330,330), 0, (x-210,x+210,-210,210), 2300, "Çit direği"); q = c.part("tip_"+S, "direk ışığı", VIOLET); q.cone("tip", 330, 2280, 160, 2650, 6, x, 0, "Parlak uç")
    for S, z, col, v in (("a", 550, PINK, 1.6), ("b", 1150, CYAN, 2.0), ("c", 1750, PINK, 2.4)):
        b = c.part("beam_"+S, "ışık çubuğu", col); b.box("beam", -1900, 1900, -55, 55, z-55, z+55, note="Işık çubuğu"); c.move("beam_"+S.upper(), ["beam_"+S], "slide", (0, 0, z), (0, 0, 1), 90, v)
    return c

def barrier():
    c = Prop("barrier", "Neon bariyer", SMALL, "break")
    b = c.part("body_low", "bariyer gövdesi", NIGHT2); b.px("barrier", [(-650,0),(-650,250),(-300,650),(-220,1250),(220,1250),(300,650),(650,250),(650,0)], -2000, 2000, note="Bariyer gövdesi")
    p = c.part("panel", "ok levhası", INK); p.box("panel", -1900, 1900, -130, 130, 1230, 2300, note="Ok levhası")
    a = c.part("arrows", "akan oklar", ORANGE)
    for x in (-1300, 0, 1300): a.py("arrow", [(x-420,2200),(x-60,2200),(x+400,1770),(x-60,1340),(x-420,1340),(x+20,1770)], -200, 200, note="Ok" if x < 0 else "")
    c.move("arrows", ["arrows"], "pulse", (0, 0, 1770), (0, 0, 1), .06, 2)
    e = c.part("line", "alt ışık", CYAN); e.box("line", -2060, 2060, -330, 330, 560, 680, note="Alt neon çizgi"); return c

def lightpole():
    c = Prop("lightpole", "Işıklı direk", SMALL, "topple")
    b = c.part("foot", "direk ayağı", SLATE); b.cone("foot", 520, 0, 360, 500, 6, note="Ayak"); p = c.part("pole", "direk", NIGHT2); p.py("pole", [(-150,450),(150,450),(150,5600),(1000,6900),(800,7050),(-150,5700)], -130, 130, note="Kırık çizgili direk")
    l = c.part("strip", "direk ışığı", VIOLET); l.box("strip", -70, 70, -190, 190, 900, 5300, note="Direk boyunca ışık")
    r = c.part("ring", "ışık halkası", CYAN); H = lambda R: ngon(R, 6, 1500, 6900); hoop(r, "ring", H(900), H(640), -140, 140, "Altıgen lamba")
    k = c.part("heart", "lamba çekirdeği", WHITE); k.py("heart", ngon(330, 6, 1500, 6900), -90, 90, note="Lamba çekirdeği"); r.box("heart_arm", 1440, 1560, -60, 60, 6200, 6700, note="Çekirdek taşıyıcı")
    c.move("heart", ["heart"], "pulse", (1500, 0, 6900), (0, 0, 1), .14, 1.2); return c

def cooler():
    c = Prop("cooler", "Soğutucu tankı", SMALL, "burst")
    b = c.part("tank_low", "alt kabuk", SLATE2); b.cone("tank_low", 720, 0, 800, 550, 8, note="Alt kabuk"); g = c.part("liquid", "parlak sıvı", LIME); g.cyl("liquid", 700, 520, 1750, 8, note="Parlak soğutma sıvısı"); t = c.part("tank_top", "üst kabuk", SLATE2); t.cone("tank_top", 800, 1720, 560, 2250, 8, note="Üst kabuk")
    r = c.part("ribs", "koruma çubukları", NIGHT2)
    for x, y in ((-560, -560), (560, -560), (560, 560), (-560, 560)): r.box("rib", x-90, x+90, y-90, y+90, 450, 1850, note="Koruma çubuğu" if x+y < -1000 else "")
    v = c.part("valve", "vana", PINK); v.cyl("valve_neck", 150, 2200, 2500, 6, note="Vana boynu"); v.pz("valve", star(130, 420, 4, 0, 0, .6), 2480, 2600, note="Vana çarkı"); c.move("valve", ["valve"], "spin", (0, 0, 2550), (0, 0, 1), 80); return c

def robot():
    c = Prop("robot", "Süpürge robot", SMALL, "break")
    b = c.part("robot_low", "robot gövdesi", WHITE); b.cone("robot_low", 850, 220, 800, 900, 8, note="Gövde"); b.cone("robot_top", 800, 900, 450, 1400, 8, note="Kubbe")
    f = c.part("visor", "yüz ekranı", INK); f.box("visor", -480, 480, -830, -500, 620, 1100, note="Yüz ekranı"); e = c.part("eyes", "gözler", CYAN); e.box("eye", -330, -110, -880, -780, 750, 1000, note="Göz"); e.box("eye", 110, 330, -880, -780, 750, 1000)
    s = c.part("brush", "dönen fırça", PINK); s.pz("brush", star(500, 1150, 6, 0, 0, .55), 60, 210, note="Dönen fırça"); s.cyl("brush_hub", 520, 100, 240, 6)
    a = c.part("antenna", "anten", ORANGE); a.cyl("antenna", 45, 1350, 1850, 4, note="Anten"); a.cone("antenna_ball", 150, 1800, 90, 2050, 6, note="Anten ucu")
    c.move("brush", ["brush"], "spin", (0, 0, 130), (0, 0, 1), 260); c.move("bob", ["antenna"], "swing", (0, 0, 1380), (0, 1, 0), 12, 1.7); return c

ALL = [holotower, neonarch, datatower, noodle, arcade, monorail, transformer, vending, flysign, catsign, cablepole, laserfence, barrier, lightpole, cooler, robot]
PLACES = {"neonarch": (0, 26000), "holotower": (-22000, 26000), "datatower": (19000, 25000), "noodle": (-15000, 12000), "arcade": (-5500, 13000), "monorail": (6500, 13000), "catsign": (17500, 12500),
          "cablepole": (-20500, 1000), "flysign": (-12500, 1000), "transformer": (-5500, 1000), "vending": (0, 1000), "laserfence": (5000, 500), "barrier": (11000, 500), "lightpole": (15500, 500), "cooler": (-3000, -5500), "robot": (1500, -5500)}
if __name__ == "__main__": main(ALL, "Neon Gece çevresi", PLACES)
