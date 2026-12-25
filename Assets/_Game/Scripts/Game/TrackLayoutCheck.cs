using System;
using System.Collections.Generic;

namespace ApexBrake.Game
{
    /// <summary>
    /// Bölüm tasarım kuralları (Faz 3 planı, Görev 3). Saf C#; yerleşim yatay düzlemde (2B) hesaplanır.
    /// "Engel" = viraj, rampa, tümsek ve daralma. Her ihlal "Kural @parça: ayrıntı" biçimindedir.
    /// </summary>
    public static class TrackLayoutCheck
    {
        public const float MinLength = 1100f, MaxLength = 1600f;
        public const float RampRunUp = 75f, RampRunOut = 25f, RampRunOutTight = 50f, TightRadius = 35f;   // keskin virajdan önce inişte fren yapacak yer kalır
        public const float NarrowRunOut = 50f, ObstacleGap = 25f, SameDirectionGap = 50f, LastStraight = 50f;
        /// <summary>Bitişik olmayan parçaların yol kenarları (banket dahil) arası en az mesafe.</summary>
        public const float EdgeClearance = 10f;
        /// <summary>5 şeritli yolun banket dahil yarı genişliği (8 + 1,5).</summary>
        public const float RoadHalfWidthWithShoulder = 5 * 3.2f * 0.5f + 1.5f;
        /// <summary>Çizgi üzerinde bu kadardan uzak noktalar "bitişik değil" sayılır (R 25'te kiriş 29 m'yi bu mesafeden önce aşar).</summary>
        public const float NeighbourArc = 40f;
        const float SampleStep = 1f;

        // Kural adları (testler ve ledger için)
        public const string RuleLength = "Length", RuleFirstPiece = "FirstPiece", RuleLastStraight = "LastStraight",
            RuleRampRunUp = "RampRunUp", RuleRampRunOut = "RampRunOut", RuleNarrowRunOut = "NarrowRunOut",
            RuleObstacleGap = "ObstacleGap", RuleSameDirection = "SameDirectionGap", RuleSelfIntersect = "SelfIntersect",
            RuleUnknownPiece = "UnknownPiece", RuleDifficulty = "Difficulty", RuleObstacleCount = "ObstacleCount";

        public static IReadOnlyList<string> Violations(LevelDef level)
        {
            var v = new List<string>();
            var ids = level.Pieces;
            if (ids == null || ids.Count == 0) { v.Add(RuleLength + " @-: empty level"); return v; }
            var shapes = new PieceShape[ids.Count];
            for (int i = 0; i < ids.Count; i++)
            {
                if (!PieceIds.IsKnown(ids[i])) { v.Add($"{RuleUnknownPiece} @{i}: {ids[i]}"); return v; }
                shapes[i] = PieceIds.Shape(ids[i]);
            }

            float total = 0f;
            foreach (var s in shapes) total += s.Length;
            if (total < MinLength - 0.01f || total > MaxLength + 0.01f) v.Add($"{RuleLength} @-: {total:0.0} m ({MinLength:0}–{MaxLength:0})");
            if (ids[0] != PieceIds.Straight100) v.Add($"{RuleFirstPiece} @0: {ids[0]} (Straight100 olmalı)");
            float tail = StraightRunBefore(shapes, shapes.Length);
            if (tail < LastStraight) v.Add($"{RuleLastStraight} @{shapes.Length - 1}: {tail:0} m düz (≥ {LastStraight})");

            int prevObstacle = -1;
            for (int i = 0; i < shapes.Length; i++)
            {
                var s = shapes[i];
                if (!s.IsObstacle) continue;

                float before = StraightRunBefore(shapes, i);
                if (prevObstacle >= 0)
                {
                    if (before < ObstacleGap) v.Add($"{RuleObstacleGap} @{i}: {before:0} m düz (≥ {ObstacleGap})");
                    var p = shapes[prevObstacle];
                    if (p.Kind == ShapeKind.Corner && s.Kind == ShapeKind.Corner && Math.Sign(p.TurnDeg) == Math.Sign(s.TurnDeg)
                        && Math.Abs(p.TurnDeg) + Math.Abs(s.TurnDeg) >= 90f - 0.01f && before < SameDirectionGap)
                        v.Add($"{RuleSameDirection} @{i}: {before:0} m düz (≥ {SameDirectionGap})");
                }

                if (s.Kind == ShapeKind.Ramp)
                {
                    if (before < RampRunUp) v.Add($"{RuleRampRunUp} @{i}: {before:0} m düz (≥ {RampRunUp})");
                    float after = StraightRunAfter(shapes, i);
                    int corner = NextCorner(shapes, i, out float toCorner);
                    float need = RampRunOut;
                    if (corner >= 0 && shapes[corner].Radius <= TightRadius) need = RampRunOutTight;
                    if (after < RampRunOut) v.Add($"{RuleRampRunOut} @{i}: {after:0} m düz (≥ {RampRunOut})");
                    else if (corner >= 0 && toCorner < need) v.Add($"{RuleRampRunOut} @{i}: viraja {toCorner:0} m (≥ {need})");
                }
                if (s.Kind == ShapeKind.Narrow)
                {
                    int corner = NextCorner(shapes, i, out float toCorner);
                    if (corner >= 0 && toCorner < NarrowRunOut) v.Add($"{RuleNarrowRunOut} @{i}: viraja {toCorner:0} m (≥ {NarrowRunOut})");
                }
                prevObstacle = i;
            }

            CheckSelfIntersection(shapes, v);
            CheckDifficulty(level.Level, shapes, v);
            return v;
        }

        static float StraightRunBefore(PieceShape[] s, int index)
        {
            float run = 0f;
            for (int j = index - 1; j >= 0 && !s[j].IsObstacle; j--) run += s[j].Length;
            return run;
        }

        static float StraightRunAfter(PieceShape[] s, int index)
        {
            float run = 0f;
            for (int j = index + 1; j < s.Length && !s[j].IsObstacle; j++) run += s[j].Length;
            return run;
        }

        /// <summary>Sonraki virajın sırası (yoksa −1) ve bu parçanın sonundan virajın başına uzunluk.</summary>
        static int NextCorner(PieceShape[] s, int index, out float distance)
        {
            distance = 0f;
            for (int j = index + 1; j < s.Length; j++)
            {
                if (s[j].Kind == ShapeKind.Corner) return j;
                distance += s[j].Length;
            }
            return -1;
        }

        // ---- yerleşim (2B) -----------------------------------------------------------

        public struct Sample { public float S, X, Z; public int Piece; }

        /// <summary>Çizgiyi 1 m aralıkla örnekler: (0,0)'dan +Z yönünde başlar; sağa dönüş +X'e doğru.</summary>
        public static List<Sample> Centerline(IReadOnlyList<string> ids)
        {
            var shapes = new PieceShape[ids.Count];
            for (int i = 0; i < ids.Count; i++) shapes[i] = PieceIds.Shape(ids[i]);
            return SamplesFromShapes(shapes);
        }

        static void CheckSelfIntersection(PieceShape[] shapes, List<string> v) =>
            CheckSelfIntersectionSamples(SamplesFromShapes(shapes), v);

        static List<Sample> SamplesFromShapes(PieceShape[] shapes)
        {
            var list = new List<Sample>();
            double x = 0, z = 0, heading = 0, s = 0;
            list.Add(new Sample());
            for (int i = 0; i < shapes.Length; i++)
            {
                var shape = shapes[i];
                int n = Math.Max(1, (int)Math.Ceiling(shape.Length / SampleStep));
                double ds = shape.Length / n;
                double dTheta = shape.Kind == ShapeKind.Corner ? Math.Sign(shape.TurnDeg) * ds / shape.Radius : 0.0;
                for (int k = 0; k < n; k++)
                {
                    double mid = heading + dTheta * 0.5;
                    x += ds * Math.Sin(mid);
                    z += ds * Math.Cos(mid);
                    heading += dTheta;
                    s += ds;
                    list.Add(new Sample { S = (float)s, X = (float)x, Z = (float)z, Piece = i });
                }
            }
            return list;
        }

        static void CheckSelfIntersectionSamples(List<Sample> pts, List<string> v)
        {
            float minDist = 2f * RoadHalfWidthWithShoulder + EdgeClearance;
            float minSq = minDist * minDist;
            var reported = new HashSet<long>();
            for (int a = 0; a < pts.Count; a++)
            {
                for (int b = a + 1; b < pts.Count; b++)
                {
                    if (pts[b].S - pts[a].S <= NeighbourArc) continue;
                    float dx = pts[a].X - pts[b].X, dz = pts[a].Z - pts[b].Z;
                    if (dx * dx + dz * dz >= minSq) continue;
                    long key = ((long)pts[a].Piece << 32) | (uint)pts[b].Piece;
                    if (reported.Add(key))
                        v.Add($"{RuleSelfIntersect} @{pts[a].Piece}-{pts[b].Piece}: çizgiler {Math.Sqrt(dx * dx + dz * dz):0.0} m (≥ {minDist:0})");
                }
            }
        }

        // ---- zorluk --------------------------------------------------------------------

        /// <summary>Bölüm başına en az / en çok engel: 1. bölüm ≤ 12, 10. bölüm ≥ 14 (yoğun pist: her 3–5 sn bir fren kararı); aradaki artış LevelCatalog testinde denetlenir.</summary>
        static void CheckDifficulty(int level, PieceShape[] shapes, List<string> v)
        {
            int ramps = 0, narrows = 0, r25 = 0, hairpins = 0, obstacles = 0;
            foreach (var s in shapes)
            {
                if (s.IsObstacle) obstacles++;
                if (s.Kind == ShapeKind.Ramp) ramps++;
                if (s.Kind == ShapeKind.Narrow) narrows++;
                if (s.Kind == ShapeKind.Corner && s.Radius <= 25f + 0.01f) r25++;
                if (s.Kind == ShapeKind.Corner && Math.Abs(s.TurnDeg) >= 180f - 0.01f) hairpins++;
            }
            if (level <= 2)
            {
                if (ramps > 0) v.Add($"{RuleDifficulty} @-: bölüm {level}'de rampa olmaz");
                if (narrows > 0) v.Add($"{RuleDifficulty} @-: bölüm {level}'de daralma olmaz");
                if (r25 > 0) v.Add($"{RuleDifficulty} @-: bölüm {level}'de R 25 olmaz");
                if (hairpins > 0) v.Add($"{RuleDifficulty} @-: bölüm {level}'de 180° olmaz");
            }
            if (level >= 3 && narrows == 0) v.Add($"{RuleDifficulty} @-: bölüm {level}'de en az bir daralma olmalı");
            if (level >= 4 && ramps == 0) v.Add($"{RuleDifficulty} @-: bölüm {level}'de en az bir rampa olmalı");
            if (level >= 5 && r25 == 0) v.Add($"{RuleDifficulty} @-: bölüm {level}'de en az bir R 25 olmalı");
            if (level >= 7 && hairpins == 0) v.Add($"{RuleDifficulty} @-: bölüm {level}'de en az bir 180° olmalı");
            if (level == 1 && obstacles > 12) v.Add($"{RuleObstacleCount} @-: bölüm 1'de {obstacles} engel (≤ 12)");
            if (level == 10 && obstacles < 14) v.Add($"{RuleObstacleCount} @-: bölüm 10'da {obstacles} engel (≥ 14)");
        }

        public static int ObstacleCount(LevelDef level)
        {
            int n = 0;
            foreach (var id in level.Pieces) if (PieceIds.Shape(id).IsObstacle) n++;
            return n;
        }
    }
}
