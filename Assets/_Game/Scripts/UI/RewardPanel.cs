using System.Collections;
using System.Globalization;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Game;
using ApexBrake.Localization;
using ApexBrake.Racing;

namespace ApexBrake.UI
{
    /// <summary>
    /// Ödül ekranı: oyuncu bitirince ya da oyun dışı kalınca açılır. Sıra (ya da OYUN DIŞI), süre, kazanç (0'dan sayarak), yeni bölüm
    /// açıldıysa bildirimi, beş satır sıralama, kazanılmadıysa "Geçmek için 1. ol"; TEKRAR, GARAJ ve (açıldıysa) SONRAKİ BÖLÜM.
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
            StopAllCoroutines();
            StartCoroutine(CountUp(LastReward));
        }

        IEnumerator CountUp(long target)
        {
            float t = 0f;
            while (t < 1f)
            {
                t += Time.unscaledDeltaTime / 0.9f;
                rewardText.text = LanguageService.Get("res_reward") + "  $ " + MoneyFormat.Short((long)(target * Mathf.Clamp01(t)));
                yield return null;
            }
            rewardText.text = LanguageService.Get("res_reward") + "  $ " + MoneyFormat.Short(target);
        }

        void Redraw()
        {
            if (session == null || session.race == null || session.race.Player == null || titleText == null) return;
            var r = _result;
            var inv = CultureInfo.InvariantCulture;
            titleText.text = r.Out ? LanguageService.Get("res_out") : LanguageService.Ordinal(r.Rank);
            timeText.text = LanguageService.Format("res_time", r.TimeSeconds.ToString("0.0", inv));
            rewardText.text = LanguageService.Get("res_reward") + "  $ " + MoneyFormat.Short(LastReward);
            unlockedText.text = _unlocked ? LanguageService.Get("res_unlocked") : "";
            bool won = !r.Out && r.Rank == 1;
            hintText.text = won ? "" : LanguageService.Get("res_win_needed");

            var standings = session.Standings;
            for (int row = 0; row < rowName.Length; row++)
            {
                RacerEntry e = row < standings.Count ? standings[row] : null;
                var col = e != null && e.IsPlayer ? new Color(1f, 0.85f, 0.3f) : Color.white;
                Set(rowRank[row], e != null ? LanguageService.Ordinal(row + 1) : "", col);
                Set(rowName[row], e != null ? RaceResultPanel.DisplayName(e) : "", col);
                Set(rowStatus[row], e != null ? RaceResultPanel.Status(e) : "", col);
            }

            var s = GameSession.Instance;
            int level = session.Level;
            bool hasNext = won && s != null && level < Progression.LevelsPerWorld && Progression.CanPlay(s.State, level + 1);
            nextButton.gameObject.SetActive(hasNext);
            garageButton.gameObject.SetActive(s != null && SceneFlow.InBuild(SceneFlow.Main));
            SetLabel(retryButton, "res_retry"); SetLabel(garageButton, "res_garage"); SetLabel(nextButton, "res_next");
        }

        static void Set(TMP_Text t, string v, Color c) { if (t == null) return; t.text = v; t.color = c; }
        static void SetLabel(Button b, string key) { var t = b.GetComponentInChildren<TMP_Text>(); if (t != null) t.text = LanguageService.Get(key); }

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

        void Build()
        {
            var root = parent != null ? (Transform)parent : transform;
            var p = UiKit.Stretch("RewardPanel", root);
            var dim = UiKit.Img(p, new Color(0f, 0f, 0f, 0.72f), true);
            panel = p.gameObject;
            var card = UiKit.Rect("Card", p, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(940, 1560));
            UiKit.Img(card, new Color(0.12f, 0.13f, 0.16f, 0.96f));
            var top = new Vector2(0.5f, 1f);
            titleText = UiKit.Text("Title", card, top, top, new Vector2(0, -30), new Vector2(860, 220), 180);
            titleText.enableAutoSizing = true; titleText.fontSizeMin = 60; titleText.fontSizeMax = 180;
            timeText = UiKit.Text("Time", card, top, top, new Vector2(0, -250), new Vector2(860, 80), 64);
            rewardText = UiKit.Text("Reward", card, top, top, new Vector2(0, -340), new Vector2(860, 90), 72);
            rewardText.color = new Color(1f, 0.85f, 0.3f);
            unlockedText = UiKit.Text("Unlocked", card, top, top, new Vector2(0, -435), new Vector2(860, 70), 54);
            unlockedText.color = new Color(0.5f, 1f, 0.6f);
            for (int r = 0; r < 5; r++)
            {
                float y = -530 - r * 100;
                var row = UiKit.Rect("Row" + (r + 1), card, top, top, new Vector2(0, y), new Vector2(820, 90));
                UiKit.Img(row, new Color(1f, 1f, 1f, r % 2 == 0 ? 0.06f : 0.02f));
                rowRank[r] = UiKit.Text("Rank", row, new Vector2(0, 0.5f), new Vector2(0, 0.5f), new Vector2(30, 0), new Vector2(130, 86), 54, TextAlignmentOptions.Left);
                rowName[r] = UiKit.Text("Name", row, new Vector2(0, 0.5f), new Vector2(0, 0.5f), new Vector2(170, 0), new Vector2(330, 86), 54, TextAlignmentOptions.Left);
                rowStatus[r] = UiKit.Text("Status", row, new Vector2(1, 0.5f), new Vector2(1, 0.5f), new Vector2(-30, 0), new Vector2(300, 86), 54, TextAlignmentOptions.Right);
            }
            hintText = UiKit.Text("Hint", card, top, top, new Vector2(0, -1040), new Vector2(860, 70), 52);
            hintText.color = new Color(1f, 0.6f, 0.5f);
            var bottom = new Vector2(0.5f, 0f);
            nextButton = UiKit.Button("Next", card, bottom, bottom, new Vector2(0, 230), new Vector2(760, 150), new Color(0.2f, 0.7f, 0.35f), out _, 72);
            nextButton.onClick.AddListener(Next);
            retryButton = UiKit.Button("Retry", card, bottom, bottom, new Vector2(-195, 50), new Vector2(370, 150), new Color(0.9f, 0.2f, 0.2f), out _, 72);
            retryButton.onClick.AddListener(Retry);
            garageButton = UiKit.Button("Garage", card, bottom, bottom, new Vector2(195, 50), new Vector2(370, 150), new Color(0.25f, 0.35f, 0.55f), out _, 72);
            garageButton.onClick.AddListener(Garage);
        }
    }
}
