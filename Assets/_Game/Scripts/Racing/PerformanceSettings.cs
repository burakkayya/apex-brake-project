using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Kare hızı politikası: sabit 60 fps hedefi (mobilde varsayılan 30'dur), ekran kararmaz. Mobilde pahalı son işlemler hafifletilir
    /// (hareket bulanıklığı kapalı, bloom yarım çözünürlük). Cihazda (Editor dışı) uyarlanır çözünürlük: kare süresi 60 fps bütçesini
    /// aşarsa URP render ölçeği kademeli düşer, rahatlayınca geri çıkar; böylece zayıf cihazda da 60 korunur.
    /// Ölçüm/çekim/test kendi ayarını yaparsa Locked ile dokunulmaz.
    /// </summary>
    public static class PerformanceSettings
    {
        public const int TargetFps = 60;
        /// <summary>true iken uyarlanır kalite çözünürlüğe dokunmaz (performans ölçümü, testler).</summary>
        public static bool Locked;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Init()
        {
            if (Application.isBatchMode) return;
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = TargetFps;
            Screen.sleepTimeout = SleepTimeout.NeverSleep;
            SceneManager.sceneLoaded += OnScene;
            if (!Application.isEditor)
            {
                var go = new GameObject("[AdaptiveQuality]") { hideFlags = HideFlags.HideAndDontSave };
                Object.DontDestroyOnLoad(go);
                go.AddComponent<AdaptiveQuality>();
            }
        }

        static void OnScene(Scene s, LoadSceneMode m)
        {
            if (!Application.isMobilePlatform) return;
            foreach (var vol in Object.FindObjectsByType<Volume>())
            {
                if (vol.sharedProfile == null) continue;
                var p = vol.profile;   // sahne kopyası (varlık değişmez)
                if (p.TryGet<MotionBlur>(out var mb)) mb.active = false;
                if (p.TryGet<Bloom>(out var bloom)) { bloom.highQualityFiltering.Override(false); bloom.downscale.Override(BloomDownscaleMode.Half); }
            }
        }
    }

    /// <summary>Kare süresine göre URP render ölçeğini ayarlar (yalnız cihazda).</summary>
    public sealed class AdaptiveQuality : MonoBehaviour
    {
        public const float MinScale = 0.6f, Step = 0.05f;
        float _avg = 1000f / PerformanceSettings.TargetFps, _slowFor, _fastFor, _baseScale = -1f;

        UniversalRenderPipelineAsset Asset => GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;

        void Update()
        {
            var a = Asset;
            if (a == null || PerformanceSettings.Locked) return;
            if (_baseScale < 0f) _baseScale = a.renderScale;
            float ms = Time.unscaledDeltaTime * 1000f;
            if (ms > 100f) return;   // yükleme/sahne geçişi
            _avg = Mathf.Lerp(_avg, ms, 0.05f);
            float budget = 1000f / PerformanceSettings.TargetFps;
            if (_avg > budget + 1.2f) { _slowFor += Time.unscaledDeltaTime; _fastFor = 0f; }
            else if (_avg < budget * 0.78f) { _fastFor += Time.unscaledDeltaTime; _slowFor = 0f; }
            else { _slowFor = 0f; _fastFor = 0f; }
            if (_slowFor > 1.5f && a.renderScale > MinScale + 0.001f) { a.renderScale = Mathf.Max(MinScale, a.renderScale - Step); _slowFor = 0f; }
            else if (_fastFor > 5f && a.renderScale < _baseScale - 0.001f) { a.renderScale = Mathf.Min(_baseScale, a.renderScale + Step); _fastFor = 0f; }
        }
    }
}
