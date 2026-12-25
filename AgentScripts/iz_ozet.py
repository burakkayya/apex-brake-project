# Iz.cs kaydını okunur satırlara çevirir: her araba için yol:yan>hedef hız sapma (H havada, F fren)
import csv
from collections import defaultdict
S=open('Logs/olcum/iz.csv',encoding='utf8').read().split('\n'); print('\n'.join(l for l in S if l.startswith('#')))
g=defaultdict(list)
for r in csv.DictReader(l for l in S if l and not l.startswith('#') and not l.startswith('bitti')): g[r['ad']].append(r)
for a,v in g.items(): print(a,'t0',v[0]['t']); print('  '+' | '.join(f"{float(r['d']):.0f}:{r['lat']}>{r['hedef']} {float(r['kmh']):.0f}k {float(r['sapma']):.0f}°{'H' if r['havada']=='1' else ''}{'F' if r['fren']=='1' else ''}" for r in v[::4]))
