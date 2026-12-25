using System;

namespace ApexBrake.Game
{
    /// <summary>Fizik motoruna verilen çarpanlar (VehicleUpgrades'e çevrilir). Sonucu fizik üretir.</summary>
    public readonly struct PhysicsFactors
    {
        public readonly float Engine, TopSpeed, Tire, Energy;
        public PhysicsFactors(float e, float s, float t, float energy = 1f) { Engine = e; TopSpeed = s; Tire = t; Energy = energy; }
        public static PhysicsFactors One => new PhysicsFactors(1f, 1f, 1f);
        public static PhysicsFactors operator *(PhysicsFactors a, PhysicsFactors b) => new PhysicsFactors(a.Engine * b.Engine, a.TopSpeed * b.TopSpeed, a.Tire * b.Tire, a.Energy * b.Energy);
        public override string ToString() => $"E{Engine:0.###} S{TopSpeed:0.###} T{Tire:0.###} N{Energy:0.###}";
    }

    public readonly struct RaceResult
    {
        public readonly int Rank; public readonly bool Out; public readonly double DistanceFraction; public readonly float TimeSeconds;
        /// <summary>Bu yarışta tutturulan hedefler (<see cref="Goals"/> bitleri).</summary>
        public readonly int Stars;
        public RaceResult(int rank, bool @out, double distanceFraction, float timeSeconds, int stars = 0)
        { Rank = rank; Out = @out; DistanceFraction = distanceFraction; TimeSeconds = timeSeconds; Stars = stars; }
    }

    public static class Economy
    {
        static long RoundToLong(double x)
        {
            if (double.IsNaN(x)) return 0;
            if (x >= long.MaxValue) return long.MaxValue;
            return (long)Math.Round(x, MidpointRounding.AwayFromZero);
        }

        /// <summary>Oyunun başından beri kaçıncı bölüm (0 = ilk dünyanın ilk bölümü).</summary>
        public static int Stage(int world, int level)
        {
            if (level < 1 || level > Progression.LevelsPerWorld) throw new ArgumentOutOfRangeException(nameof(level));
            return (Math.Max(1, world) - 1) * Progression.LevelsPerWorld + level - 1;
        }

        public static long UpgradeCost(BalanceTable t, int level) => RoundToLong(t.BaseCost * Math.Pow(t.CostGrowth, Math.Max(0, level)));

        static double Base(BalanceTable t, int stage) => t.RewardBase * (1.0 + t.RewardPerStage * stage);
        public static long LevelBaseReward(BalanceTable t, int world, int level) => RoundToLong(Base(t, Stage(world, level)));

        /// <summary>Yarışın kazancı: gidilen yol × sıra × bölümün ödülü, artı ilk kez alınan her yıldız.</summary>
        public static long Reward(BalanceTable t, int world, int level, RaceResult r, int newStars = 0)
        {
            double dist = Math.Max(0.0, Math.Min(1.0, r.DistanceFraction)), b = Base(t, Stage(world, level));
            int idx = r.Out ? t.RankMultiplier.Length - 1 : Math.Max(0, Math.Min(t.RankMultiplier.Length - 1, r.Rank - 1));
            return Math.Max(1L, RoundToLong(b * dist * t.RankMultiplier[idx] + b * t.StarBonus * Math.Max(0, newStars)));
        }

        public static PhysicsFactors Factors(BalanceTable t, double accel, double topSpeed, double tire, double energy) =>
            new PhysicsFactors((float)Math.Pow(t.EngineStep, accel), (float)Math.Pow(t.TopSpeedStep, topSpeed), (float)Math.Pow(t.TireStep, tire), (float)Math.Pow(t.EnergyStep, energy));

        public static PhysicsFactors FactorsForLevel(BalanceTable t, double statLevel) => Factors(t, statLevel, statLevel, statLevel, statLevel);

        /// <summary>O bölüme gelen ortalama oyuncunun yükseltme seviyesi: buraya kadar kazandığı parayı dört yükseltmeye eşit harcadığı varsayılır.</summary>
        public static double ExpectedLevel(BalanceTable t, int world, int level)
        {
            int n = Stage(world, level);
            double sum = t.RewardBase * (n + t.RewardPerStage * n * (n - 1) / 2.0) * (t.RankMultiplier[0] + 1.5 * t.StarBonus) * t.ReplayFactor;
            return Math.Min(BalanceTable.MaxUpgradeLevel, Math.Log(1.0 + sum * (t.CostGrowth - 1.0) / (4.0 * t.BaseCost)) / Math.Log(t.CostGrowth));
        }

        /// <summary>Bölümün rakiplerinin yükseltme seviyesi (kesirli; ilk bölümlerde eksi olabilir).</summary>
        public static double RivalLevel(BalanceTable t, int world, int level) => ExpectedLevel(t, world, level) - t.RivalMargin[level - 1];

        public static PhysicsFactors RivalFactors(BalanceTable t, int world, int level) => FactorsForLevel(t, RivalLevel(t, world, level));
    }
}
