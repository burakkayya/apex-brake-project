using System.Collections;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Game;
using ApexBrake.Racing;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>Sürüş hissi: rampada burun dalışı, vites kutusu, lastik izi ve dumanı.</summary>
    public sealed class VehicleFeelTests
    {
        CarTestRig _rig;
        readonly List<Object> _owned = new List<Object>();

        [TearDown]
        public void TearDown()
        {
            _rig?.Dispose(); _rig = null;
            foreach (var o in _owned) if (o != null) Object.DestroyImmediate(o);
            _owned.Clear();
            foreach (var t in Object.FindObjectsByType<TrailRenderer>(FindObjectsSortMode.None)) Object.DestroyImmediate(t.gameObject);
        }

        CarTestRig Rig() => _rig = new CarTestRig();

        static float NoseDownDeg(Transform t) => -Mathf.Asin(Mathf.Clamp(t.forward.y, -1f, 1f)) * Mathf.Rad2Deg;

        [UnityTest]
        public IEnumerator Ramp_InAir_NoseDoesNotDive()
        {
            var r = Rig();
            r.BuildTrack(r.Kit.Straight(150f), r.Kit.Ramp(), r.Kit.Straight(150f));
            r.SpawnCar(5f, 0f);
            float rampStart = r.Track.Layout.SpanAt(1).Start;
            float maxDown = -90f, airTime = 0f;
            yield return r.Run(25f, () => r.Driver.Distance > r.Track.Path.TotalLength - 15f, () =>
            {
                if (r.Driver.Distance < rampStart || r.Tel.GroundedWheels > 0) return;
                airTime += 0.02f;
                maxDown = Mathf.Max(maxDown, NoseDownDeg(r.Motor.transform));
            });
            Debug.Log($"[VehicleFeel] rampa: havada {airTime:F2} sn, en çok burun aşağı {maxDown:F1}°, upDot {r.Tel.UpDot:F2}");
            Assert.Greater(airTime, 0.3f, "uçtu");
            Assert.Less(maxDown, 12f, "burun öne fazla eğilmez");
            Assert.Greater(r.Driver.Distance, r.Track.Path.TotalLength - 15f, "devam etti");
            Assert.Greater(r.Tel.UpDot, 0.8f, "dik");
        }

        [UnityTest]
        public IEnumerator Gearbox_DoesNotDownshift_InAir()
        {
            var r = Rig();
            r.BuildTrack(r.Kit.Straight(150f), r.Kit.Ramp(), r.Kit.Straight(150f));
            r.SpawnCar(5f, 0f);
            r.Motor.SetGearbox(CarClasses.Dengeli.Gearbox());
            float rampStart = r.Track.Layout.SpanAt(1).Start;
            int takeoffGear = 0, minAirGear = 99;
            yield return r.Run(25f, () => r.Driver.Distance > r.Track.Path.TotalLength - 15f, () =>
            {
                if (r.Driver.Distance < rampStart) return;
                if (r.Tel.GroundedWheels > 0) { if (minAirGear == 99) takeoffGear = r.Motor.Gear; return; }
                minAirGear = Mathf.Min(minAirGear, r.Motor.Gear);
            });
            Debug.Log($"[VehicleFeel] rampa vites: kalkış {takeoffGear}, havada en düşük {minAirGear}");
            Assert.Less(minAirGear, 99, "uçtu");
            Assert.GreaterOrEqual(minAirGear, takeoffGear, "havada vites düşmez");
        }

        IEnumerator Accelerate(bool gearbox, float seconds, List<int> gears, System.Action<float, float> done)
        {
            var r = Rig();
            r.BuildTrack(r.Kit.Straight(2000f));
            r.SpawnCar(5f, 0f);
            int shifts = 0;
            if (gearbox)
            {
                r.Motor.SetGearbox(CarClasses.Dengeli.Gearbox());
                r.Motor.GearChanged += (a, b) => { if (b > a) shifts++; };
            }
            float start = r.Driver.Distance;
            yield return r.Run(seconds, null, () => { if (gears != null && (gears.Count == 0 || gears[gears.Count - 1] != r.Motor.Gear)) gears.Add(r.Motor.Gear); });
            done(r.Speed, r.Driver.Distance - start);
            r.Dispose(); _rig = null;
        }

        [UnityTest]
        public IEnumerator Gearbox_ShiftsUpThroughGears_PerformanceNearSmooth()
        {
            float v0 = 0, d0 = 0, v1 = 0, d1 = 0;
            var gears = new List<int>();
            yield return Accelerate(false, 20f, null, (v, d) => { v0 = v; d0 = d; });
            yield return Accelerate(true, 20f, gears, (v, d) => { v1 = v; d1 = d; });
            Debug.Log($"[VehicleFeel] 20 sn: vitessiz {v0 * 3.6f:F0} km/sa {d0:F0} m, vitesli {v1 * 3.6f:F0} km/sa {d1:F0} m, vitesler {string.Join(">", gears)}");
            CollectionAssert.AreEqual(new[] { 1, 2, 3, 4, 5 }, gears, "sırayla yukarı vites");
            Assert.AreEqual(1f, d1 / d0, 0.06f, "toplam yol vitessize yakın");
            Assert.AreEqual(1f, v1 / v0, 0.04f, "hız vitessize yakın");
        }

        [UnityTest]
        public IEnumerator Draft_ReducesDrag_CarGoesFurther()
        {
            float d0 = 0f, d1 = 0f;
            foreach (float draft in new[] { 0f, 1f })
            {
                var r = Rig();
                r.BuildTrack(r.Kit.Straight(1500f));
                r.SpawnCar(5f, 0f, 30f);
                float start = r.Driver.Distance;
                yield return r.Run(8f, null, () => r.Motor.DraftFactor = draft);
                if (draft == 0f) d0 = r.Driver.Distance - start; else d1 = r.Driver.Distance - start;
                r.Dispose(); _rig = null;
            }
            Debug.Log($"[VehicleFeel] rüzgar arkası 8 sn: yok {d0:0.0} m, tam {d1:0.0} m");
            Assert.Greater(d1, d0 + 4f, "rüzgar arkasındaki araç daha çok yol alır");
        }

        [UnityTest]
        public IEnumerator SynthSounds_AreNotSilent()
        {
            foreach (var clip in new[] { SfxSynth.GearClunk(), SfxSynth.TurboBlowOff(), SfxSynth.Impact(), SfxSynth.Beep(660f, 0.2f),
                SfxSynth.FinishChime(), SfxSynth.Click(), SfxSynth.Purchase(), SfxSynth.MusicLoop() })
            {
                var data = new float[clip.samples];
                clip.GetData(data, 0);
                float peak = data.Max(x => Mathf.Abs(x));
                Assert.Greater(peak, 0.05f, clip.name);
                Assert.LessOrEqual(peak, 1f, clip.name);
            }
            yield return null;
        }

        [UnityTest]
        public IEnumerator FasterCar_ShiftsFaster()
        {
            var r = Rig();
            r.BuildTrack(r.Kit.Straight(400f));
            r.SpawnCar(5f, 0f);
            r.Motor.Apply(VehicleUpgrades.Base);
            float slow = r.Motor.ShiftTimeScale;
            r.Motor.Apply(new VehicleUpgrades { Engine = 1.5f, TopSpeed = 1.2f, Tire = 1f });
            float fast = r.Motor.ShiftTimeScale;
            Assert.Less(fast, slow);
            yield return null;
        }

        [UnityTest]
        public IEnumerator LockedFrontWheels_Smoke_ButNoSkidMarks()
        {
            var r = _rig = new CarTestRig(1f);   // duman kare başına hesaplanır: hızlandırılmış zamanda bütün fren tek kareye sığabilir
            r.BuildTrack(r.Kit.Straight(600f));
            var cfg = ScriptableObject.CreateInstance<VehicleConfig>();
            cfg.abs = false;   // ön tekerler kilitlenir
            _owned.Add(cfg);
            r.SpawnCar(10f, 0f, 30f, cfg);

            var smokeGo = new GameObject("TestSmoke");
            var ps = smokeGo.AddComponent<ParticleSystem>();
            smokeGo.SetActive(false);
            var fx = ScriptableObject.CreateInstance<VehicleFxSet>();
            fx.smokePrefab = smokeGo;
            fx.skidMaterial = new Material(Shader.Find("Universal Render Pipeline/Particles/Unlit"));
            _owned.Add(smokeGo); _owned.Add(fx); _owned.Add(fx.skidMaterial);
            var vfx = r.Motor.gameObject.AddComponent<VehicleFx>();
            vfx.Bind(fx, true);

            bool skid = false, frontSkid = false; int particles = 0;
            yield return r.Run(1.0f, null, () =>
            {
                r.Motor.Brake = true;
                skid |= Enumerable.Range(0, 4).Any(vfx.IsSkidding);
                frontSkid |= vfx.IsSkidding(0) || vfx.IsSkidding(1);
                foreach (var p in r.Motor.GetComponentsInChildren<ParticleSystem>()) if (p.name.StartsWith("TireSmoke")) particles = Mathf.Max(particles, p.particleCount);
            });
            Debug.Log($"[VehicleFeel] kilit: iz {skid}, parça {vfx.ActiveSegments}, duman {particles}, kayma {string.Join(",", vfx.Slip.Select(s => s.ToString("F2")))}");
            Assert.Greater(vfx.Slip[0] + vfx.Slip[1], 0.5f, "ön tekerler kilitlendi");
            Assert.IsFalse(frontSkid, "ön tekerler iz bırakmaz");
            // arka tekerler kilitlenip iz bırakabilir (gerçek tutunma); ön tekerlerin iz bırakmadığı yukarıda doğrulandı
            Assert.Greater(particles, 0, "duman çıktı");
        }
    }
}
