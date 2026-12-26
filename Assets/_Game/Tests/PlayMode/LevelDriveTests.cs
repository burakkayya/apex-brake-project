using System.Collections;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Game;
using ApexBrake.Racing;
using ApexBrake.Simulation;
using ApexBrake.Track;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>Faz 3 Görev 3: yeni parçalar, parça kütüphanesi ve 10 Çöl bölümünün kurulması ve sürülebilirliği.</summary>
    public sealed class LevelDriveTests
    {
        static readonly string[] NewPieces =
        {
            PieceIds.Straight25, PieceIds.CornerR45_R60, PieceIds.CornerL45_R60, PieceIds.CornerR45_R40, PieceIds.CornerL45_R40,
            PieceIds.CornerR180_R35, PieceIds.CornerL180_R35,
        };

        [UnityTest]
        public IEnumerator NewPieces_BuildAndAreContinuous()
        {
            using (var kit = new TestTrackKit())
            {
                foreach (var id in NewPieces)
                {
                    var b = kit.BuildLayout(new[] { PieceIds.Straight50, id, PieceIds.Straight50 });
                    var path = b.Path;
                    float shapeLen = PieceIds.Shape(id).Length;
                    Assert.AreEqual(100f + shapeLen, path.TotalLength, 1f, id + " uzunluk");

                    // yön sürekliliği ve tekdüze izdüşüm
                    Vector3 prevF = Flat(path.ForwardAt(0f));
                    float prevD = 0f;
                    for (float d = 0.5f; d < path.TotalLength - 0.5f; d += 0.5f)
                    {
                        Vector3 f = Flat(path.ForwardAt(d));
                        Assert.Less(Vector3.Angle(prevF, f), 1f, $"{id} yön sıçraması @ {d:0.0}");
                        prevF = f;
                        var pose = path.Project(path.PointAt(d, 0f) + Vector3.up * 0.5f, prevD);
                        Assert.AreEqual(d, pose.Distance, 0.3f, $"{id} izdüşüm @ {d:0.0}");
                        prevD = pose.Distance;
                        Assert.IsTrue(TestTrackKit.RayDown(path.PointAt(d, 0f), out var hit, TrackLayers.RoadMask), $"{id} yüzey yok @ {d:0.0}");
                    }

                    // dönüş açısı
                    var end = Flat(path.ForwardAt(path.TotalLength - 1f));
                    float signed = Vector3.SignedAngle(Vector3.forward, end, Vector3.up);
                    float expected = PieceIds.Shape(id).TurnDeg;
                    Assert.AreEqual(Mathf.DeltaAngle(0f, expected), Mathf.DeltaAngle(0f, signed), 1.5f, id + " dönüş");
                    Object.DestroyImmediate(b.gameObject);
                    yield return null;
                }
            }
        }

        [UnityTest]
        public IEnumerator EveryPiece_LengthMatchesShape()
        {
            using (var kit = new TestTrackKit())
            {
                foreach (var id in PieceIds.All)
                {
                    // TrackLayout ilk parçanın düz olmasını ister: düz + parça + düz
                    var b = kit.BuildLayout(new[] { PieceIds.Straight50, id, PieceIds.Straight50 });
                    Assert.AreEqual(PieceIds.Shape(id).Length, b.Path.TotalLength - 100f, 1f, id);
                    Object.DestroyImmediate(b.gameObject);
                    yield return null;
                }
            }
        }

        [UnityTest]
        public IEnumerator Corner180_ProjectionDoesNotJump()
        {
            using (var kit = new TestTrackKit())
            {
                var b = kit.BuildLayout(new[] { PieceIds.Straight50, PieceIds.CornerR180_R35, PieceIds.Straight50 });
                var path = b.Path;
                float hint = 0f;
                for (float d = 0f; d < path.TotalLength; d += 0.5f)
                {
                    foreach (float lat in new[] { -7f, 0f, 7f })
                    {
                        var pose = path.Project(path.PointAt(d, lat) + Vector3.up * 0.5f, hint);
                        Assert.AreEqual(d, pose.Distance, 0.5f, $"d {d:0.0} lat {lat}");
                        Assert.AreEqual(lat, pose.Lateral, 0.3f, $"d {d:0.0} lat {lat}");
                    }
                    hint = d;
                }
                yield return null;
            }
        }

#if UNITY_EDITOR
        [UnityTest]
        public IEnumerator PieceLibrary_ContainsEveryId()
        {
            var lib = UnityEditor.AssetDatabase.LoadAssetAtPath<PieceLibrary>("Assets/_Game/Data/Pieces/PieceLibrary.asset");
            Assert.IsNotNull(lib, "PieceLibrary.asset yok (Apex Brake/Graybox/Parçaları Üret)");
            foreach (var id in PieceIds.All)
            {
                var a = lib.Find(id);
                Assert.IsNotNull(a, id);
                Assert.IsNotNull(a.prefab, id + " prefab");
                var shape = PieceIds.Shape(id);
                if (shape.Kind == ShapeKind.Corner)
                {
                    Assert.AreEqual(Mathf.Abs(shape.TurnDeg), a.turnDegrees, 0.01f, id);
                    Assert.AreEqual(shape.Radius, a.radius, 0.01f, id);
                    Assert.AreEqual(System.Math.Sign(shape.TurnDeg), a.turnSign, id);
                }
                Assert.AreEqual(shape.LaneCount, a.laneCount, id);
            }
            yield return null;
        }
#endif

        [UnityTest, Timeout(240000)]
        public IEnumerator Level_BuildsAndLengthMatches([NUnit.Framework.Range(1, 10)] int level)
        {
            var def = LevelCatalog.Get(1, level);
            using (var kit = new TestTrackKit())
            {
                var b = kit.BuildLayout(def.Pieces);
                Assert.AreEqual(def.LengthMeters, b.Path.TotalLength, 1f);
                Assert.AreEqual(def.Pieces.Count, b.Layout.PieceCount);
                yield return null;
            }
        }

        /// <summary>Frene hiç basmayan sürücü pisti bitiremez: her bölümde bir virajda yoldan çıkar. Kural değil, tutunma sınırı.</summary>
        [UnityTest, Timeout(120000)]
        public IEnumerator WithoutBraking_NobodyFinishes([NUnit.Framework.Values(1, 5, 10)] int level)
        {
            using (var rig = new BotDriverTests.SoloRig(LevelCatalog.Get(1, level).Pieces.ToArray()))
            {
                var p = BotProfile.Master(); p.Courage = 50f; p.MistakeChance = p.HeroChance = 0f;
                var r = rig.Add(p, 7, 2); r.Motor.Apply(VehicleUpgrades.From(Cars.Class(1, 0).Factors));
                yield return rig.Race(90f);
                Debug.Log($"[LevelDrive] frensiz bölüm {level}: {(r.Finished ? "bitirdi" : r.Reason + " " + r.OutDistance.ToString("0") + " m")}");
                Assert.IsFalse(r.Finished, "frensiz bitirilebiliyor: viraj zor değil"); Assert.IsTrue(r.Out);
            }
        }

        /// <summary>
        /// Usta profilli bot tek başına, 2 tohumla, iki güçte: rakip seviyesi ve en üst yükseltme.
        /// Dünyanın ilk arabasıyla (vites kutusu ve huyu). Her güçte en az 1/2 bitirir; bitiş süresi 30–62 sn. Süreler test çıktısına yazılır.
        /// </summary>
        [UnityTest, Timeout(240000)]
        public IEnumerator Level_MasterDrivable([NUnit.Framework.Range(1, 10)] int level)
        {
            var table = new BalanceTable();
            var powers = new[]
            {
                ("rakip", Economy.RivalFactors(table, 1, level)),
                ("üst", Economy.FactorsForLevel(table, BalanceTable.MaxUpgradeLevel)),
            };
            using (var rig = new BotDriverTests.SoloRig(LevelCatalog.Get(1, level).Pieces.ToArray()))
            {
                var map = new List<(string power, BotDriverTests.Runner runner)>();
                int lane = 0;
                foreach (var (name, f) in powers)
                {
                    foreach (uint seed in new uint[] { 11, 23 })
                    {
                        var r = rig.Add(BotProfile.Master(), seed, lane++ % 5);
                        // Arabanın vites kutusu ve huyu (oyundaki gibi).
                        var cls = Cars.Class(1, 0);
                        r.Motor.SetGearbox(cls.Gearbox());
                        r.Motor.Apply(VehicleUpgrades.From(f * cls.Factors));
                        map.Add((name, r));
                    }
                }
                yield return rig.Race(90f);

                var lines = map.Select(m => $"bölüm {level} {m.power} seed {m.runner.Seed}: " +
                    (m.runner.Finished ? $"{m.runner.FinishTime:0.0} sn" : m.runner.Out ? $"OUT {m.runner.Reason} @ {m.runner.OutDistance:0} m" : "bitmedi")).ToList();
                foreach (var l in lines) TestContext.WriteLine(l);
                Debug.Log("[LevelDrive] " + string.Join(" | ", lines));

                foreach (var (name, _) in powers)
                {
                    var finished = map.Where(m => m.power == name && m.runner.Finished).ToList();
                    Assert.GreaterOrEqual(finished.Count, 1, $"{name} güçte hiç bitiren yok: {string.Join("; ", lines)}");
                    float best = finished.Min(m => m.runner.FinishTime) - BotDriverTests.SoloRig.StartDistance / 30f;
                    Assert.That(best, Is.InRange(30f, 62f), $"{name} güçte süre: {string.Join("; ", lines)}");
                }
            }
        }

        /// <summary>Dekor: nesneler yolun (banket dahil) clearance dışındadır, çarpıştırıcıları yoktur; aynı tohum aynı yerleşim.</summary>
        [UnityTest]
        public IEnumerator Decorator_KeepsPropsOffRoad_AndIsDeterministic()
        {
            using (var kit = new TestTrackKit())
            {
                var house = kit.Track(GameObject.CreatePrimitive(PrimitiveType.Cube));
                house.transform.localScale = new Vector3(8f, 6f, 8f);
                house.SetActive(false);
                var tree = kit.Track(GameObject.CreatePrimitive(PrimitiveType.Cylinder));
                tree.SetActive(false);

                var lib = kit.Library(LevelCatalog.Get(1, 7).Pieces);
                var go = kit.Track(new GameObject("DecoTrack"));
                var b = go.AddComponent<TrackBuilder>();
                var deco = go.AddComponent<TrackDecorator>();
                deco.nearProps = new[] { house }; deco.smallProps = new[] { tree }; deco.farProps = new[] { house };
                deco.seed = 3;
                b.BuildFromIds(LevelCatalog.Get(1, 7).Pieces, lib);
                int first = deco.PlacedCount;
                Assert.Greater(first, 50, "dekor yerleşmedi");

                var root = go.transform.Find("Decor");
                Assert.IsNotNull(root);
                Assert.IsEmpty(root.GetComponentsInChildren<Collider>(true), "dekorda çarpıştırıcı kaldı");
                float edge = TrackPieceGeometry.HalfWidth(5) + TrackPieceGeometry.ShoulderWidth;
                for (int i = 0; i < root.childCount; i++)
                {
                    var child = root.GetChild(i);
                    if (!child.gameObject.activeSelf) continue;
                    var rs = child.GetComponentsInChildren<Renderer>(true);
                    var bounds = rs[0].bounds;
                    foreach (var r in rs) bounds.Encapsulate(r.bounds);
                    var c = bounds.center;
                    float rad = Mathf.Sqrt(bounds.extents.x * bounds.extents.x + bounds.extents.z * bounds.extents.z);
                    for (float d = 0f; d <= b.Path.TotalLength; d += 1f)
                    {
                        var p = b.Path.PointAt(d, 0f);
                        float dist = new Vector2(p.x - c.x, p.z - c.z).magnitude;
                        Assert.GreaterOrEqual(dist - rad, edge + 1f, $"{child.name} yola çok yakın @ {d:0}");
                    }
                }

                b.BuildFromIds(LevelCatalog.Get(1, 7).Pieces, lib);
                Assert.AreEqual(first, deco.PlacedCount, "aynı tohum farklı yerleşim");
                yield return null;
            }
        }

        static Vector3 Flat(Vector3 v) { v.y = 0f; return v.normalized; }
    }
}
