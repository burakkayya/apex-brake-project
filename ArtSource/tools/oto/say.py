"""Bir arabanın üçgenleri nereden geliyor: python say.py anahtar"""
import collections, inspect, sys
import sac, turler
C = collections.Counter(); derin = [0]
def sar(f, ad):
    def g(*a, **k):
        m = getattr(a[0], "m", a[0]) if a else None; n = len(m.T) if hasattr(m, "T") else None; derin[0] += 1; q = f(*a, **k); derin[0] -= 1
        if n is not None and derin[0] == 0: C[ad] += len(m.T)-n
        return q
    return g
for ad, f in list(vars(turler).items()):
    if inspect.isfunction(f) and f.__module__ in ("sac", "parca") and list(inspect.signature(f).parameters)[:1] in (["m"], ["s"]): setattr(turler, ad, sar(f, ad))
for ad in ("govde", "kabin", "ic", "kemerler", "ray"): setattr(sac.Sac, ad, sar(getattr(sac.Sac, ad), ad))
m = turler.BUL[sys.argv[1]](); print(sys.argv[1], len(m.T), dict(C.most_common()))
