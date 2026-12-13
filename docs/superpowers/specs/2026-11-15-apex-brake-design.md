# Apex Brake — Tasarım Dokümanı (GDD + Teknik Yol Haritası)

Tarih: 2026-11-15 · Durum: **onaylandı**

İşaretler: **[K]** = kullanıcının verdiği karar. **[Ö]** = Claude'un önerisi/kararı; itiraz edilebilir. Sayısal değerlerin hepsi ilk değerdir, playtest ile ayarlanır.

---

## 1. Amaç

Tek parmakla oynanan, dikey ekranlı, low-poly stilize 3D arcade yarış oyunu (Android + iOS). Oyuncunun tek işi doğru anda, doğru miktarda fren yapmaktır. Oyun "yarış → para kazan → aracı geliştir → tekrar dene" döngüsüyle ilerler ve 10 dünya boyunca sürer.

### Hedefler
- **[K]** One-tap: ekrana basılı tut = fren. Başka kontrol yok.
- **[K]** Dikey ekran, low-poly/stilize görsel, gerçekçilik yok.
- **[K]** Türkçe + İngilizce, yerelleştirme altyapısı ilk günden.
- **[K]** Her dünyanın pisti, araçları, arayüz vurgusu ve sesi tek bir tema olarak uyumlu.
- **[K]** Çevrimdışı oynanabilen kariyer; çevrimiçi multiplayer ve sonsuz mod.
- **[K]** Sunucu maliyeti sıfır (ücretsiz katmanlar).
- **[K]** Önce Çöl dünyasında 10 bölümle çekirdek döngü kanıtlanır; mağaza çıkışı 10 dünya × 10 bölüm.

### Hedef dışı (v1)
- Direksiyon, şerit değiştirme, vites gibi ikinci bir kontrol.
- "Reklamları kaldır" veya başka gerçek para satın alımı **[K]**.
- Sunucu taraflı hile koruması (bkz. §8 riskler).
- Sıralı lig, arkadaş listesi, sohbet.
- Addressables / indirilebilir içerik **[Ö]** (low-poly 10 dünya tek pakete sığar; sığmazsa sonra eklenir).

### Başarısızlık sayılacak durumlar
- Bir dünyanın pisti, aracı veya arayüzü birbirine yabancı durursa.
- Oyuncu neden elendiğini anlamıyorsa (haksız eleme hissi).
- Bölümler ya ilk denemede geçiliyorsa ya da yükseltme almadan hiç geçilemiyorsa.

---

## 2. Değerlendirilen yaklaşımlar

### Çarpışma modeli
| Yol | Özet | Sonuç |
|---|---|---|
| **A — Şerit içi temas** | Araçlar çizgide kalır; pist daralır, şeritler birleşir, temas kurallı hesaplanır. Her cihaz yalnızca kendi aracının tepkisini hesaplar. | **[K] Seçildi.** Bot, hayalet ve canlı yarışta aynı kod çalışır. |
| B — Tam fizik | Rigidbody araçlar, gerçek çarpışma. | Elendi: tek tuş hissi bozulur, canlı yarışta ışınlanma, hayaletle adil çarpışma imkânsız. |
| C — Sadece kariyerde çarpışma | Multiplayer'da araçlar iç içe geçer. | Elendi: iki mod farklı oyun gibi hisseder. |

### Multiplayer altyapısı
- **Unity Gaming Services (Relay + Lobby + Authentication + Cloud Save)** — **[Ö] seçildi.** Hesap ve bulut kayıt zaten UGS'te; tek SDK ailesi.
- Photon Fusion — elendi: ikinci bir servis ve hesap sistemi getirir, ücretsiz eşzamanlı oyuncu sınırı daha düşük.

### Bölüm üretimi
- **Modüler parçalar + bölüm tarifi** — **[K] seçildi.** Sonsuz modu da aynı sistem besler.
- Elle çizilmiş 100 pist — elendi: üretim süresi.

---

## 3. Oynanış

### 3.1 Yarış formatı [K]
- 5 araç: oyuncu + 4 rakip. Aynı hizadan başlar.
- Bölüm süresi 45–60 sn (pist uzunluğu yaklaşık 1650–2100 m; §12.9).
- Arkadan takip kamerası, dikey ekran.

### 3.2 Araç hareketi [Ö]
Araç fizik motoruyla değil, pist çizgisi üzerinde hesapla ilerler. Durumu üç sayıdır: pist üzerindeki mesafe, hız, yanal konum (şerit).
- Ekrana dokunulmuyorsa: `ivme` ile `maksimum hız`a kadar hızlanır.
- Basılı tutuluyorsa: sabit fren ivmesiyle yavaşlar (ilk değer: 25 m/s²).
- İlk değerler: maksimum hız 30 m/s, ivme 8 m/s². Yükseltmeler bu ikisini artırır.
- Simülasyon sabit adımlıdır (50 Hz) ve saf C#'tır (MonoBehaviour yok); aynı girdi her cihazda aynı sonucu verir. Bu, hayalet kaydı ve otomatik test için şarttır.

### 3.3 Engeller ve iki kademeli hata [K]
Her viraj/rampa/tümsek parçasının bir **güvenli hız**ı vardır (viraj yarıçapından türetilir, parça verisinde ezilebilir).

| Giriş hızı | Sonuç |
|---|---|
| ≤ güvenli hız | Temiz geçiş |
| güvenli hızın %100–115'i | **Savrulma:** araç dışa kayar, hızının %40'ını kaybeder, komşu şeride taşabilir |
| > %115 | **Çakılma:** araç pistten uçar (sonucu moda göre, aşağıda) |

- **Rampa:** çok hızlı → kontrolsüz uçuş, çakılma. Çok yavaş → boşluğu geçemez, araç düşer. İkisi de çakılma sayılır.
- **Tümsek:** aşırı hızda araç havalanır; inişte savrulma veya çakılma kuralı uygulanır.
- **Çakılmanın sonucu moda göre değişir [K]:**
  - **Kariyer (botlarla):** eleme. Botlar da aynı kuralla elenir.
  - **Multiplayer:** eleme yok. Araç 1,5 sn sonra, engeli yeniden deneyebileceği kadar geride yeniden doğar. Rampada bu mesafe, tam gazla rampanın en düşük atlama hızına ulaşmaya yetecek kadardır (aracın ivmesinden hesaplanır, parça verisinde ezilebilir).
  - **Sonsuz mod:** tur biter.
- Eşik yüzdeleri dünya temasından ayarlanabilir (örn. Kar'da savrulma bandı genişler).

### 3.4 Perfect Brake Boost [K]
Fren, engelin girişine yakın ve hız güvenli hızın %95–100 bandındayken bırakılırsa:
- **Perfect:** 1,5 sn boyunca maksimum hızın %20 üstüne çıkış + görsel/ses/titreşim ödülü.
- **Good** (%85–95 bandı): yarı güçte boost.
- Ödül parası da küçük bir bonus alır. Ayrı NOS tuşu yoktur.

### 3.5 Şerit içi temas [K]
- Pist 5 şeritlidir; her aracın bir ev şeridi vardır.
- **Daralma parçaları** şeritleri birleştirir (5 → 3 → 2). Birleşmeye önde giren şeridi alır; arkadaki sıraya girer. Pist genişleyince herkes ev şeridine döner.
- **Arkadan temas:** arkadaki araç öndekinin hızına düşürülür ve kısa bir sarsıntı yer; öndeki küçük bir itme alır.
- **Yan temas:** savrulan araç komşu şeride taşar; orada araç varsa ikisi de hız kaybeder.
- **Kural:** her cihaz yalnızca kendi aracının temas tepkisini hesaplar. Botlar aynı cihazda olduğundan iki taraf da tepki verir; hayalet ve uzak oyuncu için yalnızca yerel oyuncu tepki verir.

### 3.6 Mini harita [K]
Ekranın sol kenarında ince dikey ilerleme çubuğu: 5 araç ikonu, bitiş çizgisi üstte. Oyuncu ikonu vurgulu.

### 3.7 Botlar [K]
Botlar oyuncuyla aynı simülasyonu kullanır; frene ne zaman basacaklarına ileriye bakarak karar verirler. Her botun profili:
- ivme ve maksimum hız (bölüm zorluğuna göre ölçeklenir),
- fren zamanlama hatası (küçük = usta, büyük = sık savrulur/çakılır),
- risk iştahı (güvenli hıza ne kadar yakın girer).

Her bölümde 4 bot farklı arketiplerden seçilir: usta, dengeli, atak ama hatalı, yavaş. Bazıları elenir, biri zorlayıcıdır.

---

## 4. Dünyalar ve görsel uyum

### 4.1 Dünya teması = tek veri dosyası
Her dünya bir `WorldTheme` varlığıdır ve şunların hepsini birlikte taşır: renk paleti (5 renk), gökyüzü ve sis, pist malzemeleri, çevre süsleri, oyuncu aracı, 4 rakip araç, arayüz vurgu rengi ve arka planı, müzik, ses seti, parçacık efekti (toz, kar, kıvılcım), fizik ayarları (§4.3).

Bir sahnede hiçbir görsel öğe doğrudan atanmaz; hepsi aktif temadan okunur. Böylece bir dünyaya yabancı bir varlığın sızması yapısal olarak engellenir.

### 4.2 Sanat kuralları [Ö]
- Düz renkli low-poly; doku yerine ortak palet atlası.
- Tüm dünyalarda aynı ışık düzeni, aynı gölge ve aynı post-process tabanı; yalnızca renk ve sis değişir.
- Arayüz yerleşimi, yazı tipi ve ikon seti tüm dünyalarda aynıdır; yalnızca vurgu rengi ve ana ekran arka planı temaya göre değişir.
- Modeller tek stil ailesinden alınır (Kenney); farklı kaynaktan model ancak palete yeniden boyanarak girer.
- Pist parçaları dışarıdan alınmaz, projede üretilir (şerit genişliği ve birleşmeler oynanışla birebir eşleşmeli); temaya göre malzeme ve kenar süsü değişir.

### 4.3 Dünya listesi
İlk 6'sı **[K]**, son 4'ü ve tüm "özellik" sütunu **[Ö]**.

| # | Dünya | Dünyaya özgü küçük fark |
|---|---|---|
| 1 | Çöl | Yok — temel mekanik öğretilir |
| 2 | Kar | Kaygan yol yüzeyi (düşük sürtünme): fren mesafesi uzar, araç daha kolay kayar |
| 3 | Şehir | Daha çok daralma, trafik teması yoğun |
| 4 | Volkan | Lav boşluklu uzun rampalar |
| 5 | Yer Altı Suları | Periyodik fışkıran gayzerler: zamanlamalı geçiş |
| 6 | Uzay | Düşük yerçekimi: uzun atlayış, geç iniş |
| 7 | Orman | Arka arkaya tümsekler |
| 8 | Sahil / Ada | Islak zemin bölümleri (kısa kaygan alanlar) |
| 9 | Şeker Diyarı | Zıplatan yüzeyler |
| 10 | Neon Gece | En yüksek hızlar, en keskin viraj dizileri |

Dünya farkları yeni kod değil, tema dosyasındaki fiziksel değerler (yüzey sürtünmesi, yerçekimi) ve 1–2 yeni parça türüdür; hız eşiği kuralı yoktur (§12.1).

### 4.4 Ücretsiz varlık paketleri
Hepsi Kenney.nl, CC0 lisanslı. Kesin liste her dünyanın fazında doğrulanır; kullanıcı indirip `Assets/ThirdParty/Kenney/` altına koyar.

- **Ortak:** Car Kit, Racing Kit (bariyer, tabela), UI Pack, Game Icons, Particle Pack, Impact Sounds, Interface Sounds, Music Jingles.
- **Çöl:** Nature Kit (kaktüs, kaya), Survival Kit.
- **Kar:** Holiday Kit, Nature Kit (kış ağaçları).
- **Şehir:** City Kit (Roads, Commercial, Suburban).
- **Uzay:** Space Kit, Space Station Kit.
- **Orman / Sahil:** Nature Kit, Pirate Kit.
- **Volkan, Yer Altı Suları, Şeker Diyarı, Neon Gece:** hazır paket yok; Nature Kit kayaları ve projede üretilen basit geometri, palet ve parçacık efektleriyle temalanır.
- Müzik döngüleri Kenney'de sınırlıdır; dünya başına müzik için ayrı bir ücretsiz kaynak Faz 4'te seçilir.

---

## 5. Ekonomi ve ilerleme

### 5.1 Yükseltmeler [K]
Ana ekranın altında 3 dikdörtgen kutu: **İvme**, **Maksimum Hız**, **Gelir Çarpanı**. Her satın alımda fiyat artar.
- Fiyat: `taban × 1,15^seviye` **[Ö]**.
- İvme ve Maksimum Hız her seviyede yaklaşık %3 artar.
- Gelir Çarpanı her seviyede +%10.

### 5.2 Ödül [K]
Her yarış sonunda, elenmiş olsa bile:
`ödül = bölüm tabanı × katedilen mesafe oranı × sıralama çarpanı × gelir çarpanı (+ perfect bonusu)`
Sıralama çarpanı **[Ö]**: 1. = 2,0 · 2. = 1,5 · 3. = 1,2 · 4. = 1,0 · 5./elenen = 0,8.

### 5.3 Zorluk hedefi
**[K]** Bölüm geçme şartı 1. olmaktır. **[Ö]** Bir bölüm ortalama 2–4 denemede geçilmelidir; şart sıkı olduğu için her bölümde yalnızca bir bot gerçek rakiptir, diğer üçü daha yavaş veya hataya yatkındır. Bot hızları, oyuncunun o bölümde beklenen yükseltme seviyesinin biraz üstüne ayarlanır. Tüm değerler tek bir denge tablosundan okunur; bir simülasyon aracı "bu bölüm kaç denemede geçilir" tahmini üretir.

### 5.4 Dünya geçişi [K]
10. bölüm bitince yeni dünya açılır: oyuncu ve rakip araçları yeni temaya geçer, İvme ve Maksimum Hız seviyeleri sıfırlanır, **Gelir Çarpanı ve para kalır**. Fiyat tabanı ve ödül tabanı dünya başına büyür.

### 5.5 Kayıt [K]
Anonim hesap + bulut kayıt. Yerel kayıt her zaman yazılır; internet varken buluta eşitlenir. Çakışmada en çok ilerlemiş kayıt kazanır **[Ö]**.

---

## 6. Oyun modları

### 6.1 Kariyer [K]
Çevrimdışı. §3 ve §5'teki döngü.

### 6.2 Multiplayer [K]
- İnternet zorunlu. 5 kişilik yarış.
- **İstatistikler eşitlenir**; fark yalnızca beceri ve görünümdür. Oyuncu, ulaştığı en ileri dünyanın aracını görünüm olarak kullanır.
- Yarışlar, kariyer bölümlerinden ayrı bir multiplayer pist havuzunda oynanır.
- **Eşleşme:** oyuncu "Hızlı Yarış"a basar → açık oda aranır, yoksa oda kurulur → 10 sn içinde dolmayan koltuklara hayalet oturur → yarış başlar. Hiç oyuncu bulunmazsa 4 hayaletle oynanır.
- **Canlı senkron [Ö]:** Netcode for GameObjects + Relay. Her cihaz kendi aracının otoritesidir ve saniyede 10 kez mesafe, hız, yanal konum ve durum bayraklarını yollar; uzak araçlar yumuşatılarak gösterilir. Geri sayım ve bitiş sıralaması odayı kuran cihazda belirlenir.
- **Hayalet:** bir yarışın kaydı = fren bas/bırak zamanları + seyrek mesafe örnekleri (1 KB altı). Simülasyon deterministik olduğundan kayıt birebir yeniden oynar.
- **Hayalet havuzu [K]:** mümkünse gerçek oyuncu kayıtları saklanır ve kullanılır; mümkün değilse boş koltuklara bot oturur. **[Ö]** Yöntem: oyuncular multiplayer pistlerindeki en iyi kayıtlarını bulut kaydın herkese açık bölümüne yazar; rakip adayları pist başına skor tablosundan seçilir. Bir pistte yeterli kayıt yoksa eksik koltuklar botla doldurulur. *Bu yolun ücretsiz katmanda çalıştığı Faz 5'in ilk işinde doğrulanır.*
- Hayalet kaydı yeniden doğmaları da içerir; hayalet, kaydedildiği gibi oynar.
- Ödül: sıralamaya göre para.

### 6.3 Sonsuz mod [K]
- İnternet zorunlu. Tek başına, rakipsiz.
- Pist, modüler parçalardan rastgele ve giderek zorlaşarak üretilir. Geçilen her engel para ekler; çakılınca tur biter.
- **Kasaya aktarım için ödüllü reklam şart.**
- **[Ö]** Reklam yüklenemezse para "bekleyen kasa"da kalır ve sonraki izlenen reklamda aktarılır. Oyuncu reklamı kendi kapatırsa o turun parası yanar.

### 6.4 Reklam [K]
- Unity LevelPlay (Ads Mediation paketi): ödüllü + geçiş reklamı.
- Geçiş reklamı seyrek **[Ö]**: en çok 3 yarışta bir, iki reklam arası en az 90 sn, ilk oturumun ilk 3 bölümünde hiç yok.
- Çıkış öncesi gizlilik onayı akışı (GDPR, iOS izleme izni) eklenir.

---

## 7. Teknik tasarım

### 7.1 Ortam
- Unity **6000.6.9f1** (kurulu), URP, 3D. Android modülü kurulu değil; Faz 0'da eklenir.
- Hedef: Android (ana test platformu) ve iOS. iOS derlemesi GitHub Actions macOS runner'ında, yalnızca elle tetiklenir **[K]**.
- Depo: `https://github.com/burakkayya/apex-brake-project.git`, Unity `.gitignore`.

### 7.2 Paketler
| Paket | Kullanım |
|---|---|
| Splines | Pist parçası çizgileri |
| ProBuilder | Prototip geometrisi |
| Cinemachine | Takip kamerası |
| Input System | Dokunma |
| Localization | TR/EN metin tabloları |
| uGUI + TextMeshPro **[Ö]** | Arayüz (Türkçe karakterli yazı tipi varlığı) |
| Test Framework | Otomatik testler |
| Authentication, Cloud Save, Leaderboards | Hesap, kayıt, hayalet havuzu |
| Multiplayer Services, Netcode for GameObjects | Oda, Relay, canlı yarış |
| Ads Mediation (LevelPlay) | Reklam |

Paketler ilgili fazda eklenir; baştan hepsi kurulmaz.

### 7.3 Klasör yapısı
```
Assets/
  _Game/
    Art/            Shared/  Worlds/Desert/ ...
    Audio/          Shared/  Worlds/Desert/ ...
    Data/           Worlds/ Levels/ Cars/ Bots/ Economy/
    Localization/
    Prefabs/        Cars/ Track/ UI/ FX/
    Scenes/         Boot  Main  Race
    Scripts/
      Core/         açılış, servis kaydı, olaylar
      Simulation/   saf C#: araç, engel, temas, boost
      Track/        parça, tarif, pist kurucu, şerit haritası
      Racing/       yarış akışı, kamera, araç görseli
      AI/           bot kararları ve profilleri
      Economy/      ödül, yükseltme, denge
      Progression/  dünya/bölüm ilerlemesi, tema uygulama
      Save/         yerel + bulut kayıt
      Net/          oda, senkron, hayalet
      Ads/          reklam sarmalayıcı
      UI/           ekranlar, HUD, mini harita
      Editor/       pist ve denge araçları
    Tests/          EditMode/ PlayMode/
  ThirdParty/       Kenney/ ...
docs/
.github/workflows/
```
Her `Scripts/` alt klasörü ayrı bir derleme birimidir (asmdef). `Simulation` hiçbir Unity sahne sınıfına bağlı değildir.

### 7.4 Ana veri türleri
- **TrackPiece:** çizgi, uzunluk, tür (düz/viraj/rampa/tümsek/daralma), güvenli hız, şerit haritası.
- **LevelRecipe:** parça dizisi, bot profilleri, ödül tabanı, zorluk.
- **WorldTheme:** §4.1.
- **BalanceTable:** fiyat, ödül ve ölçek katsayıları.
- **GhostRun:** pist kimliği, girdi olayları, mesafe örnekleri.

### 7.5 Sahne akışı
`Boot` (servisler, kayıt yükleme) → `Main` (temalı ana ekran: araç, 3 yükseltme kutusu, mod düğmeleri) → `Race` (tarife göre pist kurulur, tema uygulanır) → sonuç ekranı → `Main`.

### 7.6 Test [Ö]
- Simülasyon, ekonomi ve hayalet tekrar oynatımı için EditMode testleri (önce test, sonra kod).
- Her bölüm tarifi için otomatik kontrol: usta bot bitirebiliyor mu, süre 30–45 sn aralığında mı.
- Her faz sonunda Android cihazda elle oynanış testi.

---

## 8. Riskler

| Risk | Karşılık |
|---|---|
| Tek tuş oynanış sıkıcı çıkabilir | Faz 1 gri kutu prototipi tam bunu sınar; eğlenceli değilse devam edilmez |
| Hayalet havuzunun ücretsiz katmanda kurulamaması | Faz 5'in ilk işi doğrulama; yedek plan botlar |
| Relay ücretsiz kotasının aşılması | Uzaktan kapatılabilen anahtar: canlı eşleşme kapanır, yalnızca hayalet kalır |
| Cihaz otoriteli senkron hileye açık | v1'de kabul edilir; multiplayer ödülleri ölçülü tutulur |
| iOS: cihaz testi ve TestFlight için Apple Developer hesabı (yıllık 99$) gerekir | Hesap yokken CI yalnızca "derleniyor mu" kontrolü yapar |
| Private depoda macOS CI dakikaları hızlı tükenir | iOS derlemesi yalnızca elle tetiklenir |
| Farklı Kenney paketlerinin tonu tutmayabilir | Ortak palet atlasına yeniden boyama, tek ışık düzeni |
| "Reklam şart" kuralı kötü yorum getirebilir | Bekleyen kasa; oran sonradan uzaktan ayarlanabilir tutulur |

---

## 9. Fazlar

Her fazın sonunda çalışan bir Android derlemesi ve kullanıcı onayı vardır.

| Faz | İçerik | Bitti sayılır |
|---|---|---|
| **0 — Kurulum** | Unity projesi, depo bağlantısı, Android modülü, temel görsel ayar, Android CI derlemesi | Boş sahne telefonda açılıyor |
| **1 — Gri kutu çekirdek** | Parça + tarif sistemi, araç simülasyonu, fren, iki kademeli hata, rampa/tümsek, kamera | Tek araçla bir test pisti oynanıyor ve fren hissi onaylandı |
| **2 — Yarış** (2, 2b, 2c) | 4 bot, temas, daralmalar, sollama, mini harita, sonuç ekranı; 2c'de araç dinamiği gerçek fiziğe taşındı (§12), boost kaldırıldı | ✅ Tamamlandı: 5 fizik araçlı yarış baştan sona oynanıyor |
| **3 — Döngü** | Bot düzeltmeleri, ödül, 4 yükseltme (İvme, Hız, Lastik, Gelir), ana ekran ve bölüm seçimi, yerel kayıt, TR/EN, 10 Çöl bölümü, fizik ölçümüyle denge | **Çekirdek döngü kanıtı:** ortalama oyuncu Çöl'ü ≈ 1 saatte bitiriyor (§12.8). Plan: `plans/2026-12-06-faz-3-dongu.md` |
| **4 — Çöl kimliği** | Tema sistemi, Kenney varlıkları, efekt, ses, titreşim, arayüz cilası | Çöl dünyası yayınlanabilir görünüyor |
| **5 — Çevrimiçi temel** | Anonim hesap, bulut kayıt, multiplayer odası; boş koltuklara bot (hayalet yok, §12.4) | Botlarla doldurulmuş çevrimiçi oda |
| **6 — Canlı multiplayer** | Relay, canlı senkron, çarpışma, eleme yerine yeniden doğma | İki telefon aynı yarışta |
| **7 — Sonsuz mod + reklam** | Sonsuz pist üretimi, LevelPlay, ödüllü ve geçiş reklamı, Reklamsız satın alımı (§11.5), gizlilik onayı | Test reklamıyla kasaya aktarım çalışıyor |
| **8 — İçerik** | Dünya 2–10: tema, 10 bölüm, dünya farkı, geçiş sekansı | 100 bölüm oynanabilir |
| **9 — Yayın** | iOS CI derlemesi ve kontrolü, performans, mağaza görselleri, kapalı test | Mağazaya gönderime hazır |

Faz 3 sonundaki kanıt olumsuzsa Faz 4'e geçilmez; mekanik yeniden ele alınır.

---

## 10. Kullanıcıdan beklenenler (engelleyici değil)

1. §4.3'teki son 4 dünya ve dünya farkları için onay veya değişiklik.
2. Test için USB ile bağlanabilen bir Android telefon.
3. Faz 5 öncesi: Unity Cloud organizasyonu/projesi için onay.
4. Faz 7 öncesi: LevelPlay hesabı ve uygulama kimlikleri.
5. Faz 9 öncesi: Apple Developer ve Google Play geliştirici hesapları.

---

## 11. Revizyon (2026-11-16): Yanal fizik ve canlı yarış

Kullanıcı Faz 2'yi görünce savrulmayı ve şerit takibini yapay buldu. Bu bölüm §3.2'nin viraj kısmını, §3.3'ün viraj kuralını, §3.5'i, §3.7'yi ve §5.1'i **geçersiz kılar**. Rampa kuralları ve Perfect Brake Boost (§3.4) aynı kalır.

### 11.1 Savrulma merkezkaç kuvvetinden doğar [K]
- Her aracın yanal konumu ve yanal hızı vardır. Virajda araca `hız² / yarıçap` kadar dışa doğru ivme etki eder.
- Lastikler en çok `Tutunma` (ilk değer 12 m/s²) kadar yanal ivme sağlar. Yeterliyse araç çizgisinde kalır; yetmezse aradaki fark kadar dışa kayar.
- Araç her an kendi çizgisine dönmeye çalışır [K]. Hız düşüp tutunma geri gelince çizgisine süzülür.
- Sabit eşik (%100–115) ve sabit hız kaybı (%40) yoktur. Hız kaybı kaymanın kendisinden (lastik sürtünmesi) doğar.
- **Eleme [K]:** yalnızca araç kayarak yolun dışına çıkarsa. Kariyerde eleme, multiplayer'da yeniden doğma, sonsuz modda tur sonu (§3.3'teki mod ayrımı aynı).
- Viraj içi yapay hız tavanı kalkar. Yerine lastik yükü gelir **[Ö]**: lastik viraja ne kadar yüklenmişse araç o kadar az hızlanır.
- **Viraj içinde fren [K]:** hızı düşürür ve toparlar, ama fren basılıyken yanal tutunma azalır (ilk değer ×0,8).
- Yolun iki yanında 1,5 m banket vardır **[Ö]**; araç merkezi banketi de aşınca yoldan çıkmış sayılır.
- Tümsek **[Ö]**: güvenli hızın üstünde araç hafifler (0,6 sn tutunma ×0,3 ve küçük bir yanal itme); %115'in üstünde kontrolsüz havalanıp çakılır.

### 11.2 Temas ve sollama
- **Temas [K]:** oyuncu botlara, botlar oyuncuya çarpabilir. Temas, şerit eşitliğine değil araçların gerçek konumuna (uzunluk 4,5 m, genişlik 2 m) bakar. Arkadan temasta arkadaki yavaşlar, öndeki itilir; yandan temasta araçlar birbirini yana iter ve ikisi de biraz hız kaybeder.
- **Koruma [Ö]:** başka bir aracın çarpması kimseyi yolun dışına atamaz; çarpılan araç kısa süre yol kenarında tutulur. Yoldan yalnızca kendi hızın yüzünden çıkılır.
- **Sollama [K]:** önünde yavaş bir araç varken yanında yer varsa araç kendiliğinden yana kayıp geçer; oyuncu ve botlar için aynı. Daralmalarda yer yoksa sıraya girilir.
- "Her cihaz yalnızca kendi aracının tepkisini hesaplar" ilkesi (§3.5) çevrimiçi modlar için geçerliliğini korur.

### 11.3 Botlar gerçek oyuncu gibi [K]
- Oyuncuyla aynı fiziği kullanırlar; kayarlar, toparlarlar, yoldan çıkarlar.
- Her yarışta farklı form; viraj başına değişen risk; ara sıra büyük hata, ara sıra kusursuz geçiş; karar gecikmesi (tepki süresi); startta farklı çıkış; kayarken panik freni; çizgide hafif gezinme.
- Gizli lastik bant (geride kalana yardım) yoktur **[Ö]**.

## 12. Revizyon (2026-11-17): Gerçek fizik

Kullanıcı §11.1'deki formül tabanlı yanal modeli de reddetti: "araba fiziği için hiçbir hesaplama, limit, sınır olmasın; doğrudan gerçek fizik uygulansın". Bu bölüm §3.2–3.5, §3.7, §6.2'nin hayalet kısımları ve §11.1–11.3'ü **geçersiz kılar**. §11.4 (Lastik kartı), §11.5 (Reklamsız) ve §11.6 (kamera) geçerlidir.

### 12.1 Ana mekanik fizik motorudur [K]
- Araç, Unity fizik motorunda gerçek bir gövdedir: kütle, süspansiyon, dört lastik. Hızlanma motor kuvvetinden, yavaşlama fren kuvvetinden, kayma/drift lastik sürtünmesinin yetmemesinden, atlama ve takla yerçekimi ve geometriden doğar.
- Oyunun kurallarında **güvenli hız, sınır hızı, yüzde bandı, viraja giriş hızı ya da rampa/tümsek geçiş hızı diye bir kavram yoktur**. Hiçbir sonuç (savrulma, çakılma, atlayabilme) bir hız karşılaştırmasıyla verilmez.
- Pist gerçek çarpışma yüzeyidir: rampa gerçek eğim ve gerçek boşluk, tümsek gerçek çıkıntıdır.
- Ayar yalnızca fiziksel değerlerle yapılır: kütle, motor kuvveti, fren kuvveti, lastik sürtünmesi, süspansiyon, yerçekimi, hava direnci **[Ö]**. Yükseltmeler bunlara bağlanır: İvme → motor kuvveti, Maksimum Hız → hız tavanı/güç, Lastik → lastik sürtünmesi.
- **Kontrol [K/Ö]:** oyuncu yalnızca fren yapar. Direksiyonu, aracı kendi çizgisine çeviren bir sanal sürücü tutar; lastikler tutunamazsa araç yine kayar.
- Deterministik sabit adımlı saf C# simülasyon hedefi (§7'de) araç dinamiği için terk edilmiştir.

### 12.2 Eleme ve yeniden doğma [K]
- Araç **yolun dışına çıkarsa** (yol yüzeyi dışındaki zemine değerse ya da boşluğa düşerse) ya da **ters/yan dönüp toparlanamazsa** oyun dışı kalır.
- **Yerel mod (botlarla kariyer):** eleme.
- **Multiplayer:** eleme yok. Durum kesinleştikten sonra kısa bir gecikmeyle, çıktığı yerin belirli bir mesafe gerisinde yeniden doğar.
- Sonsuz mod: tur biter.

### 12.3 Temas [K]
Araçların gerçek çarpışma gövdeleri vardır; oyuncu botlara, botlar oyuncuya çarpar. Canlı multiplayer'da da çarpışma olacaktır (her cihaz kendi aracını hesaplar; uzak araçlarla çarpışma yaklaşık olur).

### 12.4 Hayalet yok, yerine bot [K]
Kayıttan oynayan hayalet rakipler kaldırıldı. Multiplayer'da boş koltuklara bot oturur. Hayalet kaydı, hayalet havuzu ve ilgili bulut işleri (§6.2) plandan çıkar.

### 12.5 Boost [K]
Perfect Brake Boost tamamen kaldırıldı. **Not:** kullanıcı boost'u ileride başka bir biçimde geri eklemek istiyor; tasarımı o zaman birlikte yapılacak, yüzde/eşik tabanlı olmayacak.

### 12.6 Botlar
Aynı fizik aracını sürerler; fren kararını kendileri verir (ilerideki viraja, eğime ve kendi becerilerine bakarak), hata yapınca gerçekten kayar ya da yoldan çıkarlar. Her yarış farklı geçer. Lastik bant yok; yalnızca geride kalan botlara yetişme desteği var (§12.9).

### 12.7 Sonraya kalanlar
- Faz 3 planı (`2026-11-16-faz-3-dongu.md`) bu revizyondan önce yazıldı; denge simülatörü kısmı gerçek fizikle çalışmaz. Kullanıcı onay verince yeniden yazılacak; Faz 2b'den yarım kalan görünüm/kamera işleri de Faz 3'e eklenecek.

---

### 12.8 Faz 3 kararları (2026-12-06) [K]
- **Süre:** ortalama bir oyuncu Çöl'ün 10 bölümünü yaklaşık **1 saatte** bitirir (≈ 45–65 yarış; bölüm başına ortalama 4–6 deneme). Bu, §5.3'teki "2–4 deneme" hedefinin yerini alır.
- **Eski bölümler:** geçilmiş bölümler ana ekrandan seçilip tekrar oynanabilir.
- **Yükseltme hissi:** genelde her 1–2 yarışta bir alım yapılabilir; her alımın etkisi küçüktür (motor/hız/lastik için birkaç yüzde).
- Yükseltmeler fiziksel değerlere bağlanır (§12.1): İvme → motor kuvveti, Hız → hız tavanı, Lastik → lastik sürtünmesi; Gelir → ödül çarpanı.
- Ödül formülünde Perfect/Good bonusu yoktur (boost kaldırıldı, §12.5).
- Bölüm geçme şartı değişmedi: 1. olmak.
- **Daralma (2026-12-09):** botlar yol vermez, kimse başka araç yüzünden fren yapmaz; birleşmeyi fizik belirler. İtilip yol dışına çıkan araç oyun dışıdır.

### 12.9 Oynanış kararları (2026-12-12) [K]
- **Bölüm süresi 45–60 sn** (§3.1'deki 30–45 sn'nin yerini alır); pist 1650–2100 m. Engel sayısı da orantılı artar: bölüm 1 en çok 7, bölüm 10 en az 14.
- **Hız hissi yalnızca görseldir:** fizik değerleri değişmez. Kamera yüksek hızda alçalır ve yaklaşır, FOV 62°→88° genişler, hafif hız titremesi, ekran kenarında hız çizgileri; yol kenarı nesneleri daha yakın ve sık.
- **Rekabetçi botlar:** bot profilleri daha iyi sürer (daha az hata). Yükseltme ekranı gelene dek oyuncu taban güçte olduğundan botların gücü bölüme göre oyuncunun tabanına göre −2…+3 yükseltme seviyesidir; yükseltme ekranı gelince `RivalLevel` tablosu devreye girer.
- **Yetişme desteği (yalnızca geride kalanlara):** oyuncunun 20 m'den fazla gerisindeki botun motor kuvveti ve hız tavanı çarpanı, 140 m geride tam olacak şekilde en çok %10 / %6 artar. Lastik değişmez, öndeki botlar asla yavaşlatılmaz. (§12.6'daki "lastik bant yok" kuralının tek istisnası.)
- **Görsel varlıklar geçicidir:** şehir görünümü SimplePoly City, araçlar Mobile Optimize-Free Low Poly Cars (ücretsiz Asset Store paketleri; lisans gereği repoya konmaz). Pist kendi eğrisel meshidir; paketin yol dokuları bu meshe uygulanır.

### 12.10 Araç hissi ve döngü kararları (2026-12-12) [K]
- **Gerçek vites kutusu:** araçlar otomatik vitesli gibi hızlanır: her viteste tork eğrisi (orta devirde tepe), yukarı geçişte kısa güç kesintisi, aşağı geçiş anında. Azami hız aynıdır; bölüm süreleri 45–60 sn'de kalır. Botlar da aynı vites kutusunu kullanır. Bu, §12.1'deki "fizik değerleri değişmez" kuralının kullanıcı isteğiyle bilinçli istisnasıdır (VehicleConfig değerleri yine değişmez; vites kutusu motor kuvvetine çarpan uygular).
- **Araç sınıfları:** her bölümün bir araç sınıfı vardır (panelvan → pikap → hatchback → klasik → polis → muscle → spor); bölümdeki 5 aracın hepsi aynı modeldir, renkleriyle ayrılır. Sınıf vites sayısını, geçiş süresini ve küçük bir güç çarpanını belirler; hızlı sınıflar ve yükseltilmiş araçlar daha hızlı vites atar.
- **Rampa uçuşu:** havadayken burun yunuslaması sönümlenir ve burun yatay ile uçuş yönü arasına hizalanır (dalış en çok ≈ 10°).
- **Efekt ve ses (PROMETEO paketi):** kayma/patinaj/kilitte lastik dumanı ve yolda kalan lastik izi; motor sesi vites devrinden, lastik sesi kaymadan.
- **Bölüm geçme şartı 1. olmak** (§12.8) oyunda uygulanır; ödül ekranında SONRAKİ BÖLÜM yalnızca o zaman çıkar.
- **Yerelleştirme hafif tablo ile:** Unity Localization paketi yerine kodda TR/EN dize tablosu (Addressables gerekmez); kayıtlı dil cihaz dilini ezer, cihaz dili TR/EN dışındaysa İngilizce. Hız birimi Türkçede "km/sa".
- Dünya 1'in görünümü şehir olduğundan arayüzde "Çöl" yerine "Bölüm"/"Şehir" geçer.

### 12.11 Drift (2026-12-13, ikinci revizyon: gerçek fizik) [K]
- **Drift tamamen fizikten doğar:** sabit açı, görsel gövde döndürme, yardım torku ya da drift sırasında değişen tutunma yoktur. Viraja lastiklerin taşıyabileceğinden hızlı girilince arka lastikler tutunma sınırını aşar, araç kendiliğinden kayar; sürücü (oyuncunun otomatik direksiyonu ve botlar aynı) arka aksa göre yol izlediği için doğal olarak kontra direksiyon kırar. Açı, süre ve sonuç tamamen hıza, virajın yarıçapına ve lastik yüküne bağlıdır.
- **Fizik ayarı (VehicleConfig):** yanal sürtünme eğrisi tepe sonrası kademeli düşer (asimptot kayma 0,9 / değer 0,88), arka yanal sertlik önden biraz düşük (1,38 / 1,5), çekiş arkaya ağırlıklı (%80), direksiyon kilidi 34° ve hızı 200°/sn (kontra direksiyona yetecek). Ağırlık merkezi, fren dağılımı (%75 ön), yerçekimi çarpanı değişmedi. Bu, §12.1'deki "fizik değerleri değişmez" kuralının kullanıcı isteğiyle bilinçli istisnasıdır ("gerçek dünya fiziğine uyumlu drift").
- **Sonuçları (testlerle doğrulanır):** doğru frenleyen araç tutunarak döner (kayma < 15°); %10–20 fazla hızla girişte 20–55° drift, araç toparlanır ama kayan lastik hız kaybettirir (drift kestirme değildir; aynı virajı tutunarak geçen daha hızlıdır); sınır hızının ≈ %130'unda araç savrulur/yoldan çıkar. Kullanıcı kuralı korunur: "ana mantık zayıflamamalı, oynanışı kolaylaştırmamalı; çok hızlı girersek kontrolü kaybetmeliyiz".
- "DRIFT" göstergesi, arka lastik dumanı ve izi yalnızca ölçülen kayma açısına bakar (giriş 10°, çıkış 6°, 75° üstü savrulma sayılır); fiziğe etkisi yoktur. Fren lambaları araç modelinin arka yüzüne bağlıdır, gövdeyle birlikte hareket eder.

### 12.12 Rakipler (2026-12-13) [K]
- **Rüzgar arkası:** öndeki aracın 3–25 m arkasında ve 1,6 m hizasında hava direnci en çok %30 azalır, azami hız en çok %4 artar (yakın olan güçlü). Oyuncu ve botlar için aynı; göstergede "RÜZGAR ARKASI".
- **Sollama kişiliği:** saldırganlık (Atak 0,9 … Yavaş 0,25) sollamaya girmek için gereken hız farkını ve yan boşluğu belirler.
- **Savunma:** Usta, Dengeli ve Atak; arkalarında 6–15 m'de, en çok 3 m/s hızlı ve hemen arkadaki (rüzgar arkasındaki) araca düzlükte çizgilerini kapatır (en çok 2,5 m). Viraj/daralma/rampa yaklaşırken, araç yanına geldiyse ya da sollamak için açıldıysa yapılmaz. Oyuncunun aracı savunma yapmaz. Kimse başka araç yüzünden fren yapmaz (§12.9).

### 12.13 Oyuncu müdahalesi: gerçek tutunma ve yoğun pist (2026-12-13) [K]
Kullanıcı: "oyuncu çok az müdahale ediyor, video izliyormuş gibi; one tap olsa da oyuncuyu oyunun içinde tutmalı, yavan bir izleyişten sonra araç yeterince gelişmediği için yenilmek sıkmamalı". Ölçüm: yarışta yalnızca 3–8 fren kararı (8–17 sn'de bir); iyi sürüş ortalamaya göre bir yarışta 0–1,5 sn kazandırıyordu. Kullanıcı seçimleri: **yoğun pist**, **oyuncu arkadan başlar**, **beceri belirleyici denge**; nitro kararsız (eklenmedi), canlı geri bildirim seçilmedi. Kullanıcı ayrıca: "rampalarda fren yapmaya hiç gerek yok, çoğu virajı araç fren yapmadan alabiliyor".
- **Kök neden:** yerçekimi çarpanı 2,5 olduğundan lastik tutunması ≈ 2,7 g idi (yarış arabası seviyesi): geniş virajlar tam gaz, rampalar frensiz geçiliyordu.
- **Gerçek dünya değerleri (VehicleConfig):** yerçekimi 1, yanal tutunma ≈ 1–1,1 g (ön/arka yanal sertlik 1,22 / 1,30), fren ≈ 1,2 g (ABS), motor 7000 N (0–100 ≈ 5,8 sn; azami ≈ 140 km/sa), arkaya ağırlıklı dört çeker (%75), aşağı bastırma 1. Bu, §12.1'deki "fizik değerleri değişmez" kuralının kullanıcı isteğiyle bilinçli istisnasıdır.
- **TCS ve ESC (gerçek arabalardaki gibi, yalnız motor):** çekiş tekeri patinaja girince tork kısılır; yanal ivme (hız × sapma hızı) lastik bütçesinin büyük kısmını kullanınca itiş sürtünme çemberine sığacak kadar kısılır. Fren ve direksiyona dokunmaz: viraja fazla hızla girilirse araç yine kayar ve yoldan çıkar. Gerekçe: oyunda gaz hep açık; gerçek tutunmada tam gaz araç viraj içinde kendi kendine savruluyordu (ölçüm: R40'ta 64 km/sa girişte bile).
- **Denge:** arka yanal sertlik önden biraz yüksek: yol arabası gibi sınırda önden kayar (fazla hızda dışa açılır). Geç frende ağırlık öne geçince arka hafifler; drift fiziksel olarak oluşur ama hafif ve kısadır (fazla hızla girişte ≈ 10–15°).
- **Sanal sürücü:** saf takip (değişmedi); ev şeridi ileriye bakılarak alınır (daralmada birleşmeye önceden başlanır).
- **Yoğun pistler:** bölümler 1250–1523 m, 10–15 engel; düzlükler 25–100 m; her viraj fren ister (R25 ≈ 70, R40 ≈ 90, R60 ≈ 110 km/sa üstünde araç dışa açılır/çıkar). Rampaların çoğunun ardından 25 m sonra viraj gelir: havada fren tutmadığı için rampadan önce yavaşlamak gerekir (tam gazla ≈ 120 km/sa kalkışta araç virajın ötesine uçar; ≈ 72 km/sa'te iner ve döner).
- **Kademeli start:** oyuncu en arkada (startDistance), botlar 7 m arayla önünde; en güçlü bot (Usta) en önde. Yarış sollamalarla geçer.
- **Bot kanaatleri:** referans tutunma 10,5 m/s², fren 11,5 m/s², yerçekimi 9,8 m/s².
- **Beceri etkisi (ölçüm, 820 yarış):** iyi sürücü aynı güçte ortalama sürücüden bölüm başına 1,2–3 sn hızlı; bu, ortalama sürücü için ≈ 4–6 yükseltme değerindedir (eskiden en çok 1,5 sn ≈ 1 yükseltme). Kazanma eğrileri yayvanlaştı (güç başına eğim 0,09–0,21; eskiden 0,28–0,60): sonuç yükseltmeden çok sürüşe bağlı.
- **Denge:** kazanma eşikleri gerçek tutunma ve arkadan start ile ≈ 7–20 güç yükseldiği için rakip seviyeleri düşürüldü (−7, −5, −2, 0, 0, 0, 1, 1, 3, 3); ekonomi yeniden ayarlandı. Bölüm 1 yükseltmesiz kazanılabilir kalır (öğretici). Model (1000 kampanya): şehir medyan 40 yarış, ≈ 52 dk, her ≈ 1,9 yarışta bir alım, bölüm başına 1,1–5,9 deneme.

### 12.14 Arayüz (2026-12-13) [K]
Kullanıcı: "arayüzde çok ciddi eksiklikler var; görsel ve animasyon olarak son derece iyileştirmelisin". Seçimler: **canlı arcade** stil, **ücretsiz yazı tipi ve ikon indirme**, **bölüm haritası, ayarlar ve duraklatma, ödül şovu, yeni yarış göstergesi**, **bol ve oyunsu animasyon**.
- **Varlıklar:** Exo 2 (Google Fonts, OFL; Türkçe karakterler ve ₺ tam) ve Material Symbols Rounded (Google, Apache 2.0; yalnız kullanılan 48 ikon, 21 KB). Kenney ikon paketinin indirme bağlantısı otomatik alınamadı (sistem engelledi), yerine Material Symbols kullanıldı. Lisans metinleri Art/Fonts altında.
- **UIKit (ayrı derleme):** tema (renk, yazı tipi, ikon), vektör şekiller (yuvarlak/eğik, renk geçişi, kenar, yumuşak gölge, parlama), yay (hız göstergesi), animasyon motoru (gerçek zamanlı, duraklatmada da çalışır), basma/nabız/parıltı/döndürme/süzülme efektleri, konfeti ve parıltı parçacıkları.
- **Ekranlar:** animasyonlu açılış logosu; garaj (para hapı, ayarlar, bölüm başlığı, harita, nabız atan ve parıldayan YARIŞ, ikonlu ve seviye rozetli yükseltme kartları; satın almada zıplama, parıltı ve "+1"); kaydırmalı bölüm haritası; ayarlar (ses, müzik, titreşim, dil); yarışta duraklatma (devam, yeniden başla, garaja dön, ayarlar; uygulama arka plana geçince kendiliğinden); yarış göstergesi (sıra rozeti ve SOLLADIN!/GEÇİLDİN, öndeki araca mesafe/LİDER, bitişe kalan, yay hız göstergesi, renkli geri sayım, durum hapı); ödül şovu (dönen ışınlar, sıra madalyası, sıralama satırları, sayarak artan kazanç, konfeti, kilit açılması, kaybedince birinciye kalan süre ve öneri).
- **Ayarlar** cihazda (PlayerPrefs); titreşim Android'de kısa titreşim.

### 12.15 Performans (2026-12-13) [K]
Kullanıcı: "oyunu baştan sona optimize et; oyun sabit 60 fps olmalı minimum"; doğrulama şimdilik bilgisayarda.
- Sabit 60 fps hedefi (mobilde varsayılan 30'du), ekran kararmaz. Mobilde hareket bulanıklığı kapalı, bloom yarım çözünürlük, HDR kapalı. Cihazda uyarlanır çözünürlük: kare süresi bütçeyi aşarsa render ölçeği kademeli düşer (en az 0,6), rahatlayınca geri çıkar.
- Fren izi parçaları havuzlu (yarışta nesne üretilmez); küçük süsler 170 m, yakın binalar 420 m sonra çizilmez, küçük süslerin gölgesi yok; kamera uzak düzlemi sisin bittiği yere (820 m) çekildi; sık değişen gösterge öğeleri ve mini harita kendi alt tuvallerinde.
- Ölçüm aracı: `ApexBrake.exe -perfLog <dosya> [-captureSeconds 90] [-perfQuality 0] [-perfCap 60]` (otomatik pilotla yarış; kare süresi, CPU ana/render iş parçacığı, GPU, kare başına bellek ayırma, çizim çağrısı).
- **Ölçüm (2026-12-13, bilgisayar: i5-10200H + GTX 1650 Ti, 1080×1080, PC kalitesi, kare sınırı yok, ≈ 10 000 yarış karesi):** kare ort. 6,1 ms (≈ 164 fps), CPU ana iş parçacığı ort. 3,1 ms / p99 6,6 ms, render iş parçacığı 1,5 ms, GPU ≈ 2 ms; ≈ 400 çizim çağrısı, 53 SetPass, ≈ 130 bin üçgen; 16,7 ms'yi aşan kare %0,1 (tek tük takılma). Telefonda doğrulama sonraya kaldı (Android modülü kurulu değil); orta seviye telefon CPU'su ≈ 3–4 kat yavaş sayılırsa ana iş parçacığı ≈ 10–12 ms ile bütçe içinde, GPU için uyarlanır çözünürlük güvence.

### 12.16 Profesyonel arayüz (2026-12-14) [K]
Kullanıcı: "arayüz hiç profesyonel durmuyor; bir oyun geliştirici gözüyle baştan sona son derece profesyonel göster". §12.14'ün canlı arcade stili (her düğme ayrı renk, parlak eğik hap düğmeler, kalın dış çizgili yazı, mor zemin, dönen ışınlar) yerine **motorsport yayın tarzı** tasarım sistemi:
- **Renk:** grafit/gece mavisi koyu yüzeyler; tek vurgu rengi **Apex sarısı** (#FFD21F) yalnız ana eylemde (YARIŞ, SONRAKİ BÖLÜM, DEVAM ET, YÜKSELT fiyatı, açık anahtar); anlam renkleri yalnız durum için (fren/temas kırmızı, sollama yeşil, havada camgöbeği, drift turuncu). Her ekranda tek sarı düğme, ikinciller koyu yüzey.
- **Biçim:** pahlı (köşesi düz kesik) kartlar ve düğmeler, ana eylemde hafif eğim; üstten ışık alan 2 px kenar; yumuşak gölge; parlama ve kalın dış çizgi yok.
- **Yazı:** büyük sayılar ve başlıklar Exo 2 eğik siyah; etiketler düz ekstra kalın, aralıklı büyük harf, ikincil renkte; gövde metni yarı kalın. Türkçe büyük harf kodla yapılır (i → İ), TMP'nin büyük harf biçimi cihaz kültürüne bağlı olduğu için kullanılmaz.
- **Hareket:** kısa ve sakin (0,2–0,35 sn, OutCubic); sahne açılışında siyahtan geçiş; zıplayan/elastik animasyonlar yalnız ödül anlarında.
- **Garaj:** stüdyo ışığı (yumuşak gölgeli ana ışık, soğuk kenar ışığı, tepeden spot), koyu parlak zemin uzakta sise karışır (kameranın temizleme rengi sis rengi: ufukta dikiş yok), sönük ışıklı platform kenarı. Üstte para + bölümler + ayarlar; ŞEHİR KARİYERİ başlığı, oklarla bölüm, on parçalı kariyer çizgisi; aracın altında sınıf adı ve vites/en iyi sıra etiketleri; 2×2 yükseltme kartı (tür renginde ikon kutusu, seviye, toplam etki yüzdesi, sarı fiyat kutusu); tam genişlik YARIŞ.
- **Bölümler:** sağdan gelen tam sayfa liste (numara kutusu, sınıf, durum; kazanılan sarı, sıradaki etiketli, kilitli soluk; seçili satır sarı çerçeveli).
- **Ayarlar / duraklatma:** ortada opak pencere; ses bölümünde anahtarlar, dil için bölümlü seçici, sürüm; duraklatmada DEVAM ET (ana), YENİDEN BAŞLA ve GARAJA DÖN (ikincil), ayarlar.
- **Yarış göstergesi:** sol üstte SIRA plakası (şerit rengi sıraya göre) ve altında öndekine mesafe / LİDER; sıra değişince yandan SOLLADIN / GEÇİLDİN şeridi; üst ortada bölüm etiketi ve yatay yarış çizgisi (her yarışçı kendi renginde, oyuncu beyaz halkalı; sağ uçta bitiş ve kalan metre) — sol kenardaki dikey mini harita kaldırıldı; geri sayımda 3 lambalı start ışıkları (3-2-1 kırmızı, BAŞLA'da yeşil); altta hız paneli: vites kutusu, hız, 12 devir ışığı (yeşil-sarı-kırmızı, sınırda mavi yanıp söner) ve FREN ışığı; durum şeridi tek tip (renkli ikon kutusu + etiket). Sonuç açılınca gösterge gizlenir.
- **Sonuç:** büyük sıra (rengi sıraya göre), başlık, süre; sıralama tablosu (araç rengi, ad, birinci için süre, diğerleri için fark; henüz bitirmeyenlerin farkı kalan yoldan tahmin edilir ve sıraya göre artar, "~" ile gösterilir); kazanç kartı (sayarak artar); yeni bölüm satırı ya da kaybedince ipucu kartı; tek ana düğme (kazanınca SONRAKİ BÖLÜM, değilse TEKRAR DENE), ikinciller TEKRAR / GARAJ.
- **Açılış:** iki satırlık yazı logosu (APEX beyaz, BRAKE sarı), eğik vurgu çizgisi, slogan ve ince yükleme çubuğu. Öğretici kartı koyu cam, sarı bilgi kutulu; basılı tut işareti alt bölgede yayılan halkayla.
- **Teknik not:** sahneye düzenleyicide eklenen her MonoBehaviour kendi adını taşıyan dosyada olmalı (RaceAudio, SfxSynth.cs içindeyken sahne içi geçici betik kaydıyla derlenmiş, bir derlemede çözülemeyip "level2 is corrupted" çökmesine yol açtı; RaceAudio.cs ve MusicPlayer.cs ayrıldı).

---

### 11.5 Reklamsız (No Ads) [K]
§1'deki "reklamları kaldır satın alımı yok" kararı geri alındı: oyunda tek seferlik **Reklamsız** satın alımı olacak. **[Ö]** Kapsamı: bölüm arası geçiş reklamlarını kalıcı olarak kaldırır; sonsuz modda kasaya aktarım için izlenen ödüllü reklam kalır (o reklam bir ödül karşılığıdır). Satın alım hesaba bağlıdır ve yeniden yüklemede geri yüklenir. Faz 7'de reklamlarla birlikte uygulanır (Unity IAP).

### 11.6 Kamera hareketi [K]
Kamera sabit durmaz, sürüşe tepki verir; hepsi hafif olmalı, mide bulandırmamalı **[Ö]**:
- **Hız:** yavaşlayınca araca biraz yaklaşır ve alçalır, hızlanınca uzaklaşır ve görüş açısı genişler.
- **Fren:** sert frende kamera hafifçe öne yaklaşır.
- **Kayma:** kamera aracın arkasında biraz gecikir, viraj dışına doğru hafifçe kayar ve yatar; araç toparlayınca yerine döner.
- **Boost:** görüş açısı kısa süre genişler.
- **Temas ve tümsekte havalanma:** kısa, küçük sarsıntı.
- **Eleme:** kamera aracı takip etmeyi bırakır, olduğu yerde yavaşlayıp taklalar atan araca bakar ve hafifçe yakınlaşır.
- **Bitiş:** kamera aracın yanına doğru yavaşça döner.

### 11.4 Dördüncü yükseltme: Lastik [K]
Ana ekranın altındaki kartlar dört tanedir: **İvme, Maksimum Hız, Lastik, Gelir Çarpanı**. Lastik her seviyede `Tutunma`yı yaklaşık %3 artırır **[Ö]**. Dünya geçişinde İvme ve Maksimum Hız gibi Lastik de sıfırlanır **[Ö]**; Gelir Çarpanı kalır.
