"""Arazi parçaları (bütün dünyalar): yükseklik işlevinden kapalı kütle, katmanlı kaya, kumul, kemer, denge taşı."""
from manzaralar import *
from cevre import *
def arazi(m, f, w, d, nx, nz, renk, jit=.32, x=0, z=0):
    """f(x, z) → yükseklik; kenarlar sıfıra iner. renk(y, eğim 0 düz … 1 dik, x, z, R) → renk."""
    R = m.rnd; V, F, K = [], [], []; N = nx+1
    for j in range(nz+1):
        for i in range(nx+1):
            ic = 0 < i < nx and 0 < j < nz; a = (i/nx-.5)*w+(R.uniform(-jit, jit)*w/nx if ic else 0); b = (j/nz-.5)*d+(R.uniform(-jit, jit)*d/nz if ic else 0); V.append((x+a, max(0, f(a, b)) if ic else 0, z+b))
    for j in range(nz):
        for i in range(nx):
            a, b, c, e = j*N+i, j*N+i+1, (j+1)*N+i, (j+1)*N+i+1
            for t in (((a, c, b), (b, c, e)) if (i+j) % 2 else ((a, c, e), (a, e, b))):
                q = [np.array(V[k]) for k in t]; n = np.cross(q[1]-q[0], q[2]-q[0]); n = n/(np.linalg.norm(n)+1e-9); s = sum(q)/3; F.append(t); K.append(renk(s[1], 1-abs(n[1]), s[0]-x, s[2]-z, R))
    B = [i for i in range(nx)]+[j*N+nx for j in range(nz)]+[nz*N+i for i in range(nx, 0, -1)]+[j*N for j in range(nz, 0, -1)]; o = len(V); V.append((x, 0, z)); [F.append((o, B[k], B[(k+1) % len(B)])) or K.append(K[0]) for k in range(len(B))]; m.add(V, F, K)
KIZIL = ["#C9683C", "#B5552F", "#D98A52", "#A04A2C", "#E0A06A"]; KUM = ["#E6B870", "#DDAA5E", "#EDC687", "#D49C50"]
def _halka(R, rx, rz, n, y, k, jit): return [(rx*k*a*j, y, rz*k*b*j) for (a, b), j in zip([(math.cos(2*math.pi*(i+.5)/n), -math.sin(2*math.pi*(i+.5)/n)) for i in range(n)], jit)]
def katman(m, rx, rz, h, x=0, z=0, y=0, n=11, kat=6, cols=KIZIL, uc=.78, etek=0, jit=.12, ust=None):
    """Katman çizgili kaya masası / kule: sert katlar dışarı taşar. etek > 0 ise dibinde döküntü yamacı."""
    R = m.rnd; ph = R.uniform(0, 6.28); J = [R.uniform(1-jit, 1+jit)*(1+jit*.7*math.sin(3*2*math.pi*i/n+ph)) for i in range(n)]; P, C = [], []; y0 = 0
    if etek: P.append(_halka(R, rx, rz, n, 0, 1.0+etek, J)); y0 = h*.28
    dh = (h-y0)/kat; ys = [y0]+[y0+dh*(q+R.uniform(-.22, .22)) for q in range(1, kat)]+[h]; W = [[0]*n]+[[R.uniform(-.13, .13)*dh for _ in range(n)] for _ in range(kat-1)]+[[0]*n]
    hal = lambda q, k, dy=0: [(x_, y_+w+dy, z_) for (x_, y_, z_), w in zip(_halka(R, rx, rz, n, ys[q], k, J), W[q])]
    for q in range(kat): k = 1-(1-uc)*q/kat; k2 = 1-(1-uc)*(q+1)/kat; out = R.uniform(.03, .06) if q % 2 else 0; J = [j+R.uniform(-.03, .03) for j in J]; P += [hal(q, k+out), hal(q+1, k2+out*.6, -.001*h)]
    for i in range(len(P)-1): c = cols[(i//2) % len(cols)] if not etek or i else cols[0]; C.append([shade(c, R.uniform(.95, 1.05)) for _ in range(n)])
    with m.at(x, y, z): m.rings(P, C, capcol=ust or shade(cols[2], 1.08))
def kemer(m, W, H, t, d, cols=KIZIL, n=12, x=0, z=0, kalin=1.5):
    """Doğal kaya kemeri: ayaklarda kalın, tepede ince."""
    R = m.rnd; P = []; 
    for i in range(n+1):
        a = math.pi*i/n; k = kalin-(kalin-1)*math.sin(a)**1.5; ro, ri = 1.0, 0; cx, cy = -math.cos(a), math.sin(a); q = []
        for b, c in ngon(1, 7): q.append((x+cx*(W/2+b*t*k*.5*R.uniform(.88, 1.12)), max(0, cy*(H-t*.5)+b*t*k*.5*cy*R.uniform(.88, 1.12)-(0 if 0 < i < n else 0)), z+c*d*.5*k*R.uniform(.88, 1.12)))
        P.append(q)
    m.rings([p[::-1] for p in P], [[shade(cols[int(5.99*math.sin(math.pi*(i+.5)/n)+(.5 if j in (2, 3, 4) else 0)) % len(cols)], R.uniform(.95, 1.05)) for j in range(7)] for i in range(n)], capcol=cols[0])
def denge(m, r, h, x=0, z=0, cols=KIZIL):
    """İnce boyunlu denge taşı."""
    katman(m, r*.62, r*.55, h*.55, x, z, 0, 8, 4, cols, .55); m.blob(r, cols, x+r*.1, h*.55+r*.62, z, .14, 1, (1.15, .72, 1))
def kumul(m, w, d, h, x=0, z=0, y=0, cols=KUM, nx=12, nz=8):
    """Rüzgâr yönünde uzun yüzü, arkada dik yüzü olan kumul."""
    def f(a, b): u, v = a/w*2, b/d*2; c = .18+.35*math.cos(u*1.5); k = max(0, 1-u*u)**.8; s = max(0, 1-(c-v)/(1+c)) if v < c else max(0, 1-(v-c)/(1-c+.01)); s = s*s*(3-2*s); return h*k*s
    with m.at(x, y, z): arazi(m, f, w, d, nx, nz, lambda y, s, a, b, R: cols[2 if b < 0 and y > h*.3 else int(R.random()*len(cols))])
