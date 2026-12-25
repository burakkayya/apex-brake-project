# Ledger: 17 dünyanın Unity'ye bağlanması (2026-12-25)

Kullanıcı onayı: yeni görünüm "Onaylıyorum" (2026-12-24), Unity'ye bağlama "Evet başla" (2026-12-25).

## Nasıl çalışıyor
- Kaynak: `ArtSource/yeni` modelleri ve `ArtSource/tools/studio` sahneleri. `studio/aktar.py` 170 bölümün yerleşimini, `studio/golge.py` köşe gölgelerini, `tools/unitypaket.py` dünya başına tek paketi yazar: `Assets/_Game/Resources/Dunya/<dünya>.bytes`.
- Oyunda `Dunya/DunyaPaketi` paketi okur, `DunyaZemin` yolu ve araziyi, `DunyaSahnesi` nesneleri ve manzarayı, `DunyaIsigi` ışığı kurar; `DunyaAraba` fizik aracına dünyanın arabasını giydirir ve farları sürer. Fizik değişmedi.
- Gölgelendiriciler `Resources/Golge`: stüdyonun ışığı, sisi, tonu ve bulutları; ek işleme geçişi yok.
- Arayüz kodla kurulur (`UI/*`, `UIKit/*`), renk ve kalıplar `ArtSource/ui/mobil` ile aynı kaynaktan (`unity.py`).
- Sesler: `Resources/Ses/SesBankasi` (dünya ortamı, 85 arabanın motoru, zemin, çarpma, arayüz).
- Editör araçları: `AgentScripts/calis.ps1` (derle, sahne, çekim), `test.ps1`, `video.ps1` + `video.py`.

## Kararlar
- Sahneler elle düzenlenmez; `Apex Brake` kurucuları (`FlowSceneBuilder`, `GrayboxSceneBuilder`, `LevelSceneBuilder`) kurar.
- Dünya başına 10 bölüm; 11-20 sonraki iş. Yükseltmeler (ivme, hız, lastik) her dünyada baştan başlar, gelir taşınır.
- Rampadan sonraki açıklık oyunun kendi atlama boşluğudur; altında dünyanın zemini görünür.
- Güneş yönü bölümün en geniş manzarasına göre seçilir (stüdyonun kısa kesitlerinden farklı olabilir).
- Yolun ve binaların güneş parlaması gün batımında tam, öğlen kısık (`DnMatParlama`).
- `Zaman.Dt`: arayüz animasyonları yükleme takılmasında atlanmaz.
- Eski modeller, dünya resimleri ve kullanılmayan malzemeler projeden kaldırıldı (kullanıcı istedi); git geçmişinde durur.

## Açık kalanlar
- Android desteği kurulu değil; telefonda başarım ve yükleme süresi ölçülmedi (editörde 2,3-3,5 sn).
- Sesler kulakla denetlenmedi.
- Yazı tipi Exo 2; onaylı görseldeki Kanit indirilmedi.
- Kar ve kum taneleri gibi hava parçacıkları yok.
- 2-17. dünyaların denge değerleri tahmin; `BalanceMeasure` ile ölçülmedi.

## Doğrulama (2026-12-25)
- EditMode 125/125, PlayMode 136/136 geçti (25 ölçüm testi `Explicit`, koşulmadı).
- 17 dünyadan oyun içi kesit ve menüden yeni dünyaya tam akış videosu çekildi: `ArtSource/yeni/gosterim/unity_*.mp4` (depoya girmez, `.gitignore`).
- Not: Editör, oynarken dinamik yazı tipi dosyalarını (`Resources/UI/Fonts/*.asset`) 6 KB'tan 7 MB'a şişirir; commit edilmez.
