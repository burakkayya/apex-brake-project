using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Ana ekran (garaj, dikey 1080×1920, güvenli alan; canlı arcade teması). Üstte para hapı ve ayarlar; bölüm başlığı, oklarla
    /// bölüm değiştirme ve HARİTA; ortada 3D araç (sahnede); altta nabız atan YARIŞ düğmesi ve dört yükseltme kartı.
    /// Arayüz çalışma anında kurulur; oturum ya da dil değişince yenilenir. Ekran açılırken öğeler sırayla gelir.
    /// </summary>
    public sealed class MainScreen : MonoBehaviour
    {
        public GarageCarDisplay garage;

        public TMP_Text moneyText, levelText, infoText, classText;
        public Button prevButton, nextButton, raceButton, mapButton, settingsButton;
        public TMP_Text raceLabel, mapLabel;
        public readonly List<UpgradeCard> cards = new List<UpgradeCard>();

        RectTransform _safe, _header, _raceWrap, _moneyPill, _infoPill;
        ArcadeButton _race;
        LevelMapPanel _map;
        SettingsPanel _settings;
        long _shownMoney = -1;
        int _view;

        public int ViewLevel => _view;
        public bool CanRace => GameSession.Instance != null && Progression.CanPlay(GameSession.Instance.State, _view);
        public LevelMapPanel Map => _map;
        public SettingsPanel Settings => _settings;
        public RectTransform Safe => _safe;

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
            Intro();
        }

        int MaxViewable => GameSession.Instance == null ? 1
            : Mathf.Min(Progression.LevelsPerWorld, GameSession.Instance.State.UnlockedLevel + (GameSession.Instance.State.WorldCompleted ? 0 : 1));

        public void Step(int dir) => Select(_view + dir);

        /// <summary>Bölüm seç (harita ya da oklar). Kilitliyse gösterilir ama YARIŞ pasif kalır.</summary>
        public void Select(int level)
        {
            int before = _view;
            _view = Mathf.Clamp(level, 1, MaxViewable);
            if (CanRace) GameSession.Instance.SelectedLevel = _view;
            Refresh();
            if (_view != before && levelText != null)
            {
                Tw.Kill(levelText.transform);
                Tw.Scale(levelText.transform, 0.75f, 1f, 0.35f, Ease.OutBack);
            }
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

        public void OpenMap() { if (_map != null) _map.Open(_view, MaxViewable); }
        public void OpenSettings() { if (_settings != null) _settings.Open(); }

        public void Refresh()
        {
            var s = GameSession.Instance;
            if (s == null || moneyText == null) return;
            var st = s.State;
            SetMoney(st.Money);
            levelText.text = LanguageService.Format("hud_level", _view);
            bool playable = Progression.CanPlay(st, _view);
            string info;
            Color infoCol = Theme.Muted;
            if (!playable) { info = LanguageService.Get("main_locked"); infoCol = Theme.Red; }
            else if (st.WorldCompleted && _view == Progression.LevelsPerWorld && st.BestRank[_view - 1] == 1) { info = LanguageService.Get("main_world_done"); infoCol = Theme.Gold; }
            else if (st.BestRank[_view - 1] > 0) { info = LanguageService.Format("main_best", LanguageService.Ordinal(st.BestRank[_view - 1])); infoCol = Theme.RankColor(st.BestRank[_view - 1]); }
            else info = "";
            infoText.text = info;
            infoText.color = infoCol;
            if (_infoPill != null) _infoPill.gameObject.SetActive(!string.IsNullOrEmpty(info));
            var cls = CarClasses.ForLevel(1, _view);
            classText.text = LanguageService.Format("main_class", LanguageService.Get(cls.NameKey), cls.Gears);
            if (garage != null) garage.Show(cls);
            prevButton.interactable = _view > 1;
            nextButton.interactable = _view < MaxViewable;
            _race.Interactable = playable;
            raceLabel.text = LanguageService.Get("main_race");
            if (mapLabel != null) mapLabel.text = LanguageService.Get("main_map");
            foreach (var c in cards) c.Refresh();
        }

        void SetMoney(long money)
        {
            if (_shownMoney < 0 || !isActiveAndEnabled) { _shownMoney = money; moneyText.text = MoneyFormat.Short(money); return; }
            if (money == _shownMoney) return;
            long from = _shownMoney;
            _shownMoney = money;
            moneyText.text = MoneyFormat.Short(money);
            Tw.Kill(moneyText);
            Tw.To(moneyText, 0.45f, k => moneyText.text = MoneyFormat.Short((long)Mathf.Lerp(from, money, k)), Ease.OutCubic)
                .OnComplete(() => moneyText.text = MoneyFormat.Short(money));
            if (_moneyPill != null) { Tw.Kill(_moneyPill); Tw.Scale(_moneyPill, 1.12f, 1f, 0.4f, Ease.OutBack); }
        }

        /// <summary>Kart satın alınca: kartın üstünde parıltı.</summary>
        public void Celebrate(UpgradeCard card)
        {
            if (card == null || _safe == null) return;
            var burst = UiBurst.On(_safe);
            Vector2 local = _safe.InverseTransformPoint(card.transform.position);
            burst.Sparkle(local + new Vector2(0f, 60f), card.Accent, 22, 260f);
        }

        void Intro()
        {
            U.PopIn(_moneyPill, 0.05f, 0.8f, 40f);
            U.PopIn((RectTransform)settingsButton.transform, 0.1f, 0.6f, 40f);
            U.PopIn(_header, 0.12f, 0.85f, 50f);
            U.PopIn(_raceWrap, 0.3f, 0.5f, -40f);
            for (int i = 0; i < cards.Count; i++) U.PopIn((RectTransform)cards[i].transform.parent, 0.38f + i * 0.07f, 0.6f, -80f);
        }

        void Build()
        {
            var canvas = U.Canvas("MainCanvas", transform);
            _safe = U.SafeArea(canvas);
            var safe = _safe;

            // Garajın 3D sahnesinin arkasına zemin (kamera varsa)
            var cam = Camera.main;
            if (cam != null)
            {
                var back = U.BackdropCanvas("Backdrop", cam, cam.farClipPlane * 0.9f);
                back.transform.SetParent(transform, false);
                U.Backdrop(back.transform);
            }

            // ---- üst bar ----
            moneyText = U.Pill("Money", safe, U.TopLeft, new Vector2(250f, -80f), new Vector2(420f, 104f), Theme.IcCoin, Theme.Gold, out _moneyPill, 60f);
            var set = U.Button("Settings", safe, U.TopRight, new Vector2(-90f, -80f), new Vector2(112f, 112f), BtnStyle.Dark, null, Theme.IcSettings, 70f, 0f, 56f, OpenSettings);
            settingsButton = set.button;

            // ---- bölüm başlığı ----
            _header = U.Rect("Header", safe, U.Top, new Vector2(0f, -320f), new Vector2(1000f, 300f));
            var plate = U.Rect("Plate", _header, U.Center, new Vector2(0f, 30f), new Vector2(620f, 150f));
            var plateShape = U.Panel(plate, 26f, 36f);
            plateShape.SetGradient(Theme.Hex(0x3A2C9C, 0.92f), Theme.Hex(0x1C1660, 0.92f));
            levelText = U.Text("Level", plate, U.Center, new Vector2(0f, 4f), new Vector2(580f, 140f), 100f, Theme.Font.Title, Theme.Style.Outline);
            levelText.enableAutoSizing = true; levelText.fontSizeMin = 50; levelText.fontSizeMax = 100;
            var prev = U.Button("Prev", _header, U.Center, new Vector2(-400f, 30f), new Vector2(120f, 120f), BtnStyle.Secondary, null, Theme.IcChevronLeft, 90f, 0f, 60f, () => Step(-1));
            var next = U.Button("Next", _header, U.Center, new Vector2(400f, 30f), new Vector2(120f, 120f), BtnStyle.Secondary, null, Theme.IcChevronRight, 90f, 0f, 60f, () => Step(1));
            prevButton = prev.button; nextButton = next.button;

            var classRt = U.Rect("ClassChip", _header, U.Center, new Vector2(-125f, -95f), new Vector2(470f, 70f));
            var chip = U.Shape(classRt, Theme.Hex(0x0B0F2E, 0.7f), Theme.Hex(0x0B0F2E, 0.55f), 35f);
            chip.Outline = 2f; chip.OutlineColor = new Color(1f, 1f, 1f, 0.12f);
            U.Icon("CarIcon", classRt, U.Left, new Vector2(48f, 0f), 46f, Theme.IcCar, Theme.Cyan);
            classText = U.Text("Class", classRt, U.Center, new Vector2(26f, 2f), new Vector2(370f, 64f), 40f, Theme.Font.Body, Theme.Style.Plain);
            classText.enableAutoSizing = true; classText.fontSizeMin = 24; classText.fontSizeMax = 40;
            var map = U.Button("Map", _header, U.Center, new Vector2(255f, -95f), new Vector2(250f, 76f), BtnStyle.Ghost, "-", Theme.IcMap, 40f, 14f, 38f, OpenMap);
            mapButton = map.button; mapLabel = map.label;

            _infoPill = U.Rect("InfoPill", safe, U.Top, new Vector2(0f, -530f), new Vector2(520f, 64f));
            var ip = U.Shape(_infoPill, Theme.Hex(0x0B0F2E, 0.6f), Theme.Hex(0x0B0F2E, 0.45f), 32f);
            ip.Feather = 2f;
            infoText = U.Text("Info", _infoPill, U.Center, new Vector2(0f, 2f), new Vector2(500f, 60f), 40f, Theme.Font.Bold, Theme.Style.Shadow);

            // ---- YARIŞ ----
            _raceWrap = U.Rect("RaceWrap", safe, U.Bottom, new Vector2(0f, 590f), new Vector2(720f, 190f));
            _raceWrap.gameObject.AddComponent<Pulse>().amount = 0.035f;
            _race = U.Button("Race", _raceWrap, U.Center, Vector2.zero, new Vector2(720f, 190f), BtnStyle.Primary, "-", Theme.IcFlag, 110f, 40f, 34f, PressRace);
            raceButton = _race.button;
            raceLabel = _race.label;
            AddShine(_race);

            // ---- yükseltme kartları ----
            for (int i = 0; i < 4; i++)
            {
                float x = -405f + i * 270f;
                var wrap = U.Rect("CardWrap" + i, safe, U.Bottom, new Vector2(x, 245f), new Vector2(250f, 400f));
                cards.Add(UpgradeCard.Create(wrap, (UpgradeKind)i, this));
            }

            // ---- açılır paneller ----
            _map = LevelMapPanel.Create(transform, this);
            _settings = SettingsPanel.Create(transform);
        }

        /// <summary>Ana düğmeye maske içinde çapraz parıltı şeridi ekler.</summary>
        public static void AddShine(ArcadeButton b)
        {
            var mask = U.Stretch("ShineMask", b.transform, 6f);
            mask.gameObject.AddComponent<RectMask2D>();
            var band = U.Rect("Band", mask, U.Center, Vector2.zero, new Vector2(70f, 420f));
            var bs = U.Shape(band, new Color(1f, 1f, 1f, 0.36f), new Color(1f, 1f, 1f, 0.36f), 0f);
            bs.Feather = 26f;
            band.localRotation = Quaternion.Euler(0f, 0f, -22f);
            mask.gameObject.AddComponent<Shine>().band = band;
            // etiket ve ikon parıltının üstünde kalsın
            if (b.icon != null) b.icon.transform.SetAsLastSibling();
            if (b.label != null) b.label.transform.SetAsLastSibling();
        }
    }
}
