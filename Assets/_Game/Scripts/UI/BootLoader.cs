using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.SceneManagement;
using ApexBrake.Localization;
using ApexBrake.Racing;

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
            yield return LanguageService.Initialize();
            LanguageService.Apply(GameSession.Instance.State.Language);
            if (capture)
            {
                GameplayCapture.EnsureFromArgs();
                CaptureDirector.Ensure();
            }
            SceneManager.LoadScene(SceneFlow.Main);
        }
    }
}
