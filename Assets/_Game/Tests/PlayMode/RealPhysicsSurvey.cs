using System;
using System.Collections;
using System.Text;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>
    /// Ölçüm (elle): gerçek dünya tutunmasına geçiş. Varyant başına kalkış, fren, viraj sınırı (gaz açık, oyundaki gibi),
    /// rampa + viraj ve tümsek davranışı.
    /// </summary>
    public sealed class RealPhysicsSurvey
    {
        static Action<VehicleConfig> Real(float g, float front, float rear, float fwd, float brake, float down, float engine) => c =>
        {
            c.gravityMultiplier = g; c.frontSideStiffness = front; c.rearSideStiffness = rear; c.fwdStiffness = fwd;
            c.brakeForce = brake; c.downforceCoefficient = down; c.engineForce = engine;
        };

        static Action<VehicleConfig> G1(float rwd, bool tcs, bool esc, float engine, float front = 1.20f, float rear = 1.16f, float escGrip = 10f, float margin = 0.92f) => c =>
        {
            Real(1f, front, rear, 1.25f, 14000f, 1f, engine)(c); c.rearDriveShare = rwd; c.tractionControl = tcs; c.stabilityControl = esc; c.escGrip = escGrip; c.escMargin = margin;
        };

        static readonly (string name, Action<VehicleConfig> set)[] Variants =
        {
            ("J f1.2 r1.32 e6.5k w.8 esc9.5", G1(0.8f, true, true, 6500f, 1.20f, 1.32f, 9.5f, 0.9f)),
            ("K f1.25 r1.4 e7k w.75 esc10.5", G1(0.75f, true, true, 7000f, 1.25f, 1.40f, 10.5f, 0.9f)),
            ("L f1.3 r1.3 e7k w.75 esc10", G1(0.75f, true, true, 7000f, 1.30f, 1.30f, 10f, 0.9f)),
            ("M f1.15 r1.35 e7k w.7 esc9.5", G1(0.7f, true, true, 7000f, 1.15f, 1.35f, 9.5f, 0.9f)),
        };

        static bool OffRoad(CarTestRig r)
        {
            var p = r.Pose;
            return r.Tel.TouchesGround || Mathf.Abs(p.Lateral) > p.HalfWidth + TrackPieceGeometry.ShoulderWidth + 1f;
        }

        static VehicleConfig Cfg(CarTestRig r, Action<VehicleConfig> set)
        {
            var c = r.Kit.Track(ScriptableObject.CreateInstance<VehicleConfig>());
            set(c);
            return c;
        }

        /// <summary>Tanı: tek virajda zaman serisi (direksiyon, kayma, TCS, sapma); sürücü bakış mesafesi ve motor gücü karşılaştırması.</summary>
        [UnityTest, Timeout(1800000), Explicit("ölçüm")]
        public IEnumerator Diag()
        {
            var log = new StringBuilder();
            var cases = new (string, Action<VehicleConfig>, float look, float minLook, float v, float radius)[]
            {
                ("J 64", G1(0.8f, true, true, 6500f, 1.20f, 1.32f, 9.5f, 0.9f), 0.35f, 6f, 17.8f, 40f),
                ("J 78", G1(0.8f, true, true, 6500f, 1.20f, 1.32f, 9.5f, 0.9f), 0.35f, 6f, 21.7f, 40f),
                ("K 78", G1(0.75f, true, true, 7000f, 1.25f, 1.40f, 10.5f, 0.9f), 0.35f, 6f, 21.7f, 40f),
                ("K R25 54", G1(0.75f, true, true, 7000f, 1.25f, 1.40f, 10.5f, 0.9f), 0.35f, 6f, 15f, 25f),
            };
            foreach (var (name, set, look, minLook, v, radius) in cases)
            {
                using (var r = new CarTestRig())
                {
                    r.BuildTrack(r.Kit.Straight(60f), r.Kit.Corner(radius, true), r.Kit.Straight(200f));
                    r.SpawnCar(45f, 0f, v, Cfg(r, set));
                    r.Driver.lookAheadTime = look; r.Driver.minLookAhead = minLook;
                    float cEnd = r.Track.Layout.SpanAt(1).End, t = 0f, next = 0f;
                    bool off = false;
                    log.Append($"\n== {name} R{radius} {v * 3.6f:0} km/sa\n t   v    dir   kayma  önY   arkaY  arkaİ  tcs  sapma\n");
                    yield return r.Run(10f, () => off || r.Driver.Distance > cEnd + 30f, () =>
                    {
                        t += 0.02f;
                        off |= OffRoad(r);
                        if (t < next) return;
                        next += 0.1f;
                        float fs = 0f, rs = 0f, rf = 0f;
                        for (int i = 0; i < 4; i++)
                        {
                            if (!r.Motor.Wheels[i].GetGroundHit(out var h)) continue;
                            if (i < 2) fs = Mathf.Max(fs, Mathf.Abs(h.sidewaysSlip));
                            else { rs = Mathf.Max(rs, Mathf.Abs(h.sidewaysSlip)); rf = Mathf.Max(rf, -h.forwardSlip); }
                        }
                        log.Append($"{t,4:0.0} {r.Speed * 3.6f,4:0} {r.Motor.SteerAngle,5:0.0} {r.Motor.DriftAngle,6:0.0} {fs,5:0.00} {rs,6:0.00} {rf,6:0.00} {r.Motor.TcsFactor,4:0.00} {r.Driver.Lateral - r.Driver.TargetLateral,6:0.0}\n");
                    });
                    log.Append(off ? "→ ÇIKTI\n" : "→ yol\n");
                }
            }
            try { System.IO.File.WriteAllText(System.IO.Path.Combine(Application.dataPath, "../Logs/real-physics-diag.log"), log.ToString()); } catch { }
            Assert.Pass();
        }

        [UnityTest, Timeout(1800000), Explicit("ölçüm")]
        public IEnumerator Survey()
        {
            var log = new StringBuilder();
            foreach (var (name, set) in Variants)
            {
                log.Append($"\n== {name}\n");
                // Kalkış: 0-100, 400 m'deki hız, 1000 m'deki hız
                using (var r = new CarTestRig())
                {
                    r.BuildTrack(r.Kit.Straight(1200f));
                    r.SpawnCar(5f, 0f, 0f, Cfg(r, set));
                    float t = 0f, t100 = -1f, v400 = 0f, v1000 = 0f, spin = 0f;
                    yield return r.Run(60f, () => r.Driver.Distance > 1000f, () =>
                    {
                        t += 0.02f;
                        if (t100 < 0f && r.Speed >= 100f / 3.6f) t100 = t;
                        if (r.Driver.Distance < 400f) v400 = r.Speed;
                        v1000 = r.Speed;
                        if (r.Driver.Distance < 60f) spin = Mathf.Max(spin, r.Tel.IsSliding ? 1f : 0f);
                    });
                    log.Append($"kalkış: 0-100 {t100:0.00} sn | 400 m {v400 * 3.6f:0} km/sa | 1000 m {v1000 * 3.6f:0} km/sa\n");
                }
                // Fren: 40 m/s'den durma
                using (var r = new CarTestRig())
                {
                    r.BuildTrack(r.Kit.Straight(600f));
                    r.SpawnCar(20f, 0f, 40f, Cfg(r, set));
                    yield return r.Run(1f);
                    float v0 = r.Speed, d0 = r.Driver.Distance, t = 0f;
                    r.Motor.Brake = true;
                    yield return r.Run(10f, () => r.Speed < 0.5f, () => t += 0.02f);
                    log.Append($"fren: {v0 * 3.6f:0} km/sa → 0: {t:0.00} sn, {r.Driver.Distance - d0:0} m, ort. {v0 / Mathf.Max(t, 0.01f):0.0} m/s²\n");
                }
                // Viraj sınırı: gaz açık, fren yok, sabit giriş hızı (oyundaki gibi viraj içinde fren bırakılmış)
                foreach (float radius in new[] { 25f, 40f, 60f })
                {
                    log.Append($"R{radius:0}:");
                    foreach (float a in new[] { 7f, 8f, 9f, 10f, 11f, 12f, 13f, 15f, 18f })
                    {
                        float v = Mathf.Sqrt(a * radius);
                        using (var r = new CarTestRig())
                        {
                            r.BuildTrack(r.Kit.Straight(60f), r.Kit.Corner(radius, true), r.Kit.Straight(200f));
                            r.SpawnCar(45f, 0f, v, Cfg(r, set));
                            float cEnd = r.Track.Layout.SpanAt(1).End;
                            bool off = false; float slip = 0f, dev = 0f;
                            yield return r.Run(15f, () => off || r.Driver.Distance > cEnd + 60f, () =>
                            {
                                off |= OffRoad(r);
                                slip = Mathf.Max(slip, Mathf.Abs(r.Motor.DriftAngle));
                                dev = Mathf.Max(dev, Mathf.Abs(r.Driver.Lateral - r.Driver.TargetLateral));
                            });
                            log.Append($" | {v * 3.6f:0}({a:0}): {(off ? "ÇIKTI" : "yol")} {slip:0}° {dev:0.0}m");
                        }
                    }
                    log.Append('\n');
                }
                // Rampa → düz: iniş
                log.Append("rampa+düz:");
                foreach (float target in new[] { 12f, 15f, 18f, 24f, 30f, 40f })
                {
                    using (var r = new CarTestRig())
                    {
                        r.BuildTrack(r.Kit.Straight(80f), r.Kit.Ramp(), r.Kit.Straight(150f));
                        r.SpawnCar(30f, 0f, target, Cfg(r, set));
                        float rs = r.Track.Layout.SpanAt(1).Start, takeoff = rs + TrackPieceGeometry.RampTakeoffArc;
                        bool off = false, inAir = false; float tv = 0f, air = 0f, landAt = -1f;
                        yield return r.Run(20f, () => off || r.Driver.Distance > rs + 150f, () =>
                        {
                            float d = r.Driver.Distance;
                            if (d < takeoff) { r.Motor.Brake = r.Speed > target; tv = r.Speed; }
                            else r.Motor.Brake = false;
                            if (r.Tel.GroundedWheels == 0 && d > rs) { inAir = true; air += 0.02f; }
                            else if (inAir && landAt < 0f) landAt = d - takeoff;
                            off |= OffRoad(r);
                        });
                        log.Append($" | {tv * 3.6f:0}: {(off ? "ÇIKTI" : "yol")} uçuş {air:0.00}s iniş {landAt:0}m dik {r.Tel.UpDot:0.00}");
                    }
                }
                log.Append('\n');
                // Rampa → 15 m → R40 viraj: kalkış hızı fren ile tutulur
                log.Append("rampa+R40:");
                foreach (float target in new[] { 12f, 15f, 18f, 21f, 24f, 28f, 34f })
                {
                    using (var r = new CarTestRig())
                    {
                        r.BuildTrack(r.Kit.Straight(80f), r.Kit.Ramp(), r.Kit.Straight(15f), r.Kit.Corner(40f, true), r.Kit.Straight(120f));
                        r.SpawnCar(30f, 0f, target, Cfg(r, set));
                        float rs = r.Track.Layout.SpanAt(1).Start, takeoff = rs + TrackPieceGeometry.RampTakeoffArc;
                        float cEnd = r.Track.Layout.SpanAt(3).End;
                        bool off = false, inAir = false; float tv = 0f, air = 0f, landAt = -1f;
                        yield return r.Run(20f, () => off || r.Driver.Distance > cEnd + 40f, () =>
                        {
                            float d = r.Driver.Distance;
                            if (d < takeoff) { r.Motor.Brake = r.Speed > target; tv = r.Speed; }
                            else r.Motor.Brake = false;
                            if (r.Tel.GroundedWheels == 0 && d > rs) { inAir = true; air += 0.02f; }
                            else if (inAir && landAt < 0f) landAt = d - takeoff;
                            off |= OffRoad(r);
                        });
                        log.Append($" | {tv * 3.6f:0}: {(off ? "ÇIKTI" : "yol")} uçuş {air:0.00}s iniş {landAt:0}m");
                    }
                }
                log.Append('\n');
                // Tümsek (mevcut geometri)
                log.Append("tümsek:");
                foreach (float v in new[] { 15f, 20f, 25f, 30f, 40f })
                {
                    using (var r = new CarTestRig())
                    {
                        r.BuildTrack(r.Kit.Straight(60f), r.Kit.Bump(), r.Kit.Straight(150f));
                        r.SpawnCar(30f, 0f, v, Cfg(r, set));
                        bool off = false; float air = 0f, cur = 0f;
                        yield return r.Run(10f, () => off || r.Driver.Distance > 160f, () =>
                        {
                            r.Motor.Brake = r.Speed > v;
                            cur = r.Tel.GroundedWheels == 0 ? cur + 0.02f : 0f;
                            air = Mathf.Max(air, cur);
                            off |= OffRoad(r);
                        });
                        log.Append($" | {v * 3.6f:0}: {(off ? "ÇIKTI" : "yol")} hava {air:0.00}s");
                    }
                }
                log.Append('\n');
            }
            Debug.Log("[RealPhysics]" + log);
            try { System.IO.File.WriteAllText(System.IO.Path.Combine(Application.dataPath, "../Logs/real-physics.log"), log.ToString()); } catch { }
            Assert.Pass(log.ToString());
        }
    }
}
