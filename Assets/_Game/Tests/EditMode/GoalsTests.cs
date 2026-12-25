using System;
using System.Collections.Generic;
using System.Linq;
using NUnit.Framework;
using ApexBrake.Game;

namespace ApexBrake.Tests.EditMode
{
    public class GoalsTests
    {
        static readonly BalanceTable T = new BalanceTable();

        [Test] public void EveryLevel_HasThreeReachableGoals()
        {
            for (int w = 1; w <= LevelCatalog.WorldCount; w++) for (int l = 1; l <= 10; l++)
            {
                var g = Goals.For(T, w, l); string ad = $"dünya {w} bölüm {l}: {g.TimeSeconds} sn, {g.Task} {g.Amount}";
                Assert.That(g.TimeSeconds, Is.InRange(12f, 110f), ad);
                if (g.Task == TaskKind.Speed) Assert.That(g.Amount, Is.InRange(120, 330), ad);
                if (LevelCatalog.IsBoss(l)) Assert.AreNotEqual(TaskKind.Slipstream, g.Task, ad);
            }
            Assert.AreEqual(TaskKind.Energy, Goals.For(T, 1, 1).Task, "ilk bölüm oyunun ana hareketini öğretir");
        }

        [Test] public void Tasks_AreVariedInEveryWorld()
        {
            for (int w = 1; w <= LevelCatalog.WorldCount; w++) Assert.GreaterOrEqual(Enumerable.Range(1, 10).Select(l => Goals.For(T, w, l).Task).Distinct().Count(), 4, $"dünya {w}");
        }

        [Test] public void Evaluate_GivesBitsOnlyToFinishers()
        {
            var g = new LevelGoals(40f, TaskKind.Energy, 3); var y = new GoalTally { Releases = 3 };
            Assert.AreEqual(Goals.All, Goals.Evaluate(g, y, 1, false, 39.9f)); Assert.AreEqual(Goals.Task, Goals.Evaluate(g, y, 2, false, 41f)); Assert.AreEqual(0, Goals.Evaluate(g, y, 1, true, 10f));
            Assert.IsTrue(Goals.TaskDone(new LevelGoals(0, TaskKind.NoContact, 0), new GoalTally())); Assert.IsFalse(Goals.TaskDone(new LevelGoals(0, TaskKind.NoContact, 0), new GoalTally { Contacts = 1 }));
            Assert.IsTrue(Goals.TaskDone(new LevelGoals(0, TaskKind.Slipstream, 4), new GoalTally { SlipstreamSeconds = 4.1f })); Assert.IsFalse(Goals.TaskDone(new LevelGoals(0, TaskKind.Speed, 200), new GoalTally { TopSpeedKmh = 199f }));
            Assert.IsFalse(Goals.TaskDone(new LevelGoals(0, TaskKind.Clean, 0), new GoalTally { LeftRoad = true }));
        }

        [Test] public void LapModel_FasterCarsAndGripGiveShorterTimes()
        {
            var p = LevelCatalog.Get(1, 5).Pieces; var a = LapModel.Run(p, PhysicsFactors.One, 1.0);
            Assert.Less(LapModel.Run(p, new PhysicsFactors(1.1f, 1f, 1f), 1.0).Time, a.Time); Assert.Less(LapModel.Run(p, new PhysicsFactors(1f, 1f, 1.1f), 1.0).Time, a.Time);
            Assert.Less(LapModel.Run(p, new PhysicsFactors(1f, 1f, 1f, 1.5f), 1.0).Time, a.Time); Assert.Greater(LapModel.Run(p, PhysicsFactors.One, 0.8).Time, a.Time);
        }
    }

    public class CarsTests
    {
        [Test] public void EveryWorld_HasAllFiveCharacters()
        {
            Assert.AreEqual(85, Cars.Count);
            for (int w = 1; w <= LevelCatalog.WorldCount; w++) Assert.AreEqual(5, Enumerable.Range(0, 5).Select(i => Cars.Class(w, i).Id).Distinct().Count(), $"dünya {w}");
            for (int i = 0; i < Cars.Count; i++) Assert.AreEqual(i, Cars.Id(Cars.World(i), Cars.Slot(i)));
        }

        /// <summary>Hiçbir huy her pistte en iyisi değil: sürelerin farkı küçük kalır, en az üç huy bir yerlerde birinci olur.</summary>
        [Test] public void NoCharacterWinsEverywhere()
        {
            var birinci = new Dictionary<string, int>(); double enBuyuk = 0;
            for (int w = 1; w <= LevelCatalog.WorldCount; w++) for (int l = 1; l <= 10; l++)
            {
                var sure = CarClasses.All.Select(c => (c.Id, LapModel.Run(LevelCatalog.Get(w, l).Pieces, c.Factors, WorldPhysics.Grip(w)).Time)).OrderBy(x => x.Time).ToList();
                birinci.TryGetValue(sure[0].Id, out int n); birinci[sure[0].Id] = n + 1; enBuyuk = Math.Max(enBuyuk, sure.Last().Time / sure[0].Time - 1);
            }
            Assert.GreaterOrEqual(birinci.Count, 3, string.Join(", ", birinci)); Assert.LessOrEqual(birinci.Values.Max(), 110, string.Join(", ", birinci)); Assert.Less(enBuyuk, 0.09, "en iyi ile en kötü araba arası");
        }

        [Test] public void Ownership_ComesFromProgress()
        {
            var s = new GameState(); CollectionAssert.AreEqual(new[] { 0 }, Cars.OwnedList(s));
            s.BestRank[3] = 1; Assert.IsTrue(Cars.Owned(s, 1)); Assert.IsFalse(Cars.Owned(s, 2));
            s.BestRank[6] = 1; Assert.IsTrue(Cars.Owned(s, 2));
            for (int i = 0; i < 6; i++) s.Stars[i] = 7; Assert.IsTrue(Cars.Owned(s, 3)); Assert.IsFalse(Cars.Owned(s, 4)); Assert.IsFalse(Cars.Owned(s, 5), "ikinci dünya kapalı");
            s.WorldCompleted = true; Assert.IsTrue(Cars.Owned(s, 4)); Assert.IsTrue(Cars.Owned(s, 5)); Assert.IsFalse(Cars.Owned(s, 85)); Assert.IsFalse(Cars.Owned(s, -1));
        }

        [Test] public void Rivals_AreNamedOnce_AndTheBossDrivesTheLastCar()
        {
            var ad = new HashSet<string>();
            for (int w = 1; w <= LevelCatalog.WorldCount; w++) for (int i = 0; i < Rivals.PerWorld; i++) { var r = Rivals.Get(w, i); Assert.IsNotEmpty(r.Name); Assert.IsTrue(ad.Add(r.Name + r.Number), r.Name + " " + r.Number); }
            Assert.AreEqual(Cars.BossSlot, Rivals.Slot(0)); Assert.AreEqual(4, Enumerable.Range(0, 4).Select(Rivals.Slot).Distinct().Count());
        }
    }

    public class GoalTallyTests
    {
        [Test] public void OneFullBrake_CountsOnce_EvenIfTheReleaseIsInterrupted()
        {
            var y = new GoalTally(); y.Released(.9f); y.Charge(.8f); y.Released(.82f); y.Charge(.7f); y.Released(.75f); Assert.AreEqual(1, y.Releases, "araya giren kısa dokunuşlar sayılmaz");
            y.Charge(.6f); y.Released(.95f); Assert.AreEqual(2, y.Releases, "gerçek ikinci fren, depo boşalmadan da sayılır");
            y.Charge(0f); y.Released(.4f); Assert.AreEqual(2, y.Releases, "yarıdan az dolu boşaltma sayılmaz");
        }
    }

    public class DailyTests
    {
        static readonly BalanceTable T = new BalanceTable();
        static DateTime D(int gun) => new DateTime(2027, 1, 1).AddDays(gun);

        [Test] public void Track_IsTheSameAllDay_AndChangesDaily()
        {
            Assert.AreEqual(Daily.Track(T, D(0)).World, Daily.Track(T, D(0).AddHours(20)).World);
            var tur = new HashSet<(int, int)>(); var dunya = new HashSet<int>();
            for (int i = 0; i < 60; i++)
            {
                var d = Daily.Track(T, D(i)); tur.Add((d.World, d.Level)); dunya.Add(d.World); Assert.Less(d.Gold, d.Silver); Assert.Less(d.Gold, 100f);
                Assert.IsFalse(LevelCatalog.IsBoss(d.Level)); Assert.AreEqual(d.World, Cars.World(d.Car));
            }
            Assert.Greater(tur.Count, 40); Assert.Greater(dunya.Count, 12);
        }

        [Test] public void ThreeTriesADay_AndTurningTheClockBackGivesNone()
        {
            var s = new DailyState(); int g = Daily.Key(D(0));
            for (int i = 0; i < 3; i++) Assert.IsTrue(Daily.Begin(s, g)); Assert.IsFalse(Daily.Begin(s, g));
            Assert.AreEqual(3, Daily.TriesLeft(s, Daily.Key(D(1)))); Assert.AreEqual(0, Daily.TriesLeft(s, Daily.Key(D(-1))));
        }

        [Test] public void ClockThatRanAheadOnce_DoesNotLockTheDaily()
        {
            var s = new DailyState(); Oyna(s, 40, 999f);                         // saat bir kez 40 gün ileride kalmış
            Assert.AreEqual(3, Daily.TriesLeft(s, Daily.Key(D(0)))); Oyna(s, 0, 999f); Oyna(s, 1, 999f);
            Assert.AreEqual(2, s.Streak); Assert.AreEqual(2, Daily.TriesLeft(s, Daily.Key(D(1))));
            s.PassKey = Daily.Key(D(40)); Assert.AreEqual(2, Daily.CurrentStreak(s, Daily.Key(D(3))), "ilerideki af günü sayılmaz");
        }

        static long Oyna(DailyState s, int gun, float sure) { var d = Daily.Track(T, D(gun)); Assert.IsTrue(Daily.Begin(s, d.Key)); return Daily.Finish(s, T, d, sure, 0); }

        [Test] public void Streak_ForgivesOneMissedDayAWeek()
        {
            var s = new DailyState(); Oyna(s, 0, 999f); Oyna(s, 1, 999f); Assert.AreEqual(2, s.Streak);
            Assert.AreEqual(2, Daily.CurrentStreak(s, Daily.Key(D(3)))); Oyna(s, 3, 999f); Assert.AreEqual(3, s.Streak, "bir gün kaçırmak affedilir");
            Assert.AreEqual(0, Daily.CurrentStreak(s, Daily.Key(D(5)))); Oyna(s, 5, 999f); Assert.AreEqual(1, s.Streak, "aynı hafta ikincisi affedilmez");
            for (int i = 6; i < 11; i++) Oyna(s, i, 999f); Oyna(s, 12, 999f); Assert.AreEqual(7, s.Streak, "hafta geçince hak geri gelir");
            Assert.AreEqual(0, Daily.CurrentStreak(s, Daily.Key(D(15))));
        }

        [Test] public void Medals_PayOnlyTheImprovement()
        {
            var s = new DailyState(); var d = Daily.Track(T, D(0)); long bronz = Oyna(s, 0, 999f), altin = Oyna(s, 0, d.Gold - .1f);
            Assert.AreEqual(40, bronz); Assert.AreEqual(80, altin); Assert.AreEqual(0, Oyna(s, 0, d.Gold - 1f)); Assert.AreEqual(3, s.Medal); Assert.AreEqual((int)Math.Round((d.Gold - 1f) * 1000f), s.BestTime);
        }
    }
}
