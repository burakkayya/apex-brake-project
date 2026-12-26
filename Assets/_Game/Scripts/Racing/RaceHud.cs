using TMPro;
using UnityEngine;
using ApexBrake.Localization;
using ApexBrake.UIKit;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Sade yarış göstergesi: solda sıra (3/5), üst ortada ince yarış çizgisi (oyuncu beyaz, rakipler kendi renginde), altta ortada küçük
    /// fren diski, sağda hız. Başta bölümün adı ve hedefleri kısa süre görünür; geçilen, geçen ve yarış dışı kalan rakibin adı sıranın altında
    /// bir an belirir; geri sayımda üç lamba ve sayı. Frende alttan hafif kızıllık yükselir.
    /// Duraklat düğmesi ayrı tuvaldedir. Görseller çalışma anında kurulur; yalnızca sunumdur: telemetriyi ve olayları okur.
    /// </summary>
    public sealed class RaceHud : MonoBehaviour
    {
        public RaceManager race;
        public TouchBrakeInput input;
        public RectTransform safeArea;            // tüm HUD öğelerinin ebeveyni; Screen.safeArea'ya oturtulur
        public TMP_Text countdownText;
        public TMP_Text rankText;
        public TMP_Text speedText;
        public UnityEngine.UI.Graphic brakeBar;   // frende alttan yükselen kızıllık
        public FrenDiski disk;

        public const float GoDuration = 0.9f;
        const float TrackW = 404f, IntroTime = 2.7f, IntroY = 70f, HintTime = 6f;

        /// <summary>Yarış başında görünen bölüm adı, altındaki satır (dünya, bölüm ya da patron) ve hedefler.</summary>
        public string IntroTitle = "", IntroSub = "", IntroGoals = "";
        /// <summary>Şu an görünen kısa haber (boşsa yok).</summary>
        public string News => _newsT > 0f ? _news.text : "";
        /// <summary>Eğitim açıkken bölüm adı ve fren ipucu gizlenir (aynı yerde eğitim paneli durur).</summary>
        public bool Egitim;

        RaceManager _subscribed;
        Rect _lastSafe;
        Vector2Int _lastScreen;
        RaceState _lastState = RaceState.Ended;
        float _goTimer, _fren, _introT;
        int _shownCount = -1, _shownRank = -1, _shownRacers = -1, _shownSpeed = -1;

        RectTransform _countRt, _lightsRt, _trackRt, _introRt;
        TMP_Text _rankOf, _unitText, _introTitle, _introSub, _introGoals, _hint, _news;
        float _newsT, _speedGlow; readonly float[] _gap = new float[RaceManager.RacerCount], _gapSince = new float[RaceManager.RacerCount]; readonly bool[] _wasOut = new bool[RaceManager.RacerCount];
        RaceSession _session; RaceGoals _goals;
        CanvasGroup _introGroup, _altGroup;
        UiShape _trackFill;
        readonly UiTas[] _lamps = new UiTas[3];
        UiShape[] _markers; readonly Color[] _markerPaint = new Color[RaceManager.RacerCount];
        CanvasGroup _hudGroup;

        /// <summary>Göstergeyi yumuşakça gizler ya da gösterir (yarış sonucu açılınca gizlenir).</summary>
        public void SetVisible(bool visible)
        {
            if (_hudGroup == null) return;
            Tw.Kill(_hudGroup);
            Tw.Fade(_hudGroup, _hudGroup.alpha, visible ? 1f : 0f, 0.25f);
        }

        void Awake()
        {
            if (safeArea == null) safeArea = (RectTransform)transform;
            if (rankText == null) Build();
        }

        void OnEnable() => Subscribe();
        void Start()
        {
            Subscribe();
            _session = FindAnyObjectByType<RaceSession>(); _goals = _session != null ? _session.Goals : null; if (_goals != null) _goals.TaskDone += OnTask;
            ResetView();
            // eski dikey mini harita yerine üstteki yarış çizgisi kullanılır
            var mm = FindAnyObjectByType<MiniMapView>();
            if (mm != null) mm.gameObject.SetActive(false);
        }

        void OnDisable()
        {
            if (_subscribed == null) return;
            _subscribed.Restarted -= ResetView;
            _subscribed = null;
        }

        void Subscribe()
        {
            if (race == null || _subscribed == race) return;
            OnDisable();
            race.Restarted += ResetView;
            _subscribed = race;
        }

        void ResetView()
        {
            _goTimer = 0f; _fren = 0f; _introT = 0f; _newsT = 0f; if (_news != null) _news.enabled = false; Intro();
            for (int i = 0; i < _gap.Length; i++) { _gap[i] = 0f; _gapSince[i] = -9f; _wasOut[i] = false; }
            _shownCount = _shownRank = _shownRacers = _shownSpeed = -1;
            _lastState = race != null ? race.State : RaceState.Countdown;
            if (countdownText != null) countdownText.text = "";
            if (brakeBar != null) brakeBar.enabled = false;
            if (_lightsRt != null) _lightsRt.gameObject.SetActive(false);
            if (_hudGroup != null) { Tw.Kill(_hudGroup); _hudGroup.alpha = 1f; }
        }

        void Update()
        {
            ApplySafeArea();
            var c = race;
            if (c == null || c.Racers.Count == 0) return;
            Subscribe();
            float dt = Zaman.Dt;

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
                _rankOf.rectTransform.anchoredPosition = new Vector2(Theme.Gutter + rankText.GetPreferredValues(rankText.text).x + 8f + 60f, -141f);
                _rankOf.text = "/" + racers;
                var rc = player.Rank == 1 ? Theme.Gold : Color.white;
                if (before > 0 && c.State == RaceState.Racing && c.ElapsedTime > 1f)
                {
                    bool up = player.Rank < before;
                    Tw.Kill(rankText.transform);
                    Tw.Scale(rankText.transform, up ? 1.3f : 0.85f, 1f, 0.35f, Ease.OutBack);
                    Tw.Color(rankText, up ? Theme.Green : Theme.Red, rc, 0.7f);
                    if (up) Haptics.Pulse(0.4f);
                }
                else rankText.color = rc;
            }

            // ---- hız ----
            var tel = player.Telemetry;
            int speed = tel != null ? Mathf.RoundToInt(tel.SpeedKmh) : 0;
            if (speedText != null && speed != _shownSpeed) { _shownSpeed = speed; speedText.text = speed.ToString(); }
            // rüzgâr arkasında buz mavisi, enerji boşalırken sarı
            bool atilim = player.Motor != null && player.Motor.Releasing; float parla = atilim ? 1f : c.State == RaceState.Racing && player.Motor != null ? Mathf.Clamp01(player.Motor.DraftFactor * 1.4f) : 0f;
            _speedGlow = Mathf.MoveTowards(_speedGlow, parla, dt * 5f); if (speedText != null) speedText.color = Color.Lerp(Color.white, atilim ? Theme.Accent : new Color(.55f, .90f, 1f), _speedGlow);
            Haber(c, player, dt);

            // ---- fren: disk ve alttan yükselen kızıllık ----
            bool braking = c.State != RaceState.Ended && input != null && input.IsBraking;
            _fren = Mathf.MoveTowards(_fren, braking ? 1f : 0f, dt * (braking ? 9f : 5f));
            if (disk != null) { disk.Fren = _fren; disk.Enerji = player.Motor != null ? player.Motor.Charge : 0f; disk.rectTransform.localScale = Vector3.one * (1f + .12f * _fren); }
            if (brakeBar != null) { brakeBar.enabled = _fren > .02f; brakeBar.color = new Color(1f, 1f, 1f, _fren); }

            // ---- bölüm adı ve ilk bölümün ipucu ----
            _introT += Mathf.Min(dt, .05f);   // sahne kurulurken geçen uzun kare sayılmaz
            if (_introGroup != null)
            {
                float a = Egitim ? 0f : Ss(.15f, .5f, _introT) * (1f - Ss(IntroTime - .5f, IntroTime, _introT));
                _introGroup.alpha = a; _introRt.anchoredPosition = new Vector2(Theme.Gutter - (1f - Ss(.15f, .6f, _introT)) * 50f, IntroY); if (_altGroup != null) _altGroup.alpha = 1f - Ss(0f, .22f, a);   // gösterge, yazı silinince gelir
                if (a > 0f && (_introTitle.text != IntroTitle || _introSub.text != IntroSub || _introGoals.text != IntroGoals)) { _introTitle.text = IntroTitle; _introSub.text = IntroSub; _introGoals.text = IntroGoals; }
            }
            if (_hint != null)
            {
                bool ilk = c.track != null && c.track.world == 1 && c.track.level == 1 && c.State == RaceState.Racing;
                float a = ilk && !Egitim ? 1f - Ss(HintTime - 1f, HintTime, c.ElapsedTime) : 0f;
                if (_hint.enabled != a > 0f) _hint.enabled = a > 0f;
                _hint.alpha = a;
            }
        }

        void OnDestroy() { if (_goals != null) _goals.TaskDone -= OnTask; }
        void OnTask() => Say(LanguageService.Get("hud_task_done"), Theme.Gold, 1.8f);

        /// <summary>Yarış başı yazıları: bölüm ve hedefleri; patron yarışında rakibin adı; günün pistinde altın süresi.</summary>
        void Intro()
        {
            if (_session == null) return; int w = _session.world, l = _session.Level;
            if (_session.DailyTrack is Game.DailyTrack g) { IntroTitle = LanguageService.Get("daily_title"); IntroSub = $"{WorldNames.World(w)}, {WorldNames.Level(w, l)}"; IntroGoals = LanguageService.Format("daily_gold", GoalText.Seconds(g.Gold)); return; }
            if (_session.Duel) { var b = Game.Rivals.Get(w, 0); IntroTitle = b.Name; IntroSub = LanguageService.Format("boss_sub", WorldNames.World(w)); }
            else { IntroTitle = WorldNames.Level(w, l); IntroSub = $"{WorldNames.World(w)}, {LanguageService.Format("main_level_sub", l)}"; }
            IntroGoals = _session.Goals != null && _session.Goals.HasGoals ? GoalText.Time(_session.Goals.Goals) + "  ·  " + GoalText.Task(_session.Goals.Goals) : "";
        }

        /// <summary>Geçilen, geçen ve yarış dışı kalan rakibi adıyla söyler (aynı rakip için en çok 2 saniyede bir).</summary>
        void Haber(RaceManager c, RacerEntry player, float dt)
        {
            if (_news == null) return;
            if (_newsT > 0f) { _newsT -= dt; _news.alpha = Mathf.Clamp01(_newsT * 4f); if (_newsT <= 0f) _news.enabled = false; }
            if (c.State != RaceState.Racing || player.IsOut || player.Finished) return;
            for (int i = 1; i < c.Racers.Count && i < _gap.Length; i++)
            {
                var r = c.Racers[i]; float g = player.Distance - r.Distance, once = _gap[i]; _gap[i] = g;
                if (r.IsOut) { if (!_wasOut[i]) { _wasOut[i] = true; if (Mathf.Abs(g) < 160f) Say(LanguageService.Format("hud_out_name", r.Name), Color.white); } continue; }
                if (once == 0f || once * g > 0f || Mathf.Abs(g) > 12f || c.ElapsedTime - _gapSince[i] < 2f) continue;
                _gapSince[i] = c.ElapsedTime; Say(LanguageService.Format(g > 0f ? "hud_passed_name" : "hud_passed_by", r.Name), g > 0f ? Theme.Green : Theme.Red);
            }
        }

        void Say(string text, Color color, float seconds = 1.3f)
        {
            if (_news == null || Egitim) return; _news.text = text; _news.color = color; _news.enabled = true; _newsT = seconds;
            Tw.Kill(_news.transform); Tw.Scale(_news.transform, 1.25f, 1f, .25f, Ease.OutCubic);
        }

        static float Ss(float a, float b, float x) { x = Mathf.Clamp01((x - a) / (b - a)); return x * x * (3f - 2f * x); }

        void LateUpdate()
        {
            // yarış çizgisi işaretleri (kendi alt tuvalinde)
            var c = race;
            if (_markers == null || c == null || c.track == null || c.track.Path == null) return;
            float total = Mathf.Max(1f, c.track.Path.TotalLength);
            int n = Mathf.Min(_markers.Length, c.Racers.Count);
            for (int i = n; i < _markers.Length; i++) if (_markers[i].gameObject.activeSelf) _markers[i].gameObject.SetActive(false);
            for (int i = 0; i < n; i++)
            {
                var r = c.Racers[i];
                var rt = _markers[i].rectTransform;
                float t = Mathf.Clamp01(r.Distance / total);
                float ben = Mathf.Clamp01(c.Player.Distance / total);
                float x = r.IsPlayer ? t : Mathf.Clamp01(ben + (t - ben) * 2.4f);   // yakındaki rakipler ayrılsın diye farkı açar
                rt.anchoredPosition = new Vector2(-TrackW * 0.5f + TrackW * x, 0f);
                if (!_markers[i].gameObject.activeSelf) _markers[i].gameObject.SetActive(true);
                if (!r.IsPlayer && _markerPaint[i] != r.Paint) { _markerPaint[i] = r.Paint; _markers[i].SetSolid(Color.Lerp(r.Paint, Color.white, .12f)); }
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
                _lamps[i].Ton = go ? Ton.Yesil : on ? Ton.Kirmizi : Ton.Mavi;
                if (on && (go || i == count - 1)) { Tw.Kill(_lamps[i].transform); Tw.Scale(_lamps[i].transform, 1.18f, 1f, 0.25f, Ease.OutBack); }
            }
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

            // üst kenar okunurluk gölgesi
            var shade = U.Rect("TopShade", root, U.Top, U.Top, new Vector2(0f, 200f), new Vector2(3000f, 466f));
            U.Shape(shade, new Color(.03f, .06f, .16f, 0.62f), new Color(.03f, .06f, .16f, 0f), 0f).Feather = 0f;
            shade.SetAsFirstSibling();

            // frende alttan yükselen kızıllık
            var brake = U.Rect("BrakeGlow", root, U.Bottom, U.Bottom, new Vector2(0f, -200f), new Vector2(3000f, 760f));
            var bg = U.Shape(brake, new Color(.89f, .19f, .12f, 0f), new Color(.89f, .19f, .12f, .40f), 0f);
            bg.Feather = 0f; bg.enabled = false; brakeBar = bg;
            brake.SetAsFirstSibling();

            // ---- sıra ----
            rankText = U.Text("Rank", root, U.TopLeft, new Vector2(Theme.Gutter + 100f, -127f), new Vector2(200f, 130f), 116f, Theme.Font.Title, Theme.Style.Shadow, TextAlignmentOptions.Left);
            _rankOf = U.Text("Of", root, U.TopLeft, new Vector2(Theme.Gutter + 140f, -141f), new Vector2(120f, 60f), 44f, Theme.Font.Heavy, Theme.Style.Shadow, TextAlignmentOptions.Left, new Color(1f, 1f, 1f, .80f));

            _news = U.Text("News", root, U.TopLeft, new Vector2(Theme.Gutter + 310f, -226f), new Vector2(600f, 60f), 42f, Theme.Font.Heavy, Theme.Style.Shadow, TextAlignmentOptions.Left);
            _news.rectTransform.pivot = new Vector2(0f, .5f); _news.rectTransform.anchoredPosition = new Vector2(Theme.Gutter, -226f); _news.enabled = false;

            // ---- yarış çizgisi (üst orta) ----
            _trackRt = U.Rect("Track", root, U.Top, new Vector2(0f, -122f), new Vector2(TrackW + 60f, 60f));
            var sub = _trackRt.gameObject.AddComponent<Canvas>(); sub.overrideSorting = false;
            var line = U.Shape("Line", _trackRt, U.Center, Vector2.zero, new Vector2(TrackW, 7f), new Color(1f, 1f, 1f, 0.42f), new Color(1f, 1f, 1f, 0.42f), 2f);
            line.SetShadow(6f, new Vector2(0f, -2f), new Color(.03f, .055f, .125f, 0.3f));
            var fill = U.Rect("Fill", _trackRt, U.Center, U.Left, new Vector2(-TrackW * 0.5f, 0f), new Vector2(0f, 7f));
            _trackFill = U.Shape(fill, Theme.Accent, Theme.Accent, 2f);
            _markers = new UiShape[5];
            for (int i = _markers.Length - 1; i >= 0; i--)
            {
                bool me = i == RaceManager.PlayerIndex;
                if (me) continue;
                _markers[i] = Marker(i, 17f);
            }
            _markers[RaceManager.PlayerIndex] = Marker(RaceManager.PlayerIndex, 26f);   // en üstte çizilir

            // ---- start ışıkları + sayı ----
            _lightsRt = U.Rect("StartLights", root, new Vector2(0.5f, 0.77f), Vector2.zero, new Vector2(560f, 180f));
            for (int i = 0; i < 3; i++)
            {
                var l = U.Rect("Lamp" + i, _lightsRt, U.Center, new Vector2(-176f + i * 176f, 0f), new Vector2(172f, 172f));
                _lamps[i] = l.gameObject.AddComponent<UiTas>(); _lamps[i].Ton = Ton.Mavi; _lamps[i].raycastTarget = false;
            }
            _lightsRt.gameObject.SetActive(false);
            _countRt = U.Rect("Countdown", root, new Vector2(0.5f, 0.665f), Vector2.zero, new Vector2(900f, 240f));
            var csub = _countRt.gameObject.AddComponent<Canvas>(); csub.overrideSorting = false;
            countdownText = U.Text("Text", _countRt, U.Center, Vector2.zero, new Vector2(900f, 260f), 220f, Theme.Font.Title, Theme.Style.Shadow);
            countdownText.characterSpacing = 4f;
            countdownText.enableAutoSizing = true; countdownText.fontSizeMin = 100; countdownText.fontSizeMax = 220;

            // ---- fren diski, hız (bölüm adı görünürken yerini ona bırakır) ----
            var alt = U.Stretch("Alt", root); _altGroup = U.Group(alt.gameObject);
            var d = U.Rect("Disk", alt, U.Bottom, new Vector2(0f, 130f), new Vector2(104f, 104f));
            disk = d.gameObject.AddComponent<FrenDiski>(); disk.raycastTarget = false;
            _hint = U.Text("Hint", root, U.Bottom, new Vector2(0f, 232f), new Vector2(900f, 60f), 36f, Theme.Font.Body, Theme.Style.Shadow, TextAlignmentOptions.Center);
            _hint.text = LanguageService.Get("hud_hint"); _hint.enabled = false;
            _unitText = U.Text("Unit", alt, U.BottomRight, new Vector2(-Theme.Gutter - 60f, 116f), new Vector2(120f, 40f), 30f, Theme.Font.Body, Theme.Style.Shadow, TextAlignmentOptions.Right, new Color(1f, 1f, 1f, .82f));
            _unitText.text = LanguageService.Get("hud_kmh");
            speedText = U.Text("Speed", alt, U.BottomRight, new Vector2(-Theme.Gutter - 92f - 110f, 128f), new Vector2(220f, 100f), 84f, Theme.Font.Title, Theme.Style.Shadow, TextAlignmentOptions.Right);
            foreach (var y in new[] { rankText, _rankOf, _news, _unitText, speedText }) Stil.Kenarli(y);

            // ---- bölüm adı (yarış başında) ----
            _introRt = U.Rect("Intro", root, U.BottomLeft, U.BottomLeft, new Vector2(Theme.Gutter, IntroY), new Vector2(940f, 180f));
            _introGroup = U.Group(_introRt.gameObject); _introGroup.alpha = 0f;
            U.Shape("Bar", _introRt, U.Left, new Vector2(5f, 0f), new Vector2(10f, 176f), Theme.Accent, Theme.Accent, 2f);
            _introTitle = U.Text("Title", _introRt, U.Left, new Vector2(40f + 440f, 48f), new Vector2(880f, 90f), 78f, Theme.Font.Title, Theme.Style.Shadow, TextAlignmentOptions.Left);
            _introSub = U.Text("Sub", _introRt, U.Left, new Vector2(42f + 440f, -14f), new Vector2(880f, 50f), 38f, Theme.Font.Body, Theme.Style.Shadow, TextAlignmentOptions.Left, new Color(1f, 1f, 1f, .86f));
            _introGoals = U.Text("Goals", _introRt, U.Left, new Vector2(42f + 440f, -66f), new Vector2(880f, 50f), 38f, Theme.Font.Bold, Theme.Style.Shadow, TextAlignmentOptions.Left, Theme.Gold);
        }

        UiShape Marker(int index, float size)
        {
            var rt = U.Rect("Racer" + index, _trackRt, U.Center, Vector2.zero, new Vector2(size, size));
            var s = U.Shape(rt, RaceManager.RacerColor(index), RaceManager.RacerColor(index), size * 0.5f);
            bool me = index == RaceManager.PlayerIndex;
            if (me) s.SetSolid(Color.white);
            if (me) s.SetShadow(10f, Vector2.zero, new Color(0f, 0f, 0f, 0.5f));
            return s;
        }
    }
}
