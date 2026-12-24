"""Dağ Geçidi'nin ufku: karlı sivri zirve, kıvrılan geçit yolu, taş viyadük, buzul gölü, kaya iğneleri, verici zirvesi, dev şelale, bulut denizi, kale, asma köprü."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from kis import yere
C = lambda k, t, lim=9500: M(k, t, "manzara", "solid", lim)
CIM_, KAYA_, KAR_ = ["#6E9440", "#5E8238", "#7DA34C"], ["#8D949A", "#767D84", "#A0A6AA"], ["#F6FAFC", "#E2ECF2"]
LAD = ("#3B7048", "#2B5538", "#4A8258"); ALT = ("#D99A2A", "#B8741E", "#E8B040"); ATE = ("#C8542A", "#A03A1C", "#DE7436")
K = ["#8C9298", "#7A8086", "#9EA4A9", "#868C92"]
def ucam(m, h, r, x, z, y=0, leaf=LAD): ph = m.rnd.uniform(0, 1); [m.lathe([(h*a, r*q), (h*b, .05)], leaf[i % 3], x, y, z, 6, ph=ph) for i, (a, b, q) in enumerate(((.08, .52, 1.0), (.34, .78, .74), (.62, 1.0, .48)))]
def yap(R): return R.choice([LAD, LAD, LAD, ALT, ATE])
def boya(y, s, x, z, R): return R.choice(KAYA_) if s > .40 else R.choice(CIM_)
def karli(kar, kaya):
    def f(y, s, x, z, R): return R.choice(KAR_) if y > kar+14*math.sin(x*.09)+8*math.sin(z*.13) and s < .72 else R.choice(KAYA_) if y > kaya or s > .52 else R.choice(CIM_)
    return f
def tepe(x, z, cx, cz, r, h, p=1.2, q=1.2): return h*max(0, 1-math.hypot(x-cx, (z-cz)*q)/r)**p
def sirt(x, z): return abs(math.sin(x*.085+1.1*math.sin(z*.06)))*abs(math.cos(z*.09+.5))
def dag_gecit(): return dag("dag_gecit", "Geçit sıradağı", 117, 720, 260, 210, [(.16, .5, .8, .26), (.36, .5, 1.0, .28), (.58, .5, .82, .27), (.82, .5, .94, .26)], 66, 30, .58, renk=(("#4E7034", "#5E8238", "#6E9440", "#7DA34C"), ("#7E858B", "#8D949A", "#747B82"), ("#EDF3F6", "#DDE7ED", "#F6FAFC")))
def sivri_zirve():
    """Tek başına yükselen, doruğu karlı sivri dağ."""
    m = C("sivri_zirve", "Karlı sivri zirve"); f = lambda x, z: (max(tepe(x, z, 0, -30, 165, 270, 1.35), tepe(x, z, 115, -20, 100, 120), tepe(x, z, -120, -25, 105, 135), tepe(x, z, -45, 30, 90, 70))*(.86+.30*sirt(x, z)))*max(0, 1-(abs(x)/225)**6)*max(0, 1-(abs(z+10)/125)**6); arazi(m, f, 450, 260, 54, 30, karli(135, 62), .28, 0, -10); R = m.rnd
    for _ in range(90): x, z = R.uniform(-200, 200), R.uniform(20, 100); y = f(x, z); y < 46 and ucam(m, R.uniform(13, 21), R.uniform(4, 5.6), x, z-0, max(0, y-3), yap(R))
    return m
def yilan_yol():
    """Yamaca tırmanan firketeli geçit yolu."""
    m = C("yilan_yol", "Kıvrılan geçit yolu"); f = lambda x, z: max(0, 1-(abs(x)/170)**6)*max(0, 1-(abs(z)/100)**8)*(4+118*max(0, min(1, (62-z)/140))**1.05+10*math.sin(x*.05)*max(0, (40-z)/140)); arazi(m, f, 350, 210, 40, 24, boya, .22); R = m.rnd
    ys = [56, 40, 24, 8, -8, -24, -40]; P = []
    for i, z in enumerate(ys): s = 1 if i % 2 else -1; P += [(s*(-88+176*k/9), z-14*k/9) for k in range(10)]
    P = [(x, z) for x, z in P]
    for i in range(len(P)-1):
        (x0, z0), (x1, z1) = P[i], P[i+1]; L = math.hypot(x1-x0, z1-z0) or 1; nx, nz = -(z1-z0)/L*3.6, (x1-x0)/L*3.6; y0, y1 = f(x0, z0)+3.2, f(x1, z1)+3.2; a, b, c, d = (x0+nx, y0, z0+nz), (x0-nx, y0, z0-nz), (x1-nx, y1, z1-nz), (x1+nx, y1, z1+nz); Q = [a, b, c, d]; ar = sum(Q[k-1][0]*Q[k][2]-Q[k][0]*Q[k-1][2] for k in range(4)); Q = Q if ar < 0 else Q[::-1]
        m.rings([[(q[0], q[1]-4.6, q[2]) for q in Q], Q], "#A9A69C", capcol="#565C62"); m.tube([(x0+nx*1.0, y0+1.0, z0+abs(nz)), (x1+nx*1.0, y1+1.0, z1+abs(nz))], .6, "#F2EFE6", 4)
    for i in range(1, len(ys)): x = P[i*10][0]; m.lathe([(0, 1.6), (2.2, 1.6)], ["#D0382B", "#F4F5F7"][i % 2], x*1.06, f(x, ys[i])+3, ys[i], 8)
    for _ in range(120): x, z = R.uniform(-160, 160), R.uniform(-80, 84); (abs(x) > 100 or z > 66 or z < -62) and ucam(m, R.uniform(11, 18), R.uniform(3.6, 5), x, z, max(0, f(x, z)-2), yap(R))
    for x, z, w in ((-64, -72, 12), (40, -74, 14)): y = f(x, z)-1; m.box(w, 9, w*.8, "#EFE6D4", x, y, z, .3); m.X.append(m.X[-1] @ m.at(x, y+9, z).a); m.prism([(-w*.65, 0), (w*.65, 0), (0, w*.5)], w, "#A5432E", "z", -w/2); m.X.pop()
    return m
def viyaduk():
    """İki kaya arasında yüksek kemerli yol viyadüğü."""
    m = C("yuksek_viyaduk", "Yüksek yol viyadüğü"); R = m.rnd; T1, T2 = "#B9B2A2", "#A29B8C"; H = 84; n = 5; w = 44
    for i in range(n+1): x = -n*w/2+w*i; m.prism([(x-6, 0), (x+6, 0), (x+3.4, H-14), (x-3.4, H-14)], 13, T2, "z", -6.5)
    for i in range(n):
        x = -n*w/2+w*(i+.5); r = w/2-3.4; k = 9; m.prism([(x-w/2, H-22), (x-r, H-22)]+[(x-r*math.cos(math.pi*j/k), H-22+17*math.sin(math.pi*j/k)) for j in range(1, k)]+[(x+r, H-22), (x+w/2, H-22), (x+w/2, H), (x-w/2, H)], 12, T1 if i % 2 else "#C2BBAA", "z", -6)
    m.box(n*w+60, 3.4, 16, "#565C62", 0, H, 0); [m.box(n*w+60, 2.4, 1.0, "#F2EFE6", 0, H+3.4, z) for z in (-7.4, 7.4)]; [m.box(.7, 10, .7, STEEL, -100+25*i, H+3, 7) or m.blob(1.3, "#FFD98A", -100+25*i, H+13.5, 7, 0, 0) for i in range(9)]; m.box(16, 6, 5.2, "#D0382B", -34, H+4.2, 0, .5); m.box(14.6, 2.4, 5.4, "#2B4658", -34, H+7, 0); m.box(8, 3.4, 4.2, "#F2B91E", 46, H+4.2, 0, .5)
    for s in (-1, 1): katman(m, 42, 38, H-1, s*(n*w/2+36), -4, 0, 20, 7, K, .80, etek=.32, jit=.14, ust="#6E9440"); [ucam(m, R.uniform(13, 20), 5, s*(n*w/2+36)+R.uniform(-24, 24), -4+R.uniform(-20, 20), H-2, yap(R)) for _ in range(9)]
    m.prism([(-26, 60), (26, 60), (14, 10), (20, -46), (-16, -46), (-20, 10)], 1.4, "#4FA6C2", "y", 0); [ucam(m, R.uniform(13, 22), 5.2, x, R.choice([R.uniform(20, 56), R.uniform(-42, -16)]), 0, yap(R)) for x in [R.uniform(-170, 170) for _ in range(66)] if abs(x) > 27]; return m
def buzul_golu():
    """Turkuaz göl, kıyısında kırmızı çatılı han, arkada karlı duvar."""
    m = C("buzul_golu", "Dağ gölü"); f = lambda x, z: (max(tepe(x, z, -92, -58, 120, 165, 1.2), tepe(x, z, 10, -74, 125, 210, 1.3), tepe(x, z, 112, -58, 115, 150, 1.2))*(.84+.32*sirt(x, z)))*max(0, 1-(abs(x)/210)**6)*max(0, 1-(abs(z+20)/112)**6); arazi(m, f, 420, 240, 50, 28, karli(105, 38), .28, 0, -20); R = m.rnd
    m.prism([(142*math.cos(a), 44+46*math.sin(a)) for a in [2*math.pi*i/26 for i in range(26)]], 2.2, "#35B4C4", "y", 0); m.prism([(118*math.cos(a), 44+34*math.sin(a)) for a in [2*math.pi*i/22 for i in range(22)]], .3, "#58CAD4", "y", 2.2)
    for x, z, w, h in ((-104, 78, 16, 10), (-84, 86, 11, 8), (92, 82, 12, 8)): m.box(w, h, w*.7, "#EFE6D4", x, 1, z, .3); m.X.append(m.X[-1] @ m.at(x, 1+h, z).a); m.prism([(-w*.62, 0), (w*.62, 0), (0, w*.46)], w*.9, "#A5432E", "z", -w*.45); m.X.pop(); [m.box(1.6, 2.2, .3, "#FFE2A0", x+q*w*.26, 4.5, z+w*.35) for q in (-1, 1)]
    m.box(3, 1, 22, "#8A5A34", -70, 2.4, 66); m.prism([(-1, 0), (1, 0), (0, 15)], .5, "#F4F5F7", "z", 0) if 0 else None; [(m.rings([[(x+8*a, 2.4, 40+z0+2.4*b) for a, b in ((-1, 0), (-.3, 1), (.8, .5), (1, 0), (.8, -.5), (-.3, -1))][::-1], [(x+9.5*a, 5, 40+z0+3*b) for a, b in ((-1, 0), (-.3, 1), (.8, .5), (1, 0), (.8, -.5), (-.3, -1))][::-1]], c), m.prism([(x-6, 7), (x+1, 7), (x+1, 24)], .5, "#F4F5F7", "z", 40+z0), m.prism([(x+2, 7), (x+7, 7), (x+2, 20)], .5, c, "z", 40+z0)) for x, z0, c in ((-26, 0, "#D0382B"), (44, 12, "#F2B91E"))]
    for _ in range(96): a = R.uniform(0, 6.28); q = R.uniform(1.03, 1.16); x, z = 146*q*math.cos(a), 44+50*q*math.sin(a); z < 100 and ucam(m, R.uniform(12, 20), R.uniform(4, 5.4), x, z, max(0, f(x, z)-3), yap(R))
    return m
def kaya_igneleri():
    """Bulutlara uzanan çatal kaya iğneleri."""
    m = C("kaya_igneleri", "Kaya iğneleri"); R = m.rnd; f = lambda x, z: max(0, 1-(abs(x)/160)**6)*max(0, 1-(abs(z)/78)**6)*(12+34*max(0, 1-abs(x)/130)*max(0, 1-abs(z+10)/70)); arazi(m, f, 330, 164, 34, 18, boya, .28)
    for x, z, r, h in ((-96, -8, 20, 96), (-66, -20, 23, 150), (-34, -8, 19, 118), (-2, -22, 27, 206), (34, -12, 21, 158), (66, -20, 24, 130), (98, -8, 18, 92), (18, 12, 14, 84), (-50, 14, 13, 74)): katman(m, r, r*.8, h, x, z, max(0, f(x, z)-8), 9, 7, K, .16, etek=.35, jit=.20, ust="#F6FAFC" if h > 125 else K[2])
    [ucam(m, R.uniform(12, 20), R.uniform(4, 5.4), x, z, max(0, f(x, z)-2), yap(R)) for x, z in [(R.uniform(-148, 148), R.uniform(24, 68)) for _ in range(80)]]; return m
def verici_zirvesi():
    """Doruğunda dev verici kuleleri ve radar kubbesi olan zirve."""
    m = C("verici_zirvesi", "Verici zirvesi"); f = lambda x, z: max(tepe(x, z, 0, -10, 150, 120, .95), tepe(x, z, -90, 0, 90, 58), tepe(x, z, 95, -6, 95, 66))*(.88+.24*sirt(x, z))*max(0, 1-(abs(x)/180)**6)*max(0, 1-(abs(z)/98)**6) if math.hypot(x, z+10) > 22 else 104; arazi(m, f, 370, 210, 44, 26, karli(170, 48), .24); y = 103; R = m.rnd
    m.box(38, 3, 24, "#A9ADB0", 0, y, -10, .3); m.box(18, 9, 12, "#E4E8EA", -8, y+3, -9, .3); [m.box(3, 3, .3, "#FFE2A0", -14+4.4*i, y+6.5, -2.8) for i in range(4)]; m.lathe([(0, 6), (3, 6.6)]+[(3+6.6*math.sin(a), max(.1, 6.6*math.cos(a))) for a in [math.pi/2*i/5 for i in range(1, 6)]], ["#DDE3E6", "#F4F6F7", "#E8ECEE", "#F4F6F7", "#E8ECEE", "#F4F6F7"], 11, y+3, -8, 14)
    for x, z, h, w in ((-20, -14, 74, 6), (2, -18, 96, 7)): n = 4; [lattice(m, x, z, h/n, w*(1-.18*i), "#D0382B" if i % 2 == 0 else "#F4F5F7", y=y+2+h/n*i, r=.42) for i in range(n)]; m.cyl(.4, 14, "#F4F5F7", x, y+2+h, z, 6); m.blob(1.4, "#FF4A3A", x, y+17+h, z, 0, 0); [m.lathe([(0, .6), (1.6, 3.4)], "#F1F2F3", x+q*3, y+h*u, z+3, 10, "z", capcol="#D8DCDF") for u, q in ((.45, 1), (.62, -1))]
    for _ in range(84): x, z = R.uniform(-168, 168), R.uniform(10, 90); yy = f(x, z); yy < 44 and ucam(m, R.uniform(12, 19), R.uniform(4, 5.2), x, z, max(0, yy-3), yap(R))
    return m
def dev_selale():
    """Kaya amfisinden dökülen ince uzun ikiz şelale."""
    m = C("ikiz_selale", "İkiz dev şelale"); R = m.rnd
    for x, z, rx, rz, h in ((-92, -4, 46, 34, 128), (92, -6, 46, 34, 136), (0, -34, 70, 28, 146), (-44, -26, 30, 22, 118), (46, -26, 30, 22, 122)): katman(m, rx, rz, h, x, z, 0, 18, 8, K, .86, etek=.2, jit=.12, ust="#6E9440"); [ucam(m, R.uniform(13, 20), 5, x+R.uniform(-.5, .5)*rx, z+R.uniform(-.5, .5)*rz, h-1.5, yap(R)) for _ in range(8)]
    for x, y1, w in ((-13, 146, 5.4), (15, 144, 7.2)):
        for a, b, q, z in ((66, y1, 1.0, -7), (3, 68, 1.35, -1)): m.prism([(x-w*q, a), (x+w*q, a), (x+w*q*.85, b), (x-w*q*.85, b)], 9, "#94D3E4", "z", z-6); [m.box(w*q*.2, b-a-1, .8, "#EDF8FB", x-w*q*.7+w*q*1.4*k/3, a+.5, z+3.1) for k in range(4)]
        m.box(w*4, 4, 13, K[1], x, 62, -1, .6); [m.blob(R.uniform(2.6, 4.6), "#F1F9FB", x-w*1.5+w*3*k/6, 4, 4+R.uniform(0, 4), .12, 0) for k in range(7)]
    m.prism([(64*math.cos(a), 34+26*math.sin(a)) for a in [2*math.pi*i/22 for i in range(22)]], 2.4, "#4FB0CC", "y", 0); m.box(150, 1.6, 6, "#8A5A34", 0, 13, 44) ; [m.tube([(-75+150*i/14, 13+15*(abs(i-7)/7)**2+2, z) for i in range(15)], .5, "#5B3A2A", 4) for z in (41.4, 46.6)]; [m.box(3.4, 29, 9, "#8A5A34", s*75, 0, 44, .3) for s in (-1, 1)]
    [ucam(m, R.uniform(13, 21), 5.2, s*R.uniform(72, 136), R.uniform(32, 62), 0, yap(R)) for _ in range(40) for s in (R.choice((-1, 1)),)]; return m
def bulut_denizi():
    """Bulutların üstünde yüzen zirveler."""
    m = C("bulut_denizi", "Bulut denizi"); R = m.rnd
    for x, z, r, h in ((-170, -20, 56, 118), (-84, -40, 66, 170), (10, -50, 78, 222), (104, -34, 62, 156), (186, -18, 52, 108), (-30, 0, 34, 84), (60, 6, 32, 78)): katman(m, r, r*.7, h, x, z, 0, 13, 7, K, .12, etek=.25, jit=.18, ust="#F6FAFC"); h > 110 and katman(m, r*.42, r*.32, h*.30, x, z, h*.735, 11, 3, ["#F6FAFC", "#E2ECF2", "#EEF4F7"], .08, jit=.16, ust="#FFFFFF")
    for i in range(120): a = R.uniform(-1, 1); x, z = a*250, R.uniform(-60, 74); m.blob(R.uniform(12, 25), ["#FBFCFD", "#EDF1F5", "#DDE5EC"], x, 8+R.uniform(0, 14)+(6 if z < 0 else 0), z, .10, 1 if i % 3 == 0 else 0, (1.5, .62, 1.0), flat=0)
    return m
def kale():
    """Kayaya kurulu eski dağ kalesi."""
    m = C("dag_kalesi", "Kayadaki eski kale"); R = m.rnd; T1, T2, CT = "#CFC5AE", "#BBB09A", "#4A5B70"; katman(m, 74, 50, 74, 0, -10, 0, 22, 7, K, .72, etek=.45, jit=.13, ust="#6E9440"); y = 72
    def kule(x, z, r, h, c=CT): m.lathe([(0, r), (h, r), (h+1.5, r*1.2), (h+6, r*1.2)], [T1, T2, T1], x, y, z, 12); m.lathe([(0, r*1.35), (r*2.6, .1)], c, x, y+h+6, z, 12); [m.box(1.4, 4, .5, "#3A342E", x, y+h*u, z+r+.0) for u in (.35, .7)]; m.box(.4, 5, .4, DARK, x, y+h+6+r*2.5, z); m.prism([(0, 0), (6, 1.4), (0, 2.8)], .3, "#D0382B", "z", 0) if 0 else m.box(5, 2.6, .3, "#D0382B", x+2.6, y+h+8+r*2.5, z)
    [kule(x, z, r, h) for x, z, r, h in ((-42, 10, 8, 32), (40, 12, 8, 36), (-34, -30, 7, 30), (34, -30, 7, 32), (4, -14, 10, 58))]; m.box(78, 24, 5, T2, -1, y, 12, .3); [m.box(4, 4, 5.4, T1, -36+8*i, y+24, 12) for i in range(10) if i not in (4,)]; m.box(16, 28, 9, T1, -2, y, 13, .3); m.prism([(-7, 0), (3, 0), (3, 10), (-2, 15), (-7, 10)], .6, "#3A2A20", "z", 17.6) if 0 else m.X.append(m.X[-1] @ m.at(0, y, 0).a) or m.prism([(-7, 0), (3, 0), (3, 10), (-2, 15), (-7, 10)], .6, "#3A2A20", "z", 17.6); m.X.pop()
    m.box(34, 30, 22, T1, 14, y, -20, .3); m.X.append(m.X[-1] @ m.at(14, y+30, -20).a); m.prism([(-13, 0), (13, 0), (0, 14)], 38, CT, "x", -19); m.X.pop(); [m.box(2.6, 5, .4, "#FFE2A0", 4+6*i, y+16, -8.8) for i in range(4)]
    for i in range(16): a = 2.6-.19*i; q = 1.02; m.X.append(m.X[-1] @ m.at(92*q*math.cos(a), 4+4.4*i*0, 36*math.sin(a)+20, ry=0).a); m.X.pop()
    [ucam(m, R.uniform(13, 21), 5, 104*math.cos(a)*R.uniform(.86, 1.15), -6+64*math.sin(a)*R.uniform(.86, 1.1), 0, yap(R)) for a in [2*math.pi*i/54 for i in range(54)]]; [ucam(m, R.uniform(9, 14), 3.8, x, z, y-1, yap(R)) for x, z in ((-56, -4), (54, -4), (-20, 26), (22, 27), (58, 8))]; return m
def asma_kopru():
    """İki uçurum arasında çelik askılı köprü."""
    m = C("dag_asma_kopru", "Uçurum asma köprüsü"); R = m.rnd; c = "#F2F4F5"; H = 80
    for s in (-1, 1): katman(m, 56, 42, H-2, s*158, -4, 0, 20, 7, K, .84, etek=.3, jit=.13, ust="#6E9440"); [ucam(m, R.uniform(13, 21), 5, s*158+R.uniform(-32, 40), -4+R.choice((-1, 1))*R.uniform(13, 30), H-3, yap(R)) for _ in range(12)]
    m.box(330, 3, 17, "#565C62", 0, H, 0); [m.box(330, 1.6, .8, "#D0382B", 0, H+3, z) for z in (-8, 8)]
    for s in (-1, 1): [m.prism([(s*74-3 if 0 else -3, 0), (3, 0), (2, H+78), (-2, H+78)], 4, c, "z", z-2) if 0 else m.lathe([(0, 4.2), (H, 3.2), (H+76, 2.2)], [K[2], c], s*76, 0, z, 6) for z in (-10, 10)]; [m.box(4, 4, 22, c, s*76, H+y, 0, .3) for y in (30, 72)]
    for z in (-9, 9):
        f = lambda x: H+76-62*(1-(x/76)**2) if abs(x) <= 76 else H+76-70*(abs(x)-76)/80; X = [-156+13*i for i in range(25)]; [m.tube([(a, f(a), z), (b, f(b), z)], .75, "#D0382B", 5) for a, b in zip(X, X[1:])]; [m.tube([(x, f(x), z), (x, H+3, z)], .28, c, 3) for x in X if abs(x) < 150 and abs(abs(x)-76) > 4 and f(x) > H+5]
    m.prism([(-30, 60), (34, 60), (20, 8), (26, -50), (-22, -50), (-16, 8)], 1.4, "#4FA6C2", "y", 0); [ucam(m, R.uniform(13, 21), 5, s*R.uniform(40, 108), R.uniform(-44, 56), 0, yap(R)) for _ in range(40) for s in (R.choice((-1, 1)),)]; return m
def balon():
    m = C("balon_dgc", "Kırmızı çizgili balon", 1200); n = 16; L = [(4, .9), (7, 3.0), (11, 5.4), (15, 6.6), (19, 6.4), (22, 4.6), (23.6, 2.0), (24, .2)]; m.rings([[(r*math.cos(2*math.pi*i/n), y, -r*math.sin(2*math.pi*i/n)) for i in range(n)] for y, r in L], [[("#D0382B" if (i//2) % 2 else "#F4F1E8") if j not in (3, 4) else ("#23407A" if (i//2) % 2 else "#F2B91E") for i in range(n)] for j in range(len(L)-1)]); m.box(2.0, 1.5, 2.0, "#9A6A3C", 0, 0, 0, .1); m.box(2.2, .2, 2.2, "#5B3A2A", 0, 1.5, 0, .05); [m.tube([(sx*.95, 1.6, sz*.95), (sx*.7, 4.2, sz*.7)], .05, DARK, 4) for sx in (-1, 1) for sz in (-1, 1)]; m.lathe([(0, .2), (.8, .35), (1.4, .05)], "#FFB040", 0, 2.4, 0, 6); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (dag_gecit, sivri_zirve, yilan_yol, viyaduk, buzul_golu, kaya_igneleri, verici_zirvesi, dev_selale, bulut_denizi, kale, asma_kopru, balon)]
