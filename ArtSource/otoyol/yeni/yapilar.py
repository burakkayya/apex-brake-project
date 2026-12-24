"""Otoyol yapıları: gişe, akaryakıt, şarj, dinlenme tesisi, bakım merkezi, trafik kontrol merkezi, lojistik depo, çiftlik. Yola bakan yüz +Z. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ufuk import *
from halk import rows, flagrow
B = lambda k, t, lim=7000, tough="solid": M(k, t, "bina", tough, lim)
YSL, LAC, OR, GRI = "#0E8A5A", "#23407A", "#E8622A", "#D5D9DD"
def cam_(m, x, y, w, h, c=BEY, n=1): m.box(w, h, .08, GLASSB, x, y, .06); [m.box(q, t, .16, c, x+dx, y+dy, .08) for q, t, dx, dy in ((w+.2, .1, 0, -.1), (w+.2, .1, 0, h), (.1, h, -w/2-.05, 0), (.1, h, w/2+.05, 0))]; [m.box(.07, h, .12, c, x-w/2+w*(i+1)/(n+1), y, .08) for i in range(n)]
def kepenk(m, x, w, h, c="#8A929B", y=0): m.box(w, h, .1, c, x, y, .03); [m.box(w, .05, .06, shade(c, .8), x, y+.2+.36*i, .1) for i in range(int((h-.2)/.36))]
def tir_(m, x, z, c, ry=0, y=0):
    with m.at(x, y, z, ry=ry): m.box(2.4, 2.7, 6.6, BEY, 0, .9, -1.2, .05); m.box(2.44, .5, 6.64, c, 0, 1.7, -1.2); m.box(2.3, 2.3, 1.7, c, 0, .7, 3.2, .15); m.box(2.0, .8, .1, GLASSB, 0, 1.9, 4.03); [m.lathe([(-1.15, .45), (1.15, .45)], INK, 0, .45, zz, 10, "x", capcol=CEL) for zz in (3.0, -2.6, -3.6)]
def pompa(m, x, z, c, y=.2): m.box(.9, 1.9, .6, BEY, x, y, z, .06); m.box(.94, .5, .64, c, x, y+1.45, z, .05); m.box(.6, .4, .03, INK, x, y+.95, z+.31); [m.tube([(x+s*.46, y+1.3, z), (x+s*.62, y+.8, z+.1), (x+s*.48, y+.5, z+.1)], .04, INK, 5) for s in (-1, 1)]
def gise():
    """Üç kabinli gişe adası, geniş ışıklı sundurma."""
    m = B("gise_plaza", "Otoyol gişesi", 9000); m.box(16, .8, 6.4, YSL, 0, 5.2, 0, .15); m.box(16.3, .2, 6.7, BEY, 0, 5.9, 0); m.box(16.1, .16, 6.5, "#FFE3A6", 0, 5.1, 0)
    for i, x in enumerate((-5.2, 0, 5.2)): m.box(1.9, .3, 6.6, CONC, x, 0, 0, .1); m.box(.3, 5.0, .3, BEY, x, .2, -2.4); m.box(.3, 5.0, .3, BEY, x, .2, 2.4); m.box(1.6, 1.1, 2.4, [YSL, OR, LAC][i], x, .3, 0, .05); m.box(1.5, 1.2, 2.3, GLASSB, x, 1.4, 0); m.box(1.8, .18, 2.7, BEY, x, 2.6, 0, .03); serit(m, 1.7, .5, x, .35, 3.32); m.box(.24, 1.1, .24, SAR, x+.7, .3, 2.0); m.box(3.0, .14, .08, KIR if i % 2 else BEY, x+2.2, 1.2, 2.0); [m.box(.4, .15, .1, BEY if i % 2 else KIR, x+1.4+.8*k, 1.195, 2.0) for k in range(3)]; m.box(1.3, .7, .1, INK, x+2.6, 4.2, 3.2); m.prism([(x+2.3, 4.6), (x+2.9, 4.6), (x+2.6, 4.28)], .04, "#6FE08A", "z", 3.25)
    return m
def akaryakit():
    m = B("akaryakit", "Otoyol akaryakıt durağı", 9000); m.box(17, .18, 11, "#A9A8A2", 0, 0, .5); m.box(9, 3.6, 4.4, BEY, -3, .18, -3.2, .05); m.box(9.3, .7, 4.7, OR, -3, 3.4, -3.2, .05); m.box(3.6, 3.0, 4, "#C9CED4", 4.6, .18, -3.2)
    with m.at(-3, .18, -.98): cam_(m, .6, .5, 5.6, 2.2, BEY, 4); door(m, -3.4, 1.2, 2.3, OR)
    with m.at(4.6, .18, -1.18): kepenk(m, 0, 2.8, 2.5)
    m.box(12, .8, 5.6, BEY, 0, 5.0, 3.2, .1); m.box(12.1, .3, 5.7, OR, 0, 5.2, 3.2, .05); m.box(11.4, .08, 5.0, "#FFE3A6", 0, 4.94, 3.2); [m.lathe([(0, .26), (4.9, .2)], GRI, x, .1, 3.2, 9) for x in (-4, 4)]; [m.box(1.6, .22, 3.4, CONC, x, .15, 3.2, .05) or pompa(m, x, 2.6, OR, .35) or pompa(m, x, 4.0, YSL, .35) for x in (-4, 0, 4)]; m.box(1.2, 5.6, .5, YSL, 7.6, 0, 4.4, .05); [m.box(1.0, .6, .1, [BEY, SAR, BEY, OR][i], 7.6, 1.6+.95*i, 4.7) for i in range(4)]; return m
def sarj():
    """Kavisli güneş çatılı elektrikli şarj istasyonu."""
    m = B("sarj_istasyonu", "Şarj istasyonu", 7000); m.box(13, .16, 7, "#A9A8A2"); P = [(3.4*math.sin(a)*1.05-.2, 3.4+1.3*math.cos(a)) for a in [-1.15+2.3*i/8 for i in range(9)]]; m.prism(P+[(x, y-.18) for x, y in P[::-1]], 12, BEY, "x", -6)
    [m.prism([(P[i][0]+.1, P[i][1]+.03), (P[i+1][0]-.1, P[i+1][1]+.03), (P[i+1][0]-.1, P[i+1][1]+.09), (P[i][0]+.1, P[i][1]+.09)], 1.9, "#23406E", "x", -5.8+2.35*k) for i in range(1, 7) for k in range(5)]; [m.tube([(x, 0, -2.0), (x, 2.6, -1.8), (x, 4.4, -.2)], .16, YSL, 7) for x in (-4.6, 0, 4.6)]
    for x in (-4.4, -1.5, 1.5, 4.4): m.box(.7, 1.7, .5, BEY, x, .16, -2.4, .08); m.box(.74, .3, .54, "#17A2A2", x, 1.5, -2.4, .05); m.prism([(x+.08, 1.2), (x-.16, .82), (x, .82), (x-.06, .5), (x+.18, .92), (x+.02, .92)], .03, "#6FE08A", "z", -2.14); m.tube([(x+.35, 1.2, -2.3), (x+.6, .6, -2.0), (x+.4, .5, -1.6)], .04, INK, 5); m.box(.08, .02, 3.6, BEY, x+1.45, .16, .6)
    araba_(m, 0, 0, 0) if 0 else None; m.box(1.0, 4.8, .4, YSL, 6.0, 0, 2.8, .05); m.prism([(6.1, 4.2), (5.7, 3.4), (6.0, 3.4), (5.9, 2.7), (6.3, 3.6), (6.0, 3.6)], .06, BEY, "z", 3.0); return m
def dinlenme():
    """Cam cepheli, kanat çatılı dinlenme tesisi."""
    m = B("dinlenme_tesisi", "Dinlenme tesisi", 9000); m.box(15, .3, 9, CONC); m.box(13, 3.8, 6, "#E9E2D3", 0, .3, -1, .05); m.box(5, 5.6, 6.6, YSL, -3.4, .3, -1, .05); m.prism([(-4.6, 4.2), (3.2, 5.0), (3.2, 5.35), (-4.6, 4.5)], 8.4, "#4A5560", "x", -.8)
    with m.at(0, .3, 2.03): cam_(m, 2.8, .1, 7.0, 3.2, BEY, 5); door(m, -1.0 if 0 else 6.0, .01, .01) if 0 else None
    with m.at(-3.4, .3, 2.33): m.box(2.4, 2.6, .12, GLASSB, 0, 0, 0); m.box(.08, 2.6, .2, BEY, 0, 0, .02); m.box(3.0, .2, 1.4, BEY, 0, 2.7, .6); m.lathe([(0, .9), (.1, .9)], BEY, 0, 4.4, 0, 16, "z", capcol=BEY); m.box(.9, .7, .12, YSL, -.05, 4.05, .1, .05); m.tube([(.42, 4.6, .16), (.66, 4.5, .16), (.42, 4.2, .16)], .06, YSL, 5)
    for x in (.2, 3.0, 5.8): m.cyl(.6, .08, "#A9763F", x, 1.0, 3.6, 9); m.cyl(.07, .75, INK, x, .3, 3.6, 6); m.cyl(.05, 2.3, CEL, x, 1.0, 3.6, 5); m.lathe([(0, 1.25), (.5, .05)], [OR, BEY, YSL][int(x) % 3], x, 3.0, 3.6, 8)
    acunit(m, -4.4, 5.9, -2); acunit(m, -2.6, 5.9, -2); solar(m, 3.4, 4.9, -1.6, 3) if 0 else None; flagpole(m, -7.0, .3, 3.6, 6, YSL); return m
def kontrol():
    """Trafik kontrol merkezi: camlı oval kule, anten ve kameralar."""
    m = B("trafik_merkezi", "Trafik kontrol merkezi", 6000); m.box(11, 3.6, 7, BEY, 0, 0, -.6, .05); m.box(11.04, .5, 7.04, LAC, 0, 2.6, -.6); m.box(11.4, .25, 7.4, "#4A5560", 0, 3.6, -.6); m.lathe([(0, 1.5), (7.4, 1.3)], GRI, 2.6, 3.7, -1.0, 12); m.lathe([(0, 1.6), (.8, 2.9), (1.0, 2.9)], BEY, 2.6, 10.6, -1.0, 14); m.lathe([(0, 2.8), (1.6, 3.2)], GLASSB, 2.6, 11.6, -1.0, 14); m.lathe([(0, 3.4), (.4, 3.4), (.8, 1.2)], [LAC, BEY], 2.6, 13.2, -1.0, 14); m.cyl(.06, 3.4, CEL, 2.6, 14.0, -1.0, 5); m.blob(.16, "#FF4A3A", 2.6, 17.5, -1, 0, 0); dish(m, 1.6, 14.0, -1.4, .7, 10)
    with m.at(z=2.92): door(m, -4.0, 1.3, 2.3, LAC); [cam_(m, x, 1.0, 1.6, 1.3) for x in (-1.6, .9, 3.6)]
    dish(m, -3.4, 3.85, -1.4, 1.1, 25); acunit(m, -1.0, 3.85, -1.6); return m
def bakim():
    """Tuz kubbeli karayolu bakım merkezi."""
    m = B("yol_bakim_merkezi", "Yol bakım merkezi", 6000); m.box(8, 4.2, 6, OR, -3.4, 0, -.6, .05); m.box(8.3, .3, 6.3, "#4A5560", -3.4, 4.2, -.6); m.lathe([(0, 3.4), (1.6, 3.4), (1.6, 3.6), (4.4, 1.2), (5.0, .3)], ["#B9B6AE", "#8A5A34", "#8A5A34", "#7A4E2C"], 4.6, 0, -.8, 14); m.box(2.4, 2.0, 1.6, INK, 4.6, 0, 2.0); m.lathe([(0, 1.0), (.8, .1)], "#F1F2F4", 4.6, 0, 2.6, 8)
    with m.at(-3.4, 0, 2.42): [kepenk(m, x, 3.2, 3.2, BEY) for x in (-1.9, 1.9)]; serit(m, 7.6, .4, 0, 3.4, .06)
    [m.box(1.3, 1.0, .12, SAR, -6.5+.0*i, .1+0*i, 3.4) for i in range(1)]; [m.box(.5, .08, .5, INK, x, 0, 3.6) or m.lathe([(.08, .18), (.5, .08), (.8, .03)], ["#F0601E", BEY], x, 0, 3.6, 8) for x in (-1.2, -.4, .4)]; varil(m, 1.6, 2.8, OR); varil(m, 1.6, 3.5, SAR); return m
def motel():
    m = B("yol_moteli", "Yol moteli", 9000); m.box(14, 6.0, 5.4, "#F2D9A8", 0, 0, -1.4, .04); m.box(14.6, .3, 7.2, KIR, 0, 6.0, -.6, .04); m.box(14, .18, 1.6, CONC, 0, 3.0, 2.0); [m.box(.16, 6, .16, BEY, x, 0, 2.7) for x in (-6.9, -2.3, 2.3, 6.9)]; m.box(14, .1, .08, KIR, 0, 4.0, 2.75); [m.box(.05, .85, .05, BEY, -6.8+.45*i, 3.15, 2.75) for i in range(31)]
    with m.at(z=1.32): [(door(m, x-1.0, .9, 2.1, [KIR, "#17A2A2"][(i+j) % 2], y=y+.05), cam_(m, x+.5, y+.8, 1.2, 1.1)) for j, y in enumerate((0, 3.15)) for i, x in enumerate((-5.2, -1.7, 1.7, 5.2))]
    [m.box(.9, .35*(8-i)*1.1, .36, CONC, -7.7, 0, 2.4-.4*i+.0) for i in range(8)][:0]; m.box(.4, 9, .4, INK, 7.9, 0, 2.6); m.prism([(6.9, 7.0), (8.9, 7.0), (9.2, 8.4), (8.3, 9.6), (6.9, 9.0)], .3, "#17A2A2", "z", 2.5); chev(m, 1.6, .7, 8.0, 7.7, 2.84, SAR, 3, .04); return m
def lojistik():
    """Yükleme kapılı lojistik depo, kapıda tırlar."""
    m = B("lojistik_depo", "Lojistik depo", 8000); m.box(17, 6.4, 7, "#DDE1E4", 0, 0, -3.4, .05); [m.box(.12, 6.2, .06, "#C3C9CE", -8.2+.75*i, .1, .13) for i in range(23)]; m.box(17.04, 1.3, 7.04, LAC, 0, 5.0, -3.4); chev(m, 9, .8, 0, 5.25, .16, BEY, 9, .04); m.box(17, 1.1, .9, CONC, 0, 0, .4)
    with m.at(z=.14):
        for i, x in enumerate((-6.4, -3.2, 0, 3.2, 6.4)): m.box(2.6, 2.8, .1, INK if i in (1, 3) else "#8A929B", x, 1.1, 0); [m.box(.3, 3.0, .5, INK, x+s*1.45, 1.0, .2) for s in (-1, 1)]; m.box(3.2, .3, .5, INK, x, 3.9, .2); m.box(.5, .4, .06, SAR, x, 4.4, .04)
    tir_(m, -6.4, 5.4, OR); tir_(m, 3.2, 5.4, YSL); return m
def kopru_lokanta():
    """Ayaklar üstünde camlı yol lokantası."""
    m = B("kopru_lokanta", "Köprü lokanta", 6000); [m.box(1.6, 4.6, 3.6, CONC, x, 0, 0, .1) for x in (-5, 5)]; m.box(14, .6, 6, BEY, 0, 4.6, 0, .1); m.box(13.6, 2.6, 5.6, GLASSB, 0, 5.2, 0); [m.box(.16, 2.6, 5.8, BEY, -6.7+1.68*i, 5.2, 0) for i in range(9)]; m.box(14.4, .5, 6.6, OR, 0, 7.8, 0, .1); m.box(10, .3, 5, "#4A5560", 0, 8.3, 0); m.lathe([(0, 1.3), (.3, 1.3)], OR, 0, 9.9, 2.4, 18, "z", capcol=BEY); m.box(.24, 1.7, .1, INK, .5, 9.0, 2.75, .03); [m.box(.07, 1.0, .1, INK, -.6+.14*i, 9.6, 2.75) for i in range(4)]; m.box(.12, 1.0, .1, INK, -.39, 8.8, 2.75); m.box(.5, .8, .4, INK, 0, 8.4, 2.3)
    [m.box(1.8, .42*(i+1), .5, CONCD, 7.6, 0, 3.0-.5*i) for i in range(10)][:0]; m.box(2.4, 5.6, 2.4, LAC, 0, 0, -1.6, .05) ; m.box(1.4, 2.3, .1, GLASSB, 0, .1, -.38); return m
def lastikci():
    m = B("lastikci", "Yol kenarı lastikçi", 9000); m.box(9, 4.0, 5.6, SAR, 0, 0, -.4, .05); m.box(9.3, .8, 5.9, INK, 0, 3.6, -.4, .05)
    with m.at(z=2.42): kepenk(m, 1.6, 3.4, 3.0, BEY); m.box(2.6, 1.6, .1, GLASSB, -2.6, 1.2, 0); door(m, -.9 if 0 else 4.0, .8, 2.1, INK)
    m.lathe([(-.35, .9), (-.25, 1.35), (.25, 1.35), (.35, .9)], [INK, "#2E3137", INK], -2.6, 5.7, 1.6, 16, "z", capcol=BEY); [m.lathe([(0, .34), (.05, .4), (.2, .4), (.25, .34)], [INK, "#2E3137", INK], x, .25*k, z, 11, capcol="#24262B") for x, z, n in ((-4.0, 3.4, 5), (-3.1, 3.6, 4), (4.9, 3.2, 5)) for k in range(n)]; return m
def yikama():
    m = B("arac_yikama", "Araç yıkama", 6000); m.box(12, .16, 6, "#A9A8A2")
    for i, x in enumerate((-4, 0, 4)): c = ["#2F86C4", "#17A2A2", "#2F86C4"][i]; [m.box(.3, 3.6, 5, BEY, x+s*1.85, .16, -.3) for s in (-1, 1)]; m.box(4.0, .5, 5.4, c, x, 3.7, -.3, .05); [m.lathe([(0, .42), (2.8, .42)], c2, x+s*1.2, .3, .6, 9) for s, c2 in ((-1, "#D0382B"), (1, SAR))] if i == 1 else m.box(.4, 1.2, .3, SAR, x-1.4, .5, 1.2, .04)
    m.lathe([(0, .7), (.5, .6), (.9, .1)], "#5AD0F0", 0, 4.3, 1.6, 8); [m.blob(r, "#DDF3F7", x, y, 1.8, .05, 1) for x, y, r in ((-1.0, 4.6, .4), (1.0, 4.5, .45), (1.6, 5.0, .25), (-1.6, 5.0, .22))]; return m
def ciftlik():
    """Kırmızı ambarlı, silolu yol kenarı çiftliği."""
    m = B("yol_ciftligi", "Kırmızı ambarlı çiftlik", 6000); P = [(-3.6, 0), (3.6, 0), (3.6, 3.6), (2.4, 5.6), (0, 6.8), (-2.4, 5.6), (-3.6, 3.6)]; m.prism(P, 8, "#A5322B", "z", -5); m.prism([(x*1.08, y+.18) for x, y in P[2:]]+[(x*1.0, y-.02) for x, y in P[2:][::-1]], 8.6, "#4A5560", "z", -5.3); m.box(3.0, 3.0, .1, "#7A231E", 0, 0, 3.0); [m.box(3.1, .16, .06, BEY, 0, y, 3.08) for y in (0, 1.45, 2.95)]; [m.box(.16, 3.1, .06, BEY, x, 0, 3.08) for x in (-1.5, 0, 1.5)]; m.box(1.2, 1.1, .1, "#3A1512", 0, 4.3, 3.0); [m.box(1.4, .12, .06, BEY, 0, y, 3.08) for y in (4.2, 5.4)]
    for x, h, r in ((5.4, 8.0, 1.5), (8.2, 6.2, 1.2)): m.lathe([(0, r), (h, r), (h+.9, .15)], [GRI, "#8A929B"], x, 0, -2.2, 13); [m.lathe([(h*u, r+.03), (h*u+.1, r+.03)], "#A9B0B6", x, 0, -2.2, 13) for u in (.25, .5, .75)]
    [m.box(6, .1, .06, BEY, 7.0, y, 2.6) for y in (.5, .95)]; [m.box(.12, 1.2, .12, BEY, 4.1+1.45*i, 0, 2.6) for i in range(5)]; return m
def tribun():
    m = B("tribun_otoyol", "Yol kenarı tribünü", 16000); W = 14; rows(m, W, 6, .9, 2.4, .5, .9, YSL, fill=.72, base="#B4B2AB", seat2=BEY); m.box(W+.3, .9, .3, "#B4B2AB", 0, 0, 3.0); chev(m, W-.6, .5, 0, .2, 3.17, YSL, 14); [m.tube([(x, 0, -3.2), (x, 6.6, -3.0), (x, 8.0, 1.6)], .14, BEY, 7) for x in (-6.6, -2.2, 2.2, 6.6)]; m.prism([(-3.4, 6.5), (2.8, 8.2), (2.8, 8.4), (-3.4, 6.7)], W+1, YSL, "x", -(W+1)/2); [m.prism([(-3.4, 6.7), (2.8, 8.4), (2.8, 8.46), (-3.4, 6.76)], 1.1, BEY, "x", -6.6+3.05*i) for i in range(5)]; flagrow(m, 5, 3.4, 9.6, [YSL, BEY, OR], z=-3.6); return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (gise, akaryakit, sarj, dinlenme, kontrol, bakim, motel, lojistik, kopru_lokanta, lastikci, yikama, ciftlik, tribun)]
