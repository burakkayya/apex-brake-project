using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UI;

namespace ApexBrake.Tests.PlayMode
{
    /// <summary>Sahne akışı, ana ekran, alım, bölüm seçimi, yarış kurulumu ve ödülün tek kez işlenmesi (bellek içi kayıt).</summary>
    public sealed class GameFlowTests
    {
        sealed class MemStorage : ISaveStorage
        {
            public readonly Dictionary<string, string> Files = new Dictionary<string, string>();
            public int Writes;
            public bool Exists(string n) => Files.ContainsKey(n);
            public string Read(string n) => Files[n];
            public void Write(string n, string t) { Writes++; Files[n] = t; }
            public void Replace(string from, string to) { Files[to] = Files[from]; Files.Remove(from); }
            public void Delete(string n) => Files.Remove(n);
        }

        MemStorage _st;
        GameSession S => GameSession.Instance;

        [SetUp]
        public void SetUp()
        {
            _st = new MemStorage();
            GameSession.InitForTests(_st);
            RaceSetup.Clear();
            LanguageService.Set(LanguageService.Turkish);
        }

        static int _emptyCounter;

        /// <summary>Yüklenen oyun sahnelerini boşaltır: sonraki testler kendi nesnelerini temiz bir sahnede kurar.</summary>
        [UnityTearDown]
        public IEnumerator TearDown()
        {
            GameSession.ResetForTests();
            RaceSetup.Clear();
            Time.timeScale = 1f;
            var empty = SceneManager.CreateScene("FlowTestEmpty" + (++_emptyCounter));
            SceneManager.SetActiveScene(empty);
            for (int i = SceneManager.sceneCount - 1; i >= 0; i--)
            {
                var s = SceneManager.GetSceneAt(i);
                if (s != empty && s.isLoaded) yield return SceneManager.UnloadSceneAsync(s);
            }
            yield return null;
        }

        static IEnumerator Load(string scene)
        {
            var op = SceneManager.LoadSceneAsync(scene);
            while (!op.isDone) yield return null;
            yield return null;
        }

        static IEnumerator WaitScene(string scene, float timeout = 10f)
        {
            float t = 0f;
            while (SceneManager.GetActiveScene().name != scene && t < timeout) { t += Time.unscaledDeltaTime; yield return null; }
            yield return null;
        }

        [UnityTest]
        public IEnumerator Boot_WithExistingSession_DoesNotTouchDisk_ThenMain()
        {
            var before = GameSession.Instance;
            yield return Load(SceneFlow.Boot);
            yield return WaitScene(SceneFlow.Main);
            Assert.AreEqual(SceneFlow.Main, SceneManager.GetActiveScene().name);
            Assert.AreSame(before, GameSession.Instance, "oturum yeniden yüklenmedi");
            Assert.AreEqual(0, _st.Writes);
        }

        [UnityTest]
        public IEnumerator Main_BuyCard_UpdatesMoneyAndLevel_AndSaves()
        {
            S.State.Money = 500;
            yield return Load(SceneFlow.Main);
            var main = Object.FindAnyObjectByType<MainScreen>();
            long cost = Economy.UpgradeCost(S.Balance, 0);
            main.cards[0].button.onClick.Invoke();
            yield return null;
            Assert.AreEqual(500 - cost, S.State.Money);
            Assert.AreEqual(1, S.State.Level(UpgradeKind.Acceleration));
            float t = 0f;
            while (t < 1f) { t += Time.unscaledDeltaTime; yield return null; }   // para sayarak iner
            Assert.AreEqual(MoneyFormat.Short(500 - cost), main.moneyText.text);
            Assert.AreEqual("1 / 12", main.cards[0].levelText.text);
            Assert.IsTrue(SaveCodec.TryFromJson(_st.Files[SaveCodec.FileName], out var saved));
            Assert.AreEqual(500 - cost, saved.Money);
        }

        [UnityTest]
        public IEnumerator Main_DoubleTapSameFrame_BuysOnce()
        {
            S.State.Money = 500;
            yield return Load(SceneFlow.Main);
            var main = Object.FindAnyObjectByType<MainScreen>();
            long cost = Economy.UpgradeCost(S.Balance, 0);
            main.cards[1].button.onClick.Invoke();
            main.cards[1].button.onClick.Invoke();
            Assert.AreEqual(1, S.State.Level(UpgradeKind.TopSpeed));
            Assert.AreEqual(500 - cost, S.State.Money);
        }

        [UnityTest]
        public IEnumerator Main_CannotAfford_NoChange()
        {
            S.State.Money = 10;
            yield return Load(SceneFlow.Main);
            var main = Object.FindAnyObjectByType<MainScreen>();
            Assert.IsFalse(main.cards[2].Interactable);
            Assert.IsFalse(S.TryBuy(UpgradeKind.Tire));
            Assert.AreEqual(10, S.State.Money);
            Assert.AreEqual(0, S.State.Level(UpgradeKind.Tire));
        }

        [UnityTest]
        public IEnumerator LevelSelector_OnlyUnlockedPlayable_OldLevelsSelectable()
        {
            S.State.UnlockedLevel = 3;
            S.State.BestRank[0] = 1;
            S.SelectedLevel = 3;
            yield return Load(SceneFlow.Main);
            var main = Object.FindAnyObjectByType<MainScreen>();
            Assert.AreEqual(3, main.ViewLevel);
            main.Step(1);
            Assert.AreEqual(4, main.ViewLevel, "sonraki kilitli bölüm görülebilir");
            Assert.IsFalse(main.CanRace);
            Assert.AreEqual("KİLİTLİ", main.infoText.text);
            main.Step(1);
            Assert.AreEqual(4, main.ViewLevel, "daha ötesi yok");
            main.Step(-1); main.Step(-1); main.Step(-1);
            Assert.AreEqual(1, main.ViewLevel);
            Assert.IsTrue(main.CanRace);
            Assert.AreEqual(1, S.SelectedLevel);
            StringAssert.Contains("1.", main.infoText.text);
        }

        [UnityTest]
        public IEnumerator Race_UsesSelectedLevelAndUpgrades()
        {
            S.State.UnlockedLevel = 2;
            S.State.UpgradeLevels[0] = 4; S.State.UpgradeLevels[1] = 3; S.State.UpgradeLevels[2] = 2;
            SceneFlow.StartRace(S, 2);
            yield return WaitScene(SceneFlow.Race);
            yield return new WaitForSeconds(0.2f);
            var session = Object.FindAnyObjectByType<RaceSession>();
            Assert.AreEqual(2, session.Level);
            Assert.Greater(session.RaceToken, 0);
            Assert.AreEqual(LevelCatalog.Get(1, 2).LengthMeters, session.track.Path.TotalLength, 1f);
            var cls = Cars.Class(S.State.Car);
            Assert.AreSame(cls, session.race.Player.Class);
            Assert.AreEqual(S.State.Car, session.race.Player.Car);
            var pf = Progression.PlayerFactors(S.State, S.Balance);
            var player = session.race.Player.Motor.Upgrades;
            Assert.AreEqual(pf.Engine * (float)cls.Engine, player.Engine, 1e-4f);
            Assert.AreEqual(pf.TopSpeed * (float)cls.TopSpeed, player.TopSpeed, 1e-4f);
            Assert.AreEqual(pf.Tire * (float)cls.Tire, player.Tire, 1e-4f);
            Assert.AreEqual(pf.Energy * (float)cls.Energy, player.Energy, 1e-4f);
            var rival = Economy.FactorsForLevel(S.Balance, Economy.RivalLevel(S.Balance, 1, 2) - S.Balance.RivalSpread[3]); var botCls = session.race.Racers[4].Class;
            var prof = BotDriver.UpgradesFor(session.race.BotProfileFor(4));
            var bot = session.race.Racers[4].BaseUpgrades;
            Assert.AreEqual(rival.Engine * prof.Engine * (float)botCls.Engine, bot.Engine, 1e-4f);
            Assert.AreEqual(rival.Tire * prof.Tire * (float)botCls.Tire, bot.Tire, 1e-4f);
        }

        [UnityTest]
        public IEnumerator Race_WithoutSetup_RunsLevel1_NoReward()
        {
            yield return Load(SceneFlow.Race);
            var session = Object.FindAnyObjectByType<RaceSession>();
            Assert.AreEqual(1, session.Level);
            Assert.AreEqual(0, session.RaceToken);
            Assert.AreEqual(0, S.CommitRace(0, new RaceResult(1, false, 1, 50)));
            Assert.AreEqual(0, S.State.Money);
        }

        [UnityTest]
        public IEnumerator Settings_TogglesPersist_AndMuteMusic()
        {
            bool sound = GameSettings.SoundOn, music = GameSettings.MusicOn;
            try
            {
                yield return Load(SceneFlow.Main);
                var main = Object.FindAnyObjectByType<MainScreen>();
                main.OpenSettings();
                yield return null;
                Assert.IsTrue(main.Settings.IsOpen);
                GameSettings.SoundOn = false; GameSettings.MusicOn = false;
                Assert.IsFalse(GameSettings.SoundOn);
                Assert.AreEqual(0, PlayerPrefs.GetInt("set_sound", 1));
                main.Settings.Close();
                Assert.IsFalse(main.Settings.IsOpen);
            }
            finally { GameSettings.SoundOn = sound; GameSettings.MusicOn = music; }
        }

        [UnityTest]
        public IEnumerator Map_PicksUnlockedLevel_RejectsLocked()
        {
            S.State.UnlockedLevel = 3;
            S.SelectedLevel = 3;
            yield return Load(SceneFlow.Main);
            var main = Object.FindAnyObjectByType<MainScreen>();
            main.OpenMap();
            yield return null;
            Assert.IsTrue(main.Map.IsOpen);
            var pick = typeof(LevelMapPanel).GetMethod("Pick", BindingFlags.NonPublic | BindingFlags.Instance);
            pick.Invoke(main.Map, new object[] { 2 });
            Assert.AreEqual(2, main.ViewLevel);
            Assert.IsTrue(main.Map.IsOpen, "seçince harita açık kalır: yarış alttaki panelden başlar");
            pick.Invoke(main.Map, new object[] { 9 });
            Assert.AreEqual(2, main.ViewLevel, "kilitli bölüm seçilmez");
        }

        [UnityTest]
        public IEnumerator Worlds_LockedCannotOpen_OpenWorldShowsItsMap()
        {
            for (int i = 0; i < Progression.LevelsPerWorld; i++) S.State.Worlds[0].BestRank[i] = 1;
            S.State.Worlds[0].UnlockedLevel = Progression.LevelsPerWorld; S.State.Worlds[0].Completed = true;
            yield return Load(SceneFlow.Main);
            var main = Object.FindAnyObjectByType<MainScreen>();
            main.OpenWorlds();
            yield return null;
            main.Worlds.Sec(3);
            main.Worlds.OpenLevels();
            Assert.AreEqual(1, S.SelectedWorld, "önceki dünya bitmeden açılmaz");
            Assert.IsFalse(main.Map.IsOpen);
            main.Worlds.Sec(2);
            main.Worlds.OpenLevels();
            yield return null;
            Assert.AreEqual(2, S.SelectedWorld);
            Assert.IsTrue(main.Map.IsOpen);
            Assert.AreEqual(1, main.ViewLevel, "yeni dünya ilk bölümden başlar");
            Assert.AreEqual(2, main.garage.Dunya, "garaj yeni dünyada");
        }

        [UnityTest]
        public IEnumerator Win_LastLevel_IntroducesNewWorld_ThenStartsIt()
        {
            S.State.UnlockedLevel = Progression.LevelsPerWorld;
            for (int i = 0; i < Progression.LevelsPerWorld - 1; i++) S.State.BestRank[i] = 1;
            SceneFlow.StartRace(S, Progression.LevelsPerWorld);
            yield return WaitScene(SceneFlow.Race);
            yield return null;
            var panel = Object.FindAnyObjectByType<RewardPanel>();
            Complete(panel, new RaceResult(1, false, 1.0, 50f));
            Assert.IsTrue(panel.CanGoNext);
            panel.Next();
            yield return null;
            Assert.IsNotNull(panel.NewWorld, "yeni dünya tanıtılır");
            Assert.AreEqual(SceneFlow.Race, SceneManager.GetActiveScene().name);
            panel.NewWorld.Go();
            yield return null; yield return null;
            yield return WaitScene(SceneFlow.Race);
            yield return null;
            var session = Object.FindAnyObjectByType<RaceSession>();
            Assert.AreEqual(2, session.world);
            Assert.AreEqual(1, session.Level);
        }

        [UnityTest]
        public IEnumerator Pause_FreezesTime_ResumeRestores()
        {
            SceneFlow.StartRace(S, 2);
            yield return WaitScene(SceneFlow.Race);
            var race = Object.FindAnyObjectByType<RaceManager>();
            float t = 0f;
            while (race.State != RaceState.Racing && t < 8f) { t += Time.unscaledDeltaTime; yield return null; }
            var pause = Object.FindAnyObjectByType<PausePanel>();
            Assert.IsNotNull(pause);
            pause.Pause();
            Assert.IsTrue(pause.IsPaused);
            Assert.AreEqual(0f, Time.timeScale);
            Assert.IsTrue(AudioListener.pause);
            float d = race.Player.Distance;
            t = 0f; while (t < 0.3f) { t += Time.unscaledDeltaTime; yield return null; }
            Assert.AreEqual(d, race.Player.Distance, 0.01f, "duraklatmada araç ilerlemez");
            pause.Resume();
            t = 0f; while (t < 0.4f) { t += Time.unscaledDeltaTime; yield return null; }
            Assert.IsFalse(pause.IsPaused);
            Assert.AreEqual(1f, Time.timeScale);
            Assert.IsFalse(AudioListener.pause);
        }

        [UnityTest]
        public IEnumerator Race_PlayerStartsAtTheBack()
        {
            SceneFlow.StartRace(S, 2);
            yield return WaitScene(SceneFlow.Race);
            yield return null;
            var race = Object.FindAnyObjectByType<RaceManager>();
            Assert.AreEqual(RaceState.Countdown, race.State);
            Assert.AreEqual(race.Racers.Count, race.Player.Rank, "oyuncu en arkadan başlar");
            foreach (var e in race.Racers) if (!e.IsPlayer) Assert.Greater(e.Distance, race.Player.Distance);
        }

        static void Complete(RewardPanel p, RaceResult r) =>
            typeof(RewardPanel).GetMethod("OnCompleted", BindingFlags.NonPublic | BindingFlags.Instance).Invoke(p, new object[] { r });

        [UnityTest]
        public IEnumerator Reward_CommittedOnce_EvenIfPanelRebuilt()
        {
            SceneFlow.StartRace(S, 1);
            yield return WaitScene(SceneFlow.Race);
            yield return null;
            var panel = Object.FindAnyObjectByType<RewardPanel>();
            var r = new RaceResult(2, false, 1.0, 50f);
            Complete(panel, r);
            long money = S.State.Money;
            Assert.Greater(money, 0);
            Complete(panel, r);
            LanguageService.Set(LanguageService.English);   // yeniden çizim
            LanguageService.Set(LanguageService.Turkish);
            Assert.AreEqual(money, S.State.Money, "ikinci kez işlenmedi");
            Assert.AreEqual(1, panel.CommitCount);
        }

        [UnityTest]
        public IEnumerator Retry_SameScene_NewToken_SecondRewardAlsoCommitted()
        {
            SceneFlow.StartRace(S, 1);
            yield return WaitScene(SceneFlow.Race);
            yield return null;
            var panel = Object.FindAnyObjectByType<RewardPanel>();
            var ilk = Object.FindAnyObjectByType<RaceSession>(); long t1 = ilk.RaceToken;
            Complete(panel, new RaceResult(3, false, 1.0, 50f));
            long m1 = S.State.Money;
            S.State.UpgradeLevels[0] = 5;
            panel.Retry();
            yield return null;
            var session2 = Object.FindAnyObjectByType<RaceSession>();
            Assert.AreSame(ilk, session2, "sahne yeniden yüklenmez");
            Assert.IsFalse(panel.IsOpen);
            Assert.AreEqual(RaceState.Countdown, session2.race.State);
            Assert.AreEqual(Progression.PlayerFactors(S.State, S.Balance).Engine * (float)Cars.Class(S.State.Car).Engine, session2.race.Player.Motor.Upgrades.Engine, 1e-4f, "yeni yükseltme hemen geçerli");
            Assert.AreNotEqual(t1, session2.RaceToken, "yeni yarış kimliği");
            Complete(Object.FindAnyObjectByType<RewardPanel>(), new RaceResult(3, false, 1.0, 50f));
            Assert.Greater(S.State.Money, m1, "ikinci yarışın ödülü de işlendi");
        }

        [UnityTest]
        public IEnumerator Tutorial_Level1_FirstTime_SlowMoUntilBrake_ThenDone()
        {
            SceneFlow.StartRace(S, 1);
            yield return WaitScene(SceneFlow.Race);
            yield return null; yield return null;
            var tut = Object.FindAnyObjectByType<TutorialDirector>();
            Assert.IsTrue(tut.Active, "ilk kez bölüm 1: öğretici açık");
            StringAssert.Contains("fren", tut.CurrentHint);
            float t = 0f;
            while (!tut.SlowMotion && t < 40f) { t += Time.unscaledDeltaTime; yield return null; }
            var yaris = tut.session.race;
            Assert.IsTrue(tut.SlowMotion, $"ilk viraj öncesi ağır çekim (otomatik sürücü {yaris.playerAutopilot}, durum {yaris.State}, yer {yaris.Player.Distance:0} m, ipucu '{tut.CurrentHint}', açık {tut.enabled})");
            Assert.AreEqual(0.3f, Time.timeScale, 1e-3f);
            StringAssert.Contains("frenle", tut.CurrentHint);
            var input = Object.FindAnyObjectByType<TouchBrakeInput>();
            input.ForceBrake = true;
            yield return null; yield return null;
            Assert.AreEqual(0.3f, Time.timeScale, 1e-3f, "bir anlık dokunuş (kaydırmanın başı) fren sayılmaz");
            yield return new WaitForSecondsRealtime(0.4f);
            input.ForceBrake = false;
            Assert.AreEqual(1f, Time.timeScale, 1e-3f, "frene basınca normal hız");
            StringAssert.Contains("bırak", tut.CurrentHint);
            typeof(RaceSession).GetMethod("Complete", BindingFlags.NonPublic | BindingFlags.Instance).Invoke(Object.FindAnyObjectByType<RaceSession>(), null);
            Assert.IsTrue(S.State.TutorialDone, "yarış bitince öğretici tamam");
        }

        /// <summary>Fren bırakılınca ve vites değişince kamera anlık sıçramaz: görüş açısı ve kameranın yeri kareden kareye yumuşak değişir.</summary>
        [UnityTest]
        public IEnumerator Camera_EasesAfterBrakeRelease_WithoutJolt()
        {
            S.State.TutorialDone = true;
            SceneFlow.StartRace(S, 1);
            yield return WaitScene(SceneFlow.Race);
            yield return null; yield return null;
            var race = Object.FindAnyObjectByType<RaceSession>().race; var rig = Object.FindAnyObjectByType<ChaseCameraRig>(); var cam = rig.GetComponent<Camera>();
            race.SetPlayerAutopilot(true); race.Player.Bot.Begin(7u);
            float fov = 0f, geri = 0f, dFov = 0f, dGeri = 0f, enFov = 0f, enGeri = 0f, t = 0f; int birak = 0, kare = 0; bool fren = false;
            Time.captureDeltaTime = 1f / 60f;
            try
            {
                while (t < 45f && birak < 3 && !race.Player.IsOut && !race.Player.Finished)
                {
                    yield return null; if (race.State != RaceState.Racing) continue; t += Time.deltaTime;
                    var m = race.Player.Motor; if (fren && !m.Brake) birak++; fren = m.Brake;
                    float g = Vector3.Dot(cam.transform.position - m.transform.position, m.transform.forward), f = cam.fieldOfView;
                    if (++kare > 3) { enFov = Mathf.Max(enFov, Mathf.Abs(f - fov - dFov)); enGeri = Mathf.Max(enGeri, Mathf.Abs(g - geri - dGeri)); }
                    dFov = kare > 1 ? f - fov : 0f; dGeri = kare > 1 ? g - geri : 0f; fov = f; geri = g;
                }
            }
            finally { Time.captureDeltaTime = 0f; }
            Debug.Log($"[Kamera] {birak} bırakma, {t:0.0} sn; bir karede en çok görüş açısı {enFov:0.00} derece, uzaklık {enGeri:0.000} m");
            Assert.GreaterOrEqual(birak, 2, "yarışta fren yapılıp bırakıldı"); Assert.Less(enFov, .5f, "görüş açısı tek karede sıçramaz");
        }

        /// <summary>Kısa bir fren dokunuşunda kamera yukarı sıçramaz; uzun frende yine yükselip virajı gösterir.</summary>
        [UnityTest]
        public IEnumerator Camera_ShortBrakeTap_BarelyRises_LongBrakeStillRises()
        {
            S.State.TutorialDone = true; var sonuc = new List<string>(); float[] sure = { .12f, .25f, 1.1f }, yuk = new float[3], hiz = new float[3];
            for (int i = 0; i < 3; i++)
            {
                SceneFlow.StartRace(S, 1);
                yield return i == 0 ? WaitScene(SceneFlow.Race) : null; yield return null; yield return null;
                if (i > 0) { yield return Load(SceneFlow.Race); yield return null; }
                var race = Object.FindAnyObjectByType<RaceSession>().race; var cam = Object.FindAnyObjectByType<ChaseCameraRig>().transform; var input = Object.FindAnyObjectByType<TouchBrakeInput>();
                Time.captureDeltaTime = 1f / 60f;
                try
                {
                    float t = 0f; while (t < 2.2f) { yield return null; if (race.State == RaceState.Racing) t += Time.deltaTime; }
                    float Y() => cam.position.y - race.Player.Motor.transform.position.y;
                    float bas = Y(), once = bas; input.ForceBrake = true;
                    for (t = 0f; t < 1.6f; t += Time.deltaTime) { if (t >= sure[i]) input.ForceBrake = false; yield return null; float y = Y(); yuk[i] = Mathf.Max(yuk[i], y - bas); hiz[i] = Mathf.Max(hiz[i], (y - once) / Time.deltaTime); once = y; }
                }
                finally { Time.captureDeltaTime = 0f; input.ForceBrake = false; }
                sonuc.Add($"{sure[i]:0.00} sn fren: +{yuk[i]:0.00} m, en hızlı {hiz[i]:0.0} m/sn");
            }
            Debug.Log("[Kamera] " + string.Join(" | ", sonuc));
            Assert.Less(yuk[0], .15f, "dokunuşta kamera yerinde kalır"); Assert.Less(yuk[1], .45f, "kısa frende hafif yükselir"); Assert.Greater(yuk[2], 1.3f, "uzun frende viraj görünür");
        }

        [UnityTest]
        public IEnumerator Tutorial_NotShown_WhenDone()
        {
            S.State.TutorialDone = true;
            SceneFlow.StartRace(S, 1);
            yield return WaitScene(SceneFlow.Race);
            yield return null; yield return null;
            Assert.IsFalse(Object.FindAnyObjectByType<TutorialDirector>().Active);
        }

        [UnityTest]
        public IEnumerator Win_UnlocksNext_ShowsNextButton()
        {
            SceneFlow.StartRace(S, 1);
            yield return WaitScene(SceneFlow.Race);
            yield return null;
            var panel = Object.FindAnyObjectByType<RewardPanel>();
            Complete(panel, new RaceResult(1, false, 1.0, 50f));
            Assert.AreEqual(2, S.State.UnlockedLevel);
            Assert.AreEqual(2, S.SelectedLevel, "yeni bölüm seçili");
            Assert.IsTrue(panel.IsOpen);
            Assert.IsTrue(panel.CanGoNext);
            Assert.AreEqual("Yeni bölüm açıldı!", panel.unlockedText.text);
            Assert.AreEqual(Economy.Reward(S.Balance, 1, 1, new RaceResult(1, false, 1.0, 50f), 0), panel.LastReward);
        }

        [UnityTest]
        public IEnumerator Cars_LockedShownButNotRaced_WonCarSelectable()
        {
            yield return Load(SceneFlow.Main);
            var main = Object.FindAnyObjectByType<MainScreen>();
            Assert.AreEqual(Cars.Id(1, 0), main.ViewCar);
            main.StepCar(1);
            Assert.AreEqual(Cars.Id(1, 1), main.ViewCar);
            Assert.IsFalse(main.CanRace, "kazanılmamış arabayla yarışılmaz");
            Assert.AreEqual(Cars.Id(1, 0), S.SelectedCar);
            StringAssert.Contains("4. bölümü kazan", main.carInfo.text);
            S.State.BestRank[Cars.SecondAt - 1] = 1;
            main.ShowCar(Cars.Id(1, 1));
            Assert.IsTrue(main.CanRace);
            Assert.AreEqual(Cars.Id(1, 1), S.SelectedCar);
            Assert.AreEqual(Cars.Id(1, 1), main.garage.ArabaNo);
        }

        [UnityTest]
        public IEnumerator Boss_IsDuel_WinGivesItsCar()
        {
            S.State.UnlockedLevel = Progression.LevelsPerWorld;
            SceneFlow.StartRace(S, Progression.LevelsPerWorld);
            yield return WaitScene(SceneFlow.Race);
            yield return null;
            var session = Object.FindAnyObjectByType<RaceSession>();
            Assert.IsTrue(session.Duel);
            Assert.AreEqual(2, session.race.Racers.Count);
            Assert.AreEqual(Rivals.Get(1, 0).Name, session.race.Racers[1].Name);
            Assert.AreEqual(Cars.Id(1, Cars.BossSlot), session.race.Racers[1].Car);
            var panel = Object.FindAnyObjectByType<RewardPanel>();
            Complete(panel, new RaceResult(1, false, 1.0, 50f, Goals.Win));
            Assert.AreEqual(Cars.Id(1, Cars.BossSlot), panel.NewCar);
            Assert.IsTrue(Cars.Owned(S.State, panel.NewCar));
        }

        [UnityTest]
        public IEnumerator Daily_SpendsTry_EqualPower_PaysMedal()
        {
            var g = S.DailyTrack; long para = S.State.Money;
            Assert.AreEqual(Daily.TriesPerDay, S.DailyTries);
            Assert.IsTrue(SceneFlow.StartDaily(S));
            Assert.AreEqual(Daily.TriesPerDay - 1, S.DailyTries, "hak yarış başlarken harcanır");
            yield return WaitScene(SceneFlow.Race);
            yield return null;
            var session = Object.FindAnyObjectByType<RaceSession>();
            Assert.AreEqual(g.World, session.world); Assert.AreEqual(g.Level, session.Level); Assert.AreEqual(g.Car, session.race.Player.Car);
            var f = Daily.Factors(S.Balance); Assert.AreEqual(f.Engine, session.PlayerPower.Engine, 1e-4f);
            var panel = Object.FindAnyObjectByType<RewardPanel>();
            Complete(panel, new RaceResult(2, false, 1.0, g.Gold - 1f));
            Assert.AreEqual(3, S.DailyMedal); Assert.AreEqual(1, S.DailyStreak); Assert.Greater(S.State.Money, para);
            Assert.IsFalse(panel.CanGoNext);
            panel.Retry(); yield return null;
            Assert.AreEqual(Daily.TriesPerDay - 2, S.DailyTries);
        }

        [UnityTest]
        public IEnumerator StuckCar_IsOut_SoRaceNeverHangs()
        {
            SceneFlow.StartRace(S, 1);
            yield return WaitScene(SceneFlow.Race);
            var race = Object.FindAnyObjectByType<RaceManager>(); float t = 0f;
            while (race.State != RaceState.Racing && t < 8f) { t += Time.unscaledDeltaTime; yield return null; }
            yield return new WaitForSeconds(1f);
            var e = race.Racers[4]; e.Motor.Body.constraints = RigidbodyConstraints.FreezeAll; Time.timeScale = 3f;
            yield return new WaitForSeconds(RaceManager.StuckSeconds + 1f);
            Assert.IsTrue(e.IsOut); Assert.AreEqual(OutReason.Stuck, e.OutReason);
        }
    }
}
