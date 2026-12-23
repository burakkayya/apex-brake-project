"""Şehir çevresi: gece yarışına açılan mahalle. mm; üst +Z, yola bakan yüz -Y, taban z = 0. Gerçek marka ya da yazı yok; pano ve tabelalar yalnız geometrik.
Kırılan modellerde her kütle ayrı katıdır: kat, kuşak, çatı, tabela, direk ayrı ayrı dağılır."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
BRICK, STONE, CONC, DARK, GLASS = "#A9482F", "#CDC1A8", "#98A1AD", "#2E333B", "#22384F"
YEL, BLUE, RED, WHITE, LIT, GREEN, SLATE, STEEL = "#FFC81F", "#1F5BE0", "#E0362A", "#F1F3F6", "#FFDF7A", "#3F7D3A", "#4E5866", "#7C8794"
ORANGE, BRONZE, WOOD, CYAN = "#F2541B", "#8A6A3C", "#8B5E37", "#27B6E8"

def ccw(p): return p if sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))) > 0 else p[::-1]
def zig(p, face, n, u0, u1, v0, v1, k, w, lo, hi, note="", along="v"):
    """Kafes örgüsü: tek katı zikzak şerit. along='v' yukarı, 'u' yana ilerler."""
    a, b, m, M = (v0, v1, u0, u1) if along == "v" else (u0, u1, v0, v1); t = (b-a)/k; e = w*(M-m)/2/(t+w)   # e: şerit payı; iki kenar da ileri gider, çizgi kendini kesmez
    L = [((m+e, M-e)[i % 2], a+i*t) for i in range(k+1)]; P = [(q+e, h) for q, h in L]+[(q-e, h) for q, h in reversed(L)]
    if along == "u": P = [(t, q) for q, t in P]
    getattr(p, face)(n, ccw(P), lo, hi, note=note)
def strut(p, n, a, b, w, note=""):
    q = lambda x, y: box2(x-w/2, x+w/2, y-w/2, y+w/2); p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def chevrons(p, xs, z0, h, w, y0, y1, note="Yön okları"):
    for i, x in enumerate(xs): p.py("chevron", [(x, z0), (x+w*.5, z0), (x+w, z0+h/2), (x+w*.5, z0+h), (x, z0+h), (x+w*.5, z0+h/2)], y0, y1, note=note if i == 0 else "")
def tyre(p, x, y, z, r=330, h=210, note=""): p.cyl("tyre", r, z, z+h, 10, x, y, note)

def apartment():
    c = Prop("apartment", "Tuğla apartman", BIG, "break")
    for i, (n, z0, z1, col) in enumerate((("body", 0, 5300, BRICK), ("body_mid", 5560, 10400, "#9E422B"), ("body_top", 10660, 15300, BRICK))):
        c.part(n, "tuğla katlar", col).box("floors", -5000+i*12, 5000-i*12, -4000+i*12, 4000-i*12, z0, z1, note=("Alt katlar", "Orta katlar", "Üst katlar")[i])
    t = c.part("trim", "taş kuşaklar", STONE)
    t.box("plinth", -5130, 5130, -4130, 4130, 0, 650, note="Taş kaide")
    for z in (5300, 10400): t.box("belt", -5110, 5110, -4110, 4110, z, z+260, note="Kat kuşağı" if z == 5300 else "")
    t.taper("cornice", (-5080, 5080, -4080, 4080), 15300, (-5450, 5450, -4450, 4450), 15900, "Dışa açılan saçak"); t.box("parapet", -5350, 5350, -4350, 4350, 15900, 16350)
    z = (3500, 6300, 8500, 11300, 13400)
    c.bars("panes", "ön ve arka pencereler", GLASS, (-3700, -1800, 1800), z, 1050, 1450, -4060, 4060)
    c.bars("lit", "ışığı yanan pencereler", LIT, (3700,), z[::2], 1050, 1450, -4062, 4062)
    c.bars("panes_side", "yan pencereler", GLASS, (-2200, 0, 2200), z[1:], 1000, 1450, -5060, 5060, "x")
    f = c.part("escape", "yangın merdiveni sahanlıkları", DARK, steel=True)
    for i, zz in enumerate((5900, 8900, 11900)):
        f.box("deck", -4700, 2700, -5150, -4120, zz-330, zz-230, note="Yangın merdiveni sahanlığı" if i == 0 else ""); f.box("rail", -4700, 2700, -5150, -5090, zz+300, zz+380); 
        for x in (-4700, -1030, 2640): f.box("post", x, x+60, -5150, -5090, zz-230, zz+300)
    s = c.part("stairs", "eğik merdivenler", STEEL, steel=True)
    for i, zz in enumerate((5670, 8670)):
        a, b = (-3900, 1500) if i % 2 == 0 else (1500, -3900); s.py("stair", ccw([(a, zz), (a+500*(1 if b > a else -1), zz), (b, zz+2900), (b-500*(1 if b > a else -1), zz+2900)]), -4900, -4500, note="Eğik merdiven" if i == 0 else "")
    d = c.part("door", "giriş ve dükkân kepengi", SLATE); d.box("door", 2600, 4300, -4220, -3900, 0, 2700, note="Giriş"); d.box("shutter", -4300, 1300, -4220, -3900, 300, 2700, note="Kepenk")
    m = c.part("mural", "kepenk resmi", YEL); chevrons(m, (-3900, -2300, -700), 700, 1500, 1300, -4270, -4180, "Kepenkteki geometrik resim")
    r = c.part("roofbox", "merdiven kulesi", "#8E3B26"); r.box("roofbox", -3800, -800, -600, 2600, 16350, 18600, note="Merdiven kulesi")
    q = c.part("roofcap", "kule çatısı", DARK); q.box("roofcap", -4000, -600, -800, 2800, 18600, 18850); q.cyl("vent_foot", 330, 16350, 17500, 6, 2600, 700, "Havalandırma bacası")
    v = c.part("vent", "dönen baca başlığı", STEEL)
    for i in range(3): v.cone("vent", (420, 640, 560)[i], 17520+i*330, (640, 560, 200)[i], 17820+i*330, 6, 2600, 700, "Dönen başlık" if i == 0 else "", )
    c.move("vent", ["vent"], "spin", (2600, 700, 17500), (0, 0, 1), 200)
    return c

def office():
    c = Prop("office", "Cam ofis kulesi", BIG, "break")
    Z = (0, 7600, 15200, 22800)
    for i, n in enumerate(("body", "body_mid", "body_top")): c.part(n, "cam katlar", ("#2F5F95", "#2A5689", "#2F5F95")[i]).box("glass_block", -5000+i*10, 5000-i*10, -5000+i*10, 5000-i*10, Z[i]+(400 if i else 0), Z[i+1], note="Cam kütle" if i == 0 else "")
    u = c.part("upper", "geri çekilen üst katlar", "#2A5689"); u.box("upper", -3300, 3300, -3300, 3300, 23500, 29200, note="Geri çekilen üst katlar")
    s = c.part("slabs", "beton kat bantları", CONC)
    for i, z in enumerate((3700, 7600, 11300, 15200, 18900)): s.box("slab", -5180, 5180, -5180, 5180, z, z+400, note="Kat bandı" if i == 0 else "")
    s.box("terrace", -5300, 5300, -5300, 5300, 22800, 23500, note="Teras parapeti"); s.box("slab_top", -3450, 3450, -3450, 3450, 26100, 26500); s.box("crown", -3600, 3600, -3600, 3600, 29200, 29900, note="Tepe bandı")
    f = c.part("fins", "köşe kolonları", DARK)
    for x in (-5280, 4530):
        for y in (-5280, 4530):
            for a, b in ((0, 7500), (8020, 15100), (15620, 22700)): f.box("pier", x, x+750, y, y+750, a, b, note="Köşe kolonu" if x < 0 and y < 0 and a == 0 else "")
    m = c.part("mullions", "düşey kayıtlar", STEEL)
    for i in range(6): x = -3650+i*1300; m.box("mullion", x, x+140, -5110, 5110, 4150, 22700, note="Düşey kayıtlar" if i == 0 else "")
    l = c.part("lit", "ışıklı katlar", LIT); l.box("lit_row", -2250, 2950, -5060, 5060, 12300, 13500, note="Işıklı ofisler"); l.box("lit_row", -5060, 5060, -2600, 1500, 5100, 6300); l.box("lit_row", -1500, 2400, -3380, 3380, 24300, 25500)
    y = c.part("accent", "giriş saçağı", YEL); y.box("canopy", -2800, 2800, -7000, -5100, 3050, 3400, note="Giriş saçağı")
    for x in (-2700, 2560): y.box("canopy_leg", x, x+140, -6900, -6760, 0, 3050)
    d = c.part("door", "giriş camı", GLASS); d.box("doors", -2300, 2300, -5120, -4900, 0, 2900, note="Cam giriş")
    a = c.part("mast", "çatı donanımı", STEEL, steel=True); a.cyl("mast", 170, 29900, 35400, 6, 1400, 1200, "Anten"); a.box("cooler", -2700, -300, -1800, 1800, 29900, 31600, note="Soğutma kulesi")
    q = c.part("fan", "çatı fanı", DARK)
    q.cyl("hub", 200, 31640, 31900, 6, -1500, 0, "Çatı fanı")
    for i in range(4):
        t = i*math.pi/2; g = lambda r, k: (-1500+r*math.cos(t+k), r*math.sin(t+k)); q.pz("blade", ccw([g(150,-.6), g(950,-.12), g(950,.4), g(150,.6)]), 31720, 31790)
    c.move("fan", ["fan"], "spin", (-1500, 0, 31640), (0, 0, 1), 300)
    r = c.part("beacon", "ikaz ışığı", RED); r.cone("beacon", 380, 35400, 200, 36100, 6, 1400, 1200, "Tepe ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (1400, 1200, 35700), (0, 0, 1), .25, 1)
    return c

def deco():
    c = Prop("deco", "Basamaklı kule", BIG, "break")
    for n, w, d, a, b, note in (("body", 5500, 4500, 0, 8600, "Geniş taban"), ("shaft", 4000, 3400, 9200, 14700, "Orta kütle"), ("shaft_top", 3985, 3385, 15000, 20600, "Orta kütlenin üstü"), ("crown", 2500, 2200, 21200, 26800, "Üst kütle")):
        c.part(n, "taş gövde", STONE if n != "shaft_top" else "#C3B69C").box("tier", -w, w, -d, d, a, b, note=note)
    t = c.part("trim", "bronz saçaklar", BRONZE)
    for w, d, z in ((5500, 4500, 8600), (4000, 3400, 20600)): t.taper("ledge", (-w-60, w+60, -d-60, d+60), z, (-w-380, w+380, -d-380, d+380), z+600, "Basamak saçağı" if z == 8600 else "")
    t.box("belt", -4110, 4110, -3510, 3510, 14700, 15000, note="Orta kuşak"); t.taper("roof", (-2850, 2850, -2550, 2550), 26800, (-520, 520, -465, 465), 31000, "Sivri bronz çatı"); t.cyl("spire", 170, 31000, 34600, 6, note="Tepe direği")
    p = c.part("ribs", "düşey taş nervürler", "#DDD3BE")
    for x in (-3600, -1800, 0, 1800, 3600): p.box("rib", x-190, x+190, -3700, 3700, 9200, 14700, note="Düşey nervür" if x == -3600 else ""); p.box("rib", x-190, x+190, -3700, 3700, 15000, 20600)
    c.bars("panes", "düşey pencere şeritleri", GLASS, (-2700, -900, 900, 2700), (9900, 15600), 900, 4300, -3480, 3480)
    c.bars("panes_side", "yan pencere şeritleri", GLASS, (-2000, 0, 2000), (9900, 15600), 850, 4300, -4080, 4080, "x")
    c.bars("base_panes", "alt kat pencereleri", GLASS, (-4200, -2600, 2600, 4200), (1500, 5000), 1000, 2500, -4580, 4580)
    c.bars("lit", "ışıklı üst pencereler", LIT, (-1500, 0, 1500), (22000,), 700, 3700, -2280, 2280)
    c.bars("base_side", "alt yan pencereler", GLASS, (-2800, 0, 2800), (5000,), 1200, 2500, -5580, 5580, "x")
    d = c.part("door", "giriş", DARK); d.py("arch", [(-1400, 0), (1400, 0), (1400, 3000), (800, 4000), (-800, 4000), (-1400, 3000)], -4700, -4300, note="Pahlı kemerli kapı")
    k = c.part("clock_rim", "saat çerçevesi", DARK); k.py("clock_rim", ngon(1420, 8, 0, 6600), -4720, -4300, note="Saat çerçevesi")
    r = c.part("clock", "saat yüzü", LIT); r.py("clock", ngon(1180, 8, 0, 6600), -4790, -4500, note="Işıklı saat")
    h = c.part("minute", "yelkovan", DARK); h.box("minute", -80, 80, -4900, -4830, 6450, 7600, note="Yelkovan"); c.move("minute", ["minute"], "spin", (0, -4860, 6600), (0, 1, 0), 60)
    g = c.part("hour", "akrep", RED); g.box("hour", -100, 100, -4825, -4800, 6480, 7250, note="Akrep"); c.move("hour", ["hour"], "spin", (0, -4810, 6600), (0, 1, 0), 5)
    return c

def loft():
    c = Prop("loft", "Çatı katlı atölye", BIG, "break")
    b = c.part("body", "tuğla alt kat", "#7F3F30"); b.box("hall", -7000, 7000, -4500, 4500, 0, 3700, note="Alt kat")
    b2 = c.part("body_top", "tuğla üst kat", "#88463A"); b2.box("hall_top", -6980, 6980, -4480, 4480, 4000, 7600, note="Üst kat")
    r = c.part("roof", "testere dişi çatı", SLATE); g = c.part("skylights", "çatı ışıklıkları", LIT)
    for i in range(3):
        x = -7000+i*4680; r.py("sawtooth", [(x, 7605), (x+4600, 7605), (x+4600, 7750), (x, 10200)], -4500, 4500, note="Testere dişi çatı" if i == 0 else ""); g.box("skylight", x-60, x+150, -3800, 3800, 8000, 9500, note="Dik cam yüz" if i == 0 else "")
    t = c.part("trim", "beton kuşaklar", CONC); t.box("belt", -7130, 7130, -4630, 4630, 3700, 4000, note="Kat kuşağı"); t.box("plinth", -7130, 7130, -4630, 4630, 0, 450)
    c.bars("panes", "büyük atölye pencereleri", GLASS, (-5200, -1750, 1750, 5200), (4600,), 2500, 2100, -4570, 4570)
    c.bars("panes_side", "yan pencereler", GLASS, (-2300, 2300), (1100, 4600), 2600, 2000, -7070, 7070, "x")
    d = c.part("steel", "pencere kayıtları", DARK, steel=True)
    for x in (-5200, -1750, 1750, 5200): d.box("mullion", x-60, x+60, -4640, -4500, 4600, 6700, note="Pencere kayıtları" if x == -5200 else "")
    l = c.part("sign_legs", "tabela ayakları", STEEL, steel=True)
    for x in (-4300, -1300, 1500): l.box("sign_leg", x, x+220, -4300, -4080, 7600, 12300, note="Tabela ayağı" if x == -4300 else "")
    s = c.part("shutter", "garaj kepenkleri", STEEL); q = c.part("shutter_mark", "kepenk şeritleri", RED)
    for x in (-4200, 0):
        s.box("shutter", x-1600, x+1600, -4640, -4400, 0, 3200, note="Garaj kepengi" if x < 0 else ""); q.py("slash", [(x-1100, 300), (x-300, 300), (x+1100, 2900), (x+300, 2900)], -4690, -4600, note="Kepenkteki çapraz şerit" if x < 0 else "")
    y = c.part("billboard", "çatı panosu", DARK); y.box("board", -5600, 2600, -4560, -4300, 9000, 12600, note="Çatı panosu")
    k = c.part("arrows", "pano okları", YEL); chevrons(k, (-5000, -2600, -200), 9500, 2600, 2100, -4640, -4500, "Dev yön okları")
    w = c.part("door", "personel kapısı", BLUE); w.box("door", 4300, 5500, -4640, -4400, 0, 2500, note="Personel kapısı")
    e = c.part("duct", "baca", STEEL, steel=True); e.cyl("duct", 420, 7600, 12200, 8, 5700, 2500, "Boya kabini bacası"); e.cone("duct_cap", 620, 12400, 200, 12900, 8, 5700, 2500)
    v = c.part("wallfan", "duvar fanı", DARK); v.px("wallfan_ring", ngon(1000, 8, 0, 5600), 7060, 7200, note="Duvar fanı yuvası")
    f = c.part("blades", "fan kanatları", YEL); f.px("hub", ngon(180, 6, 0, 5600), 7190, 7330, note="Duvar fanı")
    for i in range(4): a = i*math.pi/2; h = lambda R, u: (R*math.cos(a+u), 5600+R*math.sin(a+u)); f.px("blade", ccw([h(150,-.6), h(860,-.1), h(860,.45), h(150,.6)]), 7220, 7270)
    c.move("wallfan", ["blades"], "spin", (7240, 0, 5600), (1, 0, 0), 420)
    return c

def shop():
    c = Prop("shop", "Köşe lastikçisi", BIG, "break")
    b = c.part("body", "kiremit rengi duvarlar", "#3A4250"); b.box("block", -4500, 4500, -3200, 3200, 0, 5000, note="Tek katlı kütle")
    t = c.part("trim", "beton kaide ve saçak", CONC); t.box("plinth", -4600, 4600, -3300, 3300, 0, 400, note="Kaide"); t.box("parapet", -4750, 4750, -3450, 3450, 5000, 5700, note="Saçak")
    g = c.part("glass", "vitrin", GLASS); g.box("window", 1300, 4200, -3290, -3100, 900, 3500, note="Vitrin"); g.box("window_side", -4560, 4560, -1500, 1500, 1700, 3600, note="Yan pencereler")
    s = c.part("shutter", "servis kapısı", STEEL); s.box("shutter", -4100, -300, -3310, -3100, 0, 3600, note="Servis kapısı")
    for i in range(3): s.box("shutter_rib", -4100, -300, -3360, -3310, 700+i*900, 820+i*900)
    d = c.part("door", "kapı", RED); d.box("door", 0, 1000, -3290, -3100, 0, 2900, note="Kapı")
    a = c.part("awning", "düz saçak", RED); a.px("awning", [(-4900, 3950), (-4900, 4250), (-3190, 4450), (-3190, 3950)], -4600, 4600, note="Sundurma")
    y = c.part("awning_edge", "saçak kenarı", YEL); y.box("awning_edge", -4600, 4600, -4960, -4890, 3990, 4210, note="Sarı saçak kenarı")
    n = c.part("sign", "tabela", DARK); n.box("sign", -1200, 4400, -3750, -3470, 5250, 6950, note="Çatı tabelası")
    k = c.part("signmark", "tabela okları", YEL); chevrons(k, (-700, 600, 1900), 5550, 1100, 1150, -3820, -3700, "Tabela okları")
    q = c.part("tyres", "lastik yığınları", "#23272E")
    for x, m in ((3900, 4), (3100, 3)):
        for i in range(m): tyre(q, x, -4000, i*225, note="Lastik yığını" if x == 3900 and i == 0 else "")
    p = c.part("bigtyre", "çatıdaki lastik", "#23272E"); p.py("bigtyre", ngon(1350, 12, -2900, 7150), -3750, -3150, note="Çatıdaki dev lastik")
    r = c.part("bigrim", "çatıdaki jant", WHITE)
    r.py("rim_hub", ngon(330, 6, -2900, 7150), -3840, -3740, note="Dönen jant")
    for i in range(5): u = 2*math.pi*i/5; h = lambda R, w: (-2900+R*math.cos(u+w), 7150+R*math.sin(u+w)); r.py("spoke", ccw([h(300,-.45), h(900,-.16), h(900,.16), h(300,.45)]), -3810, -3750)
    c.move("bigrim", ["bigrim"], "spin", (-2900, -3780, 7150), (0, 1, 0), 90)
    e = c.part("ac", "klima", STEEL); e.box("ac", 1800, 3400, 300, 1700, 5700, 6700, note="Çatı kliması"); e.box("duct", -600, 400, 0, 1000, 5700, 7100)
    x = c.part("toolbox", "takım dolabı", ORANGE); x.box("toolbox", 1300, 2500, -4300, -3600, 0, 1100, note="Takım dolabı")
    return c

def watertower():
    c = Prop("watertower", "Su kulesi", BIG, "burst")
    d = c.part("steel", "çelik ayaklar", DARK, steel=True)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        q = lambda r: (min(sx*r, sx*r+sx*260), max(sx*r, sx*r+sx*260), min(sy*r, sy*r+sy*260), max(sy*r, sy*r+sy*260)); d.taper("leg", q(2300), 0, q(1500), 9000, "Eğik ayak" if i == 0 else "")
    e = c.part("brace_a", "ön ve arka bağlar", STEEL, steel=True); f = c.part("brace_b", "yan bağlar", STEEL, steel=True)
    for i, (z, z2) in enumerate(((600, 3000), (3300, 5800), (6100, 8600))):
        r = 2300-800*(z+z2)/2/9000+130; a = 1 if i % 2 else -1
        for s in (-1, 1):
            e.py("brace", ccw([(-a*r-90, z), (-a*r+90, z), (a*r+90, z2), (a*r-90, z2)]), s*r-50, s*r+50, note="Çapraz bağ" if i == 0 and s < 0 else ""); f.px("brace", ccw([(a*r-90, z), (a*r+90, z), (-a*r+90, z2), (-a*r-90, z2)]), s*r-50, s*r+50)
    w = c.part("walkway", "yürüme yolu", DARK, steel=True); w.cyl("walkway", 3000, 9000, 9250, 10, note="Yürüme yolu"); w.cyl("riser", 260, 0, 8990, 6, note="Su borusu")
    p = c.part("railing", "korkuluk", STEEL, steel=True)
    for i in range(10): x, y = ngon(2880, 10)[i]; p.box("rail_post", x-40, x+40, y-40, y+40, 9250, 10150, note="Korkuluk dikmesi" if i == 0 else "")
    t = c.part("tank", "depo alt halkası", WHITE); t.cyl("tank", 2500, 9250, 11300, 10, note="Depo alt halkası")
    b = c.part("band", "renkli kuşak", RED); b.cyl("band", 2560, 11310, 12300, 10, note="Kırmızı kuşak")
    u = c.part("tank_top", "depo üst halkası", WHITE); u.cyl("tank_top", 2495, 12310, 13900, 10, note="Depo üst halkası")
    r = c.part("roof", "çatı", SLATE); r.cone("roof", 2850, 13900, 350, 15500, 10, note="Konik çatı"); r.cyl("finial", 160, 15500, 16300, 6, note="Tepe borusu")
    m = c.part("mark", "ok işaretleri", YEL)
    for x in (-420, 420): m.py("mark", [(x-420, 12700), (x-20, 12700), (x+380, 13250), (x-20, 13800), (x-420, 13800), (x-20, 13250)], -2700, -2300, note="Depo işareti" if x < 0 else "")
    l = c.part("beacon", "ikaz ışığı", ORANGE); l.cone("beacon", 260, 16300, 150, 16800, 6, note="İkaz ışığı"); c.move("beacon", ["beacon"], "pulse", (0, 0, 16500), (0, 0, 1), .25, 1.2)
    return c

def busstop():
    c = Prop("busstop", "Cam durak", SMALL, "break")
    d = c.part("steel", "çerçeve", DARK, steel=True)
    for x in (-2100, 1980): d.box("post", x, x+120, 560, 680, 0, 2440, note="Arka direk" if x < 0 else "")
    d.box("bench_leg", -1100, -1000, 150, 500, 0, 445, True, "Bank ayağı"); d.box("pole", 2950, 3050, -550, -450, 0, 2900, note="Durak direği")
    r = c.part("roof", "çatı", SLATE); r.px("roof", [(-900, 2620), (-900, 2760), (760, 2590), (760, 2450)], -2350, 2350, note="Öne kalkan çatı")
    e = c.part("roof_edge", "çatı kenarı", YEL); e.box("roof_edge", -2350, 2350, -960, -905, 2600, 2780, note="Sarı çatı kenarı")
    g = c.part("glass", "camlar", "#5C8FB3")
    for x in (-1970, -650, 670): g.box("pane", x, x+1290, 600, 640, 300, 2350, note="Ayrı cam panolar" if x < -1000 else "")
    b = c.part("bench", "bank", WOOD); b.box("seat", -1400, 1400, 120, 520, 450, 530, note="Bank")
    f = c.part("ad_frame", "pano kasası", DARK); f.box("ad_frame", -2200, -2080, -700, 540, 250, 2400, note="Işıklı pano")
    y = c.part("ad", "pano yüzü", BLUE); y.box("ad", -2240, -2040, -600, 440, 400, 2250)
    a = c.part("ad_mark", "pano resmi", YEL); a.px("ad_mark", [(-450, 600), (-150, 600), (300, 2050), (0, 2050)], -2265, -2015, note="Panodaki çapraz şerit")
    s = c.part("sign", "durak levhası", RED); s.box("sign", 2700, 3300, -585, -415, 2300, 2900, note="Kare levha"); w = c.part("signmark", "levha işareti", WHITE); w.py("signmark", [(2800, 2400), (3000, 2400), (3200, 2600), (3000, 2800), (2800, 2800), (3000, 2600)], -610, -390)
    c.move("sign", ["sign", "signmark"], "swing", (3000, -500, 2900), (1, 0, 0), 25, 5, "hit")
    return c

def streetlamp():
    c = Prop("streetlamp", "Sokak lambası", SMALL, "topple")
    d = c.part("pole", "direk altı", DARK, steel=True); d.cone("foot", 300, 0, 190, 500, 8, note="Döküm taban"); d.cone("pole", 115, 500, 95, 3300, 8, note="Direğin altı")
    u = c.part("pole_top", "direk üstü", SLATE, steel=True); u.cone("pole_top", 94, 3310, 72, 6250, 8, note="Direğin üstü"); u.cyl("collar", 135, 3200, 3400, 8, note="Bilezik")
    a = c.part("arm", "kol", SLATE, steel=True); a.px("arm", [(100, 6150), (100, 6330), (-1750, 6780), (-1750, 6650)], -60, 60, note="Yola uzanan kol")
    h = c.part("head", "lamba başlığı", DARK); h.taper("head", (-300, 300, -2700, -1500), 6640, (-180, 180, -2450, -1600), 6880, "Lamba başlığı")
    l = c.part("light", "ışık", LIT); l.box("lens", -230, 230, -2600, -1620, 6570, 6638, note="Işık veren yüz")
    b = c.part("flag", "yarış flaması", RED); b.py("flag", [(150, 3700), (1050, 4100), (1050, 5600), (150, 5600)], -25, 25, note="Eğik kesim flama")
    y = c.part("flag_mark", "flama okları", WHITE)
    for z in (4350, 4950): y.py("flag_mark", [(330, z-120), (600, z-120), (880, z+160), (600, z+440), (330, z+440), (600, z+160)], -45, 45)
    c.move("flag", ["flag", "flag_mark"], "swing", (100, 0, 5600), (0, 0, 1), 14, .7)
    k = c.part("brackets", "flama kolları", STEEL, steel=True)
    for z in (5600, 3640): k.box("bracket", 60, 1080 if z > 5000 else 300, -30, 30, z, z+55)
    return c

def trafficlight():
    c = Prop("trafficlight", "Start ışıkları", SMALL, "topple")
    d = c.part("pole", "direk", DARK, steel=True); d.cone("foot", 300, 0, 190, 420, 8, note="Taban"); d.cone("pole", 120, 420, 90, 5700, 8, note="Direk")
    a = c.part("arm", "yol üstü kolu", SLATE, steel=True); a.py("arm", [(130, 5250), (130, 5560), (-4300, 5480), (-4300, 5340)], -70, 70, note="Yol üstü kolu")
    b = c.part("backs", "ışık kutusu", DARK); b.box("plate", -4150, -1250, -200, -90, 4150, 5200, note="Geniş arka plaka"); b.box("pole_plate", -330, 330, -260, -130, 2400, 3900, note="Direk kutusu")
    for x in (-3850, -1650): b.box("hanger", x, x+90, -90, -20, 5000, 5420)
    y = c.part("frame_edge", "sarı çerçeve", YEL); y.box("edge_top", -4200, -1200, -230, -80, 5205, 5290, note="Sarı çerçeve"); y.box("edge_low", -4200, -1200, -230, -80, 4060, 4145)
    r = c.part("red", "kırmızı ışıklar", "#FF2E2A"); g = c.part("green", "yeşil ışık", "#22D67F"); m = c.part("amber", "sarı ışık", "#FFB02E")
    for i in range(4): r.py("lens", ngon(280, 6, -3780+i*720, 4850), -260, -190, note="Dörtlü start ışığı" if i == 0 else "")
    for i in range(4): g.py("lens", ngon(180, 6, -3780+i*720, 4380), -260, -190)
    for p, z in ((r, 3600), (m, 3150), (g, 2700)): p.py("pole_lens", ngon(180, 6, 0, z), -330, -250)
    return c

def tree():
    c = Prop("tree", "Cadde ağacı", SMALL, "topple")
    t = c.part("trunk", "gövde", "#5F4230"); t.cone("trunk", 230, 480, 140, 2700, 6, note="Gövde")
    for n, col, cx, cy, z, r, h in (("crown", "#3C7438", 0, 0, 2500, 1500, 2900), ("crown_right", "#4C8A41", 950, 350, 2150, 950, 1800), ("crown_left", "#2F6231", -900, -400, 2250, 1000, 1700)):
        g = c.part(n, "taç kümesi", col); g.cone("low", r*.62, z, r, z+h*.38, 7, cx, cy, note="Alttan açılan yarı"); g.cone("high", r, z+h*.38, r*.4, z+h, 7, cx, cy, note="Yukarı daralan yarı")
    c.move("crown", ["crown", "crown_right", "crown_left"], "swing", (0, 0, 2300), (0, 1, 0), 2, .4)
    p = c.part("planter", "beton saksı", CONC); p.box("planter", -900, 900, -900, 900, 0, 520, note="Beton saksı"); s = c.part("soil", "toprak", "#4A3527"); s.box("soil", -780, 780, -780, 780, 500, 570)
    y = c.part("guard", "ağaç korkuluğu", DARK, steel=True)
    for x in (-420, 360):
        for q in (-420, 360): y.box("guard", x, x+60, q, q+60, 560, 1650, note="Ağaç korkuluğu" if x < 0 and q < 0 else "")
    h = c.part("guard_ring", "korkuluk halkaları", DARK, steel=True)
    for q in (-430, 370): h.box("ring", -430, 430, q, q+60, 1655, 1715, note="Korkuluk halkası" if q < 0 else ""); h.box("ring_side", q, q+60, -365, 365, 1656, 1714)
    w = c.part("stripe", "saksı uyarı şeridi", YEL); w.box("stripe", -915, 915, -915, 915, 330, 430, note="Uyarı şeridi")
    return c

def banner():
    c = Prop("banner", "Yarış afişi", SMALL, "topple")
    d = c.part("steel", "direkler", DARK, steel=True)
    for x in (-3360, 3240): d.box("post", x, x+120, -60, 60, 0, 3700, note="Direk" if x < 0 else "")
    f = c.part("feet", "ayaklar", CONC)
    for x in (-3300, 3300): f.box("foot", x-260, x+260, -650, 650, 0, 260, note="Beton ayak" if x < 0 else "")
    b = c.part("cloth", "afiş bezi", RED); b.box("cloth", -3180, 3180, -30, 30, 1300, 3500, note="Gergin bez")
    k = c.part("checks", "damalı kenar", WHITE)
    for i in range(14): x, z = -3150+i*451, 1330 if i % 2 else 1640; k.box("check", x, x+440, -50, 50, z, z+300, note="Dama" if i == 0 else "")
    r = c.part("arrows", "hız okları", YEL); chevrons(r, (-2400, -900, 600), 2150, 1150, 1300, -55, 55, "Hız okları")
    c.move("cloth", ["cloth", "checks", "arrows"], "swing", (0, 0, 3500), (1, 0, 0), 5, .8)
    s = c.part("rope", "üst boru", STEEL, steel=True); s.box("top_tube", -3230, 3230, -35, 35, 3510, 3590, note="Üst boru")
    return c

def barrier():
    c = Prop("barrier", "Beton bariyer", SMALL, "break")
    prof = lambda g: [(-310-g, 0), (310+g, 0), (310+g, 120+g/2), (130+g, 380+g/2), (90+g, 850+g), (-90-g, 850+g), (-130-g, 380+g/2), (-310-g, 120+g/2)]
    b = c.part("body", "beton", CONC); r = c.part("stripes", "kırmızı bloklar", RED); w = c.part("white", "beyaz bloklar", WHITE)
    for i in range(3): b.px("wall", prof(0), -1500+i*1002, -504+i*1002, note="Eğimli beton blok" if i == 0 else "")
    for i, x in enumerate((-1000, 0, 1000)): (w if i == 1 else r).px("block", prof(14), x-300, x+300, note="Yarış pisti bloğu" if i < 2 else "")
    y = c.part("reflector", "reflektörler", YEL)
    for x in (-600, 600): y.box("reflector", x-110, x+110, -60, 60, 855, 970)
    s = c.part("rail", "üst boru", STEEL, steel=True); s.box("rail", -1500, 1500, -35, 35, 1150, 1220, note="Üst koruma borusu")
    for x in (-1300, 1230): s.box("rail_post", x, x+70, -35, 35, 850, 1150)
    return c

def cone():
    c = Prop("cone", "Trafik konisi", SMALL, "topple")
    q = c.part("foot", "kauçuk taban", DARK); q.box("foot", -260, 260, -260, 260, 0, 65, note="Kare taban")
    o = c.part("body", "koni", ORANGE); R = lambda z: 195-145*(z-65)/700
    o.cone("cone_shell", R(65), 66, R(765), 765, 8, note="Koni"); w = c.part("bands", "beyaz bantlar", WHITE)
    for a, b in ((250, 380), (500, 600)): w.cone("band", R(a)+10, a, R(b)+10, b, 8, note="Reflektör bant" if a == 250 else "")
    return c

def crane():
    c = Prop("crane", "Kule vinç", HERO, "topple"); W = 850; H = (900, 7900, 14900, 21900)
    f = c.part("foot", "beton temel", CONC); f.box("foot", -2100, 2100, -2100, 2100, 0, 700, note="Beton temel")
    for x in (-1500, 1500):
        for y in (-1500, 1500): f.box("ballast", x-450, x+450, y-450, y+450, 705, 1500, note="Karşı ağırlık bloğu" if x < 0 and y < 0 else "")
    for i, n in enumerate(("mast_low", "mast_mid", "mast_top")):
        z0, z1 = H[i]-(200 if i == 0 else 0), H[i+1]-110; p = c.part(n, "kule dikmeleri", YEL, steel=True); q = c.part(n+"_lace", "kule kafesi", "#E3A90F", steel=True)
        for x in (-W, W):
            for y in (-W, W): p.box("leg", x-110, x+110, y-110, y+110, z0, z1, note="Kule dikmesi" if x < 0 and y < 0 else "")
        for s in (-1, 1): zig(q, "py", "lace", -W, W, z0+100, z1-100, 4, 230, s*W-45, s*W+45, "Kafes örgüsü" if s < 0 else ""); zig(q, "px", "lace", -W+60, W-60, z0+100, z1-100, 4, 230, s*W-44, s*W+44)
    k = c.part("collars", "kule bilezikleri", DARK, steel=True)
    for z in H[1:]: k.box("collar", -1080, 1080, -1080, 1080, z-105, z-5, note="Kule bileziği" if z == H[1] else "")
    k.box("ladder", -120, -60, -180, -120, 700, 21700, note="İç merdiven"); k.box("ladder", 180, 240, -180, -120, 700, 21700)
    r = c.part("slew", "döner tabla", DARK); r.cyl("slew", 1050, 21900, 22500, 10, note="Döner tabla")
    b = c.part("cab", "operatör kabini", WHITE); b.box("cab", 1080, 2480, -1900, -300, 22600, 24300, note="Operatör kabini"); g = c.part("cab_glass", "kabin camı", GLASS); g.box("cab_glass", 1220, 2530, -1950, -420, 23000, 24000, note="Kabin camı")
    j = c.part("jib", "ana kol boruları", YEL, steel=True); t = c.part("jib_lace", "ana kol kafesi", "#E3A90F", steel=True)
    for y in (-650, 650): j.box("chord_low", -6000, 14300, y-90, y+90, 22600, 22780, note="Kol alt borusu" if y < 0 else "")
    j.box("chord_top", 900, 14300, -90, 90, 23900, 24080, note="Kol üst borusu"); j.box("jib_end", 14100, 14290, -555, 555, 22610, 22770)
    for s in (-1, 1): 
        # eğik yan yüzdeki örgü yerine iki dik şerit: alttan ve ortadan
        zig(t, "py", "jib_zig", 1000, 14200, 22680, 23990, 12, 210, s*250-35, s*250+35, "Kol kafesi" if s < 0 else "", "u")
    zig(t, "pz", "jib_floor", -5900, 14200, -640, 640, 14, 200, 22655, 22725, "Kolun yatay kafesi", "u")
    a = c.part("apex", "tepe kulesi", RED, steel=True)
    for s in (-1, 1): strut(a, "apex_leg", (-700, s*600, 22780), (0, s*130, 27300), 200, "Tepe kulesi" if s < 0 else ""); strut(a, "apex_leg", (850, s*600, 22780), (160, s*130, 27300), 200)
    a.box("apex_cap", -180, 340, -280, 280, 27310, 27600)
    y = c.part("ties", "gergi halatları", STEEL, steel=True)
    y.py("tie", ccw([(150, 27380), (150, 27490), (10500, 24180), (10500, 24070)]), -45, 45, note="Gergi çubuğu"); y.py("tie", ccw([(0, 27380), (0, 27490), (-5400, 22890), (-5400, 22780)]), -45, 45)
    w = c.part("counter", "karşı ağırlık", CONC)
    for x in (-5900, -4950): w.box("counter", x, x+900, -550, 550, 21000, 23500, note="Karşı ağırlık" if x == -5900 else "")
    m = c.part("winch", "vinç motoru", RED); m.box("winch", -3600, -2200, -500, 500, 22790, 23800, note="Halat motoru")
    top = ["slew", "cab", "cab_glass", "jib", "jib_lace", "apex", "ties", "counter", "winch"]
    h = c.part("trolley", "yük arabası", DARK, steel=True); h.box("trolley", 8600, 9800, -760, 760, 22380, 22590, note="Yük arabası")
    for q in (-300, 300): h.box("cable", 9170, 9230, q-30, q+30, 16100, 22380, note="Çelik halat" if q < 0 else "")
    h.box("hook_block", 8950, 9450, -420, 420, 15600, 16090, note="Halat makarası")
    l = c.part("cargo", "asılı kirişler", ORANGE, steel=True)
    for q in (-420, 0, 420): l.box("beam", 6900, 11500, q-170, q+170, 14300, 14700, note="Çelik kirişler" if q < 0 else "")
    s = c.part("sling", "yük askısı", STEEL, steel=True)
    for x in (7600, 10700): s.py("sling", ccw([(x-40, 14710), (x+40, 14710), (9200+(x-9200)*.08+40, 15590), (9200+(x-9200)*.08-40, 15590)]), -40, 40, note="Yük askısı" if x < 9000 else "")
    e = c.part("beacon", "ikaz ışığı", RED); e.cone("beacon", 220, 27600, 130, 28100, 6, 80, 0, "İkaz ışığı")
    c.move("jib", top+["trolley", "cargo", "sling", "beacon"], "swing", (0, 0, 22200), (0, 0, 1), 28, .06)
    return c

def scaffold():
    c = Prop("scaffold", "İnşaat iskelesi", BIG, "break")
    s = c.part("posts", "iskele dikmeleri", STEEL, steel=True); Z = (0, 2300, 4600, 6900)
    for i in range(3):
        for x in (-3600, -1200, 1200, 3600):
            for y in (-700, 700): s.box("post", x-55, x+55, y-55, y+55, Z[i]+(0 if i == 0 else 105), Z[i+1]-5, note="İskele dikmesi" if i == 0 and x == -3600 and y < 0 else "")
    d = c.part("decks", "ahşap platformlar", WOOD)
    for i, z in enumerate(Z[1:]):
        for x in (-3700, -1220, 1260): d.box("deck", x, x+2440, -760, 760, z, z+100, note="Ahşap platform" if i == 0 and x == -3700 else "")
    r = c.part("rails", "korkuluklar", YEL, steel=True)
    for i, z in enumerate((3300, 5600, 7900)):
        r.box("rail", -3700, 3700, -795, -735, z, z+70, note="Korkuluk" if i == 0 else ""); 
        if i < 2: r.box("rail", -3700, 3700, -795, -735, z-500, z-430)
    q = c.part("rail_posts", "üst korkuluk dikmeleri", STEEL, steel=True)
    for x in (-3600, -1200, 1200, 3600): q.box("rail_post", x-40, x+40, -735, -665, 7005, 7990)
    b = c.part("braces", "çapraz borular", RED, steel=True)
    for i in range(3):
        x = -3600+i*2400; a, e = (x, x+2400) if i % 2 == 0 else (x+2400, x); b.py("brace", ccw([(a-60, Z[i]+200), (a+60, Z[i]+200), (e+60, Z[i+1]-200), (e-60, Z[i+1]-200)]), 760, 815, note="Çapraz boru" if i == 0 else "")
        b.py("brace", ccw([(-a-60, Z[i]+200), (-a+60, Z[i]+200), (-e+60, Z[i+1]-200), (-e-60, Z[i+1]-200)]), -815, -800+15)
    t = c.part("net", "koruma filesi", "#2F7D5B"); t.box("net", -3750, -1250, -870, -835, 4750, 7850, note="Koruma filesi"); c.move("net", ["net"], "swing", (-2500, -850, 7850), (1, 0, 0), 5, .7)
    l = c.part("ladder", "merdiven", DARK, steel=True)
    for y in (-230, 170): l.box("ladder_rail", 3780, 3840, y, y+60, 0, 5600, note="Merdiven" if y < 0 else "")
    for i in range(9): l.box("rung", 3785, 3835, -170, 170, 400+i*580, 450+i*580)
    k = c.part("bricks", "tuğla paletleri", BRICK); k.box("bricks", 1700, 2900, -350, 450, 2405, 3150, note="Tuğla paleti"); k.box("bricks", -600, 500, -350, 450, 4705, 5350)
    w = c.part("mixer", "harç kovaları", SLATE); w.cone("bucket", 220, 2405, 290, 2850, 8, -2400, 0, "Harç kovası"); w.cone("bucket", 220, 7005, 290, 7450, 8, 2300, 0)
    p = c.part("panel", "uyarı panosu", YEL); p.box("panel", -900, 900, -900, -850, 2650, 3600, note="Uyarı panosu"); o = c.part("panel_mark", "pano şeritleri", DARK)
    for i in range(4): x = -800+i*420; o.py("slash", [(x, 2720), (x+180, 2720), (x+330, 3530), (x+150, 3530)], -920, -880)
    return c

def hydrant():
    c = Prop("hydrant", "Yangın musluğu", SMALL, "burst")
    b = c.part("body", "gövde", RED); b.cyl("barrel", 165, 130, 720, 8, note="Döküm gövde")
    f = c.part("flange", "flanşlar", DARK); f.cyl("flange", 260, 0, 90, 8, note="Taban flanşı"); f.cyl("flange_mid", 215, 725, 785, 8)
    k = c.part("skirt", "alt bilezik", YEL); k.cone("skirt", 215, 92, 170, 210, 8, note="Alt bilezik"); k.cyl("ring", 185, 560, 610, 8)
    y = c.part("cap", "sarı başlık", YEL); y.cone("cap", 190, 787, 110, 960, 8, note="Sarı başlık"); y.cyl("nut", 55, 960, 1050, 6, note="Açma somunu")
    n = c.part("nozzles", "su ağızları", YEL); n.px("nozzle", ngon(85, 8, 0, 480), 150, 270, True, "Yan su ağzı"); n.py("nozzle_front", ngon(115, 8, 0, 440), -290, -150, note="Ön su ağzı")
    p = c.part("plugs", "ağız kapakları", STEEL); p.px("plug", ngon(100, 6, 0, 480), 271, 320, True, "Yan kapak"); p.py("plug_front", ngon(135, 6, 0, 440), -345, -291, note="Ön kapak"); p.box("plug_nut", -35, 35, -390, -346, 405, 475)
    w = c.part("wheel", "vana kolu", WHITE); w.box("lever", -190, 190, -28, 28, 1052, 1092, note="Vana kolu"); c.move("lever", ["wheel"], "spin", (0, 0, 1050), (0, 0, 1), 900, 1, "hit")
    return c

def newsstand():
    c = Prop("newsstand", "Gazete büfesi", BIG, "break")
    b = c.part("body", "yeşil sac kabin", "#1E4D43"); b.box("back", -1500, 1500, 850, 1000, 100, 2600, note="Arka duvar")
    b.box("side", 1350, 1500, -700, 840, 100, 2600, True, "Yan duvar")
    p = c.part("plinth", "zemin", CONC); p.box("plinth", -1600, 1600, -900, 1100, 0, 95, note="Beton zemin")
    n = c.part("counter", "tezgâh", WOOD); n.box("counter", -1340, 1340, -850, -250, 105, 1000, note="Tezgâh"); n.box("shelf", -1340, 1340, 450, 840, 1200, 1260, note="Raf"); n.box("shelf", -1340, 1340, 450, 840, 1750, 1810)
    r = c.part("roof", "çatı", DARK); r.taper("roof", (-1750, 1750, -1150, 1200), 2610, (-1300, 1300, -700, 850), 3050, "Eğik çatı")
    y = c.part("sign", "çatı tabelası", YEL); y.box("sign", -1200, 1200, -1000, -860, 2990, 3600, note="Çatı tabelası"); k = c.part("sign_mark", "tabela okları", DARK); chevrons(k, (-800, -200, 400), 3110, 370, 420, -1040, -980, "Tabela okları")
    a = c.part("awning", "açık kepenk", RED); a.px("awning", [(-1750, 2150), (-1750, 2220), (-1000, 2600), (-1000, 2530)], -1450, 1450, note="Yukarı açılan kepenk"); c.move("awning", ["awning"], "hinge", (0, -1000, 2570), (1, 0, 0), 60, 1, "hit")
    for nme, col, xs, z, h in (("papers_a", WHITE, (-1200, -500, 750), 1005, 160), ("papers_b", CYAN, (-850, 200), 1005, 220), ("papers_c", ORANGE, (-1150, -150, 850), 1265, 330), ("papers_d", BLUE, (-650, 350), 1265, 330), ("papers_e", WHITE, (-900, 100, 700), 1815, 330)):
        q = c.part(nme, "gazete ve dergiler", col)
        for i, x in enumerate(xs): q.box("stack", x, x+300, *((-780, -400) if z < 1100 else (560, 760)), z, z+h, note="Gazete destesi" if i == 0 and z < 1100 else "")
    g = c.part("rack", "yan dergi askısı", STEEL, steel=True); g.box("rack", 1505, 1560, -500, 600, 700, 2100, True, "Yan dergi askısı")
    m = c.part("rack_mags", "askıdaki dergiler", YEL)
    for z in (850, 1450): m.box("mag", 1562, 1600, -350, 0, z, z+450, True); m.box("mag", 1562, 1600, 120, 470, z, z+450, True)
    l = c.part("lamp", "iç lamba", LIT); l.box("lamp", -900, 900, -500, -380, 2510, 2600, note="İç lamba")
    return c

def dumpster():
    c = Prop("dumpster", "Çöp konteyneri", SMALL, "topple")
    b = c.part("body", "sac gövde", "#2B5E46"); b.px("tub", [(-750, 180), (700, 180), (820, 1000), (820, 1350), (-950, 1150), (-950, 900)], -1150, 1150, note="Eğik ağızlı gövde")
    r = c.part("ribs", "takviye kaburgaları", "#21493A")
    for x in (-900, -300, 300, 900): r.px("rib", [(-790, 200), (-740, 200), (-940, 900), (-990, 900)], x-45, x+45, note="Takviye kaburgası" if x == -900 else "")
    r.box("arm_pocket", 1155, 1290, -500, 500, 700, 880, True, "Kaldırma cebi")
    l = c.part("lid_left", "sol kapak", DARK); l.px("lid", [(-1000, 1165), (840, 1370), (840, 1430), (-1000, 1225)], -1170, -15, note="Sol kapak"); c.move("lid_left", ["lid_left"], "hinge", (0, 840, 1400), (1, 0, 0), -80, 1, "hit")
    k = c.part("lid_right", "sağ kapak", "#3A414B"); k.px("lid", [(-1000, 1165), (840, 1370), (840, 1430), (-1000, 1225)], 15, 1170, note="Sağ kapak"); c.move("lid_right", ["lid_right"], "hinge", (0, 840, 1400), (1, 0, 0), -55, 1.4, "hit")
    w = c.part("wheels", "tekerler", "#23272E"); w.px("caster", ngon(115, 8, -520, 116), 850, 960, True, "Teker"); w.px("caster", ngon(115, 8, 520, 116), 850, 960, True)
    y = c.part("stripe", "uyarı şeritleri", YEL)
    for x in (-1130, 910): y.px("warn", [(-1000, 905), (-945, 905), (-945, 1140), (-1000, 1135)], x, x+220, note="Uyarı şeridi" if x < 0 else "")
    t = c.part("bags", "çöp torbaları", "#1F2329"); t.cone("bag", 330, 0, 200, 520, 6, 1650, 100, "Çöp torbası"); t.cone("bag", 280, 0, 150, 430, 6, 1600, -480)
    return c

def billboard():
    c = Prop("billboard", "Yol kenarı panosu", BIG, "topple")
    f = c.part("feet", "beton ayaklar", CONC); s = c.part("posts", "çelik dikmeler", DARK, steel=True); b = c.part("braces", "arka payandalar", STEEL, steel=True)
    for i, x in enumerate((-3000, 0, 3000)):
        f.box("foot", x-420, x+420, -500, 1900, 0, 350, note="Beton ayak" if i == 0 else ""); s.box("post", x-130, x+130, 60, 320, 355, 7700, note="Çelik dikme" if i == 0 else "")
        b.px("brace", ccw([(1650, 355), (1850, 355), (400, 5600), (325, 5600), (325, 5250)]), x-80, x+80, note="Arka payanda" if i == 0 else "")
    h = c.part("beams", "yatay kirişler", STEEL, steel=True)
    for z in (3300, 5200, 7100): h.box("beam", -4300, 4300, -60, 55, z, z+180, note="Yatay kiriş" if z == 3300 else "")
    for i, (n, col) in enumerate((("panel_a", NAVY := "#16284F"), ("panel_b", "#1B3163"), ("panel_c", NAVY))): c.part(n, "pano levhası", col).box("panel", -4500+i*3005, -1505+i*3005, -190, -65, 2900, 7900, note="Ayrı pano levhası" if i == 0 else "")
    o = c.part("art_road", "resimdeki yol", DARK); o.py("road", [(-3400, 3000), (2200, 3000), (700, 5600), (200, 5600)], -225, -180, note="Ufka giden yol")
    y = c.part("art_sun", "resimdeki güneş", ORANGE); y.py("sun", ngon(1500, 12, 1500, 6100), -215, -180, note="Batan güneş")
    w = c.part("art_line", "yol çizgileri", WHITE)
    for a, z0, z1 in ((0, 3150, 3900), (0, 4200, 4700), (0, 4950, 5250)): g = lambda z: -600+(z-3000)*.4; k = lambda z: 170-(z-3000)*.055; w.py("dash", [(g(z0)-k(z0), z0), (g(z0)+k(z0), z0), (g(z1)+k(z1), z1), (g(z1)-k(z1), z1)], -250, -215, note="Yol çizgisi" if z0 == 3150 else "")
    e = c.part("art_slash", "hız çizgileri", YEL)
    for i in range(3): e.py("speed", [(-4200+i*260, 5300+i*620), (-1700+i*260, 5300+i*620), (-1500+i*260, 5650+i*620), (-4000+i*260, 5650+i*620)], -225, -180, note="Hız çizgisi" if i == 0 else "")
    r = c.part("rim", "pano çerçevesi", RED); r.box("rim_low", -4600, 4600, -240, -50, 2740, 2895, note="Çerçeve"); r.box("rim_top", -4600, 4600, -240, -50, 7905, 8060)
    d = c.part("deck", "bakım yolu", STEEL, steel=True); d.box("deck", -4500, 4500, -1150, -260, 2560, 2640, note="Bakım yolu")
    for x in (-3000, 0, 3000): d.box("deck_arm", x-60, x+60, -1100, 50, 2440, 2555)
    q = c.part("lamp_arms", "projektör kolları", DARK, steel=True); l = c.part("lamps", "projektörler", LIT)
    for i, x in enumerate((-3000, 0, 3000)): q.px("lamp_arm", [(-300, 8060), (-240, 8060), (-240, 8420), (-1100, 8420), (-1100, 8350), (-300, 8350)], x-35, x+35, note="Projektör kolu" if i == 0 else ""); l.taper("lamp", (x-330, x+330, -1250, -950), 8130, (x-200, x+200, -1200, -1000), 8345, "Projektör" if i == 0 else "")
    c.move("lamps", ["lamps"], "pulse", (0, -1100, 8240), (0, 0, 1), .06, .5)
    a = c.part("ladder", "merdiven", STEEL, steel=True)
    for x in (4150, 4550): a.box("ladder_rail", x, x+60, -330, -270, 0, 3600, note="Merdiven" if x < 4300 else "")
    for i in range(6): a.box("rung", 4212, 4548, -325, -275, 600+i*480, 650+i*480)
    return c

ALL = [apartment, office, deco, loft, shop, watertower, busstop, streetlamp, trafficlight, tree, banner, barrier, cone, crane, scaffold, hydrant, newsstand, dumpster, billboard]
PLACES = {"apartment": (0, 0), "office": (-14000, 0), "deco": (14000, 0), "loft": (29000, 0), "shop": (43000, -1000), "watertower": (-25000, 0), "crane": (-41000, 0),
          "billboard": (-38000, -13000), "scaffold": (-27500, -13000), "tree": (-20500, -13000), "streetlamp": (-16500, -13000), "trafficlight": (-9500, -13000), "busstop": (-4000, -13000),
          "banner": (4000, -13000), "newsstand": (11000, -13000), "dumpster": (15500, -13000), "barrier": (20500, -13000), "hydrant": (24000, -13000), "cone": (26000, -13000)}
if __name__ == "__main__": main(ALL, "Şehir çevresi", PLACES)
