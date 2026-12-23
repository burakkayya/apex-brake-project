"""Otoyol çevresi: gün batımında çok şeritli çevre yolu. mm; üst +Z, yola bakan yüz -Y, taban z = 0. Yazı ve gerçek marka yok; pano ve levhalar yalnız geometrik.
Kırılan modellerde her kütle ayrı katıdır: direk bölümü, pano levhası, kabin duvarı, varil ayrı ayrı dağılır. Patlayanlar sivil donanım: akaryakıt istasyonu ve LPG tankı."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
CONC, CONC2, STEEL, IRON, DARK, INK = "#A9AFB8", "#878E9A", "#93A0B0", "#5E6979", "#2E3542", "#23262E"
BLUE, NAVY, SKYB, WHITE, ORANGE, YEL, RED, GREEN = "#2B5BD7", "#1B2F66", "#3F78F0", "#F2F4F8", "#F0762E", "#FFC928", "#E0362A", "#2FB36A"
GLASS, LIT, AMBER = "#26456E", "#FFD98A", "#FFB020"
MEDIUM = 800

def ccw(p): return p if sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))) > 0 else p[::-1]
def zig(p, face, n, u0, u1, v0, v1, k, w, lo, hi, note="", along="v"):
    """Kafes örgüsü: tek katı zikzak şerit. along='v' yukarı, 'u' yana ilerler."""
    a, b, m, M = (v0, v1, u0, u1) if along == "v" else (u0, u1, v0, v1); t = (b-a)/k; e = w*(M-m)/2/(t+w)
    L = [((m+e, M-e)[i % 2], a+i*t) for i in range(k+1)]; Q = [(q+e, h) for q, h in L]+[(q-e, h) for q, h in reversed(L)]
    if along == "u": Q = [(t, q) for q, t in Q]
    getattr(p, face)(n, ccw(Q), lo, hi, note=note)
def strut(p, n, a, b, w, note=""):
    q = lambda x, y: box2(x-w/2, x+w/2, y-w/2, y+w/2); p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def slant(x, z0, z1, w, k=.45): d = (z1-z0)*k; return [(x, z0), (x+w, z0), (x+w+d, z1), (x+d, z1)]
def chev(x, z0, h, w, s=1):
    """Yön oku; s = -1 sola bakar."""
    q = [(0, 0), (w*.5, 0), (w, h/2), (w*.5, h), (0, h), (w*.5, h/2)]; return ccw([(x+s*u, z0+v) for u, v in q])
def arrow_down(x, z, h, w): return ccw([(x-w*.18, z+h), (x-w*.18, z+h*.45), (x-w/2, z+h*.45), (x, z), (x+w/2, z+h*.45), (x+w*.18, z+h*.45), (x+w*.18, z+h)])
def side_plate(p, n, a, d, u0, u1, t, z0, z1, note=""):
    """Dik prizmanın yan yüzüne levha: a = yüz normalinin açısı, d = eksenden uzaklık."""
    c, s = math.cos(a), math.sin(a); p.pz(n, ccw([(c*r-s*u, s*r+c*u) for r, u in ((d, u0), (d+t, u0), (d+t, u1), (d, u1))]), z0, z1, note=note)
def conex(p, n, r0, x0, r1, x1, y, z, k=10, note=""): p.loft(n, f"yz({x0:g})", ngon(r0, k, y, z), f"yz({x1:g})", ngon(r1, k, y, z), note=note)
def rail(p, x0, x1, y, z, h=1000, n=4, w=60, note="Korkuluk"):
    p.box("rail_top", x0, x1, y-w/2, y+w/2, z+h-w, z+h, note=note); p.box("rail_mid", x0, x1, y-w/2, y+w/2, z+h*.5-w/2, z+h*.5+w/2)
    for i in range(n): x = x0+(x1-x0-w)*i/(n-1); p.box("rail_post", x, x+w, y-w/2-4, y+w/2+4, z, z+h-w-2)

# ---------- işaret ve kemer
def adtower():
    c = Prop("adtower", "Dev reklam kulesi", HERO, "topple"); X = 2300
    f = c.part("foot", "beton temel", CONC); f.taper("foot", (-4000, 4000, -2400, 2400), 0, (-3700, 3700, -2100, 2100), 900, "Beton temel")
    for s in (-1, 1): f.box("pedestal", s*X-800, s*X+800, -800, 800, 905, 1600, note="Direk kaidesi" if s < 0 else "")
    Z = (1610, 8200, 14900, 22000)
    for i, n in enumerate(("mast_low", "mast_mid", "mast_top")):
        p = c.part(n, "çelik boru direkler", (STEEL, "#8492A3", STEEL)[i], steel=True); q = c.part(n+"_lace", "direk çaprazları", IRON, steel=True); a, b = Z[i], Z[i+1]-190
        for s in (-1, 1): p.cyl("column", 480, a, b, 8, s*X, 0, "Çelik boru direk" if s < 0 else "")
        zig(q, "py", "lace", -X+430, X-430, a+150, b-100, 3, 260, -90, 90, "Çapraz bağlar"); q.box("tie", -X+430, X-430, -110, 110, b-330, b-60, note="Yatay bağ")
    k = c.part("flanges", "bağlantı flanşları", DARK, steel=True)
    for z in Z[1:3]:
        for s in (-1, 1): k.cyl("flange", 640, z-185, z-5, 8, s*X, 0, "Flanş" if s < 0 and z == Z[1] else "")
    b = c.part("beams", "pano taşıyıcıları", DARK, steel=True)
    for q in (-1, 1):
        lo, hi = sorted((q*560, q*800))
        for z in (14400, 17700, 21000): b.box("beam", -7600, 7600, lo, hi, z, z+260, note="Pano taşıyıcısı" if q < 0 and z == 14400 else "")
    for s in (-1, 1): b.box("spreader", s*7300-150, s*7300+150, -555, 555, 17700, 17960)
    for i, (n, col) in enumerate((("panel_a", NAVY), ("panel_b", "#20397A"), ("panel_c", NAVY))):
        p = c.part(n, "iki yüzlü pano levhası", col); x = -7800+i*5210
        for q in (-1, 1): p.box("panel", x, x+5180, *sorted((q*805, q*960)), 13800, 21800, note="Pano levhası" if q < 0 else "")
    w = c.part("art_white", "panodaki beyaz bloklar", WHITE); o = c.part("art_orange", "panodaki turuncu şerit", ORANGE); y = c.part("art_yellow", "panodaki sarı şerit", YEL)
    for q in (-1, 1):
        d = sorted((q*950, q*1010)); m = lambda P: ccw([(-q*u, v) for u, v in P])   # arka yüzde de aynı yöne okunur
        for i in range(3): w.py("chevron", m(chev(-6900+i*2150, 15300, 5000, 2500)), *d, note="Dev hız okları" if q < 0 and i == 0 else "")
        o.py("slash", m(slant(200, 13950, 21650, 2300, .3)), *d, note="Turuncu çapraz şerit" if q < 0 else ""); y.py("slash", m(slant(2850, 13950, 21650, 420, .3)), *d, note="Sarı ince şerit" if q < 0 else "")
        for a, z in ((5650, 14100), (6600, 15050), (5650, 16000), (6600, 16950)): w.py("checker", m([(a, z), (a+940, z), (a+940, z+940), (a, z+940)]), *d, note="Damalı köşe" if q < 0 and z == 14100 else "")
    r = c.part("rim", "ışıklı çerçeve", SKYB)
    for q in (-1, 1): lo, hi = sorted((q*790, q*1020)); r.box("rim", -7950, 7950, lo, hi, 13520, 13790, note="Alt ışık bandı" if q < 0 else ""); r.box("rim", -7950, 7950, lo, hi, 21810, 22080)
    d = c.part("deck", "bakım yolu", IRON, steel=True)
    for q in (-1, 1): d.box("deck", -7700, 7700, *sorted((q*1030, q*2000)), 13380, 13480, note="Bakım yolu" if q < 0 else ""); rail(d, -7700, 7700, q*1950, 13485, 1000, 5, 70)
    for x in (-5200, 5200): d.box("deck_arm", x-90, x+90, -1980, 1980, 13200, 13375)
    l = c.part("lamps", "projektörler", LIT); e = c.part("lamp_arms", "projektör kolları", DARK, steel=True)
    for x in (-5400, 0, 5400):
        for q in (-1, 1): e.box("lamp_arm", x-50, x+50, *sorted((q*1850, q*2550)), 13250, 13360, note="Projektör kolu" if q < 0 and x < 0 else ""); l.taper("lamp", (x-420, x+420, *sorted((q*2350, q*2750))), 13365, (x-300, x+300, *sorted((q*2400, q*2650))), 13700, "Panoyu aydınlatan projektör" if q < 0 and x < 0 else "")
    t = c.part("ladder", "merdiven", STEEL, steel=True)
    for x in (X-260, X+200): t.box("ladder_rail", x, x+60, 620, 690, 1700, 13370, note="Merdiven" if x < X else "")
    for i in range(9): t.box("rung", X-195, X+195, 630, 680, 2300+i*1250, 2370+i*1250)
    v = c.part("head", "döner tabela gövdesi", DARK, steel=True); v.cyl("shaft", 420, 22300, 23000, 8, note="Döner mil"); tri = lambda R: [(R*math.cos(math.radians(a)), R*math.sin(math.radians(a))) for a in (30, 150, 270)]
    v.pz("cap_low", tri(3900), 23000, 23260, note="Alt tabla"); v.pz("prism", tri(3400), 23262, 29000, note="Üç yüzlü tabela"); v.pz("cap_top", tri(3900), 29002, 29260, note="Üst tabla")
    for i, (n, col, col2) in enumerate((("face_blue", BLUE, WHITE), ("face_orange", ORANGE, YEL), ("face_white", WHITE, BLUE))):
        a = math.radians(90+i*120); p = c.part(n, "tabela yüzü", col); side_plate(p, "face", a, 1702, -2650, 2650, 60, 23450, 28800, "Renkli yüz")
        p2 = c.part(n+"_mark", "yüz blokları", col2)
        for j, (u0, u1) in enumerate(((-2250, 700), (-1500, 1450), (-750, 2200))): side_plate(p2, "bar", a, 1755, u0, u1, 50, 24000+j*1500, 25000+j*1500, "Basamaklı bloklar" if j == 0 else "")
    c.move("sign", ["head"]+[n+m for n in ("face_blue", "face_orange", "face_white") for m in ("", "_mark")], "spin", (0, 0, 26000), (0, 0, 1), 28)
    s = c.part("slew", "sabit kaide", IRON); s.box("slew", -X-300, X+300, -520, 520, 22010, 22290, note="Döner tabelanın kaidesi")
    m = c.part("spire", "tepe direği", STEEL, steel=True); m.cone("spire", 190, 29262, 90, 33200, 6, note="Tepe direği")
    n = c.part("beacon", "ikaz ışığı", RED); n.cyl("beacon", 260, 33202, 33700, 6, note="İkaz ışığı"); c.move("beacon", ["beacon"], "pulse", (0, 0, 33450), (0, 0, 1), .25, 1)
    return c

def gantry():
    c = Prop("gantry", "Yön levhası kemeri", HERO, "break"); X, Y = 8800, 560   # iç açıklık 16 × 6,7 m
    f = c.part("feet", "beton ayaklar", CONC); a = c.part("feet_mark", "ikaz bandı", YEL)
    for s in (-1, 1): f.taper("foot", (s*X-750, s*X+750, -1300, 1300), 0, (s*X-650, s*X+650, -1150, 1150), 800, "Beton ayak" if s < 0 else ""); a.box("foot_mark", s*X-745, s*X+745, -1290, 1290, 260, 460, note="Sarı ikaz bandı" if s < 0 else "")
    for n, s in (("leg_left", 1), ("leg_right", -1)):
        p = c.part(n, "çelik dikmeler", STEEL, steel=True)
        for q in (-Y, Y): p.box("post", s*X-190, s*X+190, q-190, q+190, 805, 10700, note="Dikme" if q < 0 else "")
        for z in (2600, 4800, 6700): p.box("tie", s*X-110, s*X+110, -Y+195, Y-195, z, z+220, note="Dikme bağı" if z == 2600 else "")
    b = c.part("beam", "kafes kiriş boruları", STEEL, steel=True); k = c.part("beam_lace", "kiriş kafesi", IRON, steel=True)
    for q in (-Y, Y):
        for z in (7300, 9900): b.box("chord", -X+195, X-195, q-85, q+85, z, z+170, note="Kiriş borusu" if q < 0 and z == 7300 else "")
        zig(k, "py", "lace", -X+250, X-250, 7475, 9895, 14, 170, q-50, q+50, "Kiriş kafesi" if q < 0 else "", "u")
    zig(k, "pz", "floor_lace", -X+250, X-250, -Y+95, Y-95, 12, 150, 7340, 7410, "Yatay kafes", "u"); zig(k, "pz", "floor_lace", -X+250, X-250, -Y+95, Y-95, 12, 150, 9950, 10020, "", "u")
    B = (("board_a", -7500, -2750, BLUE), ("board_b", -2350, 2350, BLUE), ("board_c", 2750, 7500, NAVY)); r = c.part("board_rims", "levha çerçeveleri", WHITE); h = c.part("hangers", "levha askıları", DARK, steel=True)
    for i, (n, x0, x1, col) in enumerate(B):
        p = c.part(n, "yön levhası", col); p.box("board", x0, x1, -1010, -930, 6900, 10700, note="Yön levhası"); r.box("board_rim", x0-110, x1+110, -925, -870, 6790, 10810, note="Beyaz çerçeve" if i == 0 else "")
        for x in (x0+700, x1-700): h.box("hanger", x-70, x+70, -865, -Y-90, 6950, 10500, note="Levha askısı" if i == 0 and x < x1-700 else "")
    w = c.part("signs_white", "beyaz işaretler", WHITE); y = c.part("signs_yellow", "sarı işaretler", YEL); g = c.part("signs_green", "yeşil blok", GREEN); D = (-1050, -1000)
    for x in (-6200, -4050): w.py("lane_arrow", arrow_down(x, 7150, 1700, 1300), *D, note="Şerit oku" if x == -6200 else "")
    w.box("line_block", -7100, -4900, *D, 9750, 10200, note="Yazı yerine blok"); w.box("line_block", -4600, -3150, *D, 9750, 10200); w.box("line_block", -7100, -3900, *D, 9150, 9450)
    w.py("lane_arrow", arrow_down(0, 7150, 1700, 1300), *D); w.box("line_block", -900, 1950, *D, 9750, 10200); w.box("line_block", -900, 1100, *D, 9150, 9450); g.py("road_shield", ccw([(-1950, 9350), (-1550, 9050), (-1150, 9350), (-1150, 10250), (-1950, 10250)]), *D, note="Yol arması")
    y.box("exit_panel", 3000, 7250, *D, 9500, 10450, note="Çıkış bandı"); w.py("exit_arrow", ccw([(4300, 7150), (4900, 7150), (6050, 8300), (6450, 7900), (6450, 9150), (5200, 9150), (5600, 8750)]), *D, note="Sağa ayrılan çıkış oku")
    d = c.part("deck", "bakım yolu", IRON, steel=True); d.box("deck", -7900, 7900, -1900, -1060, 6680, 6760, note="Bakım yolu"); rail(d, -7900, 7900, -1870, 6765, 900, 6, 60)
    l = c.part("lamps", "levha ışıkları", LIT)
    for x in (-5100, 0, 5100): l.taper("lamp", (x-450, x+450, -1780, -1500), 6765, (x-350, x+350, -1720, -1560), 6950, "Levhayı aydınlatan ışık" if x < 0 else "")
    e = c.part("signal_boxes", "sarı ışık kutuları", INK)
    for i, x in enumerate((-5125, 0, 5125)): e.box("signal_box", x-900, x+900, -1000, -880, 10900, 11600, note="Flaş kutusu" if i == 0 else "")
    for i, x in enumerate((-5125, 0, 5125)):
        n = f"flash_{i}"; p = c.part(n, "sarı flaşlar", AMBER)
        for q in (-480, 480): p.py("flash", ngon(270, 8, x+q, 11250), -1080, -995, note="Sarı flaş" if q < 0 else "")
        c.move(n, [n], "pulse", (x, -1040, 11250), (0, 1, 0), .12, 1.3+i*.15)
    m = c.part("leg_marks", "dikme okları", ORANGE)
    for s in (-1, 1):
        for i in range(3): m.py("leg_mark", [(s*X-185, 1200+i*650), (s*X+185, 1450+i*650), (s*X+185, 1750+i*650), (s*X-185, 1500+i*650)], -Y-225, -Y-180, note="Turuncu ikaz şeritleri" if s < 0 and i == 0 else "")
    return c

# ---------- büyük
def toll():
    c = Prop("toll", "Gişe binası", BIG, "break")
    i_ = c.part("islands", "beton adalar", CONC); n_ = c.part("noses", "sarı ada burunları", YEL)
    for x in (-5200, 0, 5200): i_.box("island", x-900, x+900, -3300, 3600, 0, 260, note="Beton ada" if x < 0 else ""); n_.taper("nose", (x-800, x+800, -4300, -3310), 0, (x-500, x+500, -3900, -3310), 900, "Darbe burnu" if x < 0 else "")
    p = c.part("columns", "saçak kolonları", CONC2)
    for x in (-5200, 0, 5200): p.box("column", x-330, x+330, 1500, 2160, 265, 5500, note="Saçak kolonu" if x < 0 else "")
    b = c.part("booths", "gişe kabinleri", BLUE); g = c.part("booth_glass", "kabin camları", GLASS); t = c.part("booth_roofs", "kabin çatıları", DARK)
    for x in (-5200, 0, 5200):
        b.box("booth", x-650, x+650, -1700, 900, 265, 1300, note="Kabin gövdesi" if x < 0 else ""); g.box("booth_glass", x-610, x+610, -1660, 860, 1302, 2500, note="Çepeçevre cam" if x < 0 else ""); t.box("booth_roof", x-800, x+800, -1950, 1050, 2502, 2700, note="Kabin çatısı" if x < 0 else "")
    k = c.part("canopy", "ana saçak", "#D8DDE6"); k.box("canopy_left", -7600, -2540, -3600, 3600, 5505, 6400, note="Saçak bölümü"); k.box("canopy_mid", -2530, 2530, -3600, 3600, 5505, 6400); k.box("canopy_right", 2540, 7600, -3600, 3600, 5505, 6400)
    f = c.part("fascia", "mavi alın bandı", BLUE); f.box("fascia", -7650, 7650, -3720, -3605, 5750, 6480, note="Mavi alın bandı"); f.box("fascia_back", -7650, 7650, 3605, 3720, 5750, 6480)
    o = c.part("fascia_line", "turuncu çizgi", ORANGE); o.box("fascia_line", -7650, 7650, -3730, -3610, 5520, 5745, note="Turuncu alt çizgi")
    r = c.part("office", "üst kontrol katı", "#C3CAD5"); r.box("office", -4200, 4200, -2300, 2600, 6405, 9300, note="Kontrol katı"); w = c.part("office_glass", "kontrol katı camı", GLASS); w.box("office_glass", -3900, 3900, -2360, 2660, 7300, 8600, note="Şerit pencere"); q = c.part("office_roof", "üst çatı", DARK); q.box("office_roof", -4500, 4500, -2700, 2900, 9302, 9600, note="Üst çatı"); q.box("cooler", -3300, -1500, -900, 900, 9605, 10500, note="Klima santrali")
    v = c.part("office_lit", "ışıklı bölmeler", LIT); v.box("lit", -900, 1500, -2390, 2690, 7330, 8570, note="Işığı yanan bölme")
    z = c.part("lane_open", "açık şerit işaretleri", GREEN); u = c.part("lane_closed", "kapalı şerit işaretleri", RED); e = c.part("signal_boxes", "sinyal kutuları", INK)
    for x in (-2600, 2600): e.box("signal_box", x-650, x+650, -3850, -3735, 5450, 6650, note="Şerit sinyali" if x < 0 else "")
    z.py("open_arrow", arrow_down(-2600, 5650, 800, 800), -3900, -3845, note="Yeşil aşağı ok")
    u.py("closed_cross", ccw([(2300, 5700), (2450, 5700), (2900, 6400), (2750, 6400)]), -3900, -3845, note="Kırmızı çarpı"); u.py("closed_cross", ccw([(2750, 5700), (2900, 5700), (2450, 6400), (2300, 6400)]), -3890, -3846)
    c.move("lane_open", ["lane_open"], "pulse", (-2600, -3870, 6050), (0, 1, 0), .1, 1.2)
    a = c.part("gate_posts", "bariyer dolapları", ORANGE)
    for i, x in enumerate((-4000, 1200)):
        a.box("gate_post", x-220, x+220, -2600, -2160, 0, 1150, note="Bariyer dolabı" if i == 0 else "")
        m = c.part(f"arm_{i}", "bariyer kolu", WHITE); m.box("arm", x+230, x+2900, -2430, -2330, 900, 1040, note="Bariyer kolu"); s = c.part(f"arm_red_{i}", "kol şeritleri", RED)
        for j in range(3): s.box("arm_band", x+650+j*800, x+1050+j*800, -2440, -2320, 890, 1050, note="Kırmızı şerit" if j == 0 else "")
        c.move(f"gate_{i}", [f"arm_{i}", f"arm_red_{i}"], "hinge", (x+200, -2380, 970), (0, 1, 0), -80, 1, "hit")
    return c

def station():
    c = Prop("station", "Akaryakıt istasyonu", BIG, "burst")
    b = c.part("apron", "beton platform", CONC); b.box("apron", -8600, 8600, -4900, 5400, 0, 160, note="Beton platform")
    p = c.part("columns", "saçak kolonları", WHITE)
    for x in (-3900, 1500): p.box("column", x-280, x+280, -1700, -1140, 165, 4800, note="Saçak kolonu" if x < 0 else "")
    k = c.part("canopy", "saçak", "#DDE2EA"); k.box("canopy_left", -6900, -1210, -4400, 1300, 4805, 5700, note="Saçağın iki yarısı"); k.box("canopy_right", -1190, 4500, -4400, 1300, 4805, 5700)
    f = c.part("fascia", "mavi alın", BLUE); f.box("fascia", -6960, 4560, -4500, -4405, 5000, 5800, note="Mavi alın"); f.box("fascia_end", -7000, -6905, -4500, 1300, 5000, 5800); f.box("fascia_end", 4505, 4600, -4500, 1300, 5000, 5800)
    o = c.part("fascia_line", "turuncu şerit", ORANGE); o.box("fascia_line", -7010, 4610, -4530, -4400, 4760, 4990, note="Turuncu ışık şeridi"); o.py("fascia_slash", slant(-6500, 5005, 5795, 900), -4530, -4495); o.py("fascia_slash", slant(-5200, 5005, 5795, 300), -4530, -4495)
    l = c.part("canopy_lights", "saçak altı ışıklar", LIT)
    for x in (-5400, -2300, 0, 3000): l.box("canopy_light", x-450, x+450, -3300, -2700, 4740, 4802, note="Saçak ışığı" if x == -5400 else "")
    i_ = c.part("islands", "pompa adaları", CONC2); u = c.part("pumps", "pompalar", ORANGE); d = c.part("pump_screens", "pompa ekranları", INK); w = c.part("pump_caps", "pompa başlıkları", WHITE)
    for x in (-3900, 1500):
        i_.box("pump_island", x-700, x+700, -3700, 700, 165, 330, note="Pompa adası" if x < 0 else "")
        for y in (-3100, -500): u.box("pump", x-480, x+480, y, y+650, 335, 1750, note="Akaryakıt pompası" if x < 0 and y < -1000 else ""); d.box("pump_screen", x-350, x+350, y-30, y+680, 1000, 1500, note="Ekran" if x < 0 and y < -1000 else ""); w.box("pump_cap", x-520, x+520, y-40, y+690, 1755, 2050, note="Pompa başlığı" if x < 0 and y < -1000 else "")
    s = c.part("shop", "market binası", "#C3CAD5"); s.box("shop", -6900, 2600, 2100, 5100, 165, 3600, note="Market"); g = c.part("shop_glass", "vitrin", GLASS); g.box("shop_glass", -6400, 600, 2030, 2400, 500, 2700, note="Vitrin"); h = c.part("shop_lit", "ışıklı kapı", LIT); h.box("shop_door", -3200, -1700, 2000, 2400, 170, 2700, note="Işıklı giriş"); r = c.part("shop_roof", "market saçağı", NAVY); r.box("shop_roof", -7200, 2900, 1700, 5350, 3605, 4100, note="Market saçağı")
    t = c.part("tank", "dikey yakıt tankı", WHITE); t.cyl("tank", 1350, 420, 4300, 10, 5900, 3300, "Yakıt tankı"); k2 = c.part("tank_core", "sıcak iç", AMBER); k2.cyl("tank_core", 850, 700, 4000, 8, 5900, 3300, "Patlayınca görünen sıcak iç"); t.cone("dome", 1350, 4302, 500, 4900, 10, 5900, 3300, "Tank kubbesi"); q = c.part("tank_band", "tank bandı", RED); q.cyl("tank_band", 1390, 2400, 3100, 10, 5900, 3300, "Kırmızı uyarı bandı"); m = c.part("tank_base", "tank kaidesi ve boru", IRON); m.box("tank_base", 4500, 7300, 1900, 4700, 165, 415, note="Tank kaidesi"); m.box("pipe", 2620, 4900, 3200, 3380, 700, 880, note="Yakıt borusu"); m.cyl("vent", 160, 4902, 5700, 6, 5900, 3300, "Havalandırma")
    y = c.part("pylon", "totem gövdesi", NAVY); y.box("pylon", 6300, 8100, -4500, -4000, 165, 8200, note="Fiyat totemi"); z = c.part("pylon_bars", "totem blokları", WHITE)
    for j in range(3): z.box("pylon_bar", 6550, 7850, -4540, -3960, 2600+j*1250, 3300+j*1250, note="Yazı yerine blok" if j == 0 else "")
    e = c.part("pylon_mark", "totem işareti", ORANGE); e.box("pylon_mark", 6300, 8100, -4545, -3955, 6500, 6900, note="Turuncu çizgi")
    a = c.part("spinner", "döner tabela", YEL); a.pz("spinner", ngon(1100, 4, 7200, -4250), 8500, 10200, note="Köşeli döner tabela"); a2 = c.part("spinner_band", "döner tabela bandı", BLUE); a2.pz("spinner_band", ngon(1150, 4, 7200, -4250), 9100, 9600, note="Mavi bant"); a3 = c.part("spinner_pin", "döner mil", IRON); a3.cyl("pin", 200, 8205, 8498, 6, 7200, -4250, "Döner mil")
    c.move("spinner", ["spinner", "spinner_band"], "spin", (7200, -4250, 9350), (0, 0, 1), 60)
    return c

def towers():
    c = Prop("towers", "Gökdelen çifti", BIG, "break")
    b = c.part("podium", "ortak taban", CONC2); b.box("podium", -8200, 8200, -4600, 4600, 0, 4300, note="Ortak taban"); g = c.part("lobby", "ışıklı lobi", LIT); g.box("lobby", -6400, 6400, -4650, 4650, 900, 3300, note="Işıklı lobi camı")
    for n, x0, x1, y, zs, cs in (("west", -7300, -1100, 3600, (4305, 16000, 27700, 39000), ("#2C4F86", "#274778", "#2C4F86")), ("east", 1700, 7500, 3200, (4305, 17500, 30500), ("#3B4B63", "#344359"))):
        for i in range(len(zs)-1): c.part(f"{n}_{i}", "cam gövde", cs[i]).box("block", x0, x1, -y, y, zs[i]+(350 if i else 0), zs[i+1], note="Kule bölümü")
    s = c.part("slabs", "beton kat bantları", WHITE)
    for z in (16000, 27700): s.box("slab", -7480, -920, -3780, 3780, z, z+345, note="Kat bandı" if z == 16000 else "")
    s.box("slab", 1520, 7680, -3380, 3380, 17500, 17845); s.box("crown_west", -7480, -920, -3780, 3780, 39005, 39900, note="Batı kulesi tacı"); s.box("crown_east", 1520, 7680, -3380, 3380, 30505, 31300, note="Doğu kulesi tacı")
    f = c.part("fins", "düşey çelik kanatlar", "#7F8FA6")
    for x in (-7285, -2900, -1415): f.box("fin", x, x+300, -3760, 3760, 4310, 15995, note="Düşey kanat" if x == -7285 else ""); f.box("fin", x, x+300, -3760, 3760, 16350, 27695); f.box("fin", x, x+300, -3760, 3760, 28050, 39000)
    l = c.part("lit", "ışıklı katlar", LIT)
    for x0, x1, z in ((-2590, -1420, 9000), (-6990, -5100, 13000), (-6990, -5100, 21500), (-2590, -1420, 24500), (-6990, -5100, 32500), (-2590, -1420, 35500)): l.box("lit", x0, x1, -3660, 3660, z, z+1100, note="Işıklı ofis" if z == 9000 else "")
    for z in (7200, 11800, 21000, 26800): l.box("lit_east", 1640, 7560, -3260, 3260, z, z+700, note="Işıklı kat şeridi" if z == 7200 else "")
    u = c.part("floors", "kat çizgileri", "#5E7FB0")
    for z in (6300, 8300, 10700, 12600, 18400, 20400, 23200, 26000, 30200, 31900, 34600, 37200): u.box("floor_line", -7330, -1070, -3630, 3630, z, z+170, note="Kat çizgisi" if z == 6300 else "")
    e2 = c.part("side_lit", "yan cephe ışıkları", LIT)
    for y0, y1, z in ((-2600, -900, 6650), (400, 2300, 14300), (-2600, 200, 18800), (900, 2600, 26300), (-1500, 1200, 32300)): e2.box("side_lit", -7345, -1055, y0, y1, z, z+1250, note="Yan cephede ışıklı ofis" if z == 6650 else "")
    k = c.part("bridge", "gökyüzü köprüsü", "#55657D"); k.box("bridge", -1095, 1695, -1500, 1500, 21500, 24200, note="İki kuleyi bağlayan köprü"); h = c.part("bridge_lit", "köprü camı", SKYB); h.box("bridge_glass", -915, 1510, -1560, 1560, 22300, 23600, note="Işıklı köprü camı")
    r = c.part("lift_rail", "asansör rayı", INK); r.box("lift_rail", -4900, -3100, -3700, -3605, 4310, 39000, note="Dış asansör yuvası")
    e = c.part("lift", "cam asansör", YEL); e.box("lift", -4700, -3300, -4250, -3710, 20000, 22600, note="Dış asansör kabini"); c.move("lift", ["lift"], "slide", (-4000, -3980, 21300), (0, 0, 1), 14000, .05)
    d = c.part("screen", "dev ekran", BLUE); d.box("screen", 2300, 6900, -3420, -3205, 12600, 17200, note="Doğu kulesindeki ekran"); o = c.part("screen_mark", "ekran okları", ORANGE)
    for i in range(3): o.py("screen_mark", chev(2700+i*1250, 13500, 2800, 1500), -3480, -3415, note="Ekrandaki oklar" if i == 0 else "")
    m = c.part("roof", "çatı donanımı", DARK); m.box("cooler", -6600, -4300, -2000, 1800, 39905, 41600, note="Soğutma santrali"); m.cone("mast", 260, 39905, 90, 47000, 6, -2300, 0, "Anten"); m.box("cooler_east", 2500, 5600, -1800, 1600, 31305, 32800)
    a = c.part("beacon", "ikaz ışığı", RED); a.cyl("beacon", 330, 47002, 47700, 6, -2300, 0, "Tepe ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (-2300, 0, 47350), (0, 0, 1), .25, 1)
    return c

# ---------- orta
def pier():
    c = Prop("pier", "Viyadük ayağı", MEDIUM)
    f = c.part("foot", "temel", CONC2); f.taper("foot", (-2500, 2500, -2300, 2300), 0, (-2300, 2300, -2100, 2100), 700, "Temel")
    s = c.part("shaft", "beton ayak", CONC); s.taper("shaft", (-1500, 1500, -1100, 1100), 705, (-1150, 1150, -1100, 1100), 8200, "Yukarı doğru incelen ayak"); s.px("cap", ccw([(-1100, 8205), (1100, 8205), (3700, 9300), (3700, 9900), (-3700, 9900), (-3700, 9300)]), -1200, 1200, note="Çekiç başlık")
    b = c.part("bearings", "mesnetler", DARK)
    for y in (-2700, 0, 2700): b.box("bearing", -500, 500, y-350, y+350, 9905, 10100, note="Köprü mesnedi" if y < 0 else "")
    g = c.part("girders", "çelik kirişler", "#3E5C93", steel=True)
    for y in (-2700, 0, 2700): g.box("girder", -6000, 6000, y-160, y+160, 10105, 11500, note="Çelik kiriş" if y < 0 else ""); g.box("flange", -6000, 6000, y-420, y+420, 10103, 10240)
    g.box("diaphragm", -5700, -5500, -2535, -165, 10400, 11300, note="Kiriş bağı"); g.box("diaphragm", 5500, 5700, -2535, -165, 10400, 11300)
    d = c.part("deck", "tabliye", CONC); d.box("deck", -6000, 6000, -4400, 4400, 11505, 11950, note="Yol tabliyesi"); d.box("parapet", -6000, 6000, -4400, -4050, 11952, 12700, note="Beton parapet"); d.box("parapet", -6000, 6000, 4050, 4400, 11952, 12700)
    r = c.part("rails", "çelik korkuluk", STEEL, steel=True)
    for y in (-4225, 4225):
        r.box("rail", -6000, 6000, y-60, y+60, 13250, 13370, note="Korkuluk" if y < 0 else "")
        for x in (-5000, -1700, 1600, 4900): r.box("rail_post", x, x+110, y-50, y+50, 12705, 13248)
    p = c.part("drain", "yağmur borusu", IRON, steel=True); p.box("drain", 1215, 1415, -150, 50, 720, 10100, note="Yağmur suyu borusu"); p.box("drain_clamp", 1100, 1430, -190, 90, 3000, 3120, note="Boru kelepçesi"); p.box("drain_clamp", 1100, 1430, -190, 90, 6000, 6120)
    y = c.part("bands", "ikaz bantları", YEL); y.taper("band", (-1530, 1530, -1150, 1150), 900, (-1500, 1500, -1150, 1150), 1400, "Sarı ikaz bandı"); y.taper("band", (-1490, 1490, -1150, 1150), 1900, (-1465, 1465, -1150, 1150), 2400)
    m = c.part("mark", "ayak numarası bloğu", BLUE); m.box("mark", -700, 700, -1150, -1090, 4200, 5600, note="Mavi ayak levhası"); w = c.part("mark_bar", "levha bloğu", WHITE); w.py("mark_bar", chev(-420, 4450, 900, 840), -1180, -1140, note="Yön oku")
    l = c.part("edge_light", "kenar ışığı", ORANGE); l.box("edge_light", -6000, 6000, -4450, -4402, 12050, 12200, note="Turuncu kenar ışığı")
    return c

def soundwall():
    c = Prop("soundwall", "Ses duvarı", MEDIUM, "break")
    f = c.part("footing", "beton hatıl", CONC2); f.box("footing", -6100, 6100, -450, 450, 0, 500, note="Beton hatıl")
    p = c.part("posts", "çelik dikmeler", DARK, steel=True)
    for x in (-6000, -2000, 2000, 6000): p.px("post", ccw([(-130, 505), (190, 505), (190, 4200), (-700, 5400), (-930, 5230), (-130, 4080)]), x-100, x+100, note="Tepesi yola eğilen dikme" if x == -6000 else "")
    for i in range(3):
        a, b = -5890+i*4000, -2110+i*4000
        q = c.part(f"panel_{i}", "ses yutucu panel", ("#6D7B8F", "#627085", "#6D7B8F")[i]); q.box("panel_low", a, b, -70, 130, 505, 1490, note="Alt panel"); q.box("panel_mid", a, b, -70, 130, 1500, 2490)
        g = c.part(f"glass_{i}", "saydam üst panel", ("#3F78B8", "#4A86C6", "#3F78B8")[i]); g.box("glass", a, b, -20, 80, 2500, 4080, note="Saydam panel"); g.px("glass_top", ccw([(-20, 4090), (80, 4120), (-780, 5270), (-860, 5215)]), a, b, note="Yola eğilen üst kanat")
    r = c.part("ribs", "panel nervürleri", STEEL, steel=True)
    for z in (1130, 2110): r.box("rib", -5890, 5890, -130, -72, z, z+130, note="Yatay nervür" if z == 1130 else "")
    o = c.part("stripe", "yön şeridi", ORANGE); w = c.part("stripe_white", "beyaz şerit", WHITE)
    for i in range(3): x = -4900+i*4000; o.py("slash", slant(x, 620, 2400, 700), -165, -60, note="Turuncu çapraz blok" if i == 0 else ""); w.py("slash", slant(x+950, 620, 2400, 220), -165, -60, note="Beyaz çapraz çizgi" if i == 0 else "")
    k = c.part("cap", "üst profil", STEEL, steel=True); k.px("cap", ccw([(-880, 5190), (-760, 5275), (-800, 5340), (-930, 5250)]), -6000, 6000, note="Üst profil")
    return c

def lamp():
    c = Prop("lamp", "Çift kollu lamba", MEDIUM, "topple")
    f = c.part("foot", "beton kaide", CONC); f.taper("foot", (-650, 650, -650, 650), 0, (-500, 500, -500, 500), 800, "Beton kaide"); y = c.part("foot_band", "ikaz bandı", YEL); y.box("foot_band", -620, 620, -620, 620, 250, 430, note="Sarı ikaz bandı")
    p = c.part("pole", "çelik direk", STEEL, steel=True); p.cone("pole_low", 210, 805, 170, 6000, 8, note="Alt direk"); q = c.part("pole_top", "üst direk", "#8492A3", steel=True); q.cone("pole_high", 165, 6130, 110, 12300, 8, note="Üst direk"); k = c.part("joint_ring", "direk bileziği", DARK); k.cyl("ring", 260, 5980, 6130, 8, note="Direk bileziği"); k.box("hatch", -130, 130, -235, -170, 1300, 1950, note="Bakım kapağı")
    a = c.part("arms", "iki kol", STEEL, steel=True)
    for s in (-1, 1): a.py("arm", ccw([(s*80, 11300), (s*80, 11520), (s*1500, 12350), (s*3300, 12500), (s*3300, 12350), (s*1550, 12180)]), -70, 70, note="Yola uzanan kol" if s < 0 else "")
    a.cyl("crown", 170, 12302, 12600, 6, note="Direk tepesi")
    h = c.part("heads", "lamba başlıkları", DARK); l = c.part("lights", "LED yüzeyler", LIT)
    for s in (-1, 1): h.taper("head", (*sorted((s*2700, s*4500)), -330, 330), 12380, (*sorted((s*2800, s*4300)), -200, 200), 12640, "Lamba başlığı" if s < 0 else ""); l.box("light", *sorted((s*2850, s*4400)), -260, 260, 12300, 12378, note="Işık yüzeyi" if s < 0 else "")
    b = c.part("banner", "yarış flaması", BLUE); b.box("banner", 230, 1330, -25, 25, 7200, 10200, note="Direk flaması"); w = c.part("banner_mark", "flama okları", WHITE)
    for z in (7550, 8450, 9350): w.py("banner_mark", chev(480, z, 640, 620), -45, 45, note="Flamadaki ok" if z == 7550 else "")
    t = c.part("banner_arms", "flama çubukları", IRON, steel=True)
    for z in (7110, 10210): t.box("banner_arm", 120, 1380, -35, 35, z, z+80, note="Flama çubuğu" if z < 8000 else "")
    c.move("banner", ["banner", "banner_mark"], "swing", (180, 0, 8700), (0, 0, 1), 9, .6); return c

def gastank():
    c = Prop("gastank", "Gaz tankı", MEDIUM, "burst"); Z = 2100
    b = c.part("pad", "beton zemin", CONC2); b.box("pad", -4300, 4300, -2000, 2000, 0, 250, note="Beton zemin")
    s = c.part("saddles", "beton semerler", CONC)
    for x in (-2100, 2100): s.py("saddle", ccw([(x-400, 255), (x+400, 255), (x+280, 1350), (x-280, 1350)]), -1150, 1150, note="Tank semeri" if x < 0 else "")
    t = c.part("tank", "LPG tankı", WHITE); t.px("shell_mid", ngon(1250, 12, 0, Z), -2000, 2000, note="Tank gövdesi")
    e = c.part("tank_ends", "tank bombeleri", "#DCE1E9")
    for q in (-1, 1):
        for i, (r0, x0, r1, x1) in enumerate(((1250, 2005, 1250, 3000), (1250, 3002, 700, 3650))): a, d = ((x0, r0), (x1, r1)) if q > 0 else ((-x1, r1), (-x0, r0)); conex(e, "end", a[1], a[0], d[1], d[0], 0, Z, 12, "Bombeli uç" if q < 0 and i == 0 else "")
    o = c.part("band", "uyarı bantları", ORANGE)
    for x in (-1500, 1100): o.px("band", ngon(1285, 12, 0, Z), x, x+400, note="Turuncu bant" if x < 0 else "")
    k = c.part("core", "sıcak iç", AMBER); k.px("core", ngon(800, 8, 0, Z), -1900, 1900, note="Patlayınca görünen sıcak iç")
    v = c.part("valves", "vana ve borular", RED); v.cyl("dome", 330, 3280, 3700, 8, 0, 0, "Vana kapağı"); v.box("valve", 2380, 2820, -200, 200, 3330, 3620, note="Emniyet vanası")
    i_ = c.part("piping", "boru hattı", STEEL, steel=True); i_.box("pipe", 1500, 1640, -1750, -1610, 255, 2300, note="Dolum borusu"); i_.box("pipe", 1500, 1640, -1605, -1180, 2160, 2300); i_.box("pipe", 1645, 3700, -1750, -1610, 700, 840); i_.cyl("relief", 90, 3622, 4600, 6, 2600, 0, "Tahliye borusu")
    d = c.part("ladder", "merdiven ve platform", IRON, steel=True); d.box("platform", -900, 900, -1750, -1000, 3150, 3230, note="Bakım platformu"); 
    for x in (-840, 780): d.box("ladder_rail", x, x+60, -1740, -1680, 255, 4150, note="Merdiven dikmesi" if x < 0 else "")
    for z in (900, 1500, 2100, 2700): d.box("rung", -778, 778, -1735, -1685, z, z+60)
    d.box("hand_rail", -778, 778, -1740, -1680, 4090, 4150)
    g = c.part("gauge", "gösterge", WHITE); g.py("gauge", ngon(330, 10, -2700, 2100), -1420, -1290, note="Basınç göstergesi"); n = c.part("needle", "ibre", RED); n.box("needle", -2735, -2665, -1450, -1424, 2060, 2370, note="Gösterge ibresi"); c.move("needle", ["needle"], "swing", (-2700, -1437, 2100), (0, 1, 0), 55, .7)
    r = c.part("guards", "koruma direkleri", YEL)
    for x in (-3900, 0, 3900): r.cyl("bollard", 130, 255, 1250, 6, x, -1870, "Koruma direği" if x == -3900 else "")
    return c

def cabin():
    c = Prop("cabin", "Kontrol kabini", MEDIUM, "break")
    f = c.part("frame_legs", "çelik ayaklar", IRON, steel=True)
    for x in (-2700, 2700):
        for y in (-1150, 1150): f.box("leg", x-130, x+130, y-130, y+130, 0, 2500, note="Çelik ayak" if x < 0 and y < 0 else "")
        f.px("brace", ccw([(-1015, 300), (-1015, 520), (1015, 2300), (1015, 2080)]), x-45, x+45, note="Çapraz" if x < 0 else "")
    f.box("floor_frame", -3300, 3300, -1700, 1700, 2505, 2750, note="Taban çerçevesi")
    b = c.part("cabin_low", "kabin alt duvarı", WHITE); b.box("wall", -3000, 3000, -1400, 1400, 2755, 3800, note="Alt duvar"); g = c.part("cabin_glass", "çepeçevre cam", GLASS); g.box("glass", -2940, 2940, -1340, 1340, 3805, 5000, note="Çepeçevre cam")
    m = c.part("mullions", "cam direkleri", WHITE)
    for x in (-3000, -1050, 850, 2800): m.box("mullion", x, x+200, -1400, 1400, 3802, 5002, note="Cam direği" if x == -3000 else "")
    r = c.part("cabin_roof", "kabin çatısı", BLUE); r.box("roof", -3350, 3350, -1900, 1700, 5005, 5350, note="Saçaklı çatı"); o = c.part("stripe", "turuncu şerit", ORANGE); o.box("stripe", -3020, 3020, -1425, 1425, 2950, 3180, note="Turuncu şerit"); o.box("roof_line", -3360, 3360, -1930, -1902, 5100, 5240)
    l = c.part("screen_glow", "içerideki ekranlar", LIT); l.box("screen", -800, 700, -1360, -1200, 3900, 4600, note="Işıklı ekranlar")
    s = c.part("stairs", "merdiven ve sahanlık", STEEL, steel=True); s.box("landing", 3305, 4500, -1500, 0, 2600, 2700, note="Sahanlık"); s.py("stair", ccw([(4505, 2700), (4505, 2380), (6500, 0), (6780, 0)]), -1450, -550, note="Merdiven kolu"); s.box("landing_leg", 4300, 4440, -1450, -1310, 0, 2598); 
    s.box("rail_top", 3305, 4500, -1500, -1440, 3650, 3710); s.box("rail_post", 3305, 3365, -1500, -1440, 2705, 3645); s.box("rail_post", 4440, 4500, -1500, -1440, 2705, 3645); s.py("rail_slope", ccw([(4505, 3710), (4505, 3640), (6640, 1000), (6700, 1000)]), -1500, -1440); s.box("rail_post", 6620, 6690, -1500, -1440, 0, 998)
    a = c.part("cooler", "klima ve direk", DARK); a.box("cooler", -2600, -1200, -700, 700, 5355, 6050, note="Klima"); a.cyl("mast", 90, 5355, 8300, 6, 1900, 500, "Anten direği")
    d = c.part("radar_dish", "anten çubuğu", STEEL); d.box("antenna_bar", 900, 2900, 400, 600, 8310, 8560, note="Dönen haberleşme anteni"); d2 = c.part("dish_ends", "anten uçları", RED); d2.box("antenna_end", 740, 895, 390, 610, 8300, 8570); d2.box("antenna_end", 2905, 3060, 390, 610, 8300, 8570)
    c.move("antenna", ["radar_dish", "dish_ends"], "spin", (1900, 500, 8435), (0, 0, 1), 120)
    return c

# ---------- küçük
def barrels():
    c = Prop("barrels", "Darbe varilleri", SMALL, "break"); S = ((0, -1500), (-560, -480), (560, -480), (-560, 640), (560, 640))
    for i, (x, y) in enumerate(S): c.part(f"barrel_{i}", "kum dolu varil", YEL if i % 2 == 0 else "#F2B90F").cone("barrel", 430, 0, 500, 1080, 8, x, y, "Kum dolu darbe varili")
    k = c.part("lids", "kapaklar", INK)
    for i, (x, y) in enumerate(S): k.cyl("lid", 520, 1082, 1160, 8, x, y, "Siyah kapak" if i == 0 else "")
    p = c.part("chevron_board", "ok levhası", INK); p.box("board", -520, 520, 1250, 1310, 400, 2100, note="Arkadaki ok levhası"); p.box("board_leg", -60, 60, 1312, 1400, 0, 1900); w = c.part("chevron_mark", "ikaz okları", ORANGE)
    for z in (560, 1260): w.py("mark", ccw([(-420, z), (-420, z+260), (0, z+660), (420, z+260), (420, z), (0, z+400)]), 1215, 1255, note="Yukarı ikaz oku" if z == 560 else "")
    return c

def arrowboard():
    c = Prop("arrowboard", "Oklu pano", SMALL, "break")
    f = c.part("chassis", "römork şasisi", IRON, steel=True); f.box("chassis", -1300, 1300, -350, 350, 420, 560, note="Römork şasisi"); f.box("drawbar", -80, 80, 352, 1500, 430, 550, note="Çeki oku"); f.box("mast", -110, 110, 60, 260, 562, 1450, note="Pano direği")
    for x in (-1150, 1070): f.box("jack", x, x+80, -300, -220, 0, 418, note="Destek ayağı" if x < 0 else "")
    t = c.part("tyres", "tekerler", INK)
    for x in (-1560, 1330): t.px("tyre", ngon(330, 10, 60, 330), x, x+230, note="Teker" if x < 0 else "")
    b = c.part("board", "siyah pano", INK); b.box("board", -1500, 1500, -160, 40, 1452, 3200, note="Işıklı pano"); r = c.part("board_rim", "pano kenarı", ORANGE); r.box("rim_low", -1560, 1560, -190, 50, 1330, 1448, note="Turuncu kenar"); r.box("rim_top", -1560, 1560, -190, 50, 3204, 3320)
    for i in range(2): n = f"arrow_{i}"; p = c.part(n, "ışıklı ok", AMBER); p.py("arrow", chev(-1200+i*1150, 1650, 1350, 1250), -210, -155, note="Işıklı yön oku"); c.move(n, [n], "pulse", (-600+i*1150, -180, 2325), (0, 1, 0), .1, 1.6+i*.2)
    s = c.part("solar", "güneş paneli", "#2D4C8F"); s.px("solar", ccw([(-300, 3420), (300, 3640), (300, 3700), (-300, 3480)]), -900, 900, note="Güneş paneli"); f.box("solar_leg", -60, 60, -60, 40, 3322, 3520)
    return c

def divider():
    c = Prop("divider", "Beton ayırıcı", SMALL, "break")
    prof = [(-330, 0), (330, 0), (330, 180), (170, 420), (110, 1000), (-110, 1000), (-170, 420), (-330, 180)]
    for i, (a, b) in enumerate(((-3000, -1010), (-990, 990), (1010, 3000))): c.part(f"block_{i}", "beton blok", CONC if i != 1 else "#9CA3AE").px("block", prof, a, b, note="Beton ayırıcı bloğu")
    k = c.part("screen_rail", "perde rayı", IRON, steel=True); k.box("screen_rail", -2950, 2950, -60, 60, 1005, 1075, note="Perde rayı")
    g = c.part("glare_fins", "far kesici kanatlar", "#2E7D62")
    for i in range(7): x = -2700+i*900; g.pz("fin", ccw([(x-150, -190), (x-110, -210), (x+150, 190), (x+110, 210)]), 1080, 1900, note="Karşı şeridin farını kesen kanat" if i == 0 else "")
    r = c.part("reflectors", "reflektörler", ORANGE)
    for x in (-2000, 0, 2000): r.box("reflector", x-130, x+130, -205, -120, 600, 760, note="Reflektör" if x < 0 else "")
    w = c.part("block_marks", "beyaz çizgiler", WHITE)
    for x in (-2900, -890, 1110): w.box("base_line", x, x+1780, -350, 350, 40, 130, note="Alt çizgi" if x < -1000 else "")
    return c

def phone():
    c = Prop("phone", "Acil telefon", SMALL, "topple")
    f = c.part("foot", "beton kaide", CONC); f.box("foot", -500, 500, -450, 450, 0, 200, note="Beton kaide")
    b = c.part("pillar", "turuncu gövde", ORANGE); b.box("pillar", -340, 340, -240, 260, 205, 2200, note="Acil telefon dolabı"); w = c.part("panel", "beyaz bant", WHITE); w.box("band", -355, 355, -255, 275, 1850, 2080, note="Beyaz bant"); w.py("bolt_mark", slant(-220, 420, 780, 130), -262, -236); w.py("bolt_mark", slant(-20, 420, 780, 130), -262, -236)
    d = c.part("panel_dark", "ahize yuvası", INK); d.box("panel_dark", -230, 230, -275, -200, 1000, 1700, note="Ahize yuvası"); h = c.part("handset", "ahize ve düğme", YEL); h.box("handset", -170, -70, -340, -277, 1090, 1610, note="Ahize"); h.py("button", ngon(80, 8, 90, 1230), -310, -272, note="Çağrı düğmesi")
    r = c.part("hood", "yağmur saçağı", BLUE); r.box("hood", -480, 480, -520, 340, 2205, 2330, note="Saçak"); p = c.part("pole", "direk", STEEL, steel=True); p.box("pole", -60, 60, 60, 180, 2335, 3900, note="Direk"); s = c.part("solar", "güneş paneli", "#2D4C8F"); s.px("solar", ccw([(-330, 3560), (290, 3900), (260, 3960), (-360, 3620)]), -480, 480, note="Güneş paneli")
    q = c.part("sign", "telefon levhası", BLUE); q.box("sign", 90, 900, 90, 150, 2500, 3300, note="Mavi levha"); w.py("sign_mark", ccw([(300, 2640), (720, 2640), (720, 2850), (500, 2850), (500, 2950), (720, 2950), (720, 3160), (300, 3160)]), 60, 92, note="Geometrik işaret")
    l = c.part("beacon", "mavi flaş", SKYB); l.cone("beacon", 130, 3965, 80, 4230, 8, 0, 120, "Mavi flaş"); c.move("beacon", ["beacon"], "pulse", (0, 120, 4090), (0, 0, 1), .3, 1.4); return c

def radar():
    c = Prop("radar", "Radar direği", SMALL, "topple")
    f = c.part("foot", "beton kaide", CONC); f.box("foot", -550, 550, -550, 550, 0, 350, note="Beton kaide"); p = c.part("pole", "direk", STEEL, steel=True); p.cone("pole", 170, 355, 120, 5400, 8, note="Çelik direk"); p.px("arm", ccw([(-1900, 5220), (-1900, 5350), (110, 5250), (110, 5020)]), -70, 70, note="Yola uzanan kol")
    y = c.part("bands", "sarı bantlar", YEL)
    for z in (700, 1300): y.cyl("band", 190, z, z+300, 8, note="Sarı bant" if z == 700 else "")
    b = c.part("speed_case", "hız ölçer kutusu", "#D8DDE6"); b.box("case", -420, 420, -2300, -1350, 4350, 5000, note="Hız ölçer kutusu"); b.box("case_hanger", -90, 90, -1850, -1750, 5005, 5225); b.box("cabinet", -330, 330, -470, -175, 1900, 2900, note="Elektrik dolabı")
    k = c.part("case_face", "kutu önü", INK); k.box("case_face", -370, 370, -2345, -2295, 4400, 4950, note="Koyu ön cam"); k.box("sun_hood", -460, 460, -2480, -1300, 5002, 5050, note="Güneşlik"); g = c.part("lens", "mercek", SKYB); g.py("lens", ngon(170, 8, -150, 4680), -2385, -2342, note="Kamera merceği")
    l = c.part("flash", "flaş", LIT); l.box("flash", 90, 310, -2380, -2342, 4500, 4860, note="Flaş ışığı"); c.move("flash", ["flash"], "pulse", (200, -2360, 4680), (0, 1, 0), .35, 1.1)
    s = c.part("limit_sign", "hız levhası", WHITE); s.py("sign", ngon(520, 12, 0, 3750), -260, -210, note="Yuvarlak levha"); r = c.part("limit_ring", "kırmızı halka", RED); r.py("sign_ring", ngon(620, 12, 0, 3750), -205, -160, note="Kırmızı çerçeve"); m = c.part("limit_mark", "levha işareti", INK)
    for i in range(2): m.py("mark", slant(-250+i*260, 3560, 3940, 140, .3), -285, -255, note="Hız çizgileri" if i == 0 else "")
    return c

def roadbarrier():
    c = Prop("roadbarrier", "Yol çalışması bariyeri", SMALL, "break")
    f = c.part("feet", "ağırlık ayakları", INK)
    for x in (-1450, 1450): f.taper("foot", (x-220, x+220, -600, 600), 0, (x-180, x+180, -500, 500), 180, "Kauçuk ağırlık" if x < 0 else "")
    p = c.part("posts", "dikmeler", STEEL, steel=True)
    for x in (-1450, 1450): p.box("post", x-55, x+55, -50, 50, 185, 2000, note="Dikme" if x < 0 else "")
    w = c.part("boards", "beyaz tahtalar", WHITE); r = c.part("board_stripes", "kırmızı şeritler", RED)
    for z in (620, 1420): w.box("board", -1750, 1750, -115, -55, z, z+420, note="Bariyer tahtası" if z == 620 else "")
    for z in (620, 1420):
        for i in range(5): r.py("stripe", slant(-1650+i*680, z+6, z+414, 300, .6), -130, -112, note="Kırmızı eğik şerit" if z == 620 and i == 0 else "")
    k = c.part("lamp_boxes", "fener kutuları", YEL)
    for x in (-1450, 1450): k.box("lamp_box", x-130, x+130, -80, 80, 2005, 2190, note="Pil kutusu" if x < 0 else "")
    for i, x in enumerate((-1450, 1450)): l = c.part(f"flash_{i}", "turuncu flaş", AMBER); l.py("flash", ngon(150, 8, x, 2345), -60, 60, note="Turuncu flaş"); c.move(f"flash_{i}", [f"flash_{i}"], "pulse", (x, 0, 2345), (0, 1, 0), .3, 1.5+i*.3)
    s = c.part("sign", "yön oku levhası", BLUE); s.box("sign", -480, 480, -50, -5, 2000, 2900, note="Mavi yön levhası"); s.box("sign_leg", -50, 50, -4, 60, 1000, 2700); a = c.part("sign_arrow", "beyaz ok", WHITE); a.py("sign_arrow", chev(-300, 2150, 600, 620), -75, -45, note="Beyaz ok")
    return c

ALL = [adtower, gantry, toll, station, towers, pier, soundwall, lamp, gastank, cabin, barrels, arrowboard, divider, phone, radar, roadbarrier]
PLACES = {"adtower": (0, 0), "gantry": (-21000, 0), "toll": (19000, 0), "station": (38500, 0), "towers": (-41000, 2000),
          "pier": (-41000, -14000), "soundwall": (-26000, -14000), "lamp": (-13500, -14000), "gastank": (-3500, -14000), "cabin": (6500, -14000),
          "barrels": (16000, -14000), "arrowboard": (20500, -14000), "divider": (26500, -14000), "phone": (31500, -14000), "radar": (34500, -14000), "roadbarrier": (38500, -14000)}
if __name__ == "__main__": main(ALL, "Otoyol çevresi", PLACES)
