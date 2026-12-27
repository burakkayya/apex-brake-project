using UnityEngine;
using UnityEditor;
using System;
using System.Collections;
using System.Reflection;
using ApexBrake.Racing;
using ApexBrake.UI;
// Oyundan sesli video: kareler ve ses Logs/video/<bölüm>/ içine yazılır, video.py birleştirir.
public static class Video
{
    const BindingFlags G = BindingFlags.NonPublic | BindingFlags.Instance; const int Fps = 30; static GameplayCapture _c;
    static T Bul<T>() where T : UnityEngine.Object => UnityEngine.Object.FindAnyObjectByType<T>();
    static void Yaz(string ad, object v) => typeof(GameplayCapture).GetField(ad, G).SetValue(_c, v);
    static float Gecen => _c == null ? 0f : (int)typeof(GameplayCapture).GetField("_frame", G).GetValue(_c) / (float)Fps;
    static bool Bitti => _c == null || !_c.enabled;
    static void Basla(string ad, float sn)
    {
        if (_c != null) UnityEngine.Object.Destroy(_c.gameObject);
        string d = "Logs/video/" + ad; if (System.IO.Directory.Exists(d)) System.IO.Directory.Delete(d, true); System.IO.Directory.CreateDirectory(d);
        var go = new GameObject("Video"); UnityEngine.Object.DontDestroyOnLoad(go); _c = go.AddComponent<GameplayCapture>();
        Yaz("_dir", d); Yaz("_maxFrames", (int)(sn * Fps)); Yaz("_rate", AudioSettings.outputSampleRate); Yaz("_channels", AudioSettings.speakerMode == AudioSpeakerMode.Mono ? 1 : 2);
        Time.timeScale = 1f; Time.captureFramerate = Fps; AudioRenderer.Stop(); Yaz("_audio", AudioRenderer.Start()); _c.enabled = true;
    }
    static void Bit(string ad) { Time.captureFramerate = 0; System.IO.File.WriteAllText("Logs/video/" + ad + "/bitti.txt", "ok"); }
    static void Yap(string s) { try { YapIc(s); } catch (Exception e) { Debug.LogException(e); } }
    static void YapIc(string s)
    {
        var a = Bul<MainScreen>(); var q = s.Split(':');
        switch (q[0]) { case "araba": a.StepCar(int.Parse(q[1])); break; case "gun": a.OpenDaily(); break; case "gunkapa": a.DailyPage.Close(); break; case "harita": a.OpenMap(); break; case "haritakapa": a.Map.Close(); break; case "dunyalar": a.OpenWorlds(); break; case "sec": a.Worlds.Sec(int.Parse(q[1])); break; case "dunyakapa": a.Worlds.Close(); break; case "al": a.cards[int.Parse(q[1])].button.onClick.Invoke(); break; case "yaris": a.PressRace(); break; }
    }
    static void Pilot(RaceManager r) { var p = ApexBrake.Simulation.BotProfile.Master(); p.MistakeChance = 0f; p.HeroChance = .3f; r.playerAutopilotProfile = p; r.SetPlayerAutopilot(true); }
    static void Yuklendi(UnityEngine.SceneManagement.Scene s, UnityEngine.SceneManagement.LoadSceneMode m) { var r = Bul<RaceManager>(); if (r != null) Pilot(r); }
    static bool Hazir(RaceManager r) => r != null && r.Player != null && r.State == RaceState.Racing;

    static IEnumerator Akis()
    {
        UnityEngine.SceneManagement.SceneManager.sceneLoaded += Yuklendi; UnityEngine.SceneManagement.SceneManager.LoadScene("Boot"); yield return null; Basla("a", 40f);
        var l = new (float, string)[] { (5.4f, "araba:1"), (6.4f, "araba:1"), (7.4f, "araba:-1"), (8.0f, "araba:-1"), (9.0f, "gun"), (11.4f, "gunkapa"), (12.0f, "harita"), (14.2f, "haritakapa"), (14.9f, "al:0"), (15.6f, "al:3"), (16.6f, "yaris") };
        foreach (var (t, s) in l) { while (Gecen < t) yield return null; Yap(s); }
        while (!Bitti) yield return null; Bit("a");
        var r = Bul<RaceManager>(); var o = Bul<RaceSession>(); float t0;
        for (int dene = 0; dene < 8; dene++)
        {
            Time.timeScale = 3f; while (r.State != RaceState.Racing && r.State != RaceState.Countdown) yield return null;
            while (r.State == RaceState.Countdown || (Hazir(r) && r.Player.Distance < r.track.Path.TotalLength - 170f)) yield return null;
            Debug.Log($"[Video] deneme {dene}: sıra {r.Player.Rank}, {r.State}, {r.Player.Distance:0} m");
            if (Hazir(r) && !r.Player.IsOut && r.Player.Rank == 1) { Basla("b", 21f); while (o.Result == null && !Bitti) yield return null; if (o.Result != null && o.Result.Value.Rank == 1 && !r.Player.IsOut) break; }
            Time.captureFramerate = 0; Time.timeScale = 1f; Bul<RewardPanel>()?.Retry(); for (int i = 0; i < 40; i++) yield return null; while (Bul<RaceManager>() == null || Bul<RaceManager>().Player == null) yield return null; r = Bul<RaceManager>(); o = Bul<RaceSession>();
        }
        t0 = Gecen; while (Gecen < t0 + 4.2f && !Bitti) yield return null; var p = Bul<RewardPanel>(); if (p != null) p.Next();
        t0 = Gecen; while (Gecen < t0 + 4f && !Bitti) yield return null; var y = Bul<NewWorldPanel>(); if (y != null) y.Go(); while (!Bitti) yield return null; Bit("b");
    }
    static readonly int[] Bolumler = { 6, 4, 8, 10, 5, 9, 3, 10, 7, 8, 5, 6, 9, 7, 8, 10, 9 };
    /// secim: "dünya:bölüm:başlangıç metresi,…" ; dünya başına bir çekim (d<dünya>)
    static IEnumerator Dunyalar(string secim, float sn)
    {
        foreach (var s in secim.Split(','))
        {
            var q = Array.ConvertAll(s.Split(':'), int.Parse); int w = q[0];
            var o = Bul<RaceSession>(); var r = Bul<RaceManager>(); Pilot(r); o.world = w; typeof(RaceSession).GetProperty("PlayerCar").SetValue(o, (w - 1) * 5 + (w * 2) % 5); Time.captureFramerate = 0; Time.timeScale = 1f; o.Load(q[1]); yield return null; yield return null; Time.timeScale = 3f;
            while (!Hazir(r) || r.Player.Distance < q[2]) yield return null;
            Basla("d" + w, sn); while (!Bitti) yield return null; Bit("d" + w);
        }
    }
    /// Viraj freni karşılaştırması: rakipsiz, oyuncu frenini betik basar. secim: "ad:dünya:bölüm:başlangıç:bitiş:frenBaş-frenSon[/frenBaş-frenSon…],…"
    static IEnumerator Frenler(string secim)
    {
        foreach (var s in secim.Split(','))
        {
            var q = s.Split(':'); var c = System.Globalization.CultureInfo.InvariantCulture; int w = int.Parse(q[1]); float bas = float.Parse(q[3], c), son = float.Parse(q[4], c);
            var bolge = Array.ConvertAll(q[5].Split('/'), z => Array.ConvertAll(z.Split('-'), x => float.Parse(x, c)));
            var o = Bul<RaceSession>(); var r = Bul<RaceManager>(); r.SetPlayerAutopilot(false); o.world = w; typeof(RaceSession).GetProperty("PlayerCar").SetValue(o, (w - 1) * 5 + (w * 2) % 5); Time.captureFramerate = 0; Time.timeScale = 1f; o.Load(int.Parse(q[2])); yield return null; yield return null;
            foreach (var e in r.Racers) if (!e.IsPlayer) e.Motor.gameObject.SetActive(false);
            var sb = new System.Text.StringBuilder(); bool cekiyor = false; float bitis = -1f;
            while (true)
            {
                if (!Hazir(r) && !cekiyor) { yield return null; continue; }
                float d = r.Player.Distance; bool fren = false; foreach (var z in bolge) fren |= d >= z[0] && d <= z[1]; r.input.ForceBrake = fren;
                if (!cekiyor && d >= bas) { cekiyor = true; Basla(q[0], 12f); }
                if (cekiyor) sb.Append($"{d:0} {r.Player.Lateral:0.0} {r.Player.Telemetry.SpeedKmh:0}k{(fren ? "F" : "")} | ");
                if (cekiyor && bitis < 0f && (d >= son || r.Player.IsOut)) bitis = Gecen + (r.Player.IsOut ? 1.6f : 0f);
                if (cekiyor && (Bitti || (bitis >= 0f && Gecen >= bitis))) break; yield return null;
            }
            r.input.ForceBrake = false; Debug.Log($"[Video] {q[0]} dışarı={r.Player.IsOut}: {sb}"); Yaz("_maxFrames", 0); while (!Bitti) yield return null; Bit(q[0]);
        }
    }
    static string Sur(IEnumerator e)
    {
        // çekim bitince ya da oyun kapanınca otomatik sürücü bağlantısı kalkar: sonraki oturuma taşmasın
        EditorApplication.CallbackFunction f = null; int kare = -1;
        f = () => { if (!EditorApplication.isPlaying) { EditorApplication.update -= f; UnityEngine.SceneManagement.SceneManager.sceneLoaded -= Yuklendi; return; } if (Time.frameCount == kare) return; kare = Time.frameCount; bool v; try { v = e.MoveNext(); } catch (Exception x) { Debug.LogException(x); v = false; } if (!v) { EditorApplication.update -= f; UnityEngine.SceneManagement.SceneManager.sceneLoaded -= Yuklendi; System.IO.File.WriteAllText("Logs/video/hepsi.txt", "ok"); } };
        System.IO.Directory.CreateDirectory("Logs/video"); System.IO.File.Delete("Logs/video/hepsi.txt"); EditorApplication.update += f; return "kuruldu";
    }
    public static string AkisBasla() => Sur(Akis());
    public static string DunyaBasla(int ilk, int son, float sn) { var l = new System.Collections.Generic.List<string>(); for (int w = ilk; w <= son; w++) l.Add($"{w}:{Bolumler[w - 1]}:70"); return Sur(Dunyalar(string.Join(",", l), sn)); }
    public static string FrenBasla(string secim) => Sur(Frenler(secim));
    public static string SecBasla(string secim, float sn) => Sur(Dunyalar(secim, sn));
}
