using UnityEngine;
using UnityEditor;
using System.Collections;
using System.Text;
using ApexBrake.Racing;
/// Kaydırma ölçümü: verilen metrede yana kaydırır; çizgi, yanal konum, kayma açısı, hız, enerji 0,1 sn arayla Logs/olcum/serit.csv
public static class Serit
{
    static IEnumerator Kos(int w, int b, float s, float kay)
    {
        var o = Object.FindAnyObjectByType<RaceSession>(); var r = Object.FindAnyObjectByType<RaceManager>(); r.SetPlayerAutopilot(false); o.world = w; r.raceSeed = 5; o.Load(b); yield return null; yield return null;
        Time.captureDeltaTime = .02f; var sb = new StringBuilder("t,istek,cizgi,yanal,kayma,kmh,yanalG,enerji\n"); float t = -1, son = -1; bool bas = false;
        while (true)
        {
            var p = r.Player; if (r.State == RaceState.Countdown) { yield return null; continue; }
            if (!bas && p.Distance > s) { bas = true; r.input.AddSlide(kay); t = 0; }
            if (bas) { if (t >= son + .1f) { son = t; sb.Append(System.FormattableString.Invariant($"{t:0.0},{r.PlayerLineWant:0.00},{p.Driver.TargetLateral:0.00},{p.Lateral:0.00},{p.Telemetry.SlipAngleDeg:0.0},{p.Telemetry.SpeedKmh:0},{p.Telemetry.LateralAccel / 9.81f:0.00},{p.Motor.Energy / 1000f:0}\n")); } t += Time.deltaTime; }
            if (p.IsOut || p.Finished || t > 2.6f) { sb.Append(p.OutReason + "\n"); break; }
            yield return null;
        }
        Time.captureDeltaTime = 0; System.IO.File.WriteAllText("Logs/olcum/serit.csv", sb.ToString());
    }
    public static string Basla(int w, int b, float s, float kay, float kp, float kd, float kr)
    {
        foreach (var d in Object.FindObjectsByType<LineDriver>()) { d.followStiffness = kp; d.followDamping = kd; d.previewTime = kr; }
        System.IO.File.Delete("Logs/olcum/serit.csv"); var e = Kos(w, b, s, kay); int kare = -1; EditorApplication.CallbackFunction f = null;
        f = () => { if (!EditorApplication.isPlaying) { EditorApplication.update -= f; return; } if (Time.frameCount == kare) return; kare = Time.frameCount; bool v; try { v = e.MoveNext(); } catch (System.Exception x) { Debug.LogException(x); v = false; } if (!v) EditorApplication.update -= f; };
        EditorApplication.update += f; return "kuruldu";
    }
}
