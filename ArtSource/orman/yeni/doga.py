"""Orman doğası: çam, meşe, huş, akçaağaç, dev sekoya, devrik gövde, eğrelti, mantar, yosunlu kaya, dere, gölet."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
D = lambda k, t, lim=2400, tough="topple": M(k, t, "doğa", tough, lim)
CIM = ("#7C9A38", "#567A2A"); SU = "#3E8FA6"
def cam_uzun(): m = D("cam_uzun", "Uzun çam"); cam(m, 11, 2.1, kat=8); return m
def cam_genis(): m = D("cam_genis", "Geniş etekli çam"); cam(m, 8, 2.7, kat=6, bare=.10); return m
def cam_genc(): m = D("cam_genc", "Genç çam", 1400); cam(m, 4.2, 1.5, kat=5, g=.10, bare=.10); return m
def cam_mavi(): m = D("cam_mavi", "Mavi ladin"); cam(m, 8.6, 2.2, kat=7, leaf=["#6F9C8E", "#558275", "#3E665C", "#294840"]); return m
def cam_kizil():
    """Çıplak kızıl gövdeli, tepesi şemsiye gibi çam."""
    m = D("cam_kizil", "Kızıl gövdeli çam", 2600); R = m.rnd; m.tube([(0, 0, 0), (.1, 3, 0), (-.05, 6, .1), (.1, 8.4, 0)], [.30, .24, .19, .12], ["#8E5232", "#A8613A", "#B86E42"], 8)
    for i, (a, y, r) in enumerate(((.2, 7.0, 1.4), (2.2, 7.5, 1.3), (4.1, 6.6, 1.4), (5.3, 8.1, 1.2), (3.0, 8.7, 1.3))): x, z = math.cos(a)*1.3, math.sin(a)*1.2; m.tube([(0, y-1.1, 0), (x*.7, y-.4, z*.7), (x, y, z)], [.11, .07, .04], "#A8613A", 5); m.blob(r, COPR, x, y+.25, z, .16, 1, (1.15, .5, 1.05))
    return m
def cam_obek(): m = D("cam_obek", "Çam öbeği", 5200, "solid"); [cam(m, h, r, x, z, kat=k) for h, r, x, z, k in ((9.6, 2.0, 0, 0, 7), (7.2, 1.7, 2.6, .9, 6), (8.2, 1.8, -2.5, .7, 6), (4.0, 1.3, 1.1, 2.4, 5))]; [egrelti(m, x, z, r=.8, n=7) for x, z in ((-.9, 2.2), (3.4, 2.4))]; return m
def mese(): m = D("mese", "Ulu meşe", 3000); yaprakli(m, 8.2, 3.1, n=8, g=.34, dal=4); return m
def mese_guz(): m = D("mese_guz", "Kızaran meşe", 2600); yaprakli(m, 7.4, 2.6, GUZ, n=7, g=.28); return m
def akcaagac(): m = D("akcaagac", "Sarı akçaağaç", 2600); yaprakli(m, 6.8, 2.4, SARI_, n=7, g=.24); return m
def kayin(): m = D("kayin", "Kayın", 2600); yaprakli(m, 8.6, 2.1, ["#A3BE46", "#82A036", "#61802A", "#45601E"], n=7, g=.22); return m
def hus(m, h, x=0, z=0, r=1.3, leaf=("#C9C94A", "#A8B03C", "#83902E")):
    R = m.rnd; m.tube([(x, 0, z), (x+.12, h*.35, z), (x-.05, h*.68, z+.05), (x+.08, h*.94, z)], [.17, .14, .10, .05], "#EFEBE0", 7); [m.lathe([(0, .172-.05*t), (.05, .172-.05*t)], "#2E2A28", x+.05, h*t, z, 7) for t in (.10, .19, .27, .40, .50)]
    for i in range(6): a = 2.4*i; y = h*(.56+.075*i); q = r*(.75-.09*i); m.tube([(x, y-.5, z), (x+math.cos(a)*q, y, z+math.sin(a)*q)], [.05, .02], "#D8D2C4", 4); m.blob(r*(.62-.04*i), list(leaf), x+math.cos(a)*q, y+.1, z+math.sin(a)*q, .16, 1, (1, .8, 1))
def hus_(): m = D("hus", "Huş ağacı"); hus(m, 8); return m
def hus_obek(): m = D("hus_obek", "Huş korusu", 5600, "solid"); [hus(m, h, x, z) for h, x, z in ((8.4, 0, 0), (7.2, 1.9, .7), (7.8, -1.8, .5), (6.2, .8, 1.9))]; grass(m, 14, .7, 1.4, col=CIM); return m
def sekoya():
    """Kök kanatlı dev gövde; tepesi kadrajın üstüne çıkar."""
    m = D("sekoya", "Dev sekoya", 4600, "solid"); R = m.rnd; n = 12; H = 24
    def halka(y, r, k): return [(math.cos(2*math.pi*i/n)*r*(1+k*(i % 2)), y, -math.sin(2*math.pi*i/n)*r*(1+k*(i % 2))) for i in range(n)]
    c = ["#8E4E32", "#7A402A", "#9C5A3A"]; m.rings([halka(y, r, k) for y, r, k in ((0, 1.9, .55), (.8, 1.45, .30), (2.4, 1.15, .14), (7, 1.0, .10), (14, .74, .08), (H-.5, .22, 0))], [[c[(i+j) % 3] for i in range(n)] for j in range(5)])
    for i in range(13): a = 2.4*i; y = 9.5+1.12*i; q = 2.7*(1-i/17); x, z = math.cos(a)*q, math.sin(a)*q; m.tube([(0, y-.5, 0), (x, y, z)], [.14, .05], c[1], 4); m.blob(1.55*(1-i/22), COPR, x, y+.2, z, .16, 1, (1.1, .62, 1.05))
    m.blob(1.0, COPR, 0, H, 0, .16, 1, (.9, 1.1, .9)); return m
def olu_agac():
    m = D("olu_agac", "Kurumuş gövde", 1400); m.tube([(0, 0, 0), (.15, 2.2, 0), (-.1, 4.6, .1), (.1, 6.4, 0)], [.36, .27, .20, .03], "#A39888", 7)
    for i in range(7): a = 2.4*i; y = 2.2+.55*i; L = 1.5-.13*i; m.tube([(0, y, 0), (math.cos(a)*L*.6, y+.15, math.sin(a)*L*.6), (math.cos(a)*L, y+.5, math.sin(a)*L)], [.09, .05, .012], "#8E8474", 5)
    m.blob(.20, "#D9883A", .24, 1.5, .1, .05, 0, (1.4, .4, 1.2)); m.blob(.16, "#D9883A", .22, 1.9, .12, .05, 0, (1.4, .4, 1.2)); return m
def kutuk(): m = D("kutuk", "Yosunlu kütük", 1100, "break"); m.lathe([(0, .85), (.25, .58), (.8, .52)], [KABUK, KABUK2], n=10, capcol=KESIT); [m.lathe([(.8, r), (.81, r-.03)], c, n=10, capcol=c) for r, c in ((.36, "#C08F52"), (.18, KESIT))]; [m.tube([(math.cos(a)*.5, .26, math.sin(a)*.5), (math.cos(a)*1.15, .02, math.sin(a)*1.15)], [.17, .05], KABUK, 5) for a in (.5, 1.9, 3.4, 4.9)]; m.blob(.38, YOSUN, -.35, .66, .25, .15, 1, (1.1, .5, 1)); mantar(m, .85, .45, .17, .22); mantar(m, 1.05, .75, .11, .15); return m
def devrik(): 
    m = D("devrik", "Devrik dev gövde", 3000, "solid"); m.lathe([(-3.6, .62), (-1.2, .56), (1.6, .50), (3.6, .44)], [KABUK, "#7A5638", KABUK], 0, .60, 0, 10, "x", capcol=KESIT); m.lathe([(3.60, .28), (3.61, .24)], "#C08F52", 0, .60, 0, 10, "x", capcol=KESIT)
    for i in range(9): a = 2*math.pi*i/9; m.tube([(-3.4, .8, 0), (-3.9, max(.05, .8+math.sin(a)*.9), math.cos(a)*.9), (-4.1, max(.03, .8+math.sin(a)*1.35), math.cos(a)*1.3)], [.20, .12, .03], KABUK2, 5)
    [m.blob(r, YOSUN, x, 1.05, .05, .14, 1, (1.5, .42, .9)) for x, r in ((-2.0, .48), (-.4, .52), (1.7, .42))]; [m.tube([(x, 1.0, 0), (x+.2, 1.7, .2)], [.10, .05], KABUK, 5) for x in (.6, 2.6)]; [mantar(m, x, .75, r, h) for x, r, h in ((-1.2, .20, .28), (-.8, .13, .2), (2.2, .16, .22))]; [egrelti(m, x, .9, r=.7, n=7) for x in (-2.8, .6, 3.2)]; return m
def oyuk_govde():
    """İçinden geçilen dev kütük (yol kenarı süsü)."""
    m = D("oyuk_govde", "Oyuk dev kütük", 2400, "solid"); n = 14; dis = [[(x, 1.75+1.75*r*math.sin(2*math.pi*i/n), 1.75*r*math.cos(2*math.pi*i/n)) for i in range(n)] for x, r in ((-3, 1.0), (0, .95), (3, .98))]; ic = [[(x, 1.75+1.38*math.sin(2*math.pi*i/n), 1.38*math.cos(2*math.pi*i/n)) for i in range(n)] for x in (3, -3)]
    m.rings([[(x, max(0, y), z) for x, y, z in r] for r in dis]+ic+[[(x, max(0, y), z) for x, y, z in dis[0]]], [[KABUK if i % 2 else "#7A5638" for i in range(n)]]*2+[KESIT, "#4A3222", KESIT], cap=(False, False)); [m.blob(r, YOSUN, x, 3.4, z, .14, 1, (1.6, .35, 1)) for x, z, r in ((-1.6, .2, .6), (.7, -.2, .7), (2.2, .3, .45))]; [egrelti(m, x, 2.0, r=.8, n=7) for x in (-2.2, 1.9)]; [mantar(m, x, 2.1, r, h) for x, r, h in ((-.6, .22, .3), (-.1, .15, .2))]; return m
def cali(): m = D("cali", "Böğürtlen çalısı", 1100, "break"); [m.blob(r, YESILK, x, r*.62, z, .17, 1, (1.1, .85, 1), flat=0) for r, x, z in ((.82, 0, 0), (.62, .95, .2), (.52, -.85, .25))]; [m.blob(.075, "#7A2456", x, y, z, .05, 0) for x, y, z in ((.2, .7, .78), (-.3, .9, .62), (.9, .6, .75), (-.8, .5, .7), (.5, .95, .5), (0, .4, .84), (1.3, .5, .5))]; return m
def cali_guz(): m = D("cali_guz", "Kızıl çalı", 900, "break"); [m.blob(r, GUZ, x, r*.6, z, .18, 1, (1.1, .8, 1), flat=0) for r, x, z in ((.70, 0, 0), (.50, .8, .2), (.42, -.7, .2))]; return m
def egrelti_(): m = D("egrelti", "Eğrelti otu", 900, "break"); egrelti(m, r=1.15, n=11); return m
def egrelti_obek(): m = D("egrelti_obek", "Eğrelti öbeği", 1900, "break"); [egrelti(m, x, z, r=r, n=8) for x, z, r in ((0, 0, 1.0), (1.2, .4, .8), (-1.1, .5, .85))]; return m
def mantar_obek(): m = D("mantar_obek", "Kırmızı mantarlar", 1500, "break"); [mantar(m, x, z, r, h) for x, z, r, h in ((0, 0, .42, .62), (.7, .25, .28, .38), (-.6, .3, .24, .30), (.3, .7, .16, .2))]; grass(m, 8, .4, .6, col=CIM); return m
def mantar_kahve(): m = D("mantar_kahve", "Orman mantarları", 900, "break"); [mantar(m, x, z, r, h, "#9A6A3C", nok=False) for x, z, r, h in ((0, 0, .34, .4), (.55, .2, .24, .3), (-.5, .25, .2, .24), (.2, .55, .15, .18))]; grass(m, 7, .4, .5, col=CIM); return m
def ot(): m = D("ot_orman", "Uzun ot", 700, "break"); [grass(m, 9, .75, .45, x=x, z=z, col=CIM) for x, z in ((0, 0), (.7, .3), (-.6, .35))]; return m
def cicek(): 
    m = D("cicek_orman", "Orman çiçekleri", 1400, "break"); R = m.rnd; [grass(m, 7, .45, .5, x=x, z=z, col=CIM) for x, z in ((0, 0), (.9, .3), (-.8, .3))]
    for _ in range(20): x, z, h = R.uniform(-1.3, 1.3), R.uniform(-.4, .9), R.uniform(.35, .6); m.tube([(x, 0, z), (x, h, z)], .012, "#4F7A2C", 3); m.blob(.09, R.choice(["#7A5BC4", "#F3F1EC", "#F2C93A", "#D85A8A"]), x, h, z, .1, 0)
    return m
def kaya(): m = D("kaya_orman", "Yosunlu kaya", 700, "break"); yosunkaya(m, 1.05); yosunkaya(m, .6, 1.3, .3); return m
def kaya_buyuk(): m = D("kaya_buyuk", "Dev yosunlu kaya", 1300, "solid"); yosunkaya(m, 2.3, k=.9); yosunkaya(m, 1.2, 2.6, .5); yosunkaya(m, .8, -2.3, .8); [egrelti(m, x, 1.9, r=.8, n=7) for x in (-1.2, 1.3)]; return m
def dere():
    """Taşların arasından akan kısa dere parçası."""
    m = D("dere", "Taşlı dere", 4000, "solid"); m.prism([(-4.6, -1.1), (-2, -.7), (0, -1.0), (2.4, -.6), (4.6, -1.0), (4.6, .9), (2.2, 1.2), (0, .8), (-2.2, 1.2), (-4.6, .8)], .10, SU, "y", 0); [m.box(w, .03, .10, "#BFE3EA", x, .10, z) for w, x, z in ((1.2, -2.6, .2), (.9, -.4, -.2), (1.3, 1.6, .4), (.8, 3.4, -.1))]
    R = m.rnd; [yosunkaya(m, R.uniform(.28, .55), x, z) for x in (-4.0, -2.7, -1.3, .2, 1.6, 3.0, 4.2) for z in (-1.35+R.uniform(-.15, .15), 1.35+R.uniform(-.15, .15))]; m.blob(.4, KAYA, -.9, .2, .1, .15, 1, (1.2, .7, 1), flat=0); [egrelti(m, x, z, r=.7, n=6) for x, z in ((-3.4, 1.9), (.9, 2.0), (3.7, 1.9))]; return m
def golet():
    m = D("golet", "Nilüferli gölet", 2600, "solid"); m.prism([(3.6*math.cos(a)*(1+.08*math.sin(3*a)), 2.2*math.sin(a)*(1+.10*math.sin(2*a))) for a in [2*math.pi*i/18 for i in range(18)]], .10, SU, "y", 0); [yosunkaya(m, .28+.12*(i % 3), 3.85*math.cos(a), 2.45*math.sin(a)) for i, a in enumerate([2*math.pi*i/11 for i in range(11)])]
    for x, z, r in ((-1.2, .4, .36), (-.4, -.5, .28), (1.1, .5, .34), (1.7, -.4, .26)): m.lathe([(.10, r), (.14, r)], "#4F8A3A", x, 0, z, 9)
    m.blob(.16, "#F3D6E4", -1.2, .22, .4, .12, 1); m.blob(.13, "#F3F1EC", 1.1, .20, .5, .12, 1); [m.tube([(x, 0, z), (x+.05, 1.6, z)], .02, "#5F7E30", 3) or m.lathe([(0, .055), (.34, .055)], "#6E4A2A", x+.05, 1.45, z, 6) for x, z in ((-3.0, -1.4), (-2.7, -1.6), (-3.2, -1.1), (2.9, -1.5))]; return m
def selale_kucuk():
    """Yosunlu kayadan dökülen küçük şelale."""
    m = D("selale_kucuk", "Küçük şelale", 2600, "solid"); katman(m, 3.4, 1.9, 5.2, 0, -1.0, 0, 11, 6, KAYA, .82, ust=YOSUN[0]); m.prism([(-.75, 0), (.75, 0), (.62, 5.3), (-.62, 5.3)], .30, "#8FD0DE", "z", .82, .04); [m.box(.12, 4.6, .05, "#E6F5F8", x, .5, 1.13) for x in (-.4, .05, .42)]; m.prism([(2.4*math.cos(a), 1.3*math.sin(a)+1.9) for a in [2*math.pi*i/14 for i in range(14)]], .12, SU, "y", 0); [m.blob(.26, "#EAF6F8", x, .16, 1.35, .15, 0) for x in (-.6, -.1, .45)]; [yosunkaya(m, r, x, z) for r, x, z in ((.6, -2.4, 1.5), (.7, 2.5, 1.4), (.35, 1.3, 2.9), (.4, -1.4, 2.8))]; [egrelti(m, x, z, y, r=.8, n=6) for x, z, y in ((-2.6, .9, .5), (2.5, .6, .6))]; m.blob(.7, YOSUN, -1.6, 5.2, -.6, .14, 1, (1.4, .4, 1)); return m
def kozalak(): m = D("kozalak", "Çam kozalakları", 900, "break"); [m.lathe([(0, .03), (.10, .20), (.24, .22), (.38, .14), (.48, .02)], ["#6E4A2A", "#8A5E36", "#7A5230", "#8A5E36"], x, 0, z, 8) for x, z in ((0, 0), (.5, .2), (-.45, .25), (.1, .5))]; grass(m, 6, .3, .5, col=CIM); return m
ALL = [cam_uzun, cam_genis, cam_genc, cam_mavi, cam_kizil, cam_obek, mese, mese_guz, akcaagac, kayin, hus_, hus_obek, sekoya, olu_agac, kutuk, devrik, oyuk_govde, cali, cali_guz, egrelti_, egrelti_obek, mantar_obek, mantar_kahve, ot, cicek, kaya, kaya_buyuk, dere, golet, selale_kucuk, kozalak]
