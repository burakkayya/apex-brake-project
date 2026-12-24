"""Dağ Geçidi: beş tırmanış yarışı arabası (yeni tarz). Gerçek marka, takım ya da sponsor yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ralli import *
def zirve():
    """Oyuncu: kısa kuyruklu, dev kanatlı tırmanış coupe'si."""
    N, W = "#1B2B45", PAPER; S = gov("coupe", on=-.02, arka=-.04, y=0, w=1.03, paint="#E5412B", arch=.42, wheel=dict(rim="#F4F5F7", spokes=5, style="twin", lip="#F6C21C", caliper="#F6C21C", w=.29), roofcol=N)
    m = car("zirve", "Zirve tırmanıcısı", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.06, .94, .24, .10); mirror_(m, .60, N); wing(m, L0+.12, 1.46, .92, .38, foot=.96, col=N, end="#F6C21C", stand=.60, twin=True); doors(m, .56, -.58); hoodlines(m, .98, 1.85); roofvent(m, -.12, N); whips(m, -.72, .26)
    grille(m, L1+.005, .30, 1.10, .20, bars=2); patch(m, [(L1-.14, 2.45), (L1-.48, 2.55), (L1-.50, 3.35), (L1-.20, 3.3)], HEAD, .010, 3); hoodvent(m, 1.05, 1.50, 4.4, 5.3, 4); patch(m, [(.60, 1.20), (-.84, 1.20), (-.84, 2.10), (.20, 1.32)], N, .005, 8); patch(m, [(.40, 1.20), (-.84, 1.20), (-.84, 1.50), (.30, 1.26)], "#F6C21C", .008, 8)
    serit(m, W, 5.3, 5.97, 1.0, L1-.12); serit(m, N, 5.05, 5.2, 1.0, L1-.12); tailbar(m, L0-.005, .74, 1.40, .08); diffuser(m, L0+.02, 1.2, .14, 6); plateno(m, L0-.03, .52); exhaust(m, L0+.02, .0, .30, .055, 2, .16); towhook(m, L1, -.42, .26); nums(m, "14", -.02, .62, .27); return m
def keci():
    """Kısa dingilli, tıkız kaya keçisi hatchback."""
    G, W = "#2E7D4F", PAPER; S = gov("hatch", on=-.08, arka=-.04, y=.02, paint="#F2F3EE", far="sari", arch=.43, wheel=dict(rim="#2E7D4F", spokes=6, style="single", lip="#F4F5F7", caliper="#E8622A")); m = car("keci", "Kaya keçisi hatchback", S); L1, L0 = m.f["L1"], m.f["L0"]
    splitter(m, L1-.08, .82, .15, .13); guard(m, L1-.05, .82); grille(m, L1+.01, .44, 1.0, .20, bars=3); round_head(m, .56, .66, L1-.04, .10); pod(m, (-.40, -.13, .13, .40), .82, L1-.02, .10); mirror_(m, .62, G); doors(m, .60, -.52); hoodlines(m, .98, 1.7); roofvent(m, -.05, G); whips(m, -.6)
    patch(m, [(.62, 1.20), (-.84, 1.20), (-.84, 1.70), (.62, 1.44)], G, .005, 8); patch(m, [(.62, 1.54), (-.84, 1.80), (-.84, 1.94), (.62, 1.64)], "#E8622A", .005, 8); serit(m, G, 5.1, 5.97, 1.0, L1-.10, False); wing(m, L0+.10, 1.54, .74, .24, foot=1.02, col=G, stand=.78, tilt=16)
    both(m, lambda m: m.box(.15, .26, .03, TAIL, .60, .74, L0-.005, .015)); plateno(m, L0-.03, .54); exhaust(m, L0+.02, .40, .28, .045, 2, .12); flaps(m, col=G, x=.78); nums(m, "33", .04, .64, .25, 3); return kaldir(m, .37, .25, .77)
def viraj_ustasi():
    """Arkadan itişli kaslı sedan; geniş çamurluk, ördek kuyruk."""
    Y, K = "#F2B91E", "#17191D"; S = gov("sedan", on=.04, y=-.01, w=1.03, paint="#2456A6", arch=.42, wheel=dict(rim="#D9A21E", spokes=8, style="single", lip="#E9ECF0", caliper="#E5412B")); m = car("viraj_ustasi", "Viraj ustası sedan", S); L1, L0 = m.f["L1"], m.f["L0"]
    splitter(m, L1-.08, .88, .18, .11); mirror_(m, .66, K); doors(m, .64, -.98, -.18); hoodlines(m, 1.0, 1.9); scoop(m, 1.45, .56, .46, .08); grille(m, L1+.005, .52, .92, .16, bars=3); grille(m, L1+.005, .26, 1.1, .14, bars=1); patch(m, [(L1-.14, 2.45), (L1-.38, 2.5), (L1-.40, 3.2), (L1-.18, 3.2)], HEAD, .010, 3)
    ducktail(m, L0+.16, .82, .13); patch(m, [(.62, 1.20), (-.84, 1.20), (-.84, 1.42), (.62, 1.42)], Y, .005, 8); serit(m, Y, 5.2, 5.56, 1.0, L1-.12); serit(m, W_, 5.68, 5.97, 1.0, L1-.12); tailbar(m, L0-.005, .72, 1.36, .09); diffuser(m, L0+.02, 1.1, .15, 5); plateno(m, L0-.03, .50); exhaust(m, L0+.02, .50, .27, .05, 2, .12); nums(m, "7", .10, .60, .28, 4); return m
W_ = PAPER
def tirmanis():
    """Kanatlı prototip: yalnız zirveye çıkmak için yapılmış."""
    B, O = "#15181D", "#FF7A1A"; S = gov("prototip", on=-.06, y=.02, paint="#F6F7F8", arch=.42, wheel=dict(rim="#17191D", spokes=5, style="twin", lip=O, caliper=O, w=.30), roofcol=B); m = car("tirmanis", "Tırmanış prototipi", S); L1, L0 = m.f["L1"], m.f["L0"]
    splitter(m, L1-.05, .98, .28, .09); mirror_(m, .72, O); wing(m, L0+.06, 1.40, .98, .44, foot=.92, col=B, end=O, stand=.40, twin=True, tilt=14); doors(m, .58, -.44); hoodvent(m, 1.1, 1.6, 4.4, 5.3, 4); patch(m, [(L1-.14, 2.45), (L1-.52, 2.5), (L1-.55, 3.05), (L1-.22, 3.1)], HEAD, .010, 3); louvers(m, (-1.1, -1.28, -1.46), 3.3, 4.2, .04)
    patch(m, [(.56, 1.20), (-.84, 1.20), (-.84, 2.2), (-.20, 1.34)], O, .005, 8); patch(m, [(.20, 1.20), (-.84, 1.20), (-.84, 1.62), (.0, 1.28)], B, .008, 8); serit(m, O, 5.3, 5.97, 1.2, L1-.12, False); serit(m, B, 5.05, 5.2, 1.2, L1-.12, False); tailbar(m, L0-.005, .72, 1.46, .07); diffuser(m, L0+.02, 1.3, .13, 7); exhaust(m, L0+.02, .0, .46, .06, 2, .16); towhook(m, L1, .42, .24); nums(m, "90", -.02, .56, .25, 6); return m
def gecit():
    """Uzun burunlu klasik dağ grand touring'i."""
    C, G = "#EFE4CE", "#D9A21E"; S = gov("klasik", on=.04, arka=.02, y=0, far="sari", paint="#0F5A4A", arch=.42, wheel=dict(rim="#E9ECF0", spokes=10, style="single", lip="#E9ECF0", caliper="#A5322B")); m = car("gecit", "Klasik geçit GT'si", S); L1, L0 = m.f["L1"], m.f["L0"]
    mirror_(m, .40, CHROME); doors(m, .40, -.70); hoodlines(m, .84, L1-.30); scoop(m, 1.40, .36, .46, .07); round_head(m, .60, .62, L1-.07, .11); grille(m, L1+.005, .38, .96, .18, bars=4, barcol=CHROME); [m.box(.07, .16, .05, CHROME, s*.40, .34, L1+.03, .02) for s in (-1, 1)]; louvers(m, (1.0, 1.16, 1.32), 2.6, 3.1, .035)
    patch(m, [(.40, 1.20), (-.84, 1.20), (-.84, 1.44), (.40, 1.44)], C, .005, 8); serit(m, C, 5.4, 5.97, .84, L1-.12); serit(m, G, 5.2, 5.32, .84, L1-.12); [round_tail(m, x, .66, L0-.01, .062) for x in (.46, .64)]; m.box(1.5, .07, .06, CHROME, 0, .40, L0-.02, .02); plateno(m, L0-.05, .50); exhaust(m, L0+.02, .42, .26, .05, 2, .13); ducktail(m, L0+.16, .70, .07); nums(m, "52", -.12, .58, .26, 4); return m
ALL = [zirve, keci, viraj_ustasi, tirmanis, gecit]
