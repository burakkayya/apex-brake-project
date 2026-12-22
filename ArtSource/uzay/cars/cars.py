"""Uzay araçları. mm; ön -Y, üst +Z. Oyuncak gibi, dost canlısı keşif araçları; hepsi özgün tasarım, gerçek marka ya da başka oyun aracı örnek alınmadı.
Kamera arkadan baktığı için kimlik arkadadır: kristal kasası ve çanak, kelebek güneş panelleri, yuvarlak hava kilidi, vinçli yük, halkalı gezegen."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
WHITE, ORANGE, GREY, NAVY, CYAN = "#F2F4F8", "#FF6A2B", "#8B8FA3", "#2A3158", "#4FE3FF"
GLASS, SUN, PINK, VIOLET, LIME, RED, BLUE, TEAL, STEEL = "#1C2A5E", "#FFC22E", "#FF3FA4", "#7C4DFF", "#8CFF5A", "#FF3B4A", "#2F7BFF", "#16C7B0", "#C3C8DA"

def yl(p, n, a, ya, b, yb, mir=False, note=""): p.loft(n, f"xz({-ya:g})", a, f"xz({-yb:g})", b, mir, note)   # ya > yb
def cyl_y(p, n, r0, y0, r1, y1, x, z, k=8, mir=False, note="", ph=.5):
    """Y boyunca kesik koni; y0 < y1."""
    yl(p, n, ngon(r1, k, x, z, ph), y1, ngon(r0, k, x, z, ph), y0, mir, note)
def cone(p, n, r0, z0, r1, z1, k=8, x=0, y=0, note="", mir=False, ph=.5): p.loft(n, f"xy({z0:g})", ngon(r0, k, x, y, ph), f"xy({z1:g})", ngon(r1, k, x, y, ph), mir, note)
def ball(p, n, r, x, y, z, k=8, note="", mir=False):
    q = ((-.92, .42), (-.35, .94), (.35, .94), (.92, .42))
    for i, ((a, s), (b, t)) in enumerate(zip(q, q[1:])): cone(p, n, r*s, z+r*a, r*t, z+r*b, k, x, y, note if i == 0 else "", mir)
def strut(p, n, a, b, w, d=None, mir=False, note=""):
    d = d or w; q = lambda x, y: box2(x-w/2, x+w/2, y-d/2, y+d/2)
    p.loft(n, f"xy({a[2]:g})", q(a[0], a[1]), f"xy({b[2]:g})", q(b[0], b[1]), mir, note)
def arc(cx, cy, r0, r1, a0, a1, n):
    """Halka dilimi; açı derece."""
    f = lambda r, i: (cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n)))
    return [f(r1, i) for i in range(n+1)]+[f(r0, i) for i in range(n, -1, -1)]
def seat(p, o, z, x):
    f = p.nm("seat"); v = lambda q: "["+", ".join(f"{round(a, 6):.9g}" for a in q)+"]"
    p.l.append(f"  frame {f} = place(origin: {v(o)}, z: {v(z)}, x: {v(x)})"); return f
def on(p, f, n, poly, h, note=""):
    """f çerçevesine (eğik düzlem) çizip çerçevenin z'si boyunca h kadar uzatır."""
    n = p.nm(n); p.note(note); p.l += [f"  sketch {n}_plan on {f} {{ outline = polygon({P(poly)}) }}", f"  {n} = extrude({n}_plan, {h:g})"]
def gem(p, n, r, h, x, y, z, lx=0, ly=0, k=6, note=""):
    """Eğik kristal: genişleyen gövde ve sivri uç."""
    m = h*.62; p.loft(n, f"xy({z:g})", ngon(r*.72, k, x, y), f"xy({z+m:g})", ngon(r, k, x+lx*.62, y+ly*.62), note=note)
    p.loft(n+"_tip", f"xy({z+m:g})", ngon(r, k, x+lx*.62, y+ly*.62), f"xy({z+h:g})", ngon(r*.16, k, x+lx, y+ly))
def crate(c, n, title, col, glow, x0, x1, y0, y1, z0, z1, e=70):
    b = c.part(n, title, col); b.box("crate", x0, x1, y0, y1, z0, z1, note="Yük kutusu")
    f = c.part(n+"_trim", title+" köşebentleri", WHITE); q = 28
    for i, (x, y) in enumerate(((x0, y0), (x1, y0), (x1, y1), (x0, y1))):
        a, d = (x-q, x+e) if x == x0 else (x-e, x+q), (y-q, y+e) if y == y0 else (y-e, y+q)
        f.box("corner", a[0], a[1], d[0], d[1], z0, z1+q, note="Beyaz köşebent" if i == 0 else "")
    g = c.part(n+"_glow", title+" ışıklı etiketi", glow); m, h, s = (x0+x1)/2, (z0+z1)/2, min(x1-x0, z1-z0)*.27
    g.py("label", [(m-s,h),(m,h-s),(m+s,h),(m,h+s)], y1-40, y1+26, note="Işıklı eşkenar dörtgen")

def moonrover():
    c = Car("moonrover", "Ay gezgini"); p = c.part("paint", "boyalı tekne", WHITE)
    c.body(p, [(-1700,430),(-2020,600),(-2000,760),(-1600,940),(-640,1060),(-520,780),(430,780),(560,1060),(1880,1060),(2030,920),(2030,560),(1880,430)],
        [(-300,-2060),(300,-2060),(560,-1600),(590,-600),(590,1980),(530,2060),(-530,2060),(-590,1980),(-590,-600),(-560,-1600)],
        [(-470,420),(470,420),(600,560),(600,930),(490,1080),(-490,1080),(-600,930),(-600,560)], "Dar, açık tekne: sürücü görünür")
    o = c.part("orange", "turuncu çamurluk ve şerit", ORANGE)
    for i, y in enumerate((-1300, 1300)): o.px("fender", arc(y, 450, 545, 615, 12, 168, 7), 655, 1080, True, "Tekerin üstünde asılı çamurluk" if i == 0 else "")
    yl(o, "hood_stripe", [(-150,960),(150,960),(150,1080),(-150,1080)], -680, [(-120,800),(120,800),(120,960),(-120,960)], -1620, note="Burun şeridi")
    o.pz("bumper", [(-520,-2170),(520,-2170),(760,-2010),(720,-1930),(480,-2060),(-480,-2060),(-720,-1930),(-760,-2010)], 520, 640, note="Ön koruma")
    g = c.part("arms", "açık süspansiyon ve takla demiri", GREY)
    for i, y in enumerate((-1300, 1300)):
        for d in (-250, 250): strut(g, "arm", (735, y+d*.25, 430), (520, y+d, 640), 90, 90, True, "Salıncak kolu" if i == 0 and d < 0 else "")
        g.box("hanger", 540, 740, y-70, y+70, 990, 1040, True, "Çamurluk askısı" if i == 0 else "")
    g.py("hoop", [(-560,1000),(-440,1960),(440,1960),(560,1000),(470,1000),(370,1880),(-370,1880),(-470,1000)], 480, 570, note="Takla demiri")
    g.pz("mast", ngon(48, 6, -520, 800), 1000, 2060, note="Çanak direği"); g.box("whip", 470, 500, 1890, 1920, 1000, 2350, note="Bayrak direği")
    s = c.part("shocks", "yaylar", SUN)
    for y in (-1300, 1300): strut(s, "shock", (700, y, 500), (560, y, 960), 105, 105, True, "Sarı yay" if y < 0 else "")
    # astronot
    u = c.part("suit", "astronot giysisi", ORANGE); u.loft("torso", "xy(780)", box2(-230,230,-160,170), "xy(1330)", box2(-250,250,-110,170), note="Gövde")
    strut(u, "arm", (190, -560, 1090), (290, -20, 1290), 120, 130, True, "Direksiyona uzanan kol")
    h = c.part("helmet", "başlık ve sırt çantası", WHITE); ball(h, "helmet", 262, 0, 10, 1555, 8, "Yuvarlak başlık"); h.box("pack", -235, 235, 160, 400, 900, 1440, note="Yaşam destek çantası")
    v = c.part("visor", "vizör ve gösterge ışıkları", CYAN); v.py("visor", ngon(165, 8, 0, 1560), -262, -80, note="Işıklı vizör"); v.box("pack_light", 60, 175, 380, 426, 1190, 1330, True, "Çanta ışığı")
    n = c.part("dark", "koltuk, direksiyon ve kasa içi", NAVY); n.box("bench", -300, 300, 130, 470, 770, 960, note="Koltuk"); n.box("dash", -430, 430, -760, -560, 960, 1130, note="Gösterge tablosu")
    n.box("tray", -500, 500, 760, 1830, 1040, 1210, note="Numune kasası"); n.py("back_plate", [(-460,540),(460,540),(520,640),(520,860),(440,960),(-440,960),(-520,860),(-520,640)], 1990, 2085, note="Arka pano")
    k = c.part("crystals", "ay kristalleri", CYAN)
    gem(k, "crystal", 235, 610, 60, 1400, 1190, -40, 60, note="Büyük kristal"); gem(k, "crystal", 160, 430, 330, 1180, 1190, 110, -20); gem(k, "crystal", 150, 470, 250, 1610, 1190, 90, 90)
    m = c.part("crystals_b", "pembe kristaller", PINK); gem(m, "crystal", 165, 480, -230, 1530, 1190, -130, 80, note="Pembe kristal"); gem(m, "crystal", 120, 360, -350, 1200, 1190, -90, 0)
    c.move("crystals", ["crystals", "crystals_b"], "pulse", (0, 1350, 1200), (0, 0, 1), .05, .8)
    d = c.part("dish", "çanak anten", WHITE); cyl_y(d, "dish", 120, 830, 440, 1000, -580, 2080, 10, note="Çanak"); d.box("yoke", -650, -510, 760, 850, 1960, 2200, note="Çanak bileziği")
    e = c.part("dish_glow", "çanak içi", CYAN); e.py("dish_face", ngon(370, 10, -580, 2080), 985, 1016, note="Işıklı çanak içi"); f = c.part("horn", "alıcı", ORANGE); cyl_y(f, "horn", 45, 1000, 95, 1230, -580, 2080, 6, note="Alıcı ucu")
    c.move("dish", ["dish", "dish_glow", "horn"], "swing", (-580, 800, 2080), (0, 0, 1), 38, .28)
    w = c.part("pennant", "ay bayrağı", PINK); w.px("pennant", [(1900,2340),(1900,2060),(1480,2200)], 465, 505, note="Üçgen bayrak"); c.move("pennant", ["pennant"], "swing", (485, 1905, 2200), (0, 0, 1), 26, 1.3)
    l = c.part("lamps", "farlar", "#FFE9A8"); l.py("headlamp", ngon(135, 8, 330, 800), -2010, -1650, True, "Yuvarlak far"); l.box("roof_lamp", 60, 330, 430, 500, 1930, 2060, True, "Takla demiri lambası")
    t = c.part("tails", "stoplar", RED); t.py("tail", ngon(105, 8, 385, 750), 2060, 2125, True, "Yuvarlak stop"); y = c.part("plate", "ışıklı ay amblemi", SUN); y.py("moon", arc(0, 750, 60, 150, 60, 300, 7), 2070, 2120, note="Hilal amblemi")
    c.wheels(r=450, w=330, rim_r=300, spokes=6, rim_color=ORANGE); c.tire.color = "#A4A9BF"; return c

def solarsport():
    c = Car("solarsport", "Panel spor"); p = c.part("paint", "boyalı gövde", SUN)
    c.body(p, [(-1900,380),(-2130,500),(-2090,640),(-1250,860),(-500,960),(1150,1030),(1850,1010),(2050,860),(2060,560),(1900,380)],
        [(-420,-2140),(420,-2140),(800,-1750),(840,-900),(760,0),(850,900),(840,1750),(700,2070),(-700,2070),(-840,1750),(-850,900),(-760,0),(-840,-900),(-800,-1750)],
        [(-780,370),(780,370),(860,500),(860,800),(700,1060),(-700,1060),(-860,800),(-860,500)], "Alçak kama gövde")
    c.cabin(p, (640,-760,880), 930, (400,-200,360), 1390, "Damla kabin"); c.flares(p, r0=590, r1=520, x0=600, x1=1010, zc=430, floor=380, well=485, tops=(-10, 20))
    c.glass(GLASS, [(-580,985),(580,985),(420,1350),(-420,1350)], [[(-600,985),(720,985),(380,1350),(-200,1350)]])
    n = c.part("dark", "etek, difüzör ve menteşe", NAVY); n.box("skirt", 760, 905, -720, 720, 330, 440, True, "Yan etek"); n.box("splitter", -700, 700, -2190, -1850, 330, 410, note="Ön ayırıcı")
    n.py("rear_panel", [(-700,560),(700,560),(740,700),(680,860),(-680,860),(-740,700)], 2010, 2090, note="Arka pano"); n.box("diffuser", -620, 620, 1800, 2130, 330, 470, note="Difüzör")
    n.box("hinge", -210, 210, 1230, 1620, 990, 1230, note="Panel menteşesi"); n.box("intake", -300, 300, -1990, -1700, 600, 700, note="Burun girişi")
    A, B = math.radians(33), math.radians(38); W0, W1, H = 60, 1010, 470
    for s, S in ((1, "l"), (-1, "r")):
        ex = (s*math.cos(A), 0, math.sin(A)); nz = (-s*math.sin(A)*math.cos(B), math.sin(B), math.cos(A)*math.cos(B)); at = (s*70, 1440, 1240)
        w = c.part("wing_"+S, "panel çerçevesi", WHITE); f = seat(w, at, nz, ex); on(w, f, "panel", [(W0-60,-150),(W0+60,-H),(W1-90,-H),(W1,-H+110),(W1,H-110),(W1-90,H),(W0+60,H),(W0-60,150)], 50, "Kelebek kanadı gibi açılan güneş paneli")
        q = c.part("cells_"+S, "güneş gözeleri", BLUE); f = seat(q, tuple(at[i]+nz[i]*30 for i in range(3)), nz, ex)
        for i in range(3):
            for j in range(2): x = 140+i*280; y = -400+j*415; on(q, f, "cell", box2(x, x+245, y, y+380), 42, "Parlak güneş gözesi" if i+j == 0 else "")
        r = c.part("edge_"+S, "ışıklı kanat ucu", CYAN); f = seat(r, tuple(at[i]-nz[i]*12 for i in range(3)), nz, ex); on(r, f, "tip", box2(W1-25, W1+45, -H+130, H-130), 74, "Işıklı uç")
        c.move("panel_"+S, ["wing_"+S, "cells_"+S, "edge_"+S], "swing", at, (0, 1, 0), 9*s, .55)
    l = c.part("lamps", "farlar", CYAN); l.py("headlamp", [(400,600),(700,640),(740,770),(520,740),(400,690)], -2010, -1560, True, "Çekik far")
    t = c.part("tails", "stoplar", RED); t.py("tail", [(430,640),(690,640),(710,700),(660,800),(430,800)], 2060, 2125, True, "Köşeli stop")
    b = c.part("gauge", "arka şarj göstergesi", LIME)
    for i in range(4): x = -345+i*180; b.py("charge", [(x,640),(x+130,640),(x+150,800),(x+20,800)], 2060, 2125, note="Şarj çubuğu" if i == 0 else "")
    e = c.part("stripe", "beyaz şerit", WHITE); yl(e, "hood_stripe", [(-170,900),(170,900),(170,985),(-170,985)], -760, [(-110,560),(110,560),(110,690),(-110,690)], -1960, note="Kaput şeridi")
    c.wheels(r=430, w=290, rim_r=300, spokes=5, rim_color=CYAN); return c

def podvan():
    c = Car("podvan", "Kapsül minibüs"); p = c.part("paint", "boyalı kapsül", TEAL); Z = 1290; R = 900
    p.py("hull", ngon(R, 12, 0, Z), -1100, 1500, note="Fıçı biçimli kapsül"); cyl_y(p, "shoulder_front", 740, -1620, R, -1100, 0, Z, 12, note="Ön omuz"); cyl_y(p, "shoulder_rear", R, 1500, 800, 1800, 0, Z, 12, note="Arka omuz")
    p.box("chassis", -640, 640, -1750, 1850, 400, 760, note="Alt şasi"); c.flares(p, r0=610, r1=540, x0=560, x1=1020, zc=450, floor=400, well=505)
    w = c.part("bands", "beyaz kuşaklar ve lomboz halkaları", WHITE)
    for y in (-1120, 1390): w.py("band", ngon(R+32, 12, 0, Z), y, y+130, note="Kapsül kuşağı" if y < 0 else "")
    for y in (-640, 130, 900): w.px("port_ring", ngon(262, 10, y, Z+130), 780, 915, True, "Lomboz halkası" if y < 0 else "")
    cyl_y(w, "nose_ring", 770, -1690, 790, -1590, 0, Z, 12, note="Cam burnun halkası"); w.pz("bumper", [(-560,-2110),(560,-2110),(860,-1900),(830,-1800),(520,-1960),(-520,-1960),(-830,-1800),(-860,-1900)], 470, 610, note="Ön tampon")
    g = c.part("nose", "cam burun", GLASS); cyl_y(g, "nose_glass", 500, -1960, 715, -1650, 0, Z, 12, note="Balon ön cam"); cyl_y(g, "nose_tip", 200, -2080, 500, -1960, 0, Z, 12)
    y = c.part("ports", "ışıklı lombozlar", "#FFD75A")
    for q in (-640, 130, 900): y.px("port", ngon(190, 10, q, Z+130), 800, 935, True, "Sıcak ışıklı lomboz" if q < 0 else "")
    # arka hava kilidi
    o = c.part("hatch_ring", "hava kilidi halkası", ORANGE); cyl_y(o, "hatch_ring", 830, 1760, 770, 1890, 0, Z, 12, note="Turuncu kilit halkası"); o.box("step", -330, 330, 1840, 2160, 420, 500, note="Basamak"); o.box("roof_box", -300, 300, -500, 500, 2120, 2260, note="Tavan kutusu")
    h = c.part("hatch", "kapak", WHITE); cyl_y(h, "hatch", 650, 1860, 600, 1950, 0, Z, 12, note="Yuvarlak kapak")
    r = c.part("hatch_light", "kapak ışıkları", CYAN)
    for i in range(6): a = math.radians(60*i+30); r.py("lock_light", ngon(82, 6, 490*math.cos(a), Z+490*math.sin(a)), 1920, 1985, note="Kilit ışığı" if i == 0 else "")
    k = c.part("wheel_lock", "kapak çarkı", ORANGE)
    for a in (0, 180): k.py("lock_rim", arc(0, Z, 250, 330, a, a+180, 6), 2040, 2110, note="Kapak çarkı" if a == 0 else "")
    k.box("lock_bar", -290, 290, 2050, 2100, Z-38, Z+38, note="Çark kolu"); k.box("lock_bar", -38, 38, 2050, 2100, Z-290, Z+290); k.py("lock_hub", ngon(95, 6, 0, Z), 1930, 2130, note="Göbek")
    c.move("lock_wheel", ["wheel_lock"], "spin", (0, 2070, Z), (0, 1, 0), 70)
    t = c.part("tails", "stoplar", RED); t.py("tail", ngon(125, 8, 560, 620), 1820, 1925, True, "Yuvarlak stop")
    l = c.part("lamps", "farlar", "#FFE9A8"); l.py("headlamp", ngon(130, 8, 480, 660), -1905, -1700, True, "Yuvarlak far")
    b = c.part("beacon", "döner tepe lambası", PINK); cone(b, "beacon", 130, 2250, 95, 2440, 6, 0, 250, "Tepe lambası"); b.box("beacon_arm", -330, 330, 205, 295, 2300, 2390, note="Dönen ışık kolu"); c.move("beacon", ["beacon"], "spin", (0, 250, 2300), (0, 0, 1), 200)
    a = c.part("aerial", "anten", STEEL); a.box("aerial", -215, -185, -330, -300, 2250, 2620, note="Anten"); a.box("chassis_plate", -520, 520, 1790, 1880, 470, 730, note="Arka plaka")
    c.wheels(r=440, w=300, rim_r=290, style="dish", rim_color=WHITE); return c

def hauler():
    c = Car("hauler", "Kargo taşıyıcı"); p = c.part("paint", "boyalı kabin", VIOLET)
    p.px("cab_low", [(-2000,480),(-2130,640),(-2080,1160),(-560,1160),(-560,480)], -870, 870, note="Kabin altı"); p.inside("plan_shape", "xy", [(-640,-2150),(640,-2150),(870,-1800),(870,-500),(-870,-500),(-870,-1800)], "Yuvarlatılmış burun")
    c.cabin(p, (840,-2010,-620), 1150, (640,-1700,-720), 1930, "Kocaman camlı kabin"); p.loft("roof", "xy(1930)", rect(640,-1700,-720), "xy(2060)", rect(440,-1480,-820), note="Kubbe tavan")
    c.flares(p, r0=600, r1=530, x0=600, x1=1030, zc=450, floor=420, ys=(-1300,), well=500, tops=(0,))
    c.glass(GLASS, [(-740,1230),(740,1230),(580,1860),(-580,1860)], [[(-1820,1230),(-800,1230),(-800,1840),(-1640,1840)]])
    w = c.part("white", "beyaz tampon ve kabin şeridi", WHITE); w.pz("bumper", [(-660,-2230),(660,-2230),(930,-1900),(890,-1810),(620,-2100),(-620,-2100),(-890,-1810),(-930,-1900)], 480, 640, note="Ön tampon"); w.py("nose_badge", ngon(170, 6, 0, 900), -2150, -2000, note="Altıgen amblem")
    n = c.part("dark", "omurga ve kasa altı", NAVY); n.box("spine", -330, 330, -620, 2000, 520, 800, note="Taşıyıcı omurga"); n.box("rear_beam", -900, 900, 1960, 2110, 600, 960, note="Arka traversi"); n.box("axle", 300, 740, 1200, 1400, 400, 540, True, "Aks")
    n.px("rib", box2(-420,-260,790,970), -840, 840, note="Travers"); n.px("rib", box2(560,680,790,970), -600, 600)
    d = c.part("deck", "kasa", GREY); d.box("deck", -930, 930, -500, 2090, 955, 1050, note="Kasa tabanı"); d.box("head_board", -900, 900, -500, -410, 1040, 1420, note="Ön duvar")
    hz = c.part("hazard", "ikaz blokları", SUN)
    for i in range(3): x = -470+i*330; hz.py("hazard", [(x,650),(x+170,650),(x+280,880),(x+110,880)], 2080, 2150, note="Eğik ikaz çizgisi" if i == 0 else "")
    t = c.part("tails", "stoplar", RED); t.box("tail", 660, 860, 2080, 2150, 660, 870, True, "Kare stop")
    crate(c, "crate_a", "büyük kutu", ORANGE, CYAN, -860, 40, 640, 1880, 1050, 1800); crate(c, "crate_b", "küçük kutu", TEAL, SUN, -680, -180, 900, 1600, 1828, 2230, 55)
    k = c.part("canister", "hava tüpü", LIME); X, Y = 480, 1420; cone(k, "canister", 340, 1160, 340, 1600, 10, X, Y, "Yaşam destek havası tüpü")
    q = c.part("canister_caps", "tüp kapakları", WHITE); cone(q, "cap_low", 300, 1050, 365, 1180, 10, X, Y, "Alt kapak"); cone(q, "cap_high", 365, 1580, 210, 1740, 10, X, Y, "Üst kapak")
    # vinç: kol arkaya uzanır, ucunda kristal sallanır
    r = c.part("crane", "vinç", STEEL); cone(r, "turret_foot", 230, 1050, 170, 1250, 8, 480, 120, "Vinç ayağı"); r.box("crane_post", 400, 560, 50, 210, 1200, 2330, note="Vinç direği"); r.px("boom", [(-120,2280),(-120,2440),(180,2500),(1620,2440),(1620,2340),(180,2280)], 410, 550, note="Vinç kolu")
    r.px("brace", [(200,1800),(200,1920),(620,2320),(740,2320)], 430, 530, note="Payanda"); a = c.part("crane_glow", "vinç ışığı", CYAN); a.box("boom_light", 385, 575, 1600, 1680, 2320, 2460, note="Kol ucu ışığı")
    u = c.part("hook", "vinç kancası", NAVY); u.box("cable", 464, 496, 1434, 1466, 2120, 2390, note="Halat"); u.box("clamp", 380, 580, 1350, 1550, 2070, 2150, note="Tutucu")
    m = c.part("load", "asılı kristal", PINK); m.loft("crystal", "xy(1790)", ngon(25, 6, 480, 1450), "xy(1960)", ngon(165, 6, 480, 1450), note="Asılı kristal"); m.loft("crystal_top", "xy(1960)", ngon(165, 6, 480, 1450), "xy(2100)", ngon(90, 6, 480, 1450))
    c.move("hook", ["hook", "load"], "swing", (480, 1450, 2390), (0, 1, 0), 13, .8)
    l = c.part("lamps", "farlar", "#FFE9A8"); l.py("headlamp", ngon(140, 8, 480, 880), -2155, -1900, True, "Yuvarlak far"); l.box("roof_lamp", 130, 330, -1560, -1440, 2000, 2110, True, "Tavan lambası")
    f = c.part("fenders", "arka çamurluk", VIOLET); f.px("mudguard", arc(1300, 450, 520, 580, 18, 60, 2), 690, 1020, True, "Arka çamurluk"); f.px("mudguard", arc(1300, 450, 520, 580, 120, 162, 2), 690, 1020, True)
    c.wheels(r=450, w=330, rim_r=285, spokes=6, rim_color=SUN); return c

def orbitcoupe():
    c = Car("orbitcoupe", "Yörünge coupe"); p = c.part("paint", "boyalı gövde", PINK)
    c.body(p, [(-1880,420),(-2100,580),(-2070,760),(-1700,910),(-700,1010),(800,1080),(1650,1060),(2000,960),(2090,760),(2040,520),(1880,420)],
        [(-480,-2110),(480,-2110),(780,-1750),(850,-900),(830,900),(830,1650),(620,2100),(-620,2100),(-830,1650),(-830,900),(-850,-900),(-780,-1750)],
        [(-740,410),(740,410),(860,560),(860,820),(660,1090),(-660,1090),(-860,820),(-860,560)], "Yuvarlak hatlı gövde")
    c.cabin(p, (680,-820,840), 980, (420,-250,330), 1520, "Baloncuk kabin"); c.flares(p, r0=610, r1=530, x0=600, x1=1020, zc=450, floor=420, well=500)
    c.glass(GLASS, [(-610,1045),(610,1045),(445,1475),(-445,1475)], [[(-650,1045),(680,1045),(330,1475),(-250,1475)]])
    w = c.part("white", "beyaz tampon ve şeritler", WHITE); w.pz("front_bumper", [(-520,-2190),(520,-2190),(840,-1880),(800,-1790),(480,-2080),(-480,-2080),(-800,-1790),(-840,-1880)], 460, 590, note="Ön tampon"); w.pz("rear_bumper", [(-600,2190),(600,2190),(880,1850),(840,1760),(560,2080),(-560,2080),(-840,1760),(-880,1850)], 440, 570, note="Arka tampon")
    w.px("door_ring", arc(0, 760, 150, 215, 0, 180, 6), 820, 880, True, "Kapıdaki yörünge halkası"); w.px("door_ring", arc(0, 760, 150, 215, 180, 360, 6), 820, 880, True)
    X, Y, Z = 0, 1480, 1590; R = 400
    g = c.part("cradle", "gezegen yuvası", NAVY); cone(g, "cradle", 330, 1050, 200, 1240, 10, X, Y, "Gezegen yuvası"); g.py("rear_panel", [(-560,640),(560,640),(610,760),(540,920),(-540,920),(-610,760)], 2010, 2100, note="Arka pano")
    b = c.part("planet", "arkadaki gezegen", SUN); ball(b, "planet", R, X, Y, Z, 10, "Küçük gezegen"); s = c.part("planet_band", "gezegen kuşağı", ORANGE); cone(s, "band", R*.985, Z-95, R*.985, Z+45, 10, X, Y, "Gezegen kuşağı"); cone(s, "cap", R*.62, Z+R*.8, R*.3, Z+R*.98, 10, X, Y, "Kutup")
    nz = (-.36, .40, 0); q = math.sqrt(1-nz[0]**2-nz[1]**2); nz = (nz[0], nz[1], q); l = math.hypot(nz[0], nz[2]); ex = (nz[2]/l, 0, -nz[0]/l); ey = (nz[1]*ex[2]-nz[2]*ex[1], nz[2]*ex[0]-nz[0]*ex[2], nz[0]*ex[1]-nz[1]*ex[0])
    r = c.part("orbit", "dönen halka", CYAN); f = seat(r, tuple((X, Y, Z)[i]-nz[i]*22 for i in range(3)), nz, ex)
    for a in (0, 180): on(r, f, "orbit", arc(0, 0, 500, 760, a, a+180, 8), 44, "Eğik gezegen halkası" if a == 0 else "")
    m = c.part("moons", "uydular", WHITE)
    for a, k in ((35, 125), (215, 90)): u, v = 640*math.cos(math.radians(a)), 640*math.sin(math.radians(a)); ball(m, "moon", k, *((X, Y, Z)[i]+ex[i]*u+ey[i]*v for i in range(3)), 6, "Küçük uydu" if a < 90 else "")
    c.move("orbit", ["orbit", "moons"], "spin", (X, Y, Z), nz, 75)
    t = c.part("tails", "stoplar", RED)
    for a in (0, 180): t.py("tail_ring", arc(400, 775, 85, 145, a, a+180, 5), 2070, 2140, True, "Halka stop" if a == 0 else "")
    h = c.part("glow", "ışıklı çekirdekler", CYAN); h.py("tail_core", ngon(58, 6, 400, 775), 2070, 2135, True, "Stop çekirdeği"); h.py("center_glow", ngon(120, 8, 0, 775), 2070, 2150, note="Orta ışık"); h.py("headlamp", ngon(150, 8, 520, 790), -1990, -1560, True, "Yuvarlak far")
    c.wheels(r=440, w=290, rim_r=295, style="dish", rim_color=SUN); return c

ALL = [moonrover, solarsport, podvan, hauler, orbitcoupe]
if __name__ == "__main__":
    for f in ALL: f().write(sys.argv[1])
