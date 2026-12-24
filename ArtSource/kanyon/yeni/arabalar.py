"""Kanyon: beş uçurum yolu arabası (yeni tarz). Gerçek marka, takım ya da sponsor yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ralli import *
K = "#17191D"; TK = "#0FA3A3"; OR = "#F07A1C"; P = PAPER
def ucurum():
    """Oyuncu: turkuaz, kısa kuyruklu uçurum coupe'si."""
    S = gov("turing", on=.04, arka=.04, y=0, w=1.03, paint=TK, arch=.42, wheel=dict(rim=OR, spokes=6, style="twin", lip="#F4F5F7", caliper=K, w=.30), roofcol=K); m = car("ucurum", "Uçurum coupe", S); L1, L0 = m.f["L1"], m.f["L0"]
    splitter(m, L1-.07, .92, .16, .10); mirror_(m, .62, OR); wing(m, L0+.12, 1.14, .96, .30, foot=.92, col=K, end=OR, stand=.5, tilt=9); doors(m, .58, -.56); hoodvent(m, 1.05, 1.5, 4.4, 5.3, 4); hoodlines(m, .98, 1.9); grille(m, L1+.005, .30, 1.1, .22, bars=2); patch(m, [(L1-.14, 2.45), (L1-.46, 2.52), (L1-.48, 3.25), (L1-.20, 3.25)], HEAD, .010, 3)
    serit(m, OR, 5.35, 5.97, 1.0, L1-.12); serit(m, P, 5.15, 5.28, 1.0, L1-.12); patch(m, [(.60, 1.20), (-.84, 1.20), (-.84, 1.62), (.60, 1.38)], OR, .005, 8); tailbar(m, L0-.005, .74, 1.46, .08); diffuser(m, L0+.02, 1.3, .14, 7); plateno(m, L0-.03, .52); exhaust(m, L0+.02, .50, .27, .055, 2, .13); nums(m, "7", -.02, .62, .27); return m
def cakal():
    """Sarı kahve büyük motorlu."""
    c = "#EDB31C"; S = gov("muscle", on=.04, arka=.05, y=.02, w=1.03, paint=c, arch=.43, wheel=dict(rim=K, spokes=5, style="single", lip="#D5D9DD", caliper="#C8281E", w=.31)); m = car("cakal", "Çakal", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.08, .90, .16, .12); mirror_(m, .60, K); doors(m, .56, -.66); hoodlines(m, 1.0, 1.95); scoop(m, 1.35, .62, .56, .12, K); grille(m, L1+.005, .46, 1.34, .22, bars=4); ducktail(m, L0+.16, .86, .12, K)
    [round_head(m, x, .56, L1+.02, .085) for x in (.52,)]; serit(m, "#4A2A18", 5.30, 5.97, 1.0, L1-.10); patch(m, [(.60, 1.20), (-1.10, 1.20), (-1.10, 1.40), (.60, 1.40)], "#4A2A18", .005, 9); tailbar(m, L0-.005, .74, 1.46, .09); diffuser(m, L0+.02, 1.2, .14, 5); plateno(m, L0-.03, .52); exhaust(m, L0+.02, .50, .26, .06, 2, .14); nums(m, "46", .0, .62, .26, 4); return m
def demiryolu():
    """Bordo krem klasik; yuvarlak farlı."""
    c = "#8E2430"; S = gov("klasik", on=.02, arka=.02, y=.03, w=1.0, paint=c, arch=.41, wheel=dict(rim="#EFE0C2", spokes=8, style="single", lip=CHROME, caliper=K)); m = car("demiryolu", "Demiryolu klasiği", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.08, .84, .14, .13); mirror_(m, .60, CHROME); doors(m, .56, -.60); hoodlines(m, 1.0, 1.85); grille(m, L1+.005, .46, .66, .2, bars=5, barcol=CHROME); round_head(m, .56, .58, L1+.01, .11); pod(m, (-.24, .24), .42, L1+.05, .08)
    serit(m, "#EFE0C2", 5.45, 5.97, 1.0, L1-.10); patch(m, [(.60, 1.20), (-.90, 1.20), (-.90, 1.36), (.60, 1.36)], "#EFE0C2", .005, 8); ducktail(m, L0+.16, .82, .10, c); round_tail(m, .56, .70, L0-.01, .08); round_tail(m, .36, .70, L0-.01, .06); plateno(m, L0-.03, .52); exhaust(m, L0+.02, .44, .25, .05, 2, .12); nums(m, "19", .0, .64, .25, 3); return m
def yarik():
    """Lacivert ralli arabası; ön lambalı, çamurluklu."""
    c = "#23407A"; S = gov("ralli", on=.02, arka=.02, y=.05, w=1.03, paint=c, arch=.43, wheel=dict(rim=P, spokes=8, style="single", lip=P, caliper="#C8281E", w=.28)); m = car("yarik", "Yarık ralli", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.08, .88, .15, .15); mirror_(m, .60, OR); wing(m, L0+.12, 1.12, .90, .28, foot=.94, col=c, end=OR, stand=.48, tilt=8); doors(m, .58, -.58); hoodlines(m, 1.0, 1.85); scoop(m, 1.40, .5, .4, .07, K); grille(m, L1+.005, .48, .9, .18, bars=3); pod(m, (-.42, -.14, .14, .42), .60, L1+.06, .095); patch(m, [(L1-.14, 2.45), (L1-.38, 2.5), (L1-.40, 3.1), (L1-.18, 3.1)], HEAD, .010, 3); roofvent(m); whips(m)
    patch(m, [(.60, 1.20), (-.84, 1.20), (-.84, 1.80), (-.10, 1.40)], OR, .005, 8); serit(m, OR, 5.4, 5.97, 1.0, L1-.10, False); both(m, lambda m: m.box(.13, .30, .03, TAIL, .70, .64, L0-.005, .015)); flaps(m, col="#C8281E"); diffuser(m, L0+.04, 1.1, .14, 5); plateno(m, L0-.03, .56); exhaust(m, L0+.02, .44, .27, .05, 1, .12); nums(m, "31", .0, .66, .25, 1); return m
def denge():
    """Beyaz kırmızı alçak kama."""
    c = "#ECEBE6"; S = gov("wedge", on=0, y=0, w=1.03, paint=c, wheel=dict(rim="#D9251C", spokes=5, style="twin", lip="#D5D9DD", caliper=K, w=.30), roofcol=K); m = car("denge", "Denge kaması", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.10, .90, .16, .10); mirror_(m, .72, "#D9251C"); wing(m, L0+.14, 1.10, .92, .30, foot=.96, col="#D9251C", end=K, stand=.44, tilt=9); doors(m, .56, -.48); patch(m, [(L1-.12, 2.4), (L1-.46, 2.5), (L1-.48, 3.1), (L1-.2, 3.1)], HEAD, .010, 3); louvers(m, (-1.12, -1.28, -1.44, -1.60), 3.2, 4.2, .035)
    serit(m, "#D9251C", 5.35, 5.97, 1.2, L1-.12, False); patch(m, [(.60, 1.18), (-.80, 1.18), (-.80, 1.62), (.60, 1.26)], "#D9251C", .005, 8); patch(m, [(-1.74, 1.4), (L0+.12, 1.4), (L0+.12, 2.4), (-1.78, 2.4)], K, .005, 3, 2); tailbar(m, L0-.005, .72, 1.5, .08); diffuser(m, L0+.08, 1.4, .13, 8); exhaust(m, L0+.01, .0, .40, .06, 2, .16); nums(m, "55", -.02, .56, .25, 5); return m
ALL = [ucurum, cakal, demiryolu, yarik, denge]
