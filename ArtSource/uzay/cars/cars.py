"""Uzay araçları: ay yüzeyinde koşan beş yarış aracı. mm; ön -Y, üst +Z. Gerçek marka, kurum ya da başka oyunun aracı örnek alınmadı.
Hepsi elektriklidir: egzoz yerine ısı atan radyatör panelleri, koyu soğutma çıkışı ve ince ışık çizgileri taşır. Lastikler havasız, iri tırnaklıdır.
Siluetler ayrıdır: tek yüksek sırt yüzgeçli prototip, V radyatörlü kamyonet, kutu kanatlı kısa kupa, açık kafesli tek kişilik, uzun tavanlı raid arabası.
Kamera arkadan bakar; ortada iki yuvarlak çıkış, göz gibi çift lamba yoktur, numara levhası çıkışların üstündedir.
Donanım işlevleri (kafes, sürücü, numara, difüzör) öteki yarış dünyalarıyla ortaktır, gövdelerin hepsi bu dünyaya özgüdür."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from carkit import *
from propkit import ngon, box2
ORANGE, TURQ, RUBY, COBALT, YELLOW, WHITE, NAVY = "#FF5A1F", "#10BFB0", "#D11450", "#1D49F0", "#FFC61A", "#F2F4F8", "#141B45"
BLACK, CARBON, GLASS, METAL, STOP, LAMP, SILVER, RUBBER, GLOW, AMBER, RAD = "#23262E", "#3A404D", "#1B2742", "#AEB6C4", "#FF2418", "#FFF3C4", "#D3D8E2", "#33363E", "#4FE3FF", "#FFB020", "#8A93A6"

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

def wheels(c, r, w, rim, spokes, color, lugs=11):
    """Havasız ay lastiği: iri enine tırnaklar, açık kollu jant."""
    c.wheels(r=r, w=w, rim_r=rim, spokes=spokes, rim_color=color); h = w/2; t = c.tire = Part(f"{c.title}: lastik", RUBBER); g = []
    for i in range(lugs):
        for f, R in ((-.30, r), (.30, r), (.38, r-36), (.62, r-36)): a = 2*math.pi*(i+f)/lugs; g.append((round(R*math.cos(a), 2), round(R*math.sin(a), 2)))
    t.px("lug_tread", g, -h+42, h-42, note="İri tırnaklı sırt"); t.loft("inner_wall", f"yz({-h:g})", ngon(r-96, 12), f"yz({-h+44:g})", ngon(r-46, 12), note="İç yanak"); t.loft("outer_wall", f"yz({h-44:g})", ngon(r-46, 12), f"yz({h:g})", ngon(r-96, 12), note="Dış yanak")
    n = t.nm("rim_seat"); t.note("Jant yuvası"); t.l += [f"  sketch {n}_plan on yz({h:g}) {{ outline = polygon({P(ngon(rim+12, 12))}) }}", f"  {n} = cut({n}_plan, depth: 74)"]
    q = c.rim = Part(f"{c.title}: jant", color); A, B = ngon(rim+6, 12), ngon(rim*.84, 12)
    for i in range(12): j = (i+1) % 12; q.px("rim_ring", ccw([A[i], A[j], B[j], B[i]]), h-70, h-4, note="Jant çemberi" if i == 0 else "")
    pts = []
    for i in range(spokes):
        a = 2*math.pi*i/spokes
        for da, R in ((-.24*math.pi/spokes, rim*.92), (.24*math.pi/spokes, rim*.92), (math.pi/spokes, rim*.30)): pts.append((R*math.cos(a+da), R*math.sin(a+da)))
    q.px("spokes", pts, h-66, h-18, note="İnce kollar"); q.px("hub", ngon(62, 6), h-66, h+10, note="Tek bijonlu göbek")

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

# ---------- ay donanımı
def radiator(c, x0, x1, y0, y1, z, n, mir=True, tilt=0, part="radiators", color=SILVER, note="Güvertede ısı radyatörü"):
    """Yatık radyatör: açık çerçeve, koyu petek ve enine kanatçıklar; z = üst yüz, tilt = arkaya yükselme."""
    s = c.parts.get(part) or c.part(part, "ısı radyatörleri", color); k = c.parts.get("cores") or c.part("cores", "radyatör peteği", BLACK); f = lambda y: z+tilt*(y-y0)/(y1-y0)
    X(k, "core", [(y0,f(y0)-60),(y1,f(y1)-60),(y1,f(y1)),(y0,f(y0))], x0, x1, mir, note)
    for i in range(n): y = y0+(y1-y0)*(i+.5)/n; h = (y1-y0)/n*.24; X(s, "radiator_fin", [(y-h,f(y)-40),(y+h,f(y)-40),(y+h+22,f(y)+34),(y-h+22,f(y)+34)], x0+14, x1-14, mir, "Radyatör kanatçığı" if i == 0 else "")
def shut(c, x0, x1, z0, z1, y0, y1):
    """Koyu dikdörtgen soğutma çıkışı (tek yanda)."""
    q = c.part("vent", "soğutma çıkışı", METAL); q.box("vent_case", x0, x1, y0, y1, z0, z1, note="Dikdörtgen soğutma çıkışı"); d = c.part("vent_core", "çıkış içi", BLACK); d.box("vent_core", x0+20, x1-20, y1-40, y1+6, z0+18, z1-18, note="Çıkış içi")

def finproto():
    c = Car("finproto", "Yüzgeçli prototip"); p = c.part("paint", "boyalı gövde", ORANGE); D = 700; R = 465
    c.body(p, [(-1840,440),(-2100,560),(-2100,690),(-1880,830),(-1150,985),(-300,1050),(1450,1050),(2020,985),(2080,920),(2060,650),(1900,470)],
        [(-560,-2150),(560,-2150),(790,-1900),(790,-840),(D,-640),(D,600),(790,820),(790,2030),(690,2100),(-690,2100),(-790,2030),(-790,820),(-D,600),(-D,-640),(-790,-840),(-790,-1900)],
        [(-760,430),(760,430),(800,520),(800,900),(660,1070),(-660,1070),(-800,900),(-800,520)], "Beli ince, alçak prototip gövdesi")
    boxflare(c, p, R, 610, 640, 1046, (0, 50), 40, floor=560, gap=50)
    c.cabin(p, (600,-960,560), 1010, (410,-400,250), 1540, "Dar, öne çekik kabin")
    hollow(p, (510,-760,470), 940, (360,-340,190), 1490, [[(-660,1110),(380,1110),(170,1470),(-390,1470)]], None, 0, 0)
    windscreen(c, [(-520,1075),(520,1075),(400,1500),(-400,1500)], -250)
    X(p, "spine", [(200,1040),(200,1500),(300,1535),(1500,1130),(1700,1040)], -210, 210, note="Kabinden kuyruğa inen omurga")
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-600,-2240),(600,-2240),(960,-2020),(960,-1840),(-960,-1840),(-960,-2020)], 400, 446, note="Geniş ön splitter"); skid(k, -2120, 390, 460)
    X(k, "dive_plane", [(-2000,560),(-1700,690),(-1700,726),(-2010,596)], 790, 985, True, "Burun yanı kanatçığı")
    k.pz("side_floor", [(690,-760),(1010,-700),(1010,640),(690,760)], 392, 440, True, "Yan taban"); X(k, "side_vane", [(-560,440),(-200,440),(-120,700),(-420,760)], 930, 960, True, "Yan taban dikmesi")
    X(k, "side_intake", [(180,560),(300,900),(560,900),(560,560)], 690, 752, True, "Bel hava girişi"); k.box("nose_band", -640, 640, -2126, -2060, 470, 560, note="Alt burun girişi")
    Y(k, "rear_panel", [(-660,600),(-740,900),(740,900),(660,600)], 2050, 2120, note="Koyu arka panel"); diffuser(k, 660, 1700, 2230, 400, 610, (0, 260, 540), "Büyük difüzör")
    v = c.part("navy", "lacivert yüzgeç", NAVY)
    X(v, "dorsal_fin", [(150,1500),(330,1770),(1000,1905),(2130,1960),(2200,1900),(2010,1010),(1400,1010)], -28, 28, note="Boydan sırt yüzgeci"); X(v, "door_wedge", [(-560,480),(160,480),(400,940),(-160,940),(-560,700)], D-6, D+16, True, "Belde lacivert kama")
    X(v, "nose_side", [(-1880,560),(-1560,560),(-1700,850),(-1850,790)], 770, 800, True, "Burun yan bloğu")
    f = c.part("fin_ribs", "yüzgeç radyatörü", SILVER)
    for i in range(5): X(f, "fin_rib", [(760+i*200,1330-i*46),(840+i*200,1312-i*46),(960+i*200,1720-i*10),(880+i*200,1720-i*10)], -52, 52, note="Yüzgeçteki ısı kanatçığı" if i == 0 else "")
    Wp = [(1880,1560),(1900,1602),(2060,1632),(2330,1700),(2340,1668),(2080,1572)]
    X(k, "wing_main", Wp, -960, 960, note="Yüzgecin iki yanına yayılan kanat"); X(k, "wing_flap", [(2230,1712),(2240,1748),(2400,1838),(2410,1808)], -960, 960, note="Üst kanatçık")
    X(k, "wing_stay", [(1900,1020),(1980,1020),(2060,1600),(1980,1600)], 430, 462, True, "Kanat ayağı")
    w = c.part("livery", "beyaz livre", WHITE)
    endplates(w, [(1830,1480),(1850,1700),(2200,1880),(2440,1880),(2440,1560),(2100,1440)], 960); ribbon(w, "nose_stripe", [(-1890,824),(-1160,982)], -330, 330, note="Burunda geniş beyaz blok");
    X(w, "spine_stripe", [(330,1552),(330,1490),(1420,1130),(1440,1172)], -120, 120, note="Omurga şeridi"); Y(w, "tail_plate", [(-300,690),(-330,896),(330,896),(300,690)], 2112, 2150, note="Arka numara alanı"); w.box("side_plate", D-6, D+30, -420, -40, 560, 830, True, "Numara levhası")
    slash(w, "flare_block", 1030, 1180, 1330, 940, 1030, .5, up=24, note="Çamurluk bloğu")
    g = c.part("glow", "ışık çizgileri", GLOW); X(g, "fin_light", [(330,1770),(330,1802),(1000,1937),(2130,1992),(2130,1960),(1000,1905)], -20, 20, note="Yüzgeç tepe ışığı"); g.box("floor_light", 1008, 1026, -660, 600, 404, 428, True, "Taban ışık çizgisi"); g.box("splitter_light", -580, 580, -2256, -2232, 410, 436, note="Splitter ışığı"); ribbon(g, "nose_light_line", [(-1860,832),(-1170,980)], 356, 384, up=16, mir=True, note="Burun ışık çizgisi")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "7", 215, D+32, -230, 695); rear_no(n, "7", 160, 2150, 0, 793)
    for i, q in enumerate(digits("7", 330)): n.px("fin_number", ccw([(1960+u, 1480+z) for u, z in q]), 20, 44, note="Yüzgeç numarası" if i == 0 else ""); n.px("fin_number", ccw([(1960-u, 1480+z) for u, z in q]), -44, -20)
    radiator(c, 270, 690, 1000, 1760, 1062, 5)
    mirror(c, NAVY, 540, 660, 860, -800, -700, 1130, 1230); driver(c, 0, -170, 1190, WHITE, NAVY, ORANGE, 145)
    s = c.part("stops", "stoplar", STOP); Y(s, "tail_bar", [(380,860),(770,860),(790,900),(380,900)], 2092, 2140, True, "Yatay stop çizgisi"); Y(s, "tail_leg", [(700,640),(740,640),(790,900),(750,900)], 2092, 2140, True, "Eğik stop kolu")
    rain(c, -30, 30, 2196, 2222, 1200, 1420); shut(c, 400, 600, 690, 790, 2060, 2150); tow(c, -470, 2140, 640, (330, 390, -2240, -2080, 470, 570), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.box("light_bar", -560, 560, -2122, -2060, 632, 676, note="Boydan ince ışık çubuğu")
    wheels(c, R, 325, 285, 5, WHITE); return c

def radtruck():
    c = Car("radtruck", "V radyatörlü kamyonet"); p = c.part("paint", "boyalı gövde", TURQ); D = 850; R = 490
    c.body(p, [(-1760,520),(-2040,660),(-2080,900),(-1980,1010),(-1080,1210),(200,1230),(1960,1180),(2060,1110),(2050,760),(1930,540)],
        [(-640,-2110),(640,-2110),(820,-1900),(D,-1100),(D,1960),(800,2090),(-800,2090),(-D,1960),(-D,-1100),(-820,-1900)],
        [(-790,510),(790,510),(D+10,610),(D+10,1090),(740,1240),(-740,1240),(-D-10,1090),(-D-10,610)], "Yüksek kamalı kamyonet gövdesi")
    p.loft("bed_space", "xy(1020)", box2(-700, 700, 470, 1920), "xy(1300)", box2(-700, 700, 470, 1920), note="Açık kasa", cut=True)
    boxflare(c, p, R, 635, 750, 1052, (20, 25), 30, floor=590, gap=58)
    c.cabin(p, (750,-1120,300), 1190, (610,-600,210), 1840, "Kısa, dik arkalı kabin")
    hollow(p, (660,-930,220), 1120, (550,-540,150), 1785, [[(-830,1300),(120,1300),(90,1750),(-520,1750)]], [(-560,1320),(560,1320),(500,1740),(-500,1740)], 400, 0)
    windscreen(c, [(-670,1255),(670,1255),(580,1790),(-580,1790)], -450)
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2130, 470, 600); k.pz("splitter", [(-640,-2200),(640,-2200),(930,-1980),(930,-1860),(-930,-1860),(-930,-1980)], 520, 572, note="Kalkık ön splitter"); k.box("rock_slider", 790, 985, -720, 720, 470, 555, True, "Kaya kızağı")
    Y(k, "nose_mouth", [(-560,700),(560,700),(640,860),(-640,860)], -2110, -2030, note="Geniş burun girişi"); X(k, "hood_vent", [(-1700,1072),(-1300,1160),(-1300,1192),(-1700,1104)], -480, 480, note="Kaput hava çıkışı")
    Y(k, "rear_panel", [(-740,740),(-800,1090),(800,1090),(740,740)], 2045, 2112, note="Koyu arka panel"); diffuser(k, 560, 1760, 2180, 490, 650, (0, 300), "Arka kızak ve difüzör"); k.box("bed_floor", -700, 700, 470, 1920, 1010, 1040, note="Kasa tabanı")
    X(k, "roof_fairing", [(-520,1830),(-430,1960),(150,2010),(260,1990),(210,1830)], -430, 430, note="Tavan rüzgârlığı")
    # V radyatörler: kasadan dışa açılan iki panel
    V = lambda a, b, e0, e1: [(360+e*.52-d*.77, 1190+e*.62+d*.64) for e, d in ((e0, b), (e0, a), (e1, a), (e1, b))]
    rp = c.part("rad_panels", "V radyatör panelleri", WHITE); Y(rp, "rad_panel", V(56, 0, 0, 1060), 520, 1980, True, "Dışa açılan radyatör paneli")
    rf = c.part("rad_core", "radyatör petekleri", NAVY); [Y(rf, "rad_cell", V(80, 20, 110, 960), 590+i*340, 830+i*340, True, "Petek bölmesi" if i == 0 else "") for i in range(4)]
    g = c.part("glow", "ışık çizgileri", GLOW); Y(g, "panel_light", V(66, 0, 1060, 1100), 520, 1980, True, "Panel tepe ışığı"); g.box("splitter_light", -620, 620, -2216, -2192, 532, 560, note="Splitter ışığı"); g.box("slider_light", 983, 1001, -680, 680, 498, 526, True, "Kızak ışığı"); g.box("tail_light_line", -500, 500, 2106, 2124, 1064, 1088, note="Arka ışık çizgisi")
    m = c.part("metal", "çelik donanım", METAL); m.box("panel_post", 560, 610, 560, 610, 1030, 1450, True, "Panel ayağı"); m.box("panel_post", 560, 610, 1860, 1910, 1030, 1450, True); m.box("bed_beam", -640, 640, 1880, 1930, 1180, 1240, note="Kasa arka kirişi"); m.box("axle", -700, 700, 1235, 1365, 430, 550, note="Arka aks"); m.box("axle_case", -170, 170, 1160, 1470, 350, 630, note="Aks motoru")
    b = c.part("cells", "akü sandıkları", CARBON); b.box("cell_case", -300, 300, 1240, 1820, 1045, 1330, note="Akü sandığı"); b.box("cell_case", -250, 250, 1290, 1770, 1335, 1440, note="Akü kapağı")
    t = c.part("tank", "enine soğutucu tüpü", SILVER); t.px("coolant_tube", ngon(150, 8, 860, 1220), -290, 290, note="Enine soğutucu tüpü"); st = c.part("straps", "bağlama kayışları", YELLOW); st.box("strap", 120, 180, 1226, 1834, 1040, 1452, note="Akü kayışı"); st.box("strap", -180, -120, 1226, 1834, 1040, 1452)
    w = c.part("livery", "beyaz livre", WHITE)
    X(w, "door_wedge", [(-820,620),(200,620),(560,1080),(-300,1080)], D+4, D+27, True, "Kapıda beyaz kama"); ribbon(w, "hood_stripe", [(-1960,1014),(-1720,1068)], -560, 560, note="Burun beyaz bandı"); w.box("tail_plate", -330, 330, 2104, 2142, 790, 1036, note="Arka numara alanı"); w.box("roof_plate", -300, 300, -380, 160, 1960, 2030, note="Tavan numara alanı")
    v = c.part("navy", "lacivert bloklar", NAVY); slash(v, "door_slash", D+4, 330, 480, 620, 1080, .78, up=22, note="Lacivert çizgi"); X(v, "rear_quarter", [(620,1100),(1900,1100),(1960,1160),(640,1190)], D-60, D+4, True, "Arka omuz bandı"); X(v, "nose_side", [(-1960,700),(-1840,700),(-1900,960),(-1980,930)], 700, 830, True, "Burun yan bloğu")
    o = c.part("accent", "turuncu bloklar", AMBER); slash(o, "sponsor", D+27, -640, -480, 650, 720, .5, note="Sponsor bloğu"); o.box("fairing_edge", -430, 430, 244, 270, 1960, 2002, note="Rüzgârlık kenarı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "19", 230, D+30, -60, 850); rear_no(n, "19", 180, 2142, 0, 913); roof_no(n, "19", 330, 2030, -110)
    mirror(c, NAVY, 660, 830, 1050, -900, -770, 1330, 1540); cage(c, 660, 1160, 555, 1790, 60, None, color=AMBER); driver(c, 300, -230, 1330, "#2B3040", WHITE, TURQ, 155)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 560, 800, 2100, 2146, 1000, 1050, True, "Yatay stop"); s.box("tail_lamp", 740, 800, 2100, 2146, 800, 1000, True)
    rain(c, -200, 200, 1926, 1954, 1190, 1230); aerial(c, -520, 130, 1830, 620, 9, 1.5); shut(c, 470, 700, 640, 730, 1980, 2170); tow(c, -430, 2170, 660, (420, 480, -2230, -2060, 580, 700), YELLOW)
    springs(c, AMBER, (600, 1190, 560), (580, 960, 1000), 74, k=2)
    l = c.part("lamps", "farlar", LAMP); l.box("light_bar", -600, 600, -2114, -2040, 868, 908, note="Boydan ince ışık çubuğu"); k.box("light_case", -400, 400, -590, -500, 1840, 1950, note="Tavan far kasası"); lb = c.part("bar_light", "tavan farı", LAMP); lb.box("bar_light", -380, 380, -612, -580, 1862, 1930, note="Uzun tavan farı")
    wheels(c, R, 335, 280, 6, WHITE, 10); return c

def boxcoupe():
    c = Car("boxcoupe", "Kutu kanatlı kupa"); p = c.part("paint", "boyalı gövde", RUBY); D = 845; R = 460
    c.body(p, [(-1800,430),(-2020,520),(-2050,880),(-1980,930),(-900,1030),(1000,1080),(1960,1080),(2020,1020),(2020,640),(1880,450)],
        [(-700,-2070),(700,-2070),(D,-1850),(D,1900),(790,2040),(-790,2040),(-D,1900),(-D,-1850)],
        [(-780,420),(780,420),(D+8,510),(D+8,930),(760,1090),(-760,1090),(-D-8,930),(-D-8,510)], "Köşeli, kısa kupa gövdesi")
    boxflare(c, p, R, 610, 740, 1050, (30, 70), 12, floor=555, gap=50)
    c.cabin(p, (745,-820,1130), 1020, (580,-300,700), 1590, "Dik kabin, yatık arka cam")
    hollow(p, (650,-640,1000), 950, (520,-240,640), 1535, [[(-560,1120),(560,1120),(500,1500),(-250,1500)]], [(-600,1150),(600,1150),(480,1500),(-480,1500)], 1300, 500)
    windscreen(c, [(-670,1085),(670,1085),(550,1540),(-550,1540)], -150)
    k = c.part("carbon", "karbon parçalar", BLACK)
    k.pz("splitter", [(-740,-2170),(740,-2170),(960,-2000),(960,-1840),(-960,-1840),(-960,-2000)], 396, 442, note="Ön splitter"); skid(k, -2070, 380, 480); k.box("nose_band", -760, 760, -2070, -1980, 560, 690, note="Boydan alt giriş"); k.box("side_skirt", 780, 960, -740, 740, 388, 440, True, "Yan etek")
    X(k, "hood_scoop", [(-1560,960),(-1200,1110),(-1080,1110),(-1000,1010)], -300, 300, note="Kaput hava kutusu"); X(k, "arch_vent", [(-860,640),(-790,960),(-730,960),(-730,640)], 840, 1000, True, "Çamurluk arkası çıkış")
    for i in range(4): t = i/3; k.box("window_slat", -590+60*t, 590-60*t, 1000-250*t, 1090-250*t, 1190+110*i, 1216+110*i, note="Arka cam panjuru" if i == 0 else "")
    Y(k, "rear_panel", [(-740,650),(-760,1000),(760,1000),(740,650)], 1990, 2056, note="Koyu arka panel"); diffuser(k, 640, 1700, 2160, 390, 600, (0, 240, 480), "Difüzör"); lower(k, D, [(1880,440),(2040,600),(2040,660),(1990,660),(1860,510)], 700, z1=510, sill=400)
    # kutu kanat: iki düzlem, çamurluğa inen uç levhalar
    X(k, "wing_low", [(1560,1470),(1580,1508),(1800,1530),(2140,1600),(2150,1566),(1820,1482)], -930, 930, note="Alt kanat düzlemi"); X(k, "wing_top", [(1700,1790),(1720,1832),(1960,1868),(2260,1960),(2270,1926),(1980,1822)], -930, 930, note="Üst kanat düzlemi"); X(k, "wing_mid", [(1500,1060),(1600,1060),(1960,1840),(1860,1810)], -20, 20, note="Orta kanat dikmesi")
    w = c.part("livery", "beyaz livre", WHITE); endplates(w, [(1330,1040),(1480,1500),(1640,1900),(1720,1960),(2300,2010),(2300,1700),(2130,1420),(1960,1080)], 930, 28, "Çamurluktan yükselen kutu kanat levhası")
    X(w, "door_block", [(-700,530),(120,530),(470,1000),(-420,1000),(-700,760)], D+2, D+24, True, "Kapıda beyaz blok"); ribbon(w, "hood_stripe", [(-1970,930),(-1580,965)], -640, 640, note="Burunda enine beyaz bant"); w.box("roof_plate", -400, 400, -240, 640, 1580, 1612, note="Beyaz tavan"); w.box("tail_plate", -310, 310, 2048, 2088, 740, 970, note="Arka numara alanı"); w.box("nose_plate", -760, 760, -2066, -2000, 720, 760, note="Burun çizgisi")
    b = c.part("blocks", "siyah livre", BLACK); slash(b, "door_slash", D+2, 250, 400, 530, 1000, .75, up=20, note="Siyah çizgi"); slash(b, "door_slash", D+2, 460, 520, 530, 1000, .75, up=20); X(b, "plate_slash", [(1700,1560),(1830,1560),(2060,1960),(1930,1950)], 950, 972, True, "Levhada eğik çizgi")
    g = c.part("glow", "ışık çizgileri", GLOW); X(g, "plate_light", [(1720,1960),(1720,1990),(2300,2040),(2300,2010)], 932, 956, True, "Kanat levhası tepe ışığı"); g.box("skirt_light", 958, 976, -700, 700, 402, 428, True, "Etek ışığı"); g.box("splitter_light", -720, 720, -2186, -2162, 406, 432, note="Splitter ışığı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "5", 270, D+27, -180, 770); rear_no(n, "5", 170, 2088, 0, 855); roof_no(n, "5", 480, 1612, 200)
    radiator(c, 90, 700, 1240, 1560, 1100, 3)
    mirror(c, WHITE, 680, 800, 1010, -640, -530, 1130, 1250); cage(c, 650, 980, 525, 1535, 330, None, color=WHITE); driver(c, 300, 0, 1140, "#2B3040", WHITE, RUBY, 150)
    s = c.part("stops", "stoplar", STOP); [Y(s, "tail_slat", [(x,740),(x+46,740),(x+96,960),(x+50,960)], 2050, 2090, True, "Eğik stop çizgisi" if x < 400 else "") for x in (390, 490, 590)]
    rain(c, -220, 220, 2142, 2164, 1572, 1602); shut(c, 380, 640, 640, 716, 2000, 2110); tow(c, -470, 2100, 620, (500, 560, -2180, -2050, 470, 560), YELLOW)
    l = c.part("lamps", "farlar", LAMP); l.box("headlamp", 330, 740, -2074, -2030, 800, 862, True, "Uzun ince far")
    wheels(c, R, 325, 290, 5, WHITE); return c

def framebuggy():
    c = Car("framebuggy", "Kafesli ay buggysi"); p = c.part("paint", "boyalı gövde", WHITE); R = 480
    c.body(p, [(-1720,500),(-2080,640),(-2060,760),(-1200,1010),(-700,1040),(-640,900),(420,900),(520,1060),(760,1040),(800,500)],
        [(-230,-2120),(230,-2120),(430,-1300),(560,-640),(600,-300),(600,480),(520,800),(-520,800),(-600,480),(-600,-300),(-560,-640),(-430,-1300)],
        [(-500,490),(500,490),(610,600),(610,860),(480,1070),(-480,1070),(-610,860),(-610,600)], "İnce, sivri burunlu tek kişilik tekne")
    p.loft("cockpit_space", "xy(640)", box2(-430, 430, -560, 380), "xy(1250)", box2(-430, 430, -560, 380), note="Açık kabin boşluğu", cut=True)
    X(p, "front_fender", [(-1850,850),(-1690,1020),(-1400,1085),(-1120,1070),(-900,960),(-925,915),(-1140,1022),(-1400,1035),(-1660,972),(-1800,825)], 660, 1040, True, "Teker üstü ön çamurluk")
    X(p, "rear_fender", [(860,1010),(1140,1120),(1480,1120),(1760,1010),(1900,850),(1860,815),(1720,960),(1450,1066),(1160,1066),(880,962)], 660, 1050, True, "Teker üstü arka çamurluk")
    c.cab = ((540,-800,460), 900, (470,-300,360), 1640); k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2140, 430, 260); k.box("skid_floor", -520, 520, -1500, 1560, 410, 480, note="Boydan kızak taban"); k.box("rock_slider", 600, 860, -660, 660, 430, 500, True, "Kaya kızağı"); k.pz("front_wing", [(-300,-2200),(300,-2200),(960,-1980),(960,-1860),(-960,-1860),(-960,-1980)], 560, 598, note="Ön kanat")
    k.box("cockpit_floor", -420, 420, -550, 370, 600, 660, note="Kabin tabanı")
    # eğik güneş paneli tavan
    X(k, "roof_tray", [(-380,1640),(-400,1690),(640,1810),(650,1760)], -640, 640, note="Eğik tavan tablası"); cells = c.part("solar", "güneş hücreleri", "#22318F"); z = lambda y: 1692+(y+390)*.1165
    for i in range(3): y = -350+i*330; X(cells, "solar_cell", [(y,z(y)-10),(y,z(y)+16),(y+290,z(y+290)+16),(y+290,z(y+290)-10)], 25, 600, True, "Güneş hücresi" if i == 0 else "")
    g = c.part("cage", "uzay kafes şasi", COBALT)
    X(g, "a_post", [(-740,1010),(-670,1010),(-300,1650),(-370,1650)], 440, 500, True, "Ön kafes direği"); X(g, "roof_rail", [(-370,1590),(-370,1648),(560,1756),(560,1698)], 440, 500, True, "Tavan borusu"); X(g, "b_post", [(440,900),(500,900),(500,1740),(440,1740)], 440, 500, True, "Ana takla direği")
    X(g, "rear_stay", [(480,1740),(480,1668),(1760,960),(1850,960)], 440, 500, True, "Arkaya inen boru"); X(g, "low_rail", [(700,520),(700,580),(1880,680),(1880,620)], 440, 500, True, "Alt arka boru"); X(g, "end_post", [(1830,620),(1890,620),(1850,1010),(1790,1010)], 440, 500, True, "Arka dikme")
    [g.box("cross_tube", -442, 442, y, y+56, z, z+56, note="Enine boru" if i == 0 else "") for i, (y, z) in enumerate(((-370,1592),(440,1684),(440,1100),(1800,950),(1830,624)))]
    Y(g, "tail_x", [(-466,660),(-406,660),(466,964),(406,964)], 1808, 1846, note="Kuyruk çaprazı")
    m = c.part("metal", "çelik donanım", METAL); m.box("drive_case", -300, 300, 1050, 1560, 500, 800, note="Elektrik motoru kutusu"); m.box("half_shaft", 280, 720, 1266, 1334, 500, 566, True, "Aks mili"); X(m, "trailing_arm", [(660,470),(660,560),(1240,540),(1360,540),(1360,450),(1240,450)], 540, 640, True, "Uzun arka salıncak")
    [m.box("front_arm", 300, 740, y-32, y+32, 460, 520, True, "Ön salıncak" if y < -1300 else "") for y in (-1410, -1190)]; m.box("fender_strut", 480, 700, 1560, 1610, 930, 1010, True, "Çamurluk askısı"); m.box("fender_strut", 380, 700, -1340, -1290, 985, 1040, True); m.box("fender_strut", 480, 700, 900, 950, 900, 990, True)
    springs(c, AMBER, (640, 1330, 530), (490, 1010, 1220), 84); springs(c, AMBER, (640, -1300, 510), (400, -1230, 960), 70, "Ön amortisör", 2)
    b = c.part("cells", "akü sandığı", CARBON); b.box("cell_case", -380, 380, 760, 1500, 805, 1010, note="Akü sandığı")
    q = c.part("radiators", "ısı radyatörleri", SILVER); r_ = c.part("cores", "radyatör peteği", BLACK); r_.box("core", -390, 390, 640, 720, 1070, 1560, note="Sırtta dik radyatör")
    for i in range(6): q.box("radiator_fin", -370, 370, 700, 752, 1096+i*76, 1124+i*76, note="Radyatör kanatçığı" if i == 0 else "")
    # tek düzlem arka kanat
    X(k, "wing_main", [(1700,1500),(1720,1542),(1900,1572),(2160,1660),(2170,1624),(1920,1522)], -880, 880, note="Arka kanat"); X(k, "wing_stay", [(1770,1000),(1840,1000),(1910,1540),(1840,1540)], 446, 492, True, "Kanat ayağı")
    w = c.part("cobalt", "kobalt livre", COBALT); ribbon(w, "nose_block", [(-2020,770),(-1210,1006)], -140, 140, note="Burun şeridi"); endplates(w, [(1640,1440),(1660,1640),(1980,1760),(2240,1760),(2240,1520),(1960,1420)], 880); X(w, "side_wedge", [(-600,610),(-330,610),(-90,850),(-360,850)], 586, 618, True, "Yan kama"); w.box("fender_block", 660, 1054, 1200, 1420, 1112, 1138, True, "Çamurluk bandı"); w.box("tail_plate_edge", -330, 330, 1880, 1912, 690, 940, note="Numara alanı çerçevesi")
    wh = c.part("plates", "numara levhaları", WHITE); wh.box("tail_plate", -300, 300, 1906, 1936, 712, 918, note="Arka numara alanı"); wh.box("wing_block", -260, 260, 1960, 2140, 1610, 1672, note="Kanat ortası beyaz blok")
    o = c.part("accent", "turuncu bloklar", ORANGE); X(o, "side_slash", [(-280,610),(-220,610),(20,850),(-40,850)], 596, 624, True, "Turuncu çizgi"); o.box("wing_edge", -880, 880, 2160, 2184, 1622, 1662, note="Kanat kenarı"); X(o, "nose_line", [(-2020,770),(-2020,790),(-1210,1026),(-1210,1006)], 170, 220, True, "Burun çizgisi")
    e = c.part("glow", "ışık çizgileri", GLOW); e.box("slider_light", 858, 876, -620, 620, 446, 474, True, "Kızak ışığı"); X(e, "roof_light", [(-400,1690),(-400,1716),(640,1838),(640,1810)], 624, 646, True, "Tavan kenar ışığı"); e.box("wing_light", -300, 300, -2216, -2192, 566, 592, note="Ön kanat ışığı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "64", 190, 610, 200, 735); rear_no(n, "64", 150, 1936, 0, 815)
    mirror(c, COBALT, 470, 560, 740, -520, -430, 1290, 1390); driver(c, 0, -20, 1130, COBALT, WHITE, ORANGE, 150)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 440, 500, 1888, 1926, 640, 940, True, "Kafes dikmesinde dik stop"); rain(c, -200, 200, 748, 776, 1572, 1612)
    aerial(c, -470, 470, 1750, 520, 12, 2.2); tow(c, -160, 1880, 560, (-40, 40, -2200, -2040, 610, 690), YELLOW);
    k.box("light_case", -420, 420, -440, -360, 1600, 1694, note="Tavan far kasası"); lb = c.part("bar_light", "tavan farı", LAMP); lb.box("bar_light", -400, 400, -462, -432, 1616, 1680, note="Uzun tavan farı")
    l = c.part("lamps", "farlar", LAMP); l.box("nose_light", -190, 190, -2096, -2030, 668, 716, note="Burunda tek parça far çubuğu")
    wheels(c, R, 335, 290, 5, WHITE, 10); return c

def longroof():
    c = Car("longroof", "Uzun tavanlı raid arabası"); p = c.part("paint", "boyalı gövde", YELLOW); D = 850; R = 475
    c.body(p, [(-1800,470),(-2060,590),(-2080,860),(-1960,960),(-900,1090),(1900,1130),(2050,1080),(2070,700),(1930,480)],
        [(-620,-2100),(620,-2100),(830,-1880),(D,-1100),(D,1960),(800,2090),(-800,2090),(-D,1960),(-D,-1100),(-830,-1880)],
        [(-790,460),(790,460),(D+10,560),(D+10,1010),(770,1150),(-770,1150),(-D-10,1010),(-D-10,560)], "Uzun, sağlam omuzlu gövde")
    boxflare(c, p, R, 620, 745, 1050, (20, 40), 30, floor=575, gap=54)
    c.cabin(p, (755,-1000,2020), 1080, (600,-480,1820), 1700, "Kuyruğa kadar uzanan tavan")
    hollow(p, (660,-810,1900), 1010, (540,-420,1740), 1645, [[(-720,1190),(420,1190),(420,1610),(-420,1610)], [(560,1190),(1600,1190),(1500,1610),(560,1610)]], None, 0, 0)
    windscreen(c, [(-680,1150),(680,1150),(570,1650),(-570,1650)], -320); sg = c.part("rear_glass", "arka yan camlar", GLASS)
    sg.loft("rear_glass", "xy(1190)", box2(660, 722, 565, 1580), "xy(1610)", box2(556, 618, 565, 1500), True, "Koyu arka yan cam")
    k = c.part("carbon", "karbon parçalar", BLACK)
    skid(k, -2130, 420, 560); k.pz("splitter", [(-660,-2200),(660,-2200),(940,-1990),(940,-1860),(-940,-1860),(-940,-1990)], 460, 508, note="Ön splitter"); k.box("nose_band", -700, 700, -2106, -2040, 640, 750, note="Koyu burun bandı"); k.box("rock_slider", 790, 980, -720, 720, 430, 510, True, "Kaya kızağı")
    X(k, "hood_vent", [(-1700,994),(-1250,1050),(-1250,1084),(-1700,1028)], -520, -60, note="Yana kaymış kaput çıkışı"); lower(k, D, [(1930,470),(2095,640),(2095,700),(2040,700),(1910,540)], 700, z1=560, sill=450)
    k.loft("tail_window", "xy(1200)", box2(-560, 560, 1900, 1998), "xy(1600)", box2(-470, 470, 1800, 1872), note="Koyu arka cam"); Y(k, "rear_panel", [(-760,700),(-780,1040),(780,1040),(760,700)], 2050, 2116, note="Koyu arka panel"); diffuser(k, 600, 1760, 2190, 430, 600, (0, 260, 500), "Difüzör")
    X(k, "roof_wing", [(1700,1690),(1720,1760),(1980,1790),(2240,1870),(2250,1830),(1990,1730)], -700, 700, note="Tavan ucu kanadı"); [k.box("rack_rail", x-24, x+24, -300, 1500, 1690, 1770, note="Tavan rayı" if x < 0 else "") for x in (-520, 520)]; [k.box("rack_bar", -496, 496, y, y+50, 1722, 1770, note="Tavan ızgarası" if y < 0 else "") for y in (-280, 1440)]
    X(k, "snorkel", [(-900,1090),(-560,1660),(-500,1800),(-430,1800),(-470,1640),(-800,1090)], 640, 740, note="Tek yanda filtre borusu")
    radiator(c, -480, 20, -200, 1380, 1800, 6, mir=False, tilt=40, note="Tavanda ısı radyatörü")
    q = c.part("roof_case", "tavan sandığı", NAVY); q.box("roof_case", 80, 480, 560, 1380, 1775, 1960, note="Tavan donanım sandığı"); st = c.part("straps", "kayışlar", ORANGE); [st.box("strap", 70, 490, y, y+50, 1760, 1974, note="Sandık kayışı" if y < 800 else "") for y in (720, 1160)]
    # yan basınç tüpleri: iki tekerin arasında, eşiğin üstünde
    tt = c.part("tubes", "yan basınç tüpleri", SILVER);
    coney(tt, "tube_nose", 40, -620, 92, -540, 930, 620, 8, "Yan basınç tüpü", True); tt.py("side_tube", ngon(92, 8, 930, 620), -540, 420, True); coney(tt, "tube_tail", 92, 420, 40, 500, 930, 620, 8, "", True)
    v = c.part("navy", "lacivert livre", NAVY)
    X(v, "side_wedge", [(-760,770),(-760,900),(-420,1050),(700,1050),(420,770)], D-4, D+20, True, "Kapıda lacivert kama"); Y(v, "tail_plate_edge", [(-360,760),(-360,1052),(360,1052),(360,760)], 2100, 2134, note="Numara çerçevesi"); ribbon(v, "hood_block", [(-1950,961),(-1720,988)], -600, 600, note="Burun lacivert bandı"); ribbon(v, "hood_stripe", [(-1700,990),(-910,1089)], 120, 420, note="Yana kaymış kaput şeridi"); v.box("roof_front", -590, 590, -470, -320, 1690, 1722, note="Tavan ön bandı")
    w = c.part("livery", "beyaz bloklar", WHITE); Y(w, "tail_plate", [(-320,790),(-320,1024),(320,1024),(320,790)], 2128, 2156, note="Arka numara alanı"); X(w, "side_plate", [(-330,775),(-330,1045),(130,1045),(130,775)], D+16, D+34, True, "Kapı numara alanı"); slash(w, "side_slash", D+2, 520, 600, 770, 1050, .9, up=20, note="Beyaz çizgi"); w.box("flare_mark", 1040, 1062, 1080, 1520, 1050, 1096, True, "Çamurluk bloğu")
    o = c.part("accent", "turuncu bloklar", ORANGE); X(o, "wing_edge", [(2226,1866),(2226,1896),(2262,1900),(2262,1826)], -704, 704, note="Kanat kenarı"); slash(o, "sponsor", D+20, -640, -470, 800, 860, .4, note="Sponsor bloğu")
    g = c.part("glow", "ışık çizgileri", GLOW); g.box("slider_light", 978, 996, -680, 680, 454, 482, True, "Kızak ışığı"); g.box("splitter_light", -640, 640, -2216, -2192, 470, 498, note="Splitter ışığı"); g.box("rail_light", 542, 562, -290, 1490, 1716, 1744, True, "Tavan rayı ışığı")
    n = c.part("number", "yarış numarası", BLACK); side_no(n, "12", 200, D+36, -100, 910); rear_no(n, "12", 180, 2156, 0, 907)
    # kuyrukta tek yanda servis merdiveni
    m = c.part("metal", "çelik donanım", METAL); [X(m, "ladder_rail", [(2040,1100),(2100,1100),(1960,1730),(1900,1730)], x, x+32, note="Servis merdiveni" if x < 400 else "") for x in (300, 520)]; [m.box("ladder_rung", 320, 535, 2058-i*37, 2090-i*37, 1230+i*165, 1262+i*165, note="Basamak" if i == 0 else "") for i in range(3)]
    mirror(c, NAVY, 670, 820, 1040, -780, -660, 1210, 1390); cage(c, 660, 1040, 545, 1650, 440, None, False, WHITE); driver(c, 300, -20, 1220, "#2B3040", WHITE, YELLOW, 152)
    s = c.part("stops", "stoplar", STOP); s.box("tail_lamp", 700, 770, 2094, 2140, 740, 1040, True, "Köşede dik stop"); s.loft("tail_strip", "xy(1090)", box2(690, 740, 1960, 2060), "xy(1560)", box2(590, 640, 1830, 1920), True, "Direkte ince stop")
    rain(c, -200, 200, 2246, 2270, 1836, 1866); aerial(c, -560, -380, 1690, 560, 9, 1.6); shut(c, 440, 670, 610, 700, 2060, 2180); tow(c, -430, 2180, 600, (400, 460, -2230, -2060, 520, 640), YELLOW)
    l = c.part("lamps", "farlar", LAMP); [l.box("light_segment", x, x+350, -2114, -2040, 800, 838, note="Üç parçalı ince far" if x < -500 else "") for x in (-575, -175, 225)]; k.box("light_case", -480, 480, -430, -340, 1722, 1830, note="Tavan far kasası"); lb = c.part("bar_light", "tavan farı", LAMP); lb.box("bar_light", -460, 460, -452, -420, 1744, 1810, note="Uzun tavan farı")
    wheels(c, R, 330, 285, 6, WHITE, 10); return c

ALL = [finproto, radtruck, boxcoupe, framebuggy, longroof]
