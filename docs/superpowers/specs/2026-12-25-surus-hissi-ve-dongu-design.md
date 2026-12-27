# Sürüş hissi, kimlik ve geri getiren döngü

Tarih: 2026-12-25. Önceki belge: `2026-11-15-apex-brake-design.md`; çeliştikleri yerde bu belge geçerlidir.

## Neden
Kullanıcı: "arabaların arasında ciddi boyut farkları var", "neredeyse müdahale etmeye gerek olmayan, içine çekmeyen bir oyun", "Instagram'da gördüğüm oyunlarla neredeyse aynı", "her şey çok hareketsiz; hareket, hız, ses ve kamera açıları iyileşmeli".

Ölçüm (yeni işten önce):
- Dokunmadan bölüm 1-1'de 41 sn, pistin %69'u gidiliyor. Yarışta ≈ 7 fren kararı (8 sn'de bir).
- 100 km/sa'te iki kare arasında ekranın %72–83'ü değişmiyor; ortalama hız 72–83 km/sa.
- Bütün modeller 4,43 m boya ölçekleniyor: aynı yarışta hacim farkı 2,59 kata çıkıyor.
- İyi sürüş ≈ 1 sn, bir yükseltme 0,15 sn; tohum gürültüsü 1,48 sn.
- 17 dünya aynı tutunmayla, 85 araba aynı fizikle sürülüyor.

## Kullanıcının seçtikleri [K]
1. **Kontrol: fren + kaydırma.** Gaz otomatik. Basılı tut: fren. Kaydır: çizgi seç. Bırakınca frende biriken enerji itiş olur. ("Tek dokunuş = yalnız fren", §12.1 kalktı.)
2. **Görünüm: hız izi.** Gazda çevre uzar, frende bir anda netleşir ve kızarır. Yola dünya adı ve süs harfi **yazılmaz**: kullanıcı anlamını sordu. Yolda yalnız işlevi olan pist işaretleri: fren çizgileri, bordür, start çizgisi, lastik izi, derz.
3. **Kamera: canlı.** Düzlükte alçalır ve genişler, frende yükselip virajı gösterir, viraja bakar ve yatar.
4. **Döngü:** kendi araban (beş karakter), adlı rakipler ve patron, günün pisti ve seri, üç hedef ve kendi izin.

## Değişmeyenler
Gerçek fizik; hız eşiği ya da yüzdeye bağlı sürüş kuralı yok. Öndeki rakip yavaşlatılmaz. Trafik yok. Dünya olayları yarışı etkilemez. Yarış ekranı sade kalır. Tek parmak. 60 fps.

## Tasarım

### 1. Boyut ve ağırlık
- Ölçü, modelin kendi yerel sınırından alınır (dünya eksenli kutudan değil: dönük araçta %31'e varan hata).
- Bütün arabalar **tek ortak ölçekle** giyer; model oranları gerçek kalır. Yalnız çok yüksek modeller sınırlanır. Aynı dünyada hacim oranı ≤ 1,6.
- Görsel gövde katmanı: ölçülen ivmeyle sürülen yay. 1 g'de yatma ≈ 4,5°, frende dalış ≈ 3,5°, kalkışta çökme ≈ 2°, bir kez geri sallanır. Tekerler yolda kalır. Fizik değişmez.
- Tekerin görünen dönüşü hızla artar (eskiden 19 km/sa hızda takılıydı).

### 2. Kontrol
- Dokunuş yatay hareket ederse çizgi, durursa frendir. Fren basıncı gerçek hidrolik gibi ≈ 0,1 sn'de dolar; bu yüzden kısa kaydırma fren sayılmaz.
- Kaydırma sürekli: ekran genişliğinin %12'si ≈ bir şerit. Frende de kaydırılabilir. Seçilen çizgi kalır.
- Oyuncu için otomatik sollama kalkar: geçmek oyuncunun işidir. Çizgiye geçiş yanal ivmeyle sınırlıdır.
- **Fren enerjisi:** frenin gerçekten aldığı kinetik enerjinin sabit bir payı (joule) diskte birikir. Parmak kalkınca motora ek güç olarak harcanır; lastik tutunması yine sınırlar. Erken bırakılan itiş arabayı virajda dışa taşır: karar anı budur. Botlar da kullanır.
- Rüzgâr arkası hissedilir hale gelir (hava direnci gerçek değerine çıkar, azalma payı büyür).
- Motor güçlenir, hız tavanı yükselir: düzlük sonu ≈ 130–150 km/sa.

### 3. Kamera
Yükseklik, uzaklık, açı ve FOV hız ile fren basıncından sürekli hesaplanır. Ayarlarda "sakin kamera".

### 4. Hız görünümü ve hareket
- Ufkun üstünde açısal çizgi uzaması (tek tam ekran geçişi), yol kenarında ışık çizgileri; frende 0,15 sn'de söner.
- Diskler, stoplar ve yoldaki kızıllık frenle büyür.
- Yol: derz, yama, sıklaşan fren çizgisi, düzlükte de kenar işareti.
- Paketlerde yazılı ama gösterilmeyen hava (kar, kum, yaprak, kor, yağmur, kıvılcım), ağaç ve bayrakta rüzgâr, tekerden toz/su/kar.

### 5. Ses ve titreşim
Devir bantlı motor (gaz açık/kapalı), rüzgâr ve yol sesi hızla duyulur, geçiş "vuuş"u, bordür, fren, start devri, tünel yankısı, temas. Titreşim: fren, vites, bordür, iniş, yoldan çıkış. Gerçek motor kaydı indirmek gerekirse dosya, kaynak ve boyutla önce sorulur.

### 6. Yarış
Takılan araç oyun dışı sayılır. Bariyere çarpan parçalar dağılır, sarsıntı ve ses gelir. Tekrar deneme sahneyi yeniden kurmaz. Rakip aralıkları geçişleri yarışa yayar. Her dünyanın sabit bir tutunması ve huyu olur.

### 7. Döngü
- **Kendi araban:** beş fizik karakteri; oyuncu seçer ve saklar. Yükseltme adımı ≈ 0,5 sn; ilerleme dünyayla sıfırlanmaz.
- **Rakipler:** dünya başına dört ad, numara, huy. 10. bölümde teke tek patron; yenince arabası açılır.
- **Günün pisti:** tarihten kurulan pist, üç hak. Seri; haftada bir kaçırma hakkı. Çevrim dışı.
- **Üç hedef:** kazan, süreyi geç, özel görev. En iyi sürüş yolda ışık izi olarak görünür.

## Sıra
A: §1–4 (his) → B: §5–6 → C: §7 → test, eski/yeni video, push.

## Ek (2026-12-26): zorluk, gerçek fizik, gerçekçi arabalar
Kullanıcı: "Spoilerlar çok kötü, oynanış keyifsiz ve zorluğu yok, araçlar gerçek fizik davranışlarına uymalı", "modelleri daha gerçekçi hale getir".

- **Neden kolaydı:** yol kenarlarıyla 19 m tam tutunuyordu; 45° virajlar frensiz neredeyse düz geçiliyordu (frensiz sürücü 666 m gidip liderdi).
- **Yol:** beş şerit × 2,6 m = 13 m; iki yanda 3 m gevşek zemin (`TrackLayers.ShoulderFriction` 0,6; toz, kaba ses, titreşim, sarsıntı). Toplam 19 m değişmedi, bölüm çevreleri geçerli.
- **Lastik ve gövde:** ağırlık merkezi 0,30 → 0,46 m, viraj tutunması ≈ 1 g, kopunca daha yumuşak kayma. 19 gövde türünün kendi ağırlık merkezi, çekiş payı, hava direnci, bastırması ve yayı var (`CarBody`). Yüksek arabalar (jip, SUV, pikap) frende arkasını hafiflettiği için arka lastikleri biraz daha geniştir (`VehicleMotor.RearTire`). Dünya tutunmaları 0,70 (kar) – 1,05 (pist).
- **Arabalar:** `ArtSource/tools/oto/sac.py` sac gövde; oranlar gerçek otomobil. Büyük kanat yalnız yarış sınıflarında, diğerlerinde bagaj ya da tavan çıkıntısı.
- **Ölçü (1.–16. dünya):** frensiz sürücü ilk virajda çıkar; ortalama sürücü 1.–4.; iyi sürücü çoğunlukla kazanır.
- **Çevre ve pist birlikte değişir:** `LevelCatalog` parça dizisi değişirse `ArtSource/bolumler/bolumler.json` da değişmeli, sonra `aktar.py <klasör> dünya:bölüm …` ve `unitypaket.py <klasör> dünya …`. 28 bölümde rampa sonrası düzlük uzatılmış, çevre eski yerinde kalmıştı (binalar yolda); düzeltildi. Koruma: `WorldRoadTests.EveryLevel_SceneryIsLaidOutForItsOwnTrack`, ayrıntı: `AgentScripts/yol_bos_mu.py`.
- **Gevşek kenar daralan yolda incelir** (`TrackPieceGeometry.Shoulder`): 3 / 2,4 / 2,1 m.
- **Kamera itmeleri yumuşak girer:** enerji boşalması kadrajı itiş sürdükçe açık tutar (0,4 sn'de açılır, 0,7 sn'de toplanır), vites itmesi ve temas sarsıntısı da birkaç karede büyür. Fren bırakılınca görüş açısı tek karede 5–7° sıçrıyordu, artık 0,1°'nin altında. Koruma: `GameFlowTests.Camera_EasesAfterBrakeRelease_WithoutJolt`; ölçüm: `AgentScripts/KameraIz.cs` + `kamera_ozet.py`.
- **Kısa fren kamerayı kaldırmaz:** yükselme frene basma süresiyle büyür (`ChaseCameraRig.holdForRise` 0,65 sn). 0,12 sn'lik dokunuş 1,07 m yerine 0,05 m, uzun fren eskisi gibi 2,6 m kaldırır.

## Ek (2026-12-27): ışık ve yüzey
Kullanıcı bir listeden istedi: Normal, Roughness, Shadows, AO, Volumetric, Bloom, ACES. Gölge, AO (köşe başına pişmiş) ve ACES zaten vardı.

- **Bloom ve güneş huzmesi:** `Parilti` + `DunyaParilti.shader`. HDR yok; ışıyan yüzey görüntünün alfasına 1 − ışıma yazar (`DnIsima`), yalnız onlar taşar: kar, bulut, beyaz duvar parlamaz. Yeni bir gölgelendirici opaksa alfaya 1, toplamalıysa 0 yazmalı. Huzme güneş kadrajdayken çıkar; iki geçişli süpürme (rastgele örnekleme kare deseni yapıyordu).
- **Kabartma ve pürüz:** `DunyaYol.shader` yüzey dokusunun eğimini ve tona göre pürüzü yakında uygular; güç dünya başına `DunyaYol.Kabarti`. Zemin (`_ZEMIN`) hafif kabarır. Bina, ağaç ve araba düz renkli kalır: tarz bu.
- **Maliyet:** ışıma ve huzme bilgisayarda 0,1 ms (`AgentScripts/PariltiOlc.cs`, aynı yarışta aç/kapa). Telefonda ölçülmedi.

## Ek (2026-12-27): virajda fren cezası (deneme)
Kullanıcı: "virajdan önce frenleyebilsek ama virajda frenleyemesek daha hesaplı ve zevkli olmaz mı?" Kilit ya da kural yerine "fizik cezalandırsın" seçildi.

- **Neden eskiden ceza yoktu:** Unity'nin tekeri ileri ve yan tutunmayı ayrı hesaplar; tam fren ile tam viraj aynı anda ≈ 1,6 g veriyordu. ABS de hiç çalışmamıştı: `WheelHit.forwardSlip` frende eksi, gazda artıdır, kod artı bekliyordu.
- **Tek lastik, tek tutunma payı** (`VehicleMotor.ShareGrip`): fren payı viraj payından, viraj payı fren payından düşer (sürtünme çemberi). Yan yükü dolu ön teker fren altında kilitlenir, araba düz gider; arka teker yan yükü kadar az frenlenir, savrulmaz. Düzlükte ve şerit değiştirirken ABS tutar, direksiyon çalışır.
- **Enerji:** yalnız dönen tekerin frene yaptığı iş depoya girer; kilitli teker enerji toplamaz.
- **Kilitli iniş:** WheelCollider'da duran teker en küçük fren torkuyla bile yeniden dönmez. Havada frene basılı inen araba bu yüzden kilitli kayardı; ABS tam kilitte basıncı sıfırlar.
- **Ölçü (R 40, 90°, tutunma sınırının katı giriş hızı):** düzlükte frenleyen her hızda çizgide kalır (≈ 0,1 m). Virajın içinde frenleyen ×1,1'de 1,2 m, ×1,2'de 3,3 m açılır, ×1,3 ve üstünde yoldan çıkar. Önceden ×1,3'e kadar bedelsizdi (en çok 1,9 m).
- **Her viraj düzlükte frenlenebilir:** pist kuralı virajlar arasında en az 25 m düzlük ister.
- **Rakipler** (`BotDriver.Dab`): freni düzlükte bitirir, tepki sürelerini hesaba katar; virajda ancak gerçekten hızlı girmişse kesik kesik dokunur.
- **Koruma:** `CornerBrakeTests`. Video: `Video.FrenBasla`.
