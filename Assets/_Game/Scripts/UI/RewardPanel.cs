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
    /// Ödül şovu: oyuncu bitirince ya da oyun dışı kalınca açılır. Dönen ışınların önünde sıra madalyası zıplar, KAZANDIN /
    /// İYİ YARIŞ / YENİLDİN / OYUN DIŞI başlığı gelir, süre ve sıralama satırları sırayla kayar, kazanç sayarak artar; kazanınca
    /// konfeti ve (açıldıysa) yeni bölüm kilidi açılır; kaybedince birinciye kalan süre ve bir öneri. TEKRAR, GARAJ ve (açıldıysa)
    /// SONRAKİ BÖLÜM. Ödül panel açılırken bir kez işlenir (GameSession.CommitRace aynı yarış kimliğini ikinci kez işlemez).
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
        RectTransform _root, _rays, _medal, _titleRt, _timeRt, _board, _rewardRt, _unlockRt, _hintRt, _buttons;
        RectTransform[] _rows = new RectTransform[5];
        UiShape _medalDisk, _raysShape;
        UiShape[] _rowBg = new UiShape[5];
        TMP_Text _medalText, _unlockIcon, _boardTitle;
        CanvasGroup _dim;
        ArcadeButton _next, _retry, _garage;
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

        void Hide() { if (panel != null) panel.SetActive(false); }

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
            PlayShow();
        }

        // ---- şov ----

        void PlayShow()
        {
            bool won = !_result.Out && _result.Rank == 1;
            Tw.Kill(rewardText);
            Tw.Fade(_dim, 0f, 1f, 0.3f);
            _rays.gameObject.SetActive(!_result.Out);
            Tw.Scale(_rays, 0.2f, 1f, 0.7f, Ease.OutCubic, 0.1f);
            Tw.Scale(_medal, 0f, 1f, 0.75f, Ease.OutElastic, 0.15f);
            U.PopIn(_titleRt, 0.45f, 1.6f, 0f);
            U.PopIn(_timeRt, 0.6f, 0.8f, -20f);
            U.PopIn(_board, 0.7f, 0.9f, -40f);
            for (int i = 0; i < _rows.Length; i++)
            {
                var rt = _rows[i];
                Vector2 p = rt.anchoredPosition;
                var g = U.Group(rt.gameObject); g.alpha = 0f;
                Tw.Fade(g, 0f, 1f, 0.2f, Ease.OutQuad, 0.8f + 0.07f * i);
                Tw.Move(rt, p + new Vector2(500f, 0f), p, 0.35f, Ease.OutCubic, 0.8f + 0.07f * i);
            }
            U.PopIn(_rewardRt, 1.15f, 0.6f, -20f);
            long target = LastReward;
            rewardText.text = "+" + MoneyFormat.Short(0);
            int lastTick = -1;
            Tw.To(rewardText, 0.9f, k =>
            {
                long v = (long)(target * k);
                rewardText.text = "+" + MoneyFormat.Short(v);
                int tick = (int)(k * 12f);
                if (tick != lastTick && target > 0) { lastTick = tick; UiSound.Play(SfxSynth.Click(), 0.25f); }
            }, Ease.OutCubic, 1.25f).OnComplete(() =>
            {
                rewardText.text = "+" + MoneyFormat.Short(target);
                if (target > 0) { _burst.Sparkle(LocalOf(_rewardRt), Theme.Gold, 18, 240f); UiSound.Play(SfxSynth.Purchase(), 0.6f); }
            });
            if (_unlockRt.gameObject.activeSelf)
            {
                U.PopIn(_unlockRt, 1.6f, 0.4f, 0f);
                Tw.Delay(_unlockRt, 2.0f, () =>
                {
                    if (_unlockIcon == null) return;
                    _unlockIcon.text = Theme.IcLockOpen;
                    Tw.Scale(_unlockIcon.transform, 1.6f, 1f, 0.45f, Ease.OutBack);
                    _burst.Sparkle(LocalOf(_unlockRt), Theme.Green, 22, 300f);
                    Haptics.Pulse(0.7f);
                });
            }
            if (_hintRt.gameObject.activeSelf) U.PopIn(_hintRt, 1.5f, 0.8f, -20f);
            _buttons.gameObject.SetActive(true);
            U.PopIn(_buttons, 1.7f, 0.8f, -60f);
            if (won)
            {
                Tw.Delay(_root, 0.3f, () => _burst.Confetti(new Vector2(-300f, -900f), 55));
                Tw.Delay(_root, 0.45f, () => _burst.Confetti(new Vector2(300f, -900f), 55));
                Tw.Delay(_root, 1.1f, () => _burst.Confetti(new Vector2(0f, -950f), 40, 1.1f));
                Haptics.Pulse(1f);
            }
            else if (_result.Out) { Tw.Shake(_medal, 30f, 0.5f); Haptics.Pulse(0.8f); }
        }

        Vector2 LocalOf(RectTransform rt) => _root.InverseTransformPoint(rt.position);

        void Redraw()
        {
            if (session == null || session.race == null || session.race.Player == null || titleText == null) return;
            var r = _result;
            var inv = CultureInfo.InvariantCulture;
            bool won = !r.Out && r.Rank == 1;
            Color mc = r.Out ? Theme.Red : Theme.RankColor(r.Rank);
            _medalDisk.SetGradient(Color.Lerp(mc, Color.white, 0.35f), Color.Lerp(mc, Color.black, 0.25f));
            _medalText.text = r.Out ? Theme.IcClose : r.Rank.ToString();
            Theme.Apply(_medalText, r.Out ? Theme.Font.Icons : Theme.Font.Title, r.Out ? Theme.Style.Plain : Theme.Style.Outline);
            _raysShape.SetGradient((won ? Theme.Gold : Theme.Cyan).WithA(0.55f), (won ? Theme.Accent : Theme.Blue).WithA(0f));
            titleText.text = r.Out ? LanguageService.Get("res_out") : won ? LanguageService.Get("res_win") : r.Rank <= 3 ? LanguageService.Get("res_podium") : LanguageService.Get("res_lose");
            titleText.color = r.Out ? Theme.Red : won ? Theme.Gold : Color.white;
            timeText.text = Theme.IcTimer + "  " + LanguageService.Format("res_time", r.TimeSeconds.ToString("0.0", inv));
            unlockedText.text = _unlocked ? LanguageService.Get("res_unlocked") : "";
            _unlockRt.gameObject.SetActive(_unlocked);
            if (_unlockIcon != null) _unlockIcon.text = Theme.IcLock;
            _boardTitle.text = LanguageService.Get("res_standings");

            var standings = session.Standings;
            for (int row = 0; row < rowName.Length; row++)
            {
                RacerEntry e = row < standings.Count ? standings[row] : null;
                bool me = e != null && e.IsPlayer;
                var col = me ? Theme.Ink : Color.white;
                Set(rowRank[row], e != null ? LanguageService.Ordinal(row + 1) : "", me ? Theme.Ink : Theme.RankColor(row + 1));
                Set(rowName[row], e != null ? RaceResultPanel.DisplayName(e) : "", col);
                Set(rowStatus[row], e != null ? RaceResultPanel.Status(e) : "", me ? Theme.Ink : Theme.Muted);
                if (me) _rowBg[row].SetGradient(Theme.AccentHot, Theme.Accent);
                else _rowBg[row].SetGradient(new Color(1f, 1f, 1f, row % 2 == 0 ? 0.08f : 0.04f), new Color(1f, 1f, 1f, row % 2 == 0 ? 0.05f : 0.02f));
            }

            hintText.text = won ? "" : Hint(standings);
            _hintRt.gameObject.SetActive(!won);

            var s = GameSession.Instance;
            int level = session.Level;
            bool hasNext = won && s != null && level < Progression.LevelsPerWorld && Progression.CanPlay(s.State, level + 1);
            nextButton.gameObject.SetActive(hasNext);
            garageButton.gameObject.SetActive(s != null && SceneFlow.InBuild(SceneFlow.Main));
            _next.label.text = LanguageService.Get("res_next");
            _retry.label.text = LanguageService.Get("res_retry");
            _garage.label.text = LanguageService.Get("res_garage");
            LayoutButtons(hasNext, garageButton.gameObject.activeSelf);
        }

        /// <summary>Kaybedince: birinciye kalan süre ve öneri (oyun dışıysa erken yavaşlama; değilse alınabilecek en ucuz yükseltme).</summary>
        string Hint(System.Collections.Generic.IReadOnlyList<RacerEntry> standings)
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
            return line1 + "\n<size=80%><color=#A5B0E0>" + line2 + "</color></size>";
        }

        void LayoutButtons(bool next, bool garage)
        {
            var nrt = (RectTransform)nextButton.transform;
            var rrt = (RectTransform)retryButton.transform;
            var grt = (RectTransform)garageButton.transform;
            nrt.anchoredPosition = new Vector2(0f, 120f);
            float y = next ? -60f : 40f;
            if (garage) { rrt.anchoredPosition = new Vector2(-205f, y); grt.anchoredPosition = new Vector2(205f, y); rrt.sizeDelta = new Vector2(390f, 140f); }
            else { rrt.anchoredPosition = new Vector2(0f, y); rrt.sizeDelta = new Vector2(600f, 140f); }
        }

        static void Set(TMP_Text t, string v, Color c) { if (t == null) return; t.text = v; t.color = c; }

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
            var dim = U.Shape(dimRt, new Color(0.04f, 0.03f, 0.16f, 0.82f), new Color(0.01f, 0.01f, 0.05f, 0.94f), 0f, 0f, true);
            dim.Feather = 0f;
            _dim = U.Group(dimRt.gameObject);
            _root = U.SafeArea(canvas);
            _root.SetParent(p, true);

            // ışınlar + madalya
            _rays = U.Rect("Rays", _root, U.Top, new Vector2(0f, -330f), new Vector2(1100f, 1100f));
            _rays.pivot = U.Center;
            var raysGo = U.Rect("Spin", _rays, U.Center, Vector2.zero, new Vector2(1100f, 1100f));
            raysGo.gameObject.AddComponent<Spin>().degPerSec = 18f;
            for (int i = 0; i < 12; i++)
            {
                var ray = U.Rect("Ray" + i, raysGo, U.Center, Vector2.zero, new Vector2(120f, 540f));
                ray.pivot = new Vector2(0.5f, 0f);
                ray.localRotation = Quaternion.Euler(0f, 0f, i * 30f);
                var rs = U.Shape(ray, Theme.Gold.WithA(0f), Theme.Gold.WithA(0.45f), 60f, 0f);
                rs.Feather = 20f;
                if (i == 0) _raysShape = rs;
                else { var sh = rs; _rayList.Add(sh); }
            }
            _medal = U.Rect("Medal", _root, U.Top, new Vector2(0f, -330f), new Vector2(330f, 330f));
            _medal.pivot = U.Center;
            _medalDisk = U.Shape(_medal, Theme.Gold, Theme.Bronze, 165f);
            _medalDisk.Outline = 12f; _medalDisk.OutlineColor = new Color(1f, 1f, 1f, 0.75f); _medalDisk.Gloss = 1f;
            _medalDisk.SetShadow(40f, new Vector2(0f, -16f), new Color(0f, 0f, 0f, 0.5f));
            _medalText = U.Text("Rank", _medal, U.Center, new Vector2(0f, 6f), new Vector2(300f, 260f), 220f, Theme.Font.Title, Theme.Style.Outline);

            titleText = U.Text("Title", _root, U.Top, new Vector2(0f, -560f), new Vector2(1000f, 150f), 120f, Theme.Font.Title, Theme.Style.Outline);
            titleText.enableAutoSizing = true; titleText.fontSizeMin = 60; titleText.fontSizeMax = 120;
            _titleRt = (RectTransform)titleText.transform;
            _timeRt = U.Rect("TimePill", _root, U.Top, new Vector2(0f, -665f), new Vector2(340f, 70f));
            var tp = U.Shape(_timeRt, Theme.Hex(0x0B0F2E, 0.75f), Theme.Hex(0x0B0F2E, 0.6f), 35f); tp.Feather = 2f;
            timeText = U.Text("Time", _timeRt, U.Center, new Vector2(0f, 2f), new Vector2(320f, 66f), 44f, Theme.Font.Bold, Theme.Style.Plain);
            timeText.richText = true;

            // sıralama tablosu
            _board = U.Rect("Board", _root, U.Top, new Vector2(0f, -1000f), new Vector2(900f, 560f));
            U.Panel(_board, 36f, 0f);
            _boardTitle = U.Text("BoardTitle", _board, U.Top, new Vector2(0f, -40f), new Vector2(600f, 60f), 40f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Center, Theme.Muted);
            for (int r = 0; r < 5; r++)
            {
                var row = U.Rect("Row" + (r + 1), _board, U.Top, new Vector2(0f, -120f - r * 88f), new Vector2(840f, 78f));
                _rows[r] = row;
                _rowBg[r] = U.Shape(row, new Color(1f, 1f, 1f, 0.06f), new Color(1f, 1f, 1f, 0.03f), 22f, 12f);
                rowRank[r] = U.Text("Rank", row, U.Left, new Vector2(70f, 2f), new Vector2(110f, 74f), 50f, Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Center);
                rowName[r] = U.Text("Name", row, U.Left, new Vector2(300f, 2f), new Vector2(330f, 74f), 44f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left);
                rowStatus[r] = U.Text("Status", row, U.Right, new Vector2(-150f, 2f), new Vector2(260f, 74f), 38f, Theme.Font.Body, Theme.Style.Plain, TextAlignmentOptions.Right);
            }

            // kazanç
            _rewardRt = U.Rect("Reward", _root, U.Top, new Vector2(0f, -1340f), new Vector2(480f, 110f));
            var rp = U.Shape(_rewardRt, Theme.Hex(0x3A2C9C, 0.95f), Theme.Hex(0x1C1660, 0.95f), 55f);
            rp.Outline = 4f; rp.OutlineColor = Theme.Gold.WithA(0.8f); rp.Gloss = 0.8f;
            U.Icon("Coin", _rewardRt, U.Left, new Vector2(64f, 0f), 66f, Theme.IcCoin, Theme.Gold);
            rewardText = U.Text("Value", _rewardRt, U.Center, new Vector2(30f, 2f), new Vector2(360f, 100f), 72f, Theme.Font.Title, Theme.Style.Outline, TextAlignmentOptions.Center, Theme.Gold);

            // yeni bölüm
            _unlockRt = U.Rect("Unlock", _root, U.Top, new Vector2(0f, -1450f), new Vector2(720f, 84f));
            var ur = U.Shape(_unlockRt, Theme.Green.WithA(0.9f), Theme.GreenDark.WithA(0.9f), 42f, 16f);
            ur.Gloss = 1f;
            _unlockIcon = U.Icon("Lock", _unlockRt, U.Left, new Vector2(60f, 0f), 54f, Theme.IcLock, Color.white);
            unlockedText = U.Text("Text", _unlockRt, U.Center, new Vector2(30f, 2f), new Vector2(600f, 80f), 44f, Theme.Font.Heavy, Theme.Style.Shadow);

            // ipucu (kaybedince)
            _hintRt = U.Rect("Hint", _root, U.Top, new Vector2(0f, -1460f), new Vector2(900f, 120f));
            hintText = U.Text("Text", _hintRt, U.Center, Vector2.zero, new Vector2(880f, 120f), 46f, Theme.Font.Bold, Theme.Style.Shadow, TextAlignmentOptions.Center, Theme.Hex(0xFFB0A0));
            hintText.richText = true;

            // düğmeler
            _buttons = U.Rect("Buttons", _root, U.Bottom, new Vector2(0f, 150f), new Vector2(1000f, 320f));
            _next = U.Button("Next", _buttons, U.Center, new Vector2(0f, 120f), new Vector2(800f, 150f), BtnStyle.Success, "-", Theme.IcForward, 70f, 34f, 32f, Next);
            MainScreen.AddShine(_next);
            _retry = U.Button("Retry", _buttons, U.Center, new Vector2(-205f, -60f), new Vector2(390f, 140f), BtnStyle.Primary, "-", Theme.IcReplay, 60f, 26f, 30f, Retry);
            _garage = U.Button("Garage", _buttons, U.Center, new Vector2(205f, -60f), new Vector2(390f, 140f), BtnStyle.Secondary, "-", Theme.IcGarage, 60f, 26f, 30f, Garage);
            nextButton = _next.button; retryButton = _retry.button; garageButton = _garage.button;

            _burst = UiBurst.On(_root);
            _burst.transform.SetAsLastSibling();
        }

        readonly System.Collections.Generic.List<UiShape> _rayList = new System.Collections.Generic.List<UiShape>();

        void LateUpdate()
        {
            // bütün ışınlar ilk ışının rengini izler
            if (_raysShape == null || _rayList.Count == 0) return;
            var top = _raysShape.Top; var bottom = _raysShape.Bottom;
            if (_rayList[0].Top == top && _rayList[0].Bottom == bottom) return;
            foreach (var r in _rayList) r.SetGradient(top, bottom);
        }
    }
}
