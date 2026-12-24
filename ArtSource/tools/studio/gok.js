// Bölümün göğü ve ışığı (yeni tarz). birikim.js'ten önce yüklenir. Renkler doğrusal ışımadır.
// az: güneşin en uzun düzlüğe göre yönü (derece, + sol), el: yüksekliği, gs/gr güneş şiddeti ve rengi, gk gök ışığı, kap bulut kaplaması,
// hero: düzlüklerin ucundaki manzaralar, doga: uzaktaki doğa olayı. Unity karşılığı: bölüm başına gökyüzü dokusu + tek yönlü ışık + sis rengi.
const GOKLER={sehir:[
 {ad:'Gün doğumu',az:-15,el:9,gs:5.6,gr:[1,.54,.24],gk:1.75,poz:.80,tepe:[.045,.17,.50],orta:[.30,.30,.56],ufuk:[1.45,.62,.24],hale:[1.7,.60,.18],fog:[.70,.36,.26],kap:.50,bl:[2.5,1.10,.55],bg:[.26,.24,.44],hero:['gemi_yolcu','kaya_kule','dag_sirt'],doga:'marti'},
 {ad:'Berrak sabah',az:-145,el:36,gs:5.0,gr:[1,.88,.68],gk:2.01,poz:0.76,tepe:[0.030,0.167,0.441],orta:[.10,.34,.80],ufuk:[.46,.72,.96],hale:[.5,.42,.28],fog:[.17,.38,.66],kap:.50,bl:[2.5,2.3,2.05],bg:[.42,.56,.80],hero:['balon','dag_zirve','dag_sirt'],doga:'yaprak'},
 {ad:'Öğleden sonra',az:-125,el:32,gs:5.1,gr:[1,.84,.58],gk:1.96,poz:0.76,tepe:[0.027,0.189,0.462],orta:[.09,.36,.78],ufuk:[.52,.74,.90],hale:[.6,.44,.24],fog:[.20,.41,.64],kap:.44,bl:[2.6,2.25,1.85],bg:[.42,.54,.74],hero:['kopru_askili','dag_masa','gemi_yolcu'],doga:'marti'},
 {ad:'Dev bulutlar',az:-140,el:42,gs:5.0,gr:[1,.90,.72],gk:2.01,poz:0.74,tepe:[0.024,0.145,0.420],orta:[.08,.32,.80],ufuk:[.44,.70,.96],hale:[.5,.42,.30],fog:[.18,.40,.70],kap:.53,bl:[2.7,2.5,2.25],bg:[.36,.48,.72],hero:['fener','dag_sirt','deniz_kemeri'],doga:'marti',bulut:[13,15,26]},
 {ad:'Yamaç gölgesi',az:-105,el:24,gs:5.2,gr:[1,.76,.46],gk:1.93,poz:0.77,tepe:[0.027,0.174,0.420],orta:[.11,.36,.72],ufuk:[.70,.74,.74],hale:[.9,.55,.24],fog:[.34,.44,.60],kap:.42,bl:[2.6,2.0,1.4],bg:[.40,.46,.64],hero:['dag_zirve','dag_masa','balon'],doga:'balon'},
 {ad:'Yağmur sonrası',az:-139,el:26,gs:5.2,gr:[1,.82,.54],gk:3.0,poz:0.77,tepe:[0.033,0.145,0.315],orta:[.10,.26,.50],ufuk:[.42,.58,.70],hale:[.6,.42,.22],fog:[.32,.46,.58],kap:.58,bl:[2.3,1.95,1.5],bg:[.20,.27,.40],hero:['kopru_askili','dag_masa','fener'],doga:'gokkusagi',far:.5,bulut:[10,14,22]},
 {ad:'Gün batımı',az:-14,el:7,gs:4.8,gr:[1,.46,.20],gk:2.43,poz:0.77,tepe:[0.090,0.189,0.399],orta:[.50,.26,.44],ufuk:[1.65,.60,.20],hale:[1.9,.58,.14],fog:[1.0,.46,.27],kap:.50,bl:[2.5,.95,.42],bg:[.30,.20,.38],hero:['gemi_yolcu','kopru_askili','dag_sirt'],doga:'marti'},
 {ad:'Uzakta fırtına',az:-138,el:26,gs:5.2,gr:[1,.80,.52],gk:1.75,poz:0.79,tepe:[0.042,0.109,0.189],orta:[.09,.18,.32],ufuk:[.40,.50,.55],hale:[.4,.3,.18],fog:[.24,.33,.40],kap:.72,bl:[1.25,1.10,.92],bg:[.085,.12,.19],hero:['fener','deniz_kemeri','dag_zirve'],doga:'simsek',far:.8,bulut:[17,22,14]},
 {ad:'Altın saat',az:-150,el:17,gs:5.4,gr:[1,.68,.36],gk:1.96,poz:0.79,tepe:[0.030,0.174,0.389],orta:[.12,.34,.62],ufuk:[.86,.72,.58],hale:[1.0,.55,.22],fog:[.58,.56,.56],kap:.46,bl:[2.7,1.75,1.0],bg:[.36,.38,.56],hero:['kopru_askili','dag_sirt','balon'],doga:'balon'},
 {ad:'Alacakaranlık',az:-16,el:5,gs:2.6,gr:[1,.42,.26],gk:2.36,poz:0.88,tepe:[0.027,0.043,0.137],orta:[.16,.11,.30],ufuk:[.95,.34,.26],hale:[1.0,.30,.14],fog:[.44,.22,.29],kap:.44,bl:[1.35,.48,.38],bg:[.12,.10,.22],hero:['kopru_askili','gemi_yolcu','dag_sirt'],doga:'yildiz',cam:1.5}]};
window.GB=GOKLER[W]&&GOKLER[W][(+Q.get('gok')||+Q.get('bolum')||10)-1]||null;
if(GB){window.GOKB={tepe:(m=>{const g=m[0]*.25+m[1]*.6+m[2]*.15;return m.map(v=>v*.62+g*.38+.03)})(GB.tepe.map((v,i)=>v*.4+GB.orta[i]*.6)),ufuk:GB.ufuk,gunes:GB.hale,k:1};Object.assign(L,{road:0x474b55,far:.00105,edge:0xe9e4d6})}
// gök dokusu: x yön, y = karekök(yükseklik). Bir kez hesaplanır. Bulutlar ayrı köşeli modellerdir (manzara.js bulutKur); hacim:1 verilirse eski yumuşak bulut çizilir.
const gokUV=`vec2 gUV(vec3 d){return vec2(atan(d.x,d.z)*.15915494+.5,sqrt(max(0.,asin(clamp(d.y,-1.,1.)))*.63661977));}`;
async function gokDokusu(R){const w=+Q.get('gokw')||3072,h=w/3|0,rt=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter,wrapS:T.RepeatWrapping}),v=a=>`vec3(${a.map(x=>x.toFixed(4))})`,g=GB;
 const m=ekM({s:{value:SUN.clone()}},`uniform vec3 s;
 float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
 const float RP=9e4,A0=1250.,A1=2900.;
 float yuk(vec3 p){return length(p+vec3(0.,RP,0.))-RP;}
 float yog(vec3 p,int inc){float h=(yuk(p)-A0)/(A1-A0);if(h<0.||h>1.)return 0.;vec3 q=vec3(p.xz*.00058,${((+Q.get('bolum')||1)*3.7).toFixed(1)}).xzy;float c=n3(q)*.58+n3(q*2.3+4.)*.42-.13*(1.-smoothstep(1800.,8500.,length(p.xz)));c=smoothstep(${(1-g.kap).toFixed(3)}-.10,${(1-g.kap).toFixed(3)}+.22,c);if(c<=0.)return 0.;
  float pr=smoothstep(0.,.06,h)*(1.-smoothstep(c*.45,c*.98+.02,h));vec3 r=p*.0027;float n=1.-abs(2.*n3(r)-1.);n=n*.52+(1.-abs(2.*n3(r*2.4+9.)-1.))*.28;if(inc>0)n+=n3(r*6.1+3.)*.13+n3(r*14.)*.07;else n+=.1;return clamp((c*pr*1.35-(1.-n)*.62)*2.6,0.,1.);}
 vec3 gok(vec3 d){float h=max(d.y,0.),mu=max(dot(d,s),0.);vec3 k=mix(${v(g.ufuk)},${v(g.orta)},1.-exp(-h*7.5));k=mix(k,${v(g.tepe)},1.-exp(-h*h*4.6-h*.9));
  vec3 ds=normalize(vec3(s.x,.02,s.z));float yn=max(dot(normalize(vec3(d.x,.0001,d.z)),ds),0.);k+=${v(g.hale)}*(.42*pow(mu,10.)+.9*pow(mu,70.)+.30*pow(yn,5.)*exp(-h*7.));k+=${v(g.gr)}*(smoothstep(.99972,.99990,mu)*26.+pow(mu,1800.)*5.);
  
  ${g.doga==='yildiz'?`{vec3 q=d*210.,i=floor(q),f=fract(q)-.5;float r=h3(i+7.);k+=step(.988,r)*smoothstep(.30,.0,length(f))*smoothstep(.12,.5,h)*vec3(.9,.95,1.1)*(r-.985)*90.;}`:''}return k;}
 void main(){float a=(u.x-.5)*6.2831853,e=u.y*u.y*1.5707963;vec3 d=vec3(sin(a)*cos(e),sin(e),cos(a)*cos(e)),k=gok(d);
  // yüksek tül bulut
  {vec2 q=d.xz/(d.y+.16);float c=n3(vec3(q*vec2(1.1,3.2)+n3(vec3(q*1.7,2.))*1.4,5.))*.6+n3(vec3(q*vec2(3.,9.),8.))*.4;k=mix(k,${v(g.bl)}*.62+k*.35,smoothstep(.60,.95,c)*.05*smoothstep(.05,.35,d.y));}
  ${g.hacim?`float b=d.y*RP,t0=-b+sqrt(b*b+2.*RP*A0+A0*A0),t1=-b+sqrt(b*b+2.*RP*A1+A1*A1);t1=min(t1,t0+8000.);
  if(t0<19000.){float N=110.,dt=(t1-t0)/N,t=t0+dt*h3(vec3(gl_FragCoord.xy,3.)),Tr=1.;vec3 S=vec3(0.);float mu=dot(d,s),ph=.72+.55*pow(max(mu,0.),5.)+1.6*pow(max(mu,0.),40.);float zz=0.,zw=0.;
   for(int i=0;i<110;i++){if(Tr<.02)break;vec3 p=d*t;float q=yog(p,1);if(q>.004){float l=0.;vec3 L=normalize(s+vec3(0.,.10,0.));for(int j=1;j<6;j++){float f=float(j);l+=yog(p+L*(f*f*17.+12.),0)*(34.*f);}float hh=clamp((yuk(p)-A0)/(A1-A0),0.,1.);
     float g1=exp(-l*.0125)+.26*exp(-l*.0028);float toz=1.-exp(-q*3.2);vec3 c=${v(g.bl)}*g1*ph*mix(.62,1.,toz)+${v(g.bg)}*(.55+1.15*hh);float al=1.-exp(-q*.0105*dt);S+=Tr*al*c;zz+=Tr*al*t;zw+=Tr*al;Tr*=1.-al;}t+=dt;}
   if(zw>0.){float z=zz/zw,hz=1.-exp(-pow(z/11500.,1.6));vec3 uz=mix(k,gok(normalize(vec3(d.x,.03,d.z))),.25);vec3 c=S+k*Tr;k=mix(c,mix(uz,k,Tr),hz);}}`:''}
  ${g.doga==='gokkusagi'?`{float a=degrees(acos(clamp(dot(d,-s),-1.,1.))),t=(a-39.6)/3.6,q=dot(k,vec3(.3,.6,.1));if(t>0.&&t<1.){vec3 c=clamp(vec3(1.5-abs(4.*t-3.4),1.5-abs(4.*t-2.1),1.5-abs(4.*t-.8)),0.,1.);k=mix(k,k*.55+c*(.55+q*.5),sin(t*3.1416)*.62*smoothstep(-.01,.04,d.y));}k*=1.+.14*smoothstep(40.,36.,a);}`:''}
  gl_FragColor=vec4(k,1.);}`);
 const tw=w/8,th=h/4,ac=R.autoClear;R.autoClear=false;rt.scissorTest=true;const gl=R.getContext(),px=new Uint8Array(4);for(let j=0;j<4;j++)for(let i=0;i<8;i++){rt.scissor.set(i*tw,j*th,tw,th);EK(R,m,rt);gl.finish();await new Promise(r=>setTimeout(r))}rt.scissorTest=false;R.autoClear=ac;R.setRenderTarget(null);return rt.texture}
