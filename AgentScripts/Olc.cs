using UnityEngine;
using UnityEditor;
using System.Collections;
using ApexBrake.Racing;
/// Oynanış ölçümü: oyuncu hiç frene basmazsa / ortalama / iyi sürerse yarış nasıl geçer. "dünya:bölüm:kip" listesi; satırlar Logs/olcum/ad.csv
public static class Olc
{
    static string C(float f) => f.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture);
    static IEnumerator Kos(string isler, string yol)
    {
        var s = Object.FindAnyObjectByType<RaceSession>(); var r = Object.FindAnyObjectByType<RaceManager>();
        foreach (var m in Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include, FindObjectsSortMode.None)) if (m.GetType().Name == "DunyaYonetici") m.enabled = false;
        foreach (var c in Object.FindObjectsByType<Camera>(FindObjectsSortMode.None)) c.enabled = false;
        AudioListener.volume = 0f; QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; Time.fixedDeltaTime = .02f; Time.captureDeltaTime = .02f; Time.timeScale = 1f;
        foreach (var iss in isler.Split(','))
        {
            var q = iss.Split(':'); int w = int.Parse(q[0]), b = int.Parse(q[1]), tohum = q.Length > 3 ? int.Parse(q[3]) : 1; s.world = w; r.raceSeed = 1000 * w + 10 * b + tohum;
            if (q[2] == "yok") { r.SetPlayerAutopilot(false); s.Load(b); } else { r.playerAutopilotProfile = q[2] == "iyi" ? PlayerModel.Good() : PlayerModel.Typical(); r.SetPlayerAutopilot(true); s.RunMeasured(b, s.PlayerPower, r.raceSeed, r.playerAutopilotProfile); }
            yield return null; yield return null;
            int fren = 0, sollama = 0, onceki = 5, gecis = 0; bool f0 = false; float frenT = 0, kayT = 0, havaT = 0, vmax = 0, vt = 0, t = 0, sonFren = 0, enUzun = 0, roll = 0, pitch = 0, latG = 0, yakin = 0; float ruzgar = 0;
            while (t < 130f)
            {
                var p = r.Player; if (p == null) { yield return null; continue; }
                if (r.State == RaceState.Countdown) { yield return null; continue; }
                if (p.IsOut || p.Finished) break; t += Time.deltaTime;
                bool f = p.Motor.Brake; if (f && !f0) { fren++; enUzun = Mathf.Max(enUzun, t - sonFren); } if (f) { frenT += Time.deltaTime; sonFren = t; } f0 = f;
                var tel = p.Telemetry; vmax = Mathf.Max(vmax, tel.SpeedKmh); vt += tel.SpeedKmh * Time.deltaTime; if (tel.IsSliding) kayT += Time.deltaTime; if (tel.IsAirborne) havaT += Time.deltaTime;
                if (!tel.IsAirborne) { roll = Mathf.Max(roll, Mathf.Abs(tel.RollDeg)); pitch = Mathf.Max(pitch, Mathf.Abs(tel.PitchDeg)); } latG = Mathf.Max(latG, Mathf.Abs(tel.LateralAccel) / 9.81f);
                if (p.Rank != onceki) { if (p.Rank < onceki) sollama++; else gecis++; onceki = p.Rank; }
                foreach (var e in r.Racers) if (!e.IsPlayer && Mathf.Abs(e.Distance - p.Distance) < 8f) { yakin += Time.deltaTime; break; }
                yield return null;
            }
            var o = r.Player; enUzun = Mathf.Max(enUzun, t - sonFren); float L = r.track.Path.TotalLength;
            System.IO.File.AppendAllText(yol, $"{w},{b},{q[2]},{tohum},{o.Rank},{(o.IsOut ? o.OutReason.ToString() : "bitti")},{o.Distance:0},{L:0},{C(t)},{fren},{C(frenT)},{C(enUzun)},{sollama},{gecis},{C(kayT)},{C(havaT)},{C(vmax)},{C(vt / Mathf.Max(t, .01f))},{C(roll)},{C(pitch)},{C(latG)},{C(yakin)}\n");
        }
        Time.captureDeltaTime = 0f; System.IO.File.AppendAllText(yol, "bitti\n");
    }
    public static string Basla(string isler, string ad)
    {
        System.IO.Directory.CreateDirectory("Logs/olcum"); string yol = "Logs/olcum/" + ad + ".csv"; System.IO.File.WriteAllText(yol, "dunya,bolum,kip,tohum,sira,son,mesafe,pist,sure,fren,frenSn,enUzunFrensiz,sollama,gecilme,kaymaSn,havaSn,vmax,vort,yatma,yunus,yanalG,yakinSn\n");
        var e = Kos(isler, yol); int kare = -1; EditorApplication.CallbackFunction f = null;
        f = () => { if (!EditorApplication.isPlaying) { EditorApplication.update -= f; return; } if (Time.frameCount == kare) return; kare = Time.frameCount; bool v; try { v = e.MoveNext(); } catch (System.Exception x) { Debug.LogException(x); System.IO.File.AppendAllText(yol, "bitti hata " + x.Message + "\n"); v = false; } if (!v) EditorApplication.update -= f; };
        EditorApplication.update += f; return "kuruldu";
    }
}
