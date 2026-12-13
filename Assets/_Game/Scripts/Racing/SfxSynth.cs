using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Kodla üretilen kısa sesler ve müzik döngüsü (ses paketi gerektirmez; her klip bir kez üretilip saklanır). Gerçek kayıtlarla
    /// değiştirilebilir: çağıranlar yalnızca AudioClip ister.
    /// </summary>
    public static class SfxSynth
    {
        public const int Rate = 44100;
        static readonly Dictionary<string, AudioClip> Cache = new Dictionary<string, AudioClip>();
        static System.Random _rnd = new System.Random(7);

        static AudioClip Make(string name, float seconds, System.Func<float, float> f)
        {
            if (Cache.TryGetValue(name, out var c) && c != null) return c;
            int n = Mathf.Max(1, (int)(seconds * Rate));
            var data = new float[n];
            for (int i = 0; i < n; i++) data[i] = Mathf.Clamp(f(i / (float)Rate), -1f, 1f);
            c = AudioClip.Create(name, n, 1, Rate, false);
            c.SetData(data, 0);
            Cache[name] = c;
            return c;
        }

        static float Noise() => (float)(_rnd.NextDouble() * 2.0 - 1.0);
        static float Env(float t, float attack, float decay) => t < attack ? t / attack : Mathf.Exp(-(t - attack) / decay);

        /// <summary>Vites geçişi: kısa mekanik tık (alçak darbe + metal tıkırtı).</summary>
        public static AudioClip GearClunk() => Make("gear_clunk", 0.14f, t =>
            Env(t, 0.002f, 0.025f) * (0.8f * Mathf.Sin(2 * Mathf.PI * 95f * t) + 0.35f * Noise()) +
            Env(t, 0.001f, 0.008f) * 0.4f * Mathf.Sin(2 * Mathf.PI * 2100f * t));

        /// <summary>Turbo boşaltma: inen perdeli süzülmüş gürültü (pışş).</summary>
        public static AudioClip TurboBlowOff()
        {
            float lp = 0f;
            return Make("turbo_bov", 0.38f, t =>
            {
                float k = Mathf.Lerp(0.55f, 0.12f, t / 0.38f);    // süzgeç: tizden peseye
                lp += k * (Noise() - lp);
                return 0.75f * Env(t, 0.01f, 0.12f) * lp + 0.12f * Env(t, 0.005f, 0.05f) * Mathf.Sin(2 * Mathf.PI * Mathf.Lerp(1800f, 700f, t / 0.38f) * t);
            });
        }

        /// <summary>Çarpışma: gövde darbesi.</summary>
        public static AudioClip Impact()
        {
            float lp = 0f;
            return Make("impact", 0.35f, t =>
            {
                lp += 0.25f * (Noise() - lp);
                return Env(t, 0.002f, 0.07f) * (0.9f * Mathf.Sin(2 * Mathf.PI * 60f * t) + 0.9f * lp) + Env(t, 0.001f, 0.03f) * 0.3f * Noise();
            });
        }

        public static AudioClip Beep(float freq, float seconds) => Make($"beep_{freq:0}_{seconds:0.00}", seconds, t =>
            0.45f * Env(t, 0.005f, seconds * 0.6f) * (Mathf.Sin(2 * Mathf.PI * freq * t) + 0.3f * Mathf.Sin(4 * Mathf.PI * freq * t)));

        /// <summary>Bitiş melodisi (yükselen üç nota).</summary>
        public static AudioClip FinishChime() => Make("finish_chime", 0.9f, t =>
        {
            float[] f = { 659.3f, 830.6f, 987.8f };
            float v = 0f;
            for (int i = 0; i < 3; i++) { float st = t - i * 0.14f; if (st > 0f) v += 0.3f * Env(st, 0.005f, 0.35f) * Mathf.Sin(2 * Mathf.PI * f[i] * st); }
            return v;
        });

        public static AudioClip Click() => Make("ui_click", 0.05f, t => 0.5f * Env(t, 0.001f, 0.012f) * Mathf.Sin(2 * Mathf.PI * 1400f * t));

        public static AudioClip Purchase() => Make("ui_buy", 0.35f, t =>
        {
            float a = t < 0.09f ? Mathf.Sin(2 * Mathf.PI * 880f * t) : Mathf.Sin(2 * Mathf.PI * 1318.5f * t);
            return 0.4f * Env(t < 0.09f ? t : t - 0.09f, 0.004f, 0.12f) * a;
        });

        /// <summary>
        /// Müzik döngüsü: 120 BPM, 8 ölçü (16 sn) — dört zamanlı davul (kick, clap, hi-hat), La minör bas ve arpej. Kesintisiz döner.
        /// </summary>
        public static AudioClip MusicLoop()
        {
            const float bpm = 120f, beat = 60f / bpm, len = beat * 32f;
            float[] roots = { 110f, 110f, 87.31f, 87.31f, 130.81f, 130.81f, 98f, 98f };   // A A F F C C G G
            float[] arp = { 1f, 1.5f, 2f, 1.5f, 1.2f, 1.5f, 2f, 2.4f };
            var rnd = new System.Random(3);
            float hatLp = 0f;
            return Make("music_loop", len, t =>
            {
                float bt = t / beat; int beatI = (int)bt; float inBeat = bt - beatI; float tb = inBeat * beat;
                int bar = (beatI / 4) % 8; float root = roots[bar];
                float kick = Env(tb, 0.001f, 0.09f) * Mathf.Sin(2 * Mathf.PI * (50f + 90f * Mathf.Exp(-tb * 40f)) * tb) * 0.75f;
                float n = (float)(rnd.NextDouble() * 2 - 1);
                float clap = (beatI % 2 == 1) ? Env(tb, 0.002f, 0.06f) * n * 0.25f : 0f;
                float eighth = (bt * 2f) - Mathf.Floor(bt * 2f); float te = eighth * beat * 0.5f;
                hatLp += 0.6f * (n - hatLp);
                float hat = Env(te, 0.001f, 0.02f) * (n - hatLp) * 0.12f;
                float bassEnv = Env(te, 0.004f, 0.18f);
                float bass = bassEnv * (Mathf.Sin(2 * Mathf.PI * root * t) + 0.4f * Mathf.Sin(2 * Mathf.PI * root * 2f * t)) * 0.28f;
                int sixteenth = (int)(bt * 4f) % 8; float ts = (bt * 4f - Mathf.Floor(bt * 4f)) * beat * 0.25f;
                float lead = Env(ts, 0.003f, 0.06f) * Mathf.Sin(2 * Mathf.PI * root * 4f * arp[sixteenth] * t) * 0.09f;
                return Mathf.Clamp(kick + clap + hat + bass + lead, -1f, 1f) * 0.8f;
            });
        }
    }

    /// <summary>Oyun boyunca çalan müzik (sahneler arası yaşar). Garajda biraz yüksek, yarışta motor sesini bastırmayacak kadar alçak.</summary>
    public sealed class MusicPlayer : MonoBehaviour
    {
        public const float MenuVolume = 0.32f, RaceVolume = 0.16f;
        static MusicPlayer _instance;
        AudioSource _src;
        float _target = MenuVolume;

        public static void Ensure(bool race)
        {
            if (_instance == null)
            {
                var go = new GameObject("Music");
                DontDestroyOnLoad(go);
                _instance = go.AddComponent<MusicPlayer>();
                _instance._src = go.AddComponent<AudioSource>();
                _instance._src.clip = SfxSynth.MusicLoop();
                _instance._src.loop = true;
                _instance._src.spatialBlend = 0f;
                _instance._src.volume = 0f;
                _instance._src.Play();
            }
            _instance._target = race ? RaceVolume : MenuVolume;
        }

        void Update() => _src.volume = Mathf.MoveTowards(_src.volume, GameSettings.MusicOn ? _target : 0f, Time.unscaledDeltaTime * 0.5f);
    }

    /// <summary>Arayüz ve yarış anı sesleri (2B, tek kaynak).</summary>
    public static class UiSound
    {
        static AudioSource _src;
        public static void Play(AudioClip clip, float volume = 1f)
        {
            if (clip == null || !GameSettings.SoundOn) return;
            if (_src == null)
            {
                var go = new GameObject("UiSound");
                Object.DontDestroyOnLoad(go);
                _src = go.AddComponent<AudioSource>();
                _src.spatialBlend = 0f;
            }
            _src.PlayOneShot(clip, volume);
        }
    }

    /// <summary>Yarış sesleri: geri sayım bipleri, BAŞLA, oyuncunun bitişi, oyuncunun karıştığı temaslar.</summary>
    public sealed class RaceAudio : MonoBehaviour
    {
        public RaceManager race;
        int _lastCount = -1;
        RaceState _lastState = RaceState.Ended;
        float _lastImpact;

        void OnEnable()
        {
            if (race == null) return;
            race.RacerFinished += OnFinished;
            race.RacerContact += OnContact;
        }

        void OnDisable()
        {
            if (race == null) return;
            race.RacerFinished -= OnFinished;
            race.RacerContact -= OnContact;
        }

        void Start() => MusicPlayer.Ensure(true);

        void Update()
        {
            if (race == null) return;
            if (race.State == RaceState.Countdown)
            {
                int n = Mathf.CeilToInt(race.CountdownRemaining);
                if (n != _lastCount && n >= 1 && n <= 3) UiSound.Play(SfxSynth.Beep(660f, 0.18f), 0.8f);
                _lastCount = n;
            }
            else if (_lastState == RaceState.Countdown) { UiSound.Play(SfxSynth.Beep(1320f, 0.35f), 0.9f); _lastCount = -1; }
            _lastState = race.State;
        }

        void OnFinished(int i) { if (i == RaceManager.PlayerIndex) UiSound.Play(SfxSynth.FinishChime(), 0.9f); }

        void OnContact(int a, int b, float v)
        {
            if ((a != RaceManager.PlayerIndex && b != RaceManager.PlayerIndex) || Time.time - _lastImpact < 0.25f) return;
            _lastImpact = Time.time;
            UiSound.Play(SfxSynth.Impact(), Mathf.Clamp01(0.3f + v / 12f));
            Haptics.Pulse(Mathf.Clamp01(0.3f + v / 10f));
        }
    }
}
