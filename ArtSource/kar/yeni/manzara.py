"""Kar'ın ufku: karlı sıradağ, sivri zirve, buzul, çam yamaç, teleferik hattı, kayak kasabası, donmuş şelale, buz kemeri, gözlemevi, balon."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from manzaralar import *
from arazi import arazi
from kis import KAR, BUZ, upine
def _yere(m): m.T = [(o, c, np.c_[q[:, 0], np.maximum(q[:, 1], 0), q[:, 2]]) for o, c, q in m.T]; return m
KARLI = (("#E6EFF5", "#D3E0EA", "#F2F7FA", "#BFD0DE"), ("#6B7888", "#7C8999", "#5B6777", "#8E9AA8"), ("#F6FAFD", "#E9F1F6", "#DCE8F0"))
CAMLI = (("#31564F", "#274641", "#3C655A", "#E3EDF3", "#2C4E48"), ("#DCE7EF", "#C7D7E2", "#8E9AA8"), ("#F4F9FC", "#E6EFF5"))
def dag_karli(): return dag("dag_karli", "Karlı sıradağ", 23, 720, 260, 220, [(.14, .5, .56, .24), (.32, .5, .88, .30), (.52, .5, 1.0, .32), (.72, .5, .74, .26), (.88, .5, .5, .18)], 66, 32, .60, KARLI)
def dag_sivri(): return dag("dag_sivri", "Sivri zirve", 5, 420, 300, 330, [(.50, .5, 1.0, .40), (.26, .5, .42, .26), (.76, .5, .48, .26)], 54, 38, .52, KARLI)
def dag_buzul(): return dag("dag_buzul", "Buzullu dağ", 41, 640, 280, 170, [(.24, .5, .82, .34), (.50, .46, .62, .30), (.76, .5, 1.0, .34)], 62, 34, .66, (("#D9ECF6", "#BFE0F0", "#EAF4FA", "#A6D0E6"), ("#6B7888", "#7FB4D0", "#5B6777"), ("#F6FAFD", "#E9F1F6")))
def yamac_cam(): return dag("yamac_cam", "Çamlı karlı yamaç", 13, 520, 240, 120, [(.30, .5, .92, .38), (.60, .5, 1.0, .38), (.84, .5, .5, .24)], 58, 32, .70, CAMLI)
def buzul():
    m = C("buzul", "Buzul duvarı", 3200); R = m.rnd; n = 22; W = 210
    for i in range(n):
        x = -W/2+W*(i+.5)/n; h = 34+12*math.sin(i*.9)+R.uniform(-5, 5); w = W/n*1.06; z = 5*math.sin(i*1.3); d = 44
        P = lambda y, k, dz: [(x-w/2*k, y, z+dz), (x+w/2*k, y, z+dz+R.uniform(-1.5, 1.5)), (x+w/2, y, z-d), (x-w/2, y, z-d)]; m.rings([P(0, 1, 4), P(h*.45, 1, 1.5), P(h, .96, -2.5)], [R.choice(["#6FB6DA", "#5AA4CC", "#86C6E4"]), R.choice(["#A6D8EE", "#93CCE6", "#BFE6F6"])], capcol=KAR[0]); m.blob(w*.62, KAR, x, h, z-10, .08, 1, (1, .32, 1.6))
        if i % 2: m.rings([P(0, .10, 4.4), P(h*.8, .02, -.6)], "#2F7FA8")
    [m.blob(R.uniform(3, 7), BUZ, R.uniform(-W/2, W/2), .2, R.uniform(10, 22), .16, 0, (1.2, .8, 1), flat=0) for _ in range(18)]; return m
def teleferik_hat():
    m = C("teleferik_hat", "Teleferik hattı", 6500); D = [(-120, 0, 30), (-40, 18, 40), (40, 52, 42), (120, 96, 34)]
    R = m.rnd; nx, nz = 30, 12; ss = lambda t: (lambda t: t*t*(3-2*t))(max(0, min(1, t))); hx = lambda x: 1+max(0, x+134)/292*98
    yz = lambda x, z: hx(x)*(ss((92-z)/70) if z > 22 else 1 if z > -44 else ss((z+66)/22)); V, F, K = [], [], []
    for j in range(nz+1):
        for i in range(nx+1):
            x, z = -152+304*i/nx, 92-158*j/nz; ic = 0 < i < nx and 0 < j < nz; x += R.uniform(-3, 3)*ic; z += R.uniform(-3.5, 3.5)*ic; V.append((x, max(0, yz(x, z)+(R.uniform(-2.6, 2.6)*min(1, hx(x)/20) if ic and z > 24 else 0))*(0 < j < nz and i > 0), z))
    for j in range(nz):
        for i in range(nx):
            q = j*(nx+1)+i
            for t in ((q, q+1, q+nx+2), (q, q+nx+2, q+nx+1)): zc = sum(V[k][2] for k in t)/3; xc = sum(V[k][0] for k in t)/3; run = abs(zc-46-10*math.sin(xc*.05)) < 13; F.append(t); K.append(KAR[0] if run else R.choice(["#D3E0EA", "#BFD0DE", "#C9D8E4", "#E1EBF2"] if zc > 0 else KAR[:2]))
    W = nx+1; B = list(range(nx+1))+[j*W+nx for j in range(1, nz+1)]+[nz*W+i for i in range(nx-1, -1, -1)]+[j*W for j in range(nz-1, 0, -1)]; o = len(V); V.append((0, 0, 0)); V[nx:nx+1] = [V[nx]]
    top = [j*W+nx for j in range(nz+1)]; lo = {k: k for k in B}
    for k in top[1:-1]: lo[k] = len(V); V.append((V[k][0], 0, V[k][2]))
    for a, b in zip(top, top[1:]):
        for t in ((a, lo[a], lo[b]), (a, lo[b], b)):
            if len(set(t)) == 3: F.append(t); K.append("#8E9AA8")
    for a, b in zip(B, B[1:]+B[:1]): F.append((o, lo[b], lo[a])); K.append(KAR[1])
    m.add(V, F, K)
    for i in range(34): x = R.uniform(-90, 142); z = R.choice([R.uniform(20, 34), R.uniform(64, 78)])+10*math.sin(x*.05); upine(m, R.uniform(10, 16), R.uniform(2.8, 4), x, z, yz(x, z)-2.5)
    for i in range(6): x = R.uniform(0, 140); z = R.uniform(66, 74); m.blob(R.uniform(3, 6), ["#7C8999", "#6B7888", "#E9F1F6"], x, yz(x, z)-1, z, .2, 0, (1.3, .9, 1))
    for i in range(9): x = -110+27*i; z = 46+10*math.sin(x*.05)-13; m.box(.8, 4, .8, [RED, "#1C6FA6"][i % 2], x, yz(x, z)-.6, z)
    for x, y, h in D:
        m.cyl(1.5, h, "#8C979F", x, y, 0, 8, r2=.9); m.box(2.4, 1.6, 20, RED, x, y+h, 0, .2); [m.box(3.6, 1.2, 1.0, DARK, x, y+h+1.4, s*8.5) for s in (-1, 1)]
    T = [(x, y+h+2.2) for x, y, h in D]
    for s in (-1, 1):
        for (a, b), (c, d) in zip(T, T[1:]): m.tube([(a+(c-a)*t, b+(d-b)*t-5*math.sin(math.pi*t), s*8.5) for t in (0, .25, .5, .75, 1)], .22, DARK, 4)
        for i in range(8): u = (i+.3+.25*s)/8*3; k = min(2, int(u)); t = u-k; (a, b), (c, d) = T[k], T[k+1]; x, y = a+(c-a)*t, b+(d-b)*t-5*math.sin(math.pi*t); q = [RED, "#F2B91E", "#1C6FA6"][i % 3]; m.tube([(x, y, s*8.5), (x, y-4, s*8.5)], .2, STEEL, 4); m.box(4.6, 2.0, 4.0, q, x, y-8, s*8.5, .5); m.box(4.4, 2.4, 3.8, GLASSB, x, y-6, s*8.5, .2); m.box(4.6, .7, 4.0, q, x, y-3.8, s*8.5, .2)
    return m
def kayak_kasabasi():
    m = C("kayak_kasabasi", "Yamaçtaki kayak kasabası", 5200); R = m.rnd; m.rings([[(k*a*100, y, k*b*48) for a, b in [(math.cos(2*math.pi*i/16), -math.sin(2*math.pi*i/16)) for i in range(16)]] for y, k in ((0, 1), (10, .82), (18, .56), (23, .2))], [KAR[1], KAR[0], KAR[1]], capcol=KAR[0])
    for i in range(36):
        a, q = R.uniform(0, 6.28), R.uniform(.12, .82); x, z = 100*q*math.cos(a), 48*q*math.sin(a); y = max(0, 22*(1-q*.96))-3; w, d, h = R.uniform(9, 14), R.uniform(8, 12), R.uniform(7, 13); c = R.choice(["#A8703C", "#8A5A30", "#EFE4CE", "#B23A2C", "#C98F52", "#D9A03A"])
        m.box(w, h, d, c, x, y, z); m.prism([(x-w*.5, y+h-.1), (x+w*.5, y+h-.1), (x, y+h+w*.42)], d, c, "z", z-d/2); m.prism([(x-w*.62, y+h-1.0), (x, y+h+w*.42), (x+w*.62, y+h-1.0), (x+w*.62, y+h+.7), (x, y+h+w*.42+2.0), (x-w*.62, y+h+.7)], d*1.14, KAR[0], "z", z-d*.57); [m.box(1.5, 1.9, .2, "#F2C46A", x+s*w*.25, y+h*t, z+d/2+.05) for s in (-1, 1) for t in (.25, .62)]
    m.box(8, 40, 8, "#E9E2D2", 4, 14, -4); q = lambda k, y: [(4+a*k, y, -4+b*k) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; m.rings([q(5.4, 54), q(2.8, 60), q(.2, 78)], ["#3E6A5E", "#3E6A5E"]); m.lathe([(0, 2.6), (.4, 2.5)], WHITE, 4, 46, 0, 12, "z")
    for i in range(24): a = R.uniform(0, 6.28); upine(m, R.uniform(12, 19), R.uniform(3.4, 4.8), 92*math.cos(a), 43*math.sin(a), 1)
    return _yere(m)
def selale_dev():
    m = C("selale_dev", "Dev donmuş şelale", 3000); R = m.rnd; K = ("#6B7888", "#7C8999", "#5B6777")
    for x, w, h, z in ((-62, 60, 88, -8), (62, 64, 96, -6), (0, 90, 82, -26)): P = [(math.cos(a)*w/2*R.uniform(.9, 1.1), -math.sin(a)*22*R.uniform(.9, 1.1)) for a in [2*math.pi*i/11 for i in range(11)]]; m.rings([[(x+p*k, y+(R.uniform(-3, 3) if y else 0), z+q*k) for p, q in P] for y, k in ((0, 1.14), (h*.4, 1.0), (h*.75, .94), (h, .74))], [[R.choice(K) for _ in P] for _ in range(3)], capcol=KAR[0]); m.blob(w*.42, KAR, x, h-1, z, .08, 1, (1, .20, .5))
    for i in range(26): x = -29+58*i/25; h = R.uniform(46, 84); r = R.uniform(1.5, 2.8); m.tube([(x, 84, -6), (x+R.uniform(-.8, .8), 52, 2), (x, 84-h, 5+R.uniform(0, 3))], [r*.9, r*1.15, r*.2], [BUZ[0], BUZ[1], KAR[0], "#8FCBE6"][i % 4], 5)
    [m.blob(R.uniform(4, 8), BUZ if i % 2 else KAR, R.uniform(-34, 34), .3, R.uniform(8, 18), .14, 0, flat=0) for i in range(14)]; [upine(m, R.uniform(10, 16), R.uniform(3, 4.4), s*R.uniform(44, 90), R.uniform(14, 26)) for s in (-1, 1) for _ in range(7)]; return m
def buz_kemeri_dev():
    m = C("buz_kemeri_dev", "Doğal buz kemeri", 2200); n = 17; R = m.rnd; rg = []
    for i in range(n+1):
        a = math.pi*i/n; w = 13-5.5*math.sin(a); cx, cy = 48*math.cos(a), 52*math.sin(a); rg.append([(cx+w*math.cos(b)*math.cos(a)*R.uniform(.86, 1.14), max(0, cy+w*math.cos(b)*math.sin(a)*R.uniform(.86, 1.14)) if 0 < i < n else 0, w*1.2*math.sin(b)*R.uniform(.88, 1.12)) for b in [-2*math.pi*j/8 for j in range(8)]])
    m.rings(rg, [[BUZ[R.randrange(3)] for _ in range(8)] for _ in range(n)]); [m.blob(9-abs(x)*.10, KAR, x, 59-abs(x)**1.9*.021, 0, .08, 1, (1.4, .34, 1)) for x in (-24, -12, 0, 12, 24)]
    for i in range(12): x = -20+40*i/11; k = R.uniform(5, 14); y = 44.5-abs(x)**1.9*.030; m.cyl(.15, k, BUZ[0], x, y-k, R.uniform(-4, 4), 5, r2=1.1)
    [m.blob(R.uniform(5, 10), KAR if i % 2 else BUZ, s*R.uniform(40, 66), .2, R.uniform(-12, 14), .12, 1, (1.2, .7, 1), flat=0) for i in range(5) for s in (-1, 1)]; return m
def gozlemevi_tepe():
    m = C("gozlemevi_tepe", "Zirvedeki gözlemevi", 4200); R = m.rnd; q = lambda x, z: math.hypot(x/92, z/62); f = lambda x, z: 51*min(1, max(0, 1-q(x, z))**.8*1.55)*(1+.10*math.sin(x*.16+z*.1)*math.cos(z*.2)); kr = lambda y, s, x, z, R: R.choice(KAR[:2]) if s < .30+R.uniform(-.08, .08) or y > 50 else R.choice(["#6B7888", "#7C8999", "#5B6777"]); arazi(m, f, 184, 124, 26, 18, kr)
    m.cyl(11, 12, "#DDE2E6", -4, 50, 0, 16); m.lathe([(0, 12), (5, 11.4), (9, 8.6), (11.6, 4.6), (12.4, .3)], [WHITE, "#E3E9EE", WHITE, KAR[0]], -4, 62, 0, 16); m.box(3.2, 13, 1.2, "#24303C", -4, 62, 10.2); m.box(20, 8, 10, "#C98F52", 14, 50, 2); m.prism([(8, 57.8), (14, 62), (20, 57.8), (20, 59.4), (14, 63.8), (8, 59.4)], 12, KAR[0], "z", -4); [m.box(2.2, 2.4, .2, "#F2C46A", x, 52.5, 7.1) for x in (8, 12, 16, 20)]; m.cyl(.5, 22, RED, -20, 48, 0, 6, r2=.2)
    [upine(m, R.uniform(10, 16), R.uniform(3, 4.4), 76*math.cos(a), 50*math.sin(a), f(76*math.cos(a), 50*math.sin(a))-2) for a in [R.uniform(0, 6.28) for _ in range(30)]]; return m
def balon_kis():
    m = C("balon_kis", "Sıcak hava balonu", 1200); n = 16; L = [(4, .9), (7, 3.0), (11, 5.4), (15, 6.6), (19, 6.4), (22, 4.6), (23.6, 2.0), (24, .2)]; m.rings([[(r*math.cos(2*math.pi*i/n), y, -r*math.sin(2*math.pi*i/n)) for i in range(n)] for y, r in L], [[("#CE1620" if (i//2) % 2 else "#F4F5F7") if j not in (3,) else "#F2B91E" for i in range(n)] for j in range(len(L)-1)])
    m.box(2.0, 1.5, 2.0, "#9A6A3C", 0, 0, 0, .1); m.box(2.2, .2, 2.2, "#5B3A2A", 0, 1.5, 0, .05); [m.tube([(sx*.95, 1.6, sz*.95), (sx*.7, 4.2, sz*.7)], .05, DARK, 4) for sx in (-1, 1) for sz in (-1, 1)]; m.lathe([(0, .2), (.8, .35), (1.4, .05)], "#FFB040", 0, 2.4, 0, 6); return m
ALL = [dag_karli, dag_sivri, dag_buzul, yamac_cam, buzul, teleferik_hat, kayak_kasabasi, selale_dev, buz_kemeri_dev, gozlemevi_tepe, balon_kis]
