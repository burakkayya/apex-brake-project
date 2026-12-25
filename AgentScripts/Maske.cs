using UnityEngine;
using UnityEditor;
using System.Collections;
using System.Collections.Generic;
using ApexBrake.Racing;
/// Taslak görsel için: yarışı bir metrede dondurur, aynı kareyi parça parça çeker (tam, oyuncusuz, nesnesiz) ki maskeler çıksın.
public static class Maske
{
    static IEnumerator Kos(int w, int b, float s, string ad)
    {
        var o = Object.FindAnyObjectByType<RaceSession>(); var r = Object.FindAnyObjectByType<RaceManager>(); System.IO.Directory.CreateDirectory("Logs/maske");
        o.world = w; r.SetPlayerAutopilot(true); Time.timeScale = 3f; o.Load(b); yield return null; yield return null;
        while (r.State != RaceState.Racing || r.Player.Distance < s - 25f) yield return null; Time.timeScale = 1f; while (r.Player.Distance < s) yield return null; Time.timeScale = 0f;
        var cv = new List<Canvas>(); foreach (var c in Object.FindObjectsByType<Canvas>(FindObjectsSortMode.None)) if (c.enabled) { cv.Add(c); c.enabled = false; }
        for (int i = 0; i < 4; i++) yield return null; ScreenCapture.CaptureScreenshot($"Logs/maske/{ad}_tam.png"); for (int i = 0; i < 5; i++) yield return null;
        var kapali = new List<Renderer>(); foreach (var e in r.Player.Motor.GetComponentsInChildren<Renderer>()) if (e.enabled) { e.enabled = false; kapali.Add(e); }
        for (int i = 0; i < 4; i++) yield return null; ScreenCapture.CaptureScreenshot($"Logs/maske/{ad}_oyuncusuz.png"); for (int i = 0; i < 5; i++) yield return null;
        var gizli = new List<Renderer>(); foreach (var e in Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None)) { string n = (e.name + "/" + (e.transform.parent != null ? e.transform.parent.name : "")).ToLowerInvariant(); if (e.enabled && !(n.Contains("yol") || n.Contains("zemin") || n.Contains("arazi"))) { e.enabled = false; gizli.Add(e); } }
        for (int i = 0; i < 4; i++) yield return null; ScreenCapture.CaptureScreenshot($"Logs/maske/{ad}_zemin.png"); for (int i = 0; i < 5; i++) yield return null;
        var c0 = Camera.main; System.IO.File.WriteAllText($"Logs/maske/{ad}.txt", $"{c0.transform.position.y - r.Player.Motor.transform.position.y} {c0.fieldOfView} {c0.transform.eulerAngles.x} {r.Player.Telemetry.SpeedKmh} gizli {gizli.Count}\n");
        foreach (var e in kapali) if (e != null) e.enabled = true; foreach (var e in gizli) if (e != null) e.enabled = true; foreach (var c in cv) c.enabled = true; Time.timeScale = 1f; System.IO.File.WriteAllText($"Logs/maske/{ad}_bitti.txt", "ok");
    }
    public static string Basla(int w, int b, float s, string ad)
    {
        System.IO.File.Delete($"Logs/maske/{ad}_bitti.txt"); var e = Kos(w, b, s, ad); int kare = -1; EditorApplication.CallbackFunction f = null;
        f = () => { if (!EditorApplication.isPlaying) { EditorApplication.update -= f; return; } if (Time.frameCount == kare) return; kare = Time.frameCount; bool v; try { v = e.MoveNext(); } catch (System.Exception x) { Debug.LogException(x); Time.timeScale = 1f; v = false; } if (!v) EditorApplication.update -= f; };
        EditorApplication.update += f; return "kuruldu";
    }
}
