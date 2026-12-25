namespace ApexBrake.Game
{
    /// <summary>Bir dünyanın ilerlemesi: açılan bölüm, en iyi sıralar, yıldızlar ve süreler.</summary>
    public sealed class WorldProgress
    {
        public int UnlockedLevel = 1;
        public bool Completed;
        /// <summary>Bölüm başına en iyi sıra (0 = oynanmadı).</summary>
        public int[] BestRank = new int[Progression.LevelsPerWorld];
        /// <summary>Bölüm başına alınan hedefler (<see cref="Goals"/> bitleri).</summary>
        public int[] Stars = new int[Progression.LevelsPerWorld];
        /// <summary>Bölüm başına en iyi süre (milisaniye; 0 = yok).</summary>
        public int[] BestTime = new int[Progression.LevelsPerWorld];

        public int StarCount { get { int n = 0; foreach (int s in Stars) n += Goals.Count(s); return n; } }

        public bool IsNew
        {
            get
            {
                if (UnlockedLevel > 1 || Completed) return false;
                for (int i = 0; i < BestRank.Length; i++) if (BestRank[i] != 0 || Stars[i] != 0 || BestTime[i] != 0) return false;
                return true;
            }
        }
    }

    /// <summary>
    /// Kalıcı oyun durumu (save.json). Para, araba ve yükseltmeler oyuncunundur, dünya değişince sıfırlanmaz. UnlockedLevel, WorldCompleted,
    /// BestRank, Stars ve BestTime içinde bulunulan dünyayı gösterir.
    /// </summary>
    public sealed class GameState
    {
        public const int CurrentVersion = 2;
        public int Version = CurrentVersion;
        public long Money;
        public readonly WorldProgress[] Worlds = NewWorlds();
        int _world = 1;

        /// <summary>İçinde bulunulan dünya (1..17).</summary>
        public int World { get => _world; set => _world = value < 1 ? 1 : value > Worlds.Length ? Worlds.Length : value; }
        /// <summary>Sürülen araba (<see cref="Cars"/> kimliği).</summary>
        public int Car;

        WorldProgress Cur => Worlds[_world - 1];

        static WorldProgress[] NewWorlds()
        {
            var w = new WorldProgress[LevelCatalog.WorldCount];
            for (int i = 0; i < w.Length; i++) w[i] = new WorldProgress();
            return w;
        }

        /// <summary>Oynanabilen en ileri bölüm (1..10).</summary>
        public int UnlockedLevel { get => Cur.UnlockedLevel; set => Cur.UnlockedLevel = value; }
        public bool WorldCompleted { get => Cur.Completed; set => Cur.Completed = value; }
        public int[] BestRank { get => Cur.BestRank; set => Cur.BestRank = value; }
        public int[] Stars { get => Cur.Stars; set => Cur.Stars = value; }
        public int[] BestTime { get => Cur.BestTime; set => Cur.BestTime = value; }
        /// <summary>UpgradeKind sırasıyla, her biri 0..12.</summary>
        public int[] UpgradeLevels = new int[4];

        /// <summary>"" (cihaz dili), "tr" ya da "en".</summary>
        public string Language = "";
        /// <summary>Başlatılan yarış sayısı; yarış kimliği sayacı olarak da kullanılır.</summary>
        public int RacesPlayed;
        /// <summary>Bölüm 1 öğreticisi tamamlandı mı.</summary>
        public bool TutorialDone;
        public DailyState Daily = new DailyState();

        public int Level(UpgradeKind k) => UpgradeLevels[(int)k];
    }
}
