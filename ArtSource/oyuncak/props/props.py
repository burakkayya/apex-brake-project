"""Oyuncak Odası çevresi: 1 simge (blok kale), 2 yol üstü kemer, 5 büyük, 3 orta, 5 küçük model. mm; yola bakan yüz -Y, taban z = 0."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
RED, BLUE, WOOD, CREAM, GREEN = "#FF4F6D", "#3D8BFF", "#F2C48D", "#FFF1D6", "#57C84D"
SUN, OAK, VIOLET, WHITE, ORANGE, DARK = "#FFC933", "#C98A4B", "#8560E8", "#FFFFFF", "#FF8A2B", "#3A3F4A"
STEEL, COCOA, PINK, TEAL, CORE = "#C9D3DE", "#6B3F2A", "#FF9DB0", "#38C6C0", "#FFB347"

def star(cx, cz, r, k=5, q=.48, ph=math.pi/2): return [(cx+(r if j % 2 == 0 else r*q)*math.cos(math.pi*j/k+ph), cz+(r if j % 2 == 0 else r*q)*math.sin(math.pi*j/k+ph)) for j in range(2*k)]
GL = {"A": [(-.5,-.5),(-.17,.5),(.17,.5),(.5,-.5),(.22,-.5),(.13,-.2),(-.13,-.2),(-.22,-.5)],
      "T": [(-.12,-.5),(-.12,.24),(-.46,.24),(-.46,.5),(.46,.5),(.46,.24),(.12,.24),(.12,-.5)],
      "H": [(-.46,-.5),(-.46,.5),(-.2,.5),(-.2,.13),(.2,.13),(.2,.5),(.46,.5),(.46,-.5),(.2,-.5),(.2,-.13),(-.2,-.13),(-.2,-.5)],
      "E": [(-.4,-.5),(-.4,.5),(.4,.5),(.4,.26),(-.12,.26),(-.12,.12),(.28,.12),(.28,-.12),(-.12,-.12),(-.12,-.26),(.4,-.26),(.4,-.5)],
      "heart": [(0,-.5),(-.5,.05),(-.5,.32),(-.32,.5),(-.12,.45),(0,.3),(.12,.45),(.32,.5),(.5,.32),(.5,.05)]}
def glyph(ch, cx, cz, s): return [(cx+s*a, cz+s*b) for a, b in GL[ch]]
def rot(cx, cy, s, a, ch=0, d=None):
    """Döndürülmüş kare plan; ch pah."""
    h, g = s/2, (d or s)/2; q = [(-h,-g),(h,-g),(h,g),(-h,g)] if not ch else [(-h+ch,-g),(h-ch,-g),(h,-g+ch),(h,g-ch),(h-ch,g),(-h+ch,g),(-h,g-ch),(-h,-g+ch)]
    C, S = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(cx+x*C-y*S, cy+x*S+y*C) for x, y in q]
def strut(p, n, a, b, w, d=None, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def bar(p, n, a, b, w, lo, hi, axis="y", note=""):
    dx, dz = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dz); ex, ez = -dz/L*w/2, dx/L*w/2
    q = [(a[0]-ex, a[1]-ez), (b[0]-ex, b[1]-ez), (b[0]+ex, b[1]+ez), (a[0]+ex, a[1]+ez)]; (p.py if axis == "y" else p.px)(n, q, lo, hi, note=note)
def ball(p, n, r, x, y, z, k=8, note=""):
    q = ((-.92, .42), (-.35, .94), (.35, .94), (.92, .42))
    for i, ((a, s), (b, t)) in enumerate(zip(q, q[1:])): p.cone(n, r*s, z+r*a, r*t, z+r*b, k, x, y, note if i == 0 else "")
def halves(p, n, r0, r1, k, cx, cz, y0, y1, note=""):
    f = lambda R, i: (cx+R*math.cos(2*math.pi*i/k), cz+R*math.sin(2*math.pi*i/k))
    for h in (0, k//2): p.py(n, [f(r1, i) for i in range(h, h+k//2+1)] + [f(r0, i) for i in range(h+k//2, h-1, -1)], y0, y1, note=note if h == 0 else "")
def xl(p, n, a, xa, b, xb, note=""): p.loft(n, f"yz({xa:g})", a, f"yz({xb:g})", b, note=note)
TAB = [(-.1, 0), (-.17, .13), (-.09, .24), (.09, .24), (.17, .13), (.1, 0)]
def piece(x0, x1, z0, z1, e):
    """Yapboz parçası; e = alt, sağ, üst, sol kenar: 0 düz, 1 çıkıntı, -1 girinti."""
    s = min(x1-x0, z1-z0); xm, zm = (x0+x1)/2, (z0+z1)/2; out = []
    for (cx, cz), (ax, az), (tx, tz), k in zip(((xm, z0), (x1, zm), (xm, z1), (x0, zm)), ((0,-1),(1,0),(0,1),(-1,0)), ((1,0),(0,1),(-1,0),(0,-1)), e):
        c = (cx-tx*(x1-x0)/2 if tx else cx, cz-tz*(z1-z0)/2 if tz else cz); out.append(c)
        if k: out += [(cx+tx*u*s+ax*k*v*s, cz+tz*u*s+az*k*v*s) for u, v in TAB]
    return out

def blockcastle():
    c = Prop("blockcastle", "Blok kale", HERO, "topple")   # simge: orta kule olayda öne yıkılır
    P = {n: c.part(n, t, k) for n, t, k in (("red_blocks", "kırmızı bloklar", RED), ("blue_blocks", "mavi bloklar", BLUE), ("sun_blocks", "sarı bloklar", SUN), ("green_blocks", "yeşil bloklar", GREEN), ("wood_blocks", "ahşap bloklar", WOOD))}
    panel = c.part("panels", "blokların krem yüzleri", CREAM); let = c.part("letters", "harfler", DARK)
    def blk(n, x, y, z, s, a=0, ch=None, h=None):
        P[n].pz("block", rot(x, y, s, a, 130), z, z+(h or s), note="Pahlı blok" if n == "red_blocks" and z == 0 else "")
        if ch: panel.box("panel", x-s*.37, x+s*.37, y-s/2-60, y-s/2+120, z+s*.13, z+s*.87); let.py("letter", star(x, z+s*.48, s*.32) if ch == "star" else glyph(ch, x, z+s/2, s*.5), y-s/2-150, y-s/2, note="Harf" if ch == "A" else "")
    # ön kuleler
    for x, L in ((-5600, (("red_blocks", "A", 0), ("sun_blocks", "star", 0), ("blue_blocks", "H", 0))), (5600, (("blue_blocks", "T", 0), ("green_blocks", "heart", 0), ("red_blocks", "A", 0)))):
        for i, (n, ch, a) in enumerate(L): blk(n, x, -2600, i*2700, 2700, a, ch)
    roof = c.part("roofs", "koni çatılar", RED)
    for x in (-5600, 5600): P["wood_blocks"].pz("slab", rot(x, -2600, 3300, 0), 8100, 8500, note="Çatı altı tahta" if x < 0 else ""); roof.cone("roof", 1750, 8500, 120, 11600, 8, x, -2600, "Koni çatı" if x < 0 else "")
    # kapı: iki ayak ve kemer bloğu
    P["wood_blocks"].box("gate_leg", -4150, -2300, -3400, -1700, 0, 3000, note="Kapı ayağı"); P["wood_blocks"].box("gate_leg", 2300, 4150, -3400, -1700, 0, 3000)
    arc = [(-2000+0, 3000)] + [(-1900*math.cos(math.pi*i/6), 3000+1900*math.sin(math.pi*i/6)) for i in range(7)] + [(2000, 3000)]
    P["green_blocks"].py("arch_block", [(-4150, 3000), (-1900, 3000)] + arc[2:-2] + [(1900, 3000), (4150, 3000), (4150, 5600), (-4150, 5600)], -3350, -1750, note="Kemer blok")
    for i, x in enumerate((-3300, -1100, 1100, 3300)): P["sun_blocks" if i % 2 else "blue_blocks"].box("merlon", x-650, x+650, -3300, -1800, 5600, 6700, note="Mazgal bloğu" if i == 0 else "")
    d = c.part("gate", "kapı içi", "#8A5A33"); d.box("gate", -2500, 2500, -2100, -1850, 0, 5000, note="Tahta kapı")
    k = c.part("knobs", "kapı topuzları", SUN); k.box("knob", -450, -200, -2250, -2080, 2100, 2400, note="Topuz"); k.box("knob", 200, 450, -2250, -2080, 2100, 2400)
    # arka duvarlar ve arka kuleler
    for s in (-1, 1):
        P["sun_blocks" if s < 0 else "red_blocks"].box("side_wall", *sorted((s*4900, s*6300)), -1150, 3300, 0, 2600, note="Yan duvar bloğu")
        P["blue_blocks" if s < 0 else "green_blocks"].box("side_wall", *sorted((s*4900, s*6300)), -1150, 3300, 2600, 4900)
        P["wood_blocks"].cyl("back_tower", 1500, 0, 6200, 10, s*5600, 4700, "Silindir arka kule" if s < 0 else ""); roof.cone("back_roof", 1900, 6200, 120, 8900, 8, s*5600, 4700)
    P["green_blocks"].box("back_wall", -4000, 4000, 4000, 5400, 0, 3600, note="Arka duvar")
    # orta kule
    P["red_blocks"].pz("keep_base", rot(0, 1500, 4300, 0, 200), 0, 4000, note="Orta kulenin kalan tabanı")
    core = c.part("core", "yıkılınca görünen iç", CORE); core.pz("core", rot(0, 1500, 3000, 0), 3900, 4250, note="Sıcak renkli iç")
    T = {n: c.part("keep_"+n, "orta kule "+t, k) for n, t, k in (("blue", "mavi", BLUE), ("sun", "sarı", SUN), ("violet", "mor", VIOLET), ("wood", "ahşap", WOOD), ("roof", "çatı", RED), ("panel", "krem yüzler", CREAM), ("sign", "işaretler", DARK), ("flag", "bayrak", GREEN))}
    Y = 1500
    for n, z, s, a in (("blue", 4260, 3700, 0), ("sun", 7960, 3300, 0), ("violet", 11700, 2900, 0)):
        T[n].pz("keep_block", rot(0, Y, s, a, 170), z, z+s, note="Üst üste blok"); T["panel"].box("panel", -s*.37, s*.37, Y-s/2-60, Y-s/2+120, z+s*.13, z+s*.87)
        T["sign"].py("sign", glyph("A", 0, z+s/2, s*.5) if n == "blue" else star(0, z+s*.48, s*.32) if n == "sun" else glyph("heart", 0, z+s/2, s*.5), Y-s/2-160, Y-s/2)
    T["wood"].pz("tray", rot(0, Y, 4300, 0), 11260, 11700, note="Ara tahta"); T["wood"].pz("tray", rot(0, Y, 3700, 0), 14600, 15000)
    T["roof"].cone("spire", 2050, 15000, 130, 18600, 8, 0, Y, "Sivri çatı"); T["wood"].box("pole", -70, 70, Y-70, Y+70, 18300, 20400, note="Bayrak direği"); T["flag"].py("flag", [(60, 19300), (1900, 19800), (60, 20350)], Y-50, Y+50, note="Üçgen bayrak")
    c.move("tower", ["keep_"+n for n in T], "hinge", (0, Y-1850, 4260), (1, 0, 0), 86, trigger="event")
    for s, n, k in ((-1, "flag_left", SUN), (1, "flag_right", BLUE)):
        f = c.part(n, "kule bayrağı", k); x = s*5600; f.box("pole", x-60, x+60, -2660, -2540, 11400, 13300, note="Direk"); f.py("flag", [(x+50, 12300), (x+1500, 12750), (x+50, 13250)], -2645, -2555, note="Bayrak")
        c.move(n, [n], "swing", (x, -2600, 11500), (0, 1, 0), 7, .8 if s < 0 else .65)
    return c

def pencilarch():
    c = Prop("pencilarch", "Kalem kemeri", BIG, "break")   # açıklık 15,2 × 6,9 m
    X, R = 8450, 850; cols = {-1: ("pencil_red", RED), 1: ("pencil_blue", BLUE)}
    w = c.part("sharpened", "açılmış ahşap uçlar", WOOD); l = c.part("leads", "kalem uçları", DARK); st = c.part("ferrules", "metal bilezikler", STEEL); e = c.part("erasers", "silgiler", PINK)
    for s, (n, k) in cols.items():
        p = c.part(n, "dik kalem", k); p.cyl("pencil", R, 1350, 10200, 6, s*X, 0, "Altıgen kalem gövdesi")
        e.cyl("eraser", R*.94, 0, 800, 8, s*X, 0, "Yere basan silgi" if s < 0 else ""); st.cyl("ferrule", R*1.05, 750, 1400, 8, s*X, 0, "Metal bilezik" if s < 0 else "")
        w.cone("cone", R, 10200, R*.3, 12100, 6, s*X, 0, "Açılmış uç" if s < 0 else ""); l.cone("lead", R*.3, 12100, 50, 12750, 6, s*X, 0, "Kurşun uç" if s < 0 else "")
    Y, Z, r = -1500, 7800, 780; g = lambda q: ngon(q, 6, Y, Z)
    p = c.part("pencil_sun", "yatay kalem", SUN); p.px("pencil", g(r), -10300, 9300, note="Yolun üstündeki kalem")
    xl(w, "cone", g(r), 9300, g(r*.3), 11000); xl(l, "lead", g(r*.3), 11000, g(50), 11600)
    st.px("ferrule", ngon(r*1.05, 8, Y, Z), -10900, -10250); e.px("eraser", ngon(r*.94, 8, Y, Z), -11700, -10850)
    b = c.part("bands", "lastik bantlar", GREEN)
    for s in (-1, 1):
        for a in (-1, 1): bar(b, "band", (s*X-a*1050, Z-1050), (s*X+a*1050, Z+1050), 330, Y-r-(200 if a < 0 else 90), 1000-(0 if a < 0 else 110), note="Çapraz lastik" if s < 0 and a < 0 else "")
    m = c.part("stripe", "beyaz halkalar", CREAM)
    for s in (-1, 1): m.cyl("stripe", R*1.03, 9300, 9750, 6, s*X, 0, "Kalem halkası" if s < 0 else "")
    m.px("title_band", g(r*1.03), -3400, 3400, note="Ortadaki krem kuşak")
    q = c.part("stars", "kalemdeki yıldızlar", RED)
    for x, u in ((-2100, 430), (0, 560), (2100, 430)): q.py("star", star(x, Z-20, u), Y-r-120, Y-r*.5, note="Yıldız" if x < 0 else "")
    h = c.part("shavings", "kalem talaşı", "#F7D9AE")
    for x, y, a in ((-10300, -1500, 20), (6900, 1500, 65), (10200, -1700, -30)): h.loft("shaving", "xy(0)", rot(x, y, 1300, a, 260), "xy(260)", rot(x, y, 700, a, 140), note="Talaş" if x < -9000 else "")
    return c

def puzzlearch():
    c = Prop("puzzlearch", "Yapboz kemeri", BIG, "break")   # açıklık 14,4 × 7,05 m
    K = [c.part(n, "yapboz parçaları", k) for n, k in (("blue_pieces", BLUE), ("sun_pieces", SUN), ("red_pieces", RED), ("green_pieces", GREEN))]
    A, B, H, D = 7200, 9900, 2350, 650; seq = []
    for i in range(3): seq.append((-B, -A, i*H, (i+1)*H, (0 if i == 0 else -1, 0, 1, 0)))
    xs = [-B, -A] + [-A+2*A*i/5 for i in range(1, 5)] + [A, B]
    for i in range(7): seq.append((xs[i], xs[i+1], 3*H, 3*H+2700, (-1 if i in (0, 6) else 0, 1 if i < 6 else 0, -1 if i == 3 else 0, -1 if i else 0)))
    for i in (2, 1, 0): seq.append((A, B, i*H, (i+1)*H, (0 if i == 0 else -1, 0, 1, 0)))
    for i, (a, b, u, v, e) in enumerate(seq): K[i % 4].py("piece", piece(a, b, u, v, e), -D, D, note="Kilitli parça" if i < 4 else "")
    t = c.part("top_piece", "takılmayı bekleyen parça", VIOLET); z = 3*H+2700; t.py("piece", piece(-1440, 1440, z+350, z+2900, (1, 0, 0, 0)), -D+60, D-60, note="Tepedeki parça")
    s = c.part("top_star", "tepedeki yıldız", SUN); s.py("star", star(0, z+1700, 850), -D-120, D+120, note="Yıldız")
    c.move("top", ["top_piece", "top_star"], "slide", (0, 0, z), (0, 0, 1), 300, .5)
    f = c.part("feet", "ahşap ayaklar", WOOD)
    for q in (-1, 1):
        for y in (-1, 1): f.box("foot", q*8550-1700, q*8550+1700, *sorted((y*650, y*1500)), 0, 700, note="Ayak" if q < 0 and y < 0 else "")
    return c

def bookramp():
    c = Prop("bookramp", "Kitap rampa", BIG)
    pg = c.part("pages", "sayfalar", CREAM)
    def book(n, title, col, x, y, z, w, d, h):
        p = c.part(n, title, col); t = 150
        p.px("cover", [(y-d/2, z), (y+d/2, z), (y+d/2, z+h), (y-d/2, z+h), (y-d/2, z+h-t), (y+d/2-t*1.4, z+h-t), (y+d/2-t*1.4, z+t), (y-d/2, z+t)], x-w/2, x+w/2, note="Kitap kapağı")
        pg.box("pages", x-w/2+160, x+w/2-160, y-d/2+170, y+d/2-t, z+t-5, z+h-t+5, note="Sayfa bloğu" if z == 0 else ""); return p
    book("book_blue", "alttaki kitap", BLUE, 0, 3300, 0, 7600, 5600, 1150); book("book_green", "ortadaki kitap", GREEN, 250, 3500, 1152, 6900, 5200, 950); book("book_sun", "üstteki kitap", SUN, -200, 3350, 2104, 6300, 4900, 1000)
    # eğik kitap: rampa
    a = (-7600, 40); b = (1000, 3130); L = math.hypot(b[0]-a[0], b[1]-a[1]); ux, uz = (b[0]-a[0])/L, (b[1]-a[1])/L; f = lambda s, h: (a[0]+ux*s-uz*h, a[1]+uz*s+ux*h)
    q = lambda s0, s1, h0, h1: [f(s0, h0), f(s1, h0), f(s1, h1), f(s0, h1)]
    r = c.part("book_red", "rampa kitabı", RED); W = 2900
    r.px("cover_low", q(0, L, 0, 140), -W, W, note="Alt kapak"); r.px("cover_top", q(0, L, 760, 900), -W, W, note="Üstünden geçilen kapak"); r.px("spine", q(L-140, L+60, 0, 900), -W, W, note="Sırt")
    pg.px("ramp_pages", q(180, L-120, 130, 770), -W+160, W-160, note="Rampa kitabının sayfaları")
    s = c.part("cover_art", "kapak süsü", CREAM)
    for x in (-2350, 2350): s.px("edge_stripe", q(300, L-300, 850, 935), x-130, x+130, note="Kenar şeridi" if x < 0 else "")
    for i in range(3):
        v = 1900+i*2300; s.px("chevron", q(v, v+650, 850, 940), -1300, 1300, note="Yön çizgisi" if i == 0 else "")
    m = c.part("ribbon", "ayraç", VIOLET); m.box("ribbon", 1500, 1900, 500, 900, 1500, 2600, note="Sarkan ayraç"); m.box("ribbon_tail", 1500, 1900, 480, 560, 450, 1550)
    c.move("ribbon", ["ribbon"], "swing", (1700, 700, 2600), (0, 1, 0), 7, .8)
    for i, z in ((0, 575), (1, 1627), (2, 2604)):
        for x in (-2100, 2100): s.box("spine_band", x-160, x+160, 5900, (6160, 6160, 5880)[i] if i < 2 else 5860, z-330, z+330) if i < 2 else None
    k = c.part("block", "üstteki blok", ORANGE); k.pz("block", rot(1500, 4100, 1700, 25, 90), 3104, 4804, note="Kitapların üstündeki blok")
    g = c.part("glasses", "gözlük", DARK)
    for x in (-2300, -900): halves(g, "lens_ring", 430, 580, 8, x, 3690, 2100, 2220, "Gözlük çerçevesi" if x < -2000 else "")
    g.box("bridge", -1760, -1440, 2110, 2210, 3700, 3830, note="Gözlük köprüsü"); g.box("arm", -2880, -2770, 2150, 4300, 3680, 3800); g.box("arm", -430, -320, 2150, 4300, 3680, 3800)
    return c

def train():
    c = Prop("train", "Oyuncak tren", BIG, "break")
    w = c.part("track", "ahşap ray", WOOD); w.box("track", -7300, 7300, -1500, 1500, 0, 330, note="Ahşap ray yatağı")
    o = c.part("rails", "ray kanalları", OAK); o.box("rail", -7350, 7350, -1150, -850, 250, 420, note="Ray"); o.box("rail", -7350, 7350, 850, 1150, 250, 420)
    b = c.part("chassis", "şasiler", DARK); b.box("loco_frame", -6500, -450, -900, 900, 900, 1300, note="Lokomotif şasisi"); b.box("wagon_frame", 700, 6300, -900, 900, 900, 1250, note="Vagon şasisi"); b.box("hook", -500, 750, -150, 150, 980, 1180, note="Kanca")
    r = c.part("boiler", "kazan", BLUE); r.px("boiler", ngon(1150, 10, 0, 2350), -5900, -2700, note="Yuvarlak kazan"); r.cone("chimney", 330, 3300, 560, 4700, 8, -5000, 0, "Baca")
    k = c.part("cab", "makinist kabini", RED); k.box("cab", -2750, -650, -1250, 1250, 1280, 4100, note="Kabin")
    y = c.part("yellow", "sarı parçalar", SUN); y.box("cab_roof", -3000, -400, -1500, 1500, 4080, 4400, note="Kabin çatısı"); y.cone("chimney_rim", 680, 4650, 680, 4950, 8, -5000, 0, "Baca ağzı"); y.cone("dome", 420, 3350, 260, 3900, 8, -3700, 0, "Buhar kubbesi"); xl(y, "nose", ngon(500, 8, 0, 2350), -6200, ngon(850, 8, 0, 2350), -5880, "Kazan burnu")
    y.pz("plow", [(-7100, 0), (-6400, -1150), (-6400, 1150)], 520, 1050, note="Ön süpürgelik")
    g = c.part("glow", "ışıklı pencereler", "#FFE9A8"); g.box("window", -2300, -1100, -1310, 1310, 2700, 3600, note="Kabin penceresi")
    f = c.part("smoke", "duman topları", WHITE); ball(f, "smoke", 620, -4850, 0, 5750, 7, "Pamuk duman"); ball(f, "smoke", 850, -4300, 100, 7000, 7)
    c.move("smoke", ["smoke"], "pulse", (-4800, 0, 5100), (0, 0, 1), .1, .9)
    v = c.part("wagon", "vagon", GREEN); v.box("wagon_side", 800, 6200, -1250, -1050, 1240, 2350, note="Vagon yanı"); v.box("wagon_side", 800, 6200, 1050, 1250, 1240, 2350); v.box("wagon_end", 800, 1000, -1060, 1060, 1240, 2350); v.box("wagon_end", 6000, 6200, -1060, 1060, 1240, 2350); v.box("wagon_floor", 900, 6100, -1100, 1100, 1240, 1400)
    q = c.part("cargo", "yük blokları", VIOLET); q.pz("cargo", rot(2100, 0, 1700, 8), 1400, 3100, note="Yük bloğu"); q2 = c.part("cargo_b", "yük blokları", ORANGE); q2.pz("cargo", rot(4600, 0, 1800, -10), 1400, 3200, note="Yük bloğu"); q3 = c.part("cargo_ball", "yük topu", RED); ball(q3, "cargo_ball", 800, 3350, 0, 3850, 8, "Vagondaki top")
    h = c.part("hubs", "yıldızlar", CREAM); h.py("side_star", star(3500, 1800, 430), -1330, -1200, note="Vagon yıldızı")
    for i, (x, R) in enumerate(((-5300, 620), (-3500, 620), (-1650, 850), (1900, 620), (5100, 620))):
        n = f"wheel_{i}"; p = c.part(n, "teker", RED if i < 3 else SUN); Z = 420+R
        for a in (-1250, 950): p.py("wheel", ngon(R, 8, x, Z), a, a+300, note="Ahşap teker" if a < 0 else "")
        d = c.part(f"spokes_{i}", "teker kolları", CREAM); s = R*.62; d.py("cross", [(x-s, Z-90), (x+s, Z-90), (x+s, Z+90), (x-s, Z+90)], -1310, -1200, note="Teker kolu"); d.py("cross", [(x-90, Z-s), (x+90, Z-s), (x+90, Z+s), (x-90, Z+s)], -1330, -1200)
        c.move(n, [n, f"spokes_{i}"], "spin", (x, 0, Z), (0, 1, 0), 90 if R < 800 else 66)
    return c

def mug():
    c = Prop("mug", "Kupa", BIG, "break")
    p = c.part("mug", "kupa", TEAL); N = 12
    p.cone("foot", 2050, 0, 2350, 420, N, note="Dip"); p.cyl("cup", 2500, 400, 5200, N, note="Kupa gövdesi")
    n = p.nm("inside"); p.note("Kupanın içi"); p.l += [f"  sketch {n}_plan on xy(5200) {{ outline = polygon({P_(ngon(2180, N))}) }}", f"  {n} = cut({n}_plan, depth: 900)"]
    halves(p, "handle", 950, 1500, 10, 2900, 2850, -330, 330, "Kulp")
    b = c.part("band", "krem kuşak", CREAM); b.cyl("band", 2560, 700, 1100, N, note="Alt kuşak"); b.cyl("band_top", 2560, 4550, 4850, N, note="Üst kuşak")
    k = c.part("cocoa", "sıcak kakao", COCOA); k.cyl("cocoa", 2230, 4200, 4910, N, note="Kakao yüzeyi")
    m = c.part("marshmallow", "marşmelovlar", WHITE)
    for x, y, a, s in ((-900, -700, 15, 1000), (500, -1050, 40, 900), (100, 500, -20, 1050)): m.pz("marshmallow", rot(x, y, s, a, 170), 4800, 5450+s*.15, note="Marşmelov" if x < -800 else "")
    s = c.part("spoon", "tahta kaşık", OAK); strut(s, "spoon", (-900, 900, 4500), (-2500, 1700, 8300), 380, 260, "Kaşık sapı"); s.py("spoon_end", ngon(520, 8, -2580, 8500), 1560, 1840, note="Sap ucu")
    f = c.part("face", "kupanın yüzü", DARK)
    for x in (-750, 750): f.py("eye", ngon(230, 8, x, 3250), -2560, -2300, note="Göz" if x < 0 else "")
    f.py("smile", [(-650, 2500), (-420, 2130), (420, 2130), (650, 2500), (480, 2560), (300, 2330), (-300, 2330), (-480, 2560)], -2560, -2300, note="Gülümseme")
    h = c.part("cheeks", "yanaklar", PINK)
    for x in (-1130, 1130): h.box("cheek", x-200, x+200, -2530, -2200, 2560, 2800, note="Yanak" if x < 0 else "")
    v = c.part("steam", "buhar", "#EAF4FA")
    for x, y, z, u in ((-300, 0, 6100, 1), (700, 200, 6500, .8)):
        q = [(0, 0), (380, 650), (0, 1300), (380, 1950), (650, 1950), (290, 1300), (650, 650), (330, 0)]; v.py("steam", [(x+a*u, z+d*u) for a, d in q][::-1], y-130, y+130, note="Kıvrılan buhar" if u == 1 else "")
    c.move("steam", ["steam"], "slide", (0, 0, 6000), (0, 0, 1), 260, .5)
    t = c.part("coaster", "bardak altlığı", RED); t.cyl("coaster", 3300, 0, 200, 8, note="Altlık")
    return c

def P_(pts): return "[" + ", ".join(f"[{a:.10g}, {b:.10g}]" for a, b in pts) + "]"

def puzzlewall():
    c = Prop("puzzlewall", "Yapboz duvarı", BIG, "topple")
    K = [c.part(n, "yapboz parçaları", k) for n, k in (("blue_pieces", BLUE), ("sky_pieces", "#8EC5FF"), ("green_pieces", GREEN), ("sun_pieces", SUN))]
    s = 1950; o = -1.5*s; hz = [[1, -1], [-1, 1], [1, -1]]; vt = [[1, -1, 1], [-1, 1, -1]]   # komşu kenarlar
    for j in range(3):
        for i in range(3):
            if (i, j) == (2, 2): continue
            e = (0 if j == 0 else -vt[j-1][i], 0 if i == 2 else hz[j][i], 0 if j == 2 else vt[j][i], 0 if i == 0 else -hz[j][i-1])
            K[i % 2+2*(j % 2)].py("piece", piece(o+i*s, o+(i+1)*s, 300+j*s, 300+(j+1)*s, e), -420, 420, note="Duvar parçası" if i+j < 2 and i*j == 0 else "")
    m = c.part("loose", "yerine oturan parça", RED); m.py("piece", piece(o+2*s, o+3*s, 2700+2*s, 2700+3*s-2000+s*0+2000, (-vt[1][2], 0, 0, -hz[2][1])), -420, 420, note="Son parça")
    h = c.part("loose_heart", "son parçadaki kalp", CREAM); h.py("heart", glyph("heart", o+2.5*s, 2700+2.55*s, 850), -520, 520, note="Kalp")
    c.move("last_piece", ["loose", "loose_heart"], "slide", (o+2.5*s, 0, 2700+2.5*s), (0, 0, 1), 700, .35)
    a = c.part("art", "duvardaki resim", CREAM); a.py("sun_disc", star(-900, 4500, 900, 8, .7), -520, -380, note="Güneş resmi"); r = c.part("art_house", "resimdeki ev", ORANGE); r.py("house", [(300, 1000), (1900, 1000), (1900, 2300), (1100, 3200), (300, 2300)], -520, -380, note="Ev resmi")
    d = c.part("art_door", "evin kapısı", DARK); d.box("door", 850, 1350, -580, -480, 1000, 1850, note="Kapı")
    f = c.part("feet", "ahşap ayak", WOOD); f.box("foot", o-250, -o+250, -950, 950, 0, 320, note="Taban tahtası")
    for y in (-700, 700): f.box("clip", o+300, -o-300, y-130 if y > 0 else y-130, y+130, 300, 620, note="Tutucu çıta" if y < 0 else "")
    return c

def jackbox():
    c = Prop("jackbox", "Zemberekli kutu", BIG, "break")
    b = c.part("box", "kutu", VIOLET); H = 1700; t = 200
    for n, q in (("front", (-H, H, -H, -H+t)), ("back", (-H, H, H-t, H)), ("left", (-H, -H+t, -H+t-10, H-t+10)), ("right", (H-t, H, -H+t-10, H-t+10))): b.box(n+"_wall", *q, 250, 3300, note="Kutu duvarı" if n == "front" else "")
    i = c.part("inside", "kutunun koyu içi", "#46307F"); i.box("inside", -H+t-10, H-t+10, -H+t-10, H-t+10, 240, 2900, note="Kırılınca görünen koyu iç")
    f = c.part("frame_wood", "ahşap çerçeve", SUN); f.box("bottom", -H-130, H+130, -H-130, H+130, 0, 300, note="Taban")
    for x in (-1, 1):
        for y in (-1, 1): f.box("corner", *sorted((x*(H-260), x*(H+90))), *sorted((y*(H-260), y*(H+90))), 280, 3400, note="Köşe" if x+y == -2 else "")
    d = c.part("lid", "açık kapak", RED); d.px("lid", [(H-60, 3350), (H+150, 3300), (H+1500, 6200), (H+1290, 6290)], -H-60, H+60, note="Arkaya açılmış kapak")
    s = c.part("stars", "kutu yıldızları", CREAM); s.py("star", star(0, 1750, 1000), -H-90, -H+60, note="Ön yıldız"); s.px("side_star", star(0, 1750, 1000), -H-90, H+90, note="Yan yıldız")
    k = c.part("crank", "çevirme kolu", STEEL); k.px("shaft", ngon(120, 6, -300, 1500), H-50, H+560, note="Kol mili"); k.box("arm", H+420, H+560, -420, -180, 1500, 2500, note="Kol"); g = c.part("crank_knob", "kol topuzu", RED); g.px("knob", ngon(230, 8, -300, 2450), H+520, H+980, note="Topuz")
    c.move("crank", ["crank", "crank_knob"], "spin", (H+300, -300, 1500), (1, 0, 0), 120)
    p = c.part("spring", "yay", STEEL)
    for j in range(6): z = 2950+j*330; p.loft("coil", f"xy({z})", ngon(620, 8, 0, -60 if j % 2 else 60), f"xy({z+170})", ngon(620, 8, 0, 60 if j % 2 else -60), note="Yay halkası" if j == 0 else "")
    q = c.part("spring_core", "yayın içi", DARK); q.cyl("spring_core", 380, 2850, 5000, 6, note="Yay gölgesi")
    h = c.part("jester", "soytarı başı", "#FFDCB0"); ball(h, "head", 1050, 0, 0, 5950, 8, "Yuvarlak baş")
    r = c.part("collar", "yaka ve şapka", BLUE); r.pz("collar", star(0, 0, 1350, 8, .7), 4900, 5110, note="Yıldız yaka"); r.cone("hat", 1090, 6320, 790, 6990, 8, note="Şapka")
    for x in (-1, 1): strut(r, "horn", (x*420, 0, 6700), (x*1350, 0, 7900), 700, 620, "Şapka boynuzu" if x < 0 else "")
    u = c.part("bells", "ziller ve burun", SUN)
    for x in (-1, 1): ball(u, "bell", 330, x*1450, 0, 8050, 6, "Zil" if x < 0 else "")
    v = c.part("nose", "burun", RED); v.py("nose", ngon(210, 8, 0, 5900), -1330, -900, note="Kırmızı burun")
    e = c.part("features", "göz ve ağız", DARK)
    for x in (-380, 380): e.box("eye", x-90, x+90, -1070, -850, 6060, 6300, note="Göz" if x < 0 else "")
    e.py("smile", [(-450, 5700), (-280, 5450), (280, 5450), (450, 5700), (300, 5720), (180, 5590), (-180, 5590), (-300, 5720)], -1050, -800, note="Gülümseme")
    c.move("jack", ["spring", "spring_core", "jester", "collar", "bells", "nose", "features"], "swing", (0, 0, 2900), (0, 1, 0), 9, 1.1)
    return c

def crayons():
    c = Prop("crayons", "Boya kalemleri", BIG, "break")
    b = c.part("carton", "karton kutu", SUN); b.box("front", -2300, 2300, -800, -650, 0, 2700, note="Ön yüz"); b.box("back", -2300, 2300, 650, 800, 0, 3900, note="Arka yüz")
    for x in (-1, 1): b.px("side", [(-660, 0), (660, 0), (660, 3890), (-660, 2690)], *sorted((x*2150, x*2300)), note="Yan yüz" if x < 0 else "")
    i = c.part("inside", "kutunun içi", "#A8702A"); i.box("inside", -2160, 2160, -660, 660, 0, 2300, note="Koyu iç")
    g = c.part("label_art", "etiket", GREEN); g.py("label", [(-2310, 500), (2310, 500), (2310, 1100), (-2310, 1100)], -850, -700, note="Yeşil kuşak"); s = c.part("label_star", "etiket yıldızı", RED); s.py("star", star(0, 1500, 900), -950, -720, note="Yıldız")
    w = c.part("wraps", "kâğıt sargı çizgileri", CREAM)
    for n, k, x, h in (("crayon_red", RED, -1680, 5200), ("crayon_blue", BLUE, -840, 5900), ("crayon_green", GREEN, 0, 5000), ("crayon_violet", VIOLET, 840, 6200), ("crayon_orange", ORANGE, 1680, 5400)):
        p = c.part(n, "boya kalemi", k); p.cyl("crayon", 390, 2250, h, 8, x, 0, "Boya kalemi"); p.cone("tip", 280, h, 110, h+750, 8, x, 0, "Uç"); w.cyl("wrap", 402, h-700, h-450, 8, x, 0, "Sargı çizgisi" if x < -1000 else "")
    q = c.part("fallen", "yere düşmüş kalem", TEAL); g2 = lambda r: ngon(r, 8, -2100, 385); q.px("crayon", g2(400), -1900, 1700, note="Yerdeki kalem"); xl(q, "tip", g2(280), 1700, g2(110), 2450, "Uç"); w.px("wrap", ngon(412, 8, -2100, 385), 1000, 1250)
    return c

def robot():
    c = Prop("robot", "Teneke robot", BIG, "topple")
    b = c.part("body_tin", "teneke gövde", TEAL); b.taper("torso", (-1250, 1250, -850, 850), 1900, (-1450, 1450, -950, 950), 4500, "Gövde"); b.box("hips", -900, 900, -650, 650, 1600, 1950, note="Kalça")
    h = c.part("head_tin", "baş", STEEL); h.taper("head", (-950, 950, -800, 800), 4850, (-850, 850, -700, 700), 6300, "Kutu baş"); h.cyl("neck", 420, 4450, 4900, 8, note="Boyun")
    for x in (-1, 1): h.box("leg", *sorted((x*250, x*850)), -350, 350, 500, 1650, note="Bacak" if x < 0 else "")
    r = c.part("red_tin", "kırmızı parçalar", RED)
    for x in (-1, 1): r.box("boot", *sorted((x*150, x*1100)), -1000, 600, 0, 560, note="Çizme" if x < 0 else ""); r.px("ear", ngon(300, 8, 0, 5550), *sorted((x*850, x*1200)), note="Kulak düğmesi" if x < 0 else "")
    r.box("mouth", -480, 480, -880, -700, 5050, 5300, note="Ağız ızgarası")
    e = c.part("eyes", "ışıklı gözler", "#FFF3B0")
    for x in (-420, 420): e.py("eye", ngon(280, 8, x, 5780), -920, -650, note="Yuvarlak göz" if x < 0 else "")
    d = c.part("pupils", "göz bebekleri ve ibre", DARK)
    for x in (-420, 420): d.box("pupil", x-90, x+90, -980, -900, 5690, 5870)
    y = c.part("yellow", "gösterge ve anten", SUN); y.py("gauge", ngon(560, 10, 0, 3500), -1050, -800, note="Göğüs göstergesi"); y.box("aerial", -50, 50, -50, 50, 6250, 7000, note="Anten"); bar(d, "needle", (0, 3500), (280, 3830), 90, -1110, -1030, note="İbre")
    for i, x in enumerate((-650, 0, 650)): y.box("button", x-150, x+150, -1010, -850, 2350, 2600, note="Düğme" if i == 0 else "")
    a = c.part("aerial_ball", "anten topu", RED); ball(a, "aerial_ball", 260, 0, 0, 7150, 7, "Anten topu"); c.move("aerial", ["aerial_ball"], "pulse", (0, 0, 7150), (0, 0, 1), .16, 1.2)
    for n, s in (("arm_left", -1), ("arm_right", 1)):
        p = c.part(n, "kol", STEEL); X = s*1750; p.box("arm", X-230, X+230, -260, 260, 2500, 4300, note="Kol"); p.px("shoulder", ngon(380, 8, 0, 4050), *sorted((s*1380, s*2000)), note="Omuz")
        q = c.part(n+"_hand", "kıskaç el", RED); q.py("hand", [(X-450, 1850), (X-250, 1750), (X-190, 2200), (X+190, 2200), (X+250, 1750), (X+450, 1850), (X+400, 2550), (X-400, 2550)], -240, 240, note="Kıskaç el")
        c.move(n, [n, n+"_hand"], "swing", (X, 0, 4050), (1, 0, 0), 22*s, .7)
    k = c.part("key", "kurma anahtarı", SUN); Z = 3300; k.py("shaft", ngon(110, 6, 0, Z), 900, 1500, note="Anahtar mili"); k.py("web", [(-300, Z-100), (300, Z-100), (300, Z+100), (-300, Z+100)], 1420, 1540)
    for x in (-1, 1): halves(k, "wing", 200, 470, 8, x*650, Z, 1410, 1550, "Kelebek kanat" if x < 0 else "")
    c.move("key", ["key"], "spin", (0, 1450, Z), (0, 1, 0), 100)
    return c

def domino():
    c = Prop("domino", "Domino", SMALL, "topple"); D = 1000   # dizi yol boyunca (+Y) devrilir
    for i, (k, u, v) in enumerate(((RED, 1, 2), (BLUE, 2, 1), (GREEN, 1, 3), (VIOLET, 3, 1))):
        y = (i-1.5)*D; p = c.part(f"tile_{i}", "domino taşı", k); p.box("tile", -650, 650, y-170, y+170, 0, 2500, note="Domino taşı")
        q = c.part(f"pips_{i}", "noktalar", CREAM); q.box("line", -520, 520, y-205, y+205, 1215, 1285, note="Orta çizgi")
        for n, z in ((u, 1890), (v, 620)):
            for dx, dz in {1: ((0, 0),), 2: ((-300, 250), (300, -250)), 3: ((-330, 290), (0, 0), (330, -290))}[n]: q.py("pip", ngon(140, 6, dx, z+dz), y-205, y+205, note="Nokta" if n == u else "")
        c.move(f"fall_{i}", [f"tile_{i}", f"pips_{i}"], "hinge", (0, y+170, 0), (1, 0, 0), -(62 if i < 3 else 88), 1, "event")
    return c

def balls():
    c = Prop("toyball", "Plastik top", SMALL, "burst"); R = 1300
    Q = [(-.98, .2), (-.8, .6), (-.4, .92), (.4, .92), (.8, .6), (.98, .2)]
    P = {k: c.part(n, t, h) for k, n, t, h in (("r", "red_bands", "kırmızı kuşaklar", RED), ("w", "cream_bands", "krem kuşaklar", CREAM), ("b", "blue_band", "mavi kuşak", BLUE))}
    for (a, s), (b, t), k in zip(Q, Q[1:], "rwbwr"): P[k].cone("band", R*s, R*(.98+a), R*t, R*(.98+b), 12, note="Top kuşağı" if a < -.7 or k == "b" else "")
    s = c.part("stars", "yıldızlar", SUN)
    for y in (-1, 1): s.py("star", star(0, R*.98, 520), *sorted((y*R*.8, y*(R*.92+60))), note="Yıldız" if y < 0 else "")
    s.px("side_star", star(0, R*.98, 520), R*.8, R*.92+60); s.px("side_star", star(0, R*.98, 520), -R*.92-60, -R*.8)
    v = c.part("valve", "hava tıpası", DARK); v.cyl("valve", 130, R*1.93, R*2.0, 6, note="Hava tıpası"); return c

def balloons():
    c = Prop("balloons", "Balonlar", SMALL, "burst")
    b = c.part("gift", "ağırlık kutusu", VIOLET); b.box("gift", -600, 600, -600, 600, 0, 950, note="Hediye kutusu"); r = c.part("ribbon", "kurdele", SUN); r.box("ribbon", -110, 110, -640, 640, 0, 990, note="Kurdele"); r.box("ribbon_side", -640, 640, -110, 110, 0, 975)
    s = c.part("strings", "ipler", DARK); N = []
    for n, k, x, y, z, R in (("balloon_red", RED, -950, -100, 4600, 950), ("balloon_blue", BLUE, 950, 100, 4900, 900), ("balloon_sun", SUN, 0, -50, 6300, 1000)):
        p = c.part(n, "balon", k); N.append(n); p.cone("balloon_low", R*.22, z-R*1.15, R*.95, z-R*.1, 8, x, y, "Balon"); p.cone("balloon_mid", R*.95, z-R*.1, R*.88, z+R*.45, 8, x, y); p.cone("balloon_top", R*.88, z+R*.45, R*.35, z+R*.95, 8, x, y); p.cone("knot", R*.24, z-R*1.32, R*.1, z-R*1.12, 4, x, y, "Düğüm")
        strut(s, "string", (x*.08, y*.08, 930), (x, y, z-R*1.25), 60, note="İp" if x < 0 else "")
    c.move("bunch", N+["strings"], "swing", (0, 0, 950), (0, 1, 0), 6, .45); return c

def blocks():
    c = Prop("blocks", "Harf blokları", SMALL, "break"); f = c.part("panels", "krem yüzler", CREAM); g = c.part("letters", "harfler", DARK); s = 1500
    for n, k, x, y, z, ch in (("block_red", RED, -850, 0, 0, "A"), ("block_blue", BLUE, 900, 150, 0, "T"), ("block_sun", SUN, 60, 50, s+2, "star")):
        p = c.part(n, "blok", k); p.pz("block", rot(x, y, s, 0, 80), z, z+s, note="Pahlı blok"); h = s*.37; m = z+s/2
        f.py("panel", box2(x-h, x+h, m-h, m+h), y-s/2-35, y+s/2+35, note="Krem yüz" if x < 0 else ""); q = star(x, m-20, s*.33) if ch == "star" else glyph(ch, x, m, s*.52); g.py("letter", q, y-s/2-80, y+s/2+80, note="Harf" if x < 0 else "")
        if ch != "star": f.px("side_panel", box2(y-h, y+h, m-h, m+h), *(sorted((x+(1 if x > 0 else -1)*(s/2-20), x+(1 if x > 0 else -1)*(s/2+35)))))
    return c

def dice():
    c = Prop("dice", "Zarlar", SMALL, "break"); p = c.part("die", "büyük zar", CREAM); s = 2000; h = s/2; k = 170; x0 = -500
    p.loft("bevel_low", "xy(0)", rot(x0, 0, s-2*k, 0), f"xy({k})", rot(x0, 0, s, 0), note="Alt pah"); p.pz("die", rot(x0, 0, s, 0), k, s-k, note="Zar"); p.loft("bevel_top", f"xy({s-k})", rot(x0, 0, s, 0), f"xy({s})", rot(x0, 0, s-2*k, 0), note="Üst pah")
    q = c.part("pips", "noktalar", RED); d = 520
    for a, b in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)): q.py("pip", ngon(210, 6, x0+a*d, h+b*d), -h-45, h+45, note="Önde ve arkada beş nokta" if a+b == -2 else "")
    for a, b in ((-1, -1), (0, 0), (1, 1)): q.px("side_pip", ngon(210, 6, a*d, h+b*d), x0-h-45, x0+h+45, note="Yanlarda üç nokta" if a < 0 else "")
    q.cyl("top_pip", 300, s-60, s+45, 6, x0, 0, "Üstte tek nokta")
    t = c.part("small_die", "küçük zar", BLUE); t.pz("small_die", rot(1250, -450, 1150, 28, 110), 0, 1150, note="Küçük zar"); u = c.part("small_pips", "küçük zarın noktaları", WHITE)
    for a, b in ((-1, -1), (1, 1)): C, S = math.cos(math.radians(28)), math.sin(math.radians(28)); u.cyl("small_pip", 140, 1100, 1185, 6, 1250+a*280*C-b*280*S, -450+a*280*S+b*280*C, "Nokta" if a < 0 else "")
    return c

def rings():
    c = Prop("rings", "Halka kulesi", SMALL, "topple"); b = c.part("foot", "ahşap taban", WOOD); b.cone("foot", 1450, 0, 1250, 330, 8, note="Taban"); N = []; z = 335
    for n, k, r in (("ring_red", RED, 1300), ("ring_orange", ORANGE, 1130), ("ring_sun", SUN, 960), ("ring_green", GREEN, 790), ("ring_blue", BLUE, 620)):
        p = c.part(n, "halka", k); p.cone("ring", r*.86, z, r, z+230, 8, note="Halka"); p.cone("ring_top", r, z+230, r*.86, z+460, 8); z += 465; N.append(n)
    t = c.part("top_ball", "tepe topu", VIOLET); ball(t, "top_ball", 480, 0, 0, z+400, 8, "Tepe topu"); c.move("stack", N+["top_ball"], "swing", (0, 0, 335), (0, 1, 0), 3, .8); return c

ALL = [blockcastle, pencilarch, puzzlearch, bookramp, train, mug, puzzlewall, jackbox, crayons, robot, domino, balls, balloons, blocks, dice, rings]
PLACES = {"blockcastle": (0, 21000), "pencilarch": (-26000, 20000), "puzzlearch": (26000, 20000), "bookramp": (-24000, 4000), "train": (24000, 4000), "mug": (-13500, 6500), "jackbox": (12500, 6500), "robot": (-13500, -3500), "puzzlewall": (13000, -3000), "crayons": (-21000, -8500),
          "domino": (-14500, -11000), "toyball": (-10500, -11000), "balloons": (-6500, -11000), "blocks": (16500, -11000), "dice": (12000, -11000), "rings": (26000, -7500)}
if __name__ == "__main__": main(ALL, "Oyuncak Odası çevresi", PLACES)
