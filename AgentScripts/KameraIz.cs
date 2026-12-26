using UnityEngine;
using UnityEditor;
using System.Collections;
using ApexBrake.Game;
using ApexBrake.Racing;
using ApexBrake.Simulation;
/// Bir yarışta oyuncu kamerasını 60 kare/sn ile kare kare yazar: Logs/olcum/kamera_<ad>.csv (özet: kamera_ozet.py). Ortalama sürücü sürer.
public static class KameraIz
{
    static string C(float f) => f.ToString("0.0000", System.Globalization.CultureInfo.InvariantCulture);
    static IEnumerator Kos(string ad, int w, int b, int tohum, float sure)
    {
        var s = Object.FindAnyObjectByType<RaceSession>(); var r = Object.FindAnyObjectByType<RaceManager>(); var k = Object.FindAnyObjectByType<ChaseCameraRig>(); var c = k.GetComponent<Camera>();
        foreach (var m in Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (m.GetType().Name == "DunyaYonetici") m.enabled = false;
        foreach (var x in Object.FindObjectsByType<Camera>(FindObjectsSortMode.None)) x.enabled = false;
        AudioListener.volume = 0f; QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; Time.fixedDeltaTime = .02f; Time.captureDeltaTime = 1f / 60f; Time.timeScale = 1f;
        s.Measure(w, b, Economy.FactorsForLevel(s.Balance, Economy.ExpectedLevel(s.Balance, w, b)), Cars.Id(w, 0), 1000 * w + 10 * b + tohum, PlayerModel.Typical());
        yield return null; yield return null; var sb = new System.Text.StringBuilder("t,d,fren,bosal,vites,kmh,fov,geri,yan,yuk,egim,yon,yatma,boy,arabaY,ufukY,hava,kenar\n"); float t = 0;
        while (t < sure)
        {
            if (r.State == RaceState.Countdown) { yield return null; continue; }
            t += Time.deltaTime; var p = r.Player; if (p.IsOut || p.Finished) break; var m = p.Motor; var a = m.transform; var q = c.transform; var e = q.eulerAngles; float N(float x) => x > 180f ? x - 360f : x;
            var y = Quaternion.Euler(0, e.y, 0); var d = Quaternion.Inverse(y) * (q.position - a.position); c.aspect = 9f / 19.5f;
            Vector3 alt = c.WorldToViewportPoint(a.position), ust = c.WorldToViewportPoint(a.position + Vector3.up * 1.2f), uf = c.WorldToViewportPoint(q.position + y * Vector3.forward * 1000f);
            sb.Append($"{C(t)},{C(p.Distance)},{(m.Brake ? 1 : 0)},{(m.Releasing ? 1 : 0)},{(m.Gearbox != null ? m.Gearbox.Gear : 0)},{C(m.Body.linearVelocity.magnitude * 3.6f)},{C(c.fieldOfView)},{C(d.z)},{C(d.x)},{C(d.y)},{C(N(e.x))},{C(e.y)},{C(N(e.z))},{C((ust.y - alt.y) * 100f)},{C(alt.y * 100f)},{C(uf.y * 100f)},{(p.Telemetry.IsAirborne ? 1 : 0)},{p.Telemetry.ShoulderWheels}\n");
            yield return null;
        }
        Time.captureDeltaTime = 0f; System.IO.File.WriteAllText($"Logs/olcum/kamera_{ad}.csv", sb + "bitti\n");
    }
    public static string Basla(string ad, int w, int b, int tohum, float sure)
    {
        System.IO.Directory.CreateDirectory("Logs/olcum"); System.IO.File.Delete($"Logs/olcum/kamera_{ad}.csv"); var e = Kos(ad, w, b, tohum, sure); int kare = -1; EditorApplication.CallbackFunction f = null;
        f = () => { if (!EditorApplication.isPlaying) { EditorApplication.update -= f; return; } if (Time.frameCount == kare) return; kare = Time.frameCount; bool v; try { v = e.MoveNext(); } catch (System.Exception x) { Debug.LogException(x); v = false; } if (!v) EditorApplication.update -= f; };
        EditorApplication.update += f; return "kuruldu";
    }
}
