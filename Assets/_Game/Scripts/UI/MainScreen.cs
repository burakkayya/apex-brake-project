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
    /// Ana ekran (dikey, güvenli alan): arkada seçili dünyanın manzarası ve önünde seçilen araba (<see cref="GarageCarDisplay"/>); üstte para,
    /// ayarlar, günün pisti, dünyanın adı, bölüm ve yıldızları; ortada oklarla (ya da kaydırarak) araba seçimi, altta arabanın adı ve huyu, dört
    /// yükseltme kartı ve Dünyalar, YARIŞ, Bölümler düğmeleri. Kazanılmamış araba kilitli görünür ve nasıl kazanılacağını söyler.
    /// </summary>
    public sealed class MainScreen : MonoBehaviour
    {
        public GarageCarDisplay garage;

        public TMP_Text moneyText, worldText, levelText, infoText, carText, carInfo, carCount, raceLabel, streakText;
        public Button raceButton, mapButton, worldsButton, settingsButton, dailyButton, prevCar, nextCar;
        public readonly List<UpgradeCard> cards = new List<UpgradeCard>();

        RectTransform _safe, _baslik, _raceWrap, _moneyPill;
        KalipDugme _race;
        LevelMapPanel _map; SettingsPanel _settings; WorldsPanel _worlds; DailyPanel _daily;
        RawImage _kilit; readonly RawImage[] _yildiz = new RawImage[3]; readonly List<int> _arabalar = new List<int>(); int _araba = -1;
        long _shownMoney = -1;
        int _view, _dunya; GameObject _gunNokta;

        public int ViewLevel => _view;
        public bool CanRace => GameSession.Instance != null && Progression.CanPlay(GameSession.Instance.State, _view) && CarOwned;
        /// <summary>Gösterilen araba (kilitli de olabilir).</summary>
        public int ViewCar => _araba;
        public bool CarOwned => GameSession.Instance != null && Cars.Owned(GameSession.Instance.State, _araba);
        public DailyPanel DailyPage => _daily;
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

        /// <summary>Açık dünyaların arabaları arasında gezer; kazanılmış arabada durunca o araba seçilir.</summary>
        public void StepCar(int dir)
        {
            if (_arabalar.Count == 0) return; int i = Mathf.Max(0, _arabalar.IndexOf(_araba)); ShowCar(_arabalar[(i + dir + _arabalar.Count) % _arabalar.Count]);
        }

        public void ShowCar(int car)
        {
            _araba = car; var s = GameSession.Instance; if (s != null && Cars.Owned(s.State, car)) s.SelectedCar = car;
            Refresh(); Tw.Kill(carText.transform); Tw.Scale(carText.transform, 1.08f, 1f, .25f, Ease.OutBack);
        }

        /// <summary>Kilitli arabanın nasıl kazanılacağı.</summary>
        public static string HowTo(int car)
        {
            int w = Cars.World(car); string ad = WorldNames.World(w);
            switch (Cars.Slot(car))
            {
                case 0: return LanguageService.Format("car_unlock_world", ad);
                case 1: return LanguageService.Format("car_unlock_level", ad, Cars.SecondAt);
                case 2: return LanguageService.Format("car_unlock_level", ad, Cars.ThirdAt);
                case 3: return LanguageService.Format("car_unlock_stars", ad, Cars.FourthStars);
                default: return LanguageService.Format("car_unlock_boss", ad, Rivals.Get(w, 0).Name);
            }
        }

        public void PressRace() { if (CanRace) SceneFlow.StartRace(GameSession.Instance, _view); }
        public void OpenDaily() { if (_daily != null) _daily.Open(); }
        public void OpenMap() { if (_map != null) _map.Open(); }
        public void OpenWorlds() { Binilebilir(); if (_worlds != null) _worlds.Open(); }
        /// <summary>Kilitli arabaya bakarken başka sayfaya geçince seçili arabaya dönülür (yarış düğmesi oralarda da çalışsın).</summary>
        public void Binilebilir() { var s = GameSession.Instance; if (s != null && !CarOwned) ShowCar(s.State.Car); }
        void OnApplicationFocus(bool odak) { if (odak) Refresh(); }   // arka planda gün dönmüş olabilir
        public void OpenSettings() { if (_settings != null) _settings.Open(); }

        public void Refresh()
        {
            var s = GameSession.Instance;
            if (s == null || moneyText == null) return;
            var st = s.State;
            if (_dunya != st.World) { _dunya = st.World; _view = s.SelectedLevel; }
            _arabalar.Clear(); for (int w = 1; w <= st.Worlds.Length && Progression.WorldOpen(st, w); w++) for (int i = 0; i < Cars.PerWorld; i++) _arabalar.Add(Cars.Id(w, i));
            if (!_arabalar.Contains(_araba)) _araba = st.Car; bool benim = Cars.Owned(st, _araba); int kac = 0; foreach (int a in _arabalar) if (Cars.Owned(st, a)) kac++;
            bool playable = Progression.CanPlay(st, _view); int best = st.BestRank[_view - 1];
            SetMoney(st.Money);
            worldText.text = LanguageService.Upper(WorldNames.World(st.World));
            levelText.text = LanguageService.Format("main_level_of", _view, Progression.LevelsPerWorld);
            infoText.text = !playable ? LanguageService.GetUpper("main_locked") : WorldNames.Level(st.World, _view) + (best > 0 ? "  ·  " + LanguageService.Format("main_best", LanguageService.Ordinal(best)) : "");
            var huy = Cars.Class(_araba); carText.text = WorldNames.Car(Cars.World(_araba), Cars.Slot(_araba)); carText.color = benim ? Color.white : Stil.Soluk;
            carInfo.text = benim ? $"<color=#FFC41F>{LanguageService.Get(huy.NameKey)}</color>  {LanguageService.Get(huy.InfoKey)}" : HowTo(_araba); carCount.text = LanguageService.Format("car_count", kac, Cars.Count);
            _kilit.gameObject.SetActive(!benim);
            for (int i = 0; i < 3; i++) Stil.Degistir(_yildiz[i], (st.Stars[_view - 1] >> i & 1) != 0 ? "star" : "star_bos");
            int seri = s.DailyStreak; streakText.text = seri.ToString(); streakText.transform.parent.gameObject.SetActive(seri > 0); _gunNokta.SetActive(s.DailyTries > 0 && s.DailyMedal == 0);
            if (garage != null) garage.Goster(st.World, _araba);
            playable &= benim; _race.Interactable = playable; raceLabel.text = LanguageService.GetUpper(playable ? "main_race" : "main_locked");
            foreach (var c in cards) c.Refresh();
            if (_map != null && _map.IsOpen) _map.Redraw();
            if (_worlds != null && _worlds.IsOpen) _worlds.Redraw();
            if (_daily != null && _daily.IsOpen) _daily.Redraw();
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
            U.PopIn(_moneyPill, .05f, 1f, 40f); U.PopIn((RectTransform)settingsButton.transform, .05f, 1f, 40f); U.PopIn((RectTransform)dailyButton.transform.parent, .15f, 1f, 40f);
            U.SlideIn(_baslik, .15f, -160f); U.PopIn((RectTransform)carText.transform.parent, .2f, 1f, -40f);
            for (int i = 0; i < cards.Count; i++) U.PopIn((RectTransform)cards[i].transform.parent, .27f + i * .07f, 1f, -110f);
            U.PopIn(_raceWrap, .55f, 1f, -110f);
        }

        void Build()
        {
            var canvas = U.Canvas("MainCanvas", transform); Stil.Perde(canvas.transform, 260f, 330f, .6f); _safe = U.SafeArea(canvas);

            // ---- üst: para, ayarlar, dünya ve bölüm ----
            moneyText = Stil.Para(_safe, U.TopLeft, U.TopLeft, new Vector2(44f, -44f), out _moneyPill);
            settingsButton = Stil.Dugme("Ayarlar", _safe, U.TopRight, new Vector2(-44f - 66f, -44f - 66f), new Vector2(133f, 133f), Ton.Koyu, null, "gear", 60f, OpenSettings, 76f).button;
            var gun = U.Rect("Gunun", _safe, U.TopRight, new Vector2(-110f, -265f), new Vector2(133f, 133f)); dailyButton = Stil.Dugme("Dugme", gun, U.Center, Vector2.zero, new Vector2(133f, 133f), Ton.Koyu, null, "calendar", 60f, OpenDaily, 76f).button;
            var nokta = U.Rect("Yeni", gun, U.TopRight, new Vector2(-8f, -8f), new Vector2(38f, 38f)); U.Shape(nokta, Stil.Sari, Stil.Sari, 19f).SetOutline(5f, Stil.Murekkep, Stil.Murekkep); nokta.gameObject.AddComponent<Vurus>(); _gunNokta = nokta.gameObject;
            var seri = U.Rect("Seri", gun, U.Bottom, U.Top, new Vector2(0f, -12f), new Vector2(133f, 66f)); U.Shape(seri, Stil.Murekkep, Stil.Murekkep, 22f).Chamfer = true; Stil.Simge("flame", seri, U.Left, new Vector2(40f, 1f), 50f);
            streakText = Stil.Yazi("Sayi", seri, U.Left, new Vector2(95f, 1f), new Vector2(60f, 56f), 43f, Color.white, Theme.Font.Heavy);
            _baslik = U.Rect("Baslik", _safe, U.TopLeft, U.TopLeft, new Vector2(55f, -205f), new Vector2(970f, 330f));
            worldText = Stil.Yazi("Dunya", _baslik, U.TopLeft, new Vector2(405f, -78f), new Vector2(810f, 160f), 144f, Color.white, Theme.Font.Title, TextAlignmentOptions.Left); Stil.Sert(worldText);
            levelText = Stil.Etiket("Bolum", _baslik, U.TopLeft, U.TopLeft, new Vector2(0f, -166f), 86f, 47f, Stil.Sari);
            // yıldızlar etiketin içinde: arka plan ne olursa olsun okunur
            levelText.transform.parent.GetComponent<EtiketEni>().bosluk = 78f + 3f * 62f; levelText.rectTransform.anchoredPosition += new Vector2(-93f, 0f);
            for (int i = 0; i < 3; i++) _yildiz[i] = Stil.Simge("star_bos", levelText.transform.parent, U.Right, new Vector2(-52f - (2 - i) * 62f, 0f), 56f);
            infoText = Stil.Etiket("Bilgi", _baslik, U.TopLeft, U.TopLeft, new Vector2(0f, -264f), 66f, 41f, Color.white); infoText.transform.parent.GetComponent<EtiketEni>().bosluk = 56f;

            // ---- alt: araba adı, yükseltmeler, düğmeler ----
            var orta0 = U.Rect("Kaydir", _safe, U.Center, Vector2.zero, Vector2.zero); orta0.anchorMin = Vector2.zero; orta0.anchorMax = Vector2.one; orta0.offsetMin = new Vector2(0f, 800f); orta0.offsetMax = new Vector2(0f, -560f); Stil.Dokunma(orta0); orta0.gameObject.AddComponent<Kaydir>().Oldu = StepCar;
            KalipDugme Ok(string ad, float x, int yon) { var d = Stil.Dugme(ad, _safe, new Vector2(x < 0f ? 1f : 0f, 0f), new Vector2(x, 930f), new Vector2(120f, 150f), Ton.Koyu, null, "back", 60f, () => StepCar(yon), 66f); if (yon > 0) d.simge.transform.localScale = new Vector3(-1f, 1f, 1f); return d; }
            prevCar = Ok("Onceki", 100f, -1).button; nextCar = Ok("Sonraki", -100f, 1).button; _kilit = Stil.Simge("lock_sari", _safe, U.Bottom, new Vector2(0f, 960f), 170f); _kilit.gameObject.AddComponent<Floaty>().amp = 6f;
            var ar = U.Rect("ArabaBilgi", _safe, U.Bottom, new Vector2(0f, 722f), new Vector2(992f, 130f));
            var zemin = U.Rect("Zemin", ar, U.Center, Vector2.zero, new Vector2(992f, 134f)); var koyu = Stil.Murekkep; koyu.a = .84f; U.Shape(zemin, koyu, koyu, 24f).Chamfer = true;   // kar ve kumda da okunur
            carText = Stil.Yazi("Araba", ar, U.TopLeft, new Vector2(396f, -35f), new Vector2(740f, 66f), 57f, Color.white, Theme.Font.Heavy, TextAlignmentOptions.Left); Stil.Sert(carText, .6f);
            carInfo = Stil.Yazi("Huy", ar, U.TopLeft, new Vector2(512f, -97f), new Vector2(972f, 54f), 42f, Color.white, Theme.Font.Bold, TextAlignmentOptions.Left); Theme.Apply(carInfo, Theme.Font.Bold, Theme.Style.Shadow);
            carCount = Stil.Yazi("Sayi", ar, U.TopRight, new Vector2(-151f, -35f), new Vector2(250f, 50f), 38f, Color.white, Theme.Font.Body, TextAlignmentOptions.Right); Theme.Apply(carCount, Theme.Font.Body, Theme.Style.Shadow);
            const float en = 231f, ara = 22.6f;
            for (int i = 0; i < 4; i++) cards.Add(UpgradeCard.Create(U.Rect("Kart" + i, _safe, U.Bottom, new Vector2((i - 1.5f) * (en + ara), 460f), new Vector2(en, 355f)), (UpgradeKind)i, this));
            _raceWrap = U.Rect("Dugmeler", _safe, U.Bottom, new Vector2(0f, 149f), new Vector2(992f, 210f));
            worldsButton = Stil.Dugme("Dunyalar", _raceWrap, U.Left, new Vector2(105f, 0f), new Vector2(210f, 210f), Ton.Mavi, null, "world", 60f, OpenWorlds, 112f).button;
            var orta = U.Rect("Yaris", _raceWrap, U.Center, Vector2.zero, new Vector2(516f, 210f)); orta.gameObject.AddComponent<Vurus>();
            _race = Stil.Dugme("Dugme", orta, U.Center, Vector2.zero, new Vector2(516f, 210f), Ton.Sari, "-", null, 96f, PressRace); raceButton = _race.button; raceLabel = _race.label;
            mapButton = Stil.Dugme("Bolumler", _raceWrap, U.Right, new Vector2(-105f, 0f), new Vector2(210f, 210f), Ton.Mavi, null, "map", 60f, OpenMap, 106f).button;

            _daily = DailyPanel.Create(transform); _worlds = WorldsPanel.Create(transform, this); _map = LevelMapPanel.Create(transform, this); _settings = SettingsPanel.Create(transform);
        }
    }
}
