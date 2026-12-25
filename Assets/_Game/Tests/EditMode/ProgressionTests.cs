using System;
using System.Collections.Generic;
using NUnit.Framework;
using ApexBrake.Game;

namespace ApexBrake.Tests.EditMode
{
    public class ProgressionTests
    {
        static readonly BalanceTable T = new BalanceTable();
        static RaceResult Win => new RaceResult(1, false, 1.0, 50f);

        [Test] public void NewState_Defaults()
        {
            var s = new GameState();
            Assert.AreEqual(0, s.Money); Assert.AreEqual(1, s.UnlockedLevel); Assert.AreEqual(1, s.World);
            Assert.IsFalse(s.WorldCompleted); Assert.AreEqual(4, s.UpgradeLevels.Length); Assert.AreEqual(10, s.BestRank.Length);
            Assert.AreEqual("", s.Language);
        }

        [Test] public void TryBuy_DeductsAndRaises()
        {
            var s = new GameState { Money = 100 };
            Assert.IsTrue(Progression.TryBuy(s, T, UpgradeKind.Acceleration));
            Assert.AreEqual(10, s.Money); Assert.AreEqual(1, s.Level(UpgradeKind.Acceleration));
        }

        [Test] public void TryBuy_NotEnough_ChangesNothing()
        {
            var s = new GameState { Money = 89 };
            Assert.IsFalse(Progression.TryBuy(s, T, UpgradeKind.TopSpeed));
            Assert.AreEqual(89, s.Money); Assert.AreEqual(0, s.Level(UpgradeKind.TopSpeed));
        }

        [Test] public void TryBuy_SecondTime_PaysHigherPrice()
        {
            var s = new GameState { Money = 1000 };
            Progression.TryBuy(s, T, UpgradeKind.Tire);
            long after1 = s.Money;
            Progression.TryBuy(s, T, UpgradeKind.Tire);
            Assert.AreEqual(1000 - 90, after1);
            Assert.AreEqual(after1 - Economy.UpgradeCost(T, 1), s.Money);
        }

        [Test] public void TryBuy_ExactMoney_LeavesZero()
        {
            var s = new GameState { Money = 90 };
            Assert.IsTrue(Progression.TryBuy(s, T, UpgradeKind.Energy));
            Assert.AreEqual(0, s.Money);
        }

        [Test] public void TryBuy_AtMaxLevel_Fails()
        {
            var s = new GameState { Money = long.MaxValue };
            s.UpgradeLevels[0] = BalanceTable.MaxUpgradeLevel;
            Assert.IsFalse(Progression.TryBuy(s, T, UpgradeKind.Acceleration));
            Assert.AreEqual(BalanceTable.MaxUpgradeLevel, s.UpgradeLevels[0]);
        }

        [Test] public void CanPlay_OldLevels_Yes_LockedLevels_No()
        {
            var s = new GameState { UnlockedLevel = 3 };
            Assert.IsTrue(Progression.CanPlay(s, 1)); Assert.IsTrue(Progression.CanPlay(s, 3));
            Assert.IsFalse(Progression.CanPlay(s, 4)); Assert.IsFalse(Progression.CanPlay(s, 0));
        }

        [Test] public void Win_CurrentLevel_UnlocksNext()
        {
            var s = new GameState();
            long r = Progression.ApplyRaceResult(s, T, 1, Win);
            Assert.AreEqual(2, s.UnlockedLevel); Assert.AreEqual(60, r); Assert.AreEqual(60, s.Money); Assert.AreEqual(50000, s.BestTime[0]);
        }

        [Test] public void Win_OldLevel_PaysButDoesNotUnlock()
        {
            var s = new GameState { UnlockedLevel = 3 };
            Assert.Greater(Progression.ApplyRaceResult(s, T, 1, Win), 0);
            Assert.AreEqual(3, s.UnlockedLevel);
        }

        [Test] public void SecondPlace_DoesNotUnlock()
        {
            var s = new GameState();
            Progression.ApplyRaceResult(s, T, 1, new RaceResult(2, false, 1.0, 50f));
            Assert.AreEqual(1, s.UnlockedLevel); Assert.AreEqual(2, s.BestRank[0]);
        }

        [Test] public void Out_DoesNotUnlock()
        {
            var s = new GameState();
            Progression.ApplyRaceResult(s, T, 1, new RaceResult(1, true, 0.5, 20f));
            Assert.AreEqual(1, s.UnlockedLevel); Assert.AreEqual(0, s.BestRank[0]);
        }

        [Test] public void Win_Level10_SetsWorldCompleted_StaysAt10()
        {
            var s = new GameState { UnlockedLevel = 10 };
            Progression.ApplyRaceResult(s, T, 10, Win);
            Assert.AreEqual(10, s.UnlockedLevel); Assert.IsTrue(s.WorldCompleted);
        }

        [Test] public void BestRank_KeepsBest()
        {
            var s = new GameState();
            Progression.ApplyRaceResult(s, T, 1, new RaceResult(3, false, 1.0, 50f));
            Progression.ApplyRaceResult(s, T, 1, new RaceResult(2, false, 1.0, 50f));
            Progression.ApplyRaceResult(s, T, 1, new RaceResult(4, false, 1.0, 50f));
            Assert.AreEqual(2, s.BestRank[0]);
        }

        // ---- 17 dünya ----

        [Test] public void NextWorld_OpensOnlyWhenPreviousCompleted()
        {
            var s = new GameState();
            Assert.IsTrue(Progression.WorldOpen(s, 1)); Assert.IsFalse(Progression.WorldOpen(s, 2)); Assert.IsFalse(Progression.CanPlay(s, 2, 1));
            s.UnlockedLevel = 10;
            Progression.ApplyRaceResult(s, T, 10, Win);
            Assert.IsTrue(Progression.WorldOpen(s, 2)); Assert.IsTrue(Progression.CanPlay(s, 2, 1)); Assert.IsFalse(Progression.CanPlay(s, 2, 2));
            Assert.IsFalse(Progression.WorldOpen(s, 3)); Assert.IsFalse(Progression.WorldOpen(s, 0)); Assert.IsFalse(Progression.WorldOpen(s, 18));
        }

        [Test] public void Next_GoesThroughLevels_ThenWorlds_ThenEnds()
        {
            var s = new GameState();
            Assert.AreEqual((0, 0), Progression.Next(s, 1, 1), "kazanmadan ileri yok");
            Progression.ApplyRaceResult(s, T, 1, Win);
            Assert.AreEqual((1, 2), Progression.Next(s, 1, 1));
            foreach (var w in s.Worlds) { w.Completed = true; w.UnlockedLevel = 10; }
            Assert.AreEqual((2, 1), Progression.Next(s, 1, 10));
            Assert.AreEqual((0, 0), Progression.Next(s, s.Worlds.Length, 10), "son dünyadan sonrası yok");
        }

        [Test] public void NewWorld_KeepsUpgradesCarAndMoney()
        {
            var s = new GameState { Money = 700, UpgradeLevels = new[] { 5, 4, 3, 6 }, Car = 2 };
            s.World = 2;
            Assert.AreEqual(new[] { 5, 4, 3, 6 }, s.UpgradeLevels); Assert.AreEqual(700, s.Money); Assert.AreEqual(2, s.Car); Assert.AreEqual(1, s.UnlockedLevel);
        }

        [Test] public void Stars_AddUp_AndPayOnce()
        {
            var s = new GameState();
            Assert.AreEqual(80, Progression.ApplyRaceResult(s, T, 1, new RaceResult(1, false, 1.0, 50f, Goals.Win)));
            Assert.AreEqual(100, Progression.ApplyRaceResult(s, T, 1, new RaceResult(1, false, 1.0, 49f, Goals.Win | Goals.Time | Goals.Task)));
            Assert.AreEqual(60, Progression.ApplyRaceResult(s, T, 1, new RaceResult(1, false, 1.0, 51f, Goals.All)));
            Assert.AreEqual(3, s.Worlds[0].StarCount); Assert.AreEqual(49000, s.BestTime[0]);
            Progression.ApplyRaceResult(s, T, 2, new RaceResult(1, true, 0.3, 10f, Goals.All)); Assert.AreEqual(0, s.Stars[1], "oyun dışı kalana yıldız yok");
        }
    }

    public class SaveCodecTests
    {
        sealed class MemStorage : ISaveStorage
        {
            public readonly Dictionary<string, string> Files = new Dictionary<string, string>();
            public bool FailWrite, FailReplace;
            public readonly List<string> Log = new List<string>();
            public bool Exists(string n) => Files.ContainsKey(n);
            public string Read(string n) => Files[n];
            public void Write(string n, string t)
            {
                Log.Add("write " + n);
                if (FailWrite) { Files[n] = t.Substring(0, t.Length / 2); throw new System.IO.IOException("disk"); }
                Files[n] = t;
            }
            public void Replace(string from, string to)
            {
                Log.Add("replace " + from + " " + to);
                if (FailReplace) throw new System.IO.IOException("disk");
                Files[to] = Files[from]; Files.Remove(from);
            }
            public void Delete(string n) => Files.Remove(n);
        }

        static GameState Rich() => new GameState
        {
            Money = 12345, UnlockedLevel = 4, WorldCompleted = false, UpgradeLevels = new[] { 3, 2, 1, 5 },
            Language = "tr", RacesPlayed = 17, Stars = new[] { 7, 1, 0, 0, 0, 0, 0, 0, 0, 0 }, BestTime = new[] { 41250, 52000, 0, 0, 0, 0, 0, 0, 0, 0 },
            Daily = new DailyState { Key = 20261225, Tries = 2, BestTime = 40100, Medal = 2, Streak = 5, StreakKey = 20261225, PassKey = 20261220 }, BestRank = new[] { 1, 1, 2, 4, 0, 0, 0, 0, 0, 0 },
        };

        [Test] public void RoundTrip_AllFields()
        {
            Assert.IsTrue(SaveCodec.TryFromJson(SaveCodec.ToJson(Rich()), out var s));
            Assert.AreEqual(12345, s.Money); Assert.AreEqual(4, s.UnlockedLevel); Assert.AreEqual(new[] { 3, 2, 1, 5 }, s.UpgradeLevels);
            Assert.AreEqual("tr", s.Language); Assert.AreEqual(17, s.RacesPlayed); Assert.AreEqual(Rich().BestRank, s.BestRank);
            Assert.AreEqual(Rich().Stars, s.Stars); Assert.AreEqual(Rich().BestTime, s.BestTime); Assert.AreEqual(Rich().Daily.ToArray(), s.Daily.ToArray());
        }

        [Test] public void Load_NoFile_New()
        {
            var s = SaveCodec.Load(new MemStorage());
            Assert.AreEqual(0, s.Money); Assert.AreEqual(1, s.UnlockedLevel);
        }

        [Test] public void Load_Corrupt_BacksUpAndNew()
        {
            var st = new MemStorage();
            st.Files[SaveCodec.FileName] = "{\"Money\":12";
            var s = SaveCodec.Load(st);
            Assert.AreEqual(0, s.Money);
            Assert.AreEqual("{\"Money\":12", st.Files[SaveCodec.BackupName]);
            Assert.IsFalse(st.Exists(SaveCodec.FileName));
        }

        [Test] public void Load_NegativeMoney_IsCorrupt()
        {
            Assert.IsFalse(SaveCodec.TryFromJson(SaveCodec.ToJson(Rich()).Replace("\"Money\":12345", "\"Money\":-5"), out _));
        }

        [Test] public void Load_WrongArrayLengths_IsCorrupt()
        {
            Assert.IsFalse(SaveCodec.TryFromJson(SaveCodec.ToJson(Rich()).Replace("[3,2,1,5]", "[3,2,1]"), out _));
        }

        [Test] public void Load_FutureVersion_IsCorrupt()
        {
            Assert.IsFalse(SaveCodec.TryFromJson(SaveCodec.ToJson(Rich()).Replace("\"Version\":2", "\"Version\":3"), out _));
        }

        [Test] public void Load_UnknownField_Ignored()
        {
            var json = SaveCodec.ToJson(Rich()).Replace("{\"Version\"", "{\"Extra\":[1,{\"a\":\"b\"}],\"Version\"");
            Assert.IsTrue(SaveCodec.TryFromJson(json, out var s));
            Assert.AreEqual(12345, s.Money);
        }

        [Test] public void Load_OnlyTempExists_Recovers()
        {
            var st = new MemStorage();
            st.Files[SaveCodec.TempName] = SaveCodec.ToJson(Rich());
            Assert.AreEqual(12345, SaveCodec.Load(st).Money);
        }

        [Test] public void Save_WritesTempThenReplaces()
        {
            var st = new MemStorage();
            SaveCodec.Save(st, Rich());
            CollectionAssert.AreEqual(new[] { "write save.tmp", "replace save.tmp save.json" }, st.Log);
            Assert.AreEqual(12345, SaveCodec.Load(st).Money);
        }

        [Test] public void Save_FailureMidWrite_OldSaveIntact()
        {
            var st = new MemStorage();
            SaveCodec.Save(st, Rich());
            st.FailWrite = true;
            var newer = Rich(); newer.Money = 99999;
            Assert.Throws<System.IO.IOException>(() => SaveCodec.Save(st, newer));
            st.FailWrite = false;
            Assert.AreEqual(12345, SaveCodec.Load(st).Money);
        }

        [Test] public void TutorialDone_RoundTrips_AndOldSaveWithoutIt_Loads()
        {
            var s = Rich(); s.TutorialDone = true;
            Assert.IsTrue(SaveCodec.TryFromJson(SaveCodec.ToJson(s), out var r));
            Assert.IsTrue(r.TutorialDone);
            var old = SaveCodec.ToJson(Rich()).Replace("\"TutorialDone\":false,", "");
            StringAssert.DoesNotContain("TutorialDone", old);
            Assert.IsTrue(SaveCodec.TryFromJson(old, out var o), "eski kayıt açılır");
            Assert.IsFalse(o.TutorialDone);
        }

        [Test] public void Worlds_RoundTrip()
        {
            var s = Rich(); s.UnlockedLevel = 10; s.WorldCompleted = true; s.Car = Cars.Id(2, 0); s.World = 2; s.UnlockedLevel = 3; s.BestRank[0] = 1; s.UpgradeLevels[1] = 4;
            Assert.IsTrue(SaveCodec.TryFromJson(SaveCodec.ToJson(s), out var r));
            Assert.AreEqual(2, r.World); Assert.AreEqual(3, r.UnlockedLevel); Assert.AreEqual(new[] { 3, 4, 1, 5 }, r.UpgradeLevels); Assert.IsTrue(Progression.WorldOpen(r, 2)); Assert.AreEqual(5, r.Car);
            r.World = 1;
            Assert.AreEqual(10, r.UnlockedLevel); Assert.IsTrue(r.WorldCompleted); Assert.AreEqual(Rich().BestRank, r.BestRank);
        }

        const string V1 = "{\"Version\":1,\"Money\":98000,\"UnlockedLevel\":3,\"WorldCompleted\":false,\"UpgradeLevels\":[14,12,9,20],\"BestRank\":[1,1,2,0,0,0,0,0,0,0],\"Language\":\"tr\",\"RacesPlayed\":61,\"TutorialDone\":true,\"World\":2,\"Worlds\":[[1,10,1,30,28,26,1,1,1,1,1,1,1,1,1,1]]}";

        [Test] public void OldSave_KeepsProgress_AndMovesToTheNewScale()
        {
            Assert.IsTrue(SaveCodec.TryFromJson(V1, out var s));
            Assert.AreEqual(2, s.World); Assert.AreEqual(3, s.UnlockedLevel); Assert.IsTrue(s.Worlds[0].Completed); Assert.IsTrue(s.TutorialDone); Assert.AreEqual(61, s.RacesPlayed);
            Assert.AreEqual(10, s.Worlds[0].StarCount); Assert.AreEqual(2, s.Worlds[1].StarCount); Assert.IsTrue(Cars.Owned(s, 4), "eski patron yenilmiş sayılır");
            Assert.AreEqual(new[] { 9, 9, 6, 8 }, s.UpgradeLevels, "alınan yükseltmeler aynı güçte taşınır; Gelir'in yerine gelen Enerji ortalama seviyede"); Assert.LessOrEqual(s.Money, 10 * Economy.LevelBaseReward(new BalanceTable(), 2, 3));
            Assert.IsTrue(SaveCodec.TryFromJson(SaveCodec.ToJson(s), out var r)); Assert.AreEqual(GameState.CurrentVersion, r.Version); Assert.AreEqual(s.Money, r.Money);
        }

        [Test] public void BadWorldsAndUnknownCars()
        {
            var json = SaveCodec.ToJson(Rich());
            Assert.IsFalse(SaveCodec.TryFromJson(json.Replace("\"World\":1", "\"World\":18"), out _));
            int w = json.IndexOf("\"Worlds\":[", StringComparison.Ordinal) + 10; string ic = json.Substring(w + 1, json.Length - w - 3);
            Assert.IsFalse(SaveCodec.TryFromJson(json.Substring(0, w) + "[" + ic + "," + ic + "]}", out _), "aynı dünya iki kez yazılamaz");
            Assert.IsTrue(SaveCodec.TryFromJson(json.Replace("\"Car\":0", "\"Car\":40"), out var s)); Assert.AreEqual(0, s.Car, "sahip olunmayan araba ilk arabaya döner");
        }

        [Test] public void LargeMoney_RoundTrips()
        {
            var s = Rich(); s.Money = long.MaxValue - 3;
            Assert.IsTrue(SaveCodec.TryFromJson(SaveCodec.ToJson(s), out var r));
            Assert.AreEqual(long.MaxValue - 3, r.Money);
        }
    }
}
