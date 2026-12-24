"""Tanıtım videoları. python video.py <çıktı klasörü> oyun|vitrin|iz|ses|tablo <dünya>…   (sahneler.json'daki bölüm ve olaylarla)
oyun: 14 sn oynanış -> <w>_oyun.mp4 | vitrin: her model tek tek -> <w>_vitrin.mp4 + <w>_kart/ | tablo: kartlardan <w>_modeller.jpg
tur: birkaç bölümden kesit (sahneler.json "tur") -> <w>_tur.mp4, sesli; hazır kesitler yeniden çekilmez
iz: kare kare hız, fren, kayma, olay -> iz/<w>.json | ses: iz + oyunun ses paketi -> <w>_sesli.mp4 (önce oyun ve iz)"""
import json, os, shutil, subprocess, sys, wave
from pathlib import Path
V = Path(sys.argv[1]).resolve(); KIND = sys.argv[2]; WS = sys.argv[3:]; H = Path(__file__).resolve().parent; R = H.parents[2]
SC = json.loads((H / "sahneler.json").read_text("utf8")); V.mkdir(parents=True, exist_ok=True)


def studio(out, jobs):
    subprocess.run([sys.executable, str(H / "studio.py"), str(out), *jobs], env={**os.environ, "STUDIO_LIMIT": "900", "PYTHONIOENCODING": "utf-8"}, check=True)


YENI = "&yeni=1" if os.environ.get("YENI") else ""   # YENI=1: onay bekleyen yeni tarz paket (ArtSource/yeni)


def oyun_url(w): s = SC[w]; return f"oyun:{w}{YENI}&bolum={s['bolum']}&start={s['start']}&sec=14&ev={s['ev']}"


def vitrin(w, k=6):
    """Modeller k parçaya bölünür, ikişer ikişer çekilir, sonra uç uca eklenir."""
    c = json.loads((R / ("ArtSource/yeni" if YENI else "Assets/_Game/Art/Worlds") / w / "catalog.json").read_text("utf8")); L = [p["key"] for p in c["cars"] + c["props"]]; C = V / "cek"
    n = -(-len(L) // k); studio(C, [f"vitrin:{w}{YENI}&ad=p{i}&only=" + ",".join(L[i * n:(i + 1) * n]) for i in range(k) if L[i * n:]])
    (C / f"{w}.txt").write_text("".join(f"file '{(C / f'{w}_p{i}.mp4').as_posix()}'\n" for i in range(k) if L[i * n:]), "utf8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(C / f"{w}.txt"), "-c", "copy", str(V / f"{w}_vitrin.mp4")], check=True)
    for i in range(k): shutil.rmtree(C / f"{w}_p{i}", ignore_errors=True)
    shutil.rmtree(V / f"{w}_kart", ignore_errors=True); shutil.move(C / f"{w}_kart", V / f"{w}_kart")


def cek(w):
    C = V / "cek"; studio(C, [oyun_url(w) + "&ad=v"]); d = C / f"{w}_v"; shutil.move(str(d) + ".mp4", V / f"{w}_oyun.mp4"); shutil.rmtree(d)


def tablo(w):
    from PIL import Image
    f = sorted((V / f"{w}_kart").glob("*.jpg"), key=lambda p: int(p.name.split("_")[0])); c, W, Hh = 7, 300, 440; o = Image.new("RGB", (c * W, -(-len(f) // c) * Hh), (20, 24, 44))
    for i, p in enumerate(f): o.paste(Image.open(p).crop((0, 190, 720, 1246)).resize((W - 4, Hh - 4), Image.LANCZOS), (i % c * W + 2, i // c * Hh + 2))
    o.save(V / f"{w}_modeller.jpg", quality=88)


import numpy as np
SR=44100;A=R/"Assets/_Game/Audio"
_c={}
def L(n):
    if n not in _c:
        f=next(x for x in A.rglob(n+".*") if x.suffix in(".wav",".ogg"))
        _c[n]=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(f),"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).astype(float)
    return _c[n]
def loop(x,rate):   # rate: örnek başına okuma hızı (dizi)
    p=np.cumsum(rate)%(len(x)-1);i=p.astype(int);return x[i]+(x[i+1]-x[i])*(p-i)
ENG=dict(sehir="turbo4",pist="flat_high",kar="turbo4",col="v8_truck",orman="turbo4",sahil="flat_high",liman="turbo4",dag="flat_high",volkan="baja",otoyol="v8_muscle",kanyon="v8_truck",sanayi="v8_muscle",metropol="flat_high",maden="v8_truck",yeralti="boxer",neon="electric",uzay="electric")
SUR=dict(kar="snow",col="sand",orman="gravel",volkan="ash",kanyon="gravel",maden="gravel",yeralti="wet",metropol="wet",neon="wet",uzay="ash")
def ses(w,ad=None,sn=14):
    ad=ad or w;N=int(sn*SR);d=json.load(open(V/f"iz/{ad}.json"));t=np.arange(N)/SR;ft=np.arange(len(d))/30;c=lambda k:np.interp(t,ft,[x[k] for x in d])
    v,b,sl,air,ts=(c(k) for k in range(5));o=np.zeros(N)
    def at(n,s,g=1,r=1,off=0):
        x=L(n)[int(off*SR):];x=np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x);i=int(s*SR)
        if i<N:x=x[:N-i];o[i:i+len(x)]+=x*g
    G=[0,14,19.5,24.5,29,60];g=np.clip(np.searchsorted(G,v)-1,0,4);lo=np.array(G)[g];hi=np.array([14,19.5,24.5,29,37])[g];rp=3300+2700*np.clip((v-lo)/(hi-lo),0,1);rp[g==0]=2200+2600*np.clip(v[g==0]/14,0,1)
    k=np.ones(int(.07*SR))/int(.07*SR);rp=np.convolve(np.pad(rp,len(k)//2,"edge"),k,"same")[len(k)//2:][:N]*(.45+.55*ts)*(1+.12*np.clip(air*4,0,1))
    e=ENG[w];on=np.clip(1-b*1.4,0,1);o+=loop(L(f"engine_{e}_on"),rp/3000)*on*1.15+loop(L(f"engine_{e}_off"),rp/3000)*(1-on)*1.1
    o+=loop(L("engine_"+("v8_muscle" if e!="v8_muscle" else "turbo4")+"_on"),rp/3000*.87)*.28   # yandaki rakip
    gr=np.clip(1-air*9,0,1);one=np.ones(N);o+=loop(L("surface_"+SUR.get(w,"asphalt")),one*(.5+v/40))*gr*.5*np.clip(v/25,0,1)
    sk=np.clip(np.maximum((sl-.16)*3.4,(b-.35)*.9),0,1)*gr;sk=np.convolve(sk,np.ones(2205)/2205,"same");o+=loop(L("skid_loose" if w in("kar","col","orman","volkan","kanyon","maden","uzay") else "skid_asphalt"),one*(.8+.25*ts))*sk*.9
    o+=loop(L("wind"),one)*np.clip(v/34,0,1)**2*.35+loop(L("amb_"+w),one)*1.6
    ch=np.flatnonzero(np.diff(g)>0)/SR;last=-1
    for s in ch:
        if s-last>.5:at("gear",s,.35);last=s
    fl=np.array([x[3] for x in d])
    for i in range(1,len(d)):
        if fl[i-1]>.25 and fl[i]==0:at("land_3a" if fl[i-1]>.6 else "land_2a",i/30,.7)
        s=i/30
        for q in filter(None,d[i][5].split(",")):
            if q=="crash":at("impact_3a",s,.95);at("impact_2b",s+.12,.6);at("impact_1a",s+.35,.4)
            elif q=="topple":at("event_dag",s+.2,.45);at("impact_3b",s+.15,.5,.7);at("impact_3a",s+1.9,.9,.6);at("impact_2a",s+2.25,.6,.75)
            elif q=="burst":at("event_pist",s,.95,1,1.2);at("impact_3b",s+.05,.6,.55);at("impact_2b",s+.7,.4)
            elif q=="meteor":
                for j in range(5):at("whoosh",s+.6+j*.36,.5,.6);at("event_pist",s+1.5+j*.38,.4,.85+j*.06,1.2)
            else:at({"flood":"event_sahil","lava":"event_volkan","avalanche":"event_kar","icefall":"event_kar","storm":"event_col","logs":"event_orman","rockfall":"event_dag","geyser":"event_yeralti","blackout":"event_neon","eruption":"event_uzay" if w=="uzay" else "event_volkan"}[q],s,.75,1.25 if q=="icefall" else 1)
    o*=np.clip(t/.25,0,1)*np.clip((sn-t)/(.4 if sn==14 else .12),0,1);o=np.tanh(o*1.15)*.86
    r_=float(np.sqrt((o**2).mean()));pk=float(abs(o).max());print(ad,f"rms {20*np.log10(r_):.1f} dB tepe {pk:.2f}")
    with wave.open(str(V/f"{ad}.wav"),"wb") as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((o*32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(V/f"{ad}_oyun.mp4"),"-i",str(V/f"{ad}.wav"),"-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(V/f"{ad}_sesli.mp4")],check=True)
def tur(w):
    C=V/"cek";T=SC[w]["tur"];ad=lambda q:f"{w}_t{q[0]}"
    J=[f"oyun:{w}{YENI}&bolum={b}&start={s}&sec={n}&ev=&iz=1&izad={ad((b,))}&ad=t{b}" for b,s,n in T if not (V/f"{ad((b,))}_oyun.mp4").exists()]
    if J:studio(C,J)
    for q in T:
        a=ad(q);m=C/f"{a}.mp4"
        if m.exists():
            shutil.move(m,V/f"{a}_oyun.mp4");(V/"iz").mkdir(exist_ok=True);shutil.move(C/f"iz/{a}.json",V/f"iz/{a}.json")
        ses(w,a,q[2])
    (V/f"{w}_tur.txt").write_text("".join(f"file '{(V/f'{ad(q)}_sesli.mp4').as_posix()}'\n" for q in T),"utf8")
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(V/f"{w}_tur.txt"),"-c:v","copy","-c:a","aac","-b:a","128k",str(V/f"{w}_tur.mp4")],check=True)

if KIND == "iz": studio(V, [oyun_url(w) + "&every=60&from=0&iz=1&ad=iz" for w in WS])
else:
    for w in WS: {"oyun": cek, "vitrin": vitrin, "tablo": tablo, "ses": ses, "tur": tur}[KIND](w)
