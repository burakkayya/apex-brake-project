using TMPro;
using UnityEngine;
using UnityEngine.UI;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Yarışta duraklatma: sağ üstte duraklat düğmesi; açılınca oyun zamanı ve ses durur, panelde DEVAM / YENİDEN BAŞLA /
    /// GARAJA DÖN ve ayarlar. Yarış bitince ya da oyuncu oyun dışı kalınca düğme gizlenir. Uygulama arka plana geçerse kendiliğinden duraklar.
    /// </summary>
    public sealed class PausePanel : MonoBehaviour
    {
        public RaceSession session;

        Canvas _canvas;
        RectTransform _card, _pauseBtnRt;
        CanvasGroup _dim;
        GameObject _overlay;
        TMP_Text _title;
        ArcadeButton _resume, _restart, _garage, _pauseBtn;
        SettingsPanel _settings;
        float _prevScale = 1f;
        public bool IsPaused { get; private set; }

        void Start()
        {
            UiKit.EnsureEventSystem();
            _canvas = U.Canvas("PauseCanvas", transform, 15);
            var safe = U.SafeArea(_canvas);
            _pauseBtn = U.Button("Pause", safe, U.TopRight, new Vector2(-80f, -80f), new Vector2(104f, 104f), BtnStyle.Dark, null, Theme.IcPause, 64f, 0f, 52f, Pause);
            _pauseBtnRt = (RectTransform)_pauseBtn.transform;

            _overlay = U.Stretch("Overlay", _canvas.transform).gameObject;
            var dimRt = U.Stretch("Dim", _overlay.transform);
            var ds = U.Shape(dimRt, new Color(0.02f, 0.02f, 0.08f, 0.7f), new Color(0.02f, 0.02f, 0.08f, 0.88f), 0f, 0f, true);
            ds.Feather = 0f;
            _dim = U.Group(dimRt.gameObject);
            var osafe = U.SafeArea(_canvas); osafe.SetParent(_overlay.transform, true);
            _card = U.Rect("Card", osafe, U.Center, Vector2.zero, new Vector2(820f, 940f));
            var cs = U.Panel(_card, 44f, 0f, true);
            cs.SetGradient(Theme.Hex(0x2A2585, 0.98f), Theme.Hex(0x121646, 0.98f));
            U.Icon("PauseIcon", _card, U.Top, new Vector2(0f, -110f), 110f, Theme.IcPause, Theme.Cyan);
            _title = U.Text("Title", _card, U.Top, new Vector2(0f, -230f), new Vector2(760f, 110f), 86f, Theme.Font.Title, Theme.Style.Outline);
            _resume = U.Button("Resume", _card, U.Top, new Vector2(0f, -400f), new Vector2(640f, 150f), BtnStyle.Success, "-", Theme.IcPlay, 70f, 26f, 30f, Resume);
            _restart = U.Button("Restart", _card, U.Top, new Vector2(0f, -575f), new Vector2(640f, 130f), BtnStyle.Primary, "-", Theme.IcReplay, 58f, 26f, 30f, Restart);
            _garage = U.Button("Garage", _card, U.Top, new Vector2(-110f, -740f), new Vector2(420f, 120f), BtnStyle.Secondary, "-", Theme.IcGarage, 52f, 26f, 30f, Garage);
            U.Button("Settings", _card, U.Top, new Vector2(220f, -740f), new Vector2(120f, 120f), BtnStyle.Dark, null, Theme.IcSettings, 70f, 0f, 60f, OpenSettings);
            _overlay.SetActive(false);
            _settings = SettingsPanel.Create(transform, 40);
        }

        void Update()
        {
            if (_pauseBtnRt == null || session == null || session.race == null) return;
            var race = session.race;
            var p = race.Player;
            bool can = race.State != RaceState.Ended && p != null && !p.Finished && !p.IsOut;
            if (_pauseBtnRt.gameObject.activeSelf != (can || IsPaused)) _pauseBtnRt.gameObject.SetActive(can || IsPaused);
        }

        void OnApplicationPause(bool paused)
        {
            if (paused && !IsPaused && _pauseBtnRt != null && _pauseBtnRt.gameObject.activeSelf) Pause();
        }

        public void Pause()
        {
            if (IsPaused) return;
            IsPaused = true;
            _prevScale = Time.timeScale > 0f ? Time.timeScale : 1f;
            Time.timeScale = 0f;
            AudioListener.pause = true;
            _title.text = LanguageService.Get("pause_title");
            _resume.label.text = LanguageService.Get("pause_resume");
            _restart.label.text = LanguageService.Get("pause_restart");
            _garage.label.text = LanguageService.Get("pause_garage");
            _garage.gameObject.SetActive(SceneFlow.InBuild(SceneFlow.Main) && GameSession.Instance != null);
            _overlay.SetActive(true);
            Tw.Fade(_dim, 0f, 1f, 0.2f);
            Tw.Scale(_card, 0.6f, 1f, 0.4f, Ease.OutBack);
            U.PopIn((RectTransform)_resume.transform, 0.08f, 0.7f, -30f);
            U.PopIn((RectTransform)_restart.transform, 0.14f, 0.7f, -30f);
            U.PopIn((RectTransform)_garage.transform, 0.2f, 0.7f, -30f);
        }

        public void Resume()
        {
            if (!IsPaused) return;
            IsPaused = false;
            AudioListener.pause = false;
            Tw.Fade(_dim, 1f, 0f, 0.15f);
            Tw.Scale(_card, 1f, 0.7f, 0.15f, Ease.InBack).OnComplete(() =>
            {
                if (this == null) return;
                _overlay.SetActive(false);
                if (!IsPaused) Time.timeScale = _prevScale;
            });
        }

        void Restart()
        {
            Unfreeze();
            var s = GameSession.Instance;
            if (s != null && session.RaceToken > 0) SceneFlow.StartRace(s, session.Level);
            else { _overlay.SetActive(false); session.Load(session.Level); }
        }

        void Garage()
        {
            Unfreeze();
            SceneFlow.ToMain();
        }

        void OpenSettings() { if (_settings != null) _settings.Open(); }

        void Unfreeze()
        {
            IsPaused = false;
            AudioListener.pause = false;
            Time.timeScale = 1f;
        }

        void OnDestroy()
        {
            if (IsPaused) { Time.timeScale = 1f; AudioListener.pause = false; }
        }
    }
}
