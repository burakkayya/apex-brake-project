using System;
using UnityEngine;
using ApexBrake.UIKit;

namespace ApexBrake.Racing
{
    /// <summary>Cihaz ayarları (ses, müzik, titreşim): PlayerPrefs'te tutulur; değişince Changed yayınlanır.</summary>
    public static class GameSettings
    {
        const string KSound = "set_sound", KMusic = "set_music", KVibe = "set_vibe";
        public static event Action Changed;

        static bool _loaded, _sound, _music, _vibe;

        static void Load()
        {
            if (_loaded) return;
            _loaded = true;
            _sound = PlayerPrefs.GetInt(KSound, 1) == 1;
            _music = PlayerPrefs.GetInt(KMusic, 1) == 1;
            _vibe = PlayerPrefs.GetInt(KVibe, 1) == 1;
        }

        public static bool SoundOn { get { Load(); return _sound; } set { Load(); _sound = value; PlayerPrefs.SetInt(KSound, value ? 1 : 0); Save(); } }
        public static bool MusicOn { get { Load(); return _music; } set { Load(); _music = value; PlayerPrefs.SetInt(KMusic, value ? 1 : 0); Save(); } }
        public static bool VibrationOn { get { Load(); return _vibe; } set { Load(); _vibe = value; PlayerPrefs.SetInt(KVibe, value ? 1 : 0); Save(); } }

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
        static bool _tried;
#endif
        /// <summary>strength 0..1 → 10..60 ms.</summary>
        public static void Pulse(float strength)
        {
            if (!GameSettings.VibrationOn) return;
#if UNITY_ANDROID && !UNITY_EDITOR
            try
            {
                if (!_tried)
                {
                    _tried = true;
                    using (var player = new AndroidJavaClass("com.unity3d.player.UnityPlayer"))
                    using (var act = player.GetStatic<AndroidJavaObject>("currentActivity"))
                        _vibrator = act.Call<AndroidJavaObject>("getSystemService", "vibrator");
                }
                if (_vibrator != null) _vibrator.Call("vibrate", (long)Mathf.Lerp(10f, 60f, Mathf.Clamp01(strength)));
            }
            catch (Exception) { _vibrator = null; }
#elif UNITY_IOS && !UNITY_EDITOR
            if (strength > 0.5f) Handheld.Vibrate();
#endif
        }
    }
}
