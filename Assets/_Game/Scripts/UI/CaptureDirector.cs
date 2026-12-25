using UnityEngine;
using UnityEngine.SceneManagement;
using ApexBrake.Game;
using ApexBrake.Racing;

namespace ApexBrake.UI
{
    /// <summary>
    /// Çekim yönetmeni (yalnızca -capture ile): ana ekranda biraz bekler, parası yeten en ucuz yükseltmeleri alır ve YARIŞ'a basar;
    /// ödül ekranında birkaç saniye sonra SONRAKİ BÖLÜM'e (yoksa TEKRAR'a) basar. Böylece video tüm döngüyü gösterir.
    /// </summary>
    public sealed class CaptureDirector : MonoBehaviour
    {
        public float mainWait = 2.5f, buyGap = 0.9f, raceDelay = 1.6f, rewardWait = 5f;
        float _t;
        int _bought;
        bool _pressed;
        // -captureTour 1: ana ekranda harita ve ayarlar kısaca açılır, ilk yarışta kısa bir duraklatma gösterilir (yeni arayüzün tanıtımı)
        bool _tour;
        int _tourStep, _races;

        public static CaptureDirector Ensure()
        {
            var d = FindAnyObjectByType<CaptureDirector>();
            if (d != null) return d;
            var go = new GameObject("CaptureDirector");
            DontDestroyOnLoad(go);
            return go.AddComponent<CaptureDirector>();
        }

        void Awake() => _tour = RaceSession.ArgInt("-captureTour", 0) == 1;
        void OnEnable() => SceneManager.sceneLoaded += OnScene;
        void OnDisable() => SceneManager.sceneLoaded -= OnScene;
        void OnScene(Scene s, LoadSceneMode m) { _t = 0f; _bought = 0; _pressed = false; if (s.name == SceneFlow.Race) _races++; }

        void Update()
        {
            var s = GameSession.Instance;
            if (s == null) return;
            _t += Time.deltaTime;
            var main = FindAnyObjectByType<MainScreen>();
            if (main != null && _tour && _tourStep < 4)
            {
                if (_tourStep == 0 && _t > 1.6f) { main.OpenMap(); _tourStep = 1; }
                else if (_tourStep == 1 && _t > 4.2f) { main.Map.Close(); _tourStep = 2; }
                else if (_tourStep == 2 && _t > 5.0f) { main.OpenSettings(); _tourStep = 3; }
                else if (_tourStep == 3 && _t > 7.0f) { main.Settings.Close(); _tourStep = 4; _t = 0.6f; }
                return;
            }
            if (_tour && _races == 1 && _tourStep < 6)
            {
                var pause = FindAnyObjectByType<PausePanel>();
                var race = FindAnyObjectByType<RaceManager>();
                if (pause != null && race != null && race.State == RaceState.Racing)
                {
                    if (_tourStep == 4 && race.ElapsedTime > 9f) { pause.Pause(); _tourStep = 5; _pauseAt = Time.unscaledTime; }
                    else if (_tourStep == 5 && Time.unscaledTime - _pauseAt > 2.2f) { pause.Resume(); _tourStep = 6; }
                }
            }
            if (main != null)
            {
                if (_t < mainWait || _pressed) return;
                float buyAt = mainWait + _bought * buyGap;
                if (_bought < 3 && _t >= buyAt)
                {
                    if (BuyCheapest(s)) { _bought++; return; }
                    _bought = 3;
                }
                if (_bought >= 3 && _t >= mainWait + 3 * buyGap + raceDelay) { _pressed = true; main.PressRace(); }
                return;
            }
            var reward = FindAnyObjectByType<RewardPanel>();
            if (reward != null && reward.IsOpen)
            {
                if (_pressed) return;
                if (_t < rewardWait) return;
                _pressed = true;
                if (reward.CanGoNext) reward.Next(); else reward.Retry();
            }
            else { _t = 0f; _pressed = false; }   // tekrar denemede sahne yeniden yüklenmez
        }

        float _pauseAt;

        static bool BuyCheapest(GameSession s)
        {
            UpgradeKind best = UpgradeKind.Acceleration; long cost = long.MaxValue;
            for (int i = 0; i < 4; i++)
            {
                var k = (UpgradeKind)i;
                if (!Progression.CanBuy(s.State, s.Balance, k)) continue;
                long c = Progression.Cost(s.State, s.Balance, k);
                if (c < cost) { cost = c; best = k; }
            }
            return cost != long.MaxValue && s.TryBuy(best);
        }
    }
}
