"""Kanyon'un ufku: derin kızıl kanyon, kemer baraj, çelik kemer köprü, buharlı tren köprüsü, dev denge taşı, kaya kuleleri, at nalı dönemeci, ikiz kemer, kaya kasabası, şelale."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ufuk import *
from ray import buharli, vagon, iskele, AHS
from arazi import katman, kemer, denge, KIZIL
KZ1, KZ2 = ["#C9683C", "#D98A52", "#E0A06A"], ["#A04A2C", "#B5552F"]; YES = "#8FA444"; SU = ["#2FA3B4", "#4FC0CC", "#8FDCE2"]; ARD = (("#5A8C46", "#446F36", "#6E9E50"), ("#4A7242", "#385A33", "#5E8A52"))
def kz(yes=2.2): return lambda y, s, x, z, R: R.choice(["#9CAA48", "#8A9A40", "#B0A650"]) if y < yes and s < .4 else [KIZIL[0], KIZIL[2], KIZIL[1], KIZIL[4], KIZIL[3], KIZIL[2], KIZIL[0]][int(y//9) % 7] if s > .25 else R.choice(["#D98A52", "#E0A06A", "#CF7A46"])
def basamak(h, n=9): return math.floor(h/n)*n+min(n, (h % n)*2.2)
def agac_(m, f, n, x0, x1, z0, z1, top=60, bos=None): koru(m, f, n, x0, x1, z0, z1, top, ("cam", "yap"), h=(9, 15), bos=bos, col=ARD)
def dag_k(): return dag("dag_kanyon", "Kızıl kanyon sıradağı", 211, 720, 260, 160, [(.12, .5, .8, .24), (.34, .5, .7, .28), (.60, .5, .95, .26), (.86, .5, .8, .24)], 66, 30, .60, renk=(("#C9683C", "#D98A52", "#BF6238", "#9CAA48"), ("#A04A2C", "#B5552F", "#8E3F26"), ("#D98A52", "#E0A06A", "#CF7A46")))
def kanyon_dev():
    """Basamak basamak inen dev kanyon, dibinde kıvrılan turkuaz ırmak."""
    m = C("kanyon_dev", "Dev kızıl kanyon", 14000); m.box(440, 3, 196, "#B9A648", 0, 0, 0)
    [katman(m, rx, rz, h, x, z, 0, n, k, KIZIL, u, etek=e, jit=.13, ust=YES) for x, z, rx, rz, h, n, k, u, e in ((-168, -44, 58, 50, 168, 18, 12, .88, .12), (164, -50, 62, 48, 154, 18, 12, .88, .12), (-104, -62, 40, 32, 132, 15, 10, .86, .14), (96, -66, 38, 30, 142, 15, 10, .86, .14), (-126, 4, 40, 30, 96, 14, 8, .84, .18), (124, 0, 44, 30, 88, 14, 8, .84, .18), (-88, 44, 28, 22, 56, 12, 6, .8, .24), (86, 46, 28, 22, 50, 12, 6, .8, .24), (4, -84, 26, 14, 184, 13, 14, .74, .3), (-46, -80, 15, 10, 116, 10, 9, .72, .3), (50, -82, 14, 10, 104, 10, 8, .72, .3))]
    akinti(m, [(26*math.sin(z*.045+.6), z) for z in range(-66, 97, 12)], 34, 3.3, SU); agac_(m, None, 110, -205, 205, 60, 94, 40, lambda x, z: abs(x-26*math.sin(z*.045+.6)) < 28); [agac_(m, lambda x, z, h=h: h, 9, x-w, x+w, z-10, z+10, 999) for x, z, w, h in ((-168, -44, 34, 166), (164, -50, 36, 152), (-126, 4, 22, 94), (124, 0, 24, 86))]; return m
def baraj():
    """Kanyonu kapatan beyaz kemer baraj, üç su jeti."""
    m = C("kemer_baraj", "Kemer baraj", 12000); R = m.rnd; H = 128; n = 22; A = [math.pi*(.20+.60*i/n) for i in range(n+1)]; P = lambda r, a, y: (r*math.cos(a), y, 62-r*math.sin(a)*.62-(H-y)*.0)
    m.rings([[P(150-26*math.sin(math.pi*min(1, y/H)*.6)+dr, a, y) for y, dr in ((0, 0), (H*.35, 0), (H*.7, 0), (H, 0), (H, 14), (0, 30))] for a in A], [["#E4E0D4", "#D8D3C6", "#E9E5DA", "#C6C2B8", "#C6C2B8", "#C6C2B8"] for _ in range(n)]) if 0 else None
    for i in range(n):
        a, b = A[i], A[i+1]; x0, z0, x1, z1 = 152*math.cos(a), 66-104*math.sin(a), 152*math.cos(b), 66-104*math.sin(b); c = ["#E4E0D4", "#D8D3C6", "#EDE9DE"][i % 3]
        m.rings([[(x0, 0, z0+16), (x0, H*.5, z0+5), (x0, H, z0), (x0, H, z0-12), (x0, 0, z0-12)], [(x1, 0, z1+16), (x1, H*.5, z1+5), (x1, H, z1), (x1, H, z1-12), (x1, 0, z1-12)]], [[shade(c, .95), c, "#B4B2AB", c, c]]); i % 2 == 0 and m.box(4, 6, 6, KOR, (x0+x1)/2, H, (z0+z1)/2-6, .4)
    for x, y in ((-34, 44), (0, 52), (34, 44)): z = 66-104*math.sqrt(1-(x/152)**2)+8; m.lathe([(0, 6), (9, 6)], CEL, x, y, z, 12, "z", capcol=INK); m.tube([(x, y, z+8), (x*.95, y+1, z+22), (x*.9, y-14, z+40), (x*.85, 3, z+54)], [3.4, 4.2, 5.6, 8.0], "#EAF6F8", 8); [m.blob(R.uniform(6, 9), "#F6FBFC", x*.85+R.uniform(-7, 7), 4, z+56+R.uniform(-5, 7), .14, 1) for _ in range(5)]
    [katman(m, 62, 52, h, s*166, 6, 0, 18, 12, KIZIL, .86, etek=.16, jit=.12, ust=YES) for s, h in ((-1, 156), (1, 146))]; [katman(m, 26, 22, h, s*112, 62, 0, 13, 7, KIZIL, .78, etek=.22, jit=.14, ust=YES) for s, h in ((-1, 58), (1, 72))]; m.prism([(-76, -20), (76, -20), (60, -112), (-60, -112)], 1.0, SU[0], "y", 0); [m.box(R.uniform(10, 20), .4, 1.4, SU[2], R.uniform(-50, 50), .9, R.uniform(56, 108)) for _ in range(18)]
    m.box(46, 18, 16, "#E9E2D3", 78, 0, 74, .8); m.box(48, 3, 18, KOR, 78, 18, 74); [m.box(5, 9, 1, GLASSB, 62+8*i, 5, 82.5) for i in range(5)]; agac_(m, None, 60, -206, -84, 86, 112); agac_(m, None, 60, 84, 206, 88, 112); agac_(m, lambda x, z: 150, 14, -196, -136, -20, 20, 999); agac_(m, lambda x, z: 141, 14, 136, 196, -20, 20, 999); return m
def celik():
    """Kanyonu tek kemerle aşan kırmızı çelik köprü."""
    m = C("celik_kemer", "Kırmızı çelik kemer köprü", 12000); H, c = 112, "#D0382B"
    for s in (-1, 1): katman(m, 70, 48, H-2, s*158, -4, 0, 20, 11, KIZIL, .84, etek=.2, jit=.13, ust=YES); katman(m, 24, 20, 48, s*92, 34, 0, 12, 6, KIZIL, .72, etek=.26, jit=.16)
    A = lambda x: 24+(H-16)*(1-(x/104)**2)*.93; N = 16
    for z in (-7, 7): m.tube([(-104+208*i/N, A(-104+208*i/N), z) for i in range(N+1)], 2.0, c, 6); m.tube([(-104+208*i/N, A(-104+208*i/N)-11-4*abs(i/N-.5)*2, z) for i in range(N+1)], 1.6, c, 6); [m.tube([(-104+208*i/N, A(-104+208*i/N)-(0 if i % 2 else 11), z), (-104+208*(i+1)/N, A(-104+208*(i+1)/N)-(11 if i % 2 else 0), z)], .8, c, 4) for i in range(N)]; [m.box(1.4, max(1, H-A(x)), 1.4, c, x, A(x), z) for x in range(-104, 105, 13)]
    m.box(440, 4, 19, "#C6C2B8", 0, H, 0); m.box(440, .8, 16, "#565C62", 0, H+4, 0); [m.box(440, 2.6, .8, BEY, 0, H+4, z) for z in (-9, 9)]; [araba_(m, x, H+4.8, 3, c=q) for x, q in ((-70, SAR), (-10, "#0FA3A3"), (62, BEY), (130, "#E8622A"))]; otobus_(m, 26, H+4.8, -3, 0, "#0FA3A3")
    akinti(m, [(-8, -90), (12, -40), (-10, 6), (10, 50), (-4, 104)], 60, .9, SU); [m.blob(r, KIZIL[:3], x, 2, z, .18, 1, (1.3, .8, 1), flat=0) for r, x, z in ((8, -46, 40), (7, 48, 20), (6, 40, 70), (9, -52, 78), (6, 54, 92))]; agac_(m, None, 70, -210, -48, 60, 100); agac_(m, None, 70, 48, 210, 60, 100); agac_(m, lambda x, z: H-3, 24, -210, -110, -34, -14, 999); agac_(m, lambda x, z: H-3, 24, 110, 210, -34, -14, 999); return m
def tren():
    """Kereste ayaklı dev köprüde buharlı tren."""
    m = C("tren_koprusu", "Buharlı tren köprüsü", 14000); H = 84
    for s in (-1, 1): katman(m, 74, 50, H, s*164, -6, 0, 20, 9, KIZIL, .85, etek=.22, jit=.13, ust=YES)
    n = 11
    for i in range(n+1):
        x = -98+196*i/n; [m.tube([(x, 0, s*(8+H*.15)), (x, H, s*4.4)], 1.1, AHS[0], 5) for s in (-1, 1)]; m.tube([(x, 0, 0), (x, H, 0)], 1.0, AHS[1], 5)
        for j in range(5): u0, u1 = H*j/5, H*(j+1)/5; q = lambda u: 8+H*.15-(3.6+H*.15)*u/H; m.box(1.3, 1.3, 2*q(u1)+2, AHS[2], x, u1-1, 0); m.tube([(x, u0, -q(u0)), (x, u1, q(u1))], .5, AHS[1], 4)
        if i < n: [m.box(196/n, 1.2, 1.2, AHS[j % 3], x+98/n, H*(j+1)/5-1, s*(8+H*.15-(3.6+H*.15)*(j+1)/5)) for j in range(4) for s in (-1, 1)]
    m.box(440, 2.6, 13, AHS[0], 0, H, 0); [m.box(440, .8, .8, "#5B636B", 0, H+2.8, z) for z in (-3, 3)]
    with m.at(0, H+1.6, 0, k=3.6): buharli(m, "#1F7A5C", "#D0382B", 15.5, .2); [vagon(m, t, c, x, .2) for t, c, x in (("acik", "#5B4634", 7.2), ("yolcu", "#A5322B", -1.2), ("yolcu", "#D9A21E", -9.6), ("yolcu", "#A5322B", -18.0))]
    R = m.rnd; [m.blob(5+2.2*i, ["#F4F5F7", "#E2E5E9"], 62-13*i+R.uniform(-2, 2), H+26+6.5*i, R.uniform(-3, 3), .13, 1, (1.2, .85, 1)) for i in range(7)]
    akinti(m, [(6, -90), (-10, -40), (8, 10), (-8, 54), (6, 100)], 44, .9, SU); [katman(m, 9, 8, h, x, 62, 0, 10, 6, KIZIL, .7, etek=.3) for x, h in ((-70, 34), (78, 42))]; agac_(m, None, 60, -210, -34, 56, 100); agac_(m, None, 60, 34, 210, 56, 100); return m
def denge_dev(): m = C("denge_dev", "Dev denge taşı", 9000); denge(m, 46, 150); [katman(m, rx, rz, h, x, z, 0, 14, 8, KIZIL, .76, etek=.36, jit=.15, ust=YES) for x, z, rx, rz, h in ((-118, -14, 44, 34, 84), (122, -8, 40, 32, 98), (-180, 16, 30, 26, 52), (186, 14, 26, 24, 60), (-66, 42, 14, 12, 40), (70, 46, 13, 12, 34))]; agac_(m, None, 110, -206, 206, 46, 84, 60, lambda x, z: abs(x) < 40 and z < 62); return m
def kuleler():
    """Sık kaya kuleleri ormanı."""
    m = C("kaya_kuleleri", "Kızıl kaya kuleleri", 14000); R = m.rnd
    for i in range(30): x = -196+13.5*i+R.uniform(-4, 4); z = R.uniform(-34, 26); h = (54+86*math.exp(-((x+30)/70)**2)+44*math.exp(-((x-116)/40)**2))*R.uniform(.72, 1.1)*(1 if z < 0 else .7); katman(m, R.uniform(8, 13), R.uniform(8, 12), h, x, z, 0, 8, 10, KIZIL, R.uniform(.42, .62), etek=.34, jit=.2)
    f = lambda x, z: (10+5*math.sin(x*.05))*kenar(x, z, 222, 70)*(1-(z+76)/170); arazi(m, f, 450, 150, 40, 12, kz(99), .3, 0, 8); agac_(m, lambda x, z: f(x, z-8), 100, -210, 210, 34, 76); return m
def nal():
    """Irmağın sardığı at nalı kaya burnu."""
    m = C("at_nali", "At nalı dönemeci", 12000)
    def f(x, z): d = math.hypot(x, (z+4)*1.25); ic = 62+4*math.sin(5*math.atan2(z, x)); dis = 118+6*math.sin(4*math.atan2(z, x)+1); y = 74 if d < ic else 74*max(0, 1-(d-ic)/12) if d < ic+12 else 0 if d < dis-10 else min(122, (d-dis+10)*3.6) if z < 40 else 0; y *= max(0, min(1, (62-z)/46)) if d >= dis-10 else 1; return basamak(y, 12)*kenar(x, z, 222, 126)
    arazi(m, f, 450, 256, 76, 44, kz(), .10); Q = [(90*math.cos(a), -4+90/1.25*math.sin(a)) for a in [math.pi*(1.0-i/16) + math.pi for i in range(17)]]; akinti(m, [(-96, 112), (-92, 60)]+Q+[(92, 60), (96, 112)], 26, 1.4, SU); [katman(m, 8, 7, h, x, z, 0, 9, 7, KIZIL, .6, etek=.3) for x, z, h in ((-24, 74, 44), (30, 80, 36))]; m.box(6, 5, 6, BEY, 0, 74, 30, .3); m.lathe([(0, 5), (4, .3)], KOR, 0, 79, 30, 6); agac_(m, lambda x, z: 73, 26, -44, 44, -30, 28, 99); agac_(m, None, 70, -60, 60, 70, 112); agac_(m, None, 60, -206, -120, 60, 116); agac_(m, None, 60, 120, 206, 60, 116); return m
def kemerler(): m = C("ikiz_kemer", "İkiz dev kaya kemeri", 9000); kemer(m, 150, 128, 25, 30, n=22, kalin=1.7, x=-34); kemer(m, 92, 78, 17, 24, n=16, kalin=1.7, x=88, z=14); [katman(m, rx, 34, h, x, z, 0, 16, 9, KIZIL, .82, etek=.3, jit=.13, ust=YES) for x, z, rx, h in ((-150, -8, 50, 92), (170, -6, 46, 74))]; akinti(m, [(-34, -80), (-26, -30), (-40, 20), (-20, 60), (-6, 96)], 36, .9, SU); [m.blob(r, KIZIL[:3], x, 2, z, .18, 1, (1.3, .8, 1), flat=0) for r, x, z in ((9, -80, 30), (7, 22, 34), (6, 60, 50), (8, 130, 44))]; agac_(m, None, 100, -204, 204, 50, 92, 60, lambda x, z: -52 < x < 14); return m
def kasaba():
    """Uçurum oyuğuna yapılmış kat kat kaya kasabası."""
    m = C("kaya_kasabasi", "Uçurum kasabası", 14000); R = m.rnd; [katman(m, rx, 46, h, x, -28, 0, 20, 12, KIZIL, .9, etek=.12, jit=.10, ust=YES) for x, rx, h in ((-140, 70, 126), (0, 82, 150), (140, 72, 132))]
    m.box(236, 9, 64, "#C9683C", 0, 0, 34, 2); m.box(200, 16, 46, "#D98A52", 0, 9, 26, 2)
    for kat, (y, z, w) in enumerate(((9, 58, 108), (25, 44, 94), (44, 32, 78), (64, 24, 58))):
        x = -w
        while x < w: b = R.uniform(13, 21); h = R.uniform(15, 25)*(1.35 if R.random() < .16 else 1); c = R.choice(["#E0A06A", "#D98A52", "#EFD2A2", "#C9683C", "#E8B87A"]); m.box(b, h, 20, c, x+b/2, y, z-10, .6); m.box(b+1, 1.6, 21, shade(c, .8), x+b/2, y+h, z-10); [m.box(2.2, 3.4, .6, "#FFD27A" if R.random() < .45 else "#5B2A1C", x+b*q, y+h*u, z+.1) for q in (.25, .5, .75) for u in (.3, .66) if R.random() < .8]; x += b+R.uniform(-1, 3)
        y > 9 and m.box(2*w, y, 14, "#C9683C", 0, 0, z-18)
    m.lathe([(0, 9), (50, 8), (52, 9.6), (60, .6)], ["#E0A06A", "#B5552F", "#8E3F26"], 14, 64, 14, 12); akinti(m, [(-150, 88), (-60, 84), (20, 92), (100, 84), (180, 90)], 22, .9, SU); agac_(m, None, 80, -206, 206, 74, 108, 99, lambda x, z: 78 < z < 98); return m
def selale():
    """Kızıl duvarlardan dökülen ikiz turkuaz şelale."""
    m = C("kanyon_selalesi", "Kanyon şelalesi", 12000); R = m.rnd; [katman(m, rx, 44, h, x, z, 0, 18, 11, KIZIL, .9, etek=.12, jit=.11, ust=YES) for x, z, rx, h in ((-150, -14, 66, 146), (-58, -40, 56, 128), (46, -42, 60, 122), (150, -12, 66, 138))]; [katman(m, 22, 18, h, x, 30, 0, 12, 6, KIZIL, .76, etek=.2, jit=.14, ust=YES) for x, h in ((-96, 50), (104, 62), (14, 26))]
    for x, w, h, z in ((-40, 24, 122, 0), (62, 15, 116, 0)): m.prism([(x-w/2-3, 1), (x+w/2+3, 1), (x+w/2, h), (x-w/2, h)], 5, "#5CC6D4", "z", z); [m.box(w*.14, h-3, 1.2, "#EFFAFB", x+w*q, 1, z+4.6) for q in (-.34, -.1, .16, .38)]; [m.blob(R.uniform(6, 10), "#F4FBFC", x+R.uniform(-w*.7, w*.7), 4, z+12+R.uniform(-3, 7), .13, 1) for _ in range(7)]
    m.prism([(110*math.cos(a)+4, -(26*math.sin(a)+36)) for a in [2*math.pi*i/28 for i in range(28)]], 1.0, SU[1], "y", 0); akinti(m, [(0, 40), (16, 70), (0, 100)], 34, .9, SU); agac_(m, None, 60, -206, -70, 56, 100); agac_(m, None, 60, 80, 206, 56, 100); agac_(m, lambda x, z: 126, 26, -190, 190, -52, -40, 999); return m
def balon_a(): return balonu("balon_kanyon", "Turuncu turkuaz balon", ["#E8622A", "#F1F0EC", "#0FA3A3"])
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (dag_k, kanyon_dev, baraj, celik, tren, denge_dev, kuleler, nal, kemerler, kasaba, selale, balon_a)]
