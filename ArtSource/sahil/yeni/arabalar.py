"""Sahil: beş kıyı yolu yarışçısı (yeni tarz). Gerçek marka, takım ya da sponsor yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ralli import *
from deniz import sorf, MERCAN, TURKU, LACI
def mercan():
    """Oyuncu: uzun burunlu mercan rengi kıyı GT'si."""
    S = gov("coupe", on=.06, y=-.01, w=1.02, paint=MERCAN, wheel=dict(rim="#F4F5F7", spokes=10, style="single", lip="#F4F5F7", caliper=LACI, w=.29)); W = PAPER
    m = car("mercan", "Mercan kıyı GT'si", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.10, .86, .15, .09); mirror_(m, .56, W); wing(m, L0+.16, 1.24, .82, .30, foot=.92, col=LACI, end=W, stand=.44, tilt=10); doors(m, .54, -.56); hoodlines(m, .92, 1.92); hoodvent(m, 1.02, 1.5, 4.4, 5.1, 3); grille(m, L1+.005, .30, 1.0, .17, bars=2)
    patch(m, [(L1-.12, 2.4), (L1-.54, 2.5), (L1-.58, 3.25), (L1-.22, 3.2)], HEAD, .010, 3); serit(m, W, 4.75, 5.35, .92, L1-.10); serit(m, LACI, 5.46, 5.60, .92, L1-.10); patch(m, [(.54, 1.18), (-.86, 1.18), (-.86, 1.62), (.54, 1.30)], W, .005, 8); patch(m, [(.54, 1.36), (-.86, 1.70), (-.86, 1.82), (.54, 1.44)], LACI, .005, 8)
    tailbar(m, L0-.005, .76, 1.44, .08); bumper(m, L0+.05, .30, 1.7, .22, col=INK); diffuser(m, L0+.08, 1.3, .13, 7); exhaust(m, L0+.01, .40, .28, .055, 2, .14); plateno(m, L0-.03, .50); antenna(m, -.7); nums(m, "12", -.02, .60, .27, 5); return m
def dalga():
    """Ortadan motorlu kama; mavi beyaz dalga boyası."""
    S = gov("wedge", y=.0, w=1.01, paint="#F4F6F8", wheel=dict(rim=TURKU, spokes=5, style="twin", lip="#F4F5F7", caliper=MERCAN, w=.30)); A, B = "#1488B0", LACI
    m = car("dalga", "Dalga kaması", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.10, .88, .14, .09); mirror_(m, .72, A); wing(m, L0+.14, 1.16, .88, .32, foot=.96, col=A, end=B, stand=.46, tilt=12); doors(m, .56, -.48); patch(m, [(L1-.12, 2.4), (L1-.46, 2.5), (L1-.48, 3.1), (L1-.2, 3.1)], HEAD, .010, 3); louvers(m, (-1.12, -1.28, -1.44, -1.60), 3.2, 4.2, .035)
    patch(m, [(.60, 1.18), (-.80, 1.18), (-.80, 2.3), (-.3, 1.7), (.1, 1.9)], A, .005, 8); patch(m, [(-1.74, 1.4), (L0+.12, 1.4), (L0+.12, 2.7), (-1.78, 2.7)], B, .005, 3, 2); serit(m, A, 4.9, 5.97, 1.2, L1-.12, False); serit(m, B, 4.6, 4.8, 1.2, L1-.12, False); tailbar(m, L0-.005, .72, 1.5, .07); grille(m, L0-.01, .52, 1.0, .12, bars=2); diffuser(m, L0+.08, 1.4, .13, 8); exhaust(m, L0+.01, .0, .40, .06, 2, .16); nums(m, "55", -.02, .56, .25, 5); return m
def sorfcu():
    """Tavanında sörf tahtaları, ahşap yanlı kıyı steyşını."""
    S = gov("vagon", y=.02, far="sari", paint="#EFE3C4", arch=.43, wheel=dict(rim="#E9ECF0", spokes=8, style="twin", lip="#E9ECF0", caliper=TURKU)); T_, W1, W2 = TURKU, "#A8683A", "#C98A50"
    m = car("sorfcu", "Sörfçü steyşını", S); L1, L0 = m.f["L1"], m.f["L0"]; guard(m, L1-.05, .84); mirror_(m, .64, CHROME); doors(m, .62, -1.06, -.22); hoodlines(m, 1.0, 1.9); round_head(m, .60, .70, L1-.03, .10); grille(m, L1+.005, .55, .84, .20, bars=4, col=INK, barcol=CHROME); bumper(m, L1-.02, .28, 1.62, .14, col=CHROME); patch(m, [(.62, 1.35), (-1.70, 1.35), (-1.70, 2.5), (.62, 2.5)], W1, .005, 12, 2); [patch(m, [(.62, v), (-1.70, v), (-1.70, v+.10), (.62, v+.10)], W2, .010, 12) for v in (1.35, 1.88, 2.42)]
    rack(m, .2, -1.6, .58); y = m.f["roof"]+.17; [_yat(m, x, y+.05*i, -.62, c, d) for i, (x, c, d) in enumerate(((-.32, MERCAN, PAPER), (.30, "#F6C21C", T_), (-.02, T_, PAPER)))]; both(m, lambda m: m.box(.12, .30, .03, TAIL, .74, .66, L0-.005, .015)); bumper(m, L0+.03, .28, 1.6, .14, col=CHROME); plateno(m, L0-.03, .56); exhaust(m, L0+.02, .48, .28, .045, 1); serit(m, T_, 5.3, 5.97, 1.0, L1-.10, False); nums(m, "8", .1, .78, .24, 1); return kaldir(m, .37, .26, .78)
def _yat(m, x, y, z, c, c2): m.X.append(m.X[-1] @ m.at(x, y, z-1.15, rx=90).a); sorf(m, 0, 0, 0, 2.3, c, c2, w=.26); m.X.pop()
def kumsal():
    """Kısa, geniş lastikli plaj böceği."""
    S = gov("vaha", y=-.03, w=1.0, far="sari", paint="#19A7A0", arch=.48, wheel=dict(rim="#F6C21C", spokes=5, style="single", lip="#F6C21C", caliper=MERCAN)); W = PAPER
    m = car("kumsal", "Plaj böceği", S); L1, L0 = m.f["L1"], m.f["L0"]; bullbar(m, L1+.03, .26, .62, .52, CHROME); round_head(m, .52, .70, L1-.08, .11); mirror_(m, .60, W); doors(m, .56, -.46); hoodlines(m, .96, 1.62); snorkel(m, .70, .80); rearbar(m, L0-.03, .30, .84, CHROME); steps(m, .27, .52, -.56); _yat(m, .0, m.f["roof"]+.10, -.3, "#F6C21C", W); whips(m, -.75); both(m, lambda m: m.box(.12, .16, .03, TAIL, .62, .70, L0-.005, .015)); plateno(m, L0-.03, .52); exhaust(m, L0+.02, .36, .30, .05, 1); flaps(m, col=MERCAN)
    serit(m, W, 4.8, 5.2, .96, L1-.10, False); serit(m, W, 5.4, 5.97, .96, L1-.10, False); patch(m, [(.56, 1.20), (-.80, 1.20), (-.80, 1.7), (.56, 1.7)], W, .005, 7); nums(m, "3", -.02, .66, .26, 1); return kaldir(m, .43, .32, .76)
def marina():
    """Lacivert krem uzun yelkenli hatlı grand tourer."""
    S = gov("muscle", y=-.02, w=1.0, paint=LACI, wheel=dict(rim="#E0B45C", spokes=7, style="twin", lip="#E0B45C", caliper="#E0B45C", w=.29)); K, G = "#EFE3C4", "#E0B45C"
    m = car("marina", "Marina grand touring", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.10, .84, .13, .08); mirror_(m, .60, K); doors(m, .58, -.62); hoodlines(m, .98, 2.0); scoop(m, 1.42, .5, .46, .075, K); grille(m, L1+.01, .46, 1.22, .20, bars=4, barcol=G); both(m, lambda m: m.box(.22, .12, .03, HEAD, .66, .62, L1-.05, .03)); ducktail(m, L0+.14, .84, .14); serit(m, K, 5.2, 5.97, .98, L1-.10); serit(m, G, 4.96, 5.08, .98, L1-.10); patch(m, [(.58, 1.18), (-.86, 1.18), (-.86, 1.46), (.58, 1.46)], K, .005, 8); patch(m, [(.58, 1.54), (-.86, 1.54), (-.86, 1.62), (.58, 1.62)], G, .005, 8)
    tailbar(m, L0-.005, .76, 1.46, .09); plateno(m, L0-.03, .52); bumper(m, L0+.03, .28, 1.62, .18, col=INK); exhaust(m, L0+.02, .50, .27, .055, 2, .13); antenna(m, -.8); nums(m, "40", -.02, .62, .27, 2); return m
ALL = [mercan, dalga, sorfcu, kumsal, marina]
