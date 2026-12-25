using TMPro;
using UnityEngine;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Yarışta duraklatma: sağ üstte duraklat simgesi; açılınca oyun zamanı ve ses durur. Alttaki panelde bölüm, ses, müzik, titreşim düğmeleri,
    /// GARAJA DÖN, YENİDEN BAŞLA ve ana eylem DEVAM ET. Yarış bitince ya da oyuncu oyun dışı kalınca simge gizlenir. Uygulama arka plana
    /// geçerse kendiliğinden duraklar.
    /// </summary>
    public sealed class PausePanel : MonoBehaviour
    {
        public RaceSession session;

        RectTransform _pauseBtnRt, _panel;
        Canvas _ekran; CanvasGroup _grup;
        TMP_Text _title, _subtitle;
        KalipDugme _resume, _restart, _garage, _ses, _muzik, _titresim;
        float _prevScale = 1f;
        public bool IsPaused { get; private set; }

        const float PanelY = 60f;

        void Start()
        {
            UiKit.EnsureEventSystem();
            var c = U.Canvas("PauseCanvas", transform, 15); var safe = U.SafeArea(c);
            _pauseBtnRt = U.Rect("Pause", safe, U.TopRight, new Vector2(-74f, -122f), new Vector2(133f, 133f)); Stil.Dokunma(_pauseBtnRt);   // yalnız simge
            var b = _pauseBtnRt.gameObject.AddComponent<UnityEngine.UI.Button>(); b.transition = UnityEngine.UI.Selectable.Transition.None; b.onClick.AddListener(() => { UiFeedback.Tap(); Pause(); });
            for (int i = 0; i < 2; i++) U.Shape("Cubuk" + i, _pauseBtnRt, U.Center, new Vector2(i * 26f - 13f, 0f), new Vector2(13f, 50f), Color.white, Color.white, 2f).SetShadow(10f, new Vector2(0f, -3f), new Color(.03f, .055f, .125f, .5f));

            _ekran = U.Canvas("PauseModal", transform, 16); _grup = U.Group(_ekran.gameObject);
            var d = U.Stretch("Perde", _ekran.transform); U.Shape(d, Stil.Gece.WithA(.62f), Stil.Gece.WithA(.62f), 0f, 0f, true).Feather = 0f;
            _panel = U.Rect("Panel", U.SafeArea(_ekran), U.Bottom, U.Bottom, new Vector2(0f, PanelY), new Vector2(970f, 1180f)); Stil.Panel(_panel);
            _title = Stil.Yazi("Baslik", _panel, U.Top, new Vector2(0f, -120f), new Vector2(860f, 100f), 88f, Stil.Murekkep, Theme.Font.Title); _subtitle = Stil.Yazi("Bolum", _panel, U.Top, new Vector2(0f, -200f), new Vector2(860f, 56f), 47f, Stil.Gri, Theme.Font.Body);
            _ses = Simge("sound", -222f, () => GameSettings.SoundOn = !GameSettings.SoundOn); _muzik = Simge("music", 0f, () => GameSettings.MusicOn = !GameSettings.MusicOn); _titresim = Simge("buzz", 222f, () => { GameSettings.VibrationOn = !GameSettings.VibrationOn; if (GameSettings.VibrationOn) Haptics.Pulse(.8f); });
            _garage = Stil.Dugme("Garaj", _panel, U.Top, new Vector2(0f, -560f), new Vector2(860f, 172f), Ton.Mavi, "-", "home", 61f, Garage);
            _restart = Stil.Dugme("Yeniden", _panel, U.Top, new Vector2(0f, -771f), new Vector2(860f, 172f), Ton.Mavi, "-", "retry", 61f, Restart);
            _resume = Stil.Dugme("Devam", _panel, U.Top, new Vector2(0f, -1001f), new Vector2(860f, 210f), Ton.Sari, "-", null, 83f, Resume);
            _ekran.gameObject.SetActive(false);
        }

        KalipDugme Simge(string ad, float x, System.Action tik) => Stil.Dugme(ad, _panel, U.Top, new Vector2(x, -352f), new Vector2(177f, 177f), Ton.Mavi, null, ad, 60f, () => { tik(); Simgeler(); }, 90f);

        void Simgeler()
        {
            foreach (var (d, on) in new[] { (_ses, GameSettings.SoundOn), (_muzik, GameSettings.MusicOn), (_titresim, GameSettings.VibrationOn) }) { d.Ton = on ? Ton.Mavi : Ton.Pasif; d.simge.color = on ? Color.white : new Color(1f, 1f, 1f, .55f); }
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
            _subtitle.text = session != null ? $"{WorldNames.World(session.world)}, {LanguageService.Format("main_level_sub", session.Level)}" : "";
            _resume.label.text = LanguageService.Get("pause_resume");
            _restart.label.text = LanguageService.Get("pause_restart");
            _garage.label.text = LanguageService.Get("pause_garage");
            int hak = session != null && session.DailyTrack.HasValue && GameSession.Instance != null ? GameSession.Instance.DailyTries : -1;
            if (hak >= 0) { _subtitle.text = LanguageService.Get("daily_title"); _restart.label.text = LanguageService.Format("daily_try_again", hak); }
            _restart.Interactable = hak != 0;
            _garage.Interactable = SceneFlow.InBuild(SceneFlow.Main) && GameSession.Instance != null;
            Simgeler();
            _ekran.gameObject.SetActive(true); Tw.Kill(_grup); Tw.Kill(_panel);
            Tw.Fade(_grup, 0f, 1f, .2f); Tw.Move(_panel, new Vector2(0f, PanelY - 160f), new Vector2(0f, PanelY), .32f, Ease.OutBack);
        }

        void Kapat() { Tw.Kill(_grup); Tw.Kill(_panel); Tw.Fade(_grup, _grup.alpha, 0f, .15f).OnComplete(() => { if (this != null && !IsPaused) _ekran.gameObject.SetActive(false); }); }

        public void Resume()
        {
            if (!IsPaused) return;
            float olcek = _prevScale; Unfreeze(); Time.timeScale = olcek;
            Kapat();
        }

        void Restart()
        {
            Unfreeze(); Kapat();
            SceneFlow.Again(GameSession.Instance, session);
        }

        void Garage()
        {
            Unfreeze();
            SceneFlow.ToMain();
        }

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
