using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;

namespace ApexBrake.UI
{
    /// <summary>
    /// Ana ekran (dikey 1080×1920, güvenli alan): üst solda para, üst sağda dil düğmesi; üstte bölüm seçici (açık bölümler ve bir
    /// sonraki kilitli bölüm görülebilir); ortada garajdaki araç (bölümün sınıfı) ve sınıf adı; altta YARIŞ; en altta 4 yükseltme kartı.
    /// Arayüz çalışma anında kurulur; oturum ya da dil değişince yenilenir.
    /// </summary>
    public sealed class MainScreen : MonoBehaviour
    {
        public GarageCarDisplay garage;

        public TMP_Text moneyText, levelText, infoText, classText;
        public Button prevButton, nextButton, raceButton, languageButton;
        public TMP_Text raceLabel, languageLabel;
        public readonly List<UpgradeCard> cards = new List<UpgradeCard>();

        int _view;

        /// <summary>Görüntülenen bölüm (açık değilse YARIŞ pasif).</summary>
        public int ViewLevel => _view;
        public bool CanRace => GameSession.Instance != null && Progression.CanPlay(GameSession.Instance.State, _view);

        void Awake()
        {
            UiKit.EnsureEventSystem();
            Build();
        }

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
            var s = GameSession.Instance;
            _view = s != null ? s.SelectedLevel : 1;
            Refresh();
        }

        int MaxViewable => GameSession.Instance == null ? 1
            : Mathf.Min(Progression.LevelsPerWorld, GameSession.Instance.State.UnlockedLevel + (GameSession.Instance.State.WorldCompleted ? 0 : 1));

        public void Step(int dir)
        {
            _view = Mathf.Clamp(_view + dir, 1, MaxViewable);
            if (CanRace) GameSession.Instance.SelectedLevel = _view;
            Refresh();
        }

        public void PressRace()
        {
            if (!CanRace) return;
            SceneFlow.StartRace(GameSession.Instance, _view);
        }

        public void ToggleLanguage()
        {
            var s = GameSession.Instance;
            string next = LanguageService.Current == LanguageService.Turkish ? LanguageService.English : LanguageService.Turkish;
            if (s != null) s.SetLanguage(next); else LanguageService.Set(next);
        }

        public void Refresh()
        {
            var s = GameSession.Instance;
            if (s == null || moneyText == null) return;
            var st = s.State;
            moneyText.text = "$ " + MoneyFormat.Short(st.Money);
            languageLabel.text = LanguageService.Get("set_language");
            levelText.text = LanguageService.Format("main_level", _view);
            bool playable = Progression.CanPlay(st, _view);
            if (!playable) infoText.text = LanguageService.Get("main_locked");
            else if (st.WorldCompleted && _view == Progression.LevelsPerWorld && st.BestRank[_view - 1] == 1) infoText.text = LanguageService.Get("main_world_done");
            else if (st.BestRank[_view - 1] > 0) infoText.text = LanguageService.Format("main_best", LanguageService.Ordinal(st.BestRank[_view - 1]));
            else infoText.text = "";
            var cls = CarClasses.ForLevel(1, _view);
            classText.text = LanguageService.Get(cls.NameKey) + "  ·  " + LanguageService.Format("car_gears", cls.Gears);
            if (garage != null) garage.Show(cls);
            prevButton.interactable = _view > 1;
            nextButton.interactable = _view < MaxViewable;
            raceButton.interactable = playable;
            raceLabel.text = LanguageService.Get("main_race");
            foreach (var c in cards) c.Refresh();
        }

        void Build()
        {
            var canvas = UiKit.Canvas("MainCanvas", transform);
            var safe = UiKit.SafeArea(canvas);
            var top = new Vector2(0.5f, 1f);

            moneyText = UiKit.Text("Money", safe, new Vector2(0, 1), new Vector2(0, 1), new Vector2(40, -40), new Vector2(480, 110), 80, TextAlignmentOptions.Left);
            moneyText.color = new Color(1f, 0.85f, 0.3f);
            languageButton = UiKit.Button("Language", safe, new Vector2(1, 1), new Vector2(1, 1), new Vector2(-40, -45), new Vector2(260, 100),
                new Color(1f, 1f, 1f, 0.15f), out languageLabel, 50);
            languageButton.onClick.AddListener(ToggleLanguage);

            levelText = UiKit.Text("Level", safe, top, top, new Vector2(0, -210), new Vector2(600, 140), 100);
            prevButton = UiKit.Button("Prev", safe, top, top, new Vector2(-400, -215), new Vector2(150, 130), new Color(1f, 1f, 1f, 0.15f), out var pl, 90);
            pl.text = "<";
            prevButton.onClick.AddListener(() => Step(-1));
            nextButton = UiKit.Button("Next", safe, top, top, new Vector2(400, -215), new Vector2(150, 130), new Color(1f, 1f, 1f, 0.15f), out var nl, 90);
            nl.text = ">";
            nextButton.onClick.AddListener(() => Step(1));
            infoText = UiKit.Text("Info", safe, top, top, new Vector2(0, -350), new Vector2(900, 80), 54);
            infoText.color = new Color(0.8f, 0.9f, 1f);

            classText = UiKit.Text("Class", safe, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0, 760), new Vector2(900, 80), 54);
            classText.color = new Color(1f, 1f, 1f, 0.85f);

            raceButton = UiKit.Button("Race", safe, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0, 520), new Vector2(640, 200),
                new Color(0.9f, 0.2f, 0.2f), out raceLabel, 110);
            raceButton.onClick.AddListener(PressRace);

            for (int i = 0; i < 4; i++)
            {
                float x = -405 + i * 270;
                var rt = UiKit.Rect("Card" + i, safe, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(x, 60), new Vector2(250, 360));
                rt.gameObject.AddComponent<CanvasGroup>();
                var card = rt.gameObject.AddComponent<UpgradeCard>();
                card.background = UiKit.Img(rt, card.activeColor, true);
                card.button = rt.gameObject.AddComponent<Button>();
                card.button.targetGraphic = card.background;
                card.nameText = UiKit.Text("Name", rt, top, top, new Vector2(0, -30), new Vector2(230, 80), 50);
                card.levelText = UiKit.Text("Level", rt, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0, 0), new Vector2(230, 80), 46);
                card.levelText.color = new Color(1f, 1f, 1f, 0.8f);
                card.priceText = UiKit.Text("Price", rt, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0, 30), new Vector2(230, 80), 54);
                card.nameText.enableAutoSizing = true; card.nameText.fontSizeMin = 28; card.nameText.fontSizeMax = 50;
                card.Bind((UpgradeKind)i);
                cards.Add(card);
            }
        }
    }
}
