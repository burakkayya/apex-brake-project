using System.Linq;
using NUnit.Framework;
using ApexBrake.Game;

namespace ApexBrake.Tests.EditMode
{
    public class GearboxTests
    {
        const double Dt = 0.02;

        [Test] public void GearTops_IncreaseToOne_FirstGearMatchesSpec()
        {
            foreach (int n in new[] { 4, 5, 6 })
            {
                var s = new GearboxSpec { Gears = n };
                Assert.AreEqual(s.FirstGearTop, s.GearTop(1), 1e-9, $"{n} vites");
                Assert.AreEqual(1.0, s.GearTop(n), 1e-9);
                for (int g = 2; g <= n; g++) Assert.Greater(s.GearTop(g), s.GearTop(g - 1));
                // Yukarı geçişten sonraki devir aşağı vites eşiğinin üstünde (vites kutusu salınmaz).
                for (int g = 1; g < n; g++) Assert.Greater(s.UpshiftRpm * s.GearTop(g) / s.GearTop(g + 1), s.DownshiftRpm, $"{n} vites, {g}→{g + 1}");
            }
        }

        [Test] public void Upshift_CutsPowerForShiftTime_ThenNextGear()
        {
            var gb = new Gearbox(new GearboxSpec { Gears = 5, ShiftTime = 0.3 });
            int shifts = 0; gb.Shifted += (a, b) => { if (b > a) shifts++; };
            double v = gb.Spec.GearTop(1) * 0.95;          // devir 0,95 → yukarı geçiş başlar
            int cut = 0;
            double f = gb.Step(v, true, Dt);
            Assert.AreEqual(0.0, f, 1e-9, "geçişte güç kesik");
            while (f == 0.0) { cut++; f = gb.Step(v, true, Dt); }
            Assert.AreEqual(0.3, cut * Dt, Dt + 1e-9, "kesinti süresi");
            Assert.AreEqual(2, gb.Gear);
            Assert.AreEqual(1, shifts);
            Assert.Greater(f, 0.9, "geçiş bitince güç geri");
        }

        [Test] public void ShiftTimeScale_ShortensCut()
        {
            var gb = new Gearbox(new GearboxSpec { Gears = 5, ShiftTime = 0.3 });
            double v = gb.Spec.GearTop(1) * 0.95;
            int cut = 0;
            while (gb.Step(v, true, Dt, 0.5) == 0.0) cut++;
            Assert.AreEqual(0.15, cut * Dt, Dt + 1e-9);
        }

        [Test] public void Downshift_IsImmediate_WhenSpeedDrops()
        {
            var gb = new Gearbox(new GearboxSpec { Gears = 5 });
            double v = 0;
            while (gb.Gear < 5 && v < 1.0) { gb.Step(v, true, Dt); v += 0.004; }
            Assert.AreEqual(5, gb.Gear);
            gb.Step(0.2, false, Dt);                         // frenle hız düştü
            Assert.AreEqual(1, gb.Gear, "tek adımda uygun vitese iner");
            Assert.IsFalse(gb.Shifting);
        }

        [Test] public void NoOscillation_WhenSpeedDropsDuringLongShift()
        {
            // Uzun geçişte hız düşse de yukarı geçişten hemen sonra aşağı inip tekrar kesinti yaşamaz.
            var gb = new Gearbox(new GearboxSpec { Gears = 4, ShiftTime = 0.6 });
            double v = gb.Spec.GearTop(1) * 0.95;
            int ups = 0, downs = 0;
            gb.Shifted += (a, b) => { if (b > a) ups++; else downs++; };
            for (int i = 0; i < 100; i++) { gb.Step(v, true, Dt); v -= 0.0008; }   // geçişte yavaşlıyor
            Assert.AreEqual(1, ups); Assert.AreEqual(0, downs);
            Assert.AreEqual(2, gb.Gear);
        }

        [Test] public void NoUpshift_WithoutThrottle()
        {
            var gb = new Gearbox(new GearboxSpec { Gears = 5 });
            gb.Step(gb.Spec.GearTop(1) * 0.99, false, Dt);
            Assert.AreEqual(1, gb.Gear);
            Assert.IsFalse(gb.Shifting);
        }

        [Test] public void TorqueShape_PeaksMidRange_AverageNearOne()
        {
            Assert.Less(Gearbox.TorqueShape(0.1), Gearbox.TorqueShape(0.6));
            Assert.Greater(Gearbox.TorqueShape(0.6), Gearbox.TorqueShape(0.95));
            double avg = Enumerable.Range(0, 100).Select(i => Gearbox.TorqueShape(0.55 + 0.4 * i / 99.0)).Average();
            Assert.AreEqual(1.05, avg, 0.06, "orta vites bandının ortalaması");
        }

        [Test] public void Launch_UsesClutchSlipRpm()
        {
            var gb = new Gearbox(new GearboxSpec { Gears = 5, LaunchRpm = 0.55 });
            Assert.AreEqual(Gearbox.TorqueShape(0.55), gb.Step(0, true, Dt), 1e-9);
            Assert.Greater(gb.Rpm, 0.5, "kalkışta devir yüksek");
        }

        [Test] public void Rpm_DropsOnUpshift()
        {
            var gb = new Gearbox(new GearboxSpec { Gears = 5 });
            double v = 0, before = 0;
            while (gb.Gear == 1) { before = System.Math.Max(before, gb.Rpm); gb.Step(v, true, Dt); v += 0.002; }
            Assert.Greater(before, 0.85);
            Assert.Less(gb.Rpm, before - 0.2, "yukarı viteste devir düşer");
        }
    }

    public class CarClassTests
    {
        [Test] public void EveryLevel_HasClass()
        {
            for (int l = 1; l <= LevelCatalog.LevelCount(1); l++) Assert.IsNotNull(CarClasses.ForLevel(1, l));
        }

        [Test] public void Ids_AreUnique_AndFindable()
        {
            Assert.AreEqual(CarClasses.All.Count, CarClasses.All.Select(c => c.Id).Distinct().Count());
            foreach (var c in CarClasses.All) Assert.AreSame(c, CarClasses.Find(c.Id));
        }

        [Test] public void FasterClasses_ShiftFaster()
        {
            // Güç (motor × hız tavanı) arttıkça vites geçişi kısalmaz değil: en güçlü sınıf en kısa geçişe sahip.
            var byPower = CarClasses.All.OrderBy(c => c.Engine * c.TopSpeed).ToList();
            Assert.LessOrEqual(byPower.Last().ShiftTime, byPower.First().ShiftTime);
            Assert.AreEqual(CarClasses.All.Min(c => c.ShiftTime), CarClasses.Sport.ShiftTime);
            Assert.AreEqual(CarClasses.All.Max(c => c.ShiftTime), CarClasses.Van.ShiftTime);
        }

        [Test] public void Level10_IsFasterThanLevel1()
        {
            var a = CarClasses.ForLevel(1, 1); var b = CarClasses.ForLevel(1, 10);
            Assert.Greater(b.Engine * b.TopSpeed, a.Engine * a.TopSpeed);
            Assert.Less(b.ShiftTime, a.ShiftTime);
        }
    }
}
