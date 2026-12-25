namespace ApexBrake.Game
{
    /// <summary>Bir dünyanın ilerlemesi: açılan bölüm, en iyi sıralar ve o dünyanın arabalarının yükseltmeleri.</summary>
    public sealed class WorldProgress
    {
        public int UnlockedLevel = 1;
        public bool Completed;
        public int[] UpgradeLevels = new int[4];
        public int[] BestRank = new int[Progression.LevelsPerWorld];

        public bool IsNew
        {
            get
            {
                if (UnlockedLevel > 1 || Completed) return false;
                for (int i = 0; i < 3; i++) if (UpgradeLevels[i] != 0) return false;
                foreach (int b in BestRank) if (b != 0) return false;
                return true;
            }
        }
    }

    /// <summary>
    /// Kalıcı oyun durumu (save.json). Para long; yükseltme seviyeleri UpgradeKind sırasıyla. Her dünyanın kendi arabaları olduğundan
    /// İvme, Hız ve Lastik dünya başınadır; para ve Gelir her dünyada ortaktır (spec §5.4). UnlockedLevel, WorldCompleted,
    /// UpgradeLevels ve BestRank içinde bulunulan dünyayı gösterir.
    /// </summary>
    public sealed class GameState
    {
        public const int CurrentVersion = 1;
        public int Version = CurrentVersion;
        public long Money;
        public readonly WorldProgress[] Worlds = NewWorlds();
        int _world = 1;

        /// <summary>İçinde bulunulan dünya (1..17). Değişince Gelir seviyesi yeni dünyaya taşınır.</summary>
        public int World
        {
            get => _world;
            set
            {
                int income = UpgradeLevels[(int)UpgradeKind.Income];
                _world = value < 1 ? 1 : value > Worlds.Length ? Worlds.Length : value;
                UpgradeLevels[(int)UpgradeKind.Income] = income;
            }
        }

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
        public int[] UpgradeLevels { get => Cur.UpgradeLevels; set => Cur.UpgradeLevels = value; }
        /// <summary>"" (cihaz dili), "tr" ya da "en".</summary>
        public string Language = "";
        /// <summary>Başlatılan yarış sayısı; yarış kimliği sayacı olarak da kullanılır.</summary>
        public int RacesPlayed;
        /// <summary>Bölüm 1 öğreticisi tamamlandı mı (kayıtta isteğe bağlı; eski kayıtlarda yok → false).</summary>
        public bool TutorialDone;
        /// <summary>Bölüm başına en iyi sıra (0 = oynanmadı).</summary>
        public int[] BestRank { get => Cur.BestRank; set => Cur.BestRank = value; }

        public int Level(UpgradeKind k) => UpgradeLevels[(int)k];
    }
}
