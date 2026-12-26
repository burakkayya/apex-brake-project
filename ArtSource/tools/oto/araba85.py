"""Araba tablosu: dünya → anahtar → turler.yap_oto değişkenleri. tip gövde türü, g ölçü farkı, o yüz/kanat farkı, ek dünyaya özgü donanım."""
from sac import *
W_, BEY_, KIZ, SAR, TUR, GRI, ANT, KOY = "#F2F4F7", "#E9ECF0", "#D8232A", "#F6C21C", "#F07A1C", "#C9CED6", "#5A616B", "#2A2D33"
D = lambda c: r(c, DUZ)
M = lambda c: r(c, METAL)
SIYAH_TAVAN = D("#111317")
GT = dict(sis_on=.030, sis_ar=.055, dudak=(.030, .012, B), W=.965)       # genişletilmiş yarış gövdesi
RALLI = dict(sis_on=.030, sis_ar=.040, dudak=(.040, .016, B), kemer=.060, r=.355)
def f(ad, *a, **k): return lambda s: globals()[ad](s, *a, **k)
def paca(c=KIZ): return lambda s: paclik(s.m, s.S, r(c, MAT))
def tepe_kepce(w=.34, h=.09, l=.40): return lambda s: kepce(s.m, s.tavan_nokta(0, s.C["t0"]-.18)[1], s.C["t0"]-.18, w, h, l, B)
def kaput_kepce(z=1.05, w=.36, h=.07, l=.5, c=B): return lambda s: kepce(s.m, s.ust(0, z-.2)[1], z, w, h, l, c)
def telsizler(n=1): return lambda s: [telsiz(s.m, sx*.30, s.tavan_nokta(.3, s.C["t1"]+.16)[1]-.004, s.C["t1"]+.16, .46) for sx in ((1,) if n == 1 else (1, -1))]
def ikaz(s): z = s.C["t0"]-.16; y = s.tavan_nokta(0, z)[1]; m = s.m; m.box(.74, .035, .13, SYH, 0, y, z, .012); [m.box(.17, .060, .11, r("#FFB020", ISIK), x, y+.032, z, .02) for x in (-.26, 0, .26)]
def panel(s, z0, z1, w=.40, tavan=True):
    """Güneş paneli (uzay arabaları)."""
    m = s.m; f_ = s.ust_ if tavan else s.ust; nx, nz = 4, 3; yama(m, f_, [(-w-.02, z0+.02), (w+.02, z0+.02), (w+.02, z1-.02), (-w-.02, z1-.02)], M("#C9CED6"), .010, 6, 3, ayna=False); dz = (z1-z0)/nz; dx = 2*w/nx
    [yama(m, f_, [(-w+dx*(i+.05), z0+dz*(j+.05)), (-w+dx*(i+.95), z0+dz*(j+.05)), (-w+dx*(i+.95), z0+dz*(j+.95)), (-w+dx*(i+.05), z0+dz*(j+.95))], r("#16307A", CAM), .015, 1, 1, ayna=False) for i in range(nx) for j in range(nz)]
def canak(s, x=.34, z=-.6): m = s.m; y = s.tavan_nokta(x, z)[1]; m.tube([(x, y, z), (x, y+.16, z)], .014, MTL, 6); m.lathe([(-.02, .04), (.02, .13), (.06, .19), (.065, .18), (.03, .11), (.0, .03)], [D(W_)]*5, x, y+.18, z, 16, "y", capcol=MTL)
def folyo(s, c="#D9A441"): iki(s.m, lambda m: m.yuzey([[(s.yan(z, s.altf(z)+a)[0]+.006, s.altf(z)+a, z) for a in (.015, .10, .19)] for z in np.linspace(s.zf-s.R-.06, s.zr+s.R+.06, 9)], lambda i, j: M(c) if i % 2 else M(shade(c, 1.15)), ters=True))
def neon_alt(s, c):
    """Kapı altında ince ışık çizgisi."""
    hat(s.m, s.yan, [(z, s.altf(z)+.115) for z in np.linspace(s.zf-s.R-.05, s.zr+s.R+.05, 9)], .014, r(c, ISIK), .010)
def neon_on(s, c, w=.40): hat(s.m, s.on, [(x, s.yo-.075) for x in np.linspace(-w, w, 13)], .012, r(c, ISIK), .010, ayna=False)
def pim(s): civata(s, s.ust, [(s.yanlar(1.6)[-1][0]*.62, s.zon-.26), (s.yanlar(.9)[-1][0]*.62, s.C["z0"]+.20)])
def sepet(s, z=-1.5):
    """Pikap kasasında takım sandığı ve yedek teker."""
    m = s.m; m.box(1.36, .26, .34, M("#8E949C"), 0, .90, s.kasa[1]-.22, .02); yedek(m, 0, .88, s.kasa[0]+.52, .36, .24)
def takla(s, z=None, h=.60):
    """Pikap kasasında takla barı."""
    m = s.m; z = z or s.kasa[1]-.10; w = s.yanlar(z)[-1][0]-.05; y = s.omuzf(z); m.tube([(w, y-.1, z), (w*.86, y+h*.86, z), (w*.72, y+h, z), (-w*.72, y+h, z), (-w*.86, y+h*.86, z), (-w, y-.1, z)], .030, SYH, 7); iki(m, lambda m: m.tube([(w*.80, y+h*.95, z), (w*.96, y+.02, z-.72)], .026, SYH, 6))
def arka_stepne(s, R=.38): m = s.m; z = s.arka(0, .95)[2]; yedek(m, .04, s.ya-.24, z-.12, R, .24, rx=-90)
def buggy_kafes(s):
    m = s.m; ky, kz, kx = s.koltuk; y0 = s.bel(0)[1]-.04; w = .58; t = 1.52; rr = .026; c = SYH; z1 = kz-.48
    iki(m, lambda m: (m.tube([(w+.06, y0-.02, .66), (w, 1.34, .34), (w*.94, t, .16), (w*.94, t, z1+.06), (w, t-.12, z1-.04), (w+.04, y0, z1-.08)], rr, c, 7), m.tube([(w*.94, t-.03, z1), (w*.86, .92, s.zar+.32)], rr*.9, c, 6), m.tube([(w, y0+.18, .56), (w+.02, y0+.20, z1-.06)], rr*.8, c, 6)))
    for z, y in ((.16, t), (z1+.06, t), (.34, 1.34)): m.tube([(-w*.94, y, z), (w*.94, y, z)], rr, c, 6)
    m.tube([(-w*.94, t, .16), (w*.94, t, z1+.06)], rr*.7, c, 5); m.tube([(-w, .98, z1-.08), (w, .98, z1-.08)], rr*.8, c, 5)
def ters_motor(s): motor(s.m, s.ust(0, -1.45)[1]+.04, -1.42, 3, .50, .34, h=.13)
LAM = dict(far=("yuvarlak", -.05, .52, .80, .17, 0))
KANAT_GT = dict(w=.86, c=.28)

DUNYA = {
"sehir": {
    "coupe": dict(tip="coupe", jant=("y", GRI, None, 5), ek=[f("anten"), f("yan_yarik")]),
    "hatch": dict(tip="hatch", cat=SIYAH_TAVAN, jant=("kol", W_, None, 7), ek=[f("anten")], b2="#F2F4F7", b3="#0C1530", mal=SAR),
    "muscle": dict(tip="kas", desen=4, b2="#111317", b3="#111317", jant=("kol", ANT, GRI, 5), ek=[f("kaput_yarik", .72, 1.02, 3)]),
    "sedan": dict(tip="sedan", jant=("ince", ANT, GRI, 10), o=dict(krom=SIYAH), ek=[f("anten")]),
    "wedge": dict(tip="super", jant=("bicak", KOY, "#C8F05A", 5), ek=[f("kaput_yarik", 1.42, 1.62, 2, .14, .38)], mal="#C8F05A")},
"pist": {
    "gt": dict(tip="coupe", g=dict(GT, ice=.014), desen=15, b3=SAR, jant=("ince", KOY, SAR, 10), o=dict(kan=("gt", dict(w=.84, c=.24, y=1.20)), ucgen=True, dudak_=.055, stop=("cift", -.12, .44, .90, .09), en=(-.12, .42), egz=("orta", 0), pl=None, yagmur=True), ek=[f("numara", 27, h=.17), f("kafes"), f("kaput_yarik", .98, 1.30, 3), f("yan_yarik", n=3), f("pim")], mal=SAR),
    "turing": dict(tip="sedan", g=dict(GT, ice=.014, sis_ar=.045), desen=11, b2="#1C54B8", b3=KIZ, jant=("ince", W_, None, 12), o=dict(kan=("gt", dict(w=.74, c=.20, ayak="dik", y=1.13, z=-2.10, plaka_h=.13)), dudak_=.05, pl=None), ek=[f("numara", 8, h=.17), f("kafes"), f("cam_seridi", D(KIZ)), f("pim"), telsizler()]),
    "kupa": dict(tip="ark", g=dict(ice=.014, sis_on=.034, sis_ar=.065, dudak=(.028, .010, B)), desen=10, b2="#17191D", b3=W_, jant=("y", "#D9A441", None, 5), o=dict(kan=("gt", dict(w=.80, c=.23, z=-1.92, y=1.17)), dudak_=.05, pl=None, egz=("orta", 0)), ek=[f("numara", 46, h=.17), f("kafes"), f("pim")]),
    "prototip": dict(tip="proto", desen=12, b2="#0A2C34", b3=TUR, jant=("disk", KOY, TUR, 9), ek=[f("numara", 24, z=-.30, y=.50, h=.16)], mal=TUR),
    "klasik": dict(tip="klasik", g=dict(ice=.014), desen=4, b2=W_, b3=SAR, jant=("ince", GRI, KROM[:7], 16), ek=[f("numara", 7, h=.17), f("panjur", 4), lambda s: hat(s.m, s.ust, [(.30, .72), (.30, 1.72)], .02, SYH)], mal=ANT)},
"kar": {
    "ralli": dict(tip="coupe", g=dict(RALLI, ice=.014), desen=0, b2=W_, b3="#111317", jant=("kol", W_, None, 6), dis="civi", o=dict(kan=("gt", dict(w=.70, c=.20, ayak="dik", y=1.14, z=-2.04, plaka_h=.15)), pl=None, egz=("sol", .5)), ek=[f("lamba_sirasi"), f("numara", 3, h=.16), paca(KIZ), tepe_kepce(), telsizler(), f("kafes")]),
    "vagon": dict(tip="vagon", g=dict(RALLI, sis_ar=.03), jant=("y", GRI, None, 5), dis="civi", cat=D(W_), ek=[f("portbagaj", yuk=(kayak, )), paca("#1C6FA6"), f("lamba_sirasi", x=(.24,), h=.095)]),
    "kuyruk": dict(tip="fren_shooting", g=RALLI, desen=1, b2="#9FB4C4", b3="#2A5B86", jant=("disk", ANT, W_, 7), dis="civi", ek=[f("tavan_isik", 8, .44, ince=True), paca("#2A5B86"), telsizler()]),
    "civili": dict(tip="hatch", g=dict(RALLI, ice=.014), desen=15, b2="#111317", b3=W_, jant=("kol", "#111317", SAR, 5), dis="civi", ek=[f("lamba_sirasi", x=(.20, .50)), tepe_kepce(), f("numara", 12, z=.30, h=.16), paca("#111317"), f("kafes")]),
    "buz": dict(tip="suv", jant=("delik", ANT, GRI, 8), dis="disli", ek=[f("tavan_isik", 5), f("portbagaj", -.35, -1.25, (valiz(.0, .5, .9, .22, .60, "#D8E2EA"),)), f("on_boru", h=.26), f("arka_boru"), paca("#58C8F0")])},
"col": {
    "akin": dict(tip="dag_coupe", g=dict(ice=.014), desen=6, b2="#F2E6CC", b3=TUR, jant=("delik", KOY, TUR, 8), dis="disli", o=dict(kan=("ordek", .06)), ek=[f("tavan_isik", 6), f("on_boru", h=.20), f("numara", 301, h=.15), paca(TUR), tepe_kepce(), f("kafes")]),
    "kamyonet": dict(tip="pikap", desen=15, b2="#111317", b3=W_, jant=("delik", W_, "#111317", 8), dis="disli", ek=[takla, sepet, f("tavan_isik", 6), f("on_boru"), paca(KIZ)]),
    "vaha": dict(tip="buggy", jant=("delik", "#E9E2D0", KIZ, 8), dis="disli", ek=[buggy_kafes, ters_motor, lambda s: lambalar(s.m, [(x, 1.60, .20) for x in (-.36, -.12, .12, .36)], .07, KRB)], kask=W_),
    "karavan_yarisi": dict(tip="jip", desen=15, b2="#B5532A", b3="#5A2A18", cat=D("#F4EFE2"), jant=("delik", "#E9E2D0", None, 8), dis="disli", ek=[f("portbagaj", yuk=(valiz(-.28, .25, .52, .20, .46, "#5A6B3A"), bidon(.38, .22), bidon(.38, .42, "#2C5C8A"), stepne(.0, .75, .33))), f("on_boru"), f("snorkel"), arka_stepne]),
    "ruzgar": dict(tip="suv", g=dict(ice=.014, r=.405, kemer=.07, dudak=(.07, .03, KRB)), desen=12, b2="#D8A24A", b3="#F2C230", jant=("delik", "#D9A441", KOY, 8), dis="disli", ek=[f("snorkel"), f("tavan_isik", 8, .46, ince=True), f("portbagaj", -.5, -1.3, (stepne(0, .5, .33),)), f("on_boru"), paca("#F2C230"), f("numara", 77, h=.17)])},
"orman": {
    "orman_kurdu": dict(tip="hatch", g=dict(RALLI, ice=.014), desen=0, b2="#13406B", b3=W_, jant=("kol", "#D9A441", None, 6), dis="disli", ek=[f("lamba_sirasi"), tepe_kepce(), f("numara", 1, z=.30, h=.17), paca("#D9A441"), telsizler(), f("kafes")], mal=KIZ),
    "gecko": dict(tip="sedan", g=dict(RALLI, ice=.014), desen=10, b2="#2E8F46", b3="#111317", jant=("kol", "#2E8F46", W_, 5), dis="disli", o=dict(kan=("gt", dict(w=.70, c=.20, ayak="dik", y=1.14, z=-2.10, plaka_h=.15)), pl=None), ek=[tepe_kepce(), kaput_kepce(), f("numara", 5, h=.17), paca("#2E8F46"), f("kafes")]),
    "ayi": dict(tip="jip", cat=SIYAH_TAVAN, jant=("delik", KOY, GRI, 8), dis="disli", ek=[f("on_boru"), f("tavan_isik", 5, .52), f("snorkel"), arka_stepne, f("portbagaj", -.55, -1.50, (valiz(.1, .5, .8, .20, .5, "#4A3A28"),))]),
    "kizil_geyik": dict(tip="vagon", g=dict(RALLI, sis_ar=.03, r=.365), desen=15, b2=W_, b3=TUR, jant=("y", W_, None, 5), dis="disli", ek=[f("lamba_sirasi", x=(.24,), h=.095), f("portbagaj", -.2, -1.45, (stepne(0, .7, .32),)), paca(TUR), telsizler(2)]),
    "simsek": dict(tip="super", g=dict(ice=.014, r=.36, kemer=.035, sis_ar=.055, omuz=[(-2.02, .89), (-1.27, .93), (-.5, .83), (.6, .80), (1.38, .84), (1.8, .72), (2.1, .60)], orta=[(-2.02, .90), (-1.27, .93), (0, .84), (1.0, .79), (1.6, .71), (2.1, .605)], zon=2.10, zar=-2.02, alt=[(-2.1, .32), (-1.7, .20), (1.7, .20), (2.2, .26)], dudak=(.036, .014, B)), desen=0, b2=SAR, b3=W_, jant=("kol", SAR, None, 6), dis="disli", o=dict(kan=("gt", dict(w=.80, c=.24, y=1.13, z=-1.90, plaka_h=.18, ayak="dik")), pl=None, far=("ince", -.03, .50, .86, .08, .03)), ek=[f("lamba_sirasi", y=.60), tepe_kepce(.30, .10, .44), f("numara", 9, h=.16), paca(SAR), f("kafes")])},
"sahil": {
    "mercan": dict(tip="rod", jant=("y", GRI, None, 5), tulum="#E9ECF0", ek=[f("yan_yarik")]),
    "dalga": dict(tip="ev", jant=("disk", GRI, None, 6), desen=6, b2="#8FD3DC", b3="#1BA7B8", mal="#1BA7B8"),
    "sorfcu": dict(tip="jip", g=dict(r=.375, alt=[(-1.94, .44), (-1.6, .32), (1.6, .32), (1.92, .42)], dudak=(.05, .02, KRB)), desen=15, b2="#D9774A", b3="#2E8F8A", jant=("kol", "#EFE3C4", KROM[:7], 6), cat=D("#F7F2E4"), o=dict(krom=KROM), ek=[f("portbagaj", yuk=(surf(-.26, "#F4F5F7", "#1BA7B8"), surf(.24, "#F6C21C", "#D8443A")), col=MTL)]),
    "kumsal": dict(tip="klasik", g=dict(kabin=dict(acik=True, t1=.0, z1=-.86, bowr=.06)), jant=("ince", KROM[:7], None, 16), o=dict(boynuz=True, silecek=True), mal=ANT, tulum="#E9ECF0"),
    "marina": dict(tip="fren_shooting", jant=("ince", GRI, None, 12), o=dict(krom=KROM), ek=[f("anten"), f("yan_yarik", col=KROM)])},
"liman": {
    "rihtim_kurdu": dict(tip="kas", desen=9, b2="#17324E", b3=W_, jant=("bicak", ANT, GRI, 5), ek=[kaput_kepce(1.10, .44, .08, .6)]),
    "vinc": dict(tip="pikap", g=dict(dudak=(.05, .014, KRB)), desen=14, b2="#111317", b3="#111317", jant=("kol", ANT, None, 6), ek=[ikaz, takla, sepet, f("on_boru", h=.26)]),
    "halat": dict(tip="sedan", desen=11, b2="#17324E", b3=KIZ, jant=("y", GRI, None, 5), ek=[f("anten")]),
    "mavna": dict(tip="suv", jant=("bicak", GRI, None, 5), cat=SIYAH_TAVAN, ek=[f("portbagaj", yuk=(valiz(-.22, .5, .44, .22, .7, "#C9CED6"), valiz(.30, .4, .40, .18, .5, "#D8232A")))]),
    "fener": dict(tip="kutu", desen=4, b2=W_, b3=W_, jant=("kol", W_, None, 8), ek=[f("lamba_sirasi", x=(.17,), h=.09), f("anten")])},
"dag": {
    "zirve": dict(tip="coupe", g=dict(GT, ice=.014), desen=0, b2="#111317", b3=W_, jant=("ince", SAR, None, 10), o=dict(kan=("gt", dict(w=.88, c=.28, ikinci=True, plaka_h=.20, y=1.28)), ucgen=True, dudak_=.09, pl=None, egz=("orta", 0)), ek=[tepe_kepce(), f("kaput_yarik", .98, 1.30, 3), f("numara", 86, h=.17), f("kafes"), f("pim")], mal=SAR),
    "keci": dict(tip="hatch", g=RALLI, desen=2, b2="#C8D0D8", b3=KIZ, jant=("kol", "#111317", None, 5), ek=[f("lamba_sirasi", x=(.22, .50)), tepe_kepce(), paca(KIZ), f("kafes")]),
    "viraj_ustasi": dict(tip="ark", g=dict(ice=.014), desen=4, b2=W_, b3=W_, jant=("kol", W_, None, 5), ek=[f("numara", 21, h=.16), f("lamba_sirasi", x=(.16,), h=.08)]),
    "tirmanis": dict(tip="proto", desen=11, b2="#1D62B8", b3=KIZ, jant=("y", "#D9A441", None, 5), o=dict(kan=("gt", dict(w=.92, y=1.05, z=-2.10, c=.29, ikinci=True, ax=.28, plaka_h=.20))), ek=[f("numara", 14, z=-.30, y=.50, h=.16)], mal=KIZ),
    "gecit": dict(tip="klasik", g=dict(ice=.014), desen=4, b2="#E9DFC6", b3="#E9DFC6", jant=("ince", GRI, KROM[:7], 16), ek=[f("lamba_sirasi", x=(.20,), h=.08), f("numara", 32, h=.16)], mal=ANT)},
"volkan": {
    "magma_yeni": dict(tip="hiper", desen=8, b2="#17120F", b3="#FF6A1E", isima=.6, jant=("bicak", KOY, "#FF6A1E", 5), mal="#FF6A1E"),
    "obsidyen": dict(tip="super", g=dict(sis_ar=.05), jant=("y", KOY, "#FF6A1E", 5), o=dict(kan=("ordek", .05)), ek=[f("kaput_yarik", 1.42, 1.62, 2, .14, .38)], mal="#FF6A1E"),
    "kor_avcisi": dict(tip="dag_coupe", desen=0, b2="#17120F", b3="#17120F", jant=("delik", KOY, SAR, 8), dis="disli", ek=[f("tavan_isik", 8, .44, ince=True), f("on_boru", h=.2), paca(SAR), kaput_kepce(1.1, .4, .07, .5)]),
    "kul_firtinasi": dict(tip="kas", g=dict(sis_ar=.045, sis_on=.03, dudak=(.03, .012, B)), desen=4, b2="#2A2422", b3="#FF6A1E", jant=("kol", KOY, None, 5), o=dict(kan=("ordek", .085)), ek=[kaput_kepce(1.10, .46, .09, .6, B2), f("kafes")], mal="#FF6A1E"),
    "krater": dict(tip="suv", jant=("bicak", KOY, "#17A2A2", 6), cat=SIYAH_TAVAN, ek=[f("tavan_isik", 8, .44, ince=True), f("on_boru", h=.22), paca("#FF6A1E")])},
"otoyol": {
    "serit_avcisi": dict(tip="coupe", desen=4, b2=W_, b3=W_, jant=("y", KOY, GRI, 5), ek=[f("kaput_yarik", 1.0, 1.26, 2), f("anten")]),
    "gece_kurdu": dict(tip="kas", jant=("bicak", KOY, KIZ, 5), o=dict(far=("cizgi", -.11, .40, .88, .07, 0)), ek=[kaput_kepce(1.10, .40, .06, .6)], mal=KIZ),
    "rampa": dict(tip="super", jant=("ince", GRI, None, 10), o=dict(far=("ince", -.035, .46, .84, .075, .03)), ek=[f("kaput_yarik", 1.42, 1.60, 2, .14, .36)]),
    "uzun_yol": dict(tip="fren_shooting", jant=("y", GRI, None, 5), o=dict(krom=KROM, izg=("dikey", -.18, -.055, .34, .42, 13)), ek=[f("yan_yarik", col=KROM)]),
    "tam_gaz": dict(tip="hiper", jant=("turbo", KOY, None, 12), desen=15, b2="#23262B", b3=TUR, mal=TUR)},
"kanyon": {
    "ucurum": dict(tip="dag_coupe", desen=6, b2="#F2E6CC", b3="#B5532A", jant=("delik", "#D9774A", KOY, 8), dis="disli", ek=[f("tavan_isik", 6), f("snorkel"), f("on_boru", h=.2), paca("#B5532A")]),
    "cakal": dict(tip="buggy", desen=0, b2="#111317", b3="#111317", jant=("delik", KOY, None, 8), dis="disli", ek=[buggy_kafes, ters_motor, f("on_boru", h=.18, w=.5)]),
    "demiryolu": dict(tip="kas", desen=4, b2="#E9DFC6", b3="#E9DFC6", jant=("kol", GRI, KROM[:7], 5), o=dict(krom=KROM, far=("yuvarlak", -.10, .60, .82, .15, 0)), ek=[f("panjur", 4), kaput_kepce(1.10, .40, .07, .5)]),
    "yarik": dict(tip="rod", jant=("bicak", GRI, None, 5), desen=4, b2=W_, b3=TUR, ek=[f("kaput_yarik", 1.0, 1.26, 2)], tulum="#5A2A18"),
    "denge": dict(tip="jip", desen=15, b2="#B5532A", b3="#D98A4A", jant=("delik", ANT, None, 8), dis="disli", ek=[f("portbagaj", yuk=(valiz(0, .3, 1.0, .20, .5, "#7A4A28"), bidon(-.30, .75), bidon(.30, .75))), f("on_boru"), f("tavan_isik", 8, .56, ince=True), arka_stepne])},
"sanayi": {
    "pres": dict(tip="kutu", g=dict(ice=.014, sis_on=.05, sis_ar=.06, dudak=(.05, .02, B), W=.95), desen=14, b2="#23262B", b3="#23262B", jant=("disk", KOY, None, 7), o=dict(kan=("gt", dict(w=.74, c=.20, ayak="dik", y=1.14, z=-2.00, plaka_h=.14)), dudak_=.05), ek=[f("numara", 90, h=.17), f("kafes"), f("pim")]),
    "orsu": dict(tip="pikap", jant=("kol", KOY, None, 6), dis="disli", desen=4, b2=TUR, b3=TUR, ek=[takla, f("on_boru"), f("tavan_isik", 5, .5), sepet]),
    "kaynak": dict(tip="coupe", desen=15, b2="#F2F4F7", b3="#7FE8FF", jant=("ince", GRI, None, 12), ek=[f("yan_yarik"), kaput_kepce(1.0, .34, .05, .4)]),
    "vardiya": dict(tip="sedan", desen=14, b2=TUR, b3="#23262B", jant=("bicak", ANT, None, 5), cat=SIYAH_TAVAN, ek=[f("anten")]),
    "turbo_s": dict(tip="hatch", g=dict(sis_on=.03, sis_ar=.045, dudak=(.034, .012, B)), jant=("turbo", GRI, None, 12), desen=11, b2="#E9EDF0", b3="#17191D", ek=[kaput_kepce(1.10, .36, .06, .42), f("anten")])},
"metropol": {
    "saganak": dict(tip="coupe", g=dict(sis_on=.028, sis_ar=.05, dudak=(.026, .010, B)), jant=("kol", W_, None, 6), desen=0, b2="#0A2C34", b3="#7FF0E8", o=dict(kan=("ordek", .07), dudak_=.045), ek=[f("kaput_yarik", 1.0, 1.26, 2)]),
    "son_metro": dict(tip="ev", jant=("disk", KOY, "#B06AFF", 8), ek=[f("neon_on", "#C8A0FF")], mal="#B06AFF"),
    "cati_kedisi": dict(tip="hatch", cat=SIYAH_TAVAN, jant=("bicak", KOY, KIZ, 5), o=dict(far=("yuvarlak", -.055, .52, .80, .16, 0), izg=("petek", -.17, -.06, .34, .40, 10)), ek=[f("anten")]),
    "gece_vardiyasi": dict(tip="sedan", jant=("y", GRI, None, 5), o=dict(krom=KROM), ek=[f("anten"), f("yan_yarik", col=KROM)]),
    "cam_kule": dict(tip="super", cat=D("#101318"), jant=("turbo", KOY, None, 10), ek=[f("kaput_yarik", 1.42, 1.62, 2, .14, .38)])},
"maden": {
    "cevher": dict(tip="jip", desen=9, b2="#F2E2C4", b3="#2A2422", jant=("delik", "#F2B441", KOY, 8), dis="disli", ek=[f("on_boru"), f("tavan_isik", 5, .52), f("snorkel"), arka_stepne]),
    "kazma": dict(tip="pikap", jant=("delik", KOY, "#D9A441", 8), dis="disli", desen=15, b2="#D9A441", b3="#D9A441", ek=[takla, sepet, f("tavan_isik", 8, .50, ince=True), f("on_boru"), paca("#D9A441")]),
    "granit": dict(tip="suv", jant=("delik", KOY, None, 8), dis="disli", desen=9, b2="#3A4048", b3=TUR, ek=[f("snorkel"), f("on_boru"), f("arka_boru"), f("portbagaj", yuk=(valiz(0, .4, .9, .22, .6, "#3A4048"),))]),
    "ocakbasi": dict(tip="kutu", g=dict(ice=.014, sis_on=.045, sis_ar=.055, dudak=(.05, .02, B), kemer=.06, r=.355), desen=0, b2="#111317", b3=W_, jant=("kol", W_, None, 6), dis="disli", ek=[f("lamba_sirasi"), tepe_kepce(), f("numara", 44, h=.17), paca(KIZ), f("kafes")]),
    "elmas": dict(tip="dag_coupe", desen=1, b2="#8FB6D4", b3="#1D62B8", jant=("delik", ANT, "#1D62B8", 8), dis="disli", ek=[f("tavan_isik", 6), f("on_boru", h=.2), paca("#1D62B8"), telsizler(2)])},
"yeralti": {
    "fenerci": dict(tip="hatch", g=RALLI, desen=9, b2="#FFC24A", b3="#1B1410", jant=("kol", "#FFC24A", None, 6), dis="disli", ek=[f("lamba_sirasi"), f("tavan_isik", 5, .42), paca("#FFC24A"), f("kafes")]),
    "ametist": dict(tip="ark", jant=("y", KOY, "#C8A0FF", 5), g=dict(sis_ar=.06), ek=[f("kaput_yarik", 1.30, 1.42, 1, .12, .34)], mal="#C8A0FF"),
    "sarkit": dict(tip="coupe", g=GT, desen=1, b2="#0B1C3A", b3="#8FE0FF", jant=("ince", GRI, None, 10), o=dict(kan=("ordek", .075), dudak_=.05), ek=[f("kaput_yarik", .98, 1.30, 3), f("yan_yarik", n=3)]),
    "obruk": dict(tip="dag_coupe", desen=15, b2="#17120F", b3=W_, jant=("delik", KOY, KIZ, 8), dis="disli", ek=[f("snorkel"), f("tavan_isik", 6), f("on_boru", h=.2), paca(KIZ), f("kafes")]),
    "yeralti_isigi": dict(tip="ev", desen=6, b2="#A8C8D8", b3="#2A8FB8", jant=("disk", ANT, "#58D8FF", 8), ek=[f("neon_on", "#8FE8FF")], mal="#58D8FF")},
"neon": {
    "lazer": dict(tip="hiper", desen=7, b2="#120A14", b3="#FF4AA0", isima=1.2, jant=("bicak", "#1A1018", "#FF4AA0", 5), ek=[f("neon_alt", "#FF4AA0")], mal="#FF4AA0"),
    "gece_yarisi": dict(tip="ev", jant=("disk", "#12182E", "#4AA8FF", 6), ek=[f("neon_alt", "#4AA8FF"), f("neon_on", "#4AA8FF")], mal="#4AA8FF"),
    "uctan_uca": dict(tip="hatch", g=dict(sis_on=.03, sis_ar=.045, dudak=(.034, .012, B)), cat=SIYAH_TAVAN, desen=7, b2="#0A1416", b3="#3AF4E4", isima=1.0, jant=("kol", "#0E2022", "#3AF4E4", 6), ek=[f("neon_alt", "#3AF4E4")], mal="#3AF4E4"),
    "mor_otesi": dict(tip="coupe", g=dict(sis_on=.028, sis_ar=.05, dudak=(.026, .010, B)), jant=("y", "#1A1228", "#B06AFF", 5), o=dict(kan=("ordek", .07)), ek=[f("neon_alt", "#B06AFF"), f("kaput_yarik", 1.0, 1.26, 2)], mal="#B06AFF"),
    "yuksek_gerilim": dict(tip="super", desen=7, b2="#10131A", b3="#FFE23A", isima=.8, jant=("turbo", "#1A1D24", "#FFE23A", 10), ek=[f("neon_alt", "#FFE23A")], mal="#FFE23A")},
"uzay": {
    "yorunge": dict(tip="proto", desen=15, b2="#E8622A", b3="#17324E", jant=("ag", W_, "#E8622A", 12), ek=[lambda s: panel(s, -1.95, -1.55, .40, False), folyo], mal="#E8622A"),
    "astro_kupa": dict(tip="super", g=dict(ice=.014), desen=12, b2=W_, b3=TUR, jant=("ag", GRI, "#0F7F8C", 10), ek=[folyo, f("numara", 11, h=.15)], mal=TUR),
    "gezgin": dict(tip="jip", desen=9, b2="#F2F4F7", b3="#23262C", jant=("ag", "#D9A441", None, 12), dis="disli", kask=W_, tulum="#E4E7EB", ek=[lambda s: panel(s, .30, -.85, .52), canak, f("on_boru"), telsizler(2), folyo]),
    "bulutsu": dict(tip="hiper", desen=13, b2="#F06AC0", b3="#8AE0FF", isima=.7, jant=("ag", "#D8C8F4", "#F06AC0", 11), ek=[folyo], mal="#F06AC0"),
    "kizil_gezegen": dict(tip="suv", desen=15, b2="#F2E6D8", b3="#23262C", jant=("ag", GRI, "#B8241C", 9), dis="disli", kask=W_, tulum="#E4E7EB", ek=[lambda s: panel(s, .10, -1.10, .46), f("on_boru", h=.24), lambda s: canak(s, .30, -1.28)])},
}
