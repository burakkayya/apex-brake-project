"""Apex Brake mobil arayüz parçaları. Yeni tarz (2026-12-24): modellerle aynı dil, düz renk, düzgün 45° pah, üstte ışıklı altta gölgeli kenar, gündüz renkleri."""
INK, WHITE, MUTED, SOFT = "#18203F", "#FFFFFF", "#C9D4EE", "#56638C"


def octa(k): return f"polygon({k}px 0, calc(100% - {k}px) 0, 100% {k}px, 100% calc(100% - {k}px), calc(100% - {k}px) 100%, {k}px 100%, 0 calc(100% - {k}px), 0 {k}px)"


CUT, CUT_S = octa(12), octa(8)
# ton: üst pah, yüz, alt pah, yan kenar, yazı
TONE = {
    "yellow": ("#FFE384", "#FFC41F", "#F2A900", "#B47400", INK), "blue": ("#5FA6F5", "#1F74D6", "#195FB4", "#123F7C", WHITE),
    "red": ("#FF8F7D", "#E23A2A", "#C22C1F", "#861A11", WHITE), "green": ("#8CEBB2", "#3FC477", "#2CA55F", "#176A3B", INK),
    "dark": ("#46568C", "#25305C", "#1B2448", "#10162F", WHITE), "ice": ("#FFFFFF", "#F1F5FB", "#D5DEED", "#9FAEC8", INK)}


def face(t, k=4):
    c = TONE[t]; return f"linear-gradient(180deg, {c[0]} 0 {k}px, {c[1]} {k}px calc(100% - {k}px), {c[2]} calc(100% - {k}px) 100%)"


# hareket: bitmiş görünüm öğenin kendi stilinde durur, canlandırma yalnız girişi ve döngüyü ekler
MOVES = {"pop": (.42, "cubic-bezier(.2,1.5,.4,1)"), "up": (.45, "cubic-bezier(.2,1.3,.4,1)"), "down": (.45, "cubic-bezier(.2,1.3,.4,1)"), "lft": (.42, "cubic-bezier(.2,1.25,.4,1)"), "rgt": (.42, "cubic-bezier(.2,1.25,.4,1)"),
         "slam": (.4, "cubic-bezier(.3,1.4,.5,1)"), "fade": (.4, "ease-out"), "drop": (.7, "cubic-bezier(.3,1.5,.5,1)"), "stopspin": (1.5, "cubic-bezier(.25,.6,.5,1)"), "clamp": (.38, "cubic-bezier(.3,1.6,.5,1)"), "burst": (.6, "ease-out")}
LOOPS = {"beat": (1.5, "ease-in-out"), "bob": (3.6, "ease-in-out"), "zoom": (9, "ease-in-out alternate"), "turn": (40, "linear"), "sway": (2.4, "ease-in-out"), "flip": (3.2, "ease-in-out"), "shine": (3.4, "ease-in-out"), "rattle": (.28, "linear"), "ring": (1.1, "ease-out")}


def A(*k):
    """A("up", .2) ya da A(("up", .2), "beat"): animation bildirimi."""
    k = [k] if isinstance(k[0], str) and (len(k) == 1 or not isinstance(k[1], (str, tuple))) else k; o = []
    for q in k:
        n, d = (q + (0,))[:2] if isinstance(q, tuple) else (q, 0)
        if n in MOVES: o.append(f"{n} {MOVES[n][0]}s {MOVES[n][1]} {d}s backwards")
        else: o.append(f"{n} {LOOPS[n][0]}s {LOOPS[n][1]} {d}s infinite")
    return "animation: " + ", ".join(o) + ";"


CSS = """@keyframes pop{from{opacity:0;transform:scale(.3)}}@keyframes fade{from{opacity:0}}@keyframes slam{from{opacity:0;transform:scale(2.6) rotate(-9deg)}}
@keyframes up{from{opacity:0;transform:translateY(90px)}}@keyframes down{from{opacity:0;transform:translateY(-90px)}}@keyframes lft{from{opacity:0;transform:translateX(-120px)}}@keyframes rgt{from{opacity:0;transform:translateX(120px)}}
@keyframes drop{from{opacity:0;transform:translateY(-260px) rotate(-14deg)}}@keyframes beat{0%,60%,100%{transform:none}78%{transform:scale(1.045)}}@keyframes bob{50%{transform:translateY(-10px) rotate(.8deg)}}
@keyframes zoom{to{transform:scale(1.09)}}@keyframes turn{to{transform:rotate(360deg)}}@keyframes sway{50%{transform:translateX(5px)}}@keyframes flip{0%,70%,100%{transform:none}85%{transform:scaleX(-1)}}
@keyframes shine{0%,55%{transform:translateX(-160%) skewX(-22deg)}85%,100%{transform:translateX(620%) skewX(-22deg)}}@keyframes rattle{25%{transform:translate(2px,-2px)}50%{transform:translate(-2px,1px)}75%{transform:translate(1px,2px)}}
@keyframes stopspin{from{transform:rotate(-1440deg)}}@keyframes clamp{from{opacity:0;transform:translate(26%,-22%)}}@keyframes burst{from{opacity:.9;transform:scale(.9)}to{opacity:0;transform:scale(1.7)}}
@keyframes ring{from{opacity:.75;transform:scale(.8)}to{opacity:0;transform:scale(1.55)}}@keyframes fall{from{transform:translateY(-480px) rotate(-220deg)}}@keyframes tick3{0%{opacity:0;transform:scale(2)}6%,26%{opacity:1;transform:none}33%,100%{opacity:0;transform:scale(.7)}}
a,button{transition:transform .09s ease-out,filter .09s}a:active,button:active{transform:translateY(5px) scale(.985);filter:brightness(1.08)}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}"""

PANEL = "linear-gradient(180deg, #FFFFFF 0 5px, #F1F5FB 5px calc(100% - 6px), #C9D4E6 calc(100% - 6px) 100%)"
HEX, HEX_IN = "50,1 93,25.5 93,74.5 50,99 7,74.5 7,25.5", "50,12 83,31 83,69 50,88 17,69 17,31"


def svg(w, h, body, vb=None, style="", label=None):
    acc = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg {acc} width="{w}" height="{h}" viewBox="{vb or f"0 0 {w} {h}"}" style="display: block; flex: none; {style}">{body}</svg>'


def P(pts, c): return f'<polygon points="{pts}" fill="{c}"></polygon>'


# 24x24 fasetli simgeler: (açık, orta, koyu)
Y3, W3, B3, G3, R3 = ("#FFE58A", "#FFC928", "#D99400"), ("#FFFFFF", "#DCE4FF", "#A9B6E6"), ("#8FD0FF", "#4BA6F5", "#2A78C8"), ("#8CF0C0", "#3CCB8B", "#1F9766"), ("#FF9A8A", "#F0503E", "#B92A1E")


def ico(n, s=24, c=None):
    a, b, d = c or {"coin": Y3, "accel": Y3, "speed": B3, "tire": W3, "income": G3, "energy": G3, "star": Y3}.get(n, W3)
    q = {
        "coin": P("7.5,1 16.5,1 23,7.5 23,16.5 16.5,23 7.5,23 1,16.5 1,7.5", d) + P("7.5,1 16.5,1 23,7.5 1,7.5", a) + P("8.5,4 15.5,4 20,8.5 20,15.5 15.5,20 8.5,20 4,15.5 4,8.5", b) + P("12,6.5 16.5,12 12,17.5 7.5,12", d) + P("12,6.5 12,17.5 7.5,12", a),
        "accel": P("14,1 4,14 11,13", a) + P("14,1 11,13 13,10", b) + P("20,9 13,10 11,13 9,23", d) + P("11,13 9,23 13,10", b),
        "speed": P("12,19 1,17 3,9", d) + P("12,19 3,9 9,4", b) + P("12,19 9,4 16,4", a) + P("12,19 16,4 21,9", b) + P("12,19 21,9 23,17", d) + P("12,20 10,18 18,8 13.5,19.5", "#FFFFFF"),
        "tire": P("7.5,1 16.5,1 23,7.5 23,16.5 16.5,23 7.5,23 1,16.5 1,7.5", INK) + P("7.5,1 16.5,1 23,7.5 1,7.5", "#3A4670") + P("9,5 15,5 19,9 19,15 15,19 9,19 5,15 5,9", b) + P("9,5 15,5 19,9 5,9", a) + P("12,8 16,12 12,16 8,12", INK),
        "energy": P("8,1 16,1 16,4 8,4", d) + P("4,4 20,4 20,23 4,23", d) + P("4,4 20,4 4,23", b) + P("6.5,6.5 17.5,6.5 17.5,20.5 6.5,20.5", INK) + P("14,7.5 7.5,14.5 11.5,14", "#FFE58A") + P("16.5,12 11.5,14 10,20 16.5,12", "#FFC928") + P("14,7.5 11.5,14 13,12.3", "#D99400") + P("16.5,12 12.6,12.3 11.5,14", "#FFC928"),
        "star": P("12,0.5 15.4,8.2 12,12.5", b) + P("12,0.5 8.6,8.2 12,12.5", a) + P("23.6,9 15.4,8.2 12,12.5", a) + P("23.6,9 17.3,14.6 12,12.5", d) + P("19.2,23 17.3,14.6 12,12.5", b) + P("19.2,23 12,18.6 12,12.5", d) + P("4.8,23 12,18.6 12,12.5", b) + P("4.8,23 6.7,14.6 12,12.5", a) + P("0.4,9 6.7,14.6 12,12.5", b) + P("0.4,9 8.6,8.2 12,12.5", a),
        "calendar": P("2,4 22,4 22,9 2,9", "#F0503E") + P("2,4 22,4 2,9", "#FF9A8A") + P("2,9 22,9 22,22 2,22", b) + P("2,9 22,9 2,22", a) + P("6,1 8.5,1 8.5,6 6,6", d) + P("15.5,1 18,1 18,6 15.5,6", d) + P("6,12 9,12 9,15 6,15", d) + P("10.5,12 13.5,12 13.5,15 10.5,15", d) + P("15,12 18,12 18,15 15,15", "#F0503E") + P("6,16.5 9,16.5 9,19.5 6,19.5", d) + P("10.5,16.5 13.5,16.5 13.5,19.5 10.5,19.5", d),
        "flame": P("13,0.5 19,8 20,15 12,23.5 4,16 5,9 9,11", "#F0503E") + P("13,0.5 9,11 5,9 4,16 12,23.5", "#FF9A8A") + P("13,0.5 19,8 12,14 9,11", "#F77A3C") + P("12.5,10 16.5,16 12,22 7.5,16.5", "#FFC928") + P("12.5,10 12,22 7.5,16.5", "#FFE58A"),
        "medal": P("4,1 10,1 13,9 9,11", "#F0503E") + P("20,1 14,1 11,9 15,11", "#B92A1E") + P("9,8 15,8 19.5,12.5 19.5,18.5 15,23 9,23 4.5,18.5 4.5,12.5", d) + P("9,8 15,8 19.5,12.5 4.5,12.5", a) + P("10,10.5 14,10.5 17,13.5 17,17.5 14,20.5 10,20.5 7,17.5 7,13.5", b) + P("12,12 15,15.5 12,19 9,15.5", a) + P("12,12 15,15.5 12,19", d),
        "car": P("1,13 5,12 8,7 16,7 20,12 23,13 23,18 1,18", b) + P("5,12 8,7 16,7 20,12", a) + P("7.2,11.6 9,8.4 11.6,8.4 11.6,11.6", INK) + P("12.6,11.6 12.6,8.4 15.2,8.4 17.4,11.6", INK) + P("1,15.5 23,15.5 23,18 1,18", d) + P("4,16 6,14.4 8,14.4 10,16 10,19 8,20.8 6,20.8 4,19", INK) + P("14,16 16,14.4 18,14.4 20,16 20,19 18,20.8 16,20.8 14,19", INK) + P("6,16.6 8,16.6 8,18.6 6,18.6", W3[1]) + P("16,16.6 18,16.6 18,18.6 16,18.6", W3[1]),
        "eye": P("0.5,12 7,6 12,4.8 17,6 23.5,12 12,12", a) + P("0.5,12 7,18 12,19.2 17,18 23.5,12 12,12", d) + P("9,7.5 15,7.5 17.5,12 15,16.5 9,16.5 6.5,12", INK) + P("10.5,9.5 13.5,9.5 15,12 13.5,14.5 10.5,14.5 9,12", b) + P("10.5,9.5 13.5,9.5 12,12", "#FFFFFF"),
        "income": P("2,20 2,14 7,13 7,20", b) + P("9,20 9,10 14,9 14,20", a) + P("16,20 16,5 21,4 21,20", b) + P("19,4 21,4 21,20 19,20", d) + P("5,13.4 7,13 7,20 5,20", d) + P("12,9.4 14,9 14,20 12,20", d),
        "gear": P("10,1 14,1 15,5 19,3.5 21.5,7 18.5,10 23,12 21.5,16 17.5,15.5 18,20 14,22.5 12,19 9,22.5 5.5,20 6.5,15.5 2,16 1,12 5,10 2.5,7 5.5,3.5 9,5", b) + P("10,1 14,1 15,5 12,12 9,5", a) + P("9,5 5.5,3.5 2.5,7 5,10 12,12", a) + P("23,12 21.5,16 17.5,15.5 12,12", d) + P("17.5,15.5 18,20 14,22.5 12,19 12,12", d) + P("12,8 16,12 12,16 8,12", INK),
        "world": P("12,3 23,9 12,14", b) + P("12,3 1,9 12,14", a) + P("1,9 12,14 11,22", d) + P("23,9 12,14 11,22", "#6F7EB8") + P("8,1 11,8 5,8", "#3CCB8B") + P("8,1 11,8 8,8", "#1F9766"),
        "map": P("1,5 8,2 8,19 1,22", a) + P("8,2 16,5 16,22 8,19", b) + P("16,5 23,2 23,19 16,22", d) + P("4,16 8,11 13,14 19,7 20,8.5 13,16.5 8.5,13.5 5,17.5", "#F0503E"),
        "pause": P("4,3 10,2 10,22 4,21", b) + P("4,3 7,2.5 7,21.5 4,21", a) + P("14,2 20,3 20,21 14,22", d) + P("14,2 17,2.5 17,21.5 14,22", b),
        "play": P("5,2 21,12 5,12", a) + P("5,12 21,12 5,22", d) + P("5,2 11,12 5,22", b),
        "back": P("15,2 5,12 15,12", a) + P("5,12 15,12 15,22", d) + P("15,2 19,5 12,12 15,12", b) + P("12,12 19,19 15,22 15,12", d),
        "retry": P("12,2 20,5 16,9 12,7", a) + P("12,2 12,7 7,10 3,6", b) + P("3,6 7,10 6,15 1,14", a) + P("1,14 6,15 10,18 7,22", d) + P("7,22 10,18 16,17 19,20", d) + P("19,20 16,17 17.5,12.5 23,13", b) + P("20,5 23,0 23,11 12.5,10.5", a),
        "home": P("12,2 23,11 12,11", d) + P("12,2 1,11 12,11", a) + P("4,11 12,11 12,22 4,22", b) + P("12,11 20,11 20,22 12,22", "#8290C8") + P("9,14 15,14 15,22 9,22", INK),
        "lock": P("6,11 6,6 12,1 18,6 18,11 15,11 15,7 12,4.5 9,7 9,11", d) + P("3,10 21,10 12,23", b) + P("3,10 12,23 4,21", a) + P("21,10 20,21 12,23", d),
        "check": P("2,12 6,8 10,16 10,21", a) + P("10,16 20,3 23,6 10,21", b),
        "flag": P("4,1 7,1 7,23 4,23", d) + P("7,2 21,4 16,9 7,9", b) + P("7,9 16,9 20,14 7,14", "#F0503E") + P("7,2 14,3 7,9", a),
        "sound": P("2,9 6,9 6,15 2,15", d) + P("6,9 13,3 13,12 6,12", a) + P("6,12 13,12 13,21 6,15", b) + P("16,8 18,7 19,12 18,17 16,16 17,12", a) + P("20,5 22,4 23.5,12 22,20 20,19 21.2,12", b),
        "music": P("9,4 21,1 21,6 9,9", b) + P("9,4 11,3.5 11,18 9,18", a) + P("19,1.5 21,1 21,15 19,15", d) + P("11,18 8,22 3,21 4,16 9,15", a) + P("21,15 18,19 13,18 14,13 19,12", b),
        "buzz": P("8,3 16,3 16,21 8,21", b) + P("8,3 16,3 8,21", a) + P("4,7 6,6 6,18 4,17", d) + P("18,6 20,7 20,17 18,18", d) + P("1,10 2.5,9 2.5,15 1,14", d) + P("21.5,9 23,10 23,14 21.5,15", d),
        "next": P("3,3 12,12 3,12", a) + P("3,12 12,12 3,21", d) + P("12,3 21,12 12,12", a) + P("12,12 21,12 12,21", d),
        "bulb": P("12,1 20,6 12,10", a) + P("12,1 4,6 12,10", b) + P("4,6 12,10 9,17", d) + P("20,6 12,10 15,17", b) + P("12,10 15,17 9,17", a) + P("9,18.5 15,18.5 13,23 11,23", "#A9B6E6")}[n]
    return svg(s, s, q, "0 0 24 24")


def txt(t, size, w=700, c=WHITE, extra="", tag="div"):
    return f'<{tag} style="margin: 0; font-size: {size}px; line-height: 1.12; font-weight: {w}; color: {c}; {extra}">{t}</{tag}>'


def box(inner, style): return f'<div style="{style}">{inner}</div>'


def row(inner, gap=8, extra=""): return box(inner, f"display: flex; align-items: center; gap: {gap}px; {extra}")


def col(inner, gap=8, extra=""): return box(inner, f"display: flex; flex-direction: column; gap: {gap}px; {extra}")


def btn(inner, href=None, tone="yellow", h=64, extra="", size=24, attrs="", lip=7, cut=None):
    """Kalın düğme: koyu alt kenar + üç yüzlü üst. href varsa bağlantı, yoksa düğme."""
    c = TONE[tone]; cut = cut or (CUT if h >= 56 else CUT_S); tag = "a" if href else "button"
    at = f'href="{href}"' if href else 'type="button"'
    return (f'<{tag} {at} {attrs} style="position: relative; display: block; box-sizing: border-box; height: {h}px; padding: 0; border: 0; background: {c[3]}; clip-path: {cut}; text-decoration: none; cursor: pointer; font-family: inherit; {extra}">'
            f'<span style="position: absolute; left: 0; top: 0; right: 0; bottom: {lip}px; display: flex; align-items: center; justify-content: center; gap: 10px; background: {face(tone)}; clip-path: {cut}; color: {c[4]}; font-size: {size}px; font-weight: 800; font-style: italic; letter-spacing: 0.3px; line-height: 1">{inner}{SHINE if tone == "yellow" and h >= 66 else ""}</span></{tag}>')


SHINE = f'<span aria-hidden="true" style="position: absolute; left: 0; top: 0; bottom: 0; width: 18%; background: rgba(255,255,255,.45); transform: translateX(-160%) skewX(-22deg); {A("shine", .8)}"></span>'


def ibtn(icon, label, href=None, tone="dark", s=52, attrs="", isize=26, extra=""):
    return btn(ico(icon, isize), href, tone, s, f"width: {s}px; flex: none; {extra}", 20, f'aria-label="{label}" {attrs}', 5, CUT_S)


def light(t):
    """Açık panelde txt() renkleri: beyaz -> lacivert, soluk -> gri mavi, sarı -> koyu amber."""
    import re
    return re.sub(r"(line-height: 1\.12; font-weight: \d+; color: )(#FFFFFF|#C9D4EE|#FFDC5C)", lambda m: m[1] + {"#FFFFFF": INK, "#C9D4EE": SOFT, "#FFDC5C": "#A35F00"}[m[2]], t)


def panel(inner, pad="16px", extra="", bg=PANEL): return box(light(inner), f"box-sizing: border-box; padding: {pad}; background: {bg}; clip-path: {CUT}; {extra}")


def coin(v, tone="dark"): return row(box(ico("coin", 24), A("flip", 1)) + txt(v, 21, 800, WHITE), 8, f"height: 48px; padding: 0 18px 0 12px; background: {face(tone)}; clip-path: {CUT_S}")


def hexa(t):
    """Düzgün altıgen: dış yüz pahlı, iç yüz düz (somun biçimi)."""
    c = TONE[t]; o = [(50, 1), (93, 25.5), (93, 74.5), (50, 99), (7, 74.5), (7, 25.5)]; n = [(50, 12), (83, 31), (83, 69), (50, 88), (17, 69), (17, 31)]
    return "".join(P(" ".join(f"{x},{y}" for x, y in (o[i], o[(i + 1) % 6], n[(i + 1) % 6], n[i])), c[k]) for i, k in enumerate((0, 2, 3, 3, 2, 0))) + P(HEX_IN, c[1])


def gem(n, s=76, tone="yellow", sub="", fs=None):
    c = TONE[tone]
    return box(svg(s, s, hexa(tone), "0 0 100 100", "position: absolute; inset: 0;") + box(f'<span style="font-size: {fs or int(s * .5)}px; font-weight: 800; font-style: italic">{n}</span>' + (f'<span style="font-size: {int(s * .2)}px; font-weight: 700">{sub}</span>' if sub else ""), f"position: relative; display: flex; align-items: baseline; justify-content: center; line-height: {s}px; color: {c[4]}"), f"position: relative; width: {s}px; height: {s}px; flex: none")


def sky(w, h, seed=3, city=True, base=0):
    """Gündüz göğü: düz renk kuşakları, ufukta köşeli sıradağlar."""
    import random; r = random.Random(seed); C = ["#1A5FB4", "#2475CC", "#3A8DE0", "#5FA8EC", "#8FC4F3", "#BFDDF8"]; q = ""
    for i, k in enumerate(C): q += P(f"0,{h * i / 6:.0f} {w},{h * i / 6:.0f} {w},{h} 0,{h}", k)
    for x, y, z in ((w * .9, h * .245, .8), (w * .04, h * .3, .7), (w * .78, h * .36, .45)):
        f = lambda t: " ".join(f"{x + float(a) * z:.0f},{y + float(b) * z:.0f}" for a, b in (p.split(",") for p in t.split()))
        q += P(f("-62,20 -50,2 -30,-4 -16,-22 12,-24 28,-8 50,-6 64,20"), "#FFFFFF") + P(f("-62,20 64,20 54,30 -50,30"), "#C4D6EA") + P(f("12,-24 28,-8 50,-6 64,20 20,20"), "#E6EFF9")
    if city:
        # her dünyaya uyan köşeli sıradağlar: aydınlık ve gölgeli yüz
        for hh, k, k2 in ((.34, "#5E93D6", "#4C80C6"), (.20, "#3568B4", "#28569E")):
            x = -90; y0 = h - base; q += P(f"0,{y0 - h * hh * .30:.0f} {w},{y0 - h * hh * .30:.0f} {w},{h} 0,{h}", k2)
            while x < w: a = r.randint(210, 340); t = y0 - h * hh * r.uniform(.42, .72); m = x + a * r.uniform(.4, .6); q += P(f"{x},{y0} {m:.0f},{t:.0f} {m + a * .10:.0f},{y0}", k) + P(f"{m:.0f},{t:.0f} {x + a},{y0} {m + a * .10:.0f},{y0}", k2); x += int(a * .55)
    return svg(w, h, q, None, "position: absolute; left: 0; top: 0;")


def photo(src, pos="50% 50%", extra=""): return f'<img src="img/{src}" alt="" style="position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover; object-position: {pos}; {extra}">'


def scrim(top=150, bottom=360, a=.82):
    return box("", f"position: absolute; left: 0; right: 0; top: 0; height: {top}px; background: linear-gradient(180deg, rgba(16,28,62,{a * .8:.2f}), rgba(16,28,62,0))") + box("", f"position: absolute; left: 0; right: 0; bottom: 0; height: {bottom}px; background: linear-gradient(0deg, rgba(16,28,62,{a}) 20%, rgba(16,28,62,0))")


def logo(w=300, intro=False):
    """Fren Diski (kullanıcının seçtiği logo): disk döner, kaliper sıkınca durur. Parçalar: ArtSource/logo/secilen.py"""
    m = int(w * .5); im = lambda n, e: f'<img src="img/logo_{n}.png" alt="" style="position: absolute; left: 0; top: 0; width: 100%; height: 100%; {e}">'
    ring = f'<span aria-hidden="true" style="position: absolute; left: 6%; top: 6%; width: 88%; height: 88%; box-sizing: border-box; border: 7px solid #FF7462; border-radius: 50%; opacity: 0; {A("burst", 1.45)}"></span>'
    return col(box((ring if intro else "") + im("disk", A("stopspin")) + im("kaliper", A("clamp", 1.1) if intro else ""), f"position: relative; width: {m}px; height: {m}px")
               + f'<h1 style="margin: 0; line-height: 0"><img src="img/logo_yazi.png" alt="Apex Brake" style="display: block; width: {w}px; height: auto; {A("slam", 1.35) if intro else ""}"></h1>', int(w * .05), "align-items: center")


def page(name, title, root, w=390, h=844, js="", props="{}", bg=INK):
    return f'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Kanit:ital,wght@0,500;0,700;0,800;1,800&amp;display=swap">
<style>
body{{margin:0}}
a{{color:#FFC928}}a:hover{{color:#FFDC5C}}
a:focus-visible,button:focus-visible{{outline:3px solid #FFFFFF;outline-offset:-6px}}
{CSS}
</style>
</helmet>
<div style="position: relative; width: {w}px; height: {h}px; overflow: hidden; box-sizing: border-box; background: {bg}; color: #FFFFFF; font-family: Kanit, 'Segoe UI', sans-serif">
{root}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
{js or "renderVals() { return {}; }"}
}}
</script>
</body>
</html>
'''
