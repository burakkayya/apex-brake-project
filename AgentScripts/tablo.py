# Klasördeki resimlerden adlı tablo: tablo.py cikti.jpg sutun genislik dosya...
import sys; from PIL import Image, ImageDraw
cik,sut,gen=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=sys.argv[4:]; r=[Image.open(x).convert('RGB') for x in f]; r=[i.resize((gen,round(i.height*gen/i.width))) for i in r]; h=max(i.height for i in r)+16; n=-(-len(r)//sut)
t=Image.new('RGB',(sut*(gen+4),n*h),(20,24,36)); d=ImageDraw.Draw(t)
for k,i in enumerate(r): x,y=k%sut*(gen+4),k//sut*h; t.paste(i,(x,y+16)); d.text((x+3,y+2),f[k].replace('\\','/').split('/')[-1].rsplit('.',1)[0],fill=(255,255,255))
t.save(cik,quality=88); print(t.size)
