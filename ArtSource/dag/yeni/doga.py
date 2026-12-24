"""Dağ Geçidi doğası: kızaran karaçam, ladin, sarp kayalar, çiçekli çayır, şelale, dere, kaya köprüsü."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from kis import yere
D = lambda k, t, lim=2400, tough="topple": M(k, t, "doğa", tough, lim)
CIM = ("#86A83C", "#5E8230"); GRI = ["#9DA1A4", "#84898D", "#6D7277"]; ALTIN = ["#E8A92E", "#D08A22", "#B06C1C", "#7E4A16"]; ATES = ["#DE6A28", "#C24E22", "#A03A1C", "#702614"]; LADIN = ["#4F8A5A", "#3B7048", "#2B5538", "#1D3D28"]; SU = "#4FB0CC"
def ladin(): m = D("ladin", "Sivri ladin"); cam(m, 10.5, 1.9, kat=8, leaf=LADIN); return m
def ladin_genis(): m = D("ladin_genis", "Geniş ladin"); cam(m, 7.8, 2.5, kat=6, leaf=LADIN, bare=.10); return m
def ladin_genc(): m = D("ladin_genc", "Genç ladin", 1400); cam(m, 3.8, 1.3, kat=5, g=.10, bare=.10, leaf=LADIN); return m
def karacam_altin(): m = D("karacam_altin", "Altın karaçam"); cam(m, 9.2, 1.9, kat=7, leaf=ALTIN); return m
def karacam_ates(): m = D("karacam_ates", "Kızıl karaçam"); cam(m, 8.2, 2.0, kat=6, leaf=ATES); return m
def ladin_obek(): m = D("ladin_obek", "Ladin öbeği", 5400, "solid"); [cam(m, h, r, x, z, kat=k, leaf=l) for h, r, x, z, k, l in ((9.8, 1.9, 0, 0, 7, LADIN), (7.4, 1.7, 2.5, .8, 6, ALTIN), (8.4, 1.7, -2.4, .6, 6, LADIN), (4.2, 1.2, 1.0, 2.2, 5, ATES))]; return m
def guz_obek(): m = D("guz_obek", "Kızıl karaçam korusu", 5400, "solid"); [cam(m, h, r, x, z, kat=k, leaf=l) for h, r, x, z, k, l in ((9.0, 1.9, 0, 0, 7, ATES), (7.8, 1.7, 2.5, .8, 6, ALTIN), (6.8, 1.6, -2.3, .7, 6, ATES), (4.0, 1.2, -.9, 2.2, 5, ALTIN))]; return m
def fistik_cam():
    """Rüzgârla eğilmiş, tepesi yayvan dağ çamı."""
    m = D("egik_cam", "Rüzgâra eğik dağ çamı", 2600, "solid"); m.tube([(0, 0, 0), (.4, 1.6, 0), (.3, 3.0, .1), (1.3, 4.6, .1)], [.36, .27, .20, .12], ["#7A5238", "#8C6040", "#7A5238"], 7); [m.tube([a, b], [.11, .05], "#7A5238", 5) for a, b in (((.4, 2.2, 0), (1.9, 3.0, .3)), ((.35, 3.1, .1), (-.8, 3.9, -.2)))]; [m.blob(r, LADIN, x, y, z, .16, 1, (1.35, .42, 1.1)) for x, y, z, r in ((2.1, 3.2, .3, 1.0), (-.9, 4.1, -.2, .9), (1.5, 4.9, .1, 1.4), (.6, 5.5, 0, .9))]; m.blob(.9, GRI, -.4, .2, .5, .16, 1, (1.2, .6, 1), flat=0); return m
def kiyi_akca(): m = D("akca_dag", "Sarı titrek kavak", 2800); yaprakli(m, 7.6, 1.8, SARI_, n=7, g=.18); return m
def ardic(): m = D("ardic", "Bodur ardıç", 1100, "break"); [m.blob(r, LADIN, x, r*.5, z, .18, 1, (1.3, .7, 1.1), flat=0) for r, x, z in ((.85, 0, 0), (.6, 1.1, .2), (.55, -1.0, .3))]; return m
def yaban_gulu(): m = D("orman_gulu", "Orman gülü", 1500, "break"); [m.blob(r, ["#4F8A3E", "#3B7030", "#2B5524"], x, r*.6, z, .17, 1, (1.1, .85, 1), flat=0) for r, x, z in ((.82, 0, 0), (.62, .95, .2), (.52, -.85, .25))]; R = m.rnd; [m.blob(.13, "#E0447A" if i % 2 else "#F07AA0", .95*math.cos(a)*q, .55+.5*q2, .75*math.sin(a)*q+.25, .1, 0) for i, (a, q, q2) in enumerate([(R.uniform(0, 3.1), R.uniform(.6, 1.1), R.uniform(0, 1)) for _ in range(14)])]; return m
def cayir(): 
    m = D("cayir_cicek", "Yayla çiçekleri", 1900, "break"); R = m.rnd; [grass(m, 8, .45, .5, x=x, z=z, col=CIM) for x, z in ((0, 0), (1.0, .3), (-.9, .3), (.2, 1.0))]
    for _ in range(26): x, z, h = R.uniform(-1.5, 1.5), R.uniform(-.4, 1.3), R.uniform(.35, .65); m.tube([(x, 0, z), (x, h, z)], .012, "#5E8230", 3); m.blob(.09, R.choice(["#5B7BD8", "#F4F1EA", "#F2C93A", "#E0447A"]), x, h, z, .1, 0)
    return m
def ot(): m = D("ot_dag", "Dağ otu", 700, "break"); [grass(m, 9, .6, .45, x=x, z=z, col=CIM) for x, z in ((0, 0), (.7, .3), (-.6, .35))]; return m
def kaya_kucuk(): m = D("kaya_dag", "Dağ kayası", 700, "solid"); [m.blob(r, GRI, x, r*.4, z, .18, 1, (1.2, .8, 1), flat=0) for x, z, r in ((0, 0, .9), (1.1, .4, .5), (-.9, .3, .42))]; return m
def kaya_sivri(): m = D("kaya_sivri", "Sivri kaya", 1200, "solid"); [katman(m, r, r*.8, h, x, z, 0, 7, 3, GRI, .34, etek=.2, jit=.18) for x, z, r, h in ((0, 0, 1.5, 4.8), (1.6, .4, 1.0, 2.9), (-1.4, .5, .9, 2.2))]; return m
def kaya_duvar(): m = D("kaya_perdesi", "Kaya perdesi", 2600, "solid"); [katman(m, r, 1.8, h, x, z, 0, 10, 5, GRI+["#8F9396"], .72, etek=.16, jit=.15, ust="#6E8A44") for x, z, r, h in ((-2.8, -.3, 2.4, 5.6), (.6, 0, 2.6, 7.4), (3.6, -.2, 2.0, 4.6))]; [cam(m, 2.6, .8, x, -.3, y, 4, LADIN) for x, y in ((-2.8, 5.5), (.9, 7.3))]; return m
def kaya_cam(): m = D("kaya_camli", "Üstünde çam biten kaya", 2600, "solid"); katman(m, 2.4, 2.0, 2.8, 0, 0, 0, 11, 3, GRI, .8, etek=.2, jit=.14, ust="#7E9A3C"); cam(m, 5.4, 1.5, -.3, -.1, 2.7, 5, LADIN); cam(m, 3.2, 1.0, 1.0, .5, 2.7, 4, ALTIN); return m
def selale():
    """İki kademeli kaya şelalesi, dibinde gölet."""
    m = D("selale_dag", "Kaya şelalesi", 3800, "solid"); K = GRI+["#7A7F84"]; katman(m, 3.6, 2.0, 7.2, 0, -1.6, 0, 13, 5, K, .80, etek=.1, jit=.13, ust="#6E8A44"); [katman(m, 1.5, 1.4, h, x, -.3, 0, 9, 3, K, .74, jit=.14, ust="#6E8A44") for x, h in ((-2.4, 3.6), (2.5, 3.0))]
    for y0, y1, w, z in ((3.4, 7.25, .75, .35), (.3, 3.5, 1.05, .95)): m.prism([(-w, y0), (w, y0), (w*.9, y1), (-w*.9, y1)], .5, "#9AD6E6", "z", z-.25); [m.box(w*.18, y1-y0-.15, .06, "#EAF7FA", -w*.72+w*1.44*k/3, y0+.05, z+.26) for k in range(4)]
    m.box(2.6, .3, 1.0, K[1], 0, 3.1, .6, .08); m.lathe([(0, 2.7), (.22, 2.5)], K[0], 0, 0, 2.0, 14, capcol=SU); [m.blob(.28, "#F1F9FB", -.9+.45*k, .28, 1.35, .1, 0) for k in range(5)]; [m.blob(r, K, x, r*.4, z, .16, 0, flat=0) for x, z, r in ((-2.4, 2.6, .5), (2.5, 2.4, .55), (-1.2, 4.2, .4), (1.4, 4.1, .35))]; return m
def dere(): m = D("dag_deresi", "Taşlı dağ deresi", 2200, "solid"); m.prism([(-4, -.2), (-2.2, .1), (0, -.3), (2.2, .1), (4, -.1), (4, -2.1), (2.2, -2.2), (0, -1.9), (-2.2, -2.3), (-4, -2.0)], .10, SU, "y", 0); R = m.rnd; [m.blob(R.uniform(.25, .5), GRI, -4+.62*i, .1, -(.0 if s < 0 else 2.2)+R.uniform(-.2, .2)+(.1 if s < 0 else 0), .16, 0, (1.2, .7, 1), flat=0) for i in range(14) for s in (-1, 1)]; [m.box(.7, .03, .12, "#EAF7FA", x, .10, z) for x, z in ((-2.4, -.8), (.2, -1.3), (2.4, -.9))]; [grass(m, 7, .6, .4, x=x, z=z, col=CIM) for x, z in ((-3.4, .5), (3.2, .3), (1.0, -2.9))]; return m
def devrik(): m = D("devrik_cam", "Devrik çam", 2200, "break"); m.lathe([(-3.4, .34), (3.2, .16)], KABUK, 0, .42, 0, 8, "x", capcol=KESIT); [m.tube([(x, .5, 0), (x+.3, .5+.8*math.cos(a), .9*math.sin(a))], [.06, .015], KABUK2, 4) for x, a in ((-.4, .6), (.4, -.8), (1.1, 1.2), (1.7, -.3), (2.3, .9))]; [m.tube([(-3.2, .5, 0), (-3.7, max(.03, .5+math.sin(a)*.9), math.cos(a)*.9)], [.14, .03], KABUK2, 5) for a in [2*math.pi*i/7 for i in range(7)]]; m.blob(.5, YOSUN, -1.4, .72, 0, .14, 1, (1.6, .35, .8)); return m
def dogal_kopru(): m = D("tas_kemer", "Küçük taş kemer", 1600, "solid"); kemer(m, 6.0, 4.6, 1.2, 1.7, ["#8C9094", "#82868A", "#9A9DA0"], n=10, kalin=1.8); m.blob(.8, YOSUN, .4, 4.75, 0, .14, 1, (1.7, .35, .9)); [m.blob(r, GRI, x, r*.4, z, .16, 0, flat=0) for x, z, r in ((-3.6, .9, .55), (3.5, 1.0, .6), (2.4, 1.2, .3))]; return m
def yosunlu(): m = D("yosunlu_kaya", "Yosunlu dağ kayası", 1100, "solid"); yosunkaya(m, 1.4); yosunkaya(m, .7, 1.7, .5); egrelti(m, -1.5, .7, r=.7, n=7); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (ladin, ladin_genis, ladin_genc, karacam_altin, karacam_ates, ladin_obek, guz_obek, fistik_cam, kiyi_akca, ardic, yaban_gulu, cayir, ot, kaya_kucuk, kaya_sivri, kaya_duvar, kaya_cam, selale, dere, devrik, dogal_kopru, yosunlu)]
