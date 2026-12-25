using System;
using System.Collections.Generic;
using UnityEngine;
using ApexBrake.Game;
using ApexBrake.Localization;

namespace ApexBrake.UI
{
    /// <summary>
    /// Oyun oturumu: kayıtlı durum, denge tablosu, seçili bölüm. Alım (aynı karede ikinci dokunuş reddedilir), yarış başlatma
    /// (yeni yarış kimliği) ve yarış sonucunu işleme (aynı kimlik ikinci kez işlenmez) burada; her değişiklik kaydedilir.
    /// </summary>
    public sealed class GameSession
    {
        public static GameSession Instance { get; private set; }

        public GameState State { get; }
        public BalanceTable Balance { get; }
        public event Action Changed;

        readonly ISaveStorage _storage;
        readonly Dictionary<long, (int world, int level)> _raceLevels = new Dictionary<long, (int, int)>();
        readonly HashSet<long> _committed = new HashSet<long>();
        int _lastBuyFrame = -1;
        int _selected;

        GameSession(ISaveStorage storage, GameState state, BalanceTable balance)
        {
            _storage = storage; State = state; Balance = balance;
            _selected = Math.Max(1, Math.Min(state.UnlockedLevel, Progression.LevelsPerWorld));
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
            if (raceToken <= 0 || !_raceLevels.TryGetValue(raceToken, out var yer) || !_committed.Add(raceToken)) return 0;
            if (yer.world != State.World) State.World = yer.world;
            int level = yer.level, before = State.UnlockedLevel;
            long reward = Progression.ApplyRaceResult(State, Balance, level, r);
            if (State.UnlockedLevel > before) _selected = State.UnlockedLevel;   // garaja dönünce yeni bölüm seçili
            Save();
            Changed?.Invoke();
            return reward;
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
