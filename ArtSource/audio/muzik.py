"""Apex Brake müziği: dört yarış parçası ve bir menü parçası. Hepsi sentezdir; hiçbir kayıt ya da örnek kullanılmaz.

    python ArtSource/audio/muzik.py [ad]

Her yarış parçası iki eş süreli katmandır: _a (davul, bas) hep çalar, _b (arpej, ezgi, akor) hız ve heyecanla açılır.
Çıktı: Assets/_Game/Audio/Music/muzik_<ad>_<a|b>.ogg (kesintisiz döngü, stereo)
"""
import subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100; OUT = Path(__file__).resolve().parents[2] / "Assets/_Game/Audio/Music"; TAU = 2 * np.pi
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

@lru_cache(None)
def tablo(tur, k):                                   # en çok k kısmi sesli dalga tablosu (örtüşme yok)
    n = 4096; h = np.arange(1, n // 2 + 1); a = np.zeros(n // 2 + 1, complex)
    g = {"saw": 1 / h, "kare": np.where(h % 2, 1 / h, 0), "ucgen": np.where(h % 2, 1 / h ** 2, 0)}[tur]
    a[1:] = np.where(h <= k, g * np.exp(-(h / (k + 1)) ** 2 * 1.2), 0) * -1j; y = np.fft.irfft(a, n); return np.append(y, y[0]) / np.abs(y).max()

def osc(tur, f, n, faz=0.0, vib=None):
    f = np.full(n, f) if np.isscalar(f) else f; p = (faz + np.cumsum(f) / SR) % 1; t = tablo(tur, int(max(1, min(400, 15000 / f.max())))); x = p * 4096; i = x.astype(int); q = x - i
    return t[i] * (1 - q) + t[i + 1] * q

def suz(y, lo=None, hi=None, o=2):
    if lo: y = sosfilt(butter(o, lo, "highpass", fs=SR, output="sos"), y, axis=0)
    if hi: y = sosfilt(butter(o, min(hi, 19000), "lowpass", fs=SR, output="sos"), y, axis=0)
    return y

def acilan(y, f0, f1, tau, q=.0):                    # kesimi zamanla kapanan süzgeç: beş sabit süzgecin çıktısı arasında geçiş
    t = np.arange(y.size) / SR; c = np.log(np.clip(f1 + (f0 - f1) * np.exp(-t / tau), 40, 14000)); g = np.linspace(c.min(), c.max() + 1e-6, 5); Q = .7 + 2.2 * q; k = []
    for w in np.exp(g):                              # tınlamalı alçak geçiren (RBJ)
        w = TAU * w / SR; al = np.sin(w) / (2 * Q); co = np.cos(w); k.append(sosfilt([[(1 - co) / 2, 1 - co, (1 - co) / 2, 1 + al, -2 * co, 1 - al]] / np.array(1 + al), y))
    x = (c - g[0]) / (g[1] - g[0]); i = np.minimum(x.astype(int), 3); q = x - i; k = np.array(k); n = np.arange(y.size); return k[i, n] * (1 - q) + k[i + 1, n] * q

def zarf(n, a, d, s=0.0, r=.02):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-4)) * (s + (1 - s) * np.exp(-np.maximum(0, t - a) / d)); k = min(n, int(r * SR)); e[-k:] *= np.linspace(1, 0, k); return e

class Parca:
    def __init__(s, bpm, olcu, tohum): s.v = 60 / bpm; s.n = int(round(olcu * 4 * s.v * SR)); s.r = np.random.default_rng(tohum); s.k = {}
    def koy(s, ad, vurus, y, g=1.0, pan=0.0):
        b = s.k.setdefault(ad, np.zeros((s.n, 2))); i = (int(round(vurus * s.v * SR)) + np.arange(y.size)) % s.n; np.add.at(b, i, y[:, None] * g * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.2)

def kick(sert=1.0):
    n = int(.42 * SR); t = np.arange(n) / SR; f = 46 + 170 * np.exp(-t / .018) + 60 * np.exp(-t / .07); y = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t / .13); c = np.exp(-t / .0025) * np.sin(TAU * 3100 * t) * .35 * sert; return np.tanh(2.0 * sert * y + c) * .95
def trampet(r, ton=190, uz=.13):
    n = int(.34 * SR); t = np.arange(n) / SR; y = suz(r.normal(size=n), 900, 9500) * np.exp(-t / uz) * .55 + np.sin(TAU * np.cumsum(ton * (1 + .8 * np.exp(-t / .012))) / SR) * np.exp(-t / .07) * .8; return np.tanh(1.7 * y)
def zil(r, uz=.03): n = int(max(.05, uz * 5) * SR); t = np.arange(n) / SR; return suz(r.normal(size=n), 7200, 15000) * np.exp(-t / uz) * .5
def alkis(r):
    n = int(.3 * SR); y = np.zeros(n)
    for a in (0, .011, .023): i = int(a * SR); t = np.arange(n - i) / SR; y[i:] += r.normal(size=n - i) * np.exp(-t / (.012 if a < .02 else .09))
    return suz(y, 900, 6500) * .5
def yanki(y, v, geri=.38, kac=5):
    o = y.copy(); d = int(v * SR)
    for k in range(1, kac): o += np.roll(np.roll(y, d * k, 0)[:, ::(-1 if k % 2 else 1)], 0, 0) * geri ** k
    return o
def oda(y, r, sn=1.7, islak=.22):                    # çevrimsel yankı: döngü dikişsiz kalır
    n = len(y); m = int(sn * SR); t = np.arange(m) / SR; o = np.empty_like(y)
    for c in range(2): h = np.zeros(n); h[:m] = suz(r.normal(size=m), 250, 6500) * np.exp(-t / (sn / 5)); h /= np.sqrt((h ** 2).sum()); o[:, c] = np.fft.irfft(np.fft.rfft(y[:, c]) * np.fft.rfft(h), n)
    return y + islak * o

def super_(f, n, r, ses=7, ac=.012):
    y = np.zeros(n)
    for i in range(ses): y += osc("saw", f * 2 ** (ac * (i / (ses - 1) * 2 - 1) * r.uniform(.8, 1.2)), n, r.random())
    return y / ses ** .5

def yarat(ad):
    P = dict(  # bpm, kök nota, akorlar (yarım ses kök, minör mü), davul, bas biçimi, ezgi dizisi
        sehir=(124, 45, [(0, 1), (-4, 0), (3, 0), (-2, 0)], "dort", "sekiz", [0, 3, 5, 7, 10], 11),
        kanyon=(134, 40, [(0, 1), (0, 1), (3, 0), (-2, 0)], "kirik", "dortnal", [0, 1, 3, 5, 7, 10], 23),
        doga=(172, 38, [(0, 1), (-4, 0), (3, 0), (-2, 0)], "dnb", "uzun", [0, 3, 5, 7, 10, 12], 37),
        neon=(138, 42, [(0, 1), (-2, 0), (-4, 0), (-5, 1)], "elektro", "onalti", [0, 2, 3, 7, 10], 41),
        menu=(100, 45, [(0, 1), (-4, 0), (3, 0), (-2, 0)], "yumusak", "uzun", [0, 3, 5, 7, 10], 53))[ad]
    bpm, kok, akor, davul, bas, dizi, toh = P; olcu = 24 if davul == "dnb" else 16; p = Parca(bpm, olcu, toh); r = p.r; K, T, A = kick(1.1), trampet(r, 200 if davul != "elektro" else 165), alkis(r); Z = [zil(r, .022) for _ in range(6)]; ZA = zil(r, .13)
    basinc = []                                      # bas ve akorların kick'te çekildiği anlar
    for o in range(olcu):
        b = o * 4; son = o % 8 == 7
        if davul in ("dort", "elektro"):
            for v in ((0, 1, 2, 3) if davul == "dort" else (0, .75, 2, 2.5) if o % 2 == 0 else (0, 1.5, 2, 3.25)): p.koy("k", b + v, K, .95); basinc.append(b + v)
            for v in (1, 3): p.koy("d", b + v, T, .55); p.koy("d", b + v, A, .45)
            for i in range(16): p.koy("d", b + i / 4, ZA if i % 4 == 2 else Z[i % 6], (.42 if i % 4 == 2 else .16 + .10 * r.random()), .25 * np.sin(i * 1.7))
        elif davul == "kirik":
            for v in ((0, 1.5, 2.75) if o % 2 == 0 else (0, .75, 2.5)): p.koy("k", b + v, K, .95); basinc.append(b + v)
            for v in (1, 3): p.koy("d", b + v, T, .72)
            for v in (1.75, 2.25, 3.75): p.koy("d", b + v, T, .14 + .06 * r.random())
            for i in range(8): p.koy("d", b + i / 2, ZA if i % 4 == 3 else Z[i % 6], .30 if i % 2 == 0 else .22, .2)
            for i in range(16): p.koy("d", b + i / 4, Z[(i + o) % 6], .10 + .08 * r.random(), -.4)
        elif davul == "dnb":
            for v in ((0, 2.5) if o % 2 == 0 else (0, 1.75, 2.5)): p.koy("k", b + v, K, .95); basinc.append(b + v)
            for v in (1, 3): p.koy("d", b + v, T, .72); p.koy("d", b + v, A, .2)
            for v in (1.75, 2.25, 3.5): p.koy("d", b + v, T, .10 + .08 * r.random())
            for i in range(16): p.koy("d", b + i / 4, ZA if i % 8 == 6 else Z[i % 6], .15 + .13 * (i % 2 == 0) + .05 * r.random(), .3 * np.sin(i))
        else:
            for v in (0, 2.5): p.koy("k", b + v, K, .55); basinc.append(b + v)
            p.koy("d", b + 2, A, .35)
            for i in range(8): p.koy("d", b + i / 2, Z[i % 6], .16)
        if son and davul != "yumusak":
            for i in range(8): p.koy("d", b + 2 + i / 4, trampet(r, 150 + 18 * i, .06), .12 + .06 * i)
        kk, minor = akor[(o // (2 if davul == "dnb" else 1)) % 4]; not_ = kok + kk
        # bas: testere + bir oktav altı üçgen, kapanan süzgeç
        adim = {"sekiz": [(i / 2, .46, 12 if i % 4 == 3 else 0) for i in range(8)], "dortnal": [(q + d, .22, 0) for q in range(4) for d in (0, .5, .75)], "onalti": [(i / 4, .2, 12 if i % 8 == 6 else 7 if i % 8 == 3 else 0) for i in range(16) if i % 4], "uzun": [(0, 1.4, 0), (1.5, .9, 0), (2.5, .7, 12), (3.25, .6, 7)]}[bas]
        for v, u, ek in adim:
            n = int(u * p.v * SR) + 600; f = hz(not_ - (0 if not_ > 38 else -12) - 12 + ek); y = osc("saw", f, n, .1) * .6 + osc("kare", f * 1.004, n, .4) * .3
            y = acilan(y, 1500 if bas != "uzun" else 900, 220, .10, .7) + .75 * osc("ucgen", f if f > 45 else f * 2, n); p.koy("b", b + v, np.tanh(1.5 * y) * zarf(n, .004, .28, .5, .015), .42)
        # akor örtüsü
        ucu = 3 if minor else 4; n = int(4 * p.v * SR) + 2000
        for j, q in enumerate((0, ucu, 7, 12, 14 if davul != "kirik" else 12)): p.koy("p", b, suz(super_(hz(not_ + 12 + q), n, r, 5), 180, 2600 if davul != "yumusak" else 1500) * zarf(n, .25, 3, .75, .2), .075, (j - 2) * .35)
        # arpej: on altılıklar, akor sesleri
        ark = [0, 7, 12, 12 + ucu, 19, 12 + ucu, 12, 7] if davul != "elektro" else [0, 12, 7, 12, 12 + ucu, 12, 19, 24]
        for i in range(16):
            if davul == "yumusak" and i % 2: continue
            n = int(.30 * SR); y = acilan(osc("saw", hz(not_ + 24 + ark[(i + (o % 2) * 2) % 8]), n, r.random()), 4200 + 1800 * np.sin(o / olcu * TAU), 500, .06, .9); p.koy("r", b + i / 4, y * zarf(n, .002, .10), .15 * (1.25 if i % 4 == 0 else .85), .5 * np.sin(i * .9))
    # ezgi: iki ölçülük motif, dört kez çeşitlenir
    mot = [(0, .75), (.75, .75), (1.5, .5), (2, 1.0), (3, .5), (3.5, .5), (4, 1.5), (5.5, .5), (6, 1.0), (7, 1.0)]; d = np.clip(np.cumsum(r.integers(-2, 3, len(mot))) + 3, 0, len(dizi) + 3)
    for o in range(0, olcu, 2):
        if (o // 2) % 4 == 0 and davul != "dnb": continue      # her sekiz ölçünün başında ezgi susar
        for i, (v, u) in enumerate(mot):
            if r.random() < .16: continue
            q = int(d[i] + (r.integers(-1, 2) if (o // 2) % 2 else 0)); q = max(0, q); m = kok + 24 + dizi[q % len(dizi)] + 12 * (q // len(dizi)); n = int(u * p.v * SR) + 2500; t = np.arange(n) / SR
            f = hz(m) * 2 ** (.12 / 12 * np.sin(TAU * 5.3 * t) * np.minimum(1, t / .25)); y = suz(osc("saw", f, n) * .5 + osc("saw", f * 1.007, n, .3) * .5 + osc("kare", f * .5, n) * .25, 220, 5200); p.koy("e", o * 4 + v, y * zarf(n, .008, .5, .55, .06), .17, .12)
    # kick altında çekilme (yan zincir)
    g = np.ones(p.n); q = int(.24 * SR); eg = 1 - .72 * np.exp(-np.arange(q) / SR / .075)
    for v in basinc: i = (int(round(v * p.v * SR)) + np.arange(q)) % p.n; g[i] = np.minimum(g[i], eg)
    g = g[:, None]; k = p.k
    a = k["k"] + k["d"] * .9 + k["b"] * g; b = oda(k["p"] * g * 1.1 + yanki(k["r"], p.v * .75) * (.5 + .5 * g) + yanki(k.get("e", np.zeros((p.n, 2))), p.v * .75, .3, 4), r)
    if ad == "menu": a = a * .8 + b; b = None
    OUT.mkdir(parents=True, exist_ok=True); s = []
    for son, y in (("a", a), ("b", b)):
        if y is None: continue
        y = y - y.mean(0); y = suz(np.concatenate([y, y]), 28)[p.n:]; y *= 10 ** ((-15.5 if son == "a" else -18.5) / 20) / np.sqrt((y ** 2).mean()); y = np.tanh(y / .85) * .85
        w = OUT / f"muzik_{ad}_{son}.wav"
        with wave.open(str(w), "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(np.round(y * 32767).astype("<i2").tobytes())
        o = w.with_suffix(".ogg"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(w), "-c:a", "libvorbis", "-q:a", "4", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(o)], check=True); w.unlink(); s.append(f"{o.name} {p.n / SR:.1f} sn {o.stat().st_size // 1024} KB")
    return s

if __name__ == "__main__":
    with ProcessPoolExecutor(2) as ex:
        for s in ex.map(yarat, [a for a in ("sehir", "kanyon", "doga", "neon", "menu") if len(sys.argv) < 2 or sys.argv[1] in a]): print(*s, sep="\n", flush=True)
