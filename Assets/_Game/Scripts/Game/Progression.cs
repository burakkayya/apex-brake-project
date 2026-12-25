using System;

namespace ApexBrake.Game
{
    /// <summary>İlerleme kuralları: bölüm kilidi, yükseltme alımı, yarış sonucunun işlenmesi.</summary>
    public static class Progression
    {
        public const int LevelsPerWorld = 10;

        /// <summary>Açılmış bölümler (eskiler dahil) oynanabilir (spec §12.8).</summary>
        public static bool CanPlay(GameState s, int level) => level >= 1 && level <= Math.Min(s.UnlockedLevel, LevelsPerWorld);

        /// <summary>Dünya açık mı: ilk dünya hep açık, sonrakiler bir önceki dünya bitince.</summary>
        public static bool WorldOpen(GameState s, int world) => world == 1 || (world > 1 && world <= s.Worlds.Length && s.Worlds[world - 2].Completed);

        public static bool CanPlay(GameState s, int world, int level) => WorldOpen(s, world) && level >= 1 && level <= Math.Min(s.Worlds[world - 1].UnlockedLevel, LevelsPerWorld);

        /// <summary>Bu bölümden sonra oynanacak yer: sıradaki bölüm ya da biten dünyadan sonraki dünyanın ilk bölümü; yoksa (0, 0).</summary>
        public static (int world, int level) Next(GameState s, int world, int level)
        {
            if (level < LevelsPerWorld) return CanPlay(s, world, level + 1) ? (world, level + 1) : (0, 0);
            return world < s.Worlds.Length && WorldOpen(s, world + 1) ? (world + 1, 1) : (0, 0);
        }

        /// <summary>Sıradaki yükseltmenin fiyatı.</summary>
        public static long Cost(GameState s, BalanceTable t, UpgradeKind k) => Economy.UpgradeCost(t, s.Level(k));

        public static bool IsMaxed(GameState s, UpgradeKind k) => s.Level(k) >= BalanceTable.MaxUpgradeLevel;

        public static bool CanBuy(GameState s, BalanceTable t, UpgradeKind k) => !IsMaxed(s, k) && s.Money >= Cost(s, t, k);

        public static bool TryBuy(GameState s, BalanceTable t, UpgradeKind k)
        {
            if (!CanBuy(s, t, k)) return false;
            s.Money -= Cost(s, t, k);
            s.UpgradeLevels[(int)k]++;
            return true;
        }

        /// <summary>Yükseltmelerin fizik çarpanları (arabanın huyu ayrıca çarpılır).</summary>
        public static PhysicsFactors PlayerFactors(GameState s, BalanceTable t) =>
            Economy.Factors(t, s.Level(UpgradeKind.Acceleration), s.Level(UpgradeKind.TopSpeed), s.Level(UpgradeKind.Tire), s.Level(UpgradeKind.Energy));

        public static void Pay(GameState s, long amount) => s.Money = s.Money > long.MaxValue - amount ? long.MaxValue : s.Money + amount;

        /// <summary>
        /// Ödülü ekler ve döndürür; en iyi sırayı, süreyi ve yıldızları günceller. Açık en ileri bölümde (oyun dışı kalmadan) 1. olmak sonraki
        /// bölümü açar; 10. bölümde dünya tamamlanır. RacesPlayed burada artmaz (yarış başlarken artar).
        /// </summary>
        public static long ApplyRaceResult(GameState s, BalanceTable t, int level, RaceResult r)
        {
            if (level < 1 || level > LevelsPerWorld) throw new ArgumentOutOfRangeException(nameof(level));
            int bits = r.Out ? 0 : r.Stars & Goals.All, yeni = bits & ~s.Stars[level - 1]; s.Stars[level - 1] |= bits;
            long reward = Economy.Reward(t, s.World, level, r, Goals.Count(yeni));
            Pay(s, reward);
            if (!r.Out && r.Rank >= 1)
            {
                int best = s.BestRank[level - 1], ms = (int)Math.Round(r.TimeSeconds * 1000f), sure = s.BestTime[level - 1];
                if (best == 0 || r.Rank < best) s.BestRank[level - 1] = r.Rank;
                if (ms > 0 && (sure == 0 || ms < sure)) s.BestTime[level - 1] = ms;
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
