using System.Collections;
using System.Linq;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Racing;
using ApexBrake.Simulation;
using ApexBrake.Track;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>
    /// Gerçek fizik drift: yardım, tork ya da sabit açı yok. Bot viraja farklı hızlarla (cesaret) girer; drift lastiklerin tutunma
    /// sınırından, ağırlık aktarımından ve arkaya ağırlıklı çekişten doğar, sürücü kontra direksiyonla tutar.
    /// </summary>
    public sealed class DriftTests
    {
        static readonly string[] R40 = { "Straight100", "Straight100", "Straight100", "CornerR90_R40", "Straight100", "Straight100" };

        struct Run { public bool finished, outOfRace, drifted; public float maxAngle, driftTime, time; public int rearSkid, frontSkid; }

        static IEnumerator Drive(float courage, System.Action<Run> done, bool withFx = false)
        {
            using (var rig = new BotDriverTests.SoloRig(R40))
            {
                var prof = BotProfile.Master(); prof.Courage = courage; prof.MistakeChance = 0f; prof.HeroChance = 0f;
                var r = rig.Add(prof, 7, 2);
                VehicleFx vfx = null; VehicleFxSet fx = null; GameObject smoke = null;
                if (withFx)
                {
                    fx = ScriptableObject.CreateInstance<VehicleFxSet>();
                    smoke = new GameObject("TestSmoke"); smoke.AddComponent<ParticleSystem>(); smoke.SetActive(false);
                    fx.smokePrefab = smoke;
                    fx.skidMaterial = new Material(Shader.Find("Universal Render Pipeline/Particles/Unlit"));
                    vfx = r.Motor.gameObject.AddComponent<VehicleFx>();
                    vfx.Bind(fx, true);
                }
                var res = new Run();
                var race = rig.Race(40f);
                while (race.MoveNext())
                {
                    yield return race.Current;
                    if (r.Done) continue;
                    res.maxAngle = Mathf.Max(res.maxAngle, Mathf.Abs(r.Motor.DriftAngle));
                    if (r.Motor.Drifting) { res.drifted = true; res.driftTime += 0.02f; }
                    if (vfx != null)
                    {
                        if (vfx.IsSkidding(2) || vfx.IsSkidding(3)) res.rearSkid++;
                        if (vfx.IsSkidding(0) || vfx.IsSkidding(1)) res.frontSkid++;
                    }
                }
                res.finished = r.Finished; res.outOfRace = r.Out; res.time = r.FinishTime;
                if (fx != null) { Object.DestroyImmediate(fx.skidMaterial); Object.DestroyImmediate(fx); Object.DestroyImmediate(smoke); }
                foreach (var t in Object.FindObjectsByType<TrailRenderer>(FindObjectsSortMode.None)) Object.DestroyImmediate(t.gameObject);
                done(res);
            }
        }

        [UnityTest, Timeout(120000)]
        public IEnumerator NoDrift_AtNormalLimit()
        {
            Run a = default;
            yield return Drive(1.0f, x => a = x);
            Debug.Log($"[Drift] cesaret 1,00: {a.maxAngle:0}° drift {a.driftTime:0.0}s bitti {a.finished}");
            Assert.IsTrue(a.finished);
            Assert.Less(a.maxAngle, 20f, "doğru frenleyen araç savrulmaz; çıkışta gazla kuyruğu biraz kayabilir");
            Assert.Less(a.driftTime, 1f, "virajı tutunarak döner");
        }

        [UnityTest, Timeout(120000)]
        public IEnumerator Drift_EmergesFromPhysics_WhenEnteringFast()
        {
            Run a = default, b = default;
            yield return Drive(1.25f, x => a = x);
            yield return Drive(1.0f, x => b = x);
            Debug.Log($"[Drift] cesaret 1,25: {a.maxAngle:0}° drift {a.driftTime:0.0}s bitti {a.finished} süre {a.time:0.0} (tutunarak {b.time:0.0})");
            Assert.IsTrue(a.drifted, "fazla hızla girişte araç kayar (drift algılanır: ≥ 10°)");
            Assert.GreaterOrEqual(a.maxAngle, 10f);
            Assert.IsTrue(a.finished, "kontra direksiyonla toparlanır");
            Assert.Greater(a.time, b.time * 0.97f, "geç fren biraz kazandırabilir (risk ödülü) ama kestirme değildir");
        }

        /// <summary>Viraja sabit hızla (fren yok) girilir: sürücü yalnız direksiyonla yolu izlemeye çalışır.</summary>
        static IEnumerator Corner(float entry, float radius, System.Action<bool, float> done)
        {
            using (var r = new CarTestRig())
            {
                r.BuildTrack(r.Kit.Straight(120f), r.Kit.Corner(radius, true), r.Kit.Straight(250f));
                var cfg = r.Kit.Track(ScriptableObject.CreateInstance<VehicleConfig>());
                r.SpawnCar(60f, 0f, entry, cfg);
                float cornerEnd = r.Track.Layout.SpanAt(1).End;
                float half = TrackPieceGeometry.HalfWidth(5) + TrackPieceGeometry.ShoulderWidth;
                bool onRoad = true; float maxAngle = 0f;
                yield return r.Run(12f, () => r.Driver.Distance > cornerEnd + 60f, () =>
                {
                    maxAngle = Mathf.Max(maxAngle, Mathf.Abs(r.Motor.DriftAngle));
                    if (Mathf.Abs(r.Pose.Lateral) > half + 0.5f) onRoad = false;
                });
                if (r.Driver.Distance <= cornerEnd) onRoad = false;
                done(onRoad, maxAngle);
            }
        }

        /// <summary>Sınır hızının çok üstünde (geniş virajda %45, dar virajda %20 fazla) girilen virajda araç savrulur ya da yoldan çıkar.</summary>
        [UnityTest, Timeout(120000)]
        public IEnumerator TooFast_LosesControl([Values(40f, 25f)] float radius)
        {
            bool onRoad = true; float angle = 0f;
            float k = radius >= 40f ? 1.45f : 1.2f;
            float entry = k * Mathf.Sqrt(BotDriver.ReferenceGrip * radius);
            yield return Corner(entry, radius, (o, a) => { onRoad = o; angle = a; });
            Debug.Log($"[Drift] R{radius:0} {entry * 3.6f:0} km/sa: yol {onRoad} {angle:0}°");
            Assert.IsTrue(!onRoad || angle > 75f, "çok hızlı girişte kontrol kaybedilir (yoldan çıkar ya da savrulur)");
        }

        [UnityTest, Timeout(120000)]
        public IEnumerator Drift_LeavesRearSkidMarks_Only()
        {
            Run a = default;
            yield return Drive(1.25f, x => a = x, withFx: true);
            Debug.Log($"[Drift] iz: drift {a.drifted} arka {a.rearSkid} ön {a.frontSkid}");
            Assert.IsTrue(a.drifted);
            Assert.Greater(a.rearSkid, 0, "driftte arka tekerler iz bırakır");
            Assert.AreEqual(0, a.frontSkid, "ön tekerler iz bırakmaz");
        }
    }
}
