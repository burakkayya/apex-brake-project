using UnityEngine;

namespace ApexBrake.Racing
{
    public enum OutReason { None, OffRoad, Fell, Flipped, Stuck }
    public enum OutPolicy { Eliminate, Respawn, EndRun }

    /// <summary>Yarıştaki bir araç ve durumu. Durum alanlarını yalnızca RaceManager yazar.</summary>
    public sealed class RacerEntry
    {
        public string Name;
        public bool IsPlayer;
        public int HomeLane;
        /// <summary>Sürdüğü araba (Game.Cars kimliği; −1 = belirtilmemiş) ve huyu.</summary>
        public int Car { get; internal set; } = -1;
        public Game.CarClass Class { get; internal set; }
        /// <summary>Göstergede ve sonuçta kullanılan boya rengi (arabayı giydiren yazar).</summary>
        public Color Paint = Color.white;
        public VehicleMotor Motor;
        public LineDriver Driver;
        public VehicleTelemetry Telemetry;

        /// <summary>Doluysa ev çizgisi yerine bu çizgi izlenir (sollama planlayıcısı / testler).</summary>
        public float? TargetLateralOverride;

        public float Distance { get; internal set; }
        public float Lateral { get; internal set; }
        public int Rank { get; internal set; }
        public bool Finished { get; internal set; }
        public float FinishTime { get; internal set; }
        public bool IsOut { get; internal set; }
        public OutReason OutReason { get; internal set; }
        public bool IsRespawning { get; internal set; }
        public OutPolicy Policy { get; internal set; }
        /// <summary>Sollama planlayıcısı şu an önündeki yavaş aracın yanından geçiyor.</summary>
        public bool IsOvertaking { get; internal set; }
        /// <summary>Botun sürücüsü (oyuncuda yalnızca otopilotta dolu).</summary>
        public BotDriver Bot { get; internal set; }

        /// <summary>Yarışçı dizini (0 = oyuncu).</summary>
        public int Index { get; internal set; }
        /// <summary>Yarış başında uygulanan güç; yetişme desteği bunun üstüne eklenir.</summary>
        public VehicleUpgrades BaseUpgrades { get; internal set; } = VehicleUpgrades.Base;
        /// <summary>Yetişme desteği (0..1): bot oyuncunun gerisindeyken artar. Oyuncuda ve öndeki botlarda 0.</summary>
        public float CatchUp { get; internal set; }
        internal float LineTarget;          // kademeli izlenen çizgi (planlanan çizgiye doğru)
        internal float LineVel;             // o çizginin yanal hızı (m/s)
        internal readonly OutDetector Detector = new OutDetector();
        internal float StuckFrom, StuckTime;   // son ilerleme noktası ve orada geçen süre
        internal float OutElapsed;          // oyun dışı kalalı geçen süre
        internal bool CollisionsDisabled;
        internal Collider[] Colliders;
    }
}
