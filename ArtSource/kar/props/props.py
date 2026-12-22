import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import propkit
from propkit import *
SNOW, SHADE, ICE, DEEP, BLUE, RED = "#E8F4FF", "#C9DCE8", "#B7E3FF", "#7CC3EC", "#2C7DA0", "#FF4D5A"
WOOD, PLANK, STONE, STEEL, LIT, COAL = "#8A5A3C", "#B07A4E", "#7F8FA3", "#5F7488", "#FFD98A", "#3A3F4A"

def scaled(unit, r, cx=0, cy=0):
    """Birim çokgen 3, yarıçap 2 basamak: çarpım 5 basamakta tam kalır, kenarlar tam paralel olur ve yüzler bükülmez (az üçgen)."""
    r = round(r, 2); return [(cx+r*round(x, 3), cy+r*round(y, 3)) for x, y in unit]
def ngon(r, n=8, cx=0, cy=0, ph=0.5): return scaled([(math.cos(2*math.pi*(i+ph)/n), math.sin(2*math.pi*(i+ph)/n)) for i in range(n)], r, cx, cy)
propkit.ngon = ngon   # cyl ve cone da aynı tam sayılı çokgeni kullansın
def star(r, n=7, k=.74): return scaled([((1 if i % 2 else k)*math.cos(math.pi*i/n), (1 if i % 2 else k)*math.sin(math.pi*i/n)) for i in range(2*n)], r)
def ball(p, r, z, h, k=8, note=""):
    """Üç halkalı top: açılan, düz ve daralan yarı."""
    a, b = z+h*.3, z+h*.66
    p.cone("low", r*.66, z, r, a, k, note=note); p.cyl("middle", r, a, b, k); p.cone("high", r, b, r*.6, z+h, k)
def crystal(p, n, cx, cy, r, h, lean=(0, 0), k=6, waist=.8, tip=.18, ph=.5, note=""):
    """Eğik buz kristali: aynı çokgen küçülüp kaydığı için yüzler düz kalır."""
    x, y = cx+lean[0]*.68, cy+lean[1]*.68
    a, b, c = ngon(r, k, cx, cy, ph), ngon(r*waist, k, x, y, ph), ngon(r*tip, k, cx+lean[0], cy+lean[1], ph)
    p.loft(n, "xy(0)", a, f"xy({h*.68:g})", b, note=note); p.loft(n+"_tip", f"xy({h*.68:g})", b, f"xy({h:g})", c)

def pine():
    c = Prop("pine", "Karlı çam", SMALL)
    t = c.part("trunk", "gövde", WOOD); t.cone("trunk", 330, 0, 240, 1500, 6, note="Gövde")
    tiers = (("low", "#2F7F79", 1200, 4000, 2300, 800, 2150), ("mid", "#38918A", 3300, 5900, 1800, 550, 4150), ("top", "#43A399", 5200, 8000, 1300, 90, 6000))
    for n, col, z0, z1, r0, r1, _ in tiers: c.part("boughs_"+n, "dal katı", col).loft("boughs", f"xy({z0})", star(r0), f"xy({z1})", star(r1), note="Yıldız kesitli dal katı")
    s = c.part("snow", "dallardaki kar", SNOW)
    for i, (n, col, z0, z1, r0, r1, z) in enumerate(tiers):
        r = r0+(r1-r0)*(z-z0)/(z1-z0)
        s.loft("snow", f"xy({z})", star(r+130), f"xy({z1+80})", star(r1+70), note="Dalların üstüne oturan kar" if i == 0 else "")
    g = c.part("drift", "dipteki kar", SHADE); g.cone("drift", 1150, 0, 600, 330, 7, note="Dip karı")
    return c

def icerock():
    c = Prop("icerock", "Buz kayası", SMALL)
    crystal(c.part("main", "ana kristal", ICE), "crystal", 0, 150, 1050, 3700, (250, 100), note="Ana kristal")
    crystal(c.part("left", "sol kristal", DEEP), "crystal", -1050, -100, 750, 2400, (-450, -150), 5, note="Sola yatan kristal")
    crystal(c.part("right", "sağ kristal", "#5AAEDC"), "crystal", 1050, -250, 680, 1900, (450, -250), 5, ph=0, note="Sağa yatan kristal")
    crystal(c.part("front", "ön kristal", "#D6F0FF"), "crystal", -150, -950, 480, 1250, (-100, -250), 5, ph=.2, note="Öndeki küçük kristal")
    s = c.part("drift", "çevredeki kar", SNOW); s.cone("drift", 2050, 0, 1450, 420, 9, note="Kristallerin dibindeki kar")
    return c

def chalet():
    c = Prop("chalet", "Dağ evi", BIG)
    roof = lambda x, z: z-.83*abs(x)
    b = c.part("body", "ahşap gövde", PLANK)
    b.py("house", [(-3800, 0), (3800, 0), (3800, roof(3800, 6900)), (0, 6900), (-3800, roof(3800, 6900))], -3300, 3300, note="Beşik çatılı gövde")
    t = c.part("timber", "koyu ahşap", WOOD)
    chev = lambda x, top, th: [(-x, roof(x, top)-th), (0, top-th), (x, roof(x, top)-th), (x, roof(x, top)), (0, top), (-x, roof(x, top))]
    t.py("roof", chev(4800, 7250, 420), -4350, 4350, note="Geniş saçaklı çatı")
    t.box("beam", -3920, 3920, -3420, 3420, 3150, 3400, note="Kat kirişi")
    t.box("deck", -2700, 2700, -4300, -3300, 3400, 3560, note="Balkon döşemesi")
    t.box("rail", -2700, 2700, -4300, -4170, 4330, 4470, note="Korkuluk")
    for i in range(7): t.box("baluster", -2690+i*873, -2690+i*873+140, -4290, -4180, 3560, 4330, note="Korkuluk dikmesi" if i == 0 else "")
    t.box("deck_post", -2650, -2430, -4270, -4050, 0, 3400, True, "Balkon ayağı")
    n = c.part("snow", "çatıdaki kar", SNOW)
    n.py("roof_snow", chev(5000, 7640, 420), -4150, 4150, note="Çatıyı örten kalın kar")
    n.taper("chimney_snow", (2000, 3100, 900, 2000), 8000, (2200, 2900, 1100, 1800), 8300, "Bacadaki kar")
    n.box("rail_snow", -2600, 2600, -4330, -4140, 4470, 4600, note="Korkuluktaki kar")
    s = c.part("stone", "taş kaide ve baca", STONE)
    s.box("plinth", -4000, 4000, -3500, 3500, 0, 800, note="Taş kaide")
    s.box("chimney", 2100, 3000, 1000, 1900, 4400, 8000, note="Baca")
    s.box("step", -900, 900, -4000, -3400, 0, 560, note="Basamak"); s.box("step", -1100, 1100, -4500, -3400, 0, 400)
    f = c.bars("frames", "pencere çerçeveleri", SNOW, (-2400, 2400), (1350,), 1500, 1550, -3345, 3345)
    f.py("loft_frame", [(-1350, 4150), (1350, 4150), (1350, 5300), (0, 6250), (-1350, 5300)], -3345, 3345, note="Çatı katı penceresinin çerçevesi")
    p = c.bars("panes", "ışıklı pencereler", LIT, (-2400, 2400), (1470,), 1260, 1310, -3390, 3390)
    p.py("loft_window", [(-1200, 4280), (-80, 4280), (-80, 5980), (-1200, 5210)], -3390, 3390, True, "Çatı katı penceresi")
    c.bars("panes_side", "yan pencereler", LIT, (-1700, 1700), (1400,), 1300, 1200, -3860, 3860, "x")
    h = c.part("shutters", "panjurlar", BLUE)
    for x in (-3450, -1650, 1350, 3150): h.box("shutter", x, x+300, -3400, -3200, 1350, 2900, note="Panjur" if x == -3450 else "")
    d = c.part("door", "kapı", RED); d.box("door", -700, 700, -3450, -3200, 560, 2900, note="Kırmızı kapı")
    k = c.part("logs", "odun yığını", WOOD)
    for i, (x, z) in enumerate(((4250, 480), (4680, 480), (4465, 860))): k.py("log", ngon(205, 6, x, z), -1700, 500, note="Odun" if i == 0 else "")
    g = c.part("drift", "evin çevresindeki kar", SHADE); g.taper("drift", (-5100, 5100, -4700, 4400), 0, (-4400, 4400, -4000, 3800), 300, "Evin dibinde biriken kar")
    return c

def snowman():
    c = Prop("snowman", "Kardan adam", SMALL)
    ball(c.part("belly", "alt top", SNOW), 850, 0, 1350, note="Alt top")
    ball(c.part("chest", "orta top", "#F4FAFF"), 620, 1200, 980, note="Orta top")
    ball(c.part("head", "baş", SNOW), 440, 2130, 740, note="Baş")
    k = c.part("coal", "kömür düğme ve gözler", COAL)
    k.box("eye", 90, 200, -460, -380, 2530, 2650, True, "Göz")
    for z in (1520, 1800): k.box("button", -55, 55, -620, -540, z, z+110, note="Düğme" if z == 1520 else "")
    n = c.part("nose", "havuç burun", "#FF9A3D"); n.loft("nose", "xz(380)", ngon(85, 5, 0, 2440), "xz(820)", ngon(14, 5, 0, 2440), note="Havuç")
    s = c.part("scarf", "atkı", RED)
    s.cyl("scarf", 500, 2050, 2230, 8, note="Atkı"); s.box("tail", 170, 390, -680, -420, 1500, 2130, note="Atkının sarkan ucu")
    h = c.part("hat", "şapka", BLUE)
    h.cyl("brim", 520, 2800, 2880, 8, note="Şapka siperi"); h.cone("crown", 330, 2880, 380, 3350, 8, note="Şapka tepesi")
    a = c.part("arms", "dal kollar", WOOD); a.py("arm", [(480, 1700), (1250, 2150), (1210, 2230), (440, 1800)], -45, 45, True, "Dal kol")
    return c

def pylon():
    c = Prop("pylon", "Teleferik direği", BIG)
    m = c.part("mast", "direk", STEEL, steel=True)
    m.cone("mast", 620, 0, 340, 11200, 8, note="Yukarı daralan direk")
    m.py("arm", [(-3500, 10750), (-500, 10250), (500, 10250), (3500, 10750), (3500, 11050), (-3500, 11050)], -260, 260, note="Üst kol")
    m.box("ladder", 200, 270, -1000, -920, 700, 9800, True, "Merdiven kenarı")
    for i in range(9): m.box("rung", -200, 200, -990, -930, 1100+i*1000, 1170+i*1000, note="Basamak" if i == 0 else "")
    for z in (1600, 5600, 9400): m.box("ladder_tie", -60, 60, -960, -300, z, z+90, note="Merdiven bağlantısı" if z == 1600 else "")
    f = c.part("foot", "beton ayak", STONE); f.taper("foot", (-1250, 1250, -1250, 1250), 0, (-900, 900, -900, 900), 1000, "Beton ayak")
    r = c.part("bands", "kırmızı kuşaklar", RED)
    R = lambda z: 620-280*z/11200+25
    for z in (3000, 7000): r.cone("band", R(z), z, R(z+900), z+900, 8, note="Uyarı kuşağı" if z == 3000 else "")
    b = c.part("beams", "makara kirişleri", BLUE)
    b.box("beam", 3090, 3310, -1500, 1500, 11050, 11300, True, "Makaraları taşıyan kiriş")
    b.box("hanger", 3440, 3560, -90, 90, 9050, 11700, note="Kabinin askısı"); b.box("hook", 3150, 3560, -90, 90, 11620, 11780, note="Askının halata tutunan ucu")
    w = c.part("wheels", "makaralar", COAL)
    for y in (-1100, 0, 1100): w.px("wheel", ngon(270, 8, y, 11350), 3330, 3425, True, "Halat makarası" if y < 0 else "")
    k = c.part("cabin", "kabin", RED)
    k.taper("cabin_low", (2700, 4300, -900, 900), 6600, (2450, 4550, -1150, 1150), 7500, "Kabinin alt yarısı")
    k.taper("cabin_top", (2500, 4500, -1100, 1100), 8650, (2850, 4150, -750, 750), 9050, "Kabin tavanı")
    g = c.part("glass", "kabin camı", "#BFE9FF"); g.taper("glass", (2520, 4480, -1080, 1080), 7500, (2580, 4420, -1020, 1020), 8650, "Çepeçevre cam")
    p = c.part("posts", "kabin köşe dikmeleri", SNOW)
    for x in (2490, 4330):
        for y in (-1110, 930): p.box("post", x, x+180, y, y+180, 7480, 8670, note="Köşe dikmesi" if x < 3000 and y < 0 else "")
    s = c.part("snow", "kar", SNOW)
    s.taper("cabin_snow", (2780, 4220, -820, 820), 9000, (3000, 4000, -600, 600), 9280, "Kabinin üstündeki kar")
    s.box("arm_snow", -2950, 2950, -230, 230, 11050, 11210, note="Koldaki kar"); s.cone("cap", 400, 11200, 180, 11500, 8, note="Direğin tepesindeki kar")
    s.taper("drift", (-1800, 1800, -1800, 1800), 0, (-1150, 1150, -1150, 1150), 420, "Ayağın dibindeki kar")
    return c

def snowpile():
    c = Prop("snowpile", "Kar yığını", SMALL)
    for n, col, x, y, r, h, k in (("big", SNOW, -250, 150, 1500, 1350, 9), ("right", "#F4FAFF", 1050, -100, 1000, 850, 8), ("front", SHADE, -500, -850, 850, 560, 7)):
        p = c.part("heap_"+n, "kar tümseği", col)
        p.cone("low", r, 0, r*.74, h*.62, k, x, y, "Tümseğin eteği"); p.cone("high", r*.74, h*.62, r*.3, h, k, x, y, "Tümseğin tepesi")
    m = c.part("marker", "kar çubuğu", "#F4F6FA", steel=True); m.cyl("pole", 60, 0, 2700, 6, 900, 750, "Yol kenarını gösteren çubuk")
    r = c.part("bands", "kırmızı bantlar", RED)
    for z in (1300, 1900, 2500): r.cyl("band", 78, z, z+260, 6, 900, 750, "Bant" if z == 1300 else "")
    return c

def fence():
    c = Prop("fence", "Karlı çit", SMALL)
    p = c.part("posts", "kazıklar", WOOD); n = c.part("snow", "kar", SNOW); r = c.part("rails", "çit tahtaları", PLANK)
    for i, x in enumerate((-1500, 0, 1500)):
        p.box("post", x-110, x+110, -110, 110, 0, 1350, note="Kazık" if i == 0 else "")
        n.taper("post_cap", (x-165, x+165, -165, 165), 1330, (x-90, x+90, -90, 90), 1500, "Kazığın kar şapkası" if i == 0 else "")
    for i, z in enumerate((520, 980)):
        r.box("rail", -2000, 2000, -180, -100, z, z+190, note="Boydan boya tahta" if i == 0 else "")
        for x0, x1 in ((-1960, -1650), (-1330, -170), (170, 1330), (1650, 1960)): n.box("rail_snow", x0, x1, -205, -85, z+180, z+260, note="Tahtanın üstündeki kar" if i == 0 and x0 == -1960 else "")
    d = c.part("drift", "dipteki kar", SHADE); d.px("drift", [(-520, 0), (480, 0), (200, 260), (-150, 330)], -2000, 2000, note="Çit boyunca kar")
    return c

def icearch():
    c = Prop("icearch", "Buz kemeri", BIG)
    IN, OUT, Z = (7000, 3800), (8500, 5300), 3200   # iç açıklık 14 m, tepe altı 7 m: dört şerit geçer
    e = lambda q, a, k=1: (q[0]*k*math.cos(math.radians(a)), Z+q[1]*k*math.sin(math.radians(a)))
    leg = lambda s, z0, z1: [(s*7000, z0), (s*8500, z0), (s*8500, z1), (s*7000, z1)][::s]
    blocks = [leg(1, 0, 1600), leg(1, 1600, 3200)]+[[e(IN, a), e(OUT, a), e(OUT, a+20), e(IN, a+20)] for a in range(0, 180, 20)]+[leg(-1, 1600, 3200), leg(-1, 0, 1600)]
    dark, light = c.part("blocks_dark", "koyu buz blokları", DEEP), c.part("blocks_light", "açık buz blokları", ICE)
    for i, q in enumerate(blocks): (light if i % 2 else dark).py("block", q, *((-900, 900) if i % 2 else (-1050, 1050)), note="Buz bloğu" if i < 2 else "")
    s = c.part("snow", "kar", SNOW)
    A = (40, 60, 80, 100, 120, 140); th = (1.015, 1.055, 1.075, 1.075, 1.055, 1.015)
    s.py("crest", [e(OUT, a, k) for a, k in zip(A, th)]+[e(OUT, a, .985) for a in A[::-1]], -1250, 1250, note="Kemerin sırtındaki kar")
    s.taper("drift", (6700, 9300, -1900, 1900), 0, (6900, 8700, -1300, 1300), 750, "Ayaktaki kar"); s.taper("drift", (-9300, -6700, -1900, 1900), 0, (-8700, -6900, -1300, 1300), 750)
    i = c.part("icicles", "buz sarkıtları", "#D6F0FF")
    for a, y, h in ((42, -500, 800), (57, 450, 1100), (73, -350, 700), (88, 400, 1200), (104, -450, 900), (121, 300, 1150), (137, -400, 750)):
        x, z = e(IN, a); q = lambda r: box2(x-r, x+r, y-r, y+r)
        i.loft("icicle", f"xy({z-h:g})", q(22), f"xy({z+250:g})", q(190), note="Sarkıt" if a == 42 else "")
    k = c.part("crystals", "ayak kristalleri", "#5AAEDC")
    for sx in (1, -1): crystal(k, "crystal", sx*9150, -700, 620, 2900, (sx*350, -150), 5, ph=0 if sx > 0 else .5, note="Ayağın yanındaki kristal" if sx > 0 else "")
    f = c.part("pennants", "kırmızı flamalar", RED); f.py("pennant", [(7350, 4300), (7350, 1900), (7750, 2300), (8150, 1900), (8150, 4300)], -1130, 1130, True, "Kırlangıç kuyruklu flama")
    w = c.part("flake", "kar tanesi", "#FFFFFF")
    for a in (90, 30, 150):
        u, v = math.cos(math.radians(a)), math.sin(math.radians(a)); L, W = 620, 85
        w.py("arm", [(-u*L+v*W, 7750-v*L-u*W), (u*L+v*W, 7750+v*L-u*W), (u*L-v*W, 7750+v*L+u*W), (-u*L-v*W, 7750-v*L+u*W)], -1120, 1120, note="Altı kollu kar tanesi" if a == 90 else "")
    return c

ALL = [pine, icerock, chalet, snowman, pylon, snowpile, fence, icearch]
PLACES = {"chalet": (0, 0), "pine": (-9000, 0), "pylon": (11000, 0), "icearch": (26500, 0),
          "icerock": (-9000, -11000), "snowman": (-3500, -11000), "snowpile": (1500, -11000), "fence": (7000, -11000)}
if __name__ == "__main__": main(ALL, "Kar çevresi", PLACES)
