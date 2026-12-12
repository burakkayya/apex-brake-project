using System;
using UnityEngine;
using TMPro;
using ApexBrake.Game;
using ApexBrake.Track;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Bölüm sırası (geçici; Görev 7'deki ana ekran/bölüm seçimi gelene dek): pist LevelCatalog'dan kurulur, oyuncu ilk 3'te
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

        public int Level { get; private set; }
        public event Action<int> LevelChanged;

        float _advanceAt = -1f;

        void Awake()
        {
            Level = Mathf.Clamp(ArgInt("-level", startLevel), 1, LevelCatalog.LevelCount(world));
            if (track != null) { track.world = world; track.level = Level; }
            UpdateLabel();
        }

        void OnEnable() { if (race != null) race.Ended += OnEnded; }
        void OnDisable() { if (race != null) race.Ended -= OnEnded; }

        void OnEnded()
        {
            var p = race.Player;
            bool podium = p != null && p.Finished && p.Rank <= 3;
            if (autoAdvance || podium) _advanceAt = Time.time + advanceDelay;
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
