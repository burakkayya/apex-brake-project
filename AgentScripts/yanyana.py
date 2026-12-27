# yanyana.py <çıktı.mp4> <etiket1=bölüm1> <etiket2=bölüm2> … : Logs/video/<bölüm>.mp4 dosyalarını yan yana, etiketli tek videoda birleştirir (kısa olan son karede bekler)
import sys,os,subprocess,json,importlib.util
from PIL import Image,ImageDraw,ImageFont
K='Logs/video'; F='Assets/_Game/Art/Fonts/Exo2-BlackItalic.ttf'; cikti=sys.argv[1]; P=[a.split('=') for a in sys.argv[2:]]
def sure(p): return float(json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','json',p],capture_output=True,text=True).stdout)['format']['duration'])
T=max(sure(f'{K}/{b}.mp4') for _,b in P); k=['ffmpeg','-v','error','-y']; f=''
for i,(e,b) in enumerate(P):
    k+=['-i',f'{K}/{b}.mp4']
for i,(e,b) in enumerate(P):
    y=ImageFont.truetype(F,44); im=Image.new('RGBA',(720,96),(14,20,40,255)); d=ImageDraw.Draw(im); d.rectangle((0,88,720,96),fill=(64,205,120) if i==0 else (240,84,60)); d.text((360,44),e,font=y,fill=(255,255,255),anchor='mm'); im.save(f'{K}/_e{i}.png'); k+=['-i',f'{K}/_e{i}.png']
n=len(P)
for i in range(n): f+=f'[{i}:v]tpad=stop_mode=clone:stop_duration={T},pad=iw:ih+96[t{i}];[t{i}][{n+i}:v]overlay=0:H-h[v{i}];'
f+=''.join(f'[v{i}]' for i in range(n))+f'hstack=inputs={n}[v]'
subprocess.run(k+['-filter_complex',f,'-map','[v]','-map',f'{n-1}:a?','-t',f'{T}','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k',cikti],check=True)
for i in range(n): os.remove(f'{K}/_e{i}.png')
print(cikti,os.path.getsize(cikti)//1024,'KB',f'{T:.1f} sn')
