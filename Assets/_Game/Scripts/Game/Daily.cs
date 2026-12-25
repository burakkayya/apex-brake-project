using System;

namespace ApexBrake.Game
{
    /// <summary>Günün pistinin kaydı. Günler yyyyMMdd tamsayısıdır.</summary>
    public sealed class DailyState
    {
        public int Key, Tries, BestTime, Medal;                 // son oynanan gün: kullanılan hak, en iyi süre (ms), madalya (0 yok, 1 bronz, 2 gümüş, 3 altın)
        public int Streak, StreakKey, PassKey;                  // art arda gün, son bitirilen gün, son kaçırma hakkının kullanıldığı gün
        public int[] ToArray() => new[] { Key, Tries, BestTime, Medal, Streak, StreakKey, PassKey };
        public static DailyState From(int[] a) => new DailyState { Key = a[0], Tries = a[1], BestTime = a[2], Medal = a[3], Streak = a[4], StreakKey = a[5], PassKey = a[6] };
        public const int Fields = 7;
    }

    /// <summary>Günün pisti: tarihten çıkar, herkeste aynıdır, internet istemez. Henüz açılmamış bir dünya da olabilir; araba da günündür.</summary>
    public readonly struct DailyTrack
    {
        public readonly int Key, World, Level, Car;
        /// <summary>Altın ve gümüş süreleri (sn); bitirene bronz.</summary>
        public readonly float Gold, Silver;
        public DailyTrack(int key, int world, int level, int car, float gold, float silver) { Key = key; World = world; Level = level; Car = car; Gold = gold; Silver = silver; }
    }

    /// <summary>
    /// Günün pisti kuralları: günde üç hak, herkes aynı güçte. Seri art arda günlerle uzar; bir günü kaçırmak yedi günde bir kez affedilir.
    /// </summary>
    public static class Daily
    {
        public const int TriesPerDay = 3, ForgiveEvery = 7;
        /// <summary>Bütün arabaların yükseltme seviyesi: herkes aynı güçte.</summary>
        public const double Power = 5.0;

        public static int Key(DateTime d) => d.Year * 10000 + d.Month * 100 + d.Day;
        static DateTime Date(int key) => new DateTime(key / 10000, key / 100 % 100, key % 100);
        static bool Valid(int key) { try { return key > 20000101 && Date(key).Year > 2000; } catch (ArgumentOutOfRangeException) { return false; } }

        public static DailyTrack Track(BalanceTable t, DateTime day)
        {
            int key = Key(day); uint h = (uint)key * 2654435761u; h ^= h >> 15; h *= 2246822519u; h ^= h >> 13;
            int world = (int)(h % (uint)LevelCatalog.WorldCount) + 1, level = 3 + (int)(h / 97u % 7u), car = Cars.Id(world, (int)(h / 1021u % (uint)Cars.PerWorld));
            var lap = LapModel.Run(LevelCatalog.Get(world, level).Pieces, Factors(t) * Cars.Class(car).Factors, WorldPhysics.Grip(world));
            return new DailyTrack(key, world, level, car, (float)(Math.Round(lap.Time * 1.11 * 2) / 2), (float)(Math.Round(lap.Time * 1.19 * 2) / 2));
        }

        public static PhysicsFactors Factors(BalanceTable t) => Economy.FactorsForLevel(t, Power);

        /// <summary>Bugün kalan hak. Saat bir gün geri alınmışsa hak verilmez; kayıtlı gün daha ilerideyse saat o zaman yanlışmış demektir, bugün baştan başlar.</summary>
        public static int TriesLeft(DailyState s, int today) => Ahead(s.Key, today) == 1 ? 0 : s.Key != today ? TriesPerDay : Math.Max(0, TriesPerDay - s.Tries);

        static int Ahead(int key, int today) => key > today && Valid(key) && Valid(today) ? (int)(Date(key) - Date(today)).TotalDays : 0;

        /// <summary>Hakkı yarış başlarken harcar.</summary>
        public static bool Begin(DailyState s, int today)
        {
            if (TriesLeft(s, today) <= 0) return false;
            if (s.Key != today) { s.Key = today; s.Tries = 0; s.BestTime = 0; s.Medal = 0; }
            s.Tries++; return true;
        }

        /// <summary>Bugünkü seri: kopmuşsa 0 (bugün oynanınca 1'den başlar).</summary>
        public static int CurrentStreak(DailyState s, int today) => s.StreakKey == today ? s.Streak : Continues(s, today, out _) ? s.Streak : 0;

        static bool Continues(DailyState s, int today, out bool forgiven)
        {
            forgiven = false; if (!Valid(s.StreakKey) || !Valid(today)) return false;
            int gap = (int)(Date(today) - Date(s.StreakKey)).TotalDays;
            if (gap == 1) return true;
            if (gap != 2 || s.PassKey <= today && Valid(s.PassKey) && (Date(today) - Date(s.PassKey)).TotalDays < ForgiveEvery) return false;
            forgiven = true; return true;
        }

        public static int MedalFor(DailyTrack d, float seconds) => seconds <= d.Gold ? 3 : seconds <= d.Silver ? 2 : 1;

        /// <summary>Biten yarışı işler: seri, en iyi süre, madalya. Kazancı döndürür: yalnız yükselen madalya ve günün ilk bitirişi öder; seri çarpanı en çok 2.</summary>
        public static long Finish(DailyState s, BalanceTable t, DailyTrack d, float seconds, int stage)
        {
            if (s.StreakKey != d.Key)
            {
                bool go = Continues(s, d.Key, out bool forgiven); if (go && forgiven) s.PassKey = d.Key;
                s.Streak = go ? s.Streak + 1 : 1; s.StreakKey = d.Key;
            }
            int ms = Math.Max(1, (int)Math.Round(seconds * 1000f)); if (s.BestTime == 0 || ms < s.BestTime) s.BestTime = ms;
            int m = MedalFor(d, seconds), once = s.Medal; if (m <= once) return 0; s.Medal = m;
            double b = t.RewardBase * (1.0 + t.RewardPerStage * stage) * (1.0 + 0.1 * Math.Min(10, s.Streak - 1));
            return Math.Max(1L, (long)Math.Round(b * (m - once)));
        }
    }
}
