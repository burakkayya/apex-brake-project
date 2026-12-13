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
    /// -level N'yi ya da bölüm 1'i (yükseltmesiz, kimlik 0 = ödül işlenmez) kullanır. Pist LevelCatalog'dan kurulur; bölümün araç
    /// sınıfı tüm yarışçılara atanır; oyuncu RaceSetup.Player, botlar RivalFactors(bölüm) × profil çarpanlarıyla yarışır.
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

        bool _done;
        float _advanceAt = -1f;

        /// <summary>Sıraya göre yarışçılar.</summary>
        public IReadOnlyList<RacerEntry> Standings => race != null ? race.Racers.OrderBy(e => e.Rank).ToList() : new List<RacerEntry>();

        void Awake()
        {
            if (levelText != null)
            {
                // yarış göstergesinin üst ortasında, yarış çizgisinin üstünde küçük aralıklı etiket
                ApexBrake.UIKit.Theme.Apply(levelText, ApexBrake.UIKit.Theme.Font.Bold, ApexBrake.UIKit.Theme.Style.Shadow);
                ApexBrake.UIKit.Theme.Caps(levelText, 8f);
                levelText.fontSize = 28f;
                levelText.enableAutoSizing = false;
                levelText.color = new Color(1f, 1f, 1f, 0.92f);
                var rt = levelText.rectTransform;
                rt.anchoredPosition = new Vector2(10f, -62f);
                rt.sizeDelta = new Vector2(440f, 44f);
            }
            if (RaceSetup.HasValue)
            {
                Level = Mathf.Clamp(RaceSetup.Level, 1, LevelCatalog.LevelCount(world));
                PlayerPower = RaceSetup.Player;
                RaceToken = RaceSetup.RaceToken;
            }
            else
            {
                Level = Mathf.Clamp(ArgInt("-level", 1), 1, LevelCatalog.LevelCount(world));
                PlayerPower = PhysicsFactors.One;
                RaceToken = 0;
            }
            if (!string.IsNullOrEmpty(BalanceMeasure.Requested) && GetComponent<BalanceMeasure>() == null)
            {
                var m = gameObject.AddComponent<BalanceMeasure>();
                m.session = this; m.csvPath = BalanceMeasure.Requested;
                if (race != null) { race.playerAutopilot = true; race.playerAutopilotProfile = PlayerModel.Typical(); }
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
                race.SetCarClass(CarClasses.ForLevel(world, Level));
                race.racerUpgrades = BuildUpgrades();
            }
            UpdateLabel();
        }

        /// <summary>Oyuncu: RaceSetup gücü. Botlar: bölümün rakip gücü × profilin çarpanları (racerUpgrades profili ezdiği için çarpım burada).</summary>
        VehicleUpgrades[] BuildUpgrades()
        {
            var ups = new VehicleUpgrades[RaceManager.RacerCount];
            ups[RaceManager.PlayerIndex] = new VehicleUpgrades { Engine = PlayerPower.Engine, TopSpeed = PlayerPower.TopSpeed, Tire = PlayerPower.Tire };
            var rival = Economy.RivalFactors(Balance, Level);
            for (int i = 0; i < ups.Length; i++)
            {
                if (i == RaceManager.PlayerIndex) continue;
                var p = BotDriver.UpgradesFor(race.BotProfileFor(i));
                ups[i] = new VehicleUpgrades { Engine = rival.Engine * p.Engine, TopSpeed = rival.TopSpeed * p.TopSpeed, Tire = rival.Tire * p.Tire };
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
            var r = new RaceResult(p.Rank, p.IsOut, Mathf.Clamp01(p.Distance / Mathf.Max(total, 1f)), race.ElapsedTime);
            Result = r;
            Completed?.Invoke(r);
            if (autoAdvance) _advanceAt = Time.time + advanceDelay;
        }

        void OnRestarted() { _done = false; Result = null; }

        void Update()
        {
            if (_advanceAt > 0f && Time.time >= _advanceAt)
            {
                _advanceAt = -1f;
                Load(Level % LevelCatalog.LevelCount(world) + 1);
            }
        }

        /// <summary>Denge ölçümü: verilen bölüm, oyuncu gücü, tohum ve otomatik pilot profiliyle yeni yarış (sahne yeniden yüklenmez).</summary>
        public void RunMeasured(int level, PhysicsFactors player, int seed, Simulation.BotProfile autopilot)
        {
            Level = Mathf.Clamp(level, 1, LevelCatalog.LevelCount(world));
            PlayerPower = player;
            RaceToken = 0;
            race.playerAutopilot = true;
            race.playerAutopilotProfile = autopilot;
            race.raceSeed = seed;
            Configure();
            track.Build();
            if (race.Player != null && race.Player.Bot != null) race.Player.Bot.Profile = autopilot;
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
