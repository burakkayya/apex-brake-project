"""Dünya paketlerini oyunun okuduğu tek dosyaya yazar: Assets/_Game/Resources/Dunya/<dünya>.bytes
    python ArtSource/tools/unitypaket.py <yerleşim klasörü (aktar.py çıktısı)> [dünya ...]
İçerik: kullanılan modeller (köşe rengi, gölge payı, ışık sınıfı), beş araba, on bölümün yerleşimi ve göğü. Stüdyo sağ elli, Unity sol ellidir: x ters çevrilir."""
import io, json, struct, sys, zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]; YENI = ROOT / "ArtSource/yeni"; CIKTI = ROOT / "Assets/_Game/Resources/Dunya"
MOVE = {"spin": 1, "swing": 2, "hinge": 3, "slide": 4, "pulse": 5, "flow": 6}


class Yaz(io.BytesIO):
    def s(b, t): d = t.encode("utf8"); b.write(struct.pack("<H", len(d))); b.write(d)
    def f(b, *v): b.write(struct.pack(f"<{len(v)}f", *map(float, v)))
    def u8(b, v): b.write(struct.pack("<B", v))
    def u16(b, v): b.write(struct.pack("<H", v))
    def i(b, v): b.write(struct.pack("<i", v))


def sinif(rgb, w, araba):
    """0 düz, 1 cam, 2 lamba, 3 kor (lav), 4 neon ışıması olan canlı renk. Stüdyodaki renk kuralları (birikim.js camParlak, dunya.js glow)."""
    s = rgb / 255.; l = np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4); r, g, b = l.T
    ss = lambda a, c, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (c - a), 0, 1))
    o = np.zeros(len(l), np.uint8)
    o[(ss(1.35, 2., b / np.maximum(r, .004)) * ss(.26, .12, r) * (g <= b)) > .5] = 1
    if not araba:
        o[(r >= .90) & (g >= .78) & (b <= .76)] = 2
        if w in ("volkan", "yeralti"): o[(r >= .95) & (g <= .60) & (b <= .09)] = 3
    return o


def oku(yol, pal, w, araba, ao):
    """OBJ → parça adı: (konum, normal, renk+sınıf, gölge, dizin)"""
    L = yol.read_text("utf8").split("\n"); on = [l[:2] for l in L]
    al = lambda k: np.array(" ".join(l[2:] if k != "vt" and k != "vn" else l[3:] for l, p in zip(L, on) if p == (k + " ")[:2]).split(), np.float32)
    P = al("v").reshape(-1, 3); U = al("vt"); U = U.reshape(-1, 2) if len(U) % 3 or not L[next(i for i, p in enumerate(on) if p == "vt")].count(" ") == 3 else U.reshape(-1, 3)[:, :2]; N = al("vn").reshape(-1, 3)
    parca, ad = {}, "mesh"
    for l, p in zip(L, on):
        if p == "o ": ad = l[2:].strip()
        elif p == "f ": parca.setdefault(ad, []).append(l[2:])
    h, wd = pal.shape[:2]; sonuc = {}; ofs = 0
    for ad, F in parca.items():
        T = []
        for f in F:
            c = [tuple(map(int, q.split("/"))) for q in f.split()]
            for i in range(1, len(c) - 1): T += [c[0], c[i], c[i + 1]]
        T = np.array(T) - 1; p = P[T[:, 0]].copy(); u = U[T[:, 1]]; n = N[T[:, 2]].copy()
        ix = np.clip((u[:, 0] * wd).astype(int), 0, wd - 1); iy = np.clip(((1 - u[:, 1]) * h).astype(int), 0, h - 1); c = pal[iy, ix]
        g = np.full(len(p), 255, np.uint8) if ao is None else ao[ofs:ofs + len(p)]; ofs += len(p)
        p[:, 0] *= -1; n[:, 0] *= -1
        sonuc[ad] = (p, n, c, sinif(c, w, araba), g)
    return sonuc


def kaynak(p, n, c, k, g):
    """köşeleri birleştir, sarımı çevir"""
    q = np.round(p * 1000).astype(np.int64); m = np.round(n * 100).astype(np.int64); g5 = (g // 6).astype(np.int64)
    a = np.column_stack([q, m, c.astype(np.int64), k.astype(np.int64), g5]); _, ilk, ters = np.unique(a, axis=0, return_index=True, return_inverse=True)
    t = ters.reshape(-1, 3)[:, [0, 2, 1]]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    # köşe sırası: üçgenlerde ilk görünüş (önbellek ve sıkıştırma)
    f = t.ravel(); u, i = np.unique(f, return_index=True); sira = u[np.argsort(i)]; yer = np.empty(len(ilk), np.int64); yer[sira] = np.arange(len(sira)); v = ilk[sira]
    return p[v], n[v], c[v], k[v], g[v], yer[t]


def ag(b, v):
    p, n, c, k, g, t = v; lo = p.min(0); ex = np.maximum(p.max(0) - lo, 1e-6); q = np.round((p - lo) / ex * 65535).astype(np.uint16)
    b.i(len(p)); b.i(t.size); b.f(*lo, *ex)
    for i in range(3): b.write(np.diff(q[:, i], prepend=np.uint16(0)).astype(np.uint16).view(np.uint8).reshape(-1, 2).T.tobytes())
    b.write(np.round(n * 127).clip(-127, 127).astype(np.int8).T.tobytes()); b.write(c.astype(np.uint8).T.tobytes()); b.write(k.tobytes()); b.write(g.astype(np.uint8).tobytes())
    f = t.ravel().astype(np.int32); d = np.diff(f, prepend=0).astype(np.int32); z = ((d << 1) ^ (d >> 31)).astype(np.uint32); b.write(z.view(np.uint8).reshape(-1, 4).T.tobytes())


def model(w, e, klasor, pal, araba=False):
    ao = YENI / w / "ao" / f"{klasor}_{e['key']}.bin"; ao = np.frombuffer(ao.read_bytes(), np.uint8) if ao.exists() else None
    P = oku(YENI / w / klasor / f"{e['key']}.obj", pal, w, araba, ao); mv = e.get("moves") or {}; b = Yaz(); L = []
    if araba: L = [(ad, None, [v]) for ad, v in P.items()]
    else:
        sabit = [v for ad, v in P.items() if ad not in mv]
        if sabit: L.append(("govde", None, sabit))
        L += [(ad, mv[ad], [v]) for ad, v in P.items() if ad in mv]
    b.f(*e["size"]); b.u8(len(L))
    for ad, m, vs in L:
        p, n, c, k, g = (np.concatenate([v[i] for v in vs]) for i in range(5)); piv = [0, 0, 0]; b.s(ad)
        if m: piv = [-m["pivot"][0], *m["pivot"][1:]]
        elif araba and ad.startswith("wheel"): piv = ((p.min(0) + p.max(0)) / 2).tolist()
        b.u8(MOVE[m["kind"]] if m else 0); b.f(*piv)
        # x ters çevrilince dönüş yönü de döner: eksen (x, -y, -z)
        if m: a = np.array(m["axis"], float); a /= np.linalg.norm(a); b.u8(1 if m.get("trigger") == "always" else 0); b.f(*((a[0], -a[1], -a[2]) if m["kind"] != "slide" else (-a[0], a[1], a[2])), m["amount"], m["speed"])
        ag(b, kaynak(p - np.array(piv, np.float32), n, c, k, g))
    return b.getvalue()


def sikis(b): return zlib.compress(b, 9)[2:-4]   # ham deflate (DeflateStream)


def bolum(d, ad2i):
    b = Yaz(); L, G = d["L"], d["gb"]; lin = lambda h: [(lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4)(((h >> s) & 255) / 255) for s in (16, 8, 0)]
    b.s(d["bad"]); b.f(d["on"], d["son"], d["uzunluk"]); s = d["sun"]; b.f(-s[0], s[1], s[2])
    for k in ("land", "land2", "road", "edge", "kerb", "dust"): b.f(*lin(L[k]))
    liq = L["liq"]; b.f(L["far"], L["amp"], L.get("duz", 3), L.get("ova", -999), L.get("ovaAmp", 0), liq["y"], liq.get("gen", 19), L.get("glow", 0))
    b.u8(1 if liq.get("sea") else 0); b.u8(1 if liq.get("dok") else 0); b.u8(1 if L.get("wet") else 0); b.u8(1 if L.get("line") else 0); b.s(L.get("air", "none"))
    b.f(G["gs"], *G["gr"], G["gk"], G["poz"], G["el"], G.get("far") if G.get("far") is not None else (1 if G["el"] < 12 else .55 if G["el"] < 20 else .28), G.get("cam", 0), 1 if G.get("gece") or G.get("lamba") else 0, 1 if G.get("gece") else 0, G.get("kuzey", 0), G.get("tipi", 0))
    for k in ("tepe", "orta", "ufuk", "hale", "fog", "bl", "bg"): b.f(*G[k])
    b.f(*(G.get("bulutsu") or [0, 0, 0, 0])); b.s(G.get("doga", "yok")); b.f(*d["gok"]["tepe"], *d["gok"]["ufuk"], *d["gok"]["gunes"])
    z = d["zemin"]; b.u8(1 if z.get("kaldirim") else 0); bi = z.get("bicim"); b.u8(1 if bi else 0)
    if bi: b.f(*lin(bi[0]), *lin(bi[1]), bi[2]); b.u8(z["duz"])
    def nesne(o):   # anahtar, konum, dönüş, ölçek, tür, faz, ek
        b.u16(ad2i[d["key"][o[0]]]); x, y, zz, qx, qy, qz, qw, sx, sy, sz = o[1:11]; b.f(-x, y, zz, qx, -qy, -qz, qw, sx, sy, sz)
    b.i(len(d["o"]))
    for o in sorted(d["o"], key=lambda o: o[0]):
        nesne(o); t = o[11]; b.u8(t); b.f(o[12]); e = o[13:]
        if t == 1: b.f(e[0])
        elif t == 2: b.f(e[0], -e[1], *e[2:])
        elif t == 3: b.f(-e[0], e[1])
    b.i(len(d["kutu"]))
    for x, y, zz, r, w, h, dd, *c in d["kutu"]: b.f(-x, y, zz, -r, w, h, dd, *c)
    b.i(len(d["bulut"]))
    for o in d["bulut"]: nesne(o)
    b.i(len(d["isik"]))
    for s, l, r in d["isik"]: b.f(s, -l, r)
    b.i(len(d["ham"]))
    for m in d["ham"]:
        p = np.array(m["p"], np.float32).reshape(-1, 3); p[:, 0] *= -1; c = np.array(m["c"], np.float32).reshape(-1, 3)[::3]; b.u8(m["huzme"]); b.i(len(p) // 3)
        b.write(np.round(p).clip(-32767, 32767).astype(np.int16).tobytes()); b.write(np.array(m["c"], np.float16).tobytes() if m["huzme"] else c.astype(np.float16).tobytes())
    return b.getvalue()


def dunya(a):
    w, kl = a; D = [json.loads((Path(kl) / f"{w}_{i}.json").read_text("utf8")) for i in range(1, 11)]
    K = {}
    for x in {w, "ortak"}: K[x] = ({p["key"]: p for p in json.loads((YENI / x / "catalog.json").read_text("utf8"))["props"]}, np.array(Image.open(YENI / x / "palette.png").convert("RGB")))
    kul = sorted({k for d in D for k in d["key"]}); ad2i = {k: i for i, k in enumerate(kul)}; blok = []; cars = json.loads((YENI / w / "catalog.json").read_text("utf8"))["cars"]
    for k in kul: x, n = k.split("/"); blok.append(sikis(model(x, K[x][0][n], "Props", K[x][1])))
    for c in cars: blok.append(sikis(model(w, c, "Cars", K[w][1], True)))
    for d in D: blok.append(sikis(bolum(d, ad2i)))
    b = Yaz(); b.write(b"DNY1"); b.s(D[0]["ad"]); b.i(len(kul)); [b.s(k) for k in kul]; b.i(len(cars))
    for c in cars: b.s(c["key"]); b.s(c["title"]); b.f(c["wheelRadius"]); b.u8(1 if c["far"] == "sari" else 0); b.f(*[int(c["paint"][i:i + 2], 16) / 255 for i in (1, 3, 5)])
    b.i(len(D)); yer = b.tell() + 4 + 8 * len(blok); b.i(len(blok))
    for q in blok: b.i(yer); b.i(len(q)); yer += len(q)
    for q in blok: b.write(q)
    CIKTI.mkdir(parents=True, exist_ok=True); (CIKTI / f"{w}.bytes").write_bytes(b.getvalue())
    return f"{w}: {len(kul)} model, {len(b.getvalue()) / 1e6:.1f} MB (bölümler {sum(map(len, blok[-len(D):])) / 1e3:.0f} KB, arabalar {sum(map(len, blok[len(kul):len(kul) + len(cars)])) / 1e3:.0f} KB)"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); W = sys.argv[2:] or [p.name for p in sorted(YENI.iterdir()) if p.name != "ortak" and (p / "catalog.json").exists()]
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(dunya, [(w, sys.argv[1]) for w in W]): print(r, flush=True)
