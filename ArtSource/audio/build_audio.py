"""Apex Brake ses paketi üreteci. Bütün sesler sentezdir; hiçbir kayıt indirilmez, sonuç her çalıştırmada aynıdır.

    python ArtSource/audio/build_audio.py [ad süzgeci]

Çıktı: Assets/_Game/Audio/{Engines,Surface,Impacts,Vehicle,Ambience,Events,Ui}/ ve catalog.json
Döngüler çevrimsel üretilir (gürültü frekans alanında, olaylar mod uzunluk yerleştirilir): dikiş yeri yoktur.
Uzun döngüler OGG, kısa sesler ve motorlar WAV yazılır. OGG için ffmpeg gerekir.
"""
import json, subprocess, sys, wave, zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Assets/_Game/Audio"
TAU = 2 * np.pi


# ------------------------------------------------------------------ yapı taşları
class Loop:
    """Çevrimsel ses tamponu."""
    def __init__(s, sec, rng):
        s.n = int(round(sec * SR)); s.sec = s.n / SR; s.r = rng; s.x = np.zeros(s.n); s.t = np.arange(s.n) / SR

    def noise(s, lo, hi, slope=0.0):
        """lo-hi bandında çevrimsel gürültü; slope: oktav başına dB eğimi. RMS = 1."""
        f = np.fft.rfftfreq(s.n, 1 / SR); f[0] = 1e-3
        g = 1 / np.sqrt(1 + (lo / f) ** 6) / np.sqrt(1 + (f / hi) ** 6) * (f / np.sqrt(lo * hi)) ** (slope / 6.02)
        g[0] = 0
        y = np.fft.irfft(g * np.exp(1j * s.r.uniform(0, TAU, f.size)), s.n)
        return y / np.sqrt(np.mean(y ** 2))

    def lfo(s, hz, lo=0.0, hi=1.0, power=1.0):
        """Rastgele, yumuşak, çevrimsel 0-1 dalgalanma."""
        k = max(1, int(round(hz * s.sec))); y = np.zeros(s.n)
        for i in range(1, k + 1):
            y += s.r.normal() * np.sin(TAU * i * s.t / s.sec + s.r.uniform(0, TAU))
        y = (y - y.min()) / (np.ptp(y) + 1e-9)
        return lo + (hi - lo) * y ** power

    def put(s, at, y, gain=1.0):
        i = (int(at * SR) + np.arange(y.size)) % s.n
        np.add.at(s.x, i, y * gain)

    def scatter(s, per_sec, make, lo=0.3, hi=1.0):
        for _ in range(max(1, int(per_sec * s.sec))):
            s.put(s.r.uniform(0, s.sec), make(), s.r.uniform(lo, hi))


def tt(sec): return np.arange(int(sec * SR)) / SR
def env(t, a, d): return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def sweep(t, f0, f1, tau): return np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t / tau)) / SR)
def filt(y, lo=None, hi=None, order=2):
    if lo: y = sosfilt(butter(order, lo, "highpass", fs=SR, output="sos"), y)
    if hi: y = sosfilt(butter(order, min(hi, 20000), "lowpass", fs=SR, output="sos"), y)
    return y


def burst(r, sec, f0, f1, a=.004, d=None, lo=None):
    """Süzgeci f0'dan f1'e kapanan gürültü patlaması."""
    t = tt(sec); w = r.normal(size=t.size); k = np.exp(-t / (sec * .3))
    y = np.zeros(t.size); edges = np.geomspace(f0, f1, 6)
    for i, f in enumerate(edges):
        c = i / 5; y += filt(w, hi=f) / np.sqrt(f / f1) * np.exp(-((1 - k - c) / .22) ** 2)
    y = filt(y, lo=lo) if lo else y
    return y / (np.abs(y).max() + 1e-9) * env(t, a, d or sec * .25)


def reverb(y, r, sec=1.6, wet=.3, bright=3500):
    t = tt(sec); ir = filt(r.normal(size=t.size), 120, bright) * np.exp(-t * 6.9 / sec); ir[:int(.012 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2)); n = y.size + ir.size; m = 1 << int(np.ceil(np.log2(n)))
    w = np.fft.irfft(np.fft.rfft(y, m) * np.fft.rfft(ir, m), m)[:n]
    w[:y.size] += y / max(wet, 1e-6) * (1 - wet) if wet < 1 else 0
    return w * wet


def modal(r, freqs, decays, sec, amps=None):
    """Çarpılan cisim: sönümlü modlar (metal, taş, cam, ahşap)."""
    t = tt(sec); y = np.zeros(t.size)
    for i, (f, d) in enumerate(zip(freqs, decays)):
        y += (amps[i] if amps else 1 / (1 + i * .5)) * np.sin(TAU * f * t + r.uniform(0, 1)) * np.exp(-t / d)
    return y * np.minimum(1, t / .0008)


# ------------------------------------------------------------------ motorlar
# Her motor dört devirde ayrı üretilir: ateşleme sıklığı devirle artar, egzoz borusunun ve gövdenin tınısı yerinde kalır (gerçek motordaki
# gibi). Oyun iki komşu devri karıştırır; tek kaydın perdesini yükseltmekten doğan oyuncak sesi olmaz.
# f: 720 derecelik çevrimde ateşleme anları, boru: egzoz borusu (m), tin: gövde tınıları (Hz, Q, şiddet), n: gürültü, cut: açık gaz parlaklığı, azami: d/d
ENGINES = {
    "v8_truck":  dict(f=[0, .13, .24, .38, .5, .62, .75, .87], boru=2.6, tin=[(72, 2.2, 1.5), (165, 2.5, 1.0), (390, 2, .5), (950, 1.5, .14)], n=.22, cut=1500, azami=5400, title="V8 kamyonet"),
    "v8_muscle": dict(f=[0, .12, .27, .36, .5, .61, .77, .86], boru=2.1, tin=[(88, 2.2, 1.5), (205, 2.5, 1.1), (480, 2, .6), (1150, 1.6, .22)], n=.20, cut=2300, azami=6600, title="Kaslı V8"),
    "baja":      dict(f=[0, .11, .25, .36, .5, .61, .75, .86], boru=1.3, tin=[(105, 2, 1.3), (260, 2.2, 1.1), (640, 2, .7), (1700, 1.6, .30)], n=.30, cut=3000, azami=7000, title="Çöl yarışçısı"),
    "boxer":     dict(f=[0, .21, .5, .73], boru=1.6, tin=[(115, 2.4, 1.3), (300, 2.4, 1.1), (720, 2, .6), (1500, 1.6, .25)], n=.30, cut=3000, azami=7000, title="Buggy boksör"),
    "turbo4":    dict(f=[0, .25, .5, .75], boru=1.9, tin=[(130, 2.2, 1.2), (330, 2.4, 1.1), (800, 2, .7), (1900, 1.6, .30)], n=.28, cut=3400, azami=7600, islik=.035, title="Turbo ralli"),
    "diesel":    dict(f=[0, .17, .33, .5, .67, .83], boru=2.9, tin=[(66, 2, 1.4), (175, 2.2, 1.0), (520, 2, .55), (1350, 1.8, .35)], n=.50, cut=1400, azami=4400, islik=.03, title="Dizel"),
    "flat_high": dict(f=[0, .167, .333, .5, .667, .833], boru=1.1, tin=[(180, 2, 1.0), (460, 2.2, 1.2), (1050, 2, .8), (2500, 1.7, .38)], n=.16, cut=5000, azami=9000, title="Yüksek devirli spor"),
    "electric":  dict(ev=True, azami=12000, title="Elektrikli"),
}
BANTLAR = (.17, .37, .63, .92)                                      # azami devrin payı


def engine(name, load, bant):
    e = ENGINES[name]; rpm = e["azami"] * BANTLAR[bant]
    def make(r):
        cyc = 120 / rpm; K = max(8, int(round(1.25 / cyc))); n = int(round(cyc * K * SR)); t = np.arange(n) / SR; f = np.fft.rfftfreq(n, 1 / SR); L = Loop(n / SR, r)
        if e.get("ev"):                                             # motor manyetik sesi + dişli + invertör; inceler kısık, gövdede kalın uğultu
            b0 = rpm / 60; d = np.zeros(n)
            for k, g in [(2, .5), (4, .7), (6, .35), (9.5, .5), (19, .22), (28.5, .10), (48, .06)]:
                h = round(b0 * k * n / SR) / (n / SR); d += g * (1 if load or k < 7 else .25) * np.sin(TAU * h * t + .3 * np.sin(TAU * t * round(3 * n / SR) / (n / SR) + k)) / (1 + (h / 1800) ** 1.4)
            return np.tanh(1.3 * d) + (.13 if load else .05) * L.noise(300, 2600, -3)
        d = np.zeros(n); kuvvet = 1 + .16 * r.normal(size=len(e["f"]))    # silindirlerin sabit farkı: kendine özgü ritim
        w = .020 * cyc + .00035; p = tt(min(.09, cyc * .6)); q = (p / w) * np.exp(1 - p / w) + .42 * np.exp(-((p - 4.2 * w) / (2.2 * w)) ** 2)   # egzoz sübabının açılışı
        for c in range(K):
            for j, a in enumerate(e["f"]):
                am = kuvvet[j] * (1 + (.05 if load else .14) * r.normal())
                if not load and r.random() < .13: am *= .3          # gaz kesikken düzensiz ateşleme
                y = am * q * (1 + e["n"] * (1.3 if load else .8) * filt(r.normal(size=p.size), 250, 5000 if load else 1800))
                np.add.at(d, (int(round((c + a) * cyc * SR)) + np.arange(p.size)) % n, y)
        d -= d.mean(); F = np.fft.rfft(d); s_ = 1j * np.maximum(f, 1)
        tau = 2 * e["boru"] / 480; boru = 1 / (1 + .52 * np.exp(-1j * TAU * f * tau) / (1 + (f / 900) ** 2) ** .5)                          # açık uçlu borunun yansıması
        H = sum(g * (1 + .9 * j) * (s_ / (h * Q)) / (1 + s_ / (h * Q) + (s_ / h) ** 2) for j, (h, Q, g) in enumerate(e["tin"])) + .30; cut = e["cut"] * (1.25 if load else .5) * (.75 + .5 * BANTLAR[bant])
        d = np.fft.irfft(F * boru * H / np.sqrt(1 + (f / (1.5 * cut)) ** 3) * (f / np.sqrt(f ** 2 + 38 ** 2)), n); d /= np.sqrt(np.mean(d ** 2)); d = np.tanh(1.6 * d + .35) - np.tanh(.35) if load else np.tanh(.9 * d); d = d / np.sqrt(np.mean(d ** 2)) * .75; d -= d.mean()
        F = np.fft.rfft(d); d = np.fft.irfft(F * (.55 + .85 * (f / np.sqrt(f ** 2 + 420 ** 2))) / np.sqrt(1 + (f / 5200) ** 4), n)   # telefon hoparlörü: gövde tınısı 300 Hz üstünde de duyulur
        at = .5 + .5 * np.cos(TAU * len(e["f"]) * K / n * np.arange(n)); d += L.noise(350, 2400, -4) * at ** 2 * (.16 if load else .06)       # emme
        d += L.noise(2200, 6000, -3) * (.022 if load else .012) * (2.2 if name == "diesel" else 1)                                            # subap ve zincir
        if "islik" in e: h = round((1500 + 2600 * BANTLAR[bant]) * n / SR) / (n / SR); d += e["islik"] * (1 if load else .2) * BANTLAR[bant] * np.sin(TAU * h * t)
        return d
    return make


# ------------------------------------------------------------------ zemin ve hava
def surface(kind):
    def make(r):
        L = Loop(6, r)
        if kind == "asphalt": L.x = L.noise(180, 1500, -3) * L.lfo(1.5, .85, 1) + .25 * L.noise(1500, 6000)
        elif kind in ("gravel", "ash"):
            top = 5200 if kind == "gravel" else 2600
            L.x = .55 * L.noise(140, 1300, -3) * L.lfo(4, .6, 1)
            L.scatter(260, lambda: burst(r, .02, r.uniform(1500, top), 700, .0006, .004), .2, 2.2)
            L.scatter(9, lambda: modal(r, [r.uniform(300, 700), r.uniform(900, 1700)], [.012, .006], .06), .4, 1.6)
        elif kind == "snow":
            L.x = .5 * L.noise(250, 2200, -4) * L.lfo(3, .6, 1)
            L.scatter(150, lambda: burst(r, .035, r.uniform(2500, 6500), 1500, .002, .008, 900), .1, .9)
        elif kind == "sand": L.x = L.noise(500, 5200, -4) * L.lfo(3, .6, 1) + .4 * L.noise(90, 400)
        elif kind == "wood":
            L.x = .5 * L.noise(90, 700, -3)
            for i in range(int(6 * 11)): L.put(i / 11, modal(r, [r.uniform(140, 175), 390, 820], [.05, .025, .01], .16), r.uniform(1.4, 2.4))
        elif kind == "metal":
            L.x = .4 * L.noise(200, 1600, -3)
            for i in range(int(6 * 14)): L.put(i / 14, modal(r, [410, 687, 1130, 1810], [.10, .07, .05, .03], .3), r.uniform(.5, .9))
        elif kind == "wet": L.x = .5 * L.noise(200, 1400, -3) + .8 * L.noise(1800, 9000, -2) * L.lfo(4, .7, 1)
        return L.x
    return make


def osc_(p): return .75 * np.sin(p) + .25 * np.sin(2 * p + .6) + .12 * np.sin(3 * p)


def skid(loose):
    def make(r):
        L = Loop(4, r)
        if loose:
            L.x = L.noise(350, 2600, -3) * L.lfo(6, .5, 1); L.scatter(220, lambda: burst(r, .025, 4200, 900, .001, .006), .3, 1.6)
        else:                                                      # lastik: kauçuğun tutunup kopması; kalın gövde, düzensiz perde, ıslık yok
            wob = 26 * (L.lfo(4) - .5) + 12 * (L.lfo(13) - .5) + 5 * (L.lfo(31) - .5)
            for f, a in [(392, .8), (588, 1), (823, .55), (1180, .22)]:
                L.x += a * osc_(TAU * f * L.t + np.cumsum(wob) / SR * TAU * f / 588) * L.lfo(11, .25, 1)
            L.x = np.tanh(1.6 * L.x) + .85 * L.noise(260, 2600, -3) * L.lfo(9, .5, 1)
        return L.x
    return make


def wind(r):                                                       # hızda kulağın yanından akan hava: kalın uğultu + kasktaki hışırtı + vuruntu
    L = Loop(8, r); L.x = L.noise(70, 420, -4) * L.lfo(2.2, .55, 1) + .55 * L.noise(420, 1700, -3) * L.lfo(1.6, .45, 1) + .22 * L.noise(1700, 5200, -4) * L.lfo(3, .3, 1); return L.x


# ------------------------------------------------------------------ fren enerjisi
def sarj(r):                                                       # frende biriken enerji: kalından inceye çıkarılacak döngü (oyunda perdesi doluluğa bağlı)
    L = Loop(2, r)
    for k, a in [(1, .6), (2, .45), (3, .22), (4, .16), (6, .07)]: L.x += a * np.sin(TAU * 110 * k * L.t + .5 * np.sin(TAU * 6 * L.t + k))
    return np.tanh(1.4 * L.x) * (.8 + .2 * np.sin(TAU * 12 * L.t)) + .25 * L.noise(300, 1800, -3)
def bosal(r):                                                      # fren bırakılınca itiş: vuruş, açılan uğultu, hava
    t = tt(1.5); y = np.zeros(t.size); ph = TAU * np.cumsum(70 + 210 * (1 - np.exp(-t / .28))) / SR
    y += .7 * np.tanh(2.2 * (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3.01 * ph))) * np.minimum(1, t / .015) * np.exp(-t / .55)
    y += .85 * filt(r.normal(size=t.size), 180, 3200) * np.minimum(1, t / .04) * np.exp(-t / .38); y += 1.2 * sweep(t, 150, 48, .05) * env(t, .002, .16)
    b = burst(r, .3, 3800, 240, .0008, .05); y[:b.size] += .8 * b; return reverb(np.tanh(1.2 * y), r, .7, .12)
def gecis(r):                                                      # yakından geçilen araba: basınç dalgası
    t = tt(.9); k = np.exp(-((t - .26) / .10) ** 2); k2 = np.exp(-((t - .33) / .16) ** 2); w = r.normal(size=t.size)
    return filt(w, 70, 380) * k * 1.3 + .8 * filt(w, 380, 2200) * k2 + .5 * np.sin(TAU * np.cumsum(150 - 70 * t) / SR) * k
def patlama(r):                                                    # lastik duvarı, koni, levha: boğuk vuruş + saçılan parçalar
    t = tt(1.1); y = 1.2 * sweep(t, 210, 70, .035) * env(t, .001, .10); b = burst(r, .4, 4200, 260, .0008, .06); y[:b.size] += 1.1 * b
    for _ in range(9):
        i = int(r.uniform(.05, .7) * SR); f = r.uniform(180, 900); g = modal(r, [f, f * 1.7, f * 2.9], [.03, .018, .009], .14); y[i:i + g.size] += r.uniform(.12, .4) * g[:max(0, y.size - i)]
    return np.tanh(1.3 * y)


# ------------------------------------------------------------------ darbeler ve araç sesleri
def impact(size):
    def make(r):
        s = 1.9 + size * .5; base = 150 / (1 + size * .55); t = tt(s)
        y = 1.3 * sweep(t, base * 2.2, base * .55, .05) * env(t, .002, .07 + size * .05)
        b = burst(r, .5 + size * .25, 5200, 200, .001, .05 + size * .05); y[:b.size] += 1.1 * b
        fr = np.sort(r.uniform(180, 2600, 9)) / (1 + size * .12)
        m = modal(r, fr, .05 + .16 * r.random(9) + size * .03, 1.2); y[:m.size] += .13 * (1 + size) * m
        for _ in range(int(3 + size * 7)):                         # kopan parçalar, cam
            i = int(r.uniform(.04, .5 + size * .25) * SR); f = r.uniform(1800, 6800)
            g = modal(r, [f, f * 1.53, f * 2.3], [.04, .025, .012], .2); y[i:i + g.size] += r.uniform(.04, .16) * g
        return reverb(np.tanh(1.5 * y), r, .9 + size * .4, .16)
    return make


def land(size):
    def make(r):
        t = tt(1.1); y = 1.4 * sweep(t, 92, 38, .06) * env(t, .003, .10 + size * .07)
        b = burst(r, .5, 1500, 110, .003, .08 + size * .05); y[:b.size] += .9 * b
        for k in range(2):                                         # amortisör gıcırtısı ve geri yaylanma
            i = int((.05 + k * .17) * SR); q = tt(.16)
            g = np.sin(TAU * np.cumsum(310 + 190 * np.sin(TAU * 4.2 * q)) / SR) * env(q, .02, .05); y[i:i + g.size] += .10 * (1 + size) * g
        g = burst(r, .7, 4200, 900, .01, .16); y[int(.02 * SR):int(.02 * SR) + g.size] += .28 * (1 + size) * g
        return np.tanh(1.3 * y)
    return make


def scrape(r):
    L = Loop(3, r); L.x = L.noise(500, 5200, -2) * L.lfo(14, .35, 1)
    for f in (913, 1487, 2391, 3607): L.x += .32 * np.sin(TAU * f * L.t + 9 * L.lfo(8)) * L.lfo(11, 0, 1, 2)
    return L.x


def gear(r):
    y = np.zeros(int(.3 * SR)); t = tt(.3); y += .9 * sweep(t, 150, 70, .02) * env(t, .001, .025)
    for at, f, g in [(0, 1900, .35), (.028, 2700, .3), (.055, 1250, .25)]:
        m = modal(r, [f, f * 1.61, f * 2.7], [.012, .008, .004], .08); i = int(at * SR); y[i:i + m.size] += g * m
    return y + .25 * filt(r.normal(size=t.size), 300, 3000) * env(t, .002, .02)


def turbo(r):
    t = tt(.55); flut = .55 + .45 * np.sign(np.sin(TAU * np.cumsum(34 - 26 * t) / SR))
    y = filt(r.normal(size=t.size), 900, 7500) * env(t, .012, .13) * filt(flut, hi=220)
    return y + .16 * np.sin(TAU * np.cumsum(2600 * np.exp(-t * 3.2)) / SR) * env(t, .01, .12)


def pop(r):
    y = np.zeros(int(.7 * SR))
    for k in range(r.integers(1, 4)):
        b = burst(r, .22, 4600, 140, .0008, .028); t = tt(.22); b = np.tanh(2.4 * (b + .8 * sweep(t, 190, 70, .02) * env(t, .001, .03)))
        i = int((k * r.uniform(.055, .1)) * SR); y[i:i + b.size] += b * r.uniform(.6, 1)
    return reverb(y, r, .5, .14)


def splash(r):
    t = tt(1.2); y = filt(r.normal(size=t.size), 350, 7000) * env(t, .02, .22)
    for _ in range(26):
        q = tt(.07); f = r.uniform(500, 1900); g = np.sin(TAU * np.cumsum(f * (1 + 5 * q)) / SR) * env(q, .004, .015)
        i = int(r.uniform(.08, .95) * SR); y[i:i + g.size] += .3 * r.uniform(.3, 1) * g
    return y


def whoosh(r):
    t = tt(.8); k = np.exp(-((t - .34) / .13) ** 2); w = r.normal(size=t.size)
    return (filt(w, 200, 1100) * k + .6 * filt(w, 900, 4800) * k ** 2)


def boost(r):
    t = tt(1.3); y = filt(r.normal(size=t.size), 150, 5200) * np.minimum(1, t / .05) * np.exp(-t / .5)
    y += .55 * np.tanh(3 * np.sin(TAU * np.cumsum(90 + 260 * (1 - np.exp(-t / .22))) / SR)) * env(t, .03, .38)
    b = burst(r, .4, 3500, 90, .001, .08); y[:b.size] += 1.2 * b
    return reverb(y, r, .8, .15)


# ------------------------------------------------------------------ dünya ortamları (20 sn döngü)
def bird(r, f=None):
    q = tt(r.uniform(.12, .3)); f = f or r.uniform(2300, 4600)
    return np.sin(TAU * np.cumsum(f * (1 + .16 * np.sin(TAU * r.uniform(9, 26) * q))) / SR) * np.sin(np.pi * q / q[-1]) ** 2
def bubble(r, f=None):
    q = tt(r.uniform(.12, .34)); f = f or r.uniform(48, 125)
    return np.sin(TAU * np.cumsum(f * (1 + r.uniform(1.5, 4) * q)) / SR) * np.sin(np.pi * q / q[-1])
def drip(r):
    q = tt(.1); f = r.uniform(900, 2300); return reverb(np.sin(TAU * np.cumsum(f * (1 + 4 * q)) / SR) * env(q, .002, .02), r, 1.8, .5)
def bell(r, f, sec=2.0): return modal(r, [f, f * 2.0, f * 2.76, f * 5.4], [sec * .4, sec * .28, sec * .14, sec * .05], sec, [1, .5, .3, .15])
def crackle(r): return burst(r, .03, 6500, 1800, .0005, .004)


def clang(r, sec=1.0):
    f = r.uniform(170, 420); return reverb(modal(r, [f, f * 2.32, f * 4.25, f * 6.1], [sec * .5, sec * .3, sec * .12, sec * .06], sec * 2, [1, .7, .5, .3]), r, 1.6, .35)
def flyby(r):
    q = tt(3); f = r.uniform(170, 230) * (1.12 - .24 / (1 + np.exp(-(q - 1.5) * 7))); p = TAU * np.cumsum(f) / SR
    return np.tanh(2 * sum(np.sin(k * p) / k for k in range(1, 7))) * np.exp(-((q - 1.5) / .5) ** 2)
def crowd(L, g): return g * (.5 * L.noise(350, 1400, -4) * L.lfo(.3, .5, 1) + .22 * L.noise(1400, 3600, -4) * L.lfo(.5, .1, 1, 2))
def crowd_hit(r, sec): return rumble(r, sec, 450, 3200, .5, 1.6)


def ambience(w):
    def make(r):
        L = Loop(20, r); N, F = L.noise, L.lfo
        if w == "sehir":
            L.x = N(50, 320, -5) * F(.2, .7, 1) + .12 * N(700, 2600, -4)
            L.x += crowd(L, .3)
        elif w == "kar":
            L.x = N(180, 700, -5) * F(.3, .25, 1) + .5 * N(500, 850) * F(.4, 0, 1, 3) + .10 * N(3000, 9000) * F(.5, .2, 1)
            L.scatter(.25, lambda: reverb(bell(r, r.uniform(2100, 3300), 1.2), r, 1.5, .5), .05, .16)
        elif w == "col":
            L.x = N(140, 620, -5) * F(.25, .3, 1) + .35 * N(2200, 8000, -3) * F(.35, 0, 1, 2)
            q = L.t; L.x += .10 * np.sin(TAU * 4700 * q) * (np.sin(TAU * 26 * q) > .1) * F(.3, 0, 1, 2)
        elif w == "orman":
            L.x = .7 * N(250, 1700, -5) * F(.4, .4, 1) + .18 * N(2500, 7000, -3) * F(.6, .2, 1)
            for _ in range(13):
                a, f = r.uniform(0, 20), r.uniform(2200, 4600)
                for k in range(r.integers(2, 6)): L.put(a + k * r.uniform(.14, .26), bird(r, f * r.uniform(.92, 1.1)), r.uniform(.15, .55))
        elif w == "sahil":
            for k in range(3):                                     # kıyıya vuran dalgalar
                q = tt(6.6); L.put(k * 20 / 3, filt(r.normal(size=q.size), 130, 2600) * np.sin(np.pi * np.minimum(1, q / 6.6) ** .65) ** 2, 1.5)
                L.put(k * 20 / 3 + 1.7, filt(r.normal(size=q.size), 1800, 9000) * np.sin(np.pi * (q / 6.6) ** .5) ** 3, .55)
            L.x += .35 * N(90, 500, -5)
            for _ in range(3):
                a = r.uniform(0, 20)
                for k in range(4):
                    q = tt(.28); L.put(a + k * .33, np.tanh(2 * np.sin(TAU * np.cumsum(1500 - 1700 * (q - .1) ** 2 * 9) / SR)) * np.sin(np.pi * q / .28), .13)
        elif w == "volkan":
            L.x = 1.0 * N(28, 120, -5) * F(.4, .6, 1) + .5 * N(140, 420, -4) * F(.8, .3, 1) + .07 * N(1600, 6000) * F(.7, .2, 1)
            L.scatter(5, lambda: bubble(r), .3, 1.3); L.scatter(9, lambda: crackle(r), .05, .35)
        elif w == "yeralti":
            L.x = .8 * N(45, 170, -5) * F(.2, .6, 1) + .16 * N(700, 2800, -4) * F(.5, .5, 1)
            L.scatter(1.5, lambda: drip(r), .15, .7); L.scatter(1.2, lambda: bubble(r, r.uniform(120, 300)), .1, .4)
        elif w == "uzay":
            for f, a in [(55, .8), (82.5, .5), (110.2, .35), (165.3, .2)]:
                f = round(f * 20) / 20; L.x += a * np.sin(TAU * f * L.t + 2 * F(.2)) * F(.15, .4, 1)
            L.x += .16 * N(300, 1500, -4) * F(.3, .1, 1)
            for _ in range(7):
                a, f = r.uniform(0, 20), r.uniform(900, 1700)
                for k in range(3): q = tt(.07); L.put(a + k * .11, np.sin(TAU * f * (1 + .25 * (k % 2)) * q) * np.sin(np.pi * q / .07), .10)
        elif w == "neon":
            for f, a in [(50, .5), (100, .8), (200, .35), (300, .22), (700, .06)]: L.x += a * np.sin(TAU * f * L.t) * F(.4, .6, 1)
            L.x += .5 * N(60, 300, -5) + .22 * N(2600, 9000, -2) * F(.3, .6, 1)
            L.scatter(.5, lambda: burst(r, .09, 9000, 2500, .0005, .02, 1500), .1, .4)
        elif w == "pist":
            L.x = .3 * N(80, 500, -5) * F(.2, .6, 1) + crowd(L, .9)
            for _ in range(5): L.put(r.uniform(0, 20), reverb(flyby(r), r, 1.2, .4, 2500), .7)
        elif w == "liman":
            L.x = .6 * N(50, 260, -5) + .35 * N(300, 1500, -4) * F(.25, .1, 1, 2)
            L.scatter(.35, lambda: clang(r), .12, .4)
            q = tt(3.4); L.put(6, reverb(np.tanh(2 * np.sin(TAU * 87.3 * q) + np.sin(TAU * 130.8 * q)) * np.sin(np.pi * q / 3.4) ** .6, r, 2.4, .6, 900), .5)
        elif w == "dag":
            L.x = N(160, 900, -5) * F(.3, .3, 1) + .25 * N(900, 3600, -4) * F(.4, .1, 1, 2)
            for _ in range(4): L.put(r.uniform(0, 20), bird(r, r.uniform(1900, 2900)), r.uniform(.1, .25))
        elif w == "otoyol":
            L.x = N(60, 360, -5) * F(.2, .6, 1) + .2 * N(1200, 5200, -3) * F(.4, .2, 1)
            for f, a in [(100, .10), (200, .05)]: L.x += a * np.sin(TAU * f * L.t)
        elif w == "kanyon":
            L.x = N(120, 560, -5) * F(.25, .25, 1) + .4 * N(560, 980) * F(.3, 0, 1, 3) + .22 * N(700, 3000, -4)
            L.scatter(.4, lambda: reverb(burst(r, .12, 2600, 700, .001, .02), r, 1.6, .5), .06, .2)
        elif w == "sanayi":
            for f, a in [(50, .6), (100, .5), (150, .2)]: L.x += a * np.sin(TAU * f * L.t) * F(.3, .7, 1)
            L.x += .6 * N(70, 420, -5) + .2 * N(2400, 9000, -2) * F(.35, 0, 1, 3)
            for k in range(10): L.put(k * 2, clang(r, .6), .28)
        elif w == "metropol":
            L.x = .5 * N(50, 320, -5) + .55 * N(1200, 9000, -2) * F(.2, .8, 1)
            L.scatter(9, lambda: drip(r)[:int(.3 * SR)], .02, .09)
            for k in (3.0, 14.0): L.put(k, reverb(burst(r, 4, 420, 40, .3, 1.3), r, 2.4, .5, 900), .8)
        elif w == "maden":
            L.x = .8 * N(40, 200, -5) * F(.3, .6, 1) + .25 * N(300, 1800, -4) * F(.4, .3, 1)
            L.scatter(1.4, lambda: burst(r, .25, 1800, 200, .002, .05), .1, .4)
            for k in range(8): L.put(k * 2.5, clang(r, .5), .22)
        return L.x
    return make


# ------------------------------------------------------------------ dünya olayları (tek seferlik)
def rumble(r, sec, lo, hi, a, d):
    t = tt(sec); return filt(r.normal(size=t.size), lo, hi) / np.sqrt(hi / SR * 2) * env(t, a, d)


def event(w):
    def make(r):
        def mix(sec, *parts):
            y = np.zeros(int(sec * SR))
            for at, g, p in parts:
                i = int(at * SR); p = p[:max(0, y.size - i)]; y[i:i + p.size] += g * p / (np.abs(p).max() + 1e-9)
            return y
        t3 = tt(3)
        if w == "volkan":
            return np.tanh(1.5 * mix(9, (0, .7, burst(r, .5, 5200, 300, .001, .1)), (0, 1.2, burst(r, 4.8, 1500, 48, .004, .9)), (.09, .9, rumble(r, 8, 20, 120, .05, 2.4)),
                (0, .7, sweep(t3, 62, 23, .5) * env(t3, .01, .9)), *[(.7 + i * .55 + r.uniform(0, .3), .55 * (1 - i * .13), burst(r, 1.5, 700, 60, .02)) for i in range(5)]))
        if w == "kar":
            return np.tanh(1.3 * mix(8, (0, .5, reverb(crackle(r), r, 1.2, .5)), (.3, 1, rumble(r, 7.5, 25, 260, 1.8, 2.2)), (1, .4, rumble(r, 7, 900, 5000, 2, 1.7))))
        if w == "col": return mix(9, (0, .8, rumble(r, 9, 160, 1100, 3, 2.4)), (.4, .5, rumble(r, 8.6, 2200, 8000, 3, 2)), (0, .5, rumble(r, 9, 30, 120, 2.5, 2.6)))
        if w == "orman":
            cr = [(k * .11 + r.uniform(0, .07), r.uniform(.2, .6), modal(r, [r.uniform(280, 900), r.uniform(1000, 2200)], [.03, .012], .12)) for k in range(12)]
            return mix(5, *cr, (1.5, .5, whoosh(r)), (2.0, 1, land(2)(r)), (2.0, .6, burst(r, 1.6, 2600, 120, .01, .4)))
        if w == "sahil": return mix(7, (0, .8, rumble(r, 7, 60, 700, 2, 1.6)), (1.9, 1, burst(r, 4, 5200, 500, .15, 1)), (2.2, .4, splash(r)))
        if w == "yeralti": return mix(5.5, (0, .5, rumble(r, 1.4, 35, 180, .9, .3)), (1.0, 1, rumble(r, 4.4, 700, 8000, .12, 1)), (1.0, .8, burst(r, .8, 1200, 80, .01, .2)), (2.4, .4, splash(r)))
        if w == "pist": return mix(5, (0, .5, crowd_hit(r, 5)), (.7, .8, clang(r, 1.4)), (1.2, 1, burst(r, 2.6, 4200, 90, .001, .4)), (1.3, .7, land(2)(r)))
        if w == "liman": return mix(6, *[(k * .5 + r.uniform(0, .2), 1 - k * .08, clang(r, 1.6)) for k in range(7)], (.6, .9, burst(r, 2, 1500, 60, .002, .4)), (2.8, .6, rumble(r, 3.2, 200, 4200, .6, .9)))
        if w in ("dag", "kanyon", "maden"):
            hi = {"dag": 1500, "kanyon": 2200, "maden": 1100}[w]
            return np.tanh(1.3 * mix(6.5, (0, .8, rumble(r, 6.4, 28, 240, .8, 1.8)), (.2, .4, rumble(r, 6, 400, hi * 2, 1, 1.4)), *[(.3 + k * .33 + r.uniform(0, .2), r.uniform(.4, 1), burst(r, .9, hi, 70, .001, .14)) for k in range(12)]))
        if w == "otoyol": return mix(5.5, (0, .5, modal(r, [140, 233, 391], [1.1, .8, .4], 2.6)), (.9, .7, whoosh(r)), (1.5, 1, land(2)(r)), *[(1.5 + k * .16, .8 - k * .08, clang(r, 1.2)) for k in range(7)])
        if w == "sanayi": return np.tanh(1.4 * mix(7, (0, .7, rumble(r, 1.4, 2500, 9000, .2, .6)), (.9, 1.2, burst(r, 4, 3000, 50, .001, .8)), (1.6, .8, rumble(r, 5, 28, 200, .4, 1.6)), *[(1.8 + k * .3, .6, clang(r, 1.3)) for k in range(6)]))
        if w == "metropol": return np.tanh(1.3 * mix(7, (0, 1, burst(r, .3, 9000, 900, .0005, .05)), (.05, 1.1, reverb(burst(r, 4.5, 900, 40, .004, 1.1), r, 2.6, .5, 1200)), (1.6, .7, rumble(r, 5.2, 300, 6000, .8, 1.6))))
        if w == "uzay": return mix(7, (0, 1, rumble(r, 7, 24, 220, 1.4, 1.9)), (.2, .5, rumble(r, 6.5, 500, 3500, 1.5, 1.6)), (0, .4, sweep(t3, 40, 95, 1.2) * np.sin(np.pi * t3 / 3)))
        if w == "neon": return mix(4, (0, .8, np.tanh(3 * sweep(t3, 1400, 45, .35)) * env(t3, .005, .8)), (0, .6, burst(r, .7, 9000, 400, .001, .12)), *[(.9 + .2 * i, .3, burst(r, .06, 9000, 2500, .0005, .015)) for i in range(6)])
        if w == "sehir": return mix(5, *[(i * .55, .5, reverb(np.tanh(2 * np.sin(TAU * np.cumsum(620 + 330 * np.sin(np.pi * tt(.55) / .55)) / SR)), r, 1, .45, 2200)) for i in range(7)])
    return make


# ------------------------------------------------------------------ arayüz
def chord(notes, gap, sec, bright=True):
    def make(r):
        y = np.zeros(int((sec + gap * len(notes) + .1) * SR))
        for i, k in enumerate(notes):
            f = 440 * 2 ** (k / 12); q = tt(sec)
            g = (np.sin(TAU * f * q) + .35 * np.sin(TAU * 2 * f * q) + (.18 if bright else 0) * np.sin(TAU * 3 * f * q)) * env(q, .004, sec * .3)
            j = int(i * gap * SR); y[j:j + g.size] += g
        return reverb(y, r, .7, .16)
    return make


def ui_click(r): return modal(r, [1250, 2050, 3300], [.012, .007, .004], .07) + .5 * modal(r, [240], [.012], .07)
def ui_hold(r): t = tt(.5); return sweep(t, 220, 560, .25) * np.minimum(1, t / .02) * np.minimum(1, (.5 - t) / .08)
def ui_error(r): t = tt(.28); return np.tanh(2 * np.sin(TAU * 164 * t)) * (np.sin(TAU * 7.2 * t) > -.2) * np.minimum(1, (.28 - t) / .03)
def countdown(go):
    def make(r):
        t = tt(.9 if go else .4); f = 988 if go else 494
        y = np.tanh(1.6 * (np.sin(TAU * f * t) + .5 * np.sin(TAU * f * 1.5 * t))) * env(t, .003, .28 if go else .09)
        b = burst(r, .3, 2600, 70, .001, .05); y[:b.size] += .8 * b
        return reverb(y, r, .8, .15)
    return make


WORLDS = ["sehir", "pist", "kar", "col", "orman", "sahil", "liman", "dag", "volkan", "otoyol", "kanyon", "sanayi", "metropol", "maden", "yeralti", "neon", "uzay"]
# ad -> (klasör, üretici, döngü mü, hedef RMS dBFS)
JOBS = {}
for k in ENGINES:
    for s, l in (("on", True), ("off", False)):
        for i in range(len(BANTLAR)): JOBS[f"engine_{k}_{s}{i}"] = ("Engines", engine(k, l, i), True, (-18.5, -17.5, -16.5, -16)[i] - (0 if l else 3.5))
for k in ("asphalt", "gravel", "ash", "snow", "sand", "wood", "metal", "wet"): JOBS[f"surface_{k}"] = ("Surface", surface(k), True, -22)
JOBS |= {"skid_asphalt": ("Surface", skid(False), True, -20), "skid_loose": ("Surface", skid(True), True, -20), "wind": ("Surface", wind, True, -22),
         "scrape": ("Impacts", scrape, True, -20), "sarj": ("Vehicle", sarj, True, -18)}
for i in range(3):
    for v in "ab": JOBS[f"impact_{i + 1}{v}"] = ("Impacts", impact(i), False, 0); JOBS[f"land_{i + 1}{v}"] = ("Impacts", land(i), False, 0)
JOBS |= {"gear": ("Vehicle", gear, False, 0), "turbo": ("Vehicle", turbo, False, 0), "pop_a": ("Vehicle", pop, False, 0), "pop_b": ("Vehicle", pop, False, 0),
         "pop_c": ("Vehicle", pop, False, 0), "bosal": ("Vehicle", bosal, False, 0), "gecis": ("Vehicle", gecis, False, 0), "sacil_a": ("Impacts", patlama, False, 0), "sacil_b": ("Impacts", patlama, False, 0), "splash": ("Vehicle", splash, False, 0), "whoosh": ("Vehicle", whoosh, False, 0), "boost": ("Vehicle", boost, False, 0)}
for w in WORLDS: JOBS[f"amb_{w}"] = ("Ambience", ambience(w), True, -26); JOBS[f"event_{w}"] = ("Events", event(w), False, 0)
JOBS |= {"ui_click": ("Ui", ui_click, False, 0), "ui_hold": ("Ui", ui_hold, False, 0), "ui_error": ("Ui", ui_error, False, 0), "ui_buy": ("Ui", chord([0, 7, 12], .07, .5), False, 0),
         "ui_upgrade": ("Ui", chord([0, 4, 7, 12, 16], .06, .7), False, 0), "ui_unlock": ("Ui", chord([-5, 0, 4, 7, 12, 19], .09, 1.1), False, 0),
         "ui_perfect": ("Ui", chord([12, 19, 24], .05, .6), False, 0), "finish_win": ("Ui", chord([-5, 0, 4, 7, 4, 7, 12], .13, 1.3), False, 0),
         "finish_lose": ("Ui", chord([3, 0, -4, -9], .2, 1.1, False), False, 0), "countdown": ("Ui", countdown(False), False, 0), "go": ("Ui", countdown(True), False, 0)}


def build(name):
    folder, make, loop, rms = JOBS[name]; r = np.random.default_rng(zlib.crc32(name.encode()))
    y = np.asarray(make(r), float); y = y - y.mean()
    if loop:
        y *= 10 ** (rms / 20) / np.sqrt(np.mean(y ** 2)); pk = np.abs(y).max()
        if pk > .95: y = np.tanh(y / .8) * .8; y *= min(1, .95 / np.abs(y).max())
    else:
        y = y / np.abs(y).max() * .89; k = np.nonzero(np.abs(y) > .0008)[0]; y = y[:k[-1] + 1]
        f = min(int(.02 * SR), y.size // 4); y[-f:] *= np.linspace(1, 0, f); y[:32] *= np.linspace(0, 1, 32)
    pcm = np.round(y * 32767).astype("<i2"); d = OUT / folder; d.mkdir(parents=True, exist_ok=True)
    ogg = folder in ("Ambience", "Events"); p = d / f"{name}.wav"
    with wave.open(str(p), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
    if ogg:
        q = p.with_suffix(".ogg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-c:a", "libvorbis", "-q:a", "6", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(q)], check=True)
        p.unlink(); p = q
    info = dict(file=p.relative_to(OUT).as_posix(), loop=loop, seconds=round(y.size / SR, 3), peak=round(float(np.abs(y).max()), 3), rms_db=round(float(20 * np.log10(np.sqrt(np.mean(y ** 2)))), 1))
    if name.startswith("engine_"): m = ENGINES[name[7:].rsplit("_", 1)[0]]; info |= dict(rpm=round(m["azami"] * BANTLAR[int(name[-1])]), title=m["title"])
    return name, info


if __name__ == "__main__":
    pick = [n for n in JOBS if len(sys.argv) < 2 or sys.argv[1] in n]
    with ProcessPoolExecutor(4) as ex: res = dict(ex.map(build, pick))
    c = OUT / "catalog.json"; old = json.loads(c.read_text("utf8")) if c.exists() and len(pick) < len(JOBS) else {}
    old |= res; c.write_text(json.dumps({k: old[k] for k in JOBS if k in old}, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")
    print(len(res), "ses,", round(sum((OUT / v["file"]).stat().st_size for v in res.values()) / 1e6, 1), "MB")
