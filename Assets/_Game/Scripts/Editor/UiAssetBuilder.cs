using System.IO;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.TextCore.LowLevel;
using ApexBrake.UIKit;

namespace ApexBrake.Editor
{
    /// <summary>
    /// Arayüz yazı tipi varlıkları: Art/Fonts altındaki TTF'lerden TMP SDF varlıkları (dinamik; Türkçe/Latin karakterleri önceden
    /// doldurulmuş) ve stil malzemeleri (Gölge: alt gölge, Dış çizgi: koyu kontur + gölge). Malzemeler varlık olarak durur ki
    /// UNDERLAY_ON gibi gölgelendirici çeşitleri mobil derlemede ayıklanmasın. Çıktı: Resources/UI/Fonts (Theme yükler).
    /// </summary>
    public static class UiAssetBuilder
    {
        const string SrcDir = "Assets/_Game/Art/Fonts/";
        const string OutDir = "Assets/_Game/Resources/" + Theme.FontDir;
        static readonly string[] Sources = { "Exo2-BlackItalic.ttf", "Exo2-ExtraBoldItalic.ttf", "Exo2-ExtraBold.ttf", "Exo2-SemiBold.ttf", "MaterialSymbolsRounded-Subset.ttf" };

        const string TextChars =
            " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~" +
            "ÇçĞğİıÖöŞşÜüÂâÎîÛûÄäËëÏïÉéÈèÀàÁáÍíÓóÚúÑñßÅå" + "₺€£¥·•…–—°×÷±→←↑↓‹›«»“”‘’";

        [MenuItem("Apex Brake/Arayüz yazı tiplerini üret")]
        public static void Build()
        {
            Directory.CreateDirectory(OutDir);
            for (int i = 0; i < Sources.Length; i++)
            {
                string src = SrcDir + Sources[i];
                var font = AssetDatabase.LoadAssetAtPath<Font>(src);
                if (font == null) { Debug.LogWarning("[UiAssetBuilder] yazı tipi yok: " + src); continue; }
                bool icons = i == (int)Theme.Font.Icons;
                string path = OutDir + Theme.FontNames[i] + ".asset";
                var fa = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(path);
                if (fa == null)
                {
                    fa = TMP_FontAsset.CreateFontAsset(font, icons ? 96 : 90, icons ? 8 : 10, GlyphRenderMode.SDFAA,
                        icons ? 1024 : 2048, icons ? 512 : 1024, AtlasPopulationMode.Dynamic, true);
                    fa.name = Theme.FontNames[i];
                    AssetDatabase.CreateAsset(fa, path);
                    var tex = fa.atlasTextures[0];
                    tex.name = fa.name + " Atlas";
                    AssetDatabase.AddObjectToAsset(tex, fa);
                    var mat = fa.material;
                    mat.name = fa.name + " Material";
                    AssetDatabase.AddObjectToAsset(mat, fa);
                }
                if (icons) fa.TryAddCharacters(IconChars(), out _);
                else fa.TryAddCharacters(TextChars, out _);
                EditorUtility.SetDirty(fa);
                if (!icons)
                {
                    StyleMaterial(fa, " Shadow", outline: 0f, underlay: 0.55f);
                    StyleMaterial(fa, " Outline", outline: 0.22f, underlay: 0.6f);
                }
            }
            // ikonlar metin içinde de kullanılabilsin: ikon yazı tipi her metin yazı tipinin yedeği
            var iconFa = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(OutDir + Theme.FontNames[(int)Theme.Font.Icons] + ".asset");
            for (int i = 0; i < (int)Theme.Font.Icons; i++)
            {
                var fa = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(OutDir + Theme.FontNames[i] + ".asset");
                if (fa == null || iconFa == null) continue;
                if (fa.fallbackFontAssetTable == null) fa.fallbackFontAssetTable = new System.Collections.Generic.List<TMP_FontAsset>();
                if (!fa.fallbackFontAssetTable.Contains(iconFa)) { fa.fallbackFontAssetTable.Add(iconFa); EditorUtility.SetDirty(fa); }
            }
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log("[UiAssetBuilder] arayüz yazı tipleri üretildi: " + OutDir);
        }

        static string IconChars()
        {
            var sb = new System.Text.StringBuilder();
            foreach (var f in typeof(Theme).GetFields(System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Static))
                if (f.IsLiteral && f.FieldType == typeof(string) && f.Name.StartsWith("Ic")) sb.Append((string)f.GetRawConstantValue());
            return sb.ToString();
        }

        static void StyleMaterial(TMP_FontAsset fa, string suffix, float outline, float underlay)
        {
            string path = OutDir + fa.name + suffix + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null)
            {
                m = new Material(fa.material) { name = fa.name + suffix };
                AssetDatabase.CreateAsset(m, path);
            }
            m.shader = fa.material.shader;
            m.SetTexture(ShaderUtilities.ID_MainTex, fa.atlasTexture);
            m.SetFloat(ShaderUtilities.ID_GradientScale, fa.atlasPadding + 1);
            m.SetFloat(ShaderUtilities.ID_TextureWidth, fa.atlasWidth);
            m.SetFloat(ShaderUtilities.ID_TextureHeight, fa.atlasHeight);
            m.SetFloat(ShaderUtilities.ID_OutlineWidth, outline);
            m.SetColor(ShaderUtilities.ID_OutlineColor, new Color(0.04f, 0.05f, 0.16f, 1f));
            m.SetFloat(ShaderUtilities.ID_FaceDilate, outline > 0f ? 0.1f : 0f);
            if (underlay > 0f)
            {
                m.EnableKeyword(ShaderUtilities.Keyword_Underlay);
                m.SetColor(ShaderUtilities.ID_UnderlayColor, new Color(0.02f, 0.02f, 0.1f, underlay));
                m.SetFloat(ShaderUtilities.ID_UnderlayOffsetX, 0.35f);
                m.SetFloat(ShaderUtilities.ID_UnderlayOffsetY, -0.55f);
                m.SetFloat(ShaderUtilities.ID_UnderlaySoftness, 0.35f);
            }
            EditorUtility.SetDirty(m);
        }
    }
}
