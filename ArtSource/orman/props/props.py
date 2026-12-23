"""Orman çevresi: 1 simge, 1 yol üstü kemer, 6 büyük, 6 orta, 6 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Çalışan bir kereste ormanı ve içinden geçen ralli etabı: ham tomruk, boyalı çelik, beton, koyu yeşil ağaç. Kırılan tomruk ve ahşabın içi açık renklidir."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
FIR, FIR2, FIR3, LEAF, LEAF2, LEAF3, MOSS = "#2F5B3C", "#23472F", "#3D6E45", "#4B7434", "#38592A", "#64883B", "#566B31"
BARK, BARK2, TIMBER, PLANK, CORE, BIRCH = "#57402F", "#443126", "#7C5434", "#A87645", "#E0AE6C", "#DAD8CC"
STONE, STONE2, STONE3, CONC, CONC2, STEEL, STEEL2, GIRDER = "#83877F", "#676C66", "#9B9E93", "#B9BBB4", "#8F938E", "#9AA3AC", "#59616B", "#3F5F78"
BLACK, GLASS, ORANGE, YELLOW, WHITE, RED, LAMP, WATER, FOAM, SAWDUST = "#24272C", "#27435E", "#F0621F", "#F2B21E", "#F2F1EA", "#C5332A", "#FFF1BD", "#3E89A8", "#E6F1F2", "#CFA264"
MEDIUM = 1200   # §9: orta modeller büyük sınırını paylaşır

# ---------- yardımcılar
def ccw(q): return q if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) > 0 else q[::-1]
def strut(p, n, a, b, w, d=None, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2); p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), note=note)
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note=""): p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), note=note)
def bary(p, n, a, b, w, y0, y1, note=""):
    """XZ düzleminde eğik çubuk (kafes kiriş çaprazı); a, b = (x, z)."""
    p.py(n, ccw([(a[0]-w/2, a[1]), (a[0]+w/2, a[1]), (b[0]+w/2, b[1]), (b[0]-w/2, b[1])]), y0, y1, note=note)
def barx(p, n, a, b, w, x0, x1, note=""): p.px(n, ccw([(a[0]-w/2, a[1]), (a[0]+w/2, a[1]), (b[0]+w/2, b[1]), (b[0]-w/2, b[1])]), x0, x1, note=note)
def rail(p, x0, x1, y, z, n, h=1000, t=70, note="Korkuluk"):
    """X boyunca korkuluk: n dikme, iki yatay boru."""
    for k, zz in enumerate((h-t, h*.5)): p.box("rail", x0, x1, y-t/2, y+t/2, z+zz, z+zz+t, note=note if k == 0 else "")
    for i in range(n): x = x0+t/2+(x1-x0-t)*i/(n-1); p.box("rail_post", x-t/2, x+t/2, y-t*.45, y+t*.45, z, z+h-t+5)
def raily(p, y0, y1, x, z, n, h=1000, t=70):
    for zz in (h-t, h*.5): p.box("rail", x-t/2, x+t/2, y0, y1, z+zz, z+zz+t)
    for i in range(n): y = y0+t/2+(y1-y0-t)*i/(n-1); p.box("rail_post", x-t*.45, x+t*.45, y-t/2, y+t/2, z, z+h-t+5)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
def number(p, text, h, x, z, y0, y1, note="Numara"):
    w, t = h*.56, h*.2; W = len(text)*w+(len(text)-1)*w*.28; S = {"a": (0, w, h-t, h), "g": (0, w, h/2-t/2, h/2+t/2), "d": (0, w, 0, t), "f": (0, t, h/2-t/2, h), "e": (0, t, 0, h/2+t/2), "b": (w-t, w, h/2-t/2, h), "c": (w-t, w, 0, h/2+t/2)}
    for i, ch in enumerate(text):
        o = x+i*w*1.28-W/2; q = [S[s] for s in SEG[ch]]
        if ch == "1": o -= w*.35; q = [(w-t, w, 0, h), (w-2*t, w-t+2, h-1.2*t, h-.2*t)]
        if ch == "7": q = [S["a"], (w-t, w, 0, h)]
        for k, (a, b, c, d) in enumerate(q): p.box("digit", o+a, o+b, y0, y1, z-h/2+c, z-h/2+d, note=note if i+k == 0 else "")
def slash(p, n, x, z, w, h, y0, y1, lean=.5, note=""): p.py(n, [(x, z), (x+w, z), (x+w+h*lean, z+h), (x+h*lean, z+h)], y0, y1, note=note)
SHAPES = ([(-10,-3),(-5,-9),(7,-8),(10,1),(4,9),(-8,6)], [(-9,-7),(4,-9),(10,-3),(8,7),(-3,9),(-10,3)], [(-10,-5),(1,-9),(9,-7),(10,4),(2,9),(-7,8)])
def crag(p, n, x, y, w, d, levels, s=0, note=""):
    """Katmanlı kaya: levels = [(z, ölçek, dx, dy)]; aynı çokgen ölçeklendiği için yan yüzler düzdür."""
    q = lambda k, dx, dy: [(round(x+dx+a*w/20*k, 2), round(y+dy+b*d/20*k, 2)) for a, b in SHAPES[s % 3]]
    for i, ((z0, k0, a0, b0), (z1, k1, a1, b1)) in enumerate(zip(levels, levels[1:])): p.loft(n, f"xy({z0:g})", q(k0, a0, b0), f"xy({z1:g})", q(k1, a1, b1), note=note if i == 0 else "")
def cap(p, n, x, y, w, d, L, s, note=""):
    """Kaya tepesinin tam üstüne oturan otlu örtü."""
    z, k, a, b = L[-1]; crag(p, n, x, y, w, d, [(z-160,k*1.05,a,b),(z+120,k*1.03,a,b),(z+380,k*.8,a,b)], s, note)
def chevrons(p, x, z, k, step, h, w, y0, y1, note="Yön oku"):
    for i in range(k): o = x+i*step; p.py("chevron", ccw([(o,z),(o+w,z),(o+w+h*.45,z+h/2),(o+w,z+h),(o,z+h),(o+h*.45,z+h/2)]), y0, y1, note=note if i == 0 else "")
def beam(p, n, pts, t, y0, y1, note=""):
    """XZ düzleminde kırık çizgi boyunca kiriş; köşeler gönyelidir."""
    N = []
    for (a, b), (c, d) in zip(pts, pts[1:]): l = math.hypot(c-a, d-b); N.append((-(d-b)/l, (c-a)/l))
    o = []
    for i in range(len(pts)): a, b = N[max(i-1, 0)], N[min(i, len(N)-1)]; m = (a[0]+b[0], a[1]+b[1]); k = 2/(m[0]**2+m[1]**2); o.append((m[0]*k*t/2, m[1]*k*t/2))
    p.py(n, ccw([(x+u, z+v) for (x, z), (u, v) in zip(pts, o)]+[(x-u, z-v) for (x, z), (u, v) in list(zip(pts, o))[::-1]]), y0, y1, note=note)
def blob(p, x, y, z, r, h, k=7, ph=0.0, note="", n="leaves", q=((0, .55), (.30, 1), (.66, .82), (1, .34))):
    """Yaprak kütlesi: üç halkalı, düz yüzlü. ph sekizde bir adımlarla döndürür."""
    for i in range(3): p.loft(n, f"xy({z+h*q[i][0]:g})", ngon(r*q[i][1], k, x, y, ph), f"xy({z+h*q[i+1][0]:g})", ngon(r*q[i+1][1], k, x, y, ph), note=note if i == 0 else "")
def logx(b, e, x0, x1, y, z, r, k=8, note=""):
    """X boyunca tomruk: kabuk b, açık renk kesit e."""
    b.px("log", ngon(r, k, y, z), x0, x1, note=note); e.px("log_core", ngon(r*.8, k, y, z), x0-25, x1+25, note="Açık renk kesit" if note else "")
def logy(b, e, y0, y1, x, z, r, k=8, note=""): b.py("log", ngon(r, k, x, z), y0, y1, note=note); e.py("log_core", ngon(r*.8, k, x, z), y0-25, y1+25, note="Açık renk kesit" if note else "")

# ---------- simge ve kemer
def giant():
    c = Prop("giant", "Dev yaşlı ağaç", HERO, "topple")   # simge ve büyük olay: yola devrilir
    s = c.part("stump", "kütükte kalan dip", BARK); s.cone("stump", 2150, 0, 1500, 1700, 9, note="Devrilince yerde kalan dip")
    for i in range(7):
        t = 2*math.pi*(i+.25)/7; C, S = round(math.cos(t), 3), round(math.sin(t), 3); Rr = 3900 if i % 2 else 3300
        u = [(round(d*C-w*S, 3), round(d*S+w*C, 3)) for d, w in ((.38, -.13), (.38, .13), (-.38, .13), (-.38, -.13))]; sc = lambda k, x, y: [(round(round(x)+round(k)*a, 5), round(round(y)+round(k)*b, 5)) for a, b in u]
        s.loft("root", "xy(0)", sc(Rr, Rr*.62*C, Rr*.62*S), "xy(1500)", sc(Rr*.4, 1250*C, 1250*S), note="Yere yayılan kök" if i == 0 else "")
    k = c.part("core", "kırılınca görünen öz", CORE); k.cone("core", 1330, 1500, 1180, 1960, 9, note="Kırık yüzeydeki açık renk odun")
    for x, y, h in ((-600, 200, 2500), (250, -500, 2350), (500, 450, 2650), (-100, 700, 2300)): k.cone("splinter", 330, 1900, 40, h, 4, x, y)
    m = c.part("undergrowth", "dipteki eğrelti", MOSS)
    for x, y, r in ((-2700, -2100, 900), (2700, -1700, 750), (600, 2900, 950)): blob(m, x, y, 0, r, 520, 6, note="Kökler arası eğrelti" if x < 0 else "")
    t = c.part("trunk", "devrilen gövde", BARK)
    t.cone("trunk", 1500, 1720, 1130, 5200, 9, note="Ana gövde"); t.cone("trunk", 1130, 5200, 900, 9200, 9); t.cone("trunk", 900, 9200, 420, 13000, 9)
    def limb(a, b, w, w2, note=""): q = lambda p, v: box2(p[0]-v/2, p[0]+v/2, p[1]-v/2, p[1]+v/2); t.loft("branch", f"xy({a[2]:g})", q(a, w), f"xy({b[2]:g})", q(b, w2), note=note)
    for i, (a, b, w, w2) in enumerate((((-500, 0, 5600), (-4600, -500, 9600), 1050, 480), ((500, 100, 6400), (4500, -300, 10200), 1000, 460), ((0, 300, 7600), (1100, 3000, 11200), 900, 460), ((0, -300, 7400), (-800, -3000, 10600), 800, 400))): limb(a, b, w, w2, "Kalın dal" if i == 0 else "")
    limb((700, -200, 4300), (2700, -900, 5700), 520, 130, "Kırık kuru dal"); limb((-500, 500, 8600), (-3000, 2200, 11600), 620, 300)
    g = c.part("ridges", "kabuk sırtları", BARK2)
    for i, (z0, z1) in enumerate(((1900, 5000), (2500, 5600), (2100, 4700), (2900, 6100), (2000, 5200), (2300, 5000))):
        a = 2*math.pi*(i+.4)/6; f = lambda z: 1500-(z-1720)*.106-60; C, S = round(math.cos(a), 3), round(math.sin(a), 3)
        q = lambda z, w: box2(round(f(z)*C-w/2, 2), round(f(z)*C+w/2, 2), round(f(z)*S-w/2, 2), round(f(z)*S+w/2, 2)); g.loft("ridge", f"xy({z0})", q(z0, 340), f"xy({z1})", q(z1, 180), note="Derin kabuk sırtı" if i == 0 else "")
    F = ((0, .62), (.28, 1), (.62, .8), (1, .3))
    L = c.part("crown_low", "alt taç", LEAF2)
    for i, (x, y, z, r, h) in enumerate(((-5000, -500, 8500, 2500, 2500), (5000, -300, 9100, 2400, 2500), (-900, -3400, 9500, 2300, 2300), (1300, 3300, 9900, 2500, 2600), (-3400, 2500, 10400, 2200, 2300), (3300, -2600, 10300, 1900, 2000))): blob(L, x, y, z, r, h, 8, .5 if i % 2 else 0, "Koyu alt yapraklar" if i == 0 else "", q=F)
    M = c.part("crown_mid", "orta taç", LEAF)
    for i, (x, y, z, r, h) in enumerate(((-3000, -1300, 10900, 2800, 2800), (3000, -500, 11300, 2800, 2900), (200, 2000, 11900, 2800, 2900), (-300, -2300, 11900, 2300, 2300))): blob(M, x, y, z, r, h, 8, .5 if i % 2 else 0, "Orta yapraklar" if i == 0 else "", q=F)
    T = c.part("crown_top", "tepe", LEAF3)
    for i, (x, y, z, r, h) in enumerate(((300, 0, 13300, 2700, 2700), (-2500, 300, 12900, 1900, 1900), (2700, 900, 13300, 1700, 1700))): blob(T, x, y, z, r, h, 8, .5 if i % 2 else 0, "Güneş alan tepe" if i == 0 else "", q=F)
    c.move("tree", ["trunk", "ridges", "crown_low", "crown_mid", "crown_top"], "hinge", (0, -1300, 1750), (1, 0, 0), 86, trigger="event"); return c

def steelbridge():
    c = Prop("steelbridge", "Çelik ızgara köprü kemeri", BIG, "break")   # iç açıklık 15,2 x 7,1 m; yay kirişli orman yolu köprüsü
    b = c.part("footing", "beton ayaklar", CONC2)
    for s in (-1, 1): e = lambda a, b0: (min(s*a, s*b0), max(s*a, s*b0)); b.taper("footing", (*e(7600, 9900), -2400, 2400), 0, (*e(7620, 9650), -2150, 2150), 6500, "Eğimli beton ayak" if s < 0 else ""); b.box("bearing", *e(7600, 9800), -2300, 2300, 6490, 6900, note="Ayak başlığı" if s < 0 else "")
    h = c.part("warning", "ayak ikaz bantları", ORANGE)
    for s in (-1, 1):
        for i, z in enumerate((900, 2100, 3300)): y0 = -2400+250*z/6500; x0 = s*8700; h.py("hazard", ccw([(x0-900, z), (x0+900, z+500), (x0+900, z+1000), (x0-900, z+500)]), y0-60, y0+300, note="Eğik ikaz bandı" if s < 0 and i == 0 else "")
    p = c.part("chords", "yay ve ana kiriş", GIRDER, steel=True); w = c.part("webs", "askı ve çaprazlar", GIRDER, steel=True)
    P = [(-8800, 7560), (-6000, 9500), (-2900, 10650), (2900, 10650), (6000, 9500), (8800, 7560)]
    top = lambda x: next(z0+(z1-z0)*(x-x0)/(x1-x0) for (x0, z0), (x1, z1) in zip(P, P[1:]) if x0 <= x <= x1)
    for y in (-1800, 1800):
        q = y < 0; beam(p, "bow", P, 460, y-170, y+170, "Yay kiriş" if q else ""); p.box("bottom_chord", -9500, 9500, y-190, y+190, 7100, 7640, note="Ana kiriş" if q else "")
        for i, x in enumerate((-6000, -2900, 0, 2900, 6000)): w.box("hanger", x-110, x+110, y-90, y+90, 7630, top(x)-80, note="Askı" if q and i == 0 else "")
        for i, (x0, x1) in enumerate(((-6000, -2900), (-2900, 0), (2900, 0), (6000, 2900))): bary(w, "diagonal", (x0, top(x0)-160), (x1, 7640), 190, y-60, y+60, "Çapraz" if q and i == 0 else "")
    g = c.part("grating", "ızgara döşeme", STEEL2, steel=True)
    for i in range(15): x = -8400+i*1200; g.box("grate_bar", x-150, x+150, -1640, 1640, 7360, 7540, note="Izgara çubuğu" if i == 0 else "")
    [g.box("grate_runner", -9300, 9300, y-60, y+60, 7548, 7630, note="Boyuna çubuk" if y < 0 else "") for y in (-800, 0, 800)]
    t = c.part("ties", "enine üst bağlar", STEEL2, steel=True); [t.box("cross_tie", x-120, x+120, -1650, 1650, top(x)-130, top(x)+110, note="Üst bağ" if x < -5000 else "") for x in (-6000, -2900, 0, 2900, 6000)]
    m = c.part("panel", "etap panosu", BLACK); m.box("panel", -2300, 2300, -2130, -1970, 7180, 8620, note="Etap panosu"); f = c.part("panel_face", "pano yazısı", YELLOW); chevrons(f, -2000, 7450, 2, 620, 900, 330, -2170, -2100); number(f, "04", 900, 1150, 7900, -2170, -2100, "Etap numarası")
    r = c.part("rails", "korkuluk", ORANGE, steel=True)
    for y in (-1800, 1800): r.box("rail", -7750, 7750, y-150 if y > 0 else y+80, y-80 if y > 0 else y+150, 8250, 8370, note="Korkuluk" if y < 0 else "")
    l = c.part("lights", "geçiş lambaları", LAMP); [l.box("light", x-260, x+260, -1500, -900, 7180, 7370, note="Aşağı bakan lamba" if x < -4000 else "") for x in (-5400, 0, 5400)]; c.move("lights", ["lights"], "pulse", (0, -1200, 7275), (0, 0, 1), .015, .5); return c

# ---------- büyük
def sawmill():
    c = Prop("sawmill", "Kereste fabrikası", BIG, "break")
    b = c.part("footing", "beton zemin", CONC2); b.box("footing", -8000, 8000, -4400, 4400, 0, 300, note="Beton zemin")
    w = c.part("walls", "ahşap duvarlar", TIMBER); w.box("house", -300, 4900, -3600, 3700, 290, 5300, note="Kapalı atölye"); w.box("back_wall", -7300, -290, 3400, 3700, 290, 5300, note="Arka duvar"); w.box("side_wall", -7300, -7000, 500, 3700, 290, 5300, note="Yan duvar")
    for x in (-7300, 4600): w.px("gable", [(-3600, 5290), (3700, 5290), (50, 7250)], x, x+300, note="Alınlık" if x < 0 else "")
    t = c.part("posts", "ahşap direkler", BARK, steel=True)
    for x in (-7150, -4900, -2600): t.box("post", x-170, x+170, -3600, -3260, 290, 5300, note="Kalın direk" if x < -7000 else "")
    t.box("header", -7320, -290, -3620, -3240, 4900, 5320, note="Ön kiriş"); [bary(t, "brace", (x, 3700), (x+900, 4950), 240, -3560, -3300, "Payanda" if x < -7000 else "") for x in (-7100, -4850, -2550)]
    r = c.part("roof", "sac çatı", "#3E4A52"); r.px("roof", [(-4500, 4850), (50, 7270), (4600, 4850), (4600, 5180), (50, 7660), (-4500, 5180)], -7700, 5300, note="Koyu sac çatı"); r.px("monitor_roof", [(-1500, 8250), (50, 8950), (1600, 8250), (1600, 8450), (50, 9200), (-1500, 8450)], -5200, 3000, note="Havalandırma feneri çatısı")
    n = c.part("monitor", "havalandırma feneri", PLANK); n.box("monitor", -4900, 2700, -1150, 1250, 6900, 8420, note="Havalandırma feneri")
    g = c.part("glass", "camlar", GLASS); [g.box("monitor_glass", x, x+1500, -1210, -1140, 7550, 8150, note="Fener camı" if x < -4000 else "") for x in (-4600, -2750, -900, 950)]; g.box("window", 3050, 4500, -3660, -3590, 2700, 4200, note="Atölye camı")
    d = c.part("door", "sürgülü kapı", ORANGE); d.box("door", 0, 2500, -3720, -3590, 290, 3900, note="Sürgülü kapı"); d.box("eave_band", -320, 4920, -3690, -3590, 4500, 4850, note="Turuncu saçak bandı"); s = c.part("door_marks", "kapı çizgileri", WHITE); [slash(s, "door_slash", x, 600, 420, 1000, -3760, -3710, .6, "Eğik şerit" if x < 200 else "") for x in (100, 900, 1650)]; number(s, "7", 1100, 1250, 2850, -3760, -3710, "Atölye numarası")
    m = c.part("saw_bench", "testere tezgâhı", STEEL2); m.box("bench", -7000, -900, -2500, -1300, 290, 1000, note="Uzun tezgâh"); m.box("motor_case", -2300, -1300, -1250, -350, 290, 1700, note="Motor kutusu")
    a = c.part("blade", "daire testere", STEEL); K = 14; pts = []
    for i in range(K): u = 2*math.pi*i/K; v = 2*math.pi*(i+.75)/K; pts += [(-1800+1300*math.cos(u), 1500+1300*math.sin(u)), (-1800+1090*math.cos(v), 1500+1090*math.sin(v))]
    a.py("blade", pts, -1940, -1880, note="Dişli testere tablası"); a.py("blade_hub", ngon(230, 6, -1800, 1500), -1990, -1400, note="Mil"); c.move("blade", ["blade"], "spin", (-1800, -1910, 1500), (0, 1, 0), 320)
    q = c.part("cargo", "arabadaki tomruk", BARK2); e = c.part("cargo_core", "tomruk kesiti", CORE); logx(q, e, -6400, -3300, -1900, 1650, 480, 8, "Kesilen tomruk"); q.box("carriage", -6200, -3500, -2350, -1450, 990, 1230, note="Tomruk arabası"); c.move("cargo", ["cargo", "cargo_core"], "slide", (-4850, -1900, 1500), (1, 0, 0), 380, .35)
    y = c.part("cyclone", "talaş ayırıcı", STEEL, steel=True); y.cone("cyclone_cone", 260, 2300, 1050, 4600, 10, 6500, -200, "Konik talaş hunisi"); y.cyl("cyclone_drum", 1050, 4590, 6700, 10, 6500, -200, "Silindir gövde"); y.cone("cyclone_cap", 1200, 6690, 350, 7300, 10, 6500, -200, "Kapak"); y.box("duct", 4000, 6500, -550, 150, 5750, 6450, note="Emiş kanalı")
    [y.box("cyclone_leg", 6500+u*820-90, 6500+u*820+90, -200+v*820-90, -200+v*820+90, 290, 4900, note="Ayak" if u+v == -2 else "") for u in (-1, 1) for v in (-1, 1)]
    z = c.part("sawdust", "talaş yığını", SAWDUST); z.cone("sawdust", 1350, 290, 200, 1500, 8, 6500, -200, "Talaş yığını"); return c

def logcrane():
    c = Prop("logcrane", "Tomruk portal vinci", BIG, "topple")
    b = c.part("footing", "ray temeli", CONC2); [b.box("footing", x-650, x+650, -3600, 3600, 0, 320, note="Ray temeli" if x < 0 else "") for x in (-5600, 5600)]; k = c.part("rails", "yürüyüş takımı", BLACK, steel=True)
    for x in (-5600, 5600): k.box("rail_bar", x-90, x+90, -3500, 3500, 310, 420, note="Ray" if x < 0 else ""); [k.box("bogie", x-330, x+330, y-650, y+650, 400, 900, note="Yürüyüş arabası" if x+y < -7000 else "") for y in (-2300, 2300)]
    f = c.part("legs", "portal ayaklar", YELLOW, steel=True)
    for x in (-5600, 5600):
        [barx(f, "leg", (y, 880), (y*.35, 8000), 460, x-230, x+230, "Eğik ayak" if x+y < -7000 else "") for y in (-2300, 2300)]; f.box("leg_tie", x-190, x+190, -1700, 1700, 3300, 3700, note="Ayak bağı" if x < 0 else "")
    f.box("girder", -7800, 7800, -1050, -450, 7950, 9000, note="Kutu kiriş"); f.box("girder", -7800, 7800, 450, 1050, 7950, 9000); [f.box("end_tie", x-200, x+200, -460, 460, 8200, 8800, note="Uç bağ" if x < 0 else "") for x in (-7500, 7500)]
    m = c.part("marks", "ikaz şeritleri", BLACK); [slash(m, "stripe", x, 8060, 500, 830, -1110, -1040, .6, "Eğik ikaz şeridi" if x < -7000 else "") for x in (-7700, -6500, 5600, 6800)]; number(m, "2", 760, 0, 8475, -1110, -1040, "Vinç numarası"); [slash(m, "number_slash", x, 8060, 220, 830, -1110, -1040, .6) for x in (-1500, 900)]
    d = c.part("cab", "kumanda kabini", ORANGE); d.box("cab", 3400, 4900, -1500, 200, 5900, 7960, note="Asılı kumanda kabini"); g = c.part("glass", "kabin camı", GLASS); g.box("cab_glass", 3560, 4740, -1560, -1490, 6450, 7600, note="Ön cam"); g.box("cab_side", 3350, 3410, -1300, 0, 6450, 7600, note="Yan cam")
    t = c.part("trolley", "yük arabası", STEEL2, steel=True); t.box("trolley", -2300, -500, -1150, 1150, 9000, 9500, note="Yük arabası"); t.box("winch", -1850, -950, -500, 500, 9490, 9950, note="Halat tamburu"); u = c.part("ropes", "halatlar", BLACK, steel=True); [u.box("rope", x-45, x+45, -45, 45, 4700, 9010, note="Halat" if x < -1500 else "") for x in (-1900, -900)]
    a = c.part("grapple", "tomruk kepçesi", ORANGE, steel=True); a.box("grapple_head", -2100, -700, -300, 300, 4350, 4760, note="Kepçe başlığı")
    for x in (-1950, -1000): [a.px("claw", ccw([(s*150, 4400), (s*300, 4500), (s*1050, 3700), (s*950, 2900), (s*820, 2920), (s*860, 3620)]), x, x+150, note="Kepçe kolu" if x < -1500 and s < 0 else "") for s in (-1, 1)]
    q = c.part("cargo", "tutulan tomruklar", BARK); e = c.part("cargo_core", "tomruk kesitleri", CORE); [logx(q, e, x0, x1, y, z, 400, 7, "Tutulan tomruk" if z > 3600 else "") for x0, x1, y, z in ((-4100, 1300, 0, 3900), (-3900, 1500, -400, 3260), (-4200, 1100, 410, 3240))]
    c.move("cargo", ["ropes", "grapple", "cargo", "cargo_core"], "swing", (-1400, 0, 9000), (0, 1, 0), 4, .5)
    n = c.part("stack", "yerdeki tomruklar", BARK2); h = c.part("stack_core", "istif kesitleri", CORE); [logx(n, h, -3600+o, 3000+o, y, z, 470, 7, "Yerdeki istif" if i == 0 else "") for i, (y, z, o) in enumerate(((-950, 430, 0), (0, 430, 250), (950, 430, -150), (-470, 1230, 120), (480, 1230, 300)))]; return c

def firetower():
    c = Prop("firetower", "Yangın gözetleme kulesi", BIG, "topple")
    b = c.part("footing", "beton pabuçlar", CONC2); [b.taper("footing", (x-600, x+600, y-600, y+600), 0, (x-400, x+400, y-400, y+400), 600, "Beton pabuç" if x+y < -5000 else "") for x in (-2700, 2700) for y in (-2700, 2700)]
    Z = (560, 3700, 6700, 9500); H = lambda z: 2700-1100*(z-560)/8940
    f = c.part("legs", "ahşap ayaklar", TIMBER, steel=True); x_ = c.part("braces", "çaprazlar", BARK, steel=True)
    for i, (z0, z1) in enumerate(zip(Z, Z[1:])):
        h0, h1 = H(z0), H(z1)
        for x in (-1, 1): [strut(f, "leg", (x*h0, y*h0, z0), (x*h1, y*h1, z1), 420, note="Kalın ayak" if x+y == -2 and i == 0 else "") for y in (-1, 1)]
        for s in (-1, 1): f.box("ring_x", -h1-150, h1+150, s*h1-110, s*h1+110, z1-260, z1-20, note="Yatay kuşak" if s < 0 and i == 0 else ""); f.box("ring_y", s*h1-110, s*h1+110, -h1, h1, z1-260, z1-20)
        o = 1 if i % 2 else -1
        for s in (-1, 1): strut(x_, "brace", (o*h0, s*h0, z0+60), (-o*h1, s*h1, z1-240), 210, note="Çapraz" if s < 0 and i == 0 else ""); strut(x_, "brace", (s*h0, -o*h0, z0+60), (s*h1, o*h1, z1-240), 210)
    d = c.part("deck", "sahanlık", PLANK); d.box("deck", -2700, 2700, -2700, 2700, 9480, 9750, note="Geniş sahanlık"); [d.box("cabin_wall", -1800, 1800, -1800, 1800, z0, z1, note="Kabin alt duvarı" if z0 < 10000 else "") for z0, z1 in ((9740, 10700),)]; [d.box("corner", x*1800-(x+1)*130, x*1800-(x-1)*130, y*1800-(y+1)*130, y*1800-(y-1)*130, 10690, 12100, note="Köşe dikmesi" if x+y == -2 else "") for x in (-1, 1) for y in (-1, 1)]
    g = c.part("glass", "çepeçevre cam", GLASS); g.box("glass", -1680, 1680, -1680, 1680, 10690, 12100, note="Çepeçevre cam")
    r = c.part("roof", "sac çatı", RED); r.taper("roof", (-2500, 2500, -2500, 2500), 12080, (-350, 350, -350, 350), 13300, "Kırma sac çatı"); e = c.part("railing", "korkuluk", BARK, steel=True); [e.box("rail", -2690, 2690, s*2640-50, s*2640+50, z, z+110, note="Korkuluk" if s < 0 and z < 10400 else "") for s in (-1, 1) for z in (10230, 10680)]; [e.box("rail", s*2640-50, s*2640+50, -2580, 2580, z, z+110) for s in (-1, 1) for z in (10230, 10680)]
    [e.box("rail_post", x-60, x+60, s*2520-60, s*2520+60, 9740, 10780, note="Korkuluk dikmesi" if x+s < -2500 else "") for x in (-2500, 0, 2500) for s in (-1, 1)]
    l = c.part("ladder", "merdiven", STEEL, steel=True); [l.loft("ladder_side", "xy(0)", box2(x-50, x+50, -3150, -3050), "xy(9700)", box2(x-50, x+50, -2830, -2730), note="Dik merdiven" if x < 0 else "") for x in (-330, 330)]; [l.box("rung", -275, 275, -3130+320*z/9700, -3070+320*z/9700, z, z+80) for z in range(700, 9600, 1100)]
    a = c.part("mast", "telsiz direği", STEEL, steel=True); a.cyl("mast", 60, 13250, 15400, 6, note="Telsiz direği"); [a.box("mast_arm", -w/2, w/2, -30, 30, z, z+60) for w, z in ((1100, 14300), (750, 14800))]
    s = c.part("beacon", "ikaz lambası", ORANGE); s.cyl("beacon", 170, 15390, 15750, 6, note="Tepe lambası"); c.move("beacon", ["beacon"], "pulse", (0, 0, 15570), (0, 0, 1), .22, 1.2)
    w = c.part("sign", "kule numarası", WHITE); w.box("sign", -900, 900, -1860, -1790, 9950, 10600, note="Numara levhası"); n = c.part("sign_mark", "numara", BLACK); number(n, "31", 480, 0, 10275, -1900, -1850, "Kule numarası"); return c

def falls():
    c = Prop("falls", "Şelaleli kayalık", BIG, "solid")
    r = c.part("rock_back", "arka kayalık", STONE2); crag(r, "rock", 0, 1300, 11600, 5200, [(0,1,0,0),(3600,.95,0,60),(3850,.86,0,160),(7200,.8,100,220),(7450,.7,100,300),(9000,.64,150,350)], 0, "Katmanlı arka kaya")
    s = c.part("rock_front", "yan kayalar", STONE); crag(s, "rock", -3900, -900, 4300, 4300, [(0,1,0,0),(3000,.93,0,60),(3200,.8,-60,120),(5600,.72,-80,150)], 1, "Sol kaya"); crag(s, "rock", 3700, -800, 4600, 4300, [(0,1,0,0),(2100,.94,0,40),(2300,.82,80,120),(4500,.74,90,150)], 2, "Sağ kaya")
    crag(s, "ledge", 0, -900, 3800, 2300, [(0,1,0,0),(1500,.93,0,40),(1800,.84,0,60)], 0, "Ara basamak")
    m = c.part("moss", "yosunlu tepeler", MOSS); cap(m, "moss", 0, 1300, 11600, 5200, [(9000,.64,150,350)], 0, "Otlu tepe"); cap(m, "moss", -3900, -900, 4300, 4300, [(5600,.72,-80,150)], 1); cap(m, "moss", 3700, -800, 4600, 4300, [(4500,.74,90,150)], 2)
    w = c.part("water", "akan su", WATER); w.px("fall", [(-900,8950),(-900,9250),(1300,9250),(1300,8950)], -900, 900, note="Yatak"); w.px("fall", [(-1500,1700),(-1250,8000),(-900,9240),(-550,9000),(-900,7800),(-1050,1700)], -820, 820, note="Yüksek düşüş"); w.px("fall", [(-2250,150),(-2100,1850),(-1000,1980),(-1000,1700),(-1750,1650),(-1850,150)], -1250, 1250, note="Alt düşüş"); crag(w, "pool", 0, -2900, 6200, 2700, [(0,1,0,0),(230,.95,0,0)], 1, "Gölcük")
    f = c.part("foam", "köpük", FOAM); [f.px("streak", [(y-1545+0, z0), (y-1545+(z1-z0)*.0397, z1), (y-1445+(z1-z0)*.0397, z1), (y-1445, z0)], x, x+170, note="Köpük şeridi" if i == 0 else "") for i, (x, z0, z1, y) in enumerate(((-600, 1900, 6300, 0), (-120, 3000, 7700, 45), (380, 1900, 5400, 0)))]; crag(f, "splash", 0, -2150, 3100, 900, [(200,1,0,0),(480,.7,0,0)], 0, "Dipte köpük"); crag(f, "splash", 0, -1500, 1900, 700, [(1750,1,0,0),(2150,.65,0,0)], 0)
    c.move("water", ["water", "foam"], "flow", (0, -1300, 4500), (0, 0, -1), 1.8)
    l = c.part("log", "kayaya takılı kütük", BARK); l.loft("fallen_trunk", "yz(-3500)", ngon(330, 7, -2500, 3500), "yz(3300)", ngon(240, 7, -2350, 1500), note="Kayaya takılı kütük"); q = c.part("log_core", "kütük kesiti", CORE); q.px("log_core", ngon(250, 7, -2500, 3500), -3530, -3480, note="Açık renk kesit"); b = c.part("firs", "tepede çamlar", FIR)
    for i, (x, y, z, h, rr) in enumerate(((-3100, 1700, 7300, 3300, 1100), (3700, 1900, 7300, 2800, 950), (2300, 2300, 9100, 2500, 850))): b.cone("fir_low", rr, z+400, rr*.4, z+h*.62, 7, x, y, "Küçük çam" if i == 0 else ""); b.cone("fir_top", rr*.72, z+h*.5, 60, z+h+500, 7, x, y); l.cyl("fir_trunk", 150, z-700, z+500, 5, x, y)
    return c

def pine():
    c = Prop("pine", "Yüksek ladin", MEDIUM, "topple")
    t = c.part("trunk", "gövde", BARK); t.cone("trunk", 480, 0, 330, 3200, 7, note="Reçineli gövde"); t.cone("trunk", 330, 3190, 90, 11200, 7); [t.cone("root", 330, 0, 90, 700, 5, x, y, "Kök" if x < 0 else "") for x, y in ((-430, -200), (380, -260), (60, 460))]
    k = c.part("snags", "kuru dal dipleri", BARK2); [strut(k, "snag", a, b, 120, note="Kuru dal" if i == 0 else "") for i, (a, b) in enumerate((((0,0,1700),(-900,-150,2050)), ((0,0,2200),(850,200,2600)), ((0,0,1500),(150,-800,1900))))]
    A = c.part("boughs", "koyu dallar", FIR2); B = c.part("boughs_light", "açık dallar", FIR)
    T = [(2500, 2350, 2300), (2280, 3700, 2250), (1980, 5050, 2150), (1660, 6350, 2050), (1300, 7600, 1950), (930, 8800, 1800), (560, 9900, 1900)]
    for i, (r, z, h) in enumerate(T):
        p = B if i % 2 else A; o = (90, -70, 60, -50, 40, -20, 0)[i]; n = "bough" if i < 6 else "leader"; ph = .5 if i % 2 else 0
        p.loft(n, f"xy({z-380})", ngon(r*.8, 9, o, -o, ph), f"xy({z})", ngon(r, 9, o, -o, ph), note="Sarkan dal katı" if i < 2 else ""); p.loft(n, f"xy({z})", ngon(r, 9, o, -o, ph), f"xy({z+h})", ngon(r*.24, 9, o, -o, ph))
    return c

# ---------- orta
def birch():
    c = Prop("birch", "Huş kümesi", MEDIUM, "topple")
    t = c.part("trunks", "beyaz gövdeler", BIRCH); m = c.part("bark_marks", "koyu kabuk izleri", BLACK); D = c.part("leaves_dark", "koyu yapraklar", LEAF2); L = c.part("leaves", "yapraklar", LEAF3)
    for i, (x, y, dx, dy, h, r) in enumerate(((-500, 0, -700, -100, 8200, 270), (500, 250, 800, 200, 7300, 230), (150, -550, 250, -500, 6000, 190))):
        t.loft("trunk", "xy(0)", ngon(r, 7, x, y), f"xy({h})", ngon(r*.4, 7, x+dx, y+dy), note="Eğik gövde" if i == 0 else ""); f = lambda z: (x+dx*z/h, y+dy*z/h)
        for j, z in enumerate((700, 1650, 2500, 3500)): a, b = f(z); q = r*(1-.6*z/h); m.box("mark", a-q*.75, a+q*.35, b-q-22, b-q*.5, z, z+130, note="Kabuk izi" if i+j == 0 else "")
        for j, (k, R, H, ox, oy) in enumerate(((.40, 1150, 2300, -500, 250), (.56, 1300, 2700, 380, -250), (.76, 900, 2900, -60, 60))): a, b = f(h*k); blob(D if j == 0 else L, a+ox, b+oy, h*k-300, R*(1-.1*i), H*(1-.08*i), 7, .5 if j % 2 else 0, "Yaprak kümesi" if i == 0 and j < 2 else "", q=((0, .35), (.26, 1), (.62, .66), (1, .1)))
    u = c.part("undergrowth", "dipteki ot", MOSS); crag(u, "tuft", 0, 0, 2600, 1900, [(0,1,0,0),(220,.8,0,0)], 0, "Ot tümseği"); return c

def judge():
    c = Prop("judge", "Hakem kulesi", MEDIUM, "topple")
    s = c.part("legs", "çelik iskele", STEEL, steel=True)
    for x in (-1500, 1500):
        for y in (-1150, 1150): s.box("leg", x-75, x+75, y-75, y+75, 90, 3000, note="Ayak" if x+y < -2600 else ""); s.box("shoe", x-240, x+240, y-240, y+240, 0, 100, note="Taban levhası" if x+y < -2600 else "")
    for y in (-1150, 1150): bary(s, "brace", (-1500, 300), (1500, 2700), 110, y-40, y+40, "Çapraz" if y < 0 else ""); s.box("tie", -1500, 1500, y-50, y+50, 1500, 1610)
    for x in (-1500, 1500): barx(s, "side_brace", (-1150, 300), (1150, 2700), 110, x-40, x+40)
    d = c.part("deck", "ahşap döşeme", PLANK); d.box("deck", -2000, 2000, -1600, 1600, 2980, 3150, note="Sahanlık")
    w = c.part("cabin", "kabin", ORANGE); w.box("cabin_low", -1800, 1800, -1300, 1300, 3140, 4100, note="Kabin gövdesi"); [w.box("post", x*1800-(x+1)*100, x*1800-(x-1)*100, y*1300-(y+1)*100, y*1300-(y-1)*100, 4090, 5350, note="Köşe dikmesi" if x+y == -2 else "") for x in (-1, 1) for y in (-1, 1)]; w.box("back_wall", -1790, 1790, 1150, 1290, 4090, 5350, note="Arka duvar")
    o = c.part("roof", "çatı", WHITE); o.px("roof", [(-1750,5330),(1650,5330),(1650,5480),(-1750,5760)], -2150, 2150, note="Eğimli çatı"); k = c.part("roof_edge", "koyu çatı kenarı", BLACK); k.box("roof_edge", -2160, 2160, -1800, -1740, 5320, 5770, note="Çatı alnı")
    p = c.part("plate", "numara levhası", WHITE); p.box("plate", -1000, 1000, -1360, -1290, 3280, 3980, note="Beyaz levha"); n = c.part("plate_mark", "etap numarası", BLACK); number(n, "12", 520, -350, 3630, -1400, -1350, "Hakem noktası"); slash(n, "plate_slash", 350, 3370, 170, 520, -1400, -1350, .5); slash(n, "plate_slash", 620, 3370, 90, 520, -1400, -1350, .5)
    m = c.part("marshal", "görevli", "#2B3040"); m.taper("marshal", (-950, -450, -350, 0), 4050, (-1000, -400, -400, 30), 4750, "Görevlinin gövdesi"); v = c.part("vest", "yelek ve kask", YELLOW); v.box("vest", -1010, -390, -420, 50, 4300, 4640, note="İkaz yeleği"); v.cyl("helmet", 175, 4800, 4990, 7, -700, -190, "Kask"); v.cone("helmet_top", 175, 4989, 95, 5080, 7, -700, -190); m.box("visor", -840, -560, -390, -190, 4850, 4930, note="Vizör")
    f = c.part("flag", "sarı bayrak", YELLOW); f.px("flag_shape", [(-2700,4900),(-1900,4980),(-1900,5560),(-2700,5480)], 1240, 1275, note="Sarı bayrak"); a = c.part("flag_pole", "bayrak sopası", BLACK); a.px("flag_pole", [(-1500,4250),(-1430,4250),(-1870,5650),(-1940,5650)], 1235, 1285, note="Bayrak sopası"); c.move("flag", ["flag", "flag_pole"], "swing", (1260, -1460, 4260), (0, 1, 0), 16, 3)
    l = c.part("lamp", "ikaz lambası", RED); l.cyl("lamp", 170, 5560, 5920, 6, -1500, 0, "Tepe lambası"); c.move("lamp", ["lamp"], "pulse", (-1500, 0, 5750), (0, 0, 1), .2, 2)
    t = c.part("ladder", "merdiven", STEEL2, steel=True); [barx(t, "ladder_side", (y0, 0), (y0-700, 3150), 90, 2010+q, 2080+q, "Merdiven" if q == 0 and y0 > 0 else "") for y0 in (750,) for q in (0, 620)]; [t.box("rung", 2086, 2624, 750-z*.2222-60, 750-z*.2222+60, z, z+60) for z in (450, 950, 1450, 1950, 2450, 2950)]; t.box("ladder_stay", 1980, 2700, -20, 100, 3000, 3080); return c

def skidder():
    c = Prop("skidder", "Tomruk çekici", MEDIUM, "solid")   # yolun kenarına park etmiş orman makinesi; ön = -X
    y = c.part("chassis", "sarı gövde", YELLOW); y.py("hood", [(-2700,1050),(-2700,1950),(-2450,2150),(-700,2250),(-700,1050)], -650, 650, note="Motor kaputu"); y.box("rear_frame", 300, 2500, -600, 600, 1000, 1650, note="Arka şasi")
    [y.box("fender", x0, x0+1500, s*1070-430, s*1070+430, 1880, 1980, note="Çamurluk" if s < 0 and x0 < 0 else "") for x0 in (-2350, 800) for s in (-1, 1)]
    k = c.part("frame_dark", "koyu şasi", BLACK); k.box("belly", -2500, 2400, -450, 450, 700, 1080, note="Alt şasi"); k.box("joint_pin", -350, 350, -380, 380, 900, 1700, note="Bel mafsalı"); k.box("grille", -2760, -2690, -520, 520, 1200, 1850, note="Radyatör ızgarası")
    k.py("blade", [(-3500,250),(-3380,250),(-3300,700),(-3420,1250),(-3560,1250),(-3440,700)], -1250, 1250, note="Ön itme bıçağı"); [k.box("blade_arm", -3400, -2300, s*600-80, s*600+80, 620, 800, note="Bıçak kolu" if s < 0 else "") for s in (-1, 1)]
    a = c.part("cab", "kabin", YELLOW); a.box("cab_low", -750, 500, -720, 720, 1600, 2150, note="Kabin alt gövdesi"); [a.box("cab_post", x-60, x+60, s*660-60, s*660+60, 2140, 3300, note="Kabin dikmesi" if x < 0 and s < 0 else "") for x in (-690, 440) for s in (-1, 1)]; a.box("cab_roof", -850, 600, -800, 800, 3290, 3440, note="Kabin tavanı"); g = c.part("glass", "kabin camı", GLASS); g.box("glass", -700, 450, -650, 650, 2140, 3300, note="Kabin camı")
    w = c.part("tyres", "iri lastikler", BLACK); r = c.part("rims", "jantlar", ORANGE); T = 7
    for x in (-1600, 1550):
        for s in (-1, 1):
            q = []
            for i in range(T): u = 2*math.pi*i/T-math.pi/2; q += [(x+900/math.cos(.16)*math.cos(u-.16), 900+900/math.cos(.16)*math.sin(u-.16)), (x+900/math.cos(.16)*math.cos(u+.16), 900+900/math.cos(.16)*math.sin(u+.16)), (x+800*math.cos(u+.22), 900+800*math.sin(u+.22)), (x+800*math.cos(u-.22+2*math.pi/T), 900+800*math.sin(u-.22+2*math.pi/T))]
            w.py("tyre", ccw(q), min(s*750, s*1400), max(s*750, s*1400), note="Dişli lastik" if x+s < -1600 else ""); r.py("rim", ngon(440, 8, x, 900), min(s*760, s*1425), max(s*760, s*1425), note="Jant" if x+s < -1600 else ""); k.py("hub", ngon(170, 6, x, 900), min(s*760, s*1470), max(s*760, s*1470))
    b = c.part("boom", "çekme kolu", STEEL2, steel=True); [b.py("boom", [(1500,1600),(1900,1600),(2650,3050),(2650,3250),(2350,3250)], s*430-90, s*430+90, note="Arka kemer kolu" if s < 0 else "") for s in (-1, 1)]; b.box("boom_top", 2330, 2660, -520, 520, 3050, 3260, note="Üst kiriş"); b.box("grapple_link", 2430, 2570, -70, 70, 2050, 3060, note="Askı"); [b.px("claw", ccw([(s*90,2150),(s*250,2150),(s*620,1650),(s*520,1150),(s*420,1180),(s*470,1600)]), 2400, 2600, note="Kepçe kolu" if s < 0 else "") for s in (-1, 1)]
    o = c.part("cargo", "çekilen tomruk", BARK); e = c.part("cargo_core", "tomruk kesiti", CORE); o.loft("cargo", "yz(2150)", ngon(400, 7, 0, 1550), "yz(5000)", ngon(330, 7, 0, 340), note="Yere sürtünen tomruk"); e.px("cargo_core", ngon(300, 7, 0, 1550), 2120, 2200, note="Açık renk kesit"); e.px("cargo_core", ngon(240, 7, 0, 340), 4960, 5025)
    p = c.part("exhaust", "egzoz ve far", STEEL); p.box("exhaust", -1250, -1110, 330, 470, 2200, 3150, note="Dik egzoz"); l = c.part("beacon", "tepe lambası", ORANGE); l.cyl("beacon", 130, 3430, 3680, 6, -100, 0, "Tepe lambası"); c.move("beacon", ["beacon"], "pulse", (-100, 0, 3555), (0, 0, 1), .22, 1.6)
    n = c.part("numbers", "makine numarası", BLACK); number(n, "18", 330, 1300, 1330, -650, -590, "Makine numarası"); return c

def logstack():
    c = Prop("logstack", "Tomruk istifi", MEDIUM, "break")
    b = c.part("logs", "kabuklu tomruklar", BARK); d = c.part("logs_dark", "koyu tomruklar", BARK2); e = c.part("log_cores", "açık renk kesitler", CORE); S = [(x, 560) for x in (-2250, -1130, 0, 1130, 2250)]+[(x, 1510) for x in (-1690, -560, 560, 1690)]+[(x, 2460) for x in (-1130, 0, 1130)]
    for i, (x, z) in enumerate(S): o = (0, 180, -120, 90, -200, 150, -60, 60, -150, 120, -90, 40)[i]; logy(d if i % 3 == 1 else b, e, -2700+o, 2700+o, x, z, (545, 520, 550, 530, 540, 525, 545, 535, 520, 540, 550, 520)[i], 8, "Tomruk" if i < 2 else "")
    k = c.part("stakes", "çelik dikmeler", STEEL2, steel=True)
    for y in (-1500, 1500): k.box("bunk", -3050, 3050, y-130, y+130, 0, 170, note="Alt kiriş" if y < 0 else ""); [k.box("stake", x-90, x+90, y-90, y+90, 160, 2700, note="Dikme" if x+y < -4000 else "") for x in (-2900, 2900)]
    m = c.part("marks", "boya işaretleri", ORANGE); [m.box("paint_mark", x-60, x+60, -2790+o, -2700+o, z-230, z+230, note="Kesim işareti" if i == 0 else "") for i, (x, z, o) in enumerate(((-1130, 560, 180), (560, 1510, 60), (0, 2460, -90)))]; m.box("tag", -3010, -2790, -1640, -1580, 1300, 2300, note="İstif etiketi"); return c

def boiler():
    c = Prop("boiler", "Kereste kurutma kazanı", MEDIUM, "burst")
    b = c.part("saddles", "beton beşik", CONC2); b.box("slab", -3000, 3000, -1400, 1400, 0, 220, note="Beton radye"); [b.box("saddle", x-250, x+250, -1000, 1000, 210, 1000, note="Beşik" if x < 0 else "") for x in (-1500, 1500)]
    t = c.part("shell", "kazan gövdesi", RED); t.px("shell", ngon(1150, 10, 0, 1850), -2200, 2200, note="Yatık kazan"); [t.loft("dome", f"yz({s*2190})", ngon(1100, 10, 0, 1850), f"yz({s*2520})", ngon(720, 10, 0, 1850), note="Bombeli kapak" if s < 0 else "") for s in (-1, 1)]
    k = c.part("bands", "çelik kuşaklar", BLACK); [k.px("band", ngon(1195, 10, 0, 1850), x-70, x+70, note="Kuşak" if x < -1000 else "") for x in (-1500, 0, 1500)]; k.box("firebox", 2350, 3050, -700, 700, 220, 1700, note="Ocak kutusu"); k.box("control_box", -1100, -300, -1330, -1080, 1450, 2250, note="Kumanda kutusu")
    s = c.part("pipes", "baca ve borular", STEEL, steel=True); s.cyl("flue", 300, 1650, 5200, 8, 2700, 0, "Baca"); s.cone("flue_cap", 460, 5190, 180, 5500, 8, 2700, 0, "Baca şapkası"); s.cyl("steam_dome", 420, 2850, 3500, 8, -700, 0, "Buhar kubbesi"); s.box("steam_pipe", -2900, -700, -110, 110, 3150, 3370, note="Buhar borusu"); s.box("steam_drop", -3000, -2780, -110, 110, 210, 3370); s.cyl("valve_stem", 60, 3490, 3800, 6, -700, 0)
    v = c.part("valve", "vana çarkı", YELLOW); v.cyl("valve_wheel", 300, 3790, 3880, 8, -700, 0, "Vana çarkı"); w = c.part("marks", "beyaz işaretler", WHITE); w.box("plate", 350, 1250, -1215, -1090, 1550, 2150, note="Uyarı plakası"); h = c.part("hazard", "basınç işareti", BLACK); h.py("hazard", [(570,1620),(1030,1620),(800,2080)], -1255, -1210, note="Basınç uyarısı")
    g = c.part("gauge", "gösterge", LAMP); g.box("gauge", -980, -640, -1370, -1320, 1800, 2130, note="Işıklı gösterge"); c.move("gauge", ["gauge"], "pulse", (-810, -1345, 1965), (0, 1, 0), .1, 1.4); f = c.part("fire", "ocak ateşi", ORANGE); f.box("fire", 2450, 2950, -760, -690, 420, 900, note="Ocak ağzı"); return c

def fueltank():
    c = Prop("fueltank", "Makine yakıt tankı", MEDIUM, "burst")
    f = c.part("trestle", "çelik sehpa", BLACK, steel=True)
    for x in (-1050, 1050): [barx(f, "leg", (s*950, 0), (s*520, 1900), 150, x-75, x+75, "Eğik ayak" if x < 0 and s < 0 else "") for s in (-1, 1)]; f.box("saddle", x-90, x+90, -700, 700, 1780, 1960, note="Beşik" if x < 0 else "")
    [f.box("tie", -1050, 1050, s*730-45, s*730+45, 900, 1000, note="Bağ" if s < 0 else "") for s in (-1, 1)]
    t = c.part("tank", "yakıt tankı", WHITE); t.px("tank", ngon(800, 10, 0, 2650), -1700, 1700, note="Yatık tank"); [t.loft("tank_end", f"yz({s*1690})", ngon(770, 10, 0, 2650), f"yz({s*1900})", ngon(500, 10, 0, 2650), note="Bombeli uç" if s < 0 else "") for s in (-1, 1)]
    r = c.part("bands", "kırmızı kuşaklar", RED); [r.px("band", ngon(830, 10, 0, 2650), x-190, x+190, note="Kırmızı kuşak" if x < 0 else "") for x in (-1150, 1150)]; r.box("fill_cap", -200, 200, -200, 200, 3380, 3640, note="Dolum kapağı"); h = c.part("mark", "yanıcı işareti", BLACK); h.py("flame", [(-250,2400),(250,2400),(330,2720),(60,3000),(0,2820),(-200,3000),(-330,2700)], -850, -780, note="Yanıcı madde işareti")
    p = c.part("pump", "pompa ve hortum", ORANGE); p.box("pump", -330, 330, -1000, -520, 0, 1300, note="Pompa kutusu"); s = c.part("pipe", "boru", STEEL); s.box("feed_pipe", -60, 60, -700, -580, 1290, 2100, note="İniş borusu"); s.box("pump_dial", -200, 200, -1040, -995, 820, 1120, note="Sayaç"); s.box("hose", 330, 420, -900, -800, 250, 1050, note="Hortum"); s.box("nozzle", 330, 560, -930, -770, 1000, 1100); return c

# ---------- küçük
def logbarrier():
    c = Prop("logbarrier", "Tomruk bariyeri", SMALL, "break")
    b = c.part("logs", "üst üste tomruklar", BARK); e = c.part("log_cores", "açık renk kesitler", CORE); [logx(b, e, -2500+o, 2500+o, y, z, 300, 7, "Yatık tomruk" if i == 0 else "") for i, (y, z, o) in enumerate(((-290, 275, 0), (290, 275, 80), (0, 790, -60)))]
    k = c.part("stakes", "çelik kazıklar", STEEL2, steel=True); [k.box("stake", x-60, x+60, y-50, y+50, 0, 1250, note="Kazık" if x+y < -2000 else "") for x in (-1800, 1800) for y in (-640, 640)]; [k.box("strap", x-60, x+60, -640, 640, 1130, 1200, note="Bağ demiri" if x < 0 else "") for x in (-1800, 1800)]
    w = c.part("board", "beyaz pano", WHITE); w.box("board", -1650, 1650, -700, -630, 330, 900, note="Ön pano"); o = c.part("board_marks", "turuncu şeritler", ORANGE); [slash(o, "stripe", x, 330, 330, 570, -735, -695, .6, "Eğik şerit" if x < -1500 else "") for x in (-1640, -950, -260, 430, 960)]; return c

def fallenlog():
    c = Prop("fallenlog", "Kırık kütük", SMALL, "break")
    b = c.part("trunk", "devrik gövde", BARK); b.loft("trunk", "yz(-2300)", ngon(560, 8, 0, 520), "yz(700)", ngon(470, 8, 0, 440), note="Devrik gövde"); b.loft("trunk_end", "yz(900)", ngon(460, 8, 60, 430), "yz(2400)", ngon(360, 8, 260, 335), note="Kopan parça"); [strut(b, "branch", a, d, w, note="Kırık dal" if i == 0 else "") for i, (a, d, w) in enumerate((((-1200,-150,700),(-1500,-500,1700),200), ((-200,150,650),(150,500,1500),170), ((1600,150,450),(1900,-250,1200),140)))]
    k = c.part("core", "açık renk odun", CORE); k.px("cut_face", ngon(440, 8, 0, 520), -2330, -2200, note="Testere kesiği"); [k.loft("splinter", f"yz({x0})", box2(y-w, y+w, z-w, z+w), f"yz({x1})", box2(y-20, y+20, z-20, z+20), note="Kıymık" if i == 0 else "") for i, (x0, x1, y, z, w) in enumerate(((650, 1150, -150, 550, 130), (650, 1050, 170, 330, 120), (650, 980, 30, 720, 90)))]; k.px("end_face", ngon(280, 8, 260, 335), 2350, 2425)
    m = c.part("moss", "yosun", MOSS); m.taper("moss", (-1950, -950, -330, 300), 880, (-1800, -1100, -200, 200), 1110, "Yosun örtüsü"); m.taper("moss", (-700, 150, -280, 260), 790, (-560, 20, -170, 160), 1010); return c

def stump():
    c = Prop("stump", "Kesilmiş kütük", SMALL, "solid")
    b = c.part("stump_body", "kabuklu dip", BARK); b.cone("stump", 860, 0, 620, 800, 9, note="Kütük")
    for i in range(5): a = 2*math.pi*(i+.3)/5; C, S = round(math.cos(a), 3), round(math.sin(a), 3); q = lambda k, x: [(round(round(x*C)+k*round(d*C-w*S, 3), 5), round(round(x*S)+k*round(d*S+w*C, 3), 5)) for d, w in ((.5,-.2),(.5,.2),(-.5,.2),(-.5,-.2))]; b.loft("root", "xy(0)", q(900, 880), "xy(480)", q(420, 600), note="Kök" if i == 0 else "")
    k = c.part("cut_face", "kesim yüzü", CORE); k.cyl("cut_face", 540, 780, 840, 9, note="Kesim yüzü"); k.loft("hinge_step", "xy(830)", box2(-420, 420, 80, 330), "xy(960)", box2(-380, 380, 150, 300), note="Kırılma payı"); r = c.part("heart", "öz halkası", PLANK); r.cyl("heart", 250, 830, 855, 7, 0, -150, "Öz halkası"); m = c.part("paint_mark", "kesim işareti", ORANGE); m.box("paint_mark", -170, 170, -800, -560, 330, 480, note="Orman işareti"); return c

def rock():
    c = Prop("rock", "Yosunlu kaya", SMALL, "solid")
    s = c.part("rock_body", "kaya", STONE); crag(s, "rock", 0, 0, 2500, 1900, [(0,1,0,0),(750,.95,0,20),(850,.84,-40,60),(1500,.7,-90,90)], 0, "Katmanlı kaya"); d = c.part("rock_dark", "koyu kaya", STONE2); crag(d, "rock", 1150, -500, 1200, 1000, [(0,1,0,0),(520,.88,0,20),(760,.6,20,40)], 2, "Yan kaya"); crag(d, "rock", -1150, -550, 800, 700, [(0,1,0,0),(420,.75,0,0)], 1)
    m = c.part("moss", "yosun", MOSS); crag(m, "moss", 0, 0, 2500, 1900, [(1420,.73,-90,90),(1560,.71,-90,90),(1680,.5,-90,90)], 0, "Yosun örtüsü"); return c

def shrub():
    c = Prop("shrub", "Orman altı çalısı", SMALL, "break")
    s = c.part("stems", "dallar", BARK2); [strut(s, "stem", (0, 0, 0), b, 110, note="Dal" if i == 0 else "") for i, b in enumerate(((-600, -100, 700), (600, 100, 700), (50, 300, 900)))]
    d = c.part("leaves_dark", "koyu yapraklar", LEAF2); blob(d, -650, 0, 150, 720, 1000, 7, 0, "Koyu yapraklar"); blob(d, 700, 150, 120, 650, 850, 7, .5); l = c.part("leaves", "yapraklar", LEAF); blob(l, 50, 250, 350, 750, 1150, 7, .5, "Açık yapraklar"); blob(l, 150, -480, 60, 480, 560, 6, 0); return c

def stagesign():
    c = Prop("stagesign", "Etap yön levhası", SMALL, "topple")
    p = c.part("posts", "ahşap direkler", TIMBER, steel=True); [p.box("post", x-80, x+80, 40, 180, 0, 2350, note="Direk" if x < 0 else "") for x in (-850, 850)]; [barx(p, "stay", (900, 0), (120, 1500), 120, x-50, x+50, "Arka payanda" if x < 0 else "") for x in (-850, 850)]
    y = c.part("board", "sarı levha", YELLOW); y.box("board", -1300, 1300, -30, 50, 1050, 2250, note="Yön levhası"); k = c.part("arrows", "siyah oklar", BLACK); chevrons(k, -1120, 1200, 3, 700, 900, 340, -70, -20); o = c.part("stage_plate", "etap plakası", ORANGE); o.box("stage_plate", -550, 550, -30, 50, 600, 980, note="Etap plakası"); w = c.part("stage_mark", "etap numarası", WHITE); number(w, "04", 260, 0, 790, -70, -20, "Etap numarası"); return c

def rallyfence():
    c = Prop("rallyfence", "Seyirci çiti", SMALL, "break")
    p = c.part("posts", "ahşap kazıklar", TIMBER, steel=True); [p.cone("post", 95, 0, 80, 1350, 6, x, 60, "Kazık" if x < -2000 else "") for x in (-2400, -800, 800, 2400)]; p.box("top_rail", -2550, 2550, 20, 110, 1130, 1250, note="Üst lata")
    m = c.part("mesh", "turuncu güvenlik ağı", ORANGE); [m.box("mesh_band", -2450, 2450, -60, -20, z, z+130, note="Güvenlik ağı" if z < 200 else "") for z in (160, 960)]; [m.box("mesh_strip", x-45, x+45, -58, -22, 280, 970) for x in (-2380, -1960, -1540, 1540, 1960, 2380)]
    b = c.part("banner", "beyaz branda", WHITE); b.box("banner", -1250, 1250, -80, -15, 250, 1000, note="Etap brandası"); k = c.part("banner_marks", "branda çizgileri", GIRDER); [slash(k, "banner_slash", x, 250, w, 750, -110, -75, .5, "Eğik blok" if x < -1000 else "") for x, w in ((-1240, 420), (-650, 130), (420, 420))]; return c

ALL = [giant, steelbridge, sawmill, logcrane, firetower, falls, pine, birch, judge, skidder, logstack, boiler, fueltank, logbarrier, fallenlog, stump, rock, shrub, stagesign, rallyfence]
PLACES = {"giant": (0, 36000), "steelbridge": (-29000, 36000), "sawmill": (28000, 36000), "logcrane": (-24000, 22000), "firetower": (-8000, 22000), "falls": (6000, 22000), "pine": (18000, 22000), "birch": (26000, 22000),
          "judge": (-26000, 10000), "skidder": (-16000, 10000), "logstack": (-6000, 10000), "boiler": (3500, 10000), "fueltank": (12000, 10000), "logbarrier": (20000, 10000), "fallenlog": (28000, 10000),
          "stump": (-20000, 1000), "rock": (-12000, 1000), "shrub": (-4000, 1000), "stagesign": (4000, 1000), "rallyfence": (13000, 1000)}
if __name__ == "__main__": main(ALL, "Orman çevresi", PLACES)
