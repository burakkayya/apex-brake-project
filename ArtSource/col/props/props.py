"""Çöl çevresi: 1 simge, 1 yol üstü kemer, 4 büyük, 5 orta, 7 küçük model. mm; yola bakan yüz -Y, taban z = 0.
Çelik petrol donanımı, yıkık kesme taş yapı, ralli kontrol malzemesi ve katmanlı kaya. Renkler mat ve gerçek malzemeden: pas, galvaniz, kum taşı, koyu boya.
Kırılan modellerde her taş, kiriş ve levha ayrı katıdır; ayrı ayrı dağılır. Yazı ve marka yok; işaretler yalnız geometrik."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from propkit import *
MEDIUM = BIG
S1, S2, S3, S4 = "#C9A273", "#B48A5C", "#8E6A46", "#DDBE92"   # kesme taş: kum, koyu kum, gölge, açık
K1, K2, K3, K4 = "#7E4530", "#A85A38", "#C47C4C", "#D9AC76"   # kaya katmanları: koyu taban, pas, kil, kum
DUNE, CONC, CONC2 = "#CE9A5E", "#B9AE9F", "#92887B"
STEEL, DARK, BLACK, RUST, WHITE, YELLOW, RED, LAMP = "#8C96A3", "#444C58", "#2A2E37", "#8F4630", "#F1F3F6", "#F2C230", "#CF2F27", "#FFE7A8"
BLUE, WOOD, WOOD2, GREEN, GREEN2, OLIVE = "#2E5573", "#9C7A55", "#6F5138", "#4F6E45", "#3D5738", "#7C7F4B"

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
def crag(rx, ry, n, seed, rough=.16):
    """Köşeli kaya kesiti: birim çokgen; ölçeklenince kenarlar paralel kalır, yüzler düz olur."""
    g = random.Random(seed); return [(round(rx*math.cos(a)*q, 1), round(ry*math.sin(a)*q, 1)) for i in range(n) for a in [2*math.pi*(i+g.uniform(-.2, .2))/n] for q in [1-g.uniform(0, rough)]]
def slab(p, n, q, z0, k0, z1, k1, x=0, y=0, note=""):
    """Kaya katmanı: aynı kesit altta k0, üstte k1 ölçeğinde."""
    f = lambda k: [(x+a*k, y+b*k) for a, b in q]; p.loft(n, f"xy({z0:g})", f(k0), f"xy({z1:g})", f(k1), note=note)
def boulder(p, x, y, z, r, h, seed, note="", n=7):
    q = crag(r, r*.86, n, seed, .12); slab(p, "boulder", q, z, .82, z+h*.45, 1, x, y, note); slab(p, "boulder_top", q, z+h*.45, 1, z+h, .55, x, y)
def tilted(p, n, x, y, z, w, d, h, deg, note=""):
    """Kuma yan gömülmüş düşmüş taş blok (xz düzleminde dönük)."""
    a = math.radians(deg); C, S = math.cos(a), math.sin(a); q = [(u*C-v*S, u*S+v*C) for u, v in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))]; m = min(b for _, b in q); p.py(n, [(x+u, z+v-m) for u, v in q], y-d/2, y+d/2, note=note)
def drift(c, x, y, rx, ry, h, seed, first=True):
    """Dipte rüzgârın yığdığı alçak kum."""
    p = c.parts.get("drift") or c.part("drift", "dipteki kum", DUNE); slab(p, "drift", crag(rx, ry, 9, seed, .12), 0, 1, h, .55, x, y, "Rüzgârın yığdığı kum" if first else "")

# ---------- simge
def derrick():
    c = Prop("derrick", "Petrol kulesi", HERO, "topple")   # simge ve büyük olay: fırtınada devrilir
    B, T, Z0, H = 2700, 720, 2300, 16200; at = lambda z: B+(T-B)*(z-Z0)/(H-Z0)
    f = c.part("footing", "beton ayaklar", CONC2); [f.taper("pad", (x-650,x+650,y-650,y+650), 0, (x-520,x+520,y-520,y+520), 420, "Beton ayak" if x < 0 and y < 0 else "") for x in (-B, B) for y in (-B, B)]
    s = c.part("substructure", "taşıyıcı alt yapı", DARK, steel=True)
    for x in (-B, B):
        for y in (-B, B): s.box("sub_post", x-190, x+190, y-190, y+190, 420, 1950, note="Alt dikme" if x < 0 and y < 0 else "")
    for x in (-B, B): barx(s, "sub_brace", (-B, 520), (B, 1850), 200, x-80, x+80, "Alt çapraz" if x < 0 else "")
    d = c.part("deck", "sondaj katı", STEEL, steel=True); d.box("deck", -3500, 3500, -3500, 3500, 1950, 2300, note="Sondaj katı"); d.box("cabin_deck", 3500, 5300, -1300, 1700, 1950, 2300, note="Kabin çıkması"); [d.box("cabin_post", 4950, 5200, y-125, y+125, 0, 1950, note="Çıkma dikmesi" if y < 0 else "") for y in (-1100, 1500)]
    l = c.part("legs", "kule ayakları", RUST, steel=True)
    for i, (sx, sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))): strut(l, "leg", (sx*B, sy*B, Z0), (sx*T, sy*T, H), 300, note="Kule ayağı" if i == 0 else "")
    r = c.part("rings", "yatay kuşaklar", RUST, steel=True); b = c.part("braces", "kafes çaprazları", "#A85A3C", steel=True); L = [Z0, 5600, 8600, 11300, 13800, H]
    for i, z in enumerate(L[1:]):
        q = at(z)
        for e in (-1, 1): r.box("ring", -q, q, e*q-80, e*q+80, z-160, z, note="Yatay kuşak" if i == 0 and e < 0 else ""); r.box("ring_side", e*q-80, e*q+80, -q, q, z-160, z)
    for i, (z0, z1) in enumerate(zip(L, L[1:])):
        a0, a1 = at(z0), at(z1); k = 1 if i % 2 else -1
        for e in (-1, 1): strut(b, "brace", (k*e*a0, e*a0, z0), (-k*e*a1, e*a1, z1-160), 170, 110, "Kafes çaprazı" if i == 0 and e < 0 else ""); strut(b, "brace_side", (e*a0, -k*e*a0, z0), (e*a1, k*e*a1, z1-160), 110, 170)
    m = c.part("crown", "taç platformu", DARK, steel=True); m.box("crown_deck", -1250, 1250, -1250, 1250, H, H+220, note="Taç platformu"); m.box("crown_block", -650, 650, -260, 260, H+220, H+900, note="Makara takımı"); [m.box("crown_rail", -1250, 1250, y-35, y+35, H+800, H+870) for y in (-1200, 1200)]; [m.box("crown_post", x-35, x+35, y-35, y+35, H+210, H+810) for x in (-1200, 0, 1200) for y in (-1200, 1200)]
    g = c.part("monkey", "boru katı", YELLOW, steel=True); g.box("monkey_deck", -2000, 2000, -2300, -1180, 10700, 10850, note="Sarı boru katı"); g.box("monkey_rail", -2000, 2000, -2300, -2240, 11500, 11580, note="Korkuluk"); [g.box("monkey_post", x-35, x+35, -2300, -2240, 10840, 11510) for x in (-1960, -650, 650, 1960)]
    h = c.part("block", "gezer makara", YELLOW); h.box("block", -330, 330, -170, 170, 7600, 8700, note="Gezer makara"); hk = c.part("drive", "döner başlık ve boru", STEEL, steel=True); hk.box("top_drive", -240, 240, -210, 210, 6500, 7560, note="Döner başlık"); hk.cyl("drill_pipe", 85, 3600, 6510, 6, note="Sondaj borusu"); c.move("hoist", ["block", "drive"], "slide", (0, 0, 7500), (0, 0, 1), 1000, .12)
    w = c.part("cables", "çelik halatlar", BLACK, steel=True); [w.box("cable", x-22, x+22, -22, 22, 9700, H+240, note="Çelik halat" if x < 0 else "") for x in (-210, 210)]
    t = c.part("table", "döner tabla", BLACK); t.cyl("rotary", 620, 2300, 2620, 8, note="Döner tabla"); t.cyl("casing", 260, 0, 1950, 8, note="Kuyu borusu")
    e = c.part("doghouse", "kumanda kabini", BLUE); e.box("doghouse", 3100, 5100, -1000, 1500, 2300, 4500, note="Kumanda kabini"); eg = c.part("doghouse_trim", "kabin çatısı ve camı", WHITE); eg.box("doghouse_roof", 2980, 5230, -1130, 1630, 4500, 4680, note="Kabin çatısı"); ew = c.part("glass", "kabin camı", "#1E2A40"); ew.box("glass", 3350, 4850, -1050, -980, 3250, 4050, note="Kabin camı"); ew.box("glass", 5080, 5150, -700, 1200, 3250, 4050)
    pp = c.part("racked", "dizili borular", STEEL, steel=True); [pp.cyl("stand", 80, 2300, 10680, 6, x, -1620, note="Dizili boru" if x < -1100 else "") for x in (-1150, -930, -710, -490)]
    st = c.part("stairs", "merdiven", STEEL, steel=True); [st.px("stringer", ccw([(-6100,0),(-5800,0),(-3500,2050),(-3500,2290)]), x, x+80, note="Merdiven kirişi" if x < -1500 else "") for x in (-1900, -900)]; [st.box("tread", -1830, -890, -5750+i*420, -5470+i*420, 180+i*370, 240+i*370, note="Basamak" if i == 0 else "") for i in range(5)]
    rl = c.part("rails", "sarı korkuluk", YELLOW, steel=True); rl.box("deck_rail", -800, 3480, -3480, -3420, 3280, 3350, note="Sarı korkuluk"); [rl.box("rail_post", x-35, x+35, -3480, -3420, 2290, 3290) for x in (-760, 660, 2060, 3440)]; rl.box("deck_rail", -3480, -3420, -3400, 3400, 3280, 3350); [rl.box("rail_post", -3480, -3420, y-35, y+35, 2290, 3290) for y in (-3360, 0, 3360)]
    k = c.part("beacon", "ikaz lambası", RED); k.box("beacon", -170, 170, -170, 170, H+900, H+1250, note="Tepe ikaz lambası"); c.move("beacon", ["beacon"], "pulse", (0, 0, H+1070), (0, 0, 1), .15, 1)
    fl = c.part("floods", "aydınlatma", LAMP); [fl.box("flood", x-230, x+230, -1960, -1860, 10180, 10460, note="Aydınlatma" if x < 0 else "") for x in (-1250, 1250)]; fa = c.part("flood_arm", "lamba kolu", DARK, steel=True); fa.box("flood_arm", -1500, 1500, -1860, -1760, 10440, 10560, note="Lamba kolu"); [fa.box("flood_hang", x-50, x+50, -1860, -1240, 10560, 10690) for x in (-1420, 1420)]
    return c

# ---------- yol üstü kemer
def arch():
    c = Prop("arch", "Yıkık taş kapı kemeri", HERO, "solid")   # iç açıklık 15,6 x 8,9 m (yanda 6,9 m); sağ üst köşesi yıkılmış
    A = c.part("stone_a", "kesme taş", S1); B = c.part("stone_b", "koyu kesme taş", S2); D = c.part("stone_c", "gölgeli taş", S3); L = c.part("stone_d", "açık taş", S4)
    X0 = 7800
    for s in (-1, 1):
        x = lambda a, b: (min(s*a, s*b), max(s*a, s*b)); D.box("plinth", *x(X0-20, X0+3900), -2250, 2250, 0, 900, note="Kaide taşı" if s < 0 else "")
        for i, (z0, z1) in enumerate(((910,2250),(2260,3600),(3610,4950),(4960,6300))):
            P, Q = (A, B) if i % 2 == 0 else (B, A); m = X0+(1500 if i % 2 else 2100); o = X0+3480-(120 if i % 2 else 0)
            P.box("course", *x(X0+60, m-12), -1800, 1800, z0, z1, note="Duvar sırası" if i == 0 and s < 0 else ""); Q.box("course", *x(m+12, o), -1760, 1760, z0, z1)
        L.box("impost", *x(X0-20, X0+3650), -2000, 2000, 6310, 6900, note="Üzengi taşı" if s < 0 else ""); D.box("pilaster", *x(X0+1300, X0+2300), -2060, -1810, 910, 6300, note="Önde yarım ayak" if s < 0 else "")
    n, r0, r1, cz = 11, 9100, 10900, 6900-math.sqrt(9100**2-7800**2); a0 = math.acos(7800/9100)   # basık kemer
    for i in range(n):
        t0, t1 = a0+(math.pi-2*a0)*i/n+.0012, a0+(math.pi-2*a0)*(i+1)/n-.0012; e = 300 if i == 5 else 0
        f = lambda t, r: (r*math.cos(t), cz+r*math.sin(t)); (L if i == 5 else A if i % 2 else B).py("voussoir", ccw([f(t0, r0), f(t1, r0), f(t1, r1+e), f(t0, r1+e)]), -1500-e*.6, 1500+e*.6, note="Kemer taşı" if i in (0, 1, 5) else "")
    for i, (P, x0, x1, z0, z1) in enumerate(((A,-11050,-8650,6910,8150),(B,-10950,-7500,8160,9400),(A,-10950,-8700,9410,10650),(B,-8676,-5700,9750,10650),(L,-11200,-4300,10660,11150),(A,-10800,-9300,11160,12250),(B,-8000,-6700,11160,11950),(B,8650,11050,6910,8150),(A,7500,10300,8160,9250),(D,8300,9600,9260,9900))): P.box("spandrel", x0, x1, -1400, 1400, z0, z1, note="Kemer üstü duvar" if i == 0 else "")
    g = c.part("relief", "geometrik kabartma", S3)
    for i in range(5): x = -10300+i*1250; g.py("relief", [(x,10760),(x+420,10760),(x+620,11060),(x+200,11060)], -1450, -1390, note="Eğik kabartma" if i == 0 else "")
    k = c.part("fallen", "düşmüş bloklar", S2); [tilted(k, "fallen", x, y, 0, w, d, h, dg, "Düşmüş taş blok" if i == 0 else "") for i, (x, y, w, d, h, dg) in enumerate(((13000,-1500,1900,1300,1100,14),(12700,900,1300,1200,1000,-22),(14300,300,1100,1000,900,38),(-12900,-1100,1300,1200,950,-12)))]; k.box("fallen", 12300, 13700, -900, 300, 1560, 2300)
    drift(c, 12600, -200, 2700, 2900, 420, 3); drift(c, -12100, 200, 1900, 2700, 380, 8, False); return c

# ---------- büyük
def mesa():
    c = Prop("mesa", "Katmanlı kaya", BIG, "solid"); cols = {"low": ("koyu taban", K1), "rust": ("pas katman", K2), "clay": ("kil katman", K3), "sand": ("kum taşı bandı", K4)}; P = {k: c.part(k, t, h) for k, (t, h) in cols.items()}; seen = set()
    A, A2 = crag(4700, 3700, 10, 12, .34), crag(4600, 3600, 9, 27, .36); B, B2 = crag(2700, 2400, 8, 5, .34), crag(2600, 2300, 8, 44, .36)
    for k, q, z0, a, z1, b, x, y in (("low",A,0,1.05,1500,.86,-1300,500),("sand",A,1500,.8,1900,.78,-1300,500),("rust",A2,1900,.84,4700,.72,-1300,500),("clay",A,4700,.68,5400,.67,-1300,500),("low",A2,5400,.7,7300,.6,-1300,500),("sand",A2,7300,.56,7700,.55,-1300,500),("rust",A,7700,.6,9300,.5,-1300,500),
        ("low",B,0,1.0,1300,.8,3400,-300),("sand",B,1300,.74,1650,.72,3400,-300),("rust",B2,1650,.8,3700,.66,3400,-300),("clay",B,3700,.6,4200,.59,3400,-300),("low",B2,4200,.66,5600,.52,3400,-300)):
        slab(P[k], "layer", q, z0, a, z1, b, x, y, "" if k in seen else cols[k][0].capitalize()); seen.add(k)
    r = c.part("rubble", "dökülen kayalar", K3); [boulder(r, x, y, 0, q, h, sd, "Düşmüş kaya" if i == 0 else "") for i, (x, y, q, h, sd) in enumerate(((1200,-3700,1000,1000,3),(-3500,-3900,750,700,9),(5700,-2100,650,560,14)))]; return c

def windpump():
    c = Prop("windpump", "Rüzgâr pompası", BIG, "topple"); H, B, T = 9000, 1500, 330; at = lambda z: B+(T-B)*z/H
    l = c.part("legs", "kule ayakları", STEEL, steel=True); [strut(l, "leg", (sx*B, sy*B, 0), (sx*T, sy*T, H), 170, note="Kule ayağı" if k == 0 else "") for k, (sx, sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))]
    r = c.part("rings", "yatay kuşaklar", DARK, steel=True)
    for z in (2500, 5000, 7200):
        q = at(z)
        for s in (-1, 1): r.box("ring", -q-120, q+120, s*q-50, s*q+50, z, z+120, note="Yatay kuşak" if z == 2500 and s < 0 else ""); r.box("ring_side", s*q-50, s*q+50, -q-120, q+120, z+130, z+250)
    b = c.part("braces", "çapraz çubuklar", STEEL, steel=True)
    for i, (z0, z1) in enumerate(((200,2500),(2700,5000),(5250,7200))):
        a0, a1, s = at(z0), at(z1), 1 if i % 2 else -1
        for f in (-1, 1): strut(b, "brace", (s*f*a0, f*a0, z0), (-s*f*a1, f*a1, z1), 80, note="Çapraz çubuk" if i == 0 and f < 0 else ""); strut(b, "brace_side", (f*a0, -s*f*a0, z0), (f*a1, s*f*a1, z1), 80)
    d = c.part("deck", "bakım platformu", WOOD2); d.box("deck", -760, 760, -760, 760, 8650, 8800, note="Bakım platformu")
    n = c.part("nacelle", "dişli kutusu", DARK, steel=True); n.box("mast", -130, 130, -130, 130, 8750, 10100, note="Mil yatağı"); n.box("gearbox", -260, 260, -1050, 500, 9850, 10350, note="Dişli kutusu"); n.box("tail_boom", -60, 60, 480, 2300, 10050, 10170, note="Kuyruk kolu")
    v = c.part("tail", "kuyruk kanadı", RUST); v.px("tail", [(2000,9650),(3700,9450),(3700,10750),(2000,10550)], -40, 40, note="Rüzgâra döndüren kuyruk"); v2 = c.part("tail_band", "kuyruk bandı", WHITE); v2.px("tail_band", [(2500,9592),(2850,9550),(2850,10648),(2500,10608)], -52, 52, note="Beyaz bant")
    Z = 10100; p = c.part("blades", "sac pervane", "#B9C0C9")
    for i in range(12):
        t = 2*math.pi*i/12; e = lambda r, w: (r*math.cos(t)-w*math.sin(t), Z+r*math.sin(t)+w*math.cos(t)); o = i % 2; p.py("blade", [e(520,-95), e(2150,-400), e(2150,400), e(520,95)], -1230 if o else -1275, -1190 if o else -1235, note="Sac kanat" if i == 0 else "")
    h = c.part("hub", "göbek ve çember", DARK, steel=True); h.py("hub", ngon(330, 8, 0, Z), -1340, -1000, note="Pervane göbeği")
    for i in range(6):
        t = [2*math.pi*(i+j)/6 for j in (0, 1)]; e = lambda r, a: (r*math.cos(a), Z+r*math.sin(a)); h.py("hoop", [e(1420,t[0]), e(1520,t[0]), e(1520,t[1]), e(1420,t[1])], -1180, -1120, note="Kanatları bağlayan çember" if i == 0 else "")
    c.move("rotor", ["blades", "hub"], "spin", (0, -1200, Z), (0, 1, 0), 70)
    k = c.part("rod", "pompa mili", BLACK, steel=True); k.box("rod", -45, 45, -45, 45, 0, 8700, note="Kuyuya inen mil")
    w = c.part("trough", "beton su teknesi", CONC); w.taper("trough", (1900,3700,-650,650), 0, (1800,3800,-750,750), 750, "Beton su teknesi"); q = c.part("water", "su", "#4E8A98"); q.box("water", 1930, 3670, -620, 620, 700, 790, note="Teknedeki su"); j = c.part("pipe", "su borusu", RUST, steel=True); j.box("pipe", 0, 2300, -40, 40, 1100, 1190, note="Tekneye giden boru"); j.box("spout", 2210, 2300, -40, 40, 850, 1100, note="Musluk ağzı"); return c

def station():
    c = Prop("station", "Yakıt ikmal noktası", BIG, "break")
    g = c.part("apron", "beton zemin", CONC); g.box("apron", -6400, 6400, -5000, 5000, 0, 150, note="Beton zemin")
    b = c.part("house", "düz çatılı bina", S4); b.box("wall_left", -5000, -800, 1200, 4700, 150, 3700, note="Bina kütlesi"); b.box("wall_right", -790, 2600, 1500, 4700, 150, 3200)
    bt = c.part("base_band", "koyu alt bant", BLUE); bt.box("base_band", -5040, 2640, 1160, 1230, 150, 800, note="Koyu alt bant"); bt.box("top_band", -5040, -760, 1130, 1210, 3150, 3500, note="Üst renk bandı")
    r = c.part("parapet", "çatı kenarı", DARK); r.box("parapet", -5150, -700, 1050, 4850, 3700, 3950, note="Çatı kenarı"); r.box("parapet", -690, 2750, 1350, 4850, 3200, 3430)
    f = c.part("panes", "camlar ve kapı", "#1E2A40"); [f.box("window", x, x+1500, 1150, 1240, 1200, 2700, note="Vitrin" if x < -4000 else "") for x in (-4600, -2700)]; f.box("door", 300, 1500, 1440, 1540, 160, 2500, note="Kapı"); fr = c.part("shutter", "çelik kepenk", STEEL); [fr.box("shutter", 1650, 2450, 1450, 1510, z, z+230, note="Kepenk dilimi" if z < 1000 else "") for z in (900, 1180, 1460, 1740)]
    p = c.part("canopy", "çelik sundurma", WHITE); p.box("canopy", -5000, 3200, -4300, 700, 4650, 5000, note="Çelik sundurma"); pe = c.part("fascia", "sundurma alnı", RED); pe.box("fascia", -5060, 3260, -4370, -4290, 4600, 5080, note="Kırmızı alın"); pe.box("fascia", 3190, 3270, -4280, 700, 4600, 5080); ps = c.part("stripes", "alın blokları", WHITE); [ps.py("fascia_mark", [(x,4680),(x+300,4680),(x+520,5000),(x+220,5000)], -4400, -4360, note="Eğik blok" if x < -4000 else "") for x in (-4700, -4150, -3600)]
    z = c.part("posts", "sundurma direkleri", STEEL, steel=True); [z.box("post", x-140, x+140, y-140, y+140, 150, 4650, note="Direk" if x < 0 and y < -3000 else "") for x in (-4200, 2400) for y in (-3500, -100)]
    n = c.part("island", "pompa adası", CONC2); n.box("island", -3000, 1200, -2400, -1300, 150, 340, note="Pompa adası"); [n.box("bollard", x-90, x+90, -1940, -1760, 340, 1150) for x in (-2850, 1050)]
    m = c.part("pumps", "yakıt pompaları", RED); y2 = c.part("dials", "pompa ekranı", BLACK)
    for x in (-1900, 100): m.box("pump", x-420, x+420, -2150, -1550, 340, 2150, note="Köşeli pompa" if x < 0 else ""); y2.box("dial", x-320, x+320, -2180, -1520, 1450, 1950, note="Pompa ekranı" if x < 0 else "")
    s = c.part("sign_pole", "tabela direği", DARK, steel=True); s.box("pole", 4700, 5900, -3900, -3600, 150, 6900, note="Dikey tabela gövdesi"); o = c.part("sign", "tabela blokları", RED); o.box("sign_top", 4640, 5960, -3970, -3530, 5700, 6950, note="Üst blok"); q = c.part("sign_mark", "geometrik işaret", WHITE); q.py("mark", [(4900,5950),(5250,5950),(5650,6700),(5300,6700)], -4010, -3490, note="Eğik işaret"); [q.box("price_bar", 4820, 5780, -3930, -3570, zz, zz+260, note="Fiyat satırı" if zz < 3500 else "") for zz in (3300, 3900, 4500)]
    x = c.part("tank", "su deposu", STEEL); x.cyl("tank", 1050, 150, 3000, 10, 4700, 2900, "Çelik depo"); x.cone("tank_roof", 1100, 3000, 300, 3400, 10, 4700, 2900, "Depo çatısı"); a = c.part("cooler", "çatı kliması", CONC2); a.box("cooler", -3900, -2500, 2200, 3500, 3955, 4550, note="Çatı kliması"); return c

def pumpjack():
    c = Prop("pumpjack", "Petrol pompası", BIG, "topple")
    b = c.part("pad", "beton kaide", CONC2); b.box("pad", -4300, 3300, -1300, 1300, 0, 350, note="Beton kaide"); s = c.part("skid", "çelik şasi", DARK, steel=True); [s.box("skid", -4100, 1600, y-140, y+140, 350, 700, note="Şasi kirişi" if y < 0 else "") for y in (-700, 700)]; [s.box("skid_tie", x-120, x+120, -560, 560, 380, 660) for x in (-3900, -1700, 1400)]
    a = c.part("post", "A ayak", BLUE, steel=True); [bary(a, "samson", (x, 700), (0, 5100), 300, y-130, y+130, "A ayak" if x < 0 and y < 0 else "") for x, y in ((-1300,-700),(1300,-700),(-1300,700),(1300,700))]; a.box("post_tie", -720, 720, -570, 570, 2700, 2900); a.box("saddle", -330, 330, -840, 840, 5000, 5250, note="Yatak")
    w = c.part("beam", "salınan kiriş", BLUE, steel=True); w.py("beam", ccw([(-3700,5500),(-3700,5900),(0,6150),(3000,5950),(3000,5550),(0,5300)]), -190, 190, note="Salınan kiriş"); w.box("bearing", -260, 260, -420, 420, 5270, 5520)
    R = 3500; h = c.part("head", "kavisli kiriş başı", YELLOW); arc = [(R*math.cos(math.radians(t)), 5720+R*math.sin(math.radians(t))) for t in (-24, -12, 0, 12, 24)]; h.py("head", ccw([(2700,4750)]+arc+[(2700,6700)]), -260, 260, note="Kavisli kiriş başı")
    p = c.part("pitman", "itme kolları", STEEL, steel=True); [bary(p, "pitman", (-2920, 1900), (-3400, 5600), 180, y-50, y+50, "İtme kolu" if y < 0 else "") for y in (-560, 560)]; p.box("equalizer", -3560, -3240, -620, 620, 5480, 5700)
    rd = c.part("cables", "çelik halat ve mil", BLACK, steel=True); [rd.box("bridle", 3440, 3480, y-25, y+25, 2600, 5800, note="Çelik halat" if y < 0 else "") for y in (-150, 150)]; rd.box("carrier", 3360, 3560, -260, 260, 2480, 2620); rd.cyl("rod", 50, 1300, 2500, 6, 3460, 0, note="Cilalı mil"); c.move("beam_swing", ["beam", "head", "pitman", "cables"], "swing", (0, 0, 5300), (0, 1, 0), 7, .3)
    k = c.part("crank", "karşı ağırlık", RED); [k.py("weight", ccw([(-3150,1900),(-2650,1900),(-2350,1050),(-2500,850),(-3300,850),(-3450,1050)]), y-130, y+130, note="Karşı ağırlık" if y < 0 else "") for y in (-820, 820)]; k.py("shaft", ngon(150, 6, -2900, 1800), -900, 900, note="Krank mili"); c.move("crank", ["crank"], "spin", (-2900, 0, 1800), (0, 1, 0), 108)
    g = c.part("gearbox", "dişli kutusu ve motor", DARK); g.box("gearbox", -3400, -2350, -480, 480, 700, 2300, note="Dişli kutusu"); g.box("motor", -2000, -1500, -380, 380, 700, 1300, note="Motor"); gd = c.part("guard", "kayış koruması", YELLOW); gd.py("belt_guard", ccw([(-3100,1500),(-2700,2150),(-1650,1450),(-1650,800),(-2600,800)]), -680, -560, note="Kayış koruması")
    v = c.part("wellhead", "kuyu başı", RED); v.cyl("casing", 300, 350, 800, 8, 3460, 0, note="Kuyu başı"); v.cyl("stuffing", 170, 800, 1350, 8, 3460, 0); vp = c.part("flowline", "çıkış borusu", STEEL, steel=True); vp.px("flow_flange", ngon(170, 6, 0, 950), 3700, 3780); vp.box("flow_pipe", 3500, 4500, -90, 90, 860, 1040, note="Çıkış borusu"); vp.box("flow_down", 4320, 4500, -90, 90, 0, 870)
    f = c.part("fence", "koruma korkuluğu", WHITE, steel=True); [f.box("fence_rail", -4200, 1600, -1250, -1190, zz, zz+70, note="Korkuluk" if zz < 1000 else "") for zz in (850, 1350)]; [f.box("fence_post", x-40, x+40, -1255, -1185, 350, 1420) for x in (-4150, -2230, -340, 1560)]; return c

# ---------- orta
def watertank():
    c = Prop("watertank", "Su tankı", MEDIUM, "topple"); Z = 3600
    f = c.part("pads", "beton pabuçlar", CONC2); [f.box("pad", x-380, x+380, y-380, y+380, 0, 250, note="Beton pabuç" if x < 0 and y < 0 else "") for x in (-1700, 1700) for y in (-1350, 1350)]
    l = c.part("legs", "çelik ayaklar", RUST, steel=True); [l.box("leg", x-120, x+120, y-120, y+120, 250, Z-280, note="Çelik ayak" if x < 0 and y < 0 else "") for x in (-1700, 1700) for y in (-1350, 1350)]; [l.box("leg_beam", -2300, 2300, y-130, y+130, Z-280, Z-10, note="Taşıyıcı kiriş" if y < 0 else "") for y in (-1350, 0, 1350)]
    b = c.part("braces", "çaprazlar", DARK, steel=True)
    for y in (-1350, 1350): bary(b, "brace", (-1600, 500), (1600, Z-450), 130, y-40, y+40, "Ayak çaprazı" if y < 0 else ""); bary(b, "brace", (1600, 500), (-1600, Z-450), 130, y+45, y+110)
    [barx(b, "side_brace", (-1250, 500), (1250, Z-450), 130, x-40, x+40) for x in (-1700, 1700)]
    t = c.part("panels", "modüler çelik tank", "#A9B3BD"); [t.box("panel", x*2300 if x < 0 else 6, -6 if x < 0 else 2300, -1750, 1750, z, z+1190, note="Çelik tank gövdesi" if x < 0 and z == Z else "") for x in (-1, 1) for z in (Z, Z+1200)]
    r = c.part("ribs", "panel kaburgaları", STEEL, steel=True)
    for i, z in enumerate((Z-20, Z+1130, Z+2340)): r.box("rib", -2360, 2360, -1810, 1810, z, z+110, note="Yatay kuşak" if i == 0 else "")
    for x in (-1150, 0, 1150): r.box("rib_post", x-45, x+45, -1800, -1745, Z+60, Z+2380, note="Dikey kaburga" if x < -1000 else ""); r.box("rib_post", x-45, x+45, 1745, 1800, Z+60, Z+2380)
    o = c.part("mark", "mavi blok", BLUE); o.py("mark", [(-1100,Z+250),(-500,Z+250),(300,Z+1000),(-300,Z+1000)], -1780, -1745, note="Eğik mavi blok"); o.py("mark", [(0,Z+250),(200,Z+250),(1000,Z+1000),(800,Z+1000)], -1780, -1745)
    h = c.part("hatch", "kapak ve havalandırma", DARK); h.box("hatch", 900, 1700, 200, 1000, Z+2450, Z+2620, note="Kapak"); h.cyl("vent", 160, Z+2440, Z+2900, 6, -1200, 400, note="Havalandırma")
    p = c.part("riser", "boru ve merdiven", STEEL, steel=True); p.cyl("riser", 150, 0, Z-10, 8, 600, 600, note="İniş borusu"); [p.box("ladder_side", 2400, 2470, y, y+60, 0, Z+3000, note="Merdiven" if y < 0 else "") for y in (-280, 220)]; [p.box("rung", 2410, 2460, -230, 230, z, z+55) for z in range(450, Z+2800, 750)]
    v = c.part("valve", "vana çarkı", RED); v.py("valve", ngon(300, 8, 600, 1500), 380, 440, note="Vana çarkı"); c.move("valve", ["valve"], "spin", (600, 410, 1500), (0, 1, 0), 200, 1, "hit"); return c

def checktent():
    c = Prop("checktent", "Ralli kontrol çadırı", MEDIUM, "break")
    p = c.part("poles", "direkler", DARK, steel=True); [p.box("pole", x-50, x+50, y-50, y+50, 0, 2650, note="Çadır direği" if x < -2000 and y < 0 else "") for x in (-2900, 0, 2900) for y in (-1650, 1650)]; [p.box("pole_foot", x-170, x+170, y-170, y+170, 0, 60) for x in (-2900, 2900) for y in (-1650, 1650)]
    r = c.part("roof_white", "beyaz çatı", WHITE); r2 = c.part("roof_red", "kırmızı çatı", RED)
    for q, x0, x1, n in ((r2,-3050,-8,"Kırmızı çatı"),(r,8,3050,"Beyaz çatı")): m = (x0+x1)/2; q.taper("roof", (x0,x1,-1850,1850), 2900, (m-90,m+90,-90,90), 4150, n)
    [q.box("valance", x0, x1, -1850, 1850, 2600, 2895, note="Çatı eteği" if x0 < 0 else "") for q, x0, x1 in ((r,-3050,-8),(r2,8,3050))]; c.move("roof", ["roof_white", "roof_red"], "swing", (0, 0, 2650), (0, 1, 0), .7, .7)
    b = c.part("wall", "arka perde", BLUE); b.box("back_wall", -2850, 2850, 1690, 1740, 120, 2590, note="Arka perde"); b.px("side_wall", ccw([(-300,120),(1600,120),(1600,2590),(300,2590)]), -2990, -2950, note="Yan perde")
    t = c.part("table", "kontrol masası", WOOD); t.box("table_top", -2300, 700, -1250, -450, 880, 960, note="Kontrol masası"); [t.box("table_leg", x-40, x+40, y-40, y+40, 0, 885) for x in (-2200, 600) for y in (-1170, -530)]; tc = c.part("table_cloth", "masa örtüsü", WHITE); tc.box("table_cloth", -2320, 720, -1290, -1255, 330, 965, note="Masa önü"); ts = c.part("table_mark", "eğik bloklar", RED); [ts.py("table_mark", [(x,400),(x+240,400),(x+520,880),(x+280,880)], -1325, -1288, note="Eğik blok" if x < -2000 else "") for x in (-2150, -1550, -950, -350)]
    k = c.part("clock", "süre göstergesi", BLACK); k.box("clock", 1100, 2700, -1720, -1500, 1500, 2150, note="Süre göstergesi"); k.box("clock_leg", 1330, 1400, -1650, -1580, 0, 1505); k.box("clock_leg", 2400, 2470, -1650, -1580, 0, 1505); kd = c.part("clock_digits", "ışıklı süre", YELLOW)
    G = {"0": "abcdef", "2": "abged", "4": "fgbc", "7": "abc"}; S = {"a": (0,220,360,420), "g": (0,220,180,240), "d": (0,220,0,60), "f": (0,60,180,420), "e": (0,60,0,240), "b": (160,220,180,420), "c": (160,220,0,240)}
    for i, (x, ch) in enumerate(zip((1200, 1510, 1980, 2290), "0247")):
        for j, q in enumerate(G[ch]): u0, u1, v0, v1 = S[q]; kd.box("clock_bar", x+u0, x+u1, -1750, -1715, 1615+v0, 1615+v1, note="Işıklı süre" if i+j == 0 else "")
    [kd.box("clock_colon", 1830, 1880, -1750, -1715, zz, zz+60) for zz in (1700, 1880)]
    c.move("clock_light", ["clock_digits"], "pulse", (1900, -1730, 1835), (0, 1, 0), .02, 1)
    g = c.part("gear", "telsiz ve sandık", OLIVE); g.box("radio", -2100, -1500, -1050, -650, 965, 1300, note="Telsiz"); g.box("case", 1300, 2500, 500, 1300, 0, 650, note="Malzeme sandığı"); g.box("case", 1500, 2350, 600, 1200, 655, 1150); gl = c.part("case_bands", "sandık kuşakları", DARK); gl.box("case_band", 1290, 2510, 490, 1310, 270, 370, note="Sandık kuşağı")
    m = c.part("mast", "telsiz direği", STEEL, steel=True); m.box("mast", -3130, -3060, 1700, 1770, 0, 5600, note="Telsiz direği"); f = c.part("flag", "kontrol bayrağı", YELLOW); f.box("flag", -3060, -1960, 1722, 1748, 4850, 5550, note="Kontrol bayrağı"); c.move("flag", ["flag"], "swing", (-3095, 1735, 5200), (0, 0, 1), 16, .8); return c

def ruin():
    c = Prop("ruin", "Yıkık sütunlar", MEDIUM, "break"); a = c.part("floor", "taş döşeme", S3); a.box("floor", -3000, 900, -1300, 1500, 0, 260, note="Taş döşeme"); a.box("floor", 915, 3000, -1300, 1100, 0, 240)
    s = c.part("drums", "sütun tamburları", S1); s2 = c.part("drums_dark", "koyu tamburlar", S2); L = c.part("capitals", "kaide ve başlık", S4)
    for i, (x, n, z0) in enumerate(((-2250,4,260),(-150,3,260),(2050,1,240))):
        L.box("column_base", x-620, x+620, -620, 620, z0+2, z0+300, note="Sütun kaidesi" if i == 0 else ""); z = z0+304
        for j in range(n): (s2 if (i+j) % 2 else s).cone("drum", 480-j*14, z, 470-j*14, z+1040, 9, x+(35 if j % 2 else -20), 0, note="Sütun tamburu" if i < 2 and j == 0 else ""); z += 1046
        if i == 0: L.taper("capital", (x-460,x+460,-460,460), z, (x-680,x+680,-680,680), z+380, "Sütun başlığı"); L.box("abacus", x-740, x+740, -740, 740, z+384, z+580)
    s.box("lintel", -2980, -1180, -560, 560, 5315, 5950, note="Kalan taş kiriş")
    w = c.part("wall", "arka duvar", S2); [w.box("wall_block", x0, x1, 900, 1440, z0, z1, note="Duvar taşı" if i == 0 else "") for i, (x0, x1, z0, z1) in enumerate(((-2900,-1650,265,1100),(-1635,-300,265,1100),(-285,860,265,1100),(-2900,-2200,1110,1950),(-2185,-900,1110,1950),(-2900,-1750,1960,2700)))]
    f = c.part("fallen", "devrilmiş tamburlar", S1); [f.py("fallen_drum", ngon(460, 9, x, 455), y0, y1, note="Devrilmiş tambur" if x < 1500 else "") for x, y0, y1 in ((1050,-2700,-1650),(2250,-2500,-1500))]; tilted(f, "fallen_block", 3700, 200, 0, 1200, 1000, 700, 24, "Düşmüş blok"); tilted(f, "fallen_block", -3500, -900, 0, 900, 800, 600, -18); drift(c, 2700, 600, 1700, 1500, 330, 6); return c

def fueltank():
    c = Prop("fueltank", "Yakıt tankı", MEDIUM, "burst"); Z = 1850   # büyük olay: parlar
    b = c.part("pad", "beton taban", CONC2); b.box("pad", -3000, 3000, -1400, 1400, 0, 220, note="Beton taban"); s = c.part("saddles", "çelik mesnetler", DARK, steel=True); [s.px("saddle", ccw([(-1150,220),(-900,1700),(900,1700),(1150,220)]), x-170, x+170, note="Tank mesnedi" if x < 0 else "") for x in (-1700, 1700)]
    t = c.part("tank", "yatay tank", WHITE); g = lambda r: ngon(r, 12, 0, Z); t.px("tank", g(1150), -2350, 2350, note="Yatay çelik tank"); t.loft("tank_end", "yz(2350)", g(1150), "yz(2750)", g(700), note="Bombeli uç"); t.loft("tank_end", "yz(-2750)", g(700), "yz(-2350)", g(1150))
    r = c.part("bands", "kırmızı kuşaklar", RED); [r.px("band", g(1185), x-150, x+150, note="Kırmızı kuşak" if x < 0 else "") for x in (-1150, 1150)]; m = c.part("strap_steel", "çelik çemberler", STEEL, steel=True); [m.px("strap", g(1175), x-60, x+60, note="Çelik çember" if x < 0 else "") for x in (-2100, 2100)]
    w = c.part("mark", "yanıcı madde işareti", YELLOW); w.py("mark", [(0,1450),(520,1970),(0,2490),(-520,1970)], -1245, -1100, note="Sarı eşkenar işaret"); wi = c.part("mark_in", "işaret çerçevesi", BLACK); wi.py("mark_in", [(0,1630),(340,1970),(0,2310),(-340,1970)], -1270, -1240, note="Koyu iç blok")
    k = c.part("walk", "üst yürüme yolu", DARK, steel=True); k.box("walk", -2200, 2200, -350, 350, 2960, 3050, note="Üst yürüme yolu"); k.box("manhole", -350, 350, -300, 300, 3050, 3230, note="Dolum kapağı"); h = c.part("rails", "sarı korkuluk", YELLOW, steel=True); h.box("rail", -2200, 2200, 290, 350, 3800, 3870, note="Sarı korkuluk"); [h.box("rail_post", x-35, x+35, 290, 350, 3040, 3810) for x in (-2160, 0, 2160)]
    d = c.part("ladder", "merdiven", STEEL, steel=True); [d.box("ladder_side", x, x+55, -1420, -1360, 0, 3050, note="Merdiven" if x < 1800 else "") for x in (1720, 2160)]; [d.box("rung", 1760, 2170, -1412, -1368, z, z+50) for z in range(400, 3000, 520)]; d.box("ladder_top", 1720, 2215, -1420, -340, 2965, 3045)
    p = c.part("pump", "pompa ve hat", RED); p.box("pump", -3000, -2350, -1250, -650, 220, 1050, note="Pompa grubu"); q = c.part("pipework", "borular", STEEL, steel=True); q.box("pipe", -2780, -2640, -1000, -860, 1050, 1500, note="Emiş borusu"); q.box("pipe", -2780, -2640, -1000, -100, 1500, 1640); q.box("gauge_post", -2500, -2440, -1100, -1040, 1040, 1400); ga = c.part("gauge", "basınç göstergesi", BLACK); ga.py("gauge", ngon(170, 8, -2470, 1500), -1130, -1020, note="Basınç göstergesi"); return c

def pipeline():
    c = Prop("pipeline", "Boru hattı ve vana", MEDIUM, "break")
    s = c.part("supports", "beton mesnetler", CONC2); [s.taper("support", (x-300,x+300,-900,900), 0, (x-220,x+220,-780,780), 620, "Beton mesnet" if x < -2000 else "") for x in (-2500, 0, 2500)]
    p = c.part("pipe_big", "ana boru", RUST); p.px("pipe_big", ngon(360, 10, -330, 980), -3100, -520, note="Ana boru"); p.px("pipe_big", ngon(360, 10, -330, 980), 520, 3100); q = c.part("pipe_small", "ikinci boru", STEEL); q.px("pipe_small", ngon(230, 8, 480, 850), -3100, 3100, note="İkinci boru")
    f = c.part("flanges", "flanşlar", DARK); [f.px("flange", ngon(500, 10, -330, 980), x-70, x+70, note="Flanş" if x < -2500 else "") for x in (-3020, -590, 590, 3020)]; [f.box("clamp", x-60, x+60, 230, 730, 600, 1110) for x in (-2500, 2500)]
    v = c.part("valve_body", "vana gövdesi", BLUE); v.box("valve_body", -515, 515, -800, 140, 600, 1420, note="Vana gövdesi"); v.taper("bonnet", (-330,330,-600,-60), 1420, (-160,160,-450,-210), 2100, "Vana boynu"); st = c.part("stem", "vana mili", STEEL, steel=True); st.cyl("stem", 55, 2090, 2560, 6, 0, -330, note="Vana mili")
    w = c.part("wheel", "vana çarkı", RED); A, B = ngon(560, 10, 0, -330), ngon(440, 10, 0, -330)
    for i in range(10): j = (i+1) % 10; w.pz("wheel_rim", ccw([A[i], A[j], B[j], B[i]]), 2380, 2470, note="Vana çarkı" if i == 0 else "")
    w.box("wheel_bar", -470, 470, -370, -290, 2390, 2460); w.box("wheel_bar", -40, 40, -800, 140, 2390, 2460); c.move("wheel", ["wheel"], "spin", (0, -330, 2425), (0, 0, 1), 220, 1, "hit")
    g = c.part("gauge", "basınç göstergesi", WHITE); g.py("gauge", ngon(190, 8, 1400, 1800), -400, -260, note="Basınç göstergesi"); st.box("gauge_pipe", 1370, 1430, -360, -300, 1300, 1640); m = c.part("marks", "akış yönü işaretleri", YELLOW)
    [m.py("flow_mark", ccw([(x,840),(x+130,840),(x+300,980),(x+130,1120),(x,1120),(x+170,980)]), -712, -670, note="Akış yönü" if x < -2000 else "") for x in (-2150, -1750, 1500, 1900)]; return c

# ---------- küçük
def cactus():
    c = Prop("cactus", "Kaktüs", SMALL, "break"); b = c.part("trunk", "oluklu gövde", GREEN); a = c.part("arms", "kollar", GREEN2)
    u = [((1 if i % 2 else .8)*math.cos(math.pi*i/6), (1 if i % 2 else .8)*math.sin(math.pi*i/6)) for i in range(12)]; q = lambda r: [(r*round(x, 3), r*round(y, 3)) for x, y in u]
    for i, (z0, z1, r0, r1) in enumerate(((0,2300,470,540),(2306,4900,540,460),(4906,5400,460,220))): b.loft("trunk", f"xy({z0})", q(r0), f"xy({z1})", q(r1), note="Dikine oluklu gövde" if i == 0 else "")
    a.px("elbow", ngon(230, 6, 0, 1900), 300, 1400, note="Sağ dirsek"); a.px("elbow", ngon(210, 6, 0, 2800), -1300, -300, note="Sol dirsek")
    for x, z0, z1, r in ((1280,1690,3800,290),(-1170,2600,4250,265)): a.cyl("arm", r, z0, z1, 7, x, 0, note="Kol" if x > 0 else ""); a.cone("arm_tip", r, z1, r*.45, z1+280, 7, x)
    s = c.part("scar", "kurumuş dip", WOOD); s.cone("scar", 530, 0, 480, 420, 8, note="Kurumuş dip"); g = c.part("stones", "dipteki taşlar", K2); [boulder(g, x, y, 0, r, h, sd, "Dip taşı" if x < 0 else "", 6) for x, y, r, h, sd in ((-750,-350,330,300,4),(620,-560,240,210,9))]; return c

def shrub():
    c = Prop("shrub", "Kuru çalı", SMALL, "break")
    def leaves(name, col, n, ph, rb, wb, mid, tip, note):
        """Dar dip, geniş orta, sivri uç. mid ve tip = (yarıçap, yükseklik, genişlik)."""
        p = c.part(name, "yapraklar", col)
        for i in range(n):
            t = 2*math.pi*(i+ph)/n; C, S = math.cos(t), math.sin(t); u = [(.45*C, .45*S), (-S, C), (-.45*C, -.45*S), (S, -C)]; k = 1+.18*((i*7) % 3-1)
            q = lambda r, w: [(round(r*C, 2)+w*round(a, 3), round(r*S, 2)+w*round(b, 3)) for a, b in u]
            p.loft("leaf", "xy(0)", q(rb, wb), f"xy({mid[1]*k:g})", q(mid[0]*k, mid[2]), note=note if i == 0 else ""); p.loft("leaf_tip", f"xy({mid[1]*k:g})", q(mid[0]*k, mid[2]), f"xy({tip[1]*k:g})", q(tip[0]*k, tip[2]))
    leaves("outer", OLIVE, 8, 0, 300, 80, (720,430,115), (1350,820,12), "Dışa yatan kuru yaprak"); leaves("inner", "#97925A", 6, .5, 150, 65, (360,780,100), (720,1450,10), "Dik duran yaprak"); s = c.part("stones", "dipteki taş", K2); boulder(s, 900, -500, 0, 260, 240, 5, "Dip taşı", 6); return c

def signpost():
    c = Prop("signpost", "Rota yön levhası", SMALL, "break")
    p = c.part("posts", "çelik direkler", STEEL, steel=True); [p.box("post", x-50, x+50, -40, 60, 0, 3500, note="Çelik direk" if x < 0 else "") for x in (-620, 620)]; b = c.part("board", "beyaz levha", WHITE); b.box("board", -1050, 1050, -110, -45, 2050, 3400, note="Beyaz yön levhası"); k = c.part("arrow", "siyah yön oku", BLACK)
    k.box("arrow_shaft", -800, 250, -145, -108, 2570, 2880, note="Yön oku"); k.py("arrow_head", [(230,2290),(820,2725),(230,3160)], -145, -108)
    o = c.part("low_board", "turuncu alt levha", "#F06A1E"); o.box("low_board", -1050, 1050, -110, -45, 1500, 1980, note="Turuncu alt levha"); w = c.part("low_mark", "mesafe blokları", BLACK); [w.py("low_mark", [(x,1570),(x+200,1570),(x+360,1910),(x+160,1910)], -140, -108, note="Eğik blok" if x < -700 else "") for x in (-880, -480, -80, 320)]
    s = c.part("bags", "kum torbaları", S2); [s.taper("sandbag", (x-420,x+420,y-190,y+190), z, (x-330,x+330,y-120,y+120), z+190, "Ağırlık torbası" if i == 0 else "") for i, (x, y, z) in enumerate(((-620,-230,0),(620,-230,0),(-620,260,0),(620,260,0)))]; l = c.part("reflectors", "reflektörler", RED); [l.box("reflector", x-80, x+80, -70, -40, 1150, 1330, note="Reflektör" if x < 0 else "") for x in (-620, 620)]; return c

def barrels():
    c = Prop("barrels", "Varil yığını", SMALL, "burst"); A = ((-640,-120),(20,-200),(680,-120))   # parlar
    b = c.part("drums_blue", "mavi variller", BLUE); r = c.part("drums_rust", "paslı variller", RUST); [q.cyl("drum", 300, 0, 890, 9, x, y, note="Varil" if i < 2 else "") for i, (q, (x, y)) in enumerate(zip((b, r, b), A))]; r.cyl("drum_top", 300, 894, 1784, 9, -330, -150); b.py("drum_lying", ngon(300, 9, 1330, 295.5), -550, 340, note="Yatık varil")
    s = c.part("ribs", "çelik çemberler", DARK); [s.cyl("rib", 314, z, z+50, 9, x, y, note="Çember" if i == 0 else "") for i, (x, y, z) in enumerate([(x, y, z) for x, y in A for z in (430,)]+[(-330,-150,1330)])]
    w = c.part("labels", "uyarı işaretleri", YELLOW); [w.py("label", [(x,z-170),(x+170,z),(x,z+170),(x-170,z)], y-330, y-270, note="Sarı işaret" if i == 0 else "") for i, (x, y, z) in enumerate(((-640,-120,445),(680,-120,445),(-330,-150,1340)))]; k = c.part("caps", "kapaklar", STEEL); [k.cyl("cap", 60, z, z+45, 6, x, y, note="Kapak" if i == 0 else "") for i, (x, y, z) in enumerate(((160,-120,890),(800,-60,890),(-220,-60,1784)))]; return c

def sandfence():
    c = Prop("sandfence", "Kum çiti", SMALL, "break"); p = c.part("posts", "direkler", WOOD2)
    for i, (x, d) in enumerate(((-2900,60),(-970,-40),(970,90),(2900,-30))): strut(p, "post", (x, 60, 0), (x+d, 110, 1650), 130, note="Ahşap direk" if i == 0 else "")
    s = c.part("slats", "dikey çıtalar", WOOD); H = (1350,1420,1300,1380,900,1400,1340,1420,1280,1390,1360,700,1410,1330,1400)
    for i, h in enumerate(H): x = -2720+i*388; lean = (0, 40, -30, 60, -50)[i % 5]; s.py("slat", [(x-60,0),(x+60,0),(x+60+lean,h),(x-60+lean,h)], -48, -8, note="Dikey çıta" if i == 0 else "")
    w = c.part("wires", "bağ telleri", DARK, steel=True); [w.box("wire", -2960, 2960, -6, 30, z, z+38, note="Bağ teli" if z < 500 else "") for z in (380, 1080)]; drift(c, -900, 420, 2300, 700, 420, 4); drift(c, 1900, 380, 1200, 560, 260, 9, False); return c

def rock():
    c = Prop("rock", "Kaya", SMALL, "break"); L = c.part("low", "koyu taban", K1); M = c.part("mid", "pas katman", K2); B = c.part("band", "kum taşı bandı", K4); T = c.part("top", "kil üst", K3); q = crag(1250, 1000, 8, 23, .18); slab(L, "rock_low", q, 0, .96, 480, 1.04, -250, 100, "Kaya tabanı"); slab(M, "rock_mid", q, 480, .98, 1050, .88, -250, 100, "Pas katman"); slab(B, "rock_band", q, 1050, .9, 1200, .88, -250, 100, "Kum taşı bandı"); slab(T, "rock_top", q, 1200, .82, 1700, .5, -250, 100, "Üst katman")
    q2 = crag(680, 620, 7, 41, .14); slab(L, "side_low", q2, 0, 1, 380, .98, 1200, -350); slab(T, "side_top", q2, 380, .92, 900, .5, 1200, -350); boulder(M, -1400, -850, 0, 420, 450, 13, "", 6); drift(c, 300, 950, 1500, 620, 260, 17); return c

def routeflag():
    c = Prop("routeflag", "Rota bayrağı", SMALL, "break"); b = c.part("foot", "beton ağırlık", CONC2); b.taper("base", (-420,420,-420,420), 0, (-300,300,-300,300), 330, "Beton ağırlık"); p = c.part("pole", "esnek direk", STEEL, steel=True); p.cone("pole", 48, 320, 28, 5200, 6, note="Direk")
    f = c.part("flag", "dikey bayrak", RED); f.py("flag", [(60,1300),(900,1500),(900,4300),(700,4850),(350,5120),(60,5150)], -16, 16, note="Dikey bayrak"); w = c.part("flag_marks", "beyaz bloklar", WHITE); [w.py("flag_mark", [(66,z),(894,z+260),(894,z+760),(66,z+500)], -26, 26, note="Eğik beyaz blok" if z < 2500 else "") for z in (2050, 3300)]; c.move("flag", ["flag", "flag_marks"], "swing", (0, 0, 3000), (0, 0, 1), 18, .7)
    s = c.part("stripe", "sarı ayak bandı", YELLOW); s.cyl("stripe", 70, 500, 1000, 6, note="Sarı bant"); return c

ALL = [derrick, arch, mesa, windpump, station, pumpjack, watertank, checktent, ruin, fueltank, pipeline, cactus, shrub, signpost, barrels, sandfence, rock, routeflag]
PLACES = {"derrick": (0, 0), "arch": (24000, 0), "mesa": (-15000, 0), "station": (-30000, 0), "windpump": (43500, 0), "pumpjack": (-24000, -18000), "watertank": (-15500, -18000), "checktent": (-7500, -18000), "ruin": (1500, -18000), "fueltank": (11000, -18000), "pipeline": (19500, -18000),
          "cactus": (-16000, -29000), "shrub": (-12000, -29000), "signpost": (-8500, -29000), "barrels": (-4500, -29000), "sandfence": (1500, -29000), "rock": (8000, -29000), "routeflag": (11500, -29000)}
if __name__ == "__main__": main(ALL, "Çöl çevresi", PLACES)
