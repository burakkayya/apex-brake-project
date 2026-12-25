using UnityEngine;
/// Bitişten sonra araba ve kamera nerede: yer, yükseklik, yatma.
public static class Bitis
{
    public static string Bak()
    {
        var r = Object.FindAnyObjectByType<ApexBrake.Racing.RaceManager>(); var p = r.Player; var t = p.Motor.transform; var c = Camera.main.transform; float L = r.track.Path.TotalLength; var u = r.track.Path.PointAt(L, 0f);
        bool yer = Physics.Raycast(t.position + Vector3.up * 1f, Vector3.down, out var h, 200f, ~0, QueryTriggerInteraction.Ignore);
        return $"{r.State} bitti {p.Finished} d {p.Distance:0}/{L:0} bitişten {(t.position - u).magnitude:0} m ileri {Vector3.Dot(t.position - u, r.track.Path.ForwardAt(L)):0} yan {p.Lateral:0.0} araba y {t.position.y:0.0} açı {t.eulerAngles} hız {p.Motor.Body.linearVelocity.magnitude:0.0} zemin {(yer ? h.collider.name + " " + h.point.y.ToString("0.0") : "yok")} kam {c.position - t.position} bak {c.forward} zaman {Time.timeScale}";
    }
    /// Beş arabanın yola göre yüksekliği ve hızı; arayüzü gizleyip resim çeker (Logs/menu/<ad>.png).
    public static string Hepsi(string ad)
    {
        var r = Object.FindAnyObjectByType<ApexBrake.Racing.RaceManager>(); float L = r.track.Path.TotalLength; var u = r.track.Path.PointAt(L, 0f); var sb = new System.Text.StringBuilder(); var c = System.Globalization.CultureInfo.InvariantCulture;
        foreach (var e in r.Racers) sb.Append(string.Format(c, "{0}: çizgiden {1:0} m, yola göre {2:0.00} m, hız {3:0.0}; ", e.Name, Vector3.Dot(e.Motor.transform.position - u, r.track.Path.ForwardAt(L)), e.Motor.transform.position.y - u.y, e.Motor.Body.linearVelocity.magnitude));
        foreach (var k in Object.FindObjectsByType<Canvas>()) k.enabled = false; ScreenCapture.CaptureScreenshot("Logs/menu/" + ad + ".png"); return sb.ToString();
    }
}
