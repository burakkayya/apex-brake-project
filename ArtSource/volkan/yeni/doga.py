"""Volkan doğası: yanmış ağaçlar, liken tutmuş bazalt, sütun öbekleri, lav deresi, eğrelti, kor taşları."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from volkan import *
D = lambda k, t, lim=2400, tough="topple": M(k, t, "doğa", tough, lim)
YES = ["#7FA83A", "#648C2E", "#4B6E26", "#33501D"]; KIZ = ["#D8642A", "#B84E1E", "#8E3A18", "#66280F"]
def yanik_agac(): m = D("yanik_agac", "Yanmış ağaç"); yanik(m, 7.4, g=.26, n=8); tas(m, .5, .5, .3); return m
def yanik_kor(): m = D("yanik_kor", "Dibi kor tutan ağaç"); yanik(m, 6.2, g=.28, n=7, kor=True); [tas(m, .3, x, z, c=KOYU) for x, z in ((.7, .3), (-.6, .4))]; return m
def yanik_cam(): 
    m = D("yanik_cam", "Yanmış çam"); m.lathe([(0, .24), (9.0, .03)], "#3A3230", n=7); R = m.rnd
    for i in range(16): a = 2.4*i; y = 1.8+.42*i; L = (9.2-y)*.26; m.tube([(0, y, 0), (L*math.cos(a), y-L*.25, L*math.sin(a))], [.07, .012], "#4A403C", 4)
    return m
def yanik_obek(): m = D("yanik_obek", "Yanmış ağaç öbeği", 5000, "solid"); [yanik(m, h, x, z, 0, g, n) for h, x, z, g, n in ((8.0, 0, 0, .26, 7), (6.2, 2.2, .8, .22, 6), (7.0, -2.2, .5, .22, 6), (4.0, .8, 2.0, .16, 5))]; [tas(m, r, x, z) for x, z, r in ((1.2, 1.0, .6), (-1.2, 1.3, .5))]; return m
def dirilen(): m = D("dirilen_agac", "Yeniden yeşeren ağaç", 2600); yaprakli(m, 6.4, 2.0, YES, n=6, g=.22); [lavtas(m, .4, .9, .4)]; return m
def kizil(): m = D("kor_agaci", "Kor yapraklı ağaç", 2800); yaprakli(m, 6.8, 2.1, KIZ, n=7, g=.22); return m
def kizil_cam(): m = D("volkan_cami", "Volkan çamı"); cam(m, 8.6, 1.9, kat=7, leaf=["#5E8A4A", "#476E3A", "#33542C", "#223C1E"]); return m
def egreltiler(): m = D("lav_egreltisi", "Lav eğreltileri", 2200, "break"); [egrelti(m, x, z, 0, r, 9, YES[:2]) for x, z, r in ((0, 0, .9), (1.0, .4, .65), (-.9, .4, .6))]; return m
def cali(): m = D("kor_calisi", "Kızıl funda", 1200, "break"); [m.blob(r, KIZ, x, r*.6, z, .19, 1, (1.15, .8, 1), flat=0) for r, x, z in ((.8, 0, 0), (.6, .95, .2), (.5, -.85, .25))]; return m
def ot(): m = D("ot_volkan", "Volkan otu", 700, "break"); [grass(m, 9, .65, .45, x=x, z=z, col=LIKEN) for x, z in ((0, 0), (.7, .3), (-.6, .35))]; tas(m, .28, .3, -.3); return m
def kaya(): m = D("bazalt_kaya", "Bazalt kayası", 900, "solid"); [tas(m, r, x, z) for x, z, r in ((0, 0, 1.0), (1.2, .4, .55), (-1.0, .4, .45))]; return m
def liken(): m = D("likenli_kaya", "Likenli kaya", 1100, "solid"); tas(m, 1.4); m.blob(1.18, ["#8FB23E", "#7A9A34"], 0, 1.06, -.05, .13, 1, (1.15, .32, .95)); tas(m, .7, 1.7, .5); m.blob(.55, "#C9B23A", 1.7, .52, .48, .13, 0, (1.15, .32, .95)); return m
def kor_kaya(): m = D("kor_kaya", "Kor çatlaklı kaya", 1500, "solid"); lavtas(m, 1.5); lavtas(m, .75, 1.9, .6); tas(m, .4, -1.6, .8, c=KOYU); return m
def sutun_obek(): m = D("sutun_obegi", "Bazalt sütun öbeği", 2600, "solid"); sutunlar(m, 6, 3, .62, lambda x, z: max(.6, 5.2-1.05*abs(x)-.9*abs(z)+.8*math.sin(x*3.1+z*5)), ust=lambda h: "#86A83C" if h > 3.4 else None); return m
def sutun_duvar(): m = D("sutun_duvari", "Bazalt sütun duvarı", 5200, "solid"); sutunlar(m, 12, 4, .66, lambda x, z: 6.6+1.4*math.sin(x*.8)+.7*math.sin(x*4+z*3)-1.5*(z+1.2)*(z > -.4), ust=lambda h: "#7E9E38" if h > 5.6 else None); [tas(m, r, x, 2.9) for x, r in ((-4.4, .7), (-1.2, .5), (2.8, .8))]; return m
def sutun_yikik(): m = D("devrik_sutun", "Devrilmiş sütunlar", 1500, "break"); [m.lathe([(-L, .5), (L, .5)], BAZ[i % 4], x, y, z, 6, "x", capcol=KULR[i % 3], ph=0) for i, (x, y, z, L) in enumerate(((0, .45, 0, 2.2), (.5, .45, 1.0, 1.7), (-.2, 1.25, .5, 1.6)))]; sutun(m, .55, 1.6, -2.9, .2); sutun(m, .55, .9, -2.9, 1.2); return m
def lav_deresi():
    m = D("lav_deresi", "Lav deresi", 2600, "solid"); P = [(-4.4, -.2), (-2.6, -.9), (-.6, -.2), (1.4, -.9), (3.0, -.3), (4.4, -.8)]; akinti(m, P, 2.0, .14); R = m.rnd; [tas(m, R.uniform(.35, .6), x+R.uniform(-.4, .4), z+s*R.uniform(1.15, 1.4), c=KOYU) for x, z in [(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t) for a, b in zip(P, P[1:]) for t in (0, .5)] for s in (-1, 1)]; [tas(m, .3, x, z, .05, c=KOYU) for x, z in ((-1.6, -.5), (2.2, -.6))]; return m
def lav_selale():
    """Bazalt basamaktan dökülen küçük lav şelalesi."""
    m = D("lav_selalesi_k", "Küçük lav şelalesi", 4200, "solid"); sutunlar(m, 9, 3, .8, lambda x, z: (5.8 if abs(x) > 1.4 else 5.2)+.6*math.sin(x*2.2+z*3)-.9*(z > .7)*(abs(x) > 1.4)*2, z0=-1.2); m.prism([(-1.0, .2), (1.0, .2), (.85, 5.5), (-.85, 5.5)], .4, LAV[0], "z", .75); m.prism([(-.6, .2), (.6, .2), (.5, 5.5), (-.5, 5.5)], .12, LAV[1], "z", 1.15); m.prism([(-.2, .2), (.3, .2), (.2, 5.5), (-.15, 5.5)], .10, LAV[2], "z", 1.27); m.lathe([(0, 2.6), (.2, 2.4)], KOYU[1], 0, 0, 2.4, 12, capcol=LAV[0]); m.lathe([(.2, 1.5), (.24, 1.45)], LAV[1], 0, 0, 2.3, 10, capcol=LAV[1]); [tas(m, m.rnd.uniform(.35, .6), 2.6*math.cos(a), 2.4+2.5*math.sin(a), c=KOYU) for a in (-.2, .3, .8, 1.3, 1.8, 2.3, 2.8, 3.3)]; return m
def kemer_k(): m = D("lav_tuneli", "Küçük lav tüneli", 1600, "solid"); kemer(m, 6.0, 4.4, 1.3, 2.2, KOYU, n=10, kalin=1.8); m.blob(.8, "#86A83C", .4, 4.6, 0, .14, 1, (1.7, .35, .9)); [tas(m, r, x, z) for x, z, r in ((-3.6, 1.0, .55), (3.5, 1.2, .6))]; m.tube([(-1.4, 4.1, 1.2), (-1.35, 3.2, 1.25)], [.12, .02], LAV[1], 5); return m
def kaya_sivri(): m = D("lav_igneleri", "Sivri lav kayaları", 1300, "solid"); [katman(m, r, r*.8, h, x, z, 0, 7, 3, KOYU, .30, etek=.22, jit=.2) for x, z, r, h in ((0, 0, 1.5, 5.4), (1.7, .4, 1.0, 3.2), (-1.5, .5, .9, 2.4))]; return m
def devrik(): m = D("devrik_yanik", "Devrik yanık kütük", 1600, "break"); m.lathe([(-2.8, .36), (2.6, .20)], ["#3A3230"], 0, .40, 0, 8, "x", capcol="#8A5A34"); [m.tube([(x, .5, 0), (x+.3, .5+.9*math.cos(a), .9*math.sin(a))], [.08, .015], "#4A403C", 4) for x, a in ((-.6, .4), (.6, -.7), (1.5, .8))]; [m.blob(.10, LAV[1], x, .70, .16, .1, 0) for x in (-1.6, -.9, .1)]; [m.tube([(-2.7, .45, 0), (-3.2, max(.03, .45+math.sin(a)*.8), math.cos(a)*.8)], [.13, .03], "#4A403C", 5) for a in [2*math.pi*i/6 for i in range(6)]]; return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (yanik_agac, yanik_kor, yanik_cam, yanik_obek, dirilen, kizil, kizil_cam, egreltiler, cali, ot, kaya, liken, kor_kaya, sutun_obek, sutun_duvar, sutun_yikik, lav_deresi, lav_selale, kemer_k, kaya_sivri, devrik)]
