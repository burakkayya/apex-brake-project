using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.SceneManagement;
using ApexBrake.Localization;
using ApexBrake.Racing;
using ApexBrake.UIKit;

namespace ApexBrake.UI
{
    /// <summary>
    /// Açılış: oturum yoksa kaydı yükler (Application.persistentDataPath; çekimde ayrı "capture" klasörü, -captureMoney ile başlangıç
    /// parası), dili uygular (kayıtlı dil cihaz dilini ezer), çekim istendiyse kalıcı çekim nesnelerini kurar ve ana ekranı yükler.
    /// Oturum zaten varsa (testler) diske dokunmaz.
    /// </summary>
    public sealed class BootLoader : MonoBehaviour
    {
        IEnumerator Start()
        {
            if (!string.IsNullOrEmpty(BalanceMeasure.Requested))
            {
                RaceSetup.Clear();
                SceneManager.LoadScene(SceneFlow.Race);   // denge ölçümü: doğrudan yarış sahnesi
                yield break;
            }
            bool capture = GameplayCapture.Requested;
            if (GameSession.Instance == null)
            {
                string root = Application.persistentDataPath;
                if (capture)
                {
                    root = Path.Combine(root, "capture");
                    if (Directory.Exists(root)) Directory.Delete(root, true);
                }
                var s = GameSession.Init(new FileSaveStorage(root));
                long money = RaceSession.ArgInt("-captureMoney", 0);
                if (capture && money > 0) s.State.Money = money;
                // Çekim: ileri bir bölümden başla (-captureUnlock N) ve istatistikleri o seviyeye getir (-captureUpgrades N).
                int unlock = Mathf.Clamp(RaceSession.ArgInt("-captureUnlock", 1), 1, ApexBrake.Game.Progression.LevelsPerWorld);
                int ups = Mathf.Max(0, RaceSession.ArgInt("-captureUpgrades", 0));
                if (capture)
                {
                    s.State.UnlockedLevel = unlock;
                    for (int i = 0; i < 3; i++) s.State.UpgradeLevels[i] = ups;
                    s.SelectedLevel = unlock;
                }
            }
            float shown = Time.unscaledTime;
            Theme.Prewarm();
            SceneFade.Install();
            var bar = Splash();
            yield return LanguageService.Initialize();
            LanguageService.Apply(GameSession.Instance.State.Language);
            if (_tagline != null) _tagline.text = LanguageService.Get("splash_tag");
            if (_loading != null) _loading.text = LanguageService.Get("splash_loading");
            // logo animasyonu en az ~1,3 sn görünsün (çekim ve testler bekletilmez)
            float minTime = capture ? 0.4f : 1.3f;
            while (Time.unscaledTime - shown < minTime)
            {
                if (bar != null) bar.Fill = Mathf.Clamp01((Time.unscaledTime - shown) / minTime);
                yield return null;
            }
            if (bar != null) bar.Fill = 1f;
            if (capture)
            {
                GameplayCapture.EnsureFromArgs();
                CaptureDirector.Ensure();
            }
            SceneManager.LoadScene(SceneFlow.Main);
        }

        TMPro.TMP_Text _tagline, _loading;

        /// <summary>
        /// Açılış: koyu zemin, ortada iki satırlık yazı logosu (APEX beyaz, BRAKE vurgu sarısı) zıt yönlerden kayarak gelir; altında
        /// eğik vurgu çizgisi çizilir ve slogan belirir; en altta ince yükleme çubuğu.
        /// </summary>
        UiShape Splash()
        {
            var canvas = U.Canvas("SplashCanvas", transform);
            U.Backdrop(canvas.transform);
            var safe = U.SafeArea(canvas);
            var apex = U.Text("Apex", safe, U.Center, new Vector2(-40f, 150f), new Vector2(1000f, 200f), 200f, Theme.Font.Title, Theme.Style.Shadow, TMPro.TextAlignmentOptions.Center, Color.white);
            apex.text = "APEX"; apex.characterSpacing = 4f;
            var brake = U.Text("Brake", safe, U.Center, new Vector2(40f, -20f), new Vector2(1000f, 200f), 200f, Theme.Font.Title, Theme.Style.Shadow, TMPro.TextAlignmentOptions.Center, Theme.Accent);
            brake.text = "BRAKE"; brake.characterSpacing = 4f;
            U.SlideIn((RectTransform)apex.transform, 0.05f, -260f);
            U.SlideIn((RectTransform)brake.transform, 0.15f, 260f);
            var line = U.Rect("Line", safe, U.Center, new Vector2(0f, -150f), new Vector2(560f, 10f));
            var ls = U.Shape(line, Theme.AccentHi, Theme.Accent, 2f, 8f);
            ls.Horizontal = true;
            Tw.Scale(line, new Vector3(0f, 1f, 1f), Vector3.one, 0.45f, Ease.OutCubic, 0.35f);
            _tagline = U.Caption("Tagline", safe, U.Center, new Vector2(0f, -214f), new Vector2(900f, 44f), "", 30f, TMPro.TextAlignmentOptions.Center, Theme.Text2, 14f);
            U.PopIn((RectTransform)_tagline.transform, 0.5f, 1f, -10f);
            _loading = U.Caption("Loading", safe, U.Bottom, new Vector2(0f, 250f), new Vector2(600f, 32f), "", 22f, TMPro.TextAlignmentOptions.Center, Theme.Text3, 10f);
            var fill = U.Bar("Load", safe, U.Bottom, new Vector2(0f, 206f), new Vector2(440f, 6f), Theme.AccentHi, Theme.Accent, out _);
            fill.Fill = 0f;
            return fill;
        }
    }
}
