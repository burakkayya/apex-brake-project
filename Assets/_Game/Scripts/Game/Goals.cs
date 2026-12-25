using System;

namespace ApexBrake.Game
{
    /// <summary>Bölümün özel görevi.</summary>
    public enum TaskKind { Energy, NoContact, Slipstream, Speed, Clean }

    /// <summary>Bir bölümün üç hedefi: kazan, süreyi geç, özel görev.</summary>
    public readonly struct LevelGoals
    {
        public readonly float TimeSeconds;
        public readonly TaskKind Task;
        /// <summary>Görevin sayısı: boşaltma (kez), rüzgâr arkası (sn), hız (km/sa); öbürlerinde 0.</summary>
        public readonly int Amount;
        public LevelGoals(float time, TaskKind task, int amount) { TimeSeconds = time; Task = task; Amount = amount; }
    }

    /// <summary>Yarış boyunca hedefler için sayılanlar.</summary>
    public struct GoalTally
    {
        public int Releases;             // en az yarı dolu enerjiyi boşaltma
        public int Contacts;             // rakibe değme
        public float SlipstreamSeconds;
        public float TopSpeedKmh;
        public bool LeftRoad;            // bir teker yol dışı zemine değdi
        float _low;                      // son sayımdan beri deponun en düşük doluluğu (0..1)

        /// <summary>Sayılacak en az doluluk ve son sayımdan beri frenle gerçekten dolmuş olması gereken pay: aynı doluluk iki kez sayılmaz.</summary>
        public const float FullRelease = 0.5f, Refill = 0.25f;

        public void Charge(float dolu) => _low = Math.Min(_low, dolu);
        public void Released(float dolu) { if (dolu >= FullRelease && dolu - _low >= Refill) { Releases++; _low = dolu; } }
    }

    public static class Goals
    {
        public const int Win = 1, Time = 2, Task = 4, All = 7;
        public static int Count(int bits) => (bits & 1) + (bits >> 1 & 1) + (bits >> 2 & 1);

        /// <summary>Hedef süre: o yere gelen ortalama oyuncunun arabası, bütün virajları sınırda dönen sürücüden bu kadar yavaş.</summary>
        public const double TimeSlack = 1.14;

        public static LevelGoals For(BalanceTable t, int world, int level)
        {
            var f = Economy.FactorsForLevel(t, Economy.ExpectedLevel(t, world, level)); var lap = LapModel.Run(LevelCatalog.Get(world, level).Pieces, f, WorldPhysics.Grip(world));
            float time = (float)(Math.Round(lap.Time * TimeSlack * 2.0) / 2.0);
            int stage = Economy.Stage(world, level); bool duel = LevelCatalog.IsBoss(level);
            var k = stage == 0 ? TaskKind.Energy : (TaskKind)((level * 2 + world) % 5); if (duel && k == TaskKind.Slipstream) k = TaskKind.Energy;
            int amount = k == TaskKind.Energy ? stage < 3 ? 3 : 5 : k == TaskKind.Slipstream ? 4 : k == TaskKind.Speed ? (int)(Math.Floor(lap.TopSpeed * 3.6 * .97 / 5.0) * 5.0) : 0;
            return new LevelGoals(time, k, amount);
        }

        public static bool TaskDone(LevelGoals g, GoalTally y)
        {
            switch (g.Task)
            {
                case TaskKind.Energy: return y.Releases >= g.Amount;
                case TaskKind.NoContact: return y.Contacts == 0;
                case TaskKind.Slipstream: return y.SlipstreamSeconds >= g.Amount;
                case TaskKind.Speed: return y.TopSpeedKmh >= g.Amount;
                default: return !y.LeftRoad;
            }
        }

        /// <summary>Bitirilen yarışın tutturduğu hedefler; oyun dışı kalana hedef yazılmaz.</summary>
        public static int Evaluate(LevelGoals g, GoalTally y, int rank, bool isOut, float seconds) =>
            isOut ? 0 : (rank == 1 ? Win : 0) | (seconds <= g.TimeSeconds ? Time : 0) | (TaskDone(g, y) ? Task : 0);
    }

    /// <summary>Dünyanın zemini: bütün arabaların tutunma çarpanı (asfalt 1).</summary>
    public static class WorldPhysics
    {
        //                                 şehir pist  kar   çöl   orman sahil liman dağ   volkan otoyol kanyon sanayi yağmur maden yeraltı neon uzay
        static readonly double[] Tutunma = { 1.00, 1.06, 0.80, 0.88, 0.92, 0.96, 0.98, 1.00, 0.95, 1.05, 0.94, 0.98, 0.85, 0.90, 0.90, 1.04, 0.93 };
        public static double Grip(int world) => Tutunma[Math.Max(1, Math.Min(Tutunma.Length, world)) - 1];
    }
}
