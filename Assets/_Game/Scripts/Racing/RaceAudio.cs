using System.Collections.Generic;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Yarış sesleri: geri sayım, BAŞLA, oyuncunun bitişi, temaslar, yanından geçilen rakip, üstünden geçen yapı ve dünyanın ortam sesi.
    /// Müziğin heyecanını ve frendeki boğulmasını da sürer.
    /// </summary>
    public sealed class RaceAudio : MonoBehaviour
    {
        public RaceManager race;
        int _lastCount = -1;
        RaceState _lastState = RaceState.Ended;
        float _lastImpact;
        AudioSource _ortam, _gecis; readonly float[] _fark = new float[16]; float _sonGecis;
        public const float OrtamSesi = 0.45f;

        void OnEnable()
        {
            if (race == null) return;
            race.RacerFinished += OnFinished;
            race.RacerContact += OnContact;
            race.Restarted += OnRestarted;
        }

        void OnDisable()
        {
            if (race == null) return;
            race.RacerFinished -= OnFinished;
            race.RacerContact -= OnContact;
            race.Restarted -= OnRestarted;
        }

        void OnRestarted() => System.Array.Clear(_fark, 0, _fark.Length);   // eski yarışın araları "geçti" sanılmasın

        void Start()
        {
            MusicPlayer.Ensure(true);
            var d = FindAnyObjectByType<AudioListener>(); if (d != null && d.GetComponent<SesSiniri>() == null) d.gameObject.AddComponent<SesSiniri>();
        }

        void Update()
        {
            if (race == null) return;
            Ortam(); Gecisler(); Muzik();
            VehicleFx.GeriSayim = race.State == RaceState.Countdown ? 1f - Mathf.Clamp01(race.CountdownRemaining / RaceManager.CountdownSeconds) : -1f;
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
            _ortam.volume = Mathf.MoveTowards(_ortam.volume, OrtamSesi * (1f - .65f * Mathf.Clamp01(Hiz / 40f)) * GameSettings.Sfx, Time.unscaledDeltaTime * 0.4f);   // hızlandıkça rüzgâr ve yol duyulur
        }

        float Hiz => race.Racers.Count > 0 && race.Player.Motor != null && race.Player.Motor.Body != null ? race.Player.Motor.Body.linearVelocity.magnitude : 0f;

        /// <summary>Oyuncunun yanından (ya da oyuncunun yanından geçtiği) her araba kısa bir hava dalgası bırakır; geçtiği yandan duyulur.</summary>
        void Gecisler()
        {
            var b = SesBankasi.I; if (b == null || b.gecis == null || race.State != RaceState.Racing) return; var o = race.Player;
            for (int i = 1; i < race.Racers.Count && i < _fark.Length; i++)
            {
                var r = race.Racers[i]; float d = r.Distance - o.Distance, once = _fark[i]; _fark[i] = d; float yan = r.Lateral - o.Lateral;
                if (once == 0f || once * d > 0f || Mathf.Abs(d) > 8f || Mathf.Abs(yan) > 8f || r.IsOut) continue;
                float bagil = r.Motor != null && o.Motor != null ? (r.Motor.Body.linearVelocity - o.Motor.Body.linearVelocity).magnitude : 3f;
                Hava(b.gecis, Mathf.Clamp01(.28f + bagil / 14f), Mathf.Clamp(yan / 5f, -.8f, .8f));
            }
        }

        /// <summary>Üstünden geçilen yapının (köprü, tak) hava vuruşu.</summary>
        public void UstGecit() { var b = SesBankasi.I; if (b != null) Hava(b.ustGecit, .55f * Mathf.Clamp01(Hiz / 32f), 0f); }

        void Hava(AudioClip k, float ses, float yan)
        {
            if (k == null || Time.time - _sonGecis < .12f) return; _sonGecis = Time.time;
            if (_gecis == null) { _gecis = gameObject.AddComponent<AudioSource>(); _gecis.playOnAwake = false; _gecis.spatialBlend = 0f; }
            _gecis.panStereo = yan; _gecis.PlayOneShot(k, ses * GameSettings.Sfx);
        }

        void Muzik()
        {
            var o = race.Player; bool yarista = race.State == RaceState.Racing && !o.IsOut && !o.Finished; float yol = race.track != null && race.track.Path != null ? o.Distance / Mathf.Max(1f, race.track.Path.TotalLength) : 0f;
            MusicPlayer.Heyecan = !yarista ? (o.Finished ? 1f : 0f) : Mathf.Clamp01(.25f + .45f * Mathf.Clamp01(Hiz / 38f) + (o.Rank <= 2 ? .15f : 0f) + .35f * Mathf.Clamp01((yol - .7f) * 5f));
            MusicPlayer.Bogma = yarista && o.Motor != null ? .8f * o.Motor.BrakePressure : o.IsOut ? .9f : 0f;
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
