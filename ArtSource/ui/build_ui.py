"""Apex Brake arayüz paketi: dünya amblemleri, dikey arka planlar ve ortak ikonlar.
Kaynak SVG'ler ArtSource/ui/svg, çıktı PNG'ler Assets/_Game/Art/UI/Worlds altına yazılır.
Çalıştırma: python ArtSource/ui/build_ui.py"""
import math, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SVG = ROOT / "ArtSource/ui/svg"
OUT = ROOT / "Assets/_Game/Art/UI/Worlds"
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]

# kimlik: (ana, ikincil, zemin, gök, vurgu)  — tasarım dokümanı §3
W = {
 "sehir": ("FFD21F","2F6BFF","5B6472","9FD3FF","FF5A3C"), "kar": ("E8F4FF","2C7DA0","C9DCE8","B7E3FF","FF4D5A"),
 "col": ("E9A23B","B5482A","E8C98A","FFD9A0","21B6A8"), "orman": ("5FAE4A","8A5A33","3E6B3A","CFEFC2","FFB02E"),
 "sahil": ("FF7F6B","1FB5C9","F6DFA6","8FE3FF","FFE05C"), "volkan": ("FF5A1F","2B2528","4A3B3B","6B2E2A","FFC23D"),
 "yeralti": ("29D3C2","5A3FA0","2D3550","12203A","F5E663"), "oyuncak": ("FF4F6D","3D8BFF","F2C48D","FFF1D6","57C84D"),
 "gokyuzu": ("F4F7FF","E0A040","7CC46B","7FC8FF","E94F64"), "perili": ("6C4AB6","FF8A1F","2E2A3D","1B1A2E","8BFF6A"),
 "seker": ("FF8CC6","8DE0D0","FFE3B0","FFD6EC","7A4A32"), "uzay": ("F2F4F8","FF6A2B","8B8FA3","0E1230","4FE3FF"),
 "neon": ("14162B","FF2E97","1D2140","0A0B18","2BF5FF"),
}
def rgb(h): return [int(h[i:i+2],16) for i in (0,2,4)]
def mix(a,b,t): return "%02X%02X%02X" % tuple(round(x+(y-x)*t) for x,y in zip(rgb(a),rgb(b)))
def poly(pts,f,extra=""): return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)}" fill="#{f}" {extra}/>'
def rect(x,y,w,h,f,extra=""): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#{f}" {extra}/>'
def circ(x,y,r,f,extra=""): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#{f}" {extra}/>'
def path(d,f,extra=""): return f'<path d="{d}" fill="#{f}" {extra}/>'
def svg(w,h,body,defs=""): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>'
def cham(x,y,w,h,c): return [(x+c,y),(x+w,y),(x+w,y+h-c),(x+w-c,y+h),(x,y+h),(x,y+c)]

# ---- süs siluetleri: (x, taban y, ölçek, renk, açık renk) → svg; 100 birim yükseklik ----
def s_building(x,y,s,c,l,r):
    w=r.uniform(34,60)*s; h=r.uniform(90,190)*s; o=rect(x-w/2,y-h,w,h,c)+rect(x-w/2,y-h,w*.28,h,mix(c,"000000",.18))
    for i in range(int(h/(16*s))-1):
        for j in range(3):
            if r.random()<.55: o+=rect(x-w*.12+j*w*.2,y-h+(10+i*16)*s,w*.11,7*s,l,'opacity=".7"')
    return o
def s_pine(x,y,s,c,l,r): return rect(x-4*s,y-18*s,8*s,18*s,mix(c,"3A2416",.6))+"".join(poly([(x-w*s,y-b*s),(x+w*s,y-b*s),(x,y-t*s)],c)+poly([(x-w*s,y-b*s),(x-w*.25*s,y-b*s),(x,y-t*s)],l,'opacity=".55"') for w,b,t in((32,14,62),(25,42,86),(17,68,110)))
def s_cactus(x,y,s,c,l,r): return rect(x-8*s,y-90*s,16*s,90*s,c,f'rx="{8*s}"')+path(f"M{x-8*s} {y-34*s}h{-18*s}v{-26*s}h{11*s}v{15*s}h{7*s}z M{x+8*s} {y-46*s}h{20*s}v{-28*s}h{-11*s}v{17*s}h{-9*s}z",c)+rect(x-5*s,y-84*s,4*s,80*s,l,'opacity=".5"')
def s_mesa(x,y,s,c,l,r): return poly([(x-80*s,y),(x-58*s,y-64*s),(x-50*s,y-96*s),(x+42*s,y-96*s),(x+54*s,y-58*s),(x+82*s,y)],c)+poly([(x-80*s,y),(x-58*s,y-64*s),(x-50*s,y-96*s),(x-22*s,y-96*s),(x-34*s,y)],l,'opacity=".5"')
def s_tree(x,y,s,c,l,r): return rect(x-6*s,y-50*s,12*s,50*s,"6B4527")+poly([(x+42*s*math.cos(a*math.pi/4+.3),y-78*s+36*s*math.sin(a*math.pi/4+.3)) for a in range(8)],c)+poly([(x-8*s+24*s*math.cos(a*math.pi/3),y-88*s+18*s*math.sin(a*math.pi/3)) for a in range(6)],l,'opacity=".6"')
def s_palm(x,y,s,c,l,r):
    o=path(f"M{x-5*s} {y}Q{x+2*s} {y-60*s} {x+14*s} {y-104*s}l{8*s} {2*s}Q{x+12*s} {y-56*s} {x+7*s} {y}z","8A5A33")
    for dx,dy in((-52,16),(-40,-16),(-10,-34),(30,-28),(52,-2),(44,26)): o+=path(f"M{x+18*s} {y-104*s}Q{x+(18+dx*.6)*s} {y-(118-dy)*s} {x+(18+dx)*s} {y-(104-dy)*s}Q{x+(18+dx*.5)*s} {y-(100-dy*.4)*s} {x+18*s} {y-98*s}z",c)
    return o
def s_volcano(x,y,s,c,l,r): return poly([(x-120*s,y),(x-30*s,y-120*s),(x+26*s,y-120*s),(x+120*s,y)],c)+poly([(x-30*s,y-120*s),(x+26*s,y-120*s),(x+14*s,y-84*s),(x+2*s,y-104*s),(x-8*s,y-62*s),(x-16*s,y-98*s)],l)
def s_column(x,y,s,c,l,r): return "".join(poly([(x+(k*18-27)*s,y),(x+(k*18-27)*s,y-h*s),(x+(k*18-18)*s,y-(h+7)*s),(x+(k*18-9)*s,y-h*s),(x+(k*18-9)*s,y)],c if k%2 else mix(c,l,.22)) for k,h in enumerate((r.uniform(40,70),r.uniform(80,120),r.uniform(55,95))))
def s_crystal(x,y,s,c,l,r): return "".join(poly([(x+(d-w)*s,y),(x+(d*1.6-w)*s,y-h*.75*s),(x+d*2*s,y-h*s),(x+(d*1.6+w)*s,y-h*.72*s),(x+(d+w)*s,y)],c)+poly([(x+(d-w)*s,y),(x+(d*1.6-w)*s,y-h*.75*s),(x+d*2*s,y-h*s),(x+d*1.2*s,y)],l,'opacity=".65"') for d,w,h in((-20,10,64),(18,9,52),(0,14,104)))
def s_block(x,y,s,c,l,r):
    k=r.choice(["FF4F6D","3D8BFF","57C84D","FFC83A"]); return rect(x-34*s,y-68*s,68*s,68*s,k,f'rx="{7*s}"')+rect(x-25*s,y-59*s,50*s,50*s,mix(k,"FFFFFF",.3),f'rx="{5*s}"')+circ(x,y-34*s,15*s,k)
def s_pencil(x,y,s,c,l,r): return rect(x-10*s,y-130*s,20*s,130*s,"FFC83A")+rect(x-10*s,y-130*s,7*s,130*s,"F2A900")+poly([(x-10*s,y-130*s),(x+10*s,y-130*s),(x,y-160*s)],"F2D9B0")+poly([(x-4*s,y-148*s),(x+4*s,y-148*s),(x,y-160*s)],"3A3A44")
def s_island(x,y,s,c,l,r):
    y-=r.uniform(20,220)*s; return poly([(x-70*s,y),(x+70*s,y),(x+34*s,y+44*s),(x+4*s,y+86*s),(x-30*s,y+48*s)],"9A7B5C")+poly([(x-70*s,y),(x-52*s,y-16*s),(x+50*s,y-18*s),(x+70*s,y),(x+40*s,y+10*s),(x-44*s,y+10*s)],c)+s_tree(x-14*s,y-12*s,s*.6,c,l,r)
def s_balloon(x,y,s,c,l,r):
    y-=r.uniform(150,420)*s; k=r.choice(["E94F64","E0A040","F4F7FF"]); return poly([(x+40*s*math.cos(a*math.pi/5),y-60*s+44*s*math.sin(a*math.pi/5)) for a in range(10)],k)+poly([(x-14*s,y-102*s),(x+14*s,y-102*s),(x+12*s,y-18*s),(x-12*s,y-18*s)],mix(k,"FFFFFF",.4))+rect(x-10*s,y-6*s,20*s,14*s,"8A5A33")
def s_house(x,y,s,c,l,r): return poly([(x-30*s,y),(x-38*s,y-84*s),(x+22*s,y-92*s),(x+34*s,y)],c)+poly([(x-52*s,y-80*s),(x-14*s,y-146*s),(x+38*s,y-90*s)],mix(c,"000000",.35))+poly([(x-20*s,y-34*s),(x-22*s,y-62*s),(x-4*s,y-64*s),(x-2*s,y-35*s)],l)+rect(x+8*s,y-40*s,14*s,40*s,mix(c,"000000",.4))
def s_dead(x,y,s,c,l,r): return path(f"M{x-7*s} {y}L{x-4*s} {y-60*s}L{x-34*s} {y-92*s}L{x-2*s} {y-74*s}L{x+2*s} {y-124*s}L{x+7*s} {y-80*s}L{x+38*s} {y-108*s}L{x+8*s} {y-58*s}L{x+9*s} {y}z",c)
def s_lolly(x,y,s,c,l,r):
    k=r.choice(["FF8CC6","8DE0D0","FFC83A"]); return rect(x-4*s,y-80*s,8*s,80*s,"FFFFFF")+circ(x,y-100*s,32*s,k)+"".join(path(f"M{x} {y-100*s}L{x+32*s*math.cos(a)} {y-100*s+32*s*math.sin(a)}A{32*s} {32*s} 0 0 1 {x+32*s*math.cos(a+.6)} {y-100*s+32*s*math.sin(a+.6)}z","FFFFFF",'opacity=".6"') for a in(0,1.257,2.513,3.77,5.027))
def s_cake(x,y,s,c,l,r): return rect(x-40*s,y-46*s,80*s,46*s,"7A4A32",f'rx="{6*s}"')+path(f"M{x-44*s} {y-54*s}h{88*s}v{20*s}q{-11*s} {16*s} {-22*s} 0q{-11*s} {14*s} {-22*s} 0q{-11*s} {16*s} {-22*s} 0q{-11*s} {14*s} {-22*s} 0z","FF8CC6")+circ(x,y-62*s,10*s,"FF4F6D")
def s_dome(x,y,s,c,l,r): return path(f"M{x-56*s} {y}A{56*s} {56*s} 0 0 1 {x+56*s} {y}z","C9D2E3")+path(f"M{x-40*s} {y-10*s}A{42*s} {42*s} 0 0 1 {x-4*s} {y-46*s}V{y-10*s}z","4FE3FF",'opacity=".8"')+rect(x-60*s,y-8*s,120*s,8*s,"FF6A2B")
def s_crater(x,y,s,c,l,r): return poly([(x-70*s,y),(x-40*s,y-34*s),(x-6*s,y-22*s),(x+26*s,y-48*s),(x+70*s,y)],c)+poly([(x-70*s,y),(x-40*s,y-34*s),(x-28*s,y)],l,'opacity=".4"')
def s_neon(x,y,s,c,l,r):
    w=r.uniform(40,64)*s; h=r.uniform(130,270)*s; k=r.choice(["FF2E97","2BF5FF","9D5CFF"]); o=rect(x-w/2,y-h,w,h,c)+rect(x-w/2,y-h,w,3.5*s,k)+rect(x-w/2,y-h,3*s,h,k)
    for i in range(int(h/(20*s))-1):
        if r.random()<.6: o+=rect(x-w*.28,y-h+(14+i*20)*s,w*r.uniform(.2,.6),5*s,k,'opacity=".65"')
    return o
DECOR = {"sehir":(s_building,s_building),"kar":(s_pine,s_pine),"col":(s_mesa,s_cactus),"orman":(s_pine,s_tree),"sahil":(s_palm,s_palm),
 "volkan":(s_volcano,s_column),"yeralti":(s_crystal,s_crystal),"oyuncak":(s_pencil,s_block),"gokyuzu":(s_balloon,s_island),"perili":(s_dead,s_house),
 "seker":(s_cake,s_lolly),"uzay":(s_crater,s_dome),"neon":(s_neon,s_neon)}
DARK = {"volkan","yeralti","perili","uzay","neon"}

def background(k):
    a,b,g,sky,v=W[k]; r=random.Random(k); w,h=1080,1920; hz=1010
    top=mix(sky,"000000",.35) if k in DARK else mix(sky,b,.35); low={"volkan":"FF7A2E","yeralti":"1F6F86","perili":"5B3F8F","uzay":"3A2F6B","neon":"5A1E6E"}.get(k,mix(sky,"FFFFFF",.55))
    defs=f'<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#{top}"/><stop offset="1" stop-color="#{low}"/></linearGradient><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#06080D" stop-opacity="0"/><stop offset="1" stop-color="#06080D" stop-opacity=".92"/></linearGradient><linearGradient id="t" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#06080D" stop-opacity="0"/><stop offset="1" stop-color="#06080D" stop-opacity=".6"/></linearGradient>'
    o=f'<rect width="{w}" height="{hz+40}" fill="url(#s)"/>'
    if k in {"uzay","neon","perili"}: o+="".join(circ(r.uniform(0,w),r.uniform(0,hz-250),r.uniform(1.2,3.6),"FFFFFF",f'opacity="{r.uniform(.3,.95):.2f}"') for _ in range(110))
    if k=="uzay": o+=circ(790,430,170,"E0784A")+circ(740,390,150,"F09A62",'opacity=".55"')+f'<ellipse cx="790" cy="430" rx="270" ry="46" fill="none" stroke="#F6D8B0" stroke-width="14" transform="rotate(-18 790 430)" opacity=".85"/>'
    elif k=="yeralti": o+="".join(poly([(x-r.uniform(24,60),0),(x+r.uniform(24,60),0),(x,r.uniform(160,480))],mix("2D3550","000000",.25)) for x in range(20,1100,88))
    elif k!="oyuncak":
        c={"perili":"FFF3C4","neon":"FF2E97","volkan":"FFC23D"}.get(k,"FFFFFF"); o+=circ(770,520,130,c,'opacity=".25"')+circ(770,520,92,c,'opacity=".95"')
    if k in {"sehir","sahil","gokyuzu","seker","kar","orman"}:
        for _ in range(6):
            x,y,s=r.uniform(40,1040),r.uniform(170,680),r.uniform(.7,1.5); o+=f'<g opacity=".75">'+rect(x-90*s,y-16*s,180*s,32*s,"FFFFFF",f'rx="{16*s}"')+rect(x-46*s,y-42*s,100*s,46*s,"FFFFFF",f'rx="{23*s}"')+"</g>"
    far,near=DECOR[k]; fog=low;  base={"kar":"2C7DA0","sahil":"3E9E5C","sehir":"3E4C68","yeralti":"5A3FA0","perili":"2E2A3D","neon":"14162B","volkan":"2B2528","uzay":"8B8FA3","col":"B5482A","orman":"3E6B3A","gokyuzu":"7CC46B"}.get(k,b); lit={"sehir":"FFE58A","volkan":"FF5A1F","perili":"FF8A1F","yeralti":"29D3C2","kar":"FFFFFF","neon":"2BF5FF"}.get(k,mix(base,"FFFFFF",.35))
    nb,nl=("2E8B63","8FD6A8") if k=="col" else (base,lit)
    o+=poly([(0,hz+40),(0,hz-120)]+[(x,hz-r.uniform(70,210)) for x in range(90,1080,110)]+[(1080,hz-110),(1080,hz+40)],mix(base,fog,.72))
    for x in range(30,1100,120): o+=far(x+r.uniform(-24,24),hz-20,r.uniform(1.1,1.6),mix(base,fog,.48),mix(lit,fog,.3),r)
    o+=rect(0,hz-24,w,h-hz+24,g)+poly([(0,hz-24),(1080,hz-24),(1080,hz+26),(0,hz+60)],mix(g,"FFFFFF",.16))
    road={"seker":"8A5A44","uzay":"5A5F78","neon":"14162B","kar":"8FA6B8","oyuncak":"4A5470"}.get(k,mix("3A4150",g,.15)); edge=v if k!="seker" else "FFFFFF"
    o+=poly([(500,hz-24),(580,hz-24),(1330,h),(-250,h)],edge)+poly([(505,hz-24),(575,hz-24),(1240,h),(-160,h)],road)
    for i in range(7):
        t0,t1=(i/7)**2.1,((i+.5)/7)**2.1; y0,y1=hz-24+(h-hz+24)*t0,hz-24+(h-hz+24)*t1; w0,w1=2+26*t0,2+26*t1; o+=poly([(540-w0/2,y0),(540+w0/2,y0),(540+w1/2,y1),(540-w1/2,y1)],"FFFFFF",'opacity=".85"')
    for y,s,off in((hz+24,2.0,210),(hz+120,2.9,360),(hz+290,4.2,505)):
        for sd in(-1,1): o+=near(540+sd*(off+r.uniform(0,46)),y,s*r.uniform(.88,1.1),mix(nb,fog,.12 if y<hz+100 else 0),nl,r)
    return svg(w,h,o+f'<rect y="1060" width="{w}" height="860" fill="url(#f)"/><rect width="{w}" height="420" fill="url(#t)"/>',defs)

def emblem(k):
    a,b,g,sky,v=W[k]; r=random.Random("e"+k); c=v if k in{"neon","volkan","sahil"} else a; _,near=DECOR[k]; base={"sehir":"2F6BFF","kar":"2C7DA0","col":"2E9E6B","orman":"5FAE4A","sahil":"3E9E5C","volkan":"8A6A66","yeralti":"29D3C2","gokyuzu":"7CC46B","perili":"6C4AB6","neon":"2A2F5C"}.get(k,b); lit={"sehir":"FFE58A","volkan":"FF5A1F","perili":"FF8A1F"}.get(k,mix(base,"FFFFFF",.5))
    defs=f'<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#{mix(sky,"0C1019",.25)}"/><stop offset="1" stop-color="#0C1019"/></linearGradient><clipPath id="c"><polygon points="{" ".join(f"{x},{y}" for x,y in cham(34,34,444,444,84))}"/></clipPath>'
    body=f'<rect width="512" height="512" fill="url(#p)"/>'
    if k in("sehir","neon"): body+=near(140,404,1.25,base,lit,random.Random(3))+near(372,404,1.25,mix(base,"FFFFFF",.15),lit,random.Random(8))+near(256,404,1.35,mix(base,"000000",.2),lit,random.Random(14))
    elif k=="gokyuzu": body+=circ(256,200,0,a)+near(256,330,2.2,base,lit,type("R",(),{"uniform":lambda s,a,b:0,"choice":lambda s,x:x[0]})())
    elif k=="volkan": body+=s_volcano(256,404,1.9,"5A4A4A",lit,r)
    elif k=="uzay": body+=circ(350,150,58,"E0784A")+s_dome(256,404,2.7,base,lit,r)
    else: body+=near(256,404,{"sahil":2.6,"kar":2.6,"col":2.8,"perili":1.9,"oyuncak":3.4,"seker":2.2}.get(k,2.6),base,lit,r)
    body+=rect(0,404,512,108,g)+poly([(222,404),(290,404),(356,512),(156,512)],"3A4150")+poly([(252,412),(260,412),(266,470),(246,470)],"FFFFFF")
    return svg(512,512,poly(cham(14,14,484,484,92),"0C1019")+poly(cham(20,20,472,472,89),c)+f'<g clip-path="url(#c)">{body}</g>'+poly([(118,34),(478,34),(478,42),(110,42)],"FFFFFF",'opacity=".35"'),defs)

def icon(k):
    Y,Yd,wt="FFD21F","F2A900","FFFFFF"
    b={"para":circ(128,128,104,Yd)+circ(128,120,100,Y)+circ(128,120,76,Yd,'opacity=".55"')+path("M100 74h22v34l40-14v18l-40 14v10l40-14v18l-40 14v14c26 0 40-14 44-36h20c-4 34-28 54-64 54h-22v-41l-18 6v-18l18-6v-10l-18 6v-18l18-6z","7A5200"),
     "ivme":path("M150 14L52 144h58l-14 98 108-140h-62z","FF8A1F")+path("M150 14L52 144h30l60-88z","FFC23D"),
     "hiz":path("M24 176a104 104 0 1 1 208 0h-34a70 70 0 1 0-140 0z","3CCBFF")+path("M186 92L118 166a18 18 0 1 0 26 24z",wt),
     "lastik":circ(128,128,108,"2A3040")+circ(128,128,92,"3C4458")+circ(128,128,62,"C9D2E3")+"".join(f'<rect x="119" y="70" width="18" height="50" fill="#2A3040" transform="rotate({i*72} 128 128)"/>' for i in range(5))+circ(128,128,18,"2BE38C"),
     "gelir":rect(36,150,40,76,"0FA868")+rect(92,134,40,92,"2BE38C")+rect(148,112,40,114,"7DF5BD")+path("M28 118L92 62l28 24 58-52-18-18h62v62l-18-18-76 70-28-24-52 46z","FFD21F"),
     "kilit":path("M74 116V84a54 54 0 0 1 108 0v32h-24V84a30 30 0 0 0-60 0v32z","A9B2C4")+poly(cham(48,112,160,122,22),"C9D2E3")+circ(128,160,16,"242D40")+rect(121,164,14,34,"242D40"),
     "tamam":poly(cham(24,24,208,208,40),"0FA868")+path("M70 130l22-22 26 26 60-62 22 22-82 86z",wt),
     "kupa":path("M70 30h116v64a58 58 0 0 1-116 0z",Y)+path("M70 46H30c0 50 18 72 48 74l-6-20c-14-2-22-14-24-36h22zM186 46h40c0 50-18 72-48 74l6-20c14-2 22-14 24-36h-22z",Yd)+rect(116,148,24,40,Yd)+poly([(76,226),(88,188),(168,188),(180,226)],Y)+rect(88,30,20,70,"FFE99A"),
     "yildiz":poly([(128+(108 if i%2==0 else 48)*math.sin(i*math.pi/5),134-(108 if i%2==0 else 48)*math.cos(i*math.pi/5)) for i in range(10)],Y),
     "harita_acik":poly(cham(28,28,200,200,44),"242D40")+poly(cham(42,42,172,172,37),"3B82FF"),
     "harita_secili":poly(cham(12,12,232,232,50),wt)+poly(cham(26,26,204,204,44),Y),
     "harita_kilitli":poly(cham(28,28,200,200,44),"242D40")+poly(cham(42,42,172,172,37),"121824")}[k]
    return svg(256,256,b)
def frame(sel):
    c="FFD21F" if sel else "39445C"
    return svg(192,192,poly(cham(6,6,180,180,34),c)+poly(cham(12 if sel else 9,12 if sel else 9,168 if sel else 174,168 if sel else 174,32),"121824")+rect(44,14,140,2.5,"FFFFFF",'opacity=".28"'))

def main():
    exe=next((b for b in BROWSERS if os.path.exists(b)),None)
    if not exe: sys.exit("Chrome ya da Edge bulunamadı")
    only=set(sys.argv[1:]); jobs=[]
    def add(n,s,w,h):
        if only and n.split("/")[-1] not in only: return
        p=SVG/(n+".svg"); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s,encoding="utf8"); jobs.append((n,p,w,h))
    for k in W: add(f"{k}/arkaplan",background(k),1080,1920); add(f"{k}/amblem",emblem(k),512,512)
    for k in "para ivme hiz lastik gelir kilit tamam kupa yildiz harita_acik harita_secili harita_kilitli".split(): add("ortak/"+k,icon(k),256,256)
    add("ortak/kart",frame(0),192,192); add("ortak/kart_secili",frame(1),192,192)
    # Aynı boydaki görseller tek sayfada çizilip kesilir: tarayıcı açılışı görsel başına değil sayfa başına ödenir.
    from PIL import Image
    groups={}
    for q in jobs: groups.setdefault((q[2],q[3]),[]).append(q)
    sheets=[(w,h,g[i:i+n]) for (w,h),g in groups.items() for n in (5 if h>1000 else 16,) for i in range(0,len(g),n)]
    def render(sh):
        w,h,g=sh; cols=min(5 if h>1000 else 4,len(g)); rows=math.ceil(len(g)/cols)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
            html=Path(prof)/"p.html"; shot=Path(prof)/"s.png"
            html.write_text('<body style="margin:0;overflow:hidden">'+"".join(f'<img src="{q[1].as_uri()}" style="position:absolute;left:{(i%cols)*w}px;top:{(i//cols)*h}px;width:{w}px;height:{h}px">' for i,q in enumerate(g)),encoding="utf8")
            subprocess.run([exe,"--headless=new","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=1",f"--user-data-dir={prof}\\u","--default-background-color=00000000",f"--window-size={cols*w},{rows*h}",f"--screenshot={shot}",html.as_uri()],capture_output=True,timeout=120)
            im=Image.open(shot).convert("RGBA"); assert im.size==(cols*w,rows*h),im.size
            for i,q in enumerate(g):
                c=im.crop(((i%cols)*w,(i//cols)*h,(i%cols+1)*w,(i//cols+1)*h)); assert c.getextrema()[3][1]>0,"boş: "+q[0]
                o=OUT/(q[0]+".png"); o.parent.mkdir(parents=True,exist_ok=True); (c.convert("RGB") if h>1000 else c).save(o,optimize=True)
        return len(g)
    with ThreadPoolExecutor(3) as ex: print(sum(ex.map(render,sheets)),"görsel yazıldı")
if __name__=="__main__": main()
