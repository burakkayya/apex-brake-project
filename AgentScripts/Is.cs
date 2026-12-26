using UnityEngine;
using UnityEditor;
public static class Is
{
    public static string Golge()
    {
        foreach (var (p, uz, kas) in new[] { ("Assets/Settings/PC_RPAsset.asset", 150f, 3), ("Assets/Settings/Mobile_RPAsset.asset", 95f, 2) })
        {
            var a = AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset>(p);
            a.shadowDistance = uz; a.shadowCascadeCount = kas; a.cascade2Split = .28f; a.cascade3Split = new Vector2(.14f, .42f); a.shadowDepthBias = .6f; a.shadowNormalBias = .6f;
            var so = new SerializedObject(a); so.FindProperty("m_MainLightShadowmapResolution").intValue = 2048;
            if (p.Contains("PC_")) { so.FindProperty("m_MSAA").intValue = 4; so.FindProperty("m_RequireDepthTexture").boolValue = false; so.FindProperty("m_RequireOpaqueTexture").boolValue = false; so.FindProperty("m_SupportsHDR").boolValue = false; }
            else { so.FindProperty("m_MSAA").intValue = 2; so.FindProperty("m_SoftShadowsSupported").boolValue = true; so.FindProperty("m_SoftShadowQuality").intValue = 1; }
            so.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(a);
        }
        AssetDatabase.SaveAssets(); return "ok";
    }
    public static string Ses() { ApexBrake.Editor.SesYapimi.Uret(); return "ses"; }
    public static string Sahne() { ApexBrake.Editor.LevelSceneBuilder.Build(); return "sahne"; }
    public static string Cek(string yer, int dunya, int bolum) { ApexBrake.Editor.DunyaCekim.Bolum(dunya, bolum, System.Array.ConvertAll(yer.Split(','), float.Parse), "Logs/cekim", 720, 1280); return "cekildi"; }
    public static string GarajAday(int dunya, string bolumler, int n) => ApexBrake.Editor.DunyaResim.GarajAday(dunya, bolumler, n);
    public static string KartAday(int dunya, string bolumler, int n, bool acilis) => ApexBrake.Editor.DunyaResim.KartAday(dunya, bolumler, n, acilis);
    public static string Kart(int dunya, int bolum, float s) => ApexBrake.Editor.DunyaResim.Kart(dunya, bolum, s);
    public static string Acilis(int dunya, int bolum, float s, int araba) => ApexBrake.Editor.DunyaResim.Acilis(dunya, bolum, s, araba);
    public static string Ada(int dunya, int bolum) => ApexBrake.Editor.DunyaResim.Ada(dunya, bolum);
    public static string Garaj(int dunya, int bolum, float s) => ApexBrake.Editor.DunyaResim.Garaj(dunya, bolum, s);
    public static string Harita(int dunya, int bolum, int tohum, float kiyi, float gunes, bool kaydet, bool sehir) => ApexBrake.Editor.DunyaResim.Harita(dunya, bolum, tohum, kiyi, gunes, kaydet, sehir);
    public static string Kapat() { EditorApplication.delayCall += () => EditorApplication.Exit(0); return "kapaniyor"; }
}
