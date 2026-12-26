using UnityEngine;
using UnityEditor;
using Unity.Profiling;
using System.Linq;
using ApexBrake.Racing;
/// Yarış sürerken kare süresi, çizim ve üçgen sayısı: Logs/olcum/hiz_<ad>.txt (araba gövdeleri açık ve kapalı).
public static class Hiz
{
    public static string Olc(string ad, int kare)
    {
        var yol = "Logs/olcum/hiz_" + ad + ".txt"; System.IO.Directory.CreateDirectory("Logs/olcum"); if (System.IO.File.Exists(yol)) System.IO.File.Delete(yol);
        var a = Object.FindAnyObjectByType<ApexBrake.UI.MainScreen>(); a.PressRace(); int n = 0, asama = 0, son = -1; var ms = new System.Collections.Generic.List<double>(); long uc = 0, ciz = 0; string s = "";
        ProfilerRecorder rt = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count"), rb = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Batches Count"), rg = ProfilerRecorder.StartNew(ProfilerCategory.Render, "CPU Render Thread Frame Time");
        double bas = EditorApplication.timeSinceStartup; EditorApplication.CallbackFunction u = null; bool surer = false; Renderer[] govde = null;
        u = () =>
        {
            if (!EditorApplication.isPlaying || EditorApplication.timeSinceStartup - bas > 60) { Bitir(); return; }
            if (Time.frameCount == son) return; son = Time.frameCount;
            var r = Object.FindAnyObjectByType<RaceManager>(); if (r == null || r.Player == null || r.Player.Motor == null) return;
            if (!surer) { surer = true; r.SetPlayerAutopilot(true); } if (r.State != RaceState.Racing || r.Player.Motor.Body.linearVelocity.magnitude < 14f) return;
            if (++n < 20) return; ms.Add(Time.unscaledDeltaTime * 1000.0); uc += rt.LastValue; ciz += rb.LastValue;
            if (ms.Count < kare) return;
            ms.Sort(); s += $"{(asama == 0 ? "arabalar açık " : "arabalar gizli")} ortanca {ms[ms.Count / 2]:0.0} ms, %95 {ms[(int)(ms.Count * .95)]:0.0} ms, üçgen {uc / ms.Count / 1000}K, çizim {ciz / ms.Count}\n"; ms.Clear(); uc = ciz = 0; n = 0;
            if (asama++ == 1) { Bitir(); return; }
            govde = r.Racers.Where(x => x.Motor != null).SelectMany(x => x.Motor.GetComponentsInChildren<Renderer>()).Where(x => x.enabled).ToArray(); s += "araba çizicisi " + govde.Length + "\n"; foreach (var g in govde) g.forceRenderingOff = true;
            void Bitir() { EditorApplication.update -= u; if (govde != null) foreach (var g in govde) if (g != null) g.forceRenderingOff = false; rt.Dispose(); rb.Dispose(); rg.Dispose(); System.IO.File.WriteAllText(yol, s + "bitti\n"); }
        };
        QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; EditorApplication.update += u; return "kuruldu";
    }
}
