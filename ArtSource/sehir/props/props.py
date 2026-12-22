import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
BRICK, CREAM, CONC, DARK, GLASS = "#C65A3E", "#F3E3C3", "#AEB7C4", "#3A3F4A", "#27405C"
YEL, BLUE, RED, WHITE, LIT, GREEN, SLATE = "#FFD21F", "#2F6BFF", "#FF5A3C", "#F4F6FA", "#FFE58A", "#57A84D", "#5B6472"

def apartment():
    c = Prop("apartment", "Tuğla apartman", BIG)
    b = c.part("body", "tuğla gövde", BRICK)
    b.box("block", -5000, 5000, -4000, 4000, 0, 15600, note="Beş katlı kütle")
    b.box("chimney", 2600, 3500, 1600, 2500, 15600, 17900, note="Baca")
    t = c.part("trim", "taş kuşaklar", CREAM)
    t.box("plinth", -5150, 5150, -4150, 4150, 0, 700, note="Taş kaide")
    for z in (3600, 9600): t.box("belt", -5120, 5120, -4120, 4120, z, z+260, note="Kat kuşağı" if z == 3600 else "")
    t.taper("cornice", (-5100, 5100, -4100, 4100), 15000, (-5500, 5500, -4500, 4500), 15600, "Dışa açılan saçak")
    t.box("parapet", -5500, 5500, -4500, 4500, 15600, 16150)
    z = (4500, 7300, 10500, 13100)
    c.bars("panes", "ön ve arka pencereler", GLASS, (-3700, 0, 3700), z, 1300, 1500, -4060, 4060)
    c.bars("panes_side", "yan pencereler", GLASS, (-2200, 0, 2200), z, 1100, 1500, -5060, 5060, "x")
    c.bars("lit", "ışığı yanan pencereler", LIT, (-1850, 1850), z[1:3], 900, 1500, -4060, 4060)
    d = c.part("balcony", "balkonlar", DARK)
    for i, zz in enumerate(z[:3]):
        for x in (-3700, 3700):
            d.box("balcony", x-1000, x+1000, -5050, -3990, zz-250, zz+620, note="Balkon" if i == 0 and x < 0 else "")
    d.box("door", -800, 800, -4220, -3900, 0, 2700, note="Giriş kapısı")
    a = c.part("awning", "giriş tentesi", BLUE)
    a.px("awning", [(-5300, 2750), (-5300, 2950), (-3990, 3480), (-3990, 2750)], -1500, 1500, note="Eğimli tente")
    a.cone("tank_roof", 1250, 18900, 150, 19900, 8, -2300, 900, "Su deposunun külahı")
    w = c.part("tank", "çatı su deposu", "#8A5A33")
    w.cyl("tank", 1100, 17000, 18900, 8, -2300, 900, "Ahşap depo")
    w.box("stand", -3000, -1600, 200, 1600, 15600, 17000, note="Depo ayağı")
    return c

def office():
    c = Prop("office", "Cam ofis kulesi", BIG)
    b = c.part("body", "cam gövde", "#3E7FC4")
    b.box("tower", -5000, 5000, -5000, 5000, 0, 25000, note="Ana kule")
    b.box("top", -3300, 3300, -3300, 3300, 25000, 31000, note="Geri çekilen üst katlar")
    s = c.part("slabs", "kat bantları", WHITE)
    for i in range(7): s.box("slab", -5180, 5180, -5180, 5180, 3900+i*3000, 4500+i*3000, note="Kat bandı" if i == 0 else "")
    s.box("roof", -5300, 5300, -5300, 5300, 24600, 25500, note="Teras parapeti")
    for z in (27200, 29200): s.box("slab_top", -3450, 3450, -3450, 3450, z, z+500)
    s.box("crown", -3600, 3600, -3600, 3600, 30800, 31500)
    f = c.part("fins", "köşe kolonları", SLATE)
    for x in (-5250, 4450):
        for y in (-5250, 4450): f.box("pier", x, x+800, y, y+800, 0, 24600, note="Köşe kolonu" if x < 0 and y < 0 else "")
    f.box("lobby", -4450, 4450, -5230, -4900, 0, 700, note="Lobi eşiği")
    f.cyl("mast", 180, 31500, 37000, 6, 0, 0, "Anten")
    y = c.part("accent", "sarı işaretler", YEL)
    y.box("canopy", -2600, 2600, -7000, -4900, 3000, 3400, note="Giriş saçağı")
    y.box("stripe", -1500, -500, -5320, -4900, 4600, 24500, note="Cephe boyunca ışık şeridi")
    y.pz("helipad", ngon(2300, 8), 31500, 31640, note="Çatı pisti")
    r = c.part("beacon", "ikaz ışığı", RED); r.cone("beacon", 420, 36900, 200, 37700, 6, note="Tepe ışığı")
    d = c.part("door", "giriş camı", GLASS); d.box("doors", -2200, 2200, -5120, -4900, 0, 2900, note="Cam kapı")
    return c

def deco():
    c = Prop("deco", "Basamaklı kule", BIG)
    b = c.part("body", "taş gövde", CREAM)
    b.box("base", -5500, 5500, -4500, 4500, 0, 9000, note="Geniş taban")
    b.box("shaft", -4000, 4000, -3400, 3400, 9000, 21000, note="Orta kütle")
    b.box("top", -2500, 2500, -2200, 2200, 21000, 27000, note="Üst kütle")
    t = c.part("trim", "bakır saçaklar", "#2E9E8F")
    for q, z in (((5500, 4500), 9000), ((4000, 3400), 21000)):
        t.taper("ledge", (-q[0]-80, q[0]+80, -q[1]-80, q[1]+80), z-500, (-q[0]-380, q[0]+380, -q[1]-380, q[1]+380), z+150, "Basamak saçağı" if z == 9000 else "")
    t.taper("roof", (-2900, 2900, -2600, 2600), 27000, (-500, 500, -448, 448), 31500, "Sivri bakır çatı")
    t.cyl("spire", 170, 31500, 35000, 6, note="Tepe oku")
    c.bars("panes", "dikey pencere şeritleri", GLASS, (-2700, -900, 900, 2700), (10200,), 850, 9800, -3480, 3480)
    c.bars("panes_side", "yan pencere şeritleri", GLASS, (-2000, 0, 2000), (10200,), 850, 9800, -4080, 4080, "x")
    c.bars("base_panes", "alt kat pencereleri", GLASS, (-4200, -2500, 2500, 4200), (1500, 5200), 1000, 2600, -4580, 4580)
    c.bars("lit", "ışıklı üst pencereler", LIT, (-1500, 0, 1500), (22200,), 700, 3800, -2280, 2280)
    c.bars("base_side", "alt yan pencereler", GLASS, (-2800, 0, 2800), (5200,), 1200, 2600, -5580, 5580, "x")
    d = c.part("door", "giriş", DARK)
    d.py("arch", [(-1400, 0), (1400, 0), (1400, 3000), (800, 4000), (-800, 4000), (-1400, 3000)], -4700, -4300, note="Pahlı kemerli kapı")
    r = c.part("clock", "saat", YEL); r.py("clock", ngon(1150, 8, 0, 7000), -4750, -4400, note="Sekizgen saat")
    h = c.part("hands", "akrep yelkovan", DARK); h.box("minute", -90, 90, -4840, -4700, 6950, 7850); h.box("hour", 100, 700, -4840, -4700, 6910, 7090)
    return c

def loft():
    c = Prop("loft", "Çatı katlı atölye", BIG)
    b = c.part("body", "tuğla gövde", "#8E4A3A")
    b.box("hall", -7000, 7000, -4500, 4500, 0, 7600, note="Alçak ve geniş kütle")
    for i in range(3):
        x = -7000+i*4666.6667
        b.py("sawtooth", [(x, 7600), (x+4600, 7600), (x+4600, 7700), (x, 10200)], -4500, 4500, note="Testere dişi çatı" if i == 0 else "")
    g = c.part("skylights", "çatı ışıklıkları", LIT)
    for i in range(3):
        x = -7000+i*4666.6667
        g.box("skylight", x-70, x+200, -3800, 3800, 8000, 9500, note="Dik cam yüz" if i == 0 else "")
    t = c.part("trim", "açık renk parçalar", CREAM)
    t.box("belt", -7130, 7130, -4630, 4630, 3700, 4000, note="Kat kuşağı")
    t.box("plinth", -7130, 7130, -4630, 4630, 0, 450)
    c.bars("panes", "büyük atölye pencereleri", GLASS, (-5200, -1750, 1750, 5200), (4600,), 2500, 2100, -4570, 4570)
    c.bars("panes_side", "yan pencereler", GLASS, (-2300, 2300), (1100, 4600), 2600, 2000, -7070, 7070, "x")
    d = c.part("steel", "çelik parçalar", DARK, steel=True)
    for x in (-5200, -1750, 1750, 5200): d.box("mullion", x-60, x+60, -4640, -4500, 4600, 6700, note="Pencere kayıtları" if x == -5200 else "")
    d.box("mullion_row", -6450, 6450, -4640, -4500, 5600, 5720)
    for x in (-4300, 1300): d.box("sign_leg", x, x+300, -4300, -4000, 7600, 11400, note="Tabela ayağı" if x < 0 else "")
    s = c.part("shutter", "kepenkler", BLUE)
    for x in (-4200, 0): s.box("shutter", x-1500, x+1500, -4640, -4400, 0, 3200, note="Kepenk kapı" if x < 0 else "")
    y = c.part("billboard", "çatı tabelası", YEL); y.box("board", -5600, 2600, -4550, -4300, 9000, 12600, note="Dev tabela")
    k = c.part("chevron", "tabela okları", DARK)
    for i in range(3):
        x = -4300+i*2100
        k.py("arrow", [(x, 9500), (x+700, 9500), (x+1600, 10800), (x+700, 12100), (x, 12100), (x+900, 10800)], -4650, -4500, note="Yön okları" if i == 0 else "")
    w = c.part("door", "personel kapısı", RED); w.box("door", 4300, 5500, -4640, -4400, 0, 2500)
    return c

def shop():
    c = Prop("shop", "Köşe dükkânı", BIG)
    b = c.part("body", "gövde", "#F2B8A0")
    b.box("block", -4500, 4500, -3200, 3200, 0, 5400, note="Tek katlı kütle")
    t = c.part("trim", "beyaz çerçeveler", WHITE)
    t.box("plinth", -4600, 4600, -3300, 3300, 0, 400, note="Kaide")
    t.box("parapet", -4750, 4750, -3450, 3450, 5000, 5700, note="Saçak")
    for x in (-4600, -1100, 1100, 4300): t.box("jamb", x, x+300, -3350, -3100, 0, 3600)
    g = c.part("glass", "vitrin", GLASS)
    g.box("window", -4300, -1100, -3290, -3100, 700, 3300, note="Sol vitrin"); g.box("window", 1400, 4300, -3290, -3100, 700, 3300, note="Sağ vitrin")
    g.box("window_side", -4560, 4560, -1500, 1500, 1700, 3600, note="Yan pencereler")
    d = c.part("door", "kapı", BLUE); d.box("door", -800, 1100, -3290, -3100, 0, 2900)
    aw = lambda p, x: p.px("awning", [(-5000, 3000), (-5000, 3250), (-3190, 4150), (-3190, 3000)], x, x+940, note="Çizgili tente" if x < -3000 else "")
    r = c.part("awning_red", "tentenin renkli dilimleri", RED); w = c.part("awning_white", "tentenin beyaz dilimleri", WHITE)
    for i in range(10): aw(r if i % 2 == 0 else w, -4700+i*940)
    s = c.part("sign", "tabela", YEL); s.box("sign", -2700, 2700, -3750, -3300, 5250, 6750, note="Çatı tabelası")
    k = c.part("signmark", "tabela simgesi", DARK)
    for x in (-1700, -300, 1100): k.py("mark", [(x, 5650), (x+600, 5650), (x+900, 6000), (x+600, 6350), (x, 6350), (x+300, 6000)], -3830, -3700)
    f = c.part("crates", "sebze kasaları", "#B9824E")
    for x in (-3900, -2500, 2000, 3400): f.taper("crate", (x-500, x+500, -4300, -3500), 0, (x-600, x+600, -4400, -3400), 750, "Kasa" if x == -3900 else "")
    for p, x, col in (("apples", -3900, RED), ("greens", -2500, GREEN), ("lemons", 2000, YEL), ("peppers", 3400, GREEN)):
        c.part(p, "ürün", col).taper("pile", (x-500, x+500, -4300, -3500), 700, (x-250, x+250, -4100, -3700), 1050)
    a = c.part("ac", "klima", CONC); a.box("ac", 1800, 3400, 300, 1700, 5700, 6700, note="Çatı kliması"); a.box("duct", -3000, -2000, 0, 1000, 5700, 7100)
    return c

def busstop():
    c = Prop("busstop", "Otobüs durağı", SMALL)
    d = c.part("steel", "çerçeve", DARK, steel=True)
    for x in (-2100, 1980): d.box("post", x, x+120, 560, 680, 0, 2500, note="Arka direk" if x < 0 else "")
    d.box("rail", -2100, 2100, 580, 660, 250, 350)
    d.box("bench_leg", -1100, -1000, 150, 500, 0, 450, True, "Bank ayağı")
    d.box("pole", 2500, 2600, -550, -450, 0, 2500, note="Durak direği")
    r = c.part("roof", "çatı", BLUE)
    r.px("roof", [(-900, 2620), (-900, 2760), (760, 2560), (760, 2440)], -2350, 2350, note="Öne kalkan çatı")
    r.box("ad_frame", -2200, -2080, -700, 620, 300, 2350, note="Reklam panosu")
    g = c.part("glass", "arka cam", "#8FD0F0"); g.box("pane", -1980, 1980, 600, 640, 350, 2250)
    b = c.part("bench", "bank", "#B9824E"); b.box("seat", -1400, 1400, 120, 520, 450, 530)
    y = c.part("ad", "reklam yüzü", YEL); y.box("ad", -2240, -2040, -580, 500, 450, 2200)
    s = c.part("sign", "durak levhası", RED); s.py("sign", ngon(420, 8, 2550, 2750), -600, -400, note="Sekizgen levha")
    w = c.part("signmark", "levha işareti", WHITE); w.box("bus", 2330, 2770, -640, -360, 2640, 2880)
    return c

def streetlamp():
    c = Prop("streetlamp", "Sokak lambası", SMALL)
    d = c.part("pole", "direk", DARK, steel=True)
    d.cone("foot", 300, 0, 190, 500, 8, note="Döküm taban")
    d.cone("pole", 110, 500, 75, 6200, 8, note="Daralan direk")
    d.px("arm", [(-60, 6000), (60, 6000), (60, 6350), (-1700, 6750), (-1700, 6620), (-60, 6230)], -60, 60, note="Yola uzanan kol")
    d.taper("head", (-300, 300, -2600, -1500), 6600, (-180, 180, -2350, -1600), 6850, "Lamba başlığı")
    l = c.part("light", "ışık", LIT); l.box("lens", -230, 230, -2500, -1650, 6530, 6640, note="Işık veren yüz")
    b = c.part("flag", "direk flaması", BLUE); b.py("flag", [(60, 3500), (560, 3200), (1000, 3500), (1000, 5000), (60, 5000)], -30, 30, note="Kırlangıç kuyruklu flama")
    y = c.part("band", "flama bandı", YEL); y.box("band", 60, 1000, -50, 50, 4300, 4600)
    return c

def trafficlight():
    c = Prop("trafficlight", "Trafik ışığı", SMALL)
    d = c.part("pole", "direk", DARK, steel=True)
    d.cone("foot", 280, 0, 180, 400, 8, note="Taban")
    d.cone("pole", 105, 400, 80, 5600, 8, note="Direk")
    d.box("arm", -3600, 0, -60, 60, 5250, 5380, note="Yol üstü kolu")
    for n, x, z in (("mast_head", -3200, 4350), ("pole_head", 0, 2700)):
        d.box(n, x-260, x+260, -420, -60, z, z+1350, note="Işık kutusu" if x else "")
    y = c.part("backs", "sarı arka plakalar", YEL)
    for x, z in ((-3200, 4350), (0, 2700)): y.box("plate", x-380, x+380, -180, -90, z-120, z+1470)
    for n, col, i in (("red", "#FF3B30", 2), ("amber", "#FFB02E", 1), ("green", "#2BE38C", 0)):
        p = c.part(n, "ışık", col)
        for x, z in ((-3200, 4350), (0, 2700)): p.py("lens", ngon(165, 6, x, z+250+i*425), -500, -400)
    return c

def tree():
    c = Prop("tree", "Cadde ağacı", SMALL)
    t = c.part("trunk", "gövde", "#7A5233")
    t.cone("trunk", 230, 0, 150, 2300, 6, note="Gövde")
    # Her küme ayrı parça: tek parçada kesişen eğik yüzler ağı bine yakın üçgene bölüyor
    for n, col, cx, cy, z, r, h in (("crown", GREEN, 0, 0, 1900, 1650, 2700), ("crown_right", "#6BBF57", 1000, 350, 1700, 1000, 1700), ("crown_left", "#478F42", -950, -400, 1800, 1050, 1600)):
        g = c.part(n, "taç kümesi", col)
        g.cone("low", r*.62, z, r, z+h*.38, 7, cx, cy, note="Alttan açılan yarı")
        g.cone("high", r, z+h*.38, r*.45, z+h, 7, cx, cy, note="Yukarı daralan yarı")
    p = c.part("planter", "taş saksı", CONC)
    p.taper("planter", (-800, 800, -800, 800), 0, (-950, 950, -950, 950), 480, "Dışa açılan saksı")
    s = c.part("soil", "toprak", "#5A3F2C"); s.box("soil", -800, 800, -800, 800, 440, 530)
    return c

def banner():
    c = Prop("banner", "Yarış afişi", SMALL)
    d = c.part("steel", "direkler", DARK, steel=True)
    for x in (-3300, 3180): d.box("post", x, x+120, -60, 60, 0, 3600, note="Direk" if x < 0 else "")
    d.px("foot", [(-700, 0), (700, 0), (60, 700), (-60, 700)], -3330, -3150, True, "Üçgen ayak")
    b = c.part("cloth", "afiş bezi", YEL); b.box("cloth", -3180, 3180, -30, 30, 1300, 3500, note="Gergin bez")
    k = c.part("checks", "damalı kenar", DARK)
    for i in range(16):   # köşeler birbirine değmesin diye 5 mm dar
        x, z = -3180+i*397.5, 1300 if i % 2 else 1600
        k.box("check", x, x+392.5, -55, 55, z, z+300, note="Dama" if i == 0 else "")
    r = c.part("arrows", "hız okları", RED)
    for i in range(3):
        x = -1800+i*1300
        r.py("arrow", [(x, 2150), (x+500, 2150), (x+1000, 2700), (x+500, 3250), (x, 3250), (x+500, 2700)], -60, 60, note="Hız oku" if i == 0 else "")
    return c

def barrier():
    c = Prop("barrier", "Yol bariyeri", SMALL)
    b = c.part("body", "beton", WHITE)
    b.px("wall", [(-310, 0), (310, 0), (310, 120), (130, 380), (90, 850), (-90, 850), (-130, 380), (-310, 120)], -1500, 1500, note="Eğimli beton profil")
    r = c.part("stripes", "kırmızı bloklar", RED)
    prof = [(-330, -0.0), (330, 0), (330, 126), (150, 386), (110, 875), (-110, 875), (-150, 386), (-330, 126)]
    for x in (-1200, 0, 1200): r.px("block", prof, x-310, x+310, note="Uyarı bloğu" if x < 0 else "")
    y = c.part("reflector", "reflektörler", YEL)
    for x in (-600, 600): y.box("reflector", x-120, x+120, -70, 70, 830, 960)
    return c

def cone():
    c = Prop("cone", "Trafik konisi", SMALL)
    o = c.part("body", "koni", "#FF7A1F")
    o.box("base", -260, 260, -260, 260, 0, 60, note="Kare taban")
    o.cone("cone", 190, 60, 45, 760, 8, note="Koni")
    w = c.part("bands", "beyaz bantlar", WHITE)
    R = lambda z: 190-145*(z-60)/700+10
    for a, b in ((250, 380), (500, 600)): w.cone("band", R(a), a, R(b), b, 8, note="Reflektör bant" if a == 250 else "")
    return c

def watertower():
    c = Prop("watertower", "Su kulesi", BIG)
    d = c.part("steel", "çelik ayaklar", DARK, steel=True)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        q = lambda r: (min(sx*r, sx*r+sx*260), max(sx*r, sx*r+sx*260), min(sy*r, sy*r+sy*260), max(sy*r, sy*r+sy*260))
        d.taper("leg", q(2300), 0, q(1500), 9000, "Eğik ayak" if i == 0 else "")
    for z, r in ((3000, 2080), (6000, 1810)):
        for s in (-1, 1):
            d.box("brace_x", -r, r, s*r+min(0, s*200), s*r+max(0, s*200), z, z+220, note="Yatay bağ" if z == 3000 and s < 0 else "")
            d.box("brace_y", s*r+min(0, s*200), s*r+max(0, s*200), -r, r, z, z+220)
    d.cyl("walkway", 3000, 9000, 9250, 10, note="Yürüme yolu")
    d.cyl("riser", 260, 0, 9000, 6, note="Su borusu")
    t = c.part("tank", "depo", WHITE)
    t.cyl("tank", 2500, 9250, 13600, 10, note="Depo gövdesi")
    b = c.part("band", "renkli kuşak", BLUE); b.cyl("band", 2580, 10800, 12000, 10, note="Kuşak")
    r = c.part("roof", "çatı", RED)
    r.cone("roof", 2850, 13600, 350, 15300, 10, note="Külah çatı"); r.cyl("finial", 200, 15300, 16100, 6, note="Tepe topuzu")
    y = c.part("mark", "şimşek amblemi", YEL)
    y.py("bolt", [(150, 13200), (-900, 11300), (-150, 11300), (-450, 9700), (900, 11900), (150, 11900), (650, 13200)], -2640, -2300, note="Şimşek")
    return c

ALL = [apartment, office, deco, loft, shop, watertower, busstop, streetlamp, trafficlight, tree, banner, barrier, cone]
PLACES = {"apartment": (0, 0), "office": (-14000, 0), "deco": (14000, 0), "loft": (28000, 0), "shop": (40500, -1000), "watertower": (-25000, 0),
          "tree": (-25000, -13000), "streetlamp": (-19000, -13000), "trafficlight": (-10000, -13000), "busstop": (-3000, -13000), "banner": (6500, -13000), "barrier": (13500, -13000), "cone": (17500, -13000)}
if __name__ == "__main__": main(ALL, "Şehir çevresi", PLACES)
