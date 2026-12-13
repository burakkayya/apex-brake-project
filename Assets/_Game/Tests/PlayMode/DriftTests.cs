using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>Drift: hızlı girilen virajda kendiliğinden başlar, kontrollü tutulur, yardımsız kaymaya göre daha hızlı çıkarır.</summary>
    public sealed class DriftTests
    {
        CarTestRig _rig;
        [TearDown] public void TearDown() { _rig?.Dispose(); _rig = null; }

        struct Run { public bool drifted, onRoad; public float maxVisual, exitSpeed, driftTime, maxPhysical; public Vector3 exitPos; }

        IEnumerator Corner(bool drift, float entry, float radius, System.Action<Run> done)
        {
            var r = _rig = new CarTestRig();
            r.BuildTrack(r.Kit.Straight(120f), r.Kit.Corner(radius, true), r.Kit.Straight(250f));
            var cfg = r.Kit.Track(ScriptableObject.CreateInstance<VehicleConfig>());
            cfg.driftEnabled = drift;
            r.SpawnCar(60f, 0f, entry, cfg);
            float cornerEnd = r.Track.Layout.SpanAt(1).End;
            var res = new Run { onRoad = true };
            float half = TrackPieceGeometry.HalfWidth(5) + TrackPieceGeometry.ShoulderWidth;
            yield return r.Run(12f, () => r.Driver.Distance > cornerEnd + 60f, () =>
            {
                var m = r.Motor;
                if (m.Drifting) { res.drifted = true; res.driftTime += 0.02f; }
                res.maxVisual = Mathf.Max(res.maxVisual, Mathf.Abs(m.VisualDriftAngle));
                res.maxPhysical = Mathf.Max(res.maxPhysical, Mathf.Abs(m.DriftAngle));
                if (Mathf.Abs(r.Pose.Lateral) > half + 0.5f) res.onRoad = false;
                if (r.Driver.Distance > cornerEnd && res.exitSpeed == 0f) { res.exitSpeed = r.Speed; res.exitPos = r.Motor.Body.position; }
            });
            if (r.Driver.Distance <= cornerEnd) res.onRoad = false;
            done(res);
            r.Dispose(); _rig = null;
        }

        /// <summary>Hızlı virajda (talep lastik kapasitesinin %72'sinden fazla) drift görünümü: gövde belirgin açıyla döner.</summary>
        [UnityTest]
        public IEnumerator Drift_ShowsBigBodyAngle_InFastCorner()
        {
            Run a = default;
            yield return Corner(true, 25f, 60f, x => a = x);
            Debug.Log($"[Drift] R60 90 km/sa: drift {a.drifted} {a.driftTime:0.0}s görsel {a.maxVisual:0}° fiziksel {a.maxPhysical:0}° yol {a.onRoad}");
            Assert.IsTrue(a.drifted, "drift başladı");
            Assert.GreaterOrEqual(a.maxVisual + a.maxPhysical, 15f, "gövde belirgin açıyla döndü");
            Assert.IsTrue(a.onRoad);
        }

        /// <summary>Drift yalnızca görünüştür: aynı virajda drift açık/kapalı fizik birebir aynı (oyun kolaylaşmaz, zorlaşmaz).</summary>
        [UnityTest]
        public IEnumerator Drift_DoesNotChangePhysics()
        {
            Run a = default, b = default;
            yield return Corner(true, 28f, 40f, x => a = x);
            yield return Corner(false, 28f, 40f, x => b = x);
            Debug.Log($"[Drift] fizik: drift {a.exitSpeed * 3.6f:0.0} km/sa yol {a.onRoad} / kapalı {b.exitSpeed * 3.6f:0.0} km/sa yol {b.onRoad}");
            Assert.AreEqual(b.exitSpeed, a.exitSpeed, 0.05f, "çıkış hızı aynı");
            Assert.AreEqual(b.onRoad, a.onRoad);
            Assert.Less(Vector3.Distance(a.exitPos, b.exitPos), 0.1f, "aynı yörünge");
        }

        /// <summary>Çok hızlı girilen virajda araç fizikle kontrolü kaybeder (drift kurtarmaz).</summary>
        [UnityTest]
        public IEnumerator TooFast_LosesControl_Physically()
        {
            Run a = default;
            yield return Corner(true, 34f, 40f, x => a = x);
            Debug.Log($"[Drift] R40 122 km/sa: yol {a.onRoad} fiziksel {a.maxPhysical:0}°");
            Assert.IsTrue(!a.onRoad || a.maxPhysical > 60f, "yoldan çıktı ya da savruldu");
        }

        [UnityTest]
        public IEnumerator Drift_LeavesRearSkidMarks_Only()
        {
            var r = _rig = new CarTestRig();
            r.BuildTrack(r.Kit.Straight(120f), r.Kit.Corner(40f, true), r.Kit.Straight(250f));
            r.SpawnCar(60f, 0f, 28f);
            var fx = r.Kit.Track(ScriptableObject.CreateInstance<VehicleFxSet>());
            var smoke = r.Kit.Track(new GameObject("TestSmoke"));
            smoke.AddComponent<ParticleSystem>();
            smoke.SetActive(false);
            fx.smokePrefab = smoke;
            fx.skidMaterial = new Material(Shader.Find("Universal Render Pipeline/Particles/Unlit"));
            var vfx = r.Motor.gameObject.AddComponent<VehicleFx>();
            vfx.Bind(fx, true);
            bool rear = false, front = false, drifted = false; int maxSeg = 0;
            float cornerEnd = r.Track.Layout.SpanAt(1).End;
            yield return r.Run(10f, () => r.Driver.Distance > cornerEnd + 30f, () =>
            {
                drifted |= r.Motor.Drifting;
                rear |= vfx.IsSkidding(2) || vfx.IsSkidding(3);
                front |= vfx.IsSkidding(0) || vfx.IsSkidding(1);
                maxSeg = Mathf.Max(maxSeg, vfx.ActiveSegments);
            });
            Object.DestroyImmediate(fx.skidMaterial);
            foreach (var t in Object.FindObjectsByType<TrailRenderer>(FindObjectsSortMode.None)) Object.DestroyImmediate(t.gameObject);
            Debug.Log($"[Drift] iz: drift {drifted} arka {rear} ön {front} parça {maxSeg}");
            Assert.IsTrue(drifted);
            Assert.IsTrue(rear, "driftte arka tekerler iz bırakır");
            Assert.IsFalse(front, "ön tekerler iz bırakmaz");
            Assert.LessOrEqual(maxSeg, 6, "kesintisiz iz (titreyen kısa parçalar yok)");
        }

        [UnityTest]
        public IEnumerator NoDrift_InSlowCorner()
        {
            Run a = default;
            yield return Corner(true, 15f, 150f, x => a = x);
            Assert.IsFalse(a.drifted, "geniş/yavaş virajda drift yok");
        }

        [UnityTest, Timeout(170000), Explicit("ölçüm: elle çalıştırılır")]
        public IEnumerator Drift_Survey()
        {
            var log = new System.Text.StringBuilder();
            foreach (float radius in new[] { 25f, 40f, 60f })
                foreach (float v in new[] { 22f, 25f, 28f, 31f, 34f })
                {
                    Run a = default, b = default;
                    yield return Corner(true, v, radius, x => a = x);
                    yield return Corner(false, v, radius, x => b = x);
                    log.AppendLine($"R{radius} {v * 3.6f:0} km/sa | drift: {a.drifted} {a.driftTime:0.0}s görsel {a.maxVisual:0}° fiziksel {a.maxPhysical:0}° yol {a.onRoad} çıkış {a.exitSpeed * 3.6f:0} | kapalı: yol {b.onRoad} çıkış {b.exitSpeed * 3.6f:0}");
                }
            Debug.Log("[DriftSurvey]\n" + log);
            Assert.Pass(log.ToString());
        }
    }
}
