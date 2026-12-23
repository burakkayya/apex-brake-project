"""Şehir doğası (yeni tarz): park ve cadde bitkileri, kaya, bulut."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cevre import *
D = lambda k, t, lim=1800, tough="topple": M(k, t, "doğa", tough, lim)
AUT, RUST, PINK, DEEP = ["#F2B63A", "#E59A2B", "#C97A22", "#9A5A1C"], ["#E8743A", "#CF5A2B", "#A84322", "#7E321C"], ["#F6B9CC", "#EE9AB5", "#D97C9B", "#B8617F"], ["#6FA23E", "#548A36", "#3F702E", "#2D5526"]
def tree_round(): m = D("tree_round", "Yuvarlak ağaç"); tree(m, 6, 2.0); return m
def tree_tall(): m = D("tree_tall", "Uzun ağaç"); tree(m, 7.6, 1.8, DEEP, n=7, bare=.40, flat=1.05, tr=.2); m.blob(1.25, DEEP, 0, 7.4, 0, .14, 1); m.blob(.85, DEEP, .1, 8.4, 0, .14, 1); return m
def tree_wide(): m = D("tree_wide", "Geniş çınar", 2400); tree(m, 7, 3.2, LEAF, n=9, bare=.42, tr=.28, flat=.8); return m
def tree_leaning(): m = D("tree_leaning", "Eğik ağaç"); tree(m, 5.6, 1.7, DEEP, n=5, lean=.7, tr=.15); return m
def tree_autumn(): m = D("tree_autumn", "Sonbahar ağacı"); tree(m, 6.4, 2.0, AUT, n=7); return m
def tree_red(): m = D("tree_red", "Kızıl akçaağaç"); tree(m, 5.4, 1.8, RUST, n=6, bare=.38); return m
def tree_blossom(): m = D("tree_blossom", "Çiçekli ağaç"); tree(m, 5, 1.9, PINK, "#5E4638", n=7, bare=.36); return m
def tree_young(): m = D("tree_young", "Destekli fidan", 900); tree(m, 3.4, .85, LEAF, n=4, tr=.06, bare=.5); [m.cyl(.035, 1.7, WOOD, x, 0, 0, 5) for x in (-.35, .35)]; m.box(.72, .06, .04, WOOD, 0, 1.4, 0); return m
def tree_pine(): m = D("tree_pine", "Çam", 900); pine(m); return m
def tree_cypress(): m = D("tree_cypress", "Selvi", 300); cypress(m, 6, .8); return m
def palm_tall(): m = D("palm_tall", "Uzun palmiye"); palm(m); return m
def palm_pair(): m = D("palm_pair", "Çift palmiye", 2600); palm(m, 5.2, lean=.8, x=.3); palm(m, 3.9, lean=-.7, x=-.3, z=.3, n=8); return m
def bush_round(): m = D("bush_round", "Çalı", 900); bush(m); return m
def bush_flower(): m = D("bush_flower", "Çiçekli çalı", 1200); bush(m, .75, DEEP, flower="#F2668B"); return m
def hedge_box(): m = D("hedge_box", "Budanmış çit", 900, "break"); m.box(3, 1.0, .8, LEAF[2], 0, 0, 0, .10, LEAF[1]); hedge(m, 3.0, 1.12, .92); return m
def topiary(): m = D("topiary", "Top budama", 900); planter(m, .8, .8, .5, "#A8593A"); m.cyl(.05, 1.0, TRUNK, 0, .45, 0, 6); m.blob(.42, DEEP, 0, 1.05, 0, .05, 1); m.blob(.32, DEEP, 0, 1.72, 0, .05, 1); m.blob(.2, DEEP, 0, 2.2, 0, .05, 1); return m
def flowerbed():
    m = D("flowerbed", "Çiçek tarhı", 1800, "break"); m.lathe([(0, 1.6), (.2, 1.6), (.2, 1.45)], CONC, n=12, capcol="#5A4030"); R = m.rnd
    for i in range(34): a, q = R.uniform(0, 6.28), 1.35*R.random()**.5; x, z = q*math.cos(a), q*math.sin(a); h = .42-.10*q; m.cyl(.015, h, "#5C8A35", x, .2, z, 3); m.blob(.10, ("#E8457A", "#F6C62C", "#F2F0EA")[int(q*2.1) % 3], x, .22+h, z, .1, 0)
    bush(m, .32, n=2, y=.2); return m
def grass_tuft(): m = D("grass_tuft", "Ot öbeği", 300); grass(m, 14, .45, .35); return m
def rock_big(): m = D("rock_big", "Büyük kaya", 400, "break"); rock(m, 1.3); rock(m, .6, x=1.3, z=.5); return m
def rock_group(): m = D("rock_group", "Kaya öbeği", 500, "break"); [rock(m, r, x=x, z=z, sq=(1.1, q, 1)) for r, x, z, q in ((.7, -.6, 0, 1.1), (.5, .5, .2, .8), (.35, .1, .8, .7), (.28, 1.1, -.4, .7))]; grass(m, 6, .4, .3, x=-.1, z=.5); return m
def park_island(): m = D("park_island", "Çimli ada", 2600, "break"); m.prism([(x, z) for x, z in rrect(6, 3, 1.2, 3)], .22, CONC, "y", 0, .03); m.prism([(x, z) for x, z in rrect(5.6, 2.6, 1.05, 3)], .08, "#86A93C", "y", .2, .02); tree(m, 4.6, 1.4, n=5, x=-1.3, y=.25, tr=.11); bush(m, .45, n=2, x=1.2, z=.3, y=.27, flower="#F6C62C"); rock(m, .4, x=2.0, z=-.4, y=.25); grass(m, 8, .4, .3, x=.3, z=-.5, y=.27); return m
def cloud_a(): m = D("cloud_a", "Bulut", 700, "solid"); cloud(m, 3, 5); return m
def cloud_b(): m = D("cloud_b", "Uzun bulut", 900, "solid"); cloud(m, 2.6, 8); return m
ALL = [tree_round, tree_tall, tree_wide, tree_leaning, tree_autumn, tree_red, tree_blossom, tree_young, tree_pine, tree_cypress, palm_tall, palm_pair, bush_round, bush_flower, hedge_box, topiary, flowerbed, grass_tuft, rock_big, rock_group, park_island, cloud_a, cloud_b]
