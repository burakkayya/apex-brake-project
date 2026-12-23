"""Liman çevresi: 1 simge, 1 yol üstü kemer, 3 büyük, 5 orta, 6 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Gerçek liman oranı: standart konteyner (6,06 / 12,19 × 2,44 × 2,59 m), kutu kesit çelik vinçler, beton rıhtım. Yazı ve marka yok; işaretler yalnız geometrik.
Kırılan modellerde her konteyner, duvar bölümü ve halka ayrı katıdır; ayrı ayrı dağılır."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
BLUE, RUST, GREY, YELLOW, GREEN, WHITE = "#1F5C8C", "#D24A26", "#93A4B8", "#F2C230", "#2C7A58", "#F1F3F6"
DARK, BLACK, STEEL, CONC, CONC2, GLASS, LAMP, RED, WOOD, WOOD2, ROPE = "#3D4752", "#22272F", "#76828F", "#B9C0C8", "#8E98A3", "#24405C", "#FFF0B8", "#D93A2B", "#A9794A", "#7F5733", "#C8AE7C"
L20, L40, CW, CH = 6058, 12192, 2438, 2590
shade = lambda h, k: "#%02X%02X%02X" % tuple(int(int(h[i:i+2], 16)*k) for i in (1, 3, 5))

# ---------- yardımcılar
def ccw(q): return q if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) > 0 else q[::-1]
def strut(p, n, a, b, w, d=None, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2); p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def bary(p, n, a, b, w, y0, y1, note=""):
    """XZ düzleminde eğik çubuk; a, b = (x, z). w dik kalınlıktır."""
    dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz); u, v = -dz/l*w/2, dx/l*w/2; p.py(n, ccw([(a[0]+u, a[1]+v), (b[0]+u, b[1]+v), (b[0]-u, b[1]-v), (a[0]-u, a[1]-v)]), y0, y1, note=note)
def barx(p, n, a, b, w, x0, x1, note=""):
    """YZ düzleminde eğik çubuk; a, b = (y, z)."""
    dy, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dy, dz); u, v = -dz/l*w/2, dy/l*w/2; p.px(n, ccw([(a[0]+u, a[1]+v), (b[0]+u, b[1]+v), (b[0]-u, b[1]-v), (a[0]-u, a[1]-v)]), x0, x1, note=note)
def zig(p, face, n, a, b, wide, k, w, lo, hi, note=""):
    """a → b çizgisi boyunca, iki yana wide kadar açılan tek katı zikzak kafes (düzlem içi eksende)."""
    dx, dz = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dz); e = (dx/l, dz/l); m = (-e[1], e[0]); t = l/k; s = w*wide/(t+w)
    at = lambda h, q: (round(a[0]+e[0]*h+m[0]*q, 2), round(a[1]+e[1]*h+m[1]*q, 2)); L = [((-wide+s, wide-s)[i % 2], i*t) for i in range(k+1)]
    getattr(p, face)(n, ccw([at(h, q+s) for q, h in L]+[at(h, q-s) for q, h in reversed(L)]), lo, hi, note=note)
def arrows(p, xs, z0, h, w, y0, y1, note="Yön okları"):
    for i, x in enumerate(xs): p.py("chevron", ccw([(x, z0), (x+w*.5, z0), (x+w, z0+h/2), (x+w*.5, z0+h), (x, z0+h), (x+w*.5, z0+h/2)]), y0, y1, note=note if i == 0 else "")
def ring(p, n, r0, r1, z0, z1, k=8, cx=0, cy=0, note=""):
    A, B = ngon(r1, k, cx, cy), ngon(r0, k, cx, cy)
    for i in range(k): j = (i+1) % k; p.pz(n, ccw([A[i], A[j], B[j], B[i]]), z0, z1, note=note if i == 0 else "")
def container(p, x, y, z, along="x", length=L20, ribs=4, note="Konteyner"):
    """Konteyner: p.core içe çekik koyu sac, p kiriş ve oluk kaburgaları (ayrı kutular; ucuz ve okunur gölge). (x, y) merkez, z taban."""
    h, w = length/2, CW/2; g = 95; Q = lambda a, b, c, d: (x+a, x+b, y+c, y+d) if along == "x" else (x+c, x+d, y+a, y+b)
    p.core.box("sheet", *Q(-h+g, h-g, -w+g, w-g), z+25, z+CH-25, note="İçe çekik sac")
    p.box("bottom_rail", *Q(-h, h, -w, w), z, z+200, note=note); p.box("top_rail", *Q(-h, h, -w, w), z+CH-200, z+CH, note="Üst çerçeve" if note else "")
    for i in range(ribs):
        a = -h+(i+.5)*length/ribs; k = length/ribs*.25; p.box("rib", *Q(a-k, a+k, -w+18, w-18), z+206, z+CH-206, note="Sac olukları" if i == 0 and note else "")
def cbox(c, name, title, color):
    """Konteyner için iki parça: ana renkte çerçeve, koyu tonda sac."""
    p = c.part(name, title, color); p.core = c.part(name+"_sheet", title+" sacı", shade(color, .72)); return p
def doors(p, x, y, z, side, along="x", length=L20, note="Kapı kilit çubukları"):
    """Kapı yüzündeki dikey kilit çubukları; side = ±1 uç."""
    f = side*(length/2-100); a, b = sorted((f, f+side*115))
    for i, u in enumerate((-650, 650)):
        r = (x+a, x+b, y+u-65, y+u+65) if along == "x" else (x+u-65, x+u+65, y+a, y+b); p.box("lock_bar", *r, z+206, z+CH-206, note=note if i == 0 else "")
def rail(p, x0, x1, y, z, n, h=1000, t=70, note="Korkuluk"):
    """Korkuluk: iki yatay, araya giren ayrı dikmeler (birleşim yüzü üretmez)."""
    for k, zz in enumerate((h-t, h*.5)): p.box("rail", x0, x1, y-t/2, y+t/2, z+zz, z+zz+t, note=note if k == 0 else "")
    for i in range(n): x = x0+t/2+(x1-x0-t)*i/(n-1); p.box("rail_post", x-t/2, x+t/2, y+t/2+4, y+t*1.4, z, z+h)
def raily(p, y0, y1, x, z, n, h=1000, t=70, note=""):
    for k, zz in enumerate((h-t, h*.5)): p.box("rail", x-t/2, x+t/2, y0, y1, z+zz, z+zz+t, note=note if k == 0 else "")
    s = 1 if x < 0 else -1
    for i in range(n): y = y0+t/2+(y1-y0-t)*i/(n-1); p.box("rail_post", *sorted((x+s*(t/2+4), x+s*t*1.4)), y-t/2, y+t/2, z, z+h)

def crane():
    c = Prop("crane", "Konteyner vinci", HERO, "topple")   # simge ve büyük olay: yola devrilir, konteyneri düşer
    X, Y = 5200, 5000; T = 15400
    b = c.part("bogies", "raylı yürüyüş takımları", BLACK); wh = c.part("rail_wheels", "ray tekerleri", STEEL); s = c.part("sills", "taban kirişleri", DARK)
    for x in (-X, X):
        for y in (-Y, Y):
            b.box("bogie", x-420, x+420, y-1500, y+1500, 60, 720, note="Yürüyüş takımı" if x < 0 and y < 0 else ""); 
            for q in (-900, 900): wh.px("rail_wheel", ngon(380, 8, y+q, 351.5), x-470, x+470, note="Ray tekerleri" if x < 0 and y < 0 and q < 0 else "")
        s.box("sill", x-380, x+380, -Y-900, Y+900, 1250, 2050, note="Taban kirişi" if x < 0 else "")
        for y in (-Y, Y): s.box("saddle", x-300, x+300, y-700, y+700, 700, 1260)
    l = c.part("legs", "alt ayaklar", RUST); u = c.part("legs_up", "üst ayaklar", RUST)
    for x in (-X, X):
        for y in (-Y, Y):
            l.box("leg", x-360, x+360, y-450, y+450, 2055, 8395, note="Kutu kesit ayak" if x < 0 and y < 0 else ""); u.box("leg_up", x-355, x+355, y-445, y+445, 8405, T-10, note="Üst ayak" if x < 0 and y < 0 else "")
    w = c.part("joints", "beyaz ek yerleri", WHITE)
    for x in (-X, X):
        for y in (-Y, Y): w.box("splice", x-420, x+420, y-510, y+510, 7900, 8390, note="Beyaz ek flanşı" if x < 0 and y < 0 else "")
    m = c.part("portal", "portal kirişleri", RUST)
    for y in (-Y, Y): m.box("portal_beam", -X+365, X-365, y-330, y+330, 8900, 9900, note="Portal kirişi" if y < 0 else ""); m.box("head_beam", -X-420, X+420, y-470, y+470, T, T+950, note="Ayak başı kirişi" if y < 0 else "")
    d = c.part("braces", "yan çaprazlar", DARK, steel=True)
    for x in (-X, X):
        barx(d, "side_brace", (-Y+460, 9200), (Y-460, 14700), 420, x-190, x+190, "Yan çapraz" if x < 0 else ""); d.box("side_tie", x-190, x+190, -Y+455, Y-455, 7200, 7650, note="Yan bağ kirişi" if x < 0 else "")
    g = c.part("boom", "ana kol kirişleri", RUST)
    for x in (-1900, 1900):
        g.box("girder", x-260, x+260, -14300, -5480, T+960, T+2150, note="Suya uzanan kol" if x < 0 else ""); g.box("girder_back", x-255, x+255, -5460, 13300, T+960, T+2145, note="Arka kol" if x < 0 else "")
    for y in (-14200, -10300, 9000, 13000): g.box("cross_tie", -1650, 1650, y-(0 if y < -14000 else 160), y+190, T+1150, T+1800, note="Kol bağlantısı" if y < -14000 else "")
    e = c.part("boom_tip", "kol ucu uyarı bloğu", YELLOW); 
    for x in (-1900, 1900): e.box("tip", x-300, x+300, -14700, -14310, T+900, T+2200, note="Sarı kol ucu" if x < 0 else "")
    a = c.part("apex", "tepe kulesi", RUST)
    for x in (-1, 1):
        strut(a, "apex_leg", (x*3100, -Y, T+960), (x*750, -3900, 26000), 560, note="Tepe kulesi ayağı" if x < 0 else ""); strut(a, "apex_back", (x*3100, Y, T+960), (x*750, -3100, 25990), 380, note="Arka payanda" if x < 0 else "")
    a.box("apex_head", -1200, 1200, -4300, -2700, 26005, 26700, note="Tepe makarası"); a.box("apex_tie", -2050, 2050, -4720, -4300, 20500, 21000)
    t = c.part("stays", "gergi çubukları", GREY, steel=True)
    for x in (-1000, 1000):
        for y0, z0, y1, z1 in ((-4100, 26250, -13300, T+2200), (-4100, 26000, -9200, T+2200), (-2900, 26250, 12300, T+2200)): barx(t, "stay", (y0, z0), (y1, z1), 170, x-75, x+75, "Gergi çubuğu" if x < 0 and y0 < -4000 and z0 > 26100 else "")
    for y in (-13300, -9200, 12300): t.box("stay_foot", -1900, 1900, y-150, y+150, T+2100, T+2350)
    h = c.part("house", "makine dairesi", WHITE); h.box("house", -2500, 2500, 5600, 10900, T+2160, T+5000, note="Makine dairesi"); hr = c.part("house_roof", "daire çatısı", DARK); hr.box("house_roof", -2650, 2650, 5450, 11050, T+5005, T+5300, note="Çatı"); hr.box("vent", -900, 900, 7000, 9200, T+5300, T+5850); hr.box("louvre", -2560, 2560, 6300, 7700, T+3000, T+4200, note="Havalandırma")
    k = c.part("house_band", "daire şeridi", BLUE); k.box("house_band", -2540, 2540, 8300, 10940, T+2700, T+3500, note="Mavi şerit")
    r = c.part("walk", "kol yürüme yolu", YELLOW, steel=True)
    for x in (-2330, 2330): raily(r, -14000, 5300, x, T+2150, 9, 950, 80, "Kol korkuluğu" if x < 0 else "")
    q = c.part("stairs", "çelik merdiven", STEEL, steel=True); H = 3000
    for i in range(4):
        z = 2060+i*H; y0, y1 = (Y-2700, Y-600) if i % 2 == 0 else (Y-600, Y-2700)
        q.px("flight", ccw([(y0, z), (y0, z+230), (y1, z+H), (y1, z+H-230)]), X+500+(i % 2)*660, X+1100+(i % 2)*660, note="Merdiven kolu" if i == 0 else ""); q.box("landing", X+370, X+1790, *sorted((y1+(-45 if i % 2 == 0 else 45), y1+(700 if i % 2 == 0 else -700))), z+H-90, z+H+12, note="Sahanlık" if i == 0 else "")
    q.box("stair_post", X+1690, X+1790, Y-160, Y-60, 1300, T, note="Merdiven direği"); q.box("stair_post", X+1690, X+1790, Y-3300, Y-3200, 1300, T)
    # yük arabası, halatlar, kepçe çerçevesi ve asılı konteyner aynı tempoda gider gelir
    y = -9700; tr = c.part("trolley", "yük arabası", DARK); tr.box("trolley", -2150, 2150, y-1500, y+1500, T+480, T+950, note="Yük arabası"); tr.box("cab_arm", 1300, 1700, y+1500, y+2300, T+480, T+800)
    cb = c.part("cab", "operatör kabini", WHITE); cb.box("cab", 500, 2300, y+1650, y+3500, T-1700, T+470, note="Operatör kabini"); cg = c.part("cab_glass", "kabin camı", GLASS); cg.box("cab_glass", 440, 2360, y+1590, y+3000, T-1450, T-250, note="Kabin camı")
    ro = c.part("ropes", "çelik halatlar", BLACK, steel=True)
    for x in (-1700, 1700):
        for v in (-600, 600): ro.box("rope", x-45, x+45, y+v-45, y+v+45, 11350, T+485, note="Çelik halat" if x < 0 and v < 0 else "")
    sp = c.part("spreader", "kaldırma çerçevesi", YELLOW); sp.box("spreader", -5700, 5700, y-380, y+380, 10900, 11240, note="Sarı kaldırma çerçevesi"); sp.box("headblock", -2100, 2100, y-800, y+800, 11240, 11600)
    for x in (-5900, 5700): sp.box("spreader_end", x, x+200, y-1200, y+1200, 10820, 11240)
    ld = cbox(c, "cargo", "asılı konteyner", BLUE); container(ld, 0, y, 8200, "x", L40, 9, "Asılı konteyner"); ldm = c.part("cargo_mark", "konteyner okları", WHITE); arrows(ldm, (-2400, -900, 600), 8800, 1400, 1500, y-CW/2-25, y+CW/2+25, "Konteyner işareti")
    c.move("trolley", ["trolley", "cab", "cab_glass", "ropes", "spreader"], "slide", (0, y, 12000), (0, 1, 0), 2400, .06); c.move("cargo", ["cargo", "cargo_sheet", "cargo_mark"], "slide", (0, y, 9500), (0, 1, 0), 2400, .06)
    bc = c.part("beacon", "ikaz ışıkları", RED); bc.cyl("beacon", 230, 26705, 27200, 6, 0, -3500, "Tepe ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (0, -3500, 26900), (0, 0, 1), .25, 1)
    f = c.part("floods", "kol projektörleri", LAMP)
    for v in (-13000, -6600, 3000):
        for x in (-2500, 2220): f.box("flood", x, x+280, v-300, v+300, T+620, T+950, note="Projektör" if v == -13000 and x < 0 else "")
    return c

def arch():
    c = Prop("arch", "Konteyner kemeri", BIG, "break"); X = 7600+CW/2; Z = CH+6   # açıklık 15,2 × 7,8 m
    for i, (n, col) in enumerate((("low", DARK), ("mid", RUST), ("top", GREY))):
        p = cbox(c, n, "ayak konteynerleri", col if i else BLUE); q = c.part(n+"_lock", "kapı kilitleri", shade(col if i else BLUE, .55))
        for s in (-1, 1): container(p, s*X, 0, i*Z, "y", L20, 3, "Ayak konteyneri" if i == 0 and s < 0 else ""); doors(q, s*X, 0, i*Z, -1, "y", L20, "Kapı kilitleri" if i == 0 and s < 0 else "")
    g = c.part("girders", "taşıyıcı kirişler", BLACK, steel=True); z = 3*Z
    for y in (-950, 950): g.box("girder", -X-1100, X+1100, y-190, y+190, z, z+560, note="Çelik kiriş" if y < 0 else "")
    for i, col in enumerate((RUST, BLUE)): p = cbox(c, "span_%d" % i, "üst konteyner", col); L = X+1100; container(p, -L/2-4+i*(L+8), 0, z+566, "x", L, 5, "Yolun üstündeki konteyner" if i == 0 else "")
    b = c.part("board", "yarış panosu", BLACK); b.box("board", -4300, 4300, -CW/2-160, -CW/2-20, z+700, z+3300, note="Yarış panosu")
    w = c.part("checks", "damalı şerit", WHITE)
    for i in range(12): w.box("check", -4200+i*700+4, -3500+i*700-4, -CW/2-200, -CW/2-150, z+(800 if i % 2 else 1110), z+(1106 if i % 2 else 1410), note="Damalı şerit" if i == 0 else "")
    y = c.part("marks", "yön okları", YELLOW); arrows(y, (-2900, -1100, 700), z+1750, 1250, 1900, -CW/2-200, -CW/2-150)
    l = c.part("lamps", "alt lambalar", LAMP)
    for x in (-5400, -1800, 1800, 5400): l.box("lamp", x-420, x+420, -700, 700, z+350, z+520, note="Kemer altı lambası" if x == -5400 else "")
    c.move("lamps", ["lamps"], "pulse", (0, 0, z+435), (0, 1, 0), .1, .8)
    return c

def ship():
    c = Prop("ship", "Yük gemisi", BIG, "solid")
    stem = lambda z: 11200+z*2600/5600; plan = lambda e, tip: [(-13300-e, -3200-e), (7600, -3200-e), (tip+e*1.6, 0), (7600, 3200+e), (-13300-e, 3200+e)]
    a = c.part("keel", "su altı boyası", "#A8322A"); a.py("keel", [(-13300, 0), (stem(0), 0), (stem(1300), 1300), (-13300, 1300)], -3300, 3300, note="Kırmızı su altı boyası"); a.inside("keel_view", "xy", plan(0, 14000), "Buruna doğru daralan plan")
    h = c.part("hull", "gövde", "#1B4668"); h.py("hull", [(-13300, 1305), (stem(1305), 1305), (stem(6600), 6600), (8600, 6600), (7900, 5000), (-13300, 5000)], -3300, 3300, note="Çelik gövde ve yükselen baş"); h.inside("hull_view", "xy", plan(0, 14200), "Buruna doğru daralan plan")
    w = c.part("line", "borda çizgisi", WHITE); w.py("line", [(-13340, 3700), (stem(3700)+20, 3700), (stem(4050)+20, 4050), (-13340, 4050)], -3400, 3400, note="Beyaz borda çizgisi"); w.inside("line_view", "xy", plan(35, 14210), "Gövdenin biraz dışında")
    d = c.part("deck", "ambar kapakları", DARK); d.box("coaming", -7700, 6700, -2700, 2700, 5000, 5450, note="Ambar ağzı"); d.box("windlass", 9300, 10500, -700, 700, 6600, 7200, note="Demir ırgatı"); d.box("fender_strip", -13380, 7000, -3290, 3290, 2350, 2600, note="Usturmaça kuşağı")
    Z = CH+6
    for i, (n, col, x, t) in enumerate((("box_a", RUST, -4550, 0), ("box_b", GREEN, 1650, 0), ("box_c", GREY, -4550, 1), ("box_d", YELLOW, 1650, 1), ("box_e", BLUE, -4550, 2))):
        p = cbox(c, n, "güverte konteynerleri", col); z = 5456+t*Z; p.core.box("sheets", x-L20/2+90, x+L20/2-90, -CW+90, CW-90, z+25, z+CH-25, note="Yan yana iki konteyner"); p.box("rails", x-L20/2+3, x+L20/2-3, -CW, CW, z, z+200, note="Çerçeve"); p.box("rails", x-L20/2+3, x+L20/2-3, -CW, CW, z+CH-200, z+CH)
        for k in range(4): u = x-L20/2+(k+.5)*L20/4; p.box("rib", u-380, u+380, -CW+18, CW-18, z+206, z+CH-206, note="Sac olukları" if k == 0 else "")
    s = c.part("house", "köprü üstü yapısı", WHITE); s.box("house_low", -12700, -8300, -3000, 3000, 5000, 7900, note="Yaşam mahalli"); s.box("house_mid", -12500, -8500, -2700, 2700, 7905, 10700); s.box("bridge", -11600, -8300, -3500, 3500, 11000, 13200, note="Kaptan köşkü"); s.box("deck_slab", -12750, -8150, -3150, 3150, 10700, 11000)
    g = c.part("glass", "köprü camları", GLASS); g.box("bridge_glass", -11200, -8250, -3560, 3560, 11900, 12700, note="Kaptan köşkü camları")
    for x in (-12000, -10900, -9800): g.box("port", x, x+600, -3050, 3050, 6200, 6900, note="Kamara pencereleri" if x == -12000 else ""); g.box("port", x, x+600, -2750, 2750, 8900, 9600)
    f = c.part("funnel", "baca", RUST); f.box("funnel", -12650, -11800, -900, 900, 11000, 14600, note="Baca"); k = c.part("funnel_top", "baca ağzı", BLACK); k.box("funnel_top", -12700, -11750, -950, 950, 14600, 15100, note="Koyu baca ağzı"); k.box("funnel_band", -12690, -11760, -940, 940, 12600, 13100)
    m = c.part("masts", "direkler", GREY, steel=True); m.cyl("mast", 130, 13200, 16400, 6, -9800, 0, "Radar direği"); m.cone("fore_mast", 190, 6600, 110, 11800, 6, 8950, 0, "Baş direği"); m.box("yard", 8890, 9010, -900, 900, 10700, 10830)
    r = c.part("radar", "dönen radar", RED); r.box("radar", -9950, -9650, -1300, 1300, 16410, 16660, note="Dönen radar"); c.move("radar", ["radar"], "spin", (-9800, 0, 16500), (0, 0, 1), 110)
    b = c.part("lifeboat", "can filikası", "#F0622A"); b.px("lifeboat", ngon(620, 6, -3450, 8650, ph=0), -11900, -9000, note="Kapalı can filikası"); 
    v = c.part("rail", "güverte korkuluğu", YELLOW, steel=True); rail(v, -7900, 7300, -3120, 5000, 7, 900, 70, "Güverte korkuluğu")
    return c

def warehouse():
    c = Prop("warehouse", "Rıhtım deposu", BIG, "break"); W, D = 3000, 4600; E, R = 6400, 8700
    p = c.part("dock", "yükleme rampası", CONC); p.box("dock", -9300, 9300, -6200, 4900, 0, 1050, note="Beton yükleme rampası")
    for i in range(3):
        x = -6000+i*6000; b = c.part("hall_%d" % i, "oluklu sac salon", (BLUE, shade(BLUE, .9), BLUE)[i]); b.box("hall", x-W+4, x+W-4, -D, D, 1055, E, note="Salon bölümü")
        for k in range(3): b.box("wall_rib", x-W+300+k*2050, x-W+800+k*2050, D-50, D+70, 1055, E, note="Sac kaburga" if k == 0 else "")
        r = c.part("roof_%d" % i, "beşik çatı", (GREY, shade(GREY, .92), GREY)[i]); r.px("roof", [(-D-500, E+5), (D+500, E+5), (D+500, E+250), (0, R), (-D-500, E+250)], x-W+4, x+W-4, note="Beşik çatı bölümü")
    for s in (-1, 1): c.parts["hall_%d" % (1+s)].box("end_rib", *sorted((s*8980, s*9070)), -1500, -900, 1055, E, note="Yan duvar kaburgası"); c.parts["hall_%d" % (1+s)].box("end_rib", *sorted((s*8980, s*9070)), 900, 1500, 1055, E)
    d = c.part("doors", "rulo kapılar", WHITE); o = c.part("slashes", "kapı şeritleri", RUST); f = c.part("frames", "kapı çerçeveleri", BLACK)
    for i in range(3):
        x = -6000+i*6000; f.box("frame", x-2000, x+2000, -D-110, -D+100, 1055, 5250, note="Kapı çerçevesi" if i == 0 else ""); d.box("roller_door", x-1750, x+1750, -D-170, -D, 1060, 4950, note="Rulo kapı" if i == 0 else "")
        for k in (0, 1): o.py("slash", [(x-1500+k*1300, 1250), (x-900+k*1300, 1250), (x+300+k*1300, 3050), (x-300+k*1300, 3050)], -D-215, -D-140, note="Kapıdaki eğik şerit" if i+k == 0 else "")
        for q in (-1, 1): f.box("bumper", x+q*1500-170, x+q*1500+170, -6330, -6190, 350, 980, note="Lastik tampon" if i == 0 and q < 0 else "")
    a = c.part("canopy", "saçak", YELLOW); a.px("canopy", [(-6100, 5450), (-6100, 5620), (-D-5, 6000), (-D-5, 5500)], -8600, 8600, note="Rampa saçağı")
    l = c.part("canopy_rods", "saçak dikmeleri", DARK, steel=True)
    for x in (-8400, -3000, 3000, 8400): l.box("canopy_post", x-90, x+90, -6050, -5870, 1055, 5450, note="Saçak dikmesi" if x == -8400 else "")
    s = c.part("skylights", "çatı ışıklıkları", LAMP); t = (R-E-250)/(D+500)
    for x in (-6000, 0, 6000): s.px("skylight", ccw([(-3900, R-3900*t-60), (-3900, R-3900*t+70), (-1500, R-1500*t+70), (-1500, R-1500*t-60)]), x-650, x+650, note="Çatı ışıklığı" if x < 0 else "")
    v = c.part("vents", "havalandırma kaideleri", DARK); tb = c.part("turbines", "dönen havalandırma", STEEL)
    v.cyl("vent", 420, R-300, R+350, 6, -3000, 0, "Baca kaidesi"); v.cyl("vent", 420, R-300, R+350, 6, 3000, 0)
    tb.cone("turbine_low", 380, R+360, 640, R+700, 7, -3000, 0, "Dönen havalandırma"); tb.cone("turbine_top", 640, R+700, 260, R+1060, 7, -3000, 0); c.move("turbine", ["turbines"], "spin", (-3000, 0, R+700), (0, 0, 1), 260)
    tc = c.part("turbine_b", "ikinci havalandırma", STEEL); tc.cone("turbine_low", 380, R+360, 640, R+700, 7, 3000, 0); tc.cone("turbine_top", 640, R+700, 260, R+1060, 7, 3000, 0); c.move("turbine_b", ["turbine_b"], "spin", (3000, 0, R+700), (0, 0, 1), -230)
    y = c.part("edge", "rampa uyarı kenarı", YELLOW); y.box("edge", -9330, 9330, -6230, -6000, 900, 1070, note="Sarı rampa kenarı")
    n = c.part("steps", "rampa merdiveni", CONC2)
    for i in range(3): n.box("step", 9305, 9305+(3-i)*330, -5900, -4700, i*330, (i+1)*330-4, note="Rampa merdiveni" if i == 0 else "")
    w = c.part("wall_lamps", "duvar lambaları", LAMP)
    for x in (-3000, 3000): w.box("wall_lamp", x-350, x+350, -D-330, -D+20, 6020, 6250, note="Duvar lambası" if x < 0 else "")
    return c

def stack():
    c = Prop("stack", "Konteyner yığını", BIG, "topple"); Z = CH+6; F, B = -CW/2-60, CW/2+60
    T = (("a", BLUE, -3050, F, 0, L20, 4), ("b", GREEN, 3050, F, 0, L20, 4), ("c", DARK, 0, B, 0, L40, 6), ("d", RUST, 0, F, 1, L40, 7), ("e", GREY, -2900, B, 1, L20, 4), ("f", YELLOW, 3200, B, 1, L20, 4), ("g", BLUE, 2700, F+140, 2, L20, 4), ("h", RUST, -3200, B-60, 2, L20, 4))
    for n, col, x, y, t, l, k in T: container(cbox(c, "box_"+n, "konteyner", col), x, y, t*Z, "x", l, k, "Konteyner")
    q = c.part("locks", "kapı kilitleri", BLACK)
    for x, y, t, l, s in ((3050, F, 0, L20, 1), (0, F, 1, L40, 1), (3200, B, 1, L20, 1), (2700, F+140, 2, L20, 1), (-3050, F, 0, L20, -1)): doors(q, x, y, t*Z, s, "x", l, "Kapı kilitleri" if x == 3050 else "")
    w = c.part("marks", "geometrik işaretler", WHITE); arrows(w, (-4900, -3700, -2500), Z+650, 1250, 1200, F-CW/2-30, F-CW/2+110, "Yan yüzde yön okları")
    y = c.part("panel", "sarı blok", YELLOW); y.py("wedge", [(2600, Z+350), (4300, Z+350), (5400, Z+2200), (3700, Z+2200)], F-CW/2-30, F-CW/2+110, note="Eğik sarı blok"); y.py("wedge", [(-4600, 500), (-3600, 500), (-2700, 2000), (-3700, 2000)], F-CW/2-30, F-CW/2+110)
    return c

def quaycrane():
    c = Prop("quaycrane", "Rıhtım vinci", BIG, "topple"); G = "#2C6E8E"
    f = c.part("feet", "beton ayaklar", CONC); l = c.part("portal", "portal ayak", DARK); 
    for x in (-1, 1):
        for y in (-1, 1): f.box("foot", x*2300-500, x*2300+500, y*2300-500, y*2300+500, 0, 500, note="Beton ayak" if x+y == -2 else ""); strut(l, "portal_leg", (x*2300, y*2300, 505), (x*1250, y*1250, 4700), 460, note="Eğik portal ayağı" if x+y == -2 else "")
    l.box("portal_ring", -1750, 1750, -1750, 1750, 4705, 5300, note="Portal başlığı")
    y = c.part("stripe", "uyarı kuşağı", YELLOW); y.box("stripe", -1790, 1790, -1790, 1790, 4900, 5130, note="Sarı uyarı kuşağı")
    s = c.part("slew", "döner tabla", BLACK); s.cyl("slew", 1350, 5310, 5800, 10, note="Döner tabla")
    h = c.part("house", "makine dairesi", G); h.box("house", -3300, 700, -1300, 1300, 5805, 8300, note="Makine dairesi"); w = c.part("ballast", "karşı ağırlık", CONC2); w.box("ballast", -4300, -3310, -1450, 1450, 5850, 7700, note="Karşı ağırlık")
    r = c.part("roof", "çatı ve menfezler", DARK); r.box("roof", -3400, 800, -1400, 1400, 8305, 8520, note="Çatı"); r.box("louvre", -2900, -1300, -1350, 1350, 6500, 7600, note="Havalandırma")
    b = c.part("cab", "kumanda kabini", WHITE); b.box("cab", 800, 2300, -1900, -500, 6300, 8300, note="Kumanda kabini"); g = c.part("cab_glass", "kabin camı", GLASS); g.box("cab_glass", 950, 2350, -1950, -450, 6900, 8000, note="Kabin camı")
    A, B = (900, 6400), (10700, 14600); a = c.part("jib", "eğik kol", YELLOW, steel=True); k = c.part("jib_lace", "kol kafesi", "#D9A81F", steel=True); e = (B[0]-A[0], B[1]-A[1]); n = math.hypot(*e); m = (-e[1]/n, e[0]/n); P = lambda t, q: (A[0]+e[0]*t+m[0]*q, A[1]+e[1]*t+m[1]*q)
    for v in (-480, 480): bary(a, "chord_low", P(0, -250), P(1, -250), 150, v-75, v+75, "Kol borusu" if v < 0 else "")
    bary(a, "chord_top", P(.06, 420), P(1, 60), 150, -75, 75, "Üst boru"); bary(a, "jib_head", P(.97, -420), P(.97, 330), 420, -555, 555, "Kol başı"); bary(a, "jib_foot", P(0, -380), P(.07, -380), 300, -550, 550)
    for v in (-300, 300): zig(k, "py", "jib_zig", P(.04, 40), P(.97, -110), 290, 9, 130, v-40, v+40, "Kafes örgüsü" if v < 0 else "")
    t = c.part("mast", "tepe kulesi", G); 
    for v in (-700, 700): bary(t, "mast_leg", (-2600, 8520), (-700, 12300), 300, v-130, v+130, "Tepe kulesi" if v < 0 else ""); bary(t, "mast_leg", (300, 8520), (-650, 12300), 260, v-125, v+125)
    t.box("mast_head", -1000, -300, -900, 900, 12200, 12650)
    q = c.part("ropes", "gergi ve halat", BLACK, steel=True); bary(q, "luff_rope", (-650, 12500), P(.93, 150), 90, -330, -250, "Kol halatı"); bary(q, "luff_rope", (-650, 12500), P(.93, 150), 90, 250, 330)
    x = P(.985, -420)[0]; q.box("hoist_rope", x-40, x+40, -40, 40, 7600, P(.985, -420)[1]+200, note="Kaldırma halatı")
    o = c.part("hook", "kanca bloğu", RUST); o.box("hook_block", x-260, x+260, -200, 200, 6900, 7605, note="Kanca bloğu"); o.py("hook", ccw([(x-60, 6900), (x+60, 6900), (x+60, 6650), (x+220, 6500), (x+220, 6700), (x+330, 6700), (x+330, 6400), (x+180, 6250), (x-60, 6250), (x-170, 6420), (x-60, 6600)]), -70, 70, note="Kanca")
    d = c.part("ladder", "merdiven", STEEL, steel=True); 
    for v in (-260, 200): d.box("ladder_rail", v, v+60, -1950, -1890, 300, 5400, note="Merdiven" if v < 0 else "")
    for i in range(7): d.box("rung", -205, 205, -1945, -1895, 800+i*640, 850+i*640)
    for z in (4950,): d.box("ladder_tie", -260, 260, -1900, -1740, z, z+80)
    p = c.part("beacon", "ikaz ışığı", RED); p.cone("beacon", 200, 12655, 130, 13000, 6, -650, 0, "İkaz ışığı")
    c.move("slew", ["slew", "house", "ballast", "roof", "cab", "cab_glass", "jib", "jib_lace", "mast", "ropes", "hook", "beacon"], "swing", (0, 0, 5500), (0, 0, 1), 24, .05)
    return c

def fueltank():
    c = Prop("fueltank", "Yakıt tankı", BIG, "burst"); R = 3300; Z = (450, 2700, 4950, 7200)
    b = c.part("bund", "taşma havuzu", CONC); b.box("pad", -4700, 4700, -4700, 4700, 0, 300, note="Beton zemin"); 
    for s in (-1, 1): b.box("bund_wall", -4700, 4700, *sorted((s*4700, s*4400)), 305, 1100, note="Taşma duvarı" if s < 0 else ""); b.box("bund_side", *sorted((s*4700, s*4400)), -4390, 4390, 305, 1100)
    y = c.part("curb", "uyarı kenarı", YELLOW); y.box("curb", -4730, 4730, -4730, -4660, 850, 1130, note="Sarı uyarı kenarı")
    for i in range(3): c.part("shell_%d" % i, "çelik halka", WHITE if i != 1 else "#E4E8EE").cyl("shell", R-i*4, Z[i], Z[i+1]-70, 14, note="Tank halkası")
    k = c.part("rings", "takviye halkaları", GREY)
    for i, z in enumerate(Z): k.cyl("ring", R+80, z-70 if i else z-145, z-5, 14, note="Takviye halkası" if i == 0 else "")
    d = c.part("roof", "konik çatı", GREY); d.cone("roof", R+40, 7200, 500, 8250, 14, note="Konik çatı"); v = c.part("vent", "havalandırma", DARK); v.cyl("vent", 300, 8200, 8700, 8, note="Buhar bacası"); v.cone("vent_cap", 480, 8705, 160, 8960, 8)
    r = c.part("band", "kırmızı kuşak", RED); r.cyl("band", R+28, 3500, 4250, 14, note="Kırmızı kuşak")
    w = c.part("marks", "baklava levha", YELLOW); w.py("diamond", ccw([(0, 5150), (900, 6050), (0, 6950), (-900, 6050)]), -R-130, -R+150, note="Baklava uyarı levhası"); q = c.part("flame", "levha işareti", BLACK); q.py("drop", ccw([(0, 6600), (330, 6000), (230, 5650), (-230, 5650), (-330, 6000)]), -R-160, -R-120, note="Damla işareti")
    s = c.part("stairs", "tank merdiveni", DARK, steel=True); s.px("stair", ccw([(-3600, 305), (-3000, 305), (2500, 7050), (2500, 7300), (1900, 7300), (-3600, 550)]), R+150, R+850, note="Yandan çıkan merdiven"); s.box("platform", 1900, R+850, 1900, 3300, 7230, 7320, note="Üst sahanlık")
    s.box("stair_post", R+700, R+850, 2900, 3050, 305, 7230, note="Sahanlık direği"); s.box("stair_post", R+700, R+850, 400, 550, 305, 4900)
    h = c.part("rails", "korkuluk", YELLOW, steel=True); h.px("stair_rail", ccw([(-3300, 1250), (-3300, 1340), (1950, 8310), (1950, 8210)]), R+780, R+850, note="Merdiven korkuluğu"); h.box("top_rail", R+780, R+850, 1900, 3300, 8210, 8300); h.box("top_rail", 1900, R+775, 3230, 3300, 8210, 8300)
    for p in ((R+780, 1900), (R+780, 3230), (1900, 3230)): h.box("rail_post", p[0], p[0]+70, p[1], p[1]+70, 7325, 8205)
    for t in (.05, .35, .65): a = -3300+5250*t; e = 1290+6970*t; h.box("rail_post", R+785, R+845, a, a+60, e-1000, e)
    g = c.part("pipes", "boru hattı", STEEL, steel=True); g.py("outlet", ngon(230, 8, -1700, 900), -5200, -2500, note="Çıkış borusu"); g.py("flange", ngon(380, 8, -1700, 900), -5300, -5190); g.cyl("riser", 200, 1000, 2100, 8, -1700, -4100, "Vana gövdesi"); g.py("outlet", ngon(170, 8, 1500, 800), -5000, -2500); g.py("flange", ngon(290, 8, 1500, 800), -5080, -4990)
    o = c.part("wheel", "vana çarkı", RED); ring(o, "handwheel", 300, 430, 2130, 2220, 8, -1700, -4100, "Vana çarkı"); o.box("wheel_bar", -2070, -1330, -4145, -4055, 2110, 2200); c.move("valve", ["wheel"], "spin", (-1700, -4100, 2170), (0, 0, 1), 500, 1, "hit")
    return c

def lamp():
    c = Prop("lamp", "Liman lambası", BIG, "topple")
    b = c.part("foot", "beton kaide", CONC); b.taper("foot", (-900, 900, -900, 900), 0, (-620, 620, -620, 620), 1100, "Beton kaide"); y = c.part("guard", "uyarı kuşağı", YELLOW); y.box("guard", -930, 930, -930, 930, 150, 420, note="Sarı kuşak")
    p = c.part("mast_low", "direk altı", STEEL, steel=True); p.cone("mast_low", 330, 1105, 270, 5800, 8, note="Direğin altı"); q = c.part("mast_mid", "direk ortası", GREY, steel=True); q.cone("mast_mid", 265, 5960, 210, 10400, 8, note="Direğin ortası"); r = c.part("mast_top", "direk üstü", STEEL, steel=True); r.cone("mast_top", 205, 10560, 150, 14800, 8, note="Direğin üstü")
    k = c.part("collars", "ek flanşları", DARK)
    for z, a in ((5805, 400), (10405, 330)): k.cyl("collar", a, z, z+150, 8, note="Ek flanşı" if a == 400 else "")
    k.box("panel", -260, 260, -520, -300, 1300, 2500, note="Elektrik dolabı")
    h = c.part("head", "lamba çerçevesi", DARK, steel=True); h.box("cross_arm", -2500, 2500, -110, 110, 14300, 14560, note="Lamba kolu"); h.box("cross_arm_b", -110, 110, -1500, 1500, 14565, 14760); h.cyl("crown", 420, 14805, 15000, 8)
    s = c.part("cases", "projektör kasaları", BLACK); l = c.part("lights", "projektörler", LAMP)
    for i, x in enumerate((-2100, -900, 900, 2100)):
        for v in (-1, 1): s.px("case", ccw([(v*120, 13600), (v*640, 13450), (v*690, 14150), (v*300, 14300)]), x-430, x+430, note="Projektör kasası" if i == 0 and v < 0 else ""); l.px("light", ccw([(v*645, 13500), (v*720, 13480), (v*880, 14110), (v*805, 14130)]), x-360, x+360, note="Işık veren yüz" if i == 0 and v < 0 else "")
    d = c.part("ladder", "merdiven", GREY, steel=True)
    for x in (-230, 180): d.box("ladder_rail", x, x+50, 400, 450, 1000, 13700, note="Bakım merdiveni" if x < 0 else "")
    for i in range(10): d.box("rung", -185, 185, 405, 445, 1700+i*1250, 1750+i*1250)
    e = c.part("beacon", "tepe ışığı", RED); e.cone("beacon", 200, 15005, 120, 15400, 6, note="Tepe ışığı"); c.move("beacon", ["beacon"], "pulse", (0, 0, 15200), (0, 0, 1), .3, .9)
    f = c.part("flag", "yarış flaması", RUST); f.py("flag", [(330, 7000), (1450, 7500), (1450, 9700), (330, 9700)], -28, 28, note="Eğik kesim flama"); g = c.part("flag_mark", "flama okları", WHITE)
    for z in (7900, 8800): g.py("chev", ccw([(520, z-100), (860, z-100), (1220, z+230), (860, z+560), (520, z+560), (860, z+230)]), -48, 48)
    c.move("flag", ["flag", "flag_mark"], "swing", (260, 0, 9700), (0, 0, 1), 12, .6); k.box("bracket", 100, 1500, -40, 40, 9710, 9790, note="Flama kolu"); 
    return c

def customs():
    c = Prop("customs", "Gümrük kulübesi", BIG, "break")
    p = c.part("island", "beton ada", CONC); p.pz("island", [(-2600, -1500), (2900, -1500), (3500, 0), (2900, 1500), (-2600, 1500)], 0, 260, note="Beton ada"); y = c.part("curb", "uyarı bordürü", YELLOW); y.pz("curb", [(2300, -1530), (2930, -1530), (3540, 0), (2930, 1530), (2300, 1530)], 90, 285, note="Sarı burun")
    b = c.part("wall_low", "alt duvarlar", BLUE); b.box("wall_back", -2000, 1000, 1000, 1150, 265, 1350, note="Alt duvar"); b.box("wall_front", -2000, 1000, -1150, -1000, 265, 1350); b.box("wall_side", -2000, -1850, -990, 990, 265, 1350); b.box("wall_side", 850, 1000, -990, 990, 265, 1350)
    g = c.part("glass", "camlar", "#4F7FA3"); g.box("pane", -1800, 800, -1110, -1060, 1355, 2550, note="Kulübe camları"); g.box("pane", -1800, 800, 1060, 1110, 1355, 2550); g.box("pane_side", 900, 950, -900, 900, 1355, 2550); g.box("pane_side", -1950, -1900, -900, 900, 1355, 2550)
    w = c.part("posts", "köşe dikmeleri", WHITE)
    for x in (-2000, 800):
        for v in (-1150, 950): w.box("corner", x, x+200, v, v+200, 1355, 2590, note="Köşe dikmesi" if x < 0 and v < 0 else "")
    w.box("mullion", -560, -440, -1130, -1040, 1355, 2590)
    r = c.part("roof", "geniş çatı", DARK); r.box("roof", -2500, 1900, -1700, 1700, 2600, 2860, note="Geniş düz çatı"); e = c.part("fascia", "çatı alnı", RUST); e.box("fascia", -2540, 1940, -1740, -1660, 2640, 2960, note="Turuncu çatı alnı"); e.box("fascia_side", 1860, 1940, -1655, 1700, 2640, 2960)
    s = c.part("sign", "çatı panosu", BLACK); s.box("sign", -1700, 1000, -300, -140, 2865, 3900, note="Çatı panosu"); m = c.part("sign_mark", "pano okları", YELLOW); arrows(m, (-1450, -600, 250), 3030, 700, 640, -350, -290, "Pano okları")
    d = c.part("desk", "masa ve kapı", STEEL); d.box("desk", -1700, 700, -950, -450, 900, 960, note="Masa"); d.box("door", -1500, -700, 1155, 1200, 270, 2300, note="Kapı"); d.box("ac", -1200, -300, 500, 1300, 2865, 3400, note="Klima")
    q = c.part("gate_post", "bariyer motoru", YELLOW); q.box("gate_post", 1500, 2050, -300, 300, 265, 1250, note="Bariyer motoru")
    a = c.part("arm", "bariyer kolu", WHITE); a.box("arm", 1700, 1850, -5300, 700, 900, 1040, note="Yola uzanan bariyer kolu"); k = c.part("arm_marks", "kol şeritleri", RED)
    for i in range(4): k.box("arm_mark", 1690, 1860, -5000+i*1150, -4450+i*1150, 890, 1050, note="Kırmızı kol şeridi" if i == 0 else "")
    k.box("counter", 1640, 1910, 700, 1050, 780, 1160); c.move("arm", ["arm", "arm_marks"], "hinge", (1775, 0, 970), (1, 0, 0), -78, 1, "event")
    l = c.part("signal_case", "ışık direği", BLACK, steel=True); l.box("signal_post", 2420, 2520, -60, 40, 265, 2500, note="Işık direği"); l.box("signal_case", 2260, 2680, -170, 60, 2505, 3350, note="İkili ışık")
    t = c.part("signal_red", "kırmızı ışık", "#FF2E2A"); t.py("lens", ngon(140, 8, 2470, 3130), -215, -165, note="Kırmızı ışık"); u = c.part("signal_green", "yeşil ışık", "#22D67F"); u.py("lens", ngon(140, 8, 2470, 2730), -215, -165, note="Yeşil ışık")
    o = c.part("bollards", "koruma babaları", RUST)
    for v in (-1150, 1150): o.cyl("bollard", 150, 265, 1300, 8, 2650, v, "Koruma babası" if v < 0 else "")
    f = c.part("lamp", "saçak lambası", LAMP); f.box("lamp", -1800, 700, -1500, -1300, 2520, 2595, note="Saçak lambası")
    return c

def pallets():
    c = Prop("pallets", "Palet yığını", BIG, "break")
    a, b = c.part("boards", "palet tahtaları", WOOD), c.part("blocks", "palet takozları", WOOD2)
    def pallet(x, y, z, note=""):
        for i, u in enumerate((-430, 0, 430)): b.box("runner", x-600, x+600, y+u-60, y+u+60, z, z+100, note="Palet takozu" if note and i == 0 else "")
        a.box("deck", x-610, x+610, y-510, y-190, z+102, z+142, note=note); a.box("deck", x-610, x+610, y-160, y+160, z+102, z+142); a.box("deck", x-610, x+610, y+190, y+510, z+102, z+142)
    for i in range(6): pallet(-1500+(i % 3-1)*35, 0, i*146, "Üst üste paletler" if i == 0 else "")
    for x in (0, 1500): pallet(x, 0, 0)
    g = c.part("tied_load", "bağlı yük", BLUE); g.box("tied_load", -540, 540, -450, 450, 146, 1450, note="Örtülü yük"); s = c.part("straps", "yük kayışları", YELLOW)
    for x in (-300, 220): s.box("strap", x, x+80, -465, 465, 140, 1465, note="Yük kayışı" if x < 0 else "")
    d = c.part("cases", "kasalar", RUST); d.box("case", 960, 1480, -450, 450, 146, 780, note="Sert kasalar"); d.box("case", 1520, 2040, -450, 450, 146, 780); e = c.part("cases_top", "üst kasa", GREY); e.box("case_top", 1100, 1900, -430, 430, 786, 1330, note="Üst kasa")
    k = c.part("case_trim", "kasa köşebentleri", BLACK); k.box("trim", 950, 2050, -460, 460, 430, 500, note="Kasa kuşağı"); k.box("trim", 1090, 1910, -440, 440, 1020, 1080)
    t = c.part("leaning", "yaslanmış palet", WOOD); t.px("lean_board", ccw([(-1000, 0), (-930, 0), (-570, 1130), (-640, 1150)]), -2050, -1750, note="Yaslanmış palet"); t.px("lean_board", ccw([(-1000, 0), (-930, 0), (-570, 1130), (-640, 1150)]), -1650, -1350); t.px("lean_board", ccw([(-1000, 0), (-930, 0), (-570, 1130), (-640, 1150)]), -1250, -950)
    n = c.part("lean_beam", "yaslanmış palet kirişi", WOOD2); 
    for h in (.15, .75): v = -930+360*h; n.box("lean_beam", -2050, -950, v-5, v+90, 1130*h, 1130*h+90)
    return c

def bollard():
    c = Prop("bollard", "Halat babası", SMALL, "solid")
    p = c.part("plate", "çelik taban", DARK); p.box("plate", -900, 900, -420, 420, 0, 110, note="Çelik taban"); b = c.part("posts", "döküm babalar", BLACK); y = c.part("caps", "sarı başlıklar", YELLOW)
    for x in (-480, 480): b.cone("post", 230, 112, 190, 800, 8, x, 0, "Döküm baba" if x < 0 else ""); y.cone("cap", 200, 802, 300, 900, 8, x, 0, "Halatı tutan başlık" if x < 0 else ""); y.cone("cap_top", 300, 900, 170, 1010, 8, x, 0)
    pn = c.part("pin", "yatay pim", STEEL); pn.px("cross", ngon(95, 6, 0, 480), -900, 900, note="Yatay pim"); r = c.part("rope", "halat sarımı", ROPE)
    for i, z in enumerate((130, 250, 370)): r.cyl("rope", 330-i*12, z, z+112, 8, -480, 0, "Halat sarımı" if i == 0 else "")
    r.py("mooring", ccw([(-200, 180), (-200, 290), (1450, 110), (1450, 0)]), 210, 320, note="Uzanan halat"); r.cyl("coil", 420, 0, 90, 8, 1500, 100, "Yerdeki kangal"); r.cyl("coil", 330, 90, 175, 8, 1520, 90)
    return c

def chainfence():
    c = Prop("chainfence", "Zincir çit", SMALL, "break"); xs = (-3000, -1000, 1000, 3000)
    f = c.part("feet", "beton ayaklar", CONC); p = c.part("posts", "dikmeler", RUST); w = c.part("bands", "beyaz bantlar", WHITE); h = c.part("chain", "zincirler", STEEL, steel=True)
    for i, x in enumerate(xs):
        f.box("foot", x-230, x+230, -230, 230, 0, 170, note="Beton ayak" if i == 0 else ""); p.box("post", x-75, x+75, -75, 75, 172, 1140, note="Dikme" if i == 0 else ""); w.box("band", x-86, x+86, -86, 86, 780, 930, note="Reflektör bandı" if i == 0 else "")
    for i in range(3):
        a, b = xs[i]+60, xs[i+1]-60
        for k, z in enumerate((1010, 620)):
            t = [a, a+(b-a)*.3, a+(b-a)*.7, b]; s = [0, -150, -150, 0]; h.py("chain", ccw([(x, z+v-30) for x, v in zip(t, s)]+[(x, z+v+30) for x, v in zip(t[::-1], s[::-1])]), -26, 26, note="Sarkan zincir" if i+k == 0 else "")
    m = c.part("plate", "uyarı levhası", YELLOW); m.box("plate", -420, 420, -60, -30, 480, 900, note="Uyarı levhası"); n = c.part("plate_mark", "levha şeritleri", BLACK)
    for x in (-330, -80, 170): n.py("slash", [(x, 510), (x+110, 510), (x+210, 870), (x+100, 870)], -78, -55)
    c.move("chain", ["chain", "plate", "plate_mark"], "swing", (0, 0, 1010), (1, 0, 0), 9, .8)
    return c

def buoys():
    c = Prop("buoys", "Şamandıra dizisi", SMALL, "topple")
    b = c.part("cradle", "ahşap kızak", WOOD2); b.box("skid", -2500, 2500, -520, -320, 0, 200, note="Ahşap kızak"); b.box("skid", -2500, 2500, 320, 520, 0, 200)
    for i, (n, col, x, k) in enumerate((("red", RED, -1650, 1.0), ("green", GREEN, 0, 1.12), ("yellow", YELLOW, 1650, 1.0))):
        p = c.part(n, "çelik şamandıra", col); p.cone("float_low", 480*k, 202, 760*k, 520, 8, x, 0, "Yüzer gövde"); p.cyl("float", 760*k, 520, 900, 8, x, 0); p.cone("tower", 420*k, 900, 170*k, 2150*k, 4, x, 0, "Daralan kule")
    d = c.part("tops", "tepe levhaları", DARK); l = c.part("lights", "seyir ışıkları", LAMP); w = c.part("bands", "beyaz kuşaklar", WHITE)
    for x, k in ((-1650, 1), (0, 1.12), (1650, 1)): d.box("top_plate", x-230*k, x+230*k, -230*k, 230*k, 2152*k, 2230*k, note="Tepe levhası" if x < 0 else ""); l.cyl("light", 130, 2235*k, 2480*k, 6, x, 0, "Seyir ışığı" if x < 0 else ""); w.cyl("band", 775*k, 640, 780, 8, x, 0, "Beyaz kuşak" if x < 0 else "")
    c.move("lights", ["lights"], "pulse", (0, 0, 2450), (0, 0, 1), .06, 1.1)
    return c

def reel():
    c = Prop("reel", "Kablo makarası", SMALL, "break"); R, Z = 1050, 1150
    b = c.part("stand", "çelik sehpa", DARK, steel=True)
    for x in (-760, 660): b.px("stand", ccw([(-900, 0), (-700, 0), (0, 1000), (700, 0), (900, 0), (110, 1260), (-110, 1260)]), x, x+100, note="Üçgen sehpa" if x < 0 else "")
    for y in (-850, 750): b.box("stand_tie", -655, 655, y, y+100, 0, 110)
    f = c.part("flanges", "makara yanakları", RUST); f.px("flange", ngon(R, 12, 0, Z), -620, -530, note="Makara yanağı"); f.px("flange", ngon(R, 12, 0, Z), 530, 620)
    k = c.part("cable", "sarılı kablo", BLACK); 
    for i in range(3): k.px("cable", ngon(780 if i != 1 else 820, 10, 0, Z), -525+i*352, -178+i*352, note="Sarılı kablo" if i == 0 else "")
    w = c.part("spokes", "yanak kolları", WHITE)
    for a in range(3): 
        t = a*math.pi/3; u, v = math.cos(t), math.sin(t); q = [(u*690+v*70, Z+v*690-u*70), (u*690-v*70, Z+v*690+u*70), (-u*690-v*70, Z-v*690+u*70), (-u*690+v*70, Z-v*690-u*70)]; w.px("spoke", ccw(q), -640, 640, note="Yanak kolları" if a == 0 else "")
    h = c.part("hub", "mil", YELLOW); h.px("hub", ngon(150, 6, 0, Z), -800, 800, note="Mil"); c.move("reel", ["flanges", "cable", "spokes"], "spin", (0, 0, Z), (1, 0, 0), 520, 1, "hit")
    return c

def crate():
    c = Prop("crate", "Sandık", SMALL, "break")
    b = c.part("body", "tahta gövde", WOOD); b.box("body", -950, 950, -700, 700, 105, 1385, note="Tahta gövde"); f = c.part("battens", "çerçeve", WOOD2)
    for z in (90, 1250): f.box("frame", -1000, 1000, -750, 750, z, z+150, note="Çevre kuşağı" if z == 90 else "")
    for x in (-1000, 860):
        f.box("frame_post", x, x+140, -745, 745, 245, 1245)
    f.py("diagonal", [(-855, 245), (-680, 245), (855, 1245), (680, 1245)], -740, 740, note="Çapraz tahta")
    k = c.part("skids", "ayak kirişleri", DARK)
    for x in (-700, 540): k.box("skid", x, x+160, -720, 720, 0, 88, note="Forklift kirişi" if x < 0 else "")
    t = c.part("top", "üst sandık", "#96693C"); t.box("top_box", -650, 350, -450, 500, 1405, 2050, note="Üstteki küçük sandık"); u = c.part("top_band", "çelik çember", STEEL)
    for x in (-460, 80): u.box("strap", x, x+80, -462, 512, 1402, 2062, note="Çelik çember" if x < 0 else "")
    m = c.part("mark", "yük işareti", RUST); m.py("arrow_up", ccw([(420, 420), (560, 420), (560, 640), (680, 640), (490, 840), (300, 640), (420, 640)]), -775, -690, note="Yukarı ok"); m.py("arrow_up", ccw([(-560, 760), (-420, 760), (-420, 980), (-300, 980), (-490, 1180), (-680, 980), (-560, 980)]), -775, -690)
    return c

def drumlight():
    c = Prop("drumlight", "Işıklı duba", SMALL, "topple")
    f = c.part("foot", "kauçuk taban", BLACK); f.cyl("foot", 480, 0, 130, 8, note="Ağır kauçuk taban"); r = c.part("body", "turuncu gövde", "#F0622A"); w = c.part("bands", "reflektör bantlar", WHITE)
    R = lambda z: 370-90*(z-130)/950
    for i, (a, b) in enumerate(((132, 330), (505, 700), (875, 1080))): r.cone("drum", R(a), a, R(b), b, 8, note="Turuncu gövde" if i == 0 else "")
    for i, (a, b) in enumerate(((332, 503), (702, 873))): w.cone("band", R(a)-6, a, R(b)-6, b, 8, note="Beyaz reflektör bant" if i == 0 else "")
    k = c.part("neck", "lamba yuvası", DARK); k.cyl("neck", 190, 1082, 1180, 8, note="Lamba yuvası")
    l = c.part("light", "yanıp sönen lamba", "#FFC24A"); l.cone("light", 160, 1182, 190, 1300, 8, note="Yanıp sönen lamba"); l.cone("light_top", 190, 1300, 110, 1460, 8); c.move("light", ["light"], "pulse", (0, 0, 1300), (0, 0, 1), .22, 1.8)
    return c

ALL = [crane, arch, ship, warehouse, stack, quaycrane, fueltank, lamp, customs, pallets, bollard, chainfence, buoys, reel, crate, drumlight]
PLACES = {"crane": (-24000, 0), "arch": (0, 0), "ship": (29000, 3000), "warehouse": (-24000, -30000), "stack": (-6500, -27000), "quaycrane": (5000, -26000), "fueltank": (21000, -27000), "lamp": (28500, -27000),
          "customs": (34500, -26000), "pallets": (-24000, -41000), "bollard": (-19500, -41000), "chainfence": (-13500, -41000), "buoys": (-6500, -41000), "reel": (-1500, -41000), "crate": (2000, -41000), "drumlight": (5000, -41000)}
if __name__ == "__main__": main(ALL, "Liman çevresi", PLACES)
