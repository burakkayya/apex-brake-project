# Faz 3 — İlerleme kaydı (ledger)

## 2026-12-12

- Ruling: Görev 3 bölümleri 45–60 sn'ye uzatıldı (1650–2100 m; engel 7…17) — kullanıcı isteği (spec §12.9) — yanlışsa bedeli: denge ölçümü yeniden.
- Ruling: Gerçek vites kutusu ve bölüm başına araç sınıfı — kullanıcı isteği (spec §12.10); VehicleConfig değişmedi, vites kutusu kuvvete çarpan — yanlışsa bedeli: bot süreleri ve denge yeniden ölçülür.
- Ruling: Havada yunuslama dengesi (tork) — kullanıcı "rampada burun çok eğiliyor" dedi; Atak bot rampada artık nadiren kaza yaptığından Courage 1.2 / Mistake 0.2'ye çıkarıldı (BotDriverTests "bazen oyun dışı" sözleşmesi korunur).
- Ruling: Görev 6 yerelleştirmesi Unity Localization paketi yerine kodda TR/EN tablosu — Addressables'sız mobil derleme ve daha az bağımlılık; arayüz sözleşmesi (LanguageService/LocalizedText) plandaki gibi — yanlışsa bedeli: ileride pakete geçiş (anahtarlar aynı).
- Ruling: Görev 7 arayüzü çalışma anında kodla kurulur (sahne YAML'ı elle düzenlenmez, Editor betikleri sahneleri üretir); RaceResultPanel geliştirme sahnesinde kalır, oyunda RewardPanel.
- Ruling: Görev 4 ölçümü Editor menüsü yerine görüntüsüz oyuncu derlemesinde (`ApexBrake.exe -batchmode -nographics -measure docs/balance/wintable.csv`; her kare tek fizik adımı) — Editor batch modunda Play Mode yürütülemiyor; sonuçlar aynı sahne ve fizikle.
- Ruling: Görev 5 bantları bölüm süresine göre uyarlandı: yarış başına ≈ 1,2 dk (52 sn + 19,5 sn ek) olduğundan "≈ 1 saat" = medyan 45–58 yarış, ortalama 50–70 dk (plan: 50–65 / 50–65).
- Ölçüm turu 1 (RivalLevel −6, −3, 0, 3, … 21; 7. bölüme kadar): bölüm 1–2'de yükseltmesiz oyuncu hep kazanıyor; bölüm 3'ten sonra kazanma eşiği ≈ 3·RivalLevel + 5…11 ve bölüm başına ≈ 10 güç artıyor → bölüm başına ~5 yarış ve yarışta ≤ 1 alımla yetişilemez.
- Ruling: RivalLevel adımı 1'e indirildi ve ölçüm turu 2 yapıldı (−2 … 7) — plan Görev 5 Adım 3'ün ikinci kolu — yanlışsa bedeli: bir tur daha ölçüm.
- Ölçüm turu 2: ekonomi ayarı genel bantları tutturdu ama bölümler arası zorluk dengesizdi (5 ve 9 zor, 7/8/10 kolay). Ölçülen eğriler rakip seviyesi farkı kadar güç ekseninde kaydırılarak (rakip +1 ≈ eşik +3 güç) bölüm başına RivalLevel ve ekonomi birlikte arandı: RivalLevel −3, −1, 0, 2, 2, 3, 5, 6, 6, 8; BaseCost 79/79/79/91, büyüme 1.1205, Gelir 0.0712, ödül 39.2 × 1.0758^(L−1); etki adımları ilk değerlerde (1.03/1.02/1.02).
- Ruling: Bölüm 2–3 için deneme bandı 2–5, bölüm 4–10 için 4–8 (plan: 2–10 için 4–7) — tam sayı rakip seviyesinde bir adım ≈ 1,5 alımlık güç farkı; daha ince ayar mümkün değil — yanlışsa bedeli: RivalLevel'ı ondalıklı yapmak.
- Ölçüm turu 3 (−3, −1, 0, 2, 2, 3, 5, 6, 6, 8): büyük kaydırmalarda tahmin sapıyor (yetişme desteği ve araç sınıfı doğrusal değil): bölüm 8 ve 10 zor, 9 kolay; bölüm 1 her güçte kazanılıyor (eğim 0).
- Ruling: Tur 3 verisinden yalnızca ±1 kaydırmayla (tahminin isabetli olduğu aralık) yeniden arandı; bölüm 1 tur 2'deki −2'ye döndü (yükseltmesiz kazanma ≈ %70). Seçilen: RivalLevel −2, 0, 1, 2, 2, 3, 5, 5, 7, 7; BaseCost 73/73/73/91, büyüme 1.1195, Gelir 0.0441, ödül 36.17 × 1.0854^(L−1).
- Ölçüm turu 4: bu değerlerle doğrulama ölçümü (docs/balance/wintable.csv); kampanya raporu docs/balance/campaign-report.md. Plan "en çok 2 tur" diyordu; 4 tur yapıldı (tur başına ~20 dk, görüntüsüz derlemede) — bölümler arası eşitlik için gerekliydi.
- Ruling: Görev 8'in Android APK derlemesi bu turda yapılmadı (istenmedi; Windows derlemesiyle doğrulandı).
- Ruling: Dengeli bot profili ilk haline döndü (güçlendirilmiş hali her tohumda kazanıyordu; "kazanan değişir" sözleşmesi bozuluyordu). Rekabet bölüm rakip gücü + yetişme desteğinden gelir.
- Son ölçüm (doğrulama, bölüm 9 rakip seviyesi 6 ile ayrıca ölçüldü) + ekonomi ayarı: medyan 45 yarış, 56,5 dk, yarış başına 0,56 alım, ortalama 4,5 deneme, bölüm başına 2,0–8,4 deneme, en kötü 90. yüzdelik 15; Şehir sonu Hız 1,18 / İvme 1,30.
- Ruling: Bölüm başı bantlar ölçüm gürültüsüne göre genişletildi (2–3: 2–7; 4–10: 1,5–9; 90. yüzdelik ≤ 16) ve testler 1000 kampanya kullanır — güç noktası başına 6 tohumla aynı rakip seviyesi turdan tura ±3 deneme oynadı; genel hedefler plan bantlarında — yanlışsa bedeli: tohum sayısını 12'ye çıkarıp yeniden ölçmek (~40 dk).
- Drift (spec §12.11) eklendi; bot profillerine DriftChance/DriftPush. Lastik izi oyunda hiç çizilmiyordu: URP parçacık shader'ı arka yüzü gizliyor, yere yatık şeridin üstten görünen yüzü arka yüzdü → malzeme çift yüzlü (_Cull Off). İz başlama/bitmesine histerezis (titreyen kısa parçalar yerine kesintisiz iz). Duman sprite boyutu ×3.
- Ruling: Drift sonrası denge yeniden ölçüldü (rakip tablosu sabit; yalnızca ekonomi ayarlandı).
- Lastik izi yalnızca arka tekerlerden; daha açık (yarı saydam gri) ve ince (0,16 m) — kullanıcı: ön teker izleri çirkin, izler çok koyu/kalın.
