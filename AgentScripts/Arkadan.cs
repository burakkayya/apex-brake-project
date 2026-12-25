using System.IO;
using System.Linq;
using ApexBrake.Dunya;
using ApexBrake.Game;
using ApexBrake.Racing;
using ApexBrake.Track;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;
/// Arabaları yarıştaki halleriyle (fizik aracına giydirilmiş) arkadan ve çaprazdan çeker, tekerin çamurluğa göre yerini yazar.
/// Arkadan.Cek(ilkDünya, sonDünya) → Logs/arkadan/<dünya>_<araba>_<görüş>.png ve Logs/arkadan/<ilkDünya>.txt. Play modu gerekmez.
public static class Arkadan
{
    public static string Cek(int ilk, int son)
    {
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); Directory.CreateDirectory("Logs/arkadan");
        var lib = AssetDatabase.LoadAssetAtPath<PieceLibrary>(AssetDatabase.GUIDToAssetPath(AssetDatabase.FindAssets("t:PieceLibrary").First()));
        var tb = new GameObject("Track").AddComponent<TrackBuilder>(); var parca = LevelCatalog.Get(2, 1).Pieces; tb.BuildFromIds(parca, lib);
        foreach (var r in tb.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
        var zp = DunyaPaketi.Yukle(2); var s = DunyaSahnesi.Kur(tb.transform, zp, 1, tb.Path, parca);
        var isik = new GameObject("Gunes").AddComponent<Light>(); isik.type = LightType.Directional; isik.shadows = LightShadows.Soft; isik.gameObject.AddComponent<UniversalAdditionalLightData>(); isik.transform.rotation = Quaternion.LookRotation(-s.Bolum.Gunes);
        var kam = new GameObject("Kamera").AddComponent<Camera>(); kam.nearClipPlane = .3f; kam.fieldOfView = 30f; kam.gameObject.AddComponent<UniversalAdditionalCameraData>().renderPostProcessing = false; s.KamerayaBagla(kam);
        const int G = 400, Y = 260; var rt = new RenderTexture(new RenderTextureDescriptor(G, Y, RenderTextureFormat.ARGB32, 24) { sRGB = true, msaaSamples = 4 }); kam.targetTexture = rt; var tx = new Texture2D(G, Y, TextureFormat.RGB24, false);
        var sb = new System.Text.StringBuilder(); var cfg = ScriptableObject.CreateInstance<VehicleConfig>();
        Vector3 yer = tb.Path.PointAt(12f, 0f), ileri = tb.Path.ForwardAt(12f); ileri.y = 0f; ileri.Normalize(); var sag = new Vector3(ileri.z, 0f, -ileri.x);
        for (int w = ilk; w <= son; w++) using (var p = DunyaPaketi.Yukle(w)) for (int i = 0; i < Cars.PerWorld; i++)
        {
            var m = VehicleBuilder.Create(cfg, Color.red, "Arkadan"); m.transform.SetPositionAndRotation(yer, Quaternion.LookRotation(ileri)); m.gameObject.AddComponent<BodySway>(); foreach (var mb in m.GetComponents<MonoBehaviour>()) mb.GetType().GetMethod("Awake", (System.Reflection.BindingFlags)52)?.Invoke(mb, null); m.GetComponent<Rigidbody>().isKinematic = true;
            var e = new RacerEntry { Motor = m };
            DunyaAraba.Giydir(e, p, i, null); var sw = m.GetComponent<SkinWheels>(); var kok = m.transform;
            for (int k = 0; k < 4; k++)
            {
                var pv = sw.Pivot(k); if (pv == null) { sb.Append($"{p.Anahtar};{i};{k};lastik yok\n"); continue; }
                float dis = 0f, yari = 0f, ust = 0f; foreach (var mf in pv.GetComponentsInChildren<MeshFilter>()) foreach (var v in mf.sharedMesh.vertices) { var q = kok.InverseTransformPoint(mf.transform.TransformPoint(v)); dis = Mathf.Max(dis, Mathf.Abs(q.x)); ust = Mathf.Max(ust, q.y); }
                var c = kok.InverseTransformPoint(pv.position); yari = ust - c.y; float on = 0f, ark = 0f;
                foreach (var mf in kok.GetComponentsInChildren<MeshFilter>()) { var r = mf.GetComponent<Renderer>(); if (r == null || !r.enabled || mf.transform.IsChildOf(pv) || CarSkin.IsTire(mf.name)) continue;
                    // Üçgen kesiti: tekerin hemen önünde ve arkasında çamurluğun dış yüzü (köşe noktası aranmaz, yüzeyin kendisi kesilir).
                    var vs = mf.sharedMesh.vertices; var tr = mf.sharedMesh.triangles; for (int j = 0; j < vs.Length; j++) vs[j] = kok.InverseTransformPoint(mf.transform.TransformPoint(vs[j]));
                    for (int j = 0; j < tr.Length; j += 3) for (int a = 0; a < 3; a++) { var A = vs[tr[j + a]]; var B = vs[tr[j + (a + 1) % 3]]; foreach (float dz in new[] { .5f, -.5f }) { float z = c.z + dz * yari; if ((A.z - z) * (B.z - z) > 0f || Mathf.Abs(A.z - B.z) < 1e-5f) continue; var q = Vector3.Lerp(A, B, (z - A.z) / (B.z - A.z)); if (q.x * c.x <= 0f || q.y < c.y + .75f * yari || q.y > c.y + 1.5f * yari) continue; if (dz > 0f) on = Mathf.Max(on, Mathf.Abs(q.x)); else ark = Mathf.Max(ark, Mathf.Abs(q.x)); } } }
                sb.Append(string.Format(System.Globalization.CultureInfo.InvariantCulture, "{0};{1};{2};{3:0.000};{4:0.000};{5:0.000}\n", p.Anahtar, i, k, dis, on, ark));
            }
            for (int g = 0; g < 2; g++)
            {
                Vector3 hedef = yer + Vector3.up * .75f, a = g == 0 ? yer - ileri * 9.5f + Vector3.up * 2.4f : yer - ileri * 6.6f + sag * 6.2f + Vector3.up * 2.2f;
                kam.transform.SetPositionAndRotation(a, Quaternion.LookRotation(hedef - a)); if (w == ilk && i == 0) kam.Render(); kam.Render();
                RenderTexture.active = rt; tx.ReadPixels(new Rect(0, 0, G, Y), 0, 0); tx.Apply(); RenderTexture.active = null; File.WriteAllBytes($"Logs/arkadan/{w:00}_{i}_{g}.png", tx.EncodeToPNG());
            }
            Object.DestroyImmediate(m.gameObject);
        }
        File.WriteAllText($"Logs/arkadan/{ilk}.txt", sb.ToString()); kam.targetTexture = null; Object.DestroyImmediate(rt); Object.DestroyImmediate(cfg); s.Temizle(); zp.Dispose(); EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); return "tamam";
    }
}
