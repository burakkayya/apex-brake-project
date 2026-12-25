using System;

namespace ApexBrake.Game
{
    /// <summary>Fizik motoruna verilen çarpanlar (VehicleUpgrades'e çevrilir). Sonucu fizik üretir.</summary>
    public readonly struct PhysicsFactors
    {
        public readonly float Engine, TopSpeed, Tire;
        public PhysicsFactors(float e, float s, float t) { Engine = e; TopSpeed = s; Tire = t; }
        public static PhysicsFactors One => new PhysicsFactors(1f, 1f, 1f);
        public override string ToString() => $"E{Engine:0.###} S{TopSpeed:0.###} T{Tire:0.###}";
    }

    public readonly struct RaceResult
    {
        public readonly int Rank; public readonly bool Out; public readonly double DistanceFraction; public readonly float TimeSeconds;
        public RaceResult(int rank, bool @out, double distanceFraction, float timeSeconds)
        { Rank = rank; Out = @out; DistanceFraction = distanceFraction; TimeSeconds = timeSeconds; }
    }

    public static class Economy
    {
        static long RoundToLong(double x)
        {
            if (double.IsNaN(x)) return 0;
            if (x >= long.MaxValue) return long.MaxValue;
            return (long)Math.Round(x, MidpointRounding.AwayFromZero);
        }

        static double WorldReward(BalanceTable t, int world) => Math.Pow(t.WorldRewardGrowth, Math.Max(0, world - 1));
        static double WorldCost(BalanceTable t, int world) => WorldReward(t, world) * (1.0 + t.WorldIncomeCarry * Math.Max(0, world - 1));

        public static long UpgradeCost(BalanceTable t, UpgradeKind k, int level, int world = 1)
        {
            if (level < 0) level = 0;
            double v = t.BaseCost[(int)k] * Math.Pow(t.CostGrowth, level) * WorldCost(t, world);
            return RoundToLong(v);
        }

        public static long LevelBaseReward(BalanceTable t, int level)
        {
            if (level < 1 || level > 10) throw new ArgumentOutOfRangeException(nameof(level));
            return RoundToLong(t.LevelRewardBase * Math.Pow(t.LevelRewardGrowth, level - 1));
        }

        static double LevelBaseRewardRaw(BalanceTable t, int level) => t.LevelRewardBase * Math.Pow(t.LevelRewardGrowth, level - 1);

        public static long Reward(BalanceTable t, int level, RaceResult r, int incomeLevel, int world = 1)
        {
            if (level < 1 || level > 10) throw new ArgumentOutOfRangeException(nameof(level));
            double dist = Math.Max(0.0, Math.Min(1.0, r.DistanceFraction));
            int idx = r.Out ? 4 : Math.Max(0, Math.Min(4, r.Rank - 1));
            double v = LevelBaseRewardRaw(t, level) * dist * t.RankMultiplier[idx] * (1.0 + t.IncomeStep * Math.Max(0, incomeLevel)) * WorldReward(t, world);
            return Math.Max(1L, RoundToLong(v));
        }

        public static PhysicsFactors PlayerFactors(BalanceTable t, int accel, int topSpeed, int tire) =>
            new PhysicsFactors((float)Math.Pow(t.EngineStep, accel), (float)Math.Pow(t.TopSpeedStep, topSpeed), (float)Math.Pow(t.TireStep, tire));

        public static PhysicsFactors FactorsForLevel(BalanceTable t, int statLevel) => PlayerFactors(t, statLevel, statLevel, statLevel);

        public static PhysicsFactors RivalFactors(BalanceTable t, int level)
        {
            if (level < 1 || level > t.RivalLevel.Length) throw new ArgumentOutOfRangeException(nameof(level));
            return FactorsForLevel(t, t.RivalLevel[level - 1]);
        }
    }
}
