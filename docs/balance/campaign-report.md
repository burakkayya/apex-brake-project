# Kampanya modeli ve denge raporu

Kaynak: `docs/balance/wintable.csv` — görüntüsüz oyuncu derlemesinde (`ApexBrake.exe -batchmode -nographics -measure …`) gerçek fizik yarışları. Oyuncuyu `PlayerModel.Typical()` sürer; botlar bölümün `RivalFactors` × profil çarpanlarıyla, bölümün araç sınıfı ve vites kutusuyla, geride kalınca yetişme desteğiyle yarışır. Bölüm başına ızgara: güç 3·RivalLevel − 18 … + 24 (adım 6) × 12 tohum; iyi oyuncu için 3·RivalLevel'de 4 tohum. Model: 1000 kampanya (tohum 1234; testler aynısını kullanır).

## Son BalanceTable

| Değer | Seçilen | Aralık |
|---|---|---|
| Taban fiyat İvme / Hız / Lastik / Gelir | 74 / 74 / 74 / 41 | 20–300 |
| Fiyat büyümesi | 1.1279 | 1.06–1.30 |
| İvme / Hız / Lastik etkisi | 1.03 / 1.02 / 1.02 | 1.015–1.05 / 1.01–1.04 / 1.01–1.04 |
| Gelir etkisi | 0.0572 | 0.04–0.15 |
| Bölüm taban ödülü | 29.80 × 1.0500^(bölüm−1) | taban 20–300, büyüme 1.05–1.35 |
| Rakip seviyesi | -7, -5, -2, 0, 0, 0, 1, 1, 3, 3 | −10…40, azalmayan |

## Sonuçlar

- Şehri bitirmek için yarış: medyan **40.0**, 90. yüzdelik 49.0
- Ortalama süre: **51.7 dk** (yarış + 4,5 sn geri sayım/bitiş + 15 sn menü)
- Yarış başına alım: **0.53** (her ≈ 1.9 yarışta bir)
- Ortalama deneme (tüm bölümler): 4.04
- Şehir sonunda fizik çarpanları: Hız 1.140 (zarf ≤ 1.40), İvme 1.227 (zarf ≤ 1.70)
- Ölçülen güç aralığı dışına çıkıldı mı: hayır; 60 denemede bitiremeyen kampanya: 0

| Bölüm | Sınıf | Ort. deneme | 90. yüzdelik | Bölüm başı para | Kazanırken İvme/Hız/Lastik/Gelir | Güç 0'da kazanma | Eğim |
|---|---|---|---|---|---|---|---|
| 1 | van | 1.1 | 1 | 0 | 0.1/0.0/0.0/0.0 | 0.91 | 0.765 |
| 2 | pickup | 1.9 | 4 | 58 | 1.0/0.5/0.1/0.0 | 0.51 | 0.146 |
| 3 | hatchback | 4.3 | 8 | 40 | 1.7/1.4/1.1/0.2 | 0.11 | 0.307 |
| 4 | hatchback | 5.2 | 11 | 32 | 2.6/2.3/2.0/0.3 | 0.08 | 0.183 |
| 5 | classic | 5.0 | 11 | 46 | 3.4/3.1/2.8/0.5 | 0.09 | 0.111 |
| 6 | police | 4.0 | 8 | 46 | 4.1/3.8/3.5/0.6 | 0.06 | 0.165 |
| 7 | police | 4.6 | 9 | 50 | 4.8/4.5/4.2/0.8 | 0.03 | 0.161 |
| 8 | muscle | 5.9 | 12 | 61 | 5.7/5.4/5.1/1.1 | 0.01 | 0.198 |
| 9 | sport | 4.1 | 9 | 64 | 6.3/6.0/5.7/1.2 | 0.03 | 0.136 |
| 10 | sport | 4.2 | 9 | 69 | 6.9/6.6/6.3/1.4 | 0.04 | 0.113 |

## İyi oyuncu duyarlılığı (`PlayerModel.Good()`, güç = 3·RivalLevel, 4 tohum)

| Bölüm | Güç | Kazanma | Oyun dışı | Ortalama oyuncu aynı güçte kazanma olasılığı |
|---|---|---|---|---|
| 1 | 0 | 4/4 | 0 | 0.91 |
| 2 | 0 | 3/4 | 0 | 0.51 |
| 3 | 0 | 3/4 | 0 | 0.11 |
| 4 | 0 | 0/4 | 0 | 0.08 |
| 5 | 0 | 1/4 | 0 | 0.09 |
| 6 | 0 | 0/4 | 1 | 0.06 |
| 7 | 3 | 0/4 | 0 | 0.05 |
| 8 | 3 | 2/4 | 0 | 0.02 |
| 9 | 9 | 1/4 | 0 | 0.10 |
| 10 | 9 | 0/4 | 0 | 0.09 |

## Ölçüm turları

1. Planın ilk rakip tablosu (−6 … 21, adım 3): bölüm 1–2 bedava, sonrası bölüm başına ≈ 10 güç sıçraması → yetişilemez.
2. Adım 1 (−2 … 7): genel hedefler tuttu, bölümler arası dengesiz.
3–4. Bölüm bölüm ince ayar (eğri kaydırma tahmini + doğrulama ölçümü).
5. Drift eklendikten sonra tam yeniden ölçüm; değişen bölümler (1, 3, 4, 6, 8, 9) ayrıca ölçüldü, ekonomi yeniden ayarlandı. Bölüm 1 öğretici: yükseltmesiz de kazanılıyor.

## Modelin sınırları

Oyuncu otomatik bir sürücüyle modellenir; gerçek oyuncunun fren hissi, öğrenmesi ve dikkat dağınıklığı farklıdır. Güç noktası başına 12 tohumla bölüm bazında deneme tahmini yaklaşık ±1–2 oynayabilir (6 tohumla turdan tura ±3 oynuyordu). Asıl doğrulama telefonda gerçek oyuncularla oynamaktır.
