using TMPro;
using UnityEngine;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Yarışta duraklatma: sağ üstte duraklat düğmesi; açılınca oyun zamanı ve ses durur. Pencerede başlık ve bölüm, ana eylem
    /// DEVAM ET, ikincil YENİDEN BAŞLA ve GARAJA DÖN, altta ayarlar. Yarış bitince ya da oyuncu oyun dışı kalınca düğme gizlenir.
    /// Uygulama arka plana geçerse kendiliğinden duraklar.
    /// </summary>
    public sealed class PausePanel : MonoBehaviour
    {
        public RaceSession session;

        Canvas _canvas;
        RectTransform _pauseBtnRt;
        UiModal _modal;
        TMP_Text _title, _subtitle;
        UiButton _resume, _restart, _garage, _settingsBtn;
        SettingsPanel _settings;
        float _prevScale = 1f;
        public bool IsPaused { get; private set; }

        void Start()
        {
            UiKit.EnsureEventSystem();
            _canvas = U.Canvas("PauseCanvas", transform, 15);
            var safe = U.SafeArea(_canvas);
            var pb = U.IconButton("Pause", safe, U.TopRight, new Vector2(-Theme.Gutter + 4f - 40f, -64f), 80f, Theme.IcPause, Pause);
            pb.body.SetGradient(Theme.GlassHi, Theme.Glass);
            _pauseBtnRt = (RectTransform)pb.transform;

            _modal = UiModal.Create(transform, "PauseModal", 16, new Vector2(860f, 940f), false, 0.82f);
            var card = _modal.card;
            var ib = U.Rect("IconBox", card, U.Top, new Vector2(0f, -110f), new Vector2(96f, 96f));
            var ibs = U.Shape(ib, Theme.Accent.WithA(0.16f), Theme.Accent.WithA(0.06f), 14f); ibs.Chamfer = true;
            ibs.SetOutline(2f, Theme.Accent.WithA(0.6f), Theme.Accent.WithA(0.2f));
            U.Icon("Icon", ib, U.Center, Vector2.zero, 56f, Theme.IcPause, Theme.Accent);
            _title = U.Text("Title", card, U.Top, new Vector2(0f, -218f), new Vector2(760f, 90f), 70f, Theme.Font.Title, Theme.Style.Plain);
            _title.characterSpacing = 3f;
            _subtitle = U.Caption("Subtitle", card, U.Top, new Vector2(0f, -280f), new Vector2(700f, 36f), "", 26f);
            _resume = U.Button("Resume", card, U.Top, new Vector2(0f, -410f), new Vector2(720f, 140f), BtnKind.Primary, "-", Theme.IcPlay, 56f, true, Resume);
            _restart = U.Button("Restart", card, U.Top, new Vector2(0f, -572f), new Vector2(720f, 116f), BtnKind.Secondary, "-", Theme.IcReplay, 42f, false, Restart);
            _garage = U.Button("Garage", card, U.Top, new Vector2(0f, -704f), new Vector2(720f, 116f), BtnKind.Secondary, "-", Theme.IcGarage, 42f, false, Garage);
            _settingsBtn = U.IconButton("Settings", card, U.Bottom, new Vector2(0f, 80f), 80f, Theme.IcSettings, OpenSettings);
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
            _subtitle.text = session != null ? LanguageService.Format("hud_level", session.Level) : "";
            _resume.label.text = LanguageService.Get("pause_resume");
            _restart.label.text = LanguageService.Get("pause_restart");
            _garage.label.text = LanguageService.Get("pause_garage");
            bool garage = SceneFlow.InBuild(SceneFlow.Main) && GameSession.Instance != null;
            _garage.gameObject.SetActive(garage);
            ((RectTransform)_settingsBtn.transform).anchoredPosition = new Vector2(0f, garage ? 80f : 190f);
            _modal.Open();
            U.PopIn((RectTransform)_resume.transform, 0.06f);
            U.PopIn((RectTransform)_restart.transform, 0.1f);
            U.PopIn((RectTransform)_garage.transform, 0.14f);
        }

        public void Resume()
        {
            if (!IsPaused) return;
            IsPaused = false;
            AudioListener.pause = false;
            _modal.Close();
            Tw.Delay(this, 0.16f, () => { if (!IsPaused) Time.timeScale = _prevScale; });
        }

        void Restart()
        {
            Unfreeze();
            var s = GameSession.Instance;
            if (s != null && session.RaceToken > 0) SceneFlow.StartRace(s, session.Level);
            else { _modal.Close(); session.Load(session.Level); }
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
