"""Kar çevresi: 1 simge, 6 büyük, 7 orta, 5 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Yüksek dağda kış etabı: buzul buzu, beton, galvaniz çelik, koyu ahşap, koyu kaya. Kar beyazı büyük yüzeylerde, kırmızı ve sarı yalnız uyarı ve yarış donanımında."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
SNOW, SHADE, ICE, ICE2, ICE3, MID, DEEP, BAND = "#EDF3F9", "#C9D8E5", "#A9D3E8", "#8DBFDA", "#74ACCB", "#5394BA", "#1F5E8A", "#7E95A6"
RED, WHITE, NAVY, YELLOW, AMBER, LAMP = "#C8202F", "#F4F6F8", "#1D3557", "#FFC928", "#FF9A24", "#FFF1BD"
ROCK, ROCK2, ROCK3, CONC, CONC2, STEEL, STEEL2, BLACK, GLASS, WOOD, WOOD2, RUST, TEAL, PINE, PINE2 = "#727981", "#565D66", "#8A9199", "#B9BEC2", "#959BA0", "#98A3AE", "#56616D", "#22262D", "#27435E", "#6B4A35", "#4B3427", "#7A5442", "#2F5F78", "#2B5748", "#1F4438"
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
def steps(z, *cut):
    """Dik yüzlü, basamak basamak geri çekilen uçurum katları."""
    L = [(0,1,0,0)]; k = 1; b = 0
    for i, c in enumerate(cut): L += [(c,k-.03,0,b)]; k -= .15; b += 260; L += [(c+240,k,60*(i%2),b)]
    return L+[(z,k-.05,60,b+60)]
def chevrons(p, x, z, k, step, h, w, y0, y1, note="Yön oku"):
    for i in range(k): o = x+i*step; p.py("chevron", ccw([(o,z),(o+w,z),(o+w+h*.45,z+h/2),(o+w,z+h),(o,z+h),(o+h*.45,z+h/2)]), y0, y1, note=note if i == 0 else "")
QUADS = ([(-10,-7),(8,-10),(10,6),(-7,9)], [(-8,-10),(10,-6),(7,10),(-10,5)], [(-10,-9),(6,-8),(10,9),(-6,8)])
def shard(p, n, x, y, w, d, levels, s=0, note=""):
    """Köşeli buz kütlesi: levels = [(z, ölçek, dx, dy)]; dört köşeli, keskin kenarlı."""
    q = lambda k, dx, dy: [(round(x+dx+a*w/20*k, 2), round(y+dy+b*d/20*k, 2)) for a, b in QUADS[s % 3]]
    for i, ((z0, k0, a0, b0), (z1, k1, a1, b1)) in enumerate(zip(levels, levels[1:])): p.loft(n, f"xy({z0:g})", q(k0, a0, b0), f"xy({z1:g})", q(k1, a1, b1), note=note if i == 0 else "")
def blk(p, n, x, y, w, d, h, s=0, k=.9, z=0, note=""):
    """Kırık, köşeli blok; tepesi yana kayık."""
    shard(p, n, x, y, w, d, [(z,1,0,0),(z+h*.7,k,w*.04*(s % 3-1),0),(z+h,k*.55,w*.12*(s % 3-1),d*.1)], s, note)
def icicle(p, x, y, z, r, h, note=""): p.loft("icicle", f"xy({z-h:g})", ngon(r*.12, 4, x, y), f"xy({z:g})", ngon(r, 4, x, y), note=note)
def drift(p, x0, x1, y0, y1, h, k=.72, z=0, note=""):
    cx, cy, a, b = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2*k, (y1-y0)/2*k; p.taper("drift", (x0,x1,y0,y1), z, (cx-a,cx+a,cy-b,cy+b), z+h, note)
def blob(p, n, x, y, w, d, h, s=0, z=0, note=""): crag(p, n, x, y, w, d, [(z,1,0,0),(z+h*.5,.78,w*.05,d*.03),(z+h,.4,w*.13,d*.08)], s, note)

def glacier():
    c = Prop("glacier", "Buzul duvarı", HERO, "break")   # simge: öndeki dev dilim olayda yola kopar
    h0 = c.part("heart", "derin mavi iç buz", DEEP); h0.box("heart", -13600, 13600, -900, 4600, 0, 5600, note="Yarıklardan görünen derin buz"); h0.box("heart_high", -10800, 10600, 2100, 5000, 5500, 12500)
    b = c.part("bands", "kirli buz katmanları", BAND); m = c.part("snow", "kar örtüsü", SNOW)
    def slab(p, n, x0, x1, y, dy, h, back, note="", lean=170, ice=None):
        """Dik yüzlü buzul dilimi: yan görünüş x boyunca dy kayar; ön yüzler eğik ama düz kalır."""
        f = lambda z: y-lean*z/(h*.58) if z < h*.58 else y+260+lean*(z-h*.58)/h
        prof = [(y,0),(f(h*.579),h*.58),(y+260,h*.6),(f(h),h),(y+1500,h+650),(back,h+900),(back,0)]; sh = lambda q: [(a+dy, z) for a, z in q]
        L = lambda t, nm, q, a, b_, nt="": t.loft(nm, f"yz({a:g})", ccw(q), f"yz({b_:g})", ccw(sh(q)), note=nt)
        L(p, n, prof, x0, x1, note)
        L(m if ice is None else ice, "snow_cap", [(f(h)-130,h-60),(f(h)-160,h+430),(y+1300,h+1150),(back-100,h+1380),(back-100,h+850),(y+1500,h+600),(f(h)+200,h-20)], x0+40, x1-40, "Üstteki kalın kar" if x0 < -13000 else "")
        return f
    def band(f, x0, x1, dy, z, t): q = [(f(z)-90,z),(f(z)+220,z),(f(z+t)+220,z+t),(f(z+t)-90,z+t)]; b.loft("dirty_band", f"yz({x0-25:g})", ccw(q), f"yz({x1+25:g})", ccw([(a+dy, w) for a, w in q]), note="Taş ve toz taşıyan koyu katman" if x0 < -13000 else "")
    C = (ICE2, ICE, ICE3, ICE2, ICE, ICE3, ICE2)
    for i, (x0, x1, y, dy, h) in enumerate(((-14200,-10700,900,-700,9800),(-10400,-6300,600,700,14300),(-6000,-1300,1500,-800,18600),(-950,3700,500,600,20300),(4000,7900,1400,-700,16800),(8200,11400,500,800,12700),(11650,14200,1300,-500,8300))):
        q = c.part("serac_%d" % i, "buzul dilimi", C[i]); f = slab(q, "serac", x0, x1, y, dy, h, 5200, "Dik yüzlü buzul dilimi"); band(f, x0, x1, dy, h*.34, 420)
        if h > 14000: band(f, x0, x1, dy, h*.8, 300)
    for i, (x0, x1, y, dy, h) in enumerate(((-13700,-10100,-2700,600,5600),(-9800,-6600,-3500,-500,8300),(-6350,-3500,-2900,700,6700),(3700,7000,-3300,-600,8900),(7300,10300,-2800,700,6200),(10500,13500,-2300,-400,4300))):
        q = c.part("front_%d" % i, "ön buz dilimi", C[(i*2+1) % 7]); f = slab(q, "front_serac", x0, x1, y, dy, h, 1500, "Öndeki alçak dilim", 120); band(f, x0, x1, dy, h*.3, 330)
    # kopan dilim: alt kısmı erimiş, öne eğik; olayda yola devrilir
    p = c.part("calve", "kopan buz dilimi", "#BFE0F0"); v = c.part("calve_snow", "dilimin karı", SNOW); f = slab(p, "calving_slab", -3150, 3350, -3900, 500, 12900, -900, "Öne eğilmiş, kopmak üzere olan dilim", 420, v); u = c.part("calve_blue", "dilimin mavi yarığı", DEEP)
    u.py("blue_crack", ccw([(-1700,900),(-1350,900),(-300,4700),(500,6900),(300,7100),(-620,4900)]), -4420, -3300, note="Dilimi bölen mavi yarık"); c.move("calving", ["calve", "calve_blue", "calve_snow"], "hinge", (100, -3900, 0), (1, 0, 0), 64, 1, "event")
    r = c.part("rubble", "dökülmüş buz blokları", ICE2); t = c.part("rubble_blue", "mavi buz blokları", MID)
    for i, (x, y, w, h) in enumerate(((-11300,-4100,2600,1900),(-8900,-5200,1700,1200),(-4300,-5100,2100,1700),(4300,-5300,2100,1500),(9300,-4400,2700,2100),(12200,-3600,2000,1400),(-2300,-6300,1100,800),(6400,-6000,1300,900))): blk(t if i % 3 == 1 else r, "ice_block", x, y, w, w*.8, h, i, .86, note="Kopmuş buz bloğu" if i < 2 else "")
    d = c.part("toe", "etekte biriken kar", SHADE); d.taper("snow_toe", (-14700,14700,-6900,5400), 0, (-14200,14200,-5200,5200), 620, "Etekte biriken kar")
    # izleme direği
    g = c.part("mast", "izleme direği", YELLOW, steel=True); g.cyl("survey_mast", 90, 300, 6200, 6, -12600, -4600, "Buzul izleme direği"); g.box("mast_box", -13000, -12200, -4900, -4300, 2600, 3600, note="Ölçüm kutusu"); o = c.part("mast_panel", "güneş paneli", GLASS); o.px("solar", ccw([(-5300,4300),(-5220,4260),(-4560,5160),(-4640,5200)]), -13200, -12000, note="Güneş paneli")
    e = c.part("beacon", "ikaz ışığı", AMBER); e.cyl("beacon", 190, 6150, 6560, 6, -12600, -4600, "Yanıp sönen ikaz ışığı"); c.move("beacon", ["beacon"], "pulse", (-12600, -4600, 6350), (0, 0, 1), .2, 1.2)
    return c

def icearch():
    c = Prop("icearch", "Çelik iskeletli buz kemeri", BIG, "break")   # iç açıklık 14,1 m; sarkıtların altı 6,75 m
    b = c.part("base_blocks", "beton ayaklar", CONC); [b.taper("footing", (*sorted((s*7100, s*9700)), -1700, 1700), 0, (*sorted((s*7400, s*9400)), -1350, 1350), 900, "Beton ayak" if s < 0 else "") for s in (-1, 1)]
    for S, s in (("left", -1), ("right", 1)):
        f = c.part("leg_"+S, "çelik kafes ayak", STEEL2, steel=True)
        for x in (7650, 9050):
            for y in (-1100, 860): f.box("post", *sorted((s*x-120, s*x+120)), y, y+240, 880, 9300, note="Köşe dikmesi" if x < 8000 and y < 0 else "")
        for i in range(3):
            z = 1100+i*2050; o = 1 if i % 2 else -1
            for y in (-1060, 900): bary(f, "leg_brace", (s*(8350-o*640), z), (s*(8350+o*640), z+2000), 170, y, y+160, "Çapraz" if i+y == -1060 else "")
    t = c.part("truss", "üst kafes kiriş", STEEL2, steel=True)
    for y in (-1100, 860): t.box("chord", -9200, 9200, y, y+240, 7480, 7720, note="Alt başlık" if y < 0 else ""); t.box("chord", -9200, 9200, y, y+240, 9060, 9300)
    for i in range(6):
        x0 = -7500+i*2500; o = i % 2
        for y in (-1060, 900): bary(t, "truss_brace", (x0+(0 if o else 2500), 7600), (x0+(2500 if o else 0), 9180), 170, y, y+160)
    i0 = c.part("ice_low", "ayağı saran buz", ICE2); i1 = c.part("ice_high", "köşe buzu", ICE)
    for s in (-1, 1): shard(i0, "ice_sheath", s*8550, -150, 2100, 2700, [(700,1.05,0,0),(3100,.9,0,0),(4700,.5,s*150,200)], 0 if s < 0 else 1, "Ayağı saran donmuş kütle" if s < 0 else ""); shard(i0, "ice_shard", s*9150, -700, 1000, 1300, [(700,1,0,0),(1900,.85,s*60,40),(2500,.3,s*120,100)], 2); shard(i1, "ice_corner", s*8700, 0, 1900, 2700, [(6100,.35,0,0),(7300,.95,0,0),(9450,.9,0,0)], 2, "Köşede donmuş kütle" if s < 0 else "")
    k = c.part("icicles", "buz sarkıtları", ICE)
    for x, y, h in ((-6800,-900,720),(-5600,-900,560),(-3600,850,730),(3300,-900,700),(4700,900,600),(6400,-900,730)): icicle(k, x, y, 7500, 190, h, "Sarkıt" if x < -6500 else "")
    d = c.part("board", "etap panosu", BLACK); d.box("board", -4000, 4000, -1330, 1330, 7850, 9650, note="Etap panosu"); e = c.part("board_red", "kırmızı uçlar", RED); [e.py("board_end", ccw([(s*4000,7850),(s*4000,9650),(s*2900,9650),(s*2100,7850)]), -1380, 1380, note="Eğik kırmızı uç" if s < 0 else "") for s in (-1, 1)]
    w = c.part("board_white", "beyaz oklar", WHITE)
    for y0, y1 in ((-1390, -1320), (1320, 1390)): chevrons(w, -1450, 8300, 3, 850, 900, 420, y0, y1, "Yön oku" if y0 < 0 else "")
    n = c.part("snow", "kar", SNOW); n.taper("top_snow", (-9250,9250,-1450,1450), 9290, (-8300,8300,-800,800), 9900, "Kirişin üstündeki kar"); [drift(n, *sorted((s*7060, s*10500)), -2300, 2300, 800, .74, note="Ayaktaki kar" if s < 0 else "") for s in (-1, 1)]
    a = c.part("lamps", "ikaz lambaları", AMBER); [a.box("lamp", *sorted((s*4700, s*5500)), -1240, -1090, 8150, 8650, note="Sarı ikaz lambası" if s < 0 else "") for s in (-1, 1)]; c.move("lamps", ["lamps"], "pulse", (0, -1165, 8400), (0, 1, 0), .05, 1.4)
    return c

def gallery():
    c = Prop("gallery", "Çığ galerisi", BIG, "break")
    f = c.part("slab", "beton taban", CONC2); f.box("slab", -11200, 11200, -4300, 4300, 0, 350, note="Beton taban"); w = c.part("wall", "arka duvar", "#7E868D"); w.box("back_wall", -11000, 11000, 2900, 3800, 340, 8300, note="Arka istinat duvarı"); [w.px("end_wall", ccw([(-600,340),(3000,340),(3000,7700),(-600,6900)]), x, x+600, note="Uç duvar" if x < 0 else "") for x in (-11000, 10400)]
    p = c.part("columns", "eğik kolonlar", CONC)
    for x in (-10700, -7200, -3600, 0, 3600, 7200, 10700): p.px("column", ccw([(-3900,340),(-3100,340),(-2500,6700),(-3300,6700)]), x-330, x+330, note="Eğik kolon" if x < -10000 else "")
    for S, x0, x1 in (("a", -11600, -3900), ("b", -3860, 3860), ("c", 3900, 11600)): c.part("roof_"+S, "çatı plağı", CONC2 if S == "b" else "#A9AFB4").px("roof", ccw([(-4300,6350),(-4300,7150),(4100,9150),(4100,8250)]), x0, x1, note="Çığı üstünden geçiren eğik plak")
    e = c.part("edge", "kırmızı alın", RED); [e.box("edge_mark", x, x+1600, -4380, -4280, 6420, 7080, note="Kırmızı alın bandı" if x < -11000 else "") for x in (-11400, -8000, -4600, -1200, 2200, 5600, 9000)]
    s = c.part("snow", "çatıda kar kütlesi", SNOW); s.px("roof_snow", ccw([(-4300,7130),(-4550,7350),(-4200,7800),(-1500,8750),(4100,10050),(4100,9130)]), -11300, 4200, note="Çatıda biriken kar"); s.px("roof_snow", ccw([(-2600,7540),(-2700,7900),(-600,8850),(4100,9850),(4100,9130)]), 4200, 11300); q = c.part("spill", "dökülen kar", SHADE); blob(q, "spill", 8200, -4300, 5600, 3400, 2300, 1, note="Kenardan dökülmüş kar"); blob(q, "spill", -9300, -4500, 3600, 2400, 1300, 0)
    i = c.part("icicles", "buz sarkıtları", ICE); [icicle(i, x, -4150, 6380, 170, h, "Sarkıt" if x < -9000 else "") for x, h in ((-9900,1300),(-8900,800),(-5600,1500),(-2100,900),(-900,1400),(1700,1100),(4900,1600),(6100,900))]
    l = c.part("lights", "galeri ışıkları", LAMP); [l.box("wall_light", x-900, x+900, 2780, 2910, 5200, 5480, note="Duvar ışığı" if x < -8000 else "") for x in (-9000, -5400, -1800, 1800, 5400, 9000)]; g = c.part("rail", "çelik korkuluk", STEEL, steel=True); g.box("guard_beam", -11000, 11000, -4150, -4020, 900, 1250, note="Korkuluk kirişi")
    return c

def chalet():
    c = Prop("chalet", "Dağ sığınağı", BIG, "break")
    b = c.part("stone", "taş kat", ROCK2); b.taper("stone_floor", (-6400,6400,-3900,3900), 0, (-6100,6100,-3600,3600), 3000, "Kalın taş kat"); q = c.part("quoins", "köşe taşları", ROCK3); [q.box("quoin", *sorted((s*5500, s*6550)), -3950, -3300, z, z+620, note="Köşe taşı" if s < 0 and z < 500 else "") for s in (-1, 1) for z in (200, 1500)]
    u = c.part("upper", "ahşap kat", WOOD); u.box("upper_floor", -6000, 6000, -3400, 3500, 2990, 5500, note="Koyu ahşap kat"); u.px("gable", [(-3400,5490),(3500,5490),(50,8900)], -5900, 5900, note="Kalkan duvar")
    t = c.part("beams", "kirişler", WOOD2); [t.box("post", x-140, x+140, -3530, 3630, 3000, 5500, note="Dikme" if x < -5000 else "") for x in (-5880, -1900, 1900, 5880)]; t.box("band", -6060, 6060, -3560, 3660, 2900, 3200, note="Kat kirişi")
    g = c.part("glass", "camlar", GLASS); [g.box("window", x, x+w, -3490, 3590, 3650, 5050, note="Karşılıklı pencere" if x < -5000 else "") for x, w in ((-5300, 2900), (-1500, 3000), (2400, 2900))]; [g.box("low_window", x, x+1500, -3900, -3500, 1300, 2300, note="Taş katta pencere" if x < 0 else "") for x in (-4800, 3300)]
    r = c.part("roof", "metal çatı", "#39434F"); o = [(-4700,4700),(-4700,4980),(50,9800),(4800,4980),(4800,4700),(50,9480)]; r.px("roof_front", ccw([o[0],o[1],o[2],o[5]]), -6900, 6900, note="Ön çatı yüzü"); r.px("roof_back", ccw([o[2],o[3],o[4],o[5]]), -6900, 6900, note="Arka çatı yüzü")
    Z = lambda y: 9800-1.0147*(50-y); s = c.part("roof_snow", "çatıdaki kar", SNOW)
    for x0, x1, y0, h in ((-6750, -2300, -4850, 420), (-2300, 1500, -3300, 330), (1500, 6750, -4600, 460)): s.px("snow_sheet", ccw([(y0,Z(y0)-60),(y0-60,Z(y0)+h*.6),(-400,Z(-400)+h),(50,9800+h*.85),(50,9700)]), x0, x1, note="Çatıda kar tabakası" if x0 < -6000 else "")
    s.px("snow_back", ccw([(50,9700),(50,10150),(4700,5450),(4700,5000)]), -6750, 6750, note="Arka yüzdeki kar"); d = c.part("door", "kapı", RED); d.box("door", -900, 900, -4000, -3500, 500, 2700, note="Kırmızı çelik kapı");
    p = c.part("steps", "merdiven ve sahanlık", CONC2); p.box("landing", -1500, 1500, -5000, -3600, 0, 480, note="Beton sahanlık"); p.box("step", -1200, 1200, -5500, -4900, 0, 240); h = c.part("chimney", "taş baca", ROCK3); h.box("chimney", 3500, 4700, 700, 1900, 7000, 11200, note="Taş baca"); s.taper("chimney_snow", (3420,4780,620,1980), 11190, (3700,4500,900,1700), 11480, "Bacadaki kar")
    m = c.part("mast", "telsiz direği", STEEL, steel=True); m.cyl("radio_mast", 80, 5000, 13200, 6, -6500, 2600, "Telsiz direği"); [m.box("mast_arm", -7100, -5900, 2565, 2635, z, z+80) for z in (11200, 12200)]; v = c.part("vane", "rüzgâr yönü oku", RED); v.py("vane", [(-7400,12900),(-7400,13300),(-6500,13140),(-5700,13160),(-5700,13060),(-6500,13060)], 2570, 2630, note="Rüzgâr yönü oku"); c.move("vane", ["vane"], "swing", (-6500, 2600, 13100), (0, 0, 1), 38, .22)
    l = c.part("solar", "güneş panelleri", GLASS); l.px("solar", ccw([(-4300,Z(-4300)-20),(-4300,Z(-4300)+120),(-3400,Z(-3400)+120),(-3400,Z(-3400)-20)]), -2100, 1300, note="Çatıda güneş paneli"); n = c.part("drift", "biriken kar", SHADE); drift(n, -8200, -1900, -5400, 5000, 650, .8, note="Duvar dibinde kar"); drift(n, 1900, 8000, -5200, 5000, 900, .78)
    return c

def pylon():
    c = Prop("pylon", "Teleferik direği", BIG, "topple")
    f = c.part("foot", "beton ayak", CONC); f.taper("foot", (-1500,1500,-1500,1500), 0, (-1000,1000,-1000,1000), 1200, "Beton ayak"); m = c.part("mast", "direk", STEEL, steel=True); m.cone("mast", 640, 1190, 360, 12200, 8, note="Yukarı daralan galvaniz direk")
    m.py("arm", [(-3900,12100),(-500,11600),(500,11600),(3900,12100),(3900,12450),(-3900,12450)], -300, 300, note="Üst kol"); r = c.part("bands", "ikaz kuşakları", RED); R = lambda z: 640-280*(z-1190)/11010+22
    for z in (2600, 6200): r.cone("band", R(z), z, R(z+1000), z+1000, 8, note="Kırmızı kuşak" if z < 3000 else "")
    w = c.part("bands_white", "beyaz kuşaklar", WHITE); [w.cone("band", R(z), z, R(z+600), z+600, 8) for z in (3600, 7200)]
    l = c.part("ladder", "merdiven", STEEL2, steel=True); [strut(l, "ladder_side", (x, -900, 1300), (x, -620, 11700), 80, note="Merdiven kirişi" if x < 0 else "") for x in (-260, 260)]; [l.box("rung", -260, 260, -900+280*(z-1300)/10400-30, -900+280*(z-1300)/10400+30, z, z+70, note="Basamak" if z < 2500 else "") for z in range(2100, 11300, 1300)]
    b = c.part("beams", "makara kirişleri", STEEL2, steel=True); [b.box("beam", *sorted((s*3450, s*3800)), -1900, 1900, 12400, 12720, note="Makara kirişi" if s < 0 else "") for s in (-1, 1)]; k = c.part("wheels", "makaralar", BLACK); [k.px("wheel", ngon(300, 8, y, 12880), *sorted((s*3780, s*3920)), note="Halat makarası" if s < 0 and y < 0 else "") for s in (-1, 1) for y in (-1300, 0, 1300)]
    h = c.part("rope", "taşıyıcı halat", BLACK, steel=True); [h.box("rope", s*3850-45, s*3850+45, -5200, 5200, 13160, 13250, note="Halat" if s < 0 else "") for s in (-1, 1)]; d = c.part("deck", "bakım sahanlığı", YELLOW, steel=True); [rail(d, *sorted((s*600, s*3400)), y, 12440, 2, 900, 70, "Korkuluk" if s < 0 and y < 0 else "") for s in (-1, 1) for y in (-270, 270)]
    q = c.part("hanger", "kabin askısı", STEEL2, steel=True); q.box("hanger", 4020, 4170, -110, 110, 9700, 13350, note="Kabinin askısı"); q.box("grip", 3760, 4170, -260, 260, 13230, 13420, note="Halat kıskacı"); q.box("cabin_frame", 2950, 5150, -1060, 1060, 9450, 9720, note="Tavan kirişi")
    a = c.part("cabin", "kabin", NAVY); a.taper("cabin_low", (3050,5050,-1150,1150), 7000, (2800,5300,-1400,1400), 7950, "Kabinin alt yarısı"); a.taper("cabin_top", (2850,5250,-1350,1350), 9080, (3050,5050,-1050,1050), 9480, "Kabin tavanı"); g = c.part("cabin_glass", "kabin camı", GLASS); g.taper("glass", (2840,5260,-1360,1360), 7940, (2890,5210,-1310,1310), 9090, "Çepeçevre koyu cam")
    e = c.part("cabin_red", "kırmızı kuşak", RED); e.taper("cabin_band", (2770,5330,-1430,1430), 7700, (2760,5340,-1440,1440), 7960, "Kırmızı kuşak"); [e.box("corner_post", x-90, x+90, y-90, y+90, 7940, 9100, note="Köşe dikmesi" if x < 3000 and y < 0 else "") for x in (2890, 5210) for y in (-1310, 1310)]
    c.move("cabin", ["hanger", "cabin", "cabin_glass", "cabin_red"], "swing", (4000, 0, 13230), (0, 1, 0), 5, .35)
    n = c.part("snow", "kar", SNOW); n.taper("cap_snow", (-3300,3300,-280,280), 12440, (-2900,2900,-160,160), 12680, "Koldaki kar"); drift(n, -2500, 2500, -2400, 2400, 700, .68, note="Ayağın dibindeki kar"); return c

def bridge():
    c = Prop("bridge", "Buz sarkıtlı köprü", BIG, "break")   # iki ayak arası 15,4 m, sarkıtların altı 6,6 m
    P = c.part("piers", "beton ayaklar", CONC)
    for s in (-1, 1): P.taper("pier", (*sorted((s*7700, s*10700)), -2300, 2300), 0, (*sorted((s*8000, s*10300)), -1900, 1900), 7300, "Beton ayak" if s < 0 else "")
    k = c.part("caps", "ayak başlıkları", CONC2); [k.box("pier_cap", *sorted((s*7600, s*10800)), -2700, 2700, 7290, 7900, note="Ayak başlığı" if s < 0 else "") for s in (-1, 1)]
    X = [-12000, -8000, -4000, 0, 4000, 8000, 12000]
    for S, i0, i1 in (("a", 0, 2), ("b", 2, 4), ("c", 4, 6)):
        t = c.part("truss_"+S, "çelik kafes", TEAL, steel=True); x0, x1 = X[i0]+15, X[i1]-15
        for y in (-2350, 2100):
            t.box("chord", x0, x1, y, y+250, 8250, 8600, note="Alt başlık" if y < 0 else ""); t.box("chord", x0, x1, y, y+250, 11000, 11300)
            for i in range(i0, i1): o = i % 2; bary(t, "diagonal", (X[i]+(200 if o else 3800), 8500), (X[i]+(3800 if o else 200), 11100), 240, y+20, y+230, "Kafes çaprazı" if y < 0 and i == i0 else "")
            t.box("vertical", (x0+x1)/2-110, (x0+x1)/2+110, y+10, y+240, 8500, 11100)
        c.part("deck_"+S, "tabliye", CONC2 if S == "b" else "#A9AFB4").box("deck", x0, x1, -2700, 2700, 7890, 8260, note="Tabliye")
    n = c.part("snow", "kar", SNOW); [n.taper("chord_snow", (-11900,11900,y-60,y+310), 11290, (-11500,11500,y+40,y+210), 11600, "Üst başlıkta kar" if y < 0 else "") for y in (-2350, 2100)]; n.taper("deck_snow", (-11800,11800,-2000,2000), 8250, (-11600,11600,-1700,1700), 8720, "Tabliyede biriken kar")
    i = c.part("icicles", "buz sarkıtları", ICE)
    for x, y, h in ((-7000,-2500,1100),(-6300,-2400,700),(-5200,2400,1150),(-3900,-2500,850),(-2500,-2500,1250),(-1500,2400,900),(-300,-2500,700),(900,-2400,1150),(2300,2400,1200),(3600,-2500,950),(5000,-2500,1250),(6600,-2400,800)): icicle(i, x, y, 7900, 210, h, "Uzun sarkıt" if x < -6900 else "")
    f = c.part("frozen", "ayaktan akan donmuş su", ICE2)
    for s in (-1, 1): crag(f, "frozen_fall", s*8700, -2350, 1900, 1100, [(0,1.25,0,0),(1700,.9,0,60),(5200,.7,0,200),(7400,.8,0,260)], 1 if s > 0 else 0, "Ayak yüzünde donmuş akıntı" if s < 0 else "")
    r = c.part("marks", "yükseklik levhası", YELLOW); r.box("height_board", -1900, 1900, -2790, -2690, 7920, 8240, note="Sarı yükseklik levhası"); q = c.part("mark_stripes", "siyah şeritler", BLACK); [slash(q, "stripe", x, 7925, 340, 310, -2830, -2780, .6, "Eğik siyah şerit" if x < -1500 else "") for x in (-1800, -1050, -300, 450, 1200)]
    d = c.part("drift", "ayak dibinde kar", SHADE); [drift(d, *sorted((s*7450, s*11900)), -3600, 3300, 850, .74, note="Ayak dibindeki kar" if s < 0 else "") for s in (-1, 1)]; return c

def controlpost():
    c = Prop("controlpost", "Ralli kontrol noktası", BIG, "break")
    s = c.part("skid", "çelik kızak", STEEL2, steel=True); [s.box("skid_beam", -4200, 2600, y, y+350, 0, 420, note="Çelik kızak" if y < 0 else "") for y in (-1700, 1350)]
    h = c.part("hut", "kontrol kulübesi", NAVY); h.box("hut", -4000, 2400, -1900, 1900, 400, 3300, note="Sac kontrol kulübesi"); g = c.part("glass", "camlar", GLASS); g.box("front_window", -3500, 400, -1980, 1980, 1500, 2750, note="Geniş gözlem camı"); w = c.part("stripes", "beyaz şeritler", WHITE); w.box("belt", -4040, 2440, -1950, 1950, 850, 1100, note="Beyaz kuşak"); [slash(w, "hut_slash", x, 1150, 260, 2000, -1960, -1880, .35, "Eğik şerit" if x < 1000 else "") for x in (900, 1350)]
    d = c.part("door", "kapı", RED); d.box("door", 2380, 2480, -900, 300, 500, 2700, note="Kırmızı kapı"); d.box("roof_edge", -4350, 2750, -2560, -2440, 3300, 3640, note="Kırmızı saçak alnı"); r = c.part("roof", "çatı", "#39434F"); r.px("roof", ccw([(-2450,3290),(-2450,3480),(2200,3800),(2200,3290)]), -4300, 2700, note="Eğik çatı"); n = c.part("snow", "kar", SNOW); n.px("roof_snow", ccw([(-2350,3480),(-2250,3760),(2000,4180),(2150,3790)]), -4150, 2550, note="Çatıdaki kar")
    # süre panosu: iki direk üstünde
    p = c.part("rack", "pano iskeleti", STEEL, steel=True); [p.box("board_post", x-110, x+110, -330, -110, 0, 6900, note="Pano direği" if x < 4000 else "") for x in (3500, 7300)]; [bary(p, "board_brace", (3600 if o else 7200, 700), (7200 if o else 3600, 3500), 130, -200, -120) for o in (0, 1)]
    b = c.part("board", "süre panosu", BLACK); b.box("time_board", 3000, 7800, -560, -320, 4000, 6700, note="Süre panosu"); e = c.part("digits", "süre rakamları", AMBER); number(e, "08", 1300, 4250, 5450, -620, -550, "Dakika"); number(e, "15", 1300, 6500, 5450, -620, -550, ""); x = c.part("colon", "iki nokta", AMBER); [x.box("colon", 5270, 5470, -620, -550, z, z+200, note="Yanıp sönen iki nokta" if z < 5200 else "") for z in (5080, 5620)]; c.move("colon", ["colon"], "pulse", (5370, -585, 5450), (0, 1, 0), .35, 1)
    k = c.part("board_edge", "pano üst bandı", RED); k.box("board_edge", 3000, 7800, -600, -300, 6690, 7050, note="Kırmızı üst bant"); k.box("stop_line", 2900, 7900, -2300, -1900, 900, 1300, note="Kırmızı bariyer tahtası"); w.box("stop_blocks", 3700, 4700, -2340, -1860, 920, 1280, note="Beyaz blok"); w.box("stop_blocks", 6100, 7100, -2340, -1860, 920, 1280)
    q = c.part("barrier_legs", "bariyer ayakları", STEEL2, steel=True); [q.py("barrier_leg", ccw([(X-420,0),(X-250,0),(X+60,900),(X-60,900)]), -2200, -2000, note="Bariyer ayağı" if X < 4000 else "") for X in (3500, 7300)]; [q.py("barrier_leg", ccw([(X+420,0),(X+250,0),(X-60,900),(X+60,900)]), -2200, -2000) for X in (3500, 7300)]
    m = c.part("mast", "ışık direği", STEEL, steel=True); m.cyl("light_mast", 90, 3500, 7600, 6, -3500, 1300, "Işık direği"); m.box("light_bar", -4600, -2400, 1230, 1370, 7300, 7440, note="Işık kolu"); l = c.part("lights", "etap ışıkları", LAMP); [l.box("stage_light", X, X+700, 1000, 1230, 7150, 7600, note="Dikdörtgen etap ışığı" if X < -4000 else "") for X in (-4600, -3850, -3100)]
    y = c.part("drift", "biriken kar", SHADE); drift(y, -5300, -500, 900, 3300, 800, .7, note="Kulübe arkasında kar"); blob(y, "bank", 5400, 500, 5200, 1700, 700, 1); return c

def avfence():
    c = Prop("avfence", "Çığ bariyeri", MEDIUM, "break")
    f = c.part("footing", "beton ayaklar", CONC); X = (-4800, -1600, 1600, 4800)
    for x in X: f.taper("footing", (x-450,x+450,-1500,-300), 0, (x-330,x+330,-1300,-500), 500, "Beton ayak" if x < -4000 else ""); f.taper("rear_footing", (x-380,x+380,1700,2600), 0, (x-280,x+280,1850,2450), 420)
    p = c.part("posts", "çelik dikmeler", STEEL2, steel=True)
    for x in X: p.px("post", ccw([(-1050,450),(-700,450),(550,4600),(250,4600)]), x-120, x+120, note="Yatık dikme" if x < -4000 else ""); p.px("prop", ccw([(2020,400),(2260,400),(160,3500),(20,3300)]), x-80, x+80, note="Arka destek" if x < -4000 else "")
    Y = lambda z: -1050+1300*(z-450)/4150
    for S, x0, x1 in (("a", -5600, -1640), ("b", -1560, 1560), ("c", 1640, 5600)):
        b = c.part("beams_"+S, "yatay kirişler", RUST if S == "b" else "#6B4A3A", steel=True)
        for i in range(6): z = 700+i*660; b.px("beam", ccw([(Y(z)-210,z),(Y(z)-30,z-50),(Y(z)+90,z+320),(Y(z)-90,z+370)]), x0, x1, note="Yatay çelik kiriş" if i == 0 else "")
    s = c.part("snow", "tutulan kar", SNOW); s.px("held_snow", ccw([(-700,0),(500,3300),(1500,3650),(4300,1700),(5200,0)]), -5300, 1500, note="Bariyerin tuttuğu kar"); s.px("held_snow", ccw([(-700,0),(150,2300),(1300,2700),(4000,1200),(4800,0)]), 1500, 5400); t = c.part("top_snow", "kirişte kar", SHADE); [t.px("beam_snow", ccw([(80,4300),(120,4520),(420,4480),(330,4250)]), x, x+2600, note="Üst kirişte kar" if x < 0 else "") for x in (-5200, 700)]
    r = c.part("marks", "ikaz levhaları", YELLOW); [r.px("post_mark", ccw([(Y(2100)-420,2100),(Y(2100)-370,2100),(Y(2900)-370,2900),(Y(2900)-420,2900)]), x-260, x+260, note="Sarı ikaz levhası" if x < 0 else "") for x in (-4800, 4800)]; return c

def weather():
    c = Prop("weather", "Hava ölçüm istasyonu", MEDIUM, "topple")
    f = c.part("pad", "beton kaide", CONC); f.taper("pad", (-1500,1500,-1500,1500), 0, (-1250,1250,-1250,1250), 380, "Beton kaide"); m = c.part("mast", "ölçüm direği", WHITE, steel=True); m.cone("mast", 150, 370, 90, 8300, 6, note="Ölçüm direği"); l = c.part("legs", "ayak kirişleri", STEEL, steel=True)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): strut(l, "leg", (a*1050, b*1050, 370), (a*60, b*60, 4300), 110, note="Eğik ayak" if a+b == -2 else "")
    [l.box("ring", -w, w, y-40, y+40, 1900, 1980) for w in (680,) for y in (-650, 650)]; r = c.part("bands", "kırmızı bantlar", RED); [r.cyl("band", 165, z, z+650, 6, note="Kırmızı bant" if z < 5000 else "") for z in (4600, 6300)]
    a = c.part("arms", "alet kolları", STEEL2, steel=True); a.box("arm", -1700, 1700, -55, 55, 7600, 7710, note="Üst alet kolu"); a.box("arm", -1300, 60, -50, 50, 5600, 5700); q = c.part("cups", "rüzgâr hızı kepçeleri", BLACK); q.cyl("cup_hub", 90, 7700, 8150, 6, -1600, 0, "Dönen göbek"); q.box("cup_arm", -2200, -1000, -30, 30, 8020, 8080, note="Kepçe kolu"); q.box("cup_arm", -1630, -1570, -600, 600, 8020, 8080); [q.cone("cup", 170, 7930, 90, 8170, 6, -1600+x, y, "Kepçe" if x < 0 else "") for x, y in ((-600, 0), (600, 0), (0, -600), (0, 600))]; c.move("cups", ["cups"], "spin", (-1600, 0, 8000), (0, 0, 1), 260)
    v = c.part("vane", "rüzgâr oku", RED); v.cyl("vane_hub", 70, 7700, 8200, 6, 1600, 0, "Ok göbeği"); v.py("vane", [(700,8080),(1000,8260),(1000,8160),(2100,8160),(2500,8420),(2500,7900),(2100,8060),(1000,8060),(1000,7900)], -28, 28, note="Rüzgâr oku"); c.move("vane", ["vane"], "swing", (1600, 0, 8100), (0, 0, 1), 40, .3)
    s = c.part("shield", "sıcaklık siperliği", WHITE); [s.cyl("shield_plate", 330, 5000+i*170, 5090+i*170, 8, -1250, 0, "Sıcaklık siperliği" if i == 0 else "") for i in range(4)]; k = c.part("shield_core", "siperlik içi", BLACK); k.cyl("shield_core", 220, 4990, 5640, 6, -1250, 0, "Koyu iç")
    b = c.part("cabinet", "kayıt kutusu", YELLOW); b.box("cabinet", -480, 480, -620, -140, 1500, 2700, note="Kayıt kutusu"); d = c.part("cabinet_door", "kutu kapağı", BLACK); d.box("cabinet_vent", -340, 340, -660, -600, 2250, 2500, note="Havalandırma"); d.box("cabinet_lock", 230, 320, -660, -600, 1900, 2050); p = c.part("solar", "güneş paneli", GLASS); p.px("solar", ccw([(-1500,3300),(-1420,3240),(-300,4300),(-380,4360)]), -900, 900, note="Güneş paneli"); e = c.part("solar_frame", "panel çerçevesi", STEEL2); e.px("solar_frame", ccw([(-1480,3230),(-1400,3170),(-240,4270),(-320,4330)]), -950, 950, note="Panel çerçevesi")
    n = c.part("snow", "kar", SNOW); drift(n, -2300, 1900, 200, 2300, 750, .66, note="Kaidede kar"); g = c.part("beacon", "ikaz ışığı", AMBER); g.cyl("beacon", 130, 8280, 8600, 6, note="Tepe ışığı"); c.move("beacon", ["beacon"], "pulse", (0, 0, 8440), (0, 0, 1), .22, 1.1); return c

def snowfan():
    c = Prop("snowfan", "Kar üretme fanı", MEDIUM, "break")   # kayak pistlerindeki geniş kanallı fan
    b = c.part("chassis", "tekerlekli şasi", STEEL2, steel=True); b.box("chassis", -1300, 1300, -1100, 1500, 620, 860, note="Çelik şasi"); b.box("drawbar", -130, 130, 1450, 3000, 640, 800, note="Çeki oku"); [b.box("outrigger", *sorted((s*1200, s*2100)), y-90, y+90, 640, 800, note="Denge kolu" if s < 0 and y < 0 else "") for s in (-1, 1) for y in (-950, 1300)]; [b.box("jack", s*2000-70, s*2000+70, y-70, y+70, 60, 780) for s in (-1, 1) for y in (-950, 1300)]; [b.box("jack_foot", s*2000-200, s*2000+200, y-200, y+200, 0, 80) for s in (-1, 1) for y in (-950, 1300)]
    w = c.part("tyres", "lastikler", BLACK); [w.px("tyre", ngon(480, 10, 200, 480), *sorted((s*1320, s*1640)), note="Lastik" if s < 0 else "") for s in (-1, 1)]; j = c.part("rims", "jantlar", WHITE); [j.px("rim", ngon(250, 8, 200, 480), *sorted((s*1600, s*1665)), note="Jant" if s < 0 else "") for s in (-1, 1)]
    y = c.part("yoke", "döner çatal", STEEL2, steel=True); y.cyl("turntable", 620, 850, 1100, 8, note="Döner tabla"); y.box("yoke_base", -1380, 1380, -260, 260, 1090, 1300, note="Çatal tabanı"); [y.box("yoke_arm", *sorted((s*1220, s*1380)), -220, 220, 1290, 2850, note="Çatal kolu" if s < 0 else "") for s in (-1, 1)]
    d = c.part("duct", "geniş fan kanalı", YELLOW); A, B, C, D = ngon(1180, 12, 0, 2650), ngon(1000, 12, 0, 2650), ngon(1060, 12, 0, 2650), ngon(900, 12, 0, 2650)
    for i in range(12): k = (i+1) % 12; d.py("duct", ccw([A[i], A[k], B[k], B[i]]), -560, 560, note="Kısa, geniş fan kanalı" if i == 0 else "")
    k = c.part("rings", "su halkası", BLACK); [k.py("nozzle_ring", ccw([C0, C1, D1, D0]), -700, -540, note="Su püskürten koyu halka" if i == 0 else "") for i, (C0, C1, D1, D0) in enumerate((ngon(1130, 12, 0, 2650)[i], ngon(1130, 12, 0, 2650)[(i+1) % 12], ngon(960, 12, 0, 2650)[(i+1) % 12], ngon(960, 12, 0, 2650)[i]) for i in range(12))]
    g = c.part("guard", "arka ızgara", STEEL, steel=True); [g.box("guard_bar", x-28, x+28, 520, 580, 2650-h, 2650+h, note="Koruma ızgarası" if x < -500 else "") for x, h in ((-660, 760), (-330, 940), (0, 1010), (330, 940), (660, 760))]; g.box("guard_cross", -1010, 1010, 515, 575, 2610, 2690)
    f = c.part("blades", "fan kanatları", WHITE); f.py("hub", ngon(240, 8, 0, 2650), -300, 160, note="Fan göbeği")
    for i in range(6): a = math.pi*i/3; u = lambda r, t: (r*math.cos(a+t), 2650+r*math.sin(a+t)); f.py("blade", ccw([u(200,-.35), u(930,-.13), u(930,.24), u(200,.5)]), -120+30*(i % 2), -50+30*(i % 2), note="Geniş kanat" if i == 0 else "")
    c.move("blades", ["blades"], "spin", (0, -90, 2650), (0, 1, 0), 420); e = c.part("cabinet", "kumanda dolabı", RED); e.box("cabinet", -700, 700, 850, 1450, 850, 2050, note="Kumanda dolabı"); h = c.part("cabinet_mark", "dolap ızgarası", BLACK); [h.box("cabinet_slot", -480, 480, 1440, 1480, z, z+90, note="Dolap ızgarası" if z < 1300 else "") for z in (1200, 1400, 1600)]
    s = c.part("snow", "taze kar", SNOW); blob(s, "fresh_snow", -2900, -900, 2700, 2500, 1200, 0, note="Taze kar yığını"); blob(s, "fresh_snow", 2900, 300, 1900, 2000, 700, 1); return c

def fueltank():
    c = Prop("fueltank", "Isıtma yakıtı tankı", MEDIUM, "burst")
    b = c.part("bund", "beton havuz", CONC); b.box("bund_floor", -3900, 3900, -1900, 1900, 0, 220, note="Beton taban"); [b.box("bund_wall", -3900, 3900, y, y+220, 210, 760, note="Havuz duvarı" if y < 0 else "") for y in (-1900, 1680)]; [b.box("bund_wall", x, x+220, -1690, 1690, 210, 760) for x in (-3900, 3680)]
    s = c.part("saddles", "tank ayakları", CONC2); [s.px("saddle", [(-900,210),(900,210),(1050,1500),(-1050,1500)], x-230, x+230, note="Tank ayağı" if x < 0 else "") for x in (-1900, 1900)]; Z = 2250; o = ngon(1250, 12, 0, Z); e = ngon(850, 12, 0, Z)
    t = c.part("tank", "yakıt tankı", WHITE); t.px("shell", o, -2700, 2700, note="Yatay tank gövdesi"); t.loft("dome", "yz(2700)", o, "yz(3200)", e, True, "Bombeli baş"); r = c.part("bands", "kırmızı kuşak", RED); r.px("tank_band", ngon(1285, 12, 0, Z), -520, 520, note="Geniş kırmızı kuşak"); k = c.part("straps", "çelik çemberler", STEEL2, steel=True); [k.px("strap", ngon(1275, 12, 0, Z), x-60, x+60, note="Çelik çember" if x < 0 else "") for x in (-1900, 1900)]
    w = c.part("warning", "ikaz levhası", YELLOW); w.py("warning", [(-2380,1750),(-980,1750),(-1680,2900)], -1330, -1200, note="Üçgen ikaz levhası"); m = c.part("warning_mark", "levha işareti", BLACK); m.py("mark", [(-1780,2050),(-1580,2050),(-1610,2520),(-1750,2520)], -1355, -1320, note="Dikey işaret"); m.box("mark_dot", -1760, -1600, -1355, -1320, 1860, 1980)
    p = c.part("pipes", "borular ve vana", STEEL, steel=True); p.cyl("vent_pipe", 80, 3300, 4700, 6, 2100, 0, "Havalandırma borusu"); p.box("manhole", -1500, -700, -400, 400, 3380, 3640, note="Bakım kapağı"); p.box("outlet_pipe", 3000, 3400, -90, 90, 1100, 1280, note="Çıkış borusu"); p.box("outlet_drop", 3240, 3400, -90, 90, 230, 1200); v = c.part("valve", "kırmızı vana", RED); v.px("valve_wheel", ngon(260, 8, 0, 1190), 3420, 3500, note="Vana çarkı"); v.cone("vent_cap", 190, 4650, 90, 4850, 6, 2100, 0, "Boru başlığı")
    l = c.part("ladder", "merdiven", YELLOW, steel=True); [l.box("ladder_side", x, x+70, -1500, -1420, 200, 3900, note="Merdiven" if x < 1100 else "") for x in (1000, 1560)]; [l.box("rung", 1000, 1630, -1490, -1430, z, z+60) for z in range(600, 3700, 500)]; n = c.part("snow", "kar", SNOW); n.px("tank_snow", ccw([(-820,3130),(-700,3420),(-300,3680),(350,3690),(760,3390),(850,3110),(330,3440),(-330,3440)]), 560, 2000, note="Tank üstünde kar"); n.px("tank_snow", ccw([(-820,3130),(-700,3420),(-300,3680),(350,3690),(760,3390),(850,3110),(330,3440),(-330,3440)]), -2650, -1560); drift(n, -4700, -1500, 1500, 3000, 800, .7, note="Havuz dibinde kar"); return c

def transformer():
    c = Prop("transformer", "Dağ trafosu", MEDIUM, "burst")
    b = c.part("pad", "beton kaide", CONC); b.taper("pad", (-2500,2500,-1900,1900), 0, (-2300,2300,-1700,1700), 450, "Beton kaide"); t = c.part("tank", "trafo kazanı", "#4E6470"); t.box("tank", -1300, 1300, -750, 750, 440, 2700, note="Trafo kazanı"); t.box("tank_lid", -1420, 1420, -870, 870, 2690, 2870, note="Kapak flanşı")
    f = c.part("fins", "soğutma kanatları", "#6E8490"); [f.box("fin", *sorted((s*1290, s*1980)), y-55, y+55, 800, 2450, note="Soğutma kanadı" if s < 0 and y < -500 else "") for s in (-1, 1) for y in (-600, -300, 0, 300, 600)]; [f.box("front_fin", x-55, x+55, -1250, -740, 800, 2450) for x in (-1000, -700, 700, 1000)]
    i = c.part("bushings", "seramik yalıtkanlar", "#8E3B2C")
    for x in (-850, 0, 850): i.cone("bushing", 200, 2860, 120, 3900, 6, x, 150, "Seramik yalıtkan" if x < 0 else ""); i.cyl("bushing_disc", 240, 3150, 3260, 6, x, 150); i.cyl("bushing_disc", 215, 3480, 3580, 6, x, 150)
    k = c.part("caps", "bağlantı uçları", STEEL, steel=True); [k.cyl("terminal", 90, 3880, 4150, 6, x, 150, "Bağlantı ucu" if x < 0 else "") for x in (-850, 0, 850)]; k.box("tie", -1000, 1000, 1080, 1160, 2300, 2420); o = c.part("conservator", "yağ genleşme kabı", "#6E8490"); o.px("conservator", ngon(330, 8, 1050, 3300), -1150, 1150, note="Yağ genleşme kabı"); [o.box("conservator_leg", x-70, x+70, 700, 1080, 2860, 3150) for x in (-800, 800)]
    w = c.part("warning", "ikaz levhası", YELLOW); w.box("warning", -480, 480, -830, -740, 1350, 2250, note="Sarı ikaz levhası"); m = c.part("bolt", "elektrik işareti", BLACK); m.py("bolt", [(-60,1450),(170,1830),(30,1830),(130,2150),(-160,1760),(-10,1760)], -865, -820, note="Elektrik işareti")
    p = c.part("bollards", "koruma direkleri", RED); [p.cyl("bollard", 130, 0, 1150, 6, x, -2250, "Koruma direği" if x < -2000 else "") for x in (-2300, 0, 2300)]; q = c.part("bollard_bands", "beyaz bantlar", WHITE); [q.cyl("bollard_band", 142, 700, 900, 6, x, -2250) for x in (-2300, 0, 2300)]; n = c.part("snow", "kar", SNOW); n.taper("lid_snow", (-1350,-1080,-820,820), 2860, (-1320,-1120,-700,700), 3050, "Kapaktaki kar"); n.taper("lid_snow", (1080,1350,-820,820), 2860, (1120,1320,-700,700), 3050); n.box("conservator_snow", -1050, 1050, 880, 1220, 3590, 3760); drift(n, -3300, 3000, 1500, 3000, 900, .72, note="Arkada biriken kar"); return c

def pine():
    c = Prop("pine", "Karlı dağ çamı", MEDIUM, "topple")
    t = c.part("trunk", "gövde", WOOD2); t.cone("trunk", 330, 0, 190, 3200, 6, note="Çam gövdesi"); t.cone("trunk", 210, 0, 130, 1800, 6, 2200, 500, "Küçük çam gövdesi"); a = c.part("tiers", "koyu dal katları", PINE2); b = c.part("tiers_light", "açık dal katları", PINE); s = c.part("snow", "dallardaki kar", SNOW)
    for i, (z, r, h, dx, dy) in enumerate(((1500, 2200, 2600, 0, 0), (3300, 1850, 2500, 90, -40), (5000, 1500, 2300, -60, 60), (6600, 1130, 2100, 60, 20), (8100, 780, 2300, 0, 0))):
        q = a if i % 2 == 0 else b; ph = .5 if i % 2 else 0; q.loft("tier", f"xy({z})", ngon(r, 7, dx, dy, ph), f"xy({z+h})", ngon(r*.25 if i < 4 else 40, 7, dx, dy, ph), note="Dal katı" if i < 2 else ""); q.loft("tier_skirt", f"xy({z-240})", ngon(r*.78, 7, dx, dy, ph), f"xy({z})", ngon(r, 7, dx, dy, ph))
        z0, z1 = z+h*(.56 if i < 4 else .42), z+h*(1.0 if i < 4 else 1.02); k = lambda u: r+(r*(.25 if i < 4 else .05)-r)*u; s.loft("tier_snow", f"xy({z0:g})", ngon(k((z0-z)/h)+110, 7, dx, dy, ph), f"xy({z1:g})", ngon(max(k(1), 40)+60, 7, dx, dy, ph), note="Dalda kar" if i < 1 else "")
    m = c.part("small_tiers", "küçük çam", PINE)
    for z, r, h in ((900, 1150, 1700), (2000, 880, 1600), (3100, 600, 1700)): m.cone("small_tier", r, z, r*.25 if z < 3000 else 30, z+h, 6, 2200, 500, "Küçük çam katı" if z < 1000 else "")
    s2 = c.part("small_snow", "küçük çamda kar", SNOW); [s2.cone("small_snow", r, z, q, z+h, 6, 2200, 500) for z, r, h, q in ((2000, 700, 700, 330), (4100, 330, 900, 50))]; c.move("crown", ["tiers", "tiers_light", "snow"], "swing", (0, 0, 1200), (0, 1, 0), 1.6, .25)
    g = c.part("drift", "dipteki kar", SHADE); blob(g, "drift", 500, 100, 5200, 3400, 520, 1, note="Dipte biriken kar"); return c

def logpile():
    c = Prop("logpile", "Odun istifi", MEDIUM, "break")
    f = c.part("rack", "çelik istif ayağı", STEEL2, steel=True)
    for x in (-1700, 1700): f.box("frame_base", x-110, x+110, -1650, 1650, 0, 260, note="Taban kirişi" if x < 0 else ""); [f.box("stake", x-90, x+90, y-90, y+90, 250, 2700, note="Dikme" if x < 0 and y < 0 else "") for y in (-1560, 1560)]
    r, dz = 420, 740; S = [(y, 260+r*.96) for y in (-1260, -420, 420, 1260)]+[(y, 260+r*.96+dz) for y in (-840, 0, 840)]+[(y, 260+r*.96+2*dz) for y in (-420, 420)]
    P = {k: c.part("logs_"+k, "tomruklar", col) for k, col in (("dark", WOOD2), ("mid", WOOD), ("grey", "#6E5847"))}; e = c.part("ends", "kesik uçlar", "#C79A63")
    for i, (y, z) in enumerate(S): L = 2900+(i*370) % 500; P[("dark", "mid", "grey")[i % 3]].px("log", ngon(r, 8, y, z), -L, L-150, note="Tomruk" if i < 3 else ""); e.px("log_end", ngon(r*.8, 8, y, z), -L-25, L-125, note="Açık renkli kesit" if i == 0 else "")
    n = c.part("snow", "istifin üstündeki kar", SNOW); n.px("pile_snow", ccw([(-880,2330),(-830,2560),(-330,2760),(350,2740),(850,2540),(880,2320),(420,2500),(-420,2500)]), -2500, 2300, note="Üstteki kar"); drift(n, -3900, 3700, -2300, 2300, 330, .82, note="Yerdeki kar"); q = c.part("marks", "kırmızı uç boyası", RED); [q.box("stake_cap", x-100, x+100, y-100, y+100, 2450, 2720, note="Kırmızı dikme başı" if x+y < -3000 else "") for x in (-1700, 1700) for y in (-1560, 1560)]; return c

def icerock():
    c = Prop("icerock", "Buzlu kaya", SMALL, "break")
    a = c.part("rock", "koyu kaya", ROCK2); crag(a, "rock", -350, 250, 3000, 2300, [(0,1,0,0),(1000,.98,0,0),(1150,.82,150,120),(2050,.72,260,200),(2350,.42,380,280)], 0, "Köşeli koyu kaya"); b = c.part("rock_side", "yan kaya", ROCK); shard(b, "side_rock", 1250, 350, 1500, 1500, [(0,1,0,0),(950,.88,-60,40),(1300,.45,-160,140)], 1, "Yan kaya")
    i = c.part("ice", "kayayı saran buz", ICE2); shard(i, "ice_sheet", -950, -800, 1500, 900, [(0,1.05,0,0),(1000,.85,80,160),(1550,.4,260,380)], 0, "Ön yüzde donmuş buz"); d = c.part("shards", "buz levhaları", MID); shard(d, "ice_slab", 700, -900, 900, 640, [(0,1,0,0),(1250,.8,260,60),(1600,.25,360,120)], 2, "Eğik buz levhası"); shard(d, "ice_slab", 1700, -650, 700, 560, [(0,1,0,0),(620,.75,120,0),(820,.3,170,40)], 0)
    s = c.part("snow", "kar", SNOW); crag(s, "snow_cap", -350, 250, 3000, 2300, [(2020,.735,260,200),(2230,.66,300,225),(2470,.36,390,285)], 0, "Tepedeki kar"); crag(s, "ledge_snow", -350, 250, 3000, 2300, [(960,.995,0,0),(1130,.96,30,20),(1290,.8,150,120)], 0, "Basamaktaki kar"); g = c.part("drift", "dipteki kar", SHADE); blob(g, "drift", 100, 0, 4600, 3700, 420, 2, note="Dipteki kar"); return c

def snowpile():
    c = Prop("snowpile", "Küreme kar bankı", SMALL, "break")
    a = c.part("bank_a", "küreme kar bankı", SNOW); a.px("bank", ccw([(-1250,0),(-850,900),(-250,1450),(450,1350),(1500,0)]), -3100, -900, note="Kürenmiş kar bankı"); b = c.part("bank_b", "küreme kar bankı", "#D9E6F0"); b.px("bank", ccw([(-1350,0),(-1000,750),(-350,1250),(550,1150),(1600,0)]), -900, 1150, note="Alçalan orta bölüm"); e = c.part("bank_c", "küreme kar bankı", SNOW); e.px("bank", ccw([(-1150,0),(-800,1000),(-150,1600),(500,1450),(1450,0)]), 1150, 3100, note="Yüksek uç bölüm")
    k = c.part("chunks", "sert kar parçaları", SHADE); [blk(k, "snow_chunk", x, y, w, w*.8, h, i, .85, z, "Sert kar parçası" if i == 0 else "") for i, (x, y, w, h, z) in enumerate(((-2300,-1500,900,560,0),(-500,-1650,650,420,0),(1000,-1550,1050,680,0),(2500,-1350,700,450,0),(200,0,900,480,1080)))]; g = c.part("grit", "kirli küreme çizgisi", BAND); g.px("grit_line", ccw([(-1330,0),(-1330,150),(-1060,560),(-960,560),(-1000,0)]), -3150, 3150, note="Yol kenarında kirli kar")
    m = c.part("pole", "kar direği", YELLOW, steel=True); m.cyl("pole", 60, 1000, 3700, 6, 2100, 100, "Kenar direği"); r = c.part("pole_bands", "siyah bantlar", BLACK); [r.cyl("pole_band", 70, z, z+320, 6, 2100, 100, "Siyah bant" if z < 2300 else "") for z in (2200, 2900)]; return c

def fence():
    c = Prop("fence", "Rüzgâr kar perdesi", SMALL, "break")
    p = c.part("posts", "çelik dikmeler", STEEL2, steel=True); [p.px("post", ccw([(-150,0),(50,0),(420,2700),(270,2700)]), x-70, x+70, note="Yatık çelik dikme" if x < -2000 else "") for x in (-2800, 0, 2800)]; [p.px("stay", ccw([(1200,0),(1360,0),(330,1900),(250,1750)]), x-50, x+50, note="Arka destek" if x < -2000 else "") for x in (-2800, 0, 2800)]
    Y = lambda z: -150+420*z/2700
    for S, x0, x1, col in (("a", -3300, -40, WOOD), ("b", 40, 3300, "#7A5E48")):
        w = c.part("slats_"+S, "ahşap latalar", col)
        for i in range(5): z = 420+i*470; w.px("slat", ccw([(Y(z)-90,z),(Y(z)+10,z),(Y(z+260)+10,z+260),(Y(z+260)-90,z+260)]), x0, x1, note="Yatay lata" if i == 0 else "")
    r = c.part("marks", "kırmızı uçlar", RED); [r.px("slat_mark", ccw([(Y(2300)-130,2300),(Y(2300)-80,2300),(Y(2560)-80,2560),(Y(2560)-130,2560)]), x, x+700, note="Kırmızı uç" if x < 0 else "") for x in (-3300, 2600)]
    s = c.part("snow", "perdenin tuttuğu kar", SNOW); s.px("held_snow", ccw([(150,0),(400,850),(1100,1050),(2600,0)]), -3300, 700, note="Perdenin arkasında kar"); s.px("held_snow", ccw([(150,0),(350,600),(1000,750),(2200,0)]), 700, 3300); return c

def snowpole():
    c = Prop("snowpole", "Kar direği", SMALL, "topple")
    f = c.part("foot", "beton ayak", CONC); f.taper("foot", (-330,330,-330,330), 0, (-230,230,-230,230), 380, "Beton ayak"); p = c.part("pole", "direk", WHITE, steel=True); p.cyl("pole", 65, 370, 4200, 8, note="Beyaz direk"); r = c.part("bands", "kırmızı bantlar", RED); [r.cyl("band", 78, z, z+480, 8, note="Kırmızı bant" if z < 1000 else "") for z in (900, 1860, 2820)]
    a = c.part("arrow", "yol kenarı oku", BLACK); a.box("arrow_plate", -420, 420, -130, -60, 3430, 4030, note="Yön levhası"); y = c.part("arrow_mark", "sarı ok", YELLOW); chevrons(y, -330, 3530, 2, 330, 400, 170, -160, -120); k = c.part("reflectors", "reflektörler", AMBER); [k.box("reflector", -60, 60, -100, -60, z, z+160, note="Reflektör" if z < 1600 else "") for z in (1500, 2460)]
    s = c.part("lamp", "güneşli uyarı ışığı", AMBER); s.cyl("lamp", 110, 4300, 4560, 6, note="Uyarı ışığı"); c.move("lamp", ["lamp"], "pulse", (0, 0, 4430), (0, 0, 1), .2, 1.3); g = c.part("lamp_base", "ışık tabanı", BLACK); g.cyl("lamp_base", 120, 4180, 4310, 6, note="Işık tabanı"); g.cyl("lamp_cap", 120, 4550, 4620, 6)
    d = c.part("snow", "dipteki kar", SNOW); blob(d, "drift", 100, 100, 1700, 1500, 460, 0, note="Dipteki kar"); return c

def icewall():
    c = Prop("icewall", "Buz blok bariyeri", SMALL, "break")
    P = [c.part("blocks_"+k, "kesme buz bloklar", col) for k, col in (("a", ICE), ("b", ICE2), ("c", MID))]
    for i, x in enumerate((-2550, -850, 850, 2550)): P[i % 3].taper("block", (x-830,x+830,-520,520), 0, (x-810,x+810,-490,490), 900, "Kesme buz blok" if i < 3 else "")
    for i, x in enumerate((-1700, 0, 1700)): P[(i+2) % 3].taper("block", (x-820,x+820,-460,480), 900, (x-790,x+790,-430,440), 1720)
    b = c.part("board", "bariyer bandı", RED); b.box("board", -3300, 3300, -600, -510, 330, 720, note="Kırmızı bariyer bandı"); w = c.part("board_white", "beyaz bloklar", WHITE); [slash(w, "board_block", x, 335, 700, 380, -630, -590, .6, "Eğik beyaz blok" if x < -2500 else "") for x in (-2900, -1300, 300, 1900)]
    s = c.part("snow", "kar", SNOW); s.taper("top_snow", (-2480,900,-420,430), 1710, (-2200,600,-260,270), 1950, "Üstteki kar"); s.taper("step_snow", (2530,3360,-480,480), 895, (2620,3250,-330,330), 1080); d = c.part("drift", "arkada biriken kar", SHADE); d.px("drift", ccw([(450,0),(450,900),(900,820),(1900,0)]), -2900, 2700, note="Arkada biriken kar"); return c

ALL = [glacier, icearch, gallery, chalet, pylon, bridge, controlpost, avfence, weather, snowfan, fueltank, transformer, pine, logpile, icerock, snowpile, fence, snowpole, icewall]
PLACES = {"glacier": (0, 52000), "icearch": (0, 36000), "gallery": (-29000, 38000), "bridge": (29500, 38000), "chalet": (-24000, 21000), "pylon": (-9500, 23000), "controlpost": (6500, 22000), "avfence": (22500, 21500),
          "weather": (-28000, 8000), "snowfan": (-19000, 8000), "fueltank": (-9000, 8000), "transformer": (0, 8000), "logpile": (9500, 8000), "pine": (19500, 9000), "icerock": (-19500, -2500), "snowpile": (-11500, -2500), "fence": (-2500, -2500), "icewall": (6500, -2500), "snowpole": (12500, -2500)}
if __name__ == "__main__": main(ALL, "Kar çevresi", PLACES)
