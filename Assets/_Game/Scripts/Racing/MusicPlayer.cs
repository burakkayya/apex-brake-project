using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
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
}
