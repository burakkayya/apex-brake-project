using TMPro;
using UnityEngine;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.Simulation;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Bölüm 1 öğreticisi (ilk kez oynanırken; GameState.TutorialDone): geri sayımda kontrol ipucu; ilk viraj yaklaşırken ağır
    /// çekim ve "FRENE BAS" (oyuncu frene basana dek, en çok 5 sn); frenden sonra "bırak, gaza bas"; ilk driftte ve ilk rüzgar
    /// arkasında birer ipucu. Yarış bitince öğretici tamamlanmış sayılır. Otomatik pilotta (çekim) ağır çekim beklemesi yapılmaz.
    /// </summary>
    public sealed class TutorialDirector : MonoBehaviour
    {
        public RaceSession session;
        public TouchBrakeInput input;
        public RectTransform parent;
        public float brakeLead = 70f;
        public float slowMotion = 0.3f;

        TMP_Text _text;
        GameObject _panel;
        int _step;                 // 0 geri sayım, 1 viraja doğru, 2 ağır çekim, 3 serbest
        float _hideAt, _slowSince;
        bool _driftShown, _draftShown;
        float _cornerStart = -1f;

        public bool Active { get; private set; }
        public string CurrentHint => _panel != null && _panel.activeSelf ? _text.text : "";
        public bool SlowMotion => _step == 2;

        void Start()
        {
            var s = GameSession.Instance;
            Active = s != null && !s.State.TutorialDone && session != null && session.Level == 1;
            if (!Active) { enabled = false; return; }
            Build();
            session.Completed += OnCompleted;
            var layout = session.track != null ? session.track.Layout : null;
            if (layout != null)
                for (int i = 0; i < layout.PieceCount; i++)
                    if (layout.SpanAt(i).Def.Kind == PieceKind.Corner) { _cornerStart = layout.SpanAt(i).Start; break; }
            Show("tut_controls", 999f);
        }

        void OnDestroy()
        {
            if (session != null) session.Completed -= OnCompleted;
            if (_step == 2) Time.timeScale = 1f;
        }

        void OnCompleted(ApexBrake.Game.RaceResult r)
        {
            if (_step == 2) Time.timeScale = 1f;
            _step = 3;
            Hide();
            GameSession.Instance?.MarkTutorialDone();
            enabled = false;
        }

        void Update()
        {
            var race = session.race;
            if (race == null || race.Player == null) return;
            var p = race.Player;
            if (_hideAt > 0f && Time.unscaledTime >= _hideAt) Hide();

            switch (_step)
            {
                case 0:
                    if (race.State == RaceState.Racing) { _step = 1; _hideAt = Time.unscaledTime + 2f; }
                    break;
                case 1:
                    if (_cornerStart > 0f && p.Distance >= _cornerStart - brakeLead && p.Distance < _cornerStart)
                    {
                        Show("tut_brake", 999f);
                        if (!race.playerAutopilot) { Time.timeScale = slowMotion; _step = 2; _slowSince = Time.unscaledTime; }
                        else { _step = 3; _hideAt = Time.unscaledTime + 2.5f; }
                    }
                    break;
                case 2:
                    if ((input != null && input.IsBraking) || Time.unscaledTime - _slowSince > 5f)
                    {
                        Time.timeScale = 1f;
                        _step = 3;
                        Show("tut_release", 2.5f);
                    }
                    break;
            }
            if (_step >= 1 && _step != 2)
            {
                if (!_driftShown && p.Motor != null && p.Motor.Drifting) { _driftShown = true; Show("tut_drift", 3f); }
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
            bool hand = key == "tut_brake" || key == "tut_controls";
            if (_hand != null) _hand.gameObject.SetActive(hand);
            if (_ring != null) _ring.gameObject.SetActive(hand);
        }

        void Hide()
        {
            if (_panel != null) _panel.SetActive(false);
            if (_hand != null) _hand.gameObject.SetActive(false);
            if (_ring != null) _ring.gameObject.SetActive(false);
            _hideAt = -1f;
        }

        RectTransform _hand, _ring;

        void Build()
        {
            var root = parent != null ? (Transform)parent : transform;
            // ipucu kartı: yarış çizgisinin altında, koyu cam; solda vurgu renginde bilgi kutusu
            var rt = U.Rect("Tutorial", root, new Vector2(0.5f, 0.215f), Vector2.zero, new Vector2(1000f, 190f));
            var shape = U.Glass(rt, 18f);
            shape.SetGradient(Theme.Hex(0x101624, 0.9f), Theme.Hex(0x0A0E16, 0.86f));
            shape.SetOutline(2f, Theme.Accent.WithA(0.7f), Theme.Accent.WithA(0.2f));
            var box = U.Rect("IconBox", rt, U.Left, new Vector2(28f + 50f, 0f), new Vector2(100f, 100f));
            var bs = U.Shape(box, Theme.AccentHi, Theme.Accent, 14f); bs.Chamfer = true;
            U.Icon("Icon", box, U.Center, Vector2.zero, 60f, Theme.IcInfo, Theme.Ink);
            _text = U.Text("Hint", rt, U.Left, new Vector2(150f + 410f, 0f), new Vector2(820f, 170f), 46f, Theme.Font.Heavy, Theme.Style.Plain, TextAlignmentOptions.Left);
            _text.textWrappingMode = TextWrappingModes.Normal;
            _text.enableAutoSizing = true; _text.fontSizeMin = 28; _text.fontSizeMax = 46;
            _text.color = Color.white;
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
