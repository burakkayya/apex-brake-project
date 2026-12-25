using TMPro;
using UnityEngine;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.Simulation;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Bölüm 1 öğreticisi (ilk kez oynanırken; GameState.TutorialDone): geri sayımda kontroller; yola çıkar çıkmaz "yana kaydır" (parmak
    /// kayana dek, en çok 5 sn); ilk viraj yaklaşırken ağır çekim ve "frenle, enerji topla" (basana dek, en çok 5 sn); basınca "virajın ortasında
    /// bırak"; ilk atılımda, ilk driftte ve ilk rüzgâr arkasında birer ipucu. Yeniden başlatınca baştan anlatır. Yarış bitince öğretici tamamlanmış sayılır. Otomatik pilotta (çekim) ağır çekim beklemesi yapılmaz.
    /// </summary>
    public sealed class TutorialDirector : MonoBehaviour
    {
        public RaceSession session;
        public TouchBrakeInput input;
        public RectTransform parent;
        public float brakeLead = 50f;
        public float slowMotion = 0.3f;

        TMP_Text _text;
        GameObject _panel;
        int _step;                 // 0 geri sayım, 1 viraja doğru, 2 ağır çekim, 3 serbest
        float _hideAt, _slowSince, _basili;
        RaceHud _hud;
        bool _driftShown, _draftShown, _slideShown, _boostShown;
        float _cornerStart = -1f;

        public bool Active { get; private set; }
        public string CurrentHint => _panel != null && _panel.activeSelf ? _text.text : "";
        public bool SlowMotion => _step == 2;

        void Start()
        {
            var s = GameSession.Instance;
            Active = s != null && !s.State.TutorialDone && session != null && session.world == 1 && session.Level == 1 && !session.DailyTrack.HasValue;
            if (!Active) { enabled = false; return; }
            Build();
            _hud = FindAnyObjectByType<RaceHud>(); if (_hud != null) _hud.Egitim = true;
            session.Completed += OnCompleted;
            var layout = session.track != null ? session.track.Layout : null;
            if (layout != null)
                for (int i = 0; i < layout.PieceCount; i++)
                    if (layout.SpanAt(i).Def.Kind == PieceKind.Corner) { _cornerStart = layout.SpanAt(i).Start; break; }
            if (session.race != null) session.race.Restarted += Bastan;
            Show("tut_controls", 999f);
        }

        void Bastan()
        {
            if (!enabled) return; if (_step == 2) Time.timeScale = 1f;
            _step = 0; _driftShown = _draftShown = _slideShown = _boostShown = false; Show("tut_controls", 999f);
        }

        void OnDestroy()
        {
            if (_hud != null) _hud.Egitim = false;
            if (session != null) { session.Completed -= OnCompleted; if (session.race != null) session.race.Restarted -= Bastan; }
            if (_step == 2) Time.timeScale = 1f;
        }

        void OnCompleted(ApexBrake.Game.RaceResult r)
        {
            if (_step == 2) Time.timeScale = 1f;
            _step = 3;
            Hide();
            GameSession.Instance?.MarkTutorialDone();
            if (_hud != null) _hud.Egitim = false;   // aynı sahnede tekrar denemede göstergeler geri gelir
            enabled = false;
        }

        void Update()
        {
            var race = session.race;
            if (race == null || race.Player == null) return;
            var p = race.Player;
            if (_disk != null) _disk.Fren = input != null && input.IsBraking || _step == 2 ? 1f : 0f;
            if (_hideAt > 0f && Time.unscaledTime >= _hideAt) Hide();
            if (_hand != null && _hand.gameObject.activeSelf) _hand.anchoredPosition = new Vector2(_kay ? Mathf.Sin(Time.unscaledTime * 3.4f) * 210f : 0f, 0f);   // el yana kayar

            switch (_step)
            {
                case 0:
                    if (race.State == RaceState.Racing) { _step = 1; _slideShown = true; Show("tut_slide", 5f); }
                    break;
                case 1:
                    if (_slideShown && _hideAt > 0f && input != null && input.IsSliding) _hideAt = Mathf.Min(_hideAt, Time.unscaledTime + .8f);
                    if (_cornerStart > 0f && p.Distance >= _cornerStart - brakeLead && p.Distance < _cornerStart)
                    {
                        Show("tut_brake", 999f);
                        if (!race.playerAutopilot) { Time.timeScale = slowMotion; _step = 2; _basili = 0f; _slowSince = Time.unscaledTime; }
                        else { _step = 3; _hideAt = Time.unscaledTime + 2.5f; }
                    }
                    break;
                case 2:
                    _basili = input != null && input.IsBraking && !input.IsSliding ? _basili + Time.unscaledDeltaTime : 0f;   // kaydırmanın ilk anı fren sayılmaz
                    if (_basili > .22f || Time.unscaledTime - _slowSince > 5f)
                    {
                        Time.timeScale = 1f;
                        _step = 3;
                        Show("tut_release", 6f);
                    }
                    break;
            }
            if (_step >= 1 && _step != 2)
            {
                if (_step == 3 && !_boostShown && p.Motor != null && p.Motor.Releasing) { _boostShown = true; Show("tut_boost", 2.6f); }
                else if (!_driftShown && p.Motor != null && p.Motor.Drifting) { _driftShown = true; Show("tut_drift", 3f); }
                else if (!_draftShown && p.Motor != null && p.Motor.DraftFactor > 0.35f && (_hideAt <= 0f || Time.unscaledTime > _hideAt))
                { _draftShown = true; Show("tut_draft", 3f); }
            }
        }

        void Show(string key, float seconds)
        {
            bool wasHidden = !_panel.activeSelf;
            _panel.SetActive(true);
            _text.text = LanguageService.Get(key);
            _hideAt = seconds >= 999f ? -1f : Time.unscaledTime + seconds;
            var rt = (RectTransform)_panel.transform;
            Tw.Kill(rt);
            var g = U.Group(_panel);
            Tw.Kill(g);
            if (wasHidden) { Tw.Fade(g, 0f, 1f, 0.2f); Tw.Scale(rt, 0.94f, 1f, 0.3f, Ease.OutCubic); }
            else { Tw.Scale(rt, 0.97f, 1f, 0.25f, Ease.OutCubic); }
            bool hand = key == "tut_brake" || key == "tut_slide"; _kay = key == "tut_slide";
            if (_hand != null) _hand.gameObject.SetActive(hand);
            if (_ring != null) _ring.gameObject.SetActive(hand && !_kay);
        }

        void Hide()
        {
            if (_panel != null) _panel.SetActive(false);
            if (_hand != null) _hand.gameObject.SetActive(false);
            if (_ring != null) _ring.gameObject.SetActive(false);
            _hideAt = -1f;
        }

        bool _kay; RectTransform _hand, _ring; FrenDiski _disk;

        void Build()
        {
            var root = parent != null ? (Transform)parent : transform;
            // ipucu paneli: yarış çizgisinin altında; solda fren diski, frende kızarır
            var rt = U.Rect("Tutorial", root, new Vector2(0.5f, 0.215f), Vector2.zero, new Vector2(1000f, 230f)); Stil.Panel(rt).raycastTarget = false;
            _disk = U.Rect("Disk", rt, U.Left, new Vector2(140f, 4f), new Vector2(156f, 156f)).gameObject.AddComponent<FrenDiski>(); _disk.raycastTarget = false; _disk.color = new Color(.55f, .6f, .72f, 1f);
            _text = Stil.Yazi("Hint", rt, U.Left, new Vector2(250f + 355f, 4f), new Vector2(710f, 190f), 52f, Stil.Murekkep, Theme.Font.Bold, TextAlignmentOptions.Left);
            _text.textWrappingMode = TextWrappingModes.Normal;
            // basılı tut işareti: el ikonu + yayılan halka
            _ring = U.Rect("HoldRing", root, new Vector2(0.5f, 0.335f), new Vector2(0f, 30f), new Vector2(220f, 220f));
            var rs = U.Shape(_ring, new Color(0f, 0f, 0f, 0f), new Color(0f, 0f, 0f, 0f), 110f);
            rs.SetOutline(6f, Theme.Accent.WithA(0.9f), Theme.Accent.WithA(0.9f));
            _ring.gameObject.AddComponent<Pulse>().amount = 0.25f;
            _ring.gameObject.AddComponent<Breathe>().min = 0.25f;
            _ring.gameObject.SetActive(false);
            _hand = (RectTransform)U.Icon("Hand", root, new Vector2(0.5f, 0.335f), Vector2.zero, 180f, Theme.IcTouch, Color.white).transform;
            Theme.Apply((TMP_Text)_hand.GetComponent<TMP_Text>(), Theme.Font.Icons, Theme.Style.Shadow);
            _hand.gameObject.AddComponent<Pulse>().amount = 0.08f;
            _hand.gameObject.SetActive(false);
            _panel = rt.gameObject;
            _panel.SetActive(false);
        }
    }
}
