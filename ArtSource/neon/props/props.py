"""Neon Gece çevresi: ışıklı merkezde gece sokak pisti. mm; üst +Z, yola bakan yüz -Y, taban z = 0. Yazı ve gerçek marka yok; panolar yalnız geometrik.
Yağmurlu Metropol'den farkı: cam kule, beyaz iskelet ve ıslak beton yok; koyu, köşeli kütleler ve onları çizen ince düz ışık şeritleri var.
Kırılan modellerde her kütle ayrı katıdır (aralarında 5 mm). Patlayanlar sivil donanım: sokak trafosu ve soğutma sıvısı tankı."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
NIGHT, SLATE, PLUM, STEEL, INK, CONC = "#2C3150", "#424A70", "#3A2F5E", "#8C97B4", "#191C2B", "#6F7793"
AQUA, MAG, VIO, LIME, AMBER, RED, WHITE, ICE = "#2BF5FF", "#FF2E97", "#8A4DFF", "#B8F01E", "#FFB020", "#FF2D3D", "#EDF1FA", "#BFE9FF"
MEDIUM = 800

def ccw(p): return p if sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))) > 0 else p[::-1]
def zig(p, face, n, u0, u1, v0, v1, k, w, lo, hi, note="", along="v"):
    """Kafes örgüsü: tek katı zikzak şerit. along='v' yukarı, 'u' yana ilerler."""
    a, b, m, M = (v0, v1, u0, u1) if along == "v" else (u0, u1, v0, v1); t = (b-a)/k; e = w*(M-m)/2/(t+w)
    L = [((m+e, M-e)[i % 2], a+i*t) for i in range(k+1)]; Q = [(q+e, h) for q, h in L]+[(q-e, h) for q, h in reversed(L)]
    if along == "u": Q = [(t, q) for q, t in Q]
    getattr(p, face)(n, ccw(Q), lo, hi, note=note)
def slant(x, z0, z1, w, k=.45): d = (z1-z0)*k; return [(x, z0), (x+w, z0), (x+w+d, z1), (x+d, z1)]
def chev(x, z0, h, w, s=1):
    """Yön oku; s = -1 sola bakar."""
    q = [(0, 0), (w*.5, 0), (w, h/2), (w*.5, h), (0, h), (w*.5, h/2)]; return ccw([(x+s*u, z0+v) for u, v in q])
def beam(p, face, n, a, b, w, lo, hi, note=""):
    """İki nokta arasında eğik düz çubuk (cephe düzleminde)."""
    L = math.hypot(b[0]-a[0], b[1]-a[1]); u, v = -(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2
    getattr(p, face)(n, ccw([(round(x), round(z)) for x, z in ((a[0]+u, a[1]+v), (b[0]+u, b[1]+v), (b[0]-u, b[1]-v), (a[0]-u, a[1]-v))]), lo, hi, note=note)
def cham(w, d, c): return [(-w+c, -d), (w-c, -d), (w, -d+c), (w, d-c), (w-c, d), (-w+c, d), (-w, d-c), (-w, -d+c)]

def outline(pts, w):
    """Açık çizgiyi (nokta listesi) w kalınlığında kapalı çokgene çevirir: ışık çerçeveleri ve kemer halkaları için."""
    N = []
    for a, b in zip(pts, pts[1:]): L = math.hypot(b[0]-a[0], b[1]-a[1]); N.append((-(b[1]-a[1])/L, (b[0]-a[0])/L))
    out = []
    for i, p in enumerate(pts):
        n = N[max(i-1, 0)], N[min(i, len(N)-1)]; m = (n[0][0]+n[1][0], n[0][1]+n[1][1]); k = 2/(m[0]**2+m[1]**2)
        out.append((round(p[0]+m[0]*k*w), round(p[1]+m[1]*k*w)))
    return ccw(list(pts)+out[::-1])

# ---------- işaret ve kemer
def neontower():
    c = Prop("neontower", "Işık şeritli ikiz kule", HERO, "topple")
    b = c.part("podium", "koyu kaide", SLATE); b.pz("podium", cham(7000, 5600, 1600), 0, 900, note="Koyu kaide"); b.pz("canopy", cham(6600, 5200, 1500), 4300, 4900, note="Giriş saçağı")
    y = c.part("lobby", "ışıklı lobi", ICE); y.pz("lobby", cham(5200, 3900, 1100), 905, 4295, note="Işıklı lobi"); q = c.part("lobby_fins", "lobi dikmeleri", INK, steel=True)
    for x in (-5400, -2700, 2700, 5400): q.box("lobby_fin", x-150, x+150, -4600, 4600, 905, 4295, note="Lobi dikmesi" if x < -5000 else "")
    e = c.part("podium_line", "kaide ışığı", MAG); e.pz("podium_line", cham(6680, 5280, 1530), 4480, 4640, note="Saçak ışık çizgisi")
    A = c.part("blade_a", "yüksek kanat", NIGHT); B = c.part("blade_b", "alçak kanat", PLUM); G = c.part("grooves", "mekanik kat kuşakları", INK)
    S = c.part("strips_a", "camgöbeği dikey şeritler", AQUA); M = c.part("strips_b", "macenta dikey şeritler", MAG); W = c.part("lit", "ışığı yanan katlar", AMBER); F = c.part("fins", "düşey güneş kırıcılar", SLATE)
    def foot(s, w0, w1, d, k): return ccw([(s*w0, -d), (s*(w1-k), -d), (s*w1, -d+k), (s*w1, d-k), (s*(w1-k), d), (s*w0, d)])
    H = (4905, 15400, 16100, 26600, 27300, 38200)
    for i in range(3):
        z0, z1 = H[2*i], H[2*i+1]; d, w = 4300-i*350, 5700-i*400; K = 1500
        A.pz("blade_a", foot(-1, 900, w, d, K), z0, z1, note="Yüksek kanat bölümü" if i == 0 else "")
        if i < 2: G.pz("belt_a", foot(-1, 1100, w-350, d-350, K), z1+5, H[2*i+2]-5, note="Mekanik kat kuşağı" if i == 0 else "")
        z2 = min(z1, 31200); w += 300; B.pz("blade_b", foot(1, 900, w, d-500, K), z0, z2, note="Alçak kanat bölümü" if i == 0 else "")
        if i < 2: G.pz("belt_b", foot(1, 1100, w-350, d-850, K), z1+5, H[2*i+2]-5)
        for s in (-1, 1):
            for x in (-(w-300-K), -1150): S.box("strip_a", x-85, x+85, *sorted((s*(d-60), s*(d+110))), z0+150, z1-150, note="Dikey ışık şeridi" if i == 0 and s < 0 and x < -2000 else "")
            for x in (1150, w-K): M.box("strip_b", x-85, x+85, *sorted((s*(d-560), s*(d-390))), z0+150, z2-150, note="Dikey ışık şeridi" if i == 0 and s < 0 and x < 2000 else "")
            for j in range(3): x = -(1900+j*(w-300-K-1600)/3); F.box("fin_a", x-110, x+110, *sorted((s*(d-60), s*(d+70))), z0+300, z1-300, note="Düşey güneş kırıcı" if i == 0 and s < 0 and j == 0 else "")
            for j in range(2): x = 2100+j*1150; F.box("fin_b", x-110, x+110, *sorted((s*(d-560), s*(d-430))), z0+300, z2-300)
        for z, x0, x1 in ((z0+2300, -3900, -1600), (z0+5200, -3000, -1400), (z0+8300, -4000, -2500)): W.box("lit_office", x0+i*300, x1, -d-40, d+40, z, z+650, note="Işığı yanan ofis katı" if i == 0 and z < 8000 else "")
        for z, x0, x1 in ((z0+1200, 1500, 3300), (z0+3300, 2300, 4000)): W.box("lit_office", x0, x1-i*250, -d+460, d-460, z, z+650)
    for i in range(3):   # yan yüzler
        z0, z1 = H[2*i], H[2*i+1]; w, d = 5700-i*400, 4300-i*350; z2 = min(z1, 31200)
        for y in (-d+1650, d-1650): S.box("strip_side", -w-90, -w+60, y-85, y+85, z0+150, z1-150, note="Yan ışık şeridi" if i == 0 and y < 0 else ""); yb = y*(d-2200)/(d-1650); M.box("strip_side", w+240, w+390, yb-85, yb+85, z0+150, z2-150)
        for y in (-800, 0, 800): F.box("fin_side", -w-60, -w+60, y-100, y+100, z0+300, z1-300, note="Yan güneş kırıcı" if i == 0 and y < 0 else ""); F.box("fin_side", w+240, w+360, y-100, y+100, z0+300, z2-300)
        for z, y0, y1 in ((z0+1700, -1800, 300), (z0+4100, -300, 1700)): W.box("lit_side", -w-40, -w+60, y0, y1, z, z+650, note="Yan yüzde ışıklı ofis" if i == 0 and y0 < -1000 else ""); W.box("lit_side", w+240, w+340, max(-y1, -1500), min(-y0, 1500), z-900, z-250)
    N = c.part("spine", "ortadaki asansör omurgası", INK); N.box("spine", -895, 895, -2300, 2300, 4905, 35200, note="Asansör omurgası")
    R = c.part("rail_light", "omurga ışık rayları", ICE); R.box("rail", -640, -560, -2400, 2400, 5100, 34900, note="Işıklı ray"); R.box("rail", 560, 640, -2400, 2400, 5100, 34900)
    for i, (n, y0, a, sp) in enumerate((("lift_front", -2950, 8200, .035), ("lift_back", 2310, 6400, .05))):
        l = c.part(n, "panoramik asansör", WHITE); l.box("car", -480, 480, y0, y0+640, 17800, 20400, note="Panoramik asansör kabini"); c.move(n, [n], "slide", (0, y0+320, 19100), (0, 0, 1), a, sp)
    T = c.part("crown", "eğik taç", SLATE); T.py("crown_a", ccw([(-4900, 38205), (-900, 38205), (-900, 42800), (-4900, 39300)]), -3500, 3500, note="Eğik kesilmiş taç"); T.py("crown_b", ccw([(900, 31205), (5200, 31205), (5200, 32000), (900, 34300)]), -3000, 3000, note="Alçak kanadın tacı")
    C = c.part("crown_line", "taç ışık çizgisi", AQUA); D = c.part("crown_line_b", "macenta taç çizgisi", MAG)
    for s in (-1, 1): beam(C, "py", "crown_line", (-4850, 39100), (-950, 42510), 170, *sorted((s*3460, s*3600)), "Taçta eğik ışık çizgisi" if s < 0 else ""); beam(D, "py", "crown_line", (950, 34030), (5150, 31840), 170, *sorted((s*2960, s*3100)), "Taçta eğik ışık çizgisi" if s < 0 else "")
    P = c.part("mast", "anten direği", STEEL, steel=True); P.box("mast_foot", -2100, -1300, -400, 400, 41000, 42900, note="Anten kaidesi"); P.box("mast", -1800, -1600, -100, 100, 42905, 47800, note="Anten direği")
    r = c.part("rings", "dönen ışık çerçevesi", LIME)
    for z, w in ((43700, 900), (45100, 650)): r.pz("ring_bar", [(-1700-w, -70), (-1805, -70), (-1805, 70), (-1700-w, 70)], z, z+140, note="Dönen ışık kolu" if w > 800 else ""); r.pz("ring_bar", [(-1595, -70), (-1700+w, -70), (-1700+w, 70), (-1595, 70)], z, z+140)
    c.move("rings", ["rings"], "spin", (-1700, 0, 44500), (0, 0, 1), 40)
    a = c.part("beacon", "ikaz ışığı", RED); a.cyl("beacon", 260, 47805, 48300, 6, -1700, 0, "Tepe ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (-1700, 0, 48050), (0, 0, 1), .25, 1); return c

def lightgate():
    """Yol üstü ışık kapısı: iç açıklık 14,8 m × 7,9 m, 6,5 m yükseklikte 14,2 m; art arda üç köşeli halka."""
    c = Prop("lightgate", "Işık kapısı", HERO, "break"); X0, Z0 = 7400, 7900
    for i, (y, g, col, li, nm) in enumerate(((-3200, 0, NIGHT, AQUA, "ön"), (0, 700, PLUM, VIO, "orta"), (3200, 1400, NIGHT, MAG, "arka"))):
        x, z = X0+g, Z0+g; k = 1700
        f = c.part(f"ring_{i}", f"{nm} halka", col)
        for s in (-1, 1):
            f.py("leg", ccw([(s*x, 705), (s*(x+900), 705), (s*(x+700), z-k-5), (s*x, z-k-5)]), y-420, y+420, note=f"Halkanın {nm} ayağı" if s < 0 else "")
            f.py("knee", ccw([(s*x, z-k), (s*(x+700), z-k), (s*(x-k+350), z+700), (s*(x-k), z)]), y-420, y+420, note="Köşe parçası" if s < 0 else "")
        for j in range(3): a = -(x-k)+j*2*(x-k)/3; b = a+2*(x-k)/3; f.py("lintel", [(round(a)+3, z), (round(b)-3, z), (round(b)-3+(345 if j == 2 else 0), z+700), (round(a)+3-(345 if j == 0 else 0), z+700)], y-420, y+420, note="Üst kiriş bölümü" if j == 0 else "")
        l = c.part(f"line_{i}", f"{nm} halkanın ışık çizgisi", li)
        P = [(-x-160, 900), (-x-160, z-k+60), (-(x-k)-60, z+165), (x-k+60, z+165), (x+160, z-k+60), (x+160, 900)]
        for s in (-1, 1): l.py("light_line", outline(P, 130), *sorted((y+s*400, y+s*480)), note="Halkayı izleyen ince ışık" if s < 0 else "")
    b = c.part("footings", "ayak pabuçları", CONC)
    for s in (-1, 1): b.pz("footing", ccw([(s*7300, -4100), (s*8700, -4100), (s*10000, 3000), (s*10000, 4100), (s*7300, 4100)]), 0, 700, note="Ortak ayak pabucu" if s < 0 else "")
    t = c.part("ties", "halka bağları", STEEL, steel=True)
    for x in (-4300, 0, 4300):
        for y0, z0 in ((-2775, Z0+350), (425, Z0+1050)): beam(t, "px", "tie", (y0, z0), (y0+2350, z0+700), 180, x-90, x+90, "Halkaları bağlayan boru" if x < 0 and y0 < 0 else "")
    p = c.part("board", "yön panosu", INK); p.box("board", -3600, 3600, -3820, -3640, 8700, 10600, note="Yön panosu"); q = c.part("board_posts", "pano ayakları", STEEL, steel=True)
    for x in (-2600, 2600): q.box("board_post", x-90, x+90, -3630, -3450, 8610, 10300, note="Pano ayağı" if x < 0 else "")
    v = c.part("chevrons", "akan oklar", LIME)
    for x in (-3000, -1700, -400, 900, 2200): v.py("chevron", chev(x, 9050, 1200, 800), -3860, -3818, note="Işıklı yön oku" if x == -3000 else "")
    c.move("chevrons", ["chevrons"], "pulse", (0, -3840, 9650), (0, 0, 1), .06, 1.6)
    d = c.part("caps", "ayak ikaz blokları", AMBER)
    for s in (-1, 1): d.box("cap_mark", *sorted((s*7450, s*8300)), -4140, -4098, 180, 520, note="Ayakta ikaz bloğu" if s < 0 else "")
    return c

# ---------- büyük
def skyway():
    c = Prop("skyway", "Yükseltilmiş çevre yolu", BIG, "break"); L = 2900
    p = c.part("piers", "Y ayaklar", CONC)
    for x in (-4350, 4350):
        p.box("footing", x-1100, x+1100, -1500, 1500, 0, 500, note="Temel" if x < 0 else ""); p.taper("pier", (x-600, x+600, -900, 900), 505, (x-450, x+450, -700, 700), 3600, "Ayak gövdesi" if x < 0 else "")
        p.px("fork", [(-700, 3605), (700, 3605), (2700, 5400), (2700, 5900), (-2700, 5900), (-2700, 5400)], x-450, x+450, note="Y başlık" if x < 0 else "")
    for i in range(3):
        x = (i-1)*5800; d = c.part(f"deck_{i}", "yol tablası bölümü", (SLATE, NIGHT, SLATE)[i]); d.px("deck", [(-1900, 5905), (1900, 5905), (3700, 6700), (3700, 7050), (-3700, 7050), (-3700, 6700)], x-L+5, x+L-5, note="Kutu kesitli tabla")
        r = c.part(f"wall_{i}", "yol korkuluğu", (WHITE, CONC, WHITE)[i])
        for s in (-1, 1): r.px("wall", ccw([(s*3700, 7055), (s*3250, 7055), (s*3420, 7900), (s*3620, 7900)]), x-L+5, x+L-5, note="Beton korkuluk" if s < 0 else "")
    g = c.part("edge_front", "kenar ışığı", AQUA); g.box("edge_line", -8650, 8650, -3790, -3705, 6820, 6950, note="Tabla kenarında ışık"); h = c.part("edge_back", "arka kenar ışığı", MAG); h.box("edge_line", -8650, 8650, 3705, 3790, 6820, 6950, note="Arka kenar ışığı")
    u = c.part("under", "ayak ışıkları", VIO)
    for x in (-4350, 4350): u.box("pier_line", x-60, x+60, -960, 960, 700, 3400, note="Ayakta dikey ışık" if x < 0 else "")
    a = c.part("mast", "çevre yolu lamba direkleri", STEEL, steel=True)
    for x in (-5800, 0, 5800): a.box("lamp_post", x-80, x+80, 3420, 3580, 7905, 11400, note="Lamba direği" if x < 0 else ""); a.box("lamp_arm", x-70, x+70, 1300, 3580, 11405, 11540, note="Lamba kolu" if x < 0 else "")
    w = c.part("lamps", "lambalar", ICE)
    for x in (-5800, 0, 5800): w.box("lamp", x-160, x+160, 1300, 2700, 11310, 11400, note="Işıklı lamba" if x < 0 else "")
    s = c.part("sign", "yol panosu", INK); s.box("sign", -2700, 2700, -3640, -3480, 7910, 9900, note="Yol panosu"); m = c.part("sign_marks", "pano okları", LIME)
    for x in (-2200, -900, 400, 1500): m.py("sign_chevron", chev(x, 8250, 1300, 800), -3680, -3638, note="Yön oku" if x < -2000 else "")
    c.move("sign_marks", ["sign_marks"], "slide", (0, -3660, 8900), (1, 0, 0), 160, .8); return c

def billboard():
    c = Prop("billboard", "Dev ışıklı pano", BIG, "topple")
    b = c.part("footing", "beton temel", CONC); b.pz("footing", cham(2600, 1500, 500), 0, 600, note="Beton temel")
    p = c.part("mast", "V direk", SLATE, steel=True)
    for s in (-1, 1): p.py("mast_leg", ccw([(s*250, 605), (s*1000, 605), (s*3600, 5195), (s*2900, 5195)]), -350, 350, note="V direğin kolu" if s < 0 else "")
    p.box("mast_beam", -4300, 4300, -350, 350, 5200, 5700, note="Alt taşıyıcı kiriş")
    f = c.part("housing", "pano kasası", NIGHT); f.py("housing", ccw([(-6000, 5705), (5200, 5705), (6000, 6500), (6000, 12200), (-5200, 12200), (-6000, 11400)]), -550, 450, note="Köşeleri kesik pano kasası")
    k = c.part("screen", "koyu ekran", INK); k.py("screen", ccw([(-5700, 6000), (5080, 6000), (5700, 6620), (5700, 11900), (-5080, 11900), (-5700, 11280)]), -610, -552, note="Koyu ekran")
    e = c.part("rim", "ekran çerçeve ışığı", AQUA); R = [(-5850, 5850), (5140, 5850), (5850, 6560), (5850, 12050), (-5140, 12050), (-5850, 11340)]
    e.py("rim_low", outline([R[5], R[0], R[1], R[2]], 90), -640, -545, note="Alt ışık çerçevesi"); e.py("rim_high", outline([R[2], R[3], R[4], R[5]], 90), -640, -545, note="Üst ışık çerçevesi")
    # soyut yarış grafiği: ufka daralan pist, güneş yerine üç eğik dilim
    m = c.part("graphic_mag", "macenta grafik", MAG)
    for x, w in ((-4700, 900), (-3300, 620), (-2250, 380)): m.py("slice", slant(x, 6900, 11100, w, .42), -660, -605, note="Eğik grafik dilimi" if x < -4000 else "")
    a = c.part("graphic_aqua", "camgöbeği grafik", AQUA); a.py("wedge", ccw([(1000, 6400), (5200, 6400), (3300, 9200)]), -660, -605, note="Ufka daralan pist kaması"); a.py("wedge", ccw([(3700, 9150), (5250, 6900), (5250, 9150)]), -660, -605)
    l = c.part("graphic_lime", "akan oklar", LIME)
    for x in (1000, 2300, 3600): l.py("chevron", chev(x, 9750, 1500, 1000), -665, -605, note="Akan ok" if x == 1000 else "")
    c.move("chevrons", ["graphic_lime"], "slide", (0, -630, 10500), (1, 0, 0), 330, .6); c.move("slices", ["graphic_mag"], "pulse", (-2600, -630, 9000), (0, 0, 1), .05, .5)
    w = c.part("catwalk", "bakım yolu", STEEL, steel=True); w.box("catwalk", -5200, 5200, -1500, -560, 5300, 5380, note="Bakım yolu"); w.box("rail", -5200, 5200, -1500, -1450, 5830, 5880, note="Korkuluk")
    for x in (-5150, 0, 5150): w.box("rail_post", x-30, x+30, -1500, -1450, 5385, 5825, note="Korkuluk dikmesi" if x < 0 else "")
    h = c.part("floods", "alt projektörler", ICE)
    for x in (-3900, -1300, 1300, 3900): h.box("flood", x-300, x+300, -1880, -1560, 5290, 5480, note="Pano projektörü" if x < -3000 else "")
    r = c.part("rear", "arka soğutma kutuları", SLATE)
    for x in (-3600, 0, 3600): r.box("rear_unit", x-1100, x+1100, 455, 1000, 7000, 10800, note="Arka soğutma kutusu" if x < 0 else "")
    v = c.part("rear_line", "arka ışık çizgileri", MAG)
    for x in (-3600, 0, 3600): v.box("rear_line", x-1000, x+1000, 1002, 1050, 8800, 8920, note="Arka ışık çizgisi" if x < 0 else "")
    return c

def datacentre():
    c = Prop("datacentre", "Veri merkezi", BIG, "solid")
    b = c.part("plinth", "beton taban", CONC); b.box("plinth", -7600, 7600, -4200, 4200, 0, 500, note="Beton taban")
    h = c.part("halls", "sunucu salonları", NIGHT)
    for x, z in ((-5000, 8200), (0, 7200), (5000, 8200)): h.box("hall", x-2350, x+2350, -3900, 3900, 505, z, note="Sunucu salonu" if x < 0 else "")
    n = c.part("necks", "ara koridorlar", INK)
    for x in (-2500, 2500): n.box("neck", x-145, x+145, -3500, 3500, 505, 6900, note="Ara koridor" if x < 0 else "")
    f = c.part("fins", "cephe kanatları", SLATE)
    for x in (-6900, -5950, -4050, -3100, -1500, 1500, 3100, 4050, 5950, 6900): f.box("fin", x-90, x+90, -4180, 4180, 900, 7000, note="Dikey cephe kanadı" if x < -6500 else "")
    r = c.part("rack_lines", "sunucu ışıkları", AQUA)
    for x, w in ((-5000, 700), (5000, 700)):
        for i in range(5): z = 1700+i*1150; r.box("rack_line", x-w, x+w, -3960, 3960, z, z+110, note="Raf ışığı" if x < 0 and i == 0 else "")
    v = c.part("rack_violet", "mor durum ışıkları", VIO)
    for i in range(4): v.box("status_line", -1200, 1200, -3960, 3960, 3700+i*800, 3810+i*800, note="Durum ışığı" if i == 0 else "")
    d = c.part("door", "giriş", ICE); d.box("door", -1000, 1000, -3990, -3905, 700, 2900, note="Işıklı giriş"); k = c.part("door_frame", "giriş saçağı", INK); k.px("door_roof", ccw([(-3905, 3050), (-5200, 3250), (-5200, 3400), (-3905, 3400)]), -1500, 1500, note="Giriş saçağı"); k.box("door_split", -50, 50, -4030, -3992, 700, 2900, note="Kapı kaydı")
    u = c.part("chillers", "çatı soğutucuları", STEEL); q = c.part("shrouds", "fan yuvaları", INK)
    for i, (x, z) in enumerate(((-5000, 8205), (0, 7205), (5000, 8205))):
        u.box("chiller", x-1700, x+1700, -2700, 2700, z, z+1200, note="Çatı soğutucusu" if i == 0 else "")
        for j, y in enumerate((-1300, 1300)):
            q.cyl("shroud", 1050, z+1205, z+1400, 8, x, y, "Fan yuvası" if i+j == 0 else ""); a = c.part(f"fan_{i}{j}", "soğutma fanı", WHITE); a.box("fan_arm", x-900, x+900, y-150, y+150, z+1405, z+1465, note="Fan kanadı"); a.box("fan_arm", x-150, x+150, y-900, y+900, z+1470, z+1530); c.move(f"fan_{i}{j}", [f"fan_{i}{j}"], "spin", (x, y, z+1465), (0, 0, 1), 260 if j else -300)
    e = c.part("edge", "çatı ışık çizgisi", MAG)
    for x in (-5000, 5000): e.box("edge_line", x-2400, x+2400, -3950, 3950, 7800, 7930, note="Çatı kenarı ışığı" if x < 0 else "")
    p = c.part("pipes", "soğutma boruları", AMBER, steel=True)
    for y in (2300, 2900): p.box("pipe", 7355, 7475, y, y+260, 505, 8000, note="Soğutma borusu" if y < 2500 else "")
    return c

def parkingtower():
    c = Prop("parkingtower", "Otomatik otopark kulesi", BIG, "break")
    b = c.part("slab", "zemin", CONC); b.box("slab", -5200, 5200, -3100, 3100, 0, 350, note="Beton zemin")
    f = c.part("columns", "çelik kolonlar", SLATE, steel=True)
    for x in (-5000, -1700, 1700, 5000):
        for y in (-2750, 2750): f.box("column", x-150, x+150, y-150, y+150, 355, 15600, note="Çelik kolon" if x < -4000 and y < 0 else "")
    t = c.part("trays", "araç tepsileri", STEEL, steel=True); g = c.part("tray_line", "tepsi ışıkları", AQUA); cars = ((-1, 0, "#C7362B"), (-1, 2, "#D9B21A"), (-1, 3, "#3C62D8"), (1, 1, "#D5DAE6"), (1, 2, "#2E9E6B"), (1, 4, "#D9642A"))
    for i in range(5):
        z = 3000+i*2450
        for s in (-1, 1): t.box("tray", *sorted((s*1855, s*4845)), -2590, 2590, z, z+170, note="Araç tepsisi" if i == 0 and s < 0 else ""); g.box("tray_line", *sorted((s*1855, s*4845)), -2650, -2595, z+40, z+130, note="Tepsi ışık çizgisi" if i == 0 and s < 0 else "")
    for n, (s, i, col) in enumerate(cars):
        z = 3175+i*2450; x = s*3350; q = c.part(f"car_{n}", "bekleyen yarış aracı", col); q.px("car", [(-2050, z+150), (2000, z+150), (2050, z+800), (1000, z+870), (450, z+1230), (-350, z+1230), (-1000, z+800), (-2050, z+560)], x-820, x+820, note="Bekleyen yarış aracı")
    k = c.part("lift_core", "asansör rayları", INK, steel=True)
    for x in (-1250, 1090): k.box("lift_rail", x, x+160, 900, 1200, 355, 15600, note="Asansör rayı" if x < 0 else "")
    l = c.part("lift", "araç asansörü", AMBER, steel=True); l.box("lift", -1080, 1080, -2500, 890, 7200, 7420, note="Araç asansörü"); l.box("lift_frame", -1080, 1080, 700, 890, 7425, 8400, note="Asansör çerçevesi"); m = c.part("lift_car", "asansördeki araç", "#7A3FE0"); m.px("car", [(-2300, 7570), (800, 7570), (690, 8300), (0, 8340), (-350, 8640), (-900, 8640), (-1400, 8240), (-2300, 7980)], -820, 820, note="Asansördeki yarış aracı")
    c.move("lift", ["lift", "lift_car"], "slide", (0, -800, 7600), (0, 0, 1), 4600, .06)
    o = c.part("back", "arka kaplama", NIGHT)
    for i in range(6): z = 700+i*2450; o.box("back_panel", -5150, 5150, 2905, 3050, z, z+1500, note="Arka kaplama bandı" if i == 0 else "")
    d = c.part("braces", "yan çaprazlar", INK, steel=True)
    for x in (-5000, 5000):
        for i in range(3): a, b = 500+i*5000, 5400+i*5000; beam(d, "px", "brace", (-2590, (a, b)[i % 2]), (2590, (b, a)[i % 2]), 170, x-60, x+60, "Yan çapraz" if x < 0 and i == 0 else "")
    y = c.part("gate", "giriş kapısı", AMBER)
    for z in (700, 1200, 1700): y.box("gate_bar", -1500, 1500, -2830, -2740, z, z+160, note="Giriş kapısı çubuğu" if z == 700 else "")
    r = c.part("roof", "çatı makine dairesi", NIGHT); r.box("roof", -5300, 5300, -3000, 3000, 15605, 16100, note="Çatı tablası"); r.py("machine_room", ccw([(-1900, 16105), (1900, 16105), (1500, 18000), (-1900, 18000)]), -1800, 1800, note="Makine dairesi")
    e = c.part("edge", "çatı ışık çizgisi", MAG); e.box("edge_line", -5360, 5360, -3060, 3060, 15780, 15920, note="Çatı ışık çizgisi")
    s = c.part("sign", "park işareti", INK); s.box("sign", -5650, -5310, -3000, -1100, 9000, 15300, note="Dikey işaret kutusu"); a = c.part("sign_mark", "dikey oklar", LIME)
    for z in (9500, 11000, 12500): a.px("up_mark", ccw([(-2800, z), (-2050, z+800), (-1300, z), (-1300, z+550), (-2050, z+1350), (-2800, z+550)]), -5700, -5645, note="Yukarı ok" if z < 10000 else "")
    return c

def racecontrol():
    c = Prop("racecontrol", "Yarış kontrol kulesi", BIG, "topple")
    b = c.part("block", "alt bina", SLATE); b.box("block", -5200, 3600, -2600, 2600, 0, 3600, note="Alt bina"); g = c.part("block_glass", "alt bina ışıkları", ICE); g.box("window_band", -4800, -1400, -2650, 2650, 1700, 2700, note="Işıklı pencere bandı"); g.box("window_band", 1700, 3200, -2650, 2650, 1700, 2700)
    e = c.part("block_line", "bina ışık çizgisi", MAG); e.box("block_line", -5260, 3660, -2660, 2660, 3150, 3270, note="Bina ışık çizgisi")
    s = c.part("shaft", "kule gövdesi", NIGHT); s.py("shaft", ccw([(-1300, 3605), (1500, 3605), (1100, 9995), (-900, 9995)]), -1300, 1300, note="Kule gövdesi")
    v = c.part("shaft_line", "dikey ışık", AQUA)
    for y in (-1370, 1305): v.box("shaft_line", 0, 160, y, y+65, 3900, 9800, note="Dikey ışık şeridi" if y < 0 else "")
    f = c.part("deck", "kontrol katı", SLATE); f.loft("deck", "xy(10000)", box2(-1700, 1900, -1500, 1500), "xy(10900)", box2(-3400, 3600, -2600, 2600), note="Genişleyen kat tabanı")
    q = c.part("control_glass", "kontrol odası camı", ICE); q.taper("control_glass", (-3100, 3300, -2350, 2350), 10905, (-3500, 3700, -2750, 2750), 12700, "Dışa eğik kontrol odası camı")
    m = c.part("mullions", "cam kayıtları", INK, steel=True)
    for x in (-2000, -700, 700, 2000): m.px("mullion", ccw([(-2440, 10910), (-2340, 10910), (-2740, 12695), (-2840, 12695)]), x+60, x+140, note="Cam kaydı" if x == -2000 else ""); m.px("mullion", ccw([(2440, 10910), (2340, 10910), (2740, 12695), (2840, 12695)]), x+60, x+140)
    r = c.part("roof", "çatı", NIGHT); r.pz("roof", cham(4200, 3200, 700), 12705, 13250, note="Geniş çatı"); l = c.part("roof_line", "çatı ışığı", LIME); l.pz("roof_line", cham(4260, 3260, 720), 12890, 13030, note="Çatı ışık çizgisi")
    t = c.part("mast", "anten direği", STEEL, steel=True); t.box("mast", 1500, 1700, -100, 100, 13255, 17600, note="Anten direği")
    for z, w in ((14800, 900), (15800, 700), (16700, 500)): t.box("aerial", 1600-w, 1600+w, -160, -105, z, z+70, note="Anten kolu" if w > 800 else "")
    k = c.part("weather", "rüzgâr ölçer", WHITE); k.box("wind_arm", -2300, -900, -60, 60, 14905, 14990, note="Rüzgâr ölçer kolu"); k.box("wind_arm", -1660, -1540, -700, 700, 14995, 15080); w = c.part("weather_post", "ölçüm direği", STEEL, steel=True); w.box("weather_post", -1660, -1540, -60, 60, 13255, 14900, note="Ölçüm direği"); c.move("weather", ["weather"], "spin", (-1600, 0, 14990), (0, 0, 1), 150)
    a = c.part("signal", "yarış ışıkları panosu", INK); a.box("signal_board", -3000, 3200, -3150, -2800, 8700, 9900, note="Yarış ışıkları panosu"); d = c.part("signal_arms", "pano kolları", STEEL, steel=True)
    for x in (-900, 900): d.box("signal_arm", x-80, x+80, -2795, -1000, 9100, 9400, note="Pano kolu" if x < 0 else "")
    z = c.part("signal_lights", "beş yarış ışığı", RED)
    for i in range(5): z.box("signal_light", -2700+i*1160, -1840+i*1160, -3195, -3148, 8950, 9650, note="Yarış ışığı" if i == 0 else "")
    c.move("signal_lights", ["signal_lights"], "pulse", (100, -3170, 9300), (0, 0, 1), .06, .8); return c

# ---------- orta
def lighttruss():
    c = Prop("lighttruss", "Projektör kafesi", MEDIUM, "topple")
    b = c.part("ballast", "beton ağırlık", CONC); b.box("ballast", -1100, 1100, -1100, 1100, 0, 650, note="Beton ağırlık"); s = c.part("ballast_line", "ağırlık şeridi", AMBER); s.box("ballast_line", -1130, 1130, -1130, 1130, 300, 420, note="Uyarı şeridi")
    m = c.part("mast", "kafes direk", STEEL, steel=True)
    for x in (-420, 420):
        for y in (-420, 420): m.box("mast_leg", x-60, x+60, y-60, y+60, 655, 9400, note="Kafes dikmesi" if x < 0 and y < 0 else "")
    for q in (-1, 1): zig(m, "py", "lace", -355, 355, 800, 9300, 8, 80, q*420-25, q*420+25, "Kafes örgüsü" if q < 0 else ""); zig(m, "px", "lace", -355, 355, 800, 9300, 8, 80, q*420-25, q*420+25)
    h = c.part("head", "projektör çerçevesi", NIGHT, steel=True); h.box("head_beam", -2700, 2700, -200, 200, 9405, 9700, note="Taşıyıcı kiriş"); h.box("head_beam", -2700, 2700, -200, 200, 11300, 11550)
    for x in (-2600, 0, 2600): h.box("head_post", x-90, x+90, -120, 120, 9705, 11295, note="Çerçeve dikmesi" if x < 0 else "")
    l = c.part("lamps", "projektörler", WHITE); d = c.part("housings", "projektör kasaları", INK)
    for z in (9850, 10650):
        for x in (-1900, -700, 700, 1900): d.box("housing", x-460, x+460, -520, -205, z, z+600, note="Projektör kasası" if x < -1000 and z < 10000 else ""); l.box("lamp", x-400, x+400, -580, -522, z+60, z+540, note="Işık yüzü" if x < -1000 and z < 10000 else "")
    e = c.part("edge", "kafes ışık çizgisi", AQUA); e.box("edge_line", -60, 60, -500, -450, 900, 9200, note="Direkte dikey ışık"); return c

def chargepit():
    c = Prop("chargepit", "Hızlı şarj piti", MEDIUM, "break")
    b = c.part("pad", "beton platform", CONC); b.box("pad", -3600, 3600, -1700, 1700, 0, 180, note="Beton platform")
    p = c.part("posts", "saçak ayakları", SLATE, steel=True)
    for x in (-2900, 2900): p.px("post", ccw([(900, 185), (1350, 185), (1150, 3995), (650, 3995)]), x-130, x+130, note="Eğik saçak ayağı" if x < 0 else "")
    r = c.part("roof", "saçak", NIGHT); r.px("roof", ccw([(-2100, 4500), (-2100, 4640), (1500, 4300), (1500, 4000), (600, 4000)]), -3700, 3700, note="Öne kalkan saçak"); l = c.part("roof_line", "saçak ışığı", LIME); l.box("roof_line", -3700, 3700, -2160, -2105, 4510, 4620, note="Saçak dudağında ışık")
    u = c.part("under", "saçak altı lamba", ICE); u.box("under_lamp", -3000, 3000, 660, 860, 3900, 3990, note="Saçak altı lamba")
    k = c.part("cabinets", "şarj dolapları", WHITE); d = c.part("screens", "dolap ekranları", INK); s = c.part("charge", "şarj göstergesi", AQUA)
    for x in (-1900, 0, 1900):
        k.box("cabinet", x-450, x+450, 100, 800, 185, 2350, note="Şarj dolabı" if x < 0 else ""); d.box("screen", x-330, x+330, 50, 98, 1350, 2200, note="Dolap ekranı" if x < 0 else "")
        for i in range(3): s.box("charge_bar", x-240, x+240, 15, 48, 1440+i*240, 1590+i*240, note="Şarj göstergesi" if x < 0 and i == 0 else "")
    c.move("charge", ["charge"], "pulse", (0, 30, 1750), (0, 0, 1), .05, 1.2)
    a = c.part("booms", "kablo kolları", STEEL, steel=True); w = c.part("cables", "şarj kabloları", AMBER)
    for x in (-1900, 0, 1900): a.box("boom", x+260, x+360, -1000, 700, 2360, 2450, note="Kablo kolu" if x < 0 else ""); w.box("cable", x+280, x+340, -990, -930, 900, 2355, note="Sarkan kablo" if x < 0 else ""); w.box("plug", x+230, x+390, -1060, -860, 640, 895, note="Şarj fişi" if x < 0 else "")
    y = c.part("battery", "batarya arabası", SLATE); y.box("battery", 2500, 3400, -1300, -300, 300, 1200, note="Batarya arabası"); z = c.part("battery_line", "batarya ışığı", MAG); z.box("battery_line", 2470, 3430, -1330, -270, 900, 980, note="Batarya ışık çizgisi"); y.box("wheel_block", 2600, 3300, -1200, -400, 185, 295, note="Tekerlek takımı"); return c

def containergarage():
    c = Prop("containergarage", "Konteyner garaj", MEDIUM, "break"); W = 3000
    f = c.part("shell", "alt konteyner", PLUM); f.box("floor", -W, W, -1200, 1200, 0, 200, note="Taban"); f.box("wall_back", -W, W, 1080, 1200, 205, 2495, note="Arka duvar")
    for s in (-1, 1): f.box("wall_side", *sorted((s*(W-120), s*W)), -1200, 1075, 205, 2495, note="Yan duvar" if s < 0 else "")
    f.box("ceiling", -W, W, -1200, 1200, 2500, 2700, note="Tavan")
    g = c.part("ribs", "yan nervürler", SLATE)
    for x in (-2500, -1500, -500, 500, 1500, 2500): g.box("rib", x-120, x+120, 1205, 1260, 250, 2450, note="Nervür" if x < -2000 else "")
    l = c.part("work_light", "çalışma ışığı", ICE); l.box("work_light", -2400, 2400, -150, 150, 2420, 2495, note="Tavan çalışma ışığı"); e = c.part("edge", "ağız ışık çizgisi", MAG); e.py("mouth_line", outline([(-W+40, 260), (-W+40, 2580), (W-40, 2580), (W-40, 260)], 70), -1250, -1202, note="Garaj ağzında ışık çizgisi")
    b = c.part("bench", "takım dolabı", RED); b.box("bench", -2600, -900, 450, 1070, 210, 1150, note="Takım dolabı"); t = c.part("bench_top", "tezgâh", STEEL); t.box("bench_top", -2650, -850, 400, 1070, 1155, 1230, note="Tezgâh")
    for z in (450, 700, 950): t.box("drawer_bar", -2450, -1050, 405, 445, z, z+40, note="Çekmece kolu" if z == 450 else "")
    y = c.part("tyres", "lastik yığını", INK)
    for x in (900, 1750):
        for i in range(3): y.cyl("tyre", 370, 210+i*275, 480+i*275, 8, x, 450, "Yarış lastiği" if x < 1000 and i == 0 else "")
    m = c.part("tyre_band", "lastik bantları", AMBER)
    for x in (900, 1750): m.cyl("tyre_cap", 200, 1040, 1060, 6, x, 450, "Jant kapağı" if x < 1000 else "")
    u = c.part("office", "üst ofis konteyneri", NIGHT); u.box("office", -1500, W, -1100, 1100, 2705, 5100, note="Üst ofis konteyneri"); w = c.part("office_glass", "ofis camı", ICE); w.box("office_glass", -1000, 1900, -1150, -1102, 3500, 4600, note="Ofis camı"); v = c.part("office_line", "ofis ışık çizgisi", AQUA); v.box("office_line", -1540, W+40, -1140, 1140, 4860, 4950, note="Ofis ışık çizgisi")
    r = c.part("rail", "teras korkuluğu", STEEL, steel=True); r.box("terrace_rail", -W, -1505, -1180, -1120, 3650, 3710, note="Teras korkuluğu"); r.box("terrace_rail", -W, -W+60, -1115, 1180, 3650, 3710)
    for x, q in ((-W, -1180), (-1570, -1180), (-W, 1120)): r.box("rail_post", x, x+60, q, q+60, 2705, 3645, note="Korkuluk dikmesi" if q < 0 and x == -W else "")
    a = c.part("fan", "havalandırma fanı", WHITE); a.box("fan_arm", 2050, 2850, 1150, 1190, 3700, 3820, note="Fan kanadı"); a.box("fan_arm", 2390, 2510, 1195, 1235, 3360, 4160); c.move("fan", ["fan"], "spin", (2450, 1190, 3760), (0, 1, 0), 300)
    return c

def ventstack():
    c = Prop("ventstack", "Tünel havalandırma bacaları", MEDIUM, "topple")
    b = c.part("plant", "makine dairesi", SLATE); b.box("plant", -3000, 3000, -1500, 1500, 0, 1700, note="Makine dairesi"); q = c.part("louvers", "giriş panjurları", INK)
    for x in (-1900, 0, 1900):
        for z in (350, 750, 1150): q.box("louver", x-750, x+750, -1560, 1560, z, z+220, note="Giriş panjuru" if x < 0 and z == 350 else "")
    S = c.part("stacks", "eğik kesik bacalar", NIGHT); M = c.part("mouths", "baca ağızları", INK); L = c.part("lines", "baca ışık halkaları", VIO); V = c.part("vert", "baca dikey ışıkları", MAG)
    for i, (x, h) in enumerate(((-1950, 6200), (0, 8400), (1950, 7200))):
        S.box("stack_low", x-700, x+700, -900, 900, 1705, h-2600, note="Alt baca bölümü" if i == 0 else ""); S.px("stack_top", ccw([(-900, h-2400), (900, h-2400), (900, h), (-900, h-1100)]), x-700, x+700, note="Ağzı eğik üst bölüm" if i == 0 else ""); S.box("neck", x-600, x+600, -800, 800, h-2595, h-2405)
        L.box("ring_line", x-660, x+660, -860, 860, h-2560, h-2440, note="Baca ışık halkası" if i == 0 else ""); V.box("stack_line", x-60, x+60, -950, -902, 2000, h-2900, note="Dikey ışık" if i == 0 else "")
        for k in range(3): z = h-2200+k*330; M.box("mouth_slat", x-560, x+560, -960, -902, z, z+180, note="Ağız panjuru" if i+k == 0 else "")
        M.px("fan_seat", ngon(620, 8, 0, h-1720), x+702, x+740, note="Fan yuvası" if i == 0 else ""); t = c.part(f"fan_{i}", "baca fanı", STEEL); t.px("fan_arm", ccw([(-540, h-1800), (540, h-1800), (540, h-1640), (-540, h-1640)]), x+745, x+785, note="Yan fan kanadı"); t.px("fan_arm", ccw([(-80, h-2260), (80, h-2260), (80, h-1180), (-80, h-1180)]), x+790, x+830)
    for i, (x, h) in enumerate(((-1950, 6200), (0, 8400), (1950, 7200))): c.move(f"fan_{i}", [f"fan_{i}"], "spin", (x+785, 0, h-1720), (1, 0, 0), 220+i*60)
    a = c.part("pipe", "yan boru", AMBER, steel=True); a.box("pipe", 3005, 3205, 500, 760, 0, 2600, note="Yan boru"); a.box("pipe", 2655, 3205, 500, 760, 2605, 2800); return c

def coolanttank():
    c = Prop("coolanttank", "Soğutma sıvısı tankı", MEDIUM, "burst")
    b = c.part("skid", "çelik kızak", INK, steel=True)
    for y in (-900, 700): b.box("skid", -2900, 2900, y, y+200, 0, 260, note="Çelik kızak" if y < 0 else "")
    for x in (-1700, 1450): b.px("saddle", [(-850, 265), (850, 265), (850, 1000), (600, 800), (-600, 800), (-850, 1000)], x, x+250, note="Tank yatağı" if x < 0 else "")
    t = c.part("tank", "yatay tank", WHITE)
    for i, (x0, x1) in enumerate(((-2300, -805), (-800, 795), (800, 2300))): t.px("shell", ngon(1050, 10, 0, 1860), x0, x1, note="Tank gövdesi" if i == 0 else "")
    d = c.part("heads", "tank başları", STEEL)
    for s in (-1, 1): d.loft("tank_end", f"yz({s*2305})", ngon(1000, 10, 0, 1860), f"yz({s*2750})", ngon(560, 10, 0, 1860), note="Tank başı" if s < 0 else "")
    e = c.part("bands", "ışıklı bantlar", AQUA)
    for x in (-1250, 1130): e.px("band", ngon(1085, 10, 0, 1860), x, x+120, note="Işıklı bant" if x < 0 else "")
    m = c.part("marks", "eğik bloklar", MAG)
    for x in (-600, -150, 300): m.py("mark", slant(x, 1500, 2150, 200, .4), -1075, -1005, note="Eğik blok" if x == -600 else "")
    p = c.part("pumps", "pompa grubu", SLATE); p.box("pump", -2300, -1200, -1900, -950, 0, 900, note="Pompa kutusu"); p.box("pump", 1200, 2300, -1900, -950, 0, 900); g = c.part("pump_line", "pompa ışığı", LIME)
    for x in (-1750, 1750): g.box("pump_line", x-400, x+400, -1945, -1902, 560, 660, note="Pompa durum ışığı" if x < 0 else "")
    o = c.part("pipes", "borular", AMBER, steel=True)
    for x in (-1850, 1700): o.box("riser", x, x+150, -1500, -1350, 905, 3200, note="Çıkış borusu" if x < 0 else ""); o.box("elbow", x, x+150, -1500, 60, 3205, 3350, note="Dirsek" if x < 0 else ""); o.box("drop", x, x+150, -90, 60, 2870, 3200)
    k = c.part("gauge", "basınç göstergesi", RED); k.box("gauge", -110, 110, -90, 90, 2905, 3500, note="Emniyet vanası"); a = c.part("valve", "vana çarkı", STEEL); a.box("wheel_bar", -380, 380, -45, 45, 3505, 3570, note="Vana kolu"); a.box("wheel_bar", -45, 45, -380, 380, 3575, 3640); c.move("valve", ["valve"], "spin", (0, 0, 3570), (0, 0, 1), 60); return c

def transformer():
    c = Prop("transformer", "Sokak trafosu", MEDIUM, "burst")
    b = c.part("pad", "beton kaide", CONC); b.box("pad", -1700, 1700, -1200, 1200, 0, 250, note="Beton kaide")
    k = c.part("tank_box", "trafo gövdesi", SLATE); k.box("core", -1050, 1050, -700, 700, 255, 2200, note="Trafo gövdesi"); k.box("lid", -1150, 1150, -800, 800, 2205, 2340, note="Kapak")
    r = c.part("fins", "soğutma kanatları", NIGHT)
    for i in range(6): y = -625+i*230; r.box("fin", 1055, 1500, y, y+90, 420, 2050, note="Soğutma kanadı" if i == 0 else ""); r.box("fin", -1500, -1055, y, y+90, 420, 2050)
    g = c.part("lines", "gövde ışık çizgileri", MAG); g.box("body_line", -1000, 1000, -750, 750, 1900, 1990, note="Gövde ışık çizgisi"); s = c.part("hazard", "ikaz blokları", AMBER)
    for x in (-800, -400, 0, 400): s.py("hazard", slant(x, 450, 750, 190, .6), -745, -695, note="Eğik ikaz bloğu" if x == -800 else "")
    w = c.part("panel", "kumanda paneli", INK); w.box("panel", -650, 650, -760, -702, 900, 1750, note="Kumanda paneli"); d = c.part("display", "yük göstergesi", LIME)
    for i, h in enumerate((250, 420, 560, 360)): d.box("load_bar", -480+i*260, -300+i*260, -800, -758, 1000, 1000+h, note="Yük çubuğu" if i == 0 else "")
    n = c.part("insulators", "izolatörler", WHITE); m = c.part("cables", "kablo uçları", INK, steel=True)
    for x in (-650, 0, 650): n.cone("insulator", 170, 2345, 110, 2950, 6, x, 0, "Seramik izolatör" if x < 0 else ""); n.cyl("insulator_ring", 215, 2560, 2640, 6, x, 0); m.cyl("terminal", 60, 2955, 3150, 6, x, 0, "Uç" if x < 0 else "")
    m.box("bus_bar", -850, 850, -60, 60, 3155, 3240, note="Bağlantı barası")
    a = c.part("arc", "uyarı ışığı", AQUA); a.box("arc_light", -110, 110, -110, 110, 3245, 3520, note="Uyarı ışığı"); c.move("arc", ["arc"], "pulse", (0, 0, 3380), (0, 0, 1), .3, 3); f = c.part("bollards", "koruma demirleri", AMBER, steel=True)
    for x in (-1550, 1430): f.box("guard_post", x, x+120, -1150, -1030, 255, 1200, note="Koruma demiri" if x < 0 else "")
    c.move("core_shake", ["tank_box", "lines", "hazard", "panel", "display"], "slide", (0, 0, 1200), (1, 0, 0), 8, 12, "event"); return c

# ---------- küçük
def ledbarrier():
    c = Prop("ledbarrier", "Işıklı yarış bariyeri", SMALL, "break")
    for i, x in enumerate((-1510, 0, 1510)): p = c.part(f"block_{i}", "bariyer bölümü", (SLATE, WHITE, SLATE)[i]); p.px("block", [(-450, 0), (450, 0), (450, 180), (240, 420), (170, 1050), (-170, 1050), (-240, 420), (-450, 180)], x-745, x+745, note="Bariyer bölümü")
    for i, (n, col, z) in enumerate((("line_low", MAG, 250), ("line_top", AQUA, 1055))):
        l = c.part(n, "ışık çizgisi", col)
        for x in (-1510, 0, 1510): (l.box("led_line", x-700, x+700, -60, 60, z, z+70, note="Üst ışık çizgisi" if x < 0 else "") if i else l.box("led_line", x-700, x+700, -440, -330, z, z+70, note="Alt ışık çizgisi" if x < 0 else ""))
    f = c.part("fence", "yakalama çiti", STEEL, steel=True)
    for x in (-2150, -720, 720, 2150): f.box("fence_post", x-40, x+40, 80, 160, 1055, 2700, note="Çit dikmesi" if x < -2000 else "")
    for z in (1450, 1850, 2250, 2620): f.box("fence_wire", -2200, 2200, 165, 200, z, z+45, note="Çelik halat" if z == 1450 else "")
    m = c.part("marks", "eğik bloklar", INK)
    for x in (-400, -80, 240): m.py("mark", slant(x, 520, 860, 150, .5), -260, -190, note="Eğik blok" if x == -400 else "")
    return c

def chevronboard():
    c = Prop("chevronboard", "Ok panosu", SMALL, "break")
    b = c.part("feet", "ağırlık ayakları", CONC)
    for x in (-1300, 1300): b.box("foot", x-250, x+250, -600, 600, 0, 260, note="Ağırlık ayağı" if x < 0 else "")
    p = c.part("posts", "dikmeler", STEEL, steel=True)
    for x in (-1300, 1300): p.box("post", x-60, x+60, 60, 180, 265, 2750, note="Dikme" if x < 0 else ""); beam(p, "px", "brace", (520, 270), (185, 1500), 80, x-35, x+35, "Arka destek" if x < 0 else "")
    k = c.part("board", "koyu pano", INK); k.box("board", -2000, 2000, -80, 55, 900, 2600, note="Koyu pano"); a = c.part("chevrons", "koşan oklar", AMBER)
    for x in (-1700, -850, 0, 850): a.py("chevron", chev(x, 1150, 1200, 760), -130, -78, note="Işıklı ok" if x == -1700 else "")
    c.move("chevrons", ["chevrons"], "slide", (0, -100, 1750), (1, 0, 0), 90, 1.5); e = c.part("rim", "pano ışık çizgisi", MAG); e.box("rim_line", -2000, 2000, -110, -20, 2605, 2670, note="Üst ışık çizgisi"); e.box("rim_line", -2000, 2000, -110, -20, 825, 890, note="Alt ışık çizgisi"); return c

def bollards():
    c = Prop("bollards", "Işıklı babalar", SMALL, "break")
    b = c.part("strip", "bordür", CONC); b.box("strip", -1800, 1800, -350, 350, 0, 120, note="Bordür")
    p = c.part("bodies", "köşeli baba gövdeleri", SLATE); l = c.part("rings", "ışık halkaları", AQUA); t = c.part("caps", "eğik başlıklar", INK); m = c.part("marks", "ön ışık çizgileri", MAG)
    for x in (-1400, -467, 467, 1400):
        p.box("bollard", x-160, x+160, -160, 160, 125, 800, note="Köşeli baba" if x < -1000 else ""); l.box("ring_line", x-140, x+140, -140, 140, 805, 880, note="Işık halkası" if x < -1000 else "")
        t.px("cap", [(-165, 885), (165, 885), (165, 1130), (-165, 980)], x-165, x+165, note="Eğik başlık" if x < -1000 else ""); m.box("front_line", x-22, x+22, -190, -162, 220, 700, note="Ön ışık çizgisi" if x < -1000 else "")
    r = c.part("rails", "ara borular", STEEL, steel=True)
    for x in (-933, 0, 933): r.box("rail", x-306, x+306, -30, 30, 540, 610, note="Ara boru" if x < 0 else "")
    return c

def trafficsignal():
    c = Prop("trafficsignal", "Trafik ışığı", SMALL, "topple")
    b = c.part("footing", "beton pabuç", CONC); b.pz("footing", cham(480, 480, 140), 0, 220, note="Beton pabuç"); p = c.part("mast", "köşeli direk", SLATE, steel=True); p.taper("mast", (-150, 150, -150, 150), 225, (-100, 100, -100, 100), 5600, "Köşeli direk")
    a = c.part("arm", "uzanan kol", SLATE, steel=True); a.py("arm", ccw([(-150, 5605), (150, 5605), (150, 5900), (-3600, 6050), (-3600, 5920)]), -90, 90, note="Yola uzanan kol")
    e = c.part("arm_line", "kol ışığı", AQUA); e.py("arm_line", ccw([(100, 5905), (100, 5955), (-3600, 6103), (-3600, 6053)]), -40, 40, note="Kol üstünde ışık çizgisi"); v = c.part("mast_line", "direk ışığı", AQUA); v.box("mast_line", -30, 30, -190, -152, 600, 3000, note="Direkte dikey ışık")
    k = c.part("heads", "ışık kutuları", INK); k.box("signal_head", -3500, -2050, -330, -95, 5150, 5750, note="Yatay ışık kutusu"); k.box("signal_side", -260, 260, -420, -195, 3300, 4700, note="Direk ışık kutusu")
    for col, n, x, z in ((RED, "lamp_red", -3270, 4320), (AMBER, "lamp_amber", -2775, 3870), ("#19E88C", "lamp_green", -2280, 3420)): q = c.part(n, "ışık", col); q.box("lamp_a", x-170, x+170, -375, -332, 5280, 5620, note="Işık yüzü"); q.box("lamp_b", -170, 170, -465, -422, z, z+340)
    c.move("lamp_amber", ["lamp_amber"], "pulse", (-2775, -350, 5450), (0, 0, 1), .04, 2); d = c.part("cabinet", "kumanda dolabı", STEEL); d.box("cabinet", 520, 1150, -300, 300, 0, 1350, note="Kumanda dolabı"); w = c.part("cabinet_line", "dolap ışığı", LIME); w.box("cabinet_line", 600, 1070, -340, -302, 1080, 1140, note="Dolap durum ışığı"); return c

def lightblade():
    c = Prop("lightblade", "Işık kılavuzu direği", SMALL, "topple")
    b = c.part("footing", "beton pabuç", CONC); b.pz("footing", cham(520, 420, 140), 0, 260, note="Beton pabuç")
    p = c.part("mast", "eğik direk", NIGHT, steel=True); p.px("mast_low", ccw([(-160, 265), (260, 265), (330, 3995), (30, 3995)]), -110, 110, note="Alt direk bölümü"); p.px("mast_high", ccw([(30, 4000), (330, 4000), (180, 7200), (-60, 7200)]), -100, 100, note="Üst direk bölümü")
    a = c.part("head", "lamba kolu", SLATE, steel=True); a.px("head", ccw([(180, 7205), (-60, 7205), (-2400, 7750), (-2400, 7850), (180, 7600)]), -170, 170, note="Yola uzanan lamba kolu"); l = c.part("lamp", "lamba yüzü", ICE); beam(l, "px", "lamp", (-400, 7225), (-2330, 7675), 70, -140, 140, "Işıklı lamba yüzü")
    for i, (n, col, x) in enumerate((("line_left", AQUA, -118), ("line_right", MAG, 112))): v = c.part(n, "direk ışık çizgisi", col); beam(v, "px", "mast_line", (60, 500), (175, 3900), 70, x-20, x+26, "Direk ışık çizgisi"); beam(v, "px", "mast_line", (175, 4100), (70, 7000), 70, x-20, x+26)
    k = c.part("box_unit", "elektrik kutusu", STEEL); k.box("box_unit", -170, 170, 340, 620, 900, 1700, note="Elektrik kutusu"); return c

ALL = [neontower, lightgate, skyway, billboard, datacentre, parkingtower, racecontrol, lighttruss, chargepit, containergarage, ventstack, coolanttank, transformer, ledbarrier, chevronboard, bollards, trafficsignal, lightblade]
PLACES = {"neontower": (0, 0), "lightgate": (-24000, 0), "skyway": (22000, 0), "billboard": (42000, 0), "datacentre": (-46000, 0), "parkingtower": (60000, 0), "racecontrol": (-64000, 0),
          "lighttruss": (-46000, -16000), "chargepit": (-38000, -16000), "containergarage": (-28500, -16000), "ventstack": (-19500, -16000), "coolanttank": (-11000, -16000), "transformer": (-4500, -16000),
          "ledbarrier": (1000, -16000), "chevronboard": (7000, -16000), "bollards": (12500, -16000), "trafficsignal": (19000, -16000), "lightblade": (24000, -16000)}
if __name__ == "__main__": main(ALL, "Neon Gece çevresi", PLACES)
