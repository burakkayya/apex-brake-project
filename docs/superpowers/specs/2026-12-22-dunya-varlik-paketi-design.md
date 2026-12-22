# Dünya varlık paketi: 13 dünya, 65 araç, 260 bölüm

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
| 8 | Oyuncak Odası | FF4F6D 3D8BFF F2C48D FFF1D6 57C84D | Kurmalı araba, blok kamyon, ahşap yarışçı, plastik itfaiye, teneke roket araba | Blok, kalem, kitap rampa, zar, oyuncak tren, top, kupa, yapboz kemeri | Bol rampa ve daralma |
| 9 | Gökyüzü Adaları | F4F7FF E0A040 7CC46B 7FC8FF E94F64 | Pervaneli yarışçı, kanatçıklı roadster, balon minibüs, bakır coupe, rüzgâr buggy'si | Yüzen kaya, bulut, yel değirmeni, sıcak hava balonu, halat köprü, taş kemer, ağaç | Rampa ağırlıklı, yandan rüzgâr |
| 10 | Perili Kasaba | 6C4AB6 FF8A1F 2E2A3D 1B1A2E 8BFF6A | Hayalet hot rod, cenaze arabası, balkabağı coupe, yarasa kanatlı spor, eski minibüs | Eğri ev, balkabağı, mezar taşı, kuru ağaç, demir çit, gaz lambası, saat kulesi | Sisli, dar |
| 11 | Şeker Diyarı | FF8CC6 8DE0D0 FFE3B0 FFD6EC 7A4A32 | Donut tekerli kupa, külah minibüs, jelibon buggy, çikolata kamyon, macaron spor | Lolipop, şeker bastonu, kurabiye ev, donut kemer, kek, jöle, pamuk şeker ağacı | Zıplatan jöle |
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
| Oyuncak Odası | Blok kulesi yıkılır, domino | Blok kale | Domino, zemberekli kutu, balon, tren, kalem kemeri, plastik top, yapboz duvarı |
| Gökyüzü Adaları | Ada kopar, şimşek | Kanatlı saat kulesi | Rüzgâr türbini, bulut kemeri, bayrak direği, taş sütun, kuş evi, zeplin |
| Perili Kasaba | Saat kulesi çöker | Saat kulesi | Mezar kapısı kemeri, kuyu, kazan, çan, korkuluk, tabut arabası, örümcek ağı |
| Şeker Diyarı | Çikolata seli, pasta çöker | Katlı pasta | Çikolata çeşmesi, waffle kemeri, sakız makinesi, şeker kavanozu, marşmelov, dondurma dağı |
| Uzay | Göktaşı yağmuru, tank patlar | Fırlatma kulesi ve roket | Halka kemer, uydu (döner), gezgin robot, oksijen tankı, krater, kargo kutusu |
| Neon Gece | Elektrik kesilir, kule çöker | Holo kule | Neon kemer, trafo, otomat, uçan tabela (salınır), lazer çiti, kablo direği |
