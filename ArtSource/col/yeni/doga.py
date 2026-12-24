"""Çöl doğası: kaktüsler, hurmalar, kaya kuleleri, denge taşı, kemer, kumullar, kuru ağaçlar, vaha gölü."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from kum import *
D = lambda k, t, lim=2200, tough="topple": M(k, t, "doğa", tough, lim)
def kaktus_dev(): m = D("kaktus_dev", "Dev kaktüs", 2600); saguaro(m, 6.6, .40, kol=3); return m
def kaktus(): m = D("kaktus", "Kollu kaktüs", 2200); saguaro(m, 4.6, .32, kol=2); return m
def kaktus_genc(): m = D("kaktus_genc", "Genç kaktüs", 1200); saguaro(m, 2.6, .26, kol=0); return m
def kaktus_fici(): m = D("kaktus_fici", "Fıçı kaktüsler", 1600, "break"); [fici_kaktus(m, r, x, z, cic=c) for r, x, z, c in ((.58, 0, 0, "#E8622A"), (.40, .92, .25, "#F2B91E"), (.32, -.72, .34, "#D8305A"))]; return m
def kaktus_yassi(): m = D("kaktus_yassi", "Yassı kollu kaktüs", 1600, "break"); frenk(m, k=1.35, n=12); return m
def kaktus_bahce(): m = D("kaktus_bahce", "Kaktüs öbeği", 4600, "solid"); saguaro(m, 4.8, .33, 0, 0, kol=2); saguaro(m, 2.8, .25, 1.7, .5, kol=1); fici_kaktus(m, .46, -1.4, .9); frenk(m, -2.3, -.3, k=1.1, n=8); agave(m, .9, 1.1, 1.8); birikinti(m, 7.6, 5, .28); return m
def agave_(): m = D("agave", "Agave", 900, "break"); agave(m, 1.1, n=17); m.tube([(0, .4, 0), (.05, 2.4, 0), (.10, 3.4, 0)], [.06, .04, .02], "#8A7A3E", 5); [m.blob(.17, "#E9C23A", .06+.32*math.cos(a), 2.4+.16*i, .32*math.sin(a), .14, 0) for i, a in enumerate((0, 2.1, 4.2, 1.0, 3.1, 5.2))]; return m
def yucca():
    m = D("yucca", "Yuka ağacı", 3200); R = m.rnd; B = [((0, 0, 0), (.1, 1.6, 0), .24), ((.1, 1.6, 0), (-.9, 3.0, .2), .16), ((.1, 1.6, 0), (1.0, 3.3, -.2), .17), ((1.0, 3.3, -.2), (.8, 4.4, .3), .12), ((1.0, 3.3, -.2), (2.0, 4.2, -.3), .12), ((-.9, 3.0, .2), (-1.6, 3.9, .1), .12)]; [m.tube([a, tuple((np.array(a)+np.array(b))/2+np.array((.08, 0, .05))), b], [r, r*.9, r*.8], "#8A6A48", 6) for a, b, r in B]
    for c in ((.8, 4.4, .3), (2.0, 4.2, -.3), (-1.6, 3.9, .1), (-.9, 3.0, .2)):
        for i in range(15): a = 2.4*i; e = 1.2-1.9*i/15; L = .85; m.tube([c, (c[0]+math.cos(a)*math.cos(e)*L, c[1]+math.sin(e)*L+.1, c[2]+math.sin(a)*math.cos(e)*L)], [.07, .008], "#7F9A4A" if i % 2 else "#64803A", 3)
    return m
def hurma_(): m = D("hurma", "Hurma ağacı", 2600); hurma(m, 7.6); return m
def hurma_ikiz(): m = D("hurma_ikiz", "İkiz hurma", 5000); hurma(m, 8.4, -.3, 0, lean=1.1); hurma(m, 6.2, .5, .3, lean=1.3); return m
def hurma_obek(): m = D("hurma_obek", "Hurmalık", 9000, "solid"); [hurma(m, h, x, z, lean=l) for h, x, z, l in ((8.2, 0, 0, .7), (6.4, 3.0, .8, .9), (7.0, -2.8, .5, .6))]; [grass(m, 9, .7, .5, x=x, z=z, col=("#7E9A3C", "#5F7F30")) for x, z in ((1.2, 1.2), (-1.3, 1.4), (3.8, 1.8))]; birikinti(m, 10, 5.4, .3); return m
def akasya():
    m = D("akasya", "Akasya", 2600); m.tube([(0, 0, 0), (.2, 1.6, .1), (.1, 2.6, 0)], [.26, .2, .17], "#7A5A3E", 7)
    for a, r, y in ((.3, 1.9, 4.5), (2.3, 1.7, 4.2), (4.3, 1.8, 4.7)): x, z = math.cos(a)*1.5, math.sin(a)*1.3; m.tube([(.1, 2.5, 0), (x*.6, 3.5, z*.6), (x, y-.2, z)], [.15, .10, .06], "#7A5A3E", 5); m.blob(r, ["#8FA648", "#748E3A", "#58702E"], x, y, z, .12, 1, (1.2, .34, 1.1))
    return m
def kuru_agac():
    m = D("kuru_agac", "Kurumuş ağaç", 1600); R = m.rnd; c = "#9A8468"; m.tube([(0, 0, 0), (.1, 1.3, 0), (-.1, 2.5, .1)], [.30, .22, .17], c, 7); [m.tube([(0, .25, 0), (math.cos(a)*.7, .02, math.sin(a)*.7)], [.16, .04], c, 5) for a in (.4, 2.5, 4.4)]
    for i in range(6): a = 1.05*i*2; y = 1.5+.22*i; L = 1.7-.14*i; e = (math.cos(a)*L, y+1.0, math.sin(a)*L); m.tube([(0, y, 0), (e[0]*.5, y+.35, e[2]*.5), e], [.12, .08, .02], c, 5); m.tube([(e[0]*.55, y+.40, e[2]*.55), (e[0]*.6+.4, y+1.1, e[2]*.6-.3)], [.06, .012], c, 4)
    return m
def cali(): m = D("cali_col", "Çöl çalısı", 900, "break"); [m.blob(r, ["#A9A85A", "#8C8C48", "#6E6E38"], x, r*.65, z, .2, 1, (1.1, .8, 1), flat=0) for r, x, z in ((.62, 0, 0), (.46, .7, .15), (.40, -.6, .25))]; grass(m, 9, .9, .7, col=("#C9A963", "#A98A4A")); return m
def yuvarlak_cali():
    m = D("yuvarlak_cali", "Rüzgâr çalısı", 1400, "break"); R = m.rnd
    for i in range(12): a, b = R.uniform(0, 3.14), R.uniform(0, 3.14); u = np.array((math.cos(a), 0, math.sin(a))); v = np.array((-math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b))); m.tube([tuple(np.array((0, .62, 0))+(u*math.cos(t)+v*math.sin(t))*R.uniform(.44, .58)) for t in [2*math.pi*j/8 for j in range(8)]], .022, "#B08A50" if i % 2 else "#8F6C3C", 3, closed=True)
    return m
def ot_obek(): m = D("ot_col", "Kuru ot öbeği", 700, "break"); [grass(m, 8, .8, .4, x=x, z=z, col=("#D9BC6E", "#B8974E")) for x, z in ((0, 0), (.7, .3), (-.6, .4))]; return m
def cicek_col(): m = D("cicek_col", "Çöl çiçekleri", 1400, "break"); R = m.rnd; [grass(m, 5, .4, .4, x=x, z=z, col=("#8A9A4A", "#6E803A")) for x, z in ((0, 0), (.9, .3), (-.8, .2), (.2, .8))]; [m.blob(.11, R.choice(["#E84A8A", "#F6C21C", "#F3F1EC", "#E8622A"]), R.uniform(-1.3, 1.3), R.uniform(.25, .45), R.uniform(-.4, 1.1), .12, 0) for _ in range(22)]; return m
def kaya_col(): m = D("kaya_col", "Kızıl kaya", 700, "break"); [m.blob(r, KIZIL, x, r*.5, z, .2, 1, (1.2, .8, 1), flat=0) for r, x, z in ((1.05, 0, 0), (.62, 1.25, .3), (.45, -1.1, .4))]; return m
def kaya_katman(): m = D("kaya_katman", "Katmanlı kaya", 1200, "solid"); katman(m, 2.6, 2.0, 3.0, n=9, kat=6, uc=.72); katman(m, 1.4, 1.2, 1.5, 2.9, .5, n=8, kat=4, uc=.7); birikinti(m, 8, 5, .35); return m
def denge_tasi(): m = D("denge_tasi", "Denge taşı", 1400, "topple"); denge(m, 2.0, 5.2); m.blob(.7, KIZIL, 1.8, .3, .7, .2, 0, (1.2, .8, 1), flat=0); return m
def peri_bacasi():
    m = D("peri_bacasi", "Kaya kuleleri", 2200, "solid")
    for x, z, h, r in ((0, 0, 7.6, 1.15), (2.3, .5, 5.4, .95), (-2.1, .3, 6.2, 1.0)): katman(m, r, r, h*.82, x, z, 0, 8, 6, KIZIL, .62); m.blob(r*.98, ["#A04A2C", "#8A3E26"], x, h*.86, z, .12, 1, (1, .42, 1))
    birikinti(m, 8, 4.6, .4); return m
def kaya_masa(): m = D("kaya_masa", "Küçük kaya masası", 1400, "solid"); katman(m, 5.2, 3.6, 6.4, n=12, kat=7, uc=.82, etek=.28); return m
def kemer_kucuk(): m = D("kemer_kucuk", "Küçük kaya kemeri", 1200, "solid"); kemer(m, 7, 5.6, 1.5, 1.8); [m.blob(.8, KIZIL, x, .3, .8, .2, 0, (1.2, .7, 1), flat=0) for x in (-4.4, 4.5)]; return m
def kumul_(): m = D("kumul", "Kumul", 900, "solid"); kumul(m, 17, 11, 3.0); return m
def kumul_sirt(): m = D("kumul_sirt", "Kumul sırtı", 1400, "solid"); kumul(m, 26, 12, 3.8, nx=18, nz=9); grass(m, 9, .8, .5, x=3, z=3.6, y=.4, col=("#D9BC6E", "#B8974E")); return m
def kum_dalga(): m = D("kum_dalga", "Kum birikintisi", 600, "break"); birikinti(m, 4.4, 2.4, .8); birikinti(m, 2.6, 1.8, .5, 2.0, .4); return m
def vaha_golu():
    m = D("vaha_golu", "Vaha gölü", 7000, "solid"); m.prism([(5.4*math.cos(a)*(1+.10*math.sin(3*a)), 3.3*math.sin(a)*(1+.10*math.sin(3*a))) for a in [2*math.pi*i/18 for i in range(18)]], .14, "#2FA9B0", "y", .02); R = m.rnd
    for i in range(18): a = 2*math.pi*i/18; m.blob(R.uniform(.5, .9), KUM if i % 3 else ["#9FB04E", "#7E9A3C", "#5F7F30"], 5.8*math.cos(a), .05, 3.7*math.sin(a), .15, 0, (1.4, .5, 1), flat=0)
    hurma(m, 6.4, -4.6, -2.4, lean=1.2); hurma(m, 5.2, 5.0, -1.8, lean=1.0); [grass(m, 9, 1.1, .4, x=x, z=z, col=("#7E9A3C", "#5F7F30")) for x, z in ((-3.4, 3.0), (3.6, 2.8), (5.6, .8), (-5.6, .6))]; return m
def koru_kaktus(): m = D("koru_kaktus", "Kaktüs korusu", 9000, "solid"); [saguaro(m, h, .30, x, z, kol=k, cic=False) for h, x, z, k in ((5.2, 0, 0, 2), (4.0, 3.2, .7, 1), (4.6, -3.0, .4, 2), (2.6, 1.7, 1.8, 0), (2.9, -1.5, 1.6, 0))]; birikinti(m, 11, 5.6, .3); return m
ALL = [kaktus_dev, kaktus, kaktus_genc, kaktus_fici, kaktus_yassi, kaktus_bahce, agave_, yucca, hurma_, hurma_ikiz, hurma_obek, akasya, kuru_agac, cali, yuvarlak_cali, ot_obek, cicek_col, kaya_col, kaya_katman, denge_tasi, peri_bacasi, kaya_masa, kemer_kucuk, kumul_, kumul_sirt, kum_dalga, vaha_golu, koru_kaktus]
