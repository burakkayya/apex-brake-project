using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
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
