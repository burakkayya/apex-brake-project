"""Magma coupe: Volkan'ın oyuncu aracı, 3D Builds (Partdown) üreteci. mm; ön -Y, üst +Z, sol +X, zemin z=0.
Kullanım: python ArtSource/volkan/cars/magma.py <proje klasörü>   Sonra grid.py ile dışa aktarılır, hero.py paketler.
Her parça tek nesneye ve tek malzemeye aittir: <nesne>_<malzeme>[_ek]. LOD seçimleri ve hedefler en alttaki SPEC'tedir."""
import math, os, sys
KEY, TITLE = "magma", "Magma coupe"
WB, HX, R = 1300, 850, 474            # yarı dingil, yarı iz, görsel teker yarıçapı
r3 = lambda v: f"{round(v, 8):.13g}"   # yuvarlama yüzleri eğer, üçgeni katlar
pl = lambda pts: "[" + ", ".join("[" + ", ".join(r3(c) for c in p) + "]" for p in pts) + "]"
def ng(r, n, ph=.5, c=(0, 0)): return [(c[0]+r*math.cos(2*math.pi*(i+ph)/n), c[1]+r*math.sin(2*math.pi*(i+ph)/n)) for i in range(n)]
def inset(P, d):
    """Çokgeni kenarları paralel kalacak biçimde d kadar daraltır (yüzler düz kalır)."""
    n = len(P); A = sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(n)); s = 1 if A > 0 else -1; out = []
    for i in range(n):
        a, b, c = P[i-1], P[i], P[(i+1) % n]
        def nrm(p, q): l = math.dist(p, q); return (-(q[1]-p[1])/l*s, (q[0]-p[0])/l*s)
        m, k = nrm(a, b), nrm(b, c); f = d/(1+m[0]*k[0]+m[1]*k[1]); out.append((b[0]+(m[0]+k[0])*f, b[1]+(m[1]+k[1])*f))
    return out
def soft(P, k=1):
    """Açık çizginin köşelerini Chaikin ile yuvarlar; uçlar yerinde kalır."""
    for _ in range(k):
        q = [P[0]]
        for a, b in zip(P, P[1:]): q += [(a[0]*.75+b[0]*.25, a[1]*.75+b[1]*.25), (a[0]*.25+b[0]*.75, a[1]*.25+b[1]*.75)]
        P = q[:1]+q[2:-2]+[P[-1]]
    return P
def band(P, t):
    """Açık çizgiyi içeri doğru t kalınlığında kapalı banda çevirir."""
    q = []
    for i, b in enumerate(P):
        a, c = P[max(0, i-1)], P[min(len(P)-1, i+1)]
        def nrm(p, r): l = math.dist(p, r) or 1; return ((r[1]-p[1])/l, -(r[0]-p[0])/l)
        m, k = nrm(a, b) if i else nrm(b, c), nrm(b, c) if i < len(P)-1 else nrm(a, b)
        f = t/(1+m[0]*k[0]+m[1]*k[1]); q.append((b[0]+(m[0]+k[0])*f, b[1]+(m[1]+k[1])*f))
    return P+q[::-1]
def bend(P, d=70, k=2):
    """3B çizginin iç köşelerini k parçalı yaya çevirir."""
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        la, lc = math.dist(a, b), math.dist(b, c); e = min(d, la*.4, lc*.4)
        p = [b[i]+(a[i]-b[i])*e/la for i in range(3)]; q = [b[i]+(c[i]-b[i])*e/lc for i in range(3)]
        out += [tuple((1-t)**2*p[i]+2*t*(1-t)*b[i]+t*t*q[i] for i in range(3)) for t in (j/k for j in range(k+1))]
    return out+[P[-1]]

class Part:
    PL = {"x": lambda v: f"yz({r3(v)})", "y": lambda v: f"xz({r3(-v)})", "z": lambda v: f"xy({r3(v)})"}
    def __init__(s, title, color): s.title, s.color, s.l, s.n, s.k = title, color, [], set(), 0
    def nm(s, n):
        k, i = n, 2
        while k in s.n: k, i = f"{n}_{i}", i+1
        s.n.add(k); return k
    def sk(s, n, plane, P): s.l.append(f"  sketch {n} on {plane} {{ outline = polygon({pl(P)}) }}"); return n
    def _end(s, n, mir): 
        if mir: s.l.append(f"  {n}_m = mirror({n}, across: yz)")
    def note(s, t):
        if t: s.l.append("  // "+t)
    def solid(s, n, ax, P, a, b, ch=0, ends="ab", mir=False, note=""):
        """Eksen boyunca pahlı prizma. ch: pah; ends: hangi uçlar pahlı."""
        s.note(note); ch = ch if isinstance(ch, tuple) else (ch, ch); lay = []
        if ch[0] and "a" in ends: lay += [(a, inset(P, ch[0])), (a+ch[1], P)]
        else: lay += [(a, P)]
        if ch[0] and "b" in ends: lay += [(b-ch[1], P), (b, inset(P, ch[0]))]
        else: lay += [(b, P)]
        s.stack(n, ax, lay, mir)
    def stack(s, n, ax, lay, mir=False, note="", cut=False):
        """Paralel kenarlı kesitlerden kat kat düz yüzlü gövde."""
        s.note(note)
        for (a, A), (b, B) in zip(lay, lay[1:]):
            q = s.nm(n); s.sk(q+"_lo", s.PL[ax](a), A); s.sk(q+"_hi", s.PL[ax](b), B)
            s.l.append(f"  {q} = cut(loft: [{q}_lo, {q}_hi])" if cut else f"  {q} = loft([{q}_lo, {q}_hi])"); s._end(q, mir)
    def skin(s, n, ax, lay, mir=False, note=""):
        """Üç ya da daha çok kesitten yumuşak yüzey."""
        s.note(note); q = s.nm(n); N = [s.sk(f"{q}_s{i}", s.PL[ax](a), A) for i, (a, A) in enumerate(lay)]
        s.l.append(f"  {q} = loft([{', '.join(N)}])"); s._end(q, mir)
    def box(s, n, x0, x1, y0, y1, z0, z1, ch=0, ends="ab", mir=False, note=""): s.solid(n, "z", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, ch, ends, mir, note)
    def frame(s, o, z, x=None):
        if x is None: x = (1, 0, 0) if abs(z[0]) < .9*math.hypot(*z) else (0, 1, 0)
        f = s.nm("seat"); s.l.append(f"  frame {f} = place(origin: {pl([o])[1:-1]}, z: {pl([z])[1:-1]}, x: {pl([x])[1:-1]})"); return f
    def tube(s, n, P, d=42, k=8, mir=False, note="", b=70, seg=1):
        s.note(note); P = bend(P, b, seg) if len(P) > 2 and b else P; q = s.nm(n); z = [P[1][i]-P[0][i] for i in range(3)]
        f = s.frame(P[0], z); s.sk(q+"_o", f, ng(d/2, k)); s.l.append(f"  {q} = sweep({q}_o, along: {pl(P)}" + (", bend: 0)" if len(P) > 2 else ")")); s._end(q, mir)
    def lathe(s, n, prof, o=(0, 0, 0), ax=(1, 0, 0), k=16, mir=False, note="", cut=False):
        """prof: [(yarıçap, eksen boyunca)] artan; çokgen kesitli torna."""
        s.note(note); l = math.hypot(*ax); u = [a/l for a in ax]; F = {}
        for (a, h), (b, g) in zip(prof, prof[1:]):
            if abs(g-h) < 1e-6: continue
            for v in (h, g):
                if v not in F: F[v] = s.frame([o[i]+u[i]*v for i in range(3)], ax)
            q = s.nm(n); s.sk(q+"_lo", F[h], ng(a, k)); s.sk(q+"_hi", F[g], ng(b, k))
            s.l.append(f"  {q} = cut(loft: [{q}_lo, {q}_hi])" if cut else f"  {q} = loft([{q}_lo, {q}_hi])"); s._end(q, mir)
    def raw(s, *t): s.l += ["  "+x for x in t]
    def text(s): return "\n".join(["partdown 2", f'part "{s.title}" {{', '  material "ABS"', f'  color "{s.color}"', "  made by injection_mold", '  or made by print, material "PLA"', ""]+s.l+["", "  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])", "}", ""])

# renk, metal, pürüzsüzlük (Unity), ışıma
MATS = {"paint": ("#D8401A", .10, .72, 0), "frame": ("#33363C", .65, .52, 0), "dark": ("#1C1D21", 0, .30, 0), "metal": ("#8E959E", .90, .62, 0),
        "rim": ("#B98635", .85, .62, 0), "rubber": ("#121214", 0, .10, 0), "cream": ("#E9DCC3", 0, .50, 0), "lamp": ("#FFE9BE", 0, .85, 1),
        "tail": ("#FF2A14", 0, .75, 1), "amber": ("#FF9A1F", 0, .75, 1), "spring": ("#FFC23D", .25, .60, 0), "suit": ("#E4E0D8", 0, .22, 0),
        "helmet": ("#1FA7A0", .05, .82, 0), "glass": ("#0E1116", .40, .94, 0), "seat": ("#8C1F16", 0, .25, 0), "flag": ("#FFC23D", 0, .15, 0)}
P = {}
def part(name, title):
    m = name.split("_")
    mat = next(x for x in m[::-1] if x in MATS); P[name] = Part(f"{TITLE}: {title}", MATS[mat][0]); return P[name]

def body():
    p = part("body_paint_hood", "kaput")
    def hood(y, w, zt, zb, b): return (y, [(-w, zb), (w, zb), (w+14, zt-95), (w-26, zt-34), (w*.62, zt-10), (w*.46, zt+b), (-w*.46, zt+b), (-w*.62, zt-10), (-w+26, zt-34), (-w-14, zt-95)])
    p.skin("hood", "y", [hood(-1985, 330, 800, 650, 0), hood(-1840, 385, 885, 620, 8), hood(-1500, 440, 985, 640, 22), hood(-1080, 480, 1050, 700, 26), hood(-660, 545, 1085, 760, 14)], note="Kısa ve alçalan burun, ortası kabarık kaput")
    p = part("body_paint_fenders", "çamurluklar")
    archf = [(-600, 330), (-520, 445), (-330, 545), (-60, 575), (220, 545), (440, 440), (575, 260), (640, 20)]
    archr = [(-640, 395), (-520, 480), (-300, 560), (-40, 585), (220, 550), (440, 440), (575, 260), (640, 20)]
    for nm, cy, f, arch in (("front", -WB, 1, archf), ("rear", WB, -1, archr)):
        A = [(cy+f*y, R+z) for y, z in soft(arch)]; A = A if f > 0 else A[::-1]
        p.solid(nm+"_fender", "x", band(A, 28), 600, 985, (10, 12), "a", True, note="Tekerin üstünde yüzen geniş çamurluk")
        p.solid(nm+"_lip", "x", band(A, 66), 972, 1012, (13, 16), "b", True, "Çamurluğun aşağı dönen dudağı")
    p = part("body_paint_side", "yan paneller")
    door = [(-680, 470), (640, 450), (700, 600), (690, 900), (560, 985), (300, 940), (-250, 915), (-560, 960), (-690, 930)]
    p.stack("door", "x", [(560, door), (640, door), (672, inset(door, 26)), (690, inset(door, 62))], True, "Beli içe kıvrılan kapı paneli")
    but = [(400, 1572), (520, 1580), (900, 1420), (1500, 1150), (1690, 1085), (1660, 1035), (1400, 1075), (1020, 1190), (640, 1400)]
    p.solid("buttress", "x", but, 432, 484, (12, 12), "ab", True, "Tavandan kuyruğa inen uçan payanda")
    tail = [(1560, 1075), (1720, 1085), (1945, 1170), (1955, 1195), (1700, 1125), (1555, 1112)]
    p.solid("ducktail", "x", tail, -700, 700, (8, 14), "ab", note="Ördek kuyruğu spoyler")
    p.solid("tail_fin", "x", [(1600, 1040), (1950, 1120), (1965, 1225), (1800, 1185), (1600, 1130)], 690, 716, (7, 7), "ab", True)
    p = part("body_paint_roof", "tavan")
    def roof(y, w, z, c): return (y, [(-w, z), (w, z), (w+6, z+16), (w-40, z+30+c*.3), (w*.4, z+34+c), (-w*.4, z+34+c), (-w+40, z+30+c*.3), (-w-6, z+16)])
    p.skin("roof", "y", [roof(-330, 452, 1548, 4), roof(-180, 496, 1556, 12), roof(150, 500, 1566, 18), roof(480, 478, 1560, 10)], note="Hafif bombeli tavan")
    p.skin("scoop", "y", [(y, [(-a, 1580), (a, 1580), (a*.8, 1590+h), (-a*.8, 1590+h)]) for y, a, h in ((-60, 150, 78), (120, 140, 72), (400, 110, 14))], note="Tavan hava girişi")

    p = part("body_dark_tub", "taban ve kokpit")
    p.box("tub", -575, 575, -770, 770, 385, 905, (30, 30), "a", note="Taban teknesi")
    p.stack("cockpit", "z", [(905.5, [(-500, -640), (500, -640), (500, 640), (-500, 640)]), (440, [(-490, -630), (490, -630), (490, 630), (-490, 630)])], cut=True, note="Kokpit boşluğu")
    p.box("front_core", -300, 300, -1760, -760, 480, 800, 20, note="Ön şasi kutusu")
    p.box("rear_core", -330, 330, 760, 1250, 430, 620, 20)
    p.solid("dash", "x", [(-660, 960), (-520, 1035), (-470, 1010), (-455, 930), (-520, 860), (-650, 860)], -500, 500, note="Gösterge tablosu")
    p.solid("visor_hood", "x", [(-560, 1040), (-450, 1065), (-440, 1045), (-500, 1000)], -150, 150)
    for i in range(6):
        t = i/5; y, z = 620+t*800, 1395-t*330
        p.solid("louvre", "x", [(y-85, z+34), (y-78, z+44), (y+70, z-6), (y+66, z-18)], -425, 425, note="Motorun üstündeki ızgara kanatları" if i == 0 else "")
    p.box("firewall", -500, 500, 610, 650, 700, 1330, 14, note="Arka bölme")
    p.box("light_bar", -345, 345, -372, -318, 1590, 1652, 9, note="Tavan ışık çubuğu gövdesi")
    p.box("mirror", 660, 790, -565, -515, 1015, 1100, 14, mir=True, note="Aynalar")
    p.box("rear_panel", -430, 430, 1755, 1790, 820, 1010, 10, note="Arka panel")
    p.solid("grille", "y", [(-285, 668), (285, 668), (300, 775), (-300, 775)], -2000, -1960, 8, "a", note="Burun ızgarası")
    p.solid("hood_vent", "x", [(-1250, 1050), (-900, 1092), (-895, 1115), (-930, 1118), (-1240, 1072)], 60, 200, 6, mir=True, note="Kaput hava çıkışları")
    p.solid("side_vent", "x", [(505, 610), (640, 590), (655, 850), (545, 880)], 676, 697, 5, "b", True, "Yan hava girişi")
    p.solid("scoop_mouth", "y", [(-128, 1606), (128, 1606), (104, 1654), (-104, 1654)], -66, -50)
    for x, z0, z1 in ((300, 300, 520), (1100, 440, 880)): p.solid("mudflap", "y", [(760, z0), (985, z0), (985, z1), (760, z1)], {300: -648, 1100: 1920}[x], {300: -636, 1100: 1932}[x], mir=True, note="Çamur paçaları" if x == 300 else "")
    # 17: iki yandan da doğru okunur
    def digits(px, flip, o, s):
        one = [(0, 0), (52, 0), (52, 190), (8, 190), (-30, 160), (-30, 118), (0, 134)]; sev = [(105, 0), (160, 0), (218, 150), (218, 190), (80, 190), (80, 145), (160, 145)]
        return [[(o[0]+flip*(x-94)*s, o[1]+(y-95)*s) for x, y in g] for g in (one, sev)]
    p = part("body_dark_digits", "yarış numarası")
    for x0, x1, f in ((694, 699, 1), (-699, -694, -1)):
        for g in digits(p, f, (-20, 705), 1.35): p.solid("side_number", "x", g if f > 0 else g[::-1], x0, x1)
    for g in digits(p, -1, (0, 752), .72): p.solid("rear_number", "y", g[::-1], 1994, 2001)
    p = part("body_cream", "numara panelleri")
    plate = [(-265, 540), (225, 540), (255, 570), (235, 860), (205, 880), (-250, 865), (-280, 835), (-290, 570)]
    p.solid("plate", "x", plate, 684, 695, 3, "b", True, "Kapıdaki numara zemini")
    p.box("rear_plate", -175, 175, 1984, 1996, 668, 836, note="Arka tampondaki numara zemini")
    p.solid("tail_edge", "x", [(1936, 1186), (1958, 1190), (1962, 1206), (1940, 1202)], -640, 640, note="Kuyruk dudağında krem şerit")
    p.solid("door_slash", "x", [(300, 560), (390, 560), (500, 850), (410, 850)], 686, 697, mir=True, note="Kapıda eğik blok")

def cage():
    p = part("body_frame_cage", "boru kafes")
    p.tube("rail", [(548, -690, 930), (468, -235, 1532), (456, 430, 1550), (430, 1180, 1150), (400, 1770, 960)], 46, 7, True, "Direk, tavan rayı ve arka destek tek boru", 90)
    p.tube("hoop", [(-560, 436, 850), (-468, 430, 1540), (468, 430, 1540), (560, 436, 850)], 46, 7, note="Ana takla barı", b=90)
    p.tube("header", [(-468, -235, 1530), (468, -235, 1530)], 40, 7)
    p.tube("screen_bar", [(0, -690, 1050), (0, -235, 1530)], 30, 5)
    p.tube("roof_x", [(-440, -200, 1536), (440, 400, 1536)], 30, 5)
    p.tube("roof_y", [(440, -200, 1536), (-440, 400, 1536)], 30, 5)
    p.tube("side_bar", [(552, -640, 985), (590, -100, 1000), (512, 436, 1200)], 36, 5, True, "Kapı üstü koruma barı", 120)
    p.tube("rear_cross", [(-430, 1180, 1140), (430, 1180, 1140)], 36, 5)
    p.tube("rear_leg", [(430, 1180, 1140), (330, 1240, 560)], 36, 5, True)
    p.tube("rear_bumper", [(400, 1765, 965), (400, 1965, 850), (385, 1965, 600), (320, 1500, 480), (320, 1200, 480)], 42, 7, True, "Arka tampon kafesi", 70)
    p.tube("bumper_low", [(-385, 1962, 620), (385, 1962, 620)], 42, 7); p.tube("bumper_high", [(-398, 1962, 835), (398, 1962, 835)], 42, 7)
    p.tube("front_hoop", [(-300, -1700, 520), (-300, -2045, 590), (-270, -2060, 800), (270, -2060, 800), (300, -2045, 590), (300, -1700, 520)], 42, 7, note="Ön tampon", b=80)
    p.tube("front_low", [(-300, -2040, 600), (300, -2040, 600)], 34, 5)
    p.tube("nerf", [(560, -640, 430), (720, -540, 430), (720, 520, 430), (560, 640, 430)], 42, 7, True, "Yan basamak borusu", 80)
    p.tube("mirror_arm", [(545, -600, 1020), (680, -540, 1050)], 18, 5, True)
    p.tube("wing_stay", [(405, 1700, 975), (420, 1800, 1110)], 26, 5, True)
    for y in (-1520, -1090, 1090, 1500): p.tube("fender_stay", [(300 if y > 0 else 420, y, 930 if y < 0 else 1000), (640, y, {-1520: 975, -1090: 1000, 1090: 1000, 1500: 985}[y])], 24, 5, True, "Çamurluk askıları" if y == -1520 else "")
    p.box("shock_tower", 400, 580, -WB+60, -WB+130, 962, 990, 8, mir=True, note="Amortisör üst bağlantıları"); p.box("shock_tower_rear", 400, 580, WB-130, WB-60, 962, 990, 8, mir=True)
    p.tube("column", [(0, -520, 960), (0, -250, 925)], 34, 5)

def mech():
    p = part("body_metal", "motor, egzoz ve koruma sacı")
    p.solid("skid", "x", [(-2010, 600), (-1720, 400), (-760, 372), (-760, 386), (-1715, 416), (-1996, 612)], -320, 320, note="Ön koruma sacı")
    p.box("engine", -190, 190, 760, 1200, 600, 860, 24, note="Motor bloğu")
    p.solid("head", "y", [(60, 840), (250, 900), (215, 1010), (25, 950)], 790, 1170, 14, mir=True, note="V silindir kapakları")
    p.lathe("filter", [(95, 0), (105, 12), (105, 70), (80, 88)], (0, 960, 985), (0, 0, 1), 12, note="Hava filtresi")
    p.box("gearbox", -140, 140, 1200, 1560, 480, 720, 40, note="Şanzıman")
    p.lathe("muffler", [(60, 0), (88, 24), (88, 496), (60, 520)], (-260, 1700, 640), (1, 0, 0), 10, note="Enine yatan susturucu")
    p.box("tail_outlet", 236, 372, 1760, 1990, 548, 612, 8, "b", True, "Yanda dikdörtgen egzoz çıkışı")
    p.tube("header_pipe", [(200, 900, 830), (330, 1050, 700), (250, 1400, 640), (170, 1650, 650)], 46, 7, True, b=110)
    p.box("radiator", -300, 300, 1300, 1360, 760, 1050, 12)
    p = part("body_dark_tips", "egzoz ağızları")
    p.box("tip", 252, 356, 1986, 1995, 564, 596, mir=True)

def lights():
    p = part("body_lamp", "farlar")
    p.solid("headlight", "y", [(150, 690), (278, 690), (288, 762), (140, 762)], -2010, -1990, 6, "a", True, "Burun farları")
    for i in range(6): p.solid("bar_cell", "y", [(-330+i*111.5, 1600), (-330+i*111.5+102, 1600), (-330+i*111.5+102, 1642), (-330+i*111.5, 1642)], -380, -368, 4, "a")
    for i in range(5): p.solid("nose_cell", "y", [(-243+i*99, 838), (-243+i*99+90, 838), (-243+i*99+90, 894), (-243+i*99, 894)], -2112, -2098, 4, "a", note="Burnun üstünde tek parça uzun far" if i == 0 else "")
    p = part("body_dark_lamps", "lamba gövdeleri")
    p.box("housing", -262, 262, -2100, -2020, 824, 908, 12, note="Uzun farın kasası")
    p.box("housing_foot", 160, 190, -2070, -2040, 795, 830, mir=True)
    p = part("body_tail", "stoplar")
    p.solid("tail_strip", "y", [(200, 925), (405, 915), (405, 965), (210, 975)], 1786, 1802, 5, "b", True)
    p = part("body_amber", "sinyaller")
    p.solid("marker", "x", [(-1760, 760), (-1700, 768), (-1700, 800), (-1756, 794)], 1006, 1018, 3, "b", True) if False else p.solid("marker", "y", [(420, 700), (510, 700), (500, 742), (425, 742)], 1800, 1812, 3, "b", True)
    p.solid("nose_marker", "y", [(300, 690), (345, 700), (345, 745), (300, 755)], -1986, -1968, 4, "a", True)
    p.box("beacon", -30, 30, 440, 500, 1590, 1640, 12, "b", note="Tepe ikaz lambası")

def crew():
    p = part("body_seat", "koltuk")
    seat = [(-60, 560), (60, 520), (330, 540), (400, 700), (430, 1180), (360, 1200), (330, 900), (290, 680), (230, 630), (-50, 640)]
    p.solid("shell", "x", seat, -215, 215, 14, note="Yarış koltuğu")
    p.solid("bolster", "x", [(60, 600), (300, 600), (360, 760), (380, 960), (300, 980), (260, 800), (180, 720), (40, 700)], 195, 250, 14, mir=True, note="Yan destekler")
    p.solid("head_wing", "x", [(250, 1090), (420, 1090), (425, 1260), (290, 1270)], 165, 200, 12, mir=True)
    p.box("headrest", -190, 190, 370, 430, 1080, 1290, 16)
    p = part("body_suit", "pilotun gövdesi")
    p.raw("// Pilot: gövde, kollar ve bacaklar", "pilot = sculpt([", "  limb([[0, 240, 660], [0, 262, 860], [0, 250, 1010]], d: [[330, 250, 200], [370, 250, 220], [330, 200, 150]]),",
          "  ball([0, 240, 1060], d: [150, 150, 130]),",
          "  limb([[185, 240, 1010], [275, 90, 850], [165, -170, 925]], d: [135, 108, 84], pair: true, blend: 30),",
          "  limb([[95, 170, 660], [140, -210, 760], [120, -480, 560]], d: [175, 150, 105], pair: true, blend: 40)", "], blend: 45, detail: 13)")
    p = part("body_dark_grips", "eldiven, direksiyon ve kemer")
    ax = (0, .92, .39); o = (0, -222, 930)
    p.lathe("wheel_rim", [(160, 0), (168, 12), (160, 24)], o, ax, 14, note="Direksiyon"); p.lathe("wheel_hole", [(136, -1), (136, 25)], o, ax, 14, cut=True)
    p.lathe("wheel_boss", [(46, -6), (40, 14)], o, ax, 8)
    f = p.frame([o[i]+ax[i]*4 for i in range(3)], ax, (1, 0, 0)); p.sk("spoke_o", f, [(-150, -16), (150, -16), (150, 16), (-150, 16)]); p.raw("spoke = extrude(spoke_o, 10)")
    p.raw("glove = sculpt([ball([158, -196, 940], d: [82, 100, 88], pair: true)], detail: 9)" ) if False else p.lathe("glove", [(26, 0), (43, 18), (45, 60), (30, 84)], (166, -150, 915), (-.12, -1, .22), 8, True, "Eldivenler")
    p = part("body_spring_belts", "emniyet kemerleri")
    p.solid("belt", "x", [(112, 1040), (100, 1010), (108, 860), (118, 730), (130, 730), (122, 860), (116, 1006), (128, 1050), (300, 1105), (296, 1118)][:0] or [(122, 1080), (112, 900), (124, 740), (150, 740), (138, 900), (150, 1070)], 58, 104, mir=True, note="Omuz kemerleri")

def head():
    p = part("head_helmet", "kask")
    p.raw("// Kapalı kask: çene çıkıntısı ve siperlik", "helmet = sculpt([", "  ball([0, 205, 1232], d: [252, 298, 262]),", "  limb([[60, 95, 1168], [-60, 95, 1168]], d: [92, 92], blend: 45),", "  ball([0, 200, 1165], d: [215, 235, 170])", "], blend: 35, detail: 9)")
    p.solid("peak", "x", [(120, 1335), (30, 1332), (-45, 1312), (-42, 1303), (40, 1312), (125, 1312)], -92, 92, 5, note="Güneşlik")
    p = part("head_glass", "vizör")
    p.raw("visor = sculpt([ball([0, 200, 1236], d: [262, 306, 236]), keep(slab(polygon([[-140, 1206], [140, 1206], [140, 1278], [-140, 1278]]), 400, on: xz)), keep(ball([0, -40, 1240], d: [420, 400, 400]))], detail: 7)")
    p = part("head_cream", "kask şeridi")
    p.solid("stripe", "x", [(110, 1352), (180, 1366), (260, 1362), (325, 1325), (352, 1270), (344, 1262), (300, 1300), (200, 1330), (120, 1330)], -24, 24, 5)

def flag():
    p = part("flag_dark", "bayrak direği"); B = (-430, 1190, 1165)
    p.lathe("pole", [(9, 0), (5, 1190)], B, (0, 0, 1), 5); p.lathe("spring_base", [(16, -10), (16, 70)], B, (0, 0, 1), 6)
    p = part("flag_flag", "bayrak"); y0, z0 = B[1], B[2]
    ys = [0, 90, 180, 270, 360]; xs = [0, 16, -4, -20, -2]; h = [(910, 1180), (944, 1165), (978, 1145), (1012, 1118), (1044, 1082)]
    for i in range(4):
        q = [(B[0]+xs[i]-3, y0+ys[i]), (B[0]+xs[i]+3, y0+ys[i]), (B[0]+xs[i+1]+3, y0+ys[i+1]), (B[0]+xs[i+1]-3, y0+ys[i+1])]
        def sec(j, k): a, b = h[j]; x = B[0]+xs[j]; return [(x-3, z0+a), (x+3, z0+a), (x+3, z0+b), (x-3, z0+b)]
        p.stack("cloth", "y", [(y0+ys[i], sec(i, 0)), (y0+ys[i+1], sec(i+1, 0))])

ARM = (330, -WB, 505); TOP = (545, -WB+95, 965); LOW = (650, -WB+40, 520)
def suspension():
    p = part("arm_frame", "salıncak"); x0, y0, z0 = ARM
    p.tube("lower_front", [(x0, y0-190, z0), (735, y0-25, 440)], 40, 7, note="Alt salıncak"); p.tube("lower_rear", [(x0, y0+190, z0), (735, y0+25, 440)], 40, 7)
    p.tube("upper_front", [(x0+30, y0-120, 700), (720, y0-15, 610)], 30, 6, note="Üst salıncak"); p.tube("upper_rear", [(x0+30, y0+120, 700), (720, y0+15, 610)], 30, 6)
    p.tube("brace", [(500, y0-125, 482), (500, y0+125, 482)], 30, 6)
    p = part("arm_metal", "porya ve akslar")
    p.solid("upright", "y", [(700, 405), (752, 395), (770, 470), (752, 650), (700, 640), (715, 520)], y0-38, y0+38, 10, note="Aks taşıyıcı")
    p.tube("axle", [(250, y0, 520), (760, y0, 470)], 44, 8, note="Aks mili"); p.lathe("boot", [(38, 0), (58, 25), (42, 80)], (285, y0, 516.6), (1, 0, -.098), 8)
    p.box("shock_plate", 590, 690, y0-10, y0+70, 455, 500, 10)
    ax = [LOW[i]-TOP[i] for i in range(3)]; L = math.hypot(*ax)
    p = part("shock_spring", "helezon yay"); pf = []; c = 7
    for i in range(c): a, b = 95+i*(L-190)/c, 95+(i+1)*(L-190)/c; pf += [(44, a), (60, a+(b-a)*.5)]
    p.lathe("coil", pf+[(44, L-95)], TOP, ax, 8, note="Helezon yay")
    p = part("shock_metal", "amortisör")
    p.lathe("body_tube", [(30, -14), (36, 50), (64, 74), (64, 94), (30, 95), (30, L-95), (60, L-94), (60, L-78), (22, L-70), (28, L+12)], TOP, ax, 7)
    p.lathe("reservoir", [(27, 30), (27, 250)], (TOP[0]-30, TOP[1]+82, TOP[2]), ax, 7, note="Yağ haznesi")

def spin(p, names, n):
    p.raw(*[f"{a}_row = spin({a}, count: {n}, about: x)" for a in names])
def wheel(l, n, k):
    pre = "" if l == 0 else f"l{l}_"
    p = part(f"{pre}wheel_rubber", "lastik")
    prof = [(290, -138), (372, -153), (424, -141), (445, -108), (445, 108), (424, 141), (372, 153), (290, 138)] if l < 2 else [(290, -140), (452, -140), (452, 140), (290, 140)]
    if l == 1: prof = [(290, -138), (400, -150), (452, -112), (452, 112), (400, 150), (290, 138)]
    if l: prof = [(r*(1.035 if r > 440 else 1), x) for r, x in prof]
    p.lathe("carcass", prof, k=n, note="Karkas ve yanak"); p.lathe("bore", [(262, -200), (262, 200)], k=n, cut=True, note="Jant yuvası")
    if l == 0:
        t = part("wheel_rubber_tread", "lastik dişleri"); ph = 360/k
        rot = lambda pts, a: pts
        cb = [(10, -34), (72, -54), (80, 10), (18, 34)]
        t.stack("block", "z", [(428, cb), (472, inset(cb, 5))], note="Ortadaki ok biçimli dişler")
        cm = [(-x, y+math.radians(ph/2)*R) for x, y in cb[::-1]]
        t.stack("block_b", "z", [(428, cm), (471, inset(cm, 5))])
        lug = [(88, 428), (92, 472), (128, 468), (166, 392), (140, 384)]
        for j, (sx, y) in enumerate(((1, 82), (-1, 5))):
            Q = [(sx*x, z) for x, z in lug]; Q = Q if sx < 0 else Q[::-1]
            t.stack("lug", "y", [(y-37, inset(Q, .5)), (y+33, Q)], note="Omuz dişleri" if j == 0 else "")
        spin(t, ["block", "block_b", "lug", "lug_2"], k)
    p = part(f"{pre}wheel_metal", "kilit halkası ve fren diski")
    if l == 0:
        p.lathe("barrel", [(266, -132), (266, 128), (296, 134), (296, 144), (282, 156)], k=n, note="Jant kovanı ve kilit halkası")
        p.lathe("dish", [(212, 30), (236, 157)], k=n, cut=True, note="Dışa açılan çanak")
        q = part("wheel_dark", "cıvatalar ve bijonlar")
        q.lathe("bolt", [(11, 150), (9, 164)], (0, 0, 259), (1, 0, 0), 4, note="Kilit halkası cıvataları"); spin(q, ["bolt"], 10)
        q.lathe("nut", [(12, 96), (10, 112)], (0, 0, 58), (1, 0, 0), 4); spin(q, ["nut"], 5)
    else:
        p.lathe("barrel", [(266, 90), (296, 140), (282, 154)], k=n); p.lathe("dish", [(215, 100), (238, 155)], k=n, cut=True)
    q = part(f"{pre}wheel_rim", "jant kolları"); m = 6; pts = []
    for i in range(m):
        a = 2*math.pi*i/m
        for da, rr in ((-.26, 226), (-.10, 230), (.10, 230), (.26, 226), (math.pi/m-.16, 118), (math.pi/m+.16, 118)): pts.append((rr*math.cos(a+da), rr*math.sin(a+da)))
    if l == 0:
        q.stack("spokes", "x", [(48, pts), (84, pts), (98, inset(pts, 13))], note="Altı kollu dövme jant")
        q.lathe("hub", [(88, 60), (80, 98), (44, 104), (40, 128), (28, 134)], k=10, note="Göbek")
    else: q.lathe("disc", [(222, 88), (90, 122)] if l == 1 else [(272, 112), (90, 140)], k=n)

def far():
    """Uzak LOD: sadeleştirme ince boruları bozar, bu yüzden silueti az üçgenli parçalarla yeniden kurar."""
    p = part("l2_body_paint", "uzak gövde")
    hood = lambda w, zb, zt: [(-w, zb), (w, zb), (w, zt-60), (w*.6, zt), (-w*.6, zt), (-w, zt-60)]
    p.stack("hood", "y", [(-1985, hood(330, 650, 800)), (-1500, hood(440, 640, 1005)), (-660, hood(545, 640, 1098))])
    for nm, cy, f in (("front", -WB, 1), ("rear", WB, -1)):
        A = [(cy+f*y, R+z) for y, z in ((-600, 380), (-330, 545), (0, 580), (440, 440), (640, 20))]; A = A if f > 0 else A[::-1]
        p.solid(nm+"_fender", "x", band(A, 45), 600, 1010, mir=True)
    p.solid("door", "x", [(-680, 470), (640, 450), (690, 900), (300, 940), (-690, 930)], 560, 680, mir=True)
    p.solid("buttress", "x", [(400, 1572), (520, 1580), (1690, 1100), (1660, 1035)], 432, 484, mir=True)
    p.solid("roof", "x", [(-330, 1548), (480, 1550), (480, 1590), (-330, 1575)], -490, 490); p.solid("ducktail", "x", [(1560, 1075), (1950, 1165), (1950, 1200), (1560, 1112)], -700, 700)
    p = part("l2_body_dark", "uzak taban"); p.box("tub", -560, 560, -770, 770, 385, 860); p.box("rear", -330, 330, 760, 1790, 480, 900); p.box("firewall", -500, 500, 610, 650, 860, 1330)
    p.solid("louvre", "x", [(560, 1450), (1500, 1080), (1500, 1060), (560, 1430)], -430, 430); p.box("nose", -300, 300, -2050, -1980, 590, 760); p.box("light_bar", -345, 345, -372, -318, 1590, 1652)
    p = part("l2_body_frame", "uzak kafes")
    p.tube("pillar", [(548, -690, 930), (468, -235, 1540)], 56, 4, True); p.tube("hoop", [(548, 436, 850), (468, 430, 1550)], 56, 4, True); p.tube("nerf", [(690, -600, 430), (690, 600, 430)], 50, 4, True); p.tube("bumper", [(-400, 1965, 700), (400, 1965, 700)], 56, 4)
    p = part("l2_body_cream", "uzak numara zemini"); p.solid("plate", "x", [(-280, 550), (240, 550), (240, 870), (-280, 870)], 676, 690, mir=True)
    p = part("l2_body_lamp", "uzak farlar"); p.box("nose_bar", -245, 245, -2110, -2030, 832, 900); p.box("bar", -330, 330, -382, -370, 1600, 1642)
    p = part("l2_body_tail", "uzak stoplar"); p.box("strip", 200, 405, 1788, 1802, 915, 975, mir=True)
    p = part("l2_body_suit", "uzak pilot"); p.box("torso", -200, 200, 130, 350, 850, 1090, 40, "b"); p.box("arms", -210, 210, -190, 140, 850, 940)
    p = part("l2_body_seat", "uzak koltuk"); p.box("seat", -210, 210, 350, 430, 850, 1290)
    p = part("l2_arm_frame", "uzak salıncak"); p.tube("lower", [(330, -WB, 505), (735, -WB, 440)], 80, 4); p.tube("upper", [(360, -WB, 700), (720, -WB, 610)], 50, 4)
    ax = [LOW[i]-TOP[i] for i in range(3)]; p = part("l2_shock_spring", "uzak yay"); p.lathe("coil", [(52, 0), (52, math.hypot(*ax))], TOP, ax, 5)

def build():
    far(); body(); cage(); mech(); lights(); crew(); head(); flag(); suspension(); wheel(0, 20, 16); wheel(1, 14, 0); wheel(2, 10, 0); return P
build()

def names(o): return [n for n in P if n.startswith(o+"_") and not n[0] == "l" or n.startswith(o+"_")]
OBJ = {o: names(o) for o in ("body", "driver_head", "flag", "arm", "shock", "wheel", "l1_wheel", "l2_wheel", "l2_body", "l2_arm", "l2_shock")}; OBJ["driver_head"] = names("head")
mat_of = lambda n: next(x for x in n.split("_")[::-1] if x in MATS)
# örnekler: nesne adı → (kaynak nesne, dönüşüm (sx, sy, dx, dy, dz), eksen noktası)
def inst(src, fr, sd):
    y = -WB if fr == "F" else WB; s = 1 if sd == "L" else -1
    if src == "wheel": return dict(src=src, m=(s, s, 1), t=(s*HX, y, R), pivot=(s*HX, y, R))
    m = (s, 1 if fr == "F" else -1, 1); a = ARM if src == "arm" else TOP
    return dict(src=src, m=m, t=(0, 0, 0), pivot=(s*a[0], a[1]*m[1], a[2]), **({"end": (s*LOW[0], LOW[1]*m[1], LOW[2])} if src == "shock" else {}))
INST = {"body": dict(src="body", m=(1, 1, 1), t=(0, 0, 0), pivot=(0, 0, 0)), "driver_head": dict(src="driver_head", m=(1, 1, 1), t=(0, 0, 0), pivot=(0, 235, 1085)), "flag": dict(src="flag", m=(1, 1, 1), t=(0, 0, 0), pivot=(-430, 1190, 1165))}
for s in ("wheel", "arm", "shock"):
    for w in ("FL", "FR", "RL", "RR"): INST[f"{s}_{w}"] = inst(s, *w)
# her LOD: üçgen hedefi (kalıp → adet; kalıp yoksa biçim korunur) ve atılan parçalar
LODS = [dict(limit=16000, tol=.5, target={"body_paint_hood": 300, "body_paint_roof": 210, "body_suit": 440, "head_helmet": 280, "head_glass": 100}, drop=[]),
        dict(limit=5000, use={"wheel": "l1_wheel"}, ratio=.42, target={"body_paint_hood": 90, "body_paint_roof": 60, "body_suit": 130, "head_helmet": 90, "head_glass": 20, "body_dark_digits": 96, "body_cream": 72}, drop=["body_dark_tips", "body_spring_belts", "shock_metal", "head_cream"]),
        dict(limit=1500, use={"wheel": "l2_wheel", "body": "l2_body", "arm": "l2_arm", "shock": "l2_shock"}, ratio=1, target={"head_helmet": 36, "flag_dark": 16}, drop=["l2_wheel_metal", "head_cream", "head_glass"])]

if __name__ == "__main__":
    d = sys.argv[1]
    for n, p in P.items(): open(f"{d}/{n}.part.txt", "w", encoding="utf-8", newline="\n").write(p.text())
    L = ["partdown 2", f'assembly "{TITLE}" {{']; J = []; first = OBJ["body"][0]; done = {}
    use = [n for o in ("body", "driver_head", "flag") for n in OBJ[o]]
    L += [f'  use {n} = part("{n}.part")' for n in use]; J += [f"  joint {n}_joint = fixed({first}.base, {n}.base, same_way: true)" for n in use[1:]]
    for o in ("arm", "shock", "wheel"):
        for w in ("FL", "FR", "RL", "RR"):
            i = INST[f"{o}_{w}"]; m, t = i["m"], i["t"]
            for n in OBJ[o]:
                a = f"{n}_{w.lower()}"; mir = m[0]*m[1] < 0; x = [m[0], m[1]]
                L.append(f'  use {a} = part("{n}.part"' + (", mirror: yz)" if mir else ")"))
                sx = -m[0] if mir else m[0]
                J.append(f"  joint {a}_joint = fixed({first}.base, {a}.base, same_way: true, offset_a: place(origin: {pl([t])[1:-1]}, z: [0, 0, 1], x: [{sx}, 0, 0]))")
    open(f"{d}/main.asm.txt", "w", encoding="utf-8", newline="\n").write("\n".join(L+[""]+J+["}", ""])); print(len(P), "parça")
