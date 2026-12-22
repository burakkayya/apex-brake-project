"""Low-poly araçlar için Partdown üreteci. mm; ön -Y, üst +Z. Her renk bölgesi ayrı bir .part dosyasıdır."""
import os, math

def P(pts): return "[" + ", ".join(f"[{round(a,5):.10g}, {round(b,5):.10g}]" for a, b in pts) + "]"
def octa(cy, cz, r, floor=None, n=10):
    """Teker davlumbazı: üstü çokgen, altı düz inen kemer."""
    pts = [(cy + r*math.cos(math.pi*i/(n-2)), cz + r*math.sin(math.pi*i/(n-2))) for i in range(n-1)]
    f = -200 if floor is None else floor
    return [(cy + r, f)] + pts + [(cy - r, f)]
def rect(x, y0, y1): return [(-x, y0), (x, y0), (x, y1), (-x, y1)]

class Part:
    def __init__(s, title, color): s.title, s.color, s.l, s.n, s.faces = title, color, [], set(), []
    def nm(s, n):
        k, i = n, 2
        while k in s.n: k, i = f"{n}_{i}", i+1
        s.n.add(k); return k
    def note(s, t):
        if t: s.l.append(f"  // {t}")
    def _ex(s, n, plane, poly, h, mir, note):
        n = s.nm(n); s.note(note)
        s.l += [f"  sketch {n}_plan on {plane} {{ outline = polygon({P(poly)}) }}", f"  {n} = extrude({n}_plan, {h:g})"]
        if mir: s.l.append(f"  {n}_m = mirror({n}, across: yz)")
        return n
    def px(s, n, poly, x0, x1, mir=False, note=""): return s._ex(n, f"yz({x0:g})", poly, x1-x0, mir, note)
    def py(s, n, poly, y0, y1, mir=False, note=""): return s._ex(n, f"xz({-y1:g})", poly, y1-y0, mir, note)
    def pz(s, n, poly, z0, z1, mir=False, note=""): return s._ex(n, f"xy({z0:g})", poly, z1-z0, mir, note)
    def box(s, n, x0, x1, y0, y1, z0, z1, mir=False, note=""):
        return s.pz(n, [(x0,y0),(x1,y0),(x1,y1),(x0,y1)], z0, z1, mir, note)
    def loft(s, n, pa, a, pb, b, mir=False, note="", cut=False):
        n = s.nm(n); s.note(note)
        s.l += [f"  sketch {n}_low on {pa} {{ outline = polygon({P(a)}) }}", f"  sketch {n}_high on {pb} {{ outline = polygon({P(b)}) }}"]
        s.l.append(f"  {n} = cut(loft: [{n}_low, {n}_high])" if cut else f"  {n} = loft([{n}_low, {n}_high])")
        if mir: s.l.append(f"  {n}_m = mirror({n}, across: yz)")
        return n
    def inside(s, n, plane, polys, note=""):
        n = s.nm(n); s.note(note)
        polys = polys if isinstance(polys[0], list) else [polys]
        s.l.append(f"  sketch {n}_view on {plane} {{")
        s.l += [f"    area{i} = polygon({P(p)})" for i, p in enumerate(polys)] + ["  }", f"  {n} = cut({n}_view, outside: true)"]
    def pocket_x(s, n, poly, x, depth, note=""):
        n = s.nm(n); s.note(note)
        s.l += [f"  sketch {n}_plan on yz({x:g}) {{ outline = polygon({P(poly)}) }}", f"  {n} = cut({n}_plan, depth: {depth:g})", f"  {n}_m = mirror({n}, across: yz)"]
    def text(s):
        return "\n".join(["partdown 2", f'part "{s.title}" {{', '  material "ABS"', f'  color "{s.color}"', "  made by injection_mold",
            '  or made by print, material "PLA"', ""] + s.l + ["", "  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])", "}", ""])

KINDS = {"spin", "swing", "hinge", "slide", "pulse", "flow"}
def mover(s, obj, parts, kind, pivot, axis, amount, speed=1.0, trigger="always"):
    """Adı geçen parçaları kendi nesnesi yapar; oyun onu canlandırır. pivot ve axis kaynak eksenlerinde (mm; ön -Y, üst +Z).
    spin: amount = derece/sn | swing: ± derece | hinge: olayda bu açıya devrilir | slide: axis boyunca ± mm | pulse: ± ölçek oranı | flow: yüzeyde akış, m/sn.
    speed: salınım/sn. trigger: "always" ya da "hit" (çarpınca) ya da "event" (dünya olayı)."""
    assert kind in KINDS and trigger in ("always", "hit", "event") and obj.isidentifier() and obj != "body", obj
    if not hasattr(s, "moves"): s.moves = {}
    for p in parts: assert p in s.parts and not any(p in m["parts"] for m in s.moves.values()), p
    s.moves[obj] = {"parts": list(parts), "kind": kind, "pivot": pivot, "axis": axis, "amount": amount, "speed": speed, "trigger": trigger}

class Car:
    WB, HX = 1300, 850
    move = mover
    def __init__(s, key, title): s.key, s.title, s.parts = key, title, {}
    def part(s, name, title, color):
        s.parts[name] = Part(f"{s.title}: {title}", color); return s.parts[name]
    def body(s, p, side, plan, front, note="Yan görünüşten ana gövde"):
        W = max(x for x, _ in plan) + 50
        p.px("body", side, -W, W, note=note)
        p.inside("plan_shape", "xy", plan, "Üstten bakışta burnu ve arkayı daraltır")
        p.inside("front_shape", "xz", front, "Önden bakışta omuz ve eşik pahları")
    def cabin(s, p, lo, zlo, hi, zhi, note="Tavana doğru daralan kabin"):
        s.cab = (lo, zlo, hi, zhi)
        p.loft("cabin", f"xy({zlo:g})", rect(*lo), f"xy({zhi:g})", rect(*hi), note=note)
    def flares(s, p, r0=600, r1=545, x0=800, x1=985, zc=430, floor=330, ys=(-1300, 1300), well=490, tops=(0, 0)):
        for i, y in enumerate(ys):
            e = tops[i]
            p.loft("front_flare" if i == 0 else "rear_flare", f"yz({x0})", octa(y, zc, r0+e, floor), f"yz({x1+e*0.6:g})", octa(y, zc, r1+e, floor), mir=True, note="İri çamurluk" if i == 0 else "")
        for i, y in enumerate(ys): p.pocket_x("wheel_well", octa(y, zc, well), 1150, 520, "Teker boşluğu" if i == 0 else "")
    def glass(s, color, screen, sides, t=14):
        lo, zlo, hi, zhi = s.cab
        g = lambda r: (r[0]+t, r[1]-t, r[2]+t)
        for name, title, plane, polys in (("screens", "ön ve arka cam", "xz", screen), ("windows", "yan camlar", "yz", sides)):
            q = s.part(name, title, color)
            q.loft("shell_outer", f"xy({zlo:g})", rect(*g(lo)), f"xy({zhi:g})", rect(*g(hi)), note="Kabinin biraz dışında cam kabuğu")
            q.inside("openings", plane, polys, "Yalnızca cam açıklıkları kalır")
            q.loft("cabin_space", f"xy({zlo:g})", rect(*lo), f"xy({zhi:g})", rect(*hi), cut=True, note="Cam kabinin üstüne oturur")
    def write(s, d):
        for n, p in s.parts.items(): open(os.path.join(d, f"{s.key}_{n}.part.txt"), "w", encoding="utf-8", newline="\n").write(p.text())
        r = next(iter(s.parts))
        L = ["partdown 2", f'assembly "{s.title}" {{'] + [f'  use {n} = part("{s.key}_{n}.part")' for n in s.parts]
        L += [f'  use tires = part("{s.key}_tire.part", copies: 4)', f'  use rims = part("{s.key}_rim.part", copies: 4)', ""]
        L += [f"  joint {n}_joint = fixed({r}.base, {n}.base, same_way: true)" for n in s.parts if n != r]
        L += ["  // FL, FR, RL, RR: jantların dışı dışarı bakar"]
        for i, (w, x, y) in enumerate((("fl",1,-s.WB),("fr",-1,-s.WB),("rl",1,s.WB),("rr",-1,s.WB))):
            L += [f"  joint {w} = fixed({r}.base, tires[{i}].base, same_way: true, offset_a: place(origin: [{x*s.HX}, {y}, {s.R}], z: [0, 0, 1], x: [{x}, 0, 0]))",
                  f"  joint {w}_rim = fixed(tires[{i}].base, rims[{i}].base, same_way: true)"]
        open(os.path.join(d, f"{s.key}.asm.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L + ["}", ""]))
        for p, n in ((s.tire, "tire"), (s.rim, "rim")): open(os.path.join(d, f"{s.key}_{n}.part.txt"), "w", encoding="utf-8", newline="\n").write(p.text())
    def wheels(s, r=430, w=260, rim_r=285, spokes=5, rim_color="#E9EDF2", style="spoke", hub=None):
        s.R = r; N = 16
        ng = lambda R, n=N, ph=0.5: [(R*math.cos(2*math.pi*(i+ph)/n), R*math.sin(2*math.pi*(i+ph)/n)) for i in range(n)]
        t = s.tire = Part(f"{s.title}: lastik", "#2B2D33"); h = w/2; b = 45
        t.loft("inner_shoulder", f"yz({-h:g})", ng(r-b), f"yz({-h+b:g})", ng(r), note="Lastiğin iç omzu")
        t.px("tread", ng(r), -h+b, h-b, note="Yere basan sırt")
        t.loft("outer_shoulder", f"yz({h-b:g})", ng(r), f"yz({h:g})", ng(r-b), note="Lastiğin dış omzu")
        n = t.nm("rim_seat"); t.note("Jant yuvası")
        t.l += [f"  sketch {n}_plan on yz({h:g}) {{ outline = polygon({P(ng(rim_r+18))}) }}", f"  {n} = cut({n}_plan, depth: 70)"]
        q = s.rim = Part(f"{s.title}: jant", rim_color)
        if style == "dish":
            q.loft("dish", f"yz({h-70:g})", ng(rim_r), f"yz({h-5:g})", ng(rim_r*0.62), note="Kapalı jant kapağı")
        else:
            q.px("barrel", ng(rim_r), h-70, h-58, note="Jant tabanı")
            k = spokes; pts = []
            for i in range(k):
                a = 2*math.pi*i/k
                for da, R in ((-0.42*math.pi/k, rim_r*0.97), (0.42*math.pi/k, rim_r*0.97), (math.pi/k, rim_r*0.36)):
                    pts.append((R*math.cos(a+da), R*math.sin(a+da)))
            q.px("spokes", pts, h-58, h-8, note="Yıldız kollar")
        q.px("hub", ng(70, 6), h-8 if style != "dish" else h-5, h+16, note="Göbek")
