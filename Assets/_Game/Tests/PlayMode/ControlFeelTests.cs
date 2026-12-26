using System.Collections;
using System.Linq;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using ApexBrake.Dunya;
using ApexBrake.Game;
using ApexBrake.Racing;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>Yeni kontrol: basma/kaydırma ayrımı, fren enerjisinin itişe dönmesi; arabaların birbirine yakın boyda olması.</summary>
    public sealed class ControlFeelTests
    {
        const float Dt = 1f / 60f;
        GameObject _go; TouchBrakeInput _in;

        [SetUp] public void SetUp() { _go = new GameObject("Girdi"); _in = _go.AddComponent<TouchBrakeInput>(); _in.enabled = false; }
        [TearDown] public void TearDown() => Object.DestroyImmediate(_go);

        [Test]
        public void Hold_Brakes_UntilReleased()
        {
            for (int i = 0; i < 30; i++) { _in.Step(true, new Vector2(.5f, .3f), Dt); Assert.IsTrue(_in.IsBraking); }
            _in.Step(false, default, Dt); Assert.IsFalse(_in.IsBraking); Assert.AreEqual(0f, _in.TakeSlide(), 1e-5f);
        }

        [Test]
        public void SecondFinger_StartsANewTouch_WithoutJumpingTheLine()
        {
            for (int i = 0; i < 30; i++) _in.Step(true, new Vector2(.2f, .3f), Dt, 1);
            _in.TakeSlide(); _in.Step(true, new Vector2(.8f, .3f), Dt, 2);
            Assert.AreEqual(0f, _in.TakeSlide(), 1e-5f, "öteki parmağın yeri kaydırma sayılmaz"); Assert.IsTrue(_in.IsBraking);
            _in.Step(true, new Vector2(.82f, .3f), Dt, 2); Assert.AreEqual(.02f, _in.TakeSlide(), 1e-4f);
        }

        [Test]
        public void QuickSwipe_PicksLine_WithoutBraking_ThenRestBrakes()
        {
            float x = .5f; _in.Step(true, new Vector2(x, .3f), Dt);
            for (int i = 0; i < 6; i++) _in.Step(true, new Vector2(x += .012f, .3f), Dt);
            Assert.IsTrue(_in.IsSliding); Assert.IsFalse(_in.IsBraking); Assert.AreEqual(.072f, _in.TakeSlide(), 1e-4f);
            for (int i = 0; i < 15; i++) _in.Step(true, new Vector2(x, .3f), Dt);
            Assert.IsTrue(_in.IsBraking, "parmak durunca fren");
        }

        [Test]
        public void SlideWhileBraking_KeepsBraking()
        {
            float x = .5f; for (int i = 0; i < 20; i++) _in.Step(true, new Vector2(x, .3f), Dt);
            for (int i = 0; i < 10; i++) { _in.Step(true, new Vector2(x += .01f, .3f), Dt); Assert.IsTrue(_in.IsBraking); }
            Assert.AreEqual(.1f, _in.TakeSlide(), 1e-4f, "frende de çizgi seçilir");
        }

        [Test]
        public void LoudMoments_StayBelowFullScale_AndQuietSoundIsUntouched()
        {
            Assert.AreEqual(.5f, SesSiniri.Sinirla(.5f)); Assert.AreEqual(-.7f, SesSiniri.Sinirla(-.7f));
            float once = .7f; for (float x = .75f; x < 4f; x += .05f) { float y = SesSiniri.Sinirla(x); Assert.Greater(y, once - 1e-6f); Assert.Less(y, 1f); Assert.AreEqual(-y, SesSiniri.Sinirla(-x), 1e-6f); once = y; }
        }

        [UnityTest]
        public IEnumerator BrakeEnergy_PushesCar_MoreWithBetterEnergyClass()
        {
            float[] kazanc = new float[3]; float[] enerji = { .01f, 1f, 1.7f };
            for (int i = 0; i < 3; i++)
            {
                using (var r = new CarTestRig())
                {
                    r.BuildTrack(r.Kit.Straight(900f)); r.Upgrades = new VehicleUpgrades { Engine = 1f, TopSpeed = 1f, Tire = 1f, Energy = enerji[i] }; r.SpawnCar(5f, 0f, 38f);
                    r.Motor.Brake = true; yield return r.Run(10f, () => r.Speed < 20f); Assert.Greater(r.Motor.Charge, .02f, "fren enerji toplar");
                    r.Motor.Brake = false; float v = r.Speed; yield return r.Run(3f); kazanc[i] = r.Speed - v;   // iyi enerji itişi uzatır (güç aynı): kısa ölçüm farkı görmez
                }
            }
            Debug.Log($"[ControlFeel] 3 sn'de kazanılan hız: {string.Join(" / ", kazanc.Select(k => (k * 3.6f).ToString("0.0")))} km/sa");
            Assert.Greater(kazanc[1], kazanc[0] + 1f, "enerji hissedilir itiş verir"); Assert.Greater(kazanc[2], kazanc[1], "Frenci daha çok kazanır");
        }

        /// <summary>Kameranın gördüğü yönlerde en büyük ve en küçük arabanın kapladığı alan birbirine yakın kalır.</summary>
        [UnityTest]
        public IEnumerator AllCars_LookSimilarInSize()
        {
            float enAz = float.MaxValue, enCok = 0f; string az = "", cok = "";
            for (int w = 1; w <= LevelCatalog.WorldCount; w++)
            {
                using (var p = DunyaPaketi.Yukle(w))
                    for (int i = 0; i < Cars.PerWorld; i++)
                    {
                        var b = p.Araba(i).Boyut; float hacim = b.x * b.y * b.z; string ad = $"{p.Anahtar} {i} {b}";
                        Assert.That(b.z, Is.InRange(3.8f, 5.3f), ad); Assert.That(b.x, Is.InRange(1.95f, 2.35f), ad); Assert.That(b.y, Is.InRange(1.05f, 2.4f), ad);   // alçak olanlar süper araba ve prototip, yüksek olanlar arazi araçları
                        if (hacim < enAz) { enAz = hacim; az = ad; } if (hacim > enCok) { enCok = hacim; cok = ad; }
                    }
                yield return null;
            }
            Debug.Log($"[ControlFeel] en küçük {az}, en büyük {cok}, oran {enCok / enAz:0.00}"); Assert.Less(enCok / enAz, 2f, $"{az} / {cok}");
        }
    }
}
