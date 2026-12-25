using System;
using System.Collections.Generic;
using System.Linq;
using TMPro;
using UnityEngine;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.Track;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Yarış sahnesinin oturumu: <see cref="RaceSetup"/> varsa onu (bölüm, oyuncu gücü, yarış kimliği), yoksa komut satırındaki
    /// -level N'yi ya da bölüm 1'i (yükseltmesiz, kimlik 0 = ödül işlenmez) kullanır. Pist LevelCatalog'dan kurulur; oyuncu kendi
    /// arabasını, rakipler dünyanın arabalarını sürer (araba huyu ve zemin tutunması RaceManager'da çarpılır). 10. bölüm patronla teke tektir;
    /// günün pistinde herkes aynı güçtedir.
    /// Oyuncu bitirince ya da oyun dışı kalınca <see cref="Completed"/> bir kez yayınlanır. autoAdvance (çekim) açıkken birkaç
    /// saniye sonra sahne yeniden yüklenmeden sonraki bölüme geçilir.
    /// </summary>
    [DefaultExecutionOrder(-200)]
    public sealed class RaceSession : MonoBehaviour
    {
        public RaceManager race;
        public TrackBuilder track;
        public TMP_Text levelText;
        public int world = 1;
        public bool autoAdvance;
        public float advanceDelay = 3f;

        public BalanceTable Balance { get; set; } = new BalanceTable();
        public int Level { get; private set; } = 1;
        public long RaceToken { get; private set; }
        public PhysicsFactors PlayerPower { get; private set; } = PhysicsFactors.One;
        public RaceResult? Result { get; private set; }
        public event Action<RaceResult> Completed;
        public event Action<int> LevelChanged;
        public RaceGoals Goals { get; private set; }
        /// <summary>Günün pisti yarışı (null = bölüm yarışı).</summary>
        public DailyTrack? DailyTrack { get; private set; }
        /// <summary>Patronla teke tek mi.</summary>
        public bool Duel => !DailyTrack.HasValue && LevelCatalog.IsBoss(Level);
        /// <summary>Oyuncunun arabası (Cars kimliği).</summary>
        public int PlayerCar { get; private set; }

        bool _done;
        float _advanceAt = -1f;

        /// <summary>Sıraya göre yarışçılar.</summary>
        public IReadOnlyList<RacerEntry> Standings => race != null ? race.Racers.OrderBy(e => e.IsOut).ThenBy(e => e.Rank).ToList() : new List<RacerEntry>();

        void Awake()
        {
            if (levelText != null) levelText.enabled = false;   // bölüm adı yarış başında göstergede görünür
            if (RaceSetup.HasValue)
            {
                world = Mathf.Clamp(RaceSetup.World, 1, LevelCatalog.WorldCount);
                Level = Mathf.Clamp(RaceSetup.Level, 1, LevelCatalog.LevelCount(world));
                PlayerPower = RaceSetup.Player;
                RaceToken = RaceSetup.RaceToken;
                PlayerCar = RaceSetup.Car >= 0 ? RaceSetup.Car : Cars.Id(world, 0);
                if (RaceSetup.Daily) DailyTrack = Daily.Track(Balance, Today());
            }
            else
            {
                world = Mathf.Clamp(ArgInt("-world", world), 1, LevelCatalog.WorldCount);
                Level = Mathf.Clamp(ArgInt("-level", 1), 1, LevelCatalog.LevelCount(world));
                PlayerPower = PhysicsFactors.One;
                RaceToken = 0;
                PlayerCar = Mathf.Clamp(ArgInt("-car", Cars.Id(world, 0)), 0, Cars.Count - 1);
            }
            if (race != null)
            {
                Goals = gameObject.AddComponent<RaceGoals>(); Goals.enabled = false; Goals.race = race; Goals.enabled = true;
            }
            GameplayCapture.EnsureFromArgs();
            if (race != null && GameplayCapture.Active)
            {
                race.playerAutopilot = true;
                // Çekim: -captureCourage ile otomatik pilot virajlara daha hızlı girer (fiziksel driftin görünmesi için; oyunu etkilemez).
                int courage = ArgInt("-captureCourage", 100);
                if (courage != 100)
                {
                    var prof = Simulation.BotProfile.Master(); prof.Courage = courage / 100f; prof.MistakeChance = 0f;
                    race.playerAutopilotProfile = prof;
                }
            }
            if (GameplayCapture.Active && !RaceSetup.HasValue) autoAdvance = true;   // doğrudan yarış çekimi: bölümler arka arkaya
            Configure();
        }

        void OnEnable()
        {
            if (race == null) return;
            race.RacerFinished += OnFinished;
            race.RacerOut += OnOut;
            race.Restarted += OnRestarted;
            LanguageService.Changed += UpdateLabel;
        }

        void OnDisable()
        {
            if (race == null) return;
            race.RacerFinished -= OnFinished;
            race.RacerOut -= OnOut;
            race.Restarted -= OnRestarted;
            LanguageService.Changed -= UpdateLabel;
        }

        void Configure()
        {
            if (track != null) { track.world = world; track.level = Level; }
            if (race != null)
            {
                race.racerCount = Duel ? 2 : RaceManager.RacerCount;
                race.mixGrid = !Duel; race.polePosition = Duel;
                race.grip = (float)WorldPhysics.Grip(world);
                if (race.botProfiles == null || race.botProfiles.Length == 0 || _ownProfiles) { race.botProfiles = Profiles(world); _ownProfiles = true; }
                var (cars, names) = Lineup(world, PlayerCar);
                race.SetCars(cars, names);
                race.racerUpgrades = BuildUpgrades();
            }
            if (Goals != null) { if (DailyTrack.HasValue) Goals.Clear(); else Goals.Set(Game.Goals.For(Balance, world, Level)); }
            UpdateLabel();
        }

        bool _ownProfiles;
        /// <summary>Bugünün tarihi (testler değiştirir).</summary>
        public static Func<DateTime> Today = () => DateTime.Now;

        /// <summary>Dizilim: oyuncu, sonra dünyanın dört sürücüsü (ilki patron). Oyuncunun arabasının aynısını süren rakip yedek arabaya geçer.</summary>
        public static (int[] cars, string[] names) Lineup(int world, int playerCar)
        {
            var cars = new int[RaceManager.RacerCount]; var names = new string[cars.Length]; cars[0] = playerCar;
            for (int i = 1; i < cars.Length; i++)
            {
                int slot = Rivals.Slot(i - 1), car = Cars.Id(world, slot); if (car == playerCar && slot != Cars.BossSlot) car = Cars.Id(world, 3);
                cars[i] = car; names[i] = Rivals.Get(world, i - 1).Name;
            }
            return (cars, names);
        }

        /// <summary>Patron hep ustadır; öbür üç sürücünün huyu dünyadan dünyaya değişir, dünya içinde aynı kalır (tanınabilsinler).</summary>
        static Simulation.BotProfile[] Profiles(int world)
        {
            var p = new Simulation.BotProfile[RaceManager.RacerCount]; p[1] = Simulation.BotProfile.Master();
            for (int i = 0; i < 3; i++) { int k = (i + world - 1) % 3; p[2 + i] = k == 0 ? Simulation.BotProfile.Balanced() : k == 1 ? Simulation.BotProfile.Reckless() : Simulation.BotProfile.Slow(); }
            return p;
        }

        /// <summary>Oyuncu: yükseltmeleri. Rakipler: bölümün rakip seviyesi eksi sıradaki payı (öndekiler güçlü; geçişler yarışa yayılsın) × sürücünün çarpanları.</summary>
        VehicleUpgrades[] BuildUpgrades()
        {
            var ups = new VehicleUpgrades[RaceManager.RacerCount];
            ups[RaceManager.PlayerIndex] = VehicleUpgrades.From(PlayerPower);
            double level = Economy.RivalLevel(Balance, world, Level);
            for (int i = 1; i < ups.Length; i++)
            {
                var f = DailyTrack.HasValue ? Daily.Factors(Balance) : Economy.FactorsForLevel(Balance, level - Balance.RivalSpread[i - 1]);
                ups[i] = VehicleUpgrades.From(f) * BotDriver.UpgradesFor(race.BotProfileFor(i));
            }
            return ups;
        }

        void OnFinished(int i) { if (i == RaceManager.PlayerIndex) Complete(); }

        void OnOut(int i, OutReason reason)
        {
            if (i == RaceManager.PlayerIndex && race.Player.Policy != OutPolicy.Respawn) Complete();
        }

        void Complete()
        {
            if (_done || race == null || race.Player == null) return;
            _done = true;
            var p = race.Player;
            float total = track != null && track.Path != null ? track.Path.TotalLength : 1f;
            int stars = Goals != null ? Goals.Evaluate(p.Rank, p.IsOut, race.ElapsedTime) : 0;
            var r = new RaceResult(p.Rank, p.IsOut, Mathf.Clamp01(p.Distance / Mathf.Max(total, 1f)), race.ElapsedTime, stars);
            NewTrace = !p.IsOut && Goals != null && !DailyTrack.HasValue && RaceToken > 0 && Goals.Iz.Kaydet(world, Level, race.ElapsedTime);
            Result = r;
            Completed?.Invoke(r);
            if (autoAdvance) _advanceAt = Time.time + advanceDelay;
        }

        /// <summary>Son yarış, bölümün en iyi izini yeniledi.</summary>
        public bool NewTrace { get; private set; }

        void OnRestarted() { _done = false; Result = null; }

        void Update()
        {
            if (_advanceAt > 0f && Time.time >= _advanceAt)
            {
                _advanceAt = -1f;
                Load(Level % LevelCatalog.LevelCount(world) + 1);
            }
        }

        /// <summary>
        /// Aynı pistte hemen yeni yarış: sahne yeniden yüklenmez, arabalar çizgiye döner. Yeni yarışın kimliği ve gücü <see cref="RaceSetup"/>'tadır.
        /// </summary>
        public void Again()
        {
            if (RaceSetup.HasValue) { PlayerPower = RaceSetup.Player; RaceToken = RaceSetup.RaceToken; if (RaceSetup.Car >= 0) PlayerCar = RaceSetup.Car; }
            Configure();
            race.Restart();
        }

        /// <summary>Sahneyi yeniden yüklemeden başka bölüme geçer (çekim / geliştirme). Oyunda yeniden yükleme kullanılır.</summary>
        public void Load(int level)
        {
            Level = Mathf.Clamp(level, 1, LevelCatalog.LevelCount(world));
            Configure();
            track.Build();
            race.Restart();
            LevelChanged?.Invoke(Level);
        }

        /// <summary>Denge ölçümü (geliştirme): verilen yer, güç, araba ve tohumla ödülsüz yarış; sürücü null ise oyuncu gaza basılı gider, fren yapmaz.</summary>
        public void Measure(int w, int level, PhysicsFactors player, int car, int seed, Simulation.BotProfile autopilot)
        {
            world = Mathf.Clamp(w, 1, LevelCatalog.WorldCount); PlayerPower = player; PlayerCar = car; RaceToken = 0; DailyTrack = null; race.raceSeed = seed;
            race.playerAutopilotProfile = autopilot; race.SetPlayerAutopilot(autopilot != null); Level = Mathf.Clamp(level, 1, LevelCatalog.LevelCount(world)); Configure();
            foreach (var e in race.Racers) if (e.Bot != null) e.Bot.Profile = race.BotProfileFor(e.Index);
            track.Build(); race.Restart(); LevelChanged?.Invoke(Level);
        }

        void UpdateLabel()
        {
            if (levelText != null) levelText.text = LanguageService.Format("hud_level", Level);
        }

        public static int ArgInt(string name, int fallback)
        {
            var args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == name && int.TryParse(args[i + 1], out int v)) return v;
            return fallback;
        }

        public static string ArgString(string name)
        {
            var args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++) if (args[i] == name) return args[i + 1];
            return null;
        }
    }
}
