"""Yarış Pisti binaları: tribünler, pit binası, kule, misafir evi, müze … Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from halk import *
B = lambda k, t, lim=6000, tough="solid": M(k, t, "bina", tough, lim)
NV, OR, TQ, LG = "#1B2C52", "#E8622A", "#1E9AA0", "#D5D8DB"
def band(m, w, h, y, z, x=0, glass=GLASSB, n=6, frame="#E9ECEE"):
    """Boydan boya cam şerit."""
    m.box(w, h, .06, glass, x, y, z); [m.box(.09, h, .12, frame, x-w/2+w*i/n, y, z) for i in range(n+1)]; [m.box(w+.1, .10, .14, frame, x, q, z) for q in (y-.05, y+h-.05)]
def columns(m, xs, h, z, r=.18, col="#5D666E", y=0): [m.cyl(r, h, col, x, y, z, 8) for x in xs]

def tribun_ana():
    m = B("tribun_ana", "Ana tribün", 16000); W = 22; m.box(W, 2.0, .3, NV, 0, 0, 4.6); chev(m, W-1, 1.0, 0, .5, 4.76, OR, 14); rows(m, W, 9, 2.0, 4.0, seat="#D2362C", seat2="#F3F1EC", fill=.62)
    m.box(W, 8.6, .4, LG, 0, 0, -3.7); band(m, W-1, 1.7, 6.3, -3.45, n=11); canopy(m, W+1.6, 9.6, 9.0, WHITE, .4, n=7, tilt=1.6); columns(m, (-10.6, -3.6, 3.6, 10.6), 9.2, -3.2, .22); [m.box(.3, 6, 7.6, LG, s*W/2, 0, .2) for s in (-1, 1)]
    flagrow(m, 6, 4, 2.6, y=9.2, z=-3.6); return m
def tribun_kivrik():
    m = B("tribun_kivrik", "Kavisli viraj tribünü", 15000)
    for a in (-24, 0, 24):
        t = math.radians(a)
        with m.at(-math.sin(t)*20, 0, 20-math.cos(t)*20-2, ry=a):
            rows(m, 7.4, 7, 1.2, 2.6, seat="#1F6FB8", seat2="#F2B91E", fill=.66); m.box(7.4, 1.2, .2, "#F3F1EC", 0, 0, 3.1); blocks(m, 7.2, .8, 0, .2, 3.22, ["#1F6FB8", "#F3F1EC"], 9, 1); m.box(7.8, 5.4, .3, LG, 0, 0, -3.1); canopy(m, 8.0, 7, 6.6, "#1F6FB8", 0, n=3, tilt=1.0); columns(m, (-3.2, 3.2), 6.7, -2.6, .15)
    return m
def tribun_cim():
    m = B("tribun_cim", "Çim tepe tribünü", 7000, "break"); m.rings([[(-9, 0, 4), (9, 0, 4), (9, 0, -5), (-9, 0, -5)], [(-8, 2.6, -1.6), (8, 2.6, -1.6), (7.6, 2.6, -4), (-7.6, 2.6, -4)]], GRASS); R = m.rnd
    for i in range(26): x, t = R.uniform(-7.6, 7.6), R.uniform(.1, .92); person(m, x, 4-5.6*t, 2.6*t-.12, ry=R.uniform(-25, 25), arm=R.choice([0, 0, 1, 2]))
    for x, c in ((-5.5, RED), (.4, "#1F6FB8"), (5.2, YEL)): m.cyl(.03, 2.0, STEEL, x, 1.1, 1.2, 5); m.lathe([(0, 1.25), (.12, 1.2), (.55, .05)], c, x, 2.9, 1.2, 8)
    railing(m, -9, 9, 0, 4.4, 1.0, "#8A929B", 18); return m
def pit_binasi():
    m = B("pit_binasi", "Pit binası", 9000); W = 24; m.box(W, 4.2, 9, LG, 0, 0, -1); m.box(W+1, .4, 11, WHITE, 0, 4.2, 0, .08); m.box(W-1, 3.2, 7, "#EEF0F1", 0, 4.6, -1.6); band(m, W-1.4, 2.0, 5.2, 1.95, n=12); m.box(W+.6, .35, 9.4, NV, 0, 7.8, -1, .06)
    for i in range(6):
        x = -10+4*i; c = [RED, "#1F6FB8", YEL, "#3E7F4A", OR, TQ][i]; m.box(3.4, 3.2, .1, "#20242A", x, 0, 3.52); m.box(3.4, .55, .16, c, x, 3.4, 3.55); [m.box(.18, 4.2, .4, WHITE, x+s*1.9, 0, 3.6) for s in (-1, 1)]
        m.box(3.0, .05, 2, "#8F959B", x, .02, 4.4); m.box(.9, 1.0, .5, c, x-1.0, 0, 3.9, .04); [m.lathe([(0, .33), (.26, .33)], "#24262B", x+.9, .27*k, 3.95, 10) for k in range(3)]
    railing(m, -W/2, W/2, 4.6, 5.3, 1.0, "#E9ECEE", 40); R = m.rnd; [person(m, -11+2.0*i+R.uniform(-.4, .4), 4.6, 4.6, arm=R.choice([0, 1, 0])) for i in range(12)]; flagrow(m, 7, 3.6, 3, y=8.1, z=2.6); acunit(m, -6, 8.1, -3); acunit(m, 5, 8.1, -3); return m
def kontrol_kulesi():
    m = B("kontrol_kulesi", "Yarış kontrol kulesi", 5000); m.box(9, 4, 8, LG); band(m, 7.6, 2, 1.2, 4.02, n=5); m.box(9.6, .3, 8.6, NV, 0, 4, 0); m.box(4.4, 13, 4.4, "#EEF0F1", 0, 4.2, -.6, .3); [m.box(.5, 12, .1, GLASSB, x, 4.6, 1.62) for x in (-1.2, 0, 1.2)]
    m.rings([[(x*2.4, 17, z*2.4-.6) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))], [(x*4.2, 18.2, z*4.2-.6) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]], WHITE); m.box(8, 2.6, 8, GLASS, 0, 18.2, -.6); [m.box(.16, 2.6, .16, WHITE, x*4, 18.2, z*4-.6) for x in (-1, -.33, .33, 1) for z in (-1, 1)]; [m.box(.16, 2.6, .16, WHITE, x*4, 18.2, z*4-.6) for x in (-1, 1) for z in (-.33, .33)]
    m.box(9.4, .4, 9.4, NV, 0, 20.8, -.6, .1); m.box(9.5, .14, 9.5, OR, 0, 20.72, -.6); m.cyl(.1, 4.5, STEEL, 1.5, 21.2, -1, 6, r2=.04); dish(m, -1.8, 21.2, 0, .8); m.cyl(.5, .5, STEEL, 0, 21.2, 1.4, 10); return m
def basin_merkezi():
    m = B("basin_merkezi", "Basın merkezi", 5000); m.box(16, 3.6, 9, "#3A4048"); band(m, 14.6, 2.6, .5, 4.52, n=9); m.box(17.6, 3.6, 10, WHITE, .8, 3.9, .3, .25); band(m, 16, 2.0, 4.7, 5.32, .8, n=12); m.box(4, 7.9, .5, TQ, -6.6, 0, 4.9, .08); blocks(m, 3.2, 2.4, -6.6, 5, 5.16, [WHITE, "#167A80"], 4, 3); m.box(3.2, .2, 2.6, WHITE, 2, 3.0, 5.6); door(m, 2, 2.2, 2.5, "#22282E", y=0)
    [dish(m, x, 7.5, z, k, r) for x, z, k, r in ((-3, -1, 1.1, 20), (0, -2, .8, -30), (3.4, -.6, 1.3, 40))]; lattice(m, 7, -2.4, 6, .7, y=7.5); solar(m, -.5, 7.5, 2.4, 4); return m
def misafir_evi():
    m = B("misafir_evi", "Pist kulübü", 7000); R = m.rnd
    for i, (w, d) in enumerate(((15, 9), (15, 7.6), (12, 6))): y = i*3.4; m.box(w, .4, d, WHITE, 0, y+3.0, 0, .08); m.box(w-1.6, 3.0, d-2.4, GLASSB, 0, y, -.8); [m.box(.14, 3.0, .14, "#E9ECEE", x, y, -.8+(d-2.4)/2) for x in [-(w-1.6)/2+(w-1.6)*q/6 for q in range(7)]]
    for y, w, z in ((3.4, 15, 4.4), (6.8, 15, 3.7)): railing(m, -w/2+.1, w/2-.1, y, z, 1.0, "#C9CED4", 26); [person(m, x+R.uniform(-.3, .3), z-.7, y, arm=R.choice([0, 0, 1])) for x in range(-6, 7, 2)]
    for x in (-4, 0, 4): m.cyl(.04, 2.4, STEEL, x, 10.2, .6, 6); m.lathe([(0, 1.5), (.5, .1)], OR if x else WHITE, x, 12.3, .6, 8); m.cyl(.5, .7, WHITE, x, 10.2, .6, 8)
    [planter(m, 2.6, .8, .7, "#6A4A34", x, 5.0) or hedge(m, 2.4, .6, .6, x=x, y=.65, z=5.0) for x in (-5, 5)]; return m
def muze():
    m = B("muze", "Yarış müzesi", 5000); m.box(14, 4.2, 10, "#D8D2C4", 0, 0, 0, .1); m.box(14.6, .5, 10.6, "#8E2A24", 0, 4.2, 0, .1); [m.cyl(.32, 4.2, WHITE, x, 0, 5.3, 10) for x in (-5.4, -3.2, 3.2, 5.4)]; band(m, 4.6, 3.4, 0, 5.03, n=4); n = 16
    m.lathe([(0, 4.4), (.9, 4.3), (2.2, 3.5), (3.2, 2.2), (3.8, .8), (3.9, .1)], ["#C9CED4", "#7FA5BC", "#C9CED4", "#7FA5BC", "#C9CED4"], 0, 4.7, 0, n); flagpole(m, 0, 8.5, 0, 2.6, RED)
    with m.at(0, 0, 8): m.box(4.2, .7, 2.2, CONC, 0, 0, 0, .08); m.prism([(-1.8, .95), (-1.5, 1.35), (-.5, 1.45), (0, 1.8), (.6, 1.45), (1.9, 1.2), (2.0, .95)], 1.0, "#8E2A24", "z", -.5, .08); [m.lathe([(-.12, .38), (.12, .38)], "#24262B", x, 1.08, z, 12, "z", capcol="#C9CED4") for x in (-1.2, 1.3) for z in (-.62, .62)]
    return m
def hangar():
    m = B("hangar", "Takım hangarı", 4000); n = 10; P = [(-7, 0), (7, 0)]+[(7*math.cos(math.pi*i/n), 3+4*math.sin(math.pi*i/n)) for i in range(n+1)]; m.prism(P, 14, "#A9B2B8", "z", -9, 0, "#C4CBD0")
    for i in range(6): z = -8.6+2.6*i; m.tube([(7.06*math.cos(math.pi*q/n), 3+4.08*math.sin(math.pi*q/n), z) for q in range(n+1)], .10, "#7E878D", 4)
    m.box(9.4, 4.6, .2, "#20262C", 0, 0, 5.02); [m.box(2.3, 4.5, .16, OR if i % 2 else "#D9541F", x, 0, 5.16) for i, x in enumerate((-5.9, -3.5, 3.5, 5.9))]; m.box(4.6, .8, .2, NV, 0, 5.4, 5.05); chev(m, 4, .5, 0, 5.55, 5.16, YEL, 6); m.box(3, 2.4, .1, "#C9CED4", 0, .2, 5.14); return m
def teknik_kontrol():
    m = B("teknik_kontrol", "Teknik kontrol alanı", 4000); [m.box(.3, 4.4, .3, "#5D666E", x, 0, z) for x in (-5, 0, 5) for z in (-3.6, 3.6)]; m.box(11.4, .35, 8.4, WHITE, 0, 4.4, 0, .06); m.box(11.5, .5, .14, YEL, 0, 4.3, 4.2); m.box(11, 4.3, .2, LG, 0, 0, -3.8); m.box(10.6, .06, 7.6, "#7F868C", 0, 0, 0)
    for x in (-2.6, 2.6): [m.box(.3, .9, 4.4, "#E2A02B", x+s*.9, 0, 0, .03) for s in (-1, 1)]; m.box(1.0, 1.7, .5, "#2C64B8", x, 0, -3.2, .04); m.box(.7, .5, .06, "#9FD4E8", x, 1.0, -2.93)
    [person(m, x, z, 0, top="#E2702A", ry=r) for x, z, r in ((-.2, 1.6, 30), (4.4, -1, -70), (-4.4, 1, 80))]; return m
def saglik_merkezi():
    m = B("saglik_merkezi", "Sağlık merkezi", 3500); m.box(10, 3.6, 7, "#F3F1EC", 0, 0, 0, .06); m.box(10.6, .4, 7.6, "#2F8F6B", 0, 3.6, 0, .06); band(m, 3.6, 1.5, 1.2, 3.52, -2.6, n=3); door(m, 1.6, 2.0, 2.5, "#2F8F6B"); m.box(3, .18, 2, "#2F8F6B", 1.6, 2.9, 4.4)
    [m.box(a, b, .1, "#2F8F6B", 4.0, 1.4+(1.6-b)/2, 3.54) for a, b in ((.5, 1.6), (1.6, .5))]; m.cyl(2.6, .08, "#8F959B", 0, 4.0, -.4, 20); [m.box(a, .05, b, WHITE, q, 4.06, -.4) for a, b, q in ((.4, 2.4, -.8), (.4, 2.4, .8), (1.3, .4, 0))]; return m
def bilet_kapisi():
    m = B("bilet_kapisi", "Giriş kapısı", 4000, "break"); [m.box(1.4, 6.4, 1.4, NV, x, 0, 0, .1) or m.box(1.6, .5, 1.6, OR, x, 6.4, 0, .08) or flagpole(m, x, 6.9, 0, 3, [RED, YEL][x > 0]) for x in (-6.2, 6.2)]; m.box(12, 1.5, .9, WHITE, 0, 5.0, 0, .1); chev(m, 9, .9, 0, 5.3, .47, OR, 9)
    for x in (-3, 0, 3): m.box(1.7, 2.5, 1.7, "#EEF0F1", x, 0, 0, .05); m.box(1.9, .25, 1.9, OR, x, 2.5, 0, .05); m.box(1.2, .9, .08, GLASSB, x, 1.1, .86); m.box(1.4, .12, .4, STEEL, x, 1.0, 1.0)
    for x in (-4.6, -1.5, 1.5, 4.6): m.cyl(.09, 1.1, STEEL, x, 0, .4, 8); [m.tube([(x, .9, .4), (x+.5*math.cos(a), .7, .4+.5*math.sin(a))], .03, STEEL, 5) for a in (0, 2.1, 4.2)]
    return m
def kafe_pist():
    m = B("kafe_pist", "Pist lokantası", 4500, "break"); m.box(11, 3.8, 7, "#C24B35", 0, 0, -.6, .06); m.box(11.6, .5, 7.6, WHITE, 0, 3.8, -.6, .08); band(m, 8, 2.0, .9, 2.96, .8, n=6); awning(m, .8, 3.4, 8.4, 1.4, .6, RED, WHITE); door(m, -4.2, 1.2, 2.4, "#22282E", y=0) if 0 else m.box(1.3, 2.5, .12, "#22282E", -4.4, 0, 2.92)
    m.lathe([(-.3, 1.5), (.3, 1.5)], "#24262B", 2.8, 5.9, -.4, 16, "z", capcol=YEL); m.lathe([(-.34, .5), (.34, .5)], RED, 2.8, 5.9, -.4, 12, "z"); m.box(.4, .8, .4, STEEL, 2.8, 4.2, -.4)
    for x in (-3, 0, 3): m.cyl(.5, .06, WHITE, x, .74, 5, 10); m.cyl(.05, .74, STEEL, x, 0, 5, 6); [m.box(.42, .45, .42, "#8E6239", x+s*.85, 0, 5) for s in (-1, 1)]; m.cyl(.03, 2.3, STEEL, x, .7, 5, 5); m.lathe([(0, 1.3), (.45, .05)], RED if x else YEL, x, 2.7, 5, 8)
    return m
def pist_oteli():
    m = B("pist_oteli", "Pist oteli", 8000); m.box(18, 3.8, 9, "#3A4048"); band(m, 16, 2.6, .6, 4.52, n=9)
    for i in range(5): y = 3.8+i*3.1; m.box(17, 3.1, 8, WHITE if i % 2 else "#EDEBE4", 0, y, -.4); band(m, 15.6, 1.7, y+.8, 3.63, n=8, glass=GLASS); m.box(17.6, .2, 9.4, LG, 0, y+2.95, 0); railing(m, -8.6, 8.6, y+.05, 4.5, .9, "#A9B2B8", 22)
    m.box(3, 21, 9.4, OR, -8.2, 0, 0, .1); m.box(17.6, .8, 8.6, NV, .3, 19.3, -.4, .1); watertank(m, 5, 20.1, -1, 1.2, 2, 1); acunit(m, 0, 20.1, -1); flagrow(m, 3, 3, 3, x0=-3, y=20.1, z=2.6); m.box(5, .3, 3, OR, 2, 3.4, 5.6, .05); return m
def kart_salonu():
    m = B("kart_salonu", "Kart salonu", 4500); m.box(15, 5.2, 9, "#2E343B", 0, 0, 0, .06); [m.prism([(-7.5+3*i, 5.2), (-4.5+3*i, 5.2), (-4.5+3*i, 6.8)], 9, "#4A535B", "z", -4.5) for i in range(5)]; [m.box(.1, 1.3, 8.6, GLASSB, -4.46+3*i, 5.3, 0) for i in range(5)]; m.box(15.2, .8, .2, YEL, 0, 3.9, 4.52); blocks(m, 6, .8, 3.8, 3.9, 4.64, ["#17191D", WHITE], 12, 2)
    m.box(4, 3.2, .1, "#1A1D21", -4, 0, 4.54); band(m, 5.4, 2.2, .8, 4.54, 3, n=5); [m.box(1.0, .25, 1.6, c, x, .12, 6, .05) or m.box(.5, .45, .3, "#22262B", x, .3, 5.5) or [m.lathe([(-.09, .16), (.09, .16)], "#17191D", x+a, .16, 6+b, 10, "x") for a in (-.6, .6) for b in (-.55, .55)] for x, c in ((-5, RED), (-3, "#1F6FB8"))]; return m
def atolye():
    m = B("atolye", "Eski atölye", 4000, "break"); m.box(9, 3.6, 8, "#A8553A"); m.prism([(-4.9, 3.5), (4.9, 3.5), (0, 6.2)], 8.8, "#5A6069", "z", -4.4); m.prism([(-4.4, 3.5), (4.4, 3.5), (0, 5.9)], .1, "#A8553A", "z", 4.36); [m.box(2.4, 2.9, .1, c, x, 0, 4.05) or [m.box(2.2, .06, .04, shade(c, .75), x, .5*k, 4.12) for k in range(1, 6)] for x, c in ((-2.6, "#3E7F4A"), (.4, "#3E7F4A"))]; m.box(1.5, 1.1, .1, GLASSB, 3.2, 1.3, 4.05); m.lathe([(-.1, .6), (.1, .6)], "#24262B", 0, 4.9, 4.5, 14, "z", capcol=WHITE)
    chimney(m, 2.6, 4.6, -2); m.cyl(.3, .9, "#2C64B8", 4.9, 0, 4.4, 10); m.cyl(.3, .9, RED, 4.9, 0, 3.6, 10); [m.lathe([(0, .33), (.25, .33)], "#24262B", -4.9, .26*k, 4.6, 10) for k in range(4)]; return m
def yakit_deposu():
    m = B("yakit_deposu", "Yakıt sahası", 3500, "burst"); m.box(13, .3, 7, CONC, 0, 0, 0, .04); [m.lathe([(-2.6, .3), (-2.4, 1.2), (2.4, 1.2), (2.6, .3)], [WHITE, WHITE, WHITE], x, 2.0, -.8, 14, "z") or [m.box(.5, 1.2, .4, STEEL, x+a, .3, -.8+b) for a in (-.7, .7) for b in (-1.5, 1.5)] or m.lathe([(-.2, 1.22), (.2, 1.22)], c, x, 2.0, -.8, 14, "z") for x, c in ((-4, RED), (-.9, YEL))]
    m.box(4, .3, 5, RED, 4, 4.2, 0, .06); [m.box(.25, 4, .25, WHITE, x, .3, 0) for x in (2.6, 5.4)]; [m.box(.8, 1.7, .6, WHITE, x, .3, z, .05) or m.box(.6, .5, .04, "#22282E", x, 1.2, z+.31) or m.box(.82, .3, .62, RED, x, 1.9, z) for x in (3.4, 4.7) for z in (-1, 1)]; railing(m, -6.4, 6.4, .3, -3.4, 1.2, YEL, 30); return m
def sampiyon_aniti():
    m = B("sampiyon_aniti", "Şampiyonlar anıtı", 3000); G = "#E3B23C"; m.lathe([(0, 4), (.4, 4), (.4, 3.2), (.8, 3.2), (.8, 2.2), (1.4, 2.2)], CONC, n=12); m.box(2.2, 2.0, 2.2, "#22262B", 0, 1.4, 0, .1); m.lathe([(0, 1.0), (.3, .9), (.6, .35), (1.8, .28), (2.3, .8), (3.4, 1.45), (4.6, 1.7), (4.9, 1.75), (4.7, 1.5)], [G, shade(G, .85), G, shade(G, .85), G, shade(G, 1.15), G, shade(G, .7)], 0, 3.4, 0, 14)
    for s in (-1, 1): m.tube([(s*1.6, 7.6, 0), (s*2.5, 7.4, 0), (s*2.4, 6.3, 0), (s*1.0, 5.8, 0)], .14, G, 6)
    for i in range(8): a = 2*math.pi*i/8+.3; flagpole(m, 3.6*math.cos(a), .4, 3.6*math.sin(a), 4, CLOTH[i], .9, .55)
    return m
ALL = [tribun_ana, tribun_kivrik, tribun_cim, pit_binasi, kontrol_kulesi, basin_merkezi, misafir_evi, muze, hangar, teknik_kontrol, saglik_merkezi, bilet_kapisi, kafe_pist, pist_oteli, kart_salonu, atolye, yakit_deposu, sampiyon_aniti]
