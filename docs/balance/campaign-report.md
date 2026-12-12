# Kampanya modeli ve denge raporu

Kaynak: `docs/balance/wintable.csv` — görüntüsüz oyuncu derlemesinde (`ApexBrake.exe -batchmode -nographics -measure …`) gerçek fizik yarışları. Oyuncuyu `PlayerModel.Typical()` sürer; botlar bölümün `RivalFactors` × profil çarpanlarıyla, bölümün araç sınıfı ve vites kutusuyla, geride kalınca yetişme desteğiyle yarışır. Bölüm başına ızgara: güç 3·RivalLevel − 18 … + 24 (adım 6) × 6 tohum; iyi oyuncu için 3·RivalLevel'de 4 tohum. Model: 1000 kampanya (tohum 1234; testler aynısını kullanır).

## Son BalanceTable

| Değer | Seçilen | Aralık |
|---|---|---|
| Taban fiyat İvme / Hız / Lastik / Gelir | 73 / 73 / 73 / 86 | 20–300 |
| Fiyat büyümesi | 1.1350 | 1.06–1.30 |
| İvme / Hız / Lastik etkisi | 1.03 / 1.02 / 1.02 | 1.015–1.05 / 1.01–1.04 / 1.01–1.04 |
| Gelir etkisi | 0.0441 | 0.04–0.15 |
| Bölüm taban ödülü | 34.69 × 1.0571^(bölüm−1) | taban 20–300, büyüme 1.05–1.35 |
| Rakip seviyesi | -1, 0, 0, 2, 2, 4, 5, 6, 7, 7 | −10…40, azalmayan |

## Sonuçlar

- Şehri bitirmek için yarış: medyan **49.0**, 90. yüzdelik 55.0
- Ortalama süre: **60.7 dk** (yarış + 4,5 sn geri sayım/bitiş + 15 sn menü)
- Yarış başına alım: **0.52** (her ≈ 1.9 yarışta bir)
- Ortalama deneme (tüm bölümler): 4.88
- Şehir sonunda fizik çarpanları: Hız 1.181 (zarf ≤ 1.40), İvme 1.294 (zarf ≤ 1.70)
- Ölçülen güç aralığı dışına çıkıldı mı: hayır; 60 denemede bitiremeyen kampanya: 0

| Bölüm | Sınıf | Ort. deneme | 90. yüzdelik | Bölüm başı para | Kazanırken İvme/Hız/Lastik/Gelir | Güç 0'da kazanma | Eğim |
|---|---|---|---|---|---|---|---|
| 1 | van | 1.0 | 1 | 0 | 0.0/0.0/0.0/0.0 | 0.99 | 0.000 |
| 2 | pickup | 2.8 | 5 | 69 | 1.1/0.8/0.4/0.0 | 0.25 | 0.511 |
| 3 | hatchback | 2.9 | 5 | 45 | 1.8/1.4/1.1/0.0 | 0.08 | 0.570 |
| 4 | hatchback | 8.3 | 13 | 37 | 3.4/3.0/2.7/0.0 | 0.00 | 0.543 |
| 5 | classic | 5.3 | 10 | 48 | 4.5/4.1/3.8/0.0 | 0.00 | 0.362 |
| 6 | police | 8.9 | 16 | 56 | 5.8/5.5/5.2/0.0 | 0.00 | 0.519 |
| 7 | police | 4.3 | 9 | 73 | 6.5/6.2/5.9/0.0 | 0.00 | 0.493 |
| 8 | muscle | 5.1 | 10 | 76 | 7.3/7.0/6.6/0.1 | 0.00 | 0.240 |
| 9 | sport | 6.5 | 13 | 81 | 8.2/7.9/7.5/0.1 | 0.00 | 0.271 |
| 10 | sport | 3.8 | 8 | 93 | 8.7/8.4/8.1/0.1 | 0.00 | 0.216 |

## İyi oyuncu duyarlılığı (`PlayerModel.Good()`, güç = 3·RivalLevel, 4 tohum)

| Bölüm | Güç | Kazanma | Oyun dışı | Ortalama oyuncu aynı güçte kazanma olasılığı |
|---|---|---|---|---|
| 1 | 0 | 3/4 | 0 | 0.99 |
| 2 | 0 | 2/4 | 0 | 0.25 |
| 3 | 0 | 0/4 | 0 | 0.08 |
| 4 | 6 | 3/4 | 0 | 0.06 |
| 5 | 6 | 0/4 | 0 | 0.04 |
| 6 | 12 | 3/4 | 0 | 0.03 |
| 7 | 15 | 3/4 | 0 | 0.08 |
| 8 | 18 | 2/4 | 0 | 0.13 |
| 9 | 21 | 2/4 | 1 | 0.10 |
| 10 | 21 | 3/4 | 0 | 0.15 |

## Ölçüm turları

1. Planın ilk rakip tablosu (−6 … 21, adım 3): bölüm 1–2 bedava, sonrası bölüm başına ≈ 10 güç sıçraması → yetişilemez.
2. Adım 1 (−2 … 7): genel hedefler tuttu, bölümler arası dengesiz.
3–4. Bölüm bölüm ince ayar (eğri kaydırma tahmini + doğrulama ölçümü).
5. Drift eklendikten sonra tam yeniden ölçüm; değişen bölümler (1, 3, 4, 6, 8, 9) ayrıca ölçüldü, ekonomi yeniden ayarlandı. Bölüm 1 öğretici: yükseltmesiz de kazanılıyor.

## Modelin sınırları

Oyuncu otomatik bir sürücüyle modellenir; gerçek oyuncunun fren hissi, öğrenmesi ve dikkat dağınıklığı farklıdır. Güç noktası başına 6 tohum olduğundan bölüm bazında deneme tahmini ±2–3 oynayabilir (aynı rakip seviyesi turdan tura böyle değişti). Asıl doğrulama telefonda gerçek oyuncularla oynamaktır.
