using UnityEngine;
using UnityEditor;
using System.Collections;
using ApexBrake.Game;
using ApexBrake.Racing;
using ApexBrake.Simulation;
/// Bir yarışın verilen aralığında bütün arabaların izi (0,1 sn arayla): Logs/olcum/iz.csv
public static class Iz
{
    static string C(float f) => f.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture);
    static IEnumerator Kos(int w, int b, int tohum, float bas, float son)
    {
        var s = Object.FindAnyObjectByType<RaceSession>(); var r = Object.FindAnyObjectByType<RaceManager>(); string yol = "Logs/olcum/iz.csv";
        foreach (var m in Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (m.GetType().Name == "DunyaYonetici") m.enabled = false;
        foreach (var c in Object.FindObjectsByType<Camera>(FindObjectsSortMode.None)) c.enabled = false;
        AudioListener.volume = 0f; QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; Time.fixedDeltaTime = .02f; Time.captureDeltaTime = .02f; Time.timeScale = 1f;
        s.Measure(w, b, Economy.FactorsForLevel(s.Balance, Economy.ExpectedLevel(s.Balance, w, b)), Cars.Id(w, 0), 1000 * w + 10 * b + tohum, PlayerModel.Typical());
        yield return null; yield return null; var sb = new System.Text.StringBuilder(); int kare = 0; float t = 0;
        for (int i = 0; i < r.track.Layout.PieceCount; i++) { var x = r.track.Layout.SpanAt(i); if (x.End > bas && x.Start < son) sb.Append($"# {x.Def.Kind} {x.Start:0}-{x.End:0}\n"); }
        sb.Append("t,ad,d,lat,hedef,kmh,sapma,havada,fren,kayma,dis\n"); System.Action<int, OutReason> cik = (i, n) => sb.Append($"# {C(t)} {r.Racers[i].Name} DIŞI {n} {r.Racers[i].Distance:0}\n"); r.RacerOut += cik;
        while (t < 90f)
        {
            if (r.State == RaceState.Countdown) { yield return null; continue; }
            t += Time.deltaTime; bool var = false;
            if (kare++ % 5 == 0) foreach (var e in r.Racers) { if (e.Distance < bas || e.Distance > son || e.IsOut) continue; var = true; var f = r.track.Path.ForwardAt(e.Distance); var h = e.Motor.transform.forward; h.y = 0; f.y = 0; sb.Append($"{C(t)},{e.Name},{C(e.Distance)},{C(e.Lateral)},{C(e.Driver.TargetLateral)},{C(e.Motor.Body.linearVelocity.magnitude * 3.6f)},{C(Vector3.SignedAngle(f, h, Vector3.up))},{(e.Telemetry.IsAirborne ? 1 : 0)},{(e.Motor.Brake ? 1 : 0)},{C(e.Telemetry.SlipAngleDeg)},{(e.IsOut ? 1 : 0)}\n"); }
            bool gecti = true; foreach (var e in r.Racers) if (!e.IsOut && e.Distance < son) gecti = false; if (gecti) break; yield return null;
        }
        r.RacerOut -= cik; Time.captureDeltaTime = 0f; System.IO.File.WriteAllText(yol, sb + "bitti\n");
    }
    public static string Basla(int w, int b, int tohum, float bas, float son)
    {
        System.IO.Directory.CreateDirectory("Logs/olcum"); System.IO.File.Delete("Logs/olcum/iz.csv"); var e = Kos(w, b, tohum, bas, son); int kare = -1; EditorApplication.CallbackFunction f = null;
        f = () => { if (!EditorApplication.isPlaying) { EditorApplication.update -= f; return; } if (Time.frameCount == kare) return; kare = Time.frameCount; bool v; try { v = e.MoveNext(); } catch (System.Exception x) { Debug.LogException(x); v = false; } if (!v) EditorApplication.update -= f; };
        EditorApplication.update += f; return "kuruldu";
    }
}
