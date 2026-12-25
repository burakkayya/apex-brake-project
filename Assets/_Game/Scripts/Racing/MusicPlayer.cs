using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Oyun boyunca çalan müzik (sahneler arası yaşar). Menünün ve dört dünya grubunun kendi parçası vardır. Yarış parçası iki eş katmandır:
    /// davul ve bas hep çalar, ezgi heyecanla açılır. Fren yapınca müzik suyun altına girer gibi boğulur, bırakınca açılır.
    /// </summary>
    public sealed class MusicPlayer : MonoBehaviour
    {
        public const float MenuVolume = 0.34f, RaceVolume = 0.24f;
        static MusicPlayer _instance;
        AudioSource _a, _b; AudioLowPassFilter _suz;
        float _target = MenuVolume, _ses, _bSes, _kesim = 1f, _bekleme; int _parca = -1; bool _yaris, _bekliyor;

        /// <summary>Yarışın heyecanı (0..1): ezgi katmanını açar.</summary>
        public static float Heyecan;
        /// <summary>Müziğin boğulması (0..1): fren basıncı.</summary>
        public static float Bogma;

        public static void Ensure(bool race)
        {
            if (_instance == null)
            {
                var go = new GameObject("Music");
                DontDestroyOnLoad(go);
                _instance = go.AddComponent<MusicPlayer>();
                _instance._a = Kaynak(go); _instance._b = Kaynak(go); _instance._suz = go.AddComponent<AudioLowPassFilter>(); _instance._suz.cutoffFrequency = 22000f; _instance._suz.enabled = false;
            }
            _instance._yaris = race; _instance._target = race ? RaceVolume : MenuVolume; Heyecan = 0f; Bogma = 0f;
        }

        static AudioSource Kaynak(GameObject go) { var s = go.AddComponent<AudioSource>(); s.loop = true; s.spatialBlend = 0f; s.volume = 0f; s.playOnAwake = false; s.ignoreListenerPause = true; return s; }

        static bool Hazir(AudioClip k) => k == null || k.loadState == AudioDataLoadState.Loaded || k.loadState == AudioDataLoadState.Failed;
        // bankadan gelen eski parçanın verisi bellekten çıkar (kodla üretilen yedek parça kalır)
        static void Bosalt(AudioClip eski, AudioClip a, AudioClip b) { if (eski != null && eski != a && eski != b && !eski.preloadAudioData) eski.UnloadAudioData(); }

        void Update()
        {
            float dt = Time.unscaledDeltaTime; var bk = SesBankasi.I; int iste = _yaris ? SesBankasi.MuzikSec(SesBankasi.Dunya) : 0;
            if (iste != _parca)
            {
                _ses = Mathf.MoveTowards(_ses, 0f, dt * 1.4f);          // önce eski parça söner
                if (_ses <= 0f || !_a.isPlaying)
                {
                    _parca = iste; var a = bk != null ? SesBankasi.Sec(bk.muzikA, iste) : null; var b = a != null && bk.muzikB != null && iste < bk.muzikB.Length ? bk.muzikB[iste] : null;
                    _a.Stop(); _b.Stop(); Bosalt(_a.clip, a, b); Bosalt(_b.clip, a, b);
                    _a.clip = a != null ? a : SfxSynth.MusicLoop(); _b.clip = b; _bSes = 0f; _a.clip.LoadAudioData(); if (b != null) b.LoadAudioData(); _bekliyor = true; _bekleme = 0f;
                }
            }
            else _ses = Mathf.MoveTowards(_ses, GameSettings.MusicOn ? _target : 0f, dt * .4f);
            if (_bekliyor)
            {
                // iki katman aynı anda başlamalı: ikisinin de verisi yüklenince zamanlanır
                _bekleme += dt; if ((!Hazir(_a.clip) || !Hazir(_b.clip)) && _bekleme < 5f) { _ses = 0f; return; }
                _bekliyor = false; double t = AudioSettings.dspTime + .15; _a.PlayScheduled(t); if (_b.clip != null) _b.PlayScheduled(t);
            }
            _bSes = Mathf.MoveTowards(_bSes, _yaris ? Heyecan : 0f, dt * .7f);
            _a.volume = _ses; _b.volume = _ses * Mathf.Sqrt(_bSes);
            _kesim = Mathf.MoveTowards(_kesim, _yaris ? 1f - Bogma : 1f, dt * (1f - Bogma < _kesim ? 5f : 2.2f));
            bool suz = _kesim < .99f; if (_suz.enabled != suz) _suz.enabled = suz; if (suz) _suz.cutoffFrequency = 420f * Mathf.Pow(48f, _kesim);
        }
    }
}
