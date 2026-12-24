// Yeni tarz dünya adası: arkada dünyanın simge manzarası, ortada üç bina, önde yol ve oyuncunun arabası, en önde ağaçlar ve yol kenarı eşyaları.
// ADA[w] = [manzara, [üç bina], [ağaçlar], [önde duran eşyalar], su]
const ADA={
 pist:['donme_dolap',['pit_binasi','kontrol_kulesi','tribun_kivrik'],['mese','kavak','akcaagac'],['saat_kulesi','heykel_lastik','siralama_panosu']],
 kar:['dag_sivri',['ucgen_ev','kayak_oteli','kahve_evi'],['cam_karli','cam_mavi','cam_karli_ulu'],[]],
 col:['masa_dag',['kubbeli_ev','kervansaray','ruzgar_kuleli_ev'],['kaktus_dev','kaktus','yucca'],[]],
 orman:['selale_dev',['orman_evi','su_degirmeni','yangin_kulesi'],['cam_uzun','mese_guz','cam_mavi'],[]],
 sahil:['koy_kasabasi',['kiyi_evleri','sahil_oteli','dondurmaci'],['palmiye_orta','palmiye_ikiz','muz'],[],1],
 liman:['dev_vincler',['ambar_tugla','kontrol_kulesi','balik_hali'],[],[],1],
 dag:['yilan_yol',['yayla_evi','dag_sapeli','gecit_hani'],['ladin','karacam_altin','ladin_genis'],[]],
 volkan:['yanardag_dev',['bazalt_ev','yanardag_gozlemevi','lav_garaji'],['volkan_cami','kor_agaci','yanik_agac'],[]],
 otoyol:['kablolu_viyaduk',['akaryakit','trafik_merkezi','dinlenme_tesisi'],['cinar_oto','akca_sari_oto','akca_kizil_oto'],[]],
 kanyon:['tren_koprusu',['istasyon','tren_su_kulesi','kanyon_oteli'],['ardic_k','kavak_sari_k','cam_k'],[]],
 sanayi:['silo_sehri',['fabrika','celikhane','rafineri'],['cinar_s','sari_agac_s','pas_agac_s'],[]],
 metropol:['deko_siluet',['merkez_gar','merdivenli_blok','tiyatro_m'],['cinar_m','kiraz_m','gingko_m'],[]],
 maden:['kristal_zirve',['kuyu_kulesi','kirici','madenci_dukkani'],['cam_md','yesil_agac_md','hus_md'],[]],
 yeralti:['kristal_katedral',['mantar_evleri','maden_asansoru','kaya_kapisi'],['dikit_obek','isik_agaci_turkuaz','kaya_sutunu'],[]],
 neon:['neon_silueti',['eriste_evi','kapsul_otel','oyun_salonu'],['kiraz_neon','palmiye_neon','mor_agac_n'],[]],
 uzay:['halkali_gezegen',['yasam_kubbesi','inis_kulesi','silindir_us'],['turkuaz_agac','mor_kure_agac','mercan_agac'],[]]};
async function adaDunya(R,S,cam){const C=await cat(W),D=DN[W],[hero,ev,ag,es,su]=ADA[W],G=new T.Group(),K=k=>C.props.find(p=>p.key===k),V2=(...a)=>new T.Vector2(...a),eksik=[];
 const mt=(c,r=1)=>new T.MeshStandardMaterial({color:lin(c),roughness:r,flatShading:true}),ekle=m=>{m.castShadow=m.receiveShadow=true;G.add(m);return m},kutu=(x,y,z,w,h,d,c)=>{const m=ekle(new T.Mesh(new T.BoxGeometry(w,h,d),mt(c)));m.position.set(x,y-h/2,z)};
 const sekiz=(w,z0,z1,k,y0,h,c)=>{const s=new T.Shape([[-w+k,-z1],[w-k,-z1],[w,-z1+k],[w,-z0-k*.3],[w-k*.3,-z0],[-w+k*.3,-z0],[-w,-z0-k*.3],[-w,-z1+k]].map(p=>V2(...p))),g=new T.ExtrudeGeometry(s,{depth:h,bevelEnabled:false});g.rotateX(-Math.PI/2);ekle(new T.Mesh(g,mt(c))).position.y=y0-h};
 const koy=(q,o)=>{const c=lin(q);return'#'+c.clone().multiplyScalar(o).convertLinearToSRGB().getHexString()},kn=su?10.6:25;
 sekiz(21,-25,kn,su?.4:3,0,1.5,L.land);const lc=lin(L.land2||L.land),ot=lc.g>lc.r*1.15&&lc.g>lc.b*1.3;sekiz(21,-25,25,3,-1.5,1.6,ot?0x8d7a66:koy(L.land2||L.land,.62));sekiz(19.4,-23.4,23.2,3,-3.1,1.8,ot?0x6d5d4e:koy(L.land2||L.land,.34));
 if(su){const d=denizYuzu(-20.9,20.9,10.4,24.8,2.2,-1.06,()=>true),dp=d.geometry.attributes.position;for(let i=0;i<dp.count;i++)dp.setZ(i,Math.min(dp.getZ(i),42.9-Math.abs(dp.getX(i))));d.geometry.computeVertexNormals();G.add(d)}
 for(let i=0;i<14;i++){const x=rnd(-17,17),z=su?rnd(-8,-1):i%3?rnd(11,21):rnd(-8,-1),r=rnd(1.6,3.4),n=6,m=new T.Mesh(new T.CylinderGeometry(r,r,.05,n),mt(i%2?L.land2:koy(L.land,1.16)));m.position.set(x,.02+i*.001,z);m.rotation.y=i;m.receiveShadow=true;G.add(m)}
 kutu(0,.07,4.5,41.7,.1,10,0xf1ede2);kutu(0,.11,4.5,41.8,.1,8.6,L.road);for(let i=-4;i<5;i++)kutu(i*4.6,.14,4.5,2.2,.06,.28,0xffffff);
 const at_=async(k,x,z,r,sn,y=0)=>{const p=typeof k==='string'?K(k):k;if(!p){eksik.push(k);return null}const g=await prop(W,p),q=typeof sn==='number'?sn:Math.min(sn[0]/p.size[0],sn[1]/p.size[1],(sn[2]||1e9)/p.size[2]);g.position.set(x,y,z);g.rotation.y=r;g.scale.setScalar(q);G.add(g);return g};
 const h=K(hero),hr=((D.ufuk.T[hero]||[])[3]??Math.PI)-Math.PI,sc=Math.min(40.6/h.size[0],17/h.size[2],26/h.size[1]);await at_(hero,0,-16.2,hr,sc,.02);
 for(let i=0;i<ev.length;i++)await at_(ev[i],[-13.6,0,13.4][i],-4.4,0,[11.6,11.5,8.6],.02);
 const cins=c=>C.props.filter(p=>p.cat===c&&!p.key.startsWith('cloud')),ta=cins('taşıt'),so=cins('sokak').filter(p=>p.size[0]<7&&p.size[1]>1.6&&p.size[1]<9&&p.size[2]<6&&!/viraj|levha|bariyer|duvar/.test(p.key));
 const AG=ag.length?ag:D.yer.agac.slice(0,3),EG=es.length?es:(D.yer.buyuk||[]).map(K).filter(p=>p&&p.size[0]<11&&p.size[2]<9&&p.size[1]<12).slice(0,3);
 if(!su){const Y=[[-17.4,13.4],[-13.6,21],[-4.4,22],[7.6,20.8],[17.2,13.6],[13.4,20]];for(let i=0;i<Y.length;i++)await at_(AG[i%AG.length],Y[i][0],Y[i][1],i*1.3,[5.6,7.2+i%3*.8]);
  for(let i=0;i<EG.length;i++)await at_(EG[i],[-9.6,3.4,11.4][i],[17.6,17.4,15.4][i],0,[6.4,5.2,5]);for(let i=0;i<4;i++)if(so[i*3])await at_(so[i*3],[-15.4,3.6,8.2,16][i],[11.4,11.1,11.2,10.9][i],0,[2.6,3.6,2.6])}
 else{for(let i=0;i<4;i++)await at_(AG[i%AG.length],[-18,-6.6,6.8,18][i],-.6,i*1.3,[4.6,7]);const dz=cins('taşıt').concat(cins('sahil'),cins('doğa'),cins('sokak')).filter(p=>/yelkenli$|yelkenli_mavi|surat_teknesi|motoryat|romorkor|balikci|feribot|kilavuz/.test(p.key));for(let i=0;i<Math.min(4,dz.length);i++)await at_(dz[i],[-13,-2.4,8.6,15.4][i],[17,20,16.4,21.4][i],[.5,1.9,.3,1.6][i],[8,8,9],-1.0);window.DZ_=dz.map(p=>p.key)}
 const pk=ta.filter(p=>p.size[2]<6.6&&p.size[0]<3&&p.size[1]>1.1)[1];if(pk)await at_(pk,11.6,2.4,-Math.PI/2,1.1,.11);
 const o=await car(W,C.cars[0]);o.g.position.set(-4.4,.12,6.6);o.g.rotation.y=Math.PI/2;o.g.scale.setScalar(1.35);G.add(o.g);G.rotation.y=-.5;G.scale.setScalar(.46);G.position.y=-3;S.add(G);
 cam.position.set(6.4,28.6,61.5);cam.lookAt(0,1.2,0);Object.assign(BRK,{doy:1.14,kont:1.10,N:96,sabit:V(),yari:27,ges:V(-.62,.70,.52).normalize(),saydam:1,sm:2048,smg:4096,poz:.84});S.environment=yansimaHaritasi(R,BRK.ges,0x6b7f7c);await cizimB(R,S,cam);
 await new Promise(r=>R.domElement.toBlob(b=>post('island_'+W+'.png',b).then(r),'image/png'));done(eksik.length?'eksik '+eksik.join(' '):'ok')}
