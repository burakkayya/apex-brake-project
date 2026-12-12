using System;
using System.Collections.Generic;

namespace ApexBrake.Game
{
    /// <summary>Dünya ve bölüm parça dizileri. Dünya 1 = Çöl (10 bölüm). Kurallar TrackLayoutCheck'te.</summary>
    public static class LevelCatalog
    {
        const string S25 = PieceIds.Straight25, S50 = PieceIds.Straight50, S100 = PieceIds.Straight100;
        const string R90_60 = PieceIds.CornerR90_R60, L90_60 = PieceIds.CornerL90_R60;
        const string R90_40 = PieceIds.CornerR90_R40, L90_40 = PieceIds.CornerL90_R40;
        const string R90_25 = PieceIds.CornerR90_R25, L90_25 = PieceIds.CornerL90_R25;
        const string R45_60 = PieceIds.CornerR45_R60, L45_60 = PieceIds.CornerL45_R60;
        const string R45_40 = PieceIds.CornerR45_R40, L45_40 = PieceIds.CornerL45_R40;
        const string R180 = PieceIds.CornerR180_R35, L180 = PieceIds.CornerL180_R35;
        const string RAMP = PieceIds.Ramp, BUMP = PieceIds.Bump, N3 = PieceIds.Narrow3_60, N2 = PieceIds.Narrow2_60;

        static readonly string[][] Desert =
        {
            // Bölümler 45–60 sn sürecek uzunlukta (1650–2100 m); engel sayısı bölümle artar.
            // 1 — 1723 m, 7 engel: geniş virajlar, bir tümsek
            new[] { S100, S50, R45_60, S100, S100, S50, L90_60, S100, R45_40, S100, S100, L90_40, S100, S100, BUMP, S100, S50, L90_40, S100, S100, R90_40, S100 },
            // 2 — 1746 m, 10 engel: R 40'lar ve 45°'ler
            new[] { S100, BUMP, S100, R90_40, S100, S50, R45_40, S100, S50, L45_60, S100, S50, L45_40, S100, S50, R90_60, S50, S25, R45_60, S100, L90_40, S50, S25, R90_40, S50, L90_60, S100 },
            // 3 — 1777 m, 11 engel: ilk daralma
            new[] { S100, S50, R45_60, S100, R45_40, S100, BUMP, S50, BUMP, S50, L90_40, S100, L45_40, S100, L90_40, S100, N3, S100, S50, R45_60, S100, S50, R45_60, S100, L90_40, S100, S50 },
            // 4 — 1802 m, 12 engel: ilk rampa
            new[] { S100, R45_40, S50, N3, S100, R90_60, S100, S50, L45_40, S100, L45_40, S100, S50, BUMP, S25, L90_60, S100, R90_40, S50, S25, L90_40, S100, RAMP, S50, BUMP, S50, L90_40, S100, S50 },
            // 5 — 1824 m, 12 engel: ilk R 25'ler
            new[] { S100, L90_60, S100, S50, L90_60, S50, R90_25, S50, L90_25, S50, S25, L45_40, S100, L90_40, S100, R90_60, S100, BUMP, S50, S25, N3, S100, RAMP, S100, BUMP, S25, L90_40, S100, S50 },
            // 6 — 1902 m, 14 engel: dar daralma ve iki rampa
            new[] { S100, L90_60, S100, RAMP, S100, R90_25, S50, R90_25, S50, S25, L90_40, S50, S25, BUMP, S100, RAMP, S100, S50, N2, S100, L45_60, S50, N3, S100, BUMP, S50, L90_25, S50, L45_40, S50, BUMP, S100, S50 },
            // 7 — 1971 m, 14 engel: ilk 180°
            new[] { S100, S50, BUMP, S50, L45_60, S100, RAMP, S100, R45_40, S50, S25, L45_40, S50, S25, L45_40, S50, BUMP, S100, RAMP, S100, N3, S50, S25, N3, S50, L45_40, S100, L180, S50, S25, R90_25, S100, BUMP, S100, S100 },
            // 8 — 1894 m, 15 engel
            new[] { S100, BUMP, S100, RAMP, S100, L90_25, S25, BUMP, S100, R180, S50, N2, S50, S25, R90_60, S50, S25, L45_40, S25, BUMP, S50, R90_25, S100, L90_25, S50, L45_60, S50, S25, N3, S100, RAMP, S50, S25, R90_60, S50 },
            // 9 — 2065 m, 15 engel
            new[] { S100, L45_40, S50, L45_40, S100, L45_40, S25, R90_25, S100, RAMP, S100, L180, S100, S50, BUMP, S25, BUMP, S100, RAMP, S100, RAMP, S100, N2, S50, BUMP, S25, N3, S100, S50, BUMP, S100, R90_25, S100, S100 },
            // 10 — 2025 m, 17 engel: final
            new[] { S100, L90_25, S25, N2, S50, BUMP, S100, R45_60, S100, RAMP, S50, BUMP, S25, L45_60, S100, RAMP, S100, RAMP, S50, N3, S100, S50, R180, S50, BUMP, S100, BUMP, S25, L90_25, S25, R45_40, S50, L90_25, S100, L90_25, S100, S25 },
        };

        public static int WorldCount => 1;

        public static int LevelCount(int world)
        {
            if (world == 1) return Desert.Length;
            throw new ArgumentOutOfRangeException(nameof(world));
        }

        public static LevelDef Get(int world, int level)
        {
            if (level < 1 || level > LevelCount(world)) throw new ArgumentOutOfRangeException(nameof(level));
            return new LevelDef(world, level, Array.AsReadOnly(Desert[level - 1]));
        }
    }
}
