using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using ApexBrake.Game;

namespace ApexBrake.Tests.EditMode
{
    public class LevelCatalogTests
    {
        static LevelDef L(int level, params string[] ids) => new LevelDef(1, level, ids);
        static bool Has(IReadOnlyList<string> v, string rule) => v.Any(x => x.StartsWith(rule + " "));

        [Test] public void World1_Has10Levels() => Assert.AreEqual(10, LevelCatalog.LevelCount(1));

        [Test] public void Has17Worlds_With10LevelsEach()
        {
            Assert.AreEqual(17, LevelCatalog.WorldCount);
            for (int w = 1; w <= LevelCatalog.WorldCount; w++) Assert.AreEqual(10, LevelCatalog.LevelCount(w), $"dünya {w}");
        }

        [Test] public void EveryWorld_HasNoViolations_AndGetsHarder()
        {
            var all = new List<string>(); var seen = new HashSet<string>();
            for (int w = 1; w <= LevelCatalog.WorldCount; w++)
            {
                int prev = 0;
                for (int l = 1; l <= LevelCatalog.LevelCount(w); l++)
                {
                    var d = LevelCatalog.Get(w, l);
                    foreach (var v in TrackLayoutCheck.Violations(d)) all.Add($"Dünya {w} bölüm {l}: {v}");
                    int n = TrackLayoutCheck.ObstacleCount(d);
                    if (n < prev) all.Add($"Dünya {w} bölüm {l}: engel azaldı {prev} → {n}");
                    prev = n;
                    if (!seen.Add(string.Join(",", d.Pieces))) all.Add($"Dünya {w} bölüm {l}: pist tekrar ediyor");
                }
            }
            Assert.IsEmpty(all, string.Join("\n", all));
        }

        [Test] public void EveryPieceId_HasShape()
        {
            foreach (var id in PieceIds.All)
                Assert.Greater(PieceIds.Shape(id).Length, 0f, id);
            Assert.Throws<System.ArgumentException>(() => PieceIds.Shape("Nope"));
        }

        [Test] public void CornerShapes_TurnAndLength()
        {
            var a = PieceIds.Shape(PieceIds.CornerR45_R60);
            Assert.AreEqual(45f, a.TurnDeg); Assert.AreEqual(47.12f, a.Length, 0.01f);
            var b = PieceIds.Shape(PieceIds.CornerL180_R35);
            Assert.AreEqual(-180f, b.TurnDeg); Assert.AreEqual(109.96f, b.Length, 0.01f);
        }

        [Test] public void EveryLevel_HasNoViolations()
        {
            var all = new List<string>();
            for (int l = 1; l <= 10; l++)
            {
                var d = LevelCatalog.Get(1, l);
                foreach (var v in TrackLayoutCheck.Violations(d)) all.Add($"Bölüm {l}: {v}");
            }
            Assert.IsEmpty(all, string.Join("\n", all));
        }

        [Test] public void ObstacleCount_NeverDecreases()
        {
            int prev = 0;
            for (int l = 1; l <= 10; l++)
            {
                int n = TrackLayoutCheck.ObstacleCount(LevelCatalog.Get(1, l));
                Assert.GreaterOrEqual(n, prev, $"bölüm {l}");
                prev = n;
            }
        }

        [Test] public void LayoutCheck_DetectsEachRule()
        {
            const string S = PieceIds.Straight100, H = PieceIds.Straight50, Q = PieceIds.Straight25;
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(3, S, H)), TrackLayoutCheck.RuleLength));
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(3, H, S)), TrackLayoutCheck.RuleFirstPiece));
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(3, S, PieceIds.CornerR90_R60, Q)), TrackLayoutCheck.RuleLastStraight));
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(4, S, PieceIds.CornerR90_R60, H, PieceIds.Ramp, S)), TrackLayoutCheck.RuleRampRunUp));
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(4, S, PieceIds.Ramp, PieceIds.Bump, S)), TrackLayoutCheck.RuleRampRunOut));
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(3, S, PieceIds.Narrow3_60, Q, PieceIds.CornerR90_R60, S)), TrackLayoutCheck.RuleNarrowRunOut));
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(3, S, PieceIds.CornerR90_R60, PieceIds.Bump, S)), TrackLayoutCheck.RuleObstacleGap));
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(3, S, PieceIds.CornerR45_R60, Q, PieceIds.CornerR45_R60, S)), TrackLayoutCheck.RuleSameDirection));
            Assert.IsFalse(Has(TrackLayoutCheck.Violations(L(3, S, PieceIds.CornerR45_R60, Q, PieceIds.CornerL45_R60, S)), TrackLayoutCheck.RuleSameDirection));
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(1, S, PieceIds.Ramp, S)), TrackLayoutCheck.RuleDifficulty));
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(7, S, H)), TrackLayoutCheck.RuleDifficulty));
        }

        [Test] public void RampIntoCorner_NeedsLandingStraight()
        {
            // Rampanın ardından viraj bilinçli bir karardır (havada fren tutmaz: rampadan önce yavaşlanır); yalnızca iniş için 25 m düz gerekir.
            const string S = PieceIds.Straight100, Q = PieceIds.Straight25;
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(4, S, PieceIds.Ramp, PieceIds.CornerR90_R40, S)), TrackLayoutCheck.RuleRampRunOut));
            Assert.IsFalse(Has(TrackLayoutCheck.Violations(L(4, S, PieceIds.Ramp, Q, PieceIds.CornerR90_R40, S)), TrackLayoutCheck.RuleRampRunOut));
            Assert.IsTrue(Has(TrackLayoutCheck.Violations(L(4, S, PieceIds.Ramp, Q, PieceIds.CornerR90_R25, S)), TrackLayoutCheck.RuleRampRunOut));
            Assert.IsFalse(Has(TrackLayoutCheck.Violations(L(4, S, PieceIds.Ramp, PieceIds.Straight50, PieceIds.CornerR90_R25, S)), TrackLayoutCheck.RuleRampRunOut));
        }

        [Test] public void LayoutCheck_DetectsSelfIntersection()
        {
            var v = TrackLayoutCheck.Violations(L(3, PieceIds.Straight100, PieceIds.CornerR90_R40, PieceIds.CornerR90_R40,
                PieceIds.CornerR90_R40, PieceIds.CornerR90_R40, PieceIds.Straight100));
            Assert.IsTrue(Has(v, TrackLayoutCheck.RuleSelfIntersect), string.Join("\n", v));
        }
    }
}
