using UnityEngine;
using UnityEditor;
using ApexBrake.Racing;
/// Yarışın kısa anlarını çeker: frene basılı (f), enerji boşalırken (b), viraj içinde (v). Logs/menu/<ad>_an<k>.png + değerler.
public static class Anlar
{
    public static string Durum()
    {
        var r = Object.FindAnyObjectByType<RaceManager>(); var p = r != null ? r.Player : null; var m = p != null ? p.Motor : null;
        return $"oynuyor={EditorApplication.isPlaying} sahne={UnityEngine.SceneManagement.SceneManager.GetActiveScene().name} yaris={(r != null ? r.State.ToString() : "yok")} t={Time.time:0.0} olcek={Time.timeScale} kare={Time.frameCount} " + (m != null ? $"fren={m.Brake} bosalma={m.Releasing} enerji={m.Charge:0.00} hiz={m.Body.linearVelocity.magnitude * 3.6f:0} bitti={p.Finished} cikti={p.IsOut}" : "motor yok");
    }
    public static string Cek(string ad, int adet)
    {
        foreach (var f in System.IO.Directory.GetFiles("Logs/menu", ad + "_an*")) System.IO.File.Delete(f);
        { var a = Object.FindAnyObjectByType<ApexBrake.UI.MainScreen>(); a.PressRace(); }
        int n = 0; float t = 0f, son = -9f, bas = Time.realtimeSinceStartup; char once = '-'; var say = new System.Collections.Generic.Dictionary<char, int> { ['f'] = 0, ['b'] = 0 }; string kayit = "";
        EditorApplication.CallbackFunction u = null; int kare = -1;
        u = () =>
        {
            if (!EditorApplication.isPlaying || Time.realtimeSinceStartup - bas > 45f || (Object.FindAnyObjectByType<RaceManager>() is RaceManager q && q.Player != null && (q.Player.IsOut || q.Player.Finished))) { Bitir(); return; }
            if (Time.frameCount == kare) return; kare = Time.frameCount;
            var r = Object.FindAnyObjectByType<RaceManager>(); if (r == null || r.Player == null || r.Player.Motor == null) return; var m = r.Player.Motor; if (r.Player.Bot == null && !r.Player.IsOut) { r.SetPlayerAutopilot(true); r.Player.Bot.Begin(7u); kayit += $"sürücü {Time.time:0.0} {r.State}\n"; }
            char s = m.Brake ? 'f' : m.Releasing ? 'b' : '-'; if (s != once) { kayit += $"  {Time.time:0.00} {once}->{s} {t:0.00} sn {m.Body.linearVelocity.magnitude * 3.6f:0} km/sa enerji {m.Charge:0.00}\n"; once = s; t = 0f; } else t += Time.deltaTime;
            if (s == '-' || t < (s == 'f' ? .45f : .18f) || say[s] >= adet || Time.time - son < .3f) return;
            say[s]++; son = Time.time; t = -99f; ScreenCapture.CaptureScreenshot($"Logs/menu/{ad}_an{n++}.png"); kayit += $"{n - 1} {s} hiz={m.Body.linearVelocity.magnitude * 3.6f:0} enerji={m.Charge:0.00} guc={m.ReleaseStrength:0.00}\n";
            if (say['f'] >= adet && say['b'] >= adet) Bitir();
            void Bitir() { EditorApplication.update -= u; System.IO.File.WriteAllText($"Logs/menu/{ad}_an.txt", kayit + "bitti\n"); }
        };
        EditorApplication.update += u; return "kuruldu";
    }
    /// Gevşek kenarda sürüş: yarış başladıktan sonra düzlükte araba kenar şeridine alınır, üç kare çekilir.
    public static string Kenar(string ad, float yon)
    {
        foreach (var f in System.IO.Directory.GetFiles("Logs/menu", ad + "_kn*")) System.IO.File.Delete(f);
        Object.FindAnyObjectByType<ApexBrake.UI.MainScreen>().PressRace(); int n = 0; float bas = Time.realtimeSinceStartup, t = 0f; int kare = -1; string k = "";
        EditorApplication.CallbackFunction u = null; u = () =>
        {
            if (!EditorApplication.isPlaying || Time.realtimeSinceStartup - bas > 40f || n >= 3) { EditorApplication.update -= u; System.IO.File.WriteAllText($"Logs/menu/{ad}_kn.txt", k + "bitti\n"); return; }
            if (Time.frameCount == kare) return; kare = Time.frameCount; var r = Object.FindAnyObjectByType<RaceManager>(); if (r == null || r.Player == null || r.Player.Motor == null) return; var p = r.Player;
            if (p.Bot == null && !p.IsOut) { r.SetPlayerAutopilot(true); p.Bot.Begin(7u); } if (r.State != RaceState.Racing || p.Distance < 55f) return;
            float hw = r.track.Path.HalfWidthAt(p.Distance); p.TargetLateralOverride = yon * (hw + .7f); if (Mathf.Abs(p.Lateral) > hw - .5f) t += Time.deltaTime;
            if (t > .15f + .3f * n) { k += $"{n} yan={p.Lateral:0.0} kenar={p.Telemetry.ShoulderWheels} hiz={p.Telemetry.SpeedKmh:0}\n"; ScreenCapture.CaptureScreenshot($"Logs/menu/{ad}_kn{n++}.png"); }
        };
        EditorApplication.update += u; return "kuruldu";
    }
}
