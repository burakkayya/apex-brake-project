// Yeni tarz dünyaların ayarı (Şehir dışında): L ışık/zemin, gok on bölümün göğü, ufuk manzara ölçüleri, yer yerleşim. dunya.js'ten sonra, gok.js'ten önce yüklenir.
// gok tabanları Şehir'in on göğüdür (dogum berrak ogle devbulut yamac yagmur batim firtina altin alaca) + aşağıdakiler; her bölüm tabanı kendine göre değiştirir.
// kuzey: kuzey ışığı gücü; tipi: yoğun kar ya da kum
const TABAN={gece:{az:-34,el:33,gs:1.25,gr:[.60,.74,1],gk:1.9,poz:.98,tepe:[.007,.015,.050],orta:[.020,.042,.115],ufuk:[.085,.120,.230],hale:[.07,.09,.14],fog:[.050,.075,.145],kap:.4,bl:[.30,.37,.54],bg:[.035,.050,.105],doga:'yildiz',cam:1.5,gece:1,far:1}};
const SIRA=['dogum','berrak','ogle','devbulut','yamac','yagmur','batim','firtina','altin','alaca'];
// g(taban, ad, hero, ek)
const gokler=(G,l)=>l.map(([t,ad,hero,ek])=>({...(TABAN[t]||G[SIRA.indexOf(t)]),ad,hero:hero.split(' '),...(TABAN[t]?{}:{doga:'yok'}),...ek}));
// ufuk.T: ad:[uzaklık, ölçek, yarıçap, dönüş, yükseklik]; dag: çevre dağları; gokte: [ad, uzaklık, yükseklik, ölçek, hız, yan]
// yer.yapi: yola bakan sıra {l, on (yol kenarından cephe), ara [en az, en çok], olas}; arka: geri sıra; agac: yol ağaçları; kucuk/tasit: olasılık; tak: [pist oranı, ad]
const DN={
pist:{L:{ova:-2.6,duz:15,amp:1.5,land:0x5f8a34,land2:0x4c7629,liq:{c:[0x2f78a8,0x58a4cc,0xe8f7ff],y:-9},dust:0xb8b4a8,fon:{mese:[90,.9,1.35],koru:[44,.9,1.25],cam_obek:[34,.9,1.4],kavak:[46,.9,1.3]},uzak:{koru:[150,1,1.7],cam_obek:[90,1.1,2],kavak_sirasi:[50,1,1.5]}},
 gok:G=>gokler(G,[
  ['dogum','Çiy üstünde gün doğumu','ruzgar_gulleri kasaba tepe_orman',{doga:'marti'}],
  ['devbulut','Dev bulutlar','karsi_tribun donme_dolap dag_uzak',{doga:'zeplin'}],
  ['berrak','Berrak sabah','gozlem_kulesi dag_uzak kasaba',{doga:'marti'}],
  ['ogle','Öğle güneşi','ruzgar_gulleri gol_uzak donme_dolap',{doga:'ucak'}],
  ['altin','Altın saat','kasaba dag_uzak ruzgar_gulleri',{doga:'marti'}],
  ['gece','Yıldızlı gece','donme_dolap karsi_tribun gozlem_kulesi',{}],
  ['yagmur','Yağmur sonrası','karsi_tribun dag_uzak kasaba',{doga:'gokkusagi',islak:1}],
  ['firtina','Uzakta fırtına','gozlem_kulesi ruzgar_gulleri dag_uzak',{doga:'simsek'}],
  ['batim','Gün batımı','donme_dolap kasaba karsi_tribun',{doga:'zeplin'}],
  ['alaca','Alacakaranlık finali','donme_dolap karsi_tribun gozlem_kulesi',{doga:'yildiz',lamba:1}]]),
 ufuk:{sirali:0,T:{ruzgar_gulleri:[330,1,100,0],kasaba:[260,1.15,95,0],tepe_orman:[620,1.2,240,0],tepe_yesil:[520,1.2,300,0],dag_uzak:[900,1.35,330,0],karsi_tribun:[190,.9,92,Math.PI],donme_dolap:[235,1.1,40,.35],gozlem_kulesi:[210,1,20,0],gol_uzak:[240,1,115,0]},dag:['tepe_yesil','tepe_orman','tepe_yesil','dag_uzak','tepe_orman'],gokte:{zeplin:['zeplin',290,84,1.25,4,-60],ucak:['ucak_gosteri',260,66,1.7,16,50]}},
 yer:{bicim:[0x6d9a3c,0x5b8831,12],yapi:{l:['tribun_ana','pit_binasi','tribun_kivrik','basin_merkezi','misafir_evi','tribun_cim','tribun_ana','teknik_kontrol','muze','kafe_pist','hangar','tribun_cim','kart_salonu','atolye','saglik_merkezi','yakit_deposu','sampiyon_aniti'],on:8.5,ara:[5,16],olas:.86},arka:{l:['pist_oteli','kontrol_kulesi','hangar','bilet_kapisi','misafir_evi','kart_salonu'],d:[38,62],her:30,olas:.6},
  agac:['mese','ihlamur','kayin','hus','kavak','akcaagac','altin_agac','cam_buyuk'],dikey:['hoparlor','lighttower','cam_genc','hoparlor'],kucukYok:['saat_kulesi','sema_isigi','sise_tak','dev_ekran','reklam_kulesi','heykel_lastik','heykel_ruzgar'],buyuk:['saat_kulesi','dev_ekran','reklam_kulesi','heykel_lastik','heykel_ruzgar','siralama_panosu','cim_tepe','gol','cicek_yatak','koru','cam_obek','mola_cadiri'],kucuk:.55,tasit:.30,tak:[[.06,'startgate'],[.47,'sise_tak'],[.80,'sema_isigi']],cit:'catchfence'}},
kar:{L:{ova:-2.6,ovaAmp:1.6,duz:14,amp:2.2,land:0xe9f1f6,land2:0xc3d5e3,road:0x5a6470,liq:{c:[0x6fb6da,0xa6d8ee,0xe9f6fb],y:-9},dust:0xf0f6fa,fon:{cam_karli:[120,.9,1.4],cam_karli_obek:[60,.9,1.3],cam_karli_ulu:[40,.8,1.15],kaya_karli:[30,1,2],kar_tepe:[24,.9,1.6]},uzak:{cam_karli_obek:[190,1,1.8],cam_karli_ulu:[90,1,1.7],cam_karli_sira:[60,1,1.5]}},
 gok:G=>gokler(G,[
  ['dogum','Karda gün doğumu','kayak_kasabasi dag_sivri yamac_cam',{doga:'balon_kis'}],
  ['berrak','Ayaz sabahı','dag_sivri teleferik_hat kayak_kasabasi',{poz:.66,gs:4.4}],
  ['ogle','Güneşli zirve','teleferik_hat gozlemevi_tepe dag_sivri',{doga:'balon_kis',poz:.62,gs:4.2}],
  ['devbulut','Dev bulutlar','buz_kemeri_dev dag_sivri buzul',{poz:.64,gs:4.4}],
  ['altin','Altın buz','buzul selale_dev buz_kemeri_dev',{}],
  ['gece','Kuzey ışıkları','dag_sivri kayak_kasabasi gozlemevi_tepe',{kuzey:1.15}],
  ['yamac','Zirve gölgesi','selale_dev gozlemevi_tepe teleferik_hat',{doga:'balon_kis'}],
  ['firtina','Tipi','gozlemevi_tepe dag_sivri buz_kemeri_dev',{doga:'yok',tepe:[.22,.28,.35],orta:[.34,.41,.49],ufuk:[.50,.58,.66],fog:[.46,.54,.62],bl:[.95,1.0,1.08],bg:[.30,.36,.44],gs:3.2,far:3.4,tipi:1}],
  ['batim','Buzulda gün batımı','buzul dag_sivri selale_dev',{}],
  ['alaca','Alacakaranlık inişi','kayak_kasabasi gozlemevi_tepe teleferik_hat',{doga:'yildiz',lamba:1,kuzey:.55}]]),
 ufuk:{T:{kayak_kasabasi:[250,1.1,100,0],dag_sivri:[620,1.25,200,0],teleferik_hat:[290,1,150,Math.PI+.12],gozlemevi_tepe:[260,1.1,90,Math.PI],buz_kemeri_dev:[230,1.15,74,0],buzul:[230,1.1,108,Math.PI],selale_dev:[250,1.1,98,Math.PI],yamac_cam:[560,1.2,240,0]},dag:['dag_karli','yamac_cam','dag_buzul','dag_karli','dag_sivri'],gokte:{balon_kis:['balon_kis',250,58,1.5,2,-44]}},
 yer:{bicim:[0xf4f9fc,0xdde9f1,12],temel:0x8d9299,yapi:{l:['dag_evi','kahve_evi','tribun_kar','kayak_kiralama','kulube','servis_garaji','ikiz_ev','etap_merkezi','ucgen_ev','teleferik_istasyon','kar_hangari','buz_sarayi','bicki_atolyesi','igloo_koyu','ambar','hava_istasyonu'],on:8.5,ara:[6,20],olas:.80},arka:{l:['kayak_oteli','can_kulesi','gozlemevi','dag_evi','ucgen_ev','ikiz_ev'],d:[38,62],her:34,olas:.55},
  agac:['cam_karli','cam_mavi','cam_karli_ulu','hus_kis','cam_karli','ciplak_agac','cam_ince','ciplak_ulu'],dikey:['lamp_dag','kar_diregi','lamp_dag','lighttower'],kucukYok:['start_kis','buz_tak','telesiyej','ahsap_kopru','cesme_buz','saat_kar','tur_kabini','heykel_araba','heykel_kartal','heykel_kupa','cig_agi'],buyuk:['telesiyej','ahsap_kopru','cesme_buz','saat_kar','tur_kabini','heykel_araba','heykel_kartal','heykel_kupa','cig_agi','kar_tepe','koru_kis','gol_donmus','buz_kaya','selale_buz','kaya_karli_dev','cam_karli_obek','buz_kristal'],kucuk:.55,tasit:.30,tak:[[.06,'startgate'],[.47,'start_kis'],[.80,'buz_tak']],cit:'catchfence'}},
col:{L:{ova:-2.6,ovaAmp:2.6,duz:14,amp:2.6,land:0xe2b06a,land2:0xc98f4c,road:0x6a625c,liq:{c:[0xd8984f,0xe9b26c,0xffd9a0],y:-9},dust:0xe6c08a,fon:{kaktus_dev:[60,.9,1.3],kaktus:[80,.9,1.3],cali_col:[120,1,1.7],yucca:[40,.9,1.3],kaya_col:[60,1,2.2],kumul:[26,.9,1.6],kaya_katman:[20,1,1.9]},uzak:{kaktus_dev:[90,1.1,1.9],koru_kaktus:[60,1,1.7],kumul_sirt:[46,1.4,3],kaya_masa:[34,1,2.4],peri_bacasi:[30,1,1.9]}},
 gok:G=>gokler(G,[
  ['dogum','Kumda gün doğumu','deve_kervani kumul_deniz masa_dag',{doga:'balon_col'}],
  ['berrak','Berrak çöl sabahı','masa_dag kemer_dev kumul_deniz',{ufuk:[.95,.80,.62],fog:[.55,.46,.36]}],
  ['altin','Tozlu altın saat','kerpic_sehir masa_dag deve_kervani',{doga:'balon_col',poz:.70,gs:4.0}],
  ['ogle','Kemerde öğle','kemer_dev masa_dag vaha_dev',{gs:4.5,ufuk:[.92,.82,.66],fog:[.56,.48,.38]}],
  ['yamac','Kanyon gölgesi','masa_dag kaya_tapinak kemer_dev',{fog:[.60,.38,.26]}],
  ['batim','Petrol sahasında gün batımı','petrol_ufuk kumul_deniz masa_dag',{}],
  ['devbulut','Dev bulutlar','vaha_dev kumul_deniz deve_kervani',{doga:'balon_col',ufuk:[.86,.80,.70],fog:[.50,.46,.40]}],
  ['gece','Samanyolu gecesi','gunes_kulesi kerpic_sehir masa_dag',{doga:'yildiz'}],
  ['alaca','Taş kapıda alacakaranlık','kaya_tapinak kemer_dev kerpic_sehir',{doga:'yildiz',lamba:1}],
  ['firtina','Uzakta kum fırtınası','firtina_duvari masa_dag kumul_deniz',{doga:'yok',tepe:[.20,.17,.15],orta:[.52,.36,.22],ufuk:[.95,.62,.34],hale:[.7,.42,.18],fog:[.66,.44,.27],bl:[1.7,1.15,.70],bg:[.34,.24,.17],far:1.8,tipi:1}]]),
 ufuk:{T:{kumul_deniz:[430,1,190,0],masa_dag:[430,1.25,170,Math.PI],kemer_dev:[250,1.1,118,Math.PI],vaha_dev:[230,1.1,100,Math.PI],kerpic_sehir:[250,1.15,108,Math.PI],petrol_ufuk:[270,1.1,140,Math.PI],kaya_tapinak:[240,1.1,108,Math.PI],gunes_kulesi:[290,1.05,150,Math.PI],deve_kervani:[210,1.15,100,Math.PI],firtina_duvari:[620,1.35,330,Math.PI]},dag:['dag_col','masa_dag','dag_col','kumul_deniz','masa_dag'],gokte:{balon_col:['balon_col',240,54,1.5,2,-44]}},
 yer:{bicim:[0xeac083,0xd9a55e,12],temel:0xc9a878,yapi:{l:['kerpic_ev','lokanta','tribun_col','pazar','tamirhane','benzinlik','ralli_kampi','kubbeli_ev','petrol_ofisi','motel','harabe','telsiz_evi','kervansaray','ruzgar_kuleli_ev','gunes_santrali','su_evi'],on:8.5,ara:[8,26],olas:.70},arka:{l:['su_evi','telsiz_evi','gozlemevi_col','kerpic_ev','kubbeli_ev','seyir_kulesi','sondaj'],d:[38,62],her:36,olas:.5},
  agac:['kaktus_dev','hurma','kaktus','yucca','hurma_ikiz','akasya','kaktus','kuru_agac'],dikey:['telgraf','lamp_col','telgraf','lighttower'],kucukYok:['start_col','tas_kapi','balon_tak','sondaj','at_basi','ruzgar_pompasi','kum_heykeli','deve_ikili','kaburga','neon_ok','ilan_col'],buyuk:['at_basi','ruzgar_pompasi','sondaj','kum_heykeli','deve_ikili','kaburga','neon_ok','ilan_col','hurma_obek','vaha_golu','peri_bacasi','kaya_masa','kemer_kucuk','kumul_sirt','denge_tasi','kaktus_bahce','kaya_katman'],kucuk:.55,tasit:.30,tak:[[.06,'start_col'],[.47,'tas_kapi'],[.80,'balon_tak']],cit:'catchfence'}},
orman:{L:{ova:-2.6,ovaAmp:2.2,duz:14,amp:2.4,land:0x5c8438,land2:0x47692b,road:0x575b5c,liq:{c:[0x2f7d92,0x5fb0c2,0xe6f5f8],y:-9},dust:0xb7a88c,fon:{cam_uzun:[110,.9,1.4],cam_genis:[80,.9,1.4],cam_mavi:[36,.9,1.3],mese:[40,.9,1.3],mese_guz:[22,.9,1.2],akcaagac:[18,.9,1.2],egrelti_obek:[60,1,1.8],cali:[60,1,1.7],kaya_orman:[30,1,2]},uzak:{cam_obek:[150,1.1,1.9],cam_uzun:[90,1.2,2],cam_kizil:[40,1,1.6],hus_obek:[34,1,1.5],sekoya:[14,1,1.3]}},
 gok:G=>gokler(G,[
  ['dogum','Çiğli orman sabahı','sisli_tepeler gol_dag degirmen_vadi',{doga:'marti'}],
  ['berrak','Berrak orman göğü','gol_dag kaya_kuleler sisli_tepeler',{doga:'balon_orm'}],
  ['altin','Kereste yolunda altın saat','degirmen_vadi tas_viyaduk gol_dag',{}],
  ['ogle','Bıçkıhanede öğle','kaya_kuleler degirmen_vadi gol_dag',{doga:'balon_orm',gs:4.5}],
  ['devbulut','Dev bulutlar','celik_kopru selale_dev gol_dag',{doga:'balon_orm'}],
  ['yagmur','Yağmur sonrası','degirmen_vadi sisli_tepeler gol_dag',{doga:'gokkusagi',islak:1}],
  ['yamac','Ağaçların gölgesi','sekoya_dev sisli_tepeler kaya_kuleler',{fog:[.34,.46,.36]}],
  ['berrak','Şelale ışığı','selale_dev celik_kopru gol_dag',{doga:'gokkusagi'}],
  ['batim','Kütük yokuşunda gün batımı','tas_viyaduk selale_dev gol_dag',{}],
  ['gece','Dev ağaçta gece','sekoya_dev tas_viyaduk gol_dag',{doga:'yildiz'}]]),
 ufuk:{T:{sisli_tepeler:[560,1.2,260,0],gol_dag:[380,1.15,190,Math.PI],degirmen_vadi:[250,1.1,112,Math.PI],kaya_kuleler:[330,1.25,130,Math.PI],celik_kopru:[280,1.15,150,Math.PI],selale_dev:[250,1.5,140,Math.PI],tas_viyaduk:[290,1.15,160,Math.PI],sekoya_dev:[215,1.15,60,Math.PI]},dag:['dag_orman','sisli_tepeler','dag_orman','kaya_kuleler','sisli_tepeler'],gokte:{balon_orm:['balon_orm',250,58,1.5,2,-46]}},
 yer:{bicim:[0x6d9440,0x587d30,12],temel:0x8b8a72,yapi:{l:['orman_evi','bickihane','tribun_orman','bekci_kulubesi','ucgen_ev','ahir','orman_lokantasi','agac_ev','odun_deposu','su_degirmeni','kamp_ofisi','seyir_terasi','bungalov','fidanlik','kapali_kopru','tribun_orman'],on:8.5,ara:[9,26],olas:.64},arka:{l:['yangin_kulesi','telsiz_orman','bungalov','orman_evi','ahir','ucgen_ev'],d:[38,62],her:38,olas:.45},
  agac:['cam_uzun','cam_genis','mese','hus','cam_mavi','akcaagac','cam_kizil','cam_uzun','mese_guz','kayin'],dikey:['direk_orman','lamp_orman','cam_genc','lighttower'],kucukYok:['start_orman','kutuk_kapi','balon_orman','tomruk_bandi','halat_kopru','vinc_tomruk','kunduz_baraji','geyik_ikili','boz_ayi'],buyuk:['tomruk_istif','tomruk_bandi','halat_kopru','vinc_tomruk','kunduz_baraji','geyik_ikili','boz_ayi','sekoya','cam_obek','hus_obek','devrik','oyuk_govde','kaya_buyuk','dere','golet','selale_kucuk','lastik_salincak'],kucuk:.55,tasit:.30,tak:[[.06,'start_orman'],[.47,'kutuk_kapi'],[.80,'balon_orman']],cit:'catchfence'}},sahil:{L:{duz:16,amp:2.6,land:0x7c9a48,land2:0x5f8038,road:0x62615f,liq:{c:[0x15808f,0x3bb3b8,0xd4f3ee],y:-2.1,sea:1,sc:8,gen:27},dust:0xe6d3ac,fon:{palmiye_uzun:[56,.9,1.3],palmiye_orta:[50,.9,1.3],palmiye_koru:[18,.9,1.2],muz:[34,1,1.5],hibiskus:[44,1,1.7],yelpaze_palmiye:[34,1,1.5],kiyi_agaci:[22,1,1.4],dev_yaprak:[40,1.2,2]}},
 gok:G=>gokler(G,[
  ['berrak','Kumsalda berrak sabah','sivri_adalar tropik_ada yelken_yarisi',{doga:'marti'}],
  ['ogle','Palmiyeler altında öğle','koy_kasabasi sivri_adalar yolcu_gemisi',{doga:'balon_deniz',gs:4.6}],
  ['altin','İskelede altın saat','eglence_iskelesi tropik_ada sivri_adalar',{doga:'marti'}],
  ['dogum','Fenerde gün doğumu','fener_burnu yelken_yarisi sivri_adalar',{doga:'marti'}],
  ['devbulut','Marinada dev bulutlar','yelken_yarisi koy_kasabasi fener_burnu',{doga:'balon_deniz'}],
  ['yamac','Kayalık koy','deniz_kemeri tropik_ada sivri_adalar',{doga:'marti'}],
  ['batim','Dalgakıranda gün batımı','yolcu_gemisi deniz_kemeri sivri_adalar',{doga:'marti'}],
  ['gece','Mehtaplı kıyı','eglence_iskelesi fener_burnu yolcu_gemisi',{}],
  ['firtina','Fırtına yaklaşıyor','fener_burnu deniz_kemeri sivri_adalar',{doga:'simsek'}],
  ['yagmur','Dev dalga','dev_dalga sivri_adalar deniz_kemeri',{doga:'gokkusagi',islak:1}]]),
 ufuk:{T:{sivri_adalar:[430,1.25,225,Math.PI],fener_burnu:[225,1.2,95,Math.PI],yelken_yarisi:[190,1.1,92,Math.PI],deniz_kemeri:[250,1.2,118,Math.PI],koy_kasabasi:[300,1.15,160,Math.PI],yolcu_gemisi:[250,1.1,102,.45],eglence_iskelesi:[230,1.15,118,Math.PI+.12],dev_dalga:[290,1.35,140,Math.PI],tropik_ada:[260,1.2,112,Math.PI]},dag:['dag_ada','sivri_adalar','dag_ada','dag_ada','sivri_adalar'],gokte:{balon_deniz:['balon_deniz',240,56,1.5,2,-44]}},
 yer:{bicim:[0x86a84c,0x6f9440,12],temel:0xd9cdb4,yapi:{l:['kiyi_evleri','hasir_bar','sorf_okulu','artdeco_otel','dondurmaci','beyaz_ev','tribun_sahil','lunapark_salonu','balik_pazari','cankurtaran_merkezi','kazikli_lokanta','tekne_hangari','sahil_oteli','dalis_merkezi','hasir_bungalov','tribun_sahil'],on:8.5,ara:[6,18],olas:.78},arka:{l:['sahil_oteli','artdeco_otel','deniz_kulesi','su_parki','beyaz_ev','fener_evi'],d:[40,62],her:30,olas:.6},
  agac:['palmiye_uzun','palmiye_orta','palmiye_ikiz','yelpaze_palmiye','palmiye_uzun','muz','palmiye_koru'],dikey:['lamp_sahil','palmiye_uzun','lamp_sahil','lighttower'],kucukYok:['kordon','start_sahil','iskele_kapi','balon_sahil','donme_dolap','sallanan_gemi','dalga_heykeli','voleybol','cankurtaran','kaplumbaga','yengec','filika','kumdan_kale','plaj_semsiye','plaj_semsiye_sari','hasir_semsiye','havlular','plaj_atesi','kano_sahil','istakoz_kafesi','balik_agi'],buyuk:['donme_dolap','sallanan_gemi','yunus_havuz','dalga_heykeli','voleybol','tropik_bahce','palmiye_koru','sorf_dizi','hindistan_cevizi','begonvil','tekne_romorku','kumul_sahil','capa','yengec'],kucuk:.6,tasit:.34,tak:[[.06,'start_sahil'],[.47,'iskele_kapi'],[.80,'balon_sahil']],cit:'catchfence',
  kiyi:{kordon:'kordon',kl:6.7,ky:-1.56,buyuk:['cankurtaran','voleybol','plaj_semsiye','hasir_semsiye','kano_sahil','sorf_dizi','deniz_kayasi','plaj_atesi','filika','burun_kaya','kaya_havuzu','sorf_dikili','cankurtaran','kaplumbaga'],bl:[12,15.5],ba:[13,24],kucuk:['plaj_semsiye','plaj_semsiye_sari','havlular','kumdan_kale','hasir_semsiye','suruklenen_odun','yosun','deniz_yildizi','dev_kabuk','kumul_otu','istakoz_kafesi','sorf_dikili','plaj_semsiye'],kul:[10,16.5],ko:.42,tekne:['yelkenli','yelkenli_mavi','katamaran','motoryat','surat_teknesi','balikci_teknesi','jet_ski','muz_bot','yelkenli'],tl:[38,130],ta:[14,26],samandira:'samandira',agac:['palmiye_uzun','palmiye_orta','palmiye_kisa'],yol:.55,uzak:[['balina_kuyrugu',70,95,0,.7,.4],['yolcu_gemisi',150,210,0,.8,.2]]}}}};
if(NEW&&DN[W])Object.assign(L,DN[W].L);
