namespace ApexBrake.Game
{
    /// <summary>
    /// Ayarlanabilir denge değerleri. Yükseltmeler az sayıda ve hissedilir adımlıdır, bütün dünyalarda geçerlidir. Rakip gücü elle yazılmaz:
    /// o yere kadar kazanılan parayla ortalama oyuncunun alabileceği yükseltme (<see cref="Economy.ExpectedLevel"/>) eksi bölümün payıdır.
    /// </summary>
    public sealed class BalanceTable
    {
        public const int MaxUpgradeLevel = 12;

        public double BaseCost = 90, CostGrowth = 1.55;
        public double EngineStep = 1.045, TopSpeedStep = 1.028, TireStep = 1.028, EnergyStep = 1.06;
        public double RewardBase = 40, RewardPerStage = 0.06;
        public double[] RankMultiplier = { 1.5, 1.0, 0.8, 0.65, 0.5 };
        /// <summary>İlk kez alınan her hedefin (yıldızın) ödülü, bölüm ödülünün payı.</summary>
        public double StarBonus = 0.5;
        /// <summary>Beklenen kazancın, her bölümü bir kez kazanıp hedeflerin yarısını almaya oranı (tekrar denemeler).</summary>
        public double ReplayFactor = 1.2;
        /// <summary>Rakibin, o yerdeki ortalama oyuncudan kaç yükseltme geride olduğu (bölüm sırasıyla; patron denk).</summary>
        public double[] RivalMargin = { 2.0, 1.5, 1.1, 0.8, 0.7, 0.5, 0.4, 0.3, 0.1, -0.2 };

        /// <summary>Sürücü sırasıyla (ilki patron) rakip seviyesinden düşülen pay: arkadakiler zayıf, öndekiler güçlü.</summary>
        public double[] RivalSpread = { 0.0, 0.5, 1.0, 1.5 };

        public BalanceTable Clone()
        {
            var c = (BalanceTable)MemberwiseClone();
            c.RankMultiplier = (double[])RankMultiplier.Clone();
            c.RivalMargin = (double[])RivalMargin.Clone(); c.RivalSpread = (double[])RivalSpread.Clone();
            return c;
        }
    }
}
