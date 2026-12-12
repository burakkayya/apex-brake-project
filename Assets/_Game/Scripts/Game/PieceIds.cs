using System;
using System.Collections.Generic;

namespace ApexBrake.Game
{
    /// <summary>Pist parçası kimlikleri ve şekilleri. Unity tarafındaki TrackPieceAsset.id aynı kimliği taşır.</summary>
    public static class PieceIds
    {
        public const string Straight25 = "Straight25", Straight50 = "Straight50", Straight100 = "Straight100";
        public const string CornerR90_R60 = "CornerR90_R60", CornerL90_R60 = "CornerL90_R60";
        public const string CornerR90_R40 = "CornerR90_R40", CornerL90_R40 = "CornerL90_R40";
        public const string CornerR90_R25 = "CornerR90_R25", CornerL90_R25 = "CornerL90_R25";
        public const string CornerR45_R60 = "CornerR45_R60", CornerL45_R60 = "CornerL45_R60";
        public const string CornerR45_R40 = "CornerR45_R40", CornerL45_R40 = "CornerL45_R40";
        public const string CornerR180_R35 = "CornerR180_R35", CornerL180_R35 = "CornerL180_R35";
        public const string Ramp = "Ramp", Bump = "Bump", Narrow3_60 = "Narrow3_60", Narrow2_60 = "Narrow2_60";

        /// <summary>Rampa çizgisinin gerçek yay uzunluğu (46 m yatay profil; Faz 2c ölçümü, PlayMode ±1 m denetler).</summary>
        public const float RampArcLength = 46.2f;
        /// <summary>Tümsek çizgisinin yay uzunluğu (12 m, 0,8 m kosinüs tepe).</summary>
        public const float BumpArcLength = 12.13f;

        static readonly Dictionary<string, PieceShape> Shapes = new Dictionary<string, PieceShape>
        {
            { Straight25, new PieceShape(ShapeKind.Straight, 25f) },
            { Straight50, new PieceShape(ShapeKind.Straight, 50f) },
            { Straight100, new PieceShape(ShapeKind.Straight, 100f) },
            { CornerR90_R60, Corner(90f, 60f) }, { CornerL90_R60, Corner(-90f, 60f) },
            { CornerR90_R40, Corner(90f, 40f) }, { CornerL90_R40, Corner(-90f, 40f) },
            { CornerR90_R25, Corner(90f, 25f) }, { CornerL90_R25, Corner(-90f, 25f) },
            { CornerR45_R60, Corner(45f, 60f) }, { CornerL45_R60, Corner(-45f, 60f) },
            { CornerR45_R40, Corner(45f, 40f) }, { CornerL45_R40, Corner(-45f, 40f) },
            { CornerR180_R35, Corner(180f, 35f) }, { CornerL180_R35, Corner(-180f, 35f) },
            { Ramp, new PieceShape(ShapeKind.Ramp, RampArcLength) },
            { Bump, new PieceShape(ShapeKind.Bump, BumpArcLength) },
            { Narrow3_60, new PieceShape(ShapeKind.Narrow, 60f, 0f, 0f, 3) },
            { Narrow2_60, new PieceShape(ShapeKind.Narrow, 60f, 0f, 0f, 2) },
        };

        static readonly string[] AllIds =
        {
            Straight25, Straight50, Straight100,
            CornerR90_R60, CornerL90_R60, CornerR90_R40, CornerL90_R40, CornerR90_R25, CornerL90_R25,
            CornerR45_R60, CornerL45_R60, CornerR45_R40, CornerL45_R40, CornerR180_R35, CornerL180_R35,
            Ramp, Bump, Narrow3_60, Narrow2_60,
        };

        static PieceShape Corner(float turnDeg, float radius) =>
            new PieceShape(ShapeKind.Corner, (float)(radius * Math.Abs(turnDeg) * Math.PI / 180.0), turnDeg, radius);

        public static IReadOnlyList<string> All => AllIds;

        public static PieceShape Shape(string id)
        {
            if (id != null && Shapes.TryGetValue(id, out var s)) return s;
            throw new ArgumentException("Unknown piece id: " + (id ?? "<null>"), nameof(id));
        }

        public static bool IsKnown(string id) => id != null && Shapes.ContainsKey(id);
    }
}
