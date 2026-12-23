"""Çöl araçları: çöl raidinden beş yarış aracı. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Hepsi iri arazi lastikli, kızaklı ve paçalıklıdır; siluetleri ayrıdır: öne çekik kabinli prototip, düz burunlu raid kamyonu, tavanı stepneli klasik hatch, açık kafesli hafif iki kişilik, kesik tavanlı kısa 4x4.
Kamera arkadan bakar: stepne, süspansiyon, kızak, stop ve egzoz arkada görünür. Egzozlar yanda ve dikdörtgendir; hiçbir ön ya da arka yüz gibi okunmaz.
Donanım işlevleri (kafes, sürücü, numara, difüzör) öteki yarış dünyalarıyla ortaktır, gövdelerin hepsi bu dünyaya özgüdür."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
WHITE, YELLOW, VIOLET, GREEN, SCARLET, AZURE, NEON, ORANGE, NAVY = "#F1F3F6", "#FFC928", "#5A2BC4", "#0B7A48", "#D3161C", "#0A93D6", "#C9E21C", "#FF6A1A", "#1C2C5A"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, RUBBER = "#23262E", "#3A404D", "#1E2A40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#2B2D33"

# ---------- çizim yardımcıları
def ccw(q): return q if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])) > 0 else q[::-1]
def coney(p, n, r0, y0, r1, y1, x, z, k=8, note="", mir=False):
    p.loft(n, f"xz({-y0:g})", ngon(r0, k, x, z), f"xz({-y1:g})", ngon(r1, k, x, z), mir, note)
def cone(p, n, r0, z0, r1, z1, k=8, x=0, y=0, note="", mir=False):
    p.loft(n, f"xy({z0:g})", ngon(r0, k, x, y), f"xy({z1:g})", ngon(r1, k, x, y), mir, note)
def hoop(p, n, A, B, y0, y1, note="", mir=False, closed=True):
    k = len(A)
    for i in range(k if closed else k-1): j = (i+1) % k; p.py(n, ccw([A[i], A[j], B[j], B[i]]), y0, y1, mir, note if i == 0 else "")
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
def digits(text, h, w=None, t=None, lean=.16, gap=.28):
    """Yarış numarası: (u, v) çokgenleri; u sağa, v yukarı, orta (0, 0)."""
    w = w or h*.56; t = t or h*.2; W = len(text)*w+(len(text)-1)*w*gap; o = []
    S = {"a": (0, w, h-t, h), "g": (0, w, h/2-t/2, h/2+t/2), "d": (0, w, 0, t), "f": (0, t, h/2-t/2, h), "e": (0, t, 0, h/2+t/2), "b": (w-t, w, h/2-t/2, h), "c": (w-t, w, 0, h/2+t/2)}
    for i, ch in enumerate(text):
        x = i*w*(1+gap)-W/2; q = [S[s] for s in SEG[ch]]
        if ch in "1": x -= w*.2; q = [(w-t, w, 0, h), (w-1.9*t, w-t+1, h-1.25*t, h-.25*t)]
        if ch == "7": q = [S["a"], (w-t, w, 0, h)]
        for a, b, c, d in q: o.append([(x+u+(v-h/2)*lean, v-h/2) for u, v in ((a, c), (b, c), (b, d), (a, d))])
    return o
def side_no(p, text, h, x, y, z, up=16):
    """İki kapıya da düz okunan numara; x = kapı yüzeyi."""
    for i, q in enumerate(digits(text, h)):
        p.px("door_number", ccw([(y+u, z+v) for u, v in q]), x-14, x+up, note="Kapı numarası" if i == 0 else "")
        p.px("door_number", ccw([(y-u, z+v) for u, v in q]), -x-up, -x+14)
def rear_no(p, text, h, y, x, z):
    for i, q in enumerate(digits(text, h)): p.py("rear_number", ccw([(x-u, z+v) for u, v in q]), y-10, y+16, note="Arka numara" if i == 0 else "")
def roof_no(p, text, h, z, y, x=0):
    """Tavan numarası arkadan gelen kameraya düz okunur."""
    for i, q in enumerate(digits(text, h)): p.pz("roof_number", ccw([(x-u, y-v) for u, v in q]), z-10, z+18, note="Tavan numarası" if i == 0 else "")
def ribbon(p, n, line, x0, x1, up=12, mir=False, note=""):
    """Gövdenin üst çizgisini izleyen boya şeridi; line = artan y ile (y, z)."""
    p.px(n, ccw([(y, z+up) for y, z in line]+[(y, z-40) for y, z in line[::-1]]), x0, x1, mir, note)
def slash(p, n, x, y0, y1, z0, z1, lean=.55, up=9, note=""):
    """Kapıda keskin eğik blok (iki yanda)."""
    d = (z1-z0)*lean; p.px(n, ccw([(y0, z0), (y1, z0), (y1+d, z1), (y0+d, z1)]), x-14, x+up, True, note)

# ---------- yarış donanımı
def boxflare(c, p, r, r0, x0, x1, tops=(0, 0), inset=35, floor=300, gap=36):
    """Köşeli, geniş çamurluk; teker boşluğu lastiğe yakın."""
    q = lambda y, e, k: [(y+u*k, r+v*k) for u, v in ((r0, floor-r), (r0*.97, .28*r0), (r0*.63, .92*r0+e), (-r0*.63, .92*r0+e), (-r0*.97, .28*r0), (-r0, floor-r))]   # benzer çokgen: yüzler düz kalır
    for i, y in enumerate((-1300, 1300)):
        n = ("front_flare", "rear_flare")[i]; p.loft(n, f"yz({640 if i == 0 else x0})", q(y, tops[i], 1), f"yz({x1})", q(y, tops[i], 1-inset/r0), True, "Köşeli geniş çamurluk" if i == 0 else "")
    for i, y in enumerate((-1300, 1300)): p.pocket_x("wheel_well", octa(y, r, r+gap), 1150, 462, "Teker boşluğu" if i == 0 else "")
def hollow(p, lo, zlo, hi, zhi, sides, rear, y_rear, y_mid):
    """Kabinin içini boşaltır, yan camları ve arka camı açar."""
    p.loft("cockpit", f"xy({zlo:g})", rect(*lo), f"xy({zhi:g})", rect(*hi), note="Oyuk kabin içi", cut=True)
    for i, q in enumerate(sides): p.loft("side_opening", "yz(-1000)", q, "yz(1000)", q, note="Açık yan cam" if i == 0 else "", cut=True)
    if rear: p.loft("rear_opening", f"xz({-y_rear:g})", rear, f"xz({-y_mid:g})", rear, note="Açık arka cam", cut=True)
def windscreen(c, poly, y_mid, band=None, t=12):
    lo, zlo, hi, zhi = c.cab; g = lambda r: (r[0]+t, r[1]-t, r[2]+t); q = c.part("screen", "ön cam", GLASS)
    q.loft("shell_outer", f"xy({zlo:g})", rect(*g(lo)), f"xy({zhi:g})", rect(*g(hi)), note="Kabinin biraz dışında cam")
    q.inside("screen_shape", "xz", poly, "Yalnız ön cam kalır"); q.inside("front_half", "xy", box2(-1200, 1200, -2500, y_mid))
    q.loft("cabin_space", f"xy({zlo:g})", rect(*lo), f"xy({zhi:g})", rect(*hi), cut=True, note="Cam kabinin üstüne oturur")
def cage(c, w0, z0, w1, z1, y, stay=None, x_brace=True, color=METAL, b=46):
    m = c.part("cage", "takla kafesi", color)
    A = [(-w0, z0), (-w1, z1), (w1, z1), (w0, z0)]; B = [(-w0+b, z0), (-w1+b, z1-b), (w1-b, z1-b), (w0-b, z0)]
    hoop(m, "main_hoop", A, B, y, y+b, "Ana takla kemeri", closed=False)
    if x_brace:
        for s in (-1, 1): m.py("diagonal", ccw([(-s*(w0-60), z0+20), (-s*(w0-120), z0+20), (s*w1, z1-30), (s*(w1-60), z1-30)]), y+4, y+b-4, note="Çapraz destek" if s < 0 else "")
    if stay: y1, zz = stay; m.px("rear_stay", ccw([(y+6, z1-b), (y+6, z1), (y+60, z1), (y1+50, zz), (y1-20, zz)]), w1-b-20, w1-24, True, "Arka kemer desteği")
    return m
def driver(c, x, y, z, suit, shell, stripe=BLACK, r=150):
    """Kasklı sürücü ve yarış koltuğu; kafa virajda yana yatar. z = kaskın alt kenarı."""
    s = c.part("seat", "yarış koltuğu", BLACK); s.px("seat", ccw([(y+100, z-330), (y+190, z+120), (y+250, z+120), (y+230, z-330)]), x-210, x+210, note="Yarış koltuğu"); s.box("dash", -c.cab[0][0]+90, c.cab[0][0]-90, c.cab[0][1]+240, c.cab[0][1]+330, z-330, z-140, note="Gösterge paneli")
    t = c.part("suit", "sürücü tulumu", suit); t.loft("torso", f"xy({z-330:g})", box2(x-150, x+150, y-110, y+110), f"xy({z-10:g})", box2(x-190, x+190, y-80, y+110), note="Omuzlar")
    h = c.part("helmet", "kask", shell); cone(h, "helmet_low", r*.86, z-20, r, z+70, 8, x, y, "Kask"); cone(h, "helmet_mid", r, z+70, r*.94, z+170, 8, x, y); cone(h, "helmet_top", r*.94, z+170, r*.5, z+245, 8, x, y)
    v = c.part("visor", "vizör ve kask şeridi", stripe); v.box("visor", x-r*.72, x+r*.72, y-r-8, y-r*.4, z+75, z+165, note="Koyu vizör"); v.box("helmet_stripe", x-32, x+32, y-r*.45, y+r*.62, z+150, z+256, note="Kask şeridi")
    c.move("driver_head", ["helmet", "visor"], "swing", (x, y, z-20), (0, 1, 0), 6, .5)
def diffuser(p, w, y0, y1, z0, z1, fins, note="Difüzör"):
    p.px("diffuser", ccw([(y0, z0), (y1, z1), (y1, z1+45), (y0, z0+70)]), -w, w, note=note)
    for i, x in enumerate(fins): p.px("diffuser_fin", ccw([(y0+60, z0-10), (y1+45, z0+40), (y1+45, z1+25), (y0+60, z0+60)]), x-14, x+14, x > 0, "Difüzör kanatçığı" if i == 0 else "")
def pipe(c, name, spots, y0, y1, r, k=8, mir=False):
    q = c.parts.get("pipes") or c.part("pipes", "egzoz", METAL); d = c.parts.get("bores") or c.part("bores", "egzoz içi", BLACK)
    for i, (x, z) in enumerate(spots): coney(q, "exhaust", r*.92, y0, r, y1, x, z, k, "Egzoz ucu" if i == 0 else "", mir); coney(d, "exhaust_bore", r*.7, y1-40, r*.7, y1+6, x, z, k, "Boru içi" if i == 0 else "", mir)
def outlet(c, x0, x1, z0, z1, y0, y1, mir=True):
    """Alçak, geniş dikdörtgen egzoz çıkışı. Arkada yüz gibi durmasın diye ortada iki yuvarlak boru kullanılmaz."""
    q = c.part("pipes", "egzoz", METAL); q.box("exhaust", x0, x1, y0, y1, z0, z1, mir, "Dikdörtgen egzoz çıkışı"); d = c.part("bores", "egzoz içi", BLACK); d.box("exhaust_bore", x0+22, x1-22, y1-40, y1+6, z0+20, z1-20, mir, "Çıkış içi")
def tow(c, x, y, z, front=None, color=YELLOW):
    q = c.part("tow", "çekme halkası", color); hoop(q, "tow_ring", ngon(72, 6, x, z), ngon(38, 6, x, z), y, y+26, "Arka çekme halkası")
    if front: q.box("front_strap", *front, note="Ön çekme kayışı")
def lower(p, D, rear, w=700, y0=-770, y1=770, z1=345, sill=228):
    """Koyu alt gövde: kapı altı bandı ve difüzörün üstünü örten arka alt panel."""
    p.box("lower_side", 780, D+17, y0, y1, sill, z1, True, "Koyu alt gövde"); p.px("lower_rear", ccw(rear), -w, w, note="Koyu arka alt panel")
def mirror(c, color, xi, x0, x1, y0, y1, z0, z1):
    m = c.part("mirrors", "ayna", color); m.box("mirror", x0, x1, y0, y1, z0, z1, True, "Ayna"); m.box("mirror_arm", xi, x0+20, y0+25, y1-20, z0+20, z0+50, True, "Ayna kolu")
def endplates(p, prof, x, t=26, note="Kanat uç levhası"): p.px("end_plate", ccw(prof), x, x+t, True, note)

def wheels(c, r, w, rim, spokes, color):
    """Yarış jantı: açık kollu; kolların arasından koyu lastik içi görünür."""
    c.wheels(r=r, w=w, rim_r=rim, spokes=spokes, rim_color=color); h = w/2; q = c.rim = Part(f"{c.title}: jant", color); A, B = ngon(rim+6, 12), ngon(rim*.85, 12)
    for i in range(12): j = (i+1) % 12; q.px("rim_ring", ccw([A[i], A[j], B[j], B[i]]), h-66, h-4, note="Jant çemberi" if i == 0 else "")
    pts = []
    for i in range(spokes):
        a = 2*math.pi*i/spokes
        for da, R in ((-.24*math.pi/spokes, rim*.92), (.24*math.pi/spokes, rim*.92), (math.pi/spokes, rim*.30)): pts.append((R*math.cos(a+da), R*math.sin(a+da)))
    q.px("spokes", pts, h-62, h-18, note="İnce kollar"); q.px("hub", ngon(62, 6), h-62, h+10, note="Tek bijonlu göbek")

# ---------- arazi donanımı
def X(p, n, q, x0, x1, mir=False, note=""): p.px(n, ccw(q), x0, x1, mir, note)
def Y(p, n, q, y0, y1, mir=False, note=""): p.py(n, ccw(q), y0, y1, mir, note)
def lean(p, n, a, b, r, k=6, mir=False, note=""):
    """a → b eğik boru (x, y, z); süspansiyon için."""
    p.loft(n, f"xy({a[2]:g})", ngon(r, k, a[0], a[1]), f"xy({b[2]:g})", ngon(r, k, b[0], b[1]), mir, note)
def tyre_back(c, x, y, z, r, w=250, rim=WHITE, k=12):
    """Arkaya bakan yedek teker: lastik ve jant kolları."""
    t = c.part("spare", "yedek lastik", RUBBER); q = c.part("spare_rim", "yedek jant", rim)
    coney(t, "spare_tyre", r-45, y, r, y+45, x, z, k, "Yedek lastik"); t.py("spare_tread", ngon(r, k, x, z), y+45, y+w-45); coney(t, "spare_out", r, y+w-45, r-45, y+w, x, z, k)
    s = r*.62; pts = []
    for i in range(6):
        a = 2*math.pi*i/6
        for da, R in ((-.14, s), (.14, s), (math.pi/6, s*.34)): pts.append((x+R*math.cos(a+da), z+R*math.sin(a+da)))
    q.py("spare_spokes", pts, y+w-6, y+w+26, note="Yedek jant kolları"); q.py("spare_nut", ngon(52, 6, x, z), y+w, y+w+60, note="Bağlama somunu")
def skid(k, y, z, w, note="Ön kızak"):
    """Burnun altını koruyan eğik kızak; y burun ucu, z alt kenar."""
    X(k, "skid", [(y-60, z+150), (y-60, z+205), (y+60, z+215), (y+420, z+40), (y+420, z-15), (y+190, z-15)], -w, w, note=note)
def flaps(c, color, z0=230, z1=640, yr=1812, yf=-790):
    q = c.part("mudflaps", "çamur paçalıkları", color); q.box("rear_flap", 705, 1012, yr, yr+24, z0, z1, True, "Arka paçalık"); q.box("front_flap", 720, 1005, yf, yf+24, z0, z1-60, True, "Ön paçalık")
def pods(c, xs, y, z0, z1, w, back=110):
    """Öne bakan dik dörtgen uzak farlar: koyu kasa, aydınlık cam."""
    h = c.part("pods", "uzak far kasaları", BLACK); g = c.part("pod_glass", "uzak farlar", LAMP)
    for i, x in enumerate(xs): h.box("pod", x-w/2, x+w/2, y, y+back, z0, z1, True, "Uzak far kasası" if i == 0 else ""); g.box("pod_lens", x-w/2+16, x+w/2-16, y-16, y+8, z0+16, z1-16, True, "Uzak far" if i == 0 else "")
def springs(c, color, a, b, r=62, note="Uzun yollu amortisör", k=3):
    m = c.parts.get("metal") or c.part("metal", "çelik donanım", METAL); s = c.parts.get("springs") or c.part("springs", "yaylar", color)
    f = lambda t: tuple(round(a[i]+(b[i]-a[i])*t, 2) for i in range(3)); lean(m, "damper", a, b, r*.55, 6, True, note)
    for i in range(k): lean(s, "coil", f(.24+i*.2), f(.36+i*.2), r, 8, True, "Yay sarımı" if i == 0 else "")
def rain(c, x0, x1, y0, y1, z0, z1, mir=False):
    """Toz bulutunda yanıp sönen arka ışık."""
    c.part("rain", "toz ışığı", STOP).box("rain_light", x0, x1, y0, y1, z0, z1, mir, "Toz ışığı"); c.move("rain_light", ["rain"], "pulse", (0 if mir else (x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (0, 1, 0), .1 if mir else .2, 2)
def aerial(c, x, y, z, h, amp=9, speed=1.8):
    c.part("antenna", "telsiz anteni", CARBON).box("antenna", x-11, x+11, y-11, y+11, z-20, z+h, note="Telsiz anteni"); c.move("antenna", ["antenna"], "swing", (x, y, z+10), (1, 0, 0), amp, speed)
def tyre_flat(c, x, y, z, r, w=230, rim=WHITE, k=12, first=True):
    """Yatık yedek teker: üstten bakan kameraya jant kolları görünür. z = alt yüz."""
    t = c.parts.get("spare") or c.part("spare", "yedek lastik", RUBBER); q = rim and (c.parts.get("spare_rim") or c.part("spare_rim", "yedek jant", rim))
    cone(t, "spare_low", r-45, z, r, z+45, k, x, y, "Yatık yedek lastik" if first else ""); t.pz("spare_tread", ngon(r, k, x, y), z+45, z+w-45); cone(t, "spare_up", r, z+w-45, r-45, z+w, k, x, y)
    if not rim: return
    s = r*.62; pts = []
    for i in range(6):
        a = 2*math.pi*i/6
        for da, R in ((-.14, s), (.14, s), (math.pi/6, s*.34)): pts.append((x+R*math.cos(a+da), y+R*math.sin(a+da)))
    q.pz("spare_spokes", pts, z+w-6, z+w+24, note="Yedek jant kolları" if first else ""); q.pz("spare_nut", ngon(52, 6, x, y), z+w, z+w+56, note="Bağlama somunu" if first else "")
def tyre_side(c, x, y, z, r, w=240, rim=WHITE, k=12):
    """Boyuna dik duran yedek teker: arkadan dar lastik sırtı, yandan jant görünür."""
    t = c.part("spare", "yedek lastik", RUBBER); q = c.part("spare_rim", "yedek jant", rim); g = lambda rr: ngon(rr, k, y, z)
    t.loft("spare_in", f"yz({x-w/2:g})", g(r-45), f"yz({x-w/2+45:g})", g(r), note="Dik yedek lastik"); t.px("spare_tread", g(r), x-w/2+45, x+w/2-45); t.loft("spare_out", f"yz({x+w/2-45:g})", g(r), f"yz({x+w/2:g})", g(r-45))
    s = r*.62; pts = []
    for i in range(6):
        a = 2*math.pi*i/6
        for da, R in ((-.14, s), (.14, s), (math.pi/6, s*.34)): pts.append((y+R*math.cos(a+da), z+R*math.sin(a+da)))
    q.px("spare_spokes", pts, x+w/2-6, x+w/2+24, note="Yedek jant kolları"); q.px("spare_spokes", pts, x-w/2-24, x-w/2+6)
def slats(c, xs, w, y0, y1, z0, z1, lean=40):
    """Yan yana eğik stop çizgileri; aynalı."""
    s = c.parts.get("stops") or c.part("stops", "stoplar", STOP)
    for i, x in enumerate(xs): Y(s, "tail_slat", [(x,z0),(x+w,z0),(x+w+lean,z1),(x+lean,z1)], y0, y1, True, "Eğik stop çizgisi" if i == 0 else "")

def raid():
    c = Car("raid", "Raid prototipi"); p = c.part("paint", "boyalı gövde", VIOLET); D = 845; R = 465
    c.body(p, [(-1880,420),(-2070,560),(-2060,790),(-1900,890),(-1120,1050),(-300,1100),(1500,1140),(1960,1100),(2070,990),(2060,640),(1900,440)],
        [(-520,-2110),(520,-2110),(800,-1860),(D,-1000),(D,1500),(790,2090),(-790,2090),(-D,1500),(-D,-1000),(-800,-1860)],
        [(-780,410),(780,410),(D+10,520),(D+10,950),(720,1150),(-720,1150),(-D-10,950),(-D-10,520)], "Kabini öne çekik, geniş omuzlu gövde")
    boxflare(c, p, R, 645, 740, 1048, (10, 55), 35, floor=400, gap=60)
    c.cabin(p, (735,-1180,760), 1030, (560,-560,330), 1640, "Öne çekik damla kabin")
    hollow(p, (630,-960,600), 960, (500,-500,270), 1585, [[(-880,1140),(400,1140),(280,1560),(-560,1560)]], None, 0, 0)
    windscreen(c, [(-640,1105),(640,1105),(510,1590),(-510,1590)], -300)
    X(p, "spine", [(300,1080),(300,1600),(420,1638),(1120,1240),(1230,1080)], -330, 330, note="Alçalan motor kapağı")
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2120, 380, 470); k.pz("splitter", [(-560,-2190),(560,-2190),(910,-1950),(910,-1850),(-910,-1850),(-910,-1950)], 455, 498, note="Kalkık ön splitter")
    k.box("nose_band", -720, 720, -2086, -1960, 590, 690, note="Boydan boya koyu ön bant")
    X(k, "hood_vent", [(-1560,964),(-1330,1010),(-1330,1040),(-1560,994)], -500, 20, note="Yana kaymış kaput havalandırması"); k.box("rock_slider", 790, 960, -740, 740, 385, 460, True, "Kaya kızağı")
    lower(k, D, [(1900,430),(2085,600),(2085,660),(2030,660),(1880,500)], 690, z1=520, sill=410)
    X(k, "roof_scoop", [(-330,1625),(-330,1790),(-230,1810),(700,1560),(700,1440),(420,1600)], -170, 170, note="Tavan hava girişi")
    X(k, "side_intake", [(420,760),(520,1000),(700,1000),(700,760)], 835, 900, True, "Kapı arkası hava girişi")
    Y(k, "rear_panel", [(-690,650),(-770,1010),(770,1010),(690,650)], 2050, 2112, note="Koyu arka panel"); diffuser(k, 520, 1760, 2180, 410, 560, (0, 240, 460), "Arka kızak ve difüzör")
    X(k, "tail_kick", [(1880,1080),(2110,1190),(2140,1160),(2080,1000)], -770, 770, note="Kalkık kuyruk dudağı")
    k.box("spare_tray", -470, 470, 1250, 2030, 1100, 1150, note="Stepne yuvası"); tyre_flat(c, 0, 1650, 1150, 410, 230, WHITE)
    st = c.part("straps", "bağlama kayışları", ORANGE); [st.box("strap", x-28, x+28, 1236, 2064, 1376, 1412, note="Bağlama kayışı" if x < 0 else "") for x in (-280, 280)]; [st.box("strap_end", x-28, x+28, y, y+36, 1130, 1412) for x in (-280, 280) for y in (1230, 2034)]
    w = c.part("livery", "beyaz livre", WHITE)
    X(w, "door_wedge", [(-780,540),(180,540),(560,940),(-60,940),(-780,700)], D-4, D+19, True, "Kapıda yükselen beyaz kama")
    ribbon(w, "nose_stripe", [(-1910,884),(-1190,1036)], 110, 480, note="Yana kaymış burun şeridi"); w.box("nose_plate", -190, 190, -2090, -2040, 705, 775, note="Burun bloğu"); X(w, "spine_stripe", [(430,1650),(430,1590),(1110,1200),(1140,1240)], -110, 110, note="Motor kapağı şeridi"); w.box("roof_plate", -290, 290, -500, -350, 1628, 1656, note="Tavan ön şeridi")
    w.box("tail_plate", -300, 300, 2100, 2138, 765, 985, note="Arka numara alanı")
    o = c.part("accent", "turuncu bloklar", ORANGE); slash(o, "door_slash", D+4, 330, 410, 560, 930, .95, up=20, note="Turuncu çizgi"); slash(o, "sponsor", D+19, -640, -380, 570, 650, .3, note="Sponsor bloğu")
    o.box("splitter_edge", -540, 540, -2206, -2182, 462, 492, note="Splitter kenarı"); X(o, "tail_edge", [(2098,1184),(2098,1218),(2150,1196),(2150,1150)], -774, 774, note="Turuncu kuyruk kenarı"); o.box("flare_mark", 1040, 1060, 1050, 1550, 1010, 1060, True, "Çamurluk bloğu")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "14", 210, D+22, -80, 735); rear_no(n, "14", 170, 2138, 0, 875)
    mirror(c, ORANGE, 690, 810, 1010, -900, -790, 1130, 1240)
    cage(c, 640, 1000, 505, 1580, 200, None, color=ORANGE); driver(c, 290, -170, 1150, "#2B3040", WHITE, ORANGE, 150)
    slats(c, (470, 570, 670), 52, 2104, 2140, 800, 985)
    rain(c, -640, -400, 2108, 2136, 1016, 1052); aerial(c, -430, 280, 1640, 520, 10)
    outlet(c, 440, 690, 690, 780, 2020, 2190, mir=False); tow(c, -340, 2180, 560, (330, 392, -2200, -2060, 505, 620)); flaps(c, ORANGE, 250, 720)
    springs(c, ORANGE, (610, 1220, 480), (560, 1010, 1000), 70, k=2)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 500, 700, -2096, -2050, 610, 670, True, "Bant içinde ince far")
    k.box("light_case", -460, 460, -640, -560, 1590, 1690, note="Tavan far kasası"); lb = c.part("bar_light", "tavan farı", LAMP); lb.box("bar_light", -440, 440, -662, -630, 1612, 1676, note="Uzun tavan farı")
    wheels(c, R, 330, 290, 6, WHITE); return c

def raidtruck():
    c = Car("raidtruck", "Raid kamyonu"); p = c.part("paint", "boyalı gövde", GREEN); D = 850; R = 485
    c.body(p, [(-1960,520),(-2060,640),(-2060,1160),(-2000,1230),(-560,1230),(-560,1120),(2000,1120),(2060,1050),(2060,700),(1940,520)],
        [(-760,-2080),(760,-2080),(D,-1960),(D,1980),(810,2070),(-810,2070),(-D,1980),(-D,-1960)],
        [(-790,510),(790,510),(D+10,610),(D+10,1240),(-D-10,1240),(-D-10,610)], "Düz burunlu kamyon gövdesi")
    boxflare(c, p, R, 640, 750, 1050, (15, 15), 20, floor=460, gap=60)
    c.cabin(p, (805,-2010,-560), 1190, (735,-1760,-620), 2060, "Tekerin üstünde dik kabin")
    hollow(p, (710,-1880,-660), 1120, (655,-1680,-700), 2000, [[(-1760,1330),(-760,1330),(-760,1900),(-1600,1900)]], None, 0, 0)
    windscreen(c, [(-730,1290),(730,1290),(675,1960),(-675,1960)], -1500)
    X(p, "bay_wall", [(-470,1100),(-470,2050),(500,1960),(2050,1760),(2050,1100)], 770, 838, True, "Yük bölmesinin yan duvarı"); X(p, "bay_roof", [(-470,2000),(-470,2060),(500,1970),(1250,1874),(1250,1814),(500,1910)], -772, 772, note="Eğimli bölme tavanı"); p.box("bay_front", -772, 772, -470, -410, 1100, 2000, note="Bölme ön duvarı")
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2110, 470, 640); k.pz("splitter", [(-740,-2170),(740,-2170),(930,-2010),(930,-1900),(-930,-1900),(-930,-2010)], 560, 612, note="Kalkık ön splitter")
    k.box("front_band", -800, 800, -2094, -2020, 960, 1100, note="Boydan boya koyu bant"); [k.box("vent_slot", -790, -90, -2088, -2020, z, z+44, note="Yana kaymış hava yarıkları" if z < 730 else "") for z in (720, 800, 880)]
    k.box("rock_slider", 780, 985, -730, 730, 480, 560, True, "Kaya kızağı"); X(k, "cab_gap", [(-560,1130),(-560,2000),(-468,2000),(-468,1130)], -700, 700, note="Kabin arkası boşluk")
    X(k, "roof_fairing", [(-1700,2050),(-1640,2190),(-640,2250),(-560,2210),(-620,2050)], -520, 520, note="Tavan rüzgârlığı")
    k.box("bay_floor", -772, 772, -400, 2040, 1112, 1160, note="Bölme tabanı"); k.box("bay_shade", -772, 772, 420, 470, 1160, 1900, note="Koyu bölme içi")
    Y(k, "rear_panel", [(-790,700),(-790,1080),(790,1080),(790,700)], 2045, 2106, note="Koyu arka panel"); diffuser(k, 540, 1780, 2160, 500, 640, (0, 280), "Arka kızak ve difüzör")
    tyre_flat(c, -300, 1330, 1165, 430, 235, None); tyre_flat(c, -300, 1330, 1470, 430, 235, WHITE)
    m = c.part("metal", "çelik donanım", METAL); m.box("axle", -700, 700, 1235, 1365, 430, 545, note="Arka aks"); m.box("axle_case", -170, 170, 1150, 1480, 350, 620, note="Diferansiyel"); m.box("rear_bar", -772, 772, 1990, 2040, 1600, 1650, note="Bölme arka kirişi"); m.box("bay_post", 190, 240, 1990, 2040, 1150, 1610, note="Bölme dikmesi")
    e = c.part("cases", "servis sandıkları", CARBON); e.box("case", 290, 750, 1300, 1990, 1165, 1390, note="Servis sandığı"); e.box("case", 330, 750, 1360, 1960, 1396, 1570)
    cb = c.part("straps", "sandık kayışları", YELLOW); cb.box("strap", 470, 530, 1286, 2004, 1160, 1404, note="Sandık kayışı"); cb.box("strap", -330, -270, 880, 1780, 1720, 1760, note="Stepne kayışı")
    w = c.part("livery", "beyaz livre", WHITE)
    X(w, "side_block", [(-440,1240),(820,1240),(1240,1838),(500,1935),(-440,2022)], 832, 858, True, "Yan duvarda beyaz blok"); X(w, "side_foot", [(-740,630),(-250,630),(280,1220),(-210,1220)], D-4, D+19, True, "Alt gövdede eğik blok")
    w.box("front_plate", 120, 700, -2084, -2040, 670, 930, note="Ön numara alanı"); w.box("tail_plate", -330, 330, 2096, 2134, 800, 1050, note="Arka numara alanı"); X(w, "roof_edge", [(-1650,2180),(-1650,2212),(-640,2272),(-640,2240)], -524, 524, note="Rüzgârlık üst bandı"); X(w, "bay_stripe", [(560,1950),(560,1984),(1250,1896),(1250,1862)], -560, -200, note="Bölme tavan şeridi")
    o = c.part("accent", "kırmızı bloklar", SCARLET); X(o, "side_slash", [(960,1240),(1070,1240),(1480,1808),(1360,1823)], 832, 859, True, "Kırmızı çizgi"); X(o, "side_slash", [(1190,1240),(1240,1240),(1600,1792),(1550,1799)], 832, 859, True)
    o.box("splitter_edge", -720, 720, -2186, -2162, 568, 604, note="Splitter kenarı"); slash(o, "sponsor", D+4, 330, 640, 660, 760, .3, up=16, note="Sponsor bloğu"); o.box("tail_edge", -772, 772, 2036, 2062, 1600, 1650, note="Kırmızı arka kenar")
    n = c.part("number", "yarış numarası", BLACK)
    for i, q in enumerate(digits("27", 420)): n.px("door_number", ccw([(230+u, 1590+v) for u, v in q]), 844, 876, note="Yan numara" if i == 0 else ""); n.px("door_number", ccw([(230-u, 1590+v) for u, v in q]), -876, -844)
    rear_no(n, "27", 190, 2134, 0, 925); [n.py("front_number", ccw([(410+u, 800+v) for u, v in q]), -2106, -2080) for q in digits("27", 180)]
    mirror(c, SCARLET, 740, 870, 1060, -1840, -1720, 1500, 1780)
    cage(c, 700, 1120, 645, 1990, -800, None, color=WHITE); driver(c, 360, -1250, 1480, "#E9EDF4", SCARLET, WHITE, 160)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 560, 790, 2100, 2146, 990, 1050, True, "Yatay stop"); s.box("tail_lamp", 730, 790, 2100, 2146, 740, 960, True)
    rain(c, -120, 120, 2030, 2070, 1666, 1710); aerial(c, -640, -700, 2050, 520, 9, 1.5)
    outlet(c, 560, 780, 590, 700, 1960, 2190, mir=False); tow(c, -430, 2150, 660, (500, 566, -2190, -2050, 615, 740)); flaps(c, SCARLET, 270, 740)
    springs(c, YELLOW, (600, 1210, 560), (575, 950, 1100), 74, k=2)
    k.box("light_bar", -640, 640, -1780, -1700, 2060, 2110, note="Tavan far barı"); pods(c, (165, 480), -1800, 2100, 2230, 260, 90)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 400, 780, -2104, -2070, 990, 1070, True, "Bant içinde ince far")
    wheels(c, R, 330, 275, 5, WHITE); return c

def klasik():
    c = Car("klasik", "Klasik raid hatch"); p = c.part("paint", "boyalı gövde", SCARLET); D = 845; R = 455
    c.body(p, [(-1900,410),(-2010,500),(-2010,850),(-1960,910),(-900,1000),(1700,1060),(1850,1040),(1880,980),(1880,560),(1780,410)],
        [(-700,-2030),(700,-2030),(800,-1950),(D,-1000),(D,1500),(780,1890),(-780,1890),(-D,1500),(-D,-1000),(-800,-1950)],
        [(-780,400),(780,400),(D+10,500),(D+10,930),(760,1075),(-760,1075),(-D-10,930),(-D-10,500)], "Kısa, köşeli hatch gövdesi")
    boxflare(c, p, R, 635, 740, 1045, (45, 45), 15, floor=390, gap=52)
    c.cabin(p, (755,-820,1790), 990, (620,-330,1330), 1560, "Dik arka camlı kabin")
    hollow(p, (660,-640,1660), 930, (560,-270,1260), 1505, [[(-620,1090),(160,1090),(160,1470),(-300,1470)], [(290,1090),(1240,1090),(1080,1470),(290,1470)]], [(-600,1110),(600,1110),(520,1450),(-520,1450)], 2100, 1050)
    windscreen(c, [(-670,1050),(670,1050),(575,1500),(-575,1500)], 0)
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2070, 370, 560); k.pz("splitter", [(-740,-2130),(740,-2130),(930,-1990),(930,-1870),(-930,-1870),(-930,-1990)], 440, 484, note="Kalkık ön splitter")
    k.box("front_band", -770, 770, -2036, -1950, 640, 830, note="Boydan boya koyu ön bant"); X(k, "hood_vent", [(-1660,922),(-1240,958),(-1240,990),(-1660,954)], -520, -120, note="Yana kaymış kaput havalandırması"); k.box("rock_slider", 780, 975, -745, 745, 375, 450, True, "Kaya kızağı")
    lower(k, D, [(1780,420),(1905,560),(1905,640),(1850,640),(1760,490)], 700, z1=510, sill=400); Y(k, "rear_panel", [(-770,640),(-770,800),(770,800),(770,640)], 1865, 1922, note="Koyu tampon bandı")
    diffuser(k, 520, 1600, 1990, 400, 540, (0, 250, 470), "Arka kızak ve difüzör"); k.box("cargo_floor", -560, 560, 700, 1620, 925, 965, note="Koyu arka bölme tabanı")
    X(k, "roof_wing", [(1300,1560),(1310,1610),(1600,1650),(1610,1610),(1420,1500)], -640, 640, note="Arka cam üstü rüzgârlık"); X(k, "tail_wing", [(1800,1030),(2010,1150),(2030,1115),(1880,980)], -770, 770, note="Kalkık bagaj dudağı")
    rk = c.part("rack", "tavan stepne taşıyıcısı", WHITE); rk.box("rack_side", 520, 566, -330, 1290, 1600, 1646, True, "Tavan rayı"); [rk.box("rack_bar", -566, 566, y, y+46, 1590, 1636, note="Enine çubuk" if y < 0 else "") for y in (-300, 470, 1230)]; [rk.box("rack_foot", 520, 566, y, y+46, 1540, 1610, True) for y in (-270, 1180)]
    tyre_flat(c, 0, 110, 1640, 385, 210, WHITE); tyre_flat(c, 0, 890, 1640, 385, 210, WHITE, first=False)
    st = c.part("straps", "bağlama kayışları", YELLOW); [st.box("strap", -575, 575, y-26, y+26, 1846, 1880, note="Bağlama kayışı" if y < 500 else "") for y in (300, 700)]; [st.box("strap_end", 540, 575, y-26, y+26, 1610, 1880, True) for y in (300, 700)]
    w = c.part("livery", "beyaz livre", WHITE); nb = c.part("navy", "lacivert şeritler", NAVY)
    X(w, "side_band", [(-790,600),(790,600),(790,760),(-790,760)], D-4, D+18, True, "Boydan beyaz kuşak"); X(nb, "side_line", [(-790,540),(790,540),(790,590),(-790,590)], D-4, D+18, True, "Lacivert alt çizgi"); X(nb, "side_rise", [(330,770),(560,770),(790,1000),(560,1000)], D-4, D+18, True, "Yükselen lacivert blok")
    ribbon(w, "hood_block", [(-1950,911),(-910,999)], 60, 560, note="Kaputta yana kaymış beyaz blok"); ribbon(nb, "hood_line", [(-1950,911),(-910,999)], 590, 660, note="Kaput çizgisi")
    Y(w, "tail_band", [(-775,830),(-775,960),(775,960),(775,830)], 1868, 1900, note="Bagaj kuşağı"); w.box("tail_plate", -290, 290, 1890, 1938, 812, 1010, note="Arka numara alanı"); w.box("door_plate", D-4, D+24, -640, -180, 570, 930, True, "Kapı numara plakası")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "71", 250, D+28, -410, 750); rear_no(n, "71", 155, 1938, 0, 911)
    y2 = c.part("accent", "sarı bloklar", YELLOW); slash(y2, "sponsor", D+18, 60, 270, 620, 740, .3, note="Sponsor bloğu"); y2.box("splitter_edge", -720, 720, -2146, -2122, 447, 478, note="Splitter kenarı"); X(y2, "wing_edge", [(1994,1140),(1994,1176),(2042,1150),(2042,1106)], -774, 774, note="Sarı kuyruk kenarı"); y2.box("screen_band", -560, 560, -370, -318, 1500, 1566, note="Ön cam üst bandı")
    mirror(c, WHITE, 700, 810, 1005, -610, -500, 1080, 1200)
    cage(c, 665, 930, 565, 1500, 520, (1480, 980), color=WHITE); driver(c, 300, -20, 1130, "#E9EDF4", NAVY, WHITE, 150)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 420, 770, 1914, 1946, 690, 760, True, "Bant içinde uzun stop"); rain(c, -560, -330, 1600, 1632, 1612, 1646)
    aerial(c, 590, 1240, 1560, 520, 10, 2); outlet(c, 500, 740, 500, 590, 1820, 2050, mir=False); tow(c, -330, 1960, 610, (-520, -456, -2150, -2010, 490, 610)); flaps(c, YELLOW, 240, 690, 1812)
    k.box("pod_bar", -620, 620, -2100, -2030, 880, 920, note="Uzak far barı"); pods(c, (160, 460), -2150, 915, 1075, 260)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 520, 740, -2050, -2020, 680, 790, True, "Bant içinde dörtgen far")
    wheels(c, R, 325, 280, 4, YELLOW); return c

def sxs():
    c = Car("sxs", "Hafif iki kişilik"); p = c.part("paint", "boyalı gövde", AZURE); R = 460
    c.body(p, [(-1780,480),(-1960,640),(-1900,760),(-1160,1060),(-760,1080),(-700,900),(520,900),(640,1080),(900,1060),(900,480)],
        [(-300,-1980),(300,-1980),(560,-1300),(700,-700),(740,-400),(740,640),(640,920),(-640,920),(-740,640),(-740,-400),(-700,-700),(-560,-1300)],
        [(-660,470),(660,470),(750,560),(750,860),(640,1090),(-640,1090),(-750,860),(-750,560)], "Alçak kapılı, sivri burunlu gövde")
    p.loft("cockpit_space", "xy(620)", box2(-560, 560, -640, 470), "xy(1250)", box2(-560, 560, -640, 470), note="Açık kabin boşluğu", cut=True)
    X(p, "front_fender", [(-1880,820),(-1720,1010),(-1420,1075),(-1120,1060),(-900,960),(-920,910),(-1140,1000),(-1420,1012),(-1680,955),(-1830,790)], 600, 1035, True, "Ayrı ön çamurluk")
    X(p, "rear_fender", [(780,1010),(1100,1130),(1480,1130),(1800,1010),(1960,860),(1920,820),(1760,950),(1460,1066),(1120,1066),(800,950)], 560, 1040, True, "Ayrı arka çamurluk")
    k = c.part("carbon", "karbon parçalar", BLACK); c.cab = ((640,-900,560), 900, (560,-330,420), 1640)
    skid(k, -2030, 430, 330); k.box("skid_floor", -640, 640, -1500, 1500, 400, 470, note="Boydan kızak taban"); k.box("rock_slider", 700, 860, -640, 700, 440, 520, True, "Kaya kızağı"); X(k, "door_net", [(-560,905),(-300,1140),(420,1140),(480,905)], 690, 716, True, "Kapı üstü pencere filesi")
    k.box("cockpit_floor", -640, 640, -760, 540, 560, 640, note="Kabin tabanı"); X(k, "roof_panel", [(-420,1640),(-420,1690),(520,1730),(520,1680)], -600, 600, note="Düz tavan paneli"); X(k, "roof_wing", [(500,1690),(520,1745),(860,1800),(870,1760)], -640, 640, note="Tavan rüzgârlığı")
    g = c.part("cage", "takla kafesi", ORANGE)
    X(g, "a_post", [(-760,1040),(-690,1040),(-350,1650),(-420,1650)], 580, 636, True, "Ön kafes direği"); X(g, "roof_rail", [(-420,1600),(-420,1656),(560,1696),(560,1640)], 580, 636, True, "Tavan borusu"); X(g, "b_post", [(500,900),(560,900),(560,1660),(500,1660)], 580, 636, True, "Ana takla direği")
    X(g, "rear_stay", [(540,1690),(540,1625),(1560,980),(1640,980)], 580, 636, True, "Arkaya inen boru"); [g.box("cross_tube", -582, 582, y, y+56, z, z+56, note="Enine boru" if i == 0 else "") for i, (y, z) in enumerate(((-420,1600),(500,1640),(500,1080),(1500,1010)))]
    bary = [(-560,1130),(-500,1130),(560,1650),(500,1650)]; Y(g, "back_x", bary, 508, 552, note="Arka çapraz")
    m = c.part("metal", "çelik donanım", METAL); m.box("engine", -300, 300, 780, 1500, 560, 900, note="Motor ve şanzıman"); m.box("engine_head", -240, 240, 900, 1350, 900, 1010)
    m.box("frame_low", 380, 440, 860, 1900, 480, 540, True, "Arka alt kiriş"); m.box("frame_post", 380, 440, 1840, 1900, 520, 900, True); m.box("frame_top", 380, 440, 900, 1900, 880, 936, True); m.box("tail_beam", -440, 440, 1850, 1900, 880, 936, note="Arka çerçeve kirişi")
    X(m, "trailing_arm", [(700,480),(700,560),(1240,520),(1360,520),(1360,440),(1240,440)], 560, 660, True, "Uzun arka salıncak"); m.box("half_shaft", 280, 720, 1266, 1334, 500, 566, True, "Aks mili"); [m.box("front_arm", 380, 740, y-32, y+32, 440, 500, True, "Ön salıncak" if y < -1300 else "") for y in (-1400, -1200)]
    m.box("fender_strut", 420, 700, 1560, 1610, 940, 1000, True, "Çamurluk askısı"); X(m, "strut_front", [(-1360,900),(-1300,900),(-1300,1015),(-1360,1015)], 540, 660, True)
    springs(c, YELLOW, (640, 1330, 520), (500, 1030, 1180), 84); springs(c, YELLOW, (640, -1300, 500), (470, -1230, 960), 70, "Ön amortisör", 2)
    k.box("radiator", 40, 560, 1290, 1390, 1040, 1420, note="Yüksek radyatör"); [m.box("radiator_fin", 60, 540, 1386, 1404, z, z+22, note="Radyatör ızgarası" if z < 1090 else "") for z in (1080, 1160, 1240, 1320, 1390)]
    k.box("spare_mount", -330, -230, 1380, 1560, 1000, 1100, note="Stepne bağlantısı"); tyre_back(c, -290, 1540, 1200, 385, 220, WHITE)
    w = c.part("livery", "beyaz livre", WHITE); ribbon(w, "nose_block", [(-1890,762),(-1170,1056)], -130, 130, note="Burun şeridi"); X(w, "door_wedge", [(-560,570),(300,570),(520,840),(-60,840)], 736, 760, True, "Kapıda beyaz kama"); w.box("roof_plate", -330, 330, -160, 330, 1690, 1732, note="Tavan numara alanı"); w.box("tail_plate", -300, 300, 1896, 1930, 640, 850, note="Arka numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "41", 200, 762, 0, 705); rear_no(n, "41", 165, 1930, 0, 745); roof_no(n, "41", 330, 1732, 85)
    o = c.part("accent", "turuncu bloklar", ORANGE); slash(o, "door_slash", 740, 340, 420, 570, 850, .8, up=20, note="Turuncu çizgi"); slash(o, "sponsor", 740, -640, -590, 640, 840, .5, up=16, note="Sponsor bloğu"); X(o, "wing_edge", [(850,1786),(850,1822),(890,1826),(890,1752)], -644, 644, note="Turuncu kanat kenarı"); ribbon(o, "nose_line", [(-1780,808),(-1170,1056)], 170, 220, mir=True, note="Burun çizgisi")
    mirror(c, WHITE, 610, 700, 880, -560, -460, 1290, 1390); driver(c, 280, -10, 1120, "#2B3040", WHITE, ORANGE, 145)
    s2 = c.part("seat_two", "yardımcı koltuğu", CARBON); X(s2, "seat_two", [(90,680),(180,1240),(240,1240),(220,680)], -480, -110, note="Yardımcı koltuğu"); s2.box("seat_cushion", -480, -110, -260, 120, 640, 740)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 380, 440, 1896, 1936, 600, 880, True, "Çerçevede dik stop"); rain(c, 200, 420, 1396, 1430, 1430, 1480)
    aerial(c, 500, 480, 1700, 520, 12, 2.2); outlet(c, 480, 660, 620, 720, 1500, 2060, mir=False); m.box("pipe_arm", 430, 500, 1800, 1840, 640, 700, note="Egzoz askısı"); tow(c, -160, 1890, 520, (-40, 40, -2110, -1940, 560, 640)); flaps(c, ORANGE, 250, 740, 1800)
    m.box("flap_arm", 440, 760, 1810, 1850, 690, 730, True, "Paçalık askısı"); k.box("light_case", -500, 500, -470, -390, 1600, 1700, note="Tavan far kasası"); lb = c.part("bar_light", "tavan farı", LAMP); lb.box("bar_light", -480, 480, -492, -462, 1622, 1686, note="Uzun tavan farı")
    l = c.part("lamps", "farlar", LAMP); l.box("nose_light", -270, 270, -1975, -1900, 655, 715, note="Burunda tek parça far çubuğu")
    wheels(c, R, 325, 285, 5, ORANGE); return c

def halfcab():
    c = Car("halfcab", "Kesik tavan 4x4"); p = c.part("paint", "boyalı gövde", NEON); D = 850; R = 470
    c.body(p, [(-1860,470),(-1980,580),(-1980,1060),(-1900,1130),(-840,1180),(500,1200),(1820,1200),(1900,1140),(1900,640),(1800,470)],
        [(-770,-2000),(770,-2000),(840,-1880),(D,-1000),(D,1700),(810,1910),(-810,1910),(-D,1700),(-D,-1000),(-840,-1880)],
        [(-790,460),(790,460),(D+10,560),(D+10,1100),(800,1210),(-800,1210),(-D-10,1100),(-D-10,560)], "Kısa ve dik gövde")
    boxflare(c, p, R, 640, 750, 1048, (20, 20), 20, floor=440, gap=60)
    c.cabin(p, (770,-760,330), 1150, (690,-430,290), 1790, "Kısa, dik ön kabin")
    hollow(p, (680,-620,230), 1080, (630,-370,200), 1730, [[(-540,1290),(130,1290),(130,1680),(-380,1680)]], [(-600,1330),(600,1330),(560,1670),(-560,1670)], 520, 60)
    windscreen(c, [(-700,1230),(700,1230),(640,1720),(-640,1720)], -200)
    p.loft("bed_space", "xy(840)", box2(-640, 640, 480, 1740), "xy(1300)", box2(-640, 640, 480, 1740), note="Açık arka bölme", cut=True)
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2040, 420, 620); k.pz("splitter", [(-740,-2110),(740,-2110),(930,-1950),(930,-1850),(-930,-1850),(-930,-1950)], 510, 560, note="Kalkık ön splitter")
    k.box("grille", -780, 780, -2006, -1920, 730, 960, note="Boydan boya koyu ön ızgara"); [k.box("hood_vent", -500+i*190, -390+i*190, -1620, -1180, 1120, 1190, False, "Kaput yarıkları" if i == 0 else "") for i in range(2)]; k.box("rock_slider", 790, 985, -735, 735, 430, 510, True, "Kaya kızağı")
    k.box("bed_floor", -650, 650, 470, 1750, 820, 860, note="Koyu bölme tabanı"); Y(k, "rear_panel", [(-800,560),(-800,790),(800,790),(800,560)], 1880, 1960, note="Koyu çelik tampon"); diffuser(k, 540, 1600, 2010, 450, 580, (0, 270, 500), "Arka kızak ve difüzör")
    X(k, "lower_side", [(-780,470),(780,470),(780,760),(420,760),(140,600),(-780,600)], D-6, D+16, True, "Koyu alt yan"); X(k, "roof_visor", [(-420,1780),(-540,1800),(-540,1840),(-300,1840),(300,1820),(300,1780)], -640, 640, note="Tavan siperi")
    tyre_side(c, -230, 1120, 1300, 425, 250, WHITE); q2 = c.parts["spare"]
    ck = c.part("rack", "stepne beşiği", METAL); ck.box("cradle", -420, -40, 760, 830, 850, 1010, note="Stepne beşiği"); ck.box("cradle", -420, -40, 1410, 1480, 850, 1010); ck.box("fuel_cell", 60, 600, 620, 1180, 855, 1130, note="Yakıt hücresi"); ck.pz("filler", ngon(75, 8, 440, 900), 1125, 1190, note="Dolum kapağı"); ck.box("bed_rail", 660, 716, 500, 1760, 1240, 1296, True, "Bölme rayı"); [ck.box("rail_foot", 660, 716, y, y+50, 1190, 1250, True) for y in (540, 1100, 1690)]
    e = c.part("cases", "servis sandığı", CARBON); e.box("case", 80, 600, 1240, 1690, 855, 1230, note="Servis sandığı")
    g = c.part("hoop", "arka takla kemeri", BLACK); hoop(g, "bed_hoop", [(-690,1150),(-640,1900),(640,1900),(690,1150)], [(-630,1150),(-590,1846),(590,1846),(630,1150)], 380, 440, "Tavanı aşan takla kemeri", closed=False); X(g, "hoop_stay", [(420,1880),(420,1810),(1560,1190),(1660,1190)], 600, 652, True, "Arkaya inen destek")
    X(k, "hoop_wing", [(330,1900),(350,1945),(700,2000),(712,1960)], -700, 700, note="Kemer üstü rüzgârlık")
    b = c.part("livery", "siyah livre", BLACK); X(b, "side_wedge", [(-780,790),(-120,790),(260,1090),(-780,1090)], D-4, D+18, True, "Kapıda siyah kama"); ribbon(b, "hood_block", [(-1890,1131),(-850,1180)], 130, 500, note="Yana kaymış kaput şeridi"); X(b, "side_line", [(-30,790),(40,790),(420,1090),(350,1090)], D-4, D+18, True, "İnce siyah çizgi"); X(b, "side_line", [(130,790),(160,790),(540,1090),(510,1090)], D-4, D+18, True)
    w = c.part("plate", "beyaz plakalar", WHITE); w.box("tail_plate", -310, 310, 1890, 1938, 850, 1110, note="Arka numara alanı"); slash(w, "sponsor", D+16, -700, -420, 500, 575, .3, note="Sponsor bloğu"); X(w, "wing_edge", [(690,1984),(690,2022),(724,2026),(724,1950)], -704, 704, note="Beyaz kanat kenarı")
    n = c.part("number", "yarış numarası", WHITE); side_no(n, "36", 230, D+20, -520, 940); d = c.part("digits", "arka numara", BLACK); rear_no(d, "36", 195, 1938, 0, 980)
    a = c.part("accent", "turuncu bloklar", ORANGE); a.box("splitter_edge", -720, 720, -2126, -2102, 518, 552, note="Splitter kenarı"); slash(a, "side_block", D+16, 460, 620, 640, 730, .3, note="Turuncu blok"); a.box("tail_line", -800, 800, 1944, 1972, 740, 776, note="Tampon çizgisi")
    mirror(c, BLACK, 740, 855, 1050, -600, -480, 1270, 1450)
    cage(c, 680, 1080, 628, 1725, 130, None, color=WHITE, x_brace=False); driver(c, 330, -170, 1330, "#E9EDF4", ORANGE, BLACK, 155)
    slats(c, (420, 530, 640), 60, 1886, 1932, 880, 1100, 50); rain(c, 60, 320, 700, 732, 1960, 2000)
    aerial(c, 560, 330, 1790, 640, 10, 1.6); outlet(c, 560, 780, 590, 690, 1880, 2110, mir=False); tow(c, -420, 1970, 660, (470, 536, -2130, -1980, 565, 690)); flaps(c, ORANGE, 250, 720)
    m = c.part("metal", "çelik donanım", METAL); m.box("axle", -700, 700, 1238, 1362, 415, 525, note="Arka aks"); springs(c, ORANGE, (600, 1200, 540), (580, 940, 1080), 74, k=2)
    k.box("light_bar", -620, 620, -600, -540, 1820, 1870, note="Tavan far barı"); pods(c, (155, 450), -620, 1862, 1990, 240, 90)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 520, 760, -2024, -2000, 760, 830, True, "Izgara içinde ince far"); l.box("nose_light", -480, 480, -2016, -1990, 990, 1030, note="Burun far çizgisi")
    wheels(c, R, 335, 275, 6, WHITE); return c

ALL = [raid, raidtruck, klasik, sxs, halfcab]
