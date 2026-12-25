# Logs/video/<bölüm> klasörlerini bittikçe mp4'e çevirir, kareleri siler. video.py bolum[=etiket]...
import sys,os,time,subprocess,shutil
from PIL import Image,ImageDraw,ImageFont
K='Logs/video'; F='Assets/_Game/Art/Fonts/Exo2-BlackItalic.ttf'
def etiket(s,p):
    f=ImageFont.truetype(F,46); w=int(f.getlength(s)); im=Image.new('RGBA',(w+64,84)); d=ImageDraw.Draw(im); W,H=im.size; c=16
    d.polygon([(c,0),(W-c,0),(W,c),(W,H-c),(W-c,H),(c,H),(0,H-c),(0,c)],fill=(24,34,72,235)); d.text((32,H/2),s,font=f,fill=(255,255,255),anchor='lm'); im.save(p)
bas=time.time()
for a in sys.argv[1:]:
    b,_,ad=a.partition('='); d=f'{K}/{b}'
    while not os.path.exists(d+'/bitti.txt'):
        time.sleep(1)
        if time.time()-bas>float(os.environ.get('SURE','540')): print('süre doldu',b); sys.exit(1)
    time.sleep(.6); k=['ffmpeg','-v','error','-y','-framerate','30','-i',d+'/frame_%05d.png']
    ses=os.path.exists(d+'/audio.wav')
    if ses: k+=['-i',d+'/audio.wav']
    if ad: etiket(ad,d+'/e.png'); k+=['-i',d+'/e.png','-filter_complex',f"[0:v][{2 if ses else 1}:v]overlay=(W-w)/2:H*0.115:enable='lt(t,2.6)'[v]",'-map','[v]']+(['-map','1:a'] if ses else [])
    k+=['-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest',f'{K}/{b}.mp4']
    subprocess.run(k,check=True); n=len([x for x in os.listdir(d) if x.endswith('.png')]); shutil.rmtree(d); print(b,n,'kare',os.path.getsize(f'{K}/{b}.mp4')//1024,'KB',flush=True)
