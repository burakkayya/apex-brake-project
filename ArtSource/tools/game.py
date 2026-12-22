"""ArtSource/<dünya>/{cars,props}/*.obj → Assets/_Game/Art/Worlds/<dünya>/ (tek malzeme, tek palet dokusu, düz normaller).
Kullanım: python ArtSource/tools/game.py [dünya ...]   Sınır aşan ya da bozuk model paketi durdurur."""
import json, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]; SRC = ROOT/"ArtSource"; OUT = ROOT/"Assets/_Game/Art/Worlds"
CELL, GRID = 8, 16   # 128×128 doku; hücreler arası siyah çizgi CarPaint'in boyayı komşu renge taşırmasını önler
WHEELS = {"wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR"}

def read(p):
    V, F, o, m = [], [], "body", None
    for l in p.read_text(encoding="utf8").splitlines():
        q = l.split()
        if not q: continue
        if q[0] == "v": V.append(tuple(map(float, q[1:4])))
        elif q[0] == "o": o = q[1]
        elif q[0] == "usemtl": m = q[1]
        elif q[0] == "f": F.append((o, m, [V[int(x.split("/")[0])-1] for x in q[1:4]]))
    return F
def normal(t):
    a, b, c = t; u = [b[i]-a[i] for i in range(3)]; v = [c[i]-a[i] for i in range(3)]
    n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); l = sum(x*x for x in n)**.5
    return tuple(x/l for x in n) if l > 1e-12 else None

def world(w):
    cells, colors = {}, []
    def uv(key, hexc):
        if key not in cells: cells[key] = len(colors); colors.append(hexc)
        i = cells[key]; assert i < GRID*GRID, "palet dolu"
        return ((i % GRID+.5)/GRID, 1-(i//GRID+.5)/GRID)
    cat = {"world": w, "palette": "palette.png", "cars": [], "props": []}
    for m in sorted((OUT/w/"Cars").glob("*_manifest.json")):   # elle hazırlanan LOD'lu oyuncu aracı (Magma): dosyalarına dokunulmaz, katalogda ilk sırada
        h = json.loads(m.read_text(encoding="utf8")); P = [tuple(map(float, l.split()[1:4])) for l in (m.parent/h["lods"][0]["file"]).read_text(encoding="utf8").splitlines() if l.startswith("v ")]
        cat["cars"].append({"key": h["key"], "title": h["title"], "tris": h["lods"][0]["tris"], "size": [round(max(q[i] for q in P)-min(q[i] for q in P), 2) for i in range(3)], "paint": h["materials"]["paint"]["color"],
            "paintSeedUv": h["paintSeedUv"], "wheelRadius": h["wheelRadius"], "palette": "Cars/"+h["palette"], "manifest": "Cars/"+m.name, "lods": [{k: l[k] for k in ("file", "tris")} for l in h["lods"]]})
    for kind, folder in (("cars", "Cars"), ("props", "Props")):
        d = SRC/w/kind
        if not (d/"manifest.json").exists(): continue
        man = json.loads((d/"manifest.json").read_text(encoding="utf8"))[kind]
        for key, info in man.items():
            F = read(d/f"{key}.obj"); lim = 4500 if kind == "cars" else info["limit"]
            assert 0 < len(F) <= lim, f"{w}/{key}: {len(F)} üçgen, sınır {lim}"
            objs = list(dict.fromkeys(f[0] for f in F))
            if kind == "cars": assert set(objs) == WHEELS | {"body"} | set(info.get("moves", {})), (key, objs)
            pts = [p for f in F for p in f[2]]; lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
            assert abs(lo[1]) < .03, f"{w}/{key}: taban y={lo[1]}"
            v, vt, vn, body = {}, {}, {}, []
            idx = lambda D, k: D.setdefault(k, len(D)+1)
            last = None; paint = None
            for o, m, t in F:
                n = normal(t)
                if n is None: continue
                if m == "paint": paint = next(v["color"] for k, v in info["parts"].items() if k.endswith("/paint"))[1:]; c = uv(("paint", key), paint)
                else: c = uv(m, m[2:])
                if o != last: body += [f"o {o}", f"usemtl {w}"]; last = o
                ti, ni = idx(vt, c), idx(vn, tuple(round(x, 4) for x in n))
                body.append("f "+" ".join(f"{idx(v, p)}/{ti}/{ni}" for p in t))
            q = OUT/w/folder/f"{key}.obj"; q.parent.mkdir(parents=True, exist_ok=True)
            q.write_text("\n".join([f"mtllib ../{w}.mtl"]+["v %g %g %g" % p for p in v]+["vt %g %g" % p for p in vt]+["vn %g %g %g" % p for p in vn]+body)+"\n", encoding="utf8", newline="\n")
            e = {"key": key, "title": info["title"], "tris": len(F), "size": [round(hi[i]-lo[i], 2) for i in range(3)]}
            if info.get("moves"): e["moves"] = info["moves"]
            if kind == "props": e["tough"] = info.get("tough", "solid"); e["limit"] = info["limit"]
            if kind == "cars": assert paint, key; e |= {"paint": "#"+paint, "paintSeedUv": uv(("paint", key), paint), "wheelRadius": info["wheel_radius_m"]}
            cat[kind].append(e)
    im = Image.new("RGB", (CELL*GRID,)*2)
    for i, c in enumerate(colors): im.paste(tuple(int(c[k:k+2], 16) for k in (0, 2, 4)), (i % GRID*CELL, i//GRID*CELL, i % GRID*CELL+CELL-1, i//GRID*CELL+CELL-1))
    im.save(OUT/w/"palette.png")
    (OUT/w/f"{w}.mtl").write_text(f"newmtl {w}\nKd 1 1 1\nmap_Kd palette.png\n", encoding="utf8", newline="\n")
    (OUT/w/"catalog.json").write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
    print(w, len(cat["cars"]), "araç", len(cat["props"]), "çevre", len(colors), "renk", [e["tris"] for e in cat["cars"]+cat["props"]])
for w in sys.argv[1:] or sorted(d.name for d in SRC.iterdir() if (d/"cars/manifest.json").exists()): world(w)
