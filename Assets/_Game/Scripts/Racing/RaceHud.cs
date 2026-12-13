using TMPro;
using UnityEngine;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Yarış göstergesi (canlı arcade): sol üstte sıra rozeti (değişince zıplar; öne geçince yeşil "SOLLADIN!", geçilince kırmızı),
    /// altında öndeki araca mesafe ya da LİDER; üstte bitişe kalan yol; altta yay biçimli hız göstergesi (hız, vites, devir; frende kırmızı);
    /// ortada geri sayım (her sayı rengiyle zıplar, halka yayılır) ve durum hapı (DRIFT / HAVADA / KAYIYORSUN / TEMAS / RÜZGAR ARKASI).
    /// Görseller çalışma anında kurulur. Yalnızca sunumdur: telemetriyi ve RaceManager olaylarını okur. Güvenli alanı da uygular.
    /// </summary>
    public sealed class RaceHud : MonoBehaviour
    {
        public RaceManager race;
        public TouchBrakeInput input;
        public RectTransform safeArea;            // tüm HUD öğelerinin ebeveyni; Screen.safeArea'ya oturtulur
        public TMP_Text countdownText;
        public TMP_Text rankText;
        public TMP_Text speedText;
        public TMP_Text feedbackText;
        public TMP_Text overtakeText;             // sıra değişince SOLLADIN! / GEÇİLDİN
        public UnityEngine.UI.Graphic brakeBar;   // frende alt kenarda kırmızı parıltı
        public TMP_Text gearText;
        public UiArc rpmArc, speedArc;

        public const float GoDuration = 0.8f;
        public const float ContactDuration = 0.9f;
        public static string SlideText => LanguageService.Get("hud_sliding");
        public static string AirText => LanguageService.Get("hud_airborne");
        public static string ContactText => LanguageService.Get("hud_contact");
        public static string DriftText => LanguageService.Get("hud_drift");
        public static string DraftText => LanguageService.Get("hud_draft");

        RaceManager _subscribed;
        Rect _lastSafe;
        Vector2Int _lastScreen;
        RaceState _lastState = RaceState.Ended;
        float _goTimer, _contactTimer, _slideHold;
        string _shownFeedback = "";
        int _shownCount = -1, _shownRank = -1, _shownRacers = -1, _shownSpeed = -1, _shownGear = -1, _shownGap = int.MinValue, _shownLeft = -1;

        RectTransform _rankBadge, _feedbackPill, _gauge, _countRt, _overtakeRt;
        TMP_Text _rankOf, _gapText, _finishText, _feedbackIcon;
        UiShape _gapPill, _feedbackShape, _rankShape;
        UiArc _ring;
        bool _braking;

        public string FeedbackText => _shownFeedback;

        void Awake()
        {
            if (safeArea == null) safeArea = (RectTransform)transform;
            if (rankText == null) Build();
        }

        void OnEnable() => Subscribe();
        void Start() { Subscribe(); ResetView(); }

        void OnDisable()
        {
            if (_subscribed == null) return;
            _subscribed.Restarted -= ResetView;
            _subscribed.RacerContact -= OnContact;
            _subscribed = null;
        }

        void Subscribe()
        {
            if (race == null || _subscribed == race) return;
            OnDisable();
            race.Restarted += ResetView;
            race.RacerContact += OnContact;
            _subscribed = race;
        }

        void OnContact(int a, int b, float v)
        {
            if (a == RaceManager.PlayerIndex || b == RaceManager.PlayerIndex) _contactTimer = ContactDuration;
        }

        void ResetView()
        {
            _goTimer = 0f; _contactTimer = 0f; _slideHold = 0f;
            _shownCount = _shownRank = _shownRacers = _shownSpeed = _shownGear = _shownLeft = -1; _shownGap = int.MinValue;
            _lastState = race != null ? race.State : RaceState.Countdown;
            SetFeedback("");
            if (countdownText != null) countdownText.text = "";
            if (overtakeText != null) overtakeText.text = "";
            if (brakeBar != null) brakeBar.enabled = false;
        }

        void SetFeedback(string text)
        {
            if (feedbackText == null || text == _shownFeedback) return;
            _shownFeedback = text;
            feedbackText.text = text;
            if (_feedbackPill == null) return;
            bool show = !string.IsNullOrEmpty(text);
            _feedbackPill.gameObject.SetActive(show);
            if (!show) return;
            Color c = text == DriftText ? Theme.Accent : text == AirText ? Theme.Cyan : text == ContactText ? Theme.Red : text == DraftText ? Theme.Blue : Theme.Purple;
            string ic = text == DriftText ? Theme.IcFire : text == AirText ? Theme.IcRocket : text == ContactText ? Theme.IcWarning : text == DraftText ? Theme.IcSpeed : Theme.IcWarning;
            _feedbackShape.SetGradient(Color.Lerp(c, Color.white, 0.25f), Color.Lerp(c, Color.black, 0.2f));
            _feedbackIcon.text = ic;
            Tw.Kill(_feedbackPill);
            Tw.Scale(_feedbackPill, 0.6f, 1f, 0.3f, Ease.OutBack);
        }

        void Update()
        {
            ApplySafeArea();
            var c = race;
            if (c == null || c.Racers.Count == 0) return;
            Subscribe();
            float dt = Time.unscaledDeltaTime;

            // ---- geri sayım: 3, 2, 1, BAŞLA ----
            if (c.State != RaceState.Countdown && _lastState == RaceState.Countdown) _goTimer = GoDuration;
            _lastState = c.State;
            if (countdownText != null)
            {
                if (c.State == RaceState.Countdown)
                {
                    int n = Mathf.Clamp(Mathf.CeilToInt(c.CountdownRemaining), 1, 3);
                    if (n != _shownCount) { _shownCount = n; countdownText.text = n.ToString(); PunchCount(n == 3 ? Theme.Red : n == 2 ? Theme.Accent : Theme.Yellow); }
                }
                else if (_goTimer > 0f)
                {
                    _goTimer -= dt;
                    if (_shownCount != 0) { _shownCount = 0; countdownText.text = LanguageService.Get("hud_start"); PunchCount(Theme.Green); }
                    if (_goTimer <= 0f) { countdownText.text = ""; _shownCount = -2; if (_ring != null) _ring.enabled = false; }
                }
                else if (_shownCount != -2) { _shownCount = -2; countdownText.text = ""; if (_ring != null) _ring.enabled = false; }
            }

            // ---- sıra ----
            var player = c.Player;
            int racers = c.Racers.Count;
            if (rankText != null && (player.Rank != _shownRank || racers != _shownRacers))
            {
                int before = _shownRank;
                _shownRank = player.Rank; _shownRacers = racers;
                rankText.text = player.Rank.ToString();
                if (_rankOf != null) _rankOf.text = "/" + racers;
                if (_rankBadge != null && before > 0 && c.State == RaceState.Racing && c.ElapsedTime > 1f)
                {
                    bool up = player.Rank < before;
                    Tw.Kill(_rankBadge);
                    Tw.Scale(_rankBadge, up ? 1.35f : 0.8f, 1f, 0.45f, Ease.OutBack);
                    Tw.Color(rankText, up ? Theme.Green : Theme.Red, player.Rank == 1 ? Theme.Gold : Color.white, 0.8f);
                    Popup(up ? LanguageService.Get("hud_overtook") : LanguageService.Get("hud_passed"), up ? Theme.Green : Theme.Red, up);
                    if (up) Haptics.Pulse(0.4f);
                }
                else if (rankText != null) rankText.color = player.Rank == 1 ? Theme.Gold : Color.white;
            }

            // ---- öndeki araca mesafe / LİDER, bitişe kalan ----
            if (_gapText != null && c.State == RaceState.Racing)
            {
                int gap = GapAhead(c, player);
                if (gap != _shownGap)
                {
                    _shownGap = gap;
                    bool leader = gap < 0;
                    _gapText.text = leader ? LanguageService.Get("hud_leader") : LanguageService.Format("hud_gap_ahead", gap);
                    _gapPill.SetGradient(leader ? Theme.Gold : Theme.Hex(0x0B0F2E, 0.75f), leader ? Theme.Bronze : Theme.Hex(0x0B0F2E, 0.6f));
                    _gapText.color = leader ? Theme.Ink : Color.white;
                }
                if (c.track != null && c.track.Path != null)
                {
                    int left = Mathf.Max(0, Mathf.RoundToInt((c.track.Path.TotalLength - player.Distance) / 10f) * 10);
                    if (left != _shownLeft) { _shownLeft = left; _finishText.text = Theme.IcFinish + " " + LanguageService.Format("hud_to_finish", left); }
                }
            }

            // ---- hız göstergesi ----
            var tel = player.Telemetry;
            int speed = tel != null ? Mathf.RoundToInt(tel.SpeedKmh) : 0;
            if (speedText != null && speed != _shownSpeed) { _shownSpeed = speed; speedText.text = speed.ToString(); }
            var motor = player.Motor;
            if (motor != null)
            {
                float top = motor.config != null ? motor.config.topSpeed * motor.Upgrades.TopSpeed * 3.6f : 160f;
                if (speedArc != null) speedArc.Fill = Mathf.Clamp01(speed / Mathf.Max(60f, top));
                int gear = motor.Gearbox != null ? motor.Gear : 0;
                if (gearText != null && gear != _shownGear)
                {
                    _shownGear = gear; gearText.text = gear > 0 ? gear.ToString() : "";
                    if (gear > 0) { Tw.Kill(gearText.transform); Tw.Scale(gearText.transform, 1.4f, 1f, 0.25f, Ease.OutBack); }
                }
                if (rpmArc != null)
                {
                    rpmArc.enabled = motor.Gearbox != null;
                    rpmArc.Fill = motor.Rpm;
                    rpmArc.color = motor.Rpm > 0.9f ? Theme.Red : Color.white;
                }
            }

            // ---- durum hapı: havada > drift > kayma > temas > rüzgar arkası ----
            bool active = c.State == RaceState.Racing && !player.IsOut && !player.Finished;
            if (_contactTimer > 0f) _contactTimer -= dt;
            if (active && tel != null && tel.IsSliding) _slideHold = 0.35f; else _slideHold -= dt;
            string fb = "";
            if (active && tel != null && tel.IsAirborne) fb = AirText;
            else if (active && motor != null && motor.Drifting) fb = DriftText;
            else if (active && _slideHold > 0f) fb = SlideText;
            else if (_contactTimer > 0f && !player.IsOut) fb = ContactText;
            else if (active && motor != null && motor.DraftFactor > 0.35f) fb = DraftText;
            SetFeedback(fb);

            // ---- fren ----
            bool braking = c.State != RaceState.Ended && input != null && input.IsBraking;
            if (brakeBar != null) brakeBar.enabled = braking;
            if (braking != _braking)
            {
                _braking = braking;
                if (speedArc != null) speedArc.SetGradient(braking ? Theme.Red : Theme.Cyan, braking ? Theme.RedDark : Theme.Accent);
            }
        }

        /// <summary>Öndeki (bir üst sıradaki) araca metre cinsinden mesafe; oyuncu lider ise −1.</summary>
        static int GapAhead(RaceManager c, RacerEntry player)
        {
            if (player.Rank <= 1) return -1;
            float best = float.MaxValue;
            foreach (var e in c.Racers)
            {
                if (e == player || e.IsOut) continue;
                float d = e.Distance - player.Distance;
                if (d >= 0f && d < best) best = d;
            }
            return best == float.MaxValue ? 0 : Mathf.RoundToInt(best);
        }

        void PunchCount(Color col)
        {
            if (countdownText == null) return;
            countdownText.color = col;
            Tw.Kill(countdownText.transform);
            Tw.Scale(countdownText.transform, 2.2f, 1f, 0.45f, Ease.OutBack);
            if (_ring != null)
            {
                _ring.enabled = true;
                _ring.color = col;
                var rt = _ring.rectTransform;
                Tw.Kill(rt);
                Tw.To(rt, 0.6f, k =>
                {
                    if (rt == null) return;
                    rt.localScale = Vector3.one * Mathf.Lerp(0.4f, 1.6f, k);
                    _ring.color = new Color(col.r, col.g, col.b, 1f - k);
                }, Ease.OutCubic);
            }
            UiFeedback.Haptic?.Invoke(0.3f);
        }

        void Popup(string text, Color col, bool big)
        {
            if (overtakeText == null) return;
            overtakeText.text = text;
            overtakeText.color = col;
            overtakeText.fontSize = big ? 96f : 60f;
            var rt = _overtakeRt;
            var g = U.Group(rt.gameObject);
            Tw.Kill(rt); Tw.Kill(g);
            g.alpha = 1f;
            Tw.Scale(rt, 0.5f, 1f, 0.35f, Ease.OutBack);
            Tw.Move(rt, new Vector2(0f, -40f), new Vector2(0f, 40f), 1.1f, Ease.OutCubic);
            Tw.Fade(g, 1f, 0f, 0.35f, Ease.InQuad, 0.8f);
        }

        void ApplySafeArea()
        {
            if (safeArea == null) return;
            var safe = Screen.safeArea;
            var screen = new Vector2Int(Screen.width, Screen.height);
            if (safe == _lastSafe && screen == _lastScreen) return;
            _lastSafe = safe; _lastScreen = screen;
            if (screen.x <= 0 || screen.y <= 0) return;
            safeArea.anchorMin = new Vector2(safe.xMin / screen.x, safe.yMin / screen.y);
            safeArea.anchorMax = new Vector2(safe.xMax / screen.x, safe.yMax / screen.y);
            safeArea.offsetMin = Vector2.zero;
            safeArea.offsetMax = Vector2.zero;
        }

        // ---- kurulum ----

        void Build()
        {
            var root = safeArea;

            // frende alt kenar parıltısı (tam genişlik)
            var brake = U.Rect("BrakeGlow", root, U.Bottom, new Vector2(0f, 90f), new Vector2(1400f, 180f));
            var bg = U.Shape(brake, Theme.Red.WithA(0f), Theme.Red.WithA(0.55f), 0f);
            bg.Feather = 0f;
            brakeBar = bg;
            brake.SetAsFirstSibling();
            bg.enabled = false;

            // sıra rozeti
            _rankBadge = U.Rect("RankBadge", root, U.TopLeft, new Vector2(185f, -105f), new Vector2(290f, 170f));
            _rankShape = U.Panel(_rankBadge, 28f, 26f);
            _rankShape.SetGradient(Theme.Hex(0x2A1F86, 0.88f), Theme.Hex(0x120F48, 0.88f));
            rankText = U.Text("Rank", _rankBadge, U.Center, new Vector2(-40f, 6f), new Vector2(170f, 170f), 150f, Theme.Font.Title, Theme.Style.Outline);
            _rankOf = U.Text("Of", _rankBadge, U.Center, new Vector2(78f, -26f), new Vector2(120f, 80f), 58f, Theme.Font.Heavy, Theme.Style.Shadow, TextAlignmentOptions.Left, Theme.Muted);
            var gap = U.Rect("Gap", root, U.TopLeft, new Vector2(185f, -222f), new Vector2(290f, 58f));
            _gapPill = U.Shape(gap, Theme.Hex(0x0B0F2E, 0.75f), Theme.Hex(0x0B0F2E, 0.6f), 29f, 14f);
            _gapText = U.Text("Text", gap, U.Center, new Vector2(0f, 2f), new Vector2(270f, 54f), 34f, Theme.Font.Heavy, Theme.Style.Plain);

            // bitişe kalan (üst orta, bölüm etiketinin altında)
            var fin = U.Rect("Finish", root, U.Top, new Vector2(0f, -150f), new Vector2(330f, 56f));
            var fs = U.Shape(fin, Theme.Hex(0x0B0F2E, 0.6f), Theme.Hex(0x0B0F2E, 0.45f), 28f);
            fs.Feather = 2f;
            _finishText = U.Text("Text", fin, U.Center, new Vector2(0f, 2f), new Vector2(320f, 52f), 32f, Theme.Font.Bold, Theme.Style.Plain);
            AddIconFallback(_finishText);

            // hız göstergesi (her kare değişir: kendi alt tuvalinde, ana HUD tuvali yeniden kurulmasın)
            _gauge = U.Rect("Gauge", root, U.Bottom, new Vector2(0f, 215f), new Vector2(400f, 400f));
            SubCanvas(_gauge);
            var disk = U.Rect("Disk", _gauge, U.Center, Vector2.zero, new Vector2(330f, 330f));
            var ds = U.Shape(disk, Theme.Hex(0x161A4A, 0.78f), Theme.Hex(0x07091F, 0.86f), 165f);
            ds.Outline = 3f; ds.OutlineColor = new Color(1f, 1f, 1f, 0.12f);
            var back = U.Rect("SpeedBack", _gauge, U.Center, Vector2.zero, new Vector2(390f, 390f));
            var ba = back.gameObject.AddComponent<UiArc>(); ba.raycastTarget = false; ba.Thickness = 26f; ba.SetGradient(new Color(1f, 1f, 1f, 0.12f), new Color(1f, 1f, 1f, 0.12f));
            var sp = U.Rect("Speed", _gauge, U.Center, Vector2.zero, new Vector2(390f, 390f));
            speedArc = sp.gameObject.AddComponent<UiArc>(); speedArc.raycastTarget = false; speedArc.Thickness = 26f; speedArc.SetGradient(Theme.Cyan, Theme.Accent); speedArc.Fill = 0f;
            var rp = U.Rect("Rpm", _gauge, U.Center, Vector2.zero, new Vector2(320f, 320f));
            rpmArc = rp.gameObject.AddComponent<UiArc>(); rpmArc.raycastTarget = false; rpmArc.Thickness = 8f; rpmArc.SetGradient(new Color(1f, 1f, 1f, 0.35f), Color.white); rpmArc.Fill = 0f;
            speedText = U.Text("SpeedValue", _gauge, U.Center, new Vector2(0f, 18f), new Vector2(300f, 150f), 120f, Theme.Font.Title, Theme.Style.Shadow);
            U.Text("Unit", _gauge, U.Center, new Vector2(0f, -62f), new Vector2(200f, 50f), 34f, Theme.Font.Body, Theme.Style.Plain, TextAlignmentOptions.Center, Theme.Muted)
                .text = LanguageService.Current == LanguageService.Turkish ? "km/sa" : "km/h";
            var gearRt = U.Rect("Gear", _gauge, U.Center, new Vector2(0f, -138f), new Vector2(84f, 84f));
            var gs = U.Shape(gearRt, Theme.AccentHot, Theme.Accent, 42f);
            gs.Outline = 3f; gs.OutlineColor = new Color(1f, 1f, 1f, 0.6f); gs.Gloss = 1f;
            gearText = U.Text("Value", gearRt, U.Center, new Vector2(0f, 2f), new Vector2(80f, 80f), 56f, Theme.Font.Title, Theme.Style.Shadow);

            // geri sayım
            _countRt = U.Rect("Countdown", root, new Vector2(0.5f, 0.64f), Vector2.zero, new Vector2(900f, 400f));
            SubCanvas(_countRt);
            var ringRt = U.Rect("Ring", _countRt, U.Center, Vector2.zero, new Vector2(420f, 420f));
            _ring = ringRt.gameObject.AddComponent<UiArc>(); _ring.raycastTarget = false; _ring.Thickness = 18f; _ring.SetAngles(90f, -270f); _ring.enabled = false;
            countdownText = U.Text("Text", _countRt, U.Center, Vector2.zero, new Vector2(900f, 400f), 300f, Theme.Font.Title, Theme.Style.Outline);
            countdownText.enableAutoSizing = true; countdownText.fontSizeMin = 120; countdownText.fontSizeMax = 300;

            // durum hapı
            _feedbackPill = U.Rect("Feedback", root, new Vector2(0.5f, 0.78f), Vector2.zero, new Vector2(560f, 110f));
            SubCanvas(_feedbackPill);
            _feedbackShape = U.Shape(_feedbackPill, Theme.Accent, Theme.RedDark, 55f, 30f);
            _feedbackShape.Outline = 4f; _feedbackShape.OutlineColor = new Color(1f, 1f, 1f, 0.6f); _feedbackShape.Gloss = 1f;
            _feedbackShape.SetShadow(20f, new Vector2(0f, -8f), Theme.Shadow);
            _feedbackIcon = U.Icon("Icon", _feedbackPill, U.Left, new Vector2(70f, 0f), 64f, Theme.IcFire, Color.white);
            feedbackText = U.Text("Text", _feedbackPill, U.Center, new Vector2(30f, 3f), new Vector2(430f, 100f), 70f, Theme.Font.Title, Theme.Style.Outline);
            feedbackText.enableAutoSizing = true; feedbackText.fontSizeMin = 36; feedbackText.fontSizeMax = 70;
            _feedbackPill.gameObject.SetActive(false);

            // sıra değişimi yazısı
            _overtakeRt = U.Rect("Overtake", root, new Vector2(0.5f, 0.68f), Vector2.zero, new Vector2(900f, 160f));
            SubCanvas(_overtakeRt);
            overtakeText = U.Text("Text", _overtakeRt, U.Center, Vector2.zero, new Vector2(900f, 160f), 96f, Theme.Font.Title, Theme.Style.Outline);
            U.Group(_overtakeRt.gameObject).alpha = 0f;
        }

        /// <summary>Sık değişen öğe için iç içe tuval: değişimi yalnız kendi geometrisini yeniden kurar.</summary>
        static void SubCanvas(RectTransform rt)
        {
            var c = rt.gameObject.AddComponent<Canvas>();
            c.overrideSorting = false;
        }

        static void AddIconFallback(TMP_Text t)
        {
            var icons = Theme.FontAsset(Theme.Font.Icons);
            if (t == null || t.font == null || icons == null || icons == t.font) return;
            if (t.font.fallbackFontAssetTable == null) t.font.fallbackFontAssetTable = new System.Collections.Generic.List<TMP_FontAsset>();
            if (!t.font.fallbackFontAssetTable.Contains(icons)) t.font.fallbackFontAssetTable.Add(icons);
        }
    }
}
