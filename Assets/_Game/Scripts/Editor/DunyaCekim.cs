using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using ApexBrake.Dunya;
using ApexBrake.Game;
using ApexBrake.Track;

namespace ApexBrake.Editor
{
    /// <summary>
    /// Bölümlerin görünüşünü oyunu oynatmadan PNG olarak çeker (Play modu gerekmez, komut satırından çalışır):
    /// Unity -batchmode -projectPath . -executeMethod ApexBrake.Editor.DunyaCekim.Cek -dunya 1 -bolum 1 -yer 45,200,500 -cikti Logs/cekim
    /// </summary>
    public static class DunyaCekim
    {
        static string Arg(string ad, string yok)
        {
            var a = System.Environment.GetCommandLineArgs();
            int i = System.Array.IndexOf(a, ad);
            return i >= 0 && i + 1 < a.Length ? a[i + 1] : yok;
        }

        public static void Cek()
        {
            int kod = 0;
            try
            {
                foreach (var w in Arg("-dunya", "1").Split(','))
                    foreach (var b in Arg("-bolum", "1").Split(','))
                        Bolum(int.Parse(w), int.Parse(b), Arg("-yer", "45,200,500,800").Split(',').Select(float.Parse).ToArray(), Arg("-cikti", "Logs/cekim"), int.Parse(Arg("-gen", "720")), int.Parse(Arg("-yuk", "1280")));
            }
            catch (System.Exception e) { Debug.LogException(e); kod = 1; }
            if (Application.isBatchMode) EditorApplication.Exit(kod);
        }

        public static void Bolum(int dunya, int bolum, float[] yerler, string klasor, int gen, int yuk)
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var t0 = System.Diagnostics.Stopwatch.StartNew();
            var lib = AssetDatabase.LoadAssetAtPath<PieceLibrary>(AssetDatabase.GUIDToAssetPath(AssetDatabase.FindAssets("t:PieceLibrary").First()));
            var tb = new GameObject("Track").AddComponent<TrackBuilder>();
            var parca = LevelCatalog.Get(dunya, bolum).Pieces;
            tb.BuildFromIds(parca, lib);
            foreach (var r in tb.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            var paket = DunyaPaketi.Yukle(dunya);
            var s = DunyaSahnesi.Kur(tb.transform, paket, bolum, tb.Path, parca);
            Debug.Log($"[DunyaCekim] {paket.Ad} {bolum}: {s.NesneSayisi} nesne, kurulum {t0.ElapsedMilliseconds} ms");

            var isik = new GameObject("Gunes").AddComponent<Light>();
            isik.type = LightType.Directional; isik.shadows = LightShadows.Soft; isik.intensity = 1f; isik.gameObject.AddComponent<UniversalAdditionalLightData>();
            isik.transform.rotation = Quaternion.LookRotation(-s.Bolum.Gunes);
            var kam = new GameObject("Kamera").AddComponent<Camera>(); kam.nearClipPlane = .3f;
            var kd = kam.gameObject.AddComponent<UniversalAdditionalCameraData>(); kd.renderPostProcessing = false; kd.antialiasing = AntialiasingMode.None;
            s.KamerayaBagla(kam);
            var rt = new RenderTexture(new RenderTextureDescriptor(gen, yuk, RenderTextureFormat.ARGB32, 24) { sRGB = true, msaaSamples = 4 });
            kam.targetTexture = rt; var tx = new Texture2D(gen, yuk, TextureFormat.RGB24, false);
            Directory.CreateDirectory(klasor);
            foreach (float d in yerler)
            {
                Vector3 a = s.Zemin.Nokta(Mathf.Max(d - 7.6f, 0f), 0f) + Vector3.up * 2.95f, h = s.Zemin.Nokta(d + 9f, 0f) + Vector3.up * 2.0f;
                kam.transform.SetPositionAndRotation(a, Quaternion.LookRotation(h - a)); kam.fieldOfView = 62f;
                s.Canlandir(3f, 0f);
                kam.Render(); kam.Render();
                RenderTexture.active = rt; tx.ReadPixels(new Rect(0, 0, gen, yuk), 0, 0); tx.Apply(); RenderTexture.active = null;
                File.WriteAllBytes(Path.Combine(klasor, $"{paket.Anahtar}_{bolum}_{d:0000}.png"), tx.EncodeToPNG());
            }
            kam.targetTexture = null; Object.DestroyImmediate(rt); Object.DestroyImmediate(tx);
            s.Temizle(); Object.DestroyImmediate(s.gameObject); paket.Dispose();
        }
    }
}
