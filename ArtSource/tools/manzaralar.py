"""Ufuk parçaları (bütün dünyalar): sırtlı dağ, sütun kaya. Metre; uzaktan görülür."""
import math
import numpy as np
from cevre import *
C = lambda k, t, lim=4000: M(k, t, "manzara", "solid", lim)
YESIL = (("#24401F", "#2C4B23", "#365727", "#42652C"), ("#75705F", "#857D69", "#686758"), ("#A39A86", "#958D7B", "#B3AA96"))
def _noise(seed):
    r = np.random.RandomState(seed); G = r.rand(64, 64)
    def f(x, y):
        i, j = int(math.floor(x)), int(math.floor(y)); u, v = x-i, y-j; u, v = u*u*(3-2*u), v*v*(3-2*v); g = lambda a, b: G[a % 64, b % 64]
        return (g(i, j)*(1-u)+g(i+1, j)*u)*(1-v)+(g(i, j+1)*(1-u)+g(i+1, j+1)*u)*v
    return f
def dag(key, title, seed, w, d, h, tepe, nx=66, nz=36, kaya=.74, renk=YESIL, lim=5200):
    """Sırtlı dağ kütlesi. renk = (etek, dik yüz, tepe) tonları; kaya eteğin bittiği eşik. tepe = [(x, z, yükseklik, yarıçap)] oranla."""
    m = M(key, title, "manzara", "solid", lim); f = _noise(seed); r = np.random.RandomState(seed+1); V = []
    for j in range(nz+1):
        for i in range(nx+1):
            u, v = i/nx, j/nz; ic = 0 < i < nx and 0 < j < nz
            if ic: u += r.uniform(-.34, .34)/nx; v += r.uniform(-.34, .34)/nz
            y = 0
            if ic:
                for a, b, q, s in tepe: e = math.hypot((u-a)/s*1.0, (v-b)/s*(d/w)*1.25); y = max(y, q*max(0, 1-e)**1.12)
                rg = 1-abs(2*f(u*6.5+3, v*5+9)-1); r2 = 1-abs(2*f(u*14+7, v*11+2)-1); r3 = f(u*31+5, v*24+8); w0 = min(1, min(u, 1-u, v, 1-v)/.17); w0 = w0*w0*(3-2*w0); y = h*y*(.50+.44*rg+.26*r2+.10*r3)*w0
            V.append(((u-.5)*w, y, (v-.5)*d))
    F, K = [], []; N = nx+1
    for j in range(nz):
        for i in range(nx):
            a, b, c, e = j*N+i, j*N+i+1, (j+1)*N+i, (j+1)*N+i+1
            for t in (((a, c, b), (b, c, e)) if (i+j) % 2 else ((a, c, e), (a, e, b))):
                q = [np.array(V[k]) for k in t]; n = np.cross(q[1]-q[0], q[2]-q[0]); n = n/(np.linalg.norm(n)+1e-9); y = sum(p[1] for p in q)/3/h; k = y*.75+(1-abs(n[1]))*.75*min(1, y/.30)+r.uniform(-.07, .07)
                F.append(t); K.append(renk[0][int(r.randint(len(renk[0])))] if k < kaya else renk[1][int(r.randint(len(renk[1])))] if k < kaya+.30 else renk[2][int(r.randint(len(renk[2])))])
    B = [i for i in range(nx)]+[j*N+nx for j in range(nz)]+[nz*N+i for i in range(nx, 0, -1)]+[j*N for j in range(nz, 0, -1)]; o = len(V); V.append((0, 0, 0))
    for k in range(len(B)): F.append((o, B[k], B[(k+1) % len(B)])); K.append(renk[0][0])
    m.add(V, F, K); return m
