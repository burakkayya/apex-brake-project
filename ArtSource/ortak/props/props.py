"""Ortak yarış seti: her dünyada yol kenarında görünen 12 pist donanımı. mm, üst +Z, yola bakan yüz -Y, taban z = 0."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
RED, WHITE, INK, YELLOW = "#D9302A", "#EEF1F4", "#3A3F47", "#F5B91E"
STEEL, IRON, CONCRETE, RUBBER = "#9AA3AD", "#6B737D", "#B4B2AC", "#2E3036"
LAMP, GLASS, ALU = "#FF3B2E", "#FFF1C4", "#C9CFD6"
class Prop(Prop):
    """Metal renkli parçalar çelik sayılır (3D Builds önizlemesinde eğilmesinler)."""
    def part(s, name, title, color, steel=False): return super().part(name, title, color, steel or color in (STEEL, IRON, ALU))

def rod2(a, b, w, trim=0):
    """İki nokta arasında w genişliğinde dikdörtgen; trim her uçtan kısaltır (uç uca gelen çubuklar kesişmesin)."""
    dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy); dx, dy = dx/L, dy/L
    a = (a[0]+dx*trim, a[1]+dy*trim); b = (b[0]-dx*trim, b[1]-dy*trim); nx, ny = -dy*w/2, dx*w/2
    return [(a[0]-nx, a[1]-ny), (b[0]-nx, b[1]-ny), (b[0]+nx, b[1]+ny), (a[0]+nx, a[1]+ny)]
def slant(x, z0, z1, w, k=.45):
    """Yana yatık şerit: alt kenarı x'te başlar."""
    d = (z1-z0)*k; return [(x, z0), (x+w, z0), (x+w+d, z1), (x+d, z1)]
def arrow(cx, cz, h, w, t):
    """Sağı gösteren ok ucu; aynalanınca solu gösterir."""
    return [(cx-w/2, cz-h/2), (cx-w/2+t, cz-h/2), (cx+w/2, cz), (cx-w/2+t, cz+h/2), (cx-w/2, cz+h/2), (cx+w/2-t, cz)]

def startgate():
    c = Prop("startgate", "Start kapısı", HERO)   # iç açıklık 16,6 × 6,9 m
    X0, X1, Y, Z0, Z1 = 8450, 9550, 480, 7150, 8550
    b = c.part("ballast", "beton ağırlık", CONCRETE)
    for s in (-1, 1): b.taper("ballast", (s*9000-800, s*9000+800, -900, 900), 0, (s*9000-720, s*9000+720, -820, 820), 620, note="Kuleyi yerinde tutan beton blok" if s < 0 else "")
    y = c.part("ballast_mark", "ikaz şeridi", YELLOW)
    for s in (-1, 1): y.box("ballast_mark", s*9000-812, s*9000+812, -912, 912, 200, 380, note="Sarı ikaz bandı" if s < 0 else "")
    p = c.part("chords", "ana borular", STEEL)
    for s in (-1, 1):
        for x in (X0, X1):
            for q in (-Y, Y): p.box("leg", s*x-65, s*x+65, q-65, q+65, 600, Z1+65, note="Kule dikmesi" if s < 0 and x == X0 and q < 0 else "")
    k = c.part("beam_chords", "kiriş boruları", STEEL)
    for q in (-Y, Y):
        for z in (Z0, Z1): k.box("beam", -X0+30, X0-30, q-60, q+60, z-60, z+60, note="Yolun üstünden geçen kiriş" if q < 0 and z == Z0 else "")
    d = c.part("tower_lacing", "kule çaprazları", IRON); n = 5; h = (Z1-700)/n
    for s in (-1, 1):
        for i in range(n):
            a, e = (X0, X1) if i % 2 else (X1, X0); z = 700+i*h
            for q in (-Y, Y): d.py("lacing", rod2((s*a, z), (s*e, z+h), 62, 45), q-28, q+28, note="Kafes çaprazı" if s < 0 and i == 0 and q < 0 else "")
    e = c.part("tower_ties", "kule yan bağları", IRON)
    for s in (-1, 1):
        for i in range(n):
            u, v = (-Y, Y) if i % 2 else (Y, -Y); z = 700+i*h
            for x in (X0, X1): e.px("tie", rod2((u, z), (v, z+h), 60, 45), s*x-26, s*x+26, note="Yan çapraz" if s < 0 and i == 0 and x == X0 else "")
    m = 12; w = 2*(X0-60)/m; f = c.part("beam_lacing", "kiriş çaprazları", IRON)
    for i in range(m):
        x = -X0+60+i*w; u, v = (-Y, Y) if i % 2 else (Y, -Y)
        f.pz("beam_lacing", rod2((x, u), (x+w, v), 60, 45), Z0-26, Z0+26, note="Kirişin alt kafesi" if i == 0 else "")
    # sponsor panoları: iki yüzde, ortada ışık kutusu
    for tag, s in (("front", -1), ("back", 1)):
        lo, hi = sorted((s*(Y+80), s*(Y+190))); o = sorted((s*(Y+170), s*(Y+204)))
        q = c.part("board_"+tag, "sponsor panosu", INK)
        for a, z in ((-8250, -2350), (2350, 8250)): q.box("board", a, z, lo, hi, 7030, 8700, note="Koyu pano" if a < 0 else "")
        r = c.part("board_red_"+tag, "kırmızı bloklar", RED); g = c.part("board_white_"+tag, "beyaz bloklar", WHITE); t = c.part("board_yellow_"+tag, "sarı çizgi", YELLOW)
        for a in (-8250, 2350):
            r.py("red_block", slant(a+250, 7550, 8500, 1500), *o, note="Uydurma sponsor bloğu" if a < 0 else ""); g.py("white_block", slant(a+2050, 7550, 8500, 420), *o); g.py("white_block", slant(a+2700, 7550, 8500, 1750), *o); t.py("yellow_block", slant(a+4680, 7550, 8500, 300), *o)
        j = c.part("checker_"+tag, "damalı bant", WHITE)
        for a in (-8250, 2350):
            for i in range(10): j.box("checker", a+i*590+8, a+i*590+582, *o, 7100+(i % 2)*160, 7100+(i % 2)*160+150, note="Damalı start bandı" if a < 0 and i == 0 else "")
    l = c.part("light_box", "ışık kutusu", RUBBER); l.box("light_box", -2250, 2250, -860, -545, 6950, 8900, note="Beş ışıklı start kutusu"); l.box("light_back", -2250, 2250, 545, 700, 7030, 8900)
    v = c.part("lamp_rings", "lamba çerçeveleri", STEEL); a = c.part("lamps", "start ışıkları", LAMP); y = c.part("light_trim", "kutu çizgisi", YELLOW)
    for i in range(5):
        x = (i-2)*840; v.py("lamp_ring", ngon(375, 10, x, 8050), -925, -840, note="Lamba çerçevesi" if i == 0 else ""); a.py("lamp", ngon(300, 10, x, 8050), -965, -900, note="Kırmızı start ışığı" if i == 0 else "")
    y.box("light_trim", -2120, 2120, -880, -840, 7130, 7260, note="Sarı alt çizgi"); y.py("stop_bar", slant(-1300, 7480, 8450, 700), 690, 720); y.py("stop_bar", slant(300, 7480, 8450, 700), 690, 720)
    u = c.part("tower_signs", "kule panosu", RED); z = c.part("tower_stripes", "kule şeritleri", WHITE)
    for s in (-1, 1):
        u.box("tower_sign", s*9000-520, s*9000+520, -Y-150, -Y-75, 1500, 5300, note="Kulenin önündeki dikey pano" if s < 0 else "")
        for i in range(3): z.py("tower_stripe", [(s*9000-520+8, 2000+i*980), (s*9000+520-8, 2400+i*980), (s*9000+520-8, 2800+i*980), (s*9000-520+8, 2400+i*980)], -Y-168, -Y-140)
    return c

def tirewall():
    c = Prop("tirewall", "Lastik duvarı", BIG, "break"); R, H = 368, 292
    for name, title, y, xs in (("tyres", "ön lastikler", -270, [-1125, -375, 375, 1125]), ("tyres_back", "arka lastikler", 375, [-750, 0, 750])):
        p = c.part(name, title, RUBBER)
        for i, x in enumerate(xs):
            for k in range(3):
                z = k*(H+8); n = "Üst üste dizilmiş lastik" if i == k == 0 else ""
                p.cone("tyre", R*.84, z, R, z+H*.5, 8, x, y, n); p.cone("tyre_top", R, z+H*.5, R*.84, z+H, 8, x, y)
    h = c.part("holes", "lastik içleri", "#16171B")
    for y, xs in ((-270, [-1125, -375, 375, 1125]), (375, [-750, 0, 750])):
        for x in xs: h.cyl("hole", 190, 3*H+2, 3*H+22, 6, x, y, note="Lastiğin göbek boşluğu" if x == -1125 else "")
    for name, col, k in (("belt_red", RED, 0), ("belt_white", WHITE, 1)):
        p = c.part(name, "ön bant", col)
        for i in range(k, 6, 2): p.box("belt", -1500+i*500+(4 if i else 0), -1500+(i+1)*500-(4 if i < 5 else 0), -690, -640, 190, 730, note="Lastikleri bir arada tutan bant" if i < 2 else "")
    s = c.part("straps", "bağlama kayışları", YELLOW)
    for x in (-750, 750): s.box("strap", x-35, x+35, -705, -632, 150, 770, note="Bant kelepçesi" if x < 0 else "")
    return c

def concrete():
    c = Prop("concrete", "Beton blok", SMALL, "break")
    p = c.part("block", "beton gövde", CONCRETE)
    side = [(-300, 0), (300, 0), (300, 90), (165, 330), (130, 920), (-130, 920), (-165, 330), (-300, 90)]
    for i in range(2): p.px("block", side, -1500+i*1506, -6+i*1506, note="Alta doğru genişleyen beton engel" if i == 0 else "")
    k = c.part("cap", "üst şerit", WHITE); k.box("cap", -1490, 1490, -118, 118, 900, 960, note="Beyaz boyalı üst kenar")
    for name, col, o in (("chevron_red", RED, 0), ("chevron_white", WHITE, 1)):
        q = c.part(name, "boyalı oklar", col)
        for i in range(o, 6, 2): q.py("chevron", arrow(-1210+i*484, 610, 470, 440, 235), -172, 172, note="Yön oku" if i < 2 else "")
    l = c.part("loops", "kaldırma halkaları", IRON)
    for x in (-900, 900): l.box("loop", x-90, x+90, -22, 22, 940, 1040, note="Vinç kancası için halka" if x < 0 else "")
    e = c.part("joints", "bağlantı plakaları", IRON)
    for s in (-1, 1): e.box("joint_plate", min(s*1488, s*1520), max(s*1488, s*1520), -90, 90, 420, 780, note="Komşu bloğa bağlanan plaka" if s < 0 else "")
    return c

def guardrail():
    c = Prop("guardrail", "Çelik bariyer", SMALL, "break")
    r = c.part("rails", "oluklu raylar", ALU); W = [(0, 0), (-28, 40), (-95, 70), (-95, 120), (-28, 155), (-95, 190), (-95, 240), (-28, 270), (0, 310)]
    for z in (300, 720): r.px("rail", [(-90+y, z+h) for y, h in W]+[(-60, z+310), (-60, z)], -2000, 2000, note="Dalgalı çelik ray" if z == 300 else "")
    p = c.part("posts", "dikmeler", IRON); b = c.part("spacers", "takozlar", INK); t = c.part("caps", "reflektörler", RED)
    for i, x in enumerate((-1500, 0, 1500)):
        p.box("post", x-55, x+55, -10, 110, 0, 1090, note="Yere çakılan dikme" if i == 0 else "")
        for z in (370, 790): b.box("spacer", x-85, x+85, -66, -4, z, z+170, note="Rayı dikmeden ayıran takoz" if i == 0 and z == 370 else "")
        t.box("reflector", x-45, x+45, -30, 90, 1085, 1160, note="Dikme başındaki reflektör" if i == 0 else "")
    f = c.part("feet", "beton pabuçlar", CONCRETE)
    for i, x in enumerate((-1500, 0, 1500)): f.taper("foot", (x-190, x+190, -140, 240), 0, (x-150, x+150, -100, 200), 90, note="Beton pabuç" if i == 0 else "")
    k = c.part("rail_mark", "sarı ray işareti", YELLOW)
    for x in (-1860, 1500+250): k.box("rail_mark", x, x+110, -192, -178, 742, 968, note="Birleşme yeri işareti" if x < 0 else "")
    return c

def chevron():
    c = Prop("chevron", "Viraj levhası", SMALL, "break")
    p = c.part("posts", "direkler", IRON); f = c.part("feet", "ağırlıklar", CONCRETE); s = c.part("braces", "arka payandalar", STEEL)
    for i, x in enumerate((-900, 900)):
        p.box("post", x-50, x+50, 40, 140, 60, 2150, note="Levha direği" if i == 0 else ""); f.taper("foot", (x-260, x+260, -330, 620), 0, (x-200, x+200, -270, 560), 170, note="Beton ağırlık" if i == 0 else "")
        s.px("brace", rod2((90, 1500), (480, 150), 60), x-30, x+30, note="Rüzgâra karşı payanda" if i == 0 else "")
    r = c.part("rails", "arka kuşaklar", STEEL)
    for z in (980, 1900): r.box("board_rail", -1450, 1450, -20, 50, z, z+80, note="Panelleri taşıyan kuşak" if z == 980 else "")
    b = c.part("boards", "kırmızı paneller", RED); a = c.part("arrows", "beyaz oklar", WHITE)
    for i in range(3):
        x = (i-1)*1010; b.box("board", x-495, x+495, -70, -16, 850, 2100, note="Ok paneli" if i == 0 else ""); a.py("arrow", arrow(x, 1475, 1060, 800, 400), -92, -60, note="Viraj yönünü gösteren ok" if i == 0 else "")
    e = c.part("edge", "sarı üst kenar", YELLOW); e.box("edge", -1500, 1500, -80, 0, 2106, 2170, note="Üst kenar")
    return c

def distance():
    c = Prop("distance", "Mesafe levhası", SMALL, "break")
    f = c.part("foot", "ağırlık", CONCRETE); f.taper("foot", (-420, 420, -330, 330), 0, (-340, 340, -250, 250), 190, note="Beton ağırlık")
    p = c.part("posts", "direkler", IRON)
    for x in (-300, 300): p.box("post", x-40, x+40, -40, 40, 150, 2500, note="Levha direği" if x < 0 else "")
    b = c.part("board", "beyaz levha", WHITE); b.box("board", -560, 560, -75, 75, 900, 2560, note="İki yüzlü fren mesafesi levhası")
    s = c.part("stripes", "üç mesafe çizgisi", RED)
    for i in range(3): s.py("stripe", [(-500, 1010+i*440), (500, 1290+i*440), (500, 1530+i*440), (-500, 1250+i*440)], -92, 92, note="Mesafe çizgisi" if i == 0 else "")
    k = c.part("frame_top", "üst başlık", INK); k.box("header", -600, 600, -95, 95, 2570, 2760, note="Koyu üst başlık")
    y = c.part("lamp", "ikaz ışığı", YELLOW); y.cone("lamp", 95, 2750, 70, 2910, 6, note="Tepedeki ikaz ışığı")
    return c

def banner():
    c = Prop("banner", "Sponsor pankartı", SMALL, "break")
    l = c.part("legs", "ayaklar", STEEL)
    for i, x in enumerate((-1850, 0, 1850)): l.px("leg", [(-330, 0), (330, 0), (330, 60), (95, 90), (60, 1330), (-60, 1330), (-95, 90), (-330, 60)], x-35, x+35, note="Yere basan ters T ayak" if i == 0 else "")
    b = c.part("panel", "pankart", INK); b.box("panel", -2000, 2000, -80, 80, 210, 1290, note="Gergin pankart yüzü")
    r = c.part("red", "kırmızı alan", RED); w = c.part("white", "beyaz bloklar", WHITE); y = c.part("yellow", "sarı çizgiler", YELLOW)
    r.py("red_field", [(-1990, 220), (-900, 220), (-420, 1280), (-1990, 1280)], -94, 94, note="Kırmızı köşe alanı")
    w.py("white_block", slant(-560, 420, 1080, 260), -94, 94, note="Uydurma sponsor bloğu"); w.py("white_block", slant(-150, 420, 1080, 860), -94, 94); w.py("badge", ngon(300, 6, -1500, 750), -108, 108, note="Altıgen amblem")
    for i in range(2): y.py("yellow_line", slant(960+i*330, 420, 1080, 170), -94, 94, note="Sarı çizgi" if i == 0 else "")
    e = c.part("rail_top", "üst boru", ALU); e.box("rail_top", -2030, 2030, -45, 45, 1298, 1370, note="Üst boru")
    return c

def marshal():
    c = Prop("marshal", "Hakem kulübesi", BIG, "break")
    b = c.part("slab", "beton taban", CONCRETE); b.box("slab", -1500, 1500, -1500, 1300, 0, 260, note="Beton taban"); b.box("step", -500, 500, -1850, -1490, 0, 130, note="Basamak")
    w = c.part("walls", "alt duvarlar", INK)   # önü açık, U plan
    w.pz("walls", [(-1250, -850), (-1130, -850), (-1130, 1030), (1130, 1030), (1130, -850), (1250, -850), (1250, 1150), (-1250, 1150)], 255, 1350, note="Üç yanı kapalı alt duvar")
    u = c.part("upper", "üst duvar", WHITE)
    u.box("back_wall", -1250, 1250, 1035, 1145, 1356, 2650, note="Arka duvar")
    for s in (-1, 1):
        u.box("corner", s*1190-60, s*1190+60, -850, -720, 1356, 2650, note="Ön köşe dikmesi" if s < 0 else ""); u.box("side_wall", s*1190-55, s*1190+55, 250, 1030, 1356, 2650, note="Yan duvar" if s < 0 else "")
    r = c.part("roof", "çatı", RED); r.px("roof", [(-1350, 2660), (1350, 2660), (1350, 2760), (-1350, 2960)], -1480, 1480, note="Arkaya eğimli çatı"); 
    k = c.part("roof_trim", "çatı alnı", WHITE); k.box("roof_trim", -1500, 1500, -1400, -1345, 2690, 2900, note="Beyaz çatı alnı")
    d = c.part("counter", "tezgâh", STEEL); d.box("counter", -1125, 1125, -900, -520, 1220, 1290, note="Bayrakların durduğu tezgâh"); d.box("counter_front", -1125, 1125, -840, -790, 330, 1215, note="Tezgâhın önü")
    v = c.part("front_mark", "ön işaretler", YELLOW)
    for i in range(3): v.py("front_mark", slant(-880+i*600, 480, 1080, 300), -862, -830, note="Sarı ikaz çizgisi" if i == 0 else "")
    e = c.part("extinguisher", "yangın söndürücü", RED); e.cyl("extinguisher", 110, 262, 850, 6, 1420, -650, note="Yangın söndürücü"); e.cone("neck", 70, 845, 40, 960, 6, 1420, -650)
    g = c.part("signal", "ışıklı pano", RUBBER); g.box("signal_box", -1750, -1262, -900, -700, 1500, 2500, note="Işıklı bayrak panosu"); q = c.part("signal_light", "sarı ışık", YELLOW); q.box("signal_light", -1690, -1322, -930, -890, 1560, 1980, note="Sarı bayrak ışığı")
    z = c.part("signal_red", "kırmızı ışık", LAMP); z.box("signal_red", -1690, -1322, -930, -890, 2040, 2440, note="Kırmızı bayrak ışığı")
    p = c.part("pole", "bayrak direği", ALU); p.cyl("pole", 45, 0, 4700, 6, 1590, -1150, note="Bayrak direği"); p.cone("pole_top", 80, 4690, 30, 4800, 6, 1590, -1150)
    f = c.part("flag", "sarı bayrak", YELLOW); a = c.part("flag_far", "bayrağın ucu", YELLOW)
    f.py("flag", [(1645, 3700), (2425, 3620), (2425, 4480), (1645, 4600)], -1165, -1135, note="Direğe yakın kumaş"); a.py("flag_far", [(2431, 3620), (3145, 3740), (3145, 4560), (2431, 4480)], -1165, -1135, note="Uçtaki kumaş")
    c.move("flag", ["flag", "flag_far"], "swing", (1590, -1150, 4100), (0, 0, 1), 24, .7)
    return c

def lighttower():
    c = Prop("lighttower", "Aydınlatma kulesi", BIG, "topple")
    a = c.part("chassis", "şasi", IRON); a.box("chassis", -1100, 1100, -620, 620, 420, 560, note="Römork şasisi"); a.pz("drawbar", [(1090, -330), (1950, -60), (1950, 60), (1090, 330)], 440, 540, note="Çeki oku")
    w = c.part("tyres", "tekerler", RUBBER); h = c.part("hubs", "jantlar", ALU)
    for s in (-1, 1): w.py("tyre", ngon(330, 10, 0, 330), min(s*640, s*860), max(s*640, s*860), note="Römork tekeri" if s < 0 else ""); h.py("hub", ngon(165, 6, 0, 330), min(s*840, s*885), max(s*840, s*885), note="Jant" if s < 0 else "")
    o = c.part("outriggers", "destek ayakları", YELLOW)
    for x in (-980, 980):
        for s in (-1, 1): o.box("outrigger", x-60, x+60, min(s*560, s*1250), max(s*560, s*1250), 440, 540, note="Yana açılan kol" if x < 0 and s < 0 else ""); o.box("jack", x-50, x+50, s*1190-50, s*1190+50, 50, 700)
    k = c.part("pads", "ayak tabanları", INK)
    for x in (-980, 980):
        for s in (-1, 1): k.box("pad", x-170, x+170, s*1190-170, s*1190+170, 0, 60, note="Yere basan plaka" if x < 0 and s < 0 else "")
    g = c.part("generator", "jeneratör kabini", RED); g.taper("generator", (-1020, 380, -560, 560), 565, (-960, 320, -500, 500), 1500, note="Jeneratör kabini")
    v = c.part("vents", "havalandırma", INK)
    for i in range(3): v.box("vent", -800, -100, -590, 590, 820+i*190, 920+i*190, note="Havalandırma ızgarası" if i == 0 else "")
    m1 = c.part("mast_low", "alt direk", ALU); m1.box("mast", 620, 880, -130, 130, 555, 3800, note="Teleskop direğin alt bölümü")
    m2 = c.part("mast_mid", "orta direk", STEEL); m2.box("mast", 660, 840, -90, 90, 3805, 6400, note="Orta bölüm"); m3 = c.part("mast_top", "üst direk", ALU); m3.box("mast", 690, 810, -60, 60, 6405, 8900, note="Üst bölüm")
    b = c.part("collars", "kelepçeler", YELLOW)
    for r, z in ((175, 3640), (135, 6250)): b.box("collar", 750-r, 750+r, -r, r, z, z+200, note="Bölümleri kilitleyen kelepçe" if z < 4000 else "")
    x = c.part("crossarms", "lamba kolları", IRON)
    for z in (8050, 8850): x.box("crossarm", -750, 2250, -115, -65, z, z+90, note="Projektörleri taşıyan kol" if z == 8050 else "")
    p = c.part("floods", "projektör gövdeleri", INK); q = c.part("flood_glass", "projektör camları", GLASS)
    for i, u in enumerate((-300, 750, 1800)):
        for z in (7760, 8620):
            n = "Projektör" if i == 0 and z == 7760 else ""
            p.px("flood", [(-160, z+40), (-440, z-60), (-520, z+500), (-160, z+520)], u-430, u+430, note=n); q.px("flood_glass", [(-448, z-20), (-478, z-24), (-548, z+466), (-518, z+470)], u-385, u+385, note=n and "Aşağı bakan cam")
    return c

def cone():
    c = Prop("cone", "Koni", SMALL, "topple")
    b = c.part("foot", "taban", INK); b.pz("foot", [(-250, -170), (-170, -250), (170, -250), (250, -170), (250, 170), (170, 250), (-170, 250), (-250, 170)], 0, 55, note="Ağır kauçuk taban")
    p = c.part("body", "koni", "#F0561F"); R = lambda z: 185-150*(z-50)/800
    p.cone("cone", R(50), 50, R(330), 330, 10, note="Koninin altı"); p.cone("cone_mid", R(520), 520, R(620), 620, 10); p.cone("cone_top", R(740), 740, R(850), 850, 10)
    w = c.part("bands", "yansıtıcı bantlar", WHITE); w.cone("band", R(330)+4, 331, R(520)+4, 519, 10, note="Beyaz yansıtıcı bant"); w.cone("band", R(620)+4, 621, R(740)+4, 739, 10)
    return c

def fence():
    c = Prop("fence", "Güvenlik ağı", BIG, "break"); Z, TZ, TY = 2900, 3750, -620
    b = c.part("block", "beton duvar", CONCRETE); s = [(-230, 0), (230, 0), (190, 120), (130, 900), (-130, 900), (-190, 120)]
    for i in range(2): b.px("block", s, -2000+i*2005, -5+i*2005, note="Ağın altındaki beton duvar" if i == 0 else "")
    m = c.part("block_mark", "duvar şeridi", RED)
    for i in range(4): m.box("block_mark", -1960+i*1000, -1460+i*1000, -148, -118, 660, 860, note="Kırmızı-beyaz duvar bandı" if i == 0 else "")
    n = c.part("block_white", "duvar şeridi beyaz", WHITE)
    for i in range(4): n.box("block_white", -1455+i*1000, -965+i*1000, -148, -118, 660, 860)
    p = c.part("posts", "kıvrık direkler", IRON)
    for i, x in enumerate((-1950, 0, 1950)): p.px("post", [(-10, 880), (90, 880), (90, Z+30), (TY+60, TZ+60), (TY, TZ-20), (-10, Z-20)], x-50, x+50, note="Yola doğru kıvrılan direk" if i == 0 else "")
    k = c.part("cables", "çelik halatlar", STEEL)
    for i in range(6): z = 1080+i*350; k.box("cable", -2000, 2000, -40, -14, z-14, z+14, note="Yatay çelik halat" if i == 0 else "")
    for t in (.36, .7, 1): y, z = -20+(TY+20)*t, Z+(TZ-Z)*t; k.box("cable", -2000, 2000, y-30, y-2, z-14, z+14)
    for tag, sgn, y in (("a", 1, -62), ("b", -1, -84)):   # iki yön ayrı parçada: birbirini kesmez
        g = c.part("mesh_"+tag, "tel örgü", ALU); H = 1950; q = 0
        for i in range(-4, 9):
            x0 = -2000+i*500; x1 = x0+H*.95; a, e = (x0, 940), (x1, 940+H)
            lo, hi = max(x0, -1990), min(x1, 1990)
            if hi-lo < 250: continue
            f = lambda x: 940+(x-x0)/.95; P = [(sgn*lo, f(lo)), (sgn*hi, f(hi))]
            g.py("wire", rod2(*P, 17), y, y+15, note="Çapraz tel" if q == 0 else ""); q += 1
    return c

def scaffold():
    c = Prop("scaffold", "İskele tribün", BIG, "break"); N, D, H = 4, 800, 520; Y0 = -1700
    p = c.part("frames", "iskele dikmeleri", STEEL)
    for i, x in enumerate((-2900, 0, 2900)):
        for k in range(N): y = Y0+k*D+650; p.box("standard", x-40, x+40, y-40, y+40, 60, 420+k*H, note="Kat kat yükselen dikme" if i == k == 0 else "")
    s = c.part("back_posts", "arka direkler", STEEL)
    for x in (-2900, 0, 2900): s.box("back_post", x-45, x+45, Y0+N*D-20, Y0+N*D+70, 60, 3200, note="Arka direk" if x < 0 else "")
    f = c.part("pads", "ayak tabanları", INK)
    for x in (-2900, 0, 2900):
        for y in (Y0+650, Y0+N*D+25): f.box("pad", x-150, x+150, y-150, y+150, 0, 70, note="Taban plakası" if x < 0 and y < 0 else "")
    d = c.part("decks", "basamak döşemeleri", IRON); b = c.part("benches", "oturma sıraları", RED); w = c.part("benches_white", "beyaz sıralar", WHITE)
    for k in range(N):
        y, z = Y0+k*D, 420+k*H; d.box("deck", -3000, 3000, y, y+D-6, z, z+70, note="Çelik döşeme" if k == 0 else "")
        for i, (x0, x1) in enumerate(((-2900, -600), (-500, 500), (600, 2900))): (w if (i == 1) else b).box("bench", x0, x1, y+330, y+700, z+300, z+370, note="Oturma sırası" if k == 0 and i < 2 else ""); 
    l = c.part("bench_legs", "sıra ayakları", STEEL)
    for k in range(N):
        y, z = Y0+k*D, 420+k*H
        for x in (-1750, 0, 1750): l.box("bench_leg", x-40, x+40, y+480, y+560, z+68, z+302, note="Sıra ayağı" if k == 0 and x < 0 else "")
    e = c.part("braces", "çaprazlar", YELLOW)
    for s in (-1, 1): e.px("side_brace", rod2((Y0+700, 180), (Y0+N*D-60, 1700), 60), s*2990-25, s*2990+25, note="Yan çapraz" if s < 0 else "")
    y = Y0+N*D+100
    e.py("back_brace", rod2((-2850, 200), (-60, 1850), 60), y, y+45, note="Arka çapraz"); e.py("back_brace", rod2((2850, 200), (60, 1850), 60), y, y+45)
    a = c.part("back_wall", "arka pano", INK); a.box("back_wall", -3000, 3000, Y0+N*D-90, Y0+N*D-24, 2080, 3240, note="Arka rüzgâr panosu")
    g = c.part("wall_marks", "pano blokları", WHITE); g.py("wall_mark", slant(-2700, 2430, 3100, 2100), Y0+N*D-112, Y0+N*D-80, note="Uydurma sponsor bloğu"); g.py("wall_mark", slant(900, 2430, 3100, 900), Y0+N*D-112, Y0+N*D-80)
    r = c.part("front_panel", "ön pano", RED); r.box("front_panel", -3000, 3000, Y0-60, Y0-6, 130, 900, note="Ön korkuluk panosu"); t = c.part("front_marks", "ön şeritler", WHITE)
    for i in range(4): t.py("front_mark", slant(-2600+i*1400, 230, 800, 480), Y0-82, Y0-50, note="Beyaz şerit" if i == 0 else "")
    h = c.part("side_rails", "yan korkuluklar", ALU); 
    for s in (-1, 1):
        lo = (Y0+80, 1330); hi = (Y0+N*D-60, 1330+(N-1)*H+240); h.px("side_rail", rod2(lo, hi, 60), s*2960-28, s*2960+28, note="Eğik yan korkuluk" if s < 0 else "")
        for q in (.03, .5): y = lo[0]+(hi[0]-lo[0])*q; k = int((y-Y0)//D); h.box("rail_post", s*2960-26, s*2960+26, y-26, y+26, 480+k*H, lo[1]+(hi[1]-lo[1])*q)
    return c

ALL = [startgate, tirewall, concrete, guardrail, chevron, distance, banner, marshal, lighttower, cone, fence, scaffold]
PLACES = {"startgate": (0, 9000), "scaffold": (-6500, 3500), "lighttower": (6800, 3500), "marshal": (0, 3800), "fence": (-6500, -2500), "tirewall": (-2300, -1200), "concrete": (1600, -1200), "guardrail": (6200, -1200),
          "chevron": (-6500, -5600), "banner": (-1800, -5200), "distance": (2000, -5200), "cone": (4600, -5200)}
if __name__ == "__main__": main(ALL, "Yarış seti", PLACES)
