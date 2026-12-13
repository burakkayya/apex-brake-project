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
            var bar = Splash();
            yield return LanguageService.Initialize();
            LanguageService.Apply(GameSession.Instance.State.Language);
            // logo animasyonu en az ~1,1 sn görünsün (çekim ve testler bekletilmez)
            float minTime = capture ? 0.4f : 1.1f;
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

        /// <summary>Açılış logosu: renk geçişli zemin, harfleri sırayla kayarak gelen APEX BRAKE, altında yükleme çubuğu.</summary>
        UiShape Splash()
        {
            var canvas = U.Canvas("SplashCanvas", transform);
            U.Backdrop(canvas.transform);
            var safe = U.SafeArea(canvas);
            string word1 = "APEX", word2 = "BRAKE";
            for (int w = 0; w < 2; w++)
            {
                string word = w == 0 ? word1 : word2;
                float y = w == 0 ? 120f : -40f, step = 150f;
                float x0 = -(word.Length - 1) * step * 0.5f;
                for (int i = 0; i < word.Length; i++)
                {
                    var t = U.Text("L" + w + i, safe, U.Center, new Vector2(x0 + i * step, y), new Vector2(170f, 200f), 190f, Theme.Font.Title, Theme.Style.Outline,
                        TMPro.TextAlignmentOptions.Center, w == 0 ? Color.white : Theme.AccentHot);
                    t.text = word[i].ToString();
                    var rt = (RectTransform)t.transform;
                    float d = 0.05f * i + 0.25f * w;
                    U.Group(t.gameObject).alpha = 0f;
                    Tw.Fade(U.Group(t.gameObject), 0f, 1f, 0.15f, Ease.OutQuad, d);
                    Tw.Move(rt, rt.anchoredPosition + new Vector2(900f, 0f), rt.anchoredPosition, 0.45f, Ease.OutBack, d);
                }
            }
            var stripe = U.Rect("Stripe", safe, U.Center, new Vector2(0f, -170f), new Vector2(760f, 16f));
            var ss = U.Shape(stripe, Theme.Accent, Theme.AccentHot, 8f, 20f);
            ss.Horizontal = true;
            Tw.Scale(stripe, new Vector3(0f, 1f, 1f), Vector3.one, 0.5f, Ease.OutCubic, 0.45f);
            var fill = U.Bar("Load", safe, U.Bottom, new Vector2(0f, 240f), new Vector2(560f, 26f), Theme.Cyan, Theme.Blue, out _);
            fill.Fill = 0f;
            return fill;
        }
    }
}
