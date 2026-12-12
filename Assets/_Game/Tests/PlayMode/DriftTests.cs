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

        struct Run { public bool drifted, onRoad; public float maxAngle, exitSpeed, driftTime; }

        IEnumerator Corner(bool assist, float entry, float radius, System.Action<Run> done)
        {
            var r = _rig = new CarTestRig();
            r.BuildTrack(r.Kit.Straight(120f), r.Kit.Corner(radius, true), r.Kit.Straight(250f));
            var cfg = r.Kit.Track(ScriptableObject.CreateInstance<VehicleConfig>());
            cfg.driftEnabled = assist;
            r.SpawnCar(60f, 0f, entry, cfg);
            float cornerEnd = r.Track.Layout.SpanAt(1).End;
            var res = new Run { onRoad = true };
            float half = TrackPieceGeometry.HalfWidth(5) + TrackPieceGeometry.ShoulderWidth;
            yield return r.Run(12f, () => r.Driver.Distance > cornerEnd + 60f, () =>
            {
                var m = r.Motor;
                if (m.Drifting) { res.drifted = true; res.driftTime += 0.02f; }
                res.maxAngle = Mathf.Max(res.maxAngle, Mathf.Abs(m.DriftAngle));
                if (Mathf.Abs(r.Pose.Lateral) > half + 0.5f) res.onRoad = false;
                if (r.Driver.Distance > cornerEnd && res.exitSpeed == 0f) res.exitSpeed = r.Speed;
            });
            if (r.Driver.Distance <= cornerEnd) res.onRoad = false;
            done(res);
            r.Dispose(); _rig = null;
        }

        [UnityTest]
        public IEnumerator Drift_StartsByItself_AndStaysOnRoad_InFastTightCorner()
        {
            Run a = default;
            yield return Corner(true, 28f, 40f, x => a = x);
            Debug.Log($"[Drift] R40 101 km/sa: {a.drifted} {a.driftTime:0.0}s max {a.maxAngle:0}° yol {a.onRoad} çıkış {a.exitSpeed * 3.6f:0}");
            Assert.IsTrue(a.drifted, "drift kendiliğinden başladı");
            Assert.IsTrue(a.onRoad, "yolda kaldı");
            Assert.Greater(a.driftTime, 0.3f);
        }

        [UnityTest]
        public IEnumerator Drift_ExitsFaster_ThanUnassistedSlide()
        {
            Run a = default, b = default;
            yield return Corner(true, 24f, 40f, x => a = x);
            yield return Corner(false, 24f, 40f, x => b = x);
            Debug.Log($"[Drift] R40 86 km/sa çıkış: drift {a.exitSpeed * 3.6f:0} / yardımsız {b.exitSpeed * 3.6f:0}");
            Assert.IsTrue(a.drifted);
            Assert.Greater(a.exitSpeed, b.exitSpeed + 1f, "ustaca drift virajdan daha hızlı çıkarır");
        }

        [UnityTest]
        public IEnumerator Drift_TooFast_LosesControl()
        {
            Run a = default;
            yield return Corner(true, 36f, 40f, x => a = x);
            Debug.Log($"[Drift] R40 130 km/sa: max {a.maxAngle:0}° yol {a.onRoad}");
            Assert.Greater(a.maxAngle, 38f, "çok hızlı girişte drift sınırı aşılır (risk)");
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
        public IEnumerator NoDrift_InGentleCorner()
        {
            Run a = default;
            yield return Corner(true, 28f, 60f, x => a = x);
            Assert.IsFalse(a.drifted, "geniş virajda kayma yok, drift yok");
        }

        [UnityTest, Timeout(170000), Explicit("ölçüm: elle çalıştırılır")]
        public IEnumerator Drift_Survey()
        {
            var log = new System.Text.StringBuilder();
            foreach (float radius in new[] { 40f, 60f })
                foreach (float v in new[] { 24f, 28f, 32f, 36f })
                {
                    Run a = default, b = default;
                    yield return Corner(true, v, radius, x => a = x);
                    yield return Corner(false, v, radius, x => b = x);
                    log.AppendLine($"R{radius} {v * 3.6f:0} km/sa | drift: {a.drifted} {a.driftTime:0.0}s max {a.maxAngle:0}° yol {a.onRoad} çıkış {a.exitSpeed * 3.6f:0} | yardımsız: max {b.maxAngle:0}° yol {b.onRoad} çıkış {b.exitSpeed * 3.6f:0}");
                }
            Debug.Log("[DriftSurvey]\n" + log);
            Assert.Pass(log.ToString());
        }
    }
}
