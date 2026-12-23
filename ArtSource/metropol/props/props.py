"""Yağmurlu Metropol çevresi: gece, ıslak asfalt, cam kuleler ve havai metro. mm; üst +Z, yola bakan yüz -Y, taban z = 0. Yazı ve gerçek marka yok; ekran ve panolar yalnız geometrik.
Şehir'den farkı: tuğla ve basamaklı kule yok; koyu cam, beyaz çelik dış iskelet, çıplak beton ve buz mavisi ışık var.
Kırılan modellerde her kütle ayrı katıdır (aralarında 5 mm). Patlayanlar sivil donanım: trafo dolabı ve çatı su deposu."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
CONC, CONC2, STEEL, IRON, DARK, INK = "#8E97A5", "#6D7685", "#A9B4C4", "#55606F", "#2A303B", "#1D222C"
RED, NAVY, HAZE, ICE, WHITE = "#E5484D", "#22304A", "#6C86A8", "#8FD3FF", "#EDF1F7"
GLASS, GLASS2, LIT, AMBER, YEL, ORANGE = "#1F3B57", "#29506F", "#FFD98A", "#FFB020", "#FFC928", "#F0762E"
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

# ---------- işaret ve kemer
def glasstower():
    c = Prop("glasstower", "Cam kule", HERO, "topple"); C = 1500
    b = c.part("podium", "beton kaide", CONC); b.pz("podium", cham(6200, 6200, 1900), 0, 1100, note="Beton kaide"); b.pz("canopy", cham(5700, 5700, 1700), 4400, 5000, note="Giriş saçağı")
    g = c.part("lobby", "ışıklı lobi", LIT); g.pz("lobby", cham(4400, 4400, 1300), 1105, 4395, note="Yüksek ışıklı lobi"); q = c.part("lobby_posts", "lobi kolonları", STEEL, steel=True)
    for x in (-4900, 0, 4900):
        for s in (-1, 1): q.box("lobby_post", x-170, x+170, *sorted((s*5150, s*5490)), 1105, 4395, note="Lobi kolonu" if x < -4000 and s < 0 else "")
    S = ((5005, 15800, 5000, GLASS), (16400, 26600, 4500, GLASS2), (27200, 36000, 4000, GLASS)); F = c.part("floors", "kat çizgileri", HAZE); I = c.part("lit", "ışığı yanan katlar", ICE); W = c.part("lit_warm", "sıcak ışıklı ofisler", LIT)
    X = c.part("brace", "beyaz dış iskelet", WHITE, steel=True); V = c.part("mullion", "köşe dikmeleri", STEEL, steel=True); T = c.part("belts", "mekanik kat kuşakları", DARK)
    for i, (z0, z1, w, col) in enumerate(S):
        c.part(f"shaft_{i}", "cam gövde", col).pz("shaft", cham(w, w, C), z0, z1, note="Cam gövde bölümü"); h = (z1-z0)/6
        for j in range(1, 6):
            if j != 3: F.pz("floor_line", cham(w+35, w+35, C), round(z0+j*h), round(z0+j*h)+170, note="Kat çizgisi" if i == 0 and j == 1 else "")
        I.pz("lit_floor", cham(w+50, w+50, C), round(z0+3*h)-60, round(z0+3*h)+520, note="Çepeçevre ışıklı kat" if i == 0 else "")
        f = w-C-130
        for s in (-1, 1):
            lo, hi = sorted((s*(w+60), s*(w+270))); m = (z0+z1)/2
            for a, e in (((-f, z0+120), (f, m)), ((f, z0+120), (-f, m)), ((-f, m), (f, z1-120)), ((f, m), (-f, z1-120))): beam(X, "py", "brace", a, e, 260, lo, hi, "Çapraz dış iskelet" if i == 0 and s < 0 and a[0] < 0 and a[1] < m else "")
            for x in (-w+C, w-C): V.box("mullion", x-170, x+170, *sorted((s*(w-60), s*(w+300))), z0+5, z1-5, note="Köşe dikmesi" if i == 0 and s < 0 and x < 0 else "")
        for j, x in ((1, -1900), (2, 700), (4, -600), (5, 1200)): W.box("lit_office", x-700, x+700, -w-45, w+45, round(z0+j*h)-1250, round(z0+j*h)-150, note="Işığı yanan ofis" if i == 0 and j == 1 else "")
        for j, y in ((2, -1200), (4, 1000)): W.box("lit_side", -w-44, w+44, y-800, y+800, round(z0+j*h)+250, round(z0+j*h)+1250)
        if i < 2: T.pz("belt", cham(w+260, w+260, C+100), z1+5, S[i+1][0]-5, note="Mekanik kat kuşağı" if i == 0 else "")
    r = c.part("roof", "çatı tablası", CONC2); r.pz("roof", cham(4300, 4300, C), 36005, 36700, note="Çatı tablası"); r.box("plant", -3300, -900, 400, 3100, 36705, 38300, note="Soğutma santrali"); r.box("plant", 1500, 3200, 900, 3000, 36705, 37700)
    e = c.part("edge", "kırmızı tepe ışığı", RED); e.pz("edge_light", cham(4380, 4380, C), 36250, 36480, note="Kırmızı tepe ışık çizgisi")
    m = c.part("mast", "vinç kulesi", YEL, steel=True); M = 560; Z0, Z1 = 36705, 42200
    m.box("mast_foot", -1100, 1100, -1400, 300, Z0, Z0+400, note="Vinç kaidesi")
    for x in (-M, M):
        for y in (-M-550, M-550): m.box("mast_leg", x-90, x+90, y-90, y+90, Z0+405, Z1, note="Kule dikmesi" if x < 0 and y < -600 else "")
    for s in (-1, 1): zig(m, "py", "mast_lace", -M+95, M-95, Z0+500, Z1-60, 6, 120, -550+s*M-40, -550+s*M+40, "Kule kafesi" if s < 0 else ""); zig(m, "px", "mast_lace", -550-M+95, -550+M-95, Z0+500, Z1-60, 6, 120, s*M-40, s*M+40)
    k = c.part("slew", "döner tabla", DARK, steel=True); k.cyl("slew", 900, Z1+5, Z1+500, 8, 0, -550, "Döner tabla")
    j = c.part("jib", "vinç kolu", YEL, steel=True); Y = -550; zj = Z1+505; j.box("turret", -650, 650, Y-650, Y+650, zj, zj+900, note="Döner gövde")
    j.pz("apex", ccw([(-260, Y-300), (260, Y-300), (260, Y+300), (-260, Y+300)]), zj+905, zj+4200, note="Tepe direği")
    for y in (Y-380, Y+300): j.box("jib_chord", 655, 13500, y, y+90, zj+150, zj+260, note="Kol alt borusu" if y < Y else "")
    j.box("jib_top", 655, 12600, Y-50, Y+50, zj+1050, zj+1160, note="Kol üst borusu"); zig(j, "py", "jib_lace", 700, 12600, zj+262, zj+1048, 15, 110, Y-35, Y+35, "Kol kafesi", "u"); j.box("jib_end", 13380, 13500, Y-285, Y+295, zj+170, zj+240)
    j.box("counter_jib", -5200, -655, Y-420, Y+420, zj+150, zj+360, note="Karşı kol")
    t = c.part("ties", "gergi halatları", STEEL, steel=True); beam(t, "py", "tie", (265, zj+4050), (9000, zj+1165), 90, Y-30, Y+30, "Gergi"); beam(t, "py", "tie", (265, zj+3700), (4800, zj+1165), 90, Y-30, Y+30); beam(t, "py", "tie", (-265, zj+4050), (-4700, zj+365), 90, Y-30, Y+30)
    w = c.part("ballast", "karşı ağırlık", CONC)
    for x in (-5100, -4300, -3500): w.box("ballast", x, x+740, Y-600, Y+600, zj-1100, zj+145, note="Beton karşı ağırlık" if x == -5100 else "")
    o = c.part("cab", "vinç kabini", WHITE); o.box("cab", 200, 1500, Y-1650, Y-655, zj-500, zj+800, note="Vinç kabini"); v = c.part("cab_glass", "kabin camı", GLASS2); v.box("cab_glass", 700, 1540, Y-1690, Y-700, zj-100, zj+600, note="Kabin camı")
    h = c.part("hook", "kanca takımı", INK); h.box("trolley", 8300, 9300, Y-420, Y+420, zj-60, zj+145, note="Kedi arabası")
    for x in (8550, 9000): h.box("rope", x, x+50, Y-25, Y+25, zj-5600, zj-62, note="Halat" if x < 8600 else "")
    h.box("hook_block", 8400, 9200, Y-200, Y+200, zj-6300, zj-5602, note="Kanca bloğu"); y = c.part("hung_panel", "askıdaki cam panel", ICE); y.box("glass_panel", 7300, 10300, Y-120, Y+120, zj-9200, zj-6900, note="Askıdaki cephe paneli"); beam(h, "py", "sling", (8800, zj-6300), (7500, zj-6905), 60, Y-20, Y+20, "Sapan"); beam(h, "py", "sling", (8800, zj-6300), (10100, zj-6905), 60, Y-20, Y+20)
    c.move("crane", ["jib", "ties", "ballast", "cab", "cab_glass", "hook", "hung_panel"], "spin", (0, Y, zj), (0, 0, 1), 9)
    a = c.part("beacon", "ikaz ışığı", RED); a.cyl("beacon", 330, 38305, 38900, 6, -2100, 1700, "Tepe ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (-2100, 1700, 38600), (0, 0, 1), .25, 1)
    return c

def metroarch():
    c = Prop("metroarch", "Üst geçit metro kemeri", HERO, "break"); X = 9200   # iç açıklık 16 × 6,9 m
    f = c.part("feet", "temeller", CONC2); y_ = c.part("feet_mark", "ikaz bandı", YEL)
    for s in (-1, 1): f.taper("foot", (s*X-1150, s*X+1150, -2300, 2300), 0, (s*X-1000, s*X+1000, -2100, 2100), 900, "Temel" if s < 0 else ""); y_.box("foot_mark", s*X-1120, s*X+1120, -2270, 2270, 350, 600, note="Sarı ikaz bandı" if s < 0 else "")
    for n, s in (("pier_left", -1), ("pier_right", 1)):
        p = c.part(n, "çatallı beton ayak", CONC); p.box("stem", s*X-650, s*X+650, -1200, 1200, 905, 3600, note="Ayak gövdesi")
        for q in (-1, 1): p.px("prong", ccw([(q*60, 3605), (q*1195, 3605), (q*2700, 6900), (q*1500, 6900)]), s*X-600, s*X+600, note="Çatal kol" if q < 0 else "")
    for i, (x0, x1) in enumerate(((-12600, -4205), (-4195, 4195), (4205, 12600))):
        d = c.part(f"deck_{i}", "beton tabliye", (CONC, "#99A2B0", CONC)[i]); d.px("deck", ccw([(-2100, 6950), (2100, 6950), (3000, 7600), (3000, 8100), (-3000, 8100), (-3000, 7600)]), x0, x1, note="Metro tabliyesi"); d.box("parapet", x0, x1, -3000, -2760, 8105, 8900, note="Parapet"); d.box("parapet", x0, x1, 2760, 3000, 8105, 8900)
    l = c.part("edge_light", "buz mavisi kenar ışığı", ICE)
    for q in (-1, 1): l.box("edge_light", -12600, 12600, *sorted((q*3005, q*3060)), 7750, 7950, note="Kenar ışığı" if q < 0 else "")
    r = c.part("rails", "raylar", STEEL, steel=True); t = c.part("sleepers", "traversler", DARK)
    for y in (-720, 660): r.box("rail", -12600, 12600, y, y+90, 8255, 8420, note="Ray" if y < 0 else "")
    for i in range(12): x = -11900+i*2160; t.box("sleeper", x, x+420, -1150, 1150, 8105, 8250, note="Travers" if i == 0 else "")
    # kırmızı çelik kemer
    n = 8; R0, R1 = 9600, 9000; pt = lambda k, a, h: (round(-a*math.cos(math.pi*k/n)), round(8905+h*math.sin(math.pi*k/n)))
    for q, nm in ((-1, "front"), (1, "back")):
        a = c.part(f"arch_{nm}", "kırmızı çelik kemer", RED, steel=True); h = c.part(f"hangers_{nm}", "kemer askıları", STEEL, steel=True); lo, hi = sorted((q*2700, q*3060))
        for k in range(n): a.py("arch", ccw([pt(k, R0, 6200), pt(k+1, R0, 6200), pt(k+1, R1, 5500), pt(k, R1, 5500)]), lo, hi, note="Kemer parçası" if k == 0 else "")
        for k in range(1, n): x, z = pt(k, R1, 5500); h.box("hanger", x-60, x+60, *sorted((q*2820, q*2940)), 8905, z-5, note="Askı" if k == 1 else "")
    b = c.part("arch_ties", "kemer bağları", RED, steel=True)
    for k in (3, 4, 5): x, z = pt(k, (R0+R1)/2, 5850); b.box("arch_tie", x-150, x+150, -2695, 2695, z-150, z+150, note="Kemerler arası bağ" if k == 3 else "")
    u = c.part("catenary", "havai hat", INK, steel=True); u.box("wire", -12600, 12600, -40, 40, 12600, 12680, note="Havai besleme hattı")
    for x in (-11500, 11500): u.box("mast", x-110, x+110, 2300, 2520, 8105, 13300, note="Hat direği" if x < 0 else ""); u.box("mast_arm", x-70, x+70, -300, 2295, 12700, 12860)
    # metro
    m = c.part("train", "metro gövdesi", STEEL); w = c.part("train_glass", "ışıklı metro camları", LIT); e = c.part("train_line", "metro kırmızı bandı", RED); k_ = c.part("train_low", "metro altı", INK); K = [(-1300, 8900), (1300, 8900), (1400, 9300), (1400, 11300), (1050, 11900), (-1050, 11900), (-1400, 11300), (-1400, 9300)]
    for i, (x0, x1) in enumerate(((-6300, -120), (120, 6300))):
        m.px("train", K, x0, x1, note="Metro vagonu" if i == 0 else ""); k_.box("bogie", x0+500, x0+2100, -1000, 1000, 8425, 8895, note="Boji" if i == 0 else ""); k_.box("bogie", x1-2100, x1-500, -1000, 1000, 8425, 8895); k_.box("cooler", x0+1700, x1-1700, -700, 700, 11905, 12150, note="Tavan klima kutusu" if i == 0 else "")
        for j in range(3): xw = x0+500+j*1880; w.box("train_window", xw, xw+1400, -1425, 1425, 10150, 11100, note="Işıklı cam" if i == 0 and j == 0 else "")
        e.box("train_line", x0+40, x1-40, -1420, 1420, 9450, 9750, note="Kırmızı bant" if i == 0 else "")
    k_.box("gangway", -115, 115, -900, 900, 9000, 11200, note="Körük"); g = c.part("train_nose", "sürücü camı", GLASS)
    for s in (-1, 1): g.px("cab_screen", [(-1150, 10100), (1150, 10100), (950, 11500), (-950, 11500)], *sorted((s*6290, s*6340)), note="Sürücü camı" if s < 0 else "")
    c.move("train", ["train", "train_glass", "train_line", "train_low", "train_nose"], "slide", (0, 0, 10400), (1, 0, 0), 4800, .06)
    # yola bakan yön panosu
    s_ = c.part("sign", "yön panosu", NAVY); s_.box("sign", -3900, 3900, -3420, -3190, 7000, 8900, note="Yola bakan pano"); s_.box("sign_leg", -3000, -2800, -3185, -3065, 7300, 8700, note="Pano askısı"); s_.box("sign_leg", 2800, 3000, -3185, -3065, 7300, 8700); o = c.part("sign_mark", "pano okları", WHITE); o2 = c.part("sign_line", "pano çizgisi", RED); o2.box("sign_line", -3900, 3900, -3450, -3425, 7000, 7180, note="Kırmızı alt çizgi")
    for i in range(4): o.py("sign_mark", chev(-3200+i*1700, 7420, 1200, 1050), -3465, -3415, note="Hız okları" if i == 0 else "")
    for i, x in enumerate((-5600, 5600)):
        z = c.parts.get("signal_box") or c.part("signal_box", "flaş kutusu", INK); z.box("signal_box", x-700, x+700, -3330, -3065, 7150, 7800, note="Flaş kutusu" if i == 0 else ""); p = c.part(f"flash_{i}", "amber flaş", AMBER)
        for d in (-350, 350): p.py("flash", ngon(230, 6, x+d, 7475), -3390, -3325, note="Amber flaş" if d < 0 else "")
        c.move(f"flash_{i}", [f"flash_{i}"], "pulse", (x, -3360, 7475), (0, 1, 0), .14, 1.3+i*.2)
    return c

# ---------- büyük
def cornertower():
    c = Prop("cornertower", "Köşe gökdeleni", BIG, "break")
    P_ = lambda w, d, k, e=0: [(-w-e, -d-e), (w-k+e*.41, -d-e), (w+e, -d+k-e*.41), (w+e, d+e), (-w-e, d+e)]   # sağ ön köşesi pahlı plan
    b = c.part("plinth", "beton kaide", CONC2); b.pz("plinth", P_(5600, 4800, 3300), 0, 700, note="Pahlı köşeli kaide")
    s = c.part("shop", "ışıklı zemin kat", LIT); s.pz("shop", P_(5000, 4200, 3000), 705, 4300, note="Işıklı mağaza katı"); q = c.part("shop_posts", "zemin kolonları", CONC)
    for x, y in ((-5200, -4400), (-2600, -4400), (0, -4400), (4850, 400), (4850, 3900), (-5200, 3900)): q.box("shop_post", x, x+550, y, y+550, 705, 4300, note="Zemin kolonu" if x == -5200 and y < 0 else "")
    n = c.part("awning", "kırmızı saçak", RED); n.pz("awning", P_(5900, 5100, 3400), 4305, 4750, note="Kırmızı saçak")
    M = ((4755, 15200, 5400, 4600, 3200, GLASS), (15805, 25200, 4500, 3900, 2700, GLASS2), (25805, 33200, 3600, 3200, 2100, GLASS)); F = c.part("slabs", "beton kat döşemeleri", CONC); L = c.part("lit", "ışıklı bölmeler", LIT); K = c.part("lit_cool", "buz mavisi bölmeler", ICE); V = c.part("piers", "düşey beton ayaklar", CONC2); N = c.part("neon", "köşe neon bıçağı", RED)
    for i, (z0, z1, w, d, k, col) in enumerate(M):
        c.part(f"mass_{i}", "koyu cam kütle", col).pz("block", P_(w, d, k), z0, z1, note="Koyu cam kütle"); m = (4, 4, 3)[i]; h = (z1-z0)/m
        for j in range(1, m): F.pz("slab", P_(w, d, k, 180), round(z0+j*h), round(z0+j*h)+330, note="Dışarı taşan döşeme" if i == 0 and j == 1 else "")
        F.pz("terrace", P_(w, d, k, 380), z1+5, z1+600, note="Teras döşemesi" if i == 0 else "")
        V.box("pier", round(-w*.42), round(-w*.42)+420, -d-290, d+290, z0+5, z1-5, note="Düşey ayak" if i == 0 else "")
        for y0, y1 in ((-d-290, -d+250), (-250, 170), (d-250, d+290)): V.box("side_pier", -w-290, -w+130, y0, y1, z0+5, z1-5, note="Yan cephe ayağı" if i == 0 and y0 < -d else "")
        for j, x in enumerate((-w*.75, -w*.2)): z = round(z0+j*h)+(500 if j == 0 else 750); (L if (i+j) % 2 else K).box("lit_bay", round(x)-650, round(x)+900, -d-60, d+60, z, z+1300, note="Işığı yanan bölme" if i == 0 else "")
        a = c.parts["lit_side"] if "lit_side" in c.parts else c.part("lit_side", "yan cephe ışıkları", LIT); z = round(z0+(m-1)*h)+650; a.box("lit_side", -w-60, w+60, d*.28, d*.72, z, z+1200, note="Yan cephe ışığı" if i == 0 else "")
        cx, cy = w-k/2, -d+k/2; u = .7071; g = lambda r, t: (round(cx+u*r+u*t), round(cy-u*r+u*t)); N.pz("neon_blade", ccw([g(-60, -170), g(620, -170), g(620, 170), g(-60, 170)]), z0+620, z1-150, note="Köşede neon bıçak" if i == 0 else "")
    r = c.part("roof", "çatı donanımı", DARK); r.box("plant", -2900, 300, -700, 2300, 33805, 35600, note="Asansör kulesi"); r.box("cooler", 900, 2600, 400, 2300, 33805, 34900, note="Soğutma santrali"); r.cone("spire", 230, 35605, 80, 41500, 6, -1300, 800, "Anten direği")
    f = c.part("fan", "çatı fanı", STEEL); f.box("fan_blade", 1050, 2450, 1250, 1450, 34950, 35020, note="Çatı fanı kanadı"); f.box("fan_blade_b", 1650, 1850, 650, 2050, 34950, 35020); c.move("fan", ["fan"], "spin", (1750, 1350, 34985), (0, 0, 1), 200)
    a = c.part("beacon", "ikaz ışığı", RED); a.cyl("beacon", 260, 41502, 42050, 6, -1300, 800, "Tepe ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (-1300, 800, 41780), (0, 0, 1), .25, 1)
    return c

def carpark():
    c = Prop("carpark", "Otopark binası", BIG, "break"); X, Y, H = 9000, 5200, 3300
    b = c.part("base_slab", "zemin döşemesi", CONC2); b.box("ground", -X, X, -Y, Y, 0, 250, note="Zemin döşemesi")
    for i in range(1, 5): d = c.part(f"deck_{i}", "beton kat", (CONC, "#979FAD")[i % 2]); d.box("deck", -X, X, -Y, Y, i*H-50, i*H+350, note="Beton kat döşemesi")
    p = c.part("columns", "kolonlar", CONC2)
    for i in range(4):
        for x in (-8300, -2900, 2500, 7900):
            z = i*H; p.box("column", x-240, x+240, -4700, -4220, z+(255 if i == 0 else 355), z+H-55, note="Kolon" if i == 0 and x < -8000 else "")
    w = c.part("back_wall", "arka perde", "#7C8594"); 
    for i in range(4): w.box("back_wall", -8700, 8700, 4700, 5050, i*H+(255 if i == 0 else 355), i*H+H-55, note="Arka perde duvar" if i == 0 else "")
    r = c.part("ramps", "rampalar", "#5D6675")
    for i in range(4): z = i*H+(250 if i == 0 else 350); a, e = ((-6400, 3800), (3800, -6400))[i % 2]; r.py("ramp", ccw([(a, z+5), (a, z+260), (e, z+H-310), (e, z+H-560)]), -1500, 1800, note="Katlar arası rampa" if i == 0 else "")
    g = c.part("rails", "metal parapet", HAZE); k = c.part("rail_marks", "kırmızı parapet blokları", RED)
    for i in range(1, 5): g.box("parapet", -X, 5000, -Y-120, -Y-5, i*H+120, i*H+1300, note="Metal parapet" if i == 1 else ""); g.box("parapet_side", -X-120, -X-5, -Y, Y, i*H+120, i*H+1300); g.box("parapet_side", X+5, X+120, -Y, Y, i*H+120, i*H+1300)
    for i in range(1, 5):
        for j in range(3): k.py("rail_mark", slant(-8200+j*520+(i % 2)*3600, i*H+200, i*H+1220, 300, .5), -Y-150, -Y-115, note="Eğik kırmızı blok" if i == 1 and j == 0 else "")
    l = c.part("lights", "tavan ışıkları", LIT)
    for i in range(4):
        for x in (-5600, 0): l.box("ceiling_light", x-1300, x+1300, -3300, -3000, i*H+H-190, i*H+H-55, note="Tavan ışığı" if i == 0 and x < 0 else "")
    t = c.part("stair", "merdiven kulesi", RED); t.box("stair_low", 5400, 8900, -6700, -5205, 0, 8200, note="Merdiven kulesi"); t.box("stair_top", 5400, 8900, -6700, -5205, 8205, 16200); v = c.part("stair_glass", "ışıklı merdiven camı", ICE); v.box("stair_glass", 6200, 8100, -6760, -5300, 2700, 15400, note="Işıklı merdiven camı"); m = c.part("stair_lines", "cam bölmeleri", INK)
    for z in range(4200, 15400, 2200): m.box("stair_line", 6150, 8150, -6790, -5290, z, z+180, note="Cam bölmesi" if z == 4200 else "")
    o = c.part("entry", "giriş kirişi", YEL); o.box("height_bar", -7900, -3300, -5900, -5700, 2550, 2800, note="Yükseklik kirişi"); 
    for x in (-8150, -3300): o.box("entry_post", x, x+250, -5925, -5675, 0, 2800, note="Giriş direği" if x < -8000 else "")
    q = c.part("open_mark", "yeşil giriş oku", "#2FD08A"); q.box("open_mark", -7300, -3900, -5960, -5905, 2580, 2770, note="Yeşil açık ışığı"); c.move("open_mark", ["open_mark"], "pulse", (-5600, -5930, 2675), (0, 1, 0), .06, .8)
    s = c.part("sign", "çatı levhası", NAVY); s.box("sign", 5600, 8700, -6500, -6200, 16800, 19600, note="Kule levhası"); s.box("sign_leg", 6000, 6200, -6450, -6250, 16205, 16795); s.box("sign_leg", 8100, 8300, -6450, -6250, 16205, 16795); u = c.part("sign_mark", "levha okları", WHITE)
    for z in (17150, 18200): u.py("sign_mark", ccw([(6200, z), (7150, z+700), (8100, z), (8100, z+450), (7150, z+1150), (6200, z+450)]), -6560, -6495, note="Yukarı ok" if z < 18000 else "")
    return c

def plazascreen():
    c = Prop("plazascreen", "Meydan ekranı", BIG, "topple"); A = math.radians(24); ca, sa = math.cos(A), math.sin(A)
    b = c.part("plinth", "beton kaide", CONC); b.pz("plinth", cham(5200, 2600, 900), 0, 450, note="Alt basamak"); b.pz("plinth", cham(4600, 2100, 800), 455, 900, note="Üst basamak"); g = c.part("plinth_light", "kaide ışığı", ICE); g.pz("plinth_light", cham(4660, 2160, 810), 560, 680, note="Kaide ışık çizgisi")
    l = c.part("legs", "eğik çelik ayaklar", STEEL, steel=True)
    for s in (-1, 1): beam(l, "py", "leg", (s*3000, 905), (s*1500, 6300), 620, 300, 900, "V ayak" if s < 0 else ""); beam(l, "px", "leg_prop", (1950, 905), (850, 6250), 380, s*2300-160, s*2300+160)
    k = c.part("frame_back", "ekran sırtı", DARK, steel=True); d = c.part("rim", "çelik çerçeve", HAZE)
    def wing(p, n, u0, u1, r0, r1, z0, z1, s, note=""):   # yana açılı kanat; u: menteşeden dışa, r: öne
        f = lambda u, r: (round(s*(3550+u*ca-r*sa)), round(-(r*ca+u*sa))); p.pz(n, ccw([f(u0, r0), f(u1, r0), f(u1, r1), f(u0, r1)]), z0, z1, note=note)
    k.box("back", -3500, 3500, -250, 295, 6305, 13900, note="Orta ekran sırtı"); d.box("rim", -3600, 3600, -420, 200, 6000, 6300, note="Alt çerçeve"); d.box("rim", -3600, 3600, -420, 200, 13905, 14200)
    s0 = c.part("screen", "orta ekran", "#16263C"); s0.box("screen", -3450, 3450, -330, -255, 6350, 13850, note="Orta ekran")
    w = c.part("screen_side", "yan ekranlar", "#1B3150")
    for s in (-1, 1):
        wing(k, "side_back", 150, 3300, -300, 250, 6800, 13400, s, "Yan ekran sırtı" if s < 0 else ""); wing(w, "side_screen", 200, 3250, 255, 330, 6850, 13350, s, "Yan ekran" if s < 0 else ""); wing(d, "side_rim", 120, 3350, -250, 400, 6550, 6795, s); wing(d, "side_rim", 120, 3350, -250, 400, 13405, 13650, s)
    r = c.part("art_red", "ekranda kırmızı alan", RED); r.py("art_red", ccw([(-3400, 6400), (-400, 6400), (1900, 13800), (-1100, 13800)]), -355, -325, note="Kırmızı çapraz alan"); i_ = c.part("art_ice", "ekranda buz mavisi şerit", ICE); i_.py("art_ice", ccw([(100, 6400), (500, 6400), (2800, 13800), (2400, 13800)]), -355, -325, note="Buz mavisi şerit")
    o = c.part("chevrons", "akan hız okları", WHITE)
    for i in range(3): o.py("chevron", chev(-2750+i*1650, 8700, 2700, 1500), -400, -350, note="Hız okları" if i == 0 else "")
    c.move("chevrons", ["chevrons"], "slide", (0, -375, 10050), (1, 0, 0), 420, .5)
    for s, n in ((-1, "left"), (1, "right")):
        q = c.part(f"bars_{n}", "yan ekran çubukları", (ICE, AMBER)[s > 0])
        for j, h in enumerate((2300, 4100, 3100, 5200)): wing(q, "bar", 450+j*700, 900+j*700, 328, 375, 7150, 7150+h, s, "Işık çubukları" if j == 0 else "")
        c.move(f"bars_{n}", [f"bars_{n}"], "pulse", (s*5150, -700, 7150), (0, 0, 1), .08, .9 if s < 0 else 1.2)
    e = c.part("speakers", "hoparlör kutuları", INK)
    for s in (-1, 1): e.box("speaker", s*2700-450, s*2700+450, -1500, -900, 905, 2700, note="Meydan hoparlörü" if s < 0 else ""); e.box("rain_hood", s*1750-1700, s*1750+1700, -800, 300, 14205, 14400, note="Yağmur saçağı" if s < 0 else "")
    t = c.part("speaker_rings", "hoparlör konileri", IRON)
    for s in (-1, 1): t.py("speaker_cone", ngon(300, 8, s*2700, 1450), -1540, -1495, note="Hoparlör" if s < 0 else ""); t.py("speaker_cone", ngon(200, 8, s*2700, 2250), -1540, -1495)
    p = c.part("lamps", "tepe projektörleri", LIT)
    for x in (-2600, 0, 2600): p.box("top_lamp", x-350, x+350, -1000, -805, 14210, 14450, note="Projektör" if x < 0 else "")
    y = c.part("masts", "köşe direkleri", STEEL, steel=True); m = c.part("mast_lights", "direk ışıkları", RED)
    for s in (-1, 1): y.box("mast", s*3300-80, s*3300+80, -60, 100, 14405, 16800, note="Anten direği" if s < 0 else ""); m.box("mast_light", s*3300-150, s*3300+150, -130, 170, 16805, 17100, note="Kırmızı ışık" if s < 0 else "")
    return c

# ---------- orta
def metroentry():
    c = Prop("metroentry", "Metro girişi", MEDIUM, "break")
    b = c.part("plinth", "sel eşiği", CONC2); b.box("plinth", -2700, 2700, -3000, 3200, 0, 450, note="Selden koruyan yüksek eşik"); b.box("step", -1700, 1700, -3750, -3005, 0, 150, note="Giriş basamakları"); b.box("step", -1700, 1700, -3400, -3005, 155, 300)
    h = c.part("stairwell", "karanlık merdiven boşluğu", INK); h.box("stairwell", -1700, 1700, -1900, 2800, 455, 490, note="Merdiven boşluğu")
    t = c.part("steps", "inen basamaklar", STEEL)
    for i in range(4): t.box("tread", -1650, 1650, -1850+i*420, -1600+i*420, 495, 560-i*14, note="Basamak burnu" if i == 0 else "")
    w = c.part("walls", "beton yan duvarlar", CONC)
    for s in (-1, 1): w.box("side_wall", *sorted((s*1750, s*2150)), -2600, 2800, 455, 1500, note="Yan duvar" if s < 0 else "")
    w.box("back_wall", -1745, 1745, 2500, 2800, 495, 3000, note="Arka duvar")
    g = c.part("glass", "yan camlar", HAZE); p = c.part("posts", "çelik dikmeler", DARK, steel=True)
    for s in (-1, 1):
        for i in range(3): g.box("glass", *sorted((s*1900, s*1960)), -2300+i*1700, -870+i*1700, 1505, 2900, note="Yan cam" if s < 0 and i == 0 else "")
        for i in range(4): y = -2500+i*1700; p.box("post", *sorted((s*1840, s*2040)), y, y+170, 1505, 3000, note="Dikme" if s < 0 and i == 0 else "")
    r = c.part("roof", "eğik cam saçak", RED); r.px("roof", ccw([(-3900, 3750), (-3850, 4000), (3150, 3260), (3150, 3005), (-2450, 3005), (-2700, 3300)]), -2350, 2350, note="Öne doğru yükselen saçak"); k = c.part("roof_glass", "saçak üst camı", GLASS2); k.px("roof_glass", ccw([(-3400, 3955), (-3400, 4040), (2700, 3395), (2700, 3310)]), -1900, 1900, note="Saçak camı")
    l = c.part("light", "saçak altı ışık", LIT); l.box("front_light", -1650, 1650, -2430, -1900, 2850, 3000, note="Saçak altı ışık"); l.box("back_light", -1500, 1500, 2440, 2495, 1500, 2700, note="Işıklı arka pano"); v = c.part("map_mark", "hat şeması", RED); v.box("line_mark", -1200, 900, 2400, 2438, 2000, 2120, note="Hat çizgisi"); v.box("line_mark", 300, 420, 2405, 2436, 1650, 2500)
    n = c.part("rail", "orta korkuluk", STEEL, steel=True); n.box("rail", -45, 45, -2500, 900, 1350, 1440, note="Orta korkuluk")
    for y in (-2450, -900, 750): n.box("rail_post", -40, 40, y, y+80, 495 if y > -1900 else 455, 1348)
    m = c.part("totem", "durak totemi", DARK); m.box("totem", -3650, -2950, -3300, -3000, 0, 4600, note="Durak totemi"); q = c.part("totem_sign", "dönen metro işareti", ICE); q.pz("totem_sign", ngon(560, 4, -3300, -3150, 0), 4900, 6000, note="Metro işareti"); q2 = c.part("totem_band", "işaret bandı", RED); q2.pz("totem_band", ngon(600, 4, -3300, -3150, 0), 5300, 5600, note="Kırmızı bant"); q3 = c.part("totem_pin", "döner mil", IRON); q3.cyl("pin", 110, 4602, 4898, 6, -3300, -3150, "Mil")
    c.move("totem_sign", ["totem_sign", "totem_band"], "spin", (-3300, -3150, 5450), (0, 0, 1), 50); q4 = c.part("totem_bars", "totem blokları", WHITE)
    for z in (1600, 2300, 3000): q4.box("totem_bar", -3520, -3080, -3335, -3295, z, z+380, note="Yazı yerine blok" if z == 1600 else "")
    return c

def watertank():
    c = Prop("watertank", "Çatı su deposu", MEDIUM, "burst")
    b = c.part("penthouse", "asansör kulesi", CONC2); b.box("penthouse", -3000, 3000, -2200, 2200, 0, 2900, note="Çatı katı kütlesi"); r = c.part("parapet", "çatı kenarı", CONC); r.box("parapet", -3200, 3200, -2400, 2400, 2905, 3250, note="Çatı kenarı")
    d = c.part("door", "servis kapısı", RED); d.box("door", -2500, -1500, -2260, -2205, 0, 2200, note="Servis kapısı"); d2 = c.part("louver", "panjur", INK)
    for z in (900, 1350, 1800): d2.box("louver", -700, 2400, -2250, -2205, z, z+280, note="Panjur" if z == 900 else "")
    s = c.part("cradle", "çelik taşıyıcı", DARK, steel=True)
    for y in (-1700, 1500): s.box("cradle_beam", -2900, 2900, y, y+200, 4000, 4250, note="Taşıyıcı kiriş" if y < 0 else "")
    for x in (-2700, 2500):
        for y in (-1700, 1500): s.box("cradle_leg", x, x+200, y, y+200, 3255, 3998, note="Kısa ayak" if x < -2000 and y < 0 else "")
    t = c.part("tank_a", "su deposu modülü", HAZE); t.box("tank", -2800, -30, -1800, 1800, 4255, 7700, note="Vidalı panel depo, sol modül"); t2 = c.part("tank_b", "su deposu modülü", "#7892B4"); t2.box("tank", 30, 2800, -1800, 1800, 4255, 7700, note="Sağ modül"); k = c.part("tank_core", "depodaki su", ICE); k.box("tank_core", -2300, -400, -1300, 1300, 4600, 7300, note="Patlayınca görünen su"); k.box("tank_core", 400, 2300, -1300, 1300, 4600, 7300)
    f = c.part("ribs", "panel kaburgaları", STEEL, steel=True)
    for x in (-2830, -1480, -130, 40, 1400, 2740): f.box("rib", x, x+90, -1880, 1880, 4260, 7695, note="Dikey kaburga" if x < -2800 else "")
    for z in (5350, 6500): f.box("belt", -2880, 2880, -1860, 1860, z, z+90, note="Yatay kuşak" if z < 6000 else "")
    o = c.part("lids", "depo kapakları", DARK); o.taper("lid", (-2900, -20, -1900, 1900), 7705, (-2500, -420, -1500, 1500), 8050, "Kapak"); o.taper("lid", (20, 2900, -1900, 1900), 7705, (420, 2500, -1500, 1500), 8050); o.cyl("vent", 220, 8055, 8600, 6, -1450, 0, "Havalandırma"); o.cyl("vent", 220, 8055, 8600, 6, 1450, 0)
    p = c.part("pipes", "borular", IRON, steel=True); p.box("pipe", 2950, 3150, -900, -700, 3255, 6900, note="Dolum borusu"); p.box("pipe", 2805, 2945, -890, -710, 6700, 6880); p.box("drain", -3150, -2950, 400, 600, 3255, 5000, note="Tahliye borusu"); p.box("drain", -2945, -2805, 410, 590, 4800, 4980)
    l = c.part("ladder", "merdiven", YEL, steel=True)
    for x in (1750, 2250): l.box("ladder_rail", x, x+60, -2060, -1990, 3255, 8300, note="Merdiven" if x < 2000 else "")
    for i in range(5): l.box("rung", 1815, 2245, -2050, -2000, 3750+i*900, 3810+i*900)
    m = c.part("mark", "depo işareti", WHITE); m.py("mark", slant(-2500, 4400, 7550, 420, .4), -1915, -1885, note="Eğik beyaz şerit"); m2 = c.part("mark_red", "kırmızı şerit", RED); m2.py("mark_red", slant(-1850, 4400, 7550, 160, .4), -1915, -1885, note="Kırmızı şerit")
    g = c.part("gauge", "seviye göstergesi", YEL); g.box("gauge", 700, 860, -1935, -1885, 4900, 5400, note="Su seviyesi göstergesi"); g2 = c.part("gauge_slot", "gösterge yuvası", INK); g2.box("gauge_slot", 650, 910, -1884, -1802, 4500, 7450, note="Gösterge yuvası"); c.move("gauge", ["gauge"], "slide", (780, -1910, 5150), (0, 0, 1), 350, .2)
    a = c.part("beacon", "ikaz ışığı", RED); a.cyl("beacon", 130, 8605, 8850, 6, -1450, 0, "İkaz ışığı"); c.move("beacon", ["beacon"], "pulse", (-1450, 0, 8730), (0, 0, 1), .25, 1.1)
    return c

def streetlamp():
    c = Prop("streetlamp", "Sokak lambası", MEDIUM, "topple")
    f = c.part("foot", "beton temel", CONC2); f.taper("foot", (-520, 520, -520, 520), 0, (-420, 420, -420, 420), 420, "Temel"); y = c.part("foot_band", "ikaz bandı", YEL); y.box("foot_band", -505, 505, -505, 505, 120, 230, note="Sarı bant")
    p = c.part("pole_low", "alt direk", DARK, steel=True); p.pz("cabinet", cham(260, 260, 80), 425, 1900, note="Kontrol kutulu direk dibi"); p.cone("pole", 170, 1905, 140, 5000, 8, note="Alt direk"); q = c.part("pole_top", "üst direk", IRON, steel=True); q.cone("pole", 135, 5005, 100, 10200, 8, note="Üst direk"); q.cyl("collar", 190, 10205, 10420, 8, note="Tepe bileziği")
    a = c.part("arms", "kanat kollar", DARK, steel=True); a.px("road_arm", ccw([(-105, 9300), (-105, 9600), (-2100, 10560), (-3400, 10620), (-3400, 10470), (-2100, 10370)]), -75, 75, note="Yola uzanan kol"); a.px("walk_arm", ccw([(105, 6500), (105, 6750), (1100, 7250), (1700, 7280), (1700, 7150), (1100, 7080)]), -60, 60, note="Kaldırım kolu")
    h = c.part("heads", "lamba başlıkları", STEEL); h.taper("road_head", (-300, 300, -3700, -2150), 10300, (-190, 190, -3550, -2300), 10480, "Yol lambası başlığı"); h.taper("walk_head", (-220, 220, 1100, 2000), 6950, (-140, 140, 1200, 1900), 7090, "Kaldırım lambası")
    l = c.part("light_road", "yol ışığı", LIT); l.box("light_road", -240, 240, -3640, -2220, 10230, 10298, note="LED ışık paneli"); c.move("light_road", ["light_road"], "pulse", (0, -2930, 10264), (0, 0, 1), .05, 5, "event"); l2 = c.part("light_walk", "kaldırım ışığı", ICE); l2.box("light_walk", -170, 170, 1150, 1950, 6890, 6948, note="Kaldırım ışığı")
    b = c.part("banner", "yarış flaması", RED); b.box("banner", 260, 1260, -20, 20, 6300, 9200, note="Sokak yarışı flaması"); m = c.part("banner_mark", "flama okları", WHITE)
    for z in (6750, 7600): m.py("banner_mark", ccw([(400, z), (760, z+330), (1120, z), (1120, z+330), (760, z+660), (400, z+330)]), -45, 45, note="Flama oku" if z < 7000 else "")
    g = c.part("banner_arms", "flama çubukları", STEEL, steel=True)
    for z in (6200, 9205): g.box("banner_arm", 90, 1330, -40, 40, z, z+90, note="Flama çubuğu" if z < 7000 else "")
    c.move("banner", ["banner", "banner_mark"], "swing", (200, 0, 7700), (0, 0, 1), 9, .7)
    d = c.part("door", "kontrol kapağı", STEEL); d.box("door", -170, 170, -300, -255, 750, 1700, note="Kontrol kapağı"); e = c.part("bolt_mark", "uyarı üçgeni", YEL); e.py("bolt_mark", [(-110, 1250), (110, 1250), (0, 1450)], -325, -295, note="Uyarı üçgeni")
    k = c.part("camera", "hız kamerası", WHITE); k.box("camera", -420, -190, -520, -60, 5400, 5640, note="Yarış kamerası"); k2 = c.part("camera_arm", "kamera kolu", IRON, steel=True); k2.box("camera_arm", -400, -100, 20, 90, 5480, 5560, note="Kamera kolu"); k2.box("camera_link", -340, -260, -55, 15, 5480, 5560); k3 = c.part("camera_lens", "kamera camı", INK); k3.py("camera_lens", ngon(80, 6, -305, 5520), -560, -515, note="Kamera camı")
    s = c.part("strip", "direk ışık çizgisi", ICE); s.box("strip", -35, 35, -205, -165, 2000, 4700, note="Direkte dikey ışık çizgisi"); return c

def transformer():
    c = Prop("transformer", "Trafo dolabı", MEDIUM, "burst")
    b = c.part("pad", "beton kaide", CONC2); b.box("pad", -2100, 2100, -1150, 1150, 0, 300, note="Beton kaide"); y = c.part("pad_mark", "ikaz bandı", YEL); y.box("pad_mark", -2120, 2120, -1170, 1170, 90, 200, note="Sarı ikaz bandı")
    m = c.part("core", "sıcak iç", AMBER); m.box("core", -1200, 1200, -420, 420, 500, 1950, note="Patlayınca görünen sıcak iç")
    t = c.part("body_left", "sol dolap", "#4C6C5E"); t.box("cabinet", -1800, -205, -800, 800, 305, 2300, note="Sol dolap"); t2 = c.part("body_right", "sağ dolap", "#577A6B"); t2.box("cabinet", -195, 1800, -800, 800, 305, 2300, note="Sağ dolap")
    r = c.part("roof", "eğik saçak", DARK); r.px("roof", ccw([(-1000, 2305), (1000, 2305), (1000, 2420), (-1000, 2600)]), -1950, 1950, note="Yağmur eğimli çatı")
    d = c.part("doors", "kapak panelleri", "#6B8F7F")
    for x0, x1 in ((-1700, -1010), (-990, -300)): d.box("door", x0, x1, -850, -805, 450, 2150, note="Dolap kapağı" if x0 < -1500 else "")
    h = c.part("handles", "kapak kolları", STEEL); h.box("handle", -1090, -1040, -900, -852, 1150, 1500, note="Kapak kolu"); h.box("handle", -960, -910, -900, -852, 1150, 1500)
    f = c.part("fins", "soğutma kanatları", IRON, steel=True)
    for i in range(8): x = 0+i*220; f.box("fin", x, x+70, -1050, -805, 450, 1750, note="Soğutma kanadı" if i == 0 else "")
    for i in range(6): y0 = -650+i*230; f.box("side_fin", 1805, 2040, y0, y0+70, 450, 2000, note="Yan soğutma kanadı" if i == 0 else "")
    for z in (520, 1600): f.box("fin_tie", -60, 1700, -1085, -1052, z, z+70)
    w = c.part("warning", "uyarı üçgeni", YEL); w.py("warning", [(-1560, 1500), (-1140, 1500), (-1350, 1880)], -880, -848, note="Uyarı üçgeni"); k = c.part("bolt", "şimşek işareti", INK); k.py("bolt", ccw([(-1390, 1690), (-1325, 1790), (-1345, 1700), (-1305, 1700), (-1370, 1545), (-1350, 1655)]), -900, -876, note="Şimşek işareti")
    i_ = c.part("insulators", "izolatörler", "#B9C6D6")
    for x in (400, 900, 1400): i_.cyl("insulator_low", 130, 2560, 2760, 6, x, 0, "İzolatör" if x == 400 else ""); i_.cyl("insulator_mid", 90, 2765, 2900, 6, x, 0); i_.cyl("insulator_top", 130, 2905, 3050, 6, x, 0)
    e = c.part("cable", "besleme borusu", IRON, steel=True); e.box("cable_tray", 300, 1500, -90, 90, 3055, 3200, note="Bara köprüsü"); e.box("conduit", 1505, 1690, -90, 90, 2560, 3200, note="Kablo borusu"); e.cyl("conduit", 110, 305, 1500, 6, -1950, 300, "Yer kablosu"); e.box("conduit_turn", -1945, -1805, 230, 370, 1505, 1640)
    s = c.part("spark", "arıza ışığı", ICE); s.box("spark", 750, 1050, -75, 75, 3205, 3330, note="Elektrik kesintisinde çakan ışık"); c.move("spark", ["spark"], "pulse", (900, 0, 3205), (0, 0, 1), .6, 6, "event"); a = c.part("lamp", "durum ışığı", RED); a.box("lamp", -1500, -1200, -860, -805, 2180, 2270, note="Kırmızı durum ışığı"); c.move("lamp", ["lamp"], "pulse", (-1350, -830, 2225), (0, 1, 0), .15, 1.2)
    g = c.part("guards", "koruma babaları", RED)
    for x in (-1900, 0, 1900): g.cyl("guard", 110, 0, 1100, 6, x, -1650, "Koruma babası" if x < 0 else "")
    n = c.part("guard_bands", "baba bantları", WHITE)
    for x in (-1900, 0, 1900): n.cyl("guard_band", 122, 650, 850, 6, x, -1650, "Beyaz bant" if x < 0 else "")
    return c

def lightad():
    c = Prop("lightad", "Işıklı reklam", MEDIUM, "break")
    f = c.part("foot", "beton kaide", CONC); f.pz("foot", cham(1250, 1250, 400), 0, 500, note="Kaide"); g = c.part("foot_light", "kaide ışığı", ICE); g.pz("foot_light", cham(1275, 1275, 405), 250, 340, note="Kaide ışık çizgisi")
    p = c.part("mast", "çelik direk", STEEL, steel=True); p.cyl("mast", 260, 505, 2700, 8, note="Direk"); k = c.part("collar", "döner yatak", DARK, steel=True); k.cyl("collar", 480, 2705, 3000, 8, note="Döner yatak")
    tri = lambda R, o=0: [(round(R*math.cos(math.radians(a+o))), round(R*math.sin(math.radians(a+o)))) for a in (30, 150, 270)]
    d = c.part("caps", "çelik tablalar", DARK, steel=True); d.pz("cap", tri(2250), 3005, 3250, note="Alt tabla"); d.pz("cap", tri(2250), 8405, 8650, note="Üst tabla"); b = c.part("prism", "kutu gövde", NAVY); b.pz("prism", tri(1950), 3255, 8400, note="Üç yüzlü kutu")
    def face(q, n, i, u0, u1, z0, z1, t=45, d0=975, lean=0, note=""):
        a = math.radians(90+i*120); C_, S_ = math.cos(a), math.sin(a); q.pz(n, ccw([(round(C_*r-S_*u), round(S_*r+C_*u)) for r, u in ((d0, u0), (d0+t, u0), (d0+t, u1), (d0, u1))]), z0, z1, note=note)
    for i, (n, c1, c2) in enumerate((("red", RED, WHITE), ("ice", ICE, NAVY), ("amber", AMBER, INK))):
        q = c.part(f"face_{n}", "ışıklı yüz", c1); face(q, "face", i, -1480, 1480, 3420, 8230, note="Işıklı yüz"); m = c.part(f"mark_{n}", "yüz blokları", c2)
        for j in range(5): face(m, "bar", i, *((-1150+j*230, 150+j*230) if i != 1 else (-1150, -300+j*340)), 3850+j*820, 4330+j*820, 40, 1015, note="Basamaklı blok" if j == 0 else "")
    e = c.part("edges", "kenar neonları", WHITE)
    for a in (30, 150, 270): e.cyl("edge", 90, 3255, 8400, 6, round(2010*math.cos(math.radians(a))), round(2010*math.sin(math.radians(a))), "Kenar neonu" if a == 30 else "")
    h = c.part("hood", "yağmur başlığı", RED); h.loft("hood", "xy(8655)", tri(2000), "xy(9150)", tri(1000), note="Yağmur başlığı")
    c.move("ad_head", ["caps", "prism", "edges", "hood"]+[f"{x}_{n}" for n in ("red", "ice", "amber") for x in ("face", "mark")], "spin", (0, 0, 5800), (0, 0, 1), 32)
    x = c.part("box", "besleme kutusu", IRON); x.box("feed_box", 300, 800, -650, -250, 505, 1500, note="Besleme kutusu"); w = c.part("box_mark", "uyarı üçgeni", YEL); w.py("box_mark", [(420, 950), (680, 950), (550, 1190)], -680, -648, note="Uyarı üçgeni")
    r = c.part("rail", "koruma demiri", STEEL, steel=True)
    for s in (-1, 1): r.box("guard_post", s*950-50, s*950+50, -1110, -1010, 505, 1250, note="Koruma demiri" if s < 0 else "")
    r.box("guard_bar", -1000, 1000, -1110, -1010, 1255, 1350, note="Koruma demiri üstü"); return c

# ---------- küçük
def busstop():
    c = Prop("busstop", "Otobüs durağı", SMALL, "break")
    b = c.part("kerb", "yüksek platform", CONC); b.box("kerb", -2600, 2600, -900, 1000, 0, 220, note="Selden yüksek platform"); y = c.part("kerb_line", "platform kenarı", YEL); y.box("kerb_line", -2600, 2600, -935, -902, 120, 220, note="Sarı kenar")
    p = c.part("posts", "çelik dikmeler", DARK, steel=True)
    for x in (-2300, 0, 2300): p.box("post", x-70, x+70, 700, 840, 225, 2600, note="Dikme" if x < 0 else "")
    g = c.part("glass", "arka camlar", HAZE); g.box("glass", -2220, -80, 740, 790, 450, 2450, note="Arka cam"); g.box("glass", 80, 2220, 740, 790, 450, 2450); g.box("side_glass", -2330, -2280, -350, 690, 450, 2450, note="Yan cam")
    r = c.part("roof", "kanat saçak", RED); r.px("roof", ccw([(-1000, 2900), (-1000, 3010), (900, 2760), (900, 2605), (600, 2605)]), -2700, 2700, note="Öne kalkan saçak"); l = c.part("light", "saçak ışığı", ICE); l.box("light", -2300, 2300, 560, 640, 2520, 2600, note="Saçak ışığı")
    s = c.part("seat", "metal bank", STEEL, steel=True); s.box("seat", -1900, 600, 250, 650, 640, 720, note="Bank")
    for x in (-1600, 250): s.box("seat_leg", x, x+80, 380, 500, 225, 638)
    a = c.part("ad", "ışıklı pano", INK); a.box("ad", 1350, 2250, -500, -300, 225, 2350, note="Işıklı pano kutusu"); w = c.part("ad_face", "pano yüzü", LIT); w.box("ad_face", 1420, 2180, -540, -260, 500, 2250, note="Işıklı yüz"); m = c.part("ad_mark", "pano okları", RED)
    for z in (800, 1450): m.py("ad_mark", ccw([(1530, z), (1800, z+250), (2070, z), (2070, z+260), (1800, z+510), (1530, z+260)]), -565, -535, note="Pano oku" if z == 800 else "")
    c.move("light", ["light"], "pulse", (0, 600, 2560), (0, 0, 1), .08, 3, "event"); return c

def racebarrier():
    c = Prop("racebarrier", "Yarış bariyeri", SMALL, "break")
    for i, x in enumerate((-1510, 0, 1510)):
        p = c.part(f"block_{i}", "su dolgulu bariyer", (RED, WHITE, RED)[i]); p.px("block", [(-420, 0), (420, 0), (420, 220), (190, 480), (150, 1000), (-150, 1000), (-190, 480), (-420, 220)], x-745, x+745, note="Su dolgulu bariyer bölümü")
    k = c.part("caps", "dolum kapakları", INK)
    for x in (-1510, 0, 1510): k.cyl("filler_cap", 90, 1002, 1060, 6, x, 0, "Dolum kapağı" if x < 0 else "")
    m = c.part("marks", "hız okları", NAVY)
    for x in (-430, 80): m.py("chevron", chev(x, 560, 360, 330), -192, -150, note="Hız oku" if x < 0 else "")
    w = c.part("marks_white", "beyaz oklar", WHITE)
    for x in (-1940, -1430, 1080, 1590): w.py("chevron", chev(x, 560, 360, 330), -192, -150, note="Hız oku" if x == -1940 else "")
    f = c.part("fence", "üst tel çerçeve", STEEL, steel=True)
    for x in (-2100, -700, 700, 2100): f.box("fence_post", x-35, x+35, -35, 35, 1002, 2050, note="Çit dikmesi" if x < -2000 else "")
    for z in (1300, 1650, 1990): f.box("fence_bar", -2150, 2150, -85, -40, z, z+55, note="Çit çubuğu" if z == 1300 else "")
    for i, x in enumerate((-1400, 1400)): l = c.part(f"flash_{i}", "amber flaş", AMBER); l.box("flash", x-130, x+130, -120, 0, 2050, 2270, note="Uyarı flaşı"); c.move(f"flash_{i}", [f"flash_{i}"], "pulse", (x, -60, 2160), (0, 0, 1), .25, 1.4+.3*i)
    return c

def hydrant():
    c = Prop("hydrant", "Yangın musluğu", SMALL, "topple")
    b = c.part("pad", "beton pabuç", CONC2); b.pz("pad", cham(480, 420, 120), 0, 90, note="Beton pabuç")
    p = c.part("column", "koyu sarı kolon", YEL); p.cyl("flange", 240, 95, 170, 8, note="Flanş"); p.cone("column", 165, 175, 150, 780, 8, note="Kolon"); p.box("cross", -330, 330, -120, 120, 785, 1010, note="İki başlı gövde")
    r = c.part("bands", "yansıtıcı bant", WHITE); r.cyl("band", 172, 420, 520, 8, note="Yansıtıcı bant")
    k = c.part("outlets", "hortum ağızları", RED)
    for s in (-1, 1): k.px("outlet", ngon(120, 8, 0, 897), *sorted((s*332, s*430)), note="Yan hortum ağzı" if s < 0 else "")
    k.py("pump_outlet", ngon(95, 8, 0, 897), -215, -122, note="Ön hortum ağzı")
    v = c.part("valve", "vana çarkı", STEEL); v.cyl("stem", 45, 1012, 1130, 6, note="Vana mili"); v.box("wheel_bar", -210, 210, -28, 28, 1132, 1180, note="Vana kolu"); v.box("wheel_bar", -28, 28, -210, 210, 1132, 1180); c.move("valve", ["valve"], "spin", (0, 0, 1155), (0, 0, 1), 720, 1, "hit")
    n = c.part("chains", "kapak zincirleri", INK); n.box("chain", 345, 365, -20, 20, 640, 775, note="Kapak zinciri"); n.box("chain", -365, -345, -20, 20, 640, 775)
    g = c.part("posts", "koruma boruları", STEEL, steel=True)
    for x in (-620, 540): g.box("guard_post", x, x+80, -60, 20, 0, 850, note="Koruma borusu" if x < 0 else "")
    g.box("guard_bar", -620, 620, -60, 20, 1250, 1330, note="Üst boru"); g.box("guard_rise", -620, -540, -60, 20, 852, 1248); g.box("guard_rise", 540, 620, -60, 20, 852, 1248)
    s = c.part("sign", "yer levhası", RED); s.box("sign", -260, 260, -60, -20, 1335, 1700, note="Yer levhası"); w = c.part("sign_mark", "levha bloğu", WHITE); w.box("sign_mark", -190, 190, -80, -58, 1400, 1480, note="Yazı yerine blok"); w.box("sign_mark", -190, 60, -80, -58, 1540, 1620); return c

def steamstack():
    c = Prop("steamstack", "Izgara bacası", SMALL, "topple")
    g = c.part("grate_rim", "ızgara çerçevesi", IRON, steel=True); g.box("grate_rim", -1100, 1100, -800, -680, 0, 90, note="Izgara çerçevesi"); g.box("grate_rim", -1100, 1100, 680, 800, 0, 90); g.box("grate_side", -1100, -980, -675, 675, 0, 90); g.box("grate_side", 980, 1100, -675, 675, 0, 90)
    b = c.part("grate", "sokak ızgarası", INK, steel=True)
    for i in range(5): x = -900+i*400; b.box("grate_bar", x-60, x+60, -675, 675, 10, 75, note="Izgara çubuğu" if i == 0 else "")
    f = c.part("collar", "baca eteği", YEL); f.cone("collar", 560, 95, 380, 420, 8, note="Baca eteği")
    for i in range(5): p = c.part(f"ring_{i}", "baca halkası", (ORANGE, WHITE)[i % 2]); p.cyl("ring", 330, 425+i*560, 980+i*560, 8, note="Turuncu beyaz baca bölümü")
    t = c.part("rim", "baca ağzı", IRON); t.cyl("rim", 385, 3227, 3330, 8, note="Baca ağzı")
    for i, (z, r, x) in enumerate(((3560, 330, 40), (4030, 480, 190), (4660, 620, 420))):
        s = c.part(f"steam_{i}", "buhar", ("#D6DEE8", "#C5D0DD", "#B4C1D0")[i]); s.cone("puff_low", r*.55, z-r*.62, r, z, 6, x, 0, "Buhar kümesi"); s.cone("puff_top", r, z, r*.5, z+r*.6, 6, x, 0); c.move(f"steam_{i}", [f"steam_{i}"], "pulse", (x, 0, z), (0, 0, 1), .16, .5+i*.12)
    return c

def planter():
    c = Prop("planter", "Ağaç saksısı", SMALL, "break")
    b = c.part("box_front", "beton saksı", CONC)
    b.taper("wall_front", (-1000, 1000, -1000, -820), 0, (-1000, 1000, -1000, -820), 900, "Ön duvar"); b.box("wall_back", -1000, 1000, 820, 1000, 0, 900, note="Arka duvar"); d = c.part("box_side", "beton saksı yanı", CONC2); d.box("wall_side", -1000, -820, -815, 815, 0, 900, note="Yan duvar"); d.box("wall_side", 820, 1000, -815, 815, 0, 900)
    s = c.part("soil", "toprak", "#3B3532"); s.box("soil", -815, 815, -815, 815, 0, 780, note="Toprak"); l = c.part("line", "ışık çizgisi", ICE); l.box("line", -1020, 1020, -1025, -1002, 640, 720, note="Buz mavisi çizgi")
    t = c.part("trunk", "gövde", "#4A3F3A"); t.cone("trunk", 120, 785, 85, 2500, 6, note="Ağaç gövdesi"); g = c.part("guard", "gövde kafesi", IRON, steel=True)
    for x, y in ((-330, -330), (270, -330), (-330, 270), (270, 270)): g.box("guard_bar", x, x+60, y, y+60, 785, 2050, note="Kafes çubuğu" if x < 0 and y < 0 else "")
    for z in (1300, 2055): g.box("guard_ring", -340, 340, -340, -300, z, z+60, note="Kafes kuşağı" if z == 1300 else ""); g.box("guard_ring", -340, 340, 300, 340, z, z+60)
    f = c.part("leaf_low", "koyu yaprak", "#23594A"); f.cone("leaf_low", 720, 2505, 1080, 3150, 7, note="Budanmış ağaç tacı"); f.cone("leaf_mid", 1080, 3155, 900, 4000, 7); f2 = c.part("leaf_top", "ıslak yaprak", "#2F7560"); f2.cone("leaf_top", 900, 4005, 420, 4850, 7, note="Taç tepesi")
    c.move("crown", ["leaf_low", "leaf_top"], "swing", (0, 0, 2505), (0, 1, 0), 3, .4); m = c.part("mark", "kırmızı bloklar", RED)
    for x in (-700, -450, -200): m.py("mark", slant(x, 200, 520, 130, .5), -1025, -995, note="Eğik blok" if x == -700 else "")
    return c

def bikerack():
    c = Prop("bikerack", "Bisiklet standı", SMALL, "topple")
    b = c.part("rail_low", "taban rayı", DARK, steel=True)
    for y in (-420, 360): b.box("rail_low", -1700, 1700, y, y+60, 0, 60, note="Taban rayı" if y < 0 else "")
    h = c.part("hoops", "kırmızı kemerler", RED, steel=True)
    for x in (-1500, -30, 1440): h.box("hoop_post", x, x+60, -410, -350, 65, 850, note="Kemer dikmesi" if x == -1500 else ""); h.box("hoop_post", x, x+60, 350, 410, 65, 850); h.box("hoop_top", x, x+60, -410, 410, 855, 915, note="Kemer üstü" if x == -1500 else "")
    # tek bisiklet
    w = c.part("bike_tyres", "bisiklet lastikleri", INK)
    for y in (-520, 520):
        w.px("bike_tyre", ngon(335, 8, y, 395), 300, 350, note="Bisiklet lastiği" if y < 0 else "")
    d = c.part("bike_discs", "disk jantlar", STEEL)
    for y in (-520, 520): d.px("bike_disc", ngon(245, 6, y, 395), 290, 360, note="Disk jant" if y < 0 else "")
    f = c.part("bike", "bisiklet kadrosu", ICE, steel=True)
    for t, (a, e) in enumerate((((-520, 395), (-380, 900)), ((-400, 850), (60, 380)), ((60, 380), (250, 880)), ((-400, 830), (230, 830)), ((60, 380), (520, 395)), ((520, 395), (225, 810)))): k = (0, 1, 0, 2, 2, 1)[t]*15; beam(f, "px", "bike_tube", a, e, 52, 370+k, 384+k, "Kadro borusu" if a == (-520, 395) else "")
    s = c.part("saddle", "sele ve gidon", INK); s.box("saddle", 345, 445, 170, 400, 885, 940, note="Sele"); s.box("handlebar", 170, 620, -420, -370, 905, 950, note="Gidon")
    p = c.part("sign", "park levhası", NAVY); p.box("sign_post", 1760, 1830, -35, 35, 0, 1500, note="Levha direği"); p.box("sign", 1500, 2090, -30, 30, 1505, 2100, note="Park levhası"); m = c.part("sign_mark", "levha işareti", WHITE)
    m.py("arrow_mark", ccw([(1580, 1600), (1795, 1790), (2010, 1600), (2010, 1790), (1795, 1980), (1580, 1790)]), -55, -28, note="Yukarı ok"); return c

ALL = [glasstower, metroarch, cornertower, carpark, plazascreen, metroentry, watertank, streetlamp, transformer, lightad, busstop, racebarrier, hydrant, steamstack, planter, bikerack]
PLACES = {"glasstower": (0, 0), "metroarch": (-23000, 0), "cornertower": (22000, 0), "carpark": (40000, 0), "plazascreen": (-45000, 0),
          "metroentry": (-45000, -16000), "watertank": (-35000, -16000), "streetlamp": (-26500, -16000), "transformer": (-19000, -16000), "lightad": (-11000, -16000),
          "busstop": (-3000, -16000), "racebarrier": (4500, -16000), "hydrant": (9500, -16000), "steamstack": (13500, -16000), "planter": (18000, -16000), "bikerack": (23500, -16000)}
if __name__ == "__main__": main(ALL, "Yağmurlu Metropol çevresi", PLACES)
