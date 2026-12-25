using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>Yarış sesleri: geri sayım, BAŞLA, oyuncunun bitişi, oyuncunun karıştığı temaslar ve dünyanın ortam sesi.</summary>
    public sealed class RaceAudio : MonoBehaviour
    {
        public RaceManager race;
        int _lastCount = -1;
        RaceState _lastState = RaceState.Ended;
        float _lastImpact;
        AudioSource _ortam;
        public const float OrtamSesi = 0.45f;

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
            Ortam();
            if (race.State == RaceState.Countdown)
            {
                int n = Mathf.CeilToInt(race.CountdownRemaining);
                if (n != _lastCount && n >= 1 && n <= 3) UiSound.Play(SfxSynth.Countdown(false), 0.8f);
                _lastCount = n;
            }
            else if (_lastState == RaceState.Countdown) { UiSound.Play(SfxSynth.Countdown(true), 0.9f); _lastCount = -1; }
            _lastState = race.State;
        }

        /// <summary>Dünyanın ortam sesi: sessizden açılır; dünya değişince klip değişir.</summary>
        void Ortam()
        {
            var b = SesBankasi.I; var klip = b != null ? SesBankasi.Sec(b.ortam, SesBankasi.Dunya - 1) : null; if (klip == null) return;
            if (_ortam == null) { _ortam = gameObject.AddComponent<AudioSource>(); _ortam.loop = true; _ortam.playOnAwake = false; _ortam.spatialBlend = 0f; _ortam.volume = 0f; }
            if (_ortam.clip != klip) { _ortam.clip = klip; _ortam.volume = 0f; _ortam.Play(); }
            _ortam.volume = Mathf.MoveTowards(_ortam.volume, OrtamSesi * GameSettings.Sfx, Time.unscaledDeltaTime * 0.4f);
        }

        void OnFinished(int i) { if (i == RaceManager.PlayerIndex) UiSound.Play(SfxSynth.FinishChime(Kazandi()), 0.9f); }

        bool Kazandi() { int n = 0; foreach (var e in race.Racers) if (e.Finished) n++; return n <= 1; }

        void OnContact(int a, int b, float v)
        {
            if ((a != RaceManager.PlayerIndex && b != RaceManager.PlayerIndex) || Time.time - _lastImpact < 0.25f) return;
            _lastImpact = Time.time;
            UiSound.Play(SfxSynth.Impact(v / 14f), Mathf.Clamp01(0.3f + v / 12f));
            Haptics.Pulse(Mathf.Clamp01(0.3f + v / 10f));
        }
    }
}
