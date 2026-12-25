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
            Theme.Prewarm();
            SceneFade.Install();
            var bar = Splash();
            yield return LanguageService.Initialize();
            LanguageService.Apply(GameSession.Instance.State.Language);
            if (_tagline != null) _tagline.text = LanguageService.Get("splash_tag");
            if (_loading != null) _loading.text = LanguageService.Get("splash_loading");
            // logo animasyonu en az ~2 sn görünsün (çekim ve testler bekletilmez)
            float minTime = capture ? 0.4f : 2.1f, gecen = 0f;
            while (gecen < minTime)
            {
                if (bar != null) bar.Fill = Mathf.Clamp01(gecen / minTime);
                yield return null; gecen += Zaman.Dt;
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

        /// <summary>Açılış: şehirde bekleyen araba, dönen fren diskini sıkan kaliper, inen yazı; altta slogan ve yükleme çubuğu.</summary>
        UiShape Splash()
        {
            var canvas = U.Canvas("SplashCanvas", transform); Stil.Foto("Resim", canvas.transform, "UI/acilis", .42f); Stil.Perde(canvas.transform, 430f, 230f, .6f); var safe = U.SafeArea(canvas);
            Stil.Logo(safe, U.Top, new Vector2(0f, -500f), 803f, true);
            _tagline = Stil.Yazi("Slogan", safe, U.Bottom, new Vector2(0f, 210f), new Vector2(980f, 70f), 55f, Color.white, Theme.Font.Bold); _tagline.characterSpacing = 6f; U.PopIn((RectTransform)_tagline.transform, .6f, 1f, -80f);
            var yuva = U.Rect("Yuva", safe, U.Bottom, new Vector2(0f, 120f), new Vector2(860f, 46f)); U.Shape(yuva, Stil.Murekkep, Stil.Murekkep, 16f).Chamfer = true;
            var ic = U.Stretch("Dolu", yuva, 9f); var d = U.Shape(ic, UiKalip.Renk(Ton.Sari, 0), UiKalip.Renk(Ton.Sari, 2), 10f); d.Chamfer = true; d.Fill = 0f;
            _loading = Stil.Yazi("Yukleniyor", safe, U.Bottom, new Vector2(0f, 62f), new Vector2(600f, 44f), 32f, Stil.Soluk, Theme.Font.Body); return d;
        }
    }
}
