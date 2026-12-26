# kamera_ozet.py <ad> [ad2 …] [ayrinti] : KameraIz kaydında fren bırakıldıktan sonraki 1 sn'de kare başı en büyük sıçramalar (60 kare/sn)
import csv,sys
A=[a for a in sys.argv[1:] if a!='ayrinti']; ay='ayrinti' in sys.argv
K=['fov','geri','yuk','egim','yon','yatma','boy','ufukY']
for ad in A:
    R=[{k:float(v) for k,v in r.items()} for r in csv.DictReader(l for l in open(f'Logs/olcum/kamera_{ad}.csv',encoding='utf8') if not l.startswith('bitti'))]
    B=[i for i in range(1,len(R)) if R[i-1]['fren'] and not R[i]['fren'] and i+75<len(R)]
    bos=[i for i in range(1,len(R)) if R[i]['bosal'] and not R[i-1]['bosal']]; vit=[i for i in range(1,len(R)) if R[i]['vites']>R[i-1]['vites']]
    print(f"== {ad}: {R[-1]['t']:.1f} sn, bırakma {len(B)}, boşalma başlangıcı {len(bos)}, vites artışı {len(vit)}")
    def fark(i,k):
        d=R[i][k]-R[i-1][k]; return (d+180)%360-180 if k=='yon' else d
    T={k:[] for k in K}
    for b in B:
        s=f"  {R[b]['t']:6.2f} sn {R[b]['kmh']:4.0f} km/sa boşalma "+','.join(f"+{R[i]['t']-R[b]['t']:.2f}" for i in bos if b<=i<b+60)+' vites '+','.join(f"+{R[i]['t']-R[b]['t']:.2f}" for i in vit if b<=i<b+60)+' | '
        for k in K:
            j=max(range(b,b+60),key=lambda i:abs(fark(i,k)-fark(i-1,k))); v=fark(j,k)-fark(j-1,k); T[k].append(abs(v)); s+=f"{k} {v:+.2f}@{R[j]['t']-R[b]['t']:.2f}  "
        if ay: print(s)
    if B: print('  hız değişimi/kare, ortalama (en çok): '+'  '.join(f"{k} {sum(v)/len(v):.3f} ({max(v):.3f})" for k,v in T.items()))
