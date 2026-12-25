using UnityEngine;
using UnityEngine.Rendering;
using ApexBrake.Game;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Dunya
{
    /// <summary>
    /// Yarış sahnesini dünyanın paketiyle giydirir: pist her kurulduğunda o bölümün sahnesini kurar, oyuncuya kendi arabasını, rakiplere dünyanın arabalarını giydirir,
    /// güneşi ve kamerayı bölüme göre ayarlar. Paket yoksa yarış eski görünümüyle sürer.
    /// </summary>
    [DefaultExecutionOrder(-60)]
    public sealed class DunyaYonetici : MonoBehaviour
    {
        public RaceManager race;
        public TrackBuilder track;
        public Light gunes;
        public Camera kamera;

        DunyaPaketi _paket, _misafir;
        public DunyaPaketi Paket => _paket;
        public DunyaSahnesi Sahne { get; private set; }
        /// <summary>Son kurulumun süresi (ms); ölçüm için.</summary>
        public float KurulumMs { get; private set; }

        void OnEnable()
        {
            if (track != null) track.Built += PistKuruldu;
            if (race != null) race.SkinOverride = Giydir;
        }

        void OnDisable()
        {
            if (track != null) track.Built -= PistKuruldu;
            if (race != null && race.SkinOverride == Giydir) race.SkinOverride = null;
        }

        void PistKuruldu(TrackBuilder tb)
        {
            var sure = System.Diagnostics.Stopwatch.StartNew();
            if (Sahne != null) { Sahne.gameObject.SetActive(false); Destroy(Sahne.gameObject); Sahne = null; }
            string ad = DunyaPaketi.Anahtarlar[Mathf.Clamp(tb.world, 1, DunyaPaketi.Anahtarlar.Length) - 1];
            if (_paket == null || _paket.Anahtar != ad) { _paket?.Dispose(); _paket = DunyaPaketi.Yukle(tb.world); }
            if (_paket == null || tb.level < 1) return;

            foreach (var r in tb.GetComponentsInChildren<Renderer>(true)) r.enabled = false;   // fizik parçaları görünmez, çarpıştırıcıları kalır
            SesBankasi.Dunya = tb.world;
            Sahne = DunyaSahnesi.Kur(null, _paket, tb.level, tb.Path, LevelCatalog.Get(tb.world, tb.level).Pieces);
            Shader.SetGlobalVector("_DnToz", Color.Lerp(Color.white * .8f, Sahne.Bolum.Toz, .45f).linear);
            RenderSettings.fog = false; RenderSettings.skybox = null; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.gray;
            if (gunes != null) gunes.transform.rotation = Quaternion.LookRotation(-Sahne.Bolum.Gunes);
            var k = kamera != null ? kamera : Camera.main;
            if (k != null) Sahne.KamerayaBagla(k);
            if (k != null && race != null) { if (!TryGetComponent<HizIzi>(out var iz)) iz = gameObject.AddComponent<HizIzi>(); iz.race = race; iz.kamera = k; iz.sahne = Sahne; }
            if (race != null) race.RefreshSkins();
            if (!TryGetComponent<KendiIz>(out var kendi)) kendi = gameObject.AddComponent<KendiIz>(); kendi.Bagla(race, track, FindAnyObjectByType<RaceSession>());
            KurulumMs = sure.ElapsedMilliseconds;
            Debug.Log($"[Dunya] {_paket.Ad} bölüm {tb.level}: {Sahne.NesneSayisi} nesne, {KurulumMs:0} ms");
        }

        /// <summary>Yarışçının arabasını giydirir; oyuncu başka dünyanın arabasıyla geldiyse o dünyanın paketi de açılır.</summary>
        bool Giydir(RacerEntry e)
        {
            if (_paket == null || Sahne == null) return false;
            int araba = e.Car >= 0 ? e.Car : Cars.Id(track.world, e.Index % Cars.PerWorld), dunya = Cars.World(araba), yer = Cars.Slot(araba); var p = _paket;
            if (dunya != track.world)
            {
                if (_misafir == null || _misafir.Anahtar != DunyaPaketi.Anahtarlar[dunya - 1]) { _misafir?.Dispose(); _misafir = DunyaPaketi.Yukle(dunya); }
                if (_misafir != null) p = _misafir;
            }
            DunyaAraba.Giydir(e, p, yer, Sahne); e.Paint = p.Arabalar[yer].Boya.gamma;
            var fx = e.Motor.GetComponent<VehicleFx>(); if (fx != null && SesBankasi.I != null) fx.SetEngine(SesBankasi.I.MotorSec(dunya, yer));
            return true;
        }

        void OnDestroy() { _paket?.Dispose(); _paket = null; _misafir?.Dispose(); _misafir = null; }
    }
}
