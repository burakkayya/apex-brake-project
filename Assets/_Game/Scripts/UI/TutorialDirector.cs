using TMPro;
using UnityEngine;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.Simulation;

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
            _panel.SetActive(true);
            _text.text = LanguageService.Get(key);
            _hideAt = seconds >= 999f ? -1f : Time.unscaledTime + seconds;
        }

        void Hide() { if (_panel != null) _panel.SetActive(false); _hideAt = -1f; }

        void Build()
        {
            var root = parent != null ? (Transform)parent : transform;
            var rt = UiKit.Rect("Tutorial", root, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0, -170), new Vector2(980, 230));
            UiKit.Img(rt, new Color(0f, 0f, 0f, 0.55f));
            _text = UiKit.Text("Hint", rt, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(940, 210), 58);
            _text.textWrappingMode = TextWrappingModes.Normal;
            _text.enableAutoSizing = true; _text.fontSizeMin = 30; _text.fontSizeMax = 58;
            _text.color = new Color(1f, 0.95f, 0.6f);
            _panel = rt.gameObject;
            _panel.SetActive(false);
        }
    }
}
