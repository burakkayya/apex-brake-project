using System;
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
    /// <summary>Ölçüm (elle): araç fizik ayarı varyantlarında gerçek drift — bot fren yapar, farklı cesaretlerle viraja girer.</summary>
    public sealed class DriftPhysicsSurvey
    {
        static Action<VehicleConfig> V(float rear, float rwd, float steer = 34f, float asym = 0.88f) => c =>
        {
            c.sideAsymptoteValue = asym; c.sideAsymptoteSlip = 0.9f; c.rearSideStiffness = rear; c.rearDriveShare = rwd;
            c.maxSteerAngle = steer; c.steerRate = 200f;
        };

        static readonly (string name, Action<VehicleConfig> set)[] Variants =
        {
            ("taban", c => { }),
            ("r1.40 w.80", V(1.40f, 0.80f)),
            ("r1.38 w.80", V(1.38f, 0.80f)),
            ("r1.36 w.80", V(1.36f, 0.80f)),
            ("r1.38 w.90", V(1.38f, 0.90f)),
            ("r1.36 w.90", V(1.36f, 0.90f)),
            ("r1.34 w.85", V(1.34f, 0.85f)),
        };

        [UnityTest, Timeout(900000), Explicit("ölçüm")]
        public IEnumerator Survey([NUnit.Framework.Values(40, 25)] int radius)
        {
            var ids = new[] { "Straight100", "Straight100", "Straight100", radius == 40 ? "CornerR90_R40" : "CornerR90_R25", "Straight100", "Straight100" };
            var log = new System.Text.StringBuilder();
            foreach (var (name, set) in Variants)
            {
                log.Append($"{name,-14}");
                foreach (float courage in new[] { 1.0f, 1.12f, 1.25f, 1.4f })
                {
                    using (var rig = new BotDriverTests.SoloRig(ids))
                    {
                        var prof = BotProfile.Master(); prof.Courage = courage; prof.MistakeChance = 0f; prof.HeroChance = 0f;
                        var r = rig.Add(prof, 7, 2);
                        set(r.Motor.config);
                        r.Motor.ConfigureBody();
                        float maxA = 0f, drift = 0f;
                        var race = rig.Race(40f);
                        while (race.MoveNext())
                        {
                            yield return race.Current;
                            if (r.Done) continue;
                            maxA = Mathf.Max(maxA, Mathf.Abs(r.Motor.DriftAngle));
                            if (r.Motor.Drifting) drift += 0.02f;
                        }
                        log.Append($" | c{courage:0.00}: {(r.Finished ? r.FinishTime.ToString("0.0") : r.Out ? "OUT" : "-")} {maxA:0}° {drift:0.0}s");
                    }
                }
                log.AppendLine();
            }
            Debug.Log($"[DriftPhys] R{radius}\n{log}");
            Assert.Pass(log.ToString());
        }

        /// <summary>Sabit giriş hızıyla (fren yok, sürücü yalnız direksiyon) virajda yol/savrulma/çıkış hızı; eski ayar ile karşılaştırma.</summary>
        [UnityTest, Timeout(900000), Explicit("ölçüm")]
        public IEnumerator EntrySweep([NUnit.Framework.Values(40, 25)] int radius)
        {
            var log = new System.Text.StringBuilder();
            var configs = new (string, Action<VehicleConfig>)[]
            {
                ("yeni", c => { }),
                ("eski", c => { c.rearSideStiffness = 1.45f; c.rearDriveShare = 0.7f; c.sideAsymptoteSlip = 0.5f; c.sideAsymptoteValue = 0.75f; c.maxSteerAngle = 30f; c.steerRate = 150f; }),
            };
            float vRef = Mathf.Sqrt(BotDriver.ReferenceGrip * radius);
            foreach (var (name, set) in configs)
            {
                log.Append($"{name,-6}");
                foreach (float k in new[] { 1.0f, 1.1f, 1.2f, 1.3f, 1.45f })
                {
                    using (var r = new CarTestRig())
                    {
                        r.BuildTrack(r.Kit.Straight(120f), r.Kit.Corner(radius, true), r.Kit.Straight(250f));
                        var cfg = r.Kit.Track(ScriptableObject.CreateInstance<VehicleConfig>());
                        set(cfg);
                        r.SpawnCar(60f, 0f, vRef * k, cfg);
                        float cornerEnd = r.Track.Layout.SpanAt(1).End;
                        float half = TrackPieceGeometry.HalfWidth(5) + TrackPieceGeometry.ShoulderWidth;
                        bool onRoad = true; float maxA = 0f, exit = 0f;
                        yield return r.Run(12f, () => r.Driver.Distance > cornerEnd + 60f, () =>
                        {
                            maxA = Mathf.Max(maxA, Mathf.Abs(r.Motor.DriftAngle));
                            if (Mathf.Abs(r.Pose.Lateral) > half + 0.5f) onRoad = false;
                            if (r.Driver.Distance > cornerEnd && exit == 0f) exit = r.Speed;
                        });
                        if (r.Driver.Distance <= cornerEnd) onRoad = false;
                        log.Append($" | x{k:0.00} {vRef * k * 3.6f:0}km/s: {(onRoad ? "yol" : "ÇIKTI")} {maxA:0}° çıkış {exit * 3.6f:0}");
                    }
                }
                log.AppendLine();
            }
            Debug.Log("[EntrySweep] R" + radius + " | " + log);
        }

        /// <summary>Sözleşme taraması: R60 tam gaz yolda kalmalı, lastik yükseltmesi R40'ta yardım etmeli, bot fazla hızda drift etmeli.</summary>
        [UnityTest, Timeout(1800000), Explicit("ölçüm")]
        public IEnumerator ContractSweep()
        {
            Action<VehicleConfig> W(float rear, float rwd, float fb, float com) => c =>
            {
                V(rear, rwd)(c); c.frontBrakeShare = fb; c.centerOfMassHeight = com;
            };
            var variants = new (string, Action<VehicleConfig>)[]
            {
                ("r1.45 fb.65 w.80", W(1.45f, 0.8f, 0.65f, 0.30f)),
                ("r1.45 fb.65 w.90", W(1.45f, 0.9f, 0.65f, 0.30f)),
                ("r1.45 fb.60 w.85", W(1.45f, 0.85f, 0.60f, 0.30f)),
                ("r1.44 fb.65 w.80", W(1.44f, 0.8f, 0.65f, 0.30f)),
            };
            var log = new System.Text.StringBuilder();
            foreach (var (name, set) in variants)
            {
                log.Append($"{name,-17}");
                // R60 ve R40 tam gaz (400 m yaklaşım, azami hızda giriş)
                foreach (var (radius, tire) in new[] { (60f, 1f), (40f, 1f), (40f, 1.3f) })
                {
                    using (var r = new CarTestRig())
                    {
                        r.BuildTrack(r.Kit.Straight(400f), r.Kit.Corner(radius, true), r.Kit.Straight(200f));
                        var cfg = r.Kit.Track(ScriptableObject.CreateInstance<VehicleConfig>());
                        set(cfg);
                        r.Upgrades = new VehicleUpgrades { Engine = 1f, TopSpeed = 1f, Tire = tire };
                        r.SpawnCar(5f, 0f, 0f, cfg);
                        float cStart = r.Track.Layout.SpanAt(1).Start, cEnd = r.Track.Layout.SpanAt(1).End;
                        bool left = false; float dev = 0f, slip = 0f, at = 0f;
                        yield return r.Run(60f, () => left || r.Driver.Distance > cEnd + 180f, () =>
                        {
                            float d = r.Driver.Distance;
                            if (d >= cStart - 5f) { dev = Mathf.Max(dev, Mathf.Abs(r.Driver.Lateral - r.Driver.TargetLateral)); slip = Mathf.Max(slip, Mathf.Abs(r.Tel.SlipAngleDeg)); }
                            var p = r.Pose;
                            if (r.Tel.TouchesGround || Mathf.Abs(p.Lateral) > p.HalfWidth + TrackPieceGeometry.ShoulderWidth + 1f) { left = true; at = d - cStart; }
                        });
                        log.Append($" | R{radius:0} t{tire:0.0}: {(left ? "ÇIKTI@" + at.ToString("0") : "yol")} dev {dev:0.0} {slip:0}°");
                    }
                }
                foreach (var (corner, courage) in new[] { ("CornerR90_R40", 1.0f), ("CornerR90_R40", 1.18f), ("CornerR90_R40", 1.3f), ("CornerR90_R25", 1.0f), ("CornerR90_R25", 1.18f), ("CornerR90_R25", 1.3f) })
                {
                    var ids = new[] { "Straight100", "Straight100", "Straight100", corner, "Straight100", "Straight100" };
                    using (var rig = new BotDriverTests.SoloRig(ids))
                    {
                        var prof = BotProfile.Master(); prof.Courage = courage; prof.MistakeChance = 0f; prof.HeroChance = 0f;
                        var rr = rig.Add(prof, 7, 2);
                        set(rr.Motor.config); rr.Motor.ConfigureBody();
                        float maxA = 0f;
                        var race = rig.Race(40f);
                        while (race.MoveNext()) { yield return race.Current; if (!rr.Done) maxA = Mathf.Max(maxA, Mathf.Abs(rr.Motor.DriftAngle)); }
                        log.Append($" | {corner.Substring(9)} c{courage:0.00}: {(rr.Finished ? rr.FinishTime.ToString("0.0") : rr.Out ? "OUT" : "-")} {maxA:0}°");
                    }
                }
                log.AppendLine();
            }
            Debug.Log("[Contract] " + log);
        }
    }
}
