"""Liman doğası: kıyı çamları, saksılı ağaçlar, ot öbekleri, dalgakıran kayaları."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from liman import *
D = lambda k, t, lim=2400, tough="topple": M(k, t, "doğa", tough, lim)
YES = ["#7FA04A", "#5F8038", "#48652C"]
def cinar(): m = D("liman_cinari", "Liman çınarı"); m.tube([(0, 0, 0), (.05, 1.4, 0), (0, 2.8, .05)], [.30, .22, .18], "#8E8068", 8); [m.tube([(0, 2.5, 0), (x, 3.7, z)], [.13, .06], "#8E8068", 5) for x, z in ((.9, .2), (-.8, .3), (0, -.8))]; [m.blob(r, YES, x, y, z, .15, 1, (1.1, .85, 1.05)) for r, x, y, z in ((1.7, 0, 4.9, 0), (1.25, 1.35, 4.2, .3), (1.2, -1.3, 4.3, .2), (1.0, .1, 4.0, 1.1), (1.0, .2, 6.0, -.2))]; return m
def kiyi_cami(): m = D("kiyi_cami", "Kıyı çamı"); m.tube([(0, 0, 0), (.2, 2.2, 0), (.1, 4.4, 0), (.5, 6.2, .1)], [.28, .22, .17, .10], "#8A5A3C", 7); [m.blob(r, ["#5F8A3E", "#476E30", "#345424"], x, y, z, .14, 1, (1.35, .48, 1.2)) for r, x, y, z in ((1.7, .5, 6.6, 0), (1.3, -.9, 5.7, .3), (1.25, 1.9, 5.8, -.2), (1.0, .4, 7.4, .1))]; return m
def saksili(): m = D("saksili_agac", "Varilde ağaç", 1300); m.lathe([(0, .55), (.8, .6), (.9, .6)], [MV, SARI], n=12, capcol="#6E5A44"); m.cyl(.09, 1.3, "#8E8068", 0, .85, 0, 6); m.blob(.85, YES, 0, 2.6, 0, .14, 1, (1, 1.05, 1)); return m
MV = "#2F78A8"
def servi(): m = D("liman_servisi", "Rüzgâr kesen serviler", 1500); [m.cyl(.12, .5, "#8A5A3C", x, 0, z, 6) or m.lathe([(.3, .4), (h*.14, .82), (h*.4, .88), (h*.72, .58), (h, .04)], [["#4E7A36", "#5F8E42"][i % 2] for i in range(4)], x, 0, z, 9) for x, z, h in ((-1.5, 0, 6.2), (0, .2, 7.0), (1.5, -.1, 5.8))]; return m
def cali(): m = D("liman_calisi", "Tuzlu kıyı çalısı", 700, "break"); [m.blob(r, ["#8FA66A", "#6F8850", "#566B3C"], x, r*.6, z, .16, 1, (1.15, .8, 1), flat=0) for r, x, z in ((.7, 0, 0), (.55, .85, .2), (.45, -.75, .25))]; return m
def ot(): m = D("liman_otu", "Beton arası otlar", 700, "break"); [grass(m, 9, .5, .45, x=x, z=z, col=("#A8A656", "#7F8A3E")) for x, z in ((0, 0), (.8, .3), (-.7, .3))]; return m
def dalgakiran():
    m = D("dalgakiran_kaya", "Dalgakıran blokları", 1600, "solid"); R = m.rnd
    for i in range(9):
        with m.at(-3+1.5*(i % 5)+R.uniform(-.2, .2), .55+.95*(i//5), R.uniform(-.7, .7), R.uniform(0, 360), R.uniform(0, 360), R.uniform(0, 360)): [m.tube([(0, 0, 0), tuple(1.05*q for q in v)], [.40, .27], [BETON, BETON2, "#B8B6AE"][i % 3], 6) for v in ((0, 1, 0), (.94, -.33, 0), (-.47, -.33, .82), (-.47, -.33, -.82))]
    return yere(m)
def kaya(): m = D("liman_kayasi", "Kıyı dolgu kayaları", 900, "solid"); [dkaya(m, r, x, z, cols=("#9A9890", "#7F7D76", "#B2B0A6")) for r, x, z in ((1.3, 0, 0), (.9, 1.6, .3), (.8, -1.5, .4), (.5, .7, 1.2))]; return m
def cicek(): m = D("liman_cicekligi", "Eski kayıkta çiçekler", 1600, "break"); tekne(m, 3.4, 1.4, .7, "#C8452E", "#6E5A44", WHITE, 0, 0, 0, .8); R = m.rnd; [m.blob(.26, YES, R.uniform(-.35, .35), .75, -1.3+.3*i, .16, 1) for i in range(9)]; [m.blob(.10, R.choice(["#F0437A", "#F6C21C", "#F3F1EC"]), R.uniform(-.45, .45), R.uniform(.9, 1.05), R.uniform(-1.3, 1.1), .1, 0) for _ in range(18)]; return yere(m)
def zakkum(): m = D("zakkum_saksi", "Betonda zakkum", 1300, "break"); m.box(3.0, .7, .9, BETON, 0, 0, 0, .05); [m.blob(.55, YES, x, 1.1, 0, .16, 1, (1, 1.05, .8)) for x in (-1.0, 0, 1.0)]; R = m.rnd; [m.blob(.11, R.choice(["#F2A0B4", "#F6F4EE"]), R.uniform(-1.4, 1.4), R.uniform(1.1, 1.6), R.uniform(.2, .45), .1, 0) for _ in range(16)]; return m
ALL = [cinar, kiyi_cami, saksili, servi, cali, ot, dalgakiran, kaya, cicek, zakkum]
