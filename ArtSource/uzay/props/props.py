"""Uzay çevresi: tozlu ay yüzeyinde çalışan bir üs ve sivil fırlatma alanı. mm; üst +Z, yola bakan yüz -Y, taban z = 0. Yazı, bayrak, gerçek kurum ya da marka yok; işaretler yalnız geometrik.
Roket sivil bir taşıyıcıdır: göbek kademesi, iki yan yakıt kademesi, yük kaportası; kulesi, göbek kabloları ve tutucularıyla rampada durur. "event" ile kollar açılır, roket yükselir.
Kırılan modellerde her kütle ayrı katıdır (aralarında 5 mm). Patlayanlar: küresel yakıt tankı ve oksijen tüpü rafı."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
WHITE, PANEL, GREY, STEEL, IRON, DARK, INK = "#EDF0F6", "#C9CFDC", "#8D94A6", "#A9B2C4", "#565D70", "#2B303D", "#1D212C"
ORANGE, RED, YEL, GOLD, NAVY, GLOW, LIT, AMBER, CELL, GREEN = "#FF6A2B", "#E8383D", "#FFC61A", "#D8A03A", "#1B2656", "#4FE3FF", "#FFE2A0", "#FFB020", "#24349A", "#27C98A"
ROCK, ROCK2, ROCK3, CONC, CONC2 = "#7C7F95", "#8F93AA", "#66697E", "#9AA0B2", "#747A8D"
MEDIUM = 800

def ccw(p): return p if sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))) > 0 else p[::-1]
def zig(p, face, n, u0, u1, v0, v1, k, w, lo, hi, note="", along="v"):
    """Kafes örgüsü: tek katı zikzak şerit. along='v' yukarı, 'u' yana ilerler."""
    a, b, m, M = (v0, v1, u0, u1) if along == "v" else (u0, u1, v0, v1); t = (b-a)/k; e = w*(M-m)/2/(t+w)
    L = [((m+e, M-e)[i % 2], a+i*t) for i in range(k+1)]; Q = [(q+e, h) for q, h in L]+[(q-e, h) for q, h in reversed(L)]
    if along == "u": Q = [(t, q) for q, t in Q]
    getattr(p, face)(n, ccw(Q), lo, hi, note=note)
def chev(x, z0, h, w, s=1):
    q = [(0, 0), (w*.5, 0), (w, h/2), (w*.5, h), (0, h), (w*.5, h/2)]; return ccw([(x+s*u, z0+v) for u, v in q])
def beam(p, face, n, a, b, w, lo, hi, note=""):
    """İki nokta arasında eğik düz çubuk (cephe düzleminde)."""
    L = math.hypot(b[0]-a[0], b[1]-a[1]); u, v = -(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2
    getattr(p, face)(n, ccw([(round(x), round(z)) for x, z in ((a[0]+u, a[1]+v), (b[0]+u, b[1]+v), (b[0]-u, b[1]-v), (a[0]-u, a[1]-v))]), lo, hi, note=note)
def cham(w, d, c): return [(-w+c, -d), (w-c, -d), (w, -d+c), (w, d-c), (w-c, d), (-w+c, d), (-w, d-c), (-w, -d+c)]
def lathe(p, n, prof, k, cx=0, cy=0, note=""):
    """Düşey dönel gövde: (r, z) profili."""
    for i, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])): p.cone(n, r0, z0, r1, z1, k, cx, cy, note if i == 0 else "")
def tubex(p, n, prof, k, cy, cz, note="", mir=False):
    """x boyunca dönel gövde: (r, x) profili."""
    for i, ((r0, x0), (r1, x1)) in enumerate(zip(prof, prof[1:])): p.loft(n, f"yz({x0:g})", ngon(r0, k, cy, cz), f"yz({x1:g})", ngon(r1, k, cy, cz), mir, note if i == 0 else "")
def tubey(p, n, prof, k, cx, cz, note="", mir=False):
    """y boyunca dönel gövde: (r, y) profili."""
    for i, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])): p.loft(n, f"xz({-y0:g})", ngon(r0, k, cx, cz), f"xz({-y1:g})", ngon(r1, k, cx, cz), mir, note if i == 0 else "")
def lights(p, n, xs, w, y0, y1, z0, z1, note=""): [p.box(n, x-w/2, x+w/2, y0, y1, z0, z1, note=note if i == 0 else "") for i, x in enumerate(xs)]

# ---------- işaret ve kemer
def launchtower():
    c = Prop("launchtower", "Fırlatma kulesi ve roket", HERO, "topple"); RX, TX = 2600, -5000
    b = c.part("pad", "beton rampa", CONC); b.taper("pad", (-9600, 9600, -6800, 6800), 0, (-8600, 8600, -5800, 5800), 1600, "Eğimli rampa kaidesi"); d = c.part("duct", "alev kanalı", INK); d.taper("flame_duct", (RX-2300, RX+2300, -7000, -5000), 150, (RX-1900, RX+1900, -6120, -5000), 1400, "Alev kanalı ağzı"); y = c.part("pad_mark", "ikaz bandı", YEL)
    for s in (-1, 1): y.box("pad_mark", RX+s*3600-260, RX+s*3600+260, -5600, 5600, 1605, 1640, note="Rampada ikaz bandı" if s < 0 else "")
    t = c.part("table", "fırlatma masası", IRON, steel=True); t.pz("table", [(x+RX, v) for x, v in cham(4200, 2500, 700)], 2300, 2900, note="Fırlatma masası")
    for x in (-3400, 3400):
        for v in (-1700, 1700): t.box("table_leg", RX+x-300, RX+x+300, v-300, v+300, 1605, 2295, note="Masa ayağı" if x < 0 and v < 0 else "")
    # roket (sivil taşıyıcı)
    h = c.part("stages", "roket gövdesi", WHITE); h.cyl("core_low", 1500, 3300, 16000, 12, RX, 0, "Göbek kademesi"); h.cyl("core_high", 1500, 17505, 23800, 12, RX, 0, "Üst kademe")
    for s in (-1, 1): lathe(h, "side_stage", [(850, 3300), (850, 13600), (620, 15200), (180, 16200)], 10, RX+s*2450, 0, "Yan yakıt kademesi" if s < 0 else "")
    e = c.part("rings", "ara kademe ve motor eteği", DARK); e.cyl("interstage", 1520, 16005, 17500, 12, RX, 0, "Ara kademe"); e.cone("skirt", 1250, 2905, 1560, 3295, 12, RX, 0, "Motor eteği"); [e.cone("side_skirt", 600, 2905, 900, 3295, 10, RX+s*2450, 0) for s in (-1, 1)]
    for z in (6200, 12600): e.box("side_clamp", RX-1700, RX+1700, -300, 300, z, z+320, note="Yan kademe bağı" if z < 7000 else "")
    o = c.part("bands", "turuncu bantlar", ORANGE); o.cyl("stage_band", 1525, 13900, 15300, 12, RX, 0, "Göbek kademe bandı"); o.cyl("stage_band", 1525, 22300, 22900, 12, RX, 0); [o.cyl("side_band", 875, 11800, 12500, 10, RX+s*2450, 0, "Yan kademe bandı" if s < 0 else "") for s in (-1, 1)]
    f = c.part("fairing", "yük kaportası", PANEL); lathe(f, "fairing", [(1520, 23805), (1950, 24900), (1950, 29400), (1500, 31400), (800, 32900), (240, 33700)], 12, RX, 0, "Yük kaportası"); n_ = c.part("livery", "lacivert bloklar", NAVY)
    n_.box("core_block", RX-420, RX+420, -1540, 1540, 4600, 11800, note="Gövdede düşey blok"); n_.box("fairing_block", RX-600, RX+600, -1990, 1990, 25300, 28700, note="Kaportada düşey blok"); n_.box("fairing_seam", RX-1960, RX+1960, -40, 40, 24950, 29350, note="Kaporta ayrılma çizgisi")
    c.move("rocket", ["stages", "rings", "bands", "fairing", "livery"], "slide", (RX, 0, 9000), (0, 0, 1), 60000, .03, "event")
    k = c.part("clamps", "tutucular", YEL, steel=True)
    for v in (-1, 1): k.box("hold_down", RX-350, RX+350, *sorted((v*1720, v*2350)), 2905, 4200, note="Tutucu ayak" if v < 0 else ""); k.box("hold_head", RX-250, RX+250, *sorted((v*1590, v*1715)), 3700, 4100)
    # kule
    m = c.part("tower", "kule taşıyıcısı", STEEL, steel=True); M = 1700; Z0, Z1 = 1605, 31000
    for x in (-M, M):
        for v in (-M, M): m.box("tower_leg", TX+x-160, TX+x+160, v-160, v+160, Z0, Z1, note="Kule dikmesi" if x < 0 and v < 0 else "")
    for s in (-1, 1): zig(m, "py", "tower_lace", TX-M+165, TX+M-165, Z0+300, Z1-100, 9, 200, s*M-70, s*M+70, "Kule kafesi" if s < 0 else ""); zig(m, "px", "tower_lace", -M+165, M-165, Z0+300, Z1-100, 9, 200, TX+s*M-70, TX+s*M+70)
    q = c.part("decks", "çalışma katları", IRON, steel=True)
    for i, z in enumerate((7200, 12800, 18400, 24000, 29600)): q.box("deck", TX-2300, TX+2300, -2300, 2300, z, z+260, note="Çalışma katı" if i == 0 else "")
    l = c.part("deck_light", "kat ışıkları", GLOW)
    for z in (7200, 12800, 18400, 24000, 29600): l.box("deck_light", TX-2330, TX+2330, -2330, 2330, z+70, z+190, note="Kat ışık çizgisi" if z < 8000 else "")
    u = c.part("lift", "asansör kovası", DARK); u.box("lift_shaft", TX-750, TX+750, -750, 750, Z0, 31000, note="Asansör kovası"); r = c.part("roof", "kule tepesi", ORANGE, steel=True); r.box("tower_roof", TX-2100, TX+2100, -2100, 2100, 31005, 31700, note="Turuncu kule tablası"); r.box("hoist", TX-1500, TX+4300, -350, 350, 32905, 33500, note="Tepe vinci"); r.box("hoist_post", TX-600, TX+600, -500, 500, 31705, 32900)
    w = c.part("rod", "yıldırımlık", WHITE, steel=True); w.cone("rod", 260, 33505, 70, 39500, 6, TX, 0, "Yıldırımlık direği"); a = c.part("arms", "göbek kabloları kolları", WHITE, steel=True); g = c.part("arm_heads", "kol başlıkları", ORANGE)
    for i, (z, x1) in enumerate(((9300, RX-3420), (18900, RX-1580), (26000, RX-2010))):
        a.box("arm_top", TX+2310, x1-350, -420, 420, z+900, z+1080, note="Göbek kablosu kolu" if i == 0 else ""); a.box("arm_low", TX+2310, x1-350, -420, 420, z, z+180); [zig(a, "py", "arm_lace", TX+2330, x1-370, z+182, z+898, max(3, round((x1-TX-2700)/900)), 90, *sorted((s*300, s*400)), along="u") for s in (-1, 1)]
        g.box("arm_head", x1-345, x1, -560, 560, z-150, z+1230, note="Kol başlığı" if i == 0 else "")
    c.move("arms", ["arms", "arm_heads"], "hinge", (TX+2300, 0, 18000), (0, 0, 1), 75, 1, "event")
    v = c.part("floods", "projektörler", LIT); [v.box("flood", x-500, x+500, -6350, -6100, 2600, 3300, note="Rampa projektörü" if x < -8000 else "") for x in (-8300, -6300, 8300)]; vv = c.part("flood_posts", "projektör ayakları", DARK); [vv.box("flood_post", x-110, x+110, -6095, -5900, 700, 3300) for x in (-8300, -6300, 8300)]
    z_ = c.part("beacon", "ikaz ışığı", RED); z_.cyl("beacon", 330, 39505, 40100, 6, TX, 0, "Tepe ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (TX, 0, 39800), (0, 0, 1), .25, 1)
    return c

def stationarch():
    c = Prop("stationarch", "İstasyon modülü kemeri", HERO, "break"); X = 9600; ZC = 10300; R = 2050   # iç açıklık 16 × 8 m
    f = c.part("feet", "temeller", CONC2); y = c.part("feet_mark", "ikaz bandı", YEL)
    for s in (-1, 1): f.taper("foot", (s*X-1500, s*X+1500, -3000, 3000), 0, (s*X-1250, s*X+1250, -2700, 2700), 900, "Temel" if s < 0 else ""); y.box("foot_mark", s*X-1420, s*X+1420, -2920, 2920, 320, 560, note="Sarı ikaz bandı" if s < 0 else "")
    for n, s in (("leg_left", -1), ("leg_right", 1)):
        p = c.part(n, "eğik çelik ayaklar", STEEL, steel=True)
        for q in (-1, 1): p.px("leg", ccw([(q*2500, 905), (q*1800, 905), (q*900, 8000), (q*1500, 8000)]), s*X-420, s*X+420, note="Eğik ayak" if q < 0 else "")
        p.box("leg_tie", s*X-300, s*X+300, -1390, 1390, 4300, 4700, note="Ayak bağı"); p.box("saddle", s*X-900, s*X+900, -1900, 1900, 8005, 8330, note="Modül yatağı")
    k = c.part("legs_light", "ayak ışıkları", GLOW); [k.px("leg_light", ccw([(-2560, 905), (-2500, 905), (-1500, 8000), (-1560, 8000)]), s*X-120, s*X+120, note="Ayak ışık çizgisi" if s < 0 else "") for s in (-1, 1)]
    for i, (x0, x1) in enumerate(((-9000, -3605), (-3595, 3595), (3605, 9000))): m = c.part(f"module_{i}", "basınçlı modül", (WHITE, PANEL, WHITE)[i]); m.px("module", ngon(R, 10, 0, ZC), x0+350, x1-350, note="Basınçlı modül")
    j = c.part("joints_ring", "birleşim halkaları", DARK)
    for x in (-9000, -3950, 3250, 8650): j.px("module_ring", ngon(R-250 if abs(x) < 4000 else R-120, 10, 0, ZC), x+5, x+345 if abs(x) > 8000 else x+695, note="Modül birleşimi" if x == -9000 else "")
    for s in (-1, 1): e = c.part(f"cap_{'ab'[s > 0]}", "uç kapağı", GREY); tubex(e, "end_cap", [(R-120, s*9005), (1200, s*9900), (1000, s*10700)] if s > 0 else [(1000, -10700), (1200, -9900), (R-120, -9005)], 10, 0, ZC, "Kenetlenme kapağı"); 
    b = c.part("bands", "turuncu bantlar", ORANGE); [b.px("module_band", ngon(R+25, 10, 0, ZC), x, x+420, note="Turuncu modül bandı" if x < -7000 else "") for x in (-8300, 7880)]; w = c.part("windows", "ışıklı lombozlar", LIT)
    for x in (-6900, -5700, -4900, 4400, 5200, 6400): w.box("window", x, x+620, -R-20, R+20, ZC-120, ZC+420, note="Işıklı pencere" if x < -6000 else "")
    # yola bakan yön panosu
    n = c.part("sign", "yön panosu", NAVY); n.box("sign", -3000, 3000, -2500, -2060, ZC-1250, ZC+1050, note="Yola bakan pano"); a = c.part("sign_mark", "pano okları", WHITE); [a.py("sign_mark", chev(-2450+i*1300, ZC-700, 1250, 950), -2550, -2495, note="Hız okları" if i == 0 else "") for i in range(4)]; o = c.part("sign_line", "pano çizgisi", ORANGE); o.box("sign_line", -3000, 3000, -2530, -2505, ZC-1250, ZC-1050, note="Turuncu alt çizgi"); g = c.part("sign_light", "pano ışığı", GLOW); g.box("sign_light", -3000, 3000, -2530, -2505, ZC+900, ZC+1050, note="Pano ışık çizgisi")
    # üstte kafes omurga, radyatör ve güneş kanatları
    t = c.part("truss", "kafes omurga", STEEL, steel=True); T0, T1 = ZC+R+300, ZC+R+1500
    for v in (-600, 600): t.box("truss_low", -11500, 11500, v-70, v+70, T0, T0+140, note="Omurga borusu" if v < 0 else "")
    t.box("truss_top", -11500, 11500, -70, 70, T1, T1+140); zig(t, "py", "truss_lace", -11400, 11400, T0+145, T1-5, 18, 110, -50, 50, "Omurga kafesi", "u")
    for x in (-7200, 0, 7200): t.box("truss_post", x-150, x+150, -700, 700, ZC+R-150, T0-5, note="Omurga ayağı" if x < 0 else "")
    for s, nm in ((-1, "left"), (1, "right")):
        q = c.part(f"wing_{nm}", "güneş kanadı", CELL); h = c.part(f"wing_rim_{nm}", "kanat çerçevesi", WHITE, steel=True); zc = T0+700
        for i in range(2):
            x0, x1 = sorted((s*(11950+i*1480), s*(13360+i*1480)))
            for v in (-1, 1): q.box("wing_cell", x0, x1, *sorted((v*350, v*4300)), zc-40, zc+40, note="Güneş paneli" if i == 0 and v < 0 else ""); h.box("wing_rail", x0, x1, *sorted((v*4305, v*4450)), zc-70, zc+70); h.box("wing_line", x0, x1, *sorted((v*2250, v*2360)), zc-60, zc+60)
        h.box("wing_mast", *sorted((s*11600, s*14880)), -130, 130, zc-130, zc+130, note="Kanat mili"); c.move(f"wing_{nm}", [f"wing_{nm}", f"wing_rim_{nm}"], "swing", (s*12000, 0, zc), (1, 0, 0), 24, .06)
    r = c.part("rads", "radyatör panelleri", WHITE); [r.box("rad_plate", x, x+1500, -80, 80, T1+145, T1+1700, note="Dik radyatör paneli" if x < -5000 else "") for x in (-5600, -3900, 2400, 4100)]
    d = c.part("under", "alt donanım", IRON); [d.box("under_box", x-900, x+900, -800, 800, ZC-R-330, ZC-R+60, note="Alt donanım kutusu" if x < 0 else "") for x in (-6000, 6000)]; l = c.part("downlight", "yol aydınlatması", LIT); [l.box("downlight", x-650, x+650, -500, 500, ZC-R-420, ZC-R-335, note="Yolu aydınlatan lamba" if x < 0 else "") for x in (-6000, 6000)]
    for i, x in enumerate((-X, X)): z = c.part(f"flash_{i}", "ikaz ışığı", AMBER); z.box("flash", x-450, x+450, -2060, -1905, 8020, 8310, note="Amber ikaz"); c.move(f"flash_{i}", [f"flash_{i}"], "pulse", (x, -1980, 8165), (0, 1, 0), .14, 1.2+i*.2)
    return c

# ---------- büyük
def habitat():
    c = Prop("habitat", "Yaşam modülü bloğu", BIG, "break")
    b = c.part("slab", "zemin tablası", CONC2); b.pz("slab", cham(8200, 4300, 1200), 0, 450, note="Zemin tablası"); s = c.part("cradles", "modül yatakları", IRON)
    for x in (-6700, -3500, 3500, 6700): s.box("cradle", x-250, x+250, -1500, 2700, 455, 1150, note="Modül yatağı" if x < -6000 else "")
    for n, sg in (("wing_a", -1), ("wing_b", 1)): p = c.part(n, "yatık yaşam modülü", WHITE); tubex(p, "module", [(2150, 2705), (2150, 7000), (1500, 7900)] if sg > 0 else [(1500, -7900), (2150, -7000), (2150, -2705)], 10, 600, 3000, "Yatık modül")
    h = c.part("hub", "iki katlı orta kule", PANEL); lathe(h, "hub", [(2600, 455), (2600, 6300)], 10, 0, 300, "Orta kule"); u = c.part("cupola", "gözlem katı", LIT); u.cyl("cupola", 2150, 6655, 7600, 10, 0, 300, "Işıklı gözlem katı"); r = c.part("hub_roof", "kule çatısı", DARK); r.cyl("hub_collar", 2750, 6305, 6650, 10, 0, 300, "Kat halkası"); r.cone("hub_roof", 2500, 7605, 1500, 8300, 10, 0, 300, "Çatı")
    v = c.part("mullions", "gözlem dikmeleri", DARK); [v.box("mullion", round(2130*math.cos(a))-90, round(2130*math.cos(a))+90, 300+round(2130*math.sin(a))-90, 300+round(2130*math.sin(a))+90, 6655, 7600) for a in (math.pi*(i+.5)/5 for i in range(5, 10))]
    o = c.part("bands", "turuncu bantlar", ORANGE); [o.px("module_band", ngon(2175, 10, 600, 3000), x, x+380, note="Turuncu bant" if x < 0 else "") for x in (-6600, 6220)]; o.cyl("hub_band", 2625, 4900, 5300, 10, 0, 300); w = c.part("windows", "ışıklı pencereler", LIT); [w.box("window", x, x+750, -1570, 2770, 3000, 3650, note="Işıklı pencere" if x < -5000 else "") for x in (-5700, -4400, 3650, 4950)]
    a = c.part("airlock", "hava kilidi", GREY); a.box("airlock", -1300, 1300, -3700, -2300, 455, 3500, note="Hava kilidi"); d = c.part("hatch", "kapak", ORANGE); d.box("hatch", -750, 750, -3790, -3705, 700, 2800, note="Turuncu kapak"); d2 = c.part("hatch_light", "kapı ışığı", GLOW); d2.box("hatch_light", -1000, 1000, -3780, -3705, 2950, 3130, note="Kapı üstü ışık"); d2.box("hatch_window", -300, 300, -3830, -3795, 1900, 2400)
    g = c.part("ramp", "giriş rampası", STEEL, steel=True); g.px("ramp", [(-5600, 0), (-3800, 455), (-3800, 700), (-5600, 120)], -900, 900, note="Giriş rampası")
    k = c.part("rads", "radyatörler", WHITE); [k.box("rad_plate", x-900, x+900, 1200, 1280, 5205, 6900, note="Dik radyatör" if x < 0 else "") for x in (-5600, 5600)]; k2 = c.part("rad_feet", "radyatör ayakları", IRON); [k2.box("rad_foot", x-150, x+150, 1000, 1480, 4850, 5200) for x in (-5600, 5600)]
    t = c.part("mast", "çatı anteni", STEEL, steel=True); t.cone("mast", 130, 8305, 50, 11600, 6, 500, 700, "Çatı anteni"); q = c.part("spinner", "dönen radar", WHITE); q.box("radar", -1500, 500, 100, 300, 8800, 9300, note="Dönen radar"); q.cyl("radar_pin", 140, 8305, 8795, 6, -500, 200); c.move("radar", ["spinner"], "spin", (-500, 200, 9000), (0, 0, 1), 60)
    z = c.part("berm", "toz seti", ROCK2); [z.taper("berm", (s*5200-2700, s*5200+2700, 2900, 4900), 455, (s*5200-2200, s*5200+2200, 2950, 3900), 2100, "Radyasyon seti" if s < 0 else "") for s in (-1, 1)]
    return c

def dish():
    c = Prop("dish", "Büyük çanak anten", BIG, "topple"); ZC = 9700
    b = c.part("plinth", "beton kaide", CONC); b.cone("plinth", 3500, 0, 3000, 900, 8, note="Beton kaide"); s = c.part("pedestal", "döner ayak", PANEL); s.cone("pedestal", 1900, 905, 1300, 4400, 8, note="Ayak"); r = c.part("bearing", "döner tabla", DARK); r.cyl("bearing", 1650, 4405, 4850, 8, note="Döner tabla")
    d = c.part("door", "servis kapısı", ORANGE); d.box("door", -450, 450, -1900, -1500, 905, 2700, note="Servis kapısı")
    y = c.part("yoke", "çatal", STEEL, steel=True); y.box("yoke_beam", -2100, 2100, -600, 1400, 4855, 5500, note="Çatal tabanı"); [y.px("yoke_arm", [(-300, 5505), (1200, 5505), (900, ZC+500), (100, ZC+500)], *sorted((s*1500, s*2100)), note="Çatal kolu" if s < 0 else "") for s in (-1, 1)]
    h = c.part("hub", "çanak göbeği", IRON); tubey(h, "hub", [(1000, 300), (1350, 1500)], 8, 0, ZC, "Çanak göbeği"); h.box("trunnion", -1495, 1495, 300, 900, ZC-300, ZC+300, note="Mil"); w = c.part("weight", "karşı ağırlık", DARK); w.box("weight", -1100, 1100, 1505, 2300, ZC-900, ZC+500, note="Karşı ağırlık")
    p = c.part("bowl", "çanak", WHITE); tubey(p, "bowl", [(4700, -2100), (3300, -900), (1100, 295)], 14, 0, ZC, "Çanak sırtı")
    for (r0, y0), (r1, y1) in (((4560, -2101), (3150, -880)), ((3150, -880), (900, 120))): p.loft("bowl_face", f"xz({-y0:g})", ngon(r0, 14, 0, ZC), f"xz({-y1:g})", ngon(r1, 14, 0, ZC), cut=True, note="Çanak içi")
    e = c.part("bowl_ring", "çanak halkası", ORANGE); A, B = ngon(4780, 14, 0, ZC), ngon(4570, 14, 0, ZC); [e.py("rim", ccw([A[i], A[(i+1) % 14], B[(i+1) % 14], B[i]]), -2240, -2105, note="Turuncu halka" if i == 0 else "") for i in range(14)]
    f = c.part("feed", "odak kutusu", NAVY); tubey(f, "feed", [(330, -5200), (520, -4500)], 8, 0, ZC, "Odak kutusu"); t = c.part("struts", "odak kolları", STEEL, steel=True)
    beam(t, "px", "strut", (-2150, ZC+3700), (-4600, ZC+420), 130, -65, 65, "Odak kolu"); [t.loft("strut", "xz(2150)", ngon(90, 4, s*3300, ZC-1900), "xz(4650)", ngon(90, 4, s*380, ZC-250)) for s in (-1, 1)]
    g = c.part("feed_light", "odak ışığı", GLOW); tubey(g, "feed_light", [(300, -5290), (300, -5205)], 8, 0, ZC, "Odak ışığı")
    c.move("dish", ["yoke", "hub", "weight", "bowl", "bowl_ring", "feed", "struts", "feed_light"], "swing", (0, 0, 4850), (0, 0, 1), 26, .05)
    a = c.part("panel", "kumanda dolabı", GREY); a.box("cabinet", 3700, 5200, -1500, -500, 0, 1900, note="Kumanda dolabı"); a2 = c.part("panel_light", "dolap ışığı", GREEN); a2.box("cabinet_light", 3900, 5000, -1545, -1505, 1450, 1650, note="Durum ışığı")
    return c

def solarfield():
    c = Prop("solarfield", "Güneş paneli dizisi", BIG, "break")
    f = c.part("feet", "ayak pabuçları", CONC2); p = c.part("posts", "direkler", STEEL, steel=True)
    for j, y0 in enumerate((-2700, 2700)):
        for x in (-6200, -2100, 2100, 6200): f.taper("foot", (x-600, x+600, y0-600, y0+600), 0, (x-450, x+450, y0-450, y0+450), 350, "Pabuç" if x < -6000 and j == 0 else ""); p.box("post", x-110, x+110, y0-110, y0+110, 355, 2300, note="Direk" if x < -6000 and j == 0 else "")
        t = c.part(f"tube_{j}", "döner mil", IRON, steel=True); t.box("tube", -7700, 7700, y0-120, y0+120, 2305, 2545, note="Döner mil"); q = c.part(f"cells_{j}", "güneş hücreleri", CELL); r = c.part(f"rims_{j}", "panel çerçeveleri", WHITE); S = lambda u, w: (y0+u*.80-w*.60, 2700+u*.60+w*.80); g = c.part(f"edge_{j}", "kenar ışığı", GLOW)
        for i in range(4):
            x0 = -7600+i*3830; q.px("cell", ccw([S(-1900, 0), S(1900, 0), S(1900, 110), S(-1900, 110)]), x0+70, x0+3630, note="Güneş paneli" if i == 0 else "")
            for u in (-1980, -640, 560, 1900): r.px("panel_rail", ccw([S(u, -20), S(u+80, -20), S(u+80, 150), S(u, 150)]), x0+70, x0+3630, note="Panel çerçevesi" if i == 0 and u < -1000 else "")
            r.px("panel_side", ccw([S(-1980, -20), S(1980, -20), S(1980, 150), S(-1980, 150)]), x0, x0+68); 
        g.px("edge_light", ccw([S(1985, -20), S(2045, -20), S(2045, 130), S(1985, 130)]), -7600, 7520, note="Üst kenar ışığı"); c.move(f"row_{j}", [f"tube_{j}", f"cells_{j}", f"rims_{j}", f"edge_{j}"], "swing", (0, y0, 2425), (1, 0, 0), 9, .05)
    b = c.part("inverter", "güç dolabı", GREY); b.box("inverter", 7900, 9200, -900, 900, 0, 2000, note="Güç dolabı"); o = c.part("inverter_mark", "dolap bandı", ORANGE); o.box("inverter_mark", 7870, 9230, -930, 930, 1400, 1600, note="Turuncu bant"); k = c.part("trunk", "kablo kanalı", DARK); k.box("trunk", 6705, 7895, -200, 200, 0, 220, note="Kablo kanalı")
    return c

def crane():
    c = Prop("crane", "Montaj vinci", BIG, "topple")
    b = c.part("chassis", "tekerlekli şasi", YEL); b.box("chassis", -3000, 3000, -1300, 1300, 1000, 1900, note="Şasi"); t = c.part("tyres", "şasi tekerleri", INK)
    for x in (-2100, 2100): [t.py("tyre", ngon(850, 10, x, 850), *sorted((s*1305, s*1900)), note="Teker" if x < 0 and s < 0 else "") for s in (-1, 1)]
    o = c.part("outriggers", "denge ayakları", IRON, steel=True)
    for x in (-3300, 3005): [o.box("outrigger", x, x+295, *sorted((s*200, s*3300)), 1100, 1450, note="Denge kolu" if x < 0 and s < 0 else "") for s in (-1, 1)]; [o.cone("outrigger_pad", 600, 0, 260, 1095, 6, x+148, s*3000) for s in (-1, 1)]
    r = c.part("slew", "döner tabla", DARK); r.cyl("slew", 1050, 1905, 2300, 8, note="Döner tabla")
    m = c.part("mast", "kafes kule", ORANGE, steel=True); M = 520
    for x in (-M, M): [m.box("mast_leg", x-80, x+80, y-80, y+80, 2305, 11500, note="Kule dikmesi" if x < 0 and y < 0 else "") for y in (-M, M)]
    for s in (-1, 1): zig(m, "py", "mast_lace", -M+85, M-85, 2400, 11450, 9, 100, s*M-35, s*M+35, "Kule kafesi" if s < 0 else ""); zig(m, "px", "mast_lace", -M+85, M-85, 2400, 11450, 9, 100, s*M-35, s*M+35)
    j = c.part("jib", "vinç kolu", ORANGE, steel=True); Z = 11505; j.box("turret", -750, 750, -750, 750, Z, Z+800, note="Kule başı"); [j.box("jib_low", 755, 10800, y, y+90, Z+100, Z+210, note="Kol alt borusu" if y < 0 else "") for y in (-420, 330)]; j.box("jib_top", 755, 10000, -45, 45, Z+1000, Z+1100); zig(j, "py", "jib_lace", 800, 10000, Z+212, Z+998, 11, 90, -30, 30, "Kol kafesi", "u"); j.box("jib_end", 10700, 10800, -325, 325, Z+100, Z+210); j.box("counter_jib", -4200, -755, -400, 400, Z+100, Z+300, note="Karşı kol"); j.box("apex", -250, 250, -250, 250, Z+805, Z+2600, note="Tepe direği")
    beam(j, "py", "tie", (255, Z+2500), (8000, Z+1105), 80, -30, 30, "Gergi"); beam(j, "py", "tie", (-255, Z+2500), (-3800, Z+305), 80, -30, 30)
    w = c.part("ballast", "karşı ağırlık", CONC2); [w.box("ballast", x, x+900, -650, 650, Z-900, Z+95, note="Karşı ağırlık" if x < -3500 else "") for x in (-4100, -3150)]; k = c.part("cab", "vinç kabini", WHITE); k.box("cab", 100, 1500, -1950, -755, Z-700, Z+600, note="Vinç kabini"); g = c.part("cab_glass", "kabin camı", NAVY); g.box("cab_glass", 500, 1540, -1990, -900, Z-250, Z+450, note="Kabin camı")
    h = c.part("hook", "kanca takımı", INK, steel=True); h.box("trolley", 6900, 7900, -480, 480, Z-120, Z+95, note="Kedi arabası"); [h.box("rope", x, x+50, -25, 25, Z-4900, Z-125, note="Halat" if x < 7200 else "") for x in (7100, 7650)]; h.box("hook_block", 6950, 7850, -220, 220, Z-5500, Z-4905, note="Kanca bloğu"); [beam(h, "py", "sling", (7400, Z-5505), (x, Z-6500), 60, -30, 30) for x in (6300, 8500)]
    q = c.part("hung_module", "askıdaki modül", PANEL); q.px("hung_module", ngon(900, 8, 0, Z-7400), 5900, 8900, note="Askıdaki modül"); q2 = c.part("hung_band", "modül bandı", GLOW); q2.px("hung_band", ngon(925, 8, 0, Z-7400), 7200, 7600, note="Modül ışık bandı")
    c.move("crane", ["jib", "ballast", "cab", "cab_glass", "hook", "hung_module", "hung_band"], "swing", (0, 0, Z), (0, 0, 1), 22, .05)
    a = c.part("beacon", "ikaz ışığı", RED); a.cyl("beacon", 260, Z+2605, Z+3100, 6, note="Tepe ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (0, 0, Z+2850), (0, 0, 1), .25, 1.1)
    return c

def lander():
    c = Prop("lander", "Yük indirme aracı", BIG, "break")
    f = c.part("pads", "iniş pabuçları", GREY); l = c.part("legs", "iniş ayakları", STEEL, steel=True)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        f.cone("pad", 700, 0, 420, 300, 8, sx*3500, sy*3500, "İniş pabucu" if i == 0 else ""); l.loft("main_leg", "xy(305)", ngon(170, 6, sx*3500, sy*3500), "xy(3600)", ngon(170, 6, sx*2050, sy*2050), note="Ana ayak" if i == 0 else ""); [l.loft("side_strut", "xy(1300)", ngon(95, 4, sx*3050, sy*3050), "xy(2050)", ngon(95, 4, sx*u, sy*v)) for u, v in ((2350, 1000), (1000, 2350))]
    b = c.part("foil", "altın yalıtımlı alt gövde", GOLD); b.pz("descent_body", cham(2700, 2700, 1100), 1900, 3900, note="Alt gövde"); d = c.part("deck", "yük güvertesi", IRON); d.pz("deck", cham(3000, 3000, 1200), 3905, 4200, note="Yük güvertesi"); e = c.part("bell", "iniş motoru", DARK); e.cone("bell", 1050, 900, 480, 1895, 10, note="İniş motoru")
    k = c.part("panels", "yan paneller", PANEL); [k.box("side_panel", -1100, 1100, *sorted((s*2705, s*2800)), 2150, 3650, note="Yan panel" if s < 0 else "") for s in (-1, 1)]; k.box("side_panel", 2705, 2800, -1100, 1100, 2150, 3650); k.box("side_panel", -2800, -2705, -1100, 1100, 2150, 3650)
    a = c.part("cabin", "üst kabin", WHITE); a.loft("cabin", "xy(4205)", cham(1900, 1700, 700), "xy(6300)", cham(1900, 1700, 700), note="Üst kabin"); a.taper("cabin_top", (-1250, 1250, -1100, 1100), 6305, (-800, 800, -700, 700), 7000, "Kenetlenme boynu"); w = c.part("cabin_glass", "kabin camı", NAVY); w.py("cabin_glass", ccw([(-1100, 5350), (350, 5350), (150, 6050), (-1100, 6050)]), -1745, -1650, note="Geniş kabin camı"); w.box("side_glass", -1945, -1850, -800, 500, 5350, 6050, note="Yan cam"); hh = c.part("cabin_hatch", "servis kapağı", ORANGE); hh.box("cabin_hatch", 480, 1080, -1750, -1650, 4500, 5900, note="Servis kapağı")
    t = c.part("tanks", "güverte tankı", PANEL); lathe(t, "tank", [(380, 4205), (780, 4500), (780, 5700), (380, 6000)], 8, 2420, 900, "Güverte tankı"); tb = c.part("tank_band", "tank bandı", ORANGE); tb.cyl("tank_band", 800, 5000, 5250, 8, 2420, 900, "Turuncu bant"); cs = c.part("cases", "yük kasaları", IRON); cs.box("cargo_case", -2850, -1960, -700, 1300, 4205, 5100, note="Yük kasası"); cs.box("cargo_case", -2700, -1960, -400, 1000, 5105, 5750)
    g = c.part("ladder", "merdiven", STEEL, steel=True); [g.px("ladder_rail", ccw([(-4700, 0), (-4560, 0), (-2900, 3900), (-3040, 3900)]), x, x+90, note="Merdiven" if x < 0 else "") for x in (-450, 360)]; [g.box("ladder_rung", -355, 355, round(-4630+z*.4256)-60, round(-4630+z*.4256)+60, z, z+70) for z in range(500, 3700, 520)]
    o = c.part("bands", "ışık çizgisi", GLOW); o.pz("deck_light", cham(3040, 3040, 1216), 4000, 4100, note="Güverte ışığı"); r = c.part("radar", "yön anteni", WHITE); tubey(r, "radar_dish", [(560, 350), (180, 650)], 8, 550, 7900, "Yön anteni"); r.box("radar_post", 490, 610, 655, 760, 6305, 8000, note="Anten direği"); c.move("radar", ["radar"], "swing", (550, 700, 7005), (0, 0, 1), 35, .1)
    return c

def rovergarage():
    c = Prop("rovergarage", "Araç garajı", BIG, "break")
    b = c.part("slab", "beton zemin", CONC2); b.box("slab", -6200, 6200, -5200, 4600, 0, 300, note="Beton zemin"); y = c.part("slab_mark", "giriş bandı", YEL); [y.box("slab_mark", x, x+500, -5100, -4600, 305, 330, note="Giriş bandı" if x < -3000 else "") for x in (-3400, -2000, -600, 800, 2200)]
    w = c.part("walls", "yalıtımlı duvarlar", WHITE); w.box("side_wall", -5000, -4600, -3400, 3600, 305, 3400, note="Yan duvar"); w.box("side_wall", 4600, 5000, -3400, 3600, 305, 3400); w.box("back_wall", -4595, 4595, 3200, 3600, 305, 3400, note="Arka duvar"); r = c.part("roof", "kırık çatı", PANEL); r.py("roof", ccw([(-5100, 3405), (5100, 3405), (5100, 3700), (3300, 5300), (-3300, 5300), (-5100, 3700)]), -3700, 3800, note="Kırık çatı")
    o = c.part("portal", "turuncu kapı çerçevesi", ORANGE); [o.box("portal_post", *sorted((s*4100, s*5150)), -3900, -3405, 305, 3400, note="Kapı dikmesi" if s < 0 else "") for s in (-1, 1)]; o.py("portal_head", ccw([(-5250, 3405), (5250, 3405), (5250, 3800), (3400, 5480), (-3400, 5480), (-5250, 3800)]), -4000, -3705, note="Kapı alnı")
    d = c.part("door", "katlanır kapı", GREY); [d.box("door_leaf", -4050, 4050, -3380, -3280, 2350+i*350, 2350+i*350+330, note="Kapı kanadı" if i == 0 else "") for i in range(3)]; c.move("door", ["door"], "slide", (0, -3330, 2800), (0, 0, 1), 260, .08)
    i_ = c.part("inside", "ışıklı arka duvar", LIT); i_.box("work_light", -3800, 3800, 3120, 3195, 2300, 2900, note="Işıklı çalışma duvarı"); s = c.part("shelves", "raflar", DARK); s.box("shelf", -4500, -3700, -1500, 3000, 305, 2100, note="Raf"); s.box("bench", -2400, 2400, 2400, 3100, 305, 1250, note="Tezgâh"); t = c.part("tyres", "yedek lastikler", INK); [t.cyl("spare_tyre", 520, 305+i*330, 600+i*330, 10, 3700, 1600, "Yedek lastik" if i == 0 else "") for i in range(4)]
    v = c.part("cart", "servis aracı", ORANGE); v.box("cart_body", -1100, 1100, -900, 1500, 750, 1300, note="Servis aracı"); v.box("cart_seat", -900, 900, 400, 1200, 1305, 1900); v2 = c.part("cart_wheels", "araç tekerleri", INK); [v2.px("cart_wheel", ngon(450, 8, y0, 755), *sorted((q*1105, q*1450)), note="Araç tekeri" if y0 < 0 and q < 0 else "") for y0 in (-500, 1100) for q in (-1, 1)]
    a = c.part("lock", "hava kilidi tüpü", GREY); a.px("lock", ngon(1250, 8, 800, 1650), 5005, 7600, note="Hava kilidi tüpü"); a2 = c.part("lock_ring", "kilit halkası", GLOW); a2.px("lock_ring", ngon(1285, 8, 800, 1650), 6500, 6680, note="Işıklı halka"); a3 = c.part("lock_cap", "tüp kapağı", ORANGE); a3.px("lock_cap", ngon(950, 8, 800, 1650), 7605, 7760, note="Tüp kapağı")
    m = c.part("sign", "alın levhası", NAVY); m.box("sign", -2600, 2600, -4080, -4005, 4050, 5000, note="Alın levhası"); m2 = c.part("sign_mark", "levha okları", WHITE); [m2.py("sign_mark", chev(-1900+i*1300, 4200, 650, 700), -4130, -4085, note="Oklar" if i == 0 else "") for i in range(3)]
    q = c.part("roof_kit", "çatı radyatörleri", STEEL); [q.box("roof_rad", x, x+1500, -2600, 2600, 5305, 5520, note="Çatı radyatörü" if x < -2000 else "") for x in (-2600, -750, 1100)]
    return c

# ---------- orta
def fueltank():
    c = Prop("fueltank", "Küresel yakıt tankı", MEDIUM, "burst"); ZC, R = 3900, 2350
    b = c.part("slab", "beton halka", CONC2); b.cyl("slab", 2900, 0, 300, 10, note="Beton zemin"); l = c.part("legs", "tank ayakları", STEEL, steel=True)
    for i in range(6): a = math.pi*(i+.5)/3; x, y = round(2120*math.cos(a)), round(2120*math.sin(a)); l.box("leg", x-130, x+130, y-130, y+130, 305, ZC, note="Tank ayağı" if i == 0 else "")
    s = c.part("sphere", "küre tank", WHITE); P = [(round(R*math.cos(t), 1), round(ZC+R*math.sin(t))) for t in (math.radians(q) for q in (-72, -45, -15, 15, 45, 72))]; lathe(s, "sphere", P, 12, note="Küre tank")
    o = c.part("band", "turuncu kuşak", ORANGE); o.cyl("band", R*.966+45, ZC-260, ZC+260, 12, note="Turuncu kuşak"); w = c.part("walk", "tepe platformu", IRON, steel=True); w.cyl("walk", 1050, ZC+2240, ZC+2360, 8, note="Tepe platformu"); w.cyl("valve_box", 330, ZC+2365, ZC+2900, 6, note="Tepe vanası")
    [w.box("rail_post", round(960*math.cos(a))-35, round(960*math.cos(a))+35, round(960*math.sin(a))-35, round(960*math.sin(a))+35, ZC+2365, ZC+3250) for a in (math.pi*(i+.5)/2 for i in range(4))]; w.cyl("rail_ring", 1030, ZC+3255, ZC+3330, 8, note="Korkuluk halkası")
    g = c.part("ladder", "merdiven", YEL, steel=True); [g.box("ladder_rail", x, x+60, -2750, -2670, 305, ZC+2360, note="Merdiven" if x < 0 else "") for x in (-300, 240)]; [g.box("ladder_rung", -238, 238, -2735, -2685, z, z+50) for z in range(900, 6000, 850)]; g.box("ladder_top", -300, 300, -2665, -1000, ZC+2240, ZC+2355)
    p = c.part("pipes", "dolum hattı", DARK, steel=True); p.cyl("drain", 200, 305, 1600, 6, note="Alt boru"); p.box("feed_line", 205, 3700, -130, 130, 600, 860, note="Dolum hattı"); v = c.part("valve", "vana", RED); v.px("valve_wheel", ngon(380, 6, 0, 730), 2900, 3000, note="Vana"); k = c.part("glow", "seviye ışığı", GLOW); k.cyl("level_light", R*.966+60, ZC+300, ZC+360, 12, note="Kuşak ışığı")
    return c

def oxygen():
    c = Prop("oxygen", "Oksijen tüpü rafı", MEDIUM, "burst")
    b = c.part("skid", "kızak", IRON, steel=True); [b.box("skid", -2300, 2300, y, y+260, 0, 260, note="Kızak" if y < 0 else "") for y in (-900, 640)]; b.box("tray", -2300, 2300, -900, 900, 265, 400, note="Tabla")
    f = c.part("rack", "raf çerçevesi", ORANGE, steel=True)
    for x in (-2300, 2160): [f.box("rack_post", x, x+140, y, y+140, 405, 3100, note="Raf dikmesi" if x < 0 and y < 0 else "") for y in (-900, 760)]
    for z in (1250, 2300): f.box("rack_rail", -2155, 2155, -900, -820, z, z+140, note="Ön kuşak" if z < 2000 else ""); f.box("rack_rail", -2155, 2155, 820, 900, z, z+140)
    f.box("rack_roof", -2300, 2300, -900, 900, 3105, 3230, note="Üst tabla")
    for i, x in enumerate((-1680, -840, 0, 840, 1680)): q = c.part(f"bottle_{i}", "basınç tüpü", (WHITE, PANEL)[i % 2]); lathe(q, "bottle", [(370, 405), (370, 2350), (150, 2650)], 10, x, 0, "Oksijen tüpü"); 
    v = c.part("valves", "vanalar", RED); [v.box("valve", x-90, x+90, -90, 90, 2655, 2800, note="Vana" if x < -1000 else "") for x in (-1680, -840, 0, 840, 1680)]; m = c.part("manifold", "toplama borusu", DARK, steel=True); m.box("manifold", -1900, 1900, -50, 50, 2805, 2900, note="Toplama borusu")
    g = c.part("bands", "tüp bantları", GLOW); [g.cyl("bottle_band", 385, 1700, 1850, 10, x, 0, "Mavi tüp bandı" if x < -1000 else "") for x in (-1680, -840, 0, 840, 1680)]; p = c.part("gauge", "basınç panosu", NAVY); p.box("gauge", 1200, 2050, -985, -905, 1500, 2200, note="Basınç panosu"); p2 = c.part("gauge_light", "pano ışığı", GREEN); p2.box("gauge_light", 1320, 1930, -1015, -990, 1950, 2080, note="Durum ışığı")
    return c

def commsmast():
    c = Prop("commsmast", "Haberleşme direği", BIG, "topple"); H = 14500
    b = c.part("plinth", "beton ayak", CONC); b.taper("plinth", (-1500, 1500, -1500, 1500), 0, (-1200, 1200, -1200, 1200), 700, "Beton ayak"); m = c.part("mast", "kafes direk", RED, steel=True); w = c.part("mast_white", "beyaz direk bölümü", WHITE, steel=True)
    for i, (z0, z1, M) in enumerate(((705, 5300, 750), (5505, 10000, 580), (10205, H, 420))):
        q = (m, w, m)[i]
        for x in (-M, M): [q.box("mast_leg", x-75, x+75, y-75, y+75, z0, z1, note="Direk ayağı" if i == 0 and x < 0 and y < 0 else "") for y in (-M, M)]
        for s in (-1, 1): zig(q, "py", "mast_lace", -M+80, M-80, z0+80, z1-80, 4, 100, s*M-35, s*M+35, "Direk kafesi" if s < 0 and i == 0 else ""); zig(q, "px", "mast_lace", -M+80, M-80, z0+80, z1-80, 4, 100, s*M-35, s*M+35)
    d = c.part("decks", "ara katlar", DARK, steel=True); d.box("deck", -950, 950, -950, 950, 5305, 5500, note="Ara kat"); d.box("deck", -750, 750, -750, 750, 10005, 10200); d.box("deck", -800, 800, -800, 800, H+5, H+200, note="Tepe katı")
    p = c.part("dishes", "çanaklar", WHITE); tubey(p, "dish_a", [(1050, -1500), (400, -800)], 10, 0, 8200, "Çanak"); tubey(p, "dish_b", [(700, -1200), (260, -700)], 8, 250, 11700); p2 = c.part("dish_faces", "çanak yüzleri", GREY); tubey(p2, "dish_face", [(900, -1540), (900, -1505)], 10, 0, 8200, "Çanak yüzü"); tubey(p2, "dish_face", [(580, -1240), (580, -1205)], 8, 250, 11700)
    a = c.part("panels", "panel antenler", PANEL); [a.box("panel_antenna", x-180, x+180, y-180, y+180, H+205, H+2000, note="Panel anten" if x < 0 else "") for x, y in ((-560, -500), (560, -500), (0, 560))]; r = c.part("radar", "dönen radar", ORANGE); r.box("radar", -1500, 1500, -110, 110, H+2500, H+3000, note="Dönen radar"); r.box("radar_pin", -90, 90, -90, 90, H+205, H+2495); c.move("radar", ["radar"], "spin", (0, 0, H+2700), (0, 0, 1), 80)
    k = c.part("cabinet", "radyo dolabı", GREY); k.box("cabinet", 1700, 3100, -600, 600, 0, 1900, note="Radyo dolabı"); g = c.part("cabinet_light", "dolap ışığı", GLOW); g.box("cabinet_light", 1850, 2950, -640, -605, 1450, 1600, note="Dolap ışığı"); e = c.part("beacon", "ikaz ışığı", RED); e.box("beacon", 640, 940, -940, -805, H+20, H+180, note="Kırmızı ışık"); c.move("beacon", ["beacon"], "pulse", (790, -870, H+100), (0, 0, 1), .4, 1.2)
    return c

def cargobox():
    c = Prop("cargobox", "Kafesli yük konteynerleri", MEDIUM, "break")
    def box(n, x, y, z, col, mark):
        L, W, H = 3000, 1200, 2400; p = c.part(n, "konteyner gövdesi", col); p.box("container", x-L+130, x+L-130, y-W+130, y+W-130, z+130, z+H-130, note="Konteyner gövdesi"); f = c.part(n+"_rack", "konteyner kafesi", DARK, steel=True)
        for sx in (-1, 1): [f.box("corner_post", *sorted((x+sx*L, x+sx*(L-125))), *sorted((y+sy*W, y+sy*(W-125))), z, z+H, note="Köşe dikmesi" if sx < 0 and sy < 0 else "") for sy in (-1, 1)]
        for zz in (z, z+H-125): [f.box("side_rail", x-L+130, x+L-130, *sorted((y+sy*W, y+sy*(W-125))), zz, zz+125) for sy in (-1, 1)]
        r = c.part(n+"_ribs", "oluklar", mark); [r.box("rib", x-2300+i*760, x-2100+i*760, y-W+85, y+W-85, z+250, z+H-250, note="Gövde oluğu" if i == 0 else "") for i in range(4)]; q = c.part(n+"_mark", "yük işareti", mark); q.py("cargo_mark", chev(x+900, z+650, 1100, 1000), y-W+80, y-W+126, note="Yön işareti")
    box("lower", 0, 0, 0, WHITE, ORANGE); box("upper", 500, 60, 2405, ORANGE, WHITE); l = c.part("lamp", "kilit ışığı", GLOW); l.box("lock_light", -2600, -1900, -1240, -1205, 2300, 2370, note="Kilit ışığı"); k = c.part("crate", "yan sandık", GREY); k.box("crate", -5000, -3300, -900, 700, 0, 1300, note="Yan sandık"); k2 = c.part("crate_strap", "sandık kayışı", YEL); [k2.box("crate_strap", x, x+130, -930, 730, 0, 1330, note="Sandık kayışı" if x < -4500 else "") for x in (-4700, -3750)]
    return c

def pipeline():
    c = Prop("pipeline", "Yakıt boru hattı", MEDIUM, "break")
    s = c.part("stands", "boru ayakları", IRON, steel=True)
    for x in (-5200, 0, 5200): s.box("stand_foot", x-350, x+350, -1300, 1300, 0, 200, note="Ayak tabanı" if x < 0 else ""); [s.box("stand_post", x-120, x+120, y-120, y+120, 205, 1300) for y in (-1000, 1000)]; s.box("stand_beam", x-160, x+160, -1300, 1300, 1305, 1500, note="Ayak kirişi" if x < 0 else "")
    for i, (x0, x1) in enumerate(((-6300, -2105), (-2095, 2095), (2105, 6300))): p = c.part(f"pipe_{i}", "yalıtımlı boru", (WHITE, PANEL, WHITE)[i]); p.px("pipe", ngon(430, 8, -560, 1935), x0, x1, note="Yalıtımlı kalın boru"); q = c.part(f"pipe_thin_{i}", "ince boru", (ORANGE, "#E45C20", ORANGE)[i]); q.px("pipe_thin", ngon(260, 8, 560, 1765), x0, x1, note="Turuncu ince boru")
    f = c.part("flanges", "flanşlar", DARK, steel=True); [f.px("flange", ngon(560, 8, -560, 1935), x-130, x+130, note="Flanş" if x < 0 else "") for x in (-2100, 2100)]; [f.px("flange", ngon(360, 8, 560, 1765), x-100, x+100) for x in (-2100, 2100)]
    v = c.part("valve", "vana", RED); v.cyl("valve_wheel", 480, 3000, 3090, 8, 1000, -560, "Vana volanı"); v.cyl("valve_stem", 110, 2370, 2995, 6, 1000, -560); g = c.part("bands", "akış bantları", GLOW); [g.px("flow_band", ngon(450, 8, -560, 1935), x, x+160, note="Akış bandı" if x < -3000 else "") for x in (-4000, -3650, 3500, 3850)]
    b = c.part("pump", "pompa kutusu", GREY); b.box("pump", -3400, -1800, -500, 500, 0, 1200, note="Pompa kutusu"); b2 = c.part("pump_fan", "pompa fanı", INK); b2.box("fan_blade", -3000, -2200, -560, -510, 540, 660, note="Pompa fanı"); b2.box("fan_blade_b", -2660, -2540, -600, -565, 200, 1000); c.move("pump_fan", ["pump_fan"], "spin", (-2600, -550, 600), (0, 1, 0), 240)
    return c

def rockspire():
    c = Prop("rockspire", "Kaya dişi", BIG)
    a = c.part("spire", "ana kaya", ROCK); P = [(3300, 0, 0, 0), (2350, 1500, 350, 150), (2100, 4600, -350, 300), (1150, 6300, 450, 100), (1000, 9000, 150, 500), (260, 10700, 900, 300)]
    for i, ((r0, z0, x0, y0), (r1, z1, x1, y1)) in enumerate(zip(P, P[1:])): a.loft("spire", f"xy({z0})", ngon(r0, 7, x0, y0, .2), f"xy({z1})", ngon(r1, 7, x1, y1, .2), note="Kaya dişi" if i == 0 else "")
    b = c.part("shoulder", "yan kaya", ROCK2); Q = [(2200, 0, 3000, -500), (1700, 1700, 2900, -300), (1050, 3700, 3150, -200), (260, 5000, 2850, 0)]
    for (r0, z0, x0, y0), (r1, z1, x1, y1) in zip(Q, Q[1:]): b.loft("shoulder", f"xy({z0})", ngon(r0, 6, x0, y0, .3), f"xy({z1})", ngon(r1, 6, x1, y1, .3))
    d = c.part("slabs", "koyu bloklar", ROCK3); d.cone("block", 1500, 0, 850, 1500, 6, -3100, -700, "Dökülmüş blok"); d.cone("block", 900, 0, 450, 900, 5, -1500, -2900); d.cone("block", 1100, 0, 600, 1100, 5, 1300, -2700); s = c.part("strata", "açık katman", "#A6AAC0"); s.loft("strata", "xy(1560)", ngon(2400, 7, 350, 150, .2), "xy(1900)", ngon(2330, 7, 270, 170, .2), note="Açık kaya katmanı"); return c

def floodmast():
    c = Prop("floodmast", "Projektör direği", MEDIUM, "topple"); H = 8200
    b = c.part("cart", "akü kaidesi", ORANGE); b.taper("cart", (-1100, 1100, -900, 900), 0, (-900, 900, -750, 750), 900, "Akü kaidesi"); p = c.part("pole", "direk", STEEL, steel=True); p.cone("pole", 200, 905, 110, H, 6, note="Direk"); s = c.part("stays", "payandalar", IRON, steel=True); beam(s, "py", "stay", (-850, 905), (-150, 3000), 110, -50, 50, "Payanda"); beam(s, "py", "stay", (850, 905), (150, 3000), 110, -50, 50)
    h = c.part("head", "lamba çerçevesi", DARK, steel=True); h.box("head_beam", -1700, 1700, -130, 130, H+5, H+250, note="Üst kiriş"); h.box("head_beam", -1700, 1700, -130, 130, H+1255, H+1450); h.box("head_post", -130, 130, -130, 130, H+255, H+1250); l = c.part("lamps", "projektörler", LIT); q = c.part("lamp_cases", "projektör kasaları", GREY)
    for z in (H-250, H+1000): [(q.px("lamp_case", ccw([(-500, z), (-135, z+100), (-135, z+700), (-350, z+800)]), x-480, x+480, note="Projektör kasası" if x < 0 and z < H else ""), l.px("lamp_face", ccw([(-560, z+40), (-505, z+40), (-355, z+760), (-410, z+760)]), x-420, x+420, note="Projektör" if x < 0 and z < H else "")) for x in (-1150, 1150)]
    g = c.part("glow", "akü ışığı", GLOW); g.box("cart_light", -700, 700, -935, -840, 420, 520, note="Akü ışığı"); return c

# ---------- küçük
def craterrock():
    c = Prop("craterrock", "Krater kayası", SMALL)
    a = c.part("rock", "kaya", ROCK); P = [(1150, 0, 0, 0), (1200, 550, 50, 0), (820, 1250, 120, 60), (330, 1650, 60, 120)]
    for i, ((r0, z0, x0, y0), (r1, z1, x1, y1)) in enumerate(zip(P, P[1:])): a.loft("rock", f"xy({z0})", ngon(r0, 7, x0, y0, .1), f"xy({z1})", ngon(r1, 7, x1, y1, .1), note="Kaya" if i == 0 else "")
    b = c.part("chips", "kırık parçalar", ROCK2); b.cone("chip", 520, 0, 260, 620, 5, -900, -650, "Kırık parça"); b.cone("chip", 380, 0, 170, 420, 5, 900, -800); b.cone("chip", 300, 0, 160, 300, 5, 250, -1150); s = c.part("facet", "açık katman", "#A6AAC0"); s.loft("facet", "xy(600)", ngon(1190, 7, 54, 3, .1), "xy(720)", ngon(1125, 7, 64, 11, .1), note="Açık katman"); return c

def barrier():
    c = Prop("barrier", "Işıklı yol bariyeri", SMALL, "break"); S = lambda e, z0, z1, a, b: ccw([(-a-e, z0), (a+e, z0), (b+e, z1), (-b-e, z1)])
    for i, x in enumerate((-615, 615)): p = c.part(f"block_{i}", "bariyer bloğu", (WHITE, ORANGE)[i]); p.px("block_low", S(0, 0, 350, 380, 300), x-600, x+600, note="Bariyer tabanı"); p.px("block_high", S(0, 355, 1000, 220, 150), x-600, x+600, note="Bariyer gövdesi")
    for i, x in enumerate((-615, 615)): q = c.part(f"mark_{i}", "eğik bloklar", (ORANGE, WHITE)[i]); [q.py("slash_mark", ccw([(x+d, 80), (x+d+180, 80), (x+d+280, 260), (x+d+100, 260)]), -385, -300, note="Eğik blok" if d < 0 else "") for d in (-480, 60)]
    g = c.part("light_strip", "ışık şeridi", GLOW); g.box("light_strip", -1180, 1180, -70, 70, 1005, 1090, note="Üst ışık şeridi"); c.move("light_strip", ["light_strip"], "pulse", (0, 0, 1045), (0, 0, 1), .06, .8); r = c.part("reflectors", "reflektörler", RED); [r.box("reflector", x-110, x+110, -260, -200, 560, 700, note="Reflektör" if x < 0 else "") for x in (-1000, 1000)]; k = c.part("links", "bağlantılar", DARK); [k.box("link", x-60, x+60, -90, 90, 500, 800) for x in (-1280, 0, 1280)]; return c

def beacon():
    c = Prop("beacon", "Pist işaret lambası", SMALL, "break")
    b = c.part("foot", "ağır taban", DARK); b.cone("foot", 430, 0, 320, 180, 8, note="Ağır taban"); p = c.part("post", "direk", WHITE); p.cone("post", 170, 185, 120, 620, 8, note="Alt direk"); p.cyl("upper_post", 116, 905, 1150, 8); o = c.part("band", "turuncu bölüm", ORANGE); o.cone("band", 120, 625, 116, 900, 8, note="Turuncu bölüm"); g = c.part("lamp", "işaret ışığı", GLOW); g.cone("lamp", 190, 1305, 150, 1560, 8, note="İşaret ışığı"); h = c.part("cap", "lamba kafesi", DARK); h.cyl("collar", 220, 1155, 1300, 8, note="Boyun"); h.cone("cap", 230, 1565, 120, 1680, 8, note="Kapak"); c.move("lamp", ["lamp"], "pulse", (0, 0, 1430), (0, 0, 1), .16, 1.2)
    f = c.part("fins", "reflektör levhaları", AMBER); f.box("fin", -330, 330, -20, 20, 660, 860, note="Reflektör levhası"); return c

def cablereel():
    c = Prop("cablereel", "Kablo makarası", SMALL, "break")
    s = c.part("stand", "çelik sehpa", IRON, steel=True); [s.px("stand", ccw([(-700, 0), (700, 0), (120, 1000), (-120, 1000)]), *sorted((q*760, q*840)), note="Sehpa yanı" if q < 0 else "") for q in (-1, 1)]; s.box("stand_tie", -755, 755, -640, -540, 60, 160, note="Sehpa bağı"); s.box("stand_tie", -755, 755, 540, 640, 60, 160)
    d = c.part("flanges", "makara yanakları", ORANGE); [d.px("flange", ngon(780, 10, 0, 1000), *sorted((q*560, q*640)), note="Makara yanağı" if q < 0 else "") for q in (-1, 1)]; k = c.part("cable", "kablo sarımı", INK); k.px("cable", ngon(560, 10, 0, 1000), -555, 555, note="Kablo sarımı"); g = c.part("cable_line", "ışıklı kablo", GLOW); g.px("cable_line", ngon(580, 10, 0, 1000), 100, 200, note="Işıklı kablo turu"); a = c.part("axle", "mil", STEEL, steel=True); a.px("axle", ngon(90, 6, 0, 1000), -950, 950, note="Mil"); return c

def signboard():
    c = Prop("signboard", "Viraj levhası", SMALL, "break")
    b = c.part("ballast", "ağırlık torbaları", ROCK2); [b.taper("ballast", (x-330, x+330, -330, 330), 0, (x-230, x+230, -230, 230), 260, "Toz torbası" if x < 0 else "") for x in (-800, 800)]; p = c.part("posts", "ayaklar", STEEL, steel=True); [p.box("post", x-45, x+45, -45, 45, 265, 1900, note="Ayak" if x < 0 else "") for x in (-800, 800)]
    n = c.part("board", "levha", NAVY); n.box("board", -1200, 1200, -140, -50, 800, 1900, note="Levha"); o = c.part("chevrons", "yön okları", ORANGE); [o.py("chevron", chev(-1000+i*680, 950, 800, 620), -185, -145, note="Yön oku" if i == 0 else "") for i in range(3)]; g = c.part("edge_light", "kenar ışığı", GLOW); g.box("edge_light", -1200, 1200, -150, -40, 1905, 1970, note="Üst ışık çizgisi"); r = c.part("stays", "arka destekler", IRON, steel=True); [beam(r, "px", "stay", (560, 20), (80, 1300), 60, x-30, x+30, "Arka destek" if x < 0 else "") for x in (-800, 800)]; return c

ALL = [launchtower, stationarch, habitat, dish, solarfield, crane, lander, rovergarage, fueltank, oxygen, commsmast, cargobox, pipeline, rockspire, floodmast, craterrock, barrier, beacon, cablereel, signboard]
PLACES = {"launchtower": (0, 0), "stationarch": (-29000, 0), "habitat": (20000, 0), "dish": (36000, 0), "crane": (-58000, 0), "solarfield": (52000, 0),
          "lander": (-46000, -18000), "rovergarage": (-31000, -18000), "fueltank": (-18500, -18000), "oxygen": (-11500, -18000), "commsmast": (-5000, -18000), "cargobox": (5000, -18000), "pipeline": (17500, -18000), "rockspire": (31000, -18000), "floodmast": (40000, -18000),
          "craterrock": (-9000, -27000), "barrier": (-4500, -27000), "beacon": (-1000, -27000), "cablereel": (2500, -27000), "signboard": (6500, -27000)}
if __name__ == "__main__": main(ALL, "Uzay çevresi", PLACES)
