"""Gerçek otomobil gövdesi: tek parça sac kabuk (çamurluklar gövdenin içinde), eğimli burun ve kuyruk, direkli cam kabin, kapı ve kaput aralıkları,
ızgara, farlar, stop lambaları, aynalar, tamponlar ve gerçek yarış kanatları. Ölçüler metre; sol +X, üst +Y, ön +Z.

Yüzey işlevleri: yan(z, y), ust(x, z), on(x, y), arka(x, y) gövdenin üstündeki noktayı verir; her ayrıntı bunların üstüne oturur."""
from parca import *
CAMR, SIYAH, KROM = r("#141C24", CAM), r("#0B0C0F", DUZ), r("#D4D9E0", METAL)
KIRMIZI = r("#FF1410", ENERJI)         # stop lambası: hep kırmızı, frende parlar (eşik 1: enerjiyle dolmaz)
TF = (1., .90, .66, .34, 0.)           # üst yüzün enine noktaları (omuzdan ortaya)

OLCU = dict(r=.345, tw=.27, zf=1.33, zr=-1.33, zon=2.20, zar=-2.16, alt=[(-2.2, .30), (-1.75, .17), (1.75, .15), (2.2, .19)], W=.955, sis_on=.012, sis_ar=.030, kemer=.040, kose=(.20, .15),
    plan=[(-2.2, -.085), (-1.6, -.012), (-.9, 0), (.8, -.004), (1.6, -.015), (2.2, -.085)], omuz=[(-2.2, .86), (-1.5, .90), (-.6, .86), (.5, .83), (1.33, .80), (1.9, .70), (2.2, .64)],
    orta=[(-2.2, .90), (-1.5, .94), (0, .92), (.8, .89), (1.5, .80), (2.0, .70), (2.2, .65)], kiris=.70, ice=.034, omuz_ic=.115,
    burun=dict(bow=.27, p=2.5, prof=[(.15, -.05), (.24, -.005), (.42, 0), (.56, -.035), (.66, -.09)]), kuyruk=dict(bow=.17, p=3., prof=[(.26, -.09), (.40, 0), (.58, -.015), (.74, -.055), (.92, -.045)]),
    kabin=dict(z0=.86, t0=.12, t1=-.72, z1=-1.52, y=1.235, yt=None, tw=.575, tac=.05, bow=.17, bowr=.13, tepe_z=-.22, rad=(.10, .55, .22), cam=[(-.95, .06)], ar_f=.88), koltuk=(.36, -.16, .34), etek=2)
def birles(a, b):
    c = {**a}
    for k, v in b.items(): c[k] = {**a[k], **v} if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return c
def tepe(z, c, g): return ss(g, g*.30, abs(z-c))


class Sac:
    def __init__(s, m, **q):
        s.m = m; q = birles(OLCU, q); s.q = q; s.__dict__.update({k: q[k] for k in ("r", "tw", "zf", "zr", "zon", "zar", "W", "koltuk")}); s.R = s.r+q["kemer"]; s.C = q["kabin"]
        s.altf, s.planf, s.omuzf, s.ortaf = (egri(q[k]) for k in ("alt", "plan", "omuz", "orta")); s.oprof, s.aprof = egri(q["burun"]["prof"]), egri(q["kuyruk"]["prof"])
        s.zoa, s.zab = s.zf+s.R+.015, s.zr-s.R-.015; s.kasa = q.get("kasa"); s.Wo, s.Wa = s.en(s.zon), s.en(s.zar); s.tx = s.en(s.zf)-.026-s.tw/2; s.txr = s.en(s.zr)-.026-q.get("twr", s.tw)/2; s.boya = q.get("ton", lambda bolge, z, y: B)
    # ---- ölçü
    def en(s, z):
        a, b = s.q["kose"]; ic = lambda t, R: R*(1-math.sqrt(1-min(.82, max(0, t))**2)); return s.W+s.planf(z)+s.q["sis_on"]*tepe(z, s.zf, .70)+s.q["sis_ar"]*tepe(z, s.zr, .74)-ic((z-s.zon)/a+.82, a)-ic((s.zar-z)/b+.82, b)
    def yanlar(s, z):
        W, yb, ys = s.en(z), s.altf(z), s.omuzf(z); t = 1 if z > s.zf or z < s.zr else max(tepe(z, s.zf, .78), tepe(z, s.zr, .78)); d = s.q["ice"]*(1-t); y0 = yb+.10; h = ys-y0; k = s.q["kiris"]; o = s.q["omuz_ic"]
        return [(W-.13, yb), (W-.052, yb+.012), (W-.036, y0), (W-.030-d, y0+h*.28), (W-.004-d*.15, y0+h*(k-.10)), (W, y0+h*k), (W-.027, y0+h*(k+.20)), (W-.050, ys-.004), (W-o, ys+.020)]
    def bel(s, z):
        """Kabinin gövdeye oturduğu nokta (x, y)."""
        x, y = s.yanlar(z)[-1]; g = s.C.get("gen") if s.C else None
        if not g: return x, y
        g = min(g, x); f = g/x; yc = s.ortaf(z); return g, y+(yc-y)*(1-float(np.interp(f, TF[::-1], [q**2.3 for q in TF[::-1]])))
    def oyukta(s, z):
        C = s.C
        if C and C["z1"]+.045 < z < C["z0"]-.05: return s.q.get("taban_y", .30), .93
        if s.kasa and s.kasa[0] < z < s.kasa[1]: return s.kasa[2], .90
    def tavan_(s, z):
        """üst yüz: (x, y) omuzdan ortaya"""
        x, y = s.yanlar(z)[-1]; o = s.oyukta(z)
        if o: xb, yb = s.bel(z) if not (s.kasa and s.kasa[0] < z < s.kasa[1]) else (x, y); xb = xb*.965 if xb > x*.97 else xb; return [(xb, yb-.004), (xb*o[1], yb-.03), (xb*o[1]*.98, o[0]), (0, o[0])]
        yc = s.ortaf(z); return [(x*f, y+(yc-y)*(1-f**2.3)+s.kubbe(f, z)) for f in TF[1:]]
    def kubbe(s, f, z): k = s.q.get("kaput", 0); return k*ss(.80, .60, f)*ss(s.zon-.05, s.zon-.45, z)*ss(s.zf-.75, s.zf-.35, z) if k else 0.
    def kay(s, x, y, z, f=1.):
        """Burun ve kuyruğun plandaki kavisi, ön ve arka cam dibinin kavisi."""
        C = s.C
        if C and f < 1:
            q = 1-f*f; z += C["bow"]*q*max(0, 1-abs(z-C["z0"])/(.62 if z > C["z0"] else .20)) - C["bowr"]*q*max(0, 1-abs(z-C["z1"])/(.50 if z < C["z1"] else .20))
        k = min(1, max(0, (z-s.zoa)/(s.zon-s.zoa))); u = s.q["burun"]
        if k > 0: z += k*(s.oprof(y)-u["bow"]*min(1.1, abs(x/s.Wo))**u["p"])
        k = min(1, max(0, (z-s.zab)/(s.zar-s.zab))); u = s.q["kuyruk"]
        if k > 0: z -= k*(s.aprof(y)-u["bow"]*min(1.1, abs(x/s.Wa))**u["p"])
        return z
    def yan(s, z, y):
        def n(z): P = s.yanlar(z); x = float(np.interp(y, [p[1] for p in P], [p[0] for p in P])); return np.array([x, y, s.kay(x, y, z)])
        return s.ara(n, z)
    def ust(s, x, z):
        def n(z):
            x8, y8 = s.yanlar(z)[-1]; f = min(1, abs(x)/x8); yc = s.ortaf(z); Y = [y8+(yc-y8)*(1-q**2.3)+s.kubbe(q, z) for q in TF]; K = [s.kay(x8*q, y, z, q) for q, y in zip(TF, Y)]; return np.array([x, np.interp(f, TF[::-1], Y[::-1]), np.interp(f, TF[::-1], K[::-1])])
        return s.ara(n, z)
    def ara(s, n, z):
        Z = s.Z; i = min(len(Z)-2, max(0, int(np.searchsorted(Z, z))-1)); t = min(1, max(0, (z-Z[i])/(Z[i+1]-Z[i]))); return n(Z[i])*(1-t)+n(Z[i+1])*t
    def on(s, x, y): return np.array([x, y, s.kay(x, y, s.zon)])
    def arka(s, x, y): return np.array([x, y, s.kay(x, y, s.zar)])
    def xon(s, y): P = s.yanlar(s.zon); return float(np.interp(y, [p[1] for p in P], [p[0] for p in P]))
    def xar(s, y): P = s.yanlar(s.zar); return float(np.interp(y, [p[1] for p in P], [p[0] for p in P]))
    # ---- kabuk
    def govde(s):
        m, C = s.m, s.C; Z = set(np.round(np.r_[np.linspace(s.zar, s.zon, 21), s.zon-.05, s.zon-.11, s.zar+.05, s.zar+.11], 3)); R = s.R
        for zc in (s.zf, s.zr): Z |= {round(zc+R*math.cos(math.pi*t/12), 4) for t in range(13)}|{round(zc-R-.002, 4), round(zc+R+.002, 4)}
        if C: Z |= {C["z0"], C["z1"], C["z0"]-.05-.0015, C["z0"]-.05+.0015, C["z1"]+.045-.0015, C["z1"]+.045+.0015}
        if s.kasa: Z |= {s.kasa[0]-.0015, s.kasa[0]+.0015, s.kasa[1]-.0015, s.kasa[1]+.0015}
        Z = sorted(Z); Z = [z for i, z in enumerate(Z) if i == 0 or z-Z[i-1] > .0012]; Z[-1] = s.zon; s.Z = Z; G = []
        for z in Z:
            P = s.yanlar(z); a = None
            for zc in (s.zf, s.zr):
                if abs(z-zc) <= R: a = s.r+math.sqrt(max(0, R*R-(z-zc)**2))
            if a: Y = [p[1] for p in P]; X = [p[0] for p in P]; xa = float(np.interp(a, Y, X)); P = [(x, y) if y > a else (xa, a) for x, y in P]
            T_ = s.tavan_(z); x8 = P[-1][0]; kap = s.oyukta(z) is not None; sag = [(x, y, s.kay(x, y, z)) for x, y in P]+[(x, y, s.kay(x, y, z, 1 if kap else x/x8)) for x, y in T_]; G.append(sag+[(-x, y, w) for x, y, w in sag[-2::-1]])
        nj = len(sag); et = s.q["etek"]; ek = s.q.get("etek_renk", KRB); nk = len(s.yanlar(0))-1
        def renk(i, j):
            j = j if j < nj-1 else 2*nj-3-j; zm = (Z[i]+Z[i+1])/2
            if j < et: return ek
            if j == nk and C and C.get("gen") and s.oyukta(zm) and C["z1"] < zm < C["z0"]: return s.boya("ust", zm, 1)
            if j >= nk and s.oyukta(zm): return s.q.get("kasa_renk", SYH) if s.kasa and s.kasa[0] < zm < s.kasa[1] else SYH
            return s.boya("yan" if j < nk else "ust", zm, sum(p[1] for p in G[i][j:j+2])/2)
        with m.puruz(s.q.get("puruz", 40)): m.yuzey(G, renk)
        grup = m.g
        for uc, f in ((G[-1], s.on), (G[0], s.arka)):       # burun ve kuyruk yüzü
            sag = uc[:nj]; KL = (1., .95, .90, .78, .66, .50, .34, .17, 0.); KL += tuple(-q for q in KL[-2::-1]); g = [[(x*q, y, f(x*q, y)[2]) for q in KL] for x, y, _ in sag[:nk+1]]
            ust_ = np.array(sag[nk:]); x8 = ust_[0][0]; g[nk] = [(x8*q, float(np.interp(abs(q), TF[::-1], ust_[::-1, 1])), float(np.interp(abs(q), TF[::-1], ust_[::-1, 2]))) for q in KL]
            on_ = f == s.on; m.g = grup-1; m.yuzey(g, lambda i, j: ek if i < et+(0 if on_ else s.q.get("ar_etek", 0)) else s.boya("on" if on_ else "arka", s.zon if on_ else s.zar, (g[i][0][1]+g[i+1][0][1])/2), ters=not on_)
        m.g += 1; s.kemerler(); m.box(1.2, .03, s.zf-s.zr-.2, SYH, 0, s.altf(0)+.012, (s.zf+s.zr)/2)
    def kemerler(s):
        m, R = s.m, s.R; d, kal, dr = s.q.get("dudak", (.016, .008, B)); k0 = math.radians(4)
        for zc, w0 in ((s.zf, s.tx-s.tw/2-.06), (s.zr, s.txr-s.q.get("twr", s.tw)/2-.06)):
            yk = lambda a: s.r+R*math.sin(a); alt = s.altf(zc); a0 = max(-1, (alt+.02-s.r)/R); A = np.linspace(math.asin(a0), math.pi-math.asin(a0), 19); X = lambda a, dr_=0.: s.yan(zc+(R+dr_)*math.cos(a), s.r+(R+dr_)*math.sin(a))[0]
            def f(m):
                N = lambda a, x: (x, min(yk(a), s.ust(x, zc+R*math.cos(a))[1]-.014) if x < s.yanlar(zc)[-1][0] else yk(a), zc+R*math.cos(a))        # davlumbaz kaputun altında kalır
                m.yuzey([[N(a, X(a)-.004)]+[N(a, X(a)-.004+(w0-X(a)+.004)*q) for q in (.35, .7, 1)] for a in A], SYH); m.yelpaze([N(a, w0) for a in A], SYH)
                m.yuzey([[(X(a)-.03, yk(a), zc+R*math.cos(a)), (X(a)+kal, yk(a), zc+R*math.cos(a)), (X(a, d)+kal, s.r+(R+d)*math.sin(a), zc+(R+d)*math.cos(a)), (X(a, d+.012)-.003, s.r+(R+d+.012)*math.sin(a), zc+(R+d+.012)*math.cos(a))] for a in A], dr, ters=True)
            iki(m, f)
    # ---- cam kabin
    def ray(s):
        """Yandan bakışta tavan çizgisi: (z, y) noktaları."""
        C = s.C; yb = lambda z: s.bel(z)[1]; t0, t1, tm, y = C["t0"], C["t1"], C["tepe_z"], C["y"]; y1 = C["yt"] or y-.025; ra, rt, rc = C["rad"]
        P = yuvarla([(C["z0"], yb(C["z0"])), (t0, y-.012), (tm, y), (t1, y1), (C["z1"], yb(C["z1"]))], (ra, rt, rc), 4); return P
    def kabin(s, cat=None, direk=SIYAH, krom=SIYAH, orta_cam=None):
        """cam = [(ön kenar z tavanda, arka kenar z tavanda[, ön kaçıklık, arka kaçıklık])]: yan camlar; ilkinin önü A direğine kadar gider."""
        m, C = s.m, s.C; cat = cat or B; P = s.ray(); z0, z1 = C["z0"], C["z1"]; yb = lambda z: s.bel(z)[1]-.012; xb = lambda z: s.bel(z)[0]-.012; lo, up = C.get("alt_c", .030), C.get("ust_c", .034)
        zz, yy = [p[0] for p in P][::-1], [p[1] for p in P][::-1]; yray = lambda z: float(np.interp(z, zz, yy)); ucz = next(z for z in np.linspace(z0, C["t0"]-.4, 300) if yray(z)-yb(z) > lo+up+.012); W_ = [(c+(0, 0))[:4] for c in map(tuple, C["cam"])]
        W_[-1] = (W_[-1][0], ucz if W_[-1][1] is None or len(W_) == 1 else W_[-1][1])+W_[-1][2:]; W_ = [(a, ucz if i == len(W_)-1 else b, ka, 0. if i == len(W_)-1 else kb) for i, (a, b, ka, kb) in enumerate(W_)]       # (arka z, ön z, kaçıklıklar)
        E_ = sorted([(z1, 0.), (z0, 0.)]+[(a, ka) for a, b, ka, kb in W_]+[(b, kb) for a, b, ka, kb in W_]); kac = lambda z: float(np.interp(z, [q[0] for q in E_], [q[1] for q in E_]))
        T0, T1 = C["t0"], C["t1"]; Z = sorted({round(z, 4) for z in zz}|{round(q[0], 4) for q in E_}|{round(z0-(z0-T0)*k/4, 4) for k in range(5)}|{round(z1+(T1-z1)*k/4, 4) for k in range(5)}, reverse=True); Z = [z for i, z in enumerate(Z) if i == 0 or Z[i-1]-z > .006 or any(abs(z-q[0]) < 1e-3 for q in E_)]
        af = C["ar_f"]; F_ = (1., .925, af, .55, .28, 0.); bowf = lambda z: C["bow"]*(1 if z >= z0 else ss(-.35, 1, (z-T0)/(z0-T0))*.55+.45 if z > T0 else .45*max(0, (z-C["tepe_z"])/(T0-C["tepe_z"]))) if z > C["tepe_z"] else -C["bowr"]*min(1, (C["tepe_z"]-z)/(C["tepe_z"]-z1))
        G = []; tw = C["tw"]; acik = C.get("acik")
        if acik: Z = [z for z in Z if z >= T0-.001]
        for z in Z:
            y = yray(z); zb = z-kac(z); b, x0 = yb(zb), xb(zb); b = min(b, y); q = min(1, max(0, (y-b)/(C["y"]-b))); xr = x0+(tw-(.02 if z < T1 else 0)-x0)*q; h = y-b; l, u = (lo, up) if h > lo+up+.004 else (h*.45, h*.45); ro = []
            for yy_ in (b, b+l, b+l+(h-l-u)*.5, y-u, y): f = (yy_-b)/max(h, 1e-6); ro.append((x0+(xr-x0)*f+.020*4*f*(1-f)*q, yy_, zb+(z-zb)*f))
            tc = C["tac"]*q+(1-q)*(s.ortaf(zb)-s.bel(zb)[1]+.004)
            ro += [(xr*f, y+tc*(1-f**2.2), z+bowf(z)*(1-f*f)) for f in F_[1:]]; G.append(ro)
        def sinif(i, j):
            zm = (Z[i]+Z[i+1])/2
            if acik: return None if j < 3 else direk if j in (3, 4) or i == len(Z)-2 else "cam"
            if j < 4:
                w = any(a-.001 < zm < b+.001 for a, b, _, _ in W_)
                if w: return "cam" if j in (1, 2) else krom if j == 0 else direk
                ara = W_[0][0] < zm < W_[-1][1]; return direk if ara or (zm > W_[-1][1] and j > 0) else krom if j == 0 and zm < W_[0][0] and False else cat if not ara and zm < W_[0][0] else direk
            if j == 4: return s.boya("direk", zm, 1) if cat == B else cat
            if zm > T0: return direk if zm > z0-.035 else "cam"
            if zm < T1 and C.get("ar_cam", True): return cat if j < 6 and af < .9 and j == 5 else "cam" if zm > z1+.035 else direk
            return orta_cam if orta_cam and j > 5 and C["tepe_z"]-.45 < zm < T0-.12 else cat
        ic = lambda i, j: None if sinif(i, j) == "cam" else sinif(i, j); dis = lambda i, j: CAMR if sinif(i, j) == "cam" else None
        def yar(m):
            m.yuzey(G, ic)
            with m.part("cam"): m.yuzey(G, dis)
        with m.puruz(38): iki(m, yar)
        s.tepe = C["y"]+C["tac"] if not acik else C["y"]; s.G, s.GZ, s.camlar = G, Z, W_; s.yray = yray; s.ust_ = lambda x, z: s.tavan_nokta(x, z); s.ic()
    def tavan_nokta(s, x, z):
        """Tavanın üstündeki nokta."""
        y = s.yray(z); t = s.C["tw"]; f = min(1, abs(x)/t); return np.array([x, y+s.C["tac"]*(1-f**2.2), z])
    def ic(s):
        """Ön panel, koltuklar, arka raf."""
        m, C = s.m, s.C; z0 = C["z0"]; y = s.bel(z0-.2)[1]-.05; w = s.bel(z0-.3)[0]*.92; m.yuzey([[(x, y+.015, z0+.10*(1-(x/w)**2)), (x, y+.01, z0-.22), (x, y-.03, z0-.40), (x, y-.24, z0-.36)] for x in np.linspace(w, -w, 7)], SYH, ters=False)
        ky, kz, kx = s.koltuk
        if kx:       # yolcu koltuğu
            ct = r("#17191D", MAT); m.prism([(kz-.30, ky+.02), (kz+.10, ky-.06), (kz+.12, ky), (kz-.14, ky+.06), (kz-.30, ky+.60), (kz-.40, ky+.62), (kz-.42, ky+.05)], .42, ct, "x", -kx-.21, .02); m.prism([(kz-.36, ky+.55), (kz-.27, ky+.56), (kz-.30, ky+.78), (kz-.40, ky+.78)], .24, ct, "x", -kx-.12, .02)
        if C["z1"] < kz-.62: zr = C["z1"]+.05; yr = s.bel(zr)[1]-.06; m.yuzey([[(x, yr, zr), (x, yr, min(kz-.55, zr+.45)), (x, yr-.4, min(kz-.55, zr+.45))] for x in np.linspace(w*.95, -w*.95, 3)], SYH, ters=True)


# ------------------------------------------------------------------ yüzeye oturan parçalar
def norm(f, a, b, h=.004):
    u, v = f(a+h, b)-f(a-h, b), f(a, b+h)-f(a, b-h); n = np.cross(u, v); return n/(np.linalg.norm(n)+1e-9)
def dis_(p, n):
    """Normali gövdenin dışına çevirir."""
    return n if n @ (p-np.array([0, .45, np.clip(p[2], -1.6, 1.5)])) > 0 else -n
def yama(m, f, Q, col, t=.004, nu=4, nv=2, ic=.012, ayna=True, kenar=None):
    """f yüzeyine oturan dörtgen parça. Q = dört köşe (a, b) sırayla; t yükseklik."""
    q = lambda u, v: [(Q[0][k]*(1-u)+Q[1][k]*u)*(1-v)+(Q[3][k]*(1-u)+Q[2][k]*u)*v for k in (0, 1)]
    P = np.array([[f(*q(i/nu, j/nv)) for j in range(nv+1)] for i in range(nu+1)]); N = np.array([[dis_(P[i][j], norm(f, *q(i/nu, j/nv))) for j in range(nv+1)] for i in range(nu+1)]); U, D = P+N*t, P-N*ic
    ters = np.dot(np.cross(U[1, 0]-U[0, 0], U[1, 1]-U[0, 0]), N[0, 0]) > 0; ken = [(i, 0) for i in range(nu)]+[(nu, j) for j in range(nv)]+[(i, nv) for i in range(nu, 0, -1)]+[(0, j) for j in range(nv, 0, -1)]; ken += ken[:1]
    g = lambda m: (m.yuzey(U, col, ters=ters), t > .0055 and m.yuzey([[D[a], U[a]] for a in ken], kenar or col, ters=ters)); iki(m, g) if ayna else g(m)
def hat(m, f, P, w=.010, col=SIYAH, t=.0032, ayna=True):
    """Yüzeyde ince çizgi (kapı ve kaput aralığı): P parametre noktaları."""
    X = np.array([f(*p) for p in P]); N = np.array([dis_(x, norm(f, *p)) for x, p in zip(X, P)]); T_ = np.gradient(X, axis=0); S_ = np.cross(N, T_); S_ /= np.linalg.norm(S_, axis=1, keepdims=True)+1e-9
    G = np.stack([X+N*t-S_*w/2, X+N*t+S_*w/2], 1); ters = np.dot(np.cross(G[1, 0]-G[0, 0], G[1, 1]-G[0, 0]), N[0]) > 0; g = lambda m: m.yuzey(G, col, ters=ters); iki(m, g) if ayna else g(m)
def arac(P, n=4):
    """Kırık çizgiyi ara noktalarla sıklaştırır."""
    return [(P[i][0]+(P[i+1][0]-P[i][0])*k/n, P[i][1]+(P[i+1][1]-P[i][1])*k/n) for i in range(len(P)-1) for k in range(n)]+[P[-1]]
def cerceve(m, f, Q, w=.016, t=.012, col=B, n=5, ayna=False):
    """Dörtgenin çevresine kabarık çerçeve."""
    K = list(Q)+[Q[0]]
    for a, b in zip(K[:-1], K[1:]): hat(m, f, arac([a, b], n), w, col, t, ayna)

def kapilar(s, n=1, z=None, boy=1.16, kol=B):
    """Kapı aralıkları, kolları ve marşpiyel çizgisi. n kapı (tek yanda)."""
    m, C = s.m, s.C; z = z if z is not None else C["z0"]-.10; yu = lambda q: s.yanlar(q)[-1][1]-.03; ya = lambda q: s.altf(q)+.125; zs = [z-boy*i/1 for i in range(n+1)]
    if n == 2: zs = [z, z-boy*.80, z-boy*1.52]
    for i in range(n):
        a, b = zs[i], zs[i+1]; ar = s.zr+s.R+.05
        P = [(a-.02, yu(a)), (a, .60), (a-.01, ya(a)+.05), (a-.06, ya(a)), (b+.05, ya(b))] if i == 0 else [(a-.04, ya(a)), (b+.05, ya(b))]
        if b < ar: k_ = s.R+.055; P = P[:-1]+[(ar+.03, ya(ar))]+[(s.zr+k_*math.cos(a_), s.r+k_*math.sin(a_)) for a_ in np.radians([12, 26, 40, 52])]; b = P[-1][0]; P += [(b-.02, P[-1][1]+.10), (b-.03, yu(b))]        # arka kapı çamurluğu izler
        else: P += [(b, ya(b)+.05), (b, .60), (b-.02, yu(b))]
        hat(m, lambda p, q: s.yan(p, q), arac(P, 4)); zk = b+.17 if b >= ar else b+.22; yk = s.altf(zk)+.10+(s.omuzf(zk)-s.altf(zk)-.10)*(s.q["kiris"]+.10); yama(m, s.yan, [(zk+.075, yk-.012), (zk-.075, yk-.012), (zk-.075, yk+.014), (zk+.075, yk+.014)], kol, .018, 2, 1)
    s.kapi = zs
def kaput(s, zb=None, fx=.80, bagaj=True, zd=None):
    """Kaput ve bagaj aralıkları."""
    m, C = s.m, s.C; zb = zb if zb is not None else s.zon-.13; z0 = C["z0"]+.02; X = lambda z: s.yanlar(z)[-1][0]*fx; hat(m, s.ust, [(X(z)*q, z) for z, q in zip(np.linspace(z0, zb-.05, 9), [1]*8+[.97])]+[(X(zb)*q, zb) for q in (.90, .6, .3, 0)])
    if bagaj: z1 = C["z1"]-.05; zd = zd if zd is not None else s.zar+.03; hat(m, s.ust, [(X(z)*.98, z) for z in np.linspace(z1, zd, 6)])
def depo(s, z, y, sag=True): hat(s.m, s.yan, [(z+.075*math.cos(a), y+.075*math.sin(a)) for a in np.linspace(0, 2*math.pi, 11)], .008, ayna=False)
def silecek(s):
    m, C = s.m, s.C; z0 = C["z0"]; f = lambda x, k: s.cam_on(x, k)
    for x0, x1 in ((.42, -.12), (-.04, -.52)): m.tube([s.cam_on(x0, .03), s.cam_on((x0+x1)/2, .13), s.cam_on(x1, .10)], .008, SYH, 4)
def cam_on(s, x, k, h=.014):
    """Ön camın üstündeki nokta (k: 0 dip … 1 tavan)."""
    i = [n for n, z in enumerate(s.GZ) if z >= s.C["t0"]-.001]; u = k*(len(i)-1); a = min(len(i)-2, int(u)); g = [np.array(s.G[i[a]]), np.array(s.G[i[a+1]])]; ro = g[0]+(g[1]-g[0])*(u-a); X = ro[4:, 0][::-1]; p = np.array([np.interp(abs(x), X, ro[4:, c][::-1]) for c in range(3)]); p[0] = x; return p+np.array([0, h*.7, h*.7])
Sac.cam_on = cam_on
def aynalar(s, z=None, col=B, genis=.13):
    """Kapıya bağlı gerçek dikiz aynası."""
    m = s.m; z = z if z is not None else s.camlar[-1][1]-.07; x, y = s.yanlar(z)[-1]; x -= .02; y += .055
    def f(m):
        m.prism([(z+.03, y-.05), (z-.03, y-.05), (z-.03, y-.02), (z+.03, y-.02)], .11, SIYAH, "x", x-.02, .004)
        G = [[(x+.055+u*genis, y+.015+b*(.058-.012*abs(2*u-1)**3), z+.035*(1-(2*u-1)**2)*k-.03+a) for a, b, k in ((0, -.8, 0), (.055, -.75, 1), (.075, 0, 1), (.055, .85, 1), (0, 1., 0))] for u in np.linspace(0, 1, 5)]
        m.yuzey(G, col, ters=False, kapak=(col, col)); m.yuzey([[g[0], g[-1]] for g in G], r("#5E6B78", METAL), ters=False)
    iki(m, f)

# ------------------------------------------------------------------ ön yüz
def agiz(s, Q, tur="yatay", n=4, cer=KRB, col=KRB, ayna=False, f=None, kal=.016):
    """Izgara ya da hava girişi: koyu boşluk, çıtalar ve çerçeve. Q ön yüzde (x, y) dört köşe: sol alt, sağ alt, sağ üst, sol üst."""
    m = s.m; f = f or s.on; g = lambda u, v: tuple((Q[0][k]*(1-u)+Q[1][k]*u)*(1-v)+(Q[3][k]*(1-u)+Q[2][k]*u)*v for k in (0, 1)); yama(m, f, Q, SYH, .003, 8, 2, ayna=ayna)
    if tur == "yatay": [hat(m, f, [g(u, (i+.5)/n) for u in np.linspace(.01, .99, 9)], .012, col, .010, ayna) for i in range(n)]
    elif tur == "dikey": [hat(m, f, [g((i+.5)/n, v) for v in (.03, .5, .97)], .020, col, .012, ayna) for i in range(n)]
    elif tur == "petek":
        for i in range(-3, n+3):
            for sg in (1, -1):
                L = [(i/n+sg*v*.30, v) for v in (0, .5, 1)]; L = [(u, v) for u, v in L if 0 <= u <= 1]
                if len(L) > 1: hat(m, f, [g(*q) for q in L], .007, col, .008, ayna)
    if cer: cerceve(m, f, Q, kal, .014, cer, 7, ayna)
def far(s, tur="ince", y=.60, x0=.50, x1=.88, h=.10, eg=.03, col=FAR):
    """Farlar: koyu cam yuva, içinde projektörler ve gündüz çizgisi. Ön yüz köşesine sarılır."""
    m, f = s.m, s.on; sar = lambda x, y: s.on(x, y); Xm = s.xon(y)*.985; x1 = min(x1, Xm); Y = lambda x, k: y+eg*(x-x0)/(x1-x0)+h*(k-.5)*(1.-.25*(x1-x)/(x1-x0)); q = lambda a, b, k0, k1: [(x0+(x1-x0)*a, Y(x0+(x1-x0)*a, k0)), (x0+(x1-x0)*b, Y(x0+(x1-x0)*b, k0)), (x0+(x1-x0)*b, Y(x0+(x1-x0)*b, k1)), (x0+(x1-x0)*a, Y(x0+(x1-x0)*a, k1))]
    if tur == "yuvarlak":
        rr = h/2; xc = (x0+x1)/2; p = s.on(xc, y); z = p[2]
        def g(m):
            m.lathe([(-.10, rr*1.10), (.008, rr*1.12), (.016, rr*1.02), (.006, rr*.96)], [B, KROM, KROM], xc, y, z+.02, 18, "z", capcol=r("#5A6470", METAL))
            with m.part("lamp_head"): m.lathe([(0, rr*.80), (.012, rr*.55)], [col], xc, y, z+.028, 16, "z", capcol=col)
        iki(m, g); return
    yama(m, f, q(0, 1, 0, 1), r("#0E1116", CAM) if False else SIYAH, .004, 6, 2); cerceve(m, f, q(0, 1, 0, 1), .008, .006, r("#2A2E34", METAL), 4, True)
    with m.part("lamp_head"):
        if tur == "ince": yama(m, f, q(.04, .97, .70, .92), col, .008, 6, 1); [yama(m, f, q(a, a+.16, .16, .52), col, .008, 2, 1) for a in (.30, .58)]
        if tur == "L": yama(m, f, q(.04, .96, .08, .26), col, .008, 6, 1); yama(m, f, q(.86, .96, .26, .90), col, .008, 1, 2); yama(m, f, q(.34, .58, .44, .84), col, .008, 2, 1)
        if tur == "kare": yama(m, f, q(.10, .46, .16, .84), col, .008, 2, 2); yama(m, f, q(.54, .90, .16, .84), col, .008, 2, 2)
        if tur == "uc": [yama(m, f, q(a, a+.20, .14, .86), col, .008, 2, 2) for a in (.08, .39, .70)]
        if tur == "cizgi": yama(m, f, q(.02, .98, .30, .66), col, .008, 6, 1)
def farlar_ust(s, tur="oval", z=1.86, x=.66, h=.20, w=.16, col=FAR):
    """Çamurluk üstünde yatık far (spor araba)."""
    m, f = s.m, s.ust; yama(m, f, [(x-w*.5, z+h*.55), (x+w*.52, z+h*.10), (x+w*.44, z-h*.62), (x-w*.30, z-h*.10)], SIYAH, .005, 4, 4)
    with m.part("lamp_head"): yama(m, f, [(x-w*.34, z+h*.38), (x+w*.38, z+h*.04), (x+w*.36, z-h*.08), (x-w*.32, z+h*.22)], col, .009, 4, 1); yama(m, f, [(x-w*.04, z+h*.06), (x+w*.22, z-h*.08), (x+w*.20, z-h*.28), (x-w*.02, z-h*.14)], col, .009, 2, 2)
def dudak(s, cik=.03, w=.97, col=KRB, kanatcik=False, y=None):
    """Ön dudak (splitter)."""
    m = s.m; y = y if y is not None else s.altf(s.zon)-.022; W = s.Wo*w; X = np.linspace(W, -W, 13); zz = lambda x: s.on(x, .30)[2]; m.yuzey([[(x, y, zz(x)-.30), (x, y, zz(x)+cik), (x, y+.022, zz(x)+cik-.004), (x, y+.026, zz(x)-.05)] for x in X], col, ters=True, kapak=(col, col))
    if kanatcik: iki(m, lambda m: [m.prism([(W-.02, zz(W)+.02), (W+.075, zz(W)-.10), (W+.075, zz(W)-.22), (W-.01, zz(W)-.20)], .010, col, "y", yy, .002) for yy in (y+.12, y+.22)])
def rozet(s, f, x, y, rr=.034):
    """Oyunun işareti: fren diski."""
    m = s.m; p = f(x, y); n = dis_(p, norm(f, x, y)); u = np.array([1., 0, 0]); v = np.cross(n, u); v /= np.linalg.norm(v); h = lambda q, a, t: tuple(p+n*t+(u*math.cos(a)+v*math.sin(a))*q); A = np.linspace(0, 2*math.pi, 15); G = [[h(rr, a, -.004), h(rr, a, .008), h(rr*.52, a, .008), h(rr*.45, a, .004)] for a in A]
    ters = np.dot(np.cross(np.array(G[1][1])-np.array(G[0][1]), np.array(G[0][2])-np.array(G[0][1])), n) > 0; m.yuzey(G, KROM, ters=ters); m.yelpaze([h(rr*.46, a, .005) for a in A[:-1]], SIYAH, ters=ters)

# ------------------------------------------------------------------ arka yüz
def enerji(s, y, w, h=.026, n=9, x0=.0, t=.010, kasa=True):
    """Arka ışık çizgisi: ortadan uçlara enerjiyle dolar, frende parlar. Bütün arabaların ortak işareti."""
    m, f = s.m, s.arka
    if kasa: yama(m, f, [(-w-.012, y-h*.95), (w+.012, y-h*.95), (w+.012, y+h*.95), (-w-.012, y+h*.95)], SIYAH, .004, 12, 1, ayna=False)
    d = (w-x0)/n
    with m.part("lamp_tail"):
        for i in range(n): a, b = x0+d*(i+.05), x0+d*(i+.95); yama(m, f, [(a, y-h/2), (b, y-h/2), (b, y+h/2), (a, y+h/2)], r("#%02X1410" % int(20+215*(i+.5)/n), ENERJI), t, 1, 1)
def stop(s, tur="ince", y=.70, x0=.50, x1=.90, h=.09, eg=0., cer=SIYAH):
    """Stop lambaları: koyu cam yuva ve içindeki kırmızı ışıklar."""
    m, f = s.m, s.arka; x1 = min(x1, s.xar(y)*.985); w = x1-x0; q = lambda a, b, k0, k1: [(x0+w*a, y+eg*a+h*(k0-.5)), (x0+w*b, y+eg*b+h*(k0-.5)), (x0+w*b, y+eg*b+h*(k1-.5)), (x0+w*a, y+eg*a+h*(k1-.5))]; K = KIRMIZI
    if tur == "yuvarlak":
        for i in (0, 1):
            xc = x0+w*(.22+.56*i); rr = h*.5; z = s.arka(xc, y)[2]
            def g(m):
                m.lathe([(-.06, rr*1.16), (.012, rr*1.16), (.018, rr*1.02), (.006, rr*.98)], [cer, KROM, SIYAH], xc, y, z-.002, 18, "z", capcol=SIYAH) if False else m.yuzey([[(xc+b*math.cos(a), y+b*math.sin(a), z-t) for t, b in ((-.05, rr*1.14), (.010, rr*1.14), (.014, rr*1.02), (.006, rr*.96))] for a in np.linspace(0, 2*math.pi, 19)], SIYAH, ters=True)
                with m.part("lamp_tail"): m.yuzey([[(xc+b*math.cos(a), y+b*math.sin(a), z-t) for t, b in ((.006, rr*.97), (.010, rr*.62), (.007, rr*.60))] for a in np.linspace(0, 2*math.pi, 19)], K, ters=True)
                m.yelpaze([(xc+rr*.60*math.cos(a), y+rr*.60*math.sin(a), z-.007) for a in np.linspace(0, 2*math.pi, 16, endpoint=False)], r("#7A1512", DUZ), ters=False)
            iki(m, g)
        return
    yama(m, f, q(-.02, 1.0, -.06, 1.06), cer, .004, 6, 2); L = lambda *P: [yama(m, f, q(*p), K, .009, max(1, round((p[1]-p[0])*5)), 1) for p in P]
    with m.part("lamp_tail"):
        if tur == "ince": L((.03, .97, .30, .70))
        if tur == "cift": L((.03, .97, .10, .36), (.03, .97, .64, .90))
        if tur == "blok": L(*[(.03+i*.325, .03+i*.325+.27, .10, .90) for i in range(3)])
        if tur == "L": L((.03, .97, .68, .92), (.80, .97, .08, .68))
        if tur == "C": L((.03, .97, .78, .94), (.03, .97, .06, .22), (.84, .97, .22, .78))
        if tur == "dikey": L((.18, .82, .05, .33), (.18, .82, .37, .63), (.18, .82, .67, .95))
def plaka(s, y, w=.26, h=.058, ic=True):
    m, f = s.m, s.arka
    if ic: yama(m, f, [(-w-.06, y-h-.022), (w+.06, y-h-.022), (w+.03, y+h+.03), (-w-.03, y+h+.03)], SIYAH, .003, 6, 2, ayna=False)
    yama(m, f, [(-w, y-h), (w, y-h), (w, y+h), (-w, y+h)], r("#E9ECEF", DUZ), .012, 2, 1, ayna=False); yama(m, f, [(w-.035, y-h+.006), (w-.006, y-h+.006), (w-.006, y+h-.006), (w-.035, y+h-.006)], r("#1D4E9E", DUZ), .015, 1, 1, ayna=False)
    for i in range(6): a = -w+.06+i*.066+(.03 if i > 2 else 0); yama(m, f, [(a, y-h*.55), (a+.036, y-h*.55), (a+.036, y+h*.55), (a, y+h*.55)], r("#23262B", DUZ), .0145, 1, 1, ayna=False)
def difuzor(s, w=.60, n=4, h=.17, boy=.55, isik=False, col=KRB):
    """Arka tampon altında gerçek difüzör: yükselen taban ve birkaç dik kanat."""
    m = s.m; y = s.altf(s.zar); z = s.arka(0, y+.02)[2]; m.yuzey([[(x, y-.07+h*t**1.4, z+boy*(1-t)-.012) for x in np.linspace(w, -w, 3)] for t in np.linspace(1, 0, 5)], col, ters=False)
    for i in range(n): x = -w*.94+2*w*.94*i/(n-1); m.prism([(z+boy*.7, y-.072), (z+.05, y-.050), (z-.006, y-.012), (z-.012, y+h-.075), (z+boy*.45, y-.045)], .012, col, "x", x-.006)
    if isik:
        with m.part("lamp_tail"): m.box(.10, .035, .02, KIRMIZI, 0, y-.012, z-.028)
def uclar(s, tur="cift", x=.52, y=None, rr=.046, yassi=1., col=MTL):
    """Tampona gömülü egzoz uçları."""
    m = s.m; y = y if y is not None else s.altf(s.zar)+.035; P = {"tek": [0], "sol": [x], "cift": [-x, x], "dort": [-x-.062, -x+.062, x-.062, x+.062], "orta": [-.075, .075], "uclu": [-.11, 0, .11]}[tur]; n = 16
    for q in P:
        z = s.arka(q, y+.05)[2]-.02; m.yuzey([[(q+b*yassi*math.cos(a), y+b*math.sin(a), z+t) for t, b in ((.16, rr*.96), (0, rr), (-.006, rr*.92), (.005, rr*.82), (.10, rr*.78))] for a in np.linspace(0, 2*math.pi, n+1)], lambda i, j: SYH if j == 3 else col, ters=True); m.lathe([(0, rr*.79), (.004, rr*.79)], [SYH], q, y, z+.09, n, "z", capcol=SYH); m.bilgi["egzoz"].append([q, y, z-.02, rr])

# ------------------------------------------------------------------ kanatlar
def profil(c, aci, kal=.10):
    """Ters kanat profili (yere basar): (z, y) kapalı eğri; hücum kenarı +z."""
    P = [(.50, .0), (.44, .35), (.25, .52), (-.05, .46), (-.30, .28), (-.50, .06), (-.50, -.02), (-.25, -.10), (.05, -.40), (.32, -.42), (.46, -.22)]; a = math.radians(aci); return [((p*math.cos(a)-q*kal*math.sin(a))*c, (p*math.sin(a)*-1*-1*-1+q*kal*math.cos(a))*c) for p, q in P]
def dilim(m, y, z, w, c, aci, col, sark=0., kal=.10, ok=0., n=12):
    """Kanat dilimi: ortada sark kadar çukur, uçlarda ok kadar geriye kayık."""
    G = []; pr = profil(c, aci, kal)
    for x in np.linspace(w, -w, n+1): k = (x/w)**2; G.append([(x, y-sark*(1-k)+b, z-ok*k+a) for a, b in pr+pr[:1]])
    m.yuzey(G, col, ters=True, kapak=(col, col))
def gt_kanat(s, w=.78, y=None, z=None, c=.22, aci=-7, col=KRB, uc=KRB, ayak="kugu", ax=.36, sark=0., plaka_h=.17, ikinci=False, kal=.085, uc_serit=B2, fren=30):
    """Gerçek yarış kanadı: ince profil, dar yan plakalar, kaputa bağlı metal ayaklar. Frende yalnız profil döner (plakalar ve ayaklar yerinde kalır)."""
    m = s.m; z = z if z is not None else s.zar+.16; y = y if y is not None else s.tepe-.03; m.bilgi["kanat"] = [y, z, fren, .0]
    with m.kemik(K_KANAT):
        dilim(m, y, z, w-.010, c, aci, col, sark, kal)
        if ikinci: dilim(m, y+c*.17, z-c*.56, w-.010, c*.36, aci-22, col, sark, kal)
    a = c*.56; b = -c*(.86 if ikinci else .58)
    def plk(m):
        m.prism([(z+a, y-.004), (z+a*.86, y-plaka_h*.55), (z+b*.82, y-plaka_h*.55), (z+b, y-plaka_h*.38), (z+b, y+plaka_h*(.55 if ikinci else .30)), (z+a*.40, y+plaka_h*(.38 if ikinci else .26)), (z+a*.86, y+plaka_h*.12)], .007, uc, "x", w-.005, .002)
        if uc_serit: m.prism([(z+b, y-plaka_h*.38), (z+b, y-plaka_h*.18), (z+a*.92, y-plaka_h*.18), (z+a*.88, y-plaka_h*.45), (z+b*.86, y-plaka_h*.45)], .009, uc_serit, "x", w-.0065, .001)
    iki(m, plk); taban_z = min(max(z+(.05 if ayak == "dik" else .16), s.zar+.09), s.C["z1"]-.10) if s.C["z1"]-.10 > s.zar+.10 else z+.12; d = lambda q: s.ust(ax, q)[1]-.012; yy = y-sark*(1-(ax/w)**2)
    if ayak == "kugu":      # kuğu boynu: kanadı üstten tutar
        zz = z+.02; K = [(taban_z+.10, d(taban_z+.10)), (taban_z-.03, d(taban_z-.03)), (zz+c*.62, yy-.02), (zz+c*.52, yy+.055), (zz+c*.10, yy+.072), (zz-c*.18, yy+.050), (zz-c*.18, yy+.022), (zz+c*.08, yy+.030)]; K = [K[0], K[1], (zz+c*.50, yy+.005), (zz+c*.36, yy+.034), (zz-c*.16, yy+.024), (zz-c*.16, yy+.046), (zz+c*.42, yy+.074), (zz+c*.72, yy+.030)]
        iki(m, lambda m: (m.prism(K, .014, KRB, "x", ax-.007, .002), m.box(.05, .010, .16, KRB, ax, d(taban_z+.035)+.004, taban_z+.035, .003)))
    elif ayak == "dik": iki(m, lambda m: (m.prism([(taban_z+.05, d(taban_z+.05)), (taban_z-.07, d(taban_z-.07)), (z-c*.14, yy-.010), (z+c*.20, yy-.010)], .012, KRB, "x", ax-.006, .002), m.box(.045, .010, .17, KRB, ax, d(taban_z)+.004, taban_z, .003)))
def ordek(s, h=.055, w=.88, boy=.20, col=B, ucu=KRB, fren=True):
    """Bagaj ucuna işlenmiş dudak (ördek kuyruğu); frende açılan ince aktif kapak onun üstündedir."""
    m = s.m; W = s.Wa*w; X = np.linspace(W, -W, 15); G = []
    for x in X: k = 1-(abs(x)/W)**5*.7; a = s.ust(x, s.zar+boy); b = s.arka(x, s.omuzf(s.zar)-.01); yk = max(s.ust(x, s.zar+.01)[1], b[1])+h*k; G.append([tuple(a+(0, .001, 0)), (x, a[1]+(yk-a[1])*.42, b[2]+boy*.42), (x, yk, b[2]-.012), (x, yk-.012, b[2]-.016), (x, b[1]-.02, b[2]+.004)])
    m.yuzey(G, lambda i, j: ucu if j == 2 else col, ters=True, kapak=(col, col))
    if fren: s.kapakcik(w*.72, h)
def kapakcik(s, w=.6, h=0., c=.17, aci=24, kalk=.075, col=B, z=None, y=None):
    """Bagajla bir düzlemde duran aktif kanat: frende yükselir ve yatar."""
    m = s.m; W = s.Wa*w; z = z if z is not None else s.zar+.045+c*.5; X = np.linspace(W, -W, 9); f = lambda x, q: (y if y is not None else s.ust(x, q)[1]+h*ss(s.zar+.24, s.zar+.02, q))+.006; m.bilgi["kanat"] = [f(0, z)+.004, z, aci, kalk]
    with m.kemik(K_KANAT): m.yuzey([[(x, f(x, z+c/2)-.004, z+c/2), (x, f(x, z+c*.2)+.008, z+c*.2), (x, f(x, z-c*.3)+.008, z-c*.3), (x, f(x, z-c/2)+.004, z-c/2), (x, f(x, z-c/2)-.012, z-c/2), (x, f(x, z)-.014, z), (x, f(x, z+c/2)-.004, z+c/2)] for x in X], lambda i, j: col if j < 3 else KRB, ters=True, kapak=(KRB, KRB))
    hat(m, s.ust, [(q*W*1.02, z+c/2+.008) for q in np.linspace(0, 1, 4)], .012, SIYAH, .004+h*.1)
Sac.kapakcik = kapakcik
def cati_kanat(s, c=.24, w=.98, dus=.02, col=B, ucu=KRB, z=None, fren=16):
    """Hatchback ve station: tavanın arkasını uzatan spoyler; arka dudağı frende açılır."""
    m, C = s.m, s.C; z = z if z is not None else C["t1"]+.03; t = C["tw"]*w; X = np.linspace(t, -t, 13); y = lambda x: s.tavan_nokta(x*C["tw"]/t*.96, z)[1]+.004; G = [[(x, y(x), z), (x, y(x)-dus*.4, z-c*.5), (x, y(x)-dus-.004, z-c*(1-.10*(x/t)**2)), (x, y(x)-dus-.022, z-c*(1-.10*(x/t)**2)+.004), (x, y(x)-dus-.034, z-c*.35), (x, y(x)-.03, z)] for x in X]
    m.yuzey(G, lambda i, j: col if j < 2 else SIYAH, ters=True, kapak=(col, col)); iki(m, lambda m: m.prism([(z-.02, y(t)-.012), (z-c*.86, y(t)-dus-.02), (z-c*.70, y(t)-.15), (z-.04, y(t)-.16)], .020, SIYAH, "x", t-.018, .004)); yk = y(0)-dus; zk = z-c*.80; m.bilgi["kanat"] = [yk-.006, zk+.06, fren+14, .02]
    with m.kemik(K_KANAT): m.yuzey([[(x, y(x)-dus*.86+.005, zk+.075), (x, y(x)-dus+.013, zk+.02), (x, y(x)-dus+.012, zk-.075), (x, y(x)-dus-.004, zk-.078), (x, y(x)-dus*.86-.004, zk+.075), (x, y(x)-dus*.86+.005, zk+.075)] for x in np.linspace(t*.94, -t*.94, 11)], ucu, ters=True, kapak=(ucu, ucu))

# ------------------------------------------------------------------ donanım: yarış, kar, çöl, dağ, iş arabaları
RAKAM = {"0": [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)]], "1": [[(.2, 1.6), (.6, 2), (.6, 0)]], "2": [[(0, 2), (1, 2), (1, 1), (0, 1), (0, 0), (1, 0)]], "3": [[(0, 2), (1, 2), (1, 0), (0, 0)], [(.2, 1), (1, 1)]], "4": [[(0, 2), (0, .9), (1, .9)], [(1, 2), (1, 0)]],
    "5": [[(1, 2), (0, 2), (0, 1.1), (1, 1.1), (1, 0), (0, 0)]], "6": [[(1, 2), (0, 2), (0, 0), (1, 0), (1, 1), (0, 1)]], "7": [[(0, 2), (1, 2), (.4, 0)]], "8": [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)], [(0, 1), (1, 1)]], "9": [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 1), (1, 1)]]}
def numara(s, n, z=None, y=None, h=.13, zemin=r("#F4F5F7", DUZ), col=SIYAH, kaput_=False):
    """Kapıda yarış numarası (iki yanda da düz okunur), istenirse kaputta da."""
    m = s.m; z = z if z is not None else s.C["z0"]-.64; y = y if y is not None else s.altf(z)+.10+(s.omuzf(z)-s.altf(z)-.10)*.50; n = str(n); w = h*.52*len(n)+h*.22*(len(n)-1)
    for sx in (1, -1):
        with m.at(k=(sx, 1, 1)):
            yama(m, s.yan, [(z-w/2-h*.45, y-h*.85), (z+w/2+h*.45, y-h*.85), (z+w/2+h*.45, y+h*.85), (z-w/2-h*.45, y+h*.85)], zemin, .006, 6, 8, ayna=False)
            for i, c in enumerate(n):
                a = -w/2+i*h*.74
                for P in RAKAM[c]: hat(m, s.yan, [(z-sx*-1*(a+px*h*.52)*-1 if False else z-sx*(a+px*h*.52), y-h/2+py*h/2) for px, py in arac(P, 5)], h*.17, col, .010, ayna=False)
def lamba_sirasi(s, y=None, x=(.22, .52), h=.085, kasa=KRB):
    """Ralli ek farları: burunda yuvarlak projektörler."""
    y = y if y is not None else s.omuzf(s.zon)+.045; lambalar(s.m, [(sx*q, y, s.on(q, y-.05)[2]+.045) for q in x for sx in (1, -1)], h, kasa); iki(s.m, lambda m: m.tube([(x[0]-.1, y-h*.8, s.on(x[0], y-.05)[2]-.02), (x[-1]+.04, y-h*.8, s.on(x[-1], y-.05)[2]-.02)], .014, SYH, 5))
def tavan_isik(s, n=6, w=.46, z=None, ince=False):
    """Tavanda ışık barı."""
    m, C = s.m, s.C; z = z if z is not None else C["t0"]-.10; y = s.tavan_nokta(0, z)[1]
    if ince:
        m.box(w*2, .050, .060, SYH, 0, y+.030, z, .012); iki(m, lambda m: m.box(.03, .05, .05, SYH, w*.86, y-.012, z))
        with m.part("lamp_head"): [m.box(w*2/n*.86, .030, .012, FAR, -w+w*2*(i+.5)/n, y+.040, z+.030) for i in range(n)]
    else: m.tube([(-w-.04, y+.02, z-.02), (w+.04, y+.02, z-.02)], .014, SYH, 5); lambalar(m, [(-w+2*w*i/(n-1), y+.085, z) for i in range(n)], .070, KRB)
def portbagaj(s, z0=None, z1=None, yuk=(), col=SYH, h=.065):
    """Tavan sepeti ve üstündeki yükler."""
    m, C = s.m, s.C; z0 = z0 if z0 is not None else C["t0"]-.12; z1 = z1 if z1 is not None else C["t1"]+.10; w = C["tw"]*.90; y = s.tavan_nokta(0, (z0+z1)/2)[1]+h*.6; m.tube([(-w, y+h*.7, z0), (w, y+h*.7, z0), (w, y+h*.7, z1), (-w, y+h*.7, z1)], .013, col, 5, closed=True); m.tube([(-w, y, z0), (w, y, z0), (w, y, z1), (-w, y, z1)], .012, col, 5, closed=True)
    n = 5; [m.box(w*2, .014, .030, col, 0, y-.007, z0+(z1-z0)*(i+.5)/n) for i in range(n)]
    for z in (z0, (z0+z1)/2, z1): iki(m, lambda m: m.tube([(w, y+h*.7, z), (w, y-h*.7, z)], .011, col, 5))
    for f in yuk: f(m, y+.012, z0, z1, w)
def valiz(x, dz, w, h, d, c): return lambda m, y, z0, z1, W_: (m.box(w, h, d, r(c, DUZ), x, y, z0+(z1-z0)*dz, .025), [m.box(w*1.012, h*1.02, .022, SYH, x, y, z0+(z1-z0)*dz+d*q, .003) for q in (-.28, .28)])
def bidon(x, dz, c="#B5281E"): return lambda m, y, z0, z1, W_: (m.box(.15, .30, .30, r(c, DUZ), x, y, z0+(z1-z0)*dz, .025), m.box(.05, .035, .16, r(c, DUZ), x, y+.30, z0+(z1-z0)*dz, .008), m.box(.155, .012, .20, r(shade(c, .8), DUZ), x, y+.15, z0+(z1-z0)*dz))
def stepne(x, dz, R=.32): return lambda m, y, z0, z1, W_: yedek(m, x, y+.12, z0+(z1-z0)*dz, R, .22)
def surf(x, c, c2, L=1.9, kat=0): return lambda m, y, z0, z1, W_: _surf(m, x, y+.03+kat*.075, (z0+z1)/2, L, c, c2)
def _surf(m, x, y, z, L, c, c2):
    Z = np.linspace(-1, 1, 13); en = lambda t: .235*(1-abs(t)**2.4)**.62; G = [[(x+en(t)*q, y+.030*(1-q*q)*(1 if u else -.6)+.05*max(0, t)**4, z+t*L/2) for q, u in ((1, 1), (.35, 1), (-.35, 1), (-1, 1), (-.35, 0), (.35, 0), (1, 0))] for t in Z*.995]; m.yuzey(G, lambda i, j: r(c2, DUZ) if j == 1 else r(c, DUZ), ters=False)
def kayak(m, y, z0, z1, W_):
    for i, c in enumerate(("#D8232A", "#F4F5F7", "#1D62B8")): z = (z0+z1)/2; x = -.28+.13*i; m.yuzey([[(x-.040, y+.02+.09*max(0, t)**5, z+t*.86), (x+.040, y+.02+.09*max(0, t)**5, z+t*.86), (x+.040, y+.032+.09*max(0, t)**5, z+t*.86), (x-.040, y+.032+.09*max(0, t)**5, z+t*.86), (x-.040, y+.02+.09*max(0, t)**5, z+t*.86)] for t in np.linspace(-1, 1, 9)], r(c, DUZ), ters=True)
def kutu(m, y, z0, z1, W_, c="#17191D"):
    z = (z0+z1)/2; L = (z0-z1)*.98; m.yuzey([[(.30*q*k, y+.02+.24*h*k**.5, z+t*L/2) for q, h in ((1, 0), (1.04, .45), (.90, .92), (.4, 1), (-.4, 1), (-.90, .92), (-1.04, .45), (-1, 0))] for t, k in ((-1, .70), (-.93, .94), (-.4, 1), (.3, .98), (.8, .80), (1, .45))], r(c, DUZ), ters=False, kapak=(r(c, DUZ), r(c, DUZ)))
def snorkel(s, yan_=-1):
    m, C = s.m, s.C; z = C["z0"]; x, y = s.yanlar(z+.12)[-1]; P = [(yan_*(x-.01), y-.02, z+.22), (yan_*(x+.02), y+.05, z+.08), (yan_*(C["tw"]+.075), C["y"]-.02, C["t0"]+.02), (yan_*(C["tw"]+.070), C["y"]+.09, C["t0"]-.02)]; m.tube(P, .034, SYH, 8); m.box(.09, .11, .10, SYH, yan_*(C["tw"]+.070), C["y"]+.07, C["t0"]+.01, .02)
def on_boru(s, y=None, w=.62, col=SYH, h=.30):
    """Ön koruma borusu ve karter levhası."""
    m = s.m; y = y if y is not None else s.altf(s.zon)+.02; z = s.on(0, y+.1)[2]+.055; m.tube([(-w, y, z-.14), (-w*.86, y, z), (w*.86, y, z), (w, y, z-.14)], .028, col, 7); m.tube([(-w*.55, y, z), (-w*.42, y+h, z-.02), (w*.42, y+h, z-.02), (w*.55, y, z)], .026, col, 7); cekme(m, w*.62, y-.01, z); cekme(m, -w*.62, y-.01, z)
def arka_boru(s, col=SYH, w=.66): m = s.m; y = s.altf(s.zar)+.06; z = s.arka(0, y+.05)[2]-.06; m.tube([(-w, y, z+.12), (-w*.9, y, z), (w*.9, y, z), (w, y, z+.12)], .030, col, 7); m.box(.14, .05, .10, SYH, 0, y-.04, z+.02, .01)
def kafes(s, col=SYH, rr=.020):
    """Kabin içi emniyet kafesi."""
    m, C = s.m, s.C; z = min(s.koltuk[1]-.46, -.45); y = s.yray(z)-.05 if not C.get("acik") else s.koltuk[0]+.92; w = C["tw"]-.05; b = s.bel(z)[0]*.86; m.tube([(b, .42, z), (b*.98, s.bel(z)[1], z), (w, y, z), (-w, y, z), (-b*.98, s.bel(z)[1], z), (-b, .42, z)], rr, col, 6); m.tube([(w, y-.02, z), (-b*.8, .50, z-.02)], rr*.9, col, 5)
    if C["z1"] < z-.4 or C.get("acik"): iki(m, lambda m: m.tube([(w*.9, y-.04, z), (b*.8, s.bel(z-.55)[1]-.10, z-.60)], rr*.9, col, 5))
def boynuz(s, z=None, h=.44, w=.23, col=SYH, x=None):
    """Üstü açık arabada koltuk arkası takla kemerleri."""
    m = s.m; ky, kz, kx = s.koltuk; z = z if z is not None else kz-.46; y = s.bel(z)[1]-.04
    for q in ((kx, -kx) if kx else (0,)): m.tube([(q+w, y-.05, z), (q+w*.94, y+h*.72, z-.02), (q+w*.62, y+h, z-.03), (q-w*.62, y+h, z-.03), (q-w*.94, y+h*.72, z-.02), (q-w, y-.05, z)], .024, col, 7)
def kaput_yarik(s, z0, z1, n=3, x0=.16, x1=.40, eg=.05): d = (z1-z0)/n; [yama(s.m, s.ust, [(x0, z0+d*i), (x1, z0+d*i-eg), (x1, z0+d*(i+.55)-eg), (x0, z0+d*(i+.55))], SYH, .005, 3, 1) for i in range(n)]
def yan_yarik(s, z=None, n=2, h=.17, col=SYH, y=None):
    """Ön çamurluğun arkasında hava çıkışı."""
    z = z if z is not None else s.zf-s.R-.09; y = y if y is not None else .56; [yama(s.m, s.yan, [(z-i*.055, y-h/2), (z-i*.055-.028, y-h/2), (z-i*.055-.048, y+h/2), (z-i*.055-.020, y+h/2)], col, .005, 1, 3) for i in range(n)]
def yan_agiz(s, z=None, w=.30, h=.24, y=None, cer=None):
    """Ortadan motorlu arabada arka tekerin önündeki hava girişi."""
    z = z if z is not None else s.zr+s.R+.07; y = y if y is not None else .62; Q = [(z, y-h*.52), (z+w*.50, y-h*.40), (z+w, y+h*.40), (z+.03, y+h*.52)]; yama(s.m, s.yan, Q, SYH, .008, 6, 8); cerceve(s.m, s.yan, Q, .016, .014, cer or KRB, 4, True)
def panjur(s, n=5, col=SYH, x=None):
    """Arka camın üstünde panjur."""
    m, C = s.m, s.C; z0, z1 = C["t1"]-.06, C["z1"]+.06; w = C["tw"]*.84
    for i in range(n): z = z0+(z1-z0)*(i+.5)/n; k = (i+.5)/n; ww = w+(s.bel(C["z1"])[0]*.80-w)*k; y = s.yray(z)+C["tac"]*.8+.010; m.yuzey([[(x, y+.018, z+(z1-z0)*-.40/n), (x, y+.006, z+(z1-z0)*.46/n), (x, y-.010, z+(z1-z0)*.46/n)] for x in np.linspace(ww, -ww, 5)], col, ters=True)
def motor_kapagi(s, z0, z1, n=5, w=.40, col=SYH): d = (z1-z0)/n; [yama(s.m, s.ust, [(-w, z0+d*i), (w, z0+d*i), (w, z0+d*(i+.55)), (-w, z0+d*(i+.55))], col, .006, 6, 1, ayna=False) for i in range(n)]
def tampon(s, on_=True, col=KROM, y=None, h=.075, cik=.045, w=.98):
    """Klasik arabada krom tampon."""
    m = s.m; f = s.on if on_ else s.arka; W = (s.Wo if on_ else s.Wa)*w; y = y if y is not None else (s.altf(s.zon if on_ else s.zar)+.17); sg = 1 if on_ else -1; X = np.linspace(W, -W, 15); zz = lambda x: f(x, y)[2]+sg*(cik); m.yuzey([[(x, y-h/2, zz(x)-sg*.05), (x, y-h*.32, zz(x)), (x, y+h*.32, zz(x)), (x, y+h/2, zz(x)-sg*.05)] for x in X], col, ters=not on_, kapak=(col, col))
def civata(s, f, P, col=MTL):
    for a, b in P: yama(s.m, f, [(a-.010, b-.010), (a+.010, b-.010), (a+.010, b+.010), (a-.010, b+.010)], col, .006, 1, 1)
def anten(s, z=None): m, C = s.m, s.C; z = z if z is not None else C["t1"]+.10; p = s.tavan_nokta(0, z); m.prism([(z+.09, p[1]-.004), (z-.07, p[1]-.004), (z-.06, p[1]+.050), (z-.03, p[1]+.054)], .022, SIYAH, "x", -.011, .003)
def cam_seridi(s, col, h=.13):
    """Ön camın üstünde renkli güneş bandı."""
    m = s.m; X = np.linspace(-1, 1, 9); w = s.C["tw"]*.90; m.yuzey([[tuple(s.cam_on(x*w, 1-k*h*2, .008)) for k in (0, .5, 1)] for x in X], col, ters=True)
def zincirlik(s, col=B2): paclik(s.m, s.S, col)
