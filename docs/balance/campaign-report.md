# Kampanya modeli ve denge raporu

Kaynak: `docs/balance/wintable.csv` — görüntüsüz oyuncu derlemesinde (`ApexBrake.exe -batchmode -nographics -measure …`) gerçek fizik yarışları. Oyuncuyu `PlayerModel.Typical()` sürer; botlar bölümün `RivalFactors` × profil çarpanlarıyla, bölümün araç sınıfı ve vites kutusuyla, geride kalınca yetişme desteğiyle yarışır. Bölüm başına ızgara: güç 3·RivalLevel − 18 … + 24 (adım 6) × 6 tohum; iyi oyuncu için 3·RivalLevel'de 4 tohum. Model: 1000 kampanya (tohum 1234; testler aynısını kullanır).

## Son BalanceTable

| Değer | Seçilen | Aralık |
|---|---|---|
| Taban fiyat İvme / Hız / Lastik / Gelir | 73 / 73 / 73 / 86 | 20–300 |
| Fiyat büyümesi | 1.1173 | 1.06–1.30 |
| İvme / Hız / Lastik etkisi | 1.03 / 1.02 / 1.02 | 1.015–1.05 / 1.01–1.04 / 1.01–1.04 |
| Gelir etkisi | 0.0441 | 0.04–0.15 |
| Bölüm taban ödülü | 34.69 × 1.0598^(bölüm−1) | taban 20–300, büyüme 1.05–1.35 |
| Rakip seviyesi | -2, 0, 1, 2, 2, 3, 5, 5, 6, 7 | −10…40, azalmayan |

## Sonuçlar

- Şehri bitirmek için yarış: medyan **45.0**, 90. yüzdelik 51.0
- Ortalama süre: **56.5 dk** (yarış + 4,5 sn geri sayım/bitiş + 15 sn menü)
- Yarış başına alım: **0.56** (her ≈ 1.8 yarışta bir)
- Ortalama deneme (tüm bölümler): 4.54
- Şehir sonunda fizik çarpanları: Hız 1.182 (zarf ≤ 1.40), İvme 1.295 (zarf ≤ 1.70)
- Ölçülen güç aralığı dışına çıkıldı mı: hayır; 60 denemede bitiremeyen kampanya: 0

| Bölüm | Sınıf | Ort. deneme | 90. yüzdelik | Bölüm başı para | Kazanırken İvme/Hız/Lastik/Gelir | Güç 0'da kazanma | Eğim |
|---|---|---|---|---|---|---|---|
| 1 | van | 1.4 | 2 | 0 | 0.3/0.1/0.0/0.0 | 0.70 | 0.342 |
| 2 | pickup | 5.2 | 9 | 60 | 1.7/1.4/1.1/0.0 | 0.06 | 0.539 |
| 3 | hatchback | 6.1 | 11 | 41 | 2.9/2.6/2.3/0.0 | 0.01 | 0.558 |
| 4 | hatchback | 2.0 | 4 | 46 | 3.4/3.1/2.7/0.0 | 0.07 | 0.313 |
| 5 | classic | 3.8 | 7 | 47 | 4.2/3.9/3.5/0.0 | 0.01 | 0.392 |
| 6 | police | 3.0 | 6 | 53 | 4.8/4.5/4.1/0.0 | 0.00 | 0.389 |
| 7 | police | 8.0 | 14 | 54 | 6.2/5.8/5.5/0.1 | 0.00 | 0.493 |
| 8 | muscle | 3.5 | 7 | 66 | 6.8/6.5/6.2/0.1 | 0.00 | 0.266 |
| 9 | sport | 8.4 | 15 | 70 | 8.1/7.8/7.5/0.1 | 0.00 | 0.505 |
| 10 | sport | 4.0 | 8 | 81 | 8.7/8.4/8.1/0.2 | 0.00 | 0.240 |

## İyi oyuncu duyarlılığı (`PlayerModel.Good()`, güç = 3·RivalLevel, 4 tohum)

| Bölüm | Güç | Kazanma | Oyun dışı | Ortalama oyuncu aynı güçte kazanma olasılığı |
|---|---|---|---|---|
| 1 | 0 | 4/4 | 0 | 0.70 |
| 2 | 0 | 2/4 | 0 | 0.06 |
| 3 | 3 | 0/4 | 0 | 0.03 |
| 4 | 6 | 2/4 | 0 | 0.35 |
| 5 | 6 | 2/4 | 0 | 0.06 |
| 6 | 9 | 1/4 | 1 | 0.12 |
| 7 | 15 | 3/4 | 0 | 0.08 |
| 8 | 15 | 0/4 | 1 | 0.14 |
| 9 | 18 | 3/4 | 0 | 0.02 |
| 10 | 21 | 3/4 | 0 | 0.13 |

## Ölçüm turları

1. Planın ilk rakip tablosu (−6 … 21, adım 3): bölüm 1–2 bedava, sonrası bölüm başına ≈ 10 güç sıçraması → yetişilemez.
2. Adım 1 (−2 … 7): genel hedefler tuttu, bölümler arası dengesiz.
3–4. Bölüm bölüm ince ayar (eğri kaydırma tahmini + doğrulama ölçümü); bölüm 9 ayrıca yeniden ölçüldü.

## Modelin sınırları

Oyuncu otomatik bir sürücüyle modellenir; gerçek oyuncunun fren hissi, öğrenmesi ve dikkat dağınıklığı farklıdır. Güç noktası başına 6 tohum olduğundan bölüm bazında deneme tahmini ±2–3 oynayabilir (aynı rakip seviyesi turdan tura böyle değişti). Asıl doğrulama telefonda gerçek oyuncularla oynamaktır.
