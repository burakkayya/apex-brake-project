using System;
using UnityEngine;
using ApexBrake.Game;

namespace ApexBrake.Racing
{
    /// <summary>Bölümün üç hedefi için yarışı sayar (enerji boşaltma, temas, rüzgâr arkası, hız, yolda kalma) ve oyuncunun izini kaydeder. Yarışa dokunmaz.</summary>
    [DefaultExecutionOrder(-40)]
    public sealed class RaceGoals : MonoBehaviour
    {
        /// <summary>Boşaltmanın hedefe sayılması için gereken doluluk; rüzgâr arkasının sayılması için gereken oran.</summary>
        public const float DraftCounts = 0.3f;

        public RaceManager race;
        public LevelGoals Goals { get; private set; }
        public GoalTally Tally => _y;
        /// <summary>Yapılacak türden görev (sayarak biten) tamamlandı; "temas etme" ve "yoldan çıkma" ancak bitişte belli olur.</summary>
        public event Action TaskDone;
        public bool HasGoals { get; private set; }
        public IzKaydi Iz { get; } = new IzKaydi();

        GoalTally _y; VehicleMotor _motor; bool _bitti;

        public void Set(LevelGoals g) { Goals = g; HasGoals = true; }
        public void Clear() => HasGoals = false;

        void OnEnable() { if (race != null) { race.Restarted += Basla; race.RacerContact += Temas; } }
        void OnDisable() { if (race != null) { race.Restarted -= Basla; race.RacerContact -= Temas; } if (_motor != null) _motor.ReleaseStarted -= Bosaldi; }

        void Basla()
        {
            _y = default; _bitti = false; Iz.Basla(); var m = race.Player.Motor;
            if (m != _motor) { if (_motor != null) _motor.ReleaseStarted -= Bosaldi; _motor = m; _motor.ReleaseStarted += Bosaldi; }
        }

        void Bosaldi(float dolu) { if (race.State == RaceState.Racing) _y.Released(dolu); }
        void Temas(int a, int b, float _) { if (race.State == RaceState.Racing && (a == RaceManager.PlayerIndex || b == RaceManager.PlayerIndex)) _y.Contacts++; }

        void FixedUpdate()
        {
            if (race == null || race.State != RaceState.Racing) return; var p = race.Player; if (p.IsOut || p.Finished) return;
            _y.Charge(p.Motor.Charge);
            if (p.Motor.DraftFactor >= DraftCounts) _y.SlipstreamSeconds += Time.fixedDeltaTime;
            _y.TopSpeedKmh = Mathf.Max(_y.TopSpeedKmh, p.Telemetry.SpeedKmh); _y.LeftRoad |= p.Telemetry.TouchesGround;
            Iz.Ekle(p.Distance, p.Lateral, race.ElapsedTime);
            if (_bitti || !HasGoals || Goals.Task == TaskKind.NoContact || Goals.Task == TaskKind.Clean || !Game.Goals.TaskDone(Goals, _y)) return;
            _bitti = true; TaskDone?.Invoke();
        }

        public int Evaluate(int rank, bool isOut, float seconds) => HasGoals ? Game.Goals.Evaluate(Goals, _y, rank, isOut, seconds) : 0;
    }
}
