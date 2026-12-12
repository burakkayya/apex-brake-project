using System;
using System.Linq;
using NUnit.Framework;
using ApexBrake.Game;

namespace ApexBrake.Tests.EditMode
{
    public class WinTableTests
    {
        static readonly int[] RL = new BalanceTable().RivalLevel;

        [Test] public void Csv_RoundTrip_KeepsRivalLevelAndRows()
        {
            var t = new WinTable(RL);
            t.Add(1, 0, new RaceResult(2, false, 1.0, 51.2f));
            t.Add(1, 6, new RaceResult(1, false, 1.0, 49.0f));
            t.Add(3, 12, new RaceResult(5, true, 0.42, 20f), WinTable.Good);
            var back = WinTable.FromCsv(t.ToCsv());
            CollectionAssert.AreEqual(RL, back.RivalLevel);
            Assert.AreEqual(2, back.Rows(1).Count);
            Assert.AreEqual(1, back.Rows(3, WinTable.Good).Count);
            Assert.IsTrue(back.Rows(3, WinTable.Good)[0].r.Out);
            Assert.AreEqual(0.42, back.Rows(3, WinTable.Good)[0].r.DistanceFraction, 1e-4);
        }

        [Test] public void Csv_PartialLastLine_Ignored()
        {
            var csv = WinTable.Header(RL) + "\nlevel,power,profile,rank,out,dist,time\n1,0,typical,2,0,1.0000,50.00\n1,6,typ";
            Assert.AreEqual(1, WinTable.FromCsv(csv).Rows(1).Count);
        }

        [Test] public void GridPowers_ClipsAtZero_Step6()
        {
            var rl = BalanceTable.Initial().RivalLevel;
            CollectionAssert.AreEqual(new[] { 0, 6 }, WinTable.GridPowers(rl, 1).ToArray());              // 3·(−6) − 18 … +24 → −36..6
            CollectionAssert.AreEqual(new[] { 0, 3, 9, 15, 21, 27, 33 }, WinTable.GridPowers(rl, 4).ToArray());   // 9 − 18 … 9 + 24
        }

        [Test] public void Split_DiffersAtMostOne()
        {
            Assert.AreEqual((3, 3, 3), WinTable.Split(9));
            Assert.AreEqual((4, 3, 3), WinTable.Split(10));
            Assert.AreEqual((4, 4, 3), WinTable.Split(11));
        }

        static WinTable Synthetic(double a, double b, int seed)
        {
            var rng = new Random(seed);
            var t = new WinTable(RL);
            for (int p = 0; p <= 60; p += 3)
                for (int i = 0; i < 40; i++)
                {
                    double pw = 1 / (1 + Math.Exp(-(a + b * p)));
                    bool win = rng.NextDouble() < pw;
                    bool o = !win && rng.NextDouble() < 0.1;
                    t.Add(1, p, new RaceResult(win ? 1 : 2 + rng.Next(4), o, o ? 0.5 : 1.0, 50f));
                }
            return t;
        }

        [Test] public void Fit_RecoversSlopeAndOffset()
        {
            var c = WinCurve.Fit(Synthetic(-3.0, 0.1, 1).Rows(1));
            Assert.AreEqual(0.1, c.WinSlope, 0.02);
            Assert.AreEqual(-3.0, c.WinOffset, 0.6);
        }

        [Test] public void Sample_Deterministic_AndRangeChecked()
        {
            var c = WinCurve.Fit(Synthetic(-3.0, 0.1, 2).Rows(1));
            var a = Enumerable.Range(0, 50).Select(i => c.Sample(30, new Random(7 + i)).Rank).ToArray();
            var b = Enumerable.Range(0, 50).Select(i => c.Sample(30, new Random(7 + i)).Rank).ToArray();
            CollectionAssert.AreEqual(a, b);
            Assert.Throws<ArgumentOutOfRangeException>(() => c.Sample(61, new Random(1)));
            Assert.Throws<ArgumentOutOfRangeException>(() => c.Sample(-1, new Random(1)));
        }
    }
}
