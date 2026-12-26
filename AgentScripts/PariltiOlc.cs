using UnityEngine;
using UnityEditor;
using System.Collections.Generic;
using System.Linq;
using ApexBrake.Dunya;
/// Parıltı geçişinin maliyeti: aynı yarışta 40'ar karelik dilimlerle açıp kapatır, kare sürelerinin ortancasını karşılaştırır. Logs/olcum/parilti.txt
public static class PariltiOlc
{
    public static string Basla(int dilim)
    {
        System.IO.File.Delete("Logs/olcum/parilti.txt"); var a = new List<float>(); var k = new List<float>(); int n = 0, kare = -1; QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; EditorApplication.CallbackFunction f = null;
        f = () =>
        {
            if (!EditorApplication.isPlaying) { EditorApplication.update -= f; Parilti.Acik = true; return; }
            if (Time.frameCount == kare) return; kare = Time.frameCount; int d = n / 40; bool acik = d % 2 == 0; Parilti.Acik = acik; if (n % 40 > 5) (acik ? a : k).Add(Time.unscaledDeltaTime * 1000f); n++;
            if (d < dilim) return; EditorApplication.update -= f; Parilti.Acik = true; float O(List<float> x) => x.OrderBy(q => q).ElementAt(x.Count / 2);
            System.IO.File.WriteAllText("Logs/olcum/parilti.txt", $"açık {O(a):0.00} ms, kapalı {O(k):0.00} ms ({a.Count}+{k.Count} kare)\n");
        };
        EditorApplication.update += f; return "kuruldu";
    }
}
