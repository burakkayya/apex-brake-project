"""Bir arabanın üçgenleri nereden geliyor: python say.py anahtar"""
import sys, collections, turler, parca
import cekirdek
m = None; C = collections.Counter(); yig = []
for ad in ["govde", "camurluk", "kabin", "surucu", "taban", "difuzor", "imza", "farlar", "yarik", "kanat", "teker", "bicak", "yedek", "motor", "pul", "yama", "lambalar"]:
    f = getattr(parca, ad)
    def sar(f=f, ad=ad):
        def g(m, *a, **k): n = len(m.T); r = f(m, *a, **k); C[ad] += len(m.T)-n; return r
        return g
    setattr(turler, ad, sar())
f, i = turler.BUL[sys.argv[1]]; m = f(i); print(sys.argv[1], len(m.T), dict(C.most_common()))
