"""Low-poly çevre modelleri için üreteç; Part'ı carkit'ten alır. mm, üst +Z, yola bakan ön yüz -Y, taban z = 0, merkez orijin.
Bir dünya için ArtSource/<dünya>/props/props.py: her model Prop döndüren bir işlev, sonda ALL ve main(...)."""
import os, math, sys
from carkit import Part, mover
HERO, BIG, SMALL = 2500, 1200, 400   # üçgen sınırları (tasarım dokümanı §4)

def ngon(r, n=8, cx=0, cy=0, ph=0.5):
    """Birim çokgen 3, yarıçap 2 basamak: çarpım 5 basamakta tam kalır; ölçeklenmiş iki çokgenin kenarları tam paralel olur, yüzler bükülmez."""
    r, cx, cy = round(r, 2), round(cx, 5), round(cy, 5)
    return [(cx+r*round(math.cos(2*math.pi*(i+ph)/n), 3), cy+r*round(math.sin(2*math.pi*(i+ph)/n), 3)) for i in range(n)]
def box2(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def spread(n, lo, hi): return [lo+(hi-lo)*(i+.5)/n for i in range(n)]

RESERVED = {"base", "frame", "check", "part", "joint", "use", "param", "place", "cut", "loft", "mirror", "sketch", "color", "material"}   # Partdown'da kullanılan sözcükler

class PropPart(Part):
    def nm(s, n): return super().nm(n+"_shape" if n in RESERVED else n)
    def cyl(s, n, r, z0, z1, k=8, cx=0, cy=0, note=""): return s.pz(n, ngon(r, k, cx, cy), z0, z1, note=note)
    def cone(s, n, r0, z0, r1, z1, k=8, cx=0, cy=0, note=""):
        """Kesik koni; aynı çokgenin ölçeklenmişi olduğu için kenarlar paralel, yüzler düz kalır."""
        return s.loft(n, f"xy({z0:g})", ngon(r0, k, cx, cy), f"xy({z1:g})", ngon(r1, k, cx, cy), note=note)
    def taper(s, n, lo, z0, hi, z1, note=""):
        """Dikdörtgenden dikdörtgene daralan kütle; lo ve hi = (x0, x1, y0, y1)."""
        return s.loft(n, f"xy({z0:g})", box2(*lo), f"xy({z1:g})", box2(*hi), note=note)

    steel = False
    def text(s):
        """Direk ve ayaklar çelik sayılır: 3D Builds'in önizlemesinde kendi ağırlığıyla eğilmesinler. Şekil değişmez."""
        t = super().text()
        return t.replace('material "ABS"', 'material "Steel 1018"').replace("made by injection_mold\n  or made by print, material \"PLA\"", "made by weld") if s.steel else t

class Prop:
    move = mover
    # tough: "solid" kırılmaz | "break" araç çarpınca parçalanır | "topple" devrilir ve parçalanır | "burst" patlar (varil, tank, balon, balkabağı)
    def __init__(s, key, title, limit, tough="solid"): s.key, s.title, s.limit, s.parts, s.tough = key, title, limit, {}, tough
    def part(s, name, title, color, steel=False):
        assert name not in RESERVED and name not in s.parts, name
        s.parts[name] = PropPart(f"{s.title}: {title}", color); s.parts[name].steel = steel; return s.parts[name]
    def bars(s, name, title, color, xs, zs, w, h, y0, y1, axis="y"):
        """Yapının içinden geçen çubuklar: tek kutu (12 üçgen) iki karşı cephede birer pencere verir.
        axis="x" yan cepheler içindir; kesişmesinler diye iki eksen ayrı parçalara konur."""
        p = s.part(name, title, color)
        for i, z in enumerate(zs):
            for x in xs:
                q = [(x-w/2, z), (x+w/2, z), (x+w/2, z+h), (x-w/2, z+h)]
                (p.py if axis == "y" else p.px)("window", q, y0, y1, note="Karşılıklı pencereler" if i == 0 and x == xs[0] else "")
        return p
    def write(s, d):
        for n, p in s.parts.items(): open(os.path.join(d, f"{s.key}_{n}.part.txt"), "w", encoding="utf-8", newline="\n").write(p.text())
        r = next(iter(s.parts))
        L = ["partdown 2", f'assembly "{s.title}" {{'] + [f'  use {n} = part("{s.key}_{n}.part")' for n in s.parts] + [""]
        L += [f"  joint {n}_joint = fixed({r}.base, {n}.base, same_way: true)" for n in s.parts if n != r]
        open(os.path.join(d, f"{s.key}.asm.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L+["}", ""]))

def main(ALL, title, places):
    """python props.py <project klasörü> : parçaları, montajları ve yan yana yerleşimi yazar. places: anahtar → (x, y)."""
    d = sys.argv[1]; ps = [f() for f in ALL]; k0 = ps[0]; r0 = next(iter(k0.parts)); x0, y0 = places[k0.key]
    for p in ps: p.write(d)
    L = ["partdown 2", f'assembly "{title}" {{'] + [f'  use {p.key} = assembly("{p.key}.asm")' for p in ps] + [""]
    for p in ps[1:]:
        x, y = places[p.key]
        L.append(f"  joint {p.key}_place = fixed({k0.key}.{r0}.base, {p.key}.{next(iter(p.parts))}.base, same_way: true, offset_a: place(origin: [{x-x0}, {y-y0}, 0], z: [0, 0, 1], x: [1, 0, 0]))")
    open(os.path.join(d, "main.asm.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L+["}", ""]))
