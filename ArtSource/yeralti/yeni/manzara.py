"""Yer altının ufku: kristal katedral, büyük şelale, obruk bahçesi, su çarkları, mantar ormanı, kaya şehri, gayzer alanı, damlataş salonu, dev geot, uçurum köprüsü."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ufuk import *
from magara import *
Z = lambda m, w=430, d=180, c="#4E7A78", z=0: m.box(w, 3, d, c, 0, 0, z)
def kay(m, L, ust=None, cols=TAS): [katman(m, rx, rz, h, x, z, 0, n, k, cols, u, etek=e, jit=.13, ust=ust) for x, z, rx, rz, h, n, k, u, e in L]
YU = "#4F9A6C"
def mant(m, L): [isilti(m, h, r, c, x, z, 3, n=11) for x, z, h, r, c in L]
def kucuk(m, n, z0, z1, bos=None, x0=-200, x1=200, y=3):
    """Önde küçük ışıyan mantar ve dikit kuşağı."""
    R = m.rnd; k = 0
    while k < n:
        x, z = R.uniform(x0, x1), R.uniform(z0, z1)
        if bos and bos(x, z): k += .2; continue
        k += 1; R.random() < .55 and (dikit(m, R.uniform(9, 20), R.uniform(2.4, 4), x, z, y, n=6), 1) or isilti(m, R.uniform(6, 13), R.uniform(3.4, 6), [TUR, MOR, TUR, KEH, PEM][int(k) % 5], x, z, y, n=8)
def gol(m, w, d, z=50, x=0): m.prism([(x+w*math.cos(a)*(1+.06*math.sin(3*a)), -(z-d*math.sin(a))) for a in [2*math.pi*i/26 for i in range(26)]], 1.2, SU[0], "y", 2.6); m.prism([(x+w*.62*math.cos(a), -(z-d*.6*math.sin(a))) for a in [2*math.pi*i/20 for i in range(20)]], .5, SU[1], "y", 3.7); R = m.rnd; [m.box(R.uniform(8, 20), .3, 1.1, SU[2], x+R.uniform(-w*.6, w*.6), 4.2, z+R.uniform(-d*.6, d*.6)) for _ in range(12)]
def duvar(): return dag("dag_yeralti", "Yosunlu mağara duvarı", 331, 720, 260, 190, [(.10, .5, .9, .26), (.34, .5, 1.0, .26), (.60, .5, .85, .26), (.86, .5, 1.0, .24)], 72, 34, .7, renk=(("#4F9A6C", "#3F865C", "#5FAA7A", "#357850"), ("#4E6480", "#42566E", "#5A7290"), ("#6E86A0", "#5E7690", "#8098B0")))
def katedral():
    """Yan yana dev kristal kuleler; ortadaki en yüksek."""
    m = C("kristal_katedral", "Kristal katedral", 9000); Z(m, d=190); kay(m, [(-160, -50, 70, 34, 66, 15, 6, .84, .16), (0, -64, 96, 30, 44, 16, 4, .84, .18), (160, -50, 70, 34, 74, 15, 6, .84, .16)], YU)
    for x, z, y, k, c, n in ((0, -30, 14, 168, TUR, 7), (-74, -20, 10, 112, MOR, 6), (74, -22, 10, 122, MOR, 6), (-136, -10, 8, 84, TUR, 5), (138, -10, 8, 78, PEM, 5), (-38, 14, 3, 54, PEM, 5), (40, 16, 3, 60, TUR, 5)): kristal(m, x, z, y, k, c, n, .20)
    gol(m, 120, 24, 58); kucuk(m, 34, 40, 90, lambda x, z: abs(x) < 124); return m
def selale_b():
    """Duvarın tepesinden göle dökülen üç katlı büyük şelale."""
    m = C("yeralti_selalesi", "Büyük yer altı şelalesi", 9000); Z(m, d=190); kay(m, [(-92, -40, 74, 44, 176, 16, 11, .90, .08), (92, -40, 74, 44, 164, 16, 11, .90, .08), (0, -72, 64, 22, 160, 14, 10, .94, .06), (-178, -20, 48, 42, 118, 13, 8, .84, .14), (178, -20, 48, 42, 128, 13, 8, .84, .14), (0, -30, 34, 24, 52, 13, 4, .88, .12)], YU)
    selale(m, 44, 110, 0, 50, -46, 6, 13); selale(m, 40, 48, 0, 4, -6, 6, 11); [selale(m, 12, h, x, 4, z, 4, 4) for x, h, z in ((-150, 96, 16), (150, 104, 16))]; gol(m, 150, 36, 52); [m.blob(r, ["#DDF6F2", "#C8ECE8", "#EEFCFA"], x, y, z, .12, 1, (1.3, .7, 1)) for r, x, y, z in ((13, -18, 8, 14), (15, 14, 9, 14), (10, 34, 7, 18), (9, -38, 7, 18))]; kucuk(m, 26, 30, 92, lambda x, z: abs(x) < 156); return m
def obruk():
    """Tavandaki açıklıktan gün ışığı alan yeşil ada."""
    m = C("obruk_bahcesi", "Gün ışığı alan obruk bahçesi", 11000); Z(m, d=190); kay(m, [(-164, -48, 62, 38, 128, 15, 8, .84, .14), (164, -48, 62, 38, 138, 15, 8, .84, .14), (-78, -76, 60, 20, 100, 13, 7, .84, .16), (78, -76, 60, 20, 112, 13, 7, .84, .16), (0, -20, 78, 42, 40, 18, 4, .78, .2)], "#7ACB5A"); gol(m, 168, 60, 30) ; kay(m, [(0, -18, 80, 44, 42, 18, 4, .78, .16)], "#86D65E"); R = m.rnd
    for i in range(46): a = 2.4*i; q = math.sqrt((i+.5)/46); x, z = 60*q*math.cos(a), -18+32*q*math.sin(a); r = R.uniform(6, 9)*(1.25 if i < 8 else 1); y = 42; m.cyl(1.1, 9, KABUK, x, y-1, z, 5); m.blob(r, [["#6CC84A", "#54AE3C", "#8ADA5C"], ["#F2BE2E", "#E0A024", "#F6CE58"], ["#54AE3C", "#3E9234", "#6CC84A"]][i % 3], x, y+8+r*.6, z, .16, 0 if i % 3 else 1, (1, .9, 1))
    [selale(m, 9, 40, x, 3, z, 3, 3) for x, z in ((-34, 25), (30, 26))]; kucuk(m, 22, 50, 92, lambda x, z: abs(x) < 170); return m
def carklar():
    """Kanyon boyunca dizilmiş dev su çarkları ve su yolu."""
    m = C("dev_su_carklari", "Dev su çarkları", 11000); Z(m, d=190); kay(m, [(-150, -66, 72, 28, 142, 15, 9, .88, .12), (0, -78, 88, 22, 128, 15, 8, .88, .12), (150, -66, 72, 28, 150, 15, 9, .88, .12)], YU); [cark(m, r, 13, x, r+4, 6, AHS, 10, 20) for x, r in ((-104, 40), (0, 56), (104, 44))]; m.box(410, 4, 16, AHS[0], 0, 118, -20); m.box(410, 3, 11, SU[1], 0, 121, -20); [m.box(5, 116, 5, AHS[1], x, 3, -20) for x in (-186, -52, 52, 186)]; [selale(m, 11, h, x, y, -10, 3, 4) for x, y, h in ((-104, 84, 36), (0, 114, 6), (104, 92, 28))]
    for x, c in ((-52, "#C2552E"), (52, "#1E8E88")): m.box(30, 30, 24, "#8A5A34", x, 3, 12, .3); m.prism([(-3, 33), (27, 33), (12, 48)], 34, c, "x", x-17); [m.box(4, 7, .8, "#FFC95E", x+dx, y, 24.2) for dx in (-9, 0, 9) for y in (9, 21)]
    gol(m, 160, 26, 62); kucuk(m, 26, 40, 92, lambda x, z: abs(x) < 164); return m
def orman_():
    """Ağaç boyunu aşan ışıyan mantar ormanı."""
    m = C("mantar_ormani", "Dev mantar ormanı", 13500); Z(m, d=190); kay(m, [(-170, -66, 60, 28, 86, 14, 6, .84, .16), (0, -80, 100, 20, 70, 15, 5, .84, .16), (170, -66, 60, 28, 96, 14, 6, .84, .16)], YU); mant(m, [(0, -20, 128, 62, TUR), (-84, -14, 98, 44, MOR), (86, -16, 108, 48, PEM), (-150, 0, 74, 34, TUR), (150, 0, 70, 34, KEH), (-44, 24, 58, 26, KEH), (46, 26, 52, 25, MOR), (-112, 34, 42, 20, PEM), (112, 34, 44, 21, TUR), (0, 46, 32, 16, MOR), (-184, 40, 40, 18, MOR), (184, 40, 38, 18, MOR)])
    [m.lathe([(0, 7), (4, 7)], "#FFC95E", x, y, z, 9) for x, y, z in ()]; [fener(m, x, h, z, 16) for x, h, z in ((-24, 3, 60), (24, 3, 60))]; kucuk(m, 46, 44, 92); return m
def sehir_():
    """Duvara oyulmuş kat kat ışıklı kaya şehri."""
    m = C("isikli_kaya_sehri", "Işıklı kaya şehri", 14500); Z(m, d=190); kay(m, [(-150, -56, 78, 34, 146, 15, 9, .88, .12), (0, -70, 100, 30, 172, 17, 10, .88, .12), (150, -56, 78, 34, 138, 15, 9, .88, .12)], YU); D_ = ["#D8743A", "#E2B45E", "#2F8E90", "#C9B79A", "#B8503A", "#5A7EC0"]; R = m.rnd
    for j in range(5):
        y, z = 3+26*j, 22-13*j; w = 178-20*j; m.box(2*w, 26 if j else 4, 20, TAS[j % 4], 0, y-26 if j else 3, z-8, .6)
        for i in range(int(2*w/25)): x = -w+13+25*i+R.uniform(-2, 2); h = R.uniform(14, 23); c = D_[(i*5+j) % 6]; m.box(18, h, 13, c, x, y, z-6, .4); m.box(19.6, 1.6, 14.6, KIREC[2], x, y+h, z-6, .3); [m.box(3.0, 4.6, .8, "#FFC95E", x+dx, y+dy, z+.9) for dx in (-5, 0, 5) for dy in ((3, 11) if h > 17 else (5,))]
    m.lathe([(0, 17), (40, 15), (42, 19), (46, 19), (66, 2)], [KIREC[1], KIREC[2], KIREC[2], "#1E8E88"], 0, 133, -52, 12); [m.box(3, 10, .8, "#FFC95E", x, 148, -36.6) for x in (-6, 0, 6)]; gol(m, 150, 20, 66); kucuk(m, 26, 46, 92, lambda x, z: abs(x) < 156); return m
def gayzer():
    """Kademeli havuzlar ve yükselen su sütunları."""
    m = C("gayzer_vadisi", "Gayzer vadisi", 11000); Z(m, d=190, c="#8E9A84"); kay(m, [(-168, -62, 64, 30, 116, 14, 8, .86, .14), (0, -80, 96, 20, 92, 15, 6, .86, .14), (168, -62, 64, 30, 126, 14, 8, .86, .14)], YU)
    for x, z, r, h in ((-98, -4, 44, 26), (6, -18, 56, 38), (108, -4, 42, 24), (-46, 32, 34, 12), (60, 32, 34, 14), (-134, 44, 28, 8), (140, 44, 28, 9), (4, 58, 32, 6)): m.lathe([(0, r*1.05), (h, r*.92), (h, r*.80), (h-2, r*.78)], [KIREC[1], KIREC[2], KIREC[0]], x, 2, z, 17); m.lathe([(h-2, r*.79), (h-1, r*.78)], SU[1], x, 2, z, 17, capcol=SU[1] if r > 30 else SU[0])
    for x, z, y, h, r in ((6, -18, 38, 104, 6.4), (-98, -4, 26, 74, 5), (108, -4, 24, 84, 5)): m.lathe([(0, r*1.5), (h*.4, r), (h, r*1.7)], [SU[2], "#EFFFFC"], x, y, z, 9); [m.blob(q, ["#EAF6F4", "#D8ECEA", "#F6FFFE"], x+dx, y+h+dy, z, .14, 1) for q, dx, dy in ((r*2.4, 0, 2), (r*2.0, -r*2.1, r), (r*2.1, r*2.0, r*1.4), (r*1.9, r*.3, r*3.0))]
    kucuk(m, 26, 60, 92, lambda x, z: abs(x) < 170 and z < 78); return m
def salon():
    """Yerden tavana dev sütunlar, aralarında ışıklı göl."""
    m = C("damlatas_salonu", "Damlataş salonu", 9000); Z(m, d=190); kay(m, [(-176, -64, 56, 28, 130, 14, 8, .86, .14), (0, -82, 100, 18, 110, 15, 7, .86, .14), (176, -64, 56, 28, 140, 14, 8, .86, .14)]); [sutun(m, h, r, x, z, 2, c=KIREC if i % 2 else ["#7A92AC", "#66809C", "#8EA4BC", "#728AA6"], n=12) for i, (x, z, h, r) in enumerate(((-118, -20, 210, 17), (-62, -40, 220, 19), (0, -58, 226, 21), (62, -40, 220, 19), (118, -20, 210, 17), (-160, 10, 196, 14), (160, 10, 196, 14)))]; [dikit(m, h, r, x, z, 2, c=KIREC, n=9) for x, z, h, r in ((-88, 14, 62, 12), (86, 14, 70, 13), (-32, -10, 48, 10), (34, -8, 54, 10), (-138, 40, 44, 10), (138, 40, 40, 9))]; gol(m, 128, 34, 44); [kristal(m, x, z, 2, k, c, 5, .3) for x, z, k, c in ((-108, 48, 28, TUR), (108, 48, 30, MOR), (0, -24, 34, TUR))]; kucuk(m, 30, 40, 92, lambda x, z: abs(x) < 132); return m
def geot():
    """Yarılmış dev küre taş; içi ametist kristal dolu."""
    m = C("dev_geot", "Dev ametist geotu", 12000); Z(m, d=190); kay(m, [(-168, -58, 62, 32, 110, 14, 7, .84, .16), (0, -82, 96, 18, 84, 15, 5, .84, .16), (168, -58, 62, 32, 120, 14, 7, .84, .16)], YU); cy, r = 84, 88; n = 24
    P = lambda q, zz: [(q*math.cos(a)*(1+.05*math.sin(3*a+1)), cy+q*math.sin(a)*(.95+.04*math.sin(5*a)), zz) for a in [2*math.pi*i/n for i in range(n)]]; m.rings([P(r*.55, -62), P(r*.9, -44), P(r, -14), P(r*1.0, 14), P(r*.90, 20), P(r*.80, 8), P(r*.55, -16), P(r*.10, -26)], [[TAS[(i+j) % 4] for j in range(n)] for i in range(3)]+[KIREC[2], KEH[2], MOR[2], MOR[0], MOR[1]][:4]); R = m.rnd
    for i in range(54):
        a, q = R.uniform(0, 6.28), math.sqrt(R.random())*.78; x, y = r*q*math.cos(a), cy+r*q*math.sin(a)*.95; h = R.uniform(16, 32)*(1.15-.5*q)
        with m.at(x, y, -20+24*q*q, rx=90-22*q*math.sin(a), ry=0, rz=0): m.lathe([(0, h*.17), (h*.74, h*.19), (h, .2)], [MOR[i % 3], [MOR[2], PEM[2], "#D8A8FF"][i % 3]], 0, 0, 0, 6)
    [tas(m, q, x, z, 2) for q, x, z in ((20, -76, 14), (22, 76, 14), (12, -42, 26), (12, 44, 26))]; kucuk(m, 44, 34, 92); return m
def kopru():
    """Uçurumu aşan taş kemerli köprü, fenerler, altta nehir."""
    m = C("ucurum_koprusu", "Fenerli uçurum köprüsü", 11000); Z(m, d=190); kay(m, [(-168, -10, 62, 52, 126, 16, 8, .90, .10), (168, -14, 62, 52, 126, 16, 8, .90, .10), (-76, -80, 66, 18, 148, 14, 9, .86, .12), (76, -80, 66, 18, 160, 14, 9, .86, .12)], YU); H = 112
    for i in range(4):
        x = -84+56*i; m.box(11, H-24, 18, KIREC[1], x-28 if 0 else x, 3, -8, .5)
    for i in range(5): x0 = -112+56*i-28+28; pts = [(x0-22.5*math.cos(math.pi*j/10), H-30+22.5*math.sin(math.pi*j/10)) for j in range(11)]; [m.prism([(a[0], a[1]), (b[0], b[1]), (b[0], H), (a[0], H)], 18, KIREC[(j+i) % 3], "z", -17) for j, (a, b) in enumerate(zip(pts, pts[1:]))]; m.box(11, 30, 18, KIREC[1], x0+28, H-30, -8)
    m.box(300, 5, 22, KIREC[2], 0, H, -8, .4); [m.box(300, 4, 1.6, KIREC[0], 0, H+5, -8+s*10) for s in (-1, 1)]; [m.box(2, 14, 2, INK, -126+42*i, H+5, 3) or fener(m, -126+42*i, H+19, 3, 12) for i in range(7)]; [m.prism([(x-9, -20+0), (x+9, -20)], 1, SU[0], "y", 3) for x in ()]; selale(m, 34, 116, 0, 4, -56, 5, 9); m.prism([(-26, 50), (26, 50), (64, -94), (-64, -94)], 1, SU[0], "y", 3); [m.box(m.rnd.uniform(8, 20), .3, 1.2, SU[2], m.rnd.uniform(-34, 34), 4, m.rnd.uniform(-20, 90)) for _ in range(12)]; [m.blob(r, ["#DDF6F2", "#C8ECE8"], x, 8, -44, .12, 1, (1.3, .7, 1)) for r, x in ((11, -12), (12, 12))]; kucuk(m, 34, 42, 92, lambda x, z: abs(x) < 66); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (duvar, katedral, selale_b, obruk, carklar, orman_, sehir_, gayzer, salon, geot, kopru)]
