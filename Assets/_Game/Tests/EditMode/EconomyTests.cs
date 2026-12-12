using NUnit.Framework;
using ApexBrake.Game;

namespace ApexBrake.Tests.EditMode
{
    public class EconomyTests
    {
        static readonly BalanceTable T = BalanceTable.Initial();

        [Test] public void UpgradeCost_Level0_IsBase()
        {
            Assert.AreEqual(40, Economy.UpgradeCost(T, UpgradeKind.Acceleration, 0));
            Assert.AreEqual(40, Economy.UpgradeCost(T, UpgradeKind.TopSpeed, 0));
            Assert.AreEqual(40, Economy.UpgradeCost(T, UpgradeKind.Tire, 0));
            Assert.AreEqual(60, Economy.UpgradeCost(T, UpgradeKind.Income, 0));
        }

        [Test] public void UpgradeCost_Grows12Percent()
        {
            Assert.AreEqual(45, Economy.UpgradeCost(T, UpgradeKind.Acceleration, 1));
            Assert.AreEqual(50, Economy.UpgradeCost(T, UpgradeKind.Acceleration, 2));
            Assert.AreEqual(124, Economy.UpgradeCost(T, UpgradeKind.Acceleration, 10));
        }

        [Test] public void UpgradeCost_Saturates_NoOverflow() =>
            Assert.AreEqual(long.MaxValue, Economy.UpgradeCost(T, UpgradeKind.Acceleration, 5000));

        [Test] public void LevelBaseReward_Level1Is60_Level10Is266()
        {
            Assert.AreEqual(60, Economy.LevelBaseReward(T, 1));
            Assert.AreEqual(266, Economy.LevelBaseReward(T, 10));
        }

        [Test] public void Reward_Winner_FullDistance() => Assert.AreEqual(120, Economy.Reward(T, 1, new RaceResult(1, false, 1.0, 35f), 0));
        [Test] public void Reward_Out_HalfDistance() => Assert.AreEqual(24, Economy.Reward(T, 1, new RaceResult(3, true, 0.5, 20f), 0));
        [Test] public void Reward_IncomeLevel3() => Assert.AreEqual(156, Economy.Reward(T, 1, new RaceResult(1, false, 1.0, 35f), 3));

        [Test] public void Reward_AtLeastOne_AndClampsDistance()
        {
            Assert.AreEqual(1, Economy.Reward(T, 1, new RaceResult(5, true, 0.0, 1f), 0));
            Assert.AreEqual(120, Economy.Reward(T, 1, new RaceResult(1, false, 1.7, 35f), 0));
        }

        [Test] public void PlayerFactors_Level0_IsOne()
        {
            var f = Economy.PlayerFactors(T, 0, 0, 0);
            Assert.AreEqual(1f, f.Engine); Assert.AreEqual(1f, f.TopSpeed); Assert.AreEqual(1f, f.Tire);
        }

        [Test] public void PlayerFactors_Level10()
        {
            var f = Economy.PlayerFactors(T, 10, 10, 10);
            Assert.AreEqual(1.3439f, f.Engine, 0.001f);
            Assert.AreEqual(1.2190f, f.TopSpeed, 0.001f);
            Assert.AreEqual(1.2190f, f.Tire, 0.001f);
        }

        [Test] public void RivalFactors_UseRivalLevel_IncludingNegative()
        {
            Assert.AreEqual(0.8375f, Economy.RivalFactors(T, 1).Engine, 0.001f);   // −6
            Assert.AreEqual(1.0927f, Economy.RivalFactors(T, 4).Engine, 0.001f);   // 3
        }

        [Test] public void MoneyFormat_Short()
        {
            Assert.AreEqual("0", MoneyFormat.Short(0));
            Assert.AreEqual("950", MoneyFormat.Short(950));
            Assert.AreEqual("9999", MoneyFormat.Short(9999));
            Assert.AreEqual("12.5K", MoneyFormat.Short(12500));
            Assert.AreEqual("3.4M", MoneyFormat.Short(3400000));
            Assert.AreEqual("1.2B", MoneyFormat.Short(1200000000));
            Assert.AreEqual("1.0M", MoneyFormat.Short(999950));
            Assert.AreEqual("999.9K", MoneyFormat.Short(999949));
        }
    }
}
