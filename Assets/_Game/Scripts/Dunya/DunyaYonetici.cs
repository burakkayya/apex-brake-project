using UnityEngine;
using UnityEngine.Rendering;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Dunya
{
    /// <summary>
    /// Yarış sahnesini dünyanın paketiyle giydirir: pist her kurulduğunda o bölümün sahnesini kurar, beş yarışçıya dünyanın beş arabasını verir,
    /// güneşi ve kamerayı bölüme göre ayarlar. Paket yoksa yarış eski görünümüyle sürer.
    /// </summary>
    [DefaultExecutionOrder(-60)]
    public sealed class DunyaYonetici : MonoBehaviour
    {
        public RaceManager race;
        public TrackBuilder track;
        public Light gunes;
        public Camera kamera;
        public RaceHud gosterge;

        DunyaPaketi _paket;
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
            Sahne = DunyaSahnesi.Kur(null, _paket, tb.level, tb.Path, Game.LevelCatalog.Get(tb.world, tb.level).Pieces);
            Shader.SetGlobalVector("_DnToz", Color.Lerp(Color.white * .8f, Sahne.Bolum.Toz, .45f).linear);
            RenderSettings.fog = false; RenderSettings.skybox = null; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.gray;
            if (gunes != null) gunes.transform.rotation = Quaternion.LookRotation(-Sahne.Bolum.Gunes);
            var k = kamera != null ? kamera : Camera.main;
            if (k != null) Sahne.KamerayaBagla(k);
            if (k != null && race != null) { if (!TryGetComponent<HizIzi>(out var iz)) iz = gameObject.AddComponent<HizIzi>(); iz.race = race; iz.kamera = k; iz.sahne = Sahne; }
            if (race != null) race.RefreshSkins();
            if (gosterge == null) gosterge = FindAnyObjectByType<RaceHud>();
            if (gosterge != null) { gosterge.IntroTitle = Localization.WorldNames.Level(tb.world, tb.level); gosterge.IntroSub = $"{Localization.WorldNames.World(tb.world)}, {Localization.LanguageService.Format("main_level_sub", tb.level)}"; }
            KurulumMs = sure.ElapsedMilliseconds;
            Debug.Log($"[Dunya] {_paket.Ad} bölüm {tb.level}: {Sahne.NesneSayisi} nesne, {KurulumMs:0} ms");
        }

        bool Giydir(RacerEntry e)
        {
            if (_paket == null || Sahne == null) return false;
            int no = ArabaNo(e.Index, Sahne.BolumNo); DunyaAraba.Giydir(e, _paket, no, Sahne);
            var fx = e.Motor.GetComponent<VehicleFx>(); if (fx != null && SesBankasi.I != null) fx.SetEngine(SesBankasi.I.MotorSec(SesBankasi.Dunya, no));
            return true;
        }

        /// <summary>Oyuncunun arabası bölümle değişir (beş araba sırayla); rakipler kalan dördünü sürer.</summary>
        public static int ArabaNo(int yarisci, int bolum) => (bolum - 1 + yarisci) % 5;

        void OnDestroy() { _paket?.Dispose(); _paket = null; }
    }
}
