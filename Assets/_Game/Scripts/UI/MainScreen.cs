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
    /// Ana ekran (garaj; dikey 1080×1920, güvenli alan). Üstte para, bölümler ve ayarlar; altında kariyer başlığı, oklarla bölüm
    /// seçimi ve on parçalı kariyer çizgisi; ortada 3D araç (sahnede), altında sınıf adı ve durum etiketleri; altta 2×2 yükseltme
    /// kartları ve tek ana eylem: YARIŞ. Arayüz çalışma anında kurulur; oturum ya da dil değişince yenilenir; açılışta sırayla belirir.
    /// </summary>
    public sealed class MainScreen : MonoBehaviour
    {
        public GarageCarDisplay garage;

        public TMP_Text moneyText, levelText, infoText, classText;
        public Button prevButton, nextButton, raceButton, mapButton, settingsButton;
        public TMP_Text raceLabel, mapLabel;
        public readonly List<UpgradeCard> cards = new List<UpgradeCard>();

        RectTransform _safe, _header, _carInfo, _upgrades, _raceWrap, _moneyPill, _infoChip, _gearChip;
        TMP_Text _careerCaption, _upgradesCaption, _gearText;
        UiShape _infoShape;
        UiButton _race, _prev, _next;
        readonly UiShape[] _segments = new UiShape[Progression.LevelsPerWorld];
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
                var rt = (RectTransform)levelText.transform;
                float dir = Mathf.Sign(_view - before);
                Tw.Kill(rt);
                Tw.Move(rt, new Vector2(60f * dir, rt.anchoredPosition.y), new Vector2(0f, rt.anchoredPosition.y), 0.28f, Ease.OutCubic);
                var g = U.Group(levelText.gameObject);
                Tw.Kill(g); Tw.Fade(g, 0.2f, 1f, 0.22f);
                if (_carInfo != null) { var cg = U.Group(_carInfo.gameObject); Tw.Kill(cg); Tw.Fade(cg, 0f, 1f, 0.3f, Ease.OutQuad, 0.05f); }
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
            _careerCaption.text = LanguageService.GetUpper("main_career");
            _upgradesCaption.text = LanguageService.GetUpper("main_upgrades");
            bool playable = Progression.CanPlay(st, _view);

            // durum etiketi: kilitli / şehir tamam / en iyi sıra
            string info;
            Color infoCol = Theme.Text2;
            if (!playable) { info = LanguageService.Get("main_locked"); infoCol = Theme.Red; }
            else if (st.WorldCompleted && _view == Progression.LevelsPerWorld && st.BestRank[_view - 1] == 1) { info = LanguageService.Get("main_world_done"); infoCol = Theme.Gold; }
            else if (st.BestRank[_view - 1] > 0) { info = LanguageService.Format("main_best", LanguageService.Ordinal(st.BestRank[_view - 1])); infoCol = Theme.RankColor(st.BestRank[_view - 1]); }
            else info = "";
            infoText.text = LanguageService.Upper(info);
            infoText.color = infoCol;
            bool hasInfo = !string.IsNullOrEmpty(info);
            _infoChip.gameObject.SetActive(hasInfo);
            if (hasInfo)
            {
                var icon = _infoChip.Find("Icon")?.GetComponent<TMP_Text>();
                if (icon != null) { icon.text = !playable ? Theme.IcLock : Theme.IcTrophy; icon.color = infoCol; }
                _infoShape.SetOutline(2f, infoCol.WithA(0.45f), infoCol.WithA(0.15f));
            }
            _gearChip.anchoredPosition = new Vector2(hasInfo ? -170f : 0f, _gearChip.anchoredPosition.y);
            _infoChip.anchoredPosition = new Vector2(hasInfo ? 170f : 0f, _infoChip.anchoredPosition.y);

            var cls = CarClasses.ForLevel(1, _view);
            classText.text = LanguageService.GetUpper(cls.NameKey);
            _gearText.text = LanguageService.FormatUpper("car_gears", cls.Gears);
            if (garage != null) garage.Show(cls);

            prevButton.interactable = _view > 1;
            nextButton.interactable = _view < MaxViewable;
            _prev.Restyle(); _next.Restyle();
            _prev.icon.color = _view > 1 ? Color.white : Theme.Text3.WithA(0.5f);
            _next.icon.color = _view < MaxViewable ? Color.white : Theme.Text3.WithA(0.5f);
            _race.Interactable = playable;
            raceLabel.text = playable ? LanguageService.GetUpper("main_race") : LanguageService.GetUpper("main_locked");
            if (_race.icon != null) _race.icon.text = playable ? Theme.IcFlag : Theme.IcLock;

            // kariyer çizgisi
            for (int l = 1; l <= _segments.Length; l++)
            {
                var seg = _segments[l - 1];
                bool won = st.BestRank[l - 1] == 1;
                bool open = Progression.CanPlay(st, l);
                Color c = won ? Theme.Accent : open ? Theme.Text2.WithA(0.55f) : new Color(1f, 1f, 1f, 0.1f);
                seg.SetSolid(c);
                var rt = seg.rectTransform;
                bool sel = l == _view;
                rt.sizeDelta = new Vector2(rt.sizeDelta.x, sel ? 14f : 8f);
                seg.SetOutline(sel ? 3f : 0f, Color.white, Color.white);
            }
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
            if (_moneyPill != null) { Tw.Kill(_moneyPill); Tw.Scale(_moneyPill, 1.06f, 1f, 0.3f, Ease.OutCubic); }
        }

        /// <summary>Kart satın alınca: kartın üstünde kısa bir parıltı.</summary>
        public void Celebrate(UpgradeCard card)
        {
            if (card == null || _safe == null) return;
            var burst = UiBurst.On(_safe);
            Vector2 local = _safe.InverseTransformPoint(card.IconWorld);
            burst.Sparkle(local, card.Accent, 14, 200f);
        }

        void Intro()
        {
            U.PopIn(_moneyPill, 0.02f, 1f, 24f);
            U.PopIn((RectTransform)settingsButton.transform, 0.06f, 1f, 24f);
            U.PopIn((RectTransform)mapButton.transform, 0.08f, 1f, 24f);
            U.PopIn(_header, 0.1f, 1f, 30f);
            U.PopIn(_carInfo, 0.2f, 1f, -20f);
            U.PopIn(_upgrades, 0.26f, 1f, -40f);
            for (int i = 0; i < cards.Count; i++) U.PopIn((RectTransform)cards[i].transform.parent, 0.3f + i * 0.05f, 0.97f, -30f);
            U.PopIn(_raceWrap, 0.42f, 0.98f, -40f);
        }

        void Build()
        {
            var canvas = U.Canvas("MainCanvas", transform);
            _safe = U.SafeArea(canvas);
            var safe = _safe;

            // Garaj fonu: kameranın temizleme rengi sis rengi olur; zemin uzakta sise karışır, ufukta dikiş kalmaz
            // (aynı işleme hattından geçtikleri için tonları birebir tutar). Üstteki koyu geçiş başlığı okunur kılar.
            var cam = Camera.main;
            if (cam != null && RenderSettings.fog)
            {
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = RenderSettings.fogColor;
            }
            // üst ve alt kenarlarda okunurluk için koyu geçiş (3D sahnenin önünde)
            var topShade = U.Rect("TopShade", canvas.transform, U.Top, U.Top, Vector2.zero, new Vector2(3000f, 820f));
            U.Shape(topShade, new Color(0.02f, 0.03f, 0.05f, 0.85f), new Color(0.02f, 0.03f, 0.05f, 0f), 0f).Feather = 0f;
            topShade.SetAsFirstSibling();
            var botShade = U.Rect("BottomShade", canvas.transform, U.Bottom, U.Bottom, Vector2.zero, new Vector2(3000f, 1000f));
            U.Shape(botShade, new Color(0.02f, 0.03f, 0.05f, 0f), new Color(0.02f, 0.03f, 0.05f, 0.92f), 0f).Feather = 0f;
            botShade.SetSiblingIndex(1);

            // ---- üst bar ----
            moneyText = U.Currency("Money", safe, U.TopLeft, U.Left, new Vector2(Theme.Gutter, -78f), new Vector2(330f, 88f), out _moneyPill);
            var set = U.IconButton("Settings", safe, U.TopRight, new Vector2(-Theme.Gutter - 44f, -78f), 88f, Theme.IcSettings, OpenSettings);
            settingsButton = set.button;
            var map = U.IconButton("Map", safe, U.TopRight, new Vector2(-Theme.Gutter - 44f - 88f - Theme.Gap, -78f), 88f, Theme.IcRoute, OpenMap);
            mapButton = map.button;
            mapLabel = null;

            // ---- kariyer başlığı ve bölüm seçimi ----
            _header = U.Rect("Header", safe, U.Top, new Vector2(0f, -290f), new Vector2(1000f, 250f));
            _careerCaption = U.Caption("Career", _header, U.Top, new Vector2(0f, -34f), new Vector2(700f, 40f), "", 28f);
            levelText = U.Text("Level", _header, U.Center, new Vector2(0f, 4f), new Vector2(560f, 120f), 104f, Theme.Font.Title, Theme.Style.Shadow);
            levelText.characterSpacing = 2f;
            _prev = U.IconButton("Prev", _header, U.Center, new Vector2(-370f, 4f), 96f, Theme.IcChevronLeft, () => Step(-1));
            _next = U.IconButton("Next", _header, U.Center, new Vector2(370f, 4f), 96f, Theme.IcChevronRight, () => Step(1));
            _prev.icon.fontSize = 64f; _next.icon.fontSize = 64f;
            prevButton = _prev.button; nextButton = _next.button;
            const float segW = 58f, segGap = 8f;
            float segX0 = -(Progression.LevelsPerWorld * segW + (Progression.LevelsPerWorld - 1) * segGap) * 0.5f + segW * 0.5f;
            for (int i = 0; i < _segments.Length; i++)
            {
                var srt = U.Rect("Seg" + (i + 1), _header, U.Center, new Vector2(segX0 + i * (segW + segGap), -84f), new Vector2(segW, 8f));
                _segments[i] = U.Shape(srt, Color.white, Color.white, 3f, 6f);
                _segments[i].Chamfer = true;
            }

            // ---- araç bilgisi (aracın altında) ----
            _carInfo = U.Rect("CarInfo", safe, U.Bottom, new Vector2(0f, 760f), new Vector2(1000f, 170f));
            classText = U.Text("Class", _carInfo, U.Top, new Vector2(0f, -40f), new Vector2(900f, 90f), 76f, Theme.Font.Title, Theme.Style.Shadow);
            Theme.Caps(classText, 4f);
            _gearText = U.Chip("Gears", _carInfo, U.Bottom, new Vector2(0f, 40f), new Vector2(300f, 62f), Theme.IcSpeed, Theme.Text2, out _, 28f);
            _gearChip = (RectTransform)_gearText.transform.parent;
            infoText = U.Chip("Info", _carInfo, U.Bottom, new Vector2(170f, 40f), new Vector2(300f, 62f), Theme.IcTrophy, Theme.Gold, out _infoShape, 28f);
            _infoChip = (RectTransform)infoText.transform.parent;

            // ---- yükseltmeler ----
            _upgrades = U.Rect("UpgradesHeader", safe, U.Bottom, new Vector2(0f, 606f), new Vector2(1000f, 44f));
            _upgradesCaption = U.Caption("Caption", _upgrades, U.Left, new Vector2(200f, 0f), new Vector2(400f, 44f), "", 26f, TextAlignmentOptions.Left);
            var line = U.Shape("Line", _upgrades, U.Right, new Vector2(-280f, 0f), new Vector2(560f, 2f), Theme.Stroke, Theme.StrokeHi, 0f);
            line.Horizontal = true; line.Feather = 0.5f;
            for (int i = 0; i < 4; i++)
            {
                float x = (i % 2 == 0 ? -1f : 1f) * 254f;
                float y = i < 2 ? 482f : 296f;
                var wrap = U.Rect("CardWrap" + i, safe, U.Bottom, new Vector2(x, y), new Vector2(492f, 170f));
                cards.Add(UpgradeCard.Create(wrap, (UpgradeKind)i, this));
            }

            // ---- YARIŞ ----
            _raceWrap = U.Rect("RaceWrap", safe, U.Bottom, new Vector2(0f, 120f), new Vector2(1000f, 156f));
            _race = U.Button("Race", _raceWrap, U.Center, Vector2.zero, new Vector2(1000f, 156f), BtnKind.Primary, "-", Theme.IcFlag, 76f, true, PressRace);
            _race.label.characterSpacing = 6f;
            raceButton = _race.button;
            raceLabel = _race.label;
            Shine.Add((RectTransform)_race.transform, 0.32f, _race.icon, _race.label);

            // ---- açılır paneller ----
            _map = LevelMapPanel.Create(transform, this);
            _settings = SettingsPanel.Create(transform);
        }
    }
}
