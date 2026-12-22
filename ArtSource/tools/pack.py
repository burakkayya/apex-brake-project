"""Kullanım: python ArtSource/tools/pack.py <dünya>/cars  ya da  <dünya>/props
stl/ → <araç>.obj + ortak palette.mtl + manifest.json. Metre; sağ elli OBJ, ön +Z, üst +Y. Yüzler düz gölgelenir."""
import struct, os, json, sys
from collections import defaultdict
sys.dont_write_bytecode = True
T = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(os.path.dirname(T), *sys.argv[1].split("/"))
sys.path[:0] = [T, D]
KIND = os.path.basename(D)
ALL = __import__(KIND).ALL   # cars.py ya da props.py
from simplify import simplify
def read(p):
    b = open(p, "rb").read(); n = struct.unpack_from("<I", b, 80)[0]
    return [[struct.unpack_from("<3f", b, 84+50*i+12+12*k) for k in range(3)] for i in range(n)]
def load(p):
    ts, raw = simplify(read(p))
    if raw: print("  sadeleşmedi:", os.path.basename(p))
    return ts
def vol(ts): return sum(t[0][0]*(t[1][1]*t[2][2]-t[1][2]*t[2][1])-t[0][1]*(t[1][0]*t[2][2]-t[1][2]*t[2][0])+t[0][2]*(t[1][0]*t[2][1]-t[1][1]*t[2][0]) for t in ts)/6
def area2(t):
    a, b, c = t; u = [b[i]-a[i] for i in range(3)]; v = [c[i]-a[i] for i in range(3)]
    n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); return sum(x*x for x in n)**.5
def closed(ts):
    e = defaultdict(int); q = lambda p: tuple(round(x, 2) for x in p)
    for t in ts:
        for k in range(3): a, b = q(t[k]), q(t[(k+1) % 3]); e[(a, b)] += 1; e[(b, a)] -= 1
    return all(v == 0 for v in e.values())
if __name__ == "__main__":
    man = {"axes": "OBJ sağ elli: sağ -X, üst +Y, ön +Z, metre (Unity içe aktarımı X'i çevirir: sağ +X)", KIND: {}}; mats = {}
    for f in ALL:
        c = f(); body = {n: load(f"{D}/stl/{c.key}_{n}.stl") for n in c.parts}
        mv = getattr(c, "moves", {}); own = {p for m in mv.values() for p in m["parts"]}
        objs = [("body", {n: t for n, t in body.items() if n not in own}, 0, 0, 0, 1)]+[(o, {p: body[p] for p in m["parts"]}, 0, 0, 0, 1) for o, m in mv.items()]; wheel = {}
        if KIND == "cars":
          wheel = {n: load(f"{D}/stl/{c.key}_{n}.stl") for n in ("tire", "rim")}
          for w, sx, y in (("FL",1,-c.WB),("FR",-1,-c.WB),("RL",1,c.WB),("RR",-1,c.WB)): objs.append((f"wheel_{w}", wheel, sx*c.HX, y, c.R, sx))
        for n, ts in list(body.items())+list(wheel.items()):
            v0 = vol(read(f"{D}/stl/{c.key}_{n}.stl"))
            if abs(vol(ts)-v0) > 2e-4*abs(v0): print("  HACİM FARKI", c.key, n, v0, vol(ts))
        out, vi, info, total = [f"mtllib palette.mtl"], {}, {}, 0; verts = []
        faces = []
        for name, ps, ox, oy, oz, s in objs:
            faces.append(f"o {name}")
            for pn, ts in ps.items():
                col = (c.parts.get(pn) or getattr(c, pn)).color
                m = "paint" if pn == "paint" and KIND == "cars" else "c_" + col[1:]; mats[m if m != "paint" else "paint"] = col
                faces.append(f"usemtl {m}")
                k = 0
                for t in ts:
                    if area2(t) < 1e-3: continue
                    ids = []
                    for x, y, z in t:
                        # kaynak: ön -Y iken aracın solu +X, sağı -X
                        X, Y, Z = s*x+ox, s*y+oy, z+oz
                        v = (round(X/1000, 5), round(Z/1000, 5), round(-Y/1000, 5))
                        if v not in vi: vi[v] = len(vi)+1; verts.append("v %g %g %g" % v)
                        ids.append(vi[v])
                    faces.append("f %d %d %d" % tuple(ids)); k += 1
                info[f"{name}/{pn}"] = {"tris": k, "color": col, "closed": closed(ts)}; total += k
        open(f"{D}/{c.key}.obj", "w", encoding="utf-8", newline="\n").write("\n".join(out+verts+faces)+"\n")
        if KIND == "props" and total > c.limit: print("  SINIR AŞILDI", c.key, total, ">", c.limit)
        man[KIND][c.key] = {"title": c.title, "tris": total, **({"wheel_radius_m": c.R/1000} if KIND == "cars" else {"limit": c.limit, "tough": c.tough}), "moves": {o: {k: ([round(v[0]/q, 5), round(v[2]/q, 5), round(-v[1]/q, 5)] if (q := {"pivot": 1000, "axis": 1}.get(k)) else v) for k, v in m.items() if k != "parts"} for o, m in mv.items()}, "parts": {k: v for k, v in info.items() if not k.startswith("wheel_") or k.startswith("wheel_FL")}}
        print(c.key, total, "acik:", [k for k, v in info.items() if not v["closed"]], {k: v["tris"] for k, v in info.items() if "wheel_F" not in k or "FL" in k})
    with open(f"{D}/palette.mtl", "w", newline="\n") as h:
        for m, col in sorted(mats.items()): h.write("newmtl %s\nKd %.4f %.4f %.4f\nd 1\n" % ((m,)+tuple(int(col[i:i+2], 16)/255 for i in (1, 3, 5))))
    json.dump(man, open(f"{D}/manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
