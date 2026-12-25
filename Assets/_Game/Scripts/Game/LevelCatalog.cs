using System;
using System.Collections.Generic;

namespace ApexBrake.Game
{
    /// <summary>Dünya ve bölüm parça dizileri. Dünya 1 = Şehir, 2–17 LevelCatalog.Worlds.cs'te; dünya başına 10 bölüm. Kurallar TrackLayoutCheck'te.</summary>
    public static partial class LevelCatalog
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
            // Yoğun pistler (2026-12-13): gerçek tutunmada (≈ 1 g) her viraj fren ister; düzlükler kısa (25–100 m) olduğundan
            // her 3–5 sn bir fren kararı. Rampaların çoğunun ardından viraj gelir (havada fren tutmaz: rampadan önce yavaşla).
            // Uzunluklar ölçülen sürelere göre (usta bot, rakip gücünde ≈ 55 sn).
            // 1 — 1171 m, 10 engel
            new[] { S100, L90_40, S50, S25, L45_40, S50, R45_40, S100, R45_40, S50, L90_60, S50, R45_40, S100, R90_40, S50, BUMP, S50, S25, R45_40, S50, R45_40, S50 },
            // 2 — 1221 m, 11 engel
            new[] { S100, R45_40, S50, L90_60, S50, L45_60, S50, R45_40, S50, BUMP, S25, R90_40, S50, S25, R90_40, S25, L45_40, S50, L45_60, S50, S25, L90_60, S50, S25, R45_40, S50 },
            // 3 — 1211 m, 12 engel: ilk daralma
            new[] { S100, L45_40, S25, R45_60, S50, S25, L45_60, S25, BUMP, S25, R45_40, S25, L45_40, S25, N3, S50, L45_40, S50, R45_60, S50, S25, R90_40, S50, R45_60, S50, S25, BUMP, S100, S50 },
            // 4 — 1320 m, 12 engel: ilk rampa (ardından viraj)
            new[] { S100, R90_60, S50, S25, R90_40, S50, S25, R45_60, S25, L90_40, S50, S25, L90_40, S50, L45_60, S50, BUMP, S50, L45_40, S50, N3, S100, RAMP, S25, BUMP, S25, R45_40, S50 },
            // 5 — 1150 m, 13 engel: R 25'ler, rampadan R 25'e
            new[] { S100, R45_40, S25, L45_40, S25, R45_40, S25, BUMP, S25, L90_40, S25, N3, S50, L45_40, S50, S25, RAMP, S25, L90_25, S50, BUMP, S25, R90_25, S50, S25, R90_25, S25, L90_40, S100 },
            // 6 — 1391 m, 13 engel: dar daralma, iki rampa
            new[] { S100, L90_25, S25, R90_40, S100, N3, S50, BUMP, S50, S25, R45_40, S50, N2, S50, BUMP, S100, RAMP, S50, L90_25, S50, S25, L90_40, S100, RAMP, S25, R45_40, S25, BUMP, S50 },
            // 7 — 1297 m, 13 engel: ilk 180° (rampadan)
            new[] { S100, RAMP, S25, R180, S25, BUMP, S50, BUMP, S50, L90_25, S50, L90_25, S50, S25, RAMP, S25, L45_40, S50, N2, S50, S25, R45_60, S50, R45_40, S25, BUMP, S50, N3, S100 },
            // 8 — 1285 m, 13 engel
            new[] { S100, BUMP, S50, L180, S50, BUMP, S25, R45_60, S50, S25, RAMP, S25, R90_40, S50, S25, N3, S50, S25, RAMP, S25, R90_25, S25, L90_40, S25, BUMP, S25, N2, S50, L90_25, S50 },
            // 9 — 1340 m, 14 engel: üç rampa
            new[] { S100, R45_60, S25, L90_25, S50, BUMP, S50, S25, RAMP, S25, BUMP, S25, N3, S50, S25, RAMP, S25, R90_25, S100, RAMP, S25, R45_60, S50, BUMP, S25, L180, S50, N3, S50, BUMP, S50 },
            // 10 — 1365 m, 14 engel: final
            new[] { S100, R90_25, S50, S25, RAMP, S50, R45_60, S50, R90_25, S25, N2, S50, BUMP, S100, RAMP, S25, L45_60, S50, N3, S50, BUMP, S25, BUMP, S50, S25, RAMP, S25, R180, S25, BUMP, S50 },
        };

        /// <summary>Dünyanın son bölümü: patronla teke tek.</summary>
        public static bool IsBoss(int level) => level == Progression.LevelsPerWorld;

        public static int WorldCount => 1 + MoreWorlds.Length;

        public static int LevelCount(int world)
        {
            return Pieces(world).Length;
        }

        static string[][] Pieces(int world)
        {
            if (world < 1 || world > WorldCount) throw new ArgumentOutOfRangeException(nameof(world));
            return world == 1 ? Desert : MoreWorlds[world - 2];
        }

        public static LevelDef Get(int world, int level)
        {
            if (level < 1 || level > LevelCount(world)) throw new ArgumentOutOfRangeException(nameof(level));
            return new LevelDef(world, level, Array.AsReadOnly(Pieces(world)[level - 1]));
        }
    }
}
