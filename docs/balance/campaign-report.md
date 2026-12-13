# Kampanya modeli ve denge raporu

Kaynak: `docs/balance/wintable.csv` — görüntüsüz oyuncu derlemesinde (`ApexBrake.exe -batchmode -nographics -measure …`) gerçek fizik yarışları. Oyuncuyu `PlayerModel.Typical()` sürer; botlar bölümün `RivalFactors` × profil çarpanlarıyla, bölümün araç sınıfı ve vites kutusuyla, geride kalınca yetişme desteğiyle yarışır. Bölüm başına ızgara: güç 3·RivalLevel − 18 … + 24 (adım 6) × 12 tohum; iyi oyuncu için 3·RivalLevel'de 4 tohum. Model: 1000 kampanya (tohum 1234; testler aynısını kullanır).

## Son BalanceTable

| Değer | Seçilen | Aralık |
|---|---|---|
| Taban fiyat İvme / Hız / Lastik / Gelir | 69 / 69 / 69 / 55 | 20–300 |
| Fiyat büyümesi | 1.1245 | 1.06–1.30 |
| İvme / Hız / Lastik etkisi | 1.03 / 1.02 / 1.02 | 1.015–1.05 / 1.01–1.04 / 1.01–1.04 |
| Gelir etkisi | 0.0864 | 0.04–0.15 |
| Bölüm taban ödülü | 33.00 × 1.0500^(bölüm−1) | taban 20–300, büyüme 1.05–1.35 |
| Rakip seviyesi | -2, 0, 0, 2, 2, 4, 5, 5, 5, 7 | −10…40, azalmayan |

## Sonuçlar

- Şehri bitirmek için yarış: medyan **44.0**, 90. yüzdelik 51.0
- Ortalama süre: **56.3 dk** (yarış + 4,5 sn geri sayım/bitiş + 15 sn menü)
- Yarış başına alım: **0.56** (her ≈ 1.8 yarışta bir)
- Ortalama deneme (tüm bölümler): 4.40
- Şehir sonunda fizik çarpanları: Hız 1.170 (zarf ≤ 1.40), İvme 1.277 (zarf ≤ 1.70)
- Ölçülen güç aralığı dışına çıkıldı mı: hayır; 60 denemede bitiremeyen kampanya: 0

| Bölüm | Sınıf | Ort. deneme | 90. yüzdelik | Bölüm başı para | Kazanırken İvme/Hız/Lastik/Gelir | Güç 0'da kazanma | Eğim |
|---|---|---|---|---|---|---|---|
| 1 | van | 1.1 | 1 | 0 | 0.1/0.0/0.0/0.0 | 0.93 | 0.226 |
| 2 | pickup | 3.6 | 7 | 64 | 1.4/1.0/0.7/0.1 | 0.16 | 0.415 |
| 3 | hatchback | 2.5 | 5 | 36 | 2.0/1.6/1.3/0.1 | 0.16 | 0.335 |
| 4 | hatchback | 3.7 | 7 | 34 | 2.8/2.5/2.1/0.2 | 0.05 | 0.325 |
| 5 | classic | 6.8 | 12 | 39 | 4.1/3.8/3.4/0.3 | 0.01 | 0.335 |
| 6 | police | 5.8 | 11 | 46 | 5.1/4.8/4.5/0.4 | 0.00 | 0.559 |
| 7 | police | 6.3 | 12 | 54 | 6.1/5.8/5.5/0.5 | 0.00 | 0.485 |
| 8 | muscle | 2.5 | 5 | 61 | 6.5/6.2/5.9/0.6 | 0.00 | 0.600 |
| 9 | sport | 4.7 | 9 | 66 | 7.3/6.9/6.7/0.8 | 0.00 | 0.425 |
| 10 | sport | 7.0 | 14 | 70 | 8.3/7.9/7.6/1.0 | 0.00 | 0.281 |

## İyi oyuncu duyarlılığı (`PlayerModel.Good()`, güç = 3·RivalLevel, 4 tohum)

| Bölüm | Güç | Kazanma | Oyun dışı | Ortalama oyuncu aynı güçte kazanma olasılığı |
|---|---|---|---|---|
| 1 | 0 | 4/4 | 0 | 0.93 |
| 2 | 0 | 0/4 | 0 | 0.16 |
| 3 | 0 | 0/4 | 0 | 0.16 |
| 4 | 6 | 2/4 | 0 | 0.27 |
| 5 | 6 | 0/4 | 0 | 0.05 |
| 6 | 12 | 2/4 | 0 | 0.12 |
| 7 | 15 | 1/4 | 0 | 0.10 |
| 8 | 15 | 1/4 | 0 | 0.14 |
| 9 | 15 | 2/4 | 0 | 0.03 |
| 10 | 21 | 2/4 | 0 | 0.10 |

## Ölçüm turları

1. Planın ilk rakip tablosu (−6 … 21, adım 3): bölüm 1–2 bedava, sonrası bölüm başına ≈ 10 güç sıçraması → yetişilemez.
2. Adım 1 (−2 … 7): genel hedefler tuttu, bölümler arası dengesiz.
3–4. Bölüm bölüm ince ayar (eğri kaydırma tahmini + doğrulama ölçümü).
5. Drift eklendikten sonra tam yeniden ölçüm; değişen bölümler (1, 3, 4, 6, 8, 9) ayrıca ölçüldü, ekonomi yeniden ayarlandı. Bölüm 1 öğretici: yükseltmesiz de kazanılıyor.

## Modelin sınırları

Oyuncu otomatik bir sürücüyle modellenir; gerçek oyuncunun fren hissi, öğrenmesi ve dikkat dağınıklığı farklıdır. Güç noktası başına 12 tohumla bölüm bazında deneme tahmini yaklaşık ±1–2 oynayabilir (6 tohumla turdan tura ±3 oynuyordu). Asıl doğrulama telefonda gerçek oyuncularla oynamaktır.
