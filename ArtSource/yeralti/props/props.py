"""Yer Altı Suları çevresi: su basmış mağara ve terk edilmiş su tüneli. mm; üst +Z, yola bakan yüz -Y, taban z = 0. Yazı ve gerçek marka yok.
Maden'den farkı: açık ocak makinesi ve cevher yok; ıslak kaya, kristal, tünel betonu, pompa ve boru var.
Kırılan modellerde her kütle ayrı katıdır (aralarında 5 mm). Patlayanlar sivil donanım: buhar kazanı ve jeneratör."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
ROCK, ROCK2, ROCK3, WET = "#3E4A66", "#2F3A55", "#54617F", "#25304A"
CONC, CONC2, STEEL, IRON, DARK, INK = "#8C97A0", "#6B7680", "#A7B4BF", "#566370", "#2C3540", "#1B222C"
TEAL, TEAL2, ICE, DEEP, VIO = "#1FBFB4", "#138F93", "#B9FFF4", "#0E5F70", "#6A4BC4"
YEL, ORANGE, RED, WHITE, LIT, WARM, GREEN = "#F2C22A", "#E8702A", "#D9322E", "#E9EFF3", "#FFE7A6", "#FF9A2E", "#2F7D6B"
MEDIUM = 800

def ccw(p): return p if sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p))) > 0 else p[::-1]
def beam(p, face, n, a, b, w, lo, hi, note=""):
    L = math.hypot(b[0]-a[0], b[1]-a[1]); u, v = -(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2
    getattr(p, face)(n, ccw([(round(x), round(z)) for x, z in ((a[0]+u, a[1]+v), (b[0]+u, b[1]+v), (b[0]-u, b[1]-v), (a[0]-u, a[1]-v))]), lo, hi, note=note)
def chev(x, z0, h, w, s=1): return ccw([(x+s*u, z0+v) for u, v in ((0, 0), (w*.5, 0), (w, h/2), (w*.5, h), (0, h), (w*.5, h/2))])
def slant(x, z0, z1, w, k=.5): d = (z1-z0)*k; return [(x, z0), (x+w, z0), (x+w+d, z1), (x+d, z1)]
def cham(w, d, c): return [(-w+c, -d), (w-c, -d), (w, -d+c), (w, d-c), (w-c, d), (-w+c, d), (-w, d-c), (-w, -d+c)]
def at(q, x, y): return [(a+x, b+y) for a, b in q]
SHAPES = [[(-10, -3), (-5, -9), (4, -10), (10, -4), (9, 5), (2, 10), (-7, 8)], [(-9, -6), (0, -10), (8, -7), (10, 2), (5, 9), (-4, 10), (-10, 4)], [(-10, -5), (-3, -10), (7, -8), (10, 0), (6, 8), (-2, 9), (-9, 6)]]
def crag(p, n, x, y, w, d, levels, s=0, note=""):
    """Islak kaya: levels = [(z, ölçek, dx, dy)]; aynı çokgen ölçeklendiği için yan yüzler düzdür."""
    q = lambda k, dx, dy: [(round(x+dx+a*w/20*k, 2), round(y+dy+b*d/20*k, 2)) for a, b in SHAPES[s % 3]]
    for i, ((z0, k0, a0, b0), (z1, k1, a1, b1)) in enumerate(zip(levels, levels[1:])): p.loft(n, f"xy({z0:g})", q(k0, a0, b0), f"xy({z1:g})", q(k1, a1, b1), note=note if i == 0 else "")
def crystal(p, x, y, z0, h, r, lx=0, ly=0, k=6, tip=.26, ph=.5, note="", n="crystal", cut=.14):
    """Eğik altıgen kristal: düz prizma + sivri uç. lx, ly = tepedeki kayma (mm)."""
    hb = round(h*(1-tip)); f = 1-tip; q = lambda s, t: ngon(r*s, k, x+lx*t, y+ly*t, ph)
    p.loft(n, f"xy({z0:g})", q(.86, 0), f"xy({z0+hb:g})", q(1, f), note=note); p.loft(n+"_tip", f"xy({z0+hb:g})", q(1, f), f"xy({z0+h:g})", q(cut, 1))
def ringy(p, n, x, z, r0, r1, k, y0, y1, note="", a0=0, a1=None):
    """Y ekseninde halka: k düz dilim."""
    A, B = ngon(r1, k, x, z), ngon(r0, k, x, z)
    for i in range(a0, k if a1 is None else a1): j = (i+1) % k; p.py(n, ccw([A[i], A[j], B[j], B[i]]), y0, y1, note=note if i == a0 else "")
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note=""): p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), note=note)
def rail(p, x0, x1, y, z, m, h=1000, t=60):
    for i in range(m): x = x0+(x1-x0-t)*i/(m-1); p.box("rail_post", round(x), round(x)+t, y, y+t, z, z+h, note="Korkuluk" if i == 0 else "")
    p.box("rail_top", x0, x1, y-6, y+t+6, z+h+2, z+h+62)

# ---------- işaret ve kemer
def crystal_hero():
    c = Prop("crystal_hero", "Dev kristal kümesi", HERO, "topple")
    b = c.part("bed", "ıslak kaya taban", ROCK2); crag(b, "bed", 0, 0, 13000, 10000, [(0, 1, 0, 0), (1500, .93, 0, 0), (2600, .7, 200, 200)], 0, "Kaya taban")
    b2 = c.part("bed_blocks", "taban blokları", ROCK)
    for i, (x, y, w, h) in enumerate(((-5600, -3300, 3000, 1900), (5300, -3000, 3400, 2300), (5600, 2600, 3000, 3100), (-5400, 2900, 3200, 2700), (400, -4300, 2600, 1300))): crag(b2, "block", x, y, w, w*.85, [(0, .85, 0, 0), (h*.55, 1, 0, 0), (h, .55, 80, 60)], i, "Kaya blok" if i == 0 else "")
    # ana kristal üç parça: kırılınca ayrılır
    def big(tag, x, y, z0, H, r, lx, ly, cols, cuts, ph=.5):
        L = [z0]+[round(z0+H*u) for u in cuts]+[z0+H]; q = lambda s, z, g=0: ngon(r*s, 6, x+lx*(z-z0)/H, y+ly*(z-z0)/H, ph)
        S = [.84]+[1]*len(cuts)+[.1]
        for i in range(len(L)-1):
            p = c.part(f"{tag}_{i}", "kristal gövde", cols[i % len(cols)]); a, e = L[i]+(5 if i else 0), L[i+1]; p.loft("prism", f"xy({a})", q(S[i], a), f"xy({e})", q(S[i+1], e), note="Kristal bölümü" if i == 0 else "")
    big("main", 0, 300, 2300, 21500, 2150, 2200, 600, (TEAL2, TEAL, TEAL, ICE), (.3, .55, .76))
    big("left", -2700, 200, 1900, 15000, 1500, -4600, 300, (TEAL, TEAL2, ICE), (.42, .74), 0)
    big("right", 2900, -300, 1900, 12600, 1350, 4400, -700, (DEEP, TEAL2, TEAL), (.42, .72), .25)
    v = c.part("violet", "mor kristaller", VIO); crystal(v, -1500, -2600, 1800, 8200, 900, -1500, -1500, note="Mor kristal"); crystal(v, 3300, 2300, 1700, 9000, 950, 2400, 1500, ph=0)
    g = c.part("glow", "ışıyan kristaller", ICE)
    for i, (x, y, h, r, lx, ly) in enumerate(((1500, -3000, 5600, 640, 900, -1500), (-3900, -1700, 4600, 560, -1900, -900), (4700, -1500, 4200, 520, 1700, -900), (-3600, 2500, 6400, 700, -1700, 1200), (100, -3700, 3000, 420, -300, -900))): crystal(g, x, y, 1200, h, r, lx, ly, ph=(i % 2)/2, note="Işıyan kristal" if i == 0 else "")
    c.move("glow", ["glow"], "pulse", (0, -1000, 1200), (0, 0, 1), .05, .6)
    s = c.part("shards", "küçük kristaller", TEAL)
    for i, (x, y, h, r, lx, ly) in enumerate(((-4700, -3300, 3400, 380, -900, -600), (-4000, -3900, 2300, 300, -200, -700), (4200, -3700, 3000, 360, 500, -800), (5800, -700, 3300, 380, 1200, 0), (5500, 3000, 5200, 430, 900, 700), (-5700, 900, 3700, 420, -1300, 0), (2500, -4000, 1900, 280, 300, -500), (-2400, -4100, 2200, 290, -500, -500))): crystal(s, x, y, 700, h, r, lx, ly, 5, note="Küçük kristal" if i == 0 else "")
    # ölçü veren insan işi: ölçüm iskelesi ve lamba
    f = c.part("survey", "ölçüm iskelesi", YEL, steel=True)
    for x in (-900, 860): f.box("survey_leg", x-600, x-540, -5500, -5440, 0, 3300, note="Ölçüm iskelesi ayağı" if x < 0 else "")
    f.box("survey_bar", -1520, 340, -5500, -5440, 3305, 3365); f.box("survey_bar", -1520, 340, -5500, -5440, 1500, 1560); k = c.part("survey_lamp", "ölçüm lambası", LIT); k.box("survey_lamp", -1300, 100, -5560, -5380, 3370, 3620, note="Kristali aydınlatan lamba")
    return c

def tunnelarch():
    c = Prop("tunnelarch", "Tünel kemeri", HERO, "break"); N = 7   # iç açıklık 16 × 7,3 m
    R0, R1, Zc = 8300, 9900, 1500; Y0, Y1 = -1700, 2100
    pt = lambda k, r: (round(-r*math.cos(math.pi*k/N)), round(Zc+r*.80*math.sin(math.pi*k/N))); cols = (CONC, "#99A4AD")
    f = c.part("feet", "temeller", CONC2)
    for s in (-1, 1): f.box("foot", *sorted((s*8050, s*10500)), -2300, 2700, 0, 900, note="Temel" if s < 0 else ""); f.box("spring", *sorted((s*R0, s*R1)), Y0, Y1, 905, Zc-5, note="Kemer başlangıcı" if s < 0 else "")
    for k in range(N): p = c.part(f"ring_{k}", "beton tünel dilimi", cols[k % 2]); p.py("segment", ccw([pt(k, R0), pt(k+1, R0), pt(k+1, R1), pt(k, R1)]), Y0+(0 if k % 2 else 5), Y1, note="Beton tünel dilimi")
    e = c.part("lip", "ön bilezik", CONC2)
    for k in range(N): e.py("lip", ccw([pt(k, R0+250), pt(k+1, R0+250), pt(k+1, R1+350), pt(k, R1+350)]), -2250, Y0-5, note="Öne çıkan bilezik" if k == 0 else "")
    for s in (-1, 1): e.box("lip_leg", *sorted((s*(R0+250), s*(R1+350))), -2250, Y0-5, 905, Zc, note="Bilezik ayağı" if s < 0 else "")
    w = c.part("rock_wall", "kaya duvar", ROCK); w2 = c.part("rock_top", "üst kaya", ROCK2)
    for s in (-1, 1):
        crag(w, "wall", s*12200, 700, 4400, 4400, [(0, .95, 0, 0), (3600, 1, 0, 0), (7600, .8, -s*500, 200)], 0 if s < 0 else 1, "Kemerin yanındaki kaya" if s < 0 else ""); crag(w2, "shoulder", s*9000, 900, 5800, 3600, [(6000, .6, s*850, 0), (8000, 1, -s*200, 0), (10900, .6, -s*700, 0)], 1 if s < 0 else 2, "Omuz kayası" if s < 0 else ""); crag(w2, "toe", s*12600, -1900, 2300, 1900, [(0, .8, 0, 0), (900, 1, 0, 0), (1900, .5, 0, 0)], 2, "Dipteki kaya" if s < 0 else "")
    crag(w2, "crown", 300, 900, 9800, 3300, [(9226, .85, 0, 0), (10500, 1, 0, 0), (12600, .5, 300, 100)], 0, "Tepe kayası"); crag(w, "crown_side", 4300, 600, 3400, 2600, [(9700, .8, 0, 0), (10900, 1, 0, 0), (13200, .4, 300, 0)], 2)
    g = c.part("gems", "kaya kristalleri", TEAL)
    for i, (x, y, z, h, r, lx, ly) in enumerate(((-12300, -2100, 1400, 2600, 330, -300, -600), (-11700, -2000, 1300, 1700, 240, 500, -500), (12900, -2000, 1400, 2100, 290, 500, -500), (12200, -2200, 1300, 1500, 220, -300, -600))): crystal(g, x, y, z, h, r, lx, ly, 5, note="Kayadaki kristal" if i == 0 else "")
    l = c.part("lamps", "kemer lambaları", LIT); h = c.part("housings", "lamba yuvaları", INK)
    for k in range(1, 2*N, 2):
        a = math.pi*k/(2*N); r = R0*.955; x, z = round(-r*math.cos(a)), round(Zc+r*.80*math.sin(a)); 
        h.box("housing", x-330, x+330, -1500, -900, z-60, z+230, note="Lamba yuvası" if k == 1 else ""); l.box("lamp", x-270, x+270, -1560, -960, z-110, z-65, note="Tünel lambası" if k == 1 else "")
    c.move("lamps", ["lamps"], "pulse", (0, -1260, 5000), (0, 1, 0), .012, 7, "event")
    d = c.part("sign", "yön panosu", INK); d.box("sign", -3300, 3300, -2520, -2290, 8650, 9900, note="Kemer üstü pano"); m = c.part("sign_mark", "pano okları", YEL)
    for i in range(4): m.py("sign_mark", chev(-2700+i*1450, 8880, 800, 900), -2560, -2515, note="Hız oku" if i == 0 else "")
    t = c.part("stripe", "ikaz bandı", YEL)
    for s in (-1, 1):
        for i in range(3): t.box("stripe", *sorted((s*(R0+240), s*(R1+365))), -2285, -2245, 1000+i*620, 1300+i*620, note="Ayaktaki ikaz bandı" if i == 0 and s < 0 else "")
    q = c.part("pipes", "su borusu", TEAL2, steel=True); q.py("pipe", ngon(260, 8, -7250, 1500), -1900, 2300, note="Tünel içinden geçen su borusu"); q.py("pipe_flange", ngon(360, 8, -7250, 1500), -1960, -1905); u = c.part("pipe_feet", "boru ayakları", DARK, steel=True)
    for y in (-1300, 1500): u.box("pipe_foot", -7450, -7050, y, y+200, 0, 1235, note="Boru ayağı" if y < 0 else "")
    j = c.part("water", "sızan su", ICE); j.box("trickle", 8150, 8290, -1300, -600, 905, 4300, note="Duvardan sızan su"); j.box("trickle", 10250, 10700, -1720, -1660, 0, 3600); c.move("water", ["water"], "flow", (8200, -900, 2500), (0, 0, -1), 2)
    return c

# ---------- büyük
def borehead():
    c = Prop("borehead", "Tünel açma başlığı", BIG, "break"); Z = 4700
    r = c.part("rock", "kaya yatak", ROCK2); crag(r, "rock_left", -5200, 1800, 3800, 4600, [(0, 1, 0, 0), (3800, .95, 0, 0), (7600, .55, 700, 0)], 0, "Başlığın saplandığı kaya"); crag(r, "rock_right", 5300, 1900, 3600, 4600, [(0, 1, 0, 0), (3000, .95, 0, 0), (6100, .55, -600, 0)], 1); r2 = c.part("rock_top", "üst kaya", ROCK); crag(r2, "rock_top", 300, 2500, 8600, 3400, [(8300, .8, 0, 0), (9400, 1, 0, 0), (11200, .5, 300, 0)], 2, "Üst kaya")
    for i, (a0, a1) in enumerate(((0, 4), (4, 8), (8, 12))): s = c.part(f"shield_{i}", "çelik kalkan", (IRON, "#4C5863", IRON)[i], steel=True); ringy(s, "shield", 0, Z, 3950, 4400, 12, 200, 3600, "Çelik kalkan dilimi", a0, a1)
    b = c.part("bulkhead", "iç perde", DARK); b.py("bulkhead", ngon(3930, 12, 0, Z), 900, 1300, note="Kalkanın iç perdesi")
    d = c.part("disc", "kesici disk", "#8D98A3", steel=True); d.py("disc", ngon(3850, 12, 0, Z), -260, 195, note="Kesici disk"); coney(d, "nose", 700, -262, 420, -620, 0, Z, 8, "Merkez göbek")
    a = c.part("arms", "kesici kollar", ORANGE, steel=True); k = c.part("rollers", "kesici makaralar", INK)
    for i in range(3):
        t = math.pi*i/3+.26; C, S = math.cos(t), math.sin(t); beam(a, "py", "cutter_arm", (-3700*C, Z-3700*S), (3700*C, Z+3700*S), 560, -430-i*8, -262, "Kesici kol" if i == 0 else "")
        for q in (-3100, -1800, 1800, 3100): x, z = q*C, Z+q*S; k.py("roller", ngon(300, 6, x, z), -610, -400, note="Kesici makara" if i == 0 and q == -3100 else "")
    c.move("disc", ["disc", "arms", "rollers"], "spin", (0, 0, Z), (0, 1, 0), 10)
    f = c.part("cradle", "beton yatak", CONC); f.px("cradle", ccw([(-300, 0), (3800, 0), (3800, 700), (-300, 700)]), -2600, 2600, note="Beton yatak"); y = c.part("cradle_mark", "ikaz bandı", YEL)
    for i in range(6): y.py("cradle_mark", slant(-2400+i*800, 150, 550, 330), -330, -295, note="İkaz bandı" if i == 0 else "")
    w = c.part("puddle", "kaya döküntüsü", ROCK3)
    for i, (x, yy, s) in enumerate(((-3300, -900, 1300), (3500, -700, 1500), (2300, -1300, 800))): crag(w, "muck", x, yy, s, s*.8, [(0, .8, 0, 0), (s*.35, 1, 0, 0), (s*.7, .5, 0, 0)], i, "Döküntü" if i == 0 else "")
    l = c.part("beacon", "ikaz ışığı", WARM); l.box("beacon", -300, 300, 200, 700, 9110, 9420, note="Kalkan üstü ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (0, 450, 9110), (0, 0, 1), .25, 1.2); return c

def pumpstation():
    c = Prop("pumpstation", "Pompa istasyonu", BIG, "break")
    b = c.part("deck", "beton platform", CONC2); b.box("deck", -5200, 5200, -2600, 3000, 0, 900, note="Sudan yüksek platform"); y = c.part("deck_line", "platform kenarı", YEL); y.box("deck_line", -5200, 5200, -2640, -2602, 620, 860, note="Sarı kenar")
    h = c.part("house", "kumanda binası", CONC); h.box("house", -5000, -1300, -600, 2800, 905, 4600, note="Kumanda binası"); r = c.part("house_roof", "bina çatısı", GREEN); r.px("house_roof", ccw([(-1000, 4605), (3100, 4605), (3100, 4850), (-1000, 5350)]), -5250, -1050, note="Tek eğimli sac çatı")
    g = c.part("windows", "ışıklı pencereler", LIT); g.box("window", -4600, -3100, -640, 2840, 2700, 3900, note="Işıklı pencere"); d = c.part("door", "çelik kapı", DARK, steel=True); d.box("door", -2600, -1700, -650, -605, 905, 3100, note="Çelik kapı"); d.box("vent", -1295, -1240, 300, 1900, 2600, 3900, note="Havalandırma menfezi")
    P = ((300, TEAL2), (2150, TEAL), (4000, TEAL2)); m = c.part("motors", "pompa motorları", ORANGE); k = c.part("flanges", "flanşlar", STEEL, steel=True)
    for i, (x, col) in enumerate(P):
        p = c.part(f"pump_{i}", "dik pompa", col); p.cyl("pump_body", 620, 905, 2500, 8, x, 700, "Pompa gövdesi"); p.py("pump_outlet", ngon(300, 8, x, 1700), -900, 200, note="Basma ağzı")
        k.cyl("flange", 740, 2505, 2680, 8, x, 700, "Flanş" if i == 0 else ""); m.cyl("motor", 480, 2685, 4000, 8, x, 700, "Dik elektrik motoru" if i == 0 else ""); k.cyl("motor_cap", 540, 4005, 4180, 8, x, 700); k.py("outlet_flange", ngon(400, 8, x, 1700), -1080, -905, note="Çıkış flanşı" if i == 0 else "")
    q = c.part("header", "toplama borusu", "#1A6E86", steel=True); q.px("header", ngon(430, 8, -1520, 1700), -900, 5000, note="Toplama borusu"); q.px("header_end", ngon(540, 8, -1520, 1700), 5005, 5180); q.pz("drop", ngon(330, 8, -500, -1520), 2135, 5700, note="Yukarı çıkan boru")
    s = c.part("stands", "boru ayakları", DARK, steel=True)
    for x in (-600, 1200, 3050, 4750): s.box("stand", x-110, x+110, -1700, -1340, 905, 1265, note="Boru ayağı" if x < 0 else "")
    v = c.part("valve", "vana çarkı", RED, steel=True); v.cyl("valve_stem", 70, 2135, 2900, 6, 1230, -1520, "Vana mili"); v.box("valve_bar", 780, 1680, -1570, -1470, 2905, 2985, note="Vana çarkı"); v.box("valve_bar", 1180, 1280, -1970, -1070, 2905, 2985); c.move("valve", ["valve"], "spin", (1230, -1520, 2940), (0, 0, 1), 40)
    a = c.part("rails", "korkuluk", YEL, steel=True); rail(a, -5100, 5100, -2500, 905, 6); t = c.part("steps", "merdiven", IRON, steel=True)
    for i in range(3): t.box("step", -4800, -3600, -3500+i*290, -3215+i*290, 0, 220+i*220, note="Basamak" if i == 0 else "")
    l = c.part("beacon", "ikaz ışığı", WARM); l.cyl("beacon", 190, 5355, 5750, 6, -4600, -700, "İkaz ışığı"); c.move("beacon", ["beacon"], "pulse", (-4600, -700, 5355), (0, 0, 1), .25, 1.3); return c

def sluice():
    c = Prop("sluice", "Savak kapağı", BIG, "break")
    for n, s in (("pier_left", -1), ("pier_right", 1)):
        p = c.part(n, "beton ayak", CONC); p.pz("pier", ccw([(s*2400, 2600), (s*2400, -1800), (s*2900, -2500), (s*3700, -2500), (s*4200, -1800), (s*4200, 2600)]), 0, 8200, note="Beton savak ayağı")
        w = c.part(n+"_wing", "kanat duvarı", CONC2); w.py("wing_wall", ccw([(s*4205, 0), (s*7600, 0), (s*7600, 2400), (s*4205, 5600)]), 700, 1700, note="Yana inen kanat duvarı")
    k = c.part("sill", "eşik", CONC2); k.box("sill", -2395, 2395, -1300, 2300, 0, 700, note="Beton eşik")
    b = c.part("bridge", "kumanda köprüsü", CONC2); b.box("bridge", -4400, 4400, -1500, 1500, 8205, 8900, note="Ayakları bağlayan köprü")
    g = c.part("gate", "çelik kapak", TEAL2, steel=True); g.box("gate", -2380, 2380, -120, 120, 705, 5900, note="Kalkan çelik kapak"); r = c.part("ribs", "kapak kaburgaları", "#0F6E74", steel=True)
    for z in (1150, 2300, 3450, 4600): r.box("rib", -2370, 2370, -420, -125, z, z+240, note="Kapak kaburgası" if z == 1150 else "")
    for x in (-1300, 1060): r.box("rib_post", x, x+240, -300, -122, 705, 5900)
    u = c.part("rods", "vidalı miller", STEEL, steel=True)
    for x in (-1500, 1500): u.box("rod", x-90, x+90, -90, 90, 5905, 8200, note="Kaldırma mili" if x < 0 else "")
    c.move("gate", ["gate", "ribs", "rods"], "slide", (0, 0, 3300), (0, 0, 1), 1500, .12, "event")
    m = c.part("winch", "kaldırma düzeni", ORANGE)
    for x in (-1500, 1500): m.box("gearbox", x-450, x+450, -500, 500, 8905, 9700, note="Dişli kutusu" if x < 0 else ""); m.cyl("rod_cover", 170, 9705, 10900, 6, x, 0, "Mil kılıfı" if x < 0 else "")
    m.px("shaft", ngon(110, 6, 0, 9300), -1045, 1045, note="Bağlantı mili"); h = c.part("hut", "kumanda kabini", WHITE); h.box("hut", 2700, 4300, -1200, 1200, 8905, 11300, note="Kumanda kabini"); h2 = c.part("hut_roof", "kabin çatısı", DARK); h2.box("hut_roof", 2500, 4500, -1450, 1450, 11305, 11520, note="Kabin çatısı"); h3 = c.part("hut_glass", "kabin camı", LIT); h3.box("hut_glass", 2660, 4340, -800, 800, 9900, 10800, note="Işıklı cam"); h3.box("hut_front", 3000, 4000, -1245, 1245, 9900, 10800)
    a = c.part("rails", "korkuluk", YEL, steel=True); rail(a, -4350, 2600, -1450, 8905, 5); j = c.part("jets", "sızan su", ICE)
    for x, w, z in ((-2380, 160, 3300), (2220, 160, 2600), (-400, 700, 1000)): j.box("jet", x, x+w, -700, -430, 0 if w > 200 else 705, z, note="Kapaktan sızan su" if x == -2380 else "")
    c.move("jets", ["jets"], "flow", (0, -560, 1800), (0, 0, -1), 3)
    y = c.part("gauge", "su seviye ölçeği", WHITE); y.box("gauge", 3050, 3550, -2545, -2505, 500, 7600, note="Seviye cetveli"); z_ = c.part("gauge_mark", "cetvel çizgileri", RED)
    for i in range(6): z_.box("gauge_mark", 3050, 3300 if i % 2 else 3550, -2580, -2540, 900+i*1150, 1300+i*1150, note="Cetvel çizgisi" if i == 0 else "")
    return c

# ---------- orta
def steelframe():
    c = Prop("steelframe", "Çelik tahkimat", MEDIUM, "topple"); W = 2500
    f = c.part("feet", "taban plakaları", DARK, steel=True); L = [(-W, 125), (-W, 3000), (-1500, 4600), (0, 5200), (1500, 4600), (W, 3000), (W, 125)]
    for i, y in enumerate((-1100, 900)):
        p = c.part(f"rib_{i}", "çelik kaburga", (ORANGE, "#C95E22")[i], steel=True)
        for j, (a, b) in enumerate(zip(L, L[1:])): beam(p, "py", "rib", a, b, 300, y-j % 2*6, y+200+j % 2*6, "Çelik kaburga" if j == 0 else "")
        for s in (-1, 1): f.box("foot", s*W-350, s*W+350, y-250, y+450, 0, 120, note="Taban plakası" if i == 0 and s < 0 else "")
    t = c.part("ties", "bağ boruları", STEEL, steel=True)
    for x, z in ((-W, 1300), (-W, 2700), (W, 1300), (W, 2700), (-1500, 4600), (1500, 4600), (0, 5200)): t.box("tie", x-80, x+80, -1050, 1050, z-80, z+80, note="Bağ borusu" if x < 0 and z == 1300 else "")
    m = c.part("lagging", "tavan sacları", IRON, steel=True)
    for a, b in ((L[2], L[3]), (L[3], L[4])): beam(m, "py", "sheet", (a[0], a[1]+215), (b[0], b[1]+215), 90, -1500, 1500, "Oluklu tavan sacı" if a[0] < 0 else "")
    g = c.part("rock", "tutulan kaya", ROCK); g.py("held_rubble", [(-1650, 4870), (0, 5520), (1650, 4870), (1750, 5250), (700, 5900), (-500, 6050), (-1700, 5350)], -1250, 1150, note="Tahkimatın tuttuğu döküntü"); g2 = c.part("rock_loose", "gevşek kaya", ROCK3); crag(g2, "loose_rock", -950, -300, 1500, 1500, [(5350, .8, 0, 0), (5900, 1, 0, 0), (6500, .5, 80, 0)], 1, "Gevşek kaya"); crag(g2, "loose_rock", 900, 200, 1300, 1500, [(5400, .8, 0, 0), (5750, 1, 0, 0), (6200, .5, 0, 0)], 2)
    h = c.part("lamp", "asma lamba", LIT); h.box("lamp", -700, 700, -260, -60, 4650, 4790, note="Asma lamba"); k = c.part("lamp_case", "lamba kasası", INK); k.box("lamp_case", -760, 760, -310, -10, 4795, 4950, note="Lamba kasası"); c.move("lamp", ["lamp", "lamp_case"], "swing", (0, -160, 5050), (0, 1, 0), 5, .5)
    y = c.part("marks", "yansıtıcılar", YEL)
    for s in (-1, 1):
        for z in (700, 1700): y.box("reflector", s*W-160, s*W+160, -1135, -1105, z, z+420, note="Yansıtıcı" if s < 0 and z == 700 else "")
    return c

def pipeline():
    c = Prop("pipeline", "Vanalı boru hattı", MEDIUM, "break"); Z = 1250
    f = c.part("saddles", "beton eyerler", CONC2)
    for x in (-2700, 0, 2700): f.px("saddle", ccw([(-750, 0), (750, 0), (560, 760), (-560, 760)]), x-260, x+260, note="Beton eyer" if x < 0 else "")
    for i, (x0, x1) in enumerate(((-3300, -1005), (-995, 995), (1005, 3300))): p = c.part(f"pipe_{i}", "su borusu", (TEAL2, TEAL, TEAL2)[i]); p.px("pipe", ngon(560, 10, 0, Z+70), x0, x1, note="Su borusu")
    k = c.part("flanges", "flanşlar", STEEL, steel=True)
    for x in (-3420, -1130, 870, 3165): k.px("flange", ngon(700, 10, 0, Z+70), x, x+255, note="Flanş" if x < -3000 else "")
    b = c.part("bolts", "saplamalar", INK)
    for x in (-1200, 1130):
        for a in range(4): t = 2*math.pi*(a+.6)/4; b.px("bolt", ngon(70, 5, 630*math.cos(t), Z+70+630*math.sin(t)), x, x+68, note="Saplama" if x < 0 and a == 0 else "")
    v = c.part("bonnet", "vana gövdesi", ORANGE); v.cyl("valve_neck", 420, 1700, 2300, 8, 0, 0, "Vana boynu"); v.cyl("valve_cap", 560, 2305, 2480, 8); v.box("yoke", -330, -230, -90, 90, 2485, 3100, note="Çatal"); v.box("yoke", 230, 330, -90, 90, 2485, 3100); v.box("yoke_top", -330, 330, -110, 110, 3105, 3225)
    w = c.part("wheel", "vana çarkı", RED, steel=True); A, B = ngon(760, 8), ngon(630, 8)
    for i in range(8): j = (i+1) % 8; w.pz("wheel_rim", ccw([A[i], A[j], B[j], B[i]]), 3330, 3440, note="Çark çemberi" if i == 0 else "")
    w.box("wheel_bar", -640, 640, -55, 55, 3345, 3425, note="Çark kolu"); w.box("wheel_bar", -55, 55, -640, 640, 3345, 3425); w.cyl("wheel_stem", 80, 3230, 3560, 6); c.move("wheel", ["wheel"], "spin", (0, 0, 3385), (0, 0, 1), 55)
    m = c.part("marks", "akış okları", WHITE)
    for x in (-2300, 1700): m.py("flow_mark", chev(x, Z-110, 360, 420), -585, -520, note="Akış oku" if x < 0 else "")
    j = c.part("leak", "sızıntı", ICE); j.py("leak", ccw([(3180, 1230), (3420, 1230), (3560, 0), (3060, 0)]), -760, -690, note="Flanştan sızan su"); c.move("leak", ["leak"], "flow", (3300, -720, 600), (0, 0, -1), 2)
    g = c.part("gauge", "basınç göstergesi", WHITE); g.box("gauge_pipe", -1830, -1770, -30, 30, 1800, 2150, note="Gösterge borusu"); g.py("gauge", ngon(210, 8, -1800, 2350), -80, 40, note="Basınç göstergesi"); g2 = c.part("gauge_hand", "gösterge ibresi", RED); g2.py("gauge_hand", [(-1830, 2330), (-1770, 2330), (-1690, 2500)], -110, -78, note="İbre"); return c

def stalactite():
    c = Prop("stalactite", "Damlataş sütunu", MEDIUM, "topple")
    b = c.part("base_rock", "sütun dibi", ROCK2); crag(b, "foot_rock", 0, 0, 5200, 4600, [(0, 1, 0, 0), (800, .85, 0, 0), (1900, .5, 100, 0)], 0, "Sütun dibi")
    S = ((1905, 1150, 3300, 820, ROCK), (3305, 950, 4900, 640, ROCK3), (4905, 760, 6300, 600, ROCK), (6305, 640, 7900, 900, ROCK3), (7905, 860, 9200, 1700, ROCK2))
    for i, (z0, r0, z1, r1, col) in enumerate(S): p = c.part(f"drum_{i}", "damlataş boğumu", col); p.cone("drum", r0, z0, r1, z1, 8, 120, 0, "Damlataş boğumu"); 
    q = c.part("drips", "yan damlataşlar", ROCK3)
    for i, (x, y, r, h) in enumerate(((-1700, -900, 480, 2500), (1800, -700, 560, 3300), (1300, 1300, 420, 2100), (-1500, 1100, 520, 2900), (-700, -1700, 340, 1500))): q.cone("side_drip", r, 0, r*.62, h*.45, 7, x, y, "Yan dikit" if i == 0 else ""); q.cone("side_drip_tip", r*.62, h*.45, r*.14, h, 7, x, y)
    t = c.part("hang", "sarkan uçlar", ROCK)
    for i, (x, y, r, h) in enumerate(((-1150, -500, 330, 2300), (1350, -350, 360, 2700), (650, -1200, 280, 1700), (-500, 1050, 320, 2100))): t.cone("hang", r*.14, 9000-h, r, 9200, 6, x, y, "Sarkıt" if i == 0 else "")
    cap = c.part("roof_rock", "tavan kayası", ROCK2); crag(cap, "roof_rock", 120, 0, 3700, 3500, [(9205, 1, 0, 0), (10500, .9, 250, 100), (11700, .4, 700, 200)], 2, "Kopmuş tavan kayası"); crag(cap, "roof_chunk", -1250, 500, 1500, 1700, [(9205, .8, 200, 0), (9800, 1, 0, 0), (10700, .5, 200, 0)], 0)
    g = c.part("glint", "ışıyan kristaller", TEAL); crystal(g, -950, -1300, 900, 1500, 210, -500, -500, 5, note="Dipteki kristal"); crystal(g, 900, -1500, 700, 1200, 180, 300, -500, 5); crystal(g, 300, -1650, 700, 900, 150, 0, -350, 5)
    w = c.part("water", "akan damla", ICE); w.box("drip_line", 780, 860, -470, -390, 1900, 6250, note="Sütundan inen ince su"); c.move("water", ["water"], "flow", (820, -430, 4000), (0, 0, -1), 3); return c

def boiler():
    c = Prop("boiler", "Buhar kazanı", MEDIUM, "burst")
    f = c.part("skid", "çelik kızak", DARK, steel=True)
    for y in (-700, 540): f.box("skid", -2300, 2300, y, y+160, 0, 260, note="Kızak kirişi" if y < 0 else "")
    for x in (-1500, 1300): f.px("cradle", ccw([(-800, 265), (800, 265), (800, 700), (-800, 700)]), x, x+200, note="Kazan beşiği" if x < 0 else "")
    h = c.part("core", "sıcak iç", WARM); h.px("core", ngon(620, 8, 0, 1550), -1500, 1500, note="Patlayınca görünen sıcak iç")
    for i, (x0, x1) in enumerate(((-1900, -5), (5, 1900))): p = c.part(f"shell_{i}", "kazan gövdesi", (RED, "#B92A28")[i]); p.px("shell", ngon(1000, 12, 0, 1550), x0, x1, note="Basınçlı gövde")
    e = c.part("ends", "bombeli kapaklar", STEEL)
    for s in (-1, 1): e.loft("end_cap", f"yz({s*1905})", ngon(960, 12, 0, 1550), f"yz({s*2300})", ngon(560, 12, 0, 1550), note="Bombeli kapak" if s < 0 else "")
    b = c.part("bands", "çelik kuşaklar", INK, steel=True)
    for x in (-1350, 1230): b.px("band", ngon(1040, 12, 0, 1550), x, x+120, note="Kuşak" if x < 0 else "")
    d = c.part("manhole", "bakım kapağı", IRON); d.px("manhole", ngon(300, 8, -20, 1550), 2305, 2420, note="Bakım kapağı"); d.box("ladder", -900, -820, -1250, -1190, 265, 2700, note="Merdiven"); d.box("ladder", -400, -320, -1250, -1190, 265, 2700)
    for i in range(5): d.box("rung", -818, -402, -1240, -1200, 500+i*450, 560+i*450)
    v = c.part("pipework", "buhar borusu", STEEL, steel=True); v.cyl("riser", 170, 2520, 3500, 8, 900, 0, "Buhar çıkışı"); v.px("cross_pipe", ngon(150, 8, 0, 3350), 1075, 2700, note="Yatay boru"); v.cyl("drop_pipe", 150, 0, 3180, 8, 2550, 0, "İnen boru"); v.cyl("safety", 120, 2520, 3000, 6, -700, 0, "Emniyet vanası")
    s = c.part("steam", "buhar", "#C9D8DE"); crag(s, "puff", -690, 0, 380, 380, [(3010, .5, 0, 0), (3230, 1, 0, 0), (3420, .6, 0, 0)], 0, "Emniyet vanasından buhar"); crag(s, "puff", -540, 40, 640, 600, [(3440, .6, 0, 0), (3700, 1, 0, 0), (3990, .5, 0, 0)], 1); crag(s, "puff", -240, 80, 860, 800, [(4010, .6, 0, 0), (4300, 1, 0, 0), (4640, .45, 0, 0)], 2); c.move("steam", ["steam"], "pulse", (-700, 0, 3010), (0, 0, 1), .22, 1.1)
    g = c.part("gauge", "basınç göstergesi", WHITE); g.py("gauge", ngon(230, 8, 200, 2050), -1150, -960, note="Basınç göstergesi"); y = c.part("warning", "ikaz işareti", YEL); y.py("warning", [(650, 1300), (1150, 1300), (900, 1720)], -1060, -960, note="Uyarı üçgeni")
    for i in range(4): y.py("skid_mark", slant(-2100+i*1100, 40, 220, 260), -735, -698, note="Kızakta ikaz bandı" if i == 0 else "")
    r = c.part("red_hand", "gösterge ibresi", RED); r.py("red_hand", [(170, 2020), (230, 2020), (330, 2200)], -1180, -1148, note="Kırmızıda duran ibre"); return c

def tunnelfan():
    c = Prop("tunnelfan", "Havalandırma fanı", MEDIUM, "break"); Z = 2600
    f = c.part("stand", "çelik ayak", DARK, steel=True)
    for y in (-1500, 1300): f.box("sole", -1700, 1700, y, y+200, 0, 160, note="Taban kirişi" if y < 0 else ""); 
    for s in (-1, 1):
        for y in (-1480, 1320): beam(f, "py", "leg", (s*1450, 165), (s*900, 1500), 180, y, y+160, "Ayak" if s < 0 and y < 0 else "")
    for i, (a0, a1) in enumerate(((0, 6), (6, 12))): p = c.part(f"casing_{i}", "fan gövdesi", (YEL, "#DBAD20")[i]); ringy(p, "casing", 0, Z, 1430, 1600, 12, -1300, 1300, "Fan gövdesi", a0, a1)
    r = c.part("lips", "ağız halkaları", INK, steel=True); ringy(r, "lip", 0, Z, 1440, 1720, 12, -1480, -1305, "Ağız halkası")
    m = c.part("motor", "göbek motoru", IRON); m.py("motor", ngon(430, 8, 0, Z), -350, 900, note="Göbek motoru"); m.box("motor_arm", -1420, 1420, 500, 620, Z-60, Z+60, note="Motor taşıyıcı"); m.box("motor_arm", -60, 60, 500, 620, Z-1420, Z+1420)
    b = c.part("blades", "pervane", WHITE); coney(b, "spinner", 380, -360, 130, -760, 0, Z, 8, "Göbek başlığı")
    for i in range(6): a = math.pi*i/3; C, S = math.cos(a), math.sin(a); q = lambda u, v: (u*C-v*S, Z+u*S+v*C); b.py("blade", ccw([q(330, -150), q(1360, -330), q(1380, 90), q(330, 170)]), -620-i % 2*12, -540-i % 2*12, note="Pervane kanadı" if i == 0 else "")
    c.move("blades", ["blades"], "spin", (0, -580, Z), (0, 1, 0), 420)
    k = c.part("duct", "bez hava borusu", TEAL2); 
    for i in range(3): coney(k, "duct", 1500, 1310+i*640, 1360, 1940+i*640, 0, Z, 12, "Hava borusu boğumu" if i == 0 else "")
    e = c.part("box", "kumanda kutusu", ORANGE); e.box("control_box", 1750, 2250, -900, -300, 165, 1500, note="Kumanda kutusu"); l = c.part("lamp", "durum ışığı", ICE); l.box("lamp", 1850, 2150, -940, -902, 1150, 1350, note="Durum ışığı"); return c

def floodmast():
    c = Prop("floodmast", "Tünel projektörü", MEDIUM, "topple")
    b = c.part("block", "beton ağırlık", CONC); b.pz("block", cham(1000, 1000, 300), 0, 700, note="Beton ağırlık"); y = c.part("block_mark", "ikaz bandı", YEL); y.pz("block_mark", cham(1025, 1025, 307), 330, 500, note="Sarı bant")
    m = c.part("mast_low", "alt direk", STEEL, steel=True); m.box("mast", -160, 160, -160, 160, 705, 3800, note="Kare direk"); m2 = c.part("mast_top", "üst direk", IRON, steel=True); m2.box("mast", -110, 110, -110, 110, 3805, 7300, note="Üst direk"); m2.box("spreader", -1500, 1500, -90, 90, 7305, 7480, note="Lamba kirişi"); m2.box("spreader", -1100, 1100, -90, 90, 5900, 6040)
    h = c.part("heads", "projektör kasaları", INK); l = c.part("lights", "projektör ışığı", LIT)
    for i, (x, z) in enumerate(((-1000, 7000), (0, 7750), (1000, 7000))):
        h.px("head", ccw([(-330, z-360), (-420, z+300), (-95, z+340), (-95, z-300)]), x-430, x+430, note="Projektör kasası" if i == 0 else ""); l.px("light", ccw([(-345, z-300), (-425, z+240), (-460, z+235), (-380, z-305)]), x-360, x+360, note="Projektör ışığı" if i == 0 else "")
    v = c.part("strip", "dikey ışık şeridi", ICE); v.box("strip", -45, 45, -205, -165, 1400, 3500, note="Direkte dikey ışık"); c.move("strip", ["strip"], "pulse", (0, -165, 2400), (0, 0, 1), .06, 1)
    s = c.part("stays", "payandalar", ORANGE, steel=True)
    for q in (-1, 1): beam(s, "py", "stay", (q*850, 705), (q*200, 2700), 120, -60, 60, "Payanda" if q < 0 else "")
    e = c.part("panel", "kumanda kutusu", ORANGE); e.box("panel", -330, 330, -560, -165, 800, 1330, note="Kumanda kutusu"); t = c.part("cable", "kablo", INK); t.box("cable", 165, 215, -40, 40, 705, 7000, note="Yukarı çıkan kablo"); return c

# ---------- küçük
def stalagmite():
    c = Prop("stalagmite", "Dikit", SMALL, "break"); cols = (ROCK, ROCK3, ROCK)
    for i, (x, y, r, h) in enumerate(((0, 0, 620, 3100), (850, -450, 430, 1900), (-800, -300, 380, 1400))):
        p = c.part(f"spike_{i}", "dikit", cols[i]); p.cone("spike_low", r, 0, r*.72, h*.3, 7, x, y, "Dikit dibi"); q = c.part(f"spike_top_{i}", "dikit ucu", ROCK3 if i != 1 else ROCK); q.cone("spike_mid", r*.7, h*.3+5, r*.4, h*.66, 7, x, y, "Dikit gövdesi"); q.cone("spike_tip", r*.4, h*.66, r*.08, h, 7, x, y)
    b = c.part("foot_rock", "kaya dibi", ROCK2); crag(b, "foot_rock", 100, 300, 2300, 1300, [(0, 1, 0, 0), (260, .8, 0, 0), (420, .4, 0, 0)], 1, "Kaya dibi"); return c

def crystals():
    c = Prop("crystals", "Kristal öbeği", SMALL, "break")
    b = c.part("foot_rock", "kaya dibi", ROCK2); crag(b, "foot_rock", 0, 0, 2300, 1900, [(0, 1, 0, 0), (300, .85, 0, 0), (560, .5, 0, 0)], 0, "Kaya dibi")
    for i, (x, y, h, r, lx, ly, col) in enumerate(((0, 100, 2100, 270, 150, 0, TEAL), (-430, -120, 1500, 215, -520, -100, TEAL2), (450, -150, 1300, 200, 480, -150, ICE), (150, -480, 850, 150, 120, -350, VIO), (-250, 500, 1100, 170, -200, 380, TEAL))): crystal(c.part(f"gem_{i}", "kristal", col), x, y, 200, h, r, lx, ly, ph=(i % 2)/2, note="Kristal")
    c.move("glow", ["gem_2"], "pulse", (450, -150, 200), (0, 0, 1), .06, .8); return c

def generator():
    c = Prop("generator", "Jeneratör", SMALL, "burst")
    f = c.part("skid", "yüzer kızak", INK); f.box("skid", -1250, 1250, -620, 620, 0, 260, note="Su üstünde kalan kızak"); h = c.part("core", "sıcak iç", WARM); h.box("core", -800, 800, -330, 330, 330, 1150, note="Patlayınca görünen sıcak iç")
    for i, (x0, x1) in enumerate(((-1150, -5), (5, 1150))): p = c.part(f"hood_{i}", "jeneratör kabini", (TEAL2, GREEN)[i]); p.px("hood", ccw([(-540, 265), (540, 265), (540, 1300), (400, 1420), (-400, 1420), (-540, 1300)]), x0, x1, note="Pahlı kabin")
    g = c.part("grille", "hava ızgarası", INK)
    for i in range(4): g.box("grille", 250, 950, -575, -535, 520+i*170, 610+i*170, note="Izgara" if i == 0 else "")
    e = c.part("stack", "egzoz bacası", STEEL, steel=True); e.cyl("stack", 80, 1422, 1950, 6, 750, 150, "Egzoz bacası"); e.box("lift_eye", -120, 120, -40, 40, 1422, 1540, note="Kaldırma kulağı")
    w = c.part("panel", "kumanda paneli", LIT); w.box("panel", -900, -400, -575, -538, 850, 1150, note="Işıklı panel"); y = c.part("mark", "ikaz bandı", YEL)
    for i in range(4): y.py("mark", slant(-1150+i*600, 40, 220, 220), -650, -615, note="İkaz bandı" if i == 0 else "")
    c.move("shake", ["stack"], "pulse", (750, 150, 1422), (0, 0, 1), .05, 9); return c

def cablereel():
    c = Prop("cablereel", "Kablo makarası", SMALL, "topple"); Z = 1050
    f = c.part("stand", "makara sehpası", YEL, steel=True)
    for x in (-800, 680): beam(f, "px", "stand_leg", (-800, 50), (0, Z), 110, x, x+120, "Sehpa ayağı" if x < 0 else ""); beam(f, "px", "stand_leg", (800, 50), (0, Z), 110, x+4, x+116); f.box("stand_sole", x-10, x+130, -900, 900, 0, 70, note="Sehpa tabanı" if x < 0 else "")
    d = c.part("cheeks", "makara yanakları", ORANGE, steel=True)
    for x in (-560, 480): d.px("cheek", ngon(900, 10, 0, Z), x, x+80, note="Makara yanağı" if x < 0 else "")
    w = c.part("cable", "sarılı kablo", INK); w.px("cable", ngon(690, 10, 0, Z), -475, 475, note="Sarılı kalın kablo"); b = c.part("bands", "kablo bandı", TEAL)
    for x in (-250, 170): b.px("band", ngon(705, 10, 0, Z), x, x+80, note="Renkli kablo bandı" if x < 0 else "")
    a = c.part("axle", "mil", STEEL, steel=True); a.px("axle", ngon(80, 6, 0, Z), -900, 900, note="Mil"); c.move("reel", ["cheeks", "cable", "bands"], "spin", (0, 0, Z), (1, 0, 0), 120, 1, "hit"); return c

def waterbarrier():
    c = Prop("waterbarrier", "Su seti bariyeri", SMALL, "break")
    for i, x in enumerate((-1260, 0, 1260)):
        p = c.part(f"panel_{i}", "set paneli", (ORANGE, WHITE, ORANGE)[i]); p.px("panel", ccw([(-260, 0), (-90, 0), (180, 1150), (10, 1150)]), x-620, x+620, note="Eğik set paneli"); b = c.parts.get("struts") or c.part("struts", "arka payandalar", DARK, steel=True)
        for s in (-330, 330): b.px("strut", ccw([(120, 900), (190, 960), (760, 90), (760, 0), (640, 0)]), x+s-40, x+s+40, note="Payanda" if i == 0 and s < 0 else "")
    f = c.part("foot_beam", "taban kirişi", INK, steel=True); f.box("foot_beam", -1880, 1880, -330, -265, 0, 160, note="Taban kirişi"); f.box("rear_beam", -1880, 1880, 765, 840, 0, 110, note="Arka kiriş")
    m = c.part("marks", "hız okları", INK); d = 1150/270
    for x in (-1650, -1050, 850, 1450):   # panelin eğimine oturan eğik blok
        m.loft("mark", "yz(%d)" % x, [(-222, 300), (-52, 300), (60, 780), (-110, 780)], "yz(%d)" % (x+230), [(-222, 300), (-52, 300), (60, 780), (-110, 780)], note="Koyu blok" if x < -1600 else "")
    for i, x in enumerate((-1700, 1700)): l = c.part(f"flash_{i}", "amber flaş", WARM); l.box("flash", x-110, x+110, 40, 160, 1155, 1370, note="Uyarı flaşı"); c.move(f"flash_{i}", [f"flash_{i}"], "pulse", (x, 100, 1155), (0, 0, 1), .25, 1.4+.3*i)
    return c

def rubble():
    c = Prop("rubble", "Çökmüş kaya", SMALL, "break"); cols = (ROCK, ROCK2, ROCK3)
    for i, (x, y, z, w, s) in enumerate(((-750, 100, 0, 1500, 0), (700, 150, 0, 1700, 1), (0, -650, 0, 1100, 2), (50, 350, 700, 1300, 1), (1350, -500, 0, 650, 0), (-1450, -450, 0, 700, 2))): p = c.part(f"rock_{i}", "kaya", cols[i % 3]); crag(p, "rock", x, y, w, w*.85, [(z, .75, 0, 0), (z+w*.32, 1, 0, 0), (z+w*.66, .5, w*.05, w*.04)], s, "Kopmuş kaya")
    g = c.part("glint", "kristal damarı", TEAL); crystal(g, 250, -800, 350, 700, 130, 150, -250, 5, note="Kayada kristal"); crystal(g, -350, -500, 450, 600, 110, -150, -250, 5); return c

def markerlamp():
    c = Prop("markerlamp", "İşaret lambası", SMALL, "topple")
    b = c.part("foot", "lastik taban", INK); b.pz("foot", cham(420, 420, 130), 0, 160, note="Ağır lastik taban"); p = c.part("pole", "yansıtıcı direk", ORANGE)
    p.cyl("pole", 75, 165, 1900, 6, note="Direk"); w = c.part("bands", "beyaz bantlar", WHITE)
    for z in (600, 1150): w.cyl("band", 88, z, z+260, 6, note="Yansıtıcı bant" if z == 600 else "")
    s = c.part("sign", "yön levhası", INK); s.box("sign", -480, 480, -130, -80, 1450, 2150, note="Yön levhası"); m = c.part("sign_mark", "levha oku", YEL)
    for x in (-360, 20): m.py("sign_mark", chev(x, 1560, 480, 330), -160, -126, note="Hız oku" if x < 0 else "")
    k = c.part("cage", "lamba kafesi", STEEL, steel=True); k.box("lamp_base", -170, 170, -170, 170, 2155, 2230, note="Lamba tabanı"); k.box("lamp_cap", -190, 190, -190, 190, 2580, 2650, note="Lamba kapağı")
    for x in (-160, 120):
        for y in (-160, 120): k.box("cage_bar", x, x+40, y, y+40, 2232, 2578)
    l = c.part("lamp", "ışık", TEAL); l.cyl("lamp", 105, 2235, 2570, 6, note="Turkuaz işaret ışığı"); c.move("lamp", ["lamp"], "pulse", (0, 0, 2400), (0, 0, 1), .1, 1.2); return c

ALL = [crystal_hero, tunnelarch, borehead, pumpstation, sluice, steelframe, pipeline, stalactite, boiler, tunnelfan, floodmast, stalagmite, crystals, generator, cablereel, waterbarrier, rubble, markerlamp]
PLACES = {"crystal_hero": (0, 0), "tunnelarch": (-27000, 0), "borehead": (19000, 0), "pumpstation": (33000, 0), "sluice": (50000, 0),
          "steelframe": (-34000, -17000), "pipeline": (-24500, -17000), "stalactite": (-15500, -17000), "boiler": (-7000, -17000), "tunnelfan": (1500, -17000), "floodmast": (8500, -17000),
          "stalagmite": (14000, -17000), "crystals": (18500, -17000), "generator": (23000, -17000), "cablereel": (27500, -17000), "waterbarrier": (33000, -17000), "rubble": (39000, -17000), "markerlamp": (43500, -17000)}
if __name__ == "__main__": main(ALL, "Yer Altı Suları çevresi", PLACES)
