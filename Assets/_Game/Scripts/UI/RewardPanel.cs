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
    /// Yarış sonucu: oyuncu bitirince ya da oyun dışı kalınca açılır. Üstte bölüm etiketi, büyük sıra (rengi sıraya göre) ve başlık
    /// (KAZANDIN / İYİ YARIŞ / YENİLDİN / OYUN DIŞI), süre; sıralama tablosu (sıra, araç rengi, ad, süre ya da farkı; henüz
    /// bitirmeyenler için kalan yoldan tahmini fark), kazanç kartı (sayarak artar) ve yeni bölüm satırı ya da kaybedince ipucu kartı.
    /// Tek ana eylem: kazanınca SONRAKİ BÖLÜM, değilse TEKRAR; ikincil TEKRAR / GARAJ. Kazanınca konfeti.
    /// Ödül panel açılırken bir kez işlenir (GameSession.CommitRace aynı yarış kimliğini ikinci kez işlemez).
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

        RaceResult _result;
        bool _unlocked;
        RectTransform _root, _hero, _glow, _titleRt, _timeRt, _board, _rewardRt, _unlockRt, _hintRt, _buttons;
        readonly RectTransform[] _rows = new RectTransform[5];
        readonly UiShape[] _rowBg = new UiShape[5], _rowSwatch = new UiShape[5], _rowStrip = new UiShape[5];
        TMP_Text _rankText, _caption, _boardTitle, _boardTime, _rewardCaption;
        UiShape _glowShape;
        CanvasGroup _dim;
        UiButton _next, _retry, _garage;
        UiBurst _burst;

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
            ShowHud(true);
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
            int before = s != null ? s.State.UnlockedLevel : 0;
            bool wasDone = s != null && s.State.WorldCompleted;
            LastReward = 0;
            if (s != null && session.RaceToken > 0)
            {
                LastReward = s.CommitRace(session.RaceToken, r);
                if (LastReward > 0) CommitCount++;
            }
            _unlocked = s != null && (s.State.UnlockedLevel > before || (!wasDone && s.State.WorldCompleted));
            Redraw();
            panel.SetActive(true);
            ShowHud(false);
            PlayShow();
        }

        // ---- şov ----

        void PlayShow()
        {
            bool won = !_result.Out && _result.Rank == 1;
            Tw.Kill(rewardText);
            Tw.Fade(_dim, 0f, 1f, 0.3f);
            U.PopIn((RectTransform)_caption.transform, 0.05f, 1f, 20f);
            var g = U.Group(_hero.gameObject);
            g.alpha = 0f;
            Tw.Fade(g, 0f, 1f, 0.2f, Ease.OutQuad, 0.12f);
            Tw.Scale(_hero, 1.35f, 1f, 0.5f, Ease.OutCubic, 0.12f);
            Tw.Scale(_glow, 0.4f, 1f, 0.8f, Ease.OutCubic, 0.1f);
            U.PopIn(_titleRt, 0.3f, 1f, -16f);
            U.PopIn(_timeRt, 0.38f, 1f, -16f);
            U.PopIn(_board, 0.45f, 0.98f, -30f);
            for (int i = 0; i < _rows.Length; i++) U.SlideIn(_rows[i], 0.55f + 0.06f * i, 120f);
            U.PopIn(_rewardRt, 0.9f, 0.98f, -20f);
            long target = LastReward;
            rewardText.text = "+" + MoneyFormat.Short(0);
            int lastTick = -1;
            Tw.To(rewardText, 0.9f, k =>
            {
                long v = (long)(target * k);
                rewardText.text = "+" + MoneyFormat.Short(v);
                int tick = (int)(k * 12f);
                if (tick != lastTick && target > 0) { lastTick = tick; UiSound.Play(SfxSynth.Click(), 0.2f); }
            }, Ease.OutCubic, 1.0f).OnComplete(() =>
            {
                rewardText.text = "+" + MoneyFormat.Short(target);
                if (target > 0)
                {
                    Tw.Scale(rewardText.transform, 1.15f, 1f, 0.3f, Ease.OutBack);
                    _burst.Sparkle(LocalOf(rewardText.rectTransform), Theme.Gold, 12, 200f);
                    UiSound.Play(SfxSynth.Purchase(), 0.5f);
                }
            });
            if (_unlockRt.gameObject.activeSelf)
            {
                U.PopIn(_unlockRt, 1.3f, 0.96f, -16f);
                Tw.Delay(_unlockRt, 1.6f, () =>
                {
                    var ic = _unlockRt.Find("IconBox/Icon")?.GetComponent<TMP_Text>();
                    if (ic == null) return;
                    ic.text = Theme.IcLockOpen;
                    Tw.Scale(ic.transform, 1.4f, 1f, 0.4f, Ease.OutBack);
                    _burst.Sparkle(LocalOf(ic.rectTransform), Theme.Accent, 14, 220f);
                    Haptics.Pulse(0.6f);
                });
            }
            if (_hintRt.gameObject.activeSelf) U.PopIn(_hintRt, 1.2f, 0.98f, -16f);
            _buttons.gameObject.SetActive(true);
            U.PopIn(_buttons, 1.35f, 1f, -40f);
            if (won)
            {
                Tw.Delay(_root, 0.25f, () => _burst.Confetti(new Vector2(-320f, -700f), 36));
                Tw.Delay(_root, 0.4f, () => _burst.Confetti(new Vector2(320f, -700f), 36));
                Haptics.Pulse(1f);
            }
            else if (_result.Out) { Tw.Shake(_hero, 24f, 0.45f); Haptics.Pulse(0.8f); }
        }

        Vector2 LocalOf(RectTransform rt) => _root.InverseTransformPoint(rt.position);

        void Redraw()
        {
            if (session == null || session.race == null || session.race.Player == null || titleText == null) return;
            var r = _result;
            var inv = CultureInfo.InvariantCulture;
            bool won = !r.Out && r.Rank == 1;
            Color rc = r.Out ? Theme.Red : Theme.RankColor(r.Rank);
            _caption.text = LanguageService.GetUpper("res_result") + "  ·  " + LanguageService.FormatUpper("hud_level", session.Level);
            if (r.Out) { Theme.Apply(_rankText, Theme.Font.Icons); _rankText.text = Theme.IcWarning; _rankText.fontSize = 200f; }
            else { Theme.Apply(_rankText, Theme.Font.Title, Theme.Style.Shadow); _rankText.text = LanguageService.Ordinal(r.Rank); _rankText.fontSize = 260f; }
            _rankText.color = rc;
            // nötr spot ışığı (renkli parıltı koyu zeminde bulanık kahverengiye dönüyordu); renk yalnız sıra rakamında
            var light = Color.Lerp(Theme.Hex(0x9FB4D6), rc, 0.15f);
            _glowShape.SetGradient(light.WithA(won ? 0.13f : 0.08f), light.WithA(won ? 0.13f : 0.08f));
            titleText.text = r.Out ? LanguageService.Get("res_out") : won ? LanguageService.Get("res_win") : r.Rank <= 3 ? LanguageService.Get("res_podium") : LanguageService.Get("res_lose");
            titleText.color = r.Out ? Theme.Red : Color.white;
            timeText.text = LanguageService.Format("res_time", r.TimeSeconds.ToString("0.0", inv));
            unlockedText.text = _unlocked ? LanguageService.Get("res_unlocked") : "";
            _unlockRt.gameObject.SetActive(_unlocked);
            var lockIc = _unlockRt.Find("IconBox/Icon")?.GetComponent<TMP_Text>();
            if (lockIc != null) lockIc.text = Theme.IcLock;
            _boardTitle.text = LanguageService.GetUpper("res_standings");
            _boardTime.text = LanguageService.GetUpper("res_time_col");
            _rewardCaption.text = LanguageService.GetUpper("res_reward");

            var standings = session.Standings;
            var player = session.race.Player;
            float winnerTime = standings.Count > 0 && standings[0].Finished ? standings[0].FinishTime : -1f;
            float lastGap = 0f;
            for (int row = 0; row < rowName.Length; row++)
            {
                RacerEntry e = row < standings.Count ? standings[row] : null;
                bool me = e != null && e.IsPlayer;
                rowRank[row].text = e != null ? (row + 1).ToString() : "";
                rowRank[row].color = Theme.RankColor(row + 1);
                rowName[row].text = e != null ? LanguageService.Upper(RaceResultPanel.DisplayName(e)) : "";
                rowName[row].color = me ? Color.white : Theme.Hex(0xDCE2EC);
                Color sc = Theme.Text2;
                rowStatus[row].text = e != null ? RowTime(e, player, winnerTime, ref lastGap, out sc) : "";
                rowStatus[row].color = sc;
                if (e != null) _rowSwatch[row].SetSolid(RaceManager.RacerColor(e.Index));
                _rowSwatch[row].gameObject.SetActive(e != null);
                _rowBg[row].SetGradient(me ? new Color(1f, 1f, 1f, 0.11f) : new Color(1f, 1f, 1f, row % 2 == 0 ? 0.035f : 0f),
                    me ? new Color(1f, 1f, 1f, 0.07f) : new Color(1f, 1f, 1f, row % 2 == 0 ? 0.035f : 0f));
                _rowStrip[row].gameObject.SetActive(me);
            }

            hintText.text = won ? "" : Hint(standings);
            _hintRt.gameObject.SetActive(!won && !_unlocked);

            var s = GameSession.Instance;
            int level = session.Level;
            bool hasNext = won && s != null && level < Progression.LevelsPerWorld && Progression.CanPlay(s.State, level + 1);
            bool garage = s != null && SceneFlow.InBuild(SceneFlow.Main);
            nextButton.gameObject.SetActive(hasNext);
            garageButton.gameObject.SetActive(garage);
            _next.label.text = LanguageService.Get("res_next");
            _retry.label.text = LanguageService.Get(hasNext ? "res_retry" : "res_retry_long");
            _garage.label.text = LanguageService.Get("res_garage");
            LayoutButtons(hasNext, garage);
        }

        /// <summary>Satırın süre sütunu: birinci için süre, bitirenler için farkı, yarıştakiler için kalan yoldan tahmini fark.</summary>
        static string RowTime(RacerEntry e, RacerEntry player, float winnerTime, ref float lastGap, out Color c)
        {
            var inv = CultureInfo.InvariantCulture;
            c = Theme.Text2;
            if (e.IsOut) { c = Theme.Red; return RaceResultPanel.Status(e); }
            if (e.Finished)
            {
                if (winnerTime < 0f || Mathf.Abs(e.FinishTime - winnerTime) < 0.005f) { c = Color.white; return e.FinishTime.ToString("0.0", inv); }
                lastGap = e.FinishTime - winnerTime;
                return "+" + lastGap.ToString("0.0", inv);
            }
            if (player != null && player.Finished && winnerTime >= 0f)
            {
                float v = e.Telemetry != null ? Mathf.Max(8f, e.Telemetry.SpeedKmh / 3.6f) : 20f;
                float eta = player.FinishTime + Mathf.Max(0f, player.Distance - e.Distance) / v;
                lastGap = Mathf.Max(lastGap + 0.1f, eta - winnerTime);   // tahmin sırayla artsın (arkadaki daha önde bitemez)
                return "~+" + lastGap.ToString("0.0", inv);
            }
            return RaceResultPanel.Status(e);
        }

        /// <summary>Kaybedince: birinciye kalan süre ve öneri (oyun dışıysa erken yavaşlama; değilse alınabilecek en ucuz yükseltme).</summary>
        string Hint(IReadOnlyList<RacerEntry> standings)
        {
            var inv = CultureInfo.InvariantCulture;
            string line1 = LanguageService.Get("res_win_needed");
            if (!_result.Out && standings.Count > 0 && standings[0].Finished && !standings[0].IsPlayer)
            {
                float gap = Mathf.Max(0.1f, _result.TimeSeconds - standings[0].FinishTime);
                line1 = LanguageService.Format("res_gap", gap.ToString("0.0", inv));
            }
            string line2;
            if (_result.Out) line2 = LanguageService.Get("res_suggest_out");
            else
            {
                var s = GameSession.Instance;
                UpgradeKind best = UpgradeKind.Acceleration; long bestCost = long.MaxValue;
                if (s != null)
                    for (int k = 0; k < 3; k++)
                    {
                        var kind = (UpgradeKind)k;
                        if (Progression.IsMaxed(s.State, kind)) continue;
                        long c = Progression.Cost(s.State, s.Balance, kind);
                        if (c < bestCost) { bestCost = c; best = kind; }
                    }
                string[] keys = { "upg_accel", "upg_speed", "upg_tire" };
                line2 = LanguageService.Format("res_suggest", LanguageService.Get(keys[(int)best]));
            }
            return line1 + "\n<size=82%><color=#A9B2C4>" + line2 + "</color></size>";
        }

        void LayoutButtons(bool next, bool garage)
        {
            var nrt = (RectTransform)nextButton.transform;
            var rrt = (RectTransform)retryButton.transform;
            var grt = (RectTransform)garageButton.transform;
            const float primaryY = 196f, secondY = 46f;
            nrt.anchoredPosition = new Vector2(0f, primaryY);
            if (next)
            {
                _retry.SetKind(BtnKind.Secondary);
                SetSize(rrt, new Vector2(garage ? 492f : 1000f, 116f), new Vector2(garage ? -254f : 0f, secondY), false);
                SetSize(grt, new Vector2(492f, 116f), new Vector2(254f, secondY), false);
            }
            else
            {
                _retry.SetKind(BtnKind.Primary);
                SetSize(rrt, new Vector2(1000f, 150f), new Vector2(0f, garage ? primaryY : 120f), true);
                SetSize(grt, new Vector2(1000f, 116f), new Vector2(0f, secondY), false);
            }
        }

        static void SetSize(RectTransform rt, Vector2 size, Vector2 pos, bool skew)
        {
            rt.sizeDelta = size; rt.anchoredPosition = pos;
            var b = rt.GetComponent<UiButton>();
            if (b != null)
            {
                b.body.Skew = skew ? size.y * Theme.ButtonSkew : 0f;
                if (b.label != null) { b.label.fontSize = skew ? 60f : 42f; var lrt = (RectTransform)b.label.transform; lrt.sizeDelta = new Vector2(size.x - 60f, size.y - 8f); }
                if (b.icon != null) b.icon.fontSize = skew ? 60f : 44f;
                b.Relayout();
            }
        }

        public void Retry()
        {
            var s = GameSession.Instance;
            if (s != null && session.RaceToken > 0) SceneFlow.StartRace(s, session.Level);
            else { Hide(); session.Load(session.Level); }
        }

        public void Garage() => SceneFlow.ToMain();

        public void Next()
        {
            var s = GameSession.Instance;
            if (s != null) SceneFlow.StartRace(s, session.Level + 1);
        }

        // ---- kurulum ----

        void Build()
        {
            var canvas = U.Canvas("RewardCanvas", transform, 12);
            var p = U.Stretch("RewardPanel", canvas.transform);
            panel = p.gameObject;
            var dimRt = U.Stretch("Dim", p);
            var dim = U.Shape(dimRt, new Color(0.03f, 0.04f, 0.06f, 0.93f), new Color(0.01f, 0.015f, 0.025f, 0.98f), 0f, 0f, true);
            dim.Feather = 0f;
            _dim = U.Group(dimRt.gameObject);
            _root = U.SafeArea(canvas);
            _root.SetParent(p, true);

            // ---- başlık bölgesi ----
            _glow = U.Rect("Glow", _root, U.Top, new Vector2(0f, -310f), new Vector2(700f, 380f));
            _glowShape = U.Shape(_glow, Theme.Gold.WithA(0.3f), Theme.Gold.WithA(0.3f), 300f);
            _glowShape.Feather = 220f;
            _glow.gameObject.AddComponent<Breathe>().min = 0.6f;
            _caption = U.Caption("Caption", _root, U.Top, new Vector2(0f, -96f), new Vector2(900f, 40f), "", 28f);
            _hero = U.Rect("Hero", _root, U.Top, new Vector2(0f, -300f), new Vector2(700f, 300f));
            _rankText = U.Text("Rank", _hero, U.Center, new Vector2(0f, 0f), new Vector2(700f, 300f), 260f, Theme.Font.Title, Theme.Style.Shadow);
            titleText = U.Text("Title", _root, U.Top, new Vector2(0f, -478f), new Vector2(1000f, 100f), 84f, Theme.Font.Title, Theme.Style.Shadow);
            titleText.characterSpacing = 3f;
            titleText.enableAutoSizing = true; titleText.fontSizeMin = 50; titleText.fontSizeMax = 84;
            _titleRt = (RectTransform)titleText.transform;
            timeText = U.Chip("Time", _root, U.Top, new Vector2(0f, -560f), new Vector2(280f, 60f), Theme.IcTimer, Theme.Text2, out _, 30f);
            _timeRt = (RectTransform)timeText.transform.parent;

            // ---- sıralama ----
            const float rowH = 76f;
            _board = U.Rect("Board", _root, U.Top, new Vector2(0f, -620f - 250f), new Vector2(1000f, 500f));
            U.Card(_board, 18f);
            _boardTitle = U.Caption("BoardTitle", _board, U.TopLeft, new Vector2(40f + 200f, -42f), new Vector2(400f, 36f), "", 24f, TextAlignmentOptions.Left, Theme.Text3);
            _boardTime = U.Caption("BoardTime", _board, U.TopRight, new Vector2(-40f - 150f, -42f), new Vector2(300f, 36f), "", 24f, TextAlignmentOptions.Right, Theme.Text3);
            for (int r = 0; r < 5; r++)
            {
                var row = U.Rect("Row" + (r + 1), _board, U.Top, new Vector2(0f, -90f - r * (rowH + 4f) - rowH * 0.5f), new Vector2(960f, rowH));
                _rows[r] = row;
                _rowBg[r] = U.Shape(row, Color.white, Color.white, 10f); _rowBg[r].Chamfer = true;
                var strip = U.Rect("Strip", row, U.Left, new Vector2(4f, 0f), new Vector2(8f, rowH - 16f));
                _rowStrip[r] = U.Shape(strip, Theme.AccentHi, Theme.Accent, 2f);
                rowRank[r] = U.Text("Rank", row, U.Left, new Vector2(64f, 1f), new Vector2(80f, rowH), 46f, Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Center);
                var sw = U.Rect("Swatch", row, U.Left, new Vector2(124f, 0f), new Vector2(10f, 44f));
                _rowSwatch[r] = U.Shape(sw, Color.white, Color.white, 3f, 4f);
                rowName[r] = U.Text("Name", row, U.Left, new Vector2(150f + 220f, 1f), new Vector2(440f, rowH), 40f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left);
                Theme.Caps(rowName[r], 2f);
                rowStatus[r] = U.Text("Status", row, U.Right, new Vector2(-30f - 150f, 1f), new Vector2(300f, rowH), 36f, Theme.Font.Bold, Theme.Style.Plain, TextAlignmentOptions.Right);
            }

            // ---- kazanç ----
            _rewardRt = U.Rect("Reward", _root, U.Top, new Vector2(0f, -1196f), new Vector2(1000f, 120f));
            var rs = U.Card(_rewardRt, 16f);
            rs.SetOutline(2f, Theme.Gold.WithA(0.45f), Theme.Gold.WithA(0.12f));
            _rewardCaption = U.Caption("Caption", _rewardRt, U.Left, new Vector2(40f + 200f, 0f), new Vector2(400f, 40f), "", 28f, TextAlignmentOptions.Left);
            var coin = U.Rect("Coin", _rewardRt, U.Right, new Vector2(-40f - 330f, 0f), new Vector2(66f, 66f));
            var cs = U.Shape(coin, Theme.Hex(0xFFDC6B), Theme.Hex(0xE8A317), 33f);
            cs.SetOutline(2f, new Color(1f, 1f, 1f, 0.6f), Theme.Hex(0xB8780A));
            U.Icon("Icon", coin, U.Center, Vector2.zero, 38f, Theme.IcCoin, Theme.Hex(0x5A3A00));
            rewardText = U.Text("Value", _rewardRt, U.Right, new Vector2(-40f - 140f, 2f), new Vector2(280f, 100f), 72f, Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Right, Theme.Gold);

            // ---- yeni bölüm ----
            _unlockRt = U.Rect("Unlock", _root, U.Top, new Vector2(0f, -1316f), new Vector2(1000f, 96f));
            var us = U.Shape(_unlockRt, Theme.Surface2, Theme.Surface, 14f);
            us.Chamfer = true; us.SetOutline(2f, Theme.Accent.WithA(0.6f), Theme.Accent.WithA(0.2f));
            var uib = U.Rect("IconBox", _unlockRt, U.Left, new Vector2(24f + 32f, 0f), new Vector2(64f, 64f));
            var uibs = U.Shape(uib, Theme.AccentHi, Theme.Accent, 10f); uibs.Chamfer = true;
            U.Icon("Icon", uib, U.Center, Vector2.zero, 40f, Theme.IcLock, Theme.Ink);
            unlockedText = U.Text("Text", _unlockRt, U.Left, new Vector2(110f + 400f, 1f), new Vector2(800f, 80f), 38f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left, Theme.Accent);

            // ---- ipucu (kaybedince) ----
            _hintRt = U.Rect("Hint", _root, U.Top, new Vector2(0f, -1330f), new Vector2(1000f, 124f));
            var hs = U.Shape(_hintRt, new Color(1f, 1f, 1f, 0.05f), new Color(1f, 1f, 1f, 0.03f), 14f);
            hs.Chamfer = true; hs.SetOutline(2f, Theme.Stroke, Theme.Stroke);
            U.Icon("Icon", _hintRt, U.Left, new Vector2(56f, 0f), 50f, Theme.IcInfo, Theme.Cyan);
            hintText = U.Text("Text", _hintRt, U.Left, new Vector2(100f + 430f, 0f), new Vector2(860f, 116f), 36f, Theme.Font.Body, Theme.Style.Plain, TextAlignmentOptions.Left, Color.white);
            hintText.richText = true; hintText.textWrappingMode = TextWrappingModes.Normal;

            // ---- düğmeler ----
            _buttons = U.Rect("Buttons", _root, U.Bottom, new Vector2(0f, 300f), new Vector2(1000f, 400f));
            _buttons.pivot = U.Bottom; _buttons.anchoredPosition = new Vector2(0f, 36f);
            _next = U.Button("Next", _buttons, U.Bottom, new Vector2(0f, 196f), new Vector2(1000f, 150f), BtnKind.Primary, "-", Theme.IcForward, 60f, true, Next);
            Shine.Add((RectTransform)_next.transform, 0.3f, _next.icon, _next.label);
            _retry = U.Button("Retry", _buttons, U.Bottom, new Vector2(-254f, 46f), new Vector2(492f, 116f), BtnKind.Secondary, "-", Theme.IcReplay, 42f, false, Retry);
            _garage = U.Button("Garage", _buttons, U.Bottom, new Vector2(254f, 46f), new Vector2(492f, 116f), BtnKind.Secondary, "-", Theme.IcGarage, 42f, false, Garage);
            foreach (var b in new[] { _next, _retry, _garage }) ((RectTransform)b.transform).pivot = U.Center;
            nextButton = _next.button; retryButton = _retry.button; garageButton = _garage.button;

            _burst = UiBurst.On(_root);
            _burst.transform.SetAsLastSibling();
        }
    }
}
