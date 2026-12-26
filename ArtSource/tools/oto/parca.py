"""Araba parçaları: gövde, çamurluk kanatları, kabin, taban, kuyruk ışığı, teker, sürücü, kanat. Hepsi S sözlüğündeki eğrilerden ölçü alır."""
from cekirdek import *
B, B2, B3 = r("#808080", BOYA), r("#808081", DUZ), r("#808082", DUZ)       # boya yer tutucuları: üretimde aracın renkleriyle değişir
FAR, STOP = r("#FFF6DA", ISIK), r("#D81E1E", ISIK)

def e(S, k):
    """S[k] eğrisi (sayı ya da [(z, değer)])."""
    v = S[k]
    if callable(v): return v
    f = (lambda z, v=v: v) if isinstance(v, (int, float)) else egri(v); S[k] = f; return f

# ------------------------------------------------------------------ gövde ortası
def govde(m, S, renk=None):
    """Orta gövde: burundan kuyruğa tek yüzey; kabin altında oyuk (sürücü içeride oturur)."""
    w, s, c, b, kx = (e(S, k) for k in ("g_w", "g_s", "g_c", "g_b", "g_kx")); z0, z1 = S["zar"], S["zon"]; kab = S.get("kabin"); xc = kabin_eni(S) if kab else (lambda z: 0.)
    Z = sorted({round(z, 3) for z in [z0+(z1-z0)*i/34 for i in range(35)]+list(S.get("g_z", ()))+([kab["z0"]-.001, kab["z0"]+.03, kab["z1"]-.03, kab["z1"]+.001] if kab else [])}); G = []; d = S.get("oyuk", .26)
    def kesit(z):
        W, sh, C, bb, k = w(z), s(z), c(z), b(z), kx(z); x = xc(z)
        P = yuvarla([(W*.90, bb), (W, bb+.06), (W, sh-.05), (W*.93, sh), (W*k, sh+(C-sh)*.72), (0, C)], (.03, .05, 0, .07), 2)[:-1]
        if x > .02: kn = kab["yb"](z); xi = min(x*.965, W*.92); P = [(q[0], q[1]) if q[0] >= xi else (xi, q[1]) for q in P]; ic = [(xi, kn-.01), (xi*.97, kn-d*min(1, x/.25)), (0, kn-d*min(1, x/.25))]
        else: ic = [(P[-1][0]*.66, C-(C-P[-1][1])*.44), (P[-1][0]*.33, C-(C-P[-1][1])*.11), (0, C)]
        return P+ic
    S["g_H"] = kesit
    for z in Z: H = kesit(z); G.append([(x_, y, z) for x_, y in H]+[(-x_, y, z) for x_, y in H[-2::-1]])
    n = len(H); renk = renk or (lambda z, j: B)
    def col(i, j):
        j = j if j < n-1 else 2*n-3-j; zm = (Z[i]+Z[i+1])/2
        if j >= n-3 and xc(zm) > .02: return SYH
        return KRB if j < 2 else renk(zm, j)
    m.yuzey(G, col, kapak=(S.get("arka_kapak", SYH), S.get("on_kapak", KRB)))

# ------------------------------------------------------------------ çamurluk kanadı
def camurluk(m, S, on, renk=None):
    """Tekerin üstünden geçen ayrı kanat. Sırt çizgisi (crest) keskindir; bölme çizgisinin altı karbon."""
    q = "o_" if on else "a_"; zc = S["zf"] if on else S["zr"]; R = S["r"]+S.get("kemer", .055); yw = S["r"]; ust, xo, xi, bol, alt, tab = (e(S, q+k) for k in ("ust", "xo", "xi", "bol", "alt", "tab")); z0, z1 = S[q+"z"]; eg = S.get(q+"egim", .045)
    Z = {z0, z1}|{round(z0+(z1-z0)*i/16, 3) for i in range(17)}
    for t in range(13): Z.add(round(zc+R*math.cos(math.pi*t/12), 4))
    Z |= {round(zc-R-.002, 4), round(zc+R+.002, 4)}; Z = sorted(z for z in Z if z0 <= z <= z1); Z = [z for i, z in enumerate(Z) if i == 0 or z-Z[i-1] > .0015]; G = []; kr = S.get(q+"kapali", False)
    def kesit(z):
        U, X, I, a, t = ust(z), xo(z), xi(z), alt(z), tab(z); dz = abs(z-zc)
        if dz <= R and not kr: a = max(a, yw+math.sqrt(max(0, R*R-dz*dz)))
        a = min(a, U-.10); L = min(max(bol(z), a+.045), U-.05)
        H = yuvarla([(X-.035, a), (X-.004, a+.03), (X, L), (X-.012, max(L+.02, U-.085)), (X-.075, U), (I+.09, U-eg), (I, U-eg-.09), (I, min(t, U-eg-.12))], (0, 0, .04, 0, .06, .05), 2)
        return H
    S[q+"H"] = kesit; G = [[(x, y, z) for x, y in kesit(z)] for z in Z]
    renk = renk or (lambda z, j: B); iki(m, lambda m: m.yuzey(G, lambda i, j: KRB if j < 2 else renk((Z[i]+Z[i+1])/2, j), kapak=(S.get(q+"kapak", KRB), S.get(q+"kapak1", B))))
    # davlumbaz ve kemer dudağı
    if kr: return
    A = [math.radians(-8+196*i/14) for i in range(15)]; w0 = S["tx"]-S["tw"]/2-.07
    def ic(m):
        m.yuzey([[(xo(zc)-.05, yw+R*math.sin(a), zc+R*math.cos(a)), (w0, yw+R*math.sin(a), zc+R*math.cos(a))] for a in A], SYH, ters=False)
        m.yelpaze([(w0, yw+R*math.sin(a), zc+R*math.cos(a)) for a in A], SYH)
        d = S.get("dudak", .030); k = lambda a: min(max(zc+R*math.cos(a), z0), z1); X = lambda a: xo(k(a))
        g = [[(X(a)-.05, yw+R*math.sin(a), k(a)), (X(a)+.012, yw+(R+.002)*math.sin(a), zc+(R+.002)*math.cos(a)), (X(a)+.012, yw+(R+d)*math.sin(a), zc+(R+d)*math.cos(a)), (X(a)-.02, yw+(R+d+.012)*math.sin(a), zc+(R+d+.012)*math.cos(a))] for a in A if d]
        if d: m.yuzey(g, S.get("dudak_renk", KRB), ters=True)
    iki(m, ic)

# ------------------------------------------------------------------ kabin
def kabin_eni(S):
    """Kabin tabanının z'deki yarı eni (oyuk ve yan cam aynı çizgiye oturur)."""
    C = S["kabin"]; T_ = np.linspace(0, math.pi, 121); P = np.array([taban_nokta(C, t) for t in T_]); z = P[::-1, 1]; x = P[::-1, 0]
    return lambda q: float(np.interp(q, z, x)) if C["z1"] < q < C["z0"] else 0.
def taban_nokta(C, t):
    c, s = math.cos(t), max(0, math.sin(t)); L = C["z0"]-C["zm"] if c > 0 else C["zm"]-C["z1"]; p, q = C.get("p_on", .8) if c > 0 else C.get("p_ar", .8), C.get("px", .75); return C["w"]*s**q, C["zm"]+L*math.copysign(abs(c)**p, c)
def tavan_nokta(C, t):
    c, s = math.cos(t), max(0, math.sin(t)); zm = C.get("tzm", C["zm"]); L = C["t0"]-zm if c > 0 else zm-C["t1"]; p, q = C.get("p_on", .8) if c > 0 else C.get("p_ar", .8), C.get("px", .75); return C["tw"]*s**q, zm+L*math.copysign(abs(c)**p, c)
def kabin(m, S):
    """Kubbe kabin: çevresi açı t (0 ön orta … pi arka orta), yüksekliği s ile gezilir. direk = [(t0, t1, renk)] derece; cam_ust üstü tavandır."""
    C = S["kabin"]; yb, yr, tac, k = C["yb"], C["y"], C.get("tac", .05), C.get("kubbe", .5); D = [(math.radians(a), math.radians(b), c) for a, b, c in C.get("direk", ())]; cu = C.get("cam_ust", .86); al = C.get("kemer", .10); cam = r(C.get("cam", "#16222E"), CAM); tr = C.get("tavan", B); kr = C.get("kusak", KRB)
    T_ = sorted({round(x, 4) for x in list(np.linspace(0, math.pi, 25))+[q for a, b, _ in D for q in (a, b)]}); T_ = [t for i, t in enumerate(T_) if i == 0 or t-T_[i-1] > .012 or any(abs(t-q) < 1e-3 for a, b, _ in D for q in (a, b))]
    B_ = sorted({0, al, cu, *[al+(cu-al)*i/5 for i in range(1, 5)], *[cu+(1-cu)*i/3 for i in range(1, 4)]})
    def P(t, s):
        (x0, z0), (x1, z1) = taban_nokta(C, t), tavan_nokta(C, t); h = math.sin(s*math.pi/2); u = 1-math.cos(s*math.pi/2); lin = s; y0 = yb(min(max(z0, C["z1"]), C["z0"]))
        q = u*k+lin*(1-k); hh = h*k+(lin*1.06-.06*lin**3)*(1-k); return x0+(x1-x0)*q, y0+(yr-y0)*min(1, hh), z0+(z1-z0)*q
    G = [[P(t, s) for s in B_] for t in T_]; zm = C.get("tzm", C["zm"])                                                              # duvar
    for i, g in enumerate(G):       # tavan: kenardan orta çizgiye
        x, y, z = g[-1]; g += [(x*q, y+tac*(1-q*q), z*(1)+(zm-z)*(1-q)*.16) for q in (.72, .40, 0)]
    nb = len(B_)
    def sinif(i, j):
        t = (T_[i]+T_[i+1])/2; s = (B_[j]+B_[j+1])/2 if j < nb-1 else 2
        if j >= nb-1: return C.get("tavan_orta", tr) if j >= nb else tr
        if s < al: return kr
        for a, b, c in D:
            if a <= t <= b: return c
        return tr if s > cu else "cam"
    ic = lambda i, j: None if sinif(i, j) == "cam" else sinif(i, j); dis = lambda i, j: cam if sinif(i, j) == "cam" else None
    def yar(m):
        m.yuzey(G, ic, ters=True)
        with m.part("cam"): m.yuzey(G, dis, ters=True)
    with m.puruz(C.get("kirik", 42)): iki(m, yar)
    S["tepe"] = yr+tac; S["kabin_P"] = P

# ------------------------------------------------------------------ sürücü ve kokpit (bütün araçlarda aynı ölçü: kafa y = koltuk + .62)
def surucu(m, S, kask="#F2F4F7", kask2="#D8322A", tulum="#1E2128", koltuk=None):
    y, z = S["koltuk"]; m.bilgi["kokpit"] = [y, z]; ct = r(koltuk or "#17191D", MAT); tu = r(tulum, MAT)
    m.prism([(z-.30, y+.02), (z+.10, y-.06), (z+.12, y), (z-.14, y+.06), (z-.30, y+.60), (z-.40, y+.62), (z-.42, y+.05)], .40, ct, "x", -.20, .02); m.prism([(z-.36, y+.55), (z-.27, y+.56), (z-.30, y+.80), (z-.40, y+.80)], .24, ct, "x", -.12, .02)
    m.box(.70, .06, .10, KRB, 0, y+.30, z+.66, .02)
    with m.kemik(K_SURUCU):
        with m.at(0, y+.08, z-.16, rx=-10): m.lathe([(0, .13), (.10, .165), (.30, .19), (.42, .16), (.48, .07)], tu, 0, 0, 0, 10, capcol=tu)
        iki(m, lambda m: (m.tube([(.165, y+.47, z-.20), (.225, y+.33, z-.02), (.155, y+.33, z+.24)], [.062, .052, .040], tu, 7), m.tube([(.10, y+.52, z-.20), (.06, y+.30, z-.035)], .022, r(kask2, MAT), 4)))
        m.box(.14, .05, .26, KRB, 0, y+.52, z-.21, .02)
    with m.kemik(K_KAFA), m.at(0, y+.665, z-.17):
        c, c2, v = r(kask, DUZ), r(kask2, DUZ), r("#0C1016", CAM); n = 16; L = [(-.125, .075), (-.09, .112), (-.03, .135), (.035, .137), (.085, .112), (.118, .066), (.130, .012)]; G = []
        for a in range(n+1): t = 2*math.pi*a/n; G.append([(rr*math.sin(t)*.93, h, rr*math.cos(t)*1.10-(.015 if h < -.05 else 0)) for h, rr in L])
        with m.puruz(60): m.yuzey(G, lambda i, j: v if j in (2, 3) and (i < 3 or i >= n-3) else c2 if j == 4 or (j < 2 and 3 <= i < n-3) else c, ters=False)
        m.prism([(-.06, .118), (.05, .122), (-.13, .155), (-.15, .10)], .05, c2, "x", -.025)
    with m.kemik(K_DIREKSIYON), m.at(0, y+.33, z+.30, rx=24):
        m.tube([(-.15, .02, 0), (-.13, .085, 0), (.13, .085, 0), (.15, .02, 0), (.13, -.075, 0), (-.13, -.075, 0)], .017, SYH, 5, closed=True); m.box(.18, .07, .03, KRB, 0, -.03, .01, .01); m.box(.09, .035, .006, r("#7FE8FF", ISIK), 0, .0, -.012)
        iki(m, lambda m: m.box(.055, .085, .065, r(kask2, MAT), .148, -.03, -.005, .015))

# ------------------------------------------------------------------ taban, ağız, etek, difüzör
def taban(m, S, etek=True, agiz=.12, col=KRB):
    h = S["yer"]; zf, zr, xo = S["zf"], S["zr"], S["en"]; z1 = S["zon"]; w = S.get("agiz_w", xo-.06)
    if agiz: m.prism([(-w, zf+.46), (w, zf+.46), (w, z1-.34), (w*.86, z1-.10+agiz*.2), (w*.45, z1+agiz*.8), (0, z1+agiz), (-w*.45, z1+agiz*.8), (-w*.86, z1-.10+agiz*.2), (-w, z1-.34)], .022, col, "y", h-.03, .006)
    m.box(1.30, .05, zf-zr-.5, col, 0, h-.02, (zf+zr)/2)
    if etek:
        a, b = zf-S["r"]-.09, zr+S["r"]+.09; x = xo-.045
        iki(m, lambda m: (m.prism([(x, a), (x+.015, a-.25), (x+.015, b+.12), (x-.01, b), (.55, b), (.55, a)], .035, col, "y", h, .008), m.prism([(b, h), (b+.26, h), (b+.10, h+.10), (b, h+.12)], .012, col, "x", x-.002)))
def difuzor(m, S, w=.62, z=None, y=None, n=6, boy=.62, cik=.30, isik=True):
    z = z if z is not None else S["zar"]; y = y if y is not None else S["yer"]; m.yuzey([[(x, y+cik*t**1.5, z+boy*(1-t)) for x in (w, -w)] for t in np.linspace(1, 0, 6)], KRB, ters=False)
    for i in range(n):
        x = -w+2*w*i/(n-1); m.prism([(z+boy*.9, y-.005), (z-.05, y+.02), (z-.05, y+cik), (z+.05, y+cik), (z+boy*.6, y+.06)], .012, KRB, "x", x-.006)
    if isik:      # orta yağmur ışığı: üç kısa çubuk
        m.box(.13, .19, .05, SYH, 0, y+cik*.42, z-.02, .012)
        with m.part("lamp_tail"): [m.box(.075, .035, .02, r("#FF2010", ENERJI), 0, y+cik*.42+.025+i*.052, z-.05) for i in range(3)]

# ------------------------------------------------------------------ imza ışığı: havalandırmalı disk kenarı gibi eğik bölmeli yay
def imza(m, z, y, w, yay=.10, h=(.055, .100), n=11, kalin=.05, taban_=SYH, sev=.0, vis=.055):
    """Bütün araçların arka imzası. Bölmeler ortadan uçlara enerjiyle dolar, frende hepsi parlar. r kanalı = dolma eşiği."""
    Y = lambda x: y+yay*(abs(x)/w)**2; X = np.linspace(-w, w, 25); Zz = lambda x: z+sev*(abs(x)/w)**2; hh = lambda x: h[0]+(h[1]-h[0])*abs(x)/w
    R_ = [[(x, Y(x)-hh(x)/2-vis, Zz(x)+kalin), (x, Y(x)-hh(x)/2-vis*.6, Zz(x)), (x, Y(x)+hh(x)/2+vis*.6, Zz(x)), (x, Y(x)+hh(x)/2+vis, Zz(x)+kalin)] for x in X]
    m.yuzey(R_, taban_, ters=True); iki(m, lambda m: m.yelpaze([(q[0], q[1], q[2]) for q in R_[-1]]+[(w, Y(w), Zz(w)+kalin*2)], taban_))
    ad = w*.985/n
    def bol(m):
        for i in range(n):
            x0 = ad*(i+.16); x1 = ad*(i+.90); k = .30; esik = int(20+215*(i+.5)/n); c = r("#%02X1410" % esik, ENERJI)
            f = lambda x, s: (x+k*s*hh(x), Y(x)+s*hh(x)/2, Zz(x)-.008)
            q = [f(x0, -1), f(x1, -1), f(x1, 1), f(x0, 1)]; m.rings([[(a, b, d+.012) for a, b, d in q[::-1]], q[::-1]], c, capcol=c)
    with m.part("lamp_tail"): iki(m, bol)

def yama(m, H, Q, col, t=.006, nz=3, nv=2, ic=.012):
    """Yüzeye oturan ince parça. H = S["g_H"|"o_H"|"a_H"]; Q dört köşe (z, v): ön alt, arka alt, arka üst, ön üst; v kesit noktası sırası (kesirli)."""
    def nok(z, v): h = H(z); i = min(len(h)-2, max(0, int(v))); f = v-i; a, b = h[i], h[i+1]; return np.array([a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, z])
    Bq = lambda a, b: tuple((Q[0][k]*(1-a)+Q[1][k]*a)*(1-b)+(Q[3][k]*(1-a)+Q[2][k]*a)*b for k in (0, 1)); P = np.array([[nok(*Bq(i/nz, j/nv)) for j in range(nv+1)] for i in range(nz+1)])
    gz, gv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(gv, gz); N /= np.linalg.norm(N, axis=2, keepdims=True)+1e-9; N *= np.sign((N*[.7, .75, .1]).sum(2).mean() or 1); U_ = P+N*t; D = P-N*ic; ters = True
    q = [U_[0, 0], U_[1, 0], U_[1, 1]]; ters = np.dot(np.cross(q[1]-q[0], q[2]-q[0]), N[0, 0]) > 0
    ken = [(i, 0) for i in range(nz)]+[(nz, j) for j in range(nv)]+[(i, nv) for i in range(nz, 0, -1)]+[(0, j) for j in range(nv, 0, -1)]; ken += ken[:1]
    iki(m, lambda m: (m.yuzey(U_, col, ters=ters), m.yuzey([[D[a], U_[a]] for a in ken], col, ters=ters)))
def farlar(m, S, z0=2.00, z1=1.70, v=(4.2, 8.6), n=3, col=FAR, H=None, kasa=True, eg=.10):
    """Ön imza: çamurluk sırtına gömülü üç eğik ışık bıçağı."""
    H = H or S["o_H"]; a, b = v
    if kasa: yama(m, H, [(z0+.03, a), (z1-.02, a), (z1-.02-eg, b), (z0+.03-eg, b)], SYH, .003, 6, 3)
    w = (z0-z1)/n
    with m.part("lamp_head"): [yama(m, H, [(z0-i*w-.010, a+.25), (z0-i*w-w*.66, a+.25), (z0-i*w-w*.66-eg, b-.25), (z0-i*w-.010-eg, b-.25)], col, .010, 2, 3) for i in range(n)]
def yarik(m, H, z0, z1, n, v, col=SYH, eg=0., dol=.52, t=.004):
    """Havalandırma yarıkları."""
    w = (z1-z0)/n; [yama(m, H, [(z0+i*w+w*dol, v[0]), (z0+i*w, v[0]), (z0+i*w+eg, v[1]), (z0+i*w+w*dol+eg, v[1])], col, t, 1, 3) for i in range(n)]

# ------------------------------------------------------------------ yan bıçak: ön tekerden arka omuza yükselen imza çizgisi
def bicak(m, P, h, x, kalin=.035, col=B2, ic=KRB):
    """P=[(z, y)] orta çizgi, h=[(z, yükseklik)], x=[(z, dış yüz)]."""
    y, hh, X = egri(P), egri(h), egri(x); Z = np.linspace(P[0][0], P[-1][0], 15); G = []
    for z in Z: a, b, q = y(z), hh(z)/2, X(z); G.append([(q-kalin, a-b, z), (q, a-b*.72, z), (q+.006, a+b*.4, z), (q-.012, a+b, z), (q-kalin, a+b*.9, z), (q-kalin, a-b, z)])
    iki(m, lambda m: m.yuzey(G, lambda i, j: col if j < 3 else ic, kapak=(col, col), ters=Z[0] > Z[-1]))

# ------------------------------------------------------------------ kanat
PRF = [(.50, .000), (.42, .050), (.18, .085), (-.15, .080), (-.50, .018), (-.50, .004), (-.10, -.012), (.25, -.030), (.45, -.028)]
def kanat_dilim(m, z, y, w, c, col, aci=-9, cukur=0, x0=0, n=8):
    X = np.linspace(-w, w, n*2+1); a = math.radians(aci)
    G = [[(x, y+cukur*(1-(x/w)**2)*-1+(p*math.sin(a)*-1+q*math.cos(a))*c, z+(p*math.cos(a)+q*math.sin(a))*c) for p, q in PRF+PRF[:1]] for x in X]; m.yuzey(G, col, ters=False, kapak=(col, col))
def kanat(m, S, z, y, w, c=.34, col=KRB, uc=B2, ayak="kugu", ax=.42, cift=False, uc_h=.17, aktif=True, cukur=0, dip=None):
    """Arka kanat. aktif: frende geriye yatıp yükselen hava freni (kemik 1)."""
    if aktif: m.bilgi["kanat"] = [y, z-.02, 46, .07]
    with m.kemik(K_KANAT if aktif else 0):
        kanat_dilim(m, z, y, w, c, col, cukur=cukur)
        if cift: kanat_dilim(m, z-c*.52, y+c*.24, w, c*.5, uc, aci=-26, cukur=cukur)
        if uc: iki(m, lambda m: m.prism([(z+c*.62, y-uc_h*.62), (z-c*.60, y-uc_h*.40), (z-c*(.92 if cift else .70), y+uc_h*(.85 if cift else .55)), (z+c*.36, y+uc_h*.50)], .016, uc, "x", w-.004, .003))
    d = dip if dip is not None else e(S, "g_c")(max(z+.28, S["zar"]+.05))-.03
    if ayak == "kugu": iki(m, lambda m: m.prism([(z+.46, d), (z+.22, d), (z+.17, y+.06), (z+.05, y+.085), (z+.05, y+.055), (z-.05, y+.05), (z-.06, y+.115), (z+.12, y+.150), (z+.25, y+.09)], .022, KRB, "x", ax-.011, .004))
    elif ayak == "dik": iki(m, lambda m: m.prism([(z+.22, d), (z-.04, d), (z-.07, y+.01), (z+.09, y+.01)], .022, KRB, "x", ax-.011, .004))

def egzoz(m, x, y, z, rr=.055, stil="cift", col=MTL):
    """Uçların yeri alev için yazılır."""
    P = {"tek": [0], "cift": [-x, x], "uclu": [-x, 0, x], "dort": [-x-.07, -x+.07, x-.07, x+.07]}[stil]
    for q in P: m.lathe([(0, rr*.80), (.10, rr*.80), (.10, rr), (-.05, rr*1.05), (-.055, rr*.86), (.06, rr*.78)], [col, col, col, col, SYH], q, y, z, 14, "z", capcol=SYH); m.bilgi["egzoz"].append([q, y, z-.05, rr])

# ------------------------------------------------------------------ teker
def teker(m, S, stil="kol", jant="#C9CED6", dudak=None, n=5, dis="yol", kaliper="#D8322A", yazi=None):
    for sx in (1, -1):
        for zc in (S["zf"], S["zr"]): _teker(m, S, sx, zc, stil, jant, dudak, n, dis, kaliper, yazi)
def _teker(m, S, sx, zc, stil, jant, dudak, n, dis, kaliper, yazi):
    R, w, x = S["r"], S["tw"], S["tx"]; rr = R*S.get("jr", .74); o = x+w/2; ad = "wheel_"+("F" if zc > 0 else "R")+("L" if sx > 0 else "R"); L, J, D = r("#1C1D20", LASTIK), r(jant, METAL), dudak if dudak and ":" in dudak else r(dudak or jant, METAL); L2 = r(yazi, LASTIK) if yazi else L
    with m.at(0, R, zc, k=(sx, 1, 1)):
        with m.part(ad):
            d = .012; oy = [] if dis != "yol" else [q for t in (-.20, .20) for q in ((x+w*t-.016, R), (x+w*t, R-d*1.5), (x+w*t+.016, R))]
            pr = [(x-w/2+.015, rr), (x-w/2, rr+(R-rr)*.45), (x-w/2+.018, R-.022), (x-w/2+.055, R)]+oy+[(o-.055, R), (o-.018, R-.022), (o, rr+(R-rr)*.55), (o-.004, rr+(R-rr)*.30), (o-.020, rr+.004)]
            cev = lambda P, n: [[(a, b*math.cos(t), b*math.sin(t)) for a, b in P] for t in np.linspace(0, 2*math.pi, n+1)]; np_ = len(pr)
            with m.puruz(50): m.yuzey(cev(pr, 26), lambda i, j: L2 if j == np_-3 else L, ters=False)
            m.yelpaze([(x-w/2+.015, rr*math.cos(t), rr*math.sin(t)) for t in np.linspace(0, 2*math.pi, 20, endpoint=False)], SYH)
            if dis == "disli":     # arazi dişi
                for i in range(20):
                    a = 2*math.pi*i/20
                    with m.at(rx=math.degrees(a)): m.box(w*.44, .024, R*.17, L, x+w*(.24 if i % 2 else -.24), R-.006, 0, .004); m.box(.02, R*.16, R*.13, L, o-.012, R-R*.17, 0)
            if dis == "civi":
                for i in range(26):
                    a = 2*math.pi*i/26
                    with m.at(rx=math.degrees(a)): m.box(.012, .012, .012, MTL, x+w*((i % 4)-1.5)*.23, R-.002, 0)
            with m.puruz(40): m.yuzey([[(a, b*math.cos(t), b*math.sin(t)) for a, b in ((o-.022, rr+.004), (o+.004, rr-.004), (o+.002, rr-.022), (o-.035, rr-.030), (o-w*.80, rr-.040))] for t in np.linspace(0, 2*math.pi, 29)], lambda i, j: D if j < 3 else r(shade(jant, .45), MAT), ters=False)
            dx = o-w*.52; rd = rr*.80; m.yuzey([[(a, b*math.cos(t), b*math.sin(t)) for a, b in ((dx-.03, rd), (dx, rd), (dx, rd*.52))] for t in np.linspace(0, 2*math.pi, 29)], r("#8E949C", DISK), ters=False)       # fren diski
            for i in range(10):
                a = 2*math.pi*i/10; t = a+.32; p = lambda rad, an, q: (dx+.002, rad*math.cos(an+q), rad*math.sin(an+q)); m.add([p(rd*.60, a, -.02), p(rd*.60, a, .02), p(rd*.95, t, .018), p(rd*.95, t, -.018)], [(0, 1, 2, 3)], r("#1A1B1E", DISK))
            m.lathe([(dx-.01, rd*.54), (dx+.035, rd*.50), (dx+.045, rd*.30)], [KOYU, KOYU], 0, 0, 0, 14, "x", capcol=KOYU); jantlar(m, stil, n, o, rr, J, D, w, jant)
        # kaliper gövdede durur (dönmez)
        A = [math.radians(a) for a in (-34, -17, 0, 17, 34)]; k = 1 if zc < 0 else -1; g = [[(dx+a, b*math.sin(t), k*b*math.cos(t)) for a, b in ((-.035, rd*.62), (.040, rd*.62), (.050, rd*.80), (.040, rd*1.04), (-.035, rd*1.04))] for t in A]; kc = r(kaliper, DUZ); m.yuzey(g, kc, ters=k > 0, kapak=(kc, kc))
def jantlar(m, stil, n, o, rr, J, D, w, jant):
    ic = r(shade(jant, .55), METAL); p = lambda x, rad, a: (x, rad*math.cos(a), rad*math.sin(a))
    def kol(a, w0, w1, x0, x1, r0, r1, t=.028, c=J, kay=0.):
        q = [p(x0, r0, a-w0), p(x0, r0, a+w0), p(x1, r1, a+kay+w1), p(x1, r1, a+kay-w1)]; m.rings([[(x-t, y, z) for x, y, z in q], q], ic, capcol=c)
    g = o-w*.30
    if stil == "kol":        # içbükey kollar
        for i in range(n): a = 2*math.pi*i/n; kol(a, .34, .075, g, o-.012, rr*.20, rr*.965)
    elif stil == "y":
        for i in range(n):
            a = 2*math.pi*i/n; kol(a, .30, .10, g, o-w*.16, rr*.20, rr*.58)
            for s in (-1, 1): kol(a+s*.03, .055, .040, o-w*.165, o-.010, rr*.54, rr*.965, .022, J, s*.21)
    elif stil == "ince":
        for i in range(n): a = 2*math.pi*i/n; kol(a, .13, .034, g, o-.010, rr*.20, rr*.965, .02)
    elif stil == "turbo":      # hava çeken kanatçıklı jant
        for i in range(n): a = 2*math.pi*i/n; q = [p(o-.020, rr*.42, a-.10), p(o-.052, rr*.42, a+.13), p(o-.040, rr*.93, a+.30), p(o-.004, rr*.93, a+.12)]; m.rings([[(x-.008, y, z) for x, y, z in q], q], ic, capcol=J)
        m.lathe([(o-.055, rr*.46), (o-.022, rr*.46), (o-.012, rr*.36)], [J, J], 0, 0, 0, 20, "x", capcol=J)
    elif stil == "disk":       # kapalı aero disk, n yarıklı
        T_ = np.linspace(0, 2*math.pi, n*6+1)
        m.yuzey([[p(o-.030, rr*.16, t), p(o-.012, rr*.40, t), p(o-.004, rr*.60, t), p(o-.004, rr*.86, t), p(o-.010, rr*.97, t)] for t in T_], lambda i, j: None if j == 2 and i % 6 in (1, 2) else (D if j == 3 else J))
    elif stil == "delik":        # beadlock: delikli tabla, cıvatalı halka
        T_ = np.linspace(0, 2*math.pi, n*4+1); m.yuzey([[p(o-w*.22, rr*.18, t), p(o-w*.20, rr*.46, t), p(o-w*.18, rr*.74, t), p(o-.02, rr*.88, t), p(o+.006, rr*.90, t), p(o+.006, rr*1.0, t)] for t in T_], lambda i, j: None if j == 1 and i % 4 in (0, 1) else (D if j >= 3 else J))
        for i in range(16): m.box(.014, .020, .020, MTL, o+.008, rr*.95*math.cos(2*math.pi*i/16)-.01, rr*.95*math.sin(2*math.pi*i/16))
    elif stil == "ag":        # uzay: örgü teker
        for i in range(n):
            a = 2*math.pi*i/n
            for s in (-1, 1): kol(a, .035, .022, g+.02, o-.012, rr*.22, rr*.965, .014, J, s*.55)
    elif stil == "bicak":     # üç geniş bıçak
        for i in range(n): a = 2*math.pi*i/n; kol(a, .42, .22, g, o-.012, rr*.20, rr*.965, .03, J, .32)
    m.lathe([(g-.03, rr*.25), (g+.008, rr*.235), (g+.020, rr*.16)], [J, J], 0, 0, 0, 14, "x", capcol=J); m.lathe([(g+.018, rr*.115), (g+.050, rr*.105)], [D], 0, 0, 0, 6, "x", capcol=D)

# ------------------------------------------------------------------ türlere kimlik veren parçalar
def yuzgec(m, S, z0, z1, h, col=B, kal=.022, x=0., uc=None, y0=None, kes=.55):
    """Dikey yüzgeç: z0 önde alçak başlar, z1 arkada yüksek biter."""
    gc = e(S, "g_c"); f = lambda z: (y0(z) if y0 else gc(z))-.03; P = [(z, f(z)) for z in np.linspace(z0, z1, 7)]; T0 = [(z1-.06, f(z1)+h), (z1+(z0-z1)*.30, f(z1)+h*.98), (z1+(z0-z1)*kes, f(z1)+h*.70)]
    for q in ((x, -x) if x else (0,)):
        m.prism(P+T0, kal, col, "x", q-kal/2, .004)
        if uc: m.prism([(z1-.07, f(z1)+h-.05), (z1+(z0-z1)*.30, f(z1)+h*.98-.05), (z1+(z0-z1)*.30, f(z1)+h*.98+.012), (z1-.07, f(z1)+h+.012)], kal+.012, uc, "x", q-kal/2-.006, .003)
def hava_freni(m, S, w=.50, boy=.27, col=B2, alt=B3):
    """Kanadı olmayan arabada kuyruğa gömülü kapak: frende arkası kalkar, altındaki renk görünür (kemik 1)."""
    gc = e(S, "g_c"); z0 = S["zar"]+.045; z1 = z0+boy; y0, y1 = gc(z0)+.012, gc(z1)+.012; X = np.linspace(-w, w, 9); m.bilgi["kanat"] = [y1, z1, 50, .015]
    with m.kemik(K_KANAT): m.yuzey([[(x, y1+.012, z1), (x, y0+.030-.012*abs(x/w)**4, z0), (x, y0, z0+.004), (x, y1-.014, z1), (x, y1+.012, z1)] for x in X], lambda i, j: alt if j == 2 else KRB if j else col, ters=False, kapak=(KRB, KRB))
    m.box(w*1.9, .012, .022, SYH, 0, y1+.006, z1+.014)
def ordek(m, S, z=None, w=None, h=.10, boy=.34, col=B, y=None, aktif=True):
    """Kuyruk dudağı. aktif: arabada başka kanat yoksa frende arkası kalkar (kemik 1)."""
    z = z if z is not None else S["zar"]; w = w or S["en"]-.09; y = y if y is not None else e(S, "g_c")(z+.12)-.02; X = np.linspace(-w, w, 13); G = []
    for x in X: k = 1-(abs(x)/w)**4*.25; G.append([(x, y-.03, z+boy), (x, y+h*.42*k, z+boy*.35), (x, y+h*k, z-.05), (x, y+h*k-.018, z-.055), (x, y-.05, z+.02)])
    aktif = aktif and "kanat" not in m.bilgi
    if aktif: m.bilgi["kanat"] = [y, z+boy-.01, 34, .02]
    with m.kemik(K_KANAT if aktif else 0): m.yuzey(G, lambda i, j: KRB if j >= 2 else col, ters=False, kapak=(col, col))
def izgara(m, z, y, w, h, n=5, col=KRB, yon=-1):
    m.box(w, h, .03, SYH, 0, y-h/2, z); [m.box(w*.98, .012, .03, col, 0, y-h/2+h*(i+.5)/n-.006, z+yon*.018) for i in range(n)]
def kepce(m, y, z, w=.34, h=.13, l=.62, col=B, agiz=SYH, geri=.0):
    """Tavan ya da kaput hava kepçesi."""
    X = np.linspace(-1, 1, 9); G = []
    for t in np.linspace(0, 1, 7): hh = h*(1-t**1.8*(1-geri)); ww = w/2*(1-.35*t); G.append([(x*ww, y-.03+(hh+.03)*(1-abs(x)**3.2), z-l*t) for x in X[::-1]])
    m.yuzey(G, col, ters=False); m.prism([(x*w*.46, y-.02+(h-.004)*(1-abs(x)**3.2)) for x in X], .012, agiz, "z", z-.05); m.yuzey([[(x*w/2, y-.03+(h+.03)*(1-abs(x)**3.2), z) for x in X[::-1]], [(x*w*.45, y-.03+(h+.006)*(1-abs(x)**3.2), z-.045) for x in X[::-1]]], KRB, ters=True)
def lambalar(m, P, r_=.085, kasa=KRB, halka=MTL, sari=False):
    """Yuvarlak ek farlar: P = [(x, y, z)]."""
    for x, y, z in P:
        m.lathe([(-.09, r_*.55), (-.02, r_*1.06), (.02, r_*1.08), (.026, r_*.90), (.012, r_*.86)], [kasa, kasa, halka, halka], x, y, z, 14, "z", capcol=SYH)
        with m.part("lamp_head"): m.lathe([(.010, r_*.84), (.020, r_*.60)], [FAR], x, y, z, 14, "z", capcol=FAR)
def cubuk_far(m, y, z, w=.9, n=7, h=.055, kasa=KRB, kav=.06):
    X = [(-w/2+w*(i+.5)/n) for i in range(n)]; m.yuzey([[(x, y-.02, z-kav*(2*x/w)**2-.05), (x, y-.02, z-kav*(2*x/w)**2), (x, y+h+.02, z-kav*(2*x/w)**2), (x, y+h+.02, z-kav*(2*x/w)**2-.06), (x, y-.02, z-kav*(2*x/w)**2-.05)] for x in np.linspace(-w/2-.02, w/2+.02, 9)], kasa, ters=True, kapak=(kasa, kasa))
    with m.part("lamp_head"): [m.box(w/n*.74, h, .014, FAR, x, y, z-kav*(2*x/w)**2+.008) for x in X]
def boru(m, P, rr=.024, col=KOYU, n=7): m.tube(P, rr, col, n)
def yay(m, a, b, rr=.05, tur=6, col=r("#E8B21C", DUZ)):
    """Helezon yaylı amortisör."""
    a, b = np.array(a, float), np.array(b, float); m.tube([a, b], rr*.42, MTL, 7); d = b-a; L = np.linalg.norm(d); d /= L; u = np.cross(d, (0, 0, 1.)); u /= np.linalg.norm(u); v = np.cross(d, u); n = tur*7
    m.tube([a+d*(L*.10+L*.70*i/n)+(u*math.cos(2*math.pi*i/7)+v*math.sin(2*math.pi*i/7))*rr for i in range(n+1)], rr*.20, col, 4)
def yedek(m, x, y, z, R=.40, w=.26, rx=0, ry=0, rz=0, jant="#C9CED6"):
    """Gövdede taşınan yedek teker (yatık)."""
    L, J = r("#1C1D20", LASTIK), r(jant, METAL)
    with m.at(x, y, z, rx, ry, rz):
        with m.puruz(50): m.lathe([(-w/2+.01, R*.70), (-w/2, R*.86), (-w/2+.05, R), (w/2-.05, R), (w/2, R*.86), (w/2-.01, R*.70), (w/2-.05, R*.66)], [L, L, L, L, L, J], 0, 0, 0, 22, "y", capcol=J)
        m.lathe([(w/2-.06, R*.22), (w/2-.01, R*.18)], [J], 0, 0, 0, 10, "y", capcol=KOYU); [m.box(R*.10, .016, R*.46, KOYU, R*.42*math.sin(a), w/2-.056, R*.42*math.cos(a)) if False else m.tube([(R*.20*math.sin(a), w/2-.045, R*.20*math.cos(a)), (R*.64*math.sin(a), w/2-.04, R*.64*math.cos(a))], .022, J, 5) for a in [2*math.pi*i/7 for i in range(7)]]
def paclik(m, S, col=B2, ar=.40, h=.26, arka=True):
    """Çamurluk paçası: koyu lastik levha, altında ince renkli şerit."""
    iki(m, lambda m: [(m.box(S["tw"]*.98, h, .014, SYH, S["tx"], .06, z-S["r"]-.085), m.box(S["tw"]*.90, h*.13, .018, col, S["tx"], .06+h*.12, z-S["r"]-.085)) for z in ((S["zf"], S["zr"]) if arka else (S["zf"],))])
def koruma(m, S, z, w=.78, col=MTL, y=.10):
    """Karter koruma."""
    m.yuzey([[(x, y+.30, z-.02-.10*(x/w)**2), (x, y+.12, z+.05-.10*(x/w)**2), (x, y, z-.12), (x, y-.02, z-.55)] for x in np.linspace(-w, w, 7)], col, ters=False); [m.box(.02, .012, .34, KOYU, x, y-.022, z-.34) for x in (-w*.5, -w*.17, w*.17, w*.5)]
def cikinti(m, S, P, col=KRB):
    """Burun kanatçıkları: P = [(y, x0, x1, z, veter, açı)]."""
    for y, x0, x1, z, c, a in P: iki(m, lambda m: m.prism([(x0, z), (x1, z-c*.25), (x1+.01, z-c), (x0, z-c*.9)], .012, col, "y", y, .003))
def egzoz_yan(m, S, x, y, z, n=4, ara=.13, rr=.045, geri=.10):
    for i in range(n): iki(m, lambda m: m.tube([(x-.14, y+.02, z-i*ara+.05), (x, y+.03, z-i*ara), (x+.05, y+.045, z-i*ara-geri)], [rr, rr, rr*1.05], MTL, 9)); iki(m, lambda m: m.lathe([(0, rr*.8), (.01, rr*.8)], [SYH], x+.05, y+.045, z-i*ara-geri-.012, 9, "z", capcol=SYH))
def motor(m, y, z, n=4, boy=.62, w=.30, kapak=r("#C8352A", DUZ), boynuz=True, h=.16):
    """Açıkta duran V motor: iki sıra kapak, hava boynuzları."""
    m.box(w*.9, .20, boy, KOYU, 0, y-.10, z, .02)
    def f(m):
        with m.at(w*.42, y+.03, z, rz=-38): m.box(w*.42, .10, boy*.94, kapak, 0, 0, 0, .025); [m.box(w*.44, .012, .03, MTL, 0, .10, boy*(-.36+.24*i)) for i in range(4)]
        [m.tube([(w*.55, y-.02, z+boy*(-.36+.72*i/(n-1))), (w*.86, y-.08, z+boy*(-.36+.72*i/(n-1))-.03), (w*.92, y-.20, z+boy*(-.36+.72*i/(n-1))-.09)], .026, r("#9A7B56", METAL), 7) for i in range(n)]
        if boynuz: [m.lathe([(0, .026), (h*.6, .030), (h, .050), (h+.006, .044), (h*.8, .026)], [MTL, MTL, MTL, SYH], w*.17, y+.09, z+boy*(-.36+.72*i/(n-1)), 11, "y", capcol=SYH) for i in range(n)]
    iki(m, f)
def itici(m, x, y, z, R=.16, col=KOYU, isi="#58D8FF", ic=True):
    """Halka itici: dış halka, iç kanatçıklar, ışıyan göbek."""
    for q in ((x, -x) if x else (0,)):
        m.yuzey([[(q+b*math.cos(t), y+b*math.sin(t), z+a) for a, b in ((.22, R*.90), (.02, R*1.06), (-.05, R*1.0), (-.04, R*.86), (.10, R*.80))] for t in np.linspace(0, 2*math.pi, 25)], lambda i, j: MTL if j in (1, 2) else SYH if j == 3 else col, ters=True)
        if ic: [m.box(.012, R*.62, .07, MTL, 0, 0, 0) if False else m.tube([(q+R*.22*math.cos(a), y+R*.22*math.sin(a), z+.05), (q+R*.84*math.cos(a), y+R*.84*math.sin(a), z+.03)], .012, MTL, 4) for a in [2*math.pi*i/9 for i in range(9)]]
        m.lathe([(0, R*.80), (.004, R*.80)], [SYH], q, y, z+.10, 20, "z", capcol=SYH); m.lathe([(0, R*.24), (-.05, R*.12)][::-1], [r(isi, ISIK)], q, y, z+.03, 12, "z", capcol=r(isi, ISIK)); m.yuzey([[(q+b*math.cos(t), y+b*math.sin(t), z+a) for a, b in ((-.046, R*.95), (-.050, R*.90))] for t in np.linspace(0, 2*math.pi, 25)], r(isi, ISIK), ters=True)
def pul(m, H, z0, z1, n, v, col=B2, kor=None, bin=1.28, t=.020):
    """Üst üste binen plakalar (ısı kalkanı, çatı kiremidi gibi); aralarında kor görünür."""
    w = (z1-z0)/n
    if kor: yama(m, H, [(max(z0, z1), v[0]+.15), (min(z0, z1), v[0]+.15), (min(z0, z1), v[1]-.15), (max(z0, z1), v[1]-.15)], kor, .004, 10, 3)
    for i in range(n):
        a = z0+i*w; b_ = a+w*.80
        with m.puruz(20): yama(m, H, [(max(a, b_), v[0]), (min(a, b_), v[0]), (min(a, b_), v[1]), (max(a, b_), v[1])], col, t*(1+.25*(i % 2)), 2, 3)
def cizgi(m, P, col, k=.012, yon=(0, 1, 0), nn=6):
    """Işıyan ince hat: P noktaları izler."""
    iki(m, lambda m: m.tube(P, k, col, 5))
def telsiz(m, x, y, z, h=.42, egim=.18): m.lathe([(0, .022), (.03, .014)], [SYH], x, y, z, 8, "y", capcol=SYH); m.tube([(x, y, z), (x, y+h*.5, z-egim*.35*h/.42), (x, y+h, z-egim*h/.42)], [.007, .005, .003], SYH, 4)
def cekme(m, x, y, z, col=r("#E8321E", DUZ)): m.tube([(x, y, z-.03*(1 if z > 0 else -1)), (x, y, z+.05*(1 if z > 0 else -1)), (x, y+.075, z+.05*(1 if z > 0 else -1)), (x, y+.075, z-.03*(1 if z > 0 else -1))], .012, col, 5)
def ayna(m, S, z, x, y, col=KRB):
    """İnce kollu kamera ayna."""
    iki(m, lambda m: (m.tube([(x-.16, y-.05, z-.02), (x, y, z)], .012, KRB, 5), m.prism([(z+.09, y-.025), (z+.02, y+.05), (z-.08, y+.045), (z-.09, y-.035)], .055, col, "x", x-.01, .010)))
