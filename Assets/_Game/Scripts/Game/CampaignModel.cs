using System;
using System.Collections.Generic;
using System.Linq;

namespace ApexBrake.Game
{
    public sealed class CampaignStats
    {
        public double MedianRaces, P90Races;
        public double[] MeanAttemptsPerLevel = new double[10], P90AttemptsPerLevel = new double[10];
        public double MeanAttemptsAllLevels;
        public double PurchasesPerRace;
        public double MeanMinutes;
        public double[][] MeanUpgradeLevelsAtWin = Enumerable.Range(0, 10).Select(_ => new double[4]).ToArray();
        public double[] MeanMoneyAtLevelStart = new double[10];
        public double EndTopSpeedFactor, EndEngineFactor;
        public bool LeftMeasuredRange;
        public int Unfinished;
    }

    /// <summary>
    /// Kampanya modeli: ortalama oyuncu hep açılmış en ileri bölümü oynar; yarış sonucu bölümün kazanma eğrisinden örneklenir;
    /// her yarıştan sonra parası yettikçe alır — İvme/Hız/Lastik'ten seviyesi en düşük olanı (eşitlikte İvme → Hız → Lastik),
    /// her 3 istatistik alımında bir Gelir (yetiyorsa). Süre: Σ(yarış süresi + 4,5 sn geri sayım/bitiş + 15 sn menü) / 60.
    /// </summary>
    public static class CampaignModel
    {
        public const double OverheadSeconds = 4.5 + 15;

        public static CampaignStats Run(BalanceTable t, WinTable w, int campaigns, int seed, int maxRacesPerLevel = 60)
        {
            if (!w.RivalLevel.SequenceEqual(t.RivalLevel)) throw new ArgumentException("WinTable.RivalLevel ile BalanceTable.RivalLevel farklı");
            var curves = new WinCurve[10];
            for (int l = 1; l <= 10; l++) curves[l - 1] = WinCurve.Fit(w.Rows(l));
            var rng = new Random(seed);
            var st = new CampaignStats();
            var races = new List<int>();
            var attempts = Enumerable.Range(0, 10).Select(_ => new List<int>()).ToArray();
            double purchases = 0, totalRaces = 0, minutes = 0, endTop = 0, endEng = 0;

            for (int c = 0; c < campaigns; c++)
            {
                var s = new GameState();
                int raceCount = 0, statBuys = 0;
                double secs = 0;
                bool gaveUp = false;
                for (int level = 1; level <= 10 && !gaveUp; level++)
                {
                    st.MeanMoneyAtLevelStart[level - 1] += s.Money;
                    int tries = 0;
                    while (true)
                    {
                        tries++; raceCount++;
                        int power = s.Level(UpgradeKind.Acceleration) + s.Level(UpgradeKind.TopSpeed) + s.Level(UpgradeKind.Tire);
                        var curve = curves[level - 1];
                        if (power < curve.MinPower || power > curve.MaxPower) st.LeftMeasuredRange = true;
                        var r = curve.SampleClamped(power, rng);
                        secs += r.TimeSeconds + OverheadSeconds;
                        bool won = !r.Out && r.Rank == 1;
                        Progression.ApplyRaceResult(s, t, level, r);
                        purchases += BuyAll(s, t, ref statBuys);
                        if (won)
                        {
                            for (int k = 0; k < 4; k++) st.MeanUpgradeLevelsAtWin[level - 1][k] += s.UpgradeLevels[k];
                            break;
                        }
                        if (tries >= maxRacesPerLevel) { gaveUp = true; break; }
                    }
                    attempts[level - 1].Add(tries);
                }
                if (gaveUp) st.Unfinished++;
                races.Add(raceCount);
                totalRaces += raceCount;
                minutes += secs / 60.0;
                var f = Progression.PlayerFactors(s, t);
                endTop += f.TopSpeed; endEng += f.Engine;
            }

            races.Sort();
            st.MedianRaces = Percentile(races, 0.5);
            st.P90Races = Percentile(races, 0.9);
            for (int l = 0; l < 10; l++)
            {
                var a = attempts[l].OrderBy(x => x).ToList();
                st.MeanAttemptsPerLevel[l] = a.Count > 0 ? a.Average() : 0;
                st.P90AttemptsPerLevel[l] = a.Count > 0 ? Percentile(a, 0.9) : 0;
                for (int k = 0; k < 4; k++) st.MeanUpgradeLevelsAtWin[l][k] /= Math.Max(1, a.Count);
                st.MeanMoneyAtLevelStart[l] /= Math.Max(1, a.Count);
            }
            st.MeanAttemptsAllLevels = st.MeanAttemptsPerLevel.Average();
            st.PurchasesPerRace = purchases / Math.Max(1, totalRaces);
            st.MeanMinutes = minutes / campaigns;
            st.EndTopSpeedFactor = endTop / campaigns;
            st.EndEngineFactor = endEng / campaigns;
            return st;
        }

        /// <summary>Parası yettikçe alır; alım sayısını döndürür.</summary>
        public static int BuyAll(GameState s, BalanceTable t, ref int statBuys)
        {
            int n = 0;
            while (true)
            {
                if (statBuys >= 3 && Progression.CanBuy(s, t, UpgradeKind.Income))
                {
                    Progression.TryBuy(s, t, UpgradeKind.Income); statBuys = 0; n++; continue;
                }
                var k = LowestStat(s);
                if (!Progression.TryBuy(s, t, k)) { if (statBuys >= 3 && !Progression.CanBuy(s, t, UpgradeKind.Income)) statBuys = 0; break; }
                statBuys++; n++;
            }
            return n;
        }

        static UpgradeKind LowestStat(GameState s)
        {
            var k = UpgradeKind.Acceleration;
            if (s.Level(UpgradeKind.TopSpeed) < s.Level(k)) k = UpgradeKind.TopSpeed;
            if (s.Level(UpgradeKind.Tire) < s.Level(k)) k = UpgradeKind.Tire;
            return k;
        }

        static double Percentile(List<int> sorted, double q)
        {
            if (sorted.Count == 0) return 0;
            double idx = q * (sorted.Count - 1);
            int lo = (int)Math.Floor(idx), hi = (int)Math.Ceiling(idx);
            return sorted[lo] + (sorted[hi] - sorted[lo]) * (idx - lo);
        }
    }
}
