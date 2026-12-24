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

## 11. Yeni tarz (2026-12-24): gerçek oranlı low poly

**[K]** Bütün modeller polyperfect paketlerinin (Poly Universal, Cars, City) görünüm, ayrıntı ve çeşitlilik seviyesinde yeniden yapılır; doğa, su ve lav
Low Poly Ultimate gibi köşeli, sade ve düz renklidir. **[K]** Dünya başına en az 100 farklı model, ayrıca ortak pist parçaları. **[K]** Önce Şehir;
kullanıcı onaylayınca kalan 16 dünya durmadan. **[K]** Arayüz bu tarzla uyumlu; logo aynı. Bu bölüm §10'daki tıknaz oran kararının yerine geçer.

### Kurallar
- **Araç:** gerçek oran (dingil 2,6 m, teker yarıçapı 0,34 m), dünya başına 5 farklı gövde, 6–6,5 bin üçgen. Gerçek marka, amblem ya da tek bir modelin birebir kopyası yok.
- **Bina:** her pencere, söve, korniş, tente ve çatı donanımı gerçek geometri; doku yok. Kenarlar pahlı, yüzeyler düz gölgeli, renk 250 tonluk tek paletten.
- **Doğa:** köşeli yaprak kütleleri, her kütlede 3–4 ton. **Akışkan:** üçgen yüzlü düz renkli dalga; lavda çukur parlak, tepe koyu kabuk.
- **Yerleşim:** kaldırım, bitişik bina sırası, arkada kuleler, düzenli lamba ve ağaç, aralarda sokak donatısı, kenarda park etmiş taşıt. Seyir halinde trafik yok.
- **Kalite ölçüsü [K]:** Poly City Pack kapak görseli. Işık, renk, detay ve sanatsal çeşitlilikte en az onun kadar iyi; fark yalnız varlıkların tipinde (kat sayısı, spoiler gibi). Her dünya kapak karesi o görselle yan yana konmadan gösterilmez.
- **Işık:** gökyüzünün her yönünden gelen yumuşak ışık, yerden seken ışık, tek sıcak güneş, gerçek gölge ve yansıma (`studio/birikim.js`; çok sayıda gölgeli geçişin ortalaması). Unity karşılığı: pişmiş ışık haritası, araçlar için ışık sondaları, düzlem yansımalı su, ACES tonlama, hafif parlama ve kenar kararması. Diğer dünyalar kendi hava ve saatini korur, hesap aynıdır.
- **Su:** kıyıya uzaklıktan derinlik rengi, beyaz köpük çizgisi, üçgen yüzey, yansıma (`studio/su.js`). **Arazi:** tek yükseklik alanı: eğimli kumsal, ıslak kum, gri kaya; basamak yok. **Cam:** koyu mavi tonlar parlak ve yansıtıcı (Unity'de ayrı parlaklık dokusu).
- **Şehir yolu:** bir yanda kordon, kumsal ve deniz, öbür yanda bina sırası; körfezin karşısında fener, dönme dolap, iskele ve kuleler.
- **Arayüz:** düz renk, düzgün 45° pah, üstte açık altta koyu kenar; menüde açık paneller, yarışta lacivert; arka planlar dünyanın kendi modellerinden.
- Silah, mühimmat ve patlayıcı düzenek hiçbir modelde bulunmaz.

### Yarış anı (2026-12-24, ikinci düzeltme)
- **Renk [K]:** soluk ve oyuncak gibi durmaz; koyu, doygun, kaliteli. Asfalt koyu gri, sis az ve göğün renginde, güneş sıcak, gölge mavi, kontrast yüksek.
- **Olaylar [K]:** yarışı etkileyen ya da zorlaştıran hiçbir olay yok; yola bir şey düşmez, yıkılmaz, akmaz. Yalnız uzakta doğa olayı, bölüm başına en çok bir tür (martı, uçuşan yaprak, balon, gökkuşağı, uzak şimşek, yıldız). §9'daki yol olayları yeni tarzda geçersiz. Rampa, tümsek ve daralma pistin parçasıdır, kalır.
- **Yarış ekranı [K]:** sade ve estetik. Solda sıra, ortada ince yarış çizgisi, sağda duraklat, altta küçük hız ve 36 birimlik ince fren diski. Büyük fren düğmesi yok: ekranın her yeri fren, basınca disk kızarır ve alttan hafif kızıllık yükselir. "Frenlemek için basılı tut" yazısı yalnız ilk bölümün başında.
- **Manzara [K]:** her bölümde, uzun düzlüklerin ucunda etkileyici bir manzara. Düzlüğün önünde bina ve ağaç durmayan bir görüş konisi açılır, ucuna bölümün simgesi konur (`studio/manzara.js`); çevrede kıyı dağları.
- **Gökyüzü [K]:** her bölümün kendi göğü, ışığı ve sis rengi vardır (`studio/gok.js`): renk geçişi, güneş, yıldız ve gökkuşağı gökyüzü dokusuna yazılır, Unity'de aynı doku kullanılır.
- **Bulutlar [K]:** klasik kümülüs görünümü, köşeli low poly, küçüklü büyüklü. Dokuz ortak model (`tools/bulutlar.py`): düz taban, ortada büyük, kenarda küçük öbekler. Ufukta büyükler, ortada orta boy, yukarıda küçükler (`manzara.js` `bulutKur`). Rengi bölümün göğünden ve güneşinden gelir; yumuşak dumanlı bulut kullanılmaz.
- **Araç ışıkları [K]:** farlar hep yanar. Ön far araca göre beyaz ya da sarı (katalogda `far`: `beyaz`/`sari`), arka lamba kısık kırmızı, frende parlar, çevresine ve yola kızıllık verir. Model tarafı: `lamp_head` ve `lamp_tail` ayrı parça (`paket.py` HEAD ve TAIL renklerinden ayırır). Unity: iki parçaya ışıyan malzeme, frene bağlı şiddet, yolda iki ışık yaması; huzme loş bölümlerde belirgin, gündüz hafif.
- **Bölüm gökleri:** Şehir: 1 gün doğumu, 2 berrak sabah, 3 öğleden sonra, 4 dev bulutlar, 5 yamaç gölgesi, 6 yağmur sonrası ve gökkuşağı, 7 gün batımı, 8 uzakta fırtına, 9 altın saat, 10 alacakaranlık.
- **Kamera:** daha alçak; ufuk ekranın üstten %40'ında, araba alt yarıda.

### Üretim hattı
Modeller Python'da doğrudan üretilir: `tools/poly.py` (yüzeyler), `araba.py` (araç), `cevre.py` (ortak çevre parçaları), `<dünya>/yeni/*.py` (modeller).
`paket.py <dünya>` onaya kadar `ArtSource/yeni/` altına yazar (depoya girmez), onaydan sonra `Assets/_Game/Art/Worlds` altına. `kir.py <dünya> ../yeni` kırık parçaları
çıkarır. Önizleme: stüdyo işlerine `&yeni=1`; kuş bakışı tanıtım sahnesi `sahne:<dünya>&yeni=1` (düzen `sahne_<dünya>.js`), gerçek ışıkla model sırası `sahne:<dünya>&yeni=1&sahne=liste&only=…`; video için `YENI=1 python tools/studio/video.py …`.

### Şehir listesi (187 model, ayrıca 26 ortak pist parçası)
- **Araçlar (5):** Sokak coupesi, Sıcak hatchback, Kaslı coupe, Turbo sedan, Kama süper araç
- **Binalar (36):** Köşe apartmanı, Yangın merdivenli apartman, Cumbalı apartman, Mansart çatılı sıra ev, Taş sıra ev, Boyalı sıra ev, Dönüştürülmüş fabrika loftu, Üçlü dükkân sırası, Köşe market, Teraslı kafe, Krom lokanta, Kavisli cam kule, Basamaklı taş kule, Balkonlu konut bloğu, Klasik otel, Taş belediye binası, İtfaiye binası, Katlı otopark, Akaryakıt istasyonu, Eski sinema, Tuğla depo, İnşaat halinde bina, Sütunlu banka, Marina kulesi, Lacivert kule, Bronz cepheli kule, Yatay bantlı kule, Köprülü ikiz kule, Mavi cam kule, Koyu cam kule, Teraslı konut kulesi, Kademeli kule, İnce konut kulesi, Orta boy ofis, Izgara cepheli ofis, Teraslı kıyı apartmanı
- **Sokak (68):** Klasik sokak lambası, Çift kollu lamba, Cadde aydınlatması, Kollu trafik ışığı, Yaya ışığı, Dur işareti, Girilmez işareti, Hız işareti, Yol ver işareti, Tek yön işareti, Park işareti, Yaya geçidi işareti, Yol çalışması işareti, Sokak adı tabelaları, Cadde üstü yön tabelası, Ahşap bank, Taş bank, Çöp kutusu, Geri dönüşüm kutuları, Yangın musluğu, Posta kutusu, Gazete büfesi, Sekizgen kiosk, Cam durak, Telefon kabini, Yol babaları, Zincirli babalar, Park sayacı, Bisikletlik, Saksılı cadde ağacı, Çiçekli saksı, Demir parmaklık, Taş kapı sütunu, Tuğla bahçe duvarı, Bayrak direkleri, Meydan havuzu, Halka heykel, Meydan saati, Büyük reklam panosu, Alçak pano, Dijital reklam ekranı, Şemsiyeli kafe masası, Kafe önü masaları, Yiyecek arabası, Çöp konteyneri, Tahta kasalar, Palet yığını, Trafo dolabı, Çöp torbaları, Trafolu elektrik direği, Tüp kafesi, Kablo makarası, Beton boru yığını, Cephe iskelesi, Kule vinç, Yükseltilmiş yol parçası, Metro viyadüğü, Metro vagonu, Yaya üst geçidi, Metro girişi, Çatı uydu antenleri, Güneş panelleri, Klima üniteleri, Ahşap su deposu, Havalandırma bacaları, Çatı feneri, Kaldırım parçası, Yaya geçidi
- **Park etmiş taşıtlar (13):** Aile sedanı, Küçük hatchback, Arazi tipi SUV, Pikap, Panelvan, Kutu kasalı kamyon, Şehir otobüsü, Çöp kamyonu, Çekici, Park etmiş scooterlar, Yarış ekibi römorku, Kurtarma helikopteri, Tur helikopteri
- **Doğa (21):** Yuvarlak ağaç, Uzun ağaç, Geniş çınar, Eğik ağaç, Sonbahar ağacı, Kızıl akçaağaç, Çiçekli ağaç, Destekli fidan, Çam, Selvi, Uzun palmiye, Çift palmiye, Çalı, Çiçekli çalı, Budanmış çit, Top budama, Çiçek tarhı, Ot öbeği, Büyük kaya, Kaya öbeği, Çimli ada
- **Sahil (25):** Deniz feneri, Dönme dolap, İskele parçası, İskele pavyonu, Kıyı kayaları, Kayalık burun, Şemsiye ve şezlonglar, Şezlong sırası, Havlular ve top, Cankurtaran kulesi, Plaj büfesi, Soyunma kabinleri, Sörf tahtaları, Plaj voleybolu filesi, Kanolar, Plaj duşu, Kordon parçası, Yelkenli, Motoryat, Sürat teknesi, Şamandıra, Marina iskelesi, Afişli gösteri uçağı, Kıyı köprüsü parçası, Palmiyeli orta refüj
- **Bulut (9, ortak):** Küçük 1-3, Orta 1-3, Büyük 1-2, Kule bulut
- **Manzara (10):** Kıyı sıradağı, Sivri zirve, Denize inen yamaç, Denizden yükselen kayalar, Eğik askılı köprü, Yolcu gemisi, Kırmızı balon, Mavi balon, Deniz kemeri, Martı
- **Ortak pist (26):** Start kapısı, Lastik duvarı, Beton blok, Plastik bariyer, Çelik bariyer, Viraj levhası, Mesafe levhası, Pist kenarı pankartı, Gözetmen kulesi, Projektör kulesi, Koni, Şeritli varil, Güvenlik ağı, Çatılı tribün, Açık tribün, Pit çadırları, Pit garajları, Podyum, Sıralama kulesi, Işıklı ok panosu, Şişme takı, Pist kenar taşı, Yayın kamerası kulesi, Yangın söndürme noktası, Lastik yığını, Pit duvarı standı

### Çöl listesi (130 model)
- **Araçlar (5):** Çöl akıncısı, Çöl yarış kamyoneti, Kum böceği, Çöl geçişi aracı, Kum rüzgârı prototipi
- **Binalar (18):** Eski benzinlik, Yol kenarı moteli, Vagon lokanta, Kerpiç ev, Kubbeli evler, Kervansaray, Kapalı pazar, Çöl tamirhanesi, Su deposu evi, Telsiz istasyonu, Çöl gözlemevi, Gölgelikli çöl tribünü, Ralli kampı, Rüzgâr kuleli ev, Güneş santrali binası, Sütunlu harabe, Petrol sahası ofisi, Ahşap seyir kulesi
- **Yol kenarı (50):** Petrol pompası, Petrol kulesi, Boru hattı, Boru vanası, Yakıt deposu, Petrol varilleri, Rüzgâr su pompası, Telgraf direği, Kerpiç ayaklı yol lambası, Ahşap yön levhaları, 3. kontrol noktası, 6. kontrol noktası, 9. kontrol noktası, Deve geçidi levhası, Kumaşlı etap takı, Taş kapı, Şişme rota takı, Taş kuyu, Halı tezgâhı, Baharat tezgâhı, Karpuz ve portakal tezgâhı, Göçebe çadırı, Zaman kontrol çadırı, Kumul üstündeki izleyiciler, Şemsiye altındaki izleyiciler, Bayrak sallayan izleyiciler, Kum üstünde kameraman, Yük devesi, Dinlenen develer, Ağarmış boynuzlu kafatası, Dev kaburga kemikleri, Ahşap çit, Kırık çit, Kum tutma çiti, Kuma gömülü lastikler, Saman balyası duvarı, Sandık yığını, Yakıt bidonları, Eski araba tekerleği, Yol telefonu kulübesi, Posta kutuları, Eski yol panosu, Işıklı ok tabelası, Uydu anteni, Ayaklı ışık jeneratörü, Güneş panelleri, Taş yol işareti, Etap bayrakları, Saksıda kaktüsler, Kumdan yarış arabası
- **Park etmiş taşıtlar (17):** Su tankeri, Boru kamyonu, Ralli destek kamyonu, Tank taşıyan tır, Kum rengi arazi aracı, Açık gezi cipi, Güneşte solmuş pikap, Terk edilmiş pikap, Gümüş karavan, Kamp minibüsü, Çöl otobüsü, Uzun yol motosikleti, Kum motoru, Klasik üstü beyaz araba, Çekim helikopteri, Kum temizleme aracı, Eski yük arabası
- **Doğa (28):** Dev kaktüs, Kollu kaktüs, Genç kaktüs, Fıçı kaktüsler, Yassı kollu kaktüs, Kaktüs öbeği, Agave, Yuka ağacı, Hurma ağacı, İkiz hurma, Hurmalık, Akasya, Kurumuş ağaç, Çöl çalısı, Rüzgâr çalısı, Kuru ot öbeği, Çöl çiçekleri, Kızıl kaya, Katmanlı kaya, Denge taşı, Kaya kuleleri, Küçük kaya masası, Küçük kaya kemeri, Kumul, Kumul sırtı, Kum birikintisi, Vaha gölü, Kaktüs korusu
- **Manzara (12):** Kumul denizi, Uzak kızıl sıradağ, Kaya masaları, Dev kaya kemeri, Vaha kasabası, Surlu kerpiç şehir, Petrol sahası, Kayaya oyulmuş tapınak, Güneş kulesi ve ayna tarlası, Kumul sırtında deve kervanı, Kum fırtınası duvarı, Sıcak hava balonu

### Orman listesi (128 model)
- **Araçlar (5):** Orman kurdu, Köşeli ralli hatchback'i, Tomruk yolu canavarı, Klasik ralli coupe'si, Orta motorlu orman yarışçısı
- **Binalar (17):** Tomruk ev, Üçgen orman evi, Bıçkıhane, Su değirmeni, Yangın gözetleme kulesi, Ağaç ev, Kırmızı ahır, Orman bekçisi kulübesi, Orman lokantası, Orman seyir terası, Kütük tribün, Odun kurutma ambarı, Tomruk kampı ofisi, Fidan serası, Kapalı ahşap köprü, Telsiz kulübesi, Ayaklı bungalov
- **Yol kenarı (48):** Tomruk istifi, Küçük tomruk yığını, Kereste paketi, Tomruk bandı, Tomruk kesme tezgâhı, Talaş yığını, Kesilmiş odunlar, Tomruk etap takı, Dev kök kemeri, Şişme etap takı, Ahşap fener direği, Ahşap elektrik direği, Orman yön levhaları, 2. viraj kütüğü, 4. viraj kütüğü, 7. viraj kütüğü, Kütük çit, Kütük bariyer, Saman balyaları, Çamur birikintisi, Kaygan çamur levhası, Geyik levhası, Geyik, Geyik ve yavrusu, Boz ayı, Tilki, Direkteki baykuş, Turuncu kamp çadırı, Mavi kamp çadırı, Kubbe çadır, Kamp ateşi, Piknik masası, Kütükte oturan izleyiciler, Şeridin ardındaki izleyiciler, Kaya üstündeki fotoğrafçı, Bayraklı görevli, Zaman kontrol noktası, Ayaklı ışıldak, Halat köprü, Daldaki lastik salıncak, Arı kovanları, Kuş evi, Orman haritası panosu, Oyma ayı heykeli, Tomruk vinci, Kunduz barajı, Etap bayrakları, Ters çevrilmiş kanolar
- **Park etmiş taşıtlar (17):** Tomruk kamyonu, Uzun tomruk tırı, Kereste kamyonu, Servis kamyonu, Orman bekçisi cipi, Üstü açık arazi cipi, Odun yüklü pikap, Eski kırmızı pikap, Yeşil kamp minibüsü, Sarı gezi otobüsü, Ahşap şeritli karavan, Tavan çadırlı arazi aracı, Orman motosikleti, Dört teker orman motoru, Yol açma kepçesi, Kanolu steyşın, Kıskaçlı tomruk aracı
- **Doğa (31):** Uzun çam, Geniş etekli çam, Genç çam, Mavi ladin, Kızıl gövdeli çam, Çam öbeği, Ulu meşe, Kızaran meşe, Sarı akçaağaç, Kayın, Huş ağacı, Huş korusu, Dev sekoya, Kurumuş gövde, Yosunlu kütük, Devrik dev gövde, Oyuk dev kütük, Böğürtlen çalısı, Kızıl çalı, Eğrelti otu, Eğrelti öbeği, Kırmızı mantarlar, Orman mantarları, Uzun ot, Orman çiçekleri, Yosunlu kaya, Dev yosunlu kaya, Taşlı dere, Nilüferli gölet, Küçük şelale, Çam kozalakları
- **Manzara (10):** Ormanlı sıradağ, Çamlı tepeler, Göllü dağ, Çamlı kaya kuleleri, Dev şelale, Çelik kemer köprü, Taş viyadük ve tren, Değirmen köyü, Dev ağaç, Yeşil çizgili balon

### Sahil listesi (131 model)
- **Araçlar (5):** Mercan kıyı GT'si, Dalga kaması, Sörfçü steyşını, Plaj böceği, Marina grand touring
- **Binalar (18):** Renkli kıyı evleri, Hasır çatılı bar, Kazık üstünde balık lokantası, Kıyı oteli, Yuvarlak köşeli kıyı oteli, Sörf okulu, Dondurmacı, Cankurtaran merkezi, Su kaydırağı kulesi, Mavi kubbeli beyaz evler, Tekne hangarı, Fener bekçisinin evi, İskele eğlence salonu, Yelken gölgelikli tribün, Balık pazarı, Dalış merkezi, Hasır çatılı bungalov, Panoramik deniz kulesi
- **Yol kenarı (51):** Ahşap kordon, Kıyı lambası, Hoparlörlü direk, Cankurtaran kulesi, Şemsiye ve şezlonglar, Sarı şemsiye ve havlu, Hasır şemsiye, Havlular ve plaj topu, Kumdan kale, Plaj voleybolu, Sörf tahtası rafı, Kuma saplı sörf tahtaları, Tahtalı sörfçüler, Kumda kanolar, Plaj duşu, Dondurma arabası, Hindistan cevizi tezgâhı, Yelkenli etap takı, Yol üstü iskele geçidi, Şişme etap takı, 1. viraj can simidi, 5. viraj can simidi, 9. viraj can simidi, Sörf tahtalı yön direği, Yengeç geçidi levhası, Dev yengeç heykeli, Deniz kaplumbağası, Kazıklarda martılar, Kazıkta pelikan, Can simidi direği, Seyir dürbünü, Kordon bankı, Palmiyeli saksı, Kiralık bisikletler, Korkuluktaki izleyiciler, Şemsiye altındaki izleyiciler, Bayrak sallayan izleyiciler, Kıyı görevlisi, Kumda kameraman, Balık ağı ve kasalar, Istakoz kafesleri, Çıpa anıtı, Yunuslu havuz, Kıyı dönme dolabı, Sallanan gemi, Rüzgâr gülleri, Kıyı bayrakları, Bambu meşale, Kıyıya çekilmiş kayık, Plaj ateşi ve kütükler, Dalga heykeli
- **Park etmiş taşıtlar (21):** Sörf minibüsü, Dondurma minibüsü, Cankurtaran pikabı, Üstü açık plaj cipi, Mavi kıyı cipi, Pembe klasik, Sarı küçük araba, Nane rengi motosiklet, Kıyı gezi otobüsü, Römorkta sürat teknesi, Çizgili plaj karavanı, Yelkenli, Turkuaz yelkenli, Katamaran, Motoryat, Sürat teknesi, Balıkçı teknesi, Jet ski, Muz bot, Kırmızı şamandıra, Kıyı helikopteri
- **Doğa (24):** Uzun palmiye, Eğik palmiye, Genç palmiye, Çatal palmiyeler, Palmiye korusu, Muz ağacı, Yelpaze palmiye, Çiçekli çalı, Begonvil kemeri, Kumul otu, Kum tepesi, Tropik ot, Dev yapraklı bitki, Kıyı kayası, Kaya havuzu, Deniz yıldızları, Dev deniz kabuğu, Kıyıya vurmuş kütükler, Kıyı yosunu, Rüzgâra eğik kıyı ağacı, Ananas öbeği, Kıyı çiçekleri, Tropik bahçe, Delikli kıyı kayası
- **Manzara (12):** Yeşil sıradağ, Sivri yeşil adalar, Fenerli burun, Yelken yarışı, Deniz kemeri, Renkli koy kasabası, Beyaz yolcu gemisi, Eğlence iskelesi, Dev dalga, Balina kuyruğu, Tropik ada, Mercan çizgili balon

### Liman listesi (116 model)
- **Araçlar (5):** Rıhtım kurdu, Vinç operatörü, Açık deniz prototipi, Mavna kamyoneti, Liman feneri coupe'si
- **Binalar (15):** Tuğla rıhtım ambarı, Gümrük binası, Liman kontrol kulesi, Tahıl siloları, Soğuk hava deposu, Tersane hangarı, Konteyner ofis, Feribot terminali, Balık hali, Pompa istasyonu, Dev yakıt tankları, Denizci oteli, Konteyner tribün, Kavisli sac ambar, Hurda metal deposu
- **Yol kenarı (51):** Rıhtım duvarı, Rıhtım projektörü, Kancalı lamba, Kırmızı konteyner, Mavi konteyner, Yeşil konteyner, Kapısı açık konteyner, İki katlı konteyner istifi, Üç katlı konteyner istifi, Uzun konteyner dizisi, Çerçeveli tank, Palet yığını, Yüklü paletler, Renkli variller, Ahşap sandıklar, Gemi halatları, Bağlama babaları, Dev gemi çıpası, Çıpa zinciri, Gemi pervanesi, Konteynerli etap takı, Yol üstü köprülü vinç, Şişme etap takı, 3. viraj levhası, 6. viraj levhası, 8. viraj levhası, İstif aracı levhası, Beton bariyer, Uyarı konileri, Sarı boru korkuluk, Eski iskele lastikleri, Rıhtım işçileri, Korkuluktaki izleyiciler, Konteyner üstündeki izleyiciler, Bayrak sallayan işçi, Sepetli platformda kameraman, Kasadaki kedi, Babalarda martılar, Balıkçı ağları, Can simidi dolabı, Rıhtım yakıt pompası, Tır kantarı, Kablo makaraları, Döner rıhtım vinci, Yük rafları, Boru istifi, Liman bayrakları, Rüzgâr torbası, Dalgalı liman panosu, Işıklı sinyal kulesi, El arabası ve kasalar
- **Park etmiş taşıtlar (23):** Konteynerli kırmızı tır, Çift konteynerli tır, Boş dorseli tır, Kasalı liman kamyonu, Yakıt tankeri, Turuncu istif aracı, Sarı istif aracı, Konteyner istif aracı, Saha çekicisi, Sarı servis pikabı, Beyaz mavi minibüs, Rıhtım cipi, Rıhtım söndürme kamyonu, Sarı motosiklet, Turuncu steyşın, Kırmızı römorkör, Mavi römorkör, Konteyner gemisi, Kılavuz botu, Yük mavnası, Yeşil balıkçı teknesi, Yeşil şamandıra, Küçük feribot
- **Doğa (10):** Liman çınarı, Kıyı çamı, Varilde ağaç, Rüzgâr kesen serviler, Tuzlu kıyı çalısı, Beton arası otlar, Dalgakıran blokları, Kıyı dolgu kayaları, Eski kayıkta çiçekler, Betonda zakkum
- **Manzara (12):** Liman arkası tepeler, Dev rıhtım vinçleri, Dev konteyner gemisi, Liman şehri, Çelik asma köprü, Deniz rüzgâr türbinleri, Kuru havuz ve dev vinç, Küre tanklı gemi, Deniz platformu, Üç direkli yelkenli, Dalgakıran feneri, Turuncu çizgili balon

### Volkan listesi (134 model)
- **Araçlar (5):** Magma, Obsidyen coupe, Kor avcısı, Kül fırtınası sedan, Krater prototipi
- **Binalar (15):** Jeotermal santral, Yanardağ gözlem istasyonu, Bazalt taş ev, Kaplıca, Pist kenarı garaj, Bazalt tribün, Yanardağ müzesi, Kömür ocağı kulesi, Bazalt kırma tesisi, Lav sığınağı, Gaz izleme kulesi, Lavın yıktığı ev, Kor ızgara lokantası, Soğutma kulesi, Yanardağ bilim kampı
- **Yol kenarı (60):** Bazalt taş korkuluk, Kırmızı beyaz çelik bariyer, Isı kalkanı bariyeri, Kor viraj okları, 2. viraj levhası, 5. viraj levhası, 8. viraj levhası, Lav tehlikesi levhası, Gaz çıkışı levhası, Sıcak su levhası, Yanardağ yön levhaları, Bazalt sütunlu tak, Lav kayası kemeri, Şişme etap takı, Yol lambası, Bazalt meşale, Enerji direği, Lav gölcüğü, Kor çatlağı, Püskürtü konisi, Taş semender heykeli, Deprem ölçer, Gaz ölçüm direği, Buhar boru hattı, Dev vana, Kükürtlü gaz bacası, Kükürt yığını, Kömür vagonu, Kömür yığını, Obsidyen kristalleri, Turkuaz sıcak su havuzu, Sıcak su fışkırması, Lav örneği alan bilimciler, Altı tekerli keşif robotu, Sondaj kulesi, Uydu anteni, Jeneratör, Araştırma çadırı, Laboratuvar konteyneri, Yangın söndürme noktası, Kırmızı turkuaz variller, Yol konileri, Boyalı lastik duvarı, Kum torbaları, Bazaltlardaki izleyiciler, Çit arkasındaki izleyiciler, Flamalı izleyiciler, Bayraklı görevli, Isı giysili kameraman, Zaman kontrol kulübesi, Ayaklı ışıldak, Etap bayrakları, Ekranlı ses kulesi, Yanardağ kesiti panosu, Bazalt bank, Krater dürbünü, Kor semenderleri, Yanık daldaki kargalar, Turkuaz su tankı, Kâşif çantaları
- **Park etmiş taşıtlar (22):** Bazalt taşıyan kamyon, Kömür kamyonu, Yol sulama kamyonu, Kırmızı söndürme kamyonu, Buhar borusu taşıyan tır, Turuncu araştırma cipi, Krater turu cipi, Dev tekerli lav gezgini, Aletli bakım pikabı, Kükürt taşıyan pikap, Kaplıca minibüsü, Kor turuncusu kamp minibüsü, Krater tur otobüsü, Arazi laboratuvarı, Turkuaz şeritli karavan, Kırmızı arazi motosikleti, Turuncu dört teker, Gözlem helikopteri, Lav set kepçesi, Sarı dozer, Turkuaz klasik coupe, Beyaz steyşın
- **Doğa (21):** Yanmış ağaç, Dibi kor tutan ağaç, Yanmış çam, Yanmış ağaç öbeği, Yeniden yeşeren ağaç, Kor yapraklı ağaç, Volkan çamı, Lav eğreltileri, Kızıl funda, Volkan otu, Bazalt kayası, Likenli kaya, Kor çatlaklı kaya, Bazalt sütun öbeği, Bazalt sütun duvarı, Devrilmiş sütunlar, Lav deresi, Küçük lav şelalesi, Küçük lav tüneli, Sivri lav kayaları, Devrik yanık kütük
- **Manzara (11):** Bazalt sıradağ, Dev yanardağ, Dev bazalt uçurum, Kömür ocağı basamakları, Lav kanyonu köprüsü, Dev lav şelalesi, Jeotermal santral ufku, Yanık orman sırtı, Krater gölü, Patlayan yanardağ, Kor desenli balon

### Otoyol listesi (130 model)
- **Araçlar (5):** Şerit avcısı, Gece kurdu sedan, Rampa kaması, Uzun yol steyşını, Tam gaz prototipi
- **Binalar (13):** Otoyol gişesi, Otoyol akaryakıt durağı, Şarj istasyonu, Dinlenme tesisi, Trafik kontrol merkezi, Yol bakım merkezi, Yol moteli, Lojistik depo, Köprü lokanta, Yol kenarı lastikçi, Araç yıkama, Kırmızı ambarlı çiftlik, Yol kenarı tribünü
- **Yol kenarı (56):** Yol üstü yön kemeri, Işıklı şerit kemeri, Kavisli start kapısı, Büyük yön levhası, Çıkış levhası, 3 çizgili çıkış levhası, 2 çizgili çıkış levhası, 1 çizgili çıkış levhası, 90 hız levhası, 130 hız levhası, Işıklı bilgi tabelası, Yol kenarı reflektörleri, Camlı ses duvarı, Sarmaşıklı ses duvarı, Sarı çarpma yastığı, Acil telefon noktası, Trafik kamerası, Koni sırası ve lambalar, Turuncu çalışma varilleri, Işıklı ok römorku, Yol çalışması bariyeri, Yol çalışması levhası, Şerit daralması levhası, Akaryakıt totemi, Dev yol panosu, Çift kollu otoyol lambası, Yüksek kavşak lambası, Yüksek gerilim direği, Yol kenarı rüzgâr türbini, Güneş paneli dizisi, Mola masası, Mola kulübesi, Viyadük parçası, Dev lastik heykeli, Tarla balyaları, Otoyol çelik bariyer, Beton yol duvarı, Viraj okları, 4. viraj levhası, 7. viraj levhası, 9. viraj levhası, Şişme etap takı, Çit arkasındaki izleyiciler, Flamalı izleyiciler, Küçük tribündeki izleyiciler, Bayraklı görevli, Yayın kameramanı, Zaman kontrol kulübesi, Ayaklı ışıldak, Etap bayrakları, Dev yarış ekranı, Yol konileri, Boyalı lastik duvarı, Yangın söndürme noktası, Jeneratör, Seyir bankı
- **Park etmiş taşıtlar (24):** Mavi uzun yol tırı, Kırmızı perdeli tır, Soğuk zincir tırı, Turuncu tanker tır, Araba taşıyan tır, Sarı yol yardım aracı, Turuncu yol bakım kamyonu, Yol silindiri, Asfalt serme makinesi, Kırmızı şehirler arası otobüs, Beyaz yeşil otobüs, Mavi şeritli karavan, Sarı kamp minibüsü, Turuncu servis minibüsü, Levha taşıyan pikap, Bagajlı mavi pikap, Beyaz yol devriye cipi, Yeşil spor motosiklet, Çantalı tur motosikleti, Trafik haber helikopteri, Yol kazı kepçesi, Turkuaz coupe, Bagajlı steyşın, Sarı küçük araba
- **Doğa (21):** Yol çınarı, Ihlamur, Sarı akçaağaç, Kızıl akçaağaç, Rüzgâr kavağı, Kavak sırası, Şev çamı, Çam öbeği, Fıstık çamı, Zeytin ağacı, Budanmış çalı çiti, Pembe zakkum, Ayçiçeği tarlası, Lavanta sıraları, Buğday tarlası, Şev çiçekleri, Şev otu, Ağlı kaya yarması, Şev kayası, Dere ve taş menfez, Çiçekli tepecik
- **Manzara (11):** Yeşil sıradağ, Gergin halatlı viyadük, Rüzgâr tarlası sırtı, Gökdelenli şehir ufku, Düğüm kavşak, Tünelli dağ, Renkli tarla tepeleri, Güneş kulesi ve ayna tarlası, Yapım halindeki viyadük, Hız stadyumu, Mavi sarı balon

### Kanyon listesi (128 model)
- **Araçlar (5):** Uçurum coupe, Çakal, Demiryolu klasiği, Yarık ralli, Denge kaması
- **Binalar (12):** Kanyon tren istasyonu, Yalancı alınlıklı kasaba dükkânı, Balkonlu kanyon oteli, Kayaya oyulmuş evler, Baraj santrali, Teleferik istasyonu, Köprü bekçisi kulübesi, Lokomotif hangarı, Tren su kulesi, Ahşap kanyon tribünü, Cam seyir terası, Rafting evi
- **Yol kenarı (58):** Kızıl taş korkuluk, Ahşap yol korkuluğu, Traversten duvar, Ray parçası, Ray makası, Ray sonu tamponu, Hemzemin geçit bariyeri, Tren sinyal direği, Yeşil buharlı lokomotif, Kırmızı yük vagonu, Sarı tanker vagon, Tomruk vagonu, Yeşil yolcu vagonu, Çiçek açmış eski vagon, Kereste demiryolu köprüsü, Kırmızı çelik köprü takı, Yolu aşan kızıl kaya kemeri, Kütük start takı, Kütük yön levhaları, Taş düşme levhası, Uçurum levhası, Tren geçidi levhası, Kütük yol lambası, Demir demiryolu feneri, Demiryolu telgraf direği, Ahşap yük vinci, Kütük istifi, Saman balyası duvarı, Ahşap fıçılar, Viraj aynası, Baraj cebri borusu, Baraj kapağı çarkı, Kano rafı, Kanyon kamp çadırı, Fosilli kaya, Üst üste denge taşları, Rafting botu, Kanyon çelik bariyer, Beton yol duvarı, Viraj okları, 3. viraj levhası, 6. viraj levhası, 9. viraj levhası, Şişme etap takı, Çit arkasındaki izleyiciler, Flamalı izleyiciler, Küçük tribündeki izleyiciler, Bayraklı görevli, Yayın kameramanı, Zaman kontrol kulübesi, Ayaklı ışıldak, Etap bayrakları, Dev yarış ekranı, Yol konileri, Boyalı lastik duvarı, Yangın söndürme noktası, Jeneratör, Seyir bankı
- **Park etmiş taşıtlar (20):** Turkuaz açık cip, Turuncu keşif cipi, Bot taşıyan minibüs, Kızıl kamp minibüsü, Krem tur otobüsü, Turuncu şeritli karavan, Tomruk taşıyan tır, Kızıl kaya kamyonu, Mavi su kamyonu, Kanolu pikap, Saman balyalı pikap, Zeytin yeşili arazi aracı, Turkuaz dört teker, Krem gezgin motosikleti, Kanyon turu helikopteri, Kızıl klasik coupe, Ahşap yanlı steyşın, Turuncu kepçe, Turuncu dizel lokomotif, El pompalı ray aracı
- **Doğa (21):** Kıvrık ardıç, Yuvarlak ardıç, Dere kavağı, Sarı dere kavağı, Kanyon çamı, Genç kanyon çamı, Çam öbeği, Kuru ardıç, Kanyon agavları, Frenk inciri, Mor adaçayı, Kanyon otu, Kızıl kanyon çiçekleri, Kızıl kaya, Katmanlı kanyon kayası, Kanyon duvarı, Kaya kuleleri, Kanyon denge taşı, Pencere kaya, Turkuaz kanyon deresi, Kanyon şelalesi
- **Manzara (12):** Kızıl kanyon sıradağı, Dev kızıl kanyon, Kemer baraj, Kırmızı çelik kemer köprü, Buharlı tren köprüsü, Dev denge taşı, Kızıl kaya kuleleri, At nalı dönemeci, İkiz dev kaya kemeri, Uçurum kasabası, Kanyon şelalesi, Turuncu turkuaz balon

### Metropol listesi (119 model)
- **Araçlar (5):** Sağanak GT, Son metro sedanı, Çatı kedisi, Gece ekspresi, Cam gövdeli prototip
- **Binalar (12):** Art deco kule, Burgulu cam kule, Yükseltilmiş metro durağı, Işıklı büyük tiyatro, Saat kuleli merkez gar, Sütunlu kent müzesi, Cam tonozlu pasaj, Çatısı su depolu blok, Yangın merdivenli blok, Dev ekranlı ofis, Sarmal rampalı otopark, Şehir içi tribünü
- **Yol kenarı (52):** Yolu aşan metro köprüsü, Camlı yaya üst geçidi, Işıklı bulvar takı, Metro merdiveni girişi, Buhar tüten ızgara, Turuncu beyaz buhar bacası, Su birikintileri, Meydan fıskiyesi, Pirinç sokak saati, Camlı otobüs durağı, Yeşil büfe, Şemsiyeli insanlar, Tenteli kaldırım kafesi, Çift kollu bulvar lambası, Art deco sokak feneri, Işıklı reklam totemi, Işıklı kahve tabelası, Işıklı sinema tabelası, Işıklı müzik tabelası, Pirinç koşucu heykeli, Pirinç dünya küresi, Bulvar saksıları, Su baskını bariyeri, Kum torbaları, Sarı su pompası, Askılı trafik ışığı, Su fışkırtan musluk, Posta kutusu ve gazetelik, Paylaşımlı bisikletler, Kafesli anten direği, Izgaralı sokak ağacı, Metropol çelik bariyer, Beton yol duvarı, Viraj okları, 1. viraj levhası, 4. viraj levhası, 10. viraj levhası, Şişme etap takı, Çit arkasındaki izleyiciler, Flamalı izleyiciler, Küçük tribündeki izleyiciler, Bayraklı görevli, Yayın kameramanı, Zaman kontrol kulübesi, Ayaklı ışıldak, Etap bayrakları, Dev yarış ekranı, Yol konileri, Boyalı lastik duvarı, Yangın söndürme noktası, Jeneratör, Seyir bankı
- **Park etmiş taşıtlar (20):** İki katlı kırmızı otobüs, Sarı taksi, Turkuaz taksi, Mor küçük araba, Beyaz küçük araba, Yeşil steyşın, Lacivert coupe, Turkuaz tramvay, Metro vagonu, Sarı lacivert şehir otobüsü, Elektrikli yeşil otobüs, Turuncu kurye minibüsü, Mor servis minibüsü, Su çeken kanal kamyonu, Yeşil temizlik kamyonu, Pembe dağıtım kamyonu, Yol yıkama aracı, Kutulu kurye motosikleti, Mor şehir motosikleti, Beyaz yol yardım aracı
- **Doğa (18):** Bulvar çınarı, Işıl yeşil ıhlamur, Altın sarısı mabet ağacı, Kızıl akçaağaç, Pembe kiraz ağacı, Mor jakaranda, Koyu park çamı, Sütun selvi, Selvi perdesi, Saksıda top ağaç, Budanmış şimşir çit, Ortanca çalısı, Lale tarhı, Süs otu, Ağaçlı park adası, Nilüferli park gölü, Dikey bahçe duvarı, Park kayası
- **Manzara (12):** Mavi sıradağ, Art deco kent silueti, Bulutlara giren cam kule, Lacivert körfez köprüsü, Işıklı dev dönme dolap, Dev kemerli stadyum, Üst üste metro hatları, Saat kuleli kent sarayı, Tepedeki TV kulesi, Kent parkı ve göl, Yelken biçimli ikiz kuleler, Lacivert sarı balon

### Sanayi listesi (127 model)
- **Araçlar (5):** Pres hatch, Örs, Kaynak kaması, Vardiya sedan, Turbo GT
- **Binalar (12):** Testere çatılı tuğla fabrika, Çelikhane, Enerji santrali, Rafineri ünitesi, Silo sahası, Trafo merkezi, Mavi çelik depo, Camlı tesis ofisi, Köprülü kreyn sahası, Kareli su kulesi, Çelik iskele tribün, Hurda ve geri dönüşüm tesisi
- **Yol kenarı (57):** Yolu aşan boru köprüsü, Kreyn start takı, Yolu aşan konveyör, Renkli boru dirsekleri, Kırmızı çarklı dev vana, Buhar kaçıran boru, Basınç göstergeleri paneli, Küre tank, Turuncu bantlı tank, Yatık basınç tankı, Çimento silosu, Dev çelik yay, Dişli heykeli, Turuncu robot kol, Sac rulolar, Kafesli sıvı bidonları, Kimya varilleri, Gaz tüpü kafesi, Kutulu konveyör, Eğik konveyör ve moloz, Çelik kat iskelesi, Gaz meşalesi, Kırmızı bantlı bacalar, Soğutma fanları, Bobinli trafo, Kafes enerji direği, Sanayi yol lambası, Projektör direği, Elektrik tehlikesi levhası, Yanıcı madde levhası, Asılı yük levhası, Bariyerli giriş kulübesi, Paletli yükler, Merdivenli platform, Erimiş metal potası, Devrilmiş baca parçası, Sanayi çelik bariyer, Beton yol duvarı, Viraj okları, 2. viraj levhası, 6. viraj levhası, 9. viraj levhası, Şişme etap takı, Çit arkasındaki izleyiciler, Flamalı izleyiciler, Küçük tribündeki izleyiciler, Bayraklı görevli, Yayın kameramanı, Zaman kontrol kulübesi, Ayaklı ışıldak, Etap bayrakları, Dev yarış ekranı, Yol konileri, Boyalı lastik duvarı, Yangın söndürme noktası, Jeneratör, Seyir bankı
- **Park etmiş taşıtlar (21):** Parlak kimya tankeri, Sac rulo taşıyan tır, Çimento silobası, Sarı beton mikseri, Turuncu damperli kamyon, Sarı mobil vinç, Tesis itfaiyesi, Sarı forklift, Turuncu forklift, Tekerlekli yükleyici, Mavi kepçe, Vardiya minibüsü, Sarı servis otobüsü, Kaynak takımlı pikap, Boru taşıyan pikap, Turuncu tesis cipi, Kırmızı küçük araba, Mavi steyşın, Sarı motosiklet, Sarı manevra lokomotifi, Beyaz tanker vagon
- **Doğa (20):** Fabrika çınarı, Yol akasyası, Sararan ıhlamur, Pas rengi meşe, Fabrika kavağı, Kavak perdesi, Koyu çam, Çam öbeği, Destekli fidan, Yaban çalısı, Fabrika leylağı, Tel örgü otu, Devedikenleri, Yol kenarı papatyaları, Toprak ve kum yığını, Beton moloz, Gri kaya, Beton su kanalı, Arıtma havuzu, Sarmaşıklı tuğla duvar
- **Manzara (12):** Mavi yeşil sıradağ, Dev rafineri, Dev soğutma kuleleri, Yüksek fırınlar, Silo şehri, Trafo tarlası, Küre tank sahası, Kırmızı kaldırma köprüsü, Tuğla bacalar ve fabrikalar, Hammadde dağları ve konveyörler, Dev sarı köprü vinci, Sarı siyah balon

### Maden listesi (125 model)
- **Araçlar (5):** Cevher coupe, Damar avcısı, Granit steyşın, Ocakbaşı kamyoneti, Elmas kama
- **Binalar (12):** Çift çarklı kuyu kulesi, Cevher kırıcı, Cevher eleme tesisi, Kamyon yükleme siloları, Dev makine hangarı, Kirişli ocak ağzı, Yakıt deposu, Maden kontrol merkezi, Maden treni deposu, Madenci dükkânı, Kütük ve çelik tribün, Kristal kubbeli maden müzesi
- **Yol kenarı (56):** Yolu aşan cevher konveyörü, Kirişli maden tüneli, Çift çarklı start takı, Altın dolu maden arabası, Bakır dolu maden arabaları, Kömür dolu maden arabası, Maden rayı, Devrilmiş maden arabası, Turkuaz kristal damarı, Mor ametist damarı, Altın damarlı kaya, Renkli cevher yığınları, Ocak projektör direği, Kütük ocak lambası, Ahşap elektrik direği, Kazma, kürek ve baret, Bronz madenci heykeli, Dev kasnak heykeli, Dev damper lastiği, Cevher konveyörü, Sondaj kulesi, Makaralı su kuyusu, Fıçı ve kasalar, Halat makaraları, Mavi hava kompresörü, Ocak çalışması levhası, Kaya düşmesi levhası, Damper çıkışı levhası, Kütük yön levhaları, Baretli madenciler, Kütük ocak korkuluğu, Kereste iskele, Cevher kantarı, Sarı havalandırma borusu, Dev kazıcı kovası, Maden çelik bariyer, Beton yol duvarı, Viraj okları, 3. viraj levhası, 5. viraj levhası, 8. viraj levhası, Şişme etap takı, Çit arkasındaki izleyiciler, Flamalı izleyiciler, Küçük tribündeki izleyiciler, Bayraklı görevli, Yayın kameramanı, Zaman kontrol kulübesi, Ayaklı ışıldak, Etap bayrakları, Dev yarış ekranı, Yol konileri, Boyalı lastik duvarı, Yangın söndürme noktası, Jeneratör, Seyir bankı
- **Park etmiş taşıtlar (20):** Sarı dev maden damperi, Turkuaz dev maden damperi, Turuncu dev damper, Kırmızı dev kazıcı, Sarı paletli dozer, Turkuaz paletli kepçe, Turuncu dev yükleyici, Mavi delgi makinesi, Sarı greyder, Toz bastıran su kamyonu, Kırmızı yakıt kamyonu, Bakır cevheri kamyonu, Makine parçası taşıyan tır, Bayraklı sarı pikap, Beyaz ocak cipi, Madenci servis minibüsü, Kırmızı dört teker, Sarı maden treni, Cevher vagonu, Turuncu ocak helikopteri
- **Doğa (20):** Ocak çamı, Genç çam, Çam öbeği, Sarı huş, Turuncu meşe, Yayla ağacı, Rüzgârda eğilmiş ardıç, Kuru ağaç, Yayla çalısı, Mor funda, Ocak otu, Turuncu yayla çiçekleri, Cevherli kaya, Ocak basamağı, Renkli kaya kuleleri, Kaya döküntüsü, Altın damarlı kaya duvarı, Turkuaz ocak gölü, Bakır yeşili dere, Çimenli atık tepesi
- **Manzara (12):** Pas rengi sıradağ, Dev açık ocak, Kova çarklı dev kazıcı, Üç dev kuyu kulesi, Gökkuşağı renkli maden dağı, Dev kristal zirve, Konveyör vadisi, Altın damarlı dağ, Kademeli eleme şehri, Cevher treni köprüsü, Renkli madenci kasabası, Turuncu turkuaz balon

### Yeraltı listesi (124 model)
- **Araçlar (5):** Fenerci hatch, Ametist coupe, Sarkıt steyşın, Obruk kamyoneti, Yeraltı ışığı prototipi
- **Binalar (12):** Kayaya oyulmuş büyük kapı, Su çarklı değirmen, Kristal çatılı müze, Mağara oteli, Kafesli maden asansörü, Mantar çatılı evler, Yer altı kayıkhanesi, Fener dükkânı, Mağara keşif üssü, Kubbeli sıcak su hamamı, Kaya basamaklı tribün, Işıklı kaya kule evler
- **Yol kenarı (56):** Dev kristal kemer, Sarkıtlı kaya köprüsü, Fenerli ahşap start takı, Işıyan turkuaz mantarlar, Işıyan mor mantarlar, Işıyan kehribar mantarlar, Dev ışıklı mantar, Turkuaz kristal öbeği, Mor kristal öbeği, Pembe kristal öbeği, Kristal başlı yol lambası, Kütük fener direği, Bakır üçlü fener, Ahşap su çarkı, Buhar tüten gayzer, Basamaklı sıcak su havuzları, Kayadan dökülen su, Kristal dolu maden arabası, Ametist dolu maden arabası, Makas kollu ray, Kristal dolu sandık, Fenerli kayık, Halat köprü, Baş lambalı mağaracılar, Mağara kampı, Dönen kristal küre heykeli, Fıçı, kasa ve fener, Vanalı bakır boru hattı, Su altında kalan yol levhası, Sarkıt düşmesi levhası, Kristal koridoru levhası, Kütük yön levhaları, Fenerli kütük korkuluk, Damlataş perde, Dev ammonit fosili, Yer altı çelik bariyer, Beton yol duvarı, Viraj okları, 3. viraj levhası, 5. viraj levhası, 8. viraj levhası, Şişme etap takı, Çit arkasındaki izleyiciler, Flamalı izleyiciler, Küçük tribündeki izleyiciler, Bayraklı görevli, Yayın kameramanı, Zaman kontrol kulübesi, Ayaklı ışıldak, Etap bayrakları, Dev yarış ekranı, Yol konileri, Boyalı lastik duvarı, Yangın söndürme noktası, Jeneratör, Seyir bankı
- **Park etmiş taşıtlar (20):** Turkuaz keşif cipi, Açık mağara cipi, Mor arazi aracı, Kristal taşıyan pikap, Kırmızı bakım pikabı, Kristal kamyonu, Dik kuleli sondaj kamyonu, Temiz su tankeri, Su çarkı taşıyan tır, Mağaracılar minibüsü, Turkuaz kamp minibüsü, Turuncu dört teker, Mor dört teker, Sarı arazi motosikleti, Cam kubbeli keşif kapsülü, Sarı araştırma dalgıcı, Turkuaz kristal treni, Kırmızı ametist treni, Kollu drezin, Kırmızı keşif teknesi
- **Doğa (20):** Büyük dikit, Dikit öbeği, Kireçli açık dikit, Mağara sütunu, Kireçli ince sütunlar, Işıklı turkuaz ağaç, Mor mağara ağacı, Obruk altı ağacı, Sarmaşıklı kaya, Mağara eğreltisi, Ağaç eğrelti, Işıyan çan çiçekleri, Işıklı yosun öbeği, Turkuaz mağara otu, Mağara kayası, Kaya döküntüsü, Kristal damarlı duvar, Yosunlu kaya basamağı, Işıklı yer altı göleti, Yer altı deresi
- **Manzara (11):** Yosunlu mağara duvarı, Kristal katedral, Büyük yer altı şelalesi, Gün ışığı alan obruk bahçesi, Dev su çarkları, Dev mantar ormanı, Işıklı kaya şehri, Gayzer vadisi, Damlataş salonu, Dev ametist geotu, Fenerli uçurum köprüsü

### Neon listesi (127 model)
- **Araçlar (5):** Lazer kama, Gece yarısı GT, Turkuaz gece hatch'i, Mor ötesi sedan, Yüksek gerilim prototipi
- **Binalar (12):** Üç kademeli neon kule, Işık bantlı yuvarlak kule, Işıklı erişte evi, Oyun salonu, Kapsül otel, Veri merkezi, Trafo istasyonu, Gece çarşısı, Neon yarış garajı, Dalgalı cepheli müzik kulübü, Işık çizgili ofis kulesi, Işıklı gece tribünü
- **Yol kenarı (58):** Üçlü ışık halkası kapısı, Işık çerçeveli start takı, Işıklı yaya üst geçidi, Lazer çiti, Holo araba tabelası, Holo yıldız tabelası, Holo şimşek tabelası, Işıklı erişte tabelası, Işıklı oyun tabelası, Işıklı kahve tabelası, Işıklı palmiye tabelası, Işıklı robot tabelası, Üst üste dikey tabelalar, Işıklı otomatlar, Kıvılcımlı bobin, Işıklı erişte tezgâhı, Robot kollu kahve büfesi, Çift çubuklu neon lamba, Halka başlı lamba, Kâğıt fenerli direk, Kablolu trafo direği, Dron park direği, Işıklı temizlik robotu, Şemsiyeli gece yürüyüşçüleri, Paylaşımlı scooter istasyonu, Kavisli dev ekran, Işık şeritli saksılar, Işıklı bekleme bankı, Holo ekranlı durak, Hızlı şarj istasyonu, Işık halkalı küre heykeli, Kırmızı kemerli çarşı kapısı, Işıklı viraj oku, Yüksek gerilim levhası, Lazer çiti levhası, Işıklı yön okları, Pembe ışıklı buhar ızgarası, Neon çelik bariyer, Beton yol duvarı, Viraj okları, 3. viraj levhası, 5. viraj levhası, 8. viraj levhası, Şişme etap takı, Çit arkasındaki izleyiciler, Flamalı izleyiciler, Küçük tribündeki izleyiciler, Bayraklı görevli, Yayın kameramanı, Zaman kontrol kulübesi, Ayaklı ışıldak, Etap bayrakları, Dev yarış ekranı, Yol konileri, Boyalı lastik duvarı, Yangın söndürme noktası, Jeneratör, Seyir bankı
- **Park etmiş taşıtlar (20):** Sarı gece taksisi, Mor gece taksisi, Turkuaz küçük araba, Pembe küçük araba, Beyaz gece coupe'si, Lacivert steyşın, Işık şeritli gece otobüsü, Parti otobüsü, Erişte dağıtım minibüsü, Turkuaz kurye minibüsü, Ekranlı reklam kamyonu, Veri taşıyan kasa kamyonu, Gece temizlik kamyonu, Işık çizgili gece tırı, Pembe gece motosikleti, Sarı kurye motosikleti, Tek tekerli elektrikli motor, Cam kapsül şehir aracı, Işıklı üç tekerli taksi, Tepe lambalı çekici
- **Doğa (20):** Pembe kiraz ağacı, Eğik kiraz ağacı, Işık sarılı palmiye, İkiz ışıklı palmiye, Mor şehir ağacı, Koyu yeşil cadde ağacı, Amber sokak ağacı, Bambu öbeği, Işıklı saksıda dev bonsai, Işık borusundan ağaç, Işıklı dev çiçekler, Işıklı saksıda top ağaç, Işık halkalı selvi, Işıklı budanmış çit, Pembe çiçekli çalı, Süs otu, Işıklı su bahçesi, Işık çizgili park kayası, Işıklı dikey bahçe, Koyu şehir çamı
- **Manzara (12):** Mor gece sıradağı, Holo kule, Neon kent silueti, Işıklı basamaklı piramit, Dev ışık halkası, Üst üste ışıklı yollar, Veri kuleleri, Yıldırım bobinli santral, Gökte yüzen holo balina, İkiz sarmal kule, Işık telli köprü, Işık şeritli gece balonu

### Uzay listesi (129 model)
- **Araçlar (5):** Yörünge prototipi, Turkuaz astro coupe, Sarı gezegen aracı, Bulutsu kaması, Kızıl gezegen vagonu
- **Binalar (12):** Üçlü yaşam kubbesi, İçi ağaçlı bahçe kubbesi, Silindir modüllü üs, Kavisli gezici garajı, Uçuş kontrol kulesi, Teleskoplu gözlemevi, Küre tanklı yakıt kompleksi, Vinçli kargo terminali, Halka biçimli araştırma merkezi, Kat kat yörünge oteli, Işıklı çekirdekli enerji merkezi, Cam kubbeli tribün
- **Yol kenarı (57):** Yolu saran istasyon halkası, Modül kuleli start takı, Cam tüp üst geçit, Renkli yakıt borulu köprü, El sallayan astronotlar, Altın astronot heykeli, Güneş paneli, Üçlü güneş paneli dizisi, Çiçek biçimli güneş paneli, Küçük çanak anten, Büyük çanak anten, Işıklı haberleşme direği, Renkli kargo kasaları, Oksijen tankları, Ayaklı yakıt küresi, Işıklı iniş alanı, Müze roketi, Gezegen bayrakları, Kıvrık başlı uzay lambası, Küre başlı lamba, Üç başlı projektör direği, Işıklı yol dikmeleri, Kollu keşif robotu, Yük vinci, Kavisli dinlenme bankı, Cam fanuslu bitkiler, Kubbeli mekik durağı, Halkalı gezegen heykeli, Yörünge haritalı ekran, Göktaşı düşebilir levhası, Düşük yer çekimi levhası, İniş alanı levhası, Renkli yön okları, Kapsül büfe, Kristal örneği vitrini, Düşmüş göktaşı, Uzay çelik bariyer, Beton yol duvarı, Viraj okları, 4. viraj levhası, 1. viraj levhası, 6. viraj levhası, Şişme etap takı, Çit arkasındaki izleyiciler, Flamalı izleyiciler, Küçük tribündeki izleyiciler, Bayraklı görevli, Yayın kameramanı, Zaman kontrol kulübesi, Ayaklı ışıldak, Etap bayrakları, Dev yarış ekranı, Yol konileri, Boyalı lastik duvarı, Yangın söndürme noktası, Jeneratör, Seyir bankı
- **Park etmiş taşıtlar (19):** Turuncu kapalı gezgin, Turkuaz kapalı gezgin, Sarı kurtarma gezgini, Çanaklı ay arabası, Yük taşıyan ay arabası, Altın kaplama iniş aracı, Turkuaz iniş aracı, Yolcu mekiği, Kargo kutulu taşıyıcı, Yakıt küresi taşıyan araç, Yaşam modülü taşıyan araç, Kristal taşıyan araç, Park etmiş keşif dronu, Paletli toprak kazıcı, Krater dozeri, Ekip minibüsü, İstasyon servis kamyonu, Mor krater ATV'si, Beyaz yörünge motosikleti
- **Doğa (21):** Mor küre ağacı, Mercan rengi ağaç, Turkuaz ağaç, Kat kat şemsiye ağacı, Sarmal uçlu bitki, Işıklı balon bitkiler, Dallı mercan bitkisi, Turkuaz boğumlu kaktüs, Mor çayır otu, Mercan çalı, Turkuaz çiçekli çalı, Dev yapraklı bitki, Turkuaz gezegen kristali, Pembe gezegen kristali, Mor gezegen kristali, Küçük krater, Kızıl kaya öbeği, Mor sivri kayalar, Kızıl kaya kemeri, Işıklı gezegen gölü, Buz gayzeri
- **Manzara (15):** Mor gezegen sıradağı, Halkalı gezegenin doğuşu, Kubbe şehir, Kristalli dev krater, Güneş kulesi ve panel tarlası, Dev çanaklar vadisi, Dev yakıt küreleri, Gökte dönen halka istasyon, Kargo tüpleri ve rıhtım, Göktaşı yağmuru, Keşif roketi fırlatma rampası, Göğe uzanan uzay asansörü, Gökte halkalı gezegen, Gökte mor gezegen ve ayı, Gökte turkuaz gezegen

### Yarış Pisti listesi (111 model)
- **Araçlar (5):** Pist GT'si, Turing sedanı, Kupa hatchi, Dayanıklılık prototipi, Klasik yarışçı
- **Binalar (18):** Ana tribün, Kavisli viraj tribünü, Çim tepe tribünü, Pit binası, Yarış kontrol kulesi, Basın merkezi, Pist kulübü, Yarış müzesi, Takım hangarı, Teknik kontrol alanı, Sağlık merkezi, Giriş kapısı, Pist lokantası, Pist oteli, Kart salonu, Eski atölye, Yakıt sahası, Şampiyonlar anıtı
- **Yol kenarı (41):** Start ışıkları, Dev pist ekranı, Canlı sıralama panosu, Hoparlör direği, Bayrakçı platformu, 1. viraj tabelası, 4. viraj tabelası, 7. viraj tabelası, Pist haritası panosu, Pit panosu, Pit duvarı komuta masası, Lastik arabası, Isıtıcılı lastik takımı, Takım dolabı, Pit hava kolu, Pit krikosu, Yakıt dolum kulesi, Kask ve tulum askısı, Bilet kulübesi, Taraftar ürünleri tezgâhı, Dondurma tezgâhı, Sosisli tezgâhı, Piknik masası, Seyyar tuvaletler, Işık jeneratörü, Kablo makarası, İzleyici bariyeri, Çit önündeki izleyiciler, Fotoğrafçılar, Pit ekibi, Dev lastik heykeli, Hız heykeli, Şişme sponsor takı, Pist saati, Yağ varilleri, Ölçüm arabası, Takım dinlenme çadırı, Şeritli kum torbaları, Kum havuzu tırmığı, Damalı bitiş panosu, Dönen pano kulesi
- **Park etmiş taşıtlar (15):** Takım tırı, Atölye tırı, Karavan ev, Öncü araç, Sağlık aracı, Vinçli kurtarma aracı, Pist süpürgesi, Traktör, Forklift, Golf arabası, Görevli arabası, Dört teker görevli aracı, Araç taşıma römorku, Yayın kamyonu, Yayın helikopteri
- **Doğa (21):** Meşe, Ihlamur, Kayın, Huş, Kavak, Kavak sırası, Genç çam, Yüksek çam, Çam öbeği, Kızıl akçaağaç, Altın yapraklı ağaç, Koru öbeği, Uzun çalı sırası, Sarı çiçekli çalı, Budanmış uzun çit, Renkli çiçek yatağı, Çim tepe, Çim set ve lastik sırası, Çayır otu, Yosunlu kaya, Süs göleti
- **Manzara (11):** Yeşil tepeler, Ormanlı yamaç, Uzak sıradağ, Karşı düzlük tribünü, Dönme dolap, Tepedeki kasaba, Rüzgâr gülleri, Zeplin, Gösteri uçakları, Seyir kulesi, Uzak göl ve kıyısı

### Kar listesi (121 model)
- **Araçlar (5):** Ralli coupesi, Etap vagonu, Kuyruk motorlu kış coupesi, Çivili hatchback, Buz pisti prototipi
- **Binalar (19):** Dağ evi, Kayak oteli, Teleferik istasyonu, Tomruk kulübe, Kırmızı ve sarı kasaba evleri, Yamaç kahvesi, Kayak kiralama, Buz sarayı, Kasaba çan kulesi, Ralli servis garajı, Kar aracı hangarı, Dağ gözlemevi, Meteoroloji istasyonu, Kar tribünü, Etap merkezi, Üçgen dağ evi, Kırmızı ambar, Kereste atölyesi, İglo köyü
- **Yol kenarı (45):** Telesiyej direği, Kar üretme fanı, Kar perdesi çiti, Kar ölçüm direği, Kar direği sırası, Sıkışmış kar duvarı, Buz blok duvarı, Karlı saman balyaları, Karlı lastik yığını, Ahşap yön levhaları, 2. viraj levhası, 5. viraj levhası, 8. viraj levhası, Kaygan yol levhası, Ahşap etap takı, Buz kemeri, Buzdan yarış arabası, Buzdan kartal, Buzdan kupa, Ateş çukuru ve kütük oturaklar, Dış mekân ısıtıcısı, Dağ yolu lambası, Karlı bank, Kayak rafı, Ahşap kızaklar, Karlı odun istifi, Tomruk yığını, Ralli servis çadırı, Sıcak çikolata tezgâhı, Sıcak çorba tezgâhı, Bere ve eldiven tezgâhı, Kar setindeki izleyiciler, Bayrak sallayan izleyiciler, Kar üstünde kameraman, Kayakçılar, Dağ kurtarma noktası, Yol tuzu sandığı, Ayaklı ışık jeneratörü, Rüzgâr ölçüm direği, Çığ tutucu, Ahşap yaya köprüsü, Donmuş çeşme, Meydan saati, Çitli karlı bahçe, Sergilenen teleferik kabini
- **Park etmiş taşıtlar (16):** Kar küreme kamyonu, Yol tuzu kamyonu, Kereste kamyonu, Kar ezme aracı, Kar motosikleti, Mavi kar motosikleti, Kış arazi aracı, Dağ kurtarma kamyoneti, Otel minibüsü, Kış karavanı, Kasalı kamyonet, Burunlu eski otobüs, Kayak raflı steyşın, Küçük kasaba arabası, Yük kızağı römorku, Dağ kurtarma helikopteri
- **Doğa (25):** Karlı çam, Genç karlı çam, Ulu karlı çam, Mavi ladin, İnce ladin, Karlı çam öbeği, Karlı çam sırası, Karlı çıplak ağaç, Ulu çıplak meşe, Kış huşu, Karlı ardıç, Kuru çalı, Kardan çıkan ot, Karlı kütük, Devrik karlı gövde, Kar yığını, Kar tepesi, Rüzgâr kar dalgası, Karlı kaya, Dev karlı kaya, Buz kristalleri, Buz bloğu, Donmuş şelale, Donmuş gölet, Kış korusu
- **Manzara (11):** Karlı sıradağ, Sivri zirve, Buzullu dağ, Çamlı karlı yamaç, Buzul duvarı, Teleferik hattı, Yamaçtaki kayak kasabası, Dev donmuş şelale, Doğal buz kemeri, Zirvedeki gözlemevi, Sıcak hava balonu

### Dağ listesi (132 model)
- **Araçlar (5):** Zirve tırmanıcısı, Kaya keçisi hatchback, Viraj ustası sedan, Tırmanış prototipi, Klasik geçit GT'si
- **Binalar (14):** Geçit hanı, Yayla evi, Taş tünel ağzı, Teleferik istasyonu, Verici istasyonu, Kaya üstü şapel, Uçurum seyir terası, Dağ yolu garajı, Yamaç tribünü, Dağ su deposu, Zirve oteli, Dağcı barınağı, Yayla peynircisi, Yol bakım istasyonu
- **Yol kenarı (56):** Taş yol korkuluğu, Çelik yol bariyeri, Ahşap yol bariyeri, Firkete okları, Viraj aynası, 1. kilometre taşı, 5. kilometre taşı, 8. kilometre taşı, 3. firkete levhası, 6. firkete levhası, 9. firkete levhası, Taş düşebilir levhası, Dik yokuş levhası, Dağ keçisi levhası, Geçit yön levhaları, Taş ayaklı geçit takı, Kaya kemeri, Şişme etap takı, Dağ yolu lambası, Taş ayaklı fener, Enerji nakil direği, Teleferik direği ve kabin, Çelik ağlı yamaç, Düşmüş kayalar, Taş kartal heykeli, Geçit çanı, Taş dağ çeşmesi, Kayadaki dağ keçisi, Beyaz keçiler, Çanlı yayla ineği, Koyun sürüsü, Çoban köpeği, Dağ sincapları, Dağcı çadırları, Tırmanış kayası, Kayalardaki izleyiciler, Taş duvardaki izleyiciler, Çan çalan izleyiciler, Bayraklı görevli, Yamaçtaki kameraman, Zaman kontrol kulübesi, Ayaklı ışıldak, Saman balyaları, Yuvarlak ot balyaları, Çatılı odunluk, Yayla çiti, Etap bayrakları, Geçit bayrak ipi, Üst üste yol taşları, Seyir bankı, Manzara dürbünü, Dağ bisikletleri, Yol tuz kutusu, Ses ve ekran kulesi, Yol konileri, Kurtarma pisti
- **Park etmiş taşıtlar (23):** Camlı tur otobüsü, Sarı geçit otobüsü, Kaya taşıyan kamyon, Yayla süt tankeri, Yol bakım kamyonu, Lacivert uzun yol tırı, Dağ kurtarma cipi, Üstü açık yayla cipi, Ot yüklü pikap, Bisiklet taşıyan pikap, Mavi kamp minibüsü, Kırmızı şeritli karavan, Çatı çadırlı arazi evi, Gezi motosikleti, Mavi yol motosikleti, Dağ dört tekeri, Dağ kurtarma helikopteri, Yol açma kepçesi, Kaya dozeri, Krem klasik coupe, Yeşil steyşın, Kırmızı küçük araba, Yayla traktörü
- **Doğa (22):** Sivri ladin, Geniş ladin, Genç ladin, Altın karaçam, Kızıl karaçam, Ladin öbeği, Kızıl karaçam korusu, Rüzgâra eğik dağ çamı, Sarı titrek kavak, Bodur ardıç, Orman gülü, Yayla çiçekleri, Dağ otu, Dağ kayası, Sivri kaya, Kaya perdesi, Üstünde çam biten kaya, Kaya şelalesi, Taşlı dağ deresi, Devrik çam, Küçük taş kemer, Yosunlu dağ kayası
- **Manzara (12):** Geçit sıradağı, Karlı sivri zirve, Kıvrılan geçit yolu, Yüksek yol viyadüğü, Dağ gölü, Kaya iğneleri, Verici zirvesi, İkiz dev şelale, Bulut denizi, Kayadaki eski kale, Uçurum asma köprüsü, Kırmızı çizgili balon
