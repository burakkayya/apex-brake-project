using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Dunya;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Ana ekran (dikey, güvenli alan): arkada seçili dünyanın manzarası ve önünde bölümün arabası (<see cref="GarageCarDisplay"/>); üstte para,
    /// ayarlar, dünyanın adı ve bölüm; altta arabanın adı, dört yükseltme kartı ve Dünyalar, YARIŞ, Bölümler düğmeleri.
    /// </summary>
    public sealed class MainScreen : MonoBehaviour
    {
        public GarageCarDisplay garage;

        public TMP_Text moneyText, worldText, levelText, infoText, carText, raceLabel;
        public Button raceButton, mapButton, worldsButton, settingsButton;
        public readonly List<UpgradeCard> cards = new List<UpgradeCard>();

        RectTransform _safe, _baslik, _raceWrap, _moneyPill;
        KalipDugme _race;
        LevelMapPanel _map; SettingsPanel _settings; WorldsPanel _worlds;
        long _shownMoney = -1;
        int _view, _dunya;

        public int ViewLevel => _view;
        public bool CanRace => GameSession.Instance != null && Progression.CanPlay(GameSession.Instance.State, _view);
        public LevelMapPanel Map => _map;
        public WorldsPanel Worlds => _worlds;
        public SettingsPanel Settings => _settings;

        void Awake() { UiKit.EnsureEventSystem(); Build(); }

        void OnEnable()
        {
            LanguageService.Changed += Refresh;
            if (GameSession.Instance != null) GameSession.Instance.Changed += Refresh;
        }

        void OnDisable()
        {
            LanguageService.Changed -= Refresh;
            if (GameSession.Instance != null) GameSession.Instance.Changed -= Refresh;
        }

        void Start()
        {
            ApexBrake.Racing.MusicPlayer.Ensure(false);
            Refresh();
            Intro();
        }

        int MaxViewable => GameSession.Instance == null ? 1 : Mathf.Min(Progression.LevelsPerWorld, GameSession.Instance.State.UnlockedLevel + (GameSession.Instance.State.WorldCompleted ? 0 : 1));

        public void Step(int dir) => Select(_view + dir);

        /// <summary>Bölüm seç. Kilitliyse gösterilir ama YARIŞ pasif kalır.</summary>
        public void Select(int level)
        {
            int before = _view;
            _view = Mathf.Clamp(level, 1, MaxViewable);
            if (CanRace) GameSession.Instance.SelectedLevel = _view;
            Refresh();
            if (_view != before) { Tw.Kill(levelText.transform.parent); Tw.Scale(levelText.transform.parent, 1.12f, 1f, .3f, Ease.OutBack); }
        }

        public void PressRace() { if (CanRace) SceneFlow.StartRace(GameSession.Instance, _view); }
        public void OpenMap() { if (_map != null) _map.Open(); }
        public void OpenWorlds() { if (_worlds != null) _worlds.Open(); }
        public void OpenSettings() { if (_settings != null) _settings.Open(); }

        public void Refresh()
        {
            var s = GameSession.Instance;
            if (s == null || moneyText == null) return;
            var st = s.State;
            if (_dunya != st.World) { _dunya = st.World; _view = s.SelectedLevel; }
            bool playable = Progression.CanPlay(st, _view); int best = st.BestRank[_view - 1];
            SetMoney(st.Money);
            worldText.text = LanguageService.Upper(WorldNames.World(st.World));
            levelText.text = LanguageService.Format("main_level_of", _view, Progression.LevelsPerWorld);
            infoText.text = !playable ? LanguageService.GetUpper("main_locked") : WorldNames.Level(st.World, _view) + (best > 0 ? "  ·  " + LanguageService.Format("main_best", LanguageService.Ordinal(best)) : "");
            carText.text = WorldNames.Car(st.World, DunyaYonetici.ArabaNo(0, _view));
            if (garage != null) garage.Goster(st.World, _view);
            _race.Interactable = playable; raceLabel.text = LanguageService.GetUpper(playable ? "main_race" : "main_locked");
            foreach (var c in cards) c.Refresh();
            if (_map != null && _map.IsOpen) _map.Redraw();
            if (_worlds != null && _worlds.IsOpen) _worlds.Redraw();
        }

        void SetMoney(long money)
        {
            if (_shownMoney < 0 || !isActiveAndEnabled) { _shownMoney = money; moneyText.text = MoneyFormat.Short(money); return; }
            if (money == _shownMoney) return;
            long from = _shownMoney;
            _shownMoney = money;
            Tw.Kill(moneyText);
            Tw.To(moneyText, 0.45f, k => moneyText.text = MoneyFormat.Short((long)Mathf.Lerp(from, money, k)), Ease.OutCubic).OnComplete(() => moneyText.text = MoneyFormat.Short(money));
            if (_moneyPill != null) { Tw.Kill(_moneyPill); Tw.Scale(_moneyPill, 1.06f, 1f, 0.3f, Ease.OutCubic); }
        }

        /// <summary>Kart satın alınca: simgeden kısa bir parıltı.</summary>
        public void Celebrate(UpgradeCard card)
        {
            if (card == null || _safe == null) return;
            UiBurst.On(_safe).Sparkle(_safe.InverseTransformPoint(card.IconWorld), card.Accent, 14, 200f);
        }

        void Intro()
        {
            U.PopIn(_moneyPill, .05f, 1f, 40f); U.PopIn((RectTransform)settingsButton.transform, .05f, 1f, 40f);
            U.SlideIn(_baslik, .15f, -160f); U.PopIn((RectTransform)carText.transform, .2f, 1f, -40f);
            for (int i = 0; i < cards.Count; i++) U.PopIn((RectTransform)cards[i].transform.parent, .27f + i * .07f, 1f, -110f);
            U.PopIn(_raceWrap, .55f, 1f, -110f);
        }

        void Build()
        {
            var canvas = U.Canvas("MainCanvas", transform); Stil.Perde(canvas.transform, 260f, 330f, .6f); _safe = U.SafeArea(canvas);

            // ---- üst: para, ayarlar, dünya ve bölüm ----
            moneyText = Stil.Para(_safe, U.TopLeft, U.TopLeft, new Vector2(44f, -44f), out _moneyPill);
            settingsButton = Stil.Dugme("Ayarlar", _safe, U.TopRight, new Vector2(-44f - 66f, -44f - 66f), new Vector2(133f, 133f), Ton.Koyu, null, "gear", 60f, OpenSettings, 76f).button;
            _baslik = U.Rect("Baslik", _safe, U.TopLeft, U.TopLeft, new Vector2(55f, -205f), new Vector2(970f, 330f));
            worldText = Stil.Yazi("Dunya", _baslik, U.TopLeft, new Vector2(485f, -78f), new Vector2(970f, 160f), 144f, Color.white, Theme.Font.Title, TextAlignmentOptions.Left); Stil.Sert(worldText);
            levelText = Stil.Etiket("Bolum", _baslik, U.TopLeft, U.TopLeft, new Vector2(0f, -166f), 86f, 47f, Stil.Sari);
            infoText = Stil.Etiket("Bilgi", _baslik, U.TopLeft, U.TopLeft, new Vector2(0f, -264f), 66f, 41f, Color.white); infoText.transform.parent.GetComponent<EtiketEni>().bosluk = 56f;

            // ---- alt: araba adı, yükseltmeler, düğmeler ----
            carText = Stil.Yazi("Araba", _safe, U.BottomLeft, new Vector2(44f + 480f, 690f), new Vector2(960f, 64f), 55f, Color.white, Theme.Font.Heavy, TextAlignmentOptions.Left); Stil.Sert(carText, .6f);
            const float en = 231f, ara = 22.6f;
            for (int i = 0; i < 4; i++) cards.Add(UpgradeCard.Create(U.Rect("Kart" + i, _safe, U.Bottom, new Vector2((i - 1.5f) * (en + ara), 460f), new Vector2(en, 355f)), (UpgradeKind)i, this));
            _raceWrap = U.Rect("Dugmeler", _safe, U.Bottom, new Vector2(0f, 149f), new Vector2(992f, 210f));
            worldsButton = Stil.Dugme("Dunyalar", _raceWrap, U.Left, new Vector2(105f, 0f), new Vector2(210f, 210f), Ton.Mavi, null, "world", 60f, OpenWorlds, 112f).button;
            var orta = U.Rect("Yaris", _raceWrap, U.Center, Vector2.zero, new Vector2(516f, 210f)); orta.gameObject.AddComponent<Vurus>();
            _race = Stil.Dugme("Dugme", orta, U.Center, Vector2.zero, new Vector2(516f, 210f), Ton.Sari, "-", null, 96f, PressRace); raceButton = _race.button; raceLabel = _race.label;
            mapButton = Stil.Dugme("Bolumler", _raceWrap, U.Right, new Vector2(-105f, 0f), new Vector2(210f, 210f), Ton.Mavi, null, "map", 60f, OpenMap, 106f).button;

            _worlds = WorldsPanel.Create(transform, this); _map = LevelMapPanel.Create(transform, this); _settings = SettingsPanel.Create(transform);
        }
    }
}
