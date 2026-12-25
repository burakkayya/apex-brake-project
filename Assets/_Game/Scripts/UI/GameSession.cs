using System;
using System.Collections.Generic;
using UnityEngine;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.Racing;

namespace ApexBrake.UI
{
    /// <summary>İşlenen yarışın getirdikleri (sonuç ekranı gösterir).</summary>
    public struct RaceOutcome
    {
        public long Reward;
        public bool LevelUnlocked, WorldUnlocked, Record;
        /// <summary>Son dünya da bitti (açılacak yeni dünya yok).</summary>
        public bool AllDone;
        /// <summary>Bu yarıştan önce alınmış hedefler (<see cref="Goals"/> bitleri) ve günün pistinde önceki madalya.</summary>
        public int StarsBefore, MedalBefore;
        /// <summary>Yarışla kazanılan araba (−1 = yok).</summary>
        public int NewCar;
        /// <summary>Yarışla kazanılan bütün arabalar (patron galibiyeti yıldız arabasını da açabilir); yoksa null.</summary>
        public System.Collections.Generic.List<int> NewCars;
    }

    /// <summary>
    /// Oyun oturumu: kayıtlı durum, denge tablosu, seçili bölüm ve araba. Alım (aynı karede ikinci dokunuş reddedilir), yarış başlatma
    /// (yeni yarış kimliği) ve yarış sonucunu işleme (aynı kimlik ikinci kez işlenmez) burada; her değişiklik kaydedilir.
    /// </summary>
    public sealed class GameSession
    {
        public static GameSession Instance { get; private set; }

        public GameState State { get; }
        public BalanceTable Balance { get; }
        public event Action Changed;
        /// <summary>Son işlenen yarışın getirdikleri.</summary>
        public RaceOutcome Outcome { get; private set; }

        readonly ISaveStorage _storage;
        readonly Dictionary<long, (int world, int level)> _raceLevels = new Dictionary<long, (int, int)>();
        readonly Dictionary<long, DailyTrack> _dailyRaces = new Dictionary<long, DailyTrack>();
        readonly HashSet<long> _committed = new HashSet<long>();
        int _lastBuyFrame = -1;
        int _selected;

        GameSession(ISaveStorage storage, GameState state, BalanceTable balance)
        {
            _storage = storage; State = state; Balance = balance;
            _selected = Math.Max(1, Math.Min(state.UnlockedLevel, Progression.LevelsPerWorld));
            if (!Cars.Owned(state, state.Car)) state.Car = Cars.Id(1, 0);
            IzKaydi.Depo = storage;
        }

        public static GameSession Init(ISaveStorage storage)
        {
            Instance = new GameSession(storage, SaveCodec.Load(storage), new BalanceTable());
            return Instance;
        }

        internal static void InitForTests(ISaveStorage storage) => Init(storage);
        internal static void ResetForTests() => Instance = null;

        /// <summary>Seçili bölüm; yalnızca oynanabilir bölümler kabul edilir.</summary>
        public int SelectedLevel
        {
            get => _selected;
            set { if (Progression.CanPlay(State, value) && value != _selected) { _selected = value; Changed?.Invoke(); } }
        }

        /// <summary>Seçili dünya; yalnızca açık dünyalar kabul edilir. Değişince o dünyanın en ileri bölümü seçilir.</summary>
        public int SelectedWorld
        {
            get => State.World;
            set
            {
                if (value == State.World || !Progression.WorldOpen(State, value)) return;
                State.World = value;
                _selected = Math.Min(State.UnlockedLevel, Progression.LevelsPerWorld);
                Save();
                Changed?.Invoke();
            }
        }

        /// <summary>Sürülen araba; yalnızca kazanılmış arabalar kabul edilir.</summary>
        public int SelectedCar
        {
            get => State.Car;
            set { if (value == State.Car || !Cars.Owned(State, value)) return; State.Car = value; Save(); Changed?.Invoke(); }
        }

        // ---- günün pisti ----
        static int Today => Daily.Key(RaceSession.Today());
        public DailyTrack DailyTrack { get { if (_gun.Key != Today) _gun = Daily.Track(Balance, RaceSession.Today()); return _gun; } }
        DailyTrack _gun;
        public int DailyTries => Daily.TriesLeft(State.Daily, Today);
        public int DailyStreak => Daily.CurrentStreak(State.Daily, Today);
        /// <summary>Bugünkü madalya ve en iyi süre (ms); bugün oynanmadıysa 0.</summary>
        public int DailyMedal => State.Daily.Key == Today ? State.Daily.Medal : 0;
        public int DailyBest => State.Daily.Key == Today ? State.Daily.BestTime : 0;

        /// <summary>Günün pistinde bir hak harcar ve yarış kimliği döner; hak kalmadıysa 0.</summary>
        public long BeginDaily()
        {
            var g = DailyTrack; if (!Daily.Begin(State.Daily, g.Key)) return 0;
            State.RacesPlayed++; long token = State.RacesPlayed; _dailyRaces[token] = g; Save(); return token;
        }

        public PhysicsFactors PlayerFactors => Progression.PlayerFactors(State, Balance);

        /// <summary>Seçili bölüm için yeni yarış: RacesPlayed artar, kaydedilir, yarış kimliği döner.</summary>
        public long BeginRace()
        {
            State.RacesPlayed++;
            long token = State.RacesPlayed;
            _raceLevels[token] = (State.World, SelectedLevel);
            Save();
            return token;
        }

        public bool TryBuy(UpgradeKind k)
        {
            if (Time.frameCount == _lastBuyFrame) return false;
            if (!Progression.TryBuy(State, Balance, k)) return false;
            _lastBuyFrame = Time.frameCount;
            Save();
            Changed?.Invoke();
            return true;
        }

        /// <summary>Yarış sonucunu bir kez işler (ödül + ilerleme + kayıt); bilinmeyen ya da işlenmiş kimlikte 0.</summary>
        public long CommitRace(long raceToken, RaceResult r)
        {
            if (raceToken > 0 && _dailyRaces.TryGetValue(raceToken, out var gun)) return CommitDaily(raceToken, gun, r);
            if (raceToken <= 0 || !_raceLevels.TryGetValue(raceToken, out var yer) || !_committed.Add(raceToken)) return 0;
            if (yer.world != State.World) State.World = yer.world;
            int level = yer.level, before = State.UnlockedLevel, sure = State.BestTime[level - 1]; bool bitti = State.WorldCompleted;
            var o = new RaceOutcome { StarsBefore = State.Stars[level - 1], NewCar = -1 }; var vardi = new bool[Cars.PerWorld];
            for (int i = 0; i < vardi.Length; i++) vardi[i] = Cars.Owned(State, Cars.Id(yer.world, i));
            long reward = Progression.ApplyRaceResult(State, Balance, level, r);
            for (int i = 0; i < vardi.Length; i++) if (!vardi[i] && Cars.Owned(State, Cars.Id(yer.world, i))) { o.NewCar = Cars.Id(yer.world, i); (o.NewCars ??= new System.Collections.Generic.List<int>()).Add(o.NewCar); }
            o.Reward = reward; o.LevelUnlocked = State.UnlockedLevel > before; bool yeniBitti = !bitti && State.WorldCompleted; o.WorldUnlocked = yeniBitti && yer.world < State.Worlds.Length; o.AllDone = yeniBitti && !o.WorldUnlocked; o.Record = sure > 0 && State.BestTime[level - 1] < sure; Outcome = o;
            if (State.UnlockedLevel > before) _selected = State.UnlockedLevel;   // garaja dönünce yeni bölüm seçili
            Save();
            Changed?.Invoke();
            return reward;
        }

        long CommitDaily(long token, DailyTrack g, RaceResult r)
        {
            if (!_committed.Add(token)) return 0;
            var o = new RaceOutcome { NewCar = -1, MedalBefore = State.Daily.Medal };
            if (!r.Out)
            {
                int once = State.Daily.BestTime, w = 1; while (w < State.Worlds.Length && Progression.WorldOpen(State, w + 1)) w++;
                o.Reward = Daily.Finish(State.Daily, Balance, g, r.TimeSeconds, Economy.Stage(w, Math.Min(State.Worlds[w - 1].UnlockedLevel, Progression.LevelsPerWorld)));
                o.Record = once > 0 && State.Daily.BestTime < once; Progression.Pay(State, o.Reward);
            }
            Outcome = o; Save(); Changed?.Invoke(); return o.Reward;
        }

        public int LevelOf(long raceToken) => _raceLevels.TryGetValue(raceToken, out var l) ? l.level : 0;

        public void MarkTutorialDone()
        {
            if (State.TutorialDone) return;
            State.TutorialDone = true;
            Save();
        }

        public void SetLanguage(string code)
        {
            State.Language = code == LanguageService.Turkish ? LanguageService.Turkish : LanguageService.English;
            LanguageService.Set(State.Language);
            Save();
            Changed?.Invoke();
        }

        void Save()
        {
            try { SaveCodec.Save(_storage, State); }
            catch (Exception e) { Debug.LogWarning("[GameSession] kayıt yazılamadı: " + e.Message); }
        }
    }
}
