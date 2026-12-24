"""Sanayi: beş fabrika yolu arabası (yeni tarz). Gerçek marka, takım ya da sponsor yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ralli import *
K = "#17191D"; SAR = "#F5B916"; OR = "#EE6A1E"; P = PAPER; CEL = "#D5D9DD"
def pres():
    """Oyuncu: sarı siyah, geniş çamurluklu hatch."""
    S = gov("hatch", on=.05, arka=.04, y=.0, w=1.05, paint=SAR, arch=.43, wheel=dict(rim=K, spokes=6, style="twin", lip=CEL, caliper="#D0281E", w=.31), roofcol=K); m = car("pres", "Pres hatch", S); L1, L0 = m.f["L1"], m.f["L0"]
    splitter(m, L1-.07, .92, .17, .11); mirror_(m, .62, K); wing(m, L0+.14, 1.16, 1.12, .30, foot=.98, col=K, end=SAR, stand=.52, tilt=9); doors(m, .60, -.60); hoodlines(m, 1.0, 1.85); scoop(m, 1.40, .56, .5, .09, K); grille(m, L1+.005, .48, 1.0, .22, bars=3); patch(m, [(L1-.14, 2.45), (L1-.40, 2.5), (L1-.42, 3.2), (L1-.18, 3.2)], HEAD, .010, 3); roofvent(m)
    serit(m, K, 5.40, 5.97, 1.0, L1-.10, False); chevz = [(.60, 1.20), (-.90, 1.20), (-.90, 1.64), (.60, 1.40)]; patch(m, chevz, K, .005, 8); patch(m, [(.40, 1.24), (.16, 1.24), (.02, 1.46), (.26, 1.44)], SAR, .008, 4); both(m, lambda m: m.box(.13, .32, .03, TAIL, .72, .66, L0-.005, .015)); diffuser(m, L0+.02, 1.3, .15, 6); plateno(m, L0-.03, .54); exhaust(m, L0+.02, .50, .27, .055, 2, .13); nums(m, "8", -.40, .64, .26, 3); return m
def orsu():
    """Kurşuni kırmızı kas arabası."""
    c = "#4A525C"; R_ = "#D0281E"; S = gov("muscle", on=.03, arka=.05, y=.0, w=1.05, paint=c, arch=.43, wheel=dict(rim=CEL, spokes=5, style="twin", lip="#F4F5F7", caliper=R_, w=.32), roofcol=K); m = car("orsu", "Örs", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.08, .92, .17, .11); mirror_(m, .60, R_); doors(m, .56, -.66); hoodlines(m, 1.0, 1.95); scoop(m, 1.35, .62, .60, .14, K); grille(m, L1+.005, .46, 1.36, .22, bars=5); ducktail(m, L0+.16, .88, .14, K); round_head(m, .52, .56, L1+.02, .085); pod(m, (-.2, .2), .30, L1+.05, .07)
    serit(m, R_, 5.35, 5.60, 1.0, L1-.10); serit(m, R_, 5.72, 5.97, 1.0, L1-.10); patch(m, [(.60, 1.20), (-1.10, 1.20), (-1.10, 1.36), (.60, 1.36)], R_, .005, 9); tailbar(m, L0-.005, .74, 1.48, .09); diffuser(m, L0+.02, 1.2, .14, 5); plateno(m, L0-.03, .52); exhaust(m, L0+.02, .50, .26, .06, 2, .14); nums(m, "72", .0, .62, .26, 4); return m
def kaynak():
    """Elektrik mavisi kama; turuncu kanatlı."""
    c = "#1673D8"; S = gov("wedge", on=0, y=0, w=1.04, paint=c, wheel=dict(rim=OR, spokes=5, style="single", lip="#F4F5F7", caliper=K, w=.31), roofcol=K); m = car("kaynak", "Kaynak kaması", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.10, .92, .17, .10); mirror_(m, .72, OR); wing(m, L0+.14, 1.12, .94, .32, foot=.96, col=OR, end=K, stand=.44, tilt=10); doors(m, .56, -.48); patch(m, [(L1-.12, 2.4), (L1-.46, 2.5), (L1-.48, 3.1), (L1-.2, 3.1)], HEAD, .010, 3); louvers(m, (-1.12, -1.28, -1.44, -1.60), 3.2, 4.2, .035)
    serit(m, P, 5.3, 5.97, 1.2, L1-.12, False); patch(m, [(.60, 1.18), (-.80, 1.18), (-.80, 1.70), (.60, 1.28)], P, .005, 8); patch(m, [(.60, 1.32), (-.80, 1.76), (-.80, 1.90), (.60, 1.40)], OR, .005, 8); patch(m, [(-1.74, 1.4), (L0+.12, 1.4), (L0+.12, 2.4), (-1.78, 2.4)], K, .005, 3, 2); tailbar(m, L0-.005, .72, 1.5, .08); diffuser(m, L0+.08, 1.4, .13, 8); exhaust(m, L0+.01, .0, .40, .06, 2, .16); nums(m, "50", -.02, .56, .25, 5); return m
def vardiya():
    """Beyaz yeşil sedan."""
    c = "#ECEBE6"; G = "#17925A"; S = gov("sedan", on=.05, arka=.04, y=0, w=1.03, paint=c, arch=.42, wheel=dict(rim=G, spokes=8, style="twin", lip="#F4F5F7", caliper=K)); m = car("vardiya", "Vardiya sedan", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.08, .90, .16, .11); mirror_(m, .66, G); wing(m, L0+.12, 1.08, 1.0, .28, foot=.94, col=K, end=G, stand=.46, tilt=8); doors(m, .64, -.98, -.18); hoodlines(m, 1.0, 1.9); hoodvent(m, 1.15, 1.55, 4.5, 5.3, 4); grille(m, L1+.005, .50, .96, .20, bars=4); patch(m, [(L1-.14, 2.45), (L1-.38, 2.5), (L1-.40, 3.2), (L1-.18, 3.2)], HEAD, .010, 3)
    serit(m, G, 5.4, 5.97, 1.0, L1-.12); patch(m, [(.62, 1.20), (-.84, 1.20), (-.84, 1.66), (.62, 1.42)], G, .005, 8); both(m, lambda m: m.box(.30, .13, .03, TAIL, .60, .70, L0-.005, .015)); diffuser(m, L0+.02, 1.2, .15, 6); plateno(m, L0-.03, .50); exhaust(m, L0+.02, .48, .27, .05, 2, .12); nums(m, "34", .10, .62, .26, 2); return m
def turbo():
    """Kırmızı beyaz siluet GT."""
    c = "#CC2320"; S = gov("gt", on=.05, arka=.05, y=-.01, w=1.04, paint=c, arch=.43, wheel=dict(rim="#E9ECF0", spokes=10, style="single", lip="#E9ECF0", caliper=SAR, w=.32), roofcol=P); m = car("turbo_s", "Turbo GT", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.06, .96, .18, .10); mirror_(m, .62, P); wing(m, L0+.10, 1.18, 1.04, .32, foot=.94, col=K, end=P, stand=.52, tilt=9); doors(m, .56, -.56); hoodvent(m, 1.05, 1.5, 4.4, 5.3, 5); grille(m, L1+.005, .30, 1.2, .22, bars=2); patch(m, [(L1-.14, 2.45), (L1-.46, 2.52), (L1-.48, 3.25), (L1-.20, 3.25)], HEAD, .010, 3)
    serit(m, P, 5.2, 5.97, 1.0, L1-.12); patch(m, [(.60, 1.20), (-.84, 1.20), (-.84, 1.70), (.60, 1.40)], P, .005, 8); tailbar(m, L0-.005, .74, 1.46, .08); diffuser(m, L0+.02, 1.36, .14, 7); plateno(m, L0-.03, .52); exhaust(m, L0+.02, .50, .27, .06, 2, .14); nums(m, "11", -.02, .62, .26); return m
ALL = [pres, orsu, kaynak, vardiya, turbo]
