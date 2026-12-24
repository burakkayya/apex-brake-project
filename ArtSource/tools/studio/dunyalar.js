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
  ['altin','Tozlu altın saat','kerpic_sehir masa_dag deve_kervani',{doga:'balon_col'}],
  ['ogle','Kemerde öğle','kemer_dev masa_dag vaha_dev',{gs:4.5,ufuk:[.92,.82,.66],fog:[.56,.48,.38]}],
  ['yamac','Kanyon gölgesi','masa_dag kaya_tapinak kemer_dev',{fog:[.60,.38,.26]}],
  ['batim','Petrol sahasında gün batımı','petrol_ufuk kumul_deniz masa_dag',{}],
  ['devbulut','Dev bulutlar','vaha_dev kumul_deniz deve_kervani',{doga:'balon_col',ufuk:[.86,.80,.70],fog:[.50,.46,.40]}],
  ['gece','Samanyolu gecesi','gunes_kulesi kerpic_sehir masa_dag',{doga:'yildiz'}],
  ['alaca','Taş kapıda alacakaranlık','kaya_tapinak kemer_dev kerpic_sehir',{doga:'yildiz',lamba:1}],
  ['firtina','Uzakta kum fırtınası','firtina_duvari masa_dag kumul_deniz',{doga:'yok',tepe:[.20,.17,.15],orta:[.52,.36,.22],ufuk:[.95,.62,.34],hale:[.7,.42,.18],fog:[.66,.44,.27],bl:[1.7,1.15,.70],bg:[.34,.24,.17],far:1.8,tipi:1}]]),
 ufuk:{T:{kumul_deniz:[430,1,190,0],masa_dag:[430,1.25,170,Math.PI],kemer_dev:[250,1.1,118,Math.PI],vaha_dev:[230,1.1,100,Math.PI],kerpic_sehir:[250,1.15,108,Math.PI],petrol_ufuk:[270,1.1,140,Math.PI],kaya_tapinak:[240,1.1,108,Math.PI],gunes_kulesi:[290,1.05,150,Math.PI],deve_kervani:[210,1.15,100,Math.PI],firtina_duvari:[620,1.35,330,Math.PI]},dag:['dag_col','masa_dag','dag_col','kumul_deniz','masa_dag'],gokte:{balon_col:['balon_col',240,54,1.5,2,-44]}},
 yer:{bicim:[0xeac083,0xd9a55e,12],temel:0xc9a878,yapi:{l:['kerpic_ev','lokanta','tribun_col','pazar','tamirhane','benzinlik','ralli_kampi','kubbeli_ev','petrol_ofisi','motel','harabe','telsiz_evi','kervansaray','ruzgar_kuleli_ev','gunes_santrali','su_evi'],on:8.5,ara:[8,26],olas:.70},arka:{l:['su_evi','telsiz_evi','gozlemevi_col','kerpic_ev','kubbeli_ev','seyir_kulesi','sondaj'],d:[38,62],her:36,olas:.5},
  agac:['kaktus_dev','hurma','kaktus','yucca','hurma_ikiz','akasya','kaktus','kuru_agac'],dikey:['telgraf','lamp_col','telgraf','lighttower'],kucukYok:['start_col','tas_kapi','balon_tak','sondaj','at_basi','ruzgar_pompasi','kum_heykeli','deve_ikili','kaburga','neon_ok','ilan_col'],buyuk:['at_basi','ruzgar_pompasi','sondaj','kum_heykeli','deve_ikili','kaburga','neon_ok','ilan_col','hurma_obek','vaha_golu','peri_bacasi','kaya_masa','kemer_kucuk','kumul_sirt','denge_tasi','kaktus_bahce','kaya_katman'],kucuk:.55,tasit:.30,tak:[[.06,'start_col'],[.47,'tas_kapi'],[.80,'balon_tak']],cit:'catchfence'}}};
if(NEW&&DN[W])Object.assign(L,DN[W].L);
