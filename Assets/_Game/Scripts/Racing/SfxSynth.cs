using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Oyunun kısa sesleri: ses bankasında kaydı olan oradan, olmayan (ya da banka yoksa) kodla üretilir; her klip bir kez üretilip saklanır.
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

        static AudioClip Kayit(System.Func<SesBankasi, AudioClip> al) { var b = SesBankasi.I; var c = b != null ? al(b) : null; return c != null ? c : null; }

        static float Noise() => (float)(_rnd.NextDouble() * 2.0 - 1.0);
        static float Env(float t, float attack, float decay) => t < attack ? t / attack : Mathf.Exp(-(t - attack) / decay);

        /// <summary>Vites geçişi: kısa mekanik tık (alçak darbe + metal tıkırtı).</summary>
        public static AudioClip GearClunk() => Kayit(b => b.vites) ?? Make("gear_clunk", 0.14f, t =>
            Env(t, 0.002f, 0.025f) * (0.8f * Mathf.Sin(2 * Mathf.PI * 95f * t) + 0.35f * Noise()) +
            Env(t, 0.001f, 0.008f) * 0.4f * Mathf.Sin(2 * Mathf.PI * 2100f * t));

        /// <summary>Turbo boşaltma: inen perdeli süzülmüş gürültü (pışş).</summary>
        public static AudioClip TurboBlowOff()
        {
            var kayit = Kayit(b => b.turbo); if (kayit != null) return kayit;
            float lp = 0f;
            return Make("turbo_bov", 0.38f, t =>
            {
                float k = Mathf.Lerp(0.55f, 0.12f, t / 0.38f);    // süzgeç: tizden peseye
                lp += k * (Noise() - lp);
                return 0.75f * Env(t, 0.01f, 0.12f) * lp + 0.12f * Env(t, 0.005f, 0.05f) * Mathf.Sin(2 * Mathf.PI * Mathf.Lerp(1800f, 700f, t / 0.38f) * t);
            });
        }

        /// <summary>Çarpışma: gövde darbesi (şiddet 0..1).</summary>
        public static AudioClip Impact(float siddet = .3f)
        {
            var kayit = Kayit(b => SesBankasi.Kademe(b.carpma, siddet)); if (kayit != null) return kayit;
            float lp = 0f;
            return Make("impact", 0.35f, t =>
            {
                lp += 0.25f * (Noise() - lp);
                return Env(t, 0.002f, 0.07f) * (0.9f * Mathf.Sin(2 * Mathf.PI * 60f * t) + 0.9f * lp) + Env(t, 0.001f, 0.03f) * 0.3f * Noise();
            });
        }

        /// <summary>Geri sayım vuruşu; <paramref name="son"/> ise BAŞLA.</summary>
        public static AudioClip Countdown(bool son) => Kayit(b => son ? b.basla : b.geriSayim) ?? (son ? Beep(1320f, 0.35f) : Beep(660f, 0.18f));
        public static AudioClip Upgrade() => Kayit(b => b.yukselt) ?? Purchase();
        public static AudioClip Unlock() => Kayit(b => b.acilis) ?? FinishChime();
        public static AudioClip Error() => Kayit(b => b.hata) ?? Beep(170f, 0.2f);

        public static AudioClip Beep(float freq, float seconds) => Make($"beep_{freq:0}_{seconds:0.00}", seconds, t =>
            0.45f * Env(t, 0.005f, seconds * 0.6f) * (Mathf.Sin(2 * Mathf.PI * freq * t) + 0.3f * Mathf.Sin(4 * Mathf.PI * freq * t)));

        /// <summary>Bitiş melodisi (yükselen üç nota).</summary>
        public static AudioClip FinishChime(bool kazandi = true) => Kayit(b => kazandi ? b.kazandin : b.kaybettin) ?? Make("finish_chime", 0.9f, t =>
        {
            float[] f = { 659.3f, 830.6f, 987.8f };
            float v = 0f;
            for (int i = 0; i < 3; i++) { float st = t - i * 0.14f; if (st > 0f) v += 0.3f * Env(st, 0.005f, 0.35f) * Mathf.Sin(2 * Mathf.PI * f[i] * st); }
            return v;
        });

        // tam sayı frekanslı kısmi seslerin toplamı: 1 saniyelik döngü dikişsiz döner
        static AudioClip Dongu(string ad, int[] hz, float[] guc, float sikistir, float ses)
        {
            if (Cache.TryGetValue(ad, out var c) && c != null) return c;
            var r = new System.Random(5); var d = new float[Rate];
            for (int k = 0; k < hz.Length; k++)
            {
                double w = 2 * System.Math.PI * hz[k] / Rate, f = r.NextDouble() * 6.2831853; double cs = System.Math.Cos(w) * 2, a = System.Math.Sin(f - w), b = System.Math.Sin(f - 2 * w);
                for (int i = 0; i < Rate; i++) { double x = cs * a - b; b = a; a = x; d[i] += (float)x * guc[k]; }
            }
            float en = 1e-4f; foreach (float x in d) en = Mathf.Max(en, Mathf.Abs(x));
            for (int i = 0; i < Rate; i++) d[i] = (float)System.Math.Tanh(d[i] / en * sikistir) * ses;
            c = AudioClip.Create(ad, Rate, 1, Rate, false); c.SetData(d, 0); Cache[ad] = c; return c;
        }

        /// <summary>Motor döngüsü (rölantide sekiz silindirli tını); devirle perdesi yükselir.</summary>
        public static AudioClip EngineLoop()
        {
            var hz = new int[36]; var g = new float[36];
            for (int k = 1; k <= 36; k++) { hz[k - 1] = 20 * k; float v = k % 4 == 0 ? 1f : k % 2 == 0 ? .42f : .16f; g[k - 1] = v / (1f + Mathf.Pow(k / 10f, 1.7f)) * (1f + .8f * Mathf.Exp(-(k - 13f) * (k - 13f) / 14f)); }
            return Dongu("engine_loop", hz, g, 1.7f, .8f);
        }

        /// <summary>Kayan lastik döngüsü: iki tiz tepe çevresinde titreşen ses.</summary>
        public static AudioClip ScreechLoop()
        {
            var r = new System.Random(9); var hz = new int[54]; var g = new float[54];
            for (int k = 0; k < 54; k++) { bool ust = k % 3 == 0; float m = ust ? 1980f : 1010f, y = ust ? 190f : 95f, x = (float)(r.NextDouble() + r.NextDouble() - 1.0) * 2f; hz[k] = (int)(m + x * y); g[k] = Mathf.Exp(-x * x * 1.4f) * (ust ? .38f : 1f); }
            return Dongu("screech_loop", hz, g, 1.3f, .6f);
        }

        public static AudioClip Click() => Kayit(b => b.tik) ?? Make("ui_click", 0.05f, t => 0.5f * Env(t, 0.001f, 0.012f) * Mathf.Sin(2 * Mathf.PI * 1400f * t));

        public static AudioClip Purchase() => Kayit(b => b.satinal) ?? Make("ui_buy", 0.35f, t =>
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
                _src.spatialBlend = 0f; _src.ignoreListenerPause = true;   // duraklatmada düğme sesi duyulsun
            }
            _src.PlayOneShot(clip, volume);
        }
    }
}
