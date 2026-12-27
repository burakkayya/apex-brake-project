using System.Collections;
using System.Globalization;
using System.IO;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Racing;
using ApexBrake.Track;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>
    /// Virajda frenin bedeli: lastik aynı anda hem döndürüp hem durduramaz. Viraja hızlı girip içeride frene basan araba dışarı açılır,
    /// düzlükte frenleyen çizgisinde kalır. Kural yoktur; sonuç lastiğin tutunma payından gelir.
    /// </summary>
    public sealed class CornerBrakeTests
    {
        CarTestRig _rig;
        [TearDown] public void TearDown() { _rig?.Dispose(); _rig = null; }

        const float Radius = 40f;
        static readonly float Limit = Mathf.Sqrt(BotDriver.ReferenceGrip * Radius);          // çizgide kalınabilen hız (m/s)

        struct Pass { public bool Left; public float Wide, Slip, Exit, Energy, Time, Lat; }

        /// <summary>Viraja sınırın <paramref name="over"/> katı hızla gelir; fren ya virajdan önce ya da içinde, hız sınıra inene kadar.</summary>
        IEnumerator Drive(float over, bool inside, Pass[] result, VehicleConfig cfg = null, float radius = Radius)
        {
            _rig?.Dispose(); var r = _rig = new CarTestRig();
            float limit = Limit * Mathf.Sqrt(radius / Radius), v0 = limit * over;
            r.BuildTrack(r.Kit.Straight(150f), r.Kit.Corner(radius, true), r.Kit.Straight(150f));
            float a = r.Track.Layout.SpanAt(1).Start, b = r.Track.Layout.SpanAt(1).End;
            float need = (v0 * v0 - limit * limit) / (2f * 9.5f) + 4f;                       // düzlükte fren mesafesi
            r.SpawnCar(a - need - 22f, 0f, v0, cfg);
            var p = new Pass(); bool done = false; int n = 0;
            yield return r.Run(20f, () => p.Left || r.Driver.Distance > b + 70f, () =>
            {
                float d = r.Driver.Distance, from = inside ? a + 6f : a - need;
                if (!done && d < Mathf.Min(from, a) && r.Speed > v0) r.Motor.Body.linearVelocity *= v0 / r.Speed;       // test başlangıç koşulu: viraja tam bu hızla gelir
                bool brake = !done && d >= from;
                if (brake && r.Speed <= limit * 0.98f) { brake = false; done = true; p.Energy = r.Motor.Energy; }
                r.Motor.Brake = brake;
                if (_iz != null && d > from - 1f && d < from + 40f)
                {
                    string w = ""; foreach (int i in new[] { 0, 1, 2 }) { var c = r.Motor.Wheels[i]; c.GetGroundHit(out var h); w += $" | {N2(h.forwardSlip)} {N2(h.sidewaysSlip)} F{h.force:0} T{c.brakeTorque:0} w{c.rpm * 2f * Mathf.PI / 60f * c.radius:0.0} s{N2(c.sidewaysFriction.stiffness)} f{N2(c.forwardFriction.stiffness)}"; }
                    _iz.AppendLine($"{N(d - a)} v{N(r.Speed)} y{N(-r.Driver.Lateral)} dir{N(r.Motor.SteerAngle)} aY{N(r.Tel.LateralAccel)} aX{N(r.Tel.LongitudinalAccel)} b{N2(r.Motor.BrakePressure)}{w}");
                }
                if (brake && inside) { p.Lat += Mathf.Abs(r.Tel.LateralAccel); n++; }
                if (d > a) { p.Wide = Mathf.Max(p.Wide, -r.Driver.Lateral); p.Slip = Mathf.Max(p.Slip, Mathf.Abs(r.Tel.SlipAngleDeg)); }     // sağ viraj: dışarısı sol
                var pose = r.Pose; if (r.Tel.TouchesGround || Mathf.Abs(pose.Lateral) > pose.HalfWidth + TrackPieceGeometry.ShoulderWidth + 1f) p.Left = true;
                p.Time += 0.02f;
            });
            p.Exit = r.Speed * 3.6f; p.Lat = n > 0 ? p.Lat / n : 0f; result[0] = p;
        }

        static System.Text.StringBuilder _iz;
        static string N2(float v) => v.ToString("0.00", CultureInfo.InvariantCulture);
        static string N(float v) => v.ToString("0.0", CultureInfo.InvariantCulture);

        /// <summary>Teker havada frenle durur; yere inince fren hâlâ basılıysa ABS onu yeniden döndürmeli (yoksa enerji de direksiyon da olmaz).</summary>
        [UnityTest]
        public IEnumerator WheelsStoppedInAir_SpinAgainWhileBrakeIsHeld()
        {
            var r = _rig = new CarTestRig(); r.BuildTrack(r.Kit.Straight(400f)); r.SpawnCar(5f, 0f, 34f);      // doğduğunda tekerler durur: havada kilitlenmiş gibi
            r.Motor.Brake = true; string iz = ""; int n = 0;
            yield return r.Run(0.8f, null, () => { if (n++ % 5 == 0) { var c = r.Motor.Wheels[0]; c.GetGroundHit(out var h); iz += $"{N2(h.forwardSlip)}/{N(c.rpm)}/{N(c.brakeTorque)} "; } });
            for (int i = 0; i < 4; i++)
            {
                var c = r.Motor.Wheels[i]; float yuzey = Mathf.Abs(c.rpm) * 2f * Mathf.PI / 60f * c.radius;
                Assert.Greater(yuzey, r.Speed * 0.4f, $"teker {i} döner (araba {N(r.Speed)} m/s); ön sol kayma/devir/fren: {iz}");
            }
            Assert.Greater(r.Motor.Charge, 0.02f, "dönen teker enerji toplar");
        }

        [UnityTest]
        public IEnumerator BrakeInsideCorner_RunsWide_BrakeBeforeStaysOnLine()
        {
            var once = new Pass[1]; var ic = new Pass[1];
            yield return Drive(1.2f, false, once); yield return Drive(1.2f, true, ic);
            Debug.Log($"[CornerBrakeTests] x1,2 önce {once[0].Wide:F1} m / {once[0].Time:F1} sn, içeride {ic[0].Wide:F1} m / {ic[0].Time:F1} sn, kayma {ic[0].Slip:F0}");
            Assert.IsFalse(once[0].Left); Assert.Less(once[0].Wide, 0.7f, "düzlükte frenleyen çizgisinde kalır");
            Assert.IsFalse(ic[0].Left, "küçük hata yoldan atmaz"); Assert.Greater(ic[0].Wide, 1.5f, "virajda frenleyen dışarı açılır");
            Assert.Less(ic[0].Slip, 35f, "ön tekerler tutunmayı kaybeder: araba düz gider, savrulup dönmez");
        }

        [UnityTest]
        public IEnumerator BrakeInsideCorner_MuchTooFast_LeavesRoad_BrakeBeforeMakesIt()
        {
            var once = new Pass[1]; var ic = new Pass[1];
            yield return Drive(1.45f, false, once); yield return Drive(1.45f, true, ic);
            Assert.IsFalse(once[0].Left); Assert.IsTrue(ic[0].Left, "çok hızlı giren, içeride frenle kurtulamaz");
        }

        /// <summary>Düz yolda frenlerken kaydırmak (oyunun temel hareketi) ön tekerleri kilitlemez, araba çizgi değiştirir.</summary>
        [UnityTest]
        public IEnumerator SwipeWhileBrakingOnStraight_StillChangesLine()
        {
            var yan = new float[2]; float enCok = 0f, once = 0f, sonra = 0f;
            for (int k = 0; k < 2; k++)
            {
                _rig?.Dispose(); var r = _rig = new CarTestRig(); bool fren = k == 1;
                r.BuildTrack(r.Kit.Straight(400f)); r.SpawnCar(5f, 0f, 34f);
                yield return r.Run(0.8f);                                                  // tekerler hıza yetişsin
                float line = 0f, vel = 0f; if (fren) once = r.Speed;
                yield return r.Run(1.5f, null, () =>
                {
                    r.Motor.Brake = fren;
                    RaceManager.FollowLine(r.Driver, ref line, ref vel, 3.2f, RaceManager.PlayerShiftMax, RaceManager.PlayerShiftAccel, 0.02f);
                    if (fren) foreach (int i in new[] { 0, 1 }) if (r.Motor.Wheels[i].GetGroundHit(out var h)) enCok = Mathf.Max(enCok, -h.forwardSlip);
                });
                yan[k] = r.Driver.Lateral; if (fren) sonra = r.Speed;
            }
            Debug.Log($"[CornerBrakeTests] 1,5 sn kaydırma: frensiz {yan[0]:F1} m, frende {yan[1]:F1} m, ön kayma {enCok:F2}, {once * 3.6f:F0} -> {sonra * 3.6f:F0} km/sa");
            Assert.Greater(yan[1], 0.75f * yan[0]); Assert.Less(enCok, 0.7f, "ön tekerler kilitlenmez");
        }

        [UnityTest]
        public IEnumerator BrakeInsideCorner_StoresLessEnergy()
        {
            var once = new Pass[1]; var ic = new Pass[1];
            yield return Drive(1.3f, false, once); yield return Drive(1.3f, true, ic);
            Debug.Log($"[CornerBrakeTests] x1,3 enerji önce {once[0].Energy / 1000f:F0} kJ, içeride {ic[0].Energy / 1000f:F0} kJ");
            Assert.Less(ic[0].Energy, 0.6f * once[0].Energy, "kilitlenen teker dönmez, fren enerji toplayamaz");
        }

        /// <summary>Ölçüm: yalnız Logs/viraj_freni_ayar.txt varsa çalışır (satırları "ad alan=değer …"); sonuç Logs/viraj_freni.txt.</summary>
        [UnityTest, Timeout(600000)]
        public IEnumerator Survey()
        {
            string dir = Path.Combine(Application.dataPath, "../Logs"), ayar = Path.Combine(dir, "viraj_freni_ayar.txt"), yol = Path.Combine(dir, "viraj_freni.txt");
            if (!File.Exists(ayar)) Assert.Ignore("ayar dosyası yok");
            File.WriteAllText(yol, "");
            foreach (var line in File.ReadAllLines(ayar))
            {
                if (line.Trim().Length == 0) continue;
                foreach (bool inside in new[] { false, true })
                    foreach (float over in new[] { 1.1f, 1.2f, 1.3f, 1.45f })
                    {
                        var cfg = ScriptableObject.CreateInstance<VehicleConfig>();
                        foreach (var kv in line.Split(' ')) { int e = kv.IndexOf('='); if (e < 0) continue; var f = typeof(VehicleConfig).GetField(kv.Substring(0, e)); f.SetValue(cfg, System.Convert.ChangeType(kv.Substring(e + 1), f.FieldType, CultureInfo.InvariantCulture)); }
                        _iz = line.StartsWith("iz") && over == 1.3f ? new System.Text.StringBuilder() : null;
                        var res = new Pass[1]; yield return Drive(over, inside, res, cfg); var p = res[0];
                        if (_iz != null) { File.WriteAllText(Path.Combine(dir, $"viraj_iz_{(inside ? "ic" : "on")}.txt"), _iz.ToString()); _iz = null; }
                        File.AppendAllText(yol, $"{line.Split(' ')[0],-12} {(inside ? "iceride" : "once   ")} x{over:0.00} {(p.Left ? "CIKTI" : "yolda")} acilma {N(p.Wide)} kayma {N(p.Slip)} yanal {N(p.Lat)} cikis {N(p.Exit)} enerji {N(p.Energy / 1000f)} sure {N(p.Time)}\n");
                        Object.Destroy(cfg);
                    }
            }
        }
    }
}
