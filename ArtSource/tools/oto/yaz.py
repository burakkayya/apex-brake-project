"""Yeni arabaları oyunun dünya paketlerine yazar (çevre ve bölümler olduğu gibi kalır): python yaz.py [dünya ...] [--cikti klasör]
unitypaket.py da aynı `araclar` işlevini kullanır. Paket biçimi "DNY3": araba başına boya, grafik, hava freni, kapak, koltuk (y, z, yan) ve egzoz bilgisi."""
import struct, sys, time, zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from cekirdek import *
import unitypaket as U

def lin3(h): return [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
def blok(m):
    d = m.son; P, N = d["P"].astype(np.float32).copy(), d["N"].astype(np.float32).copy(); lo = P[:, :, 1].min(); P[:, :, 1] -= lo; P[:, :, 0] *= -1; N[:, :, 0] *= -1; bz = P.reshape(-1, 3).max(0)-P.reshape(-1, 3).min(0); b = U.Yaz(); b.f(*bz); ad = list(dict.fromkeys(d["ad"])); b.u8(len(ad)); r = 0
    for a in ad:
        i = d["ad"] == a; p = P[i].reshape(-1, 3); piv = [0, 0, 0]; b.s(str(a))
        if a.startswith("wheel"): piv = ((p.min(0)+p.max(0))/2).tolist()
        if a == "wheel_FL": r = float(np.ptp(p[:, 1]))/2
        b.u8(0); b.f(*piv); U.ag(b, U.kaynak(p-np.array(piv, np.float32), N[i].reshape(-1, 3), np.repeat(d["C"][i], 3, 0), np.repeat(d["S"][i], 3), d["AO"][i].ravel()))
    return U.sikis(b.getvalue()), r, lo, bz
def bilgi(b, m, r, lo):
    q = m.bilgi; b.s(m.key); b.s(m.title); b.f(r); b.u8(0); b.f(*lin3(q["boya"])); b.f(*lin3(q["b2"])); b.f(*lin3(q["b3"])); b.f(q.get("desen", 0), 1 if q.get("desen", 0) >= 0 else 0, q.get("isima", 0), q.get("sedef", 0))
    k = q.get("kanat"); b.f(*((k[0]-lo, k[1], math.radians(k[2]), k[3]) if k else (0, 0, 0, 0))); k = q.get("kapak"); b.f(*((k[0], k[1]-lo, k[2], math.radians(k[3])) if k else (0, 0, 0, 0))); b.f(q["kokpit"][0]-lo, q["kokpit"][1], -(q["kokpit"][2] if len(q["kokpit"]) > 2 else 0)); b.u8(len(q["egzoz"])); [b.f(-x, y-lo, z, rr) for x, y, z, rr in q["egzoz"]]
def tek(k):
    """Bir araba: (bilgi yazısı, sıkıştırılmış ağ, döküm satırı)."""
    import turler
    m = turler.yap(k); z, r, lo, bz = blok(m); b = U.Yaz(); bilgi(b, m, r, lo); return b.getvalue(), z, f"{k} {len(m.T)} [{bz[0]:.2f} {bz[1]:.2f} {bz[2]:.2f}]"
def birlestir(L): b = U.Yaz(); b.i(len(L)); [b.write(q[0]) for q in L]; return b.getvalue(), [q[1] for q in L], [q[2] for q in L]
def araclar(w):
    """(bilgi yazısı, bloklar, döküm): dünyanın beş arabası"""
    import turler
    return birlestir([tek(k) for k in turler.liste([w])])

def degistir(a):
    w, cik, arac = a; f = U.CIKTI/f"{w}.bytes"; v = f.read_bytes(); y = 4; eski = v[:4]; assert eski in (b"DNY1", b"DNY2", b"DNY3")
    def i32(): nonlocal y; y += 4; return struct.unpack_from("<i", v, y-4)[0]
    def yazi(): nonlocal y; n = struct.unpack_from("<H", v, y)[0]; y += 2+n; return v[y-n:y]
    yazi(); n = i32(); [yazi() for _ in range(n)]; bas = v[4:y]; na = i32()
    for _ in range(na):
        yazi(); yazi(); y += 4+1+12
        if eski != b"DNY1": y += 24+16*3+(12 if eski == b"DNY3" else 8); q = v[y]; y += 1+16*q
    nb = i32(); nk = i32(); yer = [struct.unpack_from("<ii", v, y+8*i) for i in range(nk)]; bl = [v[o:o+k] for o, k in yer]; h, yeni, say = arac; bl[n:n+na] = yeni
    b = U.Yaz(); b.write(b"DNY3"); b.write(bas); b.write(h); b.i(nb); b.i(len(bl)); yer = b.tell()+8*len(bl)
    for q in bl: b.i(yer); b.i(len(q)); yer += len(q)
    for q in bl: b.write(q)
    cik.mkdir(parents=True, exist_ok=True); (cik/f"{w}.bytes").write_bytes(b.getvalue()); return f"{w}: {len(v)/1e6:.2f} -> {len(b.getvalue())/1e6:.2f} MB | "+" ; ".join(say)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8"); A = sys.argv[1:]; cik = U.CIKTI
    if "--cikti" in A: i = A.index("--cikti"); cik = Path(A[i+1]); del A[i:i+2]
    t = time.time(); import turler
    D = A or list(turler.DUNYA); L = turler.liste(D)
    with ProcessPoolExecutor(6) as ex: R_ = dict(zip(L, ex.map(tek, L)))
    for w in D: print(degistir((w, cik, birlestir([R_[k] for k in turler.liste([w])]))), flush=True)
    print(f"{time.time()-t:.0f} sn")
