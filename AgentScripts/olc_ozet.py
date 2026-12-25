# Ölçüm satırlarını kısa tabloya çevirir: python olc_ozet.py Logs/olcum/a.csv ...
import csv,sys
for p in sys.argv[1:]:
    for r in csv.DictReader(open(p,encoding='utf8')):
        if not r.get('kip'): continue
        print(f"{r['dunya']:>2}.{r['bolum']:<2} {r['kip']:<5} t{r['tohum']} sıra {r['sira']} {r['son']:<10} {float(r['sure']):5.1f}/{r['hedefSn']} sn vort {float(r['vort']):4.0f} vmax {float(r['vmax']):4.0f} fren {r['fren']}/{r['frenSn']} yıldız {r['yildiz']} atılım {r['atilim']} temas {r['temas']} öndeki {r['onFark']} m geçiş [{r['gecisYeri'].strip()}] çıkan [{r['cikanRakip'].strip()}]")
