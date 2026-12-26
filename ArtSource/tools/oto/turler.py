"""17 dünyanın 17 araç türü, her birinden beş araba. Ölçüler eğri olarak verilir; türün kendi kurucusu parçaları bir araya getirir.
Ortak imza (85 arabada aynı): arkada enerjiyle dolan bölmeli ışık yayı, önde üç eğik ışık bıçağı, renkli kabuk altında karbon şasi, ortada oturan sürücü."""
from parca import *
W_, BEY_, KIZ, SAR, TUR = "#F2F4F7", "#E9ECF0", "#D8232A", "#F6C21C", "#F07A1C"

def temel(**k):
    """Ortak ölçüler (alçak, geniş yarış arabası). Her eğri [(z, değer)]."""
    S = dict(r=.345, tw=.30, zf=1.32, zr=-1.30, en=1.04, zon=2.22, zar=-2.14, yer=.115,
        g_w=[(-2.14, .60), (-1.7, .66), (-1.0, .74), (-.2, .74), (.6, .66), (1.3, .56), (1.9, .46), (2.22, .30)],
        g_s=[(-2.14, .74), (-1.5, .78), (-.7, .72), (.2, .66), (.9, .60), (1.5, .50), (2.0, .38), (2.22, .31)],
        g_c=[(-2.14, .83), (-1.5, .90), (-.9, .92), (-.2, .86), (.5, .78), (1.0, .69), (1.6, .56), (2.05, .43), (2.22, .36)],
        g_b=[(-2.14, .42), (-1.8, .30), (-1.2, .16), (1.4, .14), (2.0, .18), (2.22, .22)], g_kx=.60,
        o_z=(.46, 2.10), o_ust=[(.46, .48), (.70, .63), (1.0, .765), (1.32, .815), (1.62, .775), (1.9, .62), (2.10, .44)],
        o_xo=[(.46, .90), (.8, .985), (1.32, 1.04), (1.7, 1.02), (1.95, .93), (2.10, .80)], o_xi=[(.46, .68), (1.0, .60), (1.5, .55), (2.10, .46)],
        o_bol=[(.46, .20), (.95, .22), (1.75, .24), (2.10, .26)], o_alt=[(.46, .15), (2.10, .17)], o_tab=[(.46, .18), (2.10, .18)],
        a_z=(-2.10, .34), a_ust=[(-2.10, .885), (-1.75, .925), (-1.3, .945), (-.9, .90), (-.4, .74), (0, .60), (.34, .49)],
        a_xo=[(-2.10, .985), (-1.7, 1.035), (-1.25, 1.05), (-.7, 1.0), (-.1, .915), (.34, .84)], a_xi=[(-2.10, .60), (-1.3, .60), (-.5, .70), (.34, .72)],
        a_bol=[(-2.10, .60), (-1.75, .52), (-1.0, .68), (-.5, .56), (.34, .30)], a_alt=[(-2.10, .52), (-1.72, .40), (-1.6, .22), (-.9, .16), (.34, .15)], a_tab=[(-2.10, .55), (-1.7, .35), (.34, .2)],
        koltuk=(.44, .02))
    S["kabin"] = dict(z0=1.02, z1=-1.18, zm=.05, w=.60, t0=.30, t1=-.62, tw=.36, y=1.16, tac=.045, kubbe=.45, direk=[(66, 74, B), (128, 140, B)], cam_ust=.88)
    degis(S, **k); return S
def degis(S, **k):
    for a, v in k.items():
        if a == "kabin": S["kabin"] = {**S["kabin"], **v} if v is not None else None
        else: S[a] = v
YK = ("g_s", "g_c", "g_b", "o_ust", "o_bol", "o_alt", "o_tab", "a_ust", "a_bol", "a_alt", "a_tab")
def kaldir(S, h, alt=True):
    """Gövdeyi h kadar yükseltir (büyük teker, uzun süspansiyon)."""
    for q in YK:
        if alt or q not in ("g_b", "o_alt", "a_alt"): S[q] = [(z, y+h) for z, y in S[q]]
    S["yer"] += h if alt else 0; S["koltuk"] = (S["koltuk"][0]+h, S["koltuk"][1]); S["kabin"] and degis(S, kabin=dict(y=S["kabin"]["y"]+h))
def uzat(S, on=0, ar=0):
    """Burnu ve kuyruğu tekerin ötesinde uzatır ya da kısaltır."""
    a, b = S["zon"], S["zar"]; f = lambda z: z+on*(z-1.72)/(a-1.72) if z > 1.72 else z+ar*(-1.70-z)/(-1.70-b)*-1 if z < -1.70 else z
    for q in list(S):
        if q[:2] in ("g_", "o_", "a_") and isinstance(S[q], list): S[q] = [(f(z), v) for z, v in S[q]]
    S["o_z"] = tuple(f(z) for z in S["o_z"]); S["a_z"] = tuple(f(z) for z in S["a_z"]); S["zon"], S["zar"] = f(a), f(b)
def ek(S, q, P):
    """Eğriye yerel ekleme: P = [(z, artış)]."""
    g = egri(P); S[q] = [(z, v+g(z)) for z, v in S[q]]
def hazir(S):
    S.setdefault("tx", S["en"]-.028-S["tw"]/2); C = S["kabin"]
    if C and "yb" not in C: gc = e(S, "g_c"); C["yb"] = lambda z: gc(z)-.035
    return S

def yap(k):
    f, i = BUL[k]; m = f(i); m.key = k
    if m.bilgi.get("kanat", (0, 0, 0, 0))[2] < 25: m.bilgi.pop("kanat", None); hava_freni(m, m.S)
    m.title = AD[k]; m.bitir(); return m
def liste(A):
    out = []
    for a in A: out += [k for k in BUL if DUN[k] == a] if a in set(DUN.values()) else [a]
    return out
def yeni(k, b2="#16181C", b3=W_, desen=0, p=None, **q):
    m = Oto(k, k); p = p or RENK[k]; m.boya = {B: r(p, BOYA), B2: r(b2, DUZ), B3: r(b3, DUZ)}; m.bilgi |= dict(boya=p, b2=b2, b3=b3, desen=desen, **q); return m
def ana(m, S, kask=W_, kask2=None, tulum="#1E2128", kab=True, far=None, imz=None, taban_=None, dif=None, eg=None, **k):
    """Her türde bulunan parçalar: gövde, çamurluklar, kabin, sürücü, taban, difüzör, ön ve arka imza."""
    hazir(S); m.S = S; govde(m, S); camurluk(m, S, True, k.get("o_renk")); camurluk(m, S, False, k.get("a_renk"))
    if S["kabin"] and kab: kabin(m, S)
    surucu(m, S, kask, kask2 or m.bilgi["boya"], tulum); taban(m, S, **(taban_ or {}))
    if dif is not False: difuzor(m, S, **(dif or {}))
    if far is not False: farlar(m, S, **{**dict(z0=S["o_z"][1]-.09, z1=S["o_z"][1]-.40), **(far or {})})
    y = e(S, "a_ust")(S["zar"]+.05)-.165; imza(m, S["zar"]-.02, y, S.get("imza_w", S["en"]-.055), **(imz or {})) if imz is not False else None; S["imza_y"] = y
    if eg is not None: x, dy, rr, st = eg; egzoz(m, x, y+dy, S["zar"]-.03, rr, st)

# ---------------------------------------------------------------- 1 Şehir: geniş gövdeli sokak yarışçısı
def sehir(i):
    k = ["coupe", "hatch", "muscle", "sedan", "wedge"][i]; b2, b3, ds = [("#16181C", "#FFE3BD", 0), ("#F2F4F7", "#0C1530", 11), ("#111317", W_, 4), ("#D8322A", "#20242C", 15), ("#14161A", "#EFFFB0", 10)][i]; m = yeni(k, b2, b3, ds); S = temel()
    if i == 1: uzat(S, -.04, -.16); degis(S, kabin=dict(z1=-1.86, t1=-1.34, zm=-.15, tzm=-.2, y=1.25, tw=.42, p_ar=.62, direk=[(62, 69, B), (104, 110, B), (146, 158, B)])); ek(S, "g_c", [(-2.2, -.10), (-1.2, -.06), (0, 0)])
    if i == 2: degis(S, kabin=dict(z0=.62, z1=-1.42, zm=-.25, t0=-.02, t1=-.92, y=1.13), koltuk=(.42, -.30)); ek(S, "g_c", [(.0, 0), (.9, .07), (1.7, .06), (2.2, .05)]); ek(S, "g_s", [(.0, 0), (.9, .05), (2.2, .05)])
    if i == 3: degis(S, kabin=dict(z0=1.05, z1=-1.52, t0=.36, t1=-.95, y=1.21, tw=.42, zm=-.15, direk=[(58, 65, B), (97, 102, B), (138, 148, B)]))
    if i == 4: uzat(S, .10, .04); degis(S, kabin=dict(z0=1.42, z1=-.86, zm=.40, t0=.62, t1=-.28, y=1.10, tw=.33, direk=[(118, 134, B)]), koltuk=(.41, .32)); ek(S, "g_c", [(.4, -.03), (1.3, -.05), (2.3, -.05)])
    ana(m, S, eg=[(.17, -.20, .062, "cift"), (.13, -.21, .058, "uclu"), (.52, -.20, .062, "cift"), (.44, -.21, .055, "dort"), (0, -.19, .095, "tek")][i])
    bicak(m, [(.92, .27), (.3, .40), (-.45, .64)], [(.92, .05), (.3, .13), (-.45, .10)], [(.92, .97), (.3, .985), (-.45, .985)]); yarik(m, S["o_H"], 1.22, 1.62, 4, (6.4, 9.2), eg=.05)
    if i == 0: kanat(m, S, -1.96, 1.14, .93); yarik(m, S["g_H"], -1.62, -1.22, 4, (9.5, 13))
    if i == 1: kanat(m, S, -1.72, 1.29, .60, .30, B, None, "yok", aktif=True); kepce(m, 1.27, -.1, .26, .07, .5)
    if i == 2: ordek(m, S, h=.15); kepce(m, e(S, "g_c")(1.25), 1.30, .42, .11, .62, B2); egzoz_yan(m, S, .92, .16, .45, 2)
    if i == 3: kanat(m, S, -1.94, 1.10, .84, .28, KRB, B2, "dik", .50)
    if i == 4: yuzgec(m, S, -1.0, -2.10, .30, B, .024, .56, B2); kanat(m, S, -1.98, 1.06, .54, .26, KRB, None, "yok"); yarik(m, S["g_H"], -1.75, -1.0, 6, (8.5, 13))
    teker(m, S, *[("y", "#C9CED6", None, 5), ("kol", W_, KIZ, 7), ("kol", "#8E949C", "#E9ECF0", 5), ("ince", "#D9A441", None, 10), ("bicak", "#2F333B", "#C8F05A", 5)][i]); return m

# ---------------------------------------------------------------- 2 Yarış Pisti: dayanıklılık prototipi (dev yüzgeç, ayrık burun, çift kat kanat)
def pist(i):
    k = ["gt", "turing", "kupa", "prototip", "klasik"][i]; b2, b3, ds = [("#F2F4F7", "#E23A2A", 15), ("#0F55C4", "#E23A2A", 12), ("#17191D", W_, 14), ("#F3E9CF", "#0A2E30", 5), ("#E9DFC4", "#D9A441", 4)][i]; m = yeni(k, b2, b3, ds)
    S = temel(kabin=dict(z0=1.18, z1=-1.05, zm=.25, w=.47, t0=.52, t1=-.42, tw=.27, y=1.10, kubbe=.62, direk=[(112, 122, B)]), koltuk=(.38, .16)); uzat(S, .10, .16); ek(S, "g_w", [(-2.4, -.10), (-1, -.12), (.6, -.14), (1.6, -.16), (2.3, -.06)]); ek(S, "g_c", [(-2.4, -.16), (-1.4, -.12), (-.6, -.06), (.6, -.05), (2.3, -.10)]); ek(S, "g_s", [(-2.4, -.16), (-1.2, -.14), (.6, -.08), (2.3, -.06)])
    ek(S, "o_ust", [(.4, 0), (1.3, .05), (2.1, .06)]); ek(S, "o_xi", [(.4, 0), (2.2, .10)])
    if i == 1: degis(S, kabin=dict(z1=-1.45, t1=-.80, y=1.15, w=.52, tw=.33))
    if i == 2: uzat(S, -.08, -.14); degis(S, kabin=dict(y=1.13, w=.52))
    if i == 4: degis(S, kabin=dict(z0=.80, z1=-.95, zm=-.02, t0=.22, t1=-.40, y=1.07), koltuk=(.38, -.08)); ek(S, "a_ust", [(-2.3, -.10), (-1.3, 0), (0, 0)])
    ana(m, S, eg=[(.12, -.19, .06, "cift"), (.42, -.19, .055, "cift"), (0, -.18, .085, "tek"), (.14, -.19, .055, "cift"), (.42, -.18, .05, "dort")][i], dif=dict(w=.70, n=8, boy=.78, cik=.34)); za = S["zar"]
    y0 = S["tepe"]-.05
    if i != 4: yuzgec(m, S, -.35, za+.02, [.42, .36, .34, .46, 0][i], B, .020, 0, B2, kes=.62)
    kanat(m, S, za+.20, [1.16, 1.12, 1.18, 1.18, 1.02][i], .98, .30, KRB, B, "dik", .60, cift=i != 4, uc_h=.30); cikinti(m, S, [(.30, .93, 1.05, 1.98, .22, 0), (.42, .97, 1.06, 1.86, .18, 0)])
    m.box(2*S["en"]-.2, .03, .24, KRB, 0, .235, S["zon"]-.14, .01); yarik(m, S["o_H"], 1.12, 1.62, 5, (6.3, 9.4)); yarik(m, S["g_H"], za+.25, -1.05, 7, (8.6, 12.4)); lambalar(m, [(-.80, .30, S["zon"]-.20), (.80, .30, S["zon"]-.20)][:0], .05)
    if i == 4: iki(m, lambda m: m.lathe([(0, .16), (-.55, .10), (-.80, .02)], [B, B], .24, .80, -.62, 12, "z"))
    teker(m, S, *[("ince", W_, "#E23A2A", 12), ("turbo", "#D9DEE5", "#0F55C4", 16), ("y", "#17191D", "#F2B40E", 6), ("disk", "#1B1D22", "#0B8F8A", 6), ("ince", "#D9C08A", None, 14)][i]); return m

# ---------------------------------------------------------------- 3 Kar: çivili lastikli buz yarışçısı (yüksek ağız, kızak etek, ışık çubuğu)
def kar(i):
    k = ["ralli", "vagon", "kuyruk", "civili", "buz"][i]; b2, b3, ds = [(W_, "#10141B", 1), ("#F2F4F7", "#F07A1C", 6), ("#1C6FA6", "#0E1A2A", 1), ("#17191D", W_, 10), ("#58C8F0", W_, 1)][i]; m = yeni(k, b2, b3, ds)
    S = temel(r=.375, tw=.24, kabin=dict(y=1.24, w=.62, tw=.42, t1=-.80, kubbe=.35, direk=[(60, 67, B), (108, 114, B), (140, 150, B)])); uzat(S, -.12, -.10); kaldir(S, .11)
    if i == 1: degis(S, kabin=dict(z1=-1.92, t1=-1.52, zm=-.3, y=1.42, tw=.46, p_ar=.6))
    if i == 2: degis(S, kabin=dict(z1=-1.80, t1=-.55, y=1.38, direk=[(62, 70, B), (112, 124, B)]))
    if i == 3: uzat(S, -.02, -.10); degis(S, kabin=dict(z1=-1.75, t1=-1.22, y=1.44, tw=.47, p_ar=.6))
    if i == 4: degis(S, kabin=dict(z0=1.35, z1=-.95, zm=.35, t0=.60, t1=-.30, y=1.30, direk=[(116, 132, B)]), koltuk=(.53, .26))
    ana(m, S, kask="#F07A1C", eg=[(.44, -.20, .06, "cift"), (.44, -.21, .05, "cift"), (0, -.20, .08, "tek"), (.40, -.20, .055, "dort"), (.15, -.20, .055, "cift")][i], taban_=dict(agiz=.05), dif=dict(w=.55, n=5, cik=.26)); y = S["tepe"]
    koruma(m, S, S["zon"]+.02, .66, r("#C9D3DC", METAL), .14); iki(m, lambda m: m.yuzey([[(1.03+dx, yy, z) for dx, yy in ((-.10, .20+q), (0, .17+q), (.035, .19+q), (.03, .23+q), (-.10, .25+q))] for z, q in ((.86, .12), (.74, .02), (.4, 0), (-.5, 0), (-.80, .03), (-.90, .13))], r("#D5DEE6", METAL), ters=True))      # kızak etek
    kepce(m, y-.02, -.05, .30, .13, .55, B2); cubuk_far(m, e(S, "g_c")(1.55)+.10, 1.62, .78, 6, .075); paclik(m, S, b2 and B2, h=.24)
    if i in (0, 1, 3): kanat(m, S, S["zar"]+.18, [1.36, 1.50, 0, 1.52][i], .84, .30, B2, B, "dik" if i == 0 else "yok", .46, uc_h=.2)
    if i == 1: lambalar(m, [(q*.24, y+.12, .10) for q in (-1.5, -.5, .5, 1.5)], .085); boru(m, [(-.44, y+.02, .06), (.44, y+.02, .06)], .018)
    if i in (1, 3): iki(m, lambda m: boru(m, [(.30, y-.05, S["zar"]+.52), (.30, y+.05, S["zar"]+.34), (.30, [0, 1.49, 0, 1.51][i], S["zar"]+.20)], .020, KRB))
    if i == 2: ordek(m, S, h=.17, col=B2)
    if i == 4: yuzgec(m, S, -.9, S["zar"]+.02, .34, B2, .024, .60); kanat(m, S, S["zar"]+.18, 1.30, .60, .28, KRB, None, "yok")
    if i not in (1, 3): m.bilgi.setdefault("kanat", [1, -2, 20, .02])
    iki(m, lambda m: cekme(m, .40, .36, S["zon"]-.02)); teker(m, S, *[("ince", W_, None, 9), ("disk", "#F07A1C", W_, 5), ("kol", "#1C6FA6", W_, 6), ("ince", "#17191D", "#F0A810", 8), ("turbo", "#A9DDF2", None, 14)][i], dis="civi"); return m

# ---------------------------------------------------------------- 4 Çöl: uzun süspansiyonlu çöl akıncısı (açık arka, iki yedek teker)
def col(i):
    k = ["akin", "kamyonet", "vaha", "karavan_yarisi", "ruzgar"][i]; b2, b3, ds = [("#F3E3BE", "#E8622A", 2), ("#F6D9A0", "#1E1A18", 5), ("#1B1D22", "#D8322A", 12), ("#0A7F88", "#E8622A", 2), ("#E8A23A", "#F3E3BE", 12)][i]; m = yeni(k, b2, b3, ds)
    S = temel(r=.42, tw=.31, kemer=.12, zf=1.38, zr=-1.34, dudak=.02, kabin=dict(z0=1.10, z1=-.95, zm=.15, w=.62, t0=.46, t1=-.60, tw=.44, y=1.26, kubbe=.30, p_ar=.55, direk=[(58, 66, B), (116, 180, KRB)]), koltuk=(.44, .06)); uzat(S, -.16, -.22); kaldir(S, .24); S["yer"] = .33
    S["o_xo"] = [(z-.0, x) for z, x in S["o_xo"]]; ek(S, "o_ust", [(.4, .05), (1.4, .10), (2.0, .10)]); ek(S, "a_ust", [(-2.0, .03), (-1.3, .07), (.3, 0)])
    if i == 1: degis(S, kabin=dict(z0=1.12, z1=-.35, t1=-.18, zm=.35, y=1.52, direk=[(58, 66, B), (120, 180, B)])); ek(S, "g_c", [(-2, .0), (-.6, -.02), (0, 0)])
    if i == 2: degis(S, kabin=dict(z0=1.0, z1=-.90, kubbe=.75, y=1.50, tw=.36)); ek(S, "g_c", [(.4, 0), (1.2, -.08), (2, -.14)])
    if i == 3: degis(S, kabin=dict(z1=-1.60, t1=-1.30, zm=-.1, y=1.56, tw=.48, direk=[(58, 65, B), (98, 104, B), (138, 180, KRB)]))
    if i == 4: degis(S, kabin=dict(z0=1.45, z1=-.85, zm=.42, t0=.74, t1=-.30, y=1.42, tw=.40), koltuk=(.66, .30))
    ana(m, S, kask="#F3E3BE", taban_=dict(etek=False, agiz=0), dif=False, eg=[(.30, -.18, .06, "cift"), (.45, -.16, .06, "cift"), (0, -.16, .08, "tek"), (.45, -.17, .06, "cift"), (.12, -.17, .06, "cift")][i]); y = S["tepe"]; za = S["zar"]; gc = e(S, "g_c")
    koruma(m, S, S["zon"]+.02, .62, r("#B9BEC4", METAL), .30); iki(m, lambda m: [yay(m, (.60, .46, z), (.50, .98, z-.10 if z > 0 else z+.12), .062) for z in (S["zf"], S["zr"])]); iki(m, lambda m: [boru(m, [(.30, .34, z+d), (.78, .42, z)], .026) for z in (S["zf"], S["zr"]) for d in (.26, -.26)])
    iki(m, lambda m: boru(m, [(.86, .30, .86), (.95, .27, .70), (.95, .27, -.66), (.86, .30, -.84)], .036, KRB)); paclik(m, S, B2, h=.34); kepce(m, y-.03, -.10, .40, .17, .66, B)
    if i in (0, 4): [yedek(m, q*.36, gc(-1.35)+.17, -1.30, .39, .25, rx=16, rz=-q*10, jant="#8E949C") for q in (-1, 1)]; iki(m, lambda m: boru(m, [(.60, gc(-.8), -.72), (.62, gc(-1.3)+.36, -1.12), (.58, gc(-1.8)+.28, -1.72), (.56, gc(-1.95), -1.92)], .026)); boru(m, [(-.60, gc(-1.3)+.36, -1.12), (.60, gc(-1.3)+.36, -1.12)], .024)
    if i == 1: yedek(m, 0, gc(-1.0)+.14, -.92, .40, .26, rx=8); iki(m, lambda m: boru(m, [(.50, 1.50, -.10), (.58, 1.44, -.70), (.62, gc(-1.8)+.05, -1.74)], .03)); boru(m, [(-.58, 1.44, -.70), (.58, 1.44, -.70)], .026)
    if i == 2: motor(m, gc(-1.35)+.10, -1.36, 3, .50, .30, r("#D8322A", DUZ)); boru(m, [(-.62, gc(-1.8)+.02, -1.86), (-.60, gc(-1.8)+.34, -1.78), (.60, gc(-1.8)+.34, -1.78), (.62, gc(-1.8)+.02, -1.86)], .028)
    if i == 3: [yedek(m, 0, y+.13, -.62, .39, .24)]; iki(m, lambda m: boru(m, [(.42, y+.05, .20), (.42, y+.05, -1.10)], .02))
    lambalar(m, {0: [(-.27, gc(1.5)+.12, 1.58), (.27, gc(1.5)+.12, 1.58)], 1: [(q*.21, y+.13, .30) for q in (-1.5, -.5, .5, 1.5)], 2: [(q*.30, gc(1.4)+.13, 1.52) for q in (-1, 0, 1)], 3: [(-.48, gc(1.5)+.10, 1.60), (.48, gc(1.5)+.10, 1.60)], 4: []}[i], .095)
    if i == 4: cubuk_far(m, gc(1.5)+.08, 1.60, .84, 7)
    kanat(m, S, za+.26, gc(za+.3)+[.36, .30, .44, .30, .40][i], .80, .28, KRB, B2, "dik", .44) if i in (3, 4) else m.bilgi.setdefault("kanat", [1, -2, 0, 0]); [telsiz(m, q*.40, y-.02, -.45, .46) for q in (-1, 1)]; iki(m, lambda m: cekme(m, .36, .44, S["zon"]-.04))
    teker(m, S, "delik", *[("#17191D", "#0A8F98", 7), ("#D9DEE5", "#D23A1E", 6), ("#F2F4F7", "#D8322A", 7), ("#A88A4A", None, 6), ("#E8A23A", None, 8)][i], dis="disli"); return m

# ---------------------------------------------------------------- 5 Orman: köşeli çamurluklu ralli arabası (dört projektör, iki katlı kanat)
def orman(i):
    k = ["orman_kurdu", "gecko", "ayi", "kizil_geyik", "simsek"][i]; b2, b3, ds = [("#0F3D2E", W_, 0), ("#1C7A46", "#C8332B", 14), ("#EFE4CE", "#F6C21C", 2), (W_, "#E8622A", 6), ("#B7E03C", W_, 12)][i]; m = yeni(k, b2, b3, ds)
    S = temel(r=.375, tw=.27, dudak=.045, kabin=dict(z0=.92, z1=-1.78, zm=-.15, w=.66, t0=.28, t1=-1.28, tw=.48, y=1.36, tac=.03, kubbe=.22, px=.5, p_ar=.5, direk=[(56, 63, B), (100, 107, B), (140, 150, B)])); uzat(S, -.20, -.18); kaldir(S, .10)
    S["o_ust"] = [(.46, .60), (.66, .80), (.95, .925), (1.32, .945), (1.66, .92), (1.88, .82), (S["o_z"][1], .60)]; S["a_ust"] = [(S["a_z"][0], .98), (-1.7, 1.045), (-1.3, 1.065), (-.92, 1.03), (-.62, .86), (-.2, .72), (.34, .60)]; S["o_egim"] = .02; S["a_egim"] = .02; ek(S, "g_c", [(-2, .02), (0, 0), (1, .10), (1.7, .20), (2.1, .22)]); ek(S, "g_s", [(-2, .02), (0, 0), (1, .08), (1.7, .20), (2.1, .22)])
    if i == 0: degis(S, kabin=dict(z1=-1.60, t1=-.88, direk=[(56, 63, B), (106, 122, B)]))
    if i == 2: kaldir(S, .06); degis(S, kabin=dict(y=1.50)); S["r"] = .41
    if i == 3: degis(S, kabin=dict(z0=.62, z1=-1.62, t0=.02, t1=-.90, zm=-.35, y=1.32, direk=[(58, 65, B), (112, 126, B)]), koltuk=(.52, -.24))
    if i == 4: degis(S, kabin=dict(z0=1.22, z1=-1.0, t0=.50, t1=-.48, zm=.25, y=1.30, direk=[(60, 68, B), (120, 138, B)]), koltuk=(.52, .16))
    ana(m, S, kask="#F4B81E", eg=[(.46, -.20, .065, "tek" if 0 else "cift"), (.42, -.22, .06, "cift"), (0, -.20, .09, "tek"), (.42, -.2, .05, "dort"), (.14, -.2, .06, "cift")][i], dif=dict(w=.58, n=5, cik=.25), taban_=dict(agiz=.03)); y = S["tepe"]; za = S["zar"]; gc = e(S, "g_c")
    lambalar(m, [(q*.215, gc(1.62)+.095, 1.66-.05*abs(q)) for q in (-1.5, -.5, .5, 1.5)], .098); koruma(m, S, S["zon"]+.02, .64, r("#AEB6BD", METAL), .14); paclik(m, S, B2, h=.30); kepce(m, y-.03, -.02, .30, .12, .50, B)
    if i in (0, 4): kanat(m, S, za+.16, 1.50 if i == 0 else 1.44, .88, .34, B2, B, "dik", .46, cift=True, uc_h=.30)
    if i in (1, 2): kanat(m, S, za+.24, y+.02, .62, .32, B2, B2, "yok", cift=i == 1, uc_h=.18)
    if i == 3: ordek(m, S, h=.16, col=B2)
    if i == 2: yedek(m, 0, y+.12, -.70, .37, .22); iki(m, lambda m: boru(m, [(.46, y+.03, .15), (.46, y+.03, -1.15)], .02)); boru(m, [(-.60, .42, S["zon"]+.03), (-.60, .70, S["zon"]+.02), (.60, .70, S["zon"]+.02), (.60, .42, S["zon"]+.03)], .032)
    iki(m, lambda m: cekme(m, .42, .34, S["zon"]-.02)); yarik(m, S["g_H"], 1.05, 1.35, 3, (9.4, 13)); telsiz(m, .30, y-.01, -.75, .36)
    teker(m, S, *[("kol", W_, None, 8), ("ince", "#D9A21E", None, 6), ("delik", "#2A2D33", "#E9E2D0", 7), ("ince", W_, None, 10), ("turbo", "#B7E03C", None, 12)][i], dis="disli" if i == 2 else "yol"); return m

# ---------------------------------------------------------------- 6 Sahil: üstü açık kıyı yarışçısı (çift kambur, tik güverte, krom)
def onluk(m, S, h=.20, aci=74, geri=.55, col="#9FD6E6"):
    C = S["kabin"]; T_ = [math.radians(aci*(i/12-0)) for i in range(13)]; cam = r(col, CAM); G = []
    for t in T_: x, z = taban_nokta(C, t); y = C["yb"](z); hh = h*(1-(t/T_[-1])**3*.75); G.append([(x, y-.02, z), (x*.97, y+hh*.5, z-hh*geri*.5*math.cos(t)), (x*.93, y+hh, z-hh*geri*math.cos(t))])
    def f(m):
        with m.part("cam"): m.yuzey(G, cam, ters=True)
        m.tube([g[-1] for g in G], .011, MTL, 5)
    iki(m, f)
def sahil(i):
    k = ["mercan", "dalga", "sorfcu", "kumsal", "marina"][i]; b2, b3, ds = [("#FFE9D2", "#1B9AA8", 6), ("#1E8FC8", "#0E3A5C", 6), ("#C8572E", "#1B9AA8", 5), ("#FFF1D6", "#F0624A", 6), ("#E9DFC4", "#D9A441", 15)][i]; m = yeni(k, b2, b3, ds); TIK = r("#A8683A", DUZ)
    S = temel(kabin=dict(z0=.86, z1=-.62, zm=.05, w=.56, t0=.3, t1=-.3, tw=.3, y=1.0), koltuk=(.40, -.02), oyuk=.34); uzat(S, .02, .12); ek(S, "g_c", [(-2.3, -.06), (-1.2, -.06), (-.4, -.04), (.6, -.02), (2.2, 0)]); ek(S, "a_ust", [(-2.3, -.05), (-1.3, 0), (0, .06), (.34, .10)]); S["a_bol"] = [(z, y-.10) for z, y in S["a_bol"]]
    if i == 2: ek(S, "g_c", [(-2.3, .05), (-1, .02), (0, 0)])
    if i == 3: S["r"] = .40; kaldir(S, .13); uzat(S, -.16, -.22); S["tw"] = .29
    if i == 4: uzat(S, .06, .10); degis(S, kabin=dict(z0=.62, z1=-.86, zm=-.18), koltuk=(.40, -.26))
    ana(m, S, kab=False, kask=[W_, "#0E3A5C", SAR, "#F0624A", "#1F3F6A"][i], tulum="#E9E2D0", eg=[(.46, -.19, .055, "dort"), (.15, -.19, .06, "cift"), (.44, -.19, .06, "cift"), (0, -.2, .08, "tek"), (.44, -.19, .06, "cift")][i], dif=dict(w=.60, n=5)); gc = e(S, "g_c"); C = S["kabin"]; zb = C["z1"]; h0 = S["koltuk"][0]+.86
    onluk(m, S, .24 if i != 3 else .30); m.tube([(taban_nokta(C, t)[0]*1.0, C["yb"](taban_nokta(C, t)[1])+.012, taban_nokta(C, t)[1]) for t in np.linspace(math.radians(74), math.pi, 14)]+[(-taban_nokta(C, t)[0], C["yb"](taban_nokta(C, t)[1])+.012, taban_nokta(C, t)[1]) for t in np.linspace(math.pi, math.radians(74), 14)][1:], .016, MTL, 6)
    def kambur(m, x, g, L, H): G = [[(x+g*(1-t**2.2*.85)*math.sin(a), gc(zb+.05-L*t)-.05+(H*(1-t**1.7)+.05)*math.cos(a), zb+.05-L*t) for a in np.linspace(-math.pi/2, math.pi/2, 11)][::-1] for t in np.linspace(0, 1, 10)]; m.yuzey(G, lambda a, b_: B2 if b_ in (4, 5) and i in (0, 4) else B, ters=False, kapak=(KRB, None))
    if i in (0, 1, 4): [kambur(m, q*.27, .19, 1.15, h0-gc(zb)-.04) for q in (-1, 1)]
    if i == 1: yuzgec(m, S, -.75, S["zar"]+.02, .30, B2, .022)
    if i in (0, 2, 3, 4): yama(m, S["g_H"], [(-.80 if i in (2, 3) else -1.75, 9.6), (S["zar"]+.10, 9.6), (S["zar"]+.10, 13), (-.80 if i in (2, 3) else -1.75, 13)], TIK, .006, 6, 3); [yama(m, S["g_H"], [(-.80 if i in (2, 3) else -1.75, 9.9+q*.75), (S["zar"]+.10, 9.9+q*.75), (S["zar"]+.10, 9.98+q*.75), (-.80 if i in (2, 3) else -1.75, 9.98+q*.75)], r("#EFE3C4", DUZ), .009, 6, 1) for q in range(4)]
    if i in (2, 3): boru(m, [(-.46, gc(-.7)-.02, -.62), (-.44, h0+.04, -.72), (-.30, h0+.13, -.75), (.30, h0+.13, -.75), (.44, h0+.04, -.72), (.46, gc(-.7)-.02, -.62)], .030, MTL if i == 2 else r("#F0624A", DUZ), 8)
    if i == 2:      # sörf tahtası
        with m.puruz(60): iki(m, lambda m: m.yuzey([[(w*q, h0+.17+.02*(1-q*q)+.16*max(0, t-.75)**1.4*4, .50-2.1*(1-t)) for q in (0, .5, .85, 1)] for t, w in [(t, .26*math.sin(math.pi*min(.97, max(.05, t))**.8)+.004) for t in np.linspace(0, 1, 15)]], lambda a, b_: B3 if b_ == 0 else r("#F6EBD2", DUZ), ters=True)); iki(m, lambda m: m.yuzey([[(w*q, h0+.145+.16*max(0, t-.75)**1.4*4, .50-2.1*(1-t)) for q in (0, .6, 1)] for t, w in [(t, .26*math.sin(math.pi*min(.97, max(.05, t))**.8)+.004) for t in np.linspace(0, 1, 15)]], r("#F6EBD2", DUZ)))
        boru(m, [(-.40, h0+.13, .38), (.40, h0+.13, .38)], .02, MTL); iki(m, lambda m: boru(m, [(.56, gc(.6), .72), (.40, h0+.13, .38)], .02, MTL))
    if i == 3: yedek(m, 0, gc(-1.3)+.13, -1.30, .36, .22, rx=12, jant=W_)
    ordek(m, S, h=[.09, .06, .07, .06, .11][i], col=B); iki(m, lambda m: m.tube([(1.045, .30, .84), (1.04, .30, 0), (1.045, .30, -.80)], .013, MTL, 5)); ayna(m, S, .70, .72, gc(.7)+.18, B)
    teker(m, S, *[("ince", "#E9ECF0", None, 16), ("bicak", W_, "#1E8FC8", 5), ("kol", "#EFE3C4", MTL and "#C9CED6", 8), ("delik", W_, "#F0624A", 6), ("ince", "#D9C08A", "#E9ECF0", 18)][i], yazi="#E9E2D0" if i in (2, 4) else None, dis="disli" if i == 3 else "yol"); return m

ISI = lambda c: r(c, ISIK)
def onkanat(m, S, z, y=.30, w=1.0, c=.34, col=KRB, uc=B2, h=.20, cift=True):
    """Burnun önünde duran kanat (tırmanış arabası)."""
    kanat_dilim(m, z, y, w, c, col, aci=-5)
    if cift: kanat_dilim(m, z-c*.42, y+.085, w, c*.46, uc, aci=-24)
    iki(m, lambda m: (m.prism([(z+c*.62, y-.06), (z-c*.75, y-.05), (z-c*.80, y+h), (z+c*.15, y+h*.8)], .016, uc, "x", w-.004, .003), m.prism([(z+c*.2, y+.03), (z-c*.5, y+.03), (z-c*1.3, y+.12), (z-c*1.0, y+.16)], .02, KRB, "x", .34, .003)))

# ---------------------------------------------------------------- 7 Liman: zaman yarışçısı (açık ara soğutucu, kanatçık merdiveni, dev kanat)
def liman(i):
    k = ["rihtim_kurdu", "vinc", "halat", "mavna", "fener"][i]; b2, b3, ds = [("#14365C", W_, 9), ("#17191D", "#D8322A", 10), ("#1673B8", "#F07A1C", 12), ("#F2E6CC", "#F07A1C", 6), (W_, "#14365C", 5)][i]; m = yeni(k, b2, b3, ds)
    S = temel(dudak=.050, kabin=dict(z0=.88, z1=-1.32, zm=-.12, t0=.24, t1=-.74, y=1.21, tw=.43, w=.63, kubbe=.26, direk=[(57, 64, B), (116, 131, B)])); uzat(S, -.08, -.14); ek(S, "g_c", [(0, 0), (.9, .06), (1.7, .10), (2.2, .10)]); ek(S, "g_s", [(0, 0), (.9, .05), (2.2, .10)]); ek(S, "o_ust", [(.4, .04), (2.1, .05)])
    if i == 1: degis(S, kabin=dict(z0=1.0, z1=-.50, t0=.40, t1=-.30, zm=.2, y=1.32, direk=[(58, 66, B), (116, 180, B)]), koltuk=(.46, .06)); ek(S, "g_c", [(-2, -.02), (-.6, -.05), (0, 0)])
    if i == 2: degis(S, kabin=dict(z0=1.10, z1=-1.05, zm=.18, w=.48, t0=.46, t1=-.42, tw=.28, y=1.12, kubbe=.65, direk=[(110, 121, B)]), koltuk=(.39, .12)); uzat(S, .06, .10)
    if i == 3: degis(S, kabin=dict(z0=1.12, z1=-.34, t0=.52, t1=-.16, zm=.35, y=1.36, tw=.46, direk=[(57, 65, B), (112, 180, B)]), koltuk=(.48, .18)); ek(S, "g_c", [(-2, -.10), (-.7, -.10), (-.3, 0)]); ek(S, "a_ust", [(-2.1, .04), (0, 0)])
    if i == 4: degis(S, kabin=dict(z0=.74, z1=-1.55, zm=-.3, t0=.10, t1=-.85, direk=[(58, 66, B), (124, 136, B)]), koltuk=(.44, -.12))
    ana(m, S, kask=[W_, SAR, "#F07A1C", W_, "#D8232A"][i], taban_=dict(agiz=.20), dif=dict(w=.66, n=7, boy=.70, cik=.32), eg=[(.46, -.20, .065, "cift"), (0, -.2, .09, "tek"), (.14, -.19, .055, "cift"), (.46, -.18, .06, "cift"), (.12, -.2, .055, "uclu")][i]); y = S["tepe"]; za, zo = S["zar"], S["zon"]; gc = e(S, "g_c")
    if i != 2: izgara(m, zo+.01, .40, .74, .17, 6, r("#AEB6BD", METAL), 1)
    cikinti(m, S, [(.34, .90, 1.06, 1.94, .26, 0), (.46, .93, 1.06, 1.84, .22, 0), (.58, .96, 1.06, 1.72, .18, 0)]); yarik(m, S["o_H"], 1.10, 1.60, 5, (6.3, 9.4), eg=.05); yarik(m, S["g_H"], 1.02, 1.46, 4, (8.8, 12.6))
    kanat(m, S, za+.10, [1.50, 1.62, 1.34, 1.40, 1.46][i], 1.0, .38, KRB, B2, "dik", .52, cift=True, uc_h=.30)
    if i == 0: kepce(m, y-.03, -.02, .34, .12, .55, B2); boru(m, [(-.50, .60, -.62), (-.44, 1.14, -.60), (.44, 1.14, -.60), (.50, .60, -.62)], .024, r("#F07A1C", DUZ)); iki(m, lambda m: boru(m, [(.44, 1.13, -.60), (.46, .72, -1.20)], .022, r("#F07A1C", DUZ)))
    if i == 1:       # vinç kolu: kabinden kanada uzanan kafes
        A = lambda t, s: (s*.30, 1.36+.16*t, -.18-1.62*t); U = lambda t: (0, 1.60+.04*t, -.24-1.52*t)
        [boru(m, [A(0, s), A(1, s)], .022, r("#F6B91A", DUZ)) for s in (-1, 1)]; boru(m, [U(0), U(1)], .022, r("#F6B91A", DUZ))
        for t in range(6): a, b = t/6, (t+1)/6; [boru(m, [A(a, s), U((a+b)/2), A(b, s)], .012, KOYU, 5) for s in (-1, 1)]; boru(m, [A(a, -1), A(b, 1)], .010, KOYU, 5)
        iki(m, lambda m: boru(m, [(.30, 1.36, -.18), (.34, gc(-.6), -.62)], .022, r("#F6B91A", DUZ)))
    if i == 2: yuzgec(m, S, -.45, za+.04, .34, B2, .020, 0, B)
    if i == 3: [m.box(1.0, .035, .05, r("#A8683A", DUZ), 0, gc(-.6-j*.19)+.005, -.62-j*.19) for j in range(7)]; iki(m, lambda m: boru(m, [(.56, gc(-.7), -.52), (.56, gc(-.7)+.20, -.60), (.60, gc(-1.8)+.16, -1.84), (.60, gc(-1.8), -1.92)], .022, MTL))
    if i == 4: kepce(m, y-.03, .02, .28, .17, .80, B, geri=.5); m.lathe([(0, .10), (.10, .10), (.13, .07), (.20, .02)], [W_ and r(W_, DUZ), B, B], 0, y+.12, -.36, 12, "y", capcol=B); yuzgec(m, S, -.95, za+.05, .22, B, .02, .50)
    iki(m, lambda m: cekme(m, .52, .30, zo+.02)); ayna(m, S, .66, .86, gc(.66)+.22, B2)
    teker(m, S, *[("y", "#F2F4F7", None, 6), ("kol", "#17191D", "#F6B91A", 5), ("disk", W_, "#1673B8", 6), ("kol", "#C9CED6", "#F2E6CC", 6), ("ince", "#D8232A", W_, 9)][i], yazi="#E9E2D0" if i in (0, 3) else None); return m

# ---------------------------------------------------------------- 8 Dağ: tırmanış canavarı (önde ayrı kanat, arkada üç katlı kule kanat)
def dag(i):
    k = ["zirve", "keci", "viraj_ustasi", "tirmanis", "gecit"][i]; b2, b3, ds = [("#17191D", W_, 0), ("#D8322A", "#17191D", 1), ("#F2F4F7", SAR, 4), ("#1673D8", "#D8322A", 15), ("#E9DFC4", "#E8622A", 4)][i]; m = yeni(k, b2, b3, ds)
    S = temel(r=.36, tw=.32, dudak=.045, kabin=dict(z0=1.02, z1=-1.18, zm=.05, t0=.36, t1=-.62, y=1.22, tw=.42, w=.62, kubbe=.34, direk=[(58, 66, B), (112, 130, B)])); uzat(S, -.22, -.20); ek(S, "o_ust", [(.4, .02), (1.3, .05), (1.9, .06)]); ek(S, "a_ust", [(-2, .02), (-1.3, .05), (.3, .02)])
    if i == 1: degis(S, kabin=dict(z1=-1.70, t1=-1.20, zm=-.15, y=1.34, tw=.45, p_ar=.55, direk=[(58, 65, B), (100, 106, B), (140, 152, B)])); kaldir(S, .03)
    if i == 2: degis(S, kabin=dict(z0=1.02, z1=-1.45, t0=.34, t1=-.86, zm=-.1, y=1.27, tw=.45, direk=[(57, 64, B), (97, 103, B), (136, 147, B)]))
    if i == 3: degis(S, kabin=dict(z0=1.25, z1=-.95, zm=.30, w=.48, t0=.58, t1=-.34, tw=.28, y=1.13, kubbe=.62, direk=[(110, 121, B)]), koltuk=(.39, .20)); ek(S, "g_w", [(-2, -.10), (-.8, -.16), (.6, -.14), (2, -.06)])
    if i == 4: degis(S, kabin=dict(z0=.62, z1=-1.30, zm=-.25, t0=.06, t1=-.66, y=1.17, tw=.38, kubbe=.55, direk=[(60, 67, B), (122, 134, B)]), koltuk=(.42, -.18)); uzat(S, .10, .04); ek(S, "g_c", [(0, 0), (1.0, .06), (2.0, .06)])
    ana(m, S, kask=["#17191D", "#D8322A", SAR, "#1673D8", "#E8622A"][i], taban_=dict(agiz=.04), dif=dict(w=.70, n=7, boy=.74, cik=.34), eg=[(0, -.2, .10, "tek"), (.44, -.21, .06, "cift"), (.15, -.2, .055, "cift"), (.42, -.2, .055, "cift"), (.44, -.2, .05, "dort")][i]); y = S["tepe"]; za, zo = S["zar"], S["zon"]; gc = e(S, "g_c")
    onkanat(m, S, zo+.12, .27, 1.03, .36, KRB, B2, [.24, .18, .20, .28, .12][i], cift=i != 4)
    yk = [1.66, 1.70, 1.62, 1.56, 1.34][i]; kanat(m, S, za+.14, yk, 1.0, .42, KRB, B2, "dik", .50, cift=True, uc_h=[.46, .36, .40, .50, .20][i])
    if i in (0, 2, 3): kanat_dilim(m, za+.12, yk-.26, .97, .26, B if i != 2 else KRB, aci=-14)
    if i in (0, 1): kepce(m, y-.03, .10, .42, .20, .80, B2 if i else B, geri=.35)
    if i == 2: kepce(m, y-.03, .0, .30, .13, .55, B); lambalar(m, [(q*.24, gc(1.5)+.10, 1.52) for q in (-1, 1)], .10)
    if i == 3: yuzgec(m, S, -.40, za+.10, .50, B, .020, 0, B2); kepce(m, y-.04, -.05, .24, .15, .60, B)
    if i == 4: lambalar(m, [(q*.26, gc(1.45)+.11, 1.50) for q in (-1.4, 0, 1.4)], .105); ordek(m, S, h=.10, aktif=False)
    iki(m, lambda m: m.yuzey([[(1.03, .16, z), (1.07, .20, z), (1.07, .34+.06*math.sin((z+.5)*2), z), (1.03, .36, z)] for z in np.linspace(.74, -.74, 9)], KRB, ters=True, kapak=(KRB, KRB))); yarik(m, S["o_H"], 1.06, 1.56, 5, (6.2, 9.4), eg=.04); yarik(m, S["a_H"], -1.62, -1.12, 5, (6.2, 9.4), eg=-.04)
    teker(m, S, *[("ince", "#E5412B", None, 10), ("y", W_, None, 5), ("turbo", "#D9DEE5", None, 15), ("disk", "#17191D", "#1673D8", 7), ("ince", "#D9C08A", "#E9ECF0", 14)][i]); return m

# ---------------------------------------------------------------- 9 Volkan: ısı kalkanlı (üst üste plakalar, aralarından kor görünür)
def volkan(i):
    k = ["magma_yeni", "obsidyen", "kor_avcisi", "kul_firtinasi", "krater"][i]; b2, b3, ds = [("#1A1618", "#FF7A1E", 8), ("#17131C", "#FF5A2A", 8), ("#231A16", "#E8421E", 3), ("#2A2628", "#FF6A1E", 8), ("#1A2224", "#FF8A2A", 8)][i]; kor = ISI(["#FF6A1A", "#FF4A1E", "#FF7A1E", "#FF5A14", "#FF8A2A"][i]); m = yeni(k, b2, b3, ds, isima=[1.0, 1.3, .0, 1.1, 1.0][i])
    S = temel(r=.36, tw=.31, dudak=.05, dudak_renk=r("#2B2524", MAT)); PL = r("#3A3230", MAT)
    if i == 1: degis(S, kabin=dict(z0=.80, z1=-1.50, zm=-.15, t0=.16, t1=-.80, y=1.17, kubbe=.15, direk=[(62, 70, B), (120, 134, B)]), koltuk=(.43, -.06))
    if i == 2: uzat(S, -.10, -.18); degis(S, kabin=dict(z1=-1.74, t1=-1.24, zm=-.15, y=1.30, tw=.44, p_ar=.6, direk=[(60, 67, B), (102, 108, B), (144, 156, B)])); ek(S, "a_ust", [(-2, .05), (0, .02)])
    if i == 3: degis(S, kabin=dict(z0=1.02, z1=-1.50, t0=.34, t1=-.92, y=1.24, tw=.44, direk=[(58, 65, B), (97, 103, B), (137, 148, B)]))
    if i == 4: uzat(S, .08, .14); degis(S, kabin=dict(z0=1.22, z1=-1.0, zm=.28, w=.48, t0=.56, t1=-.38, tw=.28, y=1.11, kubbe=.62, direk=[(112, 124, B)]), koltuk=(.38, .18)); ek(S, "g_w", [(-2.2, -.08), (-.6, -.14), (.8, -.14), (2.2, -.04)])
    ana(m, S, kask=["#1A1618", "#FF5A2A", "#F2B91E", "#C9CCD0", "#17A2A2"][i], taban_=dict(agiz=.10), dif=dict(w=.62, n=5, cik=.28), eg=[(.16, -.20, .085, "cift"), (0, -.20, .11, "tek"), (.44, -.20, .075, "cift"), (.44, -.20, .055, "dort"), (.15, -.2, .06, "uclu")][i]); y = S["tepe"]; za = S["zar"]; gc = e(S, "g_c"); zk = S["kabin"]["z1"]
    pul(m, S["g_H"], za+.10, min(zk-.04, -1.0), [4, 3, 2, 3, 5][i], (8.6, 13), PL, kor); pul(m, S["g_H"], 1.96, max(1.12, S["kabin"]["z0"]+.10), [4, 5, 3, 4, 3][i], (8.6, 13), PL, kor)
    pul(m, S["a_H"], -1.86, -.92, 4, (6.1, 9.6), PL, kor); pul(m, S["o_H"], 1.58, .74, 4, (6.1, 9.6), PL, kor)
    iki(m, lambda m: m.yuzey([[(1.00, .20, z), (1.055, .24, z), (1.055, .40, z), (.99, .46, z)] for z in np.linspace(.78, -.76, 12)], lambda a, b: PL if a % 2 == 0 else r("#4A403C", MAT), ters=True, kapak=(PL, PL)))
    if i == 0: kanat(m, S, za+.20, 1.16, .92, .30, PL, B, "kugu"); kepce(m, y-.03, .0, .34, .14, .65, B2)
    if i == 1: yuzgec(m, S, -1.0, za+.04, .26, B, .03, .58); ordek(m, S, h=.12, col=B2)
    if i == 2: kanat(m, S, za+.30, y+.02, .62, .32, B2, B, "yok"); kepce(m, y-.03, .10, .30, .13, .50, B2)
    if i == 3: kanat(m, S, za+.18, 1.22, .90, .30, PL, B, "dik", .50, uc_h=.24); kepce(m, gc(1.0)-.02, 1.16, .40, .12, .40, B2)
    if i == 4: yuzgec(m, S, -.45, za+.04, .38, B, .022, 0, B2); kanat(m, S, za+.20, 1.14, .96, .30, PL, B, "dik", .58, cift=True, uc_h=.26)
    teker(m, S, *[("bicak", "#2F2A2A", "#FF7A1E", 5), ("kol", "#3A3444", "#FF5A2A", 6), ("delik", "#2B2624", "#F2B91E", 7), ("y", "#2F2B2C", "#E9ECF0", 5), ("disk", "#26302F", "#17A2A2", 6)][i], kaliper="#FF7A1E"); return m

# ---------------------------------------------------------------- 10 Otoyol: rekor kıran akış gövdesi (kapalı arka teker, damla kuyruk)
def otoyol(i):
    k = ["serit_avcisi", "gece_kurdu", "rampa", "uzun_yol", "tam_gaz"][i]; b2, b3, ds = [(W_, "#D8322A", 4), ("#E8322A", "#C9CED6", 0), ("#F6E9CC", "#17191D", 5), ("#F6E9CC", "#F07A1C", 4), ("#D8322A", "#17191D", 15)][i]; m = yeni(k, b2, b3, ds)
    S = temel(r=.345, tw=.27, a_kapali=True, kabin=dict(z0=1.02, z1=-1.35, zm=.15, w=.54, t0=.42, t1=-.42, tw=.32, y=1.12, kubbe=.60, direk=[(66, 72, B), (120, 134, B)]), koltuk=(.40, .10)); uzat(S, .20, .40)
    S["a_xo"] = [(S["a_z"][0], .80), (-2.1, .90), (-1.7, .99), (-1.25, 1.035), (-.7, 1.0), (-.1, .925), (.34, .85)]; S["a_ust"] = [(S["a_z"][0], .72), (-2.0, .80), (-1.5, .88), (-1.1, .89), (-.5, .76), (0, .62), (.34, .50)]; S["a_bol"] = [(S["a_z"][0], .46), (-1.7, .34), (.34, .28)]; S["a_alt"] = [(S["a_z"][0], .34), (-2.0, .22), (-1.6, .15), (.34, .15)]; S["a_xi"] = [(S["a_z"][0], .44), (-1.3, .54), (-.5, .66), (.34, .70)]
    S["g_c"] = [(S["zar"], .68), (-2.0, .78), (-1.4, .86), (-.8, .88), (-.2, .84), (.5, .76), (1.0, .67), (1.7, .53), (2.2, .40), (S["zon"], .32)]; S["g_w"] = [(S["zar"], .46), (-1.7, .58), (-.8, .70), (-.2, .72), (.6, .64), (1.4, .54), (2.0, .44), (S["zon"], .26)]; S["g_s"] = [(S["zar"], .60), (-1.5, .72), (-.6, .70), (.3, .62), (1.0, .56), (1.6, .46), (2.1, .34), (S["zon"], .28)]; S["imza_w"] = .775; S["g_b"] = [(S["zar"], .34), (-2.1, .24), (-1.5, .15), (1.4, .14), (2.0, .18), (S["zon"], .22)]
    if i == 1: degis(S, kabin=dict(z0=1.10, z1=-1.70, t0=.42, t1=-.92, zm=-.05, w=.60, y=1.19, tw=.40, kubbe=.45, direk=[(60, 66, B), (98, 103, B), (138, 150, B)]))
    if i == 2: degis(S, kabin=dict(z0=1.55, z1=-1.0, zm=.50, t0=.80, t1=-.25, y=1.10, direk=[(118, 134, B)]), koltuk=(.40, .42)); ek(S, "g_c", [(1.2, -.02), (2.4, -.04)])
    if i == 3: degis(S, kabin=dict(z0=1.02, z1=-2.15, t0=.38, t1=-1.62, zm=-.2, w=.60, y=1.23, tw=.42, kubbe=.40, direk=[(60, 66, B), (96, 101, B), (128, 133, B), (158, 164, B)]))
    if i == 4: degis(S, kabin=dict(z0=1.05, z1=-1.55, zm=.10, w=.44, t0=.46, t1=-.36, tw=.24, y=1.10, kubbe=.80, direk=[(112, 124, B)]))
    ana(m, S, kask=["#1D6FD1", "#E8322A", "#D9251C", "#F6E9CC", "#D8322A"][i], taban_=dict(agiz=.06), dif=dict(w=.44, n=4, z=S["zar"]+.10, y=.14, boy=.70, cik=.24), eg=[(.15, -.16, .055, "cift"), (.14, -.16, .05, "uclu"), (0, -.16, .09, "tek"), (.32, -.15, .055, "cift"), (0, -.15, .085, "tek")][i]); y = S["tepe"]; za = S["zar"]; gc = e(S, "g_c")
    D = [r(["#E9ECF0", "#C9CED6", "#F6E9CC", "#F07A1C", "#D8322A"][i], METAL)]          # kapalı arka tekerin üstünde aerodinamik kapak çizgisi
    iki(m, lambda m: [m.tube([(e(S, "a_xo")(S["zr"]+.39*math.cos(t))+.004, .345+.39*math.sin(t), S["zr"]+.39*math.cos(t)) for t in np.linspace(math.radians(4), math.radians(176), 15)], .010, SYH, 4)]); iki(m, lambda m: [m.lathe([(0, .012), (.006, .012)], [D[0]], 1.036, .345+.33*math.sin(t), S["zr"]+.33*math.cos(t), 6, "x", capcol=D[0]) for t in np.linspace(math.radians(20), math.radians(160), 5)])
    if i == 0: yuzgec(m, S, -1.0, za+.06, .40, B, .024, 0, B2)
    if i == 1: ordek(m, S, w=.74, h=.10, y=gc(za+.1)-.01); yarik(m, S["g_H"], 1.25, 1.75, 5, (9, 12.6))
    if i == 2: yuzgec(m, S, -.9, za+.03, .30, B, .022, .46, B2); kanat(m, S, za+.12, gc(za)+.32, .45, .26, B2, None, "yok")
    if i == 3: kanat(m, S, za+.44, y-.03, .44, .30, B, None, "yok"); iki(m, lambda m: boru(m, [(.36, y+.03, .20), (.37, y+.04, -1.45)], .012, MTL))
    if i == 4: yuzgec(m, S, -.75, za-.02, .62, B, .026, 0, B2, kes=.5); iki(m, lambda m: m.prism([(-1.7, .56), (-2.35, .56), (-2.42, .62), (-2.1, .62)], .20, B2, "x", .78, .006))
    if i in (0, 4): m.bilgi["kanat"] = [1, -2, 0, 0]
    if i == 1: m.bilgi["kanat"] = [1, -2, 0, 0]
    teker(m, S, "disk", *[(W_, "#1D6FD1", 5), ("#2F333B", "#E8322A", 6), ("#F6E9CC", "#D9251C", 5), ("#C9CED6", "#F07A1C", 8), ("#17191D", "#D8322A", 4)][i]); return m

# ---------------------------------------------------------------- 11 Kanyon: kafes kabinli kaya yarışçısı (boru iskelet, arkada açık motor)
def kanyon(i):
    k = ["ucurum", "cakal", "demiryolu", "yarik", "denge"][i]; b2, b3, ds = [("#E8622A", "#F3E3BE", 2), ("#17191D", "#D8322A", 10), ("#E9CFA0", "#17191D", 9), ("#E8622A", W_, 1), ("#C8462A", "#17191D", 12)][i]; m = yeni(k, b2, b3, ds); BO = [B, r("#17191D", DUZ), r("#E9CFA0", DUZ), r("#E8622A", DUZ), r("#C8462A", DUZ)][i]
    S = temel(r=.405, tw=.31, kemer=.10, zf=1.36, zr=-1.32, dudak=.02, kabin=dict(z0=.92, z1=-.70, zm=.1, w=.60, t0=.3, t1=-.4, tw=.4, y=1.3), koltuk=(.42, -.02), oyuk=.34); uzat(S, -.18, -.24); kaldir(S, .19); S["yer"] = .29
    S["g_c"] = [(S["zar"], .92), (-1.5, .90), (-.9, .92), (-.2, .96), (.5, .97), (1.0, .93), (1.5, .82), (1.85, .66), (S["zon"], .54)]; S["g_w"] = [(z, w*.90) for z, w in S["g_w"]]
    S["o_z"] = (.60, 1.99); S["a_z"] = (S["a_z"][0], -.10); ek(S, "a_ust", [(-2, .02), (-1.3, .06), (-.6, .02), (0, -.04)]); ek(S, "o_ust", [(.4, .06), (1.36, .09), (2, .06)])
    ana(m, S, kab=False, kask=["#0FA3A3", SAR, "#8E2430", "#E8622A", W_][i], tulum=["#E8622A", "#17191D", "#E9CFA0", "#23407A", "#C8462A"][i], taban_=dict(etek=False, agiz=0), dif=False, eg=[(.20, -.16, .065, "cift"), (.44, -.16, .06, "cift"), (0, -.15, .085, "tek"), (.18, -.16, .055, "uclu"), (.40, -.16, .06, "cift")][i], far=dict(z0=1.92, z1=1.62)); za, zo = S["zar"], S["zon"]; gc = e(S, "g_c"); H = 1.60; S["tepe"] = H
    # kafes: ön direk, tavan halkası, arka payandalar
    zt, zb = .34, -.52; iki(m, lambda m: (boru(m, [(.56, gc(.95)-.02, .94), (.50, H-.04, zt), (.50, H, zt-.06), (.50, H, zb), (.52, H-.06, zb-.05), (.58, gc(zb)-.04, zb-.16)], .034, BO, 8), boru(m, [(.50, H-.03, zb), (.54, gc(-1.5)+.02, -1.62)], .028, BO), boru(m, [(.57, gc(.1)+.02, .42), (.52, H-.05, zb+.02)], .024, BO), boru(m, [(.94, .44, .84), (.98, .40, .66), (.98, .40, -.62), (.92, .44, -.80)], .036, BO)))
    [boru(m, [(-.50, h, z), (.50, h, z)], .028, BO) for h, z in ((H-.02, zt-.04), (H-.02, zb), (gc(-1.5)+.03, -1.60))]; boru(m, [(-.50, H-.03, zb), (0, gc(-1.0)+.10, -1.10), (.50, H-.03, zb)], .022, BO); boru(m, [(-.50, H, zt-.06), (.50, H, zb)], .020, BO); boru(m, [(.50, H, zt-.06), (-.50, H, zb)], .020, BO)
    if i in (0, 2, 4): m.box(.94, .022, .66, B if i != 4 else B2, 0, H+.035, (zt+zb)/2-.02, .008)
    onluk(m, S, .20); motor(m, gc(-1.2)+.13, -1.22, 4 if i != 2 else 3, .58, .28, r(["#E8622A", "#D8322A", "#C9A24A", "#C9CED6", "#17191D"][i], DUZ), boynuz=i in (0, 1, 3), h=.13)
    iki(m, lambda m: [yay(m, (.58, .44, z), (.46, .98, z-.10 if z > 0 else z+.12), .060, col=r(["#F2C230", "#D8322A", "#C9A24A", "#E8622A", "#17191D"][i], DUZ)) for z in (S["zf"], S["zr"])]); iki(m, lambda m: [boru(m, [(.28, .36, z+d), (.76, .40, z)], .026) for z in (S["zf"], S["zr"]) for d in (.26, -.26)]); koruma(m, S, zo+.02, .56, r("#AEB6BD", METAL), .28); paclik(m, S, B2, h=.30, arka=True)
    if i == 0: kanat(m, S, za+.24, 1.44, .84, .32, KRB, B2, "dik", .46); lambalar(m, [(q*.20, H+.09, zt-.02) for q in (-1, 1)], .09)
    if i == 1: lambalar(m, [(q*.215, H+.10, zt-.03) for q in (-1.5, -.5, .5, 1.5)], .098); yedek(m, 0, H+.12, -.20, .32, .20)
    if i == 2: [m.box(.05, .34, .05, BO, q*.17, .40, zo+.02-abs(q)*.045, .01) for q in range(-3, 4)]; boru(m, [(-.56, .74, zo-.10), (0, .76, zo+.05), (.56, .74, zo-.10)], .028, BO); lambalar(m, [(0, gc(1.45)+.13, 1.52)], .14)
    if i == 3: kepce(m, H-.02, .10, .36, .16, .60, B); cubuk_far(m, gc(1.45)+.06, 1.55, .80, 6, .07); kanat(m, S, za+.24, 1.34, .80, .30, KRB, B2, "dik", .44)
    if i == 4: yuzgec(m, S, -.95, za+.06, .36, B2, .024, .56); lambalar(m, [(q*.28, gc(1.45)+.10, 1.52) for q in (-1, 1)], .10)
    if i in (1, 2, 4): m.bilgi["kanat"] = [1, -2, 0, 0]
    telsiz(m, .48, H-.02, zb, .30); iki(m, lambda m: cekme(m, .34, .40, zo-.03)); teker(m, S, *[("delik", "#C9CED6", "#0FA3A3", 7), ("kol", "#17191D", "#EDB31C", 6), ("delik", "#C9A24A", None, 8), ("y", W_, "#E8622A", 5), ("ince", "#C8462A", None, 8)][i], dis="disli"); return m

# ---------------------------------------------------------------- 12 Sanayi: çıplak motorlu sokak presi (önde açık motor, geride basık kabin, dik ızgara)
def sanayi(i):
    k = ["pres", "orsu", "kaynak", "vardiya", "turbo_s"][i]; b2, b3, ds = [("#17191D", W_, 10), ("#F07A1C", "#17191D", 9), ("#F2F4F7", SAR, 0), ("#D8322A", "#17191D", 4), ("#F6E9CC", "#17191D", 11)][i]; m = yeni(k, b2, b3, ds); MK = r(["#D8322A", "#F07A1C", "#F2F4F7", "#2A5F9E", "#C9CED6"][i], DUZ)
    S = temel(r=.375, tw=.32, zf=1.42, dudak=.035, kabin=dict(z0=.42, z1=-1.50, zm=-.45, w=.62, t0=.04, t1=-1.0, tw=.44, y=1.22, kubbe=.24, direk=[(56, 64, B), (116, 132, B)]), koltuk=(.44, -.42)); uzat(S, -.10, -.16)
    S["g_w"] = [(S["zar"], .62), (-1.0, .74), (-.2, .74), (.35, .64), (.7, .46), (1.4, .38), (S["zon"], .34)]; S["g_s"] = [(S["zar"], .74), (-.7, .76), (.2, .72), (.5, .66), (1.4, .64), (S["zon"], .62)]; S["g_c"] = [(S["zar"], .84), (-1.4, .92), (-.4, .92), (.3, .86), (.55, .76), (.62, .70), (1.50, .70), (1.62, .84), (S["zon"], .80)]; S["g_z"] = (.55, .62, 1.50, 1.62); S["g_b"] = [(S["zar"], .40), (-1.6, .22), (-1, .16), (1.4, .16), (S["zon"], .20)]; S["g_kx"] = .72
    S["o_z"] = (.86, 2.02); S["o_ust"] = [(.86, .50), (1.04, .72), (1.42, .865), (1.74, .78), (2.02, .52)]; S["o_xo"] = [(.86, .98), (1.42, 1.045), (2.02, .97)]; S["o_xi"] = [(.86, .70), (1.42, .66), (2.02, .70)]; ek(S, "a_ust", [(-2, .04), (-1.3, .06), (0, 0)])
    if i == 0: degis(S, kabin=dict(z1=-1.86, t1=-1.40, y=1.32, zm=-.7, tw=.46, p_ar=.55, direk=[(56, 63, B), (104, 110, B), (146, 158, B)]))
    if i == 2: degis(S, kabin=dict(z0=.52, z1=-1.55, y=1.12, kubbe=.5, t0=.06, t1=-.86, direk=[(64, 72, B), (124, 138, B)]))
    if i == 3: degis(S, kabin=dict(z1=-1.66, t1=-1.18, y=1.30, tw=.46, zm=-.55, direk=[(56, 63, B), (96, 102, B), (138, 150, B)]))
    if i == 4: degis(S, kabin=dict(y=1.18, kubbe=.5, t1=-.86))
    ana(m, S, kask=[SAR, "#F07A1C", "#1673D8", "#D8322A", "#CC2320"][i], taban_=dict(agiz=.02), dif=dict(w=.60, n=5, cik=.28), eg=[(.46, -.20, .07, "cift"), (0, -.2, .11, "tek"), (.15, -.2, .055, "cift"), (.46, -.2, .055, "dort"), (.44, -.2, .075, "cift")][i], far=dict(z0=1.90, z1=1.64)); y = S["tepe"]; za, zo = S["zar"], S["zon"]; gc = e(S, "g_c")
    motor(m, .82, 1.06, 4, .80, .30, MK, boynuz=i in (0, 2, 3), h=[.17, 0, .12, .15, 0][i]); izgara(m, zo+.012, .54, .54, .46, [7, 4, 9, 6, 8][i], r("#C9CED6", METAL), 1); m.box(.62, .035, .05, MTL, 0, .775, zo+.0, .01)
    egzoz_yan(m, S, .60, .60, 1.34, 4, .17, .040, .06); iki(m, lambda m: (m.tube([(.70, .54, 1.22), (.86, .30, .74), (.97, .23, .50), (.99, .22, -.66), (1.02, .24, -.80)], .055, r("#9A7B56", METAL) if i != 3 else MTL, 9), m.box(.012, .06, .80, r("#5A5F66", METAL), 1.045, .20, -.10)))
    iki(m, lambda m: (boru(m, [(.34, .40, 1.42), (.74, .375, 1.42)], .035), boru(m, [(.36, .58, 1.52), (.72, .44, 1.44)], .022, MTL)))
    if i == 1: m.box(.40, .20, .50, r("#C9CED6", METAL), 0, .92, 1.06, .04); kepce(m, 1.10, 1.34, .46, .17, .56, MK, geri=.8); [m.box(.42, .012, .05, KOYU, 0, 1.125, .92+j*.09) for j in range(4)]
    if i == 4: iki(m, lambda m: (m.lathe([(.0, .05), (.10, .11), (.16, .12), (.20, .09)], [MTL, MTL, r("#5A5F66", METAL)], .22, 1.02, 1.36, 14, "z", capcol=SYH), m.tube([(.22, 1.02, 1.36), (.30, 1.02, 1.12), (.24, .92, .86)], .06, r("#9A7B56", METAL), 9)))
    if i == 0: kanat(m, S, za+.34, y+.02, .56, .30, B, None, "yok"); [m.box(.05, .08, .05, MTL, q*.86, .97, -1.3+j*.18, .01) for q in (-1, 1) for j in range(0)]
    if i == 1: ordek(m, S, h=.15); yarik(m, S["g_H"], -1.95, -1.55, 4, (9, 13))
    if i == 2: kanat(m, S, za+.18, 1.24, .92, .32, KRB, B2, "dik", .50, uc_h=.26)
    if i == 3: ordek(m, S, h=.10, col=B2)
    if i == 4: kanat(m, S, za+.20, 1.14, .84, .28, B, None, "kugu", .44)
    if i in (1, 3): m.bilgi["kanat"] = [1, -2, 0, 0]
    teker(m, S, *[("kol", "#17191D", "#DCA010", 5), ("kol", "#8D949C", None, 5), ("ince", W_, None, 12), ("delik", W_, "#D8322A", 6), ("kol", "#D9C08A", "#E9ECF0", 7)][i], yazi="#E9E2D0" if i in (0, 4) else None); return m

# ---------------------------------------------------------------- 13 Metropol: kabini öne kaymış elektrikli kama (tek parça cam kubbe, kapalı jant, ışık kuşağı)
def metropol(i):
    k = ["saganak", "son_metro", "cati_kedisi", "gece_vardiyasi", "cam_kule"][i]; b2, b3, ds = [("#0C2A38", "#A8F0F4", 3), ("#17131F", "#E8C8FF", 9), ("#17191D", W_, 10), ("#E9ECF0", "#58C8F0", 12), ("#1673D8", "#0FA3A8", 13)][i]; isk = ["#7FF4F0", "#C08AFF", "#FFB08A", "#7FD0FF", "#6FE0FF"][i]; m = yeni(k, b2, b3, ds); CT = r("#101A24", CAM)
    S = temel(r=.37, tw=.29, kabin=dict(z0=1.78, z1=-1.55, zm=.42, w=.68, t0=.72, t1=-.72, tw=.42, y=1.22, kubbe=.60, px=.6, tavan=KRB, direk=[(98, 104, B)], cam_ust=.96), koltuk=(.42, .34)); uzat(S, -.12, -.04)
    S["g_c"] = [(S["zar"], .86), (-1.4, .94), (-.8, .90), (0, .82), (.8, .74), (1.4, .64), (1.8, .54), (S["zon"], .42)]; S["g_w"] = [(S["zar"], .62), (-1, .74), (.4, .74), (1.2, .66), (1.8, .54), (S["zon"], .36)]; ek(S, "o_ust", [(.4, .02), (1.3, .02), (2.1, -.04)])
    if i == 1: degis(S, kabin=dict(z1=-1.86, t1=-1.24, y=1.30, tw=.46, zm=.10, p_ar=.55, direk=[(82, 87, B), (122, 128, B)]))
    if i == 2: degis(S, kabin=dict(z1=-1.20, t1=-.42, y=1.25, zm=.45, direk=[(104, 122, B)])); uzat(S, -.02, -.16)
    if i == 3: degis(S, kabin=dict(z1=-1.95, t1=-1.0, y=1.20, zm=.2, direk=[(92, 97, B), (134, 142, B)])); uzat(S, .06, .14)
    if i == 4: degis(S, kabin=dict(z1=-1.70, t1=-.60, y=1.18, kubbe=.85, tavan=CT, cam_ust=1.0, direk=[(112, 116, KRB)]), oyuk=.30)
    ana(m, S, kask=[W_, "#5B2E9A", "#DD3426", "#1F3F7A", "#0FA3A8"][i], taban_=dict(agiz=.08), dif=dict(w=.66, n=9, boy=.66, cik=.26)); y = S["tepe"]; za, zo = S["zar"], S["zon"]; gc = e(S, "g_c"); m.bilgi["egzoz"] = [[q*.40, S["imza_y"]-.18, za-.02, .05] for q in (-1, 1)]; iki(m, lambda m: m.box(.20, .05, .06, SYH, .40, S["imza_y"]-.205, za-.01, .012)); iki(m, lambda m: m.box(.17, .018, .02, ISI(isk), .40, S["imza_y"]-.19, za-.045))
    X = e(S, "o_xo"); A = e(S, "a_xo"); cizgi(m, [(.80, .22, .80), (1.000, .19, .72), (1.002, .19, -.70), (.80, .22, -.80)], ISI(isk), .012); m.tube([(-.62, .33, zo-.13), (-.34, .345, zo+.018), (0, .35, zo+.045), (.34, .345, zo+.018), (.62, .33, zo-.13)], .012, ISI(isk), 5)
    if i == 0: kanat(m, S, za+.18, 1.12, .88, .26, KRB, B, "kugu", .46)
    if i == 1: kanat(m, S, za+.26, y-.01, .56, .28, KRB, None, "yok"); [m.box(.60, .012, .05, B, 0, y-.012, .40-j*.22) for j in range(5)]
    if i == 2: kanat(m, S, za+.14, 1.30, .92, .30, KRB, B, "dik", .48, uc_h=.30); iki(m, lambda m: m.prism([(.10, y-.04), (-.22, y-.04), (-.12, y+.10)], .02, B, "x", .30, .003))
    if i == 3: ordek(m, S, h=.09); yuzgec(m, S, -1.4, za+.02, .16, B2, .02, .60)
    if i == 4: yuzgec(m, S, -1.0, za+.04, .30, CT, .018, .54, B2); kanat(m, S, za+.16, 1.14, .52, .24, KRB, None, "yok")
    m.bilgi.setdefault("kanat", [1, -2, 0, 0]); ayna(m, S, 1.05, .90, gc(1.05)+.22, B); teker(m, S, "disk", *[("#D9F0F2", "#0FA3A8", 5), ("#2A2433", "#C08AFF", 8), ("#17191D", "#DD3426", 5), ("#C9D6E6", "#58C8F0", 9), (W_, "#1673D8", 6)][i]); return m

# ---------------------------------------------------------------- 14 Maden: galeri yarışçısı (kademeli zırhsız koruma borusu, tavan ışık köprüsü, basamaklı çamurluk)
def maden(i):
    k = ["cevher", "kazma", "granit", "ocakbasi", "elmas"][i]; b2, b3, ds = [("#17191D", "#F2B91E", 9), ("#F2B91E", "#17191D", 10), ("#F07A1C", "#17191D", 9), ("#F2E6CC", "#17191D", 5), ("#1673D8", "#F2B91E", 13)][i]; m = yeni(k, b2, b3, ds); BO = r(["#F2B91E", "#17191D", "#F07A1C", "#17191D", "#1673D8"][i], DUZ)
    S = temel(r=.41, tw=.32, kemer=.09, dudak=.06, dudak_renk=r("#2A2C30", MAT), zf=1.34, zr=-1.32, kabin=dict(z0=.96, z1=-1.20, zm=-.05, w=.64, t0=.44, t1=-.74, tw=.50, y=1.50, tac=.02, kubbe=.10, px=.5, p_on=.6, p_ar=.5, direk=[(54, 62, B), (114, 130, B)]), koltuk=(.44, -.02)); uzat(S, -.20, -.22); kaldir(S, .18); S["yer"] = .28
    S["o_ust"] = [(.46, .70), (.72, .92), (.90, 1.02), (1.34, 1.04), (1.72, 1.02), (1.90, .92), (S["o_z"][1], .72)]; S["a_ust"] = [(S["a_z"][0], 1.02), (-1.76, 1.10), (-1.32, 1.12), (-.90, 1.10), (-.64, .92), (-.2, .82), (.34, .72)]; S["o_egim"] = S["a_egim"] = .01; ek(S, "g_c", [(0, 0), (1, .10), (1.7, .22), (2.1, .26)]); ek(S, "g_s", [(0, 0), (1, .10), (1.7, .24), (2.1, .26)])
    if i == 1: degis(S, kabin=dict(z1=-1.66, t1=-1.26, y=1.56, zm=-.2, direk=[(54, 61, B), (100, 107, B), (142, 156, B)]))
    if i == 2: degis(S, kabin=dict(z1=-1.80, t1=-1.50, y=1.58, zm=-.3, direk=[(54, 60, B), (92, 98, B), (124, 130, B), (152, 164, B)]))
    if i == 3: degis(S, kabin=dict(z0=1.0, z1=-.42, t0=.50, t1=-.28, zm=.25, y=1.56, direk=[(54, 62, B), (112, 180, B)]), koltuk=(.44, .06)); ek(S, "g_c", [(-2, -.08), (-.6, -.08), (-.2, 0)])
    if i == 4: degis(S, kabin=dict(z0=1.42, z1=-1.10, zm=.30, t0=.70, t1=-.46, y=1.46, tw=.44, direk=[(114, 132, B)]), koltuk=(.44, .18)); ek(S, "g_c", [(.6, 0), (1.4, -.10), (2.1, -.12)])
    S["koltuk"] = (.62, S["koltuk"][1])
    ana(m, S, kask=["#F2B91E", "#F2B91E", "#F07A1C", W_, "#1673D8"][i], taban_=dict(etek=False, agiz=0), dif=False, eg=[(.46, -.2, .07, "cift"), (.46, -.2, .07, "cift"), (0, -.2, .09, "tek"), (.44, -.18, .06, "dort"), (.16, -.2, .06, "cift")][i], far=dict(z0=S["o_z"][1]-.005, z1=S["o_z"][1]-.20, v=(3.6, 7.6), eg=.0)); y = S["tepe"]; za, zo = S["zar"], S["zon"]; gc = e(S, "g_c")
    koruma(m, S, zo+.02, .66, r("#8E949C", METAL), .24); boru(m, [(-.74, .46, zo-.10), (-.68, .50, zo+.06), (.68, .50, zo+.06), (.74, .46, zo-.10)], .040, BO, 8); boru(m, [(-.40, .50, zo+.06), (-.36, .84, zo+.02), (.36, .84, zo+.02), (.40, .50, zo+.06)], .034, BO, 8)
    iki(m, lambda m: (boru(m, [(.92, .40, .86), (1.00, .36, .70), (1.00, .36, -.66), (.92, .40, -.84)], .042, BO, 8), [m.box(.12, .02, .20, KOYU, .98, .395, z, .004) for z in (.42, .10, -.22)]))
    if i != 3: iki(m, lambda m: boru(m, [(.50, y-.04, .42), (.52, y+.05, .34), (.52, y+.05, -.66), (.50, y-.04, -.76)], .026, BO)); boru(m, [(-.52, y+.05, .34), (.52, y+.05, .34)], .026, BO)
    if i in (0, 1): lambalar(m, [(q*.225, y+.13, .36) for q in (-1.5, -.5, .5, 1.5)], .100)
    if i in (2, 4): cubuk_far(m, y+.05, .44 if i == 2 else .60, .92, 8, .085)
    if i == 3: boru(m, [(-.58, gc(-1.2), -.52), (-.54, y+.10, -.42), (.54, y+.10, -.42), (.58, gc(-1.2), -.52)], .036, BO); iki(m, lambda m: boru(m, [(.54, y+.08, -.43), (.60, gc(-1.7)+.02, -1.72)], .030, BO)); lambalar(m, [(q*.26, y+.20, -.40) for q in (-1.5, -.5, .5, 1.5)], .105); [m.box(1.0, .04, .07, r("#8E949C", METAL), 0, gc(-1.2)+.01, -.66-j*.22, .006) for j in range(6)]
    if i == 0: kanat(m, S, za+.26, 1.42, .82, .32, KRB, B, "dik", .48)
    if i == 1: yedek(m, 0, y+.14, -.42, .38, .24); kanat(m, S, za+.30, y+.0, .60, .28, B, None, "yok")
    if i == 2: ordek(m, S, h=.10, col=B2)
    if i == 4: yuzgec(m, S, -1.0, za+.04, .30, B2, .026, .56); kanat(m, S, za+.20, gc(za+.2)+.34, .56, .28, KRB, None, "yok")
    if i in (2, 3): m.bilgi["kanat"] = [1, -2, 0, 0]
    [m.box(.13, .03, .13, r("#2A2C30", MAT), q*.92, e(S, "o_ust")(z)-.005, z, .008) for q in (-1, 1) for z in (1.12, 1.34, 1.56)]; iki(m, lambda m: cekme(m, .52, .34, zo+.0)); paclik(m, S, r("#2A2C30", MAT), h=.30); teker(m, S, *[("delik", "#F2B91E", None, 6), ("kol", "#17191D", "#F2B91E", 6), ("delik", "#8D99A6", "#F07A1C", 8), ("kol", W_, "#C8261E", 8), ("y", "#C9D6E6", "#1673D8", 5)][i], dis="disli"); return m

# ---------------------------------------------------------------- 15 Yeraltı: kapalı cam kubbe (mağara balığı gövdesi, ikiz yüzgeç, ışıyan sırt hattı)
def yeralti(i):
    k = ["fenerci", "ametist", "sarkit", "obruk", "yeralti_isigi"][i]; b2, b3, ds = [("#1D1512", "#FFC46A", 8), ("#180F28", "#D8A0FF", 1), ("#0A1430", "#6FE0FF", 12), ("#1C0F10", "#FF9A5A", 2), ("#0E3A44", "#5AF0C8", 6)][i]; isk = ["#FFB84A", "#C880FF", "#58D8FF", "#FF7A4A", "#5AF0C8"][i]; m = yeni(k, b2, b3, ds, isima=[.8, .9, .9, .7, .5][i]); IS = ISI(isk)
    S = temel(kabin=dict(z0=1.36, z1=-1.12, zm=.20, w=.62, t0=.30, t1=-.16, tw=.20, y=1.24, tac=.02, kubbe=.95, cam_ust=1.0, tavan=r("#16222E", CAM), kemer=.12, direk=[(96, 100, B)]), koltuk=(.42, .06)); uzat(S, -.02, .04); S["o_egim"] = .09; S["a_egim"] = .09
    if i == 0: degis(S, kabin=dict(z0=1.10, z1=-1.30, zm=0, y=1.30, w=.66, tw=.24)); uzat(S, -.10, -.18)
    if i == 2: degis(S, kabin=dict(z0=1.10, z1=-1.85, zm=-.05, t0=.24, t1=-.60, y=1.26, direk=[(90, 94, B), (128, 132, B)]))
    if i == 3: degis(S, kabin=dict(z0=1.30, z1=-.62, zm=.35, t0=.50, t1=.05, y=1.34, w=.64)); kaldir(S, .08); S["r"] = .385; S["koltuk"] = (.52, .22); ek(S, "g_c", [(-2, .02), (-.8, .06), (0, 0)])
    if i == 4: degis(S, kabin=dict(z0=1.42, z1=-1.35, w=.50, tw=.16, y=1.16, zm=.25), koltuk=(.38, .12)); uzat(S, .08, .10)
    ana(m, S, kask=["#FFB84A", "#6E2FC0", "#1E5FB4", "#C4241E", "#5AF0C8"][i], taban_=dict(agiz=.08), dif=dict(w=.60, n=5, cik=.26), eg=[(.44, -.2, .06, "cift"), (.14, -.2, .055, "uclu"), (0, -.2, .09, "tek"), (.44, -.2, .06, "cift"), (.14, -.2, .055, "cift")][i]); za, zo = S["zar"], S["zon"]; gc = e(S, "g_c")
    U, XI, XO = (e(S, "a_"+q) for q in ("ust", "xi", "xo")); cizgi(m, [(XO(z)-.085, U(z)+.008, z) for z in np.linspace(za+.10, .20, 14)], IS, .013); u, xo = e(S, "o_ust"), e(S, "o_xo"); cizgi(m, [(xo(z)-.085, u(z)+.008, z) for z in np.linspace(.52, S["o_z"][1]-.46, 10)], IS, .013)
    m.lathe([(-.06, .10), (.02, .115), (.03, .09)], [KRB, KRB], 0, gc(1.62)+.03, 1.66, 16, "z", capcol=SYH) if i != 4 else None
    with m.part("lamp_head"): m.lathe([(.02, .085), (.034, .05)], [FAR], 0, gc(1.62)+.03, 1.66, 16, "z", capcol=FAR) if i != 4 else m.box(.7, .02, .02, FAR, 0, .44, zo-.12)
    h = [.30, .44, .26, .34, .40][i]; yuzgec(m, S, -.95, za-.02, h, B, .026, [.58, .52, .60, .56, .50][i], IS); iki(m, lambda m: m.prism([(za+.62, .60), (za+.10, .60), (za-.02, .64), (za+.12, .64)], .13, B2, "x", .98, .006)) if i in (1, 4) else None
    kanat(m, S, za+.12, gc(za+.1)+h*.62, [.56, .50, .58, .54, .48][i], .24, KRB, None, "yok")
    [m.tube([(x, y_, z) for x, y_ in S["g_H"](z)[8:-1]]+[(-x, y_, z) for x, y_ in S["g_H"](z)[8:-1][::-1]], .014, IS, 4) for z in ([-1.42, -1.60, -1.78, -1.96] if i not in (2,) else [-1.95])]
    if i == 3: boru(m, [(-.60, gc(-.8), -.74), (-.50, 1.40, -.64), (.50, 1.40, -.64), (.60, gc(-.8), -.74)], .030, B)
    teker(m, S, *[("bicak", "#2A221E", IS, 6), ("ince", "#241A36", IS, 9), ("turbo", "#1E2A4A", IS, 12), ("kol", "#2A1A1A", IS, 6), ("disk", "#D9ECEC", IS, 7)][i], kaliper=isk); return m

# ---------------------------------------------------------------- 16 Neon: ışık hatlı köşeli karanlık kabuk (kırık yüzeyler, ışıyan jant halkası)
def neon(i):
    k = ["lazer", "gece_yarisi", "uctan_uca", "mor_otesi", "yuksek_gerilim"][i]; p, b2, b3, ds = [("#8E0F4C", "#120A14", "#FF4AA0", 7), ("#141E58", "#0A0D1C", "#4AA8FF", 9), ("#075A62", "#0A1416", "#3AF4E4", 7), ("#3C1480", "#100A1C", "#B06AFF", 0), ("#E4E8EE", "#10131A", "#FFE23A", 7)][i]; m = yeni(k, b2, b3, ds, p=p, isima=[1.5, 1.5, 1.4, 1.5, 1.1][i]); IS = ISI(b3)
    S = temel(r=.36, tw=.30, dudak=.028, dudak_renk=IS, kabin=dict(z0=1.24, z1=-1.24, zm=.10, w=.60, t0=.34, t1=-.52, tw=.34, y=1.10, tac=.015, kubbe=.05, px=.5, direk=[(70, 76, B), (122, 138, B)]), koltuk=(.40, .06)); uzat(S, .04, .02); ek(S, "g_c", [(-2.2, -.04), (-1, -.02), (1.2, -.04), (2.2, -.06)]); S["o_egim"] = S["a_egim"] = .13
    if i == 1: degis(S, kabin=dict(z0=.86, z1=-1.55, zm=-.15, t0=.14, t1=-.80, y=1.13), koltuk=(.41, -.08))
    if i == 2: uzat(S, -.12, -.20); degis(S, kabin=dict(z0=1.05, z1=-1.74, t0=.34, t1=-1.26, zm=-.15, y=1.24, tw=.42, p_ar=.55, direk=[(60, 67, B), (104, 110, B), (146, 158, B)]))
    if i == 3: degis(S, kabin=dict(z0=1.05, z1=-1.56, t0=.32, t1=-.92, zm=-.12, y=1.18, tw=.41, direk=[(60, 67, B), (98, 104, B), (137, 148, B)]))
    if i == 4: uzat(S, .04, .10); degis(S, kabin=dict(z0=1.34, z1=-1.05, zm=.32, w=.48, t0=.58, t1=-.36, tw=.26, y=1.08, direk=[(112, 124, B)]), koltuk=(.38, .18))
    with m.puruz(17): ana(m, S, kask="#10131A", kask2=b3, tulum="#10131A", taban_=dict(agiz=.12), dif=dict(w=.66, n=7, cik=.28), eg=[(.14, -.2, .055, "cift"), (.44, -.2, .06, "cift"), (0, -.2, .09, "tek"), (.44, -.2, .05, "dort"), (.14, -.2, .055, "uclu")][i])
    za, zo = S["zar"], S["zon"]; gc = e(S, "g_c"); y = S["tepe"]
    for q in ("a_", "o_"):
        u, xo = e(S, q+"ust"), e(S, q+"xo"); a, b = S[q+"z"]; cizgi(m, [(xo(z)-.078, u(z)+.006, z) for z in np.linspace(a+(.10 if q == "a_" else .06), b-(.10 if q == "a_" else .46), 12)], IS, .012)
    cizgi(m, [(.80, .20, .84), (1.004, .17, .74), (1.004, .17, -.72), (.80, .20, -.82)], IS, .016); m.tube([(-.84, .25, zo-.33), (-.50, .25, zo-.02), (0, .25, zo+.10), (.50, .25, zo-.02), (.84, .25, zo-.33)], .013, IS, 5)
    if i == 0: kanat(m, S, za+.18, 1.10, .94, .28, KRB, IS, "kugu", uc_h=.20); yarik(m, S["g_H"], -1.95, -1.35, 5, (9, 13), IS, dol=.22)
    if i == 1: yuzgec(m, S, -1.0, za, .30, B, .022, .56, IS); ordek(m, S, h=.10)
    if i == 2: kanat(m, S, za+.28, y+.0, .58, .30, B, IS, "yok", uc_h=.12); kepce(m, y-.03, .02, .28, .10, .50, B2)
    if i == 3: kanat(m, S, za+.16, 1.16, .90, .28, KRB, IS, "dik", .50, uc_h=.24)
    if i == 4: yuzgec(m, S, -.45, za, .42, B2, .020, 0, IS); kanat(m, S, za+.18, 1.12, .96, .28, B2, IS, "dik", .56, cift=False, uc_h=.28)
    teker(m, S, *[("bicak", "#1A1018", IS, 5), ("disk", "#12182E", IS, 6), ("kol", "#0E2022", IS, 6), ("y", "#1A1228", IS, 5), ("disk", "#1A1D24", IS, 8)][i], kaliper=b3); return m

# ---------------------------------------------------------------- 17 Uzay: cam küre kabinli gezgin (örgü teker, güneş paneli, itici halkalar)
def panel(m, H, z0, z1, v, n=4):
    yama(m, H, [(z0, v[0]), (z1, v[0]), (z1, v[1]), (z0, v[1])], r("#C9CED6", METAL), .010, 6, 3); w = (z1-z0)/n; dv = (v[1]-v[0])/2
    for a in range(n): [yama(m, H, [(z0+w*(a+.06), v[0]+dv*(b+.05)), (z0+w*(a+.94), v[0]+dv*(b+.05)), (z0+w*(a+.94), v[0]+dv*(b+.95)), (z0+w*(a+.06), v[0]+dv*(b+.95))], r("#16307A", CAM), .015, 2, 2) for b in range(2)]
def uzay(i):
    k = ["yorunge", "astro_kupa", "gezgin", "bulutsu", "kizil_gezegen"][i]; b2, b3, ds = [("#E8622A", "#17324E", 15), (W_, "#F07A1C", 12), ("#23262C", W_, 9), ("#F06AC0", "#8AE0FF", 13), ("#F2E6D8", "#23262C", 5)][i]; m = yeni(k, b2, b3, ds, isima=.8 if i == 3 else 0); FOL = r("#D9A441", METAL); isk = ["#58D8FF", "#58D8FF", "#FFB84A", "#C880FF", "#FF7A4A"][i]
    S = temel(r=.40, tw=.31, kemer=.07, dudak=.035, dudak_renk=FOL if i in (0, 4) else KRB, kabin=dict(z0=1.42, z1=-.90, zm=.26, w=.66, t0=.40, t1=.12, tw=.18, y=1.46, tac=.02, kubbe=1.0, cam_ust=1.0, tavan=r("#1A2A3A", CAM), kemer=.10, kusak=FOL, direk=[(100, 104, B)]), koltuk=(.42, .12)); uzat(S, -.16, -.16); kaldir(S, .10); S["koltuk"] = (.56, S["koltuk"][1])
    if i == 0: degis(S, kabin=dict(w=.56, y=1.36, z0=1.36, z1=-1.0)); S["koltuk"] = (.50, .12); uzat(S, .10, .10)
    if i == 1: degis(S, kabin=dict(z0=.98, z1=-1.40, zm=-.12, t0=.10, t1=-.30, y=1.42)); S["koltuk"] = (.54, -.18)
    if i == 2: kaldir(S, .08); S["r"] = .42; S["koltuk"] = (.64, .12)
    if i == 3: degis(S, kabin=dict(z0=1.60, z1=-1.10, zm=.36, y=1.36, w=.60, tw=.2)); S["koltuk"] = (.50, .24); uzat(S, .10, .08)
    if i == 4: degis(S, kabin=dict(z0=1.18, z1=-1.84, zm=-.10, t0=.40, t1=-1.0, tw=.34, y=1.48, kubbe=.75, direk=[(76, 80, B), (106, 110, B), (138, 142, B)]))
    ana(m, S, kask=W_, kask2=b2 if i != 2 else "#D89A18", tulum="#E4E7EB", taban_=dict(etek=i in (0, 1, 3), agiz=.04), dif=dict(w=.50, n=4, cik=.24)); za, zo = S["zar"], S["zon"]; gc = e(S, "g_c"); y = S["tepe"]
    yi = gc(-1.8)+[.13, .15, .16, .12, .10][i]; xi = [.30, .32, 0, .34, .40][i]; R = [.17, .18, .22, .15, .14][i]
    if i == 4: yi = S["imza_y"]-.22; xi = .44; R = .11
    itici(m, xi, yi, za+.04, R, B if i != 2 else KOYU, isk); m.bilgi["egzoz"] = [[q, yi, za-.02, R*.6] for q in ((xi, -xi) if xi else (0,))]
    if i != 4: iki(m, lambda m: m.yuzey([[(xi+R*(1.02-.5*t**2)*math.cos(a), yi-.02*t+R*(1.02-.55*t**2)*math.sin(a), za+.24+.70*t) for a in np.linspace(0, 2*math.pi, 17)] for t in np.linspace(0, 1, 5)], B, ters=True, kapak=(None, B))) if xi else m.yuzey([[(R*(1.02-.5*t**2)*math.cos(a), yi-.02*t+R*(1.02-.55*t**2)*math.sin(a), za+.24+.70*t) for a in np.linspace(0, 2*math.pi, 17)] for t in np.linspace(0, 1, 5)], B, ters=True, kapak=(None, B))
    panel(m, S["a_H"], -.90, -1.70, (6.0, 9.4), 4); panel(m, S["o_H"], 1.50, .92, (6.0, 9.4), 3) if i in (2, 4) else None
    iki(m, lambda m: m.yuzey([[(1.0, .24+S["yer"]-.115, z), (1.03, .27+S["yer"]-.115, z), (1.03, .36+S["yer"]-.115, z), (.99, .40+S["yer"]-.115, z)] for z in np.linspace(.76, -.74, 9)], lambda a, b: FOL if a % 2 else r("#E8BC5A", METAL), ters=True, kapak=(FOL, FOL)))
    if i in (0, 3): kanat(m, S, za+.22, gc(-1.8)+[.46, 0, 0, .42, 0][i], .84, .28, KRB if i else B, B2, "dik", .62, uc_h=.22)
    if i in (1, 4): yuzgec(m, S, -1.2, za+.02, .34, B2, .022, .62) if i == 1 else kanat(m, S, za+.30, y-.02, .50, .26, B2, None, "yok")
    if i == 2: m.at; m.lathe([(0, .02), (.24, .02)], [MTL], .50, gc(-1.2), -1.20, 6, "y"); m.lathe([(-.02, .04), (.02, .15), (.07, .21), (.075, .20), (.03, .13), (.0, .03)], [r(W_, DUZ)]*5, .50, gc(-1.2)+.26, -1.20, 16, "y", capcol=MTL); m.tube([(.50, gc(-1.2)+.26, -1.2), (.50, gc(-1.2)+.42, -1.2)], .010, FOL, 5); koruma(m, S, zo+.02, .60, r("#AEB6BD", METAL), .20); lambalar(m, [(q*.26, gc(1.5)+.10, 1.56) for q in (-1, 1)], .10)
    if i in (1, 2): m.bilgi["kanat"] = [1, -2, 0, 0]
    telsiz(m, -.46, gc(-.9), -1.0, .52, .10); teker(m, S, "ag", *[(W_, "#E8622A", 12), ("#C9CED6", "#0F7F8C", 10), ("#D9A441", None, 12), ("#D8C8F4", "#F06AC0", 11), ("#C9CED6", "#B8241C", 9)][i], dis="disli" if i in (2, 4) else "yol"); return m

DUNYA = {"sehir": (sehir, ["coupe", "hatch", "muscle", "sedan", "wedge"]), "pist": (pist, ["gt", "turing", "kupa", "prototip", "klasik"]), "kar": (kar, ["ralli", "vagon", "kuyruk", "civili", "buz"]), "col": (col, ["akin", "kamyonet", "vaha", "karavan_yarisi", "ruzgar"]),
    "orman": (orman, ["orman_kurdu", "gecko", "ayi", "kizil_geyik", "simsek"]), "sahil": (sahil, ["mercan", "dalga", "sorfcu", "kumsal", "marina"]),
    "liman": (liman, ["rihtim_kurdu", "vinc", "halat", "mavna", "fener"]), "dag": (dag, ["zirve", "keci", "viraj_ustasi", "tirmanis", "gecit"]), "volkan": (volkan, ["magma_yeni", "obsidyen", "kor_avcisi", "kul_firtinasi", "krater"]),
    "otoyol": (otoyol, ["serit_avcisi", "gece_kurdu", "rampa", "uzun_yol", "tam_gaz"]), "kanyon": (kanyon, ["ucurum", "cakal", "demiryolu", "yarik", "denge"]), "sanayi": (sanayi, ["pres", "orsu", "kaynak", "vardiya", "turbo_s"]),
    "metropol": (metropol, ["saganak", "son_metro", "cati_kedisi", "gece_vardiyasi", "cam_kule"]), "maden": (maden, ["cevher", "kazma", "granit", "ocakbasi", "elmas"]), "yeralti": (yeralti, ["fenerci", "ametist", "sarkit", "obruk", "yeralti_isigi"]),
    "neon": (neon, ["lazer", "gece_yarisi", "uctan_uca", "mor_otesi", "yuksek_gerilim"]), "uzay": (uzay, ["yorunge", "astro_kupa", "gezgin", "bulutsu", "kizil_gezegen"])}
RENK, AD = {}, {}
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "arabalar.txt"), encoding="utf8"):
    if l.strip(): k_, p_, a_ = l.rstrip("\n").split("|"); RENK[k_], AD[k_] = p_, a_
BUL = {k: (f, i) for f, L in DUNYA.values() for i, k in enumerate(L)}; DUN = {k: d for d, (f, L) in DUNYA.items() for k in L}
