// Yeni tarz yarış göstergesi (?yeni=1). ArtSource/ui/mobil/kit.py ile aynı biçim: düz renk, 45° pah, üstte açık altta koyu kenar. 390 birimlik ekran 720'ye ölçeklenir. oyun.html çağırır.
const UK=720/390,TON={yellow:['#ffe384','#ffc41f','#f2a900','#b47400','#18203f'],blue:['#5fa6f5','#1f74d6','#195fb4','#123f7c','#fff'],red:['#ff8f7d','#e23a2a','#c22c1f','#861a11','#fff'],dark:['#46568c','#25305c','#1b2448','#10162f','#fff'],ice:['#fff','#f1f5fb','#d5deed','#9faec8','#18203f']};
const octP=(x,y,w,h,k)=>[[x+k,y],[x+w-k,y],[x+w,y+k],[x+w,y+h-k],[x+w-k,y+h],[x+k,y+h],[x,y+h-k],[x,y+k]];
function bev(x,y,w,h,t,k=8,e=4){const c=TON[t];X.save();X.beginPath();octP(x,y,w,h,k).forEach((q,i)=>i?X.lineTo(...q):X.moveTo(...q));X.closePath();X.clip();X.fillStyle=c[1];X.fillRect(x,y,w,h);X.fillStyle=c[0];X.fillRect(x,y,w,e);X.fillStyle=c[2];X.fillRect(x,y+h-e,w,e);X.restore()}
const HO=[[50,1],[93,25.5],[93,74.5],[50,99],[7,74.5],[7,25.5]],HI=[[50,12],[83,31],[83,69],[50,88],[17,69],[17,31]];
function hexa(cx,cy,s,t){const c=TON[t],m=q=>[cx+(q[0]-50)*s/100,cy+(q[1]-50)*s/100];[0,2,3,3,2,0].forEach((k,i)=>poly([HO[i],HO[(i+1)%6],HI[(i+1)%6],HI[i]].map(m),c[k]));poly(HI.map(m),c[1])}
const tk=(s,x,y,z,c='#fff',al='center',w=800,it='italic ')=>{X.font=`${it}${w} ${z}px Kanit,"Segoe UI"`;X.textAlign=al;X.textBaseline='middle';X.fillStyle=c;X.fillText(s,x,y);return X.measureText(s).width},gen=(s,z,w=800)=>{X.font=`italic ${w} ${z}px Kanit`;return X.measureText(s).width};
let PC=[];const hudFont=async()=>{PC=CAT.cars.map(e=>e.paint);const l=document.createElement('link');l.rel='stylesheet';l.href='https://fonts.googleapis.com/css2?family=Kanit:ital,wght@0,500;0,700;0,800;1,800&display=swap';await new Promise(r=>{l.onload=l.onerror=r;document.head.append(l)});await Promise.all(['italic 800','800','700','500'].map(w=>document.fonts.load(w+' 20px Kanit','ŞİğAaBb12')))};
// Sade gösterge: solda sıra, ortada ince yarış çizgisi, sağda duraklat, altta küçük hız ve fren diski. Ekranın her yeri fren; işaret yalnız hatırlatır.
const golge=(b=7,a=.55)=>{X.shadowColor=`rgba(8,14,32,${a})`;X.shadowBlur=b*UK;X.shadowOffsetY=1.2*UK},golgeYok=()=>{X.shadowColor='transparent';X.shadowBlur=0;X.shadowOffsetY=0};
const disk=(x,y,r,b)=>{const c=(v,k)=>`rgba(${Math.round(255)},${Math.round(mix(255,v,k))},${Math.round(mix(255,v*.72,k))},`;X.save();X.translate(x,y);golge(5,.35);X.lineCap='butt';X.strokeStyle=c(84,b)+(.62+.38*b)+')';X.lineWidth=2;X.beginPath();X.arc(0,0,r,0,7);X.stroke();X.lineWidth=1.4;X.beginPath();X.arc(0,0,r*.42,0,7);X.stroke();X.fillStyle=c(84,b)+(.55+.45*b)+')';for(let i=0;i<10;i++){const a=i/10*6.2832;X.beginPath();X.arc(Math.cos(a)*r*.71,Math.sin(a)*r*.71,r*.055,0,7);X.fill()}
 X.strokeStyle=b>.1?`rgba(236,58,40,${.75+.25*b})`:'rgba(255,196,31,.92)';X.lineWidth=r*(.30+.06*b);X.beginPath();X.arc(0,0,r*(1.02-.04*b),-1.35,-.25);X.stroke();X.restore()};
function hudNew(t){const c=cars[0],fr=cars.filter(o=>o.s>c.s),rk=1+fr.length;if(rk!==rankV){if(rankV)rankT=t;rankV=rk}const g=ss(1.3,1.8,t),f=q=>clamp(q.s/TOT),b=clamp(c.brk);X.save();X.scale(UK,UK);
 // fren: alttan yükselen hafif kızıllık
 if(b>.05){const q=X.createRadialGradient(195,720,20,195,720,250);q.addColorStop(0,`rgba(226,48,30,${.30*b})`);q.addColorStop(1,'rgba(226,48,30,0)');X.fillStyle=q;X.fillRect(0,440,390,260)}
 X.globalAlpha=g;{const q=X.createLinearGradient(0,0,0,96);q.addColorStop(0,'rgba(8,16,40,.40)');q.addColorStop(1,'rgba(8,16,40,0)');X.fillStyle=q;X.fillRect(0,0,390,96)}
 {const p=1+.30*Math.max(0,1-(t-rankT)/.35);X.save();X.translate(22,46);X.scale(p,p);golge(8,.6);const w=gen(rk,40);tk(rk,0,0,40,rk===1?'#ffd23c':'#fff','left');tk('/'+cars.length,w+4,8,15,'rgba(255,255,255,.78)','left',700);golgeYok();X.restore()}
 {const x0=122,w=146,y=43;golge(5,.45);X.fillStyle='rgba(255,255,255,.42)';X.fillRect(x0,y,w,2.4);golgeYok();X.fillStyle='#ffc41f';X.fillRect(x0,y,w*f(c),2.4);for(const o of[...cars].reverse()){const x=x0+w*clamp(f(c)+(f(o)-f(c))*2.4),me=o===c,r=me?4.6:3;X.fillStyle=me?'#fff':PC[cars.indexOf(o)];X.beginPath();X.arc(x,y+1.2,r,0,7);X.fill()}}
 golge(6,.5);X.fillStyle='rgba(255,255,255,.92)';X.fillRect(352,35,4.6,17);X.fillRect(361,35,4.6,17);
 {const v=c.v*3.6;tk(Math.round(v),340,652,30,'#fff','right');tk('km/sa',344,656,11,'rgba(255,255,255,.8)','left',500,'')}golgeYok();
 disk(195,646,18,b);if(BL===1&&t<6){X.globalAlpha=g*(1-ss(5,6,t));golge(5,.5);tk('Frenlemek için basılı tut',195,610,13,'#fff','center',500,'');golgeYok()}
 // bölüm adı: açılışta kısa ve ince
 if(t<2.6){const o=ss(.15,.5,t)*(1-ss(2.1,2.6,t)),d=(1-ss(.15,.6,t))*18;X.globalAlpha=o;golge(10,.6);X.fillStyle='#ffc41f';X.fillRect(24-d,150,3.4,44);tk(LV.ad,38-d,162,28,'#fff','left');tk(`${L.ad}, bölüm ${BL}`,39-d,186,13.5,'rgba(255,255,255,.85)','left',500,'');golgeYok()}
 X.restore()}
