"""Otoyol'un ufku: gergin halatlı viyadük, rüzgâr sırtı, şehir ufku, düğüm kavşak, tünelli dağ, tarla tepeleri, güneş kulesi, yapım viyadüğü, stadyum, havalimanı."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ufuk import *
TARLA = ["#8AAE4E", "#E0BC4E", "#6A8E38", "#B9C85A", "#9A6A44", "#7A9E42", "#7A52B8"]
def cayir(kaya=.62, tepe=999): return lambda y, s, x, z, R: R.choice(CIMEN) if s < kaya and y < tepe else R.choice(TASG)
def dag_oto(): return dag("dag_otoyol", "Yeşil sıradağ", 171, 720, 260, 175, [(.12, .5, .75, .26), (.36, .5, .95, .26), (.62, .5, .8, .28), (.86, .5, 1.0, .24)], 66, 30, .66, renk=(("#6A8E38", "#7A9E42", "#5A7E30", "#4F7A3A"), ("#8D949A", "#7E858C", "#A0A6AA"), ("#C8CDD2", "#E4E8EA", "#B4BAC0")))
def viyaduk():
    """Vadiyi aşan çok kuleli, gergin halatlı beyaz viyadük."""
    m = C("kablolu_viyaduk", "Gergin halatlı viyadük", 12000); f = lambda x, z: (96*max(0, (abs(x)-118)/100)**.9+10*math.sin(x*.05+z*.03)*max(0, min(1, (abs(x)-110)/30)))*kenar(x, z, 218, 108); arazi(m, f, 440, 220, 46, 24, cayir(.5), .26); W = "#F4F5F7"
    H = 62; m.box(440, 4, 15, "#D8DCE0", 0, H, 0); m.box(440, .8, 13, "#565C62", 0, H+4, 0); [m.box(440, 2.4, .8, W, 0, H+4, s*7) for s in (-1, 1)]
    for x in (-104, 0, 104):
        h = 178 if x == 0 else 158; m.lathe([(0, 9), (H, 6.4)], "#C6C2B8", x, 0, 0, 8); [m.tube([(x, H+2, s*7), (x, H+34, s*9), (x, h, s*1.6)], [3.0, 2.6, 2.0], W, 6) for s in (-1, 1)]; m.box(5, 12, 7, W, x, h-6, 0, .6); m.lathe([(0, 1.0), (9, .1)], "#D0382B", x, h+6, 0, 6)
        for i in range(8): [m.tube([(x+s*(6+5.8*i), H+5, 0), (x, h-54+6.4*i, 0)], .42, "#E8622A" if i % 3 == 1 else W, 4) for s in (-1, 1)]
    P = [(-10, -100), (14, -50), (-12, 0), (12, 46), (-6, 100)]; akinti(m, P, 44, .8, ["#3E9AB4", "#5FBAD0", "#8FD6E4"]); [m.blob(R_, TASG, x, 2, z, .18, 1, (1.2, .8, 1), flat=0) for R_, x, z in ((7, 40, 60), (5, -42, 70), (6, 36, 10), (5, -40, 24), (8, -52, 92), (6, 58, 90))]
    koru(m, f, 60, 36, 206, 20, 98, 90); koru(m, f, 60, -206, -36, 20, 98, 90); otobus_(m, -52, H+4.8, 3); araba_(m, 34, H+4.8, 3); araba_(m, 150, H+4.8, 3, c="#0E8A5A"); araba_(m, -150, H+4.8, -3, c="#D0382B"); return m
def ruzgar():
    """Yeşil sırtta sıra sıra rüzgâr türbini."""
    m = C("ruzgar_sirti", "Rüzgâr tarlası sırtı", 12000); f = lambda x, z: (46+20*math.sin(x*.022+.6)+9*math.sin(x*.06))*max(0, math.cos(min(1.57, max(-1.57, (z+18)/62))))**.8*kenar(x, z, 222, 98)+7*max(0, math.sin(x*.05+z*.07))*kenar(x, z, 222, 98); arazi(m, f, 450, 200, 52, 22, lambda y, s, x, z, R: R.choice([shade(TARLA[int(x//38+(z//40)*3) % 6], R.uniform(.96, 1.05))]) if y < 34 else R.choice(CIMEN), .16)
    for i, (x, z) in enumerate(((-186, -10), (-126, -30), (-64, -6), (4, -30), (66, -8), (128, -28), (188, -6))): turbin(m, x, z, f(x, z)-2, 92 if i % 2 else 80, 44 if i % 2 else 38, .5+.7*i, OR_)
    ev(m, -96, 1, 72, 15, 9, 11, 8); ev(m, 92, 1, 76, 14, 9, 11, -10, "#A5322B", "#4A5560"); [m.lathe([(0, 5), (17, 5), (20, .5)], ["#D5D9DD", "#8A929B"], x, 0, 74, 11) for x in (112, 123)]; koru(m, f, 74, -210, 210, 48, 92, 60, bos=lambda x, z: 78 < abs(x) < 130 and z > 60); return m
OR_ = "#E8622A"
def sehir():
    """Otoyolun girdiği cam gökdelenli şehir."""
    m = C("sehir_ufku_oto", "Gökdelenli şehir ufku", 12000); R = m.rnd; K = ["#E9E2D3", "#D8DCE0", "#C9885A", "#EFE6D4", "#B9C4CE", "#D9774A", "#F4F5F7"]; m.box(430, 3, 150, "#8F9A8A", 0, 0, -10)
    for i in range(21): x = -200+20*i+R.uniform(-3, 3); blok(m, x, -44+R.uniform(-8, 8), R.uniform(16, 22), 52+88*math.exp(-(x/95)**2)+R.uniform(-14, 22), 18, K[i % 7], ["#3E6E92", "#2F5876", "#5A8CAE"][i % 3], 3, tip=i % 4)
    blok(m, -34, -14, 26, 205, 26, "#F4F5F7", "#3E7EA8", 3, 9, 3); blok(m, 28, -18, 24, 178, 24, "#D8DCE0", "#2F6E8E", 3, 9, 2); m.lathe([(0, 9), (120, 4), (124, 13), (134, 15), (142, 6), (200, .6)], ["#D8DCE0", "#D0382B", GLASSB, "#D8DCE0", "#D0382B"], 84, 3, 0, 12)
    for i in range(15): x = -196+28*i+R.uniform(-4, 4); abs(x) > 22 and blok(m, x, 28+R.uniform(-5, 5), R.uniform(17, 23), R.uniform(18, 40), 16, K[(i*3+1) % 7], "#4A6E86", 3, 6, i % 2)
    for s in (-1, 1): P = [(s*8, 5, 74), (s*14, 12, 50), (s*40, 20, 34), (s*110, 22, 44), (s*200, 22, 50)]; yolu(m, P, 13); ayaklar(m, P[2:], 1, 2.4)
    koru(m, None, 90, -205, 205, 50, 72, tur=("yap", "yap", "cam"), bos=lambda x, z: abs(x) < 24, h=(9, 14)); return m
def kavsak():
    """Üst üste dolanan rampalarıyla düğüm kavşak."""
    m = C("dugum_kavsak", "Düğüm kavşak", 12000); m.lathe([(0, 208), (4, 204)], "#7A9E42", 0, 0, 0, 34, capcol="#84A84A"); Y = lambda r, a0, a1, y0, y1, cx=0, cz=0, n=18, k=1.0: [(cx+r*math.cos(a0+(a1-a0)*i/n), y0+(y1-y0)*(i/n), cz+r*k*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
    L = [([(-206+22.9*i, 26+30*math.sin(math.pi*i/18), 30-10*math.sin(math.pi*i/18)) for i in range(19)], 17), ([(-206+22.9*i, 74+30*math.sin(math.pi*i/18), -14+18*math.sin(math.pi*i/18)) for i in range(19)], 15), (Y(74, -2.2, 3.0, 22, 108, -78, 6, 20, .66), 11), (Y(74, 5.34, .14, 22, 108, 78, 6, 20, .66), 11), (Y(142, -.3, 3.44, 44, 78, 0, -10, 22, .55), 12)]
    for i, (P, w) in enumerate(L): yolu(m, P, w, ["#565C62", "#4E545A"][i % 2], 3, ["#F2EFE6", "#F2B91E", "#F2EFE6"][i % 3]); ayaklar(m, P, 3, 2.6)
    for P, _ in L[:2]: [(otobus_ if i % 3 == 0 else araba_)(m, *(P[j][0], P[j][1], P[j][2]+3), 0, ["#D0382B", "#1D6FD1", "#F2B91E", "#F4F5F7", "#0E8A5A"][i % 5]) for i, j in enumerate((3, 6, 8, 11, 15))]
    [m.lathe([(0, .9), (52, .5)], "#D5D9DD", x, 4, z, 6) or m.box(13, 1.4, 1.8, "#4A5560", x, 55, z) or m.box(11, .5, 1.4, "#FFE3A6", x, 54.5, z) for x, z in ((-150, 58), (-50, 62), (50, 62), (150, 58))]; koru(m, None, 96, -160, 160, 40, 110, tur=("yap", "cam"), bos=lambda x, z: x*x+z*z > 196**2); return m
def tunel():
    """Çift tünelle delinen dik kayalı dağ."""
    m = C("tunel_dagi", "Tünelli dağ", 12000); on = lambda x: 40-20*math.exp(-(x/62)**2); f = lambda x, z: (0 if z > on(x) else 172*math.exp(-(x/96)**2)*(1+.12*math.sin(x*.09+z*.05))+66*math.exp(-((abs(x)-150)/52)**2)*(1+.2*math.sin(x*.07)))*(min(1, .40+(on(x)-z)/88))*kenar(x, z+20, 226, 116); arazi(m, f, 460, 240, 58, 30, lambda y, s, x, z, R: R.choice(["#F1F3F4", "#E2E7EA"]) if y > 142 and s < .8 else R.choice(CIMEN) if s < .52 and y < 104 else R.choice(TASG), .26, 0, -20)
    m.box(96, 46, 16, "#C6C2B8", 0, 0, 22, .8); m.box(102, 6, 20, "#E9E2D3", 0, 46, 22, .6); m.box(98, 5, 17, OR_, 0, 38, 22)
    for s in (-1, 1): A = [2*math.pi*i/20 for i in range(11)]; m.prism([(s*25+18*math.cos(a), 12+18*math.sin(a)) for a in A]+[(s*25-18, 0), (s*25+18, 0)], 5, "#F4F5F7", "z", 27); m.prism([(s*25+14.5*math.cos(a), 12+14.5*math.sin(a)) for a in A]+[(s*25-14.5, 0), (s*25+14.5, 0)], .6, "#22262C", "z", 32); [m.box(2.2, 1.2, .5, "#FFD27A", s*25+11.4*math.cos(a), 12+11.4*math.sin(a), 32.6) for a in (.5, 1.05, 1.57, 2.1, 2.64)]
    [m.prism([(s*8, 34), (s*42, 34), (s*(34+16), 100), (s*0+(4 if s > 0 else -4), 100)], .8, "#565C62", "y", 0) for s in ()]; m.prism([(-44, 24), (44, 24), (62, 96), (-62, 96)], .9, "#565C62", "y", 0); [m.prism([(s*1.2-1+dx, 34), (s*1.2+1+dx, 34), (s*1.2+1.4+dx*1.35, 94), (s*1.2-1.4+dx*1.35, 94)], 1.0, "#F2EFE6", "y", 0) for s, dx in ((0, 0), (0, -42), (0, 42))]
    m.lathe([(0, 1.4), (34, .6)], CEL, 0, 170, -20, 6); koru(m, f, 130, -215, 215, -30, 84, 100, bos=lambda x, z: abs(x) < 64 and z > 8); return m
def tarla():
    """Dalga dalga renkli tarlalar, çiftlikler, tek ağaçlar."""
    m = C("tarla_tepeleri", "Renkli tarla tepeleri", 12000); f = lambda x, z: (30*(1+math.sin(x*.026+.4))*(1-z/150)+26*max(0, math.sin(x*.017-.7+z*.01))*(1-(z+90)/200)+34*max(0, 1-(z+95)/60))*kenar(x, z, 222, 98)*.92
    def renk(y, s, x, z, R): k = int((x+22*math.sin(z*.03))//34); j = int((z+14*math.sin(x*.02))//30); c = TARLA[(k*2+j*3) % 7]; return shade(c, (.93 if int((x*.8+z)//5) % 2 else 1.05))
    arazi(m, f, 450, 200, 72, 34, renk, .10); [ev(m, x, f(x, z)-1, z, 17, 10, 12, ry, d, c) for x, z, ry, d, c in ((-120, 30, 12, "#EFE6D4", "#A5432E"), (74, 24, -14, "#A5322B", "#4A5560"), (164, 40, -20, "#F4F5F7", "#A5432E"), (-30, -20, 4, "#EFE6D4", "#A5432E"))]; [m.lathe([(-2, 5), (18, 5), (21, .5)], ["#D5D9DD", "#8A929B"], x, f(x, z), z, 11) for x, z in ((92, 20), (103, 18))]
    m.lathe([(-2, 6.4), (24, 4.6), (30, .6)], ["#F4F5F7", "#A5432E"], 24, f(24, -34), -34, 10); [m.box(1.3, 25, .5, "#6E4E36", 24, f(24, -34)+22, -28)] and None
    with m.at(24, f(24, -34)+22, -28.6, rz=0): [m.prism([(math.cos(a)*3-math.sin(a)*2.4, math.sin(a)*3+math.cos(a)*2.4), (math.cos(a)*22-math.sin(a)*2.4, math.sin(a)*22+math.cos(a)*2.4), (math.cos(a)*22+math.sin(a)*1.4, math.sin(a)*22-math.cos(a)*1.4), (math.cos(a)*1-math.sin(a)*0, math.sin(a)*1)], .5, "#E9E2D3", "z", .4) for a in (.6, 2.17, 3.74, 5.31)]
    koru(m, f, 84, -212, 212, -70, 90, 80, tur=("yap", "yap", "cam"), col=(("#4F7A3A", "#3C612E", "#5F8C46"), ("#D8A62C", "#B8841C", "#E8BE4A")), h=(9, 16)); return m
def gunes():
    """Aynalar ortasında parlayan güneş kulesi."""
    m = C("gunes_kulesi", "Güneş kulesi ve ayna tarlası", 12000); m.lathe([(0, 200), (3, 196)], "#C9B87A", 0, 0, 0, 34, capcol="#D6C68A"); m.lathe([(0, 13), (30, 9), (128, 6.4), (132, 9)], ["#E9E2D3", "#F4F5F7", "#E8622A"], 0, 3, -30, 14); m.lathe([(135, 8.2), (156, 8.2)], "#FFF1B8", 0, 0, -30, 14, capcol="#FFF1B8"); m.lathe([(156, 10), (164, 8), (172, .8)], ["#4A5560", "#8A929B"], 0, 0, -30, 14); [m.lathe([(y, 6.9+(128-y)*.02), (y+3, 6.9+(128-y)*.02)], "#E8622A", 0, 3, -30, 14) for y in (44, 76, 106)]
    for k in range(6):
        r = 52+24*k; n = int(9+3.4*k)
        for i in range(n):
            a = .16+(math.pi-.32)*i/(n-1); x, z = r*math.cos(a), -30+r*1.0*math.sin(a)
            if z < 150-abs(x)*.3 and x*x+z*z < 190**2:
                with m.at(x, 3, z, ry=math.degrees(math.atan2(x, z+30))): m.box(.8, 4, .8, CEL, 0, 0, 0); m.prism([(-4.6, 3.0), (4.6, 7.4), (4.4, 8.0), (-4.8, 3.6)], 12.5, "#5FA6D6", "x", -6.25); m.prism([(-.5, 5.6), (.5, 6.0), (.4, 6.4), (-.6, 5.9)], 12.7, "#F4F5F7", "x", -6.35)
    for s in (-1, 1): m.box(30, 12, 18, "#E9E2D3", s*40, 3, -34); m.box(31, 2, 19, OR_, s*40, 15, -34); m.lathe([(0, 9), (15, 9), (18, 5)], ["#D5D9DD", "#8A929B"], s*68, 3, -36, 14)
    koru(m, None, 70, -190, 190, -80, -44, bos=lambda x, z: x*x+z*z > 190**2 or abs(x) < 82, h=(12, 20)); return m
def yapim():
    """Yapımı süren dev viyadük: vinçler, iskele, yarım tabliye."""
    m = C("yapim_viyadugu", "Yapım halindeki viyadük", 19000); f = lambda x, z: 74*max(0, (abs(x)-128)/92)**.8*kenar(x, z, 218, 98); arazi(m, f, 440, 200, 40, 20, lambda y, s, x, z, R: R.choice(["#B8926A", "#A57E56", "#C9A47A"]) if abs(x) < 120 and abs(z) < 74 else R.choice(CIMEN), .26); H = 88
    for x in (-156, -92, -28, 36, 100, 160): h = H if x != 36 else 66; m.prism([(x-7, 0), (x+7, 0), (x+4.6, h-10), (x+(10 if h == H else 5), h), (x-(10 if h == H else 5), h), (x-4.6, h-10)], 14, "#C6C2B8", "z", -7)
    m.box(172, 5, 17, "#B4B2AB", -122, H, 0); m.box(172, 1, 15, "#565C62", -122, H+5, 0); m.box(112, 5, 17, "#B4B2AB", 152, H, 0); m.box(112, 1, 15, "#565C62", 152, H+5, 0); [m.tube([(-38, H+1+1.4*i, z), (-30+3*i, H+1+1.4*i, z)], .5, "#A5432E", 4) for i in range(3) for z in (-6, 0, 6)]
    m.box(66, 7, 3, "#E8622A", 4, H+13, -5); m.box(66, 7, 3, "#E8622A", 4, H+13, 5); [m.box(3, 13, 14, "#C24E22", x, H+2 if x < 0 else H-20, 0) for x in (-26,)]; m.box(20, 5, 15, "#D8DCE0", 12, H-1, 0); [m.tube([(x, H+4, z), (x, H+14, z)], .4, INK, 4) for x in (4, 20) for z in (-5, 5)]
    for x, z, h, k, c in ((-64, 24, 148, 1, SAR), (70, 22, 164, -1, "#D0382B")): lattice(m, x, z, h, 5, c, r=.5); m.box(8, 7, 7, "#F4F5F7", x, h, z, .4); m.prism([(x-k*26, h+7), (x+k*72, h+7), (x+k*72, h+9), (x, h+13), (x-k*26, h+11)], 3.4, c, "z", z-1.7); m.box(12, 9, 6, "#8F8D88", x-k*22, h, z, .4); m.tube([(x+k*52, h+7, z), (x+k*52, H+22, z)], .35, INK, 4); m.box(12, 4, 6, "#C9A47A", x+k*52, H+18, z); m.tube([(x, h+20, z), (x+k*56, h+10, z)], .3, INK, 4); m.box(1.4, 8, 1.4, c, x, h+12, z)
    [m.box(1.2, 62, 1.2, "#8A929B", 26+7*i, 0, z) for i in range(4) for z in (-11, 11)]; [m.box(24, .8, 23, "#C29A5E", 36, 14+15*i, 0) for i in range(4)]; [otobus_(m, x, 1, z, ry, SAR) for x, z, ry in ((-110, 56, 20), (10, 64, -10), (110, 58, 40))]; [m.lathe([(0, 13), (11, .6)], "#A57E56", x, 0, z, 9) for x, z in ((-60, 60), (76, 66), (-20, 52))]; [m.box(13, 6, 7, c, x, 1+y, 70) for x, y, c in ((40, 0, "#1D6FD1"), (40, 6, "#F4F5F7"), (56, 0, "#E8622A"))]; koru(m, f, 90, -212, 212, 60, 94, 80, bos=lambda x, z: abs(x) < 125); return m
def stadyum():
    """Yol kenarında dev yarış stadyumu: yelken çatı, ışık direkleri."""
    m = C("hiz_stadyumu", "Hız stadyumu", 12000); n = 36; m.lathe([(0, 206), (3, 200)], "#7A9E42", 0, 0, 0, 30, capcol="#84A84A"); E = lambda a, r, k=.62: (r*math.cos(a), r*k*math.sin(a)); R = m.rnd
    A = [2*math.pi*i/n for i in range(n)]; m.rings([[(E(a, r)[0], y, -E(a, r)[1]) for a in A] for r, y in ((150, 3), (158, 26), (164, 50), (150, 54), (104, 20), (104, 3))], [["#F4F5F7" if i % 3 else "#1D6FD1" for i in range(n)], ["#1D6FD1" if i % 3 else "#F4F5F7" for i in range(n)], "#D8DCE0", [["#1D6FD1", "#F2B91E", "#F4F5F7"][i % 3] for i in range(n)], "#D8DCE0"], cap=(0, 0)) if 0 else None
    for i in range(n):
        a, b = A[i], 2*math.pi*(i+1)/n; q = lambda r, y: [(E(a, r)[0], y, E(a, r)[1]), (E(b, r)[0], y, E(b, r)[1])]; c = ["#1D6FD1", "#F4F5F7", "#E8622A"][i % 3]
        def dilim(L, col): m.rings([[(*p,) for p in [q(r, y)[k] for r, y in L]] for k in (0, 1)], col)
        dilim([(148, 3), (164, 46), (156, 48), (140, 3)], "#F4F5F7" if i % 2 else "#D8DCE0"); dilim([(140, 3), (156, 48), (150, 48), (104, 14), (104, 3)], c); s = math.sin(a) < .2 and 1
        x, z = E((a+b)/2, 160); s and m.tube([(x, 44, z), (x*1.02, 92, z*1.02)], 1.2, "#F4F5F7", 5); s and dilim([(166, 84), (166, 86), (112, 74), (112, 72)], "#F4F5F7" if i % 2 else "#1D6FD1")
    m.prism([E(a, 103) for a in A], 1, "#7FB04A", "y", 3) if 0 else m.lathe([(3, 1), (3.4, 1)], "#7FB04A"); [m.lathe([(0, 1.8), (128, 1.0)], "#D5D9DD", x, 0, z, 7) or m.box(26, 15, 2, INK, x, 126, z+1) or [m.box(4, 4, .8, "#FFF1B8", x-9+6*i, 128+6*j, z+2.4) for i in range(4) for j in range(2)] for x, z in ((-172, 40), (172, 40), (-118, -92), (118, -92))]
    m.box(66, 30, 14, "#1D6FD1", 0, 3, 100, .8); m.box(58, 20, 2, GLASSB, 0, 5, 107); [m.box(1.6, 22, 3, "#F4F5F7", -28+8*i, 4, 107) for i in range(8)]; m.box(70, 4, 18, "#F4F5F7", 0, 33, 101, .6); chev(m, 40, 9, 0, 38, 100, "#F2B91E", 5, 2); m.box(46, 14, 3, INK, 0, 36, 97.5); koru(m, None, 60, -190, 190, 60, 130, tur=("yap",), h=(9, 14), bos=lambda x, z: abs(x) < 44 or x*x+z*z > 194**2 or (x/166)**2+(z/104)**2 < 1.1); return m
def balon_a(): return balonu("balon_oto", "Mavi sarı balon", ["#1D6FD1", "#F2B91E", "#F4F5F7"])
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (dag_oto, viyaduk, ruzgar, sehir, kavsak, tunel, tarla, gunes, yapim, stadyum, balon_a)]
