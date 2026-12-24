"""Dağ Geçidi yol kenarı: firkete okları, taş korkuluk, kaya ağı, etap takları, kilometre taşları, yayla hayvanları, izleyiciler. Yazı ve marka yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from orman import *
from kis import stones, yere
from araba import HEAD, number
S = lambda k, t, lim=1500, tough="topple": M(k, t, "sokak", tough, lim)
KIR, LAC, INK, KREM, TAS, TAS2, AH, YSL = "#D0382B", "#23407A", "#17191D", "#F0E6D2", "#9A9C9A", "#84888A", "#8A5A34", "#2E6B4F"
GRI = ["#9DA1A4", "#84898D", "#6D7277"]
def kaya(m, r, x=0, z=0, y=0, k=.8, c=GRI): m.blob(r, c, x, y+r*k*.5, z, .18, 1, (1.2, k, 1), flat=y)
def tas_korkuluk(): m = S("tas_korkuluk", "Taş yol korkuluğu", 1400, "break"); stones(m, 5.6, .85, z=.18); stones(m, 5.6, .85, z=-.18); m.box(5.8, .16, .62, "#B7B5AC", 0, .85, 0, .03); [m.box(.6, 1.2, .7, TAS, x, 0, 0, .05) or m.box(.7, .14, .8, "#B7B5AC", x, 1.2, 0, .03) for x in (-2.8, 2.8)]; return m
def celik_korkuluk(): m = S("celik_korkuluk", "Çelik yol bariyeri", 700, "break"); [m.box(.12, .95, .14, "#8A929B", x, 0, -.08) for x in (-3, -1, 1, 3)]; m.prism([(0, .42), (.07, .48), (.02, .56), (.02, .62), (.07, .70), (0, .76), (-.04, .76), (-.04, .42)], 7.2, "#D3D7DB", "x", -3.6); [m.box(.16, .12, .02, KIR if i % 2 else "#FFFFFF", -2.4+1.6*i, .53, .08) for i in range(4)]; return m
def ahsap_bariyer(): m = S("ahsap_bariyer", "Ahşap yol bariyeri", 700, "break"); [m.lathe([(0, .17), (1.0, .15)], AH, x, 0, -.2, 7, capcol=KESIT) for x in (-2.4, 0, 2.4)]; m.lathe([(-3.1, .18), (3.1, .18)], "#A5733E", 0, .72, .08, 8, "x", capcol=KESIT); [m.box(.2, .1, .03, KIR, x, .68, .26) for x in (-1.2, 1.2)]; return m
def firkete_ok():
    m = S("firkete_ok", "Firkete okları", 900, "break"); [m.box(.12, 1.7, .12, STEEL, x, 0, -.05) for x in (-1.9, 1.9)]; m.box(4.6, 1.0, .10, KIR, 0, .75, .06, .03); [m.prism([(x, .85), (x+.28, .85), (x+.62, 1.25), (x+.28, 1.65), (x, 1.65), (x+.34, 1.25)], .03, "#FFFFFF", "z", .11) for x in (-2.05, -1.2, -.35, .5, 1.35)]; return m
def aynali_direk(): m = S("viraj_aynasi", "Viraj aynası", 700); m.lathe([(0, .09), (3.2, .07)], "#E8622A", n=8); m.box(.5, .2, .5, CONC); m.lathe([(0, .78), (.10, .80), (.12, .66)], ["#E8622A", "#E8622A"], 0, 2.75, .06, 18, "z", capcol="#BFE0EA"); m.prism([(-.86, 3.1), (.86, 3.1), (.7, 3.5), (0, 3.66), (-.7, 3.5)], .28, "#E8622A", "z", .05); return m
def km_tasi(n, c):
    m = S(f"km_{n}", f"{n}. kilometre taşı", 700, "break"); P = [(-.42, 0), (.42, 0), (.42, .95)]+[(.42*math.cos(a), .95+.42*math.sin(a)) for a in [math.pi*i/8 for i in range(1, 8)]]+[(-.42, .95)]; m.prism(P, .34, "#EDEAE0", "z", -.17); m.prism([(x*1.03, max(.96, y)) for x, y in P if y >= .95], .36, c, "z", -.18)
    with m.at(z=.18): number(m, str(n), 0, .5, 0, .46, INK)
    grass(m, 7, .35, .6, col=("#7C9A38", "#567A2A")); return m
def km_1(): return km_tasi(1, KIR)
def km_5(): return km_tasi(5, "#E8A21E")
def km_8(): return km_tasi(8, LAC)
def firkete_no(n):
    m = S(f"firkete_{n}", f"{n}. firkete levhası", 900, "break"); [m.box(.10, 2.4, .10, STEEL, x, 0, 0) for x in (-.55, .55)]; m.box(1.7, 1.9, .10, LAC, 0, 1.2, .08, .04); m.box(1.56, 1.76, .02, "#F4F5F7", 0, 1.27, .125); m.box(1.46, 1.66, .02, LAC, 0, 1.32, .14); m.tube([(-.30, 1.42, .19), (-.30, 1.85, .19), (-.15, 2.0, .19), (.05, 1.88, .19), (.10, 1.42, .19)], .05, "#F4F5F7", 5)
    with m.at(z=.16): number(m, str(n), .42, 2.45, 0, .7, YEL)
    return m
def firkete_3(): return firkete_no(3)
def firkete_6(): return firkete_no(6)
def firkete_9(): return firkete_no(9)
def uyari(k, t, f): m = S(k, t, 700); m.box(.10, 2.3, .10, STEEL); m.prism([(-.80, 1.45), (.80, 1.45), (0, 2.85)], .06, KIR, "z", .05); m.prism([(-.58, 1.58), (.58, 1.58), (0, 2.60)], .03, "#F4F5F7", "z", .10); f(m); return m
def uyari_tas(): return uyari("uyari_tas", "Taş düşebilir levhası", lambda m: [m.prism([(-.40, 1.63), (.10, 1.63), (-.22, 2.16), (-.32, 1.96)], .02, INK, "z", .13)]+[m.box(.10, .10, .02, INK, x, y, .14) for x, y in ((.08, 2.02), (.18, 1.82), (.30, 1.66))])
def uyari_egim(): return uyari("uyari_egim", "Dik yokuş levhası", lambda m: [m.prism([(-.42, 1.65), (.42, 1.65), (.42, 1.98)], .02, INK, "z", .13), m.box(.24, .12, .02, INK, .02, 1.98, .14)])
def uyari_keci(): return uyari("uyari_keci", "Dağ keçisi levhası", lambda m: [m.prism([(-.24, 1.78), (.14, 1.78), (.22, 2.04), (.10, 2.08), (.06, 1.98), (-.24, 1.98)], .02, INK, "z", .13)]+[m.box(.04, .18, .02, INK, x, 1.62, .14) for x in (-.20, -.10, .02, .12)]+[m.tube([(.14, 2.06, .14), (.06, 2.2, .14), (-.04, 2.16, .14)], .02, INK, 4)])
def yon():
    m = S("yon_dag", "Geçit yön levhaları", 900); m.lathe([(0, .13), (3.3, .10)], AH, n=7, capcol=KESIT)
    for i, (c, s, a) in enumerate(((YEL, 1, 12), (YEL, -1, -14), (KIR, 1, -6), (YEL, 1, 26))):
        with m.at(0, 2.85-.42*i, 0, ry=a): m.prism([(-.6*s, 0), (.7*s, 0), (.95*s, .16), (.7*s, .32), (-.6*s, .32)], .06, c, "z", .10); m.box(.12, .32, .02, KIR if c == YEL else "#FFFFFF", .55*s, 0, .165); m.box(.7, .06, .02, INK, -.05, .13, .165)
    kaya(m, .5); return m
def start_dag():
    """Taş ayaklı, ahşap kirişli geçit takı."""
    m = S("start_dag", "Taş ayaklı geçit takı", 4600, "solid"); W = 9.4
    for s in (-1, 1):
        for k in range(4):
            with m.at(s*W, 0, 0, ry=90*k): stones(m, 1.9, 4.6, z=.92)
        m.box(2.3, .3, 2.3, "#B7B5AC", s*W, 4.6, 0, .05); [m.box(.34, 3.2, .34, AH, s*W+x, 4.9, z) for x in (-.6, .6) for z in (-.6, .6)]; flagpole(m, s*W, 9.4, 0, 2.2, KIR if s < 0 else YEL)
    [m.box(2*W+2.6, .42, .38, "#A5733E", 0, 8.0, z) for z in (-.6, .6)]; cati(m, 2*W+2.4, 2.2, 8.4, 1.2, "#4A5560", AH, .4, .4) ; m.box(2*W-3, 1.4, .2, LAC, 0, 6.3, .55, .05); chev(m, 2*W-4.4, .84, 0, 6.58, .68, YEL, 14, .04); [m.tube([(s*(W-.8), 6.0, z), (s*(W-2.6), 8.0, z)], .16, AH, 6) for s in (-1, 1) for z in (-.6, .6)]; return m
def kaya_kapi():
    """Yolun üstüne kemer olan doğal kaya."""
    m = S("kaya_kapi", "Kaya kemeri", 2600, "solid"); kemer(m, 23.5, 11.5, 2.6, 3.4, ["#8C9094", "#82868A", "#9A9DA0", "#8F9396"], n=14, kalin=2.0); [kaya(m, r, x, z) for x, z, r in ((-13.8, 2.0, 1.2), (13.6, 2.2, 1.4), (-10.6, 2.6, .7), (10.4, 2.4, .6), (14.4, -1.2, 1.0))]
    [m.blob(r, YOSUN, x, y, 0, .14, 1, (1.6, .35, 1)) for x, y, r in ((-4, 11.6, 1.0), (1, 12.3, 1.3), (5.4, 11.0, 1.0))]; [cam(m, h, h*.27, x, .1, y, 5) for x, y, h in ((-2.4, 11.9, 2.8), (2.6, 11.8, 3.4))]; [m.box(.8, .5, .3, "#FFD27A", x, 7.7, 1.6, .05) for x in (-7.4, 7.4)]; return m
def balon_dag():
    m = S("balon_dag", "Şişme etap takı", 1400, "break"); W, H = 8.8, 7.0; P = [(-W, 0), (-W, H*.55), (-W*.72, H*.86), (0, H), (W*.72, H*.86), (W, H*.55), (W, 0)]; C = [KIR, "#F4F5F7", LAC, LAC, "#F4F5F7", KIR]
    for i in range(6): a, b = P[i], P[i+1]; m.tube([(a[0], a[1], 0), (b[0], b[1], 0)], .62, C[i], 9); i and m.blob(.64, C[i], a[0], a[1], 0, 0, 1)
    [m.box(1.5, .3, 1.7, INK, s*W, 0, 0, .05) for s in (-1, 1)]; return m
def lamba(): m = S("lamp_dagyolu", "Dağ yolu lambası", 700); m.lathe([(0, .22), (.5, .14), (5.0, .08)], [TAS, "#3A444E"], n=8); m.tube([(0, 4.9, 0), (.4, 5.4, 0), (1.2, 5.5, 0)], .06, "#3A444E", 6); m.box(.8, .14, .34, "#3A444E", 1.4, 5.42, 0, .03); m.box(.66, .05, .26, "#FFE3A6", 1.4, 5.37, 0); return m
def fener(): m = S("lamp_tas", "Taş ayaklı fener", 700); m.box(.7, 1.1, .7, TAS, 0, 0, 0, .05); m.box(.84, .14, .84, "#B7B5AC", 0, 1.1, 0, .03); m.lathe([(0, .07), (1.9, .06)], INK, 0, 1.24, 0, 7); m.box(.38, .5, .38, "#FFD27A", 0, 3.1, 0); [m.box(.05, .5, .05, INK, sx*.2, 3.1, sz*.2) for sx in (-1, 1) for sz in (-1, 1)]; m.lathe([(0, .38), (.3, .04)], INK, 0, 3.6, 0, 4, ph=.5); return m
def direk(): m = S("direk_dag", "Enerji nakil direği", 900); lattice(m, 0, 0, 9.5, .8, "#8A929B"); [m.box(3.4-.8*i, .14, .14, "#8A929B", 0, 7.4+1.0*i, 0) for i in range(3)]; [m.lathe([(0, .05), (.35, .08)], "#5B8FA6", s*(1.6-.4*i), 7.04+1.0*i, 0, 6) for i in range(3) for s in (-1, 1)]; return m
def teleferik_direk():
    m = S("teleferik_diregi", "Teleferik direği ve kabin", 2200, "solid"); m.lathe([(0, .55), (.6, .32), (10, .22)], [CONC, "#D5D8DB"], n=9); m.box(5.2, .3, .4, "#8A929B", 0, 9.8, 0, .04); [m.tube([(s*2.4, 10.2, -7), (s*2.4, 10.05, 0), (s*2.4, 10.4, 7)], .035, INK, 4) for s in (-1, 1)]; [m.lathe([(-.05, .26), (.05, .26)], INK, s*2.4, 9.85, z, 10, "x") for s in (-1, 1) for z in (-.5, 0, .5)]
    for s, z, c in ((-1, 2.6, KIR), (1, -2.8, YEL)): x = s*2.4; m.tube([(x, 10.1, z), (x+.3, 9.0, z), (x, 8.1, z)], .05, INK, 5); m.box(1.6, 1.7, 1.5, c, x, 6.4, z, .2); m.box(1.64, .75, 1.54, GLASSB, x, 7.1, z, .08); m.box(.9, .1, .7, INK, x, 8.1, z)
    return m
def kaya_agi():
    """Çelik ağla tutulan kaya yamacı."""
    m = S("kaya_agi", "Çelik ağlı yamaç", 3000, "solid"); katman(m, 4.6, 2.0, 5.2, 0, -1.4, 0, 12, 4, GRI+["#7A7F84"], .74, etek=.12, jit=.12, ust="#6E8A44"); [m.tube([(x*1.02, .2, 1.05), (x*.94, 2.6, .75), (x*.82, 5.2, .1)], .045, "#5B626A", 4) for x in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6)]; [m.tube([(-3.7+.12*y, y, 1.05-.16*y), (0, y+.1, 1.12-.16*y), (3.7-.12*y, y, 1.05-.16*y)], .035, "#5B626A", 4) for y in (.7, 1.6, 2.5, 3.4, 4.3)]; [m.blob(.14, KIR, x, y, 1.12-.17*y, 0, 0) for x in (-2.4, 0, 2.4) for y in (1.6, 3.4)]; return m
def tas_yigini(): m = S("tas_yigini", "Düşmüş kayalar", 900, "burst"); [kaya(m, r, x, z) for x, z, r in ((0, 0, 1.0), (1.5, .3, .7), (-1.4, .2, .8), (.6, 1.0, .45), (-.6, 1.1, .35), (2.3, .9, .3))]; return m
def ayi_heykeli():
    m = S("kartal_heykeli", "Taş kartal heykeli", 1500, "solid"); m.box(2.2, 1.5, 2.2, TAS, 0, 0, 0, .1); m.box(2.5, .2, 2.5, "#B7B5AC", 0, 1.5, 0, .04); c = ["#C9A24A", "#B08A36", "#DDBB66"]; m.blob(.62, c, 0, 2.55, 0, .06, 1, (.85, 1.25, .8)); m.blob(.36, "#F1ECDE", 0, 3.45, .16, .05, 1); m.prism([(.42, 3.42), (.74, 3.32), (.70, 3.20), (.42, 3.30)], .14, YEL, "x", -.07)
    for s in (-1, 1): m.prism([(s*.35, 2.7), (s*1.2, 3.9), (s*2.4, 4.7), (s*2.1, 3.9), (s*2.0, 3.4), (s*1.6, 3.1), (s*1.4, 2.6), (s*.9, 2.4)], .16, c[1] if s > 0 else c[0], "z", -.1); m.tube([(s*.2, 1.9, .1), (s*.22, 1.72, .3)], .09, YEL, 5)
    m.prism([(-.3, 2.0), (.3, 2.0), (.5, 1.75), (-.5, 1.75)], .2, c[1], "z", -.5); return m
def can(): m = S("dag_cani", "Geçit çanı", 900, "break"); [m.box(.26, 3.0, .26, AH, s*1.1, 0, 0) for s in (-1, 1)]; m.box(3.0, .28, .34, "#A5733E", 0, 3.0, 0); [m.tube([(s*1.1, 2.3, 0), (s*.5, 3.0, 0)], .09, AH, 5) for s in (-1, 1)]; swing(m, "can", (0, 2.95, 0), (1, 0, 0), lambda m: [m.lathe([(0, .62), (.12, .54), (.7, .40), (1.0, .22), (1.1, .06)], ["#B8862A", "#D9A21E", "#D9A21E", "#E9BE4A"], 0, 1.75, 0, 12), m.blob(.12, INK, 0, 1.7, 0, 0, 0)], 8, .8); m.box(3.4, .3, 1.2, TAS, 0, 0, 0, .05); return m
def cesme(): 
    m = S("dag_cesmesi", "Taş dağ çeşmesi", 1500, "break"); stones(m, 2.2, 2.0, z=-.5, t=.3); m.prism([(-1.3, 2.0), (1.3, 2.0), (0, 2.8)], .7, "#4A5560", "z", -.85); m.box(2.6, .7, 1.4, TAS, 0, 0, .4, .06); m.box(2.2, .04, 1.0, "#4FB0CC", 0, .69, .4); m.tube([(0, 1.35, -.3), (0, 1.35, .1), (0, 1.2, .16)], .06, STEEL, 6); m.tube([(0, 1.18, .16), (0, .72, .24)], .045, "#BFE6F2", 5); return m
def keci_(m, x=0, z=0, y=0, ry=0, k=1.0, c="#F1EBDD", boynuz=1):
    with m.at(x, y, z, ry=ry, k=k):
        d = shade(c, .84); m.rings([[(a*w, yy+b*h, zz) for a, b in ngon(1, 8)] for zz, w, h, yy in ((-.55, .14, .18, .82), (-.3, .23, .27, .80), (.25, .21, .27, .82), (.5, .13, .20, .90))], [c, shade(c, 1.06), c], capcol=d); [m.tube([(sx*.13, .7, zz), (sx*.13, .36, zz+.03), (sx*.12, .02, zz)], [.075, .045, .04], d, 5) for sx in (-1, 1) for zz in (-.4, .36)]
        m.tube([(0, .95, .42), (0, 1.22, .62)], [.13, .09], c, 6); m.rings([[(a*w, yy+b*h, zz) for a, b in ngon(1, 7)] for zz, w, h, yy in ((.52, .08, .10, 1.28), (.70, .09, .10, 1.27), (.92, .045, .05, 1.18))], [c, shade(c, 1.08)], capcol=INK); m.tube([(0, 1.12, .84), (0, .98, .82)], [.035, .01], d, 4); [m.tube([(s*.05, 1.36, .60), (s*.09, 1.58, .50), (s*.13, 1.62, .30), (s*.15, 1.5, .14)], [.035, .03, .022, .006], "#6E5A44", 5) for s in (-1, 1)] if boynuz else None; m.tube([(0, .95, -.55), (0, 1.02, -.68)], [.05, .02], d, 4)
def dag_kecisi(): m = S("dag_kecisi", "Kayadaki dağ keçisi", 1600, "break"); kaya(m, 1.2, k=.9); keci_(m, 0, 0, 1.18, 25, 1.1, "#A5845C"); return m
def keciler(): m = S("keciler", "Beyaz keçiler", 2600, "break"); [keci_(m, x, z, 0, r, k, c) for x, z, r, k, c in ((-1.3, 0, 30, 1.0, "#F1EBDD"), (.2, .5, -25, .9, "#B08A60"), (1.5, -.1, 60, 1.0, "#F1EBDD"), (.7, 1.3, 10, .6, "#F1EBDD"))]; return m
def inek():
    m = S("yayla_inegi", "Çanlı yayla ineği", 1500, "break"); c, b = "#F3EEE4", "#8A5230"; m.rings([[(a*w, y+q*h, z) for a, q in ngon(1, 9)] for z, w, h, y in ((-1.0, .26, .32, 1.12), (-.75, .42, .46, 1.08), (.1, .46, .48, 1.06), (.7, .36, .42, 1.12), (.92, .22, .30, 1.2))], [b, c, b, c], capcol=c); [m.tube([(sx*.27, .85, z), (sx*.27, .42, z+.03), (sx*.26, .02, z)], [.13, .08, .075], c, 6) for sx in (-1, 1) for z in (-.72, .62)]
    m.tube([(0, 1.25, .8), (0, 1.42, 1.15)], [.24, .17], b, 7); m.rings([[(a*w, y+q*h, z) for a, q in ngon(1, 8)] for z, w, h, y in ((1.05, .15, .17, 1.50), (1.25, .16, .18, 1.46), (1.62, .11, .11, 1.30))], [b, c], capcol="#E3A79A"); [m.tube([(s*.12, 1.62, 1.12), (s*.30, 1.70, 1.12), (s*.34, 1.86, 1.16)], [.045, .035, .01], "#E6DCC4", 5) for s in (-1, 1)]; m.lathe([(0, .13), (.2, .09), (.24, .03)], "#D9A21E", 0, .92, 1.12, 8); m.tube([(0, 1.2, -1.0), (0, .55, -1.12)], [.035, .05], c, 5); m.blob(.16, "#E3A79A", 0, .68, -.45, 0, 1, (1.2, .8, 1.2)); return m
def koyunlar():
    m = S("koyunlar", "Koyun sürüsü", 2600, "break")
    for x, z, a, k in ((-1.4, 0, 20, 1.0), (.1, .5, -30, 1.0), (1.5, 0, 70, .95), (.6, -.9, 10, .9), (-.5, 1.5, 40, .6)):
        with m.at(x, 0, z, ry=a, k=k): m.blob(.46, ["#F4F0E6", "#E6E0D2"], 0, .72, 0, .12, 1, (.85, .78, 1.2)); m.blob(.18, "#3A342E", 0, .90, .58, .04, 1, (.8, 1, 1.2)); [m.tube([(sx*.2, .5, zz), (sx*.2, .02, zz)], .05, "#3A342E", 5) for sx in (-1, 1) for zz in (-.28, .28)]
    return m
def coban_kopegi():
    m = S("coban_kopegi", "Çoban köpeği", 900, "break"); c, w = "#2E2A28", "#F1ECE0"; m.rings([[(a*r, y+b*h, z) for a, b in ngon(1, 7)] for z, r, h, y in ((-.42, .10, .13, .56), (-.1, .16, .19, .55), (.32, .15, .20, .58))], [c, w], capcol=c); [m.tube([(sx*.09, .48, z), (sx*.09, .02, z)], [.05, .035], w, 5) for sx in (-1, 1) for z in (-.32, .26)]; m.tube([(0, .66, .28), (0, .86, .46)], [.12, .09], w, 6); m.blob(.13, c, 0, .92, .52, .04, 1); m.box(.09, .08, .18, w, 0, .84, .60, .02); [m.prism([(s*.04, 1.0), (s*.13, 1.0), (s*.10, 1.16)], .05, c, "z", .46) for s in (-1, 1)]; m.tube([(0, .62, -.42), (0, .78, -.62), (0, .92, -.60)], [.05, .06, .02], c, 5); return m
def marmot(): m = S("dag_sincabi", "Dağ sincapları", 900, "break"); kaya(m, .8); [m.blob(.2, "#A5764A", x, y+.24, z, .05, 1, (.85, 1.35, .8)) or m.blob(.13, "#B98A5C", x, y+.58, z+.04, .04, 1) or m.box(.05, .05, .04, INK, x, y+.56, z+.17) for x, y, z in ((-.2, .62, .1), (.95, 0, .4), (-1.1, 0, .3))]; return m
def cadir(): m = S("dag_cadiri", "Dağcı çadırları", 1200, "break"); [(m.X.append(m.X[-1] @ m.at(x, 0, z, ry=a).a), m.prism([(-1.2, 0), (1.2, 0), (.6, 1.1), (0, 1.35), (-.6, 1.1)], 2.4, c, "z", -1.2), m.prism([(-.5, 0), (.5, 0), (0, 1.0)], .05, "#2A2622", "z", 1.18), m.X.pop()) for x, z, a, c in ((-1.6, 0, 18, "#E8622A"), (1.5, -.3, -20, "#2F86C4"))]; [m.box(.35, .5, .3, c, x, 0, 1.6, .06) for x, c in ((-.2, KIR), (.3, YSL))]; return m
def tirmanici():
    """Kaya duvarında iki tırmanıcı."""
    m = S("tirmanis_kayasi", "Tırmanış kayası", 3000, "solid"); katman(m, 2.6, 2.0, 7.0, 0, -.6, 0, 11, 5, GRI, .70, etek=.18, jit=.12, ust="#6E8A44"); [m.tube([(x, 7.0, .6), (x, y+1.0, 1.75), (x, .1, 2.2)], .025, c, 4) for x, y, c in ((-.9, 3.4, YEL), (.9, 1.6, KIR))]
    for x, y, c in ((-.9, 3.4, LAC), (.9, 1.6, "#E8622A")): person(m, x, 1.75-.13*y+.1, y, c, ry=180, arm=2, hat=YEL)
    [m.blob(.10, [KIR, YEL, "#2F86C4"][i % 3], -1.4+.55*(i*7 % 6), .9+.62*i, 1.95-.14*(.9+.62*i), 0, 0) for i in range(9)]; person(m, .4, 3.0, 0, YSL, ry=180, arm=1); return m
def izleyici_kaya(): m = S("izleyici_kaya", "Kayalardaki izleyiciler", 2600, "break"); [kaya(m, r, x, 0, k=.8) for x, r in ((-1.9, .9), (0, 1.1), (1.9, .85))]; [person(m, x, .1, y, arm=a) for x, y, a in ((-2.1, .72, 1), (-.3, .88, 2), (.4, .88, 1), (1.9, .68, 0))]; [flagpole(m, x, y, .2, 1.8, c, .9, .5) for x, y, c in ((.05, 1.5, KIR), (-1.6, 1.2, YEL))]; [person(m, x, 1.4, 0, arm=1) for x in (-1.0, 1.1)]; return m
def izleyici_duvar(): m = S("izleyici_duvar", "Taş duvardaki izleyiciler", 2800, "break"); stones(m, 5.4, .95, z=.2, t=.3); m.box(5.6, .14, .6, "#B7B5AC", 0, .95, .15, .03); [sitter(m, x, 1.09, .1) for x in (-2.2, -1.4, .2, 1.0, 2.2)]; [person(m, x, -.6, 0, arm=a) for x, a in ((-1.8, 2), (-.6, 1), (.6, 2), (1.7, 1))]; return m
def izleyici_can(): m = S("izleyici_can", "Çan çalan izleyiciler", 1900, "break"); [person(m, x, z, 0, c, arm=1, hat=h) for x, z, c, h in ((-1.2, 0, KIR, YEL), (0, .2, LAC, None), (1.2, 0, "#E8622A", KIR))]; [m.lathe([(0, .24), (.3, .17), (.4, .05)], "#D9A21E", x+.42, .85, z+.3, 9) for x, z in ((-1.2, 0), (0, .2), (1.2, 0))]; flagpole(m, 2.0, 0, 0, 3.0, KIR, 1.2, .8); return m
def bayrakci(): m = S("bayrakci_dag", "Bayraklı görevli", 1000, "break"); m.box(1.5, .5, 1.3, TAS, 0, 0, 0, .05); person(m, 0, 0, .5, "#E8622A", hat=YEL, arm=1); flagpole(m, .42, 1.4, .12, 1.7, YEL, .9, .6); [m.tube([(sx*.7, .5, .6), (sx*.7, 1.3, .6)], .03, STEEL, 4) for sx in (-1, 1)]; m.tube([(-.7, 1.3, .6), (.7, 1.3, .6)], .03, STEEL, 4); return m
def kameraman(): m = S("kameraman_dag", "Yamaçtaki kameraman", 1100, "break"); kaya(m, 1.2, k=.7); person(m, -.1, -.1, 1.0, LAC, hat=INK, arm=0); [m.tube([(.0, 2.2, .45), (.5*math.cos(a), .95, .45+.4*math.sin(a))], .03, INK, 4) for a in (.4, 2.6, 4.6)]; m.box(.26, .28, .56, INK, 0, 2.2, .5, .03); m.cyl(.10, .24, INK, 0, 2.34, .76, 8, axis="z", capcol=GLASSB); return m
def zaman(): m = S("zaman_dag", "Zaman kontrol kulübesi", 1500, "break"); m.box(2.6, .2, 2.2, CONC); m.box(2.3, 1.1, 1.9, KIR, 0, .2, 0, .03); m.box(2.2, 1.1, 1.8, GLASSB, 0, 1.3, 0); [m.box(.12, 1.1, .12, "#FFFFFF", sx*1.08, 1.3, sz*.88) for sx in (-1, 1) for sz in (-1, 1)]; m.box(2.8, .2, 2.4, "#4A5560", 0, 2.4, 0, .04); m.box(1.9, .6, .14, INK, 0, 2.65, .8, .03); [m.box(.22, .36, .03, "#FF5A3A", x, 2.77, .88) for x in (-.66, -.34, .1, .42)]; chev(m, 2.1, .3, 0, .5, .96, YEL, 5, .03); return m
def isildak(): m = S("isik_dag", "Ayaklı ışıldak", 1000); [m.tube([(0, 1.1, 0), (math.cos(a)*1.0, .02, math.sin(a)*1.0)], .05, YEL, 5) for a in (.5, 2.6, 4.7)]; m.cyl(.06, 3.8, STEEL, 0, .8, 0, 7); m.box(1.6, .08, .08, STEEL, 0, 4.5, 0); [m.box(.6, .45, .2, INK, x, 4.3, .12, .03) or m.box(.5, .36, .03, HEAD, x, 4.345, .23) for x in (-.5, .5)]; return m
def saman(): m = S("saman_dag", "Saman balyaları", 900, "break"); [m.box(1.3, .62, .75, "#DDB04A" if (i+r) % 2 else "#CF9F3C", -1.9+1.33*i+.4*r, .62*r, 0, .05) for r in range(2) for i in range(4-r)]; m.box(4.8, .55, .04, KIR, .06, .04, .40); chev(m, 4.4, .34, .06, .13, .43, "#FFFFFF", 7, .02); return m
def ot_balyasi(): m = S("ot_balyalari", "Yuvarlak ot balyaları", 700, "break"); [m.lathe([(-.6, .7), (.6, .7)], "#C9B24A", x, y, z, 14, "x", capcol="#B39A36") for x, y, z in ((-.7, .7, 0), (.75, .7, .1), (0, 1.88, .05))]; return m
def odunluk(): m = S("odunluk", "Çatılı odunluk", 1900, "break"); R = m.rnd; [m.cyl(R.uniform(.12, .15), .8, [KABUK, "#7A5638", KABUK2][(i+k) % 3], -1.3+.29*i, .16+.26*k, -.4, 6, axis="z", capcol=[KESIT, "#C99A5E"][(i+k) % 2]) for k in range(5) for i in range(10)]; [m.box(.12, 1.9, .12, AH, x, 0, z) for x in (-1.6, 1.6) for z in (-.4, .4)]; m.prism([(-.8, 1.8), (.9, 2.2), (.9, 2.32), (-.8, 1.92)], 3.8, "#4A5560", "x", -1.9); return m
def cit(): m = S("yayla_citi", "Yayla çiti", 700, "break"); [m.box(.14, 1.2, .14, AH, x, 0, 0) for x in (-2.8, -.95, .95, 2.8)]; [m.box(6.0, .16, .07, "#A5733E", 0, y, .1) for y in (.35, .75)]; [m.tube([(x, .3, .16), (x+1.7, .95, .16)], .05, "#A5733E", 4) for x in (-2.7, -.85, 1.0)]; return m
def bayrak(): m = S("bayrak_dag", "Etap bayrakları", 1300); [flagpole(m, x, 0, 0, 5.6-.3*(i % 2), c, 1.4, .9, f"b{i}") for i, (x, c) in enumerate(((-2.4, KIR), (-.8, "#F4F5F7"), (.8, YEL), (2.4, LAC)))]; [m.box(.4, .2, .4, CONC, x, 0, 0) for x in (-2.4, -.8, .8, 2.4)]; return m
def dilek_ip():
    """Rengârenk geçit bayrakları gerili iki direk."""
    m = S("gecit_bayraklari", "Geçit bayrak ipi", 1500, "break"); [m.lathe([(0, .11), (4.8, .07)], AH, s*3.6, 0, 0, 6) for s in (-1, 1)]; [kaya(m, .6, s*3.6, 0, k=.7) for s in (-1, 1)]; f = lambda u: 4.7-1.0*(1-u*u); m.tube([(-3.6+7.2*i/12, f(-1+2*i/12), 0) for i in range(13)], .02, INK, 3); [m.prism([(x-.2, y-.05), (x+.2, y-.05), (x+.17, y-.55), (x-.17, y-.55)], .02, ["#2F86C4", "#F4F5F7", KIR, YSL, YEL][i % 5], "z", -.01) for i, (x, y) in enumerate([(-3.2+.46*i, f((-3.2+.46*i)/3.6)) for i in range(15)])]; return m
def tas_kule(): m = S("tas_kule", "Üst üste yol taşları", 700, "break"); y = 0; [m.blob(r, GRI, dx, sum(q[0]*1.0 for q in ((.62, 0), (.5, .05), (.4, -.04), (.3, .03), (.2, 0))[:i])+r*.4, 0, .12, 1, (1.3, .6, 1.1), flat=0 if i == 0 else None) for i, (r, dx) in enumerate(((.62, 0), (.5, .05), (.4, -.04), (.3, .03), (.2, 0)))]; return m
def bank(): m = S("seyir_banki", "Seyir bankı", 700, "break"); [tomruk(m, .14, .7, s*.8, .14, -.35, "z") or m.box(.2, .2, .5, AH, s*.8, .24, 0) for s in (-1, 1)]; [m.box(2.3, .09, .22, "#A9763F", 0, .42, z) for z in (-.22, .02, .26)]; [m.box(2.3, .2, .07, "#A9763F", 0, y, -.36) for y in (.66, .94)]; [m.box(.1, .8, .1, AH, s*.9, .42, -.40) for s in (-1, 1)]; return m
def durbun(): m = S("durbun_dag", "Manzara dürbünü", 700); m.box(.7, .16, .7, CONC); m.lathe([(0, .12), (1.2, .09)], LAC, 0, .16, 0, 8); m.box(.5, .30, .5, STEEL, 0, 1.36, 0, .06); [m.cyl(.10, .26, INK, s*.13, 1.52, .22, 8, axis="z", capcol=GLASSB) for s in (-1, 1)]; return m
def bisikletler(): 
    m = S("dag_bisikletleri", "Dağ bisikletleri", 2200, "break"); m.tube([(-1.6, 0, -.3), (-1.6, .8, -.3), (1.6, .8, -.3), (1.6, 0, -.3)], .04, STEEL, 5)
    for x, c in ((-1.0, KIR), (0, YEL), (1.0, "#2F86C4")):
        for z in (-.55, .55): m.tube([(x, .40+.38*math.cos(a), z+.38*math.sin(a)) for a in [2*math.pi*i/12 for i in range(12)]], .045, INK, 4, closed=True)
        [m.tube([a, b], .03, c, 4) for a, b in (((x, .4, -.55), (x, .85, -.2)), ((x, .85, -.2), (x, .82, .35)), ((x, .82, .35), (x, .4, .0)), ((x, .4, 0), (x, .85, -.2)), ((x, .4, .55), (x, 1.0, .36)), ((x, .4, 0), (x, .4, -.55)))]; m.tube([(x-.26, 1.02, .34), (x+.26, 1.02, .34)], .025, INK, 4); m.box(.13, .06, .26, INK, x, .92, -.24, .02)
    return m
def kar_kuregi(): m = S("tuz_kutusu", "Yol tuz kutusu", 700, "break"); m.prism([(-.5, 0), (.5, 0), (.5, .7), (-.5, 1.0)], 1.5, YEL, "x", -.75) if 0 else m.box(1.5, .8, 1.0, YEL, 0, 0, 0, .05); m.prism([(-.55, .98), (.55, .78), (.55, .86), (-.55, 1.08)], 1.6, INK, "x", -.8); [m.box(.2, .5, .02, INK, x, .15, .51) for x in (-.45, .45)]; m.tube([(.95, .02, .2), (1.05, 1.5, -.1)], .03, AH, 4); m.box(.36, .4, .05, KIR, .94, 0, .24); return m
def jeneratorlu(): m = S("ses_kulesi", "Ses ve ekran kulesi", 1700); lattice(m, -1.7, 0, 5.2, .5, "#8A929B"); lattice(m, 1.7, 0, 5.2, .5, "#8A929B"); m.box(4.2, .3, .5, "#8A929B", 0, 5.2, 0); m.box(2.7, 1.9, .2, INK, 0, 2.7, .1, .03); m.box(2.5, 1.7, .03, "#2F86C4", 0, 2.8, .22); m.prism([(-1.25, 2.8), (1.25, 2.8), (.6, 3.6), (.1, 3.2), (-.5, 4.0)], .02, "#F4F5F7", "z", .235); [m.box(.6, .5, .5, INK, s*1.7, 5.5+.0, .1, .03) or m.cyl(.18, .04, "#4A5058", s*1.7, 5.75, .34, 9, axis="z") for s in (-1, 1)]; return m
def koni(): m = S("dag_konileri", "Yol konileri", 700, "break"); [m.box(.46, .06, .46, INK, x, 0, z) or m.lathe([(.06, .17), (.32, .115), (.48, .08), (.72, .035)], ["#F0601E", "#F4F5F7", "#F0601E"], x, 0, z, 9) for x, z in ((-1.1, 0), (0, .1), (1.1, 0))]; return m
def helis(): m = S("helipad", "Kurtarma pisti", 900, "break"); m.lathe([(0, 3.4), (.22, 3.3)], "#5D666E", n=18, capcol="#5D666E"); m.lathe([(.22, 2.9), (.25, 2.9)], YEL, n=18, capcol=YEL); m.lathe([(.25, 2.6), (.27, 2.6)], "#5D666E", n=18, capcol="#5D666E"); [m.box(.36, .03, 2.4, "#FFFFFF", s*.7, .27, 0) for s in (-1, 1)]; m.box(1.1, .03, .36, "#FFFFFF", 0, .27, 0); [m.blob(.12, KIR if i % 2 else YEL, 3.1*math.cos(a), .3, 3.1*math.sin(a), 0, 0) for i, a in enumerate([2*math.pi*i/8 for i in range(8)])]; return m
def _y(f): return lambda: yere(f())
ALL = [_y(f) for f in (tas_korkuluk, celik_korkuluk, ahsap_bariyer, firkete_ok, aynali_direk, km_1, km_5, km_8, firkete_3, firkete_6, firkete_9, uyari_tas, uyari_egim, uyari_keci, yon, start_dag, kaya_kapi, balon_dag, lamba, fener, direk, teleferik_direk, kaya_agi, tas_yigini, ayi_heykeli, can, cesme, dag_kecisi, keciler, inek, koyunlar, coban_kopegi, marmot, cadir, tirmanici, izleyici_kaya, izleyici_duvar, izleyici_can, bayrakci, kameraman, zaman, isildak, saman, ot_balyasi, odunluk, cit, bayrak, dilek_ip, tas_kule, bank, durbun, bisikletler, kar_kuregi, jeneratorlu, koni, helis)]
