using NUnit.Framework;
using ApexBrake.Game;

namespace ApexBrake.Tests.EditMode
{
    public class EconomyTests
    {
        static readonly BalanceTable T = new BalanceTable();

        [Test] public void UpgradeCost_Grows()
        {
            Assert.AreEqual(90, Economy.UpgradeCost(T, 0)); Assert.AreEqual(140, Economy.UpgradeCost(T, 1)); Assert.AreEqual(216, Economy.UpgradeCost(T, 2));
            Assert.AreEqual(long.MaxValue, Economy.UpgradeCost(T, 5000));
        }

        [Test] public void Stage_CountsThroughWorlds()
        {
            Assert.AreEqual(0, Economy.Stage(1, 1)); Assert.AreEqual(9, Economy.Stage(1, 10)); Assert.AreEqual(10, Economy.Stage(2, 1)); Assert.AreEqual(169, Economy.Stage(17, 10));
            Assert.Throws<System.ArgumentOutOfRangeException>(() => Economy.Stage(1, 11));
        }

        [Test] public void Reward_FollowsRankDistanceStageAndNewStars()
        {
            Assert.AreEqual(60, Economy.Reward(T, 1, 1, new RaceResult(1, false, 1.0, 35f)));
            Assert.AreEqual(100, Economy.Reward(T, 1, 1, new RaceResult(1, false, 1.0, 35f), 2), "yıldız başına yarım bölüm ödülü");
            Assert.AreEqual(10, Economy.Reward(T, 1, 1, new RaceResult(3, true, 0.5, 20f)), "oyun dışı: son sıra × gidilen yol");
            Assert.Greater(Economy.Reward(T, 2, 1, new RaceResult(1, false, 1.0, 35f)), 60);
            Assert.AreEqual(1, Economy.Reward(T, 1, 1, new RaceResult(5, true, 0.0, 1f)));
            Assert.AreEqual(60, Economy.Reward(T, 1, 1, new RaceResult(1, false, 1.7, 35f)), "yol payı 1'i geçmez");
        }

        [Test] public void Factors_LevelZeroIsOne_AndStepsAreFelt()
        {
            var a = Economy.FactorsForLevel(T, 0); Assert.AreEqual(1f, a.Engine); Assert.AreEqual(1f, a.TopSpeed); Assert.AreEqual(1f, a.Tire); Assert.AreEqual(1f, a.Energy);
            var b = Economy.Factors(T, 1, 0, 0, 0); Assert.Greater(b.Engine, 1.03f); Assert.AreEqual(1f, b.TopSpeed);
            var c = Economy.FactorsForLevel(T, BalanceTable.MaxUpgradeLevel); Assert.Less(c.Engine, 1.8f); Assert.Less(c.TopSpeed, 1.45f); Assert.Less(c.Tire, 1.45f);
        }

        [Test] public void ExpectedLevel_RisesAllTheWay_AndStaysUnderTheCap()
        {
            double prev = -1;
            for (int w = 1; w <= LevelCatalog.WorldCount; w++) for (int l = 1; l <= 10; l++)
            {
                double x = Economy.ExpectedLevel(T, w, l); Assert.Greater(x, prev, $"dünya {w} bölüm {l}"); prev = x;
            }
            Assert.AreEqual(0.0, Economy.ExpectedLevel(T, 1, 1), 1e-9); Assert.Greater(prev, 8.0, "yükseltmeler sonuna yakın"); Assert.Less(prev, BalanceTable.MaxUpgradeLevel, "son dünyada bile alınacak yükseltme kalır");
            Assert.Greater(Economy.ExpectedLevel(T, 1, 4), 0.8, "dördüncü bölüme dek her yükseltme bir kez alınmış olur");
        }

        [Test] public void Rivals_AreBehindTheTypicalPlayer_AndTheBossIsClosest()
        {
            for (int l = 1; l < 10; l++) Assert.GreaterOrEqual(T.RivalMargin[l - 1], T.RivalMargin[l], $"bölüm {l}");
            Assert.That(T.RivalMargin[9], Is.InRange(-0.5, 0.5), "patron, bölümün beklediği oyuncuyla başa baş"); Assert.Less(Economy.RivalFactors(T, 1, 1).Engine, 1f);
        }

        /// <summary>Her bölümü bir kez kazanıp hedeflerin yarısını alan oyuncu, rakiplerin varsaydığı kadar yükseltme alabilmeli.</summary>
        [Test] public void PlayingThrough_BuysAboutTheExpectedLevel()
        {
            var s = new GameState(); long yarisma = 0;
            for (int w = 1; w <= LevelCatalog.WorldCount; w++)
            {
                s.World = w;
                for (int l = 1; l <= 10; l++)
                {
                    if (l % 5 == 1) { double seviye = (s.UpgradeLevels[0] + s.UpgradeLevels[1] + s.UpgradeLevels[2] + s.UpgradeLevels[3]) / 4.0; Assert.AreEqual(Economy.ExpectedLevel(T, w, l), seviye, 1.3, $"dünya {w} bölüm {l}"); }
                    if (l % 5 == 0) Progression.ApplyRaceResult(s, T, l, new RaceResult(2, false, 1.0, 50f));
                    Progression.ApplyRaceResult(s, T, l, new RaceResult(1, false, 1.0, 50f, Goals.Win | (l % 2 == 0 ? Goals.Time : 0))); yarisma++;
                    bool aldi = true; while (aldi) { aldi = false; int en = 0; for (int k = 1; k < 4; k++) if (s.UpgradeLevels[k] < s.UpgradeLevels[en]) en = k; aldi = Progression.TryBuy(s, T, (UpgradeKind)en); }
                }
            }
            Assert.AreEqual(170, yarisma);
        }

        [Test] public void EveryCar_HasItsOwnBodyPhysics()
        {
            float suv = 0f, hiper = 9f; bool fark = false;
            for (int i = 0; i < Cars.Count; i++)
            {
                var b = Cars.Body(i); Assert.IsNotNull(b, "araba " + i);
                Assert.That(b.ComHeight, Is.InRange(.33f, .66f), "ağırlık merkezi gerçek araba aralığında"); Assert.That(b.RearShare, Is.InRange(.4f, .9f));
                Assert.Greater(b.Downforce, 0f); Assert.That(b.Drag, Is.InRange(.3f, .65f)); Assert.That(b.Spring, Is.InRange(.7f, 1.6f));
                suv = System.Math.Max(suv, b.ComHeight); hiper = System.Math.Min(hiper, b.ComHeight); fark |= b.ComForward < -.05f;
            }
            Assert.Greater(suv, hiper + .15f, "cip süper arabadan belirgin yüksek"); Assert.IsTrue(fark, "arkadan motorlu arabalar var");
        }

        [Test] public void MoneyFormat_Short()
        {
            Assert.AreEqual("0", MoneyFormat.Short(0)); Assert.AreEqual("950", MoneyFormat.Short(950)); Assert.AreEqual("9999", MoneyFormat.Short(9999));
            Assert.AreEqual("12.5K", MoneyFormat.Short(12500)); Assert.AreEqual("3.4M", MoneyFormat.Short(3400000)); Assert.AreEqual("1.2B", MoneyFormat.Short(1200000000));
            Assert.AreEqual("1.0M", MoneyFormat.Short(999950)); Assert.AreEqual("999.9K", MoneyFormat.Short(999949));
        }
    }
}
