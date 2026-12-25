using System.Collections.Generic;
using System.Globalization;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Yarış sonucu: oyuncu bitirince ya da oyun dışı kalınca açılır. Üstte sıra taşı, başlık (KAZANDIN / İYİ YARIŞ / YENİLDİN / OYUN DIŞI) ve
    /// süre; altta bölümün üç hedefi (alınan yıldızlar; günün pistinde madalyalar), sıralama satırları (sıra, araba rengi, ad, süre ya da fark; henüz bitirmeyenler için kalan yoldan tahmini fark), sayarak artan
    /// kazanç, yeni bölüm yazısı; kaybedince en ucuz yükseltmeyi hemen aldıran öneri, araba kazanılınca o arabaya bindiren panel. Ana eylem: kazanınca SONRAKİ BÖLÜM, değilse
    /// TEKRAR DENE (sahne yüklenmeden hemen başlar). Son bölüm kazanılınca önce yeni dünya tanıtılır. Ödül panel açılırken bir kez işlenir (GameSession.CommitRace aynı yarış
    /// kimliğini ikinci kez işlemez).
    /// </summary>
    public sealed class RewardPanel : MonoBehaviour
    {
        public RaceSession session;
        public RectTransform parent;

        public GameObject panel;
        public TMP_Text titleText, timeText, rewardText, unlockedText, hintText;
        public TMP_Text[] rowRank = new TMP_Text[5], rowName = new TMP_Text[5], rowStatus = new TMP_Text[5];
        public Button retryButton, garageButton, nextButton;

        public long LastReward { get; private set; }
        public bool IsOpen => panel != null && panel.activeSelf;
        public bool CanGoNext => nextButton != null && nextButton.gameObject.activeSelf;
        public int CommitCount { get; private set; }

        RaceResult _result; RaceOutcome _getiri; bool _bindi; UcluSatir _uclu;
        bool Gunluk => session.DailyTrack.HasValue;
        /// <summary>Bu yarışla kazanılan araba (−1 = yok).</summary>
        public int NewCar => _getiri.NewCar;
        bool _unlocked;
        RectTransform _root, _ust, _alt, _kazanc, _oneri, _butonlar;
        UiTas _tas; TMP_Text _tasYazi, _rewardCaption, _oneriAd;
        readonly RectTransform[] _rows = new RectTransform[5]; readonly UiKalip[] _rowBg = new UiKalip[5]; readonly UiShape[] _rowRenk = new UiShape[5];
        CanvasGroup _dim; KalipDugme _next, _retry, _garage, _al; UiBurst _burst; UpgradeKind _oneriTur; NewWorldPanel _yeni;
        public NewWorldPanel NewWorld => _yeni;

        void Awake()
        {
            if (panel == null) Build();
            panel.SetActive(false);
        }

        void OnEnable()
        {
            if (session == null) return;
            session.Completed += OnCompleted;
            if (session.race != null) session.race.Restarted += Hide;
            LanguageService.Changed += Redraw;
        }

        void OnDisable()
        {
            if (session == null) return;
            session.Completed -= OnCompleted;
            if (session.race != null) session.race.Restarted -= Hide;
            LanguageService.Changed -= Redraw;
        }

        void Hide()
        {
            if (panel != null) panel.SetActive(false);
            Sustur(); ShowHud(true);
        }

        /// <summary>Gecikmeli sesler, titreşimler ve parıltılar kapanan sayfadan sonraki yarışa sarkmaz.</summary>
        void Sustur()
        {
            if (rewardText == null || _root == null) return;
            Tw.Kill(rewardText); Tw.Kill(rewardText.transform); Tw.Kill(unlockedText); Tw.Kill(unlockedText.transform); Tw.Kill(_root); Tw.Kill(_ust); Tw.Kill(_dim);
            if (_uclu != null) for (int i = 0; i < 3; i++) Tw.Kill(_uclu.Simge(i));
            rewardText.transform.localScale = unlockedText.transform.localScale = Vector3.one; _ust.anchoredPosition = Vector2.zero;
        }

        /// <summary>Sonuç açıkken yarış göstergesi ve bölüm etiketi gizlenir (üst üste binmesin).</summary>
        void ShowHud(bool on)
        {
            var hud = FindAnyObjectByType<RaceHud>();
            if (hud != null) hud.SetVisible(on);
            if (session != null && session.levelText != null) session.levelText.gameObject.SetActive(on);
        }

        void OnCompleted(RaceResult r)
        {
            _result = r;
            var s = GameSession.Instance;
            LastReward = 0; _getiri = new RaceOutcome { NewCar = -1 }; _bindi = false;
            if (s != null && session.RaceToken > 0)
            {
                LastReward = s.CommitRace(session.RaceToken, r); _getiri = s.Outcome;
                if (LastReward > 0) CommitCount++;
            }
            _unlocked = _getiri.LevelUnlocked || _getiri.WorldUnlocked || _getiri.AllDone;
            Redraw();
            panel.SetActive(true);
            ShowHud(false);
            PlayShow();
        }

        // ---- şov ----

        void PlayShow()
        {
            bool won = !_result.Out && _result.Rank == 1;
            Tw.Kill(rewardText); Tw.Fade(_dim, 0f, 1f, .3f);
            Belir(_tas.transform, .1f, 2.2f); Belir(titleText.transform, .35f, .6f); Belir(timeText.transform.parent, .5f, .6f);
            for (int i = 0; i < _rows.Length; i++) { float y = _rows[i].anchoredPosition.y; Kay(_rows[i], new Vector2(i % 2 == 0 ? 160f : -160f, y), new Vector2(0f, y), .5f + .09f * i); }
            // yıldızlar ve madalyalar tek tek düşer; yeni alınan parlar
            Kay(_uclu.Rt, _uclu.Rt.anchoredPosition + new Vector2(0f, -40f), _uclu.Rt.anchoredPosition, .55f); int alinan = Alinan(), eski = Eski();
            for (int i = 0; i < 3; i++)
            {
                var t = _uclu.Simge(i); Tw.Kill(t); bool yeni = (alinan >> i & 1) != 0 && (eski >> i & 1) == 0; Tw.Scale(t, yeni ? 2f : .6f, 1f, .32f, Ease.OutBack, .8f + .22f * i);
                if (yeni) Tw.Delay(t, 1f + .22f * i, () => { _burst.Sparkle(LocalOf((RectTransform)t), Stil.Sari, 12, 170f); UiSound.Play(SfxSynth.Purchase(), .45f); Haptics.Pulse(.45f); });
            }
            Kay(_kazanc, new Vector2(0f, _kazanc.anchoredPosition.y - 60f), _kazanc.anchoredPosition, .9f);
            if (_oneri.gameObject.activeSelf) Kay(_oneri, new Vector2(0f, _oneri.anchoredPosition.y - 60f), _oneri.anchoredPosition, 1.1f);
            Kay(_butonlar, new Vector2(0f, -110f), Vector2.zero, 1f);
            long target = LastReward; int lastTick = -1; rewardText.text = "+" + MoneyFormat.Short(0);
            Tw.To(rewardText, 0.9f, k =>
            {
                rewardText.text = "+" + MoneyFormat.Short((long)(target * k)); int tick = (int)(k * 12f);
                if (tick != lastTick && target > 0) { lastTick = tick; UiSound.Play(SfxSynth.Click(), 0.2f); }
            }, Ease.OutCubic, 1.0f).OnComplete(() =>
            {
                rewardText.text = "+" + MoneyFormat.Short(target); if (target <= 0) return;
                Tw.Scale(rewardText.transform, 1.15f, 1f, 0.3f, Ease.OutBack); _burst.Sparkle(LocalOf(rewardText.rectTransform), Stil.Sari, 12, 200f); UiSound.Play(SfxSynth.Purchase(), 0.5f);
            });
            if (_unlocked) { Belir(unlockedText.transform, 1.6f, 1.5f); Tw.Delay(unlockedText, 1.7f, () => { _burst.Sparkle(LocalOf(unlockedText.rectTransform), Stil.Yesil, 14, 220f); UiSound.Play(SfxSynth.Unlock(), 0.7f); Haptics.Pulse(0.6f); }); }
            if (won)
            {
                Tw.Delay(_root, 0.25f, () => _burst.Confetti(new Vector2(-320f, 200f), 40)); Tw.Delay(_root, 0.4f, () => _burst.Confetti(new Vector2(320f, 200f), 40)); Haptics.Pulse(1f);
            }
            else if (_result.Out) { Tw.Shake(_ust, 24f, 0.45f); Haptics.Pulse(0.8f); }
        }

        /// <summary>Bu yarışta alınan hedefler (günün pistinde madalya basamakları) ve önceden alınmış olanlar, bit olarak.</summary>
        int Alinan() => Gunluk ? (_result.Out ? 0 : (1 << Daily.MedalFor(session.DailyTrack.Value, _result.TimeSeconds)) - 1) : _result.Out ? 0 : _result.Stars;
        int Eski() => Gunluk ? (1 << _getiri.MedalBefore) - 1 : _getiri.StarsBefore;

        static void Belir(Transform t, float gecik, float bas) { var g = U.Group(t.gameObject); Tw.Kill(g); Tw.Kill(t); g.alpha = 0f; Tw.Fade(g, 0f, 1f, .14f, Ease.OutQuad, gecik); Tw.Scale(t, bas, 1f, .34f, Ease.OutBack, gecik); }
        static void Kay(RectTransform t, Vector2 bas, Vector2 son, float gecik) { var g = U.Group(t.gameObject); Tw.Kill(g); Tw.Kill(t); g.alpha = 0f; Tw.Fade(g, 0f, 1f, .2f, Ease.OutQuad, gecik); Tw.Move(t, bas, son, .36f, Ease.OutCubic, gecik); }

        Vector2 LocalOf(RectTransform rt) => _burst.transform.InverseTransformPoint(rt.position);

        void Redraw()
        {
            if (session == null || session.race == null || session.race.Player == null || titleText == null) return;
            var r = _result; bool won = !r.Out && r.Rank == 1; var s = GameSession.Instance; int level = session.Level;
            _tas.Ton = r.Out ? Ton.Kirmizi : won ? Ton.Sari : Ton.Buz; _tasYazi.text = r.Out ? "!" : r.Rank.ToString(); _tasYazi.color = UiKalip.Yazi(_tas.Ton);
            titleText.text = r.Out ? LanguageService.Get("res_out") : won ? LanguageService.Get("res_win") : r.Rank <= 3 ? LanguageService.Get("res_podium") : LanguageService.Get("res_lose");
            timeText.text = (Gunluk ? LanguageService.Get("daily_title") + ", " + LanguageService.Format("res_time", GoalText.Seconds(r.TimeSeconds)) : LanguageService.Format("res_level_time", level, GoalText.Seconds(r.TimeSeconds))) + (_getiri.Record ? "  <color=#FFC41F>" + LanguageService.Get("res_best") + "</color>" : "");
            unlockedText.text = _unlocked ? LanguageService.Get(_getiri.AllDone ? "main_world_done" : level >= Progression.LevelsPerWorld ? "res_unlocked_world" : "res_unlocked") : ""; _rewardCaption.text = LanguageService.Get("res_reward");
            if (Gunluk) { _uclu.Madalyalar(session.DailyTrack.Value, r.Out ? 0 : Daily.MedalFor(session.DailyTrack.Value, r.TimeSeconds)); if (s != null && !r.Out) unlockedText.text = LanguageService.Format("daily_streak", s.DailyStreak); }
            else if (session.Goals != null) _uclu.Hedefler(session.Goals.Goals, (r.Out ? 0 : r.Stars) | _getiri.StarsBefore);

            var standings = session.Standings; var player = session.race.Player;
            float winnerTime = standings.Count > 0 && standings[0].Finished ? standings[0].FinishTime : -1f, lastGap = 0f;
            for (int row = 0; row < rowName.Length; row++)
            {
                RacerEntry e = row < standings.Count ? standings[row] : null; bool me = e != null && e.IsPlayer;
                rowRank[row].text = e != null ? (row + 1).ToString() : ""; rowName[row].text = e != null ? RaceResultPanel.DisplayName(e) : "";
                Color sc = Stil.Murekkep; rowStatus[row].text = e != null ? RowTime(e, player, winnerTime, ref lastGap, out sc) : ""; rowStatus[row].color = sc;
                Theme.Apply(rowName[row], me ? Theme.Font.Bold : Theme.Font.Body); _rowBg[row].Ton = me ? Ton.SariSatir : Ton.BuzSatir;
                if (e != null) _rowRenk[row].SetSolid(e.Paint);
                _rows[row].gameObject.SetActive(e != null);
            }

            // araba kazanıldıysa: adı, huyu ve BİN; yoksa kaybedince birinciye kalan süre ve en ucuz yükseltme
            bool araba = _getiri.NewCar >= 0 && s != null; hintText.text = won ? "" : Fark(standings); _oneri.gameObject.SetActive(araba || !won && !_unlocked && !Gunluk); var resim = _oneri.Find("Resim").GetComponentInChildren<RawImage>();
            _al.simge.gameObject.SetActive(!araba);
            if (araba)
            {
                int c = _getiri.NewCar; var adlar = new List<string>(); foreach (int a in _getiri.NewCars ?? new List<int> { c }) adlar.Add(WorldNames.Car(Cars.World(a), Cars.Slot(a))); hintText.text = LanguageService.Format("car_new", string.Join(", ", adlar)); _oneriAd.text = LanguageService.Get(Cars.Class(c).NameKey); Stil.Degistir(resim, "car");
                _al.label.text = LanguageService.Get("car_use"); _al.Interactable = !_bindi;
            }
            else if (s != null)
            {
                long ucuz = long.MaxValue; _oneriTur = UpgradeKind.Acceleration;
                for (int k = 0; k < Yuk.Length; k++) { var t = (UpgradeKind)k; if (Progression.IsMaxed(s.State, t)) continue; long c = Progression.Cost(s.State, s.Balance, t); if (c < ucuz) { ucuz = c; _oneriTur = t; } }
                if (ucuz == long.MaxValue) _oneri.gameObject.SetActive(false);   // her şey en üst seviyede
                int sv = s.State.Level(_oneriTur); _oneriAd.text = LanguageService.Get(Yuk[(int)_oneriTur]) + "  <size=78%><color=#56638C>" + LanguageService.Format("res_next_level", sv, sv + 1) + "</color></size>";
                Stil.Degistir(resim, YukSimge[(int)_oneriTur]); _al.label.text = ucuz == long.MaxValue ? LanguageService.Get("upg_max") : MoneyFormat.Short(ucuz); _al.Interactable = Progression.CanBuy(s.State, s.Balance, _oneriTur);
            }

            bool hasNext = !Gunluk && won && s != null && Progression.Next(s.State, session.world, level).world > 0, garage = s != null && SceneFlow.InBuild(SceneFlow.Main);
            nextButton.gameObject.SetActive(hasNext); garageButton.gameObject.SetActive(garage);
            _next.label.text = LanguageService.Get("res_next"); _retry.label.text = Gunluk && s != null ? LanguageService.Format("daily_try_again", s.DailyTries) : LanguageService.Get(hasNext ? "res_retry" : "res_retry_long"); _retry.Interactable = !Gunluk || s != null && s.DailyTries > 0; _garage.label.text = LanguageService.Get("res_garage");
            Yerlestir(hasNext, garage);
        }

        /// <summary>Alt bölüm: düğmeler, kazanç, öneri, tablo alttan yukarı dizilir; ekrana sığmazsa birlikte küçülür.</summary>
        void Yerlestir(bool next, bool garage)
        {
            void K(KalipDugme d, Vector2 yer, Vector2 boy, Ton t, float punto) { var rt = (RectTransform)d.transform; rt.anchoredPosition = yer; rt.sizeDelta = boy; d.Ton = t; d.label.fontSizeMax = d.label.fontSize = punto; ((RectTransform)d.label.transform).sizeDelta = boy - new Vector2(60f, 30f); }
            const float en = 992f; bool ikinci = next || garage; float y0 = 44f, anaY = y0 + (ikinci ? 155f + 28f : 0f) + 105f;
            K(_next, new Vector2(0f, anaY), new Vector2(en, 210f), Ton.Sari, 80f);
            if (next) { float yan = garage ? (en - 28f) * .5f : en; K(_retry, new Vector2(garage ? -(yan + 28f) * .5f : 0f, y0 + 77f), new Vector2(yan, 155f), Ton.Mavi, 55f); K(_garage, new Vector2((yan + 28f) * .5f, y0 + 77f), new Vector2(yan, 155f), Ton.Mavi, 55f); }
            else { K(_retry, new Vector2(0f, anaY), new Vector2(en, 210f), Ton.Sari, 83f); K(_garage, new Vector2(0f, y0 + 77f), new Vector2(en, 155f), Ton.Mavi, 55f); }
            float y = anaY + 105f + 28f;
            if (_oneri.gameObject.activeSelf) { _oneri.anchoredPosition = new Vector2(0f, y + 115f); y += 230f + 28f; }
            _kazanc.anchoredPosition = new Vector2(0f, y + 62f); y += 124f + 24f;
            for (int i = 4; i >= 0; i--) if (_rows[i].gameObject.activeSelf) { _rows[i].anchoredPosition = new Vector2(0f, y + 53f); y += 106f + 11f; }
            y += 24f; _uclu.Rt.anchoredPosition = new Vector2(0f, y + UcluBoy * .5f); y += UcluBoy + 20f;
            float bos = _root.rect.height; if (bos < 100f) bos = 1920f; const float ust = UstBoy; float o = Mathf.Clamp(bos / (y + ust), .72f, 1f); _alt.localScale = _ust.localScale = Vector3.one * o;
        }

        /// <summary>Satırın süre sütunu: birinci için süre, bitirenler için farkı, yarıştakiler için kalan yoldan tahmini fark.</summary>
        static string RowTime(RacerEntry e, RacerEntry player, float winnerTime, ref float lastGap, out Color c)
        {
            c = Stil.Murekkep;
            if (e.IsOut) { c = UiKalip.Renk(Ton.Kirmizi, 2); return RaceResultPanel.Status(e); }
            if (e.Finished)
            {
                if (winnerTime < 0f || Mathf.Abs(e.FinishTime - winnerTime) < 0.005f) return LanguageService.Format("res_time", GoalText.Seconds(e.FinishTime));
                lastGap = e.FinishTime - winnerTime;
                return "+" + GoalText.Seconds(lastGap);
            }
            if (player != null && player.Finished && winnerTime >= 0f)
            {
                float v = e.Telemetry != null ? Mathf.Max(8f, e.Telemetry.SpeedKmh / 3.6f) : 20f;
                float eta = player.FinishTime + Mathf.Max(0f, player.Distance - e.Distance) / v;
                lastGap = Mathf.Max(lastGap + 0.1f, eta - winnerTime);   // tahmin sırayla artsın (arkadaki daha önde bitemez)
                return "+" + GoalText.Seconds(lastGap);
            }
            return RaceResultPanel.Status(e);
        }

        /// <summary>Kaybedince: birinciye kalan süre; oyun dışıysa ne yapmalı.</summary>
        string Fark(IReadOnlyList<RacerEntry> standings)
        {
            if (_result.Out) return LanguageService.Get("res_suggest_out");
            if (standings.Count > 0 && standings[0].Finished && !standings[0].IsPlayer) return LanguageService.Format("res_gap", GoalText.Seconds(Mathf.Max(0.1f, _result.TimeSeconds - standings[0].FinishTime)));
            return LanguageService.Get("res_win_needed");
        }

        void Al()
        {
            var s = GameSession.Instance; if (s == null) return;
            if (_getiri.NewCar >= 0) { if (_bindi) return; _bindi = true; s.SelectedCar = _getiri.NewCar; }
            else if (!s.TryBuy(_oneriTur)) return;
            UiSound.Play(SfxSynth.Upgrade(), 0.8f); Haptics.Pulse(0.5f); _burst.Sparkle(LocalOf((RectTransform)_al.transform), Stil.Yesil, 14, 200f); Redraw(); Tw.Scale(_oneri, 1.04f, 1f, .3f, Ease.OutBack);
        }

        public void Retry()
        {
            if (SceneFlow.Again(GameSession.Instance, session)) Hide();
        }

        public void Garage() => SceneFlow.ToMain();

        public void Next()
        {
            var s = GameSession.Instance;
            if (s == null) return;
            var (w, l) = Progression.Next(s.State, session.world, session.Level);
            if (w <= 0) return;
            if (w == session.world) { SceneFlow.StartRace(s, l, w); return; }
            if (_yeni == null) _yeni = NewWorldPanel.Show(transform, w, () => SceneFlow.StartRace(s, l, w));
        }

        static readonly string[] Yuk = { "upg_accel", "upg_speed", "upg_tire", "upg_energy" }, YukSimge = { "accel", "speed", "tire", "energy" };
        const float UstBoy = 545f, UcluBoy = 214f;

        // ---- kurulum ----

        void Build()
        {
            var canvas = U.Canvas("RewardCanvas", transform, 12); var p = U.Stretch("RewardPanel", canvas.transform); panel = p.gameObject;
            var dimRt = U.Stretch("Dim", p); U.Shape(dimRt, Stil.Gece.WithA(.42f), Stil.Gece.WithA(.42f), 0f, 0f, true).Feather = 0f; Stil.Perde(dimRt, 330f, 540f, .62f); _dim = U.Group(dimRt.gameObject);
            _root = U.SafeArea(canvas); _root.SetParent(p, true);

            // ---- üst: sıra taşı, başlık, süre ----
            _ust = U.Rect("Ust", _root, U.Top, U.Top, Vector2.zero, new Vector2(1080f, UstBoy));
            var tk = U.Rect("Tas", _ust, U.Top, new Vector2(0f, -172f), new Vector2(262f, 262f)); tk.gameObject.AddComponent<Floaty>().amp = 8f;
            var golge = U.Rect("Golge", tk, U.Center, new Vector2(0f, -12f), new Vector2(262f, 262f)).gameObject.AddComponent<UiTas>(); golge.Duz = true; golge.Ton = Ton.Koyu; golge.color = new Color(.7f, .7f, .7f, .5f); golge.raycastTarget = false;
            _tas = Stil.Tas("Yuz", tk, U.Center, Vector2.zero, 262f, Ton.Sari, out _tasYazi, 140f);
            titleText = Stil.Sert(Stil.Yazi("Title", _ust, U.Top, new Vector2(0f, -372f), new Vector2(1000f, 140f), 126f, Color.white, Theme.Font.Title), .7f);
            timeText = Stil.Etiket("Time", _ust, U.Top, U.Top, new Vector2(0f, -450f), 80f, 44f, Color.white);

            // ---- alt ----
            _alt = U.Rect("Alt", _root, U.Bottom, U.Bottom, Vector2.zero, new Vector2(1080f, 1400f));
            for (int r = 0; r < 5; r++)
            {
                var row = _rows[r] = U.Rect("Row" + (r + 1), _alt, U.Bottom, Vector2.zero, new Vector2(992f, 106f)); _rowBg[r] = Stil.Kalip(row, Ton.BuzSatir, 22f, 0f, 8f);
                rowRank[r] = Stil.Yazi("Rank", row, U.Left, new Vector2(72f, 1f), new Vector2(70f, 90f), 55f, Stil.Murekkep, Theme.Font.Title);
                var c = U.Rect("Renk", row, U.Left, new Vector2(140f, 0f), new Vector2(44f, 54f)); _rowRenk[r] = U.Shape(c, Color.white, Color.white, 14f); _rowRenk[r].Chamfer = true; _rowRenk[r].SetOutline(5f, Stil.Murekkep, Stil.Murekkep);
                rowName[r] = Stil.Yazi("Name", row, U.Left, new Vector2(196f + 230f, 1f), new Vector2(460f, 90f), 50f, Stil.Murekkep, Theme.Font.Body, TextAlignmentOptions.Left);
                rowStatus[r] = Stil.Yazi("Status", row, U.Right, new Vector2(-44f - 150f, 1f), new Vector2(300f, 90f), 47f, Stil.Murekkep, Theme.Font.Bold, TextAlignmentOptions.Right);
            }
            _uclu = UcluSatir.Kur(_alt, U.Bottom, Vector2.zero, new Vector2(992f, UcluBoy), 108f, 40f, Color.white, Stil.Soluk);
            var zemin = U.Shape("Zemin", _uclu.Rt, U.Center, Vector2.zero, new Vector2(992f, UcluBoy + 26f), Stil.Murekkep.WithA(.74f), Stil.Murekkep.WithA(.74f), 26f); zemin.Chamfer = true; zemin.raycastTarget = false; zemin.transform.SetAsFirstSibling();   // hareketli manzaranın üstünde okunur
            _kazanc = U.Rect("Reward", _alt, U.Bottom, Vector2.zero, new Vector2(992f, 124f));
            Stil.Simge("coin", _kazanc, U.Left, new Vector2(68f, 0f), 112f).gameObject.AddComponent<Cevir>();
            _rewardCaption = Stil.Yazi("Caption", _kazanc, U.Left, new Vector2(145f + 150f, 34f), new Vector2(300f, 50f), 44f, Stil.Soluk, Theme.Font.Body, TextAlignmentOptions.Left);
            rewardText = Stil.Yazi("Value", _kazanc, U.Left, new Vector2(145f + 180f, -24f), new Vector2(360f, 90f), 83f, Stil.Sari, Theme.Font.Heavy, TextAlignmentOptions.Left);
            unlockedText = Stil.Yazi("Unlocked", _kazanc, U.Right, new Vector2(-240f, 0f), new Vector2(480f, 80f), 47f, Stil.Yesil, Theme.Font.Bold, TextAlignmentOptions.Right);

            _oneri = U.Rect("Hint", _alt, U.Bottom, Vector2.zero, new Vector2(992f, 230f)); Stil.Panel(_oneri);
            var ik = U.Rect("Resim", _oneri, U.Left, new Vector2(104f, 4f), new Vector2(128f, 128f)); Stil.Simge("tire", ik, U.Center, Vector2.zero, 128f);
            hintText = Stil.Yazi("Fark", _oneri, U.Left, new Vector2(190f + 240f, 36f), new Vector2(480f, 104f), 48f, Stil.Murekkep, Theme.Font.Bold, TextAlignmentOptions.Left); hintText.textWrappingMode = TextWrappingModes.Normal; hintText.lineSpacing = -14f;
            _oneriAd = Stil.Yazi("Oneri", _oneri, U.Left, new Vector2(190f + 240f, -56f), new Vector2(480f, 56f), 44f, Stil.Murekkep, Theme.Font.Body, TextAlignmentOptions.Left);
            _al = Stil.Dugme("Al", _oneri, U.Right, new Vector2(-33f - 135f, 4f), new Vector2(270f, 146f), Ton.Yesil, "-", "coin", 55f, Al, 50f);

            _butonlar = U.Stretch("Buttons", _alt);
            _next = Stil.Dugme("Next", _butonlar, U.Bottom, Vector2.zero, new Vector2(992f, 210f), Ton.Sari, "-", null, 80f, Next); _retry = Stil.Dugme("Retry", _butonlar, U.Bottom, Vector2.zero, new Vector2(492f, 155f), Ton.Mavi, "-", null, 55f, Retry); _garage = Stil.Dugme("Garage", _butonlar, U.Bottom, Vector2.zero, new Vector2(492f, 155f), Ton.Mavi, "-", null, 55f, Garage);
            nextButton = _next.button; retryButton = _retry.button; garageButton = _garage.button;
            _burst = UiBurst.On(_root); _burst.transform.SetAsLastSibling();
        }
    }
}
