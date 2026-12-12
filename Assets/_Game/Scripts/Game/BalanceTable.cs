namespace ApexBrake.Game
{
    /// <summary>Ayarlanabilir denge değerleri (Faz 3 planı, Global Constraints tablosu). Yalnızca ayar aralığı içinde değiştirilir.</summary>
    public sealed class BalanceTable
    {
        public long[] BaseCost = { 40, 40, 40, 60 };
        public double CostGrowth = 1.12;
        public double EngineStep = 1.03, TopSpeedStep = 1.02, TireStep = 1.02, IncomeStep = 0.10;
        public double LevelRewardBase = 60, LevelRewardGrowth = 1.18;
        public double[] RankMultiplier = { 2.0, 1.5, 1.2, 1.0, 0.8 };
        public int[] RivalLevel = { -6, -3, 0, 3, 6, 9, 12, 15, 18, 21 };
        public const int MaxUpgradeLevel = 200;

        public BalanceTable Clone()
        {
            var c = (BalanceTable)MemberwiseClone();
            c.BaseCost = (long[])BaseCost.Clone();
            c.RankMultiplier = (double[])RankMultiplier.Clone();
            c.RivalLevel = (int[])RivalLevel.Clone();
            return c;
        }
    }
}
