"""Sanayi çevresi: çelik, tuğla ve beton bir ağır sanayi bölgesi. mm; üst +Z, yola bakan yüz -Y, taban z = 0. Yazı ve gerçek marka yok; levhalar yalnız geometrik.
Kırılan modellerde her kütle ayrı katıdır: baca bileziği, boru parçası, duvar gözü, varil ayrı ayrı dağılır. Patlayanlar sivil donanım: küre gaz tankı ve buhar kazanı."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
CONC, CONC2, STEEL, IRON, DARK, INK = "#A8A59E", "#85837E", "#8F9BA3", "#5B6B73", "#34383D", "#23262B"
ORANGE, YEL, RED, WHITE, TAN, BRICK, BRICK2, RUST = "#D9772B", "#F6D13C", "#CF3324", "#EEF0F2", "#C9A27A", "#8C4232", "#74362A", "#9A5230"
GLASS, LIT, AMBER, HOT, SILVER, GREEN = "#2C4254", "#FFD98A", "#FFB020", "#FF7A24", "#C6CED4", "#3E7D5A"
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
def slant(x, z0, z1, w, k=.45): d = (z1-z0)*k; return ccw([(x, z0), (x+w, z0), (x+w+d, z1), (x+d, z1)])
def chev(x, z0, h, w, s=1):
    q = [(0, 0), (w*.5, 0), (w, h/2), (w*.5, h), (0, h), (w*.5, h/2)]; return ccw([(x+s*u, z0+v) for u, v in q])
def chev_up(x, z, w, h, t): return ccw([(x-w/2, z), (x, z+h), (x+w/2, z), (x+w/2, z+t), (x, z+h+t), (x-w/2, z+t)])
def conex(p, n, r0, x0, r1, x1, y, z, k=8, note=""): p.loft(n, f"yz({x0:g})", ngon(r0, k, y, z), f"yz({x1:g})", ngon(r1, k, y, z), note=note)
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note=""): p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), note=note)
def rail(p, x0, x1, y, z, h=1000, n=4, w=60, note="Korkuluk"):
    p.box("rail_top", x0, x1, y-w/2, y+w/2, z+h-w, z+h, note=note); p.box("rail_mid", x0, x1, y-w/2, y+w/2, z+h*.5-w/2, z+h*.5+w/2)
    for i in range(n): x = x0+(x1-x0-w)*i/(n-1); p.box("rail_post", x, x+w, y-w/2-4, y+w/2+4, z, z+h-w-2)
def ringrail(p, r, z, k, h=1000, w=70, cx=0, cy=0, posts=True, note="Çember korkuluk"):
    A, B = ngon(r, k, cx, cy), ngon(r-w, k, cx, cy)
    for i in range(k): j = (i+1) % k; p.pz("ring_rail", ccw([A[i], A[j], B[j], B[i]]), z+h-w, z+h, note=note if i == 0 else "")
    if posts:
        for x, y in ngon(r-w/2, k, cx, cy)[::2]: p.box("ring_post", x-w/2, x+w/2, y-w/2, y+w/2, z, z+h-w-2)

# ---------- işaret ve kemer
def chimney():
    c = Prop("chimney", "Yüksek baca", HERO, "topple"); K = 12; rad = lambda z: 2950-(z-1200)*1350/38800
    f = c.part("plinth", "beton kaide", CONC2); f.cone("plinth", 4300, 0, 3900, 1200, 8, note="Sekizgen kaide")
    Z = (1205, 8800, 16400, 24000, 29300, 34600, 40000); C = (CONC, "#9D9A93", CONC, RED, WHITE, RED); N = ("shaft_a", "shaft_b", "shaft_c", "band_red_low", "band_white", "band_red_top")
    for i, n in enumerate(N): c.part(n, "baca bileziği", C[i]).cone("shaft", rad(Z[i]), Z[i], rad(Z[i+1]), Z[i+1]-8, K, note="Yukarı daralan beton gövde" if i == 0 else "Baca bileziği")
    h = c.part("hoops", "çelik kuşaklar", IRON, steel=True)
    for i, z in enumerate((4600, 8800, 12600, 16400, 20200)): h.cyl("hoop", rad(z)+90, z-130, z+130, K, note="Çelik kuşak" if i == 0 else "")
    t = c.part("crown", "baca ağzı", DARK); t.cyl("crown", rad(40000)+190, 39996, 40700, K, note="Baca ağzı"); s = c.part("soot", "ısınan iç", "#5A2A1C"); s.cyl("soot", 1200, 40702, 40740, K, note="Kızıl ışık alan iç")
    d = c.part("platforms", "bakım platformları", IRON, steel=True); y = c.part("platform_rails", "sarı korkuluklar", YEL, steel=True)
    for i, z in enumerate((23300, 34000)): d.cyl("platform", rad(z)+1150, z-90, z+80, K, note="Çepeçevre platform" if i == 0 else ""); d.cone("bracket", rad(z-900)+60, z-900, rad(z)+900, z-92, K, note="Platform konsolu" if i == 0 else ""); ringrail(y, rad(z)+1130, z+82, K, 1050)
    l = c.part("ladder", "merdiven", STEEL, steel=True);
    for x in (1500, 1980):
        a = lambda z: -(rad(z)*.90+140); strut(l, "ladder_rail", (x*.86, a(1300)-120, 1210), (x*.62, a(33800)-120, 33890), 80, "Merdiven" if x == 1500 else "")
    for i in range(15):
        z = 2600+i*2100; q = (z-1210)/32680; xa, xb = 1500*(.86-.24*q), 1980*(.86-.24*q); yy = -(rad(z)*.90+260); l.box("rung", xa, xb, yy-25, yy+25, z, z+70)
    m = c.part("marks", "beyaz yön işaretleri", ORANGE)
    for i in range(3): z = 10300+i*1750; r = rad(z); m.py("up_mark", chev_up(0, z, 1080, 700, 620), -r-60, -r+200, note="Yukarı bakan oklar" if i == 0 else "")
    b = c.part("house", "fan binası", BRICK); b.box("house", -10400, -6000, -2300, 2300, 0, 3900, note="Tuğla fan binası"); r_ = c.part("house_roof", "beton çatı", CONC2); r_.box("house_roof", -10650, -5750, -2550, 2550, 3905, 4250, note="Beton çatı")
    g = c.part("house_glass", "pencereler", GLASS); g.box("house_window", -9900, -8400, -2340, 2340, 1900, 3100, note="Karşılıklı pencereler"); e = c.part("house_door", "çelik kapı", ORANGE); e.box("house_door", -7600, -6500, -2350, -2280, 0, 2500, note="Çelik kapı")
    k = c.part("duct", "duman kanalı", STEEL, steel=True); k.py("duct", ccw([(-5990, 700), (-5990, 3100), (-4300, 3100), (-2300, 5200), (-2300, 2600), (-3700, 1300)]), -900, 900, note="Bacaya giren duman kanalı"); k2 = c.part("duct_bands", "kanal flanşları", DARK, steel=True); k2.box("duct_band", -5500, -5300, -990, 990, 610, 3190, note="Flanş"); k2.box("duct_band", -4700, -4500, -990, 990, 700, 3190)
    fr = c.part("fan_ring", "fan yuvası", INK); fr.box("roof_vent", -9400, -7600, -900, 900, 4255, 4900, note="Çatı fan yuvası")
    fn = c.part("fan", "çatı fanı", SILVER); fn.pz("fan", [(-8500+R*math.cos(math.pi/4*i), R*math.sin(math.pi/4*i)) for i, R in ((i, 760 if i % 2 == 0 else 200) for i in range(8))], 4960, 5030, note="Dönen çatı fanı"); c.move("fan", ["fan"], "spin", (-8500, 0, 4990), (0, 0, 1), 300)
    a1 = c.part("beacon", "tepe ikaz ışıkları", "#FF3B2A")
    for i in range(3): a = math.radians(90+120*i); a1.cyl("beacon", 260, 40702, 41250, 6, 1500*math.cos(a), 1500*math.sin(a), "Kırmızı ikaz ışığı" if i == 0 else "")
    c.move("beacon", ["beacon"], "pulse", (0, 0, 40950), (0, 0, 1), .14, .8)
    a2 = c.part("beacon_mid", "orta ikaz ışıkları", "#FF3B2A")
    for s_ in (-1, 1): a2.box("beacon_mid", s_*2950-130, s_*2950+130, -130, 130, 24500, 24850, note="Orta ikaz ışığı" if s_ < 0 else "")
    return c

def pipebridge():
    c = Prop("pipebridge", "Boru köprüsü kemeri", HERO, "break"); X, Y = 8900, 1300   # iç açıklık 16,4 × 6,9 m
    f = c.part("feet", "beton ayaklar", CONC); a = c.part("feet_mark", "ikaz bandı", YEL)
    for s in (-1, 1): f.taper("foot", (s*X-700, s*X+700, -1900, 1900), 0, (s*X-600, s*X+600, -1750, 1750), 750, "Beton ayak" if s < 0 else ""); a.taper("foot_mark", (s*X-705, s*X+705, -1900, 1900), 300, (s*X-685, s*X+685, -1860, 1860), 470, "Sarı ikaz bandı" if s < 0 else "")
    for n, s in (("leg_left", -1), ("leg_right", 1)):
        p = c.part(n, "çelik dikmeler", IRON, steel=True); q = c.part(n+"_lace", "dikme çaprazları", STEEL, steel=True)
        for y in (-Y, Y): p.box("post", s*X-200, s*X+200, y-200, y+200, 755, 10400, note="Dikme" if y < 0 else "")
        zig(q, "px", "lace", -Y+205, Y-205, 1000, 6900, 3, 190, s*X-70, s*X+70, "Çapraz bağ"); p.box("tie", s*X-130, s*X+130, -Y+205, Y-205, 7000, 7300, note="Yatay bağ"); p.box("tie", s*X-130, s*X+130, -Y+205, Y-205, 10050, 10350)
    b = c.part("chords", "köprü kirişleri", IRON, steel=True); k = c.part("lace", "kiriş kafesi", STEEL, steel=True)
    for y in (-Y, Y):
        for z in (7000, 10050): b.box("chord", -X+205, X-205, y-110, y+110, z, z+300, note="Ana kiriş" if y < 0 and z == 7000 else "")
        zig(k, "py", "lace", -X+260, X-260, 7305, 10045, 12, 200, y-60, y+60, "Kiriş kafesi" if y < 0 else "", "u")
    for i in range(6): x = -7500+i*3000; b.box("cross", x-90, x+90, -Y+115, Y-115, 7050, 7230, note="Boru mesnedi" if i == 0 else "")
    P = (("hot", ORANGE, 520, -560, 7760), ("steam", SILVER, 380, 480, 7620), ("water", GREEN, 250, 850, 8480), ("gas", YEL, 210, 200, 8800))
    for n, col, r, y, z in P:
        p = c.part("pipe_"+n, "boru hattı", col)
        for i in range(3): conex(p, "pipe", r, -11200+i*7470, r, -11200+i*7470+7440, y, z, 8, "Üç parça boru" if i == 0 else "")
    g = c.part("flanges", "boru flanşları", DARK, steel=True)
    for n, col, r, y, z in P[:2]:
        for x in (-3745, 3725): conex(g, "flange", r+130, x-110, r+130, x+110, y, z, 8, "Flanş" if n == "hot" and x < 0 else "")
    e = c.part("drops", "yere inen borular", ORANGE); e2 = c.part("drops_steam", "yere inen buhar borusu", SILVER)
    for s in (-1, 1): e.cyl("drop", 520, 0, 8280, 8, s*11700, -560, "Yere inen boru" if s < 0 else ""); e2.cyl("drop", 380, 0, 8000, 8, s*11650, 480+300, "Buhar borusu inişi" if s < 0 else "")
    d = c.part("deck", "yürüme yolu", DARK, steel=True); d.box("deck", -8600, 8600, -2350, -1415, 10360, 10440, note="Yürüme yolu"); d.box("deck_arm", -8000, -7800, -2300, 1300, 10352, 10358.5); r_ = c.part("rails", "sarı korkuluk", YEL, steel=True); rail(r_, -8600, 8600, -2300, 10442, 1000, 7, 70)
    o = c.part("board", "geçiş levhası", INK); o.box("board", -5200, 5200, -1650, -1530, 7250, 9950, note="Yolun üstündeki koyu levha"); w = c.part("board_edge", "levha çerçevesi", WHITE); w.box("board_edge", -5300, 5300, -1690, -1525, 9955, 10080, note="Beyaz çerçeve"); w.box("board_edge", -5300, 5300, -1690, -1525, 7120, 7245)
    m = c.part("board_mark", "turuncu oklar", ORANGE); y_ = c.part("board_mark_side", "sarı şeritler", YEL)
    for s in (-1, 1):
        for i in range(2): m.py("board_chevron", chev(s*(700+i*1250), 7650, 1900, 1050, s), -1700, -1645, note="Dışa açılan oklar" if s < 0 and i == 0 else "")
        for i in range(3): y_.py("board_slash", slant(s*3300+(i*560 if s > 0 else -i*560-900), 7400, 9800, 280, .25*s) if s > 0 else ccw([(-x_, z_) for x_, z_ in slant(3300+i*560, 7400, 9800, 280, .25)]), -1700, -1645, note="Eğik ikaz şeritleri" if s < 0 and i == 0 else "")
    v = c.part("gauge", "basınç göstergesi", WHITE); v.py("gauge", ngon(520, 10, 0, 8600), -1760, -1645, note="Dev basınç göstergesi"); n = c.part("needle", "gösterge ibresi", RED); n.py("needle", ccw([(-60, 8480), (60, 8480), (25, 9020), (-25, 9020)]), -1800, -1765, note="Kırmızı ibre"); c.move("needle", ["needle"], "swing", (0, -1780, 8600), (0, 1, 0), 55, .35)
    for i, s in enumerate((-1, 1)): l = c.part(f"flash_{i}", "dönen ikaz ışığı", AMBER); l.cyl("flash", 230, 10445, 10950, 6, s*8200, -1900, "Turuncu ikaz ışığı"); c.move(f"flash_{i}", [f"flash_{i}"], "pulse", (s*8200, -1900, 10700), (0, 0, 1), .22, 1.2+i*.2)
    q = c.part("wheel", "vana çarkı", RED); q.py("wheel", [(x-6400, z) for x, z in [(R*math.cos(math.pi/6*i), 8300+R*math.sin(math.pi/6*i)) for i, R in ((i, 520 if i % 2 == 0 else 330) for i in range(12))]], -1700, -1620, note="Vana çarkı"); q2 = c.part("wheel_shaft", "vana mili", DARK, steel=True); q2.box("wheel_shaft", -6470, -6330, -1618, -1060, 8230, 8370, note="Vana mili"); c.move("wheel", ["wheel"], "spin", (-6400, -1660, 8300), (0, 1, 0), 40)
    return c

# ---------- büyük
def cooling():
    c = Prop("cooling", "Soğutma kulesi", BIG, "break"); K = 14
    b = c.part("basin", "su havuzu", CONC2); b.cyl("basin", 9000, 0, 700, K, note="Beton havuz"); w = c.part("water", "havuz suyu", "#39545C"); w.cyl("water", 8500, 702, 760, K, note="Koyu su")
    l = c.part("legs", "V ayaklar", CONC); A = ngon(8150, K); T = 2*math.pi/K; B = [(7350*math.cos(math.atan2(y, x)+(.28 if i % 2 else -.28)*T), 7350*math.sin(math.atan2(y, x)+(.28 if i % 2 else -.28)*T)) for i, (x, y) in enumerate(A)]
    for i in range(K): strut(l, "leg", (*A[i], 762), (*B[i], 3600), 420, "Eğik beton ayak" if i == 0 else "")
    for n, r0, z0, r1, z1, col in (("shell_a", 7650, 3605, 6300, 9000, CONC), ("shell_b", 6300, 9010, 5450, 14400, "#9F9C95"), ("shell_c", 5450, 14410, 5250, 18600, CONC), ("shell_d", 5250, 18610, 5600, 21400, RED), ("shell_e", 5600, 21410, 5950, 23600, WHITE)): c.part(n, "kabuk bileziği", col).cone("shell", r0, z0, r1, z1, K, note="Kulenin kabuğu")
    s = c.part("mouth", "kule ağzı", DARK); s.cyl("mouth", 5350, 23602, 23680, K, note="Karanlık ağız"); r = c.part("rim", "ağız kuşağı", CONC2); r.cyl("rim", 7780, 3440, 3604, K, note="Alt kuşak")
    t = c.part("ladder", "merdiven", IRON, steel=True)
    for x in (-420, 420-90): t.py("ladder_rail", ccw([(x, 760), (x+90, 760), (x+90, 3400), (x, 3400)]), -8250, -8160, note="Merdiven" if x < 0 else ""); strut(t, "ladder_rail", (x+45, -7720, 3610), (x+45, -6380, 9000), 90); strut(t, "ladder_rail", (x+45, -6380, 9010), (x+45, -5560, 14400), 90)
    for i in range(12): z = 4300+i*820; y = -7720+(z-3610)*(1340/5390) if z < 9000 else -6380+(z-9010)*(820/5390); t.box("rung", -330, 330, y-35, y+35, z, z+70)
    p = c.part("pipes", "su boruları", ORANGE); p.box("inlet_pipe", 8500, 11000, -700, 700, 900, 2300, note="Su giriş borusu"); p2 = c.part("pump_house", "pompa dairesi", BRICK); p2.box("pump_house", 11005, 14300, -2100, 2100, 0, 3400, note="Tuğla pompa dairesi"); p3 = c.part("pump_roof", "pompa dairesi çatısı", CONC2); p3.box("pump_roof", 10800, 14500, -2300, 2300, 3405, 3700, note="Beton çatı"); p4 = c.part("pump_glass", "pencere", LIT); p4.box("pump_window", 11800, 13500, -2140, 2140, 1700, 2700, note="Işıklı pencere")
    m = c.part("marks", "kule işareti", ORANGE)
    for i in range(2): m.py("tower_mark", chev_up(0, 15300+i*1300, 2000, 800, 560), -5500, -5000, note="Büyük ok işareti" if i == 0 else "")
    a = c.part("beacon", "ikaz ışıkları", "#FF3B2A")
    for i in range(3): x, y = ngon(5750, 3)[i]; a.cyl("beacon", 260, 23605, 24200, 6, x, y, "İkaz ışığı" if i == 0 else "")
    c.move("beacon", ["beacon"], "pulse", (0, 0, 23900), (0, 0, 1), .1, .8)
    return c

def hall():
    c = Prop("hall", "Fabrika salonu", BIG, "break"); W = 11000; D0, D1 = -5500, 5500
    b = c.part("footing", "beton hatıl", CONC2); b.box("footing", -W-200, W+200, D0-200, D1+200, 0, 500, note="Beton hatıl")
    for i in range(4): x = -W+i*5500; c.part(f"bay_{i}", "tuğla duvar gözü", (BRICK, BRICK2)[i % 2]).box("bay", x+10, x+5490, D0, D1, 505, 7000, note="Tuğla göz")
    p = c.part("piers", "çelik dikmeler", DARK, steel=True)
    for i in range(5): x = -W+i*5500; [p.box("pier", x-220, x+220, a, b, 505, 7000, note="Dış dikme" if i == 0 and a < 0 else "") for a, b in (((D0-230, D0+300), (D1-300, D1+230)) if i in (0, 4) else ((D0-230, D1+230),))]
    e = c.part("eaves", "saçak kirişi", STEEL, steel=True); e.box("eave", -W-250, W+250, D0-120, D1+120, 7005, 7420, note="Saçak kirişi")
    for i in range(4): x = -W+i*5500; c.part(f"roof_{i}", "testere dişi çatı", ("#5B6B73", "#4F5E66")[i % 2]).py("tooth", ccw([(x+20, 7425), (x+5480, 7425), (x+900, 10600), (x+20, 10600)]), D0, D1, note="Testere dişi çatı")
    g = c.part("roof_glass", "çatı ışıklığı", LIT)
    for i in range(4): x = -W+i*5500; g.box("roof_glass", x-40, x+60, D0+500, D1-500, 8000, 10200, note="Çatı ışıklığı" if i == 0 else "")
    w = c.part("windows", "şerit pencereler", GLASS); l = c.part("windows_lit", "ışıklı pencere", LIT); u = c.part("mullions", "pencere kayıtları", INK)
    for i, x in enumerate((-W+800, -W+17300)): w.box("window", x, x+3900, D0-45, D1+45, 4300, 6300, note="Şerit pencere" if i == 0 else "")
    w.box("window_side", -W-45, W+45, -3900, 3900, 4300, 6300, note="Yan pencere"); u.box("mullion_side", -W-75, W+75, -1360, -1240, 4300, 6300); u.box("mullion_side", -W-75, W+75, 1240, 1360, 4300, 6300)
    l.box("window_lit", -W+6300, -W+10200, D0-45, D1+45, 4900, 6300, note="Işıklı pencere"); l.box("window_lit", -W+11800, -W+15700, D0-45, D1+45, 4900, 6300)
    for x in (-9250, -7950, 7250, 8550, -3750, -2450, 1750, 3050): u.box("mullion", x-60, x+60, D0-75, D1+75, 4300 if abs(x) > 5000 else 4900, 6300, note="Pencere kaydı" if x == -9250 else "")
    d = c.part("doors", "çelik sürme kapılar", STEEL, steel=True); y = c.part("door_marks", "kapı ikaz şeritleri", YEL)
    for x in (-2750, 2750):
        d.box("door", x-2000, x+2000, D0-160, D0-20, 505, 4400, note="Sürme kapı" if x < 0 else "")
        for i in range(3): y.py("door_slash", slant(x-1900+i*1250, 700, 1700, 520, .6), D0-200, D0-150, note="Sarı ikaz şeridi" if x < 0 and i == 0 else "")
    k = c.part("canopy", "yükleme saçağı", ORANGE); k.px("canopy", ccw([(D0-1900, 4450), (D0-1900, 4600), (D0-20, 4850), (D0-20, 4450)]), -5000, 5000, note="Turuncu yükleme saçağı")
    s = c.part("sign", "cephe levhası", INK); s.box("sign", -9900, -6600, D0-330, D0-240, 1200, 3700, note="Koyu cephe levhası"); t = c.part("sign_mark", "levha işareti", ORANGE)
    for i in range(2): t.py("sign_chevron", chev(-9500+i*1350, 1550, 1800, 1200), D0-370, D0-325, note="Oklar" if i == 0 else "")
    v = c.part("vents", "çatı fan yuvaları", DARK, steel=True)
    for x in (-4200, 6800): v.cyl("vent", 700, 7430, 11300, 8, x, 2500, "Havalandırma bacası" if x < 0 else "")
    for i, x in enumerate((-4200, 6800)): f = c.part(f"fan_{i}", "çatı fanı", SILVER); f.pz("fan", [(x+R*math.cos(math.pi/4*j), 2500+R*math.sin(math.pi/4*j)) for j, R in ((j, 820 if j % 2 == 0 else 220) for j in range(8))], 11360, 11430, note="Dönen fan"); c.move(f"fan_{i}", [f"fan_{i}"], "spin", (x, 2500, 11400), (0, 0, 1), 240+i*60)
    h = c.part("stack", "tuğla baca", BRICK2); h.taper("stack", (W-1900, W-300, 3300, 4900), 7430, (W-1750, W-450, 3450, 4750), 15200, "Tuğla baca"); h2 = c.part("stack_cap", "baca başlığı", CONC2); h2.box("stack_cap", W-2000, W-200, 3200, 5000, 15205, 15700, note="Baca başlığı")
    return c

def refinery():
    c = Prop("refinery", "Rafineri kolonu", BIG, "break")
    b = c.part("slab", "beton platform", CONC2); b.box("slab", -6500, 6500, -3600, 3600, 0, 450, note="Beton platform")
    V = (("tall", -3000, 0, 1450, (900, 9500, 18000, 26000), SILVER, "#B2BBC2"), ("mid", 1300, 900, 1150, (900, 8800, 16500), "#C9A27A", "#B8916A"), ("low", 4500, 900, 1300, (900, 7600), STEEL, STEEL))
    k = c.part("skirts", "kolon etekleri", DARK)
    for n, x, y, r, Z, c1, c2 in V:
        k.cyl("skirt", r*.9, 452, 896, 8, x, y, "Kolon eteği" if n == "tall" else "")
        for i in range(len(Z)-1): c.part(f"{n}_{i}", "kolon bölümü", (c1, c2)[i % 2]).cyl("vessel", r, Z[i]+(8 if i else 0), Z[i+1], 10, x, y, "Basınçlı kolon bölümü")
        c.part(f"{n}_dome", "kolon kubbesi", c1).cone("dome", r, Z[-1]+5, r*.45, Z[-1]+800, 10, x, y, "Kubbe")
    p = c.part("platforms", "bakım platformları", IRON, steel=True); q = c.part("rails", "sarı korkuluk", YEL, steel=True)
    for i, (x, y, r, z) in enumerate(((-3000, 0, 1450, 9200), (-3000, 0, 1450, 17700), (1300, 900, 1150, 8500))): p.cyl("platform", r+850, z, z+140, 8, x, y, "Çepeçevre platform" if i == 0 else ""); ringrail(q, r+830, z+142, 8, 1000, 80, x, y, False)
    p.box("walkway", -650, 160, -350, 350, 9350, 9450, note="İki kolon arası geçit")
    h = c.part("bands", "turuncu kuşaklar", ORANGE); h.cyl("band", 1500, 21500, 22700, 10, -3000, 0, "Turuncu kuşak"); h.cyl("band", 1500, 23100, 23500, 10, -3000, 0); h.cyl("band", 1350, 5200, 6000, 10, 4500, 900)
    o = c.part("pipes", "süreç boruları", ORANGE); g = c.part("pipes_steel", "çelik borular", SILVER)
    o.px("riser", box2(-1950, -1600, 452, 16000), -3180, -2820, note="Kolon boyunca çıkan boru"); o.px("riser_top", box2(-1950, -1200, 16005, 16360), -3180, -2820)
    g.py("over_pipe", ccw([(1500, 17280), (1500, 17900), (4680, 17900), (4680, 8380), (4330, 8380), (4330, 17550), (1850, 17550), (1850, 17280)]), 730, 1070, note="Kolonları bağlayan yüksek boru")
    g.py("low_pipe", ccw([(-1600, 1500), (-1600, 1850), (3250, 1850), (3250, 1500)]), 300, 650, note="Alçak bağlantı borusu")
    l = c.part("ladder", "merdiven", STEEL, steel=True)
    for x in (-2300, -1900): l.box("ladder_rail", x, x+70, -1540, -1470, 452, 9198, note="Merdiven" if x == -2300 else "")
    for i in range(9): l.box("rung", -2228, -1902, -1530, -1480, 1100+i*880, 1170+i*880)
    d = c.part("drum", "yatay ayırıcı", STEEL); conex(d, "drum", 750, 2300, 750, 6200, -2600, 1750, 8, "Yatay ayırıcı tank"); d2 = c.part("saddles", "tank ayakları", DARK); d2.box("saddle", 2900, 3200, -3200, -2000, 452, 1300, note="Tank ayağı"); d2.box("saddle", 5300, 5600, -3200, -2000, 452, 1300)
    m = c.part("flare_pipe", "meşale borusu", DARK, steel=True); m.cyl("flare_pipe", 230, 26805, 31500, 6, -3000, 0, "Meşale borusu"); fl = c.part("flare", "meşale alevi", HOT); fl.cone("flare", 260, 31505, 620, 32500, 6, -3000, 0, "Emniyet meşalesi"); fl.cone("flare_top", 620, 32500, 80, 34600, 6, -3000, 0); c.move("flare", ["flare"], "pulse", (-3000, 0, 31505), (0, 0, 1), .22, 2.4)
    a = c.part("beacon", "ikaz ışığı", "#FF3B2A"); a.cyl("beacon", 260, 17305, 17900, 6, 1300, 900, "İkaz ışığı"); c.move("beacon", ["beacon"], "pulse", (1300, 900, 17600), (0, 0, 1), .2, 1)
    return c

# ---------- orta
def gassphere():
    c = Prop("gassphere", "Küre gaz tankı", MEDIUM, "burst"); R, H = 3900, 5600; K = 10
    f = c.part("slab", "beton taban", CONC2); f.cyl("slab", 5000, 0, 350, 8, note="Beton taban")
    T = [-68, -38, -13, 13, 38, 68]; pt = [(R*math.cos(math.radians(a)), H+R*math.sin(math.radians(a))) for a in T]; C = (WHITE, "#D9DEE2", ORANGE, "#D9DEE2", WHITE)
    for i in range(5): c.part(f"shell_{i}", "küre kuşağı", C[i]).cone("shell", pt[i][0], pt[i][1]+(4 if i else 0), pt[i+1][0], pt[i+1][1], K, note="Kaynaklı küre kuşağı")
    k = c.part("core", "sıcak iç", AMBER); k.cone("core", 1300, H-1400, 2500, H, 6, note="Patlayınca görünen sıcak iç"); k.cone("core", 2500, H+2, 1300, H+1400, 6)
    l = c.part("legs", "çelik ayaklar", IRON, steel=True); A = ngon(3650, 8)
    for i, (x, y) in enumerate(A): l.box("leg", x-200, x+200, y-200, y+200, 355, H-300, note="Çelik ayak" if i == 0 else "")
    b = c.part("braces", "ayak bağları", DARK, steel=True)
    for i in range(0, 8, 2): q, w = A[i], A[(i+1) % 8]; strut(b, "brace", (*q, 600), (*w, 3300), 130, "Çapraz bağ" if i == 0 else "")
    p = c.part("top", "tepe platformu", DARK, steel=True); p.cyl("platform", 1700, pt[-1][1]+4, pt[-1][1]+160, 8, note="Tepe platformu"); y_ = c.part("rails", "sarı korkuluk", YEL, steel=True); ringrail(y_, 1680, pt[-1][1]+162, 6, 950, 80); v = c.part("valve", "emniyet vanası", RED); v.cyl("valve", 330, pt[-1][1]+162, pt[-1][1]+1100, 6, note="Emniyet vanası")
    s = c.part("stairs", "merdiven", STEEL, steel=True); s.box("ladder_rail", 4250, 4370, -420, -300, 352, 10300, note="Tepeye çıkan dik merdiven"); s.box("ladder_rail", 4250, 4370, 300, 420, 352, 10300); s.box("walkway", 1200, 4600, -460, 460, 9390, 9480, note="Tepe platformuna geçit")
    for i in range(4): s.box("rung", 4260, 4360, -302, 302, 1700+i*2000, 1820+i*2000)
    m = c.part("marks", "tehlike işareti", INK); m.py("diamond", ccw([(-700, H), (0, H-620), (700, H), (0, H+620)]), -R-90, -R+300, note="Köşeli uyarı levhası"); m2 = c.part("mark_in", "işaret içi", YEL); m2.py("diamond_in", ccw([(-460, H), (0, H-400), (460, H), (0, H+400)]), -R-130, -R-85, note="Sarı iç")
    o = c.part("pipe", "dolum borusu", ORANGE); o.box("fill_pipe", -180, 180, -180, 180, 352, pt[0][1]-4, note="Alt dolum borusu"); o.box("fill_pipe", -160, 160, -5600, -182, 500, 820)
    g = c.part("gauge", "gösterge", WHITE); g.py("gauge", ngon(420, 8, 0, 1500), -5700, -5560, note="Basınç göstergesi"); o.box("gauge_leg", -90, 90, -5555, -5400, 822, 1500); n = c.part("needle", "ibre", RED); n.py("needle", ccw([(-45, 1430), (45, 1430), (20, 1850), (-20, 1850)]), -5740, -5705, note="Titreyen ibre"); c.move("needle", ["needle"], "swing", (0, -5720, 1500), (0, 1, 0), 60, .8)
    return c

def silo():
    c = Prop("silo", "Çelik silolar", MEDIUM, "topple")
    f = c.part("slab", "beton taban", CONC2); f.box("slab", -5600, 5600, -2900, 2900, 0, 350, note="Beton taban"); l = c.part("legs", "ayaklar", IRON, steel=True)
    for s in (-1, 1):
        n = "ab"[s > 0]; X = s*2750
        for x in (-1500, 1500):
            for y in (-1500, 1500): l.box("leg", X+x-140, X+x+140, y-140, y+140, 355, 4300, note="Çelik ayak" if s < 0 and x < 0 and y < 0 else "")
        c.part("hopper_"+n, "boşaltma konisi", STEEL).cone("hopper", 500, 1500, 2350, 4300, 10, X, 0, "Boşaltma konisi")
        c.part("body_low_"+n, "silo gövdesi", SILVER).cyl("drum", 2400, 4305, 8900, 10, X, 0, "Oluklu gövde"); c.part("body_top_"+n, "silo gövdesi", "#B2BBC2").cyl("drum", 2400, 8910, 13200, 10, X, 0, "Üst gövde"); c.part("roof_"+n, "koni çatı", (ORANGE, IRON)[s > 0]).cone("roof", 2520, 13205, 500, 14700, 10, X, 0, "Koni çatı")
    h = c.part("ribs", "çelik kuşaklar", IRON, steel=True)
    for X in (-2750, 2750):
        for z in (4900, 12500): h.cyl("rib", 2490, z, z+240, 10, X, 0, "Kuşak" if X < 0 and z == 4900 else "")
    m = c.part("marks", "silo işareti", ORANGE)
    for i in range(2): m.py("mark", chev_up(2750, 6100+i*1100, 1500, 600, 520), -2470, -2100, note="Seviye okları" if i == 0 else "")
    t = c.part("lift", "kova elevatörü", YEL); t.box("lift", -380, 380, 1700, 2500, 355, 16200, note="Kova elevatörü"); t2 = c.part("lift_head", "elevatör başlığı", DARK); t2.box("lift_head", -650, 650, 1450, 2750, 16205, 17400, note="Elevatör başlığı")
    d = c.part("chutes", "dağıtım olukları", IRON, steel=True)
    for s in (-1, 1): d.py("chute", ccw([(s*380, 15500), (s*380, 16000), (s*2700, 14900), (s*2700, 14450)]), 300, 2150, note="Dağıtım oluğu" if s < 0 else "")
    w = c.part("walk", "üst geçit", DARK, steel=True); w.box("walk", -4900, 4900, -700, 100, 14750, 14850, note="Üst geçit"); r = c.part("rails", "korkuluk", YEL, steel=True); rail(r, -4900, 4900, -670, 14852, 950, 4, 70)
    b = c.part("beacon", "ikaz ışığı", "#FF3B2A"); b.cyl("beacon", 220, 17405, 17900, 6, 0, 2100, "İkaz ışığı"); c.move("beacon", ["beacon"], "pulse", (0, 2100, 17650), (0, 0, 1), .22, 1)
    return c

def conveyor():
    c = Prop("conveyor", "Konveyör", MEDIUM, "break"); z = lambda x: 1700+(x+8000)*.42   # eğim: x = -8000 … 6500
    par = lambda x0, x1, a, b: ccw([(x0, z(x0)+a), (x1, z(x1)+a), (x1, z(x1)+b), (x0, z(x0)+b)])
    f = c.part("feet", "beton ayaklar", CONC2); l = c.part("legs", "çelik ayaklar", IRON, steel=True)
    for i, x in enumerate((-6500, -1800, 2900)):
        f.box("foot", x-700, x+700, -1700, 1700, 0, 400, note="Beton ayak" if i == 0 else "")
        for s in (-1, 1): strut(l, "leg", (x, s*1350, 405), (x, s*800, z(x)-40), 260, "Çelik ayak" if i == 0 and s < 0 else "")
        l.box("leg_tie", x-80, x+80, -1050, 1050, z(x)*.5, z(x)*.5+180)
    g = c.part("girders", "taşıyıcı kirişler", ORANGE, steel=True)
    for i, (a, b) in enumerate(((-8000, -1820), (-1780, 6500))):
        for y in (-900, 780): g.py("girder", par(a, b, 0, 420), y, y+120, note="Eğik ana kiriş" if i == 0 and y < 0 else "")
    b = c.part("belt", "taşıma bandı", INK); b.py("belt", par(-7900, -1820, 430, 540), -760, 760, note="Bant"); b.py("belt", par(-1780, 6900, 430, 540), -760, 760)
    r = c.part("rollers", "makaralar", STEEL, steel=True)
    for i, x in enumerate((-6000, -3800, -500, 1700, 3900)): r.box("roller", x-110, x+110, -770, 770, z(x)+120, z(x)+415, note="Makara" if i == 0 else "")
    o = c.part("ore", "cevher", RUST); d = [(-7000, 420, 520), (-5200, 380, 430), (-3300, 450, 540), (-900, 400, 460), (900, 450, 520), (2900, 380, 440), (4800, 430, 520)]
    for i, (x, w, h) in enumerate(d): o.py("ore", ccw([(x-w*1.3, z(x-w*1.3)+545), (x+w*1.3, z(x+w*1.3)+545), (x+w*.5, z(x)+545+h), (x-w*.6, z(x)+500+h)]), -520, 480, note="Banttaki cevher" if i == 0 else "")
    c.move("ore", ["ore"], "slide", (0, 0, 4000), (.922, 0, .387), 420, .18)
    p = c.part("pulley", "baş kasnak", YEL); p.py("pulley", ngon(620, 8, 6900, z(6900)+60), -740, 740, note="Baş kasnak"); p.py("pulley_bar", ccw([(6350, z(6900)-20), (7450, z(6900)-20), (7450, z(6900)+140), (6350, z(6900)+140)]), -960, -742); c.move("pulley", ["pulley"], "spin", (6900, 0, z(6900)+60), (0, 1, 0), 120)
    h = c.part("hopper", "besleme hunisi", STEEL, steel=True); h.taper("hopper", (-9300, -7300, -1000, 1000), 2700, (-10100, -6700, -1700, 1700), 4600, "Besleme hunisi"); h2 = c.part("hopper_legs", "huni ayakları", DARK, steel=True)
    for x in (-9200, -7500):
        for y in (-950, 800): h2.box("hopper_leg", x-90, x+90, y, y+180, 0, 2695, note="Huni ayağı" if x == -9200 and y < 0 else "")
    k = c.part("heap", "cevher yığını", "#7E4328"); k.cone("heap", 3000, 0, 500, 2700, 7, 7900, 0, "Dökülen cevher yığını")
    a = c.part("cover", "bant örtüsü", IRON, steel=True); a.py("cover", par(3300, 6300, 1500, 1620), -900, 900, note="Üst örtü")
    for x in (3400, 6050): a.box("cover_post", x, x+140, -895, -785, z(x)+425, z(x)+1490, note="Örtü direği" if x == 3400 else ""); a.box("cover_post", x, x+140, 785, 895, z(x)+425, z(x)+1490)
    e = c.part("beacon", "ikaz ışığı", AMBER); e.box("beacon", 6000, 6400, -200, 200, z(6200)+1690, z(6200)+2100, note="Turuncu ikaz"); c.move("beacon", ["beacon"], "pulse", (6200, 0, z(6200)+1900), (0, 0, 1), .25, 1.4)
    return c

def transformer():
    c = Prop("transformer", "Trafo", MEDIUM, "break")
    f = c.part("slab", "beton havuz", CONC2); f.box("slab", -4600, 4600, -3000, 3000, 0, 350, note="Beton taban")
    b = c.part("tank", "trafo gövdesi", IRON); b.box("tank", -2400, 2400, -1300, 1300, 600, 4000, note="Çelik gövde"); k = c.part("rails", "kızak rayları", DARK, steel=True)
    for y in (-900, 700): k.box("skid", -2700, 2700, y, y+250, 355, 595, note="Kızak rayı" if y < 0 else "")
    l = c.part("lid", "kapak", STEEL); l.box("lid", -2550, 2550, -1450, 1450, 4005, 4250, note="Cıvatalı kapak")
    for s in (-1, 1):
        r = c.part("radiator_"+"ab"[s > 0], "soğutma radyatörü", STEEL)
        for i in range(6): y = -1250+i*440; r.box("fin", *sorted((s*2480, s*3700)), y, y+190, 900, 3700, note="Radyatör dilimi" if i == 0 else "")
        for z in (1150, 3300): k.box("header", *sorted((s*2402, s*3500)), -1300, -1255, z, z+200, note="Toplama borusu" if s < 0 and z == 1150 else "")
    i_ = c.part("bushings", "seramik izolatörler", "#7A3B2A"); t = c.part("terminals", "uç başlıkları", SILVER)
    for x in (-1600, 0, 1600):
        for j in range(3): z = 4255+j*560; i_.cone("bushing", 340-j*40, z, 230-j*40, z+550, 6, x, -350, "İzolatör bileziği" if x < 0 and j == 0 else "")
        t.cyl("terminal", 110, 5936, 6500, 6, x, -350, "Uç başlığı" if x < 0 else "")
    o = c.part("conservator", "yağ genleşme tankı", ORANGE); conex(o, "conservator", 560, -2000, 560, 2000, 900, 5500, 8, "Yağ genleşme tankı"); k.box("conservator_leg", -1400, -1200, 700, 1100, 4255, 4990, note="Tank ayağı"); k.box("conservator_leg", 1200, 1400, 700, 1100, 4255, 4990)
    p = c.part("fence", "tel örgü direkleri", DARK, steel=True); q = c.part("fence_rail", "sarı çit", YEL, steel=True)
    for x in (-4500, -1500, 1500, 4500): p.box("fence_post", x-70, x+70, -2900, -2760, 355, 2300, note="Çit direği" if x == -4500 else "")
    for z in (900, 1500, 2100): q.box("fence_rail", -4500, 4500, -2925, -2905, z, z+110, note="Sarı çit lamaları" if z == 900 else "")
    w = c.part("sign", "uyarı levhası", YEL); w.py("sign", ccw([(-700, 1000), (700, 1000), (0, 2250)]), -3010, -2960, note="Üçgen uyarı levhası"); v = c.part("sign_mark", "şimşek işareti", INK); v.py("bolt", ccw([(60, 1950), (-190, 1480), (-20, 1480), (-90, 1130), (190, 1600), (20, 1600)]), -3050, -3005, note="Elektrik işareti")
    g = c.part("cabinet", "kumanda dolabı", "#C3C8CC"); g.box("cabinet", -900, 900, -1800, -1305, 700, 2900, note="Kumanda dolabı"); s_ = c.part("lamp", "durum ışığı", "#FF3B2A"); s_.box("status_lamp", -700, 700, -1850, -1805, 2450, 2700, note="Durum ışığı"); c.move("lamp", ["lamp"], "pulse", (0, -1830, 2575), (0, 1, 0), .12, 1.6)
    n = c.part("fan", "radyatör fanı", INK); n.px("fan", [(R*math.cos(math.pi/4*j), 2300+R*math.sin(math.pi/4*j)) for j, R in ((j, 900 if j % 2 == 0 else 240) for j in range(8))], 3760, 3840, note="Dönen fan"); c.move("fan", ["fan"], "spin", (3800, 0, 2300), (1, 0, 0), 420)
    return c

def boiler():
    c = Prop("boiler", "Buhar kazanı", MEDIUM, "burst"); Y, Z, R = 0, 2700, 1650
    f = c.part("slab", "beton taban", CONC2); f.box("slab", -5000, 5000, -2300, 2300, 0, 350, note="Beton taban"); s = c.part("saddles", "kazan ayakları", DARK, steel=True)
    for x in (-3000, 2600): s.px("saddle", ccw([(-1500, 355), (1500, 355), (1300, 1700), (-1300, 1700)]), x, x+400, note="Kazan ayağı" if x < 0 else "")
    for i, (a, b, col) in enumerate(((-4000, -1350, ORANGE), (-1340, 1340, "#C96B25"), (1350, 4000, ORANGE))): conex(c.part(f"shell_{i}", "kazan gövdesi", col), "shell", R, a, R, b, Y, Z, 10, "Perçinli kazan gövdesi")
    k = c.part("core", "sıcak iç", AMBER); conex(k, "core", 1150, -3500, 1150, 3500, Y, Z, 6, "Patlayınca görünen kızgın iç")
    b = c.part("bands", "çelik kuşaklar", DARK, steel=True)
    for x in (-1450, 1250): conex(b, "band", R+90, x, R+90, x+200, Y, Z, 10, "Çelik kuşak" if x < 0 else "")
    e = c.part("ends", "kazan kapakları", IRON); conex(e, "end_front", 1450, -4350, R*.98, -4005, Y, Z, 10, "Ön kapak"); conex(e, "end_back", R*.98, 4005, 1200, 4500, Y, Z, 10, "Arka kapak")
    d = c.part("door", "ateş kapağı", INK); conex(d, "door", 750, -4500, 800, -4355, Y, Z-300, 8, "Ateş kapağı"); h = c.part("fire", "alev ışığı", HOT); h.box("fire_slot", -4540, -4498, -430, 430, Z-420, Z-180, note="Kapak aralığından alev ışığı"); c.move("fire", ["fire"], "pulse", (-4520, 0, Z-300), (1, 0, 0), .12, 2)
    t = c.part("stack", "kazan bacası", STEEL, steel=True); t.cyl("stack", 480, Z+R-60, 9000, 8, 2700, 0, "Kazan bacası"); t2 = c.part("stack_band", "baca bandı", RED); t2.cyl("stack_band", 530, 7300, 8300, 8, 2700, 0, "Kırmızı baca bandı"); t2.cyl("stack_cap", 620, 9002, 9250, 8, 2700, 0)
    o = c.part("dome", "buhar kubbesi", SILVER); o.cyl("dome", 620, Z+R-60, 5200, 8, -700, 0, "Buhar kubbesi"); o.cone("dome_top", 620, 5202, 300, 5600, 8, -700, 0); o.px("steam_pipe", box2(-180, 180, 5602, 6300), -880, -520); o.box("steam_pipe", -880, 2215, -170, 170, 6302, 6640, note="Buhar borusu")
    v = c.part("valve", "emniyet vanası", RED); v.cyl("valve", 190, Z+R-60, 5150, 6, -2600, 0, "Emniyet vanası"); v.pz("handwheel", ngon(430, 8, -2600, 0), 5155, 5260, note="Vana çarkı")
    w = c.part("walk", "bakım yolu", DARK, steel=True); w.box("walk", -4000, 4000, -2400, -1750, 2500, 2600, note="Bakım yolu"); r = c.part("rails", "sarı korkuluk", YEL, steel=True); rail(r, -4000, 4000, -2360, 2602, 950, 4, 70)
    for x in (-3600, 3400): w.box("walk_leg", x, x+160, -2380, -2220, 352, 2498)
    g = c.part("gauge", "basınç göstergesi", WHITE); g.py("gauge", ngon(560, 10, 300, 3400), -1900, -1560, note="Büyük basınç göstergesi"); n = c.part("needle", "ibre", RED); n.py("needle", ccw([(245, 3310), (355, 3310), (325, 3850), (275, 3850)]), -1950, -1905, note="Titreyen ibre"); c.move("needle", ["needle"], "swing", (300, -1930, 3400), (0, 1, 0), 65, .9)
    return c

# ---------- küçük
def valves():
    c = Prop("valves", "Vana istasyonu", SMALL, "break")
    f = c.part("slab", "beton taban", CONC2); f.box("slab", -2300, 2300, -700, 700, 0, 250, note="Beton taban"); m = c.part("main", "ana boru", ORANGE); conex(m, "main_pipe", 330, -2200, 330, 2200, 0, 900, 8, "Ana boru")
    s = c.part("risers", "yükselen borular", SILVER); w = c.part("bodies", "vana gövdeleri", IRON); g = c.part("flanges", "flanşlar", DARK)
    for i, x in enumerate((-1300, 100, 1500)):
        s.cyl("riser", 170, 1160, 1500, 6, x, 0, "Yükselen boru" if i == 0 else ""); w.box("valve_body", x-280, x+280, -280, 280, 1505, 1960, note="Vana gövdesi" if i == 0 else ""); g.cyl("stem", 70, 1962, 2300, 6, x, 0, "Vana mili" if i == 0 else "")
        k = c.part(f"wheel_{i}", "vana çarkı", RED); k.pz("wheel", [(x+R*math.cos(math.pi/5*j), R*math.sin(math.pi/5*j)) for j, R in ((j, 430 if j % 2 == 0 else 270) for j in range(10))], 2305, 2390, note="Vana çarkı"); c.move(f"wheel_{i}", [f"wheel_{i}"], "spin", (x, 0, 2350), (0, 0, 1), 540, 1, "hit")
    for x in (-2300, 2180): conex(g, "end_flange", 470, x, 470, x+120, 0, 900, 8, "Uç flanşı" if x < 0 else "")
    y = c.part("marks", "akış okları", WHITE); y.py("flow_mark", chev(-2000, 760, 300, 420), -360, -290, note="Akış oku"); y.py("flow_mark", chev(500, 760, 300, 420), -360, -290)
    return c

def drums():
    c = Prop("drums", "Varil yığını", SMALL, "break")
    p = c.part("pallet", "ahşap palet", TAN); p.box("pallet", -1500, 1500, -700, 700, 90, 180, note="Palet")
    for y in (-600, 0, 500): p.box("pallet_leg", -1500, 1500, y, y+110, 0, 88)
    A = c.part("drums_a", "mavi variller", "#2E5E86"); B = c.part("drums_b", "turuncu variller", ORANGE); g = c.part("bands", "varil kuşakları", DARK)
    for i, (x, y, z, q) in enumerate(((-960, -330, 185, A), (0, -330, 185, B), (960, -330, 185, A), (-960, 370, 185, B), (0, 370, 185, A), (960, 370, 185, B), (-480, 0, 1130, B), (480, 0, 1130, A))): q.cyl("barrel", 310, z, z+920, 8, x, y, "Çelik varil" if i < 2 else "")
    for x, y, z in ((-960, -330, 600), (0, -330, 600), (960, -330, 600), (-480, 0, 1550)): g.cyl("barrel_band", 330, z, z+90, 8, x, y, "Varil kuşağı" if x == -960 else "")
    return c

def concblock():
    c = Prop("concblock", "Beton blok", SMALL, "break")
    for n, x, z, col in (("block_a", -1010, 0, CONC), ("block_b", 1010, 0, "#9D9A93"), ("block_c", 0, 1010, CONC)): c.part(n, "kilitli beton blok", col).taper("block", (x-1000, x+1000, -520, 520), z, (x-960, x+960, -470, 470), z+1000, "Kilitli beton blok")
    y = c.part("stripes", "ikaz şeritleri", YEL); k = c.part("stripe_board", "koyu ikaz bandı", INK); k.box("stripe_board", -1980, 1980, -560, -505, 330, 720, note="Koyu bant")
    for i in range(5): y.py("stripe", slant(-1880+i*760, 335, 715, 340, .6), -585, -555, note="Eğik sarı şerit" if i == 0 else "")
    h = c.part("loops", "kaldırma halkaları", RUST, steel=True)
    for x in (-500, 420): h.py("loop", ccw([(x-120, 2000), (x-120, 2270), (x+200, 2270), (x+200, 2000), (x+130, 2000), (x+130, 2200), (x-50, 2200), (x-50, 2000)]), -40, 40, note="Kaldırma halkası" if x < 0 else "")
    m = c.part("mark", "ok işareti", RED); m.py("mark", chev(-300, 1250, 520, 600), -530, -470, note="Yön oku")
    r = c.part("reflectors", "yansıtıcılar", AMBER)
    for x in (-900, 760): r.box("reflector", x, x+140, -540, -480, 1420, 1600, note="Turuncu yansıtıcı" if x < 0 else "")
    l = c.part("lamp", "uyarı lambası", AMBER); l.cyl("lamp", 150, 2305, 2560, 6, 0, 0, "Yanıp sönen lamba"); l2 = c.part("lamp_box", "lamba kutusu", INK); l2.box("lamp_box", -190, 190, -190, 190, 2012, 2300, note="Lamba kutusu"); c.move("lamp", ["lamp"], "pulse", (0, 0, 2430), (0, 0, 1), .25, 1.5)
    return c

def coil():
    c = Prop("coil", "Çelik bobin", SMALL, "topple"); Z = 1330
    s = c.part("saddle", "ahşap kızak", TAN); s.px("saddle", ccw([(-900, 0), (900, 0), (900, 320), (560, 170), (-560, 170), (-900, 320)]), -800, 800, note="Bobin yatağı")
    q = c.part("coil", "sarılı çelik", SILVER); r = c.part("coil_ring", "sarım izi", IRON); K = 12; A, B = ngon(1130, K, 0, Z), ngon(430, K, 0, Z); C, D = ngon(850, K, 0, Z), ngon(760, K, 0, Z)
    for i in range(K): j = (i+1) % K; q.px("coil", ccw([A[i], A[j], B[j], B[i]]), -700, 700, note="Rulo çelik sac" if i == 0 else "")
    for i in range(K): j = (i+1) % K; r.px("coil_ring", ccw([C[i], C[j], D[j], D[i]]), -716, 716, note="Sarım izi" if i == 0 else "")
    b = c.part("strap", "çelik çember", ORANGE, steel=True); b.box("strap", -110, 110, -330, 330, Z+1085, Z+1120, note="Çelik çember"); b.box("strap", -110, 110, -1130, -1085, Z-260, Z+260); b.box("strap", -110, 110, 1085, 1130, Z-260, Z+260)
    w = c.part("tag", "etiket", YEL); w.box("tag", 180, 560, -1125, -1085, Z-180, Z+180, note="Sarı etiket")
    return c

def stairtower():
    c = Prop("stairtower", "Merdiven kulesi", SMALL, "break"); H = 8400
    f = c.part("foot", "beton taban", CONC2); f.box("foot", -1700, 1700, -1100, 1100, 0, 250, note="Beton taban"); p = c.part("posts", "çelik dikmeler", ORANGE, steel=True)
    for x in (-1500, 1500):
        for y in (-900, 900): p.box("post", x-90, x+90, y-90, y+90, 255, H, note="Dikme" if x < 0 and y < 0 else "")
    d = c.part("landings", "sahanlıklar", IRON, steel=True)
    for i, z in enumerate((2900, 5600, H+5)): x = 1 if i % 2 == 0 else -1; d.box("landing", *((-1600, 1600) if i == 2 else sorted((x*560, x*1405))), -805, 805, z, z+110, note="Sahanlık" if i == 0 else "")
    t = c.part("flights", "merdiven kolları", STEEL, steel=True)
    for i, (x0, z0, x1, z1) in enumerate(((-1380, 260, 700, 2890), (700, 3015, -700, 5590), (-700, 5715, 1000, 8395))): t.py("flight", ccw([(x0-260, z0), (x0+260, z0), (x1+260, z1), (x1-260, z1)]), (-780, 60, -780)[i], (-60, 780, -60)[i], note="Merdiven kolu" if i == 0 else "")
    k = c.part("braces", "arka çaprazlar", DARK, steel=True); zig(k, "py", "brace", -1400, 1400, 400, H-100, 4, 130, 860, 940, "Arka çapraz")
    y = c.part("rails", "sarı korkuluk", YEL, steel=True)
    for q in (-900, 900): y.box("rail", -1500, 1500, q-40, q+40, H+1020, H+1100, note="Korkuluk" if q < 0 else "")
    for x in (-1500, 1500): y.box("rail", x-40, x+40, -858, 858, H+1022, H+1098); [y.box("rail_post", x-40, x+40, s*900-40, s*900+40, H+117, H+1018) for s in (-1, 1)]
    a = c.part("lamp", "tepe lambası", AMBER); a.box("lamp", -170, 170, -170, 170, H+820, H+1160, note="Tepe lambası"); a2 = c.part("lamp_post", "lamba direği", DARK, steel=True); a2.box("lamp_post", -50, 50, -50, 50, H+117, H+816, note="Lamba direği"); c.move("lamp", ["lamp"], "pulse", (0, 0, H+990), (0, 0, 1), .2, 1.2)
    return c

def warnlamp():
    c = Prop("warnlamp", "İkaz lambası", SMALL, "topple")
    f = c.part("foot", "beton kaide", CONC2); f.taper("foot", (-480, 480, -480, 480), 0, (-380, 380, -380, 380), 600, "Beton kaide"); p = c.part("post", "çelik direk", DARK, steel=True); p.cyl("post", 110, 605, 3900, 8, note="Çelik direk"); y = c.part("bands", "sarı bantlar", YEL)
    for z in (900, 1500, 2100): y.cyl("band", 135, z, z+300, 8, note="Sarı bant" if z == 900 else "")
    for i, (n, col) in enumerate((("green", "#2FB36A"), ("amber", AMBER), ("red", "#FF3B2A"))): z = 3905+i*430; q = c.part("light_"+n, "ışık katı", col); q.cyl("light", 270, z, z+370, 8, note="Işık katı"); c.move("light_"+n, ["light_"+n], "pulse", (0, 0, z+185), (0, 0, 1), .14, .7+i*.4)
    k = c.part("collars", "ara bilezikler", INK)
    for z in (4277, 4707, 5137): k.cyl("collar", 230, z, z+56, 8, note="Ara bilezik" if z == 4277 else "")
    h = c.part("horn", "siren", ORANGE); h.loft("horn", "xz(120)", ngon(90, 6, 0, 3300), "xz(620)", ngon(300, 6, 0, 3300), note="Siren hunisi"); b = c.part("button_box", "acil durdurma kutusu", YEL); b.box("button_box", -240, 240, -330, -115, 2450, 2950, note="Acil durdurma kutusu"); r = c.part("button", "kırmızı düğme", RED); r.py("button", ngon(130, 8, 0, 2700), -400, -332, note="Kırmızı düğme")
    return c

ALL = [chimney, pipebridge, cooling, hall, refinery, gassphere, silo, conveyor, transformer, boiler, valves, drums, concblock, coil, stairtower, warnlamp]
PLACES = {"chimney": (0, 0), "pipebridge": (-26000, 0), "cooling": (20000, 2000), "hall": (52000, 0), "refinery": (-49000, 0),
          "gassphere": (-49000, -17000), "silo": (-36000, -17000), "conveyor": (-19000, -17000), "transformer": (0, -17000), "boiler": (12500, -17000),
          "valves": (22000, -17000), "drums": (27500, -17000), "concblock": (32500, -17000), "coil": (37000, -17000), "stairtower": (41500, -17000), "warnlamp": (45500, -17000)}
if __name__ == "__main__": main(ALL, "Sanayi çevresi", PLACES)
