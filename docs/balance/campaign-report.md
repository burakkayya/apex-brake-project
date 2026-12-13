# Kampanya modeli ve denge raporu

Kaynak: `docs/balance/wintable.csv` — görüntüsüz oyuncu derlemesinde (`ApexBrake.exe -batchmode -nographics -measure …`) gerçek fizik yarışları. Oyuncuyu `PlayerModel.Typical()` sürer; botlar bölümün `RivalFactors` × profil çarpanlarıyla, bölümün araç sınıfı ve vites kutusuyla, geride kalınca yetişme desteğiyle yarışır. Bölüm başına ızgara: güç 3·RivalLevel − 18 … + 24 (adım 6) × 6 tohum; iyi oyuncu için 3·RivalLevel'de 4 tohum. Model: 1000 kampanya (tohum 1234; testler aynısını kullanır).

## Son BalanceTable

| Değer | Seçilen | Aralık |
|---|---|---|
| Taban fiyat İvme / Hız / Lastik / Gelir | 77 / 77 / 77 / 52 | 20–300 |
| Fiyat büyümesi | 1.1300 | 1.06–1.30 |
| İvme / Hız / Lastik etkisi | 1.03 / 1.02 / 1.02 | 1.015–1.05 / 1.01–1.04 / 1.01–1.04 |
| Gelir etkisi | 0.0600 | 0.04–0.15 |
| Bölüm taban ödülü | 33.00 × 1.0580^(bölüm−1) | taban 20–300, büyüme 1.05–1.35 |
| Rakip seviyesi | -2, 0, 0, 2, 2, 4, 5, 5, 5, 7 | −10…40, azalmayan |

## Sonuçlar

- Şehri bitirmek için yarış: medyan **44.0**, 90. yüzdelik 52.0
- Ortalama süre: **55.7 dk** (yarış + 4,5 sn geri sayım/bitiş + 15 sn menü)
- Yarış başına alım: **0.52** (her ≈ 1.9 yarışta bir)
- Ortalama deneme (tüm bölümler): 4.41
- Şehir sonunda fizik çarpanları: Hız 1.156 (zarf ≤ 1.40), İvme 1.254 (zarf ≤ 1.70)
- Ölçülen güç aralığı dışına çıkıldı mı: hayır; 60 denemede bitiremeyen kampanya: 0

| Bölüm | Sınıf | Ort. deneme | 90. yüzdelik | Bölüm başı para | Kazanırken İvme/Hız/Lastik/Gelir | Güç 0'da kazanma | Eğim |
|---|---|---|---|---|---|---|---|
| 1 | van | 1.4 | 2 | 0 | 0.3/0.1/0.0/0.0 | 0.70 | 0.342 |
| 2 | pickup | 5.3 | 9 | 56 | 1.6/1.3/1.0/0.1 | 0.06 | 0.539 |
| 3 | hatchback | 1.7 | 3 | 37 | 2.0/1.7/1.3/0.1 | 0.11 | 0.643 |
| 4 | hatchback | 6.9 | 12 | 43 | 3.2/2.9/2.6/0.2 | 0.00 | 0.581 |
| 5 | classic | 5.6 | 11 | 51 | 4.2/3.8/3.5/0.3 | 0.00 | 0.420 |
| 6 | police | 4.4 | 9 | 55 | 4.8/4.5/4.2/0.4 | 0.00 | 0.451 |
| 7 | police | 3.8 | 8 | 60 | 5.4/5.1/4.8/0.6 | 0.00 | 0.397 |
| 8 | muscle | 2.8 | 5 | 68 | 5.9/5.6/5.3/0.7 | 0.03 | 0.174 |
| 9 | sport | 5.4 | 11 | 71 | 6.8/6.4/6.1/0.8 | 0.00 | 0.319 |
| 10 | sport | 6.7 | 14 | 77 | 7.6/7.3/7.0/1.0 | 0.00 | 0.216 |

## İyi oyuncu duyarlılığı (`PlayerModel.Good()`, güç = 3·RivalLevel, 4 tohum)

| Bölüm | Güç | Kazanma | Oyun dışı | Ortalama oyuncu aynı güçte kazanma olasılığı |
|---|---|---|---|---|
| 1 | 0 | 4/4 | 0 | 0.70 |
| 2 | 0 | 3/4 | 0 | 0.06 |
| 3 | 0 | 0/4 | 0 | 0.11 |
| 4 | 6 | 3/4 | 1 | 0.08 |
| 5 | 6 | 2/4 | 0 | 0.03 |
| 6 | 12 | 1/4 | 0 | 0.20 |
| 7 | 15 | 3/4 | 0 | 0.31 |
| 8 | 15 | 1/4 | 1 | 0.33 |
| 9 | 15 | 3/4 | 0 | 0.07 |
| 10 | 21 | 3/4 | 0 | 0.15 |

## Ölçüm turları

1. Planın ilk rakip tablosu (−6 … 21, adım 3): bölüm 1–2 bedava, sonrası bölüm başına ≈ 10 güç sıçraması → yetişilemez.
2. Adım 1 (−2 … 7): genel hedefler tuttu, bölümler arası dengesiz.
3–4. Bölüm bölüm ince ayar (eğri kaydırma tahmini + doğrulama ölçümü).
5. Drift eklendikten sonra tam yeniden ölçüm; değişen bölümler (1, 3, 4, 6, 8, 9) ayrıca ölçüldü, ekonomi yeniden ayarlandı. Bölüm 1 öğretici: yükseltmesiz de kazanılıyor.

## Modelin sınırları

Oyuncu otomatik bir sürücüyle modellenir; gerçek oyuncunun fren hissi, öğrenmesi ve dikkat dağınıklığı farklıdır. Güç noktası başına 6 tohum olduğundan bölüm bazında deneme tahmini ±2–3 oynayabilir (aynı rakip seviyesi turdan tura böyle değişti). Asıl doğrulama telefonda gerçek oyuncularla oynamaktır.
