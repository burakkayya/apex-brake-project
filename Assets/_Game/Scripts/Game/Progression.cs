using System;

namespace ApexBrake.Game
{
    /// <summary>İlerleme kuralları: bölüm kilidi, yükseltme alımı, yarış sonucunun işlenmesi.</summary>
    public static class Progression
    {
        public const int LevelsPerWorld = 10;

        /// <summary>Açılmış bölümler (eskiler dahil) oynanabilir (spec §12.8).</summary>
        public static bool CanPlay(GameState s, int level) => level >= 1 && level <= Math.Min(s.UnlockedLevel, LevelsPerWorld);

        public static long Cost(GameState s, BalanceTable t, UpgradeKind k) => Economy.UpgradeCost(t, k, s.Level(k));

        public static bool IsMaxed(GameState s, UpgradeKind k) => s.Level(k) >= BalanceTable.MaxUpgradeLevel;

        public static bool CanBuy(GameState s, BalanceTable t, UpgradeKind k) => !IsMaxed(s, k) && s.Money >= Cost(s, t, k);

        public static bool TryBuy(GameState s, BalanceTable t, UpgradeKind k)
        {
            if (!CanBuy(s, t, k)) return false;
            s.Money -= Cost(s, t, k);
            s.UpgradeLevels[(int)k]++;
            return true;
        }

        /// <summary>Oyuncunun fizik çarpanları (İvme, Hız, Lastik seviyelerinden).</summary>
        public static PhysicsFactors PlayerFactors(GameState s, BalanceTable t) =>
            Economy.PlayerFactors(t, s.Level(UpgradeKind.Acceleration), s.Level(UpgradeKind.TopSpeed), s.Level(UpgradeKind.Tire));

        /// <summary>
        /// Ödülü ekler ve döndürür; en iyi sırayı günceller. Açık en ileri bölümde (oyun dışı kalmadan) 1. olmak sonraki
        /// bölümü açar; 10. bölümde dünya tamamlanır. RacesPlayed burada artmaz (yarış başlarken artar).
        /// </summary>
        public static long ApplyRaceResult(GameState s, BalanceTable t, int level, RaceResult r)
        {
            if (level < 1 || level > LevelsPerWorld) throw new ArgumentOutOfRangeException(nameof(level));
            long reward = Economy.Reward(t, level, r, s.Level(UpgradeKind.Income));
            s.Money = s.Money > long.MaxValue - reward ? long.MaxValue : s.Money + reward;
            if (!r.Out && r.Rank >= 1)
            {
                int best = s.BestRank[level - 1];
                if (best == 0 || r.Rank < best) s.BestRank[level - 1] = r.Rank;
            }
            if (!r.Out && r.Rank == 1 && level == s.UnlockedLevel)
            {
                if (level < LevelsPerWorld) s.UnlockedLevel = level + 1;
                else s.WorldCompleted = true;
            }
            return reward;
        }
    }
}
