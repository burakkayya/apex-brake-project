"""Etap takımı: her dünyada bulunan yarış parçaları. Her dünya kendi rengi, sayısı, kaidesi ve ekran resmiyle üretir; biçim (tarz 0-3) da değişir. Yazı ve marka yok."""
from volkan import *
from halk import flagrow
def etap(pre, A, B, C, sayi=(2, 5, 8), tarz=0, kaide=None, resim=None, ad="", D=INK, beyaz=BEY, sapka=None):
    """A,B,C dünya renkleri; kaide(m,x,z) direk dibi; resim(m) ekran görüntüsü (z=0, 2.5x1.7, orta 0,0)."""
    S = lambda k, t, lim=1500, tough="topple": M(f"{k}_{pre}", t, "sokak", tough, lim); L = []; kaide = kaide or (lambda m, x, z: m.box(.5, .2, .5, CONC, x, 0, z, .04)); sapka = sapka or B
    def ekle(f): L.append(lambda: yere(f())); return f
    @ekle
    def bariyer():
        m = S("bariyer", f"{ad} çelik bariyer".strip().capitalize(), 700, "break"); [m.box(.12, .95, .14, CEL, x, 0, -.08) for x in (-3, -1, 1, 3)]
        if tarz % 2 == 0: [m.prism([(0, .42), (.07, .48), (.02, .56), (.02, .62), (.07, .70), (0, .76), (-.04, .76), (-.04, .42)], .9, A if i % 2 else beyaz, "x", -3.6+.9*i) for i in range(8)]
        else: [m.lathe([(-3.6, .07), (3.6, .07)], c, 0, y, .02, 8, "x") for y, c in ((.42, beyaz), (.66, A), (.90, beyaz))]
        return m
    @ekle
    def beton():
        m = S("beton", "Beton yol duvarı", 700, "break"); m.prism([(-.4, 0), (.4, 0), (.4, .2), (.16, .5), (.12, 1.0), (-.12, 1.0), (-.16, .5), (-.4, .2)], 4.8, "#B4B2AB", "x", -2.4)
        if tarz in (0, 2): serit(m, 4.4, .3, 0, .62, .17, A, D)
        else: m.box(4.5, .16, .05, A, 0, .74, .15); m.box(4.5, .08, .05, B, 0, .60, .16)
        m.box(.06, 1.0, .4, "#6D7278", 0, .02, 0); return m
    @ekle
    def oklar():
        m = S("viraj_ok", "Viraj okları", 900, "break"); [m.box(.12, 1.7, .12, CEL, x, 0, -.05) for x in (-1.9, 1.9)]; z, o = ((D, B), (A, beyaz), (B, D), (beyaz, A))[tarz]; m.box(4.6, 1.0, .10, z, 0, .75, .06, .03); [m.prism([(x, .85), (x+.28, .85), (x+.62, 1.25), (x+.28, 1.65), (x, 1.65), (x+.34, 1.25)], .03, o, "z", .11) for x in (-2.05, -1.2, -.35, .5, 1.35)]; return m
    def no(n, c):
        def f():
            m = S(f"viraj{n}", f"{n}. viraj levhası", 900, "break"); [m.box(.12, 2.0, .12, CEL, x, 0, 0) for x in (-.6, .6)]; [kaide(m, x, 0) for x in (-.6, .6)]; P = [rrect(1.9, 1.9, .3), ngon(1.15, 6, 0), ngon(1.12, 16), [(-.95, -.95), (.95, -.95), (.95, .55), (0, 1.15), (-.95, .55)]][tarz]; m.prism([(x, y+2.0) for x, y in P], .12, beyaz, "z", .06); m.prism([(x*.88, y*.88+2.0) for x, y in P], .03, c, "z", .18)
            with m.at(z=.22): number(m, str(n), 0, 2.0, 0, .95, beyaz)
            return m
        return f
    [ekle(no(n, c)) for n, c in zip(sayi, (A, B if B not in (SAR, "#F2B91E", "#F6C21C") else C, C))]
    @ekle
    def tak():
        m = S("sisme_tak", "Şişme etap takı", 1500, "break"); W, H = 8.8, 7.0; c = [A, beyaz, B, B, beyaz, A]
        P = [(-W, 0), (-W, H*.55), (-W*.72, H*.86), (0, H), (W*.72, H*.86), (W, H*.55), (W, 0)] if tarz % 2 == 0 else [(-W, 0), (-W, H*.5), (-W, H*.93), (0, H*.93), (W, H*.93), (W, H*.5), (W, 0)]
        for i in range(6): a, b = P[i], P[i+1]; m.tube([(a[0], a[1], 0), (b[0], b[1], 0)], .62, c[i], 9); i and m.blob(.64, c[i], a[0], a[1], 0, 0, 1)
        [m.box(1.5, .3, 1.7, D, s*W, 0, 0, .05) for s in (-1, 1)]; return m
    @ekle
    def izleyici():
        m = S("izleyici", "Çit arkasındaki izleyiciler", 2800, "break"); [m.box(.1, 1.1, .1, D, x, 0, .5) for x in (-2.6, -.9, .9, 2.6)]; [m.box(5.4, .1, .08, A if tarz % 2 else B, 0, y, .5) for y in (.5, 1.0)]; R = m.rnd; [person(m, -2.2+.88*i, -.1*(i % 2), 0, arm=R.choice((0, 1, 1, 2)), top=R.choice((A, B, C, beyaz, None))) for i in range(6)]; return m
    @ekle
    def flama():
        m = S("izleyici_flama", "Flamalı izleyiciler", 2400, "break"); q = ((-1.4, 0, A), (0, .2, C), (1.4, 0, B)); [person(m, x, z, 0, c, arm=1, hat=sapka if i % 2 else None) for i, (x, z, c) in enumerate(q)]; [flagpole(m, x+.4, .3, z+.1, 2.6, c, 1.2, .8, f"f{i}") for i, (x, z, c) in enumerate(q)]; return m
    @ekle
    def kademe():
        m = S("izleyici_kademe", "Küçük tribündeki izleyiciler", 4200, "break"); [m.box(5.2, .42*(i+1), .8, ["#8F8D88", CONC][i % 2], 0, 0, 1.0-.8*i, .02) for i in range(3)]; R = m.rnd; [sitter(m, -2.1+1.05*i+R.uniform(-.1, .1), .42*(j+1), .95-.8*j) for j in range(3) for i in range(5) if R.random() < .8]; m.box(5.2, .5, .06, A, 0, .02, 1.43); chev(m, 4.6, .3, 0, .12, 1.47, beyaz, 8, .02); [m.tube([(s*2.65, 0, -1.0), (s*2.65, 2.2, -1.0), (s*2.65, .9, 1.4), (s*2.65, 0, 1.4)], .04, CEL, 5) for s in (-1, 1)]; return m
    @ekle
    def bayrakci():
        m = S("bayrakci", "Bayraklı görevli", 1000, "break"); m.box(1.6, .5, 1.4, [CONC, "#8A5A34", A, CEL][tarz], 0, 0, 0, .05); person(m, 0, 0, .5, A, hat=sapka, arm=1); flagpole(m, .42, 1.4, .12, 1.7, B, .9, .6); [m.tube([(sx*.75, .5, .65), (sx*.75, 1.3, .65)], .03, CEL, 4) for sx in (-1, 1)]; m.tube([(-.75, 1.3, .65), (.75, 1.3, .65)], .03, CEL, 4); return m
    @ekle
    def kameraman():
        m = S("kameraman", "Yayın kameramanı", 1300, "break"); y = (0, 1.2, 0, 1.6)[tarz]
        if y: m.box(1.8, .14, 1.8, D, 0, y-.14, 0); [m.tube([(sx*.8, 0, sz*.8), (sx*.8, y, sz*.8)], .05, B, 5) for sx in (-1, 1) for sz in (-1, 1)]; [m.tube([(-.8, y*.3, sz*.8), (.8, y*.9, sz*.8)], .035, B, 4) for sz in (-1, 1)]
        person(m, 0, -.4, y, C, hat=D); [m.tube([(0, y+1.3, .35), (.45*math.cos(a), y+.02, .3+.42*math.sin(a))], .03, D, 4) for a in (.4, 2.6, 4.6)]; m.box(.26, .28, .56, D, 0, y+1.3, .4, .03); m.cyl(.10, .24, D, 0, y+1.44, .66, 8, axis="z", capcol=GLASSB); return m
    @ekle
    def zaman():
        m = S("zaman", "Zaman kontrol kulübesi", 1500, "break"); m.box(2.6, .2, 2.2, CONC); m.box(2.3, 1.1, 1.9, A, 0, .2, 0, .03); m.box(2.2, 1.1, 1.8, GLASSB, 0, 1.3, 0); [m.box(.12, 1.1, .12, beyaz, sx*1.08, 1.3, sz*.88) for sx in (-1, 1) for sz in (-1, 1)]
        if tarz in (0, 2): m.box(2.8, .2, 2.4, C if tarz else D, 0, 2.4, 0, .04)
        else: m.prism([(-1.3, 2.4), (1.4, 2.4), (1.4, 2.55), (-1.3, 3.1)], 2.8, C, "x", -1.4)
        m.box(1.9, .6, .14, D, 0, 2.62, .95 if tarz % 2 == 0 else 1.42, .03); [m.box(.22, .36, .03, ["#FF5A3A", "#6FE08A", "#5AD0F0", "#FFC23A"][tarz], x, 2.74, 1.03 if tarz % 2 == 0 else 1.50) for x in (-.66, -.34, .1, .42)]; chev(m, 2.1, .3, 0, .5, .96, B, 5, .03); return m
    @ekle
    def isildak():
        m = S("isildak", "Ayaklı ışıldak", 1000)
        if tarz % 2 == 0: [m.tube([(0, 1.1, 0), (math.cos(a)*1.0, .02, math.sin(a)*1.0)], .05, A, 5) for a in (.5, 2.6, 4.7)]
        else: m.box(1.5, .7, 1.0, B, 0, .3, 0, .05); [m.lathe([(-.08, .28), (.08, .28)], D, s*.78, .28, 0, 10, "x", capcol=CEL) for s in (-1, 1)]; m.box(.6, .4, .03, D, 0, .45, .51)
        m.cyl(.06, 3.8, CEL, 0, .8, 0, 7); m.box(1.6, .08, .08, CEL, 0, 4.5, 0); [m.box(.6, .45, .2, D, x, 4.3, .12, .03) or m.box(.5, .36, .03, HEAD, x, 4.345, .23) for x in (-.5, .5)]; return m
    @ekle
    def bayraklar():
        m = S("bayraklar", "Etap bayrakları", 1400); q = ((-2.4, A), (-.8, beyaz), (.8, B), (2.4, C)); [kaide(m, x, 0) for x, _ in q]
        if tarz in (0, 3): [flagpole(m, x, 0, 0, 5.6-.3*(i % 2), c, 1.4, .9, f"b{i}") for i, (x, c) in enumerate(q)]
        else: [m.cyl(.04, 4.6, CEL, x, 0, 0, 6) or m.prism([(x+.05, 1.3), (x+.75, 1.5), (x+.95, 3.2), (x+.7, 4.2), (x+.05, 4.6)], .03, c, "z", -.015) or m.prism([(x+.05, 2.2), (x+.86, 2.5), (x+.9, 2.8), (x+.05, 2.5)], .04, beyaz if c != beyaz else A, "z", -.02) for x, c in q]
        return m
    @ekle
    def ekran():
        m = S("ekran", "Dev yarış ekranı", 1900); [lattice(m, s*1.9, 0, 5.4, .5, CEL) for s in (-1, 1)]; m.box(4.6, .3, .5, CEL, 0, 5.4, 0); m.box(3.2, 2.2, .2, D, 0, 2.7, .1, .03)
        with m.at(0, 3.8, .21): resim(m) if resim else chev(m, 2.6, 1.4, 0, -.7, .02, B, 4, .03)
        [m.box(.6, .5, .5, D, s*1.9, 5.7, .1, .03) or m.cyl(.18, .04, "#4A5058", s*1.9, 5.95, .34, 9, axis="z") for s in (-1, 1)]; return m
    @ekle
    def koni():
        m = S("koniler", "Yol konileri", 700, "break"); [m.box(.46, .06, .46, D, x, 0, z) or m.lathe([(.06, .17), (.32, .115), (.48, .08), (.72, .035)], [A if tarz else "#F0601E", "#F4F5F7", A if tarz else "#F0601E"], x, 0, z, 9) for x, z in ((-1.1, 0), (0, .1+.3*(tarz % 2)), (1.1, 0))]; return m
    @ekle
    def lastik():
        m = S("lastik", "Boyalı lastik duvarı", 1700, "break"); [m.lathe([(0, .34), (.06, .42), (.2, .42), (.26, .34)], [c, shade(c, 1.15), c], -2.2+.88*i, .26*k, .25*(i % 2)*(tarz % 2), 10, capcol="#24262B") for i in range(6) for k in range(3) for c in ([A, beyaz, D, B][((i+k) % 3) if tarz < 2 else ((i % 2)*2+(k == 1))],)]; return m
    @ekle
    def yangin():
        m = S("yangin", "Yangın söndürme noktası", 900, "break"); m.box(1.5, 1.6, .5, KIR, 0, .2, 0, .05); m.box(1.2, 1.2, .04, beyaz, 0, .4, .25); m.lathe([(0, .42), (.12, .42)], KIR, 0, 1.0, .28, 12, "z", capcol=D); [m.lathe([(0, .14), (.55, .14), (.65, .05)], KIR, x, 0, .5, 8) or m.box(.06, .10, .06, D, x, .64, .5) for x in ((-1.1, 1.1), (1.1, 1.5), (-1.1, -1.5), (-1.1, 1.1))[tarz]]; m.box(1.7, .12, .7, C, 0, 1.8, 0); return m
    @ekle
    def jenerator():
        m = S("jenerator", "Jeneratör", 1000, "break"); m.box(2.4, .2, 1.3, D); m.box(2.2, 1.3, 1.1, C, 0, .2, 0, .06); [m.box(.06, .8, .03, D, -.7+.16*i, .5, .56) for i in range(6)]; m.box(.5, .4, .03, D, .65, .8, .56); m.box(.1, .1, .02, "#6FE08A", .55, .95, .58); m.cyl(.08, .6, CEL, -.8, 1.5, 0, 7); m.tube([(1.1, .4, .3), (1.8, .06, .7), (2.4, .06, .5)], .04, D, 5); return m
    @ekle
    def bank():
        m = S("bank", "Seyir bankı", 700, "break"); W = ["#A9763F", A, "#8A929B", B][tarz]; [m.box(.12, .42, .5, D, x, 0, 0) or m.box(.10, .6, .10, D, x, .42, -.3) for x in (-.9, .9)]; [m.box(2.3, .07, .15, W, 0, .42, z) for z in (-.2, 0, .2)]; [m.box(2.3, .15, .06, W, 0, y, -.27) for y in (.66, .88)]; return m
    return L
