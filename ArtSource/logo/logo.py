"""Apex Brake logo önerileri: kendi harf çizimi (yazı tipi yok), her logo tek SVG.  python logo.py  -> svg/, pano/"""
import math
from pathlib import Path
H = Path(__file__).parent; INK, YEL, Y1, Y2, RED, R1, R2, WHT, NAVY = "#141832", "#FFC928", "#FFE27A", "#F2A900", "#E23C2E", "#FF7462", "#A8201A", "#FFFFFF", "#2B3478"
# büyük harf yüksekliği 100; dış hat + boşluklar (evenodd)
G = {"A": (90, [[(30, 0), (60, 0), (90, 100), (61, 100), (56, 81), (34, 81), (29, 100), (0, 100)], [(45, 28), (51, 60), (39, 60)]]),
     "Λ": (90, [[(30, 0), (60, 0), (90, 100), (61, 100), (45, 36), (29, 100), (0, 100)]]),
     "P": (78, [[(0, 0), (64, 0), (78, 14), (78, 53), (64, 67), (28, 67), (28, 100), (0, 100)], [(28, 24), (50, 24), (50, 43), (28, 43)]]),
     "E": (70, [[(0, 0), (70, 0), (70, 25), (28, 25), (28, 38), (62, 38), (62, 61), (28, 61), (28, 75), (70, 75), (70, 100), (0, 100)]]),
     "X": (92, [[(0, 0), (32, 0), (46, 27), (60, 0), (92, 0), (62, 50), (92, 100), (60, 100), (46, 73), (32, 100), (0, 100), (30, 50)]]),
     "B": (80, [[(0, 0), (64, 0), (77, 13), (77, 40), (69, 49), (80, 60), (80, 86), (66, 100), (0, 100)], [(28, 22), (49, 22), (49, 39), (28, 39)], [(28, 60), (52, 60), (52, 78), (28, 78)]]),
     "R": (82, [[(0, 0), (66, 0), (80, 14), (80, 51), (67, 64), (82, 100), (52, 100), (39, 67), (28, 67), (28, 100), (0, 100)], [(28, 24), (52, 24), (52, 43), (28, 43)]]),
     "K": (86, [[(0, 0), (28, 0), (28, 35), (52, 0), (85, 0), (54, 46), (86, 100), (53, 100), (35, 69), (28, 79), (28, 100), (0, 100)]])}
SK = .2
def pth(polys, f=lambda x, y: (x, y)): return "".join("M" + "L".join("%.1f %.1f" % f(*p) for p in q) + "Z" for q in polys)
def word(s, x, y, h, gap=7, sk=SK, skip=()):
    """[(harf, path, x0, x1)], toplam genişlik"""
    k = h / 100; o = []; cx = x
    for i, c in enumerate(s):
        w, ps = G[c]; o.append((c, pth(ps, lambda a, b: (cx + (a + (100 - b) * sk) * k, y + b * k)) if i not in skip else "", cx, cx + w * k)); cx += (w + gap) * k
        if c in "Λ" or i + 1 < len(s) and s[i + 1] == "A" and c in "P": cx -= 9 * k
    return o, cx - gap * k - x
def P(pts, c, e=""): return f'<path d="{pth([pts])}" fill="{c}"{e}/>'
_n = [0]
def uid(): _n[0] += 1; return f"u{_n[0]}"
def lettering(ws, y, h, c, hi, lo, depth=0, dc=INK, out=0, oc=INK):
    """fasetli yazı: gövde rengi, üst ışık ve alt gölge kırığı, istenirse derinlik ve dış kontur"""
    d = "".join(w[1] for w in ws); i = uid(); x0, x1 = ws[0][2] - 40, ws[-1][3] + h * .3 + 40; o = ""
    if out: o += f'<path d="{d}" transform="translate(0 {depth})" fill="{oc}" stroke="{oc}" stroke-width="{out * 2}" stroke-linejoin="round"/><path d="{d}" fill="{oc}" stroke="{oc}" stroke-width="{out * 2}" stroke-linejoin="round"/>'
    if depth:
        n = max(2, int(depth)); o += "".join(f'<path d="{d}" transform="translate(0 {depth * (j + 1) / n:.2f})" fill="{dc}" fill-rule="evenodd"/>' for j in range(n))
    o += f'<clipPath id="{i}"><path d="{d}" clip-rule="evenodd"/></clipPath><path d="{d}" fill="{c}" fill-rule="evenodd"/><g clip-path="url(#{i})">'
    if hi: o += P([(x0, y), (x1, y), (x1, y + h * .34), (x0, y + h * .5)], hi)
    if lo: o += P([(x0, y + h), (x1, y + h), (x1, y + h * .72), (x0, y + h * .9)], lo)
    return o + "</g>"
def ngon(cx, cy, r, n, a0=0): return [(cx + r * math.sin(math.radians(a0 + i * 360 / n)), cy - r * math.cos(math.radians(a0 + i * 360 / n))) for i in range(n)]
def centred(s, cx, y, h, **k): w = word(s, 0, y, h, **k)[1]; return word(s, cx - (w + h * SK) / 2, y, h, **k)

# ---- işaretler: 200 × 200 kutu. m: renk sözlüğü (tek renkte a=ön, b=arka)
def road_mark(mono=None, asp=None):
    a = mono; T = [(100, 6), (194, 186), (6, 186)]
    # S viraj: perspektifle daralan yol, içeride kırmızı kerb
    cl = [(100, 186, 34), (106, 160, 29), (118, 138, 24), (124, 118, 19.5), (116, 101, 15.5), (102, 88, 12), (94, 76, 9), (95, 64, 6.4), (99, 52, 4)]
    L = [(x - w, y) for x, y, w in cl]; R = [(x + w, y) for x, y, w in cl]; road = L + R[::-1]; i = uid(); o = f'<mask id="{i}"><rect width="200" height="200" fill="#fff"/><path d="{pth([road])}" fill="#000"/></mask>'
    if a: return o + f'<g mask="url(#{i})">{P(T, a)}</g>' + "".join(P([(x - w * .1, y), (x + w * .1, y), (X + W * .1, Y), (X - W * .1, Y)], a) for (x, y, w), (X, Y, W) in list(zip(cl, cl[1:]))[::2])
    o += (P(road, INK)) + f'<g mask="url(#{i})">' + P([(100, 6), (100, 100), (6, 186)], Y1) + P([(100, 6), (194, 186), (100, 100)], Y2) + P([(6, 186), (100, 100), (194, 186)], YEL) + P([(100, 6), (124, 52), (76, 52)], RED) + P([(100, 6), (124, 52), (100, 52)], R2) + "</g>"
    for j, ((x, y, w), (X, Y, W)) in enumerate(zip(cl[2:7], cl[3:8])):   # kerb: virajın iç yüzü
        e, E = w * .42, W * .42; o += P([(x + w, y), (x + w + e, y), (X + W + E, Y), (X + W, Y)], RED if j % 2 == 0 else WHT)
    return o + "".join(P([(x - w * .09, y), (x + w * .09, y), (X + W * .09, Y), (X - W * .09, Y)], WHT) for (x, y, w), (X, Y, W) in list(zip(cl, cl[1:]))[::2])
def disc_mark(mono=None):
    i = uid(); o = f'<mask id="{i}"><rect width="200" height="200" fill="#fff"/>' + "".join(f'<circle cx="{100 + r * math.sin(a):.1f}" cy="{100 - r * math.cos(a):.1f}" r="{q}" fill="#000"/>' for k in range(12) for r, q, a in ((76, 5.4, math.radians(k * 30 + 4)), (62, 4.2, math.radians(k * 30 + 16)))) + f'<circle cx="100" cy="100" r="47" fill="#000"/>'
    cal = lambda r0, r1, a0, a1, n=9: [(100 + r1 * math.sin(math.radians(a0 + (a1 - a0) * k / n)), 100 - r1 * math.cos(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)] + [(100 + r0 * math.sin(math.radians(a1 - (a1 - a0) * k / n)), 100 - r0 * math.cos(math.radians(a1 - (a1 - a0) * k / n))) for k in range(n + 1)]
    o += P(cal(45, 104, 16, 104), "#000") + "</mask>"; c = mono
    A = pth(G["A"][1], lambda a, b: (100 - 36 + a * .72 + (100 - b) * .0 + 3.6, 62 + b * .7)); ring = ngon(100, 100, 94, 24, 7.5)
    o += f'<g mask="url(#{i})">' + (P(ring, c) if c else P(ring, "#C9D0E8") + "".join(P([(100, 100), ring[k], ring[k + 1]], s) for k, s in ((1, "#E9EDF9"), (2, "#F8FAFF"), (3, "#E9EDF9"), (9, "#A3ACCF"), (10, "#97A1C8"), (13, "#E9EDF9"), (14, "#F8FAFF"), (15, "#E3E8F6"), (20, "#A3ACCF"), (21, "#97A1C8")))) + "</g>"
    C = cal(54, 99, 22, 98)
    o += P(C, c or RED) + ("" if c else P(cal(80, 99, 22, 60), R1) + P(cal(54, 66, 60, 98), R2))
    return o + f'<path d="{A}" fill="{c or YEL}" fill-rule="evenodd"/>'
def car_mark(mono=None):
    """arkadan araç: gövdesi A harfi gibi daralan, iki stop lambası yanan"""
    c = mono; B = [(62, 34), (138, 34), (160, 84), (184, 98), (190, 150), (10, 150), (16, 98), (40, 84)]; W = [(70, 46), (130, 46), (145, 82), (55, 82)]; TL = [(22, 102), (68, 110), (62, 128), (20, 124)]; TR = [(200 - x, y) for x, y in TL]; tyre = [(16, 150), (52, 150), (50, 180), (20, 180)]
    if c: i = uid(); return f'<mask id="{i}"><rect width="200" height="200" fill="#fff"/><path d="{pth([W, TL, TR, [(78, 134), (122, 134), (120, 146), (80, 146)]])}" fill="#000"/></mask><g mask="url(#{i})">{P(B, c)}</g>' + P(tyre, c) + P([(200 - x, y) for x, y in tyre], c)
    o = P(tyre, "#0C0F22") + P([(200 - x, y) for x, y in tyre], "#0C0F22") + P(B, YEL) + P([(62, 34), (138, 34), (160, 84), (40, 84)], Y1) + P([(16, 98), (184, 98), (160, 84), (40, 84)], "#FFF0B0") + P([(10, 150), (190, 150), (187, 128), (13, 128)], Y2)
    o += P(W, NAVY) + P([(70, 46), (104, 46), (84, 82), (55, 82)], "#4657B4") + P([(74, 26), (126, 26), (138, 34), (62, 34)], RED) + P([(78, 134), (122, 134), (120, 146), (80, 146)], INK)
    for q in (TL, TR): i = uid(); o += f'<filter id="{i}" x="-60%" y="-120%" width="220%" height="340%"><feGaussianBlur stdDeviation="7"/></filter>' + P(q, "#FF4A38", f' filter="url(#{i})" opacity=".85"') + P(q, RED) + P([q[0], q[1], ((q[1][0] + q[2][0]) / 2, (q[1][1] + q[2][1]) / 2), ((q[0][0] + q[3][0]) / 2, (q[0][1] + q[3][1]) / 2)], "#FFB0A2")
    return o
def press_mark(mono=None):
    c = mono; hx = lambda r, y=0: [(x, v + y) for x, v in ngon(100, 100, r, 6)]; A = lambda y: pth(G["A"][1], lambda a, b: (100 - 40.5 + a * .9, 56 + b * .82 + y))
    if c:
        i = uid(); q = uid(); return f'<mask id="{i}"><rect width="200" height="200" fill="#fff"/><path d="{A(0)}" fill="#000" fill-rule="evenodd"/></mask><g mask="url(#{i})">{P(hx(76), c)}</g><path d="{pth([hx(96), hx(86)])}" fill="{c}" fill-rule="evenodd"/>'
    p = hx(78, -4); m = (100, 96); o = f'<path d="{pth([hx(98), hx(89)])}" fill="{RED}" fill-rule="evenodd" opacity=".55"/>' + P(hx(78, 8), "#7C130F") + P(hx(78), "#7C130F")
    for k, s in enumerate(("#F0503E", "#C92C22", "#A8201A", "#B8261E", "#E23C2E", "#FF7462")): o += P([m, p[k], p[(k + 1) % 6]], s)
    d = A(-4); i = uid(); return o + f'<path d="{A(1)}" fill="#7C130F" fill-rule="evenodd"/><clipPath id="{i}"><path d="{d}" clip-rule="evenodd"/></clipPath><path d="{d}" fill="{WHT}" fill-rule="evenodd"/><g clip-path="url(#{i})">{P([(0, 150), (200, 118), (200, 150)], "#FFD3CC")}</g>'
def chev_mark(mono=None):
    """hızla gelen oklar kırmızı fren duvarında durur; son ok ile duvar B, oklar yan yatmış A"""
    c = mono; o = ""; cv = lambda x, w, k=0: [(x, 24 + k), (x + w, 24 + k), (x + w + 50, 100), (x + w, 176 - k), (x, 176 - k), (x + 50, 100)]
    for x, w, k, col, lo in ((2, 13, 0, "#5C6CC8", "#4353A8"), (32, 21, 0, YEL, Y2), (70, 32, 0, Y1, YEL)):
        q = cv(x, w, k); o += P(q, c or col) + ("" if c else P([(x + 50, 100), (x + w + 50, 100), (x + w, 176), (x, 176)], lo))
    return o + P([(166, 24), (196, 24), (196, 176), (166, 176)], c or RED) + ("" if c else P([(166, 24), (196, 24), (196, 70), (166, 92)], R1) + P([(166, 150), (196, 128), (196, 176), (166, 176)], R2))

def put(m, x, y, s): return f'<g transform="translate({x} {y}) scale({s / 200})">{m}</g>'
def svg(w, h, b, bg=None): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">' + (f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else "") + b + "</svg>"

# ---- kilitler (1000 × 700). t: "dark" | "light" | "mono:<renk>"
def two(t, cx, y1, h1, y2, h2, depth=10, top="APEX", c1=None, skip=()):
    mono = t[5:] if t.startswith("mono") else None; a, _ = centred(top, cx, y1, h1); b, _ = centred("BRAKE", cx, y2, h2, skip=skip)
    if mono: return f'<path d="{"".join(q[1] for q in a + b)}" fill="{mono}" fill-rule="evenodd"/>', a, b
    lt = t == "light"; return lettering(a, y1, h1, *((NAVY, "#4353A8", INK) if lt else (WHT, None, "#C9D0E8")), depth=depth, dc="#0B0E22" if not lt else "#B9C2E6") + lettering(b, y2, h2, YEL if not lt else "#FFB800", Y1 if not lt else "#FFD24A", Y2 if not lt else "#E89A00", depth=depth, dc="#8A5200"), a, b
def L1(t):
    mono = t[5:] if t.startswith("mono") else None; b, _, _ = two(t, 500, 372, 128, 520, 128); return put(road_mark(mono), 350, 30, 300) + b
def L2(t):
    """fren izi: BRAKE'in altı asfaltta iki kara ize dönüşür, harfleri hız çizgileri keser"""
    mono = t[5:] if t.startswith("mono") else None; lt = t == "light"; a, wa = word("ΛPEX", 215, 150, 190); b, wb = word("BRAKE", 215, 366, 150); i = uid()
    slits = "".join(P([(150, y), (150 + n, y), (150 + n + 16, y - 7), (150, y - 7)], "#000") for y, n in ((196, 330), (222, 250), (248, 175), (410, 300), (434, 220), (458, 150))); o = f'<mask id="{i}"><rect width="1000" height="700" fill="#fff"/>{slits}</mask>'
    bar = P([(262, 306), (330, 306), (336, 284), (268, 284)], mono or RED)   # A'nın kırmızı çizgisi: fren
    f = f'<path d="{"".join(q[1] for q in a + b)}" fill="{mono}" fill-rule="evenodd"/>' if mono else lettering(a, 150, 190, *((NAVY, "#4353A8", INK) if lt else (WHT, None, "#C9D0E8"))) + lettering(b, 366, 150, YEL if not lt else "#FFB800", Y1 if not lt else "#FFD24A", Y2 if not lt else "#E89A00")
    x1 = b[-1][3]; sc = mono or RED; e = ""
    for y, h, x0 in ((542, 26, 40), (580, 18, 120)):
        seg = [(x0, y + h * .5), (x0 + 210, y), (x1, y), (x1 - h * .2, y + h), (x0 + 190, y + h)]; e += P(seg, sc if y < 560 else (mono or (INK if lt else "#5C6CC8")))
        for k, xx in enumerate(range(x0 + 150, int(x1) - 60, 46)): e += P([(xx, y - 1), (xx + 7, y - 1), (xx + 2, y + h + 1), (xx - 5, y + h + 1)], "BG") if k % 1 == 0 and xx < x0 + 420 else ""
    return o + f'<g mask="url(#{i})">{f}</g>' + bar + e
def L3(t): mono = t[5:] if t.startswith("mono") else None; b, _, _ = two(t, 500, 380, 124, 522, 124); return put(disc_mark(mono), 340, 26, 320) + b
def L4(t):
    mono = t[5:] if t.startswith("mono") else None; b, _, _ = two(t, 500, 300, 176, 498, 146, depth=14); sp = "" if mono else P([(500, 40), (540, 230), (460, 230)], "#fff0")
    return put(car_mark(mono), 362, 34, 276) + sp + b
def L5(t):
    mono = t[5:] if t.startswith("mono") else None; f, a, b = two(t, 500, 130, 190, 362, 190, depth=14, skip=(2,)); A = b[2]; s = 268; return f + put(press_mark(mono), (A[2] + A[3]) / 2 + 19 - s / 2, 362 + 95 - s / 2, s)
def L6(t):
    mono = t[5:] if t.startswith("mono") else None; lt = t == "light"; a, wa = word("APEX", 392, 196, 146); b, wb = word("BRAKE", 392 - 30, 366, 146)
    f = f'<path d="{"".join(q[1] for q in a + b)}" fill="{mono}" fill-rule="evenodd"/>' if mono else lettering(a, 196, 146, *((NAVY, "#4353A8", INK) if lt else (WHT, None, "#C9D0E8"))) + lettering(b, 366, 146, YEL if not lt else "#FFB800", Y1 if not lt else "#FFD24A", Y2 if not lt else "#E89A00")
    return put(chev_mark(mono), 24, 196, 316) + f
ALL = [("apeks", "Apeks", L1, road_mark, "A harfi hem zirve hem viraj: yol apekse kıvrılır, iç kenarda kerb.", "#23306E"), ("frenizi", "Fren İzi", L2, None, "Harfler hızla gelir, altta lastik izi bırakıp durur. A'nın çizgisi kırmızı fren.", "#1B2148"), ("disk", "Fren Diski", L3, disc_mark, "Delikli disk ve kırmızı kaliper; göbekte A. En otomotiv olan.", "#23306E"),
       ("stop", "Stop Lambası", L4, car_mark, "Önündeki rakibin yanan stop lambaları: oyunda hep gördüğün an.", "#23306E"), ("dokunus", "Tek Dokunuş", L5, press_mark, "BRAKE'in A'sı oyundaki fren düğmesi. Tek parmakla oynanışı anlatır.", "#FFC928"), ("viraj", "Viraj Levhası", L6, chev_mark, "Hızlanan oklar kırmızı duvarda durur. En sade ve en küçük boyda okunan.", "#141832")]
SC = {"apeks": .88, "disk": .88, "stop": .92, "viraj": .76, "dokunus": .9, "frenizi": .9}
DX = {"viraj": -42, "frenizi": 18}
def fix(s, bg, k=""): z = SC[k]; return f'<g transform="translate({500 * (1 - z) + DX.get(k, 0):.1f} {350 * (1 - z):.1f}) scale({z})">' + s.replace('"BG"', f'"{bg}"') + "</g>"
def icon(k, m, bg):
    b = P([(0, 0), (512, 0), (512, 210), (0, 330)], "#ffffff", ' opacity=".09"') + P([(0, 512), (512, 512), (512, 400), (0, 480)], "#000000", ' opacity=".18"')
    if m: s = 400 if k != "viraj" else 350; return svg(512, 512, b + put(m(), 256 - s / 2, 256 - s / 2 + (6 if k == "stop" else 0), s), bg)
    w, _ = word("Λ", 96, 66, 300); x = lettering(w, 66, 300, WHT, None, "#C9D0E8") + P([(170, 312), (278, 312), (288, 276), (180, 276)], RED) + P([(20, 415), (150, 396), (470, 396), (464, 432), (140, 432)], RED) + P([(80, 462), (190, 448), (470, 448), (465, 474), (180, 474)], YEL); return svg(512, 512, b + x, bg)
if __name__ == "__main__":
    (H / "svg").mkdir(exist_ok=True); (H / "pano").mkdir(exist_ok=True)
    for k, ad, f, m, why, bg in ALL:
        S = {"koyu": svg(1000, 700, fix(f("dark"), INK, k), INK), "acik": svg(1000, 700, fix(f("light"), "#F4F6FC", k), "#F4F6FC"), "seffaf": svg(1000, 700, fix(f("dark"), INK, k)), "tek_renk": svg(1000, 700, fix(f("mono:" + INK), "#FFFFFF", k), "#FFFFFF"), "beyaz": svg(1000, 700, fix(f("mono:#FFFFFF"), RED, k), RED), "ikon": icon(k, m, bg)}
        for n, s in S.items(): (H / f"svg/{k}_{n}.svg").write_text(s, "utf8")
    tile = lambda k, n, e="": f'<div class="t {e}"><img src="../svg/{k}_{n}.svg"></div>'
    css = "body{margin:0;background:#0B0E22;color:#fff;font-family:'Segoe UI',sans-serif}.p{width:1600px;height:1180px;padding:40px;box-sizing:border-box;display:grid;grid-template-columns:1040px 1fr;gap:24px;grid-template-rows:90px 1fr 280px}.h{grid-column:1/3;display:flex;align-items:baseline;gap:28px}.h b{font-size:52px}.h span{font-size:26px;color:#C3CBEE}.t{border-radius:20px;overflow:hidden;display:flex;align-items:center;justify-content:center}.t img{width:100%;height:100%;object-fit:cover}.i{background:#11152E}.i img{width:300px;height:300px;border-radius:66px}.r{grid-column:1/3;display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:24px}.s{background:#11152E;gap:26px}.s img{width:auto;height:auto;border-radius:20px}.c{display:grid;grid-template-rows:1fr;}"
    for i, (k, ad, f, m, why, bg) in enumerate(ALL):
        (H / f"pano/{k}.html").write_text(f'<!doctype html><meta charset="utf-8"><style>{css}</style><div class="p"><div class="h"><b>{i + 1}. {ad}</b><span>{why}</span></div>{tile(k, "koyu")}{tile(k, "ikon", "i")}<div class="r">{tile(k, "acik")}{tile(k, "tek_renk")}{tile(k, "beyaz")}<div class="t s"><img src="../svg/{k}_ikon.svg" style="width:96px"><img src="../svg/{k}_ikon.svg" style="width:56px;border-radius:12px"><img src="../svg/{k}_ikon.svg" style="width:32px;border-radius:7px"></div></div></div>', "utf8")
