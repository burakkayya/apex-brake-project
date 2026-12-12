using System;
using System.IO;
using System.Linq;
using NUnit.Framework;
using UnityEngine;
using ApexBrake.Game;

namespace ApexBrake.Tests.EditMode
{
    /// <summary>
    /// Kampanya modeli, gerçek fizik ölçümüyle (docs/balance/wintable.csv) ve oyundaki BalanceTable ile: ortalama oyuncu şehri
    /// ≈ 1 saatte (bölümler 45–60 sn olduğundan ≈ 45–58 yarış) ve her 1–2 yarışta bir alımla bitirmeli.
    /// </summary>
    public class CampaignModelTests
    {
        static string CsvPath => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "docs", "balance", "wintable.csv"));
        static WinTable _table;
        static CampaignStats _stats;

        static WinTable Table => _table ?? (_table = WinTable.FromCsv(File.ReadAllText(CsvPath)));
        static CampaignStats Stats => _stats ?? (_stats = CampaignModel.Run(new BalanceTable(), Table, 1000, 1234));

        [Test] public void Model_IsDeterministic()
        {
            var a = CampaignModel.Run(new BalanceTable(), Table, 50, 7);
            var b = CampaignModel.Run(new BalanceTable(), Table, 50, 7);
            Assert.AreEqual(a.MedianRaces, b.MedianRaces);
            Assert.AreEqual(a.MeanMinutes, b.MeanMinutes);
        }

        [Test] public void Model_BuysWhenAffordable()
        {
            var t = new BalanceTable();
            var s = new GameState { Money = 1000 };
            int statBuys = 0;
            int n = CampaignModel.BuyAll(s, t, ref statBuys);
            Assert.Greater(n, 3);
            var lowest = new[] { UpgradeKind.Acceleration, UpgradeKind.TopSpeed, UpgradeKind.Tire }.OrderBy(k => s.Level(k)).ThenBy(k => (int)k).First();
            Assert.Less(s.Money, Progression.Cost(s, t, lowest), "sıradaki istatistik alımına para yetmiyor");
            Assert.LessOrEqual(s.UpgradeLevels.Take(3).Max() - s.UpgradeLevels.Take(3).Min(), 1, "istatistikler en çok 1 farklı");
            Assert.Greater(s.Level(UpgradeKind.Income), 0, "her 3 istatistik alımında bir Gelir");
        }

        [Test] public void Model_RejectsMismatchedRivalLevels()
        {
            var t = new BalanceTable(); t.RivalLevel[0] += 1;
            Assert.Throws<ArgumentException>(() => CampaignModel.Run(t, Table, 5, 1));
        }

        /// <summary>Bölüm 1 öğreticidir: yükseltmesiz de kazanılır (drift sonrası tüm ölçümlerde kazanıldı, eğim tanımsız).</summary>
        [Test] public void Level1_IsWinnableWithoutUpgrades()
        {
            Assert.GreaterOrEqual(WinCurve.Fit(Table.Rows(1)).WinProb(0), 0.5);
        }

        [Test] public void Levels2To10_WinSlopePositive()
        {
            for (int l = 2; l <= 10; l++) Assert.Greater(WinCurve.Fit(Table.Rows(l)).WinSlope, 0, $"bölüm {l}");
        }

        [Test] public void City_StaysInsideMeasuredRange() => Assert.IsFalse(Stats.LeftMeasuredRange);
        [Test] public void City_MedianRaces_45To58() => Assert.That(Stats.MedianRaces, Is.InRange(45.0, 58.0));
        [Test] public void City_MeanMinutes_50To70() => Assert.That(Stats.MeanMinutes, Is.InRange(50.0, 70.0));
        [Test] public void Level1_MeanAttempts_1To3() => Assert.That(Stats.MeanAttemptsPerLevel[0], Is.InRange(1.0, 3.0));

        // Bölüm başı bantlar ölçüm gürültüsüne göre (ledger): güç noktası başına 6 tohumla aynı rakip seviyesi turdan tura ±3 deneme
        // oynadı; bölümler ne bedava (≥ 1,5) ne de bıktırıcı (≤ 9) olmalı. Genel hedefler (medyan, süre, alım) ayrıca denetlenir.
        [Test] public void Levels2To3_MeanAttempts_2To7()
        {
            for (int l = 1; l < 3; l++) Assert.That(Stats.MeanAttemptsPerLevel[l], Is.InRange(2.0, 7.0), $"bölüm {l + 1}");
        }

        [Test] public void Levels4To10_MeanAttempts_1_5To9()
        {
            for (int l = 3; l < 10; l++) Assert.That(Stats.MeanAttemptsPerLevel[l], Is.InRange(1.5, 9.0), $"bölüm {l + 1}");
        }

        [Test] public void AllLevels_MeanAttempts_4To6() => Assert.That(Stats.MeanAttemptsAllLevels, Is.InRange(4.0, 6.0));

        [Test] public void NoLevel_P90AttemptsAbove16()
        {
            for (int l = 0; l < 10; l++) Assert.LessOrEqual(Stats.P90AttemptsPerLevel[l], 16, $"bölüm {l + 1}");
        }

        [Test] public void PurchasesPerRace_0_5To1_0() => Assert.That(Stats.PurchasesPerRace, Is.InRange(0.5, 1.0));

        [Test] public void ZeroUpgrades_RarelyWinsLevel4OrLater()
        {
            for (int l = 4; l <= 10; l++) Assert.Less(WinCurve.Fit(Table.Rows(l)).WinProb(0), 0.10, $"bölüm {l}");
        }

        [Test] public void EndOfCity_InsidePhysicsEnvelope()
        {
            Assert.LessOrEqual(Stats.EndTopSpeedFactor, 1.40);
            Assert.LessOrEqual(Stats.EndEngineFactor, 1.70);
        }
    }
}
