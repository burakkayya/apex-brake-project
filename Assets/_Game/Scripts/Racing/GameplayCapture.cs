using System.Collections.Generic;
using System.IO;
using System.Text;
using Unity.Collections;
using Unity.Profiling;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Oynanış çekimi (yalnızca komut satırıyla açılır): -capture &lt;klasör&gt; [-captureSeconds 120] [-captureFps 30]
    /// [-captureCourage 100: otomatik pilotun viraj cesareti, yüzde].
    /// Sahneler arası yaşar (açılıştan ana ekrana ve yarışa); yarışta oyuncu aracını otomatik pilot sürer. Sabit kare hızında
    /// her kare PNG yazılır, ses AudioRenderer ile kare kare kaydedilip sonunda audio.wav olarak yazılır (görüntüyle senkron).
    /// Süre dolunca uygulama kapanır. Kareler ve ses ffmpeg ile videoya çevrilir.
    /// Performans ölçümü: -perfLog &lt;dosya&gt; [-captureSeconds 90] [-perfQuality 0] [-perfCap 60]: aynı otomatik akış, kare yakalamadan;
    /// kare süresi, CPU ana/render iş parçacığı, GPU, kare başına bellek ayırma ve çizim çağrıları özetlenip dosyaya yazılır.
    /// </summary>
    [DefaultExecutionOrder(-300)]
    public sealed class GameplayCapture : MonoBehaviour
    {
        /// <summary>Çekim ya da ölçüm sürüyor mu (yarış oturumu otomatik pilotu açar, arayüz yönetmeni düğmelere basar).</summary>
        public static bool Active { get; private set; }
        public static bool PerfMode => !string.IsNullOrEmpty(RaceSession.ArgString("-perfLog"));
        public static bool Requested => !string.IsNullOrEmpty(RaceSession.ArgString("-capture")) || PerfMode;

        /// <summary>Komut satırı istiyorsa (ve henüz yoksa) kalıcı çekim nesnesini kurar.</summary>
        public static GameplayCapture EnsureFromArgs()
        {
            if (!Requested) return null;
            var existing = FindAnyObjectByType<GameplayCapture>();
            if (existing != null) return existing;
            var go = new GameObject("GameplayCapture");
            DontDestroyOnLoad(go);
            return go.AddComponent<GameplayCapture>();
        }

        string _dir;
        int _frame, _maxFrames;
        bool _audio;
        int _channels, _rate;
        readonly List<float> _samples = new List<float>(1 << 20);

        // ölçüm
        bool _perf;
        string _perfPath;
        float _perfElapsed, _perfDuration;
        readonly List<float> _frameMs = new List<float>(8192), _mainMs = new List<float>(8192), _renderMs = new List<float>(8192), _gpuMs = new List<float>(8192);
        readonly List<long> _gc = new List<long>(8192);
        readonly List<int> _draws = new List<int>(8192), _batches = new List<int>(8192), _setPass = new List<int>(8192), _tris = new List<int>(8192);
        ProfilerRecorder _gcRec, _drawRec, _batchRec, _setPassRec, _triRec;
        readonly FrameTiming[] _timings = new FrameTiming[1];
        int _raceFrames;

        void Awake()
        {
            _perfPath = RaceSession.ArgString("-perfLog");
            _perf = !string.IsNullOrEmpty(_perfPath);
            _dir = RaceSession.ArgString("-capture");
            if (!_perf && string.IsNullOrEmpty(_dir)) { enabled = false; return; }
            Active = true;
            if (_perf) { StartPerf(); return; }
            int fps = RaceSession.ArgInt("-captureFps", 30);
            _maxFrames = RaceSession.ArgInt("-captureSeconds", 120) * fps;
            Directory.CreateDirectory(_dir);
            Time.captureFramerate = fps;
            _rate = AudioSettings.outputSampleRate;
            _channels = AudioSettings.speakerMode == AudioSpeakerMode.Mono ? 1 : 2;
            _audio = AudioRenderer.Start();
            Debug.Log($"[GameplayCapture] {_dir} ← {_maxFrames} kare @ {fps} fps, ses {(_audio ? _rate + " Hz" : "yok")}");
        }

        void StartPerf()
        {
            _perfDuration = RaceSession.ArgInt("-captureSeconds", 90);
            int q = RaceSession.ArgInt("-perfQuality", -1);
            if (q >= 0 && q < QualitySettings.names.Length) QualitySettings.SetQualityLevel(q, true);
            int cap = RaceSession.ArgInt("-perfCap", -1);
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = cap;          // −1: sınırsız (pay ölçümü)
            PerformanceSettings.Locked = true;
            _gcRec = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "GC Allocated In Frame");
            _drawRec = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count");
            _batchRec = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Batches Count");
            _setPassRec = ProfilerRecorder.StartNew(ProfilerCategory.Render, "SetPass Calls Count");
            _triRec = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count");
            Debug.Log($"[Perf] {_perfDuration} sn, kalite {QualitySettings.names[QualitySettings.GetQualityLevel()]}, sınır {cap}");
        }

        void OnDestroy()
        {
            _gcRec.Dispose(); _drawRec.Dispose(); _batchRec.Dispose(); _setPassRec.Dispose(); _triRec.Dispose();
        }

        void LateUpdate()
        {
            if (_perf) { PerfFrame(); return; }
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, $"frame_{_frame:00000}.png"));
            if (_audio)
            {
                int n = AudioRenderer.GetSampleCountForCaptureFrame();
                if (n > 0)
                {
                    var buf = new NativeArray<float>(n * _channels, Allocator.Temp);
                    if (AudioRenderer.Render(buf)) _samples.AddRange(buf);
                    buf.Dispose();
                }
            }
            _frame++;
            if (_frame >= _maxFrames)
            {
                enabled = false;
                if (_audio) { AudioRenderer.Stop(); WriteWav(Path.Combine(_dir, "audio.wav")); }
                Debug.Log("[GameplayCapture] bitti");
                Application.Quit();
            }
        }

        void PerfFrame()
        {
            float dt = Time.unscaledDeltaTime;
            _perfElapsed += dt;
            // yalnız yarışta ölç (menü ve yükleme kareleri ayrı tutulmaz)
            var race = FindRace();
            bool racing = race != null && race.State == RaceState.Racing;
            FrameTimingManager.CaptureFrameTimings();
            if (racing && _perfElapsed > 1f)
            {
                _raceFrames++;
                _frameMs.Add(dt * 1000f);
                if (FrameTimingManager.GetLatestTimings(1, _timings) > 0)
                {
                    _mainMs.Add((float)_timings[0].cpuMainThreadFrameTime);
                    _renderMs.Add((float)_timings[0].cpuRenderThreadFrameTime);
                    _gpuMs.Add((float)_timings[0].gpuFrameTime);
                }
                _gc.Add(_gcRec.Valid ? _gcRec.LastValue : -1);
                _draws.Add(_drawRec.Valid ? (int)_drawRec.LastValue : -1);
                _batches.Add(_batchRec.Valid ? (int)_batchRec.LastValue : -1);
                _setPass.Add(_setPassRec.Valid ? (int)_setPassRec.LastValue : -1);
                _tris.Add(_triRec.Valid ? (int)_triRec.LastValue : -1);
            }
            if (_perfElapsed >= _perfDuration)
            {
                enabled = false;
                WritePerf();
                Application.Quit();
            }
        }

        RaceManager _race;
        RaceManager FindRace()
        {
            if (_race == null && Time.frameCount % 30 == 0) _race = FindAnyObjectByType<RaceManager>();
            return _race;
        }

        void WritePerf()
        {
            var sb = new StringBuilder();
            sb.AppendLine($"# ApexBrake performans ölçümü");
            sb.AppendLine($"cihaz: {SystemInfo.deviceModel} | CPU {SystemInfo.processorType} ({SystemInfo.processorCount}) | GPU {SystemInfo.graphicsDeviceName} | {SystemInfo.graphicsDeviceType}");
            sb.AppendLine($"çözünürlük: {Screen.width}x{Screen.height} | kalite: {QualitySettings.names[QualitySettings.GetQualityLevel()]} | hedef fps: {Application.targetFrameRate}");
            sb.AppendLine($"yarış karesi: {_raceFrames}");
            Stat(sb, "kare süresi (ms)", _frameMs);
            Stat(sb, "CPU ana iş parçacığı (ms)", _mainMs);
            Stat(sb, "CPU render iş parçacığı (ms)", _renderMs);
            Stat(sb, "GPU (ms)", _gpuMs);
            StatL(sb, "kare başına GC ayırma (bayt)", _gc);
            StatI(sb, "çizim çağrısı", _draws);
            StatI(sb, "batch", _batches);
            StatI(sb, "SetPass", _setPass);
            StatI(sb, "üçgen", _tris);
            int over = 0; foreach (var f in _frameMs) if (f > 1000f / 60f + 0.5f) over++;
            sb.AppendLine($"16,7 ms'yi aşan kare: {over} / {_frameMs.Count} ({(_frameMs.Count > 0 ? 100f * over / _frameMs.Count : 0f):0.0}%)");
            int gcFrames = 0; foreach (var g in _gc) if (g > 0) gcFrames++;
            sb.AppendLine($"bellek ayıran kare: {gcFrames} / {_gc.Count}");
            File.WriteAllText(_perfPath, sb.ToString());
            Debug.Log("[Perf]\n" + sb);
        }

        static void Stat(StringBuilder sb, string name, List<float> v)
        {
            if (v.Count == 0) { sb.AppendLine($"{name}: veri yok"); return; }
            var s = new List<float>(v); s.Sort();
            float avg = 0f; foreach (var x in s) avg += x; avg /= s.Count;
            sb.AppendLine($"{name}: ort {avg:0.00} | p50 {s[s.Count / 2]:0.00} | p95 {s[(int)(s.Count * 0.95f)]:0.00} | p99 {s[(int)(s.Count * 0.99f)]:0.00} | en kötü {s[s.Count - 1]:0.00}");
        }

        static void StatL(StringBuilder sb, string name, List<long> v)
        {
            var f = new List<float>(v.Count); foreach (var x in v) f.Add(x); Stat(sb, name, f);
        }

        static void StatI(StringBuilder sb, string name, List<int> v)
        {
            var f = new List<float>(v.Count); foreach (var x in v) f.Add(x); Stat(sb, name, f);
        }

        void WriteWav(string path)
        {
            using (var w = new BinaryWriter(File.Create(path)))
            {
                int bytes = _samples.Count * 2;
                w.Write(new[] { 'R', 'I', 'F', 'F' }); w.Write(36 + bytes);
                w.Write(new[] { 'W', 'A', 'V', 'E', 'f', 'm', 't', ' ' });
                w.Write(16); w.Write((short)1); w.Write((short)_channels); w.Write(_rate);
                w.Write(_rate * _channels * 2); w.Write((short)(_channels * 2)); w.Write((short)16);
                w.Write(new[] { 'd', 'a', 't', 'a' }); w.Write(bytes);
                foreach (var s in _samples) w.Write((short)Mathf.Clamp(Mathf.RoundToInt(s * 32767f), -32768, 32767));
            }
            Debug.Log($"[GameplayCapture] ses: {path} ({_samples.Count / Mathf.Max(1, _channels) / (float)_rate:0.0} sn)");
        }
    }
}
