"""Hızlı sınama: araba ölçüsü ve hatası (AO ve paket yok): python dene.py dünya…"""
import sys, traceback
from multiprocessing import Pool
import numpy as np, turler
def bir(k):
    try:
        f, i = turler.BUL[k]; m = f(i); P = np.array(m.P if hasattr(m, "P") else [v for v in m.v]); return f"{turler.DUN[k]:9}{k:16}{len(m.T):6} {np.round(P.max(0)-P.min(0), 2)} y {P[:, 1].min():.2f}"
    except Exception: return f"{turler.DUN[k]:9}{k:16} HATA "+" | ".join(traceback.format_exc().strip().split("\n")[-5:])
if __name__ == "__main__":
    with Pool(6) as p: [print(x) for x in p.imap(bir, turler.liste(sys.argv[1:] or list(turler.DUNYA)))]
