"""Şehir'in gökdelenleri (yeni tarz): gerçek genişlik ve boy, her katta döşeme, her aksta kolon, geride cam, ton ton pencereler, dolu çatılar. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cevre import *
CAM = {"lac": ("#1B3554", "#27496F", "#5D8DB4", "#122540"), "mavi": ("#23517C", "#2F6596", "#79A9CC", "#173A5E"), "petrol": ("#1D4152", "#2A5A6E", "#6FA3B4", "#132F3D"), "duman": ("#25303C", "#344251", "#74889A", "#171F28")}
BEYAZ, KUM_, GRI, KOYU = "#EDEBE4", "#CDBB9C", "#AEB4B8", "#3B424B"
def camlar(m, W, n, y0, fl, fh, G, pay=.30, z=.02, h=None):
    """Farklı tonda pencereler: yatay ve düşey kısa gruplar (perde, yansıma, ışık)."""
    R = m.rnd; b = W/n; h = h or fh-.75
    for _ in range(int(n*fl*pay/2.2)):
        i, j, k = R.randrange(n), R.randrange(fl), R.choice((1, 1, 2, 3)); k = min(k, n-i); c = R.choice((G[1], G[1], G[2], G[3], G[3], G[2]))
        m.box(b*k-.34, h, .05, c, -W/2+b*(i+k/2), y0+j*fh+.6, z)
def cephe(m, w, d, y0, fl, tarz, G, kol, dos=None, fh=3.4, aks=2.4, pay=.30, x=0, z=0, kose=None):
    """Bir gövde bloğu. izgara: kolon + döşeme · kaburga: sık düşey · bant: yatay teras · perde: ince çizgili cam · balkon: konut."""
    H = fl*fh; dos = dos or kol; m.box(w-.7, H, d-.7, G[0], x, y0, z)
    with m.at(x, 0, z):
        if tarz in ("izgara", "bant", "balkon"):
            t, o = {"izgara": (.62, .0), "bant": (1.15, .5), "balkon": (.34, 1.2)}[tarz]
            for i in range(fl): m.box(w+o, t, d+o, dos, 0, y0+i*fh, 0)
        elif tarz == "perde":
            for i in range(fl): m.box(w-.5, .16 if i % 6 else .9, d-.5, dos if i % 6 == 0 else shade(G[1], 1.1), 0, y0+i*fh, 0)
        else:
            for i in range(fl): m.box(w-.45, .95, d-.45, G[3] if i % 8 else dos, 0, y0+i*fh, 0)
        for W, p in four(w, d):
            with m.at(p.get("x", 0), 0, p.get("z", 0), ry=p.get("ry", 0)):
                n = max(3, round(W/aks)); b = W/n; q = {"izgara": (.55, .55), "kaburga": (.26, .75), "perde": (.10, .34), "bant": (.30, .32), "balkon": (.5, .5)}[tarz]
                for i in range(1, n) if tarz != "bant" else range(2, n-1, 2): m.box(q[0], H, q[1], kol, -W/2+b*i, y0, -.02 if tarz != "perde" else -.2)
                if tarz in ("izgara", "balkon"): [m.box(.09, H, .16, shade(kol, .72), -W/2+b*(i+.5), y0, -.30) for i in range(n)]
                camlar(m, W-.7, n, y0, fl, fh, G, pay, -.33 if tarz != "perde" else -.32)
                if tarz == "balkon":
                    for i in range(1, fl):
                        for j in range(n):
                            if (i+j) % 2: m.box(b-.5, 1.0, .06, shade(G[2], 1.1), -W/2+b*(j+.5), y0+i*fh+.34, .58)
        k = kose or (1.1 if tarz in ("izgara", "balkon") else .5 if tarz != "perde" else .22)
        for sx in (-1, 1):
            for sz in (-1, 1): m.box(k, H, k, kol, sx*(w/2-k/2+(.12 if tarz != "perde" else -.22)), y0, sz*(d/2-k/2+(.12 if tarz != "perde" else -.22)), .06)
    return y0+H
def kaide(m, w, d, fl=2, tas="#C9BFAE", cam=CAM["lac"], sac=BEYAZ):
    """Zemin katları: vitrinler, sütunlar, saçak, giriş, saksılar, kaldırım."""
    H = fl*4.2; m.box(w+3, .18, d+3, "#B9B2A5"); m.box(w-.9, H, d-.9, cam[1], 0, .1, 0)
    for W, p in four(w, d):
        with m.at(**p):
            n = max(3, round(W/4.2)); b = W/n
            for i in range(n+1): m.box(.85, H, .85, tas, -W/2+.42+(W-.85)*i/n, .1, -.35, .06)
            for i in range(n): m.box(.1, H-.4, .1, KOYU, -W/2+b*(i+.5), .2, -.42); m.rnd.random() < .5 and m.box(b-1.1, 2.4, .05, m.rnd.choice(("#F2D79A", cam[2], "#E8C27A", cam[2])), -W/2+b*(i+.5), .5, -.44)
            m.box(W-.9, .22, 2.2, sac, 0, 3.9, .7, .05); m.box(W-.8, .7, .3, tas, 0, 4.12, -.25)
            for i in range(0, n, 2): m.box(1.8, .5, .6, "#8E8578", -W/2+b*(i+.5), .15, 1.0, .04); m.blob(.52, LEAF, -W/2+b*(i+.5)-.4, .85, 1.0, .14, 1); m.blob(.45, LEAF, -W/2+b*(i+.5)+.4, .82, 1.0, .14, 1)
    m.box(w+.5, .7, d+.5, sac, 0, H, 0, .08); return H+.7
def cati(m, w, d, y, kol=BEYAZ, ek="ac", x=0, z=0, h=1.5):
    """Parapetli çatı, asansör dairesi, klima sıraları, bacalar, soğutma kulesi, istenirse helikopter pisti ya da direk."""
    R = m.rnd
    with m.at(x, y, z):
        m.box(w+.3, .5, d+.3, kol, 0, 0, 0); m.box(w-.8, .12, d-.8, "#83868A", 0, .5, 0)
        for W, p in four(w, d):
            with m.at(**p): m.box(W+.25, h, .45, kol, 0, .3, -.1)
        a, b = w*.46, d*.42; m.box(a, 3.8, b, "#BFC3C5", -w*.12, .6, -d*.1, .05); m.box(a+.5, .35, b+.5, kol, -w*.12, 4.4, -d*.1, .05)
        for W, p in four(a, b):
            with m.at(p.get("x", 0)-w*.12, .6, p.get("z", 0)-d*.1, ry=p.get("ry", 0)): [m.box(W*.72, .14, .1, "#7D8488", 0, .7+.34*i, .02) for i in range(7)]
        for i in range(3): acunit(m, w*.32, .62, -d*.32+i*d*.17, 1.7)
        for i in range(4): vent(m, -w*.38+i*1.5, .6, d*.38, .9+.5*(i % 2), .22)
        for i in range(2): m.cyl(1.15, 1.9, "#D5D9DB", -w*.32+i*2.8, .6, d*.24, 10); m.cyl(.85, .12, DARK, -w*.32+i*2.8, 2.5, d*.24, 10)
        m.tube([(w*.05, .9, d*.3), (w*.30, .9, d*.3), (w*.30, .9, d*.05)], .16, STEEL, 5)
        if ek == "pist":
            m.cyl(w*.26, .5, "#6A7076", w*.14, 5.0, d*.08, 20); m.cyl(.5, 4.6, GRI, w*.14, .6, d*.08, 8); m.lathe([(0, w*.21), (.03, w*.21), (.03, w*.185), (0, w*.185)], "#F2C53A", w*.14, 5.5, d*.08, 20)
            for q in (-.95, .95): m.box(.45, .04, 3, WHITE, w*.14+q, 5.5, d*.08)
            m.box(1.9, .04, .45, WHITE, w*.14, 5.5, d*.08)
        if ek == "direk": m.cyl(.3, 5, GRI, -w*.12, 4.7, -d*.1, 8, r2=.2); m.cyl(.14, 11, WHITE, -w*.12, 9.7, -d*.1, 6, r2=.05); [m.box(1.6, .1, .1, STEEL, -w*.12, 6.2+i*1.3, -d*.1) for i in range(3)]; m.blob(.24, RED, -w*.12, 20.7, -d*.1, 0, 0); m.lathe([(-.2, .1), (0, .9), (.2, 1)], WHITE, -w*.12+.9, 6.4, -d*.1, 9, "x")
        if ek == "tabela":
            m.box(w*.62, 4.2, .5, KOYU, 0, 2.0, d/2-.5, .08); m.box(w*.57, 3.5, .1, "#C8412F", 0, 2.35, d/2-.24); [m.box(1.5, 2.1, .1, WHITE, -w*.17+i*2.3, 3.0, d/2-.16, .04) for i in range(4)]; [m.tube([(s*w*.24, .6, d/2-2.6), (s*w*.24, 4.4, d/2-.8)], .14, STEEL, 5) for s in (-1, 1)]
T_ = lambda k, t: M(k, t, "bina", "solid", 12000)
def tower_marina(): m = T_("tower_marina", "Marina kulesi"); y = kaide(m, 28, 24); y = cephe(m, 25, 21, y, 27, "izgara", CAM["lac"], BEYAZ); cati(m, 25, 21, y, ek="pist"); return m
def tower_navy():
    m = T_("tower_navy", "Lacivert kule"); y = kaide(m, 28, 28, tas=GRI, cam=CAM["duman"]); y = cephe(m, 25, 25, y, 24, "kaburga", CAM["lac"], "#C9D1D8", aks=1.7); m.box(26, 1.2, 26, "#C9D1D8", 0, y, 0, .1); y = cephe(m, 20, 20, y+1.2, 9, "kaburga", CAM["lac"], "#C9D1D8", aks=1.7); m.box(21, 1, 21, "#C9D1D8", 0, y, 0, .1); y = cephe(m, 14, 14, y+1, 4, "kaburga", CAM["lac"], "#C9D1D8", aks=1.7); cati(m, 14, 14, y, "#C9D1D8", "direk"); return m
def tower_bronze(): m = T_("tower_bronze", "Bronz cepheli kule"); y = kaide(m, 24, 22, tas="#A98A62", cam=CAM["duman"], sac="#D9C29A"); y = cephe(m, 21, 19, y, 17, "izgara", CAM["duman"], "#C4A274", "#D9BE93", aks=2.7); cati(m, 21, 19, y, "#D9BE93", "tabela"); watertank(m, 6.5, y+.6, -5.5, 1.7, 3, 1.4); return m
def tower_slab(): 
    m = T_("tower_slab", "Yatay bantlı kule"); y = kaide(m, 32, 18); y = cephe(m, 29, 15, y, 23, "bant", CAM["petrol"], BEYAZ, aks=2.4); m.box(30, .8, 16, BEYAZ, 0, y, 0, .1); cati(m, 29, 15, y+.6, BEYAZ, "ac")
    for s in (-1, 1): m.box(1.2, y-7, 12.6, "#D8D2C5", s*14.6, 8, 0, .1)
    return m
def tower_twin():
    m = T_("tower_twin", "Köprülü ikiz kule"); m.limit = 15000; y0 = kaide(m, 48, 24, cam=CAM["petrol"])
    for x, fl, e in ((-12.5, 26, "direk"), (12.5, 21, "ac")): y = cephe(m, 17, 17, y0, fl, "kaburga", CAM["mavi"], BEYAZ, aks=2.1, x=x); cati(m, 17, 17, y, BEYAZ, e, x)
    for k in (9, 17): y = y0+k*3.4; m.box(9, 3.4, 6, CAM["petrol"][1], 0, y+.4, 0); m.box(9, .7, 6.8, BEYAZ, 0, y-.3, 0, .05); m.box(9, .7, 6.8, BEYAZ, 0, y+3.6, 0, .05); [m.box(.2, 3.3, 6.2, BEYAZ, q, y+.4, 0) for q in (-3, -1, 1, 3)]
    return m
def tower_blue(): m = T_("tower_blue", "Mavi cam kule"); y = kaide(m, 26, 26, tas="#D7DADB", cam=CAM["mavi"]); y = cephe(m, 23, 23, y, 29, "perde", CAM["mavi"], "#A9C2D6", BEYAZ, aks=1.9, pay=.5); cati(m, 23, 23, y, BEYAZ, "pist"); return m
def tower_dark(): m = T_("tower_dark", "Koyu cam kule"); y = kaide(m, 26, 22, tas="#5B636C", cam=CAM["duman"], sac="#4A525B"); y = cephe(m, 23, 19, y, 26, "perde", CAM["duman"], "#5E6B78", "#4A525B", aks=2.1, pay=.45); m.box(16, 7, 12, "#39424C", 0, y, 0, .1); [m.box(.3, 7.4, 12.6, "#5E6B78", -7+i*2.0, y, 0) for i in range(8)]; cati(m, 16, 12, y+7, "#4A525B", "direk"); return m
def tower_garden():
    m = T_("tower_garden", "Teraslı konut kulesi"); m.limit = 15000; y = kaide(m, 26, 22, tas="#D9CDB6", cam=CAM["petrol"]); y = cephe(m, 22, 18, y, 18, "balkon", CAM["petrol"], "#E9E3D5", WHITE, aks=3.1)
    for i in range(3, 18, 4): [m.blob(.62, LEAF, q, 9.1+i*3.4+.8, s*9.35, .16, 1, (1.2, .8, .7)) for q in (-8, -2.6, 3.4, 8.4) for s in (-1, 1)]
    cati(m, 22, 18, y, WHITE, "ac"); [bush(m, .9, x=q, z=7, y=y+.6) for q in (-9, 1, 9)]; return m
def tower_step():
    m = T_("tower_step", "Kademeli kule"); y = kaide(m, 30, 26); w, d = 27, 23
    for i, fl in enumerate((10, 8, 6)): y = cephe(m, w, d, y, fl, "izgara", CAM["mavi"], "#E2DCCD", aks=2.7, x=-i*1.6); m.box(w+.6, .9, d+.6, "#E2DCCD", -i*1.6, y, 0, .08); i < 2 and [m.blob(.9, LEAF, w/2-i*1.6-1.6, y+1.4, q, .15, 1) for q in (-6, -2, 2, 6)]; y += .9; w -= 6; d -= 4.6
    cati(m, w+6, d+4.6, y-.3, "#E2DCCD", "tabela", x=-3.2); return m
def tower_needle():
    m = T_("tower_needle", "İnce konut kulesi"); y = kaide(m, 20, 20, tas=GRI); y = cephe(m, 16, 16, y, 34, "bant", CAM["lac"], "#D3DADF", "#D3DADF", aks=2.6); m.box(17, 1, 17, "#D3DADF", 0, y, 0, .1); m.box(11, 5, 11, CAM["lac"][1], 0, y+1, 0); [m.box(.3, 5.2, 11.5, "#D3DADF", -5+2*i, y+1, 0) for i in range(6)]; cati(m, 11, 11, y+6, "#D3DADF", "direk"); return m
def office_mid(): m = T_("office_mid", "Orta boy ofis"); y = kaide(m, 24, 18, 1); y = cephe(m, 22, 16, y, 8, "bant", CAM["mavi"], BEYAZ, aks=2.6); cati(m, 22, 16, y, BEYAZ, "ac"); return m
def office_grid(): m = T_("office_grid", "Izgara cepheli ofis"); y = kaide(m, 20, 18, 1, tas="#B98F67"); y = cephe(m, 18, 16, y, 10, "izgara", CAM["petrol"], "#D8C6A6", aks=2.5); cati(m, 18, 16, y, "#D8C6A6", "tabela"); return m
ALL = [tower_marina, tower_navy, tower_bronze, tower_slab, tower_twin, tower_blue, tower_dark, tower_garden, tower_step, tower_needle, office_mid, office_grid]
