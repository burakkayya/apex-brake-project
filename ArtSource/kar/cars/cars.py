import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
GLASS, TRIM, LAMP, TAIL, SNOW, ICE = "#27405C", "#3A3F4A", "#FFF3C4", "#FF3B30", "#F4F9FF", "#B7E3FF"

def ngon(x, z, r, n=8): return [(x+r*math.cos(2*math.pi*(i+.5)/n), z+r*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)]
def rc(hw, y0, y1): return [(-hw, y0), (hw, y0), (hw, y1), (-hw, y1)]
def flake(cy, cz, r): return [(cy+(r if i % 2 == 0 else r*.34)*math.sin(math.pi*i/6), cz+(r if i % 2 == 0 else r*.34)*math.cos(math.pi*i/6)) for i in range(12)]
def pocket_z(p, n, poly, z, depth, note=""):
    n = p.nm(n); p.note(note)
    p.l += [f"  sketch {n}_plan on xy({z:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})"]
def studded(c, w=270, n=8):
    """Lastiği iri çivili sırtla yeniden kurar. Dişler tek çokgende: ayrı çiviler yüzeyleri bölüp üçgen sayısını şişiriyordu."""
    r, h, seat = c.R, w/2, 288
    t = c.tire = Part(f"{c.title}: çivili lastik", "#2B2D33"); ng = lambda R: ngon(0, 0, R, 12)
    pts = [(R*math.cos(math.radians(360*i/n+a)), R*math.sin(math.radians(360*i/n+a))) for i in range(n) for a, R in ((-7, r), (-5, r+18), (5, r+18), (7, r))]
    t.loft("inner_shoulder", f"yz({-h:g})", ng(r-50), f"yz({-h+45:g})", ng(r-13), note="Lastiğin iç omzu")
    t.px("studded_tread", pts, -h+45, h-45, note="Çivili sırt")
    t.loft("outer_shoulder", f"yz({h-45:g})", ng(r-13), f"yz({h:g})", ng(r-50), note="Lastiğin dış omzu")
    t.l += [f"  sketch rim_seat_plan on yz({h:g}) {{ outline = polygon({P(ng(seat))}) }}", "  rim_seat = cut(rim_seat_plan, depth: 70)"]
    c.R = r+14

def rally():
    c = Car("rally", "Ralli coupe"); p = c.part("paint", "boyalı gövde", "#FF4D5A")
    c.body(p, [(-1990,350),(-2090,500),(-2070,780),(-1950,870),(-760,1040),(1300,1060),(2000,1070),(2060,940),(2040,500),(1980,350)],
        [(-640,-2100),(640,-2100),(860,-1840),(890,-900),(890,1700),(820,2070),(-820,2070),(-890,1700),(-890,-900),(-860,-1840)],
        [(-810,320),(810,320),(900,450),(900,840),(770,1090),(-770,1090),(-900,840),(-900,450)])
    c.cabin(p, (750,-700,1350), 1000, (600,-130,800), 1560, "Kısa, dik iki kapılı kabin")
    c.flares(p, r0=640, r1=585, zc=465, well=520, x1=1025, floor=360, tops=(0,20))
    p.box("mirror_cap", 640, 920, -520, -410, 1110, 1215, True, "Yan ayna")
    p.box("wing_plate", -880, 880, 1720, 2110, 1500, 1550, note="Yüksek ralli kanadı")
    c.glass(GLASS, [(-580,1100),(580,1100),(500,1500),(-500,1500)],
        [[(-510,1100),(480,1100),(480,1500),(-105,1500)], [(570,1100),(1150,1100),(770,1500),(570,1500)]])
    t = c.part("trim", "siyah parçalar", TRIM)
    t.pz("skid", [(-600,-2190),(600,-2190),(850,-1940),(850,-1850),(-850,-1850),(-850,-1940)], 270, 430, note="Kar kızağı gibi alt koruma")
    t.box("pod", -520, 520, -2080, -1800, 780, 1070, note="Kaput üstü projektör yuvası")
    t.box("wing_post", 560, 610, 1800, 2030, 1040, 1510, True, "Kanat ayağı")
    t.box("wing_end", 865, 910, 1680, 2150, 1400, 1660, True, "Kanat ucu")
    t.loft("roof_scoop", "xy(1540)", [(-190,-70),(190,-70),(190,430),(-190,430)], "xy(1700)", [(-150,-20),(150,-20),(150,240),(-150,240)], note="Tavan hava girişi")
    t.box("sill", 800, 975, -640, 640, 280, 420, True, "Yan eşik")
    t.box("diffuser", -640, 640, 1900, 2130, 300, 500, note="Arka alt panel")
    w = c.part("white", "beyaz desen", SNOW)
    w.px("door", [(-560,500),(300,500),(640,960),(-220,960)], 880, 912, True, "Eğik kapı deseni")
    w.box("roof_band", 300, 480, -120, 790, 1545, 1572, True, "Tavan şeridi")
    w.box("wing_band", -260, 260, 1712, 2118, 1494, 1557, note="Kanat ortası")
    b = c.part("blue", "kar tanesi ve paçalıklar", "#2C7DA0")
    b.px("flake", flake(40,730,175), 900, 930, True, "Kapıda kar tanesi")
    b.box("flap_rear", 780, 1000, 1900, 1935, 190, 500, True, "Arka paçalık")
    b.box("flap_front", 780, 1000, -700, -665, 190, 460, True, "Ön paçalık")
    l = c.part("lamps", "farlar ve projektörler", LAMP)
    for i, x in enumerate((135, 385)): l.py("spot", ngon(x, 930, 108), -2150, -2060, True, "Dörtlü projektör" if i == 0 else "")
    l.py("headlamp", [(540,560),(740,600),(740,720),(600,720)], -2100, -1850, True, "Dar far")
    r = c.part("tails", "stop lambaları", TAIL)
    r.box("tail", 480, 790, 1960, 2085, 800, 920, True, "Yatay stop")
    c.wheels(r=455, w=280, rim_r=300, spokes=7, rim_color="#F4F9FF"); return c

def pickup():
    c = Car("pickup", "Kar pikabı"); p = c.part("paint", "boyalı gövde", "#2C7DA0")
    c.body(p, [(-2010,400),(-2070,540),(-2070,980),(-1980,1070),(-960,1130),(2060,1130),(2060,480),(2010,400)],
        [(-780,-2080),(780,-2080),(880,-1900),(890,-900),(890,2070),(-890,2070),(-890,-900),(-880,-1900)],
        [(-820,370),(820,370),(900,480),(900,1050),(840,1160),(-840,1160),(-900,1050),(-900,480)])
    c.cabin(p, (790,-900,340), 1080, (670,-470,270), 1790, "Öne yakın tek sıra kabin")
    c.flares(p, r0=655, r1=600, zc=475, well=530, x1=1035, floor=390)
    pocket_z(p, "bed", rc(600, 480, 1960), 1130, 190, "Açık kasa")
    p.loft("hood_step", "xy(1040)", [(-420,-1960),(420,-1960),(420,-960),(-420,-960)], "xy(1190)", [(-360,-1860),(360,-1860),(360,-1000),(-360,-1000)], note="Kaput kabartması")
    p.box("mirror_cap", 720, 980, -790, -670, 1210, 1390, True, "Yan ayna")
    c.glass(GLASS, [(-640,1190),(640,1190),(560,1710),(-560,1710)], [[(-730,1190),(240,1190),(200,1710),(-415,1710)]])
    s = c.part("snow", "kasadaki kar", SNOW)
    s.loft("heap", "xy(945)", rc(595, 485, 1955), "xy(1300)", rc(380, 700, 1720), note="Kasadaki kar yığını")
    s.loft("heap_top", "xy(1290)", rc(300, 800, 1400), "xy(1430)", rc(130, 960, 1200))
    s.box("hood_snow", -300, 300, -1700, -1080, 1180, 1215, note="Kaputta kalan kar")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("grille", -560, 560, -2100, -1950, 640, 930, note="Geniş ızgara")
    t.pz("front_bumper", [(-720,-2230),(720,-2230),(960,-2000),(960,-1890),(-960,-1890),(-960,-2000)], 360, 590, note="Vinçli ön tampon")
    t.box("rear_bumper", -860, 860, 2020, 2190, 380, 540, note="Arka tampon")
    t.box("sill", 800, 1000, -640, 640, 320, 440, True, "Basamak")
    t.box("roll_post", 630, 720, 400, 490, 1100, 1900, True, "Devrilme çubuğu")
    t.box("roll_bar", -720, 720, 400, 490, 1890, 1970, note="Projektör çubuğu")
    t.px("roll_brace", [(480,1840),(480,1940),(1500,1130),(1390,1130)], 640, 700, True, "Eğik destek")
    t.pz("snorkel", ngon(840, -960, 55), 1050, 1950, note="Yüksek hava borusu")
    m = c.part("metal", "vinç ve çubuklar", "#C9D1DB")
    m.px("winch", ngon(-2240, 480, 75), -230, 230, note="Vinç makarası")
    for z in (710, 820): m.box("grille_bar", -560, 560, -2120, -2090, z, z+45)
    l = c.part("lamps", "farlar", LAMP)
    l.box("headlamp", 600, 800, -2095, -1900, 720, 930, True, "Kare far")
    for x in (170, 470): l.py("bar_lamp", ngon(x, 1930, 95), 350, 415, True, "Tepe projektörleri" if x == 170 else "")
    r = c.part("tails", "stoplar ve çeki kancası", TAIL)
    r.box("tail", 740, 880, 1980, 2085, 700, 1000, True, "Dik stop")
    r.box("hook", 420, 500, -2290, -2200, 400, 480, True, "Çeki kancası")
    c.wheels(r=460, w=310, rim_r=275, spokes=6, rim_color="#3F4756"); return c

def bubble():
    c = Car("bubble", "Çivili hatchback"); p = c.part("paint", "boyalı gövde", "#5CC3F2")
    c.body(p, [(-1950,340),(-2040,480),(-2040,760),(-1900,930),(-1250,1040),(1800,1050),(1990,900),(2040,480),(1980,340)],
        [(-520,-2070),(520,-2070),(830,-1760),(890,-1000),(890,1400),(760,1900),(560,2060),(-560,2060),(-760,1900),(-890,1400),(-890,-1000),(-830,-1760)],
        [(-800,310),(800,310),(900,440),(900,800),(740,1090),(-740,1090),(-900,800),(-900,440)])
    c.cabin(p, (780,-1250,1800), 1000, (600,-560,1180), 1760, "Balon gibi uzun kabin")
    c.flares(p, r0=620, r1=560, zc=450, well=505, x1=1015)
    p.loft("roof_dome", "xy(1750)", rc(590, -545, 1165), "xy(1860)", rc(430, -330, 930), note="Kubbeli tavan")
    p.box("mirror_cap", 650, 930, -1030, -920, 1110, 1230, True, "Yan ayna")
    c.glass(GLASS, [(-600,1120),(600,1120),(500,1680),(-500,1680)],
        [[(-1030,1120),(230,1120),(230,1680),(-540,1680)], [(330,1120),(1590,1120),(1150,1680),(330,1680)]])
    s = c.part("snow", "tavandaki kar", SNOW)
    s.loft("cap", "xy(1845)", rc(400, -290, 890), "xy(1930)", rc(280, -120, 700), note="Tavanda kalan kar")
    s.px("nose_band", [(-2060,560),(-2060,620),(-1900,620),(-1900,560)], -300, 300, note="Gülümseyen burun çizgisi")
    s.px("side_band", [(-640,560),(640,560),(640,660),(-640,660)], 885, 912, True, "Yan şerit")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.pz("front_bumper", [(-480,-2170),(480,-2170),(840,-1850),(840,-1780),(-840,-1780),(-840,-1850)], 290, 440, note="Ön tampon")
    t.pz("rear_bumper", [(-840,1780),(840,1780),(840,1850),(520,2160),(-520,2160),(-840,1850)], 290, 450, note="Arka tampon")
    t.box("sill", 800, 960, -660, 660, 260, 390, True, "Yan eşik")
    t.box("antenna", -12, 12, 1010, 1034, 1780, 2230, note="Anten")
    r = c.part("tails", "stoplar ve ponpon", TAIL)
    r.py("tail", ngon(600, 790, 110), 1800, 2030, True, "Yuvarlak stop")
    r.loft("pompom_low", "xy(2180)", [(-45,977),(45,977),(45,1067),(-45,1067)], "xy(2240)", [(-75,947),(75,947),(75,1097),(-75,1097)], note="Anten ponponu")
    r.loft("pompom_high", "xy(2240)", [(-75,947),(75,947),(75,1097),(-75,1097)], "xy(2300)", [(-45,977),(45,977),(45,1067),(-45,1067)])
    m = c.part("metal", "far halkaları", "#DDE8F2")
    m.py("lamp_ring", ngon(560, 760, 185, 10), -2090, -1700, True, "Far halkası")
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", ngon(560, 760, 145, 10), -2130, -2050, True, "İri yuvarlak far")
    c.wheels(r=430, w=270, rim_r=270, style="dish", rim_color="#FF4D5A"); studded(c); return c

def wagon():
    c = Car("wagon", "Dağ vagonu"); p = c.part("paint", "boyalı gövde", "#2F9E83")
    c.body(p, [(-2000,350),(-2070,490),(-2070,860),(-1990,960),(-820,1050),(1960,1060),(2050,960),(2060,490),(2010,350)],
        [(-740,-2080),(740,-2080),(870,-1880),(890,-900),(890,1900),(840,2070),(-840,2070),(-890,1900),(-890,-900),(-870,-1880)],
        [(-820,320),(820,320),(900,440),(900,900),(810,1090),(-810,1090),(-900,900),(-900,440)])
    c.cabin(p, (790,-760,1980), 1020, (670,-360,1900), 1600, "Bagaja kadar uzanan kabin")
    c.flares(p, r0=620, r1=565, zc=450, well=508, x1=1015, floor=350)
    p.loft("high_roof", "xy(1590)", rc(665, 380, 1895), "xy(1850)", rc(585, 620, 1865), note="Basamaklı yüksek arka tavan")
    p.box("mirror_cap", 680, 950, -620, -500, 1130, 1250, True, "Yan ayna")
    c.glass(GLASS, [(-630,1120),(630,1120),(560,1540),(-560,1540)],
        [[(-590,1120),(150,1120),(150,1540),(-300,1540)], [(240,1120),(980,1120),(980,1540),(240,1540)], [(1070,1120),(1860,1120),(1820,1540),(1070,1540)]])
    g = c.part("alpine", "tavan camları", ICE)
    g.px("alpine_window", [(780,1670),(1700,1670),(1700,1770),(860,1770)], 560, 650, True, "Yan tavan camı")
    g.box("alpine_front", -400, 400, 430, 620, 1650, 1755, note="Ön tavan camı")
    w = c.part("wood", "ahşap paneller", "#B9824F")
    w.px("panel", [(-660,560),(640,560),(640,900),(-660,900)], 880, 912, True, "Ahşap kapı paneli")
    w.box("tail_panel", -560, 560, 2030, 2075, 620, 960, note="Ahşap bagaj kapağı")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("grille", -400, 400, -2095, -1950, 580, 800, note="Izgara")
    t.box("panel_rib", 900, 925, -30, 10, 560, 900, True, "Panel çıtası")
    t.box("sill", 800, 965, -650, 650, 270, 400, True, "Yan eşik")
    t.box("rack_rail", 520, 570, -280, 1840, 1930, 1975, True, "Portbagaj rayı")
    for y, z in ((-240, 1580), (560, 1800), (1700, 1830)): t.box("rack_leg", 520, 570, y, y+60, z, 1940, True)
    for y in (-240, 760, 1700): t.box("rack_bar", -570, 570, y, y+60, 1935, 1975)
    s = c.part("ski", "kayaklar ve stoplar", "#FF4D5A")
    for x in (200, 360): s.px("ski", [(-560,1980),(-700,2060),(-690,2095),(-540,2020),(1960,2020),(1960,1980)], x, x+100, note="Tavanda kayaklar" if x == 200 else "")
    s.box("tail", 640, 820, 1960, 2080, 640, 940, True, "Dik stop")
    k = c.part("box", "tavan kutusu", SNOW)
    k.loft("roof_box", "xy(1975)", [(-500,-250),(60,-250),(60,1700),(-500,1700)], "xy(2190)", [(-440,40),(0,40),(0,1600),(-440,1600)], note="Tavan kutusu")
    m = c.part("metal", "krom tamponlar", "#C9D1DB")
    m.pz("front_bumper", [(-760,-2180),(760,-2180),(920,-2010),(920,-1880),(-920,-1880),(-920,-2010)], 340, 480, note="Ön tampon")
    m.pz("rear_bumper", [(-920,1880),(920,1880),(920,2010),(780,2170),(-780,2170),(-920,2010)], 340, 480, note="Arka tampon")
    l = c.part("lamps", "farlar", LAMP)
    l.py("headlamp", ngon(600, 700, 115), -2110, -1900, True, "Yuvarlak far")
    l.py("fog", ngon(300, 540, 70), -2130, -1950, True, "Sis farı")
    c.wheels(r=440, w=270, rim_r=280, spokes=8, rim_color="#E3C9A4"); return c

def plow():
    c = Car("plow", "Kar küreme aracı"); p = c.part("paint", "boyalı gövde", "#FF8A1F")
    c.body(p, [(-1860,400),(-1920,520),(-1920,1020),(-1840,1090),(2010,1090),(2060,980),(2060,520),(2010,400)],
        [(-820,-1930),(820,-1930),(890,-1820),(890,2070),(-890,2070),(-890,-1820)],
        [(-820,370),(820,370),(900,480),(900,1110),(-900,1110),(-900,480)])
    c.cabin(p, (840,-1850,90), 1060, (750,-1600,30), 2020, "Dik ve yüksek kamyon kabini")
    c.flares(p, r0=600, r1=555, zc=460, well=512, x1=1020, floor=380)
    p.box("visor", -700, 700, -1790, -1560, 1930, 2010, note="Güneşlik")
    p.box("mirror_cap", 800, 1060, -1705, -1595, 1330, 1640, True, "Kamyon aynası")
    c.glass(GLASS, [(-730,1220),(730,1220),(670,1850),(-670,1850)], [[(-1630,1220),(-150,1220),(-150,1850),(-1500,1850)]])
    b = c.part("blade", "kar bıçağı", "#2C7DA0")
    b.px("blade", [(-2400,130),(-2330,300),(-2320,540),(-2360,760),(-2450,930),(-2400,950),(-2290,780),(-2240,540),(-2255,290),(-2330,110)], -1090, 1090, note="Kavisli bıçak")
    s = c.part("snow", "tuz yığını ve bıçak bandı", SNOW)
    s.loft("salt", "xy(1690)", rc(790, 260, 1930), "xy(1900)", rc(420, 640, 1540), note="Haznedeki tuz")
    s.box("side_band", 885, 912, -640, 640, 760, 860, True, "Yan şerit")
    for x in (-60, 340, 740): s.px("blade_mark", [(-2340,520),(-2368,756),(-2300,756),(-2280,520)], x, x+180, note="Bıçak işaretleri" if x == -60 else "")
    for x in (-460, -860): s.px("blade_mark", [(-2340,520),(-2368,756),(-2300,756),(-2280,520)], x, x+180)
    h = c.part("hopper", "tuz haznesi", "#C9D1DB")
    h.loft("hopper", "xy(1080)", rc(600, 420, 1770), "xy(1700)", rc(860, 180, 2010), note="Yukarı genişleyen hazne")
    h.box("hopper_lip", -900, 900, 140, 2050, 1690, 1740, note="Hazne kenarı")
    t = c.part("trim", "siyah parçalar", TRIM)
    t.box("grille", -520, 520, -1945, -1850, 760, 980, note="Izgara")
    t.box("front_bumper", -900, 900, -1990, -1850, 400, 600, note="Ön tampon")
    t.box("blade_arm", 380, 480, -2290, -1900, 400, 500, True, "Bıçak kolu")
    t.box("blade_beam", -560, 560, -2290, -2200, 460, 620, note="Bıçak traversi")
    t.box("sill", 800, 980, -680, 680, 300, 440, True, "Basamak")
    t.box("rear_bumper", -860, 860, 2000, 2110, 400, 560, note="Arka tampon")
    t.pz("stack", ngon(780, 160, 70), 1080, 2250, note="Dik egzoz")
    t.box("beacon_base", -480, 480, -1200, -960, 2010, 2060, note="Tepe lambası tabanı")
    a = c.part("beacon", "uyarı ışıkları", "#FFC23D")
    a.loft("beacon", "xy(2060)", [(200,-1180),(440,-1180),(440,-980),(200,-980)], "xy(2210)", [(240,-1145),(400,-1145),(400,-1015),(240,-1015)], True, "Turuncu uyarı ışığı")
    r = c.part("tails", "stoplar ve bıçak bayrakları", TAIL)
    r.box("tail", 640, 840, 1980, 2085, 700, 900, True, "Stop lambası")
    r.box("flag_pole", 1030, 1060, -2420, -2390, 900, 1280, True, "Bıçak ucu işareti")
    l = c.part("lamps", "farlar", LAMP)
    l.box("headlamp", 580, 800, -1945, -1850, 780, 950, True, "Kare far")
    l.py("roof_lamp", ngon(560, 2110, 85), -1640, -1540, True, "Tavan projektörü")
    t.box("roof_lamp_foot", 520, 600, -1590, -1500, 1990, 2060, True)
    c.wheels(r=450, w=300, rim_r=265, spokes=6, rim_color="#FFC23D"); return c

ALL = [rally, pickup, bubble, wagon, plow]
if __name__ == "__main__":
    d = sys.argv[1]; cs = [f() for f in ALL]
    for c in cs: c.write(d)
    L = ["partdown 2", 'assembly "Kar araçları" {'] + [f'  use {c.key} = assembly("{c.key}.asm")' for c in cs] + [""]
    for i, c in enumerate(cs):
        x = (0, -2700, 2700, -5400, 5400)[i]
        if i: L.append(f"  joint {c.key}_place = fixed({cs[0].key}.paint.base, {c.key}.paint.base, same_way: true, offset_a: place(origin: [{x}, 0, 0], z: [0, 0, 1], x: [1, 0, 0]))")
    open(os.path.join(d, "main.asm.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L + ["}", ""]))
