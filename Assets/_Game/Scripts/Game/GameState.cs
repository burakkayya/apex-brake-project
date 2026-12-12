namespace ApexBrake.Game
{
    /// <summary>Kalıcı oyun durumu (save.json). Para long; yükseltme seviyeleri UpgradeKind sırasıyla.</summary>
    public sealed class GameState
    {
        public const int CurrentVersion = 1;
        public int Version = CurrentVersion;
        public long Money;
        public int World = 1;
        /// <summary>Oynanabilen en ileri bölüm (1..10).</summary>
        public int UnlockedLevel = 1;
        public bool WorldCompleted;
        public int[] UpgradeLevels = new int[4];
        /// <summary>"" (cihaz dili), "tr" ya da "en".</summary>
        public string Language = "";
        /// <summary>Başlatılan yarış sayısı; yarış kimliği sayacı olarak da kullanılır.</summary>
        public int RacesPlayed;
        /// <summary>Bölüm başına en iyi sıra (0 = oynanmadı).</summary>
        public int[] BestRank = new int[Progression.LevelsPerWorld];

        public int Level(UpgradeKind k) => UpgradeLevels[(int)k];
    }
}
