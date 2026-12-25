using UnityEngine;
using UnityEditor;
using System.Linq;
public static class Oyun
{
    public static string Ac(int genis, int yuk)
    {
        Application.runInBackground = true;
        UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/_Game/Scenes/Race.unity");
        PlayModeWindow.SetCustomRenderingResolution((uint)genis, (uint)yuk, "dikey");
        EditorApplication.EnterPlaymode(); return "basliyor";
    }
    static ApexBrake.Racing.RaceManager R => Object.FindAnyObjectByType<ApexBrake.Racing.RaceManager>();
    public static string Durum()
    {
        var r = R; if (r == null || r.Player == null) return "yok " + EditorApplication.isPlaying;
        var y = Object.FindAnyObjectByType<ApexBrake.Dunya.DunyaYonetici>(); var p = r.Player;
        return $"{r.State} t={r.ElapsedTime:0.0} s={p.Distance:0} v={p.Motor.Body.linearVelocity.magnitude * 3.6f:0} sira={p.Rank} fren={p.Motor.Brake} sahne={(y != null && y.Sahne != null ? y.Sahne.NesneSayisi + " nesne " + y.KurulumMs + " ms" : "yok")} kare={1f / Time.smoothDeltaTime:0} fps out={p.IsOut}";
    }
    public static string Otopilot(int bolum) { Application.runInBackground = true; var r = R; r.SetPlayerAutopilot(true); if (bolum > 0) Object.FindAnyObjectByType<ApexBrake.Racing.RaceSession>().Load(bolum); return Durum(); }
    public static string Resim(string ad) { System.IO.Directory.CreateDirectory("Logs/oyun"); ScreenCapture.CaptureScreenshot("Logs/oyun/" + ad + ".png"); return Durum(); }
    // yer: "g0.5,g2" geri sayımda sn; "300" pistte metre; "f" ilk frende
    public static string Cekim(int dunya, int bolum, string yer, string ad, float hiz)
    {
        System.IO.Directory.CreateDirectory("Logs/oyun"); foreach (var e in System.IO.Directory.GetFiles("Logs/oyun", ad + "_*.png")) System.IO.File.Delete(e); Object.FindAnyObjectByType<ApexBrake.Racing.RaceSession>().world = dunya; Otopilot(bolum); Time.timeScale = hiz;
        var l = new System.Collections.Generic.List<string>(yer.Split(',')); int n = 0; bool cekiyor = false;
        EditorApplication.CallbackFunction f = null;
        f = () =>
        {
            if (!EditorApplication.isPlaying || l.Count == 0) { EditorApplication.update -= f; if (EditorApplication.isPlaying) Time.timeScale = 1f; return; }
            var r = R; if (r == null || r.Player == null || cekiyor) return;
            for (int i = 0; i < l.Count; i++)
            {
                string q = l[i]; var t = r.Player.Telemetry; bool simdi;
                if (q[0] == 'g') simdi = r.State == ApexBrake.Racing.RaceState.Countdown && 3f - r.CountdownRemaining >= float.Parse(q.Substring(1), System.Globalization.CultureInfo.InvariantCulture);
                else if (q[0] == 'f') simdi = r.State == ApexBrake.Racing.RaceState.Racing && r.Player.Motor.Brake && r.Player.Distance > float.Parse(q.Substring(1));
                else if (q[0] == 'd') simdi = r.Player.Motor.Drifting && r.Player.Distance > float.Parse(q.Substring(1));
                else simdi = r.State == ApexBrake.Racing.RaceState.Racing && r.Player.Distance >= float.Parse(q);
                if (!simdi) continue;
                ScreenCapture.CaptureScreenshot($"Logs/oyun/{ad}_{n++}_{q}.png"); l.RemoveAt(i); break;
            }
        };
        EditorApplication.update += f; return "kuruldu";
    }
    public static string Cik() { EditorApplication.ExitPlaymode(); return "ok"; }
    /// Açık sahneyi bırakır: sahne dosyası git ile geri alınırken Unity "dışarıda değişti" diye sormasın.
    public static string Bosalt() { UnityEditor.SceneManagement.EditorSceneManager.NewScene(UnityEditor.SceneManagement.NewSceneSetup.EmptyScene); return "ok"; }

    // ---- menü çekimi: diske dokunmayan kayıtla ----
    sealed class Bellek : ApexBrake.Game.ISaveStorage
    {
        public readonly System.Collections.Generic.Dictionary<string, string> F = new System.Collections.Generic.Dictionary<string, string>();
        public bool Exists(string n) => F.ContainsKey(n); public string Read(string n) => F[n]; public void Write(string n, string t) => F[n] = t; public void Replace(string a, string b) { F[b] = F[a]; F.Remove(a); } public void Delete(string n) => F.Remove(n);
    }
    public static string Menu(string sahne, int genis, int yuk)
    {
        Application.runInBackground = true; UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/_Game/Scenes/" + sahne + ".unity"); PlayModeWindow.SetCustomRenderingResolution((uint)genis, (uint)yuk, "dikey" + genis + "x" + yuk); EditorApplication.EnterPlaymode(); return "basliyor";
    }
    /// <summary>dunya, bölüm (açık olan), para, yükseltmeler; sonra ana sahne.</summary>
    public static string Kayit(int dunya, int bolum, int para, int a, int b, int c, int d, bool egitim, string dil)
    {
        Application.runInBackground = true; var st = new ApexBrake.Game.GameState { Money = para, Language = dil, TutorialDone = !egitim };
        for (int w = 1; w <= dunya; w++) { var p = st.Worlds[w - 1]; int n = w < dunya ? 10 : bolum - 1; for (int k = 0; k < n; k++) p.BestRank[k] = 1; p.UnlockedLevel = w < dunya ? 10 : bolum; p.Completed = w < dunya; }
        for (int k = 0; k < bolum - 1 && k < 10; k++) { st.Worlds[dunya - 1].Stars[k] = k % 3 == 0 ? 7 : k % 3 == 1 ? 3 : 5; st.Worlds[dunya - 1].BestTime[k] = 41200 + k * 700; } st.World = dunya; st.UpgradeLevels = new[] { a, b, c, d }; var m = new Bellek(); ApexBrake.Game.SaveCodec.Save(m, st);
        typeof(ApexBrake.UI.GameSession).GetMethod("InitForTests", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static).Invoke(null, new object[] { m });
        ApexBrake.UI.SceneFlow.ToMain(); return "kayit";
    }
    /// <summary>Açılış sahnesini oynatır ve ilk saniyelerini çeker (kayıt diske yazılmaz).</summary>
    public static string Acilis(string ad)
    {
        Kayit(1, 7, 2450, 6, 5, 4, 3, false, "tr"); UnityEngine.SceneManagement.SceneManager.LoadScene("Boot"); return Tur("b@0.5,b@0.5,b@0.5,b@0.5", ad);
    }
    static ApexBrake.UI.MainScreen Ana => Object.FindAnyObjectByType<ApexBrake.UI.MainScreen>();
    public static string Yap(string ne)
    {
        var a = Ana; var q = ne.Split(':');
        switch (q[0])
        {
            case "harita": a.OpenMap(); break; case "haritakapa": a.Map.Close(); break; case "dunyalar": a.OpenWorlds(); break; case "sec": a.Worlds.Sec(int.Parse(q[1])); break; case "dunyakapa": a.Worlds.Close(); break; case "ac": a.Worlds.OpenLevels(); break;
            case "ayarlar": a.OpenSettings(); break; case "ayarkapa": a.Settings.Close(); break; case "bolum": a.Select(int.Parse(q[1])); break; case "al": a.cards[int.Parse(q[1])].button.onClick.Invoke(); break; case "yaris": a.PressRace(); break;
            case "araba": a.StepCar(int.Parse(q[1])); break; case "gun": a.OpenDaily(); break; case "gunkapa": a.DailyPage.Close(); break; case "gunyaris": a.DailyPage.Race(); break; case "tekrar": Object.FindAnyObjectByType<ApexBrake.UI.RewardPanel>().Retry(); break;
            case "dil": ApexBrake.UI.GameSession.Instance.SetLanguage(q[1]); break;
            case "duraklat": Object.FindAnyObjectByType<ApexBrake.UI.PausePanel>().Pause(); break; case "devam": Object.FindAnyObjectByType<ApexBrake.UI.PausePanel>().Resume(); break;
            case "bitir": { var o = Object.FindAnyObjectByType<ApexBrake.UI.RewardPanel>(); typeof(ApexBrake.UI.RewardPanel).GetMethod("OnCompleted", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).Invoke(o, new object[] { new ApexBrake.Game.RaceResult(int.Parse(q[1]), q[1] == "0", 1.0, 48.3f) }); break; }
            case "dunya": ApexBrake.UI.GameSession.Instance.SelectedWorld = int.Parse(q[1]); a.Select(int.Parse(q[2])); break;
            case "hiz": Time.timeScale = float.Parse(q[1], System.Globalization.CultureInfo.InvariantCulture); break;
            case "fren": { var i = Object.FindAnyObjectByType<ApexBrake.Racing.RaceSession>().race.input; Debug.Log("girdi " + i); break; }
            case "surucu": Object.FindAnyObjectByType<ApexBrake.Racing.RaceManager>().SetPlayerAutopilot(true); break;
            case "sonraki": Object.FindAnyObjectByType<ApexBrake.UI.RewardPanel>().Next(); break;
        }
        return "ok " + ne;
    }
    /// <summary>"iş@saniye,iş@saniye": işi yapar, o kadar bekler, resmini çeker (Logs/menu/ad_n.png).</summary>
    public static string Tur(string isler, string ad)
    {
        System.IO.Directory.CreateDirectory("Logs/menu"); foreach (var e in System.IO.Directory.GetFiles("Logs/menu", ad + "_*.png")) System.IO.File.Delete(e);
        var l = isler.Split(','); int n = 0; double son = -1; bool cekildi = false; EditorApplication.CallbackFunction f = null;
        f = () =>
        {
            if (!EditorApplication.isPlaying) { EditorApplication.update -= f; return; }
            double t = EditorApplication.timeSinceStartup;
            if (son < 0) { if (n >= l.Length) { EditorApplication.update -= f; System.IO.File.WriteAllText("Logs/menu/" + ad + "_bitti.txt", "ok"); return; } var p = l[n].Split('@'); if (p[0] != "-") try { Yap(p[0]); } catch (System.Exception e) { Debug.LogException(e); } son = t + double.Parse(p[1], System.Globalization.CultureInfo.InvariantCulture); cekildi = false; return; }
            if (!cekildi && t >= son) { ScreenCapture.CaptureScreenshot($"Logs/menu/{ad}_{n}.png"); cekildi = true; son = t + .35; return; }
            if (cekildi && t >= son) { n++; son = -1; }
        };
        if (System.IO.File.Exists("Logs/menu/" + ad + "_bitti.txt")) System.IO.File.Delete("Logs/menu/" + ad + "_bitti.txt"); EditorApplication.update += f; return "kuruldu";
    }
}
