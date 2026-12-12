using System;
using UnityEngine;
using TMPro;
using ApexBrake.Game;
using ApexBrake.Track;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Bölüm sırası (geçici; Görev 7'deki ana ekran/bölüm seçimi gelene dek): pist LevelCatalog'dan kurulur, oyuncu 1.
    /// bitirirse sonraki bölüm açılır. Komut satırı: -level N ile başlangıç bölümü. autoAdvance açıkken yarış bitince
    /// birkaç saniye sonra sonuçtan bağımsız sonraki bölüme geçer (çekim için).
    /// </summary>
    [DefaultExecutionOrder(-60)]
    public sealed class LevelSequence : MonoBehaviour
    {
        public RaceManager race;
        public TrackBuilder track;
        public TMP_Text levelText;
        public int world = 1;
        public int startLevel = 1;
        public bool autoAdvance;
        public float advanceDelay = 3f;
        [Tooltip("Bölüme göre bot araç gücü (yükseltme seviyesi, oyuncunun tabanına göre). Yükseltme ekranı gelene dek oyuncu tabanda;" +
                 " o gelince Economy.RivalFactors (BalanceTable.RivalLevel) bunun yerini alır.")]
        public int[] botPowerLevel = { -2, -1, 0, 0, 1, 1, 2, 2, 3, 3 };

        public int Level { get; private set; }
        public event Action<int> LevelChanged;

        float _advanceAt = -1f;

        void Awake()
        {
            Level = Mathf.Clamp(ArgInt("-level", startLevel), 1, LevelCatalog.LevelCount(world));
            if (track != null) { track.world = world; track.level = Level; }
            ApplyBotPower();
            UpdateLabel();
        }

        void ApplyBotPower()
        {
            if (race == null || botPowerLevel == null || botPowerLevel.Length == 0) return;
            int n = botPowerLevel[Mathf.Clamp(Level - 1, 0, botPowerLevel.Length - 1)];
            var f = Economy.FactorsForLevel(new BalanceTable(), n);
            race.botPower = new VehicleUpgrades { Engine = f.Engine, TopSpeed = f.TopSpeed, Tire = f.Tire };
        }

        void OnEnable() { if (race != null) race.Ended += OnEnded; }
        void OnDisable() { if (race != null) race.Ended -= OnEnded; }

        void OnEnded()
        {
            var p = race.Player;
            bool won = p != null && p.Finished && p.Rank == 1;   // geçme şartı 1. olmak (spec §12.8)
            if (autoAdvance || won) _advanceAt = Time.time + advanceDelay;
        }

        void Update()
        {
            if (_advanceAt > 0f && Time.time >= _advanceAt)
            {
                _advanceAt = -1f;
                int next = Level % LevelCatalog.LevelCount(world) + 1;
                Load(next);
            }
        }

        public void Load(int level)
        {
            Level = Mathf.Clamp(level, 1, LevelCatalog.LevelCount(world));
            track.world = world;
            track.level = Level;
            track.Build();
            ApplyBotPower();
            race.Restart();
            UpdateLabel();
            LevelChanged?.Invoke(Level);
        }

        void UpdateLabel()
        {
            if (levelText != null) levelText.text = $"BÖLÜM {Level}";
        }

        internal static int ArgInt(string name, int fallback)
        {
            var args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == name && int.TryParse(args[i + 1], out int v)) return v;
            return fallback;
        }

        internal static string ArgString(string name)
        {
            var args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++)
                if (args[i] == name) return args[i + 1];
            return null;
        }
    }
}
