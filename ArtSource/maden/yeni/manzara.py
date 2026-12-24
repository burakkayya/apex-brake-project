"""Maden'in ufku: basamaklı dev ocak ve turkuaz göl, kova çarklı kazıcı, kuyu kuleleri, gökkuşağı renkli dağ, kristal zirve, konveyör vadisi, altın dağı, eleme şehri, demiryolu köprüsü, maden kasabası."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ufuk import *
from ocak import kuyu, kova_carki, kristal, damper, konveyor, yigin, katman, tank, silo, baca, CEVHER, BAKIR, ALTIN, MORT, KOMUR, AHS, iskele, OR, vagon
Z = lambda m, w=430, d=180, c="#A8885A", z=0: m.box(w, 3, d, c, 0, 0, z)
CAMR = (("#4E8C58", "#3A7046", "#5F9E66"), ("#F2BE2E", "#E0A024", "#F6CE58"), ("#4E8C58", "#3A7046", "#5F9E66")); YSL = ["#0E9C8C", "#0A8478", "#1FB8A4"]; GOL = ["#2FB0B4", "#4CC6C4", "#D8F6F2"]
def agac(m, n=70, z0=62, z1=88, bos=None, f=None, x0=-205, x1=205, top=999): koru(m, f, n, x0, x1, z0, z1, top, tur=("cam", "cam", "yap"), h=(9, 15), bos=bos, col=CAMR)
def kay(m, L, ust=None, cols=CEVHER): [katman(m, rx, rz, h, x, z, 0, n, k, cols, u, etek=e, jit=.13, ust=ust) for x, z, rx, rz, h, n, k, u, e in L]
CIM_ = "#8FA848"
def dag_md(): return dag("dag_maden", "Pas rengi sıradağ", 271, 720, 260, 160, [(.12, .5, .9, .26), (.36, .5, .7, .28), (.62, .5, 1.0, .28), (.86, .5, .8, .24)], 72, 34, .66, renk=(("#8FA848", "#7E963E", "#A0B658", "#708836"), ("#B0683C", "#9A5632", "#C27C4A"), ("#D8A868", "#C89658", "#E6BC80")))
def ocak():
    """Basamak basamak inen dev açık ocak; basamaklarda damperler, dipte turkuaz göl."""
    m = C("dev_acik_ocak", "Dev açık ocak", 17000); Z(m, d=190); n = 26; R = m.rnd; C_ = [CEVHER[1], CEVHER[2], CEVHER[0], "#8E6AA8", CEVHER[4], CEVHER[0], CEVHER[2], CEVHER[1]]; ky = lambda i: 1+.05*math.sin(i*1.7)+.04*math.sin(i*.9+1); A = [math.pi*(.02+.96*i/n) for i in range(n+1)]
    for j in range(8):
        r0, r1, y = 84+15.5*j, 84+15.5*(j+1), 3+17*j
        for i in range(n):
            a, b = A[i], A[i+1]; P = lambda r, q, k: (r*math.cos(q)*ky(k)*1.02, 46-r*math.sin(q)*.62*ky(k)); (x0, z0), (x1, z1), (x2, z2), (x3, z3) = P(r0, a, i), P(r0, b, i+1), P(r1+2, b, i+1), P(r1+2, a, i); c = shade(C_[j], 1+.07*((i*7+j) % 3-1)); tb = 0 if j == 0 or i in (0, n-1) else y-2; m.rings([[(x0, tb, z0), (x0*1.03, y+17, z0*1.0-1.4), (x3, y+17, z3), (x3, tb, z3)], [(x1, tb, z1), (x1*1.03, y+17, z1*1.0-1.4), (x2, y+17, z2), (x2, tb, z2)]], [[c, shade(c, 1.2), c, c]])
    m.prism([(74*math.cos(q), -(44-44*math.sin(q))) for q in [2*math.pi*i/26 for i in range(26)]], 1.4, GOL[0], "y", 3); m.prism([(48*math.cos(q), -(44-26*math.sin(q))) for q in [2*math.pi*i/20 for i in range(20)]], .5, GOL[1], "y", 4.4); [m.box(R.uniform(10, 22), .3, 1.2, GOL[2], R.uniform(-44, 44), 4.9, R.uniform(22, 66)) for _ in range(12)]
    for j, q, c in ((1, .70, SAR), (2, .30, SAR), (3, .56, OR), (5, .42, SAR), (4, .78, "#1FA898")): a = math.pi*q; r = 84+15.5*j+9; x, z = r*math.cos(a), 46-r*math.sin(a)*.62; m.box(9, 5, 6, c, x, 3+17*j, z+2, .6); m.box(10, 3.4, 6.6, c, x+2, 8+17*j, z+2, .5); m.box(7, 2, 5, CEVHER[0], x+2, 11+17*j, z+2, .6); [m.lathe([(-3.4, 2.2), (3.4, 2.2)], INK, x+u, 3+17*j+2, z+2, 8, "z", capcol=SAR) for u in (-3, 4)]
    agac(m, 60, 84, 94); return m
def carkli():
    """Kova çarklı dev kazıcı, arkasında kömür ve toprak basamakları."""
    m = C("kova_carkli_kazici", "Kova çarklı dev kazıcı", 13000); Z(m, d=190); kay(m, [(-166, -52, 70, 34, 92, 16, 7, .9, .1), (-60, -66, 76, 28, 78, 16, 6, .9, .1), (60, -66, 80, 28, 84, 16, 6, .9, .1), (170, -52, 66, 34, 98, 16, 7, .9, .1)], CIM_); kova_carki(m, 1.72, SAR, 24, 3, 8); [yigin(m, r, h, c, x, z) for x, z, r, h, c in ((-130, 34, 34, 34, CEVHER[0]), (150, 40, 32, 36, KOMUR[0]), (182, 22, 24, 26, CEVHER[2]))]; konveyor(m, (112, 40), (186, 8), 6, OR, None, z=8); damper(m, 3.0, "#1FA898", CEVHER, -72, 3, 58, 64); agac(m, 60, 74, 92, lambda x, z: -112 < x < -34); return m
def kuyular():
    """Üç dev kuyu kulesi ve tuğla maden binaları."""
    m = C("kuyu_kuleleri", "Üç dev kuyu kulesi", 13000); Z(m, c="#93A04C"); kay(m, [(-160, -60, 74, 34, 74, 15, 6, .84, .16), (0, -76, 90, 24, 96, 16, 7, .84, .16), (166, -60, 70, 34, 82, 15, 6, .84, .16)], CIM_); [kuyu(m, h, c=c, x=x, z=z, y=3) for x, z, h, c in ((-104, 6, 118, "#2C64B8"), (0, -14, 158, KIR), (104, 6, 128, "#1F8A7A"))]
    for x, w, h, z in ((-150, 60, 24, 24), (-50, 56, 30, 22), (56, 60, 28, 22), (154, 58, 24, 24)): m.box(w, h, 28, "#B0583A", x, 3, z); m.prism([(z-15, h+3), (z+15, h+3), (z, h+13)], w+2, "#4A5560", "x", x-w/2-1); n = int(w/8); [m.prism([(x-w/2+w*(i+.5)/n-1.8, 8), (x-w/2+w*(i+.5)/n+1.8, 8), (x-w/2+w*(i+.5)/n+1.8, 15), (x-w/2+w*(i+.5)/n, 17.4), (x-w/2+w*(i+.5)/n-1.8, 15)], .8, "#FFD98A" if i % 2 else GLASSB, "z", z+14) for i in range(n)]
    baca(m, 4.6, 104, -168, 4, 3, TUGLA_); [yigin(m, r, h, c, x, z) for x, z, r, h, c in ((-100, 56, 18, 16, KOMUR[0]), (100, 56, 18, 17, CEVHER[0]))]; agac(m, 80, 60, 88, lambda x, z: 78 < abs(x) < 122); return m
TUGLA_ = "#A5432E"
def gokkusagi():
    """Şerit şerit mineral renkli dağ."""
    m = C("gokkusagi_dag", "Gökkuşağı renkli maden dağı", 11000); S_ = ["#C2453A", "#E07A3A", "#F0B548", "#E9DDB4", "#4FB09A", "#3E8AA8", "#8E6AA8", "#D8608A"]; f = lambda x, z: (142*math.exp(-((x+30)/82)**2-((z+18)/46)**2)+104*math.exp(-((x-104)/60)**2-((z+10)/42)**2)+78*math.exp(-((x+150)/52)**2-((z+4)/40)**2)+6*math.sin(x*.11+z*.08))*kenar(x, z, 220, 104)
    def renk(y, eg, x, z, R): k = y*.9+x*.30+9*math.sin(x*.05)+R.uniform(-3, 3); return "#8FA848" if y < 9 else S_[int(k/15) % 8]
    arazi(m, f, 440, 210, 66, 26, renk, .22); agac(m, 130, 52, 98, None, f, top=16); return m
def zirve():
    """Dağın içinden çıkan dev kristaller."""
    m = C("kristal_zirve", "Dev kristal zirve", 11000); Z(m, c="#93A04C", d=190); kay(m, [(0, -36, 84, 46, 62, 18, 6, .8, .2), (-132, -30, 60, 40, 84, 15, 7, .8, .18), (138, -34, 60, 40, 76, 15, 7, .8, .18), (-62, 22, 34, 24, 34, 12, 4, .8, .24), (72, 24, 32, 22, 30, 12, 4, .8, .24)], CIM_)
    for x, z, y, k, c, n in ((0, -34, 52, 112, YSL, 8), (-128, -28, 72, 62, MORT, 6), (134, -32, 66, 66, ALTIN, 6), (-62, 22, 28, 34, YSL, 5), (72, 24, 25, 30, MORT, 5)): kristal(m, x, z, y, k, [shade(c[0], 1.1), c[1], c[2]], n, .30)
    agac(m, 80, 54, 92); return m
def konv():
    """Vadiyi uçtan uca aşan konveyör ve yükleme siloları."""
    m = C("konveyor_vadisi", "Konveyör vadisi", 13000); Z(m, d=190); kay(m, [(-176, -30, 62, 50, 128, 16, 9, .86, .14), (176, -34, 62, 50, 142, 16, 9, .86, .14), (-86, -76, 60, 22, 92, 13, 7, .82, .18), (80, -78, 64, 22, 104, 13, 7, .82, .18)], CIM_)
    [m.prism([(x0, y0), (x1, y1), (x1, y1+5), (x0, y0+5)], 9, c, "z", z) or m.prism([(x0, y0+5), (x1, y1+5), (x1, y1+13), (x0, y0+13)], 7.4, "#D8DCE0", "z", z+.8) or m.prism([(x0, y0+13), (x1, y1+13), (x1, y1+15), (x0, y0+15)], 10, c, "z", z-.5) for x0, y0, x1, y1, c, z in ((-140, 112, 0, 72, SAR, -18), (0, 72, 140, 126, SAR, -18), (-130, 66, -30, 34, OR, 16))]; [m.tube([(x+sx*9, 3, -14+sz*7), (x+sx*2, h, -14+sz*3)], 1.4, CEL, 5) for x, h in ((-70, 92), (0, 72), (70, 98)) for sx in (-1, 1) for sz in (-1, 1)]; [m.box(12, 2, 10, CEL, x, h*u, -14) for x, h in ((-70, 92), (0, 72), (70, 98)) for u in (.35, .7)]
    m.box(26, 26, 22, "#3F78B8", 0, 70, -14, .6); m.box(27, 5, 23, SAR, 0, 90, -14); [m.lathe([(3, 11), (40, 11), (48, 2)], [c, shade(c, .85)], x, 0, 28, 14) or m.lathe([(24, 11.3), (32, 11.3)], BEY, x, 0, 28, 14) for x, c in ((-28, OR), (0, "#1FA898"), (28, SAR))]; [yigin(m, r, h, c, x, z) for x, z, r, h, c in ((74, 30, 28, 30, CEVHER[0]), (122, 38, 26, 26, ALTIN[1]), (-86, 40, 26, 28, KOMUR[0]), (-132, 40, 24, 26, BAKIR[0]))]; damper(m, 2.4, SAR, CEVHER, 40, 3, 64, 90); agac(m, 60, 74, 92, lambda x, z: 20 < x < 64); return m
def altin():
    """Altın damarları parlayan zirve ve ocak ağzı."""
    m = C("altin_dagi", "Altın damarlı dağ", 12000); R = m.rnd; P = [(-24, 12, 96, 156), (96, 0, 70, 104), (-134, 2, 64, 92)]; f = lambda x, z: max(h*max(0, 1-math.hypot((x-cx), (z+26-cz)*1.5)/w) for cx, cz, w, h in P)*kenar(x, z, 220, 100)*(1+.10*math.sin(x*.19)*math.cos(z*.23))
    def renk(y, eg, x, z, R): v = math.sin(x*.11+y*.05+2*math.sin(y*.06)); return "#8FA848" if y < 8 else ALTIN[R.randrange(3)] if abs(v) < .13 and y > 14 else R.choice(["#9A6A4A", "#8A5A3E", "#AC7A56"]) if y < 118 else R.choice(["#E9DDC4", "#DCCDB0"])
    arazi(m, f, 440, 200, 62, 26, renk, .28); y = 3; m.prism([(-40, 0), (0, 0), (0, 22), (-6, 32), (-34, 32), (-40, 22)], 4, "#1B1512", "z", 44); [m.box(5, 30, 8, AHS[0], x, 0, 46) for x in (-42, 2)]; m.box(58, 6, 9, AHS[1], -20, 30, 46); m.prism([(-34, -48), (-6, -48), (2, -100), (-42, -100)], 1, "#8F8478", "y", .6); [m.box(2, 1.4, 50, "#5B636B", -20+s*5, 1.4, 74) for s in (-1, 1)]; [m.box(9, 6, 8, "#4A5560", -20, 3, z, .5) or m.blob(4, ALTIN, -20, 10, z, .2, 0, (1.2, .8, 1)) for z in (58, 72, 86)]; agac(m, 130, 50, 96, lambda x, z: -48 < x < 8, f, top=12); return m
def sehir():
    """Kat kat eleme tesisi; eğimli hatlar, silolar, ışıklı camlar."""
    m = C("eleme_sehri", "Kademeli eleme şehri", 13000); Z(m); kay(m, [(-170, -66, 66, 28, 104, 14, 7, .84, .16), (0, -80, 96, 20, 132, 15, 9, .84, .14), (170, -66, 66, 28, 112, 14, 7, .84, .16)], CIM_); K = ["#3F78B8", "#D8A23A", "#C2553A", "#E9E2D3", "#2E8B8B"]
    for i, (x, w, h, z) in enumerate(((-104, 58, 44, -20), (-52, 50, 74, -28), (2, 56, 104, -32), (56, 50, 80, -28), (108, 56, 52, -20), (-76, 40, 26, 14), (-22, 44, 40, 10), (32, 44, 46, 10), (86, 40, 28, 14))):
        c = K[i % 5]; m.box(w, h, 34, c, x, 3, z); m.prism([(x-w/2-1, h+3), (x+w/2+1, h+3), (x+w/2+1, h+13), (x-w/2-1, h+5)], 36, "#4A5560", "z", z-18); [m.box(w*.8, 3.4, .8, "#FFD98A" if j % 2 else GLASSB, x, 9+11*j, z+17) for j in range(max(1, int(h/12)))]
    [konveyor(m, a, b, 5, SAR, None, "#D8DCE0", z) for a, b, z in (((-196, 12), (-66, 78), 4), ((196, 12), (72, 84), 4))]; [m.lathe([(3, 10), (34, 10), (42, 2)], [BEY, c], x, 0, 46, 13) for x, c in ((-130, OR), (-106, "#1FA898"), (112, SAR), (136, KIR))]; [yigin(m, r, h, c, x, z) for x, z, r, h, c in ((-46, 50, 22, 22, CEVHER[0]), (0, 54, 22, 20, BAKIR[0]), (46, 50, 22, 24, ALTIN[1]))]; agac(m, 60, 72, 88); return m
def kopru():
    """Kızıl vadide cevher treni taşıyan kereste köprü."""
    m = C("cevher_treni_koprusu", "Cevher treni köprüsü", 16000); Z(m, d=190); kay(m, [(-172, -10, 66, 46, 100, 16, 7, .9, .12), (172, -14, 66, 46, 100, 16, 7, .9, .12), (-70, -78, 70, 20, 122, 14, 8, .84, .14), (72, -78, 70, 20, 140, 14, 9, .84, .14)], CIM_); L, H = 236, 94
    for i in range(13):
        x = -L/2+L*i/12; [m.tube([(x, 3, -8+s*(6+H*.13)), (x, H, -8+s*5)], 1.5, AHS[0], 4) for s in (-1, 1)]; [m.box(1.6, 1.6, 2*(5+H*.13*(1-u)), AHS[1], x, H*u, -8) for u in (.3, .55, .8)]
        if i < 12: [m.box(L/12, 1.4, 1.4, AHS[2], x+L/24, H*u, -8+s*(5+H*.13*(1-u))) for u in (.3, .55, .8) for s in (1,)]; m.tube([(x, H*.3, 6.6), (x+L/12, H*.8, -.6)], .7, AHS[1], 4)
    m.box(L+40, 3, 15, AHS[0], 0, H, -8); m.box(L+40, 1, 1, "#5B636B", 0, H+3, -4); y = H+4
    for i in range(8): x = -76+21*i; c = ["#4A5560", "#A5432E", "#3F78B8"][i % 3]; m.box(18, 8, 10, c, x, y+3, -8, .5); [m.blob(3.6, [ALTIN, BAKIR, CEVHER][i % 3], x-5+5*q, y+12, -8, .2, 0, (1.1, .8, 1)) for q in range(3)]; [m.lathe([(-5.4, 2), (5.4, 2)], INK, x+q, y+2, -8, 8, "z", capcol=CEL) for q in (-5, 5)]
    m.box(20, 9, 10, SAR, 94, y+3, -8, .6); m.box(9, 8, 9.6, INK, 90, y+12, -8, .4); m.box(9.4, 3.6, 10, GLASSB, 90, y+14, -8); [m.lathe([(-5.4, 2), (5.4, 2)], INK, 94+q, y+2, -8, 8, "z", capcol=CEL) for q in (-6, 6)]; m.prism([(-24, -20), (24, -20), (44, -94), (-44, -94)], 1, GOL[0], "y", 3); [m.box(m.rnd.uniform(8, 18), .3, 1.2, GOL[2], m.rnd.uniform(-24, 24), 4, m.rnd.uniform(30, 90)) for _ in range(10)]; agac(m, 90, 40, 92, lambda x, z: abs(x) < 48); return m
def kasaba():
    """Yamaca dizilmiş renkli madenci kasabası."""
    m = C("madenci_kasabasi", "Renkli madenci kasabası", 14000); f = lambda x, z: (92*max(0, min(1, (48-z)/112)) ** 1.1+(48+16*math.sin(x*.03))*math.exp(-((z+72)/26)**2)+3*math.sin(x*.07))*kenar(x, z, 222, 100); arazi(m, f, 440, 204, 44, 20, lambda y, e, x, z, R: R.choice(["#8FA848", "#9CB654", "#80983E"]) if y < 88 else R.choice(CEVHER[:3]), .28); D_ = ["#D8554A", "#F0B548", "#3F9A9A", "#E9DDC4", "#5A86C0", "#E07A3A", "#8E6AA8"]; R = m.rnd
    for j in range(5):
        z = 40-24*j
        for i in range(13): x = -166+27.5*i+(13 if j % 2 else 0)+R.uniform(-3, 3); abs(x) < 190 and not (j == 3 and 40 < x < 92) and ev(m, x, f(x, z), z, R.uniform(13, 17), R.uniform(9, 14), 11, 0, D_[(i*3+j) % 7], ["#5B3A30", "#4A5560", "#A5432E"][(i+j) % 3])
    kuyu(m, 82, c=KIR, x=64, z=-34, y=f(64, -34)-2); x, z = -58, -8; y = f(x, z); m.box(11, 34, 11, "#E9DDC4", x, y-2, z); m.lathe([(0, 9), (18, .4)], "#3F9A9A", x, y+32, z, 4, ph=math.pi/4); m.lathe([(0, 3.4), (.5, 3.4)], BEY, x, y+24, z+5.5, 12, "z", capcol=BEY); agac(m, 120, -60, 92, lambda x, z: -70 < z < 50 and R.random() < .82, f, top=999); return m
def balon_a(): return balonu("balon_maden", "Turuncu turkuaz balon", [OR, BEY, "#1FA898"])
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (dag_md, ocak, carkli, kuyular, gokkusagi, zirve, konv, altin, sehir, kopru, kasaba, balon_a)]
