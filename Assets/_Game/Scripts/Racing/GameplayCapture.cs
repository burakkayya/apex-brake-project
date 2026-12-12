using System.IO;
using UnityEngine;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Oynanış çekimi (yalnızca komut satırıyla açılır): -capture &lt;klasör&gt; [-captureSeconds 120] [-captureFps 30].
    /// Oyuncu aracını Usta bot sürer; sabit kare hızında her kare PNG yazılır, süre dolunca uygulama kapanır.
    /// Kareler ffmpeg ile videoya çevrilir.
    /// </summary>
    [DefaultExecutionOrder(-70)]
    public sealed class GameplayCapture : MonoBehaviour
    {
        public RaceManager race;
        public LevelSequence sequence;

        string _dir;
        int _frame, _maxFrames;

        void Awake()
        {
            _dir = LevelSequence.ArgString("-capture");
            if (string.IsNullOrEmpty(_dir)) { enabled = false; return; }
            int fps = LevelSequence.ArgInt("-captureFps", 30);
            _maxFrames = LevelSequence.ArgInt("-captureSeconds", 120) * fps;
            Directory.CreateDirectory(_dir);
            Time.captureFramerate = fps;
            if (race != null) race.playerAutopilot = true;
            if (sequence != null) sequence.autoAdvance = true;
            Debug.Log($"[GameplayCapture] {_dir} ← {_maxFrames} kare @ {fps} fps");
        }

        void LateUpdate()
        {
            ScreenCapture.CaptureScreenshot(Path.Combine(_dir, $"frame_{_frame:00000}.png"));
            _frame++;
            if (_frame >= _maxFrames)
            {
                enabled = false;
                Debug.Log("[GameplayCapture] bitti");
                Application.Quit();
            }
        }
    }
}
