using UnityEngine;
using UnityEditor;
using ApexBrake.Racing;
/// Taslak: aynı yarış anında farklı kamera ayarlarıyla kare çeker (oyunun ayarı değişmez). kip: simdi | alcak | alcak2 | orta | yuksek
public static class Kamera
{
    public static string Ayar(string kip)
    {
        var k = Object.FindAnyObjectByType<ChaseCameraRig>(); if (k == null) return "yok";
        if (kip == "simdi") { k.slowOffset = new Vector3(0, 2.5f, -7.1f); k.fastOffset = new Vector3(0, 2.5f, -8.5f); k.fovSlow = 58; k.fovFast = 74; k.lookHeight = 1.75f; k.lookAhead = 8; k.minRoadClearance = 1.4f; k.fastSpeed = 40; }
        if (kip == "alcak") { k.slowOffset = new Vector3(0, 1.9f, -5.6f); k.fastOffset = new Vector3(0, 1.45f, -5.0f); k.fovSlow = 62; k.fovFast = 88; k.lookHeight = 1.05f; k.lookAhead = 9; k.minRoadClearance = .9f; k.fastSpeed = 32; }
        if (kip == "yuksek") { k.slowOffset = new Vector3(0, 9.5f, -9.5f); k.fastOffset = new Vector3(0, 10.5f, -10.5f); k.fovSlow = 58; k.fovFast = 66; k.lookHeight = 0f; k.lookAhead = 9; k.minRoadClearance = 1.4f; k.fastSpeed = 40; }
        if (kip == "alcak2") { k.slowOffset = new Vector3(0, 1.9f, -6.6f); k.fastOffset = new Vector3(0, 1.6f, -6.3f); k.fovSlow = 62; k.fovFast = 88; k.lookHeight = 1.0f; k.lookAhead = 10; k.minRoadClearance = 1f; k.fastSpeed = 32; }
        if (kip == "orta") { k.slowOffset = new Vector3(0, 4.6f, -7.4f); k.fastOffset = new Vector3(0, 4.6f, -7.0f); k.fovSlow = 62; k.fovFast = 80; k.lookHeight = 0.2f; k.lookAhead = 10; k.minRoadClearance = 1.4f; k.fastSpeed = 34; }
        return "ok " + kip;
    }
}
