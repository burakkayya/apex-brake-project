namespace ApexBrake.Game
{
    /// <summary>
    /// Ayarlanabilir denge değerleri (Faz 3 planı, Global Constraints tablosu). Yalnızca ayar aralığı içinde değiştirilir.
    /// Varsayılanlar gerçek fizik ölçümü + kampanya modeliyle seçilen oyun değerleridir (docs/balance/campaign-report.md);
    /// planın ilk değerleri <see cref="Initial"/>.
    /// </summary>
    public sealed class BalanceTable
    {
        public long[] BaseCost = { 74, 74, 74, 41 };
        public double CostGrowth = 1.1279;
        public double EngineStep = 1.03, TopSpeedStep = 1.02, TireStep = 1.02, IncomeStep = 0.0572;
        public double LevelRewardBase = 29.80, LevelRewardGrowth = 1.0500;
        public double[] RankMultiplier = { 2.0, 1.5, 1.2, 1.0, 0.8 };
        // Bölüm başına kazanmak için gereken güç ≈ 3·RivalLevel + sabit; bölümler arası eşit zorluk için bölüm bölüm ayarlandı
        // (ilk plan: −6, −3, 0, 3, … 21; ölçüm turları docs/balance/campaign-report.md).
        public int[] RivalLevel = { -7, -5, -2, 0, 0, 0, 1, 1, 3, 3 };

        // Sonraki dünyalar: ödül ve fiyat tabanı dünya başına büyür (spec §5.4). Gelir seviyesi taşındığından fiyatlar biraz daha hızlı artar;
        // böylece her dünya, ilk dünyanın ölçülmüş temposunda kalır. Rakip gücü her dünyada aynı sırayı izler (İvme, Hız, Lastik sıfırdan başlar).
        public double WorldRewardGrowth = 1.6, WorldIncomeCarry = 0.28;

        /// <summary>Planın ilk değerleri (ekonomi formüllerinin sabit sayılarla testi için).</summary>
        public static BalanceTable Initial() => new BalanceTable
        {
            BaseCost = new long[] { 40, 40, 40, 60 }, CostGrowth = 1.12, EngineStep = 1.03, TopSpeedStep = 1.02, TireStep = 1.02,
            IncomeStep = 0.10, LevelRewardBase = 60, LevelRewardGrowth = 1.18, RivalLevel = new[] { -6, -3, 0, 3, 6, 9, 12, 15, 18, 21 },
        };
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
