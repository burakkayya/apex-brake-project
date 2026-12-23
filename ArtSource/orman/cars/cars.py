"""Orman araçları: toprak etaplarda yarışan beş orman rallisi aracı. mm; ön -Y, üst +Z. Gerçek marka ya da başka oyunun aracı örnek alınmadı.
Siluetler: çerçeve kanatlı kısa etap hatch, ortadan motorlu alçak kama coupe, bagajında stepne taşıyan uzun klasik sedan, boru şasili kros kart, kısa ve dik 4x4.
Kamera arkadan bakar: paçalık, kanat, stop, stepne ve aktarma arkada görünür. Egzoz tek ve dikdörtgendir, plaka egzoz çizgisinin üstündedir, çekme halkası yandadır;
farlar köşelidir. Böylece hiçbir ön ya da arka yüz gibi okunmaz. Donanım işlevleri öteki yarış dünyalarıyla ortaktır; gövdelerin hepsi bu dünyaya özgüdür."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
YELLOW, COBALT, WHITE, VIOLET, ORANGE, ROYAL, NAVY, CRIMSON, GOLD = "#FFC21A", "#1C49C2", "#F4F6FA", "#6428B8", "#FF641A", "#1D6FE0", "#1B2C5A", "#C81E34", "#FFC928"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, RUBBER = "#23262E", "#3A404B", "#1E2A40", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#2A2C33"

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

def wheels(c, r, w, rim, spokes, color, T=8):
    """Toprak lastiği: dış yarıda iri kauçuk bloklar, iç yarı düz; tabanda her zaman bir blok yere basar. Jant açık kolludur."""
    c.R = r; h = w/2; v = r-34; ng = lambda R, n=10: ngon(R, n); t = c.tire = Part(f"{c.title}: toprak lastiği", RUBBER)
    pts = []
    for i in range(T):
        a = 2*math.pi*i/T-math.pi/2; u, b = .23*2*math.pi/T, .31*2*math.pi/T; q = r/math.cos(u)
        pts += [(q*math.cos(a-u), q*math.sin(a-u)), (q*math.cos(a+u), q*math.sin(a+u)), (v*math.cos(a+b), v*math.sin(a+b)), (v*math.cos(a-b+2*math.pi/T), v*math.sin(a-b+2*math.pi/T))]
    t.px("lugs", pts, -36, h-26, note="İri toprak dişleri"); t.px("carcass", ng((r-6)/math.cos(math.pi/10)), -h, -36, note="Lastiğin iç yarısı"); t.loft("outer_shoulder", f"yz({h-26:g})", ng(v-4), f"yz({h:g})", ng(v-34), note="Dış omuz")
    n = t.nm("rim_seat"); t.note("Jant yuvası"); t.l += [f"  sketch {n}_plan on yz({h:g}) {{ outline = polygon({P(ng(rim+16))}) }}", f"  {n} = cut({n}_plan, depth: 72)"]
    q = c.rim = Part(f"{c.title}: jant", color); A, B = ngon(rim+4, 10), ngon(rim*.84, 10)
    for i in range(10): j = (i+1) % 10; q.px("rim_ring", ccw([A[i], A[j], B[j], B[i]]), h-64, h-4, note="Jant çemberi" if i == 0 else "")
    pts = []
    for i in range(spokes):
        a = 2*math.pi*i/spokes
        for da, R in ((-.26*math.pi/spokes, rim*.9), (.26*math.pi/spokes, rim*.9), (math.pi/spokes, rim*.32)): pts.append((R*math.cos(a+da), R*math.sin(a+da)))
    q.px("spokes", pts, h-60, h-18, note="Kalın kollar"); q.px("hub", ngon(66, 6), h-60, h+10, note="Tek bijonlu göbek")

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
    for i in range(k): lean(s, "coil", f(.24+i*.2), f(.36+i*.2), r, 6, True, "Yay sarımı" if i == 0 else "")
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

def tube(p, n, pts, t, x0, x1, mir=False, note=""):
    """YZ düzleminde kırık çizgi boyunca kare boru; köşeler gönyelidir."""
    N = []
    for (a, b), (c, d) in zip(pts, pts[1:]): l = math.hypot(c-a, d-b); N.append((-(d-b)/l, (c-a)/l))
    o = []
    for i, (y, z) in enumerate(pts):
        a, b = N[max(i-1, 0)], N[min(i, len(N)-1)]; m = (a[0]+b[0], a[1]+b[1]); k = 2/(m[0]**2+m[1]**2); o.append((m[0]*k*t/2, m[1]*k*t/2))
    p.px(n, ccw([(y+u, z+v) for (y, z), (u, v) in zip(pts, o)]+[(y-u, z-v) for (y, z), (u, v) in list(zip(pts, o))[::-1]]), x0, x1, mir, note)
def arch(p, n, y, z, r, t, a0, a1, k, x0, x1, note=""):
    """Tekeri saran açık çamurluk; açılar derece, 90 = tepe."""
    q = lambda R: [(y+R*math.cos(math.radians(a0+(a1-a0)*i/k)), z+R*math.sin(math.radians(a0+(a1-a0)*i/k))) for i in range(k+1)]
    p.px(n, ccw(q(r)+q(r+t)[::-1]), x0, x1, True, note)
def bolted(c, p, f, r, r0, x0, x1, tops=(0, 0), inset=30, floor=300, gap=36):
    """Bağlama çamurluk: ayrı renk parça f; teker boşluğu hem gövdeden hem çamurluktan kesilir."""
    boxflare(c, f, r, r0, x0, x1, tops, inset, floor, gap)
    for y in (-1300, 1300): p.pocket_x("wheel_well", octa(y, r, r+gap), 1150, 462)

# ---------- bu dünyaya özgü donanım
def mudflaps(c, color, x0, x1, yr, z0, z1, yf=-770):
    """Arka paçalık sallanır, ön paçalık sabittir."""
    q = c.part("mudflaps", "arka çamur paçalığı", color); q.box("mudflap", x0, x1, yr, yr+24, z0, z1, True, "Çamur paçalığı"); c.move("mudflaps", ["mudflaps"], "swing", (0, yr+12, z1), (1, 0, 0), 12, 1.6)
    if yf: c.part("front_flaps", "ön çamur paçalığı", color).box("front_flap", x0+20, x1-10, yf, yf+24, z0+40, z1-60, True, "Ön paçalık")
def number_all(c, text, D, door, rear=None, roof=None, color=BLACK):
    """door = (h, y, z, çıkıntı); rear = (h, y, x, z); roof = (h, z, y, x)."""
    n = c.part("number", "yarış numarası", color); side_no(n, text, door[0], D+door[3], door[1], door[2])
    if rear: rear_no(n, text, *rear)
    if roof: roof_no(n, text, *roof)

def stagehatch():
    c = Car("stagehatch", "Etap hatch"); p = c.part("paint", "boyalı gövde", YELLOW); D = 845; R = 455
    hood = [(-1860,870),(-900,985)]
    c.body(p, [(-1900,310),(-1985,400),(-1975,760),(-1860,870),(-900,985),(1350,1045),(1830,1055),(1900,990),(1900,560),(1780,330)],
        [(-690,-2000),(690,-2000),(800,-1860),(D,-1000),(D,1720),(810,1910),(-810,1910),(-D,1720),(-D,-1000),(-800,-1860)],
        [(-780,300),(780,300),(D+10,400),(D+10,890),(745,1065),(-745,1065),(-D-10,890),(-D-10,400)], "Kısa, geniş omuzlu gövde")
    boxflare(c, p, R, 605, 735, 1035, (25, 60), 24, floor=330, gap=44)
    c.cabin(p, (745,-900,1660), 965, (612,-380,1240), 1530, "Yatık arkalı kabin")
    hollow(p, (640,-690,1480), 905, (558,-320,1150), 1475, [[(-690,1065),(260,1065),(260,1460),(-330,1460)], [(370,1065),(1250,1065),(1060,1460),(370,1460)]], [(-610,1105),(610,1105),(522,1450),(-522,1450)], 1830, 960)
    windscreen(c, [(-662,1030),(662,1030),(568,1480),(-568,1480)], -100)
    k = c.part("carbon", "siyah parçalar", BLACK)
    skid(k, -2010, 262, 430, "Karter koruması"); k.pz("splitter", [(-700,-2100),(700,-2100),(930,-1920),(930,-1760),(-930,-1760),(-930,-1920)], 350, 396, note="Ön splitter"); k.box("rock_slider", 790, 965, -720, 720, 268, 335, True, "Yan kızak")
    Y(k, "grille", [(-640,440),(-600,690),(600,690),(640,440)], -2004, -1900, note="Ön hava girişi"); Y(k, "rear_panel", [(-790,430),(-790,900),(790,900),(790,430)], 1860, 1916, note="Koyu arka panel")
    X(k, "roof_scoop", [(-330,1520),(-330,1640),(-240,1655),(330,1540)], -210, 210, note="Tavan hava kepçesi"); ribbon(k, "hood_vent", [(-1480,915),(-1130,957)], -330, 330, 14, note="Kaput havalandırması")
    [k.box("louver", 800, 965, y-45, y+45, 985, 1052, True, "Çamurluk ızgarası" if y > 1300 else "") for y in (1390, 1210)]
    diffuser(k, 560, 1560, 2000, 300, 430, (0, 250, 480)); Y(k, "wing_low", box2(-742, 742, 1200, 1238), 1770, 2080, note="Alt kanat")
    # arka camı çerçeveleyen kapı kanat
    b = c.part("wing", "mavi çerçeve kanat", COBALT); X(b, "wing_frame", [(1500,1035),(1560,1300),(1500,1660),(2170,1770),(2170,1500),(1960,1180),(1890,1035)], 742, 776, True, "Gövdeye inen kanat levhası")
    p.px("wing_main", ccw([(1530,1655),(1560,1712),(2130,1800),(2150,1750)]), -744, 744, note="Yüksek ana kanat"); X(k, "wing_stay", [(1130,1510),(1560,1690),(1640,1690),(1290,1470)], 300, 334, True, "Tavana bağlanan ayak")
    b.box("wing_lip", -744, 744, 2118, 2152, 1752, 1850, note="Mavi kanat dudağı")
    v = c.part("livery", "mavi livre", COBALT)
    X(v, "door_wedge", [(-740,410),(740,410),(740,870),(560,870),(180,560),(-740,560)], D-4, D+20, True, "Kapı altından arkaya yükselen mavi kama"); ribbon(v, "hood_flash", hood, 330, 640, 14, note="Kaputta tek yana mavi şerit"); ribbon(v, "hood_line", hood, 230, 280, 14)
    v.box("roof_side", 420, 580, -360, 1200, 1518, 1544, True, "Tavan kenar şeritleri"); v.box("splitter_edge", -690, 690, -2116, -2092, 354, 392, note="Splitter kenarı")
    w = c.part("plate", "beyaz bloklar", WHITE); slash(w, "door_plate", D+12, -560, -60, 540, 900, .1, note="Numara plakası"); w.box("roof_plate", -310, 310, 480, 1090, 1518, 1550, note="Tavan numara alanı"); w.box("rear_plate", -250, 250, 1908, 1936, 660, 860, note="Arka numara alanı"); w.box("frame_block", 774, 788, 1700, 2020, 1540, 1640, True, "Kanat levhası bloğu"); slash(w, "sponsor", D+20, 250, 480, 440, 520, .3, note="Sponsor bloğu")
    number_all(c, "26", D, (270, -290, 720, 20), (145, 1936, 0, 760), (440, 1550, 790))
    o = c.part("accent", "turuncu bloklar", ORANGE); slash(o, "sponsor", D+20, 540, 690, 440, 520, .3, note="Sponsor bloğu"); o.box("scoop_edge", -200, 200, -345, -322, 1600, 1645, note="Kepçe ağzı"); ribbon(o, "nose_block", [(-1850,871),(-1690,890)], -560, -300, 14, note="Burun bloğu")
    pd = c.part("lamp_rack", "ışık rafı", BLACK); pd.px("lamp_rack", ccw([(-1840,870),(-1950,900),(-1950,1070),(-1810,1090),(-1740,885)]), -470, 470, note="Burun üstünde tek kasalı ışık rafı")
    mirror(c, COBALT, 700, 800, 990, -680, -570, 1030, 1140); cage(c, 650, 930, 552, 1472, 560, (1320, 980), color=WHITE); driver(c, 300, 20, 1130, "#23304F", WHITE, COBALT, 155)
    s = c.part("stops", "stoplar", STOP); Y(s, "tail_lamp", [(560,870),(790,870),(790,540),(710,540),(710,800),(560,800)], 1908, 1950, True, "Dış köşede köşeli stop"); s.box("third_stop", -420, 420, 2072, 2094, 1204, 1234, note="Alt kanatta ince stop")
    aerial(c, -480, 1180, 1525, 520, 10, 1.9); mudflaps(c, COBALT, 735, 1010, 1905, 170, 540); outlet(c, -610, -390, 470, 580, 1820, 2030, False); tow(c, 520, 1916, 610, (540, 600, -2110, -1980, 400, 520), ORANGE)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 690, 765, -1990, -1820, 560, 850, True, "Köşede dik far"); l.box("rack_lamp", -430, 430, -1972, -1942, 935, 1040, note="Tek parça ışık çubuğu")
    wheels(c, R, 330, 280, 5, WHITE); return c

def midwedge():
    c = Car("midwedge", "Ortadan motorlu etap coupesi"); p = c.part("paint", "boyalı gövde", WHITE); D = 855; R = 450
    hood = [(-1990,570),(-1000,850)]
    c.body(p, [(-1960,300),(-2110,390),(-2110,470),(-1990,570),(-1000,850),(-600,890),(300,950),(1500,985),(1990,985),(2050,920),(2030,600),(1880,340)],
        [(-560,-2130),(560,-2130),(790,-1920),(D,-1000),(D,1850),(820,2060),(-820,2060),(-D,1850),(-D,-1000),(-790,-1920)],
        [(-790,290),(790,290),(D+10,390),(D+10,820),(730,1000),(-730,1000),(-D-10,820),(-D-10,390)], "Kama burunlu, kısa kuyruklu gövde")
    boxflare(c, p, R, 600, 700, 1035, (-20, 55), 26, floor=320, gap=42)
    c.cabin(p, (700,-960,900), 880, (535,-380,400), 1390, "Öne alınmış alçak kabin")
    hollow(p, (605,-740,760), 830, (478,-320,345), 1340, [[(-700,965),(170,965),(170,1325),(-335,1325)], [(270,965),(640,965),(430,1325),(270,1325)]], None, 0, 0)
    windscreen(c, [(-610,940),(610,940),(492,1342),(-492,1342)], -100)
    p.px("engine_cover", ccw([(330,860),(390,1385),(560,1400),(1560,1090),(1900,960)]), -400, 400, note="Tavandan kuyruğa inen motor kapağı")
    X(p, "side_scoop", [(230,900),(420,1200),(760,1240),(1500,1110),(1620,930)], 560, 830, True, "Kapı arkasında yüksek hava kepçesi")
    k = c.part("carbon", "siyah parçalar", BLACK)
    X(k, "scoop_mouth", [(205,900),(388,1190),(428,1190),(250,900)], 590, 800, True, "Kepçe ağzı"); k.pz("splitter", [(-590,-2240),(590,-2240),(940,-1990),(940,-1780),(-940,-1780),(-940,-1990)], 262, 310, note="Ön splitter"); k.box("rock_slider", 790, 965, -720, 720, 262, 330, True, "Yan kızak")
    [ribbon(k, "cover_slat", [(y, 1400-(y-560)*.31), (y+95, 1400-(y-465)*.31)], -330, 330, 32, note="Motor kapağı ızgarası" if y < 700 else "") for y in (640, 820, 1000, 1180, 1360)]
    ribbon(k, "nose_vent", [(-1640,669),(-1290,768)], -430, 430, 14, note="Burun radyatör çıkışı"); Y(k, "nose_intake", [(-430,330),(430,330),(400,430),(-400,430)], -2130, -2040, note="Burun hava girişi")
    Y(k, "tail_recess", [(-790,440),(-800,880),(800,880),(790,440)], 2010, 2066, note="Açık koyu arka bölüm"); diffuser(k, 700, 1650, 2260, 285, 470, (130, 370, 610), "Uzun difüzör")
    X(k, "wing_pylon", [(1700,960),(2080,1420),(2230,1440),(1960,960)], 430, 470, True, "Kanat ayağı"); X(k, "wing", [(1960,1400),(1985,1452),(2430,1530),(2450,1480)], -960, 960, note="Kuyruktan taşan alçak, geniş kanat")
    X(k, "roof_intake", [(-150,1380),(-150,1490),(-60,1505),(480,1410)], -260, 260, note="Tavan yağ soğutucusu")
    m = c.part("metal", "arkada görünen aktarma", METAL); m.box("gearbox", -170, 170, 1960, 2140, 480, 660, note="Açıkta duran şanzıman"); [m.box("recess_bar", -640, 640, 2060, 2086, z, z+30, note="Arka koruma çubuğu" if z < 720 else "") for z in (700, 770)]
    v = c.part("livery", "mor livre", VIOLET)
    X(v, "door_wedge", [(-300,410),(720,410),(720,880),(420,880)], D-4, D+20, True, "Arkaya açılan mor kama"); ribbon(v, "nose_band", [(-1980,573),(-1720,646)], -640, 640, 13, note="Mor burun bandı"); ribbon(v, "hood_side", [(-1720,646),(-1010,847)], 520, 650, 13, True, "Kaput kenar şeritleri"); X(v, "scoop_stripe", [(560,1222),(760,1254),(1500,1124),(1500,1080),(760,1200),(560,1180)], 640, 760, True, "Kepçe şeridi")
    X(v, "end_plate", [(1880,1200),(1880,1500),(2500,1610),(2500,1330),(2280,1200)], 958, 986, True, "Kanat uç levhası"); v.box("deck_band", -560, 560, 1900, 2030, 965, 1000, note="Kuyruk bandı")
    o = c.part("accent", "turuncu bloklar", ORANGE); slash(o, "door_line", D+10, -470, -400, 400, 880, 1.0, note="Turuncu eğik çizgi"); o.box("wing_lip", -956, 956, 2420, 2452, 1484, 1575, note="Turuncu kanat dudağı"); o.box("splitter_edge", -580, 580, -2256, -2232, 266, 306, note="Splitter kenarı"); slash(o, "sponsor", D+20, 420, 660, 440, 520, .3, note="Sponsor bloğu"); o.box("roof_edge", -500, 500, 250, 330, 1376, 1408, note="Tavan arka kenarı")
    y = c.part("plate", "sarı plakalar", GOLD); slash(y, "door_plate", D+12, -740, -330, 480, 830, .1, note="Numara plakası"); y.box("rear_plate", -260, 260, 2060, 2094, 800, 960, note="Arka numara alanı")
    number_all(c, "11", D, (260, -515, 655, 20), (122, 2094, 0, 880))
    n = c.parts["number"]
    for i, q in enumerate(digits("11", 200)): n.px("plate_number", ccw([(2180+u, 1420+z) for u, z in q]), 978, 1000, note="Uç levha numarası" if i == 0 else ""); n.px("plate_number", ccw([(2180-u, 1420+z) for u, z in q]), -1000, -978)
    mirror(c, ORANGE, 640, 760, 940, -700, -600, 960, 1060); cage(c, 590, 880, 462, 1336, 250, None, color=ORANGE); driver(c, 250, -60, 1030, "#2B3040", VIOLET, WHITE, 145)
    slats(c, (560, 650, 740), 55, 2060, 2104, 520, 820, 30)
    b = c.part("rain", "toz ışığı", STOP); b.box("rain_light", 480, 760, 2446, 2466, 1500, 1545, note="Kanat arkasında toz ışığı"); c.move("rain_light", ["rain"], "pulse", (620, 2456, 1522), (0, 1, 0), .15, 2)
    outlet(c, -520, -270, 540, 650, 1960, 2230, False); tow(c, 420, 2066, 560, (-60, 0, -2250, -2110, 312, 430), GOLD); mudflaps(c, ORANGE, 720, 1015, 1910, 170, 520)
    l = c.part("lamps", "farlar", LAMP); Y(l, "headlamp", [(500,490),(760,490),(740,560),(500,545)], -2110, -1960, True, "İnce far"); l.box("hood_lamp", -300, 300, -1905, -1850, 600, 690, note="Burunda tek parça far çubuğu")
    wheels(c, R, 335, 285, 6, ORANGE); return c

def stagesaloon():
    c = Car("stagesaloon", "Klasik etap sedanı"); p = c.part("paint", "boyalı gövde", ROYAL); D = 815; R = 455
    hood = [(-1990,880),(-840,960)]; boot = [(1290,1012),(2010,1030)]
    c.body(p, [(-2020,320),(-2090,410),(-2080,810),(-1990,880),(-840,960),(1180,1010),(2020,1030),(2080,970),(2070,540),(1960,340)],
        [(-740,-2100),(740,-2100),(800,-1960),(D,-1000),(D,1900),(790,2090),(-790,2090),(-D,1900),(-D,-1000),(-800,-1960)],
        [(-765,310),(765,310),(D+10,410),(D+10,880),(735,1040),(-735,1040),(-D-10,880),(-D-10,410)], "Uzun, köşeli üç hacimli gövde")
    f = c.part("flares", "turuncu bağlama çamurluk", ORANGE); bolted(c, p, f, R, 600, 730, 1025, (15, 25), 26, 340, 44)
    c.cabin(p, (715,-760,1180), 950, (596,-290,840), 1475, "Ortada duran dik kabin")
    hollow(p, (620,-570,1040), 890, (542,-235,780), 1425, [[(-560,1030),(120,1030),(120,1410),(-260,1410)], [(220,1030),(920,1030),(780,1410),(220,1410)]], [(-590,1065),(590,1065),(508,1400),(-508,1400)], 1300, 640)
    windscreen(c, [(-638,1010),(638,1010),(552,1428),(-552,1428)], -50)
    k = c.part("carbon", "siyah parçalar", BLACK)
    skid(k, -2110, 262, 520, "Karter koruması"); k.pz("splitter", [(-780,-2190),(780,-2190),(900,-2010),(900,-1800),(-900,-1800),(-900,-2010)], 350, 396, note="Ön splitter"); k.box("rock_slider", 760, 930, -720, 720, 272, 338, True, "Yan kızak")
    Y(k, "grille", [(-770,560),(-770,800),(770,800),(770,560)], -2108, -2000, note="Boydan boya ızgara"); Y(k, "rear_panel", [(-770,620),(-770,900),(770,900),(770,620)], 2030, 2092, note="Boydan boya koyu arka panel"); X(k, "lower_rear", [(1970,320),(2090,520),(2090,570),(2040,570),(1950,380)], -720, 720, note="Koyu arka alt panel")
    ribbon(k, "hood_panel", [(-1900,886),(-870,958)], -430, 430, 14, note="Mat siyah kaput"); diffuser(k, 540, 1650, 2160, 300, 420, (0, 250, 480)); X(k, "roof_scoop", [(-200,1465),(-200,1570),(-110,1580),(300,1485)], -170, 170, note="Tavan hava girişi")
    X(k, "wing_foot", [(1930,1010),(2010,1250),(2090,1250),(2050,1010)], 560, 594, True, "Alçak kanat ayağı"); X(k, "wing", [(1890,1235),(1910,1280),(2230,1335),(2245,1295)], -800, 800, note="Bagaj ucunda alçak kanat"); endplates(k, [(1860,1140),(1860,1330),(2270,1400),(2270,1170)], 798)
    # bagaj üstünde kayışlı stepne
    k.box("spare_mount", -430, -60, 1390, 1760, 1005, 1050, note="Stepne yuvası"); tyre_flat(c, -245, 1575, 1040, 375, 200, WHITE)
    a = c.part("accent", "turuncu bloklar", ORANGE); a.box("spare_strap", -660, 170, 1540, 1610, 1238, 1256, note="Stepne kayışı"); [a.box("strap_side", x, x+22, 1540, 1610, 1000, 1250) for x in (-662, 150)]; a.box("wing_lip", -796, 796, 2216, 2246, 1296, 1372, note="Kanat dudağı"); a.box("splitter_edge", -770, 770, -2206, -2182, 354, 392, note="Splitter kenarı")
    w = c.part("livery", "beyaz livre", WHITE)
    X(w, "side_stripe", [(-690,500),(690,500),(690,640),(180,640),(-120,880),(-420,880),(-120,640),(-690,640)], D-4, D+18, True, "Kırılarak yükselen beyaz şerit"); w.box("roof_panel", -560, 560, 330, 830, 1462, 1488, note="Beyaz tavan arkası"); ribbon(w, "hood_edge", hood, 500, 640, 12, True, "Kaput kenar şeritleri"); ribbon(w, "boot_edge", boot, 500, 640, 12, True, "Bagaj kenar şeritleri")
    w.box("boot_box", 250, 470, 1420, 1840, 1010, 1130, note="Takım kutusu"); w.box("rear_plate", -250, 250, 2084, 2112, 670, 850, note="Arka numara alanı"); w.box("door_plate", D-4, D+26, 230, 660, 520, 860, True, "Numara plakası")
    number_all(c, "72", D, (250, 445, 690, 28), (135, 2112, 0, 760), (380, 1488, 580))
    g = c.part("sponsors", "sarı bloklar", GOLD); slash(g, "sponsor", D+18, -640, -440, 530, 605, .3, note="Sponsor bloğu"); g.box("box_lid", 240, 480, 1410, 1850, 1126, 1156, note="Takım kutusu kapağı")
    pod = c.part("lamp_rack", "ışık rafı", BLACK); pod.box("lamp_rack", -600, 600, -2090, -1960, 850, 1080, note="Burunda dörtlü ışık rafı")
    mirror(c, ORANGE, 670, 770, 950, -570, -470, 1010, 1110); cage(c, 630, 910, 535, 1420, 520, (1000, 950), color=METAL); driver(c, 290, 40, 1100, "#E9EDF4", ORANGE, ROYAL, 150)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 420, 760, 2084, 2124, 780, 870, True, "Yatay stop"); s.box("tail_low", 660, 760, 2084, 2124, 650, 785, True, "Stop köşesi")
    aerial(c, 440, 760, 1470, 560, 10, 1.7); mudflaps(c, GOLD, 730, 1005, 1905, 170, 540); outlet(c, 420, 660, 440, 550, 2000, 2190, False); tow(c, -520, 2092, 560, (-640, -580, -2200, -2080, 400, 530), GOLD)
    l = c.part("lamps", "farlar", LAMP); [l.box("rack_lamp", x, x+260, -2112, -2080, 880, 1050, note="Dörtgen uzak far" if x < -500 else "") for x in (-575, -285, 25, 315)]; l.box("headlamp", 560, 750, -2116, -2060, 610, 760, True, "Dörtgen far")
    wheels(c, R, 325, 285, 6, GOLD); return c

def crosskart():
    c = Car("crosskart", "Kros kart"); p = c.part("paint", "boyalı gövde", ORANGE); R = 455
    c.body(p, [(-1940,330),(-2090,430),(-2080,540),(-1880,650),(-980,850),(-520,930),(700,960),(760,560),(720,330)],
        [(-240,-2110),(240,-2110),(520,-1000),(600,-520),(600,740),(-600,740),(-600,-520),(-520,-1000)],
        [(-540,320),(540,320),(610,410),(610,800),(480,980),(-480,980),(-610,800),(-610,410)], "Dar, sivri burunlu tekne gövde")
    c.cab = ((540,-620,720), 900, (460,-150,540), 1520)
    p.loft("cockpit", "xy(580)", box2(-490,490,-420,660), "xy(1020)", box2(-500,500,-440,680), note="Açık kokpit", cut=True)
    X(p, "side_pod", [(-520,390),(-420,720),(420,800),(760,700),(760,390)], 590, 930, True, "Yan radyatör kutusu")
    X(p, "engine_cowl", [(560,1130),(560,1420),(700,1440),(1500,1110),(1500,980)], -190, 190, note="Başlık arkasından inen dar motor kaportası")
    f = c.part("tubes", "lacivert boru şasi", NAVY)
    tube(f, "cage_side", [(-620,890),(-60,1520),(620,1540),(1240,1010),(1960,930)], 54, 430, 484, True, "Burundan kuyruğa inen kafes borusu"); tube(f, "main_hoop", [(660,880),(560,1520)], 52, 430, 482, True); tube(f, "rear_low", [(700,430),(1960,500)], 58, 390, 446, True, "Arka alt boru"); tube(f, "rear_post", [(1930,500),(1930,930)], 54, 390, 444, True, "Arka dikme")
    for i, (y, z) in enumerate(((-86, 1494), (590, 1512), (1905, 905), (1905, 480))): f.box("cross_tube", -436, 436, y, y+52, z, z+52, note="Ara boru" if i == 0 else "")
    Y(f, "roof_x", [(-420,905),(-360,905),(420,1500),(360,1500)], 592, 640, note="Çapraz destek"); tube(f, "side_guard", [(-640,480),(-560,560),(760,600)], 56, 940, 996, True, "Yan koruma borusu"); f.box("guard_stay", 900, 960, 60, 120, 555, 610, True)
    a = c.part("arms", "salıncak kolları", METAL)
    for y in (-1300, 1300):
        for dy, z in ((-210, 420), (150, 420), (-30, 620)): a.box("arm", 380, 730, y+dy, y+dy+58, z, z+46, True, "Salıncak kolu" if y < 0 and dy < -100 else "")
    springs(c, GOLD, (650, -1250, 540), (440, -1220, 930), 74, "Ön amortisör", 2); springs(c, GOLD, (650, 1340, 540), (440, 1230, 1090), 84, "Uzun stroklu arka amortisör", 3)
    k = c.part("carbon", "siyah parçalar", BLACK)
    X(k, "nose_wing", [(-2260,340),(-2240,385),(-1960,440),(-1940,395)], -900, 900, note="Boydan boya ön kanat"); k.box("belly", -580, 580, -1100, 740, 268, 335, note="Alt kızak"); k.box("belly_rear", -440, 440, 720, 1980, 330, 396, note="Arka kızak"); Y(k, "firewall", box2(-470, 470, 560, 1150), 690, 730, note="Motor bölme duvarı")
    X(k, "pod_mouth", [(-560,400),(-470,700),(-420,700),(-500,400)], 630, 890, True, "Radyatör ağzı"); diffuser(k, 420, 1700, 2150, 290, 430, (0, 210, 390)); X(k, "airbox_mouth", [(545,1180),(545,1400),(575,1400),(575,1180)], -150, 150, note="Hava kutusu ağzı")
    X(k, "wing_leg", [(1700,930),(1900,1660),(2010,1660),(1880,930)], 300, 338, True, "Uzun kanat ayağı")
    w = c.part("wing", "beyaz kanat", WHITE); X(w, "wing", [(1660,1640),(1690,1700),(2220,1800),(2240,1745)], -930, 930, note="Yüksek ve geniş arka kanat")
    X(p, "end_plate", [(1590,1480),(1590,1720),(2300,1860),(2300,1560),(2120,1480)], 928, 956, True, "Kanat uç levhası"); k.box("wing_lip", -926, 926, 2208, 2238, 1752, 1850, note="Kanat dudağı"); X(p, "nose_plate", [(-2300,300),(-2300,460),(-1920,560),(-1880,420),(-1940,300)], 898, 924, True, "Ön kanat levhası")
    e = c.part("engine", "açıkta motor", CARBON); e.box("engine_block", -290, 290, 780, 1420, 480, 930, note="Açıkta duran motor"); e.box("gearbox", -190, 190, 1415, 1820, 500, 760, note="Şanzıman"); [e.box("engine_fin", 285, 330, y, y+60, 560, 880, True, "Soğutma kanadı" if y < 850 else "") for y in (840, 1160)]
    q = c.part("belt", "kayış kapağı", GOLD); q.box("belt_cover", -400, -300, 860, 1330, 600, 860, note="Kayış kapağı"); c.move("engine_shake", ["engine", "belt"], "slide", (0, 1100, 700), (1, 0, 0), 7, 9)
    v = c.part("livery", "lacivert livre", NAVY); ribbon(v, "nose_stripe", [(-1870,652),(-980,850)], -90, 90, 13, note="Burun şeridi"); slash(v, "pod_wedge", 930, 230, 640, 400, 690, .2, note="Yan kutuda koyu kama"); X(v, "plate_wedge", [(1960,1490),(2130,1490),(2290,1570),(2290,1845),(2090,1805)], 952, 968, True, "Uç levhada koyu kama")
    y = c.part("plate", "beyaz bloklar", "#FBFBF7"); slash(y, "pod_plate", 930, -400, 40, 430, 690, .12, note="Yan numara alanı"); y.box("rear_plate", -240, 240, 1950, 1978, 600, 800, note="Arka numara alanı"); [y.box("plate_mount", x, x+50, 1900, 1960, 560, 840) for x in (-200, 150)]; X(y, "cowl_plate", [(760,1436),(760,1462),(1330,1212),(1330,1186)], -170, 170, note="Kaporta numara alanı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "95", 200, 939, -165, 558); rear_no(n, "95", 145, 1978, 0, 700)
    mirror(c, NAVY, 470, 620, 800, -330, -230, 1130, 1220); driver(c, 0, 180, 1080, WHITE, GOLD, NAVY, 155)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 380, 450, 1950, 1992, 540, 900, True, "Çerçeve dikmesinde dik stop"); b = c.part("rain", "toz ışığı", STOP); b.box("rain_light", -360, 360, 2234, 2254, 1775, 1815, note="Kanat arkasında toz ışığı"); c.move("rain_light", ["rain"], "pulse", (0, 2244, 1795), (0, 1, 0), .15, 2)
    m = c.parts["metal"]; X(m, "exhaust_run", [(820,900),(820,990),(1500,1060),(1840,900),(2080,900),(2080,800),(1800,800),(1480,950)], -385, -290, note="Yandan dolaşan egzoz"); d = c.part("bores", "egzoz içi", BLACK); d.box("exhaust_bore", -368, -307, 2050, 2088, 818, 882, note="Egzoz ağzı")
    tow(c, 300, 1960, 420, None, GOLD); mudflaps(c, NAVY, 730, 1000, 1830, 200, 560, None); a.box("flap_arm", 430, 990, 1810, 1856, 540, 590, True, "Paçalık askısı")
    for i, y0 in enumerate((-1300, 1300)): arch(p, "fender", y0, R, R+62, 46, 150 if i else 140, 20 if i else 44, 4, 700, 1020, "Tekeri örten ince çamurluk" if i == 0 else ""); a.box("fender_stay", 640, 730, y0-28, y0+28, 620, R+R+70, True, "Çamurluk ayağı" if i == 0 else "")
    l = c.part("lamps", "farlar", LAMP); l.box("nose_lamp", -200, 200, -2125, -2050, 480, 535, note="Burunda tek parça far"); l.box("roof_bar", -390, 390, -150, -98, 1540, 1610, note="Tavan ışık çubuğu"); [f.box("bar_foot", *sorted((s0*330, s0*370)), -112, -60, 1500, 1580) for s0 in (-1, 1)]
    wheels(c, R, 345, 270, 5, WHITE); return c

def trail4x4():
    c = Car("trail4x4", "Orman 4x4'ü"); p = c.part("paint", "boyalı gövde", CRIMSON); D = 845; R = 475
    hood = [(-1830,1075),(-870,1130)]
    c.body(p, [(-1800,480),(-1920,580),(-1920,980),(-1830,1075),(-870,1130),(1680,1160),(1760,1100),(1760,620),(1680,480)],
        [(-760,-1940),(760,-1940),(830,-1840),(D,-1000),(D,1700),(815,1775),(-815,1775),(-D,1700),(-D,-1000),(-830,-1840)],
        [(-790,470),(790,470),(D+10,560),(D+10,1060),(790,1170),(-790,1170),(-D-10,1060),(-D-10,560)], "Kısa, yüksek ve dik gövde")
    f = c.part("flares", "koyu çamurluk", CARBON); bolted(c, p, f, R, 640, 740, 1035, (10, 10), 22, 440, 58)
    w = c.part("top", "beyaz üst kabin", WHITE); c.cabin(w, (765,-800,1715), 1100, (675,-500,1560), 1790, "Beyaz, dik üst kabin")
    p.loft("cockpit", "xy(1020)", rect(690,-660,1600), "xy(1260)", rect(690,-660,1600), note="Oyuk kabin içi", cut=True)
    hollow(w, (680,-650,1610), 1030, (608,-430,1470), 1735, [[(-590,1225),(190,1225),(190,1680),(-420,1680)], [(330,1225),(1330,1225),(1260,1680),(330,1680)]], [(-640,1290),(640,1290),(590,1690),(-590,1690)], 2100, 1100)
    windscreen(c, [(-695,1170),(695,1170),(620,1725),(-620,1725)], -200)
    k = c.part("carbon", "siyah parçalar", BLACK)
    skid(k, -1960, 390, 600, "Ön kızak"); Y(k, "grille", [(-770,640),(-770,930),(770,930),(770,640)], -1948, -1840, note="Boydan boya ızgara"); k.box("front_bumper", -900, 900, -2030, -1900, 500, 620, note="Çelik ön tampon"); k.box("rock_slider", 780, 975, -700, 700, 430, 510, True, "Kaya kızağı")
    ribbon(k, "hood_panel", [(-1700,1082),(-960,1125)], -420, 420, 14, note="Mat siyah kaput"); Y(k, "rear_bumper", box2(-860, 860, 500, 650), 1740, 1850, note="Çelik arka tampon"); k.box("cargo_floor", -640, 640, 640, 1560, 1010, 1050, note="Koyu arka bölme tabanı")
    k.box("snorkel_pipe", 790, 875, -790, -690, 1050, 1800, note="Yüksek hava borusu"); k.box("snorkel_head", 770, 900, -840, -660, 1800, 1930, note="Hava borusu başlığı"); X(k, "roof_wing", [(1470,1840),(1490,1890),(1930,1960),(1945,1915)], -760, 760, note="Tavan arka kanadı"); X(k, "wing_leg", [(1330,1780),(1500,1880),(1640,1890),(1500,1780)], 420, 456, True, "Kanat ayağı"); X(p, "wing_end", [(1430,1790),(1430,1900),(1980,1995),(1980,1800),(1880,1790)], 758, 784, True, "Kanat ucu")
    k.box("winch", -330, 330, -2090, -2020, 520, 640, note="Vinç gövdesi")
    m = c.part("metal", "çelik donanım", METAL); m.box("axle", -700, 700, 1250, 1350, 420, 530, note="Arka aks"); m.box("axle_case", -160, 160, 1170, 1480, 360, 610, note="Diferansiyel"); tube(m, "bull_bar", [(-1990,600),(-2090,680),(-2090,980),(-1960,1040)], 60, 430, 490, True, "Ön boru koruma"); m.box("bull_cross", -490, 490, -2118, -2062, 900, 960, note="Ön boru")
    X(m, "rear_stay", [(1560,1700),(1610,1700),(1800,1130),(1750,1130)], 700, 752, True, "Arka dış takla borusu"); m.box("stay_tie", -720, 720, 1790, 1838, 1128, 1176, note="Arka bağ borusu")
    springs(c, GOLD, (600, 1200, 560), (570, 1020, 1000), 70, "Arka amortisör", 2)
    k.box("spare_mount", -430, -190, 1740, 1840, 800, 1060, note="Stepne bağlantısı"); tyre_back(c, -310, 1835, 985, 400, 230, WHITE)
    v = c.part("livery", "beyaz livre", WHITE); X(v, "door_wedge", [(-720,600),(700,600),(700,1050),(380,1050),(120,760),(-720,760)], D-4, D+19, True, "Kapı altından yükselen beyaz kama"); ribbon(v, "hood_edge", hood, 520, 660, 12, True, "Kaput kenar şeritleri"); v.box("tail_plate", 180, 640, 1762, 1796, 860, 1080, note="Arka numara alanı")
    g = c.part("accent", "sarı bloklar", GOLD); slash(g, "sponsor", D+19, 260, 470, 630, 715, .3, note="Sponsor bloğu"); slash(g, "door_plate", D+12, -690, -230, 775, 1060, .1, note="Numara plakası"); g.box("bumper_mark", 560, 860, 1846, 1862, 540, 610, True, "Tampon ikaz bloğu"); g.box("wing_lip", -756, 756, 1920, 1948, 1916, 1985, note="Kanat dudağı"); g.box("roof_plate", -330, 330, 300, 940, 1778, 1806, note="Tavan numara alanı")
    number_all(c, "40", D, (215, -445, 917, 20), (170, 1796, 410, 970), (450, 1806, 620))
    r = c.part("mirrors", "ayna", BLACK); r.box("mirror", 900, 1060, -640, -540, 1230, 1390, True, "Ayna"); r.box("mirror_arm", 700, 910, -620, -560, 1250, 1290, True, "Ayna kolu")
    cage(c, 675, 1050, 610, 1732, 470, (1440, 1090), color=CRIMSON); driver(c, 330, -70, 1310, "#2B3040", CRIMSON, WHITE, 160)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 730, 830, 1755, 1800, 760, 1090, True, "Dik stop"); b = c.part("rain", "toz ışığı", STOP); b.box("rain_light", 200, 620, 1760, 1790, 760, 815, note="Plaka altında toz ışığı"); c.move("rain_light", ["rain"], "pulse", (410, 1775, 787), (0, 1, 0), .12, 2)
    aerial(c, -560, 1480, 1790, 600, 9, 1.5); outlet(c, 560, 760, 390, 490, 1600, 1890, False); tow(c, -640, 1850, 580, (520, 580, -2130, -2020, 520, 640), GOLD); mudflaps(c, CRIMSON, 735, 1010, 1955, 240, 640, -790); k.box("flap_arm", 740, 1000, 1840, 1985, 630, 670, True, "Paçalık askısı")
    k.box("light_bar", -600, 600, -470, -390, 1780, 1850, note="Tavan far barı"); pods(c, (150, 440), -500, 1850, 1995, 250)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 560, 750, -1972, -1900, 700, 870, True, "Dörtgen far")
    wheels(c, R, 335, 285, 5, WHITE); return c

ALL = [stagehatch, midwedge, stagesaloon, crosskart, trail4x4]
