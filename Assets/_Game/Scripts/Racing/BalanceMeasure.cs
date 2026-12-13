using System.Collections.Generic;
using System.IO;
using UnityEngine;
using ApexBrake.Game;

namespace ApexBrake.Racing
{
    /// <summary>
    /// Kazanma tablosu ölçümü (yalnızca -measure &lt;csv&gt; ile; görüntüsüz oyuncu derlemesinde çalıştırılır): her bölüm için
    /// ızgaradaki her güçte 6 tohumla (ortalama oyuncu) ve 3·RivalLevel gücünde 4 tohumla (iyi oyuncu) gerçek fizik yarışları
    /// koşar. Her kare tek fizik adımıdır (captureDeltaTime 0,02); oyuncu bitirince ya da oyun dışı kalınca satır CSV'ye hemen
    /// eklenir. Yeniden çalıştırınca eksik satırlardan devam eder; bitince uygulama kapanır.
    /// </summary>
    [DefaultExecutionOrder(-150)]
    public sealed class BalanceMeasure : MonoBehaviour
    {
        public const int TypicalSeeds = 12, GoodSeeds = 4;
        public const float TimeoutSeconds = 150f;

        public RaceSession session;
        public string csvPath;
        readonly Queue<(int level, int power, string profile, int seed)> _todo = new Queue<(int, int, string, int)>();
        (int level, int power, string profile, int seed) _cur;
        bool _running;
        float _raceStart;
        int _done, _total;

        public static string Requested => RaceSession.ArgString("-measure");

        void Start()
        {
            Time.fixedDeltaTime = 0.02f;
            Time.captureDeltaTime = 0.02f;
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = -1;
            AudioListener.volume = 0f;
            foreach (var cam in FindObjectsByType<Camera>(FindObjectsSortMode.None)) cam.enabled = false;

            var balance = session.Balance;
            var existing = File.Exists(csvPath) ? WinTable.FromCsv(File.ReadAllText(csvPath)) : null;
            if (existing == null)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(csvPath)));
                File.WriteAllText(csvPath, WinTable.Header(balance.RivalLevel) + "\nlevel,power,profile,rank,out,dist,time\n");
            }
            for (int level = 1; level <= LevelCatalog.LevelCount(1); level++)
            {
                foreach (int p in WinTable.GridPowers(balance.RivalLevel, level))
                {
                    int have = existing != null ? existing.Count(level, p, WinTable.Typical) : 0;
                    for (int s = have; s < TypicalSeeds; s++) _todo.Enqueue((level, p, WinTable.Typical, s + 1));
                }
                int gp = System.Math.Max(0, 3 * balance.RivalLevel[level - 1]);
                int haveG = existing != null ? existing.Count(level, gp, WinTable.Good) : 0;
                for (int s = haveG; s < GoodSeeds; s++) _todo.Enqueue((level, gp, WinTable.Good, s + 1));
            }
            _total = _todo.Count;
            session.Completed += OnCompleted;
            Debug.Log($"[BalanceMeasure] {_total} yarış kaldı → {csvPath}");
            Next();
        }

        void Next()
        {
            if (_todo.Count == 0)
            {
                Debug.Log("[BalanceMeasure] bitti");
                Application.Quit();
                return;
            }
            _cur = _todo.Dequeue();
            var (a, s, t) = WinTable.Split(_cur.power);
            var f = Economy.PlayerFactors(session.Balance, a, s, t);
            var profile = _cur.profile == WinTable.Good ? PlayerModel.Good() : PlayerModel.Typical();
            int seed = 100003 * _cur.level + 1009 * _cur.power + 17 * _cur.seed + (_cur.profile == WinTable.Good ? 7 : 0);
            session.RunMeasured(_cur.level, f, seed, profile);
            _raceStart = Time.time;
            _running = true;
        }

        void OnCompleted(RaceResult r)
        {
            if (!_running) return;
            _running = false;
            Record(r);
        }

        void Record(RaceResult r)
        {
            File.AppendAllText(csvPath, WinTable.Row(_cur.level, _cur.power, _cur.profile, r) + "\n");
            _done++;
            if (_done % 10 == 0 || _todo.Count == 0)
                Debug.Log($"[BalanceMeasure] {_done}/{_total} (bölüm {_cur.level}, güç {_cur.power}, {_cur.profile}) → sıra {r.Rank}{(r.Out ? " OUT" : "")} {r.TimeSeconds:0.0} sn");
            Next();
        }

        void Update()
        {
            if (!_running) return;
            if (Time.time - _raceStart > TimeoutSeconds)
            {
                _running = false;
                var p = session.race.Player;
                float total = session.track.Path.TotalLength;
                Record(new RaceResult(RaceManager.RacerCount, true, Mathf.Clamp01(p.Distance / total), session.race.ElapsedTime));
            }
        }
    }
}
