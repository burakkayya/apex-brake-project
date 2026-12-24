"""Orman: beş toprak yol rallisi arabası (yeni tarz). Gerçek marka, takım ya da sponsor yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ralli import *
def orman_kurdu():
    """Oyuncu: kısa, çakır gözlü dört çeker coupe; altı farlı burun, dev arka kanat."""
    G, W = "#0F3D2E", PAPER; S = gov("ralli", on=-.04, arka=-.06, y=.02, w=1.02, paint="#F4B81E", arch=.45, wheel=dict(rim="#F4F5F7", spokes=8, style="single", lip="#0F3D2E", caliper="#C8332B", w=.27), roofcol=G)
    m = car("orman_kurdu", "Orman kurdu", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.10, .86, .13, .15); guard(m, L1-.05, .9); mirror_(m, .60, G); wing(m, L0+.20, 1.42, .84, .32, foot=.98, col=G, end="#F4B81E", stand=.55, twin=True); doors(m, .56, -.58); hoodlines(m, .98, 1.9); roofvent(m, -.1, W); whips(m, -.75)
    grille(m, L1+.005, .42, 1.06, .20, bars=2); pod(m, (-.51, -.17, .17, .51), .80, L1-.02, .115); patch(m, [(L1-.16, 2.45), (L1-.46, 2.55), (L1-.48, 3.35), (L1-.22, 3.3)], HEAD, .010, 3); hoodvent(m, 1.10, 1.52, 4.4, 5.2, 3)
    patch(m, [(.60, 1.20), (-.84, 1.20), (-.84, 2.05), (.10, 1.35)], G, .005, 8); patch(m, [(-1.72, 1.5), (L0+.10, 1.5), (L0+.10, 2.7), (-1.76, 2.7)], G, .005, 3, 2); serit(m, G, 5.2, 5.97, 1.0, L1-.12)
    tailbar(m, L0-.005, .80, 1.42, .09); plateno(m, L0-.03, .60); exhaust(m, L0+.02, .52, .32, .055, 1); flaps(m, col="#C8332B"); towhook(m, L1, -.42, .30); nums(m, "21", -.02, .63, .27); return kaldir(m, .39, .27, .80)
def gecko():
    """Kutu hatlı seksenler hatchback'i."""
    S = gov("civili", on=-.06, y=0, far="sari", paint="#F1F3F2", wheel=dict(rim="#D9A21E", spokes=6, style="twin", lip="#D9A21E", caliper="#1C7A46"), arch=.44)
    G, R_ = "#1C7A46", "#C8332B"; m = car("gecko", "Köşeli ralli hatchback'i", S); L1, L0 = m.f["L1"], m.f["L0"]; guard(m, L1-.05, .84); bumper(m, L1-.02, .28, 1.5, .20, col=INK); grille(m, L1+.02, .60, 1.2, .18, bars=3); round_head(m, .54, .69, L1+.01, .10); pod(m, (-.42, -.14, .14, .42), .98, L1-.04, .10); mirror_(m, .62, G); doors(m, .60, -.50); hoodlines(m, .98, 1.75); roofvent(m, -.05); whips(m, -.6)
    patch(m, [(.60, 1.20), (-.84, 1.20), (-.84, 1.58), (.60, 1.58)], G, .005, 8); patch(m, [(.60, 1.66), (-.84, 1.66), (-.84, 1.84), (.60, 1.84)], R_, .005, 8); serit(m, G, 5.0, 5.5, 1.0, L1-.10, False); serit(m, R_, 5.58, 5.76, 1.0, L1-.10, False); wing(m, L0+.12, 1.50, .72, .22, foot=1.0, col=INK, stand=.78, tilt=16)
    both(m, lambda m: m.box(.16, .24, .03, TAIL, .60, .74, L0-.005, .015)); plateno(m, L0-.03, .56); bumper(m, L0+.03, .30, 1.5, .18, col=INK); exhaust(m, L0+.02, .44, .28, .045, 1); flaps(m, col=G, x=.78); nums(m, "17", .04, .66, .25, 3); return kaldir(m, .38, .25, .77)
def ayi():
    """Ağır, geniş çamurluklu arazi yarışçısı."""
    S = gov("karavan_yarisi", arka=-.10, y=-.04, cam=-.06, paint="#8E2A1E", arch=.50, wheel=dict(rim="#2A2D33", spokes=6, style="single", lip="#E9E2D0", caliper="#F6C21C"))
    K, Y = "#EFE4CE", YELL; m = car("ayi", "Tomruk yolu canavarı", S); L1, L0 = m.f["L1"], m.f["L0"]; guard(m, L1-.05); bullbar(m, L1+.04, .28, .76, .62); m.lathe([(-.16, .09), (.16, .09)], "#C9CED4", 0, .40, L1+.06, 10, "x"); mirror_(m, .66, INK); doors(m, .64, -1.06, -.22); hoodlines(m, 1.0, 1.88); snorkel(m, .74, .84); rack(m, .16, -1.7, .60); ledbar(m, m.f["roof"]+.14, .24, 1.1, 8)
    spare(m, m.f["roof"]+.24, -1.0, .40, .24, rim=K); grille(m, L1+.01, .46, 1.0, .22, bars=3); both(m, lambda m: m.box(.26, .16, .03, HEAD, .58, .66, L1-.03, .03)); patch(m, [(.64, 1.20), (-.84, 1.20), (-.84, 1.7), (.64, 1.4)], K, .005, 8); patch(m, [(.64, 1.5), (-.84, 1.8), (-.84, 1.96), (.64, 1.6)], Y, .005, 8); serit(m, K, 5.0, 5.97, 1.0, L1-.12, False)
    both(m, lambda m: m.box(.13, .34, .03, TAIL, .74, .60, L0-.005, .015)); plateno(m, L0-.03, .5); rearbar(m, L0-.02, .32, .74, INK); steps(m, .27, .82, -.84); towhook(m, L1+.02, -.42, .36); nums(m, "62", .22, .70, .26, 3); return kaldir(m, .44, .31, .79)
def kizil_geyik():
    """Uzun burunlu klasik ralli coupe'si."""
    S = gov("klasik", on=-.12, arka=.10, y=.03, cam=.04, far="sari", paint="#1F6F9E", arch=.44, wheel=dict(rim="#E9ECF0", spokes=8, style="twin", lip="#E9ECF0", caliper="#C8332B"))
    W, O = PAPER, "#E8622A"; m = car("kizil_geyik", "Klasik ralli coupe'si", S); L1, L0 = m.f["L1"], m.f["L0"]; guard(m, L1-.05, .8); mirror_(m, .40, CHROME); doors(m, .40, -.70); hoodlines(m, .84, L1-.30); scoop(m, 1.35, .40, .40, .07); round_head(m, .58, .68, L1-.06, .10); pod(m, (-.42, -.14, .14, .42), .66, L1+.04, .105); grille(m, L1+.005, .40, .90, .14, bars=2)
    ducktail(m, L0+.16, .74, .14); patch(m, [(.40, 1.20), (-.84, 1.20), (-.84, 1.55), (.40, 1.55)], W, .005, 8); patch(m, [(.40, 1.64), (-.84, 1.64), (-.84, 1.80), (.40, 1.80)], O, .005, 8); serit(m, W, 5.45, 5.97, .84, L1-.12); serit(m, O, 5.2, 5.36, .84, L1-.12); [round_tail(m, x, .72, L0-.01, .065) for x in (.48, .66)]; plateno(m, L0-.03, .52); exhaust(m, L0+.02, .40, .28, .05, 2, .13); flaps(m, col=O); whips(m, -.8); nums(m, "4", -.12, .62, .27, 4); return kaldir(m, .385, .26, .79)
def simsek():
    """Ortadan motorlu kama burunlu grup yarışçısı."""
    S = gov("buz", on=-.12, y=.03, cam=.05, w=.99, paint="#5B2A86", arch=.45, wheel=dict(rim="#F4F5F7", spokes=5, style="twin", lip="#B7F03C", caliper="#B7F03C"))
    L, W = "#B7E03C", PAPER; m = car("simsek", "Orta motorlu orman yarışçısı", S); L1, L0 = m.f["L1"], m.f["L0"]; guard(m, L1-.05, .8); splitter(m, L1-.10, .84, .12, .15); mirror_(m, .74, L); wing(m, L0+.16, 1.44, .86, .34, foot=.98, col="#5B2A86", end=L, stand=.48, tilt=12); doors(m, .56, -.50); roofvent(m, -.30, L); whips(m, -.7); ledbar(m, .60, L1-.02, .86, 6); patch(m, [(L1-.12, 2.4), (L1-.44, 2.5), (L1-.46, 3.2), (L1-.2, 3.2)], HEAD, .010, 3)
    patch(m, [(.56, 1.20), (-.80, 1.20), (-.80, 2.0), (-.10, 1.32)], L, .005, 8); serit(m, L, 5.35, 5.97, 1.2, L1-.12, False); serit(m, W, 5.12, 5.24, 1.2, L1-.12, False); louvers(m, (-1.14, -1.30, -1.46, -1.62), 3.2, 4.2, .035); tailbar(m, L0-.005, .78, 1.5, .08); grille(m, L0-.01, .56, 1.0, .12, bars=2); exhaust(m, L0+.02, .0, .44, .06, 2, .16); flaps(m, col=L); towhook(m, L1, .40, .28); nums(m, "88", -.0, .60, .26, 6); return kaldir(m, .385, .28, .80)
ALL = [orman_kurdu, gecko, ayi, kizil_geyik, simsek]
