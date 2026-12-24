"""Liman: beş ağır ve sert hatlı yarışçı (yeni tarz). Gerçek marka, takım ya da sponsor yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from ralli import *
from liman import SARI, OR
def capraz(m, c, z0, z1, v0, v1, n=5, d=.10): [patch(m, [(z0+(z1-z0)*(i+.05)/n, v0), (z0+(z1-z0)*(i+.5)/n, v0), (z0+(z1-z0)*(i+.5)/n-d, v1), (z0+(z1-z0)*(i+.05)/n-d, v1)], c, .010, 2) for i in range(n)]
def rihtim():
    """Oyuncu: turuncu lacivert geniş omuzlu kas arabası."""
    S = gov("muscle", on=.04, y=-.01, w=1.03, paint=OR, wheel=dict(rim="#2B2F36", spokes=5, style="twin", lip=OR, caliper=SARI, w=.31)); N = "#16233B"
    m = car("rihtim_kurdu", "Rıhtım kurdu", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.10, .88, .15, .10); mirror_(m, .58, N); wing(m, L0+.14, 1.30, .86, .30, foot=.92, col=N, end=OR, stand=.46, tilt=12); doors(m, .56, -.62); hoodlines(m, .96, 2.0); scoop(m, 1.40, .62, .58, .11, N); grille(m, L1+.005, .42, 1.30, .22, bars=4); both(m, lambda m: m.box(.24, .12, .03, HEAD, .66, .62, L1-.05, .03))
    serit(m, N, 4.7, 5.35, .96, L1-.10); patch(m, [(.56, 1.18), (-.90, 1.18), (-.90, 1.55), (.56, 1.55)], N, .005, 8); capraz(m, SARI, .5, -.86, 1.22, 1.50, 7); tailbar(m, L0-.005, .78, 1.46, .09); bumper(m, L0+.04, .30, 1.68, .22, col=INK); diffuser(m, L0+.08, 1.3, .13, 7); exhaust(m, L0+.01, .46, .28, .06, 2, .15); plateno(m, L0-.03, .50); nums(m, "71", -.02, .62, .28, 5, bg=PAPER); return m
def vinc():
    """Kısa, yüksek, sarı siyah çekiş canavarı."""
    S = gov("hatch", y=.05, w=1.03, far="sari", paint=SARI, arch=.45, wheel=dict(rim="#24272C", spokes=6, style="single", lip=SARI, caliper="#C8141E")); K = "#1D2126"
    m = car("vinc", "Vinç operatörü", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.10, .82, .16, .10); mirror_(m, .66, K); pod(m, (-.42, -.14, .14, .42), .56, L1+.02, .10); roofvent(m, -.25, K); wing(m, L0+.12, 1.22, .74, .28, foot=1.08, col=K, end=SARI, stand=.40, tilt=14); doors(m, .60, -.50); hoodlines(m, .96, 1.66); grille(m, L1+.005, .36, 1.1, .18, bars=2); both(m, lambda m: m.box(.20, .15, .03, HEAD, .62, .72, L1-.06, .03))
    serit(m, K, 5.0, 5.97, 1.0, L1-.10, False); patch(m, [(.58, 1.2), (-1.5, 1.2), (-1.5, 1.62), (.58, 1.62)], K, .005, 10); capraz(m, SARI, .5, -1.46, 1.24, 1.58, 9); both(m, lambda m: m.box(.13, .26, .03, TAIL, .66, .72, L0-.005, .015)); plateno(m, L0-.03, .52); exhaust(m, L0+.02, .0, .30, .055, 2, .12); flaps(m, col="#C8141E"); nums(m, "36", .04, .70, .27, 2); return m
def halat():
    """Beyaz mavi dayanıklılık prototipi."""
    S = gov("prototip", y=.03, paint="#F2F5F7", wheel=dict(rim="#1E5FA8", spokes=8, style="twin", lip="#F2F5F7", caliper=OR, w=.31)); B, N = "#1E5FA8", "#10233F"
    m = car("halat", "Açık deniz prototipi", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.10, .92, .13, .10); wing(m, L0+.12, 1.02, .92, .34, foot=.80, col=N, end=B, stand=.5, tilt=9); mirror_(m, .72, B); patch(m, [(.7, 1.2), (-1.6, 1.2), (-1.6, 2.0), (-.4, 1.62), (.7, 1.75)], B, .005, 12); patch(m, [(-1.66, 1.4), (L0+.14, 1.4), (L0+.14, 2.5), (-1.7, 2.5)], N, .005, 3, 2); serit(m, B, 5.0, 5.97, .9, L1-.10, False); serit(m, OR, 4.72, 4.86, .9, L1-.10, False); both(m, lambda m: m.box(.26, .09, .03, HEAD, .58, .56, L1-.09, .02)); louvers(m, (-1.2, -1.36, -1.52), 3.4, 4.4, .035)
    tailbar(m, L0-.005, .66, 1.5, .07); diffuser(m, L0+.08, 1.5, .14, 9); exhaust(m, L0+.01, .0, .42, .06, 2, .16); antenna(m, -.4); nums(m, "9", -.05, .56, .26, 5); return m
def mavna():
    """Koyu yeşil, tavan yüklü kamyonet yarışçı."""
    S = gov("kamyonet", y=.0, w=1.02, far="sari", paint="#14695A", arch=.46, wheel=dict(rim="#EDE7DA", spokes=6, style="single", lip="#EDE7DA", caliper=OR)); K = "#EDE7DA"
    m = car("mavna", "Mavna kamyoneti", S); L1, L0 = m.f["L1"], m.f["L0"]; bullbar(m, L1+.03, .26, .74, .62, INK); mirror_(m, .62, K); doors(m, .58, -.46); hoodlines(m, .96, 1.9); ledbar(m, m.f["roof"]+.02, .10, 1.05, 7); round_head(m, .62, .74, L1-.05, .11); steps(m, .25, .60, -.60); guard(m, L1-.05, .84); whips(m, -.55); serit(m, K, 5.1, 5.97, .98, L1-.10, False); serit(m, OR, 4.84, 4.98, .98, L1-.10, False); patch(m, [(.56, 1.18), (-1.9, 1.18), (-1.9, 1.7), (.56, 1.5)], K, .005, 11); patch(m, [(.56, 1.56), (-1.9, 1.78), (-1.9, 1.92), (.56, 1.66)], OR, .005, 11)
    both(m, lambda m: m.box(.13, .24, .03, TAIL, .70, .74, L0-.005, .015)); rearbar(m, L0-.03, .34, .84, INK); plateno(m, L0-.03, .54); exhaust(m, L0+.02, .44, .30, .05, 1); nums(m, "5", .04, .74, .27, 1); return kaldir(m, .42, .32, .80)
def fener():
    """Kırmızı beyaz halkalı klasik coupe."""
    S = gov("klasik", y=-.0, w=1.03, far="sari", paint="#D8232A", wheel=dict(rim="#F4F5F7", spokes=8, style="single", lip="#F4F5F7", caliper=INK, w=.27)); W = PAPER
    m = car("fener", "Liman feneri coupe'si", S); L1, L0 = m.f["L1"], m.f["L0"]; splitter(m, L1-.10, .80, .14, .08); pod(m, (-.34, 0, .34), .56, L1+.02, .11); round_head(m, .62, .68, L1-.05, .10); mirror_(m, .56, W); doors(m, .54, -.56); hoodlines(m, .96, 1.9); ducktail(m, L0+.12, .88, .16, W); [kusak(m, W, 1.18, 2.9, a, b) for a, b in ((-.02, -.30), (-.60, -.86))] if 0 else None; patch(m, [(.52, 1.18), (.16, 1.18), (.0, 2.5), (.36, 2.5)], W, .005, 3, 2); patch(m, [(-.24, 1.18), (-.60, 1.18), (-.76, 2.5), (-.40, 2.5)], W, .005, 3, 2); serit(m, W, 5.0, 5.4, .92, L1-.10); serit(m, W, 5.6, 5.97, .92, L1-.10)
    round_tail(m, .56, .72, L0-.0, .075); round_tail(m, .74, .72, L0-.0, .075); plateno(m, L0-.03, .52); bumper(m, L0+.03, .28, 1.58, .16, col=INK); exhaust(m, L0+.02, .42, .27, .05, 2, .12); antenna(m, -.7); nums(m, "14", -.12, .60, .27, 3); return m
ALL = [rihtim, vinc, halat, mavna, fener]
