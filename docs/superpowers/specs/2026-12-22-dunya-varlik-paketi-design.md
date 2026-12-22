# Dünya varlık paketi: 17 yarış dünyası, 85 araç, 170 bölüm

**Geçerli dünya listesi ve tarz §10'dadır; çeliştiği yerde §1–§9'un yerine geçer.**

Durum: kullanıcının 2026-12-22'deki seçimlerine göre yazıldı. **[K]** kullanıcı kararı, **[Ö]** öneri (değiştirilebilir).
Ana tasarımın (2026-11-15) §4 ve §9/Faz 8 bölümlerinin yerini alır; oynanış ve fizik kuralları değişmez.

## 1. Kararlar
- **[K]** Araç tarzı tıknaz arcade: kısa gövde, iri teker, abartılı çamurluk ve spoiler; dünya silüetten tanınır.
- **[K]** Dünya başına 5 farklı araç modeli (1 oyuncu + 4 rakip): toplam 65.
- **[K]** Şehir 1. dünya. Seçilen diğer 12 dünya §3'te.
- **[K]** Dünya başına 20 bölüm: toplam 260.
- **[K]** Bütün modeller 3D Builds'te tasarlanır, oradan Unity'ye dönüştürülür.
- **[K]** Yeni modeller oyunda çalışınca mevcut modeller (SimplePoly City, Low Poly Cars) ve onlara bağlı kod/veri kaldırılır.
- **[K]** Arayüz paketi dünyalarla uyumlu olur. **[Ö]** Motorsport tasarım dili (ana doküman §12.16) korunur; dünyaya göre
  vurgu rengi, arka plan, dünya kartı, rozet ve ikonlar değişir.

## 2. Yaklaşımlar
| Yaklaşım | Artı | Eksi |
|---|---|---|
| **Hepsi 3D Builds** (seçilen) | Her model tarayıcıda döndürülüp incelenir, tek tasarım kaynağı | CAD aracı: dönüştürme gerekir, model başına daha yavaş |
| Karma | Çevre parçaları hızlı üretilir | İki kaynak, stil kayması riski |
| Hepsi kod | En hızlı, üçgen sayısı en kontrollü | Kullanıcı modeli Unity dışında inceleyemez |

## 3. Dünyalar [Ö: sıra ve ayrıntılar]
Palet: gövde/ana, ikincil, zemin, gök, vurgu. Fizik farkı yalnızca yüzey, yerçekimi ve parça dizilişidir; hız eşiği kuralı yoktur.

| # | Dünya | Palet | Araçlar (ilki oyuncu) | Çevre modelleri | Yol farkı |
|---|---|---|---|---|---|
| 1 | Şehir | FFD21F 2F6BFF 5B6472 9FD3FF FF5A3C | Sokak hatchback, taksi, teslimat minibüsü, devriye arabası, kaslı coupe | 4 bina, dükkân, otobüs durağı, sokak lambası, trafik ışığı, ağaç, banner, bariyer, koni, su kulesi | Temel |
| 2 | Kar | E8F4FF 2C7DA0 C9DCE8 B7E3FF FF4D5A | Ralli coupe, kar pikabı, çivili hatchback, dağ vagonu, kar küreme aracı | Karlı çam, buz kayası, dağ evi, kardan adam, teleferik direği, kar yığını, çit, buz kemeri | Kaygan yüzey |
| 3 | Çöl | E9A23B B5482A E8C98A FFD9A0 21B6A8 | Kumul buggy'si, ralli pikabı, safari 4x4, paslı kupa, arazi vagonu | Kaktüs, kanyon kayası, kaya kemeri, benzinlik, rüzgâr pompası, iskelet, tabela, çalı | Temel, geniş virajlar |
| 4 | Orman | 5FAE4A 8A5A33 3E6B3A CFEFC2 FFB02E | Orman 4x4'ü, tomruk kamyonu, yosunlu klasik, çamur buggy'si, korucu pikabı | Dev ağaç, çam, kütük, mantar, taş köprü, gözlem kulesi, çalı, tomruk yığını | Arka arkaya tümsek |
| 5 | Sahil / Ada | FF7F6B 1FB5C9 F6DFA6 8FE3FF FFE05C | Plaj arabası, sörf minibüsü, üstü açık klasik, ada jipi, dondurma kamyoneti | Palmiye, deniz feneri, iskele, şemsiye, bungalov, sörf tahtası, tekne, kaya | Kısa ıslak bölümler |
| 6 | Volkan | FF5A1F 2B2528 4A3B3B 6B2E2A FFC23D | Magma coupe, kaya ezici, ısı kalkanlı kamyonet, obsidyen spor, kül ralli | Bazalt sütun, lav kayası, lav şelalesi, kraterli koni, obsidyen kristal, yanık ağaç, metal köprü | Lav boşluklu uzun rampa |
| 7 | Yer Altı Suları | 29D3C2 5A3FA0 2D3550 12203A F5E663 | Madenci buggy'si, keşif kapsülü, matkap kamyonu, kristal coupe, ray aracı | Kristal, sarkıt, dikit, mantar feneri, maden arabası, ahşap destek, gayzer, fener | Zamanlamalı gayzer |
| 12 | Uzay | F2F4F8 FF6A2B 8B8FA3 0E1230 4FE3FF | Ay gezgini, panel spor, kapsül minibüs, kargo taşıyıcı, yörünge coupe | Kubbe, anten, krater kayası, güneş paneli, gezegen, iniş rampası, yakıt tankı | Düşük yerçekimi |
| 13 | Neon Gece | 14162B FF2E97 1D2140 0A0B18 2BF5FF | Kama spor, neon coupe, şerit motorlu kamyonet, holo sedan, gece hiper | Neon bina, holo kemer, tabela, ışıklı direk, veri kulesi, bariyer, köprü | En yüksek hız, en keskin viraj |

Hiçbir araç gerçek bir markaya ya da başka bir oyunun aracına benzetilmez; hiçbir modelde silah bulunmaz.

## 4. Model kuralları
- Fizik sabittir: gövde 1,8 × 4,1 m, dingil 2,6 m, iz 1,7 m, fizik teker yarıçapı 0,34 m. Görsel teker 0,40–0,46 m olabilir.
- Araç = `body` + dört ayrı teker (`wheel_FL/FR/RL/RR`). Unity'de ön +Z, sol −X; kaynakta (3D Builds) ön −Y, üst +Z, mm.
- Boyanabilir gövde ayrı malzemedir (`paint`); cam, far, stop, jant, lastik ve trim ortak palet atlasından gelir.
- Üçgen bütçesi: araç ≤ 3000 (tekerler dahil), büyük çevre modeli ≤ 1200, küçük ≤ 400. Eğriler az parçalı, düz yüzeyli.
- Çevre modelinin tabanı z = 0, merkezi orijinde.

## 5. Klasörler ve akış
`ArtSource/<dünya>/` 3D Builds kaynağı ve dışa aktarımı → dönüştürücü → `Assets/_Game/Art/Worlds/<dünya>/{Cars,Props}` ve
`Assets/_Game/Art/UI/`. Dünya başına bir araç, bir çevre tasarımı (13 × 2 tasarım). Her model için üçgen sayısı, ölçü ve görüntü
kaydı tutulur; sınır aşan model pakete girmez.

## 6. Arayüz paketi
Dünya başına: kart görseli (kendi modellerinden render), rozet, garaj arka planı, vurgu rengi. Ortak: araç kartı çerçevesi,
nadirlik/kilit işareti, dünya haritası düğümleri, yükseltme ve para ikonları. Yazı tipi ve yerleşim aynı kalır.

## 7. Sıra ve bitti ölçütü
1. Şehir pilotu: araç → dönüştürme → Unity'de görünüm ve üçgen doğrulaması → çevre → oyuna bağlama.
2. Eski modeller ve referansları kaldırılır; sahneler ve testler onlarsız geçer.
3. Diğer 12 dünya aynı hatla, §3 sırasıyla. Her dünya bitince commit ve push.

Hedef dışı: 260 bölümün pist tarifi ve denge ölçümü (varlıklardan sonra ayrı iş), telefonda performans ölçümü.

## 8. Yön değişikliği: "Kül yolu" hissi (2026-12-22)
**[K]** Kullanıcı, `ApexBrake volkan pisti` sahnesini (https://claude.ai/artifact/U83n87164StT42Xx6J1VFp) bütün oyunun hissi olarak
gösterdi; modeller, sesler ve animasyonlar buna göre üretilecek. Çelişen yerlerde bu bölüm §1'in araç tarzı ile §4'ün bütçe ve düz
yüzey kurallarının yerine geçer. Dünya listesi, dünya başına 5 araç, 20 bölüm ve 3D Builds kararı aynen kalır.

Referanstan ölçülenler: araç 46–51 bin üçgen; gövde, 4 teker, 4 salıncak ve 4 amortisör ayrı parça; 14 PBR malzeme; kask takmış sürücü;
yarış numarası; çamur örtüsü; ACES ton eşleme ve hafif bloom; alçak turuncu güneş; ışık alan toz ve duman; bütün sesler sentez.

Uygulama kuralları **[Ö]**:
- **Araç:** oranlar gerçekçi arazi/yarış aracı; açık süspansiyon, boru kafes, dişli lastik, sürücü, numara, bayrak. Kenarlar pahlı,
  yüzeyler yumuşak normalli. Oyuncu aracı yakın LOD ≤ 16 bin üçgen, orta LOD ≤ 5 bin, uzak LOD ≤ 1,5 bin (60 fps telefon hedefi için).
- **Animasyon parçaları:** `body`, `wheel_XX`, `arm_XX`, `shock_XX`, `driver_head`, `flag`. Teker süspansiyonla iner kalkar, kol döner,
  amortisör kısalır, ön teker kırılır, kafa yana yatar, bayrak dalgalanır. Hepsi fizikten okunur; fiziği değiştirmez.
- **Malzeme:** renk + metal/pürüz haritası; kir, gövdenin altından yukarı doğru ve üst yüzeylerde.
- **Işık:** dünya başına alçak ve renkli güneş, renkli sis, sıcak/soğuk karşıtlığı. Her dünyanın bir büyük canlı olayı var
  (Volkan: patlama; Kar: çığ; Çöl: kum fırtınası…).
- **Ses:** araç sınıfı başına motor döngüsü, yol/lastik, rüzgâr, iniş, çarpışma, dünya ortamı ve dünya olayı; `ArtSource/audio/` üretecinden.
- **Sıra:** Volkan pilotu referansla yan yana karşılaştırılır; onaylanınca diğer dünyalar. Daha önce üretilen Şehir, Kar, Çöl araçları ve
  Orman araçları uzak LOD olarak kullanılabilir ya da değiştirilir.

### Netleştirme (2026-12-22): referans yalnız oyun görüntüsü içindir

- Referans simülasyon **oyunun görünümünü** belirler (ışık, sis, toz, süspansiyon). Arayüzü belirlemez.
- Arayüz baştan sona ayrı tasarlandı: dikey mobil, tek başparmak, low-poly (düz yüzlü) parçalar. Kaynak `ArtSource/ui/mobil/`
  (`kit.py` parçalar, `build.py` ekranlar, `onizle.py` yerel kontrol), tuval: https://claude.ai/artifact/9UAZKwTHXp9oSU2mJttGaa
- Kurallar: ana eylem hep altta ve sarı; yarışta bilgi üstte, alt üçte bir başparmağa boş; kırmızı yalnız fren; yeşil kazanç; yazı Kanit.
- §6'daki düz vektör arka planlar yerini gerçek model çekimlerine bırakır; amblemler kalır.
- Görsel üretimi: `ArtSource/tools/studio/` (sayfa, saydam kesim, ada, sürüş videosu); son çekimler `ArtSource/onizleme/`.

## 9. Genişletme (2026-12-22): daha çok varlık, yıkım ve akış

**[K]** Her dünya için çok daha fazla varlık; dünya başına şimdilik 10 bölüm; ekran daha sade; patlama, yıkılma, akma animasyonları;
arayüz animasyonları; en sonda her varlık tek tek ve her dünyadan oynanış videosu.

- **Hareketli parça:** `Prop.move(...)` / `Car.move(...)` (`carkit.mover`) parçayı ayrı nesne yapar; dönme, salınma, devrilme, kayma, nabız, akış.
- **Yıkım:** her çevre modeli `tough` taşır (`solid`, `break`, `topple`, `burst`). Parçalar modelin kendi katılarından çıkar: model birkaç
  belirgin kütleden kurulur (duvar, kat, çatı, direk), tek blok olmaz. Kırılınca içi görünen yerde koyu ya da sıcak renkli çekirdek bulunur.
- **Yol dışı sadelik:** aynı anda ekranda en çok 1 büyük işaret, 2–3 orta, 4–6 küçük model; yolun iki yanında 6 m boş şerit; dikey ekranın
  üst üçte biri gökyüzü. Sıklık değil siluet ve boşluk okunur.
- **Bütçe:** yeni araçlar ≤ 4500 üçgen (görünür sürücü, açık süspansiyon ya da dünyaya özgü hareketli parça), işaret modeli ≤ 2500, büyük ≤ 1200, küçük ≤ 400.
- **Dünya başına çevre seti:** 14 model: 1 işaret (büyük olayın kahramanı), 1 yol üstü kemer (iç açıklık ≥ 14 × 6,5 m), 3 büyük, 4 orta, 5 küçük. En az 3'ü hareketli
  parçalı, 5'i kırılır, 1'i patlar.

| Dünya | Büyük olay | İşaret modeli | §3'e ek modeller |
|---|---|---|---|
| Şehir | Su kulesi patlar, sel basar | Kule vinç (bom döner, yükü düşer) | İskele, yangın musluğu, gazete kulübesi, çöp konteyneri, reklam panosu |
| Kar | Çığ | Buzul duvarı (kopar) | Teleferik kabini, kızak, buz sarkıtlı köprü, odun istifi, kar topu makinesi |
| Çöl | Kum fırtınası, kaya düşmesi | Yıkık taş kapı | Petrol kulesi (kol sallanır), su tankı, ahşap çit, varil, kervan arabası |
| Orman | Dev ağaç devrilir | Dev ağaç | Değirmen (çark döner), tomruk salı, arı kovanı, kamp çadırı, asma köprü kemeri, şelale kayası |
| Sahil | Dev dalga | Deniz feneri (ışık döner) | Dalgakıran, dönme dolap, cankurtaran kulesi, deniz kabuğu kemeri, şamandıra, sandık |
| Volkan | Patlama, lav seli | Kraterli koni (tepe kopar) | Lav kemeri, bazalt köprü, gaz bacası, kor kaya, maden vinci, kömür varili |
| Yer Altı Suları | Gayzer dizisi, tavan çöker | Dev kristal kümesi | Su çarkı, kristal kemer, maden asansörü, sandık, ray makası, damlataş |
| Uzay | Göktaşı yağmuru, tank patlar | Fırlatma kulesi ve roket | Halka kemer, uydu (döner), gezgin robot, oksijen tankı, krater, kargo kutusu |
| Neon Gece | Elektrik kesilir, kule çöker | Holo kule | Neon kemer, trafo, otomat, uçan tabela (salınır), lazer çiti, kablo direği |

## 10. Yön kararı (2026-12-22): çizgi film değil, araba yarışı

**[K]** Oyuncak Odası, Şeker Diyarı, Gökyüzü Adaları ve Perili Kasaba çıkar. Yerlerine sekiz yarış dünyası gelir. **[K]** Hiçbir dünyada trafik
yoktur: yolda yalnız yarışan beş araç bulunur; çevre modelleri de seyir halinde araç gibi durmaz. **[K]** Görünüm "şimdiki tarzın ciddisi":
tıknaz low poly araçlar kalır, süsler ve pastel renkler gider.

Sıra **[Ö]**: 1 Şehir, 2 Yarış Pisti, 3 Kar, 4 Çöl, 5 Orman, 6 Sahil, 7 Liman, 8 Dağ Geçidi, 9 Volkan, 10 Otoyol, 11 Kanyon, 12 Sanayi,
13 Yağmurlu Metropol, 14 Maden, 15 Yer Altı Suları, 16 Neon Gece, 17 Uzay.

### Tarz kuralları (bütün modeller)
- **Olmaz:** yüz, göz, hayvan, maskot, hayalet, yiyecek, oyuncak, gökkuşağı, dev anahtar/pervane gibi komik ek; pembe, bebek mavisi, nane, krem pastel
  gövde; yuvarlak "sevimli" oran; yamuk/eğri bina; oyuncak gibi duran tabela.
- **Araç = yarış aracı.** Tıknaz oran, iri teker, geniş çamurluk; üstüne yarış donanımı: ön splitter, difüzör, spoyler ya da tavan kanadı, çekme kancası,
  havalandırma, egzoz, kaput mandalı, kafes, kasklı sürücü. Gövdede yarış numarası, kapı plakası, iki renkli keskin şerit, uydurma sponsor blokları
  (yalnız geometrik şekil, gerçek marka yok). Taksi, polis, minibüs gibi trafik kimliği yok; o gövde varsa yarış donanımıyla yarış aracına çevrilir.
- **Renk:** her araçta bir doygun ana renk + siyah/antrasit alt gövde + beyaz ya da sarı vurgu. Rakipler ilk bakışta ayrılır.
- **Çevre:** gerçek yapı oranı, dik açı, malzemesi okunur (beton, çelik, asfalt, taş, ahşap). Ayrıntı yapıdan gelir: kiriş, korkuluk, merdiven, boru.
- **Koşu izi:** her dünyada ortak yarış seti görünür (`ortak`): start kapısı, lastik duvarı, beton blok, çelik bariyer, viraj levhası, mesafe levhası,
  sponsor pankartı, hakem kulübesi, aydınlatma kulesi, koni. Virajlarda kırmızı-beyaz bordür.
- Bütçe, hareketli parça, `tough` ve kütle kuralları §9'daki gibidir. Silah, mühimmat ve patlayıcı düzenek hiçbir modelde bulunmaz; patlayan şey yakıt/gaz
  tankı, trafo, kazan gibi sivil donanımdır.

### Yeni dünyalar
Her biri 5 araç (ilki oyuncu) + 16 çevre: 1 işaret, 1 yol üstü kemer, 3 büyük, 5 orta, 6 küçük.

| Dünya (key) | Palet | Araçlar | Çevre (ilki işaret, ikincisi kemer) | Büyük olay |
|---|---|---|---|---|
| Yarış Pisti (`pist`) | E23C2E F4F6FA 30353F 7FB6E8 FFC928 | GT coupe, touring sedan, uzun kuyruk prototip, kupa hatchback, kaslı GT | Yarış kontrol kulesi, köprü tribün kemeri, ana tribün, pit binası, dev ekran, podyum, takım çadırı, lastik istasyonu, jeneratör, kamera kulesi, pit duvarı, köpük blok, reklam panosu, bayrak direği, yakıt varili, el arabası takım dolabı | Kontrol kulesi devrilir, jeneratör patlar |
| Liman (`liman`) | 1F5C8C E4572E 3D4752 93A4B8 F2C230 | Gece coupe, drift sedan, liman pikabı, geniş kasa hatch, ağır kupa | Konteyner vinci (yük düşer), konteyner kemeri, yük gemisi, depo, konteyner yığını, rıhtım vinci, yakıt tankı, liman lambası, gümrük kulübesi, palet yığını, halat babası, zincir çit, şamandıra dizisi, kablo makarası, sandık, ışıklı duba | Konteynerler devrilir, rıhtımı dalga basar |
| Dağ Geçidi (`dag`) | C8362B 2F4A3A 555B61 E8A878 F4F2EA | Drift coupe, dağ sedanı, hafif hatch, eski usul roadster, tırmanış canavarı | Verici kulesi, taş tünel kapısı, viyadük ayağı, dağ istasyonu, kaya perdesi, kızıl akçaağaç, çam, kaya ağı, şelale kayası, elektrik direği, çelik korkuluk, viraj aynası, istinat duvarı, ikaz lambası, kaya, kilometre taşı | Kaya düşer, kule devrilir |
| Otoyol (`otoyol`) | F2F4F8 2B5BD7 3B4252 F08A4B FFC928 | Süper coupe, turbo sedan, uzun GT, hızlı station, geniş hatch | Dev reklam kulesi, yön levhası kemeri, gişe binası, akaryakıt istasyonu, gökdelen çifti, viyadük ayağı, ses duvarı, çift kollu lamba, gaz tankı, kontrol kabini, darbe varilleri, oklu pano, beton ayırıcı, acil telefon, radar direği, yol çalışması bariyeri | Reklam kulesi yola devrilir, istasyon patlar |
| Kanyon (`kanyon`) | C4552D 7A3B2E 3E7F8C F2B27A FFE1B0 | Trophy pikap, uzun yol ralli, arazi coupe, dayanıklılık 4x4, hafif raid | Baraj duvarı (kapak açılır), çelik kafes köprü kemeri, demiryolu köprüsü, katmanlı kaya sütunu, kaya duvarı, maden vagonu, su deposu, denge taşı, kuru ağaç, telgraf direği, ahşap korkuluk, kaya, yakıt bidonu yığını, uyarı levhası, kamp sundurması, çakıl yığını | Baraj boşalır, kaya düşer |
| Sanayi (`sanayi`) | D9772B 5B6B73 34383D C9A27A F6D13C | Ağır coupe, atölye sedanı, turbo pikap, çelik hatch, kısa kamyon yarışçısı | Yüksek baca, boru köprüsü kemeri, soğutma kulesi, fabrika salonu, rafineri kolonu, küre gaz tankı, silo, konveyör, trafo, kazan, vana istasyonu, varil yığını, beton blok, çelik bobin, merdiven kulesi, ikaz lambası | Baca çöker, gaz tankı patlar |
| Yağmurlu Metropol (`metropol`) | E5484D 22304A 2A303B 6C86A8 8FD3FF | Islak yol coupesi, gece sedanı, geniş GT, ralli hatch, uzun kuyruk | Cam kule (tepesindeki vinç döner), üst geçit metro kemeri, köşe gökdeleni, otopark binası, meydan ekranı, metro girişi, çatı su deposu, sokak lambası, trafo dolabı, ışıklı reklam, otobüs durağı, polis bariyeri yerine yarış bariyeri, yangın musluğu, ızgara bacası (buhar), ağaç saksısı, bisiklet standı | Fırtına, sel, elektrik kesintisi |
| Maden (`maden`) | F2A81D 6B5A4A 8C7A66 D9C2A0 3C8DAD | Maden pikabı, ocak buggy'si, ağır 4x4, kaya coupesi, kısa damperli yarışçı | Kepçe tekerli ekskavatör, konveyör kemeri, cevher kırıcı, eleme tesisi, sondaj kulesi, park halinde dev damperli kamyon, cevher vagonu, yükleme bunkeri, yakıt tankı, projektör kulesi, jeneratör, kaya yığını, ahşap takoz, uyarı levhası, boru yığını, işaret direği | Ekskavatör devrilir, basamak çöker |

### Kalan dünyalarda arındırma
| Dünya | Çıkan | Gelen |
|---|---|---|
| Şehir | Taksi, minibüs, devriye kimliği | Aynı gövdeler yarış donanımıyla; kule vinç, iskele, çöp konteyneri, gazete kulübesi, yangın musluğu, reklam panosu |
| Kar | Kardan adam | Buzul duvarı, kar bariyeri, teleferik kabini, buz sarkıtlı köprü, odun istifi, kar topu makinesi, ralli kontrol noktası |
| Çöl | Kemikler | Petrol kulesi, yıkık taş kapı, su tankı, varil, ralli kontrol çadırı, kum çiti, kaya |
| Orman | Mantar, ağaçtaki yüz, arı kovanı | Kereste fabrikası, hakem kulesi, çelik ızgara köprü, tomruk bariyeri |
| Volkan | Kaya yüklü sarı kamyon, çiçek desenli kamyonet, dişli kemer | Aynı işlevde koyu gövdeli arazi yarışçıları (crusher, heatshield, obsidian, ashrally yeniden), sade bazalt kemer |
| Sahil | Ördek, dondurma kamyoneti, deniz kabuğu kemeri, pembe klasik, sörf minibüsü | Kıyı yarış araçları (5 yeni), çelik köprü kemeri, marina vinci, sahil tribünü |
| Yer Altı, Neon, Uzay | Yarım kalan komik ekler | Yukarıdaki tarz kuralları |

### Logo
**[K]** Seçilen logo: 3. Fren Diski (delikli disk, kırmızı kaliper, göbekte A). Kaynak `ArtSource/logo/logo.py` (`disk`), arayüz parçaları
`ArtSource/logo/secilen.py`. Açılışta disk döner, kaliper sıkar, disk durur, yazı çarpar. Diğer beş öneri yalnız kayıt için durur.
