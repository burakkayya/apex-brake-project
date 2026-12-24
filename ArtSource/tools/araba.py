"""Gerçek oranlı yarış arabası üreteci (yeni tarz). Gövde boyuna istasyonlardan geçen tek kapalı yüzeydir; teker kemerleri yüzeyin parçasıdır.
Bir araç = car(key, başlık, S) ; S sözlüğü eğrileri [(z, değer), …] olarak verir. Metre, ön +Z, sol +X. Dingil z = ±1.3."""
import math
import numpy as np
from poly import M, ngon, shade, mix, inset, rrect

def curve(P):
    P = sorted(P); X = [p[0] for p in P]
    if isinstance(P[0][1], tuple): return lambda z: tuple(float(np.interp(z, X, [p[1][k] for p in P])) for k in range(len(P[0][1])))
    return lambda z: float(np.interp(z, X, [p[1] for p in P]))
def smooth(P, n=40):
    """Kırık çizgiyi yumuşatır (Catmull-Rom), uçlar korunur."""
    P = sorted(P); X = np.array([p[0] for p in P], float); Y = np.array([p[1] for p in P], float); m = np.zeros(len(P)); d = np.diff(Y)/np.diff(X)
    for i in range(1, len(P)-1): m[i] = 0 if d[i-1]*d[i] <= 0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    m[0], m[-1] = d[0], d[-1]
    def f(z):
        z = min(max(z, X[0]), X[-1]); i = min(len(X)-2, max(0, int(np.searchsorted(X, z))-1)); h = X[i+1]-X[i]; t = (z-X[i])/h
        return float((2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*h*m[i+1])
    return f

ZF, ZR, RW = 1.3, -1.3, .345
TIRE, RIM, DARK, TRIM, GLASS, CHROME = "#24262B", "#C9CED6", "#17191D", "#2A2D33", "#1B2530", "#D9DEE5"
HEAD, TAIL, AMBER = "#FFF6DA", "#D81E1E", "#FF9A1F"      # HEAD ve TAIL yüzeyleri paketlerken lamp_head / lamp_tail parçası olur; S["far"] = "sari" ise ön far sarı

def wheel(m, sx, z, r=RW, w=.25, x=.80, rim=RIM, spokes=5, style="twin", lip=None, caliper="#D8322A"):
    n = 20; o = x+w/2; name = "wheel_"+("F" if z > 0 else "R")+("L" if sx > 0 else "R")
    with m.part(name), m.at(0, r, z, k=(sx, 1, 1)):
        rr = r*.70
        m.lathe([(x-w/2, rr), (x-w/2, r-.035), (x-w/2+.03, r), (o-.03, r), (o, r-.035), (o, rr), (o-.03, rr-.012)], [TIRE, TIRE, "#2E3137", TIRE, "#2B2D33", lip or rim], 0, 0, 0, n, "x", capcol=DARK)
        m.lathe([(o-.075, rr-.02), (o-.07, rr-.03)], "#33363C", 0, 0, 0, n, "x")                       # jant içi
        m.lathe([(o-.074, rr*.74), (o-.060, rr*.74)], "#8E949C", 0, 0, 0, 16, "x")                      # fren diski
        for i in range(spokes):
            a = 2*math.pi*i/spokes+.3
            for da in ((-.13, .13) if style == "twin" else (0,)):
                wd = .030 if style == "twin" else .052
                d, t = np.array([math.sin(a+da), math.cos(a+da)]), np.array([math.cos(a+da), -math.sin(a+da)])
                P = [d*.035+t*wd*.9, d*.035-t*wd*.9, d*(rr-.005)-t*wd*.62, d*(rr-.005)+t*wd*.62]
                f = lambda k: [(o-k-(.030 if j < 2 else 0)*0, float(p[1]), float(p[0])) for j, p in enumerate(P)]
                q0 = [(o-.055, y, zz) for _, y, zz in f(0)]; q1 = [(o-.012 if j > 1 else o-.022, y, zz) for j, (_, y, zz) in enumerate(f(0))]
                ar = sum(q0[k-1][1]*q0[k][2]-q0[k][1]*q0[k-1][2] for k in range(4)); q0, q1 = (q0, q1) if ar > 0 else (q0[::-1], q1[::-1])
                m.rings([q0, q1], [shade(rim, .72)], capcol=rim)
        m.lathe([(o-.05, .062), (o-.008, .055), (o+.002, .034)], [rim, shade(rim, .8)], 0, 0, 0, 10, "x", capcol=DARK)
    return name

def plate(m, Q, col, t=.012, mar=(0, 0, 0, 0), up=0, nrm=None):
    """Dört köşeli yüzeyin içine kaçık, ince kapalı plaka (cam, far). Q = [alt sol, alt sağ, üst sağ, üst sol] dışarıdan; mar = alt, sağ, üst, sol pay (oran)."""
    a, b, c, d = (np.array(q, float) for q in Q); B = lambda u, v: (a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v
    lo, ri, to, le = mar; P = [B(le, lo), B(1-ri, lo), B(1-ri, 1-to), B(le, 1-to)]
    n = np.cross(P[2]-P[0], P[3]-P[1]); n /= np.linalg.norm(n)
    m.rings([[p-n*.03 for p in P], [p+n*(t+up) for p in P]], [col], nrm=n if nrm is None else nrm)

def car(key, title, S):
    m = M(key, title, "araç", limit=S.get("limit", 9000)); g = S.get
    paint, sec, trim = "paint", g("sec", "#F2F4F7"), g("trim", TRIM); m.paint = S["paint"]
    L0, L1 = S["rear"], S["front"]; hood, deck = smooth(S["top"]), smooth(S["crown"]); W = smooth(S["width"]); sh = smooth(S["shoulder"]); yb = smooth(S["sill"])
    Ra, yw = g("arch", .405), RW
    Z = {L0, L1}
    for zc in (ZF, ZR):
        for t in (-1, -.93, -.72, -.38, 0, .38, .72, .93, 1): Z.add(round(zc+Ra*t, 4))
        Z |= {round(zc-Ra-1e-3, 4), round(zc+Ra+1e-3, 4)}
    Z |= {round(z, 4) for z in S["stations"]}; Z = sorted(z for z in Z if L0 <= z <= L1)
    fl = lambda z: g("flare", .05)*max(math.exp(-((z-ZF)/.42)**2), g("rflare", 1.0)*math.exp(-((z-ZR)/.46)**2))
    def half(z):
        w, s, h, c, b = W(z), sh(z), hood(z), deck(z), yb(z); f = fl(z); lo = b+g("skirt", .15); y2 = b+(s-b)*.62
        for zc in (ZF, ZR):
            if abs(z-zc) <= Ra+1e-6: a = yw+math.sqrt(max(0, Ra*Ra-(z-zc)**2)); b = max(b, a); lo = max(lo, a+.028); y2 = max(y2, a+.075)
        y2 = min(y2, s-.03); lo = min(lo, y2-.02)
        P = [(w-.035+f*.8, b), (w-.008+f, lo), (w+f*.9, y2), (w-.045+f*.55, s), (w*g("hw", .74), h), (w*.40, h+(c-h)*.62), (w*g("stripe", .14), c)]
        return P
    H = [half(z) for z in Z]; n = len(H[0]); R = [[(x, y, z) for x, y in h]+[(-x, y, z) for x, y in h[::-1]] for h, z in zip(H, Z)]
    cols = []
    for j in range(len(Z)-1):
        zm = (Z[j]+Z[j+1])/2; c = [trim, paint, paint, paint, paint, paint]
        for rule in g("colors", ()):          # (satır, z0, z1, renk)
            for r in (rule[0] if isinstance(rule[0], tuple) else (rule[0],)):
                if rule[1] <= zm <= rule[2]: c[r] = rule[3]
        mid = g("stripecol", paint) if g("stripez", (-9, 9))[0] <= zm <= g("stripez", (-9, 9))[1] else paint
        cols.append(c+[mid]+c[::-1]+[DARK])
    m.rings(R, cols, cap=(True, True), capcol=paint)
    # alt şasi, kemer içleri, kemer dudağı
    m.box(1.16, .16, L1-L0-.5, DARK, 0, .13, (L0+L1)/2)
    for zc in (ZF, ZR):
        m.box(1.24, min(.60, sh(zc)-.33, hood(zc+.38)-.30, hood(zc-.38)-.30), .80, DARK, 0, .20, zc)
        for sx in (1, -1):
            with m.at(k=(sx, 1, 1)):
                P = []
                for i in range(11):
                    a = math.radians(-6+192*i/10); z = zc+Ra*math.cos(a); P.append((W(min(max(z, L0), L1))-.012+fl(z), yw+Ra*math.sin(a), z))
                if g("lipcol", trim): m.tube(P, .017, g("lipcol", trim), 5)
    # kabin
    C = S["cabin"]; yR = C["roof"]; base = lambda z: sh(z)-.05
    zb = C["z"]; zt = C["zt"]; xb, xt = C["xb"], C["xt"]      # z: ön cam dibi, A direği, B, C, arka cam dibi
    def ring(y, zs, xs, bow=.0): return [(xs[0]*.55, y, zs[0]+bow), (xs[1], y, zs[1]), (xs[2], y, zs[2]), (xs[3], y, zs[3]), (xs[4]*.60, y, zs[4]-bow)]
    lo, hi = ring(0, zb, xb, .05), ring(yR, zt, xt, .03)
    lo = [(x, (sh(z) if 0 < i < 4 else deck(z))-.045, z) for i, (x, y, z) in enumerate(lo)]; hi = [(x, yR-(.012 if 0 < i < 4 else 0)-C.get("drop", (0, 0, 0, .02, .05))[i], z) for i, (x, y, z) in enumerate(hi)]
    md = [tuple(np.array(a)*.5+np.array(b)*.5+np.array((.018 if 0 < i < 4 else 0, 0, 0))) for i, (a, b) in enumerate(zip(lo, hi))]
    top = [(x*.84, y+.035, z*.93+.07*(zt[1]+zt[3])/2) for x, y, z in hi]
    full = lambda q: [(x, y, z) for x, y, z in q]+[(-x, y, z) for x, y, z in q[::-1]]
    rf = g("roofcol", paint); rg = [full(q) for q in (lo, md, hi, top)]
    # saat yönü: +Y'den bakınca tersine
    m.rings(rg, [paint, paint, rf], capcol=rf)
    def two(a0, b0, mar, col=GLASS):
        """alt-orta-üst iki dörtgen; tek cam gibi görünür"""
        i, j = a0, b0; f = lambda q, k: np.array(q[abs(k)-1])*np.array((1 if k > 0 else -1, 1, 1)); nn = np.cross(f(hi, j)-f(lo, i), f(hi, i)-f(lo, j)); nn = nn/np.linalg.norm(nn)
        plate(m, [f(lo, i), f(lo, j), f(md, j), f(md, i)], col, .010, (mar[0], mar[1], -.01, mar[3]), 0, nn); plate(m, [f(md, i), f(md, j), f(hi, j), f(hi, i)], col, .010, (-.01, mar[1], mar[2], mar[3]), 0, nn)
    k = .10
    two(-1, 1, (k, 0, k, 0)); two(1, 2, (k, .16, k, 0)); two(-2, -1, (k, 0, k, .16))            # ön cam
    two(5, -5, (k, 0, k*1.3, 0)); two(4, 5, (k, 0, k*1.3, .22)); two(-5, -4, (k, .22, k*1.3, 0))  # arka cam
    sg = C.get("side", (.10, .06));
    two(2, 3, (sg[0], .05, sg[0]*1.1, .07)); two(-3, -2, (sg[0], .07, sg[0]*1.1, .05))
    if C.get("quarter", True): two(3, 4, (sg[0], .20, sg[0]*1.2, .05)); two(-4, -3, (sg[0], .05, sg[0]*1.2, .20))
    m.S, m.f = S, {"W": W, "sh": sh, "hood": hood, "deck": deck, "fl": fl, "sill": yb, "half": half, "L0": L0, "L1": L1, "roof": yR, "lo": lo, "hi": hi}
    for sx in (1, -1):
        for zc in (ZF, ZR): wheel(m, sx, zc, **g("wheel", {}))
    return m

def both(m, f):
    for sx in (1, -1):
        with m.at(k=(sx, 1, 1)): f(m)
def mirror_(m, z=.62, col="paint", y=None, x=None):
    f = m.f; y = y or f["sh"](z)+.10; x = x or f["W"](z)-.02
    def one(m):
        m.tube([(x-.10, y-.05, z), (x+.05, y+.0, z-.01)], .016, DARK, 5)
        with m.at(x+.13, y-.04, z, ry=-8): m.box(.19, .125, .10, col, 0, 0, 0, .03); m.box(.15, .085, .01, "#8FA3B5", 0, .02, -.052)
    both(m, one)
def splitter(m, z, w, d=.16, y=.115, col=TRIM, fins=True):
    m.prism([(-w, z-.55), (w, z-.55), (w, z-.10), (w*.80, z+d*.55), (w*.42, z+d), (-w*.42, z+d), (-w*.80, z+d*.55), (-w, z-.10)], .028, col, "y", y, .008)
    if fins: both(m, lambda m: m.prism([(z-.42, y), (z-.02, y), (z-.10, y+.10), (z-.36, y+.13)], .016, col, "x", w-.02))
def wing(m, z, y, w, chord=.30, col=TRIM, end=None, stand=.55, foot=None, tilt=8, twin=False):
    """Direkli arka kanat; end uç plaka rengi, foot direklerin gövdeye bastığı y."""
    P = [(-.5, 0), (-.30, -.045), (.10, -.035), (.5, .02), (.5, .045), (.10, .035), (-.30, .045), (-.5, .03)]
    for i in range(2 if twin else 1):
        with m.at(0, y+i*.10, z-i*.17, rx=tilt+i*14): m.prism([(-a*(chord*(.5 if i else 1)), b*.8) for a, b in P], 2*w, col, "x", -w, 0)
    def one(m):
        e = end or col; m.prism([(z+chord*.62, y-.10), (z-chord*.78, y-.06), (z-chord*.85, y+.13), (z+chord*.40, y+.10)], .018, e, "x", w-.005)
        a = foot if foot is not None else m.f["deck"](z)-.02
        m.prism([(z+.12, a), (z-.10, a), (z-.03, y+.005), (z+.05, y+.005)], .022, DARK, "x", w*stand)
    both(m, one)
def ducktail(m, z, w, h=.09, col="paint", y=None):
    y = y if y is not None else m.f["deck"](z)-.03; m.prism([(z+.26, y), (z-.06, y-.02), (z-.12, y+h), (z-.09, y+h+.02), (z+.02, y+h*.55)], 2*w, col, "x", -w, .0)
def number(m, txt, x, y, z, h, col, face="side", t=.006, bg=None):
    """Yedi parçalı köşeli yarış numarası."""
    SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
    w = h*.56; s = h*.17; adv = w+h*.18; X0 = -(len(txt)*adv-h*.18)/2
    if bg: m.box(len(txt)*adv+h*.45, h*1.45, t, bg, x, y-h*.72, z)
    for i, c in enumerate(txt):
        a = X0+i*adv; B = {"a": (a, h/2-s, w, s), "d": (a, -h/2, w, s), "g": (a, -s/2, w, s), "f": (a, 0, s, h/2), "b": (a+w-s, 0, s, h/2), "e": (a, -h/2, s, h/2), "c": (a+w-s, -h/2, s, h/2)}
        for q in SEG[c]: u, v, ww, hh = B[q]; m.box(ww, hh, t, col, x+u+ww/2, y+v, z+(t*.6 if bg else 0))
def side(m, fn, z, y, lean=0):
    """fn(m) çizimini iki yan yüze, okunur yönde yerleştirir. (z, y) merkez."""
    x = m.f["W"](z)+m.f["fl"](z)*.9
    with m.at(x+.003, y, z, ry=90, rx=0, rz=0):
        with m.at(rx=-lean): fn(m)
    with m.at(-x-.003, y, z, ry=-90):
        with m.at(rx=-lean): fn(m)
def exhaust(m, z, x, y=.24, r=.042, n=2, gap=.10):
    both(m, lambda m: [m.lathe([(0, r), (.12, r), (.12, r*.72), (.03, r*.7)], [CHROME, CHROME, DARK], x+i*gap, y, z-.12, 10, "z", capcol=DARK) for i in range(n)])

# --- gövde yüzeyi üstünde çizim: (z, v); v = kesit boyunca 0 eşik … 3 omuz, 4 kaput kenarı, 6 orta
def surf(m, z, v):
    h = m.f["half"](min(max(z, m.f["L0"]), m.f["L1"])); i = min(len(h)-2, int(v)); t = v-i
    return np.array([h[i][0]*(1-t)+h[i+1][0]*t, h[i][1]*(1-t)+h[i+1][1]*t, z])
def patch(m, Q, col, t=.007, nz=2, nv=1, one=False):
    """Yüzeye yapışan ince panel. Q = [(z, v)] dört köşe: ön alt, arka alt, arka üst, ön üst. one=True yalnız sol yan değil, tam ortadan geçmeyen tek yan."""
    B = lambda a, b: tuple((Q[0][k]*(1-a)+Q[1][k]*a)*(1-b)+(Q[3][k]*(1-a)+Q[2][k]*a)*b for k in (0, 1))
    G = [[surf(m, *B(i/nz, j/nv)) for j in range(nv+1)] for i in range(nz+1)]
    def nrm(i, j):
        a = G[min(i+1, nz)][j]-G[max(i-1, 0)][j]; b = G[i][min(j+1, nv)]-G[i][max(j-1, 0)]; n = np.cross(b, a); n = n/(np.linalg.norm(n)+1e-9); return n if n[0]*.6+n[1]*.8 > 0 or n[0] > .2 else -n
    N = [[nrm(i, j) for j in range(nv+1)] for i in range(nz+1)]; id_ = lambda i, j, k: (i*(nv+1)+j)*2+k
    V = [p for i in range(nz+1) for j in range(nv+1) for p in (G[i][j]-N[i][j]*.02, G[i][j]+N[i][j]*t)]; F = []
    for i in range(nz):
        for j in range(nv): a, b, c, d = (i, j), (i+1, j), (i+1, j+1), (i, j+1); F += [tuple(id_(*q, 1) for q in (a, b, c, d)), tuple(id_(*q, 0) for q in (d, c, b, a))]
    E = [(i, 0) for i in range(nz)]+[(nz, j) for j in range(nv)]+[(i, nv) for i in range(nz, 0, -1)]+[(0, j) for j in range(nv, 0, -1)]
    for a, b in zip(E, E[1:]+E[:1]): F.append((id_(*b, 1), id_(*a, 1), id_(*a, 0), id_(*b, 0)))
    q = [np.array(V)[list(F[0])][k] for k in range(3)]
    if np.dot(np.cross(q[1]-q[0], q[2]-q[0]), N[0][0]) < 0: F = [f[::-1] for f in F]
    both(m, lambda m: m.add(V, F, col))
def seam(m, P, col="#0E0F12", r=.0065):
    """Yüzey üstünde ince çizgi (kapı, kaput aralığı)."""
    both(m, lambda m: m.tube([surf(m, z, v) for z, v in P], r, col, 4))
def vline(z, v0, v1, dz=0, k=5): return [(z+dz*i/k, v0+(v1-v0)*i/k) for i in range(k+1)]
def doors(m, z0, z1, split=None, dz=0, v0=1.15, v1=3.0):
    """Kapı aralıkları: ön, arka, varsa orta; alt çizgi ve kol."""
    for z in [z0, z1]+([split] if split else []): seam(m, vline(z, v0, v1, dz))
    seam(m, [(z0+(z1-z0)*i/6, v0) for i in range(7)])
    for z in ([z1+.16, split+.16] if split else [z1+.18]): patch(m, [(z+.09, 2.62), (z-.07, 2.62), (z-.07, 2.80), (z+.09, 2.80)], DARK, .014, 1)
def hoodlines(m, z0, z1, v=4.25):
    seam(m, [(z0+(z1-z0)*i/5, v) for i in range(6)]); seam(m, vline(z1, v, 5.95, .0))
def grille(m, z, y, w, h, col=DARK, bars=3, barcol="#3A3E45", d=.05, taper=.12):
    """Çukur görünümlü ızgara: koyu taban, önde yatay çıtalar, çerçeve."""
    P = [(-w/2+taper*h, y-h/2), (w/2-taper*h, y-h/2), (w/2, y+h/2), (-w/2, y+h/2)]; m.prism(P, d, col, "z", z-d+.012)
    for i in range(bars): yy = y-h/2+h*(i+1)/(bars+1); k = 1-taper*h*2/w*(1-(yy-y+h/2)/h); m.box(w*k*.97, .014, .012, barcol, 0, yy-.007, z+.016)
def tailbar(m, z, y, w, h=.075, col=TAIL, base=DARK):
    m.box(w+.06, h+.05, .03, base, 0, y-h/2-.025, z, .01); both(m, lambda m: m.box(w*.36, h, .025, col, w*.31, y-h/2, z-.012, .008))
def diffuser(m, z, w=1.1, y=.15, n=5):
    m.prism([(z+.30, y), (z-.04, y+.12), (z-.04, y+.15), (z+.30, y+.05)], w, DARK, "x", -w/2)
    for i in range(n): m.prism([(z+.22, y-.02), (z-.06, y+.02), (z-.06, y+.14), (z+.22, y+.05)], .014, TRIM, "x", -w/2+.04+(w-.09)*i/(n-1))
def plateno(m, z, y, col="#E9ECF0"): m.box(.42, .11, .014, col, 0, y, z, .0); m.box(.30, .035, .006, "#2A2E35", 0, y+.038, z+(-.008 if z < 0 else .008))
def scoop(m, z, w=.46, l=.42, h=.075, col="paint"):
    y = m.f["deck"](z)-.03; y2 = m.f["deck"](z-l)-.02; m.prism([(z, y), (z-l, y2), (z-l*.55, y+h+.03), (z-.03, y+h+.03)], w, col, "x", -w/2, .012); m.box(w*.80, h*.62, .02, DARK, 0, y+.045, z-.002)
def hoodvent(m, z0, z1, v0=4.7, v1=5.45, n=3):
    for i in range(n): a = z0+(z1-z0)*i/n; b = a+(z1-z0)/n*.62; patch(m, [(a, v0), (b, v0), (b, v1), (a, v1)], DARK, .008, 1)
def antenna(m, z=-.62): y = m.f["roof"]+.02; m.tube([(0, y, z), (0, y+.20, z-.08)], [.008, .004], DARK, 4)
def towhook(m, z, x, y, col="#E2261C"): m.tube([(x, y, z-.06), (x, y+.0, z+.05), (x, y+.07, z+.06), (x, y+.07, z-.02)], .011, col, 5)
def bumper(m, z, y, w, h, d=.07, col="paint", b=.03):
    """Gövde renginde, basamaklı tampon: düz ön/arka yüzü böler."""
    s_ = 1 if z > 0 else -1; P = [(-w/2, z-s_*.34), (-w/2+.02, z-s_*.05), (-w/2+.16, z+s_*d), (w/2-.16, z+s_*d), (w/2-.02, z-s_*.05), (w/2, z-s_*.34)]; m.prism(P, h, col, "y", y, b)
def fog(m, z, x, y, r=.05): both(m, lambda m: m.lathe([(0, r*1.35), (.02, r*1.35), (.025, r)], [DARK, DARK], x, y, z, 10, "z", capcol=HEAD))
