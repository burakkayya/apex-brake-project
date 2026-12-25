using System;
using UnityEngine;
using ApexBrake.UIKit;

namespace ApexBrake.Racing
{
    /// <summary>Cihaz ayarları (ses, müzik, titreşim): PlayerPrefs'te tutulur; değişince Changed yayınlanır.</summary>
    public static class GameSettings
    {
        const string KSound = "set_sound", KMusic = "set_music", KVibe = "set_vibe", KCalm = "set_calm";
        public static event Action Changed;

        static bool _loaded, _sound, _music, _vibe, _calm;

        static void Load()
        {
            if (_loaded) return;
            _loaded = true;
            _sound = PlayerPrefs.GetInt(KSound, 1) == 1;
            _music = PlayerPrefs.GetInt(KMusic, 1) == 1;
            _vibe = PlayerPrefs.GetInt(KVibe, 1) == 1;
            _calm = PlayerPrefs.GetInt(KCalm, 0) == 1;
        }

        public static bool SoundOn { get { Load(); return _sound; } set { Load(); _sound = value; PlayerPrefs.SetInt(KSound, value ? 1 : 0); Save(); } }
        public static bool MusicOn { get { Load(); return _music; } set { Load(); _music = value; PlayerPrefs.SetInt(KMusic, value ? 1 : 0); Save(); } }
        public static bool VibrationOn { get { Load(); return _vibe; } set { Load(); _vibe = value; PlayerPrefs.SetInt(KVibe, value ? 1 : 0); Save(); } }

        /// <summary>Sakin görüntü: kamera yatması, sarsıntı ve hız çizgileri azalır (hareketten rahatsız olanlar için).</summary>
        public static bool CalmOn { get { Load(); return _calm; } set { Load(); _calm = value; PlayerPrefs.SetInt(KCalm, value ? 1 : 0); Save(); } }

        /// <summary>Efekt seslerinin çarpanı (kapalıyken 0).</summary>
        public static float Sfx => SoundOn ? 1f : 0f;

        static void Save() { PlayerPrefs.Save(); Changed?.Invoke(); }

        /// <summary>UIKit geri bildirim kancalarını (düğme tık sesi, titreşim) oyun sesine ve cihaz titreşimine bağlar.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Hook()
        {
            UiFeedback.Press = () => UiSound.Play(SfxSynth.Click(), 0.55f);
            UiFeedback.Haptic = Haptics.Pulse;
        }
    }

    /// <summary>Kısa titreşim (Android; ayar kapalıysa ya da desteklenmiyorsa hiçbir şey yapmaz).</summary>
    public static class Haptics
    {
#if UNITY_ANDROID && !UNITY_EDITOR
        static AndroidJavaObject _vibrator;
        static bool _tried; static int _surum;
        static AndroidJavaClass _etki;
#endif
        static float _son;
        /// <summary>strength 0..1 → 10..45 ms, şiddeti de değişir (Android 8+). Çok sık çağrılırsa güçlü olan geçer.</summary>
        public static void Pulse(float strength)
        {
            if (!GameSettings.VibrationOn || Time.unscaledTime - _son < 0.05f && strength < 0.6f) return;
            _son = Time.unscaledTime; strength = Mathf.Clamp01(strength);
#if UNITY_ANDROID && !UNITY_EDITOR
            try
            {
                if (!_tried)
                {
                    _tried = true;
                    using (var player = new AndroidJavaClass("com.unity3d.player.UnityPlayer"))
                    using (var act = player.GetStatic<AndroidJavaObject>("currentActivity"))
                        _vibrator = act.Call<AndroidJavaObject>("getSystemService", "vibrator");
                    using (var v = new AndroidJavaClass("android.os.Build$VERSION")) _surum = v.GetStatic<int>("SDK_INT");
                    if (_surum >= 26) _etki = new AndroidJavaClass("android.os.VibrationEffect");
                }
                if (_vibrator == null) return; long ms = (long)Mathf.Lerp(10f, 45f, strength);
                if (_etki != null) using (var e = _etki.CallStatic<AndroidJavaObject>("createOneShot", ms, (int)Mathf.Lerp(40f, 255f, strength))) _vibrator.Call("vibrate", e);
                else _vibrator.Call("vibrate", ms);
            }
            catch (Exception) { _vibrator = null; }
#elif UNITY_IOS && !UNITY_EDITOR
            if (strength > 0.5f) Handheld.Vibrate();
#endif
        }
    }
}
