using TMPro;
using UnityEngine;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Yarış göstergesi (motorsport yayın tarzı). Sol üstte sıra plakası (SIRA 3/5; şerit rengi sıraya göre) ve altında öndeki araca
    /// mesafe ya da LİDER; sıra değişince plakanın yanından SOLLADIN / GEÇİLDİN şeridi kayar. Üst ortada bölüm etiketi ve yatay yarış
    /// çizgisi (her yarışçı kendi renginde bir işaret, oyuncu beyaz halkalı; sağ uçta bitiş ve kalan metre). Ortada start ışıkları
    /// (3-2-1 kırmızı yanar, BAŞLA'da hepsi yeşil) ve sayı. Altta hız paneli: vites kutusu, hız, km/sa, devir ışıkları ve FREN ışığı;
    /// frende alt kenarda kırmızı parıltı. Ortada durum şeridi (DRIFT / HAVADA / KAYIYORSUN / TEMAS / RÜZGAR ARKASI).
    /// Görseller çalışma anında kurulur; sık değişen öğeler kendi alt tuvallerinde. Yalnızca sunumdur: telemetriyi ve olayları okur.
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
        public TMP_Text overtakeText;             // sıra değişince SOLLADIN / GEÇİLDİN
        public UnityEngine.UI.Graphic brakeBar;   // frende alt kenarda kırmızı parıltı
        public TMP_Text gearText;

        public const float GoDuration = 0.9f;
        public const float ContactDuration = 0.9f;
        public static string SlideText => LanguageService.Get("hud_sliding");
        public static string AirText => LanguageService.Get("hud_airborne");
        public static string ContactText => LanguageService.Get("hud_contact");
        public static string DriftText => LanguageService.Get("hud_drift");
        public static string DraftText => LanguageService.Get("hud_draft");

        const int Leds = 12;
        const float TrackW = 420f;

        RaceManager _subscribed;
        Rect _lastSafe;
        Vector2Int _lastScreen;
        RaceState _lastState = RaceState.Ended;
        float _goTimer, _contactTimer, _slideHold;
        string _shownFeedback = "";
        int _shownCount = -1, _shownRank = -1, _shownRacers = -1, _shownSpeed = -1, _shownGear = -1, _shownGap = int.MinValue, _shownLeft = -1, _shownLeds = -1;

        RectTransform _rankPlate, _feedbackRt, _cluster, _countRt, _overtakeRt, _lightsRt, _trackRt, _gapRt;
        TMP_Text _rankOf, _rankCaption, _gapText, _leftText, _feedbackIcon, _gearCaption, _unitText, _brakeText, _overtakeIcon;
        UiShape _rankStrip, _gapShape, _feedbackBox, _brakeShape, _overtakeShape, _trackFill;
        readonly UiShape[] _leds = new UiShape[Leds], _lamps = new UiShape[3];
        UiShape[] _markers;
        bool _braking;
        CanvasGroup _hudGroup;

        /// <summary>Göstergeyi yumuşakça gizler ya da gösterir (yarış sonucu açılınca gizlenir).</summary>
        public void SetVisible(bool visible)
        {
            if (_hudGroup == null) return;
            Tw.Kill(_hudGroup);
            Tw.Fade(_hudGroup, _hudGroup.alpha, visible ? 1f : 0f, 0.25f);
        }

        public string FeedbackText => _shownFeedback;

        void Awake()
        {
            if (safeArea == null) safeArea = (RectTransform)transform;
            if (rankText == null) Build();
        }

        void OnEnable() => Subscribe();
        void Start()
        {
            Subscribe();
            ResetView();
            // eski dikey mini harita yerine üstteki yarış çizgisi kullanılır
            var mm = FindAnyObjectByType<MiniMapView>();
            if (mm != null) mm.gameObject.SetActive(false);
        }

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
            _shownCount = _shownRank = _shownRacers = _shownSpeed = _shownGear = _shownLeft = _shownLeds = -1; _shownGap = int.MinValue;
            _lastState = race != null ? race.State : RaceState.Countdown;
            SetFeedback("");
            if (countdownText != null) countdownText.text = "";
            if (overtakeText != null) overtakeText.text = "";
            if (_overtakeRt != null) U.Group(_overtakeRt.gameObject).alpha = 0f;
            if (brakeBar != null) brakeBar.enabled = false;
            if (_lightsRt != null) _lightsRt.gameObject.SetActive(false);
            if (_gapRt != null) _gapRt.gameObject.SetActive(false);
            if (_hudGroup != null) { Tw.Kill(_hudGroup); _hudGroup.alpha = 1f; }
        }

        void SetFeedback(string text)
        {
            if (feedbackText == null || text == _shownFeedback) return;
            _shownFeedback = text;
            feedbackText.text = text;
            if (_feedbackRt == null) return;
            bool show = !string.IsNullOrEmpty(text);
            _feedbackRt.gameObject.SetActive(show);
            if (!show) return;
            Color c = text == DriftText ? Theme.Orange : text == AirText ? Theme.Cyan : text == ContactText ? Theme.Red : text == DraftText ? Theme.Blue : Theme.Orange;
            string ic = text == DriftText ? Theme.IcFire : text == AirText ? Theme.IcRocket : text == ContactText ? Theme.IcWarning : text == DraftText ? Theme.IcSpeed : Theme.IcWarning;
            _feedbackBox.SetGradient(Color.Lerp(c, Color.white, 0.15f), c);
            _feedbackIcon.text = ic;
            Tw.Kill(_feedbackRt);
            Tw.Scale(_feedbackRt, 0.9f, 1f, 0.22f, Ease.OutCubic);
            var g = U.Group(_feedbackRt.gameObject);
            Tw.Kill(g); Tw.Fade(g, 0f, 1f, 0.15f);
        }

        void Update()
        {
            ApplySafeArea();
            var c = race;
            if (c == null || c.Racers.Count == 0) return;
            Subscribe();
            float dt = Time.unscaledDeltaTime;

            // ---- start ışıkları ve geri sayım: 3, 2, 1, BAŞLA ----
            if (c.State != RaceState.Countdown && _lastState == RaceState.Countdown) _goTimer = GoDuration;
            _lastState = c.State;
            if (countdownText != null)
            {
                if (c.State == RaceState.Countdown)
                {
                    int n = Mathf.Clamp(Mathf.CeilToInt(c.CountdownRemaining), 1, 3);
                    if (n != _shownCount) { _shownCount = n; countdownText.text = n.ToString(); Lights(4 - n, false); Punch(Color.white); }
                }
                else if (_goTimer > 0f)
                {
                    _goTimer -= dt;
                    if (_shownCount != 0) { _shownCount = 0; countdownText.text = LanguageService.Get("hud_start"); Lights(3, true); Punch(Theme.Green); }
                    if (_goTimer <= 0f) HideCountdown();
                }
                else if (_shownCount != -2) HideCountdown();
            }

            // ---- sıra ----
            var player = c.Player;
            int racers = c.Racers.Count;
            if (rankText != null && (player.Rank != _shownRank || racers != _shownRacers))
            {
                int before = _shownRank;
                _shownRank = player.Rank; _shownRacers = racers;
                rankText.text = player.Rank.ToString();
                _rankOf.text = "/" + racers;
                var rc = player.Rank == 1 ? Theme.Gold : Color.white;
                _rankStrip.SetGradient(player.Rank == 1 ? Theme.Gold : Theme.Accent, player.Rank == 1 ? Theme.Bronze : Theme.AccentDeep);
                if (before > 0 && c.State == RaceState.Racing && c.ElapsedTime > 1f)
                {
                    bool up = player.Rank < before;
                    Tw.Kill(rankText.transform);
                    Tw.Scale(rankText.transform, up ? 1.3f : 0.85f, 1f, 0.35f, Ease.OutBack);
                    Tw.Color(rankText, up ? Theme.Green : Theme.Red, rc, 0.7f);
                    Popup(up);
                    if (up) Haptics.Pulse(0.4f);
                }
                else rankText.color = rc;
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
                    _gapText.color = leader ? Theme.Ink : Color.white;
                    _gapShape.SetGradient(leader ? Theme.Gold : Theme.GlassHi, leader ? Theme.Hex(0xE8A317) : Theme.Glass);
                    if (!_gapRt.gameObject.activeSelf) { _gapRt.gameObject.SetActive(true); U.SlideIn(_gapRt, 0f, -30f); }
                }
            }
            if (c.track != null && c.track.Path != null)
            {
                int left = Mathf.Max(0, Mathf.RoundToInt((c.track.Path.TotalLength - player.Distance) / 10f) * 10);
                if (left != _shownLeft) { _shownLeft = left; _leftText.text = left + " m"; }
            }

            // ---- hız paneli ----
            var tel = player.Telemetry;
            int speed = tel != null ? Mathf.RoundToInt(tel.SpeedKmh) : 0;
            if (speedText != null && speed != _shownSpeed) { _shownSpeed = speed; speedText.text = speed.ToString(); }
            var motor = player.Motor;
            if (motor != null)
            {
                int gear = motor.Gearbox != null ? motor.Gear : 0;
                if (gearText != null && gear != _shownGear)
                {
                    _shownGear = gear; gearText.text = gear > 0 ? gear.ToString() : "-";
                    if (gear > 0) { Tw.Kill(gearText.transform); Tw.Scale(gearText.transform, 1.3f, 1f, 0.22f, Ease.OutBack); }
                }
                int lit = motor.Gearbox != null ? Mathf.Clamp(Mathf.RoundToInt(motor.Rpm * Leds), 0, Leds) : Mathf.Clamp(Mathf.RoundToInt(speed / 160f * Leds), 0, Leds);
                bool limiter = motor.Gearbox != null && motor.Rpm > 0.94f && Mathf.Repeat(Time.unscaledTime, 0.16f) < 0.08f;
                int key = limiter ? 100 : lit;
                if (key != _shownLeds)
                {
                    _shownLeds = key;
                    for (int i = 0; i < Leds; i++)
                    {
                        Color on = i < 5 ? Theme.Green : i < 9 ? Theme.Accent : Theme.Red;
                        if (limiter) _leds[i].SetSolid(Theme.Blue);
                        else _leds[i].SetSolid(i < lit ? on : new Color(1f, 1f, 1f, 0.08f));
                    }
                }
            }

            // ---- durum şeridi: havada > drift > kayma > temas > rüzgar arkası ----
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
                _brakeShape.SetGradient(braking ? Theme.Hex(0xFF5A5E) : new Color(1f, 1f, 1f, 0.05f), braking ? Theme.Red : new Color(1f, 1f, 1f, 0.03f));
                _brakeShape.SetOutline(2f, braking ? new Color(1f, 1f, 1f, 0.5f) : Theme.Stroke, braking ? Theme.RedDeep : Theme.Stroke);
                _brakeText.color = braking ? Color.white : Theme.Text3;
            }
        }

        void LateUpdate()
        {
            // yarış çizgisi işaretleri (kendi alt tuvalinde)
            var c = race;
            if (_markers == null || c == null || c.track == null || c.track.Path == null) return;
            float total = Mathf.Max(1f, c.track.Path.TotalLength);
            int n = Mathf.Min(_markers.Length, c.Racers.Count);
            for (int i = 0; i < n; i++)
            {
                var r = c.Racers[i];
                var rt = _markers[i].rectTransform;
                float t = Mathf.Clamp01(r.Distance / total);
                rt.anchoredPosition = new Vector2(-TrackW * 0.5f + TrackW * t, r.IsPlayer ? 0f : (r.HomeLane - 2) * 6f);
                float a = r.IsOut ? 0.3f : 1f;
                if (!Mathf.Approximately(_markers[i].color.a, a)) _markers[i].color = new Color(1f, 1f, 1f, a);
                if (r.IsPlayer) _trackFill.rectTransform.sizeDelta = new Vector2(TrackW * t, _trackFill.rectTransform.sizeDelta.y);
            }
        }

        void HideCountdown()
        {
            _shownCount = -2;
            countdownText.text = "";
            if (_lightsRt != null && _lightsRt.gameObject.activeSelf)
            {
                var g = U.Group(_lightsRt.gameObject);
                Tw.Kill(g);
                Tw.Fade(g, g.alpha, 0f, 0.25f).OnComplete(() => { if (_lightsRt != null) _lightsRt.gameObject.SetActive(false); });
            }
        }

        /// <summary>Start ışıkları: count kadar lamba kırmızı yanar; go ise hepsi yeşil.</summary>
        void Lights(int count, bool go)
        {
            if (_lightsRt == null) return;
            if (!_lightsRt.gameObject.activeSelf)
            {
                _lightsRt.gameObject.SetActive(true);
                var g = U.Group(_lightsRt.gameObject);
                Tw.Kill(g); g.alpha = 1f;
                Tw.Scale(_lightsRt, 0.9f, 1f, 0.25f, Ease.OutCubic);
            }
            for (int i = 0; i < _lamps.Length; i++)
            {
                bool on = go || i < count;
                Color col = go ? Theme.Green : Theme.Red;
                _lamps[i].SetGradient(on ? Color.Lerp(col, Color.white, 0.35f) : Theme.Hex(0x2A303C), on ? col : Theme.Hex(0x1C212B));
                _lamps[i].SetShadow(on ? 34f : 0f, Vector2.zero, col.WithA(on ? 0.55f : 0f));
                if (on && (go || i == count - 1)) { Tw.Kill(_lamps[i].transform); Tw.Scale(_lamps[i].transform, 1.18f, 1f, 0.25f, Ease.OutBack); }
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

        void Punch(Color col)
        {
            if (countdownText == null) return;
            countdownText.color = col == Theme.Green ? Theme.Accent : col;
            Tw.Kill(countdownText.transform);
            Tw.Scale(countdownText.transform, 1.5f, 1f, 0.35f, Ease.OutCubic);
            var g = U.Group(countdownText.gameObject);
            Tw.Kill(g); Tw.Fade(g, 0.2f, 1f, 0.18f);
            UiFeedback.Haptic?.Invoke(0.3f);
        }

        void Popup(bool up)
        {
            if (overtakeText == null) return;
            overtakeText.text = up ? LanguageService.Get("hud_overtook") : LanguageService.Get("hud_passed");
            Color col = up ? Theme.Green : Theme.Red;
            _overtakeShape.SetGradient(Color.Lerp(col, Color.white, 0.12f), col);
            _overtakeShape.SetOutline(2f, new Color(1f, 1f, 1f, 0.45f), Color.Lerp(col, Color.black, 0.3f));
            overtakeText.color = up ? Theme.Ink : Color.white;
            _overtakeIcon.color = overtakeText.color;
            _overtakeIcon.rectTransform.localRotation = Quaternion.Euler(0f, 0f, up ? -90f : 90f);
            var rt = _overtakeRt;
            var g = U.Group(rt.gameObject);
            Tw.Kill(rt); Tw.Kill(g);
            g.alpha = 1f;
            var home = new Vector2(Theme.Gutter, -262f);
            Tw.Move(rt, home + new Vector2(-80f, 0f), home, 0.3f, Ease.OutCubic);
            Tw.Fade(g, 1f, 0f, 0.3f, Ease.InQuad, 1.2f);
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
            var root = U.Stretch("Hud", safeArea);
            _hudGroup = U.Group(root.gameObject);
            _hudGroup.blocksRaycasts = false;

            // frende alt kenar parıltısı (tam genişlik)
            var brake = U.Rect("BrakeGlow", root, U.Bottom, U.Bottom, new Vector2(0f, -200f), new Vector2(3000f, 520f));
            var bg = U.Shape(brake, Theme.Red.WithA(0f), Theme.Red.WithA(0.42f), 0f);
            bg.Feather = 0f;
            brakeBar = bg;
            brake.SetAsFirstSibling();
            bg.enabled = false;

            // üst kenar okunurluk gölgesi
            var shade = U.Rect("TopShade", root, U.Top, U.Top, new Vector2(0f, 200f), new Vector2(3000f, 560f));
            U.Shape(shade, new Color(0f, 0f, 0f, 0.42f), new Color(0f, 0f, 0f, 0f), 0f).Feather = 0f;
            shade.SetAsFirstSibling();

            // ---- sıra plakası ----
            _rankPlate = U.Rect("RankPlate", root, U.TopLeft, U.Left, new Vector2(Theme.Gutter, -104f), new Vector2(240f, 136f));
            U.Glass(_rankPlate, 14f);
            var strip = U.Rect("Strip", _rankPlate, U.Left, new Vector2(6f, 0f), new Vector2(8f, 104f));
            _rankStrip = U.Shape(strip, Theme.Accent, Theme.AccentDeep, 2f);
            _rankCaption = U.Caption("Caption", _rankPlate, U.TopLeft, new Vector2(30f + 80f, -26f), new Vector2(160f, 30f), LanguageService.Get("hud_rank"), 20f, TextAlignmentOptions.Left, Theme.Text2, 6f);
            rankText = U.Text("Rank", _rankPlate, U.Left, new Vector2(30f + 46f, -14f), new Vector2(100f, 110f), 104f, Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Center);
            _rankOf = U.Text("Of", _rankPlate, U.Left, new Vector2(130f + 50f, -28f), new Vector2(100f, 60f), 44f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left, Theme.Text2);
            var gap = _gapRt = U.Rect("Gap", root, U.TopLeft, U.Left, new Vector2(Theme.Gutter, -200f), new Vector2(240f, 48f));
            _gapShape = U.Shape(gap, Theme.GlassHi, Theme.Glass, 10f);
            _gapShape.Chamfer = true;
            _gapText = U.Caption("Text", gap, U.Center, new Vector2(0f, 1f), new Vector2(230f, 44f), "", 22f, TextAlignmentOptions.Center, Color.white, 4f);

            // ---- sıra değişimi şeridi ----
            _overtakeRt = U.Rect("Overtake", root, U.TopLeft, U.Left, new Vector2(Theme.Gutter, -262f), new Vector2(300f, 60f));
            _overtakeShape = U.Shape(_overtakeRt, Theme.Green, Theme.Green, 10f, 12f);
            _overtakeShape.Chamfer = true;
            _overtakeIcon = U.Icon("Arrow", _overtakeRt, U.Left, new Vector2(40f, 0f), 40f, Theme.IcChevronLeft, Theme.Ink);
            overtakeText = U.Text("Text", _overtakeRt, U.Left, new Vector2(76f + 104f, 1f), new Vector2(208f, 56f), 32f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left);
            Theme.Caps(overtakeText, 3f);
            U.Group(_overtakeRt.gameObject).alpha = 0f;

            // ---- yarış çizgisi (üst orta) ----
            _trackRt = U.Rect("Track", root, U.Top, new Vector2(10f, -122f), new Vector2(TrackW + 60f, 60f));
            var sub = _trackRt.gameObject.AddComponent<Canvas>(); sub.overrideSorting = false;
            var line = U.Shape("Line", _trackRt, U.Center, Vector2.zero, new Vector2(TrackW, 6f), new Color(1f, 1f, 1f, 0.28f), new Color(1f, 1f, 1f, 0.28f), 3f);
            line.SetShadow(6f, Vector2.zero, new Color(0f, 0f, 0f, 0.4f));
            var fill = U.Rect("Fill", _trackRt, U.Center, U.Left, new Vector2(-TrackW * 0.5f, 0f), new Vector2(0f, 6f));
            _trackFill = U.Shape(fill, Theme.AccentHi, Theme.Accent, 3f);
            U.Shape("Start", _trackRt, U.Center, new Vector2(-TrackW * 0.5f, 0f), new Vector2(4f, 22f), Color.white, Color.white, 1f);
            U.Icon("Finish", _trackRt, U.Center, new Vector2(TrackW * 0.5f + 8f, 2f), 40f, Theme.IcFinish, Color.white);
            _markers = new UiShape[5];
            for (int i = _markers.Length - 1; i >= 0; i--)
            {
                bool me = i == RaceManager.PlayerIndex;
                if (me) continue;
                _markers[i] = Marker(i, 20f);
            }
            _markers[RaceManager.PlayerIndex] = Marker(RaceManager.PlayerIndex, 30f);   // en üstte çizilir
            _leftText = U.Text("Left", root, U.Top, new Vector2(10f + TrackW * 0.5f - 40f, -166f), new Vector2(200f, 36f), 27f, Theme.Font.Bold, Theme.Style.Shadow, TextAlignmentOptions.Right, new Color(1f, 1f, 1f, 0.92f));

            // ---- start ışıkları + sayı ----
            _lightsRt = U.Rect("StartLights", root, new Vector2(0.5f, 0.77f), Vector2.zero, new Vector2(440f, 150f));
            U.Glass(_lightsRt, 18f);
            for (int i = 0; i < 3; i++)
            {
                var l = U.Rect("Lamp" + i, _lightsRt, U.Center, new Vector2(-130f + i * 130f, 0f), new Vector2(96f, 96f));
                _lamps[i] = U.Shape(l, Theme.Hex(0x2A303C), Theme.Hex(0x1C212B), 48f);
                _lamps[i].SetOutline(3f, new Color(1f, 1f, 1f, 0.16f), new Color(0f, 0f, 0f, 0.4f));
            }
            _lightsRt.gameObject.SetActive(false);
            _countRt = U.Rect("Countdown", root, new Vector2(0.5f, 0.665f), Vector2.zero, new Vector2(900f, 240f));
            var csub = _countRt.gameObject.AddComponent<Canvas>(); csub.overrideSorting = false;
            countdownText = U.Text("Text", _countRt, U.Center, Vector2.zero, new Vector2(900f, 260f), 220f, Theme.Font.Title, Theme.Style.Shadow);
            countdownText.characterSpacing = 4f;
            countdownText.enableAutoSizing = true; countdownText.fontSizeMin = 100; countdownText.fontSizeMax = 220;

            // ---- durum şeridi ----
            _feedbackRt = U.Rect("Feedback", root, new Vector2(0.5f, 0.8f), Vector2.zero, new Vector2(420f, 76f));
            var fsub = _feedbackRt.gameObject.AddComponent<Canvas>(); fsub.overrideSorting = false;
            U.Glass(_feedbackRt, 12f, 12f);
            var fbox = U.Rect("IconBox", _feedbackRt, U.Left, new Vector2(10f + 30f, 0f), new Vector2(60f, 60f));
            _feedbackBox = U.Shape(fbox, Theme.Orange, Theme.Orange, 10f, 10f);
            _feedbackBox.Chamfer = true;
            _feedbackIcon = U.Icon("Icon", fbox, U.Center, Vector2.zero, 38f, Theme.IcFire, Theme.Ink);
            feedbackText = U.Text("Text", _feedbackRt, U.Left, new Vector2(86f + 155f, 1f), new Vector2(310f, 70f), 38f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left);
            Theme.Caps(feedbackText, 3f);
            feedbackText.enableAutoSizing = true; feedbackText.fontSizeMin = 24; feedbackText.fontSizeMax = 38;
            _feedbackRt.gameObject.SetActive(false);

            // ---- hız paneli ----
            _cluster = U.Rect("Cluster", root, U.Bottom, new Vector2(0f, 150f), new Vector2(540f, 196f));
            var ksub = _cluster.gameObject.AddComponent<Canvas>(); ksub.overrideSorting = false;
            U.Glass(_cluster, 18f);
            const float ledW = 30f, ledGap = 6f;
            float lx0 = -(Leds * ledW + (Leds - 1) * ledGap) * 0.5f + ledW * 0.5f;
            for (int i = 0; i < Leds; i++)
            {
                var l = U.Rect("Led" + i, _cluster, U.Top, new Vector2(lx0 + i * (ledW + ledGap), -24f), new Vector2(ledW, 12f));
                _leds[i] = U.Shape(l, Color.white, Color.white, 3f, 4f);
                _leds[i].Chamfer = true;
                _leds[i].SetSolid(new Color(1f, 1f, 1f, 0.08f));
            }
            var gearBox = U.Rect("GearBox", _cluster, U.Left, new Vector2(24f + 56f, -18f), new Vector2(112f, 112f));
            var gbs = U.Shape(gearBox, Theme.Hex(0x262E3F, 0.95f), Theme.Hex(0x1A202C, 0.95f), 12f);
            gbs.Chamfer = true; gbs.SetOutline(2f, Theme.StrokeHi, Theme.Stroke);
            gearText = U.Text("Gear", gearBox, U.Center, new Vector2(0f, 10f), new Vector2(100f, 80f), 72f, Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Center, Theme.Accent);
            _gearCaption = U.Caption("Caption", gearBox, U.Bottom, new Vector2(0f, 18f), new Vector2(110f, 24f), LanguageService.Get("hud_gear"), 17f, TextAlignmentOptions.Center, Theme.Text3, 4f);
            speedText = U.Text("Speed", _cluster, U.Center, new Vector2(10f, -6f), new Vector2(240f, 120f), 112f, Theme.Font.Title, Theme.Style.Plain, TextAlignmentOptions.Right);
            _unitText = U.Caption("Unit", _cluster, U.Center, new Vector2(30f, -70f), new Vector2(200f, 28f), LanguageService.Get("hud_kmh"), 20f, TextAlignmentOptions.Right, Theme.Text2, 5f);
            var bp = U.Rect("Brake", _cluster, U.Right, new Vector2(-24f - 54f, -18f), new Vector2(108f, 112f));
            _brakeShape = U.Shape(bp, new Color(1f, 1f, 1f, 0.05f), new Color(1f, 1f, 1f, 0.03f), 12f);
            _brakeShape.Chamfer = true; _brakeShape.SetOutline(2f, Theme.Stroke, Theme.Stroke);
            U.Shape("Ring", bp, U.Center, new Vector2(0f, 12f), new Vector2(46f, 46f), new Color(0f, 0f, 0f, 0f), new Color(0f, 0f, 0f, 0f), 23f).SetOutline(4f, Color.white.WithA(0.5f), Color.white.WithA(0.5f));
            _brakeText = U.Caption("Text", bp, U.Bottom, new Vector2(0f, 20f), new Vector2(104f, 26f), LanguageService.Get("hud_brake"), 18f, TextAlignmentOptions.Center, Theme.Text3, 4f);
        }

        UiShape Marker(int index, float size)
        {
            var rt = U.Rect("Racer" + index, _trackRt, U.Center, Vector2.zero, new Vector2(size, size));
            var s = U.Shape(rt, RaceManager.RacerColor(index), RaceManager.RacerColor(index), size * 0.5f);
            bool me = index == RaceManager.PlayerIndex;
            s.SetOutline(me ? 5f : 3f, me ? Color.white : new Color(0f, 0f, 0f, 0.55f), me ? Color.white : new Color(0f, 0f, 0f, 0.55f));
            if (me) s.SetShadow(10f, Vector2.zero, new Color(0f, 0f, 0f, 0.5f));
            return s;
        }
    }
}
