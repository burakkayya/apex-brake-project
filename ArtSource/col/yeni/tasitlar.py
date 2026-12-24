"""Çöl'de yol kenarında duran araçlar. Yarışa girmezler; marka ve resmi kurum kimliği yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from kum import kilim, varil, birikinti, deve, testi
OR, TURK, KREM = "#E8622A", "#1F8A8F", "#EFE4CE"
def tanker():
    def ek(m): m.lathe([(-3.8, .55), (-3.65, 1.0), (1.05, 1.0), (1.2, .55)], [LG, "#C9CED4", LG], 0, 1.85, 0, 16, "z", capcol=LG); [m.lathe([(z-.06, 1.03), (z+.06, 1.03)], OR, 0, 1.85, 0, 16, "z", capcol=OR) for z in (-2.9, -1.3, .3)]; m.box(.8, .1, 4.2, DARK, 0, 2.84, -1.3); [m.cyl(.25, .14, STEEL, 0, 2.9, z, 10) for z in (-2.6, -1.3, 0)]; [m.tube([(s*.4, 2.9, -3.3), (s*.4, 3.2, -3.3), (s*.4, 3.2, .7), (s*.4, 2.9, .7)], .025, YEL, 4) for s in (-1, 1)]
    return kamyon("tanker", "Su tankeri", TURK, ek)
def boru_kamyonu():
    def ek(m): [m.box(.14, 1.7, .14, DARK, s*1.12, .85, z) for s in (-1, 1) for z in (-3.6, -1.4, .9)]; [m.cyl(.30, 5.6, "#B9632F" if (i+r) % 2 else "#A85628", -.78+(i+.5*(r % 2))*.60, 1.2+.52*r, -4.4, 10, axis="z", capcol="#2B2017") for r in range(3) for i in range(4-(r % 2))]
    return kamyon("boru_kamyonu", "Boru kamyonu", "#C8332B", ek)
def destek_kamyonu():
    def ek(m): m.box(2.4, 2.5, 5.2, KREM, 0, .9, -1.3, .05); sidebox(m, 5.0, .5, OR, -1.3, 1.2, 1.205, .012); sidebox(m, 5.0, .16, TURK, -1.3, 1.85, 1.205, .012); [m.lathe([(0, .44), (.24, .44)], TIRE, x, 3.4, z, 14, capcol=LG) for x, z in ((-.5, -2.6), (.5, -2.6), (0, -1.6))]; m.box(1.6, .5, 1.0, "#3E5A3A", 0, 3.4, .2, .05); [m.box(.2, .5, .34, c, 1.24, 2.4, z, .03) for z, c in ((-3.2, RED), (-2.8, RED), (.6, "#2C64B8"))]
    return kamyon("destek_kamyonu", "Ralli destek kamyonu", KREM, ek, 5200)
def tir_col(): 
    def ek(m): m.box(2.5, .24, 9.6, "#8A6A48", 0, .95, -1.6); [m.lathe([(-1.6, 1.0), (1.6, 1.0)], LG, 0, 2.2, z, 16, "z", capcol="#AEB6BD") if 0 else m.cyl(1.0, 2.4, "#C9CED4", 0, 1.2, z, 16, capcol="#AEB6BD") for z in (-5.0, -2.6, -.2, 2.0)]; [m.cyl(1.04, .1, OR, 0, y, z, 16) for z in (-5.0, -2.6, -.2, 2.0) for y in (1.7, 2.9)]
    return cekici("tir_col", "Tank taşıyan tır", "#7A2E2A", ek)
def cip_kum():
    def ek(m): m.box(1.3, .3, 1.6, "#3E5A3A", 0, 2.02, -.9, .05); m.box(.5, .36, .6, OR, -.35, 2.32, -1.1, .04); m.tube([(.95, .9, .9), (.92, 1.4, .7), (.78, 1.95, .35), (.78, 2.2, .35)], .05, DARK, 6)
    return cip("cip_kum", "Kum rengi arazi aracı", "#D8B070", ek)
def gezi_cipi(): return acik_cip("gezi_cipi", "Açık gezi cipi", "#C9A15E", lambda m: m.box(.9, .3, .4, "#3E5A3A", 0, 1.14, -1.6, .04))
def pikap_col():
    def ek(m): varil(m, -.35, -1.9, "#2C64B8", 1.15, r=.28, h=.85); varil(m, .35, -1.9, "#C8332B", 1.15, r=.28, h=.85); m.box(1.2, .5, .6, "#C29A5E", 0, 1.15, -1.1, .03)
    return pikap("pikap_col", "Güneşte solmuş pikap", "#6FA5A0", ek, rim="#EFE4CE")
def pikap_pas():
    def ek(m): [m.prism([(z-.35, 1.0), (z+.4, 1.0), (z+.25, 1.14), (z-.2, 1.14)], 1.88, "#8E4A24", "x", -.94) for z in (1.6,)]; m.blob(.5, KUMR, 0, 1.12, -1.5, .1, 1, (1.3, .5, 1.4), flat=1.12); birikinti(m, 3.4, 5.4, .22)
    return pikap("pikap_pas", "Terk edilmiş pikap", "#A3623A", ek, rim="#6E4E34")
KUMR = ["#E6B870", "#DDAA5E", "#D49C50"]
def karavan_gumus():
    """Yuvarlak gümüş çekme karavan."""
    m = V("karavan_gumus", "Gümüş karavan", 3400); m.rings([[(a*w, 1.65+b*h, z) for a, b in ngon(1, 14)] for z, w, h in ((-3.0, .55, .6), (-2.8, .95, 1.0), (-2.2, 1.15, 1.18), (1.9, 1.15, 1.18), (2.5, .95, 1.0), (2.7, .55, .6))], ["#C2CAD1", "#D5DBE0", "#C9D0D6", "#D5DBE0", "#C2CAD1"], capcol="#B5BEC6"); [m.lathe([(z-.03, 1.19), (z+.03, 1.19)], "#A6AFB7", 0, 1.65, 0, 14, "z", capcol="#A6AFB7") for z in (-1.4, -.2, 1.0)]; [m.box(.03, .6, .9, GLASS, s*1.155, 1.55, z) for s in (-1, 1) for z in (-1.7, .1)]; m.box(.05, 1.5, .7, "#EFF1F2", 1.14, .8, 1.35); m.box(1.0, .7, .04, GLASS, 0, 1.6, 2.60); m.box(.1, .1, 1.3, DARK, 0, .45, 3.2); m.cyl(.05, .5, STEEL, 0, 0, 3.7, 6); wh(m, .95, -.4, .36, .22); m.prism([(1.05, 2.4), (3.0, 2.1), (3.0, 2.15), (1.05, 2.5)], 2.8, OR, "z", -2.0); [m.box(.05, 2.1, .05, STEEL, 2.95, 0, z) for z in (-1.9, .7)]; [m.box(.5, .42, .5, TURK, 2.3, 0, z, .05) for z in (-1.4, .1)]; return m
def kamp_otobusu(): return kamp_minibus("kamp_otobusu", "Kamp minibüsü", OR, KREM, lambda m: m.prism([(1.0, .5), (1.6, .5), (1.6, 1.05), (1.0, 1.05)], .02, WHITE, "x", .9))
def otobus_col(): return otobus("otobus_col", "Çöl otobüsü", TURK, KREM, lambda m: [m.box(1.6, .5, 1.2, c, 0, 2.86, z, .06) for z, c in ((-3.0, "#8A5A30"), (-1.5, "#C8332B"), (.1, "#3E5A3A"))])
def motor_ralli(): return motor("motor_ralli", "Uzun yol motosikleti", OR, WHITE, lambda m: [m.box(.2, .36, .42, LG, s*.27, .52, -.82, .03) for s in (-1, 1)]+[m.prism([(.44, 1.05), (.56, 1.02), (.44, 1.42), (.36, 1.40)], .32, WHITE, "x", -.16)])
def quad_kum(): return quad("quad_kum", "Kum motoru", YEL)
def klasik_col(): return sivil("klasik_col", "Klasik üstü beyaz araba", "klasik", "#C8483A", roofcol="#F3F1EC")
def heli_col(): return heli("helicopter", "Çekim helikopteri", OR, KREM)
def dozer_kum(): return dozer("dozer_kum", "Kum temizleme aracı", YEL)
def at_arabasi():
    """Tahta tekerli eski yük arabası."""
    m = V("at_arabasi", "Eski yük arabası", 2200, "break"); c = "#9A6A3C"; m.box(1.5, .1, 3.2, c, 0, .95, 0); [m.box(.08, .5, 3.2, shade(c, .85), s*.74, 1.0, 0) for s in (-1, 1)]; [m.box(1.5, .5, .08, shade(c, .85), 0, 1.0, z) for z in (-1.58, 1.58)]; [m.tube([(s*.4, .9, 1.6), (s*.35, .5, 3.4)], .05, c, 5) for s in (-1, 1)]
    for z, r in ((1.0, .52), (-1.0, .66)):
        m.box(1.9, .12, .12, "#6E4E34", 0, r-.06, z)
        for s in (-1, 1): m.lathe([(-.05, r-.09), (-.05, r), (.05, r), (.05, r-.09)], "#6E4E34", s*.95, r, z, 16, "x", capcol=None) if 0 else m.tube([(s*.95, r+math.cos(a)*(r-.05), z+math.sin(a)*(r-.05)) for a in [2*math.pi*i/14 for i in range(14)]], .05, "#6E4E34", 4, closed=True); [m.tube([(s*.95, r, z), (s*.95, r+math.cos(a)*(r-.05), z+math.sin(a)*(r-.05))], .028, c, 4) for a in [math.pi*i/4 for i in range(8)]]; m.cyl(.10, .16, DARK, s*.95-.08, r, z, 8, axis="x")
    for k in range(3): zc = -1.2+1.2*k; m.tube([(.72, 1.45, zc), (.62, 2.1, zc), (0, 2.45, zc), (-.62, 2.1, zc), (-.72, 1.45, zc)], .03, "#6E4E34", 4)
    m.rings([[(x, y, z) for x, y in ((.74, 1.48), (.64, 2.14), (0, 2.50), (-.64, 2.14), (-.74, 1.48), (-.70, 1.48), (-.60, 2.10), (0, 2.45), (.60, 2.10), (.70, 1.48))] for z in (-1.25, .2)], KREM); m.box(.7, .5, .8, "#C29A5E", 0, 1.05, .9, .02); return m
ALL = [tanker, boru_kamyonu, destek_kamyonu, tir_col, cip_kum, gezi_cipi, pikap_col, pikap_pas, karavan_gumus, kamp_otobusu, otobus_col, motor_ralli, quad_kum, klasik_col, heli_col, dozer_kum, at_arabasi]
