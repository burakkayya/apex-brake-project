// Şehir'in tanıtım sahnesi: düzen (sahne.html'in araçlarıyla)
(async()=>{const C=await cat(W);for(const p of C.props)M[p.key]=p;arazi();const su=deniz();
 // --- sokaklar
 const AV=[[46,15],[-2,9],[-46,9],[-92,9]],ST=[-164,-108,-52,4,60,116,170];
 for(const[v,w]of AV){const[a,b]=yer(v);sokak([[a,v],[b,v]],w,v===46?0:1)}
 for(const u of ST){const a=u<-140||u>150?-92:-136;sokak([[u,a],[u,46]],8.4)}
 // --- yapı adaları
 const LOW=['walkup_bay','villa_white','rowhouse_cream','shops_a','residence','cafe','loft','hotel','rowhouse_blue','walkup_corner','shops_b','bank','villa_white','rowhouse_red','diner','cinema','walkup_escape','townhall','firestation'],ESKI=['walkup_corner','rowhouse_red','cafe','walkup_bay','villa_white','rowhouse_blue','loft','shops_a','hotel','walkup_escape','rowhouse_cream','shops_b','cinema','residence','bank','firestation','diner','townhall'];let li=0;
 const AG=['tree_round','tree_tall','tree_wide','tree_cypress','tree_round','tree_wide','tree_blossom','tree_tall'],PL=['palm_tall','palm_pair'];
 const sira=async(u0,u1,v,yon)=>{let u=u0,g=0;while(u<u1-6&&g++<14){const k=LOW[li++%LOW.length];if(!M[k])continue;const w=M[k].size[0],d=M[k].size[2];if(u+w>u1)continue;await pu(k,u+w/2,v-yon*d/2,yon>0?0:PI,GY+.2);u+=w+rnd(.4,2.2)}};
 const zem=(u0,u1,v0,v1,c,h=.18)=>{const P=[];for(let k=0;k<=8;k++){const[x,z]=bk(mix(u0,u1,k/8),(v0+v1)/2);P.push([x,GY,z])}serit(P,v1-v0,h,c)};
 const park=async(u0,u1,v0,v1,n)=>{zem(u0,u1,v0,v1,0x54702f,.22);for(let i=0;i<n;i++)await pu(AG[i%8],rnd(u0+2,u1-2),rnd(v0+2,v1-2),rnd(0,6),GY+.15,rnd(1,1.7));for(let i=0;i<n;i++)await pu(['bush_round','bush_flower','hedge_box'][i%3],rnd(u0+1,u1-1),rnd(v0+1,v1-1),rnd(0,6),GY+.2,rnd(1,1.6))};
 for(let i=0;i<ST.length-1;i++){const u0=ST[i]+6.6,u1=ST[i+1]-6.6;
  for(const[v0,v1,r]of[[4.8,36,0],[-39.4,-8.6,1]]){zem(u0-1.5,u1+1.5,v0-1.5,v1+1.5,0xb2ab9d);if((r===0&&i===3)||(r===1&&i===1)){await park(u0,u1,v0,v1,30);await pu(r?'sculpture':'fountain',(u0+u1)/2,(v0+v1)/2,0,GY+.2,1.6);continue}
   await sira(u0,u1,v1,1);await sira(u0,u1,v0,-1);zem(u0+2,u1-2,(v0+v1)/2-3,(v0+v1)/2+3,0x587434,.2);for(let q=0;q<9;q++)await pu(q%4?AG[(q+i)%8]:'palm_tall',mix(u0+1,u1-1,(q+.5)/9),(v0+v1)/2+rnd(-2.5,2.5),rnd(0,6),GY+.15,rnd(.9,1.35))}
  if(i<2){await park(u0,u1,-85.4,-52.6,i?20:26);await sira(u0,u1,-53,1);continue}
  zem(u0-1.5,u1+1.5,-87,-51,0xaaa497);zem(u0-1.5,u1+1.5,-134,-98,0xaaa497);for(const v of[-50,-88,-98])for(let q=0;q<5;q++)await pu(AG[(q+i)%8],mix(u0,u1,(q+.5)/5),v,rnd(0,6),GY+.1,rnd(1,1.4))}
 // --- gökdelenler (kent koordinatı)
 for(const[k,u,v,r,q]of[['tower_navy',34,-67,0,1],['tower_marina',88,-68,0,1],['office_mid',-34,-66,0,1],['tower_garden',142,-67,0,1],['tower_step',185,-68,0,1],['tower_twin',88,-114,0,1],['tower_needle',30,-114,0,1],['tower_blue',140,-114,0,1.12],['tower_slab',-24,-114,0,1],['tower_dark',172,-116,0,1],['tower_bronze',-80,-112,0,.9],['tower_glass',62,-66,0,.8],['office_grid',-68,-66,0,.9],['tower_stone',116,-66,0,.8]])await pu(k,u,v,r,GY+.1,q);
 // kentin yeşil kenarı: ağaçlık, villalar
 {const vl=[];for(const[u,v,r]of[[-200,-10,1.4],[-204,-34,1.6],[-190,-118,2.6],[-160,-122,2.9],[206,-10,-1.4],[-172,20,1.2],[196,18,-1.2]]){const[x,z,a]=bk(u,v);if(uz(x,z,KENT)>10){await put('villa_white',x,z,r+a,GY,.95);vl.push([x,z])}}
  let n=0;for(let i=0;i<4000&&n<330;i++){const x=rnd(-236,246),z=rnd(-178,60);if(uz(x,z,KENT)<2||IZG(x,z)||vl.some(q=>Math.hypot(q[0]-x,q[1]-z)<11))continue;if(fb2(x*.035,z*.035)<.40)continue;n++;await put(i%7==0?'bush_round':i%11==0?'palm_tall':AG[i%8],x,z,rnd(0,6),GY-.1,rnd(.9,1.6))}}
 // spor sahası, havuz, patikalar
 const alan=(u,v,w,d,c,l)=>{const[x,z,a]=bk(u,v);kutu(x,z,w+3,d+3,GY,.24,0x7d9a58,a);kutu(x,z,w,d,GY,.27,c,a);const L=(du,dv,ww,dd)=>{const cs=Math.cos(a),sn=Math.sin(a);kutu(x+du*cs+dv*sn,z-du*sn+dv*cs,ww,dd,GY,.29,l,a)};for(const e of[-1,1]){L(0,e*(d/2-.6),w-1,.2);L(e*(w/2-.6),0,.2,d-1)}L(0,0,.2,d-1);L(0,0,3,.2)};
 alan(-140,-62,22,13,0xb5533a,0xf2efe6);alan(-140,-78,22,13,0x3a6f8f,0xf2efe6);alan(-86,-76,20,12,0x4aa6b8,0xe9f3f4);
 // --- sokak ağaçları, araçlar
 for(const[v,w]of AV.slice(1)){const[a,b]=yer(v);for(let u=a+4;u<b-4;u+=8.5)for(const e of[-1,1])if(!ST.some(q=>Math.abs(q-u)<7))await pu(AG[Math.floor(rnd(0,7.9))],u+rnd(-1.5,1.5),v+e*(w/2+1.5),rnd(0,6),GY+.1,rnd(.7,1.05))}
 for(const u of ST)for(let v=-34;v<36;v+=9)for(const e of[-1,1])if(!AV.some(a=>Math.abs(a[0]-v)<9))await pu(AG[Math.floor(rnd(0,7.9))],u+e*5.8,v+rnd(-1,1),rnd(0,6),GY+.1,rnd(.7,1));
 const TS=['car_sedan','car_hatch','car_suv','van','pickup','bus','box_truck'];
 for(const[v,w]of AV){const[a,b]=yer(v);for(let u=a+8;u<b-8;u+=rnd(9,22))await pu(TS[Math.floor(rnd(0,6.9))],u,v+(rnd()<.5?1:-1)*(w>12?rnd()<.5?2.2:5.2:2.2),rnd()<.5?H2:-H2,GY+.24)}
 for(const u of ST)for(let v=-80;v<34;v+=rnd(12,28))await pu(TS[Math.floor(rnd(0,4.9))],u+2.1,v,PI,GY+.24);
 for(let u=-146;u<172;u+=9.5){await pu('palm_tall',u+rnd(-1,1),55.6,rnd(0,6),GY,rnd(1.1,1.5));if(!ST.some(q=>Math.abs(q-u)<9))await pu('palm_tall',u+4+rnd(-1,1),37.2,rnd(0,6),GY,rnd(1,1.3))}
 for(let u=-148;u<176;u+=8)await pu('promenade',u,60.5,0,GY-.1);{const P=yoluv([[-150,57.4],[176,57.4]]);serit(P,6,.12,0xd9cdb4)}
 // --- yükseltilmiş yol
 const HP=new T.CatmullRomCurve3([[760,9,-20],[520,10,-30],[330,11,-46],[240,12,-60],[196,12,-34],[150,12,-22],[60,12,-20],[-50,12,-22],[-130,12,-30],[-190,12,-52],[-218,12,-88],[-196,12,-124],[-140,12,-146],[-60,12,-158],[60,12,-162],[170,12,-152],[260,12,-130],[420,11,-140],[760,10,-190]].map(p=>V(...p)),false,'centripetal').getSpacedPoints(420).map(p=>[p.x,p.y,p.z]);
 serit(HP,17,.0,0xc2a577,0,-1.2);serit(HP,14.6,.08,0x6e6254);for(const e of[-1,1]){serit(HP,.7,1.15,0xd8bd8e,e*8.1,0);serit(HP,.22,.12,0xf1ede2,e*6.9);cizgi(HP.map((p,i)=>{const q=HP[Math.min(i+1,HP.length-1)],o=HP[Math.max(i-1,0)],l=Math.hypot(q[0]-o[0],q[2]-o[2]);return[p[0]+(q[2]-o[2])/l*e*3.6,p[1],p[2]-(q[0]-o[0])/l*e*3.6]}),7,3,.25,.1,0xf4f2ea)}serit(HP,.8,.7,0xd8bd8e,0,0);serit(HP,7,-1.15,0xa08a68,0,-2.6);
 HP.forEach((p,i)=>{if(i%7||i>416)return;const q=HP[i+1],h=Math.atan2(q[0]-p[0],q[2]-p[2]);kutu(p[0],p[2],2.2,2.8,-6,p[1]+4,0xb59d78,h);kutu(p[0],p[2],9,2.2,p[1]-3,1.2,0xb59d78,h)});
 for(let i=6;i<414;i+=3+Math.floor(rnd(0,7))){const p=HP[i],q=HP[i+1],h=Math.atan2(q[0]-p[0],q[2]-p[2]),s=rnd()<.5?1:-1;await put(TS[Math.floor(rnd(0,6.9))],p[0]+Math.cos(h)*(i%2?1.9:5.3)*s,p[2]-Math.sin(h)*(i%2?1.9:5.3)*s,h+(s>0?PI:0),p[1]+.08)}
 // --- kumsal
 for(const[u,l]of[[-104,34],[-40,46],[24,56],[86,36]]){const P=[];for(let i=0;i<=12;i++){const[x,z]=bk(u+Math.sin(i*.4)*2,60+l*i/12);P.push([x,yuk(x,z)[0]+.05,z])}serit(P,3.4,.16,0xb08a5c,0,-.4)}
 const dolu=[],yz=(x,z)=>yuk(x,z),bos=(x,z,r,a=5,b=60)=>{const[h,d,t,e]=yz(x,z);if(d<a||d>b||e>-3||t||dolu.some(q=>Math.hypot(q[0]-x,q[1]-z)<q[2]+r))return null;dolu.push([x,z,r]);return h};
 for(const[k,x,z,r,q]of[['beach_bar',-30,88,.1,1.3],['lifeguard',30,128,0,1.2],['lifeguard',-70,98,-.1,1.2],['volley',2,106,.3,1.2],['beach_hut',-54,84,.05,1.2],['surf_rack',56,98,.2,1.2],['kayaks',40,138,.5,1.2],['shower',-12,92,0,1]]){const h=bos(x,z,5,2);if(h!==null)await put(k,x,z,r,h,q)}
 for(let i=0;i<44;i++){const x=rnd(-170,130),z=rnd(66,150),h=bos(x,z,4,7);if(h!==null)for(let k=0;k<1+i%3;k++)await put(k%2?'palm_pair':'palm_tall',x+k*3.4,z+rnd(-2,2),rnd(0,6),h-.1,rnd(1.2,1.8))}
 for(let i=0;i<240;i++){const x=rnd(-160,130),z=rnd(66,155),k=['beach_set','beach_towels','beach_set','beach_row','beach_towels'][i%5],h=bos(x,z,k==='beach_row'?5:2.4,4,34);if(h!==null)await put(k,x,z,rnd(-.8,.8),h,1)}
 for(let i=0;i<60;i++){const x=rnd(-200,130),z=rnd(50,150),h=bos(x,z,1.5,9,60);if(h!==null)await put(['rock_group','bush_round','grass_tuft','rock_big'][i%4],x,z,rnd(0,6),h-.1,rnd(.8,1.5))}
 for(const[x,z,q]of[[128,122,1.4],[214,128,1.7],[222,84,1.4],[-232,30,1.8],[-206,56,1.3],[258,-20,1.7],[262,-70,1.6],[150,146,1.3],[172,150,2.6],[134,128,2.0]])await put('sea_rocks',x,z,rnd(0,6),-.3,q);
 // --- fener, iskele, marina, tekneler
 {const h=yuk(182,104)[0];await put('lighthouse',182,104,.4,h-1.2,1.35);for(let i=0;i<9;i++){const a=rnd(0,6.3),x=172+Math.cos(a)*rnd(8,24),z=100+Math.sin(a)*rnd(6,20),q=yuk(x,z)[0];if(q>4)await put(['bush_round','tree_leaning','rock_group','palm_tall'][i%4],x,z,a,q-.2,rnd(.9,1.3))}}
 const ax=-.50,ox=-150,oz=82;for(let i=0;i<4;i++)await put('pier_deck',ox+Math.sin(ax)*(2+i*13),oz+Math.cos(ax)*(2+i*13),ax-H2,1.0,1.1);const ex=ox+Math.sin(ax)*60,ez=oz+Math.cos(ax)*60;await put('pier_pavilion',ex,ez,ax-H2,1.0,1.35);kutu(ex-25,ez-14,32,26,3.0,.5,0x9c6f42,ax);for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)kutu(ex-25+i*11,ez-14+j*9,.8,.8,-6,9,0x6e4a2a);await put('ferris',ex-25,ez-14,.45,3.5,1.3);
 for(let i=0;i<4;i++){const x=262,z=-104+i*20;await put('dock',x,z,0,.4,1.4);for(const s of[-1,1])await put(['yacht','sailboat','speedboat'][(i+(s>0))%3],x+s*2,z+s*6,s>0?0:PI,0,1.1)}
 for(const[k,x,z,r,q]of[['sailboat',-196,196,.5,1.9],['sailboat',146,196,.7,1.9],['speedboat',250,170,1,1.6],['sailboat',-60,236,.9,1.8],['yacht',92,200,.35,1.3],['sailboat',280,96,2.6,1.7],['sailboat',330,40,.8,1.5],['speedboat',10,214,-.3,1.6],['yacht',-360,60,-.5,1.3],['sailboat',-420,-60,.3,1.5],['speedboat',350,130,2.4,1.6],['sailboat',430,-90,.6,1.6],['yacht',-300,-150,.2,1.3]])await put(k,x,z,r,-.05,q);
 for(let i=0;i<13;i++)await put('buoy',-100+i*16,178+6*Math.sin(i*.7),0,-.1,.9);
 // --- kamera, hava
 cam.position.set(+Q.get('cx')||112,+Q.get('cy')||226,+Q.get('cz')||520);cam.lookAt(+Q.get('tx')||2,+Q.get('ty')||20,+Q.get('tz')||8);cam.updateMatrixWorld(true);
 const ekr=(kx,ky,d)=>V(kx,ky,.5).unproject(cam).sub(cam.position).normalize().multiplyScalar(d).add(cam.position);
 if(!Q.get('sade')){let p=ekr(-.86,.24,330);await put('helicopter_blue',p.x,p.z,1.0,p.y,2.1,.15);p=ekr(.84,.44,300);await put('helicopter',p.x,p.z,-2.2,p.y,2.1,.15);p=ekr(-.30,.70,225);await put('bannerplane',p.x,p.z,PI+.62,p.y,3.1,-.22,.16)}
 if(!Q.get('sade'))for(const[k,x,y,d,q,r]of[['cloud_l2',-1.0,-.97,300,7.5,.2],['cloud_m1',-.60,-1.04,290,7,-.2],['cloud_l1',1.0,-1.02,310,7.5,-.3],['cloud_m3',.98,-.62,360,6.5,.2],['cloud_l3',-.93,.30,760,12,.3],['cloud_m2',-.70,.52,820,12,-.2],['cloud_l1',.98,.16,760,10,.2],['cloud_l2',.72,.70,900,11,-.1],['cloud_s3',.36,.86,800,15,0],['cloud_s1',-.52,.88,760,14,.2],['cloud_m1',-.98,.80,800,13,.1]]){const p=ekr(x,y,d);await put(k,p.x,p.z,r+.2,p.y,q)}
 const dg=renkli(DP,DC);YER.push(dg);const n=await birlestir();
 const sky=new T.Mesh(new T.SphereGeometry(3500,32,24),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{f:{value:S.fog.color}},vertexShader:'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 p;uniform vec3 f;'+gokGL+sisGL()+'void main(){vec3 d=normalize(p);gl_FragColor=vec4(sisR(mix(f,vec3(.42,.65,.82),smoothstep(0.,.32,d.y))),1.);}'}));sky.position.copy(cam.position);S.add(sky);
 const B=new Birikim(R,S,{N:+Q.get('n')||96,ges:GUN,gs:3.1,gr:[1,.84,.62],doy:1.26,kont:1.7,mercek:+(Q.get('mr')||.7),odak:480,poz:+(Q.get('poz2')||.80),merkez:V(0,10,-20),yari:330,yer:[...YER],ayna:{y:0,mat:su,u:SU}});
 await B.ciz(cam);await new Promise(r=>R.domElement.toBlob(b=>post((Q.get('ad')||'sahne')+'_'+W+'.jpg',b).then(r),'image/jpeg',.94));done('ok '+n+' üçgen eksik:'+[...eksik])})();
