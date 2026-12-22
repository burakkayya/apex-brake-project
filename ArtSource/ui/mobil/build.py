"""Apex Brake mobil arayüz ekranları (390x844). Çıktı: tasarım tuvaline giden .dc.html dosyaları.

    python ArtSource/ui/mobil/build.py <çıktı kökü>"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path
from kit import *

OUT = Path(sys.argv[1]) / "project"; OUT.mkdir(parents=True, exist_ok=True); PAGES = {}
ABS = "position: absolute;"
CARS = [("Sen", "#E8553C"), ("Usta", "#FFC928"), ("Atak", "#8E3FC9"), ("Dengeli", "#4B78E8"), ("Yavaş", "#EDF2FF")]


def add(name, title, root, live=True, **k): PAGES[name] = (page(name, title, root, **k), k.get("w", 390), k.get("h", 844), title, live)


def chipt(t, c="#FFDC5C", s=17): return box(txt(t, s, 700, c), f"width: max-content; padding: 6px 14px 7px; background: #1A1F3A; clip-path: {CUT_S}")


def top(left, right): return row(left + right, 8, f"{A('down', .05)} {ABS} left: 16px; right: 16px; top: 52px; justify-content: space-between")


# 1 açılış
add("Acilis", "Açılış", photo("volkan_low.jpg", "50% 50%", A("zoom")) + scrim(420, 330, .88) + box(logo(290), f"{ABS} left: 0; right: 0; top: 84px; {A('drop', .15)}")
    + col(txt("TEK DOKUNUŞLA YARIŞ", 20, 700, WHITE, "letter-spacing: 1.5px; text-align: center")
          + btn("BAŞLA", "Main.dc.html", h=72, size=30), 20, f"{ABS} left: 24px; right: 24px; bottom: 48px; {A(('up', .6), ('beat', 1.4))}"))


# 2 ana ekran
def upg(icon, name, lv, cost, ok=True, i=[0]):
    i[0] += 1
    return (f'<button type="button" aria-label="{name} yükselt, {cost}" style="flex: 1; min-width: 0; height: 128px; padding: 0; border: 0; background: #0E1230; clip-path: {CUT_S}; font-family: inherit; cursor: pointer; {A("up", .2 + i[0] * .07)}">'
            + col(box(ico(icon, 34), A("bob", i[0] * .3) if ok else "") + txt(name, 16, 700) + txt(f"Sv {lv}", 14, 500, MUTED) + row(ico("coin", 15) + txt(cost, 15, 800, INK if ok else MUTED), 4, f"margin-top: auto; width: 100%; height: 32px; justify-content: center; background: {face('yellow') if ok else '#3B478A'}"), 2, f"height: 123px; box-sizing: border-box; padding-top: 10px; align-items: center; background: {PANEL}; clip-path: {CUT_S}") + "</button>")


add("Main", "Ana ekran", photo("sehir_low.jpg", "50% 50%", A("zoom")) + scrim(260, 400, .92)
    + top(coin("2.450"), ibtn("gear", "Ayarlar", "Ayarlar.dc.html"))
    + col(txt("ŞEHİR", 52, 800, WHITE, f"font-style: italic; text-shadow: 0 3px 0 {INK}", "h1") + chipt("Bölüm 7 / 10"), 6, f"align-items: flex-start; {ABS} left: 20px; top: 116px; {A('lft', .15)}")
    + col(txt("Sokak hatchback", 20, 700) + row(upg("accel", "İvme", 6, "480") + upg("speed", "Hız", 5, "420") + upg("tire", "Lastik", 4, "360") + upg("income", "Gelir", 3, "2.900", False), 8)
          + row(ibtn("world", "Dünyalar", "Dunyalar.dc.html", "blue", 76, isize=38) + btn("YARIŞ", "Geri_sayim.dc.html", h=76, size=34, extra="flex: 1; min-width: 0") + ibtn("map", "Bölümler", "Bolumler.dc.html", "blue", 76, isize=36), 10, A("up", .55)), 12, f"{ABS} left: 16px; right: 16px; bottom: 34px"))

# 3 dünyalar
WL = [("sehir", "Şehir", "6 / 10 kazanıldı"), ("kar", "Kar", "Şehir'i bitirince açılır"), ("col", "Çöl", "Kar'ı bitirince açılır"), ("orman", "Orman", "Çöl'ü bitirince açılır"), ("sahil", "Sahil", "Orman'ı bitirince açılır"), ("volkan", "Volkan", "Sahil'i bitirince açılır"), ("yeralti", "Yer Altı Suları", "Volkan'ı bitirince açılır"), ("oyuncak", "Oyuncak Odası", "Yer Altı Suları'nı bitirince açılır"), ("gokyuzu", "Gökyüzü Adaları", "Oyuncak Odası'nı bitirince açılır"), ("perili", "Perili Kasaba", "Gökyüzü Adaları'nı bitirince açılır"), ("seker", "Şeker Diyarı", "Perili Kasaba'yı bitirince açılır"), ("uzay", "Uzay", "Şeker Diyarı'nı bitirince açılır"), ("neon", "Neon Gece", "Uzay'ı bitirince açılır")]
ISL = {"sehir", "kar", "col", "volkan"}
chip = (f'<sc-for list="{{{{ worlds }}}}" as="w" hint-placeholder-count="13"><button type="button" onClick="{{{{ w.pick }}}}" aria-label="{{{{ w.name }}}}" style="position: relative; height: 62px; padding: 0; border: 0; cursor: pointer; clip-path: {CUT_S}; background: {{{{ w.ring }}}}; animation: {{{{ w.anim }}}}">'
        f'<img src="{{{{ w.icon }}}}" alt="" style="position: absolute; left: 3px; top: 3px; width: calc(100% - 6px); height: 56px; object-fit: cover; clip-path: {CUT_S}; opacity: {{{{ w.dim }}}}"><sc-if value="{{{{ w.locked }}}}" hint-placeholder-val="{{{{ false }}}}"><span style="position: absolute; right: 5px; bottom: 5px">{ico("lock", 22, Y3)}</span></sc-if></button></sc-for>')
js = "state = { i: 0 };\nrenderVals() {\nconst L = " + json.dumps([{"name": n, "note": t, "icon": f"img/amblem_{k}.png", "art": f"img/{'island' if k in ISL else 'amblem'}_{k}.png", "locked": i > 0} for i, (k, n, t) in enumerate(WL)], ensure_ascii=False) + """;
const c = L[this.state.i];
return { worlds: L.map((w, i) => ({ ...w, ring: i === this.state.i ? '#FFC928' : '#141A3C', anim: i === this.state.i ? 'beat 1.5s ease-in-out infinite' : 'none', dim: w.locked ? 0.55 : 1, pick: () => this.setState({ i }) })), name: c.name, note: c.note, art: c.art, open: !c.locked, shut: c.locked };
}"""
add("Dunyalar", "Dünyalar", facets(390, 844, ["#2A3468", "#2D3870", "#27305F", "#303C78"], 5)
    + top(row(ibtn("back", "Geri", "Main.dc.html") + txt("DÜNYALAR", 28, 800, WHITE, "font-style: italic", "h1"), 12), coin("2.450"))
    + f'<img src="{{{{ art }}}}" alt="" style="{ABS} left: 5px; top: 116px; width: 380px; height: 342px; object-fit: contain; {A(("pop", .1), ("bob", .6))}">'
    + col(txt("{{ name }}", 36, 800, WHITE, "font-style: italic; text-align: center", "h2") + txt("{{ note }}", 17, 500, MUTED, "text-align: center"), 2, f"{ABS} left: 16px; right: 16px; top: 452px")
    + box(chip, f"{ABS} left: 16px; right: 16px; top: 534px; display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px; {A('up', .3)}")
    + box('<sc-if value="{{ open }}" hint-placeholder-val="{{ true }}">' + btn("BÖLÜMLERİ AÇ", "Bolumler.dc.html", h=66, size=26) + '</sc-if><sc-if value="{{ shut }}" hint-placeholder-val="{{ false }}">' + box(ico("lock", 24, Y3) + txt("KİLİTLİ", 22, 800, MUTED), f"height: 62px; display: flex; gap: 10px; align-items: center; justify-content: center; background: #1E254B; clip-path: {CUT}") + "</sc-if>", f"{ABS} left: 16px; right: 16px; bottom: 24px"), js=js)

# 4 bölümler: alttan üste kıvrılan yol
XY = []
for i in range(10): r, k = divmod(i, 2); XY.append((98 + (k if r % 2 == 0 else 1 - k) * 194, 640 - r * 116))
LV = json.loads((Path(__file__).resolve().parents[2] / "bolumler/bolumler.json").read_text("utf8"))[0]["bolumler"]
d = "M" + " L".join(f"{x},{y}" for x, y in XY)
road = svg(390, 844, facets(390, 844, ["#7F9A78", "#87A37F", "#78926F", "#8CAA86"], 9, 6, 12).split(">", 1)[1].rsplit("</svg>", 1)[0] + "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="bevel" stroke-linecap="square" transform="translate(0,{y})"{e}></path>' for c, w, y, e in (("#4E6350", 46, 7, ""), ("#F4F6FA", 44, 0, ""), ("#4A4F60", 36, 0, ""), ("#FFFFFF", 3, 0, ' stroke-dasharray="12 12"'))), None, f"{ABS} left: 0; top: 0;")
nodes = ""
for i, (x, y) in enumerate(XY):
    n = i + 1; st = "won" if n < 7 else "now" if n == 7 else "lock"; s = {"won": 66, "now": 88, "lock": 60}[st]
    g = gem(n if st != "lock" else ico("lock", 24, W3), s, {"won": "green", "now": "yellow", "lock": "blue"}[st], fs=30 if st == "won" else 44)
    if st == "lock": g = g.replace(f"line-height: {s}px", f"height: {s}px; align-items: center")
    a = f"{ABS} left: {x - s // 2}px; top: {y - s // 2}px; display: block; text-decoration: none; filter: drop-shadow(0 5px 0 rgba(26,31,58,.55)); {A(('pop', .1 + i * .045), 'beat') if st == 'now' else A('pop', .1 + i * .045)}"
    if st == "now": nodes += box(svg(s, s, P("50,0 96,24 100,74 52,100 4,77 0,27", "#FFC928"), "0 0 100 100"), f"{ABS} left: {x - s // 2}px; top: {y - s // 2}px; {A('ring')}")
    nodes += f'<a href="Geri_sayim.dc.html" aria-label="Bölüm {n}" style="{a}">{g}</a>' if st != "lock" else f'<div style="{a}">{g}</div>'
    nodes += box(txt(LV[i]["ad"], 15, 700, WHITE if st != "lock" else "#C3CBEE", f"background: {INK}; padding: 3px 10px; clip-path: {CUT_S}; white-space: nowrap"), f"{ABS} left: {x - 90}px; width: 180px; top: {y + s // 2 + 1}px; display: flex; justify-content: center; {A('fade', .2 + i * .045)}")
add("Bolumler", "Bölümler", road + box("", f"{ABS} left: 0; right: 0; top: 0; height: 122px; background: {INK}; clip-path: polygon(0 0, 100% 0, 100% 86%, 62% 100%, 0 90%)") + top(row(ibtn("back", "Geri", "Dunyalar.dc.html") + col(txt("ŞEHİR", 28, 800, WHITE, "font-style: italic", "h1") + txt("6 / 10 kazanıldı", 15, 500, MUTED), 0), 12), coin("2.450")) + nodes
    + panel(row(col(txt("Bölüm 7", 26, 800, WHITE, "font-style: italic", "h2") + txt(LV[6]["ad"], 16, 500, MUTED), 2) + btn("YARIŞ", "Geri_sayim.dc.html", h=66, size=27, extra="width: 168px"), 8, "justify-content: space-between"), "14px 14px 14px 20px", f"{ABS} left: 12px; right: 12px; bottom: 26px; {A('up', .5)}"))


# 5-7 yarış göstergesi: bilgi üstte, alt üçte bir başparmağın
def gauge(v, gear, on, brake=False):
    import math; q = ""; N = 13
    for i in range(N):
        a0, a1 = [math.radians(200 - (i + t) * 220 / N) for t in (.07, .93)]; f = lambda a, r: f"{60 + math.cos(a) * r:.1f},{58 - math.sin(a) * r:.1f}"
        q += P(f"{f(a0, 57)} {f(a1, 57)} {f(a1, 42 - i * .5)} {f(a0, 42 - i * .5)}", ("#E23C2E" if brake or i > 10 else "#FFC928" if i % 2 else "#FFDC5C") if i < on else "#4A5590")
    return box(svg(120, 104, P("20,10 100,8 118,60 96,100 24,100 2,62", "#1A1F3A") + q, None, "", f"Hız {v}") + col(txt(v, 36, 800, WHITE, "font-style: italic; line-height: 1") + txt("km/sa", 13, 500, MUTED), 0, f"{ABS} left: 0; right: 0; top: 32px; align-items: center") + row(txt(f"{gear}. vites", 14, 700, "#FFDC5C"), 0, f"{ABS} left: 0; right: 0; bottom: 3px; justify-content: center"), "position: relative; width: 120px; height: 104px")


def live_gauge():
    import math; q = ""; N = 13
    for i in range(N):
        a0, a1 = [math.radians(200 - (i + t) * 220 / N) for t in (.07, .93)]; f = lambda a, r: f"{60 + math.cos(a) * r:.1f},{58 - math.sin(a) * r:.1f}"
        q += P(f"{f(a0, 57)} {f(a1, 57)} {f(a1, 42 - i * .5)} {f(a0, 42 - i * .5)}", "{{ s%d }}" % i)
    return box(svg(120, 104, P("20,10 100,8 118,60 96,100 24,100 2,62", "#1A1F3A") + q, None, "", "Hız") + col(txt("{{ v }}", 36, 800, WHITE, "font-style: italic; line-height: 1") + txt("km/sa", 13, 500, MUTED), 0, f"{ABS} left: 0; right: 0; top: 32px; align-items: center") + row(txt("{{ gear }}. vites", 14, 700, "#FFDC5C"), 0, f"{ABS} left: 0; right: 0; bottom: 3px; justify-content: center"), "position: relative; width: 120px; height: 104px")


def prog(ps, left, pal=None):
    marks = "".join(f'<g transform="translate({12 + p * 1.3:.0f},{0 if c != "#E8553C" else 0})">' + P("-9,2 9,2 0,20", (pal or {}).get(c, c)) + P("0,2 9,2 0,20", "rgba(26,31,58,.28)") + (P("-12,0 12,0 9,2 -9,2", "#FFFFFF") if c == "#E8553C" else "") + "</g>" for (n, c), p in reversed(list(zip(CARS, ps))))
    return col(svg(168, 42, P("0,22 150,22 146,34 4,34", INK) + P("4,24 146,24 144,32 7,32", "#4A5590") + marks + '<g transform="translate(145,10) scale(.95)">' + P("2,0 5,0 5,26 2,26", WHITE) + P("5,1 20,4 14,9 5,10", "#FFC928") + "</g>") + chipt(f"Bitişe {left} m", WHITE, 15), 2, "align-items: center")


def hud(rank, gap, ps, left, v, gear, on, brake=False, pal=None):
    return scrim(230, 0, .75) + row(gem(rank, 78, "yellow" if rank == 1 else "ice", "/5").replace('flex: none">', f'flex: none; {A("slam", .1)}">', 1) + prog(ps, left, pal) + ibtn("pause", "Duraklat", "Duraklat.dc.html", s=54), 4, f"{ABS} left: 14px; right: 14px; top: 48px; justify-content: space-between; align-items: flex-start") + row(txt(gap, 16, 700, INK), 0, f"{ABS} left: 14px; top: 134px; height: 32px; padding: 0 14px; background: {face('ice')}; clip-path: {CUT_S}") + box(live_gauge() if v == "live" else gauge(v, gear, on, brake), f"{ABS} right: 12px; top: 116px")


def thumb(on): return box((svg(150, 132, P("75,2 142,34 146,96 78,130 6,98 4,36", "#F0503E"), None, f"{ABS} left: 0; top: 0; {A('ring')}") if on else "") + box(thumb_(on), "" if on else A("beat")), "position: relative; width: 150px; height: 132px")


def thumb_(on):
    c = ("#F0503E", "#E23C2E", "#C92D22") if on else ("rgba(255,255,255,.34)", "rgba(255,255,255,.22)", "rgba(255,255,255,.28)")
    return svg(150, 132, P("75,2 142,34 75,66", c[0]) + P("142,34 146,96 75,66", c[1]) + P("146,96 78,130 75,66", c[2]) + P("78,130 6,98 75,66", c[2]) + P("6,98 4,36 75,66", c[1]) + P("4,36 75,2 75,66", c[0]))


add("Geri_sayim", "Geri sayım", photo("sehir_start.jpg", extra=A("zoom")) + hud(5, "Öndeki 6 m", [2, 14, 34, 24, 46], 1200, 0, 1, 1)
    + row("".join(box(gem("", 62, "red" if i < 2 else "blue"), A("pop", .2 + i * 1.0)) for i in range(3)), 8, f"{ABS} left: 0; right: 0; top: 244px; justify-content: center")
    + "".join(txt(k, 150, 800, WHITE, f"{ABS} left: 0; right: 0; top: 300px; text-align: center; font-style: italic; text-shadow: 0 7px 0 {INK}; opacity: 0; animation: tick3 3s ease-out {d}s infinite") for k, d in (("3", 0), ("1", 2))) + txt("2", 150, 800, WHITE, f"{ABS} left: 0; right: 0; top: 300px; text-align: center; font-style: italic; text-shadow: 0 7px 0 {INK}; animation: tick3 3s ease-out 1s infinite backwards")
    + panel(row(box(thumb(True) + txt("FREN", 25, 800, WHITE, f"{ABS} left: 0; right: 0; top: 52px; text-align: center; font-style: italic"), "position: relative; flex: none; width: 150px") + col(txt("Basılı tut: fren", 22, 800, WHITE) + txt("Bırak: gaz", 22, 800, "#FFDC5C") + txt("Ekranın her yeri çalışır", 15, 500, MUTED), 6), 14), "14px", f"{ABS} left: 14px; right: 14px; bottom: 118px; {A('up', .25)}") + btn("ANLADIM", "Yaris.dc.html", h=66, size=26, extra=f"{ABS} left: 14px; right: 14px; bottom: 34px"))

hold = """state = { on: false, v: 148 };
run() { if (this.timer) return; this.timer = setInterval(() => { const { on, v } = this.state, n = Math.max(62, Math.min(156, v + (on ? -7 : 4))); if (n === v) { clearInterval(this.timer); this.timer = null; return; } this.setState({ v: n }); }, 60); }
renderVals() {
const { on: b, v } = this.state, lit = Math.round(v / 156 * 10), o = {};
for (let i = 0; i < 13; i++) o['s' + i] = i < lit ? (b || i > 10 ? '#E23C2E' : i % 2 ? '#FFC928' : '#FFDC5C') : '#4A5590';
return { ...o, v, gear: v > 128 ? 4 : v > 92 ? 3 : 2, on: b, off: !b, down: () => { this.setState({ on: true }); this.run(); }, up: () => { if (this.state.on) { this.setState({ on: false }); this.run(); } } };
}"""
pad = f'<button type="button" aria-label="Fren: basılı tut" onPointerDown="{{{{ down }}}}" onPointerUp="{{{{ up }}}}" onPointerLeave="{{{{ up }}}}" style="{ABS} left: 0; right: 0; top: 240px; bottom: 0; width: 100%; padding: 0; border: 0; background: transparent; cursor: pointer; touch-action: none; font-family: inherit"></button>'
edge = box(svg(390, 844, P("0,560 0,844 26,844 12,700", "#E23C2E") + P("390,560 390,844 364,844 378,700", "#C92D22") + P("0,844 390,844 364,818 200,832 26,818", "#F0503E"), None, ""), f"{ABS} left: 0; top: 0; pointer-events: none; {A('rattle')}")


def tp(on, label): return box(thumb(on) + txt(label, 25 if on else 18, 800, WHITE, f"{ABS} left: 0; right: 0; top: {52 if on else 56}px; text-align: center; font-style: italic; text-shadow: 0 2px 0 {INK}"), f"{ABS} left: 120px; bottom: 62px; width: 150px; pointer-events: none")


def call(t, tone): return box(row(txt(t, 30, 800, TONE[tone][4], "font-style: italic"), 0, f"height: 54px; padding: 0 26px; white-space: nowrap; background: {face(tone)}; clip-path: {CUT_S}; {A(('slam', .3), ('beat', .8))}"), f"{ABS} left: 0; right: 0; top: 262px; display: flex; justify-content: center; pointer-events: none")


def when(n, inner, ph): return f'<sc-if value="{{{{ {n} }}}}" hint-placeholder-val="{{{{ {ph} }}}}">{inner}</sc-if>'


add("Yaris", "Yarış: gaz", photo("sehir_race.jpg", extra=A("zoom")) + pad + when("off", hud(4, "Öndeki 14 m", [38, 44, 60, 26, 51], 740, "live", 4, 9) + tp(False, "Basılı tut"), "true")
    + when("on", hud(4, "Öndeki 11 m", [40, 45, 61, 28, 52], 712, "live", 3, 6, True) + edge + tp(True, "FREN"), "false"), js=hold)
add("Yaris_drift", "Yarış: fren ve drift", photo("kar_race.jpg", extra=A("zoom")) + hud(4, "Öndeki 5 m", [68, 73, 88, 81, 56], 330, 112, 3, 7, True, {"#FFC928": "#2C7DA0", "#8E3FC9": "#F2A33A", "#4B78E8": "#7CC4E8", "#EDF2FF": "#FFD84A"}) + edge + call("DRIFT!", "yellow") + tp(True, "FREN"))

# 8 duraklat
add("Duraklat", "Duraklat", photo("col_race.jpg") + box("", f"{ABS} inset: 0; background: rgba(20,25,52,.72); {A('fade')}")
    + panel(col(col(txt("DURAKLATILDI", 32, 800, WHITE, "font-style: italic; text-align: center", "h1") + txt("Çöl, bölüm 4", 17, 500, MUTED, "text-align: center"), 2)
                + row(ibtn("sound", "Ses efektleri", s=64, tone="blue", isize=32) + ibtn("music", "Müzik", s=64, tone="blue", isize=32) + ibtn("buzz", "Titreşim", s=64, tone="blue", isize=32), 16, "justify-content: center")
                + btn(ico("home", 24) + "GARAJA DÖN", "Main.dc.html", "blue", 62, size=22) + btn(ico("retry", 24) + "YENİDEN BAŞLA", "Geri_sayim.dc.html", "blue", 62, size=22) + btn("DEVAM ET", "Yaris.dc.html", h=76, size=30), 14), "26px 20px 20px", f"{ABS} left: 20px; right: 20px; bottom: 40px; {A('up', .1)}"))


# 9-10 sonuç
def table(rows):
    o = ""
    for i, (n, c, t) in enumerate(rows):
        me = n == "Sen"; k = INK if me else WHITE
        o += row(txt(str(i + 1), 20, 800, k, "width: 20px; font-style: italic") + svg(16, 20, P("0,3 9,0 16,10 9,20 0,17", c)) + txt(n, 18, 800 if me else 500, k, "flex: 1") + txt(t, 17, 700, k), 12, f"height: 38px; padding: 0 16px; background: {face('yellow') if me else '#242C57' if i % 2 else '#1E254B'}; clip-path: {CUT_S}; {A('lft' if i % 2 else 'rgt', .5 + i * .09)}")
    return col(o, 4)


import random
rr = random.Random(4); conf = ""
for i in range(46): x, y, s = rr.randint(0, 390), rr.randint(0, 440), rr.randint(6, 14); conf += P(f"{x},{y} {x + s},{y + rr.randint(-6, 6)} {x + rr.randint(0, s)},{y + s}", rr.choice(["#FFC928", "#E23C2E", "#3CCB8B", "#4BA6F5", "#FFFFFF"])).replace("<polygon ", f'<polygon style="transform-box: fill-box; transform-origin: center; animation: fall {rr.uniform(1.1, 2.2):.2f}s cubic-bezier(.2,.7,.4,1) {rr.uniform(.2, 1.1):.2f}s backwards" ')


def earn(v, extra=""): return row(box(ico("coin", 40), A(("pop", 1), ("flip", 1.5))) + col(txt("Kazanç", 16, 500, MUTED) + txt(v, 30, 800, "#FFDC5C", "line-height: 1"), 2) + extra, 12)


add("Kazandin", "Kazandın", photo("sehir_low.jpg", "50% 50%", A("zoom")) + scrim(420, 560, .94) + svg(390, 460, conf, None, f"{ABS} left: 0; top: 0;")
    + col(box(gem("1", 128, "yellow"), f"filter: drop-shadow(0 7px 0 #1A1F3A); {A(('slam', .1), ('bob', .6))}") + txt("KAZANDIN!", 50, 800, WHITE, f"font-style: italic; text-shadow: 0 4px 0 {INK}; {A('pop', .35)}", "h1") + chipt("Bölüm 7, süre 41,8 sn", WHITE), 6, f"{ABS} left: 0; right: 0; top: 60px; align-items: center")
    + col(table([("Sen", CARS[0][1], "41,8 sn"), ("Usta", CARS[1][1], "+0,6"), ("Atak", CARS[2][1], "+1,9"), ("Dengeli", CARS[3][1], "+2,4"), ("Yavaş", CARS[4][1], "+5,1")])
          + row(earn("+640") + txt("Yeni bölüm açıldı!", 17, 700, "#5BE0A2", "text-align: right; margin-left: auto"), 8, "padding: 2px 4px")
          + btn("SONRAKİ BÖLÜM", "Geri_sayim.dc.html", h=76, size=29, extra=A(("up", 1.0), ("beat", 1.8))) + row(btn("TEKRAR", "Geri_sayim.dc.html", "blue", 56, "flex: 1", 20) + btn("GARAJ", "Main.dc.html", "blue", 56, "flex: 1", 20), 10), 12, f"{ABS} left: 16px; right: 16px; bottom: 30px"))
add("Yenildin", "Yenildin", photo("col_low.jpg", "50% 50%", A("zoom")) + scrim(420, 600, .95)
    + col(gem("3", 104, "ice") + txt("İYİ YARIŞ", 44, 800, WHITE, f"font-style: italic; text-shadow: 0 4px 0 {INK}; {A('pop', .35)}", "h1") + chipt("Birinciye 1,9 sn kaldı"), 6, f"{ABS} left: 0; right: 0; top: 60px; align-items: center")
    + col(table([("Usta", CARS[1][1], "40,2 sn"), ("Atak", CARS[2][1], "+0,7"), ("Sen", CARS[0][1], "+1,9"), ("Dengeli", CARS[3][1], "+2,8"), ("Yavaş", CARS[4][1], "+4,6")]) + earn("+210")
          + panel(row(ico("tire", 46) + col(txt("Virajda kayıyorsun", 18, 700) + txt("Lastik Sv 4, sonraki Sv 5", 15, 500, MUTED), 2, "flex: 1") + btn(ico("coin", 18) + "360", None, "green", 52, "width: 96px", 20, 'aria-label="Lastik yükselt, 360"', 5, CUT_S), 12), "12px 12px 12px 16px", A(('up', 1.1), ('beat', 1.8)))
          + btn("TEKRAR DENE", "Geri_sayim.dc.html", h=76, size=30, extra=A("up", 1.0)) + btn("GARAJ", "Main.dc.html", "blue", 56, size=20), 12, f"{ABS} left: 16px; right: 16px; bottom: 30px"))

# 11 yeni dünya
import math
rays = "".join(P(f"195,330 {195 + math.cos(a) * 700:.0f},{330 + math.sin(a) * 700:.0f} {195 + math.cos(a + .2) * 700:.0f},{330 + math.sin(a + .2) * 700:.0f}", "#6FBCE0" if i % 2 else "#4FA3CC") for i, a in enumerate(k * 6.2832 / 16 for k in range(16)))
add("Yeni_dunya", "Yeni dünya", svg(390, 844, P("0,0 390,0 390,844 0,844", "#3A8AB4") + f'<g style="transform-origin: 195px 330px; {A("turn")}">{rays}</g>', None, f"{ABS} left: 0; top: 0;") + txt("YENİ DÜNYA", 24, 800, INK, f"{ABS} left: 0; right: 0; top: 78px; text-align: center; letter-spacing: 1.5px")
    + txt("KAR", 92, 800, WHITE, f"{ABS} left: 0; right: 0; top: 102px; text-align: center; font-style: italic; line-height: 1; text-shadow: 0 6px 0 {INK}; {A('slam', .55)}", "h1") + f'<img src="img/island_kar.png" alt="" style="{ABS} left: 5px; top: 200px; width: 380px; height: 342px; object-fit: contain; {A(("drop", .2), ("bob", 1))}">'
    + panel(col(row(ico("speed", 34) + txt("Yol kaygan, erken fren yap", 18, 700), 12) + row(ico("flag", 34) + txt("10 yeni bölüm, 5 yeni araç", 18, 700), 12), 12), "18px 20px", f"{ABS} left: 16px; right: 16px; bottom: 126px; {A('up', .8)}") + btn("KAR'A GEÇ", "Bolumler.dc.html", h=76, size=30, extra=f"{ABS} left: 16px; right: 16px; bottom: 36px; {A(('up', .95), ('beat', 1.6))}"))


# 12 ayarlar
def tog(k, on=None): return f'<button type="button" onClick="{{{{ {k}.flip }}}}" aria-label="{{{{ {k}.label }}}}" style="position: relative; width: 84px; height: 48px; flex: none; padding: 0; border: 0; cursor: pointer; clip-path: {CUT_S}; background: {{{{ {k}.bg }}}}"><span style="position: absolute; top: 4px; left: {{{{ {k}.x }}}}; width: 38px; height: 38px; transition: left .18s cubic-bezier(.3,1.6,.5,1)">{gem("", 38, "ice")}</span></button>'
js = """state = { ses: true, muzik: true, titresim: false, dil: 'tr' };
renderVals() {
const N = { ses: 'Ses efektleri', muzik: 'Müzik', titresim: 'Titreşim' }, o = {};
for (const k in N) o[k] = { flip: () => this.setState({ [k]: !this.state[k] }), label: N[k] + (this.state[k] ? ': açık' : ': kapalı'), bg: this.state[k] ? '#2BB478' : '#46539A', x: this.state[k] ? '42px' : '4px' };
const t = this.state.dil === 'tr';
return { ...o, tr: () => this.setState({ dil: 'tr' }), en: () => this.setState({ dil: 'en' }), trBg: t ? '#FFC928' : '#323D7A', enBg: t ? '#323D7A' : '#FFC928', trC: t ? '#1A1F3A' : '#FFFFFF', enC: t ? '#FFFFFF' : '#1A1F3A' };
}"""
seg = lambda k, t: f'<button type="button" onClick="{{{{ {k} }}}}" style="flex: 1; height: 54px; border: 0; cursor: pointer; font-family: inherit; font-size: 20px; font-weight: 700; clip-path: {CUT_S}; background: {{{{ {k}Bg }}}}; color: {{{{ {k}C }}}}">{t}</button>'
add("Ayarlar", "Ayarlar", facets(390, 844, ["#2A3468", "#2D3870", "#27305F", "#303C78"], 11) + top(row(ibtn("back", "Geri", "Main.dc.html") + txt("AYARLAR", 28, 800, WHITE, "font-style: italic", "h2"), 12), "") + box(logo(190), f"{ABS} left: 0; right: 0; top: 150px; {A('pop', .1)}")
    + col("".join(panel(row(ico(i, 34) + txt(n, 21, 700, WHITE, "flex: 1") + tog(k), 14), "16px 16px 16px 20px") for i, n, k in (("sound", "Ses efektleri", "ses"), ("music", "Müzik", "muzik"), ("buzz", "Titreşim", "titresim"))) + panel(col(txt("Dil", 21, 700) + row(seg("tr", "Türkçe") + seg("en", "English"), 10), 12), "18px 20px 20px"), 12, f"{ABS} left: 16px; right: 16px; bottom: 60px"), js=js)

# 13 parça sayfası
lab = lambda t: txt(t, 18, 700, "#4A5590", "", "h2")
sw = lambda c, n: col(box("", f"height: 64px; background: {c}; clip-path: {CUT_S}") + txt(n, 15, 700, INK), 6, "flex: 1")
sec = lambda t, inner: col(lab(t) + inner, 14)
icons = "coin accel speed tire income gear world map pause play back retry home lock check flag sound music buzz next bulb".split()
grid = box("".join(box(ico(n, 44), f"height: 76px; display: flex; align-items: center; justify-content: center; background: #242C57; clip-path: {CUT_S}") for n in icons), "display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 8px")
MARK = P("50,2 98,88 50,62", "#FFC928") + P("50,2 2,88 50,62", "#FFE58A") + P("2,88 50,62 98,88", "#E09A00") + P("40,88 60,88 57,66 66,50 55,40 48,52 43,64", INK) + P("50,2 59,18 41,18", "#E23C2E")
app = lambda s: box(facets(s, s, ["#3B478A", "#323D7A", "#46539A"], 2, 3, 3) + svg(int(s * .74), int(s * .68), MARK, "0 0 100 92", f"position: absolute; left: {int(s * .13)}px; top: {int(s * .14)}px;"), f"position: relative; width: {s}px; height: {s}px; overflow: hidden; border-radius: {int(s * .22)}px; flex: none")
left = col(txt("Arayüz parçaları", 40, 800, INK, "font-style: italic", "h1")
           + sec("Renk", row(sw("#1A1F3A", "Zemin") + sw("#2B3363", "Panel") + sw("#FFC928", "Ana eylem") + sw("#E23C2E", "Fren") + sw("#3CCB8B", "Kazanç"), 10))
           + sec("Düğme", col(btn("YARIŞ", h=76, size=32) + row(btn("GARAJ", None, "blue", 60, "flex: 1", 22) + btn("YÜKSELT", None, "green", 60, "flex: 1", 22) + btn("ÇIK", None, "red", 60, "flex: 1", 22), 10), 10))
           + sec("Yazı: Kanit", row(txt("KAZANDIN!", 44, 800, INK, "font-style: italic") + txt("Öndeki 14 m", 24, 700, INK) + txt("Geçmek için 1. ol", 18, 500, INK), 22, "align-items: baseline"))
           + sec("Hız göstergesi: başlangıç, tam gaz, fren", row(gauge(38, 1, 3) + gauge(148, 4, 9) + gauge(96, 3, 6, True), 18)), 28, "width: 560px")
right = col(sec("Simgeler", grid) + sec("Sıra ve bölüm taşları", row(gem(1, 92, "yellow", "/5") + gem(3, 92, "ice", "/5") + gem(6, 70, "green") + gem(7, 84, "yellow") + gem(8, 70, "blue"), 14, f"padding: 12px 18px; background: #242C57; clip-path: {CUT_S}"))
            + sec("Yarış çizgisi ve para", row(box(prog([38, 60, 30, 47, 22], 740), f"padding: 10px 18px 12px; background: #242C57; clip-path: {CUT_S}") + coin("2.450"), 18))
            + sec("Uygulama simgesi", row(app(132) + app(84) + app(52), 18, "align-items: flex-end")), 28, "width: 536px")
add("Parcalar", "Arayüz parçaları", facets(1240, 900, ["#EEF2FC", "#E8EDFA", "#F3F6FE", "#E3E9F8"], 6, 11, 8) + box(left + right, f"{ABS} left: 48px; top: 40px; display: flex; gap: 48px"), live=False, w=1240, h=900)

# dosyalar, tuval dizini ve yerel önizleme
ROWS = [("Menü", ["Main", "Acilis", "Dunyalar", "Bolumler", "Ayarlar"]), ("Yarış", ["Geri_sayim", "Yaris", "Yaris_drift", "Duraklat"]), ("Sonuç", ["Kazandin", "Yenildin", "Yeni_dunya"]), ("Parçalar", ["Parcalar"])]
boards, notes, order, y = {}, {}, [], 0
for j, (t, names) in enumerate(ROWS):
    notes[f"r{j}"] = {"x": 0, "y": y - 240, "text": t, "kind": "title1", "maxW": 1240}
    for i, n in enumerate(names):
        src, w, h, title, live = PAGES[n]; f = n + ".dc.html"; (OUT / f).write_text(src, encoding="utf8"); order.append(f)
        boards[f] = {"x": i * (w + 80), "y": y, "w": w, "h": h, "title": title, **({"is_interactive": True} if live else {})}
    y += 844 + 400
(OUT / "canvas.json").write_text(json.dumps({"v": 3, "createdOnFiles": {"v": 1, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}, "title": "Apex Brake mobil arayüz", "launch": {"view": "canvas"}, "pages": [], "boards": boards, "order": order, "notes": notes, "designSystems": []}, ensure_ascii=False, indent=1), encoding="utf8")
print(len(order), "ekran", sum((OUT / f).stat().st_size for f in order) // 1024, "KB")
