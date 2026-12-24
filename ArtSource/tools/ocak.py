"""Maden takımı: cevher renkleri, kristal damarları, dev damper, cevher yığını, kuyu kulesi, kova çarkı (Maden, Yer Altı). Yazı ve marka yok."""
from tesis import *
from ray import rayi, teker, dekovil, iskele, vagon, AHS, KOYUA
from arazi import katman, arazi, KIZIL
CEVHER = ["#C2703E", "#A85A34", "#DDA04E", "#8A4A34", "#E4B468"]; BAKIR = ["#2FA08C", "#3FB8A0", "#268472"]; ALTIN = ["#F2BE2E", "#DDA01E", "#FFD85A"]; KOMUR = ["#3A3E46", "#2C3038", "#4A4F58"]; MORT = ["#8E6AA8", "#7A5694", "#A684BE"]
def yigin(m, r, h, c, x=0, z=0, y=0, n=13): m.lathe([(0, r), (h*.45, r*.58), (h*.9, r*.12), (h, .05)], [shade(c, .9), c, shade(c, 1.12)], x, y, z, n)
def kristal(m, x=0, z=0, y=0, k=1.0, c=BAKIR, n=5, yay=.5):
    """Sivri altıgen kristaller."""
    R = m.rnd
    for i in range(n):
        a = 2.4*i+R.uniform(-.3, .3); q = 0 if i == 0 else yay*k*R.uniform(.6, 1.1); h = k*(1.0 if i == 0 else R.uniform(.45, .8)); r = h*.17; s = 0 if i == 0 else 1
        with m.at(x+math.cos(a)*q, y, z+math.sin(a)*q, rz=-math.cos(a)*22*s, rx=math.sin(a)*22*s): m.lathe([(0, r*.8), (h*.72, r), (h, .02)], [c[i % len(c)], shade(c[i % len(c)], 1.25)], 0, -.1*k, 0, 6)
def damper(m, k=1.0, c=SAR, yuk=CEVHER, x=0, y=0, z=0, ry=0):
    """Dev maden damperi; burnu +z."""
    with m.at(x, y, z, ry=ry, k=k):
        for sx in (-1, 1):
            for zz in (2.7, -2.2, ): m.lathe([(-.62, 1.25), (-.5, 1.42), (.5, 1.42), (.62, 1.25)], [INK, "#23262B", INK], sx*1.95, 1.42, zz, 14, "x", capcol=INK); m.lathe([(.60*sx, .72), (.70*sx, .62)] if sx > 0 else [(-.70, .62), (-.60, .72)], c, sx*1.95, 1.42, zz, 11, "x", capcol=shade(c, .85))
        m.box(2.2, .9, 7.4, INK, 0, 1.2, 0, .05); m.box(4.6, 1.5, 1.4, c, 0, 1.7, 3.6, .08); m.box(2.6, 1.2, .1, INK, 0, 1.85, 4.32); [m.box(.09, 1.1, .06, c, -1.1+.31*i, 1.9, 4.38) for i in range(8)]; m.box(4.8, .16, 1.9, INK, 0, 3.2, 3.5); m.box(1.7, 1.5, 1.5, c, -1.4, 3.36, 3.2, .08); m.box(1.5, .8, 1.54, GLASSB, -1.4, 3.8, 3.22); m.box(1.3, .8, 1.3, c, 1.5, 3.36, 3.2, .08)
        [m.tube([(sx*2.3, 3.36, zz), (sx*2.3, 4.2, zz)], .05, SAR, 4) for sx in (-1, 1) for zz in (2.7, 4.3)]; m.tube([(-2.3, 4.2, 4.3), (2.3, 4.2, 4.3)], .05, SAR, 4); [m.box(.4, .3, .06, HEAD, sx*1.85, 2.3, 4.33) or m.box(.3, .24, .06, TAIL, sx*1.5, 1.5, -3.72) for sx in (-1, 1)]; m.tube([(1.0, 1.0, 4.45), (2.1, 3.2, 4.2)], .05, SAR, 4)
        m.prism([(-4.6, 3.4), (-3.4, 2.2), (2.2, 2.7), (2.7, 4.9), (4.9, 5.1), (4.9, 5.35), (2.2, 5.25), (-4.4, 4.7)], 4.7, c, "x", -2.35); [m.box(.14, 1.9, .3, shade(c, .8), sx*2.4, 2.75, -3.0+1.3*i) for sx in (-1, 1) for i in range(5)]; R = m.rnd
        if yuk: [m.blob(R.uniform(.8, 1.15), yuk[i % 3], (-1.1, 0, 1.1)[i % 3], 4.85, -3.0+1.05*(i//3)+R.uniform(-.2, .2), .2, 0, (1.1, .7, 1.1)) for i in range(15)]
def kuyu(m, h, k=1.0, c=KIR, x=0, z=0, y=0):
    """Çift çarklı maden kuyu kulesi (asansör kulesi)."""
    with m.at(x, y, z):
        w = h*.13; [m.tube([(sx*w, 0, sz*w), (sx*w*.62, h*.86, sz*w*.62)], h*.014, c, 4) for sx in (-1, 1) for sz in (-1, 1)]; n = 5
        for i in range(n):
            a, b = i/n, (i+1)/n; p, q = w*(1-.38*a), w*(1-.38*b); [m.tube([(-p*s, h*.86*a, sz*p), (q*s, h*.86*b, sz*q)], h*.008, c, 4) or m.tube([(sz*p, h*.86*a, -p*s), (sz*q, h*.86*b, q*s)], h*.008, c, 4) for s in (-1, 1) for sz in (-1, 1)]; [m.box(2*q, h*.016, h*.016, c, 0, h*.86*b, sz*q) or m.box(h*.016, h*.016, 2*q, c, sz*q, h*.86*b, 0) for sz in (-1, 1)]
        m.box(w*2.0, h*.02, w*2.0, INK, 0, h*.86, 0); [m.tube([(s*w*.45, h*.95, 0), (s*w*.45+w*3.0*0+w*2.9, 0, 0)], h*.013, c, 4) for s in ()]; [m.tube([(sz*w*.0+w*.6, h*.86, sz*w*.5), (w*3.6, 0, sz*w*1.1)], h*.015, c, 4) for sz in (-1, 1)]; [m.box(h*.012, h*.012, w*1.5, c, w*(.6+3.0*t), h*.86*(1-t), 0) for t in (.3, .6)]
        r = h*.085
        for sz in (-1, 1): m.tube([(r*math.cos(a), h*.955+r*math.sin(a), sz*w*.34) for a in [2*math.pi*i/16 for i in range(16)]], h*.009, SAR, 4, closed=True); [m.tube([(0, h*.955, sz*w*.34), (r*math.cos(a), h*.955+r*math.sin(a), sz*w*.34)], h*.004, SAR, 3) for a in [math.pi*i/4 for i in range(8)]]; m.tube([(-r, h*.955, sz*w*.34), (-r, h*.05, sz*w*.34)], h*.003, INK, 3); m.tube([(r*.7, h*.955+r*.7, sz*w*.34), (w*4.4, h*.06, sz*w*.34)], h*.003, INK, 3)
        m.lathe([(-w*.5, h*.012), (w*.5, h*.012)], INK, 0, h*.955, 0, 7, "z"); m.box(w*1.5, h*.012, w*1.5, c, 0, h*1.06, 0); [m.box(h*.01, h*.2, h*.01, c, sx*w*.7, h*.86, sz*w*.7) for sx in (-1, 1) for sz in (-1, 1)]
def kova_carki(m, k=1.0, c=SAR, x=0, y=0, z=0, ry=0):
    """Kova çarklı dev kazıcı; çark -x ucunda."""
    with m.at(x, y, z, ry=ry, k=k):
        [m.box(26, 4, 5, INK, 0, 0, s*8, .8) or m.box(26.4, 1, 5.4, "#5B636B", 0, 4, s*8, .3) for s in (-1, 1)]; m.box(18, 3, 20, c, 0, 5, 0, .3); m.lathe([(0, 8), (2.4, 8)], INK, 0, 8, 0, 18); m.box(22, 9, 13, c, 2, 10.4, 0, .4); m.box(22.3, 3, 13.4, INK, 2, 14, 0); [m.box(2.4, 2.4, 13.6, GLASSB, -6+3.4*i, 14.4, 0) for i in range(6)]; [m.tube([(s0, 19, s*4), (-1, 44, s*2)], .8, c, 5) for s in (-1, 1) for s0 in (-6, 8)]; m.box(3, 2, 6, INK, -1, 43.6, 0)
        for s in (-1, 1): m.tube([(-7, 15, s*3), (-62, 24, s*3)], .8, c, 5); m.tube([(-7, 21, s*3), (-62, 29, s*3)], .8, c, 5); [m.tube([(-7-55*i/9, 15+9*i/9 if i % 2 else 21+8*i/9, s*3), (-7-55*(i+1)/9, 21+8*(i+1)/9 if i % 2 else 15+9*(i+1)/9, s*3)], .45, c, 4) for i in range(9)]; m.tube([(-1, 45, s*2), (-52, 28.6, s*3)], .35, INK, 3); m.tube([(-1, 45, s*2), (44, 26, s*3)], .35, INK, 3); m.tube([(10, 18, s*3), (48, 25, s*3)], .8, c, 5)
        m.box(12, 8, 11, "#5B636B", 48, 20, 0, .4); m.prism([(-62, 25.5), (-7, 17.4), (-7, 18.4), (-62, 26.5)], 3.4, INK, "z", -1.7); R0 = 13; cx, cy = -66, 25
        for zz in (-2.6, 2.6): m.tube([(cx+R0*math.cos(a), cy+R0*math.sin(a), zz) for a in [2*math.pi*i/20 for i in range(20)]], .8, KIR, 4, closed=True); [m.tube([(cx, cy, zz), (cx+R0*math.cos(a), cy+R0*math.sin(a), zz)], .5, KIR, 4) for a in [2*math.pi*i/8 for i in range(8)]]
        m.lathe([(-4, 2.6), (4, 2.6)], INK, cx, cy, 0, 11, "z", capcol=SAR); [m.box(4.2, 4.4, 6.4, [INK, "#5B636B"][i % 2], cx+(R0+1.6)*math.cos(a), cy+(R0+1.6)*math.sin(a)-2.2, 0, .5) for i, a in enumerate([2*math.pi*i/12 for i in range(12)])]
