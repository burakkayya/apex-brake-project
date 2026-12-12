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
            // 1 — geniş virajlar, bir tümsek (5 engel)
            new[] { S100, S50, R90_60, S100, S50, BUMP, S100, L90_60, S100, S50, R45_60, S100, L90_40, S100, S100, S50 },
            // 2 — R 40'lar ve 45°'ler (7 engel)
            new[] { S100, L90_60, S100, S25, R45_40, S50, BUMP, S100, R90_40, S100, S50, L45_60, S50, L90_60, S100, S50, R45_60, S100, S50 },
            // 3 — ilk daralma (8 engel)
            new[] { S100, R90_60, S100, N3, S50, L90_40, S100, BUMP, S50, R45_40, S100, L90_60, S50, BUMP, S50, R90_40, S100, S50 },
            // 4 — ilk rampa (9 engel)
            new[] { S100, L90_60, S100, N3, S50, R90_40, S100, RAMP, S100, L90_40, S50, BUMP, S50, R45_60, S50, L45_40, S50, BUMP, S100 },
            // 5 — ilk R 25 (9 engel)
            new[] { S100, R90_40, S100, RAMP, S100, L90_60, S50, N3, S50, R90_25, S100, BUMP, S50, L90_40, S50, R45_40, S50, BUMP, S100 },
            // 6 — dar daralma ve iki rampa (10 engel)
            new[] { S100, L90_40, S100, RAMP, S50, BUMP, S50, R90_40, S50, N2, S50, L90_25, S100, RAMP, S100, R45_60, S50, L45_40, S50, BUMP, S50 },
            // 7 — ilk 180° (10 engel)
            new[] { S100, R90_60, S100, N3, S50, L90_40, S100, RAMP, S100, R180, S100, BUMP, S50, L90_25, S50, R45_40, S50, BUMP, S50, L90_40, S100 },
            // 8 — (11 engel)
            new[] { S100, L90_40, S50, BUMP, S50, R90_25, S100, RAMP, S100, L180, S100, N2, S50, R90_40, S50, BUMP, S25, L45_40, S50, R45_60, S50, L90_25, S100 },
            // 9 — (11 engel)
            new[] { S100, R90_40, S100, RAMP, S100, L90_25, S50, N3, S50, R180, S100, BUMP, S25, L45_40, S50, R90_25, S100, RAMP, S100, L90_40, S50, BUMP, S50 },
            // 10 — final (12 engel)
            new[] { S100, L90_25, S100, RAMP, S100, R90_40, S50, N2, S50, L180, S50, BUMP, S25, R45_40, S50, L90_25, S100, RAMP, S100, R90_40, S50, N3, S50, BUMP, S50 },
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
