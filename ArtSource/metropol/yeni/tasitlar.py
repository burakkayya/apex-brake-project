"""Metropol'ün park halindeki araçları. Marka, kurum ve resmî kimlik yok."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from filo import *
from ray import rayi
KIR, SAR, BEY, INK, CEL, OR, LAC, TK, MOR, PMB = "#D0382B", "#F2B91E", "#F1F0EC", "#17191D", "#8A929B", "#E8622A", "#23406E", "#17A2A2", "#6A3AB8", "#E85A8A"
def cift_kat():
    """İki katlı kırmızı otobüs."""
    m = V("cift_katli", "İki katlı kırmızı otobüs", 2600); m.box(2.4, 3.6, 9.2, KIR, 0, .5, 0, .14); m.box(2.44, .16, 9.24, BEY, 0, 2.35, 0); [m.box(2.46, .85, 1.0, GLASSB, 0, y, -3.6+1.2*i) for y in (1.4, 2.75) for i in range(7)]; [m.box(2.1, h, .06, GLASS, 0, y, 4.6) for y, h in ((1.25, 1.0), (2.75, .95))]; [wh(m, 1.02, z, .5, .3) for z in (2.9, -2.6)]; [m.box(.34, .2, .06, HEAD, s*.85, .8, 4.62) or m.box(.2, .4, .06, TAIL, s*1.0, .9, -4.62) for s in (-1, 1)]; m.box(1.5, .3, .06, "#FFB347", 0, 2.42, 4.63); m.box(.06, 1.9, .9, "#7A2018", 1.2, .6, 3.6); return m
def taksi(k, t, c): return sivil(k, t, "klasik", c, lambda m: [m.box(.52, .17, .24, "#FFE3A6", 0, m.f["roof"]-.01, -.2, .03), m.box(.56, .04, .28, INK, 0, m.f["roof"]-.02, -.2)])
def taksi_sari(): return taksi("taksi_sari_m", "Sarı taksi", SAR)
def taksi_tk(): return taksi("taksi_turkuaz", "Turkuaz taksi", TK)
def mini(): return sivil("kucuk_mor", "Mor küçük araba", "kucuk", MOR)
def mini2(): return sivil("kucuk_beyaz_m", "Beyaz küçük araba", "kucuk", BEY)
def stey(): return sivil("steysin_yesil_m", "Yeşil steyşın", "steysin", "#1F7A5A")
def coupe(): return sivil("coupe_lacivert", "Lacivert coupe", "klasik", LAC)
def tramvay():
    """Rayı üstünde duran turkuaz tramvay."""
    m = V("tramvay", "Turkuaz tramvay", 3200); rayi(m, 11.5); m.box(2.3, 1.1, 10.2, TK, 0, .55, 0, .1); m.box(2.24, 1.4, 10.0, GLASSB, 0, 1.6, 0, .1); [m.box(2.3, 1.45, .16, BEY, 0, 1.6, -4.9+1.4*i) for i in range(8)]; m.box(2.36, .5, 10.3, BEY, 0, 3.0, 0, .12); m.box(1.4, .3, 6, CEL, 0, 3.5, 0, .05); m.box(2.32, .14, 10.22, SAR, 0, 1.35, 0); [m.box(.3, .2, .05, HEAD, s*.75, .95, 5.12) or m.box(.24, .2, .05, TAIL, s*.8, .95, -5.12) for s in (-1, 1)]; m.box(1.1, .3, .05, "#FFB347", 0, 3.1, 5.16); [m.tube([(s*.4, 3.8, -.6), (s*.4, 4.5, .1), (s*.4, 5.0, -.5)], .035, INK, 4) for s in (-1, 1)]; m.box(1.3, .06, .1, INK, 0, 5.0, -.5); [m.lathe([(-.06, .34), (.06, .34)], INK, s*.75, .5, z, 10, "x", capcol=CEL) for s in (-1, 1) for z in (-3.6, -2.4, 2.4, 3.6)]; return m
def metro_v():
    m = V("metro_vagonu", "Metro vagonu", 2600); rayi(m, 11.5); m.box(2.5, 2.7, 10.6, "#E9ECEE", 0, .6, 0, .2); m.box(2.54, .5, 10.5, TK, 0, 1.0, 0); [m.box(2.55, .95, 1.1, GLASSB, 0, 1.85, z) for z in (-4.2, -1.4, 1.4, 4.2)]; [m.box(2.56, 1.9, .95, SAR, 0, .75, z) for z in (-2.8, 0, 2.8)]; m.box(2.0, 1.1, .06, GLASS, 0, 1.9, 5.3); [m.box(.32, .2, .05, HEAD, s*.8, 1.1, 5.32) or m.box(.3, .2, .05, TAIL, s*.8, 1.1, -5.32) for s in (-1, 1)]; m.box(1.6, .3, 8, CEL, 0, 3.25, 0, .05); [m.lathe([(-.06, .34), (.06, .34)], INK, s*.75, .5, z, 10, "x", capcol=CEL) for s in (-1, 1) for z in (-3.6, -2.4, 2.4, 3.6)]; return m
def otobus_s(): return otobus_yeni("sehir_otobusu_m", "Sarı lacivert şehir otobüsü", LAC, SAR)
def otobus_e(): return otobus_yeni("elektrikli_otobus", "Elektrikli yeşil otobüs", "#2E9A62", BEY, lambda m: [m.box(1.7, .3, 5.4, CEL, 0, 3.0, -.4, .05)])
def kurye(): return minibus("kurye_minibusu", "Turuncu kurye minibüsü", OR, BEY, lambda m: [m.box(.06, .7, .9, BEY, s*1.0, 1.0, -1.2) for s in (-1, 1)])
def servis(): return minibus("servis_minibusu", "Mor servis minibüsü", MOR, BEY)
def kanal():
    """Su çeken kanal kamyonu."""
    def ek(m): m.box(1.7, .3, 4.6, INK, 0, .8, -1.6); m.lathe([(-4.0, .5), (-3.8, 1.05), (.4, 1.05), (.6, .5)], [CEL, SAR, CEL], 0, 2.1, 0, 14, "z", capcol=CEL); m.lathe([(-1.6, 1.08), (-1.3, 1.08)], INK, 0, 2.1, 0, 14, "z"); m.tube([(1.0, 3.1, -3), (1.3, 3.2, -1), (1.3, 3.1, .4)], .13, "#2C64B8", 6); m.lathe([(0, .3), (.2, .3)], CEL, 0, 3.1, -1.6, 9)
    return kamyon("kanal_kamyonu", "Su çeken kanal kamyonu", SAR, ek)
def cop(): return kamyon("temizlik_kamyonu", "Yeşil temizlik kamyonu", "#2E9A62", lambda m: [m.box(2.3, 2.3, 3.8, "#2E9A62", 0, .9, -1.3, .1), m.prism([(-4.4, .7), (-3.2, .7), (-3.2, 3.2), (-3.9, 3.2), (-4.4, 2.2)], 2.3, INK, "x", -1.15), m.box(2.34, .3, 3.7, SAR, 0, 1.4, -1.3)])
def dagitim(): return kamyon("dagitim_kamyonu", "Pembe dağıtım kamyonu", PMB, lambda m: [m.box(2.35, 2.5, 4.8, BEY, 0, .95, -1.6, .06), m.box(2.39, .5, 4.82, PMB, 0, 1.3, -1.6)]+[m.lathe([(0, .55), (.03, .55)], c, s*1.18, 2.5, z, 14, "x", capcol=c) for s in (-1, 1) for z, c in ((-2.6, SAR), (-.8, TK))])
def yikama(): return kamyon("yol_yikama", "Yol yıkama aracı", TK, lambda m: [m.lathe([(-3.9, .5), (-3.7, 1.0), (.4, 1.0), (.6, .5)], BEY, 0, 2.0, 0, 13, "z", capcol=CEL), m.box(1.7, .3, 4.6, INK, 0, .8, -1.6)]+[m.lathe([(0, .5), (.24, .42)], SAR, s*.85, .02, 1.05, 10) for s in (-1, 1)])
def mot(): return motor("motor_kurye", "Kutulu kurye motosikleti", KIR, INK, lambda m: [m.box(.5, .5, .5, SAR, 0, .95, -.72, .04)])
def mot2(): return motor("motor_mor", "Mor şehir motosikleti", MOR, INK)
def cek(): return kamyon("cekici_m", "Beyaz yol yardım aracı", BEY, lambda m: [m.prism([(-4.6, .75), (.5, 1.0), (.5, 1.2), (-4.6, .95)], 2.2, OR, "x", -1.1), m.box(1.6, .2, .3, "#FFB347", 0, 2.95, 1.9, .04), m.box(1.8, .8, .3, OR, 0, 1.2, .5)])
def scoot(): return quad("elektrikli_mini", "Turkuaz mini şehir aracı", TK)
ALL = [cift_kat, taksi_sari, taksi_tk, mini, mini2, stey, coupe, tramvay, metro_v, otobus_s, otobus_e, kurye, servis, kanal, cop, dagitim, yikama, mot, mot2, cek]
