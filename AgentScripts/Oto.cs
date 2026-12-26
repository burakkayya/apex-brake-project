using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using ApexBrake.Dunya;
using ApexBrake.Game;
using ApexBrake.Track;

// Arabaların oyundaki ışık ve gölgelendirici ile resmi (Play modu gerekmez). Paketler diskteki klasörden okunur, içe aktarma beklemez.
// Cek(klasör, "sehir,kar" ya da "sehir:0", "arka,onyan,yan", çıktı.jpg, sütun, sahne dünyası, durum) ; durum: "fren", "dolu", "kir" birleşebilir
public static class Oto
{
    static readonly int G = 520, Y = 330;
    public static string Cek(string klasor, string kimler, string acilar, string cikti, int sutun, int sahne, string durum)
    {
        var t0 = System.Diagnostics.Stopwatch.StartNew(); EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        if (!File.Exists("Assets/_Game/Resources/Golge/Desen.png")) return "desen yok";
        var lib = AssetDatabase.LoadAssetAtPath<PieceLibrary>(AssetDatabase.GUIDToAssetPath(AssetDatabase.FindAssets("t:PieceLibrary").First()));
        var tb = new GameObject("Track").AddComponent<TrackBuilder>(); var parca = LevelCatalog.Get(sahne, 1).Pieces; tb.BuildFromIds(parca, lib); foreach (var r in tb.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
        var zp = DunyaPaketi.Yukle(sahne) ?? null; var s = DunyaSahnesi.Kur(tb.transform, zp, 1, tb.Path, parca);
        var isik = new GameObject("Gunes").AddComponent<Light>(); isik.type = LightType.Directional; isik.shadows = LightShadows.Soft; isik.gameObject.AddComponent<UniversalAdditionalLightData>(); isik.transform.rotation = Quaternion.LookRotation(-s.Bolum.Gunes);
        var kam = new GameObject("Kamera").AddComponent<Camera>(); kam.nearClipPlane = .3f; kam.fieldOfView = 19f; kam.gameObject.AddComponent<UniversalAdditionalCameraData>().renderPostProcessing = false; s.KamerayaBagla(kam);
        var rt = new RenderTexture(new RenderTextureDescriptor(G, Y, RenderTextureFormat.ARGB32, 24) { sRGB = true, msaaSamples = 4 }); kam.targetTexture = rt; var tx = new Texture2D(G, Y, TextureFormat.RGB24, false);
        Vector3 yer = tb.Path.PointAt(12f, 0f), ileri = tb.Path.ForwardAt(12f); ileri.y = 0f; ileri.Normalize(); var sag = new Vector3(ileri.z, 0f, -ileri.x); var A = acilar.Split(','); var kareler = new System.Collections.Generic.List<Color32[]>(); bool ilk = true;
        foreach (var kim in kimler.Split(','))
        {
            var q = kim.Split(':'); using (var p = new DunyaPaketi(q[0], File.ReadAllBytes(Path.Combine(klasor, q[0] + ".bytes")))) for (int i = 0; i < p.Arabalar.Count; i++)
            {
                if (q.Length > 1 && !q.Skip(1).Contains(i.ToString())) continue;
                var kok = new GameObject("Kok").transform; kok.SetPositionAndRotation(yer, Quaternion.LookRotation(ileri)); kok.localScale = Vector3.one * DunyaAraba.Olcek; var a = DunyaAraba.Vitrin(kok, p, i, .5f); a.TekerDondur(.3f);
                a.Goster(durum.Contains("fren") ? 1f : 0f, durum.Contains("dolu") ? .7f : 0f); if (durum.Contains("kir")) foreach (var r in kok.GetComponentsInChildren<Renderer>()) if (r.sharedMaterial.HasProperty("_Kir")) { r.sharedMaterial.SetVector("_Kir", new Vector4(.9f, s.Bolum.Hava == "snow" ? 1f : 0f, 5f, 0f)); r.sharedMaterial.SetVector("_KirRenk", s.Bolum.Hava == "snow" ? new Color(.78f, .84f, .92f) : Color.Lerp(s.Bolum.Toz, new Color(.1f, .075f, .05f), .45f)); }
                foreach (var ac in A)
                {
                    Vector3 h = yer + Vector3.up * .58f, k = ac == "arka" ? yer - ileri * 9.6f + Vector3.up * 2.9f + sag * .9f : ac == "arkayan" ? yer - ileri * 7.6f + sag * 6.4f + Vector3.up * 2.4f : ac == "yan" ? yer + sag * 10.6f + Vector3.up * 1.3f : ac == "on" ? yer + ileri * 10f + Vector3.up * 1.6f + sag * 1.2f : ac == "ust" ? yer - ileri * 5f + Vector3.up * 9f : yer + ileri * 7.4f + sag * 6.4f + Vector3.up * 1.9f;
                    kam.transform.SetPositionAndRotation(k, Quaternion.LookRotation(h - k)); if (ilk) kam.Render(); ilk = false; kam.Render(); RenderTexture.active = rt; tx.ReadPixels(new Rect(0, 0, G, Y), 0, 0); RenderTexture.active = null; kareler.Add(tx.GetPixels32());
                }
                Object.DestroyImmediate(kok.gameObject);
            }
        }
        int sat = (kareler.Count + sutun - 1) / sutun; var bt = new Texture2D(G * sutun, Y * sat, TextureFormat.RGB24, false); for (int k = 0; k < kareler.Count; k++) bt.SetPixels32(k % sutun * G, (sat - 1 - k / sutun) * Y, G, Y, kareler[k]); File.WriteAllBytes(cikti, bt.EncodeToJPG(90));
        kam.targetTexture = null; Object.DestroyImmediate(rt); Object.DestroyImmediate(tx); Object.DestroyImmediate(bt); s.Temizle(); zp.Dispose(); EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); return $"{kareler.Count} kare, {t0.Elapsed.TotalSeconds:0.0} sn";
    }
    // Dünyaların yolu, oyundaki gibi arkadan ve dikey: YolCek("1,3,4", bölüm, "60,v", çıktı.jpg) ; v: ilk virajdan 26 m önce
    public static string YolCek(string dunyalar, int bolum, string yerler, string cikti)
    {
        const int GG = 420, YY = 640; var t0 = System.Diagnostics.Stopwatch.StartNew(); var kareler = new System.Collections.Generic.List<Color32[]>(); int sat = yerler.Split(',').Length;
        foreach (var ds in dunyalar.Split(','))
        {
            int d = int.Parse(ds); EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); var lib = AssetDatabase.LoadAssetAtPath<PieceLibrary>(AssetDatabase.GUIDToAssetPath(AssetDatabase.FindAssets("t:PieceLibrary").First())); var tb = new GameObject("Track").AddComponent<TrackBuilder>(); var parca = LevelCatalog.Get(d, bolum).Pieces; tb.BuildFromIds(parca, lib); foreach (var r in tb.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            var zp = DunyaPaketi.Yukle(d); var s = DunyaSahnesi.Kur(tb.transform, zp, bolum, tb.Path, parca);
            var isik = new GameObject("Gunes").AddComponent<Light>(); isik.type = LightType.Directional; isik.shadows = LightShadows.Soft; isik.gameObject.AddComponent<UniversalAdditionalLightData>(); isik.transform.rotation = Quaternion.LookRotation(-s.Bolum.Gunes);
            var kam = new GameObject("Kamera").AddComponent<Camera>(); kam.nearClipPlane = .3f; kam.fieldOfView = 62f; kam.gameObject.AddComponent<UniversalAdditionalCameraData>().renderPostProcessing = false; s.KamerayaBagla(kam);
            var rt = new RenderTexture(new RenderTextureDescriptor(GG, YY, RenderTextureFormat.ARGB32, 24) { sRGB = true, msaaSamples = 4 }); kam.targetTexture = rt; var tx = new Texture2D(GG, YY, TextureFormat.RGB24, false); bool ilk = true; int no = 0;
            foreach (var ys in yerler.Split(','))
            {
                float m = 60f; if (ys != "v") m = float.Parse(ys, System.Globalization.CultureInfo.InvariantCulture); else { for (float u = 60f; u < tb.Path.TotalLength - 40f; u += 1f) if (Mathf.Abs(tb.Path.CurvatureAt(u)) > .02f) { m = u - 26f; break; } }
                Vector3 yer = tb.Path.PointAt(m, 0f), ileri = tb.Path.ForwardAt(m), sag = tb.Path.RightAt(m); var kok = new GameObject("Kok").transform; kok.SetPositionAndRotation(yer, Quaternion.LookRotation(ileri)); kok.localScale = Vector3.one * DunyaAraba.Olcek;
                var a = DunyaAraba.Vitrin(kok, zp, no++ % 5, s.Bolum.Far); a.TekerDondur(.3f); a.Goster(ys == "v" ? 1f : 0f, .5f); var k = yer - ileri * 6.4f + Vector3.up * 3.1f; kam.transform.SetPositionAndRotation(k, Quaternion.LookRotation(yer + ileri * 7f + Vector3.up * .6f - k));
                if (ilk) kam.Render(); ilk = false; kam.Render(); RenderTexture.active = rt; tx.ReadPixels(new Rect(0, 0, GG, YY), 0, 0); RenderTexture.active = null; kareler.Add(tx.GetPixels32()); Object.DestroyImmediate(kok.gameObject);
            }
            kam.targetTexture = null; Object.DestroyImmediate(rt); Object.DestroyImmediate(tx); s.Temizle(); zp.Dispose();
        }
        int sut = kareler.Count / sat; var bt = new Texture2D(GG * sut, YY * sat, TextureFormat.RGB24, false); for (int k = 0; k < kareler.Count; k++) bt.SetPixels32(k / sat * GG, (sat - 1 - k % sat) * YY, GG, YY, kareler[k]); File.WriteAllBytes(cikti, bt.EncodeToJPG(90)); Object.DestroyImmediate(bt);
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); return $"{kareler.Count} kare, {t0.Elapsed.TotalSeconds:0.0} sn";
    }
    // Grafik atlası: doğrusal, uzaklık değeri bozulmasın
    public static string Yol()
    {
        int n = 0;
        foreach (var y in System.IO.Directory.GetFiles("Assets/_Game/Resources/Yol", "*.png"))
        {
            string p = y.Replace('\\', '/'); AssetDatabase.ImportAsset(p, ImportAssetOptions.ForceUpdate); var ti = (TextureImporter)AssetImporter.GetAtPath(p); n++;
            ti.sRGBTexture = false; ti.mipmapEnabled = true; ti.wrapMode = TextureWrapMode.Repeat; ti.filterMode = FilterMode.Trilinear; ti.anisoLevel = 4; ti.maxTextureSize = 1024; ti.npotScale = TextureImporterNPOTScale.None; ti.textureCompression = TextureImporterCompression.CompressedHQ; ti.alphaSource = TextureImporterAlphaSource.None;
            ti.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = "Android", overridden = true, maxTextureSize = 1024, format = TextureImporterFormat.ASTC_6x6 }); ti.SaveAndReimport();
        }
        return n + " yol";
    }
    public static string Doku()
    {
        const string y = "Assets/_Game/Resources/Golge/Desen.png"; AssetDatabase.ImportAsset(y, ImportAssetOptions.ForceUpdate); var ti = (TextureImporter)AssetImporter.GetAtPath(y);
        ti.sRGBTexture = false; ti.mipmapEnabled = true; ti.wrapMode = TextureWrapMode.Clamp; ti.filterMode = FilterMode.Trilinear; ti.anisoLevel = 4; ti.maxTextureSize = 2048; ti.npotScale = TextureImporterNPOTScale.None; ti.textureCompression = TextureImporterCompression.CompressedHQ; ti.alphaSource = TextureImporterAlphaSource.None;
        ti.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = "Android", overridden = true, maxTextureSize = 2048, format = TextureImporterFormat.EAC_RG }); ti.SaveAndReimport(); return "ok";
    }
}
