using System.Collections.Generic;
using System.IO;
using Unity.Collections;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Oynanış çekimi (yalnızca komut satırıyla açılır): -capture &lt;klasör&gt; [-captureSeconds 120] [-captureFps 30]
    /// [-captureCourage 100: otomatik pilotun viraj cesareti, yüzde].
    /// Sahneler arası yaşar (açılıştan ana ekrana ve yarışa); yarışta oyuncu aracını otomatik pilot sürer. Sabit kare hızında
    /// her kare PNG yazılır, ses AudioRenderer ile kare kare kaydedilip sonunda audio.wav olarak yazılır (görüntüyle senkron).
    /// Süre dolunca uygulama kapanır. Kareler ve ses ffmpeg ile videoya çevrilir.
    /// </summary>
    [DefaultExecutionOrder(-300)]
    public sealed class GameplayCapture : MonoBehaviour
    {
        /// <summary>Çekim sürüyor mu (yarış oturumu otomatik pilotu açar, arayüz yönetmeni düğmelere basar).</summary>
        public static bool Active { get; private set; }
        public static bool Requested => !string.IsNullOrEmpty(RaceSession.ArgString("-capture"));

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

        void Awake()
        {
            _dir = RaceSession.ArgString("-capture");
            if (string.IsNullOrEmpty(_dir)) { enabled = false; return; }
            Active = true;
            int fps = RaceSession.ArgInt("-captureFps", 30);
            _maxFrames = RaceSession.ArgInt("-captureSeconds", 120) * fps;
            Directory.CreateDirectory(_dir);
            Time.captureFramerate = fps;
            _rate = AudioSettings.outputSampleRate;
            _channels = AudioSettings.speakerMode == AudioSpeakerMode.Mono ? 1 : 2;
            _audio = AudioRenderer.Start();
            Debug.Log($"[GameplayCapture] {_dir} ← {_maxFrames} kare @ {fps} fps, ses {(_audio ? _rate + " Hz" : "yok")}");
        }

        void LateUpdate()
        {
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
