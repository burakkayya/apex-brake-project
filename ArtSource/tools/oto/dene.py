"""Hızlı sınama: araba ölçüsü ve hatası (AO ve paket yok): python dene.py dünya…"""
import sys, traceback
from multiprocessing import Pool
import numpy as np, turler
def bir(k):
    try:
        m = turler.BUL[k](); P = np.array([t[2] for t in m.T]).reshape(-1, 3); q = m.bilgi.get("kanat"); assert q and q[0] > .3 and q[1] < 0 and m.bilgi["egzoz"], (q, m.bilgi["egzoz"]); return f"{turler.DUN[k]:9}{k:16}{len(m.T):6} {np.round(P.max(0)-P.min(0), 2)} y {P[:, 1].min():.2f}"
    except Exception: return f"{turler.DUN[k]:9}{k:16} HATA "+" | ".join(traceback.format_exc().strip().split("\n")[-5:])
if __name__ == "__main__":
    with Pool(6) as p: [print(x) for x in p.imap(bir, turler.liste(sys.argv[1:] or list(turler.DUNYA)))]
